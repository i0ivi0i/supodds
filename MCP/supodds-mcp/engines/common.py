"""Shared pure-stdlib constants, math primitives, validation, card iterator, and atomic JSONL helpers."""

from __future__ import annotations

import json
import math
import os
import pathlib
import re
import tempfile
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

CLASSES: Tuple[str, str, str] = ("H", "D", "A")
BJ_TZ = timezone(timedelta(hours=8))
HISTORY_EMBARGO = timedelta(hours=3)
# Last pre-migration sealed batch. A new document cannot opt into the legacy path.
LAST_LEGACY_BATCH = '2026-12-09'
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_TS_RE = re.compile(
    r"(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2})(?::(\d{2}))?(?:\.\d+)?)?(Z|[+-]\d{2}:?\d{2})?"
)


def clean_str(val: Any) -> str:
    """Safely normalize optional string values without turning None into 'None'."""
    return "" if val is None else str(val).strip()


def is_valid_sales_date(value: Any) -> bool:
    """Return True if value parses to a strict YYYY-MM-DD sales date string."""
    s = str(value or "").strip()
    return bool(s and _DATE_RE.match(s))


def _is_truthy_flag(val: Any) -> bool:
    """Return True if val is boolean True or a truthy replay string ('true', '1', 'yes')."""
    if val is True:
        return True
    if isinstance(val, str) and val.strip().lower() in ("true", "1", "yes"):
        return True
    return False


def _is_strict_finite_number(val: Any) -> bool:
    """Return True only for finite real numbers (explicitly rejecting bool, NaN, inf)."""
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val))


def clamp_prob(p: float, p_min: float = 0.02, p_max: float = 0.98) -> float:
    """Clamp probability cleanly within [p_min, p_max]."""
    return max(p_min, min(p_max, float(p)))


def logit(p: float, p_min: float = 0.02, p_max: float = 0.98) -> float:
    """Log-odds transform after clamping away from 0/1 singularities."""
    pc = clamp_prob(p, p_min=p_min, p_max=p_max)
    return math.log(pc / (1.0 - pc))


