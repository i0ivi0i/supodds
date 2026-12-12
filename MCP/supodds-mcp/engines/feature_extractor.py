"""Deterministic, strictly causal tri-market extractor (.db offline & online isomorphic).

Extracts pure physical tri-market (1X2 + Asian Handicap + Over/Under) features with:
- Zero team names, zero match IDs, zero Sporttery (cid=1129) contamination.
- Strictly read-only SQLite URI (`?mode=ro`) that never creates `-wal` or `-shm` sidecars.
- Strict pre-match filtering (`变盘时间 < 开球时间`, optional `<= cutoff_time`, and `状态 != '滚'`).
- 100% mathematical isomorphism between offline `.db` extraction and online `market_features` vectorization.
"""

from __future__ import annotations

import math
import pathlib
import re
import sqlite3
import statistics
from datetime import datetime, timedelta
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union
from urllib.parse import quote

from .common import _is_strict_finite_number, instant, normalize_probs
from .devig import OoEpcCalculator
from .tri_goals import _build_score_matrix, _matrix_1x2, _quarter_line_win_share

# Exact 8 first-order features (unlocked at n_train >= 80)
FEATURE_NAMES_8: Tuple[str, ...] = (
    "delta_p_fav_full",
    "delta_p_fav_3h",
    "lead_lag_gap",
    "ah_line_shift",
    "ah_fair_water_gap",
    "ah_fav_low_water_ratio",
    "ou_line_shift",
    "euro_dispersion_pp",
)

# Full 10 features = 8 first-order + 2 tri-market nonlinear interactions (unlocked at n_train >= 200)
FEATURE_NAMES_10: Tuple[str, ...] = FEATURE_NAMES_8 + (
    "shallow_draw_lock_interaction",
    "ah_ou_sync_interaction",
)

FEATURE_NAMES_14 = FEATURE_NAMES_10 + (
    "dead_line_draw_trap", "delta_p_draw_full", "ou_water_cooling", "sporttery_scissors_gap",
)

# Canonical bookmaker pools (strictly excluding 1129 China Sports Lottery)
CORE_EURO_8_CIDS: Tuple[int, ...] = (177, 2, 545, 281, 80, 432, 115, 82)
LEADING_EURO_CIDS: frozenset[int] = frozenset({177, 2})
LAGGING_EURO_CIDS: frozenset[int] = frozenset({545, 281, 80, 432, 115, 82})
TOP5_DRAW_CIDS: Tuple[int, ...] = (177, 281, 115, 82, 80)
AH_OU_7_CIDS: Tuple[int, ...] = (1, 3, 8, 12, 42, 47, 48)
SPORTTERY_CID: int = 1129

# Betfair (cid=2) minimum liquidity return-rate floor (95.0% -> booksum <= 1.052632)
_BETFAIR_MAX_BOOKSUM: float = 1.052632

_CHINESE_AH_MAP: Dict[str, float] = {
    "平手": 0.0,
    "平": 0.0,
    "平/半": 0.25,
    "平手/半球": 0.25,
    "半球": 0.5,
    "半": 0.5,
    "半/一": 0.75,
    "半球/一球": 0.75,
    "一球": 1.0,
    "一": 1.0,
    "一/球半": 1.25,
    "一球/球半": 1.25,
    "球半": 1.5,
    "球半/两": 1.75,
    "球半/两球": 1.75,
    "两球": 2.0,
    "两/两半": 2.25,
    "两球/两球半": 2.25,
    "两球半": 2.5,
    "两半/三": 2.75,
    "两球半/三球": 2.75,
    "三球": 3.0,
    "三/三半": 3.25,
    "三球/三球半": 3.25,
    "三球半": 3.5,
    "三半/四": 3.75,
    "四球": 4.0,
}

_NUM_RE = re.compile(r"^[+-]?\d+(?:\.\d+)?$")


def _to_finite_float(val: Any) -> Optional[float]:
    if _is_strict_finite_number(val):
        return float(val)
    if isinstance(val, str):
        s = val.strip()
        if not s:
            return None
        try:
            fval = float(s)
        except ValueError:
            return None
        if math.isfinite(fval):
            return fval
    return None


def parse_line_value(raw: Any) -> Optional[float]:
    """Parse numeric, slash-split ('0.5/1', '-0.25/0.5', '2.5/3'), or Chinese AH/OU line text."""
    if _is_strict_finite_number(raw):
        return float(raw)
    if raw is None:
        return None
    s = str(raw).strip().replace(" ", "")
    if not s:
        return None
    if _NUM_RE.match(s):
        try:
            val = float(s)
            return val if math.isfinite(val) else None
        except ValueError:
            return None

    # Handle slash-formatted quarter lines like "0.5/1", "-0.5/1", "-0.5/-1", "2.5/3"
    if "/" in s:
        parts = s.split("/")
        if len(parts) == 2 and all(_NUM_RE.match(p) for p in parts):
            a = float(parts[0])
            b = float(parts[1])
            if a < 0.0 and b > 0.0:
                b = -b
            elif parts[0].startswith("-") and a == 0.0 and b > 0.0:
                b = -b
            return 0.5 * (a + b)

    # Handle Chinese handicap notation (e.g. "受半球", "平/半", "一球/球半")
    neg = False
    clean = s
    if clean.startswith("受让"):
        neg = True
        clean = clean[2:]
    elif clean.startswith("受"):
        neg = True
        clean = clean[1:]
    if clean in _CHINESE_AH_MAP:
        val = _CHINESE_AH_MAP[clean]
        return -val if neg else val
    return None


