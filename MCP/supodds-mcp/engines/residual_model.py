"""Market-offset multinomial logit candidates in (FAV, DRAW, DOG) coordinates.

The evaluation pipeline supplies time-validated expanding folds. Each fold fits its
own imputer and scaler and compares L2 with Elastic-Net on a common holdout.
Fitted parameters and diagnostics never authorize a production correction.
"""

from __future__ import annotations

import json
import math
import os
import pathlib
import tempfile
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union

from .common import CLASSES, HISTORY_EMBARGO, _is_truthy_flag, history_visible, instant, normalize_probs
from .diagnostics import DEFAULT_DRIFT_ALERT_THRESHOLD, evaluate_ternary_health
from .feature_extractor import FEATURE_NAMES_14, vectorize_market_features

try:
    import numpy as np
    from scipy.optimize import minimize as scipy_minimize

    ML_AVAILABLE = True
except ImportError:  # pragma: no cover - optional [ml] dependency graceful fallback
    np = None  # type: ignore[assignment]
    scipy_minimize = None  # type: ignore[assignment]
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
    """Return True if the training dependencies are available."""
    return bool(ML_AVAILABLE)


def _require_ml() -> None:
    if not ML_AVAILABLE or np is None or scipy_minimize is None:
        raise RuntimeError(
            "Optional [ml] dependencies (numpy, scipy) are required for residual model training. "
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
    l1_ratio: float = 0.0,
) -> Tuple[Any, Any, Dict[str, Any]]:
    """Fit the market-offset model with an exact L1 penalty via nonnegative variable splitting."""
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
    log_prior = np.log(np.where(p_arr > 0, p_arr, PRIOR_EPS))

    init = np.zeros(3 * (d + 1), dtype=np.float64) if x0 is None else np.asarray(x0, dtype=np.float64).copy()
    if not fit_intercept:
        init[:3] = 0.0
    # theta = positive - negative. At optimum no pair can be simultaneously
    # positive, so the sum of the parts is exactly the L1 norm.
    args = (log_prior, X_arr, y_onehot, lam * (1.0 - l1_ratio), fit_intercept)

    def objective(params):
        if not l1_ratio:
            return offset_multinomial_loss_and_grad(params, *args)
        positive, negative = np.split(params, 2)
        loss, grad = offset_multinomial_loss_and_grad(positive - negative, *args)
        penalty = lam * l1_ratio
        return loss + penalty * params.sum(), np.concatenate([grad, -grad]) + penalty

    if l1_ratio:
        init = np.concatenate([np.maximum(init, 0), np.maximum(-init, 0)])
    res = scipy_minimize(
        objective, init, method="L-BFGS-B", jac=True,
        bounds=[(0, None)] * len(init) if l1_ratio else None,
        # Strong L2 curvature can exhaust the default 20 line-search steps.
        options={"ftol": 1e-13, "gtol": 1e-10, "maxiter": 500, "maxls": 50},
    )
    weights = np.subtract(*np.split(res.x, 2)) if l1_ratio else res.x
    alpha, beta = _unpack_theta(weights, d)
    if not fit_intercept:
        alpha = np.zeros(3, dtype=np.float64)
    return alpha, beta, {
        "success": bool(res.success and np.isfinite(res.fun) and np.isfinite(weights).all()),
        "fun": float(res.fun) if np.isfinite(res.fun) else None,
        "nit": int(getattr(res, "nit", 0)),
        "message": str(getattr(res, "message", "")),
    }


def _fit_scaler(X: Any) -> Tuple[Any, Any, Any]:
    # Mean imputation centres missing entries exactly at the prior. Entirely
    # unobserved columns stay inert (zero coefficient) on this fold.
    counts = np.sum(~np.isnan(X), axis=0)
    mu = np.nansum(X, axis=0) / np.maximum(counts, 1)
    centered = np.where(np.isnan(X), 0.0, X - mu)
    sigma = np.std(centered, axis=0)
    sigma = np.where(sigma < 1e-6, 1.0, sigma)
    return centered / sigma, mu, sigma


def _std_to_raw_params(alpha_std: Any, beta_std: Any, mu: Any, sigma: Any) -> Tuple[Any, Any]:
    """Convert standardized-space (alpha, beta) into mathematically equivalent raw-feature-space (alpha_raw, beta_raw)."""
    beta_raw = beta_std / sigma[None, :]
    alpha_raw = alpha_std - beta_raw @ mu
    return alpha_raw, beta_raw


def _predict_batch_raw(market_probs: Any, X_raw: Any, alpha_raw: Any, beta_raw: Any) -> Any:
    shifts = alpha_raw[None, :] + X_raw @ beta_raw.T
    # A common logit shift cancels exactly. Preserve the validated prior bit for bit.
    unchanged = np.all(shifts == shifts[:, :1], axis=1)
    probs = market_probs.copy()
    changed = ~unchanged
    if np.any(changed):
        probs[changed] = _softmax_rows(np.log(market_probs[changed]) + shifts[changed])
    return probs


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


