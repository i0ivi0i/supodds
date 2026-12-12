"""Chronology and provenance of the 14-dimensional snapshot, using synthetic quotes only."""
from contextlib import closing
import sqlite3

import pytest

from test_residual_and_diagnostics import _build_synthetic_match_db
from engines.feature_extractor import extract_features_from_db, vectorize_market_features
from engines.devig import OoEpcCalculator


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
    assert qualification.source_error(row,db,dict(feature,market_probs=latest['prob_1x2'])) == 'PRIOR_MISMATCH'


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
