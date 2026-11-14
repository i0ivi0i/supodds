---
title: "Refactor Supodds Docs, Skills, Wiki (OKF v0.2), and EvoOntology v8 for Deterministic High-Speed Execution"
type: refactor
date: 2026-11-15
execution: knowledge-work
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
doc_review: settled
---

## Goal Capsule

Stage 2 deduction (`deep-analysis`) and multi-match batches (`N=3..6`) currently suffer severe multi-turn drag (historically up to `8–9` hours for `6` matches; `15–99m` in `2026-11-14` batches due to LLM turns, stream disconnects with duplicate dispatches, `148 KB` daily `journal.md` overflows, serial M1/Polymarket prep, and `3m04s` / `41` calls even on single match `2981514`), status payload bloat (`ontology_workflow_status` dumped `354,951` chars on `2026-11-14`), `read_file` overflows (`> 46,080` B) on Batch 1 ontology resolution (`88,250` B) and `5` oversized concept cards (`48–84 KB`), `1,137`-line `devig_oo_epc_batch` returns across all `21` books, plus cross-handicap `ev_sql_08` / `ev_sql_09` false rebound spikes. This refactor aligns EvoOntology (`ontology_v8`) to official Knowledge-Execution Separation, restructures `deep-analysis` into a single `< 40 KB` Worker Execution Manual, decomposes oversized Wiki concepts cleanly under official Google OKF v0.2 (`< 46,080` B per file, zero paper/rule loss), offloads verbose per-match cards to `data/{销售日}/cards/{matchId}.yaml` (`journal.md < 40 KB`), filters `devig_oo_epc_batch` to `8` core non-Sporttery bookmakers (`~400` lines), batches M1 + Stage 3 Polymarket discovery, and upgrades Gate 5 to both a turn/latency-split single-match stress test and an `N=3` concurrent end-to-end batch benchmark—with zero loss in 1X2 prediction accuracy.

**Success Benchmark Target:** All `OKF v0.2` Wiki files stay `< 46,080` B with zero paper/citation deletion; `deep-analysis` `SKILL.md` Worker manual `< 40,000` B (bundle `<= 55,000` B); `AGENTS.md <= 16,000` B; `$other <= 87,000` B via explicitly mapped non-prediction redundancy trims; daily `journal.md < 40 KB` via `cards/{matchId}.yaml` archival; `ontology_v8` passes `validate_semantics` (`passed == true`, `errors == []`) with Batch 1/2 `resolve_ontology_task < 46,080` B and zero cross-handicap `delta_w_late` leaks on `2981514` (`47`/`48`) without any time-window lock; Stage 2 runs in `<= 20` tool calls with separate LLM-turn/tool-latency pass criteria plus `N=3` concurrent full-pipeline verification.

**Key Constraints:** Strictly preserve open-source host-agnostic specs (`AGENTS.md` cannot depend on Antigravity-only `/run-workflow`); maintain zero temporary scripts (`.py/.ps1/.js/.sh`) in workspace execution; do not weaken any 1X2/AH/OU pricing rule or paused Poisson posture; conform strictly to official `ruc-datalab/EvoOntology` (`build-ontology/SKILL.md#L197-201`, `ontology-schema.md#L606-615`, `workflow.py`) and official `GoogleCloudPlatform/open-knowledge-format` (`OKF-SPEC-v0.2.md` §3, §8, §11); treat `.evoontology/versions/ontology_v7` as immutable baseline without claiming a 30-trajectory `EvolutionSession` pass.

## Product Contract

### Target Users and Scope

Open-source football pricing/odds analysis operators running Supodds across heterogeneous agent hosts (Claude Code, Codex, OpenClaw, Antigravity) across Stages 0–3 and M2 post-review, alongside the workspace `.evoontology/` semantic layer.

### Core Requirements

R1. Preserve 1X2 Prediction Fidelity and Downstream Consumer Contracts: Maintain 100% of existing game-theory judgment rules (`W1`–`W7`, 10-step deduction, `Anti-Injury-Bait`, `De-bubbling vs Liquidation`, three-outcome exclusion logic, and non-Poisson rule) plus every downstream field consumed by `recommendation` and `post-review`. Keep `21/21` Euro coverage verification (`FULL`/`PARTIAL`/`BLOCKED`) and `1129` vs `177` scissor checks intact in Stage 2 SQL, while passing **only the `8` core non-Sporttery tier-1 bookmakers** (`平博 177, 必发 2, 皇冠 545, Bet365 281, 澳彩 80, 香港马会 432, 威廉希尔 115, 立博 82` — strictly excluding `1129 中国体彩` and minor retail shops) into `devig_oo_epc_batch` (~`400` lines `< 800`, eliminating tool output overflow and minor-shop noise with zero `sports-math` MCP code modifications).

R2. Official EvoOntology Knowledge-Execution Separation & Single-Pass Resolution (`ontology_v8`): Follow official `ruc-datalab/EvoOntology` (`build-ontology/SKILL.md#L197-201`, `ontology-schema.md#L507-561, L606-615`) strictly: store ONLY meanings, mappings, constraints, relations, and compact ~200B reproducible SQLite verification records (`ev_v0_*`, `ev_v1_*`, `ev_cid_dict`) inside `ontology_v8`, eliminating repeated multi-KB `ev_sql_0*` report templates from semantic resolution JSONs (`Batch 1/2` drop from `88,250` B to `~10–15 KB`, zero `block` constraints or relations left ungrounded—re-grounding the 6 SQL-only constraints and 6 SQL-only relations onto `ev_v0_*`/`ev_cid_dict`). Consolidate the `6` deterministic anti-hallucination giant CTE execution queries (`execute_ontology_query` natively supports `<= 1,000,000` B SQL and `<= 100` rows per `workflow.py#L256,L274`) cleanly in the Worker Execution Manual (`SKILL.md` / `01`) using an explicit **7-bookmaker CID (`1,3,8,12,42,47,48`) spine** on consolidated AH/OU queries so missing static snapshots (`2996550`) never drop movement rebounds, updating expected AH keyframe ceiling to `<= 95` (`3073713` = `86` rows, `truncated=false`), splitting by CID groups ONLY if `truncated=true` (never truncating via destructive `LIMIT`), and removing stale `ev_sql_02..09` citations from `wiki/index.md` and `02-三盘定价.md`.

R3. Lock-Free Same-Line Trough Isolation & Prior-Line Context (`ev_sql_08` / `ev_sql_09` Replacements): Remove fallback cross-line trough mixing (`r.盘口 = l.最新盘口` strictly) AND delete the outer `COALESCE(t.拐点最低上盘水, l.最新上盘水)` / `COALESCE(t.拐点最低大球, l.最新大球)` wrappers so missing same-line prior troughs return explicit **`NULL`** + `cross_line_no_prior_trough` (zero fake `0.0` deltas on `2981514` books `47`/`48`). **Explicitly FORBID any `T-6h` temporal cutoff lock** so pre-match analysis works 24/7 at any lead time (`T-48h` through `T-10m`), while always projecting the trough's exact timestamp + hours-before-kickoff and projecting companion **pre-jump closing water (`前盘口收盘水位`)** when `cross_line_no_prior_trough` occurs.

