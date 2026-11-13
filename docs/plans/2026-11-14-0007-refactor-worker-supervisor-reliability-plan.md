---
title: "Worker Reliability Protocol - Plan"
type: refactor
date: 2026-11-14
topic: worker-supervisor-reliability
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
deepened: 2026-11-14
---

# Worker Reliability Protocol - Plan

## Goal Capsule

- **Objective:** Make multi-match football deduction observable, recoverable, and honest when a Worker is slow or fails.
- **Means:** Add a lightweight supervisor contract around the existing host-native Worker dispatch and single-writer hot-seal flow.
- **Authority:** The user approved the supervisor approach with one current-match fallback retry.
- **Execution profile:** Deep, cross-skill contract refactor with no new MCP server and no domain-data migration.
- **Deferred implementation detail:** Exact timeout and heartbeat intervals remain outside the football-domain rules.
- **Stop conditions:** Stop the implementation if the host cannot expose a bounded Worker wait or if the existing `announce` and single-writer contracts would need a breaking schema change.
- **Completion owner:** `ce-work` implements and verifies the plan; the user controls Git publication.

## Product Contract

### Summary

The football system keeps its existing subagent and EvoOntology architecture, then adds a small lifecycle protocol for Stage 2 match-analysis Workers. Every match ends with a clear receipt or a clear blocked report, and one slow match cannot silently hold the rest of the batch.

### Problem Frame

The current routing starts native subagents for larger batches, but the Worker contract does not expose enough state while a match is running. The main session cannot distinguish normal deep reasoning from a stalled tool call, so it waits without a useful explanation.

The current rules cover context isolation and hot sealing, but they do not define Worker heartbeats, per-match deadlines, failure classes, or a bounded recovery path. A tool error can therefore trigger long internal recovery, a partial result can return without a final receipt, or a whole batch can be reconsidered after one match fails.

### Requirements

#### Worker lifecycle and visibility

- R1. Each Stage 2 match-analysis Worker must expose the current match, lifecycle phase, and last successful action through a compact status receipt.
- R2. Each Stage 2 match-analysis Worker must emit a short heartbeat while it is active, and the supervisor must distinguish active work from a missing heartbeat.
- R3. Each Stage 2 match-analysis Worker must finish with exactly one terminal result: `completed`, `blocked`, or `not_started`.

#### Tool correctness and recovery

- R4. Before dispatch, the supervisor must validate the match identity, locked `task_id`, data source, and required parameters.
- R5. The supervisor must classify failures as input error, tool error, data or constraint error, Worker timeout, or host failure.
- R6. The supervisor must never treat an error, truncated result, missing receipt, or incomplete Worker message as success.
- R7. A recoverable tool error may retry only the current match once; the original official task must be closed or marked interrupted before a new retry task and event identity are created, and invalid input must return for correction without blind retry.

#### Timeout and batch behavior

- R8. The supervisor must apply a per-match deadline and must record the exact timeout reason when the deadline expires.
- R9. A timeout report must include the match, phase, last successful action, last tool call, error class, retry count, task identity, and final disposition.
- R10. When one Worker blocks, the supervisor must continue independent matches and must mark the blocked match in the final delivery count.
- R11. The supervisor must retry only the blocked match with a compact evidence packet at most once; it must never restart the full batch because one match failed.

#### Context and persistence

- R12. Workers must return the compact `announce` contract and diagnostic fields; they must not return long internal reasoning or the full journal.
- R13. The main session must remain the only journal writer and must hot-seal each completed match before it accepts the next match result for persistence.
- R14. Hot sealing must be idempotent for a match, so a retry cannot create duplicate contract cards.
- R15. The main session must load only the current match context and required evidence; it must not load the full historical journal into every Worker task.

- R19. After a host interruption, the supervisor must recover from the journal checkpoint and official workflow status without repeating a sealed match or spending a retry budget twice.
- R20. Before returning any official tool result, the Stage 2 Worker must validate its task identity, event identity, error state, and truncation state.

#### Delivery integrity

