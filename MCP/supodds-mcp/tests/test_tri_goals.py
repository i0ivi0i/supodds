"""Unit & integration tests for TriMarketGoalEngine (v1.6.0) and Sporttery Total-Goals Bayesian tracking."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

_SUPODDS_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(_SUPODDS_ROOT) not in sys.path:
    sys.path.insert(0, str(_SUPODDS_ROOT))

import server as _MOD  # noqa: E402
from engines.tri_goals import (  # noqa: E402
    TriMarketGoalEngine,
    _build_score_matrix,
    _quarter_line_win_share,
    parse_sporttery_total_goals,
)


class TestTriMarketGoalEngine(unittest.TestCase):
    def test_parse_sporttery_total_goals(self) -> None:
        self.assertEqual(parse_sporttery_total_goals("2球 / 3球"), (2, 3, "2球 / 3球"))
        self.assertEqual(parse_sporttery_total_goals("6/7+球"), (6, 7, "6球 / 7+球"))
        self.assertEqual(parse_sporttery_total_goals("0-1球"), (0, 1, "0球 / 1球"))
        self.assertIsNone(parse_sporttery_total_goals("1球 / 3球"))
        self.assertIsNone(parse_sporttery_total_goals("2球"))
        self.assertIsNone(parse_sporttery_total_goals(""))

    def test_quarter_line_exact_settlement_share(self) -> None:
        # Exact bivariate Poisson matrix where we verify push exclusion on integer & quarter lines.
        mat = _build_score_matrix(1.8, 0.9, -0.04, max_goals=10)
        # Integer line -1.0: push when (i - j == 1), home wins when (i - j >= 2), loses when (i - j <= 0).
        w_int = sum(mat[i][j] for i in range(11) for j in range(11) if i - j >= 2)
        l_int = sum(mat[i][j] for i in range(11) for j in range(11) if i - j <= 0)
        self.assertAlmostEqual(_quarter_line_win_share(mat, -1.0, "ah_home"), w_int / (w_int + l_int), places=10)

        # Quarter line 2.75 = 0.5 * (line 2.5) + 0.5 * (line 3.0)
        w25 = sum(mat[i][j] for i in range(11) for j in range(11) if i + j > 2.5)
        l25 = sum(mat[i][j] for i in range(11) for j in range(11) if i + j < 2.5)
        w30 = sum(mat[i][j] for i in range(11) for j in range(11) if i + j > 3.0)
        l30 = sum(mat[i][j] for i in range(11) for j in range(11) if i + j < 3.0)
        expected_q = (0.5 * w25 + 0.5 * w30) / (0.5 * (w25 + l25) + 0.5 * (w30 + l30))
        self.assertAlmostEqual(_quarter_line_win_share(mat, 2.75, "ou_over"), expected_q, places=10)

    def test_joint_inversion_and_deep_favorite_ah_conditional_shift(self) -> None:
        # Deep home favorite (-2.5, O/U 4.25): unconditional favors high-scoring 3-5 goals;
        # conditioning on Sporttery [-2] 让负 (home fails to win by 3+) MUST shift total-goals mass strictly downward!
        res = _MOD.infer_total_goals_tri_market(
            euro_1x2=[1.15, 9.22, 15.92],
            ah_line=-2.5,
            ah_home_water=0.99,
            ah_away_water=0.91,
            ou_line=4.25,
            ou_over_water=0.89,
            ou_under_water=0.99,
            ah_verdict="[-2] 让负",
        )
        self.assertEqual(res["status"], "ok")
        self.assertLess(res["market_fit"]["fit_rmse"], 0.03)
        self.assertAlmostEqual(sum(res["unconditional"]["buckets"].values()), 1.0, places=3)
        self.assertIsNotNone(res["conditional_on_ah"])
        self.assertAlmostEqual(sum(res["conditional_on_ah"]["buckets"].values()), 1.0, places=3)

        u_top = parse_sporttery_total_goals(res["unconditional"]["top1_pair"])
        c_top = parse_sporttery_total_goals(res["conditional_on_ah"]["top1_pair"])
        assert u_top is not None and c_top is not None
        self.assertLess(c_top[0], u_top[0], f"Expected conditional top1 ({c_top}) < unconditional top1 ({u_top})")
        self.assertTrue(res["recommended_summary"]["shifted_by_ah"])
        mbp = res["recommended_summary"]["market_baseline_prob"]
        self.assertAlmostEqual(mbp, res["unconditional"]["all_pairs"][res["conditional_on_ah"]["top1_pair"]], places=4)

    def test_away_favorite_positive_ah_line_sign_and_invalid_inputs(self) -> None:
        # Away favorite: home receives +1.25, away gives -1.25; conditioning on [+1] 让负 requires away win by >=2 (T >= 2).
        res = TriMarketGoalEngine.infer(
            euro_1x2=[7.20, 5.24, 1.42],
            ah_line=1.25,
            ah_home_water=1.03,
            ah_away_water=0.87,
            ou_line=3.5,
            ou_over_water=1.03,
            ou_under_water=0.85,
            ah_verdict="[+1] 让负",
        )
        self.assertEqual(res["status"], "ok")
        self.assertGreater(res["implied_lambdas"]["away"], res["implied_lambdas"]["home"])
        self.assertLess(res["market_fit"]["fit_rmse"], 0.03)
        # Under [+1] 让负 (away wins by >=2), 0-goal and 1-goal buckets must have ZERO conditional probability!
        cond_b = res["conditional_on_ah"]["buckets"]
        self.assertEqual(cond_b["0球"], 0.0)
        self.assertEqual(cond_b["1球"], 0.0)

        # Invalid inputs return structured error
        err = TriMarketGoalEngine.infer([1.5, 3.0], -0.5, 0.9, 0.9, 2.5, 0.9, 0.9)
        self.assertEqual(err["status"], "error")
        err2 = TriMarketGoalEngine.infer([2.0, 3.3, 3.8], -9.0, 0.9, 0.9, 2.5, 0.9, 0.9)
        self.assertEqual(err2["status"], "error")

    def test_cli_infer_tri_goals_batch(self) -> None:
        payload = [
            {
                "euro_1x2": [1.97, 3.44, 4.41],
                "ah_line": -0.5,
                "ah_home_water": 0.97,
                "ah_away_water": 0.95,
                "ou_line": 2.25,
                "ou_over_water": 0.98,
                "ou_under_water": 0.93,
                "ah_verdict": "[-1] 让负",
            }
        ]
        proc = subprocess.run(
            [sys.executable, str(_SUPODDS_ROOT / "server.py"), "--infer-tri-goals"],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            timeout=15,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = json.loads(proc.stdout)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["status"], "ok")

    def test_sync_day_ledgers_tracks_sporttery_goals_portfolio(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-12-04"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周五001 | 9900001 | 德甲 | 甲队 | 乙队 | 2026-12-05 03:30 | 已完场 (1:0, 半1:0) | [已推演] | [官方未开盘] |\n"
                "| 周五002 | 9900002 | 意甲 | 丙队 | 丁队 | 2026-12-05 03:45 | 已完场 (3:2, 半1:1) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            card1 = """worker_receipt: { state: "completed", matchId: "9900001", evo_task_id: "t1", ontology_version: "ontology_v10", db_path: "data/2026-12-04/9900001.db", db_sha256: "a" }