R4. Single-Book Self-Contained Stage 2 Worker Manual (`deep-analysis`): Retire `REF01..03_LOADED` / `WORKER_PROTOCOL_LOADED` stop-line gates (`skills/deep-analysis/SKILL.md#L40-50`) and `#L144`'s inline L2 ban. Consolidate mandatory Stage 2 Worker instructions, the `6` anti-hallucination CTE SQL recipes, `8`-bookmaker `devig_oo_epc_batch` filter, `W1`–`W7` rules, and slim `card_version: 3` + `cards/{matchId}.yaml` contract into a single self-contained `skills/deep-analysis/SKILL.md` (`< 40,000` B; total `SKILL.md` + slimmed `01`–`04` `<= 55,000` B), isolating `04-Worker可靠性协议.md` strictly as parent-scheduler recovery protocol outside Worker boot reads, and setting Gate 5's realistic Stage 2 call ceiling to `<= 20` calls (including Graphify `x3` and OKF Wiki lookups).

R5. Google OKF v0.2 Progressive Decomposition & Zero-Deletion Integrity (`wiki/`): Strictly follow `GoogleCloudPlatform/open-knowledge-format` (`OKF-SPEC-v0.2.md` §3, §8, §11): leave all already-single-read concept cards (`01,02,04,08,09,10,11` < `46,080` B) untouched; orthogonally decompose ONLY the 5 oversized cards (`03`: `81,618` B; `05`: `84,176` B; `06`: `60,141` B; `07`: `48,471` B; `12`: `56,101` B) via OKF §3 `1 Concept = 1 File` + clean conceptual subdirectories + sub-`index.md` progressive disclosure (NEVER creating `wiki/references/` or `wiki/raw/`) so EVERY `.md` file is strictly `< 46,080` B with **100% preservation of all 19 academic papers, formulas, and empirical tables**; slim `wiki/index.md` (`29,213` B) into an OKF §8 progressive TOC (`<= 15,000` B, updated 6 canonical query IDs); add OKF v0.2 conformance + `#L...` anchor link validation in Gate 2.

R6. Task Lifecycle Closeout, Polling Ban, and Concurrency-Safe Lease Hygiene: Remove routine `ontology_workflow_status` calls from BOTH `skills/post-review/SKILL.md` (`#L31, #L67`) AND `skills/post-review/references/03-巡检与Evo环境.md` (`#L87, #L112`), delete obsolete `{matchId}.md` regeneration (`03#L55`), expand Gate 4 grep across all `skills/**/*.md` (excluding `03 §1.1` anomalous stale-task triage), enforce immediate `finish_ontology_task(status="interrupted"|"failed")` closeout, and replace global `running == 0` blocks with owner+TTL stale-lease cleanup during M1 preflight so parallel `N>=3` batches never collide.

R7. `journal.md` Ledger Split, Targeted Safe Trims (`$other <= 87,000`), and M1/Stage 3 Batch Acceleration:
- Offload heavy sealed `ten_steps` / `coverage_manifest` YAML payloads into per-match `data/{销售日}/cards/{matchId}.yaml` archives while keeping daily `data/{销售日}/journal.md` as a slim `< 40,000` B session index + `## 推荐` + `## 赛后复盘` (maintaining read fallback compatibility with pre-split legacy `journal.md` logs across `AGENTS.md §2.1`, `recommendation`, and `post-review`).
- Narrow `03-裁决与交接.md` redundant YAML collapse strictly to `lines 252-351` (preserving `lines 353-371` Four Conservation Laws + `final_answer` schema), update `count_event_id` on `L143` and `L360`.
- Achieve `$other <= 87,000` B (`>= 20%` reduction across `post-review`, `recommendation`, `match-scraper`) strictly via an enumerated safe-cut table (collapsing repetitive worked examples/prose across `post-review/01`–`03`, `recommendation`, `match-scraper`, strictly forbidding deletion of ANY `1X2` wisdom, `SCORE-PROVENANCE-GATE`, 7-column contract, or ingest rules).
- Pull M1 batch optimization (`validate_semantics` cached `1x`/slate + streamlined prep) and Stage 3 Polymarket discovery batching (`1x` Gamma `/events?series_id={id}` call per distinct league + CLOB depth verification, skipping redundant per-match market-page browser visits when API confirms `slug` + liquidity) directly into `U4`.

R8. Host-Agnostic Central Router (`AGENTS.md`): Slim `AGENTS.md` (`28,803` B -> `<= 16,000` B) preserving all 10 Hard Gates, Stages 0–3 routing, SSOT/zero-coupling rules, `N<=2` inline vs `N>=3` generic parallel Worker dispatch, Dual-State Permission Handoff, bounded `journal.md` / `cards/{matchId}.yaml` boot discipline, 16+10 principles, and `H1`–`H3` hard habits.

### Key Decisions

KD1. Versioned Ontology Publication (`ontology_v8`): Publish ontology query and cross-reference fixes as `ontology_v8` via `save_version`, `validate_semantics`, and `set_active_version` / `annotate_ontology_version`, preserving immutable `ontology_v7` as rollback baseline without mislabeling maintenance as a 30-trajectory `EvolutionSession`. Governs R2, R3.

KD2. EvoOntology Knowledge-Execution Separation & 7-CID Spine: Keep only lightweight ~200B SQLite validation evidence inside `ontology_v8` JSONs per `build-ontology/SKILL.md#L198` while placing the `6` deterministic anti-hallucination CTE SQLs (7-CID outer spine + same-line lock-free rebound + CID-split `> 100`-row fallback) in the single Stage 2 Worker manual for `execute_ontology_query`. Governs R1, R2, R3.

KD3. Single-Book `< 40 KB` Stage 2 Worker Manual: Consolidate all runtime Worker execution rules, 6 CTE SQLs, 8-bookmaker `devig_oo_epc_batch` filter, W1–W7 checks, and `cards/{matchId}.yaml` contract into `skills/deep-analysis/SKILL.md` (retiring `REF01..03` stop-line gates), isolating `04` purely as parent recovery spec. Governs R1, R4.

KD4. Google OKF v0.2 Orthogonal Subtopic Decomposition Over Destructive Deletion: Split overloaded `> 46,080` B Wiki concept cards into OKF §3/§8 sub-concepts (`< 46,080` B each, zero lost papers/tables) paired with `#L` anchor checking in Gate 2, instead of arbitrary deletion or touching compliant cards (`01,02,04,08..11`). Governs R1, R5.

KD5. Owner+TTL Lifecycle Governance, `cards/{matchId}.yaml` Archive, & M1/Stage 3 Slate Batching: Replace global `running == 0` and routine `ontology_workflow_status` polling cleanly; offload per-match deep YAML out of `journal.md`; batch Gamma discovery per league in Stage 3; enforce `$other <= 87 KB` solely through non-predictive prose deduplication guarded by Gate 2. Governs R6, R7, R8.

### Acceptance Criteria

- Live **dual Gate 5 benchmark**: (a) Single-match stress run on a real injured/multi-line DB passes `<= 20` tool calls with separate LLM-turn count and tool-wait latency caps, `0` oversized file reads, and `0` truncations (`devig_oo_epc_batch` `8`-bookmaker filter ~`400` lines `< 800`); (b) Concurrent **`N = 3` match full-pipeline batch benchmark** (Stage 1 -> M1 batched setup -> parallel Stage 2 Workers -> serial per-match `cards/{matchId}.yaml` + `journal.md` sealing -> batched Stage 3 Polymarket 7-column delivery) completes with single-dispatch idempotency (zero duplicate match reruns) and clean stream-disconnect / `TTL` recovery.
- `ontology_v8` passes `validate_semantics` (`passed == true`, `errors == []`), `.evoontology/active.json == "ontology_v8"`; Batch 1 and Batch 2 `resolve_ontology_task` payloads sit well below `46,080` B (~`10–15 KB` each) with `0` ungrounded block constraints/relations; `2981514` (`47`/`48`) rebound query returns `NULL` / `cross_line_no_prior_trough` + prior-line closing water without any `T-6h` lock.
- All `OKF v0.2` files under `skills/deep-analysis/wiki/` measure `< 46,080` B; `wiki/index.md <= 15,000` B; `deep-analysis/SKILL.md < 40,000` B (bundle `<= 55,000` B); `AGENTS.md <= 16,000` B; `$other <= 87,000` B; daily `journal.md < 40,000` B with `cards/{matchId}.yaml`.
- Gate 2 passes zero-regression checks (`PRESERVATION_OK`), OKF v0.2 conformance, `#L...` anchor validity, and Gate 4 returns `0` forbidden polling hits across `skills/**/*.md` outside `03 §1.1`.

