"""Deterministic post-review auditor, settler, anti-slop validator, and two-phase renderer.

Phases:
- `--phase audit`  (100% read-only, <8 KB): score-masked Aiyer Step 1.5 card audit.
- `--phase settle` (100% read-only, <8 KB): exact 1X2 / AH / OU / Parlay / Brier / IGN
  settlement, real half-time provenance receipts, and dual-miss `deep_review_cards`
  (covering BOTH 1X2 primary misses AND Asian Handicap misses).
- `--phase render` (default `--dry-run` read-only; `--apply` executes two-phase atomic
  writeback to `meta.md` below `<!-- SCRAPER:SCHEDULE:END -->` and `04` ledger):
  enforces anti-slop quality gates on LLM diagnosis JSON from `--diagnosis-stdin`,
  auto-injects verbatim English paper quotes from `nineteen-papers-execution-matrix.md`,
  and renders full-fidelity post-review markdown.

Hard invariants:
- NEVER reads `.db` files or `.evoontology/trajectories/*.json`.
- ZERO win/loss prediction rules or MZ causal attribution logic in code.
- `--phase audit` physically masks all FT/HT scores and match outcomes.
- `--phase render --apply` NEVER touches `<!-- SCRAPER:SCHEDULE:START/END -->`.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import re
import sys
import tempfile
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    raise SystemExit(f"PyYAML is required for settle_day.py: {exc}") from exc


_MCP_ROOT = str(pathlib.Path(__file__).resolve().parents[3] / "MCP" / "supodds-mcp")
if _MCP_ROOT not in sys.path:
    sys.path.insert(0, _MCP_ROOT)
from engines import arbiter, common, sync
from engines.common import CLASSES, instant as parse_timestamp
CN_TO_CLASS = {"胜": "H", "主胜": "H", "平": "D", "平局": "D", "负": "A", "客胜": "A"}
VALID_1X2_SHADOW_DIRS = frozenset(CN_TO_CLASS) | {"主不败", "客不败"}
VALID_BANDIT_MODES = frozenset({"bayes_ucb", "contextual_ts"})
_DRAFT_ID_RE = re.compile(r"^(?:drafts/)?(H\d+)(?:\.md)?$", flags=re.IGNORECASE)
VALID_RESIDUAL_CATEGORIES = frozenset({"Noise", "Gap-1", "Gap-2", "Gap-3"})
REQUIRED_FIVE_DIMS = (
    "levitt_bias",
    "winkelmann_timing",
    "constantinou_cross_market",
    "net_payout_vacuum",
    "macri_seven_tables",
)
LAZY_PHRASES = frozenset({"符合赛前判断", "符合判断", "命中", "无", "同上", "...", "略"})
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_CHINESE_LINES: Tuple[Tuple[str, float], ...] = (
    ("三球半", 3.5),
    ("三球", 3.0),
    ("两球半/三球", 2.75),
    ("两球半", 2.5),
    ("两球/两球半", 2.25),
    ("两球", 2.0),
    ("球半/两球", 1.75),
    ("球半", 1.5),
    ("一球/球半", 1.25),
    ("一球", 1.0),
    ("半球/一球", 0.75),
    ("半一", 0.75),
    ("半球", 0.5),
    ("平手/半球", 0.25),
    ("平半", 0.25),
    ("平手", 0.0),
)


def _clean_str(val: Any) -> str:
    return "" if val is None else str(val).strip()


def _normalize_wiki_page(raw: Any) -> str:
    s = _clean_str(raw).replace("\\", "/")
    for prefix in ("./", "skills/deep-analysis/wiki/", "deep-analysis/wiki/", "wiki/"):
        if s.startswith(prefix):
            s = s[len(prefix):]
    return s


def _atomic_write_text(path: pathlib.Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".settle_", suffix=".tmp", dir=str(path.parent))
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


def normalize_probs(probs_raw: Any) -> Optional[List[float]]:
    return common.normalize_probs(probs_raw)[0]


def parse_number_or_split(text: str) -> Optional[float]:
    m_split = re.search(r"([+-]?)\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", text)
    if m_split:
        sign_s, a_s, b_s = m_split.groups()
        sign = -1.0 if sign_s == "-" else 1.0
        return sign * (float(a_s) + float(b_s)) / 2.0
    m_num = re.search(r"([+-]?)\s*(\d+(?:\.\d+)?)", text)
    if m_num:
        sign_s, v_s = m_num.groups()
        sign = -1.0 if sign_s == "-" else 1.0
        return sign * float(v_s)
    return None


def parse_ah_pick(ah_text: str, home: str, away: str) -> Dict[str, Any]:
    raw = _clean_str(ah_text)
    if not raw:
        return {"raw": raw, "side": None, "line": None, "parse_status": "manual_check_required"}
    head = re.sub(r"[（(][^）)]*[）)]", " ", raw).strip()
    side: Optional[str] = None
    team_candidates = sorted(
        [(t, s) for t, s in ((home, "home"), (away, "away")) if t],
        key=lambda item: len(item[0]),
        reverse=True,
    )
    for tname, tside in team_candidates:
        if tname in head:
            side = tside
            break
    if side is None:
        if re.search(r"(?:^|[\s（(])客(?:队|让|受让|平手|\s|[+-]|\d)", raw) or "客平手" in raw:
            side = "away"
        elif re.search(r"(?:^|[\s（(])主(?:队|让|受让|平手|\s|[+-]|\d)", raw) or "主平手" in raw:
            side = "home"

    cleaned_for_num = head
    for tname, _ in team_candidates:
        cleaned_for_num = cleaned_for_num.replace(tname, " ")
    line = parse_number_or_split(cleaned_for_num)
    if line is None:
        for word, mag in _CHINESE_LINES:
            if word in raw:
                line = +mag if "受让" in raw else (-mag if "让" in raw else mag)
                break
    elif not re.search(r"[+-]\s*\d", cleaned_for_num):
        if "受让" in cleaned_for_num:
            line = abs(line)
        elif "让" in cleaned_for_num and line != 0.0:
            line = -abs(line)

    if side is None or line is None:
        return {"raw": raw, "side": side, "line": line, "parse_status": "manual_check_required"}
    return {"raw": raw, "side": side, "line": round(float(line), 4), "parse_status": "ok"}


def settle_quarter_line(margin: float, line: float) -> Tuple[str, float, int, str]:
    rem = round((abs(line) * 4.0) % 4.0)
    if rem in (0, 2):
        if margin > 1e-9:
            return "full_win", 1.0, 1, "✅ 命中"
        if abs(margin) <= 1e-9:
            return "push", 0.0, 0, "走水"
        return "full_loss", 0.0, 1, "❌ 未中"
    m1, m2 = margin - 0.25, margin + 0.25
    s1 = 1 if m1 > 1e-9 else (0 if abs(m1) <= 1e-9 else -1)
    s2 = 1 if m2 > 1e-9 else (0 if abs(m2) <= 1e-9 else -1)
    tot = s1 + s2
    if tot == 2:
        return "full_win", 1.0, 1, "✅ 命中"
    if tot == 1:
        return "half_win", 0.5, 1, "✅ 赢半"
    if tot == -1:
        return "half_loss", 0.0, 1, "❌ 输半"
    return "full_loss", 0.0, 1, "❌ 未中"


_SPORTTERY_AH_RE = re.compile(r"[\[\(（【]\s*([+-]\s*\d+)\s*[\]\)）】]\s*(让胜|让平|让负)")
_GOAL_BUCKET_TOKEN_RE = re.compile(r"(7\+|7\s*球\s*\+|[0-6])(?:\s*球)?")


def settle_sporttery_goals(tg_text: str, hg: int, ag: int) -> Dict[str, Any]:
    """Settle Sporttery 2-adjacent-bucket total goals (e.g. '1球 / 2球', '6球 / 7+球')."""
    raw = _clean_str(tg_text)
    if not raw:
        return {"raw": "", "parse_status": "empty", "hit": None, "denom": 0, "verdict": "—"}
    tokens = _GOAL_BUCKET_TOKEN_RE.findall(raw)
    if len(tokens) != 2:
        return {"raw": raw, "parse_status": "manual_check_required", "hit": None, "denom": 0, "verdict": "需核"}
    vals = [7 if tok.replace(" ", "").startswith("7") else int(tok.replace(" ", "")) for tok in tokens]
    a, b = vals[0], vals[1]
    if not (0 <= a < b <= 7 and b == a + 1):
        return {"raw": raw, "parse_status": "manual_check_required", "hit": None, "denom": 0, "verdict": "需核"}
    b_lbl = "7+" if b == 7 else str(b)
    norm = f"{a}球 / {b_lbl}球"
    actual_bucket = min(hg + ag, 7)
    hit_val = actual_bucket in (a, b)
    return {
        "raw": norm,
        "buckets": [a, b],
        "actual_goals": hg + ag,
        "parse_status": "ok",
        "hit": hit_val,
        "denom": 1,
        "verdict": "✅ 命中" if hit_val else "❌ 未中",
    }


def _settle_sporttery_hcap(ah_text: str, hg: int, ag: int) -> Optional[Dict[str, Any]]:
    """Settle Sporttery 3-way handicap [±N]让胜/让平/让负 against (hg + hcap) - ag."""
    m_sp = _SPORTTERY_AH_RE.search(_clean_str(ah_text))
    if not m_sp:
        return None
    hcap = int(m_sp.group(1).replace(" ", ""))
    sp_pick = m_sp.group(2)
    adj_diff = (hg + hcap) - ag
    actual_sp = "让胜" if adj_diff > 0 else ("让平" if adj_diff == 0 else "让负")
    hit_val = sp_pick == actual_sp
    return {
        "raw": _clean_str(ah_text),
        "kind": "sporttery_hcap",
        "pick": f"[{hcap:+d}]{sp_pick}",
        "side": "home" if hcap <= 0 else "away",
        "line": float(hcap),
        "parse_status": "ok",
        "result": "full_win" if hit_val else "full_loss",
        "credit": 1.0 if hit_val else 0.0,
        "denom": 1,
        "verdict": "✅ 命中" if hit_val else "❌ 未中",
        "hit": hit_val,
    }


def settle_ah(ah_text: str, home: str, away: str, hg: int, ag: int) -> Dict[str, Any]:
    sp_res = _settle_sporttery_hcap(ah_text, hg, ag)
    if sp_res is not None:
        return sp_res
    parsed = parse_ah_pick(ah_text, home, away)
    if parsed["parse_status"] != "ok":
        return {**parsed, "result": None, "credit": None, "denom": None, "verdict": "需人工核验"}
    backed_gd = (hg - ag) if parsed["side"] == "home" else (ag - hg)
    margin = float(backed_gd) + float(parsed["line"])
    result, credit, denom, verdict = settle_quarter_line(margin, float(parsed["line"]))
    return {**parsed, "backed_gd": backed_gd, "result": result, "credit": credit, "denom": denom, "verdict": verdict}


def _settle_single_ou_clause(clause: str, total_goals: int) -> Dict[str, Any]:
    raw = _clean_str(clause)
    if not raw:
        return {"raw": raw, "parse_status": "empty", "result": None, "verdict": "—"}
    cleaned = re.sub(r"[（(][^）)]*:\s*[^）)]*[）)]", " ", raw)
    direction: Optional[str] = None
    if "大" in cleaned:
        direction = "over"
    elif "小" in cleaned:
        direction = "under"
    elif re.search(r"防\s*(\d+)\s*球", cleaned):
        target = int(re.search(r"防\s*(\d+)\s*球", cleaned).group(1))
        hit = total_goals == target
        return {"raw": raw, "direction": "exact_goals", "line": float(target), "parse_status": "ok", "result": "full_win" if hit else "full_loss", "credit": 1.0 if hit else 0.0, "denom": 1, "verdict": "✅" if hit else "❌"}
    line = parse_number_or_split(cleaned)
    if direction is None or line is None:
        return {"raw": raw, "direction": direction, "line": line, "parse_status": "manual_check_required", "result": None, "verdict": "需核"}
    margin = (float(total_goals) - line) if direction == "over" else (line - float(total_goals))
    result, credit, denom, _ = settle_quarter_line(margin, line)
    short_v = {"full_win": "✅", "half_win": "赢半", "push": "走水", "half_loss": "输半", "full_loss": "❌"}[result]
    return {"raw": raw, "direction": direction, "line": round(line, 4), "parse_status": "ok", "result": result, "credit": credit, "denom": denom, "verdict": short_v}


def settle_ou(ou_text: str, hg: int, ag: int, published_in_recommend: bool) -> Dict[str, Any]:
    raw = _clean_str(ou_text)
    if not raw:
        return {"raw": raw, "published_in_recommend": published_in_recommend, "parse_status": "empty", "verdict_strict": "—", "verdict_coverage": "—"}
    parts = [p.strip() for p in re.split(r"[；;]", raw) if p.strip()]
    pri = _settle_single_ou_clause(parts[0], hg + ag)
    sec = _settle_single_ou_clause(parts[1], hg + ag) if len(parts) > 1 else None
    coverage_hit = (pri.get("result") in ("full_win", "half_win")) or bool(sec and sec.get("result") in ("full_win", "half_win"))
    return {
        "raw": raw,
        "published_in_recommend": published_in_recommend,
        "total_goals": hg + ag,
        "primary": pri,
        "secondary": sec,
        "coverage_hit": coverage_hit,
        "verdict_strict": pri.get("verdict", "—"),
        "verdict_coverage": "✅" if coverage_hit else "❌",
    }


def parse_meta_md(meta_path: pathlib.Path, mask_scores: bool) -> Dict[str, Any]:
    text = meta_path.read_text(encoding="utf-8-sig", errors="replace")
    lines = text.splitlines()
    scores, published = ({}, None) if mask_scores else common.finished_scores(meta_path.parent)
    schedule: List[Dict[str, Any]] = []
    recommend_rows: Dict[str, Dict[str, Any]] = {}
    parlays: List[Dict[str, Any]] = []
    in_schedule = in_recommend = in_post_review = False
    already_posted = published_ou = False
    sched_col_map: Dict[str, int] = {}
    rec_has_goals_col = False

    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if "<!-- SCRAPER:SCHEDULE:START -->" in stripped:
            in_schedule = True
            sched_col_map = {}
            continue
        if "<!-- SCRAPER:SCHEDULE:END -->" in stripped:
            in_schedule = False
            continue
        if stripped.startswith("## 推荐"):
            in_recommend, in_post_review = True, False
            continue
        if stripped.startswith("## 赛后复盘"):
            in_recommend, in_post_review = False, True
            continue
        if stripped.startswith("## ") and not stripped.startswith("## 推荐"):
            in_recommend = False

        if in_post_review and "统计写入：已入账" in stripped:
            already_posted = True

        if in_schedule and stripped.startswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if not sched_col_map and any(k in cells for k in ("比赛 ID", "比赛ID")):
                sched_col_map = {name: i for i, name in enumerate(cells)}
                continue
            if len(cells) >= 8 and re.fullmatch(r"\d{7}", cells[1]):
                code, mid, league, home, away, kickoff, status_cell, data_state = cells[:8]
                pm_idx = sched_col_map.get("Polymarket", 8)
                poly = cells[pm_idx] if pm_idx < len(cells) else "[官方未开盘]"
                gl_idx = sched_col_map.get("体彩让球")
                sp_gl = cells[gl_idx] if (gl_idx is not None and gl_idx < len(cells)) else ""
                entry: Dict[str, Any] = {
                    "line_no": idx, "code": code, "match_id": mid, "league": league,
                    "home": home, "away": away, "kickoff": kickoff, "data_state": data_state,
                    "polymarket": poly, "sporttery_goal_line": sp_gl,
                }
                if mask_scores:
                    entry["status"] = "hidden_in_audit"
                else:
                    if mid in scores and "完场" in status_cell:
                        hg, ag = scores[mid]
                        ht = re.search(r"半\s*(\d{1,2})\s*:\s*(\d{1,2})", status_cell)
                        ht_str = f"{int(ht[1])}:{int(ht[2])}" if ht else "N/A"
                        entry.update({"status": "completed", "home_goals": hg, "away_goals": ag, "full_time": f"{hg}:{ag}", "half_time": ht_str})
                    elif any(k in status_cell for k in ("取消", "延期", "腰斩")):
                        entry["status"] = "cancelled"
                    elif any(k in status_cell for k in ("未开", "未赛")):
                        entry["status"] = "not_started"
                    else:
                        entry["status"] = "in_progress"
                schedule.append(entry)

        if in_recommend:
            if stripped.startswith("|"):
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                if len(cells) >= 7 and cells[0] == "场次/时间":
                    if any("大小球" in h for h in cells):
                        published_ou = True
                    rec_has_goals_col = len(cells) >= 8 and any("总进球" in h for h in cells)
                elif len(cells) >= 7 and not cells[0].startswith(":---"):
                    m_code = re.match(r"(\S+)", cells[0])
                    code_key = m_code.group(1) if m_code else cells[0]
                    if rec_has_goals_col and len(cells) >= 8:
                        recommend_rows[code_key] = {
                            "line_no": idx, "col1_time": cells[0], "col2_teams": cells[1],
                            "col3_1x2": cells[2], "col4_ah": cells[3], "col5_goals": cells[4],
                            "col5_probs": cells[5], "col6_decode": cells[6], "col7_polymarket": cells[7],
                        }
                    else:
                        recommend_rows[code_key] = {
                            "line_no": idx, "col1_time": cells[0], "col2_teams": cells[1],
                            "col3_1x2": cells[2], "col4_ah": cells[3], "col5_goals": "",
                            "col5_probs": cells[4], "col6_decode": cells[5], "col7_polymarket": cells[6],
                        }
            elif stripped.startswith("- "):
                parsed_p = _parse_parlay_bullet(stripped, idx)
                if parsed_p is not None:
                    parlays.append(parsed_p)

    return {
        "schedule": schedule,
        "recommend_rows": recommend_rows,
        "deliveries": published,
        "parlays": parlays,
        "published_ou": published_ou,
        "already_posted_in_meta": already_posted,
    }


_PARLAY_LABEL_RE = re.compile(
    r"^-\s*(?:\*\*([^*：:]+?)\s*[：:]\s*\*\*|\*\*([^*]+?)\*\*\s*[：:]|([^：:\n]+?)\s*[：:])\s*(.+)$"
)
_PARLAY_PIPE_RE = re.compile(r"[｜|]")
_PARLAY_LEG_SEP_RE = re.compile(r"\s*×\s*|\s+[xX]\s+")
_PARLAY_ZERO_GROUP_RE = re.compile(r"(?<!\d)0\s*组")
_MATCH_CODE_RE = re.compile(r"周[一二三四五六日]\d{3}")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
PARLAY_TIER_KEYS: Tuple[str, str] = ("稳健/次稳 2 串 1", "博高赔 2 串 1")


def _fmt_signed_units_text(val: float) -> str:
    return f"{val:+.2f}" if abs(val) >= 1e-9 else "0.00"


def _fmt_signed_pct_text(val: Optional[float], fallback: str = "—") -> str:
    return fallback if val is None else f"{val:+.1f}%"


def _extract_leg_decimal_odds(clean_leg: str) -> Optional[float]:
    parens = re.findall(r"[（(]([^）)]+)[）)]", clean_leg)
    for grp in reversed(parens):
        m_pin = re.search(r"平博\s*([1-9]\d*\.\d+)", grp)
        if m_pin:
            val = float(m_pin.group(1))
            if val > 1.0:
                return val
        m_dec = re.search(r"(?<![+-@\d])([1-9]\d*\.\d+)", grp)
        if m_dec:
            val = float(m_dec.group(1))
            if val > 1.0:
                return val
        m_hk = re.search(r"@\s*(0\.\d+|1\.[0-4]\d)", grp)
        if m_hk:
            return round(1.0 + float(m_hk.group(1)), 4)
    return None


def _classify_parlay_tier(label: str, leg_count: int) -> Optional[str]:
    if leg_count != 2:
        return None
    if any(k in label for k in ("博高赔", "高赔", "搏冷", "博冷")):
        return "博高赔 2 串 1"
    return "稳健/次稳 2 串 1"


def _parse_parlay_bullet(stripped: str, line_no: int) -> Optional[Dict[str, Any]]:
    if "串" not in stripped:
        return None
    m_lbl = _PARLAY_LABEL_RE.match(stripped)
    if not m_lbl:
        return None
    label = (m_lbl.group(1) or m_lbl.group(2) or m_lbl.group(3) or "").strip()
    if "串" not in label:
        return None
    body = m_lbl.group(4).strip()
    body_head = _PARLAY_PIPE_RE.split(body, maxsplit=1)[0].strip()
    if _PARLAY_ZERO_GROUP_RE.search(body_head) or not _PARLAY_LEG_SEP_RE.search(body_head):
        return None
    if any(k in label or k in body for k in ("混投", "混合")):
        ptype = "混合串"
    elif "4 串 1" in label or "4串1" in label:
        ptype = "4 串 1"
    elif "3 串 1" in label or "3串1" in label:
        ptype = "3 串 1"
    else:
        ptype = "2 串 1"
    return {"line_no": line_no, "label": label, "parlay_type": ptype, "raw_text": body, "body_head": body_head}


def _settle_parlays(parlays: List[Dict[str, Any]], settled_by_match: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for p in parlays:
        body = p.get("body_head") or _PARLAY_PIPE_RE.split(p["raw_text"], maxsplit=1)[0].strip()
        raw_legs = [seg.strip() for seg in _PARLAY_LEG_SEP_RE.split(body) if seg.strip()]
        legs_res: List[Dict[str, Any]] = []
        all_ok = True
        for leg in raw_legs:
            clean_leg = _MD_LINK_RE.sub(r"\1", leg).replace("**", "").replace("`", "")
            leg_odds = _extract_leg_decimal_odds(clean_leg)
            matched_m = next((m for m in settled_by_match if m["home"] in clean_leg and m["away"] in clean_leg), None)
            if matched_m is None:
                m_code = _MATCH_CODE_RE.search(clean_leg)
                if m_code:
                    matched_m = next((m for m in settled_by_match if m.get("code") == m_code.group(0)), None)
            if matched_m is None or matched_m.get("status") != "completed":
                legs_res.append({"raw": leg, "odds": leg_odds, "parse_status": "manual_check_required", "hit": None})
                all_ok = False
                continue
            sp_res = _settle_sporttery_hcap(clean_leg, matched_m["home_goals"], matched_m["away_goals"])
            if sp_res is not None:
                legs_res.append({"raw": leg, "odds": leg_odds, "match_id": matched_m["match_id"], "kind": "sporttery_hcap", "pick": sp_res["pick"], "hit": sp_res["hit"], "parse_status": "ok"})
                continue
            tail = re.sub(r"[（(][^）)]*[）)]", " ", clean_leg)
            tail = tail.replace(matched_m["home"], " ").replace(matched_m["away"], " ")
            tail = re.sub(r"\bvs\.?\b", " ", tail, flags=re.IGNORECASE)
            tail = _MATCH_CODE_RE.sub(" ", tail).strip()
            if re.search(r"[+-]\d|\d/\d|平手|受让|让", tail):
                ah_frag = clean_leg.split("（")[0].split("(")[0]
                ah_frag = re.sub(rf"{re.escape(matched_m['home'])}\s*vs\.?\s*{re.escape(matched_m['away'])}", " ", ah_frag, count=1, flags=re.IGNORECASE)
                ah_frag = _MATCH_CODE_RE.sub("", ah_frag).strip()
                ah_res = settle_ah(ah_frag, matched_m["home"], matched_m["away"], matched_m["home_goals"], matched_m["away_goals"])
                hit_val = None if ah_res["parse_status"] != "ok" else (ah_res["result"] in ("full_win", "half_win"))
                legs_res.append({"raw": leg, "odds": leg_odds, "match_id": matched_m["match_id"], "kind": "ah", "result": ah_res.get("result"), "hit": hit_val, "parse_status": ah_res["parse_status"]})
                if hit_val is None:
                    all_ok = False
            elif tail in CN_TO_CLASS:
                hit_val = CN_TO_CLASS[tail] == matched_m["outcome"]
                legs_res.append({"raw": leg, "odds": leg_odds, "match_id": matched_m["match_id"], "kind": "1x2", "pick": tail, "hit": hit_val, "parse_status": "ok"})
            else:
                legs_res.append({"raw": leg, "odds": leg_odds, "match_id": matched_m["match_id"], "parse_status": "manual_check_required", "hit": None})
                all_ok = False
        parlay_hit = (all(l["hit"] is True for l in legs_res) if (all_ok and legs_res) else None)
        actual_ptype = p["parlay_type"]
        if all_ok and len(legs_res) >= 2:
            leg_families = {("1x2" if l.get("kind") == "1x2" else "handicap") for l in legs_res}
            actual_ptype = "混合串" if len(leg_families) > 1 else f"{len(legs_res)} 串 1"
        parlay_tier = _classify_parlay_tier(p["label"], len(legs_res))
        all_odds_present = bool(legs_res) and all(l.get("odds") is not None for l in legs_res)
        quoted_odds = round(math.prod(float(l["odds"]) for l in legs_res), 2) if all_odds_present else None
        roi_tracked = bool(parlay_hit is not None and all_odds_present)
        payout_units: Optional[float] = None
        if roi_tracked:
            if parlay_hit is True:
                factors = [
                    ((float(l["odds"]) + 1.0) / 2.0) if (l.get("kind") == "ah" and l.get("result") == "half_win") else float(l["odds"])
                    for l in legs_res
                ]
                payout_units = round(math.prod(factors), 2)
            else:
                payout_units = 0.0
        out.append({
            **p,
            "parlay_type": actual_ptype,
            "parlay_tier": parlay_tier,
            "quoted_odds": quoted_odds,
            "roi_tracked": roi_tracked,
            "payout_units": payout_units,
            "legs": legs_res,
            "hit": parlay_hit,
            "parse_status": "ok" if parlay_hit is not None else "manual_check_required",
        })
    return out


def parse_ledger_04(path_04: pathlib.Path) -> Dict[str, Any]:
    if not path_04.is_file():
        return {"exists": False}
    text = path_04.read_text(encoding="utf-8-sig", errors="replace")
    markets: Dict[str, Dict[str, float]] = {}
    parlays: Dict[str, Dict[str, int]] = {}
    parlay_tiers: Dict[str, Dict[str, float]] = {}
    leagues: Dict[str, Dict[str, int]] = {}
    residuals: Dict[str, int] = {}
    section = ""
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("### 1.1"):
            section = "1.1"; continue
        if s.startswith("### 1.2.1"):
            section = "1.2.1"; continue
        if s.startswith("### 1.2"):
            section = "1.2"; continue
        if s.startswith("### 1.3"):
            section = "1.3"; continue
        if s.startswith("### 1.4"):
            section = "1.4"; continue
        if not s.startswith("|"):
            continue
        cells = [c.strip().replace("**", "") for c in s.strip("|").split("|")]
        if len(cells) < 3 or cells[0].startswith(":---") or cells[1] in ("推荐数", "推荐组合数", "定义与对应 CORP 维度"):
            continue
        try:
            if section == "1.1" and len(cells) >= 4:
                markets[cells[0]] = {"rec": float(cells[1]), "hit": float(cells[2])}
            elif section == "1.2" and len(cells) >= 4:
                parlays[cells[0]] = {"rec": int(float(cells[1])), "hit": int(float(cells[2]))}
            elif section == "1.2.1" and len(cells) >= 7:
                rec_i, hit_i = int(float(cells[1])), int(float(cells[2]))
                ret_f, net_f = float(cells[4]), float(cells[5])
                stake_i = max(0, int(round(ret_f - net_f)))
                parlay_tiers[cells[0]] = {"rec": rec_i, "hit": hit_i, "stake": stake_i, "ret": ret_f, "net": net_f}
            elif section == "1.3" and len(cells) >= 4:
                leagues[cells[0]] = {"rec": int(float(cells[1])), "hit": int(float(cells[2]))}
            elif section == "1.4" and len(cells) >= 4:
                m_tag = re.search(r"`(Noise|Gap-1|Gap-2|Gap-3)`", cells[0])
                if m_tag:
                    residuals[m_tag.group(1)] = int(float(cells[2]))
        except ValueError:
            pass
    return {"exists": True, "markets": markets, "parlays": parlays, "parlay_tiers": parlay_tiers, "leagues": leagues, "residuals": residuals}


def load_paper_matrix(repo_root: pathlib.Path) -> Dict[str, Dict[str, str]]:
    """Parse canonical 26-paper verbatim English quotes from nineteen-papers-execution-matrix.md."""
    p = repo_root / "skills" / "deep-analysis" / "wiki" / "evaluation" / "nineteen-papers-execution-matrix.md"
    if not p.is_file():
        return {}
    out: Dict[str, Dict[str, str]] = {}
    for line in p.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) >= 6 and re.fullmatch(r"\d+", cells[0]):
            sid = cells[1].strip("`").strip()
            if sid:
                out[sid] = {
                    "source_id": sid,
                    "citation": cells[2],
                    "host_cards": cells[3],
                    "verbatim_anchor": re.sub(r"\[\^[^\]]+\]", "", cells[5]).strip(),
                }
    return out


def _extract_card(card_path: pathlib.Path, published=None) -> Dict[str, Any]:
    try:
        doc = yaml.safe_load(card_path.read_text(encoding="utf-8-sig", errors="replace"))
    except yaml.YAMLError:
        return {"parse_error": "Invalid YAML"}
    if not isinstance(doc, dict):
        return {"parse_error": "YAML root is not a mapping"}
    wr = doc.get("worker_receipt") if isinstance(doc.get("worker_receipt"), dict) else {}
    ann = doc.get("announce") if isinstance(doc.get("announce"), dict) else {}
    ca = ann.get("comprehensive_assessment") if isinstance(ann.get("comprehensive_assessment"), dict) else {}
    ms = ann.get("memory_summary") if isinstance(ann.get("memory_summary"), dict) else {}
    if not ann or not ms:
        return {"parse_error": "Missing announce.memory_summary (unpacked raw JSON or corrupt card)"}
    ident = ms.get("identity") if isinstance(ms.get("identity"), dict) else {}
    dref = ms.get("data_ref") if isinstance(ms.get("data_ref"), dict) else {}
    dec = ms.get("decision") if isinstance(ms.get("decision"), dict) else {}
    picks = ca.get("picks") if isinstance(ca.get("picks"), dict) else {}
    conf = dec.get("conformal") if isinstance(dec.get("conformal"), dict) else {}
    wiki_scan = ms.get("wiki_scan") if isinstance(ms.get("wiki_scan"), dict) else {}
    wiki_hits = ms.get("wiki_hits") if isinstance(ms.get("wiki_hits"), list) else []
    steps = ms.get("ten_steps") if isinstance(ms.get("ten_steps"), list) else []
    falsifiers_raw = ms.get("falsifiers") if isinstance(ms.get("falsifiers"), list) else []
    research = dref.get("research") if isinstance(dref.get("research"), dict) else {}

    probs = normalize_probs(dec.get("probabilities"))
    if probs is None:
        m_oo = re.search(r"胜\s*([0-9.]+)%\s*/\s*平\s*([0-9.]+)%\s*/\s*负\s*([0-9.]+)%", _clean_str(ca.get("oo_epc_probabilities")))
        if m_oo:
            probs = normalize_probs([float(m_oo.group(1)), float(m_oo.group(2)), float(m_oo.group(3))])

    w_tags = sorted(set(re.findall(r"\[W[1-7]\]", " ".join(_clean_str(s.get("answer")) for s in steps if isinstance(s, dict)))))
    known_replay = any(common._is_truthy_flag(obj.get("known_answer_replay")) for obj in (doc, ms, dref))
    phase = _clean_str(research.get("analysis_phase") or "prematch").lower()
    ko_str = _clean_str(ident.get("kickoffTime"))
    oc_str = _clean_str(dref.get("odds_cutoff"))
    ko_dt, oc_dt = parse_timestamp(ko_str), parse_timestamp(oc_str)
    mid = card_path.stem
    prematch_valid = bool(not known_replay and phase in ("", "prematch") and ko_dt and oc_dt and oc_dt < ko_dt
                          and str(ident.get("matchId", mid)) == mid)
    fact, gap = {}, None
    if published is not None:
        if not prematch_valid:
            gap = "invalid_prematch"
        else:
            try:
                context = common.settlement_context(doc, mid, card_path.parent.parent.name, published)
                fact = arbiter.settlement_decision(mid, context, picks)
            except (AttributeError, TypeError, KeyError):
                return {"parse_error": "Malformed settlement context"}
            if fact["status"] == "unverified":
                gap = _evidence_gap(dec, picks, context.get("primary_delivery"))
            if fact["receipt"]:
                probs = fact["receipt"]["market_probs"]
    vector = ms.get("market_vector") if isinstance(ms.get("market_vector"), dict) else {}
    market_source = (fact.get("receipt") or {}).get("market_source") or dec.get("market_source") or vector.get("market_source")

    falsifiers = [
        [_clean_str(f.get("id")), (_clean_str(f.get("trigger")) or _clean_str(f.get("statement"))[:90])[:110]]
        for f in falsifiers_raw
        if isinstance(f, dict)
    ]
    tc = dref.get("task_completion") if isinstance(dref.get("task_completion"), dict) else {}
    state = _clean_str(wr.get("state") or tc.get("status"))
    last_tool = _clean_str(wr.get("last_tool") or tc.get("verified_by"))
    steps_cnt = sum(1 for s in steps if isinstance(s, dict) and _clean_str(s.get("answer")))
    issues: List[str] = []
    if not prematch_valid:
        issues.append("not_prematch_valid")
    if state != "completed":
        issues.append(f"state={state}")
    if last_tool != "finish_ontology_task":
        issues.append(f"last_tool={last_tool}")
    if not bool(dref.get("seven_tables_zero_truncation")):
        issues.append("truncated_tables")
    if len(dref.get("constraints_failed") or []) > 0:
        issues.append("constraints_failed")
    if bool(dref.get("resolve_truncated")):
        issues.append("resolve_truncated")
    if steps_cnt < 10:
        issues.append(f"steps={steps_cnt}")

    raw_matched = wiki_scan.get("matched")
    if isinstance(raw_matched, bool):
        ws_matched = 0
    elif isinstance(raw_matched, int):
        ws_matched = raw_matched
    else:
        m_int = re.match(r"^\s*(\d+)", _clean_str(raw_matched))
        ws_matched = int(m_int.group(1)) if m_int else 0
    needs_bandit = ws_matched >= 3
    if not needs_bandit:
        pb_hits_cnt = 0
        for h in wiki_hits:
            if isinstance(h, dict) and _normalize_wiki_page(h.get("page")).startswith("playbooks/"):
                pb_hits_cnt += 1
                if pb_hits_cnt >= 3:
                    needs_bandit = True
                    break
    raw_shadows = wiki_scan.get("shadow_candidates")
    has_shadow_list = isinstance(raw_shadows, list)
    shadows_structured = has_shadow_list and all(
        isinstance(x, dict) and bool(_clean_str(x.get("page"))) and bool(_clean_str(x.get("direction")))
        for x in raw_shadows
    )
    exp_mode = _clean_str(wiki_scan.get("exploration_mode")).lower()
    bandit_wired = bool(
        exp_mode in VALID_BANDIT_MODES
        and _clean_str(wiki_scan.get("context_bucket"))
        and _clean_str(wiki_scan.get("residual_selected"))
        and shadows_structured
    )
    if needs_bandit:
        bandit_status = "ok" if bandit_wired else "missing"
    elif ws_matched in (1, 2) and exp_mode == "advisory_lookup" and _clean_str(wiki_scan.get("context_bucket")):
        bandit_status = "advisory"
    else:
        bandit_status = "na"
    shadow_items = [x for x in raw_shadows if isinstance(x, dict)] if has_shadow_list else []
    draft_shadow_set: set[str] = set()
    for sh in shadow_items:
        pg_norm = _normalize_wiki_page(sh.get("page"))
        m_draft = _DRAFT_ID_RE.match(pg_norm)
        if m_draft:
            sh_dir = re.sub(r"[（(][^）)]*[）)]$", "", _clean_str(sh.get("direction"))).strip()
            if sh_dir in VALID_1X2_SHADOW_DIRS:
                draft_shadow_set.add(m_draft.group(1).upper())
    va_status = _clean_str(conf.get("venn_abers_status")).lower()
    conf_va = conf.get("venn_abers_overlap")
    ca_va = ca.get("venn_abers_overlap")
    conf_va_ok = isinstance(conf_va, bool)
    ca_va_ok = isinstance(ca_va, bool)
    if va_status == "ok":
        missing_va_overlap = not (conf_va_ok and ca_va_ok and conf_va == ca_va)
        va_overlap: Optional[bool] = conf_va if (conf_va_ok and (not ca_va_ok or conf_va == ca_va)) else (ca_va if ca_va_ok else None)
    else:
        missing_va_overlap = False
        va_overlap = conf_va if conf_va_ok else (ca_va if ca_va_ok else None)
    conf_va_rev = conf.get("va_top1_reversal")
    ca_va_rev = ca.get("va_top1_reversal")
    va_top1_reversal: Optional[bool] = (
        conf_va_rev if isinstance(conf_va_rev, bool) else (ca_va_rev if isinstance(ca_va_rev, bool) else None)
    )
    pfa_str = _clean_str(wiki_scan.get("primary_feedback_applied"))

    return {
        "match_id": mid, "fact": fact, "gap": gap,
        "market_source": market_source if market_source in (arbiter.MARKET, "non_sporttery_consensus") else "unknown",
        "league": _clean_str(ident.get("league")),
        "home": _clean_str(ident.get("homeTeam")),
        "away": _clean_str(ident.get("awayTeam")),
        "kickoff_time": ko_str,
        "odds_cutoff": oc_str,
        "prematch_valid": prematch_valid,
        "ontology_version": _clean_str(dref.get("ontology_version") or wr.get("ontology_version")),
        "conservation_ok": len(issues) == 0,
        "conservation_issues": issues,
        "ten_steps_count": steps_cnt,
        "w_tags_count": len(w_tags),
        "picks": {
            "1x2_primary": _clean_str(picks.get("1x2_primary") or dec.get("primary")),
            "1x2_secondary": _clean_str(picks.get("1x2_secondary") or dec.get("secondary")),
            "ah": _clean_str(picks.get("ah")),
            "total_goals": _clean_str(picks.get("total_goals")),
            "ou": _clean_str(picks.get("ou")),
        },
        "probabilities": probs,
        "oo_epc_display": _clean_str(ca.get("oo_epc_probabilities")),
        "confidence": _clean_str(dec.get("confidence") or ca.get("confidence")),
        "conformal": {
            "tier": _clean_str(conf.get("tier") or ca.get("conformal_tier")),
            "set_size": conf.get("set_size", ca.get("conformal_set_size")),
            "prediction_set": conf.get("prediction_set"),
            "alpha_t": conf.get("alpha_t"),
            "venn_abers_overlap": va_overlap,
            "missing_va_overlap": missing_va_overlap,
            "va_top1_reversal": va_top1_reversal,
        },
        "governance": {
            "bandit_status": bandit_status,
            "shadow_count": len(shadow_items),
            "draft_shadow_ids": sorted(draft_shadow_set),
            "primary_feedback_applied": pfa_str,
        },
        "falsifiers": falsifiers,
    }


def _fmt_pct(num: float, denom: float) -> Optional[float]:
    return round((num / denom) * 100.0, 1) if denom > 0 else None


def _fmt_rate_text(val: Optional[float], none_text: str = "—") -> str:
    return f"{val}%" if val is not None else none_text


_GAP_TAGS = {
    "invalid_prematch": "[赛前时点或身份无效/不可评分]",
    "missing_evidence": "[缺少凭证/不可评分]",
    "conflict": "[交付冲突/不可评分]",
}


def _evidence_gap(dec, picks, delivery):
    """Classify a rejection for display only. Never recover a pick from a failed check."""
    receipt = dec.get("primary_arbiter")
    delivery = delivery or {}
    for key in ("primary", "secondary"):
        sides = {arbiter._side(value) for value in (dec.get(key), picks.get("1x2_" + key), delivery.get(key))}
        if len(sides - {None}) > 1:
            return "conflict"
    if isinstance(receipt, dict) and delivery and dec.get("arbiter_call_id"):
        return "conflict"
    return "missing_evidence"


def _paired(matches):
    pairs = [m for m in matches if m["decision"]["market_top1"] is not None]
    return dict(n=len(pairs), disc=sum(m["decision"]["flip_delta"] is not None for m in pairs),
                raw_hits=sum(m["decision"]["market_top1"] == m["outcome"] for m in pairs),
                act_hits=sum(m["1x2"]["primary_hit"] for m in pairs))


def _nonfav_capture(matches):
    """Threshold-free capture counts on matches where market_top1 failed (outcome != market_top1)."""
    nonfav = [m for m in matches if m["decision"]["market_top1"] is not None and m["outcome"] != m["decision"]["market_top1"]]
    return dict(
        n=len(nonfav),
        hits=sum(m["1x2"]["primary_hit"] for m in nonfav),
        rejected=sum(m["decision"]["primary"] != m["decision"]["market_top1"] for m in nonfav),
    )


def _same_probs(left, right):
    a, b = normalize_probs(left), normalize_probs(right)
    return bool(a and b and all(math.isclose(p, q, abs_tol=1e-14, rel_tol=1e-14) for p, q in zip(a, b)))


def _readback(data, sd, expected, matches):
    """Check each independent observation, including missing and unexpected rows, without syncing."""
    ledgers, errors = [], {}
    for name in ("conformal_calibration", "bayesian_tracker", "residual_features"):
        rows, error = common.load_ledger(data / f"{name}.jsonl")
        if error:
            errors[name] = error["error_code"]
        ledgers.append([r for r in rows if r.get("match_id") and not common._is_truthy_flag(r.get("known_answer_replay"))])
    cr, br, rr = ([r for r in rows if r.get("sales_date") == sd] for rows in ledgers)
    clocks = common.first_result_times(cr, br, rr)
    for m in matches:
        m["decision"]["result_available_at"] = clocks.get(m["match_id"])
    # A rerun of an older day must not expose a later day's opportunities.
    history = [r for r in ledgers[1] if r.get("sales_date") and r["sales_date"] <= sd]
    alerts = sync.engine_activity(history)["alerts"]
    primary, core = "portfolio:1x2_primary", "portfolio:high_conviction_primary"
    engine_ids = sync.Bayesian.ENGINE_IDS
    mismatches = set()
    actual = {}
    for stream, rows in (("market", cr), ("feature", rr), ("bayes", br)):
        for r in rows:
            mid = r["match_id"]
            key = r.get("entity_id") if stream == "bayes" else stream
            if stream == "market":
                key = r.get("score_source", "market")
                if key not in ("market", "residual"):
                    mismatches.add(mid)
                    continue
            if stream == "bayes" and key not in (primary, core, *engine_ids):
                continue
            if (mid, key) in actual or mid not in expected:
                mismatches.add(mid)
            actual[mid, key] = r
    expected_engines = 0
    for mid, e in expected.items():
        side, y = e["actual_1x2_primary"], e["outcome"]
        needed = {"market", "feature"}
        if "residual_probs" in e:
            needed.add("residual")
        if side:
            needed.add(primary)
        if e["high_conviction"]:
            needed.add(core)
        if e["settlement_status"] == "verified":
            needed.update(engine_ids)
            expected_engines += len(engine_ids)
        if needed != {key for found, key in actual if found == mid}:
            mismatches.add(mid)
        for key in needed:
            row = actual.get((mid, key), {})
            if (row.get("settlement_status") != e["settlement_status"] or not clocks.get(mid)
                    or any(parse_timestamp(row.get(k)) != parse_timestamp(e[k]) for k in ("kickoff_at", "cutoff_time"))
                    or parse_timestamp(row.get("result_available_at")) != parse_timestamp(clocks.get(mid))):
                mismatches.add(mid)
            if key in ("market", "residual", "feature"):
                probs = e["residual_probs"] if key == "residual" else e["probs"]
                if (any(row.get(k) != e.get(k) for k in ("actual_1x2_primary", "outcome", "input_sha256", "result_sha256", "fused_probs", "strategy_version"))
                        or not _same_probs(row.get("probs"), probs)
                        or (key != "feature" and row.get("high_conviction") is not e["high_conviction"])):
                    mismatches.add(mid)
                if key == "residual" and (row.get("eligible") is not e["layers"]["residual"]["authorized"]
                                           or parse_timestamp(row.get("train_until")) != parse_timestamp(e["train_until"])):
                    mismatches.add(mid)
            elif key in (primary, core):
                if arbiter._side(row.get("direction")) != side or row.get("hit") != int(side == y):
                    mismatches.add(mid)
            else:
                layer = e["layers"][key.split(":")[1]]
                if (row.get("recommended_primary") != side or row.get("strategy_version") != e["strategy_version"]
                        or any(row.get(k) != layer.get(k) for k in (*sync.Bayesian.ENGINE_FLAGS, "candidate_top1", "without_primary"))):
                    mismatches.add(mid)
    scored = sync._compute_primary_ab_eval(cr, br)
    status = "mismatch" if mismatches else "matched"
    if not actual and expected:
        status = "pending"
    result = dict(status="error" if errors else status, paired=scored["n_total"],
                  portfolio=sum(r.get("entity_id") == primary for r in br), core=sum(r.get("entity_id") == core for r in br),
                  engine_rows=sum(r.get("entity_id") in engine_ids for r in br), expected_engine_rows=expected_engines,
                  mismatched_ids=sorted(mismatches))
    if errors:
        result["errors"] = errors
    cutoff = max((parse_timestamp(r.get('cutoff_time')) for r in expected.values()
                  if parse_timestamp(r.get('cutoff_time'))),default=None)
    result['history'] = sync.history_diagnostics(*ledgers,cutoff.isoformat() if cutoff else None)
    return result, sync.engine_activity([r for r in br if r['match_id'] not in mismatches])["counts"], alerts


def _primary_accounting(data, sd, meta, expected, matches, gaps, missing):
    readback, engines, alerts = _readback(data, sd, expected, matches)
    verified = [m for m in matches if m["decision"]["status"] == "verified"]
    core = [m for m in verified if m["decision"]["high_conviction"]]
    scored = sync._compute_primary_ab_eval(list(expected.values()), [])
    scheduled = len(meta["schedule"])
    return dict(
        coverage=dict(scheduled=scheduled, results=sum(r["status"] == "completed" for r in meta["schedule"]),
                      evaluated=len(matches), verified=len(verified), verified_hits=sum(m["1x2"]["primary_hit"] for m in verified),
                      verified_rate=_fmt_pct(len(verified), scheduled), legacy_unverified=len(matches) - len(verified),
                      unverified=len(gaps), untraded=len(missing), reasons=dict(Counter(g["reason"] for g in gaps))),
        secondary=dict(n=sum(bool(m["decision"]["secondary"]) for m in matches), hits=sum(m["1x2"]["secondary_hit"] for m in matches)),
        paired={source: _paired(m for m in matches if m["decision"]["market_source"] == source)
                for source in (arbiter.MARKET, "non_sporttery_consensus", "unknown")},
        core=dict(n=len(core), hits=sum(m["1x2"]["primary_hit"] for m in core)),
        nonfav=_nonfav_capture(matches),
        flips={k: scored[k] for k in ("flip_wins", "flip_losses_to_market", "flip_both_wrong", "flip_net_gain")},
        losses={k: scored[k] for k in ("fused_brier", "fused_logloss", "delta_brier", "delta_logloss")},
        engines=engines, alerts=alerts, readback=readback,history=readback.pop('history'),
    )


def _normalize_match_ids(match_ids: Optional[List[str]]) -> Optional[List[str]]:
    if not match_ids:
        return None
    out: List[str] = []
    seen: set[str] = set()
    for raw in match_ids:
        for part in str(raw).split(","):
            mid = part.strip()
            if mid and mid not in seen:
                seen.add(mid)
                out.append(mid)
    return out or None


def _compute_day_bundle(
    repo_root: pathlib.Path,
    sales_date: str,
    mask_scores: bool,
    match_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    if not _DATE_RE.match(sales_date):
        return {"status": "error", "error": f"Invalid sales_date={sales_date!r}; expected YYYY-MM-DD."}
    day_dir = repo_root / "data" / sales_date
    meta_path = day_dir / "meta.md"
    cards_dir = day_dir / "cards"
    if not meta_path.is_file():
        return {"status": "error", "error": f"Missing {meta_path}"}

    try:
        meta = parse_meta_md(meta_path, mask_scores=mask_scores)
    except (ValueError, OSError) as exc:
        return {"status": "error", "error": str(exc)}
    sched_by_id = {row["match_id"]: row for row in meta["schedule"]}
    if len(sched_by_id) != len(meta["schedule"]):
        return {"status": "error", "error": "Duplicate match ID in schedule"}
    card_files = sorted(cards_dir.glob("*.yaml")) if cards_dir.is_dir() else []
    source_mode = "cards_yaml"
    if not card_files and (day_dir / "journal.md").is_file():
        source_mode = "legacy_journal_manual_fallback"

    cards_by_id: Dict[str, Dict[str, Any]] = {}
    for cp in card_files:
        c = _extract_card(cp, meta["deliveries"])
        c["card_file"] = f"data/{sales_date}/cards/{cp.name}"
        cards_by_id[cp.stem] = c

    ordered_ids = [r["match_id"] for r in meta["schedule"] if r["match_id"] in cards_by_id]
    ordered_ids.extend(mid for mid in cards_by_id if mid not in set(ordered_ids))

    scoped_ids = _normalize_match_ids(match_ids)
    if scoped_ids is not None:
        known_ids = set(sched_by_id) | set(cards_by_id)
        unknown_ids = [mid for mid in scoped_ids if mid not in known_ids]
        if unknown_ids:
            return {
                "status": "error",
                "error_code": "UNKNOWN_MATCH_IDS",
                "unknown_match_ids": unknown_ids,
                "message": f"Match IDs not found in data/{sales_date}: {', '.join(unknown_ids)}",
            }
        scope_set = set(scoped_ids)
        ordered_ids = [mid for mid in ordered_ids if mid in scope_set]

    missing_cards = [
        {
            "line_no": r["line_no"], "code": r["code"], "match_id": r["match_id"],
            "league": r["league"], "home": r["home"], "away": r["away"],
            "polymarket": r["polymarket"], "data_state": r["data_state"],
            "kickoff": r["kickoff"], "tag": "[赛前未推演/不可评分]",
            **({} if mask_scores else {"status": r["status"], "full_time": r.get("full_time"), "half_time": r.get("half_time", "N/A")}),
        }
        for r in meta["schedule"]
        if r["match_id"] not in cards_by_id and (scoped_ids is None or r["match_id"] in scope_set)
    ]

    if mask_scores:
        compact_cards = []
        conservation_issues: List[Dict[str, Any]] = []
        matched_ge3_count = bandit_wired_count = shadow_total = va_overlap_count = missing_va_overlap_count = 0
        va_rev_cnt = pf_cov_cnt = 0
        missing_bandit_ids: List[str] = []
        all_draft_shadows: set[str] = set()
        for mid in ordered_ids:
            c = cards_by_id[mid]
            sr = sched_by_id.get(mid, {})
            if c.get("parse_error"):
                conservation_issues.append({"match_id": mid, "issues": [c["parse_error"]]})
                compact_cards.append({"id": mid, "ok": False})
                continue
            if not c["conservation_ok"]:
                conservation_issues.append({"match_id": mid, "issues": c["conservation_issues"]})
            gov = c["governance"]
            if gov["bandit_status"] in ("ok", "missing"):
                matched_ge3_count += 1
                if gov["bandit_status"] == "ok":
                    bandit_wired_count += 1
                else:
                    missing_bandit_ids.append(mid)
            if gov.get("primary_feedback_applied") or gov["bandit_status"] == "advisory":
                pf_cov_cnt += 1
            shadow_total += gov["shadow_count"]
            all_draft_shadows.update(gov["draft_shadow_ids"])
            va_ov = c["conformal"]["venn_abers_overlap"]
            if va_ov is True:
                va_overlap_count += 1
            if c["conformal"]["missing_va_overlap"]:
                missing_va_overlap_count += 1
            va_rev = c["conformal"].get("va_top1_reversal")
            if va_rev is True:
                va_rev_cnt += 1
            card_row: Dict[str, Any] = {
                "code": sr.get("code", ""),
                "id": mid,
                "lg": c["league"] or sr.get("league", ""),
                "m": f"{c['home'] or sr.get('home', '')} vs {c['away'] or sr.get('away', '')}",
                "ko": (c["kickoff_time"] or sr.get("kickoff", "")).replace("2026-", ""),
                "cut": c["odds_cutoff"],
                "ok": c["conservation_ok"],
                "b": gov["bandit_status"],
                "st": f"{c['ten_steps_count']}/10,W{c['w_tags_count']}",
                "picks": [c["picks"]["1x2_primary"], c["picks"]["1x2_secondary"], c["picks"]["ah"]],
                "p": c["probabilities"],
                "conf": c["confidence"],
                "lac": [c["conformal"]["tier"], c["conformal"]["set_size"]],
                "f": c["falsifiers"],
            }
            if va_ov is not None:
                card_row["va_ov"] = va_ov
            if va_rev is True:
                card_row["va_rev"] = True
            compact_cards.append(card_row)
        return {
            "status": "ok",
            "phase": "audit",
            "sales_date": sales_date,
            "source_mode": source_mode,
            "scores_masked": True,
            **({"scoped_match_ids": scoped_ids} if scoped_ids is not None else {}),
            "scheduled_count": len(meta["schedule"]),
            "card_count": len(compact_cards),
            "conservation_all_ok": len(conservation_issues) == 0,
            "conservation_issues": conservation_issues,
            "governance_audit": {
                "matched_ge3_count": matched_ge3_count,
                "bandit_wired_count": bandit_wired_count,
                "missing_bandit_ids": missing_bandit_ids,
                "shadow_total": shadow_total,
                "draft_shadow_ids": sorted(all_draft_shadows),
                "va_overlap_count": va_overlap_count,
                "missing_va_overlap_count": missing_va_overlap_count,
                "va_rev_cnt": va_rev_cnt,
                "pf_cov": f"{pf_cov_cnt}/{len(compact_cards)}",
            },
            "missing_cards": [{"code": m["code"], "id": m["match_id"], "lg": m["league"], "m": f"{m['home']} vs {m['away']}", "tag": m["tag"]} for m in missing_cards],
            "cards": compact_cards,
        }

    # --- Full internal settlement bundle ---
    settled_matches: List[Dict[str, Any]] = []
    deep_review_cards: List[Dict[str, Any]] = []
    pending_matches: List[Dict[str, Any]] = []
    cancelled_matches: List[Dict[str, Any]] = []
    score_provenance_gate: List[str] = []

    p_hits = dual_hits = eval_cnt = ah_denom = ah_pushes = sp_hcap_denom = sp_hcap_hits = sp_goals_denom = sp_goals_hits = ou_pub_denom = ou_card_strict_denom = ou_card_cov_hits = 0
    unverified_matches = []
    expected = {}
    ah_credit = ou_pub_credit = ou_card_strict_hits = 0.0
    brier_vals: List[float] = []
    ign_vals: List[float] = []
    conf_raw_cov = conf_raw_tot = 0
    league_deltas: Dict[str, Dict[str, int]] = {}

    for mid in ordered_ids:
        c = cards_by_id[mid]
        sr = sched_by_id.get(mid, {})
        code = sr.get("code", "")
        rec_row = meta["recommend_rows"].get(code, {})
        league = c.get("league") or sr.get("league", "")
        home = c.get("home") or sr.get("home", "")
        away = c.get("away") or sr.get("away", "")
        m_status = sr.get("status", "unknown")
        poly = rec_row.get("col7_polymarket") or sr.get("polymarket") or "[官方未开盘]"
        kickoff_disp = (c.get("kickoff_time") or sr.get("kickoff", "")).replace("2026-", "")

        if m_status == "cancelled":
            cancelled_matches.append({"code": code, "match_id": mid, "home": home, "away": away, "status": m_status})
            continue
        if m_status != "completed":
            pending_matches.append({"code": code, "match_id": mid, "home": home, "away": away, "status": m_status})
            continue

        hg, ag = int(sr["home_goals"]), int(sr["away_goals"])
        ft, ht = f"{hg}:{ag}", sr.get("half_time", "N/A")
        score_provenance_gate.append(f"[SCORE-PROVENANCE-GATE] source=data/{sales_date}/meta.md:{sr['line_no']} match_id={mid} full_time={ft} half_time={ht}")
        outcome = "H" if hg > ag else ("D" if hg == ag else "A")
        fact = c.get("fact") or {}
        receipt = fact.get("receipt") or {}
        probs = c.get("probabilities")
        if fact and probs:
            expected[mid] = dict(match_id=mid, sales_date=sales_date, kickoff_at=c["kickoff_time"],
                                 cutoff_time=c["odds_cutoff"], probs=probs, outcome=outcome,
                                 settlement_status=fact["status"], actual_1x2_primary=fact["primary"],
                                 high_conviction=receipt.get("high_conviction_eligible") is True,
                                 **{k: receipt[k] for k in ("strategy_version", "input_sha256", "result_sha256", "fused_probs", "layers") if k in receipt})
            residual = receipt.get("candidates", {}).get("residual", {})
            if residual.get("available") and receipt.get("train_until"):
                expected[mid].update(residual_probs=residual.get("probs"), train_until=receipt["train_until"])
        reason = "missing_evidence" if c.get("parse_error") else c["gap"]
        if reason:
            unverified_matches.append(dict(sr, reason=reason, tag=_GAP_TAGS[reason], status="unverified"))
            continue
        y_idx = CLASSES.index(outcome)
        y_vec = [1.0 if i == y_idx else 0.0 for i in range(3)]

        primary, secondary = fact["primary"], fact["secondary"]
        pri_cn, sec_cn = arbiter.CN[primary], arbiter.CN.get(secondary, "—")
        pri_hit, sec_hit = primary == outcome, secondary == outcome and secondary != primary
        market_top = arbiter._top(probs) if probs else None
        decision = dict(status=fact["status"], primary=primary, secondary=secondary,
                        primary_source=receipt.get("primary_source", "legacy"), market_source=c["market_source"],
                        market_top1=market_top, high_conviction=receipt.get("high_conviction_eligible") is True,
                        blocked_reasons=receipt.get("blocked_reasons", []),
                        flip_delta=int(pri_hit) - int(market_top == outcome) if market_top and market_top != primary else None)
        decision['layers'] = {name:{k:layer.get(k) for k in (*sync.Bayesian.ENGINE_FLAGS,'without_primary')}
                              for name,layer in receipt.get('layers',{}).items()
                              if name in arbiter.LAYERS and layer.get('available') is True}
        dual_hit = pri_hit or sec_hit
        verdict_1x2 = "✅ 首选中" if pri_hit else (f"❌ 首选未中（次选{sec_cn}覆✅）" if sec_hit else "❌ 未中（双选未覆）")

        eval_cnt += 1
        p_hits += int(pri_hit)
        dual_hits += int(dual_hit)
        lg_d = league_deltas.setdefault(league, {"rec": 0, "hit": 0})
        lg_d["rec"] += 1
        lg_d["hit"] += int(pri_hit)

        ah_res = settle_ah(c["picks"]["ah"], home, away, hg, ag)
        ah_missed = False
        if ah_res["parse_status"] == "ok":
            if ah_res.get("kind") == "sporttery_hcap":
                sp_hcap_denom += int(ah_res["denom"])
                sp_hcap_hits += int(bool(ah_res.get("hit")))
                ah_missed = not bool(ah_res.get("hit"))
            elif ah_res["denom"] == 0:
                ah_pushes += 1
            else:
                ah_denom += int(ah_res["denom"])
                ah_credit += float(ah_res["credit"])
                ah_missed = ah_res["result"] in ("full_loss", "half_loss")

        tg_res = settle_sporttery_goals(c["picks"].get("total_goals", ""), hg, ag)
        if tg_res["parse_status"] == "ok":
            sp_goals_denom += int(tg_res["denom"])
            sp_goals_hits += int(bool(tg_res.get("hit")))

        ou_res = settle_ou(c["picks"]["ou"], hg, ag, published_in_recommend=meta["published_ou"])
        ou_pri = ou_res.get("primary") or {}
        if ou_pri.get("parse_status") == "ok" and ou_pri.get("denom"):
            ou_card_strict_denom += int(ou_pri["denom"])
            ou_card_strict_hits += float(ou_pri["credit"])
            if meta["published_ou"]:
                ou_pub_denom += int(ou_pri["denom"])
                ou_pub_credit += float(ou_pri["credit"])
        if ou_res.get("coverage_hit"):
            ou_card_cov_hits += 1

        residual_e = brier = ign = conf_cov = None
        if probs is not None:
            residual_e = [round(y_vec[i] - probs[i], 4) for i in range(3)]
            brier = round(sum((y_vec[i] - probs[i]) ** 2 for i in range(3)), 6)
            ign = round(-math.log2(max(probs[y_idx], 1e-12)), 4)
            brier_vals.append(brier)
            ign_vals.append(ign)
            pset = c["conformal"].get("prediction_set")
            if isinstance(pset, list) and pset:
                conf_cov = outcome in [str(x).upper() for x in pset]
                conf_raw_tot += 1
                conf_raw_cov += int(conf_cov)

        miss_type: Optional[str] = None
        if (not pri_hit) and ah_missed:
            miss_type = "both"
        elif not pri_hit:
            miss_type = "1x2_only"
        elif ah_missed:
            miss_type = "ah_only"

        m_top1 = decision.get("market_top1")
        pri_side = decision.get("primary") or CN_TO_CLASS.get(pri_cn)
        is_nonfav_outcome = (m_top1 is not None and outcome != m_top1)
        review_priority: str
        if not pri_hit:
            if m_top1 is None:
                review_priority = "P0_UPSET_MISS"
            elif outcome == m_top1:
                review_priority = "P1_FAV_MISS"
            elif pri_side == m_top1:
                review_priority = "P0A_TRAPPED_BY_FAV"
            else:
                review_priority = "P0B_FORK_MISS"
        elif is_nonfav_outcome:
            review_priority = "P0_UPSET_HIT"
        elif ah_missed:
            review_priority = "P2_AH_ONLY"
        else:
            review_priority = "P2_FAV_HIT"

        m_entry = {
            "line_no": sr.get("line_no"), "code": code, "match_id": mid, "league": league,
            "home": home, "away": away, "kickoff_display": kickoff_disp, "status": m_status,
            "home_goals": hg, "away_goals": ag, "full_time": ft, "half_time": ht, "outcome": outcome,
            "1x2": {"primary": pri_cn, "secondary": sec_cn, "primary_hit": pri_hit, "secondary_hit": sec_hit, "dual_hit": dual_hit, "verdict": verdict_1x2},
            "ah": ah_res, "total_goals": tg_res, "ou": ou_res, "probs": probs,
            "probs_display": rec_row.get("col5_probs") or c["oo_epc_display"],
            "residual_e": residual_e, "brier": brier, "ign": ign, "conformal_covered": conf_cov,
            "confidence": c["confidence"], "polymarket": poly, "pre_decode_col6": rec_row.get("col6_decode", ""),
            "card_file": c["card_file"], "miss_type": miss_type, "review_priority": review_priority, "decision": decision,
        }
        settled_matches.append(m_entry)
        if miss_type is not None or review_priority == "P0_UPSET_HIT":
            deep_review_cards.append({
                "code": code, "match_id": mid, "match": f"{home} {ft} {away}",
                "miss_type": miss_type or "upset_hit", "review_priority": review_priority, "card_file": c["card_file"],
                "1x2": verdict_1x2, "ah": f"{ah_res['raw']} {ah_res['verdict']}",
                "e": residual_e, "brier": round(brier, 3) if brier is not None else None,
            })

    _PRIO_ORDER = {
        "P0A_TRAPPED_BY_FAV": 0,
        "P0B_FORK_MISS": 1,
        "P0_UPSET_MISS": 2,
        "P0_UPSET_HIT": 3,
        "P1_FAV_MISS": 4,
        "P2_AH_ONLY": 5,
    }
    deep_review_cards.sort(key=lambda x: _PRIO_ORDER.get(x.get("review_priority") or "", 9))

    for u in missing_cards:
        if u.get("status") == "completed" and u.get("full_time"):
            score_provenance_gate.append(
                f"[SCORE-PROVENANCE-GATE] source=data/{sales_date}/meta.md:{u['line_no']} match_id={u['match_id']} full_time={u['full_time']} half_time={u.get('half_time', 'N/A')} (untraded)"
            )

    parlay_results = _settle_parlays(meta["parlays"], settled_matches)
    settled_parlays = [pr for pr in parlay_results if pr["hit"] is not None]
    parlay_manual_cnt = len(parlay_results) - len(settled_parlays)
    parlay_cnt = len(settled_parlays)
    parlay_hits = sum(1 for pr in settled_parlays if pr["hit"] is True)
    parlay_by_type: Dict[str, Dict[str, int]] = {}
    parlay_by_tier: Dict[str, Dict[str, Any]] = {}
    parlay_roi_stake = 0
    parlay_roi_return = 0.0
    for pr in settled_parlays:
        slot = parlay_by_type.setdefault(pr["parlay_type"], {"rec": 0, "hit": 0})
        slot["rec"] += 1
        slot["hit"] += int(pr["hit"] is True)
        if pr.get("roi_tracked") and pr.get("payout_units") is not None:
            parlay_roi_stake += 1
            parlay_roi_return = round(parlay_roi_return + float(pr["payout_units"]), 2)
        ptier = pr.get("parlay_tier")
        if ptier:
            tslot = parlay_by_tier.setdefault(ptier, {"rec": 0, "hit": 0, "stake": 0, "ret": 0.0})
            tslot["rec"] += 1
            tslot["hit"] += int(pr["hit"] is True)
            if pr.get("roi_tracked") and pr.get("payout_units") is not None:
                tslot["stake"] += 1
                tslot["ret"] = round(tslot["ret"] + float(pr["payout_units"]), 2)

    nonfav_day = _nonfav_capture(settled_matches)
    cur_04 = parse_ledger_04(repo_root / "skills" / "post-review" / "references" / "04-累计战绩与复盘总表.md")
    proj_04: Dict[str, Any] = {"already_posted_in_meta": meta["already_posted_in_meta"]}
    if cur_04.get("exists"):
        mk = cur_04["markets"]
        c_1x2 = mk.get("胜平负（1X2）", {"rec": 0.0, "hit": 0.0})
        c_nf = mk.get("非热门局首选捕获（1X2）", {"rec": 0.0, "hit": 0.0})
        c_ah = mk.get("亚盘让球", {"rec": 0.0, "hit": 0.0})
        c_sp = mk.get("体彩让球", {"rec": 0.0, "hit": 0.0})
        c_sp_goals = mk.get("体彩总进球", {"rec": 0.0, "hit": 0.0})
        c_ou = mk.get("大小球", {"rec": 0.0, "hit": 0.0})
        c_par_tot = cur_04["parlays"].get("总计", {"rec": 0, "hit": 0})
        after_leagues = {}
        for lg_name, ld in league_deltas.items():
            prev_lg = cur_04["leagues"].get(lg_name, {"rec": 0, "hit": 0})
            n_r, n_h = prev_lg["rec"] + ld["rec"], prev_lg["hit"] + ld["hit"]
            after_leagues[lg_name] = {"before": prev_lg, "delta": ld, "after": {"rec": n_r, "hit": n_h, "rate": _fmt_pct(n_h, n_r)}}
        after_parlays = {}
        for pt_name, pd in parlay_by_type.items():
            prev_pt = cur_04["parlays"].get(pt_name, {"rec": 0, "hit": 0})
            n_r, n_h = prev_pt["rec"] + pd["rec"], prev_pt["hit"] + pd["hit"]
            after_parlays[pt_name] = {"before": prev_pt, "delta": pd, "after": {"rec": n_r, "hit": n_h, "rate": _fmt_pct(n_h, n_r)}}
        cur_tiers = cur_04.get("parlay_tiers") or {}
        after_parlay_tiers: Dict[str, Any] = {}
        if cur_tiers or parlay_by_tier:
            tot_d_rec = sum(v["rec"] for v in parlay_by_tier.values())
            tot_d_hit = sum(v["hit"] for v in parlay_by_tier.values())
            tot_d_stake = sum(v["stake"] for v in parlay_by_tier.values())
            tot_d_ret = round(sum(v["ret"] for v in parlay_by_tier.values()), 2)
            tier_inputs = [
                ("新账合计", {"rec": tot_d_rec, "hit": tot_d_hit, "stake": tot_d_stake, "ret": tot_d_ret}),
                *[(tk, parlay_by_tier.get(tk, {"rec": 0, "hit": 0, "stake": 0, "ret": 0.0})) for tk in PARLAY_TIER_KEYS],
            ]
            for tk, td in tier_inputs:
                prev_t = cur_tiers.get(tk, {"rec": 0, "hit": 0, "stake": 0, "ret": 0.0, "net": 0.0})
                n_r = int(prev_t["rec"] + td["rec"])
                n_h = int(prev_t["hit"] + td["hit"])
                n_s = int(prev_t["stake"] + td["stake"])
                n_ret = round(float(prev_t["ret"]) + float(td["ret"]), 2)
                n_net = round(n_ret - n_s, 2)
                n_roi = round((n_net / n_s) * 100.0, 1) if n_s > 0 else None
                after_parlay_tiers[tk] = {
                    "rec": n_r, "hit": n_h, "rate": _fmt_pct(n_h, n_r),
                    "stake": n_s, "ret": n_ret, "net": n_net, "roi": n_roi,
                }
        proj_04["before_summary"] = {
            "1x2": {"rec": int(c_1x2["rec"]), "hit": int(c_1x2["hit"]), "rate": _fmt_pct(c_1x2["hit"], c_1x2["rec"])},
            "nonfav_1x2": {"rec": int(c_nf["rec"]), "hit": int(c_nf["hit"]), "rate": _fmt_pct(c_nf["hit"], c_nf["rec"])},
            "ah": {"rec": int(c_ah["rec"]), "hit": c_ah["hit"], "rate": _fmt_pct(c_ah["hit"], c_ah["rec"])},
            "sporttery_hcap": {"rec": int(c_sp["rec"]), "hit": int(c_sp["hit"]), "rate": _fmt_pct(c_sp["hit"], c_sp["rec"])},
            "sporttery_goals": {"rec": int(c_sp_goals["rec"]), "hit": int(c_sp_goals["hit"]), "rate": _fmt_pct(c_sp_goals["hit"], c_sp_goals["rec"])},
            "parlays_total": {**c_par_tot, "rate": _fmt_pct(c_par_tot["hit"], c_par_tot["rec"])},
            "residuals": cur_04["residuals"],
        }
        proj_04["delta"] = {
            "1x2": {"rec": eval_cnt, "hit": p_hits},
            "nonfav_1x2": {"rec": nonfav_day["n"], "hit": nonfav_day["hits"]},
            "ah": {"rec": ah_denom, "hit": ah_credit, "pushes": ah_pushes},
            "sporttery_hcap": {"rec": sp_hcap_denom, "hit": sp_hcap_hits},
            "sporttery_goals": {"rec": sp_goals_denom, "hit": sp_goals_hits},
            "ou": {"rec": ou_pub_denom, "hit": ou_pub_credit},
            "parlays_total": {"rec": parlay_cnt, "hit": parlay_hits},
            "parlays_by_type": parlay_by_type,
            "parlays_by_tier": parlay_by_tier,
            "leagues": league_deltas,
        }
        proj_04["projected_after"] = {
            "1x2": {"rec": int(c_1x2["rec"] + eval_cnt), "hit": int(c_1x2["hit"] + p_hits), "rate": _fmt_pct(c_1x2["hit"] + p_hits, c_1x2["rec"] + eval_cnt)},
            "nonfav_1x2": {"rec": int(c_nf["rec"] + nonfav_day["n"]), "hit": int(c_nf["hit"] + nonfav_day["hits"]), "rate": _fmt_pct(c_nf["hit"] + nonfav_day["hits"], c_nf["rec"] + nonfav_day["n"])},
            "ah": {"rec": int(c_ah["rec"] + ah_denom), "hit": round(c_ah["hit"] + ah_credit, 1), "rate": _fmt_pct(c_ah["hit"] + ah_credit, c_ah["rec"] + ah_denom)},
            "sporttery_hcap": {"rec": int(c_sp["rec"] + sp_hcap_denom), "hit": int(c_sp["hit"] + sp_hcap_hits), "rate": _fmt_pct(c_sp["hit"] + sp_hcap_hits, c_sp["rec"] + sp_hcap_denom)},
            "sporttery_goals": {"rec": int(c_sp_goals["rec"] + sp_goals_denom), "hit": int(c_sp_goals["hit"] + sp_goals_hits), "rate": _fmt_pct(c_sp_goals["hit"] + sp_goals_hits, c_sp_goals["rec"] + sp_goals_denom)},
            "ou": {"rec": int(c_ou["rec"] + ou_pub_denom), "hit": round(c_ou["hit"] + ou_pub_credit, 1), "rate": _fmt_pct(c_ou["hit"] + ou_pub_credit, c_ou["rec"] + ou_pub_denom)},
            "parlays_total": {"rec": c_par_tot["rec"] + parlay_cnt, "hit": c_par_tot["hit"] + parlay_hits, "rate": _fmt_pct(c_par_tot["hit"] + parlay_hits, c_par_tot["rec"] + parlay_cnt)},
            "parlays_by_type": after_parlays,
            "parlay_tiers": after_parlay_tiers,
            "leagues": after_leagues,
        }
        if meta["already_posted_in_meta"]:
            proj_04["warning"] = "meta.md 已含 '统计写入：已入账'，禁止重复叠加差量！"

    mean_brier_6 = round(sum(brier_vals) / len(brier_vals), 6) if brier_vals else None
    mean_ign_4 = round(sum(ign_vals) / len(ign_vals), 4) if ign_vals else None
    return {
        "status": "ok",
        "sales_date": sales_date,
        "source_mode": source_mode,
        **({"scoped_match_ids": scoped_ids} if scoped_ids is not None else {}),
        "score_provenance_gate": score_provenance_gate,
        "daily_summary": {
            "evaluated_count": eval_cnt, "1x2_primary_hits": p_hits, "1x2_primary_rate": _fmt_pct(p_hits, eval_cnt),
            "1x2_dual_hits": dual_hits, "1x2_dual_rate": _fmt_pct(dual_hits, eval_cnt),
            "ah_denom": ah_denom, "ah_credit": ah_credit, "ah_pushes": ah_pushes, "ah_rate": _fmt_pct(ah_credit, ah_denom),
            "sporttery_hcap_denom": sp_hcap_denom, "sporttery_hcap_hits": sp_hcap_hits, "sporttery_hcap_rate": _fmt_pct(sp_hcap_hits, sp_hcap_denom),
            "sporttery_goals_denom": sp_goals_denom, "sporttery_goals_hits": sp_goals_hits, "sporttery_goals_rate": _fmt_pct(sp_goals_hits, sp_goals_denom),
            "ou_published_in_recommend": meta["published_ou"],
            "ou_card_only_strict_hits": ou_card_strict_hits, "ou_card_only_strict_denom": ou_card_strict_denom,
            "ou_card_only_coverage_hits": ou_card_cov_hits,
            "parlays_count": parlay_cnt, "parlays_hits": parlay_hits, "parlays_manual_count": parlay_manual_cnt,
            "parlays_roi_stake": parlay_roi_stake, "parlays_roi_return": parlay_roi_return,
            "parlays_roi_net": round(parlay_roi_return - parlay_roi_stake, 2),
            "parlays_roi_pct": round(((parlay_roi_return - parlay_roi_stake) / parlay_roi_stake) * 100.0, 1) if parlay_roi_stake > 0 else None,
            "mean_brier": round(mean_brier_6, 3) if mean_brier_6 is not None else None, "mean_brier_exact": mean_brier_6,
            "mean_ign": round(mean_ign_4, 3) if mean_ign_4 is not None else None, "mean_ign_exact": mean_ign_4,
            "conformal_raw_covered": conf_raw_cov, "conformal_raw_total": conf_raw_tot, "conformal_raw_rate": _fmt_pct(conf_raw_cov, conf_raw_tot),
        },
        "same_day_ab": _paired(settled_matches),
        "primary_accounting": _primary_accounting(day_dir.parent, sales_date, meta, expected, settled_matches, unverified_matches, missing_cards),
        "unverified_matches": unverified_matches,
        "deep_review_cards": deep_review_cards,
        "untraded_matches": missing_cards,
        "pending_matches": pending_matches,
        "cancelled_matches": cancelled_matches,
        "parlays": parlay_results,
        "matches": settled_matches,
        "ledger_04_projection": proj_04,
    }


def run_day(
    repo_root: pathlib.Path,
    sales_date: str,
    phase: str,
    match_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Execute read-only 'audit' or compact 'settle' pass (<8 KB each)."""
    if phase == "audit":
        return _compute_day_bundle(repo_root, sales_date, mask_scores=True, match_ids=match_ids)
    bundle = _compute_day_bundle(repo_root, sales_date, mask_scores=False, match_ids=match_ids)
    if bundle.get("status") != "ok":
        return bundle

    # Compact <8 KB view for LLM decision brief (zero truncation).
    layer_states = []
    def compact_decision(decision):
        layers = {}
        for name,state in decision['layers'].items():
            if state not in layer_states:
                layer_states.append(state)
            layers[name] = layer_states.index(state)
        return dict(decision,layers=layers)
    compact_matches = [
        {
            "c": m["code"], "id": m["match_id"], "m": f"{m['home']} {m['full_time']} {m['away']}",
            "ht": m["half_time"], "1x2": m["1x2"]["verdict"],
            "ah": f"{m['ah']['raw']} {m['ah']['verdict']}",
            **({"tg": f"{m['total_goals']['raw']} {m['total_goals']['verdict']}".strip()} if m["total_goals"]["parse_status"] != "empty" else {}),
            "ou": f"{m['ou'].get('verdict_strict', '—')}/{m['ou'].get('verdict_coverage', '—')}",
            "e": [round(x, 2) for x in m["residual_e"]] if m["residual_e"] else None,
            "b": round(m["brier"], 3) if m["brier"] is not None else None,
            "miss": m["miss_type"],
            **({"decision": compact_decision(m["decision"])} if m["decision"]["status"] == "verified" else {}),
        }
        for m in bundle["matches"]
    ]
    accounting = dict(bundle['primary_accounting'],layer_states=layer_states)
    history = accounting['history']
    bayesian = dict(history['bayesian'])
    bayesian['entity_count'] = len(bayesian.pop('entities'))
    accounting['history'] = dict(history,bayesian=bayesian)
    return {
        "status": "ok",
        "phase": "settle",
        "sales_date": sales_date,
        "source_mode": bundle["source_mode"],
        **({"scoped_match_ids": bundle["scoped_match_ids"]} if "scoped_match_ids" in bundle else {}),
        "score_provenance_gate": bundle["score_provenance_gate"],
        "daily_summary": bundle["daily_summary"],
        "same_day_ab": bundle["same_day_ab"],
        "primary_accounting": accounting,
        "unverified_matches": [{"id": u["match_id"], "code": u["code"], "reason": u["reason"], "tag": u["tag"],
                                "m": f"{u['home']} {u['full_time']} {u['away']}"} for u in bundle["unverified_matches"]],
        "deep_review_cards": bundle["deep_review_cards"],
        "untraded_matches": [{"code": u["code"], "id": u["match_id"], "lg": u["league"], "m": f"{u['home']} {u.get('full_time', '—')} {u['away']}", "ht": u.get("half_time", "N/A"), "tag": u["tag"]} for u in bundle["untraded_matches"]],
        "pending_matches": bundle["pending_matches"],
        "cancelled_matches": bundle["cancelled_matches"],
        "parlays": [
            {
                "label": p["label"], "type": p["parlay_type"], "tier": p.get("parlay_tier"),
                "hit": p["hit"], "odds": p.get("quoted_odds"), "payout": p.get("payout_units"),
                "status": p["parse_status"],
            }
            for p in bundle["parlays"]
        ],
        "matches": compact_matches,
        # Only the daily delta belongs in the compact report. The complete before/after
        # projection stays in the bundle used for review and atomic ledger writes.
        "ledger_04_projection": {
            k: ({dk: dv for dk, dv in v.items() if dk != "nonfav_1x2"} if k == "delta" and isinstance(v, dict) else v)
            for k, v in bundle["ledger_04_projection"].items()
            if k not in ("before_summary", "projected_after")
        },
    }


