"""Chronology and provenance of the 14-dimensional snapshot, using synthetic quotes only."""
from contextlib import closing
import sqlite3
from copy import deepcopy

import pytest

from test_residual_and_diagnostics import _build_synthetic_match_db
from engines.feature_extractor import extract_features_from_db, vectorize_market_features
from engines.devig import OoEpcCalculator


def _snapshot():
    return {'kickoff_at': '2026-12-08T20:00:00+08:00',
            'evidence_cutoff_at': '2026-12-08T19:00:00+08:00',
            'q2': [{'机构编号': 177, '特征关键帧': [
                ['2026-12-07 10:00', 1, 2.1, 3.3, 3.6],
                ['2026-12-08 19:00', 2, 1.96, 3.2, 4.1]]}],
            'q3': [], 'q4': [], 'q5': [], 'q6': []}


@pytest.mark.parametrize('change', [
    {'kickoff_at': ''}, {'evidence_cutoff_at': 'bad'}, {'kickoff_at': None},
    {'q2': [{'机构编号': 999, '特征关键帧': []}]},
    {'q5': [{'机构编号': 177}]}, {'q6': [{'机构编号': 2}]}, {'q2': [177]},
])
def test_explicit_snapshot_rejects_missing_clock_or_wrong_pool(change):
    from engines.feature_extractor import devig_market_batch
    with pytest.raises(ValueError):
        devig_market_batch([{'cid': 177, 'latest': [1.96, 3.2, 4.1]}], dict(_snapshot(), **change))


@pytest.mark.parametrize('items', [
    [{'cid': 177, 'latest': [2, 3.2, 4.1]}],
    [{'cid': 177, 'open': [2, 3.3, 3.6], 'latest': [1.96, 3.2, 4.1]}],
    [{'cid': 2, 'latest': [1.96, 3.2, 4.1]}],
])
def test_explicit_snapshot_rejects_mismatched_batch(items):
    from engines.feature_extractor import devig_market_batch
    with pytest.raises(ValueError):
        devig_market_batch(items, _snapshot())


@pytest.mark.parametrize('stream', ['q2', 'q5', 'q6'])
def test_explicit_snapshot_rejects_quote_without_a_real_clock(stream):
    from engines.feature_extractor import devig_market_batch
    snapshot = _snapshot()
    if stream == 'q2':
        snapshot[stream][0]['特征关键帧'][0][0] = 'not a time'
    else:
        left, right = ('主水', '客水') if stream == 'q5' else ('大球', '小球')
        snapshot[stream] = [{'机构编号': 47, '原记录序号': 1, '变盘时间': None,
                             left: .9, '盘口': '.25' if stream == 'q5' else '2.5', right: 1}]
    with pytest.raises(ValueError, match='clock'):
        devig_market_batch([{'cid': 177, 'latest': [1.96, 3.2, 4.1]}], snapshot)


def test_minimal_array_snapshot_and_lean_result_match_full_object():
    from engines.feature_extractor import devig_market_batch
    full = _snapshot()
    minimal = {k: full[k] for k in ('kickoff_at', 'evidence_cutoff_at')}
    minimal.update(q2=[[177, full['q2'][0]['特征关键帧']]], q5=[], q6=[])
    items = [{'cid': 177, 'latest': [1.96, 3.2, 4.1]}]
    compact = devig_market_batch(items, minimal)
    original = devig_market_batch(items, full)
    assert compact == original
    assert set(compact) == set(OoEpcCalculator.solve_batch(items)) | {
        'market_probs', 'market_source', 'market_features'}


@pytest.mark.parametrize('field,value', [
    ('状态', '滚'), ('状态', '滚球'), ('status', 'live'), ('state', 'in_play'), ('is_live', True),
])
@pytest.mark.parametrize('stream', ['q2', 'q5', 'q6', 'items'])
def test_external_quote_payload_rejects_live_state_aliases(stream, field, value):
    from engines.feature_extractor import devig_market_batch
    snapshot = _snapshot()
    items = [{'cid': 177, 'latest': [1.96, 3.2, 4.1]}]
    if stream == 'items':
        items[0][field] = value
    elif stream != 'q2':
        left, right = ('主水', '客水') if stream == 'q5' else ('大球', '小球')
        snapshot[stream] = [{'机构编号': 47, '原记录序号': 1, '变盘时间': '2026-12-08 18:00',
                             left: .9, '盘口': '.25' if stream == 'q5' else '2.5', right: 1}]
    if stream != 'items':
        snapshot[stream][0][field] = value
    with pytest.raises(ValueError, match='live'):
        devig_market_batch(items, snapshot)


