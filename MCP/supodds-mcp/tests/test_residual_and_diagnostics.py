"""Unit & integration tests for Unit U7: feature_extractor, residual_model, diagnostics, and conformal integration."""

from __future__ import annotations

import importlib.util
import math
import pathlib
import sqlite3
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import numpy as np
from scipy.optimize import minimize

_MCP_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(_MCP_ROOT) not in sys.path:
    sys.path.insert(0, str(_MCP_ROOT))

from engines.diagnostics import compute_corp_mcb_dsc, evaluate_ternary_health
from engines.feature_extractor import (
    FEATURE_NAMES_8,
    FEATURE_NAMES_10,
    FEATURE_NAMES_14,
    extract_features_from_db,
    parse_line_value,
    vectorize_market_features,
)
from engines.residual_model import (
    LAMBDA_GRID,
    fit_offset_multinomial_logit,
    fit_residual_model,
    is_ml_available,
    load_residual_state,
    offset_multinomial_loss_and_grad,
    predict_residual_1x2,
    save_residual_state,
)

_SERVER_PATH = _MCP_ROOT / "server.py"
_SPEC = importlib.util.spec_from_file_location("supodds_server_u7", _SERVER_PATH)
assert _SPEC and _SPEC.loader
_SERVER = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_SERVER)


def _generate_synthetic_dataset(
    n: int,
    seed: int = 42,
    signal_strength: float = 0.0,
    dim: int = 10,
    miscalibrate_market: bool = False,
):
    """Generate chronologically ordered synthetic 1X2 market probs, 10D features, and outcomes."""
    rng = np.random.default_rng(seed)
    # Market base logits -> realistic 1X2 distribution
    base_logits = rng.normal(loc=[0.35, -0.05, -0.25], scale=[0.55, 0.20, 0.55], size=(n, 3))
    exp_b = np.exp(base_logits - np.max(base_logits, axis=1, keepdims=True))
    mkt_probs = exp_b / np.sum(exp_b, axis=1, keepdims=True)
    mkt_probs = np.clip(mkt_probs, 0.04, 0.90)
    mkt_probs = mkt_probs / np.sum(mkt_probs, axis=1, keepdims=True)

    X = rng.normal(0.0, 1.0, size=(n, dim))
    true_logits = np.log(mkt_probs + 1e-12)
    if signal_strength != 0.0:
        # True cross-market residual signal on features 0, 3, 4, 8
        true_beta = np.zeros((3, dim), dtype=np.float64)
        true_beta[0, 0] = signal_strength * 0.9
        true_beta[2, 0] = -signal_strength * 0.9
        true_beta[0, 3] = signal_strength * 0.7
        true_beta[1, 3] = -signal_strength * 0.35
        true_beta[2, 3] = -signal_strength * 0.35
        true_beta[1, 4] = signal_strength * 0.65
        true_beta[0, 4] = -signal_strength * 0.65
        if dim >= 10:
            true_beta[1, 8] = signal_strength * 0.55
            true_beta[0, 8] = -signal_strength * 0.55
        true_logits = true_logits + X @ true_beta.T
    if miscalibrate_market:
        # Add systematic market bias so market has clear non-zero MCB even without features
        true_logits = true_logits + np.array([-0.35, 0.45, -0.10])[None, :]

    exp_t = np.exp(true_logits - np.max(true_logits, axis=1, keepdims=True))
    true_probs = exp_t / np.sum(exp_t, axis=1, keepdims=True)

    outcomes = []
    for i in range(n):
        y = int(rng.choice(3, p=true_probs[i]))
        outcomes.append(("H", "D", "A")[y])
    return mkt_probs.tolist(), X.tolist(), outcomes


def _folds(n: int):
    # Each synthetic group was observed and settled before the next group.
    return [(range(i), range(i, min(i + 40, n))) for i in range(80, n, 40)]


