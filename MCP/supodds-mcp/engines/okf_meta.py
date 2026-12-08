"""Pure-stdlib OKF v0.3 frontmatter metadata parser and wiki scanner (OKF §5.3-§5.5).

Optionally delegates frontmatter parsing to PyYAML when installed, and always works
cleanly with Python's standard library alone.
"""

from __future__ import annotations

import pathlib
import re
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple, Union

TRUST_TIER_RANK: Dict[str, int] = {
    "human-reviewed": 0,
    "machine-confirmed": 1,
    "unverified": 2,
}

_KNOWN_STATUSES = frozenset({"draft", "stable", "deprecated"})
_TARGET_KEYS = frozenset({"status", "superseded_by", "stale_after", "generated", "verified", "x-entity-id", "type"})
_SCAN_SUBDIRS: Tuple[str, ...] = ("playbooks", "drafts", "features")

_FULL_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
_DATETIME_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2})(?:\.(\d+))?)?(Z|z|[+-]\d{2}:?\d{2})?$"
)
_TOP_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+)\s*:(.*)$")
_DRAFT_H_RE = re.compile(r"^H\d+$", flags=re.IGNORECASE)


def _strip_yaml_comment(raw: str) -> str:
    """Strip an unquoted trailing YAML comment (# ...) while preserving quotes."""
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(raw):
        if escaped:
            escaped = False
            continue
        if in_double:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_double = False
            continue
        if in_single:
            if ch == "'":
                in_single = False
            continue
        if ch == '"':
            in_double = True
        elif ch == "'":
            in_single = True
        elif ch == "#" and (idx == 0 or raw[idx - 1].isspace()):
            return raw[:idx].strip()
    return raw.strip()


def _unquote_scalar(raw: str) -> Optional[str]:
    """Decode a single YAML scalar token into a Python string or None."""
    s = _strip_yaml_comment(raw)
    if not s:
        return None
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        inner = s[1:-1]
        inner = (
            inner.replace('\\"', '"')
            .replace("\\\\", "\\")
            .replace("\\n", "\n")
            .replace("\\t", "\t")
        )
        return inner if inner.strip() else None
    if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
        inner = s[1:-1].replace("''", "'")
        return inner if inner.strip() else None
    if s.lower() in ("null", "~"):
        return None
    return s


def _split_top_level(text: str, sep: str = ",") -> List[str]:
    """Split a YAML flow body by sep outside single/double quotes and nested braces."""
    parts: List[str] = []
    buf: List[str] = []
    in_single = False
    in_double = False
    escaped = False
    depth = 0
    for ch in text:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if in_double:
            buf.append(ch)
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_double = False
            continue
        if in_single:
            buf.append(ch)
            if ch == "'":
                in_single = False
            continue
        if ch == '"':
            in_double = True
            buf.append(ch)
        elif ch == "'":
            in_single = True
            buf.append(ch)
        elif ch in "{[":
            depth += 1
            buf.append(ch)
        elif ch in "}]":
            depth = max(0, depth - 1)
            buf.append(ch)
        elif ch == sep and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _split_first_colon(pair: str) -> Optional[Tuple[str, str]]:
    """Split 'key: value' at the first colon outside quotes."""
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(pair):
        if escaped:
            escaped = False
            continue
        if in_double:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_double = False
            continue
        if in_single:
            if ch == "'":
                in_single = False
            continue
        if ch == '"':
            in_double = True
        elif ch == "'":
            in_single = True
        elif ch == ":":
            return pair[:idx].strip(), pair[idx + 1 :].strip()
    return None


def _parse_flow_mapping(raw: str) -> Dict[str, Optional[str]]:
    """Parse a flat YAML flow mapping like {by: 'human:a', at: '2026-06-01T00:00:00Z'}."""
    s = _strip_yaml_comment(raw)
    if not (s.startswith("{") and s.endswith("}")):
        return {}
    inner = s[1:-1].strip()
    if not inner:
        return {}
    out: Dict[str, Optional[str]] = {}
    for item in _split_top_level(inner, ","):
        kv = _split_first_colon(item)
        if kv is None:
            continue
        k = _unquote_scalar(kv[0])
        if not k:
            continue
        out[k] = _unquote_scalar(kv[1])
    return out


