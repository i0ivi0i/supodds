"""Pure-stdlib Conformal Prediction (LAC + Mondrian + ACI + Inductive Venn-Abers) engine."""

from __future__ import annotations

import hashlib
import importlib
import math
import os
import pathlib
from bisect import insort
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from . import residual_model as _residual_mod
if not hasattr(_residual_mod, "predict_nonfav_fork"):
    _residual_mod = importlib.reload(_residual_mod)
load_residual_state = _residual_mod.load_residual_state
predict_residual_1x2 = _residual_mod.predict_residual_1x2
predict_nonfav_fork = _residual_mod.predict_nonfav_fork

from .common import (
    BJ_TZ,
    CLASSES,
    _is_strict_finite_number,
    _is_truthy_flag,
    apply_result_floor,
    atomic_write_ledger as _atomic_write_ledger,
    clean_str,
    first_result_rows,
    first_result_times,
    history_visible,
    instant,
    is_valid_sales_date,
    iter_settled_prematch_cards,
    load_ledger as _load_ledger,
    normalize_probs as _normalize_probs,
    parse_timestamp as _parse_timestamp,
    resolve_ledger_path as _resolve_ledger_path,
)


class ConformalEngine:
    """Pure-stdlib Conformal Prediction (LAC + Mondrian + ACI + Inductive Venn-Abers) for 1X2 Football Outcomes."""

    CLASSES: Tuple[str, str, str] = CLASSES
    BJ_TZ = BJ_TZ
    _iter_settled_prematch_cards = staticmethod(iter_settled_prematch_cards)

    @classmethod
    def parse_timestamp(cls, value: Any) -> Optional[datetime]:
        return _parse_timestamp(value)

    @classmethod
    def normalize_probs(cls, probs: Any, context: str = "probs") -> Tuple[Optional[List[float]], Optional[dict]]:
        return _normalize_probs(probs, context=context)

    @staticmethod
    def resolve_ledger_path(ledger_path: Optional[str]) -> Tuple[Optional[pathlib.Path], Optional[dict]]:
        return _resolve_ledger_path(ledger_path, "SPORTS_MATH_CONFORMAL_LEDGER", "data/conformal_calibration.jsonl")

    @staticmethod
    def load_ledger(path: pathlib.Path) -> Tuple[List[Dict[str, Any]], Optional[dict]]:
        return _load_ledger(path)

    @staticmethod
    def atomic_write_ledger(path: pathlib.Path, rows: List[Dict[str, Any]]) -> None:
        _atomic_write_ledger(path, rows, prefix=".conformal_")

    @staticmethod
    def _cutoff(row: dict) -> Optional[datetime]:
        return instant(row.get("evidence_cutoff_at", row.get("cutoff_time")))

    @staticmethod
    def _stream(row: dict) -> Tuple[str, str]:
        return clean_str(row.get("score_source", "market")), clean_str(row.get("strategy_version"))

    @classmethod
    def _record_key(cls, row: dict) -> Tuple[str, str, str]:
        return (clean_str(row.get("match_id")), *cls._stream(row))

    @classmethod
    def sort_key(cls, row: Dict[str, Any]) -> tuple:
        dt = cls._cutoff(row)
        return (dt.isoformat(timespec="microseconds") if dt else "~", *cls._record_key(row))

    @classmethod
    def _valid_score(cls, row: dict) -> bool:
        """A historical grant describes the original run. It never authorizes this candidate."""
        if (row.get("oos") is not True or not isinstance(row.get("eligible"), bool)
                or row.get("score_source") not in ("market", "residual")
                or not isinstance(row.get("strategy_version"), str) or not row["strategy_version"].strip()
                or not clean_str(row.get("match_id")) or "train_until" not in row):
            return False
        if row["train_until"] is None:
            return row.get("score_source") == "market"  # No fitted model on the raw market stream.
        trained, cutoff = instant(row["train_until"]), cls._cutoff(row)
        return bool(trained and cutoff and trained <= cutoff - timedelta(hours=3))

    @classmethod
    def _filter_causal(
        cls,
        rows: List[Dict[str, Any]],
        cutoff_dt: Optional[datetime],
        cutoff_sales_date: Optional[str],
    ) -> List[Dict[str, Any]]:
        # A sales date is not an observation clock. Keep the parameter for old clients.
        if cutoff_dt is None:
            return []
        unique, conflicts = {}, set()
        for row in rows:
            if not isinstance(row, dict) or not history_visible(row, cutoff_dt):
                continue
            if row.get("outcome") not in cls.CLASSES:
                continue
            probs, err = cls.normalize_probs(row.get("probs"))
            if err:
                continue
            key = cls._record_key(row)
            normalized = dict(row, probs=probs)
            if key in unique and unique[key] != normalized:
                conflicts.add(key)  # Conflicting snapshots cannot be resolved by input order.
            unique[key] = normalized
        return sorted((r for k, r in unique.items() if k not in conflicts), key=cls.sort_key)

    @staticmethod
    def finite_sample_quantile(scores: List[float], alpha: float) -> float:
        sv = sorted(scores)
        n = len(sv)
        idx = min(n - 1, max(0, math.ceil((n + 1) * (1.0 - alpha)) - 1))
        return sv[idx]

    @classmethod
    def lac_set(cls, probs: List[float], q_hat: float) -> List[str]:
        cset = [cls.CLASSES[k] for k in range(3) if (1.0 - probs[k]) <= q_hat + 1e-12]
        if not cset:
            best = max(range(3), key=lambda k: probs[k])
            cset = [cls.CLASSES[best]]
        return cset

    @classmethod
    def _pav_venn_abers_binary(cls, cal_pairs: List[Tuple[float, int]], test_score: float) -> Tuple[float, float]:
        """Inductive Venn-Abers via 1D Pool Adjacent Violators with Laplace m=1 smoothing."""
        base_grouped: Dict[float, List[float | int]] = {}
        for s, y in cal_pairs:
            grp = base_grouped.setdefault(float(s), [0.0, 0])
            grp[0] += float(y)
            grp[1] += 1
        t_score = float(test_score)
        base_grouped.setdefault(t_score, [0.0, 0])
        sorted_keys = sorted(base_grouped.keys())

        results: List[float] = []
        for y_hyp in (0, 1):
            stack: List[List[Any]] = []
            for s_val in sorted_keys:
                sum_y, cnt = base_grouped[s_val]
                if s_val == t_score:
                    stack.append([sum_y + float(y_hyp), cnt + 1, True])
                else:
                    stack.append([sum_y, cnt, False])
                while len(stack) >= 2:
                    prev_sum, prev_cnt, prev_test = stack[-2]
                    curr_sum, curr_cnt, curr_test = stack[-1]
                    if (prev_sum / prev_cnt) > (curr_sum / curr_cnt):
                        stack.pop()
                        stack[-1] = [prev_sum + curr_sum, prev_cnt + curr_cnt, prev_test or curr_test]
                    else:
                        break

            p_smooth = 0.5
            for blk_sum, blk_cnt, has_test in stack:
                if has_test:
                    p_smooth = (blk_sum + 1.0) / (blk_cnt + 2.0)
                    break
            results.append(p_smooth)

        return round(min(results), 6), round(max(results), 6)

    @classmethod
    def _pav_venn_abers_binary_raw(cls, cal_pairs: List[Tuple[float, int]], test_score: float) -> Tuple[float, float]:
        """Unsmoothed Inductive Venn-Abers via 1D Pool Adjacent Violators (exact blk_sum / blk_cnt)."""
        base_grouped: Dict[float, List[float | int]] = {}
        for s, y in cal_pairs:
            grp = base_grouped.setdefault(float(s), [0.0, 0])
            grp[0] += float(y)
            grp[1] += 1
        t_score = float(test_score)
        base_grouped.setdefault(t_score, [0.0, 0])
        sorted_keys = sorted(base_grouped.keys())

        results: List[float] = []
        for y_hyp in (0, 1):
            stack: List[List[Any]] = []
            for s_val in sorted_keys:
                sum_y, cnt = base_grouped[s_val]
                if s_val == t_score:
                    stack.append([sum_y + float(y_hyp), cnt + 1, True])
                else:
                    stack.append([sum_y, cnt, False])
                while len(stack) >= 2:
                    prev_sum, prev_cnt, prev_test = stack[-2]
                    curr_sum, curr_cnt, curr_test = stack[-1]
                    if (prev_sum / prev_cnt) > (curr_sum / curr_cnt):
                        stack.pop()
                        stack[-1] = [prev_sum + curr_sum, prev_cnt + curr_cnt, prev_test or curr_test]
                    else:
                        break

            p_raw = 0.5
            for blk_sum, blk_cnt, has_test in stack:
                if has_test:
                    p_raw = blk_sum / blk_cnt
                    break
            results.append(p_raw)

        return min(results), max(results)

    @classmethod
    def _va_multiclass_raw(
        cls,
        cal_rows: List[Dict[str, Any]],
        test_probs: List[float],
    ) -> Tuple[List[float], List[Tuple[float, float]]]:
        """Compute unsmoothed 1-vs-rest [p0_raw, p1_raw] and Vovk-Petej (2014) normalized probabilities."""
        raw_intervals: List[Tuple[float, float]] = []
        p_bin: List[float] = []
        for k, cname in enumerate(cls.CLASSES):
            pairs = [(float(r["probs"][k]), 1 if r["outcome"] == cname else 0) for r in cal_rows]
            p0_raw, p1_raw = cls._pav_venn_abers_binary_raw(pairs, test_probs[k])
            raw_intervals.append((p0_raw, p1_raw))
            denom = 1.0 - p0_raw + p1_raw
            p_k = (p1_raw / denom) if denom > 0.0 else 0.5
            p_bin.append(p_k)
        total = sum(p_bin)
        if total > 0.0:
            va_probs = [p / total for p in p_bin]
        else:
            va_probs = [1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0]
        return va_probs, raw_intervals

    @staticmethod
    def _multiclass_brier(probs: List[float], outcome_idx: int) -> float:
        """Summed 3-class Brier score in [0, 2] matching repository standard."""
        return sum((probs[k] - (1.0 if k == outcome_idx else 0.0)) ** 2 for k in range(3))

    @staticmethod
    def _multiclass_logloss(probs: List[float], outcome_idx: int) -> float:
        """Multiclass cross-entropy log-loss."""
        return -math.log(max(float(probs[outcome_idx]), 1e-15))

    @classmethod
    def _rolling_priors(cls, rows: List[dict], window_size: Optional[int] = None):
        """Advance by result time while keeping each stream ordered by prediction cutoff."""
        pending = sorted(((t, row) for row in rows if (t := instant(row.get("result_available_at")))),
                         key=lambda item: item[0])
        streams: dict[tuple, list] = {}
        cursor = 0
        for row in sorted(rows, key=cls.sort_key):
            cutoff = cls._cutoff(row)
            if not cutoff:
                yield row, []
                continue
            while cursor < len(pending) and pending[cursor][0] <= cutoff - timedelta(hours=3):
                prior = pending[cursor][1]
                stream = cls._stream(prior)
                if history_visible(prior, cutoff) and (stream == ("market", "") or cls._valid_score(prior)):
                    history = streams.setdefault(stream, [])
                    insort(history, prior, key=cls.sort_key)
                    if window_size and len(history) > window_size:
                        history.pop(0)
                cursor += 1
            yield row, streams.get(cls._stream(row), [])

    @classmethod
    def _rolling_va_predictions(cls, causal_rows: List[dict], min_venn_abers: int):
        for row, priors in cls._rolling_priors(causal_rows):
            if len(priors) < min_venn_abers:
                continue
            raw = row["probs"]
            y = cls.CLASSES.index(row["outcome"])
            calibrated, intervals = cls._va_multiclass_raw(priors, raw)
            scores = [1 - p["probs"][y] for p in priors if p["outcome"] == row["outcome"]]
            covered = 1 - raw[y] <= cls.finite_sample_quantile(scores, cls._ALPHA) if scores else None
            yield raw, y, calibrated, intervals, covered

    @classmethod
    def _rolling_va_causal_eval(
        cls,
        causal_rows: List[Dict[str, Any]],
        min_venn_abers: int,
    ) -> Tuple[int, Optional[float], Optional[float]]:
        """Evaluate VA relative to the score actually supplied at each earlier cutoff."""
        va_brier_sum = raw_brier_sum = va_logloss_sum = raw_logloss_sum = 0.0
        n_eval = 0
        for raw_p, y_idx, va_p, _, _ in cls._rolling_va_predictions(causal_rows, min_venn_abers):
            va_brier_sum += cls._multiclass_brier(va_p, y_idx)
            raw_brier_sum += cls._multiclass_brier(raw_p, y_idx)
            va_logloss_sum += cls._multiclass_logloss(va_p, y_idx)
            raw_logloss_sum += cls._multiclass_logloss(raw_p, y_idx)
            n_eval += 1

        if n_eval < cls._MIN_EVAL:
            return n_eval, None, None

        brier_delta = (va_brier_sum - raw_brier_sum) / n_eval
        logloss_delta = (va_logloss_sum - raw_logloss_sum) / n_eval
        return n_eval, brier_delta, logloss_delta

    # Same calibration support and target as the diagnostic VA and rolling loss estimates.
    _MIN_VA, _MIN_EVAL, _ALPHA = 50, 10, 0.20

    @staticmethod
    def _va_shift(raw, calibrated, intervals, coverage_gap) -> List[float]:
        """Reliability declines with marginal interval width and Mondrian coverage error."""
        delta = [(math.log(q) - math.log(p)) * (1 - (hi - lo)) * (1 - abs(gap))
                 for p, q, (lo, hi), gap in zip(raw, calibrated, intervals, coverage_gap)]
        mean = math.fsum(delta) / len(delta)
        return [x - mean for x in delta]

    @classmethod
    def _fit_reliability(cls, folds: list) -> dict:
        """Estimate the scale, class coverage and a common L-infinity cap on inner folds only."""
        gaps = []
        for k in range(3):
            hits = [covered for _, y, _, _, covered in folds if y == k and covered is not None]
            gaps.append(sum(hits) / len(hits) - (1 - cls._ALPHA) if hits else 0.0)
        shifts = [cls._va_shift(p, q, intervals, gaps) for p, _, q, intervals, _ in folds]
        norms = [max(map(abs, shift)) for shift in shifts]
        cap = math.sqrt(math.fsum(x * x for x in norms) / len(norms))
        # Constrain the whole vector together so centering and the direction are preserved.
        bounded = [[d * min(1.0, cap / norm) if norm else 0.0 for d in shift]
                   for shift, norm in zip(shifts, norms)]

        # Convex log loss along the proposed offset. Solve its monotone derivative in [0,1].
        def derivative(weight):
            slope = 0.0
            for (p, y, *_), d in zip(folds, bounded):
                logits = [math.log(pk) + weight * dk for pk, dk in zip(p, d)]
                peak = max(logits)
                terms = [math.exp(x - peak) for x in logits]
                slope += math.fsum(t * dk for t, dk in zip(terms, d)) / sum(terms) - d[y]
            return slope

        if derivative(0.0) >= 0:
            scale = 0.0
        elif derivative(1.0) <= 0:
            scale = 1.0
        else:
            lo, hi = 0.0, 1.0
            while hi - lo > math.ulp(1.0):
                mid = (lo + hi) / 2
                if derivative(mid) < 0:
                    lo = mid
                else:
                    hi = mid
            scale = (lo + hi) / 2
        return {"n_rolling_eval": len(folds), "shift_cap": cap, "coverage_gap": gaps,
                "alpha": cls._ALPHA, "reliability": scale}

    @classmethod
    def calibration_candidate(cls, probs, rows, cutoff_time, source, strategy_version) -> dict:
        """Score one frozen market or residual stream. No publication or online grant here."""
        diagnostics = {"intervals_1x2": None, "eligible_count": 0}
        result = {"source": source, "strategy_version": strategy_version, "available": False,
                  "reason": "INVALID_CALIBRATION_INPUT", "va_mondrian_logit_shift": [0.0] * 3,
                  "n_cal": 0, "train_until": None, "diagnostics": diagnostics, "frozen_params": None}
        raw, err = cls.normalize_probs(probs)
        cutoff = instant(cutoff_time)
        if (err or not cutoff or source not in ("market", "residual") or not isinstance(strategy_version, str)
                or not strategy_version.strip() or not isinstance(rows, (list, tuple))):
            return result
        matched = [r for r in rows if isinstance(r, dict) and r.get("score_source") == source
                   and r.get("strategy_version") == strategy_version and cls._valid_score(r)]
        history = cls._filter_causal(matched, cutoff, None)
        result["n_cal"] = len(history)
        result["reason"] = "NO_MATCHING_OOS_HISTORY"
        if not history:
            return result
        result["train_until"] = max(instant(r["result_available_at"]) for r in history).isoformat()
        calibrated, intervals = cls._va_multiclass_raw(history, raw)
        diagnostics.update(intervals_1x2={c: list(pair) for c, pair in zip(cls.CLASSES, intervals)},
                           va_calibrated_probs=calibrated, eligible_count=sum(r["eligible"] for r in history))
        folds = list(cls._rolling_va_predictions(history, cls._MIN_VA))
        if len(folds) < cls._MIN_EVAL:
            result["reason"] = "INSUFFICIENT_INNER_HISTORY"
            diagnostics["n_rolling_eval"] = len(folds)
            return result
        params = cls._fit_reliability(folds)
        result["frozen_params"] = params
        delta = cls._va_shift(raw, calibrated, intervals, params["coverage_gap"])
        norm = max(map(abs, delta))
        scale = params["reliability"] * min(1.0, params["shift_cap"] / norm) if norm else 0.0
        result.update(available=scale > 0, reason="OK" if scale > 0 else "ZERO_CALIBRATION_WEIGHT",
                      va_mondrian_logit_shift=[x * scale for x in delta])
        return result

    @staticmethod
    def _unready_venn_abers(min_required: int, note: str) -> Dict[str, Any]:
        return {
            "status": "unready",
            "min_required": min_required,
            "note": note,
            "intervals_1x2": None,
            "top1_class": None,
            "max_other_hi_class": None,
            "top1_lo_vs_other_max_hi_gap": None,
            "top1_lo_vs_other_max_hi_overlap": None,
            "runner_up_class": None,
            "runner_up_strict_dominance": None,
            "runner_up_overlap": None,
            "runner_up_vs_raw_second_reversal": None,
            "va_calibrated_probs": None,
            "va_top1_class": None,
            "va_top1_vs_raw_top1_reversal": None,
            "va_top1_margin": None,
            "va_interval_width_max": None,
            "va_strict_top1_dominance": None,
            "n_rolling_eval": None,
            "va_rolling_brier_delta": None,
            "va_rolling_logloss_delta": None,
            "va_primary_feedback_eligible": False,
        }

    @classmethod
    def _attach_residual_model(
        cls,
        result: Dict[str, Any],
        norm_probs: List[float],
        ledger_path: pathlib.Path,
        market_features: Optional[Dict[str, Any]],
        residual_state_path: Optional[str],
        cutoff_dt: datetime,
    ) -> Dict[str, Any]:
        if market_features is None:
            return result
        env_state = os.environ.get("SPORTS_MATH_RESIDUAL_STATE", "").strip()
        raw_rpath = (residual_state_path or "").strip()
        if raw_rpath:
            rpath = pathlib.Path(raw_rpath)
        elif env_state:
            rpath = pathlib.Path(env_state)
        else:
            rpath = ledger_path.parent / "residual_model_state.json"
        state = load_residual_state(rpath)
        result["nonfav_fork"] = predict_nonfav_fork(
            norm_probs,
            market_features,
            state.get("nonfav_fork") if isinstance(state, dict) else None,
            cutoff_time=cutoff_dt.isoformat() if cutoff_dt else None,
        )
        if isinstance(state, dict) and ("max_kickoff_at" in state or "max_result_available_at" in state):
            state_ko_dt = instant(state.get("max_kickoff_at"))
            state_result_dt = instant(state.get("max_result_available_at"))
            if not (cutoff_dt and state_ko_dt and state_result_dt
                    and state_ko_dt <= state_result_dt <= cutoff_dt - timedelta(hours=3)):
                raw_top1_idx = max(range(3), key=lambda k: (norm_probs[k], -k))
                result["residual_model"] = {
                    "status": "causal_cutoff_fallback",
                    "residual_probs": norm_probs,
                    "residual_top1_class": cls.CLASSES[raw_top1_idx],
                    "residual_vs_raw_reversal": False,
                    "residual_feedback_eligible": False,
                    "residual_health_state": (
                        "MISSING_KICKOFF_CLOCK" if not state_ko_dt else
                        "MISSING_RESULT_CLOCK" if not state_result_dt else
                        "CLOCK_MISMATCH" if state_result_dt < state_ko_dt else "CAUSAL_CUTOFF_EXCEEDED"),
                    "active_dim": 0,
                    "selected_lambda": None,
                    "n_train": int(state.get("n_train", 0)),
                    "param_drift_l2": state.get("param_drift_l2"),
                    "state_max_kickoff_at": state.get("max_kickoff_at"),
                    "state_max_result_available_at": state.get("max_result_available_at"),
                    "state_path": str(rpath),
                }
                return result
        res_block = predict_residual_1x2(norm_probs, market_features, state)
        res_block["residual_feedback_eligible"] = False
        res_block["state_path"] = str(rpath)
        result["residual_model"] = res_block
        return result

    @classmethod
    def predict_1x2(
        cls,
        probs: Any,
        cutoff_time: Optional[str] = None,
        cutoff_sales_date: Optional[str] = None,
        alpha: float = 0.20,
        window_size: int = 150,
        ledger_path: Optional[str] = None,
        min_cal: int = 20,
        min_class_cal: int = 15,
        min_venn_abers: int = 50,
        market_features: Optional[Dict[str, Any]] = None,
        residual_state_path: Optional[str] = None,
    ) -> dict:
        norm_probs, p_err = cls.normalize_probs(probs, context="probs")
        if p_err is not None:
            return {"status": "error", "algorithm": "LAC-Mondrian-ACI-VA", "error": p_err}

        if not cutoff_time:
            return {
                "status": "error",
                "algorithm": "LAC-Mondrian-ACI-VA",
                "error": {
                    "error_code": "MISSING_CUTOFF",
                    "message": "An actual cutoff_time is required. A sales date alone cannot establish visibility.",
                },
            }

        cutoff_dt = instant(cutoff_time)
        if cutoff_dt is None:
            return {
                "status": "error",
                "algorithm": "LAC-Mondrian-ACI-VA",
                "error": {
                    "error_code": "INVALID_CUTOFF_TIME",
                    "received": cutoff_time,
                    "message": f"Unable to parse cutoff_time={cutoff_time!r}.",
                },
            }

        if cutoff_sales_date and not is_valid_sales_date(cutoff_sales_date):
            return {
                "status": "error",
                "algorithm": "LAC-Mondrian-ACI-VA",
                "error": {
                    "error_code": "INVALID_CUTOFF_SALES_DATE",
                    "received": cutoff_sales_date,
                    "message": "cutoff_sales_date must be YYYY-MM-DD.",
                },
            }

        alpha_target = max(0.05, min(0.50, float(alpha)))
        win_cap = max(20, int(window_size))
        lpath, l_err = cls.resolve_ledger_path(ledger_path)
        if l_err is not None:
            return {"status": "error", "algorithm": "LAC-Mondrian-ACI-VA", "error": l_err}
        assert lpath is not None

        all_rows, read_err = cls.load_ledger(lpath)
        if read_err is not None:
            return {"status": "error", "algorithm": "LAC-Mondrian-ACI-VA", "error": read_err}

        # Raw OO-EPC market probabilities are strategy-version invariant; pool causal market rows
        # across legacy and versioned streams (deduplicated per match_id), never pooling residuals.
        market_rows = [r for r in all_rows if cls._stream(r)[0] == "market"
                       and (not cls._stream(r)[1] or cls._valid_score(r))]
        causal_all = cls._filter_causal(market_rows, cutoff_dt, cutoff_sales_date)
        by_match: Dict[str, Dict[str, Any]] = {}
        for row in causal_all:
            mid = clean_str(row.get("match_id"))
            if not mid:
                continue
            prev = by_match.get(mid)
            if prev is None or (not cls._stream(prev)[1] and cls._stream(row)[1]):
                by_match[mid] = row
        causal_all = sorted(by_match.values(), key=cls.sort_key)
        causal_rows = causal_all[-win_cap:]
        n_cal = len(causal_rows)

        alpha_t = alpha_target
        if causal_rows:
            last_next = causal_rows[-1].get("alpha_next")
            stored_target = causal_rows[-1].get("alpha_target")
            if (
                _is_strict_finite_number(stored_target)
                and abs(alpha_target - float(stored_target)) <= 1e-9
                and _is_strict_finite_number(last_next)
            ):
                alpha_t = max(0.10, min(0.40, float(last_next)))
        alpha_t = round(alpha_t, 6)

        cls_counts = {c: 0 for c in cls.CLASSES}
        for r in causal_rows:
            cls_counts[r["outcome"]] += 1

        if n_cal < min_cal:
            assert norm_probs is not None
            return cls._attach_residual_model(
                {
                    "status": "insufficient_calibration",
                    "algorithm": "LAC-Mondrian-ACI-VA",
                    "ledger_path": str(lpath),
                    "n_cal": n_cal,
                    "min_cal_required": min_cal,
                    "alpha_target": alpha_target,
                    "alpha_t": alpha_t,
                    "q_hat_lac": None,
                    "prediction_set": None,
                    "set_size": None,
                    "tier": None,
                    "mondrian": {
                        "class_counts": cls_counts,
                        "class_cov": {c: None for c in cls.CLASSES},
                        "draw_under_coverage_z": None,
                        "draw_under_coverage_alert": False,
                        "q_hat_draw": None,
                        "mondrian_draw_repaired": False,
                    },
                    "venn_abers": cls._unready_venn_abers(
                        min_venn_abers,
                        "Marginal 1-vs-rest calibrated intervals (do not sum to 1.0).",
                    ),
                },
                norm_probs=norm_probs,
                ledger_path=lpath,
                market_features=market_features,
                residual_state_path=residual_state_path,
                cutoff_dt=cutoff_dt,
            )

        assert norm_probs is not None
        scores = [1.0 - float(r["probs"][cls.CLASSES.index(r["outcome"])]) for r in causal_rows]
        q_hat = round(cls.finite_sample_quantile(scores, alpha_t), 6)

        cls_hits = {c: 0 for c in cls.CLASSES}
        for r, sc in zip(causal_rows, scores):
            if sc <= q_hat + 1e-12:
                cls_hits[r["outcome"]] += 1
        cls_cov = {
            c: round(cls_hits[c] / cls_counts[c], 4) if cls_counts[c] > 0 else None
            for c in cls.CLASSES
        }
        p0_draw = 1.0 - alpha_t
        draw_z: Optional[float] = None
        draw_alert = False
        q_hat_draw: Optional[float] = None
        if (
            cls_counts["D"] >= min_class_cal
            and cls_counts["D"] > 0
            and 0.0 < p0_draw < 1.0
        ):
            raw_cov_d = cls_hits["D"] / cls_counts["D"]
            se_draw = math.sqrt(p0_draw * (1.0 - p0_draw) / cls_counts["D"])
            z_raw = (raw_cov_d - p0_draw) / se_draw
            draw_z = round(z_raw, 4)
            draw_alert = bool(z_raw <= -1.644854)
            draw_scores = [sc for r, sc in zip(causal_rows, scores) if r["outcome"] == "D"]
            q_hat_draw = round(cls.finite_sample_quantile(draw_scores, alpha_t), 6)

        pred_set = cls.lac_set(norm_probs, q_hat)
        mondrian_draw_repaired = False
        if (
            draw_alert
            and q_hat_draw is not None
            and "D" not in pred_set
            and (1.0 - norm_probs[1]) <= max(q_hat, q_hat_draw) + 1e-12
        ):
            pred_set = [c for c in cls.CLASSES if c in pred_set or c == "D"]
            mondrian_draw_repaired = True
        set_size = len(pred_set)
        tier = {1: "HIGH_CONVICTION", 2: "DUAL_NEEDED", 3: "HIGH_ENTROPY_NO_PARLAY"}[set_size]

        if n_cal >= min_venn_abers:
            intervals: Dict[str, List[float]] = {}
            for k, cname in enumerate(cls.CLASSES):
                pairs = [(float(r["probs"][k]), 1 if r["outcome"] == cname else 0) for r in causal_rows]
                lo, hi = cls._pav_venn_abers_binary(pairs, norm_probs[k])
                intervals[cname] = [lo, hi]
            top1_idx = max(range(3), key=lambda k: (norm_probs[k], -k))
            top1_cls = cls.CLASSES[top1_idx]
            others = [c for c in cls.CLASSES if c != top1_cls]
            raw_second_cls = max(
                others,
                key=lambda c: (norm_probs[cls.CLASSES.index(c)], -cls.CLASSES.index(c)),
            )
            ranked_others = sorted(
                others,
                key=lambda c: (
                    round((intervals[c][0] + intervals[c][1]) / 2.0, 7),
                    intervals[c][1],
                    norm_probs[cls.CLASSES.index(c)],
                    -cls.CLASSES.index(c),
                ),
                reverse=True,
            )
            runner_up_cls, third_cls = ranked_others[0], ranked_others[1]
            runner_up_strict_dom = bool(intervals[runner_up_cls][0] > intervals[third_cls][1] + 1e-12)
            runner_up_ov = bool(intervals[runner_up_cls][0] <= intervals[third_cls][1] + 1e-12)
            runner_up_rev = bool(runner_up_cls != raw_second_cls)
            max_other_hi_cls = max(others, key=lambda c: (intervals[c][1], -cls.CLASSES.index(c)))
            gap = round(intervals[top1_cls][0] - intervals[max_other_hi_cls][1], 6)
            overlap = bool(intervals[top1_cls][0] <= intervals[max_other_hi_cls][1] + 1e-12)

            va_probs_raw, raw_intervals = cls._va_multiclass_raw(causal_rows, norm_probs)
            va_calibrated_probs = [round(p, 6) for p in va_probs_raw]
            max_va = max(va_probs_raw)
            top_va_candidates = [k for k in range(3) if max_va - va_probs_raw[k] <= 1e-9]
            va_top1_idx = max(top_va_candidates, key=lambda k: (norm_probs[k], -k))
            va_top1_cls = cls.CLASSES[va_top1_idx]
            va_top1_rev = bool(va_top1_cls != top1_cls)
            va_other_max = max(va_probs_raw[k] for k in range(3) if k != va_top1_idx)
            va_top1_margin = round(max(0.0, va_probs_raw[va_top1_idx] - va_other_max), 6)
            va_interval_width_max = round(max(p1 - p0 for p0, p1 in raw_intervals), 6)
            va_other_max_hi_raw = max(raw_intervals[k][1] for k in range(3) if k != va_top1_idx)
            va_strict_top1_dom = bool(raw_intervals[va_top1_idx][0] > va_other_max_hi_raw + 1e-12)

            n_rolling_eval, raw_brier_delta, raw_logloss_delta = cls._rolling_va_causal_eval(
                causal_rows,
                min_venn_abers=min_venn_abers,
            )
            va_rolling_brier_delta = round(raw_brier_delta, 6) if raw_brier_delta is not None else None
            va_rolling_logloss_delta = round(raw_logloss_delta, 6) if raw_logloss_delta is not None else None
            # Positive diagnostics do not constitute a published qualification.

            va_block: Dict[str, Any] = {
                "status": "ok",
                "min_required": min_venn_abers,
                "note": "Marginal 1-vs-rest Laplace-smoothed PAV intervals in (0, 1); do not sum to 1.0.",
                "intervals_1x2": intervals,
                "top1_class": top1_cls,
                "max_other_hi_class": max_other_hi_cls,
                "top1_lo_vs_other_max_hi_gap": gap,
                "top1_lo_vs_other_max_hi_overlap": overlap,
                "runner_up_class": runner_up_cls,
                "runner_up_strict_dominance": runner_up_strict_dom,
                "runner_up_overlap": runner_up_ov,
                "runner_up_vs_raw_second_reversal": runner_up_rev,
                "va_calibrated_probs": va_calibrated_probs,
                "va_top1_class": va_top1_cls,
                "va_top1_vs_raw_top1_reversal": va_top1_rev,
                "va_top1_margin": va_top1_margin,
                "va_interval_width_max": va_interval_width_max,
                "va_strict_top1_dominance": va_strict_top1_dom,
                "n_rolling_eval": n_rolling_eval,
                "va_rolling_brier_delta": va_rolling_brier_delta,
                "va_rolling_logloss_delta": va_rolling_logloss_delta,
                "va_primary_feedback_eligible": False,
            }
        else:
            va_block = cls._unready_venn_abers(
                min_venn_abers,
                "Marginal 1-vs-rest Laplace-smoothed PAV intervals require >= 50 causal samples.",
            )

        return cls._attach_residual_model(
            {
                "status": "ok",
                "algorithm": "LAC-Mondrian-ACI-VA",
                "ledger_path": str(lpath),
                "n_cal": n_cal,
                "window_size": win_cap,
                "alpha_target": alpha_target,
                "alpha_t": alpha_t,
                "q_hat_lac": q_hat,
                "prediction_set": pred_set,
                "set_size": set_size,
                "tier": tier,
                "mondrian": {
                    "class_counts": cls_counts,
                    "class_cov": cls_cov,
                    "draw_under_coverage_z": draw_z,
                    "draw_under_coverage_alert": draw_alert,
                    "q_hat_draw": q_hat_draw,
                    "mondrian_draw_repaired": mondrian_draw_repaired,
                },
                "venn_abers": va_block,
            },
            norm_probs=norm_probs,
            ledger_path=lpath,
            market_features=market_features,
            residual_state_path=residual_state_path,
            cutoff_dt=cutoff_dt,
        )

    @classmethod
    def _replay_aci_rows(
        cls,
        rows: List[Dict[str, Any]],
        alpha_target: float = 0.20,
        gamma: float = 0.05,
        min_cal: int = 20,
        window_size: int = 150,
    ) -> List[Dict[str, Any]]:
        """Sort rows chronologically and deterministically compute/preserve LAC & ACI fields."""
        valid = []
        for raw in rows:
            row = dict(raw)
            norm_p, err = cls.normalize_probs(row.get("probs"), context="probs")
            if err is not None or norm_p is None:
                continue
            row["probs"] = norm_p
            outcome = row.get("outcome")
            if outcome not in cls.CLASSES:
                continue
            lac_sc = round(1.0 - row["probs"][cls.CLASSES.index(outcome)], 6)
            row["lac_score"] = lac_sc
            row["alpha_target"] = round(float(row.get("alpha_target") or alpha_target), 6)

            valid.append(row)

        out: List[Dict[str, Any]] = []
        for row, priors in cls._rolling_priors(valid, window_size):
            outcome = row["outcome"]
            prior_scores = [p["lac_score"] for p in priors]
            alpha_curr = priors[-1]["alpha_next"] if priors else alpha_target

            if len(prior_scores) < min_cal:
                row["covered_lac"] = None
                row["alpha_used"] = round(float(alpha_target), 6)
                row["alpha_next"] = round(float(alpha_target), 6)
            else:
                frozen_set = row.get("frozen_prediction_set")
                if isinstance(frozen_set, list) and all(x in cls.CLASSES for x in frozen_set) and len(frozen_set) > 0:
                    used_a = row.get("frozen_alpha_t")
                    alpha_used = max(0.10, min(0.40, float(used_a))) if isinstance(used_a, (int, float)) else alpha_curr
                    covered = outcome in frozen_set
                else:
                    alpha_used = alpha_curr
                    q_hat = cls.finite_sample_quantile(prior_scores, alpha_used)
                    covered = outcome in cls.lac_set(row["probs"], q_hat)
                err_t = 0.0 if covered else 1.0
                alpha_next = max(0.10, min(0.40, alpha_used + float(gamma) * (float(alpha_target) - err_t)))
                row["covered_lac"] = covered
                row["alpha_used"] = round(alpha_used, 6)
                row["alpha_next"] = round(alpha_next, 6)

            out.append(row)
        return out

    @classmethod
    def record_outcomes(
        cls,
        records: Any,
        ledger_path: Optional[str] = None,
        alpha_target: float = 0.20,
        gamma: float = 0.05,
        min_cal: int = 20,
    ) -> dict:
        if not isinstance(records, list) or len(records) == 0:
            return {"status": "error", "error": {"error_code": "EMPTY_RECORDS", "message": "records must be a non-empty list."}}

        lpath, l_err = cls.resolve_ledger_path(ledger_path)
        if l_err is not None:
            return {"status": "error", "error": l_err}
        assert lpath is not None

        existing, read_err = cls.load_ledger(lpath)
        if read_err is not None:
            return {"status": "error", "error": read_err}

        existing_ids = {cls._record_key(r) for r in existing}
        first_seen = first_result_rows(existing)
        skipped: List[Dict[str, str]] = []
        valid_candidates: List[Dict[str, Any]] = []

        for idx, rec in enumerate(records):
            if not isinstance(rec, dict):
                skipped.append({"index": str(idx), "reason": "INVALID_RECORD_TYPE"})
                continue
            mid = clean_str(rec.get("match_id"))
            if not mid:
                skipped.append({"index": str(idx), "reason": "MISSING_MATCH_ID"})
                continue
            if _is_truthy_flag(rec.get("known_answer_replay")):
                skipped.append({"match_id": mid, "reason": "KNOWN_ANSWER_REPLAY_REJECTED"})
                continue
            record_key = cls._record_key(rec)
            if record_key in existing_ids:
                skipped.append({"match_id": mid, "reason": "DUPLICATE_MATCH_ID"})
                continue
            outcome = str(rec.get("outcome", "")).strip().upper()
            if outcome not in cls.CLASSES:
                skipped.append({"match_id": mid, "reason": f"INVALID_OUTCOME:{outcome}"})
                continue
            norm_p, p_err = cls.normalize_probs(rec.get("probs"), context=f"{mid}.probs")
            if p_err is not None or norm_p is None:
                skipped.append({"match_id": mid, "reason": p_err["error_code"] if p_err else "INVALID_PROBS"})
                continue
            ko_str = str(rec.get("kickoff_at", "")).strip()
            ko_dt = instant(ko_str)
            if ko_dt is None:
                skipped.append({"match_id": mid, "reason": "INVALID_KICKOFF_AT"})
                continue
            sd_str = str(rec.get("sales_date", "")).strip()
            if not is_valid_sales_date(sd_str):
                skipped.append({"match_id": mid, "reason": "INVALID_SALES_DATE"})
                continue
            ct_dt = cls._cutoff(rec)
            if ct_dt is None or ("cutoff_time" in rec and instant(rec["cutoff_time"]) != ct_dt):
                skipped.append({"match_id": mid, "reason": "MISSING_OR_INVALID_CUTOFF"})
                continue
            if ct_dt >= ko_dt:
                skipped.append({"match_id": mid, "reason": "NON_PREMATCH_CUTOFF"})
                continue
            if "alpha_t" in rec and rec["alpha_t"] is not None and not _is_strict_finite_number(rec["alpha_t"]):
                skipped.append({"match_id": mid, "reason": "INVALID_ALPHA_T"})
                continue

            result_at = rec.get("result_available_at")
            if result_at is not None:
                result_dt = instant(result_at)
                if not result_dt or result_dt < ko_dt:
                    skipped.append({"match_id": mid, "reason": "INVALID_RESULT_AVAILABLE_AT"})
                    continue
            versioned = any(k in rec for k in ("strategy_version", "train_until", "oos", "eligible"))
            if (rec.get("score_source", "market") not in ("market", "residual")
                    or ((record_key[1] == "residual" or versioned) and not cls._valid_score(rec))):
                skipped.append({"match_id": mid, "reason": "INVALID_OOS_SCORE"})
                continue
            row_obj: Dict[str, Any] = {
                "match_id": mid,
                "sales_date": sd_str,
                "kickoff_at": ko_str,
                "cutoff_time": rec.get("cutoff_time", rec.get("evidence_cutoff_at")),
                "result_available_at": result_at,
                "league": clean_str(rec.get("league")),
                "probs": norm_p,
                "outcome": outcome,
                "source_card": clean_str(rec.get("source_card")),
            }
            for field in ("score_source", "strategy_version", "train_until", "oos", "eligible", "evidence_cutoff_at",
                          "settlement_status", "actual_1x2_primary", "context_bucket", "high_conviction", "primary_source",
                          "fused_probs", "va_calibrated_probs", "residual_probs", "input_sha256", "result_sha256", "result_source"):
                if field in rec:
                    row_obj[field] = rec[field]
            if result_at is not None:
                apply_result_floor(row_obj, result_dt, first_seen.get(mid))
            if isinstance(rec.get("prediction_set"), list):
                row_obj["frozen_prediction_set"] = [str(x).upper() for x in rec["prediction_set"] if str(x).upper() in cls.CLASSES]
            if _is_strict_finite_number(rec.get("alpha_t")):
                row_obj["frozen_alpha_t"] = round(float(rec["alpha_t"]), 6)

            existing_ids.add(record_key)
            valid_candidates.append(row_obj)

        if not valid_candidates:
            last_alpha = existing[-1].get("alpha_next", alpha_target) if existing else alpha_target
            return {
                "status": "ok",
                "ledger_path": str(lpath),
                "added_count": 0,
                "skipped": skipped,
                "total_rows": len(existing),
                "latest_alpha_t": last_alpha,
            }

        replayed = cls._replay_aci_rows(existing + valid_candidates, alpha_target=alpha_target, gamma=gamma, min_cal=min_cal)
        cls.atomic_write_ledger(lpath, replayed)

        added_ids = {cls._record_key(r) for r in valid_candidates}
        accepted = [r for r in replayed if cls._record_key(r) in added_ids]
        scored_rows = [r for r in replayed if r.get("covered_lac") is not None]
        cov_rate = round(sum(1 for r in scored_rows if r["covered_lac"]) / len(scored_rows), 4) if scored_rows else None
        latest_alpha = replayed[-1].get("alpha_next", alpha_target) if replayed else alpha_target

        return {
            "status": "ok",
            "ledger_path": str(lpath),
            "added_count": len(accepted),
            "skipped": skipped,
            "total_rows": len(replayed),
            "latest_alpha_t": latest_alpha,
            "empirical_lac_coverage": cov_rate,
            "scored_rows": len(scored_rows),
        }

    @classmethod
    def verify_ledger_file(cls, ledger_path: str, min_rows: int = 50) -> Tuple[bool, str]:
        p = pathlib.Path(ledger_path)
        rows, err = cls.load_ledger(p)
        if err is not None:
            return False, f"ERR {err}"
        if len(rows) < min_rows:
            return False, f"ERR row_count={len(rows)} < min_rows={min_rows}"
        seen_ids = set()
        prev_key: Optional[tuple] = None
        for idx, r in enumerate(rows):
            mid = str(r.get("match_id", ""))
            record_key = cls._record_key(r)
            if not record_key[0] or record_key in seen_ids:
                return False, f"ERR duplicate_or_empty_match_id at row {idx}: {mid!r}"
            seen_ids.add(record_key)
            if r.get("outcome") not in cls.CLASSES:
                return False, f"ERR invalid outcome at {mid}: {r.get('outcome')!r}"
            _, p_err = cls.normalize_probs(r.get("probs"), context=mid)
            if p_err is not None:
                return False, f"ERR invalid probs at {mid}: {p_err}"
            if idx < 20 and r.get("covered_lac") is not None:
                return False, f"ERR expected covered_lac=null for early row {idx} ({mid})"
            key = cls.sort_key(r)
            if prev_key is not None and key < prev_key:
                return False, f"ERR unsorted ledger at {mid}: {key} < {prev_key}"
            prev_key = key
        digest = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
        return True, f"LEDGER_OK {len(rows)} sha256={digest}"

    @classmethod
    def bootstrap_from_repo(cls, repo_root: str, output_path: str) -> Tuple[int, str]:
        """Rebuild legacy market diagnostics while retaining independently frozen OOS forecasts."""
        out_p = pathlib.Path(output_path)
        existing, err = cls.load_ledger(out_p)
        if err:
            raise RuntimeError(f"Cannot recover prior calibration clocks: {err}")
        first_seen = first_result_times(existing)
        legacy = {r["match_id"]: r for r in existing if cls._stream(r) == ("market", "")}
        records = [r for r in existing if cls._stream(r) != ("market", "")]
        market_ids = {r["match_id"] for r in records if cls._stream(r)[0] == "market"}
        for mid, sales_date, ko_dt, oc_dt, ident, _dec, ms, norm_p, outcome in cls._iter_settled_prematch_cards(repo_root):
            if mid in market_ids:
                continue
            cutoff = instant(ms["data_ref"].get("odds_cutoff"))
            records.append({
                **legacy.get(mid, {}),
                "match_id": mid,
                "sales_date": sales_date,
                "kickoff_at": ko_dt.astimezone(cls.BJ_TZ).isoformat(),
                "cutoff_time": cutoff.astimezone(cls.BJ_TZ).isoformat() if cutoff == oc_dt else None,
                "result_available_at": first_seen.get(mid),
                "league": str(ident.get("league", "")).strip(),
                "probs": norm_p,
                "outcome": outcome,
                "source_card": f"data/{sales_date}/cards/{mid}.yaml",
            })

        replayed = cls._replay_aci_rows(records, alpha_target=0.20, gamma=0.05, min_cal=20)
        cls.atomic_write_ledger(out_p, replayed)
        ok, msg = cls.verify_ledger_file(str(out_p), min_rows=0)
        if not ok:
            raise RuntimeError(f"Bootstrap failed verification: {msg}")
        return len(replayed), msg