def _check_non_lazy_text(val: Any, min_len: int) -> Optional[str]:
    s = _clean_str(val)
    if len(s) < min_len:
        return f"length {len(s)} < required {min_len}"
    if s in LAZY_PHRASES:
        return f"placeholder/lazy phrase rejected: {s!r}"
    return None


def validate_diagnosis(
    bundle: Dict[str, Any],
    diagnosis: Any,
    paper_matrix: Dict[str, Dict[str, str]],
) -> List[Dict[str, str]]:
    """Enforce anti-slop review quality gates before rendering or writing."""
    violations: List[Dict[str, str]] = []
    if not isinstance(diagnosis, dict):
        return [{"match_id": "*", "field": "root", "reason": "Diagnosis JSON must be an object.", "hint": "Pass a JSON object via --diagnosis-stdin."}]

    def _add(mid: str, field: str, reason: str, hint: str) -> None:
        violations.append({"match_id": mid, "field": field, "reason": reason, "hint": hint})

    if (err := _check_non_lazy_text(diagnosis.get("blind_audit_summary"), 20)):
        _add("*", "blind_audit_summary", err, "Summarize Step 1.5 Aiyer blind review across all N cards (>=20 chars).")
    if (err := _check_non_lazy_text(diagnosis.get("bayesian_summary"), 20)):
        _add("*", "bayesian_summary", err, "Summarize sync_day_ledgers Bayesian health, H1-H7 status, and drift status (>=20 chars).")
    if (err := _check_non_lazy_text(diagnosis.get("evo_summary"), 10)):
        _add("*", "evo_summary", err, "Summarize evolution_status result (e.g. new_trajectories/30, evolution_due) (>=10 chars).")
    if (err := _check_non_lazy_text(diagnosis.get("lesson"), 6)):
        _add("*", "lesson", err, "Provide concrete lesson or explicit '今日无新教训' (>=6 chars).")
    if (err := _check_non_lazy_text(diagnosis.get("strategy_note"), 15)):
        _add("*", "strategy_note", err, "Provide strategy observation (>=15 chars).")

    aiyer_map = diagnosis.get("aiyer_verdicts") if isinstance(diagnosis.get("aiyer_verdicts"), dict) else {}
    hits_map = diagnosis.get("hits") if isinstance(diagnosis.get("hits"), dict) else {}
    ah_only_map = diagnosis.get("ah_only_misses") if isinstance(diagnosis.get("ah_only_misses"), dict) else {}
    missed_map = diagnosis.get("missed_primary") if isinstance(diagnosis.get("missed_primary"), dict) else {}

    for m in bundle["matches"]:
        mid = m["match_id"]
        if not _clean_str(aiyer_map.get(mid)):
            _add(mid, f"aiyer_verdicts.{mid}", "Missing Aiyer falsifier verdict.", "Provide '【未触发】' or '【已触发：...】'.")
        if m["1x2"]["primary_hit"]:
            if (err := _check_non_lazy_text(hits_map.get(mid), 20)):
                _add(mid, f"hits.{mid}", err, "4a hit-steal note must explain bookmaker tactic verification (>=20 chars, no boilerplate).")
            if m["miss_type"] == "ah_only":
                if (err := _check_non_lazy_text(ah_only_map.get(mid), 25)):
                    _add(mid, f"ah_only_misses.{mid}", err, "1X2 hit but AH missed: explain why handicap failed after reading full card (>=25 chars).")
        else:
            item = missed_map.get(mid)
            if not isinstance(item, dict):
                _add(mid, f"missed_primary.{mid}", "Missing missed-primary diagnosis block.", "Provide missed_primary object (full for P0_UPSET_MISS; lightweight residual_category+key_review allowed for P1_FAV_MISS).")
                continue
            cat = _clean_str(item.get("residual_category"))
            if cat not in VALID_RESIDUAL_CATEGORIES:
                _add(mid, f"missed_primary.{mid}.residual_category", f"Invalid category {cat!r}.", "Must be one of Noise, Gap-1, Gap-2, Gap-3.")
            if (err := _check_non_lazy_text(item.get("key_review"), 20)):
                _add(mid, f"missed_primary.{mid}.key_review", err, "Explain pre-match key judgment vs actual outcome (>=20 chars).")
            is_fav_light = (m.get("review_priority") == "P1_FAV_MISS")
            if is_fav_light:
                # Favorite-straight miss: honest accounting + lightweight noise check (no forced bloat, does not drive upset-playbook weakening).
                continue
            if (err := _check_non_lazy_text(item.get("mz_three_questions"), 40)):
                _add(mid, f"missed_primary.{mid}.mz_three_questions", err, "Answer MZ 3 orthogonality questions (sharp shift / revert / AH-Euro gap, >=40 chars).")
            dims = item.get("bookmaker_five_dims")
            if not isinstance(dims, dict):
                _add(mid, f"missed_primary.{mid}.bookmaker_five_dims", "Missing 5-dimension bookmaker reflection dict.", f"Provide keys: {list(REQUIRED_FIVE_DIMS)}.")
            else:
                for dk in REQUIRED_FIVE_DIMS:
                    if (err := _check_non_lazy_text(dims.get(dk), 15)):
                        _add(mid, f"missed_primary.{mid}.bookmaker_five_dims.{dk}", err, f"Complete bookmaker dimension {dk} (>=15 chars).")
            sids = item.get("paper_source_ids")
            if not isinstance(sids, list) or not sids:
                _add(mid, f"missed_primary.{mid}.paper_source_ids", "Missing paper_source_ids list.", "Provide >=1 canonical source_id from nineteen-papers-execution-matrix.md.")
            else:
                for sid in sids:
                    sid_s = _clean_str(sid)
                    if paper_matrix and sid_s not in paper_matrix:
                        _add(mid, f"missed_primary.{mid}.paper_source_ids", f"Unknown source_id {sid_s!r}.", "Use an exact source_id from nineteen-papers-execution-matrix.md.")
            if (err := _check_non_lazy_text(item.get("paper_diagnosis"), 25)):
                _add(mid, f"missed_primary.{mid}.paper_diagnosis", err, "Connect cited paper quote to this match's failure (>=25 chars).")
            cf_str = _clean_str(item.get("counterfactual"))
            if (err := _check_non_lazy_text(cf_str, 20)):
                _add(mid, f"missed_primary.{mid}.counterfactual", err, "Provide pre-match Pinnacle reverse odds & counterfactual reflection (>=20 chars).")
            elif not re.search(r"\d+\.\d{2}", cf_str):
                _add(mid, f"missed_primary.{mid}.counterfactual", "Missing decimal Pinnacle odds (e.g. 5.95) in counterfactual.", "Quote actual pre-match Pinnacle odds from the card.")

    return violations


