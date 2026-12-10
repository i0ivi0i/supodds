"""Symmetric Prior-Anchored Offset Multinomial Logit Cross-Market Residual Engine.

Model specification (KTD8 / R11 / R12):
  eta_k(x) = log(p_mkt_k + eps) + alpha_k + beta_k^T phi(x),   k in {H, D, A}
  L(alpha, beta) = -(1/n) * sum_i log P_res(y_i | x_i) + (lam / 2) * (||alpha||_2^2 + ||beta||_F^2)

Properties:
- Symmetric L2 regularization across all 3 classes (zero reference-class asymmetry; zero-sum at optimum).
- Strictly convex with exact analytical gradient, solved to global optimum via scipy L-BFGS-B.
- Prior-anchored safety: as lam -> inf, (alpha, beta) -> (0, 0) and P_res(x) -> p_mkt.
- Nested TimeSeriesSplit CV over LAMBDA_GRID minimizing OOS multiclass Log-Loss.
- Sample-size dimension ladder: n < 80 COLD_START, 80 <= n < 200 d=8, n >= 200 d=10.
- Raw-feature-space trust-region damping across daily retrains (with 8->10 zero-padding alignment).
- Ultra-fast pure-stdlib online inference (`predict_residual_1x2`, < 5 ms) directly from saved state JSON.
"""

from __future__ import annotations

import json
import math
import os
import pathlib
import tempfile
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from .common import CLASSES, normalize_probs
from .diagnostics import DEFAULT_DRIFT_ALERT_THRESHOLD, evaluate_ternary_health
from .feature_extractor import FEATURE_NAMES_8, FEATURE_NAMES_10, vectorize_market_features

try:
    import numpy as np
    from scipy.optimize import minimize as scipy_minimize
    from sklearn.model_selection import TimeSeriesSplit

    ML_AVAILABLE = True
except ImportError:  # pragma: no cover - optional [ml] dependency graceful fallback
    np = None  # type: ignore[assignment]
    scipy_minimize = None  # type: ignore[assignment]
    TimeSeriesSplit = None  # type: ignore[assignment]
    ML_AVAILABLE = False

PRIOR_EPS: float = 1e-12
COORDINATE_FRAME_CANONICAL: str = "fav_draw_dog"
LAMBDA_GRID: Tuple[float, ...] = (0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0)
WEAK_REF_LAMBDA: float = 0.1
MIN_TRAIN_DIM8: int = 80
MIN_TRAIN_DIM10: int = 200
DAMPING_C: float = 2.0
DAMPING_ETA_CAP: float = 0.5


def _is_home_favorite(probs: Sequence[float]) -> bool:
    """Return True if Home win probability >= Away win probability."""
    return float(probs[0]) >= float(probs[2])


def _to_canonical_probs(probs: Sequence[float]) -> Tuple[List[float], bool]:
    """Map (H, D, A) probabilities into canonical (FAV, DRAW, DOG) frame."""
    fav_is_home = _is_home_favorite(probs)
    if fav_is_home:
        return [float(probs[0]), float(probs[1]), float(probs[2])], True
    return [float(probs[2]), float(probs[1]), float(probs[0])], False


def _from_canonical_probs(can_probs: Sequence[float], fav_is_home: bool) -> List[float]:
    """Map canonical (FAV, DRAW, DOG) probabilities back to (H, D, A)."""
    if fav_is_home:
        return [float(can_probs[0]), float(can_probs[1]), float(can_probs[2])]
    return [float(can_probs[2]), float(can_probs[1]), float(can_probs[0])]


def _from_canonical_batch(can_probs_arr: Any, fav_is_home_mask: Any) -> Any:
    """Vectorized inverse map from canonical (FAV, DRAW, DOG) array to (H, D, A)."""
    out = np.asarray(can_probs_arr, dtype=np.float64).copy()
    away_fav = ~np.asarray(fav_is_home_mask, dtype=bool)
    if np.any(away_fav):
        out[away_fav, 0] = can_probs_arr[away_fav, 2]
        out[away_fav, 2] = can_probs_arr[away_fav, 0]
    return out


