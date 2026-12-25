"""Isolated qualification and paired scoring, never the production ledgers."""
import sys
from pathlib import Path

import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from arbiter_samples import samples
from engines import arbiter as a, qualification as q, sync


def test_cold_start_and_late_result_isolation():
    rows = samples(8)
    rows[0]['result_available_at'] = '2027-02-02T09:00:01+08:00'
    result = q.evaluate(rows, n_wf=240)
    assert result['gate'] == 'INSUFFICIENT_EVIDENCE'
    assert result['tracks']['residual']['n_evaluable'] == 0
    assert [f['n_train'] for f in result['folds']] == [0, 3]
    assert result['tracks']['physical']['n_evaluable'] == 8
    rows[-1]['outcome'] = 'A'
    assert result['folds'] == q.evaluate(rows[::-1], n_wf=240)['folds']
    with pytest.raises(ValueError):
        q.evaluate(rows, n_wf=240, min_train=79)


def test_sc1_all_checks_and_partial_combinations():
    good = dict(n_evaluable=10, paired=10, contributions=9, flip_net_gain=1, ablation_gain=1,
                brier_delta=0., logloss_delta=0., oos_primary_hit_rate=.6, market_fav_hit_rate=.5)
    assert q.grade(good, 240, 10, True) == 'ACTIVE_ELIGIBLE'
    for n, ready, needed in [(239,True,10),(240,False,10),(240,True,11),(240,True,None)]:
        assert q.grade(good,n,needed,ready) == 'INSUFFICIENT_EVIDENCE'
    for key,value in dict(logloss_delta=1e-10,brier_delta=.01,ablation_gain=0,flip_net_gain=0,
                          contributions=0,paired=0,oos_primary_hit_rate=.5).items():
        assert q.grade(dict(good,**{key:value}),240,10,True) != 'ACTIVE_ELIGIBLE'


def test_publication_atomicity_and_time(tmp_path, monkeypatch):
    state, features = tmp_path/'state.json',tmp_path/'features.jsonl'
    rows = samples()
    as_of = '2027-02-05T12:00:00+08:00'
    s = q.refresh_state(rows,state,features,as_of=as_of)
    assert not s['residual_feedback_eligible'] and not q.validated_policy(s,as_of)
    before = state.read_bytes(),features.read_bytes()
    monkeypatch.setattr(q,'save_residual_state',lambda *_: (_ for _ in ()).throw(OSError('interrupted')))
    with pytest.raises(OSError):
        q.refresh_state(samples(8),state,features,as_of=as_of)
    assert before == (state.read_bytes(),features.read_bytes())
    assert not q.validated_policy({'publication':{'authorized':True}},as_of)


def test_unverified_never_borrows_market_and_alerts_deduplicate():
    row = dict(match_id='1',outcome='H',probs=[.5,.2,.3],sales_date='2027-01-02')
    assert sync._compute_primary_ab_eval([row],[])['n_total'] == 0
    actual = dict(row,actual_1x2_primary='D',settlement_status='unverified')
    assert sync._compute_primary_ab_eval([actual],[])['n_total'] == 0
    settled = dict(actual,settlement_status='verified',fused_probs=[.3,.5,.2])
    r = sync._compute_primary_ab_eval([settled,dict(row,score_source='residual')],[])
    assert r['n_total'] == 1 and r['flip_net_gain'] == -1
    obs = dict(row, entity_id='engine:va_mondrian',available=True,authorized=True,changed_primary=False,
               settlement_status='verified',strategy_version=a.STRATEGY)
    assert not sync.engine_activity([obs,obs])['alerts']
    other = dict(obs,match_id='2',sales_date='2027-01-03')
    assert sync.engine_activity([obs,other])['alerts'][0]['entity_id'] == obs['entity_id']
    active = dict(other,match_id='3',sales_date='2027-01-04',changed_primary=True)
    assert not sync.engine_activity([obs,other,active])['alerts']


