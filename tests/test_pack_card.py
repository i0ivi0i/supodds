"""Unit, consumer round-trip, PowerShell UTF-8, zero-DB AST, and SQL equivalence tests for pack_card.py."""

from __future__ import annotations

import ast
import functools
import importlib.util
import json
import pathlib
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import yaml

_REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
_PACK_PATH = _REPO_ROOT / "skills" / "deep-analysis" / "scripts" / "pack_card.py"
_PACK_SPEC = importlib.util.spec_from_file_location("pack_card", _PACK_PATH)
assert _PACK_SPEC and _PACK_SPEC.loader
_PACK = importlib.util.module_from_spec(_PACK_SPEC)
sys.modules["pack_card"] = _PACK
_PACK_SPEC.loader.exec_module(_PACK)

_SETTLE_PATH = _REPO_ROOT / "skills" / "post-review" / "scripts" / "settle_day.py"
_SETTLE_SPEC = importlib.util.spec_from_file_location("settle_day_for_pack", _SETTLE_PATH)
assert _SETTLE_SPEC and _SETTLE_SPEC.loader
_SETTLE = importlib.util.module_from_spec(_SETTLE_SPEC)
sys.modules["settle_day_for_pack"] = _SETTLE
_SETTLE_SPEC.loader.exec_module(_SETTLE)

_SUPODDS_MCP_DIR = _REPO_ROOT / "MCP" / "supodds-mcp"
if _SUPODDS_MCP_DIR.is_dir() and str(_SUPODDS_MCP_DIR) not in sys.path:
    sys.path.insert(0, str(_SUPODDS_MCP_DIR))
if str(_SUPODDS_MCP_DIR / "tests") not in sys.path:
    sys.path.insert(0, str(_SUPODDS_MCP_DIR / "tests"))

from arbiter_samples import request
from engines import arbiter


def _arbiter_arguments(payload: dict, order: str = "DAH") -> dict:
    meta = payload["meta"]
    probs = payload["decision"]["probabilities"]
    args = request(meta["matchId"], meta["odds_cutoff"], meta["kickoffTime"], meta["db_sha256"],
                   [probs[k] for k in ("home", "draw", "away")], order)
    args["market_features"] = payload["market_vector"]["tri_market_features"].copy()
    triggers = {f["id"]: f["trigger"] for f in payload["falsifiers"]}
    args["evidence"]["invalidate_if"] = triggers["F1"]
    args["evidence"]["cases"][order[1]]["swap_if"] = triggers["F2"]
    return args


def _attach_arbiter(payload: dict, order: str = "DAH") -> None:
    result = arbiter.decide(_arbiter_arguments(payload, order), {},
                            {"weights": {}, "reason": "NO_PUBLICATION"}, purpose="production")
    assert result["status"] == "verified", result
    payload["decision"].update(primary_arbiter=result, arbiter_call_id="call_1")


@functools.lru_cache(maxsize=1)
def _load_v10_block_ids() -> tuple[str, ...]:
    cpath = _REPO_ROOT / ".evoontology" / "versions" / "ontology_v10" / "constraints.json"
    items = json.loads(cpath.read_text(encoding="utf-8-sig"))
    return tuple(it["id"] for it in items if it.get("severity") == "block")


def _make_valid_payload(match_id: str = "2981563", sales_date: str = "2026-11-15") -> dict:
    payload = {
        "meta": {
            "sales_date": sales_date,
            "code": "周日006",
            "matchId": match_id,
            "league": "欧国联",
            "homeTeam": "拉脱维亚",
            "awayTeam": "亚美尼亚",
            "kickoffTime": "2026-11-15 22:00",
            "analysisTime": "2026-11-15 21:21",
            "analysis_phase": "prematch",
            "known_answer_replay": False,
            "sporttery_goal_line": "[未开盘]",
            "evo_task_id": "task_pack_test_001",
            "ontology_version": "ontology_v10",
            "db_path": f"data/{sales_date}/{match_id}.db",
            "db_sha256": "a" * 64,
            "odds_cutoff": "2026-11-15T21:21:00+08:00",
            "odds_companies_time": "prematch; 欧指21/21; 亚盘7/7; 大小球7/7",
            "injury_source": "q1(22人首发+0伤停)",
        },
        "regime": {
            "league_tier": "国家队赛事",
            "ah_tier_and_refund": "浅盘(-0.25) ; half_refund",
            "ou_tier": "小球锁死(<=2.25)",
        },
        "market_vector": {
            "ah_line_water": "47平博 -0/0.5@0.74/1.09 -> 0.98/0.91 -> 0.81/1.10",
            "euro_1x2": "177平博 3.05/3.06/2.46 -> 3.63/3.16/2.25 -> 3.20/3.14/2.47",
            "ou_line_water": "47平博 2/2.5@1.00/0.80 -> 2@0.79/1.10 -> 2/2.5@1.02/0.85",
            "tier_divergence": "尖锐177/47临盘抬客压平；体彩1129剪刀差+6.13pp隔离",
            "tension_scalars": {
                "delta_p_pin": "+0.65%",
                "revert_ratio": "105.6% | delta_w_late: +0.19 | delta_over_late: +0.03",
                "ah_euro_gap": "-0.052",
            },
            "tri_market_features": {
                "ou_line": 2.25,
                "ou_under_water": 0.84,
                "draw_odds_top5": 3.14,
                "ah_line_latest": -0.25,
                "ah_line_open": -0.25,
                "n_ah_books": 7,
                "ah_fav_low_water_count": 0,
                "ah_fair_water_gap": -0.052,
                "delta_p_fav_full": -0.012,
                "delta_p_fav_3h": -0.008,
                "lead_lag_gap": 0.005,
                "euro_dispersion_pp": 1.1,
            },
        },
        "wiki_scan": {
            "table": "index.md#三",
            "rows": 9,
            "matched": 4,
            "conflict_winner": "primary",
            "conflict_reason": "满锁平共振主树胜出，head-fake残差树证伪客热假摔",
            "context_bucket": "national_team:even_shallow",
            "exploration_mode": "bayes_ucb",
            "residual_selected": "playbooks/head-fake.md",
            "shadow_candidates": [
                {"page": "playbooks/multi-book-consensus-collapse.md", "direction": "客胜"},
                {"page": "H6", "direction": "平"},
            ],
        },
        "wiki_hits": [
            {
                "role": "primary",
                "page": "playbooks/draw-compression-lock.md",
                "status": "stable",
                "trust_tier": "unverified",
                "direction": "平",
                "not_check": "5条not全核未触发",
                "trigger": "7/7卡平半满水+五巨头平<=3.25+小2.25",
                "effect": "放行平局居首",
            },
            {
                "role": "residual",
                "page": "playbooks/head-fake.md",
                "status": "stable",
                "trust_tier": "machine-confirmed",
                "direction": "主不败",
                "not_check": "not:#1触发正路假摔排伪",
                "trigger": "临盘7/7飙水+0.19~+0.24",
                "effect": "确立客端派发与主+0.25防线",
            },
        ],
        "data_ref": {
            "seven_tables_zero_truncation": True,
            "constraints_checked": list(_load_v10_block_ids()),
            "constraints_failed": [],
            "constraints_source": "resolve",
            "resolve_truncated": False,
            "truncated_events": [],
            "events_count": 11,
            "semantic_calls_count": 3,
            "resolved_count": "11/11 mentions (3 batches, skipped=[])",
            "euro_coverage": "FULL(21/21)",
            "coverage": "FULL(21/21; AH 7/7; OU 7/7)",
            "devig": "OO-EPC",
            "coverage_manifest": [
                {"dimension": "基本情况", "table": "球队基本情况", "expected_rows": 46, "observed_rows": 46, "state": "present", "event_id": "q1_1", "count_event_id": "q1_1", "result": "ok; truncated=false"},
                {"dimension": "欧指合一", "table": "欧指+欧指变盘(1x2d.js)", "expected_rows": 21, "observed_rows": 21, "state": "present", "event_id": "q2_1", "count_event_id": "q2_1", "result": "ok; truncated=false"},
                {"dimension": "欧指关键帧", "table": "欧指变盘", "expected_rows": 80, "observed_rows": 80, "state": "present", "event_id": "q7_1", "count_event_id": "q7_1", "result": "ok; truncated=false"},
                {"dimension": "亚盘外骨架", "table": "亚盘", "expected_rows": 7, "observed_rows": 7, "state": "present", "event_id": "q3_1", "count_event_id": "q3_1", "result": "ok; truncated=false"},
                {"dimension": "亚盘变盘", "table": "亚盘变盘", "expected_rows": 31, "observed_rows": 31, "state": "present", "event_id": "q5_1", "count_event_id": "q5_1", "result": "ok; truncated=false"},
                {"dimension": "大小球外骨架", "table": "大小球", "expected_rows": 7, "observed_rows": 7, "state": "present", "event_id": "q4_1", "count_event_id": "q4_1", "result": "ok; truncated=false"},
                {"dimension": "大小球变盘", "table": "大小球变盘", "expected_rows": 49, "observed_rows": 49, "state": "present", "event_id": "q6_1", "count_event_id": "q6_1", "result": "ok; truncated=false"},
            ],
        },
        "picks": {
            "1x2_primary": "平",
            "1x2_secondary": "负",
            "ah": "拉脱维亚 +0.25",
            "total_goals": "1球 / 2球",
            "ou": "首选小2.25; 次选小2.0",
            "confidence": "中",
        },
        "col6_decode": "22人首发落地后平博(177)与皇冠(545)临盘同步升客赔降平赔、7/7亚盘客水飙升至满水锁死2.25小球，满锁平共振放行平居首，保客胜次选。",
        "decision": {
            "context": {"injury_verification": "22人正式首发齐备，伤停0行", "motivation": "欧国联小组赛已定价"},
            "three_dimensions": {"winner": "首选平 / 次选负", "margin": "拉脱维亚 +0.25（竞彩+1让胜）", "total_goals": "首选小2.25; 次选小2.0"},
            "probabilities": {"home": 0.300255, "draw": 0.306280, "away": 0.393465, "source": "pinnacle_177"},
            "conformal": {
                "status": "ok",
                "alpha_t": 0.20,
                "n_cal": 35,
                "prediction_set": ["D", "A"],
                "set_size": 2,
                "tier": "DUAL_NEEDED",
                "q_hat_lac": 0.65,
                "mondrian_draw_alert": False,
                "venn_abers_status": "ok",
                "venn_abers_p_range": "H[0.25,0.34]/D[0.27,0.36]/A[0.35,0.44]",
                "venn_abers_overlap": True,
            },
        },
        "ten_steps": [
            {"step": 1, "name": "亚盘", "answer": "[W1][W2][W7] 初盘均势浅盘客让平半，临盘7/7反抽满水。", "evidence": "q3/q5: 平博47 0.74/1.09->0.98/0.91->0.81/1.10(delta_w_late=+0.19)"},
            {"step": 2, "name": "欧指", "answer": "[W2] 21/21全齐，五巨头压平<=3.25，平博30.0%/30.6%/39.3%。", "evidence": "q2/q7: 平博177 2.46->2.25->2.47; 威廉平2.90"},
            {"step": 3, "name": "大小球", "answer": "[W2] 7/7锁死2/2.5小球低水0.80-0.85。", "evidence": "q4/q6: 平博47 2/2.5@1.02/0.85(delta_over_late=+0.03)"},
            {"step": 5, "name": "基本面", "answer": "欧国联均势局以庄家盘赔主权接管。", "evidence": "q1: 比赛信息核验一致"},
            {"step": 6, "name": "伤停", "answer": "[W4] 22人正式首发齐备，伤停0行，贴【定价已消化】。", "evidence": "q1: 主客11+11正式首发，伤停0行"},
            {"step": 7, "name": "合理性", "answer": "[W3][W6] 同机构欧亚公允、跨流派体彩滞后矛盾，引Constantinou/Levitt纠偏。", "evidence": "平博w_actual=1.10 vs w_fair=1.152(Δ=-0.052)"},
            {"step": 8, "name": "变动", "answer": "首发窗30分钟内三盘同步反抽锁平。", "evidence": "q5/q6/q7: 20:51-21:21全市场跟进"},
            {"step": 9, "name": "关键点", "answer": "[W1][W7] 三端对质首选平/次选负，后台主+0.25。", "evidence": "平30.63%>主30.03%，客39.35%<40.5%"},
            {"step": 10, "name": "风险", "answer": "落槌六问全答：未覆主胜30.03%>15%由亚盘+0.25对冲。", "evidence": "F1/F2定量认错开关已设"},
        ],
        "mechanism": {
            "graph_genes": "[draw-compression-lock, head-fake] | 满锁平共振×客热派发",
            "contract_card": {
                "selection_and_exclusion": "首选平/次选负，主胜居末由亚盘+0.25承接。",
                "key_decision": "7/7未退0.0+五巨头压平指向锁平而非弃守主胜。",
                "bookmaker_hypothesis": "【假设】中盘客热吸引零售筹码后，临盘回水压平锁定平局最小赔付。",
                "competing_explanation": "主队1:0偷袭或客队0:1小胜分叉风险。",
                "net_payout_logic": "【假设】平局D=0同时吃-0.25半水并通杀1X2客热。",
                "evo_block": "21项block约束全通过；体彩1129剪刀差+6.13pp隔离。【无违背·全量通过】",
                "derivation_chain": "浅平半满水+2.25小球+五巨头压平 -> 首选平/次选负。",
            },
        },
        "falsifiers": [
            {"id": "F1", "statement": "客胜临盘回补升盘", "metric": "47/3客水", "trigger": "客水<=0.90或升-0.5", "deadline": "2026-11-15 22:00", "source": "亚盘变盘"},
            {"id": "F2", "statement": "临盘退平手暴砸主胜", "metric": "7家退盘数", "trigger": ">=4/7退0.0且177主<=2.65", "deadline": "2026-11-15 22:00", "source": "亚盘/欧指变盘"},
        ],
        "premortem": {"failed_because": "这场比赛最后输了，是因为拉脱维亚1:0偷袭逸出平/负双选，或亚美尼亚0:1险胜击穿首选平。"},
    }
    _attach_arbiter(payload)
    return payload


