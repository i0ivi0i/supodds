---
title: "EvoOntology Official Native Alignment and Zero-Coupling Architecture - Plan"
type: refactor
date: 2026-11-12
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# EvoOntology Official Native Alignment and Zero-Coupling Architecture - Plan

## Goal Capsule

- **Objective:** Eliminate `exec_command` context bloat, cross-harness subagent spinning, and slogan-style SQL checklist narration by aligning the football analysis system with the official `ruc-datalab/EvoOntology` native protocol and a strict zero-coupling, host-agnostic modular architecture.
- **Means:** Refactor `AGENTS.md`, `skills/deep-analysis/`, `skills/recommendation/`, `skills/post-review/`, and `.evoontology/` to rely exclusively on official EvoOntology MCP tools (`start_ontology_task`, `browse_semantics`, `resolve_ontology_task`, `execute_ontology_query`, `finish_ontology_task`, `ontology_workflow_status`, `validate_semantics`) without adding custom wrapper tools or hardcoded SQL templates inside the ontology store.
- **Authority:** Interactive execution after user approval; zero git commits or pushes without explicit command.
- **Execution Profile:** Standard multi-unit configuration, ontology, and skill-contract refactoring (`execution: code`).
- **Stop Conditions:** Stop if `validate_semantics` fails on the updated ontology version or if any rule violates the H2 anti-overfitting / no-magic-number / no-look-ahead invariants.
- **Completion Owner:** Primary session via `ce-work`.

---

## Product Contract

### Summary

This plan refactors the football odds deduction system into a pure, zero-coupling modular architecture that adheres strictly to the official `ruc-datalab/EvoOntology` specification, uses host-agnostic subagent routing (`N <= 2` inline, `N >= 3` native subagents), enforces per-match hot-memory streaming seal during deduction (analyzing and sealing one match at a time into `## 深度分析` before moving on), replaces shell-based trajectory file inspection with official MCP return receipts, and delivers clean, human-readable 7-column recommendation tables.

### Problem Frame

During multi-match analysis and delivery, four structural anti-patterns degraded token efficiency, memory freshness, cross-agent compatibility, and readability:

1. **Shell-based trajectory reading bloat (`exec_command` pollution):** Downstream gates in `skills/recommendation/SKILL.md` and `skills/post-review/SKILL.md` instructed the agent to inspect `.evoontology/trajectories/{task_id}.json` on disk. Because Windows hosts execute file reads via PowerShell `exec_command`, reading multi-match trajectory JSON files dumped tens of thousands of raw tokens into the main conversation context.
2. **Deviation from official `ruc-datalab/EvoOntology` design:** Official `build-ontology/SKILL.md` explicitly prohibits storing query-generation instructions or procedural SQL templates inside semantic objects (`Do not add query-generation instructions, SQL templates, procedural reasoning steps`). Storing nine giant SQL templates (`ev_sql_01`..`ev_sql_09`) in `.evoontology/versions/ontology_v6/evidence.json` and mandating repetitive checkpoint slogans in `skills/deep-analysis/SKILL.md` caused the agent to narrate internal plumbing ("9条零截断 SQL 已 100% 完成！") on every turn.
3. **Host-coupled orchestration and table-cell overflow:** `AGENTS.md` hardcoded a legacy host tool name (`delegate_task(tasks=[...])`), causing agents in Codex CLI and other harnesses to repeatedly probe or spin on subagent calls. Meanwhile, `skills/recommendation/SKILL.md` packed raw database column names and multi-clause machine tokens into Column 6 of the 7-column table, causing line breaks and visual corruption in terminal rendering.
4. **End-of-run batch backfill ("rummaging the trash can") instead of per-match hot sealing:** Assigning the persistence of all `N` contract cards (`## 深度分析`) to Stage 3 (`recommendation`) after all matches finished forced the model to reconstruct and patch hundreds of YAML lines at once after earlier match details had already faded or been compacted. This caused both patch timeouts and loss of first-hand micro-odds fidelity needed for next-day `post-review` attribution.

### Requirements

**Official EvoOntology Native Protocol Alignment**

