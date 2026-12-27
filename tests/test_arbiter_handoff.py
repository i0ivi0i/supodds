"""Production receipt binding, isolated MCP transport, and read-only pre-seal checks."""
from contextlib import asynccontextmanager
from copy import deepcopy
import json
import os
import subprocess
import sys

import anyio
import jsonschema
from mcp import ClientSession, StdioServerParameters, stdio_client, types
import pytest
import yaml

from test_pack_card import (
    _PACK, _PACK_PATH, _REPO_ROOT, _SUPODDS_MCP_DIR, _arbiter_arguments,
    _attach_arbiter, _make_valid_payload,
)
from engines import arbiter, common


async def _find_arbiter(session):
    """Only a complete listing proves absence. Leave failed walks inconclusive."""
    seen = set()
    page = await session.list_tools()
    while True:
        for tool in page.tools:
            if tool.name == 'arbitrate_primary_1x2':
                return tool
        cursor = page.model_dump(by_alias=True).get('nextCursor')
        if cursor is None:
            return None
        if cursor in seen:
            raise RuntimeError('incomplete listing: repeated cursor')
        seen.add(cursor)
        page = await session.list_tools(params=types.PaginatedRequestParams(cursor=cursor))


@asynccontextmanager
async def _discovery_session(on_list_tools, message_handler=None):
    """Protocol peer supplied by the official SDK, not a simulated client."""
    from mcp.server.lowlevel import Server
    from mcp.server.lowlevel.server import NotificationOptions
    from mcp.shared.memory import create_client_server_memory_streams

    server = Server('discovery-fixture', on_list_tools=on_list_tools)
    options = server.create_initialization_options(NotificationOptions(tools_changed=True))
    async with create_client_server_memory_streams() as (client_streams, server_streams):
        async with anyio.create_task_group() as group:
            group.start_soon(server.run, *server_streams, options)
            try:
                async with ClientSession(*client_streams, message_handler=message_handler) as session:
                    initialized = await session.initialize()
                    assert initialized.capabilities.tools.list_changed
                    yield session
            finally:
                group.cancel_scope.cancel()


def test_real_stdio_discovery_schema_accepts_existing_arbiter_request(tmp_path):
    async def check():
        params = StdioServerParameters(
            command=sys.executable, args=['-B', str(_SUPODDS_MCP_DIR / 'server.py')],
            cwd=str(tmp_path), env={**os.environ, 'PYTHONUTF8': '1',
                                     'SPORTS_MATH_RESIDUAL_STATE': str(tmp_path / 'absent.json')})
        with anyio.fail_after(30):
            async with stdio_client(params) as streams:
                async with ClientSession(*streams) as session:
                    initialized = await session.initialize()
                    assert initialized.model_dump(by_alias=True)['serverInfo']['name'] == 'supodds-mcp'
                    assert initialized.capabilities.tools is not None
                    return await _find_arbiter(session)

    tool = anyio.run(check)
    assert tool is not None, 'arbiter missing from complete server directory'
    schema = tool.model_dump(by_alias=True)['inputSchema']
    args = _arbiter_arguments(_make_valid_payload())
    jsonschema.validate(args, schema)
    assert set(schema['properties']) == set(schema['required']) == set(args)


@pytest.mark.parametrize('ending', ['found', 'missing', 'interrupted', 'loop'])
def test_sdk_tools_list_preserves_pagination_and_incomplete_evidence(ending):
    """Exercise wire evidence only; no production discovery/scheduling implementation exists here."""
    from mcp.shared.exceptions import MCPError

    cursors = []

    async def listing(ctx, params):
        cursors.append(params.cursor)
        if params.cursor is None:
            return types.ListToolsResult(tools=[], next_cursor='page-2')
        assert params.cursor == 'page-2'
        if ending == 'interrupted':
            return types.ErrorData(code=-32603, message='fixture page unavailable')
        tools = ([types.Tool(name='arbitrate_primary_1x2', input_schema={'type': 'object'})]
                 if ending == 'found' else [])
        return types.ListToolsResult(tools=tools, next_cursor='page-2' if ending == 'loop' else None)

    async def check():
        with anyio.fail_after(10):
            async with _discovery_session(listing) as session:
                if ending == 'interrupted':
                    with pytest.raises(MCPError, match='fixture page unavailable'):
                        await _find_arbiter(session)
                elif ending == 'loop':
                    with pytest.raises(RuntimeError, match='repeated cursor'):
                        await _find_arbiter(session)
                else:
                    tool = await _find_arbiter(session)
                    assert (tool is not None) == (ending == 'found')
        assert cursors == [None, 'page-2']

    anyio.run(check)


