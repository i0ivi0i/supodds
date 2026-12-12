"""Production receipt binding, isolated MCP transport, and read-only pre-seal checks."""
from copy import deepcopy
import json
import os
import subprocess
import sys

import pytest
import yaml

from test_pack_card import (
    _PACK, _PACK_PATH, _REPO_ROOT, _SUPODDS_MCP_DIR, _arbiter_arguments,
    _attach_arbiter, _make_valid_payload,
)
from engines import arbiter, common


def _pack(payload):
    pointer, text, _, errors = _PACK.pack_payload(payload, _REPO_ROOT)
    assert not errors, errors
    return pointer, yaml.safe_load(text)


def _rejected(payload):
    receipt, text, path, errors = _PACK.pack_payload(payload, _REPO_ROOT)
    assert errors and receipt is text is path is None
    assert any('ARBITER' in e['code'] or 'AUTHORITY' in e['code'] for e in errors)


@pytest.mark.parametrize('order,probs,market', [
    ('HDA', [.375, .375, .25], 'H'),
    ('DAH', [.37499999, .37500001, .25], 'D'),
    ('ADH', [.3, .3, .4], 'A'),
    ('DAH', [.3, .3, .4], 'A'),
])
def test_unrounded_prior_and_two_picks_survive_pack(order, probs, market):
    payload = _make_valid_payload()
    primary, secondary = (arbiter.CN[k] for k in order[:2])
    payload['picks'].update({'1x2_primary': primary, '1x2_secondary': secondary})
    if order[0] == 'A':
        payload['picks']['ah'] = '亚美尼亚 -0.25'
    payload['decision']['probabilities'].update(zip(('home', 'draw', 'away'), probs))
    _attach_arbiter(payload, order)
    pointer, doc = _pack(payload)
    ms = doc['announce']['memory_summary']
    result = ms['decision']['primary_arbiter']
    assert ms['card_version'] == 3
    assert result == payload['decision']['primary_arbiter']
    assert result['market_top1'] == market
    assert result['flipped_from_market'] is (order[0] != market)
    assert result['market_tie'] is (probs[0] == probs[1] == max(probs))
    assert ms['decision']['probabilities'] == payload['decision']['probabilities']
    assert (ms['decision']['primary'], ms['decision']['secondary']) == (primary, secondary)
    assert pointer['arbiter_pointer'] == dict(call_id='call_1', input_sha256=result['input_sha256'],
                                              result_sha256=result['result_sha256'])
    assert pointer['eight_col_base']['col3_1x2'] == (
        f"**{primary}** / {secondary} <!-- primary:2981563 call_1 {result['result_sha256']} -->")
    assert pointer['eight_col_base']['col6_probs'] == ' / '.join(
        f'{label} {p:.1%}' for label, p in zip('胜平负', probs))
    assert len(json.dumps(pointer, ensure_ascii=False, separators=(',', ':')).encode()) <= 3072
    handoff = _PACK.worker_handoff(pointer)
    for key in ('worker_receipt', 'final_answer', 'meta_index_row', 'eight_col_base'):
        assert handoff[key] == pointer[key]
    assert len(json.dumps(handoff, ensure_ascii=False, separators=(',', ':')).encode()) < 2048


def test_worker_handoff_refuses_oversize_without_writing(tmp_path):
    p = _make_valid_payload()
    card = tmp_path / '2981563.yaml'
    for oversized in (True, False):
        p['col6_decode'] = '解' * 195 if oversized else '独立证据与风险核查'
        original = json.dumps(p).encode()
        card.write_bytes(original)
        proc = subprocess.run([sys.executable, str(_PACK_PATH), '--pack-inplace', str(card), '--worker-handoff'],
                              capture_output=True, encoding='utf-8', timeout=30)
        handoff = json.loads(proc.stdout)
        if oversized:
            assert proc.returncode == 1 and card.read_bytes() == original
            assert handoff['errors'][0]['code'] == 'HANDOFF_TOO_LARGE', handoff
        else:
            assert proc.returncode == 0 and len(proc.stdout.strip().encode()) < 2048, handoff
            assert handoff['worker_receipt']['state'] == 'ready_to_seal'
            assert handoff['meta_index_row'] and handoff['final_answer']['verdict']['primary'] == '平'
            assert '<!-- primary:' in handoff['eight_col_base']['col3_1x2']


