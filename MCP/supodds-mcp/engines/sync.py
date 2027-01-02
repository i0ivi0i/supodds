"""Settle what was actually delivered, preserving separate calibration and portfolio streams."""
from __future__ import annotations

import math
import hashlib
import re
import sqlite3
import tempfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from . import arbiter as a, qualification as q
from .bayesian import BayesianTrackerEngine as Bayesian
from .common import (BJ_TZ, CLASSES, LAST_LEGACY_BATCH, _is_strict_finite_number, _is_truthy_flag, clean_str,
                     first_result_observations, instant, is_valid_sales_date, iter_settled_prematch_cards,
                     load_ledger, normalize_probs, history_visible, HISTORY_EMBARGO)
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
        observations.append(dict(row,probs=probs,primary=primary,market_top1=top,hit=int(primary==y),raw_hit=int(top==y),settlement_status=status))
    n = len(observations)
    core = [r for r in observations if r['settlement_status']=='verified' and r.get('high_conviction') is True]
    nonfav = [r for r in observations if not r['raw_hit']]
    nonfav_rejected = [r for r in nonfav if r['primary'] != r['market_top1']]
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
        nonfav_capture=dict(n=len(nonfav),hits=sum(r['hit'] for r in nonfav),rejected=len(nonfav_rejected),
            capture_rate=rate(nonfav),reject_rate=round(len(nonfav_rejected)/len(nonfav),4) if nonfav else None),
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


def history_diagnostics(conformal_rows, bayesian_rows, residual_rows, cutoff_time):
    """Describe existing history at one explicit cutoff; never infer publication authority."""
    cutoff = instant(cutoff_time)
    def clock_reason(row):
        if _is_truthy_flag(row.get('known_answer_replay')):
            return 'KNOWN_ANSWER_REPLAY'
        prediction = instant(row.get('evidence_cutoff_at',row.get('cutoff_time')))
        kickoff, result = instant(row.get('kickoff_at')),instant(row.get('result_available_at'))
        for value,reason in ((prediction,'MISSING_PREDICTION_CLOCK'),(kickoff,'MISSING_KICKOFF_CLOCK'),
                             (result,'MISSING_RESULT_CLOCK')):
            if value is None:
                return reason
        if (('evidence_cutoff_at' in row and 'cutoff_time' in row
             and prediction != instant(row['cutoff_time'])) or not prediction < kickoff <= result):
            return 'CLOCK_MISMATCH'
        if cutoff is None:
            return 'MISSING_EVALUATION_CLOCK'
        if result > cutoff:
            return 'RESULT_NOT_YET_AVAILABLE'
        if result > cutoff-HISTORY_EMBARGO:
            return 'RESULT_EMBARGO'
        return None
    def score_reason(row):
        if row.get('outcome') not in CLASSES or normalize_probs(row.get('probs'))[1]:
            return 'INVALID_SCORE'
        if Conformal._stream(row) != ('market','') and not Conformal._valid_score(row):
            return 'INVALID_OOS_SCORE'
        return None
    def entity_reason(row):
        eid = Bayesian.normalize_entity_id(row.get('entity_id'))
        if eid in (*Bayesian.ENGINE_IDS,*Bayesian.PORTFOLIO_IDS):
            return 'NON_ADVISORY_ENTITY'
        return Bayesian._history_exclusion(row)
    def summarize(rows,key,reason,select):
        rejected, seen = Counter(),set()
        reasons = [clock_reason(r) or reason(r) for r in rows]
        eligible = {key(r) for r in select([r for r,e in zip(rows,reasons) if not e])}
        for row,error in zip(rows,reasons):
            identity = key(row)
            error = error or ('CONFLICTING_ID' if identity not in eligible else
                              'DUPLICATE_KEY' if identity in seen else None)
            if error:
                rejected[error] += 1
            else:
                seen.add(identity)
        return dict(raw_rows=len(rows),unique_matches=len({r.get('match_id') for r in rows}),
                    causal_rows=sum(history_visible(r,cutoff) for r in rows),usable_rows=len(seen),excluded=dict(rejected))
    ckey = Conformal._record_key
    bkey = lambda r:(r.get('match_id'),Bayesian.normalize_entity_id(r.get('entity_id')))
    rkey = lambda r:r.get('match_id')
    cs = lambda rows:Conformal._filter_causal(rows,cutoff,None)
    bs = lambda rows:Bayesian._filter_causal_rows(rows,cutoff)
    rs = lambda rows:q._prepare(rows)[0]
    cf = summarize(conformal_rows,ckey,score_reason,cs)
    bayes = summarize(bayesian_rows,bkey,entity_reason,bs)
    cf['streams'],bayes['entities'] = [],{}
    streams,entities = defaultdict(list),defaultdict(list)
    for row in conformal_rows:
        streams[Conformal._stream(row)].append(row)
    for row in bayesian_rows:
        if Bayesian.normalize_entity_id(row.get('entity_id')) in (*Bayesian.ENGINE_IDS,*Bayesian.PORTFOLIO_IDS):
            continue
        entities[Bayesian.normalize_entity_id(row.get('entity_id')) or ''].append(row)
    for (source,version),rows in sorted(streams.items()):
        cf['streams'].append(dict(score_source=source,strategy_version=version,
                                  usable_rows=summarize(rows,ckey,score_reason,cs)['usable_rows']))
    for entity,rows in sorted(entities.items()):
        bayes['entities'][entity] = summarize(rows,bkey,entity_reason,bs)['usable_rows']
    return dict(cutoff_time=cutoff.isoformat() if cutoff else None,conformal=cf,bayesian=bayes,
                residual=summarize(residual_rows,rkey,q._reason,rs))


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
             'portfolio:nonfav_1x2_primary':'nonfav_portfolio',
             'portfolio:sporttery_goals':'sporttery_goals_portfolio'}
    for e in h.get('entities',[]):
        eid = e['entity_id']
        summary = {k:e[k] for k in ('entity_id','n_obs','hits','posterior_mean','p_beat_market','advisory_status',
                                    'cusum_drift_e','e_pos','e_neg','hit_breakdown','miss_breakdown') if k in e}
        if eid in names:
            result[names[eid]] = {**summary,**{k:e[k] for k in ('mean_p_baseline','decayed_n_eff','decayed_p_below_market')}}
        elif e['entity_type']=='draft' and not e.get('n_obs'):
            result['zero_obs_drafts'].setdefault(e['advisory_status'],[]).append(eid)
        elif e['entity_type'] in ('draft','playbook') and e.get('n_obs'):
            result['playbooks'].append(summary)
    return result


