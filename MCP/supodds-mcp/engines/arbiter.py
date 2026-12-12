"""One deterministic H/D/A decision for live calls, isolated replay and ablation."""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from copy import deepcopy
from pathlib import Path

from .bayesian import BayesianTrackerEngine
from .common import CLASSES, clean_str, instant, normalize_probs
from .conformal import ConformalEngine
from .context import _classify_ah_line
from .residual_model import predict_residual_1x2

STRATEGY = 'primary-1x2-v1'
INPUT_FIELDS = {'matchId','db_sha256','evidence_cutoff_at','kickoff_at','market_probs','market_source',
                'market_features','ah_tier','evidence','playbooks','risk'}
LAYERS = ('residual', 'va_mondrian', 'bma_playbooks')
MARKET = 'pinnacle_177'
SOURCES = {'euro', 'ah', 'ou', 'fitness'}
ZERO = [0., 0., 0.]
CN = dict(zip(CLASSES, '胜平负'))


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False,
                                     separators=(',', ':')).encode()).hexdigest()


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _number(value):
    return type(value) in (float, int) and math.isfinite(value)


def _top(p):
    return CLASSES[p.index(max(p))]


def _check(x):
    if not isinstance(x, dict) or not _text(x.get('matchId')) or not re.fullmatch('[a-f0-9]{64}', str(x.get('db_sha256'))):
        return 'INVALID_IDENTITY'
    cutoff, kickoff = instant(x.get('evidence_cutoff_at')), instant(x.get('kickoff_at'))
    if not cutoff or not kickoff or cutoff >= kickoff:
        return 'INVALID_PREMATCH_CLOCK'
    p = x.get('market_probs')
    if (x.get('market_source') != MARKET or not isinstance(p, list) or len(p) != 3
            or not all(_number(v) and 0 < v <= 1 for v in p) or abs(sum(p) - 1) > 1e-9):
        return 'INVALID_PINNACLE_PRIOR'
    f = x.get('market_features')
    if (not isinstance(f, dict) or not _number(f.get('ah_line_latest'))
            or _classify_ah_line(abs(f['ah_line_latest'])) != x.get('ah_tier')):
        return 'INVALID_AH_TIER'
    e = x.get('evidence')
    if not isinstance(e, dict) or not isinstance(x.get('risk'), dict) or not isinstance(x.get('playbooks'), list):
        return 'INCOMPLETE_EVIDENCE'
    if e.get('unresolved') != [] or not all(_text(e.get(k)) for k in (
            'public_story', 'pricing_hypothesis', 'alternative', 'invalidate_if')):
        return 'UNRESOLVED_EVIDENCE'
    order, cases, sources = e.get('order'), e.get('cases'), e.get('sources')
    if (not isinstance(order, list) or len(order) != 3 or set(order) != set(CLASSES)
            or not isinstance(cases, dict) or not isinstance(sources, dict) or not SOURCES <= sources.keys()):
        return 'INCOMPLETE_THREE_WAY_CASE'
    refs = set()
    for item in sources.values():
        if (not isinstance(item, dict) or not _text(item.get('ref')) or item['ref'] in refs
                or not _text(item.get('observation')) or not instant(item.get('at')) or instant(item['at']) > cutoff):
            return 'UNVERIFIED_EVIDENCE_REF'
        refs.add(item['ref'])
    for side in order:
        case = cases.get(side)
        if (not isinstance(case, dict) or not all(_text(case.get(k)) for k in ('support', 'counter'))
                or case['support'] == case['counter'] or type(case.get('falsified')) is not bool
                or not isinstance(case.get('refs'), list) or not set(case['refs']) <= sources.keys()
                or not set(case['refs']) & (SOURCES - {'euro'})):
            return 'MISSING_INDEPENDENT_CASE_' + side
    if cases[order[0]]['falsified']:
        return 'FALSIFIED_INDEPENDENT_PRIMARY'
    for item in x['playbooks']:
        if (not isinstance(item, dict) or item.get('evidence_ref') not in refs
                or not _text(item.get('version')) or not _text(item.get('entity_id'))
                or not instant(item.get('as_of')) or instant(item['as_of']) > cutoff
                or not _text(item.get('not_check'))):
            return 'INVALID_PLAYBOOK_PROVENANCE'
    return None


