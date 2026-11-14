---
title: "EvoOntology Query Reliability Alignment - Plan"
type: refactor
date: 2026-11-14
topic: evoontology-query-reliability
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# EvoOntology Query Reliability Alignment - Plan

## Goal Capsule

- **Objective:** Make every football analysis task use the official EvoOntology boundary without silently accepting a wrong database, a truncated query, an incomplete evidence slice, or a stale worker result.
- **Means:** Keep one canonical official workspace, serialize project/task binding mutations, parallelize only task-pinned read and reasoning work, and gate `finish_ontology_task` and journal sealing on complete live receipts.
- **Authority:** The user approved the official-native direction, rejected hand-written MCP wrappers, and requires correctness before speed.
- **Execution profile:** Deep cross-cutting refactor of the existing skills and Worker protocol; no database migration, scraper change, custom MCP server, or direct active-ontology overwrite.
- **Stop conditions:** Stop before publication if official task identity, query completeness, or workspace ownership cannot be proven; do not replace missing evidence with a human brief, old snapshot, or inferred value.
- **Completion owner:** `ce-work` implements and verifies this plan; Git publication remains outside this plan unless separately authorized.

## Product Contract

### Summary

The football system will use EvoOntology as an official semantic and observable task layer, not as a hidden SQL-template runner. A serialized control plane will bind each match to a real database and pinned ontology version before host-native Workers run in parallel. Each Worker will return only evidence backed by successful, bounded, task-scoped observations; incomplete work will stop or become an explicit blocked result instead of a prediction.

### Problem Frame

The current project already prevents many ingest defects, but its analysis contract assumes that large movement queries can return complete results in one call. Official SQLite replay is bounded: it is read-only, interrupts expensive scans, and exposes at most 100 rows per live result. The current `ev_sql_06` and `ev_sql_07` movement queries can exceed that boundary, while the shared project configuration can change between task creation and later analysis. These conditions can produce slow calls, truncated evidence, or a mismatch between the live project source and the task's pinned source.

### Requirements

#### Official semantic and evidence boundary

- R1. The analysis Worker must use `browse_semantics` and `resolve_ontology_task` for concept discovery and grounding, while native task-scoped query results remain the evidence source for data claims.
- R2. The project must not require an active ontology version to act as a procedural SQL-template registry; existing Evidence records remain traceable evidence, and any semantic-layer content change must use the official Candidate, validation, and Parent/Candidate acceptance path.

#### Query completeness and data correctness

- R3. Every SQLite observation must stay within the official bounded read-only executor. Accept an initial native result only when `status == "ok"`, no `result.error`, and `result.truncated == false`; an idempotent `already_recorded` result is acceptable only when its nested original event has the same query, no error, and `result.truncated == false`.
- R4. Movement evidence that can exceed the official row bound must use bookmaker-first deterministic slices, bounded aggregates, or time slices with explicit carry state and boundary reconciliation; a truncated result, interruption error, or unknown completion state must never count as complete evidence.
- R5. A match may finish only after the required seven tables and required analysis dimensions have successful live observations, including match identity, team information, lineup/injury availability, static three-market summaries, and the required movement/keyframe coverage; each dimension must distinguish `present`, `valid_empty`, and `missing_or_error`, and preserve its successful query/count evidence.
- R6. The system must distinguish live query truncation from the official trajectory's bounded preview flag `result_truncated`; a stored preview must never be treated as a substitute for a live complete result.

#### Task identity, orchestration, and recovery

