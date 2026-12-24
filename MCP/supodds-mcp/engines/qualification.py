"""Causal replay, paired evaluation and the single publication boundary for 1X2."""
from __future__ import annotations

import hashlib
import math
import os
import re
import tempfile
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from itertools import groupby
from pathlib import Path
from statistics import NormalDist, mean, median, stdev

from . import arbiter as a
from .common import BJ_TZ, CLASSES, HISTORY_EMBARGO, atomic_write_ledger, history_visible, instant, load_ledger
from .diagnostics import compute_corp_mcb_dsc
from .feature_extractor import vectorize_market_features
from .residual_model import fit_nonfav_fork_model, fit_residual_model, load_residual_state, save_residual_state

MIN_TRAIN = 80
MIN_COVERAGE = 240
INSUFFICIENT = 'INSUFFICIENT_EVIDENCE'
ACTIVE = 'ACTIVE_ELIGIBLE'
TRACKS = ('market', 'physical', 'actual', 'core', *a.LAYERS, 'va_residual', 'unified')


def grade(metrics, n_wf, needed, ready):
    if (not ready or n_wf < MIN_COVERAGE or type(needed) is not int or needed <= 0
            or metrics['n_evaluable'] < needed or metrics['paired'] != metrics['n_evaluable']):
        return INSUFFICIENT
    if (metrics['contributions'] > 0 and metrics['flip_net_gain'] > 0 and metrics['ablation_gain'] > 0
            and metrics['oos_primary_hit_rate'] > metrics['market_fav_hit_rate']
            and metrics['brier_delta'] <= 0 and metrics['logloss_delta'] <= 0):
        return ACTIVE
    return 'INELIGIBLE'


def card_sample(card, result_time):
    mid, day, ko, cutoff, _, _, ms, market, outcome, picks, _ = card
    fact = a.settlement_decision(mid, ms, picks)
    r = fact['receipt']
    row = dict(match_id=mid, sales_date=day, kickoff_at=ko.isoformat(), cutoff_time=cutoff.isoformat(),
               result_available_at=result_time, outcome=outcome, probs=r.get('market_probs', market),
               settlement_status=fact['status'], actual_1x2_primary=fact['primary'])
    if ms.get('_result_source'):
        row['result_source'] = ms['_result_source']
        row['source_card'] = f'data/{day}/cards/{mid}.yaml'
    if r:
        for key in ('strategy_version', 'input_sha256', 'inputs', 'result_sha256', 'fused_probs',
                    'primary_source', 'high_conviction_eligible', 'layers', 'blocked_reasons'):
            row[key] = r[key]
    return row


def _close_equal(u, v, tol=1e-12):
    """Exact structural equality with float tolerance (1e-12) for 15-digit YAML/JSON serialization."""
    if type(u) is bool or type(v) is bool:
        return type(u) is type(v) and u == v
    if isinstance(u, (int, float)) and isinstance(v, (int, float)):
        return math.isfinite(u) and math.isfinite(v) and math.isclose(u, v, rel_tol=tol, abs_tol=tol)
    if isinstance(u, list) and isinstance(v, list):
        return len(u) == len(v) and all(_close_equal(x, y, tol) for x, y in zip(u, v))
    if isinstance(u, dict) and isinstance(v, dict):
        return u.keys() == v.keys() and all(_close_equal(u[k], v[k], tol) for k in u)
    return u == v