def sigmoid(x: float) -> float:
    """Numerically stable logistic sigmoid."""
    if x >= 0.0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _betacf(a: float, b: float, x: float) -> float:
    """Modified Lentz continued fraction for incomplete beta I_x(a, b)."""
    maxit = 200
    eps = 3.0e-12
    fpmin = 1.0e-30
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, maxit + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def regularized_incomplete_beta(
    x: float,
    a: float,
    b: float,
    _log_beta: Optional[float] = None,
) -> float:
    """Evaluate regularized incomplete beta I_x(a, b) = P(Beta(a, b) <= x) using pure stdlib."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    log_beta = _log_beta if _log_beta is not None else (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b))
    bt = math.exp(log_beta + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return max(0.0, min(1.0, bt * _betacf(a, b, x) / a))
    return max(0.0, min(1.0, 1.0 - bt * _betacf(b, a, 1.0 - x) / b))


def beta_ppf(q: float, a: float, b: float, iters: int = 60) -> float:
    """Invert regularized incomplete beta I_x(a, b) = q via monotonic bisection."""
    if q <= 0.0:
        return 0.0
    if q >= 1.0:
        return 1.0
    log_beta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    lo, hi = 0.0, 1.0
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if regularized_incomplete_beta(mid, a, b, _log_beta=log_beta) < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def parse_timestamp(value: Any) -> Optional[datetime]:
    """Extract the first timestamp from a string, defaulting missing tz to +08:00, and return UTC datetime."""
    if not value:
        return None
    match = _TS_RE.search(str(value).strip())
    return _timestamp_from_match(match) if match else None


def _timestamp_from_match(match) -> Optional[datetime]:
    tz_part = match.group(4)
    if tz_part and tz_part != 'Z' and int(tz_part[-2:]) >= 60:
        return None
    try:
        base = datetime.fromisoformat(match.group().replace('Z', '+00:00'))
        return base.replace(tzinfo=base.tzinfo or BJ_TZ).astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return None


def instant(value: Any) -> Optional[datetime]:
    """A verified clock needs an actual time. Never infer midnight from a sales date."""
    text = clean_str(value)
    match = _TS_RE.fullmatch(text)
    return _timestamp_from_match(match) if match and match.group(2) else None


def first_result_rows(*ledgers, identity=None) -> Dict[str, dict]:
    """Keep the earliest instant and its evidence together when reusing a frozen result."""
    first = {}
    for rows in ledgers:
        for row in rows:
            if not isinstance(row, dict) or _is_truthy_flag(row.get('known_answer_replay')):
                continue
            if identity is not None and (
                    not clean_str(row.get('result_source'))
                    or row.get('match_id') != identity.get('match_id')
                    or row.get('sales_date') != identity.get('sales_date')
                    or row.get('outcome') != identity.get('outcome')
                    or row.get('strategy_version') != identity.get('strategy_version')
                    or instant(row.get('kickoff_at')) != instant(identity.get('kickoff_at'))
                    or instant(row.get('evidence_cutoff_at',row.get('cutoff_time'))) != instant(identity.get('cutoff_time'))
                    or ('evidence_cutoff_at' in row and 'cutoff_time' in row
                        and instant(row['evidence_cutoff_at']) != instant(row['cutoff_time']))
                    or any(row.get(k) and row[k] != identity.get(k) for k in ('input_sha256','result_sha256'))):
                continue
            mid = clean_str(row.get('match_id'))
            kickoff = instant(row.get('kickoff_at'))
            seen = instant(row.get('result_available_at'))
            if mid and kickoff and seen and kickoff <= seen and (mid not in first or seen < first[mid][0]):
                first[mid] = seen, row
    return {mid: row for mid, (_, row) in first.items()}


def first_result_observations(rows, *, identity) -> Dict[str, dict]:
    return {mid: dict(result_available_at=row['result_available_at'], result_source=row['result_source'])
            for mid, row in first_result_rows(rows, identity=identity).items()}


def first_result_times(*ledgers, identity=None) -> Dict[str, str]:
    """Legacy clocks also enforce the write floor on records predating result provenance."""
    return {mid: row['result_available_at'] for mid, row in first_result_rows(*ledgers, identity=identity).items()}


def apply_result_floor(row, result, prior):
    """An older ledger may constrain the clock without proving the source for this identity."""
    if prior and result and result < instant(prior['result_available_at']):
        row['result_available_at'] = prior['result_available_at']
        row.pop('result_source', None)
        row.update(first_result_observations([prior], identity=row).get(row['match_id'], {}))


def history_visible(row: Dict[str, Any], cutoff_dt: datetime) -> bool:
    """Shared train/calibration/posterior embargo. The result must itself be observable."""
    if not cutoff_dt or cutoff_dt.tzinfo is None or _is_truthy_flag(row.get('known_answer_replay')):
        return False
    cutoff = instant(row.get('evidence_cutoff_at', row.get('cutoff_time')))
    if 'evidence_cutoff_at' in row and 'cutoff_time' in row and cutoff != instant(row['cutoff_time']):
        return False
    kickoff = instant(row.get('kickoff_at'))
    result = instant(row.get('result_available_at'))
    return bool(cutoff and kickoff and result and cutoff < kickoff <= result <= cutoff_dt - HISTORY_EMBARGO)


def normalize_probs(probs: Any, context: str = "probs") -> Tuple[Optional[List[float]], Optional[dict]]:
    """Validate 3-class probabilities (list/tuple or H/D/A or home/draw/away dict; 0..1 or 0..100%) and normalize to sum 1.0."""
    seq: Any = probs
    if isinstance(probs, dict):
        lowered = {str(k).strip().lower(): v for k, v in probs.items()}
        if len(lowered) == len(probs) and set(lowered.keys()) == {"h", "d", "a"}:
            seq = [lowered["h"], lowered["d"], lowered["a"]]
        elif len(lowered) == len(probs) and set(lowered.keys()) == {"home", "draw", "away"}:
            seq = [lowered["home"], lowered["draw"], lowered["away"]]
        else:
            return None, {
                "error_code": "INVALID_PROBS_DICT",
                "field": context,
                "received": probs,
                "message": f"{context} dict must have exact keys {{'H','D','A'}} or {{'home','draw','away'}}, got {sorted(str(k) for k in probs.keys())!r}.",
            }
    elif not isinstance(probs, (list, tuple)) or len(probs) != 3:
        return None, {
            "error_code": "INVALID_PROBS_LENGTH",
            "field": context,
            "received": probs,
            "message": f"{context} must be a 3-element list [p_home, p_draw, p_away] (or {{'H','D','A'}}/{{'home','draw','away'}} dict), got {probs!r}.",
        }
    vals: List[float] = []
    for idx, raw in enumerate(seq):
        try:
            fval = float(raw)
        except (TypeError, ValueError):
            return None, {
                "error_code": "NON_NUMERIC_PROB",
                "field": f"{context}[{idx}]",
                "received": raw,
                "message": f"{context}[{idx}] must be numeric, got {raw!r}.",
            }
        if not math.isfinite(fval) or fval <= 0.0:
            return None, {
                "error_code": "PROB_OUT_OF_RANGE",
                "field": f"{context}[{idx}]",
                "received": fval,
                "message": f"{context}[{idx}] must be strictly positive, got {fval}.",
            }
        vals.append(fval)
    total = sum(vals)
    if total > 2.0:
        vals = [v / 100.0 for v in vals]
        total = sum(vals)
    if total < 0.85 or total > 1.15:
        return None, {
            "error_code": "PROBS_SUM_OUT_OF_RANGE",
            "field": context,
            "received": vals,
            "message": f"Normalized sum of {context} ({total:.4f}) is outside [0.85, 1.15].",
        }
    return [v / total for v in vals], None


def resolve_ledger_path(
    ledger_path: Optional[str],
    env_var: str,
    default_rel: str,
) -> Tuple[Optional[pathlib.Path], Optional[dict]]:
    """Resolve an absolute JSONL ledger path, allowing env_var fallback."""
    env_path = os.environ.get(env_var, "").strip()
    raw = (ledger_path or "").strip()
    if not raw:
        if not env_path:
            return None, {
                "error_code": "INVALID_LEDGER_PATH",
                "message": f"ledger_path is required when {env_var} is unset. Pass an absolute path to {default_rel}.",
            }
        p = pathlib.Path(env_path)
        if not p.is_absolute():
            return None, {
                "error_code": "INVALID_LEDGER_PATH",
                "message": f"{env_var} must be an absolute path, got {env_path!r}.",
            }
        return p, None
    p = pathlib.Path(raw)
    if not p.is_absolute():
        if env_path and pathlib.Path(env_path).is_absolute():
            return pathlib.Path(env_path), None
        return None, {
            "error_code": "INVALID_LEDGER_PATH",
            "received": raw,
            "message": f"ledger_path must be an absolute path (got relative {raw!r}) when {env_var} is unset.",
        }
    return p, None


def load_ledger(path: pathlib.Path) -> Tuple[List[Dict[str, Any]], Optional[dict]]:
    """Load JSONL ledger (tolerating leading UTF-8 BOM); return empty list if file does not exist yet."""
    rows: List[Dict[str, Any]] = []
    try:
        with path.open("r", encoding="utf-8-sig") as fh:
            for lineno, line in enumerate(fh, 1):
                s = line.strip()
                if not s:
                    continue
                try:
                    obj = json.loads(s)
                except json.JSONDecodeError as exc:
                    return [], {
                        "error_code": "MALFORMED_LEDGER_LINE",
                        "line": lineno,
                        "message": f"Invalid JSON at {path}:{lineno}: {exc}",
                    }
                if isinstance(obj, dict):
                    rows.append(obj)
    except FileNotFoundError:
        return [], None
    except OSError as exc:
        return [], {"error_code": "LEDGER_READ_ERROR", "message": str(exc)}
    return rows, None


def atomic_write_ledger(path: pathlib.Path, rows: List[Dict[str, Any]], prefix: str = ".ledger_") -> None:
    """Atomically persist JSONL rows via same-directory temp file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=prefix, suffix=".jsonl.tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def deliveries(text):
    """Read actual third-column picks and the inline pointer in that same eight-column row."""
    found, seen_pub, seen_sec, active, sec_idx = {}, {}, {}, False, 0
    published_at = None
    stamp_re = re.compile(r'<!-- published_at=(\S+(?:Z|[+-]\d\d:\d\d)) -->')
    for line in text.splitlines():
        if line.startswith('## '):
            active = line.startswith('## 推荐')
            published_at = None
            if active:
                sec_idx += 1
        if active and line.startswith('<!-- published_at='):
            stamp = stamp_re.fullmatch(line.strip())
            published_at = stamp[1] if stamp and instant(stamp[1]) else None
            continue
        if not active or not line.startswith('|'):
            continue
        cells = line.strip().strip('|').split('|')
        if len(cells) != 8:
            continue
        row_stamp = stamp_re.search(line)
        row_pub = row_stamp[1] if row_stamp and instant(row_stamp[1]) else None
        eff_pub = row_pub or published_at
        cell2 = stamp_re.sub('', cells[2]).replace('**', '')
        pointer = re.fullmatch(r'\s*([胜平负])\s*/\s*([胜平负])\s*<!-- primary:(\d{7}) ([^\s|<>]+) ([a-f0-9]{64}) -->\s*',
                               cell2)
        if not pointer:
            continue
        first, second, mid, call, sha = pointer.groups()
        if first == second:
            found.pop(mid, None)
            seen_sec[mid] = sec_idx
            seen_pub[mid] = None
            continue
        if mid in seen_sec:
            prev_pub = seen_pub.get(mid)
            if (seen_sec[mid] != sec_idx and eff_pub and prev_pub
                    and instant(eff_pub) > instant(prev_pub)):
                found[mid] = dict(primary=first, secondary=second, call_id=call, result_sha256=sha, published_at=eff_pub)
                seen_sec[mid] = sec_idx
                seen_pub[mid] = eff_pub
            else:
                found.pop(mid, None)
                seen_pub[mid] = None
        else:
            found[mid] = dict(primary=first, secondary=second, call_id=call, result_sha256=sha)
            if eff_pub:
                found[mid]['published_at'] = eff_pub
            seen_sec[mid] = sec_idx
            seen_pub[mid] = eff_pub
    return found