def _build_synthetic_match_db(path: pathlib.Path, inject_live_rows: bool = False) -> None:
    """Create a realistic 7-table SQLite match database matching data/pipeline.md STRICT DDL."""
    conn = sqlite3.connect(str(path))
    try:
        cur = conn.cursor()
        cur.executescript(
            """
            CREATE TABLE "球队基本情况" (
              "比赛ID" TEXT NOT NULL, "数据类型" TEXT NOT NULL, "联赛" TEXT, "主队" TEXT, "客队" TEXT,
              "开球时间" TEXT, "竞彩编号" TEXT, "销售日" TEXT, "队伍" TEXT NOT NULL, "身份" TEXT NOT NULL,
              "号码" TEXT NOT NULL, "姓名" TEXT NOT NULL, "位置" TEXT, "伤停原因" TEXT
            );
            CREATE TABLE "欧指" (
              "比赛ID" TEXT NOT NULL, "机构编号" INTEGER NOT NULL, "机构" TEXT NOT NULL,
              "初盘主胜" REAL NOT NULL, "初盘平局" REAL NOT NULL, "初盘客胜" REAL NOT NULL,
              "初盘返还率(%)" REAL NOT NULL, "最新主胜" REAL NOT NULL, "最新平局" REAL NOT NULL,
              "最新客胜" REAL NOT NULL, "最新返还率(%)" REAL NOT NULL, "来源端点" TEXT NOT NULL
            );
            CREATE TABLE "欧指变盘" (
              "比赛ID" TEXT NOT NULL, "机构编号" INTEGER NOT NULL, "机构" TEXT NOT NULL,
              "变盘时间" TEXT NOT NULL, "主胜赔率" REAL NOT NULL, "平局赔率" REAL NOT NULL,
              "客胜赔率" REAL NOT NULL, "凯利主胜" REAL NOT NULL, "凯利平局" REAL NOT NULL,
              "凯利客胜" REAL NOT NULL, "来源端点" TEXT NOT NULL
            );
            CREATE TABLE "亚盘" (
              "比赛ID" TEXT NOT NULL, "机构编号" INTEGER NOT NULL, "机构" TEXT NOT NULL,
              "初盘主水" REAL NOT NULL, "初盘盘口" REAL, "初盘客水" REAL NOT NULL,
              "最新主水" REAL NOT NULL, "最新盘口" REAL, "最新客水" REAL NOT NULL, "更新时间" TEXT NOT NULL
            );
            CREATE TABLE "亚盘变盘" (
              "比赛ID" TEXT NOT NULL, "机构编号" INTEGER NOT NULL, "机构" TEXT NOT NULL,
              "状态" TEXT NOT NULL, "变盘时间" TEXT NOT NULL, "主水" REAL NOT NULL, "盘口" TEXT, "客水" REAL NOT NULL
            );
            CREATE TABLE "大小球" (
              "比赛ID" TEXT NOT NULL, "机构编号" INTEGER NOT NULL, "机构" TEXT NOT NULL,
              "初盘大球" REAL NOT NULL, "初盘盘口" REAL, "初盘小球" REAL NOT NULL,
              "最新大球" REAL NOT NULL, "最新盘口" REAL, "最新小球" REAL NOT NULL, "更新时间" TEXT NOT NULL
            );
            CREATE TABLE "大小球变盘" (
              "比赛ID" TEXT NOT NULL, "机构编号" INTEGER NOT NULL, "机构" TEXT NOT NULL,
              "状态" TEXT NOT NULL, "变盘时间" TEXT NOT NULL, "大球" REAL NOT NULL, "盘口" TEXT, "小球" REAL NOT NULL
            );
            """
        )

        mid = "9900001"
        ko = "2026-12-08 20:00"
        cur.execute(
            'INSERT INTO "球队基本情况" VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
            (mid, "比赛信息", "测试甲", "主队A", "客队B", ko, "周二001", "2026-12-08", "", "", "", "", "", ""),
        )

        # Euro 8 core books + Sporttery 1129 (1129 must be excluded)
        euro_books = [
            (177, "平博", (2.10, 3.30, 3.60), (2.02, 3.25, 3.80), (1.96, 3.20, 4.10)),
            (2, "必发", (2.12, 3.32, 3.62), (2.04, 3.26, 3.82), (1.98, 3.22, 4.12)),
            (545, "皇冠", (2.15, 3.28, 3.40), (2.10, 3.25, 3.55), (2.06, 3.20, 3.70)),
            (281, "Bet365", (2.15, 3.30, 3.40), (2.10, 3.25, 3.50), (2.05, 3.20, 3.65)),
            (80, "澳彩", (2.12, 3.25, 3.35), (2.08, 3.22, 3.45), (2.04, 3.18, 3.55)),
            (432, "香港马会", (2.08, 3.20, 3.30), (2.05, 3.18, 3.40), (2.02, 3.15, 3.50)),
            (115, "威廉希尔", (2.15, 3.25, 3.40), (2.10, 3.22, 3.50), (2.05, 3.20, 3.60)),
            (82, "立博", (2.15, 3.30, 3.40), (2.10, 3.25, 3.50), (2.05, 3.20, 3.65)),
            (1129, "中国体彩", (1.70, 3.10, 4.50), (1.68, 3.05, 4.60), (1.65, 3.00, 4.80)),
        ]
        for cid, name, o0, o1, o2 in euro_books:
            cur.execute(
                'INSERT INTO "欧指变盘" VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                (mid, cid, name, "2026-12-07 10:00", o0[0], o0[1], o0[2], 0.95, 0.95, 0.95, "1x2d.js"),
            )
            cur.execute(
                'INSERT INTO "欧指变盘" VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                (mid, cid, name, "2026-12-08 15:00", o1[0], o1[1], o1[2], 0.95, 0.95, 0.95, "1x2d.js"),
            )
            cur.execute(
                'INSERT INTO "欧指变盘" VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                (mid, cid, name, "2026-12-08 19:00", o2[0], o2[1], o2[2], 0.95, 0.95, 0.95, "1x2d.js"),
            )

        # AH 7 books: Titan007 positive line = home gives goals (0.25 -> 0.5 means home -0.25 -> -0.5)
        for cid, name in [(1, "澳彩"), (3, "皇冠"), (8, "Bet365"), (12, "易胜博"), (42, "188Bet"), (47, "平博"), (48, "香港马会")]:
            cur.execute(
                'INSERT INTO "亚盘变盘" VALUES (?,?,?,?,?,?,?,?)',
                (mid, cid, name, "早", "2026-12-07 12:00", 0.92, "0/0.5", 0.94),
            )
            cur.execute(
                'INSERT INTO "亚盘变盘" VALUES (?,?,?,?,?,?,?,?)',
                (mid, cid, name, "即", "2026-12-08 18:30", 0.86, "0.5", 1.00),
            )
            cur.execute(
                'INSERT INTO "大小球变盘" VALUES (?,?,?,?,?,?,?,?)',
                (mid, cid, name, "早", "2026-12-07 12:00", 0.95, "2.5", 0.91),
            )
            cur.execute(
                'INSERT INTO "大小球变盘" VALUES (?,?,?,?,?,?,?,?)',
                (mid, cid, name, "即", "2026-12-08 18:30", 1.02, "2/2.5", 0.84),
            )

        if inject_live_rows:
            # Post-kickoff Euro row (20:15 >= 20:00) and live AH/OU rows (状态='滚' and post-kickoff)
            cur.execute(
                'INSERT INTO "欧指变盘" VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                (mid, 177, "平博", "2026-12-08 20:15", 1.05, 12.0, 35.0, 0.95, 0.95, 0.95, "1x2d.js"),
            )
            cur.execute(
                'INSERT INTO "亚盘变盘" VALUES (?,?,?,?,?,?,?,?)',
                (mid, 47, "平博", "滚", "2026-12-08 19:55", 0.20, "3.5", 1.90),
            )
            cur.execute(
                'INSERT INTO "亚盘变盘" VALUES (?,?,?,?,?,?,?,?)',
                (mid, 47, "平博", "即", "2026-12-08 20:05", 0.25, "3.0", 1.85),
            )
            cur.execute(
                'INSERT INTO "大小球变盘" VALUES (?,?,?,?,?,?,?,?)',
                (mid, 47, "平博", "滚", "2026-12-08 19:55", 0.30, "5.5", 1.80),
            )
            cur.execute(
                'INSERT INTO "大小球变盘" VALUES (?,?,?,?,?,?,?,?)',
                (mid, 47, "平博", "即", "2026-12-08 20:10", 0.35, "6.0", 1.75),
            )

        conn.commit()
    finally:
        conn.close()