def _extract_frontmatter_block(text: str) -> Optional[str]:
    """Return the raw YAML text inside a leading --- ... --- frontmatter block, or None."""
    if not text:
        return None
    cleaned = text.lstrip("\ufeff")
    lines = cleaned.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            return "\n".join(lines[1:idx])
    return None


def _parse_block_mapping(lines: List[str]) -> Dict[str, Optional[str]]:
    """Parse indented key: value lines into a flat mapping."""
    out: Dict[str, Optional[str]] = {}
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        kv = _split_first_colon(stripped)
        if kv is None:
            continue
        k = _unquote_scalar(kv[0])
        if k and re.match(r"^[A-Za-z0-9_-]+$", k):
            out[k] = _unquote_scalar(kv[1])
    return out


def _parse_verified_block(rest: str, block_lines: List[str]) -> List[Dict[str, Optional[str]]]:
    """Parse OKF verified field supporting bare mappings, inline lists, and block lists."""
    rest_clean = _strip_yaml_comment(rest)
    if rest_clean == "[]":
        return []
    if rest_clean.startswith("{"):
        m = _parse_flow_mapping(rest_clean)
        return [m] if m else []
    if rest_clean.startswith("[") and rest_clean.endswith("]"):
        inner = rest_clean[1:-1].strip()
        if not inner:
            return []
        items: List[Dict[str, Optional[str]]] = []
        for elem in _split_top_level(inner, ","):
            if elem.startswith("{"):
                m = _parse_flow_mapping(elem)
                if m:
                    items.append(m)
        return items

    non_empty = [ln for ln in block_lines if ln.strip() and not ln.strip().startswith("#")]
    if not non_empty:
        return []

    has_dash = any(ln.lstrip().startswith("-") for ln in non_empty)
    if not has_dash:
        bare = _parse_block_mapping(non_empty)
        return [bare] if bare else []

    events: List[Dict[str, Optional[str]]] = []
    cur: Optional[Dict[str, Optional[str]]] = None
    dash_indent: Optional[int] = None

    for ln in non_empty:
        indent = len(ln) - len(ln.lstrip(" "))
        stripped = ln.strip()
        if stripped.startswith("-") and (dash_indent is None or indent <= dash_indent):
            if cur:
                events.append(cur)
                cur = None
            dash_indent = indent
            after_dash = stripped[1:].strip()
            if after_dash.startswith("{"):
                m = _parse_flow_mapping(after_dash)
                if m:
                    events.append(m)
                cur = None
            else:
                cur = {}
                if after_dash:
                    kv = _split_first_colon(after_dash)
                    if kv is not None:
                        k = _unquote_scalar(kv[0])
                        if k and re.match(r"^[A-Za-z0-9_-]+$", k):
                            cur[k] = _unquote_scalar(kv[1])
        elif cur is not None:
            kv = _split_first_colon(stripped)
            if kv is not None:
                k = _unquote_scalar(kv[0])
                if k in ("by", "at") and k not in cur:
                    cur[k] = _unquote_scalar(kv[1])
    if cur:
        events.append(cur)
    return events


def _parse_frontmatter_stdlib(fm_text: str) -> Dict[str, Any]:
    """Pure-stdlib parser extracting OKF v0.3 trust & lifecycle keys from YAML frontmatter."""
    lines = fm_text.splitlines()
    result: Dict[str, Any] = {}
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line or line[0].isspace() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = _TOP_KEY_RE.match(line)
        if not m:
            i += 1
            continue
        key, rest = m.group(1), m.group(2)
        j = i + 1
        block_lines: List[str] = []
        rest_is_empty = not _strip_yaml_comment(rest)
        while j < n:
            nxt = lines[j]
            is_zero_indent_seq = rest_is_empty and nxt.startswith("-") and (len(nxt) == 1 or nxt[1].isspace())
            if nxt and not nxt[0].isspace() and not nxt.lstrip().startswith("#") and not is_zero_indent_seq:
                break
            block_lines.append(nxt)
            j += 1
        i = j

        if key not in _TARGET_KEYS:
            continue

        if key in ("status", "superseded_by", "stale_after", "x-entity-id", "type"):
            result[key] = _unquote_scalar(rest)
        elif key == "generated":
            rest_clean = _strip_yaml_comment(rest)
            if rest_clean.startswith("{"):
                result[key] = _parse_flow_mapping(rest_clean)
            elif rest_clean and rest_clean.lower() not in ("null", "~"):
                result[key] = {}
            else:
                result[key] = _parse_block_mapping(block_lines)
        elif key == "verified":
            result[key] = _parse_verified_block(rest, block_lines)
    return result