def _to_canonical_outcome(y_idx: int, fav_is_home: bool) -> int:
    """Map (H=0, D=1, A=2) outcome index to canonical (FAV=0, DRAW=1, DOG=2)."""
    return int(y_idx) if fav_is_home else int(2 - y_idx)


def is_ml_available() -> bool:
    """Return True if optional [ml] dependencies (numpy, scipy, scikit-learn) are installed."""
    return bool(ML_AVAILABLE)


def _require_ml() -> None:
    if not ML_AVAILABLE or np is None or scipy_minimize is None or TimeSeriesSplit is None:
        raise RuntimeError(
            "Optional [ml] dependencies (numpy, scipy, scikit-learn) are required for residual model training. "
            "Install via `pip install 'supodds-mcp[ml]'`."
        )


def resolve_active_dim(n_train: int) -> int:
    """Sample-size dimension ladder: <80 -> 0 (COLD_START), 80..199 -> 8, >=200 -> 10."""
    if n_train < MIN_TRAIN_DIM8:
        return 0
    if n_train < MIN_TRAIN_DIM10:
        return 8
    return 10


def _softmax_rows(logits: Any) -> Any:
    shifted = logits - np.max(logits, axis=1, keepdims=True)
    exps = np.exp(shifted)
    return exps / np.sum(exps, axis=1, keepdims=True)


def _unpack_theta(theta: Any, d: int) -> Tuple[Any, Any]:
    alpha = theta[:3]
    beta = theta[3:].reshape(3, d)
    return alpha, beta


def _pack_theta(alpha: Any, beta: Any) -> Any:
    return np.concatenate([np.asarray(alpha, dtype=np.float64).ravel(), np.asarray(beta, dtype=np.float64).ravel()])


def offset_multinomial_loss_and_grad(
    theta: Any,
    log_prior: Any,
    X_std: Any,
    y_onehot: Any,
    lam: float,
    fit_intercept: bool = False,
) -> Tuple[float, Any]:
    """Exact objective value and analytical gradient for Symmetric Prior-Anchored Offset Multinomial Logit."""
    _require_ml()
    n, d = X_std.shape
    alpha, beta = _unpack_theta(theta, d)
    if not fit_intercept:
        alpha = np.zeros(3, dtype=np.float64)

    logits = log_prior + alpha[None, :] + X_std @ beta.T
    max_l = np.max(logits, axis=1, keepdims=True)
    shifted = logits - max_l
    log_sum_exp = max_l + np.log(np.sum(np.exp(shifted), axis=1, keepdims=True))
    log_probs = logits - log_sum_exp
    probs = np.exp(log_probs)

    nll = -float(np.sum(y_onehot * log_probs)) / float(n)
    reg = 0.5 * float(lam) * (float(np.sum(alpha * alpha)) + float(np.sum(beta * beta)))
    loss = nll + reg

    diff = (probs - y_onehot) / float(n)  # (n, 3)
    grad_alpha = (np.sum(diff, axis=0) + float(lam) * alpha) if fit_intercept else np.zeros(3, dtype=np.float64)
    grad_beta = (diff.T @ X_std) + float(lam) * beta  # (3, d)
    grad = _pack_theta(grad_alpha, grad_beta)
    return loss, grad