- R7. The control plane must bind `(sales_date, matchId, homeTeam, awayTeam, kickoffTime, db_path, data_source, db_sha256, ontology_version, task_id)` before dispatching analysis; `task_id` and `evo_task_id` are the same official identifier, while `data_source` and `db_path` are normalized representations of the same file.
- R8. `configure_ontology_project`, `prepare_ontology_workload`, `start_ontology_task`, and the M1 identity probe must be serialized per shared workspace under a host-provided single-owner lease; concurrent `replace=true` calls are forbidden, and a host without truthful lease ownership must fail before dispatch.
- R9. After task binding completes, independent task-scoped semantic and native read operations may run in parallel across different `task_id` values under host-agnostic `N <= 2` inline and `N >= 3` native-subagent routing; operations that append events to the same task must remain serial, and Workers must not configure the project, mutate ontology state, or create duplicate tasks.
- R10. A host interruption must use an existing journal terminal-intent checkpoint and official workflow status: verify the Worker and in-flight calls have stopped before ending or rebinding a task, reuse a still-running task after identity verification, re-submit a persisted terminal envelope idempotently when safe, and create a new retry task only after the previous task is terminal and the single retry budget is recorded; missing stop or terminal proof becomes `blocked`.
- R11. An official task marked `completed` proves execution, not analytical correctness; the football system's seven-table, identity, coverage, and Worker-receipt gates remain mandatory before hot sealing.

#### Durable delivery and scope integrity

- R12. The main session remains the only writer of `journal.md`; each valid match card is sealed once, blocked diagnostics are not cards, and recommendation assembly refuses a complete table when any requested match lacks a valid card.
- R13. The revised protocol must preserve existing `card_version: 3`, 10-step reasoning, Graphify touchpoints, OO-EPC batch calculation, human-readable seven-column output, and required 2 串 1 delivery behavior.
- R14. The implementation must not change ETLX/Scrapling ingestion, the seven-table SQLite schema, sports-math algorithms, football deduction rules, or the active ontology version as part of this plan.

### Actors

- A1. **Control-plane owner:** serializes project binding, workload preparation, task creation, M1 identity probes, and recovery decisions.
- A2. **Match Worker:** consumes one immutable task binding, performs semantic grounding and bounded native reads, reasons over complete evidence, and returns a compact receipt plus the existing `announce` contract.
- A3. **Official EvoOntology layer:** provides pinned semantic versions, read-only SQLite replay, event recording, task completion, and workflow status.
- A4. **Single journal writer:** validates terminal receipts, hot-seals cards, and gates recommendation assembly.

### Key Flows

- F1. **Serialized binding:** The control-plane owner checks the real database and `GATE_FINAL`, configures the shared workspace for one source, prepares a supplied-only question, starts one pinned task, runs the identity probe, and records the M1 binding before moving to the next match.
- F2. **Parallel task execution:** After all selected tasks are bound, Workers run task-scoped semantic resolution and bounded query slices in parallel; no Worker reads the live project source as identity evidence.
- F3. **Complete evidence gate:** Each slice returns a successful live result or a verified idempotent replay of the same complete result; the Worker records expected coverage for every required table and dimension, reuses the same event ID only to read the same observation, creates a new event ID only when the query or slice scope changes, and stops the match if coverage remains incomplete.
- F4. **Terminal delivery:** The Worker returns the final decision and complete live-coverage receipt; the main session alone finishes the official task, validates the official and Worker receipts, seals one card, and allows recommendation assembly only when all requested matches pass.

### Acceptance Examples

- AE1. **No cross-match read:** Given match A is bound first and the shared project is later rebound to match B, a query through match A's `task_id` still returns match A's identity and data source; a result for match B is rejected.
- AE2. **No hidden row loss:** Given a high-volatility movement table whose one-shot result would exceed 100 rows, the Worker uses bookmaker-first deterministic slices with an expected bookmaker set, half-open time boundaries where needed, stable row tie-breakers, and global key/time reconciliation; every slice returns native `status: "ok"`, no `result.error`, and `result.truncated: false`, or a verified idempotent replay with the same original result, while a missing or truncated slice produces `blocked` rather than `completed`.
- AE3. **Preview distinction:** Given a complete live result whose persisted trajectory preview is oversized, the Worker keeps the in-memory completeness receipt and does not confuse `result_truncated: true` with live `result.truncated: true`.
- AE4. **Binding race prevention:** Given two matches request binding at the same time, only one control-plane binding runs at a time; no last-writer-wins configuration race is accepted as normal behavior.
- AE5. **Worker recovery:** Given a host interruption after a persisted terminal-intent checkpoint but before journal sealing, the supervisor replays the same final envelope idempotently and seals only after the official terminal receipt is re-observed; given a still-running task, it resumes that task after status and identity checks, and missing terminal proof becomes `blocked`.
- AE6. **Incomplete delivery:** Given one requested match has a failed or incomplete evidence slice, the system reports its reason and does not emit a complete seven-column table or 2 串 1 set for the batch.
- AE7. **Ontology immutability:** During analysis, `active.json`, published ontology versions, and evolution checkpoints do not change; any semantic improvement is deferred to an official Candidate evaluation.

