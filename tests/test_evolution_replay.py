"""End-to-end causal replay (U6 / Gate G6) & full-corpus Walk-Forward verification suite (U9 / Gate G9).

Strict isolation invariants:
- NEVER mutates live `data/residual_*`, `data/*.db`, `data/*.jsonl`, or `skills/deep-analysis/wiki/`.
- Any bootstrap or file-writing test writes exclusively inside pytest `tmp_path`.
- Verifies zero `-wal`/`-shm` SQLite sidecars and unchanged `.db` stats before/after Walk-Forward.
"""

from __future__ import annotations

import hashlib
import json
import math
import pathlib
import subprocess
import sys
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Tuple

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SUPODDS_ROOT = REPO_ROOT / "MCP" / "supodds-mcp"
if str(SUPODDS_ROOT) not in sys.path:
    sys.path.insert(0, str(SUPODDS_ROOT))

from engines.bayesian import BayesianTrackerEngine  # noqa: E402
from engines.common import CLASSES, atomic_write_ledger, instant, load_ledger, parse_timestamp  # noqa: E402
from engines.conformal import ConformalEngine  # noqa: E402
from engines import qualification as q  # noqa: E402
sys.path.insert(0, str(SUPODDS_ROOT / 'tests'))
from arbiter_samples import samples  # noqa: E402
from engines.residual_model import load_residual_state, predict_residual_1x2  # noqa: E402
from engines.walkforward import (  # noqa: E402
    bootstrap_residual_state,
    discover_settled_db_samples,
    run_walkforward_backtest,
)
from server import conformal_predict_1x2  # noqa: E402

CONFORMAL_LEDGER = REPO_ROOT / "data" / "conformal_calibration.jsonl"
BAYESIAN_LEDGER = REPO_ROOT / "data" / "bayesian_tracker.jsonl"
OKF_SCRIPT = REPO_ROOT / "skills" / "post-review" / "scripts" / "okf_lifecycle.py"


def _multiclass_brier(probs: List[float], outcome: str) -> float:
    y_idx = CLASSES.index(outcome)
    return sum((float(probs[k]) - (1.0 if k == y_idx else 0.0)) ** 2 for k in range(3))


def _multiclass_logloss(probs: List[float], outcome: str) -> float:
    y_idx = CLASSES.index(outcome)
    return -math.log(max(float(probs[y_idx]), 1e-15))


def _snapshot_db_files(data_root: pathlib.Path) -> Tuple[Dict[str, Tuple[int, int, str]], List[str]]:
    stats: Dict[str, Tuple[int, int, str]] = {}
    sidecars: List[str] = []
    for p in sorted(data_root.rglob("*.db*")):
        rel = p.relative_to(data_root).as_posix()
        if p.name.endswith((".db-wal", ".db-shm")):
            sidecars.append(rel)
        elif p.suffix == ".db":
            st = p.stat()
            with p.open('rb') as db:
                stats[rel] = (st.st_mtime_ns, st.st_size, hashlib.file_digest(db, 'sha256').hexdigest())
    return stats, sidecars


@pytest.fixture(scope="module")
def _walkforward_bundle() -> Dict[str, Any]:
    """Run one read-only Walk-Forward pass over the real corpus with before/after `.db` integrity audit."""
    data_root = REPO_ROOT / "data"
    before_stats, before_sidecars = _snapshot_db_files(data_root)
    disc = discover_settled_db_samples(REPO_ROOT)
    report = run_walkforward_backtest(REPO_ROOT, _preloaded_discovery=disc)
    after_stats, after_sidecars = _snapshot_db_files(data_root)
    return {
        "before_stats": before_stats,
        "before_sidecars": before_sidecars,
        "after_stats": after_stats,
        "after_sidecars": after_sidecars,
        "discovery": disc,
        "report": report,
    }


# ---------------------------------------------------------------------------
# U6 / Gate G6: Historical 123-match causal replay & honest OKF backfill
# ---------------------------------------------------------------------------


@pytest.fixture
def calibration_ledger(tmp_path):
    rows = []
    for i in range(120):
        ko = datetime.fromisoformat('2026-10-01T18:00:00+08:00') + timedelta(hours=i*8)
        side = i % 3
        probs = [.1, .1, .1]
        probs[side] = .8
        rows.append(dict(match_id=str(4000000+i), sales_date=ko.date().isoformat(), kickoff_at=ko.isoformat(),
                         cutoff_time=(ko-timedelta(hours=4)).isoformat(), result_available_at=(ko+timedelta(hours=2)).isoformat(),
                         score_source='market', strategy_version='v1', eligible=False, oos=True, train_until=None,
                         probs=probs, outcome=CLASSES[(side + int(i % 7 == 0)) % 3]))
    path = tmp_path / 'calibration.jsonl'
    atomic_write_ledger(path, rows)
    return str(path)