def fit_offset_multinomial_logit(
    market_probs: Any,
    X_std: Any,
    y_idx: Any,
    lam: float,
    x0: Optional[Any] = None,
    fit_intercept: bool = False,
) -> Tuple[Any, Any, Dict[str, Any]]:
    """Fit symmetric prior-anchored offset multinomial logit via L-BFGS-B with analytical gradient."""
    _require_ml()
    p_arr = np.asarray(market_probs, dtype=np.float64)
    X_arr = np.asarray(X_std, dtype=np.float64)
    y_arr = np.asarray(y_idx, dtype=np.int64)
    n, d = X_arr.shape

    if p_arr.shape != (n, 3):
        raise ValueError(f"market_probs shape {p_arr.shape} != ({n}, 3)")
    if y_arr.shape != (n,):
        raise ValueError(f"y_idx shape {y_arr.shape} != ({n},)")

    y_onehot = np.zeros((n, 3), dtype=np.float64)
    y_onehot[np.arange(n), y_arr] = 1.0
    log_prior = np.log(np.clip(p_arr, 0.0, 1.0) + PRIOR_EPS)

    init = np.zeros(3 * (d + 1), dtype=np.float64) if x0 is None else np.asarray(x0, dtype=np.float64).copy()
    if not fit_intercept:
        init[:3] = 0.0
    res = scipy_minimize(
        offset_multinomial_loss_and_grad,
        init,
        args=(log_prior, X_arr, y_onehot, float(lam), bool(fit_intercept)),
        method="L-BFGS-B",
        jac=True,
        options={"ftol": 1e-13, "gtol": 1e-10, "maxiter": 500},
    )
    alpha, beta = _unpack_theta(res.x, d)
    if not fit_intercept:
        alpha = np.zeros(3, dtype=np.float64)
    return alpha, beta, {
        "success": bool(res.success),
        "fun": float(res.fun),
        "nit": int(getattr(res, "nit", 0)),
        "message": str(getattr(res, "message", "")),
    }


def _fit_scaler(X: Any) -> Tuple[Any, Any]:
    mu = np.mean(X, axis=0)
    sigma = np.std(X, axis=0)
    sigma = np.where(sigma < 1e-6, 1.0, sigma)
    return mu, sigma


def _transform_scaler(X: Any, mu: Any, sigma: Any) -> Any:
    return (X - mu[None, :]) / sigma[None, :]


def _std_to_raw_params(alpha_std: Any, beta_std: Any, mu: Any, sigma: Any) -> Tuple[Any, Any]:
    """Convert standardized-space (alpha, beta) into mathematically equivalent raw-feature-space (alpha_raw, beta_raw)."""
    beta_raw = beta_std / sigma[None, :]
    alpha_raw = alpha_std - beta_raw @ mu
    return alpha_raw, beta_raw


def _predict_batch_raw(market_probs: Any, X_raw: Any, alpha_raw: Any, beta_raw: Any) -> Any:
    log_prior = np.log(np.clip(market_probs, 0.0, 1.0) + PRIOR_EPS)
    logits = log_prior + alpha_raw[None, :] + X_raw @ beta_raw.T
    return _softmax_rows(logits)


def _multiclass_logloss_batch(probs: Any, y_idx: Any) -> float:
    n = len(y_idx)
    if n == 0:
        return 0.0
    p_true = np.clip(probs[np.arange(n), y_idx], 1e-15, 1.0)
    return float(-np.mean(np.log(p_true)))


def _parse_outcomes(outcomes: Sequence[Union[str, int]]) -> List[int]:
    out: List[int] = []
    for y in outcomes:
        if isinstance(y, (int, float)) and not isinstance(y, bool) and int(y) in (0, 1, 2):
            out.append(int(y))
        else:
            s = str(y).strip().upper()
            if s not in CLASSES:
                raise ValueError(f"Invalid outcome {y!r}")
            out.append(CLASSES.index(s))
    return out