def _validated_folds(folds, n):
    """Check the structure of U4's cutoff-ordered, time-buffered index pairs."""
    previous_train = set()
    last_test = -1
    for train, test in folds:
        tr, va = np.asarray(train), np.asarray(test)
        if any(idx.ndim != 1 or not len(idx) or idx.dtype.kind not in 'iu'
               or idx[0] < 0 or idx[-1] >= n or np.any(idx[1:] <= idx[:-1])
               for idx in (tr, va)):
            raise ValueError("fold indices must be unique, ascending and in range")
        if (len(tr) < MIN_TRAIN_DIM8 or tr[-1] >= va[0] or va[0] <= last_test
                or not previous_train.issubset(tr)):
            raise ValueError("fold requires 80+ expanding training rows before disjoint validation groups")
        previous_train, last_test = set(tr), va[-1]
        yield tr, va


def _select_penalty(grid, history, available):
    """Select on earlier, settled holdouts only, never on the fold being predicted."""
    settled = [(size, losses) for indices, size, losses in history if indices <= available]
    if not settled:
        # A priori L2 reference until the first held-out result becomes available.
        return grid[0]
    # Failed optimizations must not win by dropping their hardest validation folds.
    scores = {key: sum(size * losses[key] for size, losses in settled)
              for key in grid if all(key in losses for _, losses in settled)}
    if not scores:
        return None
    best = min(scores.values())
    return max(key for key, loss in scores.items() if loss <= best + 1e-12)


def _fit_dim(width, count):
    return width if width == 14 else min(width, resolve_active_dim(count))


def _score_fold(p, x, y, fav_home, train, test, grid, selected):
    """Fit all penalties on identical training data. Score only after choosing a candidate."""
    d = _fit_dim(x.shape[1], len(train))
    p_train, y_train, p_test, y_test = p[train], y[train], p[test], y[test]
    standardized, mean, scale = _fit_scaler(x[train, :d])
    holdout = x[test, :d]
    holdout = np.where(np.isnan(holdout), mean, holdout)
    scores, norms, candidates = {}, {}, []
    predictions = []
    for lam, ratio in grid:
        key = (lam, ratio)
        alpha, beta, result = fit_offset_multinomial_logit(
            p_train, standardized, y_train, lam=lam, l1_ratio=ratio,
        )
        candidate = {"lambda": lam, "l1_ratio": ratio, **result}
        candidates.append(candidate)
        if not result["success"]:
            continue
        raw_a, raw_b = _std_to_raw_params(alpha, beta, mean, scale)
        probs = _predict_batch_raw(p_test, holdout, raw_a, raw_b)
        scores[key] = _multiclass_logloss_batch(probs, y_test)
        norms[key] = float(np.linalg.norm(beta))
        candidate.update(log_loss=scores[key], beta_norm=norms[key])
        if key == selected:
            hda = _from_canonical_batch(probs, fav_home[test])
            predictions = [{"index": int(i), "probs": row} for i, row in zip(test, hda.tolist())]

    weak = (WEAK_REF_LAMBDA, 0.0)
    if weak not in grid:
        _, beta_ref, ref = fit_offset_multinomial_logit(p_train, standardized, y_train, lam=weak[0])
        if ref["success"]:
            norms[weak] = float(np.linalg.norm(beta_ref))
    report = {
        "n_train": len(train), "n_test": len(test), "active_dim": d,
        "selected_lambda": selected[0] if selected else None,
        "selected_l1_ratio": selected[1] if selected else None,
        "log_loss": scores.get(selected), "beta_norm_selected": norms.get(selected),
        "beta_norm_weak_ref": norms.get(weak), "candidates": candidates,
    }
    return report, scores, predictions


def _compute_damping_eta(n_new: int, n_total: int) -> float:
    if n_total <= 0:
        return DAMPING_ETA_CAP
    return float(min(DAMPING_ETA_CAP, (max(1, int(n_new)) / float(n_total)) * DAMPING_C))