def test_legacy_hits_do_not_raise_verified_primary_gain():
    old = dict(match_id='1', sales_date='2026-12-01', outcome='D', probs=[.5,.2,.3],
               actual_1x2_primary='D', settlement_status='legacy_unverified')
    new = dict(old, match_id='2', sales_date='2027-02-01', outcome='H', settlement_status='verified',
               fused_probs=[.3,.5,.2], strategy_version=a.STRATEGY)
    report = sync._compute_primary_ab_eval([old,new],[])
    assert report['n_total'] == 2 and report['flip_net_gain'] == 0
    assert report['nonfav_capture'] == dict(n=1, hits=1, rejected=1, capture_rate=1.0, reject_rate=1.0)
    assert report['by_status']['legacy_unverified']['flip_net_gain'] == 1
    assert report['by_status']['verified']['flip_net_gain'] == -1
    assert report['by_status']['verified']['actual_primary_hit_rate'] == 0
    assert report['by_status']['verified']['n_total'] == 1


def test_change_does_not_require_different_hits():
    row = dict(samples(1)[0], outcome='A')
    pair = q._pair(row, 'D', [.3,.5,.2], 'H', True)
    stats = q.summarize([pair])
    assert stats['changes'] == stats['flip_both_wrong'] == 1
    assert stats['ablation_gain'] == stats['flip_net_gain'] == 0


def test_training_needs_verified_delivery_and_rejects_mixed_identity():
    row = samples(1)[0]
    missing = dict(row)
    missing.pop('settlement_status', None)
    for bad in (missing, dict(row, actual_1x2_primary=None), dict(row, result_sha256=''),
                dict(row, known_answer_replay=True), dict(row, strategy_version='old')):
        assert not q._prepare([bad])[0]
    assert not q._prepare([row, dict(row, outcome='D')])[0]


def test_freeze_uses_only_known_results_and_cannot_be_rewritten(tmp_path):
    rows = samples(12)
    for r in rows[4:8]:
        r['actual_1x2_primary'] = 'D' if r['outcome']=='D' else 'H'
    as_of = '2027-02-03T00:00:00+08:00'
    s = q.register(rows, as_of=as_of, detectable_gain=.2)
    assert s and s['start']=='2027-02-04' and s['needed'] > 0
    assert s == q.register(rows[:8], as_of=as_of, detectable_gain=.2)
    assert not q._registered(dict(s, needed=1))
    state, ledger = tmp_path/'state.json', tmp_path/'features.jsonl'
    frozen = q.refresh_state(rows[:8],state,ledger,as_of=as_of,schedule=s)
    assert frozen['publication']['schedule']==s and not q.validated_policy(frozen,as_of)
    with pytest.raises(ValueError):
        q.refresh_state(rows,state,ledger,as_of='2027-02-04T12:00:00+08:00',schedule=dict(s,needed=1))
    with pytest.raises(ValueError):
        q.refresh_state(rows,tmp_path/'new.json',tmp_path/'new.jsonl',as_of='2027-02-04T12:00:00+08:00',schedule=s)


def test_registration_advice_is_read_only_and_separate_from_authority(tmp_path):
    rows = samples(8)
    at = '2027-02-03T01:00:00+08:00'
    def check(rows, schedule=None, stamp=at):
        return q.evaluate(rows, n_wf=len(rows), schedule=schedule, as_of=stamp)['coverage']['registration']
    assert check([])['reason'] == 'INSUFFICIENT_DEVELOPMENT'
    assert check(rows)['reason'] == 'NO_DEVELOPMENT_VARIATION'
    rows[5]['actual_1x2_primary'] = 'D'
    assert check(rows)['reason'] == 'DETECTABLE_GAIN_REQUIRED'
    s = q.register(rows, as_of=at, detectable_gain=.7)
    assert check(rows, s)['status'] == 'FROZEN'
    assert check(rows, s, s['expires']+'T00:00:00+08:00')['status'] == 'EXPIRED'
    assert not list(tmp_path.iterdir())