def parse_frontmatter(text: str, *, use_yaml: bool = True) -> Dict[str, Any]:
    """Parse OKF frontmatter from Markdown text, optionally using PyYAML if installed."""
    fm_text = _extract_frontmatter_block(text)
    if fm_text is None:
        return {}
    if use_yaml:
        try:
            import yaml  # Optional acceleration; pure-stdlib fallback below always works.

            loaded = yaml.safe_load(fm_text)
            if isinstance(loaded, dict):
                return {k: loaded[k] for k in _TARGET_KEYS if k in loaded}
            return {}
        except Exception:
            pass
    return _parse_frontmatter_stdlib(fm_text)


def parse_okf_timestamp(value: Any) -> Optional[datetime]:
    """Parse an OKF RFC 3339 timestamp (date-time or full-date) into UTC datetime (OKF §5)."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day, tzinfo=timezone.utc)
    s = str(value).strip()
    if not s:
        return None

    m_date = _FULL_DATE_RE.match(s)
    if m_date:
        try:
            y, mo, d = int(m_date.group(1)), int(m_date.group(2)), int(m_date.group(3))
            return datetime(y, mo, d, tzinfo=timezone.utc)
        except ValueError:
            return None

    m_dt = _DATETIME_RE.match(s)
    if not m_dt:
        return None
    y, mo, d, hh, mm = (int(m_dt.group(idx)) for idx in range(1, 6))
    ss = int(m_dt.group(6)) if m_dt.group(6) is not None else 0
    frac = m_dt.group(7)
    us = int((frac + "000000")[:6]) if frac else 0
    tz_part = m_dt.group(8)
    try:
        if not tz_part or tz_part in ("Z", "z"):
            tz = timezone.utc
        else:
            tz_clean = tz_part.replace(":", "")
            sign = 1 if tz_clean[0] == "+" else -1
            hrs = int(tz_clean[1:3])
            mins = int(tz_clean[3:5])
            tz = timezone(timedelta(hours=sign * hrs, minutes=sign * mins))
        return datetime(y, mo, d, hh, mm, ss, us, tzinfo=tz).astimezone(timezone.utc)
    except ValueError:
        return None


def _format_utc_iso(dt: datetime) -> str:
    """Format a UTC datetime as canonical RFC 3339 Z string."""
    utc_dt = dt.astimezone(timezone.utc)
    if utc_dt.microsecond:
        frac = f"{utc_dt.microsecond:06d}".rstrip("0")
        return utc_dt.strftime("%Y-%m-%dT%H:%M:%S") + f".{frac}Z"
    return utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def is_stale_after(stale_after: Any, as_of: Optional[Union[str, datetime]] = None) -> bool:
    """Evaluate OKF §5.5 staleness: absent/null -> False; malformed -> True; else as_of >= stale_after."""
    if stale_after is None:
        return False
    if isinstance(stale_after, str) and not stale_after.strip():
        return False
    stale_dt = parse_okf_timestamp(stale_after)
    if stale_dt is None:
        # OKF §5.5: MUST NOT treat an unparseable stale_after value as fresh.
        return True
    as_of_dt = parse_okf_timestamp(as_of) if as_of is not None else datetime.now(timezone.utc)
    if as_of_dt is None:
        as_of_dt = datetime.now(timezone.utc)
    return as_of_dt >= stale_dt


def evaluate_okf_metadata(
    raw_meta: Dict[str, Any],
    *,
    as_of: Optional[Union[str, datetime]] = None,
) -> Dict[str, Any]:
    """Compute normalized OKF §5.3-§5.5 status, trust_tier, staleness, and timestamps."""
    raw_status = raw_meta.get("status")
    if raw_status is None or not str(raw_status).strip():
        status = "stable"
    else:
        s_clean = str(raw_status).strip()
        status = s_clean.lower() if s_clean.lower() in _KNOWN_STATUSES else s_clean

    raw_sup = raw_meta.get("superseded_by")
    superseded_by = str(raw_sup).strip() if (raw_sup is not None and str(raw_sup).strip()) else None

    raw_xeid = raw_meta.get("x-entity-id")
    x_entity_id = str(raw_xeid).strip() if (raw_xeid is not None and str(raw_xeid).strip()) else None

    gen_obj = raw_meta.get("generated")
    gen_at_raw = gen_obj.get("at") if isinstance(gen_obj, dict) else None
    gen_dt = parse_okf_timestamp(gen_at_raw)
    generated_at = _format_utc_iso(gen_dt) if gen_dt is not None else None

    raw_verified = raw_meta.get("verified")
    if isinstance(raw_verified, dict):
        ver_list: List[Any] = [raw_verified]
    elif isinstance(raw_verified, list):
        ver_list = raw_verified
    else:
        ver_list = []

    parsed_events: List[Tuple[str, datetime]] = []
    for item in ver_list:
        if not isinstance(item, dict):
            continue
        by_raw = item.get("by")
        at_raw = item.get("at")
        by_str = str(by_raw).strip() if by_raw is not None else ""
        at_dt = parse_okf_timestamp(at_raw)
        if by_str and at_dt is not None:
            parsed_events.append((by_str, at_dt))

    verified_out = [{"by": by_str, "at": _format_utc_iso(at_dt)} for by_str, at_dt in parsed_events]
    current_events = [(by_str, at_dt) for by_str, at_dt in parsed_events if gen_dt is None or at_dt >= gen_dt]

    if not current_events:
        trust_tier = "unverified"
    elif any(by_str.startswith("human:") for by_str, _ in current_events):
        trust_tier = "human-reviewed"
    else:
        trust_tier = "machine-confirmed"

    raw_stale = raw_meta.get("stale_after")
    if raw_stale is None or (isinstance(raw_stale, str) and not raw_stale.strip()):
        stale_after: Optional[str] = None
        stale = False
        stale_after_malformed = False
    else:
        stale_dt = parse_okf_timestamp(raw_stale)
        if stale_dt is None:
            stale_after = str(raw_stale).strip()
            stale = True
            stale_after_malformed = True
        else:
            stale_after = _format_utc_iso(stale_dt)
            stale_after_malformed = False
            as_of_dt = parse_okf_timestamp(as_of) if as_of is not None else datetime.now(timezone.utc)
            if as_of_dt is None:
                as_of_dt = datetime.now(timezone.utc)
            stale = as_of_dt >= stale_dt

    return {
        "status": status,
        "superseded_by": superseded_by,
        "stale_after": stale_after,
        "stale": stale,
        "stale_after_malformed": stale_after_malformed,
        "generated_at": generated_at,
        "verified": verified_out,
        "trust_tier": trust_tier,
        "x_entity_id": x_entity_id,
    }


def scan_wiki_metadata(
    wiki_root: Union[str, pathlib.Path],
    as_of: Optional[Union[str, datetime]] = None,
    *,
    use_yaml: bool = True,
) -> Dict[str, Dict[str, Any]]:
    """Scan playbooks/, drafts/, and features/ under wiki_root and return OKF metadata keyed by canonical entity_id."""
    if not wiki_root:
        return {}
    root = pathlib.Path(wiki_root)
    if not root.is_dir():
        return {}

    meta_by_id: Dict[str, Dict[str, Any]] = {}
    for subdir in _SCAN_SUBDIRS:
        sub_path = root / subdir
        if not sub_path.is_dir():
            continue
        for md_path in sorted(sub_path.glob("*.md")):
            if md_path.name.lower() == "index.md":
                continue
            try:
                text = md_path.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                continue
            raw_meta = parse_frontmatter(text, use_yaml=use_yaml)
            evaluated = evaluate_okf_metadata(raw_meta, as_of=as_of)
            rel_posix = f"{subdir}/{md_path.name}"

            if subdir == "playbooks":
                entity_id = rel_posix
                entity_type = "playbook"
            elif subdir == "features":
                entity_id = rel_posix
                entity_type = "feature"
            else:
                xeid = evaluated.get("x_entity_id")
                if xeid and _DRAFT_H_RE.match(xeid):
                    entity_id = xeid.upper()
                elif xeid:
                    entity_id = xeid
                elif _DRAFT_H_RE.match(md_path.stem):
                    entity_id = md_path.stem.upper()
                else:
                    entity_id = rel_posix
                entity_type = "draft"

            meta_by_id[entity_id] = {
                "entity_id": entity_id,
                "rel_path": rel_posix,
                "entity_type": entity_type,
                **evaluated,
            }
    return meta_by_id