def source_error(row, path, feature):
    """Check the frozen input against the same database at its own evidence cutoff."""
    x = row['inputs']
    with path.open('rb') as db:
        if hashlib.file_digest(db, 'sha256').hexdigest() != x['db_sha256']:
            return 'DB_DIGEST_MISMATCH'
    if (feature['match_id'] != row['match_id'] or feature['sales_date'] != row['sales_date']
            or instant(feature['kickoff_at']) != instant(x['kickoff_at'])):
        return 'DB_IDENTITY_MISMATCH'
    if feature['market_source'] != a.MARKET:
        return 'MISSING_PINNACLE'
    if not _close_equal(feature['market_probs'], x['market_probs']):
        return 'PRIOR_MISMATCH'
    # Audit the frozen observations too. Counts and missingness can change a
    # three-way comparison even when the numerical model vector is identical.
    # Tolerate purely additive optional AH retreat fields absent from already-frozen v3 receipts.
    if row.get('strategy_version') != a.LEGACY_STRATEGY:
        frozen_mf = x['market_features']
        fresh_mf = feature.get('raw_tri_market_features')
        optional_additive = (
            'ah_retreated_books_count',
            'ah_full_water_books_count',
            'ah_same_line_low_water_count',
        )
        if isinstance(frozen_mf, dict) and isinstance(fresh_mf, dict):
            fresh_mf = {k: v for k, v in fresh_mf.items() if k in frozen_mf or k not in optional_additive}
        if not _close_equal(frozen_mf, fresh_mf):
            return 'FEATURE_MISMATCH'
    expected = vectorize_market_features(x['market_features'], 14, x['market_probs'])
    if any(u != v and (None in (u, v) or abs(u-v) >= 1e-9) for u,v in zip(expected,feature['vector_14'])):
        return 'FEATURE_MISMATCH'
    return None


def _reason(row):
    if not isinstance(row, dict) or row.get('known_answer_replay') or row.get('settlement_status') != 'verified':
        return 'UNVERIFIED'
    if (row.get('actual_1x2_primary') not in CLASSES
            or not re.fullmatch('[a-f0-9]{64}', str(row.get('result_sha256')))):
        return 'MISSING_DELIVERY'
    if row.get('source_error'):
        return row['source_error']
    if row.get('strategy_version') != a.STRATEGY:
        return 'VERSION_MISMATCH'
    try:
        x = row['inputs']
        probs = row['fused_probs']
        if (not isinstance(probs, list) or len(probs) != 3 or not all(a._number(v) and v > 0 for v in probs)
                or abs(sum(probs)-1) > 1e-9):
            return 'INVALID_FROZEN_PROBABILITIES'
        if a._check(x) or x['matchId'] != row['match_id'] or a.digest(x) != row['input_sha256']:
            return 'INVALID_INPUT'
        if (instant(row['cutoff_time']) != instant(x['evidence_cutoff_at'])
                or instant(row['kickoff_at']) != instant(x['kickoff_at'])
                or instant(row.get('evidence_cutoff_at', row['cutoff_time'])) != instant(row['cutoff_time'])):
            return 'CLOCK_MISMATCH'
        if not instant(row.get('result_available_at')) or instant(row['result_available_at']) < instant(row['kickoff_at']):
            return 'NO_RESULT_CLOCK'
        date.fromisoformat(row['sales_date'])
        if row['outcome'] not in CLASSES:
            return 'MISSING_LABEL'
        if (set(x) != a.INPUT_FIELDS or any(k in x['market_features'] for k in
                ('outcome', 'result', 'match_id', 'matchId', 'full_time', 'home_team', 'away_team'))):
            return 'INVALID_SCHEMA'
    except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
        return 'INVALID_INPUT'
    return None


def _prepare(rows):
    seen, rejected, conflicts = {}, Counter(), set()
    for row in rows:
        reason = _reason(row)
        if reason:
            rejected[reason] += 1
            continue
        mid = row['match_id']
        if mid in seen and seen[mid] != row:
            conflicts.add(mid)
        seen[mid] = row
    for mid in conflicts:
        del seen[mid]
        rejected['CONFLICTING_ID'] += 1
    return sorted(seen.values(), key=lambda r: (instant(r['cutoff_time']), r['match_id'])), dict(rejected)


def _groups(rows):
    for cutoff, group in groupby(rows, key=lambda r: instant(r['cutoff_time'])):
        yield cutoff, list(group)


def _fit(train, minimum):
    # Every holdout consists of whole cutoff groups. Results that arrive late stay out of that inner fit.
    folds, start = [], 0
    for cutoff, group in _groups(train):
        stop = start + len(group)
        if start >= minimum:
            eligible = [j for j in range(start) if history_visible(train[j], cutoff)]
            if len(eligible) >= minimum:
                folds.append((eligible, list(range(start, stop))))
        start = stop
    if not folds:
        return dict(version=3, fit_status='cold_start', n_train=len(train), active_dim=0,
                    diagnostics={'reasons':['NO_VALIDATED_INNER_FOLDS' if len(train) >= minimum else 'INSUFFICIENT_TRAIN_SAMPLES']})
    x = [row['inputs'] for row in train]
    return fit_residual_model([v['market_probs'] for v in x],
        [vectorize_market_features(v['market_features'], 14, v['market_probs']) for v in x],
        [r['outcome'] for r in train], folds=folds)


