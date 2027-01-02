#!/usr/bin/env python3
"""Deterministic Stage-2 card packer and read-only pre-seal validator (zero .db reads)."""

from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

try:
    import yaml
except ImportError as exc:
    sys.stderr.write(
        "Missing PyYAML. Run with py -3.13 (or install PyYAML into active interpreter).\n"
    )
    raise SystemExit(2) from exc

# Load the same offline verifier as settlement, even when --repo-root points to isolated data.
_ENGINE_ROOT = str(pathlib.Path(__file__).resolve().parents[3] / "MCP" / "supodds-mcp")
if _ENGINE_ROOT not in sys.path:
    sys.path.insert(0, _ENGINE_ROOT)
from engines import arbiter

BJ_TZ = timezone(timedelta(hours=8))
VALID_1X2 = frozenset({"胜", "平", "负"})
VALID_CONFIDENCE = frozenset({"高", "中", "低"})
VALID_PHASES = frozenset({"prematch", "live"})
VALID_BANDIT_MODES = frozenset({"bayes_ucb", "contextual_ts"})
VALID_ADVISORY_MODES = frozenset({"", "not_required", "advisory_lookup"})
VALID_PRIMARY_FEEDBACK_APPLIED = frozenset({
    "none",
    "reinforced",
    "reversed_to_va_bayesian",
    "reversed_to_residual",
    "conflict_capped",
})
VALID_CLASS_CODES = frozenset({"H", "D", "A"})
_CLASSES_ORDERED: Tuple[str, str, str] = ("H", "D", "A")
_CLASS_TO_CN: Dict[str, str] = {"H": "胜", "D": "平", "A": "负"}
VALID_1X2_SHADOW_DIRS = frozenset({"主胜", "平", "客胜", "主不败", "客不败"})
LEAGUE_TIERS = ("top5", "continental_cup", "national_team", "other_domestic")
AH_TIERS = ("even_shallow", "mid", "deep")
VALID_CONTEXT_BUCKETS = frozenset(f"{lt}:{at}" for lt in LEAGUE_TIERS for at in AH_TIERS)
CANONICAL_SEVEN_TABLES = (
    "球队基本情况",
    "欧指",
    "欧指变盘",
    "亚盘",
    "亚盘变盘",
    "大小球",
    "大小球变盘",
)
STEP_NAMES = {
    1: "亚盘",
    2: "欧指",
    3: "大小球",
    4: "泊松",
    5: "基本面",
    6: "伤停",
    7: "合理性",
    8: "变动",
    9: "关键点",
    10: "风险",
}
STEP4_CANONICAL = {
    "step": 4,
    "name": "泊松",
    "answer": "不做泊松",
    "evidence": "用户决策：暂停泊松，容易被庄家反向利用",
}
FINAL_ANSWER_MAX_BYTES = 2048
RECEIPT_MAX_BYTES = 3072
CARD_ADVISORY_MAX_BYTES = 18432

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_ISO_TZ_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2})(?::(\d{2})(?:\.\d+)?)?(Z|[+-]\d{2}:?\d{2})$"
)
_TS_OPT_TZ_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2})(?::(\d{2})(?:\.\d+)?)?)?(Z|[+-]\d{2}:?\d{2})?$"
)
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_MOJIBAKE_Q_RE = re.compile(r"\?{2,}|\ufffd")
_PLACEHOLDER_RE = re.compile(r"^\s*(?:\.\.\.|…+|TBD|TODO|占位)\s*$", flags=re.IGNORECASE)
_SPORTTERY_AH_RE = re.compile(r"[\[\(（【]\s*([+-]\s*\d+)\s*[\]\)）】]\s*(让胜|让平|让负)")
_SPORTTERY_GOAL_LINE_EMPTY_STATES = frozenset({"[未开盘]", "[待同步]"})
_VALID_GOAL_LINE_RE = re.compile(r"^[+-][1-9]\d*$")
_GOAL_BUCKET_TOKEN_RE = re.compile(r"(7\+|7\s*球\s*\+|[0-6])(?:\s*球)?")


def _parse_sporttery_total_goals(raw_text: str) -> Optional[Tuple[int, int, str]]:
    """Parse exactly 2 distinct adjacent Sporttery total-goal buckets from {0..6, 7+}."""
    raw = _clean_str(raw_text)
    if not raw:
        return None
    tokens = _GOAL_BUCKET_TOKEN_RE.findall(raw)
    if len(tokens) != 2:
        return None
    vals: List[int] = []
    for tok in tokens:
        t = tok.replace(" ", "")
        vals.append(7 if t.startswith("7") else int(t))
    a, b = vals[0], vals[1]
    if not (0 <= a < b <= 7 and b == a + 1):
        return None
    b_lbl = "7+" if b == 7 else str(b)
    return a, b, f"{a}球 / {b_lbl}球"


def _check_sporttery_total_goals_ah_support(ah_text: str, tg_a: int, tg_b: int) -> Optional[str]:
    """Pure integer support-set theorem (T >= |D|): reject picks.total_goals impossible under Sporttery picks.ah."""
    m_sp = _SPORTTERY_AH_RE.search(_clean_str(ah_text))
    if not m_sp:
        return None
    hcap = int(m_sp.group(1).replace(" ", ""))
    sp = m_sp.group(2)
    min_t = 0
    if (hcap <= -1 and sp == "让胜") or (hcap >= 1 and sp == "让负"):
        min_t = abs(hcap) + 1
    elif hcap != 0 and sp == "让平":
        min_t = abs(hcap)
    else:
        return None
    # Bucket 7 represents >=7 goals; for adjacent (a, b) with b == a + 1, parity T == |D| (mod 2) is always
    # satisfiable once max_bucket >= min_t (if b == 7, unbounded >=7 always satisfies both parities).
    max_t = 99 if tg_b == 7 else tg_b
    if max_t < min_t:
        return f"picks.ah ({ah_text}) mathematically requires total goals T >= {min_t}, which is impossible under picks.total_goals ({tg_a}球 / {'7+' if tg_b == 7 else tg_b}球)."
    return None
_TOP5_LEAGUE_RE = re.compile(
    r"^(?:五大联赛|英超|西甲|德甲|意甲|法甲|西班牙甲|英格兰超|德国甲|意大利甲|法国甲)(?:[\s\(\[（A-Za-z0-9]|$)"
    r"|\b(?:english )?premier league\b|\bla liga\b|\bbundesliga\b|\bligue 1\b|\bitalian serie a\b",
    flags=re.IGNORECASE,
)
_CUP_LEAGUE_KEYS = (
    "洲际", "欧冠", "欧罗巴", "欧联", "欧协", "欧会杯", "亚冠",
    "解放者", "南美杯", "世俱杯", "europa", "champions", "conference", "libertadores",
)
_NAT_LEAGUE_KEYS = (
    "国家队", "欧国联", "世界杯", "欧洲杯", "美洲杯", "亚洲杯", "非洲杯",
    "世预赛", "欧预赛", "亚预赛", "南美预", "友谊赛", "国际赛",
    "nations league", "world cup",
)
_CHINESE_LINES: List[Tuple[str, float]] = [
    ("三球半", 3.5), ("三球", 3.0),
    ("两球半/三球", 2.75), ("两球/两球半", 2.25), ("两球半", 2.5), ("两球", 2.0),
    ("球半/两球", 1.75), ("一球半/两球", 1.75), ("一球/球半", 1.25), ("球半", 1.5),
    ("一球半", 1.5), ("半球/一球", 0.75), ("半/一", 0.75), ("半一", 0.75), ("一球", 1.0),
    ("平手/半球", 0.25), ("平/半", 0.25), ("平半", 0.25), ("半球", 0.5), ("平手", 0.0),
]


def _clean_str(val: Any) -> str:
    return str(val).strip() if val is not None else ""


def _parse_ts(val: Any, require_tz: bool = False) -> Optional[datetime]:
    s = _clean_str(val)
    if not s:
        return None
    m = (_ISO_TZ_RE if require_tz else _TS_OPT_TZ_RE).match(s)
    if not m:
        return None
    date_part, hm_part, sec_part, tz_part = m.groups()
    iso_str = f"{date_part}T{hm_part or '00:00'}:{sec_part or '00'}{tz_part or ''}"
    try:
        dt = datetime.fromisoformat(iso_str)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=BJ_TZ)
    return dt.astimezone(timezone.utc)


def _normalize_probs(raw: Any, *, prematch: bool) -> Optional[Tuple[float, float, float]]:
    if not isinstance(raw, dict):
        return None
    if prematch:
        # Match the exact OO-EPC input, including near ties. Only display values are rounded.
        triple = (raw.get("home"), raw.get("draw"), raw.get("away"))
        if all(_is_finite_num(p) and 0 < p <= 1 for p in triple) and abs(sum(triple) - 1) <= 1e-9:
            return triple
        return None
    try:
        vals = [float(raw["home"]), float(raw["draw"]), float(raw["away"])]
    except (KeyError, TypeError, ValueError):
        return None
    if any((not math.isfinite(v)) or v <= 0.0 for v in vals):
        return None
    tot = sum(vals)
    if 98.0 <= tot <= 102.0:
        vals = [v / 100.0 for v in vals]
        tot = sum(vals)
    if not (0.98 <= tot <= 1.02):
        return None
    return (round(vals[0] / tot, 6), round(vals[1] / tot, 6), round(vals[2] / tot, 6))


def _normalize_league_tier(league: str, league_tier: str) -> str:
    """Mirror [supodds-mcp] engines/context.py:46-79 league_tier mapping."""
    lt_raw = _clean_str(league_tier)
    lg_raw = _clean_str(league)
    lt_low, lg_low = lt_raw.lower(), lg_raw.lower()
    if lt_low in LEAGUE_TIERS:
        return lt_low
    if lg_low in LEAGUE_TIERS:
        return lg_low
    if any(k in lt_low for k in ("五大", "top5")):
        return "top5"
    if any(k in lt_low for k in ("洲际", "欧战", "continental")):
        return "continental_cup"
    if any(k in lt_low for k in ("国家队", "national")):
        return "national_team"
    if any(k in lt_low for k in ("次级", "非五大", "国内", "小联赛", "other", "domestic", "顶级联赛")):
        return "other_domestic"
    if any(k in lg_low for k in _NAT_LEAGUE_KEYS):
        return "national_team"
    if any(k in lg_low for k in _CUP_LEAGUE_KEYS):
        return "continental_cup"
    if _TOP5_LEAGUE_RE.search(lg_low) or lg_low == "serie a":
        return "top5"
    if (lg_raw and lg_low != "unknown") or (lt_raw and lt_low != "unknown"):
        return "other_domestic"
    return "unknown"


def _classify_ah_line(val: float) -> str:
    if val < 0.75 - 1e-9:
        return "even_shallow"
    if val <= 1.0 + 1e-9:
        return "mid"
    return "deep"


def _extract_numeric_ah_bucket(ah_regime: str) -> Tuple[Optional[float], Optional[str]]:
    """Mirror [supodds-mcp] engines/context.py:82-162 numeric latest-clause parsing without rejecting Chinese tier labels."""
    raw = _clean_str(ah_regime)
    if not raw:
        return None, None
    head = re.split(r"非原", raw, maxsplit=1)[0]
    head = re.sub(r"退档自\s*[+-]?\d+(?:\.\d+)?(?:/[+-]?\d+(?:\.\d+)?)?", " ", head)
    clauses = [c.strip() for c in re.split(r"[;；|]", head) if c.strip()]
    if not clauses:
        return None, None

    def _strip(text: str) -> str:
        t = re.sub(r"[,，、]\s*(?:香港)?马会.*$", " ", text)
        t = re.sub(r"\b(?:full|half|no)_refund\b", " ", t, flags=re.IGNORECASE)
        t = re.sub(r"\b188bet\b", " ", t, flags=re.IGNORECASE)
        t = re.sub(r"\bcid[:=\s]*\d+(?:\s*[/,]\s*\d+)*", " ", t, flags=re.IGNORECASE)
        t = re.sub(r"(?<![.\d-])\d+(?:\s*/\s*\d+)*\s*家", " ", t)
        t = re.sub(r"[（(]\s*\d+(?:\s*/\s*\d+)*\s*[）)]", " ", t)
        t = re.sub(r"(?<![.\d-])\d+(?:\s*/\s*\d+)+(?![.\d])", " ", t)
        return re.sub(r"\s+", " ", t).strip()

    cleaned = [(_strip(c), c) for c in clauses]
    cleaned = [(cl, orig) for cl, orig in cleaned if cl] or [(raw, raw)]
    non_hkjc = [it for it in cleaned if not re.match(r"^(?:香港)?马会", it[0])]
    pool = non_hkjc or cleaned
    mainstream = [it for it in pool if re.search(r"最新|现主流|终盘|当前主流|主流|六家|七家|多数", it[1])]
    arrowed = [it for it in pool if re.search(r"->|→|退至|升至|转为|转", it[1])]
    line_bearing = [
        it for it in pool
        if re.search(r"深盘|中盘|浅盘|平手|平半|半一|一球|球半|两球|\d(?:\.\d+)?/\d|\d\.\d{1,2}|[+-]\d", it[0])
    ]
    chosen = (mainstream or arrowed or line_bearing or pool)[-1][0]
    chosen = re.split(r"[,，、]\s*(?:香港)?马会", chosen, maxsplit=1)[0].strip() or chosen
    step = re.split(r"->|→|退至|升至|转为|转", chosen)[-1].strip() or chosen

    for seg in (step, chosen, _strip(head)):
        q_matches: List[float] = []
        for m in re.finditer(r"([+-]?\d+(?:\.\d+)?)\s*/\s*([+-]?\d+(?:\.\d+)?)", seg):
            v1, v2 = abs(float(m.group(1))), abs(float(m.group(2)))
            if v1 <= 6.0 and v2 <= 6.0:
                q_matches.append(0.5 * (v1 + v2))
        if q_matches:
            v = q_matches[-1]
            return v, _classify_ah_line(v)
        n_matches: List[float] = []
        for m in re.finditer(r"([+-]?\d+(?:\.\d+)?)", seg):
            v = abs(float(m.group(1)))
            if v <= 6.0 and abs(v * 4.0 - round(v * 4.0)) < 1e-6:
                n_matches.append(v)
        if n_matches:
            v = n_matches[-1]
            return v, _classify_ah_line(v)
    return None, None


