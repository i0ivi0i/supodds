"""Tests for sports-math v1.4.0 modularization, adversarial hardening, and contextual Bayesian exploration."""

from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

_SERVER_PATH = pathlib.Path(__file__).resolve().parents[1] / "server.py"
_SPEC = importlib.util.spec_from_file_location("sports_math_server", _SERVER_PATH)
assert _SPEC and _SPEC.loader
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)


class TestContextualBayesianExploration(unittest.TestCase):
    def test_history_diagnostics_separates_clocks_sources_versions_and_entities(self):
        from arbiter_samples import samples
        from engines import sync
        cutoff = '2027-02-01T23:00+08:00'
        base = dict(match_id='1',sales_date='2027-02-01',cutoff_time='2027-02-01T12:00+08:00',
                    kickoff_at='2027-02-01T16:00+08:00',result_available_at='2027-02-01T18:00+08:00',
                    probs=[.5,.3,.2],outcome='H',score_source='market',strategy_version='v2',
                    oos=True,eligible=False,train_until=None)
        conformal = [base,dict(base),dict(base,match_id='2',result_available_at=None),
            dict(base,match_id='3',result_available_at='2027-02-02T00:00+08:00'),
            dict(base,match_id='4',result_available_at='2027-02-01T21:00+08:00'),
            dict(base,match_id='5',oos=False),dict(base,match_id='6',strategy_version='v1'),
            dict(base,match_id='7',score_source='residual',train_until='2027-02-01T08:00+08:00')]
        bayes = dict(base,entity_id='playbooks/alpha.md',entity_type='playbook',direction='主胜',
                     hit=1,p_baseline=.5,applicable=True,falsified=False,settlement_status='verified')
        residual = samples(1)
        report = sync.history_diagnostics(conformal,
            [bayes,dict(bayes,match_id='2',applicable=False),dict(bayes,match_id='3',result_available_at=None)],
            residual,cutoff)
        cf = report['conformal']
        self.assertEqual((cf['raw_rows'],cf['unique_matches'],cf['causal_rows'],cf['usable_rows']),(8,7,5,3))
        self.assertEqual(cf['excluded'],dict(MISSING_RESULT_CLOCK=1,RESULT_NOT_YET_AVAILABLE=1,
                                           RESULT_EMBARGO=1,INVALID_OOS_SCORE=1,DUPLICATE_KEY=1))
        self.assertEqual([(s['score_source'],s['strategy_version'],s['usable_rows']) for s in cf['streams']],
                         [('market','v1',1),('market','v2',1),('residual','v2',1)])
        b = report['bayesian']
        self.assertEqual(b['usable_rows'],1)
        self.assertEqual(b['excluded'],dict(INAPPLICABLE=1,MISSING_RESULT_CLOCK=1))
        self.assertEqual(b['entities'],{'playbooks/alpha.md':1})
        self.assertEqual(report['residual']['usable_rows'],1)
        self.assertNotIn('authorized',cf)  # Historical samples are not a policy grant.

    def test_inapplicable_and_falsified_history_do_not_enter_contextual_sampling(self):
        with tempfile.TemporaryDirectory() as td:
            path = pathlib.Path(td)/'history.jsonl'
            rows = self._make_ctx_obs('playbooks/alpha.md',[1,1,0],context_bucket='top5:mid')
            rows[1]['applicable'] = False
            rows[2]['falsified'] = True
            _MOD.bayesian_record_outcomes(rows,ledger_path=str(path))
            kwargs = dict(candidate_ids=['playbooks/alpha.md','playbooks/beta.md','playbooks/gamma.md'],
                context_bucket='top5:mid',cutoff_time='2026-12-01T12:00+08:00',ledger_path=str(path),
                mode='contextual_ts',confidence='LOW',high_conviction_eligible=False,seed_key='synthetic')
            first = _MOD.bayesian_select_playbooks(**kwargs)
            self.assertEqual(first['causal_rows'],1)
            alpha = next(c for c in first['candidates'] if c['entity_id']=='playbooks/alpha.md')
            self.assertEqual((alpha['n_global'],alpha['n_context']),(1,1))
            self.assertEqual(first,_MOD.bayesian_select_playbooks(**kwargs))

    @staticmethod
    def _make_ctx_obs(
        entity_id: str,
        hits: list[int],
        p_baseline: float = 0.50,
        start_id: int = 3900000,
        start_dt: datetime | None = None,
        league: str = "英超",
        league_tier: str = "五大联赛",
        ah_tier_and_refund: str = "中盘(-0.75) ; half_refund",
        context_bucket: str | None = None,
        observation_role: str = "primary",
        known_answer_replay: bool = False,
        cutoff_before_ko_hours: int = 3,
    ) -> list[dict]:
        base = start_dt or datetime(2026, 10, 1, 18, 0, tzinfo=timezone(timedelta(hours=8)))
        recs = []
        for i, hit in enumerate(hits):
            ko = base + timedelta(days=i)
            rec = {
                "match_id": str(start_id + i),
                "sales_date": ko.strftime("%Y-%m-%d"),
                "kickoff_at": ko.isoformat(),
                "result_available_at": (ko + timedelta(hours=2)).isoformat(),
                "cutoff_time": (ko - timedelta(hours=cutoff_before_ko_hours)).isoformat(),
                "entity_id": entity_id,
                "p_baseline": p_baseline,
                "hit": hit,
                "observation_role": observation_role,
                "known_answer_replay": known_answer_replay,
            }
            if context_bucket is not None:
                rec["context_bucket"] = context_bucket
            else:
                rec["league"] = league
                rec["league_tier"] = league_tier
                rec["ah_tier_and_refund"] = ah_tier_and_refund
            recs.append(rec)
        return recs

    def test_bma_healthy_only_centered_with_frozen_inner_window(self) -> None:
        from engines import BayesianTrackerEngine as engine
        cutoff = "2026-12-01T12:00:00+08:00"
        trees = [dict(entity_id=f"playbooks/{name}.md", direction="D", applicable=True,
                      falsified=False, evidence_ref=name, version="v1", context_bucket="top5:mid")
                 for name in ("alpha", "beta", "watch", "alert", "unseen")]
        rows = []
        for tree, hits in zip(trees, ([1] * 8 + [0, 1], [1] * 5, [0] * 6, [0] * 14)):
            rows.extend(dict(row, direction="平", strategy_version="s1", playbook_version="v1")
                        for row in self._make_ctx_obs(tree["entity_id"], hits, p_baseline=0.5,
                                                      context_bucket="top5:mid"))
        candidate = engine.bma_candidate(trees, rows, cutoff, "s1")
        self.assertTrue(candidate["available"])
        shifts = candidate["bma_log_odds_shift"]
        self.assertAlmostEqual(sum(shifts), 0)
        self.assertGreater(shifts[1], 0)
        self.assertLessEqual(max(map(abs, shifts)), candidate["frozen_params"]["max_abs_shift"])
        for diag in candidate["diagnostics"][:2]:
            n_eff = diag["n_eff"]
            self.assertAlmostEqual(diag["weight"], n_eff / (n_eff + candidate["frozen_params"]["m_shrink"]))
        self.assertEqual([d["reason"] for d in candidate["diagnostics"][2:]],
                         ["DRIFT_WATCH", "DRIFT_ALERT", "NO_HISTORY"])
        blocked = trees[2:] + [dict(trees[0], falsified=True), dict(trees[1], direction="主不败"),
                               dict(trees[0], applicable=False), dict(trees[1], version="v2"),
                               dict(trees[1], entity_id="engine:residual")]
        denied = engine.bma_candidate(blocked, rows, cutoff, "s1")
        self.assertEqual(denied["bma_log_odds_shift"], [0., 0., 0.])
        self.assertFalse(denied["available"])
        self.assertEqual(denied["reason_counts"]["FALSIFIED"], 1)
        self.assertFalse(engine.bma_candidate(trees, rows, cutoff, "s2")["available"])
        self.assertFalse(engine.bma_candidate(trees, [dict(r, direction="主不败") for r in rows], cutoff, "s1")["available"])
        self.assertFalse(engine.bma_candidate(trees, [], cutoff, "s1")["available"])
        shared = engine.bma_candidate([trees[0], dict(trees[1], evidence_ref="alpha")], rows, cutoff, "s1")
        self.assertEqual(sum(d["weight"] > 0 for d in shared["diagnostics"]), 1)
        late = [dict(r, result_available_at="2026-12-01T09:00:00.000001+08:00", hit=1 - r["hit"]) for r in rows]
        self.assertEqual(candidate, engine.bma_candidate(trees, late + rows[::-1], cutoff, "s1"))
        stale = [dict(r, playbook_version="obsolete", match_id="old-" + r["match_id"], hit=0) for r in rows]
        self.assertEqual(candidate, engine.bma_candidate(trees, [*rows, *stale], cutoff, "s1"))
        invalid = [None, {}, dict(rows[0], p_baseline=float("nan")), dict(rows[0], hit="1")]
        self.assertFalse(engine.bma_candidate(trees, invalid, cutoff, "s1")["available"])
        self.assertFalse(engine.bma_candidate([dict(trees[0], evidence_ref={})], rows, cutoff, "s1")["available"])

    def test_bma_soft_downweights_drifted_playbook_with_positive_local_edge(self) -> None:
        from engines import BayesianTrackerEngine as engine
        cutoff = "2026-12-01T12:00:00+08:00"
        trees = [
            dict(entity_id="playbooks/alpha.md", direction="D", applicable=True,
                 falsified=False, evidence_ref="alpha", version="v1", context_bucket="top5:mid"),
            dict(entity_id="playbooks/local-star.md", direction="D", applicable=True,
                 falsified=False, evidence_ref="local", version="v1", context_bucket="top5:mid"),
        ]
        # alpha is HEALTHY; local-star drifted globally in other_domestic:deep but has strong positive edge in top5:mid
        rows = [dict(r, direction="平", strategy_version="s1", playbook_version="v1")
                for r in self._make_ctx_obs("playbooks/alpha.md", [1] * 8 + [0, 1], p_baseline=0.5, context_bucket="top5:mid")]
        rows += [dict(r, direction="平", strategy_version="s1", playbook_version="v1")
                 for r in self._make_ctx_obs("playbooks/local-star.md", [1] * 8, p_baseline=0.45, start_id=3991000, context_bucket="top5:mid")]
        rows += [dict(r, direction="平", strategy_version="s1", playbook_version="v1")
                 for r in self._make_ctx_obs("playbooks/local-star.md", [0] * 10, p_baseline=0.70, start_id=3992000, start_dt=datetime(2026, 11, 15, 20, 0, tzinfo=timezone(timedelta(hours=8))), context_bucket="other_domestic:deep")]
        cand = engine.bma_candidate(trees, rows, cutoff, "s1")
        self.assertTrue(cand["available"])
        d_local = cand["diagnostics"][1]
        self.assertEqual(d_local["reason"], "DRIFT_ALERT_SOFT")
        self.assertGreater(d_local["weight"], 0.0)
        self.assertLess(d_local["drift_weight"], 0.25)
        self.assertLess(d_local["weight"], cand["diagnostics"][0]["weight"])

    def test_bma_embargo_requires_result_clock(self) -> None:
        from engines import BayesianTrackerEngine as engine
        cutoff = datetime.fromisoformat("2026-12-01T12:00:00+08:00")
        valid = self._make_ctx_obs("playbooks/alpha.md", [1])[0]
        valid["result_available_at"] = (cutoff - timedelta(hours=3)).isoformat()
        invalid = [dict(valid, result_available_at=t) for t in
                   (None, "", "2026-12-01", "2026-12-01T09:00:00.000001+08:00", valid["cutoff_time"])]
        invalid.extend([dict(valid, known_answer_replay=True), dict(valid, cutoff_time=valid["kickoff_at"])])
        self.assertEqual(engine._filter_causal_rows(invalid + [valid], cutoff), [valid])

    def test_bma_ts_is_explicitly_low_and_noncore(self) -> None:
        from engines import BayesianTrackerEngine as engine
        with tempfile.TemporaryDirectory() as td:
            args = dict(candidate_ids=["playbooks/a.md", "playbooks/b.md", "engine:residual", "portfolio:1x2_primary"],
                        cutoff_time="2026-12-01T12:00:00+08:00", ledger_path=str(pathlib.Path(td) / "bayes.jsonl"),
                        context_bucket="top5:mid", mode="contextual_ts", seed_key="one")
            for confidence, core in ((None, None), ("HIGH", False), ("LOW", True), ("LOW", None), ("MID", False)):
                result = engine.select_playbooks(**args, confidence=confidence, high_conviction_eligible=core)
                self.assertFalse(result["exploration_triggered"])
                self.assertEqual(result["exploration_candidates"], [])
            result = engine.select_playbooks(**args, confidence="LOW", high_conviction_eligible=False)
            self.assertTrue(result["exploration_triggered"])
            self.assertEqual(result["exploration_candidates"], ["playbooks/b.md"])
            self.assertEqual(set(result["sampled_scores"]), set(result["exploration_candidates"]))

    def test_bma_engine_ledger_whitelist_no_phantom_hit(self) -> None:
        from engines import BayesianTrackerEngine as engine
        with tempfile.TemporaryDirectory() as td:
            path = str(pathlib.Path(td) / "bayes.jsonl")
            row = dict(self._make_ctx_obs("engine:residual", [1])[0], entity_type="engine", direction=None,
                       hit=None, p_baseline=None, strategy_version="s1", candidate_top1=None, available=False,
                       authorized=False, contributed=False, changed_primary=False, blocked=True, without_primary="H")
            invalid = [dict(row, entity_id="portfolio:bogus"), dict(row, entity_id="engine:residual#other"),
                       dict(row, entity_type="playbook"), dict(row, hit=1)]
            result = engine.record_outcomes(invalid + [row], ledger_path=path)
            self.assertEqual(result["added_count"], 1)
            self.assertEqual(result["engine_telemetry"]["written"], 1)
            duplicate = engine.record_outcomes([dict(row, result_available_at=row["kickoff_at"])], ledger_path=path)
            self.assertEqual(duplicate["engine_telemetry"]["deduplicated"], 1)
            contradictory = [dict(row, available=True), dict(row, changed_primary=True), dict(row, blocked=False)]
            conflict = engine.record_outcomes(contradictory, ledger_path=path)
            self.assertEqual(conflict["engine_telemetry"], {"expected": 3, "written": 0, "deduplicated": 0,
                "rejected": 3, "rejection_reasons": {"INCONSISTENT_ENGINE_FLAGS": 2, "ENGINE_OBSERVATION_CONFLICT": 1}})
            rows, err = engine.load_ledger(pathlib.Path(path))
            self.assertIsNone(err)
            for key in ("strategy_version", "result_available_at", "candidate_top1", "hit", "direction", "p_baseline", "blocked"):
                self.assertEqual(rows[0][key], row[key])
            self.assertTrue(engine.verify_ledger_file(path, min_rows=1)[0])
            report = engine.health_report(ledger_path=path, entity_type="engine", include_contexts=True)
            self.assertEqual(report["entities"][0]["n_obs"], 0)
            self.assertEqual(report["entities"][0]["contexts"], {})
            newer_entity = dict(row, entity_id="engine:va_mondrian", result_available_at=row["kickoff_at"])
            self.assertEqual(engine.record_outcomes([newer_entity], ledger_path=path)["added_count"], 1)
            self.assertEqual(engine.load_ledger(pathlib.Path(path))[0][1]["result_available_at"], row["result_available_at"])
            rejected = engine.record_outcomes([dict(row, entity_id="engine:unknown")], ledger_path=path)
            self.assertEqual(rejected["engine_telemetry"], {"expected": 1, "written": 0, "deduplicated": 0,
                "rejected": 1, "rejection_reasons": {"INVALID_ENTITY_ID": 1}})

    def test_bma_card_rebuild_preserves_receipt_and_result_clock(self) -> None:
        from unittest.mock import patch
        from engines import BayesianTrackerEngine as engine
        from arbiter_samples import request
        from engines.arbiter import decide
        ko = datetime.fromisoformat("2026-11-15T20:00:00+08:00")
        cutoff = ko - timedelta(hours=2)
        available = (ko + timedelta(hours=2)).isoformat()
        x = request(mid="3980012", kickoff=ko.isoformat(), cutoff=cutoff.isoformat())
        tree = dict(entity_id="playbooks/alpha.md", direction="D", version="v1", applicable=True,
                    falsified=False, context_bucket="top5:even_shallow", evidence_ref="3980012/ou/7",
                    as_of=cutoff.isoformat(), not_check="未观察到反向变动")
        x["playbooks"] = [tree]
        candidate = {"residual": {"available": True, "shift": [-0.2, 0.2, 0.]}}
        receipt = decide(x, candidate, {}, purpose="production")
        self.assertTrue(receipt["high_conviction_eligible"], receipt)
        decision = dict(primary="胜", secondary="平", primary_arbiter=receipt, arbiter_call_id="sample",
                        tri_goals={"market_baseline_prob": 0.55})
        identity = dict(matchId=x["matchId"], kickoffTime=ko.isoformat())
        ms = dict(decision=decision, identity=identity,
                  data_ref=dict(db_sha256=x["db_sha256"], odds_cutoff=cutoff.isoformat(), research={"analysis_phase": "prematch"}),
                  primary_delivery=dict(call_id="sample", result_sha256=receipt["result_sha256"], primary="胜",
                                        secondary="平", published_at=cutoff.isoformat()))
        picks = {"total_goals": "1球 / 2球", "1x2_primary": "胜", "1x2_secondary": "平"}
        card = (x["matchId"], "2026-11-15", ko, cutoff, identity, decision, ms, [0.5, 0.3, 0.2], "H", picks, (1, 0))
        with tempfile.TemporaryDirectory() as td, patch("engines.bayesian.iter_settled_prematch_cards", return_value=[card]):
            path = pathlib.Path(td) / "bayes.jsonl"
            records = engine.records_for_card(*card, result_available_at=available)
            result = engine.record_outcomes(records, ledger_path=str(path))
            self.assertEqual(result["added_count"], 8, result)
            self.assertEqual(result["engine_telemetry"]["written"], 4)
            written, _ = engine.load_ledger(path)
            by_id = {r["entity_id"]: r for r in written}
            core = by_id["portfolio:high_conviction_primary"]
            self.assertEqual(core["hit"], 1)
            invalid = [dict(core, high_conviction_eligible=False), dict(core, flipped_from_market=True),
                       dict(core, settlement_status="legacy_unverified"), dict(core, direction="客胜"),
                       dict(core, entity_id="portfolio:sporttery_goals"),
                       dict(core, entity_id="portfolio:sporttery_goals", direction="1球 / 3球")]
            accepted, rejected, _ = engine._validate_records(invalid, [])
            self.assertEqual(accepted, [])
            self.assertEqual(len(rejected), len(invalid))
            self.assertEqual(by_id["portfolio:1x2_primary"]["p_baseline"], x["market_probs"][0])
            self.assertFalse(by_id["engine:residual"]["authorized"])
            self.assertFalse(by_id["engine:residual"]["contributed"])
            self.assertEqual(by_id["engine:residual"]["direction"], "D")
            self.assertEqual(by_id["engine:residual"]["hit"], 0)
            self.assertIsNone(by_id["engine:va_mondrian"]["hit"])
            self.assertEqual(by_id[tree["entity_id"]]["playbook_version"], "v1")
            self.assertEqual(engine.bootstrap_from_repo(td, str(path))[0], 8)
            self.assertEqual(engine.load_ledger(path)[0], written)
            ms["primary_delivery"]["result_sha256"] = "corrupt"
            self.assertEqual([r["entity_id"] for r in engine.records_for_card(*card)], ["portfolio:sporttery_goals"])

    def test_modular_exports_and_version(self) -> None:
        from engines import (
            BayesianTrackerEngine,
            ConformalEngine,
            OoEpcCalculator,
            PoissonEngine,
            TriMarketGoalEngine,
            evaluate_context,
            normalize_context_bucket,
            select_playbooks,
        )

        self.assertIs(_MOD.OoEpcCalculator, OoEpcCalculator)
        self.assertIs(_MOD.PoissonEngine, PoissonEngine)
        self.assertIs(_MOD.ConformalEngine, ConformalEngine)
        self.assertIs(_MOD.BayesianTrackerEngine, BayesianTrackerEngine)
        self.assertIs(_MOD.TriMarketGoalEngine, TriMarketGoalEngine)
        self.assertIs(_MOD.normalize_context_bucket, normalize_context_bucket)
        self.assertIs(_MOD.evaluate_context, evaluate_context)
        self.assertIs(_MOD.select_playbooks, select_playbooks)
        for sym in ("_is_truthy_flag", "_is_strict_finite_number", "_betacf", "regularized_incomplete_beta", "beta_ppf"):
            self.assertTrue(hasattr(_MOD, sym), f"Missing re-export {sym}")
        self.assertIn('version="1.6.0"', _SERVER_PATH.read_text(encoding="utf-8"))

    def test_normalize_context_bucket_multi_clause_and_adversarial_formats(self) -> None:
        norm = _MOD.normalize_context_bucket
        self.assertEqual(norm(league="英超", league_tier="五大联赛", ah_tier_and_refund="深盘(-1.5/2) ; half_refund"), "top5:deep")
        self.assertEqual(norm(league="欧罗巴", league_tier="洲际杯赛", ah_tier_and_refund="均势平手(0.0) ; full_refund"), "continental_cup:even_shallow")
        self.assertEqual(norm(league="欧国联", league_tier="国家队赛事", ah_tier_and_refund="中盘(-0.75) ; half_refund"), "national_team:mid")
        self.assertEqual(norm(league="荷乙", league_tier="次级联赛", ah_tier_and_refund="初盘 -0.5 -> 最新 0.0 (188Bet, 非原1.0)"), "other_domestic:even_shallow")
        self.assertEqual(norm(league="法甲", league_tier="五大联赛", ah_tier_and_refund="浅盘 -> 现主流中盘(-0.75) ; half_refund"), "top5:mid")
        self.assertEqual(norm(league="意甲", league_tier="五大联赛", ah_tier_and_refund="初盘深盘(-1.25) ; 终盘中盘(-1.0) ; full_refund"), "top5:mid")
        self.assertEqual(norm(league="日职", league_tier="", ah_tier_and_refund="0/0.5 (177/281) full_refund 非原1.5"), "other_domestic:even_shallow")
        self.assertEqual(norm(league="世预赛", league_tier="国家队赛事", ah_tier_and_refund="初主让0.75中深缓冲→主让0.25浅盘；half_refund；当前打平输半，非原0.75赢1球赢半"), "national_team:even_shallow")
        # Adversarial real-card cases caught by code review:
        self.assertEqual(norm(league="巴西甲", league_tier="次级联赛", ah_tier_and_refund="平手 ; full_refund"), "other_domestic:even_shallow")
        self.assertEqual(norm(league="巴西甲", league_tier="巴西顶级联赛（原四类枚举未覆盖，保留源联赛不误标次级）", ah_tier_and_refund="浅盘/主让平半 ; half_refund"), "other_domestic:even_shallow")
        self.assertEqual(norm(league="欧冠杯", league_tier="洲际杯赛", ah_tier_and_refund="深盘初盘(-1.5/-1.75)退至整球/四分盘(-1.0/-0.75) ; full_refund(6/7) | half_refund(42)"), "continental_cup:mid")
        self.assertEqual(norm(league="欧国联", league_tier="国家队赛事", ah_tier_and_refund="主让0.5，退档自0.5/1，半球无退本；让球结论观望"), "national_team:even_shallow")
        self.assertEqual(norm(league="欧国联", league_tier="国家队赛事", ah_tier_and_refund="半球浅盘/错盘；no_refund，马会半一为half_refund"), "national_team:even_shallow")
        self.assertEqual(norm(league="欧国联", league_tier="国家队赛事", ah_tier_and_refund="47/12初主让0.25 half_refund；1/3/8/42初主让0.5 no_refund；最新六家主让0.5 no_refund"), "national_team:even_shallow")
        self.assertEqual(norm(league="日联杯", league_tier="次级联赛", ah_tier_and_refund="浅盘/生死盘（主让-0.5主流6家，马会-0.25）; no_refund（马会48为half_refund）"), "other_domestic:even_shallow")
        self.assertEqual(norm(league="欧国联", league_tier="国家队赛事", ah_tier_and_refund="主让半球浅/中盘；no_refund；六家半球、马会半一"), "national_team:even_shallow")
        self.assertEqual(norm(league="西甲", league_tier="五大联赛", ah_tier_and_refund="中盘/客让半球 ; no_refund"), "top5:even_shallow")
        self.assertEqual(norm(league="欧国联", league_tier="国家队赛事", ah_tier_and_refund="浅盘(-0.25) 5/6家主高水 ; half_refund"), "national_team:even_shallow")
        self.assertEqual(norm(league="", league_tier="", ah_tier_and_refund=""), "unknown")

    def test_parse_timestamp_fractional_seconds_and_invalid_calendar(self) -> None:
        from engines.common import clean_str, parse_timestamp

        dt = parse_timestamp("2026-11-26T04:00:00.123456Z")
        self.assertIsNotNone(dt)
        assert dt is not None
        self.assertEqual(dt, datetime(2026, 11, 26, 4, 0, 0, 123456, tzinfo=timezone.utc))
        self.assertIsNone(parse_timestamp("2026-02-30T12:00:00Z"))
        self.assertEqual(clean_str(None), "")

    def test_ae1_single_shrinkage_logit_transfer_and_unknown_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes.jsonl"
            rows_global = self._make_ctx_obs(
                "playbooks/false-favorite-trap.md",
                [1] * 12 + [0] * 3,
                p_baseline=0.50,
                start_id=3910000,
                league="英超",
                league_tier="五大联赛",
                ah_tier_and_refund="深盘(-1.5) ; full_refund",
            )
            res = _MOD.bayesian_record_outcomes(rows_global, ledger_path=str(ledger))
            self.assertEqual(res["status"], "ok")

            loaded, err = _MOD.BayesianTrackerEngine.load_ledger(ledger)
            self.assertIsNone(err)
            ev_zero = _MOD.evaluate_context(loaded, "playbooks/false-favorite-trap.md", "national_team:mid")
            self.assertAlmostEqual(ev_zero["p_0c_anchor"], 0.50, places=6)
            self.assertAlmostEqual(ev_zero["prior_center"], 14.0 / 19.0, places=3)

            res2 = _MOD.bayesian_record_outcomes(
                self._make_ctx_obs(
                    "playbooks/false-favorite-trap.md",
                    [1],
                    p_baseline=0.40,
                    start_id=3910100,
                    league="欧罗巴",
                    league_tier="洲际杯赛",
                    ah_tier_and_refund="平手(0.0) ; full_refund",
                ),
                ledger_path=str(ledger),
            )
            self.assertEqual(res2["status"], "ok")
            loaded_ctx, _ = _MOD.BayesianTrackerEngine.load_ledger(ledger)
            ev_ctx = _MOD.evaluate_context(loaded_ctx, "playbooks/false-favorite-trap.md", "continental_cup:even_shallow")
            self.assertAlmostEqual(ev_ctx["p_0c_anchor"], 0.40, places=6)
            self.assertGreater(ev_ctx["prior_center"], 0.65)
            self.assertLess(ev_ctx["prior_center"], 0.75)

            # Verify "unknown" rows never pool into a fake 13th context bucket
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs(
                    "playbooks/false-favorite-trap.md",
                    [1, 1, 1],
                    p_baseline=0.50,
                    start_id=3910400,
                    league="",
                    league_tier="",
                    ah_tier_and_refund="",
                ),
                ledger_path=str(ledger),
            )
            loaded_unk, _ = _MOD.BayesianTrackerEngine.load_ledger(ledger)
            ev_unk = _MOD.evaluate_context(loaded_unk, "playbooks/false-favorite-trap.md", "unknown")
            self.assertEqual(ev_unk["n_obs"], 0)

    def test_ae2_bayes_ucb_residual_proves_drift_alert_exclusion(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes.jsonl"
            # Primary leader
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs("playbooks/tree-a.md", [1] * 12 + [0] * 3, p_baseline=0.50, start_id=3920000),
                ledger_path=str(ledger),
            )
            # Healthy challenger with LOWER ucb_excess than DRIFT_ALERT tree-c
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs("playbooks/tree-b.md", [1, 0] * 7 + [1], p_baseline=0.50, start_id=3920050),
                ledger_path=str(ledger),
            )
            # DRIFT_ALERT challenger: 25 wins then 10 losses -> higher ucb_excess than tree-b, MUST still be excluded!
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs("playbooks/tree-c.md", [1] * 25 + [0] * 10, p_baseline=0.50, start_id=3920100),
                ledger_path=str(ledger),
            )
            sel = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/tree-c.md", "playbooks/tree-b.md", "playbooks/tree-a.md", "H1"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="bayes_ucb",
            )
            self.assertEqual(sel["status"], "ok")
            by_id = {c["entity_id"]: c for c in sel["candidates"]}
            self.assertEqual(by_id["playbooks/tree-c.md"]["advisory_status_global"], "DRIFT_ALERT")
            self.assertEqual(by_id["playbooks/tree-b.md"]["advisory_status_global"], "HEALTHY")
            # Continuous e-process reliability r = 2 / (1 + cusum_drift_e) softly attenuates tree-c below healthy tree-b
            self.assertLess(by_id["playbooks/tree-c.md"]["drift_weight"], 0.25)
            self.assertLess(by_id["playbooks/tree-c.md"]["ucb_excess"], by_id["playbooks/tree-b.md"]["ucb_excess"])
            self.assertEqual(sel["primary_seat"], "playbooks/tree-a.md")
            self.assertFalse(sel["primary_soft_downweighted"])
            self.assertFalse(sel["residual_soft_downweighted"])
            # Draft H1 must NOT hijack residual_seat when healthy non-draft playbooks exist!
            self.assertEqual(sel["residual_seat"], "playbooks/tree-b.md")
            self.assertIn("H1", sel["shadow_candidates"])
            self.assertIn("playbooks/tree-c.md", sel["shadow_candidates"])
            self.assertTrue(sel["exploration_triggered"])

            # Without H1, healthy tree-b still wins residual_seat over soft-downweighted tree-c
            sel_no_h1 = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/tree-c.md", "playbooks/tree-b.md", "playbooks/tree-a.md"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="bayes_ucb",
            )
            self.assertEqual(sel_no_h1["residual_seat"], "playbooks/tree-b.md")
            self.assertEqual(sel_no_h1["shadow_candidates"], ["playbooks/tree-c.md"])

            # Without a healthy alternative, drifted challenger fills residual_seat with explicit soft-downweight flag (no starvation).
            sel_fallback = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/tree-a.md", "playbooks/tree-c.md"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="bayes_ucb",
            )
            self.assertEqual(sel_fallback["drift_policy"], "bayesian_soft_downweight")
            self.assertEqual(sel_fallback["residual_seat"], "playbooks/tree-c.md")
            self.assertTrue(sel_fallback["residual_soft_downweighted"])
            self.assertEqual(sel_fallback["shadow_candidates"], [])
            self.assertFalse(sel_fallback["exploration_triggered"])

    def test_ae3_seeded_contextual_ts_determinism_and_input_validation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes.jsonl"
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs("playbooks/tree-a.md", [1] * 10 + [0] * 5, p_baseline=0.50, start_id=3930000),
                ledger_path=str(ledger),
            )
            args1 = dict(
                candidate_ids=["playbooks/tree-a.md", "H1", "H2"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="contextual_ts", confidence="LOW", high_conviction_eligible=False,
            )
            s1 = _MOD.bayesian_select_playbooks(**args1)
            s2 = _MOD.bayesian_select_playbooks(**args1)
            s_perm = _MOD.bayesian_select_playbooks(
                candidate_ids=["H2", "H1", "playbooks/tree-a.md"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="contextual_ts", confidence="LOW", high_conviction_eligible=False,
            )
            self.assertEqual(s1["mode"], "contextual_ts")
            self.assertEqual(s1["residual_seat"], s2["residual_seat"])
            self.assertEqual(s1["sampled_scores"], s2["sampled_scores"])
            self.assertEqual(s1["seed_digest"], s2["seed_digest"])
            self.assertEqual(s1["seed_digest"], s_perm["seed_digest"])
            self.assertEqual(s1["sampled_scores"], s_perm["sampled_scores"])
            self.assertEqual(s1["shadow_candidates"], s_perm["shadow_candidates"])

            sk1 = _MOD.bayesian_select_playbooks(**args1, seed_key="match-3999999")
            sk2 = _MOD.bayesian_select_playbooks(**args1, seed_key="match-3999999")
            self.assertEqual(sk1["seed_digest"], sk2["seed_digest"])
            self.assertEqual(sk1["sampled_scores"], sk2["sampled_scores"])
            self.assertNotEqual(sk1["seed_digest"], s1["seed_digest"])
            self.assertNotEqual(sk1["sampled_scores"], s1["sampled_scores"])
            by_id_cts = {c["entity_id"]: c for c in sk1["candidates"]}
            self.assertNotEqual(by_id_cts["H1"]["sampled_excess"], by_id_cts["H1"]["ucb_excess"])

            # API validation sad paths
            err_ctx = _MOD.bayesian_select_playbooks(candidate_ids=["H1"], context_bucket="bad:bucket", cutoff_time="2026-12-01T12:00:00+08:00", ledger_path=str(ledger))
            self.assertEqual(err_ctx["error"]["error_code"], "INVALID_CONTEXT_BUCKET")
            err_str = _MOD.bayesian_select_playbooks(candidate_ids="playbooks/tree-a.md", context_bucket="top5:mid", cutoff_time="2026-12-01T12:00:00+08:00", ledger_path=str(ledger))  # type: ignore[arg-type]
            self.assertEqual(err_str["error"]["error_code"], "INVALID_CANDIDATE_IDS")
            err_nan = _MOD.bayesian_select_playbooks(candidate_ids=["H1"], context_bucket="top5:mid", cutoff_time="2026-12-01T12:00:00+08:00", ledger_path=str(ledger), ucb_quantile=float("nan"))
            self.assertEqual(err_nan["error"]["error_code"], "INVALID_HYPERPARAMETER")

            s_one = _MOD.bayesian_select_playbooks(candidate_ids=["H1"], context_bucket="top5:mid", cutoff_time="2026-12-01T12:00:00+08:00", ledger_path=str(ledger))
            self.assertEqual(s_one["primary_seat"], "H1")
            self.assertIsNone(s_one["residual_seat"])

    def test_ae4_causal_cutoff_role_counts_and_health_replay_filter(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes.jsonl"
            cutoff = "2026-11-26T01:35:28+08:00"
            rows = []
            rows.extend(
                self._make_ctx_obs(
                    "playbooks/valid-tree.md",
                    [1],
                    start_id=3940000,
                    start_dt=datetime(2026, 11, 25, 20, 0, tzinfo=timezone(timedelta(hours=8))),
                    context_bucket="TOP5:MID",
                    observation_role="shadow",
                )
            )
            rows.extend(
                self._make_ctx_obs(
                    "H3",
                    [1],
                    start_id=3940010,
                    start_dt=datetime(2026, 11, 25, 22, 0, tzinfo=timezone(timedelta(hours=8))),
                    observation_role="residual",
                )
            )
            rows.extend(
                self._make_ctx_obs(
                    "H4",
                    [1],
                    start_id=3940020,
                    start_dt=datetime(2026, 11, 26, 4, 0, tzinfo=timezone(timedelta(hours=8))),
                )
            )
            rec_res = _MOD.bayesian_record_outcomes(rows, ledger_path=str(ledger))
            self.assertEqual(rec_res["status"], "ok")
            self.assertEqual(rec_res["added_count"], 3)

            with ledger.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({
                    "match_id": "3940031", "sales_date": "2026-11-20",
                    "kickoff_at": "2026-11-20T20:00:00+08:00", "cutoff_time": "2026-11-20T17:00:00+08:00",
                    "entity_id": "H5", "entity_type": "draft", "p_baseline": 0.50, "hit": 1,
                    "context_bucket": "top5:mid", "observation_role": "primary", "known_answer_replay": True,
                }) + "\n")

            sel = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/valid-tree.md", "H3", "H4", "H5"],
                league="英超", league_tier="五大联赛", ah_tier_and_refund="中盘(-0.75) ; half_refund",
                cutoff_time=cutoff, ledger_path=str(ledger),
            )
            self.assertEqual(sel["causal_rows"], 1)
            by_id = {c["entity_id"]: c for c in sel["candidates"]}
            self.assertEqual(by_id["playbooks/valid-tree.md"]["n_global"], 1)
            self.assertEqual(by_id["H5"]["n_global"], 0)

            rep = _MOD.bayesian_health_report(ledger_path=str(ledger), context_bucket="top5:mid", include_contexts=True)
            self.assertEqual(rep["status"], "ok")
            self.assertEqual(rep["role_counts"], {"primary": 1, "residual": 1, "shadow": 1})
            eids = {e["entity_id"] for e in rep["entities"]}
            self.assertNotIn("H5", eids)
            ent = next(e for e in rep["entities"] if e["entity_id"] == "playbooks/valid-tree.md")
            self.assertIn("top5:mid", ent["contexts"])

            bad_rep = _MOD.bayesian_health_report(ledger_path=str(ledger), context_bucket="bogus:bucket")
            self.assertEqual(bad_rep["error"]["error_code"], "INVALID_CONTEXT_BUCKET")

    def test_bootstrap_from_repo_roundtrip_and_cli_flags(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day_dir = root / "data" / "2026-11-20"
            cards_dir = day_dir / "cards"
            cards_dir.mkdir(parents=True)
            (day_dir / "meta.md").write_text(
                "| 3950001 | 巴西甲 | full_time=2:1 ✅ |\n",
                encoding="utf-8",
            )
            card_yaml = (
                "announce:\n"
                "  memory_summary:\n"
                "    identity:\n"
                "      league: '巴西甲'\n"
                "      kickoffTime: '2026-11-20T20:00:00+08:00'\n"
                "    regime:\n"
                "      league_tier: '次级联赛'\n"
                "      ah_tier_and_refund: '平手 ; full_refund'\n"
                "    data_ref:\n"
                "      odds_cutoff: '2026-11-20T18:00:00+08:00'\n"
                "    decision:\n"
                "      primary: '胜'\n"
                "      probabilities: {home: 0.55, draw: 0.25, away: 0.20}\n"
                "    wiki_scan:\n"
                "      shadow_candidates:\n"
                "        - {page: 'playbooks/shadow-tree.md', direction: '客胜'}\n"
                "    wiki_hits:\n"
                "      - {role: 'primary', page: 'playbooks/main-tree.md', direction: '主胜'}\n"
                "      - {role: 'residual', page: 'H1', direction: '平'}\n"
            )
            (cards_dir / "3950001.yaml").write_text(card_yaml, encoding="utf-8")

            out_b = root / "data" / "bayesian_tracker.jsonl"
            proc = subprocess.run(
                [sys.executable, str(_SERVER_PATH), "--bootstrap-bayesian-ledger", "--repo-root", str(root), "--output", str(out_b)],
                capture_output=True, text=True, check=False, timeout=15,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("BAYES_LEDGER_OK 4 ", proc.stdout)

            ver = subprocess.run(
                [sys.executable, str(_SERVER_PATH), "--verify-bayesian-ledger", str(out_b), "--min-rows", "4"],
                capture_output=True, text=True, check=False, timeout=15,
            )
            self.assertEqual(ver.returncode, 0, ver.stdout)

            boot_rows = [json.loads(l) for l in out_b.read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertEqual({r["entity_id"]: r["observation_role"] for r in boot_rows}, {
                "portfolio:1x2_primary": "primary",
                "playbooks/main-tree.md": "primary",
                "H1": "residual",
                "playbooks/shadow-tree.md": "shadow",
            })
            self.assertTrue(all(r["context_bucket"] == "other_domestic:even_shallow" for r in boot_rows))

    def test_poisson_engine_and_batch_error_paths(self) -> None:
        poi = _MOD.poisson_dixon_coles(1.80, 0.90)
        self.assertEqual(len(poi["top_scores"]), 6)
        self.assertAlmostEqual(poi["expected_total_goals"], 2.7, places=2)
        err_batch = _MOD.devig_oo_epc_batch([{"cid": 177, "open": [0.95, 3.0, 3.0]}])
        self.assertEqual(err_batch["status"], "error")
        self.assertEqual(len(err_batch["errors"]), 1)

    def test_stdio_mcp_bayesian_select_playbooks_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            b_ledger = pathlib.Path(td) / "bayesian.jsonl"
            proc = subprocess.Popen(
                [sys.executable, str(_SERVER_PATH)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, encoding="utf-8",
            )
            try:
                assert proc.stdin and proc.stdout

                def _rpc(msg: dict, expect_id: int | None = None) -> dict | None:
                    assert proc.stdin and proc.stdout
                    proc.stdin.write(json.dumps(msg) + "\n")
                    proc.stdin.flush()
                    if expect_id is None:
                        return None
                    for _ in range(15):
                        line = proc.stdout.readline().strip()
                        if not line:
                            break
                        obj = json.loads(line)
                        if obj.get("id") == expect_id:
                            return obj
                    self.fail(f"Missing RPC response id={expect_id}")

                _rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}}, expect_id=1)
                _rpc({"jsonrpc": "2.0", "method": "notifications/initialized"})
                r2 = _rpc(
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "bayesian_record_outcomes", "arguments": {"records": self._make_ctx_obs("playbooks/tree-a.md", [1, 1, 1, 0, 1]), "ledger_path": str(b_ledger)}}},
                    expect_id=2,
                )
                r2_payload = json.loads(r2["result"]["content"][0]["text"])
                self.assertEqual(r2_payload["status"], "ok")
                self.assertEqual(r2_payload["added_count"], 5)

                r3 = _rpc(
                    {
                        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
                        "params": {
                            "name": "bayesian_select_playbooks",
                            "arguments": {
                                "candidate_ids": ["playbooks/tree-a.md", "H1", "H2"],
                                "context_bucket": "top5:mid",
                                "cutoff_time": "2026-12-01T12:00:00+08:00",
                                "ledger_path": str(b_ledger),
                            },
                        },
                    },
                    expect_id=3,
                )
                sel_payload = json.loads(r3["result"]["content"][0]["text"])
                self.assertEqual(sel_payload["status"], "ok")
                self.assertEqual(sel_payload["primary_seat"], "playbooks/tree-a.md")
                self.assertTrue(sel_payload["exploration_triggered"])
            finally:
                if proc.stdin:
                    proc.stdin.close()
                if proc.stdout:
                    proc.stdout.close()
                if proc.stderr:
                    proc.stderr.close()
                proc.terminate()
                proc.wait(timeout=5)

    def test_u1_bom_caller_order_double_chance_and_compact_health(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            # AE1: UTF-8 BOM tolerance on Conformal & Bayesian ledgers + BOM-free rewrite
            conf_ledger = root / "conformal.jsonl"
            bayes_ledger = root / "bayesian.jsonl"
            conf_row = {
                "match_id": "3960001", "sales_date": "2026-10-01",
                "kickoff_at": "2026-10-01T20:00:00+08:00", "cutoff_time": "2026-10-01T17:00:00+08:00",
                "result_available_at": "2026-10-01T22:00:00+08:00",
                "league": "英超", "probs": [0.50, 0.25, 0.25], "outcome": "H", "source_card": "c1",
            }
            bayes_row = {
                "match_id": "3960001", "sales_date": "2026-10-01",
                "kickoff_at": "2026-10-01T20:00:00+08:00", "cutoff_time": "2026-10-01T17:00:00+08:00",
                "result_available_at": "2026-10-01T22:00:00+08:00",
                "entity_id": "playbooks/tree-z.md", "entity_type": "playbook", "direction": "主胜",
                "p_baseline": 0.50, "hit": 1, "source_card": "c1",
                "league_tier": "top5", "ah_tier": "mid", "context_bucket": "top5:mid", "observation_role": "primary",
            }
            conf_ledger.write_text(json.dumps(conf_row, ensure_ascii=False) + "\n", encoding="utf-8-sig")
            bayes_ledger.write_text(json.dumps(bayes_row, ensure_ascii=False) + "\n", encoding="utf-8-sig")
            self.assertTrue(conf_ledger.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertTrue(bayes_ledger.read_bytes().startswith(b"\xef\xbb\xbf"))

            cp = _MOD.conformal_predict_1x2([0.5, 0.25, 0.25], cutoff_time="2026-11-01T12:00:00+08:00", ledger_path=str(conf_ledger))
            self.assertEqual(cp["status"], "insufficient_calibration")
            self.assertEqual(cp["n_cal"], 1)
            hr_bom = _MOD.bayesian_health_report(ledger_path=str(bayes_ledger))
            self.assertEqual(hr_bom["status"], "ok")
            self.assertEqual(hr_bom["total_rows"], 1)
            sel_bom = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/tree-z.md", "H1", "H2"],
                context_bucket="top5:mid", cutoff_time="2026-11-01T12:00:00+08:00", ledger_path=str(bayes_ledger),
            )
            self.assertEqual(sel_bom["status"], "ok")
            self.assertEqual(sel_bom["causal_rows"], 1)
            # Rewriting strips BOM
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs("playbooks/tree-y.md", [1], start_id=3960010),
                ledger_path=str(bayes_ledger),
            )
            self.assertFalse(bayes_ledger.read_bytes().startswith(b"\xef\xbb\xbf"))

            # AE2: Cold-start caller-order tie-break + telemetry + CTS seed invariance
            empty_ledger = root / "empty_bayes.jsonl"
            order1 = [
                "playbooks/price-over-handicap.md",
                "playbooks/draw-compression-lock.md",
                "playbooks/crushing-vig-suppression.md",
            ]
            s_o1 = _MOD.bayesian_select_playbooks(
                candidate_ids=order1, context_bucket="national_team:even_shallow",
                cutoff_time="2026-11-15T21:21:00+08:00", ledger_path=str(empty_ledger), mode="bayes_ucb",
            )
            self.assertEqual(s_o1["primary_seat"], order1[0])
            self.assertEqual(s_o1["residual_seat"], order1[1])
            self.assertEqual(s_o1["shadow_candidates"], [order1[2]])
            self.assertEqual(s_o1["tie_break_policy"], "caller_order")
            self.assertEqual(s_o1["tie_break_applied"], {"primary": True, "residual": True})

            order2 = list(reversed(order1))
            s_o2 = _MOD.bayesian_select_playbooks(
                candidate_ids=order2, context_bucket="national_team:even_shallow",
                cutoff_time="2026-11-15T21:21:00+08:00", ledger_path=str(empty_ledger), mode="bayes_ucb",
            )
            self.assertEqual(s_o2["primary_seat"], order2[0])
            self.assertEqual(s_o2["residual_seat"], order2[1])
            self.assertEqual(s_o2["shadow_candidates"], [order2[2]])
            cts1 = _MOD.bayesian_select_playbooks(
                candidate_ids=order1, context_bucket="national_team:even_shallow",
                cutoff_time="2026-11-15T21:21:00+08:00", ledger_path=str(empty_ledger), mode="contextual_ts", confidence="LOW", high_conviction_eligible=False, seed_key="2981563",
            )
            cts2 = _MOD.bayesian_select_playbooks(
                candidate_ids=order2, context_bucket="national_team:even_shallow",
                cutoff_time="2026-11-15T21:21:00+08:00", ledger_path=str(empty_ledger), mode="contextual_ts", confidence="LOW", high_conviction_eligible=False, seed_key="2981563",
            )
            self.assertEqual(cts1["seed_digest"], cts2["seed_digest"])
            for order, result in ((order1, cts1), (order2, cts2)):
                self.assertEqual(result["primary_seat"], order[0])
                self.assertEqual(set(result["sampled_scores"]), set(order[1:]))
            self.assertEqual(cts1["sampled_scores"][order1[1]], cts2["sampled_scores"][order1[1]])
            cts_repeat = _MOD.bayesian_select_playbooks(
                candidate_ids=[order1[0], order1[2], order1[1]], context_bucket="national_team:even_shallow",
                cutoff_time="2026-11-15T21:21:00+08:00", ledger_path=str(empty_ledger), mode="contextual_ts",
                confidence="LOW", high_conviction_eligible=False, seed_key="2981563",
            )
            self.assertEqual(cts1["sampled_scores"], cts_repeat["sampled_scores"])

            # Non-tie statistical win beats caller order
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs("playbooks/winner.md", [1] * 8, p_baseline=0.45, start_id=3960100)
                + self._make_ctx_obs("playbooks/loser.md", [0] * 8, p_baseline=0.55, start_id=3960200),
                ledger_path=str(empty_ledger),
            )
            s_stat = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/loser.md", "playbooks/winner.md", "playbooks/fresh.md"],
                context_bucket="top5:mid", cutoff_time="2026-12-01T12:00:00+08:00", ledger_path=str(empty_ledger),
            )
            self.assertEqual(s_stat["primary_seat"], "playbooks/winner.md")
            self.assertEqual(s_stat["residual_seat"], "playbooks/fresh.md")
            self.assertEqual(s_stat["tie_break_applied"], {"primary": False, "residual": False})

            # AE3: Double-chance bootstrap + clamping + live UNSUPPORTED_DIRECTION guard
            rec_dc = _MOD.bayesian_record_outcomes(
                [
                    {
                        "match_id": "3960301", "sales_date": "2026-11-15",
                        "kickoff_at": "2026-11-15T22:00:00+08:00", "cutoff_time": "2026-11-15T21:00:00+08:00",
                        "entity_id": "playbooks/crushing-vig-suppression.md", "direction": "主不败",
                        "p_baseline": 0.70, "hit": 1, "context_bucket": "national_team:even_shallow",
                    },
                    {
                        "match_id": "3960302", "sales_date": "2026-11-15",
                        "kickoff_at": "2026-11-15T22:00:00+08:00", "cutoff_time": "2026-11-15T21:00:00+08:00",
                        "entity_id": "playbooks/price-over-handicap.md", "direction": "客不败",
                        "p_baseline": 0.55, "hit": 1, "context_bucket": "national_team:even_shallow",
                    },
                    {
                        "match_id": "3960303", "sales_date": "2026-11-15",
                        "kickoff_at": "2026-11-15T22:00:00+08:00", "cutoff_time": "2026-11-15T21:00:00+08:00",
                        "entity_id": "playbooks/false-favorite-trap.md", "direction": "受让不败",
                        "p_baseline": 0.55, "hit": 1, "context_bucket": "national_team:even_shallow",
                    },
                ],
                ledger_path=str(empty_ledger),
            )
            self.assertEqual(rec_dc["added_count"], 2)
            self.assertEqual(len(rec_dc["skipped"]), 1)
            self.assertEqual(rec_dc["skipped"][0]["reason"], "UNSUPPORTED_DIRECTION")

            repo = root / "dc_repo"
            cards_dir = repo / "data" / "2026-11-20" / "cards"
            cards_dir.mkdir(parents=True)
            (repo / "data" / "2026-11-20" / "meta.md").write_text(
                "| 3960401 | 欧国联 | full_time=1:1 ✅ |\n| 3960402 | 欧国联 | full_time=5:0 ✅ |\n",
                encoding="utf-8",
            )
            (cards_dir / "3960401.yaml").write_text(
                "announce:\n  memory_summary:\n    identity: {league: '欧国联', kickoffTime: '2026-11-20T20:00:00+08:00'}\n"
                "    regime: {league_tier: '国家队赛事', ah_tier_and_refund: '平半 ; half_refund'}\n"
                "    data_ref: {odds_cutoff: '2026-11-20T18:00:00+08:00'}\n"
                "    decision: {primary: '平', probabilities: {home: 0.45, draw: 0.25, away: 0.30}}\n"
                "    wiki_hits:\n"
                "      - {role: 'primary', page: 'playbooks/crushing-vig-suppression.md', direction: '主不败'}\n"
                "      - {role: 'residual', page: 'playbooks/price-over-handicap.md', direction: '客不败'}\n"
                "      - {role: 'residual', page: 'playbooks/false-favorite-trap.md', direction: '受让不败'}\n",
                encoding="utf-8",
            )
            (cards_dir / "3960402.yaml").write_text(
                "announce:\n  memory_summary:\n    identity: {league: '欧国联', kickoffTime: '2026-11-20T22:00:00+08:00'}\n"
                "    regime: {league_tier: '国家队赛事', ah_tier_and_refund: '深盘(-3.5) ; half_refund'}\n"
                "    data_ref: {odds_cutoff: '2026-11-20T18:00:00+08:00'}\n"
                "    decision: {primary: '胜', probabilities: {home: 0.958, draw: 0.040, away: 0.002}}\n"
                "    wiki_hits:\n"
                "      - {role: 'primary', page: 'playbooks/tiered-defense-mismatch.md', direction: '主不败'}\n",
                encoding="utf-8",
            )
            dc_out = repo / "data" / "bayesian_tracker.jsonl"
            n_dc, _ = _MOD.BayesianTrackerEngine.bootstrap_from_repo(str(repo), str(dc_out))
            self.assertEqual(n_dc, 5)
            dc_rows = {(r["match_id"], r["entity_id"]): r for r in _MOD.BayesianTrackerEngine.load_ledger(dc_out)[0]}
            self.assertAlmostEqual(dc_rows[("3960401", "playbooks/crushing-vig-suppression.md")]["p_baseline"], 0.70, places=6)
            self.assertEqual(dc_rows[("3960401", "playbooks/crushing-vig-suppression.md")]["hit"], 1)
            self.assertAlmostEqual(dc_rows[("3960401", "playbooks/price-over-handicap.md")]["p_baseline"], 0.55, places=6)
            self.assertEqual(dc_rows[("3960401", "playbooks/price-over-handicap.md")]["hit"], 1)
            self.assertNotIn(("3960401", "playbooks/false-favorite-trap.md"), dc_rows)
            self.assertAlmostEqual(dc_rows[("3960402", "playbooks/tiered-defense-mismatch.md")]["p_baseline"], 0.98, places=6)
            self.assertEqual(dc_rows[("3960402", "playbooks/tiered-defense-mismatch.md")]["hit"], 1)

            # AE4: Default compact health_report (no per-entity contexts, has context_counts) + context_bucket auto-drilldown
            rep_def = _MOD.bayesian_health_report(ledger_path=str(empty_ledger))
            self.assertEqual(rep_def["status"], "ok")
            self.assertIn("context_counts", rep_def)
            self.assertEqual(rep_def["context_counts"].get("top5:mid"), 16)
            self.assertEqual(rep_def["context_counts"].get("national_team:even_shallow"), 2)
            self.assertTrue(all("contexts" not in e for e in rep_def["entities"]))

            rep_bkt = _MOD.bayesian_health_report(ledger_path=str(empty_ledger), context_bucket="top5:mid")
            self.assertEqual(len(rep_bkt["entities"]), 2)
            self.assertEqual({e["entity_id"] for e in rep_bkt["entities"]}, {"playbooks/winner.md", "playbooks/loser.md"})
            self.assertTrue(all("contexts" in e and list(e["contexts"].keys()) == ["top5:mid"] for e in rep_bkt["entities"]))
            # Explicit entity_ids still allows zero-obs verification in a target context_bucket
            rep_bkt_explicit = _MOD.bayesian_health_report(
                ledger_path=str(empty_ledger),
                context_bucket="top5:mid",
                entity_ids=["playbooks/crushing-vig-suppression.md"],
            )
            self.assertEqual(len(rep_bkt_explicit["entities"]), 1)
            self.assertEqual(rep_bkt_explicit["entities"][0]["contexts"]["top5:mid"]["n_obs"], 0)

            rep_full = _MOD.bayesian_health_report(ledger_path=str(empty_ledger), include_contexts=True)
            self.assertTrue(all("contexts" in e for e in rep_full["entities"]))

            rep_empty_want = _MOD.bayesian_health_report(ledger_path=str(empty_ledger), entity_ids=[])
            self.assertEqual(rep_empty_want["status"], "ok")
            self.assertEqual(rep_empty_want["entity_count"], 0)
            self.assertEqual(rep_empty_want["role_counts"], {"primary": 0, "residual": 0, "shadow": 0})
            self.assertEqual(rep_empty_want["context_counts"], {})
            self.assertEqual(_MOD.bayesian_health_report(ledger_path=str(empty_ledger), entity_ids="H1")["error"]["error_code"], "INVALID_ENTITY_IDS")
            self.assertEqual(_MOD.bayesian_health_report(ledger_path=str(empty_ledger), context_bucket=123)["error"]["error_code"], "INVALID_CONTEXT_BUCKET")

            # Miss paths for double-chance (主不败 on away win 'A', 客不败 on home win 'H', 平局 alias)
            dc_live_miss = root / "dc_live_miss.jsonl"
            miss_rec = _MOD.bayesian_record_outcomes(
                ledger_path=str(dc_live_miss),
                records=[
                    {"match_id": "3960403", "sales_date": "2026-11-21", "kickoff_at": "2026-11-21T20:00:00+08:00", "result_available_at": "2026-11-21T22:00:00+08:00", "cutoff_time": "2026-11-21T16:00:00+08:00", "entity_id": "playbooks/crushing-vig-suppression.md", "direction": "主不败", "p_baseline": 0.65, "hit": 0, "league": "英超", "league_tier": "top5", "ah_tier_and_refund": "平手"},
                    {"match_id": "3960404", "sales_date": "2026-11-21", "kickoff_at": "2026-11-21T20:00:00+08:00", "result_available_at": "2026-11-21T22:00:00+08:00", "cutoff_time": "2026-11-21T16:00:00+08:00", "entity_id": "playbooks/price-over-handicap.md", "direction": "客不败", "p_baseline": 0.55, "hit": 0, "league": "英超", "league_tier": "top5", "ah_tier_and_refund": "平手"},
                    {"match_id": "3960405", "sales_date": "2026-11-21", "kickoff_at": "2026-11-21T20:00:00+08:00", "result_available_at": "2026-11-21T22:00:00+08:00", "cutoff_time": "2026-11-21T16:00:00+08:00", "entity_id": "playbooks/draw-compression-lock.md", "direction": "平局", "p_baseline": 0.30, "hit": 1, "league": "英超", "league_tier": "top5", "ah_tier_and_refund": "平手"},
                ],
            )
            self.assertEqual(miss_rec["added_count"], 3)

            # DRIFT_ALERT candidate stays excluded from residual_seat and flagged in candidates while caller order governs tied healthy shadow candidates
            alert_ledger = root / "alert_shadow.jsonl"
            alert_rows = []
            for idx in range(10):
                dt = f"2026-11-{10 + idx:02d}"
                alert_rows.append({
                    "match_id": f"39605{idx:02d}", "sales_date": dt,
                    "kickoff_at": f"{dt}T20:00:00+08:00", "result_available_at": f"{dt}T22:00:00+08:00", "cutoff_time": f"{dt}T16:00:00+08:00",
                    "entity_id": "playbooks/head-fake.md", "direction": "主胜", "p_baseline": 0.70, "hit": 0,
                    "league": "英超", "league_tier": "top5", "ah_tier_and_refund": "主让(-0.75)",
                })
            _MOD.bayesian_record_outcomes(ledger_path=str(alert_ledger), records=alert_rows)
            sel_alert = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/crushing-vig-suppression.md", "playbooks/price-over-handicap.md", "playbooks/head-fake.md", "playbooks/draw-compression-lock.md"],
                league="英超", league_tier="top5", ah_tier_and_refund="主让(-0.75)",
                cutoff_time="2026-11-25T16:00:00+08:00", ledger_path=str(alert_ledger), mode="bayes_ucb",
            )
            self.assertEqual(sel_alert["status"], "ok")
            by_alert = {c["entity_id"]: c for c in sel_alert["candidates"]}
            self.assertEqual(by_alert["playbooks/head-fake.md"]["advisory_status_global"], "DRIFT_ALERT")
            self.assertNotEqual(sel_alert["residual_seat"], "playbooks/head-fake.md")
            self.assertEqual(sel_alert["shadow_candidates"], ["playbooks/draw-compression-lock.md", "playbooks/head-fake.md"])

    def test_leave_context_out_smoothing_eliminates_zero_of_one_cliff(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes_lco.jsonl"
            # Single miss 0/1 at p0=0.7613 in continental_cup:deep
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs(
                    "playbooks/false-favorite-trap.md",
                    [0],
                    p_baseline=0.7613,
                    start_id=3970000,
                    context_bucket="continental_cup:deep",
                ),
                ledger_path=str(ledger),
            )
            # Two misses 0/2 at the same p0=0.7613 in continental_cup:deep
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs(
                    "playbooks/deep-water-resistance.md",
                    [0, 0],
                    p_baseline=0.7613,
                    start_id=3970100,
                    context_bucket="continental_cup:deep",
                ),
                ledger_path=str(ledger),
            )
            sel_in = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/false-favorite-trap.md", "playbooks/deep-water-resistance.md", "playbooks/head-fake.md"],
                context_bucket="continental_cup:deep",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="bayes_ucb",
            )
            by_in = {c["entity_id"]: c for c in sel_in["candidates"]}
            # Exact conjugate single-count update in Fair-Odds ROI space: ((4 * p0) / 5 - p0) / p0 = -0.20 (strictly better than old cliff!)
            self.assertGreater(by_in["playbooks/false-favorite-trap.md"]["exploit_score"], -0.21)
            # Strictly monotonic: 0/1 must outrank 0/2 at identical baseline difficulty!
            self.assertGreater(
                by_in["playbooks/false-favorite-trap.md"]["exploit_score"],
                by_in["playbooks/deep-water-resistance.md"]["exploit_score"],
            )
            # Out-of-bucket zero-shot query must match in-bucket score (no double-counting!)
            sel_out = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/false-favorite-trap.md", "playbooks/head-fake.md"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="bayes_ucb",
            )
            by_out = {c["entity_id"]: c for c in sel_out["candidates"]}
            self.assertAlmostEqual(
                by_in["playbooks/false-favorite-trap.md"]["exploit_score"],
                by_out["playbooks/false-favorite-trap.md"]["exploit_score"],
                places=5,
            )

            # Route-9 feature IDs and H-drafts must NOT hijack primary_seat or residual_seat when playbooks exist
            sel_feat = _MOD.bayesian_select_playbooks(
                candidate_ids=[
                    "features/de-vigging-oo-epc.md",
                    "H1",
                    "playbooks/head-fake.md",
                    "playbooks/false-favorite-trap.md",
                ],
                context_bucket="continental_cup:deep",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="bayes_ucb",
            )
            self.assertEqual(sel_feat["primary_seat"], "playbooks/head-fake.md")
            self.assertEqual(sel_feat["residual_seat"], "playbooks/false-favorite-trap.md")
            self.assertIn("features/de-vigging-oo-epc.md", sel_feat["shadow_candidates"])
            self.assertIn("H1", sel_feat["shadow_candidates"])

    def test_sync_and_bootstrap_honor_frozen_wiki_scan_context_bucket(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-11-15"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周日010 | 2981468 | 欧国联 | 西班牙 | 英格兰 | 2026-11-15 22:00 | 已完场 (0:2, 半0:1) | [已推演] | [官方未开盘] |\n"
                "| 周日011 | 2981469 | 欧国联 | 球队甲 | 球队乙 | 2026-11-15 22:00 | 已完场 (1:0, 半0:0) | [已推演] | [官方未开盘] |\n"
                "| 周日012 | 2981470 | 欧国联 | 球队丙 | 球队丁 | 2026-11-15 22:00 | 已完场 (1:1, 半1:1) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            # Card 1: frozen Stage-2 wiki_scan.context_bucket='national_team:mid' despite -0.5 numeric line
            (cards / "2981468.yaml").write_text(
                "announce:\n"
                "  memory_summary:\n"
                "    identity: { matchId: '2981468', league: '欧国联', kickoffTime: '2026-11-15 22:00' }\n"
                "    regime: { league_tier: '国家队赛事', ah_tier_and_refund: '中盘(-0.5) ; no_refund' }\n"
                "    data_ref: { odds_cutoff: '2026-11-15T21:00:00+08:00', research: { analysis_phase: 'prematch' } }\n"
                "    decision:\n"
                "      primary: '负'\n"
                "      three_dimensions: { margin: '英格兰 +0.5' }\n"
                "      probabilities: { home: 0.49, draw: 0.25, away: 0.26 }\n"
                "    wiki_scan:\n"
                "      matched: 4\n"
                "      context_bucket: 'national_team:mid'\n"
                "      exploration_mode: 'bayes_ucb'\n"
                "      residual_selected: 'playbooks/head-fake.md'\n"
                "      shadow_candidates: [{ page: 'H1', direction: '客不败' }]\n"
                "    wiki_hits:\n"
                "      - { role: 'primary', page: 'playbooks/false-favorite-trap.md', direction: '客胜' }\n"
                "      - { role: 'feature', page: 'features/de-vigging-oo-epc.md', direction: '主胜' }\n",
                encoding="utf-8",
            )
            # Card 2: legacy card omitting wiki_scan.context_bucket -> preserves _enrich_ah_regime (-0.5 -> even_shallow)
            (cards / "2981469.yaml").write_text(
                "announce:\n"
                "  memory_summary:\n"
                "    identity: { matchId: '2981469', league: '欧国联', kickoffTime: '2026-11-15 22:00' }\n"
                "    regime: { league_tier: '国家队赛事', ah_tier_and_refund: '中盘 ; no_refund' }\n"
                "    data_ref: { odds_cutoff: '2026-11-15T21:00:00+08:00', research: { analysis_phase: 'prematch' } }\n"
                "    decision:\n"
                "      primary: '胜'\n"
                "      three_dimensions: { margin: '球队甲 -0.5' }\n"
                "      probabilities: { home: 0.50, draw: 0.26, away: 0.24 }\n"
                "    wiki_scan: { matched: 1 }\n"
                "    wiki_hits: []\n",
                encoding="utf-8",
            )
            # Card 3: invalid wiki_scan.context_bucket string -> safe fallback without crashing
            (cards / "2981470.yaml").write_text(
                "announce:\n"
                "  memory_summary:\n"
                "    identity: { matchId: '2981470', league: '欧国联', kickoffTime: '2026-11-15 22:00' }\n"
                "    regime: { league_tier: '国家队赛事', ah_tier_and_refund: '浅盘(-0.25) ; half_refund' }\n"
                "    data_ref: { odds_cutoff: '2026-11-15T21:00:00+08:00', research: { analysis_phase: 'prematch' } }\n"
                "    decision:\n"
                "      primary: '平'\n"
                "      three_dimensions: { margin: '球队丁 +0.25' }\n"
                "      probabilities: { home: 0.36, draw: 0.32, away: 0.32 }\n"
                "    wiki_scan: { matched: 3, context_bucket: 'not_a_real_bucket' }\n"
                "    wiki_hits: []\n",
                encoding="utf-8",
            )

            b_sync = root / "data" / "bayesian_tracker.jsonl"
            res = _MOD.sync_day_ledgers("2026-11-15", str(root))
            self.assertEqual(res["status"], "ok")
            sync_rows, sync_err = _MOD.BayesianTrackerEngine.load_ledger(b_sync)
            self.assertIsNone(sync_err)
            r_1468 = [r for r in sync_rows if r["match_id"] == "2981468"]
            self.assertEqual(len(r_1468), 3)
            self.assertTrue(all(r["context_bucket"] == "national_team:mid" and r["ah_tier"] == "mid" for r in r_1468))
            r_1469 = [r for r in sync_rows if r["match_id"] == "2981469"]
            self.assertEqual(r_1469[0]["context_bucket"], "national_team:even_shallow")
            r_1470 = [r for r in sync_rows if r["match_id"] == "2981470"]
            self.assertEqual(r_1470[0]["context_bucket"], "national_team:even_shallow")

            b_boot = root / "data" / "bayesian_boot.jsonl"
            cnt, msg = _MOD.BayesianTrackerEngine.bootstrap_from_repo(str(root), str(b_boot))
            self.assertEqual(cnt, 5, msg)
            boot_rows, boot_err = _MOD.BayesianTrackerEngine.load_ledger(b_boot)
            self.assertIsNone(boot_err)
            # Full row-for-row parity between sync_day_ledgers and bootstrap_from_repo across ALL 3 cards
            # (including enrich_ah_regime on legacy 2981469 and skipping non-primary/residual 'feature' wiki_hits on 2981468!)
            key_fn = lambda r: (
                r["match_id"], r["entity_id"], r["observation_role"],
                r["context_bucket"], r["ah_tier"], r["league_tier"], r["hit"],
            )
            self.assertEqual(sorted(key_fn(r) for r in sync_rows), sorted(key_fn(r) for r in boot_rows))
            self.assertFalse(any(r["entity_id"].startswith("features/") for r in boot_rows))
            b_1469 = [r for r in boot_rows if r["match_id"] == "2981469"]
            self.assertEqual(b_1469[0]["context_bucket"], "national_team:even_shallow")
            b_1470 = [r for r in boot_rows if r["match_id"] == "2981470"]
            self.assertEqual(b_1470[0]["context_bucket"], "national_team:even_shallow")

    def test_cold_bucket_preserves_caller_rank_until_warm_takeover(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "cold_vs_warm.jsonl"
            # Populate 10 global wins for multi-book in OTHER buckets so n_global=10 but top5:mid n_context=0
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs(
                    "playbooks/multi-book-consensus-collapse.md",
                    [1] * 10,
                    p_baseline=0.50,
                    start_id=3980000,
                    context_bucket="continental_cup:even_shallow",
                ),
                ledger_path=str(ledger),
            )
            candidates_005 = [
                "playbooks/deep-water-resistance.md",
                "playbooks/false-favorite-trap.md",
                "playbooks/head-fake.md",
                "playbooks/tiered-defense-mismatch.md",
                "playbooks/multi-book-consensus-collapse.md",
            ]
            # 1. AE1: Cold bucket (max_ctx_obs == 0 < 3) preserves caller_rank[0] on primary_seat
            res_cold = _MOD.bayesian_select_playbooks(
                candidate_ids=candidates_005,
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="contextual_ts", confidence="LOW", high_conviction_eligible=False,
                seed_key="3018884",
            )
            self.assertEqual(res_cold["status"], "ok")
            self.assertTrue(res_cold["cold_bucket"])
            self.assertEqual(res_cold["primary_seat"], "playbooks/deep-water-resistance.md")
            self.assertTrue(res_cold["tie_break_applied"]["primary"])
            self.assertNotEqual(res_cold["residual_seat"], "playbooks/deep-water-resistance.md")

            # Unequal global scores in cold bucket: 1 global win vs 10 global wins still preserves caller_rank[0] with tie_break_primary == False
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs(
                    "playbooks/deep-water-resistance.md",
                    [1],
                    p_baseline=0.60,
                    start_id=3980050,
                    context_bucket="continental_cup:deep",
                ),
                ledger_path=str(ledger),
            )
            res_cold_unequal = _MOD.bayesian_select_playbooks(
                candidate_ids=candidates_005,
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="contextual_ts", confidence="LOW", high_conviction_eligible=False,
                seed_key="3018884",
            )
            self.assertTrue(res_cold_unequal["cold_bucket"])
            self.assertEqual(res_cold_unequal["primary_seat"], "playbooks/deep-water-resistance.md")
            self.assertFalse(res_cold_unequal["tie_break_applied"]["primary"])

            # Determinism under identical seed_key="3013777"
            det1 = _MOD.bayesian_select_playbooks(
                candidate_ids=candidates_005,
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="contextual_ts", confidence="LOW", high_conviction_eligible=False,
                seed_key="3013777",
            )
            det2 = _MOD.bayesian_select_playbooks(
                candidate_ids=candidates_005,
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="contextual_ts", confidence="LOW", high_conviction_eligible=False,
                seed_key="3013777",
            )
            self.assertEqual(det1["primary_seat"], det2["primary_seat"])
            self.assertEqual(det1["residual_seat"], det2["residual_seat"])
            self.assertEqual(det1["shadow_candidates"], det2["shadow_candidates"])
            self.assertEqual(det1["sampled_scores"], det2["sampled_scores"])

            # 2. DRIFT_ALERT first candidate (even with >=3 in-bucket misses) does NOT flip cold_bucket False and is skipped
            alert_rows = [
                {
                    "match_id": f"39801{i:02d}",
                    "sales_date": f"2026-11-{10 + i:02d}",
                    "kickoff_at": f"2026-11-{10 + i:02d}T20:00:00+08:00",
                    "result_available_at": f"2026-11-{10 + i:02d}T22:00:00+08:00",
                    "cutoff_time": f"2026-11-{10 + i:02d}T16:00:00+08:00",
                    "entity_id": "playbooks/head-fake.md",
                    "direction": "主胜",
                    "p_baseline": 0.70,
                    "hit": 0,
                    "context_bucket": "top5:mid",
                }
                for i in range(10)
            ]
            _MOD.bayesian_record_outcomes(alert_rows, ledger_path=str(ledger))
            res_skip_alert = _MOD.bayesian_select_playbooks(
                candidate_ids=[
                    "playbooks/head-fake.md",
                    "playbooks/deep-water-resistance.md",
                    "playbooks/multi-book-consensus-collapse.md",
                ],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="contextual_ts", confidence="LOW", high_conviction_eligible=False,
                seed_key="3018884",
            )
            self.assertTrue(res_skip_alert["cold_bucket"])
            self.assertEqual(res_skip_alert["primary_seat"], "playbooks/deep-water-resistance.md")

            # No drift-only fallback into the primary or residual seat.
            alert_b_rows = [
                {
                    "match_id": f"39802{i:02d}",
                    "sales_date": f"2026-11-{10 + i:02d}",
                    "kickoff_at": f"2026-11-{10 + i:02d}T20:00:00+08:00",
                    "result_available_at": f"2026-11-{10 + i:02d}T22:00:00+08:00",
                    "cutoff_time": f"2026-11-{10 + i:02d}T16:00:00+08:00",
                    "entity_id": "playbooks/false-favorite-trap.md",
                    "direction": "主胜",
                    "p_baseline": 0.75,
                    "hit": 0,
                    "context_bucket": "other_domestic:deep",
                }
                for i in range(10)
            ]
            _MOD.bayesian_record_outcomes(alert_b_rows, ledger_path=str(ledger))
            res_all_alert = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/false-favorite-trap.md", "playbooks/head-fake.md"],
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="bayes_ucb",
            )
            self.assertEqual(res_all_alert["status"], "ok")
            self.assertEqual(res_all_alert["drift_policy"], "bayesian_soft_downweight")
            self.assertTrue(res_all_alert["primary_soft_downweighted"])
            self.assertTrue(res_all_alert["residual_soft_downweighted"])
            self.assertIn(res_all_alert["primary_seat"], ("playbooks/head-fake.md", "playbooks/false-favorite-trap.md"))
            self.assertIn(res_all_alert["residual_seat"], ("playbooks/head-fake.md", "playbooks/false-favorite-trap.md"))
            self.assertNotEqual(res_all_alert["primary_seat"], res_all_alert["residual_seat"])
            self.assertCountEqual(res_all_alert["drift_alert_ids"], ["playbooks/head-fake.md", "playbooks/false-favorite-trap.md"])

            # 3. Warm bucket takeover once healthy candidate reaches n_context >= 3
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs(
                    "playbooks/multi-book-consensus-collapse.md",
                    [1, 1, 1],
                    p_baseline=0.45,
                    start_id=3980300,
                    context_bucket="top5:even_shallow",
                )
                + self._make_ctx_obs(
                    "playbooks/deep-water-resistance.md",
                    [0],
                    p_baseline=0.45,
                    start_id=3980400,
                    context_bucket="top5:even_shallow",
                ),
                ledger_path=str(ledger),
            )
            res_warm = _MOD.bayesian_select_playbooks(
                candidate_ids=[
                    "playbooks/deep-water-resistance.md",
                    "playbooks/multi-book-consensus-collapse.md",
                    "playbooks/price-over-handicap.md",
                ],
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="contextual_ts", confidence="LOW", high_conviction_eligible=False,
                seed_key="3013777",
            )
            self.assertFalse(res_warm["cold_bucket"])
            self.assertEqual(res_warm["primary_seat"], "playbooks/multi-book-consensus-collapse.md")

            # 3b. Warm-bucket guards: (i) 0/3 in-bucket loser does NOT let 0-ctx global-rich bystander hijack caller_rank[0];
            # (ii) DRIFT_ALERT candidate in warm bucket cannot hijack primary_seat over healthy candidate
            ledger_warm_guard = pathlib.Path(td) / "warm_guard.jsonl"
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs(
                    "playbooks/bystander-loser.md",
                    [0, 0, 0],
                    p_baseline=0.50,
                    start_id=3980500,
                    context_bucket="top5:mid",
                )
                + self._make_ctx_obs(
                    "playbooks/out-of-bucket-giant.md",
                    [1] * 10,
                    p_baseline=0.45,
                    start_id=3980600,
                    context_bucket="other_domestic:even_shallow",
                ),
                ledger_path=str(ledger_warm_guard),
            )
            res_no_hijack = _MOD.bayesian_select_playbooks(
                candidate_ids=[
                    "playbooks/caller-top.md",
                    "playbooks/out-of-bucket-giant.md",
                    "playbooks/bystander-loser.md",
                ],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_warm_guard),
                mode="contextual_ts", confidence="LOW", high_conviction_eligible=False,
                seed_key="3018884",
            )
            self.assertFalse(res_no_hijack["cold_bucket"])
            self.assertEqual(res_no_hijack["primary_seat"], "playbooks/caller-top.md")

            # Add global drift misses on out-of-bucket-giant while giving it 3 in-bucket wins -> DRIFT_ALERT skipped in warm bucket
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs(
                    "playbooks/out-of-bucket-giant.md",
                    [1, 1, 1],
                    p_baseline=0.40,
                    start_id=3980650,
                    context_bucket="top5:mid",
                )
                + [
                    {
                        "match_id": f"39807{i:02d}",
                        "sales_date": f"2026-11-{15 + (i % 10):02d}",
                        "kickoff_at": f"2026-11-{15 + (i % 10):02d}T20:00:00+08:00",
                        "result_available_at": f"2026-11-{15 + (i % 10):02d}T22:00:00+08:00",
                        "cutoff_time": f"2026-11-{15 + (i % 10):02d}T16:00:00+08:00",
                        "entity_id": "playbooks/out-of-bucket-giant.md",
                        "direction": "主胜",
                        "p_baseline": 0.80,
                        "hit": 0,
                        "context_bucket": "other_domestic:deep",
                    }
                    for i in range(15)
                ],
                ledger_path=str(ledger_warm_guard),
            )
            res_warm_alert = _MOD.bayesian_select_playbooks(
                candidate_ids=[
                    "playbooks/out-of-bucket-giant.md",
                    "playbooks/caller-top.md",
                ],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_warm_guard),
                mode="contextual_ts", confidence="LOW", high_conviction_eligible=False,
                seed_key="3018884",
            )
            self.assertEqual(res_warm_alert["primary_seat"], "playbooks/caller-top.md")

            # 4. Engine-level min_ctx_exploit validation
            bad_min = _MOD.BayesianTrackerEngine.select_playbooks(
                candidate_ids=["playbooks/price-over-handicap.md"],
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                min_ctx_exploit=0,
            )
            self.assertEqual(bad_min["status"], "error")
            bad_bool = _MOD.BayesianTrackerEngine.select_playbooks(
                candidate_ids=["playbooks/price-over-handicap.md"],
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                min_ctx_exploit=True,
            )
            self.assertEqual(bad_bool["status"], "error")

    def test_u2_okf_meta_stdlib_and_yaml_parity(self) -> None:
        from engines.okf_meta import (
            evaluate_okf_metadata,
            parse_frontmatter,
            scan_wiki_metadata,
        )

        # Verify pure-stdlib parser handles all OKF §5.2-§5.5 constructs identically to PyYAML
        samples = {
            "human_fresh.md": (
                "---\n"
                "type: Playbook\n"
                "status: stable  # active\n"
                'stale_after: "2026-12-30"\n'
                'generated: { by: "antigravity/u2", at: "2026-12-01T10:00:00Z" }\n'
                "verified:\n"
                '  - { by: "process:post-review-okf-audit", at: "2026-12-02T00:00:00Z" }\n'
                '  - { by: "human:i0ivi0i", at: "2026-12-03T00:00:00Z" }\n'
                "---\n# Body\n"
            ),
            "decayed_to_machine.md": (
                "---\n"
                "type: Playbook\n"
                "generated:\n"
                "  by: antigravity/u2\n"
                '  at: "2026-12-05T00:00:00Z"\n'
                "verified:\n"
                "  - by: human:i0ivi0i\n"
                "    at: 2026-11-20T00:00:00Z\n"
                '    method: "before rewrite"\n'
                "  - by: process:post-review-okf-audit\n"
                '    at: "2026-12-06T00:00:00Z"\n'
                "    method: 'post-rewrite audit'\n"
                "stale_after: 2026-12-04T00:00:00Z\n"
                "---\n# Body\n"
            ),
            "bare_verified_deprecated.md": (
                "---\n"
                "type: Playbook\n"
                "status: deprecated\n"
                "superseded_by: /playbooks/human_fresh.md\n"
                'generated: { by: "agent/v1", at: "2026-12-07T00:00:00Z" }\n'
                'verified: { by: "human:i0ivi0i", at: "2026-12-01T00:00:00Z" }\n'
                "stale_after: not-a-timestamp\n"
                "---\n"
            ),
            "pyyaml_zero_indent_verified.md": (
                "---\n"
                "type: Playbook\n"
                "status: stable\n"
                "generated:\n"
                "  by: codex/gpt-6.1-sol\n"
                "  at: '2026-11-22T09:24:30Z'\n"
                "verified:\n"
                "- by: process:okf-v0.2-refactor-audit\n"
                "  at: '2026-11-15T17:54:50.284Z'\n"
                "- by: process:post-review-okf-audit\n"
                "  at: '2026-12-08T04:36:31Z'\n"
                "stale_after: '2026-12-29T04:36:31Z'\n"
                "---\n# Body\n"
            ),
        }
        as_of = "2026-12-08T00:00:00Z"
        for name, md in samples.items():
            fm_std = parse_frontmatter(md, use_yaml=False)
            fm_yml = parse_frontmatter(md, use_yaml=True)
            ev_std = evaluate_okf_metadata(fm_std, as_of=as_of)
            ev_yml = evaluate_okf_metadata(fm_yml, as_of=as_of)
            self.assertEqual(ev_std, ev_yml, f"stdlib vs PyYAML mismatch on {name}")

        ev_human = evaluate_okf_metadata(parse_frontmatter(samples["human_fresh.md"], use_yaml=False), as_of=as_of)
        self.assertEqual(ev_human["status"], "stable")
        self.assertEqual(ev_human["trust_tier"], "human-reviewed")
        self.assertFalse(ev_human["stale"])
        self.assertEqual(ev_human["stale_after"], "2026-12-30T00:00:00Z")

        ev_decayed = evaluate_okf_metadata(parse_frontmatter(samples["decayed_to_machine.md"], use_yaml=False), as_of=as_of)
        self.assertEqual(ev_decayed["status"], "stable")
        # Old human verification prior to generated.at must NOT grant human-reviewed
        self.assertEqual(ev_decayed["trust_tier"], "machine-confirmed")
        self.assertTrue(ev_decayed["stale"])

        ev_dep = evaluate_okf_metadata(parse_frontmatter(samples["bare_verified_deprecated.md"], use_yaml=False), as_of=as_of)
        self.assertEqual(ev_dep["status"], "deprecated")
        self.assertEqual(ev_dep["superseded_by"], "/playbooks/human_fresh.md")
        # Verified before generated.at -> unverified; malformed stale_after -> stale per OKF §5.5
        self.assertEqual(ev_dep["trust_tier"], "unverified")
        self.assertTrue(ev_dep["stale"])
        self.assertTrue(ev_dep["stale_after_malformed"])

        # Real workspace wiki parity check (stdlib vs PyYAML)
        real_wiki = pathlib.Path(__file__).resolve().parents[3] / "skills" / "deep-analysis" / "wiki"
        if real_wiki.is_dir():
            scan_std = scan_wiki_metadata(real_wiki, as_of=as_of, use_yaml=False)
            scan_yml = scan_wiki_metadata(real_wiki, as_of=as_of, use_yaml=True)
            self.assertEqual(scan_std, scan_yml)
            self.assertGreaterEqual(len(scan_std), 10)

    def test_u2_single_vs_double_chance_separation_and_strong_dominance(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "u2_split.jsonl"
            base_dt = datetime(2026, 10, 1, 20, 0, tzinfo=timezone(timedelta(hours=8)))

            def _make_dir_obs(entity_id: str, direction: str, hits: list[int], p0: float, start_id: int) -> list[dict]:
                out = []
                for idx, h in enumerate(hits):
                    ko = base_dt + timedelta(days=idx)
                    out.append({
                        "match_id": str(start_id + idx),
                        "sales_date": ko.strftime("%Y-%m-%d"),
                        "kickoff_at": ko.isoformat(),
                        "result_available_at": (ko + timedelta(hours=2)).isoformat(),
                        "cutoff_time": (ko - timedelta(hours=3)).isoformat(),
                        "entity_id": entity_id,
                        "direction": direction,
                        "p_baseline": p0,
                        "hit": h,
                        "context_bucket": "top5:even_shallow",
                    })
                return out

            # AE2: Card A hits 7/8 ONLY via double-chance ('主不败') at p0=0.68 -> high full exploit_score, 0 single-1X2 obs
            recs = _make_dir_obs("playbooks/a.md", "主不败", [1, 1, 1, 1, 1, 1, 1, 0], 0.68, 4100000)
            # Card B: Strong single-1X2 '平' dominance (8/10 at p0=0.30 -> posterior ~0.657 > 0.43, HEALTHY, e_pos >> 5.0)
            recs += _make_dir_obs("playbooks/draw-king.md", "平", [1, 1, 1, 0, 1, 1, 1, 0, 1, 1], 0.30, 4100100)
            # Card C: Positive-EV single-1X2 '平' (5/10 at p0=0.25 -> posterior ~0.4286 <= 0.45 market favorite)
            recs += _make_dir_obs("playbooks/draw-ev.md", "平", [1, 0, 1, 0, 1, 0, 1, 0, 1, 0], 0.25, 4100200)
            res_rec = _MOD.bayesian_record_outcomes(recs, ledger_path=str(ledger))
            self.assertEqual(res_rec["status"], "ok")
            self.assertEqual(res_rec["added_count"], 28)

            # 1) AE2 advisory_lookup (matched == 2): double-chance-only must NOT yield strong primary feedback
            sel_dc = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/a.md", "playbooks/draw-ev.md"],
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="advisory_lookup",
                candidate_directions={"playbooks/a.md": "平", "playbooks/draw-ev.md": "平"},
                market_probs=[0.43, 0.30, 0.27],
            )
            self.assertEqual(sel_dc["status"], "ok")
            self.assertEqual(sel_dc["mode"], "advisory_lookup")
            self.assertFalse(sel_dc["exploration_triggered"])
            self.assertEqual(sel_dc["drift_alert_ids"], [])
            self.assertEqual(sel_dc["deprecated_redirects"], {})

            pf_a = sel_dc["primary_feedback"]["playbooks/a.md"]
            self.assertTrue(pf_a["double_chance_only"])
            self.assertFalse(pf_a["beats_market_favorite"])
            self.assertNotEqual(pf_a["feedback_strength"], "strong")
            self.assertEqual(pf_a["feedback_strength"], "moderate")
            self.assertEqual(pf_a["single_1x2_posterior"]["n_context"], 0)
            self.assertIsNone(pf_a["single_1x2_posterior"]["posterior_mean_c"])

            # Positive-EV single-1X2 that fails to beat market favorite (0.4286 <= 0.43) -> moderate, not strong
            pf_ev = sel_dc["primary_feedback"]["playbooks/draw-ev.md"]
            self.assertFalse(pf_ev["double_chance_only"])
            self.assertFalse(pf_ev["beats_market_favorite"])
            self.assertEqual(pf_ev["feedback_strength"], "moderate")

            # 2) Strong single-1X2 dominance in advisory_lookup (matched == 1)
            sel_strong = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/draw-king.md"],
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="advisory_lookup",
                candidate_directions={"playbooks/draw-king.md": "平"},
                market_probs=[0.43, 0.30, 0.27],
            )
            self.assertEqual(sel_strong["status"], "ok")
            self.assertEqual(sel_strong["primary_seat"], "playbooks/draw-king.md")
            self.assertIsNone(sel_strong["residual_seat"])
            pf_king = sel_strong["primary_feedback"]["playbooks/draw-king.md"]
            self.assertFalse(pf_king["double_chance_only"])
            self.assertTrue(pf_king["beats_market_favorite"])
            self.assertEqual(pf_king["feedback_strength"], "strong")
            self.assertGreater(pf_king["single_1x2_posterior"]["posterior_mean_c"], 0.43)
            self.assertGreaterEqual(pf_king["single_1x2_posterior"]["e_pos"], 5.0)
            self.assertGreaterEqual(pf_king["single_1x2_posterior"]["p_beat_market"], 0.90)

            # 3) If candidate itself recommends double-chance for this match, cannot be strong
            sel_king_dc = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/draw-king.md"],
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="advisory_lookup",
                candidate_directions={"playbooks/draw-king.md": "主不败"},
                market_probs=[0.43, 0.30, 0.27],
            )
            pf_kdc = sel_king_dc["primary_feedback"]["playbooks/draw-king.md"]
            self.assertTrue(pf_kdc["double_chance_only"])
            self.assertFalse(pf_kdc["beats_market_favorite"])
            self.assertNotEqual(pf_kdc["feedback_strength"], "strong")

            # 4) Validation sad paths for new optional params
            err_dir = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/a.md"],
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                candidate_directions=["平"],  # type: ignore[arg-type]
            )
            self.assertEqual(err_dir["error"]["error_code"], "INVALID_CANDIDATE_DIRECTIONS")
            err_mp = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/a.md"],
                context_bucket="top5:even_shallow",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                market_probs=[0.5, 0.5],
            )
            self.assertEqual(err_mp["error"]["error_code"], "INVALID_PROBS_LENGTH")

    def test_u2_okf_filtering_exact_tie_precedence_and_drift_alert_ids(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            wiki = root / "wiki"
            pb_dir = wiki / "playbooks"
            pb_dir.mkdir(parents=True)

            (pb_dir / "old-dep.md").write_text(
                "---\ntype: Playbook\nstatus: deprecated\nsuperseded_by: /playbooks/human-card.md\n---\n",
                encoding="utf-8",
            )
            (pb_dir / "unverified-older.md").write_text(
                '---\ntype: Playbook\nstatus: stable\ngenerated: {by: "a/1", at: "2026-11-01T00:00:00Z"}\nstale_after: "2026-12-30T00:00:00Z"\n---\n',
                encoding="utf-8",
            )
            (pb_dir / "unverified-newer.md").write_text(
                '---\ntype: Playbook\nstatus: stable\ngenerated: {by: "a/1", at: "2026-12-05T00:00:00Z"}\nstale_after: "2026-12-30T00:00:00Z"\n---\n',
                encoding="utf-8",
            )
            (pb_dir / "machine-stale.md").write_text(
                '---\ntype: Playbook\nstatus: stable\ngenerated: {by: "a/1", at: "2026-12-01T00:00:00Z"}\n'
                'verified: [{by: "process:audit", at: "2026-12-02T00:00:00Z"}]\nstale_after: "2026-11-25T00:00:00Z"\n---\n',
                encoding="utf-8",
            )
            (pb_dir / "machine-fresh.md").write_text(
                '---\ntype: Playbook\nstatus: stable\ngenerated: {by: "a/1", at: "2026-11-15T00:00:00Z"}\n'
                'verified: [{by: "process:audit", at: "2026-11-16T00:00:00Z"}]\nstale_after: "2026-12-30T00:00:00Z"\n---\n',
                encoding="utf-8",
            )
            (pb_dir / "human-card.md").write_text(
                '---\ntype: Playbook\nstatus: stable\ngenerated: {by: "a/1", at: "2026-11-01T00:00:00Z"}\n'
                'verified: [{by: "human:i0ivi0i", at: "2026-11-02T00:00:00Z"}]\nstale_after: "2026-12-30T00:00:00Z"\n---\n',
                encoding="utf-8",
            )

            ledger = root / "bayes_okf.jsonl"
            # 1) Cold bucket: different generated.at on same trust/freshness MUST preserve caller_rank!
            cold_res = _MOD.bayesian_select_playbooks(
                candidate_ids=[
                    "playbooks/old-dep.md",
                    "playbooks/unverified-older.md",
                    "playbooks/unverified-newer.md",
                ],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                wiki_root=str(wiki),
                as_of="2026-12-01T12:00:00+08:00",
            )
            self.assertEqual(cold_res["status"], "ok")
            self.assertTrue(cold_res["cold_bucket"])
            self.assertEqual(cold_res["deprecated_redirects"], {"playbooks/old-dep.md": "/playbooks/human-card.md"})
            self.assertNotIn("playbooks/old-dep.md", [c["entity_id"] for c in cold_res["candidates"]])
            self.assertEqual(cold_res["primary_seat"], "playbooks/unverified-older.md")
            self.assertEqual(cold_res["residual_seat"], "playbooks/unverified-newer.md")

            # 2) Warm bucket exact score ties: human-reviewed > machine-confirmed (fresh) > machine-confirmed (stale) > unverified (newer) > unverified (older)
            tied_cards = [
                "playbooks/unverified-older.md",
                "playbooks/unverified-newer.md",
                "playbooks/machine-stale.md",
                "playbooks/machine-fresh.md",
                "playbooks/human-card.md",
            ]
            tie_rows = []
            for idx, cid in enumerate(tied_cards):
                tie_rows.extend(
                    self._make_ctx_obs(cid, [1, 1, 1, 1, 0], p_baseline=0.50, start_id=4200000 + idx * 20, context_bucket="top5:mid")
                )
            _MOD.bayesian_record_outcomes(tie_rows, ledger_path=str(ledger))

            warm_human = _MOD.bayesian_select_playbooks(
                candidate_ids=tied_cards,
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                wiki_root=str(wiki),
                as_of="2026-12-01T12:00:00+08:00",
            )
            self.assertFalse(warm_human["cold_bucket"])
            self.assertEqual(warm_human["primary_seat"], "playbooks/human-card.md")
            self.assertEqual(warm_human["residual_seat"], "playbooks/machine-fresh.md")
            self.assertEqual(warm_human["primary_feedback"]["playbooks/human-card.md"]["okf_trust_tier"], "human-reviewed")
            self.assertTrue(warm_human["primary_feedback"]["playbooks/machine-stale.md"]["okf_stale"])

            # Fresh machine-confirmed beats stale machine-confirmed on exact tie
            warm_stale = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/machine-stale.md", "playbooks/machine-fresh.md"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                wiki_root=str(wiki),
                as_of="2026-12-01T12:00:00+08:00",
            )
            self.assertEqual(warm_stale["primary_seat"], "playbooks/machine-fresh.md")

            # Newer generated.at beats older generated.at on exact warm tie when trust & freshness match
            warm_gen = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/unverified-older.md", "playbooks/unverified-newer.md"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
                wiki_root=str(wiki),
                as_of="2026-12-01T12:00:00+08:00",
            )
            self.assertEqual(warm_gen["primary_seat"], "playbooks/unverified-newer.md")

            # 3) Top-level deterministic drift_alert_ids list (sorted, invariant to candidate order)
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs("playbooks/drift-z.md", [0] * 10, p_baseline=0.70, start_id=4201000, context_bucket="top5:mid")
                + self._make_ctx_obs("playbooks/drift-a.md", [0] * 10, p_baseline=0.70, start_id=4201100, context_bucket="top5:mid"),
                ledger_path=str(ledger),
            )
            sel_drift1 = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/drift-z.md", "playbooks/human-card.md", "playbooks/drift-a.md"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            sel_drift2 = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/drift-a.md", "playbooks/drift-z.md", "playbooks/human-card.md"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            self.assertEqual(sel_drift1["drift_alert_ids"], ["playbooks/drift-a.md", "playbooks/drift-z.md"])
            self.assertEqual(sel_drift1["drift_alert_ids"], sel_drift2["drift_alert_ids"])
            self.assertEqual(sel_drift1["primary_seat"], "playbooks/human-card.md")

    def test_u2_stale_playbooks_health_report_and_draft_path_normalization(self) -> None:
        # 1) Draft path normalization
        norm = _MOD.BayesianTrackerEngine.normalize_entity_id
        self.assertEqual(norm("drafts/H1.md"), "H1")
        self.assertEqual(norm("wiki/drafts/H2.md"), "H2")
        self.assertEqual(norm("skills/deep-analysis/wiki/drafts/H9.md"), "H9")
        self.assertEqual(norm("/drafts/h12.md#section"), "H12")

        # 2) health_report stale_playbooks covering n_obs == 0 without overwriting statistical states
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            wiki = root / "wiki"
            (wiki / "playbooks").mkdir(parents=True)
            (wiki / "drafts").mkdir(parents=True)

            (wiki / "playbooks" / "zero-stale.md").write_text(
                '---\ntype: Playbook\nstatus: stable\nstale_after: "2026-11-15T00:00:00Z"\n---\n',
                encoding="utf-8",
            )
            (wiki / "playbooks" / "drift-stale.md").write_text(
                '---\ntype: Playbook\nstatus: stable\nstale_after: "2026-11-20T00:00:00Z"\n---\n',
                encoding="utf-8",
            )
            (wiki / "playbooks" / "fresh-card.md").write_text(
                '---\ntype: Playbook\nstatus: stable\nstale_after: "2026-12-30T00:00:00Z"\n---\n',
                encoding="utf-8",
            )
            (wiki / "playbooks" / "retired-stale.md").write_text(
                '---\ntype: Playbook\nstatus: deprecated\nsuperseded_by: /playbooks/fresh-card.md\nstale_after: "2026-11-01T00:00:00Z"\n---\n',
                encoding="utf-8",
            )
            (wiki / "drafts" / "H1.md").write_text(
                '---\ntype: Playbook\nstatus: draft\nx-entity-id: H1\nstale_after: "2026-11-10T00:00:00Z"\n---\n',
                encoding="utf-8",
            )

            ledger = root / "bayes_stale.jsonl"
            _MOD.bayesian_record_outcomes(
                self._make_ctx_obs("playbooks/drift-stale.md", [0] * 10, p_baseline=0.70, start_id=4300000),
                ledger_path=str(ledger),
            )
            rep = _MOD.bayesian_health_report(
                ledger_path=str(ledger),
                wiki_root=str(wiki),
                as_of="2026-12-08T00:00:00Z",
            )
            self.assertEqual(rep["status"], "ok")
            by_id = {e["entity_id"]: e for e in rep["entities"]}
            # Statistical states preserved (never overwritten by staleness!)
            self.assertEqual(by_id["playbooks/zero-stale.md"]["n_obs"], 0)
            self.assertEqual(by_id["playbooks/zero-stale.md"]["advisory_status"], "HEALTHY")
            self.assertEqual(by_id["playbooks/drift-stale.md"]["advisory_status"], "DRIFT_ALERT")
            self.assertEqual(by_id["H1"]["advisory_status"], "STALE_REVIEW")

            # Independent stale_playbooks alert catches both 0-obs and DRIFT_ALERT stable playbooks, excludes fresh/deprecated/draft
            self.assertEqual(
                rep["alerts"]["stale_playbooks"],
                ["playbooks/drift-stale.md", "playbooks/zero-stale.md"],
            )
            self.assertEqual(rep["alerts"]["drift_alerts"], ["playbooks/drift-stale.md"])
            self.assertEqual(rep["alerts"]["stale_reviews"], ["H1"])

    def test_nonfav_portfolio_and_miss_breakdown_separation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes_nonfav.jsonl"
            # 1) Playbook observations with mixed fav_straight vs nonfav misses
            recs = [
                {
                    "match_id": "4400001", "sales_date": "2027-01-01",
                    "kickoff_at": "2027-01-01T23:00:00+08:00", "cutoff_time": "2027-01-01T22:00:00+08:00",
                    "entity_id": "playbooks/draw-compression-lock.md", "entity_type": "playbook",
                    "direction": "平", "p_baseline": 0.28, "hit": 0,
                    "outcome": "H", "market_top1": "H",
                },
                {
                    "match_id": "4400002", "sales_date": "2027-01-01",
                    "kickoff_at": "2027-01-01T23:00:00+08:00", "cutoff_time": "2027-01-01T22:00:00+08:00",
                    "entity_id": "playbooks/draw-compression-lock.md", "entity_type": "playbook",
                    "direction": "平", "p_baseline": 0.28, "hit": 0,
                    "outcome": "A", "market_top1": "H",
                },
                {
                    "match_id": "4400003", "sales_date": "2027-01-01",
                    "kickoff_at": "2027-01-01T23:00:00+08:00", "cutoff_time": "2027-01-01T22:00:00+08:00",
                    "entity_id": "playbooks/draw-compression-lock.md", "entity_type": "playbook",
                    "direction": "平", "p_baseline": 0.28, "hit": 1,
                    "outcome": "D", "market_top1": "H",
                },
                # 2) Nonfav portfolio valid (outcome != market_top1) vs rejected (outcome == market_top1)
                {
                    "match_id": "4400003", "sales_date": "2027-01-01",
                    "kickoff_at": "2027-01-01T23:00:00+08:00", "cutoff_time": "2027-01-01T22:00:00+08:00",
                    "entity_id": "portfolio:nonfav_1x2_primary", "entity_type": "portfolio",
                    "direction": "平", "recommended_primary": "D", "settlement_status": "verified",
                    "p_baseline": 0.28, "hit": 1, "outcome": "D", "market_top1": "H",
                },
                {
                    "match_id": "4400001", "sales_date": "2027-01-01",
                    "kickoff_at": "2027-01-01T23:00:00+08:00", "cutoff_time": "2027-01-01T22:00:00+08:00",
                    "entity_id": "portfolio:nonfav_1x2_primary", "entity_type": "portfolio",
                    "direction": "平", "recommended_primary": "D", "settlement_status": "verified",
                    "p_baseline": 0.28, "hit": 0, "outcome": "H", "market_top1": "H",
                },
            ]
            res = _MOD.bayesian_record_outcomes(recs, ledger_path=str(ledger))
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["added_count"], 4)
            self.assertEqual(len(res["skipped"]), 1)
            self.assertEqual(res["skipped"][0]["reason"], "INELIGIBLE_NONFAV_OUTCOME")

            rep = _MOD.bayesian_health_report(ledger_path=str(ledger))
            by_id = {e["entity_id"]: e for e in rep["entities"]}
            self.assertEqual(
                by_id["playbooks/draw-compression-lock.md"]["hit_breakdown"],
                {"nonfav_upset": 1, "fav_straight": 0, "unknown": 0},
            )
            self.assertEqual(
                by_id["playbooks/draw-compression-lock.md"]["miss_breakdown"],
                {"fav_straight": 1, "nonfav": 1, "unknown": 0},
            )
            self.assertEqual(by_id["portfolio:nonfav_1x2_primary"]["n_obs"], 1)
            self.assertEqual(by_id["portfolio:nonfav_1x2_primary"]["hits"], 1)

    def test_fair_odds_roi_rewards_upset_tree_over_favorite_tree(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes_roi.jsonl"
            # Favorite-riding tree: 8/10 hits at p0=0.70 (+10pp raw, ~+14.3% fair-odds ROI)
            fav_obs = self._make_ctx_obs("playbooks/fav-rider.md", [1] * 8 + [0] * 2, p_baseline=0.70, start_id=4500000)
            # Upset-catching tree: 4/10 hits at p0=0.28 (+12pp raw, ~+42.9% fair-odds ROI; even 3.8/10 beats fav-rider!)
            upset_obs = self._make_ctx_obs("playbooks/upset-hunter.md", [1] * 4 + [0] * 6, p_baseline=0.28, start_id=4500100)
            # Market-neutral monkey tree (interleaved 5/10 at p0=0.50 -> ~0.0 exploit_score, unbiased!)
            neutral_obs = self._make_ctx_obs("playbooks/neutral-monkey.md", [1, 0] * 5, p_baseline=0.50, start_id=4500200)
            _MOD.bayesian_record_outcomes(fav_obs + upset_obs + neutral_obs, ledger_path=str(ledger))

            sel = _MOD.bayesian_select_playbooks(
                candidate_ids=["playbooks/fav-rider.md", "playbooks/upset-hunter.md", "playbooks/neutral-monkey.md"],
                context_bucket="top5:mid",
                cutoff_time="2026-12-30T12:00:00+08:00",
                ledger_path=str(ledger),
                mode="bayes_ucb",
            )
            self.assertEqual(sel["status"], "ok")
            self.assertEqual(sel["reward_metric"], "fair_odds_roi")
            self.assertEqual(sel["primary_seat"], "playbooks/upset-hunter.md")
            by_id = {c["entity_id"]: c for c in sel["candidates"]}
            self.assertGreater(
                by_id["playbooks/upset-hunter.md"]["exploit_score"],
                by_id["playbooks/fav-rider.md"]["exploit_score"] * 2.0,
            )
            self.assertLess(abs(by_id["playbooks/neutral-monkey.md"]["exploit_score"]), 0.03)


if __name__ == "__main__":
    unittest.main()
