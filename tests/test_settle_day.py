"""Unit, anti-slop gate, sandbox two-phase writeback, and golden regression tests for settle_day.py & ingest_spider."""

from __future__ import annotations

import ast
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

    def test_sporttery_hcap_direct_settle_ah_and_raw_json_rejection(self) -> None:
        # Direct Sporttery [±N]让胜/让平/让负 settlement inside settle_ah (never inverted by team prefix)
        r_p1 = _MOD.settle_ah("[+1]让胜", "主队A", "客队B", 0, 0)
        self.assertEqual((r_p1["parse_status"], r_p1["result"], r_p1["credit"], r_p1["denom"]), ("ok", "full_win", 1.0, 1))
        r_m1 = _MOD.settle_ah("主队A [-1]让负", "主队A", "客队B", 0, 0)
        self.assertEqual((r_m1["parse_status"], r_m1["result"], r_m1["credit"], r_m1["denom"]), ("ok", "full_win", 1.0, 1))
        r_eq_hit = _MOD.settle_ah("【-1】让平", "主队A", "客队B", 1, 0)
        self.assertEqual((r_eq_hit["parse_status"], r_eq_hit["result"], r_eq_hit["credit"]), ("ok", "full_win", 1.0))
        r_eq_miss = _MOD.settle_ah("【-1】让平", "主队A", "客队B", 2, 0)
        self.assertEqual((r_eq_miss["parse_status"], r_eq_miss["result"], r_eq_miss["credit"]), ("ok", "full_loss", 0.0))

        # Raw unpacked compact JSON missing announce.memory_summary MUST fail _extract_card explicitly
        with tempfile.TemporaryDirectory() as td:
            raw_card = pathlib.Path(td) / "2981563.yaml"
            raw_card.write_text('{"meta":{"matchId":"2981563"},"picks":{"1x2_primary":"平"}}', encoding="utf-8")
            ext = _MOD._extract_card(raw_card)
            self.assertIn("parse_error", ext)
            self.assertIn("announce.memory_summary", ext["parse_error"])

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
                "| 周六003 11-29 04:00 | 球队戊 **1:0** 球队己 | [赛前未推演/不可评分] | [赛前未推演/不可评分] | [赛前未推演/不可评分] | — | 赛前未推演，排除分母。 | [官方未开盘] |",
                dry["table_8col"],
            )