- R1. All ontology reading, grounding, querying, and task closure must use the official `ruc-datalab/EvoOntology` MCP tools (`start_ontology_task`, `browse_semantics`, `resolve_ontology_task`, `execute_ontology_query`, `finish_ontology_task`, `ontology_workflow_status`, `validate_semantics`) with zero custom wrapper scripts or hand-rolled MCP glue tools.
- R2. The active ontology version under `.evoontology/versions/` must conform to official `ontology-schema.md` and `build-ontology/SKILL.md`: `evidence.json` and `mappings.json` must record genuine schema/data evidence and column semantics rather than procedural SQL template checklists.
- R3. Downstream trajectory attestation in `skills/recommendation/` and `skills/post-review/` must verify task completion using the structured in-memory receipt returned by `finish_ontology_task` and `ontology_workflow_status` (`task_status == "completed"`, `errors == []`, `final_answer.verdict == decision`), prohibiting `exec_command` or `Get-Content` reads of `.evoontology/trajectories/*.json` or `.evoontology/tasks/*.json`.

**Lightweight Host-Agnostic Routing and Context Isolation**

- R4. `AGENTS.md` must enforce a host-agnostic dispatch threshold: when the batch match count is `N <= 2`, the main session executes deduction inline silently; when `N >= 3`, the main session delegates per-match deduction to the current host's native subagent mechanism (up to 3 concurrent matches per batch) so each match's query payload stays isolated in its subagent context window.
- R5. `AGENTS.md` must remove hardcoded host-specific subagent function names (`delegate_task`) and move detailed domain formulas to their single canonical homes in `skills/deep-analysis/wiki/`.

**Silent Deduction and Human-Readable Delivery**

- R6. `skills/deep-analysis/` must execute EvoOntology grounding, SQLite read-only queries (`truncated: false`), and `devig_oo_epc_batch` silently in the background without printing intermediate SQL completion slogans to the user chat.
- R7. `skills/recommendation/SKILL.md` must enforce a strict human-readability contract on the 7-column table: Column 6 (`庄家诱盘破译`) must be a single-line, 60–90 character natural-language summary of the core market mechanism with zero newline characters (`\n`) and zero raw column-name assignments, while full four-tier bookmaker timestamps and metrics remain sealed in `announce.memory_summary`.
- R8. All changes must preserve the H2 anti-overfitting, no-magic-number, and no-look-ahead-bias invariants: no team names, match IDs, or single-match ad-hoc thresholds may enter `AGENTS.md` or `skills/`.
- R9. Stage 2 (`deep-analysis` / main-session single-writer) must enforce **Per-Match Hot-Memory Streaming Seal**: immediately after a match (or a completed subagent batch) finishes its 10-step deduction and `finish_ontology_task`, its `announce` (`comprehensive_assessment` + `memory_summary` contract card) must be atomically appended into `data/{销售日}/journal.md` under `## 深度分析` while the match's micro-evidence is fresh in context, leaving Stage 3 (`recommendation`) to perform lightweight assembly of `## 推荐` (7-column table + 2x1 parlays) without batch-backfilling contract cards at the end.

### Key Decisions

- **KD1. Official EvoOntology tools over custom wrapper tools** `(session-settled: user-directed — chosen over writing custom MCP wrapper tools: avoids hand-rolled glue code and follows ruc-datalab/EvoOntology native design)` — Governs R1, R2, R3.
- **KD2. Host-agnostic `N <= 2` inline / `N >= 3` native subagent dispatch** `(session-settled: user-directed — chosen over always-inline or hardcoded delegate_task: keeps the project portable across Codex CLI, Hermes, and Claude Code while isolating multi-match token payloads)` — Governs R4, R5.
- **KD3. Per-match hot-memory streaming seal during Stage 2 over end-of-run Stage 3 batch backfill** `(session-settled: user-directed — chosen over deferring all N contract cards to a single giant Stage 3 patch: preserves peak reasoning freshness for next-day post-review and eliminates giant-patch timeouts)` — Governs R9.

### Scope Boundaries