### Key Decisions

- K1. **Official semantic guidance plus native evidence over an ontology SQL-template runner** (session-settled: user-approved — chosen over hand-written MCP wrappers and direct active-version edits: follows the official semantic interaction protocol and preserves a reversible ontology gate). Governs R1, R2, R14.
- K2. **Bounded deterministic slices over one oversized movement query** (session-settled: user-approved — chosen over optimizing a single mega-query: the official executor has a hard live row bound and interruption path, so completeness must be compositional). Governs R3–R6.
- K3. **Shared workspace with serialized binding and task-level parallel reads over per-match workspace federation** (session-settled: user-approved — chosen over independent workspaces: official trajectories, evolution checkpoints, and active-version state are workspace-local and have no official federation protocol). Governs R7–R11.
- K4. **Official task identity over mutable project context** (session-settled: user-approved — chosen over reading the current project source as identity: official `start_task` stores the data source on the task and `execute_query` reads the task source). Governs R7, R10, R11.
- K5. **Existing Worker receipt and single-writer contracts over a new supervisor MCP** (session-settled: user-approved — chosen over custom orchestration tools: the repository already has a host-neutral lifecycle owner and official event primitives). Governs R9–R13.

### Scope Boundaries

#### Deferred to Follow-Up Work

- A federated multi-workspace trajectory store, shared evolution checkpoint aggregation, or official-compatible multi-database registry source.
- Parallel ontology evolution, parallel Candidate publication, resident workers, automatic evolution loops, and multi-tenant workspace coordination.
- Redesign of the official EvoOntology core to add a `resume_task` API or a continuation-token query API.

#### Outside This Product's Identity

- Changes to ETLX/Scrapling capture, `data/pipeline.md`, seven-table schema, database contents, sports-math algorithms, bookmaker strategy rules, and recommendation columns.
- Direct edits to `active.json`, published ontology versions, task files, trajectories, or custom shadow ledgers.

### Success Criteria

- No accepted analysis can contain a live `result.truncated: true`, native query error, unverified identity, or missing required evidence segment.
- A controlled three-match run binds all tasks serially, executes task-scoped reads in parallel, and produces three identity-matched terminal receipts without a shared `replace=true` race.
- A controlled high-volatility movement run completes only through bounded slices whose live results all report `truncated: false`.
- A host interruption matrix resumes or blocks each case without duplicate tasks, duplicate cards, or double-spent retry budget.
- `validate_semantics` remains structural health evidence only; final acceptance uses official task receipts plus project coverage gates.

## Planning Contract

### Product Contract Preservation

Product Contract created from the user's approved scope and preserved without adding football behavior, prediction rules, or data-source changes.

### Key Technical Decisions

