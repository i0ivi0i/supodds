---
title: EvoOntology SSOT Decoupling and Zero-Knowledge Attestation - Plan
type: refactor
date: 2026-11-07
topic: evoontology-ssot-decoupling
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
planning_contract_source: ce-plan
execution: code
---

# EvoOntology SSOT Decoupling and Zero-Knowledge Attestation - Plan

## Goal Capsule

- **Objective:** Evolving or promoting an ontology version in `.evoontology/` requires zero edits across repository Markdown docs and Skills while preserving full 7-table read coverage and downstream trajectory attestation.
- **Means:** Replace duplicated ontology catalogs, internal object IDs (`term_*`, `map_*`, `constraint_*`, `con_*`, `ev_sql_*`), and static object/batch counts in Skills and docs with a short dynamic MCP read gate and black-box trajectory invariant checks backed by `skills/match-scraper/tests/test_downstream_contract.py`.
- **Product Authority:** `.evoontology/active.json` and its active `versions/<active_version>/*.json` files are the sole source of truth for ontology objects; Skills own only analytical rules, workflow gates, and output contracts.
- **Open Blockers:** None.

---

## Product Contract

### Summary

Decouple all repository Skills (`deep-analysis`, `recommendation`, `post-review`, `match-scraper`) and root documentation (`AGENTS.md`, `README.md`) from internal `.evoontology/` object identifiers and static counts. Only `.evoontology/` owns Terms, Mappings, Relations, Constraints, and Evidence SQL; runtime consumers interact through a bounded MCP discovery protocol and verify completion via black-box trajectory invariants.

### Problem Frame

Whenever `.evoontology/` evolves to a new version or adjusts its internal records (such as adding a Term, renaming a Constraint, adding an `ev_sql_*` keyframe query, or changing batch counts), 11 Markdown files across the repository break or drift because they manually copy 171 occurrences of internal ontology IDs and static counts. Earlier upgrades left stale version strings and hardcoded batch numbers in downstream gates, causing valid trajectories to be rejected until every Markdown file was manually patched.

```mermaid
flowchart TB
  SSOT[".evoontology/active.json + versions/active/*.json (Sole SSOT)"]
  MCP["EvoOntology MCP Runtime (browse_semantics / resolve_ontology_task / execute_ontology_query)"]
  DA["skills/deep-analysis (Dynamic Read Gate + Domain Deduction Rules)"]
  TRAJ[".evoontology/trajectories/{task_id}.json (Official Trajectory)"]
  DOWN["skills/recommendation & skills/post-review (Zero-Knowledge Invariant Attestation)"]
  TEST["skills/match-scraper/tests/test_downstream_contract.py (Automated SSOT Guard)"]

  SSOT --> MCP
  MCP --> DA
  DA --> TRAJ
  TRAJ --> DOWN
  TEST -.->|Blocks leaked IDs & static counts| DA
  TEST -.->|Blocks leaked IDs & static counts| DOWN
```

### Key Decisions

- **Keep natural-language concept alias examples only in `skills/deep-analysis/references/01-看数与物理基准.md` and purge internal ontology IDs and static counts everywhere else** (session-settled: user-directed — chosen over full purge across all files and host-skill inclusion: preserves human readability of the initial discovery step in `01` while eliminating cross-file coupling). Governs R1, R2, R3, R4.
- **Adopt the official `ruc-datalab/EvoOntology` 4-layer separation (`ontology-mcp-backed-skill.md`)**. The ontology layer owns semantic catalog records, the MCP runtime owns bounded navigation (`limit <= 6`, `maxItems <= 5`), and analysis skills own only method, judgment, and short read gates. Governs R1, R2, R3.
- **Replace white-box symbol inspection in downstream stations with black-box trajectory invariants**. Downstream skills (`recommendation` and `post-review`) verify structural conservation laws on `.evoontology/trajectories/{evo_task_id}.json` rather than checking hardcoded `term_*`, `con_*`, or `ev_sql_*` names. Governs R4.

### Requirements

**Dynamic Ontology Read Gate (`deep-analysis`)**

