import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SKILL_MDS = sorted(
    p
    for p in (ROOT / "skills").rglob("*.md")
    if "wiki/raw/papers/" not in p.relative_to(ROOT).as_posix()
)
REPO_MDS = [
    ROOT / "AGENTS.md",
    ROOT / "README.md",
    *SKILL_MDS,
]
ROUTER_CAPS = {
    ROOT / "AGENTS.md": 270,
    ROOT / "skills" / "match-scraper" / "SKILL.md": 225,
    ROOT / "skills" / "deep-analysis" / "SKILL.md": 200,
    ROOT / "skills" / "recommendation" / "SKILL.md": 200,
    ROOT / "skills" / "post-review" / "SKILL.md": 160,
}
FINAL_TABLES = {"球队基本情况", "欧指", "欧指变盘", "亚盘", "亚盘变盘", "大小球", "大小球变盘"}
FORBIDDEN_READ_TOKENS = (
    "endpoint_payload",
    "v_bookmaker_slots",
    "v_euro_snapshot",
    "v_ah_history",
    "v_ou_history",
    "v_team_stats",
    "team_stats",
    "战区三",
    "战区四",
    "raw/{matchId}.json",
    'version="active"',
    'version: "active"',
    "ontology_v3",
    "3000504",
    "萨尔茨堡",
    "AC米兰",
    "拉普拉塔大学生",
    "弗拉门戈",
    "FC东京",
    "水户蜀葵",
    "2026-03-",
    "2026-04-",
)
FORBIDDEN_ONTOLOGY_SYMBOL_RE = re.compile(
    r"\b(?:"
    r"term_[a-z0-9_]+|"
    r"map_[a-z0-9_]+|"
    r"constraint_[a-z0-9_]+|"
    r"con_[a-z0-9_]+|"
    r"ev_sql_[a-z0-9_]+|"
    r"ev_cid_dict|"
    r"ontology_v[1-9]\d*|"
    r"Sporttery_Pinnacle_Scissors|"
    r"AH_Opening_To_Live_Trajectory|"
    r"Euro_AH_Conversion_Mirror|"
    r"OU_AH_Three_Market_CrossCheck|"
    r"Draw_Space_Tension_Sensor|"
    r"Sentinel_Defense|"
    r"Headfake_Surge|"
    r"HeadFake_Surge|"
    r"OU_Cap_Squeeze|"
    r"Pinnacle_Anchor|"
    r"Draw_Vacuum_Killer|"
    r"Euro_Asia_Divergence|"
    r"Egidi_Score_Reference|"
    r"Sporttery_HAD_Squeeze|"
    r"Retail_Sentiment_Radar|"
    r"Injury_Priced_In"
    r")\b"
)
FORBIDDEN_ONTOLOGY_COUNT_RE = re.compile(
    r"(?:"
    r"[3578]\s*个?批次|"
    r"[3578]\s*批(?:概念|机构|法定|全维|核销|语义|"
    r"\s*resolve_ontology_task)|"
    r"批次\s*[AB]\d+|"
    r"10\s*个?\s*Mappings?|"
    r"21\s*个?\s*Terms?|"
    r"20\s*条?\s*Constraints?|"
    r"22\s*条?\s*Evidence|"
    r"5-batch\s+semantic"
    r")"
)