class TestResidualModelConvexityAndGradient(unittest.TestCase):
    def test_ml_dependencies_installed(self) -> None:
        self.assertTrue(is_ml_available())

    def test_analytical_gradient_matches_finite_difference(self) -> None:
        rng = np.random.default_rng(123)
        n, d = 45, 10
        raw_p = rng.uniform(0.1, 0.8, size=(n, 3))
        raw_p = raw_p / np.sum(raw_p, axis=1, keepdims=True)
        log_prior = np.log(raw_p + 1e-12)
        X_std = rng.normal(0.0, 1.0, size=(n, d))
        y = rng.integers(0, 3, size=n)
        y_oh = np.zeros((n, 3), dtype=np.float64)
        y_oh[np.arange(n), y] = 1.0
        theta = rng.normal(0.0, 0.3, size=3 * (d + 1))

        lam = 1.7
        _, grad_analytic = offset_multinomial_loss_and_grad(theta, log_prior, X_std, y_oh, lam)

        eps = 1e-6
        grad_fd = np.zeros_like(theta)
        for j in range(len(theta)):
            tp = theta.copy()
            tm = theta.copy()
            tp[j] += eps
            tm[j] -= eps
            lp, _ = offset_multinomial_loss_and_grad(tp, log_prior, X_std, y_oh, lam)
            lm, _ = offset_multinomial_loss_and_grad(tm, log_prior, X_std, y_oh, lam)
            grad_fd[j] = (lp - lm) / (2.0 * eps)

        max_err = float(np.max(np.abs(grad_analytic - grad_fd)))
        self.assertLess(max_err, 1e-6, f"Gradient mismatch max_err={max_err}")

    def test_global_convexity_invariance_and_zero_sum_symmetry(self) -> None:
        mkt_p, X, y_str = _generate_synthetic_dataset(120, seed=7, signal_strength=0.4, dim=8)
        y_idx = [("H", "D", "A").index(c) for c in y_str]
        X_arr = np.asarray(X, dtype=np.float64)
        X_std = (X_arr - X_arr.mean(axis=0)) / X_arr.std(axis=0)

        a0, b0, info0 = fit_offset_multinomial_logit(mkt_p, X_std, y_idx, lam=1.0, x0=np.zeros(27))
        self.assertTrue(info0["success"])

        rng = np.random.default_rng(999)
        for _ in range(3):
            x_init = rng.normal(0.0, 2.0, size=27)
            a1, b1, info1 = fit_offset_multinomial_logit(mkt_p, X_std, y_idx, lam=1.0, x0=x_init)
            self.assertTrue(info1["success"])
            self.assertLess(float(np.max(np.abs(a1 - a0))), 1e-6)
            self.assertLess(float(np.max(np.abs(b1 - b0))), 1e-6)

        # Symmetric L2 penalty forces exact zero-sum centering across all 3 classes
        self.assertLess(abs(float(np.sum(a0))), 1e-6)
        self.assertLess(float(np.max(np.abs(np.sum(b0, axis=0)))), 1e-6)

    def test_prior_anchor_degradation_at_huge_lambda(self) -> None:
        mkt_p, X, y_str = _generate_synthetic_dataset(120, seed=11, signal_strength=0.8, dim=8)
        state = fit_residual_model(mkt_p, X, y_str, fixed_lambda=1e6)
        self.assertEqual(state["active_dim"], 8)
        self.assertAlmostEqual(state["selected_lambda"], 1e6)

        probe_probs = [0.52, 0.27, 0.21]
        probe_mf = {
            "delta_p_fav_full": 0.08,
            "delta_p_fav_3h": 0.04,
            "lead_lag_gap": 0.03,
            "ah_line_shift": 0.25,
            "ah_fair_water_gap": -0.12,
            "ah_fav_low_water_count": 6,
            "ou_line_shift": 0.25,
            "euro_dispersion_pp": 2.1,
        }
        pred = predict_residual_1x2(probe_probs, probe_mf, state)
        self.assertEqual(pred["status"], "ok")
        self.assertAlmostEqual(sum(pred["residual_probs"]), 1.0, places=5)
        max_diff = max(abs(a - b) for a, b in zip(pred["residual_probs"], probe_probs))
        self.assertLess(max_diff, 1e-4, f"Prior degradation drift too large: {max_diff}")


