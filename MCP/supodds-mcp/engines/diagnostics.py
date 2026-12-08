"""CORP Isotonic PAV MCB/DSC/UNC Decomposition and Ternary Anti-Degradation Health Diagnostics.

Mathematical alignment:
- Dimitriadis, Gneiting & Jordan (2021), *Stable reliability diagrams for probabilistic classifiers*, PNAS 118(8).
- Local SSOT: `skills/deep-analysis/wiki/evaluation/corp-calibration-decomposition.md`.
- Summed 3-class Brier score in `[0, 2]`:
  `Brier = sum_k Brier_k == sum_k MCB_k - sum_k DSC_k + sum_k UNC_k` to `< 1e-9`.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from .common import CLASSES

try:
    import numpy as np
    from sklearn.isotonic import IsotonicRegression

    ML_DIAGNOSTICS_AVAILABLE = True
except ImportError:  # pragma: no cover - optional [ml] dependency graceful fallback
    np = None  # type: ignore[assignment]
    IsotonicRegression = None  # type: ignore[assignment]
    ML_DIAGNOSTICS_AVAILABLE = False

HEALTH_STATES: Tuple[str, ...] = (
    "COLD_START",
    "OVERFITTING_SIGNAL",
    "PARAM_OSCILLATION_ALERT",
    "UNDERFITTING_SIGNAL",
    "CONVERGED_HEALTHY",
)

DEFAULT_MIN_TRAIN_ACTIVE: int = 80
DEFAULT_MIN_EVAL_UNDERFIT: int = 120
DEFAULT_MCB_EXCESS_THRESHOLD: float = 0.045  # Summed [0, 2] scale (= 3 * 0.015 per class)
DEFAULT_SHRINKAGE_UNDERFIT_RATIO: float = 0.05
DEFAULT_DRIFT_ALERT_THRESHOLD: float = 0.05
DEFAULT_TRAILING_WINDOW: int = 30


def _parse_outcome_indices(outcomes: Sequence[Union[str, int]]) -> List[int]:
    out: List[int] = []
    for y in outcomes:
        if isinstance(y, (int, float)) and not isinstance(y, bool) and int(y) in (0, 1, 2):
            out.append(int(y))
        else:
            s = str(y).strip().upper()
            if s not in CLASSES:
                raise ValueError(f"Invalid 1X2 outcome {y!r}; expected one of H, D, A or 0, 1, 2.")
            out.append(CLASSES.index(s))
    return out


def _pav_isotonic_1d(x_vals: Sequence[float], y_vals: Sequence[float]) -> List[float]:
    """Exact 1D Pool-Adjacent-Violators isotonic regression on [0, 1] with exact tie pooling."""
    n = len(x_vals)
    if n == 0:
        return []
    if ML_DIAGNOSTICS_AVAILABLE and np is not None and IsotonicRegression is not None:
        x_arr = np.asarray(x_vals, dtype=np.float64)
        y_arr = np.asarray(y_vals, dtype=np.float64)
        if np.all(x_arr == x_arr[0]):
            mean_y = float(np.mean(y_arr))
            return [mean_y] * n
        iso = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip")
        c_hat = iso.fit_transform(x_arr, y_arr)
        return [float(v) for v in c_hat]

    # Exact pure-stdlib fallback PAV with tie grouping (maintains zero-residual CORP identity)
    grouped: Dict[float, List[Any]] = {}
    for idx, (xv, yv) in enumerate(zip(x_vals, y_vals)):
        grp = grouped.setdefault(float(xv), [0.0, 0, []])
        grp[0] += float(yv)
        grp[1] += 1
        grp[2].append(idx)

    stack: List[List[Any]] = []
    for xk in sorted(grouped.keys()):
        sy, cnt, idxs = grouped[xk]
        stack.append([sy, cnt, list(idxs)])
        while len(stack) >= 2:
            p_sy, p_cnt, p_idxs = stack[-2]
            c_sy, c_cnt, c_idxs = stack[-1]
            if (p_sy / p_cnt) > (c_sy / c_cnt):
                stack.pop()
                p_idxs.extend(c_idxs)
                stack[-1] = [p_sy + c_sy, p_cnt + c_cnt, p_idxs]
            else:
                break

    fitted = [0.0] * n
    for sy, cnt, idxs in stack:
        val = max(0.0, min(1.0, sy / cnt))
        for idx in idxs:
            fitted[idx] = val
    return fitted


def compute_corp_mcb_dsc(
    probs_list: Sequence[Sequence[float]],
    outcomes: Sequence[Union[str, int]],
) -> Dict[str, Any]:
    """Compute exact unbinned CORP Isotonic PAV MCB/DSC/UNC decomposition summed over {H, D, A}.

    Follows repo `[0, 2]` summed 3-class Brier convention:
    `brier == mcb - dsc + unc` (exact identity error `< 1e-9`).
    """
    n = len(probs_list)
    if n != len(outcomes):
        raise ValueError(f"Length mismatch: probs_list ({n}) != outcomes ({len(outcomes)})")

    if n == 0:
        empty_cls = {"brier": 0.0, "mcb": 0.0, "dsc": 0.0, "unc": 0.0}
        return {
            "n": 0,
            "brier": 0.0,
            "mcb": 0.0,
            "dsc": 0.0,
            "unc": 0.0,
            "log_loss": 0.0,
            "identity_error": 0.0,
            "per_class": {c: dict(empty_cls) for c in CLASSES},
        }

    y_idx = _parse_outcome_indices(outcomes)
    p_rows: List[List[float]] = []
    ll_sum = 0.0
    for i, raw_p in enumerate(probs_list):
        if len(raw_p) != 3:
            raise ValueError(f"probs_list[{i}] must have 3 elements, got {len(raw_p)}")
        p = [float(raw_p[0]), float(raw_p[1]), float(raw_p[2])]
        s = p[0] + p[1] + p[2]
        if s > 0.0 and abs(s - 1.0) > 1e-9:
            p = [v / s for v in p]
        p_rows.append(p)
        ll_sum += -math.log(max(p[y_idx[i]], 1e-15))

    per_class: Dict[str, Dict[str, float]] = {}
    brier_total = 0.0
    mcb_total = 0.0
    dsc_total = 0.0
    unc_total = 0.0

    for k, cname in enumerate(CLASSES):
        xk = [p_rows[i][k] for i in range(n)]
        yk = [1.0 if y_idx[i] == k else 0.0 for i in range(n)]
        ck = _pav_isotonic_1d(xk, yk)

        y_bar = sum(yk) / n
        s_raw = sum((xk[i] - yk[i]) ** 2 for i in range(n)) / n
        s_rc = sum((ck[i] - yk[i]) ** 2 for i in range(n)) / n
        s_mg = y_bar * (1.0 - y_bar)

        mcb_k = s_raw - s_rc
        dsc_k = s_mg - s_rc
        # Guard tiny -1e-16 IEEE-754 underflow without breaking exact identity
        if -1e-12 < mcb_k < 0.0:
            mcb_k = 0.0
        if -1e-12 < dsc_k < 0.0:
            dsc_k = 0.0

        per_class[cname] = {
            "brier": float(s_raw),
            "mcb": float(mcb_k),
            "dsc": float(dsc_k),
            "unc": float(s_mg),
        }
        brier_total += s_raw
        mcb_total += mcb_k
        dsc_total += dsc_k
        unc_total += s_mg

    identity_err = abs(brier_total - (mcb_total - dsc_total + unc_total))
    return {
        "n": n,
        "brier": float(brier_total),
        "mcb": float(mcb_total),
        "dsc": float(dsc_total),
        "unc": float(unc_total),
        "log_loss": float(ll_sum / n),
        "identity_error": float(identity_err),
        "per_class": per_class,
    }


def _mean_brier(probs_list: Sequence[Sequence[float]], y_idx: Sequence[int]) -> float:
    n = len(y_idx)
    if n == 0:
        return 0.0
    total = 0.0
    for p, y in zip(probs_list, y_idx):
        total += (
            (float(p[0]) - (1.0 if y == 0 else 0.0)) ** 2
            + (float(p[1]) - (1.0 if y == 1 else 0.0)) ** 2
            + (float(p[2]) - (1.0 if y == 2 else 0.0)) ** 2
        )
    return total / n


def evaluate_ternary_health(
    oos_model_probs: Sequence[Sequence[float]],
    oos_market_probs: Sequence[Sequence[float]],
    oos_outcomes: Sequence[Union[str, int]],
    n_train: int,
    train_log_loss: Optional[float] = None,
    beta_norm_selected: Optional[float] = None,
    beta_norm_weak_ref: Optional[float] = None,
    param_drift_history: Optional[Sequence[float]] = None,
    drift_alert_threshold: float = DEFAULT_DRIFT_ALERT_THRESHOLD,
    trailing_window: int = DEFAULT_TRAILING_WINDOW,
    mcb_excess_threshold: float = DEFAULT_MCB_EXCESS_THRESHOLD,
    shrinkage_underfit_ratio: float = DEFAULT_SHRINKAGE_UNDERFIT_RATIO,
    min_eval_underfit: int = DEFAULT_MIN_EVAL_UNDERFIT,
    min_train_active: int = DEFAULT_MIN_TRAIN_ACTIVE,
) -> Dict[str, Any]:
    """Evaluate ternary anti-degradation health state machine (Overfit / Oscillation / Underfit / Healthy / Cold).

    Exact states:
      `CONVERGED_HEALTHY | OVERFITTING_SIGNAL | UNDERFITTING_SIGNAL | PARAM_OSCILLATION_ALERT | COLD_START`
    """
    n_eval = len(oos_outcomes)
    if len(oos_model_probs) != n_eval or len(oos_market_probs) != n_eval:
        raise ValueError("oos_model_probs, oos_market_probs, and oos_outcomes must have identical length.")

    drift_hist = [float(d) for d in (param_drift_history or []) if math.isfinite(float(d))]
    latest_drift = drift_hist[-1] if drift_hist else None

    if n_train < min_train_active or n_eval == 0:
        return {
            "health_state": "COLD_START",
            "residual_feedback_eligible": False,
            "rollback_to_prev_stable": False,
            "reasons": ["INSUFFICIENT_TRAIN_OR_EVAL_SAMPLES"],
            "n_train": int(n_train),
            "n_eval": int(n_eval),
            "corp_model": compute_corp_mcb_dsc(oos_model_probs, oos_outcomes) if n_eval else None,
            "corp_market": compute_corp_mcb_dsc(oos_market_probs, oos_outcomes) if n_eval else None,
            "brier_delta": None,
            "logloss_delta": None,
            "mcb_delta": None,
            "dsc_delta": None,
            "train_oos_logloss_gap": None,
            "shrinkage_ratio": None,
            "trailing_30_brier_delta": None,
            "param_drift_l2": latest_drift,
            "drift_expanding_2_rounds": False,
        }

    corp_model = compute_corp_mcb_dsc(oos_model_probs, oos_outcomes)
    corp_market = compute_corp_mcb_dsc(oos_market_probs, oos_outcomes)

    brier_delta = corp_model["brier"] - corp_market["brier"]
    logloss_delta = corp_model["log_loss"] - corp_market["log_loss"]
    mcb_delta = corp_model["mcb"] - corp_market["mcb"]
    dsc_delta = corp_model["dsc"] - corp_market["dsc"]
    train_oos_gap = (corp_model["log_loss"] - float(train_log_loss)) if train_log_loss is not None else None

    shrinkage_ratio: Optional[float] = None
    if beta_norm_selected is not None and beta_norm_weak_ref is not None:
        shrinkage_ratio = float(beta_norm_selected) / max(float(beta_norm_weak_ref), 1e-9)

    y_idx = _parse_outcome_indices(oos_outcomes)
    trailing_30_brier_delta: Optional[float] = None
    if n_eval >= trailing_window:
        t_mod = _mean_brier(oos_model_probs[-trailing_window:], y_idx[-trailing_window:])
        t_mkt = _mean_brier(oos_market_probs[-trailing_window:], y_idx[-trailing_window:])
        trailing_30_brier_delta = t_mod - t_mkt

    # Consecutive 2 rounds of expanding parameter drift above threshold: d[-3] < d[-2] < d[-1] and d[-1] > thresh
    drift_expanding_2 = bool(
        len(drift_hist) >= 3
        and drift_hist[-1] > drift_hist[-2] + 1e-12
        and drift_hist[-2] > drift_hist[-3] + 1e-12
        and drift_hist[-1] > drift_alert_threshold
    )

    # Check underfitting signature (heavy shrinkage squashing signal back to market prior)
    is_squashed_underfit = bool(
        n_eval >= min_eval_underfit
        and corp_model["dsc"] <= corp_market["dsc"] + 1e-6
        and shrinkage_ratio is not None
        and shrinkage_ratio < shrinkage_underfit_ratio
        and corp_market["mcb"] > 1e-9
    )

    # Overfitting triggers (guard tiny < 1e-4 float noise when beta is squashed to near-zero underfitting)
    overfit_reasons: List[str] = []
    score_tol = 1e-4 if is_squashed_underfit else 1e-9
    if brier_delta > score_tol:
        overfit_reasons.append("OOS_BRIER_WORSE_THAN_MARKET")
    if logloss_delta > score_tol:
        overfit_reasons.append("OOS_LOGLOSS_WORSE_THAN_MARKET")
    if corp_model["mcb"] > corp_market["mcb"] + mcb_excess_threshold:
        overfit_reasons.append("MCB_EXCESS_OVER_MARKET")

    oscillation_reasons: List[str] = []
    if drift_expanding_2:
        oscillation_reasons.append("PARAM_DRIFT_EXPANDING_2_ROUNDS")
    if trailing_30_brier_delta is not None and trailing_30_brier_delta > score_tol:
        oscillation_reasons.append("TRAILING_30_OOS_BRIER_WORSE_THAN_MARKET")

    rollback = False
    if overfit_reasons:
        health_state = "OVERFITTING_SIGNAL"
        eligible = False
        reasons = overfit_reasons
    elif oscillation_reasons:
        health_state = "PARAM_OSCILLATION_ALERT"
        eligible = False
        rollback = True
        reasons = oscillation_reasons
    elif is_squashed_underfit:
        health_state = "UNDERFITTING_SIGNAL"
        eligible = False
        reasons = ["LOW_DSC_AND_HEAVY_SHRINKAGE_WITH_UNEXPLAINED_MARKET_MCB"]
    else:
        health_state = "CONVERGED_HEALTHY"
        eligible = True
        reasons = ["ALL_TERNARY_GUARDS_PASSED"]

    return {
        "health_state": health_state,
        "residual_feedback_eligible": eligible,
        "rollback_to_prev_stable": rollback,
        "reasons": reasons,
        "n_train": int(n_train),
        "n_eval": int(n_eval),
        "corp_model": corp_model,
        "corp_market": corp_market,
        "brier_delta": round(float(brier_delta), 6),
        "logloss_delta": round(float(logloss_delta), 6),
        "mcb_delta": round(float(mcb_delta), 6),
        "dsc_delta": round(float(dsc_delta), 6),
        "train_oos_logloss_gap": round(float(train_oos_gap), 6) if train_oos_gap is not None else None,
        "shrinkage_ratio": round(float(shrinkage_ratio), 6) if shrinkage_ratio is not None else None,
        "trailing_30_brier_delta": round(float(trailing_30_brier_delta), 6) if trailing_30_brier_delta is not None else None,
        "param_drift_l2": round(float(latest_drift), 6) if latest_drift is not None else None,
        "drift_expanding_2_rounds": drift_expanding_2,
    }