- R16. The recommendation stage must emit only a plain-language blocked report when any requested match is blocked or lacks a valid contract card; it must emit neither the complete seven-column table nor the two-parlay section.
- R17. A blocked match report must state the cause in plain Chinese and must state whether the system retried, continued other matches, or stopped the match.
- R18. The system must preserve the configured high reasoning effort; speed improvements must come from orchestration and context control.

### Actors

- A1. **Main supervisor:** validates inputs, dispatches Workers, tracks state, retries one current match, and writes the journal.
- A2. **Stage 2 Match Worker:** reads the locked match evidence, performs the deduction, and returns a compact lifecycle receipt plus the existing analytical contract.
- A3. **Official tool layer:** provides EvoOntology, sports-math, Graphify, and host-native subagent operations.
- A4. **Recommendation stage:** checks completion counts and presents only valid completed matches.

### Key Flows

- F1. **Normal match completion**
  - **Trigger:** The supervisor accepts a batch with three or more matches.
  - **Actors:** A1, A2, A3.
  - **Steps:** The supervisor validates each locked task; the Worker emits phase receipts; official tools return valid data; the Worker returns one compact `completed` receipt; the supervisor hot-seals the match.
  - **Outcome:** The match counts once and the next independent match continues.
  - **Covers:** R1, R2, R3, R4, R12, R13, R14.

- F2. **Single tool error**
  - **Trigger:** An official tool returns an input error, tool error, or truncated result.
  - **Actors:** A1, A2, A3.
  - **Steps:** The supervisor classifies the error; the Worker corrects only the current call when the error is recoverable; the supervisor retries once with a fresh event identity; the Worker returns a terminal receipt.
  - **Outcome:** The system reports success only after a valid receipt or marks the match blocked.
  - **Covers:** R5, R6, R7, R9, R11.

- F3. **Worker timeout**
  - **Trigger:** A Worker misses its configured heartbeat or per-match deadline.
  - **Actors:** A1, A2.
  - **Steps:** The supervisor records the last heartbeat and last successful action; the supervisor stops waiting for that Worker; the supervisor emits a plain-language blocked report; other matches continue; the supervisor performs at most one compact retry for the blocked match.
  - **Outcome:** The user sees the exact reason and the batch never waits silently.
  - **Covers:** R2, R8, R9, R10, R11, R17.

- F4. **Incomplete batch delivery**
  - **Trigger:** The requested batch ends with one or more blocked matches.
  - **Actors:** A1, A4.
  - **Steps:** The supervisor compares requested matches with completed contract cards; the recommendation stage lists the blocked matches and their reasons; the recommendation stage refuses to label the output a complete batch.
  - **Outcome:** The system preserves data honesty and makes the missing work actionable.
  - **Covers:** R3, R10, R16, R17.

### Acceptance Examples

- AE1. **Normal completion:** Given three valid match tasks, when all Workers return valid compact receipts, then the supervisor records three completed matches and hot-seals three distinct cards.
- AE2. **Input protection:** Given a mismatched `task_id` and match data source, when the supervisor prepares a tool call, then it rejects the call before invoking the official tool and reports the mismatch.
- AE3. **Timeout reporting:** Given a Worker that stops heartbeats during Graphify, when its deadline expires, then the report names the match, phase, last action, tool, timeout class, retry count, and disposition.
- AE4. **Partial continuation:** Given one timed-out Worker and two healthy Workers, when the timeout is declared, then the two healthy matches continue and the timed-out match remains blocked until its bounded retry finishes.
- AE5. **No false table:** Given a batch with one blocked match, when recommendation assembly starts, then the system reports the missing match and emits neither the complete seven-column table nor the two-parlay section.
- AE6. **No duplicate seal:** Given a Worker result that arrives again after a retry, when the supervisor writes the journal, then the match has one contract card.
- AE7. **Resume from checkpoint:** Given a host interruption after one match is sealed, when the supervisor resumes from the journal and official workflow status, then the sealed match is skipped, the remaining match continues, and the retry budget is unchanged.

### Key Decisions