### Deferred and Out of Scope

#### Outside This Scope

- Modifying production Python code in `skills/match-scraper/scripts/ingest_spider.py` or external MCP servers (`sports-math`, `ruc-datalab/EvoOntology`). (Notice `devig_oo_epc_batch` compact payload is achieved cleanly without MCP code changes via `R1`'s `8`-core-bookmaker filter!)
- Altering football market-pricing theory, `W1`–`W7` rules, 1X2/AH precedence, paused Poisson status, or running historical-result parity A/B score-matching (`1/6` skipped cleanly by owner).
- Executing a full 30-trajectory `EvolutionSession` benchmark or editing host-global files outside workspace.

#### Deferred to Follow-Up Work

- Optional upstream `compact` flag request to `sports-math` MCP only if `21`-bookmaker batch devigging is ever re-enabled later.
- Full 30-trajectory `EvolutionSession` validation run after accumulating clean post-refactor live match trajectories under `ontology_v8`.

## Planning Contract

### Key Technical Decisions

KTD1. Strictly Host-Agnostic Core Specs With External Orchestrator Hooks (session-settled: user-directed — open-source specs never hardwire Antigravity-only tools). Governs R8.

KTD2. Knowledge-Execution Separation in `ontology_v8` (session-settled: user-approved per official `build-ontology/SKILL.md#L197-201` + `ontology-schema.md#L606-615`): Keep only ~200B SQLite validation evidence (`ev_v0_*`, `ev_v1_*`, `ev_cid_dict`) in `ontology_v8` JSONs (`constraints.json`, `relations.json`, `terms.json`, `mappings.json`), re-grounding the 6 constraints and 6 relations that previously carried only `ev_sql_0*`; move the 6 canonical anti-hallucination giant CTE SQLs to execution-layer `SKILL.md` (`execute_ontology_query`). Governs R2.

KTD3. Six Grain-Safe Canonical Read Queries Anchored on Explicit 7-CID Spine (session-settled: user-approved per `workflow.py#L274-278`):
1. `球队基本情况` (match info + injuries + lineups, ~56 rows; split by `数据类型` only if `truncated=true`).
2. `欧指 + 欧指变盘` consolidated `1`-row/bookmaker full-cycle profile (`<= 21` rows).
3. Explicit `7`-CID spine (`1,3,8,12,42,47,48`) `LEFT JOIN` `亚盘` snapshots + lock-free same-line rebound (`<= 40` rows; preserves movement rebounds even when static `亚盘` lacks rows).
4. Explicit `7`-CID spine `LEFT JOIN` `大小球` snapshots + lock-free same-line rebound (`<= 40` rows).
5. `亚盘变盘` keyframes (`<= 95` rows baseline; `3073713` = `86` rows `truncated=false`; split by CID groups `1,3,8,12` vs `42,47,48` ONLY if `truncated=true`, zero destructive `LIMIT`).
6. `大小球变盘` keyframes (`<= 95` rows baseline; same CID split on `truncated=true`).
`count_event_id` reuses primary `event_id` whenever `truncated=false`. `8` non-Sporttery core books (`177,2,545,281,80,432,115,82`) go to `devig_oo_epc_batch` (~`400` lines). Governs R1, R2, R4.

KTD4. Lock-Free Same-Line Scope + Non-NULL Honesty + Prior-Line Bridge (session-settled: user-approved): Filter rebound trough strictly by `WHERE r.盘口 = l.最新盘口`, remove outer `COALESCE` so absent intra-line prior troughs return `NULL` + `cross_line_no_prior_trough`, project companion `prior_line_closing_water` (`前盘口收盘水位`) alongside `cross_line_no_prior_trough`, and keep **zero time-window lock** (`T-6h` cutoff banned) while surfacing exact trough timestamps and hours-to-kickoff. Governs R3.

KTD5. Single-Book `< 40 KB` Worker Manual + `cards/{matchId}.yaml` Per-Match Archive (session-settled: user-approved): Consolidate Worker runtime execution into `skills/deep-analysis/SKILL.md` (`< 40 KB`), drop `REF01..03` stop-lines & `#L144` ban, offload bulky `ten_steps`/`coverage_manifest` to `data/{销售日}/cards/{matchId}.yaml` keeping `journal.md < 40 KB`, and isolate `04-Worker可靠性协议` as parent-only scheduler doc. Governs R4, R7.

KTD6. Google OKF v0.2 Subtopic Decomposition + Owner/TTL Concurrency Leases (session-settled: user-approved): Orthogonally split oversized concept cards (`03,05,06,07,12`) into OKF §3 sub-concepts (`< 46,080` B, zero lost papers), streamline `wiki/index.md` to OKF §8 TOC (`<= 15 KB`), verify `#L...` links in Gate 2, remove `03#L55,87,112` polling/dead steps, replace global `running == 0` with owner+TTL lease preflight cleanup, add safe non-prediction `$other` trims (`<= 87,000` B), and batch M1 + Stage 3 Polymarket Gamma discovery per league. Governs R5, R6, R7.

### Alternatives Considered

- **Merge all tables into 1–2 giant `UNION` queries**: Rejected (`> 100`-row cap triggers EvoOntology `truncated=true`).
- **Force `<= 40,000` B cuts across all 11 concept cards by deleting academic prose**: Rejected per user adherence to Google `OKF v0.2` — orthogonal decomposition preserves 100% of knowledge while keeping every file `< 46,080` B.
- **Lock rebound troughs inside `[T-6h, kickoff]`**: Rejected by user because matches must remain analyzable at any lead time (`24/7` readiness).
- **Modify `sports-math` MCP server for compact `devig_oo_epc_batch` output**: Unnecessary once filtering `devig_oo_epc_batch` to the `8` core non-Sporttery bookmakers (`~400` lines `< 800`, cleaner OO-EPC signal, zero cross-repo code changes).

### High-Level Technical Design

#### Component Ownership and SSOT Topology

```mermaid
flowchart LR
  AGENTS["AGENTS.md (Host-Agnostic Scheduler <=16KB)"] --> SCRAPER["match-scraper (Stage 0-1 DB + meta.md)"]
  AGENTS --> PR_M1["post-review M1 (1x validate/slate + TTL lease check + ev_m1_probe)"]
  PR_M1 --> EVO["EvoOntology v8 (Pure Schema + ~200B SQLite Proofs)"]
  AGENTS --> WORKER["deep-analysis/SKILL.md (<40KB Single Worker Manual + 6 CTE SQLs)"]
  WORKER --> EVO
  WORKER --> MATH["sports-math (1x devig_oo_epc_batch: 8 Core Non-Sporttery Books ~400 lines)"]
  WORKER --> WIKI["OKF v0.2 Wiki (Every file <46KB, index <=15KB) + graphify"]
  WORKER --> CARDS["data/{date}/cards/{matchId}.yaml + journal.md (<40KB index)"]
  CARDS --> RECO["recommendation (Per-Series Gamma Batch + CLOB -> 7-Col Table)"]
  CARDS --> PR_M2["post-review M2 (worker_receipt + cards fallback + evolution_status)"]
```

#### Bounded Stage 2 Execution & Concurrent Dispatch Flow

```mermaid
sequenceDiagram
  participant Scheduler as Main Session (M1 Done + TTL Clean)
  participant Worker as Stage 2 Worker
  participant Evo as EvoOntology MCP v8
  participant Math as sports-math + OKF Wiki
  Scheduler->>Worker: M1 ticket (task_id, db_path, sha256, ontology_version)
  Worker->>Worker: Read SKILL.md (<40KB) + wiki/index.md (<=15KB)
  Worker->>Evo: 1x browse_semantics + 2x resolve_ontology_task (~10-15KB each)
  Worker->>Evo: 6x execute_ontology_query (7-CID Spine, <=100 rows, lock-free rebound)
  Worker->>Math: 1x devig_oo_epc_batch (8 Core Books, ~400 lines) + <=2x OKF Wiki + <=3x Graphify
  Worker-->>Scheduler: Compact verdict + card YAML + worker_receipt
  Scheduler->>Evo: finish_ontology_task(completed) + verify receipt
  Scheduler->>Scheduler: Write cards/{matchId}.yaml + 1-line journal.md seal
```

#### Ontology Task Lifecycle State Machine (Owner + TTL Concurrency Safe)

```mermaid
stateDiagram-v2
  [*] --> ReadyPool: Active leases healthy (stale TTL cleaned by M1)
  ReadyPool --> RunningTask: M1 start_ontology_task + ev_m1_probe
  RunningTask --> Completed: pending-seal verified -> finish_ontology_task(completed) -> cards/journal seal
  RunningTask --> Interrupted: Timeout / Diagnostic / User Abort -> finish_ontology_task(interrupted)
  RunningTask --> Failed: Missing core 4 / DB drift -> finish_ontology_task(failed)
  RunningTask --> StaleLeaseReclaimed: Owner dead > TTL -> M1 finish_ontology_task(interrupted)
  Completed --> ReadyPool: Receipt + trajectory archived (zero status poll)
  Interrupted --> ReadyPool: Clean closeout
  Failed --> ReadyPool: Stop-line preserved
  StaleLeaseReclaimed --> ReadyPool: Lease cleared safely
```

### Dependencies and Risks

| Dependency or Risk | Affected Units | Severity | Mitigation |
| :--- | :--- | :--- | :--- |
| Splitting oversized OKF concept cards shifts headings and `#L...` anchor citations across `03-巡检与Evo环境.md` and `playbooks/` | U3, U4 | High | Run automated Gate 2 OKF v0.2 frontmatter + relative link + `#L...` line-bound verifier after `U3` and `U4` settle. |
| Aggressive `$other <= 87,000` B trimming inside `post-review`/`recommendation`/`match-scraper` clips a judgment or provenance clause | U4 | High | Use an explicit per-file safe-cut table touching ONLY duplicated boilerplate/tables (`0` edits to 1X2 rules/gates), guarded by expanded Gate 2 tokens. |
| High-volatility archival matches exceed `100` rows on `亚盘变盘` or `球队基本情况` | U1, U2 | Medium | Explicitly encode 7-CID two-batch fallback (`(1,3,8,12)` + `(42,47,48)`) and `数据类型` subtype split only when `truncated=true`; avoid destructive `LIMIT`. |
| New `data/{销售日}/cards/{matchId}.yaml` offload breaks lookup on pre-split `data/*/journal.md` archives | U2, U4, U5 | Medium | Require backward-compatible read order (`cards/{matchId}.yaml` if exists, else `rg -n` header + `StartLine/EndLine` read from legacy `journal.md`). |
| `ontology_v8` validation or MCP schema regressions during migration | U1 | High | Derive strictly from untouched `ontology_v7` via `save_version` + `validate_semantics` (`passed=true, errors=[]`), verifying `2981514` & `3073713` read-only before `set_active_version`. |

## Implementation Units

### U1. Publish Official-Aligned ontology_v8 (Knowledge-Execution Separation + Same-Line Lock-Free Spec)

**Governs:** R2, R3 (implements KD1, KD2, KTD2, KTD4).

**Target Files:**
- `.evoontology/versions/ontology_v8/terms.json`
- `.evoontology/versions/ontology_v8/constraints.json`
- `.evoontology/versions/ontology_v8/relations.json`
- `.evoontology/versions/ontology_v8/mappings.json`
- `.evoontology/versions/ontology_v8/evidence.json`
- `.evoontology/active.json`

**Approach:**
1. Clone `ontology_v7` cleanly via `save_version(workspace=".evoontology", version="ontology_v8", records=...)`, keeping `ontology_v7` immutable on disk.
2. Follow official `ruc-datalab/EvoOntology` (`build-ontology/SKILL.md#L197-201` & `ontology-schema.md#L606-615`): move bulky `ev_sql_01`–`ev_sql_09` report templates OUT of `ontology_v8`'s semantic resolution payload (`terms.json`, `constraints.json`, `relations.json` `ev_sql_0*` counts -> `0`) and into `U2`'s execution manual for `execute_ontology_query`.
3. Re-ground all `10` table mappings, `20` `block` constraints (including the `6` previously SQL-only constraints: `con_seven_tables_zero_limit`, `con_ah_open_to_close_full_chain`, `con_three_market_mandatory_join`, `constraint_anti_injury_falsification`, `constraint_odds_devig_before_compare`, `constraint_handicap_movement_direction`), and all relations (including the `6` SQL-only relations in `relations.json#L157-230`) onto lightweight ~200B official SQLite verification records (`ev_v0_seven_tables`, `ev_v0_row_counts`, `ev_v0_team_info_shape`, `ev_v0_euro_sample`, `ev_v0_ah_ou_sample`, `ev_v0_movement_bounds`, `ev_v0_integrity`, `ev_v1_ah_multiline_vs_mainline`, `ev_cid_dict`), adding compact ~200B `ev_v1_*` SQLite verification records if any specific constraint/relation needs tighter schema-column proof.
4. Update `mappings.json` grain/filter/description metadata to reflect the `6` canonical queries (including explicit `7`-CID spine for AH/OU and lock-free `WHERE r.盘口 = l.最新盘口` semantics).
5. Validate via `validate_semantics(workspace=".evoontology", version="ontology_v8")` (`passed=true, errors=[]`); verify Batch 1 (5 core terms) and Batch 2 (the 5 named terms from `01-看数与物理基准.md#L25`, `maxItems: 5`) `resolve_ontology_task` outputs shrink from `88,250` B down to `< 25,000` B each while still returning all `20` `block` constraints and `10` mappings; activate via `set_active_version(version="ontology_v8")` + `annotate_ontology_version`.

**Execution note:** Author changes exclusively via official `evolve-ontology` MCP tools. Verify consolidated canonical CTE execution SQLs read-only against `2981514.db`, `2996550.db` (missing-static AH case, if present), and `3073713.db` (`86`-row AH moves) inside a bounded test task closed cleanly via `finish_ontology_task(status="interrupted")`.

**Test Scenarios:**
- **Official Knowledge-Execution payload reduction:** Batch 1 & Batch 2 `resolve_ontology_task` calls return `skipped == []`, all `20` `block` constraints + `10` table mappings grounded with `ev_v0_*`/`ev_v1_*`/`ev_cid_dict`, zero missing/empty constraint evidence arrays, and `< 25,000` B per batch.
- **Lock-free same-line rebound (`2981514` books `47` and `48`):** Consolidated AH rebound CTE returns `NULL` + `cross_line_no_prior_trough` + companion `前盘口收盘水位` (NOT fake `0.28`/`0.22` or `0.0`), with zero `T-6h` temporal lock (verified at `T-48h`/`T-12h` timestamps too).
- **7-CID spine missing-static tolerance & `3073713` keyframe safety:** Query #3/#4 never drops movement rebounds when static `亚盘` rows are absent; Query #5/#6 returns `86` AH keyframes cleanly on `3073713.db` with `truncated=false`.
- **Schema gate:** `validate_semantics` passes (`passed == true`, `errors == []`).

---

### U2. Single-Book Stage 2 Worker Manual, Core-8 Devig Filter, and `cards/{matchId}.yaml` Offload

**Governs:** R1, R2, R3, R4, R7 (implements KD2, KD3, KTD3, KTD4, KTD5).

**Target Files:**
- `skills/deep-analysis/SKILL.md` (`14,994` B -> `< 40,000` B self-contained Worker manual)
- `skills/deep-analysis/references/01-看数与物理基准.md` (`23,496` B -> compact detail appendix)
- `skills/deep-analysis/references/02-三盘定价.md` (`26,862` B -> compact pricing appendix, stale `ev_sql_*` updated)
- `skills/deep-analysis/references/03-裁决与交接.md` (`32,651` B -> slim handover spec, YAML `252-351` collapsed while keeping `353-371` Conservation Laws + `final_answer`)
- `skills/deep-analysis/references/04-Worker可靠性协议.md` (`10,735` B -> slim parent-scheduler-only recovery protocol)

**Approach:**
1. Make `skills/deep-analysis/SKILL.md` (`< 40,000` B) the sole single-read boot manual for Stage 2 Workers: retire all `REF01..03_LOADED` / `WORKER_PROTOCOL_LOADED` stop-line gates (`#L40-50`) and `#L144`'s inline L2 ban; embed the fast-path workflow, all `6` copy-ready anti-hallucination CTE SQLs (7-CID spine, lock-free same-line rebound without `COALESCE` fake `0.0`, prior-line closing water, exact trough timestamp, and CID-split fallback on `truncated=true`), `W1`–`W7` hard checks, compact `card_version: 3` field contract, and `cards/{matchId}.yaml` dual-write output schema. Combined `SKILL.md` + slimmed `01`–`04` stays `<= 55,000` B (`01`–`04` become ultra-lean edge appendices; `04` applies ONLY to the Main Session scheduler).
2. Explicitly encode the **core-8 non-Sporttery `devig_oo_epc_batch` filter** (`平博 177, 必发 2, 皇冠 545, Bet365 281, 澳彩 80, 香港马会 432, 威廉希尔 115, 立博 82`; strictly excluding `1129 中国体彩` and minor shops) reducing `devig_oo_epc_batch` output from `1,137` lines to `~400` lines (`< 800`), while keeping full `21/21` Euro coverage checks and `1129` vs `177` scissor checks intact in Query #2.
3. Explicitly ban nonexistent `jq`, blocked `PRAGMA`, extra `COUNT(*)`/`VALUES` queries when `truncated=false` (`count_event_id = event_id` updated at `03-裁决与交接.md:143` and `L360`), and post-completeness tail loops.
4. Collapse verbose YAML examples (`03-裁决与交接.md:252-351`, strictly preserving `353-371`) and formalize per-match offload: Worker returns compact verdict + `card_version: 3` fields; Main Session writes full `ten_steps` / `coverage_manifest` / thinking scratchpad to `data/{销售日}/cards/{matchId}.yaml` and appends ONLY a compact summary entry to `data/{销售日}/journal.md` (`< 40 KB` total).

**Execution note:** Cross-check `recommendation` and `post-review` consumer keys (`comprehensive_assessment.picks`, `decision.{primary,secondary,probabilities}`, `wiki_scan`, `wiki_hits`, `regime`, `market_vector`, `data_ref.worker_receipt`, `ten_steps`, `W1–W7`, `官方原生内存回执验签`, `七表零截断全覆盖守恒`, `final_answer`, `cards/{matchId}.yaml`) before editing.

**Test Scenarios:**
- **Single-manual Worker boot:** Stage 2 Worker boots with ONLY `skills/deep-analysis/SKILL.md` (`< 40,000` B) + `wiki/index.md` (`<= 15,000` B), executing `<= 20` total calls with `0` `REF01..03_LOADED` halts.
- **Core-8 `devig_oo_epc_batch` filter:** Call passes `<= 8` core bookmakers (never `1129`) returning `< 500` lines (`< 800`-line limit) while SQL Query #2 still audits `21/21` Euro coverage.
- **Handover & `cards/` schema parity:** All `recommendation` and `post-review` keys, Four Conservation Laws (`353-371`), and `cards/{matchId}.yaml` write path are explicitly specified; `SKILL.md` + `01`–`04` `<= 55,000` B.

---

### U3. Google OKF v0.2 Progressive Decomposition of Oversized Wiki Cards and Index Slimming

**Governs:** R1, R5 (implements KD4, KTD6).

**Target Files:**
- `skills/deep-analysis/wiki/index.md` (`29,213` B -> `<= 15,000` B OKF §8 progressive TOC, updated to 6 consolidated queries)
- `skills/deep-analysis/wiki/concepts/03-asian-handicap-and-euro-mapping.md` (`81,618` B -> decomposed `< 46,080` B per file)
- `skills/deep-analysis/wiki/concepts/05-forecast-evaluation-and-bias-audit.md` (`84,176` B -> decomposed `< 46,080` B per file)
- `skills/deep-analysis/wiki/concepts/06-bookmaker-industrial-organization-and-bettor-biases.md` (`60,141` B -> decomposed `< 46,080` B per file)
- `skills/deep-analysis/wiki/concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md` (`48,471` B -> decomposed `< 46,080` B per file)
- `skills/deep-analysis/wiki/concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md` (`56,101` B -> decomposed `< 46,080` B per file)
- Clean OKF v0.2 subtopic concept bundles under `skills/deep-analysis/wiki/concepts/evidence/` (each containing `index.md` + granular `<concept>.md` `< 46,080` B; **zero** `wiki/references/` or `wiki/raw/` directories)
- `skills/deep-analysis/wiki/log.md` (append OKF v0.2 decomposition entry)
- Untouched compliant files (strictly NOT edited): `concepts/{01,02,04,08,09,10,11}*.md`

**Approach:**
1. Follow official `GoogleCloudPlatform/open-knowledge-format` (`OKF-SPEC-v0.2.md` §3 `Bundle structure`, §8 `Index files`, §11 `Conformance`): keep core analytical definitions, theorems, mathematical equations, `Constantinou` 7-tier tables, `not:` boundaries, and operational rules in the 5 root `concepts/{03,05,06,07,12}*.md` files (each comfortably `< 46,080` B), and move bulky raw paper-by-paper empirical tables / extended post-review 19-paper footnotes (`05 §三/§4.2/§六`, `03 §三`, `06 §三`, `07 §三`, `12 §三`) cleanly into linked OKF v0.2 child concepts under `concepts/evidence/` (e.g., paired `index.md` + sub-concept `.md` with valid `type: Concept`, `status: stable`, `generated`, `verified`, `sources` frontmatter) so **0% of academic quotes, citations, or empirical tables are deleted** and every single `.md` reads in 1 call (`< 46,080` B).
2. Slim `skills/deep-analysis/wiki/index.md` cleanly to OKF §8 structure (`<= 15,000` B): progressive-disclosure directory + concise §三 9-row micro-feature routing table updated from `ev_sql_02..09` to U1/U2's `6` canonical queries + streamlined `draft` pool pointer, keeping OKF v0.2 root `okf_version: "0.2"`.
3. Update `generated.at` across edited OKF cards, verify every internal Markdown link & `#L...` anchor across `playbooks/`, `concepts/`, and `post-review/`, and log in `wiki/log.md`.

**Test Scenarios:**
- **Single-read OKF ceiling:** Every `.md` file across `skills/deep-analysis/wiki/**/*.md` (including all child sub-concepts) measures `< 46,080` B; `wiki/index.md <= 15,000` B; compliant concepts (`01,02,04,08..11`) unchanged.
- **Strict OKF v0.2 conformance (§11):** Zero `wiki/references/` or `wiki/raw/` directories; every non-reserved `.md` parses valid YAML frontmatter with non-empty `type`, `status`, `sources`, `not:`; `19` academic papers & physical page anchors preserved at `100%`.
- **Link & `#L` integrity:** Zero broken relative links or out-of-range `#L...` line anchors.

---

### U4. Lifecycle Lease Closeout, Polling Elimination, Safe `$other` Trimming, M1 & Stage 3 Polymarket Batching

**Governs:** R6, R7 (implements KD5, KTD5, KTD6).

**Target Files & Explicit Non-Prediction Safe-Cut Map (`$other <= 87,000` B, baseline `108,742` B):**
- `skills/post-review/SKILL.md` (`13,414` B -> `<= 9,800` B: strip routine `ontology_workflow_status` `#L31,67`; collapse repetitive prose/examples while preserving 100% of `SCORE-PROVENANCE-GATE`, `🚨` alarms, `evolution_status`, M2 9-step attribution & wiki gates)
- `skills/post-review/references/03-巡检与Evo环境.md` (`22,042` B -> `<= 16,500` B: strip `#L87,112` routine polling, delete obsolete `#L55` `{matchId}.md` regen, tighten M1 prep (`1x validate_semantics` per slate, owner+TTL stale-lease cleanup replacing global `running==0`), update `#L18` `concepts/*#L...` anchors after U3; trim redundant verbose examples)
- `skills/post-review/references/01-论文与庄家复盘.md` (`31,257` B -> `<= 24,500` B: update `#L84` to read slim `journal.md` `<40 KB` + `cards/{matchId}.yaml` with legacy fallback; dedup repeated boilerplate tables/examples referencing U3's canonical concepts instead of copying them inline — zero deletion of review methodology or academic accuracy criteria)
- `skills/post-review/references/02-报告与记忆.md` (`10,843` B -> `<= 9,000` B: streamline duplicate output templates keeping 100% of `post-review` 7-column / signature / `04-累计战绩与复盘总表.md` update rules)
- `skills/recommendation/SKILL.md` (`15,349` B -> `<= 13,200` B: replace per-match browser page visits in `#L47` with slate-level **per-league `series_id` Gamma API batching** + CLOB `book` depth verification; read `cards/{matchId}.yaml` cleanly alongside `journal.md`; collapse repetitive format examples keeping 100% of 7-column contract, `胜/平/负点概率（OO-EPC去水）`, Constantinou double-check, and 2-parlay rules)
- `skills/match-scraper/SKILL.md` (`15,837` B -> `<= 13,800` B: trim duplicated descriptive filler while preserving 100% of `模式一`/`模式三`/`WARNING` logging, Stage 1 physical ingestion schema, and 7-table QC gates)

**Approach:**
1. Strip ALL routine `ontology_workflow_status` calls across both `post-review/SKILL.md` and `03-巡检与Evo环境.md#L87,L112`, keeping only `03 §1.1` anomalous stale-task triage; delete obsolete `#L55` `{matchId}.md` regeneration.
2. Replace global `running == 0` assertion with explicit **M1/parent owner+TTL stale-lease cleanup** (`finish_ontology_task(status="interrupted")` for orphaned expired tasks) so parallel `N>=3` batches execute smoothly.
3. Accelerate M1 and Stage 3 (`7/7`): validate ontology ONCE per slate (`validate_semantics`), tighten M1 binding instructions, and batch Polymarket discovery in `recommendation/SKILL.md#L47` by fetching `GET https://gamma-api.polymarket.com/events?series_id={id}&closed=false&limit=100` ONCE per distinct league across the slate + validating CLOB order-book depth without opening redundant per-match market web pages once API fields verify live tradeability.
4. Execute the enumerated safe-cut table (`108,742` B -> `<= 87,000` B) touching ZERO prediction rules or gates, verifying every consumer key + anchor via Gate 2.

**Test Scenarios:**
- **Global Gate 4 sweep:** `0` routine `ontology_workflow_status` occurrences across `skills/**/*.md` outside `03 §1.1`; `{matchId}.md` regen absent from `03#L55`.
- **Safe byte compliance without prediction loss:** `$other <= 87,000` B AND Gate 2 passes 100% (`SCORE-PROVENANCE-GATE`, 7-col headers, Modes 1–3, `cards/{matchId}.yaml` + legacy `journal.md` fallback).
- **Polymarket per-series batching & M1 slate once-validation:** Verified explicitly in `recommendation/SKILL.md` and `03-巡检与Evo环境.md`.

---

### U5. Slim Central Scheduler AGENTS.md Into Host-Agnostic Router & Run Dual Verification Benchmarks

**Governs:** R7, R8 (implements KTD1, KTD5, KTD6).

**Target Files:**
- `AGENTS.md` (`28,803` B -> `<= 16,000` B)
- `graphify-out/` (incremental knowledge-graph sync after `U1`–`U4` edits settle)

**Approach:**
1. Condense verbose prose inside `AGENTS.md` while keeping 100% of operational invariants intact: Identity, 10 Hard Gates, Stages 0–3 routing, Worker SSOT & zero-coupling boundaries, `N<=2` inline vs `N>=3` host-agnostic parallel dispatch, Dual-State Permission Handoff, Single-Writer rule (`journal.md < 40 KB` summary index + per-match `cards/{matchId}.yaml` with legacy fallback for pre-split archives), 16+10 betting principles, and `H1`–`H3` hard habits.
2. Maintain 100% host-agnostic wording (zero mandatory Antigravity-only hooks in core rules).
3. Run incremental `graphify` knowledge-graph sync over updated skills + OKF Wiki docs.
4. Execute the upgraded **Dual Gate 5 Benchmark**: (a) live single-match Stage 2 stress benchmark on a real injured/multi-line DB tracking LLM turns vs tool latency separately (`<= 20` tool calls, core-8 devig `< 500` lines, `0` oversized reads/truncations); (b) live **`N = 3` concurrent full-pipeline batch test** (read-only / sandboxed closeout or clean revert) confirming batched M1, parallel Stage 2 single-dispatch idempotency (`0` duplicate match runs), per-match `cards/{matchId}.yaml` + `journal.md` writes, batched Stage 3 Polymarket discovery, and clean `TTL` / `interrupted` closeout.

**Test Scenarios:**
- **Host-agnostic & budget check:** `AGENTS.md <= 16,000` B with zero host lock-in and all Gate 2 tokens intact.
- **Dual Gate 5 single + `N=3` concurrent pass:** Passes single-match `<= 20`-call split-timing target AND `N=3` concurrent end-to-end slate with `0` duplicate dispatches, `0` `read_file` overflows (`journal.md` + `cards/{matchId}.yaml`), and clean lease states.

## Verification Contract

Run Gates 1–5 **after** completing `U1`–`U5`. Gate 2 is a continuous preservation + OKF/link invariant.

### Gate 1. Byte Ceilings and Single-Read Safety (OKF v0.2 + Bundle Budgets)

- **Baseline (Fails):** `AGENTS.md` = `28,803` B; `deep-analysis` (`SKILL.md` + `01`–`04`) = `108,738` B; `wiki/index.md` = `29,213` B; `wiki/concepts/{03,05,06,07,12}` > `46,080` B; `$other` = `108,742` B.
- **Check Command (PowerShell UTF-8 safe):**
  ```powershell
  $agents = (Get-Item 'AGENTS.md').Length
  $daSkill = (Get-Item 'skills/deep-analysis/SKILL.md').Length
  $da = (@('skills/deep-analysis/SKILL.md','skills/deep-analysis/references/01-看数与物理基准.md','skills/deep-analysis/references/02-三盘定价.md','skills/deep-analysis/references/03-裁决与交接.md','skills/deep-analysis/references/04-Worker可靠性协议.md') | ForEach-Object { (Get-Item $_).Length } | Measure-Object -Sum).Sum
  $wikiIdx = (Get-Item 'skills/deep-analysis/wiki/index.md').Length
  $maxAnyWiki = (Get-ChildItem 'skills/deep-analysis/wiki' -Recurse -Filter '*.md' -File | Measure-Object -Property Length -Maximum).Maximum
  $other = (@('skills/post-review/SKILL.md','skills/post-review/references/01-论文与庄家复盘.md','skills/post-review/references/02-报告与记忆.md','skills/post-review/references/03-巡检与Evo环境.md','skills/recommendation/SKILL.md','skills/match-scraper/SKILL.md') | ForEach-Object { (Get-Item $_).Length } | Measure-Object -Sum).Sum
  "AGENTS=$agents (<=16000); DA_SKILL=$daSkill (<40000); DA_SUM=$da (<=55000); WIKI_IDX=$wikiIdx (<=15000); MAX_WIKI=$maxAnyWiki (<46080); OTHER=$other (<=87000)"
  if ($agents -gt 16000 -or $daSkill -ge 40000 -or $da -gt 55000 -or $wikiIdx -gt 15000 -or $maxAnyWiki -ge 46080 -or $other -gt 87000) { exit 1 }
  ```
- **Pass Condition:** Exit code `0`; `AGENTS <= 16000`, single Worker manual `DA_SKILL < 40000`, `DA_SUM <= 55000`, `WIKI_IDX <= 15000`, EVERY Wiki `.md` file (`concepts/`, child OKF files, `playbooks/`, `log.md`, `index.md`) strictly `< 46080` B, and `$other <= 87000`.

### Gate 2. Rule Preservation, OKF v0.2 Conformance, and `#L` Link Integrity

- **Check Command:**
  ```powershell
  $patterns = @(
    @{ File='AGENTS.md'; Tokens=@('H1','H2','H3','EvoOntology','Graphify','N <= 2','N >= 3','04-Worker可靠性协议','cards/') },
    @{ File='skills/deep-analysis/SKILL.md'; Tokens=@('W1','W7','card_version: 3','devig_oo_epc_batch','1129','cards/') },
    @{ File='skills/deep-analysis/references/03-裁决与交接.md'; Tokens=@('card_version: 3','worker_receipt','wiki_scan','wiki_hits','comprehensive_assessment','memory_summary','W1','W7','官方原生内存回执验签','七表零截断全覆盖守恒','final_answer') },
    @{ File='skills/deep-analysis/references/02-三盘定价.md'; Tokens=@('Constantinou','De-bubbling','Liquidation','Anti-Injury-Bait','delta_w_late','delta_over_late') },
    @{ File='skills/post-review/SKILL.md'; Tokens=@('SCORE-PROVENANCE-GATE','赛前推演漏场红线报警','evolution_status') },
    @{ File='skills/recommendation/SKILL.md'; Tokens=@('胜负平','让球','胜/平/负点概率（OO-EPC去水）','Polymarket','series_id') },
    @{ File='skills/match-scraper/SKILL.md'; Tokens=@('模式一','模式三','WARNING') }
  )
  foreach ($p in $patterns) {
    $txt = [System.IO.File]::ReadAllText((Resolve-Path $p.File), [System.Text.Encoding]::UTF8)
    foreach ($t in $p.Tokens) {
      if ($txt -notmatch [regex]::Escape($t)) { Write-Error "MISSING [$t] in $($p.File)"; exit 1 }
    }
  }
  foreach ($forb in @('skills/deep-analysis/wiki/references','skills/deep-analysis/wiki/raw')) {
    if (Test-Path $forb) { Write-Error "FORBIDDEN $forb exists"; exit 1 }
  }
  $wikiFiles = Get-ChildItem 'skills/deep-analysis/wiki' -Recurse -Filter '*.md'
  foreach ($wf in $wikiFiles) {
    if ($wf.Name -in @('index.md','log.md','OKF-SPEC-v0.2.md')) { continue }
    $head = ([System.IO.File]::ReadAllLines($wf.FullName, [System.Text.Encoding]::UTF8) | Select-Object -First 25) -join "`n"
    if ($head -notmatch '(?m)^---\s*$' -or $head -notmatch '(?m)^type:\s*\S+') { Write-Error "OKF INVALID FRONTMATTER: $($wf.FullName)"; exit 1 }
  }
  # Verify Markdown links & #L line anchors across skills/
  $mdFiles = Get-ChildItem 'skills' -Recurse -Filter '*.md' -File
  foreach ($f in $mdFiles) {
    if ($f.Name -eq 'OKF-SPEC-v0.2.md') { continue }
    $c = [System.IO.File]::ReadAllText($f.FullName, [System.Text.Encoding]::UTF8)
    foreach ($m in [regex]::Matches($c, '\[[^\]]+\]\(([^)#\s][^)\s]*?\.md)(?:#L(\d+))?\)')) {
      $rel = $m.Groups[1].Value; $lineNum = $m.Groups[2].Value
      if ($rel -match '^https?://') { continue }
      $target = Join-Path $f.DirectoryName $rel
      if (-not (Test-Path $target)) { Write-Error "BROKEN LINK in $($f.FullName): $rel"; exit 1 }
      if ($lineNum) {
        $totalLines = ([System.IO.File]::ReadAllLines((Resolve-Path $target), [System.Text.Encoding]::UTF8)).Count
        if ([int]$lineNum -gt $totalLines) { Write-Error "DEAD #L$lineNum in $($f.FullName) -> $rel ($totalLines lines)"; exit 1 }
      }
    }
  }
  'PRESERVATION_OKF_AND_LINKS_OK'
  ```
- **Pass Condition:** Exit code `0` outputting `PRESERVATION_OKF_AND_LINKS_OK`. (Also verify `skills/deep-analysis/SKILL.md` holds `0` `REF01_LOADED`/`REF02_LOADED`/`REF03_LOADED` stop-lines!)

### Gate 3. Ontology v8 Integrity, Knowledge-Execution Separation, & Lock-Free 2981514 / 3073713 Checks

- **Check Steps (MCP + Read-Only Verification):**
  1. Confirm `.evoontology/active.json` == `"ontology_v8"` and `validate_semantics(workspace=".evoontology", version="ontology_v8")` returns `passed=true, errors=[]`.
  2. Verify ZERO `ev_sql_0*` multi-KB SQL templates remain embedded inside `ontology_v8` (`terms.json`, `mappings.json`, `relations.json`, `constraints.json` all return `0` matches for `ev_sql_0[1-9]`), AND verify zero constraints or relations have an empty `evidence` array (`$_.evidence.Count -eq 0`).
  3. On a bounded read-only M1 task bound to `data/2026-11-14/2981514.db`:
     - Batch 1 (5 core terms) and Batch 2 (the 5 table/coverage terms migrated from `01-看数与物理基准.md` into `SKILL.md`, `<= 5` items/call) `resolve_ontology_task` payloads are `< 25,000` B each (`skipped == []`), returning all `20` `block` constraints and `10` mappings;
     - Execute consolidated AH rebound query (7-CID spine + lock-free same-line CTE, no outer `COALESCE`): verify books `47` & `48` emit `NULL` + `cross_line_no_prior_trough` + companion `前盘口收盘水位`, with zero `T-6h` lock;
     - Verify `3073713.db` returns `86` AH keyframes with `truncated=false`;
     - Close diagnostic task via `finish_ontology_task(status="interrupted")`.

### Gate 4. Global Polling Ban, Lease Hygiene, and Zero Temp Scripts

- **Check Command:**
  ```powershell
  $s03Path = (Resolve-Path 'skills/post-review/references/03-巡检与Evo环境.md').Path
  $s03Lines = [System.IO.File]::ReadAllLines($s03Path, [System.Text.Encoding]::UTF8)
  $s11Start = ($s03Lines | Select-String '^###\s*1\.1\b' | Select-Object -First 1).LineNumber
  $s11End = $s03Lines.Count
  if ($s11Start) {
    for ($i = $s11Start; $i -lt $s03Lines.Count; $i++) {
      if ($s03Lines[$i] -match '^#{2,3}\s+') { $s11End = $i; break }
    }
  }
  $poll = @(Get-ChildItem 'skills' -Recurse -Filter '*.md' -File | ForEach-Object {
    Select-String -Path $_.FullName -Pattern 'ontology_workflow_status' -Encoding UTF8 | Where-Object {
      -not ($_.Path -eq $s03Path -and $s11Start -and $_.LineNumber -ge $s11Start -and $_.LineNumber -le $s11End)
    }
  })
  if ($poll.Count -ne 0) { $poll | ForEach-Object { Write-Error "$($_.Path):$($_.LineNumber) $($_.Line)" }; exit 1 }
  $regen = @(Select-String -Path $s03Path -Pattern '\{matchId\}\.md' -Encoding UTF8)
  if ($regen.Count -ne 0) { Write-Error "STALE {matchId}.md found"; exit 1 }
  $refGates = @(Select-String -Path 'skills/deep-analysis/SKILL.md' -Pattern 'REF0[123]_LOADED|WORKER_PROTOCOL_LOADED' -Encoding UTF8)
  if ($refGates.Count -ne 0) { Write-Error "STALE REF01..03_LOADED/WORKER_PROTOCOL_LOADED gate in SKILL.md"; exit 1 }
  $tmpScripts = @(Get-ChildItem -File | Where-Object { $_.Extension -in @('.py','.ps1','.js','.sh') })
  if ($tmpScripts.Count -ne 0) { Write-Error "tmpScripts=$($tmpScripts.Count)"; exit 1 }
  'LIFECYCLE_AND_HYGIENE_OK'
  ```
- **Pass Condition:** Exit code `0`; `0` disallowed `ontology_workflow_status` calls across `skills/**/*.md`, `0` `{matchId}.md` zombie references, `0` `REF01..03_LOADED` stop-lines in `deep-analysis/SKILL.md`, and `0` stray scripts in repo root.

### Gate 5. Dual End-to-End Speed & Concurrency Benchmark (Single Stress Match + `N=3` Concurrent Batch)

- **Baseline:** Clean `2981514` required `41` calls (`184s`), while `2026-11-14` multi-match batches dragged `15–99m` due to duplicate subagent re-dispatches, `148 KB` `journal.md` overflows, `1,137`-line `devig` calls, and serial M1/Polymarket loops.
- **Benchmark A — Single Injured/Multi-Line Stress Match:**
  1. Run M1 preflight (incl. TTL stale-lease check + `ev_m1_probe`) on a fixture with real injury rows & multi-line transitions.
  2. Dispatch clean `self` Subagent using unified `< 40 KB` `SKILL.md` + `ontology_v8` + `8`-core-bookmaker `devig_oo_epc_batch`.
  3. **Pass Condition:** Total Stage 2 calls `<= 20`, LLM-turn count and tool-wait seconds reported separately, `0` oversized file reads, `devig` `< 500` lines, `truncated=false` across all 6 canonical queries (or clean CID-split on `>100` rows), complete `card_version: 3` + `cards/{matchId}.yaml` fields, clean `interrupted` closeout.
- **Benchmark B — Concurrent `N=3` Full-Pipeline Slate (`Stage 1 -> M1 Batched -> Parallel Stage 2 -> Per-Match Seal -> Stage 3`):**
  1. Execute a controlled `3`-match batch end-to-end (cleaning diagnostic outputs afterward if using archival fixtures).
  2. **Pass Condition:** `validate_semantics` runs `1x`/slate; `3` Stage 2 Workers dispatch in parallel with **zero duplicate match reruns** and clean recovery/closeout if any stream interrupts; every `cards/{matchId}.yaml` writes cleanly `1:1`; daily `journal.md` remains `< 40,000` B; Stage 3 runs batched `per-league` Gamma + CLOB verification producing a valid 7-column output table.

## Definition of Done

- [ ] `U1` completed: `ontology_v8` published cleanly following Knowledge-Execution Separation (`0` `ev_sql_0*` templates in ontology JSONs, all `20` block constraints + relations grounded on `ev_v0_*`/`ev_v1_*`/`ev_cid_dict`, `validate_semantics` `passed == true, errors == []`, `.evoontology/active.json == "ontology_v8"`).
- [ ] `U2` completed: Single `< 40 KB` `skills/deep-analysis/SKILL.md` Worker manual live (`REF01..03` retired, 6 CTE SQLs with 7-CID spine + lock-free same-line rebound + prior-line water + `<= 95` keyframe note embedded, `8`-bookmaker non-Sporttery devig filter enforced, `01`–`04` `<= 55 KB` combined, `cards/{matchId}.yaml` dual-write active).
- [ ] `U3` completed: Oversized concepts `{03,05,06,07,12}` orthogonally decomposed per Google OKF v0.2 (`100%` academic papers intact, every Wiki file `< 46,080` B, compliant concepts untouched), `wiki/index.md <= 15,000` B with updated 6 query pointers, `wiki/log.md` updated.
- [ ] `U4` completed: `ontology_workflow_status` removed from `post-review/SKILL.md` and `03#L87,L112`; `#L55` `{matchId}.md` deleted; owner+TTL cleanup active; M1 slate batching & Stage 3 per-league Polymarket Gamma+CLOB batching active; safe `$other <= 87,000` B trims completed with zero prediction-rule loss; `03#L18` `#L` anchors synced.
- [ ] `U5` completed: `AGENTS.md <= 16,000` B (host-agnostic + `cards/` boot rule); `graphify` incremental sync finished.
- [ ] Dual Verification Gates 1–5 executed cleanly after final edits with zero failed checks or stray temp scripts.
