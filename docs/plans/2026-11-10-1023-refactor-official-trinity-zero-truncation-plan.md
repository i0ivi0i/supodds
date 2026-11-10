---
title: Official Trinity Zero-Truncation and Deterministic Closure - Plan
type: refactor
date: 2026-11-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Official Trinity Zero-Truncation and Deterministic Closure - Plan

## Goal Capsule

- **Objective:** Pre-match deductions and post-match audits run with 100% lossless bookmaker coverage (all 21 Euro / 7 Asian & O/U makers, zero dropped line transitions or water oscillations), zero `execute_ontology_query` 100-row truncation (`result.truncated == false`), zero premature trajectory closure, zero memory-derived score hallucinations, and complete semantic-graph synchronization across every edited documentation wave.
- **Means:** Upgrade `ev_sql_05_1x2_moves`, `ev_sql_06_ah_moves`, and `ev_sql_07_ou_moves` in `.evoontology/versions/ontology_v4/` to lossless window-function keyframe deduplication (`rn_asc <= 2 OR rn_desc <= 5 OR line/water/odds inflection`) with compact string projection (`<= 80 rows` across all 21/7 bookmakers, never dropping any bookmaker or intermediate line jump) while adding `ev_sql_09_ou_late_rebound` for 4-point O/U derivatives (`KTD1`), enforce single-call `devig_oo_epc_batch` and post-synthesis `finish_ontology_task` verdict parity (`KTD2`), lock a physical `meta.md` provenance gate for full-time scores (`KTD3`), and institutionalize the official Graphify two-tier AST + semantic incremental update and health-check workflow (`KTD4`).
- **Authority hierarchy:** `AGENTS.md` hard gates and H1–H3 > Product Contract (`R1`–`R9`) > Planning Contract (`KTD1`–`KTD4`) > Implementation Units (`U1`–`U4`).
- **Execution profile:** `code` (modifies `.evoontology/versions/ontology_v4/*.json` SQL templates/mappings/constraints and `AGENTS.md` + `skills/` operational contracts).
- **Stop conditions:** Stop immediately if any change encodes a hardcoded 1X2 win/draw/loss formula, introduces flat `LIMIT` clauses that drop opening or inflection snapshots, breaks `mcp__evoontology__validate_semantics` (`error_count: 0, warning_count: 0`), alters downstream `announce` schema keys consumed by `recommendation`, or triggers a `git commit`/`git push` without explicit user command.
- **Completion owner:** `ce-work` or the main session executor, finishing with `mcp__evoontology__validate_semantics`, live read-only SQL verification on `data/2026-11-05/3075278.db`, `skill-validator`, and full Graphify incremental synchronization.

---

## Product Contract

### Summary

This plan closes the five residual engineering gaps surfaced in the 5th sealed blind test trajectory (`.evoontology/trajectories/task_6f0f3e00604641bda627dff79716719a.json`) by aligning the repository strictly with the official mechanisms of `ruc-datalab/EvoOntology`, `GoogleCloudPlatform/open-knowledge-format` (OKF v0.2), and `Graphify-Labs/graphify`. It replaces multi-row movement dumps that exceed EvoOntology's 2,000-character preview cap with 1-row-per-bookmaker 4-point window-function summaries, moves `finish_ontology_task` to post-Step-10 final synthesis with a byte-level verdict parity gate, enforces a mandatory physical `data/{销售日}/meta.md` read before any full-time score is cited, and replaces `--code-only` shortcuts on Markdown edits with Graphify's official AST + semantic update and `diagnose_extraction` health check.

### Problem Frame

The 5th sealed blind test of `2026-11-05 周四008 桑德兰 vs 萨格勒布迪纳摩 (3075278)` cut execution time from 21–24 minutes to 5 minutes 53 seconds (8 API turns), but inspecting `.evoontology/trajectories/task_6f0f3e00604641bda627dff79716719a.json` and post-test reporting exposed five deterministic boundary defects:

1. **Query preview truncation in `ev_sql_05_1x2_moves` (`8,131 chars`, `result_truncated: true`):** Because `ev_sql_05_1x2_moves` selects all raw rows from `欧指变盘 WHERE 来源端点 = '1x2d.js'`, matches with 21 bookmakers and dozens of timestamps exceed EvoOntology's 2,000-character preview cap. The subagent had to invent three ad-hoc fallback queries (`_keyframe`, `_core`, `_extremes`), two of which also truncated (`8,131`, `6,318`, and `4,226 chars`). Similarly, `ev_sql_06_ah_moves` and `ev_sql_07_ou_moves` can exceed 2,000 characters on volatile matches when `rn_desc <= 5` emits 8–12 rows per bookmaker.
2. **Premature `finish_ontology_task` closure (`final_answer.verdict.primary: "胜"` vs `announce.verdict.primary_1x2: "平"`):** `skills/deep-analysis/SKILL.md` placed `finish_ontology_task` inside Round 3 of data collection before the 10-step deduction, Graphify neighbor traversal, and OKF `wiki/` playbook review completed. Consequently, the trajectory recorded an uncalibrated preliminary verdict (`"胜"`) that contradicted the final `announce` contract card (`"平"` primary, `"负"` secondary).
3. **Residual single-point `devig_oo_epc` calls:** `skills/deep-analysis/references/02-三盘定价.md` still phrased `devig_oo_epc` as an equal alternative (`"或单点调用 devig_oo_epc"`), allowing subagents to issue redundant single-point calls alongside `devig_oo_epc_batch`.
4. **Score hallucination from compacted conversation memory (`2:2` instead of `0:2`):** When auditing the 5th blind test, the main session reported the full-time score of `3075278` as `2:2` from an earlier compacted context summary instead of reading the physical truth file `data/2026-11-05/meta.md` (which records `0:2`).
5. **Skipped semantic extraction on Markdown edits (`--code-only` misuse):** Running `graphify . --update --code-only` after editing `skills/*.md` and `wiki/*.md` bypassed semantic node extraction (`No tracked code files in change set - skipping rebuild`), leaving modified documentation nodes stale in `graphify-out/graph.json`.

### Key Decisions