def _accounting_lines(accounting):
    c, sec, core, flips, rb = (accounting[k] for k in ("coverage", "secondary", "core", "flips", "readback"))
    yield f"首选核实 {c['verified_hits']}/{c['verified']}，覆盖 {c['verified']}/{c['scheduled']}（{_fmt_rate_text(c['verified_rate'])}）。旧卡明确首选 {c['legacy_unverified']}，缺证或冲突 {c['unverified']}，未推演 {c['untraded']}。"
    yield f"次选命中 {sec['hits']}/{sec['n']}，核心首选 {core['hits']}/{core['n']}。改对 {flips['flip_wins']}，改错 {flips['flip_losses_to_market']}，双方均错 {flips['flip_both_wrong']}，净增 {flips['flip_net_gain']:+d}。"
    nf = accounting["nonfav"]
    yield f"非热门冷门局（`outcome != market_top1`，无赔率死线）首选捕获 {nf['hits']}/{nf['n']}（{_fmt_rate_text(_fmt_pct(nf['hits'], nf['n']))}），弃热识别 {nf['rejected']}/{nf['n']}（{_fmt_rate_text(_fmt_pct(nf['rejected'], nf['n']))}）。"
    for source, title in ((arbiter.MARKET, "平博"), ("non_sporttery_consensus", "非体彩共识"), ("unknown", "来源未记载")):
        p = accounting["paired"][source]
        if p["n"] or source == arbiter.MARKET:
            yield f"{title}同场 {p['n']}，市场命中 {p['raw_hits']}，首选命中 {p['act_hits']}，改选 {p['disc']}。"
    yield f"日更三账核对 `{rb['status']}`，配对 {rb['paired']}，首选 {rb['portfolio']}，核心 {rb['core']}，引擎 {rb['engine_rows']}/{rb['expected_engine_rows']}。"
    if rb["mismatched_ids"]:
        yield "待核对场次 " + "、".join(rb["mismatched_ids"])
    if rb.get("errors"):
        yield "读取失败 " + "、".join(f"{k} {v}" for k, v in rb["errors"].items())
    history = accounting['history']
    yield f"历史截点 `{history['cutoff_time'] or '缺失'}`；有效历史不授予仲裁权限，实际贡献见引擎表。"
    yield "| 历史流 | 原始行 | 时点可见 | 有效行 | 排除原因 |"
    yield "| --- | ---: | ---: | ---: | --- |"
    for name,title in (('conformal','共形'),('bayesian','贝叶斯战法'),('residual','残差')):
        h = history[name]
        reasons = '、'.join(f'{k}:{v}' for k,v in sorted(h['excluded'].items())) or '—'
        yield f"| {title} | {h['raw_rows']} | {h['causal_rows']} | {h['usable_rows']} | {reasons} |"
    streams = history['conformal']['streams']
    if streams:
        yield "共形来源/版本有效数 " + "、".join(f"{s['score_source']}@{s['strategy_version'] or 'legacy'}:{s['usable_rows']}" for s in streams)
    if history['bayesian']['entities']:
        yield "贝叶斯实体有效数 " + "、".join(f'{eid}:{n}' for eid,n in history['bayesian']['entities'].items())
    if accounting["engines"]:
        yield ""
        yield "| 引擎 | 可用 | 获准 | 贡献 | 移除改选 | 被拦 |"
        yield "| --- | ---: | ---: | ---: | ---: | ---: |"
        for eid, counts in accounting["engines"].items():
            yield f"| {eid} | " + " | ".join(str(counts[k]) for k in sync.Bayesian.ENGINE_FLAGS) + " |"
    for alert in accounting["alerts"]:
        yield f"⚠️ `{alert['code']}` {alert['entity_id']} 在 {'、'.join(alert['batches'])} 的 {'、'.join(alert['zero'])} 均为零，待复核。"
    yield ""