- KTD1. **One control-plane writer per shared workspace:** Extend `post-review`'s existing M1 owner so configuration, workload preparation, task creation, and identity probing are serialized; do not add a queue service or a custom MCP wrapper.
- KTD2. **Two-plane execution:** After binding, permit parallel task-scoped reads and reasoning, but prohibit Workers from changing project context, active versions, workload definitions, or evolution state.
- KTD3. **Task-sourced identity:** Carry the task receipt's pinned `data_source` and `ontology_version` through `work_order` and `worker_receipt`; the current `project.json` is control-plane state, not proof of an existing task's identity.
- KTD4. **Evidence slicing:** Replace the current assumption that `ev_sql_06` and `ev_sql_07` can always return one complete movement result with a bounded query-plan contract that partitions by bookmaker or time window and reconciles the returned coverage before reasoning.
- KTD5. **Live receipt authority:** Use the in-memory result from each official query and `finish_ontology_task` for acceptance; use `ontology_workflow_status` for resumability and terminal-state visibility, never raw trajectory JSON reads.
- KTD6. **Active ontology preservation:** Treat `.evoontology/versions/ontology_v7/evidence.json` as existing state during this refactor; stop using its operational SQL text as a mandatory execution script. If semantic records must be cleaned, run a separate official Evolve Candidate with independent evaluation.

### High-Level Technical Design

The design separates mutable control-plane operations from parallel task-scoped work while keeping one official workspace and one evolution SSOT.

```mermaid
flowchart TB
  Request[Match batch] --> Ingest[GATE_FINAL seven-table inputs]
  Ingest --> Bind[Serialized binding owner]
  Bind --> Config[configure / prepare / start / M1 probe]
  Config -->|pinned task_id + db_path + version| Workers[Parallel task-scoped Workers]
  Workers --> Semantic[browse + resolve pinned ontology]
  Workers --> Slices[Bounded native query slices]
  Slices --> Coverage[Live result/error/truncation and coverage gate]
  Coverage -->|complete| Finish[finish_ontology_task]
  Coverage -->|incomplete| Recover[repair current call or block]
  Finish --> Receipt[Worker terminal receipt]
  Receipt --> Seal[Single-writer journal hot seal]
  Seal --> Deliver[Recommendation count gate]
```

The control plane serializes all operations that mutate the shared project's source or workload. The data plane receives only immutable task bindings and may run independent tasks in parallel. Query slices are deterministic and must have a completeness proof based on their scope, returned rows, and live status; a row bound is never treated as a pagination mechanism.

### Assumptions

- The host can provide a bounded wait and truthful progress or can return `host_failure` before dispatch; the domain rules will not invent a fixed timeout value.
- The current official MCP remains at upstream commit `4c33f9b` during implementation; a version change requires a fresh official-source comparison.
- The repository has no dedicated automated test tree for this workflow; verification will use existing official MCP operations, contract scans, and a controlled scratch run without adding temporary production scripts.
- Existing uncommitted Worker-reliability changes are pre-existing scope and must not be overwritten or silently included in a future Git commit.

### Sequencing

1. Establish one serialized M1 binding owner and task-source identity contract.
2. Replace one-shot movement reads with bounded, coverage-reconciling query plans.
3. Align Worker, handoff, recommendation, and post-review gates with live official receipts.
4. Run controlled identity, truncation, recovery, and parallel-read verification.
5. Synchronize Graphify only after canonical documentation changes are settled.

### System-Wide Impact

- **Data ingestion:** Remains the upstream provider; existing `GATE_FINAL`, 20-endpoint completeness, seven-table validation, and `num=1` mainline filtering remain the first defense.
- **EvoOntology:** Remains read-only during analysis; the official task record becomes the source of pinned data identity and live evidence events.
- **Workers:** Gain a control-plane binding boundary and may no longer infer identity from shared mutable configuration.
- **Journal and recommendation:** Continue single-writer hot sealing and full-batch count gates; incomplete evidence blocks delivery rather than shrinking the batch.
- **Evolution:** Remains a separate official Parent/Candidate workflow; analysis runs cannot mutate active versions or checkpoints.
- **Graphify:** Core skill/reference changes require incremental synchronization and health verification after implementation.

### Risks & Dependencies