announce:
  comprehensive_assessment:
    picks: { 1x2_primary: "胜", 1x2_secondary: "平", ah: "[-2] 让负", total_goals: "1球 / 2球", ou: "小" }
  memory_summary:
    card_version: 3
    identity: { matchId: "9900001", league: "德甲", homeTeam: "甲队", awayTeam: "乙队", kickoffTime: "2026-12-05 03:30" }
    regime: { league_tier: "五大联赛", ah_tier_and_refund: "深盘(-2.5) ; no_refund" }
    wiki_scan: { context_bucket: "top5:deep" }
    wiki_hits: []
    data_ref:
      odds_cutoff: "2026-12-04T19:00:00+08:00"
      research: { analysis_phase: "prematch" }
    decision:
      primary: "胜"
      secondary: "平"
      probabilities: { home: 0.85, draw: 0.10, away: 0.05 }
      tri_goals: { market_baseline_prob: 0.245, unconditional_top1: "3球 / 4球", conditional_top1: "1球 / 2球", shifted_by_ah: true }
"""
            card2 = """worker_receipt: { state: "completed", matchId: "9900002", evo_task_id: "t2", ontology_version: "ontology_v10", db_path: "data/2026-12-04/9900002.db", db_sha256: "b" }
announce:
  comprehensive_assessment:
    picks: { 1x2_primary: "胜", 1x2_secondary: "平", ah: "[-1] 让平", total_goals: "1球 / 2球", ou: "小" }
  memory_summary:
    card_version: 3
    identity: { matchId: "9900002", league: "意甲", homeTeam: "丙队", awayTeam: "丁队", kickoffTime: "2026-12-05 03:45" }
    regime: { league_tier: "五大联赛", ah_tier_and_refund: "中盘(-0.75) ; half_refund" }
    wiki_scan: { context_bucket: "top5:mid" }
    wiki_hits: []
    data_ref:
      odds_cutoff: "2026-12-04T19:00:00+08:00"
      research: { analysis_phase: "prematch" }
    decision:
      primary: "胜"
      secondary: "平"
      probabilities: { home: 0.55, draw: 0.25, away: 0.20 }
      tri_goals: { market_baseline_prob: 0.48, unconditional_top1: "1球 / 2球", conditional_top1: "1球 / 2球", shifted_by_ah: false }