def _history(row, candidates, upper, calibration, history):
    x, y = row['inputs'], row['outcome']
    base = {k:row[k] for k in ('match_id','sales_date','cutoff_time','kickoff_at','result_available_at',
                               'strategy_version','outcome','input_sha256')}
    for name, probs in [('market', x['market_probs']), ('residual', candidates['residual'].get('probs'))]:
        if probs:
            calibration.append(dict(base, score_source=name, probs=probs, oos=True,
                train_until=upper if name == 'residual' else None,
                eligible=(row.get('layers') or {}).get('residual', {}).get('authorized') is True and name == 'residual'))
    for b in x['playbooks']:
        side = b.get('direction')
        if side in CLASSES and b.get('applicable') is True and b.get('falsified') is False:
            history.append(dict(base, entity_id=b['entity_id'], playbook_version=b['version'], direction=side,
                evidence_ref=b['evidence_ref'], context_bucket=b.get('context_bucket'), hit=int(side == y),
                p_baseline=x['market_probs'][CLASSES.index(side)]))


def _pair(row, primary, probs, without, contributed=False, blocked=False):
    market, y = row['inputs']['market_probs'], row['outcome']
    top = a._top(market)
    return dict(match_id=row['match_id'], sales_date=row['sales_date'], outcome=y, primary=primary,
                market=market, probs=probs, hit=int(primary == y), baseline=int(top == y),
                flip=top != primary, without_primary=without, without_hit=int(without == y) if without else None,
                contributed=contributed, blocked=blocked)


def summarize(pairs):
    n = len(pairs)
    ys = [p['outcome'] for p in pairs]
    pred, market = [compute_corp_mcb_dsc([p[key] for p in pairs], ys) for key in ('probs','market')]
    paired = [p for p in pairs if p['without_hit'] is not None]
    deltas = defaultdict(list)
    for p in pairs:
        deltas[p['sales_date']].append(p['hit'] - p['baseline'])
    blocks = {day:dict(n=len(v), net=sum(v)) for day,v in deltas.items()}
    net = sum(b['net'] for b in blocks.values())
    ci = None
    if len(blocks) > 1:
        # Cluster-robust uncertainty for the paired rate, clustered by sales date.
        se = stdev([v['net'] - v['n'] * net/n for v in blocks.values()])*math.sqrt(len(blocks))/n
        ci = [net/n + i * NormalDist().inv_cdf(.975) * se for i in (-1,1)]
    return dict(n_evaluable=n, paired=len(paired), missing_ablation=n-len(paired),
        contributions=sum(p['contributed'] for p in pairs), blocked=sum(p['blocked'] for p in pairs),
        changes=sum(p['primary'] != p['without_primary'] for p in paired),
        hits=sum(p['hit'] for p in pairs), market_hits=sum(p['baseline'] for p in pairs),
        oos_primary_hit_rate=mean(p['hit'] for p in pairs) if n else None,
        market_fav_hit_rate=mean(p['baseline'] for p in pairs) if n else None,
        flips=sum(p['flip'] for p in pairs), flip_wins=sum(p['hit'] > p['baseline'] for p in pairs),
        flip_losses_to_market=sum(p['hit'] < p['baseline'] for p in pairs), flip_net_gain=net,
        flip_both_wrong=sum(p['flip'] and not (p['hit'] or p['baseline']) for p in pairs),
        ablation_gain=sum(p['hit'] - p['without_hit'] for p in paired),
        brier_delta=pred['brier']-market['brier'] if n else None,
        logloss_delta=pred['log_loss']-market['log_loss'] if n else None,
        corp=pred if n else None, market_corp=market if n else None, by_day=blocks, paired_rate_ci95=ci)