- **Official executor bound:** Queries that remain above the row or progress bound will still fail; the plan mitigates this through deterministic slices, not by weakening the executor.
- **Trajectory preview:** Official event previews cannot reconstruct a full live result; the Worker must preserve compact live coverage receipts before the result leaves memory.
- **Task resume gap:** `start_task` creates a new UUID and is not an automatic resume operation; status-first reuse must live in the supervisor protocol.
- **Binding race:** Atomic file replacement does not provide a workspace-wide lock; only serialized control-plane ownership prevents last-writer-wins source changes.
- **False completeness:** Structural `validate_semantics` can pass while database semantics or coverage are wrong; the verification contract must keep these claims separate.
- **Current stale task:** An existing running task must be reconciled through official `finish_ontology_task(status="interrupted")` or resumed by its owner before implementation switches the shared project context.

### Sources & Research

- Official `ruc-datalab/EvoOntology` at commit `4c33f9b` (`https://github.com/ruc-datalab/EvoOntology/tree/4c33f9b39a77fdc49391dddaabb299e4de8212f8`): `USAGE.md`, `plugins/evoontology-codex/skills/build-ontology/references/ontology-interaction-protocol.md`, `plugins/evoontology-codex/skills/build-ontology/references/workload-experience.md`, `plugins/evoontology-codex/evoontology/workflow.py`, `evoontology/trajectory/trajectory.py`, and official workflow tests. These sources define semantic guidance, bounded read-only execution, event idempotency, task pinning, trajectory previews, structural validation, and Candidate publication.
- `skills/post-review/references/03-巡检与Evo环境.md:76` — existing task-level real-path binding and M1 owner; `:90` — current per-match `replace=true` binding that must become serialized.
- `skills/deep-analysis/references/01-看数与物理基准.md:8` — current seven-table query and zero-truncation contract; the plan narrows its one-shot movement assumption without changing football reasoning.
- `skills/deep-analysis/references/04-Worker可靠性协议.md:5` — current receipt, bounded recovery, retry, and single-writer owner.
- `skills/deep-analysis/references/03-裁决与交接.md:338` — current official receipt attestation and hot-seal owner.
- `docs/plans/2026-11-14-0007-refactor-worker-supervisor-reliability-plan.md:179` — existing no-custom-MCP, host-neutral Worker decisions extended by this plan.
- `data/pipeline.md:214` — existing 20-endpoint ETLX completeness gate; `data/pipeline.md:1078` and `:1141` — existing mainline selection for Asian and Over/Under summaries.

## Implementation Units

### U1. Serialize official binding and pin task identity

- **Goal:** Make one control-plane owner responsible for binding each match before any Worker starts, while preserving the shared official workspace and task-level source snapshots.
- **Requirements:** R7–R10; KTD1–KTD3.
- **Dependencies:** None.
- **Files:** `skills/post-review/references/03-巡检与Evo环境.md`; `skills/deep-analysis/references/04-Worker可靠性协议.md`; `skills/deep-analysis/SKILL.md`.
- **Approach:** Replace the current concurrent-looking `replace=true` recipe with a serialized binding phase. Require supplied-only workload preparation, one `start_ontology_task`, one M1 identity probe, and an immutable binding packet before dispatch. Normalize `task_id` and `evo_task_id`, `data_source` and `db_path`, and record `db_sha256` plus file-freeze evidence. Add status-first reuse rules that prefer the existing task receipt over a new task. Keep per-match physical databases as the only data truth and keep the shared workspace as the ontology/evolution SSOT.
- **Test Scenarios:** Bind two different matches through the same workspace and verify that the second binding occurs only after the first task identity is issued. Rebind the project and query the first task; it must still use the first task's pinned database. Repeat after an interrupted host state and verify no duplicate task is created for resume.
- **Verification:** Official `ontology_workflow_status` shows task-specific data sources and no overlapping binding mutation; live M1 probes match `matchId`, home, away, kickoff, and `db_sha256`; `worker_receipt` carries the pinned task identity and normalized source fields.

### U2. Replace one-shot movement reads with bounded query plans