def test_snapshot_named_statistics_and_per_book_recent_anchors():
    from engines.feature_extractor import devig_market_batch
    snapshot = _snapshot()
    snapshot['q2'] = [
        {'机构编号': 177, '特征关键帧': [
            ['2026-12-07 10:00', 1, 4, 4, 2], ['2026-12-08 16:00', 2, 4, 4, 2],
            ['2026-12-08 19:00', 3, 2, 4, 4]]},
        {'机构编号': 545, '特征关键帧': [
            ['2026-12-07 10:00', 4, 2, 4, 4], ['2026-12-08 15:00', 5, 4, 2, 4],
            ['2026-12-08 18:00', 6, 4, 4, 2]]}]
    items = [{'cid': 177, 'latest': [2, 4, 4]}, {'cid': 545, 'latest': [4, 4, 2]}]
    out = devig_market_batch(items, snapshot)
    raw = out['market_features']
    assert out['market_probs'] == [.5, .25, .25]
    assert raw['euro_dispersion_pp'] == 12.5  # Population SD of 50% and 25%, not their range.
    assert raw['lead_lag_gap'] == .5
    assert raw['delta_p_fav_full'] == 0
    assert raw['delta_p_home_3h'] == .125
    assert raw['delta_p_draw_3h'] == -.125
    assert raw['delta_p_away_3h'] == 0
    assert raw['n_euro_paired_3h'] == raw['n_euro_paired_full'] == 2
    assert raw['draw_odds_top5'] is raw['draw_odds_top5_mean'] is None
    assert raw['n_draw_top5'] == 1
    assert 'draw_odds_top5' in raw['missing_features']
    vector = vectorize_market_features(raw, 14, out['market_probs'])
    assert vector[0] == 0  # Observed zero remains distinguishable from missing.
    assert vector[8] is None

    missing = deepcopy(snapshot)
    missing['q2'][0]['特征关键帧'] = [['2026-12-08 19:00', 3, 2, 4, 4]]
    missing['q2'][1]['特征关键帧'] = [['2026-12-08 18:00', 6, 4, 4, 2]]
    out_missing = devig_market_batch(items, missing)
    assert vectorize_market_features(out_missing['market_features'], 14, out_missing['market_probs'])[:3] == [None, None, None]
    assert out_missing['market_features']['delta_p_fav_full'] is None
    assert out_missing['market_features']['n_euro_paired_3h'] == 0


def test_as_of_snapshot_and_sporttery_isolation(tmp_path):
    db = tmp_path / 'fixture.db'
    _build_synthetic_match_db(db, inject_live_rows=True)
    cutoff = '2026-12-08T11:00:00Z'
    prior = extract_features_from_db(db, cutoff)
    assert prior['market_source'] == 'pinnacle_177'
    assert len(prior['vector_14']) == 14
    assert prior['vector_14'] == vectorize_market_features(
        prior['raw_tri_market_features'], active_dim=14, probs=prior['market_probs'])
    assert prior['vector_14'][12] == pytest.approx(1.02 - .84)
    expected = OoEpcCalculator.calculate([1.65, 3, 4.8])[0] - OoEpcCalculator.calculate([1.96, 3.2, 4.1])[0]
    assert prior['vector_14'][13] == pytest.approx(expected, abs=1e-9)
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute('UPDATE 欧指变盘 SET 主胜赔率=2.90 WHERE 机构编号=1129')
    altered = extract_features_from_db(db, cutoff)
    assert altered['market_probs'] == prior['market_probs']
    assert altered['vector_14'][:-1] == prior['vector_14'][:-1]
    assert altered['vector_14'][-1] != prior['vector_14'][-1]
    for invalid in ('2026-12-08 20:00', '2026-12-08', '', 'as of 2026-12-08 12:00'):
        with pytest.raises(ValueError, match='cutoff'):
            extract_features_from_db(db, invalid)