def _development(rows, cutoff):
    rows = [r for r in rows if history_visible(r, cutoff) and r.get('actual_1x2_primary') in CLASSES]
    daily = defaultdict(list)
    for r in rows:
        top = a._top(r['inputs']['market_probs'])
        daily[r['sales_date']].append(int(r['actual_1x2_primary']==r['outcome']) - int(top==r['outcome']))
    return rows, daily


def _registration_status(rows, cutoff, schedule):
    if schedule and cutoff and cutoff < _at_day(schedule['expires']):
        return dict(status='FROZEN', reason='WINDOW_ALREADY_REGISTERED', expires=schedule['expires'])
    _, daily = _development(rows, cutoff)
    if len(daily) < 2:
        reason = 'INSUFFICIENT_DEVELOPMENT'
    elif not stdev(mean(v) for v in daily.values()):
        reason = 'NO_DEVELOPMENT_VARIATION'
    else:
        reason = 'DETECTABLE_GAIN_REQUIRED'
    return dict(status='EXPIRED' if schedule else 'UNREGISTERED', reason=reason, development_days=len(daily))


def register(development, *, as_of, detectable_gain):
    """Predeclare future whole-day windows using development sales-day variation, 95% CI and 80% power."""
    cutoff = instant(as_of)
    rows, daily = _development(_prepare(development)[0], cutoff)
    if len(daily) < 2 or not a._number(detectable_gain) or not 0 < detectable_gain < 1:
        return None
    sd = stdev(mean(v) for v in daily.values())
    if not sd:
        return None
    z = NormalDist()
    days = math.ceil(((z.inv_cdf(.975)+z.inv_cdf(.8))*sd/detectable_gain)**2)
    size = math.ceil(days * mean(map(len, daily.values())))
    start = cutoff.astimezone(BJ_TZ).date() + timedelta(days=1)
    # Prior spread sets the historical scale of material changes. Mid/deep demand independent support too.
    probs = [sorted(r['inputs']['market_probs'], reverse=True) for r in rows]
    margins = [p[0]-p[1] for p in probs]
    cap = median(math.log(p[0]/p[2]) for p in probs)
    if cap <= 0:
        return None
    schedule = dict(strategy_version=a.STRATEGY, frozen_at=as_of, needed=size, detectable_gain=detectable_gain,
        development_sd=sd, development_days=len(daily), development_count=len(rows),
        development_sha256=a.digest([[r[k] for k in ('input_sha256','result_sha256','sales_date',
            'result_available_at','actual_1x2_primary','outcome')] for r in rows]),
        start=start.isoformat(), singles_end=(start+timedelta(days=days)).isoformat(),
        combo_end=(start+timedelta(days=2*days)).isoformat(), expires=(start+timedelta(days=3*days)).isoformat(),
        update='expanding_embargo_3h', shift_cap=cap,
        margins=dict(even_shallow=min(margins),mid=median(margins),deep=max(margins)))
    schedule['schedule_sha256'] = a.digest(schedule)
    return schedule


def _registered(schedule, *, strategy_version=None):
    try:
        s = schedule
        days = [date.fromisoformat(s[k]) for k in ('start','singles_end','combo_end','expires')]
        return (s['schedule_sha256'] == a.digest(_unsigned(s, 'schedule_sha256'))
                and s['strategy_version'] == (strategy_version or a.STRATEGY) and s['update'] == 'expanding_embargo_3h'
                and instant(s['frozen_at']).astimezone(BJ_TZ).date() < days[0]
                and all(l < r for l,r in zip(days, days[1:])) and type(s['needed']) is int and s['needed'] > 0
                and 0 < s['detectable_gain'] < 1 and s['development_sd'] > 0 and len(s['development_sha256']) == 64
                and 0 < s['shift_cap'] < math.inf and 0 <= s['margins']['even_shallow'] <= s['margins']['mid'] <= s['margins']['deep'] <= 1)
    except (AttributeError, KeyError, TypeError, ValueError):
        return False


def _policy(names, config):
    return dict(weights=dict.fromkeys(names, 1.), margins=config['margins'], shift_cap=config['shift_cap'])


def _at_day(day):
    return datetime.fromisoformat(day).replace(tzinfo=BJ_TZ)


