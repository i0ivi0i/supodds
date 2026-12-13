"""Scrapling capture adapter and endpoint classification.

This module owns the 20-endpoint contract, the 22-bookmaker roster, payload
assessment, and the capture-to-JSONL boundary.  It never writes SQLite and
never writes a project raw bundle.  ETLX is the only data-row writer.

Usage:
    py -3.13 skills/match-scraper/scripts/ingest_spider.py \
        --match-id 3073801 --sales-date 2026-10-22 --home 格拉茨风暴 --away 马赛
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import time
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlencode

EURO_CIDS = (
    80, 545, 281, 90, 177, 432, 115, 82, 81, 104, 255,
    110, 2, 474, 649, 800, 482, 386, 826, 16, 1129,
)
CHANGE_CIDS = (1, 3, 8, 12, 47, 42, 48)

TABLE_GROUPS = frozenset({"ah", "ou"})
CAPTURE_COOLDOWN_SECONDS = 600
WAF_MARKERS = (
    "just a moment...",
    "cloudflare",
    "access denied",
    "cf-chl-",
    "attention required",
)
NO_OPEN_MARKERS = (
    "未开盘",
    "没有开盘",
    "暂无开盘",
    "暂未开盘",
    "not offered",
    "no odds",
)
CORE_CHANGE_CIDS = frozenset({1, 3, 8, 12, 47, 48})
# The four market anchors used by the dual-line read:
# Macauslot, Crown, Bet365, Pinnacle.
CORE_EURO_CIDS = frozenset({80, 545, 281, 177})
# Data-admission floor, not an analysis standard.  deep-analysis still
# reconciles the 22-bookmaker roster and labels 18-20/21 as PARTIAL.
MIN_EURO_CIDS = 18
SPORTTERY_HHAD_URL = "https://webapi.sporttery.cn/gateway/uniform/football/getMatchCalculatorV1.qry?poolCode=hhad&channel=c"
SPORTTERY_REFERER = "https://www.lottery.gov.cn/"
SPORTTERY_GOAL_LINE_RE = re.compile(r"^[+-][1-9]\d*$")


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _text_hash(raw: bytes | None) -> str:
    if raw is None:
        return ""
    return hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class EndpointSpec:
    key: str
    group: str
    url_template: str
    encoding: str
    extraction_type: str
    css_selector: str | None
    required: bool
    empty_state: str
    gate: str
    tier: int = 1
    aggregation_source: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "EndpointSpec":
        return cls(
            key=data["key"],
            group=data["group"],
            url_template=data["url"],
            encoding=data["encoding"],
            extraction_type=data["extraction_type"],
            css_selector=data.get("css_selector"),
            required=bool(data["required"]),
            empty_state=data["empty_state"],
            gate=data["gate"],
            tier=int(data.get("tier", 1 if data.get("group") == "core" else 2)),
            aggregation_source=data.get("aggregation_source", ""),
        )


@dataclass(frozen=True)
class Bookmaker:
    official_name: str
    aliases: tuple[str, ...]
    euro_cid: int | None
    change_cid: int | None
    required_endpoints: tuple[str, ...]
    no_open_rule: str
    role: str = ""
    forbidden_aliases: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Bookmaker":
        return cls(
            official_name=data["official_name"],
            aliases=tuple(data.get("aliases", ())),
            euro_cid=data.get("euro_cid"),
            change_cid=data.get("change_cid"),
            required_endpoints=tuple(data.get("required_endpoints", ())),
            no_open_rule=data.get("no_open_rule", ""),
            role=data.get("role", ""),
            forbidden_aliases=tuple(data.get("forbidden_aliases", ())),
        )


@dataclass(frozen=True)
class EuroHistoryPoint:
    home: float
    draw: float
    away: float
    timestamp: datetime
    return_rate: float
    kelly: tuple[float, ...]


@dataclass(frozen=True)
class Contract:
    endpoints: tuple[EndpointSpec, ...]
    bookmakers: tuple[Bookmaker, ...]
    non_roster_cids: tuple[int, ...]
    base_urls: dict[str, str] = field(default_factory=dict)
    sporttery_url: str = SPORTTERY_HHAD_URL
    sporttery_referer: str = SPORTTERY_REFERER

    @property
    def endpoint_keys(self) -> tuple[str, ...]:
        return tuple(endpoint.key for endpoint in self.endpoints)

    @property
    def euro_cids(self) -> tuple[int, ...]:
        return tuple(
            bookmaker.euro_cid
            for bookmaker in self.bookmakers
            if bookmaker.euro_cid is not None
        )

    @property
    def change_cids(self) -> tuple[int, ...]:
        return tuple(
            bookmaker.change_cid
            for bookmaker in self.bookmakers
            if bookmaker.change_cid is not None
        )

    def endpoint(self, key: str) -> EndpointSpec | None:
        for endpoint in self.endpoints:
            if endpoint.key == key:
                return endpoint
        return None


@dataclass
class EndpointAssessment:
    key: str
    url: str
    status: int
    text: str
    encoding: str
    state: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    raw_bytes: int = 0
    raw_sha256: str = ""
    attempts: int = 1
    fetched_at: str = field(default_factory=_now)
    chars: int = 0
    sha256: str = ""

    def __post_init__(self) -> None:
        self.chars = len(self.text)
        self.sha256 = _sha256(self.text)
        if not self.raw_bytes:
            self.raw_bytes = len(self.text.encode("utf-8"))
        if not self.raw_sha256:
            self.raw_sha256 = self.sha256

    def receipt(self) -> dict[str, Any]:
        return {
            "url": self.url,
            "status": self.status,
            "state": self.state,
            "errors": list(self.errors),
            "warnings": list(self.warnings),
            "raw_bytes": self.raw_bytes,
            "chars": self.chars,
            "sha256": self.sha256,
            "raw_sha256": self.raw_sha256,
            "encoding": self.encoding,
            "attempts": self.attempts,
            "fetched_at": self.fetched_at,
            "empty_state": self.state if self.state == "not_offered" else None,
        }

    def item(self, match_id: str, extraction_type: str = "") -> dict[str, Any]:
        return {
            "match_id": str(match_id),
            "endpoint_key": self.key,
            "content_type": content_type_for(self.key, self.text, extraction_type),
            "content": self.text,
            "chars": self.chars,
            "raw_sha256": self.raw_sha256 or self.sha256,
            "sha256": self.sha256,
            "source_url": self.url,
            "fetched_at": self.fetched_at,
            "status": int(self.status),
            "state": self.state,
            "empty_state": self.state if self.state == "not_offered" else None,
            "errors": list(self.errors),
            "warnings": list(self.warnings),
            "extraction_type": extraction_type,
        }


def content_type_for(key: str, text: str, extraction_type: str = "") -> str:
    stripped = text.lstrip("\ufeff \t\r\n")
    if not stripped:
        return "empty"
    if extraction_type == "markdown":
        return "markdown"
    if stripped.startswith("<"):
        return "html"
    if stripped.startswith(("{", "[")):
        try:
            json.loads(text)
            return "json"
        except json.JSONDecodeError:
            pass
    if key.endswith(".js"):
        return "javascript"
    if key.endswith(".json"):
        return "json"
    return "html"


def load_contract(root: Path | str) -> Contract:
    root = Path(root)
    source_data = json.loads((root / "config" / "datasources.json").read_text(encoding="utf-8"))
    primary = source_data["datasources"]["primary_odds"]
    endpoints = tuple(EndpointSpec.from_dict(item) for item in source_data["endpoints"])
    bookmakers = tuple(Bookmaker.from_dict(item) for item in primary["tracked_bookmakers"])
    non_roster = tuple(int(cid) for cid in primary.get("non_roster_cids", ()))
    base_urls = {str(k): str(v) for k, v in primary.get("base_urls", {}).items()}
    sp_cfg = source_data.get("datasources", {}).get("sporttery_match_codes", {}) or {}
    sporttery_url = str(sp_cfg.get("url") or SPORTTERY_HHAD_URL).strip() or SPORTTERY_HHAD_URL
    sporttery_referer = str(sp_cfg.get("referer") or SPORTTERY_REFERER).strip() or SPORTTERY_REFERER
    _validate_contract(endpoints, bookmakers, non_roster)
    return Contract(
        endpoints=endpoints,
        bookmakers=bookmakers,
        non_roster_cids=non_roster,
        base_urls=base_urls,
        sporttery_url=sporttery_url,
        sporttery_referer=sporttery_referer,
    )


def _validate_contract(
    endpoints: tuple[EndpointSpec, ...],
    bookmakers: tuple[Bookmaker, ...],
    non_roster: tuple[int, ...],
) -> None:
    keys = [endpoint.key for endpoint in endpoints]
    if len(endpoints) != 20 or len(set(keys)) != 20:
        raise ValueError("endpoint manifest must contain 20 unique keys")
    names = [bookmaker.official_name for bookmaker in bookmakers]
    if len(bookmakers) != 22 or len(set(names)) != 22:
        raise ValueError("bookmaker roster must contain 22 unique official names")
    euro = [bookmaker.euro_cid for bookmaker in bookmakers if bookmaker.euro_cid is not None]
    change = [bookmaker.change_cid for bookmaker in bookmakers if bookmaker.change_cid is not None]
    if len(euro) != 21 or len(set(euro)) != 21 or set(euro) != set(EURO_CIDS):
        raise ValueError("euro cids must be the exact 21-slot set")
    if len(change) != 7 or len(set(change)) != 7 or set(change) != set(CHANGE_CIDS):
        raise ValueError("change cids must be the exact 7-slot set")
    if set(non_roster) != {71, 370, 18, 517, 976}:
        raise ValueError("non-roster cid set is not the documented set")


def decode_body(body: bytes | str, encoding: str) -> str:
    if isinstance(body, str):
        return body
    return body.decode(encoding, errors="replace")


def _js_array_body(text: str, variable: str) -> str:
    marker = f"var {variable}=Array("
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"{variable}_missing")
    start += len(marker)
    end = text.find(");", start)
    if end < 0:
        raise ValueError(f"{variable}_unterminated")
    return text[start:end]


def _parse_game_entries(text: str) -> list[tuple[int, int, str]]:
    body = _js_array_body(text, "game")
    entries: list[tuple[int, int, str]] = []
    for match in re.finditer(r'"(\d+)\|(\d+)\|([^"|]+)', body):
        entries.append((int(match.group(1)), int(match.group(2)), match.group(3).strip()))
    if not entries:
        raise ValueError("game_empty")
    return entries


def extract_euro_cids(text: str) -> tuple[list[int], list[int]]:
    try:
        entries = _parse_game_entries(text)
    except ValueError:
        return [], []
    cids = [cid for cid, _odds_id, _name in entries]
    seen: set[int] = set()
    duplicates: list[int] = []
    for cid in cids:
        if cid in seen and cid not in duplicates:
            duplicates.append(cid)
        seen.add(cid)
    return cids, duplicates


def parse_euro_history(text: str) -> dict[int, tuple[EuroHistoryPoint, ...]]:
    """Parse the 1x2d.js gameDetail history, grouped by euro cid.

    The source format is:
    ``var game=Array("cid|oddsId|name|...", ...);`` and
    ``var gameDetail=Array("oddsId^home|draw|away|MM-DD HH:MM|return|kelly...|YYYY;...")``.
    The year is stored at the end of each history point, so the timestamp is
    assembled from the trailing year and the in-record date/time.
    """
    game_entries = _parse_game_entries(text)
    odds_to_cid = {odds_id: cid for cid, odds_id, _name in game_entries}
    detail_body = _js_array_body(text, "gameDetail")
    detail_entries = re.findall(r'"(\d+)\^([^"]*)"', detail_body)
    if not detail_entries:
        raise ValueError("game_detail_invalid:empty")

    histories: dict[int, list[EuroHistoryPoint]] = {}
    for odds_id_text, body in detail_entries:
        odds_id = int(odds_id_text)
        cid = odds_to_cid.get(odds_id)
        if cid is None:
            continue
        segments = [segment.strip() for segment in body.split(";") if segment.strip()]
        if not segments:
            raise ValueError(f"game_detail_invalid:{odds_id}")
        points = histories.setdefault(cid, [])
        for segment in segments:
            parts = [part.strip() for part in segment.split("|")]
            if len(parts) < 8:
                raise ValueError(f"game_detail_invalid:{odds_id}")
            try:
                home = float(parts[0])
                draw = float(parts[1])
                away = float(parts[2])
                return_rate = float(parts[4])
                year = int(parts[-1])
                timestamp = datetime.strptime(
                    f"{year:04d}-{parts[3]}", "%Y-%m-%d %H:%M"
                )
                kelly = tuple(float(value) for value in parts[5:-1])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"game_detail_invalid:{odds_id}") from exc
            points.append(
                EuroHistoryPoint(
                    home=home,
                    draw=draw,
                    away=away,
                    timestamp=timestamp,
                    return_rate=return_rate,
                    kelly=kelly,
                )
            )
    return {
        cid: tuple(sorted(points, key=lambda point: point.timestamp))
        for cid, points in histories.items()
        if points
    }


def extract_entity(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for name in ("ScheduleID", "scheduleId", "scheduleID", "hometeam_cn", "homeTeam", "guestteam_cn", "guestTeam"):
        match = re.search(rf'\b{name}\s*=\s*"?([^";\r\n]+)"?', text, re.IGNORECASE)
        if match:
            clean_name = "ScheduleID" if "schedule" in name.lower() else ("hometeam_cn" if "home" in name.lower() else "guestteam_cn")
            if clean_name not in result:
                result[clean_name] = match.group(1).strip()
    return result


def _has_no_open_marker(text: str) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in NO_OPEN_MARKERS)


def _mobile_stream_rows(text: str) -> list[tuple[str, ...]]:
    """Parse the mobile AsianDetail/OuDetail stream when markdown flattens rows.

    The mobile pages often render one long markdown line containing repeated
    ``即 | home | handicap | away | MM-DD HH:MM`` sequences.  Split those
    sequences explicitly so a real stream is not mistaken for a header-only
    table.
    """
    rows: list[tuple[str, ...]] = []
    pattern = re.compile(
        r"\|\s*(即|早)\s*\|\s*([0-9.]+)\s*\|\s*([^|]+?)\s*\|\s*([0-9.]+)\s*\|\s*(\d{2}-\d{2}\s+\d{2}:\d{2})\s*\|"
    )
    for match in pattern.finditer(text):
        rows.append(tuple(part.strip() for part in match.groups()))
    return rows


def _duplicate_rows(rows: list[tuple[str, ...]]) -> list[str]:
    result: list[str] = []
    counts: dict[str, int] = {}
    for row in rows:
        joined = "|".join(row)
        result.append(joined)
        counts[joined] = counts.get(joined, 0) + 1
    return [row for row in result if counts[row] > 1]


def _table_data_rows(text: str) -> list[tuple[str, ...]]:
    """Return real data rows, not header-only tables.

    A row must have at least three populated cells and at least one numeric
    cell.  Markdown separators and HTML header rows therefore cannot satisfy
    the gate on their own.
    """
    rows: list[tuple[str, ...]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|") or set(stripped) <= set("|-: "):
            continue
        cells = tuple(cell.strip() for cell in stripped.strip("|").split("|"))
        if len(cells) < 3 or not any(cell for cell in cells):
            continue
        if not any(re.search(r"\d", cell) for cell in cells):
            continue
        rows.append(cells)

    for table_row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", text, flags=re.IGNORECASE | re.DOTALL):
        cells = tuple(
            re.sub(r"<[^>]+>", "", cell).strip()
            for cell in re.findall(
                r"<t[dh]\b[^>]*>(.*?)</t[dh]>", table_row, flags=re.IGNORECASE | re.DOTALL
            )
        )
        if len(cells) < 3 or not any(cell for cell in cells):
            continue
        if not any(re.search(r"\d", cell) for cell in cells):
            continue
        rows.append(cells)
    return rows


def _has_table(text: str) -> bool:
    return bool(_table_data_rows(text))


def _duplicate_table_rows(text: str) -> list[str]:
    return _duplicate_rows(_table_data_rows(text))


def assess_payload(
    contract: Contract,
    key: str,
    text: str,
    *,
    status: int = 200,
    url: str = "",
    match_id: str | None = None,
    home: str | None = None,
    away: str | None = None,
    raw_bytes: bytes | None = None,
    attempts: int = 1,
    fetched_at: str | None = None,
) -> EndpointAssessment:
    spec = contract.endpoint(key)
    if spec is None:
        return EndpointAssessment(
            key=key, url=url, status=status, text=text, encoding="utf-8",
            state="failed", errors=[f"unknown_endpoint:{key}"],
            raw_bytes=len(raw_bytes or b""), raw_sha256=_text_hash(raw_bytes),
            attempts=attempts, fetched_at=fetched_at or _now(),
        )

    errors: list[str] = []
    warnings: list[str] = []
    state = "ok"
    if status != 200:
        errors.append(f"http_status_{status}")

    lowered = text.lower()
    if any(marker in lowered for marker in WAF_MARKERS):
        errors.append("waf_blocked")
    if "\ufffd" in text:
        errors.append("replacement_char")

    if key == "1x2d.js":
        all_cids, duplicates = extract_euro_cids(text)
        present = set(contract.euro_cids) & set(all_cids)
        missing = sorted(set(contract.euro_cids) - present)
        missing_core = sorted(CORE_EURO_CIDS - present)
        missing_optional = sorted(set(missing) - set(missing_core))
        if len(present) < MIN_EURO_CIDS:
            errors.append(f"euro_coverage_below_floor:{len(present)}")
        if missing_core:
            errors.append("missing_euro_cid:" + ",".join(str(cid) for cid in missing_core))
        if missing_optional:
            warnings.append(
                "missing_optional_euro_cid:" + ",".join(str(cid) for cid in missing_optional)
            )
        if duplicates:
            errors.append("duplicate_cid:" + ",".join(str(cid) for cid in duplicates))
        try:
            histories = parse_euro_history(text)
        except ValueError as exc:
            errors.append(str(exc))
        else:
            history_missing = [cid for cid in contract.euro_cids if cid not in histories]
            history_missing_core = [cid for cid in history_missing if cid in CORE_EURO_CIDS]
            history_missing_optional = [
                cid for cid in history_missing if cid not in CORE_EURO_CIDS
            ]
            if history_missing_core:
                errors.append(
                    "missing_euro_history:"
                    + ",".join(str(cid) for cid in history_missing_core)
                )
            if history_missing_optional:
                warnings.append(
                    "missing_optional_euro_history:"
                    + ",".join(str(cid) for cid in history_missing_optional)
                )
        entity = extract_entity(text)
        if match_id and entity.get("ScheduleID") != str(match_id):
            errors.append("entity_mismatch")
        if home and entity.get("hometeam_cn") and entity["hometeam_cn"] != home:
            errors.append("entity_mismatch")
        if away and entity.get("guestteam_cn") and entity["guestteam_cn"] != away:
            errors.append("entity_mismatch")

    elif key == "analy.json":
        stripped = text.strip()
        if not stripped:
            errors.append("empty_required_endpoint")
            state = "failed"
        elif stripped.startswith("{"):
            try:
                payload = json.loads(text)
            except (json.JSONDecodeError, TypeError):
                errors.append("json_invalid")
                payload = None
            if isinstance(payload, dict) and payload.get("had") is None:
                state = "not_offered"
            elif isinstance(payload, (dict, list)):
                state = "ok"
            else:
                state = "failed"
                if "json_invalid" not in errors:
                    errors.append("json_shape_invalid")
        else:
            # 移动端 shijian 页面或技术统计内容
            if len(stripped) >= 50 or any(kw in text for kw in ("比赛事件", "技术统计", "暂无数据", "入球")):
                state = "ok"
            else:
                errors.append("empty_required_endpoint")
                state = "failed"

    elif spec.group in TABLE_GROUPS:
        stripped = text.strip()
        rows = _table_data_rows(text)
        if len(rows) < 2:
            mobile_rows = _mobile_stream_rows(text)
            if mobile_rows:
                rows = mobile_rows
        source_text = decode_body(raw_bytes, spec.encoding) if raw_bytes else text
        source_match = re.search(r"\b(?:scheduleId|scheduleID)\s*=\s*['\"]?(\d+)", source_text)
        source_empty = bool(
            match_id
            and source_match
            and source_match.group(1) == str(match_id)
            and re.search(r"\bvar\s+hasData\s*=\s*['\"]0['\"]\s*;", source_text)
        )
        if not stripped:
            errors.append("empty_required_endpoint")
            state = "failed"
        elif not rows:
            if _has_no_open_marker(text) or source_empty:
                state = "not_offered"
                if source_empty:
                    warnings.append(f"source_empty:hasData=0;scheduleId={match_id}")
            else:
                errors.append("empty_required_endpoint")
                state = "failed"
        else:
            duplicates = _duplicate_rows(rows)
            if duplicates:
                warnings.append(f"duplicate_source_rows:{len(duplicates)}")
            state = "failed" if errors else "ok"

    elif key == "analysis.html":
        stripped = text.strip()
        if len(stripped) < 200 and "porlet_" not in text and "Analysis" not in text and "jsonData" not in text:
            errors.append("empty_required_endpoint")
        state = "failed" if errors else "ok"

    elif key == "odds.html":
        stripped = text.strip()
        if len(stripped) < 200 and "analy_sbAllOdds" not in text and "lineupObj" not in text:
            errors.append("empty_required_endpoint")
        state = "failed" if errors else "ok"

    elif spec.group == "panorama":
        stripped = text.strip()
        if not stripped:
            errors.append("empty_required_endpoint")
        elif stripped.startswith("{") and "companies" in stripped:
            try:
                data = json.loads(text)
                if match_id and str(data.get("scheduleId", "")) != str(match_id):
                    errors.append("schedule_id_mismatch")
                if not data.get("companies"):
                    errors.append("empty_companies_list")
            except (json.JSONDecodeError, TypeError):
                errors.append("json_invalid")
        elif not _has_table(text):
            errors.append("empty_required_endpoint")
        state = "failed" if errors else "ok"

    else:
        errors.append("unhandled_endpoint_group")
        state = "failed"

    if errors:
        state = "failed"
    return EndpointAssessment(
        key=key,
        url=url,
        status=status,
        text=text,
        encoding=spec.encoding,
        state=state,
        errors=errors,
        warnings=warnings,
        raw_bytes=len(raw_bytes) if raw_bytes is not None else len(text.encode("utf-8")),
        raw_sha256=_text_hash(raw_bytes) if raw_bytes is not None else "",
        attempts=attempts,
        fetched_at=fetched_at or _now(),
    )


import argparse
import asyncio
import logging
import os
import sqlite3
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

from scrapling.spiders import Request, Spider

# Suppress Scrapling's module logger INFO noise (e.g. ItemList.to_jsonl stderr output).
logging.getLogger("scrapling").setLevel(logging.WARNING)

ROOT = Path(__file__).resolve().parents[3]
REFERER = "https://m.titan007.com/analy/Analysis/{match_id}.htm"


@dataclass(frozen=True)
class RequestPlan:
    key: str
    url: str
    tier: int = 1


def build_request_plan(contract: Contract, match_id: str) -> list[RequestPlan]:
    tier1: list[RequestPlan] = []
    tier2: list[RequestPlan] = []
    tail: list[RequestPlan] = []
    for spec in contract.endpoints:
        values = {"match_id": match_id}
        plan = RequestPlan(key=spec.key, url=spec.url_template.format(**values), tier=spec.tier)
        if spec.key == "1x2d.js":
            tail.append(plan)
        elif spec.tier == 1:
            tier1.append(plan)
        else:
            tier2.append(plan)
    return tier1 + tier2 + tail


def _session_kwargs(match_id: str, *, http1: bool = False) -> dict[str, Any]:
    kwargs: dict[str, Any] = {
        "headers": {
            "Referer": REFERER.format(match_id=match_id),
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.4 Mobile/15E148 Safari/604.1",
        },
        "timeout": 30,
    }
    if http1:
        from curl_cffi import CurlHttpVersion
        kwargs["http_version"] = CurlHttpVersion.V1_1
    return kwargs


class IngestSpider(Spider):
    name = "match-scraper-ingest"
    logging_level = logging.WARNING
    # 单并发 + 1.0~3.0s 礼貌抖动 + AutoThrottle 自适应退避。
    concurrent_requests = 1
    concurrent_requests_per_domain = 1
    autothrottle_enabled = True
    autothrottle_start_delay = 1.0
    autothrottle_target_concurrency = 1.0
    autothrottle_max_delay = 15.0
    max_blocked_retries = 0

    @property
    def download_delay(self) -> float:
        """Base 1.0s plus 0-2s jitter so requests do not form a fixed rhythm."""
        return random.uniform(1.0, 3.0)

    def __init__(
        self,
        *,
        match_id: str,
        sales_date: str,
        home: str = "",
        away: str = "",
        browser_fallback: bool = False,
        http1: bool = False,
        proxy: str | None = None,
        root: Path = ROOT,
    ) -> None:
        self.contract = load_contract(root)
        self.match_id = str(match_id)
        self.sales_date = sales_date
        self.home = home
        self.away = away
        self.browser_fallback = browser_fallback
        self.http1 = http1
        self.proxy = (
            proxy
            or os.environ.get("ALL_PROXY")
            or os.environ.get("HTTPS_PROXY")
            or os.environ.get("HTTP_PROXY")
        )
        self.root = Path(root)
        self.results: dict[str, EndpointAssessment] = {}
        self.failures: dict[str, str] = {}
        super().__init__()

    def configure_sessions(self, manager) -> None:
        from scrapling.fetchers import FetcherSession

        session_kwargs: dict[str, Any] = {
            "impersonate": "safari184_ios",
            "stealthy_headers": True,
            "timeout": 30,
            "retries": 0,
            "retry_delay": 5,
        }
        if self.proxy:
            session_kwargs["proxy"] = self.proxy
            self.logger.info("using proxy: %s", self.proxy)

        manager.add("default", FetcherSession(**session_kwargs))

    async def on_start(self, resuming: bool = False) -> None:
        self.results.clear()
        self.failures.clear()
        self.logger.info("ingest start match=%s endpoints=%s", self.match_id, len(self.contract.endpoints))

    async def start_requests(self):
        for plan in build_request_plan(self.contract, self.match_id):
            yield Request(
                plan.url,
                callback=self.parse,
                sid="default",
                meta={"key": plan.key},
                **_session_kwargs(self.match_id, http1=self.http1),
            )

    def _record_response(self, response, key: str) -> EndpointAssessment | None:
        spec = self.contract.endpoint(key)
        if spec is None:
            return None
        raw = response.body if isinstance(response.body, bytes) else str(response.body).encode()
        text = decode_body(raw, spec.encoding)
        if spec.extraction_type == "markdown":
            if spec.css_selector:
                try:
                    text = response.markdown(css_selector=spec.css_selector, main_content_only=True)
                except Exception as exc:  # extraction failure must be visible, not silent
                    self.failures[key] = f"extract_error:{type(exc).__name__}:{exc}"
                    return None
            else:
                try:
                    text = response.markdown(main_content_only=False)
                except Exception:
                    text = decode_body(raw, spec.encoding)

        result = assess_payload(
            self.contract,
            key,
            text,
            status=int(response.status),
            url=str(response.url),
            match_id=self.match_id,
            home=self.home or None,
            away=self.away or None,
            raw_bytes=raw,
            attempts=getattr(getattr(response, "request", None), "_retry_count", 0) + 1,
        )
        self.results[key] = result
        if result.errors:
            self.logger.warning("endpoint %s failed: %s", key, ", ".join(result.errors))
        return result

    async def parse(self, response):
        key = str(response.meta.get("key", ""))
        result = self._record_response(response, key)
        if result is None:
            return
        spec = self.contract.endpoint(key)
        yield result.item(self.match_id, spec.extraction_type if spec else "")

    async def _browser_fetch(self, request: Request, key: str) -> None:
        try:
            from scrapling.fetchers import StealthyFetcher

            response = await asyncio.to_thread(
                StealthyFetcher.fetch,
                request.url,
                headless=True,
                network_idle=False,
                timeout=30000,
                wait=1000,
            )
        except Exception as exc:
            self.failures[key] = f"browser_fallback_error:{type(exc).__name__}:{exc}"
            self.logger.error("endpoint %s browser fallback failed: %s", key, self.failures[key])
            return
        self._record_response(response, key)

    async def _try_http1_fallback(self, request: Request, key: str) -> bool:
        """Retry a failed HTTP/2 request once over HTTP/1.1."""
        if self.http1 or request.meta.get("http1_fallback"):
            return False
        fallback = Request(
            request.url,
            sid=request.sid or "default",
            callback=self.parse,
            meta={**request.meta, "http1_fallback": True},
            **_session_kwargs(self.match_id, http1=True),
        )
        await asyncio.sleep(random.uniform(1.0, 3.0))
        try:
            response = await self._session_manager.fetch(fallback)
        except Exception as exc:  # fallback must not hide the original failure
            self.failures[key] = f"http1_fallback_error:{type(exc).__name__}:{exc}"
            self.logger.error("endpoint %s HTTP/1.1 fallback failed: %s", key, self.failures[key])
            return False
        result = self._record_response(response, key)
        if result is None or result.errors:
            self.failures[key] = "http1_fallback_failed_validation"
            return False
        self.logger.info("endpoint %s recovered via HTTP/1.1", key)
        return True

    async def on_error(self, request: Request, error: Exception) -> None:
        key = str(request.meta.get("key", ""))
        self.failures[key] = f"{type(error).__name__}:{error}"
        self.logger.error("endpoint %s request error: %s", key, self.failures[key])
        if await self._try_http1_fallback(request, key):
            return
        if self.browser_fallback:
            await self._browser_fetch(request, key)

    def _missing_result(self, key: str, reason: str) -> EndpointAssessment:
        spec = self.contract.endpoint(key)
        return EndpointAssessment(
            key=key,
            url="",
            status=0,
            text="",
            encoding=spec.encoding if spec else "utf-8",
            state="failed",
            errors=[reason],
            attempts=0,
        )

    def _fill_missing(self) -> None:
        for key in self.contract.endpoint_keys:
            if key in self.results:
                continue
            if key in self.failures:
                self.results[key] = self._missing_result(key, f"request_error:{self.failures[key]}")
            else:
                self.results[key] = self._missing_result(key, "request_not_completed")

        if "1x2d.js" in self.results:
            entity = extract_entity(self.results["1x2d.js"].text)
            self.home = self.home or entity.get("hometeam_cn", "")
            self.away = self.away or entity.get("guestteam_cn", "")

    async def on_close(self) -> None:
        self._fill_missing()

    def build_export_items(self) -> list[dict[str, Any]]:
        self._fill_missing()
        items: list[dict[str, Any]] = []
        for key in self.contract.endpoint_keys:
            spec = self.contract.endpoint(key)
            result = self.results.get(key)
            if result is None:
                result = self._missing_result(key, "request_not_completed")
                self.results[key] = result
            items.append(result.item(self.match_id, spec.extraction_type if spec else ""))
        return items


WEEKDAY_CN = ("周一", "周二", "周三", "周四", "周五", "周六", "周日")


def _parse_titan_dt(raw: str, *, date_only: bool = False) -> str:
    """Convert Titan007 0-based month timestamp 'Y,M0,D,h,m,s' to ISO string."""
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    if len(parts) < 3:
        return ""
    try:
        year = int(parts[0])
        month = int(parts[1]) + 1
        day = int(parts[2])
        if date_only or len(parts) < 5:
            return f"{year:04d}-{month:02d}-{day:02d}"
        hour = int(parts[3])
        minute = int(parts[4])
        return f"{year:04d}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}"
    except ValueError:
        return ""


def _map_match_state(state_code: str) -> tuple[str, str]:
    """Return (ScoreRecord status enum, Chinese display status)."""
    code = state_code.strip()
    if code == "-1":
        return "completed", "已完场"
    if code == "0":
        return "not_started", "未开赛"
    if code in {"1", "2", "3", "4", "5"}:
        return "in_progress", "进行中"
    if code in {"-10", "-11", "-12", "-13", "-14"}:
        return "cancelled", "取消/延期"
    return "not_started", "未开赛"


def parse_jc_feed(text: str) -> tuple[list[dict[str, Any]], dict[str, dict[str, str]]]:
    """Deterministically parse bf_jc.txt or JcResult.aspx ($ / ! / ^ delimited)."""
    cleaned = text.lstrip("\ufeff").strip()
    if not cleaned or "$" not in cleaned:
        return [], {}
    domains = cleaned.split("$")
    league_map: dict[str, str] = {}
    for item in domains[0].split("!"):
        if not item.strip():
            continue
        fields = item.split("^")
        if len(fields) >= 4:
            lid = fields[0].strip()
            names = fields[3].split(",")
            league_map[lid] = names[0].strip() if names else lid

    jc_results: dict[str, dict[str, str]] = {}
    if len(domains) >= 3 and domains[2].strip():
        for item in domains[2].split("!"):
            if not item.strip():
                continue
            rf = item.split("^")
            if len(rf) >= 11:
                jc_results[rf[0].strip()] = {
                    "spf": rf[1].strip(),
                    "spf_odds": rf[2].strip(),
                    "rqspf": rf[3].strip(),
                    "rqspf_odds": rf[4].strip(),
                    "jqs": rf[5].strip(),
                    "bqc": rf[7].strip(),
                    "bf": rf[9].strip(),
                }

    matches: list[dict[str, Any]] = []
    for item in domains[1].split("!"):
        if not item.strip():
            continue
        f = item.split("^")
        if len(f) < 15:
            continue
        mid = f[0].strip()
        kickoff = _parse_titan_dt(f[1])
        state_code = f[3].strip()
        status_enum, status_cn = _map_match_state(state_code)
        code = f[4].strip()
        league = league_map.get(f[5].strip(), f[5].strip())
        home = f[8].split(",")[0].strip() if f[8] else ""
        away = f[10].split(",")[0].strip() if f[10] else ""
        home_score = int(f[11]) if f[11].strip().lstrip("-").isdigit() else None
        away_score = int(f[12]) if f[12].strip().lstrip("-").isdigit() else None
        home_half = int(f[13]) if f[13].strip().lstrip("-").isdigit() else None
        away_half = int(f[14]) if f[14].strip().lstrip("-").isdigit() else None
        range_raw = f[21].strip() if (len(f) > 21 and "," in f[21]) else (f[20].strip() if len(f) > 20 else "")
        range_date = _parse_titan_dt(range_raw, date_only=True)
        handicap = f[22].strip() if len(f) > 22 else ""
        record: dict[str, Any] = {
            "matchId": mid,
            "code": code,
            "league": league,
            "home": home,
            "away": away,
            "kickoff": kickoff,
            "sales_date": range_date,
            "state_code": state_code,
            "status": status_enum,
            "status_cn": status_cn,
            "handicap": handicap,
            "score": {"home": home_score, "away": away_score},
            "half_score": {"home": home_half, "away": away_half},
        }
        if mid in jc_results:
            record["jc_result"] = jc_results[mid]
        matches.append(record)
    return matches, jc_results


def _fetch_text_via_scrapling(
    url: str,
    *,
    http1: bool = False,
    proxy: str | None = None,
    referer: str = "https://jc.titan007.com/index.aspx",
    impersonate: str = "safari184_ios",
    stealthy_headers: bool = True,
    headers: dict[str, str] | None = None,
    timeout: int = 15,
) -> tuple[int, str, str]:
    """Fetch a lightweight text/stream URL using official Scrapling FetcherSession."""
    from scrapling.fetchers import FetcherSession

    resolved_proxy = (
        proxy
        or os.environ.get("ALL_PROXY")
        or os.environ.get("HTTPS_PROXY")
        or os.environ.get("HTTP_PROXY")
    )
    session_kwargs: dict[str, Any] = {
        "impersonate": impersonate,
        "stealthy_headers": stealthy_headers,
        "timeout": timeout,
        "retries": 1,
        "retry_delay": 1,
    }
    if resolved_proxy:
        session_kwargs["proxy"] = resolved_proxy

    req_headers = (
        dict(headers)
        if headers is not None
        else {
            "Referer": referer,
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.4 Mobile/15E148 Safari/604.1",
        }
    )
    req_kwargs: dict[str, Any] = {
        "headers": req_headers,
        "timeout": timeout,
    }
    if http1:
        from curl_cffi import CurlHttpVersion

        req_kwargs["http_version"] = CurlHttpVersion.V1_1

    try:
        with FetcherSession(**session_kwargs) as session:
            resp = session.get(url, **req_kwargs)
            raw = resp.body if isinstance(resp.body, bytes) else str(resp.body).encode("utf-8")
            text = raw.decode("utf-8-sig", errors="replace")
            return int(resp.status), text, ""
    except Exception as exc:
        if not http1:
            try:
                from curl_cffi import CurlHttpVersion

                req_kwargs["http_version"] = CurlHttpVersion.V1_1
                with FetcherSession(**session_kwargs) as session:
                    resp = session.get(url, **req_kwargs)
                    raw = resp.body if isinstance(resp.body, bytes) else str(resp.body).encode("utf-8")
                    text = raw.decode("utf-8-sig", errors="replace")
                    return int(resp.status), text, ""
            except Exception as exc2:
                return 0, "", f"{type(exc2).__name__}:{exc2}"
        return 0, "", f"{type(exc).__name__}:{exc}"


def _structured_error(
    mode: str,
    error_code: str,
    message: str,
    *,
    retryable: bool = True,
    suggested_action: str = "Retry with --http1 or check network connectivity",
) -> int:
    print(
        json.dumps(
            {
                "ok": False,
                "mode": mode,
                "error_code": error_code,
                "message": message,
                "retryable": retryable,
                "suggested_action": suggested_action,
            },
            ensure_ascii=False,
        )
    )
    return 1


def _atomic_write_text(path: Path, text: str) -> None:
    """Write UTF-8 text atomically via a sibling temp file + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