- R1. `skills/deep-analysis/references/01-看数与物理基准.md` must replace its copied lists of internal `term_*`, `map_*`, `constraint_*`, `con_*`, and `ev_sql_*` identifiers and fixed batch/object counts with a short dynamic read gate (`browse_semantics` -> batched `resolve_ontology_task` with `len(mentions) <= 5` -> `execute_ontology_query` over all returned SQL evidence templates -> `finish_ontology_task`), keeping only a few natural-language concept alias examples (such as `"比赛信息"`, `"阵容"`, `"伤停"`, `"欧指"`, `"亚盘"`, `"大小球"`, `"变盘"`, `"做市商"`).
- R2. `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/02-三盘定价.md`, `skills/deep-analysis/references/03-裁决与交接.md`, and `skills/deep-analysis/wiki/playbooks/*.md` must contain zero internal `.evoontology/` object IDs (`term_*`, `map_*`, `constraint_*`, `con_*`, `ev_sql_*`, `ev_cid_dict`) and zero PascalCase ontology probe identifiers (`Sporttery_Pinnacle_Scissors`, `AH_Opening_To_Live_Trajectory`, `Euro_AH_Conversion_Mirror`, `OU_AH_Three_Market_CrossCheck`, `Draw_Space_Tension_Sensor`, `Sentinel_Defense`, `Headfake_Surge`, `OU_Cap_Squeeze`), expressing all deduction rules in native Chinese domain terms owned by the skill.

**Downstream Zero-Knowledge Attestation & Documentation (`recommendation`, `post-review`, `match-scraper`, `README.md`, `STRATEGY.md`)**

- R3. `skills/recommendation/SKILL.md`, `skills/post-review/SKILL.md`, `skills/post-review/references/*.md`, `skills/match-scraper/SKILL.md`, `skills/match-scraper/references/ingest-contract.md`, `README.md`, and `STRATEGY.md` must contain zero internal `.evoontology/` object IDs and zero hardcoded batch or object counts (such as `8 批次`, `3 批`, `5 批次`, `5 批核销`, `10 个 Mapping`, `21 Terms`, `20 Constraints`, `22 Evidence`), referencing `.evoontology/active.json` as the sole authority. Furthermore, `skills/deep-analysis/references/01-看数与物理基准.md` must call `start_ontology_task(..., question_id="q_match_read_active")` consistently with `skills/deep-analysis/SKILL.md`, and `.evoontology/workload/questions.json` (`q1`–`q9`) must be sanitized of historical team names, match IDs, stale CIDs (`972`), and PascalCase ontology probe names.
- R4. Trajectory attestation gates in `skills/deep-analysis/references/03-裁决与交接.md`, `skills/recommendation/SKILL.md`, and `skills/post-review/references/03-巡检与Evo环境.md` must validate four black-box invariants on `.evoontology/trajectories/{evo_task_id}.json`:
  1. `status == "completed"` and `ontology_version` matches `.evoontology/active.json`;
  2. `semantic_calls` is non-empty, every call has `skipped == []` and no error, and all bookmakers in the active ontology roster are resolved;
  3. `len(constraints_checked) == constraints_total`, `constraints_failed == []`, and `constraints_source` is valid (`"browse_semantics"` when `resolve_truncated == true`);
  4. All grounded SQL evidence queries covering the 7 final tables are executed with `ok == true`, `truncated == false`, `len(errors) == 0`, and no flat `LIMIT` truncation.

**Automated SSOT Contract Guard**

- R5. `skills/match-scraper/tests/test_downstream_contract.py` must fail if any tracked Markdown file (`AGENTS.md`, `README.md`, `STRATEGY.md`, `skills/**/*.md` outside `wiki/raw/papers/`) contains forbidden ontology internal symbol prefixes (`term_`, `map_`, `constraint_`, `con_`, `ev_sql_`, `ev_cid_dict`), PascalCase ontology probe IDs, hardcoded version strings (`ontology_v\d+` outside `AGENTS.md:134` constitutional note), or hardcoded batch/object count phrases (`8 批次`, `5 批次`, `5 批核销`, `3 批概念`, `5 批机构`, `10 个 Mapping`), and must dynamically assert `len(mappings) > 0` on `.evoontology/versions/<active>/mappings.json` without hardcoding `10`.

### Acceptance Examples

- AE1. **Covers R1, R4, R5.** Given `.evoontology/` is promoted from `ontology_v4` to `ontology_v5` with 24 Terms, 23 Constraints, and 9 `ev_sql_*` queries, when `python -m unittest skills/match-scraper/tests/test_downstream_contract.py -v` and `skill-validator check` run without modifying any `.md` file, then all contract tests and validators pass with zero errors.
- AE2. **Covers R2, R3, R5.** Given a contributor adds `ev_sql_01_fundamentals`, `term_bookmaker`, or `8 批次` into `skills/recommendation/SKILL.md` or `skills/deep-analysis/references/02-三盘定价.md`, when `test_downstream_contract.py` runs, then the test fails and names the file and leaked token.