- **In scope:** Local EvoOntology package sync to upstream `4c33f9b`, official schema cleanup of `.evoontology/versions/` (`ontology_v7`), refactoring `AGENTS.md`, `skills/deep-analysis/`, `skills/recommendation/`, and `skills/post-review/` to align with the 6 agent-engineering principles (deterministic boundaries, lightweight routing, context isolation, proactive context acquisition, flat official tool usage, structured error recovery).
- **Out of scope:** Modifying `skills/match-scraper/scripts/ingest_spider.py` capture endpoints, changing `sports-math` OO-EPC convex optimization math, or altering the 19 academic papers in `skills/deep-analysis/wiki/`.

### Success Criteria

- Zero `exec_command` calls are used to read `.evoontology/trajectories/*.json` or `.evoontology/tasks/*.json` during Stage 2 deduction and Stage 3 recommendation delivery.
- Each match's contract card is sealed into `data/{销售日}/journal.md` (`## 深度分析`) immediately upon completing its deduction (per-match / per-batch streaming seal), never deferred to a giant end-of-run backfill.
- `validate_semantics` passes with zero errors or warnings on the active ontology version.
- `AGENTS.md` contains zero references to host-specific subagent APIs (`delegate_task`) and zero duplicated playbook threshold formulas.
- The 7-column recommendation table renders cleanly in a single pass with zero broken lines or raw code tokens.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Sync local EvoOntology runtime to upstream `4c33f9b` and publish clean `ontology_v7`** `(session-settled: user-directed — chosen over custom Python verification scripts: upstream 4af1e17/4c33f9b fixes mapping-targeted constraint resolution natively)` — Sync the local editable `evoontology` package install with upstream commit `4af1e17`/`4c33f9b` (`runtime.py` mapping-target constraint fix) and publish `.evoontology/versions/ontology_v7` via official `save_version` + `annotate_ontology_version` + `set_active_version`, replacing procedural SQL template strings in `mappings.json` and `evidence.json` with pure schema/value evidence and deterministic column semantics (Governs R1, R2).
- KTD2. **In-memory receipt attestation via `finish_ontology_task` and `ontology_workflow_status`** `(session-settled: user-directed — chosen over PowerShell JSON file inspection: eliminates 20k+ token trajectory file reads in main context)` — `finish_ontology_task` in `evoontology/workflow.py` already validates that `task_status == "running"`, checks `native_tool_calls` for non-error execution, persists the trajectory, and returns the complete task dictionary (`task_id`, `ontology_version`, `task_status`, `events` count, `errors`, `final_answer`). `skills/recommendation/SKILL.md` and `skills/post-review/SKILL.md` will attest task integrity directly from this returned receipt and `ontology_workflow_status`, forbidding shell reads of `.evoontology/trajectories/*.json` (Governs R1, R3).
- KTD3. **Two-tier presentation lens between `announce.memory_summary` and the 7-column table** — Keep full quantitative four-timepoint coordinates (`t0`, `t_ext1`, `t_ext2`, `t_latest`, `delta_w_late`, `delta_over_late`) inside `announce.memory_summary` written to `data/{销售日}/journal.md`, while restricting Column 6 of the user-facing 7-column table in `skills/recommendation/SKILL.md` to a single-line 60–90 character plain-Chinese synthesis without backticked `列名=值` pairs or embedded newlines (Governs R6, R7).
- KTD4. **Incremental per-match streaming seal (`## 深度分析`) decoupled from final table assembly (`## 推荐`)** `(session-settled: user-directed — chosen over monolithic end-of-run Stage 3 patching: locks in hot per-match reasoning immediately and keeps patches small and atomic)` — In `AGENTS.md` (§2.3), `skills/deep-analysis/SKILL.md` (Station 5), and `skills/recommendation/SKILL.md` (§0 & §3.2), move the persistence of `## 深度分析` from a monolithic Stage 3 batch write to an incremental per-match (for `N <= 2` inline) or per-batch (immediately upon each `<= 3` subagent batch return for `N >= 3`) append by the single-writer main session. When Stage 3 (`recommendation`) starts, all `N` contract cards are already sealed on disk in `data/{销售日}/journal.md`, so `recommendation` only verifies `Count(已封存契约卡) == N` and appends `## 推荐` (Governs R9).

