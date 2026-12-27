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

LEGACY_STRATEGY = 'primary-1x2-v1'
LEGACY_STRATEGIES = {'primary-1x2-v1', 'primary-1x2-v2'}
STRATEGY = 'primary-1x2-v3'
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


def _observed(evidence, keys, strategy):
    return {k for k in keys if strategy == LEGACY_STRATEGY
            or evidence['sources'][k].get('missing', False) is False}


def _check(x, strategy=STRATEGY):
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
    if strategy != LEGACY_STRATEGY:
        missing = f.get('missing_features', [])
        if not isinstance(missing, list) or any(not _text(k) or f.get(k) is not None for k in missing):
            return 'INCONSISTENT_MISSING_FEATURES'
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
        if strategy != LEGACY_STRATEGY and not item['ref'].startswith(x['matchId'] + '/'):
            return 'FOREIGN_EVIDENCE_REF'
        refs.add(item['ref'])
    for side in order:
        case = cases.get(side)
        if (not isinstance(case, dict) or not all(_text(case.get(k)) for k in ('support', 'counter'))
                or case['support'] == case['counter'] or type(case.get('falsified')) is not bool
                or not isinstance(case.get('refs'), list) or not set(case['refs']) <= sources.keys()
                or not set(case['refs']) & (SOURCES - {'euro'})):
            return 'MISSING_INDEPENDENT_CASE_' + side
        if strategy != LEGACY_STRATEGY:
            observed = _observed(e, case['refs'], strategy)
            if not observed & (SOURCES - {'euro'}):
                return 'MISSING_INDEPENDENT_CASE_' + side
            if case['falsified'] and case.get('counter_ref') not in {sources[k]['ref'] for k in observed}:
                return 'UNVERIFIED_COUNTER_' + side
    if strategy != LEGACY_STRATEGY:
        second = cases[order[1]]
        if (second['falsified'] or second.get('over') != order[2]
                or not _text(second.get('why_over')) or not _text(second.get('swap_if'))
                or second['swap_if'].strip() == e['invalidate_if'].strip()):
            return 'UNRESOLVED_SECONDARY_COMPARISON'
    if cases[order[0]]['falsified']:
        return 'FALSIFIED_INDEPENDENT_PRIMARY'
    observed_refs = {sources[k]['ref'] for k in _observed(e, sources, strategy)}
    for item in x['playbooks']:
        if (not isinstance(item, dict) or item.get('evidence_ref') not in refs
                or (item.get('applicable') is True and item['evidence_ref'] not in observed_refs)
                or not _text(item.get('version')) or not _text(item.get('entity_id'))
                or not instant(item.get('as_of')) or instant(item['as_of']) > cutoff
                or not _text(item.get('not_check'))):
            return 'INVALID_PLAYBOOK_PROVENANCE'
    return None