### Scope Boundaries

- **In scope:** Repository Markdown files (`AGENTS.md`, `README.md`, `skills/deep-analysis/**`, `skills/recommendation/**`, `skills/post-review/**`, `skills/match-scraper/**`) and `skills/match-scraper/tests/test_downstream_contract.py`.
- **Out of scope (deferred):** Host-global legacy skill files outside the repository (`~/.hermes/skills/pansuan-workflow/`) and changes to `.evoontology/versions/ontology_v4/*.json` content itself.

---

## Planning Contract

### Context & Research

#### Relevant Code and Patterns

- `skills/match-scraper/tests/test_downstream_contract.py`:
  - `DownstreamContractTest.test_all_skill_markdowns_and_memory_ban_legacy_tokens` (lines 47–56) scans `SKILL_MDS` against `FORBIDDEN_READ_TOKENS`.
  - `DownstreamContractTest.test_single_canonical_owner_for_evo_batches_and_table_headers` (lines 57–90) currently checks that only `skills/deep-analysis/references/01-看数与物理基准.md` contains `"批次 A1"` or `"批次 B1"`.
  - `DownstreamContractTest.test_skill_routers_stay_thin` (lines 91–95) enforces router line-count caps (`AGENTS.md <= 270`, `match-scraper/SKILL.md <= 225`, `deep-analysis/SKILL.md <= 200`, `recommendation/SKILL.md <= 200`, `post-review/SKILL.md <= 160`).
- `skills/deep-analysis/references/01-看数与物理基准.md`:
  - Lines 15–85 define `§1.2 官方 MCP 语义导航与 Task 轨迹`, `§1.3 本体约束`, and `§1.4 物理数据查询`, currently embedding 31 unique ontology IDs and fixed batch counts (`8 批次`, `批次 A1–A3`, `批次 B1–B5`).
  - Lines 98–99, 114, 125, 129, 194–211 reference `term_bookmaker`, `constraint_euro_cids`, `map_lineup`, `map_injury`, `ev_sql_*`, and 8 PascalCase probe names.
- `skills/deep-analysis/references/02-三盘定价.md`:
  - Lines 14–21, 157, 262–264, 357–365 reference `map_asian_handicap`, `map_ah_movement`, `term_bookmaker`, `ev_sql_03..07`, and PascalCase probe names (`AH_Opening_To_Live_Trajectory`, `HeadFake_Surge`, `Euro_Asia_Divergence`, `Sporttery_Pinnacle_Scissors`, `Sentinel_Defense`, `OU_AH_Three_Market_CrossCheck`, `OU_Cap_Squeeze`, `Draw_Space_Tension_Sensor`).
- `skills/deep-analysis/references/03-裁决与交接.md`:
  - Lines 17–22, 100, 193–204, 289, 380–395 reference `ev_sql_01..08`, `map_lineup`, `map_injury`, `Draw_Space_Tension_Sensor`, `ontology_v4`, `constraint_*`, and `con_seven_tables_zero_limit`.
- `skills/deep-analysis/SKILL.md` (lines 13, 26, 85), `skills/deep-analysis/wiki/playbooks/03-price-over-handicap.md` (line 36), `05-draw-compression-lock.md` (line 43), `06-ou-handicap-divergence.md` (line 36), `09-crushing-vig-suppression.md` (lines 39, 41):
  - Reference `term_bookmaker`, `ev_sql_01_fundamentals`, `ev_sql_07_ou_moves`, and PascalCase probe names.
- `README.md` (lines 127, 169, 323), `skills/match-scraper/references/ingest-contract.md` (line 57), `skills/post-review/references/01-论文与庄家复盘.md` (lines 110, 126), `skills/post-review/references/03-巡检与Evo环境.md` (lines 97, 124), and `skills/recommendation/SKILL.md` (line 123):
  - Reference `8 批次`, `3 批全维概念`, `5 批法定`, `term_bookmaker`, `term_time_window_dynamics`, `term_injury`, `ev_sql_01_fundamentals`, `ev_sql_07_ou_moves`, `ontology_v4`, and PascalCase probe names.

#### Institutional Learnings

