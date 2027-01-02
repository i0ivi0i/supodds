r"""Self-contained OKF v0.3 deterministic lifecycle maintainer for skills/deep-analysis/wiki/.

Implements the 7 CLI subcommands specified in KTD4:
1. `--sync-day YYYY-MM-DD`: update `local_bayesian_ledger` usage_count/last_modified + top-level
   `usage_window`, enforce strict anti-laundering gate (`obs_role in {"primary","residual"}`,
   `cutoff_time >= generated.at`, `HEALTHY`, post-edit adopted count `>= 3`, same-day adopted),
   never auto-write `human:`, leave 0-obs playbooks untouched, prepend `wiki/log.md`, validate.
2. `--backfill-from-ledger`: apply the exact same anti-laundering gate across full historical
   `data/bayesian_tracker.jsonl` to honestly backfill `playbooks/*.md`.
3. `--propose-delta --proposal-stdin`: validate proposal JSON against
   `evaluation/nineteen-papers-execution-matrix.md` and trigger evidence, create or fold a
   `status: draft` proposal card in `wiki/drafts/` (all custom keys `x-` prefixed), refresh
   `wiki/drafts/index.md`, prepend `wiki/log.md`, validate.
4. `--finalize-proposal <proposal_path> --blind-test-receipt <path> [--human-approver <id>]`:
   strictly validate receipt JSON (including `walkforward_gate_passed is True` and
   `delta_brier <= 0` / `delta_log_loss <= 0`), bump target `generated.at` (append `human:<id>`
   only when `--human-approver` is explicitly supplied, else let OKF §5.3 fall back to
   `unverified`), mark proposal `status: deprecated` + leading-slash `superseded_by`, refresh
   `drafts/index.md` and `log.md`, validate, and emit `graphify_sync_required: true`.
5. `--validate`: locate and run official OKF `validate.py --strict`; exit non-zero if missing.
6. `--status-summary`: run official OKF `scan.py --json` + anti-laundering ledger check and emit
   compact JSON (`draft_count`, `human_reviewed_auto_forged`, `playbooks_machine_confirmed`,
   `playbook_trust_by_path`).
7. `--audit-leaks`: strip DOIs/URLs/timestamps and scan `playbooks/` & `drafts/` `verified[].method`
   and metadata for 7-digit `matchId`, scorelines (`\d+:\d+`), or leaked team names.

Hard invariants:
- 100% self-contained using Python stdlib + PyYAML ONLY (NEVER imports `MCP/supodds-mcp`).
- Byte-preserving frontmatter atomic writer: parses ONLY the opening `--- ... ---` block,
  preserves markdown body byte-for-byte and preserves all unknown keys (including legacy `not:`).
- Every mutating command writes atomically via same-directory `os.replace`, runs `--validate`,
  and rolls back ALL modified/created files if validation fails.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    raise SystemExit(f"PyYAML is required for okf_lifecycle.py: {exc}") from exc


REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_WIKI_ROOT = REPO_ROOT / "skills" / "deep-analysis" / "wiki"
DEFAULT_LEDGER_PATH = REPO_ROOT / "data" / "bayesian_tracker.jsonl"
DEFAULT_DATA_ROOT = REPO_ROOT / "data"

BJ_TZ = timezone(timedelta(hours=8))
ADOPTED_ROLES = frozenset({"primary", "residual"})
MIN_POST_EDIT_ADOPTED = 3
STALE_RENEWAL_DAYS = 21
PROCESS_ACTOR = "process:post-review-okf-audit"
LOCAL_LEDGER_SOURCE_ID = "local_bayesian_ledger"
LOCAL_LEDGER_RESOURCE = "settled observations in data/bayesian_tracker.jsonl"
LOCAL_LEDGER_TITLE = "本地赛前契约卡与贝叶斯样本外台账"

# Bayesian evaluation constants (mirroring BayesianTrackerEngine math self-containedly)
LAMBDA_GRID: Tuple[float, ...] = (0.10, 0.20, 0.35, 0.50)
P_MIN: float = 0.02
P_MAX: float = 0.98
DEFAULT_PRIOR_STRENGTH: float = 4.0
DEFAULT_DECAY_GAMMA: float = 0.95

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_TS_RE = re.compile(
    r"(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2})(?::(\d{2}))?(?:\.\d+)?)?(Z|[+-]\d{2}:?\d{2})?"
)
_ENTITY_PATTERNS = (
    re.compile(r"^playbooks/[a-z0-9][a-z0-9-]*\.md$"),
    re.compile(r"^features/[a-z0-9][a-z0-9-]*\.md$"),
    re.compile(r"^H\d+$"),
    re.compile(r"^portfolio:[a-z0-9_]+$"),
)

_BAYESIAN_TRIGGERS = frozenset({
    "PROMOTE_RECOMMENDED",
    "STRONG_EVIDENCE",
    "DEPRECATE_RECOMMENDED",
    "DRIFT_ALERT",
})
_GAP_TRIGGERS = frozenset({"Gap-1", "Gap-2", "Gap-3", "GAP_RECURRENCE"})
_VALID_TRIGGERS = _BAYESIAN_TRIGGERS | _GAP_TRIGGERS

_URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)
_DOI_RE = re.compile(r"\b(?:doi:\s*)?10\.\d{4,9}/\S+", re.IGNORECASE)
_ARXIV_RE = re.compile(r"\barXiv:\s*\d{4}\.\d{4,5}(?:v\d+)?\b", re.IGNORECASE)
_ISO_DT_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}[Tt ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:[Zz]|[+-]\d{2}:?\d{2})?"
)
_MATCH_ID_RE = re.compile(r"(?<!\d)\d{7}(?!\d)")
_SCORELINE_RE = re.compile(r"(?<!\d)\d{1,2}:\d{1,2}(?!\d)")

# Patterns of generic tactical/hypothetical scoreline archetypes allowed ONLY in prose/not:
# (NEVER allowed in verified[].method or proposal x-* evidence fields).
_TACTICAL_SCORE_ALLOW_PATTERNS = (
    re.compile(r"\d{1,2}:\d{1,2}\s*/\s*\d{1,2}:\d{1,2}"),
    re.compile(r"0:0\s*闷平"),
    re.compile(r"唯一比分是\s*\d{1,2}:\d{1,2}"),
)

_FORGED_HUMAN_IDS = frozenset({
    "auto",
    "bot",
    "agent",
    "process",
    "system",
    "script",
    "llm",
    "codex",
    "antigravity",
    "claude",
    "gemini",
    "okf",
})
_FORGED_HUMAN_METHOD_MARKERS = (
    "非人工审核",
    "machine-confirmed",
    "process:post-review-okf-audit",
    "auto-audit",
    "自动签署",
)

# Curated football club names (never colliding with bookmaker/league/paper terms)
_CURATED_TEAM_NAMES: Tuple[str, ...] = (
    "皇家马德里",
    "皇马",
    "巴塞罗那",
    "巴萨",
    "马德里竞技",
    "马竞",
    "塞维利亚",
    "比利亚雷亚尔",
    "毕尔巴鄂",
    "皇家社会",
    "贝蒂斯",
    "瓦伦西亚",
    "马拉加",
    "莱万特",
    "桑坦德竞技",
    "曼彻斯特城",
    "曼城",
    "曼彻斯特联",
    "曼联",
    "阿森纳",
    "利物浦",
    "切尔西",
    "托特纳姆",
    "热刺",
    "纽卡斯尔",
    "阿斯顿维拉",
    "埃弗顿",
    "西汉姆",
    "诺丁汉森林",
    "布莱顿",
    "狼队",
    "水晶宫",
    "富勒姆",
    "布伦特福德",
    "伯恩茅斯",
    "拜仁慕尼黑",
    "拜仁",
    "多特蒙德",
    "勒沃库森",
    "莱比锡红牛",
    "法兰克福",
    "斯图加特",
    "云达不莱梅",
    "不莱梅",
    "门兴格拉德巴赫",
    "门兴",
    "沃尔夫斯堡",
    "弗赖堡",
    "埃尔沃斯贝格",
    "国际米兰",
    "国米",
    "AC米兰",
    "尤文图斯",
    "尤文",
    "那不勒斯",
    "亚特兰大",
    "拉齐奥",
    "佛罗伦萨",
    "博洛尼亚",
    "威尼斯",
    "萨索洛",
    "卡利亚里",
    "都灵",
    "乌迪内斯",
    "帕尔马",
    "巴黎圣日耳曼",
    "大巴黎",
    "马赛",
    "里昂",
    "摩纳哥",
    "里尔",
    "尼斯",
    "雷恩",
    "罗德兹",
    "兰斯",
    "阿贾克斯",
    "埃因霍温",
    "费耶诺德",
    "本菲卡",
    "波尔图",
    "里斯本竞技",
    "葡萄牙体育",
    "布拉加",
    "艾华卡",
    "摩里伦斯",
    "迈阿密国际",
    "哥伦布机员",
    "Real Madrid",
    "Barcelona",
    "Atletico Madrid",
    "Manchester City",
    "Manchester United",
    "Arsenal",
    "Liverpool",
    "Chelsea",
    "Tottenham",
    "Newcastle United",
    "Aston Villa",
    "Bayern Munich",
    "Borussia Dortmund",
    "Bayer Leverkusen",
    "Inter Milan",
    "AC Milan",
    "Juventus",
    "Napoli",
    "Fiorentina",
    "Sevilla",
    "Paris Saint-Germain",
)

# Generic country / region names excluded from dynamic schedule extraction to avoid
# false positives against prose terms such as "中国体彩" or "德国甲级联赛".
_GENERIC_REGION_STOPWORDS = frozenset({
    "中国",
    "德国",
    "法国",
    "英国",
    "英格兰",
    "西班牙",
    "意大利",
    "葡萄牙",
    "荷兰",
    "巴西",
    "阿根廷",
    "美国",
    "日本",
    "韩国",
    "欧洲",
    "亚洲",
    "美洲",
    "非洲",
    "澳大利亚",
    "比利时",
    "瑞士",
    "奥地利",
    "波兰",
    "丹麦",
    "瑞典",
    "挪威",
    "克罗地亚",
    "塞尔维亚",
    "土耳其",
    "乌克兰",
    "苏格兰",
    "威尔士",
    "爱尔兰",
    "罗马",
    "巴黎",
    "皇冠",
    "平博",
    "澳彩",
    "立博",
    "必发",
    "体彩",
    "马会",
})


class _TimestampPreservingLoader(yaml.SafeLoader):
    """SafeLoader keeping RFC 3339 timestamps as strings and rejecting duplicate keys."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> Dict[Any, Any]:
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in seen:
                raise ValueError(f"Duplicate YAML frontmatter key: {key!r}")
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