def _draw_protection_resonance(x, strategy):
    f, e = x['market_features'], x['evidence']
    observed_all = _observed(e, e['sources'], strategy)
    draw_refs = _observed(e, e['cases']['D']['refs'], strategy)
    if not ({'ah', 'euro', 'ou'} <= observed_all and {'ah', 'ou'} <= draw_refs):
        return False
    draw_odds = f.get('draw_odds_top5')
    dp_draw_full, dp_draw_3h = f.get('delta_p_draw_full'), f.get('delta_p_draw_3h')
    draw_rising = ((_number(dp_draw_full) and dp_draw_full >= .01)
                   or (_number(dp_draw_3h) and dp_draw_3h >= .005))
    ah_line, low_cnt = f.get('ah_line_latest'), f.get('ah_fav_low_water_count')
    ah_open, ah_shift = f.get('ah_line_open'), f.get('ah_line_shift')
    fav_full = f.get('delta_p_fav_full')
    gap = f.get('ah_fair_water_gap')
    ou_line, ou_under, ou_cool = f.get('ou_line'), f.get('ou_under_water'), f.get('ou_water_cooling')
    if (_number(ah_line) and abs(ah_line) <= 1e-9
            and (f.get('ah_unchanged') is True or (_number(ah_shift) and ah_shift <= 0))
            and _number(ou_cool) and ou_cool >= .12
            and _number(ou_under) and ou_under <= .85
            and max(x['market_probs']) < .42
            and (draw_rising
                 or (_number(f.get('sporttery_scissors_gap')) and f['sporttery_scissors_gap'] <= -.02)
                 or (_number(f.get('lead_lag_gap')) and f['lead_lag_gap'] < 0))):
        return True
    if (_number(draw_odds) and draw_odds >= 3.45
            and not (_number(dp_draw_full) and dp_draw_full > 0)
            and not (_number(dp_draw_3h) and dp_draw_3h > 0)):
        return False
    deep_downgrade_trap = (
        _number(ah_open) and abs(ah_open) >= 1.0
        and _number(ah_line) and abs(ah_line) < abs(ah_open)
        and _number(fav_full) and fav_full <= -.04
        and _number(f.get('lead_lag_gap')) and f['lead_lag_gap'] <= -.02
        and (not _number(gap) or gap > -.06)
        and _number(dp_draw_full) and dp_draw_full >= .01
        and _number(ou_cool) and ou_cool >= .15
        and _number(ou_under) and ou_under <= .85
    )
    if _number(ah_line) and abs(ah_line) >= .75 and type(low_cnt) is int and low_cnt >= 2 and not deep_downgrade_trap:
        return False
    easing = any(_number(f.get(k)) and f[k] < 0 for k in ('paired_delta_p_fav', 'delta_p_fav_full', 'delta_p_fav_3h'))
    no_defence = type(low_cnt) is int and low_cnt == 0 and _number(f.get('n_ah_books')) and f['n_ah_books'] > 0
    dead_shallow = (_number(ah_line) and abs(ah_line) <= .25
                    and (f.get('ah_unchanged') is True or (_number(ah_shift) and ah_shift <= 0)))
    if not (no_defence or easing or (_number(gap) and gap > 0) or dead_shallow):
        return False
    draw_compressed = (_number(draw_odds) and draw_odds <= 3.30) or draw_rising
    if not draw_compressed:
        return False
    if (_number(ou_line) and ou_line >= 3.0
            and not ((_number(ou_under) and ou_under <= .88) or (_number(ou_cool) and ou_cool > 0))):
        return False
    low_ou = ((_number(ou_line) and ou_line <= 2.25)
              or (_number(ou_line) and abs(ou_line - 2.5) <= 1e-9 and _number(ou_under) and ou_under <= .88)
              or (_number(ou_cool) and ou_cool > 0))
    scissors = _number(f.get('sporttery_scissors_gap')) and f['sporttery_scissors_gap'] > 0
    return sum(bool(v) for v in (draw_compressed, low_ou, dead_shallow, scissors)) >= 2


def _calibrated_draw_consensus(x, candidates, strategy):
    f, e = x['market_features'], x['evidence']
    observed_all = _observed(e, e['sources'], strategy)
    draw_refs = _observed(e, e['cases']['D']['refs'], strategy)
    if not ({'ah', 'euro', 'ou'} <= observed_all and bool(draw_refs & {'ah', 'ou'})):
        return False
    ah_line = f.get('ah_line_latest')
    ah_shift = f.get('ah_line_shift')
    dead_shallow = (_number(ah_line) and abs(ah_line) <= .25
                    and (f.get('ah_unchanged') is True or (_number(ah_shift) and ah_shift <= 0)))
    if not dead_shallow:
        return False
    draw_odds = f.get('draw_odds_top5')
    dp_draw_full, dp_draw_3h = f.get('delta_p_draw_full'), f.get('delta_p_draw_3h')
    draw_up = ((_number(dp_draw_full) and dp_draw_full > 0)
               or (_number(dp_draw_3h) and dp_draw_3h > 0))
    # Guard 1: Draw odds vacuum (>= 3.45 with no draw prob rise)
    if _number(draw_odds) and draw_odds >= 3.45 and not draw_up:
        return False
    # Guard 2: Open high-scoring match (ou_line >= 3.0 without under cooling/protection)
    ou_line, ou_under, ou_cool = f.get('ou_line'), f.get('ou_under_water'), f.get('ou_water_cooling')
    if (_number(ou_line) and ou_line >= 3.0
            and not ((_number(ou_under) and ou_under <= .88) or (_number(ou_cool) and ou_cool > 0))):
        return False
    # Guard 3: Strong shallow favorite protection with zero draw compression/rise
    low_cnt, gap = f.get('ah_fav_low_water_count'), f.get('ah_fair_water_gap')
    fav_full, fav_3h = f.get('delta_p_fav_full'), f.get('delta_p_fav_3h')
    if (type(low_cnt) is int and low_cnt >= 5 and _number(gap) and gap < 0
            and _number(fav_full) and fav_full > 0 and _number(fav_3h) and fav_3h > 0
            and not (_number(draw_odds) and draw_odds <= 3.30) and not draw_up):
        return False
    snap = candidates.get('calibrated_draw')
    return isinstance(snap, dict) and snap.get('consensus_ok') is True