class TestPureOddsGovernanceAudit(unittest.TestCase):
    @staticmethod
    def _write_card(
        cards_dir: pathlib.Path,
        mid: str,
        wiki_scan_yaml: str,
        conformal_yaml: str,
        wiki_hits_yaml: str = "[]",
        ca_va_line: str = "",
    ) -> None:
        (cards_dir / f"{mid}.yaml").write_text(
            f"worker_receipt: {{ state: 'completed', matchId: '{mid}', last_tool: 'finish_ontology_task' }}\n"
            "announce:\n"
            "  comprehensive_assessment:\n"
            "    picks: { 1x2_primary: '胜', 1x2_secondary: '平', ah: '主队A -0.5', ou: '首选大2.5; 次选小2.5' }\n"
            "    oo_epc_probabilities: '胜 55.0% / 平 25.0% / 负 20.0%'\n"
            "    confidence: '中'\n"
            + (f"    {ca_va_line}\n" if ca_va_line else "")
            + "  memory_summary:\n"
            f"    identity: {{ matchId: '{mid}', league: '英超', homeTeam: '主队A', awayTeam: '客队B', kickoffTime: '2026-11-29 01:45' }}\n"
            f"    wiki_scan: {wiki_scan_yaml}\n"
            f"    wiki_hits: {wiki_hits_yaml}\n"
            "    data_ref: { odds_cutoff: '2026-11-28T20:00:00+08:00', seven_tables_zero_truncation: true, constraints_failed: [], resolve_truncated: false }\n"
            f"    decision: {{ primary: '胜', secondary: '平', probabilities: {{ home: 0.55, draw: 0.25, away: 0.20 }}, conformal: {conformal_yaml} }}\n"
            "    ten_steps:\n"
            + "".join(f"      - {{ step: {i}, answer: '[W1] ok' }}\n" for i in range(1, 11)),
            encoding="utf-8",
        )

    def test_audit_flags_missing_bandit_or_missing_shadow_list_and_stale_va(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-11-28"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周六001 | 3092001 | 英超 | 主队A | 客队B | 2026-11-29 01:45 | 已完场 (2:0, 半1:0) | [已推演] | [官方未开盘] |\n"
                "| 周六002 | 3092002 | 英超 | 主队C | 客队D | 2026-11-29 03:00 | 已完场 (1:1, 半0:0) | [已推演] | [官方未开盘] |\n"
                "| 周六003 | 3092003 | 英超 | 主队E | 客队F | 2026-11-29 04:00 | 已完场 (0:1, 半0:0) | [已推演] | [官方未开盘] |\n"
                "| 周六004 | 3092004 | 英超 | 主队G | 客队H | 2026-11-29 05:00 | 已完场 (2:1, 半1:1) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            # Card 1: matched=4, missing exploration_mode + venn_abers_status='ok' missing venn_abers_overlap
            self._write_card(
                cards,
                "3092001",
                "{ table: 'index.md#三', rows: 9, matched: 4 }",
                "{ tier: 'HIGH_CONVICTION', set_size: 1, venn_abers_status: 'ok' }",
            )
            # Card 2: matched=4, omits shadow_candidates + split-brain VA overlap (conf=false, ca omitted)
            self._write_card(
                cards,
                "3092002",
                "{ table: 'index.md#三', rows: 9, matched: 4, exploration_mode: 'bayes_ucb', context_bucket: 'top5:even_shallow', residual_selected: 'playbooks/head-fake.md' }",
                "{ tier: 'DUAL_NEEDED', set_size: 2, venn_abers_status: 'ok', venn_abers_overlap: false }",
            )
            # Card 3: bare-string shadow_candidates copied from bayesian_select_playbooks -> rejected!
            self._write_card(
                cards,
                "3092003",
                "{ table: 'index.md#三', rows: 9, matched: 3, exploration_mode: 'bayes_ucb', context_bucket: 'top5:mid', residual_selected: 'playbooks/head-fake.md', shadow_candidates: ['playbooks/reverse-inducement.md'] }",
                "{ tier: 'DUAL_NEEDED', set_size: 2, venn_abers_status: 'ok', venn_abers_overlap: false }",
                ca_va_line="venn_abers_overlap: false",
            )
            # Card 4: under-reported matched=2 yet 3 prefixed playbook wiki_hits -> still caught!
            self._write_card(
                cards,
                "3092004",
                "{ table: 'index.md#三', rows: 9, matched: 2 }",
                "{ tier: 'DUAL_NEEDED', set_size: 2, venn_abers_status: 'unready' }",
                wiki_hits_yaml="[{page: 'skills/deep-analysis/wiki/playbooks/a.md'}, {page: 'wiki/playbooks/b.md'}, {page: 'playbooks/c.md'}]",
            )
            res = _MOD.run_day(root, "2026-11-28", "audit")
            self.assertEqual(res["status"], "ok")
            self.assertTrue(res["scores_masked"])
            ga = res["governance_audit"]
            self.assertEqual(ga["matched_ge3_count"], 4)
            self.assertEqual(ga["bandit_wired_count"], 0)
            self.assertEqual(ga["missing_bandit_ids"], ["3092001", "3092002", "3092003", "3092004"])
            # Card 1 missing both + Card 2 split-brain (missing comprehensive_assessment mirror) = 2
            self.assertEqual(ga["missing_va_overlap_count"], 2)
            self.assertEqual([c["b"] for c in res["cards"]], ["missing", "missing", "missing", "missing"])
            dumped = json.dumps(res, ensure_ascii=False, separators=(",", ":"))
            self.assertNotIn("full_time", dumped)
            self.assertNotIn("2:0", dumped)

    def test_audit_passes_wired_bandit_valid_draft_shadows_and_va_overlap(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-11-28"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周六001 | 3092011 | 英超 | 主队A | 客队B | 2026-11-29 01:45 | 未开赛 | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            self._write_card(
                cards,
                "3092011",
                "{ table: 'index.md#三', rows: 9, matched: 4, exploration_mode: 'bayes_ucb', context_bucket: 'top5:even_shallow', residual_selected: 'playbooks/head-fake.md', shadow_candidates: [{ page: 'H1', direction: '主不败（受让端）' }, { page: 'H7', direction: '受让不败' }, { page: 'playbooks/reverse-inducement.md', direction: '主不败' }] }",
                "{ tier: 'DUAL_NEEDED', set_size: 2, venn_abers_status: 'ok', venn_abers_overlap: true }",
                ca_va_line="venn_abers_overlap: true",
            )
            res = _MOD.run_day(root, "2026-11-28", "audit")
            ga = res["governance_audit"]
            self.assertEqual(ga["matched_ge3_count"], 1)
            self.assertEqual(ga["bandit_wired_count"], 1)
            self.assertEqual(ga["missing_bandit_ids"], [])
            self.assertEqual(ga["shadow_total"], 3)
            # H1 (valid 1X2 '主不败') counted; H7 (AH-only '受让不败') excluded matching sync.py!
            self.assertEqual(ga["draft_shadow_ids"], ["H1"])
            self.assertEqual(ga["va_overlap_count"], 1)
            self.assertEqual(ga["missing_va_overlap_count"], 0)
            self.assertEqual(res["cards"][0]["b"], "ok")
            self.assertTrue(res["cards"][0]["va_ov"])

    def test_audit_legacy_cards_stay_under_8kb_utf8_and_conservation_ok(self) -> None:
        res = _MOD.run_day(_REPO_ROOT, "2026-11-26", "audit")
        self.assertEqual(res["status"], "ok")
        self.assertTrue(res["scores_masked"])
        self.assertTrue(res["conservation_all_ok"])
        self.assertIn("governance_audit", res)
        ga = res["governance_audit"]
        self.assertGreaterEqual(ga["matched_ge3_count"], 1)
        self.assertEqual(ga["bandit_wired_count"], 0)
        dumped = json.dumps(res, ensure_ascii=False, separators=(",", ":"))
        self.assertLess(len(dumped.encode("utf-8")), 5500)


class TestParlaysAndZeroMissNullableRendering(unittest.TestCase):
    def _write_settled_card(self, cards: pathlib.Path, mid: str, home: str, away: str, primary: str, secondary: str, ah: str) -> None:
        (cards / f"{mid}.yaml").write_text(
            f"worker_receipt: {{ state: 'completed', matchId: '{mid}', ontology_version: 'ontology_v10', last_tool: 'finish_ontology_task' }}\n"
            "announce:\n"
            "  comprehensive_assessment:\n"
            f"    picks: {{ 1x2_primary: '{primary}', 1x2_secondary: '{secondary}', ah: '{ah}', ou: '首选小2.5; 次选小2.25' }}\n"
            "    oo_epc_probabilities: '胜 34.0% / 平 33.0% / 负 33.0%'\n"
            "    confidence: '中'\n"
            "  memory_summary:\n"
            "    card_version: 3\n"
            f"    identity: {{ matchId: '{mid}', league: '欧国联', homeTeam: '{home}', awayTeam: '{away}', kickoffTime: '2026-11-29 03:00' }}\n"
            "    wiki_scan: { table: 'index.md#三', rows: 9, matched: 1 }\n"
            "    wiki_hits: []\n"
            "    data_ref: { ontology_version: 'ontology_v10', odds_cutoff: '2026-11-29T01:00:00+08:00', seven_tables_zero_truncation: true, constraints_failed: [], resolve_truncated: false, task_completion: { status: 'completed', verified_by: 'finish_ontology_task' }, research: { analysis_phase: 'prematch' } }\n"
            "    decision:\n"
            f"      primary: '{primary}'\n"
            f"      secondary: '{secondary}'\n"
            "      probabilities: { home: 0.34, draw: 0.33, away: 0.33 }\n"
            "      conformal: { status: 'insufficient_calibration', prediction_set: null, tier: null, venn_abers_status: 'unready', venn_abers_overlap: null }\n"
            "    ten_steps:\n"
            + "".join(f"      - {{ step: {i}, answer: '[W{min(i, 7)}] ok' }}\n" for i in range(1, 11))
            + "    falsifiers: [{ id: 'F1', trigger: 't1' }]\n",
            encoding="utf-8",
        )

    def test_nonbold_sporttery_parlays_1x2_skip_and_manual_check_exclusion(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-11-28"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周日001 | 3093001 | 欧国联 | 主队甲 | 客队乙 | 2026-11-29 03:00 | 已完场 (1:1, 半0:0) | [已推演] | [官方未开盘] |\n"
                "| 周日002 | 3093002 | 欧国联 | 主队丙 | 客队丁 | 2026-11-29 03:00 | 已完场 (2:0, 半1:0) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n\n"
                "## 推荐\n\n"
                "| 场次/时间 | 对阵双方 | 胜负平 | 让球 | 胜/平/负点概率（OO-EPC去水） | 庄家诱盘破译 | Polymarket 真实链接 |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周日001 11-29 03:00 | 主队甲 vs 客队乙 | 首选：**平**｜次选：**胜** | 主队甲 +0.5 | 胜 34.0% / 平 33.0% / 负 33.0% | 锁平 | [官方未开盘] |\n"
                "| 周日002 11-29 03:00 | 主队丙 vs 客队丁 | 首选：**胜**｜次选：**平** | 主队丙 -1.0 | 胜 54.0% / 平 26.0% / 负 20.0% | 阻上 | [官方未开盘] |\n\n"
                "- 串关资格说明：本轮 1X2 高熵不足两场，稳健 0 组\n"
                "- 博高赔混投 2 串 1：主队甲 vs 客队乙 [+1]让胜（1.72） × 主队丙 vs 客队丁 [-1]让胜（2.10）｜联合 15.80%\n"
                "- **稳健 2 串 1**：周日001 主队甲 vs 客队乙 平局（3.10） × 周日002 主队丙 vs 客队丁 胜（1.80）｜联合 18.00%\n"
                "- 混投 2 串 1：主队甲 vs 客队乙 特殊角球（2.00） × 主队丙 vs 客队丁 胜（1.80）｜联合 9.00%\n",
                encoding="utf-8",
            )
            self._write_settled_card(cards, "3093001", "主队甲", "客队乙", "平", "胜", "主队甲 0.0")
            self._write_settled_card(cards, "3093002", "主队丙", "客队丁", "胜", "平", "主队丙 -1.0")
            parsed = _MOD.parse_meta_md(day / "meta.md", mask_scores=False)
            self.assertEqual(len(parsed["parlays"]), 3)
            bundle = _MOD._compute_day_bundle(root, "2026-11-28", mask_scores=False)
            self.assertEqual(bundle["status"], "ok")
            ds = bundle["daily_summary"]
            # Parlay 1: both legs are handicap ([+1]让胜 × [-1]让胜) -> actual parlay_type='2 串 1' (NOT fooled by '混投' label!)
            # Parlay 2: both legs are 1X2 (平局 × 胜) -> '2 串 1'
            # Parlay 3: 特殊角球 manual_check_required => excluded from automatic loss denominator!
            self.assertEqual(ds["parlays_count"], 2)
            self.assertEqual(ds["parlays_hits"], 2)
            self.assertEqual(ds["parlays_manual_count"], 1)
            self.assertEqual(bundle["parlays"][0]["parlay_type"], "2 串 1")
            self.assertEqual(bundle["parlays"][1]["parlay_type"], "2 串 1")

    def test_zero_miss_zero_evaluated_and_nullable_rates_render_no_none_pct(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-11-28"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周日001 | 3093011 | 欧国联 | 主队甲 | 客队乙 | 2026-11-29 03:00 | 已完场 (1:1, 半0:0) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            # AH 0.0 on 1:1 -> push (ah_denom=0 -> ah_rate=None); conformal cold-start -> conformal_raw_rate=None
            self._write_settled_card(cards, "3093011", "主队甲", "客队乙", "平", "胜", "主队甲 0.0")
            bundle = _MOD._compute_day_bundle(root, "2026-11-28", mask_scores=False)
            diag = {
                "blind_audit_summary": "Aiyer 盲审通过。",
                "aiyer_verdicts": {"3093011": "F1/F2均未触发"},
                "hits": {"3093011": "临盘锁平逻辑兑现"},
                "missed_primary": {},
                "ah_only_misses": {},
                "lesson": "冷启动日零失手。",
                "bayesian_summary": "健康",
                "evo_summary": "新轨迹 1/30",
                "strategy_note": "维持现行策略",
            }
            md_text, _ = _MOD._build_post_review_markdown(bundle, diag, {}, "待写", "已投递")
            self.assertNotIn("None%", md_text)
            self.assertIn("冷启动未就绪", md_text)
            self.assertIn("零失手复核", md_text)
            self.assertNotIn("❌ **未中（0 场", md_text)
            self.assertNotIn("🔄 **反事实分析", md_text)

            # 0 evaluated matches with mean_brier=None/mean_ign=None must emit zero 'None' strings
            bundle_zero = dict(bundle)
            bundle_zero["matches"] = []
            bundle_zero["daily_summary"] = {
                **bundle["daily_summary"],
                "evaluated_count": 0, "1x2_primary_hits": 0, "1x2_primary_rate": None,
                "1x2_dual_hits": 0, "1x2_dual_rate": None, "ah_denom": 0, "ah_credit": 0.0, "ah_rate": None,
                "mean_brier": None, "mean_ign": None,
            }
            md_zero, _ = _MOD._build_post_review_markdown(bundle_zero, diag, {}, "待写", "已投递")
            self.assertNotIn("None", md_zero)
            self.assertNotIn("零失手复核", md_zero)

    def test_parlay_edge_cases_nullable_missed_brier_and_zero_denom_ledger04(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-11-28"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周日001 | 3093021 | 欧国联 | 主队甲 | 客队乙 | 2026-11-29 03:00 | 已完场 (1:1, 半0:0) | [已推演] | [官方未开盘] |\n"
                "| 周日002 | 3093022 | 欧国联 | 主队丙 | 客队丁 | 2026-11-29 03:00 | 已完场 (2:0, 半1:0) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n\n"
                "## 推荐\n\n"
                "- 博高赔混投 2 串 1：主队甲 vs 客队乙 [+1]让胜（1.72） × 主队丙 vs 客队丁 **胜**（1.80）｜稳健 0 组\n"
                "- **稳健 2 串 1：** [主队甲 vs 客队乙](https://example.com) `平`（3.10） × 主队丙 VS 客队丁 主队丙 -0.5（1.90）\n",
                encoding="utf-8",
            )
            self._write_settled_card(cards, "3093021", "主队甲", "客队乙", "平", "胜", "主队甲 0.0")
            self._write_settled_card(cards, "3093022", "主队丙", "客队丁", "胜", "平", "主队丙 -1.0")
            parsed = _MOD.parse_meta_md(day / "meta.md", mask_scores=False)
            self.assertEqual(len(parsed["parlays"]), 2)
            bundle = _MOD._compute_day_bundle(root, "2026-11-28", mask_scores=False)
            self.assertEqual(bundle["daily_summary"]["parlays_count"], 2)
            self.assertEqual(bundle["daily_summary"]["parlays_hits"], 2)
            self.assertEqual(bundle["daily_summary"]["parlays_manual_count"], 0)
            # Both parlays genuinely mix handicap + 1X2 legs -> classified as '混合串'
            self.assertEqual([pr["parlay_type"] for pr in bundle["parlays"]], ["混合串", "混合串"])

            # Verify header '待办：无' (zero duplication of evo_summary) and per-parlay '📈 **串关复盘**：' rendering
            md_parlay, _ = _MOD._build_post_review_markdown(
                bundle,
                {
                    "blind_audit_summary": "Aiyer 盲审通过。",
                    "aiyer_verdicts": {"3093021": "未触发", "3093022": "未触发"},
                    "hits": {"3093021": "锁平命中", "3093022": "主胜命中"},
                    "ah_only_misses": {},
                    "missed_primary": {},
                    "lesson": "串关明细核验。",
                    "bayesian_summary": "健康",
                    "evo_summary": "evolution_status=3/30",
                    "strategy_note": "维持",
                },
                {},
                "已入账",
                "已投递",
            )
            self.assertIn("；待办：无", md_parlay)
            self.assertNotIn("；待办：evolution_status", md_parlay)
            self.assertIn("📈 **串关复盘**：", md_parlay)
            self.assertIn("（混合串）", md_parlay)
            self.assertIn("→ ✅ 命中", md_parlay)

            # Missed card with brier=None / ign=None renders cleanly with '—' instead of crashing
            bundle_nb = dict(bundle)
            m0 = dict(bundle["matches"][0])
            m0["1x2"] = {**m0["1x2"], "primary_hit": False, "verdict": "❌ 首选未中"}
            m0["brier"] = None
            m0["ign"] = None
            m0["residual_e"] = None
            bundle_nb["matches"] = [m0]
            bundle_nb["daily_summary"] = {
                **bundle["daily_summary"],
                "evaluated_count": 1,
                "1x2_primary_hits": 0,
                "1x2_primary_rate": 0.0,
                "mean_brier": None,
                "mean_ign": None,
            }
            diag_nb = {
                "blind_audit_summary": "Aiyer 盲审通过。",
                "aiyer_verdicts": {"3093021": "未触发"},
                "hits": {},
                "ah_only_misses": {},
                "missed_primary": {
                    "3093021": {
                        "residual_category": "Noise",
                        "key_review": "无概率快照复核。",
                        "mz_three_questions": "无概率样本仅复核盘口。",
                        "bookmaker_five_dims": {
                            "levitt_bias": "大众偏见复核。",
                            "winkelmann_timing": "时序震仓复核。",
                            "constantinou_cross_market": "跨市场张力复核。",
                            "net_payout_vacuum": "净赔付甜点复核。",
                            "macri_seven_tables": "七表完整复核。",
                        },
                        "paper_source_ids": [],
                        "paper_diagnosis": "随机波动。",
                        "counterfactual": "平博赔率 3.10 复核。",
                    }
                },
                "lesson": "缺概率卡片安全降级。",
                "bayesian_summary": "健康",
                "evo_summary": "0/30",
                "strategy_note": "维持",
            }
            md_nb, _ = _MOD._build_post_review_markdown(bundle_nb, diag_nb, {}, "待写", "已投递")
            self.assertIn("Brier=—, IGN=—", md_nb)
            self.assertNotIn("None", md_nb)

            # _update_ledger_04 with zero-denom markets must emit '—', never 'None%'
            p04 = root / "04.md"
            p04.write_text(
                "## 1. 累计战绩汇总（截至 2026-11-27 完场结算）\n\n"
                "- **总推荐**：0 场\n- **总命中**：0 场\n- **总命中率**：**—**\n\n"
                "### 1.1 各玩法命中率\n\n"
                "| 玩法 | 推荐数 | 命中数 | 命中率 | 备注 |\n"
                "| :--- | ---: | ---: | ---: | :--- |\n"
                "| 胜平负（1X2） | 0 | 0 | — | 主玩法 |\n"
                "| 亚盘让球 | 0 | 0 | — | 含赢半 |\n"
                "| 大小球 | 0 | 0 | — | 仅发布 |\n\n"
                "### 1.2 串关统计\n\n"
                "| 串关类型 | 推荐组合数 | 命中组合数 | 命中率 |\n"
                "| :--- | ---: | ---: | ---: |\n"
                "| **总计** | **0** | **0** | **—** |\n"
                "| 2 串 1 | 0 | 0 | — |\n\n"
                "### 1.3 各联赛累计分布\n\n"
                "| 联赛 | 推荐数 | 命中数 | 命中率 |\n"
                "| :--- | ---: | ---: | ---: |\n\n"
                "### 1.4 残差归因汇总\n\n"
                "| 归因类别 | 定义 | 累计场次 | 治理动作 |\n"
                "| :--- | :--- | ---: | :--- |\n"
                "| `Noise`（随机异常） | UNC | 0 | 记卷宗 |\n",
                encoding="utf-8",
            )
            zero_bundle = {
                "sales_date": "2026-11-28",
                "matches": [],
                "ledger_04_projection": {
                    "projected_after": {
                        "1x2": {"rec": 0, "hit": 0, "rate": None},
                        "ah": {"rec": 0, "hit": 0.0, "rate": None},
                        "ou": {"rec": 0, "hit": 0.0, "rate": None},
                        "parlays_total": {"rec": 0, "hit": 0, "rate": None},
                        "parlays_by_type": {"2 串 1": {"after": {"rec": 0, "hit": 0, "rate": None}}},
                        "leagues": {"欧国联": {"after": {"rec": 0, "hit": 0, "rate": None}}},
                    }
                },
            }
            _MOD._update_ledger_04(p04, zero_bundle, {"missed_primary": {}})
            updated_04 = p04.read_text(encoding="utf-8")
            self.assertNotIn("None", updated_04)
            self.assertIn("| 胜平负（1X2） | 0 | 0 | — | 主玩法 |", updated_04)
            self.assertIn("| 欧国联 | 0 | 0 | — |", updated_04)

    def test_parlay_strategy_tiers_ah_half_win_payout_and_ledger04_roi(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            ref_dir = root / "skills" / "post-review" / "references"
            ref_dir.mkdir(parents=True)
            p04 = ref_dir / "04-累计战绩与复盘总表.md"
            p04.write_text(
                "## 1. 累计战绩汇总（截至 2026-11-27 完场结算）\n\n"
                "- **总推荐**：10 场\n- **总命中**：6 场\n- **总命中率**：**60.0%**\n\n"
                "### 1.1 各玩法命中率\n\n"
                "| 玩法 | 推荐数 | 命中数 | 命中率 | 备注 |\n"
                "| :--- | ---: | ---: | ---: | :--- |\n"
                "| 胜平负（1X2） | 10 | 6 | 60.0% | 主玩法 |\n"
                "| 亚盘让球 | 10 | 5 | 50.0% | 含赢半 |\n"
                "| 大小球 | 0 | 0 | — | 仅发布 |\n\n"
                "### 1.2 串关统计\n\n"
                "| 串关类型 | 推荐组合数 | 命中组合数 | 命中率 |\n"
                "| :--- | ---: | ---: | ---: |\n"
                "| **总计** | **81** | **25** | **30.9%** |\n"
                "| 2 串 1 | 64 | 19 | 29.7% |\n"
                "| 混合串 | 4 | 1 | 25.0% |\n\n"
                "### 1.2.1 2 串 1 策略分栏与等额 ROI\n\n"
                "| 策略分栏 | 推荐组合数 | 命中组合数 | 命中率 | 累计实收(u) | 净盈亏(u) | 等额 ROI |\n"
                "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |\n"
                "| **新账合计** | **5** | **1** | **20.0%** | **14.48** | **+9.48** | **+189.6%** |\n"
                "| 稳健/次稳 2 串 1 | 2 | 0 | 0.0% | 0.00 | -2.00 | -100.0% |\n"
                "| 博高赔 2 串 1 | 3 | 1 | 33.3% | 14.48 | +11.48 | +382.7% |\n\n"
                "### 1.3 各联赛累计分布\n\n"
                "| 联赛 | 推荐数 | 命中数 | 命中率 |\n"
                "| :--- | ---: | ---: | ---: |\n"
                "| 欧国联 | 10 | 6 | 60.0% |\n\n"
                "### 1.4 残差归因汇总\n\n"
                "| 归因类别 | 定义 | 累计场次 | 治理动作 |\n"
                "| :--- | :--- | ---: | :--- |\n"
                "| `Noise`（随机异常） | UNC | 1 | 记卷宗 |\n",
                encoding="utf-8",
            )
            day = root / "data" / "2026-11-28"
            cards = day / "cards"
            cards.mkdir(parents=True)
            # Match 1: 0:0 (平 wins; 主队甲 +0.25 half-wins -> factor=(2.00+1)/2=1.50)
            # Match 2: 1:2 (负 wins)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周六001 | 3094001 | 欧国联 | 主队甲 | 客队乙 | 2026-11-29 03:00 | 已完场 (0:0, 半0:0) | [已推演] | [官方未开盘] |\n"
                "| 周六002 | 3094002 | 欧国联 | 主队丙 | 客队丁 | 2026-11-29 03:00 | 已完场 (1:2, 半0:1) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n\n"
                "## 推荐\n\n"
                "- **稳健 2 串 1**：主队甲 vs 客队乙 主队甲 +0.25（亚盘 @ 1.00） × 主队丙 vs 客队丁 胜（体彩 1.75 / 平博 1.90）｜联合 25%\n"
                "- **次稳对冲 2 串 1**：主队甲 vs 客队乙 主队甲 +0.25（2.00） × 主队丙 vs 客队丁 负（2.40）｜联合 20%\n"
                "- **博高赔混投 2 串 1**：主队甲 vs 客队乙 平（3.20） × 主队丙 vs 客队丁 负（3.50）｜联合 8.5%\n"
                "- **博高赔 2 串 1**：主队甲 vs 客队乙 胜 × 主队丙 vs 客队丁 胜｜缺赔率测试不入ROI分母\n",
                encoding="utf-8",
            )
            self._write_settled_card(cards, "3094001", "主队甲", "客队乙", "平", "负", "主队甲 +0.25")
            self._write_settled_card(cards, "3094002", "主队丙", "客队丁", "负", "胜", "客队丁 +0.5")

            bundle = _MOD._compute_day_bundle(root, "2026-11-28", mask_scores=False)
            prs = bundle["parlays"]
            self.assertEqual(len(prs), 4)
            # Parlay 0: 稳健/次稳 2 串 1, quoted 2.00 * 1.90 = 3.80, missed -> payout 0.00
            self.assertEqual((prs[0]["parlay_tier"], prs[0]["quoted_odds"], prs[0]["hit"], prs[0]["payout_units"]), ("稳健/次稳 2 串 1", 3.8, False, 0.0))
            # Parlay 1: 次稳对冲 -> 稳健/次稳 2 串 1, AH +0.25 on 0:0 is half_win -> factor 1.50 * 2.40 = 3.60!
            self.assertEqual((prs[1]["parlay_tier"], prs[1]["quoted_odds"], prs[1]["hit"], prs[1]["payout_units"]), ("稳健/次稳 2 串 1", 4.8, True, 3.6))
            # Parlay 2: 博高赔 2 串 1, 3.20 * 3.50 = 11.20 full win!
            self.assertEqual((prs[2]["parlay_tier"], prs[2]["quoted_odds"], prs[2]["hit"], prs[2]["payout_units"]), ("博高赔 2 串 1", 11.2, True, 11.2))
            # Parlay 3: missing leg odds -> roi_tracked=False (no selection bias!)
            self.assertEqual((prs[3]["parlay_tier"], prs[3]["roi_tracked"], prs[3]["payout_units"]), ("博高赔 2 串 1", False, None))

            _MOD._update_ledger_04(p04, bundle, {"missed_primary": {}})
            new_04 = p04.read_text(encoding="utf-8")
            # 稳健/次稳: rec 2+2=4, hit 0+1=1 (25.0%), stake 2+2=4, ret 0.00+3.60=3.60, net -0.40, ROI -10.0%
            self.assertIn("| 稳健/次稳 2 串 1 | 4 | 1 | 25.0% | 3.60 | -0.40 | -10.0% |", new_04)
            # 博高赔: rec 3+2=5, hit 1+1=2 (40.0%), stake 3+1=4 (missing-odds leg excluded from stake!), ret 14.48+11.20=25.68, net +21.68, ROI +542.0%
            self.assertIn("| 博高赔 2 串 1 | 5 | 2 | 40.0% | 25.68 | +21.68 | +542.0% |", new_04)
            # 新账合计: rec 5+4=9, hit 1+2=3 (33.3%), stake 5+3=8, ret 14.48+14.80=29.28, net +21.28, ROI +266.0%
            self.assertIn("| **新账合计** | **9** | **3** | **33.3%** | **29.28** | **+21.28** | **+266.0%** |", new_04)

    def test_parlay_match_code_single_team_legs_with_parenthetical_label(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-11-29"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周日012 | 3003968 | 英超 | 桑德兰 | 托特纳姆热刺 | 2026-11-29 22:05 | 已完场 (0:2, 半0:1) | [已推演] | [官方未开盘] |\n"
                "| 周日013 | 3003961 | 英超 | 水晶宫 | 赫尔城 | 2026-11-29 22:05 | 已完场 (2:3, 半0:1) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n\n"
                "## 推荐\n\n"
                "- 博高赔混投 2 串 1（精锐 1 组）：周日012 桑德兰 平（3.47） × 周日013 赫尔城 负（3.75）｜平博去水联合概率 7.19%（参考赔率 13.01x）\n"
                "- 博高赔 2 串 1（精锐 1 组）：周日012 托特纳姆热刺 负（1.99） × 周日013 赫尔城 负（3.75）｜命中验证\n",
                encoding="utf-8",
            )
            self._write_settled_card(cards, "3003968", "桑德兰", "托特纳姆热刺", "负", "平", "主 +0.5")
            self._write_settled_card(cards, "3003961", "水晶宫", "赫尔城", "胜", "负", "客 +0.5")

            bundle = _MOD._compute_day_bundle(root, "2026-11-29", mask_scores=False)
            prs = bundle["parlays"]
            self.assertEqual(len(prs), 2)
            # Parlay 0: leg1 平 missed (0:2 -> 负), leg2 负 hit (2:3 -> 负) -> overall miss, fully parsed
            self.assertEqual(prs[0]["parse_status"], "ok")
            self.assertEqual((prs[0]["parlay_type"], prs[0]["parlay_tier"]), ("2 串 1", "博高赔 2 串 1"))
            self.assertEqual((prs[0]["quoted_odds"], prs[0]["hit"], prs[0]["roi_tracked"], prs[0]["payout_units"]), (13.01, False, True, 0.0))
            self.assertEqual((prs[0]["legs"][0]["hit"], prs[0]["legs"][1]["hit"]), (False, True))
            # Parlay 1: both legs hit -> full win payout 1.99 * 3.75 = 7.46
            self.assertEqual(prs[1]["parse_status"], "ok")
            self.assertEqual((prs[1]["quoted_odds"], prs[1]["hit"], prs[1]["roi_tracked"], prs[1]["payout_units"]), (7.46, True, True, 7.46))

    def test_parlay_match_code_guard_degrades_on_unknown_missing_or_mismatched_team(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-11-29"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周日012 | 3003968 | 英超 | 桑德兰 | 托特纳姆热刺 | 2026-11-29 22:05 | 已完场 (0:2, 半0:1) | [已推演] | [官方未开盘] |\n"
                "| 周日013 | 3003961 | 英超 | 水晶宫 | 赫尔城 | 2026-11-29 22:05 | 已完场 (2:3, 半0:1) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n\n"
                "## 推荐\n\n"
                "- 博高赔 2 串 1：周日099 桑德兰 平（3.47） × 周日013 赫尔城 负（3.75）｜未知场次编号\n"
                "- 博高赔 2 串 1：桑德兰 平（3.47） × 周日013 赫尔城 负（3.75）｜单队名无编号\n"
                "- 博高赔 2 串 1：周日012 赫尔城 负（3.47） × 周日013 赫尔城 负（3.75）｜编号与队名冲突\n",
                encoding="utf-8",
            )
            self._write_settled_card(cards, "3003968", "桑德兰", "托特纳姆热刺", "负", "平", "主 +0.5")
            self._write_settled_card(cards, "3003961", "水晶宫", "赫尔城", "胜", "负", "客 +0.5")

            bundle = _MOD._compute_day_bundle(root, "2026-11-29", mask_scores=False)
            prs = bundle["parlays"]
            self.assertEqual(len(prs), 3)
            for p in prs:
                self.assertEqual(p["parse_status"], "manual_check_required")
                self.assertIsNone(p["hit"])
                self.assertFalse(p["roi_tracked"])


class TestSportteryPureGoalLineIntegration(unittest.TestCase):
    def test_parse_sporttery_goal_lines_pure_integer_zero_odds(self) -> None:
        raw_payload = {
            "success": True,
            "value": {
                "matchInfoList": [
                    {
                        "businessDate": "2026-12-01",
                        "subMatchList": [
                            {
                                "matchNumStr": "周二004",
                                "hhad": {"goalLine": "+1", "h": "2.05", "d": "3.70", "a": "2.62"},
                                "had": {"h": "4.15", "d": "3.95", "a": "1.55"},
                            },
                            {
                                "matchNumStr": "周二007",
                                "hhad": {"goalLine": "-2", "h": "2.52", "d": "3.35", "a": "2.25"},
                            },
                            {
                                "matchNumStr": "周二008",
                                "hhad": {"goalLine": "0", "h": "1.90", "d": "3.10", "a": "3.50"},
                            },
                            {
                                "matchNumStr": "周二009",
                                "hhad": {"goalLine": "-1.5", "h": "2.10", "d": "3.20", "a": "2.80"},
                            },
                        ],
                    },
                    {
                        "businessDate": "2026-12-02",
                        "subMatchList": [
                            {
                                "matchNumStr": "周三001",
                                "hhad": {"goalLine": "-1", "h": "2.15", "d": "3.40", "a": "2.60"},
                            },
                            {
                                # Same weekday code on different sales date must not overwrite 2026-12-01
                                "matchNumStr": "周二007",
                                "hhad": {"goalLine": "+3", "h": "1.30", "d": "5.20", "a": "7.00"},
                            },
                        ],
                    },
                ]
            },
        }
        parsed = _SPIDER._parse_sporttery_goal_lines(raw_payload, "2026-12-01")
        self.assertEqual(parsed, {"周二004": "+1", "周二007": "-2"})
        # Physical zero-odds guarantee: no Sporttery odds digits anywhere in parsed result
        dumped = json.dumps(parsed, ensure_ascii=False)
        for forbidden in ("2.05", "3.70", "2.62", "2.52", "3.35", "2.25", "4.15", "hhad", "had"):
            self.assertNotIn(forbidden, dumped)

    def test_schedule_10col_meta_write_preserves_goalline_across_sync_and_scores_and_legacy_9col(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            matches = [
                {
                    "matchId": "3110182",
                    "code": "周二004",
                    "league": "德国杯",
                    "home": "荷尔斯泰因",
                    "away": "科隆",
                    "kickoff": "2026-12-02 01:00",
                    "sales_date": "2026-12-01",
                    "status": "not_started",
                    "status_cn": "未开赛",
                    "score": {"home": None, "away": None},
                    "half_score": {"home": None, "away": None},
                    "sporttery_goal_line": "+1",
                },
                {
                    "matchId": "3094531",
                    "code": "周二007",
                    "league": "意杯",
                    "home": "国际米兰",
                    "away": "热那亚",
                    "kickoff": "2026-12-02 04:00",
                    "sales_date": "2026-12-01",
                    "status": "not_started",
                    "status_cn": "未开赛",
                    "score": {"home": None, "away": None},
                    "half_score": {"home": None, "away": None},
                    "sporttery_goal_line": "-2",
                },
            ]
            meta_str, _ = _SPIDER._write_schedule_files(root, "2026-12-01", matches, "https://jc.titan007.com/xml/bf_jc.txt")
            meta_path = pathlib.Path(meta_str)
            text = meta_path.read_text(encoding="utf-8")
            self.assertIn("| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket | 体彩让球 |", text)
            self.assertIn("| 周二004 | 3110182 | 德国杯 | 荷尔斯泰因 | 科隆 | 2026-12-02 01:00 | 未开赛 | [待进货] | [待核验] | +1 |", text)
            self.assertIn("| 周二007 | 3094531 | 意杯 | 国际米兰 | 热那亚 | 2026-12-02 04:00 | 未开赛 | [待进货] | [待核验] | -2 |", text)

            # Existing goal-line cache reads back cleanly
            self.assertEqual(_SPIDER._existing_sporttery_goal_line_map(meta_path), {"3110182": "+1", "3094531": "-2"})

            # --sync-polymarket updates col 9 while preserving col 10 intact
            sync_args = _SPIDER.parser().parse_args([
                "--sales-date", "2026-12-01",
                "--sync-polymarket", "3094531=https://polymarket.com/event/itc-int-gen-2026-12-01",
            ])
            rc = _SPIDER.run_sync_polymarket_mode(sync_args, root)
            self.assertEqual(rc, 0)
            updated_text = meta_path.read_text(encoding="utf-8")
            self.assertIn("[国际米兰 vs 热那亚](https://polymarket.com/event/itc-int-gen-2026-12-01) | -2 |", updated_text)

            # --mode scores update preserves col 10 intact
            changed = _SPIDER._update_meta_scores(
                root,
                "2026-12-01",
                {"3094531": {"status": "completed", "score": {"home": 2, "away": 0}, "half_score": {"home": 1, "away": 0}}},
            )
            self.assertTrue(changed)
            parsed_10 = _MOD.parse_meta_md(meta_path, mask_scores=False)
            row_inter = next(r for r in parsed_10["schedule"] if r["match_id"] == "3094531")
            self.assertEqual(row_inter["sporttery_goal_line"], "-2")
            self.assertEqual(row_inter["full_time"], "2:0")
            self.assertIn("itc-int-gen-2026-12-01", row_inter["polymarket"])

            # Legacy 9-column meta.md still parses cleanly with empty sporttery_goal_line
            legacy = root / "data" / "2026-11-30" / "meta.md"
            legacy.parent.mkdir(parents=True)
            legacy.write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周一001 | 2993880 | 意甲 | 维罗纳 | 拉齐奥 | 2026-12-01 01:30 | 已完场 (0:1) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            parsed_9 = _MOD.parse_meta_md(legacy, mask_scores=False)
            self.assertEqual(parsed_9["schedule"][0]["polymarket"], "[官方未开盘]")
            self.assertEqual(parsed_9["schedule"][0]["sporttery_goal_line"], "")

    def test_sporttery_multi_goal_settlement_minus2_plus2_minus3(self) -> None:
        # [-2] 让胜 / 让平 / 让负
        self.assertEqual(_MOD.settle_ah("[-2] 让胜", "国米", "热那亚", 3, 0)["result"], "full_win")
        self.assertEqual(_MOD.settle_ah("[-2] 让胜", "国米", "热那亚", 2, 0)["result"], "full_loss")
        self.assertEqual(_MOD.settle_ah("[-2] 让平", "国米", "热那亚", 2, 0)["result"], "full_win")
        self.assertEqual(_MOD.settle_ah("[-2] 让负", "国米", "热那亚", 1, 0)["result"], "full_win")
        self.assertEqual(_MOD.settle_ah("[-2] 让负", "国米", "热那亚", 2, 0)["result"], "full_loss")
        # [+2] 让胜 / 让平 / 让负
        self.assertEqual(_MOD.settle_ah("[+2] 让胜", "弱队", "强队", 0, 1)["result"], "full_win")
        self.assertEqual(_MOD.settle_ah("[+2] 让平", "弱队", "强队", 0, 2)["result"], "full_win")
        self.assertEqual(_MOD.settle_ah("[+2] 让负", "弱队", "强队", 0, 3)["result"], "full_win")
        # [-3] 让平
        self.assertEqual(_MOD.settle_ah("[-3] 让平", "豪门", "升班马", 4, 1)["result"], "full_win")

    def test_sporttery_hcap_tracks_independently_from_asian_handicap_in_ledger_04(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-12-01"
            cards = day / "cards"
            cards.mkdir(parents=True)
            ref_dir = root / "skills" / "post-review" / "references"
            ref_dir.mkdir(parents=True)
            ledger_04 = ref_dir / "04-累计战绩与复盘总表.md"
            ledger_04.write_text(
                "# 04 累计战绩与复盘总表\n\n"
                "## 1. 累计战绩汇总（截至 2026-11-30）\n\n"
                "- **总推荐**：334 场\n- **总命中**：193 场\n- **总命中率**：**57.8%**\n\n"
                "### 1.1 各玩法命中率\n\n"
                "| 玩法 | 推荐数 | 命中数 | 命中率 | 备注 |\n"
                "| :--- | ---: | ---: | ---: | :--- |\n"
                "| 胜平负（1X2） | 334 | 193 | 57.8% | 核心主玩法 |\n"
                "| 亚盘让球 | 315 | 137.5 | 43.7% | 含全赢计 1、赢半计 0.5（走水排除分母） |\n"
                "| 体彩让球 | 0 | 0 | — | 2026-12-01 起独立计账（[±N] 让胜/让平/让负三选一，不与历史亚盘混算） |\n"
                "| 大小球 | 83 | 47.5 | 57.2% | 备注 |\n\n"
                "### 1.2 串关统计\n\n"
                "| 串关类型 | 推荐组合数 | 命中组合数 | 命中率 |\n"
                "| :--- | ---: | ---: | ---: |\n"
                "| **总计** | **85** | **25** | **29.4%** |\n\n"
                "### 1.3 各联赛累计分布\n\n"
                "| 联赛 | 推荐数 | 命中数 | 命中率 |\n"
                "| :--- | ---: | ---: | ---: |\n"
                "| 意杯 | 2 | 1 | 50.0% |\n\n"
                "### 1.4 残差归因汇总\n\n"
                "| 归因标签 | 定义与对应 CORP 维度 | 累计场次 | 占比 |\n"
                "| :--- | :--- | ---: | ---: |\n"
                "| `Noise` | 随机 | 10 | 100.0% |\n",
                encoding="utf-8",
            )
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket | 体彩让球 |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周二004 | 3110182 | 德国杯 | 荷尔斯泰因 | 科隆 | 2026-12-02 01:00 | 已完场 (0:2, 半0:1) | [已推演] | [官方未开盘] | +1 |\n"
                "| 周二007 | 3094531 | 意杯 | 国际米兰 | 热那亚 | 2026-12-02 04:00 | 已完场 (2:0, 半1:0) | [已推演] | [官方未开盘] | -2 |\n"
                "| 周二008 | 3094599 | 意杯 | 试例主 | 试例客 | 2026-12-02 04:00 | 已完场 (1:1, 半0:0) | [已推演] | [官方未开盘] | [未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n\n"
                "## 推荐\n",
                encoding="utf-8",
            )
            # Card 1: [+1] 让负 -> 0:2 -> HIT (Sporttery)
            # Card 2: [-2] 让胜 -> 2:0 -> MISS (Sporttery, exact 2-goal win is 让平)
            # Card 3: 主 +0.5 -> 1:1 -> HIT (Outer AH fallback)
            for mid, lg, h, a, p1, p2, ah in (
                ("3110182", "德国杯", "荷尔斯泰因", "科隆", "负", "平", "[+1] 让负"),
                ("3094531", "意杯", "国际米兰", "热那亚", "胜", "平", "[-2] 让胜"),
                ("3094599", "意杯", "试例主", "试例客", "平", "胜", "主 +0.5"),
            ):
                (cards / f"{mid}.yaml").write_text(
                    f'worker_receipt: {{ state: "completed", matchId: "{mid}", evo_task_id: "t_{mid}", ontology_version: "ontology_v10" }}\n'
                    "announce:\n"
                    "  comprehensive_assessment:\n"
                    f"    picks: {{ 1x2_primary: {p1}, 1x2_secondary: {p2}, ah: '{ah}', ou: '首选大2.5' }}\n"
                    "    confidence: 中\n"
                    "  memory_summary:\n"
                    "    card_version: 3\n"
                    f"    identity: {{ matchId: '{mid}', league: {lg}, homeTeam: {h}, awayTeam: {a}, kickoffTime: '2026-12-02 04:00' }}\n"
                    "    data_ref: { seven_tables_zero_truncation: true, constraints_failed: [], truncated_events: [], odds_cutoff: '2026-12-01T20:00:00+08:00', task_completion: { status: completed } }\n"
                    "    decision: { probabilities: { home: 0.4, draw: 0.3, away: 0.3 } }\n"
                    "    ten_steps: []\n",
                    encoding="utf-8",
                )

            bundle = _MOD._compute_day_bundle(root, "2026-12-01", mask_scores=False)
            ds = bundle["daily_summary"]
            # Sporttery handicap is 1/2 (50.0%), completely separate from outer AH 1/1 (100.0%)!
            self.assertEqual((ds["sporttery_hcap_denom"], ds["sporttery_hcap_hits"], ds["sporttery_hcap_rate"]), (2, 1, 50.0))
            self.assertEqual((ds["ah_denom"], ds["ah_credit"], ds["ah_rate"]), (1, 1.0, 100.0))
            af = bundle["ledger_04_projection"]["projected_after"]
            self.assertEqual((af["sporttery_hcap"]["rec"], af["sporttery_hcap"]["hit"], af["sporttery_hcap"]["rate"]), (2, 1, 50.0))
            self.assertEqual((af["ah"]["rec"], af["ah"]["hit"]), (316, 138.5))

            _MOD._update_ledger_04(ledger_04, bundle, {"missed_primary": {}})
            updated_04 = ledger_04.read_text(encoding="utf-8")
            self.assertIn("| 亚盘让球 | 316 | 138.5 | 43.8% |", updated_04)
            self.assertIn("| 体彩让球 | 2 | 1 | 50.0% |", updated_04)

    def test_sporttery_total_goals_settlement_and_ledger_04_tracking(self) -> None:
        # 1. Direct unit checks including 7+ cap and legacy empty fallback
        r_hit = _MOD.settle_sporttery_goals("1球 / 2球", 1, 1)
        self.assertTrue(r_hit["hit"])
        self.assertEqual(r_hit["verdict"], "✅ 命中")
        r_miss = _MOD.settle_sporttery_goals("1球 / 2球", 2, 1)
        self.assertFalse(r_miss["hit"])
        self.assertEqual(r_miss["verdict"], "❌ 未中")
        r_7plus = _MOD.settle_sporttery_goals("6球 / 7+球", 5, 3)
        self.assertTrue(r_7plus["hit"])
        r_empty = _MOD.settle_sporttery_goals("", 1, 0)
        self.assertEqual((r_empty["parse_status"], r_empty["denom"], r_empty["verdict"]), ("empty", 0, "—"))

        # 2. End-to-end 8-col meta.md + ledger 04 update (with 1 legacy card lacking total_goals)
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day_dir = root / "data" / "2026-12-05"
            cards = day_dir / "cards"
            cards.mkdir(parents=True)
            ref_dir = root / "skills" / "post-review" / "references"
            ref_dir.mkdir(parents=True)
            ledger_04 = ref_dir / "04-累计战绩与复盘总表.md"
            ledger_04.write_text(
                "## 1. 累计战绩汇总（截至 2026-12-04 完场结算）\n\n"
                "- **总推荐**：346 场\n- **总命中**：201 场\n- **总命中率**：**58.1%**\n\n"
                "### 1.1 各玩法命中率\n\n"
                "| 玩法 | 推荐数 | 命中数 | 命中率 | 备注 |\n"
                "| :--- | ---: | ---: | ---: | :--- |\n"
                "| 胜平负（1X2） | 346 | 201 | 58.1% | 核心主玩法 |\n"
                "| 亚盘让球 | 315 | 137.5 | 43.7% | 历史 |\n"
                "| 体彩让球 | 12 | 6 | 50.0% | 独立 |\n"
                "| 体彩总进球 | 0 | 0 | — | 2026-12-05 起独立计账 |\n"
                "| 大小球 | 83 | 47.5 | 57.2% | 仅发布时 |\n\n"
                "### 1.2 串关统计\n\n| 串关类型 | 推荐组合数 | 命中组合数 | 命中率 |\n| :--- | ---: | ---: | ---: |\n| **总计** | **87** | **25** | **28.7%** |\n\n"
                "### 1.3 各联赛累计分布\n\n| 联赛 | 推荐数 | 命中数 | 命中率 |\n| :--- | ---: | ---: | ---: |\n| 英超 | 31 | 17 | 54.8% |\n\n"
                "### 1.4 残差归因\n\n| 归因类别 | 定义 | 累计场次 | 治理动作 |\n| :--- | :--- | ---: | :--- |\n| `Noise` | x | 18 | y |\n",
                encoding="utf-8",
            )
            (day_dir / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket | 体彩让球 |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周六001 | 4000001 | 英超 | 主队甲 | 客队乙 | 2026-12-05 23:00 | 已完场 (2:0, 半1:0) | [已推演] | [官方未开盘] | -1 |\n"
                "| 周六002 | 4000002 | 英超 | 主队丙 | 客队丁 | 2026-12-05 23:00 | 已完场 (2:2, 半1:1) | [已推演] | [官方未开盘] | +1 |\n"
                "| 周六003 | 4000003 | 英超 | 主队戊 | 客队己 | 2026-12-05 23:00 | 已完场 (1:0, 半0:0) | [已推演] | [官方未开盘] | -1 |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n\n"
                "## 推荐\n\n"
                "| 场次/时间 | 对阵双方 | 胜负平 | 让球 | 总进球数 | 胜/平/负点概率（OO-EPC去水） | 庄家诱盘破译 | Polymarket 真实链接 |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周六001 12-05 23:00 | 主队甲 vs 客队乙 | 首选：**胜**｜次选：**平** | [-1] 让胜 | 1球 / 2球 | 胜 60.0% / 平 25.0% / 负 15.0% | 破译一 | [官方未开盘] |\n"
                "| 周六002 12-05 23:00 | 主队丙 vs 客队丁 | 首选：**平**｜次选：**胜** | [+1] 让胜 | 1球 / 2球 | 胜 30.0% / 平 35.0% / 负 35.0% | 破译二 | [官方未开盘] |\n"
                "| 周六003 12-05 23:00 | 主队戊 vs 客队己 | 首选：**胜**｜次选：**平** | [-1] 让平 | — | 胜 55.0% / 平 25.0% / 负 20.0% | 破译三 | [官方未开盘] |\n",
                encoding="utf-8",
            )
            for mid, h, a, p1, p2, ah, tg_kv in (
                ("4000001", "主队甲", "客队乙", "胜", "平", "[-1] 让胜", ", total_goals: '1球 / 2球'"),
                ("4000002", "主队丙", "客队丁", "平", "胜", "[+1] 让胜", ", total_goals: '1球 / 2球'"),
                ("4000003", "主队戊", "客队己", "胜", "平", "[-1] 让平", ""),
            ):
                (cards / f"{mid}.yaml").write_text(
                    f'worker_receipt: {{ state: "completed", matchId: "{mid}", evo_task_id: "t_{mid}", ontology_version: "ontology_v10" }}\n'
                    "announce:\n"
                    "  comprehensive_assessment:\n"
                    f"    picks: {{ 1x2_primary: {p1}, 1x2_secondary: {p2}, ah: '{ah}'{tg_kv}, ou: '首选小2.5' }}\n"
                    "    confidence: 中\n"
                    "  memory_summary:\n"
                    "    card_version: 3\n"
                    f"    identity: {{ matchId: '{mid}', league: 英超, homeTeam: {h}, awayTeam: {a}, kickoffTime: '2026-12-05 23:00' }}\n"
                    "    data_ref: { seven_tables_zero_truncation: true, constraints_failed: [], truncated_events: [], odds_cutoff: '2026-12-05T18:00:00+08:00', task_completion: { status: completed } }\n"
                    "    decision: { probabilities: { home: 0.5, draw: 0.25, away: 0.25 } }\n"
                    "    ten_steps: []\n",
                    encoding="utf-8",
                )

            bundle = _MOD._compute_day_bundle(root, "2026-12-05", mask_scores=False)
            ds = bundle["daily_summary"]
            self.assertEqual((ds["sporttery_goals_denom"], ds["sporttery_goals_hits"], ds["sporttery_goals_rate"]), (2, 1, 50.0))
            self.assertEqual(bundle["matches"][0]["pre_decode_col6"], "破译一")
            self.assertEqual(bundle["matches"][2]["total_goals"]["verdict"], "—")
            af = bundle["ledger_04_projection"]["projected_after"]
            self.assertEqual((af["sporttery_goals"]["rec"], af["sporttery_goals"]["hit"], af["sporttery_goals"]["rate"]), (2, 1, 50.0))

            _MOD._update_ledger_04(ledger_04, bundle, {"missed_primary": {}})
            updated_04 = ledger_04.read_text(encoding="utf-8")
            self.assertIn("| 体彩总进球 | 2 | 1 | 50.0% |", updated_04)


class TestU8AuditDraftNormSameDayAbAndZeroDb(unittest.TestCase):
    def test_zero_sqlite_or_db_reads_ast_invariant(self) -> None:
        src = _SETTLE_PATH.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotIn("sqlite", alias.name.lower())
            elif isinstance(node, ast.ImportFrom) and node.module:
                self.assertNotIn("sqlite", node.module.lower())
        self.assertNotIn("sqlite3", src)

    def test_draft_path_normalization_advisory_lookup_and_audit_counters(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-12-08"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周二001 | 4100001 | 英超 | 主队甲 | 客队乙 | 2026-12-09 03:00 | 已完场 (1:1, 半0:0) | [已推演] | [官方未开盘] |\n"
                "| 周二002 | 4100002 | 英超 | 主队丙 | 客队丁 | 2026-12-09 03:00 | 已完场 (2:0, 半1:0) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            # Card 1: matched=2 with advisory_lookup + drafts/H1.md shadow + va_top1_reversal=true + primary_feedback_applied
            TestPureOddsGovernanceAudit._write_card(
                cards,
                "4100001",
                "{ table: 'index.md#三', rows: 9, matched: 2, exploration_mode: 'advisory_lookup', context_bucket: 'top5:even_shallow', primary_feedback_applied: 'reversed_to_va_bayesian', shadow_candidates: [{ page: 'drafts/H1.md', direction: '平' }, { page: 'wiki/drafts/H3.md', direction: '主不败' }] }",
                "{ tier: 'DUAL_NEEDED', set_size: 2, venn_abers_status: 'ok', venn_abers_overlap: true, va_top1_reversal: true }",
                ca_va_line="venn_abers_overlap: true\n    va_top1_reversal: true",
            )
            # Card 2: matched=1 with not_required, no reversal, no primary feedback
            TestPureOddsGovernanceAudit._write_card(
                cards,
                "4100002",
                "{ table: 'index.md#三', rows: 9, matched: 1, exploration_mode: 'not_required' }",
                "{ tier: 'HIGH_CONVICTION', set_size: 1, venn_abers_status: 'ok', venn_abers_overlap: false, va_top1_reversal: false }",
                ca_va_line="venn_abers_overlap: false",
            )

            aud = _MOD.run_day(root, "2026-12-08", "audit")
            self.assertEqual(aud["status"], "ok")
            ga = aud["governance_audit"]
            self.assertEqual(ga["matched_ge3_count"], 0)
            self.assertEqual(ga["missing_bandit_ids"], [])
            self.assertEqual(ga["draft_shadow_ids"], ["H1", "H3"])
            self.assertEqual(ga["va_rev_cnt"], 1)
            self.assertEqual(ga["pf_cov"], "1/2")
            card_b_map = {c["id"]: c["b"] for c in aud["cards"]}
            self.assertEqual(card_b_map, {"4100001": "advisory", "4100002": "na"})
            card_va_rev_map = {c["id"]: c.get("va_rev") for c in aud["cards"]}
            self.assertEqual(card_va_rev_map, {"4100001": True, "4100002": None})

    def test_same_day_ab_summary_and_live_byte_guards(self) -> None:
        # Synthetic same_day_ab verification (zero .db files in sandbox!)
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            day = root / "data" / "2026-12-08"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周二001 | 4100011 | 英超 | 主队甲 | 客队乙 | 2026-12-09 03:00 | 已完场 (1:1, 半0:0) | [已推演] | [官方未开盘] |\n"
                "| 周二002 | 4100012 | 英超 | 主队丙 | 客队丁 | 2026-12-09 03:00 | 已完场 (2:0, 半1:0) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            # Match 1: raw argmax=H (0.50), actual primary=D (平), outcome=D -> discordant, raw miss, actual hit
            # Match 2: raw argmax=H (0.55), actual primary=H (胜), outcome=H -> concordant, both hit
            for mid, p1, p2, probs_yaml in (
                ("4100011", "平", "胜", "{ home: 0.50, draw: 0.30, away: 0.20 }"),
                ("4100012", "胜", "平", "{ home: 0.55, draw: 0.25, away: 0.20 }"),
            ):
                (cards / f"{mid}.yaml").write_text(
                    f"worker_receipt: {{ state: 'completed', matchId: '{mid}', last_tool: 'finish_ontology_task' }}\n"
                    "announce:\n"
                    "  comprehensive_assessment:\n"
                    f"    picks: {{ 1x2_primary: '{p1}', 1x2_secondary: '{p2}', ah: '主队甲 -0.5', ou: '首选小2.5' }}\n"
                    "    confidence: '中'\n"
                    "  memory_summary:\n"
                    f"    identity: {{ matchId: '{mid}', league: '英超', homeTeam: '主队甲', awayTeam: '客队乙', kickoffTime: '2026-12-09 03:00' }}\n"
                    "    data_ref: { odds_cutoff: '2026-12-08T20:00:00+08:00', seven_tables_zero_truncation: true, constraints_failed: [], resolve_truncated: false }\n"
                    f"    decision: {{ primary: '{p1}', secondary: '{p2}', probabilities: {probs_yaml}, conformal: {{}} }}\n"
                    "    ten_steps: []\n",
                    encoding="utf-8",
                )
            res = _MOD.run_day(root, "2026-12-08", "settle")
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["same_day_ab"], {"n": 2, "disc": 1, "raw_hits": 1, "act_hits": 2})
            ab_bytes = len(json.dumps({"same_day_ab": res["same_day_ab"]}, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
            self.assertLessEqual(ab_bytes, 140)

        # Live byte guards on real production dates
        aud_1126 = _MOD.run_day(_REPO_ROOT, "2026-11-26", "audit")
        self.assertEqual(aud_1126["status"], "ok")
        aud_1126_bytes = len(json.dumps(aud_1126, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        self.assertLess(aud_1126_bytes, 5500)
        self.assertEqual(aud_1126["governance_audit"]["va_rev_cnt"], 0)

        for sdate in ("2026-12-02", "2026-12-07"):
            if (_REPO_ROOT / "data" / sdate / "meta.md").is_file():
                st = _MOD.run_day(_REPO_ROOT, sdate, "settle")
                self.assertEqual(st["status"], "ok", f"settle failed on {sdate}")
                self.assertIn("same_day_ab", st)
                st_bytes = len(json.dumps(st, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
                self.assertLess(st_bytes, 8000, f"settle exceeded 8000 B on {sdate}: {st_bytes} B")


class TestDeliveredPrimaryAccounting(unittest.TestCase):
    """Synthetic cards only. Compare the actual read-only report with the persisted daily writer."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name)
        self.sd = "2026-12-10"
        package = _REPO_ROOT / "MCP" / "supodds-mcp"
        sys.path[:0] = [str(package), str(package / "tests")]
        try:
            from arbiter_samples import request
            from engines import arbiter, common, qualification, sync
        finally:
            del sys.path[:2]
        self.request = request
        self.arbiter, self.common, self.q, self.sync = arbiter, common, qualification, sync

    def _day(self, cases, sd=None, policy=None, candidates_by_id=None):
        sd = sd or self.sd
        cards = self.root / "data" / sd / "cards"
        cards.mkdir(parents=True)
        schedule = ["<!-- SCRAPER:SCHEDULE:START -->"]
        deliveries = ["<!-- SCRAPER:SCHEDULE:END -->", "## 推荐", f"<!-- published_at={sd}T13:00:00+08:00 -->",
                      "| 场次/时间 | 对阵双方 | 胜负平 | 让球 | 总进球数 | 概率 | 破译 | Polymarket |"]
        for i, (mid, order, score, kind) in enumerate(cases, 1):
            code = f"周四{i:03}"
            kickoff = f"{sd} 20:00"
            schedule.append(f"| {code} | {mid} | 测试 | 甲 | 乙 | {kickoff} | 已完场 ({score}) | 已抓取 | — |")
            if kind == "absent":
                continue
            x = self.request(mid=mid, cutoff=f"{sd}T12:00:00+08:00", kickoff=kickoff, order=order)
            if kind == "risk":
                x["risk"]["lineup_capped"] = True
            candidate = {"residual": {"available": True, "shift": [-.06, .06, 0.], "probs": [.37, .39, .24]}}
            candidate = (candidates_by_id or {}).get(mid,candidate)
            receipt = self.arbiter.decide(x, candidate, policy or {}, purpose="production")
            self.assertEqual(self.arbiter.verify_receipt(receipt), [])
            pri, sec = [self.arbiter.CN[receipt[f"recommended_{k}"]] for k in ("primary", "secondary")]
            decision = dict(primary=pri, secondary=sec, primary_arbiter=receipt, arbiter_call_id="call1",
                            probabilities=dict(home=.4, draw=.36, away=.24), conformal=dict(tier="HIGH_CONVICTION"))
            ms = dict(identity=dict(matchId=mid, league="测试", homeTeam="甲", awayTeam="乙", kickoffTime=kickoff),
                      data_ref=dict(db_sha256=x["db_sha256"], odds_cutoff=x["evidence_cutoff_at"],
                                    task_completion=dict(status="completed"), research=dict(analysis_phase="prematch")),
                      decision=decision)
            wr = dict(state="completed", matchId=mid, db_sha256=x["db_sha256"])
            picks = {"1x2_primary": pri, "1x2_secondary": sec, "total_goals": "1球 / 2球"}
            if kind == "missing":
                ms["primary_delivery"] = dict(call_id="call1", primary=pri, secondary=sec, result_sha256=receipt["result_sha256"])
            elif kind == "replay":
                ms["known_answer_replay"] = True
            elif kind == "late":
                ms["data_ref"]["odds_cutoff"] = kickoff
            elif kind == "no_receipt":
                del decision["primary_arbiter"]
            elif kind == "conflict":
                pri, sec = sec, pri
            elif kind == "legacy" or kind == "no_pick":
                del decision["primary_arbiter"], decision["arbiter_call_id"]
                decision["market_source"] = "non_sporttery_consensus"
                if kind == "no_pick":
                    del decision["primary"], picks["1x2_primary"]
            if kind not in {"missing", "legacy", "no_pick"}:
                ptr = f"<!-- primary:{mid} call1 {receipt['result_sha256']} -->"
                deliveries.append(f"| {code} 20:00 | 甲 vs 乙 | {pri} / {sec} {ptr} | — | — | — | — | — |")
            doc = dict(worker_receipt=wr, announce=dict(memory_summary=ms, comprehensive_assessment=dict(picks=picks)))
            (cards / f"{mid}.yaml").write_text(_MOD.yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
        (cards.parent / "meta.md").write_text("\n".join(schedule + deliveries), encoding="utf-8")

    def _sync(self, sd=None, as_of=None):
        result = self.sync.sync_day_ledgers(sd or self.sd, str(self.root),as_of=as_of)
        self.assertEqual(result.get("status"), "ok", result)
        return result

    def test_verified_primary_secondary_core_and_three_flip_outcomes_match_daily_writer(self):
        self._day([("4100011", "DHA", "1:1", "ok"), ("4100012", "DHA", "2:0", "ok"),
                   ("4100013", "ADH", "0:0", "ok"), ("4100014", "HDA", "1:0", "ok"),
                   ("4100015", "HDA", "0:1", "risk")])
        daily = self._sync(as_of=f'{self.sd}T12:00+08:00')
        report = _MOD.run_day(self.root, self.sd, "settle")
        accounting = report["primary_accounting"]
        self.assertEqual(report["same_day_ab"], dict(n=5, disc=3, raw_hits=2, act_hits=2))
        self.assertEqual(accounting["coverage"]["verified"], 5)
        self.assertEqual(accounting["secondary"], dict(n=5, hits=2))
        self.assertEqual(accounting["core"], dict(n=1, hits=1))
        self.assertEqual(accounting["paired"]["pinnacle_177"], report["same_day_ab"])
        self.assertEqual(accounting["flips"], {k: daily["primary_ab_eval"][k] for k in (
            "flip_wins", "flip_losses_to_market", "flip_both_wrong", "flip_net_gain")})
        self.assertEqual(accounting["flips"]["flip_both_wrong"], 1)
        self.assertEqual(accounting["nonfav"], dict(n=3, hits=1, rejected=2))
        self.assertEqual(daily["primary_ab_eval"]["nonfav_capture"], dict(n=3, hits=1, rejected=2, capture_rate=0.3333, reject_rate=0.6667))
        rows = [m["decision"] for m in report["matches"]]
        self.assertEqual([m["primary"] for m in rows], list("DDAHH"))
        self.assertEqual([m["flip_delta"] for m in rows], [1, -1, 0, None, None])
        self.assertEqual(accounting["engines"]["engine:residual"]["authorized"], 0)
        layer = accounting['layer_states'][report['matches'][0]['decision']['layers']['residual']]
        self.assertEqual([layer[k] for k in ('available','authorized','contributed','changed_primary','blocked')],
                         [True,False,False,False,False])
        self.assertEqual(layer['without_primary'],'D')
        self.assertEqual(accounting['history']['conformal']['usable_rows'],0)
        self.assertEqual(accounting['history']['conformal'],daily['history']['conformal'])
        self.assertEqual(accounting['history']['residual'],daily['history']['residual'])
        self.assertEqual(accounting['history']['bayesian']['entity_count'],len(daily['history']['bayesian']['entities']))
        self.assertTrue({'status','reason'} <= daily['registration'].keys())
        self.assertLess(len(json.dumps(report,ensure_ascii=False,separators=(',',':')).encode('utf-8')),8000)
        rendered = '\n'.join(_MOD._accounting_lines(_MOD._compute_day_bundle(self.root,self.sd,False)['primary_accounting']))
        self.assertIn('历史截点',rendered)
        self.assertIn('RESULT_NOT_YET_AVAILABLE',rendered)
        self.assertIn('非热门冷门局（`outcome != market_top1`，无赔率死线）首选捕获 1/3（33.3%），弃热识别 2/3（66.7%）。', rendered)
        self.assertEqual(accounting["readback"]["status"], "matched")
        self.assertEqual(accounting["readback"]["engine_rows"], 20)
        self.assertEqual(accounting["alerts"], [])
        cr, _ = self.common.load_ledger(self.root / "data/conformal_calibration.jsonl")
        written = {r["match_id"]: r for r in cr}
        for m in report["matches"]:
            self.assertEqual(m["decision"]["primary"], written[m["id"]]["actual_1x2_primary"])
            self.assertEqual(m["decision"]["result_available_at"], written[m["id"]]["result_available_at"])

    def _residual_policy(self):
        # A synthetic registered window authorizes the residual layer, but its
        # tiny post-fusion draw lead is below the development-period margin.
        history = []
        for i in range(8):
            day = "2026-12-06" if i < 4 else "2026-12-07"
            x = self.request(str(4200000 + i), f"{day} 11:00", f"{day} 15:00")
            first = "D" if i == 7 else "H"
            history.append(dict(match_id=x["matchId"], sales_date=day, outcome="D", actual_1x2_primary=first,
                                inputs=x, input_sha256=self.arbiter.digest(x), result_sha256=self.arbiter.digest([x, first]),
                                cutoff_time=x["evidence_cutoff_at"], kickoff_at=x["kickoff_at"], result_available_at=f"{day} 18:00",
                                strategy_version=self.arbiter.STRATEGY, settlement_status="verified", fused_probs=x["market_probs"]))
        schedule = self.q.register(history, as_of="2026-12-08 00:00", detectable_gain=.7)
        metrics = dict(n_wf_at_close=self.q.MIN_COVERAGE, n_evaluable=4, paired=4, contributions=4,
                       flip_net_gain=1, ablation_gain=1, brier_delta=-.01, logloss_delta=-.01,
                       oos_primary_hit_rate=.75, market_fav_hit_rate=.5)
        fixture = dict(enabled=["residual"], schedule=schedule, n_wf=self.q.MIN_COVERAGE, tracks={"residual": metrics})
        policy = self.q._grant(fixture, "2026-12-09 18:00", "2026-12-10 00:00", self.arbiter.digest(fixture))
        return policy

    def test_blocked_candidate_is_scored_only_as_a_frozen_probability(self):
        policy = self._residual_policy()
        self._day([("4100051", "HDA", "1:1", "ok")], policy=policy)
        daily = self._sync()["primary_ab_eval"]
        report = _MOD.run_day(self.root, self.sd, "settle")
        decision = report["matches"][0]["decision"]
        self.assertEqual((decision["primary"], decision["secondary"], decision["blocked_reasons"]), ("H", "D", ["TIER_MARGIN"]))
        accounting = report["primary_accounting"]
        self.assertEqual(report["same_day_ab"], dict(n=1, disc=0, raw_hits=0, act_hits=0))
        self.assertEqual(accounting["secondary"], dict(n=1, hits=1))
        self.assertEqual(accounting["core"]["n"], 0)
        self.assertEqual(accounting["losses"], {k: daily[k] for k in accounting["losses"]})
        self.assertLess(accounting["losses"]["delta_brier"], 0)
        layer = accounting["engines"]["engine:residual"]
        self.assertEqual([layer[k] for k in ("authorized", "contributed", "changed_primary", "blocked")], [1, 1, 0, 1])
        detail = accounting['layer_states'][decision['layers']['residual']]
        self.assertEqual(detail['without_primary'],'H')
        self.assertEqual(detail['blocked'],True)
        self.assertEqual(accounting["engines"]["engine:va_mondrian"]["authorized"], 0)
        self.assertEqual(accounting["readback"]["status"], "matched")
        path = self.root / "data/conformal_calibration.jsonl"
        rows, _ = self.common.load_ledger(path)
        self.assertEqual({r["score_source"] for r in rows}, {"market", "residual"})
        self.common.atomic_write_ledger(path, [r for r in rows if r["score_source"] == "market"])
        broken = _MOD.run_day(self.root, self.sd, "settle")["primary_accounting"]["readback"]
        self.assertEqual(broken["status"], "mismatch")
        self.assertEqual(broken["mismatched_ids"], ["4100051"])

    def test_authorized_zero_probability_only_and_ablation_change_are_distinct(self):
        mids = ['4100061','4100062','4100063','4100064']
        candidates = {mid:{'residual':dict(available=True,shift=shift,probs=probs)}
            for mid,shift,probs in zip(mids,[[0.,0.,0.],[.02,-.01,-.01],[-.4,.8,-.4]],
                                      [[.4,.36,.24],[.405,.356,.239],[.25,.55,.20]])}
        candidates[mids[-1]] = {}
        self._day([(mid,'HDA','1:1','ok') for mid in mids],policy=self._residual_policy(),candidates_by_id=candidates)
        self._sync()
        report = _MOD.run_day(self.root,self.sd,'settle')
        decisions = [m['decision'] for m in report['matches']]
        self.assertEqual([d['primary'] for d in decisions],['H','H','D','H'])
        for dec,contributed,changed in zip(decisions,[False,True,True],[False,False,True]):
            layer = report['primary_accounting']['layer_states'][dec['layers']['residual']]
            self.assertTrue(layer['available'] and layer['authorized'])
            self.assertEqual((layer['contributed'],layer['changed_primary'],layer['blocked']),
                             (contributed,changed,False))
            self.assertEqual(layer['without_primary'],'H')
        self.assertEqual(decisions[-1]['layers'],{})

    def test_compact_report_keeps_complete_history_counts_under_budget(self):
        self._day([(str(4100080+i),'HDA','1:1','ok') for i in range(5)])
        self._sync()
        records = [dict(match_id=str(5000000+i),sales_date='2026-12-01',
            cutoff_time='2026-12-01T12:00+08:00',kickoff_at='2026-12-01T20:00+08:00',
            result_available_at='2026-12-01T22:00+08:00',entity_id=f'playbooks/synthetic-history-{i}.md',
            p_baseline=.5,hit=1,direction='主胜',strategy_version=self.arbiter.STRATEGY,
            playbook_version='v1',applicable=True,falsified=False,settlement_status='verified') for i in range(20)]
        self.assertEqual(self.sync.Bayesian.record_outcomes(records,ledger_path=str(self.root/'data/bayesian_tracker.jsonl'))['added_count'],20)
        report = _MOD.run_day(self.root,self.sd,'settle')
        history = report['primary_accounting']['history']['bayesian']
        self.assertEqual(history['entity_count'],20)
        self.assertEqual(history['usable_rows'],20)
        full = _MOD._compute_day_bundle(self.root,self.sd,False)['primary_accounting']
        self.assertEqual(len(full['history']['bayesian']['entities']),20)
        self.assertEqual(sum(full['history']['bayesian']['entities'].values()),20)
        rendered = '\n'.join(_MOD._accounting_lines(full))
        self.assertIn('playbooks/synthetic-history-0.md:1',rendered)
        self.assertIn('playbooks/synthetic-history-19.md:1',rendered)
        self.assertLess(len(json.dumps(report,ensure_ascii=False,separators=(',',':')).encode('utf-8')),8000)

    def test_conflicting_scores_are_rejected_before_accounting_but_hidden_in_audit(self):
        self._day([("4100052", "HDA", "1:0", "ok")])
        path = self.root / "data" / self.sd / "meta.md"
        with path.open("a", encoding="utf-8") as stream:
            stream.write("\n[SCORE-PROVENANCE-GATE] match_id=4100052 full_time=1:1\n")
        self.assertTrue(_MOD.run_day(self.root, self.sd, "audit")["scores_masked"])
        result = _MOD.run_day(self.root, self.sd, "settle")
        self.assertEqual(result["status"], "error")
        self.assertIn("4100052", result["error"])

    def test_no_delivery_no_rescue_and_no_retroactive_misses(self):
        self._day([("4100021", "HDA", "2:1", "missing"), ("4100022", "HDA", "1:1", "conflict"),
                   ("4100023", "HDA", "2:1", "absent"), ("4100024", "HDA", "2:1", "replay"),
                   ("4100025", "HDA", "2:1", "late"), ("4100026", "HDA", "2:1", "no_receipt")])
        daily = self._sync()
        self.assertEqual(daily["primary_ab_eval"]["n_total"], 0)
        report = _MOD.run_day(self.root, self.sd, "settle")
        self.assertEqual(report["daily_summary"]["evaluated_count"], 0)
        self.assertEqual(report["deep_review_cards"], [])
        self.assertEqual([r["id"] for r in report["untraded_matches"]], ["4100023"])
        self.assertEqual([r["reason"] for r in report["unverified_matches"]],
                         ["missing_evidence", "conflict", "invalid_prematch", "invalid_prematch", "missing_evidence"])
        self.assertEqual(report["primary_accounting"]["coverage"]["scheduled"], 6)
        self.assertEqual(report["primary_accounting"]["coverage"]["unverified"], 5)
        self.assertEqual(report["primary_accounting"]["readback"]["status"], "matched")
        diagnosis = TestRenderAntiSlopGateAndTwoPhaseSandbox._valid_diagnosis()
        preview = _MOD.run_render(self.root, self.sd, diagnosis)
        self.assertEqual(preview["status"], "ok", preview)
        self.assertIn("[交付冲突/不可评分]", preview["table_8col"])
        self.assertEqual(len(preview["table_8col"].splitlines()), 8)
        from unittest.mock import patch
        with patch.object(self.common, "load_ledger", side_effect=AssertionError("audit read result ledger")):
            audit = _MOD.run_day(self.root, self.sd, "audit")
        self.assertNotIn("result_available_at", json.dumps(audit))

    def test_legacy_explicit_picks_score_without_core_and_consensus_is_separate(self):
        self.sd = "2026-12-09"
        self._day([("4100031", "DHA", "1:1", "legacy"), ("4100032", "HDA", "1:0", "no_pick")])
        daily = self._sync()
        bundle = _MOD._compute_day_bundle(self.root, self.sd, False)
        self.assertEqual(bundle["daily_summary"]["evaluated_count"], daily["primary_ab_eval"]["n_total"])
        self.assertEqual(bundle["daily_summary"]["1x2_primary_hits"], 1)
        accounting = bundle["primary_accounting"]
        self.assertEqual(accounting["coverage"]["legacy_unverified"], 1)
        self.assertEqual(accounting["core"]["n"], 0)
        self.assertEqual(accounting["paired"]["non_sporttery_consensus"]["n"], 1)
        self.assertEqual(accounting["paired"]["pinnacle_177"]["n"], 0)
        self.assertEqual(accounting["readback"]["status"], "matched")

    def test_daily_reruns_preserve_result_clock_and_do_not_duplicate_engine_opportunities(self):
        self._day([("4100041", "HDA", "2:0", "ok")])
        pending = _MOD.run_day(self.root, self.sd, "settle")
        self.assertIsNone(pending["matches"][0]["decision"]["result_available_at"])
        self.assertEqual(pending["primary_accounting"]["readback"]["status"], "pending")
        self._sync()
        first = _MOD.run_day(self.root, self.sd, "settle")
        self._sync()
        self.assertEqual(first, _MOD.run_day(self.root, self.sd, "settle"))
        self.assertFalse(first["primary_accounting"]["alerts"])
        other = "2026-12-11"
        self._day([("4100042", "HDA", "1:0", "ok")], other)
        self._sync(other)
        second = _MOD.run_day(self.root, other, "settle")["primary_accounting"]
        self.assertEqual(second["engines"]["engine:residual"]["available"], 1)
        self.assertIn("engine:residual", [a["entity_id"] for a in second["alerts"]])
        self.assertFalse(_MOD.run_day(self.root, self.sd, "settle")["primary_accounting"]["alerts"])
        path = self.root / "data/bayesian_tracker.jsonl"
        rows, _ = self.common.load_ledger(path)
        for row in rows:
            if row["sales_date"] == other and row["entity_id"] == "portfolio:1x2_primary":
                row["direction"] = "客胜"
        self.common.atomic_write_ledger(path, [r for r in rows if r["entity_id"] != "engine:residual"])
        accounting = _MOD.run_day(self.root, other, "settle")["primary_accounting"]
        broken = accounting['readback']
        self.assertEqual(broken["status"], "mismatch")
        self.assertIn("4100042", broken["mismatched_ids"])
        self.assertEqual(broken["engine_rows"], 3)
        self.assertEqual(accounting['engines'],{})

    def test_daily_sync_does_not_propagate_a_clock_without_result_source(self):
        self._day([('4100071','HDA','1:0','ok')])
        self._sync()
        stamp = '2026-12-10T22:00+08:00'
        data = self.root/'data'
        for name in ('conformal_calibration','bayesian_tracker'):
            path = data/f'{name}.jsonl'
            rows = self.common.load_ledger(path)[0]
            for row in rows:
                row.pop('result_source',None)
                row['result_available_at'] = stamp
            self.common.atomic_write_ledger(path,rows)
        feature = data/'residual_features.jsonl'
        rows = self.common.load_ledger(feature)[0]
        for row in rows:
            row.pop('result_source',None)
            row['result_available_at'] = stamp
        state = data/'residual_model_state.json'
        self.q.refresh_state(rows,state,feature,as_of=self.q.load_residual_state(state)['publication']['as_of'])
        self._sync()
        observed = self.common.load_ledger(feature)[0][0]
        self.assertGreater(self.common.instant(observed['result_available_at']),self.common.instant(stamp))
        self.assertEqual(observed['result_source'],'data/2026-12-10/meta.md#4100071')


    def test_update_ledger_04_tracks_threshold_free_nonfav_capture(self):
        self._day([("4100081", "DHA", "1:1", "ok"), ("4100082", "HDA", "1:0", "ok"), ("4100083", "HDA", "0:1", "ok")])
        ref_dir = self.root / "skills" / "post-review" / "references"
        ref_dir.mkdir(parents=True)
        p04 = ref_dir / "04-累计战绩与复盘总表.md"
        p04.write_text(
            "# 04 累计战绩与复盘总表\n\n"
            "## 1. 累计战绩汇总（截至 2026-12-09 完场结算）\n\n"
            "- **总推荐**：10 场\n"
            "- **总命中**：6 场\n"
            "- **总命中率**：**60.0%**\n\n"
            "### 1.1 各玩法命中率\n\n"
            "| 玩法 | 推荐数 | 命中数 | 命中率 | 备注 |\n"
            "| :--- | ---: | ---: | ---: | :--- |\n"
            "| 胜平负（1X2） | 10 | 6 | 60.0% | 核心主玩法 |\n"
            "| 非热门局首选捕获（1X2） | 0 | 0 | — | 2026-12-25 起独立计账 |\n"
            "| 亚盘让球 | 0 | 0 | — | 含赢半 |\n"
            "| 体彩让球 | 0 | 0 | — | 独立 |\n"
            "| 体彩总进球 | 0 | 0 | — | 独立 |\n"
            "| 大小球 | 0 | 0 | — | 仅发布 |\n\n"
            "### 1.2 串关统计\n\n"
            "| 串关类型 | 推荐组合数 | 命中组合数 | 命中率 |\n"
            "| :--- | ---: | ---: | ---: |\n"
            "| **总计** | **0** | **0** | **—** |\n\n"
            "### 1.3 各联赛累计分布\n\n"
            "| 联赛 | 推荐数 | 命中数 | 命中率 |\n"
            "| :--- | ---: | ---: | ---: |\n\n"
            "### 1.4 残差归因汇总\n\n"
            "| 归因类别 | 定义 | 累计场次 | 治理动作 |\n"
            "| :--- | :--- | ---: | :--- |\n"
            "| `Noise`（随机异常） | UNC | 0 | 记卷宗 |\n",
            encoding="utf-8",
        )
        bundle = _MOD._compute_day_bundle(self.root, self.sd, False)
        self.assertEqual(bundle["ledger_04_projection"]["delta"]["nonfav_1x2"], {"rec": 2, "hit": 1})
        _MOD._update_ledger_04(p04, bundle, {"missed_primary": {"4100083": {"residual_category": "Noise"}}})
        updated = p04.read_text(encoding="utf-8")
        self.assertIn("| 非热门局首选捕获（1X2） | 2 | 1 | 50.0% | 2026-12-25 起独立计账 |", updated)


if __name__ == "__main__":
    unittest.main()