def _physical_flip(x, side, candidates):
    f, e = x['market_features'], x['evidence']
    refs = e.get('abandonment_refs') or []
    gap = f.get('ah_fair_water_gap')
    easing = any(_number(f.get(k)) and f[k] < 0 for k in ('paired_delta_p_fav','delta_p_fav_full','delta_p_fav_3h'))
    no_defence = (type(f.get('ah_fav_low_water_count')) is int and f['ah_fav_low_water_count'] == 0
                  and _number(f.get('n_ah_books')) and f['n_ah_books'] > 0)
    if (isinstance(refs, list) and {'ah','euro'} <= set(refs) and set(refs) <= e['sources'].keys()
            and ((no_defence and (easing or (_number(gap) and gap > 0))) or (_number(gap) and gap >= .06))):
        return 'PHYSICAL_ABANDONMENT'
    healthy = {(d['entity_id'], d['direction'], d['evidence_ref'])
               for d in candidates.get('bma_playbooks', {}).get('diagnostics', [])
               if d.get('reason') == 'HEALTHY' and d.get('weight', 0) > 0 and d.get('log_odds_delta', 0) > 0}
    return next((b['entity_id'] for b in x['playbooks'] if b.get('direction') == side
                 and (b['entity_id'], side, b['evidence_ref']) in healthy
                 and b.get('applicable') is True and b.get('falsified') is False
                 and b['evidence_ref'] in {e['sources'][k]['ref'] for k in e['cases'][side]['refs']}), None)


def _center(shift, cap):
    if not isinstance(shift, (list, tuple)) or len(shift) != 3 or not all(map(_number, shift)):
        raise ValueError('INVALID_SHIFT')
    center = math.fsum(shift) / 3
    delta = [v - center for v in shift]
    peak = max(map(abs, delta))
    return [v * min(1., cap / peak) for v in delta] if peak else ZERO.copy()


def _apply(prior, shift):
    if not any(shift):
        return prior.copy()
    logits = [math.log(p) + s for p, s in zip(prior, shift)]
    values = [math.exp(v - max(logits)) for v in logits]
    return [v / sum(values) for v in values]


def _choose(x, probs, active, policy, candidates):
    e, tier = x['evidence'], x['ah_tier']
    cases, order = e['cases'], e['order']
    market, candidate = _top(x['market_probs']), _top(probs)
    blocked = []
    if active:
        if cases[candidate]['falsified']:
            blocked.append('COUNTEREVIDENCE')
        if candidate != order[0] and not _text(e.get('override_condition')):
            blocked.append('NO_OVERRIDE_CONDITION')
        if candidate != market:
            margin = policy.get('margins', {}).get(tier)
            if not _number(margin) or margin < 0 or max(probs) - sorted(probs)[1] < margin:
                blocked.append('TIER_MARGIN')
            if tier != 'even_shallow' and len(set(cases[candidate]['refs']) & (SOURCES - {'euro'})) < 2:
                blocked.append('SECOND_SUPPORT_REQUIRED')
        if not blocked:
            return candidate, 'arbiter_fused', ['VALIDATED_INCREMENT'], blocked
    primary = order[0]
    code = 'INDEPENDENT_SUPPORT' if primary == market else _physical_flip(x, primary, candidates)
    if not code:
        return None, None, [], blocked + ['MISSING_PHYSICAL_FLIP_PROOF']
    return primary, 'physical_evidence', [code], blocked


def _combine(x, candidates, policy, omit=None):
    p = x['market_probs']
    weights, cap = policy.get('weights', {}), policy.get('shift_cap', 0.)
    layers = {}
    total = ZERO.copy()
    for name in LAYERS:
        item = candidates.get(name, {})
        available = item.get('available') is True
        weight = weights.get(name, 0.)
        enabled = available and name != omit and _number(weight) and 0 < weight <= 1 and _number(cap) and cap > 0
        if name == 'va_mondrian' and item.get('source') == 'residual' and not layers['residual']['contributed']:
            enabled = False
        shift = _center(item['shift'], math.inf) if available else ZERO.copy()
        applied = [v * weight for v in shift] if enabled else ZERO.copy()
        total = [v + s for v, s in zip(total, applied)]
        layers[name] = dict(available=available, authorized=enabled, contributed=any(applied),
                            candidate_top1=_top(_apply(p, shift)) if available else None,
                            reason=item.get('reason'), source=item.get('source'), applied_shift=applied)
    delta = _center(total, cap) if any(total) else ZERO.copy()
    probs = _apply(p, delta)
    return layers, probs, _choose(x, probs, any(delta), policy, candidates)


def _empty(reason):
    return dict(status='unverified', blocked_reasons=[reason], recommended_primary=None,
                recommended_secondary=None, flipped_from_market=None, high_conviction_eligible=False)