def _track(row, name, c, policy, base, pairs, detail):
    r = a.decide(row['inputs'], c, policy, purpose='shadow')
    contributing = [k for k in policy['weights'] if r.get('layers', {}).get(k,{}).get('contributed')]
    detail[name] = {k:r.get(k) for k in ('status','candidate_top1','recommended_primary','primary_source',
                                         'flipped_from_market','blocked_reasons','fused_probs')}
    if r['status'] != 'verified' or not contributing or r['fused_probs'] == r['market_probs']:
        return
    without = base['recommended_primary']
    if name == 'va_residual':
        without = r['layers']['va_mondrian']['without_primary']
        if 'va_mondrian' not in contributing:
            return
    pair = _pair(row, r['recommended_primary'], r['fused_probs'], without, True, bool(r['blocked_reasons']))
    pair['removed'] = {k:r['layers'][k]['without_primary'] for k in policy['weights']}
    pairs[name].append(pair)


def _coverage_at(rows, n_wf, boundary):
    # Only time-stamped results may establish that the minimum was already met at an earlier fold.
    return min(n_wf, len({r['match_id'] for r in rows if history_visible(r, boundary) and not r.get('source_error')}))


def evaluate(rows, *, n_wf, schedule=None, min_train=MIN_TRAIN, as_of=None):
    if min_train < MIN_TRAIN:
        raise ValueError('Minimum training count is 80')
    data, gaps = _prepare(rows)
    now = instant(as_of) if as_of else max((instant(r['result_available_at']) for r in data), default=None)
    if as_of and not now:
        raise ValueError('Missing evaluation clock')
    pending = sum(instant(r['result_available_at']) > now for r in data)
    if pending:
        gaps['RESULT_NOT_YET_AVAILABLE'] = pending
        data = [r for r in data if instant(r['result_available_at']) <= now]
    registered = _registered(schedule)
    config = schedule if registered else None
    need = config['needed'] if config else None
    pairs = {k:[] for k in TRACKS}
    folds, calibration, history = [], [], []
    activity = {k: Counter(available=0, authorized=0, contributed=0, changed_primary=0, blocked=0)
                for k in a.LAYERS}
    unavailable = {k: Counter() for k in a.LAYERS}
    closed = {end: _coverage_at(rows, n_wf, _at_day(config[end]))
              for end in ('singles_end', 'combo_end') if config and now and now >= _at_day(config[end])}
    singles, combo = {}, ()
    model, previous = {}, None
    for cutoff, group in _groups(data):
        train = [r for r in data if history_visible(r, cutoff)]
        upper = max((instant(r['result_available_at']) for r in train), default=None)
        key = tuple(r['match_id'] for r in train)
        if key != previous:
            model, previous = _fit(train, min_train), key
        fold = dict(evidence_cutoff_at=cutoff.isoformat(), n_train=len(train), n_test=len(group),
            train_until=upper.isoformat() if upper else None, causal_ok=not upper or upper <= cutoff-HISTORY_EMBARGO,
            fit_status=model['fit_status'], selected_lambda=model.get('selected_lambda'),
            selected_l1_ratio=model.get('selected_l1_ratio'), predictions=[])
        folds.append(fold)
        # No final labels are passed into the arbiter. Authorization is frozen before the next window starts.
        if 'singles_end' in closed and not singles and cutoff >= _at_day(config['singles_end']):
            singles = {k:grade(summarize(pairs[k]), closed['singles_end'], need, True) for k in a.LAYERS}
            combo = tuple(k for k in a.LAYERS if singles[k] == ACTIVE)
        for row in group:
            x, day = row['inputs'], row['sales_date']
            c = a.score_candidates(x, model, calibration, history)
            market = x['market_probs']
            top = a._top(market)
            base = a.decide(x,c,{},purpose='shadow')
            online = row.get('layers') or {}
            for k in a.LAYERS:
                activity[k]['available'] += int(c[k]['available'])
                if not c[k]['available']:
                    unavailable[k][c[k]['reason'] or 'UNAVAILABLE'] += 1
                for flag in ('authorized','contributed','changed_primary','blocked'):
                    activity[k][flag] += int(online.get(k,{}).get(flag) is True)
            detail = dict(match_id=row['match_id'], input_sha256=row['input_sha256'], market_top1=top,
                          actual=row['actual_1x2_primary'], actual_source=row.get('primary_source'),
                          online_layers=online, physical=base['recommended_primary'], residual_probs=c['residual']['probs'],
                          reasons={k:v['reason'] for k,v in c.items()})
            fold['predictions'].append(detail)
            pairs['market'].append(_pair(row, top, market, top))
            if base['recommended_primary']:
                pairs['physical'].append(_pair(row,base['recommended_primary'],market,top))
            if row.get('actual_1x2_primary') in CLASSES and row.get('fused_probs'):
                observed = _pair(row,row['actual_1x2_primary'],row['fused_probs'],top)
                pairs['actual'].append(observed)
                if row.get('high_conviction_eligible') is True:
                    pairs['core'].append(observed)
            if config and day >= config['start'] and cutoff >= _at_day(config['start']):
                end = 'singles_end' if day < config['singles_end'] else 'combo_end'
                boundary = _at_day(config[end])
                start = 'start' if end == 'singles_end' else 'singles_end'
                if day < config[end] and cutoff >= _at_day(config[start]) and history_visible(row, boundary):
                    if end == 'singles_end':
                        for k in a.LAYERS:
                            if c[k]['available']:
                                _track(row,k,c,_policy([k],config),base,pairs,detail)
                    elif len(combo) >= 2:
                        if 'residual' in combo and 'va_mondrian' in combo:
                            c = a.score_candidates(x,model,calibration,history,use_residual=True)
                            if c['residual']['available'] and c['va_mondrian']['available']:
                                _track(row,'va_residual',c,_policy(['residual','va_mondrian'],config),base,pairs,detail)
                        if all(c[k]['available'] for k in combo):
                            _track(row,'unified',c,_policy(combo,config),base,pairs,detail)
            _history(row,c,fold['train_until'],calibration,history)
    tracks = {k:summarize(v) for k,v in pairs.items()}
    grades = {}
    for k in (*a.LAYERS,'va_residual','unified'):
        end = 'singles_end' if k in a.LAYERS else 'combo_end'
        tracks[k]['n_wf_at_close'] = closed.get(end)
        grades[k] = grade(tracks[k],closed.get(end, 0),need,end in closed)
    if not singles:
        combo = tuple(k for k in a.LAYERS if grades[k] == ACTIVE)
    if len(combo) > 1:
        for k in combo:
            test = pairs['unified']
            removed = [p['removed'][k] for p in test]
            gain = sum(p['hit'] - int(s == p['outcome']) for s,p in zip(removed,test))
            tracks['unified'].setdefault('ablation_by_layer',{})[k] = gain
            if grades['unified'] == ACTIVE and (not all(removed) or gain <= 0 or (
                    'residual' in combo and k=='va_mondrian' and grades['va_residual'] != ACTIVE)):
                grades['unified'] = 'INELIGIBLE'
    enabled = combo if len(combo)==1 or grades['unified']==ACTIVE else ()
    gate = ACTIVE if enabled else ('INELIGIBLE' if 'INELIGIBLE' in grades.values() else INSUFFICIENT)
    if config and now and now >= _at_day(config['expires']):
        gate, enabled = 'EXPIRED', ()
    sets = [{p['match_id'] for p in pairs[k]} for k in a.LAYERS]
    return dict(n_wf=n_wf, tracks=tracks, folds=folds, gate=gate, qualification=grades, enabled=list(enabled),
        schedule=config, coverage=dict(verified=len(data),rejected=gaps,common=len(set.intersection(*sets)),
            candidates={k:dict(activity[k],unavailable=dict(unavailable[k])) for k in activity},
            registration=_registration_status(data, now, config), missing_registration=not registered,
            cold_start=sum(f['n_test'] for f in folds if f['fit_status']=='cold_start')),
        calibration=calibration, history=history)


