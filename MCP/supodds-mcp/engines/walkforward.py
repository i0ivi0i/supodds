"""Read-only full-corpus SQLite Walk-Forward backtest engine & single-writer residual bootstrap CLI (KTD11 / U9).

Guarantees:
- Opens every historical `data/{sales_date}/{matchId}.db` strictly read-only (`?mode=ro` via `feature_extractor`).
- Never creates `-wal` / `-shm` sidecars or mutates any `.db` file.
- Enforces strict temporal causality on every fold: `max(train.kickoff_at) <= min(test.kickoff_at) - 3h`.
- Evaluates on full-slate `N_wf` single primary metric (KD5 hard gate) plus read-only `high_conviction_track`.
- Reports both UNGATED raw residual / VA metrics and GATED self-protected metrics honestly.
- Supports atomic `--bootstrap-state` (`os.replace`) to persist `data/residual_features.jsonl` and
  `data/residual_model_state.json` ready for `< 50 ms` prematch `conformal_predict_1x2` inference.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import sqlite3
import sys
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

# Allow direct CLI execution (`py -3.13 MCP/supodds-mcp/engines/walkforward.py`) as well as package import
if __package__ in (None, ""):
    _PKG_PARENT = str(pathlib.Path(__file__).resolve().parents[1])
    if _PKG_PARENT not in sys.path:
        sys.path.insert(0, _PKG_PARENT)
    from engines.common import (  # type: ignore[import-not-found]
        BJ_TZ,
        CLASSES,
        atomic_write_ledger,
        clean_str,
        is_valid_sales_date,
        normalize_probs,
        parse_timestamp,
    )
    from engines.conformal import ConformalEngine  # type: ignore[import-not-found]
    from engines.diagnostics import DEFAULT_TRAILING_WINDOW, compute_corp_mcb_dsc  # type: ignore[import-not-found]
    from engines.feature_extractor import extract_features_from_db  # type: ignore[import-not-found]
    from engines.residual_model import (  # type: ignore[import-not-found]
        MIN_TRAIN_DIM8,
        fit_residual_model,
        is_ml_available,
        predict_residual_1x2,
        save_residual_state,
    )
    from engines.sync import _choe_ramdas_e_ab_pos  # type: ignore[import-not-found]
else:
    from .common import (
        BJ_TZ,
        CLASSES,
        atomic_write_ledger,
        clean_str,
        is_valid_sales_date,
        normalize_probs,
        parse_timestamp,
    )
    from .conformal import ConformalEngine
    from .diagnostics import DEFAULT_TRAILING_WINDOW, compute_corp_mcb_dsc
    from .feature_extractor import extract_features_from_db
    from .residual_model import (
        MIN_TRAIN_DIM8,
        fit_residual_model,
        is_ml_available,
        predict_residual_1x2,
        save_residual_state,
    )
    from .sync import _choe_ramdas_e_ab_pos

_MATCH_ID_RE = re.compile(r"\b(\d{7})\b")
_FULL_TIME_RE = re.compile(r"full_time=(\d{1,2}):(\d{1,2})")
_FINISHED_PAREN_RE = re.compile(r"(?:已完场|完场)[^|\n]*?\(\s*(\d{1,2})\s*:\s*(\d{1,2})")
_SCORE_RE = re.compile(r"(?<!\d)(\d{1,2}):(\d{1,2})(?!\d)")
_TIME_PREFIX_RE = re.compile(r"\d{2}-\d{2}\s*$")

DEFAULT_CAUSAL_BUFFER_HOURS: float = 3.0
DEFAULT_HIGH_CONVICTION_PROB: float = 0.55
DEFAULT_VA_MIN_CAL: int = 50
DEFAULT_VA_WINDOW: int = 150


def _argmax_class(probs: Sequence[float]) -> str:
    idx = max(range(3), key=lambda k: (float(probs[k]), -k))
    return CLASSES[idx]


def _multiclass_brier(probs: Sequence[float], y_idx: int) -> float:
    return sum((float(probs[k]) - (1.0 if k == y_idx else 0.0)) ** 2 for k in range(3))


def _multiclass_logloss(probs: Sequence[float], y_idx: int) -> float:
    return -math.log(max(float(probs[y_idx]), 1e-15))


def _parse_scores_from_markdown(md_path: pathlib.Path) -> Dict[str, Tuple[int, int]]:
    """Parse real final scores `{match_id: (home_goals, away_goals)}` from meta.md or journal.md."""
    scores: Dict[str, Tuple[int, int]] = {}
    if not md_path.is_file():
        return scores
    try:
        text = md_path.read_text(encoding="utf-8-sig", errors="ignore")
    except OSError:
        return scores

    for line in text.splitlines():
        if not (line.startswith("|") or "[SCORE-PROVENANCE-GATE]" in line):
            continue
        m_id = _MATCH_ID_RE.search(line)
        if not m_id:
            continue
        mid = m_id.group(1)
        if mid in scores:
            continue

        # 1. Explicit provenance gate token `full_time=H:A`
        m_ft = _FULL_TIME_RE.search(line)
        if m_ft:
            h, a = int(m_ft.group(1)), int(m_ft.group(2))
            if h <= 15 and a <= 15:
                scores[mid] = (h, a)
                continue

        # 2. Explicit schedule table finished pattern `已完场 (H:A)` or `已完场 (H:A, 半x:y)`
        m_fin = _FINISHED_PAREN_RE.search(line)
        if m_fin:
            h, a = int(m_fin.group(1)), int(m_fin.group(2))
            if h <= 15 and a <= 15:
                scores[mid] = (h, a)
                continue

        # 3. Fallback table line containing finished/settled markers (ignoring kickoff HH:MM & half-time 半x:y)
        if any(k in line for k in ("完场", "✅", "❌")):
            for m_sc in _SCORE_RE.finditer(line):
                h, a = int(m_sc.group(1)), int(m_sc.group(2))
                before = line[max(0, m_sc.start() - 6) : m_sc.start()]
                if before.endswith("半"):
                    continue
                if h <= 12 and a <= 12 and not _TIME_PREFIX_RE.search(before):
                    scores[mid] = (h, a)
                    break

    return scores


def discover_settled_db_samples(
    repo_root: Union[str, pathlib.Path],
) -> Dict[str, Any]:
    """Read-only discover all historical `.db` files, align settled scores, and extract 10D physical features."""
    root = pathlib.Path(repo_root).resolve()
    data_dir = root / "data"
    if not data_dir.is_dir():
        return {
            "n_db_total": 0,
            "n_score_matched": 0,
            "n_extracted": 0,
            "skipped": [],
            "samples": [],
        }

    day_dirs = sorted(
        p for p in data_dir.iterdir() if p.is_dir() and is_valid_sales_date(p.name)
    )

    # First pass: collect per-day and global fallback score maps from meta.md -> journal.md
    day_scores: Dict[str, Dict[str, Tuple[int, int]]] = {}
    global_scores: Dict[str, Tuple[int, int]] = {}
    for day_dir in day_dirs:
        sd = day_dir.name
        smap: Dict[str, Tuple[int, int]] = {}
        for src_name in ("meta.md", "journal.md"):
            parsed = _parse_scores_from_markdown(day_dir / src_name)
            for mid, sc in parsed.items():
                smap.setdefault(mid, sc)
                global_scores.setdefault(mid, sc)
        day_scores[sd] = smap

    n_db_total = 0
    n_score_matched = 0
    seen_ids: set[str] = set()
    samples: List[Dict[str, Any]] = []
    skipped: List[Dict[str, str]] = []

    for day_dir in day_dirs:
        sd = day_dir.name
        smap = day_scores.get(sd, {})
        for db_path in sorted(day_dir.glob("*.db")):
            n_db_total += 1
            mid = db_path.stem
            if mid in seen_ids:
                skipped.append({"match_id": mid, "sales_date": sd, "reason": "DUPLICATE_MATCH_ID"})
                continue

            score_pair = smap.get(mid) or global_scores.get(mid)
            if score_pair is None:
                skipped.append({"match_id": mid, "sales_date": sd, "reason": "UNMATCHED_SCORE"})
                continue

            n_score_matched += 1
            try:
                feat = extract_features_from_db(db_path)
            except (FileNotFoundError, ValueError, OSError, sqlite3.Error) as exc:
                skipped.append({"match_id": mid, "sales_date": sd, "reason": f"EXTRACT_ERROR:{exc}"})
                continue

            ko_dt = parse_timestamp(feat.get("kickoff_at"))
            if ko_dt is None:
                skipped.append({"match_id": mid, "sales_date": sd, "reason": "INVALID_KICKOFF"})
                continue

            norm_p, p_err = normalize_probs(feat.get("market_probs"), context=mid)
            if p_err is not None or norm_p is None:
                skipped.append({"match_id": mid, "sales_date": sd, "reason": "INVALID_MARKET_PROBS"})
                continue

            hg, ag = score_pair
            outcome = "H" if hg > ag else ("D" if hg == ag else "A")
            ko_iso_bj = ko_dt.astimezone(BJ_TZ).isoformat()
            cutoff_iso_bj = (ko_dt - timedelta(minutes=1)).astimezone(BJ_TZ).isoformat()

            seen_ids.add(mid)
            samples.append(
                {
                    "match_id": mid,
                    "sales_date": sd,
                    "kickoff_dt": ko_dt,
                    "kickoff_at": ko_iso_bj,
                    "cutoff_time": cutoff_iso_bj,
                    "market_probs": [round(float(x), 6) for x in norm_p],
                    "outcome": outcome,
                    "vector_10": [round(float(x), 6) for x in feat["vector_10"]],
                    "features_dict": feat["features_dict"],
                    "source_db": f"data/{sd}/{mid}.db",
                }
            )

    samples.sort(key=lambda r: (r["kickoff_dt"], r["sales_date"], r["match_id"]))
    return {
        "n_db_total": n_db_total,
        "n_score_matched": n_score_matched,
        "n_extracted": len(samples),
        "skipped": skipped,
        "samples": samples,
    }


def _summarize_prob_track(
    probs_list: Sequence[Sequence[float]],
    outcomes: Sequence[str],
    market_probs_list: Optional[Sequence[Sequence[float]]] = None,
) -> Dict[str, Any]:
    n = len(outcomes)
    if n == 0:
        return {
            "n": 0,
            "hits": 0,
            "hit_rate": None,
            "brier": None,
            "log_loss": None,
            "n_discordant": 0,
            "e_ab_pos": 1.0,
            "corp_mcb_dsc": None,
        }

    hits = 0
    brier_sum = 0.0
    ll_sum = 0.0
    discordant_deltas: List[int] = []

    for idx, (p, y) in enumerate(zip(probs_list, outcomes)):
        y_idx = CLASSES.index(y)
        pred_cls = _argmax_class(p)
        hit = 1 if pred_cls == y else 0
        hits += hit
        brier_sum += _multiclass_brier(p, y_idx)
        ll_sum += _multiclass_logloss(p, y_idx)
        if market_probs_list is not None:
            mkt_cls = _argmax_class(market_probs_list[idx])
            if pred_cls != mkt_cls:
                mkt_hit = 1 if mkt_cls == y else 0
                discordant_deltas.append(hit - mkt_hit)

    corp = compute_corp_mcb_dsc(probs_list, outcomes)
    return {
        "n": n,
        "hits": hits,
        "hit_rate": round(hits / n, 4),
        "brier": round(brier_sum / n, 6),
        "log_loss": round(ll_sum / n, 6),
        "n_discordant": len(discordant_deltas),
        "e_ab_pos": _choe_ramdas_e_ab_pos(discordant_deltas),
        "corp_mcb_dsc": {
            "brier": round(float(corp["brier"]), 6),
            "mcb": round(float(corp["mcb"]), 6),
            "dsc": round(float(corp["dsc"]), 6),
            "unc": round(float(corp["unc"]), 6),
            "log_loss": round(float(corp["log_loss"]), 6),
            "identity_error": corp["identity_error"],
        },
    }


def _evaluate_va_for_fold(
    train_rows: Sequence[Dict[str, Any]],
    test_rows: Sequence[Dict[str, Any]],
    prior_oos_va_eligible: bool,
    min_venn_abers: int = DEFAULT_VA_MIN_CAL,
    window_size: int = DEFAULT_VA_WINDOW,
) -> Tuple[List[List[float]], List[List[float]], int, bool]:
    """Compute raw and self-gated unsmoothed multiclass VA predictions for a single causal fold."""
    if len(train_rows) < min_venn_abers:
        mkt = [list(r["market_probs"]) for r in test_rows]
        return mkt, mkt, 0, False

    cal_rows = [
        {
            "probs": list(r["market_probs"]),
            "outcome": r["outcome"],
            "kickoff_at": r["kickoff_at"],
            "sales_date": r["sales_date"],
        }
        for r in train_rows[-window_size:]
    ]

    n_rolling_eval, brier_delta, ll_delta = ConformalEngine._rolling_va_causal_eval(
        cal_rows,
        min_venn_abers=min_venn_abers,
    )
    fold_va_eligible = bool(
        len(cal_rows) >= max(50, min_venn_abers)
        and n_rolling_eval >= 10
        and brier_delta is not None
        and ll_delta is not None
        and brier_delta <= 0.0
        and ll_delta <= 0.0
        and prior_oos_va_eligible
    )

    va_raw_list: List[List[float]] = []
    va_gated_list: List[List[float]] = []
    n_gated_active = 0

    for r in test_rows:
        mkt_p = list(r["market_probs"])
        va_p, raw_intervals = ConformalEngine._va_multiclass_raw(cal_rows, mkt_p)
        va_raw_list.append([round(x, 6) for x in va_p])

        max_va = max(va_p)
        top_cands = [k for k in range(3) if max_va - va_p[k] <= 1e-9]
        va_top1_idx = max(top_cands, key=lambda k: (mkt_p[k], -k))
        va_other_hi = max(raw_intervals[k][1] for k in range(3) if k != va_top1_idx)
        strict_dom = bool(raw_intervals[va_top1_idx][0] > va_other_hi + 1e-12)

        if fold_va_eligible and strict_dom:
            va_gated_list.append([round(x, 6) for x in va_p])
            n_gated_active += 1
        else:
            va_gated_list.append(mkt_p)

    return va_raw_list, va_gated_list, n_gated_active, True


def run_walkforward_backtest(
    repo_root: Union[str, pathlib.Path],
    *,
    causal_buffer_hours: float = DEFAULT_CAUSAL_BUFFER_HOURS,
    high_conviction_prob: float = DEFAULT_HIGH_CONVICTION_PROB,
    min_venn_abers: int = DEFAULT_VA_MIN_CAL,
    va_window_size: int = DEFAULT_VA_WINDOW,
    min_prior_oos: int = DEFAULT_VA_MIN_CAL,
    trailing_window: int = DEFAULT_TRAILING_WINDOW,
    _preloaded_discovery: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Run expanding chronological sales-date Walk-Forward backtest over all settled `.db` matches."""
    disc = _preloaded_discovery if _preloaded_discovery is not None else discover_settled_db_samples(repo_root)
    samples: List[Dict[str, Any]] = disc["samples"]
    n_wf = len(samples)

    if n_wf == 0:
        return {
            "status": "empty",
            "n_db_total": disc["n_db_total"],
            "n_score_matched": disc["n_score_matched"],
            "n_wf": 0,
            "n_sales_dates": 0,
            "all_folds_causal": True,
            "walkforward_gate_passed": False,
        }

    # Group samples chronologically by sales_date
    by_date: Dict[str, List[Dict[str, Any]]] = {}
    for s in samples:
        by_date.setdefault(s["sales_date"], []).append(s)
    sales_dates = sorted(by_date.keys())

    buffer_td = timedelta(hours=float(causal_buffer_hours))
    ml_ok = is_ml_available()

    eval_outcomes: List[str] = []
    market_probs_all: List[List[float]] = []
    va_raw_probs_all: List[List[float]] = []
    va_gated_probs_all: List[List[float]] = []
    res_raw_probs_all: List[List[float]] = []
    res_gated_probs_all: List[List[float]] = []

    hc_outcomes: List[str] = []
    hc_market_probs: List[List[float]] = []
    hc_res_raw_probs: List[List[float]] = []
    hc_res_gated_probs: List[List[float]] = []

    # Strictly causal prior OOS trackers (only populated from completed prior folds with kickoff <= cutoff_dt)
    prior_va_oos: List[Tuple[datetime, float, float, float, float]] = []  # (ko_dt, va_brier, mkt_brier, va_ll, mkt_ll)
    prior_res_oos: List[Tuple[datetime, float, float, float, float]] = []  # (ko_dt, res_brier, mkt_brier, res_ll, mkt_ll)

    fold_records: List[Dict[str, Any]] = []
    all_folds_causal = True
    prev_state: Optional[Dict[str, Any]] = None
    seen_dims: List[int] = []
    dim_transition_8_to_10 = False
    va_gated_active_count = 0
    res_gated_active_count = 0

    for sd in sales_dates:
        test_rows = sorted(by_date[sd], key=lambda r: (r["kickoff_dt"], r["match_id"]))
        test_min_ko: datetime = min(r["kickoff_dt"] for r in test_rows)
        cutoff_dt = test_min_ko - buffer_td

        # Strictly causal training slice: ONLY matches with kickoff_dt <= min(test_kickoffs_D) - 3h
        train_rows = [r for r in samples if r["kickoff_dt"] <= cutoff_dt]
        n_train = len(train_rows)

        if train_rows:
            train_max_ko: Optional[datetime] = max(r["kickoff_dt"] for r in train_rows)
            gap_hours: Optional[float] = round((test_min_ko - train_max_ko).total_seconds() / 3600.0, 4)
            causal_ok = bool(train_max_ko <= cutoff_dt)
        else:
            train_max_ko = None
            gap_hours = None
            causal_ok = True

        if not causal_ok:
            all_folds_causal = False

        # Strictly causal prior OOS eligibility checks (using ONLY prior folds whose kickoff_dt <= cutoff_dt)
        def _prior_oos_passed(hist: Sequence[Tuple[datetime, float, float, float, float]]) -> bool:
            if len(hist) < min_prior_oos:
                return False
            if sum(t[1] for t in hist) > sum(t[2] for t in hist) + 1e-12:
                return False
            if sum(t[3] for t in hist) > sum(t[4] for t in hist) + 1e-12:
                return False
            tail = hist[-trailing_window:] if len(hist) >= trailing_window else hist
            if sum(t[1] for t in tail) > sum(t[2] for t in tail) + 1e-12:
                return False
            if sum(t[3] for t in tail) > sum(t[4] for t in tail) + 1e-12:
                return False
            return True

        causal_va_hist = [t for t in prior_va_oos if t[0] <= cutoff_dt]
        prior_oos_va_ok = _prior_oos_passed(causal_va_hist)

        causal_res_hist = [t for t in prior_res_oos if t[0] <= cutoff_dt]
        prior_oos_res_ok = _prior_oos_passed(causal_res_hist)

        # 1. Unsmoothed VA (raw + causal self-gated)
        va_raw_fold, va_gated_fold, va_act, va_was_active = _evaluate_va_for_fold(
            train_rows,
            test_rows,
            prior_oos_va_eligible=prior_oos_va_ok,
            min_venn_abers=min_venn_abers,
            window_size=va_window_size,
        )
        va_gated_active_count += va_act

        # 2. Cross-market residual model (strictly causal expanding + trust-region damping)
        fold_state: Optional[Dict[str, Any]] = None
        if ml_ok:
            prev_n_train = int((prev_state or {}).get("n_train", 0))
            n_new = max(1, n_train - prev_n_train) if prev_state is not None else n_train
            fold_state = fit_residual_model(
                market_probs_list=[r["market_probs"] for r in train_rows],
                feature_vectors=[r["vector_10"] for r in train_rows],
                outcomes=[r["outcome"] for r in train_rows],
                prev_state=prev_state,
                n_new=n_new,
            )
            cur_dim = int(fold_state.get("active_dim", 0))
            if cur_dim > 0:
                if seen_dims and seen_dims[-1] == 8 and cur_dim == 10:
                    dim_transition_8_to_10 = True
                seen_dims.append(cur_dim)
            if n_train >= MIN_TRAIN_DIM8:
                prev_state = fold_state

        res_was_active = bool(fold_state is not None and fold_state.get("health_state") != "COLD_START")
        res_eligible = bool(fold_state and fold_state.get("residual_feedback_eligible") and prior_oos_res_ok)
        fold_health = str(fold_state.get("health_state")) if isinstance(fold_state, dict) else "COLD_START"

        for idx, r in enumerate(test_rows):
            mkt_p = list(r["market_probs"])
            y = r["outcome"]
            y_idx = CLASSES.index(y)

            if res_was_active:
                pred_res = predict_residual_1x2(mkt_p, r["features_dict"], fold_state)
                raw_res_p = list(pred_res["residual_probs"]) if pred_res.get("status") == "ok" else mkt_p
            else:
                raw_res_p = mkt_p

            if res_eligible:
                gated_res_p = raw_res_p
                res_gated_active_count += 1
            else:
                gated_res_p = mkt_p

            eval_outcomes.append(y)
            market_probs_all.append(mkt_p)
            va_raw_probs_all.append(va_raw_fold[idx])
            va_gated_probs_all.append(va_gated_fold[idx])
            res_raw_probs_all.append(raw_res_p)
            res_gated_probs_all.append(gated_res_p)

            # Record realized OOS scores for future folds' strictly-causal sequential OOS self-gate
            mkt_b = _multiclass_brier(mkt_p, y_idx)
            mkt_l = _multiclass_logloss(mkt_p, y_idx)
            if va_was_active:
                prior_va_oos.append(
                    (
                        r["kickoff_dt"],
                        _multiclass_brier(va_raw_fold[idx], y_idx),
                        mkt_b,
                        _multiclass_logloss(va_raw_fold[idx], y_idx),
                        mkt_l,
                    )
                )
            if res_was_active:
                prior_res_oos.append(
                    (
                        r["kickoff_dt"],
                        _multiclass_brier(raw_res_p, y_idx),
                        mkt_b,
                        _multiclass_logloss(raw_res_p, y_idx),
                        mkt_l,
                    )
                )

            # Read-only high-conviction auxiliary track (KD5: never replaces full-slate hard gate)
            if max(mkt_p) >= float(high_conviction_prob):
                hc_outcomes.append(y)
                hc_market_probs.append(mkt_p)
                hc_res_raw_probs.append(raw_res_p)
                hc_res_gated_probs.append(gated_res_p)

        fold_records.append(
            {
                "sales_date": sd,
                "n_train": n_train,
                "n_test": len(test_rows),
                "train_max_kickoff": train_max_ko.isoformat() if train_max_ko is not None else None,
                "test_min_kickoff": test_min_ko.isoformat(),
                "gap_hours": gap_hours,
                "causal_ok": causal_ok,
                "active_dim": int(fold_state.get("active_dim", 0)) if isinstance(fold_state, dict) else 0,
                "selected_lambda": fold_state.get("selected_lambda") if isinstance(fold_state, dict) else None,
                "health_state": fold_health,
                "residual_feedback_eligible": res_eligible,
                "param_drift_l2": fold_state.get("param_drift_l2") if isinstance(fold_state, dict) else None,
            }
        )

    # Full-slate summaries (KD5 single primary metric)
    market_summary = _summarize_prob_track(market_probs_all, eval_outcomes, market_probs_list=None)
    va_raw_summary = _summarize_prob_track(va_raw_probs_all, eval_outcomes, market_probs_list=market_probs_all)
    va_gated_summary = _summarize_prob_track(va_gated_probs_all, eval_outcomes, market_probs_list=market_probs_all)
    res_raw_summary = _summarize_prob_track(res_raw_probs_all, eval_outcomes, market_probs_list=market_probs_all)
    res_gated_summary = _summarize_prob_track(res_gated_probs_all, eval_outcomes, market_probs_list=market_probs_all)

    # Read-only high-conviction track
    hc_mkt = _summarize_prob_track(hc_market_probs, hc_outcomes, market_probs_list=None)
    hc_res_raw = _summarize_prob_track(hc_res_raw_probs, hc_outcomes, market_probs_list=hc_market_probs)
    hc_res_gated = _summarize_prob_track(hc_res_gated_probs, hc_outcomes, market_probs_list=hc_market_probs)

    high_conviction_track: Dict[str, Any] = {
        "rule": f"max(market_probs) >= {high_conviction_prob:.2f}",
        "n_hc": len(hc_outcomes),
        "coverage_ratio": round(len(hc_outcomes) / n_wf, 4) if n_wf > 0 else None,
        "market_hit_rate": hc_mkt["hit_rate"],
        "market_brier": hc_mkt["brier"],
        "market_logloss": hc_mkt["log_loss"],
        "residual_raw_hit_rate": hc_res_raw["hit_rate"],
        "residual_raw_brier": hc_res_raw["brier"],
        "residual_raw_logloss": hc_res_raw["log_loss"],
        "residual_gated_hit_rate": hc_res_gated["hit_rate"],
        "residual_gated_brier": hc_res_gated["brier"],
        "residual_gated_logloss": hc_res_gated["log_loss"],
    }

    final_health_state = str(prev_state.get("health_state", "COLD_START")) if isinstance(prev_state, dict) else "COLD_START"
    param_drift_history = list((prev_state or {}).get("param_drift_history") or [])
    param_drift_l2_last = (prev_state or {}).get("param_drift_l2")

    mkt_brier = float(market_summary["brier"])
    mkt_ll = float(market_summary["log_loss"])
    rg_brier = float(res_gated_summary["brier"])
    rg_ll = float(res_gated_summary["log_loss"])
    vg_brier = float(va_gated_summary["brier"])
    vg_ll = float(va_gated_summary["log_loss"])

    walkforward_gate_passed = bool(
        n_wf >= 123
        and all_folds_causal
        and rg_brier <= mkt_brier + 1e-12
        and rg_ll <= mkt_ll + 1e-12
        and vg_brier <= mkt_brier + 1e-12
        and vg_ll <= mkt_ll + 1e-12
    )

    return {
        "status": "ok",
        "n_db_total": disc["n_db_total"],
        "n_score_matched": disc["n_score_matched"],
        "n_wf": n_wf,
        "n_sales_dates": len(sales_dates),
        "date_range": [sales_dates[0], sales_dates[-1]],
        "all_folds_causal": all_folds_causal,
        "causal_buffer_hours": float(causal_buffer_hours),
        "dim_transition_8_to_10": dim_transition_8_to_10,
        "va_gated_active_matches": va_gated_active_count,
        "residual_gated_active_matches": res_gated_active_count,
        "market": {
            "hit_rate": market_summary["hit_rate"],
            "hits": market_summary["hits"],
            "brier": market_summary["brier"],
            "log_loss": market_summary["log_loss"],
            "corp_mcb_dsc": market_summary["corp_mcb_dsc"],
        },
        "va_raw": {
            "hit_rate": va_raw_summary["hit_rate"],
            "hits": va_raw_summary["hits"],
            "brier": va_raw_summary["brier"],
            "log_loss": va_raw_summary["log_loss"],
            "n_discordant": va_raw_summary["n_discordant"],
            "e_ab_pos": va_raw_summary["e_ab_pos"],
        },
        "va_gated": {
            "hit_rate": va_gated_summary["hit_rate"],
            "hits": va_gated_summary["hits"],
            "brier": va_gated_summary["brier"],
            "log_loss": va_gated_summary["log_loss"],
            "n_discordant": va_gated_summary["n_discordant"],
            "e_ab_pos": va_gated_summary["e_ab_pos"],
        },
        "residual_raw": {
            "hit_rate": res_raw_summary["hit_rate"],
            "hits": res_raw_summary["hits"],
            "brier": res_raw_summary["brier"],
            "log_loss": res_raw_summary["log_loss"],
            "n_discordant": res_raw_summary["n_discordant"],
            "e_ab_pos": res_raw_summary["e_ab_pos"],
            "corp_mcb_dsc": res_raw_summary["corp_mcb_dsc"],
        },
        "residual_gated": {
            "hit_rate": res_gated_summary["hit_rate"],
            "hits": res_gated_summary["hits"],
            "brier": res_gated_summary["brier"],
            "log_loss": res_gated_summary["log_loss"],
            "n_discordant": res_gated_summary["n_discordant"],
            "e_ab_pos": res_gated_summary["e_ab_pos"],
            "corp_mcb_dsc": res_gated_summary["corp_mcb_dsc"],
        },
        "high_conviction_track": high_conviction_track,
        "corp_mcb_dsc": {
            "market": market_summary["corp_mcb_dsc"],
            "residual_raw": res_raw_summary["corp_mcb_dsc"],
            "residual_gated": res_gated_summary["corp_mcb_dsc"],
        },
        "health_state": final_health_state,
        "param_drift_l2_last": param_drift_l2_last,
        "param_drift_history": param_drift_history,
        "n_discordant": res_gated_summary["n_discordant"],
        "e_ab_pos": res_gated_summary["e_ab_pos"],
        "walkforward_gate_passed": walkforward_gate_passed,
        "folds": fold_records,
        "_last_walkforward_state": prev_state,
    }