SCRAPER_SCHEDULE_START = "<!-- SCRAPER:SCHEDULE:START -->"
SCRAPER_SCHEDULE_END = "<!-- SCRAPER:SCHEDULE:END -->"
_AI_SECTION_RE = re.compile(r"^## (?:深度分析索引|深度分析|推荐|赛后复盘|跳过分析)\b", re.MULTILINE)


def _extract_preserved_tail(existing_text: str) -> str:
    """Preserve all AI-written sections below the scraper schedule zone."""
    if SCRAPER_SCHEDULE_END in existing_text:
        _, tail = existing_text.split(SCRAPER_SCHEDULE_END, 1)
        return tail.lstrip("\r\n")
    m = _AI_SECTION_RE.search(existing_text)
    if m:
        return existing_text[m.start():].lstrip("\r\n")
    return ""


def _parse_primary_meta_rows(lines: list[str]) -> tuple[dict[str, int], int, list[tuple[int, list[str]]]]:
    """Locate the primary schedule table in meta.md and return (col_map, id_idx, [(line_idx, cells)])."""
    col_map: dict[str, int] = {}
    id_idx = -1
    rows: list[tuple[int, list[str]]] = []
    in_table = False
    for line_idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped == SCRAPER_SCHEDULE_END:
            break
        if not stripped.startswith("|"):
            if in_table:
                break
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if all(set(c) <= set("-: ") for c in cells) and any("-" in c for c in cells):
            continue
        if not in_table:
            cand_map = {name: i for i, name in enumerate(cells)}
            cand_id = next((cand_map[k] for k in ("比赛 ID", "比赛ID") if k in cand_map), None)
            if cand_id is not None and ("主队" in cand_map or "场次编号" in cand_map):
                col_map = cand_map
                id_idx = cand_id
                in_table = True
            continue
        if id_idx < len(cells) and cells[id_idx].isdigit():
            rows.append((line_idx, cells))
    return col_map, id_idx, rows