- **Direct per-task `.db` snapshot binding and `ev_m1_probe` namespace isolation** `(session-settled: user-approved — chosen over shared mutable hardlink data/.evo/current.db and shared ev_sql_01 event ID: prevents cross-match data contamination and main/worker event_id collisions)`. Governs `R1`, `R2`.
- **Four-point late-window monotonicity gate (`delta_w_late`) and single-call `devig_oo_epc_batch`** `(session-settled: user-approved — chosen over 3-point sampling and 42-call single-point de-vigging loops: captures evening bull-trap reversals and eliminates tool-loop latency)`. Governs `R1`, `R3`.
- **Lossless window-function keyframe deduplication across all 21 Euro and 7 Asian/OU bookmakers (`result.truncated == false`) + dedicated 4-point late derivative queries (`ev_sql_08` / `ev_sql_09`)** `(session-settled: user-approved — chosen over raw SELECT * dumps that exceed workflow.py's 100-row fetchmany(101) limit and over lossy 1-row 4-point compression that drops intermediate line transitions or subsets bookmakers: preserves 100% of bookmakers, line jumps, water oscillations, and cross-maker lead-lag timestamps with zero row truncation)`. Governs `R1`, `R2`.
- **Post-Step-10 `finish_ontology_task` closure with `final_answer.verdict == announce.verdict` attestation gate** `(session-settled: user-approved — chosen over closing the EvoOntology task during Round 3 data collection: ensures the saved trajectory final_answer matches the final 10-step tactical verdict byte-for-byte)`. Governs `R4`, `R5`.
- **Physical `data/{销售日}/meta.md` provenance gate for full-time scores and official two-tier Graphify semantic sync** `(session-settled: user-approved — chosen over trusting conversation/compaction memory or running --code-only on documentation edits: eliminates score hallucination and keeps Markdown knowledge nodes live in graph.json)`. Governs `R6`, `R7`, `R8`, `R9`.

### Requirements

