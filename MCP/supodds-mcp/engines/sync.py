"""Settle what was actually delivered, preserving separate calibration and portfolio streams."""
from __future__ import annotations

import math
import re
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from . import arbiter as a, qualification as q
from .bayesian import BayesianTrackerEngine as Bayesian
from .common import (BJ_TZ, CLASSES, LAST_LEGACY_BATCH, _is_strict_finite_number, _is_truthy_flag, clean_str,
                     first_result_times, instant, is_valid_sales_date, iter_settled_prematch_cards,
                     load_ledger, normalize_probs)
from .conformal import ConformalEngine as Conformal
from .context import enrich_ah_regime, resolve_context_parts
from .diagnostics import compute_corp_mcb_dsc
from .feature_extractor import extract_features_from_db
from .okf_meta import scan_wiki_metadata
from .walkforward import discover_settled_db_samples


def _load_wiki_draft_metadata(root, as_of):
    wiki = root / 'skills/deep-analysis/wiki'
    scanned = scan_wiki_metadata(wiki,as_of=as_of) if wiki.is_dir() else {}
    index = wiki/'index.md'
    if index.is_file() and not any(v.get('entity_type')=='draft' for v in scanned.values()):
        for hid, stale in re.findall(r'^\*\s*\[(H\d+)\b.*?stale_after:\s*([0-9T:\-+Z]+)',
                                      index.read_text(encoding='utf-8-sig'), re.I|re.M):
            scanned.setdefault(hid.upper(),dict(entity_type='draft',stale_after=stale))
    return scanned


def _choe_ramdas_e_ab_pos(deltas):
    """Choe & Ramdas paired mixture e-process for differences in {-1,0,1}."""
    total = variance = 0.
    for i,d in enumerate(deltas):
        variance += (d-(total/i if i else 0.))**2
        total += d
    wealth = []
    for lam in (.05,.10,.20,.35):
        psi = (-math.log(1-2*lam)-2*lam)/4
        wealth.append(math.exp(min(500,max(-500,lam*total-psi*variance))))
    return round(sum(wealth)/len(wealth),4)


def _compute_primary_ab_eval(conformal_rows, bayesian_rows):
    portfolio = {r['match_id']:a._side(r.get('direction')) for r in bayesian_rows
                 if r.get('entity_id')=='portfolio:1x2_primary' and not _is_truthy_flag(r.get('known_answer_replay'))}
    seen, deltas, observations, rejected = set(), [], [], Counter()
    for row in sorted(conformal_rows,key=Conformal.sort_key):
        mid = row.get('match_id')
        if (not mid or mid in seen or _is_truthy_flag(row.get('known_answer_replay'))
                or row.get('score_source','market') != 'market'):
            continue
        seen.add(mid)
        status = row.get('settlement_status')
        primary = a._side(row.get('actual_1x2_primary'))
        if not status and not row.get('strategy_version') and row.get('sales_date','') <= LAST_LEGACY_BATCH:
            primary = primary or portfolio.get(mid)
            status = 'legacy_unverified'
        probs, error = normalize_probs(row.get('probs'))
        y = row.get('outcome')
        if (error or not primary or y not in CLASSES or status not in ('verified','legacy_unverified')
                or (mid in portfolio and portfolio[mid] != primary)):
            rejected['unverified'] += 1
            continue
        top = a._top(probs)
        if primary != top:
            deltas.append(int(y==primary)-int(y==top))
        observations.append(dict(row,probs=probs,hit=int(primary==y),raw_hit=int(top==y),settlement_status=status))
    n = len(observations)
    core = [r for r in observations if r['settlement_status']=='verified' and r.get('high_conviction') is True]
    def score(key, rows=observations):
        matched = [r for r in rows if r.get(key) is not None and not normalize_probs(r[key])[1]]
        return compute_corp_mcb_dsc([r[key] for r in matched],[r['outcome'] for r in matched]) if matched else {}
    def rate(rows, key='hit'):
        return round(sum(r[key] for r in rows)/len(rows),4) if rows else None
    out = dict(n_total=n,n_discordant=len(deltas),raw_argmax_hit_rate=rate(observations,'raw_hit'),
        actual_primary_hit_rate=rate(observations),delta_hit_rate=round(sum(deltas)/n,4) if n else None,
        e_ab_pos=_choe_ramdas_e_ab_pos(deltas),flip_net_gain=sum(deltas),flip_wins=deltas.count(1),
        flip_losses_to_market=deltas.count(-1),flip_both_wrong=deltas.count(0),unverified=rejected['unverified'],
        verified=sum(r['settlement_status']=='verified' for r in observations),
        high_conviction_track=dict(n_hc=len(core),coverage_ratio=round(len(core)/n,4) if n else None,
            hc_primary_hit_rate=rate(core),hc_brier=score('probs',core).get('brier')))
    # The aggregate is the historical series. Only the verified subset describes delivered decisions.
    out['by_status'] = {}
    for status in ('verified', 'legacy_unverified'):
        subset = [r for r in observations if r['settlement_status'] == status]
        out['by_status'][status] = dict(n_total=len(subset), actual_primary_hit_rate=rate(subset),
            raw_argmax_hit_rate=rate(subset, 'raw_hit'), flip_net_gain=sum(r['hit']-r['raw_hit'] for r in subset))
    for prefix,key in [('raw_oo_epc','probs'),('va_calibrated','va_calibrated_probs'),
                       ('residual','residual_probs'),('fused','fused_probs')]:
        stats = score(key)
        for dest,metric in [('brier','brier'),('logloss','log_loss')]:
            out[f'{prefix}_{dest}'] = round(stats[metric],8) if stats else None
            if prefix=='fused':
                raw = score('probs',[r for r in observations if r.get(key)])
                out['delta_'+dest] = stats[metric]-raw[metric] if stats and raw else None
    return out