class TestCorpDiagnosticsAndTernaryStateMachine(unittest.TestCase):
    def test_corp_exact_summed_identity_and_non_negativity(self) -> None:
        rng = np.random.default_rng(2026)
        # Continuous + tied probabilities to verify tie-pooling PAV exactness
        raw = rng.dirichlet([2.0, 1.2, 1.5], size=180)
        raw[:20] = [0.45, 0.30, 0.25]  # Intentional exact ties
        outcomes = [int(rng.choice(3, p=row)) for row in raw]

        corp = compute_corp_mcb_dsc(raw.tolist(), outcomes)
        self.assertEqual(corp["n"], 180)
        self.assertLess(corp["identity_error"], 1e-9)
        self.assertAlmostEqual(corp["brier"], corp["mcb"] - corp["dsc"] + corp["unc"], places=9)
        self.assertGreaterEqual(corp["mcb"], 0.0)
        self.assertGreaterEqual(corp["dsc"], 0.0)
        self.assertGreaterEqual(corp["unc"], 0.0)
        self.assertLessEqual(corp["brier"], 2.0)

        # Verify summed [0, 2] convention matches sum of per-class components
        self.assertAlmostEqual(
            corp["brier"],
            sum(corp["per_class"][c]["brier"] for c in ("H", "D", "A")),
            places=12,
        )
        self.assertAlmostEqual(
            corp["mcb"],
            sum(corp["per_class"][c]["mcb"] for c in ("H", "D", "A")),
            places=12,
        )
        self.assertAlmostEqual(
            corp["dsc"],
            sum(corp["per_class"][c]["dsc"] for c in ("H", "D", "A")),
            places=12,
        )

    def test_cold_start_below_80_samples(self) -> None:
        mkt_p, X, y_str = _generate_synthetic_dataset(60, seed=5, signal_strength=0.5, dim=10)
        state = fit_residual_model(mkt_p, X, y_str)
        self.assertEqual(state["fit_status"], "cold_start")
        self.assertNotIn("health_state", state)
        self.assertNotIn("residual_feedback_eligible", state)
        self.assertNotIn("health_state", state["diagnostics"])
        self.assertNotIn("residual_feedback_eligible", state["diagnostics"])
        self.assertEqual(state["active_dim"], 0)
        pred = predict_residual_1x2([0.50, 0.28, 0.22], {"delta_p_fav_full": 0.05}, state)
        self.assertEqual(pred["status"], "cold_start")
        self.assertEqual(pred["residual_probs"], [0.50, 0.28, 0.22])
        self.assertFalse(pred["residual_feedback_eligible"])

    def test_overfitting_signal_on_pure_noise_features(self) -> None:
        # Pure random noise features with weak regularization -> OOS Brier/LogLoss worse than market
        mkt_p, X, y_str = _generate_synthetic_dataset(180, seed=101, signal_strength=0.0, dim=10)
        state = fit_residual_model(mkt_p, X, y_str, fixed_lambda=0.1, folds=_folds(180))
        self.assertEqual(state["diagnostics"]["diagnostic_state"], "OVERFITTING_SIGNAL")
        self.assertNotIn("residual_feedback_eligible", state)
        self.assertGreater(state["diagnostics"]["logloss_delta"], 0.0)

    def test_underfitting_signal_when_strong_signal_squashed_by_huge_lambda(self) -> None:
        # Strong real signal + market miscalibration, n=260 -> n_eval >= 120, forced huge lambda squashes beta -> UNDERFITTING_SIGNAL
        mkt_p, X, y_str = _generate_synthetic_dataset(
            260, seed=314, signal_strength=1.1, dim=10, miscalibrate_market=True
        )
        state = fit_residual_model(mkt_p, X, y_str, fixed_lambda=1e6, folds=_folds(260))
        for fold in state["fold_diagnostics"]:
            for candidate in fold["candidates"]:
                self.assertTrue(candidate["success"], candidate)
        self.assertEqual(state["fit_status"], "ok", state.get("optimizer"))
        self.assertEqual(state["diagnostics"]["diagnostic_state"], "UNDERFITTING_SIGNAL")
        self.assertNotIn("residual_feedback_eligible", state)
        self.assertLess(state["diagnostics"]["shrinkage_ratio"], 0.05)
        self.assertGreater(state["diagnostics"]["corp_market"]["mcb"], 0.0)

    def test_legacy_dimensions_and_drift_diagnostic_do_not_manage_production_state(self) -> None:
        mkt_p, X, y_str = _generate_synthetic_dataset(260, seed=2025, signal_strength=1.2, dim=10)

        state_r1 = fit_residual_model(mkt_p[:150], X[:150], y_str[:150], folds=_folds(150))
        self.assertEqual(state_r1["active_dim"], 8)
        self.assertEqual(state_r1["damping_eta"], 1.0)
        self.assertNotIn("health_state", state_r1)
        self.assertNotIn("residual_feedback_eligible", state_r1)

        state_r2 = fit_residual_model(mkt_p[:220], X[:220], y_str[:220], prev_state=state_r1, folds=_folds(220))
        self.assertEqual(state_r2["active_dim"], 10)
        self.assertEqual(state_r2["feature_names"], list(FEATURE_NAMES_10))
        self.assertEqual(state_r2["damping_eta"], 1.0)  # new feature version

        # A same-version retrain records drift, leaving any rollback to U4.
        prev_osc = dict(state_r2)
        prev_osc["param_drift_history"] = [0.02, 0.06]
        prev_osc["alpha_raw"] = [0.6, -0.3, -0.3]
        prev_osc["beta_raw"] = [[0.5] * 10, [-0.25] * 10, [-0.25] * 10]
        state_osc = fit_residual_model(
            mkt_p[:260],
            X[:260],
            y_str[:260],
            prev_state=prev_osc,
            n_new=60,
            drift_alert_threshold=0.05,
            folds=_folds(260),
        )
        self.assertAlmostEqual(state_osc["damping_eta"], 120 / 260, places=5)
        self.assertTrue(state_osc["diagnostics"]["drift_expanding_2_rounds"])
        self.assertNotIn("health_state", state_osc)
        self.assertNotIn("residual_feedback_eligible", state_osc)
        self.assertNotIn("last_stable_weights", state_osc)

        # Fast inference latency check (< 5 ms)
        t0 = time.perf_counter()
        pred = predict_residual_1x2([0.45, 0.30, 0.25], {"delta_p_fav_full": 0.05, "ah_line_shift": 0.25}, state_r2)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        self.assertEqual(pred["status"], "ok")
        self.assertLess(elapsed_ms, 5.0)
        self.assertAlmostEqual(sum(pred["residual_probs"]), 1.0, places=5)

    def test_evaluate_ternary_health_trailing_30_oscillation_and_mcb_excess(self) -> None:
        # 1. Trailing-30 degradation while overall beats market & stays well-calibrated -> exact PARAM_OSCILLATION_ALERT
        mkt = [[0.50, 0.30, 0.20]] * 120
        # First 90: empirical 72 H / 9 D / 9 A (80% / 10% / 10%) -> mod=[0.80, 0.10, 0.10] has near-zero MCB
        # Last 30: empirical 15 H / 9 D / 6 A (50% / 30% / 20%) -> mkt is exact, mod=[0.60, 0.24, 0.16] slightly worse on trailing 30
        outcomes = (["H"] * 8 + ["D"] + ["A"]) * 9 + (["H"] * 5 + ["D"] * 3 + ["A"] * 2) * 3
        mod = [[0.80, 0.10, 0.10]] * 90 + [[0.60, 0.24, 0.16]] * 30
        diag = evaluate_ternary_health(mod, mkt, outcomes, n_train=150)
        self.assertLess(diag["brier_delta"], 0.0)
        self.assertLess(diag["logloss_delta"], 0.0)
        self.assertLessEqual(diag["mcb_delta"], 0.045)
        self.assertGreater(diag["trailing_30_brier_delta"], 0.0)
        self.assertEqual(diag["diagnostic_state"], "PARAM_OSCILLATION_ALERT")
        self.assertNotIn("health_state", diag)
        self.assertNotIn("residual_feedback_eligible", diag)

        # 2. Direct MCB excess > 0.045 trigger -> OVERFITTING_SIGNAL
        # Market is well-calibrated constant (MCB = 0); model makes overconfident miscalibrated predictions (high MCB)
        mkt2 = [[0.50, 0.25, 0.25]] * 100
        outcomes2 = (["H"] * 35 + ["D"] * 8 + ["A"] * 7) + (["H"] * 15 + ["D"] * 17 + ["A"] * 18)
        mod2 = [[0.92, 0.04, 0.04]] * 50 + [[0.04, 0.48, 0.48]] * 50
        diag2 = evaluate_ternary_health(mod2, mkt2, outcomes2, n_train=150)
        self.assertGreater(diag2["mcb_delta"], 0.045)
        self.assertIn("MCB_EXCESS_OVER_MARKET", diag2["reasons"])
        self.assertEqual(diag2["diagnostic_state"], "OVERFITTING_SIGNAL")
        self.assertNotIn("residual_feedback_eligible", diag2)