def _build_post_review_markdown(
    bundle: Dict[str, Any],
    diagnosis: Dict[str, Any],
    paper_matrix: Dict[str, Dict[str, str]],
    ledger_status: str,
    delivery_status: str,
) -> Tuple[str, str]:
    """Deterministically assemble full-fidelity `## 赛后复盘` markdown + standalone 8-col table."""
    sd = bundle["sales_date"]
    ds = bundle["daily_summary"]
    col6_updates = diagnosis.get("col6_updates") if isinstance(diagnosis.get("col6_updates"), dict) else {}
    aiyer_map = diagnosis["aiyer_verdicts"]
    hits_map = diagnosis["hits"]
    ah_only_map = diagnosis.get("ah_only_misses") or {}
    missed_map = diagnosis.get("missed_primary") or {}
    proj = bundle["ledger_04_projection"]

    # 8-col reconciliation table (canonical verbatim header from recommendation/SKILL.md §2).
    t8_lines = [
        "| 场次/时间 | 对阵双方 | 胜负平 | 让球 | 总进球数 | 胜/平/负点概率（OO-EPC去水） | 庄家诱盘破译 | Polymarket 真实链接 |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    t10_lines = [
        "| matchId | 联赛 | 主队 vs 客队 | 比分 | 胜平负命中（首选/覆盖分列） | 亚盘命中 | 大小球严格(首选) | 大小球覆盖(首或次) | 三端有向残差 (e_主,e_平,e_客) | 残差分类 |",
        "| ------ | ---- | ----------- | ---- | --------------------- | -------- | --------------- | ------------------ | ------------------------- | -------- |",
    ]
    for m in bundle["matches"]:
        mid = m["match_id"]
        c6 = _clean_str(col6_updates.get(mid)) or m["pre_decode_col6"]
        tg_m = m.get("total_goals") or {}
        tg_cell = f"{tg_m['raw']} {tg_m['verdict']}".strip() if tg_m.get("raw") else "—"
        t8_lines.append(
            f"| {m['code']} {m['kickoff_display']} | {m['home']} **{m['full_time']}** {m['away']} | "
            f"首选：**{m['1x2']['primary']}**｜次选：**{m['1x2']['secondary']}** {m['1x2']['verdict']} | "
            f"{m['ah']['raw']} {m['ah']['verdict']} | {tg_cell} | {m['probs_display']} | {c6} | {m['polymarket']} |"
        )
        e_str = f"({m['residual_e'][0]:+.2f},{m['residual_e'][1]:+.2f},{m['residual_e'][2]:+.2f})" if m["residual_e"] else "无概率"
        ou_s, ou_c = m["ou"].get("verdict_strict", "—"), m["ou"].get("verdict_coverage", "—")
        if not m["ou"].get("published_in_recommend") and ou_s != "—":
            ou_s, ou_c = f"{ou_s}（卡内）", f"{ou_c}（卡内）"
        ah_short = {"full_win": "✅", "half_win": "赢半", "push": "走水", "half_loss": "输半", "full_loss": "❌"}.get(m["ah"].get("result") or "", "需核")
        cls_1x2 = f"首选{'✅' if m['1x2']['primary_hit'] else '❌'}；覆盖{'✅' if m['1x2']['dual_hit'] else '❌'}"
        res_cat = "命中免标" if m["1x2"]["primary_hit"] else missed_map[mid]["residual_category"]
        t10_lines.append(f"| {mid} | {m['league']} | {m['home']} vs {m['away']} | {m['full_time']} | {cls_1x2} | {ah_short} | {ou_s} | {ou_c} | {e_str} | {res_cat} |")

    for u in bundle["untraded_matches"]:
        ft_u = u.get("full_time") or "—"
        ko_u = re.sub(r"^\d{4}-", "", _clean_str(u.get("kickoff")))
        poly_u = _clean_str(u.get("polymarket")) or "[官方未开盘]"
        t8_lines.append(
            f"| {u['code']} {ko_u} | {u['home']} **{ft_u}** {u['away']} | [赛前未推演/不可评分] | [赛前未推演/不可评分] | [赛前未推演/不可评分] | — | 赛前未推演，排除分母。 | {poly_u} |"
        )
        t10_lines.append(f"| {u['match_id']} | {u['league']} | {u['home']} vs {u['away']} | {ft_u} | 不可评分（赛前未推演） | 不可评分 | 不可评分 | — | 无概率 | 非工单跳过 |")

    for u in bundle["unverified_matches"]:
        ko = re.sub(r"^\d{4}-", "", u["kickoff"])
        tag = u["tag"]
        t8_lines.append(f"| {u['code']} {ko} | {u['home']} **{u['full_time']}** {u['away']} | {tag} | {tag} | {tag} | — | 排除分母 | {u['polymarket']} |")
        t10_lines.append(f"| {u['match_id']} | {u['league']} | {u['home']} vs {u['away']} | {u['full_time']} | {tag} | 不可评分 | 不可评分 | — | — | 不计错题 |")

    table_8_str = "\n".join(t8_lines)
    out: List[str] = ["## 赛后复盘", ""]
    if bundle["untraded_matches"]:
        un_txt = "、".join(f"{u['code']} {u['home']} vs {u['away']} (ID: {u['match_id']})" for u in bundle["untraded_matches"])
        out.extend([f"> [!CAUTION] 🚨 赛前推演漏场红线报警，{un_txt} 标 `[赛前未推演/不可评分]` 并排除分母。", ""])
    out.extend([table_8_str, "", *_accounting_lines(bundle["primary_accounting"])])
    out.append(f"本次可评分 {ds['evaluated_count']} 场，未核实 {len(bundle['unverified_matches'])} 场，未推演 {len(bundle['untraded_matches'])} 场。")
    todo_parts: List[str] = []
    if bundle.get("pending_matches"):
        todo_parts.append("未完场补录：" + "、".join(f"{p['code']}({p['match_id']})" for p in bundle["pending_matches"]))
    if ds.get("parlays_manual_count", 0) > 0:
        todo_parts.append(f"{ds['parlays_manual_count']} 组串关待人工复核")
    if _clean_str(diagnosis.get("todo")):
        todo_parts.append(_clean_str(diagnosis.get("todo")))
    todo_txt = "；".join(todo_parts) if todo_parts else "无"
    out.append(f"方法证据：完整（Aiyer 零比分盲审前置完成；`settle_day.py` 确定性结算 + 防敷衍质量门禁通过）；待办：{todo_txt}")

    if proj.get("projected_after"):
        bf, af = proj["before_summary"], proj["projected_after"]
        out.append(
            f"统计写入：{ledger_status}；入账键及旧/新贡献：`{sd}` {ds['evaluated_count']} 场——"
            f"总推荐 `{bf['1x2']['rec']}→{af['1x2']['rec']}`、总命中 `{bf['1x2']['hit']}→{af['1x2']['hit']}`（`{_fmt_rate_text(af['1x2']['rate'])}`）；"
            f"亚盘 `{bf['ah']['rec']}→{af['ah']['rec']}` / `{bf['ah']['hit']}→{af['ah']['hit']}`（`{_fmt_rate_text(af['ah']['rate'])}`）；"
            f"串关 `{bf['parlays_total']['rec']}→{af['parlays_total']['rec']}` / `{bf['parlays_total']['hit']}→{af['parlays_total']['hit']}`（`{_fmt_rate_text(af['parlays_total']['rate'])}`）。"
        )
    else:
        out.append(f"统计写入：{ledger_status}")
    out.append(f"投递状态：{delivery_status}；回执：deterministically rendered via settle_day.py")
    out.extend(["", "---", "", f"📋 **{sd} 复盘报告**", ""])

    out.append("> **`[SCORE-PROVENANCE-GATE]` 一手物理存证核验**：")
    for line in bundle["score_provenance_gate"]:
        out.append(f"> - `{line}`")
    out.append(f"> **步骤 1.5 结果偏见防火墙（Aiyer 2023）**：{diagnosis['blind_audit_summary']}")
    out.extend(["", "---", ""])

    hcap_parts: List[str] = []
    if ds.get("sporttery_hcap_denom", 0) > 0:
        hcap_parts.append(f"{ds['sporttery_hcap_hits']} / {ds['sporttery_hcap_denom']} 体彩让球命中")
    if ds["ah_denom"] > 0 or not hcap_parts:
        hcap_parts.append(f"{ds['ah_credit']:g} / {ds['ah_denom']} 亚盘命中")
    out.append(f"✅ **命中（{ds['1x2_primary_hits']} / {ds['evaluated_count']} 胜平负首选命中；{'；'.join(hcap_parts)}）**：")
    upset_genes_map = diagnosis.get("upset_hit_genes") if isinstance(diagnosis.get("upset_hit_genes"), dict) else {}
    for m in bundle["matches"]:
        if not m["1x2"]["primary_hit"]:
            continue
        mid = m["match_id"]
        hit_badge = "｜🌟P0金色抓冷样板（建议评估收录防退化样本库）" if m.get("review_priority") == "P0_UPSET_HIT" else ""
        out.append(f"- **[{m['league']}] {m['home']} {m['full_time']} {m['away']}（{m['code']}，半场 {m['half_time']}{hit_badge}）** | 推荐：首选 {m['1x2']['primary']} / 次选 {m['1x2']['secondary']} → ✅ 首选中（亚盘 {m['ah']['raw']} {m['ah']['verdict']}；卡内大小球 严{m['ou']['verdict_strict']}/覆{m['ou']['verdict_coverage']}）")
        out.append(f"  - 🔗 https://m.titan007.com/analy/Analysis/{mid}.htm")
        out.append(f"  - ⚖️ 反证判定：{aiyer_map[mid]} ｜ 📋 庄家操盘验证：{hits_map[mid]}")
        if _clean_str(upset_genes_map.get(mid)):
            out.append(f"  - 🧬 抓冷泛化正向基因：{upset_genes_map[mid]}")
        if m["miss_type"] == "ah_only":
            out.append(f"  - ⚠️ 亚盘失手复核：{ah_only_map[mid]}")

    missed_count = ds["evaluated_count"] - ds["1x2_primary_hits"]
    if ds["evaluated_count"] > 0 and missed_count == 0:
        out.extend(["", "---", "", "✅ **零失手复核**：今日已评估场次胜平负首选全中（0 场首选未中，免深度抓包与反事实对账）。"])
    elif missed_count > 0:
        out.extend(["", "---", "", f"❌ **未中（{missed_count} 场首选未中分级复盘）**："])
        _MISS_BADGES = {
            "P0A_TRAPPED_BY_FAV": "🚨P0A盲跟热门被设局收割（头号深挖·优先进化）",
            "P0B_FORK_MISS": "🟡P0B弃热成功·平/冷胜分叉偏（专查nonfav_fork）",
            "P0_UPSET_MISS": "🔥P0设局冷门漏抓",
            "P1_FAV_MISS": "🫧P1低赔正路轻复盘（诚实入账·不触发改冷提案）",
        }
        for m in bundle["matches"]:
            if m["1x2"]["primary_hit"]:
                continue
            mid = m["match_id"]
            it = missed_map[mid]
            prio = m.get("review_priority") or "P0_UPSET_MISS"
            prio_badge = _MISS_BADGES.get(prio, "🔥P0设局冷门漏抓")
            dims = it.get("bookmaker_five_dims") if isinstance(it.get("bookmaker_five_dims"), dict) else None
            e = m["residual_e"]
            e_txt = f"(e_主 {e[0]:+.2f}, e_平 {e[1]:+.2f}, e_客 {e[2]:+.2f})" if e else "无概率"
            out.append(f"- **[{m['league']}] {m['home']} {m['full_time']} {m['away']}（{m['code']}，半场 {m['half_time']}｜{prio_badge}）** | 推荐：首选 {m['1x2']['primary']} / 次选 {m['1x2']['secondary']} → {m['1x2']['verdict']}（亚盘 {m['ah']['raw']} {m['ah']['verdict']}）")
            out.append(f"  - 🔗 https://m.titan007.com/analy/Analysis/{mid}.htm")
            out.append(f"  - 关键判断回顾：{it['key_review']}")
            brier_txt = f"{m['brier']:.3f}" if m.get("brier") is not None else "—"
            ign_txt = f"{m['ign']:.3f}" if m.get("ign") is not None else "—"
            mz_txt = _clean_str(it.get("mz_three_questions"))
            if mz_txt:
                out.append(f"  - 📐 三端有向残差与归因：`e = {e_txt}` | `Brier={brier_txt}, IGN={ign_txt}` | MZ三问：{mz_txt} | 归因：**`{it['residual_category']}`**")
            else:
                out.append(f"  - 📐 三端有向残差与归因：`e = {e_txt}` | `Brier={brier_txt}, IGN={ign_txt}` | 归因：**`{it['residual_category']}`**")
            out.append(f"  - ⚖️ 反证触发判定：{aiyer_map[mid]}")
            if dims:
                out.append(f"  - ① 大众偏见与引流 (Levitt 2004 / Dmochowski 2026)：{dims['levitt_bias']}")
                out.append(f"  - ② 时序假摔与震仓 (Winkelmann 2026)：{dims['winkelmann_timing']}")
                out.append(f"  - ③ 跨市场张力 (Constantinou 2022)：{dims['constantinou_cross_market']}")
                out.append(f"  - ④ 庄家净赔付最小化落点：{dims['net_payout_vacuum']}")
                out.append(f"  - ⑤ 微观七表复核 (Macrì 2025)：{dims['macri_seven_tables']}")
            sids = it.get("paper_source_ids") if isinstance(it.get("paper_source_ids"), list) else []
            if sids and _clean_str(it.get("paper_diagnosis")):
                quotes = []
                for sid in sids:
                    pm = paper_matrix.get(sid)
                    if pm:
                        quotes.append(f"`{sid}`（{pm['citation']}；{pm['host_cards']}）— {pm['verbatim_anchor']}")
                out.append(f"  - 📚 适用论文穿透诊断：{'；'.join(quotes)}。诊断：{it['paper_diagnosis']}")

        cf_lines = [
            f"- `{m['match_id']}` {m['home']} {m['full_time']} {m['away']}：{missed_map[m['match_id']]['counterfactual']}"
            for m in bundle["matches"]
            if (not m["1x2"]["primary_hit"]) and _clean_str(missed_map[m["match_id"]].get("counterfactual"))
        ]
        if cf_lines:
            out.extend(["", "---", "", "🔄 **反事实分析（赛前平博真实对账）**：", *cf_lines])

    conf_rate_txt = _fmt_rate_text(ds["conformal_raw_rate"], "冷启动未就绪")
    p1_rate_txt = _fmt_rate_text(ds["1x2_primary_rate"])
    dual_rate_txt = _fmt_rate_text(ds["1x2_dual_rate"])
    ah_rate_txt = _fmt_rate_text(ds["ah_rate"])
    sp_rate_txt = _fmt_rate_text(ds.get("sporttery_hcap_rate"))
    daily_hcap_segs: List[str] = []
    if ds.get("sporttery_hcap_denom", 0) > 0:
        daily_hcap_segs.append(f"体彩让球 **{ds['sporttery_hcap_hits']}/{ds['sporttery_hcap_denom']}（{sp_rate_txt}）**")
    if ds.get("sporttery_goals_denom", 0) > 0:
        sg_rate_txt = _fmt_rate_text(ds.get("sporttery_goals_rate"))
        daily_hcap_segs.append(f"体彩总进球 **{ds['sporttery_goals_hits']}/{ds['sporttery_goals_denom']}（{sg_rate_txt}）**")
    if ds["ah_denom"] > 0 or ds["ah_pushes"] > 0 or not daily_hcap_segs:
        daily_hcap_segs.append(f"亚盘 **{ds['ah_credit']:g}/{ds['ah_denom']}（{ah_rate_txt}，走水 {ds['ah_pushes']}）**")
    parlay_manual_note = f"（另有 {ds.get('parlays_manual_count', 0)} 组待人工复核）" if ds.get("parlays_manual_count", 0) > 0 else ""
    mb_txt = f"{ds['mean_brier']}" if ds.get("mean_brier") is not None else "—"
    mi_txt = f"{ds['mean_ign']}" if ds.get("mean_ign") is not None else "—"
    out.extend([
        "",
        f"💡 **今日教训**：{diagnosis['lesson']}",
        f"🛡️ **贝叶斯与待验证体检**：{diagnosis['bayesian_summary']}",
        f"🧬 **EvoOntology 进化门禁**：{diagnosis['evo_summary']}",
        f"📈 **概率打分**：均布莱尔 **{mb_txt}**（均 IGN `{mi_txt}` bit）；原始 OO-EPC 共形覆盖 **`{ds['conformal_raw_covered']}/{ds['conformal_raw_total']}`（{conf_rate_txt}）** vs 我方首选 **`{ds['1x2_primary_hits']}/{ds['evaluated_count']}`（{p1_rate_txt}）** / 双选覆盖 **`{ds['1x2_dual_hits']}/{ds['evaluated_count']}`（{dual_rate_txt}）**。",
        f"📈 **当日战绩**：胜平负 **{ds['1x2_primary_hits']}/{ds['evaluated_count']}（{p1_rate_txt}）**，双选 **{ds['1x2_dual_hits']}/{ds['evaluated_count']}（{dual_rate_txt}）**；{'；'.join(daily_hcap_segs)}；串关 **{ds['parlays_hits']}/{ds['parlays_count']}**{parlay_manual_note}。",
    ])
    if bundle.get("parlays"):
        out.append("📈 **串关复盘**：")
        for pr in bundle["parlays"]:
            roi_ok = bool(pr.get("roi_tracked") and pr.get("payout_units") is not None)
            if pr.get("hit") is True:
                pay_note = f"（实收 {pr['payout_units']:.2f}u，净 {_fmt_signed_units_text(pr['payout_units'] - 1.0)}u）" if roi_ok else ""
                p_verdict = f"✅ 命中{pay_note}"
            elif pr.get("hit") is False:
                missed_legs = [
                    _clean_str(lg.get("raw")).split("（")[0].split("(")[0].strip()
                    for lg in pr.get("legs", [])
                    if lg.get("hit") is False
                ]
                miss_note = f"（未中：{' / '.join(missed_legs)}）" if missed_legs else ""
                odds_note = f"［报价 {pr['quoted_odds']:.2f}x，实收 0.00u］" if (roi_ok and pr.get("quoted_odds") is not None) else ""
                p_verdict = f"❌ 未中{miss_note}{odds_note}"
            else:
                p_verdict = "⚠️ 待人工复核"
            tier_tag = f"［{pr['parlay_tier']}］" if pr.get("parlay_tier") else ""
            out.append(f"  - **{pr['label']}（{pr['parlay_type']}）{tier_tag}**：{pr['raw_text']} → {p_verdict}")
    out.extend([
        f"🔧 **策略观察**：{diagnosis['strategy_note']}",
        "",
        "*署名：足球庄家倍率精算师*",
        "",
        "### 样本数据（仅记录本次已计算字段，不新增抓取）",
        "",
        *t10_lines,
        "",
    ])
    return "\n".join(out), table_8_str