def _calibrated_draw_snapshot(x, state_path):
    """Build deterministic causal VA + Mondrian + Bayesian consensus snapshot from local ledgers."""
    data_dir = state_path.parent
    conf_path = data_dir / 'conformal_calibration.jsonl'
    bma_path = data_dir / 'bayesian_tracker.jsonl'
    if not conf_path.is_file() or not bma_path.is_file():
        return {'available': False, 'consensus_ok': False, 'reason': 'MISSING_LEDGER'}
    cutoff = x['evidence_cutoff_at']
    conf = ConformalEngine.predict_1x2(x['market_probs'], cutoff_time=cutoff, ledger_path=str(conf_path))
    n_cal = int(conf.get('n_cal') or 0)
    mondrian_alert = bool((conf.get('mondrian') or {}).get('draw_under_coverage_alert'))
    va = conf.get('venn_abers') or {}
    va_ok = (conf.get('status') == 'ok' and n_cal >= 50 and va.get('status') == 'ok'
             and va.get('va_top1_class') == 'D' and bool(va.get('va_top1_vs_raw_top1_reversal')))
    market_top = _top(x['market_probs'])
    books = [b for b in (x.get('playbooks') or []) if isinstance(b, dict)
             and clean_str(b.get('entity_id')).startswith('playbooks/')]
    cids = list(dict.fromkeys(clean_str(b['entity_id']) for b in books))
    bucket = next((clean_str(b.get('context_bucket')) for b in books if clean_str(b.get('context_bucket'))), None)
    bma_ok, causal_rows, primary_seat, fav_healthy = False, 0, None, 0
    if cids and bucket:
        sel = BayesianTrackerEngine.select_playbooks(
            candidate_ids=cids, context_bucket=bucket, cutoff_time=cutoff,
            ledger_path=str(bma_path), mode='advisory_lookup', market_probs=x['market_probs'])
        causal_rows = int(sel.get('causal_rows') or 0)
        primary_seat = sel.get('primary_seat')
        fb = sel.get('primary_feedback') or {}
        draw_healthy = False
        for b in books:
            eid = clean_str(b['entity_id'])
            info = fb.get(eid) or {}
            post = info.get('single_1x2_posterior') or {}
            healthy = post.get('advisory_status') == 'HEALTHY' and bool(info.get('beats_market_favorite'))
            if b.get('direction') == 'D' and b.get('falsified') is False and healthy and eid == primary_seat:
                draw_healthy = True
            if b.get('direction') == market_top and b.get('falsified') is False and healthy:
                fav_healthy += 1
        bma_ok = (sel.get('status') == 'ok' and sel.get('cold_bucket') is False
                  and causal_rows > 0 and draw_healthy and fav_healthy == 0)
    consensus_ok = bool(va_ok and mondrian_alert and bma_ok)
    return {'available': True, 'n_cal': n_cal, 'mondrian_draw_alert': mondrian_alert,
            'va_top1_class': va.get('va_top1_class'), 'va_probs': va.get('va_calibrated_probs'),
            'causal_rows': causal_rows, 'primary_seat': primary_seat, 'fav_healthy_count': fav_healthy,
            'consensus_ok': consensus_ok}