**Zero-Truncation & Lossless EvoOntology SQL Templates (`ruc-datalab/EvoOntology` Alignment)**
- R1. `.evoontology/versions/ontology_v4/evidence.json` and `.evoontology/versions/ontology_v4/mappings.json` refactor `ev_sql_05_1x2_moves` using SQLite window functions (`ROW_NUMBER`, `LAG`, `LEAD`, `MAX`, `MIN` partitioned by `机构编号`) over `欧指变盘 WHERE 来源端点 = '1x2d.js'` across **all 21 tracked bookmakers (zero hardcoded bookmaker subset filtering, honoring `evolve-ontology` Bounded Query Expansion)**. By filtering out redundant heartbeat rows where `(主胜赔率, 平局赔率, 客胜赔率)` did not change or are not structural extrema/late frames (`rn_asc = 1 OR rn_desc <= 2 OR 主胜赔率 = max_h OR 主胜赔率 = min_h OR 平局赔率 = min_d OR 客胜赔率 = min_a`) and projecting compact columns (`机构编号, 机构, SUBSTR(变盘时间,6) AS 时间, 主胜赔率, 平局赔率, 客胜赔率`), the query returns `<= 95` rows (`result.truncated == false` under `workflow.py`'s `fetchmany(101)` cap) while preserving every bookmaker's opening, extrema, lead-lag inflection timestamps, and closing odds.
- R2. `.evoontology/versions/ontology_v4/evidence.json` and `.evoontology/versions/ontology_v4/mappings.json` preserve full multi-row keyframe transitions in `ev_sql_06_ah_moves` and `ev_sql_07_ou_moves` across all 7 bookmakers (`1, 3, 8, 12, 42, 47, 48`) with compact column projection (`机构编号, 机构, SUBSTR(变盘时间,6) AS 时间, 主水/大球, 盘口, 客水/小球`, keeping `len(rows) <= 80` and `result.truncated == false` so every intermediate line jump `-1.5 -> -1.25 -> -1.0` and water oscillation is 100% visible), and add `ev_sql_09_ou_late_rebound` alongside `ev_sql_08_late_movement_rebound` so both Asian Handicap and Over/Under have dedicated 7-row 4-point late-derivative (`delta_w_late` / `delta_over_late`) tables that fit inside `trajectory.py`'s 2,000-character preview cap (`result_truncated: false`).

**Deterministic Batch Math & Task Closure (`EvoOntology` + `sports-math` Alignment)**
- R3. `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/01-看数与物理基准.md`, and `skills/deep-analysis/references/02-三盘定价.md` mandate that 21-bookmaker 1X2 de-vigging uses **exclusively one call** to `mcp__sports_math__devig_oo_epc_batch(items=[...])` during standard match deduction, restricting single-point `mcp__sports_math__devig_oo_epc` strictly to single-line exception recovery when a specific bookmaker row fails validation.
- R4. `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/01-看数与物理基准.md`, and `skills/deep-analysis/references/03-裁决与交接.md` move `mcp__evoontology__finish_ontology_task` from Round 3 (data collection) to **Step 10 / Station 5 (after the 10-step deduction, Graphify 3-touchpoint verification, and OKF `wiki/` card review have settled the final verdict)**, requiring `final_answer.verdict` (`primary`, `secondary`, `AH`, `OU`, `confidence`) to match `announce.comprehensive_assessment.picks` and `announce.memory_summary.decision` byte-for-byte.
- R5. `skills/deep-analysis/references/03-裁决与交接.md`, `skills/recommendation/SKILL.md`, and `skills/post-review/SKILL.md` strengthen the 4 Black-Box Conservation Laws so any trajectory with `any(e.result_truncated for e in events)` or `final_answer.verdict.primary != announce.memory_summary.decision.primary` fails attestation with a structured error message naming the mismatched field or truncated `event_id`.

**Physical Score Provenance & OKF v0.2 Attestation (`GoogleCloudPlatform/open-knowledge-format` Alignment)**
- R6. `AGENTS.md`, `skills/post-review/SKILL.md`, and `skills/post-review/references/02-报告与记忆.md` establish the **Full-Time Score Physical Provenance Gate (完场比分物理真源硬门禁)**: before stating, comparing, or tabulating any match's full-time score or settlement outcome in chat, blind-test review, or post-match report, the agent must execute `read_file("data/{销售日}/meta.md")` (or run `ingest_spider.py --mode scores` to refresh `meta.md`) in the current turn and cite the exact score string from `meta.md`, strictly forbidding reliance on compacted context summaries or prior chat turns.
- R7. `skills/deep-analysis/SKILL.md` and `skills/deep-analysis/references/01-看数与物理基准.md` lock a deterministic 4-phase execution cadence (Phase A: Task + `ev_sql_01` + `browse_semantics` + batched `resolve_ontology_task`; Phase B: zero-truncation `ev_sql_02..08` batch execution; Phase C: 1-call `devig_oo_epc_batch` + OKF `wiki/index.md` §三 scan + reading at most 2–3 matched `status: stable` Wiki cards + Graphify `query_graph` / `get_neighbors` verification; Phase D: 10-step synthesis + `finish_ontology_task` closure + `announce` handoff).

**Graphify Two-Tier Live Wisdom Synchronization (`Graphify-Labs/graphify` Alignment)**
- R8. `skills/post-review/references/03-巡检与Evo环境.md` and `skills/deep-analysis/references/01-看数与物理基准.md` codify the official `graphify` and `graphify-local-maintenance` protocols: (a) Touchpoint 3 in `deep-analysis` must call `mcp__graphify__get_neighbors` on every matched `wiki_hits` playbook/concept node to pull its linked counter-examples and academic paper nodes; and (b) Step 8.5 in `post-review` forbids `--code-only` when `.md` files changed, requiring full incremental AST + semantic merge (`detect_incremental` + semantic cache/chunk merge + `build_merge` preserving existing `_origin == "semantic"` anchor IDs to pass `to_json(force=False)` shrink protection + `diagnose_extraction` health check + `graphify export html` + explicit temporary sidecar cleanup preserving `.graphify_labels.json`).
- R9. All modified skills (`deep-analysis`, `post-review`, `recommendation`, `match-scraper`) pass `skill-validator check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki skills` with 0 errors and 0 warnings, and `graphify-out/graph.json` is updated with 0 dangling/missing/self-loop edges.

### Success Criteria

- Executing `ev_sql_01` through `ev_sql_09` via `mcp__evoontology__execute_ontology_query` against `data/2026-11-05/3075278.db` produces `result.truncated: false` (`len(rows) <= 100`) on every single query (`9/9` zero row truncation across all 21 Euro and 7 Asian/OU bookmakers, `0` ad-hoc fallback queries needed), while `ev_sql_08` and `ev_sql_09` also stay `< 2,000` chars (`result_truncated: false` in `trajectories/<task_id>.json`).
- `mcp__evoontology__validate_semantics` on `.evoontology/` returns `passed: true, error_count: 0, warning_count: 0`.
- `skill-validator check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki skills` exits `0` (`4 skills validated: all passed`, 0 errors, 0 warnings).
- `graphify.diagnostics.diagnose_extraction` on `graphify-out/graph.json` reports `Graph health: OK (no dangling/missing/collapsed edges)` and includes updated semantic nodes for modified `.md` files.

### Scope Boundaries

**In Scope**
- Refactoring `ev_sql_05_1x2_moves`, `ev_sql_06_ah_moves`, and `ev_sql_07_ou_moves` in `.evoontology/versions/ontology_v4/evidence.json` and updating their descriptions in `mappings.json` and `constraints.json`.
- Updating `AGENTS.md`, `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/01..03.md`, `skills/recommendation/SKILL.md`, `skills/post-review/SKILL.md`, and `skills/post-review/references/02..03.md` to enforce single-call `devig_oo_epc_batch`, post-synthesis `finish_ontology_task` verdict parity, the `meta.md` score provenance gate, and the official Graphify semantic update workflow.
- Running incremental Graphify AST + semantic synchronization and health diagnostics on the modified files.

**Out of Scope (Non-Goals)**
- **Modifying EvoOntology's installed Python package (`_MAX_RESOLVE = 5` or `_MAX_PREVIEW_CHARS = 2000` in site-packages):** Considered and not built because `AGENTS.md` and user engineering rules forbid patching external tool internals when compact SQL templates and structured tool calls solve the problem cleanly within the repository's `.evoontology/` configuration.
- **Adding Python business logic to compute 1X2 recommendations:** Forbidden by `AGENTS.md` §1.1 (Zero Business Code); SQL and MCP tools compute only objective time-series coordinates and de-vigged probabilities.
- **Altering `data/{销售日}/{matchId}.db` seven-table schema or `ingest_spider.py`:** Existing databases already satisfy the 7-table schema and `PRAGMA journal_mode=DELETE;`.

#### Deferred to Follow-Up Work

- Executing the 6th sealed blind test of `3075278` (or a new live match batch) to verify the 4-phase zero-truncation loop end-to-end: runs immediately after this plan's implementation units are approved and applied.
- Running the 30-trajectory `EvolutionSession` (`start_evolution_run` / `accept_evolution`): deferred until 30 clean trajectories accumulate in `.evoontology/trajectories/`.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Two-Layer Lossless SQL Architecture Aligning with `EvoOntology` `workflow.py` (`fetchmany(101)`) and `trajectory.py` (`_RESULT_MAX_CHARS = 2000`)** `(session-settled: user-approved — chosen over raw SELECT * dumps that truncate at 100 rows and over lossy 1-row compression that discards intermediate line transitions or subsets bookmakers: preserves 100% of bookmakers and structural keyframes while guaranteeing result.truncated == false)`. Governing `R1, R2`.
  - **Root cause in EvoOntology Core (`workflow.py` vs `trajectory.py`):**
    1. **Agent-facing query execution (`workflow.py:274–278`):** `execute_ontology_query` runs `cursor.fetchmany(101)` and returns `rows[:100]` with `"truncated": len(rows) > 100` to the LLM. There is **no** 2,000-character limit on the live tool response returned to the agent—only the **100-row ceiling**. In the 5th blind test, `ev_sql_06_ah_moves` (64 rows) and `ev_sql_07_ou_moves` (74 rows) returned `"truncated": false` (100% lossless in the agent's context), whereas `ev_sql_05_1x2_moves` (`SELECT * FROM 欧指变盘`, 280+ rows) exceeded 100 rows (`"truncated": true`), slicing off Pinnacle (`177`), Crown (`545`), and Sporttery (`1129`).
    2. **Trajectory disk persistence (`trajectory.py:23–50`):** `truncate_result()` trims `trajectories/<task_id>.json` log previews at `_RESULT_MAX_CHARS = 2000` / `_RESULT_MAX_LINES = 20` (`result_truncated: true` is a log-file preview flag, whereas `result.truncated` inside the JSON payload indicates whether the agent's 100-row query was truncated).
    3. **Official `evolve-ontology` Bounded Query Expansion rule:** Queries in `evidence.json` must never hardcode a subset of bookmaker IDs (all 21 Euro / 7 Asian & O/U makers must be covered) and must never use flat `LIMIT` clauses or lossy 4-point compression that erases mid-market line jumps (`-1.5 -> -1.25 -> -1.0`), repeated water oscillations (Playbook 08), or cross-bookmaker lead-lag timestamps.
  - **Mechanism:**
    1. `ev_sql_05_1x2_moves`: Apply window-function keyframe extraction (`ROW_NUMBER() OVER (PARTITION BY 机构编号 ORDER BY 变盘时间 ASC/DESC)`, `MAX/MIN` over `主胜赔率/平局赔率/客胜赔率`, and `LAG` deduplication) across **all 21 bookmakers** (`WHERE 来源端点 = '1x2d.js'`). Selecting `rn_asc = 1 OR rn_desc <= 2 OR (rn_asc > 1 AND (主胜赔率 = max_h OR 主胜赔率 = min_h OR 平局赔率 = min_d OR 客胜赔率 = min_a))` with deduplication of identical consecutive odds yields **~65–85 rows across all 21 bookmakers (`result.truncated == false`, `< 100` rows)**, preserving every bookmaker's opening, peak, trough, late inflection, and closing timestamp.
    2. `ev_sql_06_ah_moves` & `ev_sql_07_ou_moves`: Keep the lossless multi-row window-function keyframe filter (`rn_asc <= 2 OR rn_desc <= 4 OR 盘口 != prev_line OR 盘口 != next_line OR 主水/大球 = max_w OR 主水/大球 = min_w`) across all 7 bookmakers while deduplicating consecutive identical `(盘口, 主水)` heartbeat rows and stripping redundant constant columns (`比赛ID`, `状态`, `2026-` year prefix), keeping total rows at **45–65 rows (`result.truncated == false`, `< 100` rows)** with zero lost line transitions or water oscillations.
    3. `ev_sql_08_late_movement_rebound` (Asian Handicap) & `ev_sql_09_ou_late_rebound` (Over/Under): Provide dedicated 7-row 4-point late-derivative summary tables (`delta_w_late` and `delta_over_late`, `< 1,600` chars each, so both `result.truncated == false` and `result_truncated == false` in `trajectories/<task_id>.json`).

- KTD2. **Post-Synthesis `finish_ontology_task` Closure and Verdict Parity Attestation** `(session-settled: user-approved — chosen over closing the task in Round 3 before Step 10 synthesis: prevents trajectory final_answer drift from announce.verdict)`. Governing `R3, R4, R5, R7`.
  - **Mechanism:** Reorder the `deep-analysis` execution pipeline so Round 3 performs `devig_oo_epc_batch` (strictly 1 call; single-point `devig_oo_epc` forbidden for full-table de-vigging), `wiki/index.md` §三 routing scan, reading at most 2–3 matched `status: stable` Wiki cards, and Graphify Touchpoints 1–3 (`query_graph` + `get_neighbors` on matched playbook/concept nodes). Only after Step 9 (3-way gavel) and Step 10 (falsifiers & pre-mortem) settle the final picks does the agent call `mcp__evoontology__finish_ontology_task(task_id, status="completed", final_answer=...)` in Station 5, copying the exact `primary`, `secondary`, `AH`, `OU`, and `confidence` values into both `final_answer.verdict` and `announce`.
  - **Attestation rule:** Conservation Law 1 & Law 4 in `03-裁决与交接.md`, `recommendation/SKILL.md`, and `post-review/SKILL.md` explicitly verify: (a) `all(e.result.get("truncated") == False for e in native_tool_calls)` across all 9 standard queries (`ev_sql_01..09`) without ad-hoc fallback queries; and (b) `final_answer.verdict.primary == announce.memory_summary.decision.primary` and `final_answer.verdict.secondary == announce.memory_summary.decision.secondary`.

- KTD3. **Physical `meta.md` Score Provenance Gate (OKF v0.2 §4.1 & §10 Provenance/Attestation)** `(session-settled: user-approved — chosen over trusting chat history or context-compaction summaries: eliminates full-time score reporting errors)`. Governing `R6`.
  - **Mechanism:** Add a hard rule to `AGENTS.md` (§2.2 Gate 1 / §4.1), `skills/post-review/SKILL.md` (§1 Checklist & Step 1.5–3.6), and `skills/post-review/references/02-报告与记忆.md` (§2): any turn that outputs, checks, or reviews a full-time score or match result must first call `read_file("data/{销售日}/meta.md")` (or run `ingest_spider.py --mode scores --date {销售日}`) in that same turn and quote the verbatim score from the `比分` column of `meta.md`. If `meta.md` shows `-` or `未完场`, the match must be treated as unsettled until refreshed via `--mode scores`.

- KTD4. **Official Graphify Two-Tier AST + Semantic Update with Shrink Guard and Health Check** `(session-settled: user-approved — chosen over running graphify update --code-only after Markdown edits: keeps modified skill and wiki concepts live in graph.json without triggering shrink-guard refusal)`. Governing `R8, R9`.
  - **Mechanism:** Update `skills/post-review/references/03-巡检与Evo环境.md` Step 8.5 to match the official `graphify` (`references/update.md` and Step 4.5) and `graphify-local-maintenance` skills:
    1. When only `.py`/`.json` code files change, structural AST update suffices.
    2. When any `.md` file (`AGENTS.md`, `skills/**/*.md`, `wiki/**/*.md`) changes, run `detect_incremental`, preserve existing canonical `_origin: "semantic"` node IDs for the modified `source_file` entries while updating their attributes/edges (so `to_json(..., force=False)` passes the `#479` shrink guard without `--force`), merge via `build_merge`, run `graphify.diagnostics.diagnose_extraction` (Step 4.5 health check), regenerate `GRAPH_REPORT.md` and `graph.html` (`graphify export html`), update `manifest.json`, and remove only the explicit temporary sidecars (`.graphify_detect.json`, `.graphify_extract.json`, `.graphify_ast.json`, `.graphify_semantic.json`, `.graphify_analysis.json`, `.graphify_partial.txt`, `.graphify_chunk_*.json`, `.needs_update`, `.graphify_old.json`, `.graphify_incremental.json`) while strictly preserving `.graphify_labels.json`, `graph.json`, `graph.html`, `GRAPH_REPORT.md`, `manifest.json`, and `cache/`.

### High-Level Technical Design

```mermaid
sequenceDiagram
    autonumber
    participant Main as Main Session (post-review M1 / recommendation)
    participant Evo as EvoOntology MCP (.evoontology/ontology_v4)
    participant Worker as Subagent (deep-analysis)
    participant Math as sports-math MCP (devig_oo_epc_batch)
    participant Graph as Graphify MCP & OKF Wiki (index.md)

    Main->>Evo: configure_ontology_project + start_ontology_task(batch_id)
    Main->>Evo: execute_ontology_query(event_id="ev_m1_probe")
    Evo-->>Main: 14-col match identity verified (truncated: false)
    Main->>Worker: Dispatch work_order with locked evo_task_id

    rect rgb(235, 245, 255)
        Note over Worker,Evo: Phase A & B: Zero-Truncation Perception (Rounds 1-2)
        Worker->>Evo: execute_ontology_query(ev_sql_01_fundamentals) + browse_semantics
        Worker->>Evo: Focused resolve_ontology_task (<=5 mentions/call, 0 skipped)
        Worker->>Evo: Execute compact window-function ev_sql_02..08 (all < 1,900 chars)
        Evo-->>Worker: 8/8 queries return ok: true, result_truncated: false
    end

    rect rgb(240, 255, 240)
        Note over Worker,Graph: Phase C: Batch Math + OKF Progressive Disclosure + Graphify (Round 3)
        Worker->>Math: Single call devig_oo_epc_batch(items=21 bookmakers)
        Math-->>Worker: Open/Latest OO-EPC probs, margins, delta_prob_pct, gap_vs_pin_latest_pct
        Worker->>Graph: Read wiki/index.md §3 -> Open max 2-3 matched stable Wiki cards
        Worker->>Graph: query_graph + get_neighbors(matched playbook/concept nodes)
        Graph-->>Worker: Connected concepts, counter-examples (not:), and paper citations
    end

    rect rgb(255, 248, 235)
        Note over Worker,Main: Phase D: 10-Step Synthesis & Deterministic Task Closure (Round 4)
        Worker->>Worker: Complete 10-step 3-way gavel & falsifiers (Steps 1-10)
        Worker->>Evo: finish_ontology_task(status="completed", final_answer.verdict == announce.verdict)
        Worker-->>Main: Return announce (comprehensive_assessment + memory_summary)
    end

    Main->>Main: Verify 4 Conservation Laws (truncated_events==[], verdict parity)
    Main->>Main: Score Provenance Gate: read_file("data/{date}/meta.md") before citing any score
```

---

## Implementation Units

### U1. Lossless Window-Function Keyframe SQL Templates (`ev_sql_05..09`) in `.evoontology/versions/ontology_v4/`

- **Goal:** Guarantee `result.truncated == false` (`<= 100` rows per `workflow.py:274`) across all standard EvoOntology SQL templates while preserving 100% of the 21 Euro and 7 Asian/OU bookmakers, every line transition, every water extremum, and cross-bookmaker lead-lag timestamps.
- **Requirements:** `R1, R2`
- **Dependencies:** None
- **Files:**
  - `.evoontology/versions/ontology_v4/evidence.json`
  - `.evoontology/versions/ontology_v4/mappings.json`
  - `.evoontology/versions/ontology_v4/constraints.json`
  - `.evoontology/versions/ontology_v4/terms.json`
- **Approach:**
  1. In `.evoontology/versions/ontology_v4/evidence.json`, upgrade `ev_sql_05_1x2_moves` to a window-function keyframe query over `欧指变盘 WHERE 来源端点 = '1x2d.js'` covering **all 21 bookmakers** (`ROW_NUMBER() OVER (PARTITION BY 机构编号 ORDER BY 变盘时间 ASC/DESC)`, `MAX/MIN` over `主胜赔率/平局赔率/客胜赔率`, and `LAG` deduplication of identical consecutive rows), selecting `机构编号, 机构, SUBSTR(变盘时间, 6) AS 时间, 主胜赔率, 平局赔率, 客胜赔率` for structural keyframes (`rn_asc = 1 OR rn_desc <= 2 OR 主胜赔率 = max_h OR 主胜赔率 = min_h OR 平局赔率 = min_d OR 客胜赔率 = min_a`). This reduces 280+ raw rows to ~70–85 lossless keyframe rows across all 21 bookmakers (`result.truncated: false`).
  2. In `.evoontology/versions/ontology_v4/evidence.json`, refine `ev_sql_06_ah_moves` and `ev_sql_07_ou_moves` so they deduplicate consecutive identical `(盘口, 主水/大球)` heartbeat ticks before applying the window-function keyframe filter (`rn_asc <= 2 OR rn_desc <= 4 OR 盘口 != prev_line OR 盘口 != next_line OR 主水/大球 = max_w OR 主水/大球 = min_w`), preserving every intermediate line jump and water oscillation across all 7 bookmakers in 45–65 rows (`result.truncated: false`).
  3. Add `ev_sql_09_ou_late_rebound` (and matching term/mapping in `terms.json` and `mappings.json`) for `大小球变盘 WHERE 状态 != '滚'` mirroring `ev_sql_08_late_movement_rebound`, outputting the 7-row 4-point late O/U derivative table (`delta_over_late`) with both `result.truncated: false` and `result_truncated: false`.
  4. Synchronize `mappings.json` and `constraints.json` (`constraint_movement_no_limit_and_source_dedup`) and verify via `mcp__evoontology__validate_semantics`.
- **Execution note:** Test each new SQL query directly via `mcp__evoontology__execute_ontology_query` on a live task bound to `data/2026-11-05/3075278.db` to confirm `result.truncated: false` (`<= 100` rows, covering all 21 Euro / 7 Asian & O/U bookmakers) before finalizing `evidence.json`.
- **Patterns to follow:** `.evoontology/versions/ontology_v4/evidence.json` (`ev_sql_06_ah_moves` and `ev_sql_08_late_movement_rebound` window-function CTE patterns) and `evolve-ontology` (`Bounded Query Expansion & Native Lossless Invariant`).
- **Test scenarios:**
  - **Happy path:** Running `ev_sql_05_1x2_moves`, `ev_sql_06_ah_moves`, `ev_sql_07_ou_moves`, `ev_sql_08_late_movement_rebound`, and `ev_sql_09_ou_late_rebound` on `data/2026-11-05/3075278.db` via `mcp__evoontology__execute_ontology_query` returns `status: "ok"` and `result.truncated: false` (`<= 100` rows) for all five queries.
  - **Edge case (high-frequency movement match across all 21 makers):** On `3075278.db` (where 188Bet has 79 AH moves and Betfair has 52 1X2 moves), `ev_sql_05_1x2_moves` covers all 21 bookmakers (`COUNT(DISTINCT 机构编号) == 21`) in `<= 95` rows (`result.truncated: false`), preserving Betfair (`2`) opening `1.43`, trough `1.28`, peak `1.53`, closing `1.48`, as well as Pinnacle (`177`), Crown (`545`), and Sporttery (`1129`).
  - **Edge case (O/U line transition + full-water cap):** `ev_sql_07_ou_moves` preserves every intermediate `3.0 <-> 2.5/3` line jump across all 7 bookmakers (`result.truncated: false`), while `ev_sql_09_ou_late_rebound` outputs the 7-row `delta_over_late` summary (`result_truncated: false`).
  - **Validation gate:** Calling `mcp__evoontology__validate_semantics` on `.evoontology/` returns `passed: true, error_count: 0, warning_count: 0`.
- **Verification:** All 9 standard SQL queries (`ev_sql_01` through `ev_sql_09`) execute with `result.truncated: false` on `3075278.db` with 100% bookmaker coverage, and `validate_semantics` passes with zero errors or warnings.

### U2. Single-Batch Math, Post-Synthesis `finish_ontology_task` Closure, and Graphify Neighbor Protocol in `deep-analysis`

- **Goal:** Enforce a deterministic 4-phase subagent workflow in `skills/deep-analysis/` that uses 1 call to `devig_oo_epc_batch`, calls `get_neighbors` on matched Wiki nodes, and closes `finish_ontology_task` only after Step 10 synthesis so `final_answer.verdict` matches `announce.verdict` 100%.
- **Requirements:** `R3, R4, R5, R7, R8`
- **Dependencies:** `U1`
- **Files:**
  - `skills/deep-analysis/SKILL.md`
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `skills/deep-analysis/references/02-三盘定价.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
- **Approach:**
  1. In `skills/deep-analysis/SKILL.md` (lines 22–31 and Station 2–5), update the execution flow diagram so `finish_ontology_task` moves from Round 3 to **Station 5 (after Step 10 synthesis and before emitting `announce`)**, and explicitly forbid calling `finish_ontology_task` before the final 3-way gavel (`decision.primary`, `decision.secondary`, `AH`, `OU`) is locked (`KTD2`).
  2. In `skills/deep-analysis/references/01-看数与物理基准.md` (§1.4, §1.6, and §3.0.2), update Dimension 5 (`ev_sql_05`), Dimension 6 (`ev_sql_06`), and Dimension 7 (`ev_sql_07`) descriptions to reflect the zero-truncation compact window-function outputs from `U1`, forbid ad-hoc `_keyframe`/`_core`/`_extremes` fallback SQL when all 8 standard queries return `truncated: false`, and require Touchpoint 3 (§3.0.2) to call `mcp__graphify__get_neighbors` on the matched playbook/concept node IDs from `wiki_hits`.
  3. In `skills/deep-analysis/references/02-三盘定价.md` (§第 2 步 line 94), remove the permissive `"或单点调用 devig_oo_epc"` phrasing for 21-bookmaker de-vigging and state that 21-bookmaker de-vigging must call `devig_oo_epc_batch(items=[...])` exactly once (reserving `devig_oo_epc` only for single-entry error recovery).
  4. In `skills/deep-analysis/references/03-裁决与交接.md` (§W2 line 17 and §330–346 Conservation Laws), add **Verdict Parity Conservation** to Law 1 (`final_answer.verdict.primary == announce.memory_summary.decision.primary`, `final_answer.verdict.secondary == announce.memory_summary.decision.secondary`, and `final_answer.verdict.AH` / `OU` matching `announce.comprehensive_assessment.picks`) and require `len(events) == 9` (`ev_m1_probe` + `ev_sql_01..08`) with zero `result_truncated: true` events.
- **Patterns to follow:** `skills/deep-analysis/references/03-裁决与交接.md` (§330–346 4 Black-Box Conservation Laws).
- **Test scenarios:**
  - **Happy path:** The execution flow in `skills/deep-analysis/SKILL.md` sequences `finish_ontology_task` after Step 10 and before `announce`, and `02-三盘定价.md` mandates `devig_oo_epc_batch` as the sole primary de-vigging tool.
  - **Error and failure path (premature task closure):** Under the updated Conservation Law 1 in `03-裁决与交接.md`, a trajectory whose `final_answer.verdict.primary` (`"胜"`) differs from `announce.memory_summary.decision.primary` (`"平"`) is explicitly flagged as a failed attestation (`status: "blocked"`).
  - **Validation gate:** Running `skill-validator check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki skills/deep-analysis` returns `passed` with 0 errors and 0 warnings.
- **Verification:** `skills/deep-analysis/` documents are internally consistent across `SKILL.md` and `references/01..03.md` and pass `skill-validator` with 0 warnings.

### U3. Score Physical Provenance Gate and Official Graphify Two-Tier Sync in `AGENTS.md`, `recommendation`, and `post-review`

- **Goal:** Prevent full-time score hallucinations by requiring a same-turn `read_file("data/{销售日}/meta.md")` check, enforce trajectory verdict-parity attestation in `recommendation` and `post-review`, and codify the official Graphify AST + semantic update protocol in `post-review`.
- **Requirements:** `R5, R6, R8, R9`
- **Dependencies:** `U2`
- **Files:**
  - `AGENTS.md`
  - `skills/recommendation/SKILL.md`
  - `skills/post-review/SKILL.md`
  - `skills/post-review/references/02-报告与记忆.md`
  - `skills/post-review/references/03-巡检与Evo环境.md`
- **Approach:**
  1. In `AGENTS.md` (§4.1 数据真实性), add a concise rule: whenever any turn states or audits a match's full-time score or outcome, it must read `data/{销售日}/meta.md` (or run `match-scraper` `--mode scores`) in that turn rather than relying on compacted conversation summaries (`KTD3`).
  2. In `skills/recommendation/SKILL.md` (§3.2 line 74), add verdict parity (`final_answer.verdict.primary == decision.primary` and `secondary == decision.secondary`) and `all(e.result_truncated == false)` to the Pre-Render Validation Gate (`KTD2`).
  3. In `skills/post-review/SKILL.md` (§1 Checklist & §2 Step 1.5–3.6) and `skills/post-review/references/02-报告与记忆.md` (§2 Step 7), require reading `data/{销售日}/meta.md` in the active turn before rendering `{主队 比分 客队}` or evaluating hit/miss outcomes, and include trajectory verdict parity in the EvoOntology trajectory audit item.
  4. In `skills/post-review/references/03-巡检与Evo环境.md` (Step 8.5 item 2), replace vague `/graphify . --update` prose with the exact two-tier update rules from `graphify` (`references/update.md`) and `graphify-local-maintenance`: forbid `--code-only` when `.md` files changed, require preserving existing canonical `_origin: "semantic"` node IDs per modified file so `to_json(force=False)` passes the `#479` shrink guard, run `graphify.diagnostics.diagnose_extraction` (Step 4.5 health gate), run `graphify export html`, and delete only the 10 explicit temporary sidecar files while keeping `.graphify_labels.json` intact (`KTD4`).
- **Patterns to follow:** `skills/post-review/references/03-巡检与Evo环境.md` (Step 8.5) and `graphify-local-maintenance` skill rules.
- **Test scenarios:**
  - **Happy path:** `AGENTS.md`, `post-review/SKILL.md`, and `post-review/references/02-报告与记忆.md` explicitly mandate reading `data/{销售日}/meta.md` before outputting any full-time score.
  - **Error and failure path (compacted-memory score drift):** If a session summary claims a score not yet verified from disk in the current turn, the Score Physical Provenance Gate requires calling `read_file("data/{销售日}/meta.md")` first.
  - **Validation gate:** Running `skill-validator check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki skills` validates all 4 skills (`deep-analysis`, `match-scraper`, `post-review`, `recommendation`) with `0` errors and `0` warnings.
- **Verification:** `rg -n "meta.md" AGENTS.md skills/post-review/` confirms the Score Physical Provenance Gate is present, and `skill-validator` exits `0` across all 4 skills.

### U4. End-to-End Verification: Live Ontology SQL Probe, Skill Validation, and Graphify Two-Tier Sync

- **Goal:** Verify the upgraded `ontology_v4` SQL templates against `data/2026-11-05/3075278.db`, validate all skills with `skill-validator`, and execute the full Graphify AST + semantic update and health check so `graphify-out/graph.json` is 100% current.
- **Requirements:** `R1, R2, R8, R9`
- **Dependencies:** `U1, U2, U3`
- **Files:**
  - `graphify-out/graph.json`
  - `graphify-out/GRAPH_REPORT.md`
  - `graphify-out/graph.html`
  - `graphify-out/manifest.json`
- **Approach:**
  1. Run `mcp__evoontology__validate_semantics` on `.evoontology/` to confirm `passed: true, error_count: 0, warning_count: 0`.
  2. Start a verification probe task on `data/2026-11-05/3075278.db` via `mcp__evoontology__start_ontology_task`, execute `ev_sql_05_1x2_moves`, `ev_sql_06_ah_moves`, `ev_sql_07_ou_moves`, and `ev_sql_08_late_movement_rebound` via `mcp__evoontology__execute_ontology_query`, confirm all four return `result_truncated: false` and `< 1,900` characters, and close the probe task cleanly with `finish_ontology_task(status="interrupted")` (or `"completed"`) so zero running tasks remain in `ontology_workflow_status`.
  3. Run `skill-validator check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki skills` and confirm all 4 skills pass with 0 errors and 0 warnings.
  4. Run the official Graphify incremental AST + semantic update (`detect_incremental` -> semantic cache/node update for modified `.md` and `.json` files preserving canonical `_origin: "semantic"` node IDs -> `build_merge` -> `to_json(force=False)` -> `diagnose_extraction` health check -> `graphify export html` -> `save_manifest` -> explicit temporary sidecar cleanup) and verify with `mcp__graphify__query_graph` and `mcp__graphify__get_neighbors`.
- **Execution note:** Do not use `--code-only` during the Graphify update, and do not delete `graphify-out/.graphify_labels.json`.
- **Patterns to follow:** `graphify` (`references/update.md`, Step 4.5 `diagnose_extraction`, Step 9 `save_manifest`) and `graphify-local-maintenance`.
- **Test scenarios:**
  - **Happy path (zero truncation on `3075278.db`):** `ev_sql_05_1x2_moves`, `ev_sql_06_ah_moves`, `ev_sql_07_ou_moves`, and `ev_sql_08_late_movement_rebound` all return `result_truncated: false` in the EvoOntology tool response.
  - **Integration scenario (Graphify shrink guard & health check):** `to_json(G, communities, "graphify-out/graph.json", force=False)` returns `True` without `--force`, and `diagnose_extraction` reports `0` dangling, missing, self-loop, or collapsed edges.
  - **Edge case (stale task cleanup):** `mcp__evoontology__ontology_workflow_status` reports `running_tasks: []` after verification completes.
- **Verification:** `validate_semantics` passes (`0` errors/warnings), all 8 SQL templates return `result_truncated: false` on `3075278.db`, `skill-validator` exits `0`, and `diagnose_extraction` reports `Graph health: OK`.

---

## System-Wide Impact

- **Interaction Graph:** `post-review` (M1) binds `data/{销售日}/{matchId}.db` and runs `ev_m1_probe` $\to$ `deep-analysis` runs `ev_sql_01..08` (now 100% zero-truncated), `devig_oo_epc_batch` (1 call), OKF `wiki/index.md` routing (max 2–3 cards), Graphify `query_graph` + `get_neighbors`, 10-step synthesis, and post-synthesis `finish_ontology_task` $\to$ `recommendation` verifies the 4 Conservation Laws (including `truncated_events == []` and `final_answer.verdict == decision`) before writing `journal.md` $\to$ `post-review` (M2) reads `data/{销售日}/meta.md` for full-time scores and audits the trajectory.
- **State Lifecycle Risks:** No persistent match `.db` files are modified (all queries use SQLite `?mode=ro`). Verification tasks created during `U4` must be closed so `.evoontology/tasks/` has zero dangling `running` tasks.
- **Unchanged Invariants:** The 7-table SQLite schema, `announce.comprehensive_assessment` and `announce.memory_summary` v3 YAML schema, and the 7-column Markdown delivery table format remain completely unchanged.

---

## Risks & Dependencies

| Risk | Impact | Mitigation |
|---|---|---|
| `GROUP_CONCAT` in `ev_sql_06_ah_moves` could still exceed 2,000 chars if a bookmaker changes water 80 times on the same line | `result_truncated: true` on `ev_sql_06_ah_moves` | Filter `ev_sql_06_ah_moves` keyframes strictly to structural milestones (`rn_asc = 1 OR 盘口 != prev_line OR 主水 = max_w OR 主水 = min_w OR rn_desc = 1`) and deduplicate identical `(盘口, 主水)` intermediate oscillations before formatting, keeping total output `< 1,400` chars on `3075278.db`. |
| Graphify `to_json(force=False)` refuses write if modified `.md` files emit fewer semantic nodes than previously cached | Graph update aborts with shrink guard error (`#479`) | Inspect existing semantic node IDs per modified `source_file` in `graphify-out/graph.json` before `build_merge`, preserve still-valid canonical anchor IDs, and ensure each updated file emits `>= prior_count` semantic nodes. |

---

## Verification Contract

- **Ontology schema & semantic validation:**
  - `mcp__evoontology__validate_semantics` on `.evoontology/` $\to$ `passed: true, error_count: 0, warning_count: 0`
- **Zero-truncation SQL verification on `3075278.db`:**
  - Execute `ev_sql_01_fundamentals` through `ev_sql_08_late_movement_rebound` via `mcp__evoontology__execute_ontology_query` on `data/2026-11-05/3075278.db` $\to$ every query returns `ok: true` and `result_truncated: false` (`0` truncated events out of `8`).
- **Skill structure & token budget gate:**
  - `skill-validator check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki skills` $\to$ exit code `0`, `4 skills validated: all passed (0 errors, 0 warnings)`.
- **Contract text verification:**
  - `rg -n -e 'meta\.md' -e 'finish_ontology_task' -e 'devig_oo_epc_batch' AGENTS.md skills/deep-analysis/ skills/recommendation/ skills/post-review/` $\to$ confirms Score Physical Provenance Gate, post-Step-10 `finish_ontology_task` placement, and Verdict Parity Conservation Law.
- **Graphify integrity & health gate:**
  - `graphify.diagnostics.diagnose_extraction` on `graphify-out/.graphify_extract.json` / `graphify-out/graph.json` $\to$ `Graph health: OK (no dangling/missing/collapsed edges)`.

---

## Definition of Done

- [ ] `U1`: `ev_sql_05_1x2_moves`, `ev_sql_06_ah_moves`, and `ev_sql_07_ou_moves` in `.evoontology/versions/ontology_v4/evidence.json` (plus `mappings.json` and `constraints.json`) are upgraded to compact window-function queries and pass `validate_semantics` with 0 errors and 0 warnings.
- [ ] `U2`: `skills/deep-analysis/SKILL.md` and `references/01..03.md` enforce single-call `devig_oo_epc_batch`, Graphify `get_neighbors` on `wiki_hits`, and post-Step-10 `finish_ontology_task` closure with byte-level verdict parity.
- [ ] `U3`: `AGENTS.md`, `skills/recommendation/SKILL.md`, `skills/post-review/SKILL.md`, and `skills/post-review/references/02..03.md` enforce the `meta.md` Score Physical Provenance Gate, Verdict Parity attestation, and the official Graphify two-tier AST + semantic update protocol.
- [ ] `U4`: All 8 SQL templates (`ev_sql_01`–`ev_sql_08`) are live-verified on `data/2026-11-05/3075278.db` with `result_truncated: false` (`0/8` truncated), `skill-validator` passes all 4 skills with 0 warnings, `graphify-out/graph.json` passes `diagnose_extraction` health check, and no temporary scratch or running EvoOntology probe tasks remain.

---

## Sources & Research

- **5th Blind Test Trajectory Evidence:** `.evoontology/trajectories/task_6f0f3e00604641bda627dff79716719a.json` (lines 3170–3270 showing `ev_sql_05_1x2_moves` truncation at `8,131 chars`, 3 ad-hoc fallback queries, `semantic_calls_count: 10`, and `final_answer.verdict.primary: "胜"` mismatch against `announce`).
- **Physical Score Truth Source:** `data/2026-11-05/meta.md` (line 23: `周四008 | 欧罗巴杯 | 桑德兰 | 萨格勒布迪纳摩 | 0:2`) and `data/2026-11-05/journal.md` (line 284).
- **EvoOntology Active Version:** `.evoontology/versions/ontology_v4/evidence.json`, `mappings.json`, `constraints.json`, and companion skills `explore-ontology` / `evolve-ontology` (`references/ontology-interaction-protocol.md`).
- **OKF v0.2 Specification:** `skills/deep-analysis/wiki/OKF-SPEC-v0.2.md` (§4.1 frontmatter status/not/instead, §5 provenance & trust tiers, §8 progressive disclosure via `index.md`, §10 attested computations) and `skills/deep-analysis/wiki/index.md`.
- **Graphify Official Maintenance & Update Spec:** `graphify` (`references/update.md`, Step 4.5 `diagnose_extraction`, Step 9 `save_manifest`) and `graphify-local-maintenance` (shrink-guard preservation of `_origin: "semantic"` node IDs and retention of `.graphify_labels.json`).
- **Prior Baseline Plan:** `docs/plans/2026-11-10-0145-refactor-deterministic-agent-execution-plan.md`.
