"""Flat day-level ledger sync, OKF metadata bridge, dual-track A/B eval, and damped residual retrain engine."""

from __future__ import annotations

import math
import pathlib
import re
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .bayesian import BayesianTrackerEngine
from .common import (
    BJ_TZ,
    CLASSES,
    _is_strict_finite_number,
    _is_truthy_flag,
    atomic_write_ledger,
    clean_str,
    is_valid_sales_date,
    iter_settled_prematch_cards,
    load_ledger,
    normalize_probs,
    parse_timestamp,
)
from .conformal import ConformalEngine
from .context import enrich_ah_regime, resolve_context_parts
from .feature_extractor import extract_features_from_db
from .okf_meta import scan_wiki_metadata
from .residual_model import (
    fit_residual_model,
    is_ml_available,
    load_residual_state,
    save_residual_state,
)
from .tri_goals import parse_sporttery_total_goals

_DRAFT_LINE_RE = re.compile(
    r"^\*\s*\[(H\d+)\b.*?stale_after:\s*([0-9T:\-+Z]+)",
    flags=re.IGNORECASE,
)

_PRIMARY_TO_CLASS: Dict[str, str] = {
    "胜": "H",
    "主胜": "H",
    "H": "H",
    "平": "D",
    "平局": "D",
    "D": "D",
    "负": "A",
    "客胜": "A",
    "A": "A",
}

_CHOE_RAMDAS_LAMBDAS: Tuple[float, ...] = (0.05, 0.10, 0.20, 0.35)
_DRIFT_CHECK_TOL: float = 0.05


def _clean_direction(raw: Any) -> str:
    """Strip trailing parenthetical notes like '平(纳入次选对冲)' -> '平'."""
    return re.sub(r"[（(][^）)]*[）)]$", "", clean_str(raw)).strip()


_enrich_ah_regime = enrich_ah_regime


def _normalize_primary_cls(raw: Any) -> Optional[str]:
    s = clean_str(raw)
    if not s:
        return None
    return _PRIMARY_TO_CLASS.get(s) or _PRIMARY_TO_CLASS.get(s.upper())


def _load_wiki_draft_metadata_from_index(repo_root: pathlib.Path) -> Dict[str, Dict[str, Any]]:
    """Legacy fallback: parse H1..Hn stale_after metadata from skills/deep-analysis/wiki/index.md."""
    idx_path = repo_root / "skills" / "deep-analysis" / "wiki" / "index.md"
    if not idx_path.is_file():
        return {}
    meta: Dict[str, Dict[str, Any]] = {}
    for line in idx_path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        m = _DRAFT_LINE_RE.search(line.strip())
        if m:
            hid, stale_after = m.group(1).upper(), m.group(2).strip()
            meta[hid] = {"entity_type": "draft", "stale_after": stale_after}
    return meta


def _load_wiki_draft_metadata(
    repo_root: pathlib.Path,
    as_of: Optional[str] = None,
) -> Dict[str, Dict[str, Any]]:
    """Load OKF metadata prioritizing drafts/*.md & playbooks/*.md via okf_meta, falling back to index.md regex."""
    wiki_root = repo_root / "skills" / "deep-analysis" / "wiki"
    scanned: Dict[str, Dict[str, Any]] = {}
    if wiki_root.is_dir():
        scanned = scan_wiki_metadata(wiki_root, as_of=as_of)

    has_scanned_drafts = any(
        isinstance(v, dict) and v.get("entity_type") == "draft" for v in scanned.values()
    )
    if has_scanned_drafts:
        return scanned

    fallback_drafts = _load_wiki_draft_metadata_from_index(repo_root)
    if not fallback_drafts:
        return scanned

    merged = dict(scanned)
    for hid, entry in fallback_drafts.items():
        if hid not in merged:
            merged[hid] = entry
    return merged


def _multiclass_brier(probs: Sequence[float], y_idx: int) -> float:
    return sum((float(probs[k]) - (1.0 if k == y_idx else 0.0)) ** 2 for k in range(3))


def _multiclass_logloss(probs: Sequence[float], y_idx: int) -> float:
    return -math.log(max(float(probs[y_idx]), 1e-15))