def fit_residual_model(
    market_probs_list: Sequence[Sequence[float]],
    feature_vectors: Sequence[Sequence[Optional[float]]],
    outcomes: Sequence[Union[str, int]],
    prev_state: Optional[Dict[str, Any]] = None,
    n_new: Optional[int] = None,
    lambda_grid: Sequence[float] = LAMBDA_GRID,
    fixed_lambda: Optional[float] = None,
    drift_alert_threshold: float = DEFAULT_DRIFT_ALERT_THRESHOLD,
    *,
    folds: Optional[Iterable[Tuple[Sequence[int], Sequence[int]]]] = None,
) -> Dict[str, Any]:
    """Fit a candidate on history eligible at one outer cutoff.

    U4 supplies ascending row indices for expanding inner folds. It owns cutoff
    groups and the three-hour kickoff/result embargo for both inner and outer
    history. No sequence of row numbers is used to infer timestamps. Legacy
    8/10-vector calls without folds can fit a fixed L2 reference only.
    """
    _require_ml()
    n_train = len(outcomes)
    if len(market_probs_list) != n_train or len(feature_vectors) != n_train:
        raise ValueError("market_probs_list, feature_vectors, and outcomes must have the same length.")

    width = len(feature_vectors[0]) if n_train else 0
    version = 3 if width == 14 else 2
    reports, predictions = [], []

    def unavailable(status, reason):
        return {
            "version": version, "fit_status": status, "n_train": n_train,
            "active_dim": 0, "feature_names": [], "selected_lambda": None,
            "alpha_raw": None, "beta_raw": None, "fold_diagnostics": reports,
            "oos_predictions": predictions,
            "diagnostics": {
                "diagnostic_state": status.upper(), "reasons": [reason],
                "n_train": n_train, "n_eval": len(predictions),
            },
        }

    if n_train < MIN_TRAIN_DIM8:
        return unavailable("cold_start", "INSUFFICIENT_TRAIN_SAMPLES")
    if width not in (8, 10, 14) or any(len(row) != width for row in feature_vectors):
        raise ValueError("Expected uniform 8, 10 or 14 dimensional features")
    active_dim = _fit_dim(width, n_train)
    feature_names = list(FEATURE_NAMES_14[:active_dim])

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
    # No signed home indicator: swapping H/A must leave the canonical logits unchanged.
    X_raw = np.asarray(feature_vectors, dtype=np.float64)[:, :active_dim]
    if np.isinf(X_raw).any():
        raise ValueError("Feature values must be finite or missing")

    y_hda_arr = np.asarray(_parse_outcomes(outcomes), dtype=np.int64)
    y_arr = np.asarray(
        [_to_canonical_outcome(int(y_hda_arr[i]), fav_home_flags[i]) for i in range(n_train)],
        dtype=np.int64,
    )

    grid = ([(float(fixed_lambda), 0.0)] if fixed_lambda is not None else
            [(float(lam), ratio) for lam in lambda_grid for ratio in (0.0, 0.5)])
    if not grid or any(lam <= 0 or not math.isfinite(lam) for lam, _ in grid):
        raise ValueError("Regularization must be finite and positive")
    history = []
    for train, test in _validated_folds(folds if folds is not None else (), n_train):
        penalty = _select_penalty(grid, history, set(train))
        report, scores, oos = _score_fold(p_arr, X_raw, y_arr, fav_home_arr, train, test, grid, penalty)
        reports.append(report)
        predictions.extend(oos)
        history.append((set(test), len(test), scores))

    if width == 14 and not history:
        return unavailable("cold_start", "NO_VALIDATED_INNER_FOLDS")
    selected = _select_penalty(grid, history, set(range(n_train)))
    if selected is None:
        return unavailable("not_converged", "NO_CONVERGED_PENALTY_ON_ALL_FOLDS")
    selected_lambda, selected_l1_ratio = selected
    X_full_std, mu_full, sig_full = _fit_scaler(X_raw)
    alpha_std_star, beta_std_star, opt_info = fit_offset_multinomial_logit(
        p_arr, X_full_std, y_arr, lam=selected_lambda, l1_ratio=selected_l1_ratio,
    )
    if not opt_info["success"]:
        return {**unavailable("not_converged", "FINAL_OPTIMIZER_FAILED"), "optimizer": opt_info}
    alpha_raw_star, beta_raw_star = _std_to_raw_params(alpha_std_star, beta_std_star, mu_full, sig_full)
    train_preds = _predict_batch_raw(p_arr, X_full_std, alpha_std_star, beta_std_star)
    train_log_loss = _multiclass_logloss_batch(train_preds, y_arr)

    beta_norm_selected = float(np.linalg.norm(beta_std_star))
    beta_norm_weak_ref = beta_norm_selected
    if selected != (WEAK_REF_LAMBDA, 0.0):
        _, beta_std_weak, ref = fit_offset_multinomial_logit(p_arr, X_full_std, y_arr, lam=WEAK_REF_LAMBDA)
        beta_norm_weak_ref = float(np.linalg.norm(beta_std_weak)) if ref["success"] else None

    # Damping is restricted to compatible feature versions and cannot feed back
    # into historical folds. Old home-indicator states remain inference-only.
    drift_history = []
    eta_t, param_drift_l2 = 1.0, 0.0
    alpha_raw_t, beta_raw_t = alpha_raw_star, beta_raw_star
    if (prev_state and prev_state.get("fit_status") == "ok" and prev_state.get("version") == version
            and prev_state.get("coordinate_frame") == COORDINATE_FRAME_CANONICAL
            and prev_state.get("feature_names") == feature_names):
        alpha_prev = np.asarray(prev_state["alpha_raw"])
        beta_prev = np.asarray(prev_state["beta_raw"])
        inferred_new = n_new if n_new is not None else n_train - prev_state["n_train"]
        eta_t = _compute_damping_eta(n_new=inferred_new, n_total=n_train)
        beta_raw_t = (1.0 - eta_t) * beta_prev + eta_t * beta_raw_star
        # New sparse zeros and unavailable columns must stay inactive after smoothing.
        beta_raw_t[beta_raw_star == 0] = 0
        alpha_raw_t = alpha_std_star - beta_raw_t @ mu_full
        delta = _pack_theta(alpha_raw_t - alpha_prev, (beta_raw_t - beta_prev) * sig_full)
        param_drift_l2 = float(np.linalg.norm(delta))
        drift_history = [*prev_state.get("param_drift_history", []), round(param_drift_l2, 6)]

    indices = [item["index"] for item in predictions]
    diag = evaluate_ternary_health(
        oos_model_probs=[item["probs"] for item in predictions],
        oos_market_probs=p_hda_arr[indices].tolist(),
        oos_outcomes=y_hda_arr[indices].tolist(),
        n_train=n_train,
        train_log_loss=train_log_loss,
        beta_norm_selected=beta_norm_selected,
        beta_norm_weak_ref=beta_norm_weak_ref,
        param_drift_history=drift_history,
        drift_alert_threshold=drift_alert_threshold,
    )

    return {
        "version": version, "fit_status": "ok",
        "coordinate_frame": COORDINATE_FRAME_CANONICAL,
        "n_train": n_train, "active_dim": active_dim, "feature_names": feature_names,
        "selected_lambda": selected_lambda, "selected_l1_ratio": selected_l1_ratio,
        "fold_diagnostics": reports, "oos_predictions": predictions,
        "alpha_raw": alpha_raw_t.tolist(), "beta_raw": beta_raw_t.tolist(),
        "alpha_std": alpha_std_star.tolist(), "beta_std": beta_std_star.tolist(),
        "scaler_mean": mu_full.tolist(), "scaler_std": sig_full.tolist(),
        "beta_norm_selected": beta_norm_selected,
        "beta_norm_weak_ref": beta_norm_weak_ref,
        "damping_eta": round(float(eta_t), 6),
        "param_drift_l2": round(float(param_drift_l2), 6),
        "param_drift_history": drift_history[-20:],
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
    """Predict a shadow candidate only. Ignore any eligibility flags in saved state."""
    norm_p, err = normalize_probs(probs, context="probs")
    if err is not None or norm_p is None:
        return {"status": "error", "error": err}

    raw_top1_idx = max(range(3), key=lambda k: (norm_p[k], -k))
    raw_top1_cls = CLASSES[raw_top1_idx]

    if (
        not isinstance(state, dict)
        or ("fit_status" not in state and state.get("health_state") == "COLD_START")
        or state.get("fit_status", "ok") != "ok"
        or not isinstance(state.get("alpha_raw"), list)
        or not isinstance(state.get("beta_raw"), list)
    ):
        return {
            "status": "cold_start",
            "residual_probs": norm_p,
            "residual_top1_class": raw_top1_cls,
            "residual_vs_raw_reversal": False,
            "residual_feedback_eligible": False,
            "residual_health_state": "COLD_START",
            "active_dim": 0,
            "selected_lambda": None,
            "n_train": int((state or {}).get("n_train", 0)),
            "param_drift_l2": (state or {}).get("param_drift_l2"),
        }

    try:
        if len(state["alpha_raw"]) != 3 or len(state["beta_raw"]) != 3:
            raise ValueError("Residual parameters require exactly three classes")
        alpha_raw = [float(v) for v in state["alpha_raw"]]
        raw_beta = state["beta_raw"]
        if not all(isinstance(row, list) for row in raw_beta):
            raise TypeError("beta_raw rows must be lists")
        beta_raw = [[float(v) for v in row] for row in raw_beta]
        beta_cols = len(beta_raw[0])
        active_dim = int(state.get("active_dim") or beta_cols)
    except (TypeError, ValueError):
        return {
            "status": "error",
            "error": {
                "error_code": "INVALID_RESIDUAL_STATE",
                "message": "Residual state alpha_raw/beta_raw contains non-numeric or malformed entries.",
            },
        }

    is_canonical = state.get("coordinate_frame") == COORDINATE_FRAME_CANONICAL
    expected_cols = (active_dim + 1) if (is_canonical and beta_cols == active_dim + 1) else active_dim

    if (
        active_dim not in (8, 10, 14)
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
    if active_dim == 14:
        means = state.get("scaler_mean")
        if (not is_canonical or expected_cols != 14 or state.get("version") != 3
                or state.get("feature_names") != list(FEATURE_NAMES_14)
                or not isinstance(means, list) or len(means) != 14
                or any(not isinstance(v, (float, int)) or not math.isfinite(v) for v in means)):
            return {"status": "error", "error": {"error_code": "INVALID_RESIDUAL_STATE",
                    "message": "Missing or incompatible training-fold imputer."}}
        x_vec = [mu if value is None else value for value, mu in zip(x_vec, means)]
    if is_canonical:
        prior_vec, fav_is_home = _to_canonical_probs(norm_p)
        if expected_cols == active_dim + 1:
            x_vec = list(x_vec) + [1.0 if fav_is_home else -1.0]
    else:
        prior_vec = norm_p
        fav_is_home = True

    shifts = [alpha_raw[k] + sum(beta_raw[k][j] * x_vec[j] for j in range(expected_cols))
              for k in range(3)]
    if not all(math.isfinite(value) for value in shifts):
        return {
            "status": "error",
            "error": {
                "error_code": "INVALID_RESIDUAL_STATE",
                "message": "Non-finite logit encountered during residual inference.",
            },
        }
    if shifts[0] == shifts[1] == shifts[2]:
        res_probs = norm_p
    else:
        logits = [math.log(p) + shift for p, shift in zip(prior_vec, shifts)]
        max_l = max(logits)
        exps = [math.exp(value - max_l) for value in logits]
        tot = sum(exps)
        res_probs = _from_canonical_probs([e / tot for e in exps], fav_is_home)

    # max retains the first exact tie in H/D/A order, after canonical inversion.
    res_top1_idx = max(range(3), key=res_probs.__getitem__)
    res_top1_cls = CLASSES[res_top1_idx]
    reversal = bool(res_top1_cls != raw_top1_cls)

    return {
        "status": "ok",
        "residual_probs": res_probs,
        "residual_top1_class": res_top1_cls,
        "residual_vs_raw_reversal": reversal,
        "residual_feedback_eligible": False,
        "residual_health_state": "UNVERIFIED",
        "active_dim": active_dim,
        "selected_lambda": state.get("selected_lambda"),
        "n_train": int(state.get("n_train", 0)),
        "param_drift_l2": state.get("param_drift_l2"),
    }


NONFAV_FORK_FEATURES: Tuple[str, ...] = ("ah_flat", "flow_diff")
NONFAV_FORK_MIN_COVERAGE: int = 50
NONFAV_FORK_MIN_TRAIN: int = 20
NONFAV_FORK_MIN_OOS: int = 20


def _extract_nonfav_fork_features(
    probs: Sequence[float],
    market_features: Optional[Dict[str, Any]] = None,
    vector_14: Optional[Sequence[Optional[float]]] = None,
) -> Tuple[Optional[float], Optional[float]]:
    """Extract H/A-symmetric conditional non-favorite fork covariates: (ah_flat, flow_diff)."""
    ah_shift: Optional[float] = None
    d_fav: Optional[float] = None
    d_draw: Optional[float] = None
    if isinstance(vector_14, (list, tuple)) and len(vector_14) >= 14:
        raw_df, raw_ah, raw_dd = vector_14[0], vector_14[3], vector_14[11]
        if isinstance(raw_ah, (int, float)) and not isinstance(raw_ah, bool) and math.isfinite(float(raw_ah)):
            ah_shift = float(raw_ah)
        if isinstance(raw_df, (int, float)) and not isinstance(raw_df, bool) and math.isfinite(float(raw_df)):
            d_fav = float(raw_df)
        if isinstance(raw_dd, (int, float)) and not isinstance(raw_dd, bool) and math.isfinite(float(raw_dd)):
            d_draw = float(raw_dd)
    elif isinstance(market_features, dict):
        v14 = vectorize_market_features(market_features, active_dim=14, probs=probs)
        return _extract_nonfav_fork_features(probs, None, v14)
    ah_flat = (1.0 if abs(ah_shift) < 0.01 else 0.0) if ah_shift is not None else None
    # Exact algebraic identity: d_fav + d_draw + d_dog = 0 => d_draw - d_dog = 2*d_draw + d_fav
    flow_diff = (2.0 * d_draw + d_fav) if (d_fav is not None and d_draw is not None) else None
    return ah_flat, flow_diff


def _fit_binary_offset_logit(prior_logits: Any, X_std: Any, y_bin: Any, lam: float) -> Tuple[float, Any]:
    """Strictly convex L2 prior-offset binary logistic regression: logit(P(D|~FAV)) = prior + alpha + beta @ z."""
    n, d = X_std.shape

    def obj_and_grad(theta: Any) -> Tuple[float, Any]:
        alpha = float(theta[0])
        beta = theta[1:]
        z = np.clip(prior_logits + alpha + X_std @ beta, -30.0, 30.0)
        # Numerically stable binary log-loss: log(1 + exp(z)) - y*z
        loss = float(np.mean(np.logaddexp(0.0, z) - y_bin * z))
        reg = 0.5 * (lam / n) * (float(np.dot(beta, beta)) + 0.1 * alpha * alpha)
        p = 1.0 / (1.0 + np.exp(-z))
        diff = (p - y_bin) / n
        g_alpha = float(np.sum(diff)) + (0.1 * lam / n) * alpha
        g_beta = X_std.T @ diff + (lam / n) * beta
        return loss + reg, np.concatenate(([g_alpha], g_beta))

    res = scipy_minimize(
        obj_and_grad,
        np.zeros(1 + d, dtype=np.float64),
        method="L-BFGS-B",
        jac=True,
        options={"maxiter": 200, "ftol": 1e-12},
    )
    theta = res.x if np.all(np.isfinite(res.x)) else np.zeros(1 + d, dtype=np.float64)
    return float(theta[0]), theta[1:].astype(np.float64)


def _standardize_fork_matrix(X_raw: List[List[Optional[float]]], means: Optional[List[float]] = None,
                             stds: Optional[List[float]] = None) -> Tuple[Any, List[float], List[float]]:
    d = len(NONFAV_FORK_FEATURES)
    if means is None:
        means = []
        for j in range(d):
            vals = [row[j] for row in X_raw if row[j] is not None]
            means.append(sum(vals) / len(vals) if vals else 0.0)
    filled = np.array([[means[j] if row[j] is None else float(row[j]) for j in range(d)] for row in X_raw], dtype=np.float64)
    if stds is None:
        stds = []
        for j in range(d):
            sd = float(np.std(filled[:, j]))
            stds.append(sd if sd > 1e-9 else 1.0)
    Z = (filled - np.array(means, dtype=np.float64)) / np.array(stds, dtype=np.float64)
    return Z, means, stds


def _select_fork_lambda_causal(train_rows: List[Dict[str, Any]], min_inner: int) -> float:
    """Nested causal expanding selection of L2 lambda inside train_rows only (zero lookahead)."""
    # Group train_rows by cutoff_time
    groups: List[Tuple[Any, List[Dict[str, Any]]]] = []
    for r in train_rows:
        dt = r["_cutoff_dt"]
        if not groups or groups[-1][0] != dt:
            groups.append((dt, [r]))
        else:
            groups[-1][1].append(r)

    inner_folds: List[Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]] = []
    prefix: List[Dict[str, Any]] = []
    for cutoff_dt, grp in groups:
        if len(prefix) >= min_inner:
            vis = [r for r in prefix if r["_result_dt"] <= cutoff_dt - HISTORY_EMBARGO]
            if len(vis) >= min_inner:
                inner_folds.append((vis, grp))
        prefix.extend(grp)
    if not inner_folds:
        return 10.0
    if len(inner_folds) > 8:
        stride = max(1, len(inner_folds) // 8)
        sampled = inner_folds[::stride]
        if sampled[-1] is not inner_folds[-1]:
            sampled.append(inner_folds[-1])
        inner_folds = sampled

    best_lam, best_ll = 10.0, math.inf
    for lam in LAMBDA_GRID:
        losses: List[float] = []
        for vis, grp in inner_folds:
            Z_tr, mu, sd = _standardize_fork_matrix([r["_x"] for r in vis])
            pl_tr = np.array([r["_prior_logit"] for r in vis], dtype=np.float64)
            y_tr = np.array([r["_y_draw"] for r in vis], dtype=np.float64)
            alpha, beta = _fit_binary_offset_logit(pl_tr, Z_tr, y_tr, lam)
            Z_te, _, _ = _standardize_fork_matrix([r["_x"] for r in grp], mu, sd)
            pl_te = np.array([r["_prior_logit"] for r in grp], dtype=np.float64)
            y_te = np.array([r["_y_draw"] for r in grp], dtype=np.float64)
            z = np.clip(pl_te + alpha + Z_te @ beta, -30.0, 30.0)
            losses.extend((np.logaddexp(0.0, z) - y_te * z).tolist())
        avg_ll = sum(losses) / len(losses)
        if avg_ll < best_ll - 1e-12:
            best_ll, best_lam = avg_ll, lam
    return best_lam


def fit_nonfav_fork_model(
    samples: Sequence[Dict[str, Any]],
    *,
    as_of: Optional[str] = None,
    min_coverage: int = NONFAV_FORK_MIN_COVERAGE,
    min_train: int = NONFAV_FORK_MIN_TRAIN,
    min_oos: int = NONFAV_FORK_MIN_OOS,
) -> Dict[str, Any]:
    """Strictly causal expanding (+3h embargo) 3-parameter conditional DRAW vs DOG model on real-clocked upsets."""
    as_of_dt = instant(as_of) if as_of else None
    rejected: Dict[str, int] = {}

    def _rej(reason: str) -> None:
        rejected[reason] = rejected.get(reason, 0) + 1

    clean: List[Dict[str, Any]] = []
    seen_ids: set[str] = set()
    for row in samples:
        if not isinstance(row, dict) or _is_truthy_flag(row.get("known_answer_replay")) or row.get("source_error"):
            _rej("INVALID_OR_REPLAY")
            continue
        mid = str(row.get("match_id") or "").strip()
        if not mid or mid in seen_ids:
            _rej("DUPLICATE_OR_MISSING_ID")
            continue
        cutoff_dt = instant(row.get("evidence_cutoff_at", row.get("cutoff_time")))
        ko_dt = instant(row.get("kickoff_at"))
        res_dt = instant(row.get("result_available_at"))
        if not cutoff_dt:
            _rej("MISSING_CUTOFF_CLOCK")
            continue
        if not ko_dt or not res_dt or not (cutoff_dt < ko_dt <= res_dt):
            _rej("MISSING_OR_INVALID_RESULT_CLOCK")
            continue
        if as_of_dt is not None and res_dt > as_of_dt:
            _rej("RESULT_AFTER_AS_OF")
            continue
        outcome = row.get("outcome")
        if outcome not in CLASSES:
            _rej("INVALID_OUTCOME")
            continue
        norm_p, p_err = normalize_probs(row.get("market_probs"), context="market_probs")
        if p_err or norm_p is None:
            _rej("INVALID_MARKET_PROBS")
            continue
        fav_is_home = _is_home_favorite(norm_p)
        fav_cls = "H" if fav_is_home else "A"
        if outcome == fav_cls:
            continue  # Strictly conditional on non-favorite outcomes (DRAW vs DOG)
        can_p, _ = _to_canonical_probs(norm_p)
        p_draw = max(can_p[1], PRIOR_EPS)
        p_dog = max(can_p[2], PRIOR_EPS)
        prior_logit = math.log(p_draw / p_dog)
        x_pair = _extract_nonfav_fork_features(
            norm_p,
            market_features=(row.get("inputs") or {}).get("market_features") if isinstance(row.get("inputs"), dict) else None,
            vector_14=row.get("vector_14"),
        )
        seen_ids.add(mid)
        clean.append({
            "match_id": mid,
            "_cutoff_dt": cutoff_dt,
            "_ko_dt": ko_dt,
            "_result_dt": res_dt,
            "_prior_logit": prior_logit,
            "_p_draw_cond": p_draw / (p_draw + p_dog),
            "_y_draw": 1.0 if outcome == "D" else 0.0,
            "_x": [x_pair[0], x_pair[1]],
        })

    clean.sort(key=lambda r: (r["_cutoff_dt"], r["match_id"]))
    n_real = len(clean)
    base_out: Dict[str, Any] = {
        "status": "cold_start",
        "eligible": False,
        "feature_names": list(NONFAV_FORK_FEATURES),
        "n_real_nonfav": n_real,
        "n_oos": 0,
        "min_coverage": min_coverage,
        "min_oos": min_oos,
        "causal_ok": True,
        "rejected_counts": rejected,
        "gate_reasons": [],
    }
    if not ML_AVAILABLE:
        base_out["gate_reasons"] = ["ML_UNAVAILABLE"]
        return base_out
    if n_real < min_train + 5:
        base_out["gate_reasons"] = ["INSUFFICIENT_NONFAV_SAMPLES"]
        return base_out

    # Expanding causal walk-forward (+3h embargo)
    groups: List[Tuple[Any, List[Dict[str, Any]]]] = []
    for r in clean:
        dt = r["_cutoff_dt"]
        if not groups or groups[-1][0] != dt:
            groups.append((dt, [r]))
        else:
            groups[-1][1].append(r)

    oos_preds: List[Tuple[float, float, float]] = []  # (p_hat, p_mkt, y)
    causal_ok = True
    last_lam = 10.0
    prefix: List[Dict[str, Any]] = []
    for cutoff_dt, grp in groups:
        if len(prefix) >= min_train:
            vis = [r for r in prefix if r["_result_dt"] <= cutoff_dt - HISTORY_EMBARGO]
            if len(vis) >= min_train:
                if any(r["_result_dt"] > cutoff_dt - HISTORY_EMBARGO for r in vis):
                    causal_ok = False
                lam = _select_fork_lambda_causal(vis, min_inner=max(10, min_train // 2))
                last_lam = lam
                Z_tr, mu, sd = _standardize_fork_matrix([r["_x"] for r in vis])
                pl_tr = np.array([r["_prior_logit"] for r in vis], dtype=np.float64)
                y_tr = np.array([r["_y_draw"] for r in vis], dtype=np.float64)
                alpha, beta = _fit_binary_offset_logit(pl_tr, Z_tr, y_tr, lam)
                Z_te, _, _ = _standardize_fork_matrix([r["_x"] for r in grp], mu, sd)
                pl_te = np.array([r["_prior_logit"] for r in grp], dtype=np.float64)
                z_te = np.clip(pl_te + alpha + Z_te @ beta, -30.0, 30.0)
                p_te = 1.0 / (1.0 + np.exp(-z_te))
                for p_hat, r in zip(p_te.tolist(), grp):
                    oos_preds.append((float(p_hat), r["_p_draw_cond"], r["_y_draw"]))
        prefix.extend(grp)

    n_oos = len(oos_preds)
    if n_oos == 0:
        base_out["gate_reasons"] = ["NO_CAUSAL_OOS_FOLDS"]
        return base_out

    def _bin_metrics(pairs: List[Tuple[float, float]]) -> Tuple[float, float, float]:
        brier = sum((p - y) ** 2 for p, y in pairs) / len(pairs)
        ll = sum(-math.log(max(1e-9, min(1.0 - 1e-9, p if y >= 0.5 else 1.0 - p))) for p, y in pairs) / len(pairs)
        hit = sum(int((p >= 0.5) == (y >= 0.5)) for p, y in pairs) / len(pairs)
        return brier, ll, hit

    oos_brier, oos_ll, oos_hit = _bin_metrics([(p, y) for p, _, y in oos_preds])
    mkt_brier, mkt_ll, mkt_hit = _bin_metrics([(pm, y) for _, pm, y in oos_preds])
    brier_delta = oos_brier - mkt_brier
    logloss_delta = oos_ll - mkt_ll

    reasons: List[str] = []
    if not causal_ok:
        reasons.append("CAUSAL_VIOLATION")
    if n_real < min_coverage:
        reasons.append("INSUFFICIENT_COVERAGE")
    if n_oos < min_oos:
        reasons.append("INSUFFICIENT_OOS")
    if brier_delta >= 0.0:
        reasons.append("BRIER_NOT_IMPROVED")
    if logloss_delta >= 0.0:
        reasons.append("LOGLOSS_NOT_IMPROVED")
    eligible = not reasons

    # Fit final exportable pure-JSON raw model on all clean real-clocked non-favorite rows
    final_lam = _select_fork_lambda_causal(clean, min_inner=max(10, min_train // 2))
    Z_all, mu_all, sd_all = _standardize_fork_matrix([r["_x"] for r in clean])
    pl_all = np.array([r["_prior_logit"] for r in clean], dtype=np.float64)
    y_all = np.array([r["_y_draw"] for r in clean], dtype=np.float64)
    alpha_std, beta_std = _fit_binary_offset_logit(pl_all, Z_all, y_all, final_lam)
    beta_raw = [float(beta_std[j] / sd_all[j]) for j in range(len(NONFAV_FORK_FEATURES))]
    alpha_raw = float(alpha_std - sum(beta_raw[j] * mu_all[j] for j in range(len(NONFAV_FORK_FEATURES))))

    return {
        "status": "ok",
        "eligible": eligible,
        "feature_names": list(NONFAV_FORK_FEATURES),
        "n_real_nonfav": n_real,
        "n_oos": n_oos,
        "min_coverage": min_coverage,
        "min_oos": min_oos,
        "causal_ok": causal_ok,
        "selected_lambda": float(final_lam),
        "last_oos_lambda": float(last_lam),
        "oos_brier": round(oos_brier, 6),
        "market_cond_brier": round(mkt_brier, 6),
        "brier_delta": round(brier_delta, 6),
        "oos_logloss": round(oos_ll, 6),
        "market_cond_logloss": round(mkt_ll, 6),
        "logloss_delta": round(logloss_delta, 6),
        "oos_hit_rate": round(oos_hit, 6),
        "market_cond_hit_rate": round(mkt_hit, 6),
        "alpha_raw": round(alpha_raw, 8),
        "beta_raw": [round(v, 8) for v in beta_raw],
        "imputer_mean": [round(v, 8) for v in mu_all],
        "max_kickoff_at": max(r["_ko_dt"] for r in clean).isoformat(),
        "max_result_available_at": max(r["_result_dt"] for r in clean).isoformat(),
        "rejected_counts": rejected,
        "gate_reasons": reasons,
    }


def predict_nonfav_fork(
    probs: Any,
    market_features: Optional[Dict[str, Any]],
    fork_state: Optional[Dict[str, Any]],
    *,
    cutoff_time: Optional[str] = None,
) -> Dict[str, Any]:
    """Pure-stdlib conditional P(DRAW | ~FAV) vs P(DOG | ~FAV) diagnostic (strict 3h causal embargo)."""
    norm_p, err = normalize_probs(probs, context="probs")
    if err is not None or norm_p is None:
        return {"status": "error", "error": err}
    can_p, fav_is_home = _to_canonical_probs(norm_p)
    fav_cls = "H" if fav_is_home else "A"
    dog_cls = "A" if fav_is_home else "H"
    p_draw = max(can_p[1], PRIOR_EPS)
    p_dog = max(can_p[2], PRIOR_EPS)
    mkt_p_d = p_draw / (p_draw + p_dog)
    ah_flat_val, flow_diff_val = _extract_nonfav_fork_features(norm_p, market_features)

    def _base(status: str, eligible: bool = False) -> Dict[str, Any]:
        return {
            "status": status,
            "eligible": eligible,
            "fav_class": fav_cls,
            "dog_class": dog_cls,
            "market_p_draw_given_nonfav": round(mkt_p_d, 6),
            "p_draw_given_nonfav": round(mkt_p_d, 6),
            "p_dog_given_nonfav": round(1.0 - mkt_p_d, 6),
            "fork_lean": "D" if mkt_p_d >= 0.5 else dog_cls,
            "fork_shift_logit": 0.0,
            "ah_flat": (bool(ah_flat_val >= 0.5) if ah_flat_val is not None else None),
            "flow_diff": (round(flow_diff_val, 6) if flow_diff_val is not None else None),
            "n_real_nonfav": int((fork_state or {}).get("n_real_nonfav", 0)),
            "n_oos": int((fork_state or {}).get("n_oos", 0)),
            "oos_brier_delta": (fork_state or {}).get("brier_delta"),
            "oos_logloss_delta": (fork_state or {}).get("logloss_delta"),
        }

    if not isinstance(fork_state, dict) or fork_state.get("status") != "ok":
        return _base("cold_start", False)
    if fork_state.get("eligible") is not True:
        return _base("ineligible", False)

    if cutoff_time is not None:
        cutoff_dt = instant(cutoff_time)
        st_ko = instant(fork_state.get("max_kickoff_at"))
        st_res = instant(fork_state.get("max_result_available_at"))
        if not (cutoff_dt and st_ko and st_res and st_ko <= st_res <= cutoff_dt - HISTORY_EMBARGO):
            return _base("causal_cutoff_fallback", False)

    try:
        alpha = float(fork_state["alpha_raw"])
        beta = [float(v) for v in fork_state["beta_raw"]]
        means = [float(v) for v in fork_state["imputer_mean"]]
        if len(beta) != len(NONFAV_FORK_FEATURES) or len(means) != len(NONFAV_FORK_FEATURES):
            raise ValueError("Invalid nonfav_fork parameter length")
        if not (math.isfinite(alpha) and all(math.isfinite(v) for v in beta + means)):
            raise ValueError("Non-finite nonfav_fork parameters")
    except (KeyError, TypeError, ValueError):
        return _base("invalid_state", False)

    x_in = [means[0] if ah_flat_val is None else ah_flat_val,
            means[1] if flow_diff_val is None else flow_diff_val]
    shift = alpha + beta[0] * x_in[0] + beta[1] * x_in[1]
    logit = max(-30.0, min(30.0, math.log(p_draw / p_dog) + shift))
    p_d_hat = 1.0 / (1.0 + math.exp(-logit))
    out = _base("ok", True)
    out.update({
        "p_draw_given_nonfav": round(p_d_hat, 6),
        "p_dog_given_nonfav": round(1.0 - p_d_hat, 6),
        "fork_lean": "D" if p_d_hat >= 0.5 else dog_cls,
        "fork_shift_logit": round(shift, 6),
    })
    return out