_TimestampPreservingLoader.yaml_implicit_resolvers = {
    ch: [(tag, rx) for tag, rx in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for ch, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


class LifecycleError(Exception):
    """Structured domain error returned cleanly as JSON with non-zero exit code."""

    def __init__(self, code: str, message: str, details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}


# ---------------------------------------------------------------------------
# Basic utilities & timestamps
# ---------------------------------------------------------------------------


def _clean_str(val: Any) -> str:
    return "" if val is None else str(val).strip()


def _is_truthy(val: Any) -> bool:
    if val is True:
        return True
    if isinstance(val, str) and val.strip().lower() in ("true", "1", "yes"):
        return True
    return False


def _is_strict_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val))


def parse_timestamp(value: Any) -> Optional[datetime]:
    """Parse ISO-8601 / RFC 3339 timestamp; missing tz defaults to UTC+08:00; returns UTC datetime."""
    if not value or not isinstance(value, str):
        return None
    text = value.strip()
    if _DATE_RE.match(text):
        try:
            return datetime.fromisoformat(text + "T00:00:00+00:00")
        except ValueError:
            return None
    match = _TS_RE.search(text)
    if not match:
        return None
    date_part, hm_part, sec_part, tz_part = match.groups()
    hm_part = hm_part or "00:00"
    sec_part = sec_part or "00"
    try:
        base = datetime.strptime(f"{date_part} {hm_part}:{sec_part}", "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None
    if not tz_part:
        tz = BJ_TZ
    elif tz_part.upper() == "Z":
        tz = timezone.utc
    else:
        t = tz_part.replace(":", "")
        sign = 1 if t[0] == "+" else -1
        hrs = int(t[1:3])
        mins = int(t[3:5]) if len(t) >= 5 else 0
        try:
            tz = timezone(timedelta(hours=sign * hrs, minutes=sign * mins))
        except ValueError:
            return None
    return base.replace(tzinfo=tz).astimezone(timezone.utc)


def format_utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def resolve_as_of(as_of: Optional[str]) -> datetime:
    if as_of is None:
        return datetime.now(timezone.utc).replace(microsecond=0)
    parsed = parse_timestamp(as_of)
    if parsed is None:
        raise LifecycleError("INVALID_AS_OF", f"Invalid --as-of timestamp: {as_of!r}")
    return parsed


def normalize_entity_id(raw: Any) -> Optional[str]:
    if not isinstance(raw, str):
        return None
    s = re.split(r"[#\s§]", raw.strip(), maxsplit=1)[0].replace("\\", "/").lstrip("./")
    for prefix in ("skills/deep-analysis/wiki/", "deep-analysis/wiki/", "wiki/"):
        if s.startswith(prefix):
            s = s[len(prefix):]
            break
    if s.startswith("/"):
        s = s.lstrip("/")
    m_draft = re.match(r"^drafts/(H\d+)\.md$", s)
    if m_draft:
        return m_draft.group(1)
    s = re.sub(r"^(playbooks|features)/\d{2}-", r"\1/", s)
    if re.match(r"^(playbooks|features)/[a-z0-9][a-z0-9-]*$", s):
        s = f"{s}.md"
    for pat in _ENTITY_PATTERNS:
        if pat.match(s):
            return s
    return None


def normalize_wiki_relpath(raw: str) -> str:
    s = _clean_str(raw).replace("\\", "/")
    for prefix in ("skills/deep-analysis/wiki/", "deep-analysis/wiki/", "wiki/"):
        if s.startswith(prefix):
            s = s[len(prefix):]
            break
    while s.startswith("./"):
        s = s[2:]
    return s.lstrip("/")


# ---------------------------------------------------------------------------
# Byte-preserving frontmatter parser, atomic writer & transaction rollback
# ---------------------------------------------------------------------------


def split_frontmatter_exact(raw_bytes: bytes) -> Tuple[Dict[str, Any], bytes, str, bool]:
    """Split an OKF markdown file preserving exact body bytes and line-ending style.

    Returns `(meta_dict, body_bytes, newline_str, has_bom)`.
    Raises `LifecycleError` if the opening `--- ... ---` block is absent or invalid.
    """
    has_bom = raw_bytes.startswith(b"\xef\xbb\xbf")
    payload = raw_bytes[3:] if has_bom else raw_bytes
    text = payload.decode("utf-8")

    # Find first line preserving its exact line terminator
    first_nl = text.find("\n")
    if first_nl == -1:
        raise LifecycleError("MISSING_FRONTMATTER", "File has no closing frontmatter delimiter.")
    first_line = text[:first_nl]
    if first_line.endswith("\r"):
        nl = "\r\n"
        first_clean = first_line[:-1]
    else:
        nl = "\n"
        first_clean = first_line
    if first_clean != "---":
        raise LifecycleError("MISSING_FRONTMATTER", "File does not begin with '---' frontmatter.")

    pos = first_nl + 1
    closing_start: Optional[int] = None
    body_start_char: Optional[int] = None
    text_len = len(text)
    while pos <= text_len:
        next_nl = text.find("\n", pos)
        if next_nl == -1:
            line_raw = text[pos:]
            line_clean = line_raw[:-1] if line_raw.endswith("\r") else line_raw
            if line_clean == "---":
                closing_start = pos
                body_start_char = text_len
            break
        line_raw = text[pos:next_nl]
        line_clean = line_raw[:-1] if line_raw.endswith("\r") else line_raw
        if line_clean == "---":
            closing_start = pos
            body_start_char = next_nl + 1
            break
        pos = next_nl + 1

    if closing_start is None or body_start_char is None:
        raise LifecycleError("UNCLOSED_FRONTMATTER", "Frontmatter closing '---' line is missing.")

    fm_text = text[first_nl + 1 : closing_start]
    body_bytes = text[body_start_char:].encode("utf-8")

    try:
        meta = yaml.load(fm_text, Loader=_TimestampPreservingLoader)
    except Exception as exc:
        raise LifecycleError("INVALID_FRONTMATTER_YAML", f"Failed to parse frontmatter YAML: {exc}") from exc

    if meta is None:
        meta = {}
    if not isinstance(meta, dict):
        raise LifecycleError("INVALID_FRONTMATTER_TYPE", "Frontmatter must be a YAML mapping.")
    return meta, body_bytes, nl, has_bom


def dump_frontmatter_exact(
    meta: Dict[str, Any],
    body_bytes: bytes,
    nl: str = "\n",
    has_bom: bool = False,
) -> bytes:
    """Serialize frontmatter dict via PyYAML and splice exact untouched `body_bytes`."""
    dumped = yaml.safe_dump(
        meta,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=1000,
    )
    if nl != "\n":
        dumped = dumped.replace("\r\n", "\n").replace("\n", nl)
    if dumped and not dumped.endswith(nl):
        dumped += nl
    header = f"---{nl}{dumped}---{nl}".encode("utf-8")
    prefix = b"\xef\xbb\xbf" if has_bom else b""
    return prefix + header + body_bytes


def atomic_write_bytes(path: Path, data: bytes) -> None:
    """Write bytes atomically in the same directory via `os.replace`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".okf_lc_", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


class BundleTransaction:
    """Tracks all modified/created files in a command and rolls back cleanly on validation error."""

    def __init__(self) -> None:
        self._backups: Dict[Path, Optional[bytes]] = {}
        self._created_dirs: List[Path] = []

    def stage_write(self, path: Path, new_bytes: bytes) -> None:
        resolved = path.resolve()
        if resolved not in self._backups:
            if resolved.exists():
                self._backups[resolved] = resolved.read_bytes()
            else:
                self._backups[resolved] = None
                parent = resolved.parent
                if not parent.exists():
                    self._created_dirs.append(parent)
        atomic_write_bytes(resolved, new_bytes)

    def rollback(self) -> None:
        for path, old_bytes in reversed(list(self._backups.items())):
            try:
                if old_bytes is None:
                    if path.exists():
                        path.unlink()
                else:
                    atomic_write_bytes(path, old_bytes)
            except OSError:
                pass
        for d in reversed(self._created_dirs):
            try:
                if d.exists() and not any(d.iterdir()):
                    d.rmdir()
            except OSError:
                pass


# ---------------------------------------------------------------------------
# Self-contained Bayesian health math (parity with BayesianTrackerEngine)
# ---------------------------------------------------------------------------


def _clamp_prob(p: float) -> float:
    return max(P_MIN, min(P_MAX, float(p)))


def _betacf(a: float, b: float, x: float) -> float:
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


def _regularized_incomplete_beta(x: float, a: float, b: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    log_beta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    bt = math.exp(log_beta + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return max(0.0, min(1.0, bt * _betacf(a, b, x) / a))
    return max(0.0, min(1.0, 1.0 - bt * _betacf(b, a, 1.0 - x) / b))


def _row_sort_key(row: Dict[str, Any]) -> Tuple[str, str, str, str]:
    dt = parse_timestamp(row.get("kickoff_at"))
    ko_iso = format_utc(dt) if dt else "9999-99-99T99:99:99Z"
    return (
        _clean_str(row.get("sales_date")),
        ko_iso,
        _clean_str(row.get("match_id")),
        _clean_str(row.get("entity_id")),
    )


def load_ledger_rows(ledger_path: Path) -> List[Dict[str, Any]]:
    if not ledger_path.is_file():
        return []
    rows: List[Dict[str, Any]] = []
    with open(ledger_path, "r", encoding="utf-8-sig") as fh:
        for line_no, raw in enumerate(fh, start=1):
            s = raw.strip()
            if not s:
                continue
            try:
                obj = json.loads(s)
            except json.JSONDecodeError as exc:
                raise LifecycleError(
                    "INVALID_LEDGER_JSONL",
                    f"Malformed JSONL at {ledger_path}:{line_no}: {exc}",
                ) from exc
            if isinstance(obj, dict) and not _is_truthy(obj.get("known_answer_replay")):
                rows.append(obj)
    return rows


def evaluate_entity_health(
    entity_id: str,
    rows: List[Dict[str, Any]],
    entity_type: str = "playbook",
) -> Dict[str, Any]:
    """Pure-stdlib market-anchored Beta + e-process + Page-CUSUM health evaluator."""
    sorted_rows = sorted(rows, key=_row_sort_key)
    n_obs = len(sorted_rows)
    if n_obs == 0:
        return {
            "entity_id": entity_id,
            "entity_type": entity_type,
            "n_obs": 0,
            "hits": 0,
            "e_pos": 1.0,
            "e_neg": 1.0,
            "cusum_drift_e": 1.0,
            "advisory_status": "COLLECTING" if entity_type == "draft" else "HEALTHY",
        }

    ys = [int(r["hit"]) for r in sorted_rows]
    p0s = [_clamp_prob(float(r["p_baseline"])) for r in sorted_rows]
    hits = sum(ys)
    mean_p0 = sum(p0s) / n_obs

    m0 = DEFAULT_PRIOR_STRENGTH
    a_full = m0 * mean_p0 + hits
    b_full = m0 * (1.0 - mean_p0) + (n_obs - hits)
    p_below = _regularized_incomplete_beta(mean_p0, a_full, b_full)
    p_beat = 1.0 - p_below

    pos_wealths = [1.0] * len(LAMBDA_GRID)
    neg_wealths = [1.0] * len(LAMBDA_GRID)
    cusum_wealths = [1.0] * len(LAMBDA_GRID)
    for y_t, p_t in zip(ys, p0s):
        for idx, lam in enumerate(LAMBDA_GRID):
            pos_wealths[idx] *= 1.0 + lam * (y_t - p_t) / p_t
            neg_factor = 1.0 - lam * (y_t - p_t) / (1.0 - p_t)
            neg_wealths[idx] *= neg_factor
            cusum_wealths[idx] = max(1.0, cusum_wealths[idx] * neg_factor)

    e_pos = sum(pos_wealths) / len(LAMBDA_GRID)
    e_neg = sum(neg_wealths) / len(LAMBDA_GRID)
    cusum_drift_e = sum(cusum_wealths) / len(LAMBDA_GRID)

    dec_n = dec_hits = dec_p0_sum = 0.0
    for idx, (y_t, p_t) in enumerate(zip(ys, p0s)):
        w = DEFAULT_DECAY_GAMMA ** (n_obs - 1 - idx)
        dec_n += w
        dec_hits += w * y_t
        dec_p0_sum += w * p_t
    dec_p0 = dec_p0_sum / dec_n
    a_dec = m0 * dec_p0 + dec_hits
    b_dec = m0 * (1.0 - dec_p0) + (dec_n - dec_hits)
    dec_p_below = _regularized_incomplete_beta(dec_p0, a_dec, b_dec)

    if entity_type == "draft":
        if n_obs >= 5 and p_beat >= 0.90 and e_pos >= 20.0:
            status = "STRONG_EVIDENCE"
        elif n_obs >= 5 and p_beat >= 0.90 and e_pos >= 5.0:
            status = "PROMOTE_RECOMMENDED"
        elif n_obs >= 5 and p_below >= 0.85 and e_neg >= 5.0:
            status = "DEPRECATE_RECOMMENDED"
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
        "entity_id": entity_id,
        "entity_type": entity_type,
        "n_obs": n_obs,
        "hits": hits,
        "e_pos": round(e_pos, 4),
        "e_neg": round(e_neg, 4),
        "cusum_drift_e": round(cusum_drift_e, 4),
        "dec_n": round(dec_n, 4),
        "dec_p_below": round(dec_p_below, 4),
        "advisory_status": status,
    }


def _group_ledger_by_entity(
    rows: List[Dict[str, Any]],
    *,
    max_sales_date: Optional[str] = None,
    max_cutoff_dt: Optional[datetime] = None,
) -> Dict[str, List[Dict[str, Any]]]:
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        sd = _clean_str(row.get("sales_date"))
        if max_sales_date is not None and sd and sd > max_sales_date:
            continue
        ct_dt = parse_timestamp(row.get("cutoff_time"))
        ko_dt = parse_timestamp(row.get("kickoff_at"))
        if ct_dt is None or ko_dt is None or ct_dt >= ko_dt:
            continue
        if max_cutoff_dt is not None and ct_dt > max_cutoff_dt:
            continue
        eid = normalize_entity_id(row.get("entity_id"))
        if not eid:
            continue
        grouped.setdefault(eid, []).append(row)
    return grouped


def _adopted_rows(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for r in rows:
        role = (_clean_str(r.get("observation_role")) or "primary").lower()
        if role in ADOPTED_ROLES:
            out.append(r)
    return out


def _post_edit_rows(rows: List[Dict[str, Any]], generated_at: Optional[datetime]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for r in rows:
        ct_dt = parse_timestamp(r.get("cutoff_time"))
        if ct_dt is None:
            continue
        if generated_at is None or ct_dt >= generated_at:
            out.append(r)
    return out


def _get_generated_at(meta: Dict[str, Any]) -> Optional[datetime]:
    gen = meta.get("generated")
    if isinstance(gen, dict) and gen.get("at"):
        return parse_timestamp(str(gen["at"]))
    if meta.get("timestamp"):
        return parse_timestamp(str(meta["timestamp"]))
    return None


def _get_status(meta: Dict[str, Any]) -> str:
    raw = _clean_str(meta.get("status"))
    return raw if raw else "stable"


# ---------------------------------------------------------------------------
# Official OKF script discovery & execution (--validate / scan.py)
# ---------------------------------------------------------------------------


def find_official_okf_script(kind: str) -> Path:
    """Locate official OKF `validate.py` or `scan.py`. Raises `LifecycleError` if missing."""
    if kind == "validate":
        env_key = "OKF_VALIDATE_SCRIPT"
        rel_candidates = (
            Path(".gemini") / "config" / "plugins" / "okf" / "skills" / "okf-generate" / "scripts" / "validate.py",
            Path(".agents") / "skills" / "okf-generate" / "scripts" / "validate.py",
            Path(".gemini") / "antigravity" / "skills" / "okf-generate" / "scripts" / "validate.py",
        )
    elif kind == "scan":
        env_key = "OKF_SCAN_SCRIPT"
        rel_candidates = (
            Path(".gemini") / "config" / "plugins" / "okf" / "skills" / "okf-consume" / "scripts" / "scan.py",
            Path(".agents") / "skills" / "okf-consume" / "scripts" / "scan.py",
            Path(".gemini") / "antigravity" / "skills" / "okf-consume" / "scripts" / "scan.py",
        )
    else:
        raise ValueError(f"Unknown OKF script kind: {kind}")

    if env_key in os.environ:
        env_val = os.environ[env_key].strip()
        p = Path(env_val) if env_val else Path("")
        if env_val and p.is_file():
            return p.resolve()
        raise LifecycleError(
            f"OKF_{kind.upper()}_SCRIPT_MISSING",
            f"Environment variable {env_key} points to missing script: {env_val!r}",
            {"env_var": env_key, "configured_path": env_val},
        )

    home = Path.home()
    checked: List[str] = []
    for rel in rel_candidates:
        cand = home / rel
        checked.append(str(cand))
        if cand.is_file():
            return cand.resolve()

    raise LifecycleError(
        f"OKF_{kind.upper()}_SCRIPT_MISSING",
        f"Official OKF {kind}.py script not found; set {env_key} or install the OKF plugin.",
        {"env_var": env_key, "checked_paths": checked},
    )


def run_official_validate(wiki_root: Path, as_of: Optional[datetime] = None) -> Dict[str, Any]:
    script = find_official_okf_script("validate")
    cmd = [sys.executable, str(script), str(wiki_root), "--strict", "--json"]
    if as_of is not None:
        cmd.extend(["--now", format_utc(as_of)])
    env = {**os.environ, "PYTHONUTF8": "1"}
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env)
    parsed: Dict[str, Any] = {}
    if proc.stdout.strip():
        try:
            parsed = json.loads(proc.stdout)
        except json.JSONDecodeError:
            parsed = {"raw_stdout": proc.stdout.strip()}
    return {
        "returncode": proc.returncode,
        "passed": proc.returncode == 0,
        "validator_script": str(script),
        "files_checked": parsed.get("files_checked"),
        "errors": parsed.get("errors"),
        "warnings": parsed.get("warnings"),
        "info": parsed.get("info"),
        "findings": [
            f for f in parsed.get("findings", []) if isinstance(f, dict) and f.get("level") in ("error", "warning")
        ],
        "stderr": proc.stderr.strip() if proc.stderr else "",
    }


def run_official_scan(wiki_root: Path, as_of: Optional[datetime] = None) -> Dict[str, Any]:
    script = find_official_okf_script("scan")
    cmd = [sys.executable, str(script), str(wiki_root), "--json"]
    if as_of is not None:
        cmd.extend(["--now", format_utc(as_of)])
    env = {**os.environ, "PYTHONUTF8": "1"}
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env)
    if proc.returncode != 0:
        raise LifecycleError(
            "OKF_SCAN_FAILED",
            f"Official scan.py exited with code {proc.returncode}: {proc.stderr.strip()}",
            {"scan_script": str(script), "returncode": proc.returncode},
        )
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise LifecycleError("OKF_SCAN_INVALID_JSON", f"scan.py returned invalid JSON: {exc}") from exc
    return data


# ---------------------------------------------------------------------------
# Shared frontmatter / log.md / drafts/index.md helpers
# ---------------------------------------------------------------------------


def _upsert_local_ledger_source(
    meta: Dict[str, Any],
    adopted: List[Dict[str, Any]],
) -> None:
    """Update OKF §5.1 descriptive `local_bayesian_ledger` source + top-level `usage_window`."""
    cutoffs = [parse_timestamp(r.get("cutoff_time")) for r in adopted]
    valid_cutoffs = [dt for dt in cutoffs if dt is not None]
    if not valid_cutoffs:
        return
    min_iso = format_utc(min(valid_cutoffs))
    max_iso = format_utc(max(valid_cutoffs))

    sources = meta.get("sources")
    if not isinstance(sources, list):
        sources = [] if sources is None else [sources]
        meta["sources"] = sources

    new_entry = {
        "id": LOCAL_LEDGER_SOURCE_ID,
        "resource": LOCAL_LEDGER_RESOURCE,
        "title": LOCAL_LEDGER_TITLE,
        "usage_count": len(adopted),
        "last_modified": max_iso,
    }
    replaced = False
    for idx, item in enumerate(sources):
        if isinstance(item, dict) and _clean_str(item.get("id")) == LOCAL_LEDGER_SOURCE_ID:
            sources[idx] = new_entry
            replaced = True
            break
    if not replaced:
        sources.append(new_entry)

    meta["usage_window"] = {"from": min_iso, "to": max_iso}


def _append_process_verification(
    meta: Dict[str, Any],
    *,
    as_of_dt: datetime,
    post_edit_count: int,
    total_adopted_count: int,
    mode_label: str,
) -> Tuple[bool, str]:
    """Append `process:post-review-okf-audit` verification & 21-day `stale_after`."""
    gen_at = _get_generated_at(meta)
    verify_dt = as_of_dt
    if gen_at is not None and verify_dt < gen_at:
        verify_dt = gen_at
    verify_iso = format_utc(verify_dt)
    stale_iso = format_utc(verify_dt + timedelta(days=STALE_RENEWAL_DAYS))
    method = (
        f"样本外采纳台账{mode_label}核对（改写后采纳样本 {post_edit_count} 场，"
        f"累计采纳 {total_adopted_count} 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）"
    )

    verified = meta.get("verified")
    if not isinstance(verified, list):
        verified = [] if verified is None else [verified]
        meta["verified"] = verified

    # Avoid exact duplicate verification if re-run with same timestamp & method
    for ev in verified:
        if (
            isinstance(ev, dict)
            and _clean_str(ev.get("by")) == PROCESS_ACTOR
            and _clean_str(ev.get("at")) == verify_iso
            and _clean_str(ev.get("method")) == method
        ):
            meta["stale_after"] = stale_iso
            return False, stale_iso

    verified.append({"by": PROCESS_ACTOR, "at": verify_iso, "method": method})
    meta["stale_after"] = stale_iso
    return True, stale_iso


def build_updated_log_bytes(log_path: Path, date_str: str, bullet_text: str) -> bytes:
    """Insert a bullet into `log.md` preserving newest-first `## YYYY-MM-DD` ordering (no frontmatter)."""
    if not _DATE_RE.match(date_str):
        raise LifecycleError("INVALID_LOG_DATE", f"Log date must be YYYY-MM-DD, got {date_str!r}")
    bullet_line = bullet_text.strip()
    if not bullet_line.startswith("- "):
        bullet_line = f"- {bullet_line}"

    if not log_path.is_file():
        return f"# OKF Log\n\n## {date_str}\n\n{bullet_line}\n".encode("utf-8")

    raw_bytes = log_path.read_bytes()
    has_bom = raw_bytes.startswith(b"\xef\xbb\xbf")
    text = (raw_bytes[3:] if has_bom else raw_bytes).decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    norm = text.replace("\r\n", "\n")
    lines = norm.split("\n")

    # Find all `## YYYY-MM-DD` headings
    headings: List[Tuple[int, str]] = []
    for idx, line in enumerate(lines):
        if line.startswith("## "):
            h_date = line[3:].strip()
            if _DATE_RE.match(h_date):
                headings.append((idx, h_date))

    # Case 1: matching date heading exists -> insert right after it (and optional blank line)
    for h_idx, h_date in headings:
        if h_date == date_str:
            insert_at = h_idx + 1
            if insert_at < len(lines) and lines[insert_at].strip() == "":
                insert_at += 1
            else:
                lines.insert(insert_at, "")
                insert_at += 1
            lines.insert(insert_at, bullet_line)
            out_text = "\n".join(lines)
            if not out_text.endswith("\n"):
                out_text += "\n"
            if nl != "\n":
                out_text = out_text.replace("\n", nl)
            return (b"\xef\xbb\xbf" if has_bom else b"") + out_text.encode("utf-8")

    # Case 2: insert a new `## YYYY-MM-DD` heading at the first spot where existing date < date_str
    insert_at = len(lines)
    for h_idx, h_date in headings:
        if date_str > h_date:
            insert_at = h_idx
            break

    if not headings:
        # Ensure clean title header
        if not any(line.startswith("# ") for line in lines):
            lines = ["# OKF Log", ""] + [line for line in lines if line.strip()]
            insert_at = len(lines)
        else:
            # Put after title and blank line
            insert_at = 1
            while insert_at < len(lines) and lines[insert_at].strip() == "":
                insert_at += 1

    block = [f"## {date_str}", "", bullet_line, ""]
    if insert_at > 0 and lines[insert_at - 1].strip() != "":
        block.insert(0, "")
    lines[insert_at:insert_at] = block
    out_text = "\n".join(lines)
    if not out_text.endswith("\n"):
        out_text += "\n"
    if nl != "\n":
        out_text = out_text.replace("\n", nl)
    return (b"\xef\xbb\xbf" if has_bom else b"") + out_text.encode("utf-8")


def build_drafts_index_bytes(drafts_dir: Path) -> bytes:
    """Render `wiki/drafts/index.md` with NO frontmatter (per OKF §8 / E004)."""
    active_items: List[Tuple[str, str, str]] = []
    archived_items: List[Tuple[str, str, str]] = []

    if drafts_dir.is_dir():
        for md in sorted(drafts_dir.glob("*.md")):
            if md.name == "index.md":
                continue
            try:
                meta, _, _, _ = split_frontmatter_exact(md.read_bytes())
            except LifecycleError:
                continue
            title = _clean_str(meta.get("title")) or md.stem
            status = _get_status(meta)
            desc = _clean_str(meta.get("description"))
            target = _clean_str(meta.get("x-target-concept"))
            sup = _clean_str(meta.get("superseded_by"))
            extra_parts: List[str] = []
            if target:
                extra_parts.append(f"目标：`{target}`")
            if sup and status == "deprecated":
                extra_parts.append(f"替代：`{sup}`")
            if desc:
                extra_parts.append(desc)
            detail = "；".join(extra_parts) if extra_parts else status
            entry = (md.name, title, detail)
            if status == "deprecated":
                archived_items.append(entry)
            else:
                active_items.append(entry)

    lines: List[str] = [
        "# 待验证草稿与修订提案池（OKF Drafts）",
        "",
        "本页是 [Wiki 总索引](../index.md) 的 OKF v0.3 `status: draft` 候选假设与修订提案入口（无 frontmatter，符合 OKF §8）。",
        "",
        "## 活跃草稿（`status: draft`）",
        "",
    ]
    if active_items:
        for fname, title, detail in active_items:
            lines.append(f"* [{title}]({fname}) - {detail}")
    else:
        lines.append("* （当前无活跃草稿）")

    if archived_items:
        lines.extend(["", "## 已收口 / 退役归档（`status: deprecated`）", ""])
        for fname, title, detail in archived_items:
            lines.append(f"* [{title}]({fname}) - {detail}")

    lines.append("")
    return "\n".join(lines).encode("utf-8")


def _commit_and_validate(tx: BundleTransaction, wiki_root: Path, as_of_dt: datetime) -> Dict[str, Any]:
    val = run_official_validate(wiki_root, as_of=as_of_dt)
    if not val["passed"]:
        tx.rollback()
        raise LifecycleError(
            "OKF_VALIDATION_FAILED",
            "Official OKF validate.py --strict failed; all changes rolled back.",
            {"rolled_back": True, "validation": val},
        )
    return val


# ---------------------------------------------------------------------------
# Subcommand 1 & 2: --sync-day and --backfill-from-ledger
# ---------------------------------------------------------------------------


def _run_ledger_sync(
    *,
    wiki_root: Path,
    ledger_path: Path,
    log_path: Path,
    as_of_dt: datetime,
    sync_day: Optional[str],
) -> Dict[str, Any]:
    """Shared deterministic anti-laundering sync engine for `--sync-day` and `--backfill-from-ledger`."""
    if sync_day is not None and not _DATE_RE.match(sync_day):
        raise LifecycleError("INVALID_SYNC_DAY", f"--sync-day must be YYYY-MM-DD, got {sync_day!r}")

    all_ledger_rows = load_ledger_rows(ledger_path)
    grouped = _group_ledger_by_entity(
        all_ledger_rows,
        max_sales_date=sync_day,
        max_cutoff_dt=None if sync_day is not None else as_of_dt,
    )

    playbooks_dir = wiki_root / "playbooks"
    if not playbooks_dir.is_dir():
        raise LifecycleError("PLAYBOOKS_DIR_MISSING", f"Missing playbooks directory: {playbooks_dir}")

    tx = BundleTransaction()
    verified_paths: List[str] = []
    usage_only_paths: List[str] = []
    untouched_paths: List[str] = []
    ineligible_reasons: Dict[str, str] = {}
    nonfav_hit_profile: Dict[str, str] = {}

    for pb_path in sorted(playbooks_dir.glob("*.md")):
        if pb_path.name == "index.md":
            continue
        rel = f"playbooks/{pb_path.name}"
        raw_bytes = pb_path.read_bytes()
        meta, body_bytes, nl, has_bom = split_frontmatter_exact(raw_bytes)
        if _get_status(meta) != "stable":
            untouched_paths.append(rel)
            ineligible_reasons[rel] = f"status={_get_status(meta)}"
            continue

        entity_rows = grouped.get(rel, [])
        adopted = _adopted_rows(entity_rows)
        if not adopted:
            # AE5: 0-obs playbooks are strictly untouched.
            untouched_paths.append(rel)
            ineligible_reasons[rel] = "zero_adopted_observations"
            continue

        same_day_adopted = [r for r in adopted if _clean_str(r.get("sales_date")) == sync_day] if sync_day else adopted
        if sync_day is not None and not same_day_adopted:
            untouched_paths.append(rel)
            ineligible_reasons[rel] = "no_same_day_adopted_observations"
            continue

        gen_at = _get_generated_at(meta)
        post_edit_adopted = _post_edit_rows(adopted, gen_at)
        same_day_post_edit = _post_edit_rows(same_day_adopted, gen_at)
        health = evaluate_entity_health(rel, entity_rows, entity_type="playbook")
        health_status = health["advisory_status"]

        # Always refresh honest OKF §5.1 usage_count & usage_window for playbooks with adopted obs
        _upsert_local_ledger_source(meta, adopted)

        total_hits = sum(1 for r in adopted if r.get("hit") == 1)
        nf_hits = 0
        for r in adopted:
            if r.get("hit") != 1:
                continue
            oc = _clean_str(r.get("outcome"))
            mt1 = _clean_str(r.get("market_top1"))
            if not mt1 and isinstance(r.get("market_probs"), list) and len(r["market_probs"]) == 3:
                mp = r["market_probs"]
                mx = max(mp)
                if mp.count(mx) == 1:
                    mt1 = ("H", "D", "A")[mp.index(mx)]
            if oc in ("H", "D", "A") and mt1 in ("H", "D", "A") and oc != mt1:
                nf_hits += 1
        nonfav_hit_profile[rel] = f"{nf_hits}/{total_hits}"

        eligible = (
            health_status == "HEALTHY"
            and len(post_edit_adopted) >= MIN_POST_EDIT_ADOPTED
            and (sync_day is None or len(same_day_post_edit) >= 1)
        )

        if eligible:
            _append_process_verification(
                meta,
                as_of_dt=as_of_dt,
                post_edit_count=len(post_edit_adopted),
                total_adopted_count=len(adopted),
                mode_label="赛后同步" if sync_day else "历史回填",
            )
            verified_paths.append(rel)
        else:
            reasons: List[str] = []
            if health_status != "HEALTHY":
                reasons.append(f"health={health_status}")
            if len(post_edit_adopted) < MIN_POST_EDIT_ADOPTED:
                reasons.append(f"post_edit_adopted={len(post_edit_adopted)}<{MIN_POST_EDIT_ADOPTED}")
            if sync_day is not None and len(same_day_post_edit) < 1:
                reasons.append("no_same_day_post_edit_adopted")
            ineligible_reasons[rel] = ";".join(reasons)
            usage_only_paths.append(rel)

        updated_bytes = dump_frontmatter_exact(meta, body_bytes, nl=nl, has_bom=has_bom)
        if updated_bytes != raw_bytes:
            tx.stage_write(pb_path, updated_bytes)

    # Prepend reverse-chronological log entry
    log_date = as_of_dt.strftime("%Y-%m-%d")
    if sync_day:
        title_tag = f"OKF 生命周期同步（`sync-day {sync_day}`）"
    else:
        title_tag = "OKF 历史台账抗洗白诚实回填（`backfill-from-ledger`）"

    ver_desc = (
        "、".join(f"`{p}`(抓冷{nonfav_hit_profile.get(p, '0/0')})" for p in verified_paths)
        if verified_paths
        else "无"
    )
    usage_desc = (
        "、".join(f"`{p}`({ineligible_reasons.get(p, '')})" for p in usage_only_paths)
        if usage_only_paths
        else "无"
    )
    bullet = (
        f"- **{title_tag}**：刷新台账使用计量并执行抗洗白门禁——"
        f"升格/续期 `machine-confirmed`（`{len(verified_paths)}` 张：{ver_desc}）；"
        f"仅刷计量不洗白信任（`{len(usage_only_paths)}` 张：{usage_desc}）；"
        f"0 观测或无关战法原样保留（`{len(untouched_paths)}` 张）；严禁自动写 `human:`。"
    )
    tx.stage_write(log_path, build_updated_log_bytes(log_path, log_date, bullet))

    val = _commit_and_validate(tx, wiki_root, as_of_dt)
    return {
        "status": "ok",
        "command": "sync-day" if sync_day else "backfill-from-ledger",
        "sync_day": sync_day,
        "as_of": format_utc(as_of_dt),
        "verified_playbooks": verified_paths,
        "usage_only_playbooks": usage_only_paths,
        "untouched_playbooks": untouched_paths,
        "ineligible_reasons": ineligible_reasons,
        "nonfav_hit_profile": nonfav_hit_profile,
        "validation_passed": val["passed"],
        "files_checked": val["files_checked"],
    }


# ---------------------------------------------------------------------------
# Subcommand 3: --propose-delta --proposal-stdin
# ---------------------------------------------------------------------------


def _load_paper_matrix_sources(wiki_root: Path) -> Dict[str, Dict[str, str]]:
    matrix_path = wiki_root / "evaluation" / "nineteen-papers-execution-matrix.md"
    if not matrix_path.is_file():
        raise LifecycleError(
            "PAPER_MATRIX_MISSING",
            f"Paper execution matrix not found at {matrix_path}",
        )
    meta, body_bytes, _, _ = split_frontmatter_exact(matrix_path.read_bytes())
    sources_map: Dict[str, Dict[str, str]] = {}
    for entry in meta.get("sources") or []:
        if isinstance(entry, dict) and entry.get("id") and entry.get("resource"):
            sid = _clean_str(entry["id"])
            sources_map[sid] = {
                "id": sid,
                "resource": _clean_str(entry["resource"]),
                "title": _clean_str(entry.get("title")) or sid,
            }
    # Also scan body table backticks for any alias paper IDs
    body_text = body_bytes.decode("utf-8", errors="replace")
    for m in re.finditer(r"^\|\s*\d+\s*\|\s*`([a-z0-9_]+)`\s*\|", body_text, re.MULTILINE):
        sid = m.group(1)
        if sid not in sources_map:
            sources_map[sid] = {
                "id": sid,
                "resource": "evaluation/nineteen-papers-execution-matrix.md",
                "title": sid,
            }
    return sources_map


def _sanitize_slug(raw: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", raw.strip().lower()).strip("-")
    if not slug:
        # Fallback deterministic short hash if purely non-ASCII
        import hashlib

        slug = "mech-" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:8]
    return slug[:64]


def _verify_proposal_trigger(
    proposal: Dict[str, Any],
    *,
    ledger_path: Path,
    data_root: Path,
    target_rel: str,
) -> Dict[str, Any]:
    trigger_type = _clean_str(proposal.get("trigger_type"))
    if trigger_type not in _VALID_TRIGGERS:
        raise LifecycleError(
            "INVALID_TRIGGER_TYPE",
            f"Unsupported trigger_type {trigger_type!r}; allowed: {sorted(_VALID_TRIGGERS)}",
        )

    if trigger_type in _BAYESIAN_TRIGGERS:
        source_eid = normalize_entity_id(proposal.get("source_entity_id") or target_rel)
        if not source_eid:
            raise LifecycleError("INVALID_SOURCE_ENTITY", f"Cannot normalize entity for trigger check: {target_rel!r}")
        rows = load_ledger_rows(ledger_path)
        grouped = _group_ledger_by_entity(rows)
        entity_rows = grouped.get(source_eid, [])
        entity_type = "draft" if source_eid.startswith("H") else "playbook"
        health = evaluate_entity_health(source_eid, entity_rows, entity_type=entity_type)
        actual = health["advisory_status"]
        acceptable = {trigger_type}
        if trigger_type == "PROMOTE_RECOMMENDED":
            acceptable.add("STRONG_EVIDENCE")
        if actual not in acceptable:
            raise LifecycleError(
                "TRIGGER_EVIDENCE_NOT_MET",
                f"Ledger status for {source_eid!r} is {actual!r}, does not satisfy trigger {trigger_type!r}.",
                {"entity_id": source_eid, "actual_status": actual, "expected_trigger": trigger_type},
            )
        return {"mode": "bayesian_ledger", "entity_id": source_eid, "advisory_status": actual, "n_obs": health["n_obs"]}

    # Cross-day Gap trigger: requires >= 3 distinct valid sales dates with evidence in meta.md / journal.md
    raw_dates = proposal.get("gap_evidence_dates")
    if not isinstance(raw_dates, list):
        raise LifecycleError("TRIGGER_EVIDENCE_NOT_MET", "gap_evidence_dates must be a list of YYYY-MM-DD dates.")
    distinct_dates = sorted({d.strip() for d in raw_dates if isinstance(d, str) and _DATE_RE.match(d.strip())})
    if len(distinct_dates) < 3:
        raise LifecycleError(
            "TRIGGER_EVIDENCE_NOT_MET",
            f"Gap trigger {trigger_type!r} requires >= 3 distinct YYYY-MM-DD dates; got {len(distinct_dates)}.",
            {"gap_evidence_dates": distinct_dates},
        )
    gap_pat = re.compile(r"\bGap-[123]\b") if trigger_type == "GAP_RECURRENCE" else re.compile(rf"\b{re.escape(trigger_type)}\b")
    verified_dates: List[str] = []
    missing_dates: List[str] = []
    for d in distinct_dates:
        day_dir = data_root / d
        candidates = [day_dir / "meta.md", day_dir / "journal.md"]
        found = False
        for cand in candidates:
            if cand.is_file():
                text = cand.read_text(encoding="utf-8-sig", errors="replace")
                if gap_pat.search(text):
                    found = True
                    break
        if found:
            verified_dates.append(d)
        else:
            missing_dates.append(d)

    if len(verified_dates) < 3:
        raise LifecycleError(
            "TRIGGER_EVIDENCE_NOT_MET",
            f"Verified cross-day {trigger_type} evidence in meta.md is {len(verified_dates)} < 3.",
            {"verified_dates": verified_dates, "missing_dates": missing_dates},
        )
    return {"mode": "cross_day_gap", "verified_dates": verified_dates}


def run_propose_delta(
    *,
    wiki_root: Path,
    ledger_path: Path,
    log_path: Path,
    data_root: Path,
    as_of_dt: datetime,
    proposal_raw: str,
) -> Dict[str, Any]:
    try:
        proposal = json.loads(proposal_raw)
    except json.JSONDecodeError as exc:
        raise LifecycleError("INVALID_PROPOSAL_JSON", f"Failed to parse proposal JSON from stdin: {exc}") from exc
    if not isinstance(proposal, dict):
        raise LifecycleError("INVALID_PROPOSAL_JSON", "Proposal stdin payload must be a JSON object.")

    required_keys = (
        "target_concept",
        "mechanism_key",
        "trigger_type",
        "paper_source_ids",
        "proposed_diff_summary",
        "rationale",
        "affected_section",
        "gap_evidence_dates",
    )
    missing_keys = [k for k in required_keys if k not in proposal]
    if missing_keys:
        raise LifecycleError("MISSING_PROPOSAL_FIELDS", f"Missing required proposal fields: {missing_keys}")

    target_rel = normalize_wiki_relpath(str(proposal["target_concept"]))
    target_path = (wiki_root / target_rel).resolve()
    if not target_path.is_file():
        raise LifecycleError("TARGET_CONCEPT_NOT_FOUND", f"Target concept not found: {target_rel!r}")

    mechanism_key = _clean_str(proposal["mechanism_key"])
    diff_summary = _clean_str(proposal["proposed_diff_summary"])
    rationale = _clean_str(proposal["rationale"])
    affected_section = _clean_str(proposal["affected_section"])
    if not all([mechanism_key, diff_summary, rationale, affected_section]):
        raise LifecycleError(
            "EMPTY_PROPOSAL_FIELDS",
            "mechanism_key, proposed_diff_summary, rationale, and affected_section must be non-empty.",
        )

    # Check H2 leak discipline on proposal text fields
    team_names = _collect_known_team_names(data_root)
    for field_name, val in (
        ("mechanism_key", mechanism_key),
        ("proposed_diff_summary", diff_summary),
        ("rationale", rationale),
        ("affected_section", affected_section),
    ):
        leaks = _scan_text_for_leaks(val, strict_scores=True, team_names=team_names)
        if leaks:
            raise LifecycleError(
                "PROPOSAL_LEAK_DETECTED",
                f"Proposal field {field_name!r} violates H2 anti-leak rule: {leaks}",
                {"field": field_name, "leaks": leaks},
            )

    # Verify paper_source_ids against nineteen-papers-execution-matrix.md
    paper_ids = proposal.get("paper_source_ids")
    if not isinstance(paper_ids, list) or not paper_ids or not all(isinstance(x, str) and x.strip() for x in paper_ids):
        raise LifecycleError("INVALID_PAPER_SOURCE_IDS", "paper_source_ids must be a non-empty list of strings.")
    paper_ids = [x.strip() for x in paper_ids]
    matrix_sources = _load_paper_matrix_sources(wiki_root)
    unknown_papers = [pid for pid in paper_ids if pid not in matrix_sources]
    if unknown_papers:
        raise LifecycleError(
            "INVALID_PAPER_SOURCE_IDS",
            f"Unknown paper_source_ids not in nineteen-papers-execution-matrix.md: {unknown_papers}",
            {"unknown_paper_source_ids": unknown_papers},
        )

    # Verify trigger evidence holds
    trigger_receipt = _verify_proposal_trigger(
        proposal,
        ledger_path=ledger_path,
        data_root=data_root,
        target_rel=target_rel,
    )

    gap_dates = sorted({
        d.strip()
        for d in (proposal.get("gap_evidence_dates") or [])
        if isinstance(d, str) and _DATE_RE.match(d.strip())
    })
    trigger_type = _clean_str(proposal["trigger_type"])
    as_of_iso = format_utc(as_of_dt)
    stale_iso = format_utc(as_of_dt + timedelta(days=STALE_RENEWAL_DAYS))
    target_slug = Path(target_rel).stem
    drafts_dir = wiki_root / "drafts"

    # Search for existing active draft matching (x-target-concept, x-mechanism-key) for folding
    fold_target: Optional[Path] = None
    if drafts_dir.is_dir():
        for cand in sorted(drafts_dir.glob("*.md")):
            if cand.name == "index.md":
                continue
            try:
                c_meta, _, _, _ = split_frontmatter_exact(cand.read_bytes())
            except LifecycleError:
                continue
            if _get_status(c_meta) != "draft":
                continue
            c_target = normalize_wiki_relpath(_clean_str(c_meta.get("x-target-concept")))
            c_mech = _clean_str(c_meta.get("x-mechanism-key"))
            if c_target == target_rel and c_mech == mechanism_key:
                fold_target = cand
                break

    tx = BundleTransaction()
    if fold_target is not None:
        raw_bytes = fold_target.read_bytes()
        meta, body_bytes, nl, has_bom = split_frontmatter_exact(raw_bytes)
        existing_sources = meta.get("sources") if isinstance(meta.get("sources"), list) else []
        existing_sids = {_clean_str(s.get("id")) for s in existing_sources if isinstance(s, dict)}
        new_footnotes: List[str] = []
        for pid in paper_ids:
            if pid not in existing_sids:
                src_obj = matrix_sources[pid]
                existing_sources.append({
                    "id": src_obj["id"],
                    "resource": src_obj["resource"],
                    "title": src_obj["title"],
                })
                existing_sids.add(pid)
                new_footnotes.append(f"[^{pid}]: {src_obj['title']}")
        meta["sources"] = existing_sources
        meta["description"] = diff_summary
        meta["stale_after"] = stale_iso
        meta["generated"] = {"by": PROCESS_ACTOR, "at": as_of_iso}

        old_dates = meta.get("x-gap-evidence-dates") if isinstance(meta.get("x-gap-evidence-dates"), list) else []
        meta["x-gap-evidence-dates"] = sorted({str(d) for d in old_dates} | set(gap_dates))
        meta["x-fold-count"] = int(meta.get("x-fold-count") or 1) + 1
        meta["x-trigger-type"] = trigger_type
        meta["x-affected-section"] = affected_section

        fold_note = (
            f"\n\n## 同源归并记录（{as_of_dt.strftime('%Y-%m-%d')} · Fold #{meta['x-fold-count']}）\n\n"
            f"- **触发类型**：`{trigger_type}`\n"
            f"- **涉及章节**：{affected_section}\n"
            f"- **增量摘要**：{diff_summary}\n"
            f"- **归并依据**：{rationale} "
            + "".join(f"[^{pid}]" for pid in paper_ids)
            + "\n"
        )
        if new_footnotes:
            fold_note += "\n" + "\n".join(new_footnotes) + "\n"
        new_body = body_bytes + fold_note.encode("utf-8")
        tx.stage_write(fold_target, dump_frontmatter_exact(meta, new_body, nl=nl, has_bom=has_bom))
        proposal_path = fold_target
        action = "folded"
    else:
        mech_slug = _sanitize_slug(mechanism_key)
        filename = f"proposal-{target_slug}-{mech_slug}.md"
        proposal_path = drafts_dir / filename
        sources_list = [
            {
                "id": matrix_sources[pid]["id"],
                "resource": matrix_sources[pid]["resource"],
                "title": matrix_sources[pid]["title"],
            }
            for pid in dict.fromkeys(paper_ids)
        ]
        meta = {
            "type": "Playbook",
            "title": f"修订提案：{target_slug} · {mechanism_key}",
            "description": diff_summary,
            "tags": ["okf-proposal", target_slug, mech_slug],
            "status": "draft",
            "stale_after": stale_iso,
            "generated": {"by": PROCESS_ACTOR, "at": as_of_iso},
            "sources": sources_list,
            "x-target-concept": f"/{target_rel}",
            "x-mechanism-key": mechanism_key,
            "x-trigger-type": trigger_type,
            "x-affected-section": affected_section,
            "x-gap-evidence-dates": gap_dates,
            "x-fold-count": 1,
        }
        footnotes_md = "\n".join(
            f"[^{s['id']}]: {s['title']}" for s in sources_list
        )
        cite_str = "".join(f"[^{s['id']}]" for s in sources_list)
        body_text = (
            f"\n# 修订提案：{target_slug} · {mechanism_key}\n\n"
            f"- **目标战法**：[{target_slug}](../{target_rel})\n"
            f"- **涉及章节**：{affected_section}\n"
            f"- **触发机制**：`{trigger_type}`\n"
            f"- **当前状态**：`status: draft`（待零回归盲测 + 全仓 Walk-Forward 回执与主人审批后合入目标战法正文）\n\n"
            f"## 拟议增量摘要\n\n{diff_summary}\n\n"
            f"## 机理与学术依据\n\n{rationale}{cite_str}\n\n"
            f"## 学术原典脚注\n\n{footnotes_md}\n"
        )
        tx.stage_write(proposal_path, dump_frontmatter_exact(meta, body_text.encode("utf-8"), nl="\n"))
        action = "created"

    # Refresh wiki/drafts/index.md (must be written after proposal file so scan sees it)
    drafts_index_path = drafts_dir / "index.md"
    tx.stage_write(drafts_index_path, build_drafts_index_bytes(drafts_dir))

    # Prepend wiki/log.md
    rel_proposal = proposal_path.relative_to(wiki_root).as_posix()
    log_date = as_of_dt.strftime("%Y-%m-%d")
    bullet = (
        f"- **OKF 修订提案（`{action}` · `{rel_proposal}`）**：目标 `{target_rel}`（{affected_section}），"
        f"机理键 `{mechanism_key}`，触发 `{trigger_type}`，已核验 {len(paper_ids)} 篇原典并更新 `drafts/index.md`（未改 `stable` 正文）。"
    )
    tx.stage_write(log_path, build_updated_log_bytes(log_path, log_date, bullet))

    val = _commit_and_validate(tx, wiki_root, as_of_dt)
    return {
        "status": "ok",
        "command": "propose-delta",
        "action": action,
        "proposal_path": rel_proposal,
        "target_concept": target_rel,
        "mechanism_key": mechanism_key,
        "trigger_receipt": trigger_receipt,
        "drafts_index_updated": True,
        "validation_passed": val["passed"],
    }


# ---------------------------------------------------------------------------
# Subcommand 4: --finalize-proposal
# ---------------------------------------------------------------------------


def _validate_blind_test_receipt(
    receipt_path: Path,
    *,
    expected_proposal_rel: str,
    expected_target_rel: str,
) -> Dict[str, Any]:
    if not receipt_path.is_file():
        raise LifecycleError("RECEIPT_NOT_FOUND", f"Blind-test receipt file not found: {receipt_path}")
    try:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise LifecycleError("INVALID_BLIND_TEST_RECEIPT", f"Receipt is not valid JSON: {exc}") from exc
    if not isinstance(receipt, dict):
        raise LifecycleError("INVALID_BLIND_TEST_RECEIPT", "Receipt JSON must be an object.")

    errors: List[str] = []
    rec_prop = normalize_wiki_relpath(_clean_str(receipt.get("proposal_path")))
    if rec_prop != expected_proposal_rel:
        errors.append(f"proposal_path mismatch: receipt={rec_prop!r} vs expected={expected_proposal_rel!r}")

    rec_target = normalize_wiki_relpath(_clean_str(receipt.get("target_concept")))
    if rec_target != expected_target_rel:
        errors.append(f"target_concept mismatch: receipt={rec_target!r} vs expected={expected_target_rel!r}")

    frozen_ids = receipt.get("frozen_match_ids")
    if not isinstance(frozen_ids, list):
        errors.append("frozen_match_ids must be a list of >= 3 distinct non-empty strings")
    else:
        clean_ids = {str(x).strip() for x in frozen_ids if isinstance(x, (str, int)) and not isinstance(x, bool) and str(x).strip()}
        if len(clean_ids) < 3:
            errors.append(f"frozen_match_ids must contain >= 3 distinct IDs, got {len(clean_ids)}")

    if receipt.get("pre_post_primary_non_regression") is not True:
        errors.append("pre_post_primary_non_regression must be strictly True")

    delta_brier = receipt.get("delta_brier")
    if not _is_strict_finite_number(delta_brier) or float(delta_brier) > 0.0:
        errors.append(f"delta_brier must be a finite number <= 0, got {delta_brier!r}")

    delta_ll = receipt.get("delta_log_loss")
    if not _is_strict_finite_number(delta_ll) or float(delta_ll) > 0.0:
        errors.append(f"delta_log_loss must be a finite number <= 0, got {delta_ll!r}")

    if receipt.get("blind_cutoff_verified") is not True:
        errors.append("blind_cutoff_verified must be strictly True")

    if receipt.get("walkforward_gate_passed") is not True:
        errors.append("walkforward_gate_passed must be strictly True")

    if errors:
        raise LifecycleError(
            "INVALID_BLIND_TEST_RECEIPT",
            f"Blind-test receipt failed strict validation ({len(errors)} errors).",
            {"errors": errors},
        )
    return receipt


def _normalize_human_approver(raw: str) -> str:
    s = _clean_str(raw)
    if s.startswith("human:"):
        s = s[len("human:"):]
    if not s or not re.fullmatch(r"[A-Za-z0-9._-]+", s):
        raise LifecycleError(
            "INVALID_HUMAN_APPROVER",
            f"--human-approver must be a valid non-empty actor id, got {raw!r}",
        )
    if s.lower() in _FORGED_HUMAN_IDS:
        raise LifecycleError(
            "FORGED_HUMAN_APPROVER_FORBIDDEN",
            f"Automated/bot identifier {s!r} is forbidden as --human-approver.",
        )
    return f"human:{s}"


def run_finalize_proposal(
    *,
    wiki_root: Path,
    log_path: Path,
    proposal_arg: str,
    receipt_path: Path,
    as_of_dt: datetime,
    human_approver: Optional[str],
) -> Dict[str, Any]:
    # Resolve proposal path relative to wiki_root or as direct path
    cand = Path(proposal_arg)
    if cand.is_file():
        proposal_path = cand.resolve()
        try:
            proposal_rel = proposal_path.relative_to(wiki_root.resolve()).as_posix()
        except ValueError as exc:
            raise LifecycleError("PROPOSAL_OUTSIDE_WIKI", f"Proposal {proposal_arg!r} is outside wiki_root.") from exc
    else:
        proposal_rel = normalize_wiki_relpath(proposal_arg)
        proposal_path = (wiki_root / proposal_rel).resolve()
        if not proposal_path.is_file():
            raise LifecycleError("PROPOSAL_NOT_FOUND", f"Proposal card not found: {proposal_arg!r}")

    prop_raw = proposal_path.read_bytes()
    prop_meta, prop_body, prop_nl, prop_bom = split_frontmatter_exact(prop_raw)
    if _get_status(prop_meta) != "draft":
        raise LifecycleError(
            "PROPOSAL_NOT_DRAFT",
            f"Proposal {proposal_rel!r} has status={_get_status(prop_meta)!r}, expected 'draft'.",
        )

    target_rel = normalize_wiki_relpath(_clean_str(prop_meta.get("x-target-concept")))
    if not target_rel:
        raise LifecycleError("PROPOSAL_MISSING_TARGET", f"Proposal {proposal_rel!r} has no x-target-concept.")
    target_path = (wiki_root / target_rel).resolve()
    if not target_path.is_file():
        raise LifecycleError("TARGET_CONCEPT_NOT_FOUND", f"Target concept not found: {target_rel!r}")

    receipt = _validate_blind_test_receipt(
        receipt_path,
        expected_proposal_rel=proposal_rel,
        expected_target_rel=target_rel,
    )

    approver_actor = _normalize_human_approver(human_approver) if human_approver else None

    target_raw = target_path.read_bytes()
    target_meta, target_body, target_nl, target_bom = split_frontmatter_exact(target_raw)

    # Ensure target generated.at strictly increases beyond existing generated.at and all existing verified[].at
    existing_ts: List[datetime] = []
    old_gen_at = _get_generated_at(target_meta)
    if old_gen_at is not None:
        existing_ts.append(old_gen_at)
    raw_target_ver = target_meta.get("verified")
    target_ver_list = (
        [raw_target_ver]
        if isinstance(raw_target_ver, dict)
        else (raw_target_ver if isinstance(raw_target_ver, list) else [])
    )
    for ev in target_ver_list:
        if isinstance(ev, dict) and ev.get("at"):
            ev_dt = parse_timestamp(str(ev["at"]))
            if ev_dt is not None:
                existing_ts.append(ev_dt)

    gen_dt = as_of_dt
    if existing_ts:
        max_existing = max(existing_ts)
        if gen_dt <= max_existing:
            gen_dt = max_existing + timedelta(seconds=1)
    gen_iso = format_utc(gen_dt)

    old_gen = target_meta.get("generated")
    gen_by = _clean_str(old_gen.get("by")) if isinstance(old_gen, dict) and old_gen.get("by") else PROCESS_ACTOR
    target_meta["generated"] = {"by": gen_by, "at": gen_iso}

    if approver_actor is not None:
        verified = target_meta.get("verified")
        if not isinstance(verified, list):
            verified = [] if verified is None else [verified]
            target_meta["verified"] = verified
        n_frozen = len({str(x).strip() for x in receipt["frozen_match_ids"]})
        method = (
            f"人工审批并签署盲测与全仓Walk-Forward零回归回执（冻结样本 {n_frozen} 场，"
            f"delta_brier={float(receipt['delta_brier']):.6f}，"
            f"delta_log_loss={float(receipt['delta_log_loss']):.6f}，human-reviewed）"
        )
        verified.append({"by": approver_actor, "at": gen_iso, "method": method})
        target_meta["stale_after"] = format_utc(gen_dt + timedelta(days=STALE_RENEWAL_DAYS))
        target_trust = "human-reviewed"
    else:
        # Per OKF §5.3: generated.at > all verified[].at => falls back to unverified
        target_trust = "unverified"

    superseded_by = f"/{target_rel}"
    prop_meta["status"] = "deprecated"
    prop_meta["superseded_by"] = superseded_by

    tx = BundleTransaction()
    tx.stage_write(target_path, dump_frontmatter_exact(target_meta, target_body, nl=target_nl, has_bom=target_bom))
    tx.stage_write(proposal_path, dump_frontmatter_exact(prop_meta, prop_body, nl=prop_nl, has_bom=prop_bom))

    drafts_dir = wiki_root / "drafts"
    if drafts_dir.is_dir():
        tx.stage_write(drafts_dir / "index.md", build_drafts_index_bytes(drafts_dir))

    log_date = gen_dt.strftime("%Y-%m-%d")
    trust_note = f"人工签署 `{approver_actor}` 升格 `human-reviewed`" if approver_actor else "未附人工签署，按 OKF §5.3 回落 `unverified`"
    bullet = (
        f"- **OKF 提案审批收口（`{proposal_rel}` -> `{superseded_by}`）**：盲测与全仓 Walk-Forward 零回归回执通过"
        f"（冻结样本 {len(receipt['frozen_match_ids'])} 场，`delta_brier={float(receipt['delta_brier']):.4f}`，"
        f"`delta_log_loss={float(receipt['delta_log_loss']):.4f}`）；目标卡更新 `generated.at={gen_iso}`（{trust_note}），"
        f"原提案卡标 `deprecated`，需执行 Graphify 增量同步。"
    )
    tx.stage_write(log_path, build_updated_log_bytes(log_path, log_date, bullet))

    val = _commit_and_validate(tx, wiki_root, gen_dt)
    return {
        "status": "ok",
        "command": "finalize-proposal",
        "proposal_path": proposal_rel,
        "target_concept": target_rel,
        "superseded_by": superseded_by,
        "target_generated_at": gen_iso,
        "target_trust_tier": target_trust,
        "human_approver": approver_actor,
        "graphify_sync_required": True,
        "validation_passed": val["passed"],
    }


# ---------------------------------------------------------------------------
# Subcommand 6: --status-summary
# ---------------------------------------------------------------------------


def _count_auto_forged_human_reviews(wiki_root: Path) -> int:
    forged = 0
    for md in sorted(wiki_root.rglob("*.md")):
        if md.name in ("index.md", "log.md"):
            continue
        rel_parts = md.relative_to(wiki_root).parts
        if any(p.startswith(".") for p in rel_parts):
            continue
        try:
            meta, _, _, _ = split_frontmatter_exact(md.read_bytes())
        except LifecycleError:
            continue
        raw_ver = meta.get("verified")
        ver_list = [raw_ver] if isinstance(raw_ver, dict) else (raw_ver if isinstance(raw_ver, list) else [])
        for ev in ver_list:
            if not isinstance(ev, dict):
                continue
            by = _clean_str(ev.get("by"))
            if not by.startswith("human:"):
                continue
            actor_id = by[len("human:"):].strip().lower()
            method = _clean_str(ev.get("method")).lower()
            if actor_id in _FORGED_HUMAN_IDS or any(m in method for m in _FORGED_HUMAN_METHOD_MARKERS):
                forged += 1
    return forged


def run_status_summary(
    *,
    wiki_root: Path,
    ledger_path: Path,
    as_of_dt: Optional[datetime],
) -> Dict[str, Any]:
    scan_data = run_official_scan(wiki_root, as_of=as_of_dt)
    concepts = scan_data.get("concepts") or []
    summary = scan_data.get("summary") or {}

    playbook_trust_by_path: Dict[str, str] = {}
    playbooks_machine_confirmed: List[str] = []
    stale_playbooks: List[str] = []

    for c in sorted(concepts, key=lambda x: str(x.get("path", ""))):
        cpath = _clean_str(c.get("path"))
        if cpath.startswith("playbooks/"):
            trust = _clean_str(c.get("trust"))
            playbook_trust_by_path[cpath] = trust
            if trust == "machine-confirmed":
                playbooks_machine_confirmed.append(cpath)
            if c.get("stale"):
                stale_playbooks.append(cpath)

    # Anti-laundering ledger check
    ledger_rows = load_ledger_rows(ledger_path)
    grouped = _group_ledger_by_entity(ledger_rows, max_cutoff_dt=as_of_dt)
    eligible_playbooks: List[str] = []
    historical_watch_playbooks: List[str] = []
    playbooks_dir = wiki_root / "playbooks"
    if playbooks_dir.is_dir():
        for pb in sorted(playbooks_dir.glob("*.md")):
            if pb.name == "index.md":
                continue
            rel = f"playbooks/{pb.name}"
            try:
                meta, _, _, _ = split_frontmatter_exact(pb.read_bytes())
            except LifecycleError:
                continue
            if _get_status(meta) != "stable":
                continue
            entity_rows = grouped.get(rel, [])
            adopted = _adopted_rows(entity_rows)
            gen_at = _get_generated_at(meta)
            post_edit = _post_edit_rows(adopted, gen_at)
            health = evaluate_entity_health(rel, entity_rows, entity_type="playbook")
            if len(post_edit) >= MIN_POST_EDIT_ADOPTED:
                if health["advisory_status"] == "HEALTHY":
                    eligible_playbooks.append(rel)
                elif health["advisory_status"] == "DRIFT_WATCH":
                    historical_watch_playbooks.append(rel)

    forged_count = _count_auto_forged_human_reviews(wiki_root)
    mc_set = {p for p, t in playbook_trust_by_path.items() if t == "machine-confirmed"}
    hr_set = {p for p, t in playbook_trust_by_path.items() if t == "human-reviewed"}
    return {
        "status": "ok",
        "command": "status-summary",
        "draft_count": int(summary.get("draft", 0)),
        "human_reviewed_auto_forged": forged_count,
        "playbooks_machine_confirmed": playbooks_machine_confirmed,
        "playbooks_machine_confirmed_count": len(playbooks_machine_confirmed),
        "playbook_trust_by_path": playbook_trust_by_path,
        "anti_laundering_eligible_playbooks": eligible_playbooks,
        "anti_laundering_parity": (
            forged_count == 0
            and set(eligible_playbooks).issubset(mc_set | hr_set)
            and mc_set.issubset(set(eligible_playbooks) | set(historical_watch_playbooks))
        ),
        "stale_playbooks": stale_playbooks,
        "scan_summary": summary,
    }


# ---------------------------------------------------------------------------
# Subcommand 7: --audit-leaks
# ---------------------------------------------------------------------------


def _collect_known_team_names(data_root: Path) -> List[str]:
    names: Set[str] = set(_CURATED_TEAM_NAMES)
    if data_root.is_dir():
        for meta_file in data_root.glob("*/meta.md"):
            try:
                text = meta_file.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                continue
            in_sched = False
            for line in text.splitlines():
                s = line.strip()
                if "<!-- SCRAPER:SCHEDULE:START -->" in s:
                    in_sched = True
                    continue
                if "<!-- SCRAPER:SCHEDULE:END -->" in s:
                    break
                if in_sched and s.startswith("|"):
                    cells = [c.strip() for c in s.strip("|").split("|")]
                    if len(cells) >= 6 and re.fullmatch(r"\d{7}", cells[1]):
                        for t in (cells[3], cells[4]):
                            t_clean = re.sub(r"\[[^\]]*\]|\([^)]*\)", "", t).strip()
                            if len(t_clean) >= 2 and t_clean not in _GENERIC_REGION_STOPWORDS:
                                names.add(t_clean)
    return sorted(names, key=len, reverse=True)


def _strip_allowed_identifiers(text: str) -> str:
    cleaned = _URL_RE.sub(" ", text)
    cleaned = _DOI_RE.sub(" ", cleaned)
    cleaned = _ARXIV_RE.sub(" ", cleaned)
    cleaned = _ISO_DT_RE.sub(" ", cleaned)
    return cleaned


def _scan_text_for_leaks(
    text: str,
    *,
    strict_scores: bool,
    team_names: Sequence[str],
    check_teams: bool = True,
) -> List[Dict[str, str]]:
    leaks: List[Dict[str, str]] = []
    cleaned = _strip_allowed_identifiers(text)

    for m in _MATCH_ID_RE.finditer(cleaned):
        leaks.append({"kind": "match_id", "match": m.group(0)})

    score_text = cleaned
    if not strict_scores:
        for pat in _TACTICAL_SCORE_ALLOW_PATTERNS:
            score_text = pat.sub(" ", score_text)
    for m in _SCORELINE_RE.finditer(score_text):
        leaks.append({"kind": "scoreline", "match": m.group(0)})

    if check_teams:
        for team in team_names:
            if not team:
                continue
            if team.isascii():
                if re.search(rf"\b{re.escape(team)}\b", cleaned, re.IGNORECASE):
                    leaks.append({"kind": "team_name", "match": team})
            else:
                if team in cleaned:
                    leaks.append({"kind": "team_name", "match": team})
    return leaks


def _iter_metadata_strings(meta: Dict[str, Any]) -> List[Tuple[str, str, bool, bool]]:
    """Yield `(field_path, text, strict_scores, check_teams)` across frontmatter metadata."""
    items: List[Tuple[str, str, bool, bool]] = []

    def _walk(prefix: str, val: Any, strict_scores: bool, check_teams: bool) -> None:
        if isinstance(val, str):
            items.append((prefix, val, strict_scores, check_teams))
        elif isinstance(val, list):
            for idx, elem in enumerate(val):
                _walk(f"{prefix}[{idx}]", elem, strict_scores, check_teams)
        elif isinstance(val, dict):
            for k, v in val.items():
                ks = str(k)
                # Skip timestamp fields & URL resource fields from scoreline/team checks
                if ks in ("at", "from", "to", "last_modified", "stale_after"):
                    continue
                child_strict = strict_scores or (prefix.startswith("verified") and ks == "method") or ks.startswith("x-")
                child_teams = check_teams and not (prefix.startswith("sources") and ks in ("resource", "title", "id"))
                _walk(f"{prefix}.{ks}" if prefix else ks, v, child_strict, child_teams)

    for key, value in meta.items():
        ks = str(key)
        if ks in ("stale_after", "usage_window", "generated", "status", "type", "superseded_by"):
            continue
        if ks == "verified":
            _walk("verified", value, strict_scores=True, check_teams=True)
        elif ks == "sources":
            # Still scan sources for stray non-URL/DOI 7-digit matchIds, but skip paper title team false positives
            _walk("sources", value, strict_scores=False, check_teams=False)
        elif ks.startswith("x-"):
            _walk(ks, value, strict_scores=True, check_teams=True)
        else:
            _walk(ks, value, strict_scores=False, check_teams=True)
    return items


def run_audit_leaks(wiki_root: Path, data_root: Path) -> Dict[str, Any]:
    team_names = _collect_known_team_names(data_root)
    findings: List[Dict[str, Any]] = []
    files_scanned = 0

    for sub in ("playbooks", "drafts"):
        sub_dir = wiki_root / sub
        if not sub_dir.is_dir():
            continue
        for md in sorted(sub_dir.glob("*.md")):
            if md.name == "index.md":
                continue
            files_scanned += 1
            rel = md.relative_to(wiki_root).as_posix()
            meta, _, _, _ = split_frontmatter_exact(md.read_bytes())
            for field_path, text, strict_scores, check_teams in _iter_metadata_strings(meta):
                leaks = _scan_text_for_leaks(
                    text,
                    strict_scores=strict_scores,
                    team_names=team_names,
                    check_teams=check_teams,
                )
                for leak in leaks:
                    findings.append({
                        "file": rel,
                        "field": field_path,
                        "kind": leak["kind"],
                        "match": leak["match"],
                    })

    return {
        "status": "ok" if not findings else "leaks_detected",
        "command": "audit-leaks",
        "files_scanned": files_scanned,
        "leak_count": len(findings),
        "leaks": findings,
    }


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Self-contained OKF v0.3 deterministic lifecycle maintainer."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sync-day", metavar="YYYY-MM-DD", help="Post-review OKF metadata sync for a sales date.")
    mode.add_argument("--backfill-from-ledger", action="store_true", help="Honest anti-laundering backfill from full ledger.")
    mode.add_argument("--propose-delta", action="store_true", help="Create or fold a draft proposal card from stdin JSON.")
    mode.add_argument("--finalize-proposal", metavar="PROPOSAL_PATH", help="Finalize approved draft proposal with blind-test receipt.")
    mode.add_argument("--validate", action="store_true", help="Run official OKF validate.py --strict on the wiki bundle.")
    mode.add_argument("--status-summary", action="store_true", help="Run official scan.py --json + anti-laundering ledger summary.")
    mode.add_argument("--audit-leaks", action="store_true", help="Audit playbooks/ & drafts/ metadata for H2 leaks.")

    parser.add_argument("--wiki-root", type=Path, default=DEFAULT_WIKI_ROOT, help="OKF bundle root directory.")
    parser.add_argument("--ledger-path", type=Path, default=DEFAULT_LEDGER_PATH, help="Bayesian tracker JSONL path.")
    parser.add_argument("--log-path", type=Path, default=None, help="Path to wiki/log.md (defaults to <wiki-root>/log.md).")
    parser.add_argument("--data-root", type=Path, default=DEFAULT_DATA_ROOT, help="Data root directory (for Gap meta.md checks).")
    parser.add_argument("--as-of", default=None, help="Explicit UTC RFC 3339 timestamp for deterministic runs.")

    parser.add_argument("--proposal-stdin", action="store_true", help="Read structured proposal JSON from stdin.")
    parser.add_argument("--blind-test-receipt", type=Path, default=None, help="Path to blind-test & Walk-Forward receipt JSON.")
    parser.add_argument("--human-approver", default=None, help="Explicit human approver id (e.g. i0ivi0i) for --finalize-proposal.")
    return parser


def _emit_json(payload: Dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def main(argv: Optional[Sequence[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    parser = build_parser()
    args = parser.parse_args(argv)
    wiki_root = args.wiki_root.resolve()
    ledger_path = args.ledger_path.resolve()
    log_path = args.log_path.resolve() if args.log_path is not None else (wiki_root / "log.md")
    data_root = args.data_root.resolve()

    try:
        if args.validate:
            as_of_dt = resolve_as_of(args.as_of) if args.as_of else None
            res = run_official_validate(wiki_root, as_of=as_of_dt)
            res["command"] = "validate"
            res["status"] = "ok" if res["passed"] else "validation_failed"
            _emit_json(res)
            return 0 if res["passed"] else 1

        if args.status_summary:
            as_of_dt = resolve_as_of(args.as_of) if args.as_of else None
            res = run_status_summary(wiki_root=wiki_root, ledger_path=ledger_path, as_of_dt=as_of_dt)
            _emit_json(res)
            return 0

        if args.audit_leaks:
            res = run_audit_leaks(wiki_root=wiki_root, data_root=data_root)
            _emit_json(res)
            return 0 if res["leak_count"] == 0 else 1

        as_of_dt = resolve_as_of(args.as_of)

        if args.sync_day:
            res = _run_ledger_sync(
                wiki_root=wiki_root,
                ledger_path=ledger_path,
                log_path=log_path,
                as_of_dt=as_of_dt,
                sync_day=args.sync_day,
            )
            _emit_json(res)
            return 0

        if args.backfill_from_ledger:
            res = _run_ledger_sync(
                wiki_root=wiki_root,
                ledger_path=ledger_path,
                log_path=log_path,
                as_of_dt=as_of_dt,
                sync_day=None,
            )
            _emit_json(res)
            return 0

        if args.propose_delta:
            if not args.proposal_stdin:
                raise LifecycleError("PROPOSAL_STDIN_REQUIRED", "--propose-delta requires --proposal-stdin.")
            if hasattr(sys.stdin, "reconfigure"):
                sys.stdin.reconfigure(encoding="utf-8")
            raw_stdin = sys.stdin.read()
            res = run_propose_delta(
                wiki_root=wiki_root,
                ledger_path=ledger_path,
                log_path=log_path,
                data_root=data_root,
                as_of_dt=as_of_dt,
                proposal_raw=raw_stdin,
            )
            _emit_json(res)
            return 0

        if args.finalize_proposal:
            if args.blind_test_receipt is None:
                raise LifecycleError("RECEIPT_REQUIRED", "--finalize-proposal requires --blind-test-receipt <path>.")
            res = run_finalize_proposal(
                wiki_root=wiki_root,
                log_path=log_path,
                proposal_arg=args.finalize_proposal,
                receipt_path=args.blind_test_receipt.resolve(),
                as_of_dt=as_of_dt,
                human_approver=args.human_approver,
            )
            _emit_json(res)
            return 0

    except LifecycleError as exc:
        _emit_json({
            "status": "error",
            "error_code": exc.code,
            "message": exc.message,
            **exc.details,
        })
        return 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