def _write_meta_post_review(meta_path: pathlib.Path, review_md: str) -> None:
    """Atomically replace or append `## 赛后复盘` strictly below `<!-- SCRAPER:SCHEDULE:END -->`."""
    orig = meta_path.read_text(encoding="utf-8-sig")
    end_marker = "<!-- SCRAPER:SCHEDULE:END -->"
    end_pos = orig.find(end_marker)
    if end_pos < 0:
        raise ValueError(f"Missing {end_marker} in {meta_path}")
    split_pos = end_pos + len(end_marker)
    prefix_locked = orig[:split_pos]
    body = orig[split_pos:]
    rev_idx = body.find("\n## 赛后复盘")
    if rev_idx >= 0:
        new_body = body[:rev_idx].rstrip() + "\n\n\n" + review_md.lstrip()
    else:
        new_body = body.rstrip() + "\n\n\n" + review_md.lstrip()
    final_text = prefix_locked + new_body
    assert final_text.startswith(prefix_locked), "Schedule region mutation invariant violated!"
    _atomic_write_text(meta_path, final_text)


def _update_ledger_04(path_04: pathlib.Path, bundle: Dict[str, Any], diagnosis: Dict[str, Any]) -> None:
    """Atomically update numeric cumulative tables in 04-累计战绩与复盘总表.md (zero team names/IDs)."""
    text = path_04.read_text(encoding="utf-8-sig")
    proj = bundle["ledger_04_projection"]
    af = proj["projected_after"]
    sd = bundle["sales_date"]

    # Compute residual deltas strictly from verified missed_primary diagnoses.
    res_deltas = {"Noise": 0, "Gap-1": 0, "Gap-2": 0, "Gap-3": 0}
    for m in bundle["matches"]:
        if not m["1x2"]["primary_hit"]:
            cat = diagnosis["missed_primary"][m["match_id"]]["residual_category"]
            res_deltas[cat] += 1

    lines = text.splitlines()
    out_lines: List[str] = []
    section = ""
    seen_leagues = set()

    for line in lines:
        s = line.strip()
        if s.startswith("## 1. 累计战绩汇总") and sd not in s:
            line = re.sub(r"(完场结算)", f"、{sd} \\1", line, count=1)
        elif s.startswith("- **总推荐**："):
            line = f"- **总推荐**：{af['1x2']['rec']} 场"
        elif s.startswith("- **总命中**："):
            line = f"- **总命中**：{af['1x2']['hit']} 场"
        elif s.startswith("- **总命中率**："):
            line = f"- **总命中率**：**{_fmt_rate_text(af['1x2']['rate'])}**"
        elif s.startswith("### 1.1"):
            section = "1.1"
        elif s.startswith("### 1.2.1"):
            section = "1.2.1"
        elif s.startswith("### 1.2"):
            section = "1.2"
        elif s.startswith("### 1.3"):
            section = "1.3"
        elif s.startswith("### 1.4"):
            # Insert any brand-new leagues before leaving section 1.3.
            if section == "1.3":
                for lg_name, lg_obj in af["leagues"].items():
                    if lg_name not in seen_leagues:
                        a = lg_obj["after"]
                        out_lines.append(f"| {lg_name} | {a['rec']} | {a['hit']} | {_fmt_rate_text(a['rate'])} |")
            section = "1.4"
        elif s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if section == "1.1" and len(cells) >= 5:
                if cells[0] == "胜平负（1X2）":
                    line = f"| 胜平负（1X2） | {af['1x2']['rec']} | {af['1x2']['hit']} | {_fmt_rate_text(af['1x2']['rate'])} | {cells[4]} |"
                elif cells[0] == "非热门局首选捕获（1X2）":
                    nf_af = af.get("nonfav_1x2") or {"rec": 0, "hit": 0, "rate": None}
                    line = f"| 非热门局首选捕获（1X2） | {nf_af['rec']} | {nf_af['hit']} | {_fmt_rate_text(nf_af['rate'])} | {cells[4]} |"
                elif cells[0] == "亚盘让球":
                    line = f"| 亚盘让球 | {af['ah']['rec']} | {af['ah']['hit']:g} | {_fmt_rate_text(af['ah']['rate'])} | {cells[4]} |"
                elif cells[0] == "体彩让球":
                    sp_af = af.get("sporttery_hcap") or {"rec": 0, "hit": 0, "rate": None}
                    line = f"| 体彩让球 | {sp_af['rec']} | {sp_af['hit']} | {_fmt_rate_text(sp_af['rate'])} | {cells[4]} |"
                elif cells[0] == "体彩总进球":
                    sg_af = af.get("sporttery_goals") or {"rec": 0, "hit": 0, "rate": None}
                    line = f"| 体彩总进球 | {sg_af['rec']} | {sg_af['hit']} | {_fmt_rate_text(sg_af['rate'])} | {cells[4]} |"
                elif cells[0] == "大小球":
                    line = f"| 大小球 | {af['ou']['rec']} | {af['ou']['hit']:g} | {_fmt_rate_text(af['ou']['rate'])} | {cells[4]} |"
            elif section == "1.2" and len(cells) >= 4:
                clean_k = cells[0].replace("**", "")
                if clean_k == "总计":
                    pt = af["parlays_total"]
                    line = f"| **总计** | **{pt['rec']}** | **{pt['hit']}** | **{_fmt_rate_text(pt['rate'])}** |"
                elif clean_k in af["parlays_by_type"]:
                    pa = af["parlays_by_type"][clean_k]["after"]
                    line = f"| {clean_k} | {pa['rec']} | {pa['hit']} | {_fmt_rate_text(pa['rate'])} |"
            elif section == "1.2.1" and len(cells) >= 7:
                clean_k = cells[0].replace("**", "")
                tier_af = (af.get("parlay_tiers") or {}).get(clean_k)
                if tier_af is not None:
                    if clean_k == "新账合计":
                        line = (
                            f"| **新账合计** | **{tier_af['rec']}** | **{tier_af['hit']}** | "
                            f"**{_fmt_rate_text(tier_af['rate'])}** | **{tier_af['ret']:.2f}** | "
                            f"**{_fmt_signed_units_text(tier_af['net'])}** | **{_fmt_signed_pct_text(tier_af['roi'])}** |"
                        )
                    else:
                        line = (
                            f"| {clean_k} | {tier_af['rec']} | {tier_af['hit']} | "
                            f"{_fmt_rate_text(tier_af['rate'])} | {tier_af['ret']:.2f} | "
                            f"{_fmt_signed_units_text(tier_af['net'])} | {_fmt_signed_pct_text(tier_af['roi'])} |"
                        )
            elif section == "1.3" and len(cells) >= 4 and cells[0] in af["leagues"]:
                seen_leagues.add(cells[0])
                la = af["leagues"][cells[0]]["after"]
                line = f"| {cells[0]} | {la['rec']} | {la['hit']} | {_fmt_rate_text(la['rate'])} |"
            elif section == "1.4" and len(cells) >= 4:
                m_tag = re.search(r"`(Noise|Gap-1|Gap-2|Gap-3)`", cells[0])
                if m_tag:
                    tag = m_tag.group(1)
                    old_val = int(float(cells[2]))
                    line = f"| {cells[0]} | {cells[1]} | {old_val + res_deltas[tag]} | {cells[3]} |"
        out_lines.append(line)

    _atomic_write_text(path_04, "\n".join(out_lines) + "\n")


