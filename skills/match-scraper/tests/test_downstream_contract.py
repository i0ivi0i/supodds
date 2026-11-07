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

    def test_single_canonical_owner_for_evo_batches_and_table_headers(self):
        canonical_ref01 = (ROOT / "skills" / "deep-analysis" / "references" / "01-看数与物理基准.md").resolve()
        canonical_rec = (ROOT / "skills" / "recommendation" / "SKILL.md").resolve()
        canonical_ref03 = (ROOT / "skills" / "deep-analysis" / "references" / "03-裁决与交接.md").resolve()

        batch_owners = []
        header_owners = []
        constantinou_owners = []

        for path in SKILL_MDS:
            resolved = path.resolve()
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(ROOT).as_posix()

            if "批次 A1" in text or "批次 B1" in text:
                batch_owners.append(resolved)
            if "| 1 | 场次/时间 |" in text:
                header_owners.append(resolved)
            if re.search(r"Constantinou.*双盘.*自洽硬", text):
                constantinou_owners.append(resolved)

            if resolved != canonical_ref01:
                self.assertIsNone(
                    re.search(r"7\s*批|8 Terms / 10 Mappings", text),
                    f"{rel} duplicates upstream 7-batch/8-Term implementation details instead of pointing to 01 §1.2-1.4",
                )

        self.assertEqual(batch_owners, [canonical_ref01], "Only 01-看数与物理基准.md may define 批次 A1/B1")
        self.assertEqual(header_owners, [canonical_rec], "Only recommendation/SKILL.md may define the 7-column header table")
        self.assertEqual(constantinou_owners, [canonical_ref03], "Only 03-裁决与交接.md may define the Constantinou dual-market hard lock")

        ref01_text = canonical_ref01.read_text(encoding="utf-8")
        self.assertNotIn("P(主队进k球)", ref01_text, "Paused Poisson formula block must be archived out of 01-看数与物理基准.md")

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
        self.assertEqual(len(mappings), 10)
        for mapping in mappings:
            self.assertIn(
                mapping["database_source"],
                {"sqlite_table", "football_seven_table_sqlite"},
            )
            self.assertIn(mapping["table"], FINAL_TABLES)
            serialized = json.dumps(mapping, ensure_ascii=False)
            self.assertNotIn("v_", serialized)


if __name__ == "__main__":
    unittest.main()
