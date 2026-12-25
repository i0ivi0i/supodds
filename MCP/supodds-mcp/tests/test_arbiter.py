import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from arbiter_samples import request
from engines import arbiter as a


@pytest.mark.parametrize('invalid', ['no_comparison', 'wrong_pair', 'missing_trigger', 'bare_veto',
                                     'wrong_case', 'foreign_ref', 'unranked_veto'])
def test_boundary_needs_a_real_comparison_and_local_counterproof(invalid):
    x = request()
    e = x['evidence']
    d, away = e['cases']['D'], e['cases']['A']
    if invalid == 'no_comparison': d.pop('over', None)
    if invalid == 'wrong_pair': d['over'] = 'H'
    if invalid == 'missing_trigger': d['swap_if'] = ' '
    if invalid == 'bare_veto': away['falsified'] = True
    if invalid == 'wrong_case': away.update(falsified=True, counter_ref=e['sources']['fitness']['ref'])
    if invalid == 'foreign_ref': e['sources']['ah']['ref'] = '9999999/ah/7'
    if invalid == 'unranked_veto': d.update(falsified=True, counter_ref=e['sources']['ou']['ref'])
    assert a.decide(x, {}, {}, purpose='production')['status'] == 'unverified'


@pytest.mark.parametrize('order', ['HDA','HAD','DHA','DAH','AHD','ADH'])
def test_each_side_can_compete_at_the_boundary(order):
    x = request(order=order)
    e = x['evidence']
    last = e['cases'][order[2]]
    last.update(falsified=True, counter_ref=e['sources'][last['refs'][0]]['ref'])
    r = a.decide(x, {}, {}, purpose='production')
    assert (r['recommended_primary'], r['recommended_secondary']) == tuple(order[:2])
    assert not a.verify_receipt(r)
    assert r['strategy_version'] == a.STRATEGY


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


@pytest.mark.parametrize('bad', ['timestamp','counter','falsified','unresolved','only_price','injury_only','missing_euro','prior','version','later','unknown','wrong_tier'])
def test_invalid_evidence_never_falls_through_to_market(bad):
    x = request(order='DHA')
    e = x['evidence']
    if bad == 'timestamp': e['sources']['fitness']['at'] = '2026-12-14 12:00:00.001'
    if bad == 'counter': e['cases']['H']['counter'] = True
    if bad == 'falsified': e['cases']['D']['falsified'] = True
    if bad == 'unresolved': e['unresolved'] = ['injury']
    if bad == 'only_price': e['cases']['D']['refs'] = ['euro']
    if bad == 'injury_only':
        e['abandonment_refs'] = []
        e['cases']['D']['refs'] = ['fitness']
    if bad == 'missing_euro':
        e['abandonment_refs'] = []
        e['sources']['euro']['missing'] = True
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
    r = a.arbitrate_primary_1x2(**x)
    assert r['status'] == 'verified'
    assert r['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']
    assert 'playbooks/alpha.md' not in r['flip_reason_codes']
    forged = a.decide(request(), {'residual': dict(available=True, shift=[-.2,.2,0])},
        dict(weights={'residual':1.}, margins={'even_shallow':0.}, shift_cap=.4,
             qualification_version='arbitrary'), purpose='production')
    assert a.verify_receipt(forged)


def test_missing_candidate_has_no_authority():
    r = a.decide(request(), {}, {'weights':{'residual':1.},'shift_cap':.5}, purpose='shadow')
    assert not r['layers']['residual']['authorized']


def test_missing_observation_cannot_be_used_as_zero_or_as_counterproof():
    x = request(order='DHA')
    x['market_features']['missing_features'] = ['ah_fav_low_water_count']
    assert a.decide(x, {}, {}, purpose='production')['status'] == 'unverified'
    x = request()
    e = x['evidence']
    e['sources']['ah']['missing'] = True
    e['cases']['A'].update(refs=['fitness', 'ah'], falsified=True, counter_ref=e['sources']['ah']['ref'])
    result = a.decide(x, {}, {}, purpose='production')
    assert result['blocked_reasons'] == ['UNVERIFIED_COUNTER_A']


def test_missing_sources_cannot_authorize_physical_or_quantitative_flips():
    x = request(order='DHA')
    x['evidence']['sources']['euro']['missing'] = True
    assert a.decide(x, {}, {}, purpose='production')['status'] == 'unverified'
    x = request()
    x['ah_tier'] = 'deep'
    x['market_features']['ah_line_latest'] = 1.5
    x['evidence']['sources']['ou']['missing'] = True
    policy = dict(weights={'residual': 1.}, shift_cap=.6, margins={'deep': .01})
    candidate = dict(residual={'available': True, 'shift': [-.1, .1, 0.]})
    result = a.decide(x, candidate, policy, purpose='shadow')
    assert result['recommended_primary'] == 'H'
    assert 'SECOND_SUPPORT_REQUIRED' in result['blocked_reasons']


def test_missing_source_can_be_declared_but_not_activate_a_playbook():
    x = request()
    source = x['evidence']['sources']['ou']
    source['missing'] = True
    x['playbooks'] = [dict(entity_id='playbooks/alpha.md', version='v1', direction='D',
        applicable=False, falsified=False, evidence_ref=source['ref'], not_check='缺测',
        as_of=x['evidence_cutoff_at'], context_bucket='top5:even_shallow')]
    assert a.decide(x, {}, {}, purpose='shadow')['status'] == 'verified'
    x['playbooks'][0]['applicable'] = True
    assert a.decide(x, {}, {}, purpose='shadow')['status'] == 'unverified'


def test_delivery_bound_to_actual_recommendation():
    from engines.common import deliveries
    text = '## 推荐\n| 周一001 12:00 | 主 vs 客 | **胜** / 平 <!-- primary:1234567 call_1 ' + 'a'*64 + ' --> | x | x | x | x | x |\n'
    delivery = deliveries(text)['1234567']
    assert delivery == dict(primary='胜', secondary='平', call_id='call_1', result_sha256='a'*64)
    assert not deliveries(text.replace('## 推荐','## 赛后复盘'))
    assert not deliveries(text+text)
    assert not deliveries(text.replace('**胜** / 平','平 / 平'))