### High-Level Technical Design

*Directional architectural guidance only; not implementation code.*

```mermaid
flowchart TB
  User[User Request] --> Router[AGENTS.md Lightweight Router]
  Router -->|N <= 2 matches| Inline[Main Session Silent Deduction]
  Router -->|N >= 3 matches| Subagents[Host-Native Parallel Subagents <= 3/batch]
  Inline --> Evo[Official EvoOntology MCP: start / browse / resolve / execute / finish]
  Subagents --> Evo
  Evo -->|Per-Match / Per-Batch Hot Seal| HotSeal[Main Session Immediately Appends to journal.md ## 深度分析]
  HotSeal -->|All N Cards Already Sealed| Rec[recommendation Skill: Zero-Shell Attestation + Table Assembly]
  Rec -->|Append ## 推荐| Journal[data/YYYY-MM-DD/journal.md]
  Rec -->|Clean 7-Column Table + 2x1| Output[User Terminal View]
```

---

## Implementation Units

### U1. Upstream Runtime Sync and Schema-Pure `ontology_v7` Publication

- **Goal:** Align `.evoontology/` with official `ruc-datalab/EvoOntology` `ontology-schema.md` and `build-ontology/SKILL.md` by removing procedural SQL template instructions from `mappings.json` and `evidence.json` and ensuring mapping-targeted constraints resolve natively.
- **Requirements:** R1, R2, R8 (per KD1, KTD1).
- **Dependencies:** None.
- **Files:**
  - `.evoontology/versions/ontology_v7/terms.json`
  - `.evoontology/versions/ontology_v7/mappings.json`
  - `.evoontology/versions/ontology_v7/relations.json`
  - `.evoontology/versions/ontology_v7/constraints.json`
  - `.evoontology/versions/ontology_v7/evidence.json`
  - `.evoontology/reports/ontology_v7.json`
  - `.evoontology/active.json`
- **Approach:**
  - Verify that the local `evoontology` package includes the upstream `runtime.py` mapping-target constraint resolution fix (`c.target in targets` for both term IDs and mapping IDs).
  - Use official MCP tools (`save_version`, `annotate_ontology_version`, `set_active_version`, `validate_semantics`) to publish `ontology_v7`, where `mappings.json` describes table/column grain and semantic filters without `标准查询模板见 SQL-0X` procedural directives, and `evidence.json` contains genuine schema and value verification records rather than mandatory query templates.
  - Ensure `constraints.json` carries concise `trigger_keywords` for runtime discovery via `browse_semantics(kind="constraint")` and `resolve_ontology_task`.
- **Test Scenarios:**
  - **Happy path:** Call `validate_semantics(workspace="...", version="ontology_v7")` and confirm `ok: true` with zero schema or cross-reference errors.
  - **Grounding parity:** Call `browse_semantics(kind="constraint", query="欧指 亚盘 大小球 变盘 伤停")` and `resolve_ontology_task` on a test task to confirm all 7 tables and active constraints return with `skipped: []`.
- **Verification:** `validate_semantics` returns `valid: true` and `.evoontology/active.json` points to `ontology_v7`.

### U2. `AGENTS.md` Lightweight Host-Agnostic Router Refactoring

- **Goal:** Slim `AGENTS.md` into a pure, host-agnostic central router that enforces deterministic gates, `N <= 2` / `N >= 3` context isolation, and Stage 2 per-match hot-memory streaming seal without hardcoded host tool names or duplicated domain formulas.
- **Requirements:** R4, R5, R8, R9 (per KD2, KD3, KTD4).
- **Dependencies:** U1.
- **Files:**
  - `AGENTS.md`
