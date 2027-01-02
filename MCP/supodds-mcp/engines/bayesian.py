"""Pure-stdlib Market-Anchored Contextual Hierarchical Bayesian & Soft-Downweight Selection Engine."""

from __future__ import annotations

import hashlib
import pathlib
import random
import re
from collections import Counter
from datetime import datetime
from statistics import median
from typing import Any, Dict, List, Optional, Tuple

from .common import (
    BJ_TZ,
    _is_strict_finite_number,
    _is_truthy_flag,
    apply_result_floor,
    atomic_write_ledger as _atomic_write_ledger,
    beta_ppf,
    clamp_prob,
    clean_str,
    first_result_rows,
    first_result_times,
    history_visible,
    instant,
    is_valid_sales_date,
    logit,
    iter_settled_prematch_cards,
    load_ledger as _load_ledger,
    normalize_probs,
    parse_timestamp as _parse_timestamp,
    regularized_incomplete_beta,
    resolve_ledger_path as _resolve_ledger_path,
)
from .context import (
    DEFAULT_CTX_STRENGTH,
    DEFAULT_DECAY_GAMMA,
    DEFAULT_PRIOR_STRENGTH,
    DEFAULT_UCB_QUANTILE,
    P_MAX,
    P_MIN,
    VALID_CONTEXT_BUCKETS,
    VALID_OBSERVATION_ROLES,
    _evaluate_context_from_stats,
    enrich_ah_regime,
    normalize_context_bucket,
    resolve_context_parts,
)
from .okf_meta import (
    TRUST_TIER_RANK,
    is_stale_after,
    parse_okf_timestamp,
    scan_wiki_metadata,
)