def _repair_history(root, paths, old, as_of, repair):
    """Reconcile existing keys with frozen cards, without opening odds databases."""
    import yaml
    def failure(code, message=''):
        return dict(status='error',stage='repair',error=dict(error_code=code,message=message))
    mode = repair.get('mode','preview')
    observe_verified = bool(repair.get('observe_verified_results', False))
    if mode not in ('preview','apply') or not instant(as_of):
        return failure('INVALID_REPAIR_REQUEST', 'repair needs mode preview/apply and an actual as_of')
    # Bind byte-exact sources, including absent files, to the reviewable preview.
    originals = {p:p.read_bytes() if p.is_file() else None for p in paths}
    sources = dict(originals)
    cards, rejected = {}, {}
    days = sorted({clean_str(r.get('sales_date')) for rows in old for r in rows if is_valid_sales_date(r.get('sales_date'))})
    for day in days:
        for name in ('meta.md','journal.md'):
            p = root/'data'/day/name
            sources[p] = p.read_bytes() if p.is_file() else None
        try:
            for card in iter_settled_prematch_cards(str(root),day,include_goals=True):
                cards[day,card[0]] = card
        except (ValueError,OSError,RuntimeError) as exc:
            return failure('REPAIR_SOURCE_CONFLICT',str(exc))
    candidates, details, counts = [], [], {}
    evidence, expected = {}, {}
    for rows in old:
        for row in rows:
            day, mid = clean_str(row.get('sales_date')),clean_str(row.get('match_id'))
            key = day,mid
            if key in expected or key in rejected:
                continue
            path = root/'data'/day/'cards'/f'{mid}.yaml'
            sources[path] = path.read_bytes() if path.is_file() else None
            if sources[path] is None:
                rejected[key] = 'MISSING_CARD'
                continue
            card = cards.get(key)
            if not card:
                # The settlement iterator has already checked replay flags for accepted cards.
                doc = yaml.safe_load(sources[path]) or {}
                ms = (doc.get('announce') or {}).get('memory_summary') or {}
                replay = any(_is_truthy_flag(d.get('known_answer_replay'))
                             for d in (doc, ms, ms.get('data_ref') or {}))
                rejected[key] = 'KNOWN_ANSWER_REPLAY' if replay else 'MISSING_FROZEN_CARD_OR_RESULT'
                continue
            sample = q.card_sample(card,None)
            if sample['settlement_status'] != 'verified' and sample['settlement_status'] != 'legacy_unverified':
                rejected[key] = 'MISSING_DELIVERY'
                continue
            expected[key] = (sample, {Conformal._record_key(r):r for r in _calibration_records(card,sample)},
                {(r['match_id'],Bayesian.normalize_entity_id(r['entity_id'])):r for r in Bayesian.records_for_card(*card)})

    def compare(row, target, kind):
        if _is_truthy_flag(row.get('known_answer_replay')):
            return 'KNOWN_ANSWER_REPLAY'
        for field in ('cutoff_time','evidence_cutoff_at','kickoff_at'):
            value = row.get(field)
            other = target.get('cutoff_time' if field=='evidence_cutoff_at' else field)
            if value not in (None,'') and instant(value) != instant(other):
                return 'KICKOFF_CONFLICT' if field=='kickoff_at' else 'CUTOFF_CONFLICT'
        if row.get('outcome') is not None and row['outcome'] != target['outcome']:
            return 'OUTCOME_CONFLICT'
        for field in ('strategy_version','input_sha256','result_sha256','inputs','actual_1x2_primary',
                      'market_probs','fused_probs','market_top1','recommended_primary'):
            if row.get(field) is not None and row[field] != target.get(field):
                return 'FROZEN_INPUT_CONFLICT'
        if kind == 'bayesian':
            for field in ('direction','hit','playbook_version','evidence_ref','observation_role'):
                if row.get(field) != target.get(field):
                    return 'PREDICTION_CONFLICT'
            if row.get('p_baseline') != target.get('p_baseline'):
                actual,error = Bayesian.clamp_baseline(row.get('p_baseline'))
                frozen,ferror = Bayesian.clamp_baseline(target.get('p_baseline'))
                if error or ferror or actual != frozen:
                    return 'PREDICTION_CONFLICT'
        elif row.get('probs') != target.get('probs'):
            if kind != 'conformal':
                return 'PREDICTION_CONFLICT'
            normalized,error = Conformal.normalize_probs(target.get('probs'))
            if error:
                return 'PREDICTION_CONFLICT'
            # record_outcomes normalizes first, then the ACI writer normalizes again.
            canonical = Conformal._replay_aci_rows([dict(target,probs=normalized)])[0]['probs']
            if row.get('probs') != canonical:
                return 'PREDICTION_CONFLICT'
        return None

    # First reconcile all identities; conflicting rows never donate a timestamp.
    reconciled = []
    for kind,rows in zip(('conformal','bayesian','residual'),old):
        matched = []
        for row in rows:
            key = clean_str(row.get('sales_date')),clean_str(row.get('match_id'))
            group = expected.get(key)
            target = None
            if group:
                if kind=='conformal':
                    target = group[1].get(Conformal._record_key(row))
                elif kind=='bayesian':
                    target = group[2].get((row.get('match_id'),Bayesian.normalize_entity_id(row.get('entity_id'))))
                    if target:
                        target = dict(target,outcome=group[0]['outcome'])
                else:
                    target = group[0]
            reason = rejected.get(key) or ('PREDICTION_SOURCE_MISMATCH' if not target else compare(row,target,kind))
            matched.append((row,target,reason,key))
            seen = instant(row.get('result_available_at'))
            if not reason and seen and seen >= instant(target['kickoff_at']) and clean_str(row.get('result_source')):
                evidence.setdefault(key,[]).append((seen,row['result_available_at'],row['result_source']))
        reconciled.append(matched)
    exclusions = {}
    for kind,matched in zip(('conformal','bayesian','residual'),reconciled):
        stats = dict(raw_rows=len(matched),unique_matches=len({v[0].get('match_id') for v in matched}),
                     repairable=0,complete=0,missing_evidence=0,conflicts=0,visible_before=0,visible_after=0)
        updated = []
        for index,(row,target,reason,key) in enumerate(matched):
            patch, pointers = {}, []
            if not reason:
                for field in ('cutoff_time','kickoff_at'):
                    if row.get(field) in (None,''):
                        patch[field] = target[field]
                if row.get('result_available_at') in (None,''):
                    observations = evidence.get(key,[])
                    if observations:
                        _, patch['result_available_at'], pointer = min(observations,key=lambda v:v[0])
                        pointers.append(pointer)
                        if not clean_str(row.get('result_source')):
                            patch['result_source'] = pointer
                    elif observe_verified and instant(as_of) >= instant(target['kickoff_at']):
                        meta_rel = f'data/{key[0]}/meta.md' if (root/'data'/key[0]/'meta.md').is_file() else f'data/{key[0]}/journal.md'
                        patch['result_available_at'] = as_of
                        pointers.append(meta_rel)
                        if not clean_str(row.get('result_source')):
                            patch['result_source'] = meta_rel
                    else:
                        reason = 'MISSING_RESULT_EVIDENCE'
                elif not instant(row['result_available_at']) or instant(row['result_available_at']) < instant(target['kickoff_at']):
                    reason = 'INVALID_RESULT_CLOCK'
                elif not clean_str(row.get('result_source')):
                    matches = [v for v in evidence.get(key,[]) if v[0] == instant(row['result_available_at'])]
                    if matches:
                        patch['result_source'] = matches[0][2]
                        pointers.append(matches[0][2])
                    else:
                        reason = 'MISSING_RESULT_EVIDENCE'
            if reason:
                patch = {}
                if kind == 'residual':
                    exclusions[index] = reason
                stats['conflicts' if reason.endswith('CONFLICT') else 'missing_evidence'] += 1
            else:
                stats['repairable' if patch else 'complete'] += 1
            candidate = dict(row,**patch)
            updated.append(candidate)
            stats['visible_before'] += int(not reason and history_visible(row,instant(as_of)))
            stats['visible_after'] += int(not reason and history_visible(candidate,instant(as_of)))
            details.append(dict(ledger=kind,row=index+1,match_id=row.get('match_id'),
                key=list(Conformal._record_key(row)) if kind=='conformal' else
                    [row.get('match_id'),Bayesian.normalize_entity_id(row.get('entity_id'))] if kind=='bayesian' else [row.get('match_id')],
                reason=reason or ('REPAIRABLE' if patch else 'COMPLETE'),
                changes={k:dict(before=row.get(k),after=v) for k,v in patch.items()},
                evidence=[f'data/{key[0]}/cards/{key[1]}.yaml',*pointers],
                qualification_reason=(reason or q._reason(candidate)) if kind=='residual' else
                    ('INVALID_OOS_SCORE' if kind=='conformal' and row.get('strategy_version') and not Conformal._valid_score(candidate) else None)))
        candidates.append(updated)
        counts[kind] = stats
    publication = dict(derived_changes=[])
    if candidates[2] != old[2]:
        try:
            model, records, report, _ = q._publication_candidate(
                candidates[2],paths[3],paths[2],as_of=as_of,exclusions=exclusions)
            previous = {r.get('match_id'):r for r in old[2]}
            for row in records:
                changes = {k:dict(before=previous.get(row.get('match_id'),{}).get(k),after=row.get(k))
                           for k in ('vector_14','oos_residual')
                           if previous.get(row.get('match_id'),{}).get(k) != row.get(k)}
                if changes:
                    publication['derived_changes'].append(dict(match_id=row.get('match_id'),changes=changes))
            publication.update(generation=model['publication']['generation'],coverage=report['coverage'],
                               qualification=report['qualification'])
        except (ValueError,OSError,RuntimeError) as exc:
            publication['error'] = str(exc)
    source_sha = {str(p):hashlib.sha256(raw).hexdigest() if raw is not None else None for p,raw in sources.items()}
    digest = a.digest(dict(sources=source_sha,as_of=instant(as_of).isoformat(),details=details,publication=publication))
    result = dict(status='ok',mode=mode,preview_sha256=digest,as_of=as_of,ledgers=counts,details=details,
                  source_sha256=source_sha,residual_publication=publication,applied=False)
    if mode=='preview':
        return result
    if repair.get('preview_sha256') != digest:
        return failure('REPAIR_SOURCE_CHANGED','An unchanged preview_sha256 is required')
    if any(v['conflicts'] for v in counts.values()) and not repair.get('skip_conflicts', False):
        return failure('REPAIR_CONFLICT','Resolve conflicting evidence before any write')
    if publication.get('error'):
        return failure('REPAIR_PUBLICATION_FAILED',publication['error'])
    if not any(v['repairable'] for v in counts.values()):
        return result
    try:
        for p,raw in sources.items():
            if (p.read_bytes() if p.is_file() else None) != raw:
                return failure('REPAIR_SOURCE_CHANGED',str(p))
    except OSError as exc:
        return failure('REPAIR_SOURCE_CHANGED',str(exc))
    touched = []
    try:
        if candidates[0] != old[0]:
            touched.append(paths[0])
            Conformal.atomic_write_ledger(paths[0],candidates[0])
        if candidates[1] != old[1]:
            touched.append(paths[1])
            Bayesian.atomic_write_ledger(paths[1],candidates[1])
        if candidates[2] != old[2]:
            # refresh_state checks the ORIGINAL feature generation before replacing the pair.
            touched.extend(paths[2:])
            q.refresh_state(candidates[2],paths[3],paths[2],as_of=as_of,exclusions=exclusions)
    except BaseException as exc:
        for p in reversed(touched):
            raw = originals[p]
            if (p.read_bytes() if p.is_file() else None) == raw:
                continue
            if raw is None:
                p.unlink(missing_ok=True)
            else:
                with tempfile.TemporaryDirectory(dir=p.parent) as folder:
                    saved = Path(folder)/'previous'
                    saved.write_bytes(raw)
                    saved.replace(p)
        if any((p.read_bytes() if p.is_file() else None) != originals[p] for p in touched):
            raise RuntimeError('Repair rollback digest mismatch') from exc
        if not isinstance(exc, (ValueError,OSError,RuntimeError)):
            raise
        return failure('REPAIR_PUBLICATION_FAILED',str(exc))
    result['applied'] = True
    return result