- **Approach:**
  - Replace `每批只发一个 delegate_task(tasks=[...])` in Section 3 (`三、工位与调度`) with the host-agnostic dispatch contract: when `N <= 2`, execute silently in the main session; when `N >= 3`, use the active host's native subagent mechanism (up to 3 single-match subagents per batch) with isolated contexts, returning only the structured `announce` contract card to the single-writer main session.
  - Update Section 2.3 (`推演态四阶段`) so Stage 2 (`纯逻辑推演`) explicitly mandates **边推演边热封存（Per-Match / Per-Batch Streaming Seal）**: as soon as each match (inline) or each batch (subagents) finishes `finish_ontology_task`, the single-writer main session immediately appends that match's `announce` into `data/{销售日}/journal.md` under `## 深度分析` while memory is fresh; Stage 3 (`交付与封存`) then verifies `Count(已封存契约卡) == N` and appends `## 推荐` (7-column table + 2x1).
  - Add the 6 agent-engineering principles (deterministic boundary before LLM, lightweight routing, subagent context isolation, proactive tool grounding, flat official MCP calls, structured error recovery) to Section 3/4.
  - Replace inline domain threshold explanations in Section 5.3 with single-direction pointers to `skills/deep-analysis/wiki/`.
- **Test Scenarios:**
  - **Zero host lock-in:** Search `AGENTS.md` for `delegate_task` and confirm 0 matches.
  - **Threshold and hot-seal clarity:** Verify Section 2.3 and Section 3 explicitly define `N <= 2` inline execution, `N >= 3` parallel subagent isolation, and immediate per-match/per-batch hot sealing of `## 深度分析` prior to Stage 3.
- **Verification:** `AGENTS.md` passes structural and SSOT check with zero hardcoded host-private tool names.

### U3. Official Native Protocol & Silent Deduction in `skills/deep-analysis/`

- **Goal:** Refactor `skills/deep-analysis/` so the agent uses EvoOntology's native `start_ontology_task -> browse_semantics -> resolve_ontology_task -> execute_ontology_query -> finish_ontology_task` loop silently without slogan narration or shell reads, and hands off each match immediately for hot sealing.
- **Requirements:** R1, R3, R6, R8, R9 (per KD1, KD3, KTD1, KTD2, KTD4).
- **Dependencies:** U1.
- **Files:**
  - `skills/deep-analysis/SKILL.md`
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
- **Approach:**
  - Update `skills/deep-analysis/SKILL.md` and `references/01-看数与物理基准.md` to follow the official `ontology-interaction-protocol.md`: ground concepts via `browse_semantics` and `resolve_ontology_task`, query the 7 tables via `execute_ontology_query` ensuring `result.truncated == false` on every query (using window-function aggregation for movement tables so rows stay `<= 100`), and run a single `devig_oo_epc_batch` call.
  - Remove the requirement to announce intermediate SQL template counts in user-facing messages; mandate silent background data collection and structured error self-healing (if `execute_ontology_query` returns `error: true` or `truncated: true`, refine the SQL query and retry with a new `event_id`).
  - In Station 5 (`交接`), specify that upon completing `finish_ontology_task` for a match, the resulting `announce` is immediately sealed into `data/{销售日}/journal.md` (`## 深度分析`) by the main session (per-match for inline, per-batch for subagents) before starting the next match/batch, eliminating end-of-run batch reconstruction.
  - Simplify `data_ref` in `references/03-裁决与交接.md` to record official EvoOntology task provenance (`ontology_version`, `evo_task_id`, `db_path`, `db_sha256`, `odds_cutoff`, `devig`, `euro_coverage`, `seven_tables_zero_truncation`) without bloated manual counter bookkeeping.
- **Test Scenarios:**
  - **Silent execution:** Verify `SKILL.md` explicitly forbids narrating internal SQL step completion in chat.
  - **Structured error recovery:** Verify `01-看数与物理基准.md` specifies automatic parameter/query correction when `execute_ontology_query` or `devig_oo_epc_batch` returns an error or `truncated: true`.
- **Verification:** All cross-references across `skills/deep-analysis/SKILL.md` and `references/01..03.md` are consistent and contain zero references to reading `.evoontology/trajectories/*.json` via shell.

### U4. Zero-Shell Trajectory Attestation and Clean 7-Column Table in `recommendation` & `post-review`