- K1. **Supervisor contract over a new tool layer** (session-settled: user-approved — chosen over rewriting the existing EvoOntology and subagent architecture: the measured failures are orchestration failures; governs R1, R4, R5, R12, R15).
- K2. **Current-match recovery over full-batch restart** (session-settled: user-approved — chosen over waiting for or restarting every Worker: one failure must not hold unrelated matches; governs R7, R10, R11).
- K3. **Explicit blocked reports over silent fallback** (session-settled: user-approved — chosen over hiding incomplete work: every timeout must state its cause and disposition; governs R8, R9, R10, R16, R17).
- K4. **High reasoning effort remains fixed** (session-settled: user-approved — chosen over lowering model quality for speed: orchestration must carry the performance improvement; governs R18).

### Scope Boundaries

#### Deferred for later

- Exact heartbeat interval, per-match deadline, and retry backoff are deferred to implementation and must remain outside football-domain rules.
- Blocked diagnostics use the existing `data/{销售日}/journal.md` `## 深度分析` section as one compact record per match and analysis version; they are not contract cards and are excluded from recommendation counts.
- Host-specific progress APIs are deferred to implementation; the behavior must remain host-agnostic.

#### Outside this work

- EvoOntology terms, mappings, constraints, and active version.
- Sports-math algorithms and probability definitions.
- Scraping endpoints, ETLX transforms, SQLite schema, and database contents.
- Football deduction rules, wiki playbooks, and recommendation column design.
- Model downgrade or gateway replacement.

### Success Criteria

- Every Worker run reaches a terminal state or produces a visible blocked report.
- Every blocked report names the cause, phase, last successful action, retry count, and disposition.
- A single blocked match never restarts or blocks the independent remainder of the batch.
- A tool error, truncated result, or incomplete receipt never counts as successful analysis.
- The main session receives compact receipts and does not load the complete historical journal for each Worker.
- Each completed match produces one journal card, even when a bounded retry occurs.
- High reasoning effort remains unchanged across the workflow.
- A complete recommendation table appears only when every requested match has a valid contract card.

### Outstanding Questions

- **Deferred to Implementation:** What heartbeat interval and per-match deadline provide a useful backstop without interrupting legitimate deep reasoning?
- **Deferred to Implementation:** Which existing host-native status mechanism can carry the compact receipt across Codex CLI, Hermes, and Claude Code without creating a host-specific business rule?

### Sources and Research

- `AGENTS.md:123-126` — lightweight routing, context isolation, proactive context, and structured error recovery principles.
- `AGENTS.md:95-96` — stage boundaries and per-match hot sealing.
- `skills/deep-analysis/SKILL.md:10-29` — Worker phases, official tool flow, and atomic sealing contract.
- `skills/deep-analysis/SKILL.md:75-88` — per-match Worker inputs and zero-truncation gates.
- `skills/deep-analysis/references/03-裁决与交接.md:334-351` — official receipt checks and journal handoff boundary.
- `skills/post-review/references/03-巡检与Evo环境.md:22-44` — existing heartbeat and bounded recovery rules.
- `docs/plans/2026-11-12-2120-refactor-evoontology-native-decoupling-plan.md:42-56` — existing host-agnostic subagent and hot-seal decisions.
- `docs/plans/2026-11-12-2120-refactor-evoontology-native-decoupling-plan.md:158-164` — existing structured error recovery intent.

---

## Planning Contract

### Product Contract Preservation

Product Contract unchanged. The planning layer only specifies how the approved Worker reliability behavior fits the existing skill boundaries.

### Key Technical Decisions