def settlement_context(doc, mid, sales_date, published):
    """Attach only independent delivery evidence. Never trust a card's own delivery claim."""
    ms = dict(doc['announce']['memory_summary'])
    ms.pop('primary_delivery', None)
    ms['_require_arbiter'] = sales_date > LAST_LEGACY_BATCH or mid in published
    wr = doc.get('worker_receipt') or {}
    tc = (ms.get('data_ref') or {}).get('task_completion') or {}
    if (wr.get('state') == tc.get('status') == 'completed' and str(wr.get('matchId')) == mid
            and wr.get('db_sha256') == ms['data_ref'].get('db_sha256') and mid in published):
        ms['primary_delivery'] = published[mid]
    return ms


def _finished_evidence(day_dir):
    """Read explicit full-time evidence only. Kickoff, half-time and tip columns never supply labels."""
    scores, published, sources = {}, {}, {}
    for name in ('meta.md', 'journal.md'):
        path = day_dir / name
        if not path.is_file():
            continue
        text = path.read_text(encoding='utf-8-sig')
        if name == 'meta.md':
            published = deliveries(text)
        for line in text.splitlines():
            if not (line.startswith('|') or '[SCORE-PROVENANCE-GATE]' in line):
                continue
            mid = re.search(r'\b(\d{7})\b', line)
            score = re.search(r'(?:full_time=|完场\s*[（(]?\s*)(\d{1,2})\s*:\s*(\d{1,2})(?!\d)', line)
            if mid and score:
                key, value = mid[1], tuple(map(int, score.groups()))
                if scores.setdefault(key, value) != value:
                    raise ValueError(f'Conflicting final scores for {key}')
                sources.setdefault(key,f'data/{day_dir.name}/{name}#{key}')
    return scores, published, sources