def test_sdk_tools_list_changed_notification_allows_refresh():
    async def check():
        changed = anyio.Event()
        contexts = []
        available = []

        async def listing(ctx, params):
            contexts.append(ctx)
            return types.ListToolsResult(tools=list(available))

        async def notified(message):
            if isinstance(message, types.ToolListChangedNotification):
                changed.set()

        with anyio.fail_after(10):
            async with _discovery_session(listing, notified) as session:
                assert await _find_arbiter(session) is None
                available.append(types.Tool(name='arbitrate_primary_1x2', input_schema={'type': 'object'}))
                await contexts[0].session.send_tool_list_changed()
                await changed.wait()
                assert (await _find_arbiter(session)).name == 'arbitrate_primary_1x2'

    anyio.run(check)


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
    if order[0] == market:
        payload['market_vector']['tri_market_features'].update(ah_fav_low_water_count=3, ou_line=2.5, ou_under_water=0.90)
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
            return dict(call_id=reply['id'], tool=tool, arguments=args, result=result,
                        received_at='2026-11-15T13:25:00Z')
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
                  result=payload['decision']['primary_arbiter'], received_at='2026-11-15T13:25:00Z')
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


def test_clock_and_boundary_are_checked_again_at_handoff():
    payload = _make_valid_payload()
    _, doc = _pack(payload)
    record = dict(tool='arbitrate_primary_1x2', call_id='call_1', arguments=_arbiter_arguments(payload),
                  result=payload['decision']['primary_arbiter'], received_at='2026-11-15T13:25:00Z')
    assert _PACK.verify_handoff(doc, record)['status'] == 'verified'
    for clock in ('', '2026-11-15T13:20:59Z', '2026-11-15T14:00:00Z', '2026-11-15T14:01:00Z'):
        assert _PACK.verify_handoff(doc, dict(record, received_at=clock))['status'] == 'unverified'
    doc['announce']['memory_summary']['falsifiers'][1]['trigger'] = '换成别场的触发条件'
    assert _PACK.verify_handoff(doc, record)['status'] == 'unverified'
    for item in payload['falsifiers']:
        item['trigger'] = '同一个理由'
    assert _PACK.pack_payload(payload, _REPO_ROOT)[-1]
    late = _make_valid_payload()
    late['meta']['analysisTime'] = late['meta']['kickoffTime']
    assert _PACK.pack_payload(late, _REPO_ROOT)[-1]


def test_original_v1_delivery_only_verifies_for_historical_settlement():
    payload = _make_valid_payload()
    _, doc = _pack(payload)
    x = _arbiter_arguments(payload)
    for k in ('over','why_over','swap_if'):
        del x['evidence']['cases']['A'][k]
    receipt = arbiter._decide(x, {}, {}, 'production', arbiter.LEGACY_STRATEGY)
    # Recorded with b8f11d6's v1 decide on this synthetic payload.
    assert receipt['result_sha256'] == 'cea37cc68b483b598caafea017ac7d3ac612321f7b9b4e750b9137c393b9312d'
    assert receipt['status'] == 'verified' and arbiter.verify_receipt(receipt)
    ms = doc['announce']['memory_summary']
    ms['decision']['primary_arbiter'] = receipt
    ms['primary_delivery'] = dict(primary='平', secondary='负', call_id='call_1',
                                  result_sha256=receipt['result_sha256'])
    picks = doc['announce']['comprehensive_assessment']['picks']
    assert arbiter.settlement_decision(x['matchId'], ms, picks)['status'] == 'verified'
    ms['primary_delivery']['secondary'] = '胜'
    assert arbiter.settlement_decision(x['matchId'], ms, picks)['status'] == 'unverified'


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

    def verified_batch(lines, issued='2026-11-15T13:56:00Z'):
        published = common.deliveries(f'## 推荐\n<!-- published_at={issued} -->\n' + '\n'.join(lines))
        return all(arbiter.settlement_decision(mid, common.settlement_context(doc, mid, '2026-12-15', published),
                                              doc['announce']['comprehensive_assessment']['picks'])['status'] == 'verified'
                   for mid, doc in docs.items())

    assert verified_batch(rows)
    for late in ('', '2026-11-15T13:20:00Z', '2026-11-15T14:00:00Z', '2026-11-15T14:00:03Z'):
        assert not verified_batch(rows, late)
    assert not verified_batch(rows[:1])
    assert not verified_batch(rows + rows[:1])
    assert not verified_batch([rows[0].replace('**平** / 负', '**负** / 平'), rows[1]])
    assert not verified_batch([rows[0].replace('call_1234567', 'call_1234568'), rows[1]])