"""
            (cards / "9900001.yaml").write_text(card1, encoding="utf-8")
            (cards / "9900002.yaml").write_text(card2, encoding="utf-8")

            res = _MOD.sync_day_ledgers("2026-12-04", str(root))
            self.assertEqual(res["status"], "ok", res)
            gp = res["health"]["sporttery_goals_portfolio"]
            self.assertIsNotNone(gp)
            self.assertEqual(gp["entity_id"], "portfolio:sporttery_goals")
            self.assertEqual(gp["n_obs"], 2)
            self.assertEqual(gp["hits"], 1)
            # Idempotent re-sync should add 0 rows
            res2 = _MOD.sync_day_ledgers("2026-12-04", str(root))
            self.assertEqual(res2["status"], "ok")
            self.assertEqual(res2["bayesian"]["added_count"], 0)


    def test_outer_ah_and_primary_1x2_bayesian_conditioning(self) -> None:
        # 1. Outer Asian Handicap (e.g. 主 -0.50) works without Sporttery [±N] line: 0-goal bucket must be strictly 0.0!
        res_ah = _MOD.infer_total_goals_tri_market(
            euro_1x2=[2.01, 3.60, 3.55],
            ah_line=-0.5,
            ah_home_water=1.02,
            ah_away_water=0.88,
            ou_line=2.75,
            ou_over_water=0.82,
            ou_under_water=1.08,
            ah_verdict="主 -0.50",
        )
        self.assertEqual(res_ah["status"], "ok")
        self.assertIsNotNone(res_ah["conditional_on_ah"])
        self.assertEqual(res_ah["conditional_on_ah"]["buckets"]["0球"], 0.0)
        self.assertAlmostEqual(sum(res_ah["conditional_on_ah"]["buckets"].values()), 1.0, places=3)

        # 2. Low-total draw conditioning (primary_1x2='平' on O/U 2.25): all odd goal buckets must be strictly 0.0!
        res_d = _MOD.infer_total_goals_tri_market(
            euro_1x2=[0.3229, 0.3091, 0.3680],
            ah_line=0.0,
            ah_home_water=1.02,
            ah_away_water=0.88,
            ou_line=2.25,
            ou_over_water=1.02,
            ou_under_water=0.88,
            ah_verdict="客 +0.00",
            primary_1x2="平",
        )
        self.assertEqual(res_d["status"], "ok")
        self.assertIsNotNone(res_d["conditional_on_ah"])
        self.assertIsNotNone(res_d["conditional_on_1x2"])
        b1x2 = res_d["conditional_on_1x2"]["buckets"]
        self.assertEqual(b1x2["1球"], 0.0)
        self.assertEqual(b1x2["3球"], 0.0)
        self.assertEqual(b1x2["5球"], 0.0)
        self.assertAlmostEqual(sum(b1x2.values()), 1.0, places=3)
        self.assertIn(res_d["recommended_summary"]["conditional_on_1x2_top1"], ("0球 / 1球", "1球 / 2球", "2球 / 3球"))

        # 3. primary_1x2 alone (no ah_verdict) populates recommended_summary.conditional_top1
        res_only_d = _MOD.infer_total_goals_tri_market(
            euro_1x2=[0.3229, 0.3091, 0.3680],
            ah_line=0.0,
            ah_home_water=1.02,
            ah_away_water=0.88,
            ou_line=2.25,
            ou_over_water=1.02,
            ou_under_water=0.88,
            primary_1x2="D",
        )
        self.assertIsNone(res_only_d["conditional_on_ah"])
        self.assertEqual(
            res_only_d["recommended_summary"]["conditional_top1"],
            res_only_d["conditional_on_1x2"]["top1_pair"],
        )


if __name__ == "__main__":
    unittest.main()