def test_valid_14d_oos_training_is_not_an_authorization(tmp_path):
    rows = samples(88)
    state, ledger = tmp_path/'state.json', tmp_path/'features.jsonl'
    now = '2027-02-26T01:00:00+08:00'
    trained = q.refresh_state(rows,state,ledger,as_of=now)
    assert trained['fit_status']=='ok' and trained['active_dim']==14 and trained['n_train']==88
    pub = trained['publication']
    assert len([c for c in pub['calibration'] if c['score_source']=='residual']) == 4
    assert pub['coverage']['cold_start']==84 and pub['gate']==q.INSUFFICIENT
    assert not q.validated_policy(trained,now) and not trained['residual_feedback_eligible']
    assert q.current_snapshot(trained,now) and not q.current_snapshot(trained,rows[0]['cutoff_time'])
    assert not q.current_snapshot(dict(trained,active_dim=10),now)
    assert pub['tracks']['actual']['corp']['identity_error'] < 1e-9
    assert pub['tracks']['residual']['n_evaluable']==0
    assert pub['coverage']['candidates']['residual']['available']==4


def test_atomic_commit_failure_and_mixed_generation(tmp_path, monkeypatch):
    state, ledger = tmp_path/'state.json', tmp_path/'features.jsonl'
    now = '2027-02-05T12:00:00+08:00'
    q.refresh_state(samples(6),state,ledger,as_of=now)
    previous = state.read_bytes(), ledger.read_bytes()
    replace = q.os.replace

    def fail_commit(src, dst):
        if Path(dst) == state:
            raise OSError('commit interrupted')
        replace(src,dst)

    with monkeypatch.context() as patch:
        patch.setattr(q.os,'replace',fail_commit)
        with pytest.raises(OSError,match='commit interrupted'):
            q.refresh_state(samples(8),state,ledger,as_of=now)
    assert previous == (state.read_bytes(),ledger.read_bytes())
    ledger.write_bytes(b'{}\n')
    with pytest.raises(ValueError,match='generation'):
        q.refresh_state(samples(8),state,ledger,as_of=now)
    ledger.write_bytes(previous[1])
    assert q.refresh_state(samples(8),state,ledger,as_of=now)['n_train'] == 8


def test_new_strategy_migrates_integrity_without_authority(tmp_path, monkeypatch):
    monkeypatch.setattr(a,'STRATEGY',getattr(a,'LEGACY_STRATEGY','primary-1x2-v1'))
    state, ledger = tmp_path/'state.json', tmp_path/'features.jsonl'
    now = '2027-02-05T12:00:00+08:00'
    rows = samples(8)
    schedule = q.register(rows,as_of=now,detectable_gain=.7)
    old = q.refresh_state(rows,state,ledger,as_of=now,schedule=schedule)
    monkeypatch.setattr(a,'STRATEGY','primary-1x2-v2')
    assert not q.current_snapshot(old,now) and not q.validated_policy(old,now)
    new = q.refresh_state(rows,state,ledger,as_of=now)
    assert new['publication']['strategy_version'] == a.STRATEGY
    assert new['publication']['schedule'] is None
    assert not new['publication']['policy'].get('weights')
    assert new['n_train'] == 0


def test_unavailable_results_are_reported_and_do_not_count_as_past_coverage():
    rows = samples(8)
    now = '2027-02-02T12:00:00+08:00'
    report = q.evaluate(rows, n_wf=8, as_of=now)
    assert report['coverage']['verified'] == 4
    assert report['coverage']['rejected'] == {'RESULT_NOT_YET_AVAILABLE':4}
    assert q._coverage_at(rows, 8, q.instant(now)) == 4
    assert q._coverage_at(rows, 8, q.instant('2027-02-02T20:59:59+08:00')) == 4
    assert q._coverage_at(rows, 8, q.instant('2027-02-02T21:00:00+08:00')) == 8


