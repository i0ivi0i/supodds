"""Read-only coverage and causal 1X2 replay. Only --bootstrap-state publishes a snapshot."""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = 'engines'

from . import qualification as q
from .common import (BJ_TZ, finished_scores, first_result_times, instant, is_valid_sales_date,
                     iter_settled_prematch_cards, load_ledger, normalize_probs)
from .diagnostics import compute_corp_mcb_dsc
from .feature_extractor import extract_features_from_db
from .residual_model import load_residual_state


def _clocks(data):
    ledgers = []
    for name in ('residual_features', 'conformal_calibration', 'bayesian_tracker'):
        rows, error = load_ledger(data / f'{name}.jsonl')
        if error:
            raise ValueError(error)
        ledgers.append(rows)
    return first_result_times(*ledgers)


def discover_settled_db_samples(repo_root, *, result_times=None):
    """Count unique settled prematch baselines. Closing-only observations never enter a fold."""
    data = Path(repo_root).resolve() / 'data'
    if not data.is_dir():
        raise FileNotFoundError(data)
    clocks = _clocks(data) if result_times is None else result_times
    cards = {(c[1], c[0]): c for c in iter_settled_prematch_cards(str(data.parent), include_goals=True)}
    days = sorted(p for p in data.iterdir() if p.is_dir() and is_valid_sales_date(p.name))
    files = [path for day in days for path in sorted(day.glob('*.db'))]
    by_day = {d.name: finished_scores(d)[0] for d in days}
    counts = Counter(p.stem for p in files)
    matched = 0
    samples, skipped, seen = [], [], set()
    for path in files:
        mid, day = path.stem, path.parent.name
        key = dict(match_id=mid, sales_date=day)
        score = by_day[day].get(mid)
        if mid in seen or score is None:
            skipped.append(dict(key, reason='DUPLICATE_MATCH_ID' if mid in seen else 'UNMATCHED_SCORE'))
            continue
        matched += 1
        card = cards.get((day, mid))
        cutoff = card[3].isoformat() if card else None
        try:
            feature = extract_features_from_db(path, cutoff_time=cutoff)
        except (ValueError, OSError, sqlite3.Error) as exc:
            skipped.append(dict(key, reason='EXTRACTION_FAILED', error=str(exc)))
            continue
        if feature['match_id'] != mid or feature['sales_date'] not in ('', day):
            skipped.append(dict(key, reason='DB_IDENTITY_MISMATCH'))
            continue
        if not instant(feature['kickoff_at']) or normalize_probs(feature['market_probs'])[1]:
            skipped.append(dict(key, reason='INVALID_BASELINE'))
            continue
        seen.add(mid)
        home, away = score
        outcome = 'H' if home > away else 'A' if away > home else 'D'
        row = dict(key, kickoff_at=feature['kickoff_at'], cutoff_time=cutoff, outcome=outcome,
                   result_available_at=clocks.get(mid), settlement_status='unverified',
                   source_db=path.relative_to(data.parent).as_posix())
        if card:
            row.update(q.card_sample(card, clocks.get(mid)))
            if row['settlement_status'] == 'verified':
                error = q.source_error(row, path, feature)
                if error:
                    row['source_error'] = error
        if counts[mid] > 1:
            row['source_error'] = 'DUPLICATE_MATCH_ID'
        row.update({k: feature[k] for k in ('market_probs','market_source','vector_14','vector_10')})
        samples.append(row)
    samples.sort(key=lambda r: (r['sales_date'], r['match_id']))
    return dict(n_db_total=len(files), n_score_matched=matched, n_extracted=len(samples),
                samples=samples, skipped=skipped)


def _report(discovery, evaluation):
    rows = discovery['samples']
    report = {k:v for k,v in evaluation.items() if k not in ('calibration','history')}
    verified = report['coverage']['verified']
    report.update(status='ok', n_db_total=discovery['n_db_total'], n_score_matched=discovery['n_score_matched'],
                  n_sales_dates=len({r['sales_date'] for r in rows}), n_real_cutoff=sum(bool(r.get('cutoff_time')) for r in rows),
                  n_verified=verified, n_unverified=len(rows)-verified,
                  n_result_clock=sum(bool(instant(r.get('result_available_at'))) for r in rows),
                  market_sources=dict(Counter(r['market_source'] for r in rows)),
                  skipped_counts=dict(Counter(r['reason'] for r in discovery['skipped'])),
                  market_diagnostic=compute_corp_mcb_dsc([r['market_probs'] for r in rows], [r['outcome'] for r in rows]),
                  all_folds_causal=all(f['causal_ok'] for f in report['folds']),
                  walkforward_gate_passed=report['gate']==q.ACTIVE)
    return report


def run_walkforward_backtest(repo_root, *, _preloaded_discovery=None):
    disc = _preloaded_discovery or discover_settled_db_samples(repo_root)
    stamp = datetime.now(BJ_TZ).isoformat()
    path = Path(repo_root) / 'data' / 'residual_model_state.json'
    old = load_residual_state(path)
    prior = q.current_snapshot(old, stamp)
    if path.exists() and (not old or (old.get('publication') and not prior)):
        raise ValueError('Invalid publication or later clock')
    report = q.evaluate(disc['samples'], n_wf=disc['n_extracted'], schedule=(prior or {}).get('schedule'), as_of=stamp)
    return _report(disc, report)


def bootstrap_residual_state(repo_root, *, features_output_path=None, state_output_path=None, detectable_gain=None):
    data = Path(repo_root).resolve() / 'data'
    disc = discover_settled_db_samples(repo_root)
    if not disc['samples']:
        raise ValueError('No settled prematch baselines to publish')
    stamp = datetime.now(BJ_TZ).isoformat()
    schedule = None
    if detectable_gain is not None:
        schedule = q.register(disc['samples'], as_of=stamp, detectable_gain=detectable_gain)
        if not schedule:
            raise ValueError('Cannot pre-register without observed development variation and a valid detectable gain')
    state = q.refresh_state(disc['samples'], state_output_path or data/'residual_model_state.json',
                            features_output_path or data/'residual_features.jsonl', as_of=stamp,
                            n_wf=disc['n_extracted'], schedule=schedule, return_report=True)
    return _report(disc, state)


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo-root', type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument('--bootstrap-state', action='store_true')
    parser.add_argument('--features-out', type=Path)
    parser.add_argument('--state-out', type=Path)
    parser.add_argument('--register-gain', type=float, help='Predeclare a detectable paired gain for future sales days')
    parser.add_argument('--include-folds', action='store_true')
    parser.add_argument('--json', action='store_true', help='Print compact JSON')
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        if args.bootstrap_state:
            report = bootstrap_residual_state(args.repo_root, features_output_path=args.features_out,
                                              state_output_path=args.state_out, detectable_gain=args.register_gain)
        else:
            if args.register_gain is not None or args.features_out or args.state_out:
                raise ValueError('Publication options require --bootstrap-state')
            report = run_walkforward_backtest(args.repo_root)
        if not args.include_folds:
            report.pop('folds')
        print(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=None if args.json else 2))
        return {q.ACTIVE: 0, q.INSUFFICIENT: 3, 'INELIGIBLE': 4, 'EXPIRED': 5}[report['gate']]
    except (ValueError, RuntimeError, OSError, sqlite3.Error) as exc:
        print(json.dumps(dict(status='error', error=str(exc)), ensure_ascii=False))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