- KTD1. **Use one dedicated reliability reference as the lifecycle owner** — define the Worker receipt once in `skills/deep-analysis/references/04-Worker可靠性协议.md`; keep `03-裁决与交接.md` as the owner of `announce`, official task attestation, and hot sealing; keep routing in `AGENTS.md` and pointers in `skills/deep-analysis/SKILL.md`; do not create a parallel supervisor service or custom MCP tool (governs R1, R4, R12, R15).
- KTD2. **Keep the analytical card stable and separate the Worker receipt** — completed receipts remain transient, while a final blocked receipt is written once under the existing journal `## 深度分析` section without becoming a `card_version: 3` contract card (governs R3, R6, R12, R14, R17).
- KTD3. **Use a host-provided bounded wait with phase-boundary heartbeats** — the project rules name the behavior without hardcoding Codex, Hermes, or Claude APIs; a host that cannot provide bounded observability must return a host-failure receipt instead of silently waiting (governs R2, R8, R9, R18).
- KTD4. **Retry at the supervisor boundary, never inside business reasoning** — only a recoverable current-match failure may receive one fresh retry envelope after the original official task is interrupted; the Worker must not loop on an unknown tool or restart unrelated matches (governs R5, R7, R10, R11).
- KTD5. **Make the journal write idempotent by existing match identity and analysis version** — the main session owns the seal, and a repeated result replaces no completed card and creates no second card (governs R13, R14, R16).
- KTD6. **Use one retry identity chain** — the initial attempt is `attempt=0`; the single retry is `attempt=1` with a fresh official `task_id` and `event_id` after the original task is interrupted, while the journal seal key remains `(sales_date, matchId, analysis_version)` (governs R7, R9, R11, R14, R17, R19).
- KTD7. **Validate at existing boundaries instead of inventing a tool proxy** — the repository has no supervisor-side interception layer, so dispatch preflight, Worker-side result checks, and main-session terminal validation provide the correctness boundary without adding custom MCP glue (governs R4, R5, R6, R20).

### High-Level Technical Design

*Architectural guidance only; this diagram is the lifecycle contract, not implementation code.*

```mermaid
flowchart TD
    S[not_started] --> D[dispatched]
    D --> P[preflight]
    P --> R[running]
    R -->|phase heartbeat| R
    R -->|valid terminal receipt| C[completed]
    R -->|recoverable tool error| X[retry_pending]
    R -->|deadline or missing heartbeat| X
    R -->|invalid input or host failure| B[blocked]
    X -->|new task and valid receipt| C
    X -->|second failure| B
    C --> H[main session hot-seals once]
    H --> D[recommendation count gate]
    B --> O[append one blocked diagnostic]
    O --> N[independent matches continue]
    D -->|all requested cards present| Q[append recommendation]
    D -->|any blocked or missing card| F[refuse complete table]
```

The Worker emits a compact status receipt at preflight, each official-tool phase boundary, retry, and terminal completion. The receipt carries only match identity, phase, last successful action, last tool call, error class, retry count, attempt, official `task_id`, and disposition. The full analytical contract remains the existing `announce.comprehensive_assessment` plus `announce.memory_summary`.

The supervisor validates the receipt and match identity before handing it to the single writer. A completed receipt is sealable only after the official task receipt is valid. A blocked receipt is never converted into a contract card and never contributes to a complete recommendation count.

The batch lifecycle is `prepared -> dispatching -> draining -> complete | incomplete`. A resumed batch reads the journal checkpoint and official workflow status before dispatching only unsealed matches.

### Implementation Constraints

- Preserve `announce.memory_summary.card_version: 3` and all existing twelve contract-card blocks.
- Preserve the official EvoOntology, Graphify, and sports-math interfaces; the supervisor coordinates them but does not wrap or replace them.
- Use `skills/deep-analysis/references/04-Worker可靠性协议.md` as the only lifecycle owner; `03-裁决与交接.md` remains the only `announce` and hot-seal owner.
- Keep host-specific dispatch names out of `AGENTS.md` and skill contracts.
- Keep exact timeout values out of football-domain rules; the host dispatch envelope supplies the bounded wait policy, and the receipt records the effective policy when a timeout occurs.
- Keep the main session as the only writer of `data/{销售日}/journal.md`; Workers return receipts and never write the journal, code, or Git history.
- Use `(sales_date, matchId, analysis_version)` to deduplicate seals; `attempt` and `event_id` explain retries but never create a second analytical card.

### Assumptions

- The active host can either expose a bounded wait and heartbeat observation or return an explicit host-failure result; it cannot silently leave the supervisor waiting.
- The existing `finish_ontology_task` in-memory receipt remains the authoritative task-completion proof.
- This repository has no automated test tree; behavior will be verified by contract scans and a controlled multi-match host run rather than by adding a new test framework.
- Current data-ingest Worker commands remain the existing `match-scraper` contract; this plan targets the deep-analysis Worker lifecycle that caused the observed multi-match stalls.

### Sequencing