def _unsigned(obj, key):
    return {k:v for k,v in obj.items() if k != key}


def _grant(report, upper, stamp, generation):
    names, s = report['enabled'], report['schedule']
    if not names or not s or not upper:
        return {}
    tests = names.copy()
    if len(names) > 1:
        tests.append('unified')
        if {'residual','va_mondrian'} <= set(names):
            tests.append('va_residual')
    evidence = {k:{key:v for key,v in report['tracks'][k].items() if key in (
        'n_wf_at_close','n_evaluable','paired','contributions','flip_net_gain','ablation_gain','brier_delta','logloss_delta',
        'oos_primary_hit_rate','market_fav_hit_rate','ablation_by_layer')} for k in tests}
    policy = dict(_policy(names,s), strategy_version=a.STRATEGY, train_until=upper, issued_at=stamp,
                  generation=generation, schedule=s, evidence=evidence, n_wf=report['n_wf'])
    policy['qualification_version'] = a.digest(policy)
    return policy


def valid_grant(policy, cutoff, *, strategy_version=None):
    try:
        p, now = policy, instant(cutoff)
        names = set(p['weights'])
        s, issued = p['schedule'], instant(p['issued_at'])
        if (not names or not names <= set(a.LAYERS) or p['strategy_version'] != (strategy_version or a.STRATEGY)
                or not _registered(s, strategy_version=strategy_version) or not issued or not now or not instant(p['train_until'])
                or not (_at_day(s['combo_end' if len(names)>1 else 'singles_end']) <= issued <= now < _at_day(s['expires']))
                or instant(p['train_until']) > issued-HISTORY_EMBARGO or len(p['generation']) != 64
                or p['qualification_version'] != a.digest(_unsigned(p,'qualification_version'))
                or any(p[k] != v for k,v in _policy(names,s).items())):
            return False
        tests = names.copy()
        if len(names) > 1:
            tests.add('unified')
            if any(p['evidence']['unified']['ablation_by_layer'][k] <= 0 for k in names):
                return False
            if {'residual','va_mondrian'} <= names:
                tests.add('va_residual')
        return all(type(m['n_wf_at_close']) is int and m['n_wf_at_close'] <= p['n_wf']
                   and grade(m, m['n_wf_at_close'], s['needed'], True) == ACTIVE
                   for m in (p['evidence'][k] for k in tests))
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return False


