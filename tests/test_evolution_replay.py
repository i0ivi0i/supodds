"""End-to-end causal replay (U6 / Gate G6) & full-corpus Walk-Forward verification suite (U9 / Gate G9).

Strict isolation invariants:
- NEVER mutates live `data/residual_*`, `data/*.db`, `data/*.jsonl`, or `skills/deep-analysis/wiki/`.
- Any bootstrap or file-writing test writes exclusively inside pytest `tmp_path`.
- Verifies zero `-wal`/`-shm` SQLite sidecars and unchanged `.db` stats before/after Walk-Forward.
"""

from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys
import time
from datetime import timedelta
from typing import Any, Dict, List, Tuple

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SUPODDS_ROOT = REPO_ROOT / "MCP" / "supodds-mcp"
if str(SUPODDS_ROOT) not in sys.path:
    sys.path.insert(0, str(SUPODDS_ROOT))

from engines.bayesian import BayesianTrackerEngine  # noqa: E402
from engines.common import CLASSES, load_ledger, parse_timestamp  # noqa: E402
from engines.conformal import ConformalEngine  # noqa: E402
from engines.diagnostics import HEALTH_STATES  # noqa: E402
from engines.residual_model import load_residual_state, predict_residual_1x2  # noqa: E402
from engines.walkforward import (  # noqa: E402
    bootstrap_residual_state,
    discover_settled_db_samples,
    run_walkforward_backtest,
)
from server import conformal_predict_1x2  # noqa: E402

CONFORMAL_LEDGER = REPO_ROOT / "data" / "conformal_calibration.jsonl"
BAYESIAN_LEDGER = REPO_ROOT / "data" / "bayesian_tracker.jsonl"
OKF_SCRIPT = REPO_ROOT / "skills" / "post-review" / "scripts" / "okf_lifecycle.py"


def _multiclass_brier(probs: List[float], outcome: str) -> float:
    y_idx = CLASSES.index(outcome)
    return sum((float(probs[k]) - (1.0 if k == y_idx else 0.0)) ** 2 for k in range(3))


def _multiclass_logloss(probs: List[float], outcome: str) -> float:
    y_idx = CLASSES.index(outcome)
    return -math.log(max(float(probs[y_idx]), 1e-15))


def _snapshot_db_files(data_root: pathlib.Path) -> Tuple[Dict[str, Tuple[int, int]], List[str]]:
    stats: Dict[str, Tuple[int, int]] = {}
    sidecars: List[str] = []
    for p in sorted(data_root.rglob("*.db*")):
        rel = p.relative_to(data_root).as_posix()
        if p.name.endswith((".db-wal", ".db-shm")):
            sidecars.append(rel)
        elif p.suffix == ".db":
            st = p.stat()
            stats[rel] = (st.st_mtime_ns, st.st_size)
    return stats, sidecars


@pytest.fixture(scope="module")
def _walkforward_bundle() -> Dict[str, Any]:
    """Run one read-only Walk-Forward pass over the real corpus with before/after `.db` integrity audit."""
    data_root = REPO_ROOT / "data"
    before_stats, before_sidecars = _snapshot_db_files(data_root)
    disc = discover_settled_db_samples(REPO_ROOT)
    report = run_walkforward_backtest(REPO_ROOT, _preloaded_discovery=disc)
    after_stats, after_sidecars = _snapshot_db_files(data_root)
    return {
        "before_stats": before_stats,
        "before_sidecars": before_sidecars,
        "after_stats": after_stats,
        "after_sidecars": after_sidecars,
        "discovery": disc,
        "report": report,
    }


# ---------------------------------------------------------------------------
# U6 / Gate G6: Historical 123-match causal replay & honest OKF backfill
# ---------------------------------------------------------------------------


