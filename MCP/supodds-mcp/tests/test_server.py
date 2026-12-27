"""Regression tests for sports-math OO-EPC 1.00 floor odds and fallback handling."""

from __future__ import annotations

import importlib.util
import json
import math
import pathlib
import sqlite3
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


class TestOoEpcFloorOdds(unittest.TestCase):
    def test_explicit_snapshot_never_falls_back_to_unscoped_batch(self):
        items = [{"cid": 177, "open": [2., 3., 4.], "latest": [2., 3., 4.]}]
        self.assertEqual(_MOD.devig_oo_epc_batch(items), _MOD.OoEpcCalculator.solve_batch(items))
        self.assertEqual(_MOD.devig_oo_epc_batch(items, snapshot={})["status"], "error")

    def test_rejects_odds_below_one(self) -> None:
        res = _MOD.devig_oo_epc(0.99, 10.0, 20.0)
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["error"]["error_code"], "ODD_OUT_OF_RANGE")

    def test_accepts_one_point_zero_floor_odds_hkjc(self) -> None:
        res = _MOD.devig_oo_epc(1.00, 17.5, 51.0)
        self.assertNotIn("error", res)
        probs = res["probabilities"]
        self.assertAlmostEqual(sum(probs), 1.0, places=5)
        self.assertTrue(all(p > 0.0 for p in probs))
        invs = [1.0, 1.0 / 17.5, 1.0 / 51.0]
        booksum = sum(invs)
        for p, inv in zip(probs, invs):
            self.assertAlmostEqual(p, inv / booksum, places=5)

    def test_accepts_symmetric_one_point_zero_without_float_leak(self) -> None:
        probs = _MOD.OoEpcCalculator.calculate([1.00, 3.00, 3.00])
        self.assertAlmostEqual(sum(probs), 1.0, places=9)
        self.assertTrue(all(p > 0.0 and math.isfinite(p) for p in probs))
        self.assertAlmostEqual(probs[0], 0.6, places=6)

    def test_batch_handles_hkjc_one_point_zero(self) -> None:
        res = _MOD.devig_oo_epc_batch(
            [
                {"cid": 177, "name": "平博", "open": [1.03, 18.0, 67.0], "latest": [1.02, 18.5, 67.0]},
                {"cid": 432, "name": "香港马会", "open": [1.00, 17.5, 51.0], "latest": [1.00, 17.5, 51.0]},
            ]
        )
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["errors"], [])
        self.assertEqual(res["count"], 2)

    def test_batch_multi_book_consensus_and_sporttery_isolation(self) -> None:
        res = _MOD.devig_oo_epc_batch(
            [
                {"cid": 177, "name": "平博", "open": [2.66, 3.62, 2.46], "latest": [3.56, 3.91, 2.04]},
                {"cid": 2, "name": "必发", "open": [3.15, 3.95, 2.16], "latest": [3.60, 4.00, 2.10]},
                {"cid": 80, "name": "澳彩", "open": [2.70, 3.82, 2.08], "latest": [2.87, 3.72, 2.02]},
                {"cid": 545, "name": "皇冠", "open": [2.97, 3.95, 2.20], "latest": [3.40, 3.90, 2.03]},
                {"cid": 281, "name": "Bet365", "open": [3.20, 3.70, 2.00], "latest": [3.40, 3.80, 2.00]},
                {"cid": 1129, "name": "中国体彩", "open": [2.90, 3.65, 1.92], "latest": [3.05, 3.55, 1.89]},
            ]
        )
        self.assertEqual(res["status"], "success")
        mbc = res["multi_book_consensus"]
        self.assertIsNotNone(mbc)
        # 1129 Sporttery must be excluded from multi_book_consensus even if passed
        self.assertEqual(mbc["count"], 5)
        self.assertAlmostEqual(sum(mbc["equal_mean_prob_1x2"].values()), 1.0, places=5)
        self.assertAlmostEqual(sum(mbc["inv_margin_weighted_prob_1x2"].values()), 1.0, places=5)
        # Macau (80) has higher home prob than Pinnacle (177), producing real dispersion
        self.assertEqual(mbc["dispersion_pp"]["home"]["max_cid"], 80)
        self.assertGreater(mbc["dispersion_pp"]["home"]["range_pp"], 2.0)
        # All 3 factions populated with mean deltas
        self.assertIn("sharp_exchange", mbc["factions"])
        self.assertIn("asian_core", mbc["factions"])
        self.assertIn("euro_commercial", mbc["factions"])
        self.assertIn("mean_delta_prob_pct", mbc["factions"]["sharp_exchange"])