def _build_sqlite_ro_uri(db_path: Union[str, pathlib.Path]) -> str:
    resolved = pathlib.Path(db_path).resolve()
    posix = resolved.as_posix()
    if not posix.startswith("/"):
        posix = "/" + posix
    # Percent-encode non-ASCII characters (e.g. Chinese workspace folder names) cleanly for SQLite URI
    encoded = quote(posix, safe="/:")
    return f"file:{encoded}?mode=ro"


def _median_or_none(vals: Sequence[float]) -> Optional[float]:
    if not vals:
        return None
    return float(statistics.median(vals))


def _pop_std(vals: Sequence[float]) -> float:
    n = len(vals)
    if n <= 1:
        return 0.0
    mean = sum(vals) / n
    var = sum((v - mean) ** 2 for v in vals) / n
    return math.sqrt(max(0.0, var))


def _estimate_fair_ah_water(
    market_probs: Sequence[float],
    ah_line_home: float,
    ou_line: Optional[float] = None,
) -> float:
    """Compute zero-vig Euro-implied fair Hong Kong net water for the 1X2 favorite.

    Uses exact closed-form algebra from asian-handicap-euro-mapping.md §2.5 for |h| <= 0.5
    (0.0, -0.25, -0.5) and fast bivariate Poisson score-matrix matching for deeper lines (|h| > 0.5).
    """
    p_h, p_d, p_a = float(market_probs[0]), float(market_probs[1]), float(market_probs[2])
    fav_is_home = p_h >= p_a
    p_fav = max(p_h if fav_is_home else p_a, 1e-6)
    p_opp = max(p_a if fav_is_home else p_h, 1e-6)

    # Favorite's handicap depth h: positive when favorite gives goals (e.g. home -0.25 -> h=+0.25)
    fav_sign = -1.0 if fav_is_home else 1.0
    h = fav_sign * float(ah_line_home)

    # Exact closed-form algebra for shallow lines (0.0, +/-0.25, +/-0.5)
    if abs(h) <= 1e-9:
        w_fair = p_opp / p_fav
    elif abs(h - 0.25) <= 1e-9:
        w_fair = (p_opp + 0.5 * p_d) / p_fav
    elif abs(h - 0.5) <= 1e-9:
        w_fair = (p_opp + p_d) / p_fav
    elif abs(h + 0.25) <= 1e-9:
        # Rare inverted line where favorite receives +0.25
        w_fair = p_opp / max(p_fav + 0.5 * p_d, 1e-6)
    elif abs(h + 0.5) <= 1e-9:
        w_fair = p_opp / max(p_fav + p_d, 1e-6)
    else:
        # Deeper line (|h| >= 0.75): match 1X2 probs + O/U total goals to fast bivariate Poisson grid
        tot = float(ou_line) if (ou_line is not None and 1.0 <= float(ou_line) <= 6.5) else 2.65
        share = max(0.08, min(0.92, 0.5 + 0.45 * (p_h - p_a)))
        lh = max(0.12, tot * share)
        la = max(0.12, tot * (1.0 - share))
        best_loss = float("inf")
        best_pair = (lh, la)
        for ds in (-0.12, -0.06, 0.0, 0.06, 0.12):
            sh = max(0.06, min(0.94, share + ds))
            lh_c, la_c = max(0.10, tot * sh), max(0.10, tot * (1.0 - sh))
            mh, md, ma = _matrix_1x2(_build_score_matrix(lh_c, la_c, 0.0, 10))
            loss = (mh - p_h) ** 2 + (md - p_d) ** 2 + (ma - p_a) ** 2
            if loss < best_loss:
                best_loss = loss
                best_pair = (lh_c, la_c)
        lh, la = best_pair
        for step in (0.12, 0.04, 0.015):
            for _ in range(8):
                improved = False
                for dlh, dla in ((step, -step), (-step, step), (step, step), (-step, -step)):
                    nlh = max(0.08, min(6.0, lh + dlh))
                    nla = max(0.08, min(6.0, la + dla))
                    mh, md, ma = _matrix_1x2(_build_score_matrix(nlh, nla, 0.0, 10))
                    loss = (mh - p_h) ** 2 + (md - p_d) ** 2 + (ma - p_a) ** 2
                    if loss + 1e-10 < best_loss:
                        best_loss = loss
                        lh, la = nlh, nla
                        improved = True
                if not improved:
                    break
        mat = _build_score_matrix(lh, la, 0.0, 10)
        q_home = _quarter_line_win_share(mat, float(ah_line_home), "ah_home")
        q_fav = q_home if fav_is_home else (1.0 - q_home)
        w_fair = (1.0 - q_fav) / max(q_fav, 1e-4)

    return max(0.25, min(2.50, float(w_fair)))