def test_causal_123_replay_brier_logloss_and_no_leak() -> None:
    """Replay real conformal (>=123) & bayesian (>=372) ledgers causally; verify zero leak & Brier/LogLoss guard."""
    c_rows, c_err = load_ledger(CONFORMAL_LEDGER)
    assert c_err is None
    assert len(c_rows) >= 123

    b_rows, b_err = load_ledger(BAYESIAN_LEDGER)
    assert b_err is None
    assert len(b_rows) >= 372

    # 1. Verify strict prematch causality on every Bayesian ledger row
    for br in b_rows:
        ko = parse_timestamp(br.get("kickoff_at"))
        ct = parse_timestamp(br.get("cutoff_time"))
        assert ko is not None and ct is not None
        assert ct < ko, f"Bayesian row {br.get('match_id')} violates cutoff_time < kickoff_at"

    # Spot-check Bayesian select_playbooks causal isolation on an interior cutoff
    mid_row = c_rows[len(c_rows) // 2]
    sel = BayesianTrackerEngine.select_playbooks(
        candidate_ids=["playbooks/price-over-handicap.md", "playbooks/reverse-inducement.md"],
        context_bucket="top5:mid",
        cutoff_time=str(mid_row["kickoff_at"]),
        ledger_path=str(BAYESIAN_LEDGER),
        mode="advisory_lookup",
    )
    assert sel["status"] == "ok"

    # 2. Verify unsmoothed VA eliminates the Laplace singleton wall on extreme-favorite odds
    extreme_res = ConformalEngine.predict_1x2(
        probs=[0.015, 0.055, 0.93],
        cutoff_time="2026-12-08T12:00:00+08:00",
        ledger_path=str(CONFORMAL_LEDGER),
    )
    assert extreme_res["status"] == "ok"
    va_ext = extreme_res["venn_abers"]
    assert va_ext["status"] == "ok"
    assert va_ext["va_calibrated_probs"] is not None
    assert abs(sum(va_ext["va_calibrated_probs"]) - 1.0) < 1e-4
    # Unsmoothed PAV keeps extreme favorite high instead of collapsing to Laplace ~0.52 wall
    assert va_ext["va_calibrated_probs"][2] > 0.70

    # 3. Strict causal replay across all >= 123 settled matches
    ordered = sorted(c_rows, key=ConformalEngine.sort_key)
    raw_brier_sum = 0.0
    raw_ll_sum = 0.0
    gated_brier_sum = 0.0
    gated_ll_sum = 0.0
    n_scored = 0
    n_va_ready = 0

    for row in ordered:
        ko_str = str(row["kickoff_at"])
        ko_dt = parse_timestamp(ko_str)
        assert ko_dt is not None

        # Explicit zero-future-leakage check on causal calibration slice
        priors = ConformalEngine._filter_causal(ordered, ko_dt, None)
        deadline = ko_dt - timedelta(hours=3)
        for pr in priors:
            p_ko = parse_timestamp(pr.get("kickoff_at"))
            assert p_ko is not None and p_ko <= deadline
            assert pr["match_id"] != row["match_id"]

        res = ConformalEngine.predict_1x2(
            probs=row["probs"],
            cutoff_time=ko_str,
            ledger_path=str(CONFORMAL_LEDGER),
        )
        assert res["status"] in ("ok", "insufficient_calibration")

        raw_p = [float(x) for x in row["probs"]]
        raw_tot = sum(raw_p)
        raw_p = [x / raw_tot for x in raw_p]
        outcome = str(row["outcome"])

        va_block = res["venn_abers"]
        if va_block["status"] == "ok":
            n_va_ready += 1
            assert va_block["va_calibrated_probs"] is not None
            assert abs(sum(va_block["va_calibrated_probs"]) - 1.0) < 1e-4

        if va_block.get("va_primary_feedback_eligible") is True and va_block.get("va_calibrated_probs"):
            gated_p = [float(x) for x in va_block["va_calibrated_probs"]]
        else:
            gated_p = raw_p

        raw_brier_sum += _multiclass_brier(raw_p, outcome)
        raw_ll_sum += _multiclass_logloss(raw_p, outcome)
        gated_brier_sum += _multiclass_brier(gated_p, outcome)
        gated_ll_sum += _multiclass_logloss(gated_p, outcome)
        n_scored += 1

    assert n_scored >= 123
    assert n_va_ready >= 50

    raw_oo_epc_brier = raw_brier_sum / n_scored
    raw_oo_epc_log_loss = raw_ll_sum / n_scored
    gated_brier = gated_brier_sum / n_scored
    gated_log_loss = gated_ll_sum / n_scored

    assert gated_brier <= raw_oo_epc_brier + 1e-12
    assert gated_log_loss <= raw_oo_epc_log_loss + 1e-12


def test_causal_123_backfill_and_okf_gates() -> None:
    """Verify read-only OKF status-summary, strict validate, and H2 leak audit on live repo after U6 backfill."""
    # 1. --status-summary (read-only)
    p_sum = subprocess.run(
        [sys.executable, str(OKF_SCRIPT), "--status-summary"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert p_sum.returncode == 0, f"--status-summary failed: {p_sum.stderr}\n{p_sum.stdout}"
    summary = json.loads(p_sum.stdout)
    assert summary["status"] == "ok"
    assert summary["draft_count"] >= 9
    assert summary["human_reviewed_auto_forged"] == 0
    assert summary["playbook_trust_by_path"]["playbooks/late-whipsaw-wash.md"] == "unverified"
    assert len(summary["playbooks_machine_confirmed"]) > 1
    assert summary["anti_laundering_parity"] is True

    # 2. --validate (read-only)
    p_val = subprocess.run(
        [sys.executable, str(OKF_SCRIPT), "--validate"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert p_val.returncode == 0, f"--validate failed: {p_val.stderr}\n{p_val.stdout}"
    val = json.loads(p_val.stdout)
    assert val["passed"] is True
    assert val["files_checked"] >= 55
    assert val["errors"] == 0
    assert val["warnings"] == 0

    # 3. --audit-leaks (read-only)
    p_leak = subprocess.run(
        [sys.executable, str(OKF_SCRIPT), "--audit-leaks"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert p_leak.returncode == 0, f"--audit-leaks failed: {p_leak.stderr}\n{p_leak.stdout}"
    leaks = json.loads(p_leak.stdout)
    assert leaks["leak_count"] == 0


# ---------------------------------------------------------------------------
# U9 / Gate G9: Full-corpus Walk-Forward backtest, dual guard & bootstrap
# ---------------------------------------------------------------------------


def test_walkforward_full_corpus_readonly_and_leak_free(_walkforward_bundle: Dict[str, Any]) -> None:
    """Verify full-corpus Walk-Forward extracts >= 200 matches, obeys 3h causality per fold, and never mutates .db."""
    report = _walkforward_bundle["report"]
    assert report["status"] == "ok"
    assert report["n_db_total"] >= 251
    assert report["n_wf"] >= 200
    assert report["n_sales_dates"] >= 25
    assert report["all_folds_causal"] is True

    folds = report["folds"]
    assert len(folds) == report["n_sales_dates"]
    for fold in folds:
        assert fold["causal_ok"] is True
        if fold["n_train"] > 0:
            tr_max = parse_timestamp(fold["train_max_kickoff"])
            te_min = parse_timestamp(fold["test_min_kickoff"])
            assert tr_max is not None and te_min is not None
            assert tr_max <= te_min - timedelta(hours=3)
            assert fold["gap_hours"] is not None and fold["gap_hours"] >= 3.0 - 1e-6

    # Read-only SQLite integrity: zero -wal/-shm sidecars and zero mtime/size changes across all .db files
    assert _walkforward_bundle["before_sidecars"] == []
    assert _walkforward_bundle["after_sidecars"] == []
    assert _walkforward_bundle["before_stats"] == _walkforward_bundle["after_stats"]


def test_walkforward_full_slate_dual_guard_and_high_conviction(_walkforward_bundle: Dict[str, Any]) -> None:
    """Verify full-slate gated Brier/LogLoss non-degradation, CORP MCB/DSC identity, health state & HC track."""
    report = _walkforward_bundle["report"]
    assert report["walkforward_gate_passed"] is True

    mkt = report["market"]
    res_raw = report["residual_raw"]
    res_gated = report["residual_gated"]
    va_gated = report["va_gated"]

    # Hard KD5 full-slate dual guard
    assert res_gated["brier"] <= mkt["brier"] + 1e-12
    assert res_gated["log_loss"] <= mkt["log_loss"] + 1e-12
    assert va_gated["brier"] <= mkt["brier"] + 1e-12
    assert va_gated["log_loss"] <= mkt["log_loss"] + 1e-12

    # Honest raw metrics also present and finite
    assert 0.0 < res_raw["brier"] < 2.0
    assert 0.0 < res_raw["log_loss"] < 3.0
    assert isinstance(res_raw["n_discordant"], int)
    assert res_raw["e_ab_pos"] > 0.0

    # Valid summed 3-class CORP MCB/DSC/UNC decomposition
    for key in ("market", "residual_raw", "residual_gated"):
        corp = report["corp_mcb_dsc"][key]
        assert corp["identity_error"] < 1e-9
        assert corp["mcb"] >= 0.0
        assert corp["dsc"] >= 0.0
        assert corp["unc"] > 0.0
        assert abs(corp["brier"] - (corp["mcb"] - corp["dsc"] + corp["unc"])) < 1e-5

    # Ternary health state, d=8 -> d=10 transition, and parameter drift history
    assert report["health_state"] in HEALTH_STATES
    assert report["dim_transition_8_to_10"] is True
    assert report["param_drift_l2_last"] is not None
    assert len(report["param_drift_history"]) >= 1

    # Read-only high-conviction auxiliary track
    hc = report["high_conviction_track"]
    assert hc["n_hc"] > 0
    assert 0.0 < hc["coverage_ratio"] < 1.0
    assert hc["market_hit_rate"] is not None
    assert hc["residual_gated_hit_rate"] is not None


def test_walkforward_bootstrap_and_prematch_inference_latency(
    tmp_path: pathlib.Path,
    _walkforward_bundle: Dict[str, Any],
) -> None:
    """Bootstrap residual state strictly into tmp_path and verify < 50 ms prematch conformal_predict_1x2 inference."""
    feat_out = tmp_path / "residual_features.jsonl"
    state_out = tmp_path / "residual_model_state.json"

    boot_res = bootstrap_residual_state(
        REPO_ROOT,
        features_output_path=feat_out,
        state_output_path=state_out,
    )
    assert boot_res["status"] == "ok"
    assert boot_res["walkforward_gate_passed"] is True
    assert feat_out.is_file()
    assert state_out.is_file()

    # Verify persisted residual_features.jsonl has >= 200 rows, sorted, zero scorelines/team names
    feat_rows, f_err = load_ledger(feat_out)
    assert f_err is None
    assert len(feat_rows) >= 200
    allowed_keys = {
        "match_id",
        "sales_date",
        "kickoff_at",
        "cutoff_time",
        "market_probs",
        "outcome",
        "vector_10",
        "source_db",
    }
    for row in feat_rows:
        assert set(row.keys()) == allowed_keys
        assert len(row["vector_10"]) == 10
        assert row["outcome"] in CLASSES

    state = json.loads(state_out.read_text(encoding="utf-8"))
    assert state["n_train"] >= 200
    assert state["active_dim"] == 10
    assert state["health_state"] in HEALTH_STATES
    assert isinstance(state["alpha_raw"], list) and len(state["alpha_raw"]) == 3
    assert isinstance(state["beta_raw"], list) and len(state["beta_raw"]) == 3

    sample_features = {
        "ou_line": 2.5,
        "ou_line_open": 2.5,
        "ou_under_water": 0.90,
        "draw_odds_top5": 3.40,
        "ah_line_latest": -0.5,
        "ah_line_open": -0.5,
        "ah_fav_low_water_count": 4,
        "ah_fair_water_gap": -0.02,
        "delta_p_fav_full": 0.015,
        "delta_p_fav_3h": 0.006,
        "lead_lag_gap": 0.004,
        "euro_dispersion_pp": 0.85,
    }

    # 1. Verify full default ledger integration with bootstrapped residual_model_state.json
    # Derive cutoff dynamically past state["max_kickoff_at"] + 4h so newly settled match days never trip causal guard
    from datetime import datetime, timedelta
    _max_ko = datetime.fromisoformat(state["max_kickoff_at"])
    _live_cutoff = (_max_ko + timedelta(hours=4)).isoformat()

    full_pred = conformal_predict_1x2(
        probs=[0.46, 0.28, 0.26],
        cutoff_time=_live_cutoff,
        ledger_path=str(CONFORMAL_LEDGER),
        market_features=sample_features,
        residual_state_path=str(state_out),
    )
    assert full_pred["status"] == "ok"
    assert full_pred["venn_abers"]["status"] == "ok"
    assert full_pred["residual_model"]["status"] == "ok"
    assert abs(sum(full_pred["residual_model"]["residual_probs"]) - 1.0) < 1e-4

    # 2. Verify prematch conformal_predict_1x2 + residual inference latency < 50 ms
    t0 = time.perf_counter()
    pred = conformal_predict_1x2(
        probs=[0.46, 0.28, 0.26],
        cutoff_time=_live_cutoff,
        window_size=50,
        ledger_path=str(CONFORMAL_LEDGER),
        market_features=sample_features,
        residual_state_path=str(state_out),
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    assert pred["status"] == "ok"
    rm = pred["residual_model"]
    assert rm["status"] == "ok"
    assert len(rm["residual_probs"]) == 3
    assert abs(sum(rm["residual_probs"]) - 1.0) < 1e-4
    assert rm["residual_top1_class"] in CLASSES
    assert rm["residual_health_state"] in HEALTH_STATES
    assert elapsed_ms < 50.0, f"Prematch conformal_predict_1x2 took {elapsed_ms:.2f} ms (>= 50 ms SLA)"

    # 3. Verify direct residual state load + inference stays ultra-fast (< 10 ms)
    t_res0 = time.perf_counter()
    loaded_state = load_residual_state(state_out)
    direct_res = predict_residual_1x2([0.46, 0.28, 0.26], sample_features, loaded_state)
    res_ms = (time.perf_counter() - t_res0) * 1000.0
    assert direct_res["status"] == "ok"
    assert abs(sum(direct_res["residual_probs"]) - 1.0) < 1e-4
    assert res_ms < 10.0, f"Direct residual inference took {res_ms:.2f} ms (>= 10 ms)"