1. Define the compact Worker receipt and terminal-state contract beside the existing deep-analysis handoff.
2. Wire preflight, heartbeat, bounded wait, failure classification, and one current-match retry into the host-agnostic routing rules.
3. Gate hot sealing and recommendation assembly on validated terminal receipts, with idempotent match-card persistence.
4. Extend post-review and operational checks to preserve blocked reasons, then run static and behavioral verification.

### System-Wide Impact

- **Main session:** receives short lifecycle updates and retains control of journal writes and final delivery counts.
- **Analysis Workers:** receive only the locked match packet and required evidence, then return a compact terminal receipt instead of long internal reasoning.
- **Official tool layer:** remains unchanged; errors become typed inputs to the supervisor rather than hidden loops.
- **Journal and recommendation:** completed cards remain the only source for the complete table; blocked matches remain visible but cannot be silently omitted.
- **Post-review:** can distinguish a missing analysis from a blocked Worker and can preserve the stated cause without inventing a prediction.
- **Graphify:** core skill/reference edits require the existing incremental graph synchronization and health check before Git publication.

### Risks and Dependencies

- **False timeout during legitimate deep reasoning:** use phase-boundary heartbeats and host-owned bounded waits; do not use a domain-specific short wall-clock cutoff.
- **Retry duplicates a sealed card:** apply the match identity and analysis-version idempotency check before every journal write.
- **Worker reports success before persistence:** the supervisor counts a match only after the single writer confirms the journal seal.
- **Gateway or host disconnect:** classify it as host failure, report the last observed phase and tool, retry only the current match once, and keep unrelated matches moving.
- **Cross-host behavior drift:** verify the same receipt fields and terminal states in each supported host; do not encode private host API names in the project rules.

### Documentation and Operational Notes

The user-facing failure line must be plain Chinese and contain the match, phase, last action, tool, error class, retry count, and final disposition. Normal heartbeats stay silent; only a blocked or completed terminal result reaches the final report. The existing `CRON_FAILURE` convention remains the scheduler-level wrapper for delivery failures.

---

## Implementation Units

### U1. Define the compact Worker receipt

- **Goal:** Establish one host-neutral lifecycle and terminal-result contract for deep-analysis Workers without changing the analytical card schema.
- **Requirements:** R1, R3, R5, R6, R12, R15, R18, R20; KTD1, KTD2, and KTD7.
- **Dependencies:** None.
- **Files:** `skills/deep-analysis/SKILL.md`; `skills/deep-analysis/references/03-裁决与交接.md`; `skills/deep-analysis/references/04-Worker可靠性协议.md`; `AGENTS.md`.
- **Approach:**
  1. Add the lifecycle pointer to the existing deep-analysis run console.
  2. Define receipt fields and state transitions once in the new reliability reference; keep `announce` and hot-seal ownership in `03-裁决与交接.md`.
  3. Leave `AGENTS.md` with a short routing pointer rather than copying the receipt schema into the conductor file.
- **Patterns to follow:** Existing five-station state table in `skills/deep-analysis/SKILL.md`; `finish_ontology_task.final_answer` contract in `skills/deep-analysis/references/03-裁决与交接.md`; conductor-only boundary in `AGENTS.md`.
- **Test scenarios:**
  - A valid completed receipt for one locked match passes identity and terminal-state validation.
  - A receipt with a mismatched `matchId`, missing phase, or missing last action is rejected before handoff.
  - A receipt with a tool error or truncated result cannot be converted into `completed`.
  - A retry result retains the same match identity and does not alter `announce.memory_summary.card_version`.
- **Verification:** The lifecycle fields have one canonical owner, all skill pointers resolve to it, and no new MCP or journal-card schema is introduced.

### U2. Add bounded supervision and current-match recovery