def test_exact_devig_to_receipt_and_source_audit(tmp_path, monkeypatch):
    import hashlib
    from engines import arbiter, qualification
    from arbiter_samples import request
    db = tmp_path / 'fixture.db'
    _build_synthetic_match_db(db)
    cutoff = '2026-12-08T11:00:00Z'
    feature = extract_features_from_db(db, cutoff)
    odds = [1.96, 3.2, 4.1]
    latest = OoEpcCalculator.solve_batch([{'cid':177,'latest':odds}])['results'][0]['latest']
    exact = latest['unrounded_probs']
    assert exact == OoEpcCalculator.solve_triple(odds)['unrounded_probs'] == feature['market_probs']
    assert exact != list(latest['prob_1x2'].values())
    monkeypatch.setenv('SPORTS_MATH_RESIDUAL_STATE', str(tmp_path/'absent.json'))
    x = request(feature['match_id'], cutoff, feature['kickoff_at'], hashlib.sha256(db.read_bytes()).hexdigest(), exact)
    x.update(market_features=feature['raw_tri_market_features'],
             ah_tier=arbiter._classify_ah_line(abs(feature['raw_tri_market_features']['ah_line_latest'])))
    receipt = arbiter.arbitrate_primary_1x2(**x)
    assert arbiter.verify_receipt(receipt) == []
    row = dict(match_id=x['matchId'], sales_date=feature['sales_date'], inputs=receipt['inputs'])
    assert not qualification.source_error(row,db,feature)
    # 15-digit YAML float serialization noise (~1e-15) must NOT trigger PRIOR_MISMATCH
    yaml_15 = [float(f'{v:.15g}') for v in exact]
    assert not qualification.source_error(row, db, dict(feature, market_probs=yaml_15))
    assert qualification.source_error(row,db,dict(feature,market_probs=latest['prob_1x2'])) == 'PRIOR_MISMATCH'
    # The display-only comparison is decision evidence even though it is outside the vector.
    for key, value in (('n_draw_top5', 99), ('missing_features', ['absent'])):
        changed = deepcopy(row)
        changed['inputs']['market_features'][key] = value
        assert qualification.source_error(changed, db, feature) == 'FEATURE_MISMATCH'


def test_missing_is_not_a_zero_or_a_synthetic_quote(tmp_path):
    db = tmp_path / 'fixture.db'
    _build_synthetic_match_db(db)
    early = '2026-12-08 12:00'
    before = extract_features_from_db(db, early)
    assert before['vector_14'][10:12] == [None, None]
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("UPDATE 欧指变盘 SET 主胜赔率=6 WHERE 变盘时间 > ?", (early,))
        conn.execute("UPDATE 大小球变盘 SET 大球=0.4 WHERE 变盘时间 > ?", (early,))
        conn.execute("UPDATE 亚盘变盘 SET 主水=1.5 WHERE 变盘时间 > ?", (early,))
    assert extract_features_from_db(db, early) == before
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute('DELETE FROM 欧指变盘 WHERE 机构编号 IN (1129,177)')
        conn.execute('DELETE FROM 亚盘变盘')
        conn.execute('UPDATE 大小球变盘 SET 大球=0')
    missing = extract_features_from_db(db, early)
    assert missing['market_source'] == 'non_sporttery_consensus'
    assert missing['vector_14'][10:] == [None] * 4
    assert missing['vector_14'][5] is None


def test_draw_shift_and_shallow_trap_require_paired_books(tmp_path):
    db = tmp_path / 'fixture.db'
    _build_synthetic_match_db(db)
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute('DELETE FROM 欧指变盘 WHERE 机构编号 != 177')
        conn.execute("UPDATE 欧指变盘 SET 主胜赔率=2.6, 平局赔率=2.90 WHERE 变盘时间='2026-12-08 19:00'")
        conn.execute("UPDATE 亚盘变盘 SET 盘口='0.25', 主水=1, 客水=0.9")
    opening = OoEpcCalculator.calculate([2.10, 3.30, 3.60])
    latest = OoEpcCalculator.calculate([2.6, 2.90, 4.1])
    vec = extract_features_from_db(db)['vector_14']
    assert vec[10] == pytest.approx(opening[0] - latest[0], abs=1e-9)
    assert vec[11] == pytest.approx(latest[1] - opening[1], abs=1e-9)
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("INSERT INTO 亚盘变盘 SELECT 比赛ID,机构编号,机构,状态,'2026-12-08 14:00',主水,'0.75',客水 FROM 亚盘变盘 WHERE 状态='早'")
    assert extract_features_from_db(db)['vector_14'][10] == 0