def bootstrap_residual_state(
    repo_root: Union[str, pathlib.Path],
    *,
    features_output_path: Optional[Union[str, pathlib.Path]] = None,
    state_output_path: Optional[Union[str, pathlib.Path]] = None,
    causal_buffer_hours: float = DEFAULT_CAUSAL_BUFFER_HOURS,
) -> Dict[str, Any]:
    """Run read-only Walk-Forward backtest and atomically persist production residual features & model state."""
    root = pathlib.Path(repo_root).resolve()
    disc = discover_settled_db_samples(root)
    samples: List[Dict[str, Any]] = disc["samples"]

    wf_report = run_walkforward_backtest(
        root,
        causal_buffer_hours=causal_buffer_hours,
        _preloaded_discovery=disc,
    )
    wf_prev_state = wf_report.pop("_last_walkforward_state", None)

    rf_path = (
        pathlib.Path(features_output_path).resolve()
        if features_output_path is not None
        else (root / "data" / "residual_features.jsonl")
    )
    rs_path = (
        pathlib.Path(state_output_path).resolve()
        if state_output_path is not None
        else (root / "data" / "residual_model_state.json")
    )

    # Pure physical feature rows: zero team names, zero scorelines beyond 1X2 outcome
    feature_rows: List[Dict[str, Any]] = [
        {
            "match_id": s["match_id"],
            "sales_date": s["sales_date"],
            "kickoff_at": s["kickoff_at"],
            "cutoff_time": s["cutoff_time"],
            "market_probs": s["market_probs"],
            "outcome": s["outcome"],
            "vector_10": s["vector_10"],
            "source_db": s["source_db"],
        }
        for s in samples
    ]
    atomic_write_ledger(rf_path, feature_rows, prefix=".residual_feat_")

    if is_ml_available() and samples:
        prev_n = int((wf_prev_state or {}).get("n_train", 0))
        n_new = max(1, len(samples) - prev_n) if wf_prev_state is not None else len(samples)
        final_state = fit_residual_model(
            market_probs_list=[s["market_probs"] for s in samples],
            feature_vectors=[s["vector_10"] for s in samples],
            outcomes=[s["outcome"] for s in samples],
            prev_state=wf_prev_state,
            n_new=n_new,
        )
    else:
        final_state = {
            "version": 1,
            "health_state": "COLD_START",
            "residual_feedback_eligible": False,
            "n_train": len(samples),
            "active_dim": 0,
            "feature_names": [],
            "selected_lambda": None,
            "alpha_raw": None,
            "beta_raw": None,
            "param_drift_l2": None,
            "param_drift_history": [],
        }

    if samples:
        final_state["max_kickoff_at"] = max(samples, key=lambda s: s["kickoff_dt"])["kickoff_at"]

    save_residual_state(final_state, rs_path)

    wf_report["bootstrap"] = {
        "features_path": str(rf_path),
        "features_written": len(feature_rows),
        "state_path": str(rs_path),
        "final_n_train": int(final_state.get("n_train", 0)),
        "final_active_dim": int(final_state.get("active_dim", 0)),
        "final_selected_lambda": final_state.get("selected_lambda"),
        "final_health_state": final_state.get("health_state"),
        "final_residual_feedback_eligible": bool(final_state.get("residual_feedback_eligible", False)),
        "final_param_drift_l2": final_state.get("param_drift_l2"),
    }
    return wf_report