- **Goal:** Make active work observable and ensure one stalled Worker cannot silently hold independent matches.
- **Requirements:** R2, R4, R5, R7, R8, R9, R10, R11, R17, R18, R20; KTD3, KTD4, and KTD7.
- **Dependencies:** U1.
- **Files:** `AGENTS.md`; `skills/deep-analysis/SKILL.md`; `skills/deep-analysis/references/04-Worker可靠性协议.md`; `skills/post-review/references/03-巡检与Evo环境.md`.
- **Approach:**
  1. Keep the existing `N <= 2` inline and `N >= 3` host-native dispatch rule, then add receipt checkpoints around preflight, phase transitions, retry, and terminal handling.
  2. Require the host dispatch envelope to provide a bounded wait policy; record the effective phase and last tool when the policy expires.
  3. Classify failures before retrying, interrupt the original official task, and permit one fresh retry task and event only for the current match; continue independent Workers and never restart the full batch.
  4. Reuse the existing post-review heartbeat boundary for scheduler-level failures instead of creating a second patrol state machine.
  5. On host restart, read the journal checkpoint and official workflow status, skip sealed matches, and preserve the single retry budget.
- **Patterns to follow:** `AGENTS.md` host-agnostic routing; `skills/post-review/references/03-巡检与Evo环境.md` heartbeat-versus-Cron boundary; structured error recovery already named in `AGENTS.md`.
- **Test scenarios:**
  - Three independent matches show phase receipts while all Workers are active.
  - A recoverable official-tool error triggers one retry for the same match and no retry for other matches.
  - A missing heartbeat or expired bounded wait interrupts the original task, creates one new retry task and event, and produces a timeout receipt with all required diagnostic fields.
  - An invalid input produces `blocked` without a blind retry.
  - A host that cannot expose bounded observability produces `host failure` instead of silent waiting or false completion.
  - Covers AE7: after host interruption, sealed matches are skipped and unsealed matches resume without a second retry budget.
- **Verification:** A controlled three-match run demonstrates visible progress, one-match isolation, one bounded retry, and a plain-language blocked report; no host-private API name appears in project instructions.

### U3. Make hot sealing idempotent and terminal-state aware

- **Goal:** Persist only validated completed matches and prevent retries or late Worker returns from duplicating journal cards.
- **Requirements:** R3, R6, R10, R12, R13, R14, R15; F1, F3, AE1, AE4, AE6; KTD2 and KTD5.
- **Dependencies:** U1, U2.
- **Files:** `skills/deep-analysis/SKILL.md`; `skills/deep-analysis/references/03-裁决与交接.md`; `skills/deep-analysis/references/04-Worker可靠性协议.md`; `skills/recommendation/SKILL.md`.
- **Approach:**
  1. Require the main session to validate the official task receipt and the compact Worker receipt before writing.
  2. Keep the existing one-match-one-patch hot-seal rule and use `(sales_date, matchId, analysis_version)` as the duplicate check before append.
  3. After the bounded retry is exhausted, append one compact blocked diagnostic under `## 深度分析`; do not count it as a contract card.
  4. Treat a late result after a blocked or retried Worker as a receipt to reconcile, not as permission for a second card.
  5. Let recommendation consume only already-sealed cards and preserve the existing single-writer boundary.
- **Patterns to follow:** `skills/deep-analysis/references/03-裁决与交接.md` atomic hot-seal contract; `skills/recommendation/SKILL.md` `Count(契约卡) ≡ N` gate and zero-shell attestation.
- **Test scenarios:**
  - A completed Worker result is sealed once before the next match is accepted.
  - The same completed result arriving twice leaves one contract card.
  - A blocked result creates no contract card and remains visible to the final count.
  - Recommendation refuses a complete table when the requested count exceeds sealed completed cards.
  - A final blocked result creates one diagnostic under `## 深度分析`, and a duplicate blocked result does not create a second diagnostic.
- **Verification:** The journal has one card per completed match, at most one final diagnostic per blocked match/version, retries do not duplicate cards, and recommendation never derives missing cards from raw Worker output.

### U4. Preserve failure evidence through delivery and review