def engine_activity(rows):
    by_layer = defaultdict(dict)
    for r in rows:
        eid = r.get('entity_id')
        if (eid in Bayesian.ENGINE_IDS and r.get('strategy_version')==a.STRATEGY
                and r.get('settlement_status')=='verified' and not _is_truthy_flag(r.get('known_answer_replay'))):
            by_layer[eid][r['match_id']] = r
    counts, alerts = {}, []
    for eid, matches in sorted(by_layer.items()):
        days = defaultdict(Counter)
        total = Counter()
        for r in matches.values():
            obs = {k:int(r.get(k) is True) for k in Bayesian.ENGINE_FLAGS}
            days[r['sales_date']].update(obs)
            total.update(obs)
        eligible_days = sorted(d for d,v in days.items() if v['available'])
        counts[eid] = dict(total,opportunities=len(eligible_days),latest=eligible_days[-1] if eligible_days else 'N/A')
        if len(eligible_days) >= 2:
            zero = [k for k in ('authorized','changed_primary') if not any(days[d][k] for d in eligible_days[-2:])]
            if zero:
                alerts.append(dict(code='ENGINE_DORMANT_ALERT',entity_id=eid,zero=zero,batches=eligible_days[-2:]))
    return dict(counts=counts,alerts=alerts)


def _calibration_records(card, sample):
    mid, day, _, _, ident, dec, ms, _, _, _, _ = card
    regime = ms.get('regime') or {}
    _, _, bucket = resolve_context_parts(context_bucket=(ms.get('wiki_scan') or {}).get('context_bucket'),
        league=clean_str(ident.get('league')),league_tier=clean_str(regime.get('league_tier')),
        ah_tier_and_refund=enrich_ah_regime(clean_str(regime.get('ah_tier_and_refund')),
                                clean_str((dec.get('three_dimensions') or {}).get('margin'))))
    cf = dec.get('conformal') or {}
    rec = {k:v for k,v in sample.items() if k not in ('inputs','layers','blocked_reasons')}
    rec.update(context_bucket=bucket,league=ident.get('league'),source_card=f'data/{day}/cards/{mid}.yaml',
               prediction_set=cf.get('prediction_set'),alpha_t=cf.get('alpha_t'),
               high_conviction=sample.get('high_conviction_eligible') is True)
    if sample['settlement_status']=='verified':
        receipt = dec['primary_arbiter']
        rec.update(score_source='market',oos=True,train_until=None,eligible=False)
        res = receipt['candidates'].get('residual',{})
        if res.get('available') and receipt.get('train_until'):
            rec['residual_probs'] = res['probs']
            yield dict(rec,score_source='residual',train_until=receipt['train_until'],probs=res['probs'],
                       eligible=receipt['layers']['residual']['authorized'])
    elif sample['settlement_status']=='legacy_unverified':
        for key in ('va_calibrated_probs','residual_probs'):
            v = cf.get(key) or (dec.get('residual_model') or {}).get(key)
            if v is not None and not normalize_probs(v)[1]:
                rec[key] = normalize_probs(v)[0]
    yield rec