def finished_scores(day_dir):
    scores, published, _ = _finished_evidence(day_dir)
    return scores, published


def iter_settled_prematch_cards(repo_root: str, sales_date: Optional[str] = None, include_goals: bool = False):
    """Yield validated settled prematch card tuples shared by ConformalEngine, BayesianTrackerEngine, and sync_day_ledgers."""
    try:
        import yaml  # Lazy import so online MCP stays 100% stdlib
    except ImportError as exc:
        raise RuntimeError(
            "PyYAML is required for card-based ledger sync/bootstrap (install with `pip install 'supodds-mcp[bootstrap]'`)."
        ) from exc

    root = pathlib.Path(repo_root)
    data_dir = root / "data"
    seen_ids = set()

    if sales_date is not None:
        target_dir = data_dir / sales_date
        day_dirs = [target_dir] if target_dir.is_dir() and _DATE_RE.match(sales_date) else []
    else:
        day_dirs = sorted(p for p in data_dir.iterdir() if p.is_dir() and _DATE_RE.match(p.name)) if data_dir.is_dir() else []

    for day_dir in day_dirs:
        cards_dir = day_dir / "cards"
        if not cards_dir.is_dir():
            continue
        sales_date = day_dir.name
        scores_map, published, result_sources = _finished_evidence(day_dir)

        for card_path in sorted(cards_dir.glob("*.yaml")):
            mid = card_path.stem
            if mid in seen_ids or mid not in scores_map:
                continue
            doc = yaml.safe_load(card_path.read_text(encoding="utf-8-sig", errors="replace"))
            if not isinstance(doc, dict):
                continue
            ann = doc.get("announce") or {}
            ca = ann.get("comprehensive_assessment") or {}
            if not isinstance(ann.get('memory_summary'), dict):
                continue
            ms = settlement_context(doc, mid, sales_date, published)
            ms['_result_source'] = result_sources[mid]
            ident = ms.get("identity") or {}
            dref = ms.get("data_ref") or {}
            dec = ms.get("decision") or {}
            res = dref.get("research") or {}

            if (
                _is_truthy_flag(doc.get("known_answer_replay"))
                or _is_truthy_flag(ms.get("known_answer_replay"))
                or _is_truthy_flag(dref.get("known_answer_replay"))
            ):
                continue
            phase = str(res.get("analysis_phase", "prematch")).strip().lower()
            if phase not in ("", "prematch"):
                continue

            if str(ident.get('matchId', mid)) != mid:
                continue
            ko_dt = instant(ident.get('kickoffTime'))
            oc_dt = instant(dref.get('odds_cutoff'))
            if ko_dt is None or oc_dt is None or oc_dt >= ko_dt:
                continue

            probs_raw: Optional[List[float]] = None
            p_block = dec.get("probabilities")
            if isinstance(p_block, dict) and all(k in p_block for k in ("home", "draw", "away")):
                probs_raw = [p_block["home"], p_block["draw"], p_block["away"]]
            else:
                oo_str = str(ca.get("oo_epc_probabilities", ""))
                m_oo = re.search(r"胜\s*([0-9.]+)%\s*/\s*平\s*([0-9.]+)%\s*/\s*负\s*([0-9.]+)%", oo_str)
                if m_oo:
                    probs_raw = [float(m_oo.group(1)), float(m_oo.group(2)), float(m_oo.group(3))]
            if probs_raw is None:
                continue
            norm_p, p_err = normalize_probs(probs_raw, context=mid)
            if p_err is not None or norm_p is None:
                continue

            hg, ag = scores_map[mid]
            outcome = "H" if hg > ag else ("D" if hg == ag else "A")
            seen_ids.add(mid)
            if include_goals:
                ca_picks = ca.get("picks") if isinstance(ca.get("picks"), dict) else {}
                yield mid, sales_date, ko_dt, oc_dt, ident, dec, ms, norm_p, outcome, ca_picks, (hg, ag)
            else:
                yield mid, sales_date, ko_dt, oc_dt, ident, dec, ms, norm_p, outcome