def _parse_ah_for_consistency(ah_text: str, home: str, away: str) -> Tuple[bool, Optional[frozenset[str]]]:
    """Verify picks.ah is machine-parseable and return required 1X2 overlap set (None when any 2-of-3 overlaps)."""
    raw = _clean_str(ah_text)
    if not raw:
        return False, None

    # Check Sporttery [±N]让胜/让平/让负 FIRST (handles ASCII [], full-width 【】, and parenthesized (±N) before rationale stripping)
    m_sp = _SPORTTERY_AH_RE.search(raw)
    if m_sp:
        hcap = int(m_sp.group(1).replace(" ", ""))
        sp = m_sp.group(2)
        if sp == "让胜":
            if hcap <= -1:
                return True, frozenset({"胜"})
            if hcap == 0:
                return True, frozenset({"胜"})
            if hcap >= 2:
                return True, None
            return True, frozenset({"胜", "平"})
        if sp == "让平":
            if hcap <= -1:
                return True, frozenset({"胜"})
            if hcap >= 1:
                return True, frozenset({"负"})
            return True, frozenset({"平"})
        # sp == "让负"
        if hcap >= 1:
            return True, frozenset({"负"})
        if hcap == 0:
            return True, frozenset({"负"})
        if hcap <= -2:
            return True, None
        return True, frozenset({"负", "平"})

    head = re.sub(r"[（(][^）)]*[）)]", " ", raw).strip()
    side: Optional[str] = None
    team_cands = sorted(
        [(t, s) for t, s in ((home, "home"), (away, "away")) if t],
        key=lambda it: len(it[0]),
        reverse=True,
    )
    for tname, tside in team_cands:
        if tname in head:
            side = tside
            break
    if side is None:
        if re.search(r"(?:^|[\s（(])客(?:队|让|受让|平手|\s|[+-]|\d)", raw) or "客平手" in raw:
            side = "away"
        elif re.search(r"(?:^|[\s（(])主(?:队|让|受让|平手|\s|[+-]|\d)", raw) or "主平手" in raw:
            side = "home"
    if side is None:
        return False, None

    cleaned = head
    for tname, _ in team_cands:
        cleaned = cleaned.replace(tname, " ")

    line: Optional[float] = None
    if (m_split := re.search(r"([+-]?)\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", cleaned)):
        sign = -1.0 if m_split.group(1) == "-" else 1.0
        line = sign * (float(m_split.group(2)) + float(m_split.group(3))) / 2.0
    elif (m_num := re.search(r"([+-]?)\s*(\d+(?:\.\d+)?)", cleaned)):
        sign = -1.0 if m_num.group(1) == "-" else 1.0
        line = sign * float(m_num.group(2))
    else:
        for word, mag in _CHINESE_LINES:
            if word in raw:
                line = mag
                break

    if line is None:
        return False, None
    if not re.search(r"[+-]\s*\d", cleaned):
        if "受让" in raw:
            line = abs(line)
        elif "让" in raw and line != 0.0:
            line = -abs(line)

    # Zero-overlap guard: backing a favorite (-line) can ONLY win when that team wins in 1X2
    if line < 0.0:
        return True, frozenset({"胜"} if side == "home" else {"负"})
    if line > 0.0:
        return True, frozenset({"胜", "平"} if side == "home" else {"负", "平"})
    return True, None


def _load_expected_block_constraints(repo_root: pathlib.Path, ontology_version: str) -> Tuple[Optional[set[str]], Optional[str]]:
    cfile = repo_root / ".evoontology" / "versions" / ontology_version / "constraints.json"
    try:
        items = json.loads(cfile.read_text(encoding="utf-8-sig"))
    except (FileNotFoundError, IsADirectoryError):
        return None, f"Missing ontology constraint catalog at .evoontology/versions/{ontology_version}/constraints.json"
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"Unreadable constraints.json for {ontology_version}: {exc}"
    if not isinstance(items, list):
        return None, f"Invalid constraints.json format for {ontology_version}"
    ids = {
        _clean_str(it.get("id"))
        for it in items
        if isinstance(it, dict) and _clean_str(it.get("severity")).lower() == "block" and _clean_str(it.get("id"))
    }
    return ids, None


def _validate_block_constraints(
    c_checked_raw: Any,
    onto_ver: str,
    repo_root: pathlib.Path,
    add_err: Any,
) -> List[str]:
    """Validate severity=block constraint set without ever echoing missing constraint IDs."""
    if not isinstance(c_checked_raw, list) or not all(isinstance(x, str) and x.strip() for x in c_checked_raw):
        add_err("data_ref.constraints_checked", "INVALID_CONSTRAINTS_CHECKED", "constraints_checked must be a non-empty list of constraint ID strings.", "Collect all severity=block constraint IDs returned by the 3 resolve_ontology_task batches.")
        return []
    c_checked = list(dict.fromkeys(x.strip() for x in c_checked_raw))
    if not onto_ver:
        return c_checked
    exp_ids, cat_err = _load_expected_block_constraints(repo_root, onto_ver)
    if cat_err is not None:
        add_err("meta.ontology_version", "ONTOLOGY_CATALOG_UNAVAILABLE", cat_err, "Ensure --repo-root points to the workspace containing .evoontology/versions/<version>/constraints.json.")
        return c_checked
    assert exp_ids is not None
    got_set = set(c_checked)
    missing_cnt = len(exp_ids - got_set)
    unknown_cnt = len(got_set - exp_ids)
    if missing_cnt > 0 or unknown_cnt > 0:
        add_err(
            "data_ref.constraints_checked",
            "CONSTRAINTS_SET_MISMATCH",
            f"Dynamic severity=block constraint count mismatch for {onto_ver}: observed_valid={len(got_set & exp_ids)}, expected={len(exp_ids)}, missing_count={missing_cnt}, unknown_count={unknown_cnt}.",
            "Re-run any omitted resolve_ontology_task batch from SKILL.md §2.1 (Batch 1/2/3) to obtain the complete resolved severity=block constraint set.",
        )
    return c_checked


def _clean_shadow_dir(raw: Any) -> str:
    return re.sub(r"[（(][^）)]*[）)]$", "", _clean_str(raw)).strip()


def _is_finite_num(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val))


def _validate_prob_triple(raw: Any) -> Optional[List[float]]:
    if not isinstance(raw, (list, tuple)) or len(raw) != 3:
        return None
    vals: List[float] = []
    for x in raw:
        if not _is_finite_num(x):
            return None
        fv = float(x)
        if fv < 0.0 or fv > 1.0:
            return None
        vals.append(fv)
    if abs(sum(vals) - 1.0) > 1e-3:
        return None
    return [round(v, 6) for v in vals]


def _normalize_playbook_id(raw: Any) -> str:
    s = _clean_str(raw).replace("\\", "/").lstrip("/")
    for prefix in ("./", "skills/deep-analysis/wiki/", "deep-analysis/wiki/", "wiki/"):
        if s.startswith(prefix):
            s = s[len(prefix):]
    s = s.lstrip("/")
    for sub in ("playbooks/", "drafts/"):
        if s.startswith(sub):
            s = s[len(sub):]
    if s.endswith(".md"):
        s = s[:-3]
    return s.lower()


def _get_tri_float(tri: Optional[Dict[str, Any]], key: str) -> Optional[float]:
    if tri is None:
        return None
    v = tri.get(key)
    return float(v) if _is_finite_num(v) else None


def _get_tri_int(tri: Optional[Dict[str, Any]], key: str) -> Optional[int]:
    if tri is None:
        return None
    v = tri.get(key)
    if isinstance(v, int) and not isinstance(v, bool):
        return v
    if _is_finite_num(v) and float(v).is_integer():
        return int(float(v))
    return None


def _authority_errors(decision, picks, market_vector, ah_tier, match_id, db_sha, cutoff, kickoff, devig):
    """Bind the arbiter's own validation to both card projections and the unrounded market."""
    receipt = decision.get("primary_arbiter")
    call_id = decision.get("arbiter_call_id")
    if not isinstance(call_id, str) or not re.fullmatch(r"[^\s|<>*]+", call_id):
        return ["INVALID_ARBITER_CALL_ID"]
    if not re.fullmatch(r"[0-9]{7}", match_id) or devig != "OO-EPC":
        return ["INVALID_ARBITER_MARKET_IDENTITY"]
    probs = decision.get("probabilities")
    prior = _normalize_probs(probs, prematch=True)
    if prior is None:
        return ["INVALID_ARBITER_PRIOR"]
    errors = arbiter.verify_receipt(
        receipt, matchId=match_id, db_sha256=db_sha, evidence_cutoff_at=cutoff, kickoff_at=kickoff,
        market_probs=list(prior), market_source=probs.get("source"),
        market_features=market_vector.get("tri_market_features"), ah_tier=ah_tier,
    )
    if errors:
        return errors
    for name in ("primary", "secondary"):
        expected = _CLASS_TO_CN[receipt[f"recommended_{name}"]]
        if picks.get(f"1x2_{name}") != expected or decision.get(name, expected) != expected:
            return ["ARBITER_PICKS_MISMATCH"]
    return []


def _check_triggers(receipt, falsifiers):
    """Both materialized triggers must still match the pre-arbitration ranking."""
    e = receipt["inputs"]["evidence"]
    second = e["cases"][e["order"][1]]
    for name, expected in (("F1", e["invalidate_if"]), ("F2", second["swap_if"])):
        matches = [_clean_str(f.get("trigger")) for f in falsifiers
                   if isinstance(f, dict) and _clean_str(f.get("id")).upper() == name]
        if matches != [expected.strip()]:
            return ["ARBITER_TRIGGER_MISMATCH_" + name]
    return []


_ALT_SIDE_LABELS: Dict[str, str] = {"H": "胜", "D": "平", "A": "负"}
_ALT_SIDE_CN_TOKENS: Dict[str, Tuple[str, ...]] = {
    "H": ("主胜", "胜"),
    "D": ("平局", "平"),
    "A": ("客胜", "负"),
}
_COUNTERPROOF_MARKERS: Tuple[str, ...] = (
    "反证", "否决", "排除", "拒绝", "不成立", "未触发", "不足", "压制", "不及",
    "虽", "尽管", "但", "然而", "不支持", "未满足", "未弃守", "未破", "仍劣", "偏弱",
)
_COUNTERPROOF_MIN_CHARS = 18