def _drift(root, card):
    mid, day, _, cutoff, _, _, ms = card[:7]
    path = root/'data'/day/f'{mid}.db'
    if not path.is_file():
        return []
    try:
        result = extract_features_from_db(path,cutoff_time=cutoff.isoformat())
    except (ValueError, OSError, sqlite3.Error) as exc:
        return [dict(match_id=mid,error=str(exc))]
    raw = result['raw_tri_market_features']
    saved = (ms.get('market_vector') or {}).get('tri_market_features') or {}
    warnings = []
    for key in ('ou_line','ah_line_latest'):
        x,y = saved.get(key),raw.get(key)
        if _is_strict_finite_number(x) and _is_strict_finite_number(y) and abs(x-y) > .05+1e-9:
            warnings.append(dict(match_id=mid,field=key,card_value=x,db_value=y,abs_diff=abs(x-y)))
    return warnings


def _health(root,path,clock,metadata,prior,decay):
    meta = _load_wiki_draft_metadata(root,clock)
    for k,v in (metadata or {}).items():
        if isinstance(v,dict):
            meta[k] = {**meta.get(k,{}),**v}
    wiki = root/'skills/deep-analysis/wiki'
    h = Bayesian.health_report(ledger_path=str(path),entity_metadata=meta or None,as_of=clock,
        prior_strength=prior,decay_gamma=decay,include_contexts=False,wiki_root=str(wiki) if wiki.is_dir() else None)
    if h.get('status') != 'ok':
        return h
    result = {k:h.get(k) for k in ('total_rows','role_counts','context_counts','alerts')}
    result.update(as_of=clock,portfolio=None,playbooks=[],zero_obs_drafts={})
    names = {'portfolio:1x2_primary':'portfolio','portfolio:high_conviction_primary':'high_conviction_portfolio',
             'portfolio:sporttery_goals':'sporttery_goals_portfolio'}
    for e in h.get('entities',[]):
        eid = e['entity_id']
        summary = {k:e[k] for k in ('entity_id','n_obs','hits','posterior_mean','p_beat_market','advisory_status',
                                    'cusum_drift_e','e_pos','e_neg') if k in e}
        if eid in names:
            result[names[eid]] = {**summary,**{k:e[k] for k in ('mean_p_baseline','decayed_n_eff','decayed_p_below_market')}}
        elif e['entity_type']=='draft' and not e.get('n_obs'):
            result['zero_obs_drafts'].setdefault(e['advisory_status'],[]).append(eid)
        elif e['entity_type'] in ('draft','playbook') and e.get('n_obs'):
            result['playbooks'].append(summary)
    return result