def sync_day_ledgers(sales_date,repo_root,as_of=None,entity_metadata=None,conformal_ledger_path=None,
                     bayesian_ledger_path=None,residual_features_path=None,residual_state_path=None,
                     alpha_target=.20,gamma=.05,prior_strength=4.,decay_gamma=.95,repair=None):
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
    if repair is not None:
        if not isinstance(repair,dict):
            return failure('INVALID_REPAIR_REQUEST')
        return _repair_history(root,(cpath,bpath,features,state),old,as_of,repair)
    # as_of scopes draft reviews. A caller cannot backdate a newly observed score.
    stamp = datetime.now(BJ_TZ).isoformat(timespec='seconds')
    history = defaultdict(list)
    for rows in old:
        for row in rows:
            history[row.get('match_id')].append(row)
    ledger = {r['match_id']:r for r in old[2]}
    conformal, bayesian, warnings, samples = [], [], [], []
    try:
        cards = list(iter_settled_prematch_cards(str(root),sd,include_goals=True))
    except (OSError,ValueError,RuntimeError) as exc:
        return failure('CARD_ITER_ERROR','cards',str(exc))
    for card in cards:
        mid = card[0]
        sample = q.card_sample(card,stamp)
        observation = first_result_observations(history[mid],identity=sample).get(mid,{})
        sample.update(observation)
        if card[2]>instant(sample['result_available_at']):
            return failure('INVALID_RESULT_CLOCK','cards',mid)
        previous = ledger.get(mid,{})
        if previous.get('result_sha256') and any(previous.get(k)!=sample.get(k) for k in ('outcome','result_sha256','input_sha256')):
            return failure('CONFLICTING_SETTLEMENT','cards',mid)
        ledger[mid] = sample
        samples.append(sample)
        warnings.extend(_drift(root,card))
        conformal.extend(_calibration_records(card,sample))
        for record in Bayesian.records_for_card(*card,result_available_at=stamp):
            record.update(observation)
            bayesian.append(record)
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
        discovery = discover_settled_db_samples(root, result_rows=[*cr,*br,*ledger.values()])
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
    result['registration'] = model['publication']['coverage']['registration']
    result['history'] = history_diagnostics(cr,br,list(observed.values()),as_of or stamp)
    telemetry = b.get('engine_telemetry',{})
    if telemetry.get('expected') or any(r.get('entity_type')=='engine' for r in br):
        result.update(engine_telemetry=telemetry,engine_activity=engine_activity(br),
                      qualification=model['publication']['qualification'])
    return result