def test_partial_latest_quote_does_not_resurrect_old_water(tmp_path):
    db = tmp_path / 'fixture.db'
    _build_synthetic_match_db(db)
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute('UPDATE 大小球变盘 SET 大球=0 WHERE 变盘时间=(SELECT MAX(变盘时间) FROM 大小球变盘)')
        conn.execute('UPDATE 亚盘变盘 SET 主水=0 WHERE 变盘时间=(SELECT MAX(变盘时间) FROM 亚盘变盘)')
    result = extract_features_from_db(db)
    assert result['vector_14'][12] is None
    assert result['vector_14'][5] is None
    assert vectorize_market_features(result['features_dict'], 14) == result['vector_14']
    early = extract_features_from_db(db, '2026-12-08 12:00')
    assert early['vector_14'][:3] == [None]*3
    assert vectorize_market_features({}, 14) == [None]*14


def test_subsecond_cutoff_and_bad_timezone(tmp_path):
    db = tmp_path / 'fixture.db'
    _build_synthetic_match_db(db)
    cutoff = '2026-12-08T11:00:00.010Z'
    before = extract_features_from_db(db, cutoff)
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("INSERT INTO 欧指变盘 SELECT 比赛ID,机构编号,机构,'2026-12-08 19:00:00.011',1.3,5,10,0,0,0,'1x2d.js' FROM 欧指变盘 WHERE 机构编号=177 LIMIT 1")
    assert extract_features_from_db(db, cutoff) == before
    with pytest.raises(ValueError, match='cutoff_time'):
        extract_features_from_db(db, '2026-12-08T10:00:00+99:99')