def sync_day_ledgers(sales_date,repo_root,as_of=None,entity_metadata=None,conformal_ledger_path=None,
                     bayesian_ledger_path=None,residual_features_path=None,residual_state_path=None,
                     alpha_target=.20,gamma=.05,prior_strength=4.,decay_gamma=.95):
    def failure(code, stage='input', message=''):
        return dict(status='error',stage=stage,error=dict(error_code=code,message=message))
    sd,root = clean_str(sales_date),Path(clean_str(repo_root))
    if not is_valid_sales_date(sd):
        return failure('INVALID_SALES_DATE')
    if not root.is_absolute() or not root.is_dir():
        return failure('INVALID_REPO_ROOT')
    data = root/'data'
    if not (data/sd/'meta.md').is_file():
        return failure('META_NOT_FOUND')
    cpath = Path(conformal_ledger_path or data/'conformal_calibration.jsonl')
    bpath = Path(bayesian_ledger_path or data/'bayesian_tracker.jsonl')
    features = Path(residual_features_path or data/'residual_features.jsonl')
    state = Path(residual_state_path or data/'residual_model_state.json')
    if len({p.resolve() for p in (cpath,bpath,features,state)})!=4:
        return failure('OVERLAPPING_LEDGERS')
    old = []
    for path in (cpath,bpath,features):
        rows, error = load_ledger(path)
        if error:
            return dict(status='error',stage='load',error=error)
        old.append(rows)
    clocks = first_result_times(*old)
    # as_of scopes draft reviews. A caller cannot backdate a newly observed score.
    stamp = datetime.now(BJ_TZ).isoformat(timespec='seconds')
    ledger = {r['match_id']:r for r in old[2]}
    conformal, bayesian, warnings, samples = [], [], [], []
    try:
        cards = list(iter_settled_prematch_cards(str(root),sd,include_goals=True))
    except (OSError,ValueError,RuntimeError) as exc:
        return failure('CARD_ITER_ERROR','cards',str(exc))
    for card in cards:
        mid = card[0]
        seen = clocks.get(mid,stamp)
        if card[2]>instant(seen):
            return failure('INVALID_RESULT_CLOCK','cards',mid)
        sample = q.card_sample(card,seen)
        previous = ledger.get(mid,{})
        if previous.get('result_sha256') and any(previous.get(k)!=sample.get(k) for k in ('outcome','result_sha256','input_sha256')):
            return failure('CONFLICTING_SETTLEMENT','cards',mid)
        ledger[mid] = sample
        samples.append(sample)
        warnings.extend(_drift(root,card))
        conformal.extend(_calibration_records(card,sample))
        bayesian.extend(Bayesian.records_for_card(*card,result_available_at=seen))
    c = Conformal.record_outcomes(conformal,ledger_path=str(cpath),alpha_target=alpha_target,gamma=gamma) if conformal else {}
    if c.get('error'):
        return dict(c,stage='conformal')
    b = Bayesian.record_outcomes(bayesian,ledger_path=str(bpath),prior_strength=prior_strength,decay_gamma=decay_gamma) if bayesian else {}
    if b.get('error'):
        return dict(b,stage='bayesian')
    cr, err = load_ledger(cpath)
    br, berr = load_ledger(bpath)
    if err or berr:
        return dict(status='error',stage='readback',error=err or berr)
    health = _health(root,bpath,as_of or stamp,entity_metadata,prior_strength,decay_gamma)
    if health.get('error'):
        return dict(health,stage='health')
    try:
        # Reconcile the whole corpus at each card's original cutoff, just as in bootstrap.
        # Missing or changed databases never turn archived delivery facts into training data.
        discovery = discover_settled_db_samples(root, result_times=first_result_times(cr, br, list(ledger.values())))
        observed = {r['match_id']:r for r in discovery['samples']}
        for mid, row in ledger.items():
            if mid not in observed:
                observed[mid] = dict(row, source_error='NO_VERIFIABLE_DATABASE')
            elif row.get('result_sha256') and any(row.get(k) != observed[mid].get(k)
                    for k in ('outcome','input_sha256','result_sha256')):
                observed[mid]['source_error'] = 'CONFLICTING_SETTLEMENT'
        model = q.refresh_state(list(observed.values()), state, features, as_of=stamp, n_wf=discovery['n_extracted'])
    except (ValueError,OSError,RuntimeError) as exc:
        return failure('PUBLICATION_FAILED','qualification',str(exc))
    def stats(result, persisted):
        return dict(added_count=result.get('added_count',0),skipped_count=len(result.get('skipped',[])),total_rows=len(persisted))
    result = dict(status='ok',sales_date=sd,settled_card_count=len(cards),
        conformal=dict(stats(c,cr),latest_alpha_t=c.get('latest_alpha_t'),empirical_lac_coverage=c.get('empirical_lac_coverage')),
        bayesian=stats(b,br),primary_ab_eval=_compute_primary_ab_eval(cr,br),health=health,
        residual_health={k:model.get(k) for k in ('health_state','n_train','active_dim','selected_lambda','residual_feedback_eligible')},
        market_vector_drift_warnings=warnings,settlements=dict(Counter(r['settlement_status'] for r in samples)))
    telemetry = b.get('engine_telemetry',{})
    if telemetry.get('expected') or any(r.get('entity_type')=='engine' for r in br):
        result.update(engine_telemetry=telemetry,engine_activity=engine_activity(br),
                      qualification=model['publication']['qualification'])
    return result