class BayesianTrackerEngine:
    """Pure-stdlib Market-Anchored Beta Updating, Mixture E-Process, Page-CUSUM & Contextual Bandit Engine."""

    LAMBDA_GRID: Tuple[float, ...] = (0.10, 0.20, 0.35, 0.50)
    P_MIN: float = P_MIN
    P_MAX: float = P_MAX
    DEFAULT_PRIOR_STRENGTH: float = DEFAULT_PRIOR_STRENGTH
    DEFAULT_CTX_STRENGTH: float = DEFAULT_CTX_STRENGTH
    DEFAULT_DECAY_GAMMA: float = DEFAULT_DECAY_GAMMA
    DEFAULT_UCB_QUANTILE: float = DEFAULT_UCB_QUANTILE
    ENGINE_IDS = ("engine:residual", "engine:va_mondrian", "engine:bma_playbooks", "engine:arbiter_flips")
    PORTFOLIO_IDS = (
        "portfolio:1x2_primary",
        "portfolio:high_conviction_primary",
        "portfolio:nonfav_1x2_primary",
        "portfolio:sporttery_goals",
    )
    ENGINE_FLAGS = ("available", "authorized", "contributed", "changed_primary", "blocked")
    VALID_ENTITY_TYPES = ("draft", "playbook", "feature", "portfolio", "engine")
    VALID_SELECTION_MODES = ("bayes_ucb", "contextual_ts", "advisory_lookup")
    _SINGLE_1X2_DIRS = frozenset({"主胜", "胜", "平", "平局", "客胜", "负", "H", "D", "A"})
    _DOUBLE_CHANCE_DIRS = frozenset({"主不败", "客不败"})
    _ENTITY_PATTERNS = (
        re.compile(r"^playbooks/[a-z0-9][a-z0-9-]*\.md$"),
        re.compile(r"^features/[a-z0-9][a-z0-9-]*\.md$"),
        re.compile(r"^H\d+$"),
    )
    _DIR_1X2_MAP: Dict[str, Tuple[Tuple[int, ...], Tuple[str, ...]]] = {
        "H": ((0,), ("H",)),
        "D": ((1,), ("D",)),
        "A": ((2,), ("A",)),
        "主胜": ((0,), ("H",)),
        "胜": ((0,), ("H",)),
        "平": ((1,), ("D",)),
        "平局": ((1,), ("D",)),
        "客胜": ((2,), ("A",)),
        "负": ((2,), ("A",)),
        "主不败": ((0, 1), ("H", "D")),
        "客不败": ((2, 1), ("A", "D")),
    }
    _PRIMARY_DIR_LABELS: Dict[str, str] = {"胜": "主胜", "平": "平", "负": "客胜"}
    _GOALS_DIR_RE = re.compile(r"^[0-6]球\s*/\s*(?:[1-6]|7\+)球$")

    @staticmethod
    def resolve_ledger_path(ledger_path: Optional[str]) -> Tuple[Optional[pathlib.Path], Optional[dict]]:
        return _resolve_ledger_path(ledger_path, "SPORTS_MATH_BAYESIAN_LEDGER", "data/bayesian_tracker.jsonl")

    @staticmethod
    def load_ledger(path: pathlib.Path) -> Tuple[List[Dict[str, Any]], Optional[dict]]:
        return _load_ledger(path)

    @staticmethod
    def atomic_write_ledger(path: pathlib.Path, rows: List[Dict[str, Any]]) -> None:
        _atomic_write_ledger(path, rows, prefix=".bayesian_")

    @staticmethod
    def parse_timestamp(value: Any) -> Optional[datetime]:
        return _parse_timestamp(value)

    @classmethod
    def normalize_entity_id(cls, raw: Any) -> Optional[str]:
        if not isinstance(raw, str):
            return None
        if raw in cls.ENGINE_IDS or raw in cls.PORTFOLIO_IDS:
            return raw
        s = re.split(r"[#\s§]", raw.strip(), maxsplit=1)[0].lstrip("./")
        for prefix in ("skills/deep-analysis/wiki/", "deep-analysis/wiki/", "wiki/"):
            if s.startswith(prefix):
                s = s[len(prefix):]
                break
        m_draft = re.match(r"^drafts/(H\d+)(?:\.md)?$", s, flags=re.IGNORECASE)
        if m_draft:
            return m_draft.group(1).upper()
        s = re.sub(r"^(playbooks|features)/\d{2}-", r"\1/", s)
        if re.match(r"^(playbooks|features)/[a-z0-9][a-z0-9-]*$", s):
            s = f"{s}.md"
        for pat in cls._ENTITY_PATTERNS:
            if pat.match(s):
                return s
        return None

    @classmethod
    def infer_entity_type(cls, entity_id: str, explicit_type: Optional[str] = None) -> str:
        if entity_id in cls.ENGINE_IDS:
            return "engine"
        if entity_id in cls.PORTFOLIO_IDS:
            return "portfolio"
        if isinstance(explicit_type, str) and explicit_type.strip():
            et = {"hypothesis": "draft", "stable": "playbook"}.get(explicit_type.strip().lower(), explicit_type.strip().lower())
            if et in ("draft", "feature", "playbook"):
                return et
        if entity_id.startswith("H"):
            return "draft"
        if entity_id.startswith("features/"):
            return "feature"
        return "playbook"

    @classmethod
    def clamp_baseline(cls, p_val: Any) -> Tuple[Optional[float], Optional[str]]:
        if not _is_strict_finite_number(p_val):
            return None, "INVALID_P_BASELINE"
        fv = float(p_val)
        if fv <= 0.0 or fv >= 1.0:
            return None, "INVALID_P_BASELINE"
        return round(clamp_prob(fv, cls.P_MIN, cls.P_MAX), 6), None

    @classmethod
    def sort_key(cls, row: Dict[str, Any]) -> Tuple[str, str, str, str]:
        dt = cls.parse_timestamp(row.get("kickoff_at"))
        ko_iso = dt.strftime("%Y-%m-%dT%H:%M:%SZ") if dt else "9999-99-99T99:99:99Z"
        return (clean_str(row.get("sales_date")), ko_iso, clean_str(row.get("match_id")), clean_str(row.get("entity_id")))

    @classmethod
    def _group_by_entity_id(
        cls,
        rows: List[Dict[str, Any]],
        target_ids: Optional[set] = None,
    ) -> Dict[str, List[Dict[str, Any]]]:
        grouped: Dict[str, List[Dict[str, Any]]] = {}
        for r in rows:
            if _is_truthy_flag(r.get("known_answer_replay")):
                continue
            norm = cls.normalize_entity_id(r.get("entity_id"))
            if norm and (target_ids is None or norm in target_ids):
                grouped.setdefault(norm, []).append(r)
        return grouped

    @classmethod
    def _filter_causal_rows(cls, rows: List[Dict[str, Any]], cutoff_dt: datetime) -> List[Dict[str, Any]]:
        return [row for row in rows if isinstance(row, dict) and history_visible(row, cutoff_dt)
                and cls._history_exclusion(row) is None]

    @staticmethod
    def _history_exclusion(row: dict) -> Optional[str]:
        if row.get('applicable', True) is not True:
            return 'INAPPLICABLE'
        if row.get('falsified', False) is not False:
            return 'FALSIFIED'
        if row.get('settlement_status', 'verified') != 'verified':
            return 'UNVERIFIED'
        return None

    @classmethod
    def _validate_optional_context_bucket(
        cls, context_bucket: Optional[str]
    ) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
        """Validate optional context_bucket against VALID_CONTEXT_BUCKETS."""
        if context_bucket is not None and not isinstance(context_bucket, str):
            return None, {
                "error_code": "INVALID_CONTEXT_BUCKET",
                "received": context_bucket,
                "message": f"context_bucket must be a string matching the 12 canonical buckets or omitted, got {type(context_bucket).__name__}.",
            }
        if isinstance(context_bucket, str) and context_bucket.strip():
            cand_ctx = context_bucket.strip().lower()
            if cand_ctx not in VALID_CONTEXT_BUCKETS:
                return None, {
                    "error_code": "INVALID_CONTEXT_BUCKET",
                    "received": context_bucket,
                    "message": f"context_bucket must be one of the 12 canonical buckets or omitted, got {context_bucket!r}.",
                }
            return cand_ctx, None
        return None, None

    @staticmethod
    def _aggregate_roles(rows: List[Dict[str, Any]]) -> Dict[str, int]:
        counts = {role: 0 for role in VALID_OBSERVATION_ROLES}
        for r in rows:
            role = clean_str(r.get("observation_role") or "primary").lower()
            if role in counts:
                counts[role] += 1
        return counts

    @staticmethod
    def _aggregate_context_counts(rows: List[Dict[str, Any]]) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for r in rows:
            b = clean_str(r.get("context_bucket")).lower()
            if b in VALID_CONTEXT_BUCKETS:
                counts[b] = counts.get(b, 0) + 1
        return dict(sorted(counts.items()))

    @staticmethod
    def _validate_positive_hyperparams(**params: Any) -> Optional[dict]:
        for name, val in params.items():
            if not _is_strict_finite_number(val) or float(val) <= 0.0:
                return {
                    "error_code": "INVALID_HYPERPARAMETER",
                    "field": name,
                    "received": val,
                    "message": f"{name} must be a positive finite number, got {val!r}.",
                }
        return None

    @staticmethod
    def _build_observation_row(
        *,
        match_id: str,
        sales_date: str,
        kickoff_at: str,
        cutoff_time: str,
        entity_id: str,
        entity_type: str,
        direction: Optional[str],
        p_baseline: Optional[float],
        hit: Optional[int],
        source_card: str,
        league_tier: str,
        ah_tier: str,
        context_bucket: str,
        observation_role: str,
    ) -> Dict[str, Any]:
        return {
            "match_id": match_id,
            "sales_date": sales_date,
            "kickoff_at": kickoff_at,
            "cutoff_time": cutoff_time,
            "entity_id": entity_id,
            "entity_type": entity_type,
            "direction": direction,
            "p_baseline": p_baseline,
            "hit": hit,
            "source_card": source_card,
            "league_tier": league_tier,
            "ah_tier": ah_tier,
            "context_bucket": context_bucket,
            "observation_role": observation_role,
        }

    @classmethod
    def evaluate_entity(
        cls,
        entity_id: str,
        entity_type: str,
        rows: List[Dict[str, Any]],
        prior_strength: float = DEFAULT_PRIOR_STRENGTH,
        decay_gamma: float = DEFAULT_DECAY_GAMMA,
        stale_after: Optional[str] = None,
        as_of: Optional[str] = None,
        already_sorted: bool = False,
    ) -> Dict[str, Any]:
        if entity_type == "engine":
            rows = [row for row in rows if row.get("hit") is not None]
        sorted_rows = rows if already_sorted else sorted(rows, key=cls.sort_key)
        n_obs = len(sorted_rows)
        stale_dt = cls.parse_timestamp(stale_after) if stale_after else None
        as_of_dt = cls.parse_timestamp(as_of) if as_of else None

        if n_obs == 0:
            if entity_type == "draft" and stale_dt is not None and as_of_dt is not None and as_of_dt >= stale_dt:
                status = "STALE_REVIEW"
            else:
                status = "COLLECTING" if entity_type == "draft" else "HEALTHY"
            return {
                "entity_id": entity_id, "entity_type": entity_type,
                "n_obs": 0, "hits": 0, "mean_p_baseline": None,
                "posterior_mean": None, "ci90": None,
                "p_beat_market": None, "p_below_market": None,
                "e_pos": 1.0, "e_neg": 1.0, "anytime_p_pos": 1.0,
                "decayed_n_eff": 0.0, "decayed_posterior_mean": None,
                "decayed_p_below_market": None, "cusum_drift_e": 1.0,
                "advisory_status": status,
            }

        ys = [int(r["hit"]) for r in sorted_rows]
        p0s = [clamp_prob(float(r["p_baseline"]), cls.P_MIN, cls.P_MAX) for r in sorted_rows]
        hits = sum(ys)
        mean_p0 = sum(p0s) / n_obs

        m0 = max(0.5, float(prior_strength))
        a_full = m0 * mean_p0 + hits
        b_full = m0 * (1.0 - mean_p0) + (n_obs - hits)
        post_mean = a_full / (a_full + b_full)
        ci_lo = beta_ppf(0.05, a_full, b_full)
        ci_hi = beta_ppf(0.95, a_full, b_full)
        p_below = regularized_incomplete_beta(mean_p0, a_full, b_full)
        p_beat = 1.0 - p_below

        pos_wealths = [1.0] * len(cls.LAMBDA_GRID)
        neg_wealths = [1.0] * len(cls.LAMBDA_GRID)
        cusum_wealths = [1.0] * len(cls.LAMBDA_GRID)
        max_e_pos = 1.0
        for y_t, p_t in zip(ys, p0s):
            for idx, lam in enumerate(cls.LAMBDA_GRID):
                pos_wealths[idx] *= 1.0 + lam * (y_t - p_t) / p_t
                neg_factor = 1.0 - lam * (y_t - p_t) / (1.0 - p_t)
                neg_wealths[idx] *= neg_factor
                cusum_wealths[idx] = max(1.0, cusum_wealths[idx] * neg_factor)
            max_e_pos = max(max_e_pos, sum(pos_wealths) / len(cls.LAMBDA_GRID))

        e_pos = sum(pos_wealths) / len(cls.LAMBDA_GRID)
        e_neg = sum(neg_wealths) / len(cls.LAMBDA_GRID)
        cusum_drift_e = sum(cusum_wealths) / len(cls.LAMBDA_GRID)
        anytime_p_pos = min(1.0, 1.0 / max(1.0, max_e_pos))

        gamma = max(0.50, min(0.999, float(decay_gamma)))
        dec_n = dec_hits = dec_p0_sum = 0.0
        for idx, (y_t, p_t) in enumerate(zip(ys, p0s)):
            w = gamma ** (n_obs - 1 - idx)
            dec_n += w
            dec_hits += w * y_t
            dec_p0_sum += w * p_t
        dec_p0 = dec_p0_sum / dec_n
        a_dec = m0 * dec_p0 + dec_hits
        b_dec = m0 * (1.0 - dec_p0) + (dec_n - dec_hits)
        dec_post_mean = a_dec / (a_dec + b_dec)
        dec_p_below = regularized_incomplete_beta(dec_p0, a_dec, b_dec)

        if entity_type == "draft":
            if n_obs >= 5 and p_beat >= 0.90 and e_pos >= 20.0:
                status = "STRONG_EVIDENCE"
            elif n_obs >= 5 and p_beat >= 0.90 and e_pos >= 5.0:
                status = "PROMOTE_RECOMMENDED"
            elif n_obs >= 5 and p_below >= 0.85 and e_neg >= 5.0:
                status = "DEPRECATE_RECOMMENDED"
            elif stale_dt is not None and as_of_dt is not None and as_of_dt >= stale_dt:
                status = "STALE_REVIEW"
            else:
                status = "COLLECTING"
        else:
            if dec_n >= 8.0 and (dec_p_below >= 0.90 or cusum_drift_e >= 8.0):
                status = "DRIFT_ALERT"
            elif dec_n >= 5.0 and (dec_p_below >= 0.80 or cusum_drift_e >= 5.0):
                status = "DRIFT_WATCH"
            else:
                status = "HEALTHY"

        return {
            "entity_id": entity_id, "entity_type": entity_type,
            "n_obs": n_obs, "hits": hits, "mean_p_baseline": round(mean_p0, 6),
            "posterior_mean": round(post_mean, 6), "ci90": [round(ci_lo, 6), round(ci_hi, 6)],
            "p_beat_market": round(p_beat, 6), "p_below_market": round(p_below, 6),
            "e_pos": round(e_pos, 4), "e_neg": round(e_neg, 4),
            "anytime_p_pos": round(anytime_p_pos, 6), "decayed_n_eff": round(dec_n, 4),
            "decayed_posterior_mean": round(dec_post_mean, 6),
            "decayed_p_below_market": round(dec_p_below, 6),
            "cusum_drift_e": round(cusum_drift_e, 4), "advisory_status": status,
        }

    @staticmethod
    def drift_reliability(cusum_drift_e: Any) -> float:
        """Continuous Bayesian stationary reliability from Page-CUSUM e-process: 2 / (1 + max(1, E_t)) in (0, 1]."""
        if not _is_strict_finite_number(cusum_drift_e):
            return 1.0
        e_val = max(1.0, float(cusum_drift_e))
        return round(2.0 / (1.0 + e_val), 6)

    @classmethod
    def bma_candidate(cls, playbooks: List[dict], rows: List[dict], cutoff_time: str, strategy_version: str) -> dict:
        """Freeze historical reliability before looking at the active evidence or target outcome."""
        cutoff = instant(cutoff_time)
        groups: Dict[Tuple[str, str, str], List[dict]] = {}
        playbooks = playbooks if isinstance(playbooks, (list, tuple)) else []
        versions = {(cls.normalize_entity_id(p.get("entity_id")), p["version"].strip()) for p in playbooks
                    if isinstance(p, dict) and isinstance(p.get("version"), str)}
        seen = set()
        if (cutoff and isinstance(strategy_version, str) and strategy_version.strip()
                and versions and isinstance(rows, (list, tuple))):
            for row in cls._filter_causal_rows(rows, cutoff):
                eid = cls.normalize_entity_id(row.get("entity_id"))
                version = clean_str(row.get("playbook_version"))
                direction = clean_str(row.get("direction"))
                key = (clean_str(row.get("match_id")), eid)
                if (not eid or not eid.startswith("playbooks/") or row.get("entity_type", "playbook") != "playbook"
                        or not version or (eid, version) not in versions or row.get("strategy_version") != strategy_version
                        or direction not in cls._SINGLE_1X2_DIRS or not key[0] or key in seen
                        or type(row.get("hit")) is not int or row["hit"] not in (0, 1)
                        or cls.clamp_baseline(row.get("p_baseline"))[1]):
                    continue
                seen.add(key)
                side = cls._DIR_1X2_MAP[direction][1][0]
                groups.setdefault((eid, version, side), []).append(row)

        # Robust estimates from prior rows of these versions, before scoring current evidence.
        stats = {}
        sizes, limits = [], []
        for key, group in groups.items():
            group.sort(key=lambda r: (instant(r["kickoff_at"]), clean_str(r["match_id"])))
            g = cls.evaluate_entity(key[0], "playbook", group, already_sorted=True)
            stats[key] = g
            if g["advisory_status"] == "HEALTHY":
                sizes.append(g["decayed_n_eff"])
                limits.append(abs(logit(g["posterior_mean"]) - logit(g["mean_p_baseline"])))
        shrink = median(sizes) if sizes else 0.0
        limit = median(limits) if limits else 0.0
        frozen = {"strategy_version": strategy_version, "cutoff_time": cutoff_time,
                  "m_shrink": shrink, "max_abs_shift": limit, "n_rows": len(seen),
                  "training_upper_bound": max((instant(r["result_available_at"]).isoformat()
                                               for group in groups.values() for r in group), default=None)}
        votes = [0., 0., 0.]
        diagnostics = []
        used_entities, used_evidence = set(), set()
        for raw in playbooks:
            item = raw if isinstance(raw, dict) else {}
            eid = cls.normalize_entity_id(item.get("entity_id"))
            side, version = clean_str(item.get("direction")), clean_str(item.get("version"))
            evidence = item["evidence_ref"].strip() if isinstance(item.get("evidence_ref"), str) else ""
            bucket = clean_str(item.get("context_bucket")).lower()
            key = (eid, version, side)
            diag = {"entity_id": eid, "direction": side, "weight": 0., "n_eff": 0., "evidence_ref": evidence}
            diagnostics.append(diag)
            if not eid or not eid.startswith("playbooks/"):
                diag["reason"] = "INVALID_ENTITY"
            elif item.get("falsified") is True:
                diag["reason"] = "FALSIFIED"
            elif item.get("applicable") is not True or item.get("falsified") is not False:
                diag["reason"] = "NOT_APPLICABLE_OR_UNKNOWN"
            elif side not in ("H", "D", "A"):
                diag["reason"] = "NOT_SINGLE_1X2"
            elif not isinstance(item.get("version"), str) or not version or not evidence or bucket not in VALID_CONTEXT_BUCKETS:
                diag["reason"] = "MISSING_EVIDENCE"
            elif key not in stats:
                diag["reason"] = "NO_HISTORY"
            elif eid in used_entities or evidence in used_evidence:
                diag["reason"] = "DUPLICATE_EVIDENCE"
            else:
                g = stats[key]
                r_drift = cls.drift_reliability(g["cusum_drift_e"])
                inside = [r for r in groups[key] if clean_str(r.get("context_bucket")).lower() == bucket]
                c = _evaluate_context_from_stats(inside, g["n_obs"], g["hits"], g["mean_p_baseline"])
                n_eff = g["decayed_n_eff"]
                delta = logit(c["posterior_mean"]) - logit(c["p_0c_anchor"])
                if g["advisory_status"] != "HEALTHY" and delta <= 0.0:
                    diag.update(reason=g["advisory_status"], n_eff=n_eff, drift_weight=r_drift,
                                log_odds_delta=delta, n_context=c["n_obs"],
                                posterior_mean=c["posterior_mean"], baseline=c["p_0c_anchor"])
                else:
                    weight = (n_eff / (n_eff + shrink)) * r_drift if (n_eff + shrink) > 0.0 else 0.0
                    votes["HDA".index(side)] += weight * delta
                    reason_lbl = "HEALTHY" if g["advisory_status"] == "HEALTHY" else f"{g['advisory_status']}_SOFT"
                    diag.update(reason=reason_lbl, weight=weight, n_eff=n_eff, drift_weight=r_drift,
                                log_odds_delta=delta, n_context=c["n_obs"],
                                posterior_mean=c["posterior_mean"], baseline=c["p_0c_anchor"])
                    used_entities.add(eid)
                    used_evidence.add(evidence)
        # Average over independent evidence, including the shrinkage mass assigned to the market.
        shifts = [(v - sum(votes) / 3) / max(1, len(used_entities)) for v in votes]
        peak = max(map(abs, shifts))
        if peak > limit:
            shifts = [v * (limit / peak) for v in shifts]
        available = bool(used_entities and any(shifts))
        return {"available": available, "reason": "OK" if available else "NO_ELIGIBLE_SHIFT",
                "bma_log_odds_shift": shifts, "frozen_params": frozen, "diagnostics": diagnostics,
                "reason_counts": dict(Counter(d["reason"] for d in diagnostics))}

    @classmethod
    def _engine_error(cls, row: dict) -> Optional[str]:
        direction = row.get("direction")
        if (direction not in (None, "H", "D", "A") or row.get("candidate_top1") != direction
                or row.get("without_primary") not in (None, "H", "D", "A")
                or any(type(row.get(k)) is not bool for k in cls.ENGINE_FLAGS)
                or not clean_str(row.get("strategy_version"))):
            return "INVALID_ENGINE_TELEMETRY"
        if direction is None and (row.get("hit") is not None or row.get("p_baseline") is not None):
            return "DIRECTIONLESS_ENGINE_SCORE"
        if (row["available"] != (direction is not None)
                or (row["authorized"] and not row["available"])
                or (row["contributed"] and not row["authorized"])
                or (row["changed_primary"] and not row["contributed"])):
            return "INCONSISTENT_ENGINE_FLAGS"
        return None

    @classmethod
    def _portfolio_error(cls, eid: str, row: dict) -> Optional[str]:
        from .tri_goals import parse_sporttery_total_goals

        direction = clean_str(row.get("direction"))
        if eid == "portfolio:sporttery_goals":
            if not cls._GOALS_DIR_RE.fullmatch(direction) or not parse_sporttery_total_goals(direction):
                return "INVALID_GOALS_DIRECTION"
            return None
        if direction not in cls._SINGLE_1X2_DIRS:
            return "INVALID_PRIMARY_DIRECTION"
        side = cls._DIR_1X2_MAP[direction][1][0]
        if row.get("settlement_status") == "verified" and side != row.get("recommended_primary"):
            return "PRIMARY_DIRECTION_MISMATCH"
        if eid == "portfolio:high_conviction_primary" and (
                row.get("settlement_status") != "verified" or row.get("high_conviction_eligible") is not True
                or row.get("flipped_from_market") is not False or side != row.get("market_top1")):
            return "INELIGIBLE_HIGH_CONVICTION"
        if eid == "portfolio:nonfav_1x2_primary":
            outcome = clean_str(row.get("outcome"))
            m_top1 = clean_str(row.get("market_top1"))
            if row.get("settlement_status") != "verified" or (outcome and m_top1 and outcome == m_top1):
                return "INELIGIBLE_NONFAV_OUTCOME"
        return None

    @classmethod
    def record_outcomes(
        cls,
        records: Any,
        ledger_path: Optional[str] = None,
        prior_strength: float = DEFAULT_PRIOR_STRENGTH,
        decay_gamma: float = DEFAULT_DECAY_GAMMA,
    ) -> dict:
        if not isinstance(records, list) or len(records) == 0:
            return {"status": "error", "error": {"error_code": "EMPTY_RECORDS", "message": "records must be a non-empty list."}}
        hp_err = cls._validate_positive_hyperparams(prior_strength=prior_strength, decay_gamma=decay_gamma)
        if hp_err is not None:
            return {"status": "error", "error": hp_err}

        lpath, l_err = cls.resolve_ledger_path(ledger_path)
        if l_err is not None:
            return {"status": "error", "error": l_err}
        assert lpath is not None

        existing, read_err = cls.load_ledger(lpath)
        if read_err is not None:
            return {"status": "error", "error": read_err}

        accepted, skipped, telemetry = cls._validate_records(records, existing)
        touched_entities = {r["entity_id"] for r in accepted}
        combined = sorted(existing + accepted, key=cls.sort_key)
        if accepted:
            cls.atomic_write_ledger(lpath, combined)
        by_eid = cls._group_by_entity_id(combined, target_ids=touched_entities)
        updated_summaries = [
            cls.evaluate_entity(eid, cls.infer_entity_type(eid, by_eid[eid][-1].get("entity_type")),
                                by_eid[eid], prior_strength=prior_strength, decay_gamma=decay_gamma,
                                already_sorted=True)
            for eid in sorted(touched_entities)
        ]
        return {"status": "ok", "ledger_path": str(lpath), "added_count": len(accepted),
                "skipped": skipped, "total_rows": len(combined), "updated_entities": updated_summaries,
                "engine_telemetry": telemetry}

    @classmethod
    def _validate_records(cls, records: List[dict], existing: List[dict]) -> Tuple[List[dict], List[dict], dict]:
        observations = {
            (clean_str(r.get("match_id")), cls.normalize_entity_id(r.get("entity_id")) or clean_str(r.get("entity_id"))): r
            for r in existing
        }
        first_seen = first_result_rows(existing)
        accepted: List[Dict[str, Any]] = []
        skipped: List[Dict[str, str]] = []
        for idx, rec in enumerate(records):
            if not isinstance(rec, dict):
                skipped.append({"index": str(idx), "reason": "INVALID_RECORD_TYPE"})
                continue
            raw_id = clean_str(rec.get("entity_id"))
            mid = clean_str(rec.get("match_id"))
            if not mid:
                skipped.append({"index": str(idx), "entity_id": raw_id, "reason": "MISSING_MATCH_ID"})
                continue
            if _is_truthy_flag(rec.get("known_answer_replay")):
                skipped.append({"match_id": mid, "entity_id": raw_id, "reason": "KNOWN_ANSWER_REPLAY_REJECTED"})
                continue
            norm_eid = cls.normalize_entity_id(rec.get("entity_id"))
            if norm_eid is None:
                skipped.append({"match_id": mid, "entity_id": raw_id, "reason": "INVALID_ENTITY_ID"})
                continue
            expected_type = cls.infer_entity_type(norm_eid)
            explicit_type = clean_str(rec.get("entity_type")).lower()
            if (explicit_type and explicit_type != expected_type and
                    (explicit_type in ("engine", "portfolio") or expected_type in ("engine", "portfolio"))):
                skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": "ENTITY_TYPE_MISMATCH"})
                continue

            sd_str = clean_str(rec.get("sales_date"))
            if not is_valid_sales_date(sd_str):
                skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": "INVALID_SALES_DATE"})
                continue
            ko_dt = instant(rec.get("kickoff_at"))
            if ko_dt is None:
                skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": "INVALID_KICKOFF_AT"})
                continue
            ct_dt = instant(rec.get("evidence_cutoff_at", rec.get("cutoff_time")))
            if ct_dt is None or ("cutoff_time" in rec and instant(rec["cutoff_time"]) != ct_dt):
                skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": "MISSING_OR_INVALID_CUTOFF"})
                continue
            if ct_dt >= ko_dt:
                skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": "NON_PREMATCH_CUTOFF"})
                continue

            result = instant(rec.get("result_available_at"))
            if rec.get("result_available_at") is not None and (not result or result < ko_dt):
                skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": "INVALID_RESULT_AVAILABLE_AT"})
                continue
            if expected_type in ("engine", "portfolio"):
                error = cls._engine_error(rec) if expected_type == "engine" else cls._portfolio_error(norm_eid, rec)
                if error:
                    skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": error})
                    continue
            directionless = expected_type == "engine" and rec.get("direction") is None
            raw_hit = rec.get("hit")
            if directionless:
                hit_val = None
            elif isinstance(raw_hit, bool):
                hit_val = 1 if raw_hit else 0
            elif isinstance(raw_hit, int) and raw_hit in (0, 1):
                hit_val = int(raw_hit)
            else:
                skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": "INVALID_HIT"})
                continue

            clamped_p0, p_err = cls.clamp_baseline(rec.get("p_baseline"))
            if not directionless and (p_err is not None or clamped_p0 is None):
                skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": p_err or "INVALID_P_BASELINE"})
                continue

            obs_role = clean_str(rec.get("observation_role") or "primary").lower()
            if obs_role not in VALID_OBSERVATION_ROLES:
                skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": "INVALID_OBSERVATION_ROLE"})
                continue

            direction_val = clean_str(rec.get("direction"))
            if direction_val and direction_val not in cls._DIR_1X2_MAP:
                if not (norm_eid == "portfolio:sporttery_goals" and cls._GOALS_DIR_RE.match(direction_val)):
                    skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": "UNSUPPORTED_DIRECTION"})
                    continue

            lt, at, cb = resolve_context_parts(
                context_bucket=rec.get("context_bucket"),
                league=rec.get("league"),
                league_tier=rec.get("league_tier"),
                ah_tier_and_refund=rec.get("ah_tier_and_refund") if rec.get("ah_tier_and_refund") is not None else rec.get("ah_tier"),
            )
            row_obj = cls._build_observation_row(
                match_id=mid,
                sales_date=sd_str,
                kickoff_at=ko_dt.astimezone(BJ_TZ).isoformat(),
                cutoff_time=ct_dt.astimezone(BJ_TZ).isoformat(),
                entity_id=norm_eid,
                entity_type=cls.infer_entity_type(norm_eid, rec.get("entity_type")),
                direction=None if directionless else direction_val,
                p_baseline=clamped_p0,
                hit=hit_val,
                source_card=clean_str(rec.get("source_card")),
                league_tier=lt,
                ah_tier=at,
                context_bucket=cb,
                observation_role=obs_role,
            )
            row_obj["result_available_at"] = result.astimezone(BJ_TZ).isoformat() if result else None
            metadata = ("strategy_version", "input_sha256", "result_sha256", "playbook_version",
                        "evidence_ref", "applicable", "falsified",
                        "settlement_status", "market_top1", "primary_source", "flipped_from_market",
                        "high_conviction_eligible", "market_probs", "fused_probs", "recommended_primary", "result_source", "outcome")
            if expected_type == "engine":
                metadata += cls.ENGINE_FLAGS + ("candidate_top1", "without_primary")
            row_obj.update({k: rec[k] for k in metadata if k in rec})
            apply_result_floor(row_obj, result, first_seen.get(mid))
            prior = observations.get((mid, norm_eid))
            if prior is not None:
                reason = "DUPLICATE_OBSERVATION"
                # Earlier ledgers did not store receipt digests. Never rewrite them on retry.
                if expected_type == "engine" and any(prior.get(k) != row_obj.get(k)
                        for k in prior.keys() | row_obj.keys() if k != "result_available_at"
                        and not (k in ("input_sha256", "result_sha256") and k not in prior)):
                    reason = "ENGINE_OBSERVATION_CONFLICT"
                skipped.append({"match_id": mid, "entity_id": norm_eid, "reason": reason})
                continue
            if result:
                first_seen.setdefault(mid, row_obj)
            observations[mid, norm_eid] = row_obj
            accepted.append(row_obj)

        written = sum(r["entity_type"] == "engine" for r in accepted)
        rejected = Counter(r["reason"] for r in skipped if r.get("entity_id", "").startswith("engine:"))
        duplicates = rejected.pop("DUPLICATE_OBSERVATION", 0)
        telemetry = {"expected": written + duplicates + sum(rejected.values()), "written": written,
                     "deduplicated": duplicates, "rejected": sum(rejected.values()), "rejection_reasons": dict(rejected)}
        return accepted, skipped, telemetry

    @classmethod
    def health_report(
        cls,
        ledger_path: Optional[str] = None,
        entity_ids: Optional[List[str]] = None,
        entity_type: Optional[str] = None,
        entity_metadata: Optional[Dict[str, Dict[str, Any]]] = None,
        as_of: Optional[str] = None,
        prior_strength: float = DEFAULT_PRIOR_STRENGTH,
        decay_gamma: float = DEFAULT_DECAY_GAMMA,
        context_bucket: Optional[str] = None,
        include_contexts: bool = False,
        ctx_strength: float = DEFAULT_CTX_STRENGTH,
        ucb_quantile: float = DEFAULT_UCB_QUANTILE,
        wiki_root: Optional[str] = None,
    ) -> dict:
        hp_err = cls._validate_positive_hyperparams(
            prior_strength=prior_strength, decay_gamma=decay_gamma,
            ctx_strength=ctx_strength, ucb_quantile=ucb_quantile,
        )
        if hp_err is not None:
            return {"status": "error", "error": hp_err}

        filter_ctx, ctx_err = cls._validate_optional_context_bucket(context_bucket)
        if ctx_err is not None:
            return {"status": "error", "error": ctx_err}

        lpath, l_err = cls.resolve_ledger_path(ledger_path)
        if l_err is not None:
            return {"status": "error", "error": l_err}
        assert lpath is not None

        rows, read_err = cls.load_ledger(lpath)
        if read_err is not None:
            return {"status": "error", "error": read_err}

        if entity_ids is not None and not isinstance(entity_ids, (list, tuple, set)):
            return {
                "status": "error",
                "error": {
                    "error_code": "INVALID_ENTITY_IDS",
                    "received": entity_ids,
                    "message": f"entity_ids must be a list/tuple/set of strings or None, got {type(entity_ids).__name__}.",
                },
            }

        non_replay_rows = [r for r in rows if not _is_truthy_flag(r.get("known_answer_replay"))]
        want = {cls.normalize_entity_id(x) or str(x) for x in entity_ids} if entity_ids is not None else None
        by_eid = cls._group_by_entity_id(non_replay_rows, target_ids=want)

        meta_norm: Dict[str, Dict[str, Any]] = {}
        if isinstance(wiki_root, str) and wiki_root.strip():
            scanned = scan_wiki_metadata(wiki_root.strip(), as_of=as_of)
            for k, v in scanned.items():
                norm_k = cls.normalize_entity_id(k) or str(k)
                meta_norm[norm_k] = dict(v)
        if isinstance(entity_metadata, dict):
            for k, v in entity_metadata.items():
                norm_k = cls.normalize_entity_id(k) or str(k)
                if isinstance(v, dict):
                    merged_entry = dict(meta_norm.get(norm_k, {}))
                    merged_entry.update(v)
                    meta_norm[norm_k] = merged_entry

        all_eids = set(by_eid.keys()) | set(meta_norm.keys())
        if want is not None:
            all_eids = all_eids & want

        filter_type = entity_type.strip().lower() if isinstance(entity_type, str) and entity_type.strip() else None
        entities: List[Dict[str, Any]] = []
        matched_rows: List[Dict[str, Any]] = []
        stale_playbooks: List[str] = []
        has_as_of = bool(isinstance(as_of, str) and as_of.strip())
        for eid in sorted(all_eids):
            erows = by_eid.get(eid, [])
            m = meta_norm.get(eid, {})
            explicit_t = m.get("entity_type") or (erows[-1].get("entity_type") if erows else None)
            etype = cls.infer_entity_type(eid, explicit_t)
            if filter_type and etype != filter_type:
                continue
            if filter_ctx is not None and want is None and not include_contexts:
                if not any(clean_str(r.get("context_bucket")).lower() == filter_ctx for r in erows):
                    continue
            matched_rows.extend(erows)
            summary = cls.evaluate_entity(
                eid, etype, erows,
                prior_strength=prior_strength, decay_gamma=decay_gamma,
                stale_after=m.get("stale_after"), as_of=as_of,
            )
            if etype in ("playbook", "draft"):
                fav_m = nonfav_m = unk_m = 0
                fav_h = nonfav_h = unk_h = 0
                for r in erows:
                    h_val = r.get("hit")
                    if h_val not in (0, 1):
                        continue
                    oc = clean_str(r.get("outcome"))
                    mt1 = clean_str(r.get("market_top1"))
                    if not mt1 and isinstance(r.get("market_probs"), list) and len(r["market_probs"]) == 3:
                        mp = r["market_probs"]
                        mx = max(mp)
                        if mp.count(mx) == 1:
                            mt1 = ("H", "D", "A")[mp.index(mx)]
                    if oc in ("H", "D", "A") and mt1 in ("H", "D", "A"):
                        if h_val == 1:
                            if oc != mt1:
                                nonfav_h += 1
                            else:
                                fav_h += 1
                        else:
                            if oc == mt1:
                                fav_m += 1
                            else:
                                nonfav_m += 1
                    else:
                        if h_val == 1:
                            unk_h += 1
                        else:
                            unk_m += 1
                summary["hit_breakdown"] = {"nonfav_upset": nonfav_h, "fav_straight": fav_h, "unknown": unk_h}
                summary["miss_breakdown"] = {"fav_straight": fav_m, "nonfav": nonfav_m, "unknown": unk_m}
            if etype == "playbook":
                pb_status = clean_str(m.get("status") or "stable").lower()
                if pb_status != "deprecated":
                    if has_as_of and m.get("stale_after") is not None and str(m.get("stale_after")).strip():
                        if is_stale_after(m.get("stale_after"), as_of):
                            stale_playbooks.append(eid)
                    elif not has_as_of and bool(m.get("stale")):
                        stale_playbooks.append(eid)
            show_contexts = bool(include_contexts) or (filter_ctx is not None)
            if show_contexts:
                by_ctx: Dict[str, List[Dict[str, Any]]] = {}
                for r in erows:
                    if r.get("hit") is None:
                        continue
                    b = clean_str(r.get("context_bucket")).lower()
                    if filter_ctx:
                        if b == filter_ctx:
                            by_ctx.setdefault(b, []).append(r)
                    elif b in VALID_CONTEXT_BUCKETS:
                        by_ctx.setdefault(b, []).append(r)
                target_buckets = [filter_ctx] if filter_ctx else sorted(by_ctx.keys())
                ctx_map: Dict[str, Dict[str, Any]] = {}
                for bkt in target_buckets:
                    ev = _evaluate_context_from_stats(
                        by_ctx.get(bkt, []),
                        n_global=summary["n_obs"],
                        hits_global=summary["hits"],
                        mean_p0_global=summary["mean_p_baseline"],
                        prior_strength=prior_strength,
                        ctx_strength=ctx_strength,
                        ucb_quantile=ucb_quantile,
                    )
                    ctx_map[bkt] = {
                        "n_obs": ev["n_obs"],
                        "hits": ev["hits"],
                        "mean_p_baseline": ev["mean_p_baseline"],
                        "p_0c_anchor": ev["p_0c_anchor"],
                        "prior_center": ev["prior_center"],
                        "posterior_mean": ev["posterior_mean"],
                        "ci90": ev["ci90"],
                        "ucb90_excess": ev["ucb_excess"],
                        "p_beat_market": ev["p_beat_market"],
                    }
                summary["contexts"] = ctx_map
            entities.append(summary)

        alerts = {
            "promote_candidates": [e["entity_id"] for e in entities if e["advisory_status"] in ("PROMOTE_RECOMMENDED", "STRONG_EVIDENCE")],
            "deprecate_candidates": [e["entity_id"] for e in entities if e["advisory_status"] == "DEPRECATE_RECOMMENDED"],
            "stale_reviews": [e["entity_id"] for e in entities if e["advisory_status"] == "STALE_REVIEW"],
            "stale_playbooks": stale_playbooks,
            "drift_watches": [e["entity_id"] for e in entities if e["advisory_status"] == "DRIFT_WATCH"],
            "drift_alerts": [e["entity_id"] for e in entities if e["advisory_status"] == "DRIFT_ALERT"],
        }

        scope_rows = matched_rows if (want is not None or filter_type is not None) else non_replay_rows
        return {
            "status": "ok",
            "algorithm": "Beta-MixtureEProcess-PageCUSUM",
            "ledger_path": str(lpath),
            "total_rows": len(non_replay_rows),
            "entity_count": len(entities),
            "context_filter": filter_ctx,
            "role_counts": cls._aggregate_roles(scope_rows),
            "context_counts": cls._aggregate_context_counts(scope_rows),
            "entities": entities,
            "alerts": alerts,
        }

    @classmethod
    def select_playbooks(
        cls,
        candidate_ids: List[str],
        context_bucket: Optional[str] = None,
        league: str = "",
        league_tier: str = "",
        ah_tier_and_refund: str = "",
        cutoff_time: Optional[str] = None,
        ledger_path: Optional[str] = None,
        mode: str = "bayes_ucb",
        seed_key: Optional[str] = None,
        ucb_quantile: float = DEFAULT_UCB_QUANTILE,
        prior_strength: float = DEFAULT_PRIOR_STRENGTH,
        ctx_strength: float = DEFAULT_CTX_STRENGTH,
        decay_gamma: float = DEFAULT_DECAY_GAMMA,
        min_ctx_exploit: int = 3,
        wiki_root: Optional[str] = None,
        as_of: Optional[str] = None,
        candidate_directions: Optional[Dict[str, str]] = None,
        market_probs: Optional[Any] = None,
        confidence: Optional[str] = None,
        high_conviction_eligible: Optional[bool] = None,
    ) -> dict:
        if not isinstance(candidate_ids, (list, tuple)):
            return {
                "status": "error",
                "error": {
                    "error_code": "INVALID_CANDIDATE_IDS",
                    "received": candidate_ids,
                    "message": "candidate_ids must be a list of playbook/feature/draft IDs.",
                },
            }
        if isinstance(min_ctx_exploit, bool) or not isinstance(min_ctx_exploit, int) or min_ctx_exploit < 1:
            return {
                "status": "error",
                "error": {
                    "error_code": "INVALID_MIN_CTX_EXPLOIT",
                    "received": min_ctx_exploit,
                    "message": f"min_ctx_exploit must be an integer >= 1, got {min_ctx_exploit!r}.",
                },
            }
        hp_err = cls._validate_positive_hyperparams(
            ucb_quantile=ucb_quantile, prior_strength=prior_strength,
            ctx_strength=ctx_strength, decay_gamma=decay_gamma,
        )
        if hp_err is not None:
            return {"status": "error", "error": hp_err}

        _, ctx_err = cls._validate_optional_context_bucket(context_bucket)
        if ctx_err is not None:
            return {"status": "error", "error": ctx_err}

        sel_mode = clean_str(mode or "bayes_ucb").lower()
        if sel_mode not in cls.VALID_SELECTION_MODES:
            return {
                "status": "error",
                "error": {
                    "error_code": "INVALID_SELECTION_MODE",
                    "received": mode,
                    "message": f"mode must be one of {cls.VALID_SELECTION_MODES}, got {mode!r}.",
                },
            }

        cutoff_dt = instant(cutoff_time)
        if cutoff_dt is None:
            return {
                "status": "error",
                "error": {
                    "error_code": "MISSING_OR_INVALID_CUTOFF",
                    "received": cutoff_time,
                    "message": "Provide valid ISO-8601 cutoff_time to enforce causal zero-leakage filtering.",
                },
            }

        dir_norm: Dict[str, str] = {}
        if candidate_directions is not None:
            if not isinstance(candidate_directions, dict):
                return {
                    "status": "error",
                    "error": {
                        "error_code": "INVALID_CANDIDATE_DIRECTIONS",
                        "received": candidate_directions,
                        "message": "candidate_directions must be a dict mapping candidate_id -> direction string.",
                    },
                }
            for k, v in candidate_directions.items():
                nk = cls.normalize_entity_id(k) or clean_str(k)
                if nk:
                    dv = re.sub(r"[（(][^）)]*[）)]$", "", clean_str(v)).strip()
                    dir_norm[nk] = dv

        market_favorite_prob: Optional[float] = None
        if market_probs is not None:
            norm_mp, mp_err = normalize_probs(market_probs, context="market_probs")
            if mp_err is not None or norm_mp is None:
                return {"status": "error", "error": mp_err}
            market_favorite_prob = max(norm_mp)

        lpath, l_err = cls.resolve_ledger_path(ledger_path)
        if l_err is not None:
            return {"status": "error", "error": l_err}
        assert lpath is not None

        all_rows, read_err = cls.load_ledger(lpath)
        if read_err is not None:
            return {"status": "error", "error": read_err}

        causal_rows = [r for r in cls._filter_causal_rows(all_rows, cutoff_dt)
                       if r.get("entity_type") not in ("engine", "portfolio")
                       and r.get("entity_id") not in cls.ENGINE_IDS + cls.PORTFOLIO_IDS]
        norm_bucket = normalize_context_bucket(
            context_bucket=context_bucket, league=league,
            league_tier=league_tier, ah_tier_and_refund=ah_tier_and_refund,
        )

        okf_map: Dict[str, Dict[str, Any]] = {}
        if isinstance(wiki_root, str) and wiki_root.strip():
            okf_as_of: Any = clean_str(as_of) or cutoff_dt
            okf_map = scan_wiki_metadata(wiki_root.strip(), as_of=okf_as_of)

        valid_ids: List[str] = []
        seen_ids = set()
        skipped: List[str] = []
        for raw_id in candidate_ids:
            nid = cls.normalize_entity_id(raw_id)
            if nid is None or nid in cls.ENGINE_IDS or nid in cls.PORTFOLIO_IDS:
                skipped.append(str(raw_id))
            elif nid not in seen_ids:
                seen_ids.add(nid)
                valid_ids.append(nid)

        active_ids: List[str] = []
        deprecated_redirects: Dict[str, Optional[str]] = {}
        for nid in valid_ids:
            om = okf_map.get(nid)
            if om is not None and om.get("status") == "deprecated":
                deprecated_redirects[nid] = om.get("superseded_by")
            else:
                active_ids.append(nid)

        sorted_active = sorted(active_ids)
        exploration_candidates: List[str] = []
        seed_digest = None
        allow_ts = (sel_mode == "contextual_ts" and clean_str(confidence).upper() == "LOW"
                    and high_conviction_eligible is False)
        by_eid = cls._group_by_entity_id(causal_rows, target_ids=set(active_ids))

        eval_map: Dict[str, Dict[str, Any]] = {}
        primary_feedback_map: Dict[str, Dict[str, Any]] = {}
        for eid in sorted_active:
            etype = cls.infer_entity_type(eid)
            erows = by_eid.get(eid, [])
            g_eval = cls.evaluate_entity(eid, etype, erows, prior_strength=prior_strength, decay_gamma=decay_gamma)
            ctx_rows = (
                [r for r in erows if clean_str(r.get("context_bucket")).lower() == norm_bucket]
                if norm_bucket in VALID_CONTEXT_BUCKETS
                else []
            )
            c_eval = _evaluate_context_from_stats(
                ctx_rows,
                n_global=g_eval["n_obs"],
                hits_global=g_eval["hits"],
                mean_p0_global=g_eval["mean_p_baseline"],
                prior_strength=prior_strength,
                ctx_strength=ctx_strength,
                ucb_quantile=ucb_quantile,
            )
            g_status = g_eval["advisory_status"]
            drift_weight = cls.drift_reliability(g_eval["cusum_drift_e"])
            p0_c = max(cls.P_MIN, float(c_eval["p_0c_anchor"]))
            # Market-anchored Fair-Odds ROI: (p - p0) / p0 (strictly 0 under market efficiency; rewards upset hits 2.5x-6x over low-odds favorites).
            raw_excess = (c_eval["posterior_mean"] - p0_c) / p0_c
            dec_excess = (
                (g_eval["decayed_posterior_mean"] - g_eval["mean_p_baseline"]) / max(cls.P_MIN, float(g_eval["mean_p_baseline"]))
                if g_eval["decayed_posterior_mean"] is not None and g_eval["mean_p_baseline"] is not None
                else 0.0
            )
            exploit_score = round(drift_weight * raw_excess + (1.0 - drift_weight) * min(raw_excess, dec_excess), 6)
            raw_ucb_excess = c_eval["ucb_excess"] / p0_c
            ucb_excess = round(raw_ucb_excess * drift_weight if raw_ucb_excess > 0.0 else raw_ucb_excess, 6)


            # Separate single-outcome 1X2 posterior vs double-chance observations
            single_rows = [r for r in erows if clean_str(r.get("direction")) in cls._SINGLE_1X2_DIRS]
            dc_rows = [r for r in erows if clean_str(r.get("direction")) in cls._DOUBLE_CHANCE_DIRS]
            single_ctx_rows = (
                [r for r in single_rows if clean_str(r.get("context_bucket")).lower() == norm_bucket]
                if norm_bucket in VALID_CONTEXT_BUCKETS
                else []
            )
            dc_ctx_rows = (
                [r for r in dc_rows if clean_str(r.get("context_bucket")).lower() == norm_bucket]
                if norm_bucket in VALID_CONTEXT_BUCKETS
                else []
            )
            g_single = cls.evaluate_entity(eid, etype, single_rows, prior_strength=prior_strength, decay_gamma=decay_gamma)
            c_single: Optional[Dict[str, Any]] = None
            if single_rows:
                c_single = _evaluate_context_from_stats(
                    single_ctx_rows,
                    n_global=g_single["n_obs"],
                    hits_global=g_single["hits"],
                    mean_p0_global=g_single["mean_p_baseline"],
                    prior_strength=prior_strength,
                    ctx_strength=ctx_strength,
                    ucb_quantile=ucb_quantile,
                )
                single_1x2_posterior: Dict[str, Any] = {
                    "n_global": g_single["n_obs"],
                    "hits_global": g_single["hits"],
                    "n_context": c_single["n_obs"],
                    "hits_context": c_single["hits"],
                    "p_0c_anchor": c_single["p_0c_anchor"],
                    "posterior_mean_c": c_single["posterior_mean"],
                    "p_beat_market": c_single["p_beat_market"],
                    "p_beat_market_global": g_single["p_beat_market"],
                    "e_pos": g_single["e_pos"],
                    "advisory_status": g_single["advisory_status"],
                }
            else:
                single_1x2_posterior = {
                    "n_global": 0,
                    "hits_global": 0,
                    "n_context": 0,
                    "hits_context": 0,
                    "p_0c_anchor": None,
                    "posterior_mean_c": None,
                    "p_beat_market": None,
                    "p_beat_market_global": None,
                    "e_pos": 1.0,
                    "advisory_status": g_single["advisory_status"],
                }

            cand_dir = dir_norm.get(eid, "")
            cand_is_dc = cand_dir in cls._DOUBLE_CHANCE_DIRS
            double_chance_only = bool(
                cand_is_dc
                or (len(single_ctx_rows) == 0 and len(dc_ctx_rows) > 0)
                or (len(single_rows) == 0 and len(dc_rows) > 0)
            )
            single_hot = bool(c_single is not None and c_single["n_obs"] >= min_ctx_exploit)
            beats_market_favorite = bool(
                not cand_is_dc
                and not double_chance_only
                and single_hot
                and market_favorite_prob is not None
                and c_single is not None
                and c_single["posterior_mean"] > market_favorite_prob
            )

            if (
                single_hot
                and not double_chance_only
                and not cand_is_dc
                and g_status == "HEALTHY"
                and g_single["advisory_status"] == "HEALTHY"
                and c_single is not None
                and c_single["p_beat_market"] >= 0.90
                and g_single["e_pos"] >= 5.0
                and beats_market_favorite
            ):
                feedback_strength = "strong"
            elif c_eval["n_obs"] >= min_ctx_exploit and g_status == "HEALTHY" and exploit_score > 0.0:
                feedback_strength = "moderate"
            else:
                feedback_strength = "cold_or_neutral"

            om = okf_map.get(eid)
            okf_status = om["status"] if om is not None else ("draft" if etype == "draft" else "stable")
            okf_trust_tier = om["trust_tier"] if om is not None else "unverified"
            okf_stale = bool(om["stale"]) if om is not None else False
            superseded_by = om.get("superseded_by") if om is not None else None
            gen_dt = parse_okf_timestamp(om.get("generated_at")) if om is not None else None
            okf_trust_rank = TRUST_TIER_RANK.get(okf_trust_tier, 2)
            okf_stale_rank = 1 if okf_stale else 0
            okf_gen_sort = -gen_dt.timestamp() if gen_dt is not None else float("inf")

            primary_feedback_map[eid] = {
                "okf_status": okf_status,
                "okf_trust_tier": okf_trust_tier,
                "okf_stale": okf_stale,
                "superseded_by": superseded_by,
                "single_1x2_posterior": single_1x2_posterior,
                "double_chance_only": double_chance_only,
                "beats_market_favorite": beats_market_favorite,
                "feedback_strength": feedback_strength,
            }

            eval_map[eid] = {
                "entity_id": eid,
                "entity_type": etype,
                "n_global": c_eval["n_global"],
                "n_context": c_eval["n_obs"],
                "p_0c_anchor": c_eval["p_0c_anchor"],
                "prior_center_c": c_eval["prior_center"],
                "posterior_mean_c": c_eval["posterior_mean"],
                "ucb_c": c_eval["ucb_c"],
                "ucb_excess": ucb_excess,
                "sampled_excess": ucb_excess,
                "_beta": (c_eval["a_c"], c_eval["b_c"]),
                "exploit_score": exploit_score,
                "cusum_drift_e": g_eval["cusum_drift_e"],
                "drift_weight": drift_weight,
                "advisory_status_global": g_status,
                "_tie_p_beat": float(g_eval["p_beat_market"] or 0.0),
                "_okf_status": okf_status,
                "_okf_trust_rank": okf_trust_rank,
                "_okf_stale_rank": okf_stale_rank,
                "_okf_gen_sort": okf_gen_sort,
            }

        drift_alert_ids = sorted(eid for eid in active_ids if eval_map[eid]["advisory_status_global"] == "DRIFT_ALERT")

        caller_rank = {eid: idx for idx, eid in enumerate(active_ids)}
        primary_seat: Optional[str] = None
        residual_seat: Optional[str] = None
        shadow_candidates: List[str] = []
        tie_break_primary = False
        tie_break_residual = False
        primary_soft_downweighted = False
        residual_soft_downweighted = False
        cold_bucket = True
        score_key = "sampled_excess" if allow_ts else "ucb_excess"
        eligible = []
        if eval_map:
            ordered_items = [eval_map[eid] for eid in active_ids]

            def _prefer(pool: List[Dict[str, Any]], pred: Any) -> List[Dict[str, Any]]:
                return [x for x in pool if pred(x)] or pool

            def _prefer_playable(pool: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
                return _prefer(
                    _prefer(pool, lambda x: x["entity_type"] != "draft" and x["_okf_status"] != "draft"),
                    lambda x: x["entity_type"] == "playbook",
                )

            eligible = [x for x in ordered_items if x["advisory_status_global"] not in ("DRIFT_WATCH", "DRIFT_ALERT")]
            drift_pool = [x for x in ordered_items if x["advisory_status_global"] in ("DRIFT_WATCH", "DRIFT_ALERT")]
            primary_pool = _prefer_playable(eligible)

            def _cold_tie_key(x: Dict[str, Any]) -> Tuple[int, int, int]:
                return (x["_okf_trust_rank"], x["_okf_stale_rank"], caller_rank[x["entity_id"]])

            def _warm_tie_key(x: Dict[str, Any]) -> Tuple[int, int, float, int]:
                gen_key = x["_okf_gen_sort"] if x["n_context"] >= min_ctx_exploit else 0.0
                return (x["_okf_trust_rank"], x["_okf_stale_rank"], gen_key, caller_rank[x["entity_id"]])

            def _select_best_with_tie(
                cand_pool: List[Dict[str, Any]],
                score_fn: Any,
                tie_key_fn: Any,
            ) -> Tuple[Dict[str, Any], bool]:
                best_raw = min(score_fn(x) for x in cand_pool)
                tied = [
                    x for x in cand_pool
                    if all(abs(a - b) <= 1e-9 for a, b in zip(score_fn(x), best_raw))
                ]
                chosen = min(tied, key=tie_key_fn)
                return chosen, len(tied) > 1

            def _p_score(x: Dict[str, Any]) -> Tuple[float, float, float]:
                return (-round(x["exploit_score"], 9), -round(x["drift_weight"], 9), -round(x["_tie_p_beat"], 9))

            def _r_score(x: Dict[str, Any]) -> Tuple[float, float, float]:
                return (-round(x[score_key], 9), -round(x["exploit_score"], 9), -round(x["drift_weight"], 9))

            def _warm_p_score(x: Dict[str, Any]) -> Tuple[float, float]:
                if x["n_context"] >= min_ctx_exploit:
                    return (-round(x["exploit_score"], 9), -round(x["_tie_p_beat"], 9))
                return (0.0, 0.0)

            cold_bucket = max((x["n_context"] for x in primary_pool), default=0) < min_ctx_exploit
            if primary_pool:
                if cold_bucket:
                    best_primary = min(primary_pool, key=_cold_tie_key)
                    tie_break_primary = sum(1 for x in primary_pool if _p_score(x) == _p_score(best_primary)) > 1
                else:
                    best_primary, tie_break_primary = _select_best_with_tie(primary_pool, _warm_p_score, _warm_tie_key)
                primary_seat = best_primary["entity_id"]
            elif drift_pool:
                soft_primary_pool = _prefer_playable(drift_pool)
                best_primary, tie_break_primary = _select_best_with_tie(soft_primary_pool, _p_score, _cold_tie_key)
                primary_seat = best_primary["entity_id"]
                primary_soft_downweighted = True

            res_tie_key = _cold_tie_key if cold_bucket else _warm_tie_key
            rem = [x for x in ordered_items if x["entity_id"] != primary_seat]
            healthy_rem = [x for x in eligible if x["entity_id"] != primary_seat]
            if healthy_rem:
                residual_candidates = _prefer_playable(healthy_rem)
            elif rem:
                residual_candidates = _prefer_playable(rem)
                residual_soft_downweighted = True
            else:
                residual_candidates = []
            if residual_candidates:
                if allow_ts:
                    exploration_candidates = sorted(x["entity_id"] for x in residual_candidates)
                    seed_input = f"ts-v2|{norm_bucket}|{cutoff_dt.isoformat()}|{','.join(sorted_active)}|{seed_key or ''}"
                    seed_digest = hashlib.sha256(seed_input.encode("utf-8")).hexdigest()
                    # A caller-order tie can change the primary. Shared challengers retain their draw.
                    for eid in exploration_candidates:
                        rng = random.Random(f"{seed_digest}|{eid}")
                        entry = eval_map[eid]
                        p0_e = max(cls.P_MIN, float(entry["p_0c_anchor"]))
                        raw_ts = (rng.betavariate(*entry["_beta"]) - p0_e) / p0_e
                        entry["sampled_excess"] = round(raw_ts * entry["drift_weight"] if raw_ts > 0.0 else raw_ts, 6)
                best_residual, tie_break_residual = _select_best_with_tie(residual_candidates, _r_score, res_tie_key)
                residual_seat = best_residual["entity_id"]

            shadow_items = [x for x in rem if x["entity_id"] != residual_seat]
            shadow_items.sort(key=lambda x: (_r_score(x), res_tie_key(x)))
            shadow_candidates = [x["entity_id"] for x in shadow_items]

        return {
            "status": "ok",
            "algorithm": "HierarchicalContextualBandit",
            "reward_metric": "fair_odds_roi",
            "drift_policy": "bayesian_soft_downweight",
            "mode": sel_mode,
            "context_bucket": norm_bucket,
            "cold_bucket": cold_bucket,
            "causal_rows": len(causal_rows),
            "exploration_triggered": bool(exploration_candidates) or (sel_mode == "bayes_ucb" and len(eligible) >= 3),
            "exploration_candidates": exploration_candidates,
            "sampling_version": "ts-v2" if exploration_candidates else None,
            "primary_seat": primary_seat,
            "residual_seat": residual_seat,
            "primary_soft_downweighted": primary_soft_downweighted,
            "residual_soft_downweighted": residual_soft_downweighted,
            "shadow_candidates": shadow_candidates,
            "tie_break_policy": "okf_then_caller_order" if okf_map else "caller_order",
            "tie_break_applied": {"primary": tie_break_primary, "residual": tie_break_residual},
            "seed_digest": seed_digest,
            "sampled_scores": {eid: eval_map[eid]["sampled_excess"] for eid in exploration_candidates},
            "drift_alert_ids": drift_alert_ids,
            "deprecated_redirects": deprecated_redirects,
            "primary_feedback": {eid: primary_feedback_map[eid] for eid in active_ids},
            "skipped": skipped,
            "candidates": [{k: v for k, v in eval_map[eid].items() if not k.startswith("_")} for eid in active_ids],
        }

    @classmethod
    def verify_ledger_file(cls, ledger_path: str, min_rows: int = 50) -> Tuple[bool, str]:
        p = pathlib.Path(ledger_path)
        rows, err = cls.load_ledger(p)
        if err is not None:
            return False, f"ERR {err}"
        if len(rows) < min_rows:
            return False, f"ERR row_count={len(rows)} < min_rows={min_rows}"
        seen_keys = set()
        prev_key: Optional[Tuple[str, str, str, str]] = None
        for idx, r in enumerate(rows):
            if _is_truthy_flag(r.get("known_answer_replay")):
                return False, f"ERR replay_row_in_ledger at row {idx}"
            mid, eid = clean_str(r.get("match_id")), clean_str(r.get("entity_id"))
            if not mid or not eid or (mid, eid) in seen_keys:
                return False, f"ERR duplicate_or_empty_key at row {idx}: {(mid, eid)!r}"
            seen_keys.add((mid, eid))
            if cls.normalize_entity_id(eid) != eid:
                return False, f"ERR non_canonical_entity_id at {mid}: {eid!r}"
            is_engine = eid in cls.ENGINE_IDS
            if (is_engine or eid in cls.PORTFOLIO_IDS or r.get("entity_type") in ("engine", "portfolio")) and r.get("entity_type") != cls.infer_entity_type(eid):
                return False, f"ERR entity_type_mismatch at {(mid, eid)}"
            if is_engine and cls._engine_error(r):
                return False, f"ERR invalid engine at {(mid, eid)}"
            if eid in cls.PORTFOLIO_IDS and cls._portfolio_error(eid, r):
                return False, f"ERR invalid portfolio at {(mid, eid)}"
            directionless = is_engine and r.get("direction") is None
            raw_hit = r.get("hit")
            if not directionless and (isinstance(raw_hit, bool) or raw_hit not in (0, 1)):
                return False, f"ERR invalid hit at {(mid, eid)}: {raw_hit!r}"
            pb = r.get("p_baseline")
            if not directionless and (not _is_strict_finite_number(pb) or float(pb) < cls.P_MIN - 1e-9 or float(pb) > cls.P_MAX + 1e-9):
                return False, f"ERR out_of_bounds p_baseline at {(mid, eid)}: {pb!r}"
            ko_dt, ct_dt = instant(r.get("kickoff_at")), instant(r.get("cutoff_time"))
            result = instant(r.get("result_available_at"))
            if r.get("result_available_at") is not None and (not result or not ko_dt or result < ko_dt):
                return False, f"ERR invalid result_available_at at {(mid, eid)}"
            if ko_dt is None or ct_dt is None or ct_dt >= ko_dt:
                return False, f"ERR invalid temporal gate at {(mid, eid)}"
            if "observation_role" in r and r["observation_role"] not in VALID_OBSERVATION_ROLES:
                return False, f"ERR invalid observation_role at {(mid, eid)}: {r['observation_role']!r}"
            key = cls.sort_key(r)
            if prev_key is not None and key < prev_key:
                return False, f"ERR unsorted ledger at {(mid, eid)}: {key} < {prev_key}"
            prev_key = key
        digest = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
        return True, f"BAYES_LEDGER_OK {len(rows)} sha256={digest}"

    @classmethod
    def records_for_card(cls, mid: str, card_sd: str, ko_dt: datetime, oc_dt: datetime, ident: dict,
                         dec: dict, ms: dict, norm_p: list, outcome: str, ca_picks: dict, score_pair: tuple,
                         *, result_available_at: Optional[str] = None) -> List[dict]:
        """Build the same frozen observations for daily settlement and historical reconstruction."""
        from .arbiter import settlement_decision
        from .tri_goals import parse_sporttery_total_goals

        fact = settlement_decision(mid, ms, ca_picks)
        receipt = fact["receipt"] if fact["status"] == "verified" else {}
        regime = ms.get("regime") if isinstance(ms.get("regime"), dict) else {}
        ws = ms.get("wiki_scan") if isinstance(ms.get("wiki_scan"), dict) else {}
        td = dec.get("three_dimensions") if isinstance(dec.get("three_dimensions"), dict) else {}
        base = dict(match_id=mid, sales_date=card_sd, kickoff_at=ko_dt.astimezone(BJ_TZ).isoformat(),
                    cutoff_time=oc_dt.astimezone(BJ_TZ).isoformat(), result_available_at=result_available_at,
                    source_card=f"data/{card_sd}/cards/{mid}.yaml", observation_role="primary",
                    league=ident.get("league"), league_tier=regime.get("league_tier"),
                    ah_tier_and_refund=enrich_ah_regime(clean_str(regime.get("ah_tier_and_refund")),
                                                        clean_str(td.get("margin"))),
                    context_bucket=ws.get("context_bucket"), settlement_status=fact["status"])
        base.update(outcome=outcome)
        if ms.get('_result_source'):
            base['result_source'] = ms['_result_source']
        if receipt:
            base.update({k: receipt.get(k) for k in ("strategy_version", "input_sha256", "result_sha256",
                                                    "market_probs", "market_top1", "fused_probs",
                                                    "flipped_from_market", "primary_source", "high_conviction_eligible")})
            base["recommended_primary"] = fact["primary"]
            norm_p, error = normalize_probs(receipt.get("market_probs"))
            if error or norm_p is None:
                raise ValueError(f"Invalid verified market for {mid}")
        if not base.get("market_top1") and isinstance(norm_p, list) and len(norm_p) == 3:
            mx = max(norm_p)
            if norm_p.count(mx) == 1:
                base["market_top1"] = ("H", "D", "A")[norm_p.index(mx)]

        records: Dict[str, dict] = {}

        def add(eid: str, direction: Optional[str], role: str = "primary", **metadata: Any) -> None:
            row = dict(base, entity_id=eid, entity_type=cls.infer_entity_type(eid), direction=direction,
                       observation_role=role, p_baseline=None, hit=None)
            if direction in cls._DIR_1X2_MAP:
                indices, wins = cls._DIR_1X2_MAP[direction]
                row.update(p_baseline=clamp_prob(sum(norm_p[i] for i in indices), cls.P_MIN, cls.P_MAX),
                           hit=int(outcome in wins))
            elif eid not in cls.ENGINE_IDS:
                return
            row.update(metadata)
            records[eid] = row

        primary = fact.get("primary")
        if primary in ("H", "D", "A") and fact["status"] in ("verified", "legacy_unverified"):
            label = {"H": "主胜", "D": "平", "A": "客胜"}[primary]
            add("portfolio:1x2_primary", label)
            if receipt.get("high_conviction_eligible") is True:
                add("portfolio:high_conviction_primary", label)
            m_top1 = clean_str(receipt.get("market_top1"))
            if receipt and m_top1 in ("H", "D", "A") and outcome != m_top1:
                add("portfolio:nonfav_1x2_primary", label)

        for items, shadow in ((ms.get("wiki_hits"), False), (ws.get("shadow_candidates"), True)):
            for item in items or []:
                if not isinstance(item, dict):
                    continue
                eid = cls.normalize_entity_id(item.get("page"))
                role = "shadow" if shadow else clean_str(item.get("role")).lower()
                if (eid and eid.startswith(("playbooks/", "H")) and eid not in records
                        and role in (("shadow",) if shadow else ("primary", "residual"))):
                    add(eid, re.sub(r"[（(][^）)]*[）)]$", "", clean_str(item.get("direction"))).strip(), role)

        if receipt:
            for item in receipt["inputs"].get("playbooks", []):
                eid = cls.normalize_entity_id(item.get("entity_id"))
                if not eid or not eid.startswith("playbooks/"):
                    continue
                role = records.get(eid, {}).get("observation_role", "shadow")
                add(eid, item.get("direction"), role, context_bucket=item.get("context_bucket"),
                    playbook_version=item.get("version"), evidence_ref=item.get("evidence_ref"),
                    applicable=item.get("applicable"), falsified=item.get("falsified"))
            for eid in cls.ENGINE_IDS:
                layer = receipt["layers"][eid.split(":")[1]]
                fields = {k: layer.get(k) for k in cls.ENGINE_FLAGS + ("candidate_top1", "without_primary")}
                add(eid, fields["candidate_top1"], **fields)

        goals = parse_sporttery_total_goals(clean_str(ca_picks.get("total_goals")))
        tri_goals = dec.get("tri_goals")
        baseline = tri_goals.get("market_baseline_prob") if isinstance(tri_goals, dict) else None
        if goals and cls.clamp_baseline(baseline)[1] is None:
            a, b, label = goals
            records["portfolio:sporttery_goals"] = dict(base, entity_id="portfolio:sporttery_goals",
                entity_type="portfolio", direction=label, p_baseline=baseline, hit=int(min(sum(score_pair), 7) in (a, b)))
        return list(records.values())

    @classmethod
    def bootstrap_from_repo(cls, repo_root: str, output_path: str) -> Tuple[int, str]:
        """Rebuild without inferring a historical availability clock from the kickoff or score."""
        out_p = pathlib.Path(output_path)
        historical, error = cls.load_ledger(out_p)
        if error:
            raise RuntimeError(f"Cannot recover original Bayesian availability clocks: {error}")
        clocks = first_result_times(historical)
        records = []
        for card in iter_settled_prematch_cards(repo_root, include_goals=True):
            records.extend(cls.records_for_card(*card, result_available_at=clocks.get(card[0])))
        rows, skipped, _ = cls._validate_records(records, [])
        if skipped:
            raise ValueError(f"Rejected Bayesian bootstrap records: {skipped[:3]}")
        rows.sort(key=cls.sort_key)
        cls.atomic_write_ledger(out_p, rows)
        ok, msg = cls.verify_ledger_file(str(out_p), min_rows=0)
        if not ok:
            raise RuntimeError(f"Bayesian bootstrap failed verification: {msg}")
        return len(rows), msg


def select_playbooks(*args: Any, **kwargs: Any) -> dict:
    """Module-level convenience alias delegating to BayesianTrackerEngine.select_playbooks."""
    return BayesianTrackerEngine.select_playbooks(*args, **kwargs)