def _snapshot(state, cutoff, strategy):
    try:
        pub = state['publication']
        if (state['version'] != 3 or pub['strategy_version'] != strategy
                or state['state_sha256'] != a.digest(_unsigned(state,'state_sha256'))
                or not instant(pub['as_of']) <= instant(cutoff)
                or (pub['train_until'] and instant(pub['train_until']) > instant(pub['as_of'])-HISTORY_EMBARGO)):
            return None
        return pub
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return None


def current_snapshot(state, cutoff):
    return _snapshot(state, cutoff, a.STRATEGY)


def validated_policy(state, cutoff):
    pub = current_snapshot(state, cutoff)
    if not pub or pub.get('gate') != ACTIVE:
        return {}
    p = pub.get('policy')
    if (valid_grant(p,cutoff) and p['generation'] == pub.get('generation') and p['issued_at'] == pub['as_of']
            and p['train_until'] == pub['train_until'] and p['schedule'] == pub['schedule']
            and all(pub['qualification'].get(k) == ACTIVE for k in p['evidence'])):
        return p
    return {}


def _publish(state, records, state_path, features):
    # Stage both files before changing either. The self-contained state is the commit point.
    for path in (state_path,features):
        path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=features.parent) as fd, tempfile.TemporaryDirectory(dir=state_path.parent) as sd:
        staged, previous = Path(fd)/'next', Path(fd)/'previous'
        atomic_write_ledger(staged, records)
        save_residual_state(state, Path(sd)/'next')
        if features.exists():
            previous.write_bytes(features.read_bytes())
        os.replace(staged,features)
        try:
            os.replace(Path(sd)/'next',state_path)
        except BaseException:
            if previous.exists():
                os.replace(previous,features)
            else:
                features.unlink(missing_ok=True)
            raise


def evaluate_nonfav_fork(rows, *, as_of=None):
    """Fit & causally evaluate the 3-parameter conditional DRAW vs DOG fork on real-clocked non-favorite outcomes."""
    return fit_nonfav_fork_model(rows, as_of=as_of)