- Follow `review-skill/references/ontology-mcp-backed-skill.md`: runtime analysis skills must never paste the ontology catalog or hardcode constraint/evidence IDs; instead they use a short read gate (`browse_semantics` -> batched `resolve_ontology_task` with `maxItems <= 5` -> `execute_ontology_query` -> `finish_ontology_task`).
- Preserve all router line-count caps in `test_downstream_contract.py` (`ROUTER_CAPS`) and OKF v0.2 wiki invariants (`test_wiki_okf_v02_conformance`).

### Key Technical Decisions

- **Replace the `批次 A1 / 批次 B1` single-owner test with a canonical Dynamic Read Gate ownership test + global SSOT regex guard**:
  - *Rationale*: `01-看数与物理基准.md` remains the sole canonical owner of the detailed MCP read gate (`resolve_ontology_task(task_id, mentions=[...])` batching rules), while a new regex assertion in `test_downstream_contract.py` bans internal ontology symbol prefixes (`term_`, `map_`, `constraint_`, `con_`, `ev_sql_`, `ev_cid_dict`), PascalCase probe IDs, hardcoded version strings (`ontology_v\d+`), and hardcoded batch/object count phrases across `AGENTS.md`, `README.md`, and all `skills/**/*.md` (excluding `wiki/raw/papers/`).
- **Use neutral schema placeholders in `03-裁决与交接.md` YAML examples**:
  - *Rationale*: Replacing `ontology_version: "ontology_v4"` and `constraints_checked: ["constraint_..."]` with `ontology_version: "<active_version>"` and `constraints_checked: ["<block_constraint_id>"]` allows the test suite to enforce a zero-exception regex ban across every Markdown file without file-level carve-outs.

---

## System-Wide Impact

- **Interaction graph:** `deep-analysis` produces `.evoontology/trajectories/{evo_task_id}.json` and `announce.memory_summary.data_ref`; `recommendation` and `post-review` verify `data_ref` against the trajectory file and `.evoontology/active.json`. Removing hardcoded symbol names from both sides leaves the runtime JSON fields (`ontology_version`, `evo_task_id`, `constraints_checked`, `constraints_total`, `constraints_failed`, `constraints_source`, `resolve_truncated`, `truncated_events`, `events_count`, `semantic_calls_count`, `roster_target`, `resolved_count`, `euro_coverage`, `seven_tables_zero_truncation`) completely unchanged.
- **State lifecycle risks:** None. No database schemas (`data/pipeline.md`), `.evoontology/versions/ontology_v4/*.json` records, or runtime trajectories are mutated.
- **Unchanged invariants:**
  - The 7 final SQLite tables (`球队基本情况`, `欧指`, `欧指变盘`, `亚盘`, `亚盘变盘`, `大小球`, `大小球变盘`) and `ROUTER_CAPS` line limits remain untouched.
  - `skills/deep-analysis/wiki/` OKF v0.2 frontmatter, 8-row routing table in `wiki/index.md`, and 19 linked calibrated papers remain untouched.

---

## Implementation Units

- [x] **Unit 1: Add SSOT Regex Guards and Canonical Read-Gate Test in `test_downstream_contract.py` (TDD Red Phase)**

  **Goal:** Update `skills/match-scraper/tests/test_downstream_contract.py` first so it fails on every leaked ontology symbol, PascalCase probe ID, hardcoded version string, and static batch/object count across `AGENTS.md`, `README.md`, and `skills/**/*.md`.

  **Requirements:** R1, R2, R3, R4, R5

  **Dependencies:** None

  **Files:**
  - Modify: `skills/match-scraper/tests/test_downstream_contract.py`

  **Approach:**
  - Expand the scanned Markdown list or add `REPO_MDS = [ROOT / "AGENTS.md", ROOT / "README.md", *SKILL_MDS]`.
  - Add compiled regexes `FORBIDDEN_ONTOLOGY_SYMBOL_RE` (matching `\b(?:term_[a-z0-9_]+|map_[a-z0-9_]+|constraint_[a-z0-9_]+|con_[a-z0-9_]+|ev_sql_[a-z0-9_]+|ev_cid_dict|ontology_v\d+|Sporttery_Pinnacle_Scissors|AH_Opening_To_Live_Trajectory|Euro_AH_Conversion_Mirror|OU_AH_Three_Market_CrossCheck|Draw_Space_Tension_Sensor|Sentinel_Defense|Headfake_Surge|HeadFake_Surge|OU_Cap_Squeeze|Pinnacle_Anchor|Draw_Vacuum_Killer|Euro_Asia_Divergence|Egidi_Score_Reference|Sporttery_HAD_Squeeze|Retail_Sentiment_Radar)\b`) and `FORBIDDEN_ONTOLOGY_COUNT_RE` (matching `(?:[3578]\s*个?批次|[3578]\s*批(?:概念|机构|法定|全维)|10\s*个?\s*Mapping|21\s*个?\s*Term|20\s*条?\s*Constraint|22\s*条?\s*Evidence)`).
  - Update `test_single_canonical_owner_for_evo_batches_and_table_headers` so it asserts `01-看数与物理基准.md` is the sole canonical owner of the detailed `resolve_ontology_task(task_id, mentions=` read-gate specification instead of checking legacy `"批次 A1"` / `"批次 B1"`.
  - Run the test suite first to confirm the Red failure lists all remaining occurrences across the repository.

  **Verification:**
  - `python -m unittest skills/match-scraper/tests/test_downstream_contract.py -v` fails with explicit assertion messages pointing to the uncleaned Markdown files.