def _align_prev_raw_params(
    prev_state: Optional[Dict[str, Any]],
    target_model_dim: int,
) -> Optional[Tuple[Any, Any]]:
    """Extract previous raw-feature-space weights aligned to target_model_dim (zero-padding 8->10 upgrades).

    Returns None when upgrading from legacy H/D/A coordinate frame so incompatible weights are never blended.
    """
    if not isinstance(prev_state, dict):
        return None
    if prev_state.get("health_state") == "COLD_START":
        return None
    if prev_state.get("coordinate_frame") != COORDINATE_FRAME_CANONICAL:
        return None
    raw_a = prev_state.get("alpha_raw")
    raw_b = prev_state.get("beta_raw")
    if not isinstance(raw_a, list) or len(raw_a) != 3 or not isinstance(raw_b, list) or len(raw_b) != 3:
        return None
    prev_dim = len(raw_b[0]) if isinstance(raw_b[0], list) else 0
    if prev_dim <= 0 or any(not isinstance(row, list) or len(row) != prev_dim for row in raw_b):
        return None

    alpha_prev = np.asarray(raw_a, dtype=np.float64)
    beta_prev = np.asarray(raw_b, dtype=np.float64)
    if prev_dim == target_model_dim:
        return alpha_prev, beta_prev
    if prev_dim < target_model_dim:
        # Seamless zero-padding when upgrading active_dim 8 -> 10 (keeping trailing is_home_fav weight aligned)
        padded = np.zeros((3, target_model_dim), dtype=np.float64)
        if prev_dim == 9 and target_model_dim == 11:
            padded[:, :8] = beta_prev[:, :8]
            padded[:, 10] = beta_prev[:, 8]
        else:
            padded[:, :prev_dim] = beta_prev
        return alpha_prev, padded
    # Defensive truncation if dimension ever shrinks
    return alpha_prev, beta_prev[:, :target_model_dim]


def _compute_damping_eta(n_new: int, n_total: int) -> float:
    if n_total <= 0:
        return DAMPING_ETA_CAP
    return float(min(DAMPING_ETA_CAP, (max(1, int(n_new)) / float(n_total)) * DAMPING_C))