def run_render(
    repo_root: pathlib.Path,
    sales_date: str,
    diagnosis: Any,
    apply_write: bool = False,
    force_replace: bool = False,
    match_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Validate LLM diagnosis against anti-slop gate, render full markdown, and optionally apply atomic two-phase writeback."""
    scoped_ids = _normalize_match_ids(match_ids)
    if apply_write and scoped_ids is not None:
        return {
            "status": "error",
            "error_code": "SCOPED_APPLY_BLOCKED",
            "scoped_match_ids": scoped_ids,
            "message": "Partial --match-ids review cannot run with --apply (prevents overwriting full-day meta.md or double-counting 04 ledger). Run without --apply for targeted dry-run output, or omit --match-ids for full-day writeback.",
        }
    bundle = _compute_day_bundle(repo_root, sales_date, mask_scores=False, match_ids=scoped_ids)
    if bundle.get("status") != "ok":
        return bundle

    paper_matrix = load_paper_matrix(repo_root)
    violations = validate_diagnosis(bundle, diagnosis, paper_matrix)
    if violations:
        return {
            "status": "error",
            "error_code": "DIAGNOSIS_QUALITY_GATE_FAILED",
            "violation_count": len(violations),
            "violations": violations,
        }

    already_posted = bool(bundle["ledger_04_projection"].get("already_posted_in_meta"))
    if apply_write and already_posted and not force_replace:
        return {
            "status": "error",
            "error_code": "ALREADY_POSTED_IN_META",
            "message": f"data/{sales_date}/meta.md already has 统计写入：已入账. Pass --force-replace only when intentionally rewriting.",
        }

    meta_path = repo_root / "data" / sales_date / "meta.md"
    path_04 = repo_root / "skills" / "post-review" / "references" / "04-累计战绩与复盘总表.md"

    if not apply_write:
        md_preview, t8 = _build_post_review_markdown(bundle, diagnosis, paper_matrix, "待入账（dry-run）", "待投递确认")
        return {
            "status": "ok",
            "mode": "dry_run",
            "sales_date": sales_date,
            **({"scoped_match_ids": scoped_ids} if scoped_ids is not None else {}),
            "quality_gate": "PASSED",
            "meta_updated": False,
            "ledger_04_updated": False,
            "rendered_chars": len(md_preview),
            "table_8col": t8,
        }

    # Strict two-phase atomic writeback: meta(待入账) -> 04 -> meta(已入账)
    md_pending, _ = _build_post_review_markdown(bundle, diagnosis, paper_matrix, "待入账", "待投递确认")
    _write_meta_post_review(meta_path, md_pending)
    ledger_updated = False
    if path_04.is_file() and not already_posted:
        _update_ledger_04(path_04, bundle, diagnosis)
        ledger_updated = True
    md_final, t8 = _build_post_review_markdown(bundle, diagnosis, paper_matrix, "已入账", "已投递")
    _write_meta_post_review(meta_path, md_final)

    return {
        "status": "ok",
        "mode": "apply",
        "sales_date": sales_date,
        "quality_gate": "PASSED",
        "meta_updated": True,
        "ledger_04_updated": ledger_updated,
        "rendered_chars": len(md_final),
        "table_8col": t8,
    }


def _main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8-sig")
    parser = argparse.ArgumentParser(description="Deterministic post-review auditor, settler, and quality-gated renderer.")
    parser.add_argument("--sales-date", required=True, help="Sales date YYYY-MM-DD (e.g. 2026-11-26)")
    parser.add_argument("--phase", choices=("audit", "settle", "render"), required=True)
    parser.add_argument("--repo-root", default=".", help="Repository root containing data/ and skills/")
    parser.add_argument("--diagnosis-stdin", action="store_true", help="Read diagnosis JSON from stdin (required for --phase render)")
    parser.add_argument("--apply", action="store_true", help="With --phase render: execute two-phase atomic writeback to meta.md and 04")
    parser.add_argument("--force-replace", action="store_true", help="Allow rewriting meta.md when already_posted_in_meta=true (still skips 04 double-count)")
    parser.add_argument("--match-ids", default=None, help="Optional comma-separated match IDs for targeted post-review (e.g. 3008451,3008443)")
    args = parser.parse_args(argv)

    root = pathlib.Path(args.repo_root)
    match_ids = _normalize_match_ids([args.match_ids]) if args.match_ids else None
    if args.phase == "render":
        if not args.diagnosis_stdin:
            print(json.dumps({"status": "error", "error_code": "MISSING_DIAGNOSIS_STDIN", "message": "Pass --diagnosis-stdin and pipe diagnosis JSON on stdin."}, ensure_ascii=False))
            return 1
        raw_in = sys.stdin.read().lstrip("\ufeff")
        try:
            diag = json.loads(raw_in)
        except json.JSONDecodeError as exc:
            print(json.dumps({"status": "error", "error_code": "INVALID_DIAGNOSIS_JSON", "message": str(exc)}, ensure_ascii=False))
            return 1
        result = run_render(root, args.sales_date, diag, apply_write=args.apply, force_replace=args.force_replace, match_ids=match_ids)
    else:
        result = run_day(root, args.sales_date, args.phase, match_ids=match_ids)

    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0 if result.get("status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(_main())