- [x] **Unit 2: Refactor `deep-analysis` (`SKILL.md`, `01-看数与物理基准.md`, `02-三盘定价.md`, `03-裁决与交接.md`, and `wiki/playbooks/*.md`)**

  **Goal:** Replace the copied ontology catalog and internal symbol IDs in `deep-analysis` with the dynamic MCP read gate in `01`, native Chinese domain rule names in `02` / `03` / `wiki/playbooks/`, and black-box trajectory attestation in `03`.

  **Requirements:** R1, R2, R4

  **Dependencies:** Unit 1

  **Files:**
  - Modify: `skills/deep-analysis/SKILL.md`
  - Modify: `skills/deep-analysis/references/01-看数与物理基准.md`
  - Modify: `skills/deep-analysis/references/02-三盘定价.md`
  - Modify: `skills/deep-analysis/references/03-裁决与交接.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/03-price-over-handicap.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/05-draw-compression-lock.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/06-ou-handicap-divergence.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/09-crushing-vig-suppression.md`

  **Approach:**
  - In `skills/deep-analysis/references/01-看数与物理基准.md`:
    - Rewrite `§1.2` to define the dynamic MCP protocol: call `browse_semantics(limit=6)` to inspect active concepts and bookmaker roster -> group natural-language concept aliases (keeping concise examples such as `"比赛信息"`, `"阵容"`, `"伤停"`, `"欧指"`, `"亚盘"`, `"大小球"`, `"变盘"`, `"做市商"`) and the active bookmaker roster into batches of `len(mentions) <= 5` for `resolve_ontology_task(task_id, mentions=[...])` -> assert `skipped == []` and zero errors.
    - Rewrite `§1.3` and `§1.4` to state the domain-level data integrity rules and the 8 analytical dimensions (比赛与阵容伤停基本面、欧指初即全景、亚盘初终总览、大小球初终总览、欧指全时序变盘、亚盘主盘关键帧变盘、大小球主盘关键帧变盘、临盘 6 小时极值折返) using the SQL templates dynamically returned by `resolve_ontology_task` / `browse_semantics`, with zero `term_*`, `map_*`, `constraint_*`, `con_*`, `ev_sql_*`, or PascalCase probe IDs.
    - Replace the 8 PascalCase probe names in `§2.0` and `map_lineup` / `map_injury` / `ev_sql_*` in `§3.5–3.6` with Chinese domain names (`平博低水测谎锚`、`临盘假摔诱买`、`平局真空收割`、`欧亚折合背离`、`体彩平博剪刀差`、`大小球卡口挤压`、`比分分布极端背离`、`体彩单固防平锁`).
  - In `skills/deep-analysis/SKILL.md`, `02-三盘定价.md`, `03-裁决与交接.md`, and `wiki/playbooks/03,05,06,09`:
    - Replace all `term_bookmaker`, `map_*`, `ev_sql_*`, `constraint_*`, `con_*`, `ontology_v4`, and PascalCase probe IDs with Chinese domain terms and neutral schema placeholders (`<active_version>`, `<block_constraint_id>`).
    - Keep `03-裁决与交接.md` trajectory gate anchored to the 4 black-box invariants (R4).

  **Verification:**
  - Zero matches for `FORBIDDEN_ONTOLOGY_SYMBOL_RE` and `FORBIDDEN_ONTOLOGY_COUNT_RE` across `skills/deep-analysis/**`.
  - `skill-validator check skills/deep-analysis` passes with 0 errors.