def _existing_data_status_map(meta_path: Path, day_dir: Path) -> dict[str, str]:
    """Derive current match data status ([待进货]/[已进货]/[已推演]) from disk truth."""
    status_map: dict[str, str] = {}
    cards_dir = day_dir / "cards"
    # Legacy dates without cards/ retain [已推演] from meta.md; never retain stale [已进货] without a .db.
    if not cards_dir.is_dir() and meta_path.exists():
        try:
            col_map, id_idx, rows = _parse_primary_meta_rows(meta_path.read_text(encoding="utf-8-sig").splitlines())
            status_col_idx = col_map.get("数据状态")
            if status_col_idx is not None:
                for _, cells in rows:
                    if status_col_idx < len(cells) and cells[status_col_idx] == "[已推演]":
                        status_map[cells[id_idx]] = "[已推演]"
        except OSError:
            pass
    for db_file in day_dir.glob("*.db"):
        mid = db_file.stem
        try:
            has_db = db_file.is_file() and db_file.stat().st_size > 0
        except OSError:
            has_db = False
        if mid.isdigit() and has_db and status_map.get(mid) != "[已推演]":
            status_map[mid] = "[已进货]"
    if cards_dir.is_dir():
        for card_file in cards_dir.glob("*.yaml"):
            mid = card_file.stem
            try:
                has_card = card_file.is_file() and card_file.stat().st_size > 0
            except OSError:
                has_card = False
            if mid.isdigit() and has_card:
                status_map[mid] = "[已推演]"
    return status_map