def fit_residual_model(
    market_probs_list: Sequence[Sequence[float]],
    feature_vectors: Sequence[Sequence[float]],
    outcomes: Sequence[Union[str, int]],
    prev_state: Optional[Dict[str, Any]] = None,
    n_new: Optional[int] = None,
    lambda_grid: Sequence[float] = LAMBDA_GRID,
    fixed_lambda: Optional[float] = None,
    drift_alert_threshold: float = DEFAULT_DRIFT_ALERT_THRESHOLD,
) -> Dict[str, Any]:
    """Train prior-anchored cross-market residual model with nested TimeSeriesSplit CV, damping, and ternary health gate.

    Input samples MUST be ordered chronologically (kickoff_at ASC) to guarantee zero future leakage.
    """
    _require_ml()
    n_train = len(outcomes)
    if len(market_probs_list) != n_train or len(feature_vectors) != n_train:
        raise ValueError("market_probs_list, feature_vectors, and outcomes must have the same length.")

    active_dim = resolve_active_dim(n_train)
    if active_dim == 0:
        return {
            "version": 1,
            "health_state": "COLD_START",
            "residual_feedback_eligible": False,
            "n_train": int(n_train),
            "active_dim": 0,
            "feature_names": [],
            "selected_lambda": None,
            "cv_logloss_by_lambda": {},
            "alpha_raw": None,
            "beta_raw": None,
            "alpha_std": None,
            "beta_std": None,
            "scaler_mean": None,
            "scaler_std": None,
            "damping_eta": None,
            "param_drift_l2": None,
            "param_drift_history": list((prev_state or {}).get("param_drift_history") or []),
            "last_stable_weights": (prev_state or {}).get("last_stable_weights"),
            "diagnostics": {
                "health_state": "COLD_START",
                "residual_feedback_eligible": False,
                "reasons": ["INSUFFICIENT_TRAIN_SAMPLES"],
                "n_train": int(n_train),
                "n_eval": 0,
            },
        }

    # Normalize inputs into clean numpy arrays and transform into canonical (FAV, DRAW, DOG) frame
    p_hda_rows: List[List[float]] = []
    p_can_rows: List[List[float]] = []
    fav_home_flags: List[bool] = []
    for i, raw_p in enumerate(market_probs_list):
        norm_p, err = normalize_probs(list(raw_p), context=f"market_probs[{i}]")
        if err is not None or norm_p is None:
            raise ValueError(f"Invalid market_probs[{i}]: {err}")
        p_hda_rows.append(norm_p)
        can_p, f_home = _to_canonical_probs(norm_p)
        p_can_rows.append(can_p)
        fav_home_flags.append(f_home)

    p_hda_arr = np.asarray(p_hda_rows, dtype=np.float64)
    p_arr = np.asarray(p_can_rows, dtype=np.float64)
    fav_home_arr = np.asarray(fav_home_flags, dtype=bool)
    is_home_fav_col = np.where(fav_home_arr, 1.0, -1.0).reshape(n_train, 1)

    X_base = np.asarray([list(v)[:active_dim] for v in feature_vectors], dtype=np.float64)
    if X_base.shape != (n_train, active_dim):
        raise ValueError(f"Expected feature matrix shape ({n_train}, {active_dim}), got {X_base.shape}")
    # Append is_home_fav (+1 home favorite / -1 away favorite) for Dmochowski (2026) stratification
    X_raw = np.hstack([X_base, is_home_fav_col])
    model_dim = active_dim + 1

    y_hda_arr = np.asarray(_parse_outcomes(outcomes), dtype=np.int64)
    y_arr = np.asarray(
        [_to_canonical_outcome(int(y_hda_arr[i]), fav_home_flags[i]) for i in range(n_train)],
        dtype=np.int64,
    )

    # 1. Nested TimeSeriesSplit CV (3..5 folds depending on n_train)
    n_splits = 3 if n_train < 140 else (4 if n_train < 200 else 5)
    tscv = TimeSeriesSplit(n_splits=n_splits)
    folds = list(tscv.split(X_raw))

    cv_grid = [float(fixed_lambda)] if fixed_lambda is not None else [float(l) for l in lambda_grid]
    cv_scores: Dict[float, float] = {}
    oos_preds_by_lam: Dict[float, Tuple[List[List[float]], List[List[float]], List[int]]] = {}

    for lam in cv_grid:
        val_model_probs: List[List[float]] = []
        val_mkt_probs: List[List[float]] = []
        val_outcomes: List[int] = []

        for tr_idx, va_idx in folds:
            mu_f, sig_f = _fit_scaler(X_raw[tr_idx])
            X_tr_std = _transform_scaler(X_raw[tr_idx], mu_f, sig_f)
            a_f, b_f, _ = fit_offset_multinomial_logit(p_arr[tr_idx], X_tr_std, y_arr[tr_idx], lam=lam)
            a_raw_f, b_raw_f = _std_to_raw_params(a_f, b_f, mu_f, sig_f)
            va_preds_can = _predict_batch_raw(p_arr[va_idx], X_raw[va_idx], a_raw_f, b_raw_f)
            va_preds_hda = _from_canonical_batch(va_preds_can, fav_home_arr[va_idx])
            val_model_probs.extend(va_preds_hda.tolist())
            val_mkt_probs.extend(p_hda_arr[va_idx].tolist())
            val_outcomes.extend(int(v) for v in y_hda_arr[va_idx])

        cv_ll = _multiclass_logloss_batch(np.asarray(val_model_probs, dtype=np.float64), np.asarray(val_outcomes, dtype=np.int64))
        cv_scores[lam] = cv_ll
        oos_preds_by_lam[lam] = (val_model_probs, val_mkt_probs, val_outcomes)

    # Select lambda minimizing OOS multiclass Log-Loss (ties within 1e-12 prefer larger lambda for stability)
    min_cv_ll = min(cv_scores.values())
    best_candidates = [lam for lam, sc in cv_scores.items() if sc <= min_cv_ll + 1e-12]
    selected_lambda = max(best_candidates)

    # 2. Fit full-sample solution theta_t* at selected_lambda and weak reference at WEAK_REF_LAMBDA (0.1)
    mu_full, sig_full = _fit_scaler(X_raw)
    X_full_std = _transform_scaler(X_raw, mu_full, sig_full)
    alpha_std_star, beta_std_star, opt_info = fit_offset_multinomial_logit(
        p_arr, X_full_std, y_arr, lam=selected_lambda
    )
    alpha_raw_star, beta_raw_star = _std_to_raw_params(alpha_std_star, beta_std_star, mu_full, sig_full)

    train_preds = _predict_batch_raw(p_arr, X_raw, alpha_raw_star, beta_raw_star)
    train_log_loss = _multiclass_logloss_batch(train_preds, y_arr)

    if abs(selected_lambda - WEAK_REF_LAMBDA) <= 1e-12:
        beta_std_weak = beta_std_star
    else:
        _, beta_std_weak, _ = fit_offset_multinomial_logit(p_arr, X_full_std, y_arr, lam=WEAK_REF_LAMBDA)

    beta_norm_selected = float(np.linalg.norm(beta_std_star))
    beta_norm_weak_ref = float(np.linalg.norm(beta_std_weak))

    # 3. Raw-feature-space trust-region damping across updates (with 8->10 zero-padding alignment)
    prev_aligned = _align_prev_raw_params(prev_state, target_model_dim=model_dim)
    drift_history = (
        [float(x) for x in ((prev_state or {}).get("param_drift_history") or [])]
        if isinstance(prev_state, dict) and prev_state.get("coordinate_frame") == COORDINATE_FRAME_CANONICAL
        else []
    )

    if prev_aligned is None:
        # t=1 activation: theta_1 = theta_1* (no cold shrinkage toward zero)
        alpha_raw_t = alpha_raw_star
        beta_raw_t = beta_raw_star
        eta_t = 1.0
        param_drift_l2 = 0.0
    else:
        alpha_prev, beta_prev = prev_aligned
        prev_n = int((prev_state or {}).get("n_train", 0))
        inferred_new = n_new if n_new is not None else max(1, n_train - prev_n)
        eta_t = _compute_damping_eta(n_new=inferred_new, n_total=n_train)

        theta_prev = _pack_theta(alpha_prev, beta_prev)
        theta_star = _pack_theta(alpha_raw_star, beta_raw_star)
        theta_t = (1.0 - eta_t) * theta_prev + eta_t * theta_star
        alpha_raw_t, beta_raw_t = _unpack_theta(theta_t, model_dim)
        # Scale-invariant L2 drift in standardized logit-effect units (avoids 1/sigma blow-up on small-unit features)
        delta_alpha = alpha_raw_t - alpha_prev
        delta_beta_std = (beta_raw_t - beta_prev) * sig_full[None, :]
        param_drift_l2 = float(math.sqrt(float(np.sum(delta_alpha * delta_alpha) + np.sum(delta_beta_std * delta_beta_std))))
        drift_history.append(round(param_drift_l2, 6))

    # 4. Ternary anti-degradation health diagnostics on strict time-series OOS predictions
    oos_mod_p, oos_mkt_p, oos_y = oos_preds_by_lam[selected_lambda]
    diag = evaluate_ternary_health(
        oos_model_probs=oos_mod_p,
        oos_market_probs=oos_mkt_p,
        oos_outcomes=oos_y,
        n_train=n_train,
        train_log_loss=train_log_loss,
        beta_norm_selected=beta_norm_selected,
        beta_norm_weak_ref=beta_norm_weak_ref,
        param_drift_history=drift_history,
        drift_alert_threshold=drift_alert_threshold,
    )

    health_state = diag["health_state"]
    eligible = bool(diag["residual_feedback_eligible"])
    prev_stable = (
        (prev_state or {}).get("last_stable_weights")
        if isinstance(prev_state, dict) and prev_state.get("coordinate_frame") == COORDINATE_FRAME_CANONICAL
        else None
    )

    # Rollback active weights on PARAM_OSCILLATION_ALERT while keeping diagnostic lock
    final_alpha_raw = alpha_raw_t.tolist()
    final_beta_raw = beta_raw_t.tolist()
    final_active_dim = active_dim
    rolled_back = False

    if diag.get("rollback_to_prev_stable"):
        if isinstance(prev_stable, dict) and prev_stable.get("alpha_raw") and prev_stable.get("beta_raw"):
            final_alpha_raw = prev_stable["alpha_raw"]
            final_beta_raw = prev_stable["beta_raw"]
            final_active_dim = int(prev_stable.get("active_dim", active_dim))
            rolled_back = True
        elif prev_aligned is not None:
            final_alpha_raw = prev_aligned[0].tolist()
            final_beta_raw = prev_aligned[1].tolist()
            final_active_dim = active_dim
            rolled_back = True

    last_stable_weights = prev_stable
    if health_state == "CONVERGED_HEALTHY":
        last_stable_weights = {
            "active_dim": int(final_active_dim),
            "coordinate_frame": COORDINATE_FRAME_CANONICAL,
            "selected_lambda": float(selected_lambda),
            "alpha_raw": [[round(v, 10) for v in row] for row in [final_alpha_raw]][0],
            "beta_raw": [[round(v, 10) for v in row] for row in final_beta_raw],
            "n_train": int(n_train),
        }

    feature_names = list(FEATURE_NAMES_8 if final_active_dim == 8 else FEATURE_NAMES_10) + ["is_home_fav"]

    return {
        "version": 2,
        "coordinate_frame": COORDINATE_FRAME_CANONICAL,
        "health_state": health_state,
        "residual_feedback_eligible": eligible,
        "rolled_back": rolled_back,
        "n_train": int(n_train),
        "active_dim": int(final_active_dim),
        "feature_names": feature_names,
        "selected_lambda": float(selected_lambda),
        "cv_logloss_by_lambda": {str(k): round(float(v), 6) for k, v in cv_scores.items()},
        "alpha_raw": [round(float(v), 10) for v in final_alpha_raw],
        "beta_raw": [[round(float(v), 10) for v in row] for row in final_beta_raw],
        "alpha_std": [round(float(v), 10) for v in alpha_std_star.tolist()],
        "beta_std": [[round(float(v), 10) for v in row] for row in beta_std_star.tolist()],
        "scaler_mean": [round(float(v), 10) for v in mu_full.tolist()],
        "scaler_std": [round(float(v), 10) for v in sig_full.tolist()],
        "beta_norm_selected": round(beta_norm_selected, 6),
        "beta_norm_weak_ref": round(beta_norm_weak_ref, 6),
        "damping_eta": round(float(eta_t), 6),
        "param_drift_l2": round(float(param_drift_l2), 6),
        "param_drift_history": drift_history[-20:],
        "last_stable_weights": last_stable_weights,
        "optimizer": opt_info,
        "diagnostics": diag,
    }