def _compute_shallow_draw_lock_interaction(
    ah_line_latest: Optional[float],
    ou_line: Optional[float],
    ou_under_water: Optional[float],
    draw_odds_top5: Optional[float],
) -> float:
    """Nonlinear interaction #9: shallow AH (|h| <= 0.5) * low-O/U compression * top-5 draw compression."""
    if ah_line_latest is None or ou_line is None or draw_odds_top5 is None:
        return 0.0
    if abs(ah_line_latest) > 0.5 + 1e-9:
        return 0.0
    under_w = ou_under_water if ou_under_water is not None else 0.95
    low_ou_comp = max(0.0, 2.75 - ou_line) + max(0.0, 0.95 - under_w)
    draw_comp = max(0.0, 3.60 - draw_odds_top5)
    return float(low_ou_comp * draw_comp)


def _compute_ah_ou_sync_interaction(
    ah_line_shift: float,
    ou_line_shift: float,
    ah_fair_water_gap: float,
    euro_dispersion_pp: float,
) -> float:
    """Nonlinear interaction #10: AH-O/U line movement resonance + normalized water-gap * dispersion."""
    return float((ah_line_shift * ou_line_shift) + (ah_fair_water_gap * (euro_dispersion_pp / 10.0)))


def extract_feature_dict(
    market_features: Optional[Dict[str, Any]],
    probs: Optional[Sequence[float]] = None,
) -> Dict[str, Optional[float]]:
    """Derive the named physical features from a raw market_features dict.

    100% isomorphic between offline `.db` extraction and online prematch Stage 2 payloads.
    """
    mf = market_features if isinstance(market_features, dict) else {}

    norm_p: Optional[List[float]] = None
    if probs is not None:
        p_out, p_err = normalize_probs(probs, context="probs")
        if p_err is None and p_out is not None:
            norm_p = p_out

    ah_line_latest = _to_finite_float(mf.get("ah_line_latest"))
    ah_line_open = _to_finite_float(mf.get("ah_line_open"))
    ou_line = _to_finite_float(mf.get("ou_line"))
    ou_line_open = _to_finite_float(mf.get("ou_line_open"))
    ou_under_water = _to_finite_float(mf.get("ou_under_water"))
    draw_odds_top5 = _to_finite_float(mf.get("draw_odds_top5"))

    # Favorite sign in standard home-perspective AH convention (-1.0 for home fav, +1.0 for away fav)
    if norm_p is not None:
        fav_sign = -1.0 if norm_p[0] >= norm_p[2] else 1.0
    elif str(mf.get("fav_side", "")).upper() == "A":
        fav_sign = 1.0
    elif str(mf.get("fav_side", "")).upper() == "H":
        fav_sign = -1.0
    elif ah_line_latest is not None and abs(ah_line_latest) > 1e-9:
        fav_sign = -1.0 if ah_line_latest < 0.0 else 1.0
    elif ah_line_open is not None and abs(ah_line_open) > 1e-9:
        fav_sign = -1.0 if ah_line_open < 0.0 else 1.0
    else:
        fav_sign = -1.0

    # 1. delta_p_fav_full
    delta_p_fav_full = _to_finite_float(mf.get("delta_p_fav_full"))
    if delta_p_fav_full is None:
        delta_p_fav_full = 0.0

    # 2. delta_p_fav_3h
    delta_p_fav_3h = _to_finite_float(mf.get("delta_p_fav_3h"))
    if delta_p_fav_3h is None:
        delta_p_fav_3h = 0.0

    # 3. lead_lag_gap
    lead_lag_gap = _to_finite_float(mf.get("lead_lag_gap"))
    if lead_lag_gap is None:
        lead_lag_gap = 0.0

    # 4. ah_line_shift (positive = deepened toward favorite, negative = retreated against favorite)
    ah_line_shift = _to_finite_float(mf.get("ah_line_shift"))
    if ah_line_shift is None:
        if ah_line_latest is not None and ah_line_open is not None:
            ah_line_shift = fav_sign * (ah_line_latest - ah_line_open)
        else:
            ah_line_shift = 0.0

    # 5. ah_fair_water_gap (w_actual - w_fair, clipped to [-0.80, 0.80])
    ah_fair_water_gap = _to_finite_float(mf.get("ah_fair_water_gap"))
    if ah_fair_water_gap is None:
        w_actual = _to_finite_float(mf.get("ah_fav_water_latest"))
        if w_actual is not None and ah_line_latest is not None and norm_p is not None:
            w_fair = _estimate_fair_ah_water(norm_p, ah_line_latest, ou_line=ou_line)
            ah_fair_water_gap = max(-0.80, min(0.80, w_actual - w_fair))
        else:
            ah_fair_water_gap = 0.0
    else:
        ah_fair_water_gap = max(-0.80, min(0.80, ah_fair_water_gap))

    # 6. ah_fav_low_water_ratio in [0, 1]
    ah_fav_low_water_ratio = _to_finite_float(mf.get("ah_fav_low_water_ratio"))
    if ah_fav_low_water_ratio is None:
        low_cnt = _to_finite_float(mf.get("ah_fav_low_water_count"))
        if low_cnt is not None:
            ah_fav_low_water_ratio = max(0.0, min(1.0, low_cnt / 7.0))
        else:
            ah_fav_low_water_ratio = 0.0
    else:
        ah_fav_low_water_ratio = max(0.0, min(1.0, ah_fav_low_water_ratio))

    # 7. ou_line_shift (latest - open)
    ou_line_shift = _to_finite_float(mf.get("ou_line_shift"))
    if ou_line_shift is None:
        if ou_line is not None and ou_line_open is not None:
            ou_line_shift = ou_line - ou_line_open
        else:
            ou_line_shift = 0.0

    # 8. euro_dispersion_pp (std dev in percentage points)
    euro_dispersion_pp = _to_finite_float(mf.get("euro_dispersion_pp"))
    if euro_dispersion_pp is None:
        euro_dispersion_pp = 0.0
    else:
        euro_dispersion_pp = max(0.0, euro_dispersion_pp)

    # 9. shallow_draw_lock_interaction
    shallow_draw = _to_finite_float(mf.get("shallow_draw_lock_interaction"))
    if shallow_draw is None:
        shallow_draw = _compute_shallow_draw_lock_interaction(
            ah_line_latest=ah_line_latest,
            ou_line=ou_line,
            ou_under_water=ou_under_water,
            draw_odds_top5=draw_odds_top5,
        )

    # 10. ah_ou_sync_interaction
    ah_ou_sync = _to_finite_float(mf.get("ah_ou_sync_interaction"))
    if ah_ou_sync is None:
        ah_ou_sync = _compute_ah_ou_sync_interaction(
            ah_line_shift=ah_line_shift,
            ou_line_shift=ou_line_shift,
            ah_fair_water_gap=ah_fair_water_gap,
            euro_dispersion_pp=euro_dispersion_pp,
        )

    # A flat median can hide opposing moves or a round trip. Require continuous
    # flatness and paired opening/latest observations at each covered AH book.
    trap = None
    weakening = _to_finite_float(mf.get("paired_delta_p_fav"))
    low = _to_finite_float(mf.get("ah_fav_low_water_count"))
    flat = mf.get("ah_unchanged")
    if (isinstance(flat, bool) and low is not None and weakening is not None
            and ah_line_latest is not None and mf.get("n_ah_paired") == len(AH_OU_7_CIDS)):
        trap = max(-weakening, 0.0) if flat and abs(ah_line_latest) <= 0.5 and low == 0 else 0.0
    cooling = _to_finite_float(mf.get("ou_water_cooling"))
    over = _to_finite_float(mf.get("ou_over_water"))
    if cooling is None and ou_line is not None and over is not None and ou_under_water is not None:
        cooling = over - ou_under_water
    return {
        "dead_line_draw_trap": trap,
        "delta_p_draw_full": _to_finite_float(mf.get("delta_p_draw_full")),
        "ou_water_cooling": cooling,
        "sporttery_scissors_gap": _to_finite_float(mf.get("sporttery_scissors_gap")),
        "delta_p_fav_full": round(float(delta_p_fav_full), 6),
        "delta_p_fav_3h": round(float(delta_p_fav_3h), 6),
        "lead_lag_gap": round(float(lead_lag_gap), 6),
        "ah_line_shift": round(float(ah_line_shift), 6),
        "ah_fair_water_gap": round(float(ah_fair_water_gap), 6),
        "ah_fav_low_water_ratio": round(float(ah_fav_low_water_ratio), 6),
        "ou_line_shift": round(float(ou_line_shift), 6),
        "euro_dispersion_pp": round(float(euro_dispersion_pp), 6),
        "shallow_draw_lock_interaction": round(float(shallow_draw), 6),
        "ah_ou_sync_interaction": round(float(ah_ou_sync), 6),
    }