def _sharp_ah_reversal_flip(x, side, strategy):
    """Allow LLM non-favorite flip when quarter-ball AH refuses upgrade & sharp books invert water."""
    if side == _top(x['market_probs']):
        return False
    f, e = x['market_features'], x['evidence']
    observed_all = _observed(e, e['sources'], strategy)
    side_refs = _observed(e, e['cases'][side]['refs'], strategy)
    if not ({'ah', 'euro', 'ou'} <= observed_all and bool(side_refs & {'ah', 'ou'})):
        return False
    ah_line, ah_shift = f.get('ah_line_latest'), f.get('ah_line_shift')
    if not (_number(ah_line) and abs(abs(ah_line) - .25) <= 1e-9
            and (_number(ah_shift) and ah_shift <= 0 or f.get('ah_unchanged') is True)):
        return False
    low_cnt, n_ah = f.get('ah_fav_low_water_count'), f.get('n_ah_books')
    if not (type(low_cnt) is int and low_cnt <= 2 and _number(n_ah) and n_ah >= 5):
        return False
    fav_full = f.get('delta_p_fav_full')
    if not _number(fav_full):
        return False
    scissors_val = f.get('sporttery_scissors_gap')
    scissors = _number(scissors_val) and scissors_val > 0
    ou_cool = (_number(f.get('ou_water_cooling')) and f['ou_water_cooling'] >= .10
               and _number(f.get('ou_under_water')) and f['ou_under_water'] <= .85)
    has_poh = any(
        isinstance(b, dict)
        and 'price-over-handicap' in clean_str(b.get('entity_id'))
        and b.get('applicable') is True and b.get('falsified') is False
        for b in (x.get('playbooks') or [])
    )
    if fav_full >= .02:
        if not (scissors or ou_cool):
            return False
        return has_poh or (side == 'D' and scissors and ou_cool)
    if fav_full <= -.02:
        return bool(low_cnt == 0 and _number(scissors_val) and scissors_val >= .03 and has_poh)
    return False


def _calibrated_underdog_snapshot(x, side, state_path):
    """Build deterministic causal VA reversal snapshot for non-favorite underdog win (H/A)."""
    conf_path = state_path.parent / 'conformal_calibration.jsonl'
    if not conf_path.is_file():
        return {'available': False, 'va_ok': False, 'reason': 'MISSING_LEDGER'}
    conf = ConformalEngine.predict_1x2(
        x['market_probs'], cutoff_time=x['evidence_cutoff_at'], ledger_path=str(conf_path))
    n_cal = int(conf.get('n_cal') or 0)
    va = conf.get('venn_abers') or {}
    va_ok = (conf.get('status') == 'ok' and n_cal >= 50 and va.get('status') == 'ok'
             and va.get('va_top1_class') == side and bool(va.get('va_top1_vs_raw_top1_reversal')))
    return {'available': True, 'n_cal': n_cal, 'side': side, 'va_top1_class': va.get('va_top1_class'),
            'va_probs': va.get('va_calibrated_probs'), 'va_ok': va_ok}


def _calibrated_underdog_reversal(x, side, candidates, strategy):
    """Allow shallow two-way (high-draw + open-OU) underdog win flip on Euro convergence + VA reversal."""
    if side not in ('H', 'A') or side == _top(x['market_probs']):
        return False
    f, e = x['market_features'], x['evidence']
    observed_all = _observed(e, e['sources'], strategy)
    side_refs = _observed(e, e['cases'][side]['refs'], strategy)
    if not ({'ah', 'euro', 'ou'} <= observed_all and bool(side_refs & {'ah', 'ou'})):
        return False
    ah_line, ah_shift = f.get('ah_line_latest'), f.get('ah_line_shift')
    if not (_number(ah_line) and abs(ah_line) <= .25
            and (f.get('ah_unchanged') is True or (_number(ah_shift) and ah_shift <= 0))):
        return False
    draw_odds, ou_line = f.get('draw_odds_top5'), f.get('ou_line')
    if not (_number(draw_odds) and draw_odds >= 3.60 and _number(ou_line) and ou_line >= 3.0):
        return False
    fav_full = f.get('delta_p_fav_full')
    dog_full = f.get('delta_p_home_full') if side == 'H' else f.get('delta_p_away_full')
    scissors = f.get('sporttery_scissors_gap')
    if not (_number(fav_full) and fav_full <= -.02 and _number(dog_full) and dog_full >= .015
            and _number(scissors) and scissors >= .02):
        return False
    snap = candidates.get('calibrated_underdog')
    return isinstance(snap, dict) and snap.get('side') == side and snap.get('va_ok') is True