- **Goal:** Prevent the official 100-row and progress bounds from becoming silent data loss while keeping the existing seven-table analysis scope.
- **Requirements:** R3–R6; KTD4–KTD5.
- **Dependencies:** U1.
- **Files:** `skills/deep-analysis/SKILL.md`; `skills/deep-analysis/references/01-看数与物理基准.md`; `skills/deep-analysis/references/03-裁决与交接.md`.
- **Approach:** Define a query-plan contract driven by resolved mappings and constraints rather than mandatory Evidence SQL text. Keep static summaries and small aggregates bounded; partition high-cardinality movement evidence by bookmaker or deterministic time window; reconcile expected bookmaker/time coverage before allowing the next reasoning step. Represent each dimension as `present`, `valid_empty`, or `missing_or_error`. Treat native `status != "ok"`, `result.error`, live `result.truncated`, SQLite interruption, tool error, and missing slice as hard failures. Keep `result_truncated` as a separate trajectory-preview fact and do not use it to reconstruct live rows.
- **Test Scenarios:** Run a high-volatility Asian and Over/Under movement fixture that would exceed 100 rows as one query; verify all slices return live `truncated: false` and collectively cover the expected bookmakers and time range. Force one slice to return a truncation or interruption error; verify the match remains incomplete and cannot call `finish_ontology_task(status="completed")`. Verify static seven-table summaries still pass without unnecessary slicing.
- **Verification:** Every accepted slice has an in-memory official result with `status == "ok"`, no `result.error`, and `result.truncated == false`, or a verified `already_recorded` envelope whose nested original result meets the same conditions; coverage reconciliation lists no missing table, bookmaker, or required time segment; same-observation retries reuse `event_id`; no new active ontology version or custom query wrapper is introduced.

### U3. Align receipts, hot sealing, and recommendation gates

- **Goal:** Ensure execution success, analytical completeness, and journal delivery remain separate but composable proofs.
- **Requirements:** R5–R13; KTD5–KTD6.
- **Dependencies:** U1, U2.
- **Files:** `skills/deep-analysis/references/04-Worker可靠性协议.md`; `skills/deep-analysis/references/03-裁决与交接.md`; `skills/recommendation/SKILL.md`; `skills/post-review/SKILL.md`.
- **Approach:** Extend the existing compact receipt with task-pinned source/version, `db_sha256`, coverage states, and inner-versus-outer truncation state without adding a parallel ledger. Require live official query receipts and final task receipt before sealing. Serialize event appends within one task, persist a terminal-intent checkpoint before finish, and replay the same final envelope after interruption. Preserve the one-match-one-patch journal owner, current-match retry budget, blocked diagnostics, exact card count, seven-column table, and 2 串 1 gate. Make post-review use the same task-scoped proof and never treat `completed_tasks` or structural validation alone as coverage proof.
- **Test Scenarios:** Deliver a complete three-match batch and verify three cards and one recommendation gate. Deliver a batch with one incomplete slice and verify only a blocked report. Send a duplicate terminal receipt after sealing and verify no second card. Resume after finish-before-seal and verify the existing receipt seals once.
- **Verification:** `finish_ontology_task` final answer, persisted Worker receipt, `announce` identity, `decision`, `analysis_version`, source hash, and coverage manifest agree; each manifest dimension has matching successful query/count evidence or a documented valid-empty reason; `ready_to_seal` is replaced by `completed` only in the sealing patch; `recommendation` emits a complete table only when every requested card passes; `post-review` reports missing evidence without inventing a forecast.

### U4. Run controlled official-path verification and synchronize knowledge graph