def _existing_polymarket_map(meta_path: Path) -> dict[str, str]:
    """Read previously verified Polymarket cells from meta.md primary schedule table."""
    pm_map: dict[str, str] = {}
    if not meta_path.exists():
        return pm_map
    try:
        col_map, id_idx, rows = _parse_primary_meta_rows(meta_path.read_text(encoding="utf-8-sig").splitlines())
    except OSError:
        return pm_map
    pm_col_idx = col_map.get("Polymarket")
    if pm_col_idx is None:
        return pm_map
    for _, cells in rows:
        if pm_col_idx < len(cells):
            val = cells[pm_col_idx].strip()
            if val:
                pm_map[cells[id_idx]] = val
    return pm_map


def _existing_sporttery_goal_line_map(meta_path: Path) -> dict[str, str]:
    """Read previously cached valid integer Sporttery goalLine (±N) cells from meta.md."""
    gl_map: dict[str, str] = {}
    if not meta_path.exists():
        return gl_map
    try:
        col_map, id_idx, rows = _parse_primary_meta_rows(meta_path.read_text(encoding="utf-8-sig").splitlines())
    except OSError:
        return gl_map
    gl_col_idx = col_map.get("体彩让球")
    if gl_col_idx is None:
        return gl_map
    for _, cells in rows:
        if gl_col_idx < len(cells):
            val = cells[gl_col_idx].strip()
            if SPORTTERY_GOAL_LINE_RE.match(val):
                gl_map[cells[id_idx]] = f"{int(val):+d}"
    return gl_map


def _parse_sporttery_goal_lines(payload: Any, sales_date: str) -> dict[str, str]:
    """Extract ONLY official integer goalLine (±N) keyed by matchNumStr; physically discard all Sporttery odds."""
    if not isinstance(payload, dict):
        return {}
    value = payload.get("value")
    if not isinstance(value, dict):
        return {}
    groups = value.get("matchInfoList")
    if not isinstance(groups, list):
        return {}

    exact_date_map: dict[str, str] = {}
    undated_map: dict[str, str] = {}
    for grp in groups:
        if not isinstance(grp, dict):
            continue
        bdate = str(grp.get("businessDate") or "").strip()
        sub_list = grp.get("subMatchList")
        if not isinstance(sub_list, list):
            continue
        for item in sub_list:
            if not isinstance(item, dict):
                continue
            code = str(item.get("matchNumStr") or "").strip()
            hhad = item.get("hhad")
            if not code or not isinstance(hhad, dict):
                continue
            raw_gl = str(hhad.get("goalLine") or "").strip().replace(" ", "")
            if not SPORTTERY_GOAL_LINE_RE.match(raw_gl):
                continue
            norm_gl = f"{int(raw_gl):+d}"
            item_bdate = str(item.get("businessDate") or bdate).strip()
            if item_bdate == sales_date:
                exact_date_map[code] = norm_gl
            elif not item_bdate:
                undated_map.setdefault(code, norm_gl)
    return exact_date_map or undated_map


def _fetch_sporttery_goal_lines(
    contract: Contract,
    sales_date: str,
    *,
    http1: bool = False,
    proxy: str | None = None,
) -> tuple[dict[str, str] | None, list[str]]:
    """Fetch official Sporttery HHAD integer goalLine map (zero odds retained)."""
    status, text, err = _fetch_text_via_scrapling(
        contract.sporttery_url,
        http1=http1,
        proxy=proxy,
        impersonate="chrome",
        stealthy_headers=False,
        headers={"Referer": contract.sporttery_referer, "Accept": "application/json"},
        timeout=15,
    )
    if err or status != 200 or not text.strip():
        return None, [f"sporttery_fetch_failed:{err or f'HTTP {status}'}"]
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        return None, [f"sporttery_json_error:{exc}"]
    if not isinstance(payload, dict) or payload.get("success") is False:
        return None, [f"sporttery_api_error:{payload.get('errorMessage') if isinstance(payload, dict) else 'invalid_payload'}"]
    return _parse_sporttery_goal_lines(payload, sales_date), []