def test_v3_draw_protection_resonance_passes_pack_and_handoff():
    payload = _make_valid_payload()
    payload['market_vector']['tri_market_features'].update(
        ah_line_latest=0.0, ah_unchanged=True, ah_fav_low_water_count=7, n_ah_books=7,
        draw_odds_top5=3.10, ou_line=2.5, ou_under_water=0.87,
    )
    x = _arbiter_arguments(payload)
    x['evidence']['abandonment_refs'] = []
    x['market_features'].update(payload['market_vector']['tri_market_features'])
    res = arbiter.arbitrate_primary_1x2(**x)
    assert res['status'] == 'verified'
    assert res['flip_reason_codes'] == ['DRAW_PROTECTION_RESONANCE']
    payload['decision']['primary_arbiter'] = res
    payload['picks']['1x2_primary'] = '平'
    payload['picks']['1x2_secondary'] = '负'
    payload['wiki_hits'] = [{
        'role': 'primary', 'page': 'playbooks/draw-compression-lock.md', 'status': 'stable',
        'trust_tier': 'human-reviewed', 'direction': '平', 'not_check': '平赔压缩3.10非真空',
        'trigger': '平手7/7客低水拒升+平赔压缩+小球0.87', 'effect': '首选落平',
    }]
    _, doc = _pack(payload)
    record = dict(tool='arbitrate_primary_1x2', call_id=payload['decision']['arbiter_call_id'],
                  arguments=x, result=res, received_at='2026-11-15T13:25:00Z')
    assert _PACK.verify_handoff(doc, record)['status'] == 'verified'


def test_v3_calibrated_draw_consensus_passes_pack_and_handoff():
    payload = _make_valid_payload()
    payload['market_vector']['tri_market_features'].update(
        ah_line_latest=0.0, ah_unchanged=True, ah_fav_low_water_count=6, n_ah_books=7,
        draw_odds_top5=3.44, delta_p_draw_3h=0.004, ou_line=2.5, ou_under_water=0.98,
    )
    x = _arbiter_arguments(payload)
    x['evidence']['abandonment_refs'] = []
    x['market_features'].update(payload['market_vector']['tri_market_features'])
    cands = {'calibrated_draw': {'available': True, 'n_cal': 123, 'mondrian_draw_alert': True,
                                 'va_top1_class': 'D', 'causal_rows': 309,
                                 'primary_seat': 'playbooks/draw-compression-lock.md',
                                 'fav_healthy_count': 0, 'consensus_ok': True}}
    res = arbiter.decide(x, cands, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')
    assert res['status'] == 'verified'
    assert res['flip_reason_codes'] == ['CALIBRATED_DRAW_CONSENSUS']
    payload['decision']['primary_arbiter'] = res
    payload['picks']['1x2_primary'] = '平'
    payload['picks']['1x2_secondary'] = '负'
    payload['wiki_hits'] = [{
        'role': 'primary', 'page': 'playbooks/draw-compression-lock.md', 'status': 'stable',
        'trust_tier': 'unverified', 'direction': '平', 'not_check': '三引擎联席共识豁免not#5',
        'trigger': '浅盘未升档+VA平局反超+贝叶斯唯一HEALTHY主树', 'effect': '首选落平',
    }]
    _, doc = _pack(payload)
    record = dict(tool='arbitrate_primary_1x2', call_id=payload['decision']['arbiter_call_id'],
                  arguments=x, result=res, received_at='2026-11-15T13:25:00Z')
    assert _PACK.verify_handoff(doc, record)['status'] == 'verified'


def test_v3_alt_flip_qualified_populates_calibrated_underdog_when_order_keeps_favorite(monkeypatch):
    payload = _make_valid_payload()
    payload['market_vector']['tri_market_features'].update(
        ah_line_latest=0.25, ah_line_shift=0.0, ah_unchanged=False,
        ah_fav_low_water_count=7, n_ah_books=7, ah_fair_water_gap=-0.059,
        draw_odds_top5=3.75, ou_line=3.25,
        delta_p_fav_full=-0.0267, delta_p_home_full=0.0218, delta_p_away_full=-0.0267,
        sporttery_scissors_gap=0.0352,
    )
    x = _arbiter_arguments(payload)
    x['market_probs'] = [0.2953, 0.2515, 0.4532]
    x['evidence']['order'] = ['A', 'H', 'D']
    x['evidence']['cases']['H'].update(
        falsified=False, refs=['euro', 'ah', 'ou'],
        over='D', why_over='主胜全周期增幅高于平局', swap_if='平赔跌破3.40',
    )
    x['evidence']['cases']['D'].pop('over', None)
    x['evidence']['cases']['D'].pop('why_over', None)
    x['evidence']['cases']['D'].pop('swap_if', None)
    x['evidence']['abandonment_refs'] = []
    x['market_features'].update(payload['market_vector']['tri_market_features'])
    monkeypatch.setattr(arbiter, '_calibrated_underdog_snapshot', lambda _x, side, _p: {
        'available': True, 'n_cal': 123, 'side': side, 'va_top1_class': side,
        'va_probs': [0.3531, 0.3328, 0.3141], 'va_ok': True,
    })
    monkeypatch.setattr(arbiter, '_calibrated_draw_snapshot', lambda _x, _p: {
        'available': True, 'n_cal': 123, 'consensus_ok': False,
    })
    res = arbiter.arbitrate_primary_1x2(**x)
    assert res['status'] == 'verified'
    assert res['recommended_primary'] == 'A'
    assert res['flipped_from_market'] is False
    assert {'side': 'H', 'reason': 'CALIBRATED_UNDERDOG_REVERSAL'} in res['alt_flip_qualified']