@pytest.mark.parametrize('field,value', [
    ('decision.primary_arbiter', None), ('decision.arbiter_call_id', None),
    ('decision.arbiter_call_id', 'call | 1'), ('decision.primary', '负'), ('decision.secondary', '胜'),
    ('decision.probabilities.source', 'consensus'), ('decision.probabilities.home', .300255001),
    ('picks.1x2_primary', '负'), ('picks.1x2_secondary', '胜'),
    ('meta.db_sha256', 'b' * 64), ('meta.matchId', '1234567'),
    ('meta.odds_cutoff', '2026-11-15T21:22:00+08:00'), ('meta.kickoffTime', '2026-11-15 22:01'),
    ('meta.known_answer_replay', True), ('meta.known_answer_replay', 'true'), ('known_answer_replay', True),
    ('meta.analysis_phase', None), ('data_ref.devig', 'other'), ('market_vector.tri_market_features.ou_line', 2.0),
    ('decision.primary_arbiter.phase', 'live'), ('decision.primary_arbiter.purpose', 'shadow'),
    ('decision.primary_arbiter.status', 'unverified'), ('decision.primary_arbiter.strategy_version', 'old'),
    ('decision.primary_arbiter.input_sha256', '0' * 64), ('decision.primary_arbiter.result_sha256', '0' * 64),
    ('decision.primary_arbiter.inputs.evidence.cases.H.counter', ''),
    ('decision.primary_arbiter.flipped_from_market', False), ('decision.primary_arbiter.recommended_secondary', 'D'),
])
def test_wrong_or_missing_receipt_fails_closed_even_on_claimed_legacy_version(field, value):
    payload = _make_valid_payload()
    payload['card_version'] = 1
    obj = payload
    *keys, name = field.split('.')
    for key in keys:
        obj = obj[key]
    if value is None:
        del obj[name]
    else:
        obj[name] = value
    _rejected(payload)


def test_swapped_picks_false_grant_and_zero_contribution_do_not_pass():
    p = _make_valid_payload()
    p['picks'].update({'1x2_primary': '负', '1x2_secondary': '平', 'ah': '亚美尼亚 -0.25'})
    _rejected(p)
    _attach_arbiter(p, 'ADH')
    r = p['decision']['primary_arbiter']
    r.update(primary_source='arbiter_fused', qualification_version='made-up', active_engines=['residual'])
    layer = r['layers']['residual']
    layer['authorized'] = True
    for contributed in (False, True):
        layer['contributed'] = contributed
        r['result_sha256'] = arbiter.digest({k: v for k, v in r.items() if k != 'result_sha256'})
        _rejected(p)


def _mcp_call(args, root):
    """Record the sent request and actual response independently of the serialized card."""
    tool = 'arbitrate_primary_1x2'
    messages = [
        dict(id=1, method='initialize', params=dict(protocolVersion='2024-11-05', capabilities={},
                                                    clientInfo=dict(name='handoff', version='1'))),
        dict(method='notifications/initialized'),
        dict(id='rpc_2', method='tools/call', params=dict(name=tool, arguments=args)),
    ]
    env = {**os.environ, 'SPORTS_MATH_RESIDUAL_STATE': str(root / 'absent.json'), 'PYTHONUTF8': '1'}
    with subprocess.Popen([sys.executable, str(_SUPODDS_MCP_DIR / 'server.py')], cwd=root, env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding='utf-8') as proc:
        try:
            for msg in messages:
                proc.stdin.write(json.dumps(dict(jsonrpc='2.0', **msg)) + '\n')
                proc.stdin.flush()
                if 'id' in msg:
                    reply = json.loads(proc.stdout.readline())
                    assert reply['id'] == msg['id'] and 'result' in reply, reply
            assert not reply['result'].get('isError'), reply
            result = json.loads(reply['result']['content'][0]['text'])
            assert result['status'] == 'verified' and result['policy']['reason'] == 'NO_PUBLICATION'
            return dict(call_id=reply['id'], tool=tool, arguments=args, result=result)
        finally:
            proc.terminate()