def _write_schedule_files(
    root: Path,
    sales_date: str,
    today_matches: list[dict[str, Any]],
    source_url: str,
) -> tuple[str, None]:
    day_dir = root / "data" / sales_date
    day_dir.mkdir(parents=True, exist_ok=True)
    meta_path = day_dir / "meta.md"
    existing_text = meta_path.read_text(encoding="utf-8-sig") if meta_path.exists() else ""
    preserved_tail = _extract_preserved_tail(existing_text) if existing_text else ""
    existing_status = _existing_data_status_map(meta_path, day_dir)
    existing_pm = _existing_polymarket_map(meta_path)
    existing_gl = _existing_sporttery_goal_line_map(meta_path)

    dt_obj = datetime.strptime(sales_date, "%Y-%m-%d").date()
    wk_cn = WEEKDAY_CN[dt_obj.weekday()]
    cutoff = "23:00 截止 (周末窗口)" if dt_obj.weekday() in {4, 5, 6} else "22:00 截止 (工作日窗口)"
    now_hm = datetime.now().strftime("%Y-%m-%d %H:%M")

    if today_matches:
        seq_str = f"{today_matches[0]['code']} ～ {today_matches[-1]['code']}（共 {len(today_matches)} 场）"
    else:
        seq_str = "无"

    meta_lines = [
        SCRAPER_SCHEDULE_START,
        f"# {sales_date} 竞彩足球赛程与【推演源数据】总览 (meta.md)",
        "",
        f"- **销售日期**：{sales_date} ({wk_cn})",
        f"- **赛事总场次**：{len(today_matches)} 场" + ("（今日无开售赛事）" if not today_matches else ""),
        f"- **场次序列**：{seq_str}",
        f"- **体彩销售窗口**：至 {cutoff}",
        f"- **更新时间**：{now_hm} (实时拉取)",
        f"- **数据源**：Scrapling `ingest_spider.py --mode schedule` 抓取 `{source_url}`，状态 `200`，`impersonate: \"safari184_ios\"`；内存流式解析",
        "",
        "---",
        "",
        "## 今日全量赛程与【推演源数据】索引表",
        "",
        "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket | 体彩让球 |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    if today_matches:
        for m in today_matches:
            mid = m["matchId"]
            d_state = existing_status.get(mid, "[待进货]")
            pm_val = existing_pm.get(mid, "[待核验]")
            gl_val = str(m.get("sporttery_goal_line") or "").strip() or existing_gl.get(mid, "[待同步]")
            st_display = (
                f"{m['status_cn']} ({m['score']['home']}:{m['score']['away']})"
                if m["status"] == "completed" and m["score"]["home"] is not None
                else m["status_cn"]
            )
            meta_lines.append(
                f"| {m['code']} | {mid} | {m['league']} | {m['home']} | {m['away']} | {m['kickoff']} | {st_display} | {d_state} | {pm_val} | {gl_val} |"
            )
    else:
        meta_lines.append(f"| `[官方未开盘]` | - | - | - | - | - | 今日{wk_cn}无开售场次 | `[今日无赛程]` | - | - |")
    meta_lines.append(SCRAPER_SCHEDULE_END)

    schedule_block = "\n".join(meta_lines) + "\n"
    full_meta = (
        f"{schedule_block}\n{preserved_tail.rstrip()}\n" if preserved_tail.strip() else schedule_block
    )
    _atomic_write_text(meta_path, full_meta)
    return str(meta_path), None


def _update_meta_scores(
    root: Path,
    sales_date: str,
    score_map: dict[str, dict[str, Any]],
    *,
    meta_path: Path | None = None,
) -> bool:
    target_meta = meta_path or (root / "data" / sales_date / "meta.md")
    if not target_meta.exists() or not score_map:
        return False
    lines = target_meta.read_text(encoding="utf-8-sig").splitlines()
    col_map, id_idx, rows = _parse_primary_meta_rows(lines)
    status_idx = col_map.get("状态")
    if status_idx is None:
        return False
    changed = False
    for line_idx, cells in rows:
        mid = cells[id_idx]
        if mid in score_map and status_idx < len(cells):
            rec = score_map[mid]
            hs = rec.get("half_score") or {}
            ht_suffix = (
                f", 半{hs['home']}:{hs['away']}"
                if hs.get("home") is not None and hs.get("away") is not None
                else ""
            )
            new_state = (
                f"已完场 ({rec['score']['home']}:{rec['score']['away']}{ht_suffix})"
                if rec["status"] == "completed" and rec["score"]["home"] is not None
                else rec.get("status_cn", cells[status_idx])
            )
            if cells[status_idx] != new_state:
                cells[status_idx] = new_state
                lines[line_idx] = "| " + " | ".join(cells) + " |"
                changed = True
    if changed:
        _atomic_write_text(target_meta, "\n".join(lines) + "\n")
    return changed


def _verify_sqlite_invariants(db_path: Path, expected_match_id: str = "") -> tuple[dict[str, Any], list[str]]:
    """Verify 7-table SQLite single-file, identity, row-floor, and schema invariants."""
    expected_tables = ("球队基本情况", "欧指", "欧指变盘", "亚盘", "亚盘变盘", "大小球", "大小球变盘")
    failed: list[str] = []
    if not db_path.is_file() or db_path.stat().st_size <= 0:
        return {"db_path": str(db_path)}, ["db_missing_or_empty"]
    wal_exists = Path(f"{db_path}-wal").exists()
    shm_exists = Path(f"{db_path}-shm").exists()
    if wal_exists or shm_exists:
        failed.append("sqlite_sidecars_present")

    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        jmode = str(conn.execute("PRAGMA journal_mode").fetchone()[0]).lower()
        if jmode != "delete":
            failed.append(f"sqlite_journal_mode:{jmode}")
        integrity = str(conn.execute("PRAGMA integrity_check").fetchone()[0]).lower()
        if integrity != "ok":
            failed.append(f"sqlite_integrity_check:{integrity}")
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        }
        views = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='view'").fetchone()[0]
        if tables != set(expected_tables):
            failed.append(f"sqlite_tables:{sorted(tables)}")
        if views != 0:
            failed.append(f"sqlite_view_count:{views}")
        if tables != set(expected_tables):
            return {"db_path": str(db_path), "tables": sorted(tables)}, failed

        counts = {
            t: int(conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0])
            for t in expected_tables
        }
        for t, cnt in counts.items():
            if cnt <= 0:
                failed.append(f"empty_table:{t}")

        union_sql = " UNION ALL ".join(f'SELECT "比赛ID" FROM "{t}"' for t in expected_tables)
        distinct_ids = [str(r[0]) for r in conn.execute(f"SELECT DISTINCT \"比赛ID\" FROM ({union_sql})").fetchall()]
        if len(distinct_ids) != 1:
            failed.append(f"final_identity_match:{distinct_ids}")
        elif expected_match_id and distinct_ids[0] != str(expected_match_id):
            failed.append(f"match_id_mismatch:{distinct_ids[0]}!={expected_match_id}")

        if counts["欧指"] < MIN_EURO_CIDS:
            failed.append(f"euro_rows_floor:{counts['欧指']}")
        anchors = int(
            conn.execute(
                'SELECT COUNT(DISTINCT "机构编号") FROM "欧指" WHERE "机构编号" IN (80, 545, 281, 177)'
            ).fetchone()[0]
        )
        if anchors != 4:
            failed.append(f"euro_core_anchors:{anchors}")
        bad_sources = int(
            conn.execute('SELECT COUNT(*) FROM "欧指变盘" WHERE "来源端点" <> \'1x2d.js\'').fetchone()[0]
        )
        if bad_sources != 0:
            failed.append(f"euro_history_sources:{bad_sources}")
        for tbl, key in (("亚盘", "asian_rows"), ("大小球", "ou_rows")):
            distinct_cids = int(conn.execute(f'SELECT COUNT(DISTINCT "机构编号") FROM "{tbl}"').fetchone()[0])
            if not (1 <= counts[tbl] <= 7) or counts[tbl] != distinct_cids:
                failed.append(f"{key}:{counts[tbl]}/{distinct_cids}")
        team_cols = len(conn.execute("PRAGMA table_info('球队基本情况')").fetchall())
        if team_cols != 14:
            failed.append(f"team_info_cols:{team_cols}")
        info_cnt = int(
            conn.execute('SELECT COUNT(*) FROM "球队基本情况" WHERE "数据类型" = \'比赛信息\'').fetchone()[0]
        )
        bad_types = int(
            conn.execute(
                'SELECT COUNT(*) FROM "球队基本情况" WHERE "数据类型" NOT IN (\'比赛信息\', \'阵容\', \'伤停\')'
            ).fetchone()[0]
        )
        if info_cnt != 1 or bad_types != 0:
            failed.append(f"team_info_types:info={info_cnt},bad={bad_types}")
        else:
            info_row = conn.execute(
                'SELECT "竞彩编号", "联赛", "主队", "客队", "开球时间", "销售日" '
                'FROM "球队基本情况" WHERE "数据类型" = \'比赛信息\''
            ).fetchone()
            invalid_tokens = {"-", "--", "未开赛", "已完场", "[待进货]", "[已进货]", "[已推演]", "[官方未开盘]", "无", "NULL"}
            mno, lg, home, away, ko, sdate = [("" if v is None else str(v)) for v in info_row]
            for label, val, allow_digits in (
                ("match_no", mno, True),
                ("league", lg, False),
                ("home_team", home, False),
                ("away_team", away, False),
            ):
                if not val or val != val.strip() or val in invalid_tokens or (not allow_digits and val.isdigit()):
                    failed.append(f"team_info_meta_invalid:{label}={val!r}")
            if home and home == away:
                failed.append(f"team_info_meta_invalid:home_equals_away={home!r}")
            for label, val, pattern, fmt in (
                ("kickoff_at", ko, r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", "%Y-%m-%d %H:%M"),
                ("sales_date", sdate, r"\d{4}-\d{2}-\d{2}", "%Y-%m-%d"),
            ):
                if not re.fullmatch(pattern, val):
                    failed.append(f"team_info_meta_invalid:{label}={val!r}")
                else:
                    try:
                        datetime.strptime(val, fmt)
                    except ValueError:
                        failed.append(f"team_info_meta_invalid:{label}={val!r}")
        return {
            "db_path": str(db_path),
            "journal_mode": jmode,
            "integrity_check": integrity,
            "match_ids": distinct_ids,
            "counts": counts,
            "euro_core_anchors": anchors,
            "team_info_cols": team_cols,
        }, failed
    finally:
        conn.close()


def run_verify_db_mode(db_path_str: str, expected_match_id: str) -> int:
    """Deterministic local SQLite GATE_FINAL check eliminating stdout-only silent-pass risk."""
    db_path = Path(db_path_str)
    try:
        summary, failed = _verify_sqlite_invariants(db_path, expected_match_id=expected_match_id)
    except sqlite3.Error as exc:
        print(
            json.dumps(
                {
                    "ok": False,
                    "mode": "verify-db",
                    "db_path": str(db_path),
                    "error": f"sqlite_error:{exc}",
                },
                ensure_ascii=False,
            )
        )
        return 1
    payload = {
        "ok": len(failed) == 0,
        "mode": "verify-db",
        "violations": len(failed),
        "failed_checks": failed,
        **summary,
    }
    print(json.dumps(payload, ensure_ascii=False))
    return 0 if not failed else 1


def run_sync_status_mode(args: argparse.Namespace, root: Path) -> int:
    """Offline single-writer sync of data/{sales_date}/meta.md 数据状态 from .db and cards/*.yaml."""
    meta_path = _resolve_meta_path(args, root)
    day_dir = meta_path.parent
    if not meta_path.exists():
        return _structured_error(
            "sync-status",
            "ERR_META_NOT_FOUND",
            f"meta.md not found for sales date '{args.sales_date}' at {meta_path}",
            retryable=False,
            suggested_action=f"Run --mode schedule --sales-date {args.sales_date} first",
        )
    status_map = _existing_data_status_map(meta_path, day_dir)
    lines = meta_path.read_text(encoding="utf-8-sig").splitlines()
    col_map, id_idx, rows = _parse_primary_meta_rows(lines)
    status_col_idx = col_map.get("数据状态")
    changed = False
    updated_rows: dict[str, dict[str, str]] = {}
    if status_col_idx is not None:
        for line_idx, cells in rows:
            mid = cells[id_idx]
            if status_col_idx < len(cells):
                target_state = status_map.get(mid, "[待进货]")
                if cells[status_col_idx] != target_state:
                    updated_rows[mid] = {"from": cells[status_col_idx], "to": target_state}
                    cells[status_col_idx] = target_state
                    lines[line_idx] = "| " + " | ".join(cells) + " |"
                    changed = True
    if changed and not args.no_write:
        _atomic_write_text(meta_path, "\n".join(lines) + "\n")
    print(
        json.dumps(
            {
                "ok": True,
                "mode": "sync-status",
                "sales_date": args.sales_date,
                "meta_path": str(meta_path),
                "changed": changed,
                "updated_count": len(updated_rows),
                "updated": updated_rows,
            },
            ensure_ascii=False,
        )
    )
    return 0


def run_schedule_mode(args: argparse.Namespace, contract: Contract, root: Path) -> int:
    ts = int(time.time() * 1000)
    base_url = contract.base_urls.get("schedule", "https://jc.titan007.com/xml/bf_jc.txt")
    url = f"{base_url}?{ts}"
    status, text, err = _fetch_text_via_scrapling(url, http1=args.http1, proxy=args.proxy)
    if err or status != 200:
        return _structured_error(
            "schedule",
            "HTTP_FETCH_FAILED",
            err or f"HTTP status {status}",
            retryable=True,
            suggested_action="Retry with --http1 or --browser-fallback",
        )
    if any(m in text.lower() for m in WAF_MARKERS):
        return _structured_error(
            "schedule",
            "WAF_BLOCKED",
            "Cloudflare or WAF challenge detected on schedule feed",
            retryable=True,
            suggested_action="Retry with --http1 or check proxy",
        )
    matches, _ = parse_jc_feed(text)
    if not matches and "$" not in text:
        return _structured_error(
            "schedule",
            "EMPTY_OR_INVALID_FEED",
            "bf_jc.txt returned empty or malformed content",
            retryable=True,
        )

    dt_obj = datetime.strptime(args.sales_date, "%Y-%m-%d").date()
    wk_prefix = WEEKDAY_CN[dt_obj.weekday()]
    today_matches = [
        m
        for m in matches
        if m["sales_date"] == args.sales_date
        or (not m["sales_date"] and m["code"].startswith(wk_prefix))
    ]

    pm_path = root / "data" / args.sales_date / "meta.md"
    existing_gl = _existing_sporttery_goal_line_map(pm_path)
    sporttery_map: dict[str, str] | None = None
    sporttery_warnings: list[str] = []
    if today_matches and not getattr(args, "no_sporttery", False):
        sporttery_map, sporttery_warnings = _fetch_sporttery_goal_lines(
            contract, args.sales_date, http1=args.http1, proxy=args.proxy
        )
    for m in today_matches:
        if sporttery_map is not None:
            m["sporttery_goal_line"] = sporttery_map.get(m["code"], "[未开盘]")
        else:
            m["sporttery_goal_line"] = existing_gl.get(m["matchId"], "[待同步]")

    meta_written = None
    journal_written = None
    if not args.no_write:
        meta_written, journal_written = _write_schedule_files(
            root, args.sales_date, today_matches, url
        )

    current_pm = _existing_polymarket_map(pm_path)
    for m in today_matches:
        m["polymarket"] = current_pm.get(m["matchId"], "[待核验]")
    unresolved = [
        m
        for m in today_matches
        if m["polymarket"] in {"", "[待核验]", "[链接未核验]"}
    ]
    pm_candidates: list[dict[str, Any]] = []
    pm_warnings: list[str] = []
    if unresolved and not args.no_polymarket:
        pm_candidates, pm_warnings = _fetch_polymarket_candidates_for_matches(
            unresolved, http1=args.http1, proxy=args.proxy
        )

    print(
        json.dumps(
            {
                "ok": True,
                "mode": "schedule",
                "sales_date": args.sales_date,
                "count": len(today_matches),
                "meta_path": meta_written,
                "journal_path": journal_written,
                "matches": today_matches,
                "sporttery_resolved_count": sum(
                    1 for m in today_matches if SPORTTERY_GOAL_LINE_RE.match(str(m.get("sporttery_goal_line") or ""))
                ),
                "sporttery_warnings": sporttery_warnings,
                "polymarket_resolved_count": len(today_matches) - len(unresolved),
                "polymarket_unresolved_ids": [m["matchId"] for m in unresolved],
                "polymarket_candidates": pm_candidates,
                "polymarket_warnings": pm_warnings,
            },
            ensure_ascii=False,
        )
    )
    return 0


def _fallback_mobile_score(
    match_id: str, contract: Contract, *, http1: bool = False, proxy: str | None = None
) -> dict[str, Any] | None:
    base = contract.base_urls.get("analysis", "https://m.titan007.com/analy/Analysis")
    url = f"{base}/{match_id}.htm"
    status, text, err = _fetch_text_via_scrapling(
        url, http1=http1, proxy=proxy, referer=REFERER.format(match_id=match_id)
    )
    if err or status != 200 or not text:
        return None
    plain = re.sub(r"<[^>]+>", " ", text)
    # Strip ISO/CN dates (YYYY-MM-DD / YYYY-M-D) and clock times (HH:MM) before matching football scores
    cleaned = re.sub(r"\b(?:19|20)\d{2}\s*[-/]\s*\d{1,2}(?:\s*[-/]\s*\d{1,2})?\b", " ", plain)
    cleaned = re.sub(r"\b\d{1,2}:\d{2}(?::\d{2})?\b", " ", cleaned)
    score_m = re.search(r"(?<!\d)(\d{1,2})\s*[-:]\s*(\d{1,2})(?!\d)", cleaned)
    if score_m and (int(score_m.group(1)) > 19 or int(score_m.group(2)) > 19):
        score_m = None
    done = any(k in plain for k in ("完场", "已完场", "FT"))
    return {
        "matchId": str(match_id),
        "status": "completed" if (done and score_m) else "not_started",
        "status_cn": "已完场" if (done and score_m) else "未完场",
        "score": {
            "home": int(score_m.group(1)) if score_m else None,
            "away": int(score_m.group(2)) if score_m else None,
        },
        "half_score": {"home": None, "away": None},
        "source": "mobile_analysis_fallback",
    }


def run_scores_mode(args: argparse.Namespace, contract: Contract, root: Path) -> int:
    target_ids: list[str] = []
    if args.match_ids:
        target_ids = [m.strip() for m in args.match_ids.split(",") if m.strip()]
    else:
        meta_path = _resolve_meta_path(args, root)
        if getattr(args, "meta_path", "") and str(args.meta_path).strip() and not meta_path.exists():
            return _structured_error(
                "scores",
                "ERR_META_NOT_FOUND",
                f"--meta-path file not found: {meta_path}",
                retryable=False,
            )
        if meta_path.exists():
            _, id_idx, rows = _parse_primary_meta_rows(meta_path.read_text(encoding="utf-8-sig").splitlines())
            target_ids = [cells[id_idx] for _, cells in rows]

    ts = int(time.time() * 1000)
    sched_url = f"{contract.base_urls.get('schedule', 'https://jc.titan007.com/xml/bf_jc.txt')}?{ts}"
    status, text, _ = _fetch_text_via_scrapling(sched_url, http1=args.http1, proxy=args.proxy)
    by_id: dict[str, dict[str, Any]] = {}
    date_matches: list[dict[str, Any]] = []
    sources_used: list[str] = []
    if status == 200 and "$" in text:
        parsed, _ = parse_jc_feed(text)
        sources_used.append("bf_jc.txt")
        for m in parsed:
            by_id[m["matchId"]] = m
            if m["sales_date"] == args.sales_date:
                date_matches.append(m)

    need_history = (not target_ids and not date_matches) or any(
        mid not in by_id or by_id[mid]["status"] != "completed" for mid in target_ids
    )
    if need_history:
        jc_base = contract.base_urls.get("jc_result", "https://jc.titan007.com/handle/JcResult.aspx")
        hist_url = f"{jc_base}?d={args.sales_date}&{ts}"
        h_status, h_text, _ = _fetch_text_via_scrapling(hist_url, http1=args.http1, proxy=args.proxy)
        if h_status == 200 and "$" in h_text:
            h_parsed, _ = parse_jc_feed(h_text)
            sources_used.append("JcResult.aspx")
            for m in h_parsed:
                by_id[m["matchId"]] = m
                if m["sales_date"] == args.sales_date and m["matchId"] not in {
                    dm["matchId"] for dm in date_matches
                }:
                    date_matches.append(m)

    if target_ids:
        records: list[dict[str, Any]] = []
        for mid in target_ids:
            if mid in by_id:
                records.append(by_id[mid])
            else:
                fb = _fallback_mobile_score(mid, contract, http1=args.http1, proxy=args.proxy)
                if fb is not None:
                    sources_used.append("mobile_analysis_fallback")
                    records.append(fb)
                    by_id[mid] = fb
    else:
        records = date_matches

    if not records and not sources_used:
        return _structured_error(
            "scores",
            "ERR_SCORE_SOURCE_EXHAUSTED",
            f"Unable to retrieve scores for {args.sales_date}",
            retryable=True,
            suggested_action="Retry with --http1 or verify --sales-date YYYY-MM-DD",
        )

    meta_updated = False
    if not args.no_write:
        meta_updated = _update_meta_scores(
            root, args.sales_date, by_id, meta_path=_resolve_meta_path(args, root)
        )

    payload: dict[str, Any] = {
        "ok": True,
        "mode": "scores",
        "sales_date": args.sales_date,
        "count": len(records),
        "completed_count": sum(1 for r in records if r.get("status") == "completed"),
        "sources": list(dict.fromkeys(sources_used)),
        "meta_updated": meta_updated,
    }
    if not getattr(args, "quiet", False):
        payload["records"] = records
    print(json.dumps(payload, ensure_ascii=False))
    return 0


POLYMARKET_GAMMA_BASE = "https://gamma-api.polymarket.com"
POLYMARKET_GAMES_TAG_ID = "100639"
POLYMARKET_EVENT_URL_PREFIX = "https://polymarket.com/event/"
POLYMARKET_STATUS_TAGS = frozenset({"[官方未开盘]", "[已关闭/不可交易]", "[链接未核验]", "[待核验]"})
POLYMARKET_AUX_SUFFIX_RE = re.compile(
    r"(?:-more-markets|-exact-score|-halftime-result|-second-half-result"
    r"|-total-corners|-first-to-score|-player-props|-both-teams-to-score"
    r"|-total-goals|-spread|-btts|-draw-no-bet)$",
    re.IGNORECASE,
)


def _fetch_polymarket_json(
    url: str, *, http1: bool = False, proxy: str | None = None
) -> tuple[int, Any, str]:
    """Fetch JSON from Polymarket Gamma API via Scrapling FetcherSession."""
    status, text, err = _fetch_text_via_scrapling(
        url,
        http1=http1,
        proxy=proxy,
        impersonate="chrome",
        stealthy_headers=False,
        headers={"Accept": "application/json"},
        timeout=25,
    )
    if err or status != 200 or not text.strip():
        return status, None, err or f"HTTP {status}"
    try:
        return status, json.loads(text), ""
    except json.JSONDecodeError as exc:
        return status, None, f"JSONDecodeError:{exc}"


def _resolve_meta_path(args: argparse.Namespace, root: Path) -> Path:
    """Resolve explicit --meta-path override when given, else default data/{sales_date}/meta.md."""
    raw = str(getattr(args, "meta_path", "") or "").strip()
    return Path(raw) if raw else root / "data" / args.sales_date / "meta.md"


def _derive_polymarket_utc_dates(args: argparse.Namespace, root: Path) -> list[str]:
    """Resolve UTC YYYY-MM-DD dates from --utc-dates or meta.md kickoffs (UTC+8 -> UTC)."""
    raw_dates = str(getattr(args, "utc_dates", "") or "").strip()
    if raw_dates:
        out: list[str] = []
        for token in raw_dates.split(","):
            val = token.strip()
            if val:
                datetime.strptime(val, "%Y-%m-%d")
                if val not in out:
                    out.append(val)
        return sorted(out) or [args.sales_date]

    target_ids = {
        mid.strip()
        for mid in str(getattr(args, "match_ids", "") or "").split(",")
        if mid.strip()
    }
    meta_path = _resolve_meta_path(args, root)
    utc_dates: set[str] = set()
    if meta_path.exists():
        try:
            col_map, id_idx, rows = _parse_primary_meta_rows(
                meta_path.read_text(encoding="utf-8-sig").splitlines()
            )
            ko_idx = next(
                (col_map[k] for k in ("开球时间", "开球时间（北京时间）") if k in col_map),
                None,
            )
            if ko_idx is not None:
                for _, cells in rows:
                    if target_ids and cells[id_idx] not in target_ids:
                        continue
                    if ko_idx < len(cells):
                        raw_ko = cells[ko_idx].strip()
                        try:
                            dt_bj = datetime.strptime(raw_ko, "%Y-%m-%d %H:%M")
                            utc_dates.add((dt_bj - timedelta(hours=8)).strftime("%Y-%m-%d"))
                        except ValueError:
                            continue
        except OSError:
            pass
    return sorted(utc_dates) if utc_dates else [args.sales_date]


def _normalize_polymarket_event(ev: dict[str, Any]) -> dict[str, Any] | None:
    """Project one Gamma event to compact main-market metadata, dropping sub-market suffixes."""
    slug = str(ev.get("slug") or "").strip()
    if not slug or POLYMARKET_AUX_SUFFIX_RE.search(slug):
        return None
    teams: list[dict[str, str]] = []
    for t in ev.get("teams") or []:
        if isinstance(t, dict):
            teams.append(
                {
                    "name": str(t.get("name") or ""),
                    "ordering": str(t.get("ordering") or ""),
                }
            )
    tags = [
        str(t.get("slug") or "")
        for t in (ev.get("tags") or [])
        if isinstance(t, dict) and t.get("slug")
    ]
    return {
        "slug": slug,
        "url": f"{POLYMARKET_EVENT_URL_PREFIX}{slug}",
        "title": str(ev.get("title") or ""),
        "startTime": str(ev.get("startTime") or ""),
        "active": bool(ev.get("active")),
        "closed": bool(ev.get("closed")),
        "teams": teams,
        "tags": tags,
    }


def _search_polymarket_by_query(
    seen: dict[str, dict[str, Any]],
    query: str,
    events_tag: str,
    *,
    events_status: str = "active",
    http1: bool = False,
    proxy: str | None = None,
) -> tuple[int, list[str]]:
    """Query Gamma /public-search across pages and populate seen[slug]."""
    pages_fetched = 0
    errors: list[str] = []
    for page in range(1, 7):
        q_params: dict[str, Any] = {
            "q": query,
            "limit_per_type": 50,
            "page": page,
        }
        if events_status and events_status != "all":
            q_params["events_status"] = events_status
        if events_tag:
            q_params["events_tag"] = events_tag
        _, payload, err = _fetch_polymarket_json(
            f"{POLYMARKET_GAMMA_BASE}/public-search?{urlencode(q_params)}",
            http1=http1,
            proxy=proxy,
        )
        pages_fetched += 1
        if err or not isinstance(payload, dict):
            errors.append(f"q={query} page={page}: {err or 'invalid payload'}")
            break
        for ev in payload.get("events") or []:
            if isinstance(ev, dict):
                norm = _normalize_polymarket_event(ev)
                if norm:
                    seen[norm["slug"]] = norm
        if not (payload.get("pagination") or {}).get("hasMore"):
            break
        if page == 6:
            errors.append(f"PAGINATION_TRUNCATED: q={query} reached max page 6 with hasMore=true")
    return pages_fetched, errors


def _parse_polymarket_utc_start(raw: Any) -> datetime | None:
    """Parse Polymarket startTime ISO string into naive UTC datetime."""
    text = str(raw or "").strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def _fetch_polymarket_candidates_for_matches(
    matches: list[dict[str, Any]],
    *,
    http1: bool = False,
    proxy: str | None = None,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Pre-fetch kickoff-aligned (±30 min) Polymarket main-event candidates during Stage 0."""
    utc_dates: set[str] = set()
    target_dts: list[datetime] = []
    for m in matches:
        raw_ko = str(m.get("kickoff") or "").strip()
        try:
            dt_utc = datetime.strptime(raw_ko, "%Y-%m-%d %H:%M") - timedelta(hours=8)
        except ValueError:
            continue
        utc_dates.add(dt_utc.strftime("%Y-%m-%d"))
        target_dts.append(dt_utc)

    if not utc_dates:
        return [], []

    seen: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []
    for d in sorted(utc_dates):
        _, errs = _search_polymarket_by_query(
            seen, d, "soccer", http1=http1, proxy=proxy
        )
        warnings.extend(errs)

    filtered: list[dict[str, Any]] = []
    for ev in seen.values():
        ev_dt = _parse_polymarket_utc_start(ev.get("startTime"))
        if ev_dt is not None:
            if any(abs((ev_dt - t_dt).total_seconds()) <= 1800 for t_dt in target_dts):
                filtered.append(ev)
        elif str(ev.get("startTime") or "")[:10] in utc_dates:
            filtered.append(ev)
    return sorted(filtered, key=lambda e: (e["startTime"], e["slug"])), warnings


def _format_polymarket_cell(raw_val: str, home: str, away: str) -> str:
    """Validate and format a Polymarket URL, markdown link, or status tag for meta.md."""
    val = str(raw_val).strip()
    if val in POLYMARKET_STATUS_TAGS:
        return val
    if val.startswith(POLYMARKET_EVENT_URL_PREFIX) and len(val) > len(POLYMARKET_EVENT_URL_PREFIX) and "|" not in val:
        label = f"{home} vs {away}".strip() if (home or away) else val
        return f"[{label}]({val})"
    if re.fullmatch(r"\[[^\]|]+\]\(https://polymarket\.com/event/[^\s)|]+\)", val):
        return val
    raise ValueError(f"Unsupported Polymarket cell value: {val!r}")


def _parse_sync_polymarket_arg(raw_arg: str) -> dict[str, str]:
    """Parse --sync-polymarket from JSON object or shell-safe 'matchId=value,...' pairs."""
    text = str(raw_arg or "").strip()
    if text.startswith("{"):
        parsed = json.loads(text)
        if not isinstance(parsed, dict):
            raise ValueError("--sync-polymarket JSON must be an object")
        return {str(k).strip(): str(v).strip() for k, v in parsed.items()}
    mapping: dict[str, str] = {}
    for token in re.split(r"[,;]+", text):
        part = token.strip()
        if not part:
            continue
        if "=" not in part:
            raise ValueError(f"Expected matchId=value pair, got {part!r}")
        k, v = part.split("=", 1)
        mapping[k.strip()] = v.strip()
    if not mapping:
        raise ValueError("Empty --sync-polymarket mapping")
    return mapping


def run_sync_polymarket_mode(args: argparse.Namespace, root: Path) -> int:
    """Persist verified Polymarket links/status tags into meta.md Column 9 cleanly."""
    try:
        mapping = _parse_sync_polymarket_arg(args.sync_polymarket)
    except (json.JSONDecodeError, ValueError) as exc:
        return _structured_error(
            "sync-polymarket",
            "ERR_INVALID_JSON",
            f"Invalid --sync-polymarket mapping (use JSON object or 'id=url_or_status,...'): {exc}",
            retryable=False,
        )

    meta_path = _resolve_meta_path(args, root)
    if not meta_path.exists():
        return _structured_error(
            "sync-polymarket",
            "ERR_META_NOT_FOUND",
            f"meta.md not found for sales date '{args.sales_date}' at {meta_path}",
            retryable=False,
            suggested_action=f"Run --mode schedule --sales-date {args.sales_date} first",
        )

    lines = meta_path.read_text(encoding="utf-8-sig").splitlines()
    col_map, id_idx, rows = _parse_primary_meta_rows(lines)
    if not col_map:
        return _structured_error(
            "sync-polymarket",
            "ERR_NO_SCHEDULE_TABLE",
            f"Primary schedule table not found in {meta_path}",
            retryable=False,
        )

    # Upgrade legacy 8-column header if needed.
    if "Polymarket" not in col_map and rows:
        hdr_idx = rows[0][0] - 2
        sep_idx = rows[0][0] - 1
        if hdr_idx >= 0 and lines[hdr_idx].strip().startswith("|") and lines[sep_idx].strip().startswith("|"):
            lines[hdr_idx] = lines[hdr_idx].rstrip(" |") + " | Polymarket |"
            lines[sep_idx] = lines[sep_idx].rstrip(" |") + " | :--- |"
            col_map, id_idx, rows = _parse_primary_meta_rows(lines)

    pm_idx = col_map.get("Polymarket")
    home_idx = col_map.get("主队")
    away_idx = col_map.get("客队")
    if pm_idx is None:
        return _structured_error(
            "sync-polymarket",
            "ERR_MISSING_POLYMARKET_COLUMN",
            "Unable to locate or create Polymarket column in meta.md",
            retryable=False,
        )

    changed = False
    updated: dict[str, dict[str, str]] = {}
    for line_idx, cells in rows:
        mid = cells[id_idx]
        if mid not in mapping:
            if len(cells) <= pm_idx:
                while len(cells) <= pm_idx:
                    cells.append("[待核验]")
                lines[line_idx] = "| " + " | ".join(cells) + " |"
                changed = True
            continue
        home = cells[home_idx] if home_idx is not None and home_idx < len(cells) else ""
        away = cells[away_idx] if away_idx is not None and away_idx < len(cells) else ""
        try:
            new_cell = _format_polymarket_cell(str(mapping[mid]), home, away)
        except ValueError as exc:
            return _structured_error(
                "sync-polymarket",
                "ERR_INVALID_POLYMARKET_VALUE",
                f"matchId={mid}: {exc}",
                retryable=False,
            )
        while len(cells) <= pm_idx:
            cells.append("[待核验]")
        old_cell = cells[pm_idx]
        if old_cell != new_cell:
            cells[pm_idx] = new_cell
            lines[line_idx] = "| " + " | ".join(cells) + " |"
            updated[mid] = {"from": old_cell, "to": new_cell}
            changed = True

    if changed and not args.no_write:
        _atomic_write_text(meta_path, "\n".join(lines) + "\n")

    print(
        json.dumps(
            {
                "ok": True,
                "mode": "sync-polymarket",
                "sales_date": args.sales_date,
                "meta_path": str(meta_path),
                "changed": changed,
                "updated_count": len(updated),
                "updated": updated,
            },
            ensure_ascii=False,
        )
    )
    return 0


def run_polymarket_mode(args: argparse.Namespace, root: Path) -> int:
    """Fast 2-tier Polymarket Gamma event lookup (/public-search primary, /events fallback)."""
    explicit_meta = str(getattr(args, "meta_path", "") or "").strip()
    if explicit_meta and not str(getattr(args, "utc_dates", "") or "").strip():
        resolved_meta = _resolve_meta_path(args, root)
        if not resolved_meta.exists():
            return _structured_error(
                "polymarket",
                "ERR_META_NOT_FOUND",
                f"--meta-path file not found: {resolved_meta}",
                retryable=False,
            )
    try:
        utc_dates = _derive_polymarket_utc_dates(args, root)
    except ValueError as exc:
        return _structured_error(
            "polymarket",
            "ERR_INVALID_UTC_DATE",
            f"Invalid --utc-dates value: {exc}",
            retryable=False,
            suggested_action="Pass --utc-dates as comma-separated YYYY-MM-DD",
        )

    seen: dict[str, dict[str, Any]] = {}
    pages_fetched = 0
    errors: list[str] = []
    series_arg = str(getattr(args, "series_id", "") or "").strip()
    query_arg = str(getattr(args, "query", "") or "").strip()
    events_tag = str(getattr(args, "events_tag", "soccer") or "").strip()

    events_status = str(getattr(args, "events_status", "active") or "active").strip().lower()

    if series_arg:
        series_ids = [s.strip() for s in series_arg.split(",") if s.strip()]
        for sid in series_ids:
            for d in utc_dates:
                for offset in (0, 50, 100, 150):
                    raw_params: dict[str, Any] = {
                        "series_id": sid,
                        "tag_id": POLYMARKET_GAMES_TAG_ID,
                        "event_date": d,
                        "limit": 50,
                        "offset": offset,
                    }
                    if events_status == "active":
                        raw_params["closed"] = "false"
                    elif events_status == "closed":
                        raw_params["closed"] = "true"
                    params = urlencode(raw_params)
                    _, payload, err = _fetch_polymarket_json(
                        f"{POLYMARKET_GAMMA_BASE}/events?{params}",
                        http1=args.http1,
                        proxy=args.proxy,
                    )
                    pages_fetched += 1
                    if err:
                        errors.append(f"series={sid} date={d} offset={offset}: {err}")
                        break
                    items = payload if isinstance(payload, list) else []
                    for ev in items:
                        if isinstance(ev, dict):
                            norm = _normalize_polymarket_event(ev)
                            if norm:
                                seen[norm["slug"]] = norm
                    if len(items) < 50:
                        break
                    if offset == 150:
                        errors.append(f"PAGINATION_TRUNCATED: series={sid} date={d} reached max offset 150 with 50 items")
    else:
        queries = [query_arg] if query_arg else utc_dates
        for q in queries:
            pf, errs = _search_polymarket_by_query(
                seen,
                q,
                events_tag,
                events_status=events_status,
                http1=args.http1,
                proxy=args.proxy,
            )
            pages_fetched += pf
            errors.extend(errs)

    if errors and not seen:
        return _structured_error(
            "polymarket",
            "POLYMARKET_FETCH_FAILED",
            "; ".join(errors),
            retryable=True,
            suggested_action="Retry with --http1, check /sports for series_id, or use --series-id",
        )

    events = sorted(seen.values(), key=lambda e: (e["startTime"], e["slug"]))
    print(
        json.dumps(
            {
                "ok": True,
                "mode": "polymarket",
                "sales_date": args.sales_date,
                "events_tag": events_tag,
                "events_status": events_status,
                "series_id": series_arg,
                "query": query_arg,
                "utc_dates": utc_dates,
                "pages_fetched": pages_fetched,
                "count": len(events),
                "warnings": errors,
                "events": events,
            },
            ensure_ascii=False,
        )
    )
    return 0


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Scrapling adapter for schedule (Mode 1), ingest (Mode 2), scores (Mode 3), and Polymarket (Mode 4)")
    p.add_argument(
        "--mode",
        choices=("ingest", "schedule", "scores", "polymarket"),
        default="ingest",
        help="运行模式：schedule(模式一赛程) | ingest(模式二单场20端点) | scores(模式三完场比分) | polymarket(模式四Polymarket赛事检索)",
    )
    p.add_argument("--match-id", default="", help="球探 matchId，例如 3073801（ingest 模式必填）")
    p.add_argument("--match-ids", default="", help="逗号分隔的 matchId 列表（scores/polymarket 模式可选）")
    p.add_argument("--utc-dates", default="", help="polymarket 模式可选：逗号分隔 UTC YYYY-MM-DD（默认按 meta.md 开球时间推算）")
    p.add_argument("--events-tag", default="soccer", help="polymarket 主路 /public-search 标签，默认 soccer")
    p.add_argument(
        "--events-status",
        choices=("active", "closed", "all"),
        default="active",
        help="polymarket 事件状态过滤：active(默认未结算) | closed(已结算) | all(全部)",
    )
    p.add_argument("--series-id", default="", help="polymarket 兜底：逗号分隔 series_id，走 /events?tag_id=100639&event_date=")
    p.add_argument("--query", default="", help="polymarket 单场补搜关键词（如英文队名）")
    p.add_argument("--sales-date", default=date.today().isoformat(), help="销售日 YYYY-MM-DD")
    p.add_argument("--meta-path", default="", help="可选：覆盖默认 data/{销售日}/meta.md 路径（用于沙盒验证或 --sync-polymarket）")
    p.add_argument("--home", default="", help="主队名；提供时做实体核对")
    p.add_argument("--away", default="", help="客队名；提供时做实体核对")
    p.add_argument("--no-write", action="store_true", help="纯只读输出 JSON，不顺手更新 data/{销售日}/meta.md")
    p.add_argument("--quiet", action="store_true", help="scores 模式精简 stdout，仅打印汇总 JSON（省略全量 records）")
    p.add_argument("--browser-fallback", action="store_true", help="HTTP 请求失败时用 StealthyFetcher 逐端点降级（慢）")
    p.add_argument("--http1", action="store_true", help="备用：强制 HTTP/1.1；默认走 HTTP/2")
    p.add_argument("--proxy", default=None, help="代理通道 URL，例如 http://127.0.0.1:10808")
    p.add_argument("--output", default=None, help="临时 JSONL 路径；默认在系统临时目录生成")
    p.add_argument("--force", action="store_true", help="跳过同一输出文件 10 分钟冷却；仅在主人明确要求重新分析时使用")
    p.add_argument("--no-polymarket", action="store_true", help="schedule 模式跳过顺带预拉 Polymarket 赛事候选")
    p.add_argument("--no-sporttery", action="store_true", help="schedule 模式跳过体彩官方整数让球数 goalLine 拉取")
    p.add_argument("--sync-status", action="store_true", help="离线单写者同步 data/{销售日}/meta.md 数据状态列（[待进货]/[已进货]/[已推演]）")
    p.add_argument("--sync-polymarket", default="", help="离线单写者写入 meta.md 第9列 Polymarket 链接或状态（支持 'id=url_or_status,...' 或 JSON 对象）")
    p.add_argument("--verify-db", default="", help="确定性 SQLite 七表/行底线/DELETE模式强验路径；违规退出码 1")
    p.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    return p


def _cached_capture_is_valid(path: Path, match_id: str) -> bool:
    """A cached JSONL is reusable only when it is a complete, same-match capture."""
    try:
        lines = [line for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        if len(lines) != 20:
            return False
        items = [json.loads(line) for line in lines]
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return False
    keys = {str(item.get("endpoint_key", "")) for item in items}
    return (
        len(keys) == 20
        and all(str(item.get("match_id")) == str(match_id) for item in items)
        and all(str(item.get("state")) in {"ok", "not_offered"} for item in items)
    )


def main(argv: list[str] | None = None) -> int:
    logging.getLogger("scrapling").setLevel(logging.WARNING)
    args = parser().parse_args(argv)
    if args.verify_db:
        return run_verify_db_mode(args.verify_db, args.match_id)
    root = Path(args.root)
    try:
        datetime.strptime(args.sales_date, "%Y-%m-%d")
    except ValueError:
        return _structured_error(
            args.mode,
            "ERR_INVALID_SALES_DATE",
            f"Invalid --sales-date '{args.sales_date}', expected YYYY-MM-DD",
            retryable=False,
            suggested_action="Pass --sales-date in YYYY-MM-DD format",
        )

    if args.sync_status:
        return run_sync_status_mode(args, root)

    if args.sync_polymarket:
        return run_sync_polymarket_mode(args, root)

    if args.mode == "polymarket":
        return run_polymarket_mode(args, root)

    if args.mode in {"schedule", "scores"}:
        contract = load_contract(root)
        if args.mode == "schedule":
            return run_schedule_mode(args, contract, root)
        return run_scores_mode(args, contract, root)

    if not str(args.match_id).strip():
        return _structured_error(
            "ingest",
            "MISSING_MATCH_ID",
            "--match-id is required when --mode is ingest",
            retryable=False,
            suggested_action="Pass --match-id <id> or switch to --mode schedule / --mode scores",
        )

    output = Path(args.output) if args.output else None
    if output and not args.force:
        try:
            age = time.time() - output.stat().st_mtime
        except OSError:
            age = None
        if (
            age is not None
            and age < CAPTURE_COOLDOWN_SECONDS
            and _cached_capture_is_valid(output, args.match_id)
        ):
            print(json.dumps({
                "ok": False,
                "cached": True,
                "match_id": args.match_id,
                "path": str(output),
                "skipped": "cooldown",
                "remaining_seconds": int(CAPTURE_COOLDOWN_SECONDS - age),
            }, ensure_ascii=False))
            return 0
    root = Path(args.root)
    spider = IngestSpider(
        match_id=args.match_id,
        sales_date=args.sales_date,
        home=args.home,
        away=args.away,
        browser_fallback=args.browser_fallback,
        http1=args.http1,
        proxy=args.proxy,
        root=root,
    )
    try:
        result = spider.start()
    except KeyboardInterrupt:
        print(json.dumps({"ok": False, "error": "interrupted"}, ensure_ascii=False))
        return 130
    except Exception as exc:
        print(json.dumps({"ok": False, "error": f"{type(exc).__name__}:{exc}"}, ensure_ascii=False))
        return 1

    items = spider.build_export_items()
    exported = {str(item.get("endpoint_key")) for item in result.items}
    for item in items:
        if str(item.get("endpoint_key")) not in exported:
            result.items.append(item)

    if output is None:
        fd, name = tempfile.mkstemp(prefix=f"match-{spider.match_id}-", suffix=".jsonl")
        os.close(fd)
        output = Path(name)
    try:
        result.items.to_jsonl(output)
    except Exception as exc:
        print(json.dumps({"ok": False, "error": f"export_failed:{type(exc).__name__}:{exc}"}, ensure_ascii=False))
        return 1

    states = Counter(str(item.get("state", "missing")) for item in result.items)
    failed = sorted(
        str(item.get("endpoint_key"))
        for item in result.items
        if item.get("state") == "failed"
    )
    print(json.dumps({
        "ok": not failed,
        "match_id": spider.match_id,
        "path": str(output),
        "items": len(result.items),
        "states": dict(states),
        "failed": failed,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