class TestResidualCandidate(unittest.TestCase):
    @staticmethod
    def signal():
        # In canonical coordinates positive cooling differences favour DOG.
        p = [[.52, .25, .23], [.23, .25, .52]] * 80
        x = [[0.0] * 12 + [value, None] for value in (.1, .1, -.1, -.1)] * 40
        return p, x, ["A", "H", "H", "A"] * 40

    def test_strong_signal_and_home_away_symmetry_without_authorization(self):
        p, x, y = self.signal()
        state = fit_residual_model(p, x, y, folds=_folds(160))
        self.assertEqual(state["fit_status"], "ok")
        self.assertEqual(state["active_dim"], 14)
        self.assertNotIn("health_state", state)
        self.assertNotIn("residual_feedback_eligible", state)
        self.assertNotIn("health_state", state["diagnostics"])
        self.assertNotIn("residual_feedback_eligible", state["diagnostics"])
        self.assertLess(state["diagnostics"]["logloss_delta"], 0)
        self.assertLess(state["diagnostics"]["corp_model"]["identity_error"], 1e-9)
        observed = {"ou_water_cooling": .1}
        home = predict_residual_1x2(p[0], observed, state)
        away = predict_residual_1x2(p[1], observed, state)
        self.assertGreater(home["residual_probs"][2], .52)
        self.assertEqual(home["residual_probs"], away["residual_probs"][::-1])
        self.assertFalse(home["residual_feedback_eligible"])
        # A disqualified production version can still be scored as a shadow.
        shadow = predict_residual_1x2(p[0], observed, dict(state, health_state="COLD_START"))
        self.assertEqual(shadow, home)
        self.assertEqual(len(state["oos_predictions"]), 80)
        self.assertEqual(state["oos_predictions"][0]["index"], 80)
        self.assertGreater(state["oos_predictions"][0]["probs"][2], .52)
        for fold in state["fold_diagnostics"]:
            self.assertGreaterEqual(fold["n_train"], 80)
            self.assertEqual({c["l1_ratio"] > 0 for c in fold["candidates"]}, {True, False})
            self.assertGreater(fold["beta_norm_selected"], 0)
            self.assertGreater(fold["beta_norm_weak_ref"], 0)
            self.assertLess(fold["log_loss"], -math.log(.23))

    def test_conflicting_holdout_selects_sparse_zero_without_rescoring_the_past(self):
        p, x, y = self.signal()
        # The held-out rows have no usable directional signal. The earlier
        # prediction must still reflect only the strong first 80 rows.
        y[80:] = ["H", "A", "A", "H"] * 20
        state = fit_residual_model(p, x, y, folds=[(range(80), range(80, 160))])
        self.assertGreater(state["selected_l1_ratio"], 0)
        self.assertEqual(state["beta_norm_selected"], 0)
        self.assertGreater(state["oos_predictions"][0]["probs"][2], .52)
        self.assertEqual(predict_residual_1x2(p[0], {"ou_water_cooling": .1}, state)["residual_probs"], p[0])
        self.assertNotIn("residual_feedback_eligible", state)

    def test_training_only_imputation_and_unobserved_columns(self):
        p, x, y = self.signal()
        x = [row.copy() for row in x]
        for i, row in enumerate(x):
            row[12] = row[12] + .4 if i < 80 else None
            row[13] = None if i < 120 else 9.0
        state = fit_residual_model(p, x, y, folds=_folds(160), fixed_lambda=.1)
        # If the fold treated missing as zero, these rows would be extreme favourites.
        self.assertTrue(np.allclose(state["oos_predictions"][0]["probs"], p[0], atol=1e-9))
        self.assertAlmostEqual(state["scaler_mean"][12], .4)
        self.assertAlmostEqual(state["scaler_mean"][13], 9.0)
        self.assertEqual(predict_residual_1x2(p[0], {}, state)["residual_probs"], p[0])
        swapped = dict(state, feature_names=state["feature_names"][::-1])
        self.assertEqual(predict_residual_1x2(p[0], {}, swapped)["status"], "error")

    def test_earlier_probabilities_unchanged_when_later_features_or_targets_change(self):
        p, x, y = self.signal()
        earlier = fit_residual_model(p[:120], x[:120], y[:120], folds=_folds(120))
        x[120:] = [[100.0] * 14] * 40
        y[120:] = ["D"] * 40
        later = fit_residual_model(p, x, y, folds=_folds(160))
        self.assertEqual(later["oos_predictions"][:40], earlier["oos_predictions"])
        self.assertEqual(later["fold_diagnostics"][0], earlier["fold_diagnostics"][0])

    def test_unsettled_previous_holdout_cannot_influence_next_penalty(self):
        p, x, y = self.signal()
        folds = [(range(80), range(80, 120)), (range(80), range(120, 160))]
        baseline = fit_residual_model(p, x, y, folds=folds)
        y[80:120] = ["H", "A", "A", "H"] * 10
        changed = fit_residual_model(p, x, y, folds=folds)
        self.assertNotEqual(baseline["fold_diagnostics"][0]["log_loss"], changed["fold_diagnostics"][0]["log_loss"])
        self.assertEqual(baseline["fold_diagnostics"][1], changed["fold_diagnostics"][1])
        self.assertEqual(baseline["oos_predictions"], changed["oos_predictions"])

    def test_folds_enforce_minimum_train_and_nonoverlap(self):
        p, x, y = self.signal()
        for folds in (None, [], iter(())):
            cold = fit_residual_model(p, x, y, folds=folds)
            self.assertEqual(cold["fit_status"], "cold_start")
            self.assertEqual(cold["diagnostics"]["diagnostic_state"], "COLD_START")
        for bad in (
            [(range(79), range(80, 100))], [(range(81), range(80, 100))],
            [(range(80), [100, 100])], [(range(80), [160])],
            [(range(80), [81]), (range(80), [81])],
            [(range(80), [81]), (range(3, 83), [84])],
        ):
            with self.subTest(folds=bad), self.assertRaisesRegex(ValueError, "fold"):
                fit_residual_model(p, x, y, folds=bad)

    def test_failed_optimizer_cannot_return_usable_parameters_or_probabilities(self):
        p, x, y = self.signal()

        def stop_early(*args, **kwargs):
            return minimize(*args, **dict(kwargs, options={"maxiter": 0}))

        with patch("engines.residual_model.scipy_minimize", stop_early):
            state = fit_residual_model(p, x, y, folds=_folds(160), fixed_lambda=.1)
        self.assertEqual(state["fit_status"], "not_converged")
        self.assertEqual(state["diagnostics"]["diagnostic_state"], "NOT_CONVERGED")
        self.assertTrue(state["diagnostics"]["reasons"])
        self.assertTrue(state["fold_diagnostics"][0]["candidates"][0]["message"])
        self.assertIsNone(state["beta_raw"])
        self.assertEqual(state["oos_predictions"], [])
        self.assertEqual(predict_residual_1x2(p[0], {}, state)["status"], "cold_start")

    def test_unrounded_candidate_ranks_even_a_sub_nanopoint_lead(self):
        prior = [.375, .375, .25]
        state = {"active_dim": 8, "alpha_raw": [0, 1e-10, 0], "beta_raw": [[0] * 8] * 3}
        pred = predict_residual_1x2(prior, {}, state)
        self.assertEqual(pred["residual_top1_class"], "D")
        self.assertTrue(pred["residual_vs_raw_reversal"])
        self.assertGreater(pred["residual_probs"][1], pred["residual_probs"][0])
        self.assertLess(pred["residual_probs"][1] - pred["residual_probs"][0], 1e-9)

    def test_exact_tie_after_canonical_inversion_uses_hda_order(self):
        prior = [.25, .25, .50]
        state = {"active_dim": 8, "coordinate_frame": "fav_draw_dog",
                 "alpha_raw": [-math.log(p) for p in prior[::-1]], "beta_raw": [[0] * 8] * 3}
        pred = predict_residual_1x2(prior, {}, state)
        self.assertEqual(pred["residual_probs"], [1 / 3] * 3)
        self.assertEqual(pred["residual_top1_class"], "H")
        self.assertTrue(pred["residual_vs_raw_reversal"])

    def test_zero_shift_and_cold_start_keep_full_prior_precision(self):
        prior = [.375 - 2 ** -30, .25, .375 + 2 ** -30]
        state = {"active_dim": 8, "coordinate_frame": "fav_draw_dog",
                 "alpha_raw": [0] * 3, "beta_raw": [[0] * 8] * 3}
        for model in (state, None):
            with self.subTest(model=bool(model)):
                pred = predict_residual_1x2(prior, {}, model)
                self.assertEqual(pred["residual_probs"], prior)
                self.assertEqual(pred["residual_top1_class"], "A")
        fitted = fit_residual_model([prior] * 100, [[0.0] * 14] * 100, ["D"] * 100,
                                    folds=[(range(80), range(80, 100))], fixed_lambda=.1)
        self.assertEqual(fitted["oos_predictions"][0]["probs"], prior)

    def test_invalid_class_count_refuses_malformed_weights(self):
        state = {"active_dim": 8, "alpha_raw": [0] * 3, "beta_raw": [[0] * 8] * 3}
        for key in ("alpha_raw", "beta_raw"):
            for n in (2, 4):
                with self.subTest(key=key, n=n):
                    malformed = {**state, key: [state[key][0]] * n}
                    result = predict_residual_1x2([.25, .25, .5], {}, malformed)
                    self.assertEqual(result["status"], "error")
                    self.assertEqual(result["error"]["error_code"], "INVALID_RESIDUAL_STATE")

    def test_legacy_weights_are_readable_without_restoring_legacy_authority(self):
        for dim, extra in ((8, 0), (10, 1)):
            state = {"active_dim": dim, "alpha_raw": [0, 0, 1], "beta_raw": [[0] * (dim + extra)] * 3,
                     "coordinate_frame": "fav_draw_dog", "health_state": "CONVERGED_HEALTHY",
                     "residual_feedback_eligible": True}
            pred = predict_residual_1x2([.23, .25, .52], {}, state)
            self.assertEqual(pred["status"], "ok")
            self.assertGreater(pred["residual_probs"][0], .23)
            self.assertEqual(pred["residual_health_state"], "UNVERIFIED")
            self.assertFalse(pred["residual_feedback_eligible"])