def decide(inputs, candidates, policy, *, purpose):
    """Internal evaluation entry point. The public tool never accepts a policy or a score."""
    try:
        error = _check(inputs)
        if error:
            return _empty(error)
        x = deepcopy(inputs)
        input_hash = digest(x)
        layers, fused, (primary, source, reasons, blocks) = _combine(x, candidates, policy)
        market = _top(x['market_probs'])
        evidence, risk = x['evidence'], x['risk']
        secondary = next((s for s in evidence['order'] if s != primary and not evidence['cases'][s]['falsified']), None)
        if not secondary:
            blocks.append('NO_SUPPORTED_SECONDARY')
        if not primary or not secondary:
            primary = secondary = source = None
        for name, layer in layers.items():
            without = _combine(x, candidates, policy, name)[2][0] if layer['contributed'] else primary
            layer.update(without_primary=without, changed_primary=bool(primary and without and primary != without),
                         blocked=bool(blocks and layer['contributed']))
        flip = primary != market if primary else None
        layers['arbiter_flips'] = dict(available=bool(primary), authorized=bool(primary), contributed=bool(flip),
            changed_primary=bool(flip), candidate_top1=primary, without_primary=market, blocked=bool(blocks))
        confidence = risk.get('confidence') or 'UNKNOWN'
        core = bool(primary and not flip and not blocks and confidence == 'HIGH_CONVICTION'
                    and all(risk.get(k) is False for k in ('lineup_capped','cross_market_capped','conflict','exploration')))
        receipt = {k: x[k] for k in ('matchId','db_sha256','evidence_cutoff_at','market_source','market_probs')}
        receipt.update(status='verified' if primary else 'unverified', phase='prematch', purpose=purpose,
                       strategy_version=STRATEGY, train_until=policy.get('train_until'),
                       qualification_version=policy.get('qualification_version'), inputs=x, input_sha256=input_hash,
                       market_top1=market, market_tie=x['market_probs'].count(max(x['market_probs'])) > 1,
                       fused_probs=fused, candidate_top1=_top(fused), candidate_tie=fused.count(max(fused)) > 1,
                       recommended_primary=primary, recommended_secondary=secondary, primary_source=source,
                       flipped_from_market=flip, confidence=confidence, high_conviction_eligible=core,
                       flip_reason_codes=reasons, blocked_reasons=blocks, layers=layers,
                       candidates=candidates, policy=policy)
        receipt['result_sha256'] = digest(receipt)
        return receipt
    except (TypeError, ValueError, KeyError, OverflowError, AttributeError):
        return _empty('INVALID_INPUT')


def score_candidates(x, state, calibration, history, *, use_residual=False):
    """Calculate unweighted increments. A residual VA stream may never correct the market stream."""
    p, cutoff = x['market_probs'], x['evidence_cutoff_at']
    residual = predict_residual_1x2(p, x['market_features'], state)
    ok = residual.get('status') == 'ok' and residual.get('active_dim') == 14
    rp = residual['residual_probs'] if ok else p
    res = dict(available=ok, probs=rp if ok else None, reason=residual.get('status'),
               shift=[math.log(max(v, 1e-300)) - math.log(base) for v, base in zip(rp, p)] if ok else ZERO.copy())
    source = 'residual' if use_residual and ok else 'market'
    va = ConformalEngine.calibration_candidate(rp if source == 'residual' else p, calibration, cutoff, source, STRATEGY)
    bma = BayesianTrackerEngine.bma_candidate(x['playbooks'], history, cutoff, STRATEGY)
    return {'residual': res,
            'va_mondrian': {k: va[k] for k in ('available','reason','source','train_until','n_cal','frozen_params')}
                           | {'shift':va['va_mondrian_logit_shift']},
            'bma_playbooks': {k:bma[k] for k in ('available','reason','frozen_params','diagnostics','reason_counts')}
                             | {'shift':bma['bma_log_odds_shift']}}


def arbitrate_primary_1x2(**inputs):
    """Production entry. State is selected by the installation, never by tool arguments."""
    if inputs.keys() != INPUT_FIELDS:
        return _empty('INVALID_ARGUMENTS')
    try:
        problem = _check(inputs)
    except (ValueError, TypeError, OverflowError):
        problem = 'INVALID_INPUT'
    if problem:
        return _empty(problem)
    state_path = Path(os.environ.get('SPORTS_MATH_RESIDUAL_STATE') or
                      Path(__file__).resolve().parents[3] / 'data' / 'residual_model_state.json')
    from .residual_model import load_residual_state
    state = load_residual_state(state_path) or {}
    policy, candidates = {}, {}
    if state.get('publication'):
        from .qualification import validated_policy, current_snapshot
        cutoff = inputs['evidence_cutoff_at']
        pub = current_snapshot(state, cutoff)
        if pub:
            policy = validated_policy(state, cutoff)
            weights = policy.get('weights', {})
            candidates = score_candidates(inputs, state, pub['calibration'], pub['history'], use_residual='residual' in weights)
            if not all(candidates[name]['available'] for name in weights):
                policy = {**policy, 'weights':{}, 'reason':'UNAVAILABLE_CONFIGURATION'}
            elif not weights:
                policy = dict(weights={}, reason=pub['gate'], train_until=pub['train_until'])
        else:
            policy = dict(weights={}, reason='INVALID_OR_STALE_PUBLICATION')
    else:
        policy = dict(weights={}, reason='NO_PUBLICATION')
    return decide(inputs, candidates, policy, purpose='production')