- **Goal:** Prove the new control/data-plane boundary against real official primitives without changing production data or adding a test framework.
- **Requirements:** R1–R14; AE1–AE7.
- **Dependencies:** U1–U3.
- **Files:** Any canonical files changed by U1–U3; `graphify-out/graph.json` and related Graphify sidecars only after implementation changes settle.
- **Approach:** Use an isolated scratch workspace and copied read-only match databases for a controlled multi-match run. Exercise serialized binding, parallel task-scoped reads, high-cardinality query slicing, identity mismatch, native error, truncation, host interruption, retry, terminal completion, and journal sealing. Do not inspect `.evoontology/tasks` or `.evoontology/trajectories` with Shell. Run structural contract scans and official MCP validation/status checks, then perform the repository's Graphify incremental sync and health check if canonical docs changed.
- **Test Scenarios:** Cover the full resume matrix: after binding, after M1, after a complete slice, after a truncation error, after finish before seal, during a running task, after interruption before retry, and after a successful seal. Verify the requested-match count equals valid cards and delivery rows by `matchId` and `analysis_version`.
- **Verification:** All official MCP receipts are real and task-scoped; every accepted query has native `status == "ok"`, no `result.error`, and `result.truncated == false`, or a verified idempotent replay with the same original result; no incomplete task reaches completed analysis; no duplicate task/card appears; the scratch run leaves production databases, active ontology, trajectories, and Git history untouched; Graphify health returns its documented success signal.

## Verification Contract

| Check | Verification surface | Applies to | Pass signal |
| :--- | :--- | :--- | :--- |
| Official ontology structural health | `validate_semantics` on the canonical workspace | U1–U4 | Active `ontology_v7` remains valid with zero reported errors; no active version is replaced |
| Control-plane serialization | Official task/workflow receipts plus binding review | U1, U4 | `configure/prepare/start/M1` never overlap; every task has one pinned source and version |
| Identity and source correctness | M1 probe and task-scoped native results | U1–U3 | `matchId`, home, away, kickoff, database hash, and ontology version agree for every accepted task |
| Query completeness | Live `execute_ontology_query` results and coverage reconciliation | U2, U4 | Every accepted slice has `status == "ok"`, no `result.error`, and `result.truncated == false`, or a verified idempotent replay with the same original result; no required slice is missing |
| Preview distinction | Worker receipt and terminal handoff | U2, U3 | `result_truncated` never substitutes for a live result or blocks a complete live result by itself |
| Recovery | Official status plus terminal-intent journal checkpoint | U1, U3, U4 | Existing task is reused when safe; same final envelope is replayed idempotently; one retry maximum; no duplicate task or card; missing proof blocks |
| Delivery integrity | `journal.md`, `recommendation`, and `post-review` gates | U3, U4 | Complete table and required 2 串 1 appear only when all requested cards are valid |
| Contract hygiene | `rg` scans across `AGENTS.md` and `skills/` | U1–U3 | No concurrent `replace=true` instruction, raw trajectory-file read, mandatory one-shot oversized query, or custom MCP wrapper instruction remains |
| Graph synchronization | Official Graphify incremental maintenance and health check | U4 | Graph mirrors changed canonical docs and reports the documented healthy result |

No project test tree currently owns this workflow, so the plan does not add a new test framework or temporary script. The controlled official-path run is the behavioral proof; static scans and official MCP receipts are the regression proof.

## Definition of Done

- The shared official Workspace has one host-verifiable serialized binding owner; when that ownership or in-flight-call stop cannot be proven, the system blocks rather than rebinding.
- Each analysis Worker operates on a task-pinned database and ontology version, not the mutable project context.
- High-cardinality movement evidence is read through bounded deterministic slices with explicit coverage reconciliation.
- Live query errors, interruptions, truncation, missing slices, identity mismatches, and incomplete receipts cannot reach completed analysis or recommendation delivery.
- The project uses official semantic and task primitives without adding a custom MCP wrapper or directly editing the active ontology.
- Existing Worker receipts, one-match hot sealing, `card_version: 3`, Graphify boundaries, seven-column output, and 2 串 1 delivery remain intact.
- The controlled verification run proves parallel task-scoped reads after serialized setup, idempotent observation replay, same-minute slice boundaries, resume evidence preservation, no duplicate seals, and no production data mutation. It does not prove protection against an uncooperative external caller that writes the official task files concurrently; that condition remains a host-level blocker.
- Any abandoned one-shot query or workspace-federation experiment is removed from the implementation diff rather than left as dead-end code or documentation.