def _normalize_alt_flip_qualified(verified_arbiter: Optional[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Extract compact [{side, reason}] from a verified arbiter receipt (legacy v1 without key -> [])."""
    if not isinstance(verified_arbiter, dict):
        return []
    raw = verified_arbiter.get("alt_flip_qualified")
    if not isinstance(raw, list):
        return []
    out: List[Dict[str, str]] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        side = _clean_str(item.get("side")).upper()
        if side in VALID_CLASS_CODES:
            out.append({"side": side, "reason": _clean_str(item.get("reason"))})
    return out


def _mentions_alt_candidate(text: str, side: str, reason: str) -> bool:
    if any(tok in text for tok in _ALT_SIDE_CN_TOKENS.get(side, ())):
        return True
    if re.search(rf"(?<![A-Za-z]){re.escape(side)}(?![A-Za-z])", text):
        return True
    if reason:
        stem = pathlib.PurePosixPath(reason).stem.strip()
        if len(stem) >= 3 and stem.lower() in text.lower():
            return True
    return False


def _check_alt_flip_counterproof(
    verified_arbiter: Optional[Dict[str, Any]],
    contract_card: Dict[str, Any],
    add_err: Any,
) -> None:
    """Gate 6b Check 5: block silent retreat to market_top1 when alt_flip_qualified is non-empty."""
    if not isinstance(verified_arbiter, dict):
        return
    if verified_arbiter.get("recommended_primary") != verified_arbiter.get("market_top1"):
        return
    alt_list = _normalize_alt_flip_qualified(verified_arbiter)
    if not alt_list:
        return
    key_decision = _clean_str(contract_card.get("key_decision"))
    compact_len = len(re.sub(r"\s+", "", key_decision))
    has_marker = any(marker in key_decision for marker in _COUNTERPROOF_MARKERS)
    has_substance = compact_len >= _COUNTERPROOF_MIN_CHARS and has_marker

    missing_labels: List[str] = []
    for item in alt_list:
        side, reason = item["side"], item["reason"]
        if (not has_substance) or (not _mentions_alt_candidate(key_decision, side, reason)):
            label = f"{_ALT_SIDE_LABELS[side]}({side}" + (f"/{reason}" if reason else "") + ")"
            missing_labels.append(label)

    if missing_labels:
        missing_str = "、".join(missing_labels)
        add_err(
            "mechanism.contract_card.key_decision",
            "MISSING_ALT_FLIP_COUNTERPROOF",
            f"Silent retreat to market_top1 ({verified_arbiter.get('market_top1')}) without explicit counterproof for alt_flip_qualified: {missing_str}.",
            f"Either re-rank order[0] via equal-footing comparison or explicitly refute {missing_str} in mechanism.contract_card.key_decision (naming each candidate with substantive counterproof).",
        )


def _arbiter_pointer(decision):
    result = decision["primary_arbiter"]
    return {"call_id": decision["arbiter_call_id"], "input_sha256": result["input_sha256"],
            "result_sha256": result["result_sha256"]}


def enforce_playbook_preconditions(
    picks_1x2_primary: str,
    picks_1x2_secondary: str,
    norm_p: Optional[Tuple[float, float, float]],
    market_vector: Dict[str, Any],
    wiki_scan: Dict[str, Any],
    wiki_hits: List[Dict[str, Any]],
    contract_card: Dict[str, Any],
    verified_arbiter: Optional[Dict[str, Any]],
    drift_alert_ids: List[str],
    add_err: Any,
) -> None:
    """Gate 6b: deterministic zero-.db rule-precondition guard on self-reported card facts."""
    tri_raw = market_vector.get("tri_market_features")
    tri = tri_raw if isinstance(tri_raw, dict) else None

    raw_argmax_cn = ""
    max_prob = 0.0
    if norm_p is not None:
        raw_argmax_idx = max(range(3), key=lambda k: norm_p[k])
        raw_argmax_cn = _CLASS_TO_CN[_CLASSES_ORDERED[raw_argmax_idx]]
        max_prob = max(norm_p)

    # Check 1: draw-compression-lock Channel 0 / 满锁平共振 draw-flip O/U precondition
    hit_texts: List[str] = []
    cited = verified_arbiter["inputs"]["playbooks"] if verified_arbiter else []
    has_dcl_hit = any(_normalize_playbook_id(book["entity_id"]) == "draw-compression-lock"
                      and book.get("applicable") is True for book in cited)
    for h in wiki_hits:
        if _normalize_playbook_id(h.get("page")) == "draw-compression-lock":
            has_dcl_hit = True
        for hk in ("page", "trigger", "effect", "not_check"):
            tv = _clean_str(h.get(hk))
            if tv:
                hit_texts.append(tv)
    conflict_reason = _clean_str(wiki_scan.get("conflict_reason"))
    key_decision = _clean_str(contract_card.get("key_decision"))
    combined_text = " ".join([conflict_reason, key_decision, *hit_texts])
    refs_ch0_phrase = bool(re.search(r"通道\s*0|满锁平共振|channel\s*0", combined_text, flags=re.IGNORECASE))
    refs_dcl = has_dcl_hit or ("draw-compression-lock" in combined_text.lower())

    arbiter_draw_verified = (
        verified_arbiter is not None
        and verified_arbiter.get("recommended_primary") == "D"
        and bool(
            set(verified_arbiter.get("flip_reason_codes") or [])
            & {
                "DRAW_PROTECTION_RESONANCE",
                "PHYSICAL_ABANDONMENT",
                "CALIBRATED_DRAW_CONSENSUS",
                "SHARP_AH_REVERSAL_FLIP",
                "SEQUENTIAL_DOWNGRADE_EROSION_FLIP",
                "SYMMETRIC_INDEPENDENT_FLIP",
            }
        )
    )
    if (
        picks_1x2_primary == "平"
        and raw_argmax_cn
        and raw_argmax_cn != "平"
        and (refs_dcl or refs_ch0_phrase)
        and not arbiter_draw_verified
    ):
        explicit_ch0 = bool(re.search(r"通道\s*0|channel\s*0", combined_text, flags=re.IGNORECASE))
        cites_ch1b = bool(re.search(r"通道\s*1B|channel\s*1B", combined_text, flags=re.IGNORECASE))
        cites_ch2 = bool(re.search(r"通道\s*2|channel\s*2", combined_text, flags=re.IGNORECASE))
        ah_low_cnt = _get_tri_int(tri, "ah_fav_low_water_count")
        ah_gap = _get_tri_float(tri, "ah_fair_water_gap")
        dp_full = _get_tri_float(tri, "delta_p_fav_full")
        dp_3h = _get_tri_float(tri, "delta_p_fav_3h")

        ch1b_valid = (not explicit_ch0) and cites_ch1b and (tri is not None) and (ah_low_cnt == 0)
        ch2_valid = (
            (not explicit_ch0)
            and cites_ch2
            and (tri is not None)
            and (
                (ah_low_cnt == 0 and ((ah_gap is not None and ah_gap > 0.0) or (dp_full is not None and dp_full < 0.0) or (dp_3h is not None and dp_3h < 0.0)))
                or (ah_gap is not None and ah_gap >= 0.06)
            )
        )
        if not (ch1b_valid or ch2_valid):
            ou_line = _get_tri_float(tri, "ou_line")
            ou_under = _get_tri_float(tri, "ou_under_water")
            ou_ok = (
                ou_line is not None
                and ou_under is not None
                and (
                    (ou_line <= 2.25 + 1e-9)
                    or (abs(ou_line - 2.5) <= 1e-9 and ou_under <= 0.85 + 1e-9)
                )
            )
            if not ou_ok:
                detail = (
                    "missing market_vector.tri_market_features (ou_line/ou_under_water)"
                    if (tri is None or ou_line is None or ou_under is None)
                    else f"ou_line={ou_line:g}, ou_under_water={ou_under:g}"
                )
                add_err(
                    "market_vector.tri_market_features",
                    "PLAYBOOK_PRECONDITION_VIOLATION",
                    f"Draw-flip primary ('平' vs raw argmax '{raw_argmax_cn}') citing draw-compression-lock Channel 0 fails O/U precondition: {detail}.",
                    "Provide tri_market_features with (ou_line <= 2.25) or (ou_line == 2.5 and ou_under_water <= 0.85), or substantiate a valid Channel 1B (ah_fav_low_water_count=0) / Channel 2 abandonment.",
                )

    # Check 2: Favorite >= 40% dropped from BOTH 1x2_primary and 1x2_secondary requires unbind proof
    if (
        norm_p is not None
        and max_prob >= 0.40
        and verified_arbiter is None
        and picks_1x2_primary in VALID_1X2
        and picks_1x2_secondary in VALID_1X2
        and raw_argmax_cn not in (picks_1x2_primary, picks_1x2_secondary)
    ):
        add_err(
            "picks.1x2_primary", "FAVORITE_DROPPED_WITHOUT_UNBIND_PROOF",
            f"Both picks exclude market favorite '{raw_argmax_cn}' ({max_prob:.1%}) without verified support.",
            "Supply the matching production decision with independent evidence and verified flip justification.",
        )

    # Check 3: DRIFT_ALERT Bayesian soft-downweight guard — cannot override HEALTHY playbooks,
    # but when zero HEALTHY playbooks exist in wiki_hits, allow soft-downweighted primary without starvation.
    drift_norm_set = {_normalize_playbook_id(x) for x in drift_alert_ids if _normalize_playbook_id(x)}
    if drift_norm_set:
        offending: List[str] = []
        if verified_arbiter:
            for reason in verified_arbiter["flip_reason_codes"]:
                if _normalize_playbook_id(reason) in drift_norm_set:
                    offending.append(f"primary_arbiter={reason}")
        healthy_pages: List[str] = []
        drift_primary_pages: List[str] = []
        residual_pages: List[str] = []
        for h in wiki_hits:
            pg = _clean_str(h.get("page"))
            pnorm = _normalize_playbook_id(pg)
            role = _clean_str(h.get("role")).lower()
            if pnorm and pnorm not in drift_norm_set:
                healthy_pages.append(pg)
            if role == "primary" and pnorm in drift_norm_set:
                drift_primary_pages.append(pg)
            elif role == "residual" and pnorm:
                residual_pages.append(pg)

        if healthy_pages:
            for pg in drift_primary_pages:
                offending.append(f"wiki_hits[primary]={pg}")
            cw_raw = _clean_str(wiki_scan.get("conflict_winner"))
            cw_norm = _normalize_playbook_id(cw_raw)
            if cw_norm in drift_norm_set:
                offending.append(f"conflict_winner={cw_raw}")
            elif cw_raw.lower() == "residual":
                res_sel_raw = _clean_str(wiki_scan.get("residual_selected"))
                res_cands = [*residual_pages, *([res_sel_raw] if res_sel_raw else [])]
                for rc in res_cands:
                    if _normalize_playbook_id(rc) in drift_norm_set:
                        offending.append(f"conflict_winner=residual({rc})")
                        break

        if offending:
            add_err(
                "wiki_scan.drift_alert_ids",
                "DRIFT_ALERT_OVERRIDE_FORBIDDEN",
                f"DRIFT_ALERT playbook(s) cannot override HEALTHY playbooks or flip_reason_codes: {', '.join(dict.fromkeys(offending))}.",
                "Demote DRIFT_ALERT playbooks below non-drift HEALTHY playbooks; soft-downweighted primary is only permitted when no HEALTHY playbook is present.",
            )

    # Check 5: explicit counterproof gate when keeping market_top1 despite non-empty alt_flip_qualified
    _check_alt_flip_counterproof(verified_arbiter, contract_card, add_err)


def _yaml_scalar(val: Any) -> str:
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    return json.dumps(_clean_str(val), ensure_ascii=False)


def _format_flow_dict(d: Dict[str, Any]) -> str:
    parts = [f"{k}: {_yaml_scalar(v)}" for k, v in d.items()]
    return "{ " + ", ".join(parts) + " }"


def _render_canonical_yaml(card: Dict[str, Any]) -> str:
    """Emit canonical card_version: 3 YAML with worker_receipt on line 1, wiki_scan <= L100, and single-line manifest rows."""
    lines: List[str] = [f"worker_receipt: {_format_flow_dict(card['worker_receipt'])}"]
    if card.get("known_answer_replay") is True:
        lines.append("known_answer_replay: true")

    ms = card["announce"]["memory_summary"]
    dref_orig = ms["data_ref"]
    manifest_rows = dref_orig["coverage_manifest"]
    tc_obj = dref_orig["task_completion"]
    dref_light = {**dref_orig, "coverage_manifest": "__MANIFEST__", "task_completion": "__TC__"}
    body_card = {"announce": {**card["announce"], "memory_summary": {**ms, "data_ref": dref_light}}}
    dumped = yaml.safe_dump(
        body_card,
        allow_unicode=True,
        sort_keys=False,
        width=4096,
        default_flow_style=False,
    )
    out_lines: List[str] = []
    for ln in dumped.splitlines():
        if ln == "      coverage_manifest: __MANIFEST__":
            out_lines.append("      coverage_manifest:")
            for mr in manifest_rows:
                out_lines.append(f"        - {_format_flow_dict(mr)}")
        elif ln == "      task_completion: __TC__":
            out_lines.append(f"      task_completion: {_format_flow_dict(tc_obj)}")
        else:
            out_lines.append(ln)
    return "\n".join(lines + out_lines) + "\n"


def _atomic_write_text(path: pathlib.Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".card_", suffix=".yaml.tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def _clip_summary(text: str, limit: int = 120) -> str:
    """Compact auto-projected comprehensive_assessment mirror bullets without altering source prose."""
    cleaned = re.sub(r"^(?:\[W\d+\]\s*)+", "", _clean_str(text)).strip()
    if len(cleaned) <= limit:
        return cleaned
    window = cleaned[:limit]
    for sep in ("。", "；", ";", "，", ","):
        idx = window.rfind(sep)
        if idx >= limit // 2:
            return window[:idx] + "…"
    return window.rstrip() + "…"


def _project_synthesis_bullets(
    payload: Dict[str, Any],
    steps_by_no: Dict[int, Dict[str, Any]],
    contract_card: Dict[str, Any],
) -> Dict[str, List[str]]:
    syn = payload.get("synthesis") if isinstance(payload.get("synthesis"), dict) else {}

    def _norm_list(val: Any) -> List[str]:
        if isinstance(val, list):
            return [_clean_str(x) for x in val if _clean_str(x)]
        return []

    kp = _norm_list(syn.get("key_points"))
    if not kp:
        kp = [
            _clip_summary(x) for x in (
                _clean_str(contract_card.get("key_decision")),
                _clean_str(contract_card.get("derivation_chain")),
            ) if x
        ]
    db = _norm_list(syn.get("doubts"))
    if not db:
        comp = _clean_str(contract_card.get("competing_explanation"))
        if comp:
            db = [_clip_summary(comp)]
    ct = _norm_list(syn.get("contradictions"))
    if not ct:
        s7 = _clean_str((steps_by_no.get(7) or {}).get("answer"))
        if s7:
            ct = [_clip_summary(s7)]
    rk = _norm_list(syn.get("risks"))
    if not rk:
        s10 = _clean_str((steps_by_no.get(10) or {}).get("answer"))
        if s10:
            rk = [_clip_summary(s10)]
    return {"key_points": kp, "doubts": db, "contradictions": ct, "risks": rk}


def pack_payload(
    payload: Dict[str, Any],
    repo_root: pathlib.Path,
    output_override: Optional[pathlib.Path] = None,
) -> Tuple[Optional[Dict[str, Any]], Optional[str], Optional[pathlib.Path], List[Dict[str, str]]]:
    """Validate compact single-source payload and build canonical YAML + <=3 KB pointer receipt."""
    errors: List[Dict[str, str]] = []

    def _err(field: str, code: str, message: str, fix_hint: str) -> None:
        errors.append({"field": field, "code": code, "message": message, "fix_hint": fix_hint})

    if not isinstance(payload, dict):
        _err("$", "INVALID_ROOT", "Payload root must be a JSON object.", "Pass a valid JSON object matching the compact Stage-2 input schema.")
        return None, None, None, errors

    meta = payload.get("meta") if isinstance(payload.get("meta"), dict) else {}
    regime = payload.get("regime") if isinstance(payload.get("regime"), dict) else {}
    mv = payload.get("market_vector") if isinstance(payload.get("market_vector"), dict) else {}
    ws = payload.get("wiki_scan") if isinstance(payload.get("wiki_scan"), dict) else {}
    wiki_hits = payload.get("wiki_hits")
    dref = payload.get("data_ref") if isinstance(payload.get("data_ref"), dict) else {}
    picks = payload.get("picks") if isinstance(payload.get("picks"), dict) else {}
    dec = payload.get("decision") if isinstance(payload.get("decision"), dict) else {}
    mech = payload.get("mechanism") if isinstance(payload.get("mechanism"), dict) else {}
    cc = mech.get("contract_card") if isinstance(mech.get("contract_card"), dict) else {}
    falsifiers = payload.get("falsifiers")
    premortem = payload.get("premortem") if isinstance(payload.get("premortem"), dict) else {}
    col6_decode = _clean_str(payload.get("col6_decode"))

    # Gate 1: Identity & time checks
    sales_date = _clean_str(meta.get("sales_date"))
    code = _clean_str(meta.get("code") or "-")
    match_id = _clean_str(meta.get("matchId"))
    league = _clean_str(meta.get("league"))
    home = _clean_str(meta.get("homeTeam"))
    away = _clean_str(meta.get("awayTeam"))
    ko_str = _clean_str(meta.get("kickoffTime"))
    at_str = _clean_str(meta.get("analysisTime"))
    phase = _clean_str(meta.get("analysis_phase")).lower()
    known_replay = any(obj.get("known_answer_replay", False) is not False for obj in (meta, payload))
    evo_task_id = _clean_str(meta.get("evo_task_id"))
    onto_ver = _clean_str(meta.get("ontology_version"))
    db_path = _clean_str(meta.get("db_path"))
    db_sha = _clean_str(meta.get("db_sha256"))
    odds_cutoff = _clean_str(meta.get("odds_cutoff"))
    raw_sp_gl = _clean_str(meta.get("sporttery_goal_line")).replace(" ", "")
    sp_goal_line = f"{int(raw_sp_gl):+d}" if _VALID_GOAL_LINE_RE.match(raw_sp_gl) else ""

    if not _DATE_RE.match(sales_date):
        _err("meta.sales_date", "INVALID_SALES_DATE", f"Invalid sales_date={sales_date!r}.", "Set meta.sales_date to YYYY-MM-DD.")
    for fname, fval in (
        ("meta.matchId", match_id),
        ("meta.league", league),
        ("meta.homeTeam", home),
        ("meta.awayTeam", away),
        ("meta.kickoffTime", ko_str),
        ("meta.analysisTime", at_str),
        ("meta.evo_task_id", evo_task_id),
        ("meta.ontology_version", onto_ver),
        ("meta.db_path", db_path),
        ("meta.db_sha256", db_sha),
    ):
        if not fval:
            _err(fname, "MISSING_REQUIRED", f"Missing required field {fname}.", f"Populate {fname} from M1 work_order.")
    if phase not in VALID_PHASES:
        _err("meta.analysis_phase", "INVALID_PHASE", f"analysis_phase must be prematch|live, got {phase!r}.", "Set meta.analysis_phase to 'prematch' or 'live'.")

    ko_dt = _parse_ts(ko_str, require_tz=False)
    oc_dt = _parse_ts(odds_cutoff, require_tz=True)
    if ko_dt is None:
        _err("meta.kickoffTime", "INVALID_TIMESTAMP", f"Invalid kickoffTime={ko_str!r}.", "Use 'YYYY-MM-DD HH:mm'.")
    if oc_dt is None:
        _err("meta.odds_cutoff", "INVALID_CUTOFF", f"odds_cutoff must be ISO-8601 with explicit timezone, got {odds_cutoff!r}.", "Use e.g. '2026-11-15T21:21:00+08:00'.")
    elif ko_dt is not None and phase == "prematch" and oc_dt >= ko_dt:
        _err("meta.odds_cutoff", "NON_PREMATCH_CUTOFF", f"Prematch odds_cutoff ({odds_cutoff}) must be strictly before kickoffTime ({ko_str}).", "Use M1 prematch evidence_cutoff_at or set analysis_phase='live'.")
    if phase == "prematch" and ko_dt and oc_dt:
        analyzed = _parse_ts(at_str)
        if not analyzed or not oc_dt <= analyzed < ko_dt:
            _err("meta.analysisTime", "INVALID_PREMATCH_COMPLETION", "Analysis outside the prematch evidence window.",
                 "Use the actual analysis time. Keep post-kickoff delivery separate.")

    if output_override is not None:
        if output_override.stem.isdigit() and match_id and output_override.stem != match_id:
            _err("meta.matchId", "TARGET_MATCH_ID_MISMATCH", f"Target file stem {output_override.stem!r} != meta.matchId {match_id!r}.", "Ensure target card filename matches meta.matchId.")
        if output_override.parent.name == "cards" and _DATE_RE.match(output_override.parent.parent.name) and sales_date and output_override.parent.parent.name != sales_date:
            _err("meta.sales_date", "TARGET_SALES_DATE_MISMATCH", f"Target directory date {output_override.parent.parent.name!r} != meta.sales_date {sales_date!r}.", "Ensure target card directory matches meta.sales_date.")

    # Gate 2: Mojibake guard on Chinese analytical fields
    mojibake_fields = [
        ("meta.homeTeam", home, False),
        ("meta.awayTeam", away, False),
        ("col6_decode", col6_decode, True),
        ("mechanism.contract_card.bookmaker_hypothesis", _clean_str(cc.get("bookmaker_hypothesis")), True),
        ("premortem.failed_because", _clean_str(premortem.get("failed_because")), True),
    ]
    for fpath, ftext, require_cjk in mojibake_fields:
        if not ftext:
            continue
        if _MOJIBAKE_Q_RE.search(ftext) or (require_cjk and not _CJK_RE.search(ftext)):
            _err(
                fpath,
                "MOJIBAKE_DETECTED",
                f"Detected '?' replacement runs or missing Chinese text in {fpath}.",
                "Write compact JSON directly with native UTF-8 write_file and run --pack-inplace (or set PowerShell [Console]::OutputEncoding = $OutputEncoding = [System.Text.UTF8Encoding]::new($false)).",
            )

    # Gate 3: Picks, probabilities & Constantinou dual-market self-consistency
    p1 = _clean_str(picks.get("1x2_primary"))
    p2 = _clean_str(picks.get("1x2_secondary"))
    ah_pick = _clean_str(picks.get("ah"))
    ou_pick = _clean_str(picks.get("ou"))
    tg_raw = _clean_str(picks.get("total_goals"))
    conf_level = _clean_str(picks.get("confidence"))
    if p1 not in VALID_1X2:
        _err("picks.1x2_primary", "INVALID_1X2", f"1x2_primary must be 胜|平|负, got {p1!r}.", "Set picks.1x2_primary to '胜', '平', or '负'.")
    if p2 not in VALID_1X2:
        _err("picks.1x2_secondary", "INVALID_1X2", f"1x2_secondary must be 胜|平|负, got {p2!r}.", "Set picks.1x2_secondary to '胜', '平', or '负'.")
    if p1 in VALID_1X2 and p2 in VALID_1X2 and p1 == p2:
        _err("picks.1x2_secondary", "DUPLICATE_PRIMARY_SECONDARY", f"1x2_primary and 1x2_secondary are both {p1!r}.", "Choose two distinct outcomes for primary and secondary.")
    if not ah_pick:
        _err("picks.ah", "MISSING_REQUIRED", "Missing machine-parseable picks.ah.", "Provide Sporttery '[±N] 让胜|让平|让负' (or '<team|主|客> ±X.XX' only when meta.sporttery_goal_line is explicitly '[未开盘]' or '[待同步]').")
    if not ou_pick:
        _err("picks.ou", "MISSING_REQUIRED", "Missing machine-parseable picks.ou.", "Provide concise OU pick such as '首选小2.25; 次选小2.0'.")
    tg_pick = ""
    tg_bounds: Optional[Tuple[int, int]] = None
    if not tg_raw:
        _err("picks.total_goals", "MISSING_REQUIRED", "Missing picks.total_goals (2 adjacent Sporttery goal buckets).", "Provide 2 adjacent Sporttery goal buckets from {0球..6球, 7+球}, e.g. '1球 / 2球' or '2球 / 3球'.")
    else:
        tg_parsed = _parse_sporttery_total_goals(tg_raw)
        if tg_parsed is None:
            _err("picks.total_goals", "INVALID_TOTAL_GOALS_PICK", f"picks.total_goals must be 2 distinct adjacent Sporttery buckets from {{0球..6球, 7+球}}, got {tg_raw!r}.", "Use 2 adjacent buckets such as '0球 / 1球', '1球 / 2球', '2球 / 3球', or '6球 / 7+球'.")
        else:
            tg_bounds = (tg_parsed[0], tg_parsed[1])
            tg_pick = tg_parsed[2]
    if conf_level not in VALID_CONFIDENCE:
        _err("picks.confidence", "INVALID_CONFIDENCE", f"confidence must be 高|中|低, got {conf_level!r}.", "Set picks.confidence to '高', '中', or '低'.")
    for pfield, pval in (
        ("meta.code", code),
        ("meta.homeTeam", home),
        ("meta.awayTeam", away),
        ("picks.ah", ah_pick),
        ("picks.ou", ou_pick),
        ("picks.total_goals", tg_raw),
        ("col6_decode", col6_decode),
    ):
        if "|" in pval:
            _err(pfield, "UNESCAPED_PIPE", f"ASCII pipe '|' in {pfield} breaks Stage-3 Markdown table columns.", "Replace ASCII '|' with full-width '｜' or ';' inside table-rendered fields.")

    norm_p = _normalize_probs(dec.get("probabilities"), prematch=phase == "prematch")
    if norm_p is None:
        _err("decision.probabilities", "INVALID_PROBABILITIES", "decision.probabilities must contain positive home/draw/away summing to ~1.0.", "Supply normalized OO-EPC probabilities from devig_oo_epc_batch.")
    primary_vs_ah_aligned = True
    primary_vs_ah_warning: Optional[str] = None
    secondary_bait_warning: Optional[str] = None
    if ah_pick:
        ah_ok, req_1x2 = _parse_ah_for_consistency(ah_pick, home, away)
        if not ah_ok:
            _err("picks.ah", "UNPARSEABLE_AH_PICK", f"picks.ah is not machine-parseable by settle_ah: {ah_pick!r}.", "Use Sporttery '[±N] 让胜|让平|让负' (preferred), or '<team|主|客> ±X.XX' only when meta.sporttery_goal_line is explicitly '[未开盘]' or '[待同步]'.")
        elif p1 in VALID_1X2 and p2 in VALID_1X2 and req_1x2 is not None:
            if not (req_1x2 & {p1, p2}):
                _err("picks.ah", "CONSTANTINOU_DUAL_MARKET_SPLIT", f"Zero-overlap dual-market conflict: AH ({ah_pick}) requires one of {sorted(req_1x2)}, but 1X2 ({p1}/{p2}) excludes all of them.", "Align 1X2 primary/secondary to cover the backed AH outcome, or revise picks.ah.")
            elif p1 not in req_1x2:
                primary_vs_ah_aligned = False
                primary_vs_ah_warning = (
                    f"PRIMARY_VS_AH_MUTEX: picks.1x2_primary ({p1!r}) is mutually exclusive with picks.ah "
                    f"({ah_pick!r}, requires {sorted(req_1x2)}); explicitly reconcile marginal-vs-handicap split in key_decision."
                )
            elif norm_p is not None and len(norm_p) == 3:
                mx_p = max(norm_p)
                if list(norm_p).count(mx_p) == 1:
                    mkt_top1_cn = ("胜", "平", "负")[list(norm_p).index(mx_p)]
                    if p1 != mkt_top1_cn and p2 == mkt_top1_cn and mkt_top1_cn not in req_1x2:
                        secondary_bait_warning = (
                            f"SECONDARY_BAIT_REBOUND: 已弃热({mkt_top1_cn})且让球({ah_pick})排除热门，"
                            f"次选却将大热饵侧({p2})捡回；请核对次选弃饵原则与VA排序是否应守受让独赢。"
                        )
        if sp_goal_line:
            m_sp_gl = _SPORTTERY_AH_RE.search(ah_pick)
            if not m_sp_gl:
                _err(
                    "picks.ah",
                    "SPORTTERY_AH_FORMAT_REQUIRED",
                    f"meta.sporttery_goal_line is {sp_goal_line!r}, so picks.ah must be Sporttery '[±N] 让胜|让平|让负', got {ah_pick!r}.",
                    f"Map outer-market margin projection onto official goalLine {sp_goal_line}: '[{sp_goal_line}] 让胜', '[{sp_goal_line}] 让平', or '[{sp_goal_line}] 让负'.",
                )
            else:
                pick_gl = int(m_sp_gl.group(1).replace(" ", ""))
                exp_gl = int(sp_goal_line)
                if pick_gl != exp_gl:
                    _err(
                        "picks.ah",
                        "SPORTTERY_GOAL_LINE_MISMATCH",
                        f"picks.ah integer handicap ({pick_gl:+d}) does not match official meta.sporttery_goal_line ({sp_goal_line}).",
                        f"Rewrite picks.ah using the official goalLine [{sp_goal_line}] 让胜/让平/让负.",
                    )
        elif raw_sp_gl not in _SPORTTERY_GOAL_LINE_EMPTY_STATES and not _SPORTTERY_AH_RE.search(ah_pick):
            _err(
                "picks.ah",
                "SPORTTERY_AH_FORMAT_REQUIRED",
                f"meta.sporttery_goal_line is missing/invalid ({raw_sp_gl!r}), so outer-market AH {ah_pick!r} cannot be accepted silently; domestic table requires '[±N] 让胜|让平|让负'.",
                "Supply official meta.sporttery_goal_line (±N from meta.md col 10) and write picks.ah as '[±N] 让胜|让平|让负'; only when officially unopened pass explicit '[未开盘]' or '[待同步]'.",
            )
        if tg_bounds is not None:
            tg_ah_err = _check_sporttery_total_goals_ah_support(ah_pick, tg_bounds[0], tg_bounds[1])
            if tg_ah_err:
                _err(
                    "picks.total_goals",
                    "TOTAL_GOALS_AH_IMPOSSIBLE",
                    tg_ah_err,
                    "Align picks.total_goals with picks.ah via tri-market joint support (T >= |D|, goal-processes-skellam.md §4.1).",
                )

    # Gate 4: Four Conservation Laws pre-checks & non-echo dynamic constraint set check
    if dref.get("seven_tables_zero_truncation") is not True:
        _err("data_ref.seven_tables_zero_truncation", "CONSERVATION_TRUNCATED", "seven_tables_zero_truncation must be true.", "Re-query any truncated EvoOntology table via CID split before packing.")
    if dref.get("resolve_truncated") is not False:
        _err("data_ref.resolve_truncated", "RESOLVE_TRUNCATED", "resolve_truncated must be false.", "Ensure all 3 resolve_ontology_task batches returned cleanly without truncation.")
    trunc_ev = dref.get("truncated_events")
    if not isinstance(trunc_ev, list) or len(trunc_ev) > 0:
        _err("data_ref.truncated_events", "TRUNCATED_EVENTS_NONEMPTY", "truncated_events must be an empty list [].", "Resolve truncated events before packing.")
    c_failed = dref.get("constraints_failed")
    if not isinstance(c_failed, list) or len(c_failed) > 0:
        _err("data_ref.constraints_failed", "CONSTRAINTS_FAILED_NONEMPTY", "constraints_failed must be [].", "Resolve failed severity=block constraints before packing.")
    c_source = _clean_str(dref.get("constraints_source"))
    if c_source != "resolve":
        _err("data_ref.constraints_source", "INVALID_CONSTRAINTS_SOURCE", f"constraints_source must be explicitly supplied as 'resolve', got {c_source!r}.", "Set data_ref.constraints_source to 'resolve' after calling resolve_ontology_task.")

    c_checked = _validate_block_constraints(dref.get("constraints_checked"), onto_ver, repo_root, _err)

    raw_ev_cnt = dref.get("events_count")
    if not isinstance(raw_ev_cnt, int) or isinstance(raw_ev_cnt, bool) or raw_ev_cnt < 1:
        _err("data_ref.events_count", "INVALID_EVENTS_COUNT", f"data_ref.events_count must be an explicit positive integer, got {raw_ev_cnt!r}.", "Supply actual EvoOntology events_count (typically 11 for 8 SQL + 3 resolve).")
        events_count = 0
    else:
        events_count = raw_ev_cnt
    raw_sem_cnt = dref.get("semantic_calls_count")
    if not isinstance(raw_sem_cnt, int) or isinstance(raw_sem_cnt, bool) or raw_sem_cnt < 1:
        _err("data_ref.semantic_calls_count", "INVALID_SEMANTIC_CALLS_COUNT", f"data_ref.semantic_calls_count must be an explicit positive integer, got {raw_sem_cnt!r}.", "Supply actual resolve_ontology_task batch count (typically 3).")
        semantic_calls_count = 0
    else:
        semantic_calls_count = raw_sem_cnt
    resolved_count_str = _clean_str(dref.get("resolved_count"))
    if not resolved_count_str:
        _err("data_ref.resolved_count", "MISSING_REQUIRED", "Missing data_ref.resolved_count.", "Supply actual resolved mention summary such as '11/11 mentions (3 batches, skipped=[])'.")

    manifest = dref.get("coverage_manifest")
    if not isinstance(manifest, list) or not manifest:
        _err("data_ref.coverage_manifest", "MISSING_COVERAGE_MANIFEST", "coverage_manifest must be a non-empty list.", "Provide 7-table coverage_manifest entries from Q1-Q7.")
    else:
        seen_tables: set[str] = set()
        for idx, mrow in enumerate(manifest):
            if not isinstance(mrow, dict) or not _clean_str(mrow.get("event_id")):
                _err(f"data_ref.coverage_manifest[{idx}]", "INVALID_MANIFEST_ROW", "Each coverage_manifest row must be an object with event_id.", "Include dimension, table, expected_rows, observed_rows, state, event_id, count_event_id, result.")
                continue
            r_state = _clean_str(mrow.get("state"))
            if r_state not in ("present", "valid_empty"):
                _err(f"data_ref.coverage_manifest[{idx}].state", "INVALID_MANIFEST_STATE", f"coverage_manifest[{idx}].state must be 'present' or 'valid_empty', got {r_state!r}.", "Set state to 'present' or 'valid_empty'.")
            r_res = _clean_str(mrow.get("result")).lower()
            if "truncated=true" in r_res:
                _err(f"data_ref.coverage_manifest[{idx}]", "MANIFEST_ROW_TRUNCATED", f"coverage_manifest[{idx}] reports truncated=true.", "Re-query via CID split before packing.")
            elif not r_res or any(bad in r_res for bad in ("error", "failed", "exception")):
                _err(f"data_ref.coverage_manifest[{idx}].result", "INVALID_MANIFEST_RESULT", f"coverage_manifest[{idx}].result indicates failure or empty: {mrow.get('result')!r}.", "Record actual passing result such as 'ok; truncated=false'.")
            t_tokens = [tok for tok in re.split(r"[\s,，、/+|&()（）]+", _clean_str(mrow.get("table"))) if tok]
            seen_tables.update(tok for tok in t_tokens if tok in CANONICAL_SEVEN_TABLES)
        missing_tables = [t for t in CANONICAL_SEVEN_TABLES if t not in seen_tables]
        if missing_tables:
            _err("data_ref.coverage_manifest", "INCOMPLETE_SEVEN_TABLES", f"coverage_manifest missing canonical table tokens: {missing_tables}.", "Include exact canonical table names covering all 7 tables from Q1-Q7.")

    # Gate 5: ten_steps (auto-inject Step 4 if omitted) & W1-W7 tags
    raw_steps = payload.get("ten_steps")
    steps_by_no: Dict[int, Dict[str, Any]] = {}
    if isinstance(raw_steps, list):
        for s in raw_steps:
            if isinstance(s, dict) and isinstance(s.get("step"), int):
                sn = int(s["step"])
                steps_by_no[sn] = {
                    "step": sn,
                    "name": _clean_str(s.get("name") or STEP_NAMES.get(sn, "")),
                    "answer": _clean_str(s.get("answer")),
                    "evidence": _clean_str(s.get("evidence")),
                }
    if 4 not in steps_by_no:
        steps_by_no[4] = dict(STEP4_CANONICAL)

    ordered_steps: List[Dict[str, Any]] = []
    missing_steps = [i for i in range(1, 11) if i not in steps_by_no]
    if missing_steps:
        _err("ten_steps", "INCOMPLETE_TEN_STEPS", f"Missing ten_steps numbers: {missing_steps}.", "Provide steps 1..10 (Step 4 may be omitted for automatic canonical injection).")
    else:
        for i in range(1, 11):
            st = steps_by_no[i]
            ordered_steps.append(st)
            if not st["answer"] or _PLACEHOLDER_RE.match(st["answer"]):
                _err(f"ten_steps[{i}].answer", "EMPTY_OR_PLACEHOLDER_STEP", f"Step {i} answer is empty or a placeholder.", f"Fill concrete analytical conclusion for Step {i}.")
            if not st["evidence"] or _PLACEHOLDER_RE.match(st["evidence"]):
                _err(f"ten_steps[{i}].evidence", "EMPTY_OR_PLACEHOLDER_STEP", f"Step {i} evidence is empty or a placeholder.", f"Fill concrete numeric/event evidence for Step {i}.")
            if _MOJIBAKE_Q_RE.search(st["answer"]) or _MOJIBAKE_Q_RE.search(st["evidence"]):
                _err(f"ten_steps[{i}]", "MOJIBAKE_DETECTED", f"Detected '??' mojibake in ten_steps[{i}].", "Write payload with native UTF-8 write_file and run --pack-inplace.")
        if steps_by_no[4]["answer"] != "不做泊松":
            _err("ten_steps[4].answer", "INVALID_STEP4_POISSON", f"Step 4 answer must be '不做泊松', got {steps_by_no[4]['answer']!r}.", "Set Step 4 answer to '不做泊松' (or omit Step 4 for auto-injection).")

        def _has_tag(step_nums: Tuple[int, ...], tag: str) -> bool:
            return any(tag in steps_by_no[n]["answer"] for n in step_nums)

        if not _has_tag((1, 9), "[W1]"):
            _err("ten_steps", "MISSING_W_TAG", "Missing [W1] tag in Step 1/9 answer.", "Prefix Step 1 (and/or 9) answer with [W1].")
        for sn in (1, 2, 3):
            if "[W2]" not in steps_by_no[sn]["answer"]:
                _err(f"ten_steps[{sn}].answer", "MISSING_W_TAG", f"Missing [W2] tag in Step {sn} answer.", f"Prefix Step {sn} answer with [W2].")
        if "[W3]" not in steps_by_no[7]["answer"]:
            _err("ten_steps[7].answer", "MISSING_W_TAG", "Missing [W3] tag in Step 7 answer.", "Prefix Step 7 answer with [W3].")
        if "[W4]" not in steps_by_no[6]["answer"]:
            _err("ten_steps[6].answer", "MISSING_W_TAG", "Missing [W4] tag in Step 6 answer.", "Prefix Step 6 answer with [W4].")
        if "[W6]" not in steps_by_no[7]["answer"]:
            _err("ten_steps[7].answer", "MISSING_W_TAG", "Missing [W6] tag in Step 7 answer.", "Prefix Step 7 answer with [W6].")
        if not _has_tag((1, 9), "[W7]"):
            _err("ten_steps", "MISSING_W_TAG", "Missing [W7] tag in Step 1/9 answer.", "Prefix Step 1 (and/or 9) answer with [W7].")

    bh_text = _clean_str(cc.get("bookmaker_hypothesis"))
    if "假设" not in bh_text:
        _err("mechanism.contract_card.bookmaker_hypothesis", "MISSING_W5_HYPOTHESIS", "W5 violation: bookmaker_hypothesis must explicitly contain '假设'.", "Include explicit '【假设】' marker in mechanism.contract_card.bookmaker_hypothesis.")
    for ck in ("selection_and_exclusion", "key_decision", "competing_explanation", "net_payout_logic", "evo_block", "derivation_chain"):
        if not _clean_str(cc.get(ck)):
            _err(f"mechanism.contract_card.{ck}", "MISSING_REQUIRED", f"Missing contract_card.{ck}.", f"Populate concise causal reasoning in contract_card.{ck}.")

    # Gate 6: Bandit, shadow_candidates (always validated when non-empty), and numeric AH regime parity
    if not isinstance(wiki_hits, list):
        _err("wiki_hits", "INVALID_WIKI_HITS", "wiki_hits must be a list (empty [] allowed).", "Supply wiki_hits as a JSON array.")
        wiki_hits_list: List[Dict[str, Any]] = []
    else:
        wiki_hits_list = [h for h in wiki_hits if isinstance(h, dict)]

    raw_matched = ws.get("matched")
    matched = int(raw_matched) if isinstance(raw_matched, int) and not isinstance(raw_matched, bool) else -1
    if matched < 0:
        _err("wiki_scan.matched", "INVALID_WIKI_MATCHED", f"wiki_scan.matched must be a non-negative integer, got {raw_matched!r}.", "Set wiki_scan.matched to the count of matched routes in wiki/index.md#三.")

    pb_hits = sum(1 for h in wiki_hits_list if "playbooks/" in _clean_str(h.get("page")).replace("\\", "/"))
    needs_bandit = (matched >= 3) or (pb_hits >= 3)
    raw_shadows = ws.get("shadow_candidates")
    exp_mode = _clean_str(ws.get("exploration_mode")).lower()
    cb_val = _clean_str(ws.get("context_bucket")).lower()
    res_sel = _clean_str(ws.get("residual_selected"))
    if needs_bandit:
        if exp_mode not in VALID_BANDIT_MODES:
            _err("wiki_scan.exploration_mode", "MISSING_BANDIT_FIELD", f"matched={matched} requires exploration_mode in bayes_ucb|contextual_ts.", "Call bayesian_select_playbooks and record exploration_mode.")
        if cb_val not in VALID_CONTEXT_BUCKETS:
            _err("wiki_scan.context_bucket", "INVALID_CONTEXT_BUCKET", f"matched={matched} requires valid 12-bucket context_bucket, got {cb_val!r}.", "Record context_bucket returned by bayesian_select_playbooks.")
        if not res_sel:
            _err("wiki_scan.residual_selected", "MISSING_BANDIT_FIELD", f"matched={matched} requires non-empty residual_selected.", "Record the adopted residual playbook path.")
        if raw_shadows is None:
            _err("wiki_scan.shadow_candidates", "MISSING_BANDIT_FIELD", f"matched={matched} requires shadow_candidates as a list of {{page, direction}} objects.", "Set shadow_candidates to [] or structured [{page, direction}] objects.")
    elif matched in (1, 2):
        if exp_mode not in VALID_ADVISORY_MODES:
            _err(
                "wiki_scan.exploration_mode",
                "INVALID_EXPLORATION_MODE",
                f"matched={matched} requires exploration_mode in '', 'not_required', or 'advisory_lookup', got {exp_mode!r}.",
                "Use exploration_mode='advisory_lookup' (with legal 12-bucket context_bucket) or 'not_required' for matched in (1, 2).",
            )
        if exp_mode == "advisory_lookup" and cb_val not in VALID_CONTEXT_BUCKETS:
            _err(
                "wiki_scan.context_bucket",
                "INVALID_CONTEXT_BUCKET",
                f"exploration_mode='advisory_lookup' requires valid 12-bucket context_bucket, got {cb_val!r}.",
                "Record the legal 12-bucket context_bucket returned by bayesian_select_playbooks.",
            )

    raw_pfa = ws.get("primary_feedback_applied")
    pfa_val = _clean_str(raw_pfa)
    if raw_pfa is not None and pfa_val != "":
        if pfa_val not in VALID_PRIMARY_FEEDBACK_APPLIED:
            _err(
                "wiki_scan.primary_feedback_applied",
                "INVALID_PRIMARY_FEEDBACK_APPLIED",
                f"wiki_scan.primary_feedback_applied must be one of {sorted(VALID_PRIMARY_FEEDBACK_APPLIED)}, got {pfa_val!r}.",
                "Set wiki_scan.primary_feedback_applied to none|reinforced|reversed_to_va_bayesian|reversed_to_residual|conflict_capped.",
            )

    raw_drift = ws.get("drift_alert_ids")
    drift_alert_ids: List[str] = []
    if raw_drift is not None:
        if not isinstance(raw_drift, list) or not all(isinstance(x, str) and x.strip() for x in raw_drift):
            _err(
                "wiki_scan.drift_alert_ids",
                "INVALID_DRIFT_ALERT_IDS",
                "wiki_scan.drift_alert_ids must be a list of non-empty strings.",
                "Copy drift_alert_ids from bayesian_select_playbooks or set [].",
            )
        else:
            drift_alert_ids = list(dict.fromkeys(x.strip() for x in raw_drift))

    if raw_shadows is not None and not isinstance(raw_shadows, list):
        _err("wiki_scan.shadow_candidates", "INVALID_SHADOW_CANDIDATES", "shadow_candidates must be a list.", "Use a list of {page, direction} dicts.")
    elif isinstance(raw_shadows, list):
        for idx, item in enumerate(raw_shadows):
            if not isinstance(item, dict) or not _clean_str(item.get("page")) or not _clean_str(item.get("direction")):
                _err(
                    f"wiki_scan.shadow_candidates[{idx}]",
                    "MALFORMED_SHADOW_CANDIDATE",
                    "Each shadow_candidates element must be a {page, direction} object (bare strings forbidden).",
                    "Replace bare strings with {page: 'playbooks/... or H<k>', direction: '主胜|平|客胜|主不败|客不败'}.",
                )
                continue
            if _clean_shadow_dir(item.get("direction")) not in VALID_1X2_SHADOW_DIRS:
                _err(
                    f"wiki_scan.shadow_candidates[{idx}].direction",
                    "INVALID_SHADOW_DIRECTION",
                    f"Unsupported shadow 1X2 direction {item.get('direction')!r}.",
                    "Use one of 主胜|平|客胜|主不败|客不败 (H2/H7 AH-only drafts stay out of 1X2 shadow_candidates).",
                )

    raw_ws_rows = ws.get("rows", 9)
    if raw_ws_rows is None:
        ws_rows_val = 9
    elif isinstance(raw_ws_rows, int) and not isinstance(raw_ws_rows, bool) and raw_ws_rows > 0:
        ws_rows_val = raw_ws_rows
    else:
        _err("wiki_scan.rows", "INVALID_WIKI_ROWS", f"wiki_scan.rows must be a positive integer, got {raw_ws_rows!r}.", "Set wiki_scan.rows to 9 (matching wiki/index.md#三).")
        ws_rows_val = 9

    if cb_val and cb_val not in VALID_CONTEXT_BUCKETS and not needs_bandit and not (matched in (1, 2) and exp_mode == "advisory_lookup"):
        _err("wiki_scan.context_bucket", "INVALID_CONTEXT_BUCKET", f"Invalid wiki_scan.context_bucket={cb_val!r}.", "Use a valid 12-bucket key (<league_tier>:<ah_tier>) or omit when matched<=2.")

    ah_regime_str = _clean_str(regime.get("ah_tier_and_refund"))
    ah_num, ah_bucket = _extract_numeric_ah_bucket(ah_regime_str)
    exp_lt = _normalize_league_tier(league, _clean_str(regime.get("league_tier")))
    if ah_num is None or ah_bucket is None:
        _err(
            "regime.ah_tier_and_refund",
            "MISSING_NUMERIC_AH_LINE",
            f"regime.ah_tier_and_refund must include an explicit signed numeric handicap line (e.g. '中盘(-0.5) ; no_refund'), got {ah_regime_str!r}.",
            "Include parenthesized signed/decimal handicap line such as (-0.25), (-0.5), (-0.75), (-1.0), or (0.0) while keeping handicap-tier-taxonomy.md Chinese tier labels.",
        )
    elif cb_val in VALID_CONTEXT_BUCKETS:
        cb_lt, cb_ah = cb_val.split(":", 1)
        if cb_ah != ah_bucket:
            _err(
                "wiki_scan.context_bucket",
                "CONTEXT_BUCKET_AH_MISMATCH",
                f"wiki_scan.context_bucket AH tier ({cb_ah}) conflicts with numeric handicap {ah_num:g} ({ah_bucket}) in regime.ah_tier_and_refund.",
                f"Pass regime.ah_tier_and_refund with explicit numeric line into bayesian_select_playbooks so context_bucket ends with ':{ah_bucket}'.",
            )
        if exp_lt != "unknown" and cb_lt != exp_lt:
            _err(
                "wiki_scan.context_bucket",
                "CONTEXT_BUCKET_LEAGUE_MISMATCH",
                f"wiki_scan.context_bucket league tier ({cb_lt}) conflicts with league/regime ({exp_lt}).",
                f"Pass matching league and regime.league_tier so context_bucket starts with '{exp_lt}:'.",
            )

    # Gate 7: Conformal & Venn-Abers 3-way parity
    conf_in = dec.get("conformal") if isinstance(dec.get("conformal"), dict) else {}
    conf_status = _clean_str(conf_in.get("status") or "insufficient_calibration")
    va_status = _clean_str(conf_in.get("venn_abers_status") or "unready").lower()
    va_overlap = conf_in.get("venn_abers_overlap")
    if va_status == "ok" and not isinstance(va_overlap, bool):
        _err("decision.conformal.venn_abers_overlap", "MISSING_VA_OVERLAP_BOOL", "venn_abers_status=='ok' requires boolean venn_abers_overlap.", "Copy boolean venn_abers.top1_lo_vs_other_max_hi_overlap from conformal_predict_1x2.")
    raw_alpha_target = conf_in.get("alpha_target")
    if raw_alpha_target is None:
        alpha_target_val = 0.20
    elif isinstance(raw_alpha_target, (int, float)) and not isinstance(raw_alpha_target, bool) and math.isfinite(float(raw_alpha_target)):
        alpha_target_val = float(raw_alpha_target)
    else:
        _err("decision.conformal.alpha_target", "INVALID_ALPHA_TARGET", f"alpha_target must be a finite number or null, got {raw_alpha_target!r}.", "Set decision.conformal.alpha_target to 0.20.")
        alpha_target_val = 0.20

    raw_argmax_class = _CLASSES_ORDERED[max(range(3), key=lambda k: norm_p[k])] if norm_p is not None else None
    raw_va_probs = conf_in.get("va_calibrated_probs")
    va_probs_clean: Optional[List[float]] = None
    if raw_va_probs is not None:
        va_probs_clean = _validate_prob_triple(raw_va_probs)
        if va_probs_clean is None:
            _err(
                "decision.conformal.va_calibrated_probs",
                "INVALID_VA_CALIBRATED_PROBS",
                "va_calibrated_probs must be 3 finite floats in [0, 1] summing to 1.0 ± 1e-3.",
                "Copy venn_abers.va_calibrated_probs directly from conformal_predict_1x2.",
            )

    raw_va_top1 = conf_in.get("va_top1_class")
    va_top1_clean = _clean_str(raw_va_top1).upper() if raw_va_top1 is not None else ""
    if raw_va_top1 is not None and va_top1_clean != "":
        if va_top1_clean not in VALID_CLASS_CODES:
            _err(
                "decision.conformal.va_top1_class",
                "INVALID_VA_TOP1_CLASS",
                f"va_top1_class must be H|D|A, got {raw_va_top1!r}.",
                "Copy venn_abers.va_top1_class ('H', 'D', or 'A') from conformal_predict_1x2.",
            )

    raw_va_rev = conf_in.get("va_top1_reversal")
    va_rev_clean: Optional[bool] = None
    if raw_va_rev is not None:
        if not isinstance(raw_va_rev, bool):
            _err(
                "decision.conformal.va_top1_reversal",
                "INVALID_VA_TOP1_REVERSAL",
                f"va_top1_reversal must be a boolean, got {raw_va_rev!r}.",
                "Set va_top1_reversal to boolean (va_top1_class != raw_oo_epc_argmax).",
            )
        else:
            va_rev_clean = raw_va_rev
            if va_top1_clean in VALID_CLASS_CODES and raw_argmax_class is not None:
                exp_rev = va_top1_clean != raw_argmax_class
                if va_rev_clean != exp_rev:
                    _err(
                        "decision.conformal.va_top1_reversal",
                        "VA_TOP1_REVERSAL_MISMATCH",
                        f"va_top1_reversal={va_rev_clean} conflicts with va_top1_class={va_top1_clean!r} vs raw_oo_epc_argmax={raw_argmax_class!r} (expected {exp_rev}).",
                        "Set va_top1_reversal to match (va_top1_class != raw_oo_epc_argmax).",
                    )

    raw_va_elig = conf_in.get("va_primary_feedback_eligible")
    va_elig_clean: Optional[bool] = None
    if raw_va_elig is not None:
        if not isinstance(raw_va_elig, bool):
            _err(
                "decision.conformal.va_primary_feedback_eligible",
                "INVALID_VA_FEEDBACK_ELIGIBLE",
                f"va_primary_feedback_eligible must be a boolean, got {raw_va_elig!r}.",
                "Copy boolean venn_abers.va_primary_feedback_eligible from conformal_predict_1x2.",
            )
        else:
            va_elig_clean = raw_va_elig

    raw_res_probs = conf_in.get("residual_probs")
    res_probs_clean: Optional[List[float]] = None
    if raw_res_probs is not None:
        res_probs_clean = _validate_prob_triple(raw_res_probs)
        if res_probs_clean is None:
            _err(
                "decision.conformal.residual_probs",
                "INVALID_RESIDUAL_PROBS",
                "residual_probs must be 3 finite floats in [0, 1] summing to 1.0 ± 1e-3.",
                "Copy residual_model.residual_probs directly from conformal_predict_1x2.",
            )

    raw_res_top1 = conf_in.get("residual_top1_class")
    res_top1_clean = _clean_str(raw_res_top1).upper() if raw_res_top1 is not None else ""
    if raw_res_top1 is not None and res_top1_clean != "":
        if res_top1_clean not in VALID_CLASS_CODES:
            _err(
                "decision.conformal.residual_top1_class",
                "INVALID_RESIDUAL_TOP1_CLASS",
                f"residual_top1_class must be H|D|A, got {raw_res_top1!r}.",
                "Copy residual_model.residual_top1_class ('H', 'D', or 'A') from conformal_predict_1x2.",
            )

    raw_res_elig = conf_in.get("residual_feedback_eligible")
    res_elig_clean: Optional[bool] = None
    if raw_res_elig is not None:
        if not isinstance(raw_res_elig, bool):
            _err(
                "decision.conformal.residual_feedback_eligible",
                "INVALID_RESIDUAL_FEEDBACK_ELIGIBLE",
                f"residual_feedback_eligible must be a boolean, got {raw_res_elig!r}.",
                "Copy boolean residual_model.residual_feedback_eligible from conformal_predict_1x2.",
            )
        else:
            res_elig_clean = raw_res_elig

    raw_res_hs = conf_in.get("residual_health_state")
    res_hs_clean: Optional[str] = None
    if raw_res_hs is not None:
        if not isinstance(raw_res_hs, str):
            _err(
                "decision.conformal.residual_health_state",
                "INVALID_RESIDUAL_HEALTH_STATE",
                f"residual_health_state must be a string, got {raw_res_hs!r}.",
                "Copy residual_model.residual_health_state string from conformal_predict_1x2.",
            )
        else:
            res_hs_clean = _clean_str(raw_res_hs)

    # Gate 6b: A receipt can be verified locally. The independent host record is required before sealing.
    verified_arbiter = None
    if phase == "prematch":
        authority_errors = _authority_errors(dec, picks, mv, ah_bucket, match_id, db_sha, odds_cutoff,
                                             ko_str, dref.get("devig"))
        if known_replay:
            authority_errors.append("INVALID_ARBITER_REPLAY")
        for error in authority_errors:
            _err("decision.primary_arbiter", error, "Prematch authority is missing or inconsistent.",
                 "Reconcile the actual arbitrate_primary_1x2 result, call ID, market evidence and both picks.")
        if not authority_errors:
            verified_arbiter = dec["primary_arbiter"]
    elif "primary_arbiter" in dec or "arbiter_call_id" in dec:
        _err("decision.primary_arbiter", "INVALID_ARBITER_SCOPE", "Only prematch cards use production authority.",
             "Keep live and replay records separate from prematch calls.")
    enforce_playbook_preconditions(
        picks_1x2_primary=p1,
        picks_1x2_secondary=p2,
        norm_p=norm_p,
        market_vector=mv,
        wiki_scan=ws,
        wiki_hits=wiki_hits_list,
        contract_card=cc,
        verified_arbiter=verified_arbiter,
        drift_alert_ids=drift_alert_ids,
        add_err=_err,
    )

    alt_flip_qualified = _normalize_alt_flip_qualified(verified_arbiter)
    if verified_arbiter is None and isinstance(dec.get("alt_flip_qualified"), list):
        alt_flip_qualified = _normalize_alt_flip_qualified({"alt_flip_qualified": dec["alt_flip_qualified"]})
        if alt_flip_qualified and norm_p is not None and p1 in VALID_1X2:
            raw_top_idx = norm_p.index(max(norm_p))
            raw_top_code = ("H", "D", "A")[raw_top_idx]
            pick_code = {"胜": "H", "平": "D", "负": "A"}.get(p1)
            if pick_code == raw_top_code:
                _check_alt_flip_counterproof(
                    {
                        "recommended_primary": pick_code,
                        "market_top1": raw_top_code,
                        "alt_flip_qualified": alt_flip_qualified,
                    },
                    cc,
                    _err,
                )

    # Gate 7b: Optional decision.tri_goals (from infer_total_goals_tri_market)
    tri_in = dec.get("tri_goals")
    tri_out: Optional[Dict[str, Any]] = None
    if tri_in is not None:
        if not isinstance(tri_in, dict):
            _err("decision.tri_goals", "INVALID_TRI_GOALS", "decision.tri_goals must be a dict when provided.", "Copy compact summary from infer_total_goals_tri_market or omit.")
        else:
            raw_mbp = tri_in.get("market_baseline_prob")
            if not isinstance(raw_mbp, (int, float)) or isinstance(raw_mbp, bool) or not math.isfinite(float(raw_mbp)) or not (0.0 < float(raw_mbp) < 1.0):
                _err("decision.tri_goals.market_baseline_prob", "INVALID_TRI_GOALS_BASELINE", f"market_baseline_prob must be strictly in (0, 1), got {raw_mbp!r}.", "Copy unconditional.all_pairs[picks.total_goals] (or recommended_summary.market_baseline_prob) from infer_total_goals_tri_market.")
            else:
                tri_out = {"market_baseline_prob": round(float(raw_mbp), 4)}
                for k_str in ("unconditional_top1", "conditional_top1"):
                    v_str = _clean_str(tri_in.get(k_str))
                    if v_str:
                        tri_out[k_str] = v_str
                for k_num in ("implied_total", "fit_rmse"):
                    v_num = tri_in.get(k_num)
                    if isinstance(v_num, (int, float)) and not isinstance(v_num, bool) and math.isfinite(float(v_num)):
                        tri_out[k_num] = round(float(v_num), 4 if k_num == "implied_total" else 5)
                if isinstance(tri_in.get("shifted_by_ah"), bool):
                    tri_out["shifted_by_ah"] = tri_in["shifted_by_ah"]

    # Gate 8: Falsifiers, premortem, col6_decode
    if not isinstance(falsifiers, list):
        _err("falsifiers", "MISSING_FALSIFIERS", "falsifiers must be a list containing F1 and F2.", "Provide F1 and F2 quantitative falsifier objects.")
        f_list: List[Dict[str, Any]] = []
    else:
        f_list = [f for f in falsifiers if isinstance(f, dict)]
        f_ids = {_clean_str(f.get("id")).upper() for f in f_list if _clean_str(f.get("trigger"))}
        for req_f in ("F1", "F2"):
            if req_f not in f_ids:
                _err("falsifiers", "MISSING_FALSIFIER_ID", f"Missing quantitative falsifier {req_f} with non-empty trigger.", f"Add falsifier {req_f} with quantitative trigger condition.")
        if verified_arbiter:
            for error in _check_triggers(verified_arbiter, f_list):
                _err("falsifiers", error, "Frozen trigger mismatch.", "Use the two original evidence triggers.")
    if not _clean_str(premortem.get("failed_because")):
        _err("premortem.failed_because", "MISSING_PREMORTEM", "Missing premortem.failed_because.", "Write past-tense premortem failure narrative.")
    if not col6_decode or "\n" in col6_decode or "`" in col6_decode:
        _err("col6_decode", "INVALID_COL6_DECODE", "col6_decode must be a non-empty single line with zero newlines and zero backticks.", "Write a 60-90 char plain-Chinese Stage-3 column-6 decode without newlines or backticks.")

    if errors:
        return None, None, None, errors

    assert norm_p is not None
    # Build canonical card_version: 3 dict with wiki_scan placed early (<= L100 guaranteed!)
    prob_source = _clean_str((dec.get("probabilities") or {}).get("source") or "平博177 OO-EPC")
    source_short = prob_source.split("（", 1)[0].split("(", 1)[0][:20]
    oo_display = f"胜 {norm_p[0] * 100:.1f}% / 平 {norm_p[1] * 100:.1f}% / 负 {norm_p[2] * 100:.1f}%（{source_short}）"
    ca_conf_tier = conf_in.get("tier") if conf_status == "ok" else "insufficient_calibration"
    ca_conf_size = conf_in.get("set_size") if conf_status == "ok" else None
    ca_va_overlap = va_overlap if isinstance(va_overlap, bool) else None
    syn_bullets = _project_synthesis_bullets(payload, steps_by_no, cc)

    worker_receipt = {
        "state": "ready_to_seal",
        "matchId": match_id,
        "evo_task_id": evo_task_id,
        "ontology_version": onto_ver,
        "db_path": db_path,
        "db_sha256": db_sha,
    }
    td_in = dec.get("three_dimensions") if isinstance(dec.get("three_dimensions"), dict) else {}
    ctx_in = dec.get("context") if isinstance(dec.get("context"), dict) else {}
    ws_out: Dict[str, Any] = {
        "table": _clean_str(ws.get("table") or "index.md#三"),
        "rows": ws_rows_val,
        "matched": matched,
        "conflict_winner": _clean_str(ws.get("conflict_winner") or "primary"),
        "conflict_reason": _clean_str(ws.get("conflict_reason")),
    }
    if cb_val:
        ws_out["context_bucket"] = cb_val
    if exp_mode:
        ws_out["exploration_mode"] = exp_mode
    elif not needs_bandit:
        ws_out["exploration_mode"] = "not_required"
    if res_sel:
        ws_out["residual_selected"] = res_sel
    if isinstance(raw_shadows, list):
        ws_out["shadow_candidates"] = raw_shadows
    elif needs_bandit:
        ws_out["shadow_candidates"] = []
    if pfa_val:
        ws_out["primary_feedback_applied"] = pfa_val
    if raw_drift is not None:
        ws_out["drift_alert_ids"] = drift_alert_ids

    conformal_out: Dict[str, Any] = {
        "status": conf_status,
        "method": _clean_str(conf_in.get("method") or "LAC-Mondrian-ACI-VA"),
        "alpha_target": alpha_target_val,
        "alpha_t": conf_in.get("alpha_t", 0.20),
        "n_cal": conf_in.get("n_cal", 0),
        "prediction_set": conf_in.get("prediction_set") if conf_status == "ok" else None,
        "set_size": ca_conf_size,
        "tier": conf_in.get("tier") if conf_status == "ok" else None,
        "q_hat_lac": conf_in.get("q_hat_lac") if conf_status == "ok" else None,
        "mondrian_draw_alert": bool(conf_in.get("mondrian_draw_alert", False)),
        "venn_abers_status": va_status,
        "venn_abers_p_range": conf_in.get("venn_abers_p_range"),
        "venn_abers_overlap": ca_va_overlap,
    }
    if va_probs_clean is not None:
        conformal_out["va_calibrated_probs"] = va_probs_clean
    if va_top1_clean:
        conformal_out["va_top1_class"] = va_top1_clean
    if va_rev_clean is not None:
        conformal_out["va_top1_reversal"] = va_rev_clean
    if va_elig_clean is not None:
        conformal_out["va_primary_feedback_eligible"] = va_elig_clean
    if res_probs_clean is not None:
        conformal_out["residual_probs"] = res_probs_clean
    if res_top1_clean:
        conformal_out["residual_top1_class"] = res_top1_clean
    if res_elig_clean is not None:
        conformal_out["residual_feedback_eligible"] = res_elig_clean
    if res_hs_clean:
        conformal_out["residual_health_state"] = res_hs_clean

    card_doc: Dict[str, Any] = {
        "worker_receipt": worker_receipt,
        **({"known_answer_replay": True} if known_replay else {}),
        "announce": {
            "comprehensive_assessment": {
                "match_header": f"{code} | {match_id} | {home} vs {away} | 开球 {ko_str} | 分析 {at_str}",
                "picks": {"1x2_primary": p1, "1x2_secondary": p2, "ah": ah_pick, "total_goals": tg_pick, "ou": ou_pick},
                "poisson_status": "暂停（未算）",
                "oo_epc_probabilities": oo_display,
                "coverage": _clean_str(dref.get("coverage") or dref.get("euro_coverage")),
                "key_points": syn_bullets["key_points"],
                "doubts": syn_bullets["doubts"],
                "contradictions": syn_bullets["contradictions"],
                "confidence": conf_level,
                "conformal_tier": ca_conf_tier,
                "conformal_set_size": ca_conf_size,
                "venn_abers_overlap": ca_va_overlap,
                **({"va_top1_reversal": va_rev_clean} if va_rev_clean is not None else {}),
                "primary_vs_ah_aligned": primary_vs_ah_aligned,
                "alt_flip_qualified": alt_flip_qualified,
                "risks": syn_bullets["risks"],
            },
            "memory_summary": {
                "card_version": 3,
                "identity": {
                    "matchId": match_id,
                    "league": league,
                    "homeTeam": home,
                    "awayTeam": away,
                    "kickoffTime": ko_str,
                    "analysisTime": at_str,
                    **({"sporttery_goal_line": sp_goal_line} if sp_goal_line else {}),
                },
                "regime": {
                    "league_tier": _clean_str(regime.get("league_tier")),
                    "ah_tier_and_refund": ah_regime_str,
                    "ou_tier": _clean_str(regime.get("ou_tier")),
                },
                "wiki_scan": ws_out,
                "wiki_hits": wiki_hits_list,
                "market_vector": mv,
                "data_ref": {
                    "ontology_version": onto_ver,
                    "evo_task_id": evo_task_id,
                    "seven_tables_zero_truncation": True,
                    "constraints_checked": c_checked,
                    "constraints_total": len(c_checked),
                    "constraints_failed": [],
                    "constraints_source": "resolve",
                    "resolve_truncated": False,
                    "truncated_events": [],
                    "events_count": events_count,
                    "semantic_calls_count": semantic_calls_count,
                    "roster_target": "21 Euro + 7 AH + 7 OU",
                    "resolved_count": resolved_count_str,
                    "euro_coverage": _clean_str(dref.get("euro_coverage") or dref.get("coverage")),
                    "db_path": db_path,
                    "db_sha256": db_sha,
                    "odds_cutoff": odds_cutoff,
                    "devig": _clean_str(dref.get("devig") or "OO-EPC"),
                    "coverage": _clean_str(dref.get("coverage") or dref.get("euro_coverage")),
                    "coverage_manifest": manifest,
                    "task_completion": {"status": "ready_to_seal", "verified_by": "pending_finish_ontology_task"},
                    "worker_receipt": "ready_to_seal",
                    "research": {
                        "paper_application": "paper-application-v2",
                        "analysis_version": f"{match_id}+{at_str}",
                        "analysis_phase": phase,
                        "odds_companies_time": _clean_str(meta.get("odds_companies_time")),
                        "injury_source": _clean_str(meta.get("injury_source")),
                    },
                },
                "decision": {
                    "context": {
                        "injury_verification": _clean_str(ctx_in.get("injury_verification")),
                        "motivation": _clean_str(ctx_in.get("motivation")),
                        "not_collected": "按设计不采集",
                    },
                    "primary": p1,
                    "secondary": p2,
                    **({"primary_arbiter": verified_arbiter, "arbiter_call_id": dec["arbiter_call_id"]}
                       if verified_arbiter else {}),
                    "three_dimensions": {
                        "winner": _clean_str(td_in.get("winner") or f"首选{p1} / 次选{p2}"),
                        "margin": _clean_str(td_in.get("margin") or ah_pick),
                        "total_goals": _clean_str(td_in.get("total_goals") or ou_pick),
                    },
                    "probabilities": {
                        "home": norm_p[0],
                        "draw": norm_p[1],
                        "away": norm_p[2],
                        "source": prob_source,
                    },
                    "confidence": conf_level,
                    "conformal": conformal_out,
                    **({"tri_goals": tri_out} if tri_out is not None else {}),
                },
                "ten_steps": ordered_steps,
                "mechanism": {
                    "graph_genes": _clean_str(mech.get("graph_genes")),
                    "contract_card": cc,
                },
                "falsifiers": f_list,
                "premortem": {"failed_because": _clean_str(premortem.get("failed_because"))},
            },
        },
    }

    evidence_ids = list(dict.fromkeys(_clean_str(m.get("event_id")) for m in manifest if _clean_str(m.get("event_id"))))
    final_answer = {
        "identity": {"matchId": match_id, "homeTeam": home, "awayTeam": away, "kickoffTime": ko_str},
        "probabilities": {"home": norm_p[0], "draw": norm_p[1], "away": norm_p[2], "devig_method": "devig_oo_epc_batch"},
        "verdict": {
            "primary": p1,
            "secondary": p2,
            "AH": ah_pick,
            "total_goals": tg_pick,
            "OU": ou_pick,
            "confidence": conf_level,
            "conformal_tier": ca_conf_tier,
            "conformal_set_size": ca_conf_size,
            "venn_abers_overlap": ca_va_overlap,
        },
        "evidence": evidence_ids,
        "coverage": {
            "constraints_checked": len(c_checked),
            "constraints_total": len(c_checked),
            "constraints_failed": [],
            "constraints_source": "resolve",
            "resolve_truncated": False,
            "events_count": events_count,
            "truncated_events": [],
            "semantic_calls_count": semantic_calls_count,
        },
        "source": {
            "db_path": db_path,
            "db_sha256": db_sha,
            "ontology_version": onto_ver,
            "task_id": evo_task_id,
        },
    }
    fa_bytes = len(json.dumps(final_answer, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    if fa_bytes > FINAL_ANSWER_MAX_BYTES:
        _err("final_answer", "FINAL_ANSWER_TOO_LARGE", f"Built final_answer is {fa_bytes} B (> {FINAL_ANSWER_MAX_BYTES} B cap).", "Keep picks.ah, picks.ou, and evidence event_id strings compact.")
        return None, None, None, errors

    yaml_text = _render_canonical_yaml(card_doc)
    card_bytes = len(yaml_text.encode("utf-8"))
    advisory_warnings: List[str] = []
    if primary_vs_ah_warning:
        advisory_warnings.append(primary_vs_ah_warning)
    if secondary_bait_warning:
        advisory_warnings.append(secondary_bait_warning)
    if card_bytes > CARD_ADVISORY_MAX_BYTES:
        sec_sizes = sorted(
            (
                ("primary_arbiter", len(yaml.safe_dump(verified_arbiter, allow_unicode=True, sort_keys=False).encode("utf-8"))),
                ("ten_steps", len(yaml.safe_dump(ordered_steps, allow_unicode=True, sort_keys=False).encode("utf-8"))),
                ("contract_card", len(yaml.safe_dump(cc, allow_unicode=True, sort_keys=False).encode("utf-8"))),
                ("wiki_hits", len(yaml.safe_dump(wiki_hits_list, allow_unicode=True, sort_keys=False).encode("utf-8"))),
                ("market_vector", len(yaml.safe_dump(mv, allow_unicode=True, sort_keys=False).encode("utf-8"))),
            ),
            key=lambda it: it[1],
            reverse=True,
        )
        top_str = ", ".join(f"{k}={v}B" for k, v in sec_sizes[:2])
        advisory_warnings.append(
            f"card_bytes={card_bytes} exceeds {CARD_ADVISORY_MAX_BYTES} B advisory target (largest: {top_str}); canonical YAML is already written (do NOT run --pack-inplace again on YAML)."
        )

    target_path = output_override or (repo_root / "data" / sales_date / "cards" / f"{match_id}.yaml")
    ko_short = re.sub(r"^\d{4}-", "", ko_str)
    meta_index_row = f"| {code} | {match_id} | {home} vs {away} | {p1} / {p2} | {ah_pick} | {tg_pick} | {conf_level} | [cards/{match_id}.yaml](cards/{match_id}.yaml) |"
    col3 = f"**{p1}** / {p2}"
    if verified_arbiter:
        col3 += f" <!-- primary:{match_id} {dec['arbiter_call_id']} {verified_arbiter['result_sha256']} -->"
    receipt: Dict[str, Any] = {
        "status": "ok",
        **({"arbiter_pointer": _arbiter_pointer(dec)} if verified_arbiter else {}),
        "card_path": str(target_path),
        "card_bytes": card_bytes,
        "primary_vs_ah_aligned": primary_vs_ah_aligned,
        "alt_flip_qualified": alt_flip_qualified,
        "advisory_warnings": advisory_warnings,
        "worker_receipt": {"state": "ready_to_seal", "matchId": match_id, "evo_task_id": evo_task_id, "ontology_version": onto_ver},
        "final_answer": final_answer,
        "meta_index_row": meta_index_row,
        "eight_col_base": {
            "col1_time": f"{code} {ko_short}",
            "col2_teams": f"{home} vs {away}",
            "col3_1x2": col3,
            "col4_ah": ah_pick,
            "col5_goals": tg_pick,
            "col6_probs": f"胜 {norm_p[0] * 100:.1f}% / 平 {norm_p[1] * 100:.1f}% / 负 {norm_p[2] * 100:.1f}%",
            "col7_decode": col6_decode,
        },
    }
    rcpt_bytes = len(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    if rcpt_bytes > RECEIPT_MAX_BYTES:
        _err("receipt", "RECEIPT_TOO_LARGE", f"Pointer receipt is {rcpt_bytes} B (> {RECEIPT_MAX_BYTES} B cap).", "Shorten col6_decode (target 60-90 CJK chars) or picks strings so receipt stays <= 3072 B.")
        return None, None, None, errors

    return receipt, yaml_text, target_path, []


def worker_handoff(receipt: dict) -> dict:
    """Keep all four handoff fields intact. Column three already carries the call and result pointer."""
    return {key: receipt[key] for key in ("worker_receipt", "final_answer", "meta_index_row", "eight_col_base")}


def verify_handoff(doc: dict, record: dict) -> dict:
    """Compare an unsealed card with the host's independent MCP trace. Never seal or write."""
    rejected = {"status": "unverified"}
    try:
        wr = doc["worker_receipt"]
        ms = doc["announce"]["memory_summary"]
        picks = doc["announce"]["comprehensive_assessment"]["picks"]
        ident, ref, decision = ms["identity"], ms["data_ref"], ms["decision"]
        if (doc.get("known_answer_replay", False) is not False or ms["card_version"] != 3
                or ref["research"]["analysis_phase"] != "prematch"
                or wr["state"] != "ready_to_seal" or wr["matchId"] != ident["matchId"]
                or ref["task_completion"] != {"status": "ready_to_seal", "verified_by": "pending_finish_ontology_task"}
                or any(not wr[key] or wr[key] != ref[key]
                       for key in ("db_sha256", "db_path", "evo_task_id", "ontology_version"))):
            return rejected
        result = decision["primary_arbiter"]
        if (record["tool"] != "arbitrate_primary_1x2" or record["call_id"] != decision["arbiter_call_id"]
                or arbiter.digest(record["arguments"]) != result["input_sha256"]
                or arbiter.digest(record["result"]) != arbiter.digest(result)):
            return rejected
        _, tier = _extract_numeric_ah_bucket(ms["regime"]["ah_tier_and_refund"])
        errors = _authority_errors(decision, picks, ms["market_vector"], tier, ident["matchId"],
                                   ref["db_sha256"], ref["odds_cutoff"], ident["kickoffTime"], ref["devig"])
        if errors:
            return {**rejected, "errors": errors}
        received = _parse_ts(record.get("received_at"), require_tz=True)
        if not (_parse_ts(ref["odds_cutoff"], require_tz=True) <= _parse_ts(ident["analysisTime"])
                <= received < _parse_ts(ident["kickoffTime"])):
            return rejected
        errors.extend(_check_triggers(result, ms["falsifiers"]))
        scan = ms["wiki_scan"]
        enforce_playbook_preconditions(
            decision["primary"], decision["secondary"], _normalize_probs(decision["probabilities"], prematch=True),
            ms["market_vector"], scan, ms["wiki_hits"], ms["mechanism"]["contract_card"], result,
            scan.get("drift_alert_ids", []), lambda field, code, message, hint: errors.append(code),
        )
        if errors:
            return {**rejected, "errors": errors}
        return {"status": "verified", "matchId": ident["matchId"], "primary": decision["primary"],
                "secondary": decision["secondary"], **_arbiter_pointer(decision)}
    except (KeyError, AttributeError, TypeError, ValueError, OverflowError, RecursionError):
        return rejected


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8-sig")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Deterministic Stage-2 card packer & validator (zero .db reads).")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pack-inplace", type=str, help="Read compact UTF-8 JSON from target card path, validate, and atomically rewrite canonical YAML in place.")
    mode.add_argument("--verify-handoff", type=str, help="Read card YAML and independently obtained MCP call JSON on stdin. Never writes.")
    mode.add_argument("--stdin", action="store_true", help="Read compact UTF-8 JSON from stdin (requires --write).")
    parser.add_argument("--write", action="store_true", help="Write canonical YAML when using --stdin.")
    parser.add_argument("--worker-handoff", action="store_true", help="Emit the cross-session pointer under 2048 UTF-8 bytes.")
    parser.add_argument("--output", type=str, default=None, help="Override output YAML path (with --stdin --write).")
    parser.add_argument("--repo-root", type=str, default=None, help="Repository root containing .evoontology/versions/ (default: auto-detected).")
    args = parser.parse_args(argv)

    repo_root = pathlib.Path(args.repo_root).resolve() if args.repo_root else pathlib.Path(__file__).resolve().parents[3]

    if args.verify_handoff is not None:
        checked = {"status": "unverified"}
        try:
            card = pathlib.Path(args.verify_handoff)
            raw = card.read_text(encoding="utf-8-sig")
            if not args.write and not args.output and raw.startswith('worker_receipt: { state: "ready_to_seal"'):
                doc = yaml.safe_load(raw)
                checked = verify_handoff(doc, json.load(sys.stdin))
                if checked["status"] == "verified" and card.stem.isdigit() and card.stem != checked["matchId"]:
                    checked = {"status": "unverified"}
        except (OSError, ValueError, yaml.YAMLError, RecursionError):
            checked = {"status": "unverified"}
        print(json.dumps(checked, ensure_ascii=False, separators=(",", ":")))
        return 0 if checked["status"] == "verified" else 1

    if args.stdin and not args.write:
        sys.stdout.write(json.dumps({
            "status": "error", "error_count": 1,
            "errors": [{"field": "cli", "code": "WRITE_FLAG_REQUIRED", "message": "--stdin requires --write.", "fix_hint": "Pass --stdin --write or use --pack-inplace <card_path>."}],
        }, ensure_ascii=False) + "\n")
        return 1

    try:
        if args.pack_inplace:
            target_override = pathlib.Path(args.pack_inplace)
            raw_text = target_override.read_text(encoding="utf-8-sig")
        else:
            target_override = pathlib.Path(args.output) if args.output else None
            raw_text = sys.stdin.read()
        payload = json.loads(raw_text)
    except (OSError, json.JSONDecodeError) as exc:
        sys.stdout.write(json.dumps({
            "status": "error", "error_count": 1,
            "errors": [{"field": "input", "code": "INVALID_JSON_INPUT", "message": str(exc), "fix_hint": "Ensure input is valid UTF-8 JSON."}],
        }, ensure_ascii=False) + "\n")
        return 1

    receipt, yaml_text, target_path, errors = pack_payload(payload, repo_root=repo_root, output_override=target_override)
    if errors or receipt is None or yaml_text is None or target_path is None:
        sys.stdout.write(json.dumps({"status": "error", "error_count": len(errors), "errors": errors}, ensure_ascii=False) + "\n")
        return 1

    output = worker_handoff(receipt) if args.worker_handoff else receipt
    encoded = json.dumps(output, ensure_ascii=False, separators=(",", ":"))
    if args.worker_handoff and len(encoded.encode("utf-8")) >= 2048:
        print(json.dumps({"status": "error", "error_count": 1, "errors": [{
            "field": "worker_handoff", "code": "HANDOFF_TOO_LARGE",
            "message": "Worker handoff must be under 2048 UTF-8 bytes.",
            "fix_hint": "Shorten display text in col6_decode. Preserve all source evidence and pointers."}]}))
        return 1
    _atomic_write_text(target_path, yaml_text)
    sys.stdout.write(encoded + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
