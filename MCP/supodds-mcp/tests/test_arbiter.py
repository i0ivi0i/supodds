import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from arbiter_samples import request
from engines import arbiter as a


def test_same_prior_is_not_a_recommendation():
    h = a.arbitrate_primary_1x2(**request())
    d = a.arbitrate_primary_1x2(**request(order='DHA'))
    assert h['market_probs'] == d['fused_probs'] == [.4,.36,.24]
    assert (h['recommended_primary'], h['recommended_secondary']) == ('H', 'D')
    assert (d['recommended_primary'], d['primary_source'], d['flipped_from_market']) == ('D', 'physical_evidence', True)
    assert not d['high_conviction_eligible']
    for key in ('sources', 'cases', 'alternative', 'pricing_hypothesis', 'invalidate_if'):
        x = request()
        del x['evidence'][key]
        fail = a.arbitrate_primary_1x2(**x)
        assert fail['status'] == 'unverified'
        assert fail['recommended_primary'] is fail['recommended_secondary'] is fail['flipped_from_market'] is None


@pytest.mark.parametrize('bad', ['timestamp','counter','falsified','unresolved','only_price','abandonment','prior','version','later','unknown','wrong_tier'])
def test_invalid_evidence_never_falls_through_to_market(bad):
    x = request(order='DHA')
    e = x['evidence']
    if bad == 'timestamp': e['sources']['fitness']['at'] = '2026-12-14 12:00:00.001'
    if bad == 'counter': e['cases']['H']['counter'] = True
    if bad == 'falsified': e['cases']['D']['falsified'] = True
    if bad == 'unresolved': e['unresolved'] = ['injury']
    if bad == 'only_price': e['cases']['D']['refs'] = ['euro']
    if bad == 'abandonment': x['market_features']['ah_fav_low_water_count'] = 5
    if bad == 'prior': x['market_probs'][0] = float('nan')
    if bad == 'version': x['db_sha256'] = 'unknown'
    if bad == 'later': x['evidence_cutoff_at'] = x['kickoff_at']
    if bad == 'unknown': x['market_source'] = '1129'
    if bad == 'wrong_tier': x['ah_tier'] = 'deep'
    assert a.arbitrate_primary_1x2(**x)['status'] == 'unverified'


@pytest.mark.parametrize('prior,top', [([.375,.375,.25],'H'),([.3,.35000000001,.34999999999],'D'),([.2,.35,.45],'A')])
def test_exact_ranking_and_unknown_risk(prior, top):
    r = a.arbitrate_primary_1x2(**dict(request(probs=prior), risk={}))
    assert r['market_top1'] == top and not r['high_conviction_eligible']
    assert r['market_tie'] == (top == 'H')


def test_fusion_and_ablation_and_blocked_flip():
    x = request()
    policy = dict(weights={'residual':1., 'bma_playbooks':1.}, shift_cap=.6,
                  margins={'even_shallow':.01,'mid':.12,'deep':.13}, qualification_version='x')
    candidates = dict(residual={'available':True,'shift':[-.04,.04,0.]},
                      bma_playbooks={'available':True,'shift':[-.05,.05,0.]})
    d = a.decide(x, candidates, policy, purpose='shadow')
    assert (d['candidate_top1'],d['recommended_primary'],d['primary_source']) == ('D','D','arbiter_fused')
    assert all(d['layers'][k]['changed_primary'] and d['layers'][k]['contributed'] for k in candidates)
    assert d['layers']['residual']['without_primary'] == 'H'
    assert not d['high_conviction_eligible']
    x['ah_tier'] = 'deep'
    x['market_features']['ah_line_latest'] = 1.5
    b = a.decide(x, candidates, policy, purpose='shadow')
    assert b['fused_probs'] == d['fused_probs']
    assert b['candidate_top1'] == 'D' and b['recommended_primary'] == 'H'
    assert b['blocked_reasons'] and not b['flipped_from_market']
    policy['margins']['deep'] = .02
    policy['margins']['mid'] = .015
    x['evidence']['cases']['D']['refs'] = ['ah']
    assert a.decide(x,candidates,policy,purpose='shadow')['recommended_primary'] == 'H'
    x['evidence']['cases']['D']['refs'].append('ou')
    assert a.decide(x,candidates,policy,purpose='shadow')['recommended_primary'] == 'D'


def test_receipt_cannot_change_context_or_outcome():
    x = request()
    r = a.arbitrate_primary_1x2(**x)
    assert a.verify_receipt(r, **x) == []
    assert a.verify_receipt(r, **dict(x, matchId='9999999'))
    assert a.verify_receipt(dict(r,purpose='shadow'), **x)
    assert a.verify_receipt(dict(r,recommended_primary='D'), **x)
    assert a.verify_receipt(dict(r,primary_source='arbiter_fused'), **x)
    assert a.verify_receipt(dict(r,flipped_from_market=True), **x)
    r['inputs']['risk'].clear()
    assert a.verify_receipt(r, **request())


def test_unknown_playbook_cannot_unlock_a_flip_or_fake_authority():
    x = request(order='DHA')
    x['evidence']['abandonment_refs'] = []
    x['playbooks'] = [dict(entity_id='playbooks/alpha.md', version='v1', direction='D',
        applicable=True, falsified=False, evidence_ref=x['evidence']['sources']['ah']['ref'],
        not_check='未见反例', as_of=x['evidence_cutoff_at'], context_bucket='top5:even_shallow')]
    assert a.arbitrate_primary_1x2(**x)['status'] == 'unverified'
    forged = a.decide(request(), {'residual': dict(available=True, shift=[-.2,.2,0])},
        dict(weights={'residual':1.}, margins={'even_shallow':0.}, shift_cap=.4,
             qualification_version='arbitrary'), purpose='production')
    assert a.verify_receipt(forged)


def test_missing_candidate_has_no_authority():
    r = a.decide(request(), {}, {'weights':{'residual':1.},'shift_cap':.5}, purpose='shadow')
    assert not r['layers']['residual']['authorized']


def test_delivery_bound_to_actual_recommendation():
    from engines.common import deliveries
    text = '## 推荐\n| 周一001 12:00 | 主 vs 客 | **胜** / 平 <!-- primary:1234567 call_1 ' + 'a'*64 + ' --> | x | x | x | x | x |\n'
    delivery = deliveries(text)['1234567']
    assert delivery == dict(primary='胜', secondary='平', call_id='call_1', result_sha256='a'*64)
    assert not deliveries(text.replace('## 推荐','## 赛后复盘'))
    assert not deliveries(text+text)
    assert not deliveries(text.replace('**胜** / 平','平 / 平'))
