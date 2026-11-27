"""Unit, anti-slop gate, sandbox two-phase writeback, and golden regression tests for settle_day.py & ingest_spider."""

from __future__ import annotations

import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

_REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
_SETTLE_PATH = _REPO_ROOT / "skills" / "post-review" / "scripts" / "settle_day.py"
_SPEC = importlib.util.spec_from_file_location("settle_day", _SETTLE_PATH)
assert _SPEC and _SPEC.loader
_MOD = importlib.util.module_from_spec(_SPEC)
sys.modules["settle_day"] = _MOD
_SPEC.loader.exec_module(_MOD)

_SPIDER_PATH = _REPO_ROOT / "skills" / "match-scraper" / "scripts" / "ingest_spider.py"
_SP_SPEC = importlib.util.spec_from_file_location("ingest_spider", _SPIDER_PATH)
assert _SP_SPEC and _SP_SPEC.loader
_SPIDER = importlib.util.module_from_spec(_SP_SPEC)
sys.modules["ingest_spider"] = _SPIDER
_SP_SPEC.loader.exec_module(_SPIDER)


class TestAsianHandicapAndOverUnderMath(unittest.TestCase):
    def test_integer_and_half_ball_settlement(self) -> None:
        r1 = _MOD.settle_ah("主队A +1", "主队A", "客队B", 0, 2)
        self.assertEqual((r1["result"], r1["credit"], r1["denom"]), ("full_loss", 0.0, 1))
        r2 = _MOD.settle_ah("主队A +1", "主队A", "客队B", 0, 1)
        self.assertEqual((r2["result"], r2["credit"], r2["denom"]), ("push", 0.0, 0))
        r3 = _MOD.settle_ah("客队B 0（客平手）", "主队A", "客队B", 2, 4)
        self.assertEqual((r3["result"], r3["credit"], r3["denom"]), ("full_win", 1.0, 1))
        r4 = _MOD.settle_ah("客 0.0", "主队A", "客队B", 1, 1)
        self.assertEqual((r4["result"], r4["credit"], r4["denom"]), ("push", 0.0, 0))
        r5 = _MOD.settle_ah("主 -1.5", "主队A", "客队B", 3, 1)
        self.assertEqual((r5["result"], r5["credit"], r5["denom"]), ("full_win", 1.0, 1))

    def test_quarter_ball_split_settlement(self) -> None:
        r1 = _MOD.settle_ah("桑德兰 -1.5/2", "桑德兰", "雅盖隆", 2, 0)
        self.assertEqual((r1["line"], r1["result"], r1["credit"], r1["denom"]), (-1.75, "half_win", 0.5, 1))
        r2 = _MOD.settle_ah("比尔森胜利 +1.25", "比尔森胜利", "本菲卡", 0, 1)
        self.assertEqual((r2["result"], r2["credit"], r2["denom"]), ("half_win", 0.5, 1))
        r3 = _MOD.settle_ah("雷恩 -0.25", "奈梅亨", "雷恩", 1, 1)
        self.assertEqual((r3["result"], r3["credit"], r3["denom"]), ("half_loss", 0.0, 1))
        r4 = _MOD.settle_ah("客 -0/0.5", "主队A", "客队B", 0, 1)
        self.assertEqual((r4["line"], r4["result"], r4["credit"], r4["denom"]), (-0.25, "full_win", 1.0, 1))

    def test_ambiguous_handicap_degrades_to_manual_check(self) -> None:
        r = _MOD.settle_ah("观望不买", "主队A", "客队B", 1, 0)
        self.assertEqual(r["parse_status"], "manual_check_required")
        self.assertIsNone(r["credit"])

    def test_ou_strict_and_coverage_separation(self) -> None:
        ou = _MOD.settle_ou("首选大3.0; 次选小3.25", 2, 1, published_in_recommend=False)
        self.assertFalse(ou["published_in_recommend"])
        self.assertEqual(ou["primary"]["result"], "push")
        self.assertEqual(ou["secondary"]["result"], "half_win")
        self.assertTrue(ou["coverage_hit"])
        ou2 = _MOD.settle_ou("首选大3.5; 次选防3球(2:1/3:0)", 3, 1, published_in_recommend=False)
        self.assertEqual(ou2["primary"]["result"], "full_win")
        self.assertTrue(ou2["coverage_hit"])