def test_draw_protection_resonance_allows_dead_shallow_and_high_water_draw_flips():
    # Case 1: Dead-shallow level line with 7/7 fav low water refusing to upgrade + draw compression + low O/U
    x = request(probs=[.325, .305, .370], order='DAH')
    x['evidence']['abandonment_refs'] = []
    x['market_features'].update(ah_line_latest=0.0, ah_unchanged=True, ah_fav_low_water_count=7,
                                n_ah_books=7, draw_odds_top5=3.10, ou_line=2.5, ou_under_water=0.83)
    r = a.arbitrate_primary_1x2(**x)
    assert r['status'] == 'verified'
    assert (r['recommended_primary'], r['recommended_secondary']) == ('D', 'A')
    assert r['primary_source'] == 'physical_evidence'
    assert r['flip_reason_codes'] == ['DRAW_PROTECTION_RESONANCE']
    assert not a.verify_receipt(r, **x)

    # Case 2: High-water refusal + draw compression (no abandonment_refs required when resonance holds)
    x2 = request(probs=[.43, .29, .28], order='DHA')
    x2['evidence']['abandonment_refs'] = []
    x2['market_features'].update(ah_line_latest=-0.25, ah_unchanged=True, ah_fav_low_water_count=0,
                                 n_ah_books=7, delta_p_fav_full=-0.108, delta_p_draw_full=0.025,
                                 draw_odds_top5=3.15, ou_line=2.5, ou_under_water=0.92)
    r2 = a.arbitrate_primary_1x2(**x2)
    assert r2['status'] == 'verified'
    assert r2['recommended_primary'] == 'D'
    assert r2['flip_reason_codes'] == ['DRAW_PROTECTION_RESONANCE']


def test_draw_protection_does_not_false_tag_vacuum_or_defoaming_while_allowing_symmetric_flip():
    # Diagnostic Negative 1: Draw odds vacuum (>= 3.45, no draw prob rise) -> no DRAW_PROTECTION_RESONANCE tag,
    # but valid cross-market LLM choice is still symmetrically verified without magic-threshold veto.
    vac = request(probs=[.37, .27, .36], order='DHA')
    vac['evidence']['abandonment_refs'] = []
    vac['market_features'].update(ah_line_latest=0.0, ah_unchanged=True, ah_fav_low_water_count=6,
                                  n_ah_books=7, draw_odds_top5=3.49, delta_p_draw_full=0.0,
                                  delta_p_draw_3h=0.0, ou_line=2.5, ou_under_water=0.84)
    r_vac = a.arbitrate_primary_1x2(**vac)
    assert r_vac['status'] == 'verified' and r_vac['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']
    assert a._physical_flip(vac, 'D', {}, a.STRATEGY) is None

    # Diagnostic Negative 2: Mid/deep line holding with multi-book favorite low water -> no DRAW_PROTECTION_RESONANCE tag
    def_x = request(probs=[.54, .24, .22], order='DHA')
    def_x['ah_tier'] = 'mid'
    def_x['evidence']['abandonment_refs'] = []
    def_x['market_features'].update(ah_line_latest=-0.75, ah_line_shift=-0.25, ah_unchanged=False,
                                    ah_fav_low_water_count=5, n_ah_books=7, delta_p_fav_full=-0.086,
                                    draw_odds_top5=3.20, delta_p_draw_full=0.02, ou_line=2.5, ou_under_water=0.84)
    r_def = a.arbitrate_primary_1x2(**def_x)
    assert r_def['status'] == 'verified' and r_def['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']
    assert a._physical_flip(def_x, 'D', {}, a.STRATEGY) is None


def test_legacy_v2_receipt_remains_historically_verifiable():
    x = request(order='DHA')
    v2 = a._decide(x, {}, {}, 'production', 'primary-1x2-v2')
    assert v2['status'] == 'verified' and v2['strategy_version'] == 'primary-1x2-v2'
    assert a._verify_receipt(v2, {}, historical=True) == []
    assert a.verify_receipt(v2) == ['INVALID_ARBITER_SCOPE']