- **Goal:** Eliminate `exec_command` trajectory JSON reads in Stage 3 delivery and post-match review, and enforce a clean, single-line human-readable 7-column recommendation table.
- **Requirements:** R3, R7, R8, R9 (per KD1, KD3, KTD2, KTD3, KTD4).
- **Dependencies:** U3.
- **Files:**
  - `skills/recommendation/SKILL.md`
  - `skills/post-review/SKILL.md`
  - `skills/post-review/references/03-巡检与Evo环境.md`
  - `data/2026-11-12/journal.md`
- **Approach:**
  - In `skills/recommendation/SKILL.md` (§0 & §3.2) and `skills/post-review/SKILL.md` (§1), replace disk-based inspection of `.evoontology/trajectories/{evo_task_id}.json` with official MCP attestation using the `finish_ontology_task` return receipt and `ontology_workflow_status(workspace="...")` (`completed_tasks`, `running_tasks == []`), strictly forbidding `exec_command` / `Get-Content` on `.evoontology/` JSON files.
  - Update `skills/recommendation/SKILL.md` (§0 & §3.2) so that `## 深度分析` contract cards are verified as already incrementally sealed during Stage 2 (`Count(已封存契约卡) == N`), and `recommendation` only performs lightweight verification and appends `## 推荐` (7-column table + 2x1 parlays + `paper-application`).
  - In `skills/recommendation/SKILL.md` (§2 & §4.2), update Column 6 (`庄家诱盘破译`) formatting rules: require a concise 60–90 character plain-Chinese summary with zero newline characters and zero backticked `列名=值` code tokens, keeping the table visually aligned for human reading while preserving detailed four-tier metrics in `announce.memory_summary`.
  - Incrementally seal tonight's 6 analyzed matches (`2981457`, `2981555`, `2981556`, `2981558`, `2981460`, `2981459`) one by one into `data/2026-11-12/journal.md` (`## 深度分析`) followed by `## 推荐` under the clean format, and refresh the Graphify knowledge graph.
- **Test Scenarios:**
  - **Zero-shell attestation:** Search `skills/recommendation/SKILL.md` and `skills/post-review/` for `.evoontology/trajectories/` file-read instructions and confirm they are replaced by `finish_ontology_task` / `ontology_workflow_status` MCP checks.
  - **Table rendering integrity:** Verify `data/2026-11-12/journal.md` contains all 6 contract cards under `## 深度分析` and a 6-row 7-column table under `## 推荐` with zero mid-row line breaks.
- **Verification:** `data/2026-11-12/journal.md` passes `Count(进货) == Count(契约卡) == Count(交付行) == 6` and `validate_semantics` + Graphify sync succeed.

---

## Verification Contract

| Check | Tool / Command | Applies To | Pass Signal |
| :--- | :--- | :--- | :--- |
| Ontology schema & reference validity | `mcp__evoontology__validate_semantics` on `.evoontology` | U1 | `valid: true`, 0 errors |
| Workflow status & zero running tasks | `mcp__evoontology__ontology_workflow_status` on `.evoontology` | U1, U3, U4 | `running_tasks: []`, active version `ontology_v7` |
| Host-agnostic router & zero shell trajectory reads | `rg "delegate_task|trajectories/.*\.json"` across `AGENTS.md` and `skills/` | U2, U3, U4 | 0 prohibited instructions |
| Today's journal 6-match seal & table integrity | Inspect `data/2026-11-12/journal.md` headings and table rows | U4 | 6 contract cards + 6 single-line table rows + 3 parlays |

---

## Definition of Done

- `ontology_v7` is published and active in `.evoontology/active.json`, passing official `validate_semantics` with zero procedural SQL templates stuffed into semantic mappings.
- `AGENTS.md` enforces the `N <= 2` inline / `N >= 3` host-native subagent dispatch rule and the 6 agent-engineering principles with zero host-specific tool names.
- `skills/deep-analysis/`, `skills/recommendation/`, and `skills/post-review/` complete task grounding and attestation purely through official EvoOntology MCP tools without `exec_command` reads of trajectory JSON files.
- `data/2026-11-12/journal.md` is atomically sealed with tonight's 6 contract cards and the clean, human-readable 7-column table.