def _build_public_report(raw_report: Dict[str, Any], include_folds: bool = False) -> Dict[str, Any]:
    out = {k: v for k, v in raw_report.items() if not k.startswith("_")}
    if not include_folds:
        out.pop("folds", None)
    return out


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read-only full-corpus SQLite Walk-Forward backtest & residual state bootstrap CLI."
    )
    parser.add_argument(
        "--repo-root",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parents[3],
        help="Repository root directory containing data/.",
    )
    parser.add_argument(
        "--bootstrap-state",
        action="store_true",
        help="Atomically write data/residual_features.jsonl and data/residual_model_state.json.",
    )
    parser.add_argument(
        "--features-out",
        type=pathlib.Path,
        default=None,
        help="Optional override path for residual_features.jsonl when --bootstrap-state is set.",
    )
    parser.add_argument(
        "--state-out",
        type=pathlib.Path,
        default=None,
        help="Optional override path for residual_model_state.json when --bootstrap-state is set.",
    )
    parser.add_argument(
        "--include-folds",
        action="store_true",
        help="Include per-sales-date fold causality details in JSON output.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit compact JSON report to stdout (default behavior).",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    parser = build_parser()
    args = parser.parse_args(argv)
    root = args.repo_root.resolve()

    if args.bootstrap_state:
        report = bootstrap_residual_state(
            root,
            features_output_path=args.features_out,
            state_output_path=args.state_out,
        )
    else:
        report = run_walkforward_backtest(root)

    public = _build_public_report(report, include_folds=bool(args.include_folds))
    print(json.dumps(public, ensure_ascii=False, indent=2))
    return 0 if public.get("status") == "ok" and public.get("walkforward_gate_passed") else 1


if __name__ == "__main__":
    raise SystemExit(main())