def test_calibrated_draw_consensus_grants_primary_on_shallow_and_blocks_mid_deep():
    # Positive: shallow dead line + VA/Mondrian/Bayesian consensus -> CALIBRATED_DRAW_CONSENSUS verified
    x = request(probs=[.368, .282, .350], order='DHA')
    x['evidence']['abandonment_refs'] = []
    x['market_features'].update(ah_line_latest=0.0, ah_unchanged=True, ah_fav_low_water_count=6,
                                n_ah_books=7, draw_odds_top5=3.44, ou_line=2.5, ou_under_water=0.98)
    cands = {'calibrated_draw': {'available': True, 'n_cal': 123, 'mondrian_draw_alert': True,
                                 'va_top1_class': 'D', 'causal_rows': 309,
                                 'primary_seat': 'playbooks/draw-compression-lock.md',
                                 'fav_healthy_count': 0, 'consensus_ok': True}}
    r = a.decide(x, cands, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')
    assert r['status'] == 'verified'
    assert (r['recommended_primary'], r['recommended_secondary']) == ('D', 'H')
    assert r['flip_reason_codes'] == ['CALIBRATED_DRAW_CONSENSUS']
    assert a.verify_receipt(r, **x) == []

    # Negative 1: consensus_ok=False -> CALIBRATED_DRAW_CONSENSUS tag does not fire (falls back to symmetric flip)
    bad_c = {'calibrated_draw': {**cands['calibrated_draw'], 'consensus_ok': False}}
    assert a.decide(x, bad_c, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 2: mid/deep line (-0.75) must NOT trigger CALIBRATED_DRAW_CONSENSUS tag
    mid_x = request(probs=[.54, .24, .22], order='DHA')
    mid_x['ah_tier'] = 'mid'
    mid_x['evidence']['abandonment_refs'] = []
    mid_x['market_features'].update(ah_line_latest=-0.75, ah_unchanged=True, ah_fav_low_water_count=5,
                                    n_ah_books=7, draw_odds_top5=3.44, ou_line=2.5, ou_under_water=0.98)
    assert a.decide(mid_x, cands, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 3: Guard 1 - draw odds vacuum (>=3.45, no draw prob rise) -> tag does not fire
    vac_x = request(probs=[.368, .282, .350], order='DHA')
    vac_x['evidence']['abandonment_refs'] = []
    vac_x['market_features'].update(ah_line_latest=0.0, ah_unchanged=True, ah_fav_low_water_count=3,
                                    n_ah_books=7, draw_odds_top5=3.60, delta_p_draw_full=0.0,
                                    delta_p_draw_3h=0.0, ou_line=2.5, ou_under_water=0.92)
    assert a.decide(vac_x, cands, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 4: Guard 2 - open high-scoring match (ou_line>=3.0, non-under) -> tag does not fire
    ou_x = request(probs=[.368, .282, .350], order='DHA')
    ou_x['evidence']['abandonment_refs'] = []
    ou_x['market_features'].update(ah_line_latest=0.0, ah_unchanged=True, ah_fav_low_water_count=3,
                                   n_ah_books=7, draw_odds_top5=3.40, delta_p_draw_3h=0.005,
                                   ou_line=3.0, ou_under_water=0.96, ou_water_cooling=-0.10)
    assert a.decide(ou_x, cands, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 5: Guard 3 - strong shallow favorite protection with zero draw compression/rise -> tag does not fire
    fav_x = request(probs=[.42, .28, .30], order='DHA')
    fav_x['evidence']['abandonment_refs'] = []
    fav_x['market_features'].update(ah_line_latest=-0.25, ah_unchanged=True, ah_fav_low_water_count=6,
                                    ah_fair_water_gap=-0.05, delta_p_fav_full=0.02, delta_p_fav_3h=0.015,
                                    n_ah_books=7, draw_odds_top5=3.40, delta_p_draw_full=-0.005,
                                    delta_p_draw_3h=0.0, ou_line=2.5, ou_under_water=0.92)
    assert a.decide(fav_x, cands, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']


def test_sharp_ah_reversal_flip_allows_quarter_ball_inversion_and_blocks_normal_favorites():
    # Positive: quarter-ball holding + <=2/7 fav low water + euro surge + scissors/under cooling + POH
    x = request(probs=[.32, .24, .44], order='DHA')
    x['evidence']['abandonment_refs'] = []
    x['market_features'].update(ah_line_latest=0.25, ah_line_shift=0.0, ah_unchanged=False,
                                ah_fav_low_water_count=2, n_ah_books=7, ah_fair_water_gap=-0.068,
                                delta_p_fav_full=0.029, sporttery_scissors_gap=0.054,
                                draw_odds_top5=4.02, ou_line=3.75, ou_under_water=0.84, ou_water_cooling=0.145)
    x['playbooks'] = [dict(entity_id='playbooks/price-over-handicap.md', version='v1', direction='D',
                           applicable=True, falsified=False, evidence_ref=x['evidence']['sources']['ah']['ref'],
                           not_check='平博皇冠平半倒挂给受让低水', as_of=x['evidence_cutoff_at'],
                           context_bucket='top5:even_shallow')]
    r = a.decide(x, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')
    assert r['status'] == 'verified'
    assert (r['recommended_primary'], r['recommended_secondary']) == ('D', 'H')
    assert r['flip_reason_codes'] == ['SHARP_AH_REVERSAL_FLIP']
    assert a.verify_receipt(r, **x) == []

    # Negative 1: favorite holds >= 3/7 low water -> SHARP_AH_REVERSAL_FLIP tag does not fire
    x_low3 = request(probs=[.32, .24, .44], order='DHA')
    x_low3['evidence']['abandonment_refs'] = []
    x_low3['market_features'].update(x['market_features'], ah_fav_low_water_count=3)
    x_low3['playbooks'] = x['playbooks']
    assert a.decide(x_low3, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 2: upgraded to -0.5 -> tag does not fire
    x_half = request(probs=[.32, .24, .44], order='DHA')
    x_half['evidence']['abandonment_refs'] = []
    x_half['market_features'].update(x['market_features'], ah_line_latest=0.5, ah_line_shift=0.25)
    x_half['playbooks'] = x['playbooks']
    assert a.decide(x_half, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 3: dropped to level 0.0 -> not quarter-ball lock, SHARP_AH_REVERSAL_FLIP does not fire
    x_lvl = request(probs=[.32, .24, .44], order='DHA')
    x_lvl['evidence']['abandonment_refs'] = []
    x_lvl['market_features'].update(x['market_features'], ah_line_latest=0.0, ah_line_shift=-0.25)
    x_lvl['playbooks'] = x['playbooks']
    assert a.decide(x_lvl, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']


def test_deep_downgrade_low_water_bait_exempts_draw_protection_and_guards_normal_debubbling():
    # Positive: -1.0 -> -0.75 downgrade with 7/7 low water + sharp-led fav crash + draw rise (>=+1pp) + O/U cooling
    x = request(probs=[.5915, .2146, .1939], order='DHA')
    x['ah_tier'] = 'mid'
    x['evidence']['abandonment_refs'] = []
    x['market_features'].update(
        ah_line_open=-1.0, ah_line_latest=-0.75, ah_line_shift=-0.25, ah_unchanged=False,
        ah_fav_low_water_count=7, n_ah_books=7, ah_fair_water_gap=-0.038,
        delta_p_fav_full=-0.0402, lead_lag_gap=-0.0295, delta_p_draw_full=0.0166, delta_p_draw_3h=0.006,
        draw_odds_top5=4.23, ou_line=3.25, ou_under_water=0.83, ou_water_cooling=0.20,
        sporttery_scissors_gap=0.0136,
    )
    r = a.decide(x, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')
    assert r['status'] == 'verified'
    assert (r['recommended_primary'], r['recommended_secondary']) == ('D', 'H')
    assert r['flip_reason_codes'] == ['DRAW_PROTECTION_RESONANCE']
    assert a.verify_receipt(r, **x) == []

    # Negative 1: mild -1.0 -> -0.75 de-bubbling -> DRAW_PROTECTION_RESONANCE tag does not fire
    x_mild = request(probs=[.5915, .2146, .1939], order='DHA')
    x_mild['ah_tier'] = 'mid'
    x_mild['evidence']['abandonment_refs'] = []
    x_mild['market_features'].update(x['market_features'], delta_p_fav_full=-0.02, delta_p_draw_full=0.008,
                                     ou_water_cooling=0.04, ou_under_water=0.92)
    assert a.decide(x_mild, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 2: steady -0.75 -> -0.75 -> tag does not fire
    x_steady = request(probs=[.5915, .2146, .1939], order='DHA')
    x_steady['ah_tier'] = 'mid'
    x_steady['evidence']['abandonment_refs'] = []
    x_steady['market_features'].update(x['market_features'], ah_line_open=-0.75, ah_line_shift=0.0)
    assert a.decide(x_steady, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 3: sharp books NOT leading the drop -> tag does not fire
    x_retail = request(probs=[.5915, .2146, .1939], order='DHA')
    x_retail['ah_tier'] = 'mid'
    x_retail['evidence']['abandonment_refs'] = []
    x_retail['market_features'].update(x['market_features'], lead_lag_gap=-0.0113)
    assert a.decide(x_retail, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 4: ultra-tight water protection after downgrade -> tag does not fire
    x_tight = request(probs=[.5866, .2310, .1824], order='DHA')
    x_tight['ah_tier'] = 'mid'
    x_tight['evidence']['abandonment_refs'] = []
    x_tight['market_features'].update(x['market_features'], ah_fair_water_gap=-0.0965)
    assert a.decide(x_tight, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']


def test_extreme_low_ou_quarter_ball_draw_resonance_passes():
    # Positive (009 Sunderland isomorphic): 0.0 -> +0.25 with ou_line=2.0, draw_odds=3.10, late fav easing
    x = request(probs=[.2395, .3113, .4492], order='DAH')
    x['evidence']['abandonment_refs'] = []
    x['market_features'].update(
        ah_line_open=0.0, ah_line_latest=0.25, ah_line_shift=0.25, ah_unchanged=False,
        ah_fav_low_water_count=7, n_ah_books=7, ah_fair_water_gap=-0.0695,
        delta_p_fav_full=0.0687, delta_p_fav_3h=-0.00034, delta_p_draw_full=0.0184, delta_p_draw_3h=0.0032,
        draw_odds_top5=3.10, ou_line=2.0, ou_line_open=2.25, ou_line_shift=-0.25,
        ou_under_water=0.99, ou_water_cooling=-0.105, sporttery_scissors_gap=0.0363,
    )
    r = a.decide(x, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')
    assert r['status'] == 'verified'
    assert (r['recommended_primary'], r['recommended_secondary']) == ('D', 'A')
    assert r['flip_reason_codes'] == ['DRAW_PROTECTION_RESONANCE']
    assert a.verify_receipt(r, **x) == []


def test_calibrated_underdog_reversal_allows_two_way_va_flip_and_blocks_guards():
    # Positive (018 Palace vs Man Utd isomorphic): shallow 0.25 + draw>=3.60 + ou>=3.0 + Euro convergence + scissors + VA H
    x = request(probs=[.2953, .2515, .4532], order='HAD')
    x['evidence']['abandonment_refs'] = []
    x['evidence']['cases']['H']['refs'] = ['ah', 'ou', 'fitness']
    x['market_features'].update(
        ah_line_open=0.25, ah_line_latest=0.25, ah_line_shift=0.0, ah_unchanged=False,
        ah_fav_low_water_count=7, n_ah_books=7, ah_fair_water_gap=-0.059,
        delta_p_fav_full=-0.0267, delta_p_home_full=0.0218, delta_p_away_full=-0.0267,
        draw_odds_top5=3.75, ou_line=3.25, sporttery_scissors_gap=0.0352,
    )
    cands = {'calibrated_underdog': {'available': True, 'n_cal': 123, 'side': 'H', 'va_top1_class': 'H', 'va_ok': True}}
    r = a.decide(x, cands, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')
    assert r['status'] == 'verified'
    assert (r['recommended_primary'], r['recommended_secondary']) == ('H', 'A')
    assert r['flip_reason_codes'] == ['CALIBRATED_UNDERDOG_REVERSAL']
    assert a.verify_receipt(r, **x) == []

    # Negative 1: low O/U (<3.0) or compressed draw (<3.60) -> CALIBRATED_UNDERDOG_REVERSAL tag does not fire
    x_low = request(probs=[.2953, .2515, .4532], order='HAD')
    x_low['evidence']['abandonment_refs'] = []
    x_low['evidence']['cases']['H']['refs'] = ['ah', 'ou', 'fitness']
    x_low['market_features'].update(x['market_features'], ou_line=2.5, draw_odds_top5=3.30)
    assert a.decide(x_low, cands, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 2: favorite not weakening -> tag does not fire
    x_fav = request(probs=[.2953, .2515, .4532], order='HAD')
    x_fav['evidence']['abandonment_refs'] = []
    x_fav['evidence']['cases']['H']['refs'] = ['ah', 'ou', 'fitness']
    x_fav['market_features'].update(x['market_features'], delta_p_fav_full=0.01, delta_p_home_full=-0.01)
    assert a.decide(x_fav, cands, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 3: no Sporttery scissors trap -> tag does not fire
    x_sc = request(probs=[.2953, .2515, .4532], order='HAD')
    x_sc['evidence']['abandonment_refs'] = []
    x_sc['evidence']['cases']['H']['refs'] = ['ah', 'ou', 'fitness']
    x_sc['market_features'].update(x['market_features'], sporttery_scissors_gap=0.005)
    assert a.decide(x_sc, cands, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']


def test_sharp_ah_reversal_flip_symmetric_zero_low_water_abandonment_and_guards():
    # Positive (12-09 005 LASK 2:2 Fenerbahce isomorphic): 0.25 cap + 0/7 low water + fav drop -3.3pp + scissors +7.54pp + 3.25 OU + POH
    x = request(probs=[.326, .249, .425], order='DAH')
    poh = [dict(entity_id='playbooks/price-over-handicap.md', version='v1', direction='D',
                applicable=True, falsified=False, evidence_ref=x['evidence']['sources']['ah']['ref'],
                not_check='0/7热门满水拒护+欧指全周期跌-3.3pp+体彩剪刀差+7.54pp',
                as_of=x['evidence_cutoff_at'], context_bucket='top5:even_shallow')]
    x['evidence']['abandonment_refs'] = []
    x['evidence']['cases']['D']['refs'] = ['ah', 'ou', 'fitness']
    x['playbooks'] = poh
    x['market_features'].update(
        ah_line_open=0.25, ah_line_latest=0.25, ah_line_shift=0.0, ah_unchanged=False,
        ah_fav_low_water_count=0, n_ah_books=7, ah_fair_water_gap=-0.0696,
        delta_p_fav_full=-0.0330, draw_odds_top5=3.88, ou_line=3.25, sporttery_scissors_gap=0.0754,
    )
    r = a.decide(x, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')
    assert r['status'] == 'verified'
    assert (r['recommended_primary'], r['recommended_secondary']) == ('D', 'A')
    assert r['flip_reason_codes'] == ['SHARP_AH_REVERSAL_FLIP']
    assert a.verify_receipt(r, **x) == []

    # Negative 1: any low-water AH book (low_cnt=1) -> SHARP_AH_REVERSAL_FLIP tag does not fire
    x_low = request(probs=[.326, .249, .425], order='DAH')
    x_low['evidence']['abandonment_refs'] = []
    x_low['evidence']['cases']['D']['refs'] = ['ah', 'ou', 'fitness']
    x_low['playbooks'] = poh
    x_low['market_features'].update(x['market_features'], ah_fav_low_water_count=1)
    assert a.decide(x_low, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 2: weak Sporttery scissors (<0.03) -> tag does not fire
    x_sc = request(probs=[.326, .249, .425], order='DAH')
    x_sc['evidence']['abandonment_refs'] = []
    x_sc['evidence']['cases']['D']['refs'] = ['ah', 'ou', 'fitness']
    x_sc['playbooks'] = poh
    x_sc['market_features'].update(x['market_features'], sporttery_scissors_gap=0.01)
    assert a.decide(x_sc, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 3: 008 Arsenal isomorphic (deep -0.75 + 7/7 low water) -> tag does not fire
    x_008 = request(probs=[.58, .24, .18], order='DHA')
    x_008['ah_tier'] = 'mid'
    x_008['evidence']['abandonment_refs'] = []
    x_008['evidence']['cases']['D']['refs'] = ['ah', 'ou', 'fitness']
    x_008['playbooks'] = poh
    x_008['market_features'].update(
        ah_line_open=-1.0, ah_line_latest=-0.75, ah_line_shift=-0.25, ah_unchanged=False,
        ah_fav_low_water_count=7, n_ah_books=7, ah_fair_water_gap=-0.0965,
        delta_p_fav_full=-0.0408, draw_odds_top5=3.80, ou_line=2.75, sporttery_scissors_gap=0.0901,
    )
    assert a.decide(x_008, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']


def test_draw_protection_resonance_level_under_crush_and_guards():
    # Positive (12-09 002 Betis 0:0 Como isomorphic): 0.0 level + balanced <42% + OU over-full/under<=0.85 cooling>=0.12 + scissors<=-0.02
    x = request(probs=[.355, .255, .390], order='DAH')
    x['evidence']['abandonment_refs'] = []
    x['evidence']['cases']['D']['refs'] = ['ah', 'ou', 'fitness']
    x['market_features'].update(
        ah_line_open=0.0, ah_line_latest=0.0, ah_line_shift=0.0, ah_unchanged=True,
        ah_fav_low_water_count=7, n_ah_books=7, ah_fair_water_gap=-0.05,
        draw_odds_top5=3.82, delta_p_draw_full=-0.004, delta_p_draw_3h=-0.002,
        ou_line=3.25, ou_under_water=0.83, ou_water_cooling=0.16,
        sporttery_scissors_gap=-0.032, lead_lag_gap=-0.01,
    )
    r = a.decide(x, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')
    assert r['status'] == 'verified'
    assert (r['recommended_primary'], r['recommended_secondary']) == ('D', 'A')
    assert r['flip_reason_codes'] == ['DRAW_PROTECTION_RESONANCE']
    assert a.verify_receipt(r, **x) == []

    # Negative 1: non-level line (-0.25) without draw compression -> DRAW_PROTECTION_RESONANCE tag does not fire
    x_nl = request(probs=[.355, .255, .390], order='DAH')
    x_nl['evidence']['abandonment_refs'] = []
    x_nl['evidence']['cases']['D']['refs'] = ['ah', 'ou', 'fitness']
    x_nl['market_features'].update(x['market_features'], ah_line_latest=-0.25)
    assert a.decide(x_nl, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 2: no substantial under cooling -> tag does not fire
    x_oc = request(probs=[.355, .255, .390], order='DAH')
    x_oc['evidence']['abandonment_refs'] = []
    x_oc['evidence']['cases']['D']['refs'] = ['ah', 'ou', 'fitness']
    x_oc['market_features'].update(x['market_features'], ou_water_cooling=0.02, ou_under_water=0.92)
    assert a.decide(x_oc, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 3: dominant favorite >= 42% -> tag does not fire
    x_dom = request(probs=[.31, .24, .45], order='DAH')
    x_dom['evidence']['abandonment_refs'] = []
    x_dom['evidence']['cases']['D']['refs'] = ['ah', 'ou', 'fitness']
    x_dom['market_features'].update(x['market_features'])
    assert a.decide(x_dom, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']


def test_sequential_downgrade_erosion_flip():
    # Positive: AH downgraded to half-ball (0.75 -> 0.5) without tight water defence (gap=-0.025 > -0.05),
    # full & late-3h Euro keep eroding favorite, sharp leads drop, OU downgrades & cools,
    # and home underdog absorbs strongest late-3h steam -> authorizes H primary / D secondary.
    x = request(probs=[.204, .267, .529], order='HDA')
    x['evidence']['abandonment_refs'] = []
    x['evidence']['cases']['H']['refs'] = ['euro', 'ah', 'ou']
    x['market_features'].update(
        ah_line_open=0.75, ah_line_latest=0.5, ah_line_shift=-0.25, ah_unchanged=False,
        ah_fair_water_gap=-0.025, ah_fav_low_water_count=6, n_ah_books=7,
        delta_p_fav_full=-0.061, delta_p_fav_3h=-0.014, lead_lag_gap=-0.012,
        delta_p_home_full=0.029, delta_p_home_3h=0.0086,
        delta_p_draw_full=0.032, delta_p_draw_3h=0.0058,
        ou_line_open=2.75, ou_line=2.5, ou_line_shift=-0.25, ou_water_cooling=0.07,
    )
    r = a.decide(x, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')
    assert r['status'] == 'verified'
    assert (r['recommended_primary'], r['recommended_secondary']) == ('H', 'D')
    assert r['flip_reason_codes'] == ['SEQUENTIAL_DOWNGRADE_EROSION_FLIP']
    assert a.verify_receipt(r, **x) == []

    # Negative 1: super-tight water defence -> SEQUENTIAL_DOWNGRADE_EROSION_FLIP tag does not fire
    x_tight = request(probs=[.204, .267, .529], order='HDA')
    x_tight['evidence']['abandonment_refs'] = []
    x_tight['evidence']['cases']['H']['refs'] = ['euro', 'ah', 'ou']
    x_tight['market_features'].update(x['market_features'], ah_fair_water_gap=-0.063)
    assert a.decide(x_tight, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 2: late-3h Euro stabilized -> tag does not fire
    x_stab = request(probs=[.204, .267, .529], order='HDA')
    x_stab['evidence']['abandonment_refs'] = []
    x_stab['evidence']['cases']['H']['refs'] = ['euro', 'ah', 'ou']
    x_stab['market_features'].update(x['market_features'], delta_p_fav_3h=-0.002)
    assert a.decide(x_stab, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Negative 3: late-3h draw steam beats underdog steam -> tag does not fire for H
    x_draw = request(probs=[.204, .267, .529], order='HDA')
    x_draw['evidence']['abandonment_refs'] = []
    x_draw['evidence']['cases']['H']['refs'] = ['euro', 'ah', 'ou']
    x_draw['market_features'].update(x['market_features'], delta_p_home_3h=0.005, delta_p_draw_3h=0.009)
    assert a.decide(x_draw, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']


def test_alt_flip_qualified_advisory_cue_without_forcing_override():
    # When agent submits market favorite first (A) even though D meets DRAW_PROTECTION_RESONANCE,
    # arbiter keeps A (no hardcode override) but surfaces read-only alt_flip_qualified diagnostic cue.
    x = request(probs=[.2442, .2637, .4921], order='ADH')
    x['evidence']['abandonment_refs'] = []
    x['evidence']['cases']['D']['refs'] = ['euro', 'ah', 'ou']
    x['market_features'].update(
        n_ah_books=7, ah_fav_low_water_count=0,
        ah_line_open=0.75, ah_line_latest=0.5, ah_line_shift=-0.25, ah_unchanged=False,
        delta_p_fav_full=-0.0464, draw_odds_top5=3.5,
        delta_p_draw_full=0.0136, delta_p_draw_3h=0.0040,
        sporttery_scissors_gap=0.0922,
        ou_line=2.5, ou_under_water=1.03, ou_water_cooling=-0.19,
    )
    r = a.decide(x, {}, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')
    assert r['status'] == 'verified'
    assert r['recommended_primary'] == 'A'
    assert r['flip_reason_codes'] == ['INDEPENDENT_SUPPORT']
    assert r['alt_flip_qualified'] == [
        {'side': 'D', 'reason': 'PHYSICAL_ABANDONMENT'},
        {'side': 'H', 'reason': 'PHYSICAL_ABANDONMENT'},
    ]
    assert a.verify_receipt(r, **x) == []


def test_retreat_abandonment_unlocks_equal_footing_without_forcing():
    # AE1: 3004003 shape (old=3 low-water books on retreated/shallow lines, ret=2, full=4, same=0, easing=-0.025)
    # Unlock PHYSICAL_ABANDONMENT for BOTH A and D orders; surface alt_flip_qualified when keeping H.
    base_mf = dict(
        n_ah_books=7, ah_fav_low_water_count=3,
        ah_retreated_books_count=2, ah_full_water_books_count=4, ah_same_line_low_water_count=0,
        ah_line_open=-0.5, ah_line_latest=-0.5, ah_line_shift=0.0, ah_fair_water_gap=0.01,
        delta_p_fav_full=-0.025, delta_p_fav_3h=-0.01,
    )
    tier = a._classify_ah_line(abs(base_mf['ah_line_latest']))
    for order in ('ADH', 'DAH'):
        x = request(probs=[.47, .26, .27], order=order)
        x['ah_tier'] = tier
        x['market_features'].update(base_mf)
        r = a.arbitrate_primary_1x2(**x)
        assert r['status'] == 'verified'
        assert r['recommended_primary'] == order[0]
        assert r['flip_reason_codes'] == ['PHYSICAL_ABANDONMENT']
        assert a.verify_receipt(r, **x) == []

    # Keeping market_top1 H surfaces both D and A as alt_flip_qualified without overriding order[0].
    x_h = request(probs=[.47, .26, .27], order='HDA')
    x_h['ah_tier'] = tier
    x_h['market_features'].update(base_mf)
    r_h = a.arbitrate_primary_1x2(**x_h)
    assert r_h['status'] == 'verified'
    assert r_h['recommended_primary'] == 'H'
    assert r_h['alt_flip_qualified'] == [
        {'side': 'D', 'reason': 'PHYSICAL_ABANDONMENT'},
        {'side': 'A', 'reason': 'PHYSICAL_ABANDONMENT'},
    ]
    assert a.verify_receipt(r_h, **x_h) == []

    # AE1b: full>=4 with same>0 also unlocks when ret>=2 and easing<0.
    x_full = request(probs=[.47, .26, .27], order='ADH')
    x_full['ah_tier'] = tier
    x_full['market_features'].update(base_mf, ah_same_line_low_water_count=1, ah_full_water_books_count=4)
    r_full = a.arbitrate_primary_1x2(**x_full)
    assert r_full['status'] == 'verified'
    assert r_full['flip_reason_codes'] == ['PHYSICAL_ABANDONMENT']

    # AE2: RET=0 shallow-opening/upgrade control -> PHYSICAL_ABANDONMENT tag does not fire
    x_ret0 = request(probs=[.47, .26, .27], order='ADH')
    x_ret0['ah_tier'] = tier
    x_ret0['market_features'].update(base_mf, ah_fav_low_water_count=1, ah_retreated_books_count=0,
                                     ah_full_water_books_count=2, ah_same_line_low_water_count=0)
    assert a.arbitrate_primary_1x2(**x_ret0)['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # AE3: Single-book noise control (ret=1, full=4, same=0) -> PHYSICAL_ABANDONMENT tag does not fire
    x_ret1 = request(probs=[.47, .26, .27], order='ADH')
    x_ret1['ah_tier'] = tier
    x_ret1['market_features'].update(base_mf, ah_retreated_books_count=1)
    assert a.arbitrate_primary_1x2(**x_ret1)['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # AE5: None / missing retreat fields evaluate False for tag (no crash, no fake PHYSICAL_ABANDONMENT)
    x_none = request(probs=[.47, .26, .27], order='ADH')
    x_none['ah_tier'] = tier
    x_none['market_features'].update(base_mf, ah_retreated_books_count=None,
                                     ah_full_water_books_count=None, ah_same_line_low_water_count=None)
    assert a.arbitrate_primary_1x2(**x_none)['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # AE4: Legacy receipt lacking the 3 new fields stays 100% compatible under verify_receipt.
    x_leg = request(probs=[.47, .26, .27], order='HDA')
    x_leg['ah_tier'] = tier
    r_leg = a.arbitrate_primary_1x2(**x_leg)
    assert all(k not in r_leg['inputs']['market_features']
               for k in ('ah_retreated_books_count', 'ah_full_water_books_count', 'ah_same_line_low_water_count'))
    assert a.verify_receipt(r_leg, **x_leg) == []

    # Without Euro easing, retreat alone must NOT trigger PHYSICAL_ABANDONMENT tag.
    x_no_ease = request(probs=[.47, .26, .27], order='ADH')
    x_no_ease['ah_tier'] = tier
    x_no_ease['market_features'].update(base_mf, paired_delta_p_fav=0.01, delta_p_fav_full=0.01, delta_p_fav_3h=0.0)
    assert a.arbitrate_primary_1x2(**x_no_ease)['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']

    # Omitting abandonment_refs must NOT silence read-only alt_flip_qualified when ah+euro are observed.
    x_omit = request(probs=[.47, .26, .27], order='HDA')
    x_omit['ah_tier'] = tier
    x_omit['evidence']['abandonment_refs'] = []
    x_omit['market_features'].update(base_mf)
    r_omit = a.arbitrate_primary_1x2(**x_omit)
    assert r_omit['status'] == 'verified'
    assert r_omit['recommended_primary'] == 'H'
    assert r_omit['alt_flip_qualified'] == [
        {'side': 'D', 'reason': 'PHYSICAL_ABANDONMENT'},
        {'side': 'A', 'reason': 'PHYSICAL_ABANDONMENT'},
    ]
    assert a.verify_receipt(r_omit, **x_omit) == []

    # Median-line downgrade + severe Euro drop (ret>=2, ah_line_shift<=-0.25, delta_p_fav_full<=-0.05)
    # unlocks equal-footing PHYSICAL_ABANDONMENT for both A and D even when new shallow line shows low water (3099692 close shape).
    x_dg = request(probs=[.5286, .2348, .2366], order='ADH')
    x_dg['ah_tier'] = tier
    x_dg['market_features'].update(
        n_ah_books=7, ah_fav_low_water_count=4, ah_retreated_books_count=4,
        ah_full_water_books_count=2, ah_same_line_low_water_count=4,
        ah_line_open=-0.75, ah_line_latest=-0.5, ah_line_shift=-0.25, ah_fair_water_gap=-0.0518,
        delta_p_fav_full=-0.0615, delta_p_fav_3h=0.0022, paired_delta_p_fav=-0.0615,
    )
    r_dg = a.arbitrate_primary_1x2(**x_dg)
    assert r_dg['status'] == 'verified'
    assert r_dg['recommended_primary'] == 'A'
    assert r_dg['flip_reason_codes'] == ['PHYSICAL_ABANDONMENT']
    assert a.verify_receipt(r_dg, **x_dg) == []

    # Keeping H surfaces both D and A in alt_flip_qualified (forcing explicit counterproof).
    x_dg_h = request(probs=[.5286, .2348, .2366], order='HDA')
    x_dg_h['ah_tier'] = tier
    x_dg_h['market_features'].update(x_dg['market_features'])
    r_dg_h = a.arbitrate_primary_1x2(**x_dg_h)
    assert r_dg_h['alt_flip_qualified'] == [
        {'side': 'D', 'reason': 'PHYSICAL_ABANDONMENT'},
        {'side': 'A', 'reason': 'PHYSICAL_ABANDONMENT'},
    ]

    # Mild Euro drop (-0.03 > -0.05) with new-line low water -> downgrade_collapse tag does not fire
    x_dg_mild = request(probs=[.5286, .2348, .2366], order='ADH')
    x_dg_mild['ah_tier'] = tier
    x_dg_mild['market_features'].update(x_dg['market_features'], delta_p_fav_full=-0.03, paired_delta_p_fav=-0.03)
    assert a.arbitrate_primary_1x2(**x_dg_mild)['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']


def test_sequential_downgrade_erosion_precedes_generic_physical_abandonment():
    # 3003994 shape: BOTH downgrade_collapse (ret=6, shift=-0.25, dp=-0.0615) AND
    # SEQUENTIAL_DOWNGRADE_EROSION_FLIP qualify -> sharper side-specific code MUST win over PHYSICAL_ABANDONMENT.
    x = request(probs=[.204, .267, .529], order='HDA')
    x['ah_tier'] = a._classify_ah_line(0.5)
    x['evidence']['cases']['H']['refs'] = ['euro', 'ah', 'ou']
    x['market_features'].update(
        n_ah_books=7, ah_fav_low_water_count=6, ah_retreated_books_count=6,
        ah_full_water_books_count=1, ah_same_line_low_water_count=6,
        ah_line_open=0.75, ah_line_latest=0.5, ah_line_shift=-0.25, ah_unchanged=False,
        ah_fair_water_gap=-0.0251,
        delta_p_fav_full=-0.0615, delta_p_fav_3h=-0.0144, paired_delta_p_fav=-0.0615,
        lead_lag_gap=-0.0124,
        delta_p_home_full=0.0290, delta_p_home_3h=0.0086,
        delta_p_draw_full=0.0324, delta_p_draw_3h=0.0058,
        ou_line_open=2.75, ou_line=2.5, ou_line_shift=-0.25, ou_water_cooling=0.07,
    )
    r = a.arbitrate_primary_1x2(**x)
    assert r['status'] == 'verified'
    assert (r['recommended_primary'], r['recommended_secondary']) == ('H', 'D')
    assert r['flip_reason_codes'] == ['SEQUENTIAL_DOWNGRADE_EROSION_FLIP']
    assert a.verify_receipt(r, **x) == []

    # When favorite stays primary (ADH), alt_flip_qualified keeps sharper side-specific label for H
    # and falls back to PHYSICAL_ABANDONMENT if D fails sequential erosion (e.g. dp_draw_3h < 0.005).
    x_alt = request(probs=[.204, .267, .529], order='AHD')
    x_alt['ah_tier'] = a._classify_ah_line(0.5)
    x_alt['evidence']['cases']['H']['refs'] = ['euro', 'ah', 'ou']
    x_alt['market_features'].update(x['market_features'], delta_p_draw_3h=0.003)
    r_alt = a.arbitrate_primary_1x2(**x_alt)
    assert r_alt['status'] == 'verified'
    assert r_alt['recommended_primary'] == 'A'
    assert r_alt['alt_flip_qualified'] == [
        {'side': 'H', 'reason': 'SEQUENTIAL_DOWNGRADE_EROSION_FLIP'},
        {'side': 'D', 'reason': 'PHYSICAL_ABANDONMENT'},
    ]
    assert a.verify_receipt(r_alt, **x_alt) == []


def test_symmetric_nonfav_flip_zero_magic_thresholds_but_blocks_injury_only():
    # Any valid cross-market non-favorite pick (Draw or Underdog) is verified symmetrically
    # without needing any hardcoded water/odds threshold, while injury-only or missing-euro is blocked.
    for order in ('DHA', 'AHD'):
        x = request(probs=[.65, .20, .15], order=order)
        x['ah_tier'] = 'mid'
        x['evidence']['abandonment_refs'] = []
        x['evidence']['cases'][order[0]]['refs'] = ['ah', 'ou']
        x['market_features'].update(
            ah_line_open=-1.0, ah_line_latest=-1.0, ah_line_shift=0.0, ah_unchanged=True,
            ah_fav_low_water_count=7, n_ah_books=7, ah_fair_water_gap=-0.05,
            delta_p_fav_full=0.02, draw_odds_top5=4.50, ou_line=3.0, ou_under_water=0.98,
        )
        r = a.arbitrate_primary_1x2(**x)
        assert r['status'] == 'verified'
        assert r['recommended_primary'] == order[0]
        assert r['flipped_from_market'] is True
        assert r['flip_reason_codes'] == ['SYMMETRIC_INDEPENDENT_FLIP']
        assert a.verify_receipt(r, **x) == []

        # Anti-injury-bait: fitness-only ref without ah/ou MUST be blocked
        x_inj = request(probs=[.65, .20, .15], order=order)
        x_inj['ah_tier'] = 'mid'
        x_inj['evidence']['abandonment_refs'] = []
        x_inj['evidence']['cases'][order[0]]['refs'] = ['fitness']
        x_inj['market_features'].update(x['market_features'])
        r_inj = a.arbitrate_primary_1x2(**x_inj)
        assert r_inj['status'] == 'unverified'
        assert 'MISSING_PHYSICAL_FLIP_PROOF' in r_inj['blocked_reasons']