class TestPackCardDeterministicContract(unittest.TestCase):
    def test_zero_sqlite_or_db_reads_ast_invariant(self) -> None:
        src = _PACK_PATH.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotIn("sqlite", alias.name.lower())
            elif isinstance(node, ast.ImportFrom) and node.module:
                self.assertNotIn("sqlite", node.module.lower())
        self.assertNotIn("sqlite3", src)
        self.assertNotIn("--dry-run", src)
        self.assertNotIn("--validate", src)

    def test_pack_inplace_happy_path_line_order_and_full_consumer_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            # Clone only .evoontology/versions/ontology_v10/constraints.json
            cdir = root / ".evoontology" / "versions" / "ontology_v10"
            cdir.mkdir(parents=True)
            src_c = _REPO_ROOT / ".evoontology" / "versions" / "ontology_v10" / "constraints.json"
            (cdir / "constraints.json").write_text(src_c.read_text(encoding="utf-8"), encoding="utf-8")

            day = root / "data" / "2026-11-15"
            cards = day / "cards"
            cards.mkdir(parents=True)
            (day / "meta.md").write_text(
                "<!-- SCRAPER:SCHEDULE:START -->\n"
                "| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| 周日006 | 2981563 | 欧国联 | 拉脱维亚 | 亚美尼亚 | 2026-11-15 22:00 | 已完场 (1:1, 半0:0) | [已推演] | [官方未开盘] |\n"
                "<!-- SCRAPER:SCHEDULE:END -->\n",
                encoding="utf-8",
            )
            card_path = cards / "2981563.yaml"
            card_path.write_text(json.dumps(_make_valid_payload(), ensure_ascii=False), encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, str(_PACK_PATH), "--pack-inplace", str(card_path), "--repo-root", str(root)],
                capture_output=True, text=True, encoding="utf-8", check=False, timeout=15,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            rcpt = json.loads(proc.stdout.strip())
            self.assertEqual(rcpt["status"], "ok")
            self.assertEqual(bool(rcpt["advisory_warnings"]), rcpt["card_bytes"] > 18432)
            col3 = rcpt["eight_col_base"]["col3_1x2"]
            with (day / "meta.md").open("a", encoding="utf-8") as ledger:
                ledger.write(f"\n## 推荐\n<!-- published_at=2026-11-15T21:30:00+08:00 -->\n"
                             f"| 周日006 | 拉脱维亚 vs 亚美尼亚 | {col3} | 让球 | 进球 | 去水 | 解读 | 未开盘 |\n")
            self.assertLessEqual(len(proc.stdout.strip().encode("utf-8")), 3072)
            fa_bytes = len(json.dumps(rcpt["final_answer"], ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
            self.assertLessEqual(fa_bytes, 2048)
            self.assertEqual(rcpt["final_answer"]["coverage"]["constraints_total"], 21)
            self.assertEqual(rcpt["final_answer"]["coverage"]["constraints_source"], "resolve")
            self.assertIs(rcpt["final_answer"]["verdict"]["venn_abers_overlap"], True)

            # Verify YAML line-order invariants: worker_receipt line 1, wiki_scan within lines 1..100
            raw_yaml = card_path.read_text(encoding="utf-8")
            yaml_lines = raw_yaml.splitlines()
            self.assertTrue(yaml_lines[0].startswith("worker_receipt: { state: \"ready_to_seal\""))
            ws_line_no = next(i for i, ln in enumerate(yaml_lines, 1) if ln.strip() == "wiki_scan:")
            self.assertLessEqual(ws_line_no, 90)
            parsed_doc = yaml.safe_load(raw_yaml)
            self.assertEqual(len(parsed_doc["announce"]["memory_summary"]["ten_steps"]), 10)
            self.assertEqual(parsed_doc["announce"]["memory_summary"]["ten_steps"][3]["answer"], "不做泊松")
            self.assertEqual(parsed_doc["announce"]["memory_summary"]["data_ref"]["research"]["analysis_phase"], "prematch")

            # Simulate Main Session sealing: flip state + task_completion.verified_by
            sealed_yaml = raw_yaml.replace(
                'worker_receipt: { state: "ready_to_seal"',
                'worker_receipt: { state: "completed"',
                1,
            ).replace(
                'task_completion: { status: "ready_to_seal", verified_by: "pending_finish_ontology_task" }',
                'task_completion: { status: "completed", verified_by: "finish_ontology_task" }',
                1,
            )
            card_path.write_text(sealed_yaml, encoding="utf-8")

            # Consumer 1: settle_day._extract_card + run_day audit
            ext = _SETTLE._extract_card(card_path)
            self.assertTrue(ext["conservation_ok"], ext["conservation_issues"])
            self.assertEqual(ext["governance"]["bandit_status"], "ok")
            self.assertEqual(ext["governance"]["draft_shadow_ids"], ["H6"])
            self.assertIs(ext["conformal"]["venn_abers_overlap"], True)
            self.assertFalse(ext["conformal"]["missing_va_overlap"])
            audit = _SETTLE.run_day(root, "2026-11-15", "audit")
            self.assertEqual(audit["status"], "ok")
            self.assertTrue(audit["conservation_all_ok"])

            # Consumer 2: supodds-mcp sync_day_ledgers & bootstrap_from_repo
            if _SUPODDS_MCP_DIR.is_dir():
                import server as sm_server  # type: ignore

                s_res = sm_server.sync_day_ledgers("2026-11-15", str(root))
                self.assertEqual(s_res["status"], "ok")
                b_rows, b_err = sm_server.BayesianTrackerEngine.load_ledger(root / "data" / "bayesian_tracker.jsonl")
                self.assertIsNone(b_err)
                self.assertGreaterEqual(len(b_rows), 4)
                self.assertTrue(all(r["context_bucket"] == "national_team:even_shallow" for r in b_rows))

    def test_negative_gates_non_echo_constraints_mojibake_bandit_and_constantinou(self) -> None:
        # 1. Missing 1 constraint MUST NOT echo missing constraint ID!
        p = _make_valid_payload()
        dropped_id = p["data_ref"]["constraints_checked"].pop()
        rcpt, _, _, errs = _PACK.pack_payload(p, _REPO_ROOT)
        self.assertIsNone(rcpt)
        c_errs = [e for e in errs if e["code"] == "CONSTRAINTS_SET_MISMATCH"]
        self.assertEqual(len(c_errs), 1)
        self.assertNotIn(dropped_id, c_errs[0]["message"])
        self.assertNotIn(dropped_id, c_errs[0]["fix_hint"])

        # 2. Mojibake detection
        p2 = _make_valid_payload()
        p2["col6_decode"] = "???????? invalid mojibake string"
        _, _, _, errs2 = _PACK.pack_payload(p2, _REPO_ROOT)
        self.assertTrue(any(e["code"] == "MOJIBAKE_DETECTED" for e in errs2))

        # 3. Constantinou split (with parenthetical AH & Sporttery [-1]让负)
        p3 = _make_valid_payload()
        p3["picks"]["1x2_primary"] = "胜"
        p3["picks"]["1x2_secondary"] = "胜"  # also duplicate
        p3["picks"]["ah"] = "[-1]让负（防冷）"
        _, _, _, errs3 = _PACK.pack_payload(p3, _REPO_ROOT)
        codes3 = {e["code"] for e in errs3}
        self.assertIn("DUPLICATE_PRIMARY_SECONDARY", codes3)
        self.assertIn("CONSTANTINOU_DUAL_MARKET_SPLIT", codes3)

        # 4. Bandit flat-string shadow_candidates + missing W5 + VA null + prematch cutoff
        p4 = _make_valid_payload()
        p4["meta"]["odds_cutoff"] = "2026-11-15T22:05:00+08:00"
        p4["wiki_scan"]["shadow_candidates"] = ["playbooks/bare-string.md"]
        p4["mechanism"]["contract_card"]["bookmaker_hypothesis"] = "真实防守无关键词"
        p4["decision"]["conformal"]["venn_abers_overlap"] = None
        _, _, _, errs4 = _PACK.pack_payload(p4, _REPO_ROOT)
        codes4 = {e["code"] for e in errs4}
        self.assertTrue({"NON_PREMATCH_CUTOFF", "MALFORMED_SHADOW_CANDIDATE", "MISSING_W5_HYPOTHESIS", "MISSING_VA_OVERLAP_BOOL"} <= codes4)

        # 4b. matched<=2 still rejects malformed shadow_candidates and small bookie ratios (5/6) don't misclassify AH bucket
        p4b = _make_valid_payload()
        p4b["wiki_scan"] = {"table": "index.md#三", "rows": 9, "matched": 1, "conflict_winner": "primary", "conflict_reason": "单树", "shadow_candidates": ["H1"]}
        p4b["regime"]["ah_tier_and_refund"] = "浅盘(-0.25) 5/6家主高水 ; half_refund"
        _, _, _, errs4b = _PACK.pack_payload(p4b, _REPO_ROOT)
        self.assertEqual({e["code"] for e in errs4b}, {"MALFORMED_SHADOW_CANDIDATE"})
        self.assertEqual(_PACK._extract_numeric_ah_bucket("浅盘(-0.25) 5/6家主高水 ; half_refund"), (0.25, "even_shallow"))

        # 5. Chinese tier label '中盘(-0.5)' / '深盘(-1.0)' allowed when context_bucket matches numeric bucket!
        p5 = _make_valid_payload()
        p5["regime"]["ah_tier_and_refund"] = "中盘(-0.5) ; no_refund"
        p5["wiki_scan"]["context_bucket"] = "national_team:even_shallow"
        rcpt5, _, _, errs5 = _PACK.pack_payload(p5, _REPO_ROOT)
        self.assertEqual(errs5, [])
        self.assertIsNotNone(rcpt5)

        # 6. Numeric bucket mismatch caught cleanly
        p6 = _make_valid_payload()
        p6["regime"]["ah_tier_and_refund"] = "中盘(-0.5) ; no_refund"
        p6["wiki_scan"]["context_bucket"] = "national_team:mid"
        _, _, _, errs6 = _PACK.pack_payload(p6, _REPO_ROOT)
        self.assertTrue(any(e["code"] == "CONTEXT_BUCKET_AH_MISMATCH" for e in errs6))

        # 7. live & known_answer_replay persistence prevents silent leakage in supodds-mcp common.py
        p7 = _make_valid_payload()
        p7["meta"]["analysis_phase"] = "live"
        p7["meta"]["odds_cutoff"] = "2026-11-15T22:30:00+08:00"
        p7["meta"]["known_answer_replay"] = True
        self.assertIsNone(_PACK.pack_payload(p7, _REPO_ROOT)[0])
        del p7["decision"]["primary_arbiter"], p7["decision"]["arbiter_call_id"]
        rcpt7, yaml7, _, errs7 = _PACK.pack_payload(p7, _REPO_ROOT)
        self.assertNotIn("arbiter_pointer", rcpt7)
        self.assertEqual(errs7, [])
        self.assertIsNotNone(yaml7)
        doc7 = yaml.safe_load(yaml7 or "")
        self.assertTrue(doc7["known_answer_replay"])
        self.assertEqual(doc7["announce"]["memory_summary"]["data_ref"]["research"]["analysis_phase"], "live")

    def test_windows_powershell_utf8_stdin_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_path = pathlib.Path(td) / "2981563.yaml"
            payload_json = json.dumps(_make_valid_payload(), ensure_ascii=False)
            ps_script = (
                "[Console]::OutputEncoding = $OutputEncoding = [System.Text.UTF8Encoding]::new($false); "
                f"@'\n{payload_json}\n'@ | py -3.13 -X utf8 \"{_PACK_PATH}\" --stdin --write --output \"{out_path}\" --repo-root \"{_REPO_ROOT}\""
            )
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                capture_output=True, text=True, encoding="utf-8", check=False, timeout=20,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            rcpt = json.loads(proc.stdout.strip())
            self.assertEqual(rcpt["status"], "ok")
            written = out_path.read_text(encoding="utf-8")
            self.assertIn("拉脱维亚", written)
            self.assertNotIn("????", written)

    def test_auto_projected_summary_clipping_and_advisory_breakdown(self) -> None:
        p = _make_valid_payload()
        long_prose = "这是一段超过一百二十字的完整因果推演核心依据，包含初盘到终盘完整变盘节点。" * 5
        p["mechanism"]["contract_card"]["key_decision"] = long_prose
        next(s for s in p["ten_steps"] if s["step"] == 7)["answer"] = "[W3][W6]" + long_prose
        rcpt, yaml_text, _, errs = _PACK.pack_payload(p, _REPO_ROOT)
        self.assertEqual(errs, [])
        self.assertIsNotNone(rcpt)
        doc = yaml.safe_load(yaml_text or "")
        ca = doc["announce"]["comprehensive_assessment"]
        ms = doc["announce"]["memory_summary"]
        # Auto-projected bullets are clipped cleanly & stripped of [W#] tags while source fields remain 100% verbatim
        self.assertLessEqual(len(ca["key_points"][0]), 121)
        self.assertTrue(ca["key_points"][0].endswith("…"))
        self.assertFalse(ca["contradictions"][0].startswith("[W3]"))
        self.assertEqual(ms["mechanism"]["contract_card"]["key_decision"], long_prose)
        self.assertEqual(ms["ten_steps"][6]["answer"], "[W3][W6]" + long_prose)

        # Oversized card emits top-consumer advisory hint without failing exit
        p_big = _make_valid_payload()
        p_big["mechanism"]["contract_card"]["derivation_chain"] = "详细演绎链条内容说明" * 700
        rcpt_big, _, _, errs_big = _PACK.pack_payload(p_big, _REPO_ROOT)
        self.assertEqual(errs_big, [])
        self.assertIsNotNone(rcpt_big)
        assert rcpt_big is not None
        self.assertEqual(len(rcpt_big["advisory_warnings"]), 1)
        self.assertIn("largest:", rcpt_big["advisory_warnings"][0])
        self.assertIn("contract_card=", rcpt_big["advisory_warnings"][0])
        self.assertIn("do NOT run --pack-inplace again on YAML", rcpt_big["advisory_warnings"][0])

    def test_step3b_adversarial_hardening_invariants(self) -> None:
        # 1. Distinct 1X2 pair + favorite AH / full-width Sporttery triggers CONSTANTINOU_DUAL_MARKET_SPLIT
        for p1, p2, ah in (
            ("平", "负", "拉脱维亚 -0.5"),
            ("平", "负", "【-1】让胜"),
            ("胜", "平", "亚美尼亚 -0.25"),
        ):
            p = _make_valid_payload()
            p["picks"]["1x2_primary"] = p1
            p["picks"]["1x2_secondary"] = p2
            p["picks"]["ah"] = ah
            _, _, _, errs = _PACK.pack_payload(p, _REPO_ROOT)
            self.assertIn("CONSTANTINOU_DUAL_MARKET_SPLIT", {e["code"] for e in errs}, f"failed on {p1}/{p2}/{ah}")

        # 2. Unparseable picks.ah triggers UNPARSEABLE_AH_PICK
        p_bad_ah = _make_valid_payload()
        p_bad_ah["picks"]["ah"] = "看好拉脱维亚不败"
        _, _, _, errs_ah = _PACK.pack_payload(p_bad_ah, _REPO_ROOT)
        self.assertIn("UNPARSEABLE_AH_PICK", {e["code"] for e in errs_ah})

        # 3. Exact-token 7-table check blocks substring bypass ("欧指变盘" != "欧指") + validates row state/result & telemetry
        p_sub = _make_valid_payload()
        p_sub["data_ref"]["coverage_manifest"] = [
            {"dimension": "基本情况", "table": "球队基本情况", "expected_rows": 46, "observed_rows": 46, "state": "present", "event_id": "q1_1", "count_event_id": "q1_1", "result": "ok; truncated=false"},
            {"dimension": "欧指变盘", "table": "欧指变盘", "expected_rows": 80, "observed_rows": 80, "state": "missing", "event_id": "q7_1", "count_event_id": "q7_1", "result": "error"},
            {"dimension": "亚盘变盘", "table": "亚盘变盘", "expected_rows": 31, "observed_rows": 31, "state": "present", "event_id": "q5_1", "count_event_id": "q5_1", "result": "ok; truncated=false"},
            {"dimension": "大小球变盘", "table": "大小球变盘", "expected_rows": 49, "observed_rows": 49, "state": "present", "event_id": "q6_1", "count_event_id": "q6_1", "result": "ok; truncated=false"},
        ]
        p_sub["data_ref"]["events_count"] = 0
        p_sub["data_ref"]["semantic_calls_count"] = False
        p_sub["data_ref"]["resolved_count"] = ""
        _, _, _, errs_sub = _PACK.pack_payload(p_sub, _REPO_ROOT)
        codes_sub = {e["code"] for e in errs_sub}
        self.assertTrue({
            "INCOMPLETE_SEVEN_TABLES",
            "INVALID_MANIFEST_STATE",
            "INVALID_MANIFEST_RESULT",
            "INVALID_EVENTS_COUNT",
            "INVALID_SEMANTIC_CALLS_COUNT",
            "MISSING_REQUIRED",
        } <= codes_sub, codes_sub)

        # 4. alpha_target=None defaults safely to 0.20; non-numeric alpha_target / wiki_scan.rows return structured errors
        p_at_none = _make_valid_payload()
        p_at_none["decision"]["conformal"]["alpha_target"] = None
        rcpt_at, yaml_at, _, errs_at = _PACK.pack_payload(p_at_none, _REPO_ROOT)
        self.assertEqual(errs_at, [])
        self.assertIsNotNone(rcpt_at)
        self.assertAlmostEqual(yaml.safe_load(yaml_at or "")["announce"]["memory_summary"]["decision"]["conformal"]["alpha_target"], 0.20)

        p_bad_num = _make_valid_payload()
        p_bad_num["decision"]["conformal"]["alpha_target"] = "bad"
        p_bad_num["wiki_scan"]["rows"] = "nine"
        _, _, _, errs_num = _PACK.pack_payload(p_bad_num, _REPO_ROOT)
        self.assertTrue({"INVALID_ALPHA_TARGET", "INVALID_WIKI_ROWS"} <= {e["code"] for e in errs_num})

        # 5. Unsigned parenthesized '(1)' rejected (parity with context.py:110); league_tier mismatch & invalid matched<=2 bucket caught
        p_uns = _make_valid_payload()
        p_uns["regime"]["ah_tier_and_refund"] = "深盘(1) ; full_refund"
        _, _, _, errs_uns = _PACK.pack_payload(p_uns, _REPO_ROOT)
        self.assertIn("MISSING_NUMERIC_AH_LINE", {e["code"] for e in errs_uns})

        p_lt = _make_valid_payload()
        p_lt["wiki_scan"]["context_bucket"] = "top5:even_shallow"
        _, _, _, errs_lt = _PACK.pack_payload(p_lt, _REPO_ROOT)
        self.assertIn("CONTEXT_BUCKET_LEAGUE_MISMATCH", {e["code"] for e in errs_lt})

        p_m1 = _make_valid_payload()
        p_m1["wiki_scan"] = {"table": "index.md#三", "rows": 9, "matched": 1, "context_bucket": "bogus:bucket"}
        _, _, _, errs_m1 = _PACK.pack_payload(p_m1, _REPO_ROOT)
        self.assertIn("INVALID_CONTEXT_BUCKET", {e["code"] for e in errs_m1})

        # 6. Unescaped ASCII pipe '|' and Unicode replacement char '\ufffd' rejected
        p_pipe = _make_valid_payload()
        p_pipe["col6_decode"] = "临盘飙水 | 锁平\ufffd"
        p_pipe["picks"]["ah"] = "拉脱维亚 +0.25 | 防冷"
        _, _, _, errs_pipe = _PACK.pack_payload(p_pipe, _REPO_ROOT)
        self.assertTrue({"UNESCAPED_PIPE", "MOJIBAKE_DETECTED"} <= {e["code"] for e in errs_pipe})

        # 7. --pack-inplace target filename / sales_date mismatch guard
        p_tgt = _make_valid_payload(match_id="2981563", sales_date="2026-11-15")
        wrong_path = _REPO_ROOT / "data" / "2026-11-16" / "cards" / "9999999.yaml"
        _, _, _, errs_tgt = _PACK.pack_payload(p_tgt, _REPO_ROOT, output_override=wrong_path)
        self.assertTrue({"TARGET_MATCH_ID_MISMATCH", "TARGET_SALES_DATE_MISMATCH"} <= {e["code"] for e in errs_tgt})

    def test_stage2_skill_wiring_contextual_ts_and_anti_leak_contract(self) -> None:
        skill_path = _REPO_ROOT / "skills" / "deep-analysis" / "SKILL.md"
        skill_text = skill_path.read_text(encoding="utf-8")
        self.assertLessEqual(len(skill_text.splitlines()), 120)
        self.assertGreaterEqual(skill_text.count("contextual_ts"), 2)
        # W7 owns this countercheck. The scheduler points to it without restating thresholds.
        rules = (skill_path.parent / "references" / "03-裁决与交接.md").read_text(encoding="utf-8")
        self.assertIn("同步走弱被动抬高 `w_fair`", rules)
        self.assertIn("references/03-裁决与交接.md#321-赛前首选裁决与交接", skill_text)
        self.assertIn("why_over", rules)
        self.assertIn("swap_if", rules)
        self.assertIsNone(re.search(r"\b\d{7}\b", skill_text))

        # U4 happy path: contextual_ts + venn_abers_overlap=False + away upset primary with consistent AH
        p_cts = _make_valid_payload()
        p_cts["wiki_scan"]["exploration_mode"] = "contextual_ts"
        p_cts["picks"]["1x2_primary"] = "负"
        p_cts["picks"]["1x2_secondary"] = "平"
        p_cts["picks"]["ah"] = "亚美尼亚 -0.25"
        p_cts["market_vector"]["tri_market_features"].update(ah_fav_low_water_count=3, ou_line=2.5, ou_under_water=0.90)
        p_cts["decision"]["conformal"]["venn_abers_overlap"] = False
        _attach_arbiter(p_cts, "ADH")
        rcpt_cts, _, _, errs_cts = _PACK.pack_payload(p_cts, _REPO_ROOT)
        self.assertEqual(errs_cts, [])
        self.assertIsNotNone(rcpt_cts)
        assert rcpt_cts is not None
        self.assertIs(rcpt_cts["final_answer"]["verdict"]["venn_abers_overlap"], False)

        # U4 legacy compatibility: existing archived bayes_ucb cards on 2026-11-26 & 2026-11-27 pass audit
        for s_date in ("2026-11-26", "2026-11-27"):
            if (_REPO_ROOT / "data" / s_date / "meta.md").is_file():
                aud = _SETTLE.run_day(_REPO_ROOT, s_date, "audit")
                self.assertEqual(aud["status"], "ok", f"audit failed on {s_date}")
                self.assertTrue(aud["conservation_all_ok"], f"conservation failed on {s_date}")


def _extract_sql_blocks(md_text: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"```sql\s*\n(.*?)\n```", md_text, flags=re.DOTALL)]


def _build_synthetic_seven_table_db() -> sqlite3.Connection:
    """In-memory synthetic 7-table SQLite fixture for Q1-Q7 equivalence (zero production .db reads)."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(
        """
        CREATE TABLE 球队基本情况 (
          比赛ID TEXT, 数据类型 TEXT, 联赛 TEXT, 主队 TEXT, 客队 TEXT, 开球时间 TEXT,
          竞彩编号 TEXT, 销售日 TEXT, 队伍 TEXT, 身份 TEXT, 号码 INTEGER, 姓名 TEXT, 位置 TEXT, 伤停原因 TEXT
        );
        CREATE TABLE 欧指 (
          比赛ID TEXT, 机构编号 INTEGER, 机构 TEXT,
          初盘主胜 REAL, 初盘平局 REAL, 初盘客胜 REAL, "初盘返还率(%)" REAL,
          最新主胜 REAL, 最新平局 REAL, 最新客胜 REAL, "最新返还率(%)" REAL
        );
        CREATE TABLE 欧指变盘 (
          机构编号 INTEGER, 机构 TEXT, 来源端点 TEXT, 变盘时间 TEXT,
          主胜赔率 REAL, 平局赔率 REAL, 客胜赔率 REAL
        );
        CREATE TABLE 亚盘 (
          机构编号 INTEGER, 机构 TEXT, 更新时间 TEXT,
          初盘盘口 TEXT, 初盘主水 REAL, 初盘客水 REAL,
          最新盘口 TEXT, 最新主水 REAL, 最新客水 REAL
        );
        CREATE TABLE 亚盘变盘 (
          机构编号 INTEGER, 机构 TEXT, 状态 TEXT, 变盘时间 TEXT,
          主水 REAL, 盘口 TEXT, 客水 REAL
        );
        CREATE TABLE 大小球 (
          机构编号 INTEGER, 机构 TEXT, 更新时间 TEXT,
          初盘盘口 TEXT, 初盘大球 REAL, 初盘小球 REAL,
          最新盘口 TEXT, 最新大球 REAL, 最新小球 REAL
        );
        CREATE TABLE 大小球变盘 (
          机构编号 INTEGER, 机构 TEXT, 状态 TEXT, 变盘时间 TEXT,
          大球 REAL, 盘口 TEXT, 小球 REAL
        );
        """
    )
    conn.executemany(
        "INSERT INTO 球队基本情况 VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            ("9990001", "比赛信息", "示例联赛", "主队A", "客队B", "2026-11-15 22:00", "周日001", "2026-11-15", "", "", 0, "", "", ""),
            ("9990001", "伤停", "示例联赛", "主队A", "客队B", "2026-11-15 22:00", "周日001", "2026-11-15", "主队A", "伤停", 9, "球员甲", "前锋", "腿筋"),
            ("9990001", "伤停", "示例联赛", "主队A", "客队B", "2026-11-15 22:00", "周日001", "2026-11-15", "客队B", "伤停", 6, "球员乙", "中卫", "复出"),
            ("9990001", "伤停", "示例联赛", "主队A", "客队B", "2026-11-15 22:00", "周日001", "2026-11-15", "客队B", "伤停", 20, "球员丙", "后腰", "资格限制"),
            ("9990001", "伤停", "示例联赛", "主队A", "客队B", "2026-11-15 22:00", "周日001", "2026-11-15", "客队B", "伤停", 11, "球员丁", "边锋", "出战待定"),
            ("9990001", "阵容", "示例联赛", "主队A", "客队B", "2026-11-15 22:00", "周日001", "2026-11-15", "主队A", "首发", 1, "门将甲", "门将", ""),
            ("9990001", "阵容", "示例联赛", "主队A", "客队B", "2026-11-15 22:00", "周日001", "2026-11-15", "客队B", "首发", 1, "门将乙", "门将", ""),
        ],
    )
    conn.executemany(
        "INSERT INTO 欧指 VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [
            ("9990001", 2, "必发", 2.06, 3.95, 3.10, 94.2, 2.12, 4.10, 3.40, 99.0),
            ("9990001", 80, "澳彩", 2.83, 3.18, 2.25, 92.1, 2.90, 3.10, 2.35, 92.4),
            ("9990001", 177, "平博", 3.05, 3.06, 2.46, 94.2, 3.20, 3.14, 2.47, 96.5),
            ("9990001", 281, "Bet365", 3.10, 3.20, 2.30, 94.5, 3.40, 3.25, 2.20, 94.8),
            ("9990001", 545, "皇冠", 2.83, 3.35, 2.34, 93.8, 2.85, 3.10, 2.44, 94.1),
            ("9990001", 1129, "中国体彩", 3.10, 3.15, 2.05, 87.8, 3.35, 3.10, 1.93, 87.8),
        ],
    )
    euro_rows = [
        # CID 2: thin early open (booksum 1.0613 > 1.052632) -> liquid intraday (booksum 1.0064) -> latest
        (2, "必发", "1x2d.js", "2026-11-14 18:00:00", 2.06, 3.95, 3.10),
        (2, "必发", "1x2d.js", "2026-11-15 19:30:00", 2.00, 3.90, 4.00),
        (2, "必发", "1x2d.js", "2026-11-15 21:00:00", 2.12, 4.10, 3.40),
        (80, "澳彩", "1x2d.js", "2026-11-14 18:00:00", 2.83, 3.18, 2.25),
        (80, "澳彩", "1x2d.js", "2026-11-15 21:10:00", 2.90, 3.10, 2.35),
        (281, "Bet365", "1x2d.js", "2026-11-14 18:00:00", 3.10, 3.20, 2.30),
        (281, "Bet365", "1x2d.js", "2026-11-15 19:14:00", 3.40, 3.25, 2.20),
        (545, "皇冠", "1x2d.js", "2026-11-14 18:00:00", 2.83, 3.35, 2.34),
        (545, "皇冠", "1x2d.js", "2026-11-15 21:17:00", 2.85, 3.10, 2.44),
        (1129, "中国体彩", "1x2d.js", "2026-11-14 18:00:00", 3.10, 3.15, 2.05),
        (1129, "中国体彩", "1x2d.js", "2026-11-15 20:43:00", 3.35, 3.10, 1.93),
        # Live row (>= 22:00) & post-cutoff row (> 21:21)
        (177, "平博", "1x2d.js", "2026-11-15 21:55:00", 3.25, 3.12, 2.45),
        (177, "平博", "1x2d.js", "2026-11-15 22:15:00", 2.60, 3.00, 2.80),
    ]
    # Add 38 prematch moves for CID 177 spanning all 5 windows to exercise M4 (>34 moves) + dedup
    euro_rows.append((177, "平博", "1x2d.js", "2026-11-14 18:01:00", 3.05, 3.06, 2.46))
    for i in range(1, 37):
        day = "14" if i < 6 else "15"
        hr = (18 + i) if i < 6 else min(21, 8 + (i - 6) // 3)
        mn = (i * 7) % 55
        if day == "15" and hr == 21 and mn > 19:
            mn = 18
        ts = f"2026-11-{day} {hr:02d}:{mn:02d}:{i % 50:02d}"
        euro_rows.append((177, "平博", "1x2d.js", ts, round(3.05 + (i % 7) * 0.05, 2), round(3.06 + (i % 4) * 0.03, 2), round(2.46 - (i % 6) * 0.04, 2)))
    # Exact duplicate row + latest prematch within cutoff (21:20)
    euro_rows.append((177, "平博", "1x2d.js", "2026-11-15 21:19:00", 3.20, 3.14, 2.47))
    euro_rows.append((177, "平博", "1x2d.js", "2026-11-15 21:20:00", 3.20, 3.14, 2.47))
    conn.executemany("INSERT INTO 欧指变盘 VALUES (?,?,?,?,?,?,?)", euro_rows)

    conn.executemany(
        "INSERT INTO 亚盘 VALUES (?,?,?,?,?,?,?,?,?)",
        [
            (1, "澳彩", "2026-11-15 21:00:00", "-0/0.5", 0.79, 1.05, "-0/0.5", 0.84, 1.00),
            (3, "皇冠", "2026-11-15 21:15:00", "-0.5", 0.90, 0.96, "-0/0.5", 0.78, 1.12),
            (8, "Bet365", "2026-11-15 21:17:00", "0", 0.88, 0.98, "0", 0.95, 0.91),
            (12, "易胜博", "2026-11-15 21:18:00", "1", 0.85, 0.99, "1", 0.88, 0.96),
            (42, "188Bet", "2026-11-15 21:19:00", "-0/0.5", 0.81, 0.96, "-0/0.5", 0.77, 1.05),
            (47, "平博", "2026-11-15 21:20:00", "-0/0.5", 0.74, 1.09, "-0/0.5", 0.81, 1.10),
        ],
    )
    conn.executemany(
        "INSERT INTO 亚盘变盘 VALUES (?,?,?,?,?,?,?)",
        [
            # CID 47: same-line peak + trough + late rebound (delta_w_late = +0.19; 最新距开球h = 0.7)
            (47, "平博", "早", "2026-11-14 18:01:00", 0.74, "-0/0.5", 1.09),
            (47, "平博", "即", "2026-11-15 19:00:00", 0.75, "-0/0.5", 1.11),
            (47, "平博", "即", "2026-11-15 20:22:00", 0.98, "-0/0.5", 0.91),
            (47, "平博", "即", "2026-11-15 21:20:00", 0.81, "-0/0.5", 1.10),
            (47, "平博", "滚", "2026-11-15 22:10:00", 0.85, "-0/0.5", 1.02),
            # CID 3: cross-line downgrade (-0.5 -> -0/0.5)
            (3, "皇冠", "早", "2026-11-14 18:00:00", 0.90, "-0.5", 0.96),
            (3, "皇冠", "即", "2026-11-15 21:15:00", 0.78, "-0/0.5", 1.12),
            # CID 8: 0.0 line switching away-low
            (8, "Bet365", "早", "2026-11-14 18:00:00", 0.88, "0", 0.98),
            (8, "Bet365", "即", "2026-11-15 20:00:00", 0.92, "0", 0.94),
            (8, "Bet365", "即", "2026-11-15 21:17:00", 0.95, "0", 0.91),
            # CID 12: +1 home favorite line
            (12, "易胜博", "早", "2026-11-14 18:00:00", 0.85, "1", 0.99),
            (12, "易胜博", "即", "2026-11-15 21:18:00", 0.88, "1", 0.96),
            # CID 1 & 42 single move; CID 48 intentionally empty!
            (1, "澳彩", "即", "2026-11-15 21:00:00", 0.84, "-0/0.5", 1.00),
            (42, "188Bet", "即", "2026-11-15 21:19:00", 0.77, "-0/0.5", 1.05),
        ],
    )
    conn.executemany(
        "INSERT INTO 大小球 VALUES (?,?,?,?,?,?,?,?,?)",
        [
            (47, "平博", "2026-11-15 21:20:00", "2/2.5", 1.00, 0.80, "2/2.5", 1.02, 0.85),
            (3, "皇冠", "2026-11-15 21:15:00", "2.5", 0.95, 0.85, "2/2.5", 1.08, 0.80),
        ],
    )
    conn.executemany(
        "INSERT INTO 大小球变盘 VALUES (?,?,?,?,?,?,?)",
        [
            (47, "平博", "早", "2026-11-14 18:01:00", 1.00, "2/2.5", 0.80),
            (47, "平博", "即", "2026-11-15 14:00:00", 0.79, "2", 1.10),
            (47, "平博", "即", "2026-11-15 21:01:00", 0.99, "2/2.5", 0.88),
            (47, "平博", "即", "2026-11-15 21:20:00", 1.02, "2/2.5", 0.85),
            (47, "平博", "滚", "2026-11-15 22:10:00", 0.92, "2", 0.95),
            (3, "皇冠", "早", "2026-11-14 18:00:00", 0.95, "2.5", 0.85),
            (3, "皇冠", "即", "2026-11-15 21:15:00", 1.08, "2/2.5", 0.80),
        ],
    )
    return conn


def _evo_market_snapshot(conn, cutoff="2026-11-15T21:21:00+08:00"):
    blocks = _extract_sql_blocks((_REPO_ROOT / "skills/deep-analysis/references/01-看数与物理基准.md").read_text(encoding="utf-8"))
    snapshot = {"kickoff_at": "2026-11-15T22:00:00+08:00", "evidence_cutoff_at": cutoff}
    for i in range(1, 7):
        cur = conn.execute(blocks[i].replace("{evidence_cutoff_at}", cutoff))
        snapshot[f"q{i+1}"] = [dict(zip([c[0] for c in cur.description], row)) for row in cur.fetchall()]
    return snapshot


def _snapshot_items(snapshot):
    from engines.feature_extractor import CORE_EURO_8_CIDS
    return [{"cid": r["机构编号"], "latest": [r[k] for k in ("最新主胜", "最新平局", "最新客胜")]}
            for r in snapshot["q2"] if r["机构编号"] in CORE_EURO_8_CIDS
            and all(r[k] is not None and r[k] >= 1 for k in ("最新主胜", "最新平局", "最新客胜"))]


def _compact_market_snapshot(snapshot):
    from engines.feature_extractor import CORE_EURO_8_CIDS, SPORTTERY_CID
    result = {k: snapshot[k] for k in ('kickoff_at', 'evidence_cutoff_at')}
    result['q2'] = [[r['机构编号'], json.loads(r['特征关键帧']) if isinstance(r['特征关键帧'], str) else r['特征关键帧']]
                    for r in snapshot['q2'] if r['机构编号'] in (*CORE_EURO_8_CIDS, SPORTTERY_CID)]
    for key, left, right in (('q5', '主水', '客水'), ('q6', '大球', '小球')):
        result[key] = [[r[k] for k in ('机构编号', '变盘时间', '原记录序号', left, '盘口', right)]
                       for r in snapshot[key] if r['计算帧']]
    return result


def test_snapshot_batch_matches_offline_raw_vector(tmp_path):
    import hashlib
    from statistics import median
    from time import perf_counter
    from engines.feature_extractor import devig_market_batch, extract_features_from_db, vectorize_market_features
    from engines.devig import OoEpcCalculator

    cutoff = "2026-11-15T21:21:00+08:00"
    with _build_synthetic_seven_table_db() as conn:
        snapshot = _evo_market_snapshot(conn, cutoff)
        db = tmp_path / "fixture.db"
        conn.commit()
        with sqlite3.connect(db) as target:
            conn.backup(target)
    items = _snapshot_items(snapshot)
    legacy = OoEpcCalculator.solve_batch(items)
    assert devig_market_batch(items) == legacy
    compact = _compact_market_snapshot(snapshot)
    online = devig_market_batch(items, compact)
    assert online == devig_market_batch(items, snapshot)
    offline = extract_features_from_db(db, cutoff)
    for key in ("market_probs", "market_source"):
        assert online[key] == offline[key], key
    assert vectorize_market_features(online['market_features'], 14, online['market_probs']) == offline['vector_14']
    assert vectorize_market_features(online['market_features'], 10, online['market_probs']) == offline['vector_10']
    assert online["market_features"] == offline["raw_tri_market_features"]
    assert online["market_probs"] == next(r for r in legacy["results"] if r["cid"] == 177)["latest"]["unrounded_probs"]
    raw = online["market_features"]
    assert raw["n_euro_paired_3h"] == 4  # BF's first liquid quote has no eligible 3h anchor.
    assert raw["draw_odds_top5"] == 3.14  # Only the specified group: 3.10, 3.14, 3.25.
    assert raw["ou_line"] == 2.25
    assert abs(raw["ou_water_cooling"] - .225) < 1e-12
    assert raw["ah_line_latest"] == .25  # Titan away-giving sign is inverted once.
    assert raw["ah_unchanged"] is False
    assert all(online[key] == legacy[key] for key in legacy)
    payload = _make_valid_payload(match_id='9990001')
    payload['meta']['db_sha256'] = hashlib.sha256(db.read_bytes()).hexdigest()
    payload['market_vector']['tri_market_features'] = raw
    payload['decision']['probabilities'] = dict(zip(('home', 'draw', 'away'), online['market_probs']), source='pinnacle_177')
    payload['picks'].update({'1x2_primary': '负', '1x2_secondary': '平'})
    payload['mechanism']['contract_card']['key_decision'] = (
        "虽有平(D/DRAW_PROTECTION_RESONANCE)候选，但末段欧指与亚盘反证不足以推翻客胜锚，"
        "平局压缩未获 sharp 确认，故维持首选负、次选防平。"
    )
    _attach_arbiter(payload, 'ADH')
    receipt, card_yaml, _, errors = _PACK.pack_payload(payload, _REPO_ROOT)
    assert errors == []
    card = yaml.safe_load(card_yaml)
    saved = card['announce']['memory_summary']
    assert saved['market_vector']['tri_market_features'] == raw
    assert [saved['decision']['probabilities'][k] for k in ('home', 'draw', 'away')] == online['market_probs']
    from engines.qualification import source_error
    assert source_error({'match_id': '9990001', 'sales_date': '2026-11-15',
                         'inputs': saved['decision']['primary_arbiter']['inputs']}, db, offline) is None
    # Record the payload/CPU tradeoff without imposing a machine-dependent latency gate.
    full = {k: v for k, v in snapshot.items() if k != 'q7'}
    timings = []
    for observed in (None, full, compact):
        samples = []
        for _ in range(20):
            start = perf_counter()
            devig_market_batch(items, observed)
            samples.append((perf_counter() - start) * 1000)
        timings.append(round(median(samples), 3))
    sizes = [len(json.dumps(value, ensure_ascii=False).encode('utf-8'))
             for value in ({'items': items}, {'items': items, 'snapshot': full}, {'items': items, 'snapshot': compact})]
    response_bytes = len(json.dumps(online, ensure_ascii=False).encode('utf-8'))
    print(f'U1 synthetic batch bytes legacy/full/compact={sizes}; median_ms={timings}; response_bytes={response_bytes}; queries=7;batch_calls=1')


def test_snapshot_physical_chronology_missing_and_round_trip(tmp_path):
    from engines.feature_extractor import devig_market_batch, extract_features_from_db, vectorize_market_features

    with _build_synthetic_seven_table_db() as conn:
        # Same instant, later original row: latest incomplete must not revive an old quote.
        conn.execute("INSERT INTO 欧指变盘 VALUES (80,'澳彩','1x2d.js','2026-11-15T13:10:00Z',0,3.1,2.35)")
        conn.execute("INSERT INTO 亚盘变盘 VALUES (47,'平博','即','2026-11-15T13:20:00Z',0,'-0/0.5',1.1)")
        conn.execute("INSERT INTO 大小球变盘 VALUES (3,'皇冠','即','2026-11-15T13:15:00Z',0,'2/2.5',.8)")
        # Prematch-looking live rows, cutoff+1s and the kickoff instant are excluded.
        conn.execute("INSERT INTO 亚盘变盘 VALUES (3,'皇冠','滚','2026-11-15 20:00',.1,'4',2)")
        conn.execute("INSERT INTO 大小球变盘 VALUES (47,'平博','滚','2026-11-15 20:00',.1,'6',2)")
        conn.execute("INSERT INTO 欧指变盘 VALUES (177,'平博','1x2d.js','2026-11-15T13:21:01Z',1.1,8,10)")
        conn.execute("INSERT INTO 欧指变盘 VALUES (177,'平博','1x2d.js','2026-11-15T14:00:00Z',1.1,8,10)")
        # A rise and return is not a continuously unchanged line.
        conn.execute("INSERT INTO 亚盘变盘 VALUES (8,'Bet365','即','2026-11-15 19:00',.9,'0.5',.98)")
        snapshot = _evo_market_snapshot(conn)
        compact = _compact_market_snapshot(snapshot)
        online = devig_market_batch(_snapshot_items(snapshot), compact)
        assert online == devig_market_batch(_snapshot_items(snapshot), snapshot)
        conn.commit()
        db = tmp_path / 'chronology.db'
        with sqlite3.connect(db) as target:
            conn.backup(target)
    offline = extract_features_from_db(db, snapshot['evidence_cutoff_at'])
    assert online['market_features'] == offline['raw_tri_market_features']
    assert vectorize_market_features(online['market_features'], 14, online['market_probs']) == offline['vector_14']
    assert online['market_features']['n_euro_core'] == 4
    assert online['market_features']['n_ah_books'] == 5
    assert online['market_features']['n_ou_books'] == 1
    assert online['market_features']['ah_unchanged'] is False
    q7_80 = [r for r in snapshot['q7'] if r['机构编号'] == 80]
    assert q7_80[-1]['主胜赔率'] == 0  # Equal UTC/local instants use rowid.


def test_snapshot_local_and_offset_cutoffs_have_identical_quotes():
    with _build_synthetic_seven_table_db() as conn:
        local = _evo_market_snapshot(conn, '2026-11-15 21:21:00')
        offset = _evo_market_snapshot(conn, '2026-11-15T21:21:00+08:00')
    assert {k: v for k, v in local.items() if k.startswith('q')} == {
        k: v for k, v in offset.items() if k.startswith('q')}


def test_sql_and_offline_exclude_live_state_aliases(tmp_path):
    from engines.feature_extractor import extract_features_from_db
    with _build_synthetic_seven_table_db() as conn:
        before = _evo_market_snapshot(conn)
        for state in ('滚', '滚球', '走地', 'LIVE', 'in_play', 'in-play', 'in play', 'rolling'):
            for table in ('亚盘变盘', '大小球变盘'):
                conn.execute(f"INSERT INTO {table} VALUES (47,'平博',?,'2026-11-15 21:20:10',.01,'9',2)", (state,))
        after = _evo_market_snapshot(conn)
        conn.commit()
        db = tmp_path / 'live.db'
        with sqlite3.connect(db) as target:
            conn.backup(target)
    assert after == before
    offline = extract_features_from_db(db, before['evidence_cutoff_at'])
    assert offline['raw_tri_market_features']['ah_line_latest'] == .25
    assert offline['raw_tri_market_features']['ou_line'] == 2.25


class TestSqlTemplatesEquivalence(unittest.TestCase):
    EXPECTED_COLS = [
        ["比赛ID", "数据类型", "联赛", "主队", "客队", "开球时间", "竞彩编号", "销售日", "队伍", "身份", "号码", "姓名", "位置", "伤停原因", "伤停状态分组"],
        ["比赛ID", "机构编号", "机构", "初盘主胜", "初盘平局", "初盘客胜", "初盘返还率(%)", "最新主胜", "最新平局", "最新客胜", "最新返还率(%)", "变盘次数", "初盘t0", "有效初盘t_liq", "主最低", "主最高", "平最低", "平最高", "客最低", "客最高", "最新已知t_latest", "非体彩主低客高", "非体彩主胜方向", "非体彩客胜方向", "非体彩近3h主胜方向", "非体彩近3h客胜方向"],
        ["机构编号", "机构", "当前阶段变盘次数", "静态盘切片", "初盘时间", "初盘盘口", "初盘主水", "初盘客水", "同盘高水时间", "同盘最高上盘水", "谷点时间", "谷点上盘水", "谷点距最新h", "亚盘主低客高", "rebound_status", "前盘口收盘时间", "前盘口", "前盘口收盘上盘水", "最新让球方向", "最新时间", "最新盘口", "最新主水", "最新客水", "最新上盘水", "最新下盘水", "最新距开球h", "delta_w_late"],
        ["机构编号", "机构", "当前阶段变盘次数", "静态盘切片", "初盘时间", "初盘盘口", "初盘大球", "初盘小球", "同盘高水时间", "同盘最高大球", "谷点时间", "谷点大球", "谷点距最新h", "rebound_status", "前盘口收盘时间", "前盘口", "前盘口收盘大球", "最新时间", "最新盘口", "最新大球", "最新小球", "最新距开球h", "delta_over_late"],
        ["机构编号", "机构", "变盘时间", "主水", "盘口", "客水", "上盘水", "下盘水"],
        ["机构编号", "机构", "变盘时间", "大球", "盘口", "小球"],
        ["机构编号", "机构", "阶段", "变盘时间", "主胜赔率", "平局赔率", "客胜赔率"],
    ]

    def test_size_caps_and_seven_table_sql_equivalence(self) -> None:
        doc_path = _REPO_ROOT / "skills" / "deep-analysis" / "references" / "01-看数与物理基准.md"
        doc_text = doc_path.read_text(encoding="utf-8")
        file_bytes = len(doc_text.encode("utf-8"))
        blocks = _extract_sql_blocks(doc_text)
        self.assertEqual(len(blocks), 7)
        sql_bytes = sum(len(b.encode("utf-8")) for b in blocks)
        self.assertLessEqual(file_bytes, 26500, f"01-看数与物理基准.md is {file_bytes} B (>26500 B)")
        self.assertLessEqual(sql_bytes, 20000, f"Q1-Q7 fenced SQL is {sql_bytes} B (>20000 B)")

        head_proc = subprocess.run(
            ["git", "show", "HEAD:skills/deep-analysis/references/01-看数与物理基准.md"],
            cwd=str(_REPO_ROOT), capture_output=True, text=True, encoding="utf-8", check=False,
        )
        old_blocks = _extract_sql_blocks(head_proc.stdout) if head_proc.returncode == 0 else []

        conn = _build_synthetic_seven_table_db()
        try:
            # Publishing after kickoff must still use only pre-kickoff quotes.
            for phase, cutoff in (("prematch", "2026-11-15T21:21:00+08:00"), ("live", "2026-11-15T22:30:00+08:00")):
                cur_results = []
                for idx, sql in enumerate(blocks):
                    q = sql.replace("{evidence_cutoff_at}", cutoff).replace("{analysis_phase}", phase)
                    cur = conn.execute(q)
                    cols = [d[0] for d in cur.description]
                    rows = cur.fetchall()
                    additions = {1: ["特征关键帧"],
                                 2: ["同盘高水主水", "同盘高水客水", "谷点主水", "谷点客水", "前盘口主水", "前盘口客水"],
                                 3: ["同盘高水小球", "谷点小球", "前盘口小球"]}
                    expected = (["原记录序号"] if idx in (4, 5) else []) + self.EXPECTED_COLS[idx] + additions.get(idx, []) + (["计算帧"] if idx in (4, 5) else [])
                    self.assertEqual(cols, expected, f"Q{idx + 1} ({phase}) column drift")
                    cur_results.append((cols, rows))

                if phase == "prematch":
                    # Q1 injury de-duplication column separates 复出 / 待定 / 资格限制 from 实质缺阵
                    q1_by_name = {r[11]: dict(zip(cur_results[0][0], r)) for r in cur_results[0][1] if r[1] == "伤停"}
                    self.assertEqual(q1_by_name["球员甲"]["伤停状态分组"], "实质缺阵")
                    self.assertEqual(q1_by_name["球员乙"]["伤停状态分组"], "复出(非缺阵)")
                    self.assertEqual(q1_by_name["球员丙"]["伤停状态分组"], "长期非伤停(资格/回避)")
                    self.assertEqual(q1_by_name["球员丁"]["伤停状态分组"], "出战待定")
                    # Q2 CID 2: thin t0 -> liquid intraday t_liq; non-CID 2 rows emit None
                    q2_by_cid = {r[1]: dict(zip(cur_results[1][0], r)) for r in cur_results[1][1]}
                    self.assertLessEqual(len(q2_by_cid), 21)
                    self.assertEqual(q2_by_cid[2]["初盘t0"], "11-14 18:00:00 2.06/3.95/3.1")
                    self.assertEqual(q2_by_cid[2]["有效初盘t_liq"], "11-15 19:30:00 2.0/3.9/4.0")
                    for non_bf_cid in (80, 177, 281, 545, 1129):
                        self.assertIsNone(q2_by_cid[non_bf_cid]["有效初盘t_liq"])
                    # Q3 CID 47: 最新距开球h MUST be +0.7h (no -8.0h timezone drift!), delta_w_late = +0.19, CID 48 empty slot present
                    q3_by_cid = {r[0]: dict(zip(cur_results[2][0], r)) for r in cur_results[2][1]}
                    self.assertEqual(len(q3_by_cid), 7)
                    self.assertEqual(q3_by_cid[47]["最新距开球h"], 0.7)
                    self.assertEqual(q3_by_cid[47]["delta_w_late"], 0.19)
                    self.assertEqual((q3_by_cid[47]["同盘高水主水"], q3_by_cid[47]["同盘高水客水"]), (.75, 1.11))
                    self.assertEqual((q3_by_cid[47]["谷点主水"], q3_by_cid[47]["谷点客水"]), (.98, .91))
                    self.assertEqual((q3_by_cid[3]["前盘口主水"], q3_by_cid[3]["前盘口客水"]), (.90, .96))
                    self.assertEqual(q3_by_cid[47]["rebound_status"], "same_line_trough_found")
                    self.assertEqual(q3_by_cid[3]["rebound_status"], "cross_line_no_prior_trough")
                    self.assertEqual(q3_by_cid[48]["当前阶段变盘次数"], 0)
                    # Q4 CID 47: 最新距开球h = 0.7h, delta_over_late = +0.03
                    q4_by_cid = {r[0]: dict(zip(cur_results[3][0], r)) for r in cur_results[3][1]}
                    self.assertEqual(len(q4_by_cid), 7)
                    self.assertEqual(q4_by_cid[47]["最新距开球h"], 0.7)
                    self.assertEqual(q4_by_cid[47]["delta_over_late"], 0.03)
                    self.assertEqual(q4_by_cid[47]["谷点小球"], .88)
                    self.assertEqual(q4_by_cid[47]["前盘口小球"], 1.10)
                    # Q7 M4 compaction active for CID 177 (>34 moves reduced to keyframes!)
                    q7_177 = [r for r in cur_results[6][1] if r[0] == 177]
                    self.assertGreater(len(q7_177), 5)
                    self.assertLess(len(q7_177), 34)
                else:
                    # Keep the last pre-kickoff quote and exclude in-play records in all markets.
                    self.assertEqual(next(r for r in cur_results[1][1] if r[1] == 177)[7:10], (3.25, 3.12, 2.45))
                    for idx, col in ((2, 19), (3, 17), (4, 3), (5, 3), (6, 3)):
                        times = [r[col] for r in cur_results[idx][1] if r[col]]
                        self.assertTrue(times, f"Q{idx + 1} dropped all pre-kickoff rows")
                        self.assertLess(max(times), "2026-11-15 22:00")
                    self.assertEqual(next(r for r in cur_results[2][1] if r[0] == 47)[21:23], (0.81, 1.10))

                if len(old_blocks) == 7:
                    for idx, old_sql in enumerate(old_blocks):
                        if idx not in (0, 1, 6):
                            continue  # Q2-Q6 now carry the new snapshot contract.
                        # The reference path for both delivery times is the pre-match filter.
                        oq = old_sql.replace("{evidence_cutoff_at}", cutoff).replace("{analysis_phase}", "prematch")
                        ocur = conn.execute(oq)
                        ocols = [d[0] for d in ocur.description]
                        orows = ocur.fetchall()
                        ccols, crows = cur_results[idx]
                        if idx == 1:
                            keep = [i for i, name in enumerate(ocols) if name not in
                                    ('非体彩近3h主胜方向', '非体彩近3h客胜方向')]
                            crows = [tuple(r[ccols.index(ocols[i])] for i in keep) for r in crows]
                            orows = [tuple(r[i] for i in keep) for r in orows]
                            ccols = ocols = [ocols[i] for i in keep]
                        if idx == 0 and "伤停状态分组" in ccols and "伤停状态分组" not in ocols:
                            drop_i = ccols.index("伤停状态分组")
                            ccols = [c for i, c in enumerate(ccols) if i != drop_i]
                            crows = [tuple(v for i, v in enumerate(r) if i != drop_i) for r in crows]
                        self.assertEqual(ccols, ocols, f"Q{idx + 1} ({phase}) cols != HEAD")
                        self.assertEqual(crows, orows, f"Q{idx + 1} ({phase}) rows != HEAD")

            # Edge cases for CID 2 t_liq: (a) already liquid at r0=1, (b) never reaches >=95% return
            q2_pre = blocks[1].replace("{evidence_cutoff_at}", "2026-11-15T21:21:00+08:00").replace("{analysis_phase}", "prematch")
            conn.execute("DELETE FROM 欧指变盘 WHERE 机构编号=2")
            conn.executemany(
                "INSERT INTO 欧指变盘 VALUES (?,?,?,?,?,?,?)",
                [
                    (2, "必发", "1x2d.js", "2026-11-14 18:00:00", 2.85, 3.30, 2.80),
                    (2, "必发", "1x2d.js", "2026-11-15 21:00:00", 3.45, 3.30, 2.42),
                ],
            )
            cur_liq0 = conn.execute(q2_pre)
            cols_liq0 = [d[0] for d in cur_liq0.description]
            r2_liq0 = {r[1]: dict(zip(cols_liq0, r)) for r in cur_liq0.fetchall()}[2]
            self.assertEqual(r2_liq0["有效初盘t_liq"], r2_liq0["初盘t0"])

            conn.execute("DELETE FROM 欧指变盘 WHERE 机构编号=2")
            conn.executemany(
                "INSERT INTO 欧指变盘 VALUES (?,?,?,?,?,?,?)",
                [
                    (2, "必发", "1x2d.js", "2026-11-14 18:00:00", 2.06, 3.95, 3.10),
                    (2, "必发", "1x2d.js", "2026-11-15 21:00:00", 2.10, 3.80, 3.10),
                ],
            )
            cur_none = conn.execute(q2_pre)
            cols_none = [d[0] for d in cur_none.description]
            rows_none = cur_none.fetchall()
            self.assertEqual(len(rows_none), 6)
            self.assertIsNone({r[1]: dict(zip(cols_none, r)) for r in rows_none}[2]["有效初盘t_liq"])

            # (c) trailing duplicate r0=rc snapshot row when first-liquid is the final distinct price -> NULL (no false Δp_BF=0)
            conn.execute("DELETE FROM 欧指变盘 WHERE 机构编号=2")
            conn.executemany(
                "INSERT INTO 欧指变盘 VALUES (?,?,?,?,?,?,?)",
                [
                    (2, "必发", "1x2d.js", "2026-11-14 18:00:00", 2.06, 3.95, 3.10),
                    (2, "必发", "1x2d.js", "2026-11-15 19:30:00", 2.00, 3.90, 4.00),
                    (2, "必发", "1x2d.js", "2026-11-15 21:00:00", 2.00, 3.90, 4.00),
                ],
            )
            cur_dup = conn.execute(q2_pre)
            cols_dup = [d[0] for d in cur_dup.description]
            self.assertIsNone({r[1]: dict(zip(cols_dup, r)) for r in cur_dup.fetchall()}[2]["有效初盘t_liq"])
        finally:
            conn.close()


class TestSportteryGoalLineContractAndOverlapFix(unittest.TestCase):
    def test_multi_goal_sporttery_constantinou_overlap_math(self) -> None:
        # [-2] 让负 wins when home wins by 1, draws, or away wins -> all 3 1X2 outcomes can overlap (None)
        self.assertEqual(_PACK._parse_ah_for_consistency("[-2] 让负", "国际米兰", "热那亚"), (True, None))
        # [+2] 让胜 wins when home wins, draws, or away wins by 1 -> all 3 1X2 outcomes can overlap (None)
        self.assertEqual(_PACK._parse_ah_for_consistency("[+2] 让胜", "弱队", "强队"), (True, None))
        # [-1] / [+1] strict overlaps remain intact
        self.assertEqual(_PACK._parse_ah_for_consistency("[-1] 让负", "主队", "客队"), (True, frozenset({"负", "平"})))
        self.assertEqual(_PACK._parse_ah_for_consistency("[+1] 让胜", "主队", "客队"), (True, frozenset({"胜", "平"})))
        self.assertEqual(_PACK._parse_ah_for_consistency("[-2] 让平", "主队", "客队"), (True, frozenset({"胜"})))
        self.assertEqual(_PACK._parse_ah_for_consistency("[+2] 让平", "主队", "客队"), (True, frozenset({"负"})))

    def test_pack_payload_enforces_sporttery_goal_line_parity_and_allows_fallback(self) -> None:
        # 1. Valid [-2] 让负 with 1X2=胜/平 (1-goal win scenario) passes!
        p_ok = _make_valid_payload()
        p_ok["meta"]["sporttery_goal_line"] = "-2"
        p_ok["picks"]["1x2_primary"] = "胜"
        p_ok["picks"]["1x2_secondary"] = "平"
        p_ok["picks"]["ah"] = "[-2] 让负"
        _attach_arbiter(p_ok, "HDA")
        receipt, yaml_text, _, errs = _PACK.pack_payload(p_ok, repo_root=_REPO_ROOT)
        self.assertEqual(errs, [], f"Expected clean pass for [-2] 让负 + 胜/平, got: {errs}")
        self.assertIsNotNone(receipt)
        self.assertEqual(receipt["eight_col_base"]["col4_ah"], "[-2] 让负")
        self.assertEqual(receipt["eight_col_base"]["col5_goals"], "1球 / 2球")
        assert yaml_text is not None
        self.assertIn("sporttery_goal_line: '-2'", yaml_text)

        # 2. Mismatched integer line (-1 vs official -2) is blocked deterministically!
        p_mis = _make_valid_payload()
        p_mis["meta"]["sporttery_goal_line"] = "-2"
        p_mis["picks"]["1x2_primary"] = "胜"
        p_mis["picks"]["1x2_secondary"] = "平"
        p_mis["picks"]["ah"] = "[-1] 让胜"
        _, _, _, errs_mis = _PACK.pack_payload(p_mis, repo_root=_REPO_ROOT)
        self.assertIn("SPORTTERY_GOAL_LINE_MISMATCH", {e["code"] for e in errs_mis})

        # 3. Asian Handicap format when official goalLine is present is blocked!
        p_ah = _make_valid_payload()
        p_ah["meta"]["sporttery_goal_line"] = "-2"
        p_ah["picks"]["1x2_primary"] = "胜"
        p_ah["picks"]["1x2_secondary"] = "平"
        p_ah["picks"]["ah"] = "拉脱维亚 -1.75"
        _, _, _, errs_ah = _PACK.pack_payload(p_ah, repo_root=_REPO_ROOT)
        self.assertIn("SPORTTERY_AH_FORMAT_REQUIRED", {e["code"] for e in errs_ah})

        # 4. Legal empty state [未开盘] / [待同步] allows outer AH fallback cleanly
        for empty_state in ("[未开盘]", "[待同步]"):
            p_fb = _make_valid_payload()
            p_fb["meta"]["sporttery_goal_line"] = empty_state
            p_fb["picks"]["1x2_primary"] = "平"
            p_fb["picks"]["1x2_secondary"] = "负"
            p_fb["picks"]["ah"] = "拉脱维亚 +0.25"
            _, _, _, errs_fb = _PACK.pack_payload(p_fb, repo_root=_REPO_ROOT)
            self.assertEqual(errs_fb, [], f"Expected AH fallback allowed on {empty_state}, got: {errs_fb}")

        # 5. Omitted or blank meta.sporttery_goal_line must NOT silently accept outer AH ('客 +0.5')
        for missing_val in (None, ""):
            p_miss_gl = _make_valid_payload()
            if missing_val is None:
                p_miss_gl["meta"].pop("sporttery_goal_line", None)
            else:
                p_miss_gl["meta"]["sporttery_goal_line"] = missing_val
            p_miss_gl["picks"]["1x2_primary"] = "胜"
            p_miss_gl["picks"]["1x2_secondary"] = "负"
            p_miss_gl["picks"]["ah"] = "客 +0.5"
            _, _, _, errs_miss_gl = _PACK.pack_payload(p_miss_gl, repo_root=_REPO_ROOT)
            self.assertIn("SPORTTERY_AH_FORMAT_REQUIRED", {e["code"] for e in errs_miss_gl})

    def test_pack_payload_validates_sporttery_total_goals(self) -> None:
        # 1. Valid adjacent formats normalize cleanly (including 6球 / 7+球)
        for raw, expected in (("1-2球", "1球 / 2球"), ("2球 / 3球", "2球 / 3球"), ("6/7+球", "6球 / 7+球")):
            p = _make_valid_payload()
            p["picks"]["total_goals"] = raw
            receipt, yaml_text, _, errs = _PACK.pack_payload(p, repo_root=_REPO_ROOT)
            self.assertEqual(errs, [], f"Expected {raw!r} to pass, got: {errs}")
            assert receipt is not None and yaml_text is not None
            self.assertEqual(receipt["eight_col_base"]["col5_goals"], expected)
            self.assertEqual(receipt["final_answer"]["verdict"]["total_goals"], expected)
            self.assertIn(f"total_goals: {expected}", yaml_text)

        # 2. Missing total_goals is blocked
        p_miss = _make_valid_payload()
        del p_miss["picks"]["total_goals"]
        _, _, _, errs_miss = _PACK.pack_payload(p_miss, repo_root=_REPO_ROOT)
        self.assertIn(("picks.total_goals", "MISSING_REQUIRED"), {(e["field"], e["code"]) for e in errs_miss})

        # 3. Non-adjacent or single-bucket picks are blocked
        for bad in ("1球 / 3球", "2球", "2球 / 2球", "7+球 / 8球"):
            p_bad = _make_valid_payload()
            p_bad["picks"]["total_goals"] = bad
            _, _, _, errs_bad = _PACK.pack_payload(p_bad, repo_root=_REPO_ROOT)
            self.assertIn("INVALID_TOTAL_GOALS_PICK", {e["code"] for e in errs_bad}, f"Expected reject for {bad!r}")

        # 4. Pure mathematical support-set gate (T >= |D|): [-2] 让胜 requires T >= 3
        p_imp = _make_valid_payload()
        p_imp["meta"]["sporttery_goal_line"] = "-2"
        p_imp["picks"]["1x2_primary"] = "胜"
        p_imp["picks"]["1x2_secondary"] = "平"
        p_imp["picks"]["ah"] = "[-2] 让胜"
        p_imp["picks"]["total_goals"] = "1球 / 2球"
        _attach_arbiter(p_imp, "HDA")
        _, _, _, errs_imp = _PACK.pack_payload(p_imp, repo_root=_REPO_ROOT)
        self.assertIn("TOTAL_GOALS_AH_IMPOSSIBLE", {e["code"] for e in errs_imp})

        p_imp["picks"]["total_goals"] = "2球 / 3球"
        _, _, _, errs_ok3 = _PACK.pack_payload(p_imp, repo_root=_REPO_ROOT)
        self.assertEqual(errs_ok3, [], f"Expected [-2] 让胜 + 2球/3球 (3:0) to pass, got: {errs_ok3}")

        # 5. Optional decision.tri_goals pass-through & validation
        p_tg = _make_valid_payload()
        p_tg["decision"]["tri_goals"] = {
            "market_baseline_prob": 0.4425,
            "unconditional_top1": "2球 / 3球",
            "conditional_top1": "1球 / 2球",
            "implied_total": 2.41,
            "fit_rmse": 0.00812,
            "shifted_by_ah": True,
        }
        rcpt_tg, yaml_tg, _, errs_tg = _PACK.pack_payload(p_tg, repo_root=_REPO_ROOT)
        self.assertEqual(errs_tg, [], f"Expected valid decision.tri_goals to pass, got: {errs_tg}")
        assert rcpt_tg is not None and yaml_tg is not None
        parsed_tg = yaml.safe_load(yaml_tg)
        self.assertAlmostEqual(
            parsed_tg["announce"]["memory_summary"]["decision"]["tri_goals"]["market_baseline_prob"],
            0.4425,
            places=4,
        )
        p_tg_bad = _make_valid_payload()
        p_tg_bad["decision"]["tri_goals"] = {"market_baseline_prob": 1.2}
        _, _, _, errs_tg_bad = _PACK.pack_payload(p_tg_bad, repo_root=_REPO_ROOT)
        self.assertIn("INVALID_TRI_GOALS_BASELINE", {e["code"] for e in errs_tg_bad})


class TestGate6bPlaybookPreconditionsAndU8Contract(unittest.TestCase):
    def test_precondition_channel0_draw_lock_blocks_high_ou_and_missing_features_passes_valid_and_ch1b_ch2(self) -> None:
        # AE7a-1: 001-like synthetic fixture (O/U=2.5@0.95 under Channel 0 draw lock) -> blocked via CLI & API
        p_bad = _make_valid_payload()
        p_bad["wiki_scan"]["conflict_reason"] = "触发 draw-compression-lock 通道 0 满锁平共振翻盘"
        p_bad["market_vector"]["tri_market_features"]["ou_line"] = 2.5
        p_bad["market_vector"]["tri_market_features"]["ou_under_water"] = 0.95
        _, _, _, errs_bad = _PACK.pack_payload(p_bad, repo_root=_REPO_ROOT)
        self.assertIn("PLAYBOOK_PRECONDITION_VIOLATION", {e["code"] for e in errs_bad})

        # Verify CLI non-zero exit with structured JSON error
        with tempfile.TemporaryDirectory() as td:
            out_card = pathlib.Path(td) / "2981563.yaml"
            out_card.write_text(json.dumps(p_bad, ensure_ascii=False), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(_PACK_PATH), "--pack-inplace", str(out_card), "--repo-root", str(_REPO_ROOT)],
                capture_output=True, text=True, encoding="utf-8", check=False, timeout=15,
            )
            self.assertNotEqual(proc.returncode, 0)
            out_json = json.loads(proc.stdout.strip())
            self.assertIn("PLAYBOOK_PRECONDITION_VIOLATION", {e["code"] for e in out_json["errors"]})

        # AE7a-2: Omitting tri_market_features cannot bypass Gate 6b
        p_omit = _make_valid_payload()
        del p_omit["market_vector"]["tri_market_features"]
        _, _, _, errs_omit = _PACK.pack_payload(p_omit, repo_root=_REPO_ROOT)
        self.assertIn("PLAYBOOK_PRECONDITION_VIOLATION", {e["code"] for e in errs_omit})

        # AE7a-3: O/U=2.5@0.83 passes cleanly
        p_ok_25 = _make_valid_payload()
        p_ok_25["wiki_scan"]["conflict_reason"] = "触发 draw-compression-lock 通道 0 满锁平共振"
        p_ok_25["market_vector"]["tri_market_features"]["ou_line"] = 2.5
        p_ok_25["market_vector"]["tri_market_features"]["ou_under_water"] = 0.83
        _attach_arbiter(p_ok_25)
        rcpt_25, _, _, errs_25 = _PACK.pack_payload(p_ok_25, repo_root=_REPO_ROOT)
        self.assertEqual(errs_25, [])
        self.assertIsNotNone(rcpt_25)

        # AE7a-4: Valid non-low-O/U Channel 1B (ah_fav_low_water_count == 0) passes; ah_fav_low_water_count == 2 blocked
        p_ch1b = _make_valid_payload()
        p_ch1b["wiki_scan"]["conflict_reason"] = "触发 draw-compression-lock 通道 1B 半球临界失守去热自洽"
        p_ch1b["market_vector"]["tri_market_features"]["ou_line"] = 2.5
        p_ch1b["market_vector"]["tri_market_features"]["ou_under_water"] = 0.95
        p_ch1b["market_vector"]["tri_market_features"]["ah_fav_low_water_count"] = 0
        _attach_arbiter(p_ch1b)
        rcpt_1b, _, _, errs_1b = _PACK.pack_payload(p_ch1b, repo_root=_REPO_ROOT)
        self.assertEqual(errs_1b, [])
        self.assertIsNotNone(rcpt_1b)

        p_ch1b_bad = _make_valid_payload()
        p_ch1b_bad["wiki_scan"]["conflict_reason"] = "触发 draw-compression-lock 通道 1B"
        p_ch1b_bad["market_vector"]["tri_market_features"]["ou_line"] = 2.5
        p_ch1b_bad["market_vector"]["tri_market_features"]["ou_under_water"] = 0.95
        p_ch1b_bad["market_vector"]["tri_market_features"]["ah_fav_low_water_count"] = 2
        _, _, _, errs_1b_bad = _PACK.pack_payload(p_ch1b_bad, repo_root=_REPO_ROOT)
        self.assertIn("PLAYBOOK_PRECONDITION_VIOLATION", {e["code"] for e in errs_1b_bad})

        # AE7a-5: Valid Channel 2 with high-water abandonment passes
        p_ch2 = _make_valid_payload()
        p_ch2["wiki_scan"]["conflict_reason"] = "触发 draw-compression-lock 通道 2 满水弃守锁平"
        p_ch2["market_vector"]["tri_market_features"]["ou_line"] = 2.75
        p_ch2["market_vector"]["tri_market_features"]["ou_under_water"] = 0.95
        p_ch2["market_vector"]["tri_market_features"]["ah_fav_low_water_count"] = 0
        p_ch2["market_vector"]["tri_market_features"]["ah_fair_water_gap"] = 0.08
        p_ch2["market_vector"]["tri_market_features"]["delta_p_fav_full"] = -0.025
        _attach_arbiter(p_ch2)
        rcpt_2, _, _, errs_2 = _PACK.pack_payload(p_ch2, repo_root=_REPO_ROOT)
        self.assertEqual(errs_2, [])
        self.assertIsNotNone(rcpt_2)

    def test_favorite_drop_needs_verified_authority_not_feedback_flags(self) -> None:
        def _make_003_payload() -> dict:
            p = _make_valid_payload()
            # 40.2% away favorite excluded from 1x2_primary="胜" / 1x2_secondary="平"
            p["decision"]["probabilities"] = {"home": 0.300, "draw": 0.298, "away": 0.402, "source": "pinnacle_177"}
            p["picks"]["1x2_primary"] = "胜"
            p["picks"]["1x2_secondary"] = "平"
            p["picks"]["ah"] = "拉脱维亚 +0.25"
            del p["decision"]["primary_arbiter"]
            return p

        # AE7b-1: Missing tri_market_features -> blocked
        p_no_tri = _make_003_payload()
        del p_no_tri["market_vector"]["tri_market_features"]
        _, _, _, errs_no_tri = _PACK.pack_payload(p_no_tri, repo_root=_REPO_ROOT)
        self.assertIn("FAVORITE_DROPPED_WITHOUT_UNBIND_PROOF", {e["code"] for e in errs_no_tri})

        # AE7b-2: Has tri_market_features but no abandonment & no unbind path -> blocked
        p_no_proof = _make_003_payload()
        p_no_proof["market_vector"]["tri_market_features"]["ah_fav_low_water_count"] = 3
        p_no_proof["market_vector"]["tri_market_features"]["delta_p_fav_full"] = 0.015
        p_no_proof["market_vector"]["tri_market_features"]["delta_p_fav_3h"] = 0.005
        p_no_proof["wiki_scan"]["primary_feedback_applied"] = "none"
        _, _, _, errs_np = _PACK.pack_payload(p_no_proof, repo_root=_REPO_ROOT)
        self.assertIn("FAVORITE_DROPPED_WITHOUT_UNBIND_PROOF", {e["code"] for e in errs_np})

        # AE7b-3: Unverified physical claim, without a production receipt -> blocked
        p_no_pfa = _make_003_payload()
        p_no_pfa["market_vector"]["tri_market_features"]["ah_fav_low_water_count"] = 0
        p_no_pfa["market_vector"]["tri_market_features"]["delta_p_fav_full"] = -0.025
        _, _, _, errs_no_pfa = _PACK.pack_payload(p_no_pfa, repo_root=_REPO_ROOT)
        self.assertIn("FAVORITE_DROPPED_WITHOUT_UNBIND_PROOF", {e["code"] for e in errs_no_pfa})

        # AE7b-4: Verified physical abandonment passes without a feedback label
        p_phys_ok = _make_003_payload()
        p_phys_ok["market_vector"]["tri_market_features"]["ah_fav_low_water_count"] = 0
        p_phys_ok["market_vector"]["tri_market_features"]["delta_p_fav_full"] = -0.025
        _attach_arbiter(p_phys_ok, "HDA")
        rcpt_phys, _, _, errs_phys = _PACK.pack_payload(p_phys_ok, repo_root=_REPO_ROOT)
        self.assertEqual(errs_phys, [])
        self.assertIsNotNone(rcpt_phys)

        # AE7b-5: Two booleans and a feedback label cannot grant quantitative authority
        p_dual_ok = _make_003_payload()
        p_dual_ok["market_vector"]["tri_market_features"]["ah_fav_low_water_count"] = 2
        p_dual_ok["market_vector"]["tri_market_features"]["delta_p_fav_full"] = 0.01
        p_dual_ok["market_vector"]["tri_market_features"]["delta_p_fav_3h"] = 0.005
        p_dual_ok["decision"]["conformal"]["va_primary_feedback_eligible"] = True
        p_dual_ok["decision"]["conformal"]["residual_feedback_eligible"] = True
        p_dual_ok["wiki_scan"]["primary_feedback_applied"] = "reversed_to_va_bayesian"
        rcpt_dual, _, _, errs_dual = _PACK.pack_payload(p_dual_ok, repo_root=_REPO_ROOT)
        self.assertIsNone(rcpt_dual)
        self.assertIn("FAVORITE_DROPPED_WITHOUT_UNBIND_PROOF", {e["code"] for e in errs_dual})

    def test_precondition_drift_alert_override_forbidden(self) -> None:
        # AE7c-1: DRIFT_ALERT playbook holding role='primary' (full path or slug) -> blocked
        for drift_id in ("playbooks/draw-compression-lock.md", "draw-compression-lock"):
            p = _make_valid_payload()
            p["wiki_scan"]["drift_alert_ids"] = [drift_id]
            _, _, _, errs = _PACK.pack_payload(p, repo_root=_REPO_ROOT)
            self.assertIn("DRIFT_ALERT_OVERRIDE_FORBIDDEN", {e["code"] for e in errs}, f"failed for {drift_id}")

        # AE7c-2: DRIFT_ALERT residual playbook winning conflict_winner over healthy primary -> blocked
        p_cw = _make_valid_payload()
        p_cw["wiki_scan"]["drift_alert_ids"] = ["playbooks/head-fake.md"]
        p_cw["wiki_scan"]["conflict_winner"] = "residual"
        _, _, _, errs_cw = _PACK.pack_payload(p_cw, repo_root=_REPO_ROOT)
        self.assertIn("DRIFT_ALERT_OVERRIDE_FORBIDDEN", {e["code"] for e in errs_cw})

        p_cw2 = _make_valid_payload()
        p_cw2["wiki_scan"]["drift_alert_ids"] = ["playbooks/head-fake.md"]
        p_cw2["wiki_scan"]["conflict_winner"] = "head-fake"
        _, _, _, errs_cw2 = _PACK.pack_payload(p_cw2, repo_root=_REPO_ROOT)
        self.assertIn("DRIFT_ALERT_OVERRIDE_FORBIDDEN", {e["code"] for e in errs_cw2})

        # AE7c-3: DRIFT_ALERT playbook kept strictly as non-winning residual while healthy primary wins -> passes
        p_ok = _make_valid_payload()
        p_ok["wiki_scan"]["drift_alert_ids"] = ["playbooks/head-fake.md"]
        p_ok["wiki_scan"]["conflict_winner"] = "primary"
        rcpt_ok, yaml_ok, _, errs_ok = _PACK.pack_payload(p_ok, repo_root=_REPO_ROOT)
        self.assertEqual(errs_ok, [])
        self.assertIsNotNone(rcpt_ok)
        doc_ok = yaml.safe_load(yaml_ok or "")
        self.assertEqual(doc_ok["announce"]["memory_summary"]["wiki_scan"]["drift_alert_ids"], ["playbooks/head-fake.md"])

        # AE7c-4: When ZERO healthy playbooks exist, soft-downweighted DRIFT_ALERT primary passes without starvation
        p_soft = _make_valid_payload()
        p_soft["wiki_hits"] = [h for h in p_soft["wiki_hits"] if h["role"] == "primary"]
        p_soft["wiki_scan"]["drift_alert_ids"] = ["playbooks/draw-compression-lock.md"]
        p_soft["wiki_scan"]["conflict_winner"] = "primary"
        rcpt_soft, yaml_soft, _, errs_soft = _PACK.pack_payload(p_soft, repo_root=_REPO_ROOT)
        self.assertEqual(errs_soft, [])
        self.assertIsNotNone(rcpt_soft)
        doc_soft = yaml.safe_load(yaml_soft or "")
        self.assertEqual(doc_soft["announce"]["memory_summary"]["wiki_scan"]["drift_alert_ids"], ["playbooks/draw-compression-lock.md"])

    def test_precondition_gate6_advisory_lookup_and_gate7_va_residual_consistency(self) -> None:
        # 1. matched=2 + advisory_lookup + valid context_bucket passes
        p_adv = _make_valid_payload()
        p_adv["wiki_scan"] = {
            "table": "index.md#三",
            "rows": 9,
            "matched": 2,
            "conflict_winner": "primary",
            "conflict_reason": "满锁平共振",
            "context_bucket": "national_team:even_shallow",
            "exploration_mode": "advisory_lookup",
            "primary_feedback_applied": "reinforced",
            "drift_alert_ids": [],
        }
        rcpt_adv, yaml_adv, _, errs_adv = _PACK.pack_payload(p_adv, repo_root=_REPO_ROOT)
        self.assertEqual(errs_adv, [])
        self.assertIsNotNone(rcpt_adv)
        doc_adv = yaml.safe_load(yaml_adv or "")
        self.assertEqual(doc_adv["announce"]["memory_summary"]["wiki_scan"]["exploration_mode"], "advisory_lookup")
        self.assertEqual(doc_adv["announce"]["memory_summary"]["wiki_scan"]["primary_feedback_applied"], "reinforced")

        # 2. matched=2 + advisory_lookup missing context_bucket -> blocked
        p_adv_bad_cb = _make_valid_payload()
        p_adv_bad_cb["wiki_scan"] = {
            "table": "index.md#三",
            "rows": 9,
            "matched": 2,
            "conflict_winner": "primary",
            "conflict_reason": "满锁平共振",
            "exploration_mode": "advisory_lookup",
        }
        _, _, _, errs_bad_cb = _PACK.pack_payload(p_adv_bad_cb, repo_root=_REPO_ROOT)
        self.assertIn("INVALID_CONTEXT_BUCKET", {e["code"] for e in errs_bad_cb})

        # 3. matched>=3 rejects advisory_lookup (VALID_BANDIT_MODES strictly unchanged!)
        self.assertEqual(_PACK.VALID_BANDIT_MODES, frozenset({"bayes_ucb", "contextual_ts"}))
        p_m4_adv = _make_valid_payload()
        p_m4_adv["wiki_scan"]["exploration_mode"] = "advisory_lookup"
        _, _, _, errs_m4 = _PACK.pack_payload(p_m4_adv, repo_root=_REPO_ROOT)
        self.assertIn("MISSING_BANDIT_FIELD", {e["code"] for e in errs_m4})

        # 4. Gate 7 VA & residual fields valid roundtrip + mirror va_top1_reversal to comprehensive_assessment
        p_g7 = _make_valid_payload()
        p_g7["decision"]["conformal"].update({
            "va_calibrated_probs": [0.28, 0.39, 0.33],
            "va_top1_class": "D",
            "va_top1_reversal": True,  # raw argmax is 'A' (0.393465), so 'D' != 'A' -> True!
            "va_primary_feedback_eligible": True,
            "residual_probs": [0.29, 0.37, 0.34],
            "residual_top1_class": "D",
            "residual_feedback_eligible": True,
            "residual_health_state": "CONVERGED_HEALTHY",
        })
        rcpt_g7, yaml_g7, _, errs_g7 = _PACK.pack_payload(p_g7, repo_root=_REPO_ROOT)
        self.assertEqual(errs_g7, [])
        self.assertIsNotNone(rcpt_g7)
        doc_g7 = yaml.safe_load(yaml_g7 or "")
        self.assertIs(doc_g7["announce"]["comprehensive_assessment"]["va_top1_reversal"], True)
        conf_g7 = doc_g7["announce"]["memory_summary"]["decision"]["conformal"]
        self.assertEqual(conf_g7["va_calibrated_probs"], [0.28, 0.39, 0.33])
        self.assertEqual(conf_g7["va_top1_class"], "D")
        self.assertIs(conf_g7["va_top1_reversal"], True)
        self.assertIs(conf_g7["va_primary_feedback_eligible"], True)
        self.assertEqual(conf_g7["residual_probs"], [0.29, 0.37, 0.34])
        self.assertEqual(conf_g7["residual_top1_class"], "D")
        self.assertIs(conf_g7["residual_feedback_eligible"], True)
        self.assertEqual(conf_g7["residual_health_state"], "CONVERGED_HEALTHY")

        # 5. Gate 7 negative checks: va_top1_reversal mismatch & bad probability sums
        p_g7_bad = _make_valid_payload()
        p_g7_bad["decision"]["conformal"].update({
            "va_calibrated_probs": [0.4, 0.4, 0.4],
            "va_top1_class": "D",
            "va_top1_reversal": False,  # conflicts with D != A
            "residual_probs": [0.2, 0.2, 0.2],
        })
        p_g7_bad["wiki_scan"]["primary_feedback_applied"] = "bogus_enum"
        _, _, _, errs_g7_bad = _PACK.pack_payload(p_g7_bad, repo_root=_REPO_ROOT)
        codes_g7_bad = {e["code"] for e in errs_g7_bad}
        self.assertTrue({
            "INVALID_VA_CALIBRATED_PROBS",
            "VA_TOP1_REVERSAL_MISMATCH",
            "INVALID_RESIDUAL_PROBS",
            "INVALID_PRIMARY_FEEDBACK_APPLIED",
        } <= codes_g7_bad, codes_g7_bad)

    def test_primary_vs_ah_mutex_emits_explicit_flag_and_advisory_warning(self) -> None:
        # 1. Exact 003-style conflict: 1x2_primary="胜" is mutually exclusive with [-1] 让负 (only 平/负),
        #    even though 1x2_secondary="平" prevents hard CONSTANTINOU_DUAL_MARKET_SPLIT.
        p_split = _make_valid_payload()
        p_split["picks"]["1x2_primary"] = "胜"
        p_split["picks"]["1x2_secondary"] = "平"
        p_split["picks"]["ah"] = "[-1] 让负"
        p_split["picks"]["total_goals"] = "2球 / 3球"
        p_split["decision"]["probabilities"] = {"home": 0.4712, "draw": 0.2856, "away": 0.2432, "source": "pinnacle_177"}
        p_split["market_vector"]["tri_market_features"].update(ah_fav_low_water_count=3, ou_line=2.5, ou_under_water=0.90)
        _attach_arbiter(p_split, order="HDA")
        rcpt_split, yaml_split, _, errs_split = _PACK.pack_payload(p_split, repo_root=_REPO_ROOT)
        self.assertEqual(errs_split, [])
        self.assertIsNotNone(rcpt_split)
        assert rcpt_split is not None
        self.assertIs(rcpt_split["primary_vs_ah_aligned"], False)
        self.assertTrue(any("PRIMARY_VS_AH_MUTEX" in w for w in rcpt_split["advisory_warnings"]), rcpt_split["advisory_warnings"])
        doc_split = yaml.safe_load(yaml_split or "")
        self.assertIs(doc_split["announce"]["comprehensive_assessment"]["primary_vs_ah_aligned"], False)

        # 2. Aligned control: 1x2_primary="平" + [-1] 让负 -> aligned=True, no PRIMARY_VS_AH_MUTEX warning
        p_ok = _make_valid_payload()
        p_ok["picks"]["1x2_primary"] = "平"
        p_ok["picks"]["1x2_secondary"] = "负"
        p_ok["picks"]["ah"] = "[-1] 让负"
        _attach_arbiter(p_ok, order="DAH")
        rcpt_ok, yaml_ok, _, errs_ok = _PACK.pack_payload(p_ok, repo_root=_REPO_ROOT)
        self.assertEqual(errs_ok, [])
        self.assertIsNotNone(rcpt_ok)
        assert rcpt_ok is not None
        self.assertIs(rcpt_ok["primary_vs_ah_aligned"], True)
        self.assertFalse(any("PRIMARY_VS_AH_MUTEX" in w for w in rcpt_ok["advisory_warnings"]), rcpt_ok["advisory_warnings"])
        doc_ok = yaml.safe_load(yaml_ok or "")
        self.assertIs(doc_ok["announce"]["comprehensive_assessment"]["primary_vs_ah_aligned"], True)

        # 3. Any-overlap AH (req_1x2 is None, e.g. [-2] 让负) stays aligned=True
        p_any = _make_valid_payload()
        p_any["picks"]["1x2_primary"] = "胜"
        p_any["picks"]["1x2_secondary"] = "平"
        p_any["picks"]["ah"] = "[-2] 让负"
        p_any["decision"]["probabilities"] = {"home": 0.4712, "draw": 0.2856, "away": 0.2432, "source": "pinnacle_177"}
        p_any["market_vector"]["tri_market_features"].update(ah_fav_low_water_count=3, ou_line=2.5, ou_under_water=0.90)
        _attach_arbiter(p_any, order="HDA")
        rcpt_any, _, _, errs_any = _PACK.pack_payload(p_any, repo_root=_REPO_ROOT)
        self.assertEqual(errs_any, [])
        self.assertIsNotNone(rcpt_any)
        assert rcpt_any is not None
        self.assertIs(rcpt_any["primary_vs_ah_aligned"], True)

    def test_alt_flip_explicit_counterproof_gate_and_visibility(self) -> None:
        def _build_d_qualified_payload(order: str = "HDA", key_decision: str = "") -> dict:
            p = _make_valid_payload()
            p["picks"]["1x2_primary"] = arbiter.CN[order[0]]
            p["picks"]["1x2_secondary"] = arbiter.CN[order[1]]
            p["picks"]["ah"] = "[-1] 让负"
            p["picks"]["total_goals"] = "2球 / 3球"
            p["decision"]["probabilities"] = {"home": 0.4712, "draw": 0.2856, "away": 0.2432, "source": "pinnacle_177"}
            p["market_vector"]["tri_market_features"]["ah_fav_low_water_count"] = 3
            p["market_vector"]["tri_market_features"]["ou_line"] = 2.5
            p["market_vector"]["tri_market_features"]["ou_under_water"] = 0.90
            p["wiki_scan"]["conflict_reason"] = "reverse-inducement 提示平局风险"
            p["wiki_hits"] = [{
                **p["wiki_hits"][0],
                "page": "playbooks/reverse-inducement.md",
                "trigger": "欧亚背离诱导",
                "effect": "提示平局候选",
            }, p["wiki_hits"][1]]
            p["mechanism"]["contract_card"]["key_decision"] = key_decision
            args = _arbiter_arguments(p, order=order)
            args["evidence"]["abandonment_refs"] = []
            args["playbooks"] = [{
                "entity_id": "playbooks/reverse-inducement.md",
                "version": "1",
                "as_of": p["meta"]["odds_cutoff"],
                "evidence_ref": args["evidence"]["sources"]["ah"]["ref"],
                "not_check": "ok",
                "direction": "D",
                "applicable": True,
                "falsified": False,
                "context_bucket": "national_team:even_shallow",
            }]
            candidates = {
                "bma_playbooks": {
                    "available": False,
                    "reason": "NO_PUBLICATION",
                    "diagnostics": [{
                        "entity_id": "playbooks/reverse-inducement.md",
                        "direction": "D",
                        "evidence_ref": args["evidence"]["sources"]["ah"]["ref"],
                        "reason": "HEALTHY",
                        "weight": 0.5,
                        "log_odds_delta": 0.59,
                    }],
                },
            }
            res = arbiter.decide(args, candidates, {"weights": {}, "reason": "NO_PUBLICATION"}, purpose="production")
            assert res["status"] == "verified", res
            p["decision"].update(primary_arbiter=res, arbiter_call_id="call_alt_1")
            return p, args, res

        # AE1: Silent retreat to market_top1 while alt_flip_qualified=[D] -> hard block
        p_ae1, _, res_ae1 = _build_d_qualified_payload("HDA", "20家欧指降主升客，故沿用主胜排序。")
        self.assertEqual(res_ae1["alt_flip_qualified"], [{"side": "D", "reason": "playbooks/reverse-inducement.md"}])
        rcpt_ae1, _, _, errs_ae1 = _PACK.pack_payload(p_ae1, repo_root=_REPO_ROOT)
        self.assertIsNone(rcpt_ae1)
        self.assertIn("MISSING_ALT_FLIP_COUNTERPROOF", {e["code"] for e in errs_ae1})

        # Edge: bare mention without substantive counterproof still blocked
        p_short, _, _ = _build_d_qualified_payload("HDA", "选胜不选平。")
        rcpt_short, _, _, errs_short = _PACK.pack_payload(p_short, repo_root=_REPO_ROOT)
        self.assertIsNone(rcpt_short)
        self.assertIn("MISSING_ALT_FLIP_COUNTERPROOF", {e["code"] for e in errs_short})

        # AE2: Explicit counterproof mentioning D/平 -> allowed, visible at top of card & outer receipt, handoff stays 4 keys
        kd_ae2 = "虽有平局候选（reverse-inducement）提示压平，但受让端与末段欧指反证不支持改选，故仍保留主胜。"
        p_ae2, args_ae2, res_ae2 = _build_d_qualified_payload("HDA", kd_ae2)
        rcpt_ae2, yaml_ae2, _, errs_ae2 = _PACK.pack_payload(p_ae2, repo_root=_REPO_ROOT)
        self.assertEqual(errs_ae2, [])
        self.assertIsNotNone(rcpt_ae2)
        assert rcpt_ae2 is not None
        expected_alt = [{"side": "D", "reason": "playbooks/reverse-inducement.md"}]
        self.assertEqual(rcpt_ae2["alt_flip_qualified"], expected_alt)
        doc_ae2 = yaml.safe_load(yaml_ae2 or "")
        self.assertEqual(doc_ae2["announce"]["comprehensive_assessment"]["alt_flip_qualified"], expected_alt)
        self.assertEqual(
            set(_PACK.worker_handoff(rcpt_ae2).keys()),
            {"worker_receipt", "final_answer", "meta_index_row", "eight_col_base"},
        )

        # verify_handoff enforces the exact same MISSING_ALT_FLIP_COUNTERPROOF check!
        doc_tampered = yaml.safe_load(yaml_ae2 or "")
        doc_tampered["announce"]["memory_summary"]["mechanism"]["contract_card"]["key_decision"] = "沿用主胜排序。"
        vh = _PACK.verify_handoff(doc_tampered, {
            "tool": "arbitrate_primary_1x2",
            "call_id": "call_alt_1",
            "arguments": args_ae2,
            "result": res_ae2,
            "received_at": "2026-11-15T21:25:00+08:00",
        })
        self.assertEqual(vh["status"], "unverified")
        self.assertIn("MISSING_ALT_FLIP_COUNTERPROOF", vh.get("errors", []))

        # AE3: Flipping order[0] to qualified non-favorite D passes cleanly even with brief key_decision
        p_ae3, _, res_ae3 = _build_d_qualified_payload("DAH", "经平权对质改选平。")
        self.assertTrue(res_ae3["flipped_from_market"])
        rcpt_ae3, _, _, errs_ae3 = _PACK.pack_payload(p_ae3, repo_root=_REPO_ROOT)
        self.assertEqual(errs_ae3, [])
        self.assertIsNotNone(rcpt_ae3)

        # AE4: Empty alt_flip_qualified (and legacy v1 lacking key) passes cleanly with alt_flip_qualified=[]
        p_ae4 = _make_valid_payload()
        p_ae4["picks"]["1x2_primary"] = "胜"
        p_ae4["picks"]["1x2_secondary"] = "平"
        p_ae4["picks"]["ah"] = "[-1] 让负"
        p_ae4["decision"]["probabilities"] = {"home": 0.4712, "draw": 0.2856, "away": 0.2432, "source": "pinnacle_177"}
        p_ae4["market_vector"]["tri_market_features"]["ah_fav_low_water_count"] = 3
        p_ae4["market_vector"]["tri_market_features"]["ou_line"] = 2.5
        p_ae4["market_vector"]["tri_market_features"]["ou_under_water"] = 0.90
        args_ae4 = _arbiter_arguments(p_ae4, order="HDA")
        args_ae4["evidence"]["abandonment_refs"] = []
        res_ae4 = arbiter.decide(args_ae4, {}, {"weights": {}, "reason": "NO_PUBLICATION"}, purpose="production")
        self.assertEqual(res_ae4["alt_flip_qualified"], [])
        p_ae4["decision"].update(primary_arbiter=res_ae4, arbiter_call_id="call_ae4")
        rcpt_ae4, _, _, errs_ae4 = _PACK.pack_payload(p_ae4, repo_root=_REPO_ROOT)
        self.assertEqual(errs_ae4, [])
        assert rcpt_ae4 is not None
        self.assertEqual(rcpt_ae4["alt_flip_qualified"], [])

        # Edge: 2 candidates (D and A via real PHYSICAL_ABANDONMENT) -> only refuting D still blocks and names A/负
        p_two = _make_valid_payload()
        p_two["picks"]["1x2_primary"] = "胜"
        p_two["picks"]["1x2_secondary"] = "平"
        p_two["picks"]["ah"] = "[-1] 让负"
        p_two["decision"]["probabilities"] = {"home": 0.4712, "draw": 0.2856, "away": 0.2432, "source": "pinnacle_177"}
        p_two["mechanism"]["contract_card"]["key_decision"] = "虽有平局候选，但欧指压平不足且反证不支持改选平，故维持主胜。"
        _attach_arbiter(p_two, order="HDA")
        self.assertEqual(len(p_two["decision"]["primary_arbiter"]["alt_flip_qualified"]), 2)
        rcpt_two, _, _, errs_two = _PACK.pack_payload(p_two, repo_root=_REPO_ROOT)
        self.assertIsNone(rcpt_two)
        m_errs = [e for e in errs_two if e["code"] == "MISSING_ALT_FLIP_COUNTERPROOF"]
        self.assertEqual(len(m_errs), 1)
        self.assertIn("负", m_errs[0]["fix_hint"])

        # Byte-budget check when both candidates are explicitly refuted + PRIMARY_VS_AH_MUTEX fires
        p_two["mechanism"]["contract_card"]["key_decision"] = "虽有平局与客胜（A/负）候选信号，但受让与末段欧指反证均不支持改选，故仍保留主胜。"
        rcpt_two_ok, _, _, errs_two_ok = _PACK.pack_payload(p_two, repo_root=_REPO_ROOT)
        self.assertEqual(errs_two_ok, [])
        assert rcpt_two_ok is not None
        self.assertLessEqual(
            len(json.dumps(rcpt_two_ok, ensure_ascii=False, separators=(",", ":")).encode("utf-8")),
            _PACK.RECEIPT_MAX_BYTES,
        )
        self.assertLessEqual(
            len(json.dumps(rcpt_two_ok["final_answer"], ensure_ascii=False, separators=(",", ":")).encode("utf-8")),
            _PACK.FINAL_ANSWER_MAX_BYTES,
        )

    def test_archive_live_replay_preserves_alt_flip_qualified_and_enforces_counterproof(self) -> None:
        # Archive/live replay card carrying read-only decision.alt_flip_qualified must NOT be silently wiped to []
        # and must enforce Check 5 counterproof when staying on market_top1.
        p = _make_valid_payload()
        p["meta"]["analysis_phase"] = "live"
        p["decision"].pop("primary_arbiter", None)
        p["decision"].pop("arbiter_call_id", None)
        p["picks"]["1x2_primary"] = "负"
        p["picks"]["1x2_secondary"] = "平"
        p["decision"]["probabilities"] = {"home": 0.2039, "draw": 0.2671, "away": 0.5290, "source": "pinnacle_177"}
        p["decision"]["alt_flip_qualified"] = [
            {"side": "H", "reason": "SEQUENTIAL_DOWNGRADE_EROSION_FLIP"},
            {"side": "D", "reason": "SEQUENTIAL_DOWNGRADE_EROSION_FLIP"},
        ]
        p["mechanism"]["contract_card"]["key_decision"] = "维持客胜首选，次选防平。"
        rcpt_bad, _, _, errs_bad = _PACK.pack_payload(p, repo_root=_REPO_ROOT)
        self.assertIsNone(rcpt_bad)
        self.assertIn("MISSING_ALT_FLIP_COUNTERPROOF", {e["code"] for e in errs_bad})

        p["mechanism"]["contract_card"]["key_decision"] = (
            "虽有主胜(H)与平局(D)候选警报，但半球档多机构低水反证不支持改选，故保留客胜首选。"
        )
        rcpt_ok, yaml_ok, _, errs_ok = _PACK.pack_payload(p, repo_root=_REPO_ROOT)
        self.assertEqual(errs_ok, [])
        assert rcpt_ok is not None
        self.assertEqual(len(rcpt_ok["alt_flip_qualified"]), 2)
        doc_ok = _PACK.yaml.safe_load(yaml_ok)
        self.assertEqual(len(doc_ok["announce"]["comprehensive_assessment"]["alt_flip_qualified"]), 2)


if __name__ == "__main__":
    unittest.main()