class DownstreamContractTest(unittest.TestCase):
    def test_all_skill_markdowns_and_memory_ban_legacy_tokens(self):
        self.assertFalse((ROOT / "MEMORY.md").exists(), "Root MEMORY.md must remain retired")
        self.assertFalse((ROOT / "docs").exists(), "Root docs/ directory must remain retired")
        self.assertFalse((ROOT / "memory").exists(), "Root memory/ directory must remain retired")
        for path in SKILL_MDS:
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(ROOT).as_posix()
            for token in FORBIDDEN_READ_TOKENS:
                self.assertNotIn(token, text, f"{rel} still contains legacy token: {token}")

    def test_no_ontology_internal_symbols_or_static_counts_leaked(self):
        for path in REPO_MDS:
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(ROOT).as_posix()
            sym_match = FORBIDDEN_ONTOLOGY_SYMBOL_RE.search(text)
            self.assertIsNone(
                sym_match,
                f"{rel} leaks internal ontology symbol or version: {sym_match.group(0) if sym_match else ''}",
            )
            cnt_match = FORBIDDEN_ONTOLOGY_COUNT_RE.search(text)
            self.assertIsNone(
                cnt_match,
                f"{rel} leaks hardcoded ontology batch/object count: {cnt_match.group(0) if cnt_match else ''}",
            )

        questions_path = ROOT / ".evoontology" / "workload" / "questions.json"
        q_text = questions_path.read_text(encoding="utf-8")
        for stale in ("972", "2910959", "3003937", "2993846", "2993853", "Injury_Priced_In", "HeadFake_Surge", "23家"):
            self.assertNotIn(stale, q_text, f".evoontology/workload/questions.json still contains stale token: {stale}")

    def test_single_canonical_owner_for_evo_batches_and_table_headers(self):
        canonical_ref01 = (ROOT / "skills" / "deep-analysis" / "references" / "01-看数与物理基准.md").resolve()
        canonical_rec = (ROOT / "skills" / "recommendation" / "SKILL.md").resolve()
        canonical_ref03 = (ROOT / "skills" / "deep-analysis" / "references" / "03-裁决与交接.md").resolve()

        read_gate_owners = []
        resolve_task_owners = []
        header_owners = []
        constantinou_owners = []
        blackbox_formula_owners = []
        announce_subfields_owners = []

        for path in REPO_MDS:
            resolved = path.resolve()
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(ROOT).as_posix()

            if "1.2 官方 MCP 语义导航与 Task 轨迹" in text:
                read_gate_owners.append(resolved)
            if "resolve_ontology_task" in text:
                resolve_task_owners.append(resolved)
            if "| 1 | 场次/时间 |" in text:
                header_owners.append(resolved)
            if re.search(r"Constantinou.*双盘.*自洽硬", text):
                constantinou_owners.append(resolved)
            if re.search(r"len\(.*constraints_checked.*\)\s*==\s*.*constraints_total", text):
                blackbox_formula_owners.append(resolved)
            if "seven_tables_zero_truncation" in text:
                announce_subfields_owners.append(resolved)
            self.assertIsNone(
                re.search(r"1=澳彩.*3=皇冠|平博=177.*皇冠=545|\|\s*澳彩\s*\|\s*80\s*\|\s*1\s*\|", text),
                f"{rel} duplicates the bookmaker CID roster table instead of pointing to config/datasources.json or ontology terms",
            )

            if resolved != canonical_ref01:
                self.assertIsNone(
                    re.search(r"7\s*批|8 Terms / 10 Mappings", text),
                    f"{rel} duplicates upstream 7-batch/8-Term implementation details instead of pointing to 01 §1.2-1.4",
                )

        self.assertEqual(read_gate_owners, [canonical_ref01], "Only 01-看数与物理基准.md may define §1.2 MCP read gate")
        self.assertEqual(resolve_task_owners, [canonical_ref01], "Only 01-看数与物理基准.md may reference resolve_ontology_task")
        self.assertEqual(header_owners, [canonical_rec], "Only recommendation/SKILL.md may define the 7-column header table")
        self.assertEqual(constantinou_owners, [canonical_ref03], "Only 03-裁决与交接.md may define the Constantinou dual-market hard lock")
        self.assertEqual(blackbox_formula_owners, [canonical_ref03], "Only 03-裁决与交接.md may define the 4 black-box attestation formulas")
        self.assertEqual(announce_subfields_owners, [canonical_ref03], "Only 03-裁决与交接.md may enumerate announce.memory_summary.data_ref subfields")

        ref01_text = canonical_ref01.read_text(encoding="utf-8")
        self.assertIn('question_id="q_match_read_active"', ref01_text, "01-看数与物理基准.md must use canonical question_id")
        self.assertNotIn("P(主队进k球)", ref01_text, "Paused Poisson formula block must be archived out of 01-看数与物理基准.md")

    def test_single_owner_execution_details_stay_out_of_router_and_downstream(self):
        for rel in ("skills/recommendation/SKILL.md", "skills/post-review/SKILL.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            for forbidden in ("start_ontology_task", "resolve_ontology_task", "finish_ontology_task"):
                self.assertNotIn(forbidden, text, f"{rel} must not contain upstream execution tool: {forbidden}")

    def test_skill_routers_stay_thin(self):
        for path, max_lines in ROUTER_CAPS.items():
            line_count = len(path.read_text(encoding="utf-8").splitlines())
            rel = path.relative_to(ROOT).as_posix()
            self.assertLessEqual(line_count, max_lines, f"{rel} has {line_count} lines (cap {max_lines})")

    def test_evo_mappings_point_to_final_tables_only(self):
        base = ROOT / ".evoontology"
        active = json.loads((base / "active.json").read_text(encoding="utf-8"))
        version = active["active_version"]
        self.assertTrue(version.startswith("ontology_v"))
        data = json.loads((base / "versions" / version / "mappings.json").read_text(encoding="utf-8"))
        mappings = data if isinstance(data, list) else data["mappings"]
        self.assertGreater(len(mappings), 0)
        mapped_tables = {m["table"] for m in mappings}
        self.assertEqual(mapped_tables, FINAL_TABLES)
        for mapping in mappings:
            self.assertIn(
                mapping["database_source"],
                {"sqlite_table", "football_seven_table_sqlite"},
            )
            self.assertIn(mapping["table"], FINAL_TABLES)
            serialized = json.dumps(mapping, ensure_ascii=False)
            self.assertNotIn("v_", serialized)

    def test_wiki_okf_v02_conformance(self):
        wiki = ROOT / "skills" / "deep-analysis" / "wiki"
        refs = ROOT / "skills" / "deep-analysis" / "references"

        index_text = (wiki / "index.md").read_text(encoding="utf-8")
        self.assertTrue(
            index_text.startswith('---\nokf_version: "0.2"\n---\n'),
            'wiki/index.md must carry only okf_version: "0.2" in frontmatter (OKF v0.2 §8, §12)',
        )
        root_md_files = sorted(p.name for p in wiki.glob("*.md"))
        self.assertEqual(
            root_md_files,
            ["index.md", "log.md"],
            "wiki/ bundle root must only contain reserved files index.md and log.md (OKF v0.2 §3.1)",
        )
        self.assertIn(
            "https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/SPEC.md",
            index_text,
            "wiki/index.md header must prominently link official Google OKF v0.2 SPEC.md",
        )
        sec3_match = re.search(r"## 三、盘赔微元特征快速路由表\s+(.*?)\n---", index_text, re.S)
        assert sec3_match is not None, "wiki/index.md must retain §三 routing table"
        sec3_rows = [
            line for line in sec3_match.group(1).splitlines()
            if line.startswith("|") and not line.startswith("| 当场观测") and not line.startswith("| :---")
        ]
        self.assertEqual(len(sec3_rows), 9, "wiki/index.md §三 must keep exactly 9 routing rows")
        self.assertIn("stale_after", index_text, "wiki/index.md §四 must govern draft items with stale_after")
        self.assertIn("Gap-1", index_text, "wiki/index.md §四 must track Gap-1/2/3 residual types")

        log_text = (wiki / "log.md").read_text(encoding="utf-8")
        self.assertFalse(log_text.startswith("---"), "wiki/log.md must not have YAML frontmatter (OKF v0.2 §9)")
        log_h2s = re.findall(r"^##\s+(.+)$", log_text, re.M)
        self.assertTrue(log_h2s, "wiki/log.md must have at least one H2 date heading")
        for h2 in log_h2s:
            self.assertRegex(h2, r"^\d{4}-\d{2}-\d{2}$", f"wiki/log.md H2 must be pure ISO date: {h2}")

        cp_files = sorted(list((wiki / "concepts").glob("*.md")) + list((wiki / "playbooks").glob("*.md")))
        self.assertEqual(len(cp_files), 15)
        for path in cp_files:
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(ROOT).as_posix()
            self.assertTrue(text.startswith("---\n"), f"{rel} missing frontmatter start")
            end_idx = text.find("\n---\n", 4)
            self.assertGreater(end_idx, 0, f"{rel} missing frontmatter end")
            fm = text[4:end_idx]
            self.assertRegex(fm, r"(?m)^type:\s+(Concept|Playbook)\s*$", f"{rel} invalid type")
            self.assertRegex(
                fm,
                r"(?m)^status:\s+(draft|stable|deprecated)\s*$",
                f"{rel} must use official OKF v0.2 status enum (draft|stable|deprecated)",
            )
            self.assertIn("\nstatus: stable\n", f"\n{fm}\n", f"{rel} curated baseline must be status: stable")
            self.assertNotIn("status: published", fm, f"{rel} must not use non-standard status: published")
            self.assertIn("\ngenerated:\n  by: hermes/deep-analysis\n", f"\n{fm}\n", f"{rel} missing OKF §7 generated.by (<producer>/<version>)")
            self.assertIn("\nverified:\n  by: human:i0ivi0i\n", f"\n{fm}\n", f"{rel} missing human-reviewed verified object")
            self.assertIn("\nsources:\n  - id: ", f"\n{fm}\n", f"{rel} sources must be dict list with id/resource/title")
            if path.parent.name == "concepts":
                self.assertIn("\nusage_window:\n  from: \"2026-10-10T00:00:00Z\"\n", f"\n{fm}\n", f"{rel} must place usage_window as sibling of sources with ISO-8601 UTC datetime (OKF §5.1)")
            self.assertRegex(
                fm,
                r"(?ms)^not:\s*\n(?:\s*-\s+term:\s+.+\n\s+why:\s+.+\n\s+instead:\s+.+\n?)+",
                f"{rel} must use OKF v0.2 structured not: list with term/why/instead",
            )
            self.assertNotIn("\nrelated:", f"\n{fm}\n", f"{rel} must use standard Markdown links instead of frontmatter related list")
            for res_path in re.findall(r"^\s*resource:\s*(\S+)\s*$", fm, re.M):
                target = (path.parent / res_path).resolve()
                self.assertTrue(target.exists(), f"{rel} source resource does not exist: {res_path}")

        raw_files = sorted((wiki / "raw" / "papers").glob("*.md"))
        self.assertEqual(len(raw_files), 21)
        for path in raw_files:
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(ROOT).as_posix()
            self.assertTrue(text.startswith("---\ntype: Reference\n"), f"{rel} must start with OKF Reference frontmatter")
            end_idx = text.find("\n---\n", 4)
            self.assertGreater(end_idx, 0, f"{rel} missing frontmatter end")
            fm = text[4:end_idx]
            self.assertIn("\nstatus: stable\n", f"\n{fm}\n", f"{rel} must have status: stable")
            self.assertNotIn("status: published", fm, f"{rel} must not use non-standard status: published")
            self.assertIn("\nverified:\n  by: human:i0ivi0i\n", f"\n{fm}\n", f"{rel} must have verified object")

        scan_files = [wiki / "index.md", wiki / "log.md"] + cp_files + sorted(refs.glob("*.md"))
        for path in scan_files:
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(ROOT).as_posix()
            self.assertIsNone(re.search(r"\[\[[^\]]+\]\]", text), f"{rel} still contains [[wikilink]] syntax")
            for md_target in re.findall(r"\]\(([^)\s#]+\.md)(?:#[^)\s]*)?\)", text):
                if md_target.startswith(("http://", "https://", "mailto:")):
                    continue
                resolved = (path.parent / md_target).resolve()
                self.assertTrue(resolved.exists(), f"{rel} has broken Markdown link: {md_target}")

        sec5_links = re.findall(r"\]\((raw/papers/[^)\s#]+\.calibrated\.md)\)", index_text)
        self.assertEqual(len(set(sec5_links)), 19, "wiki/index.md §五 must link all 19 calibrated papers")

    def test_residual_contract_card_and_post_review_taxonomy(self):
        ref03 = (ROOT / "skills/deep-analysis/references/03-裁决与交接.md").read_text(encoding="utf-8")
        deep_skill = (ROOT / "skills/deep-analysis/SKILL.md").read_text(encoding="utf-8")
        rec_skill = (ROOT / "skills/recommendation/SKILL.md").read_text(encoding="utf-8")
        pr_ref01 = (ROOT / "skills/post-review/references/01-论文与庄家复盘.md").read_text(encoding="utf-8")
        pr_ref02 = (ROOT / "skills/post-review/references/02-报告与记忆.md").read_text(encoding="utf-8")
        pr_ref04 = (ROOT / "skills/post-review/references/04-累计战绩与复盘总表.md").read_text(encoding="utf-8")

        self.assertIn("card_version: 3", ref03, "03-裁决与交接.md must define card_version: 3")
        for key in ("regime:", "ah_tier_and_refund:", "market_vector:", "delta_p_pin:", "revert_ratio:", "ah_euro_gap:"):
            self.assertIn(key, ref03, f"03-裁决与交接.md must define residual coordinate key {key}")
        self.assertNotIn('  poisson:\n    status: "未算"', ref03, "03-裁决与交接.md must remove dead mechanism.poisson YAML block")

        self.assertIn("regime", deep_skill, "deep-analysis/SKILL.md must list regime in announce.memory_summary")
        self.assertIn("market_vector", deep_skill, "deep-analysis/SKILL.md must list market_vector in announce.memory_summary")
        self.assertIn("not:", deep_skill, "deep-analysis/SKILL.md must require checking playbook frontmatter not: exclusions")

        self.assertIn("regime", rec_skill, "recommendation/SKILL.md must verify regime sealing")
        self.assertIn("market_vector", rec_skill, "recommendation/SKILL.md must verify market_vector sealing")

        for token in ("Noise", "Gap-1", "Gap-2", "Gap-3", "Mincer-Zarnowitz", "stale_after"):
            self.assertIn(token, pr_ref01, f"01-论文与庄家复盘.md must define {token}")
        self.assertIn("有向残差", pr_ref02, "02-报告与记忆.md must include signed residual output in review report/archive")
        self.assertIn("1.4 残差归因与有向残差累计汇总", pr_ref02, "02-报告与记忆.md Step 5 must wire incremental delta for 04 §1.4")
        self.assertIn("Gap-1", pr_ref04, "04-累计战绩与复盘总表.md must include aggregate residual category counters")
        ref01_da = (ROOT / "skills/deep-analysis/references/01-看数与物理基准.md").read_text(encoding="utf-8")
        self.assertNotIn("announce.memory_summary.mechanism.poisson", ref01_da, "01-看数与物理基准.md must not reference removed mechanism.poisson field")
        self.assertIsNone(
            re.search(r"\b\d{7}\b", pr_ref04),
            "04-累计战绩与复盘总表.md must remain free of 7-digit matchId literals (AGENTS.md H2)",
        )

    def test_captain_sop_and_qrh_wiki_ssot_cohesion(self):
        c01 = (ROOT / "skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md").read_text(encoding="utf-8")
        c03 = (ROOT / "skills/deep-analysis/wiki/concepts/03-asian-handicap-and-euro-mapping.md").read_text(encoding="utf-8")
        wiki_idx = (ROOT / "skills/deep-analysis/wiki/index.md").read_text(encoding="utf-8")
        ref01 = (ROOT / "skills/deep-analysis/references/01-看数与物理基准.md").read_text(encoding="utf-8")
        ref02 = (ROOT / "skills/deep-analysis/references/02-三盘定价.md").read_text(encoding="utf-8")
        ref03 = (ROOT / "skills/deep-analysis/references/03-裁决与交接.md").read_text(encoding="utf-8")
        da_skill = (ROOT / "skills/deep-analysis/SKILL.md").read_text(encoding="utf-8")
        rec_skill = (ROOT / "skills/recommendation/SKILL.md").read_text(encoding="utf-8")
        pr_ref02 = (ROOT / "skills/post-review/references/02-报告与记忆.md").read_text(encoding="utf-8")
        pr_ref04 = (ROOT / "skills/post-review/references/04-累计战绩与复盘总表.md").read_text(encoding="utf-8")

        for token in (
            "尖锐标杆",
            "商业散户零售",
            "欧陆体系防守哨兵",
            "交易所与共识池",
            "【掩护出货算子】",
            "【共振设防算子】",
            "【内幕警报算子】",
            "Underdog Upset Hedge",
        ):
            self.assertIn(token, c01, f"concepts/01-de-vigging-and-oo-epc.md must be canonical owner of {token}")

        self.assertIn("concepts/01-de-vigging-and-oo-epc", wiki_idx)
        self.assertIn("掩护出货", wiki_idx, "wiki/index.md §三 must route faction-collusion scissors gaps to concepts/01")
        self.assertIn("De-bubbling vs Liquidation", wiki_idx, "wiki/index.md §三 must route De-bubbling vs Liquidation equilibrium checks to concepts/03")
        self.assertIn("推演第 2 步（欧洲指数分析）", c01, "concepts/01 must align with 10-step Step 2 (Euro 1X2)")
        self.assertIn("rows: 9", da_skill, "deep-analysis/SKILL.md must sync wiki_scan rows to 9")
        self.assertIn("rows: 9", ref03, "03-裁决与交接.md must sync wiki_scan rows to 9")
        self.assertIn("#### 1. 输入工单样例（`work_order` Packet）", ref03, "03-裁决与交接.md must include filled input work_order example")
        self.assertIn("comprehensive_assessment:", ref03, "03-裁决与交接.md must include filled comprehensive_assessment output example")
        agents_text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn(
            "全系统使用复盘尾钩子（有坑才报、无坑静默，覆盖 `AGENTS.md` + 四大 Skill）",
            agents_text,
            "AGENTS.md §八 must include the full-system post-task review hook covering AGENTS.md and all 4 skills",
        )
        self.assertIn(
            "get_neighbors(label_or_id=",
            ref01,
            "01-看数与物理基准.md Touchpoint 3 must wire get_neighbors on wiki_hits playbook nodes",
        )
        pr_ref03 = (ROOT / "skills/post-review/references/03-巡检与Evo环境.md").read_text(encoding="utf-8")
        self.assertIn(
            "/graphify . --update",
            pr_ref03,
            "post-review/references/03-巡检与Evo环境.md Step 8.5 must be canonical owner of /graphify . --update sync rule",
        )
        self.assertIn(
            "skills/post-review/references/03-巡检与Evo环境.md",
            agents_text,
            "AGENTS.md §八 must point one-way to post-review/references/03-巡检与Evo环境.md for Graphify incremental sync",
        )

        self.assertIn("1.18 ~ 1.25", c03, "concepts/03 must remain sole owner of Constantinou 7-tier conversion table")
        self.assertNotIn(
            "0.83-0.90",
            ref01,
            "01-看数与物理基准.md must point to concepts/03 instead of duplicating conflicting water-level ranges",
        )
        pb05 = (ROOT / "skills/deep-analysis/wiki/playbooks/05-draw-compression-lock.md").read_text(encoding="utf-8")
        self.assertIn(
            "平局真空暴跌收割",
            pb05,
            "playbooks/05-draw-compression-lock.md must be canonical owner of draw vacuum collapse rule",
        )
        self.assertIn(
            "浅盘大球分流证伪",
            pb05,
            "playbooks/05-draw-compression-lock.md must be canonical owner of shallow handicap over-goal diversion",
        )
        self.assertNotIn(
            "形态一（浅盘",
            ref02,
            "02-三盘定价.md must route draw patterns via wiki/index.md instead of duplicating 形态一/二/三",
        )
        self.assertNotIn(
            "【平局空间张力动态审计协议",
            ref03,
            "03-裁决与交接.md must point one-way to wiki playbooks instead of duplicating draw space tension sub-list",
        )
        for dup_tier in ("球半/两球 (`1.75`)", "一球/球半 (`1.25`)", "半球/一球 (`0.75`)"):
            self.assertNotIn(
                dup_tier,
                ref02,
                f"02-三盘定价.md must not duplicate Constantinou conversion tier {dup_tier}",
            )
        self.assertNotIn(
            "深盘大热客胜/受让爆冷对冲（Underdog Upset Hedge",
            ref02,
            "02-三盘定价.md must point to concepts/01 instead of duplicating full Underdog Upset Hedge prose",
        )
        for sop_name, sop_text in (("01", ref01), ("02", ref02), ("03", ref03)):
            self.assertIn(
                "01-de-vigging-and-oo-epc.md",
                sop_text,
                f"references/{sop_name} must point one-way to wiki/concepts/01-de-vigging-and-oo-epc.md",
            )
            self.assertIn(
                "03-asian-handicap-and-euro-mapping.md",
                sop_text,
                f"references/{sop_name} must point one-way to wiki/concepts/03-asian-handicap-and-euro-mapping.md",
            )

        self.assertIn(
            "skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md",
            rec_skill,
            "recommendation/SKILL.md Column 6 must point one-way to concepts/01",
        )
        self.assertIn(
            "[初盘形态] ➔ [四流派去水对质(尖锐/零售/哨兵/共识)] ➔ [临盘水位位移Δw] ➔ [算子裁决(掩护出货/共振设防/内幕警报)]",
            rec_skill,
            "recommendation/SKILL.md Column 6 must preserve R8 mandatory 4-element template",
        )
        self.assertNotIn(
            "## 2. 策略调优记录",
            pr_ref04,
            "04-累计战绩与复盘总表.md must be a pure numerical ledger without prose §2 策略调优记录",
        )
        self.assertNotIn(
            "策略调优记录",
            pr_ref02,
            "02-报告与记忆.md must route strategy graduation to wiki/ instead of 04 策略调优记录",
        )
        self.assertFalse(
            (ROOT / "graphify-out" / "reflections" / "LESSONS.md").exists(),
            "graphify-out/reflections/LESSONS.md shadow lessons library must be deleted",
        )
        self.assertFalse(
            (ROOT / "graphify-out" / "wiki").exists(),
            "graphify-out/wiki shadow wiki must be deleted",
        )
        for p in REPO_MDS:
            txt = p.read_text(encoding="utf-8")
            rel = p.relative_to(ROOT).as_posix()
            for dead_cmd in ("save-result", "graphify reflect", "LESSONS.md", "graphify-out/wiki", "endpoints.json", "api_keys.example.json", "assets/readme"):
                self.assertNotIn(
                    dead_cmd,
                    txt,
                    f"{rel} still references retired shadow-wiki artifact or command: {dead_cmd}",
                )
        evo_versions = sorted(p.name for p in (ROOT / ".evoontology" / "versions").iterdir() if p.is_dir())
        for expected_ver in ("ontology_v0", "ontology_v1", "ontology_v2", "ontology_v3", "ontology_v4"):
            self.assertIn(
                expected_ver,
                evo_versions,
                f".evoontology/versions/ must retain official version history snapshot {expected_ver}",
            )
        active_ver = json.loads((ROOT / ".evoontology" / "active.json").read_text(encoding="utf-8"))["active_version"]
        self.assertEqual(active_ver, "ontology_v4")
        v4_con = (ROOT / ".evoontology" / "versions" / active_ver / "constraints.json").read_text(encoding="utf-8")
        self.assertNotIn(
            "0.83-0.90",
            v4_con,
            "ontology_v4/constraints.json must point to wiki/concepts/03 instead of hardcoding 0.83-0.90",
        )
        ext_pw = Path("C:/Users/home/AppData/Local/hermes/skills/pansuan-workflow")
        if ext_pw.exists():
            pw_lines = (ext_pw / "SKILL.md").read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(
                len(pw_lines),
                40,
                "External pansuan-workflow/SKILL.md must remain a thin <=40-line SSOT pointer shell",
            )
            self.assertFalse(
                (ext_pw / "references").exists(),
                "External pansuan-workflow/references shadow docs must not exist",
            )


if __name__ == "__main__":
    unittest.main()