def _sequential_downgrade_erosion_flip(x, side, strategy):
    """Allow non-favorite flip when AH downgrades to shallow/half-ball without tight water defence
    while full-cycle & late-3h Euro, sharp lead-lag, and OU downgrade all erode the favorite
    (Lu & Lyu 2020 §4.3 sequential dark-horse erosion + multi-market confirmation)."""
    if side == _top(x['market_probs']):
        return False
    f, e = x['market_features'], x['evidence']
    observed_all = _observed(e, e['sources'], strategy)
    side_refs = _observed(e, e['cases'][side]['refs'], strategy)
    if not ({'ah', 'euro', 'ou'} <= observed_all and bool(side_refs & {'ah', 'ou'})):
        return False
    ah_line, ah_shift = f.get('ah_line_latest'), f.get('ah_line_shift')
    gap = f.get('ah_fair_water_gap')
    if not (_number(ah_line) and abs(ah_line) <= .5
            and _number(ah_shift) and ah_shift <= -.25
            and (not _number(gap) or gap > -.05)):
        return False
    fav_full, fav_3h = f.get('delta_p_fav_full'), f.get('delta_p_fav_3h')
    lead_lag = f.get('lead_lag_gap')
    if not (_number(fav_full) and fav_full <= -.04
            and _number(fav_3h) and fav_3h <= -.01
            and _number(lead_lag) and lead_lag <= -.01):
        return False
    ou_shift, ou_cool = f.get('ou_line_shift'), f.get('ou_water_cooling')
    if not (_number(ou_shift) and ou_shift < 0 and _number(ou_cool) and ou_cool > 0):
        return False
    if side == 'D':
        dp_full, dp_3h = f.get('delta_p_draw_full'), f.get('delta_p_draw_3h')
        return bool(_number(dp_full) and dp_full >= .02 and _number(dp_3h) and dp_3h >= .005)
    dp_full = f.get('delta_p_home_full') if side == 'H' else f.get('delta_p_away_full')
    dp_3h = f.get('delta_p_home_3h') if side == 'H' else f.get('delta_p_away_3h')
    draw_3h = f.get('delta_p_draw_3h')
    return bool(_number(dp_full) and dp_full >= .02
                and _number(dp_3h) and dp_3h >= .005
                and (not _number(draw_3h) or dp_3h >= draw_3h))


def _physical_flip(x, side, candidates, strategy, *, use_all_observed_refs=False):
    f, e = x['market_features'], x['evidence']
    refs = list(e['sources'].keys()) if use_all_observed_refs else (e.get('abandonment_refs') or [])
    gap = f.get('ah_fair_water_gap')
    easing = any(_number(f.get(k)) and f[k] < 0 for k in ('paired_delta_p_fav','delta_p_fav_full','delta_p_fav_3h'))
    no_defence = (type(f.get('ah_fav_low_water_count')) is int and f['ah_fav_low_water_count'] == 0
                  and _number(f.get('n_ah_books')) and f['n_ah_books'] > 0)
    ret_cnt = f.get('ah_retreated_books_count')
    full_cnt = f.get('ah_full_water_books_count')
    same_cnt = f.get('ah_same_line_low_water_count')
    downgrade_collapse = (
        _number(f.get('ah_line_shift')) and f['ah_line_shift'] <= -.25 + 1e-9
        and _number(f.get('delta_p_fav_full')) and f['delta_p_fav_full'] <= -.05 + 1e-9
    )
    retreat_abandonment = (
        type(ret_cnt) is int and ret_cnt >= 2
        and _number(f.get('n_ah_books')) and f['n_ah_books'] > 0
        and ((type(same_cnt) is int and same_cnt == 0)
             or (type(full_cnt) is int and full_cnt >= 4)
             or downgrade_collapse)
    )
    if strategy == STRATEGY and _sequential_downgrade_erosion_flip(x, side, strategy):
        return 'SEQUENTIAL_DOWNGRADE_EROSION_FLIP'
    if (isinstance(refs, list) and set(refs) <= e['sources'].keys()
            and {'ah','euro'} <= _observed(e, refs, strategy)
            and ((no_defence and (easing or (_number(gap) and gap > 0)))
                 or (retreat_abandonment and easing)
                 or (_number(gap) and gap >= .06))):
        return 'PHYSICAL_ABANDONMENT'
    if strategy == STRATEGY and side == 'D' and _draw_protection_resonance(x, strategy):
        return 'DRAW_PROTECTION_RESONANCE'
    if strategy == STRATEGY and side == 'D' and _calibrated_draw_consensus(x, candidates, strategy):
        return 'CALIBRATED_DRAW_CONSENSUS'
    if strategy == STRATEGY and _sharp_ah_reversal_flip(x, side, strategy):
        return 'SHARP_AH_REVERSAL_FLIP'
    if strategy == STRATEGY and _calibrated_underdog_reversal(x, side, candidates, strategy):
        return 'CALIBRATED_UNDERDOG_REVERSAL'
    healthy = {(d['entity_id'], d['direction'], d['evidence_ref'])
               for d in candidates.get('bma_playbooks', {}).get('diagnostics', [])
               if d.get('reason') == 'HEALTHY' and d.get('weight', 0) > 0 and d.get('log_odds_delta', 0) > 0}
    return next((b['entity_id'] for b in x['playbooks'] if b.get('direction') == side
                 and (b['entity_id'], side, b['evidence_ref']) in healthy
                 and b.get('applicable') is True and b.get('falsified') is False
                 and b['evidence_ref'] in {e['sources'][k]['ref'] for k in
                                           _observed(e, e['cases'][side]['refs'], strategy)}), None)