class TestConformalEngine(unittest.TestCase):
    @staticmethod
    def _make_records(n: int, start_date: str = "2026-10-01", outcome_fn=None, probs_fn=None):
        base = datetime(2026, 10, 1, 18, 0, tzinfo=timezone(timedelta(hours=8)))
        recs = []
        for i in range(n):
            dt = base + timedelta(days=i // 2, hours=(i % 2) * 3)
            probs = probs_fn(i) if probs_fn else [0.64, 0.21, 0.15]
            outcome = outcome_fn(i) if outcome_fn else ("H" if i % 5 != 0 else "D")
            recs.append({
                "match_id": str(3000000 + i),
                "sales_date": dt.strftime("%Y-%m-%d"),
                "kickoff_at": dt.isoformat(),
                "cutoff_time": (dt - timedelta(hours=3)).isoformat(),
                "result_available_at": (dt + timedelta(hours=2)).isoformat(),
                "league": "测试甲",
                "probs": probs,
                "outcome": outcome,
                "source_card": f"data/{dt.strftime('%Y-%m-%d')}/cards/{3000000 + i}.yaml",
            })
        return recs

    @classmethod
    def _oos_rows(cls, n=70, source="residual"):
        rows = cls._make_records(n, probs_fn=lambda i: [0.43, 0.34, 0.23], outcome_fn=lambda i: "DDDHA"[i % 5])
        for row in rows:
            row.update(score_source=source, strategy_version="v1", eligible=False, oos=True,
                       train_until="2026-09-30T12:00:00+08:00" if source == "residual" else None)
        return rows

    def test_va_oos_separates_sources_and_versions_and_freezes_inner_fit(self) -> None:
        candidate = _MOD.ConformalEngine.calibration_candidate
        cutoff = "2026-12-01T12:00:00+08:00"
        probs = [0.43, 0.34, 0.23]
        rows = self._oos_rows()
        market = [dict(r, outcome="H") for r in self._oos_rows(source="market")]
        result = candidate(probs, rows, cutoff, "residual", "v1")
        self.assertTrue(result["available"], result)
        self.assertEqual(result["source"], "residual")
        self.assertEqual(result["n_cal"], 70)
        shift = result["va_mondrian_logit_shift"]
        self.assertAlmostEqual(sum(shift), 0.0)
        self.assertGreater(shift[1], 0)
        self.assertLess(shift[0], 0)
        self.assertLessEqual(max(map(abs, shift)), result["frozen_params"]["shift_cap"] + 1e-12)
        self.assertEqual(result["frozen_params"]["n_rolling_eval"], 20)
        self.assertEqual(result["diagnostics"]["eligible_count"], 0)
        other = [dict(r, strategy_version="v2", outcome="A") for r in rows]
        dirty = list(reversed(rows + rows + market + other))
        self.assertEqual(result, candidate(probs, dirty, cutoff, "residual", "v1"))
        alt = candidate([0.62, 0.24, 0.14], rows, cutoff, "residual", "v1")
        self.assertEqual(alt["frozen_params"], result["frozen_params"])
        self.assertNotEqual(alt["va_mondrian_logit_shift"], shift)
        market_only = candidate(probs, dirty, cutoff, "market", "v1")
        self.assertTrue(market_only["available"])
        self.assertGreater(market_only["va_mondrian_logit_shift"][0], 0)
        self.assertEqual(market_only, candidate(probs, market, cutoff, "market", "v1"))

    def test_va_oos_rejects_mismatched_unproven_and_late_records(self) -> None:
        candidate = _MOD.ConformalEngine.calibration_candidate
        rows = self._oos_rows()
        cutoff = "2026-12-01T12:00:00+08:00"
        probs = [0.43, 0.34, 0.23]
        for patch in ({"oos": False}, {"oos": "true"}, {"eligible": None}, {"score_source": "market"},
                      {"known_answer_replay": True}, {"strategy_version": "v2"}, {"train_until": None},
                      {"train_until": "2026-11-30T00:00:00+08:00"}, {"cutoff_time": None},
                      {"result_available_at": None}, {"result_available_at": "2026-12-01T09:00:01+08:00"}):
            with self.subTest(patch=patch):
                bad = [dict(r, **patch) for r in rows]
                result = candidate(probs, bad, cutoff, "residual", "v1")
                self.assertFalse(result["available"])
                self.assertEqual(result["n_cal"], 0)
                self.assertTrue(result["reason"])
                self.assertEqual(result["va_mondrian_logit_shift"], [0.0] * 3)
        short = candidate(probs, rows[:55], cutoff, "residual", "v1")
        self.assertFalse(short["available"])
        self.assertIsNotNone(short["diagnostics"]["intervals_1x2"])
        self.assertEqual(short["va_mondrian_logit_shift"], [0.0] * 3)
        self.assertFalse(candidate([math.inf, 0.4, 0.6], rows, cutoff, "residual", "v1")["available"])
        future = dict(rows[0], match_id="late", result_available_at="2026-12-01T09:00:01+08:00")
        baseline = candidate(probs, rows, cutoff, "residual", "v1")
        for outcome in "HDA":
            self.assertEqual(baseline, candidate(probs, rows + [dict(future, outcome=outcome)], cutoff, "residual", "v1"))

    def test_unhelpful_inner_calibration_stays_zero_despite_historical_grants(self) -> None:
        rows = [dict(r, eligible=True, outcome="D" if i < 50 else "H")
                for i, r in enumerate(self._oos_rows())]
        result = _MOD.ConformalEngine.calibration_candidate(
            rows[0]["probs"], rows, "2026-12-01T12:00:00+08:00", "residual", "v1")
        self.assertEqual(result["diagnostics"]["eligible_count"], len(rows))
        self.assertFalse(result["available"])
        self.assertEqual(result["reason"], "ZERO_CALIBRATION_WEIGHT")
        self.assertEqual(result["frozen_params"]["reliability"], 0.0)
        self.assertEqual(result["va_mondrian_logit_shift"], [0.0] * 3)

    def test_va_inner_folds_use_prediction_cutoff_and_first_known_result(self) -> None:
        rows = self._oos_rows(60)
        rows[49]["result_available_at"] = "2026-10-26T12:00:01+08:00"
        self.assertEqual(_MOD.ConformalEngine._rolling_va_causal_eval(rows, 50), (9, None, None))
        rows[49]["result_available_at"] = "2026-10-26T04:00:00Z"
        self.assertEqual(_MOD.ConformalEngine._rolling_va_causal_eval(rows, 50)[0], 10)
        rows[50]["cutoff_time"] = "2026-10-26T14:59:59+08:00"
        self.assertEqual(_MOD.ConformalEngine._rolling_va_causal_eval(rows, 50), (9, None, None))

    def test_ledger_preserves_source_and_first_available_time_and_isolates_aci(self) -> None:
        engine = _MOD.ConformalEngine
        rows = self._oos_rows(23, "market")
        rows[20].update(result_available_at="2026-12-01T09:00:01+08:00", frozen_prediction_set=["H"])
        rows[21]["result_available_at"] = None
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "cal.jsonl"
            engine.record_outcomes(rows + self._oos_rows(23), str(ledger))
            rerun = dict(rows[20], result_available_at="2026-10-11T20:00:00+08:00")
            self.assertEqual(engine.record_outcomes([rerun], str(ledger))["added_count"], 0)
            stored, err = engine.load_ledger(ledger)
            self.assertIsNone(err)
            self.assertEqual(len(stored), 46)
            market = [r for r in stored if r["score_source"] == "market"]
            for key in ("cutoff_time", "result_available_at", "strategy_version", "oos", "eligible", "train_until"):
                self.assertEqual(market[20][key], rows[20][key])
            self.assertEqual(market[22]["alpha_used"], 0.2)
            result = engine.predict_1x2([0.43, 0.34, 0.23], "2026-12-01T12:00:00+08:00", ledger_path=str(ledger))
            self.assertEqual(result["n_cal"], 21)
            self.assertFalse(result["venn_abers"]["va_primary_feedback_eligible"])

    def test_predict_1x2_pools_legacy_and_versioned_market_streams_only(self) -> None:
        engine = _MOD.ConformalEngine
        legacy_rows = self._make_records(45)
        for i, r in enumerate(legacy_rows):
            r["match_id"] = f"legacy_{i}"
        v3_market = self._oos_rows(10, "market")
        for i, r in enumerate(v3_market):
            dt = datetime(2026, 12, 1 + i, 18, 0, tzinfo=timezone(timedelta(hours=8)))
            r["match_id"] = f"v3_{i}"
            r["strategy_version"] = "primary-1x2-v3"
            r["sales_date"] = dt.strftime("%Y-%m-%d")
            r["kickoff_at"] = dt.isoformat()
            r["cutoff_time"] = (dt - timedelta(hours=3)).isoformat()
            r["result_available_at"] = (dt + timedelta(hours=2)).isoformat()
        v3_resid = self._oos_rows(10, "residual")
        for i, r in enumerate(v3_resid):
            dt = datetime(2026, 12, 1 + i, 18, 0, tzinfo=timezone(timedelta(hours=8)))
            r["match_id"] = f"res_{i}"
            r["strategy_version"] = "primary-1x2-v3"
            r["sales_date"] = dt.strftime("%Y-%m-%d")
            r["kickoff_at"] = dt.isoformat()
            r["cutoff_time"] = (dt - timedelta(hours=3)).isoformat()
            r["result_available_at"] = (dt + timedelta(hours=2)).isoformat()
        # Duplicate match_id across legacy and v3 must deduplicate to 1 match
        dup_v3 = dict(v3_market[0], match_id="legacy_0")
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "cal.jsonl"
            engine.record_outcomes(legacy_rows + v3_market + [dup_v3] + v3_resid, str(ledger))
            res = engine.predict_1x2([0.45, 0.28, 0.27], "2026-12-20T12:00:00+08:00", ledger_path=str(ledger))
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["n_cal"], 55)
            self.assertEqual(res["venn_abers"]["status"], "ok")

    def test_bootstrap_preserves_clocks_and_oos_streams(self) -> None:
        from unittest.mock import patch

        engine = _MOD.ConformalEngine
        records = self._make_records(2)
        first = records[0]
        frozen = self._oos_rows(1)[0]
        cards = [(r["match_id"], r["sales_date"], datetime.fromisoformat(r["kickoff_at"]),
                  datetime.fromisoformat(r["cutoff_time"]), {"league": r["league"]}, {},
                  {"data_ref": {"odds_cutoff": r["cutoff_time"]}}, r["probs"], r["outcome"]) for r in records]
        with tempfile.TemporaryDirectory() as td, patch.object(engine, "_iter_settled_prematch_cards", return_value=cards):
            ledger = pathlib.Path(td) / "cal.jsonl"
            engine.record_outcomes([first, frozen], str(ledger))
            self.assertEqual(engine.bootstrap_from_repo(td, str(ledger))[0], 3)
            rows, err = engine.load_ledger(ledger)
            self.assertIsNone(err)
            by_key = {engine._record_key(r): r for r in rows}
            self.assertEqual(by_key[engine._record_key(frozen)]["probs"], frozen["probs"])
            self.assertEqual(by_key[engine._record_key(first)]["result_available_at"], first["result_available_at"])
            new = by_key[engine._record_key(records[1])]
            self.assertEqual(new["cutoff_time"], records[1]["cutoff_time"])
            self.assertNotIn("oos", new)
            self.assertIsNone(new["result_available_at"])
            engine.bootstrap_from_repo(td, str(ledger))
            self.assertEqual(engine.load_ledger(ledger)[0], rows)

    def test_new_version_cannot_backdate_a_known_label(self) -> None:
        engine = _MOD.ConformalEngine
        record = self._oos_rows(1)[0]
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "cal.jsonl"
            engine.record_outcomes([record], str(ledger))
            early = dict(record, strategy_version="v2", result_available_at=record["kickoff_at"])
            engine.record_outcomes([early], str(ledger))
            rows, err = engine.load_ledger(ledger)
            self.assertIsNone(err)
            self.assertEqual([r["result_available_at"] for r in rows], [record["result_available_at"]] * 2)

    def test_diagnostic_state_checks_result_clock_and_never_self_authorizes(self) -> None:
        engine = _MOD.ConformalEngine
        p = [0.430000111, 0.339999889, 0.23]
        cutoff = "2026-12-01T12:00:00+08:00"
        with tempfile.TemporaryDirectory() as td:
            ledger = str(pathlib.Path(td) / "cal.jsonl")
            self.assertEqual(engine.predict_1x2(p, cutoff_sales_date="2026-12-01", ledger_path=ledger)
                             ["error"]["error_code"], "MISSING_CUTOFF")
            state = pathlib.Path(td) / "state.json"
            for result_at in (None, "2026-12-01T09:00:01+08:00", "2026-12-01T06:59:59+08:00"):
                with self.subTest(result_at=result_at):
                    state.write_text(json.dumps({"max_kickoff_at": "2026-12-01T07:00:00+08:00",
                                                 "max_result_available_at": result_at,
                                                 "residual_feedback_eligible": True}), encoding="utf-8")
                    model = engine.predict_1x2(p, cutoff, ledger_path=ledger, market_features={},
                                               residual_state_path=str(state))["residual_model"]
                    self.assertEqual(model["status"], "causal_cutoff_fallback")
                    self.assertEqual(model["residual_health_state"], (
                        "MISSING_RESULT_CLOCK" if result_at is None else
                        "CLOCK_MISMATCH" if "06:59" in result_at else "CAUSAL_CUTOFF_EXCEEDED"))
                    self.assertFalse(model["residual_feedback_eligible"])
                    self.assertEqual(model["residual_probs"], p)

    def test_versioned_scores_require_explicit_source_and_version(self) -> None:
        engine = _MOD.ConformalEngine
        rows = self._oos_rows(3)
        del rows[0]["score_source"]
        rows[1]["strategy_version"] = 1
        rows[2]["strategy_version"] = " "
        with tempfile.TemporaryDirectory() as td:
            result = engine.record_outcomes(rows, str(pathlib.Path(td) / "cal.jsonl"))
            self.assertEqual(result["added_count"], 0)
            self.assertEqual([r["reason"] for r in result["skipped"]], ["INVALID_OOS_SCORE"] * 3)

    def test_happy_path_sets_and_venn_abers_bounds(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            # 70% home hits (score 0.25) + 30% draw upsets (score 0.72): even if ACI rises to 0.28, q_hat=0.72
            recs = self._make_records(
                60,
                probs_fn=lambda i: [0.75, 0.15, 0.10] if (i % 10) < 7 else [0.52, 0.28, 0.20],
                outcome_fn=lambda i: "H" if (i % 10) < 7 else "D",
            )
            rec_res = _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            self.assertEqual(rec_res["status"], "ok")
            self.assertEqual(rec_res["added_count"], 60)

            cutoff = "2026-12-01T12:00:00+08:00"
            hi = _MOD.conformal_predict_1x2([0.74, 0.16, 0.10], cutoff_time=cutoff, ledger_path=str(ledger))
            self.assertEqual(hi["status"], "ok")
            self.assertEqual(hi["n_cal"], 60)
            self.assertEqual(hi["set_size"], 1)
            self.assertEqual(hi["tier"], "HIGH_CONVICTION")
            self.assertEqual(hi["venn_abers"]["status"], "ok")
            for c in ("H", "D", "A"):
                lo, up = hi["venn_abers"]["intervals_1x2"][c]
                self.assertTrue(0.0 < lo <= up < 1.0)

            chaos = _MOD.conformal_predict_1x2([0.35, 0.34, 0.31], cutoff_time=cutoff, ledger_path=str(ledger))
            self.assertEqual(chaos["set_size"], 3)
            self.assertEqual(chaos["tier"], "HIGH_ENTROPY_NO_PARLAY")

    def test_strict_causal_cutoff_blocks_future_leakage(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            recs = self._make_records(25, outcome_fn=lambda i: "H")
            # Add future / same-day <3h upset records with huge LAC score 0.96
            recs.append({
                "match_id": "3999001",
                "sales_date": "2026-10-20",
                "kickoff_at": "2026-10-20T20:00:00+08:00",
                "cutoff_time": "2026-10-20T17:00:00+08:00",
                "result_available_at": "2026-10-20T22:00:00+08:00",
                "league": "测试甲",
                "probs": [0.90, 0.06, 0.04],
                "outcome": "A",
                "source_card": "data/2026-10-20/cards/3999001.yaml",
            })
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            # Cutoff 18:00 is only 2h before 20:00 kickoff -> 3999001 must be excluded!
            res = _MOD.conformal_predict_1x2(
                [0.64, 0.21, 0.15],
                cutoff_time="2026-10-20T18:00:00+08:00",
                ledger_path=str(ledger),
            )
            self.assertEqual(res["n_cal"], 25)
            self.assertLess(res["q_hat_lac"], 0.50)

    def test_rejects_relative_ledger_path_without_env(self) -> None:
        old_env = _MOD.os.environ.pop("SPORTS_MATH_CONFORMAL_LEDGER", None)
        try:
            res = _MOD.conformal_predict_1x2(
                [0.60, 0.25, 0.15],
                cutoff_time="2026-11-26T12:00:00+08:00",
                ledger_path="data/conformal_calibration.jsonl",
            )
            self.assertEqual(res["status"], "error")
            self.assertEqual(res["error"]["error_code"], "INVALID_LEDGER_PATH")
        finally:
            if old_env is not None:
                _MOD.os.environ["SPORTS_MATH_CONFORMAL_LEDGER"] = old_env

    def test_small_sample_returns_insufficient_calibration(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            _MOD.conformal_record_outcomes(self._make_records(19), ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.60, 0.25, 0.15],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            self.assertEqual(res["status"], "insufficient_calibration")
            self.assertEqual(res["n_cal"], 19)
            self.assertIsNone(res["set_size"])
            self.assertIsNone(res["q_hat_lac"])
            lines = [json.loads(l) for l in ledger.read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertTrue(all(r["covered_lac"] is None for r in lines))

    def test_mondrian_draw_under_coverage_alert(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            # 15 early draws (high LAC 0.84) followed by 85 home wins (low LAC 0.20) -> q_hat=0.20 misses all draws
            recs = self._make_records(
                100,
                probs_fn=lambda i: [0.80, 0.16, 0.04],
                outcome_fn=lambda i: "D" if i < 15 else "H",
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.60, 0.25, 0.15],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["mondrian"]["class_counts"]["D"], 15)
            self.assertTrue(res["mondrian"]["draw_under_coverage_alert"])
            self.assertAlmostEqual(res["mondrian"]["q_hat_draw"], 0.84, places=4)
            self.assertTrue(res["mondrian"]["mondrian_draw_repaired"])
            self.assertIn("D", res["prediction_set"])

    def test_idempotent_recording_replay_guard_and_aci_floor(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            recs = self._make_records(20, outcome_fn=lambda i: "H")
            r1 = _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            self.assertEqual(r1["added_count"], 20)
            # Duplicate call + known_answer_replay item
            dup = _MOD.conformal_record_outcomes(
                [recs[0], {**recs[0], "match_id": "3999999", "known_answer_replay": True}],
                ledger_path=str(ledger),
            )
            self.assertEqual(dup["added_count"], 0)
            self.assertEqual(len(dup["skipped"]), 2)

            # Feed 6 straight misses with frozen prediction_set=["H"] out-of-order -> alpha_t hits floor 0.10 cleanly
            misses = self._make_records(6, outcome_fn=lambda i: "A")
            for idx, m in enumerate(misses):
                dt = datetime(2026, 11, 20 + idx, 20, 0, tzinfo=timezone(timedelta(hours=8)))
                m["match_id"] = str(3500000 + idx)
                m["sales_date"] = dt.strftime("%Y-%m-%d")
                m["kickoff_at"] = dt.isoformat()
                m["cutoff_time"] = (dt - timedelta(hours=3)).isoformat()
                m["result_available_at"] = (dt + timedelta(hours=2)).isoformat()
                m["probs"] = [0.85, 0.10, 0.05]
                m["prediction_set"] = ["H"]
            res_miss = _MOD.conformal_record_outcomes(list(reversed(misses)), ledger_path=str(ledger))
            self.assertEqual(res_miss["added_count"], 6)
            self.assertEqual(res_miss["latest_alpha_t"], 0.10)
            ok, vmsg = _MOD.ConformalEngine.verify_ledger_file(str(ledger), min_rows=26)
            self.assertTrue(ok, vmsg)

    def test_p2_conformal_hardening_guards_and_alpha_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            recs = self._make_records(25, outcome_fn=lambda i: "A")
            r0 = _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            self.assertEqual(r0["added_count"], 25)

            # Reject truthy-string replay, missing/malformed/non-prematch cutoff, bool/nan alpha_t
            base_rec = dict(recs[0])
            bad_cases = [
                {**base_rec, "match_id": "3991001", "known_answer_replay": "true"},
                {**base_rec, "match_id": "3991002", "cutoff_time": ""},
                {**base_rec, "match_id": "3991003", "cutoff_time": "not-a-date"},
                {**base_rec, "match_id": "3991004", "cutoff_time": base_rec["kickoff_at"]},
                {**base_rec, "match_id": "3991005", "alpha_t": True},
                {**base_rec, "match_id": "3991006", "alpha_t": float("nan")},
            ]
            bad_res = _MOD.conformal_record_outcomes(bad_cases, ledger_path=str(ledger))
            self.assertEqual(bad_res["added_count"], 0)
            self.assertEqual(len(bad_res["skipped"]), 6)
            reasons = {x["match_id"]: x["reason"] for x in bad_res["skipped"]}
            self.assertEqual(reasons["3991001"], "KNOWN_ANSWER_REPLAY_REJECTED")
            self.assertEqual(reasons["3991002"], "MISSING_OR_INVALID_CUTOFF")
            self.assertEqual(reasons["3991003"], "MISSING_OR_INVALID_CUTOFF")
            self.assertEqual(reasons["3991004"], "NON_PREMATCH_CUTOFF")
            self.assertEqual(reasons["3991005"], "INVALID_ALPHA_T")
            self.assertEqual(reasons["3991006"], "INVALID_ALPHA_T")

            # Stored ledger rows have alpha_target=0.20 and alpha_next=0.10 (5 straight misses),
            # so calling predict_1x2 with non-default alpha=0.12 must NOT silently adopt alpha_next=0.10.
            custom = _MOD.conformal_predict_1x2(
                [0.60, 0.25, 0.15],
                cutoff_time="2026-12-01T12:00:00+08:00",
                alpha=0.12,
                ledger_path=str(ledger),
            )
            self.assertEqual(custom["status"], "ok")
            self.assertAlmostEqual(custom["alpha_target"], 0.12, places=6)
            self.assertAlmostEqual(custom["alpha_t"], 0.12, places=6)

    def test_venn_abers_overlap_false_on_clear_favorite_separation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            recs = self._make_records(
                60,
                probs_fn=lambda i: [0.78, 0.14, 0.08] if (i % 5) != 0 else [0.35, 0.35, 0.30],
                outcome_fn=lambda i: "H" if (i % 5) != 0 else ("D" if (i % 10) == 0 else "A"),
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.78, 0.14, 0.08],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            va = res["venn_abers"]
            self.assertEqual(va["status"], "ok")
            self.assertEqual(va["top1_class"], "H")
            self.assertIn(va["max_other_hi_class"], ("D", "A"))
            self.assertGreater(va["top1_lo_vs_other_max_hi_gap"], 0.0)
            self.assertFalse(va["top1_lo_vs_other_max_hi_overlap"])

    def test_venn_abers_overlap_true_catches_top3_hi_inversion(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            # Construct a ledger where raw top3 ('D', p=0.25) hits often (high calibrated hi_D),
            # raw top2 ('A', p=0.30) rarely hits (low calibrated hi_A), and top1 ('H', p=0.45) has lo_H <= hi_D.
            recs = self._make_records(
                60,
                probs_fn=lambda i: [0.45, 0.25, 0.30],
                outcome_fn=lambda i: "H" if (i % 10) < 4 else ("D" if (i % 10) < 9 else "A"),
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.45, 0.25, 0.30],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            va = res["venn_abers"]
            self.assertEqual(va["status"], "ok")
            self.assertEqual(va["top1_class"], "H")
            self.assertGreater(va["intervals_1x2"]["D"][1], va["intervals_1x2"]["A"][1])
            self.assertEqual(va["max_other_hi_class"], "D")
            self.assertLessEqual(va["top1_lo_vs_other_max_hi_gap"], 0.0)
            self.assertTrue(va["top1_lo_vs_other_max_hi_overlap"])

    def test_venn_abers_unready_sets_overlap_fields_to_none(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            _MOD.conformal_record_outcomes(self._make_records(25), ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.64, 0.21, 0.15],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            va = res["venn_abers"]
            self.assertEqual(va["status"], "unready")
            self.assertIsNone(va["top1_class"])
            self.assertIsNone(va["max_other_hi_class"])
            self.assertIsNone(va["top1_lo_vs_other_max_hi_gap"])
            self.assertIsNone(va["top1_lo_vs_other_max_hi_overlap"])
            self.assertIsNone(va["runner_up_class"])
            self.assertIsNone(va["runner_up_strict_dominance"])
            self.assertIsNone(va["runner_up_overlap"])
            self.assertIsNone(va["runner_up_vs_raw_second_reversal"])

    def test_mondrian_z_test_catches_71pct_deficit_at_alpha_14(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            # 76 rows: 21 draws (15 covered with s=0.70, 6 missed with s=0.84) + 55 home wins (s=0.25)
            # At alpha=0.14 (p0=0.86), q_hat=0.70 -> D_cov = 15/21 = 0.7143, z = -1.924 <= -1.6449 -> alert True
            recs = self._make_records(
                76,
                probs_fn=lambda i: (
                    [0.70, 0.16, 0.14] if i < 6 else ([0.50, 0.30, 0.20] if i < 21 else [0.75, 0.15, 0.10])
                ),
                outcome_fn=lambda i: "D" if i < 21 else "H",
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.50, 0.25, 0.25],
                cutoff_time="2026-12-01T12:00:00+08:00",
                alpha=0.14,
                ledger_path=str(ledger),
            )
            m = res["mondrian"]
            self.assertEqual(m["class_counts"]["D"], 21)
            self.assertAlmostEqual(m["class_cov"]["D"], 15 / 21, places=4)
            self.assertIsNotNone(m["draw_under_coverage_z"])
            self.assertLessEqual(m["draw_under_coverage_z"], -1.644854)
            self.assertTrue(m["draw_under_coverage_alert"])

    def test_mondrian_z_test_quiet_on_healthy_83pct_at_alpha_10(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            # 84 rows: 24 draws (20 covered with s=0.70, 4 missed with s=0.85) + 60 home wins (s=0.25)
            # At alpha=0.10 (p0=0.90), q_hat=0.70 -> D_cov = 20/24 = 0.8333, z = -1.0887 > -1.6449 -> alert False
            recs = self._make_records(
                84,
                probs_fn=lambda i: (
                    [0.70, 0.15, 0.15] if i < 4 else ([0.50, 0.30, 0.20] if i < 24 else [0.75, 0.15, 0.10])
                ),
                outcome_fn=lambda i: "D" if i < 24 else "H",
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.50, 0.25, 0.25],
                cutoff_time="2026-12-01T12:00:00+08:00",
                alpha=0.10,
                ledger_path=str(ledger),
            )
            m = res["mondrian"]
            self.assertEqual(m["class_counts"]["D"], 24)
            self.assertAlmostEqual(m["class_cov"]["D"], 20 / 24, places=4)
            self.assertGreater(m["draw_under_coverage_z"], -1.644854)
            self.assertFalse(m["draw_under_coverage_alert"])

    def test_mondrian_z_test_none_on_small_draw_sample_and_insufficient_cal(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger_small = pathlib.Path(td) / "small_d.jsonl"
            recs = self._make_records(
                30,
                probs_fn=lambda i: [0.80, 0.15, 0.05],
                outcome_fn=lambda i: "D" if i < 14 else "H",
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger_small))
            r_small = _MOD.conformal_predict_1x2(
                [0.60, 0.25, 0.15],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_small),
            )
            self.assertIsNone(r_small["mondrian"]["draw_under_coverage_z"])
            self.assertFalse(r_small["mondrian"]["draw_under_coverage_alert"])

    def test_mondrian_z_test_none_on_insufficient_calibration(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger_insuff = pathlib.Path(td) / "insuff.jsonl"
            _MOD.conformal_record_outcomes(self._make_records(10), ledger_path=str(ledger_insuff))
            r_insuff = _MOD.conformal_predict_1x2(
                [0.60, 0.25, 0.15],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_insuff),
            )
            self.assertEqual(r_insuff["status"], "insufficient_calibration")
            self.assertIn("draw_under_coverage_z", r_insuff["mondrian"])
            self.assertIsNone(r_insuff["mondrian"]["draw_under_coverage_z"])
            self.assertIsNone(r_insuff["venn_abers"]["runner_up_class"])

    def test_venn_abers_runner_up_strict_dominance_and_raw_reversal(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            # Raw probs [0.54, 0.21, 0.25] has raw_second='A', but ledger has frequent D (30%) and rare A (5%)
            recs = self._make_records(
                60,
                probs_fn=lambda i: [0.54, 0.21, 0.25],
                outcome_fn=lambda i: "H" if (i % 20) < 13 else ("D" if (i % 20) < 19 else "A"),
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.54, 0.21, 0.25],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            va = res["venn_abers"]
            self.assertEqual(va["status"], "ok")
            self.assertEqual(va["top1_class"], "H")
            self.assertEqual(va["runner_up_class"], "D")
            self.assertTrue(va["runner_up_strict_dominance"])
            self.assertFalse(va["runner_up_overlap"])
            self.assertTrue(va["runner_up_vs_raw_second_reversal"])

    def test_venn_abers_runner_up_negative_control_keeps_away_above_draw(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "ledger.jsonl"
            # Raw probs [0.42, 0.25, 0.33] has raw_second='A', and ledger also realizes A (35%) > D (20%)
            recs = self._make_records(
                60,
                probs_fn=lambda i: [0.42, 0.25, 0.33],
                outcome_fn=lambda i: "H" if (i % 20) < 9 else ("A" if (i % 20) < 16 else "D"),
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.42, 0.25, 0.33],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            va = res["venn_abers"]
            self.assertEqual(va["status"], "ok")
            self.assertEqual(va["top1_class"], "H")
            self.assertEqual(va["runner_up_class"], "A")
            self.assertTrue(va["runner_up_strict_dominance"])
            self.assertFalse(va["runner_up_overlap"])
            self.assertFalse(va["runner_up_vs_raw_second_reversal"])

    def test_venn_abers_runner_up_overlap_and_identical_interval_tie_break(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "overlap.jsonl"
            # Symmetric D/A realization (15/60 each) yields identical PAV intervals for D and A:
            # midpoint tie must fall back to raw norm_probs (raw_second='A', reversal=False)
            recs = self._make_records(
                60,
                probs_fn=lambda i: [0.50, 0.22, 0.28],
                outcome_fn=lambda i: "H" if (i % 4) < 2 else ("D" if (i % 4) == 2 else "A"),
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.50, 0.22, 0.28],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            va = res["venn_abers"]
            self.assertEqual(va["status"], "ok")
            self.assertEqual(va["runner_up_class"], "A")
            self.assertFalse(va["runner_up_strict_dominance"])
            self.assertTrue(va["runner_up_overlap"])
            self.assertFalse(va["runner_up_vs_raw_second_reversal"])

    def test_mondrian_z_test_uses_aci_adapted_alpha_t_and_zero_draw_guard(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # 1) Zero draws in a ready calibration window -> draw_z is None, alert is False
            ledger_zero = pathlib.Path(td) / "zero_draw.jsonl"
            recs_zero = self._make_records(
                25,
                probs_fn=lambda i: [0.65, 0.15, 0.20],
                outcome_fn=lambda i: "H" if i % 3 != 0 else "A",
            )
            _MOD.conformal_record_outcomes(recs_zero, ledger_path=str(ledger_zero))
            r_zero = _MOD.conformal_predict_1x2(
                [0.65, 0.15, 0.20],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_zero),
            )
            self.assertEqual(r_zero["status"], "ok")
            self.assertEqual(r_zero["mondrian"]["class_counts"]["D"], 0)
            self.assertIsNone(r_zero["mondrian"]["draw_under_coverage_z"])
            self.assertFalse(r_zero["mondrian"]["draw_under_coverage_alert"])

            # 2) Default alpha=0.20 reads ACI-adapted alpha_t from causal_rows[-1]['alpha_next']
            ledger_aci = pathlib.Path(td) / "aci.jsonl"
            recs_aci = self._make_records(
                40,
                probs_fn=lambda i: [0.60, 0.15, 0.25] if i < 20 else [0.55, 0.25, 0.20],
                outcome_fn=lambda i: "D" if i % 2 == 0 else "H",
            )
            _MOD.conformal_record_outcomes(recs_aci, ledger_path=str(ledger_aci))
            r_aci = _MOD.conformal_predict_1x2(
                [0.55, 0.25, 0.20],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_aci),
            )
            self.assertEqual(r_aci["status"], "ok")
            self.assertNotEqual(r_aci["alpha_t"], 0.20)
            self.assertIsNotNone(r_aci["mondrian"]["draw_under_coverage_z"])

    def test_va_unsmoothed_extreme_favorite_no_singleton_wall(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "extreme_fav.jsonl"
            # 60 causal matches spanning away-favorite bins up to 0.85; test extreme favorite 0.93
            recs = self._make_records(
                60,
                probs_fn=lambda i: (
                    [0.05, 0.10, 0.85]
                    if (i % 4) == 0
                    else ([0.15, 0.20, 0.65] if (i % 4) in (1, 2) else [0.55, 0.25, 0.20])
                ),
                outcome_fn=lambda i: (
                    "A"
                    if (i % 4) == 0
                    else (
                        ("A" if (i % 12) != 1 else "D")
                        if (i % 4) in (1, 2)
                        else ("H" if (i % 8) == 3 else "D")
                    )
                ),
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.015, 0.055, 0.93],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            va = res["venn_abers"]
            self.assertEqual(va["status"], "ok")
            self.assertAlmostEqual(sum(va["va_calibrated_probs"]), 1.0, delta=1e-5)
            # Unsmoothed Vovk-Petej avoids Laplace 2/3 singleton wall (~0.52 normalized)
            self.assertGreater(va["va_calibrated_probs"][2], 0.80)
            self.assertEqual(va["top1_class"], "A")
            self.assertEqual(va["va_top1_class"], "A")
            self.assertFalse(va["va_top1_vs_raw_top1_reversal"])
            self.assertTrue(va["va_strict_top1_dominance"])
            self.assertGreater(va["va_top1_margin"], 0.60)
            self.assertGreaterEqual(va["va_interval_width_max"], 0.0)
            self.assertLessEqual(va["va_interval_width_max"], 1.0)
            # Backward-compatible Laplace intervals_1x2 still strictly inside (0, 1)
            for c in ("H", "D", "A"):
                lo, hi = va["intervals_1x2"][c]
                self.assertTrue(0.0 < lo <= hi < 1.0)

    def test_va_unsmoothed_reversal_is_diagnostic_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "reversal.jsonl"
            # Systematically overestimates H (0.43) and underestimates D (0.34): realized 20% H, 60% D, 20% A
            recs = self._make_records(
                70,
                probs_fn=lambda i: [0.43, 0.34, 0.23],
                outcome_fn=lambda i: "D" if (i % 5) in (0, 1, 2) else ("H" if (i % 5) == 3 else "A"),
            )
            _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.43, 0.34, 0.23],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            va = res["venn_abers"]
            self.assertEqual(va["status"], "ok")
            self.assertAlmostEqual(sum(va["va_calibrated_probs"]), 1.0, delta=1e-5)
            self.assertEqual(va["top1_class"], "H")
            self.assertEqual(va["va_top1_class"], "D")
            self.assertTrue(va["va_top1_vs_raw_top1_reversal"])
            self.assertEqual(va["n_rolling_eval"], 20)
            self.assertIsNotNone(va["va_rolling_brier_delta"])
            self.assertIsNotNone(va["va_rolling_logloss_delta"])
            self.assertLessEqual(va["va_rolling_brier_delta"], 0.0)
            self.assertLessEqual(va["va_rolling_logloss_delta"], 0.0)
            self.assertTrue(va["va_strict_top1_dominance"])
            self.assertFalse(va["va_primary_feedback_eligible"])  # Only the published evaluation can authorize.

    def test_va_self_gate_protective_lock_brier_and_logloss_degradation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # 1) Perfectly calibrated market: realized frequencies match stated probs exactly in every 10-match cycle
            # By strict propriety of Brier/LogLoss, finite-sample 1D PAV perturbation degrades Brier (> 0) -> locked False
            ledger_brier = pathlib.Path(td) / "calibrated_brier.jsonl"
            cycle_outcomes = ["H", "H", "H", "H", "H", "D", "D", "D", "A", "A"]  # 50% H, 30% D, 20% A
            recs_cal = self._make_records(
                60,
                probs_fn=lambda i: [0.50, 0.30, 0.20],
                outcome_fn=lambda i: cycle_outcomes[i % 10],
            )
            _MOD.conformal_record_outcomes(recs_cal, ledger_path=str(ledger_brier))
            res_brier = _MOD.conformal_predict_1x2(
                [0.50, 0.30, 0.20],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_brier),
            )
            va_b = res_brier["venn_abers"]
            self.assertEqual(va_b["status"], "ok")
            self.assertEqual(va_b["n_rolling_eval"], 10)
            self.assertGreater(va_b["va_rolling_brier_delta"], 0.0)
            self.assertFalse(va_b["va_primary_feedback_eligible"])

            # 2) LogLoss degrades (> 0) even when Brier improves (<= 0) -> protective lock must still hold
            ledger_ll = pathlib.Path(td) / "logloss_degrades.jsonl"
            # First 50 rows: 49 H, 1 D, 0 A at [0.60, 0.15, 0.25] -> VA drives p(A) near ~0.019
            # Eval rows 50..59: 8 H + 2 A -> VA improves Brier on H (<= 0) but degrades LogLoss (> 0) on rare A upsets
            recs_ll = self._make_records(
                60,
                probs_fn=lambda i: [0.60, 0.15, 0.25],
                outcome_fn=lambda i: (
                    ("D" if i == 0 else "H")
                    if i < 50
                    else ("A" if i in (50, 55) else "H")
                ),
            )
            _MOD.conformal_record_outcomes(recs_ll, ledger_path=str(ledger_ll))
            res_ll = _MOD.conformal_predict_1x2(
                [0.60, 0.15, 0.25],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_ll),
            )
            va_ll = res_ll["venn_abers"]
            self.assertEqual(va_ll["status"], "ok")
            self.assertEqual(va_ll["n_rolling_eval"], 10)
            self.assertTrue(va_ll["va_strict_top1_dominance"])
            self.assertLessEqual(va_ll["va_rolling_brier_delta"], 0.0)
            self.assertGreater(va_ll["va_rolling_logloss_delta"], 0.0)
            self.assertFalse(va_ll["va_primary_feedback_eligible"])

    def test_va_cold_start_invariance_n30(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "cold30.jsonl"
            _MOD.conformal_record_outcomes(self._make_records(30), ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                [0.64, 0.21, 0.15],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            va = res["venn_abers"]
            self.assertEqual(va["status"], "unready")
            self.assertIsNone(va["va_calibrated_probs"])
            self.assertIsNone(va["va_top1_class"])
            self.assertIsNone(va["va_top1_vs_raw_top1_reversal"])
            self.assertIsNone(va["va_top1_margin"])
            self.assertIsNone(va["va_interval_width_max"])
            self.assertIsNone(va["va_strict_top1_dominance"])
            self.assertIsNone(va["n_rolling_eval"])
            self.assertIsNone(va["va_rolling_brier_delta"])
            self.assertIsNone(va["va_rolling_logloss_delta"])
            self.assertFalse(va["va_primary_feedback_eligible"])

    def test_va_rolling_eval_boundary_under_10_and_strict_3h_causality(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # 1) n_cal = 59 -> n_rolling_eval = 9 < 10 -> deltas None, eligible False
            ledger_59 = pathlib.Path(td) / "n59.jsonl"
            recs_59 = self._make_records(
                59,
                probs_fn=lambda i: [0.43, 0.34, 0.23],
                outcome_fn=lambda i: "D" if (i % 5) in (0, 1, 2) else ("H" if (i % 5) == 3 else "A"),
            )
            _MOD.conformal_record_outcomes(recs_59, ledger_path=str(ledger_59))
            res_59 = _MOD.conformal_predict_1x2(
                [0.43, 0.34, 0.23],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_59),
            )
            va_59 = res_59["venn_abers"]
            self.assertEqual(va_59["status"], "ok")
            self.assertIsNotNone(va_59["va_calibrated_probs"])
            self.assertEqual(va_59["n_rolling_eval"], 9)
            self.assertIsNone(va_59["va_rolling_brier_delta"])
            self.assertIsNone(va_59["va_rolling_logloss_delta"])
            self.assertFalse(va_59["va_primary_feedback_eligible"])

            # 2) n_cal = 60 where last 12 matches share identical kickoff -> only 48 strict priors each -> n_rolling_eval = 0
            ledger_simul = pathlib.Path(td) / "simul.jsonl"
            recs_simul = self._make_records(
                60,
                probs_fn=lambda i: [0.43, 0.34, 0.23],
                outcome_fn=lambda i: "D" if (i % 5) in (0, 1, 2) else ("H" if (i % 5) == 3 else "A"),
            )
            same_ko = datetime(2026, 11, 15, 20, 0, tzinfo=timezone(timedelta(hours=8)))
            for idx in range(48, 60):
                recs_simul[idx]["sales_date"] = same_ko.strftime("%Y-%m-%d")
                recs_simul[idx]["kickoff_at"] = same_ko.isoformat()
                recs_simul[idx]["cutoff_time"] = (same_ko - timedelta(hours=3)).isoformat()
                recs_simul[idx]["result_available_at"] = (same_ko + timedelta(hours=2)).isoformat()
            _MOD.conformal_record_outcomes(recs_simul, ledger_path=str(ledger_simul))
            res_simul = _MOD.conformal_predict_1x2(
                [0.43, 0.34, 0.23],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_simul),
            )
            va_simul = res_simul["venn_abers"]
            self.assertEqual(va_simul["status"], "ok")
            self.assertEqual(va_simul["n_rolling_eval"], 0)
            self.assertIsNone(va_simul["va_rolling_brier_delta"])
            self.assertIsNone(va_simul["va_rolling_logloss_delta"])
            self.assertFalse(va_simul["va_primary_feedback_eligible"])

    def test_va_top1_tie_break_raw_probs_then_h_d_a(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # 1) VA gives identical calibrated prob for H (25/60) and D (25/60) -> tie-break by raw norm_probs picks D
            ledger_d = pathlib.Path(td) / "tiebreak_d.jsonl"
            recs_d = self._make_records(
                60,
                probs_fn=lambda i: [0.34, 0.38, 0.28],
                outcome_fn=lambda i: "H" if (i % 12) < 5 else ("D" if (i % 12) < 10 else "A"),
            )
            _MOD.conformal_record_outcomes(recs_d, ledger_path=str(ledger_d))
            res_d = _MOD.conformal_predict_1x2(
                [0.34, 0.38, 0.28],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_d),
            )
            va_d = res_d["venn_abers"]
            self.assertAlmostEqual(va_d["va_calibrated_probs"][0], va_d["va_calibrated_probs"][1], places=6)
            self.assertEqual(va_d["va_top1_class"], "D")
            self.assertEqual(va_d["va_top1_margin"], 0.0)
            self.assertFalse(va_d["va_top1_vs_raw_top1_reversal"])
            self.assertFalse(va_d["va_strict_top1_dominance"])
            self.assertFalse(va_d["va_primary_feedback_eligible"])

            # 2) Equal VA probs AND equal raw probs for H and D -> tie-break by H > D > A picks H
            ledger_h = pathlib.Path(td) / "tiebreak_h.jsonl"
            recs_h = self._make_records(
                60,
                probs_fn=lambda i: [0.38, 0.38, 0.24],
                outcome_fn=lambda i: "H" if (i % 12) < 5 else ("D" if (i % 12) < 10 else "A"),
            )
            _MOD.conformal_record_outcomes(recs_h, ledger_path=str(ledger_h))
            res_h = _MOD.conformal_predict_1x2(
                [0.38, 0.38, 0.24],
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger_h),
            )
            va_h = res_h["venn_abers"]
            self.assertAlmostEqual(va_h["va_calibrated_probs"][0], va_h["va_calibrated_probs"][1], places=6)
            self.assertEqual(va_h["va_top1_class"], "H")
            self.assertFalse(va_h["va_top1_vs_raw_top1_reversal"])


class TestBayesianTrackerEngine(unittest.TestCase):
    @staticmethod
    def _make_obs(
        entity_id: str,
        outcomes: list[int],
        p_baseline: float = 0.50,
        start_id: int = 3800000,
        entity_type: str | None = None,
        start_day: int = 1,
    ) -> list[dict]:
        base = datetime(2026, 10, start_day, 20, 0, tzinfo=timezone(timedelta(hours=8)))
        rows = []
        for idx, hit in enumerate(outcomes):
            dt = base + timedelta(days=idx)
            rec = {
                "match_id": str(start_id + idx),
                "sales_date": dt.strftime("%Y-%m-%d"),
                "kickoff_at": dt.isoformat(),
                "cutoff_time": (dt - timedelta(hours=3)).isoformat(),
                "result_available_at": (dt + timedelta(hours=2)).isoformat(),
                "entity_id": entity_id,
                "direction": "主胜",
                "p_baseline": p_baseline,
                "hit": hit,
                "source_card": f"data/{dt.strftime('%Y-%m-%d')}/cards/{start_id + idx}.yaml",
            }
            if entity_type is not None:
                rec["entity_type"] = entity_type
            rows.append(rec)
        return rows

    def test_exploration_scope_reaches_tracker(self) -> None:
        from unittest.mock import patch
        with patch.object(_MOD.BayesianTrackerEngine, 'select_playbooks', return_value={}) as select:
            _MOD.bayesian_select_playbooks(['H8'], mode='contextual_ts', confidence='LOW', high_conviction_eligible=False)
            self.assertEqual(select.call_args.kwargs['confidence'], 'LOW')
            self.assertIs(select.call_args.kwargs['high_conviction_eligible'], False)

    def test_beta_math_closed_forms(self) -> None:
        self.assertAlmostEqual(_MOD.regularized_incomplete_beta(0.3, 1.0, 5.0), 1.0 - (0.7 ** 5), places=9)
        self.assertAlmostEqual(_MOD.regularized_incomplete_beta(0.4, 4.0, 1.0), 0.4 ** 4, places=9)
        self.assertAlmostEqual(_MOD.regularized_incomplete_beta(0.5, 7.5, 7.5), 0.5, places=9)
        self.assertAlmostEqual(_MOD.beta_ppf(0.5, 7.5, 7.5), 0.5, places=9)

    def test_ae1_heavy_favorite_mirage_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes.jsonl"
            obs = self._make_obs("H9", [1, 1, 1, 1, 1], p_baseline=0.75)
            rec_res = _MOD.bayesian_record_outcomes(obs, ledger_path=str(ledger))
            self.assertEqual(rec_res["status"], "ok")
            self.assertEqual(rec_res["added_count"], 5)
            rep = _MOD.bayesian_health_report(ledger_path=str(ledger), entity_ids=["H9"])
            self.assertEqual(rep["status"], "ok")
            ent = rep["entities"][0]
            self.assertLess(ent["e_pos"], 2.0)
            self.assertEqual(ent["advisory_status"], "COLLECTING")

    def test_ae2_underdog_true_alpha_and_strong_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes.jsonl"
            obs = self._make_obs("H8", [1, 1, 0, 1, 1], p_baseline=0.30)
            _MOD.bayesian_record_outcomes(obs, ledger_path=str(ledger))
            rep = _MOD.bayesian_health_report(ledger_path=str(ledger), entity_ids=["H8"])
            ent = rep["entities"][0]
            self.assertGreaterEqual(ent["p_beat_market"], 0.90)
            self.assertGreaterEqual(ent["e_pos"], 5.0)
            self.assertEqual(ent["advisory_status"], "PROMOTE_RECOMMENDED")

            more = self._make_obs("H8", [1, 1], p_baseline=0.30, start_id=3800100, start_day=10)
            _MOD.bayesian_record_outcomes(more, ledger_path=str(ledger))
            rep2 = _MOD.bayesian_health_report(ledger_path=str(ledger), entity_ids=["H8"])
            self.assertGreaterEqual(rep2["entities"][0]["e_pos"], 20.0)
            self.assertEqual(rep2["entities"][0]["advisory_status"], "STRONG_EVIDENCE")

    def test_draft_deprecation_and_zero_obs_stale_review(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes.jsonl"
            obs = self._make_obs("H7", [0, 0, 0, 0, 0, 0], p_baseline=0.55)
            _MOD.bayesian_record_outcomes(obs, ledger_path=str(ledger))
            rep = _MOD.bayesian_health_report(
                ledger_path=str(ledger),
                entity_metadata={
                    "H1": {"entity_type": "draft", "stale_after": "2026-11-26T00:00:00Z"},
                    "H2": {"entity_type": "draft", "stale_after": "2026-12-10T00:00:00Z"},
                },
                as_of="2026-11-26T10:00:00+08:00",
            )
            by_id = {e["entity_id"]: e for e in rep["entities"]}
            self.assertGreaterEqual(by_id["H7"]["e_neg"], 5.0)
            self.assertGreaterEqual(by_id["H7"]["p_below_market"], 0.85)
            self.assertEqual(by_id["H7"]["advisory_status"], "DEPRECATE_RECOMMENDED")
            self.assertEqual(by_id["H1"]["n_obs"], 0)
            self.assertEqual(by_id["H1"]["advisory_status"], "STALE_REVIEW")
            self.assertEqual(by_id["H2"]["advisory_status"], "COLLECTING")

    def test_ae3_regime_drift_cusum_and_pure_decayed_branch(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes.jsonl"
            # 20 wins followed by 10 losses -> cusum_drift_e catches drift despite win cushion
            obs_cushion = self._make_obs(
                "playbooks/false-favorite-trap.md",
                ([1] * 20) + ([0] * 10),
                p_baseline=0.50,
            )
            # 15 consecutive misses -> decayed_p_below_market >= 0.90 branch directly
            obs_pure = self._make_obs(
                "playbooks/head-fake.md",
                [0] * 15,
                p_baseline=0.50,
                start_id=3900000,
            )
            _MOD.bayesian_record_outcomes(obs_cushion + obs_pure, ledger_path=str(ledger))
            rep = _MOD.bayesian_health_report(ledger_path=str(ledger))
            by_id = {e["entity_id"]: e for e in rep["entities"]}

            pb1 = by_id["playbooks/false-favorite-trap.md"]
            self.assertGreaterEqual(pb1["cusum_drift_e"], 8.0)
            self.assertGreater(pb1["decayed_p_below_market"], 0.50)
            self.assertEqual(pb1["advisory_status"], "DRIFT_ALERT")

            pb2 = by_id["playbooks/head-fake.md"]
            self.assertGreaterEqual(pb2["decayed_p_below_market"], 0.90)
            self.assertEqual(pb2["advisory_status"], "DRIFT_ALERT")

    def test_entity_normalization_idempotency_clamping_and_ae4_guards(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes.jsonl"
            obs = [
                {
                    "match_id": "3700001",
                    "sales_date": "2026-11-20",
                    "kickoff_at": "2026-11-20T20:00:00+08:00",
                    "cutoff_time": "2026-11-20T17:00:00+08:00",
                    "entity_id": "wiki/playbooks/07-false-favorite-trap.md#not",
                    "direction": "主胜",
                    "p_baseline": 0.995,  # clamped to 0.98
                    "hit": 1,
                    "source_card": "data/2026-11-20/cards/3700001.yaml",
                },
                {
                    "match_id": "3700001",
                    "sales_date": "2026-11-20",
                    "kickoff_at": "2026-11-20T20:00:00+08:00",
                    "cutoff_time": "2026-11-20T17:00:00+08:00",
                    "entity_id": "skills/deep-analysis/wiki/playbooks/false-favorite-trap.md",
                    "direction": "主胜",
                    "p_baseline": 0.80,
                    "hit": 1,
                    "source_card": "data/2026-11-20/cards/3700001.yaml",
                },
                {
                    "match_id": "3700002",
                    "sales_date": "2026-11-20",
                    "kickoff_at": "2026-11-20T22:00:00+08:00",
                    "cutoff_time": "2026-11-20T18:00:00+08:00",
                    "entity_id": "features/odds-timeseries-dynamics.md",
                    "direction": "客胜",
                    "p_baseline": 0.005,  # clamped to 0.02
                    "hit": 0,
                    "source_card": "data/2026-11-20/cards/3700002.yaml",
                },
                {
                    "match_id": "3700003",
                    "sales_date": "2026-11-20",
                    "kickoff_at": "2026-11-20T22:00:00+08:00",
                    "cutoff_time": "2026-11-20T18:00:00+08:00",
                    "entity_id": "portfolio:1x2_primary",
                    "direction": "主胜",
                    "p_baseline": 0.62,
                    "hit": 1,
                    "source_card": "data/2026-11-20/cards/3700003.yaml",
                },
                # Invalid AE4 cases
                {
                    "match_id": "3700004",
                    "sales_date": "2026-11-20",
                    "kickoff_at": "2026-11-20T22:00:00+08:00",
                    "cutoff_time": "2026-11-20T18:00:00+08:00",
                    "entity_id": "H1",
                    "direction": "主胜",
                    "p_baseline": 0.45,
                    "hit": 1,
                    "known_answer_replay": "true",
                },
                {
                    "match_id": "3700005",
                    "sales_date": "2026-11-20",
                    "kickoff_at": "2026-11-20T22:00:00+08:00",
                    "cutoff_time": "2026-11-20T22:00:00+08:00",
                    "entity_id": "H1",
                    "direction": "主胜",
                    "p_baseline": 0.45,
                    "hit": 1,
                },
                {
                    "match_id": "3700006",
                    "sales_date": "2026-11-20",
                    "kickoff_at": "2026-11-20T22:00:00+08:00",
                    "cutoff_time": "",
                    "entity_id": "H1",
                    "direction": "主胜",
                    "p_baseline": 0.45,
                    "hit": 1,
                },
                {
                    "match_id": "3700007",
                    "sales_date": "2026-11-20",
                    "kickoff_at": "2026-11-20T22:00:00+08:00",
                    "cutoff_time": "2026-11-20T18:00:00+08:00",
                    "entity_id": "H1",
                    "direction": "主胜",
                    "p_baseline": 1.0,
                    "hit": 1,
                },
            ]
            res = _MOD.bayesian_record_outcomes(obs, ledger_path=str(ledger))
            self.assertEqual(res["added_count"], 3)
            self.assertEqual(len(res["skipped"]), 5)
            rows = [json.loads(l) for l in ledger.read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertEqual(rows[0]["entity_id"], "playbooks/false-favorite-trap.md")
            self.assertEqual(rows[0]["p_baseline"], 0.98)
            self.assertEqual(rows[1]["entity_id"], "features/odds-timeseries-dynamics.md")
            self.assertEqual(rows[1]["p_baseline"], 0.02)
            self.assertEqual(rows[2]["entity_id"], "portfolio:1x2_primary")
            ok, vmsg = _MOD.BayesianTrackerEngine.verify_ledger_file(str(ledger), min_rows=3)
            self.assertTrue(ok, vmsg)

    def test_portfolio_drift_watch_and_alert_thresholds(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "bayes.jsonl"
            # 3 losses at p0=0.65 -> cusum ≈ 3.98 < 5.0 -> stays HEALTHY (no false DRIFT_WATCH spam)
            _MOD.bayesian_record_outcomes(
                self._make_obs("portfolio:1x2_primary", [0, 0, 0], p_baseline=0.65),
                ledger_path=str(ledger),
            )
            rep_healthy = _MOD.bayesian_health_report(ledger_path=str(ledger), entity_type="portfolio")
            self.assertEqual(rep_healthy["entities"][0]["advisory_status"], "HEALTHY")

            # Add 5 more consecutive losses -> 8 obs (decayed_n_eff≈6.73 < 8.0) -> DRIFT_WATCH
            _MOD.bayesian_record_outcomes(
                self._make_obs("portfolio:1x2_primary", [0, 0, 0, 0, 0], p_baseline=0.65, start_id=3800100, start_day=10),
                ledger_path=str(ledger),
            )
            rep_watch = _MOD.bayesian_health_report(ledger_path=str(ledger), entity_type="portfolio")
            self.assertEqual(rep_watch["entities"][0]["advisory_status"], "DRIFT_WATCH")

            # Add 2 more consecutive losses -> 10 obs (decayed_n_eff≈8.025 >= 8.0, cusum >= 8.0) -> DRIFT_ALERT
            _MOD.bayesian_record_outcomes(
                self._make_obs("portfolio:1x2_primary", [0, 0], p_baseline=0.65, start_id=3800200, start_day=20),
                ledger_path=str(ledger),
            )
            rep_alert = _MOD.bayesian_health_report(ledger_path=str(ledger), entity_type="portfolio")
            self.assertEqual(rep_alert["entities"][0]["advisory_status"], "DRIFT_ALERT")

    def test_rejects_relative_path_and_empty_records(self) -> None:
        old_env = _MOD.os.environ.pop("SPORTS_MATH_BAYESIAN_LEDGER", None)
        try:
            res_empty = _MOD.bayesian_record_outcomes([], ledger_path="data/bayesian_tracker.jsonl")
            self.assertEqual(res_empty["status"], "error")
            self.assertEqual(res_empty["error"]["error_code"], "EMPTY_RECORDS")

            res_rel = _MOD.bayesian_health_report(ledger_path="data/bayesian_tracker.jsonl")
            self.assertEqual(res_rel["status"], "error")
            self.assertEqual(res_rel["error"]["error_code"], "INVALID_LEDGER_PATH")
        finally:
            if old_env is not None:
                _MOD.os.environ["SPORTS_MATH_BAYESIAN_LEDGER"] = old_env

    def test_stdio_mcp_subprocess_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            c_ledger = pathlib.Path(td) / "conformal.jsonl"
            b_ledger = pathlib.Path(td) / "bayesian.jsonl"
            _MOD.conformal_record_outcomes(TestConformalEngine._make_records(25), ledger_path=str(c_ledger))
            proc = subprocess.Popen(
                [sys.executable, str(_SERVER_PATH)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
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

                init_resp = _rpc(
                    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}},
                    expect_id=1,
                )
                self.assertIsNotNone(init_resp)
                _rpc({"jsonrpc": "2.0", "method": "notifications/initialized"})

                r2 = _rpc(
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "conformal_predict_1x2", "arguments": {"probs": [0.70, 0.18, 0.12], "cutoff_time": "2026-12-01T12:00:00+08:00", "ledger_path": str(c_ledger)}}},
                    expect_id=2,
                )
                c_payload = json.loads(r2["result"]["content"][0]["text"])
                self.assertEqual(c_payload["status"], "ok")
                self.assertEqual(c_payload["set_size"], 1)

                r3 = _rpc(
                    {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "bayesian_record_outcomes", "arguments": {"records": self._make_obs("H8", [1, 1, 0, 1, 1], p_baseline=0.30), "ledger_path": str(b_ledger)}}},
                    expect_id=3,
                )
                br_payload = json.loads(r3["result"]["content"][0]["text"])
                self.assertEqual(br_payload["status"], "ok")
                self.assertEqual(br_payload["added_count"], 5)

                r4 = _rpc(
                    {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "bayesian_health_report", "arguments": {"ledger_path": str(b_ledger), "entity_ids": ["H8"]}}},
                    expect_id=4,
                )
                bh_payload = json.loads(r4["result"]["content"][0]["text"])
                self.assertEqual(bh_payload["status"], "ok")
                ent = bh_payload["entities"][0]
                expected_keys = {
                    "entity_id", "entity_type", "n_obs", "hits", "mean_p_baseline",
                    "posterior_mean", "ci90", "p_beat_market", "p_below_market",
                    "e_pos", "e_neg", "anytime_p_pos", "decayed_n_eff",
                    "decayed_posterior_mean", "decayed_p_below_market",
                    "cusum_drift_e", "advisory_status",
                }
                self.assertTrue(expected_keys.issubset(ent.keys()))
                self.assertEqual(ent["advisory_status"], "PROMOTE_RECOMMENDED")

                from arbiter_samples import request
                from engines.arbiter import verify_receipt
                args = request()
                call = _rpc({'jsonrpc':'2.0', 'id':5, 'method':'tools/call',
                             'params':{'name':'arbitrate_primary_1x2', 'arguments':args}}, expect_id=5)
                result = json.loads(call['result']['content'][0]['text'])
                self.assertEqual(verify_receipt(result, **args), [])
                self.assertEqual(result['recommended_primary'], 'H')
                self.assertTrue(verify_receipt(result, **dict(args, db_sha256='b'*64)))
            finally:
                if proc.stdin:
                    proc.stdin.close()
                if proc.stdout:
                    proc.stdout.close()
                if proc.stderr:
                    proc.stderr.close()
                proc.terminate()
                proc.wait(timeout=5)


class TestProbsDictCompatibility(unittest.TestCase):
    def test_normalize_probs_accepts_hda_and_home_draw_away_dicts(self) -> None:
        p1, err1 = _MOD.ConformalEngine.normalize_probs({"H": 0.50, "D": 0.30, "A": 0.20})
        self.assertIsNone(err1)
        self.assertEqual([round(x, 6) for x in p1], [0.5, 0.3, 0.2])

        p2, err2 = _MOD.ConformalEngine.normalize_probs({"home": 19.18, "draw": 20.71, "away": 60.11})
        self.assertIsNone(err2)
        self.assertAlmostEqual(p2[0], 0.1918, places=4)
        self.assertAlmostEqual(p2[1], 0.2071, places=4)
        self.assertAlmostEqual(p2[2], 0.6011, places=4)

        p3, err3 = _MOD.ConformalEngine.normalize_probs({"h": 0.4, "d": 0.3, "a": 0.3})
        self.assertIsNone(err3)
        self.assertEqual([round(x, 6) for x in p3], [0.4, 0.3, 0.3])

    def test_normalize_probs_rejects_malformed_dicts(self) -> None:
        for bad in (
            {"H": 0.5, "D": 0.5},
            {"H": 0.5, "D": 0.3, "A": 0.2, "extra": 0.0},
            {"H": 0.5, "draw": 0.3, "A": 0.2},
            {},
        ):
            val, err = _MOD.ConformalEngine.normalize_probs(bad, context="bad_probs")
            self.assertIsNone(val)
            self.assertIsNotNone(err)
            self.assertEqual(err["error_code"], "INVALID_PROBS_DICT")

    def test_record_outcomes_accepts_dict_probs_and_persists_canonical_list(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "conformal.jsonl"
            recs = [
                {
                    "match_id": "3990001",
                    "sales_date": "2026-11-26",
                    "kickoff_at": "2026-11-27T01:45:00+08:00",
                    "cutoff_time": "2026-11-26T20:39:22+08:00",
                    "league": "欧罗巴杯",
                    "probs": {"H": 0.1918, "D": 0.2071, "A": 0.6011},
                    "outcome": "A",
                    "source_card": "data/2026-11-26/cards/3990001.yaml",
                    "known_answer_replay": False,
                },
                {
                    "match_id": "3990002",
                    "sales_date": "2026-11-26",
                    "kickoff_at": "2026-11-27T04:00:00+08:00",
                    "cutoff_time": "2026-11-26T20:39:22+08:00",
                    "league": "欧罗巴杯",
                    "probs": {"home": 0.7445, "draw": 0.1487, "away": 0.1068},
                    "outcome": "H",
                    "source_card": "data/2026-11-26/cards/3990002.yaml",
                    "known_answer_replay": False,
                },
            ]
            res = _MOD.conformal_record_outcomes(recs, ledger_path=str(ledger))
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["added_count"], 2)
            self.assertEqual(res["skipped"], [])
            rows, rerr = _MOD.ConformalEngine.load_ledger(ledger)
            self.assertIsNone(rerr)
            self.assertEqual(len(rows), 2)
            self.assertIsInstance(rows[0]["probs"], list)
            self.assertEqual(rows[0]["probs"], [0.1918, 0.2071, 0.6011])
            self.assertEqual(rows[1]["probs"], [0.7445, 0.1487, 0.1068])

    def test_predict_1x2_accepts_dict_probs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledger = pathlib.Path(td) / "conformal.jsonl"
            _MOD.conformal_record_outcomes(TestConformalEngine._make_records(25), ledger_path=str(ledger))
            res = _MOD.conformal_predict_1x2(
                {"H": 0.74, "D": 0.16, "A": 0.10},
                cutoff_time="2026-12-01T12:00:00+08:00",
                ledger_path=str(ledger),
            )
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["set_size"], 1)
            self.assertEqual(res["prediction_set"], ["H"])


class TestSyncDayLedgers(unittest.TestCase):
    def test_explicit_clock_preview_never_runs_day_writer(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            self._build_fixture_repo(root)
            def tree():
                return {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            before = tree()
            for mode in ("preview", "unknown"):
                reply = _MOD.sync_day_ledgers("2026-11-26", str(root), as_of="2026-12-12T12:00:00Z",
                                              repair={"mode": mode})
                self.assertEqual(tree(), before)
                self.assertEqual(reply["status"], "ok" if mode == "preview" else "error", reply)

    @staticmethod
    def _build_fixture_repo(root: pathlib.Path) -> None:
        day = root / "data" / "2026-11-26"
        cards = day / "cards"
        cards.mkdir(parents=True)
        (root / "skills" / "deep-analysis" / "wiki").mkdir(parents=True)
        (root / "skills" / "deep-analysis" / "wiki" / "index.md").write_text(
            "## 四、待验证池（OKF draft）\n"
            "* [H1 · 测试假设1](playbooks/head-fake.md) - `Gap-1｜stale_after: 2026-11-26T00:00:00Z｜draft`\n"
            "* [H5 · 测试假设5](playbooks/head-fake.md) - `Gap-3｜stale_after: 2026-12-17T00:00:00Z｜draft`\n",
            encoding="utf-8",
        )
        (day / "meta.md").write_text(
            "<!-- SCRAPER:SCHEDULE:START -->\n"
            "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
            "| 周四004 | 3073720 | 欧罗巴杯 | 比尔森胜利 | 本菲卡 | 2026-11-27 01:45 | 已完场 (4:0, 半3:0) | [已推演] | [link](https://polymarket.com/event/x) |\n"
            "| 周四005 | 3073761 | 欧罗巴杯 | 塞尔塔 | 伯恩茅斯 | 2026-11-27 01:45 | 已完场 (1:2, 半1:0) | [已推演] | [link](https://polymarket.com/event/y) |\n"
            "<!-- SCRAPER:SCHEDULE:END -->\n",
            encoding="utf-8",
        )
        (cards / "3073720.yaml").write_text(
            "worker_receipt: { state: 'completed', matchId: '3073720' }\n"
            "announce:\n"
            "  memory_summary:\n"
            "    identity: { matchId: '3073720', league: '欧罗巴杯', homeTeam: '比尔森胜利', awayTeam: '本菲卡', kickoffTime: '2026-11-27 01:45' }\n"
            "    regime: { league_tier: '洲际杯赛', ah_tier_and_refund: '深盘(-1.25) ; half_refund' }\n"
            "    data_ref: { odds_cutoff: '2026-11-26T20:39:22+08:00', research: { analysis_phase: 'prematch' } }\n"
            "    decision:\n"
            "      primary: '负'\n"
            "      secondary: '平'\n"
            "      probabilities: { home: 0.1557, draw: 0.1809, away: 0.6634 }\n"
            "      conformal: { prediction_set: ['A'], alpha_t: 0.12 }\n"
            "    wiki_hits:\n"
            "      - { role: 'residual', page: 'skills/deep-analysis/wiki/playbooks/deep-water-resistance.md', direction: '平(纳入次选对冲)' }\n"
            "      - { role: 'feature', page: 'skills/deep-analysis/wiki/features/asian-handicap-euro-mapping.md', direction: '受让不败' }\n",
            encoding="utf-8",
        )
        (cards / "3073761.yaml").write_text(
            "worker_receipt: { state: 'completed', matchId: '3073761' }\n"
            "announce:\n"
            "  memory_summary:\n"
            "    identity: { matchId: '3073761', league: '欧罗巴杯', homeTeam: '塞尔塔', awayTeam: '伯恩茅斯', kickoffTime: '2026-11-27 01:45' }\n"
            "    regime: { league_tier: '洲际杯赛', ah_tier_and_refund: '中盘 ; no_refund' }\n"
            "    data_ref: { odds_cutoff: '2026-11-26T20:39:22+08:00', research: { analysis_phase: 'prematch' } }\n"
            "    decision:\n"
            "      primary: '负'\n"
            "      secondary: '平'\n"
            "      three_dimensions: { margin: '伯恩茅斯 -0.5' }\n"
            "      probabilities: { home: 0.2354, draw: 0.2561, away: 0.5084 }\n"
            "      conformal: { prediction_set: ['H', 'D', 'A'], alpha_t: 0.12 }\n"
            "    wiki_hits:\n"
            "      - { role: 'primary', page: 'skills/deep-analysis/wiki/playbooks/head-fake.md', direction: '客胜' }\n",
            encoding="utf-8",
        )

    def test_sync_day_ledgers_idempotent_compact_and_auto_drafts(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            self._build_fixture_repo(root)
            r1 = _MOD.sync_day_ledgers("2026-11-26", str(root), as_of="2026-11-27T04:00:00Z")
            self.assertEqual(r1["status"], "ok")
            self.assertEqual(r1["settled_card_count"], 2)
            self.assertEqual(r1["conformal"]["added_count"], 2)
            self.assertEqual(r1["bayesian"]["added_count"], 4)  # 2 portfolio + deep-water (parenthetical stripped!) + head-fake
            self.assertIn("H1", r1["health"]["alerts"]["stale_reviews"])
            self.assertIn("H5", r1["health"]["zero_obs_drafts"].get("COLLECTING", []))
            self.assertLess(len(json.dumps(r1, ensure_ascii=False).encode("utf-8")), 4000)

            # Second call is 100% idempotent
            r2 = _MOD.sync_day_ledgers("2026-11-26", str(root), as_of="2026-11-27T04:00:00Z")
            self.assertEqual(r2["status"], "ok")
            self.assertEqual(r2["conformal"]["added_count"], 0)
            self.assertEqual(r2["conformal"]["skipped_count"], 2)
            self.assertEqual(r2["bayesian"]["added_count"], 0)
            self.assertEqual(r2["bayesian"]["skipped_count"], 4)

    def test_sync_day_ledgers_structured_errors(self) -> None:
        bad_date = _MOD.sync_day_ledgers("2026/11/26", "C:/nonexistent")
        self.assertEqual(bad_date["status"], "error")
        self.assertEqual(bad_date["error"]["error_code"], "INVALID_SALES_DATE")
        bad_root = _MOD.sync_day_ledgers("2026-11-26", "relative/path")
        self.assertEqual(bad_root["status"], "error")
        self.assertEqual(bad_root["error"]["error_code"], "INVALID_REPO_ROOT")

    def test_sync_day_ledgers_stdio_mcp_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            self._build_fixture_repo(root)
            proc = subprocess.Popen(
                [sys.executable, str(_SERVER_PATH)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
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
                resp = _rpc(
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "sync_day_ledgers", "arguments": {"sales_date": "2026-11-26", "repo_root": str(root), "as_of": "2026-11-27T04:00:00Z"}}},
                    expect_id=2,
                )
                payload = json.loads(resp["result"]["content"][0]["text"])
                self.assertEqual(payload["status"], "ok")
                self.assertEqual(payload["conformal"]["added_count"], 2)
                self.assertEqual(payload["bayesian"]["added_count"], 4)
            finally:
                if proc.stdin:
                    proc.stdin.close()
                if proc.stdout:
                    proc.stdout.close()
                if proc.stderr:
                    proc.stderr.close()
                proc.terminate()
                proc.wait(timeout=5)

    @staticmethod
    def _create_match_db(
        path: pathlib.Path,
        *,
        match_id: str,
        sales_date: str,
        kickoff: str,
        latest_ts: str,
        ah_titan_line: str = "0.5",
        ou_line: str = "2.5",
    ) -> None:
        conn = sqlite3.connect(str(path))
        try:
            cur = conn.cursor()
            cur.executescript(
                """
                CREATE TABLE "球队基本情况" (
                  "比赛ID" TEXT NOT NULL, "数据类型" TEXT NOT NULL, "联赛" TEXT, "主队" TEXT, "客队" TEXT,
                  "开球时间" TEXT, "竞彩编号" TEXT, "销售日" TEXT, "队伍" TEXT NOT NULL, "身份" TEXT NOT NULL,
                  "号码" TEXT NOT NULL, "姓名" TEXT NOT NULL, "位置" TEXT, "伤停原因" TEXT
                );
                CREATE TABLE "欧指变盘" (
                  "比赛ID" TEXT NOT NULL, "机构编号" INTEGER NOT NULL, "机构" TEXT NOT NULL,
                  "变盘时间" TEXT NOT NULL, "主胜赔率" REAL NOT NULL, "平局赔率" REAL NOT NULL,
                  "客胜赔率" REAL NOT NULL, "凯利主胜" REAL NOT NULL, "凯利平局" REAL NOT NULL,
                  "凯利客胜" REAL NOT NULL, "来源端点" TEXT NOT NULL
                );
                CREATE TABLE "亚盘变盘" (
                  "比赛ID" TEXT NOT NULL, "机构编号" INTEGER NOT NULL, "机构" TEXT NOT NULL,
                  "状态" TEXT NOT NULL, "变盘时间" TEXT NOT NULL, "主水" REAL NOT NULL, "盘口" TEXT, "客水" REAL NOT NULL
                );
                CREATE TABLE "大小球变盘" (
                  "比赛ID" TEXT NOT NULL, "机构编号" INTEGER NOT NULL, "机构" TEXT NOT NULL,
                  "状态" TEXT NOT NULL, "变盘时间" TEXT NOT NULL, "大球" REAL NOT NULL, "盘口" TEXT, "小球" REAL NOT NULL
                );
                """
            )
            cur.execute(
                'INSERT INTO "球队基本情况" VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (match_id, "比赛信息", "欧罗巴杯", "主队甲", "客队乙", kickoff, "周四001", sales_date, "", "", "", "", "", ""),
            )
            for cid, name, o_open, o_lat in (
                (177, "平博", (2.10, 3.30, 3.60), (1.98, 3.25, 4.05)),
                (2, "必发", (2.12, 3.32, 3.62), (2.00, 3.28, 4.08)),
                (545, "皇冠", (2.14, 3.28, 3.45), (2.05, 3.22, 3.70)),
                (281, "Bet365", (2.15, 3.30, 3.40), (2.06, 3.22, 3.65)),
                (80, "澳彩", (2.12, 3.25, 3.38), (2.04, 3.20, 3.58)),
            ):
                cur.execute(
                    'INSERT INTO "欧指变盘" VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                    (match_id, cid, name, f"{sales_date} 10:00", o_open[0], o_open[1], o_open[2], 0.95, 0.95, 0.95, "1x2d.js"),
                )
                cur.execute(
                    'INSERT INTO "欧指变盘" VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                    (match_id, cid, name, latest_ts, o_lat[0], o_lat[1], o_lat[2], 0.95, 0.95, 0.95, "1x2d.js"),
                )
            for cid, name in ((1, "澳彩"), (3, "皇冠"), (8, "Bet365"), (12, "易胜博"), (42, "188Bet"), (47, "平博"), (48, "香港马会")):
                cur.execute(
                    'INSERT INTO "亚盘变盘" VALUES (?,?,?,?,?,?,?,?)',
                    (match_id, cid, name, "早", f"{sales_date} 11:00", 0.94, "0/0.5", 0.92),
                )
                cur.execute(
                    'INSERT INTO "亚盘变盘" VALUES (?,?,?,?,?,?,?,?)',
                    (match_id, cid, name, "即", latest_ts, 0.88, ah_titan_line, 0.98),
                )
                cur.execute(
                    'INSERT INTO "大小球变盘" VALUES (?,?,?,?,?,?,?,?)',
                    (match_id, cid, name, "早", f"{sales_date} 11:00", 0.95, "2.5", 0.91),
                )
                cur.execute(
                    'INSERT INTO "大小球变盘" VALUES (?,?,?,?,?,?,?,?)',
                    (match_id, cid, name, "即", latest_ts, 0.92, ou_line, 0.94),
                )
            conn.commit()
        finally:
            conn.close()

    def test_sync_day_ledgers_drafts_priority_and_stale_playbooks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            self._build_fixture_repo(root)
            wiki = root / "skills" / "deep-analysis" / "wiki"
            drafts = wiki / "drafts"
            playbooks = wiki / "playbooks"
            drafts.mkdir(parents=True)
            playbooks.mkdir(parents=True)

            # index.md has stale H1 (2026-11-26), but drafts/H1.md is fresh (2026-12-20) -> drafts/ MUST win
            (drafts / "H1.md").write_text(
                '---\ntype: Playbook\ntitle: H1\nstatus: draft\nstale_after: "2026-12-20T00:00:00Z"\n'
                'generated: {by: "test", at: "2026-11-25T00:00:00Z"}\nx-entity-id: H1\n---\n# H1\n',
                encoding="utf-8",
            )
            (drafts / "H2.md").write_text(
                '---\ntype: Playbook\ntitle: H2\nstatus: draft\nstale_after: "2026-11-20T00:00:00Z"\n'
                'generated: {by: "test", at: "2026-11-10T00:00:00Z"}\nx-entity-id: H2\n---\n# H2\n',
                encoding="utf-8",
            )
            (playbooks / "head-fake.md").write_text(
                '---\ntype: Playbook\ntitle: Head Fake\nstatus: stable\nstale_after: "2026-11-20T00:00:00Z"\n'
                'generated: {by: "test", at: "2026-11-10T00:00:00Z"}\n---\n# Head Fake\n',
                encoding="utf-8",
            )
            (playbooks / "price-over-handicap.md").write_text(
                '---\ntype: Playbook\ntitle: POH\nstatus: stable\nstale_after: "2026-12-30T00:00:00Z"\n'
                'generated: {by: "test", at: "2026-11-10T00:00:00Z"}\n---\n# POH\n',
                encoding="utf-8",
            )

            res = _MOD.sync_day_ledgers("2026-11-26", str(root), as_of="2026-11-27T04:00:00Z")
            self.assertEqual(res["status"], "ok")
            alerts = res["health"]["alerts"]
            # drafts/H1.md overrode index.md stale H1 -> H1 is COLLECTING, H2 is STALE_REVIEW
            self.assertNotIn("H1", alerts["stale_reviews"])
            self.assertIn("H1", res["health"]["zero_obs_drafts"].get("COLLECTING", []))
            self.assertIn("H2", alerts["stale_reviews"])
            # stale_playbooks populated via wiki_root okf_meta scan
            self.assertIn("playbooks/head-fake.md", alerts["stale_playbooks"])
            self.assertNotIn("playbooks/price-over-handicap.md", alerts["stale_playbooks"])
            # Conformal ledger rows enriched with context_bucket
            c_rows, c_err = _MOD.ConformalEngine.load_ledger(root / "data" / "conformal_calibration.jsonl")
            self.assertIsNone(c_err)
            self.assertEqual(len(c_rows), 2)
            self.assertTrue(all(r.get("context_bucket") for r in c_rows))

    def test_sync_day_ledgers_dual_track_ab_and_high_conviction_track(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-12-08"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (root / "skills" / "deep-analysis" / "wiki").mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| 周二001 | 4010001 | 英超 | 主队1 | 客队1 | 2026-12-09 01:00 | 已完场 (1:1, 半0:0) | [已推演] | [官方未开盘] |\n"
                "| 周二002 | 4010002 | 英超 | 主队2 | 客队2 | 2026-12-09 02:00 | 已完场 (2:0, 半1:0) | [已推演] | [官方未开盘] |\n"
                "| 周二003 | 4010003 | 英超 | 主队3 | 客队3 | 2026-12-09 03:00 | 已完场 (0:2, 半0:1) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            # Match 1: Discordant win (raw argmax=H, actual_primary=D, outcome=D); not high conviction
            (cards / "4010001.yaml").write_text(
                "worker_receipt: { state: 'completed', matchId: '4010001' }\n"
                "announce:\n"
                "  memory_summary:\n"
                "    identity: { matchId: '4010001', league: '英超', kickoffTime: '2026-12-09 01:00' }\n"
                "    regime: { league_tier: '五大联赛', ah_tier_and_refund: '浅盘(-0.25) ; half_refund' }\n"
                "    data_ref: { odds_cutoff: '2026-12-08T18:00:00+08:00', research: { analysis_phase: 'prematch' } }\n"
                "    decision:\n"
                "      primary: '平'\n"
                "      secondary: '胜'\n"
                "      confidence: '中'\n"
                "      probabilities: { home: 0.48, draw: 0.28, away: 0.24 }\n"
                "      conformal:\n"
                "        prediction_set: ['H', 'D']\n"
                "        alpha_t: 0.16\n"
                "        tier: 'DUAL_NEEDED'\n"
                "        venn_abers_overlap: true\n"
                "        va_calibrated_probs: [0.34, 0.44, 0.22]\n"
                "        residual_probs: [0.30, 0.50, 0.20]\n",
                encoding="utf-8",
            )
            # Match 2: High conviction via confidence='高' (concordant win H)
            (cards / "4010002.yaml").write_text(
                "worker_receipt: { state: 'completed', matchId: '4010002' }\n"
                "announce:\n"
                "  memory_summary:\n"
                "    identity: { matchId: '4010002', league: '英超', kickoffTime: '2026-12-09 02:00' }\n"
                "    regime: { league_tier: '五大联赛', ah_tier_and_refund: '深盘(-1.25) ; half_refund' }\n"
                "    data_ref: { odds_cutoff: '2026-12-08T18:00:00+08:00', research: { analysis_phase: 'prematch' } }\n"
                "    decision:\n"
                "      primary: '胜'\n"
                "      secondary: '平'\n"
                "      confidence: '高'\n"
                "      probabilities: { home: 0.72, draw: 0.18, away: 0.10 }\n"
                "      conformal:\n"
                "        prediction_set: ['H', 'D']\n"
                "        alpha_t: 0.16\n"
                "        tier: 'DUAL_NEEDED'\n"
                "        venn_abers_overlap: true\n"
                "        va_calibrated_probs: [0.74, 0.16, 0.10]\n"
                "        residual_probs: [0.78, 0.14, 0.08]\n",
                encoding="utf-8",
            )
            # Match 3: High conviction via tier=='HIGH_CONVICTION' & venn_abers_overlap==False (concordant win A)
            (cards / "4010003.yaml").write_text(
                "worker_receipt: { state: 'completed', matchId: '4010003' }\n"
                "announce:\n"
                "  memory_summary:\n"
                "    identity: { matchId: '4010003', league: '英超', kickoffTime: '2026-12-09 03:00' }\n"
                "    regime: { league_tier: '五大联赛', ah_tier_and_refund: '中盘(+0.75) ; half_refund' }\n"
                "    data_ref: { odds_cutoff: '2026-12-08T18:00:00+08:00', research: { analysis_phase: 'prematch' } }\n"
                "    decision:\n"
                "      primary: '负'\n"
                "      secondary: '平'\n"
                "      confidence: '中'\n"
                "      probabilities: { home: 0.15, draw: 0.20, away: 0.65 }\n"
                "      conformal:\n"
                "        prediction_set: ['A']\n"
                "        alpha_t: 0.16\n"
                "        tier: 'HIGH_CONVICTION'\n"
                "        venn_abers_overlap: false\n"
                "        va_calibrated_probs: [0.14, 0.20, 0.66]\n"
                "        residual_probs: [0.12, 0.18, 0.70]\n",
                encoding="utf-8",
            )

            res = _MOD.sync_day_ledgers("2026-12-08", str(root), as_of="2026-12-09T06:00:00Z")
            self.assertEqual(res["status"], "ok")
            self.assertLess(len(json.dumps(res, ensure_ascii=False).encode("utf-8")), 4000)

            ab = res["primary_ab_eval"]
            self.assertEqual(ab["n_total"], 3)
            self.assertEqual(ab["n_discordant"], 1)
            self.assertAlmostEqual(ab["raw_argmax_hit_rate"], round(2 / 3, 4), places=4)
            self.assertEqual(ab["actual_primary_hit_rate"], 1.0)
            self.assertAlmostEqual(ab["delta_hit_rate"], round(1 / 3, 4), places=4)
            self.assertGreater(ab["e_ab_pos"], 1.0)
            self.assertIsNotNone(ab["raw_oo_epc_brier"])
            self.assertIsNotNone(ab["raw_oo_epc_logloss"])
            self.assertIsNotNone(ab["va_calibrated_brier"])
            self.assertIsNotNone(ab["va_calibrated_logloss"])
            self.assertIsNotNone(ab["residual_brier"])
            self.assertIsNotNone(ab["residual_logloss"])
            # Historical probabilities are diagnostic only, with no frozen fusion or new core grant.
            self.assertIsNone(ab["delta_brier"])
            self.assertIsNone(ab["delta_logloss"])
            self.assertEqual(ab["verified"], 0)
            self.assertEqual(ab["flip_net_gain"], 1)

            hc = ab["high_conviction_track"]
            self.assertEqual(hc["n_hc"], 0)
            self.assertEqual(hc["coverage_ratio"], 0)
            self.assertIsNone(hc["hc_primary_hit_rate"])
            self.assertIsNone(hc["hc_brier"])

            # Verify conformal ledger rows persisted enrichment fields cleanly
            c_rows, _ = _MOD.ConformalEngine.load_ledger(root / "data" / "conformal_calibration.jsonl")
            by_mid = {r["match_id"]: r for r in c_rows}
            self.assertEqual(by_mid["4010001"]["actual_1x2_primary"], "D")
            self.assertFalse(by_mid["4010001"]["high_conviction"])
            self.assertEqual(by_mid["4010001"]["context_bucket"], "top5:even_shallow")
            self.assertFalse(by_mid["4010002"]["high_conviction"])
            self.assertFalse(by_mid["4010003"]["high_conviction"])
            self.assertEqual({r['settlement_status'] for r in c_rows}, {'legacy_unverified'})
            self.assertEqual(by_mid["4010001"]["residual_probs"], [0.3, 0.5, 0.2])

    def test_sync_day_ledgers_db_drift_and_legacy_quarantine(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            self._build_fixture_repo(root)
            day = root / "data" / "2026-11-26"
            cards = day / "cards"

            # Add tri_market_features to the two cards: 3073720 drifts on ou_line (3.25 vs 2.5), 3073761 matches
            c1_txt = (cards / "3073720.yaml").read_text(encoding="utf-8") + (
                "    market_vector:\n"
                "      tri_market_features: { ou_line: 3.25, ah_line_latest: -0.5 }\n"
            )
            (cards / "3073720.yaml").write_text(c1_txt, encoding="utf-8")
            c2_txt = (cards / "3073761.yaml").read_text(encoding="utf-8") + (
                "    market_vector:\n"
                "      tri_market_features: { ou_line: 2.5, ah_line_latest: -0.5 }\n"
            )
            (cards / "3073761.yaml").write_text(c2_txt, encoding="utf-8")

            # Create read-only synthetic .db files matching the two cards
            self._create_match_db(
                day / "3073720.db",
                match_id="3073720",
                sales_date="2026-11-26",
                kickoff="2026-11-27 01:45",
                latest_ts="2026-11-26 20:00",
                ah_titan_line="0.5",  # home -0.5
                ou_line="2.5",
            )
            self._create_match_db(
                day / "3073761.db",
                match_id="3073761",
                sales_date="2026-11-26",
                kickoff="2026-11-27 01:45",
                latest_ts="2026-11-26 20:00",
                ah_titan_line="0.5",
                ou_line="2.5",
            )

            # 80 old rows lack verified evidence. They cannot activate a new strategy.
            rf_path = root / "data" / "residual_features.jsonl"
            rs_path = root / "data" / "residual_model_state.json"
            base_dt = datetime(2026, 9, 1, 18, 0, tzinfo=timezone(timedelta(hours=8)))
            seed_lines = []
            for i in range(80):
                dt = base_dt + timedelta(days=i)
                # Alternating directional signal on feature[0]
                sig = 0.08 if (i % 2 == 0) else -0.08
                outcome = "H" if (i % 4 in (0, 2)) else ("A" if (i % 4 == 1) else "D")
                vec = [sig, sig * 0.5, 0.01, 0.25 if sig > 0 else -0.25, -0.05, 0.6, 0.0, 1.2, 0.0, 0.0]
                seed_lines.append(
                    json.dumps(
                        {
                            "match_id": str(2900000 + i),
                            "sales_date": dt.strftime("%Y-%m-%d"),
                            "kickoff_at": dt.isoformat(),
                            "cutoff_time": (dt - timedelta(hours=3)).isoformat(),
                            "market_probs": [0.45, 0.28, 0.27],
                            "outcome": outcome,
                            "vector_10": vec,
                            "source_db": f"data/{dt.strftime('%Y-%m-%d')}/{2900000 + i}.db",
                        },
                        ensure_ascii=False,
                    )
                )
            rf_path.write_text("\n".join(seed_lines) + "\n", encoding="utf-8")

            r1 = _MOD.sync_day_ledgers("2026-11-26", str(root), as_of="2026-11-27T04:00:00Z")
            self.assertEqual(r1["status"], "ok")
            self.assertLess(len(json.dumps(r1, ensure_ascii=False).encode("utf-8")), 4000)

            # Drift check caught exact ou_line mismatch on 3073720 and zero false positives on 3073761
            warns = r1["market_vector_drift_warnings"]
            self.assertEqual(len(warns), 1)
            self.assertEqual(warns[0]["match_id"], "3073720")
            self.assertEqual(warns[0]["field"], "ou_line")
            self.assertGreater(warns[0]["abs_diff"], 0.05)

            # Verify no SQLite -wal/-shm sidecars were created
            self.assertFalse((day / "3073720.db-wal").exists())
            self.assertFalse((day / "3073720.db-shm").exists())

            # Verify residual_features.jsonl grew 80 -> 82 and state file was atomically persisted
            rf_rows = [json.loads(l) for l in rf_path.read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertEqual(len(rf_rows), 82)
            self.assertTrue(rs_path.is_file())
            state1 = json.loads(rs_path.read_text(encoding="utf-8"))
            self.assertEqual(state1['n_train'],0)
            self.assertEqual(state1['publication']['n_wf'], 2)
            self.assertEqual(state1['active_dim'],0)
            self.assertEqual(sum(state1['publication']['coverage']['rejected'].values()),82)
            self.assertEqual(r1['residual_health']['health_state'],'INSUFFICIENT_EVIDENCE')
            self.assertFalse(state1['residual_feedback_eligible'])

            # Repeat call on same day is idempotent (no duplicate features, no spurious damping)
            r1_dup = _MOD.sync_day_ledgers("2026-11-26", str(root), as_of="2026-11-27T04:00:00Z")
            self.assertEqual(r1_dup["status"], "ok")
            rf_rows_dup = [json.loads(l) for l in rf_path.read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertEqual(len(rf_rows_dup), 82)
            state1_dup = json.loads(rs_path.read_text(encoding="utf-8"))
            self.assertEqual(state1_dup['publication']['generation'],state1['publication']['generation'])

            # Another historical row increases diagnostic coverage only.
            day2 = root / "data" / "2026-11-27"
            cards2 = day2 / "cards"
            cards2.mkdir(parents=True)
            (day2 / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| 周五001 | 3073999 | 欧罗巴杯 | 主队丙 | 客队丁 | 2026-11-28 01:45 | 已完场 (2:1, 半1:0) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            (cards2 / "3073999.yaml").write_text(
                "worker_receipt: { state: 'completed', matchId: '3073999' }\n"
                "announce:\n"
                "  memory_summary:\n"
                "    identity: { matchId: '3073999', league: '欧罗巴杯', kickoffTime: '2026-11-28 01:45' }\n"
                "    regime: { league_tier: '洲际杯赛', ah_tier_and_refund: '浅盘(-0.5) ; no_refund' }\n"
                "    data_ref: { odds_cutoff: '2026-11-27T20:00:00+08:00', research: { analysis_phase: 'prematch' } }\n"
                "    decision:\n"
                "      primary: '胜'\n"
                "      secondary: '平'\n"
                "      probabilities: { home: 0.49, draw: 0.27, away: 0.24 }\n",
                encoding="utf-8",
            )
            self._create_match_db(
                day2 / "3073999.db",
                match_id="3073999",
                sales_date="2026-11-27",
                kickoff="2026-11-28 01:45",
                latest_ts="2026-11-27 19:30",
                ah_titan_line="0.5",
                ou_line="2.5",
            )
            r2 = _MOD.sync_day_ledgers("2026-11-27", str(root), as_of="2026-11-28T04:00:00Z")
            self.assertEqual(r2["status"], "ok")
            state2 = json.loads(rs_path.read_text(encoding="utf-8"))
            self.assertEqual(state2['n_train'],0)
            self.assertEqual(state2['publication']['n_wf'], 3)
            self.assertEqual(sum(state2['publication']['coverage']['rejected'].values()),83)
            self.assertFalse(state2['residual_feedback_eligible'])

    def test_residual_canonical_fav_draw_dog_frame_avoids_home_away_cancellation(self) -> None:
        from engines.residual_model import fit_residual_model, is_ml_available, predict_residual_1x2

        if not is_ml_available():
            self.skipTest("optional [ml] dependencies not installed")

        # Construct 100 matches alternating Home-fav and Away-fav where delta_p_fav_full = -0.10
        # always predicts the underdog wins (would cancel out in fixed H/D/A coordinates).
        probs_list = []
        vecs = []
        outcomes = []
        for i in range(100):
            home_fav = (i % 2 == 0)
            abandon = (i % 3 == 0)
            p = [0.52, 0.25, 0.23] if home_fav else [0.23, 0.25, 0.52]
            dp = -0.10 if abandon else 0.04
            vec = [dp, dp * 0.5, 0.0, -0.25 if abandon else 0.0, 0.08 if abandon else -0.04, 0.0 if abandon else 0.85, 0.0, 2.0]
            if abandon:
                y = "A" if home_fav else "H"
            else:
                y = "H" if home_fav else "A"
            probs_list.append(p)
            vecs.append(vec)
            outcomes.append(y)

        state = fit_residual_model(probs_list, vecs, outcomes)
        self.assertEqual(state["version"], 2)
        self.assertEqual(state["coordinate_frame"], "fav_draw_dog")
        self.assertEqual(state["active_dim"], 8)
        self.assertLess(state["selected_lambda"], 100.0)

        # Verify abandonment pushes probability toward DOG regardless of whether favorite is Home or Away
        mf_abandon = {
            "delta_p_fav_full": -0.10,
            "delta_p_fav_3h": -0.05,
            "lead_lag_gap": 0.0,
            "ah_line_shift": -0.25,
            "ah_fair_water_gap": 0.08,
            "ah_fav_low_water_ratio": 0.0,
            "ou_line_shift": 0.0,
            "euro_dispersion_pp": 2.0,
        }
        pred_hfav = predict_residual_1x2([0.52, 0.25, 0.23], mf_abandon, state)
        pred_afav = predict_residual_1x2([0.23, 0.25, 0.52], mf_abandon, state)
        self.assertEqual(pred_hfav["status"], "ok")
        self.assertEqual(pred_afav["status"], "ok")
        # Underdog probability must jump sharply above 0.23 in BOTH Home-fav and Away-fav matches
        self.assertGreater(pred_hfav["residual_probs"][2], 0.45)
        self.assertGreater(pred_afav["residual_probs"][0], 0.45)


if __name__ == "__main__":
    unittest.main()