- [x] **Unit 3: Refactor Downstream Skills (`recommendation`, `post-review`, `match-scraper`), `README.md`, `STRATEGY.md`, and `.evoontology/workload/questions.json`**

  **Goal:** Remove all remaining ontology internal IDs and static batch/object counts from `recommendation`, `post-review`, `match-scraper`, `README.md`, and `STRATEGY.md`, align `01` `question_id` on `"q_match_read_active"`, and sanitize `.evoontology/workload/questions.json`.

  **Requirements:** R3, R4, R5

  **Dependencies:** Unit 2

  **Files:**
  - Modify: `README.md`
  - Modify: `STRATEGY.md`
  - Modify: `skills/recommendation/SKILL.md`
  - Modify: `skills/post-review/references/01-论文与庄家复盘.md`
  - Modify: `skills/post-review/references/03-巡检与Evo环境.md`
  - Modify: `skills/match-scraper/SKILL.md`
  - Modify: `skills/match-scraper/references/ingest-contract.md`
  - Modify: `.evoontology/workload/questions.json`

  **Approach:**
  - `README.md` & `STRATEGY.md`: replace `8 批次（3 批全维概念与跨市场机位 + 5 批法定 23 家做市商）`, `8 批 resolve_ontology_task`, and `5 批次原子核销` with dynamic batching (`按 tools.py maxItems <= 5 动态分批完成全维概念接地与法定做市商名册核销`).
  - `skills/recommendation/SKILL.md`: in `§3.4` item 5, remove `(尤其 term_time_window_dynamics 与 term_injury)` and keep the black-box check (`semantic_calls` non-empty, `skipped == []`, `len(constraints_checked) == constraints_total`, `constraints_failed == []`, `len(events) >= 7`, `truncated == false`, no flat `LIMIT`).
  - `skills/post-review/references/01-论文与庄家复盘.md` and `03-巡检与Evo环境.md`: remove `Sporttery_Pinnacle_Scissors`, `AH_Opening_To_Live_Trajectory`, `OU_Cap_Squeeze`, `term_bookmaker`, `ev_sql_01_fundamentals` ~ `ev_sql_07_ou_moves`, and `ontology_v4`, replacing them with Chinese domain terms and `.evoontology/active.json` dynamic references.
  - `skills/match-scraper/SKILL.md` (lines 34, 117) and `skills/match-scraper/references/ingest-contract.md` (line 57): remove `5 批核销` / `5-batch semantic reconciliation mappings ... (term_bookmaker)` and point to `.evoontology/active.json` active `terms.json` bookmaker roster.
  - `.evoontology/workload/questions.json`: generalize `q1`–`q9` to remove historical team names, match IDs, stale CID `972` (Pinnacle is `177/47`), hardcoded `23家`, and PascalCase ontology probe names (`Injury_Priced_In`, `HeadFake_Surge`).

  **Verification:**
  - `python -m unittest skills/match-scraper/tests/test_downstream_contract.py -v` passes 100%.
  - `skill-validator check` passes on `skills/deep-analysis`, `skills/recommendation`, `skills/post-review`, and `skills/match-scraper` with 0 errors.

---

## Verification Plan

1. **Automated SSOT & Downstream Contract Suite:**
   - Run `python -m unittest skills/match-scraper/tests/test_downstream_contract.py -v`
   - Expected: all tests pass (including `test_all_skill_markdowns_and_memory_ban_legacy_tokens`, `test_no_ontology_internal_symbols_or_static_counts_leaked`, `test_single_canonical_owner_for_evo_batches_and_table_headers`, `test_skill_routers_stay_thin`, `test_evo_mappings_point_to_final_tables_only`, and `test_wiki_okf_v02_conformance`).
2. **Official Skill Validator Check:**
   - Run `skill-validator check skills/deep-analysis`, `skill-validator check skills/recommendation`, `skill-validator check skills/post-review`, and `skill-validator check skills/match-scraper`.
   - Expected: 0 errors across all 4 skills.

### Sources / Research

- `ruc-datalab/EvoOntology` official repository (`USAGE.md`, `docs/architecture.md`, `evoontology/runtime/tools.py`, `benchmarks/bird/agent/prompt_manager.py`).
- Host reference `review-skill/references/ontology-mcp-backed-skill.md` (*Refactoring Ontology/MCP-Backed Skills*).