def test_real_frozen_single_promotion_expiry_and_reassessment(tmp_path, monkeypatch):
    """Separable signal. A fitted model can only be used after a future whole-day test."""
    from datetime import datetime, timedelta
    rows = samples(126)
    for i, row in enumerate(rows):
        t = datetime.fromisoformat('2027-02-01T12:00:00+08:00') + timedelta(days=0 if i<80 else 1 if i<84 else 3)
        x = row['inputs']
        for src in x['evidence']['sources'].values():
            src['at'] = t.isoformat()
        x.update(evidence_cutoff_at=t.isoformat(), kickoff_at=(t+timedelta(hours=4)).isoformat())
        row.update(cutoff_time=t.isoformat(), kickoff_at=x['kickoff_at'], sales_date=t.date().isoformat(),
                   result_available_at=(t+timedelta(hours=6)).isoformat(),input_sha256=a.digest(x),
                   actual_1x2_primary='D' if i==81 else 'H')
        row['result_sha256'] = a.digest([x, row['actual_1x2_primary']])
    old = [dict(match_id=str(9000000+i), sales_date='2027-01-01', cutoff_time='2027-01-01 11:00',
                kickoff_at='2027-01-01 15:00', result_available_at='2027-01-01 17:00',
                settlement_status='unverified') for i in range(156)]
    state, features = tmp_path/'state.json', tmp_path/'features.jsonl'
    freeze = '2027-02-03T00:00:00+08:00'
    schedule = q.register(rows[:84], as_of=freeze, detectable_gain=.7)
    assert schedule['needed'] == 42
    initial = q.refresh_state(old+rows[:84],state,features,as_of=freeze,schedule=schedule,n_wf=240)
    assert not q.validated_policy(initial, freeze)
    issued = '2027-02-05T00:00:00+08:00'
    model = q.refresh_state(old+rows,state,features,as_of=issued,n_wf=282)
    policy = q.validated_policy(model, issued)
    assert policy and policy['weights'] == {'residual':1.}, model['publication']['tracks']['residual']
    # New observations after the single-layer window cannot retroactively grant it authority.
    late = [dict(r, result_available_at='2027-02-05 01:00') for r in old]
    replay = q.evaluate(late+rows, n_wf=282, schedule=schedule, as_of='2027-02-06 00:00')
    assert not replay['enabled'] and replay['qualification']['residual'] == q.INSUFFICIENT
    assert replay['tracks']['residual']['n_wf_at_close'] == 126
    assert replay['tracks']['unified']['n_wf_at_close'] == 282
    assert policy['evidence']['residual']['n_wf_at_close'] == 282
    assert not q.validated_policy(model,'2027-02-04 23:59')
    assert not q.validated_policy(model,'2027-02-07 00:00')
    assert not q.valid_grant(dict(policy, generation='0'*64),issued)
    monkeypatch.setenv('SPORTS_MATH_RESIDUAL_STATE', str(state))
    from arbiter_samples import request
    x = request('8888888','2027-02-05 10:00','2027-02-05 20:00')
    x['market_features']['delta_p_draw_full'] = .03
    live = a.arbitrate_primary_1x2(**x)
    assert live['recommended_primary'] == 'D' and live['primary_source']=='arbiter_fused'
    assert a.verify_receipt(live) == []
    assert live['layers']['residual']['changed_primary']
    with monkeypatch.context() as patch:
        patch.setattr(a,'STRATEGY','next-version')
        assert not q.validated_policy(model,issued)
    expired = q.refresh_state(old+rows,state,features,as_of='2027-02-07 00:00',n_wf=282)
    assert expired['health_state']=='EXPIRED' and not expired['residual_feedback_eligible']
    stamp = '2027-02-07 01:00'
    renewal = q.register(rows, as_of=stamp, detectable_gain=.7)
    fresh = q.refresh_state(old+rows,state,features,as_of=stamp,n_wf=282,schedule=renewal)
    assert fresh['publication']['schedule']==renewal and not q.validated_policy(fresh,stamp)