def vectorize_market_features(
    market_features: Optional[Dict[str, Any]],
    active_dim: int = 10,
    probs: Optional[Sequence[float]] = None,
) -> List[Optional[float]]:
    """Only legacy vectors use the historical zero fills. Impute v14 inside training folds."""
    if active_dim not in (8, 10, 14):
        raise ValueError(f"active_dim must be 8, 10 or 14, got {active_dim!r}")
    raw = market_features or {}
    # Named vectors already carry their mask, including a precomputed flat-line feature.
    if active_dim == 14 and all(k in raw for k in FEATURE_NAMES_14):
        return [_to_finite_float(raw[k]) for k in FEATURE_NAMES_14]
    fdict = extract_feature_dict(market_features, probs=probs)
    if active_dim == 14:
        dependencies = {
            'ah_line_shift': ('ah_line_latest', 'ah_line_open'),
            'ou_line_shift': ('ou_line', 'ou_line_open'),
            'ah_fair_water_gap': ('ah_line_latest', 'ah_fav_water_latest') if probs is not None else (),
            'ah_fav_low_water_ratio': ('ah_fav_low_water_count',),
            'shallow_draw_lock_interaction': ('ah_line_latest', 'ou_line', 'draw_odds_top5', 'ou_under_water'),
            'ah_ou_sync_interaction': ('ah_line_shift', 'ou_line_shift', 'ah_fair_water_gap', 'euro_dispersion_pp'),
        }
        for name in FEATURE_NAMES_10:
            required = dependencies.get(name)
            if _to_finite_float(raw.get(name)) is None and (
                not required or any(_to_finite_float(raw.get(k)) is None for k in required)
            ):
                fdict[name] = None
        for name in raw.get('missing_features', ()):
            fdict[name] = None
    return [fdict[name] for name in FEATURE_NAMES_14[:active_dim]]