- **Goal:** Make blocked analysis actionable to the user and to later post-review without turning a blocked run into a prediction.
- **Requirements:** R3, R8, R9, R10, R16, R17; F2, F4, AE3, AE5.
- **Dependencies:** U2, U3.
- **Files:** `skills/recommendation/SKILL.md`; `skills/post-review/SKILL.md`; `skills/post-review/references/03-巡检与Evo环境.md`.
- **Approach:**
  1. Add the blocked-receipt disposition to the existing recommendation stop line without changing the seven-column schema.
  2. Keep the complete-table gate strict: a blocked or missing match is listed as incomplete and prevents a complete recommendation table.
  3. Reuse post-review's existing distinction between process evidence, delivery status, and scoring; do not score a blocked Worker as a prediction.
  4. Read the one journal diagnostic as process evidence only; do not reconstruct a contract card from it.
  5. Preserve the existing scheduler-level `[CRON_FAILURE]` wrapper for delivery failures and include the Worker cause beneath it.
- **Patterns to follow:** `skills/recommendation/SKILL.md` input and count gates; `skills/post-review/SKILL.md` process-status separation and no-card alarm; `skills/post-review/references/03-巡检与Evo环境.md` patrol failure handling.
- **Test scenarios:**
  - A batch with one blocked match names the missing match and refuses the complete seven-column table.
  - A completed subset can be reported as partial progress without being labeled a complete batch or receiving the two-parlay section.
  - Post-review marks a blocked match as process-incomplete and does not score or invent a prediction.
  - A delivery failure retains the Worker cause and scheduler-level delivery status separately.
- **Verification:** The final response contains an explicit reason for every blocked match, while normal heartbeat traffic remains absent from user-facing output.

---

## Verification Contract

This repository has no automated test tree. The proof surface is the skill-contract text plus one controlled host behavior run; no new test framework or temporary test script is added.

| Check | Verification surface | Applies to | Pass signal |
| :--- | :--- | :--- | :--- |
| Receipt and state contract | `AGENTS.md`, `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/04-Worker可靠性协议.md`, `skills/deep-analysis/references/03-裁决与交接.md` | U1 | One owner defines receipt fields and terminal states; `announce` version 3 remains unchanged |
| Supervisor behavior | Controlled three-match host run | U2 | Phase visibility exists; one timed-out Worker reports all fields; other matches continue; retry count is at most one |
| Seal integrity | `data/{销售日}/journal.md` plus recommendation count gate | U3 | Completed matches seal once; blocked diagnostics persist once; blocked and duplicate results never create extra cards |
| Delivery and review | `skills/recommendation/SKILL.md`, `skills/post-review/SKILL.md` | U4 | Incomplete batches cannot receive a complete table; blocked matches are not scored |
| Architecture and SSOT | Graphify query plus incremental graph health check | U1-U4 | No duplicate lifecycle owner, no host-private dispatch name, and graph mirrors changed canonical docs |
| Regression boundary | Existing EvoOntology task receipt and current seven-table card shape | U1-U4 | Official tool flow, `card_version: 3`, seven-table coverage, and current recommendation columns remain intact |

### Behavioral Evaluation Scenarios

- A healthy three-match batch completes with three compact terminal receipts and three single-writer seals.
- One Worker stops after a named official tool call; the supervisor emits a timeout report, retries that match once, and continues the other two.
- The retry fails with a structured tool error; the match ends `blocked`, the final output names the exact cause, and no complete table is emitted.
- A duplicate late completion arrives after a successful seal; the journal remains one-card-per-match.
- A normal run produces no user-visible heartbeat or internal SQL narration.

---

## Definition of Done

- U1 defines one compact, host-neutral Worker receipt and leaves the existing `announce` contract and `card_version: 3` intact.
- U2 makes every Stage 2 analysis Worker observable, bounds waiting, records timeout causes, interrupts expired tasks, retries only the current match once, and continues independent matches.
- U3 keeps the main session as the only journal writer, persists one final blocked diagnostic when needed, and proves one-match-one-card idempotency across retries and late results.
- U4 prevents incomplete batches from receiving a complete recommendation table or two-parlay section and preserves blocked reasons for post-review.
- All four units pass the Verification Contract without adding a custom MCP tool, changing EvoOntology, changing algorithms, changing scrape endpoints, or changing the SQLite schema.
- The changed canonical docs have no duplicated lifecycle rule, no host-private dispatch name, and no hidden success path for errors or truncated results.
- Graphify incremental synchronization and its health check complete after core documentation changes.
- Abandoned experimental text, temporary artifacts, and dead-end protocol variants are removed before the work is declared complete.