def _choe_ramdas_e_ab_pos(discordant_deltas: Sequence[int]) -> float:
    """Anytime-valid paired mixture e-process (Choe & Ramdas 2023, Theorem 3) on discordant 0/1 hit diffs in {-1, 0, +1}."""
    if not discordant_deltas:
        return 1.0
    c = 2.0  # |hat_delta_i| <= 1 = c / 2
    sum_delta = 0.0
    v_hat = 0.0
    prior_sum = 0.0
    for idx, d_raw in enumerate(discordant_deltas):
        d_i = float(d_raw)
        gamma_i = max(-1.0, min(1.0, prior_sum / idx)) if idx > 0 else 0.0
        sum_delta += d_i
        v_hat += (d_i - gamma_i) ** 2
        prior_sum += d_i

    wealths: List[float] = []
    for lam in _CHOE_RAMDAS_LAMBDAS:
        psi = (-math.log(1.0 - c * lam) - c * lam) / (c * c)
        exponent = min(500.0, max(-500.0, lam * sum_delta - psi * v_hat))
        wealths.append(math.exp(exponent))
    return round(sum(wealths) / len(wealths), 4)


def _compute_primary_ab_eval(
    conformal_rows: Sequence[Dict[str, Any]],
    bayesian_rows: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """Compute full-slate primary A/B main ledger (hard gate) + read-only high_conviction_track (KD5 + KTD6)."""
    portfolio_primary_by_mid: Dict[str, str] = {}
    for br in bayesian_rows:
        if _is_truthy_flag(br.get("known_answer_replay")):
            continue
        if clean_str(br.get("entity_id")) == "portfolio:1x2_primary":
            mid = clean_str(br.get("match_id"))
            p_cls = _normalize_primary_cls(br.get("direction"))
            if mid and p_cls:
                portfolio_primary_by_mid[mid] = p_cls

    valid_rows = [
        r
        for r in conformal_rows
        if not _is_truthy_flag(r.get("known_answer_replay"))
        and r.get("outcome") in CLASSES
        and isinstance(r.get("probs"), list)
        and len(r["probs"]) == 3
    ]
    valid_rows.sort(key=ConformalEngine.sort_key)

    n_total = 0
    raw_hits = 0
    actual_hits = 0
    discordant_deltas: List[int] = []

    raw_brier_sum = 0.0
    raw_ll_sum = 0.0

    n_va = 0
    va_brier_sum = 0.0
    va_ll_sum = 0.0
    va_raw_brier_sum = 0.0
    va_raw_ll_sum = 0.0

    n_res = 0
    res_brier_sum = 0.0
    res_ll_sum = 0.0
    res_raw_brier_sum = 0.0
    res_raw_ll_sum = 0.0

    n_hc = 0
    hc_hits = 0
    hc_brier_sum = 0.0

    for row in valid_rows:
        norm_p, p_err = normalize_probs(row.get("probs"), context="probs")
        if p_err is not None or norm_p is None:
            continue
        outcome = str(row["outcome"])
        y_idx = CLASSES.index(outcome)
        mid = clean_str(row.get("match_id"))

        raw_top1_idx = max(range(3), key=lambda k: (norm_p[k], -k))
        raw_top1_cls = CLASSES[raw_top1_idx]
        actual_cls = (
            _normalize_primary_cls(row.get("actual_1x2_primary"))
            or portfolio_primary_by_mid.get(mid)
            or raw_top1_cls
        )

        raw_hit = 1 if raw_top1_cls == outcome else 0
        actual_hit = 1 if actual_cls == outcome else 0
        n_total += 1
        raw_hits += raw_hit
        actual_hits += actual_hit

        if actual_cls != raw_top1_cls:
            discordant_deltas.append(actual_hit - raw_hit)

        r_brier = _multiclass_brier(norm_p, y_idx)
        r_ll = _multiclass_logloss(norm_p, y_idx)
        raw_brier_sum += r_brier
        raw_ll_sum += r_ll

        if row.get("va_calibrated_probs") is not None:
            va_p, va_err = normalize_probs(row.get("va_calibrated_probs"), context="va_calibrated_probs")
            if va_err is None and va_p is not None:
                n_va += 1
                va_brier_sum += _multiclass_brier(va_p, y_idx)
                va_ll_sum += _multiclass_logloss(va_p, y_idx)
                va_raw_brier_sum += r_brier
                va_raw_ll_sum += r_ll

        if row.get("residual_probs") is not None:
            res_p, res_err = normalize_probs(row.get("residual_probs"), context="residual_probs")
            if res_err is None and res_p is not None:
                n_res += 1
                res_brier_sum += _multiclass_brier(res_p, y_idx)
                res_ll_sum += _multiclass_logloss(res_p, y_idx)
                res_raw_brier_sum += r_brier
                res_raw_ll_sum += r_ll

        if row.get("high_conviction") is True:
            n_hc += 1
            hc_hits += actual_hit
            hc_brier_sum += r_brier

    raw_hit_rate = round(raw_hits / n_total, 4) if n_total > 0 else None
    actual_hit_rate = round(actual_hits / n_total, 4) if n_total > 0 else None
    delta_hit_rate = round((actual_hits - raw_hits) / n_total, 4) if n_total > 0 else None

    raw_brier = round(raw_brier_sum / n_total, 6) if n_total > 0 else None
    raw_ll = round(raw_ll_sum / n_total, 6) if n_total > 0 else None
    va_brier = round(va_brier_sum / n_va, 6) if n_va > 0 else None
    va_ll = round(va_ll_sum / n_va, 6) if n_va > 0 else None
    res_brier = round(res_brier_sum / n_res, 6) if n_res > 0 else None
    res_ll = round(res_ll_sum / n_res, 6) if n_res > 0 else None

    if n_res > 0:
        delta_brier: Optional[float] = round((res_brier_sum - res_raw_brier_sum) / n_res, 6)
        delta_logloss: Optional[float] = round((res_ll_sum - res_raw_ll_sum) / n_res, 6)
    elif n_va > 0:
        delta_brier = round((va_brier_sum - va_raw_brier_sum) / n_va, 6)
        delta_logloss = round((va_ll_sum - va_raw_ll_sum) / n_va, 6)
    else:
        delta_brier = None
        delta_logloss = None

    return {
        "n_total": n_total,
        "n_discordant": len(discordant_deltas),
        "raw_argmax_hit_rate": raw_hit_rate,
        "actual_primary_hit_rate": actual_hit_rate,
        "delta_hit_rate": delta_hit_rate,
        "e_ab_pos": _choe_ramdas_e_ab_pos(discordant_deltas),
        "raw_oo_epc_brier": raw_brier,
        "raw_oo_epc_logloss": raw_ll,
        "va_calibrated_brier": va_brier,
        "va_calibrated_logloss": va_ll,
        "residual_brier": res_brier,
        "residual_logloss": res_ll,
        "delta_brier": delta_brier,
        "delta_logloss": delta_logloss,
        "high_conviction_track": {
            "n_hc": n_hc,
            "coverage_ratio": round(n_hc / n_total, 4) if n_total > 0 else None,
            "hc_primary_hit_rate": round(hc_hits / n_hc, 4) if n_hc > 0 else None,
            "hc_brier": round(hc_brier_sum / n_hc, 6) if n_hc > 0 else None,
        },
    }


def _residual_feature_sort_key(row: Dict[str, Any]) -> Tuple[str, str, str]:
    dt = parse_timestamp(row.get("kickoff_at"))
    ko_iso = dt.strftime("%Y-%m-%dT%H:%M:%SZ") if dt else "9999-99-99T99:99:99Z"
    return (clean_str(row.get("sales_date")), ko_iso, clean_str(row.get("match_id")))


def _compact_residual_health(
    state: Optional[Dict[str, Any]],
    *,
    n_features_total: int,
) -> Dict[str, Any]:
    if not isinstance(state, dict):
        return {
            "health_state": "COLD_START",
            "residual_feedback_eligible": False,
            "active_dim": 0,
            "selected_lambda": None,
            "mcb_dsc_summary": None,
        }
    diag = state.get("diagnostics") if isinstance(state.get("diagnostics"), dict) else {}
    corp_mod = diag.get("corp_model") if isinstance(diag.get("corp_model"), dict) else None
    corp_mkt = diag.get("corp_market") if isinstance(diag.get("corp_market"), dict) else None
    mcb_dsc_summary: Optional[Dict[str, Any]] = None
    if corp_mod is not None and corp_mkt is not None:
        mcb_dsc_summary = {
            "model_brier": round(float(corp_mod["brier"]), 6),
            "market_brier": round(float(corp_mkt["brier"]), 6),
            "mcb_delta": diag.get("mcb_delta"),
            "dsc_delta": diag.get("dsc_delta"),
            "brier_delta": diag.get("brier_delta"),
            "logloss_delta": diag.get("logloss_delta"),
        }
    out: Dict[str, Any] = {
        "health_state": str(state.get("health_state") or "COLD_START"),
        "residual_feedback_eligible": bool(state.get("residual_feedback_eligible", False)),
        "active_dim": int(state.get("active_dim", 0)),
        "selected_lambda": state.get("selected_lambda"),
        "mcb_dsc_summary": mcb_dsc_summary,
    }
    if n_features_total > 0:
        out["n_train"] = int(state.get("n_train", n_features_total))
        if state.get("param_drift_l2") is not None:
            out["param_drift_l2"] = state.get("param_drift_l2")
    return out


def _sync_residual_features_and_model(
    root: pathlib.Path,
    card_tuples: Sequence[Any],
    rf_path: pathlib.Path,
    rs_path: pathlib.Path,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Read-only extract 10D features from day .db files, drift-check tri_market_features, upsert & damped-retrain."""
    drift_warnings: List[Dict[str, Any]] = []
    extracted_today: List[Dict[str, Any]] = []

    for mid, card_sd, ko_dt, oc_dt, _ident, _dec, ms, _norm_p, outcome, _ca_picks, _score_pair in card_tuples:
        dref = ms.get("data_ref") if isinstance(ms.get("data_ref"), dict) else {}
        db_candidates: List[pathlib.Path] = []
        raw_db_path = clean_str(dref.get("db_path"))
        if raw_db_path:
            p_ref = pathlib.Path(raw_db_path)
            db_candidates.append(p_ref if p_ref.is_absolute() else (root / p_ref))
        db_candidates.append(root / "data" / card_sd / f"{mid}.db")

        db_file: Optional[pathlib.Path] = None
        for cand in db_candidates:
            if cand.is_file():
                db_file = cand
                break
        if db_file is None:
            continue

        ko_iso = ko_dt.astimezone(BJ_TZ).isoformat()
        ct_iso = oc_dt.astimezone(BJ_TZ).isoformat()
        try:
            feat_res = extract_features_from_db(db_file, cutoff_time=ct_iso)
        except (FileNotFoundError, ValueError, OSError, sqlite3.Error):
            continue

        # Read-only KTD10 drift check: card tri_market_features vs .db latest pre-match quotes (tol <= 0.05)
        mv = ms.get("market_vector") if isinstance(ms.get("market_vector"), dict) else {}
        tmf = mv.get("tri_market_features") if isinstance(mv.get("tri_market_features"), dict) else None
        raw_db_tmf = feat_res.get("raw_tri_market_features") or {}
        if tmf is not None:
            for fld in ("ou_line", "ah_line_latest"):
                c_val = tmf.get(fld)
                d_val = raw_db_tmf.get(fld)
                if _is_strict_finite_number(c_val) and _is_strict_finite_number(d_val):
                    diff = abs(float(c_val) - float(d_val))
                    if diff > _DRIFT_CHECK_TOL + 1e-9:
                        drift_warnings.append(
                            {
                                "match_id": mid,
                                "field": fld,
                                "card_value": round(float(c_val), 4),
                                "db_value": round(float(d_val), 4),
                                "abs_diff": round(diff, 4),
                            }
                        )

        extracted_today.append(
            {
                "match_id": mid,
                "sales_date": card_sd,
                "kickoff_at": ko_iso,
                "cutoff_time": ct_iso,
                "market_probs": [round(float(x), 6) for x in feat_res["market_probs"]],
                "outcome": outcome,
                "vector_10": [round(float(x), 6) for x in feat_res["vector_10"]],
                "source_db": f"data/{card_sd}/{mid}.db",
            }
        )

    existing_rf, rf_err = load_ledger(rf_path)
    if rf_err is not None:
        return None, drift_warnings, rf_err

    existing_ids = {clean_str(r.get("match_id")) for r in existing_rf if clean_str(r.get("match_id"))}
    new_rf_rows = [r for r in extracted_today if r["match_id"] not in existing_ids]

    if new_rf_rows:
        combined_rf = sorted(existing_rf + new_rf_rows, key=_residual_feature_sort_key)
        atomic_write_ledger(rf_path, combined_rf, prefix=".residual_feat_")
    else:
        combined_rf = sorted(existing_rf, key=_residual_feature_sort_key) if existing_rf else []

    prev_state = load_residual_state(rs_path)
    state_out = prev_state

    if is_ml_available() and combined_rf:
        valid_train = [
            r
            for r in combined_rf
            if isinstance(r.get("market_probs"), list)
            and len(r["market_probs"]) == 3
            and isinstance(r.get("vector_10"), list)
            and len(r["vector_10"]) >= 10
            and r.get("outcome") in CLASSES
        ]
        prev_n_train = int(prev_state.get("n_train", -1)) if isinstance(prev_state, dict) else -1
        should_retrain = bool(valid_train) and (
            len(new_rf_rows) > 0 or prev_state is None or prev_n_train != len(valid_train)
        )
        if should_retrain:
            state_out = fit_residual_model(
                market_probs_list=[r["market_probs"] for r in valid_train],
                feature_vectors=[r["vector_10"] for r in valid_train],
                outcomes=[r["outcome"] for r in valid_train],
                prev_state=prev_state,
                n_new=len(new_rf_rows) if new_rf_rows else None,
            )
            ko_pairs = [
                (parse_timestamp(r.get("kickoff_at")), clean_str(r.get("kickoff_at")))
                for r in valid_train
            ]
            valid_kos = [(dt, raw) for dt, raw in ko_pairs if dt is not None and raw]
            if valid_kos:
                state_out["max_kickoff_at"] = max(valid_kos, key=lambda pair: pair[0])[1]
            save_residual_state(state_out, rs_path)

    return _compact_residual_health(state_out, n_features_total=len(combined_rf)), drift_warnings, None


def sync_day_ledgers(
    sales_date: str,
    repo_root: str,
    as_of: Optional[str] = None,
    entity_metadata: Optional[Dict[str, Dict[str, Any]]] = None,
    conformal_ledger_path: Optional[str] = None,
    bayesian_ledger_path: Optional[str] = None,
    residual_features_path: Optional[str] = None,
    residual_state_path: Optional[str] = None,
    alpha_target: float = 0.20,
    gamma: float = 0.05,
    prior_strength: float = 4.0,
    decay_gamma: float = 0.95,
) -> dict:
    """Idempotently sync one sales_date's settled prematch cards into Conformal + Bayesian + Residual ledgers and return compact health + dual-track A/B summary."""
    sd = clean_str(sales_date)
    if not is_valid_sales_date(sd):
        return {
            "status": "error",
            "error": {
                "error_code": "INVALID_SALES_DATE",
                "received": sales_date,
                "message": "sales_date must be YYYY-MM-DD.",
            },
        }

    root_raw = clean_str(repo_root)
    root = pathlib.Path(root_raw) if root_raw else None
    if root is None or not root.is_absolute() or not root.is_dir():
        return {
            "status": "error",
            "error": {
                "error_code": "INVALID_REPO_ROOT",
                "received": repo_root,
                "message": "repo_root must be an existing absolute directory path.",
            },
        }

    meta_file = root / "data" / sd / "meta.md"
    if not meta_file.is_file():
        return {
            "status": "error",
            "error": {
                "error_code": "META_NOT_FOUND",
                "received": str(meta_file),
                "message": f"Missing {meta_file}. Run match-scraper scores mode first.",
            },
        }

    c_path = conformal_ledger_path or str(root / "data" / "conformal_calibration.jsonl")
    b_path = bayesian_ledger_path or str(root / "data" / "bayesian_tracker.jsonl")
    rf_path = pathlib.Path(residual_features_path) if residual_features_path else (root / "data" / "residual_features.jsonl")
    rs_path = pathlib.Path(residual_state_path) if residual_state_path else (root / "data" / "residual_model_state.json")

    conformal_records: List[Dict[str, Any]] = []
    bayesian_records: List[Dict[str, Any]] = []
    conformal_enrichment_by_mid: Dict[str, Dict[str, Any]] = {}

    try:
        card_tuples = list(iter_settled_prematch_cards(str(root), sales_date=sd, include_goals=True))
    except RuntimeError as exc:
        return {"status": "error", "error": {"error_code": "CARD_ITER_ERROR", "message": str(exc)}}

    for mid, card_sd, ko_dt, oc_dt, ident, dec, ms, norm_p, outcome, ca_picks, score_pair in card_tuples:
        ko_iso = ko_dt.astimezone(BJ_TZ).isoformat()
        ct_iso = oc_dt.astimezone(BJ_TZ).isoformat()
        src_card = f"data/{card_sd}/cards/{mid}.yaml"
        league = clean_str(ident.get("league"))
        regime = ms.get("regime") if isinstance(ms.get("regime"), dict) else {}
        league_tier = clean_str(regime.get("league_tier"))
        ws = ms.get("wiki_scan") if isinstance(ms.get("wiki_scan"), dict) else {}
        frozen_cb_raw = ws.get("context_bucket")
        # Enrich ah_tier_and_refund if card omitted numeric handicap line.
        ah_pick = ""
        td = dec.get("three_dimensions") if isinstance(dec.get("three_dimensions"), dict) else {}
        if td.get("margin"):
            ah_pick = clean_str(td.get("margin"))
        ah_regime = _enrich_ah_regime(clean_str(regime.get("ah_tier_and_refund")), ah_pick)

        _, _, resolved_cb = resolve_context_parts(
            context_bucket=frozen_cb_raw,
            league=league,
            league_tier=league_tier,
            ah_tier_and_refund=ah_regime,
        )

        conf_block = dec.get("conformal") if isinstance(dec.get("conformal"), dict) else {}
        c_rec: Dict[str, Any] = {
            "match_id": mid,
            "sales_date": card_sd,
            "kickoff_at": ko_iso,
            "cutoff_time": ct_iso,
            "league": league,
            "probs": [round(x, 6) for x in norm_p],
            "outcome": outcome,
            "source_card": src_card,
            "known_answer_replay": False,
        }
        pset = conf_block.get("prediction_set")
        if isinstance(pset, list) and pset:
            c_rec["prediction_set"] = [str(x).upper() for x in pset]
        if isinstance(conf_block.get("alpha_t"), (int, float)):
            c_rec["alpha_t"] = float(conf_block["alpha_t"])
        conformal_records.append(c_rec)

        # Build backward-compatible optional enrichment fields for conformal_calibration.jsonl
        enrich_fields: Dict[str, Any] = {}
        if resolved_cb and resolved_cb != "unknown":
            enrich_fields["context_bucket"] = resolved_cb
        primary_raw = clean_str(dec.get("primary")) or clean_str(ca_picks.get("1x2_primary"))
        primary_cls = _normalize_primary_cls(primary_raw)
        if primary_cls:
            enrich_fields["actual_1x2_primary"] = primary_cls

        raw_va_p = conf_block.get("va_calibrated_probs")
        if raw_va_p is not None:
            va_norm, va_err = normalize_probs(raw_va_p, context="va_calibrated_probs")
            if va_err is None and va_norm is not None:
                enrich_fields["va_calibrated_probs"] = [round(x, 6) for x in va_norm]

        raw_res_p = conf_block.get("residual_probs")
        if raw_res_p is None and isinstance(dec.get("residual_model"), dict):
            raw_res_p = dec["residual_model"].get("residual_probs")
        if raw_res_p is not None:
            res_norm, res_err = normalize_probs(raw_res_p, context="residual_probs")
            if res_err is None and res_norm is not None:
                enrich_fields["residual_probs"] = [round(x, 6) for x in res_norm]

        conf_level = clean_str(dec.get("confidence"))
        conf_tier = clean_str(conf_block.get("tier")).upper()
        va_ov = conf_block.get("venn_abers_overlap")
        if va_ov is None and "top1_lo_vs_other_max_hi_overlap" in conf_block:
            va_ov = conf_block.get("top1_lo_vs_other_max_hi_overlap")
        is_high_conviction = bool(
            conf_level == "高" or (conf_tier == "HIGH_CONVICTION" and va_ov is False)
        )
        enrich_fields["high_conviction"] = is_high_conviction
        conformal_enrichment_by_mid[mid] = enrich_fields

        seen_eids = set()

        def _append_bayesian_rec(
            eid: str,
            direction: str,
            indices: Any,
            wins: Any,
            obs_role: str,
        ) -> None:
            bayesian_records.append(
                {
                    "match_id": mid,
                    "sales_date": card_sd,
                    "kickoff_at": ko_iso,
                    "cutoff_time": ct_iso,
                    "entity_id": eid,
                    "direction": direction,
                    "p_baseline": round(sum(norm_p[i] for i in indices), 6),
                    "hit": 1 if outcome in wins else 0,
                    "observation_role": obs_role,
                    "league": league,
                    "league_tier": league_tier,
                    "ah_tier_and_refund": ah_regime,
                    "context_bucket": frozen_cb_raw,
                    "source_card": src_card,
                    "known_answer_replay": False,
                }
            )
            seen_eids.add(eid)

        primary = clean_str(dec.get("primary"))
        if primary in BayesianTrackerEngine._PRIMARY_DIR_LABELS:
            p_indices, p_wins = BayesianTrackerEngine._DIR_1X2_MAP[primary]
            _append_bayesian_rec(
                "portfolio:1x2_primary",
                BayesianTrackerEngine._PRIMARY_DIR_LABELS[primary],
                p_indices,
                p_wins,
                "primary",
            )

        def _maybe_add(item: Any, role_override: Optional[str]) -> None:
            if not isinstance(item, dict):
                return
            eid = BayesianTrackerEngine.normalize_entity_id(item.get("page"))
            if not eid or not (eid.startswith("playbooks/") or eid.startswith("H")) or eid in seen_eids:
                return
            if role_override is not None:
                obs_role = role_override
            else:
                raw_role = clean_str(item.get("role")).lower()
                if raw_role not in ("primary", "residual"):
                    return
                obs_role = raw_role
            norm_dir = _clean_direction(item.get("direction"))
            if norm_dir not in BayesianTrackerEngine._DIR_1X2_MAP:
                return
            idxs, wins = BayesianTrackerEngine._DIR_1X2_MAP[norm_dir]
            _append_bayesian_rec(eid, norm_dir, idxs, wins, obs_role)

        for hit_item in (ms.get("wiki_hits") or []):
            _maybe_add(hit_item, None)
        for sh_item in (ws.get("shadow_candidates") or []):
            _maybe_add(sh_item, "shadow")

        # Record Sporttery total-goals portfolio observation when card has frozen picks.total_goals + tri_goals market baseline.
        tg_parsed = parse_sporttery_total_goals(clean_str(ca_picks.get("total_goals")))
        tri_g = dec.get("tri_goals") if isinstance(dec.get("tri_goals"), dict) else {}
        tg_p0 = tri_g.get("market_baseline_prob")
        if tg_parsed is not None and isinstance(tg_p0, (int, float)) and not isinstance(tg_p0, bool) and 0.0 < float(tg_p0) < 1.0:
            tg_a, tg_b, tg_lbl = tg_parsed
            actual_b = min(int(score_pair[0]) + int(score_pair[1]), 7)
            bayesian_records.append(
                {
                    "match_id": mid,
                    "sales_date": card_sd,
                    "kickoff_at": ko_iso,
                    "cutoff_time": ct_iso,
                    "entity_id": "portfolio:sporttery_goals",
                    "direction": tg_lbl,
                    "p_baseline": round(float(tg_p0), 6),
                    "hit": 1 if actual_b in (tg_a, tg_b) else 0,
                    "observation_role": "primary",
                    "league": league,
                    "league_tier": league_tier,
                    "ah_tier_and_refund": ah_regime,
                    "context_bucket": frozen_cb_raw,
                    "source_card": src_card,
                    "known_answer_replay": False,
                }
            )

    if conformal_records:
        c_res = ConformalEngine.record_outcomes(
            conformal_records,
            ledger_path=c_path,
            alpha_target=alpha_target,
            gamma=gamma,
        )
    else:
        c_res = {"status": "ok", "added_count": 0, "skipped": [], "total_rows": None, "latest_alpha_t": None}

    if bayesian_records:
        b_res = BayesianTrackerEngine.record_outcomes(
            bayesian_records,
            ledger_path=b_path,
            prior_strength=prior_strength,
            decay_gamma=decay_gamma,
        )
    else:
        b_res = {"status": "ok", "added_count": 0, "skipped": [], "total_rows": None}

    if c_res.get("status") != "ok":
        return {"status": "error", "stage": "conformal", "error": c_res.get("error")}
    if b_res.get("status") != "ok":
        return {"status": "error", "stage": "bayesian", "error": b_res.get("error")}

    # Idempotently attach optional context_bucket & dual-track A/B metadata to synced conformal rows
    c_ledger_file = pathlib.Path(c_path)
    c_rows_all, c_load_err = ConformalEngine.load_ledger(c_ledger_file)
    if c_load_err is None and c_rows_all and conformal_enrichment_by_mid:
        c_modified = False
        for row in c_rows_all:
            mid = clean_str(row.get("match_id"))
            extra = conformal_enrichment_by_mid.get(mid)
            if not extra:
                continue
            for k, v in extra.items():
                if k not in row:
                    row[k] = v
                    c_modified = True
        if c_modified:
            ConformalEngine.atomic_write_ledger(c_ledger_file, c_rows_all)

    b_rows_all, b_load_err = BayesianTrackerEngine.load_ledger(pathlib.Path(b_path))
    if b_load_err is not None:
        b_rows_all = []

    resolved_as_of = clean_str(as_of) or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    wiki_root = root / "skills" / "deep-analysis" / "wiki"
    merged_meta = _load_wiki_draft_metadata(root, as_of=resolved_as_of)
    if isinstance(entity_metadata, dict):
        for k, v in entity_metadata.items():
            if isinstance(v, dict):
                base_entry = dict(merged_meta.get(k, {}))
                base_entry.update(v)
                merged_meta[k] = base_entry

    h_res = BayesianTrackerEngine.health_report(
        ledger_path=b_path,
        entity_metadata=merged_meta or None,
        as_of=resolved_as_of,
        prior_strength=prior_strength,
        decay_gamma=decay_gamma,
        include_contexts=False,
        wiki_root=str(wiki_root) if wiki_root.is_dir() else None,
    )
    if h_res.get("status") != "ok":
        return {"status": "error", "stage": "health", "error": h_res.get("error")}

    primary_ab_eval = _compute_primary_ab_eval(c_rows_all, b_rows_all)
    residual_health, drift_warnings, rf_sync_err = _sync_residual_features_and_model(
        root=root,
        card_tuples=card_tuples,
        rf_path=rf_path,
        rs_path=rs_path,
    )
    if rf_sync_err is not None:
        return {"status": "error", "stage": "residual_features", "error": rf_sync_err}

    portfolio_obj = None
    goals_portfolio_obj = None
    playbooks_compact: List[Dict[str, Any]] = []
    drafts_by_status: Dict[str, List[str]] = {}
    for ent in h_res.get("entities") or []:
        etype = ent.get("entity_type")
        if etype == "portfolio":
            p_compact = {
                "entity_id": ent["entity_id"],
                "n_obs": ent["n_obs"],
                "hits": ent["hits"],
                "mean_p_baseline": ent["mean_p_baseline"],
                "posterior_mean": ent["posterior_mean"],
                "p_beat_market": ent["p_beat_market"],
                "decayed_n_eff": ent["decayed_n_eff"],
                "decayed_p_below_market": ent["decayed_p_below_market"],
                "cusum_drift_e": ent["cusum_drift_e"],
                "advisory_status": ent["advisory_status"],
            }
            if ent["entity_id"] == "portfolio:sporttery_goals":
                goals_portfolio_obj = p_compact
            else:
                portfolio_obj = p_compact
        elif etype == "draft":
            st = str(ent.get("advisory_status") or "COLLECTING")
            if ent.get("n_obs", 0) == 0:
                drafts_by_status.setdefault(st, []).append(ent["entity_id"])
            else:
                playbooks_compact.append(
                    {
                        "entity_id": ent["entity_id"],
                        "entity_type": "draft",
                        "n_obs": ent["n_obs"],
                        "hits": ent["hits"],
                        "posterior_mean": ent["posterior_mean"],
                        "p_beat_market": ent["p_beat_market"],
                        "e_pos": ent["e_pos"],
                        "e_neg": ent["e_neg"],
                        "advisory_status": st,
                    }
                )
        elif ent.get("n_obs", 0) > 0:
            playbooks_compact.append(
                {
                    "entity_id": ent["entity_id"],
                    "n_obs": ent["n_obs"],
                    "hits": ent["hits"],
                    "posterior_mean": ent["posterior_mean"],
                    "p_beat_market": ent["p_beat_market"],
                    "e_pos": ent["e_pos"],
                    "cusum_drift_e": ent["cusum_drift_e"],
                    "advisory_status": ent["advisory_status"],
                }
            )

    return {
        "status": "ok",
        "sales_date": sd,
        "settled_card_count": len(conformal_records),
        "conformal": {
            "added_count": c_res.get("added_count", 0),
            "skipped_count": len(c_res.get("skipped") or []),
            "total_rows": c_res.get("total_rows"),
            "latest_alpha_t": c_res.get("latest_alpha_t"),
            "empirical_lac_coverage": c_res.get("empirical_lac_coverage"),
        },
        "bayesian": {
            "added_count": b_res.get("added_count", 0),
            "skipped_count": len(b_res.get("skipped") or []),
            "total_rows": b_res.get("total_rows"),
        },
        "primary_ab_eval": primary_ab_eval,
        "residual_health": residual_health,
        "market_vector_drift_warnings": drift_warnings,
        "health": {
            "as_of": resolved_as_of,
            "total_rows": h_res.get("total_rows"),
            "role_counts": h_res.get("role_counts"),
            "context_counts": h_res.get("context_counts"),
            "alerts": h_res.get("alerts"),
            "portfolio": portfolio_obj,
            **({"sporttery_goals_portfolio": goals_portfolio_obj} if goals_portfolio_obj is not None else {}),
            "playbooks": playbooks_compact,
            "zero_obs_drafts": drafts_by_status,
        },
    }