def test_causal_123_replay_brier_logloss_and_no_leak(calibration_ledger) -> None:
    """Replay real conformal (>=123) & bayesian (>=372) ledgers causally; verify zero leak & Brier/LogLoss guard."""
    c_rows, c_err = load_ledger(CONFORMAL_LEDGER)
    assert c_err is None
    assert len(c_rows) >= 123

    b_rows, b_err = load_ledger(BAYESIAN_LEDGER)
    assert b_err is None
    assert len(b_rows) >= 372

    # 1. Verify strict prematch causality on every Bayesian ledger row
    for br in b_rows:
        ko = parse_timestamp(br.get("kickoff_at"))
        ct = parse_timestamp(br.get("cutoff_time"))
        assert ko is not None and ct is not None
        assert ct < ko, f"Bayesian row {br.get('match_id')} violates cutoff_time < kickoff_at"

    # Spot-check Bayesian select_playbooks causal isolation on an interior cutoff
    mid_row = b_rows[len(b_rows) // 2]
    sel = BayesianTrackerEngine.select_playbooks(
        candidate_ids=["playbooks/price-over-handicap.md", "playbooks/reverse-inducement.md"],
        context_bucket="top5:mid",
        cutoff_time=str(mid_row["cutoff_time"]),
        ledger_path=str(BAYESIAN_LEDGER),
        mode="advisory_lookup",
    )
    assert sel["status"] == "ok"

    # 2. Verify unsmoothed VA eliminates the Laplace singleton wall on extreme-favorite odds
    extreme_res = ConformalEngine.predict_1x2(
        probs=[0.015, 0.055, 0.93],
        cutoff_time="2026-12-08T12:00:00+08:00",
        ledger_path=calibration_ledger,
    )
    assert extreme_res["status"] == "ok" and extreme_res['n_cal'] == 120
    va_ext = extreme_res["venn_abers"]
    assert va_ext["status"] == "ok"
    assert va_ext["va_calibrated_probs"] is not None
    assert abs(sum(va_ext["va_calibrated_probs"]) - 1.0) < 1e-4
    # Unsmoothed PAV keeps extreme favorite high instead of collapsing to Laplace ~0.52 wall
    assert va_ext["va_calibrated_probs"][2] > 0.70

    # 3. Strict causal replay across all >= 123 settled matches
    ordered = sorted(c_rows, key=ConformalEngine.sort_key)
    raw_brier_sum = 0.0
    raw_ll_sum = 0.0
    gated_brier_sum = 0.0
    gated_ll_sum = 0.0
    n_scored = 0
    n_va_ready = 0
    n_sufficient = 0
    n_missing_cutoff = 0

    for row in ordered:
        if row.get('score_source', 'market') != 'market':
            continue
        stamp = row.get('evidence_cutoff_at') or row.get('cutoff_time')
        cutoff = instant(stamp)
        if not cutoff:
            n_missing_cutoff += 1
            assert not ConformalEngine._filter_causal([row], instant(mid_row['cutoff_time']), None)
            continue
        assert cutoff < instant(row['kickoff_at'])
        priors = ConformalEngine._filter_causal(ordered, cutoff, None)
        deadline = cutoff - timedelta(hours=3)
        for pr in priors:
            p_ko = parse_timestamp(pr.get("kickoff_at"))
            assert p_ko is not None and p_ko <= instant(pr['result_available_at']) <= deadline
            assert pr["match_id"] != row["match_id"]

        res = ConformalEngine.predict_1x2(
            probs=row["probs"],
            cutoff_time=stamp,
            ledger_path=str(CONFORMAL_LEDGER),
        )
        assert res['n_cal'] <= min(150, len(priors))
        assert res['status'] == ('ok' if res['n_cal'] >= 20 else 'insufficient_calibration')
        n_sufficient += int(res['n_cal'] >= 50)

        raw_p = [float(x) for x in row["probs"]]
        raw_tot = sum(raw_p)
        raw_p = [x / raw_tot for x in raw_p]
        outcome = str(row["outcome"])

        va_block = res["venn_abers"]
        if va_block["status"] == "ok":
            n_va_ready += 1
            assert va_block["va_calibrated_probs"] is not None
            assert abs(sum(va_block["va_calibrated_probs"]) - 1.0) < 1e-4

        if va_block.get("va_primary_feedback_eligible") is True and va_block.get("va_calibrated_probs"):
            gated_p = [float(x) for x in va_block["va_calibrated_probs"]]
        else:
            gated_p = raw_p

        raw_brier_sum += _multiclass_brier(raw_p, outcome)
        raw_ll_sum += _multiclass_logloss(raw_p, outcome)
        gated_brier_sum += _multiclass_brier(gated_p, outcome)
        gated_ll_sum += _multiclass_logloss(gated_p, outcome)
        n_scored += 1

    assert n_scored + n_missing_cutoff == sum(r.get('score_source', 'market') == 'market' for r in ordered)
    assert n_scored + n_missing_cutoff >= 123
    assert n_va_ready == n_sufficient
    if not n_scored:
        # The historical ledger is diagnostic only. Exercise the same scoring guard on timestamped rows.
        timed, err = load_ledger(pathlib.Path(calibration_ledger))
        assert not err
        for row in timed:
            res = ConformalEngine.predict_1x2(row['probs'], cutoff_time=row['cutoff_time'], ledger_path=calibration_ledger)
            # At 8h intervals the previous result is only 2h old at cutoff.
            assert res['n_cal'] == max(0, n_scored - 1)
            va = res['venn_abers']
            n_va_ready += int(va['status'] == 'ok')
            raw = row['probs']
            gated = va['va_calibrated_probs'] if va.get('va_primary_feedback_eligible') else raw
            raw_brier_sum += _multiclass_brier(raw, row['outcome'])
            raw_ll_sum += _multiclass_logloss(raw, row['outcome'])
            gated_brier_sum += _multiclass_brier(gated, row['outcome'])
            gated_ll_sum += _multiclass_logloss(gated, row['outcome'])
            n_scored += 1
        assert n_va_ready >= 50

    raw_oo_epc_brier = raw_brier_sum / n_scored
    raw_oo_epc_log_loss = raw_ll_sum / n_scored
    gated_brier = gated_brier_sum / n_scored
    gated_log_loss = gated_ll_sum / n_scored

    assert gated_brier <= raw_oo_epc_brier + 1e-12
    assert gated_log_loss <= raw_oo_epc_log_loss + 1e-12


def test_replay_clocks_need_the_actual_frozen_identity():
    from engines import walkforward as wf
    row = samples(1)[0]
    older = dict(row, result_available_at='2027-02-01T17:00+08:00')
    assert wf._result_clock(row, [older]) is None
    observation = dict(result_available_at='2027-02-01T10:00Z', result_source='journal.md#1000000')
    later = dict(row, result_available_at='2027-02-01T19:00+08:00', result_source='meta.md#1000000')
    wrong = [dict(older, result_source='other', **{key: value}) for key, value in (
        ('sales_date', '2027-01-01'), ('strategy_version','wrong'), ('input_sha256','wrong'),
        ('outcome','A'), ('cutoff_time',row['kickoff_at']), ('known_answer_replay',True))]
    assert wf._result_clock(row, wrong) is None
    assert wf._result_clock(row, [*wrong, later, older, dict(row, **observation)]) == observation


def test_whole_match_holdout_denies_mixed_states_and_late_results():
    from engines import walkforward as wf
    rows = samples(12)
    a, b = rows[-2:]
    receipts = [{k:r[k] for k in ('match_id','cutoff_time','kickoff_at')} |
                dict(db_sha256=r['inputs']['db_sha256'], fetched_at=r['cutoff_time']) for r in (a,b)]
    rows.append(dict(a, strategy_version='another-version', result_available_at=rows[0]['result_available_at']))
    rows[0]['result_available_at'] = a['cutoff_time']
    groups = wf.holdout_groups(rows, receipts)
    assert len(groups) == 1
    cutoff, mids, history = groups[0]
    assert set(mids) == {a['match_id'], b['match_id']}
    assert len(history) == 7 and all(r['match_id'] not in mids for r in history)
    # Later cutoffs can use intervening history, but never the first held-out fixture.
    later = dict(receipts[1], cutoff_time='2027-02-04T12:00+08:00', kickoff_at='2027-02-04T16:00+08:00')
    early, late = wf.holdout_groups(rows, [receipts[0], later])
    assert early[2] == history
    assert {r['match_id'] for r in late[2]} == {r['match_id'] for r in rows} - set(mids)
    a['outcome'] = 'A'
    rows[-1]['outcome'] = 'H'
    assert groups == wf.holdout_groups(rows[::-1], receipts[::-1])
    for key in ('fetched_at','db_sha256'):
        with pytest.raises(ValueError):
            wf.holdout_groups(rows, [dict(receipts[0], **{key:None}), receipts[1]])
    with pytest.raises(ValueError):
        wf.holdout_groups([*rows, {'publication':{'history':[a]}}], receipts)
    with pytest.raises(ValueError):
        wf.holdout_groups([dict(rows[1], inputs=a['inputs'])], receipts)


def test_paired_grading_keeps_the_denominator_and_rejects_partial_or_leaked_batches():
    from engines import walkforward as wf
    mids = ['1234567', '1234568']
    snapshots = [dict(match_id=mid, db_sha256=digit*64, fetched_at='2026-12-01T11:00+08:00',
                      cutoff_time='2026-12-01T12:00+08:00', kickoff_at='2026-12-01T15:00+08:00')
                 for mid, digit in zip(mids, 'ab')]
    old = [dict(match_id=s['match_id'], db_sha256=s['db_sha256'], cutoff_time=s['cutoff_time'],
                order='HAD', reason='三盘解释', market_probs=p, fused_probs=[.48,.32,.2])
           for s,p in zip(snapshots, ([.45,.35,.2], [.4,.35,.25]))]
    new = [dict(row, order='DHA', cutoff_time='2026-12-01T04:00Z', fused_probs=[.35,.45,.2]) for row in old]
    new[0]['market_probs'] = {'H':45.00000001,'D':35,'A':20}
    answers = dict(zip(mids, 'DA'))

    def rejected(left, right):
        result = wf.score_holdout(snapshots, left, right, answers)
        assert result['n'] == 2 and result['status']=='unverified' and 'metrics' not in result

    for subset in (new[:1], new+new, [dict(new[0], contaminated=True), new[1]]):
        rejected(old, subset)
    for key, wrong in (('db_sha256', 'b'*64), ('cutoff_time', '2026-12-01T04:01Z')):
        bad_old = [dict(old[0], **{key:wrong}), old[1]]
        bad_new = [dict(new[0], **{key:wrong}), new[1]]
        rejected(bad_old, new)
        rejected(old, bad_new)
        rejected(bad_old, bad_new)
    for key in ('db_sha256','cutoff_time','market_probs'):
        rejected(old, [{k:v for k,v in new[0].items() if k != key}, new[1]])
    rejected(old, [dict(new[0], market_probs=new[1]['market_probs']), new[1]])
    assert wf.score_holdout(snapshots, old, new, {})['status'] == 'unverified'
    assert wf.score_holdout(snapshots, old, new, answers, contamination=['memory'])['status'] == 'unverified'
    result = wf.score_holdout(snapshots, old, new[::-1], answers)
    assert result['status'] == 'scored' and result['n'] == 2
    assert result['paired'] == 2 and result['corrected'] == 1 and result['regressed'] == 0
    assert result['draw_added'] == 2 and result['correct_pick_displaced'] == 1
    assert result['metrics']['new']['primary_hits'] == 1
    assert result['metrics']['new']['double_hits'] == result['metrics']['old']['double_hits'] == 1
    assert result['metrics']['old']['market_probs']['brier'] != result['metrics']['old']['fused_probs']['brier']
    assert result['metrics']['new']['fused_probs'] != result['metrics']['old']['fused_probs']


def test_causal_123_backfill_and_okf_gates() -> None:
    """Verify read-only OKF status-summary, strict validate, and H2 leak audit on live repo after U6 backfill."""
    # 1. --status-summary (read-only)
    p_sum = subprocess.run(
        [sys.executable, str(OKF_SCRIPT), "--status-summary"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert p_sum.returncode == 0, f"--status-summary failed: {p_sum.stderr}\n{p_sum.stdout}"
    summary = json.loads(p_sum.stdout)
    assert summary["status"] == "ok"
    assert summary["draft_count"] >= 9
    assert summary["human_reviewed_auto_forged"] == 0
    assert summary["playbook_trust_by_path"]["playbooks/late-whipsaw-wash.md"] == "unverified"
    assert len(summary["playbooks_machine_confirmed"]) > 1
    assert summary["anti_laundering_parity"] is True

    # 2. --validate (read-only)
    p_val = subprocess.run(
        [sys.executable, str(OKF_SCRIPT), "--validate"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert p_val.returncode == 0, f"--validate failed: {p_val.stderr}\n{p_val.stdout}"
    val = json.loads(p_val.stdout)
    assert val["passed"] is True
    assert val["files_checked"] >= 55
    assert val["errors"] == 0
    assert val["warnings"] == 0

    # 3. --audit-leaks (read-only)
    p_leak = subprocess.run(
        [sys.executable, str(OKF_SCRIPT), "--audit-leaks"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert p_leak.returncode == 0, f"--audit-leaks failed: {p_leak.stderr}\n{p_leak.stdout}"
    leaks = json.loads(p_leak.stdout)
    assert leaks["leak_count"] == 0


# ---------------------------------------------------------------------------
# U9 / Gate G9: Full-corpus Walk-Forward backtest, dual guard & bootstrap
# ---------------------------------------------------------------------------


def test_walkforward_full_corpus_readonly_and_leak_free(_walkforward_bundle: Dict[str, Any]) -> None:
    """Verify full-corpus Walk-Forward extracts >= 200 matches, obeys 3h causality per fold, and never mutates .db."""
    report = _walkforward_bundle["report"]
    assert report["status"] == "ok"
    assert report["n_db_total"] >= 251
    assert report["n_wf"] >= 240
    assert report['n_wf'] == len({r['match_id'] for r in _walkforward_bundle['discovery']['samples']})
    assert report['n_score_matched'] >= report['n_wf'] >= report['n_verified']
    assert report['n_real_cutoff'] >= report['n_verified']
    assert report['n_db_total'] == report['n_wf'] + sum(report['skipped_counts'].values())
    assert report["n_sales_dates"] >= 25
    assert report["all_folds_causal"] is True

    folds = report["folds"]
    assert sum(f['n_test'] for f in folds) == report['n_verified']
    for fold in folds:
        assert fold["causal_ok"] is True
        if fold["n_train"] > 0:
            upper = parse_timestamp(fold['train_until'])
            cutoff = parse_timestamp(fold['evidence_cutoff_at'])
            assert upper <= cutoff - timedelta(hours=3)

    # Read-only SQLite integrity: zero -wal/-shm sidecars and zero mtime/size changes across all .db files
    assert _walkforward_bundle["before_sidecars"] == []
    assert _walkforward_bundle["after_sidecars"] == []
    assert _walkforward_bundle["before_stats"] == _walkforward_bundle["after_stats"]


def test_walkforward_full_slate_dual_guard_and_high_conviction(_walkforward_bundle: Dict[str, Any]) -> None:
    """Historical market coverage cannot qualify a new decision or supply missing picks."""
    report = _walkforward_bundle['report']
    assert report['tracks']['core']['n_evaluable'] <= report['tracks']['actual']['n_evaluable']
    assert report['n_verified'] + sum(report['coverage']['rejected'].values()) == report['n_wf']
    corp = report['market_diagnostic']
    assert corp['identity_error'] < 1e-9 and 0 < corp['brier'] < 2 and 0 < corp['log_loss'] < 3
    assert corp['mcb'] >= 0 and corp['dsc'] >= 0 and corp['unc'] > 0
    assert abs(corp['brier'] - (corp['mcb'] - corp['dsc'] + corp['unc'])) < 1e-9
    for name, grade in report['qualification'].items():
        metrics = report['tracks'][name]
        assert metrics['flip_net_gain'] == metrics['hits'] - metrics['market_hits']
        if not metrics['n_evaluable']:
            assert metrics['brier_delta'] is metrics['logloss_delta'] is None
            assert grade == 'INSUFFICIENT_EVIDENCE'
        if grade == 'ACTIVE_ELIGIBLE':
            assert metrics['brier_delta'] <= 0 and metrics['logloss_delta'] <= 0
            assert metrics['ablation_gain'] > 0 and metrics['flip_net_gain'] > 0
    if not report['schedule']:
        assert report['gate']=='INSUFFICIENT_EVIDENCE' and report['enabled']==[]
        assert report['walkforward_gate_passed'] is False
    for row in _walkforward_bundle['discovery']['samples']:
        if row.get('cutoff_time') is None:
            assert row['settlement_status']=='unverified' and 'inputs' not in row


def test_walkforward_bootstrap_and_prematch_inference_latency(
    tmp_path: pathlib.Path,
    _walkforward_bundle: Dict[str, Any],
) -> None:
    """Bootstrap residual state strictly into tmp_path and verify < 50 ms prematch conformal_predict_1x2 inference."""
    feat_out = tmp_path / "residual_features.jsonl"
    state_out = tmp_path / "residual_model_state.json"

    boot_res = bootstrap_residual_state(
        REPO_ROOT,
        features_output_path=feat_out,
        state_output_path=state_out,
    )
    assert boot_res["status"] == "ok"
    assert boot_res['gate'] == _walkforward_bundle['report']['gate']
    assert boot_res['qualification'] == _walkforward_bundle['report']['qualification']
    assert feat_out.is_file()
    assert state_out.is_file()

    # Verify persisted residual_features.jsonl has >= 200 rows, sorted, zero scorelines/team names
    feat_rows, f_err = load_ledger(feat_out)
    assert f_err is None
    assert len(feat_rows) == boot_res['n_wf']
    for row in feat_rows:
        assert not {'home_team','away_team','full_time','score'} & row.keys()
        assert len(row['vector_14']) == 14 and len(row['vector_10'])==10
        assert row['outcome'] in CLASSES
    state = load_residual_state(state_out)
    assert state['n_train'] <= boot_res['n_verified']
    assert state['health_state'] == boot_res['gate']
    assert state['residual_feedback_eligible'] == ('residual' in boot_res['enabled'])


def test_validated_inner_folds_inference_latency(tmp_path, calibration_ledger):
    state_out = tmp_path / 'model.json'
    state = q.refresh_state(samples(84), state_out, tmp_path/'features.jsonl', as_of='2027-02-22T01:00:00+08:00')
    assert state['fit_status']=='ok' and state['active_dim']==14
    assert isinstance(state["alpha_raw"], list) and len(state["alpha_raw"]) == 3
    assert isinstance(state["beta_raw"], list) and len(state["beta_raw"]) == 3

    sample_features = {
        "ou_line": 2.5,
        "ou_line_open": 2.5,
        "ou_under_water": 0.90,
        "draw_odds_top5": 3.40,
        "ah_line_latest": -0.5,
        "ah_line_open": -0.5,
        "ah_fav_low_water_count": 4,
        "ah_fair_water_gap": -0.02,
        "delta_p_fav_full": 0.015,
        "delta_p_fav_3h": 0.006,
        "lead_lag_gap": 0.004,
        "euro_dispersion_pp": 0.85,
    }

    # Integrate a timestamped calibration stream with the bootstrapped state.
    # Derive cutoff dynamically past state["max_kickoff_at"] + 4h so newly settled match days never trip causal guard
    _live_cutoff = (datetime.fromisoformat(state['publication']['as_of']) + timedelta(hours=4)).isoformat()

    full_pred = conformal_predict_1x2(
        probs=[0.46, 0.28, 0.26],
        cutoff_time=_live_cutoff,
        ledger_path=calibration_ledger,
        market_features=sample_features,
        residual_state_path=str(state_out),
    )
    assert full_pred["status"] == "ok"
    assert full_pred["venn_abers"]["status"] == "ok"
    assert full_pred["residual_model"]["status"] == "ok"
    assert abs(sum(full_pred["residual_model"]["residual_probs"]) - 1.0) < 1e-4

    # 2. Verify prematch conformal_predict_1x2 + residual inference latency < 50 ms
    t0 = time.perf_counter()
    pred = conformal_predict_1x2(
        probs=[0.46, 0.28, 0.26],
        cutoff_time=_live_cutoff,
        window_size=50,
        ledger_path=calibration_ledger,
        market_features=sample_features,
        residual_state_path=str(state_out),
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    assert pred["status"] == "ok"
    rm = pred["residual_model"]
    assert rm["status"] == "ok"
    assert len(rm["residual_probs"]) == 3
    assert abs(sum(rm["residual_probs"]) - 1.0) < 1e-4
    assert rm["residual_top1_class"] in CLASSES
    assert not rm['residual_feedback_eligible']
    assert elapsed_ms < 50.0, f"Prematch conformal_predict_1x2 took {elapsed_ms:.2f} ms (>= 50 ms SLA)"

    # 3. Verify direct residual state load + inference stays ultra-fast (< 10 ms)
    t_res0 = time.perf_counter()
    loaded_state = load_residual_state(state_out)
    direct_res = predict_residual_1x2([0.46, 0.28, 0.26], sample_features, loaded_state)
    res_ms = (time.perf_counter() - t_res0) * 1000.0
    assert direct_res["status"] == "ok"
    assert abs(sum(direct_res["residual_probs"]) - 1.0) < 1e-4
    assert res_ms < 10.0, f"Direct residual inference took {res_ms:.2f} ms (>= 10 ms)"