def _publication_candidate(rows, state_path, feature_path, *, as_of, schedule=None, n_wf=None, exclusions=None):
    """Build and verify the next pair entirely in memory, including its original generation."""
    state_path, feature_path = Path(state_path), Path(feature_path)
    now = instant(as_of)
    if not now or state_path.resolve() == feature_path.resolve():
        raise ValueError('Invalid publication target or clock')
    old = load_residual_state(state_path)
    if state_path.exists() and not old:
        raise ValueError('Unreadable publication')
    old = old or {}
    prior = current_snapshot(old,as_of)
    migrating = False
    if old.get('publication') and not prior:
        legacy = getattr(a, 'LEGACY_STRATEGY', 'primary-1x2-v1')
        if legacy != a.STRATEGY:
            prior = _snapshot(old,as_of,legacy)
            migrating = bool(prior)
    if old.get('publication') and not prior:
        raise ValueError('Invalid or later publication')
    if prior:
        persisted, error = load_ledger(feature_path)
        if (error or not feature_path.is_file() or a.digest([persisted, prior['train_until'], prior['schedule'], prior['strategy_version']])
                != prior['generation']):
            raise ValueError('Feature generation does not match published state')
    previous = None if migrating else (prior or {}).get('schedule')
    if previous and (schedule is None or now < _at_day(previous['expires'])):
        if schedule and schedule != previous:
            raise ValueError('Frozen evaluation window cannot be changed')
        schedule = previous
    elif schedule is not None:
        if (not _registered(schedule) or instant(schedule['frozen_at']) != now
                or schedule != register(rows, as_of=as_of, detectable_gain=schedule['detectable_gain'])):
            raise ValueError('Registration must be computed now from observed development batches')
    # Repair exclusions apply to fitting, evaluation and derived fields only.
    # Preserve rejected records unchanged in the feature ledger.
    review = [dict(r, source_error=exclusions[i]) if i in exclusions else r
              for i, r in enumerate(rows)] if exclusions else rows
    data, _ = _prepare(review)
    train = [r for r in data if history_visible(r,now)]
    report = evaluate(review,n_wf=len(data) if n_wf is None else n_wf,schedule=schedule,as_of=as_of)
    upper = max((instant(r['result_available_at']) for r in train),default=None)
    upper = upper.isoformat() if upper else None
    model = _fit(train,MIN_TRAIN)
    times = {r['match_id']:r for r in report['calibration'] if r['score_source']=='residual'}
    records = []
    for r, checked in zip(rows, review):
        if _reason(checked):
            records.append(r)
            continue
        x = r['inputs']
        records.append(dict(r,vector_14=vectorize_market_features(x['market_features'],14,x['market_probs']),
                            oos_residual=times.get(r['match_id'])))
    records.sort(key=lambda r:(r.get('sales_date',''),str(r.get('match_id',''))))
    generation = a.digest([records,upper,report['schedule'],a.STRATEGY])
    if prior and prior['generation']==generation and prior['as_of']==as_of and prior['n_wf']==report['n_wf']:
        return old, records, report, False
    policy = _grant(report,upper,as_of,generation)
    pub = {k:report[k] for k in ('gate','qualification','coverage','schedule','n_wf','calibration','history','tracks')}
    pub.update(strategy_version=a.STRATEGY,generation=generation,train_until=upper,as_of=as_of,policy=policy)
    if upper:
        model.update(max_kickoff_at=max(instant(r['kickoff_at']) for r in train).isoformat(),
                     max_result_available_at=upper)
    nonfav_fork = evaluate_nonfav_fork(review, as_of=as_of)
    state = dict(model,publication=pub,health_state=report['gate'],
                 residual_feedback_eligible='residual' in policy.get('weights',{}),
                 nonfav_fork=nonfav_fork)
    state['state_sha256'] = a.digest(state)
    if report['gate']==ACTIVE and not validated_policy(state,as_of):
        raise ValueError('Inconsistent qualification')
    return state, records, report, True


def refresh_state(rows, state_path, feature_path, *, as_of, schedule=None, n_wf=None, return_report=False, exclusions=None):
    state, records, report, changed = _publication_candidate(
        rows,state_path,feature_path,as_of=as_of,schedule=schedule,n_wf=n_wf,exclusions=exclusions)
    if changed:
        _publish(state,records,Path(state_path),Path(feature_path))
    return report if return_report else state