def _symmetric_evidence_ok(x, side, strategy):
    """Threshold-free structural symmetry check for non-favorite primary picks.
    Requires observed cross-market evidence (euro + ah/ou cited on the chosen side);
    never imposes magic odds/water cutoffs to push decisions back to market_top1."""
    e = x['evidence']
    observed_all = _observed(e, e['sources'], strategy)
    side_refs = _observed(e, e['cases'][side]['refs'], strategy)
    return bool('euro' in observed_all and bool(side_refs & {'ah', 'ou'}))


def _allows_physical_flip(x, side, candidates, strategy):
    """Return specific microstructure diagnostic tag if matched, otherwise allow symmetric
    cross-market LLM flip under current strategy without hardcoded numeric veto walls."""
    code = _physical_flip(x, side, candidates, strategy)
    if code:
        return code
    if strategy == STRATEGY and _symmetric_evidence_ok(x, side, strategy):
        return 'SYMMETRIC_INDEPENDENT_FLIP'
    return None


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


def _choose(x, probs, active, policy, candidates, strategy):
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
            supports = _observed(e, cases[candidate]['refs'], strategy) & (SOURCES - {'euro'})
            if tier != 'even_shallow' and len(supports) < 2:
                blocked.append('SECOND_SUPPORT_REQUIRED')
        if not blocked:
            return candidate, 'arbiter_fused', ['VALIDATED_INCREMENT'], blocked
    primary = order[0]
    code = 'INDEPENDENT_SUPPORT' if primary == market else _allows_physical_flip(x, primary, candidates, strategy)
    if not code:
        return None, None, [], blocked + ['MISSING_PHYSICAL_FLIP_PROOF']
    return primary, 'physical_evidence', [code], blocked


def _combine(x, candidates, policy, strategy, omit=None):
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
    return layers, probs, _choose(x, probs, any(delta), policy, candidates, strategy)


def _empty(reason):
    return dict(status='unverified', blocked_reasons=[reason], recommended_primary=None,
                recommended_secondary=None, flipped_from_market=None, high_conviction_eligible=False)


def decide(inputs, candidates, policy, *, purpose):
    """Internal evaluation entry point. The public tool never accepts a policy or a score."""
    return _decide(inputs, candidates, policy, purpose, STRATEGY)