def verify_receipt(receipt, **expected):
    """Verify a stored result without loading a newer model. The host separately matches the actual call."""
    if not isinstance(receipt, dict):
        return ['MISSING_ARBITER_RECEIPT']
    try:
        r, x = receipt, receipt['inputs']
        if (r['status'] != 'verified' or r['purpose'] != 'production' or r['phase'] != 'prematch'
                or r['strategy_version'] != STRATEGY or _check(x)):
            return ['INVALID_ARBITER_SCOPE']
        if (digest(x) != r['input_sha256'] or digest({k:v for k,v in r.items() if k != 'result_sha256'}) != r['result_sha256']):
            return ['ARBITER_DIGEST_MISMATCH']
        for key in ('matchId','db_sha256','evidence_cutoff_at','market_probs','market_source'):
            if x[key] != r[key]:
                return ['ARBITER_IDENTITY_MISMATCH']
        for key, value in expected.items():
            if key in ('evidence_cutoff_at','kickoff_at'):
                if instant(value) == instant(x[key]):
                    continue
            elif x[key] == value:
                continue
            return ['ARBITER_INPUT_MISMATCH_' + key]
        primary, secondary = r['recommended_primary'], r['recommended_secondary']
        if (primary not in CLASSES or secondary not in CLASSES or primary == secondary
                or _top(r['market_probs']) != r['market_top1'] or r['flipped_from_market'] is not (primary != r['market_top1'])):
            return ['INVALID_ARBITER_PICKS']
        if r['primary_source'] == 'arbiter_fused':
            if (not r['qualification_version'] or r['blocked_reasons'] or r['candidate_top1'] != primary
                    or not any(r['layers'][k]['authorized'] and r['layers'][k]['contributed'] for k in LAYERS)):
                return ['INVALID_QUANTITATIVE_AUTHORITY']
        elif (r['primary_source'] != 'physical_evidence' or primary != x['evidence']['order'][0]
              or (r['flipped_from_market'] and not _physical_flip(x, primary, r['candidates']))):
            return ['INVALID_PHYSICAL_AUTHORITY']
        if r['policy'].get('weights'):
            from .qualification import valid_grant
            if not valid_grant(r['policy'], x['evidence_cutoff_at']):
                return ['INVALID_QUANTITATIVE_AUTHORITY']
        if r != decide(x, r['candidates'], r['policy'], purpose='production'):
            return ['ARBITER_RESULT_MISMATCH']
    except (KeyError, IndexError, TypeError, ValueError, OverflowError, AttributeError):
        return ['MALFORMED_ARBITER_RECEIPT']
    return []


def _side(value):
    return {'主胜':'H','客胜':'A', **{v:k for k,v in CN.items()}, **{s:s for s in CLASSES}}.get(clean_str(value))


def settlement_decision(mid, ms, ca_picks):
    """Preserve explicit historical picks. A new receipt needs the separately recorded delivery."""
    missing = dict(status='unverified', primary=None, secondary=None, receipt={})
    dec, ref, ident = (ms.get(key) or {} for key in ('decision','data_ref','identity'))
    if not all(isinstance(d, dict) for d in (dec, ref, ident, ca_picks)):
        return missing
    first, second = _side(dec.get('primary')), _side(dec.get('secondary'))
    picked, next_pick = _side(ca_picks.get('1x2_primary')), _side(ca_picks.get('1x2_secondary'))
    if (first and picked and first != picked) or (second and next_pick and second != next_pick):
        return missing
    if 'primary_arbiter' not in dec:
        if (ms.get('_require_arbiter') or 'arbiter_call_id' in dec or 'primary_delivery' in ms or not (first or picked)):
            return missing
        return dict(status='legacy_unverified', primary=first or picked, secondary=second or next_pick, receipt={})
    r = dec['primary_arbiter']
    if (str(ident.get('matchId')) != str(mid) or first != picked or second != next_pick or not first or not second
            or (ref.get('research') or {}).get('analysis_phase') != 'prematch'
            or verify_receipt(r, matchId=str(mid), db_sha256=ref.get('db_sha256'),
                              evidence_cutoff_at=ref.get('odds_cutoff'), kickoff_at=ident.get('kickoffTime'))):
        return missing
    delivery = ms.get('primary_delivery') or {}
    if (not isinstance(delivery, dict) or not _text(dec.get('arbiter_call_id'))
            or delivery.get('call_id') != dec['arbiter_call_id'] or delivery.get('result_sha256') != r['result_sha256']
            or first != r['recommended_primary'] or second != r['recommended_secondary']
            or _side(delivery.get('primary')) != first or _side(delivery.get('secondary')) != second):
        return missing
    return dict(status='verified', primary=first, secondary=second, receipt=r)