def save_residual_state(state: Dict[str, Any], path: Union[str, pathlib.Path]) -> pathlib.Path:
    """Atomically persist residual model state JSON via same-directory tempfile + os.replace."""
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".residual_state_", suffix=".json.tmp", dir=str(p.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(state, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp_name, p)
    except Exception:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise
    return p


def load_residual_state(path: Union[str, pathlib.Path]) -> Optional[Dict[str, Any]]:
    """Load residual model state JSON; return None cleanly if file does not exist."""
    p = pathlib.Path(path)
    if not p.is_file():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def predict_residual_1x2(
    probs: Any,
    market_features: Optional[Dict[str, Any]],
    state: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    """Fast (< 5 ms, pure-stdlib safe) prematch inference for cross-market residual 1X2 probabilities."""
    norm_p, err = normalize_probs(probs, context="probs")
    if err is not None or norm_p is None:
        return {"status": "error", "error": err}

    raw_top1_idx = max(range(3), key=lambda k: (norm_p[k], -k))
    raw_top1_cls = CLASSES[raw_top1_idx]

    if (
        not isinstance(state, dict)
        or state.get("health_state") == "COLD_START"
        or not isinstance(state.get("alpha_raw"), list)
        or not isinstance(state.get("beta_raw"), list)
        or len(state["alpha_raw"]) != 3
        or len(state["beta_raw"]) != 3
    ):
        return {
            "status": "cold_start",
            "residual_probs": [round(p, 6) for p in norm_p],
            "residual_top1_class": raw_top1_cls,
            "residual_vs_raw_reversal": False,
            "residual_feedback_eligible": False,
            "residual_health_state": str((state or {}).get("health_state", "COLD_START")),
            "active_dim": 0,
            "selected_lambda": None,
            "n_train": int((state or {}).get("n_train", 0)),
            "param_drift_l2": (state or {}).get("param_drift_l2"),
        }

    try:
        alpha_raw = [float(v) for v in state["alpha_raw"]]
        raw_beta = state["beta_raw"]
        if not all(isinstance(row, list) for row in raw_beta):
            raise TypeError("beta_raw rows must be lists")
        beta_raw = [[float(v) for v in row] for row in raw_beta]
        active_dim = int(state.get("active_dim") or (len(beta_raw[0]) if beta_raw else 0))
    except (TypeError, ValueError):
        return {
            "status": "error",
            "error": {
                "error_code": "INVALID_RESIDUAL_STATE",
                "message": "Residual state alpha_raw/beta_raw contains non-numeric or malformed entries.",
            },
        }

    is_canonical = state.get("coordinate_frame") == COORDINATE_FRAME_CANONICAL
    beta_cols = len(beta_raw[0]) if beta_raw and isinstance(beta_raw[0], list) else 0
    expected_cols = (active_dim + 1) if (is_canonical and beta_cols == active_dim + 1) else active_dim

    if (
        active_dim not in (8, 10)
        or any(len(row) != expected_cols for row in beta_raw)
        or any(not math.isfinite(v) for v in alpha_raw)
        or any(not math.isfinite(v) for row in beta_raw for v in row)
    ):
        return {
            "status": "error",
            "error": {
                "error_code": "INVALID_RESIDUAL_STATE",
                "message": f"Residual state has invalid active_dim={active_dim} or non-finite weights.",
            },
        }

    x_vec = vectorize_market_features(market_features, active_dim=active_dim, probs=norm_p)
    if is_canonical:
        prior_vec, fav_is_home = _to_canonical_probs(norm_p)
        if expected_cols == active_dim + 1:
            x_vec = list(x_vec) + [1.0 if fav_is_home else -1.0]
    else:
        prior_vec = norm_p
        fav_is_home = True

    logits: List[float] = []
    for k in range(3):
        dot = sum(beta_raw[k][j] * x_vec[j] for j in range(expected_cols))
        val = math.log(prior_vec[k] + PRIOR_EPS) + alpha_raw[k] + dot
        if not math.isfinite(val):
            return {
                "status": "error",
                "error": {
                    "error_code": "INVALID_RESIDUAL_STATE",
                    "message": "Non-finite logit encountered during residual inference.",
                },
            }
        logits.append(val)

    max_l = max(logits)
    exps = [math.exp(l - max_l) for l in logits]
    tot = sum(exps) or 1.0
    res_raw_probs = [e / tot for e in exps]
    res_probs = _from_canonical_probs(res_raw_probs, fav_is_home) if is_canonical else res_raw_probs

    max_rp = max(res_probs)
    top_candidates = [k for k in range(3) if max_rp - res_probs[k] <= 1e-9]
    res_top1_idx = max(top_candidates, key=lambda k: (norm_p[k], -k))
    res_top1_cls = CLASSES[res_top1_idx]
    reversal = bool(res_top1_cls != raw_top1_cls)

    return {
        "status": "ok",
        "residual_probs": [round(p, 6) for p in res_probs],
        "residual_top1_class": res_top1_cls,
        "residual_vs_raw_reversal": reversal,
        "residual_feedback_eligible": bool(state.get("residual_feedback_eligible", False)),
        "residual_health_state": str(state.get("health_state", "COLD_START")),
        "active_dim": active_dim,
        "selected_lambda": state.get("selected_lambda"),
        "n_train": int(state.get("n_train", 0)),
        "param_drift_l2": state.get("param_drift_l2"),
    }