def _decide(inputs, candidates, policy, purpose, strategy):
    try:
        error = _check(inputs, strategy)
        if error:
            return _empty(error)
        x = deepcopy(inputs)
        input_hash = digest(x)
        layers, fused, (primary, source, reasons, blocks) = _combine(x, candidates, policy, strategy)
        market = _top(x['market_probs'])
        evidence, risk = x['evidence'], x['risk']
        secondary = next((s for s in evidence['order'] if s != primary and not evidence['cases'][s]['falsified']), None)
        if not secondary:
            blocks.append('NO_SUPPORTED_SECONDARY')
        if not primary or not secondary:
            primary = secondary = source = None
        for name, layer in layers.items():
            without = _combine(x, candidates, policy, strategy, name)[2][0] if layer['contributed'] else primary
            layer.update(without_primary=without, changed_primary=bool(primary and without and primary != without),
                         blocked=bool(blocks and layer['contributed']))
        flip = primary != market if primary else None
        alt_flip = []
        if strategy != LEGACY_STRATEGY and primary and not flip:
            for alt_side in evidence['order']:
                if alt_side != primary and not evidence['cases'][alt_side]['falsified']:
                    alt_code = _physical_flip(x, alt_side, candidates, strategy, use_all_observed_refs=True)
                    if alt_code:
                        alt_flip.append(dict(side=alt_side, reason=alt_code))
        layers['arbiter_flips'] = dict(available=bool(primary), authorized=bool(primary), contributed=bool(flip),
            changed_primary=bool(flip), candidate_top1=primary, without_primary=market, blocked=bool(blocks))
        confidence = risk.get('confidence') or 'UNKNOWN'
        core = bool(primary and not flip and not blocks and confidence == 'HIGH_CONVICTION'
                    and all(risk.get(k) is False for k in ('lineup_capped','cross_market_capped','conflict','exploration')))
        receipt = {k: x[k] for k in ('matchId','db_sha256','evidence_cutoff_at','market_source','market_probs')}
        receipt.update(status='verified' if primary else 'unverified', phase='prematch', purpose=purpose,
                       strategy_version=strategy, train_until=policy.get('train_until'),
                       qualification_version=policy.get('qualification_version'), inputs=x, input_sha256=input_hash,
                       market_top1=market, market_tie=x['market_probs'].count(max(x['market_probs'])) > 1,
                       fused_probs=fused, candidate_top1=_top(fused), candidate_tie=fused.count(max(fused)) > 1,
                       recommended_primary=primary, recommended_secondary=secondary, primary_source=source,
                       flipped_from_market=flip, confidence=confidence, high_conviction_eligible=core,
                       flip_reason_codes=reasons, blocked_reasons=blocks,
                       layers=layers, candidates=candidates, policy=policy)
        if strategy != LEGACY_STRATEGY:
            receipt['alt_flip_qualified'] = alt_flip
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
    if not policy.get('weights'):
        top_order, top_market = inputs['evidence']['order'][0], _top(inputs['market_probs'])
        extra = {}
        if top_order == 'D' and top_market != 'D':
            extra['calibrated_draw'] = _calibrated_draw_snapshot(inputs, state_path)
        elif top_order in ('H', 'A') and top_order != top_market:
            extra['calibrated_underdog'] = _calibrated_underdog_snapshot(inputs, top_order, state_path)
        elif top_order == top_market:
            if top_market != 'D':
                extra['calibrated_draw'] = _calibrated_draw_snapshot(inputs, state_path)
            if top_market in ('H', 'A'):
                dog_side = 'H' if top_market == 'A' else 'A'
                extra['calibrated_underdog'] = _calibrated_underdog_snapshot(inputs, dog_side, state_path)
        if extra:
            candidates = {**candidates, **extra}
    return decide(inputs, candidates, policy, purpose='production')


def verify_receipt(receipt, **expected):
    """Verify a stored result without loading a newer model. The host separately matches the actual call."""
    return _verify_receipt(receipt, expected, historical=False)


def _verify_receipt(receipt, expected, *, historical):
    if not isinstance(receipt, dict):
        return ['MISSING_ARBITER_RECEIPT']
    try:
        r, x = receipt, receipt['inputs']
        version = r['strategy_version']
        if (r['status'] != 'verified' or r['purpose'] != 'production' or r['phase'] != 'prematch'
                or (version != STRATEGY and not (historical and version in LEGACY_STRATEGIES))
                or _check(x, version)):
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
              or (r['flipped_from_market'] and not _allows_physical_flip(x, primary, r['candidates'], version))):
            return ['INVALID_PHYSICAL_AUTHORITY']
        if r['policy'].get('weights'):
            from .qualification import valid_grant
            if not valid_grant(r['policy'], x['evidence_cutoff_at'], strategy_version=version):
                return ['INVALID_QUANTITATIVE_AUTHORITY']
        if r != _decide(x, r['candidates'], r['policy'], 'production', version):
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
            or _verify_receipt(r, dict(matchId=str(mid), db_sha256=ref.get('db_sha256'),
                                      evidence_cutoff_at=ref.get('odds_cutoff'), kickoff_at=ident.get('kickoffTime')),
                               historical=True)):
        return missing
    delivery = ms.get('primary_delivery') or {}
    if (not isinstance(delivery, dict) or not _text(dec.get('arbiter_call_id'))
            or delivery.get('call_id') != dec['arbiter_call_id'] or delivery.get('result_sha256') != r['result_sha256']
            or first != r['recommended_primary'] or second != r['recommended_secondary']
            or _side(delivery.get('primary')) != first or _side(delivery.get('secondary')) != second):
        return missing
    if r['strategy_version'] != LEGACY_STRATEGY:
        issued = instant(delivery.get('published_at'))
        if not issued or not instant(ref['odds_cutoff']) <= issued < instant(ident['kickoffTime']):
            return missing
    return dict(status='verified', primary=first, secondary=second, receipt=r)