def test_ah_retreat_fields_isomorphism_and_v3_source_audit_compat(tmp_path, monkeypatch):
    import hashlib
    from engines import arbiter, qualification
    from engines.feature_extractor import devig_market_batch
    from arbiter_samples import request

    # Build a synthetic 7-book AH match matching 3004003 shape:
    # 4 books hold -0.5 at full water (>=1.00, 0 low water on -0.5),
    # 2 books retreat -0.5 -> -0.25 at low water (0.78, 0.80),
    # 1 book stays at -0.25 at low water (0.72).
    # In Titan DB convention, positive '0.5' means home giving 0.5 (-0.5 in ah_home).
    db = tmp_path / 'retreat_fixture.db'
    _build_synthetic_match_db(db)
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute('DELETE FROM 亚盘变盘')
        rows = [
            # 4 books holding -0.5 at full water (home water >= 1.00, away water < 1.00)
            (1,  '2026-12-07 10:00', 0.90, '0.5', 0.95),
            (1,  '2026-12-08 18:00', 1.04, '0.5', 0.82),
            (3,  '2026-12-07 10:00', 0.92, '0.5', 0.93),
            (3,  '2026-12-08 18:00', 1.06, '0.5', 0.80),
            (8,  '2026-12-07 10:00', 0.91, '0.5', 0.94),
            (8,  '2026-12-08 18:00', 1.09, '0.5', 0.78),
            (12, '2026-12-07 10:00', 0.90, '0.5', 0.95),
            (12, '2026-12-08 18:00', 1.00, '0.5', 0.86),
            # 2 books retreating -0.5 -> -0.25 at low water
            (42, '2026-12-07 10:00', 0.92, '0.5', 0.93),
            (42, '2026-12-08 18:00', 0.78, '0.25', 1.08),
            (47, '2026-12-07 10:00', 0.91, '0.5', 0.94),
            (47, '2026-12-08 18:00', 0.80, '0.25', 1.06),
            # 1 book staying at -0.25 at low water
            (48, '2026-12-07 10:00', 0.75, '0.25', 1.10),
            (48, '2026-12-08 18:00', 0.72, '0.25', 1.14),
        ]
        for idx, (cid, ts, hw, ln, aw) in enumerate(rows, 1):
            conn.execute(
                "INSERT INTO 亚盘变盘 (比赛ID,机构编号,机构,状态,变盘时间,主水,盘口,客水) VALUES (?,?,?,?,?,?,?,?)",
                ('9990001', cid, f'B{cid}', '即' if idx % 2 == 0 else '早', ts, hw, ln, aw),
            )
    cutoff = '2026-12-08T11:00:00Z'
    offline = extract_features_from_db(db, cutoff)
    raw = offline['raw_tri_market_features']
    # Legacy count unchanged (all 3 shallow/retreated low-water books counted)
    assert raw['ah_fav_low_water_count'] == 3
    # New physical counts
    assert raw['ah_retreated_books_count'] == 2
    assert raw['ah_full_water_books_count'] == 4
    assert raw['ah_same_line_low_water_count'] == 0

    # AE6: online devig_market_batch matches offline extract_features_from_db on all keys.
    with closing(sqlite3.connect(db)) as conn:
        q2_raw = conn.execute(
            "SELECT 机构编号, 变盘时间, rowid, 主胜赔率, 平局赔率, 客胜赔率 FROM 欧指变盘 ORDER BY 机构编号, 变盘时间, rowid"
        ).fetchall()
        q5_raw = conn.execute(
            "SELECT 机构编号, 变盘时间, rowid, 主水, 盘口, 客水 FROM 亚盘变盘 ORDER BY 机构编号, 变盘时间, rowid"
        ).fetchall()
        q6_raw = conn.execute(
            "SELECT 机构编号, 变盘时间, rowid, 大球, 盘口, 小球 FROM 大小球变盘 ORDER BY 机构编号, 变盘时间, rowid"
        ).fetchall()
    from engines.feature_extractor import CORE_EURO_8_CIDS
    by_cid = {}
    for cid, ts, rid, h, d, aw in q2_raw:
        by_cid.setdefault(cid, []).append([ts, rid, h, d, aw])
    items = [{'cid': cid, 'open': frames[0][2:], 'latest': frames[-1][2:]}
             for cid, frames in by_cid.items() if cid in CORE_EURO_8_CIDS]
    snapshot = {
        'kickoff_at': offline['kickoff_at'],
        'evidence_cutoff_at': cutoff,
        'q2': [[cid, frames] for cid, frames in by_cid.items()],
        'q5': [list(r) for r in q5_raw],
        'q6': [list(r) for r in q6_raw],
    }
    online = devig_market_batch(items, snapshot)
    assert online['market_features'] == raw

    # AE4: qualification.source_error tolerates the 3 additive keys when absent from frozen v3 receipt,
    # while still rejecting modified shared keys or unknown extra keys.
    monkeypatch.setenv('SPORTS_MATH_RESIDUAL_STATE', str(tmp_path / 'absent.json'))
    legacy_mf = {k: v for k, v in raw.items()
                 if k not in ('ah_retreated_books_count', 'ah_full_water_books_count', 'ah_same_line_low_water_count')}
    x = request(offline['match_id'], cutoff, offline['kickoff_at'],
                hashlib.sha256(db.read_bytes()).hexdigest(), offline['market_probs'])
    x.update(market_features=legacy_mf, ah_tier=arbiter._classify_ah_line(abs(legacy_mf['ah_line_latest'])))
    receipt = arbiter.arbitrate_primary_1x2(**x)
    row = dict(match_id=x['matchId'], sales_date=offline['sales_date'],
               strategy_version='primary-1x2-v3', inputs=receipt['inputs'])
    assert qualification.source_error(row, db, offline) is None
    bad_shared = deepcopy(row)
    bad_shared['inputs']['market_features']['n_ah_books'] = 99
    assert qualification.source_error(bad_shared, db, offline) == 'FEATURE_MISMATCH'
    bad_extra = deepcopy(row)
    bad_extra['inputs']['market_features']['unknown_extra_key'] = 1
    assert qualification.source_error(bad_extra, db, offline) == 'FEATURE_MISMATCH'
    bad_new_val = deepcopy(row)
    bad_new_val['inputs']['market_features']['ah_retreated_books_count'] = 99
    assert qualification.source_error(bad_new_val, db, offline) == 'FEATURE_MISMATCH'

    # AE5: empty AH series emits None (never 0) for all 3 new fields.
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute('DELETE FROM 亚盘变盘')
    no_ah = extract_features_from_db(db, cutoff)['raw_tri_market_features']
    assert no_ah['ah_retreated_books_count'] is None
    assert no_ah['ah_full_water_books_count'] is None
    assert no_ah['ah_same_line_low_water_count'] is None