def test_real_stdio_host_record_is_required_and_verification_never_writes(tmp_path):
    p = _make_valid_payload()
    record = _mcp_call(_arbiter_arguments(p), tmp_path)
    p['decision'].update(arbiter_call_id=record['call_id'], primary_arbiter=deepcopy(record['result']))
    card = tmp_path / '2981563.yaml'
    card.write_text(json.dumps(p), encoding='utf-8')
    proc = subprocess.run([sys.executable, str(_PACK_PATH), '--pack-inplace', str(card)],
                          capture_output=True, encoding='utf-8', timeout=30)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    pointer = json.loads(proc.stdout)['arbiter_pointer']
    original = card.read_bytes()
    for change in ({}, {'call_id': 'rpc_3'}, {'tool': 'shadow'},
                   {'arguments': {**record['arguments'], 'matchId': '1234567'}},
                   {'result': {**record['result'], 'recommended_primary': 'H'}}, {'result': None}):
        proc = subprocess.run([sys.executable, str(_PACK_PATH), '--verify-handoff', str(card)],
                              input=json.dumps({**record, **change}), capture_output=True, encoding='utf-8', timeout=30)
        result = json.loads(proc.stdout)
        assert card.read_bytes() == original
        if change:
            assert proc.returncode != 0 and result['status'] == 'unverified'
        else:
            assert proc.returncode == 0 and result == dict(status='verified', matchId='2981563',
                                                          primary='平', secondary='负', **pointer)
    for field in ('primary', 'secondary'):
        doc = yaml.safe_load(original)
        doc['announce']['memory_summary']['decision'][field] = '胜'
        assert _PACK.verify_handoff(doc, record)['status'] == 'unverified'
    doc = yaml.safe_load(original)
    doc['worker_receipt']['state'] = 'completed'
    assert _PACK.verify_handoff(doc, record)['status'] == 'unverified'


def test_host_validation_rejects_tampering_after_pack_and_legacy_card_stays_read_only():
    payload = _make_valid_payload()
    _, original = _pack(payload)
    record = dict(tool='arbitrate_primary_1x2', call_id='call_1', arguments=_arbiter_arguments(payload),
                  result=payload['decision']['primary_arbiter'])
    assert _PACK.verify_handoff(original, record)['status'] == 'verified'
    for field, replacement in [
        ('worker_receipt.evo_task_id', 'other'), ('worker_receipt.db_sha256', 'b' * 64),
        ('announce.memory_summary.identity.matchId', '1234567'),
        ('announce.memory_summary.data_ref.odds_cutoff', '2026-11-15T21:20:00+08:00'),
        ('announce.memory_summary.data_ref.research.analysis_phase', 'live'),
        ('announce.memory_summary.wiki_scan.drift_alert_ids', ['draw-compression-lock']),
        ('announce.comprehensive_assessment.picks.1x2_primary', '胜'),
        ('announce.comprehensive_assessment.picks.1x2_secondary', '胜'),
        ('announce.memory_summary.decision.probabilities.source', 'other'),
    ]:
        doc = deepcopy(original)
        obj = doc
        *keys, name = field.split('.')
        for key in keys:
            obj = obj[key]
        obj[name] = replacement
        assert _PACK.verify_handoff(doc, record)['status'] == 'unverified', field
    legacy = deepcopy(original)
    decision = legacy['announce']['memory_summary']['decision']
    del decision['primary_arbiter'], decision['arbiter_call_id']
    before = deepcopy(legacy)
    assert _PACK.verify_handoff(legacy, record)['status'] == 'unverified'
    assert legacy == before


def test_actual_delivery_must_match_each_sealed_pointer():
    docs, rows = {}, []
    for mid in ('1234567', '1234568'):
        payload = _make_valid_payload(mid)
        payload['decision']['arbiter_call_id'] = 'call_' + mid
        receipt, doc = _pack(payload)
        doc['worker_receipt']['state'] = 'completed'
        doc['announce']['memory_summary']['data_ref']['task_completion'].update(
            status='completed', verified_by='finish_ontology_task')
        docs[mid] = doc
        rows.append(f"| 时 | 队 | {receipt['eight_col_base']['col3_1x2']} | 让 | 球 | 概率 | 假设 | 链接 |")

    def verified_batch(lines):
        published = common.deliveries('## 推荐\n' + '\n'.join(lines))
        return all(arbiter.settlement_decision(mid, common.settlement_context(doc, mid, '2026-12-15', published),
                                              doc['announce']['comprehensive_assessment']['picks'])['status'] == 'verified'
                   for mid, doc in docs.items())

    assert verified_batch(rows)
    assert not verified_batch(rows[:1])
    assert not verified_batch(rows + rows[:1])
    assert not verified_batch([rows[0].replace('**平** / 负', '**负** / 平'), rows[1]])
    assert not verified_batch([rows[0].replace('call_1234567', 'call_1234568'), rows[1]])
