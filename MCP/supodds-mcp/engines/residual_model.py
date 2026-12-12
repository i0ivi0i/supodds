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

from .common import CLASSES, normalize_probs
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
