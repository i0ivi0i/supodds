"""Predictions can only use observations that have already settled."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines import common
from engines import arbiter as a, qualification as q, sync
from engines.bayesian import BayesianTrackerEngine as Bayesian
from engines.conformal import ConformalEngine as Conformal


@pytest.fixture
def history_repo(tmp_path, monkeypatch, request):
    """A delivered frozen card and three ledgers; no database is needed for repair."""
    import yaml
    from arbiter_samples import request as make_request
    monkeypatch.setenv('SPORTS_MATH_RESIDUAL_STATE', str(tmp_path/'absent.json'))
    x = make_request('1234567', '2027-02-01T12:00+08:00', '2027-02-01T16:00+08:00',
                     probs=getattr(request,'param',None))
    receipt = a.arbitrate_primary_1x2(**x)
    assert receipt['status'] == 'verified'
    labels = dict(H='胜',D='平',A='负')
    day = tmp_path/'data/2027-02-01'
    cards = day/'cards'
    cards.mkdir(parents=True)
    source = 'data/2027-02-01/meta.md:1'
    (day/'meta.md').write_text(
        '| 1234567 | 已完场 (1:0) |\n## 推荐\n<!-- published_at=2027-02-01T13:00:00+08:00 -->\n'
        f'| a | b | {labels[receipt["recommended_primary"]]} / {labels[receipt["recommended_secondary"]]} '
        f'<!-- primary:1234567 call-1 {receipt["result_sha256"]} --> | d | e | f | g | h |\n', encoding='utf-8')
    ms = dict(identity=dict(matchId=x['matchId'], kickoffTime=x['kickoff_at']),
        data_ref=dict(odds_cutoff=x['evidence_cutoff_at'], db_sha256=x['db_sha256'],
                      research=dict(analysis_phase='prematch'), task_completion=dict(status='completed')),
        decision=dict(primary=labels[receipt['recommended_primary']],
                      secondary=labels[receipt['recommended_secondary']], probabilities=dict(zip(('home','draw','away'),x['market_probs'])),
                      primary_arbiter=receipt, arbiter_call_id='call-1'))
    doc = dict(worker_receipt=dict(state='completed',matchId=x['matchId'],db_sha256=x['db_sha256']),
               announce=dict(memory_summary=ms, comprehensive_assessment=dict(picks={
                   '1x2_primary':ms['decision']['primary'], '1x2_secondary':ms['decision']['secondary']})))
    card_path = cards/'1234567.yaml'
    card_path.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding='utf-8')
    card = next(common.iter_settled_prematch_cards(str(tmp_path), '2027-02-01', include_goals=True))
    sample = q.card_sample(card, '2027-02-02T10:00+08:00')
    assert sample['settlement_status'] == 'verified'
    cf = list(sync._calibration_records(card, sample))
    cf[0].pop('cutoff_time')
    cf[0]['result_available_at'] = None
    br = Bayesian.records_for_card(*card, result_available_at='2027-02-02T10:00+08:00')
    for r in br:
        r.update(outcome='H', result_source=source)
    sample['result_available_at'] = None
    paths = [tmp_path/'data'/f'{n}.jsonl' for n in ('conformal_calibration','bayesian_tracker','residual_features')]
    for path, rows in zip(paths, (cf, br, [sample])):
        common.atomic_write_ledger(path, rows)
    return tmp_path, paths, card_path


def repair_call(root, **repair):
    return sync.sync_day_ledgers('2027-02-01', str(root), as_of='2027-02-02T13:00+08:00', repair=repair)


def test_repair_preview_apply_and_next_read(history_repo):
    root, paths, _ = history_repo
    before = {p:p.read_bytes() for p in root.rglob('*') if p.is_file()}
    preview = repair_call(root, mode='preview')
    assert preview['status'] == 'ok', preview
    assert before == {p:p.read_bytes() for p in root.rglob('*') if p.is_file()}
    assert preview['ledgers']['conformal']['repairable'] == 1
    assert preview['ledgers']['residual']['visible_after'] == 1
    assert preview['ledgers']['bayesian']['complete'] > 0
    assert preview['residual_publication']['derived_changes'][0]['match_id'] == '1234567'
    assert 'vector_14' in preview['residual_publication']['derived_changes'][0]['changes']
    applied = repair_call(root, mode='apply', preview_sha256=preview['preview_sha256'])
    assert applied['status'] == 'ok', applied
    rows = [common.load_ledger(p)[0] for p in paths]
    c, r = rows[0][0], rows[2][0]
    assert common.instant(c['cutoff_time']) == common.instant('2027-02-01T12:00:00+08:00')
    assert common.instant(c['result_available_at']) == common.instant('2027-02-02T02:00Z')
    for cutoff, n in [('2027-02-02T04:59:59Z',0), ('2027-02-02T05:00Z',1)]:
        assert len(Conformal._filter_causal(rows[0],common.instant(cutoff),None)) == n
        assert len([v for v in q._prepare([r])[0] if common.history_visible(v,common.instant(cutoff))]) == n
    assert q._prepare([r])[0]  # Preserved delivery and frozen inputs remain qualified.
    old = common.load_ledger(paths[2])[0]
    assert old[0]['input_sha256'] == r['input_sha256']
    repeat = repair_call(root, mode='preview')
    assert sum(v['repairable'] for v in repeat['ledgers'].values()) == 0
    snapshots = {p:p.read_bytes() for p in root.rglob('*') if p.is_file()}
    assert repair_call(root, mode='apply', preview_sha256=repeat['preview_sha256'])['status'] == 'ok'
    assert snapshots == {p:p.read_bytes() for p in root.rglob('*') if p.is_file()}


@pytest.mark.parametrize('change,reason', [
    ('replay','KNOWN_ANSWER_REPLAY'), ('outcome','OUTCOME_CONFLICT'),
    ('cutoff','CUTOFF_CONFLICT'), ('missing_card','MISSING_CARD'),
    ('delivery','MISSING_DELIVERY'), ('clock','MISSING_RESULT_EVIDENCE'),
    ('inputs','FROZEN_INPUT_CONFLICT')])
def test_repair_reports_identity_and_evidence(history_repo, change, reason):
    import yaml
    root, paths, card_path = history_repo
    if change in ('replay','delivery'):
        doc = yaml.safe_load(card_path.read_text(encoding='utf-8'))
        if change == 'replay':
            doc['known_answer_replay'] = True
        else:
            doc['worker_receipt']['state'] = 'ready_to_seal'
        card_path.write_text(yaml.safe_dump(doc,allow_unicode=True),encoding='utf-8')
    elif change == 'missing_card':
        card_path.unlink()
    else:
        rows = common.load_ledger(paths[1])[0]
        if change == 'outcome':
            rows[0]['outcome'] = 'A'
        elif change == 'cutoff':
            rows[0]['evidence_cutoff_at'] = '2027-02-01T11:00+08:00'
        elif change == 'inputs':
            rows[0]['market_probs'] = [.5,.3,.2]
        else:
            for row in rows:
                row.pop('result_source', None)
        common.atomic_write_ledger(paths[1],rows)
    before = [p.read_bytes() for p in paths]
    preview = repair_call(root, mode='preview')
    assert reason in {d['reason'] for d in preview['details']}, preview
    assert [p.read_bytes() for p in paths] == before
    if change in ('outcome','cutoff','inputs'):
        result = repair_call(root, mode='apply',preview_sha256=preview['preview_sha256'])
        assert result['error']['error_code'] == 'REPAIR_CONFLICT'
        assert [p.read_bytes() for p in paths] == before


def test_repair_source_digest_and_generation_guard(history_repo):
    root, paths, card = history_repo
    preview = repair_call(root,mode='preview')
    card.write_bytes(card.read_bytes()+b'\n')
    assert repair_call(root,mode='apply',preview_sha256=preview['preview_sha256'])['error']['error_code'] == 'REPAIR_SOURCE_CHANGED'
    # Publish the untouched old ledger first; out-of-band edits must remain detectable.
    state = root/'data/residual_model_state.json'
    old = common.load_ledger(paths[2])[0]
    q.refresh_state(old,state,paths[2],as_of='2027-02-02T13:00+08:00')
    original = paths[2].read_bytes()
    paths[2].write_bytes(original+b'{}\n')
    preview = repair_call(root,mode='preview')
    result = repair_call(root,mode='apply',preview_sha256=preview['preview_sha256'])
    assert result['error']['error_code'] == 'REPAIR_PUBLICATION_FAILED'
    assert 'generation' in result['error']['message']


def test_repair_excludes_untraceable_row_from_fit_without_mutating_it(history_repo):
    from arbiter_samples import samples
    root, paths, _ = history_repo
    orphan = samples(1)[0]
    assert q._reason(orphan) is None
    common.atomic_write_ledger(paths[2], common.load_ledger(paths[2])[0] + [orphan])
    preview = repair_call(root, mode='preview')
    assert preview['ledgers']['residual']['visible_after'] == 1
    assert preview['residual_publication']['coverage']['verified'] == 1
    result = repair_call(root, mode='apply', preview_sha256=preview['preview_sha256'])
    assert result['applied']
    state = q.load_residual_state(root/'data/residual_model_state.json')
    assert state['n_train'] == 1
    assert state['publication']['coverage'] == preview['residual_publication']['coverage']
    assert orphan in common.load_ledger(paths[2])[0]


def test_repair_read_failure_before_first_write_keeps_originals_untouched(history_repo, monkeypatch):
    root, paths, card = history_repo
    preview = repair_call(root, mode='preview')
    original = type(card).read_bytes
    reads, writes = [], []
    def read(p):
        if p == card:
            reads.append(p)
            if len(reads) == 2:
                raise OSError('recheck failed')
        return original(p)
    monkeypatch.setattr(type(card), 'read_bytes', read)
    monkeypatch.setattr(type(card), 'write_bytes', lambda p, raw: writes.append(p))
    result = repair_call(root, mode='apply', preview_sha256=preview['preview_sha256'])
    assert not writes
    assert result['error']['error_code'] == 'REPAIR_SOURCE_CHANGED'


@pytest.mark.parametrize('stage', ['conformal','bayesian','residual','cancel'])
def test_repair_rolls_back_each_publication_stage(history_repo, monkeypatch, stage):
    root, paths, _ = history_repo
    state = root/'data/residual_model_state.json'
    q.refresh_state(common.load_ledger(paths[2])[0],state,paths[2],as_of='2027-02-02T13:00+08:00')
    rows = common.load_ledger(paths[1])[0]
    rows[0]['cutoff_time'] = None
    common.atomic_write_ledger(paths[1],rows)
    preview = repair_call(root,mode='preview')
    before = {p:p.read_bytes() for p in (*paths,state)}
    def fail(*args,**kwargs):
        if stage == 'cancel':
            raise KeyboardInterrupt()
        raise OSError('repair interrupted')
    monkeypatch.setattr({'conformal':Conformal,'bayesian':Bayesian,'residual':q,'cancel':Bayesian}[stage],
                        'save_residual_state' if stage=='residual' else 'atomic_write_ledger', fail)
    if stage == 'cancel':
        with pytest.raises(KeyboardInterrupt):
            repair_call(root,mode='apply',preview_sha256=preview['preview_sha256'])
    else:
        result = repair_call(root,mode='apply',preview_sha256=preview['preview_sha256'])
        assert result['error']['error_code'] == 'REPAIR_PUBLICATION_FAILED'
    assert before == {p:p.read_bytes() for p in (*paths,state)}


def test_new_settlement_preserves_observation_provenance(history_repo):
    root, paths, _ = history_repo
    card = next(common.iter_settled_prematch_cards(str(root),'2027-02-01',include_goals=True))
    stamp = '2027-02-02T10:00+08:00'
    sample = q.card_sample(card,stamp)
    assert sample['result_source'] == 'data/2027-02-01/meta.md#1234567'
    for engine,records,name in (
        (Conformal,list(sync._calibration_records(card,sample)),'new-c.jsonl'),
        (Bayesian,Bayesian.records_for_card(*card,result_available_at=stamp),'new-b.jsonl')):
        path = root/name
        assert engine.record_outcomes(records,ledger_path=str(path))['status'] == 'ok'
        for row in common.load_ledger(path)[0]:
            assert common.instant(row['result_available_at']) == common.instant(stamp)
            assert row['result_source'] == sample['result_source']
            assert row['outcome'] == 'H'
            assert row['input_sha256'] == sample['input_sha256']
            assert row['result_sha256'] == sample['result_sha256']


def test_sync_reuses_the_original_observation_across_ledgers(history_repo):
    root, paths, _ = history_repo
    donor = common.load_ledger(paths[2])[0][0]
    donor.update(result_available_at='2027-02-02T02:00Z', result_source='data/2027-02-01/journal.md#1234567')
    common.atomic_write_ledger(paths[2], [donor])
    for path in paths[:2]:
        common.atomic_write_ledger(path, [])
    result = sync.sync_day_ledgers('2027-02-01', str(root))
    assert result['status'] == 'ok', result
    for path in paths:
        rows = common.load_ledger(path)[0]
        assert rows
        for row in rows:
            assert common.instant(row['result_available_at']) == common.instant('2027-02-02T02:00Z')
            assert row['result_source'] == 'data/2027-02-01/journal.md#1234567'


@pytest.mark.parametrize('engine', [Conformal, Bayesian])
def test_write_floor_keeps_its_own_result_source(history_repo, engine):
    root, _, _ = history_repo
    card = next(common.iter_settled_prematch_cards(str(root),'2027-02-01',include_goals=True))
    stamp = '2027-02-02T10:00+08:00'
    if engine is Conformal:
        prior = next(sync._calibration_records(card,q.card_sample(card,stamp)))
        new = dict(prior,score_source='residual',train_until='2027-01-31T08:00Z')
    else:
        prior, new = Bayesian.records_for_card(*card,result_available_at=stamp)[:2]
    path = root/'floor.jsonl'
    assert engine.record_outcomes([prior],ledger_path=str(path))['added_count'] == 1
    new.update(result_available_at='2027-02-02T09:00+08:00',result_source='journal.md#1234567')
    assert engine.record_outcomes([new],ledger_path=str(path))['added_count'] == 1
    for row in common.load_ledger(path)[0]:
        assert common.instant(row['result_available_at']) == common.instant(stamp)
        assert row['result_source'] == 'data/2027-02-01/meta.md#1234567'


def test_bayesian_retry_keeps_pre_digest_rows(history_repo):
    root, _, _ = history_repo
    card = next(common.iter_settled_prematch_cards(str(root),'2027-02-01',include_goals=True))
    records = Bayesian.records_for_card(*card,result_available_at='2027-02-02T10:00+08:00')
    path = root/'legacy.jsonl'
    old = [{k:v for k,v in r.items() if k not in ('input_sha256','result_sha256')} for r in records]
    written = Bayesian.record_outcomes(old,ledger_path=str(path))['engine_telemetry']['written']
    assert written > 0
    retry = Bayesian.record_outcomes(records,ledger_path=str(path))
    assert retry['engine_telemetry']['deduplicated'] == written


@pytest.mark.parametrize('history_repo',[[.4000004,.3599996,.24],[.4,.36,.2400000001]],indirect=True)
def test_repair_compares_exact_writer_canonical_predictions(history_repo):
    root, paths, _ = history_repo
    card = next(common.iter_settled_prematch_cards(str(root),'2027-02-01',include_goals=True))
    sample = q.card_sample(card,None)
    cf = root/'writer-c.jsonl'
    br = root/'writer-b.jsonl'
    assert Conformal.record_outcomes(list(sync._calibration_records(card,sample)),ledger_path=str(cf))['added_count'] == 1
    records = Bayesian.records_for_card(*card,result_available_at='2027-02-02T10:00+08:00')
    assert Bayesian.record_outcomes(records,ledger_path=str(br))['added_count'] > 0
    paths[0].write_bytes(cf.read_bytes())
    paths[1].write_bytes(br.read_bytes())
    preview = repair_call(root,mode='preview')
    assert not any(s['conflicts'] for s in preview['ledgers'].values()),preview['details']
    assert preview['ledgers']['conformal']['repairable'] == 1
    # An actually different canonical prediction is still a conflict, however small the difference.
    rows = common.load_ledger(paths[0])[0]
    rows[0]['probs'][0] += 1e-8
    common.atomic_write_ledger(paths[0],rows)
    preview = repair_call(root,mode='preview')
    assert preview['ledgers']['conformal']['conflicts'] == 1


@pytest.mark.parametrize('empty_source', [None, ' \t '])
def test_repair_requires_result_source_and_copies_donor_provenance(history_repo, empty_source):
    root, paths, _ = history_repo
    rows = common.load_ledger(paths[1])[0]
    for row in rows:
        row.pop('result_source',None)
        if empty_source is not None:
            row['result_source'] = empty_source
    common.atomic_write_ledger(paths[1],rows)
    preview = repair_call(root,mode='preview')
    assert preview['ledgers']['bayesian']['complete'] == 0
    assert preview['ledgers']['bayesian']['visible_after'] == 0
    assert preview['ledgers']['conformal']['repairable'] == 0
    assert preview['ledgers']['residual']['visible_after'] == 0
    source = 'data/2027-02-01/meta.md:1'
    rows[0]['result_source'] = source
    common.atomic_write_ledger(paths[1],rows)
    cr = common.load_ledger(paths[0])[0]
    cr[0].pop('result_source',None)
    common.atomic_write_ledger(paths[0],cr)
    preview = repair_call(root,mode='preview')
    assert repair_call(root,mode='apply',preview_sha256=preview['preview_sha256'])['status'] == 'ok'
    assert common.load_ledger(paths[0])[0][0]['result_source'] == source
    assert all(r['result_source'] == source for r in common.load_ledger(paths[1])[0])
    assert common.load_ledger(paths[2])[0][0]['result_source'] == 'data/2027-02-01/meta.md#1234567'


def test_clock_reuse_requires_same_frozen_identity():
    identity = dict(match_id='1234567',sales_date='2027-02-01',outcome='H',
                    cutoff_time='2027-02-01T12:00+08:00',kickoff_at='2027-02-01T16:00+08:00',
                    strategy_version='primary-1x2-v1',input_sha256='a'*64,result_sha256='c'*64)
    observation = dict(identity,result_available_at='2027-02-02T10:00+08:00',result_source='meta.md#1234567')
    conflict = dict(observation,evidence_cutoff_at='2027-02-01T04:00Z',cutoff_time='2027-02-01T11:00+08:00')
    other_version = dict(observation,strategy_version='another-version')
    for row in (conflict,other_version,dict(observation,outcome='D'),dict(observation,result_sha256='b'*64),
                dict(observation,result_source=None)):
        assert common.first_result_times([row],identity=identity) == {}
    assert common.first_result_times([observation],identity=identity) == {'1234567':observation['result_available_at']}


@pytest.mark.parametrize('changes,expected', [
    ({}, True),
    ({'result_available_at': '2026-01-01T10:00:00.001Z'}, False),
    ({'result_available_at': '2026-01-01 15:59'}, False),
    ({'result_available_at': None}, False),
    ({'known_answer_replay': 'true'}, False),
    ({'kickoff_at': None}, False),
    ({'kickoff_at': '2026-01-01 18:01'}, False),
    ({'cutoff_time': '2026-01-01 16:00'}, False),
    ({'cutoff_time': '2026-01-01'}, False),
    ({'evidence_cutoff_at': '2026-01-01T07:00:00Z'}, True),
    ({'evidence_cutoff_at': '2026-01-01T07:01:00Z'}, False),
])
def test_history_clock(changes, expected):
    row = {'cutoff_time': '2026-01-01 15:00', 'kickoff_at': '2026-01-01 16:00',
           'result_available_at': '2026-01-01 18:00', **changes}
    assert common.history_visible(row, common.parse_timestamp('2026-01-01T13:00:00Z')) is expected


def test_first_settlement_observation_uses_instants_and_ignores_replay():
    base = {'match_id': '1', 'kickoff_at': '2026-01-02T08:00Z'}
    old = dict(base, result_available_at='2026-01-02T18:00+08:00')
    later = dict(base, result_available_at='2026-01-02T11:00Z')
    invalid = dict(base, result_available_at='2026-01-02T07:00Z')
    replay = dict(base, result_available_at='2026-01-02T09:00Z', known_answer_replay=True)
    assert common.first_result_times([later, invalid], [replay, old, {}, base]) == {'1': old['result_available_at']}


def test_repair_observe_verified_results_breaks_chicken_egg_without_backdating(history_repo):
    import json
    root, paths, _ = history_repo
    # Strip result_available_at from all three ledgers to reproduce the legacy deadlock.
    for p in paths:
        rows = common.load_ledger(p)[0]
        for row in rows:
            row.pop('result_available_at', None)
            row.pop('result_source', None)
        p.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n', encoding='utf-8')
    blocked = repair_call(root, mode='preview')
    assert blocked['ledgers']['conformal']['repairable'] == 0
    # With observe_verified_results=True, verified rows stamp as_of without backdating past cutoffs.
    as_of = '2027-02-03T10:00:00+08:00'
    preview = sync.sync_day_ledgers('2027-02-01', str(root), as_of=as_of,
                                    repair={'mode': 'preview', 'observe_verified_results': True})
    assert preview['status'] == 'ok'
    assert preview['ledgers']['conformal']['repairable'] == 1
    assert preview['ledgers']['bayesian']['repairable'] > 0
    applied = sync.sync_day_ledgers('2027-02-01', str(root), as_of=as_of,
                                    repair={'mode': 'apply', 'observe_verified_results': True,
                                            'preview_sha256': preview['preview_sha256']})
    assert applied['status'] == 'ok'
    c_rows = common.load_ledger(paths[0])[0]
    assert c_rows[0]['result_available_at'] == as_of
    # Not visible at as_of (no backdating), visible 3h later for future matches.
    assert len(Conformal._filter_causal(c_rows, common.instant('2027-02-03T12:59:59+08:00'), None)) == 0
    assert len(Conformal._filter_causal(c_rows, common.instant('2027-02-03T13:00:00+08:00'), None)) == 1


def test_deliveries_row_level_and_later_section_published_at():
    sha1, sha2 = 'a' * 64, 'b' * 64
    text = (
        '## 推荐\n'
        '<!-- published_at=2027-01-01T22:41:00+08:00 -->\n'
        f'| 周五003 | A vs B | **胜** / 平 <!-- primary:3008440 c1 {sha1} --> | -1 | 2球 | p | d | l |\n'
        f'| 周五008 | C vs D | **平** / 胜 <!-- primary:3008442 c2 {sha2} --> <!-- published_at=2027-01-02T01:27:00+08:00 --> | +1 | 2球 | p | d | l |\n'
    )
    got = common.deliveries(text)
    assert got['3008440']['published_at'] == '2027-01-01T22:41:00+08:00'
    assert got['3008442']['published_at'] == '2027-01-02T01:27:00+08:00'

    # Later batch section for multiple late matches overwrites earlier section cleanly
    text_multi = (
        '## 推荐\n'
        '<!-- published_at=2027-01-01T22:41:00+08:00 -->\n'
        f'| 周五008 | C vs D | **平** / 胜 <!-- primary:3008442 c1 {sha1} --> | +1 | 2球 | p | d | l |\n'
        '## 推荐（凌晨临盘重推）\n'
        '<!-- published_at=2027-01-02T01:27:00+08:00 -->\n'
        f'| 周五008 | C vs D | **胜** / 平 <!-- primary:3008442 c2 {sha2} --> | +1 | 2球 | p | d | l |\n'
    )
    got_multi = common.deliveries(text_multi)
    assert got_multi['3008442']['primary'] == '胜'
    assert got_multi['3008442']['call_id'] == 'c2'
    assert got_multi['3008442']['published_at'] == '2027-01-02T01:27:00+08:00'

    # Same-section duplicate remains blocked as conflict
    text_dup = (
        '## 推荐\n'
        '<!-- published_at=2027-01-01T22:41:00+08:00 -->\n'
        f'| 周五008 | C vs D | **平** / 胜 <!-- primary:3008442 c1 {sha1} --> | +1 | 2球 | p | d | l |\n'
        f'| 周五008 | C vs D | **胜** / 平 <!-- primary:3008442 c2 {sha2} --> | +1 | 2球 | p | d | l |\n'
    )
    assert '3008442' not in common.deliveries(text_dup)


def test_settle_day_p0_upset_vs_p1_fav_lightweight_gate():
    import importlib.util
    sd_path = Path(__file__).resolve().parents[3] / 'skills/post-review/scripts/settle_day.py'
    spec = importlib.util.spec_from_file_location('settle_day_mod', sd_path)
    sd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sd)

    bundle = {
        'matches': [
            {
                'match_id': '9000001', 'review_priority': 'P1_FAV_MISS', 'miss_type': '1x2_only',
                '1x2': {'primary_hit': False},
            },
            {
                'match_id': '9000002', 'review_priority': 'P0A_TRAPPED_BY_FAV', 'miss_type': 'both',
                '1x2': {'primary_hit': False},
            },
            {
                'match_id': '9000003', 'review_priority': 'P0B_FORK_MISS', 'miss_type': '1x2_only',
                '1x2': {'primary_hit': False},
            },
            {
                'match_id': '9000004', 'review_priority': 'P0_UPSET_HIT', 'miss_type': None,
                '1x2': {'primary_hit': True},
            },
        ]
    }
    base_diag = {
        'blind_audit_summary': 'Aiyer盲审全量通过，过程零违规，反证均未触发。',
        'bayesian_summary': '贝叶斯与共形三账同步完成，健康度与冷门追踪正常。',
        'evo_summary': 'EvoOntology运行正常零报错。',
        'lesson': '今日无新教训。',
        'strategy_note': '正路降噪轻复盘，设局冷门P0A/P0B/P0_HIT重点复盘。',
        'aiyer_verdicts': {'9000001': '【未触发】', '9000002': '【未触发】', '9000003': '【未触发】', '9000004': '【未触发】'},
        'hits': {'9000004': '精准识破庄家设局平半满水与体彩诱买，首选冷平命中。'},
        'upset_hit_genes': {'9000004': '平半满水+2.25小球+体彩顺热剪刀差三盘共振抓平。'},
        'missed_primary': {
            # P1_FAV_MISS passes cleanly with lightweight residual_category + key_review!
            '9000001': {
                'residual_category': 'Noise',
                'key_review': '低赔正路顺穿打出，诚实入账且不触发削弱抓冷战法提案。',
            },
            # P0A_TRAPPED_BY_FAV and P0B_FORK_MISS MUST still fail strictly if missing MZ/5-dim/paper!
            '9000002': {
                'residual_category': 'Gap-1',
                'key_review': '盲跟热门被设局收割，故意缺五维测试门禁阻断。',
            },
            '9000003': {
                'residual_category': 'Noise',
                'key_review': '弃热成功但平客分叉偏，故意缺五维测试门禁阻断。',
            },
        },
    }
    violations = sd.validate_diagnosis(bundle, base_diag, {})
    assert not any(v['match_id'] in ('9000001', '9000004') for v in violations), violations
    for mid in ('9000002', '9000003'):
        p0_fields = {v['field'] for v in violations if v['match_id'] == mid}
        assert f'missed_primary.{mid}.mz_three_questions' in p0_fields
        assert f'missed_primary.{mid}.bookmaker_five_dims' in p0_fields
        assert f'missed_primary.{mid}.paper_source_ids' in p0_fields


def test_settle_day_scoped_match_ids_and_apply_guard():
    import importlib.util
    repo_root = Path(__file__).resolve().parents[3]
    sd_path = repo_root / 'skills/post-review/scripts/settle_day.py'
    spec = importlib.util.spec_from_file_location('settle_day_scoped', sd_path)
    sd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sd)

    # 1. Scoped audit returns only the requested match IDs
    audit = sd.run_day(repo_root, '2027-01-01', 'audit', match_ids=['3008451,3008443'])
    assert audit['status'] == 'ok'
    assert audit['scoped_match_ids'] == ['3008451', '3008443']
    assert [c['id'] for c in audit['cards']] == ['3008451', '3008443']
    assert audit['missing_cards'] == []

    # 2. Scoped settle filters matches, deep_review_cards, and score_provenance_gate
    settle = sd.run_day(repo_root, '2027-01-01', 'settle', match_ids=['3008451', '3008443'])
    assert settle['status'] == 'ok'
    assert settle['scoped_match_ids'] == ['3008451', '3008443']
    assert {m['id'] for m in settle['matches']} == {'3008451', '3008443'}
    assert settle['daily_summary']['evaluated_count'] == 2
    assert len(settle['score_provenance_gate']) == 2
    assert settle['untraded_matches'] == []

    # 3. Unknown match ID returns explicit error
    err = sd.run_day(repo_root, '2027-01-01', 'settle', match_ids=['9999999'])
    assert err['status'] == 'error'
    assert err['error_code'] == 'UNKNOWN_MATCH_IDS'

    # 4. Partial --match-ids with --apply is blocked to protect full-day meta.md and 04 ledger
    blocked = sd.run_render(repo_root, '2027-01-01', {}, apply_write=True, match_ids=['3008451'])
    assert blocked['status'] == 'error'
    assert blocked['error_code'] == 'SCOPED_APPLY_BLOCKED'