class TestFeatureExtractorCausalAndRealDb(unittest.TestCase):
    def test_parse_line_value_formats(self) -> None:
        self.assertAlmostEqual(parse_line_value("0.75"), 0.75)
        self.assertAlmostEqual(parse_line_value("-0.25"), -0.25)
        self.assertAlmostEqual(parse_line_value("0.5/1"), 0.75)
        self.assertAlmostEqual(parse_line_value("-0.5/1"), -0.75)
        self.assertAlmostEqual(parse_line_value("-0/0.5"), -0.25)
        self.assertAlmostEqual(parse_line_value("2.5/3"), 2.75)
        self.assertAlmostEqual(parse_line_value("半球"), 0.5)
        self.assertAlmostEqual(parse_line_value("受平/半"), -0.25)

    def test_db_prematch_causal_isolation_and_online_isomorphism(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_clean = pathlib.Path(td) / "clean.db"
            db_live = pathlib.Path(td) / "with_live.db"
            _build_synthetic_match_db(db_clean, inject_live_rows=False)
            _build_synthetic_match_db(db_live, inject_live_rows=True)

            res_clean = extract_features_from_db(db_clean)
            res_live = extract_features_from_db(db_live)

            # Live / post-kickoff rows MUST be 100% excluded (byte-for-byte identical features & market_probs)
            self.assertEqual(res_clean["market_probs"], res_live["market_probs"])
            self.assertEqual(res_clean["features_dict"], res_live["features_dict"])
            self.assertEqual(res_clean["vector_10"], res_live["vector_10"])
            self.assertEqual(res_clean["raw_tri_market_features"], res_live["raw_tri_market_features"])

            # Verify zero -wal / -shm sidecars created by read-only extraction
            self.assertFalse(pathlib.Path(f"{db_clean}-wal").exists())
            self.assertFalse(pathlib.Path(f"{db_clean}-shm").exists())

            # Verify physical direction signs
            raw = res_clean["raw_tri_market_features"]
            self.assertAlmostEqual(raw["ah_line_open"], -0.25)
            self.assertAlmostEqual(raw["ah_line_latest"], -0.50)
            self.assertAlmostEqual(res_clean["features_dict"]["ah_line_shift"], 0.25)  # Home fav deepened -0.25 -> -0.50
            self.assertAlmostEqual(res_clean["features_dict"]["ou_line_shift"], -0.25)  # O/U dropped 2.5 -> 2.25
            self.assertAlmostEqual(res_clean["features_dict"]["ah_fav_low_water_ratio"], 1.0)  # 7/7 low water
            self.assertGreater(res_clean["features_dict"]["shallow_draw_lock_interaction"], 0.0)

            # Verify 100% isomorphism with online vectorize_market_features
            vec10_online = vectorize_market_features(raw, active_dim=10, probs=res_clean["market_probs"])
            vec8_online = vectorize_market_features(raw, active_dim=8, probs=res_clean["market_probs"])
            self.assertEqual(vec10_online, res_clean["vector_10"])
            self.assertEqual(vec8_online, res_clean["vector_10"][:8])

    def test_real_historical_db_readonly_smoke(self) -> None:
        repo_root = _MCP_ROOT.parents[1]
        real_db = repo_root / "data" / "2026-12-07" / "2993887.db"
        if not real_db.is_file():
            self.skipTest(f"Real historical fixture not present: {real_db}")

        stat_before = real_db.stat()
        wal_path = pathlib.Path(f"{real_db}-wal")
        shm_path = pathlib.Path(f"{real_db}-shm")
        self.assertFalse(wal_path.exists())
        self.assertFalse(shm_path.exists())

        res = extract_features_from_db(real_db)

        stat_after = real_db.stat()
        self.assertEqual(stat_before.st_mtime_ns, stat_after.st_mtime_ns)
        self.assertEqual(stat_before.st_size, stat_after.st_size)
        self.assertFalse(wal_path.exists())
        self.assertFalse(shm_path.exists())

        # Verify probabilities & physical lines match 2993887 (Fiorentina vs Cagliari: ~55.7%/24.4%/19.9%, -0.75, 2.75)
        probs = res["market_probs"]
        self.assertAlmostEqual(sum(probs), 1.0, places=5)
        self.assertTrue(0.50 <= probs[0] <= 0.62)
        self.assertEqual(len(res["vector_10"]), 10)
        self.assertTrue(all(math.isfinite(v) for v in res["vector_10"]))
        self.assertEqual(set(res["features_dict"].keys()), set(FEATURE_NAMES_14))

        raw = res["raw_tri_market_features"]
        self.assertAlmostEqual(raw["ah_line_latest"], -0.75, places=2)
        self.assertAlmostEqual(raw["ou_line"], 2.75, places=2)
        # 100% online isomorphism on real match data
        self.assertEqual(
            vectorize_market_features(raw, active_dim=10, probs=probs),
            res["vector_10"],
        )


class TestConformalResidualMcpIntegration(unittest.TestCase):
    @staticmethod
    def _make_conformal_records(n: int):
        base = datetime(2026, 10, 1, 18, 0, tzinfo=timezone(timedelta(hours=8)))
        recs = []
        for i in range(n):
            dt = base + timedelta(days=i // 2, hours=(i % 2) * 3)
            recs.append({
                "match_id": str(4100000 + i),
                "result_available_at": (dt + timedelta(hours=2)).isoformat(),
                "sales_date": dt.strftime("%Y-%m-%d"),
                "kickoff_at": dt.isoformat(),
                "cutoff_time": (dt - timedelta(hours=3)).isoformat(),
                "league": "测试甲",
                "probs": [0.60, 0.24, 0.16],
                "outcome": "H" if (i % 5) < 3 else ("D" if (i % 5) == 3 else "A"),
                "source_card": f"data/{dt.strftime('%Y-%m-%d')}/cards/{4100000 + i}.yaml",
            })
        return recs

    def test_conformal_predict_1x2_backward_compat_and_residual_injection(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "conformal_calibration.jsonl"
            state_path = pathlib.Path(td) / "residual_model_state.json"

            recs = self._make_conformal_records(60)
            rec_out = _SERVER.conformal_record_outcomes(recs, ledger_path=str(ledger))
            self.assertEqual(rec_out["status"], "ok")

            cutoff = "2026-12-01T12:00:00+08:00"
            # 1. Omitting market_features -> 100% backward-compatible payload (no residual_model key)
            base_res = _SERVER.conformal_predict_1x2([0.55, 0.26, 0.19], cutoff_time=cutoff, ledger_path=str(ledger))
            self.assertEqual(base_res["status"], "ok")
            self.assertNotIn("residual_model", base_res)

            # 2. Passing market_features with no state file -> clean COLD_START fallback
            mf = {
                "delta_p_fav_full": 0.04,
                "delta_p_fav_3h": 0.02,
                "lead_lag_gap": 0.015,
                "ah_line_open": -0.25,
                "ah_line_latest": -0.50,
                "ah_fair_water_gap": -0.06,
                "ah_fav_low_water_count": 6,
                "ou_line": 2.25,
                "ou_line_open": 2.50,
                "ou_under_water": 0.84,
                "draw_odds_top5": 3.15,
                "euro_dispersion_pp": 1.2,
            }
            cold_res = _SERVER.conformal_predict_1x2(
                [0.55, 0.26, 0.19],
                cutoff_time=cutoff,
                ledger_path=str(ledger),
                market_features=mf,
            )
            self.assertEqual(cold_res["status"], "ok")
            self.assertIn("residual_model", cold_res)
            self.assertEqual(cold_res["residual_model"]["residual_health_state"], "COLD_START")
            self.assertFalse(cold_res["residual_model"]["residual_feedback_eligible"])
            self.assertEqual(cold_res["residual_model"]["residual_probs"], [0.55, 0.26, 0.19])

            # 3. A fitted candidate remains unverified after serialization and inference.
            mkt_p, X, y_str = _generate_synthetic_dataset(220, seed=42, signal_strength=1.1, dim=10)
            trained = fit_residual_model(mkt_p, X, y_str, folds=_folds(220))
            save_residual_state(trained, state_path)
            loaded = load_residual_state(state_path)
            self.assertIsNotNone(loaded)

            live_res = _SERVER.conformal_predict_1x2(
                [0.55, 0.26, 0.19],
                cutoff_time=cutoff,
                ledger_path=str(ledger),
                market_features=mf,
                residual_state_path=str(state_path),
            )
            self.assertEqual(live_res["status"], "ok")
            rm = live_res["residual_model"]
            self.assertEqual(rm["status"], "ok")
            self.assertAlmostEqual(sum(rm["residual_probs"]), 1.0, places=5)
            self.assertIn(rm["residual_top1_class"], ("H", "D", "A"))
            self.assertEqual(rm["active_dim"], 10)
            self.assertIn(rm["selected_lambda"], LAMBDA_GRID)
            self.assertEqual(rm["residual_health_state"], "UNVERIFIED")
            self.assertFalse(rm["residual_feedback_eligible"])

    def test_nonfav_fork_causal_fit_symmetry_embargo_and_conformal_hook(self) -> None:
        import json
        import random
        from engines.residual_model import fit_nonfav_fork_model, predict_nonfav_fork

        rng = random.Random(2026)
        base = datetime(2026, 9, 1, 18, 0, tzinfo=timezone(timedelta(hours=8)))
        rows = []
        for i in range(70):
            ko = base + timedelta(days=i)
            cutoff = ko - timedelta(hours=3)
            res_at = ko + timedelta(hours=2)
            home_fav = (i % 2 == 0)
            p_fav = 0.50 + 0.08 * rng.random()
            p_draw = 0.22 + 0.08 * rng.random()
            p_dog = 1.0 - p_fav - p_draw
            mp = [p_fav, p_draw, p_dog] if home_fav else [p_dog, p_draw, p_fav]
            ah_shift = 0.0 if (i % 3 != 0) else -0.25
            d_fav = rng.uniform(-0.08, 0.04)
            d_draw = rng.uniform(-0.02, 0.05)
            d_dog = -(d_fav + d_draw)
            ah_flat = 1.0 if abs(ah_shift) < 0.01 else 0.0
            flow_diff = d_draw - d_dog
            true_logit = math.log(p_draw / p_dog) + 0.85 * (ah_flat - 0.5) + 12.0 * flow_diff
            p_d_true = 1.0 / (1.0 + math.exp(-true_logit))
            is_draw = rng.random() < p_d_true
            outcome = "D" if is_draw else ("A" if home_fav else "H")
            v14 = [None] * 14
            v14[0] = d_fav
            v14[3] = ah_shift
            v14[11] = d_draw
            rows.append({
                "match_id": str(5100000 + i),
                "sales_date": ko.strftime("%Y-%m-%d"),
                "kickoff_at": ko.isoformat(),
                "cutoff_time": cutoff.isoformat(),
                "result_available_at": res_at.isoformat(),
                "market_probs": mp,
                "outcome": outcome,
                "vector_14": v14,
            })

        # 1. Causal fit on genuine signal passes strict OOS Brier + LogLoss gate
        fork_state = fit_nonfav_fork_model(rows)
        self.assertEqual(fork_state["status"], "ok")
        self.assertTrue(fork_state["causal_ok"])
        self.assertTrue(fork_state["eligible"], fork_state)
        self.assertLess(fork_state["brier_delta"], 0.0)
        self.assertLess(fork_state["logloss_delta"], 0.0)
        self.assertGreaterEqual(fork_state["n_oos"], 25)
        # Pure JSON roundtrip
        fork_state = json.loads(json.dumps(fork_state, allow_nan=False))

        # 2. Exact H/A symmetry
        mf_home = {"ah_line_open": -0.25, "ah_line_latest": -0.25, "delta_p_fav_full": -0.04, "delta_p_draw_full": 0.03}
        mf_away = {"ah_line_open": 0.25, "ah_line_latest": 0.25, "delta_p_fav_full": -0.04, "delta_p_draw_full": 0.03}
        future_cutoff = (base + timedelta(days=90)).isoformat()
        pred_h = predict_nonfav_fork([0.52, 0.24, 0.24], mf_home, fork_state, cutoff_time=future_cutoff)
        pred_a = predict_nonfav_fork([0.24, 0.24, 0.52], mf_away, fork_state, cutoff_time=future_cutoff)
        self.assertEqual(pred_h["status"], "ok")
        self.assertEqual(pred_a["status"], "ok")
        self.assertAlmostEqual(pred_h["p_draw_given_nonfav"], pred_a["p_draw_given_nonfav"], places=12)
        self.assertEqual(pred_h["dog_class"], "A")
        self.assertEqual(pred_a["dog_class"], "H")

        # 3. Strict 3h causal embargo enforcement
        early_cutoff = (base + timedelta(days=40)).isoformat()
        pred_embargo = predict_nonfav_fork([0.52, 0.24, 0.24], mf_home, fork_state, cutoff_time=early_cutoff)
        self.assertEqual(pred_embargo["status"], "causal_cutoff_fallback")
        self.assertAlmostEqual(pred_embargo["p_draw_given_nonfav"], 0.5, places=6)

        # 4. Negative gate on pure well-calibrated market null (zero feature signal) -> eligible=False
        null_rng = random.Random(999)
        noise_rows = []
        for r in rows:
            mp = r["market_probs"]
            p_fav_is_h = mp[0] >= mp[2]
            p_dog = mp[2] if p_fav_is_h else mp[0]
            p_d_mkt = mp[1] / (mp[1] + p_dog)
            out_null = "D" if null_rng.random() < p_d_mkt else ("A" if p_fav_is_h else "H")
            noise_rows.append(dict(r, outcome=out_null))
        noise_state = fit_nonfav_fork_model(noise_rows)
        self.assertFalse(noise_state["eligible"], noise_state)

        # 5. Zero-extra-roundtrip conformal_predict_1x2 hook
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "conformal_calibration.jsonl"
            state_path = pathlib.Path(td) / "residual_model_state.json"
            _SERVER.conformal_record_outcomes(self._make_conformal_records(60), ledger_path=str(ledger))
            save_residual_state({"fit_status": "cold_start", "nonfav_fork": fork_state}, state_path)
            out = _SERVER.conformal_predict_1x2(
                [0.52, 0.24, 0.24],
                cutoff_time=future_cutoff,
                ledger_path=str(ledger),
                market_features=mf_home,
                residual_state_path=str(state_path),
            )
            self.assertEqual(out["status"], "ok")
            self.assertIn("nonfav_fork", out)
            self.assertEqual(out["nonfav_fork"]["status"], "ok")
            self.assertTrue(out["nonfav_fork"]["eligible"])


if __name__ == "__main__":
    unittest.main()