class TestHalfTimePassThroughAndQuietFlag(unittest.TestCase):
    def test_update_meta_scores_writes_half_time_and_settle_parses_it(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-11-28"
            day.mkdir(parents=True)
            meta = day / "meta.md"
            meta.write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周六001 | 3099001 | 英超 | 主队甲 | 客队乙 | 2026-11-28 23:00 | 未开赛 | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            changed = _SPIDER._update_meta_scores(
                root,
                "2026-11-28",
                {"3099001": {"status": "completed", "score": {"home": 2, "away": 1}, "half_score": {"home": 1, "away": 0}}},
            )
            self.assertTrue(changed)
            self.assertIn("已完场 (2:1, 半1:0)", meta.read_text(encoding="utf-8"))
            parsed = _MOD.parse_meta_md(meta, mask_scores=False)
            self.assertEqual(parsed["schedule"][0]["full_time"], "2:1")
            self.assertEqual(parsed["schedule"][0]["half_time"], "1:0")

            masked = _MOD.parse_meta_md(meta, mask_scores=True)
            self.assertNotIn("half_time", masked["schedule"][0])
            self.assertNotIn("full_time", masked["schedule"][0])

    def test_ingest_spider_parser_exposes_quiet_flag(self) -> None:
        args = _SPIDER.parser().parse_args(["--mode", "scores", "--sales-date", "2026-11-26", "--quiet"])
        self.assertTrue(args.quiet)


class TestGolden20261126SlimAndDualMiss(unittest.TestCase):
    def test_phase_audit_under_8kb_and_physically_masks_scores(self) -> None:
        res = _MOD.run_day(_REPO_ROOT, "2026-11-26", "audit")
        self.assertEqual(res["status"], "ok")
        self.assertTrue(res["scores_masked"])
        self.assertTrue(res["conservation_all_ok"])
        self.assertEqual(res["scheduled_count"], 11)
        self.assertEqual(res["card_count"], 9)
        self.assertEqual(len(res["missing_cards"]), 2)
        dumped = json.dumps(res, ensure_ascii=False, separators=(",", ":"))
        self.assertNotIn("full_time", dumped)
        self.assertNotIn("half_time", dumped)
        self.assertNotIn("home_goals", dumped)
        self.assertLess(len(dumped.encode("utf-8")), 8000)

    def test_phase_settle_under_8kb_and_dual_miss_deep_review_cards(self) -> None:
        res = _MOD.run_day(_REPO_ROOT, "2026-11-26", "settle")
        self.assertEqual(res["status"], "ok")
        dumped = json.dumps(res, ensure_ascii=False, separators=(",", ":"))
        self.assertLess(len(dumped.encode("utf-8")), 8000)

        ds = res["daily_summary"]
        self.assertEqual((ds["evaluated_count"], ds["1x2_primary_hits"], ds["1x2_dual_hits"]), (9, 6, 8))
        self.assertEqual((ds["ah_denom"], ds["ah_credit"], ds["ah_pushes"]), (9, 6.0, 0))
        self.assertFalse(ds["ou_published_in_recommend"])
        self.assertEqual((ds["mean_brier"], ds["mean_ign"]), (0.617, 1.463))
        self.assertEqual((ds["conformal_raw_covered"], ds["conformal_raw_total"]), (7, 9))

        # Dual-miss deep_review_cards includes 3073738 (ah_only!) plus the 3 1X2 misses
        deep_map = {d["match_id"]: d["miss_type"] for d in res["deep_review_cards"]}
        self.assertEqual(deep_map, {"3073738": "ah_only", "3073720": "1x2_only", "3073762": "both", "3075296": "both"})
        self.assertEqual([u["id"] for u in res["untraded_matches"]], ["3073844", "3073834"])
        self.assertTrue(res["ledger_04_projection"]["already_posted_in_meta"])

    def test_legacy_journal_date_without_cards_dir_does_not_crash(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-11-18"
            day.mkdir(parents=True)
            (day / "journal.md").write_text("# legacy", encoding="utf-8")
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| 周三001 | 3000001 | 英超 | 主A | 客B | 2026-11-19 03:00 | 已完场 (2:1) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            res = _MOD.run_day(root, "2026-11-18", "audit")
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["source_mode"], "legacy_journal_manual_fallback")


class TestRenderAntiSlopGateAndTwoPhaseSandbox(unittest.TestCase):
    @staticmethod
    def _build_sandbox(root: pathlib.Path) -> pathlib.Path:
        # Copy paper matrix + minimal 2-match day (1 ah_only hit + 1 both_miss) + 04 ledger
        eval_dir = root / "skills" / "deep-analysis" / "wiki" / "evaluation"
        eval_dir.mkdir(parents=True)
        shutil.copy2(
            _REPO_ROOT / "skills" / "deep-analysis" / "wiki" / "evaluation" / "nineteen-papers-execution-matrix.md",
            eval_dir / "nineteen-papers-execution-matrix.md",
        )
        ref_dir = root / "skills" / "post-review" / "references"
        ref_dir.mkdir(parents=True)
        (ref_dir / "04-累计战绩与复盘总表.md").write_text(
            "# 04 累计战绩与复盘总表\n\n"
            "## 1. 累计战绩汇总（截至 2026-11-25 完场结算）\n\n"
            "- **总推荐**：100 场\n"
            "- **总命中**：60 场\n"
            "- **总命中率**：**60.0%**\n\n"
            "### 1.1 各玩法命中率\n\n"
            "| 玩法 | 推荐数 | 命中数 | 命中率 | 备注 |\n"
            "| :--- | ---: | ---: | ---: | :--- |\n"
            "| 胜平负（1X2） | 100 | 60 | 60.0% | 核心主玩法 |\n"
            "| 亚盘让球 | 100 | 50 | 50.0% | 含赢半 |\n"
            "| 大小球 | 10 | 5 | 50.0% | 仅发布 |\n\n"
            "### 1.2 串关统计\n\n"
            "| 串关类型 | 推荐组合数 | 命中组合数 | 命中率 |\n"
            "| :--- | ---: | ---: | ---: |\n"
            "| **总计** | **10** | **3** | **30.0%** |\n"
            "| 2 串 1 | 10 | 3 | 30.0% |\n\n"
            "### 1.3 各联赛累计分布\n\n"
            "| 联赛 | 推荐数 | 命中数 | 命中率 |\n"
            "| :--- | ---: | ---: | ---: |\n"
            "| 欧罗巴杯 | 10 | 6 | 60.0% |\n\n"
            "### 1.4 残差归因汇总\n\n"
            "| 归因类别 | 定义 | 累计场次 | 治理动作 |\n"
            "| :--- | :--- | ---: | :--- |\n"
            "| `Noise`（随机异常） | UNC | 2 | 记卷宗 |\n"
            "| `Gap-1`（特征维度缺失） | DSC | 1 | 入池 |\n"
            "| `Gap-2`（样本分组错配） | MCB | 0 | 入池 |\n"
            "| `Gap-3`（逻辑适用越界） | MCB | 1 | 收紧 |\n",
            encoding="utf-8",
        )
        day = root / "data" / "2026-11-28"
        cards = day / "cards"
        cards.mkdir(parents=True)
        meta = day / "meta.md"
        meta.write_text(
            "<!-- SCRAPER:SCHEDULE:START -->\n"
            "# 2026-11-28 赛程\n\n"
            "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
            "| 周六001 | 3091001 | 欧罗巴杯 | 球队甲 | 球队乙 | 2026-11-29 01:45 | 已完场 (0:2, 半0:1) | [已推演] | [甲 vs 乙](https://polymarket.com/event/a) |\n"
            "| 周六002 | 3091002 | 英超 | 球队丙 | 球队丁 | 2026-11-29 04:00 | 已完场 (3:1, 半1:1) | [已推演] | [丙 vs 丁](https://polymarket.com/event/b) |\n"
            "<!-- SCRAPER:SCHEDULE:END -->\n\n"
            "## 推荐\n\n"
            "| 场次/时间 | 对阵双方 | 胜负平 | 让球 | 胜/平/负点概率（OO-EPC去水） | 庄家诱盘破译 | Polymarket 真实链接 |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
            "| 周六001 11-29 01:45 | 球队甲 vs 球队乙 | 首选：**负**｜次选：**平** | 球队甲 +1 | 胜 20.0% / 平 20.0% / 负 60.0% | 欧指客低但亚盘满水 | [甲 vs 乙](https://polymarket.com/event/a) |\n"
            "| 周六002 11-29 04:00 | 球队丙 vs 球队丁 | 首选：**负**｜次选：**胜** | 球队丁 -0.25 | 胜 30.0% / 平 24.0% / 负 46.0% | 主伤停下客让平半 | [丙 vs 丁](https://polymarket.com/event/b) |\n",
            encoding="utf-8",
        )
        (cards / "3091001.yaml").write_text(
            "worker_receipt: { state: 'completed', matchId: '3091001', last_tool: 'finish_ontology_task' }\n"
            "announce:\n"
            "  comprehensive_assessment:\n"
            "    picks: { 1x2_primary: '负', 1x2_secondary: '平', ah: '球队甲 +1', ou: '首选小3.0; 次选大3.0' }\n"
            "    oo_epc_probabilities: '胜 20.0% / 平 20.0% / 负 60.0%'\n"
            "    confidence: '中'\n"
            "  memory_summary:\n"
            "    identity: { matchId: '3091001', league: '欧罗巴杯', homeTeam: '球队甲', awayTeam: '球队乙', kickoffTime: '2026-11-29 01:45' }\n"
            "    data_ref: { odds_cutoff: '2026-11-28T20:00:00+08:00', seven_tables_zero_truncation: true, constraints_failed: [], resolve_truncated: false }\n"
            "    decision: { primary: '负', secondary: '平', probabilities: { home: 0.20, draw: 0.20, away: 0.60 }, conformal: { prediction_set: ['A'], alpha_t: 0.13, tier: 'HIGH_CONVICTION', set_size: 1 } }\n"
            "    ten_steps: [{step: 1, answer: '[W1] ok'}]\n",
            encoding="utf-8",
        )
        (cards / "3091002.yaml").write_text(
            "worker_receipt: { state: 'completed', matchId: '3091002', last_tool: 'finish_ontology_task' }\n"
            "announce:\n"
            "  comprehensive_assessment:\n"
            "    picks: { 1x2_primary: '负', 1x2_secondary: '胜', ah: '球队丁 -0.25', ou: '首选小3.25; 次选大3.25' }\n"
            "    oo_epc_probabilities: '胜 30.0% / 平 24.0% / 负 46.0%'\n"
            "    confidence: '中'\n"
            "  memory_summary:\n"
            "    identity: { matchId: '3091002', league: '英超', homeTeam: '球队丙', awayTeam: '球队丁', kickoffTime: '2026-11-29 04:00' }\n"
            "    data_ref: { odds_cutoff: '2026-11-28T20:00:00+08:00', seven_tables_zero_truncation: true, constraints_failed: [], resolve_truncated: false }\n"
            "    decision: { primary: '负', secondary: '胜', probabilities: { home: 0.30, draw: 0.24, away: 0.46 }, conformal: { prediction_set: ['H', 'D', 'A'], alpha_t: 0.13, tier: 'HIGH_ENTROPY_NO_PARLAY', set_size: 3 } }\n"
            "    ten_steps: [{step: 1, answer: '[W1] ok'}]\n",
            encoding="utf-8",
        )
        return meta

    @staticmethod
    def _valid_diagnosis() -> dict:
        return {
            "blind_audit_summary": "两场截稿于赛前5小时，F1/F2反证开关在截稿时均未触发，过程合规无执拗死扛。",
            "aiyer_verdicts": {"3091001": "【未触发】", "3091002": "【未触发】"},
            "hits": {"3091001": "平博60%客胜与大球升满水（仅2球）精准兑现，验证核心去水概率主权。"},
            "ah_only_misses": {"3091001": "亚盘6/7跳升-1.0满水实为阻上而非真弃守，强队半场破门后两球穿盘致+1失手。"},
            "missed_primary": {
                "3091002": {
                    "residual_category": "Gap-3",
                    "key_review": "高熵三解浅盘叠加晚段5/7亚盘齐步回水与交易所抬高客赔，次选胜虽覆盖但首选负失手。",
                    "mz_three_questions": "①平博/必发晚段漂移与e_客<0严格同号；②5/7亚盘自谷点同步回水非单庄假摔；③大小球升3.25揭示高比分杠杆被低估。",
                    "bookmaker_five_dims": {
                        "levitt_bias": "公开伤停题材诱导散户筹码拥挤客让平半，庄家顺势放水出货。",
                        "winkelmann_timing": "末段5/7机构同步反弹+0.06属多流派集体松手而非瞬态洗盘。",
                        "constantinou_cross_market": "静态低水掩盖动态升水斜率，大小球3.25开放局削弱客守稳定性。",
                        "net_payout_vacuum": "主胜3.19精准收割涌入客让平半的拥挤筹码，落入净赔付甜点。",
                        "macri_seven_tables": "七表零截断，主队伤停已全数入表但缺赛前1h官方首发确认。",
                    },
                    "paper_source_ids": ["dmochowski_2026_profit_bias", "ren_2022_kelly_index"],
                    "paper_diagnosis": "高难Type 3浅盘叠加调水与倾向共振时不可用公开伤停二次背书，应严防战法前提越界。",
                    "counterfactual": "赛前平博反向主胜赔率 3.19，若顺晚段5/7亚盘反弹识别反叙事错价，反向主胜具备显著正赔率优势。",
                }
            },
            "bayesian_summary": "sync_day_ledgers 幂等入账完成，主组合维持 DRIFT_WATCH，稳定战法全线 HEALTHY，H1-H7 到期复核。",
            "evo_summary": "evolution_status 新轨迹 106/30 (evolution_due=true)，待批示。",
            "lesson": "高熵浅盘出现5/7亚盘同步回水且缺首发时，禁止拿伤停名单重复计价强套强战法。",
            "strategy_note": "欧罗巴保持稳健优势，持续防范早停缺首发与浅盘晚段齐步回水组合风险。",
        }

    def test_anti_slop_gate_rejects_lazy_or_invalid_diagnosis_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            meta = self._build_sandbox(root)
            orig_meta = meta.read_text(encoding="utf-8")

            bad = self._valid_diagnosis()
            bad["hits"]["3091001"] = "符合赛前判断"  # lazy boilerplate!
            bad["ah_only_misses"]["3091001"] = "错了"  # too short!
            bad["missed_primary"]["3091002"]["paper_source_ids"] = ["fake_paper_2099"]
            bad["missed_primary"]["3091002"]["counterfactual"] = "没有写赔率的空泛反思文本长度凑够二十个字"
            del bad["missed_primary"]["3091002"]["bookmaker_five_dims"]["net_payout_vacuum"]

            res = _MOD.run_render(root, "2026-11-28", bad, apply_write=True)
            self.assertEqual(res["status"], "error")
            self.assertEqual(res["error_code"], "DIAGNOSIS_QUALITY_GATE_FAILED")
            fields = {v["field"] for v in res["violations"]}
            self.assertIn("hits.3091001", fields)
            self.assertIn("ah_only_misses.3091001", fields)
            self.assertIn("missed_primary.3091002.paper_source_ids", fields)
            self.assertIn("missed_primary.3091002.counterfactual", fields)
            self.assertIn("missed_primary.3091002.bookmaker_five_dims.net_payout_vacuum", fields)
            # Zero file mutation on rejection!
            self.assertEqual(meta.read_text(encoding="utf-8"), orig_meta)

    def test_render_apply_two_phase_atomic_writeback_and_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            meta = self._build_sandbox(root)
            orig_schedule = meta.read_text(encoding="utf-8").split("<!-- SCRAPER:SCHEDULE:END -->")[0] + "<!-- SCRAPER:SCHEDULE:END -->"

            # Dry run first
            dry = _MOD.run_render(root, "2026-11-28", self._valid_diagnosis(), apply_write=False)
            self.assertEqual(dry["status"], "ok")
            self.assertEqual(dry["mode"], "dry_run")
            self.assertFalse(dry["meta_updated"])

            # Real two-phase apply in sandbox
            applied = _MOD.run_render(root, "2026-11-28", self._valid_diagnosis(), apply_write=True)
            self.assertEqual(applied["status"], "ok")
            self.assertTrue(applied["meta_updated"])
            self.assertTrue(applied["ledger_04_updated"])

            new_meta = meta.read_text(encoding="utf-8")
            # Schedule block preserved byte-for-byte!
            self.assertTrue(new_meta.startswith(orig_schedule))
            self.assertIn("统计写入：已入账", new_meta)
            self.assertIn("half_time=0:1", new_meta)
            self.assertIn("half_time=1:1", new_meta)
            # Auto-injected verbatim English quotes from live matrix!
            self.assertIn("A lean is thus worthless without shading", new_meta)
            self.assertIn("utilisation of the Kelly Index", new_meta)
            self.assertIn("足球庄家倍率精算师", new_meta)

            # 04 ledger updated accurately (pure numbers, new league 英超 added, Gap-3 1->2)
            new_04 = (root / "skills" / "post-review" / "references" / "04-累计战绩与复盘总表.md").read_text(encoding="utf-8")
            self.assertIn("| 胜平负（1X2） | 102 | 61 | 59.8% |", new_04)
            self.assertIn("| 亚盘让球 | 102 | 50 | 49.0% |", new_04)
            self.assertIn("| 欧罗巴杯 | 11 | 7 | 63.6% |", new_04)
            self.assertIn("| 英超 | 1 | 0 | 0.0% |", new_04)
            self.assertIn("| `Gap-3`（逻辑适用越界） | MCB | 2 | 收紧 |", new_04)
            self.assertNotIn("3091001", new_04)
            self.assertNotIn("球队甲", new_04)

            # Second apply without --force-replace is blocked!
            dup = _MOD.run_render(root, "2026-11-28", self._valid_diagnosis(), apply_write=True)
            self.assertEqual(dup["status"], "error")
            self.assertEqual(dup["error_code"], "ALREADY_POSTED_IN_META")

    def test_render_cli_strips_utf8_bom_on_stdin(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            self._build_sandbox(root)
            bom_payload = b"\xef\xbb\xbf" + json.dumps(self._valid_diagnosis(), ensure_ascii=False).encode("utf-8")
            proc = subprocess.run(
                [sys.executable, str(_SETTLE_PATH), "--repo-root", str(root), "--sales-date", "2026-11-28", "--phase", "render", "--diagnosis-stdin"],
                input=bom_payload,
                capture_output=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr.decode("utf-8", errors="replace"))
            out = json.loads(proc.stdout.decode("utf-8"))
            self.assertEqual(out["status"], "ok")
            self.assertEqual(out["quality_gate"], "PASSED")

    def test_render_includes_untraded_matches_in_7col_table(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            meta = self._build_sandbox(root)
            txt = meta.read_text(encoding="utf-8").replace(
                "<!-- SCRAPER:SCHEDULE:END -->",
                "| 周六003 | 3091003 | 西甲 | 球队戊 | 球队己 | 2026-11-29 04:00 | 已完场 (1:0, 半0:0) | [未抓] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->",
            )
            meta.write_text(txt, encoding="utf-8")
            dry = _MOD.run_render(root, "2026-11-28", self._valid_diagnosis(), apply_write=False)
            self.assertEqual(dry["status"], "ok")
            self.assertIn(
                "| 周六003 11-29 04:00 | 球队戊 **1:0** 球队己 | [赛前未推演/不可评分] | [赛前未推演/不可评分] | — | 赛前未推演，排除分母。 | [官方未开盘] |",
                dry["table_7col"],
            )


if __name__ == "__main__":
    unittest.main()