def _resolve_market_probs(
    euro_latest_by_cid: Dict[int, Tuple[float, float, float]],
) -> Tuple[Optional[List[float]], Optional[str]]:
    """Return the OO-EPC prior and its source together. Never use Sporttery for this prior."""
    if 177 in euro_latest_by_cid:
        probs = OoEpcCalculator.calculate(list(euro_latest_by_cid[177]))
        return list(probs), 'pinnacle_177'

    # Fallback: inverse-margin weighted mean across available core 8 non-Sporttery books, then any non-Sporttery
    pool = [cid for cid in CORE_EURO_8_CIDS if cid in euro_latest_by_cid]
    if not pool:
        pool = [cid for cid in sorted(euro_latest_by_cid) if cid != SPORTTERY_CID]
    if not pool:
        return None, None

    acc = [0.0, 0.0, 0.0]
    w_sum = 0.0
    for cid in pool:
        odds = list(euro_latest_by_cid[cid])
        p = OoEpcCalculator.calculate(odds)
        margin = max(sum(1.0 / o for o in odds) - 1.0, 0.01)
        w = 1.0 / margin
        for k in range(3):
            acc[k] += w * p[k]
        w_sum += w
    if w_sum <= 0.0:
        return None, None
    norm = [x / w_sum for x in acc]
    tot = sum(norm) or 1.0
    return [x / tot for x in norm], 'non_sporttery_consensus'


def extract_features_from_db(
    db_path: Union[str, pathlib.Path],
    cutoff_time: Optional[str] = None,
) -> Dict[str, Any]:
    """Extract strictly pre-match feature vectors and raw tri-market features from a match SQLite `.db`.

    Opens the database strictly read-only (`?mode=ro`) so zero `-wal`/`-shm` sidecars or mtime writes occur.
    Enforces strict pre-match filtering: `变盘时间 < 开球时间` (and `<= cutoff_time` when provided) and `状态 != '滚'`.
    """
    p = pathlib.Path(db_path)
    if not p.is_file():
        raise FileNotFoundError(f"Match database not found: {p}")

    cutoff_dt: Optional[datetime] = None
    if cutoff_time is not None:
        cutoff_dt = instant(cutoff_time)
        if cutoff_dt is None:
            raise ValueError(f"Unable to parse cutoff_time={cutoff_time!r}")

    uri = _build_sqlite_ro_uri(p)
    conn = sqlite3.connect(uri, uri=True)
    try:
        cur = conn.cursor()

        # 1. Match kickoff time from 球队基本情况
        cur.execute(
            'SELECT MAX("开球时间"), MAX("比赛ID"), MAX("销售日") FROM "球队基本情况" WHERE "数据类型" = ?',
            ("比赛信息",),
        )
        info_row = cur.fetchone()
        kickoff_raw = info_row[0] if info_row else None
        match_id = str(info_row[1] or p.stem) if info_row else p.stem
        sales_date = str(info_row[2] or "") if info_row else ""
        ko_dt = instant(kickoff_raw)
        if ko_dt is None:
            raise ValueError(f"Missing or unparseable 开球时间 in {p}: {kickoff_raw!r}")

        if cutoff_dt is not None and cutoff_dt >= ko_dt:
            raise ValueError('cutoff_time must precede kickoff')

        def _is_valid_prematch(ts: Optional[datetime]) -> bool:
            if ts is None:
                return False
            if ts >= ko_dt:
                return False
            if cutoff_dt is not None and ts > cutoff_dt:
                return False
            return True

        def _remove_stale_quotes(series, invalid):
            # A later incomplete quote supersedes the old one. Never resurrect its water.
            for book, end in invalid.items():
                if book in series and series[book][-1][:2] <= end:
                    del series[book]

        invalid_euro, invalid_ah, invalid_ou = {}, {}, {}
        # 2. Remove Sporttery from the series before computing any market statistic.
        cur.execute(
            'SELECT rowid, "机构编号", "变盘时间", "主胜赔率", "平局赔率", "客胜赔率" '
            'FROM "欧指变盘" WHERE "来源端点" = ?',
            ("1x2d.js",),
        )
        euro_series: Dict[int, List[Tuple[datetime, int, float, float, float]]] = {}
        for rowid, cid, tm, h, d, a in cur.fetchall():
            ts = instant(tm)
            if not _is_valid_prematch(ts):
                continue
            fh, fd, fa = _to_finite_float(h), _to_finite_float(d), _to_finite_float(a)
            if fh is None or fd is None or fa is None or fh < 1.0 or fd < 1.0 or fa < 1.0:
                invalid_euro[int(cid)] = max((ts, rowid), invalid_euro.get(int(cid), (ts, rowid)))
                continue
            assert ts is not None
            euro_series.setdefault(int(cid), []).append((ts, int(rowid), fh, fd, fa))

        for cid in euro_series:
            euro_series[cid].sort(key=lambda x: (x[0], x[1]))

        _remove_stale_quotes(euro_series, invalid_euro)
        sporttery = euro_series.pop(SPORTTERY_CID, [])
        euro_latest_odds: Dict[int, Tuple[float, float, float]] = {
            cid: (rows[-1][2], rows[-1][3], rows[-1][4]) for cid, rows in euro_series.items() if rows
        }
        market_probs, market_source = _resolve_market_probs(euro_latest_odds)
        if market_probs is None:
            raise ValueError(f"No valid pre-match non-Sporttery Euro odds found in {p}")

        fav_idx = 0 if market_probs[0] >= market_probs[2] else 2
        fav_side = "H" if fav_idx == 0 else "A"
        fav_sign = -1.0 if fav_idx == 0 else 1.0

        # Compute Euro shifts, 3h momentum, lead-lag gap, dispersion, and top-5 draw odds
        sporttery_gap = None
        if sporttery and market_source == 'pinnacle_177':
            sporttery_gap = OoEpcCalculator.calculate(list(sporttery[-1][2:]))[fav_idx] - market_probs[fav_idx]
        paired_fav: List[float] = []
        paired_draw: List[float] = []
        core_3h_deltas: List[float] = []
        lead_deltas: List[float] = []
        lag_deltas: List[float] = []
        core_latest_fav_probs: List[float] = []
        top5_draw_odds: List[float] = []

        for cid, rows in euro_series.items():
            if not rows:
                continue
            lat_ts, _, lh, ld, la = rows[-1]
            lat_p = OoEpcCalculator.calculate([lh, ld, la])
            p_fav_latest = lat_p[fav_idx]

            if cid in TOP5_DRAW_CIDS:
                top5_draw_odds.append(ld)
            if cid in CORE_EURO_8_CIDS:
                core_latest_fav_probs.append(p_fav_latest)

            # Determine valid opening quote (Betfair cid=2 liquidity guard)
            open_row: Optional[Tuple[datetime, int, float, float, float]] = rows[0]
            if cid == 2:
                _, _, oh0, od0, oa0 = rows[0]
                if (1.0 / oh0 + 1.0 / od0 + 1.0 / oa0) > _BETFAIR_MAX_BOOKSUM:
                    liquid = [r for r in rows[:-1] if (1.0 / r[2] + 1.0 / r[3] + 1.0 / r[4]) <= _BETFAIR_MAX_BOOKSUM]
                    open_row = liquid[0] if liquid else None

            if open_row is not None and open_row[0] < lat_ts:
                open_p = OoEpcCalculator.calculate([open_row[2], open_row[3], open_row[4]])
                full_delta = p_fav_latest - open_p[fav_idx]
                if cid in CORE_EURO_8_CIDS:
                    paired_fav.append(full_delta)
                    paired_draw.append(lat_p[1] - open_p[1])
                if cid in LEADING_EURO_CIDS:
                    lead_deltas.append(full_delta)
                elif cid in LAGGING_EURO_CIDS:
                    lag_deltas.append(full_delta)

            # Recent 3h shift relative to each book's pre-match latest timestamp
            cutoff_3h = lat_ts - timedelta(hours=3)
            prior_3h = [r for r in rows if r[0] <= cutoff_3h]
            if prior_3h:
                ref_row = prior_3h[-1]
                # For Betfair cid=2, skip illiquid reference
                if cid == 2 and (1.0 / ref_row[2] + 1.0 / ref_row[3] + 1.0 / ref_row[4]) > _BETFAIR_MAX_BOOKSUM:
                    ref_row = None
            else:
                ref_row = None

            if ref_row is not None:
                ref_p = OoEpcCalculator.calculate([ref_row[2], ref_row[3], ref_row[4]])
                delta_3h = p_fav_latest - ref_p[fav_idx]
                if cid in CORE_EURO_8_CIDS:
                    core_3h_deltas.append(delta_3h)

        # Fallback top-5 draw odds if fewer than 2 of top-5 present
        if len(top5_draw_odds) < 2:
            top5_draw_odds = [odds[1] for odds in euro_latest_odds.values()]

        delta_p_fav_full = statistics.fmean(paired_fav) if paired_fav else 0.0
        delta_p_fav_3h = (sum(core_3h_deltas) / len(core_3h_deltas)) if core_3h_deltas else 0.0
        if lead_deltas and lag_deltas:
            lead_lag_gap = (sum(lead_deltas) / len(lead_deltas)) - (sum(lag_deltas) / len(lag_deltas))
        else:
            lead_lag_gap = 0.0
        euro_dispersion_pp = _pop_std([p * 100.0 for p in core_latest_fav_probs])
        draw_odds_top5 = _median_or_none(top5_draw_odds)

        # 3. Asian Handicap movement history (亚盘变盘, 7 CIDs, 状态 != '滚')
        cur.execute(
            'SELECT rowid, "机构编号", "状态", "变盘时间", "主水", "盘口", "客水" '
            'FROM "亚盘变盘" WHERE "机构编号" IN (1,3,8,12,42,47,48) AND "状态" != ?',
            ("滚",),
        )
        ah_series: Dict[int, List[Tuple[datetime, int, float, float, float]]] = {}
        for rowid, cid, _status, tm, hw, ln, aw in cur.fetchall():
            ts = instant(tm)
            if not _is_valid_prematch(ts):
                continue
            fhw, faw = _to_finite_float(hw), _to_finite_float(aw)
            titan_ln = parse_line_value(ln)
            if fhw is None or faw is None or titan_ln is None or fhw <= 0.0 or faw <= 0.0:
                invalid_ah[int(cid)] = max((ts, rowid), invalid_ah.get(int(cid), (ts, rowid)))
                continue
            assert ts is not None
            # Convert Titan007 sign (+ = home gives goals) to standard home-perspective (- = home gives goals)
            ah_home = -titan_ln
            ah_series.setdefault(int(cid), []).append((ts, int(rowid), fhw, ah_home, faw))

        for cid in ah_series:
            ah_series[cid].sort(key=lambda x: (x[0], x[1]))

        _remove_stale_quotes(ah_series, invalid_ah)
        ah_open_lines: List[float] = []
        ah_latest_lines: List[float] = []
        ah_book_shifts: List[float] = []
        ah_fav_waters: List[Tuple[float, float]] = []  # (ah_home, w_fav)
        ah_fav_low_water_count = 0

        for cid in AH_OU_7_CIDS:
            rows = ah_series.get(cid)
            if not rows:
                continue
            open_ln = rows[0][3]
            lat_hw, lat_ln, lat_aw = rows[-1][2], rows[-1][3], rows[-1][4]
            ah_open_lines.append(open_ln)
            ah_latest_lines.append(lat_ln)
            if rows[0][0] < rows[-1][0]:
                ah_book_shifts.append(fav_sign * (lat_ln - open_ln))
            w_fav = lat_hw if fav_idx == 0 else lat_aw
            w_opp = lat_aw if fav_idx == 0 else lat_hw
            ah_fav_waters.append((lat_ln, w_fav))
            if w_fav < w_opp - 1e-9:
                ah_fav_low_water_count += 1

        paired_ah = [rows for rows in ah_series.values() if rows[0][0] < rows[-1][0]]
        flat_ah = all(all(r[3] == rows[0][3] for r in rows) for rows in paired_ah)
        ah_line_open = _median_or_none(ah_open_lines)
        ah_line_latest = _median_or_none(ah_latest_lines)
        ah_line_shift = _median_or_none(ah_book_shifts)
        if ah_line_shift is None:
            ah_line_shift = 0.0

        # Select favorite water on books matching the median latest line (fallback to all AH books)
        ah_fav_water_latest: Optional[float] = None
        if ah_line_latest is not None and ah_fav_waters:
            same_line_w = [w for ln_v, w in ah_fav_waters if abs(ln_v - ah_line_latest) <= 1e-6]
            ah_fav_water_latest = _median_or_none(same_line_w if same_line_w else [w for _, w in ah_fav_waters])

        # 4. Over/Under movement history (大小球变盘, 7 CIDs, 状态 != '滚')
        cur.execute(
            'SELECT rowid, "机构编号", "状态", "变盘时间", "大球", "盘口", "小球" '
            'FROM "大小球变盘" WHERE "机构编号" IN (1,3,8,12,42,47,48) AND "状态" != ?',
            ("滚",),
        )
        ou_series: Dict[int, List[Tuple[datetime, int, float, float, float]]] = {}
        for rowid, cid, _status, tm, ov, ln, un in cur.fetchall():
            ts = instant(tm)
            if not _is_valid_prematch(ts):
                continue
            fov, fun = _to_finite_float(ov), _to_finite_float(un)
            ou_ln = parse_line_value(ln)
            if fov is None or fun is None or ou_ln is None or fov <= 0.0 or fun <= 0.0 or ou_ln <= 0.0:
                invalid_ou[int(cid)] = max((ts, rowid), invalid_ou.get(int(cid), (ts, rowid)))
                continue
            assert ts is not None
            ou_series.setdefault(int(cid), []).append((ts, int(rowid), fov, ou_ln, fun))

        for cid in ou_series:
            ou_series[cid].sort(key=lambda x: (x[0], x[1]))

        _remove_stale_quotes(ou_series, invalid_ou)
        ou_open_lines: List[float] = []
        ou_latest_lines: List[float] = []
        ou_book_shifts: List[float] = []
        ou_under_waters: List[Tuple[float, float]] = []

        for cid in AH_OU_7_CIDS:
            rows = ou_series.get(cid)
            if not rows:
                continue
            open_ou = rows[0][3]
            lat_ou, lat_un = rows[-1][3], rows[-1][4]
            ou_open_lines.append(open_ou)
            ou_latest_lines.append(lat_ou)
            if rows[0][0] < rows[-1][0]:
                ou_book_shifts.append(lat_ou - open_ou)
            ou_under_waters.append((lat_ou, lat_un))

        ou_line_open = _median_or_none(ou_open_lines)
        ou_line_latest = _median_or_none(ou_latest_lines)
        ou_line_shift = _median_or_none(ou_book_shifts)
        if ou_line_shift is None:
            ou_line_shift = 0.0

        ou_under_water: Optional[float] = None
        if ou_line_latest is not None and ou_under_waters:
            same_ou_u = [u for ln_v, u in ou_under_waters if abs(ln_v - ou_line_latest) <= 1e-6]
            ou_under_water = _median_or_none(same_ou_u if same_ou_u else [u for _, u in ou_under_waters])

        # Subtract both sides at the same book, line and timestamp before aggregation.
        ou_gaps = [rows[-1][2] - rows[-1][4] for rows in ou_series.values()
                   if rows[-1][3] == ou_line_latest]

        # 5. Compute Euro-implied fair AH water and gap (w_actual - w_fair)
        ah_fair_water: Optional[float] = None
        ah_fair_water_gap = 0.0
        if ah_line_latest is not None and ah_fav_water_latest is not None:
            ah_fair_water = _estimate_fair_ah_water(market_probs, ah_line_latest, ou_line=ou_line_latest)
            ah_fair_water_gap = max(-0.80, min(0.80, ah_fav_water_latest - ah_fair_water))

        missing = set()
        if not paired_fav:
            missing.add('delta_p_fav_full')
        if not core_3h_deltas:
            missing.add('delta_p_fav_3h')
        if not (lead_deltas and lag_deltas):
            missing.add('lead_lag_gap')
        if len(core_latest_fav_probs) < 2:
            missing.update(('euro_dispersion_pp', 'ah_ou_sync_interaction'))
        if not paired_ah:
            missing.update(('ah_line_shift', 'ah_ou_sync_interaction'))
        if not ah_latest_lines:
            missing.update(('ah_fair_water_gap', 'ah_fav_low_water_ratio', 'shallow_draw_lock_interaction'))
        if not ou_book_shifts:
            missing.update(('ou_line_shift', 'ah_ou_sync_interaction'))
        if not ou_gaps:
            missing.add('shallow_draw_lock_interaction')
        raw_tri_market_features: Dict[str, Any] = {
            'missing_features': sorted(missing),
            'n_ah_paired': len(paired_ah),
            'ah_unchanged': flat_ah if paired_ah else None,
            'paired_delta_p_fav': delta_p_fav_full if paired_fav else None,
            'delta_p_draw_full': statistics.fmean(paired_draw) if paired_draw else None,
            'sporttery_scissors_gap': sporttery_gap,
            'ou_water_cooling': _median_or_none(ou_gaps),
            "ou_line": round(ou_line_latest, 4) if ou_line_latest is not None else None,
            "ou_line_open": round(ou_line_open, 4) if ou_line_open is not None else None,
            "ou_under_water": round(ou_under_water, 4) if ou_under_water is not None else None,
            "ou_line_shift": round(ou_line_shift, 6),
            "draw_odds_top5": round(draw_odds_top5, 4) if draw_odds_top5 is not None else None,
            "ah_line_latest": round(ah_line_latest, 4) if ah_line_latest is not None else None,
            "ah_line_open": round(ah_line_open, 4) if ah_line_open is not None else None,
            "ah_line_shift": round(ah_line_shift, 6),
            "ah_fav_water_latest": round(ah_fav_water_latest, 4) if ah_fav_water_latest is not None else None,
            "ah_fair_water": round(ah_fair_water, 4) if ah_fair_water is not None else None,
            "ah_fav_low_water_count": ah_fav_low_water_count if ah_latest_lines else None,
            "ah_fav_low_water_ratio": ah_fav_low_water_count / len(ah_latest_lines) if ah_latest_lines else None,
            "ah_fair_water_gap": round(ah_fair_water_gap, 6),
            "delta_p_fav_full": round(delta_p_fav_full, 6),
            "delta_p_fav_3h": round(delta_p_fav_3h, 6),
            "lead_lag_gap": round(lead_lag_gap, 6),
            "euro_dispersion_pp": round(euro_dispersion_pp, 6),
            "fav_side": fav_side,
            "n_euro_core": len(core_latest_fav_probs),
            "n_ah_books": len(ah_latest_lines),
            "n_ou_books": len(ou_latest_lines),
        }

        # Derive features_dict and vector_10 via the exact same online vectorization path (100% isomorphism)
        vector_14 = vectorize_market_features(raw_tri_market_features, 14, market_probs)
        features_dict = dict(zip(FEATURE_NAMES_14, vector_14))
        vector_10 = vectorize_market_features(raw_tri_market_features, 10, market_probs)

        return {
            "match_id": match_id,
            "sales_date": sales_date,
            "kickoff_at": ko_dt.isoformat(),
            "market_probs": market_probs,
            "market_source": market_source,
            "features_dict": features_dict,
            "vector_14": vector_14,
            "vector_10": vector_10,
            "raw_tri_market_features": raw_tri_market_features,
        }
    finally:
        conn.close()
