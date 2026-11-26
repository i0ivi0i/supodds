---
title: E2E Pipeline Friction & Six-Principles Remediation - Plan
type: fix
date: 2026-11-27
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# E2E Pipeline Friction & Six-Principles Remediation - Plan

**Repositories covered:** primary repo `supodds` (paths below are repo-relative) and sibling MCP service repo `sports-math` (prefixed `sports-math/`).

## Goal Capsule

- **Objective:** Operators running multi-match football analysis and automated post-review on any supported agent host complete end-to-end batches cleanly without worker stalls, ledger format retries, playbook starvation loops, truncated health reports, or workspace lock races.
- **Means:** Apply six Agent engineering principles (deterministic code boundaries, thin single-owner routing, clean context isolation, read-before-write state checks, compact flat tool surfaces, and structured self-explanatory responses) across `sports-math` and `supodds` skills (`KTD1`–`KTD5`).
- **Authority hierarchy:** `AGENTS.md` Hard Gates (Gates 1–10 & Hard Habits H1–H4) > Product Contract (`R1`–`R12`) > Planning Contract (`KTD1`–`KTD5`) > Implementation Units (`U1`–`U5`).
- **Stop conditions:** Halt if any protected artifact (`AGENTS.md`, `skills/deep-analysis/wiki/playbooks/*.md`, `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md`, `skills/recommendation/SKILL.md §2` canonical delivery table header, `data/2026-*/*.db`, `data/2026-*/cards/*.yaml`, or `.evoontology/versions/ontology_v10`) would be altered; halt if any `sports-math` Python file or modified `supodds` skill/wiki doc (excluding append-only `wiki/log.md`) exceeds `46,080 B` or `sports-math/server.py` exceeds `12,288 B`; halt if any unauthorized `git commit` or `git push` is attempted. Explicit scope exception: `U3` updates only the legacy YAML snippet in `skills/recommendation/SKILL.md §4.1` and appends a 1-line CLI flag pointer in `§1.2`, leaving the canonical `§2` delivery table header untouched.
- **Execution profile:** Dual-repo implementation (`code`) + skill/wiki contract alignment, verified offline via unit tests, CLI smoke checks, OKF `--strict`, falsifiable pre/post grep gates, and official Graphify incremental sync.
- **Owner / shipping:** Implemented via `ce-work` after user approval; Git commits/pushes remain gated on explicit user command (`提交git`).

---

## Product Contract

### Summary

This plan closes all 11 repo-actionable remediation slices uncovered by the blind 3-match end-to-end stress test (`1 P0`, `5 P1`, `5 P2`, with `P1-4` and `P2-3` split across repo-local and external boundaries) across `sports-math` and `supodds`, while explicitly documenting governance boundaries for the 3 deferred external / evolution-gated slices. After execution, multi-match analysis (`N >= 3`), contextual Bayesian exploration, automated post-review, and isolated historical replay run cleanly without manual retries or context truncation.

### Problem Frame

An isolated blind end-to-end run over three settled UEFA Nations League matches proved the actuarial model's accuracy (`3/3` primary 1X2 hits, `2.5/3` Asian Handicap, `2/2` parlays), but exposed structural friction that unit tests missed. On explicit-relay hosts such as Antigravity, an unconditional prohibition on `send_message` causes parallel `N >= 3` workers to stall silently on completion (`P0-1`). On Windows, PowerShell-generated UTF-8 BOM headers crash `sports-math` ledger reads (`P1-1`). During multi-playbook conflicts, alphabetical cold-start tie-breaking repeatedly promotes double-chance playbooks to `primary_seat`, while post-review skips non-single-outcome directions, trapping those playbooks at `n=0` indefinitely (`P1-2`). Meanwhile, `bayesian_health_report` dumps 486+ lines of indented nested contexts by default (`P1-3`), M1's first-turn batching writes `project.json` concurrently with its own duplicate-task safety check (`P1-4`), Stage 2/3/M2 manuals duplicate drifting counts (and omit `ontology_v10`'s 11th term `欧亚精确转换对标机位`, silently dropping the 21st block constraint `constraint_ah_fair_water_orientation`), legacy filenames, and hardcoded absolute paths (`P1-5`, `P2-1`, `P2-3`, `P2-4`, `P2-6`), and `ingest_spider.py --mode polymarket` cannot target an isolated sandbox `meta.md` or closed historical events (`P2-5`).

### Key Decisions

- **Full P0/P1/P2 remediation in one pass** (session-settled: `user-directed` — chosen over fixing only P0+P1 core blockers: eliminates remaining documentation, schema, and replay friction together so no second cleanup sweep is needed). Governs `R1`–`R12`.
- **Native double-chance (`主不败 / 客不败`) Bayesian loop without retroactive AH distortion** (session-settled: `user-approved` — chosen over excluding double-chance playbooks from `bayesian_select_playbooks`: enables real Bayesian learning for double-chance playbooks using exact `π_H + π_D` / `π_A + π_D` OO-EPC sums while preserving legacy AH-only `受让不败` skip safety). Governs `R3`, `R9`.
- **Keep external `evo-semantic` batch primitive, global `GEMINI.md`, and immutable `ontology_v10` out of this patch** (session-settled: `user-approved` — chosen over expanding into third-party MCP server forks or violating EvoOntology's 30-trajectory evolution gate: keeps this remediation bounded, verifiable, and compliant with `AGENTS.md` §4.2). Governs Scope Boundaries.

### Requirements

**Deterministic Math & Tool Surface (`sports-math`)**

- R1. All JSONL ledger reads in `sports-math` must transparently strip leading UTF-8 BOM (`EF BB BF`) while continuing to write BOM-free UTF-8, preventing `MALFORMED_LEDGER_LINE` failures on Windows-edited files (`P1-1`).
- R2. `bayesian_select_playbooks` must break equal-score ties using caller `candidate_ids` input order (never alphabetical `entity_id` order) and return explicit tie-break telemetry (`tie_break_policy` and per-seat `tie_break_applied`) while keeping `contextual_ts` SHA-256 seeding deterministic across identical candidate sets (`P1-2`).
- R3. `BayesianTrackerEngine` must natively support explicit 1X2 double-chance directions (`主不败` with baseline `π_H + π_D` hitting on `H|D`, and `客不败` with baseline `π_A + π_D` hitting on `A|D`) across both `bootstrap_from_repo` and live `record_outcomes`, rejecting non-empty unsupported/AH-only labels (such as `受让不败`) with `UNSUPPORTED_DIRECTION` while preserving backward compatibility for omitted/empty `direction` in legacy callers and never retroactively re-interpreting legacy AH-only `受让不败` cards (`P1-2`).
- R4. `bayesian_health_report` must default `include_contexts` to `False` while always returning a compact top-level `context_counts` map (`<= 12` entries) alongside `role_counts`, and auto-returning per-entity `contexts` whenever the caller passes `include_contexts=True` or an explicit `context_bucket` (`P1-3`).

**Cross-Host Orchestration & Stage 2 Single-Owner Contracts (`deep-analysis`)**

- R5. Stage 2 worker handoff instructions must replace all unconditional `send_message` bans and final-text-only phrasing with a host-agnostic runtime relay rule: forbid intermediate/chatty messages; on terminal delivery, if the host runtime specifies explicit relay via `send_message` with a caller `Recipient` ID, emit exactly one terminal `send_message` carrying the `< 2 KB` pointer receipt, otherwise return it in final text (`P0-1`).
- R6. Stage 2 routing and reference docs must eliminate contradictory tool-count and probe-count duplicates so Graphify is consistently specified as a single merged probe covering three dimensions and the inline MCP signature count matches all 7 active Stage 2 tools (`P1-5`).
- R7. Stage 2 semantic resolution must include `ontology_v10`'s 11th term `"欧亚精确转换对标机位"` (`term_euro_ah_conversion`) in `SKILL.md §2.1` Batch 2 (keeping 4 terms / `< 8 KB` / 3 batches) so all 21 `severity=block` constraints (including `constraint_ah_fair_water_orientation`) resolve cleanly, and contract card count fields must mirror live `finish_ontology_task` receipts (`constraints_total` = live resolved block count, `21` on `ontology_v10`; `events_count: 11` = `8` SQL `native_tool_call_count` [`ev_m1_probe` + `q1..q7`] + `3` `semantic_call_count`; `semantic_calls_count: 3`, with `browse_semantics` outside task scope) (`P2-1`).
- R8. Hardcoded machine-specific workspace paths inside `skills/deep-analysis/SKILL.md` and `skills/post-review/references/03-巡检与Evo环境.md` must be replaced with `{CURRENT_WORKSPACE}` placeholders (`P2-3`).

**Stage 3, Replay Ergonomics & M1/M2 Post-Review Alignment (`recommendation`, `match-scraper`, `post-review`, `wiki`)**

- R9. Stage 2, M2 post-review, and OKF evaluation docs must align on the expanded 1X2 single + double-chance direction set (`主胜|平|客胜|主不败|客不败`), reserving `受让不败` strictly for deep AH-only (`|h| >= 0.75`) alerts, and instruct multi-conflict callers to order `candidate_ids` by primary route relevance (`P1-2`).
- R10. M1 binding instructions must enforce strict read-before-write safety: Round 1 executes only read-only `ontology_workflow_status` + `validate_semantics`, treating a fresh checkout's `Missing EvoOntology project context` (gitignored `project.json` absent) as empty initial state equivalent to `running_tasks == []`, and running `configure_ontology_project` only in Round 2+ while preserving downstream `ev_m1_probe(k) || configure(k+1)` pipelining (`P1-4`).
- R11. M2 post-review manuals must call `bayesian_health_report` in default lightweight mode (omitting `include_contexts=True`), populate routine bucket summaries from `role_counts` + `context_counts`, and drill down via explicit `context_bucket` only on active multi-conflict or alert buckets (`P1-3`), while `skills/recommendation/SKILL.md §4.1` and `skills/post-review/references/04-累计战绩与复盘总表.md` eliminate stale schema keys (`task_id`/`last_tool`/`constraints_failed: 0`) and stale primary `journal.md` archive pointers (`P2-4`, `P2-6`).
- R12. `skills/match-scraper/scripts/ingest_spider.py` must accept optional `--meta-path` (defaulting to `data/{sales_date}/meta.md`) for `--mode polymarket` and `--sync-polymarket`, plus optional `--events-status` (`active|closed|all`, default `active`) for `--mode polymarket`, documented in both `skills/match-scraper/SKILL.md §1.3` and `skills/recommendation/SKILL.md §1.2` (`P2-5`).

### Acceptance Examples

- AE1. Covers `R1`. **Given** `conformal_calibration.jsonl` and `bayesian_tracker.jsonl` saved with a leading UTF-8 BOM (`EF BB BF`) **When** `conformal_predict_1x2`, `bayesian_health_report`, or `bayesian_select_playbooks` reads them **Then** all three return `status == "ok"` with full row counts and zero `MALFORMED_LEDGER_LINE` errors; subsequent writes emit BOM-free UTF-8.
- AE2. Covers `R2`. **Given** three cold-start (`n_global == 0`) playbooks passed as `["playbooks/price-over-handicap.md", "playbooks/draw-compression-lock.md", "playbooks/crushing-vig-suppression.md"]` under `mode="bayes_ucb"` **When** `bayesian_select_playbooks` runs **Then** `primary_seat` is `playbooks/price-over-handicap.md`, `residual_seat` is `playbooks/draw-compression-lock.md`, `shadow_candidates` is `["playbooks/crushing-vig-suppression.md"]`, `tie_break_policy == "caller_order"`, and `tie_break_applied == {"primary": True, "residual": True}`.
- AE3. Covers `R3`. **Given** a settled match with OO-EPC probs `[0.45, 0.25, 0.30]` and outcome `"D"` containing three `wiki_hits`: `主不败` (`playbooks/crushing-vig-suppression.md`), `客不败` (`playbooks/price-over-handicap.md`), and legacy `受让不败` (`playbooks/false-favorite-trap.md`) **When** `bootstrap_from_repo` runs **Then** `主不败` records `p_baseline=0.70, hit=1`, `客不败` records `p_baseline=0.55, hit=1`, and legacy `受让不败` is skipped without error; **When** `bayesian_record_outcomes` receives a record with `direction="受让不败"` **Then** it skips that row with reason `UNSUPPORTED_DIRECTION`, while empty `direction=""` remains accepted.
- AE4. Covers `R4`. **Given** a non-empty `bayesian_tracker.jsonl` **When** `bayesian_health_report(ledger_path=...)` is called with default args **Then** top-level `context_counts` is populated (`<= 12` keys) and no entity dict contains a `"contexts"` key; **When** called with `context_bucket="top5:mid"` (without passing `include_contexts=True`) **Then** each entity includes `"contexts"` scoped strictly to `"top5:mid"`.
- AE5. Covers `R12`. **Given** an isolated sandbox `meta.md` path passed via `--meta-path <sandbox>/meta.md --sales-date 2026-11-15 --sync-polymarket '{"2981563":"[官方未开盘]"}' --no-write` **When** `ingest_spider.py` runs **Then** it reads and validates the sandbox file (not `data/2026-11-15/meta.md`) and leaves the production directory untouched.

### Success Criteria

- Every pre-change failing verification predicate in `## Verification Contract` transitions cleanly to its post-change pass target (`0` stale occurrences across all repo-actionable items).
- `sports-math` full `unittest` suite passes with new regression cases for `AE1`–`AE4`, and `hatchling` wheel build succeeds containing `server.py` + all 6 `engines/*.py` modules.
- `data/bayesian_tracker.jsonl` double-bootstrap remains byte-identical (`IDEMPOTENT=True`, `0` `"unknown"` buckets, `verify_ledger_file` exit 0) and OKF `validate.py --strict` reports `0 errors, 0 warnings`.
- Official Graphify incremental update closes with `new_total == 0`, `deleted == 0`, and `0` leftover `.graphify_*` staging files.

### Scope Boundaries

**In scope:** All 11 repo-actionable slices (`P0-1`, `P1-1`–`P1-5` repo slice, `P2-1`, `P2-3` repo-local paths, `P2-4`, `P2-5`, `P2-6`) plus official Graphify incremental sync (covering the 3 previously deferred secondary docs plus all newly edited docs).

#### Deferred to Follow-Up Work

- **`evo-semantic` MCP atomic batch-bind primitive (`P1-4` external latency optimization):** Compressing M1's `3N+1` serial turns to `2` turns requires adding a `bind_and_start_batch` tool inside the third-party `evo-semantic` MCP server outside both repos. Deferred to a dedicated `evo-semantic` MCP enhancement track.
- **`ontology_v10` `con_seven_tables_zero_limit` wording (`P2-2`):** Updating `"Run Query #1..#6"` to `"Run Query #1..#7"` inside `.evoontology/versions/ontology_v10` is deferred to the next official `EvolutionSession` (`ontology_v11`) once `new_trajectories >= 30`, preserving immutable active-version integrity (`AGENTS.md` §4.2).
- **Host-global `GEMINI.md` stale `raw/{id}.json` / 5-batch 23-maker wording (`P2-3` out-of-repo slice):** Lives outside the git workspace (`~/.gemini/GEMINI.md`); user may refresh separately outside `ce-work`.

#### Considered and Not Built

- **Retroactive heuristic mapping of legacy `受让不败` cards to `主不败`/`客不败`:** Rejected because empirical inspection of existing cards (`3073095`, `3073104`, `3073111`, `3073133`, `3073738`) confirmed legacy `受让不败` was used for deep AH lines (`+1.0` to `+3.25`) where 1-goal favorite wins cash AH but lose 1X2 double-chance; would corrupt historical Brier/Beta posteriors. Evidence to revisit: never for legacy cards; new cards emit explicit `主不败`/`客不败`.
- **Bump `sports-math` version from `1.4.0` to `1.4.1`:** Not built because `v1.4.0` is still uncommitted on local `main`; folding these pre-release hardening fixes directly into `v1.4.0` keeps git/package release history clean.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Single BOM-tolerant reader boundary in `sports-math/engines/common.py`** — Changing `load_ledger` alone to `encoding="utf-8-sig"` fixes both `ConformalEngine` and `BayesianTrackerEngine` in one canonical place while keeping `atomic_write_ledger` at BOM-free `encoding="utf-8"`. Governs `R1`.
- KTD2. **Caller-order tie-breaking with order-invariant RNG seed in `BayesianTrackerEngine.select_playbooks`** — Preserve `caller_rank = {eid: idx for idx, eid in enumerate(valid_ids)}` as the final tie-break tuple element instead of `x["entity_id"]`, while keeping `seed_input` keyed on `sorted(valid_ids)` so `contextual_ts` SHA-256 sampling stays invariant to candidate ordering and deterministic per `(context_bucket, cutoff_time, candidate_set, seed_key)`. Emit `tie_break_policy: "caller_order"` and `tie_break_applied: {"primary": bool, "residual": bool}` in the response envelope without renaming any existing fields. Governs `R2`.
- KTD3. **Unified tuple map for single-outcome and double-chance 1X2 settlement with backward-compatible live guard** — Refactor `_DIR_1X2_MAP` in `sports-math/engines/bayesian.py` to map each canonical 1X2 label to `(prob_indices_tuple, winning_outcomes_tuple)`: single outcomes (`主胜`/`胜`, `平`, `客胜`/`负`) use 1-element tuples and double-chance (`主不败`, `客不败`) use 2-element tuples (`((0, 1), ("H", "D"))`, `((2, 1), ("A", "D"))`). `bootstrap_from_repo` unpacks this map in both `portfolio:1x2_primary` and `_append_candidate`, caps summed multi-outcome probabilities with `min(raw_sum, 1.0 - 1e-6)` before calling unchanged `clamp_baseline` (preserving strict `(0, 1)` rejection for `p_baseline=1.0`), and skips unsupported labels. Live `record_outcomes` keeps empty/omitted `direction` allowed for backward compatibility while skipping any non-empty `direction` outside `_DIR_1X2_MAP` (e.g., `受让不败`, `让球方`, `仅降信心`) with reason `UNSUPPORTED_DIRECTION`; `verify_ledger_file` stays direction-agnostic. Governs `R3`.
- KTD4. **Compact-by-default `bayesian_health_report` with `context_counts` and auto-drilldown** — Set `include_contexts: bool = False` in both `BayesianTrackerEngine.health_report` and `sports-math/server.py`, always return a compact top-level `context_counts` map (`bucket -> row count` across matched non-replay rows, `<= 12` entries), and attach per-entity `contexts` whenever `include_contexts or (filter_ctx is not None)`. Routine M2 checkups stay under ~90 lines with zero `output.txt` spills while still surfacing active context buckets cleanly. Governs `R4`.
- KTD5. **Single-owner cross-skill de-duplication & capability-keyed terminal handoff** — Keep `SKILL.md §2.1` as sole owner of the 7 MCP inline signatures and 11-term 3-batch resolve (`Batch 2` gains `"欧亚精确转换对标机位"` so all 21 `ontology_v10` block constraints resolve), `03-裁决与交接.md §3.2` as sole owner of `card_version: 3` Schema (mirroring `finish_ontology_task` receipt counters: `events_count: 11` = `8` SQL `native_tool_call_count` + `3` `semantic_call_count`, `semantic_calls_count: 3`, `constraints_total: 21`), and `03-巡检与Evo环境.md` as sole owner of M1 read-before-write sequencing (`Round 1: workflow_status || validate_semantics`, treating missing `project.json` cold-start as empty -> `Round 2+: configure(1) -> prepare(1) -> start(1) -> [ev_m1_probe(k) || configure(k+1)]`). Replace all unconditional `send_message` bans and final-text-only clauses with a host-agnostic capability rule: forbid intermediate chatty messages; emit the `< 2 KB` terminal pointer receipt via one single `send_message` when the runtime specifies explicit relay with a caller `Recipient` ID, otherwise via final text. Governs `R5`–`R11`.

### High-Level Technical Design

The diagram below captures the remediated component boundaries, M1 read-before-write lock (including fresh-clone cold start), host-agnostic Stage 2 handoff, and `sports-math` deterministic math/context flow:

```mermaid
flowchart TB
  subgraph M1["M1 EvoOntology Binding (Read-Before-Write Lock)"]
    R1["Round 1 Read-Only: ontology_workflow_status || validate_semantics"] --> G1{"running_tasks == [] OR Missing project.json?"}
    G1 -- "No (active running_tasks / error)" --> STOP["Halt host_failure (Zero project.json mutation)"]
    G1 -- "Yes" --> R2["Round 2+: configure(1) -> prepare(1) -> start(1)"]
    R2 --> PIPE["Overlap: ev_m1_probe(k) || configure(k+1)"]
  end

  subgraph S2["Stage 2 Isolated Worker (Capability-Keyed Handoff)"]
    W["Worker: 11-term 3-batch resolve (21 block) + 7 SQL + 1 merged Graphify probe + sports-math (UTF-8-SIG)"] --> MULTI{"wiki_scan.matched >= 3?"}
    MULTI -- "Yes" --> BSP["bayesian_select_playbooks (caller_order tie-break + telemetry)"]
    MULTI -- "No" --> CARD["Write cards/{matchId}.yaml (state=ready_to_seal, 1X2 + 主/客不败)"]
    BSP --> CARD
    CARD --> RELAY{"Runtime requires explicit send_message relay?"}
    RELAY -- "No (auto-relay)" --> TXT["Final text <2KB pointer receipt"]
    RELAY -- "Yes (Recipient ID given)" --> MSG["Single terminal send_message <2KB receipt"]
  end

  subgraph M2["Stage 3 & M2 Post-Review (Compact Context)"]
    SEAL["Main session finish_ontology_task -> mirror exact events=11 (native=8 + semantic=3), constraints=21"] --> PM["ingest_spider --mode polymarket (--meta-path, --events-status)"]
    PM --> REC["bayesian_record_outcomes (primary/residual/shadow + 主/客不败; reject 受让不败)"]
    REC --> HR["bayesian_health_report (include_contexts=False + context_counts; drill-down by context_bucket)"]
  end

  PIPE --> W
  TXT --> SEAL
  MSG --> SEAL
```

### System-Wide Impact

- **Downstream consumer contract preservation:**
  - `sports-math` `bayesian_select_playbooks`: retains every existing top-level and candidate key; adds only backward-compatible additive fields `tie_break_policy` and `tie_break_applied`.
  - `sports-math` `bayesian_health_report`: retains every existing top-level key and adds compact `context_counts`; callers wanting per-entity `contexts` pass `include_contexts=True` or `context_bucket="..."` (existing unit tests asserting `"contexts"` without `include_contexts=True` are updated in `U1` to test both default and opt-in paths).
  - `deep-analysis -> recommendation` handoff (`cards/{matchId}.yaml` & `< 2 KB` pointer receipt): preserves all `card_version: 3` keys (`worker_receipt`, `announce.comprehensive_assessment`, `announce.memory_summary`, `data_ref`, `wiki_scan`, `wiki_hits`, `decision.conformal`).
  - `ingest_spider.py` CLI: `--meta-path` and `--events-status` are strictly optional with defaults matching current behavior (`data/{sales_date}/meta.md` and `active`).
- **Host MCP reload note:** After `U1` edits `sports-math/`, the host's running `sports-math` MCP stdio process must be restarted/reloaded by the user before live MCP calls observe `include_contexts=False`, `context_counts`, `utf-8-sig` BOM tolerance, `UNSUPPORTED_DIRECTION`, and `tie_break_policy`.

### Sequencing

1. `U1` (`sports-math` engine, server, README & tests) lands first so new deterministic behaviors (`utf-8-sig`, `主不败/客不败`, `UNSUPPORTED_DIRECTION`, `caller_order`, `include_contexts=False` + `context_counts`) are proven by tests before downstream docs reference them.
2. `U2` (Stage 2 docs), `U3` (Stage 3 doc + `match-scraper` doc + `ingest_spider.py` CLI flags), and `U4` (M1/M2/OKF wiki docs) execute in parallel after `U1`.
3. `U5` (ledger double-bootstrap idempotency, wheel build dry-run, OKF `--strict`, all falsifiable grep gates, and Graphify official incremental sync) runs last as the end-to-end release gate.

### Risks & Dependencies

- **Existing `sports-math` test coupling to `include_contexts=True` default:** Any test in `sports-math/tests/test_contextual_bayesian.py` or `test_server.py` that asserts `"contexts"` on a default `bayesian_health_report()` call without passing `include_contexts=True` or `context_bucket=...` will surface in `U1` and must be updated cleanly to assert BOTH default (`False` -> `"contexts"` omitted, `context_counts` present) and opt-in (`True` / `context_bucket` -> `"contexts"` present).
- **Double-chance `p_baseline` upper clamping & linear-excess ceiling:** Heavy favorites (e.g., `π_H = 0.958, π_D = 0.040 -> sum = 0.998`) clamp safely into `0.98` via `min(raw_sum, 1.0 - 1e-6)` + unchanged `clamp_baseline`, ensuring `1 - p_baseline >= 0.02`. Note as a known residual characteristic that raw linear `ucb_excess` is naturally tighter when `p_0c_anchor` approaches `0.90+`; monitor empirically once live `主不败`/`客不败` samples accumulate before considering logit-scale excess.
- **Offline `hatchling` wheel build cache (`G2`):** `pip wheel --no-deps` relies on `hatchling` from local pip wheel cache or PyPI; if executed in a strictly air-gapped shell without cached `hatchling`, record the exact cache prerequisite transparently rather than masking it.
- **File size caps (`< 46,080 B` & `server.py < 12 KB`):** `sports-math/engines/bayesian.py` is currently `39,429 B` (`6.6 KB` headroom); keep `U1` edits concise and strictly `< 46,080 B`.

### Sources & Research

- E2E empirical audit artifact: `e2e_audit_report.md` (isolated blind 3-match audit establishing all 12 items `P0-1`, `P1-1`–`P1-5`, `P2-1`–`P2-6`).
- Code & ontology anchors verified during planning and review:
  - `.evoontology/versions/ontology_v10/constraints.json` (`21` `severity=block` constraints; `constraint_ah_fair_water_orientation` targets `term_euro_ah_conversion`)
  - `sports-math/engines/common.py` (`load_ledger`, `atomic_write_ledger`), `sports-math/engines/bayesian.py` (`_DIR_1X2_MAP`, `record_outcomes`, `health_report`, `select_playbooks`, `bootstrap_from_repo`), `sports-math/engines/conformal.py`, `sports-math/server.py`
  - `skills/match-scraper/scripts/ingest_spider.py` (`POLYMARKET_STATUS_TAGS`, `_derive_polymarket_utc_dates`, `_search_polymarket_by_query`, `run_sync_polymarket_mode`, `run_polymarket_mode`) and `skills/match-scraper/SKILL.md §1.3`
  - `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/01-看数与物理基准.md`, `03-裁决与交接.md`, `04-Worker可靠性协议.md`
  - `skills/recommendation/SKILL.md`, `skills/post-review/references/01-论文与庄家复盘.md`, `02-报告与记忆.md`, `03-巡检与Evo环境.md`, `04-累计战绩与复盘总表.md`
  - `skills/deep-analysis/wiki/evaluation/bayesian-updating-and-eprocess-tracker.md`

---

## Implementation Units

### U1. Harden `sports-math` Ledger I/O, Double-Chance Settlement, Tie-Break & Default Report Density

- **Goal:** Eliminate Windows UTF-8 BOM ledger crashes, alphabetical cold-start playbook bias, double-chance settlement blind spots, and default health-report JSON overflows in `sports-math`.
- **Requirements:** `R1`, `R2`, `R3`, `R4`; implements `KTD1`–`KTD4`.
- **Dependencies:** None.
- **Files:**
  - Modify `sports-math/engines/common.py`
  - Modify `sports-math/engines/bayesian.py`
  - Modify `sports-math/server.py`
  - Modify `sports-math/README.md`
  - Modify `sports-math/tests/test_contextual_bayesian.py`
  - Modify `sports-math/tests/test_server.py` (if existing default `health_report` assertions expect `"contexts"`)
- **Approach:**
  1. In `sports-math/engines/common.py`, switch `load_ledger` from `encoding="utf-8"` to `encoding="utf-8-sig"` per `KTD1`, keeping `atomic_write_ledger` at BOM-free `encoding="utf-8"`.
  2. In `sports-math/engines/bayesian.py`, update `_DIR_1X2_MAP` per `KTD3` to map single and double-chance 1X2 directions (`主胜`/`胜`, `平`, `客胜`/`负`, `主不败`, `客不败`) to `(prob_indices, winning_outcomes)`. Update BOTH `portfolio:1x2_primary` and `_append_candidate` unpack sites in `bootstrap_from_repo` to sum `norm_p[i]` across `prob_indices` and pass `min(raw_sum, 1.0 - 1e-6)` into unchanged `clamp_baseline` (preserving `p_baseline >= 1.0` rejection in `test_server.py`), keeping legacy AH-only `受让不败` skipped. In `record_outcomes`, keep omitted/empty `direction` (`""`) accepted for backward compatibility while skipping any non-empty `direction` not in `_DIR_1X2_MAP` with structured reason `UNSUPPORTED_DIRECTION`.
  3. In `BayesianTrackerEngine.select_playbooks`, compute `caller_rank` from `valid_ids`, replace `x["entity_id"]` with `caller_rank[x["entity_id"]]` in `primary_seat`, `residual_seat`, and `shadow_candidates` sort keys per `KTD2`, and add `tie_break_policy: "caller_order"` plus `tie_break_applied: {"primary": bool, "residual": bool}` to the response payload while keeping `seed_input` keyed on `sorted_valid`.
  4. In `BayesianTrackerEngine.health_report` and `sports-math/server.py`, flip default `include_contexts: bool = False`, always emit compact top-level `context_counts` (`<= 12` active bucket counts across matched non-replay rows), auto-include per-entity `contexts` whenever `include_contexts or (filter_ctx is not None)` per `KTD4`, and sync `server.py` docstrings plus `sports-math/README.md` Tools #6/#7/#8 descriptions.
- **Execution note:** Write or update failing regression tests in `sports-math/tests/test_contextual_bayesian.py` for `AE1`–`AE4` before finalizing engine edits, and verify `sports-math/server.py < 12,288 B` and `engines/bayesian.py < 46,080 B`.
- **Patterns to follow:** Existing pure-stdlib structure and structured `{"status": "error", "error": {...}}` error envelopes in `sports-math/engines/bayesian.py` and `sports-math/engines/common.py`.
- **Test scenarios:**
  - Covers `AE1`. Happy path & edge case: write both `conformal_calibration.jsonl` and `bayesian_tracker.jsonl` prefixed with `\ufeff` UTF-8 BOM, call `conformal_predict_1x2`, `bayesian_health_report`, and `bayesian_select_playbooks`, verify all return `status == "ok"` with expected row counts, then append via `*_record_outcomes` and assert output files contain zero leading BOM bytes.
  - Covers `AE2`. Happy path: pass 3 cold-start (`n=0`) candidates in non-alphabetical order under `mode="bayes_ucb"`, assert `primary_seat` is `candidate_ids[0]`, `residual_seat` is `candidate_ids[1]`, `shadow_candidates` is `[candidate_ids[2]]`, `tie_break_policy == "caller_order"`, and `tie_break_applied == {"primary": True, "residual": True}`; reverse input order and confirm seats follow caller order while `contextual_ts` `seed_digest` stays identical for the same candidate set.
  - Non-tie case: when one candidate has strictly higher observed `exploit_score` and another has strictly higher `ucb_excess`, assert `tie_break_applied == {"primary": False, "residual": False}` and statistical scores win over caller order.
  - Covers `AE3`. Bootstrap & live guard: bootstrap a synthetic card with `probs=[0.45, 0.25, 0.30]`, outcome `"D"`, and `wiki_hits` containing `主不败`, `客不败`, and legacy `受让不败`; assert `主不败` (`p_baseline=0.70, hit=1`) and `客不败` (`p_baseline=0.55, hit=1`) are persisted while `受让不败` is skipped. Test extreme favorite double-chance sum (`0.958 + 0.040 = 0.998`) clamps safely to `0.98` while direct `record_outcomes` with `p_baseline=1.0` still rejects. Test `record_outcomes` accepts `direction="主不败"`, `direction="客不败"`, and empty `direction=""`, while skipping `direction="受让不败"` with `UNSUPPORTED_DIRECTION`.
  - Covers `AE4`. Default & drill-down: call `bayesian_health_report(ledger_path=...)` with default args and assert `context_counts` is populated while `"contexts"` is absent on every entity; call with `context_bucket="top5:mid"` (without `include_contexts=True`) and assert `"contexts"` is present with only `"top5:mid"`; call with `include_contexts=True` and assert full bucket map is returned.
- **Verification:** Full `unittest` suite in `sports-math` passes with 0 failures; all `sports-math` files strictly `< 46,080 B` and `server.py < 12,288 B`; `hatchling` wheel dry-run includes `server.py` and all 6 `engines/*.py` modules.

### U2. Unblock Cross-Host Stage 2 Dispatch & Deduplicate Stage 2 Contracts

- **Goal:** Resolve the explicit-relay `send_message` terminal deadlock (`P0-1`), eliminate Stage 2 doc contradictions (`P1-5`), recover `ontology_v10`'s 21st block constraint and align contract card counts with live `finish_ontology_task` receipts (`P2-1`), add `主不败`/`客不败` to Stage 2 direction enums (`P1-2`), and remove hardcoded workspace paths (`P2-3`).
- **Requirements:** `R5`, `R6`, `R7`, `R8`, `R9`; implements `KTD5`.
- **Dependencies:** `U1`.
- **Files:**
  - Modify `skills/deep-analysis/SKILL.md`
  - Modify `skills/deep-analysis/references/01-看数与物理基准.md`
  - Modify `skills/deep-analysis/references/03-裁决与交接.md`
  - Modify `skills/deep-analysis/references/04-Worker可靠性协议.md`
- **Approach:**
  1. In `skills/deep-analysis/SKILL.md` (header line 8, Red Lines line 20, Station 4–5 Step 2 line 116) and `skills/deep-analysis/references/04-Worker可靠性协议.md` (§2 item 1 line 16, §3 item 1 line 25), replace every unconditional `send_message` ban and final-text-only phrasing with the host-agnostic capability rule (`KTD5`): forbid intermediate/chatty messages; on terminal delivery of the `< 2 KB` pointer receipt, emit exactly one terminal `send_message` when the runtime requires explicit relay with a caller `Recipient` ID, otherwise return it in final text.
  2. In `skills/deep-analysis/SKILL.md` (Run Console row 2), change `Graphify 3触点` to `Graphify 1次合并探针`, aligning with `§2.3 #3`; in `skills/deep-analysis/references/01-看数与物理基准.md` (§1.3), reframe the three items as the three dimensions covered inside the single merged `query_graph` probe (`depth=2, token_budget=1200`); in `skills/deep-analysis/references/04-Worker可靠性协议.md` (§2 item 1), update `5 个常用 MCP 扁平调用签名` to `7 个常用 MCP 扁平调用签名` pointing to `SKILL.md §2.1`.
  3. In `skills/deep-analysis/SKILL.md` (§2.1 item 1 line 44), add `"欧亚精确转换对标机位"` (`term_euro_ah_conversion`) to `Batch 2` (`["欧指","亚盘","大小球","欧亚精确转换对标机位"]`) so all 21 `ontology_v10` `severity=block` constraints resolve in 3 calls without exceeding 4 terms or `8 KB`. In `skills/deep-analysis/references/03-裁决与交接.md` (§3.2 `data_ref`, lines 57, 62–63) and `skills/deep-analysis/SKILL.md` (Station 4–5 Step 1, line 115), align card counts to live `finish_ontology_task` receipts: `constraints_total` = live resolved block count (`21` on `ontology_v10`), `events_count: 11` (`8` SQL `native_tool_call_count` [`ev_m1_probe` + `q1..q7`] + `3` `semantic_call_count`), and `semantic_calls_count: 3` (`browse_semantics` is task-unscoped).
  4. In `skills/deep-analysis/references/03-裁决与交接.md` (§3.2 `wiki_scan` & `wiki_hits`) and `skills/deep-analysis/SKILL.md` (Station 3 Layer 2), expand the trackable 1X2 direction enum to `主胜|平|客胜|主不败|客不败` (reserving `受让不败` strictly for deep AH-only `|h| >= 0.75` alerts), and instruct multi-conflict callers to pass `candidate_ids` ordered by primary route relevance (`KTD2`).
  5. In `skills/deep-analysis/SKILL.md` (§2.1 items 1–3), replace hardcoded `D:/100-工作/200-交易/倍率分析推演/.evoontology` with `{CURRENT_WORKSPACE}/.evoontology`.
- **Patterns to follow:** Single-owner pointer convention (`AGENTS.md` H3) and zero-bloat positive-path writing (`AGENTS.md` H4).
- **Test scenarios:**
  - Test expectation: none (behavioral contract documentation) -- verified via falsifiable pre/post grep predicates in `G3`/`G5`/`G7`, H2 zero-7-digit-ID check, and `< 46,080 B` size cap check.
- **Verification:** All Stage 2 predicates (`UNCOND_SEND=0`, `FINAL_TEXT_ONLY=0`, `GRAPHIFY3=0`, `MCP5=0`, `CARD_STALE=0`, `SKILL74=0`, Batch 2 contains `"欧亚精确转换对标机位"`, Stage 2 `HARDCODED=0`) pass; all 4 modified files remain `< 46,080 B` with zero H2 leakage.

### U3. Align Stage 3 Example Schema & Add Sandbox-Safe Polymarket CLI Flags

- **Goal:** Fix legacy `card_version: 3` schema drift in `skills/recommendation/SKILL.md §4.1` (`P2-4`) and add optional `--meta-path` + `--events-status` flags to `ingest_spider.py` (`P2-5`) for isolated sandbox and historical event lookup.
- **Requirements:** `R11` (recommendation slice), `R12`.
- **Dependencies:** None (can run in parallel with `U2`).
- **Files:**
  - Modify `skills/recommendation/SKILL.md` (only §4.1 example snippet and §1.2 CLI note; canonical §2 table header untouched)
  - Modify `skills/match-scraper/SKILL.md` (only §1.3 Mode 4 CLI synopsis)
  - Modify `skills/match-scraper/scripts/ingest_spider.py`
- **Approach:**
  1. In `skills/recommendation/SKILL.md` (§4.1 lines 91 & 105), align the example snippet strictly to `03-裁决与交接.md §3.2`: replace `task_id` with `evo_task_id`, remove non-canonical `last_tool`, and replace `constraints_failed: 0` with `constraints_failed: []`. Add a 1-line note under `--mode polymarket` in `skills/recommendation/SKILL.md §1.2` and append `[--meta-path PATH] [--events-status active|closed|all]` to `skills/match-scraper/SKILL.md §1.3`. Leave `skills/recommendation/SKILL.md §2` table header byte-identical.
  2. In `skills/match-scraper/scripts/ingest_spider.py`, add optional `--meta-path` (default `""`) and `--events-status` (`choices=("active", "closed", "all")`, default `"active"`) to the argument parser.
  3. Extract a small helper `_resolve_meta_path(args, root)` returning `Path(args.meta_path)` when non-empty else `root / "data" / args.sales_date / "meta.md"`, and wire it into `_derive_polymarket_utc_dates`, `run_sync_polymarket_mode`, and `run_polymarket_mode`.
  4. Wire `args.events_status` into `_search_polymarket_by_query` (passing `"events_status": events_status` when not `"all"`, omitting the filter when `"all"`) and into `run_polymarket_mode`'s `/events` fallback (`"closed": "false"` for `active`, `"true"` for `closed`, omitted for `all`).
- **Execution note:** Prefer CLI smoke verification (`--help`, `--sync-polymarket` dry-run against a temp sandbox `meta.md` with `--no-write`, and `py_compile`) without writing any temporary script files.
- **Patterns to follow:** Existing `argparse` definitions and `_structured_error` envelopes in `skills/match-scraper/scripts/ingest_spider.py`.
- **Test scenarios:**
  - Covers `AE5`. Happy path: invoke `ingest_spider.py --sales-date 2026-11-15 --meta-path <temp_meta.md> --sync-polymarket '{"2981563":"[官方未开盘]"}' --no-write`, assert JSON output reports `"ok": true` and `"meta_path"` pointing to `<temp_meta.md>` while production `data/2026-11-15/meta.md` is untouched.
  - Error path: invoke `--meta-path <nonexistent_path>` with `--sync-polymarket`, assert structured `ERR_META_NOT_FOUND` JSON error referencing the custom path.
  - Default preservation: invoke `--help` and verify `--meta-path` and `--events-status` exist with backward-compatible defaults (`""` and `active`); compile check passes with zero syntax warnings.
- **Verification:** `REC_DRIFT=0`, canonical `skills/recommendation/SKILL.md §2` header diff empty, `python -m py_compile skills/match-scraper/scripts/ingest_spider.py` exits 0, and `AE5` CLI dry-run returns `"ok": true`.

### U4. Fix M1 Write-Before-Read Lock, Compact M2 Health Checkup & Close Post-Review / Wiki Drift

- **Goal:** Eliminate the M1 `workflow_status` vs `configure_ontology_project` race and fresh-clone cold-start deadlock (`P1-4`), switch M2 `bayesian_health_report` calls to compact default using `context_counts` + targeted `context_bucket` drill-down (`P1-3`), align M2 & OKF wiki on `主不败`/`客不败` + `caller_order` tie-break (`P1-2`), remove hardcoded workspace paths (`P2-3`), and purge stale primary `journal.md` pointers from `04` (`P2-6`).
- **Requirements:** `R8`, `R9`, `R10`, `R11`.
- **Dependencies:** `U1`.
- **Files:**
  - Modify `skills/post-review/references/01-论文与庄家复盘.md`
  - Modify `skills/post-review/references/02-报告与记忆.md`
  - Modify `skills/post-review/references/03-巡检与Evo环境.md`
  - Modify `skills/post-review/references/04-累计战绩与复盘总表.md`
  - Modify `skills/deep-analysis/wiki/evaluation/bayesian-updating-and-eprocess-tracker.md`
  - Modify `skills/deep-analysis/wiki/log.md`
- **Approach:**
  1. In `skills/post-review/references/03-巡检与Evo环境.md` (§M1 item 2, line 66), separate Round 1 into strictly read-only `ontology_workflow_status + validate_semantics`; treat a fresh checkout's `Missing EvoOntology project context` (gitignored `project.json` absent) as empty initial state equivalent to `running_tasks == []`, and run Match 1 `configure_ontology_project` only in Round 2+ while keeping downstream `ev_m1_probe(k) || configure(k+1)` pipelining intact (`KTD5`).
  2. In `skills/post-review/references/03-巡检与Evo环境.md` (lines 61, 66, 76–82), replace every hardcoded `D:/100-工作/200-交易/倍率分析推演/...` with `{CURRENT_WORKSPACE}/.evoontology` and `{CURRENT_WORKSPACE}/data/{销售日}/{matchId}.db`.
  3. In `skills/post-review/references/01-论文与庄家复盘.md` (Step 3.6 item 5, line 76) and `03-巡检与Evo环境.md` (Step 8.5.1 item 1, line 18), document `主胜|平|客胜|主不败|客不败` 1X2 single/double-chance settlement (`主不败` = `π_H+π_D`, `客不败` = `π_A+π_D`), keeping legacy AH-only `受让不败` / `让球方` / `仅降信心` skipped.
  4. In `skills/post-review/references/01-论文与庄家复盘.md` (Step 4.6, line 137), remove `include_contexts=True` from the routine `bayesian_health_report` call (default `False` emits compact global + `H1–H7` + `role_counts` + `context_counts`) and instruct drilling down by passing explicit `context_bucket` (which auto-enables that bucket's `contexts` per `KTD4`, with zero literal `include_contexts=True` in `01-论文与庄家复盘.md`); in `02-报告与记忆.md` (line 70), populate routine context-exploration lines from `role_counts` + `context_counts` and run targeted `context_bucket` drill-down for `ucb90_excess` only when the day's matches triggered multi-conflict exploration or drift alerts.
  5. In `skills/post-review/references/04-累计战绩与复盘总表.md` (lines 6 & 70), update stale primary archive pointers (`归档于 data/{销售日}/journal.md` and `单场明细归 journal.md`) to `data/{销售日}/meta.md` (preserving `<=2026-11-24` legacy `journal.md` compatibility notes).
  6. In `skills/deep-analysis/wiki/evaluation/bayesian-updating-and-eprocess-tracker.md` (§一 items 4–5), sync the double-chance 1X2 settlement rule, `caller_order` tie-break policy, and compact default `include_contexts=False` + `context_counts`, and append one concise H2-compliant summary entry to `skills/deep-analysis/wiki/log.md` (zero 7-digit IDs, zero team names).
- **Patterns to follow:** OKF v0.3 strict frontmatter rules (`validate.py --strict`) and `AGENTS.md` H2/H3/H4.
- **Test scenarios:**
  - Test expectation: none (skill/wiki contract alignment) -- verified via OKF `validate.py --strict`, falsifiable grep predicates (`M1_RACE=0`, `INC01_TRUE=0`, `JOURNAL04=0`, `HARDCODED=0`), H2 zero-7-digit-ID diff check, and file-size check.
- **Verification:** OKF `validate.py --strict` reports `0 errors, 0 warnings`; all M1/M2 predicates pass; all modified files remain `< 46,080 B` (excluding append-only `wiki/log.md`).

### U5. End-to-End Verification, Ledger Idempotency & Official Graphify Incremental Sync

- **Goal:** Prove dual-repo integrity after `U1`–`U4` and sync the Graphify knowledge graph cleanly across all modified markdown files (including the 3 previously deferred secondary docs plus `U2`–`U4`).
- **Requirements:** `R1`–`R12` and all `Success Criteria`.
- **Dependencies:** `U1`, `U2`, `U3`, `U4`.
- **Files:**
  - Verify `data/bayesian_tracker.jsonl` (via double `--bootstrap-bayesian-ledger` + `--verify-bayesian-ledger`)
  - Update `graphify-out/graph.json`, `graphify-out/GRAPH_REPORT.md`, `graphify-out/graph.html`, `graphify-out/manifest.json` (via official installed Graphify Skill `--update` workflow only)
- **Approach:**
  1. Re-run `sports-math` unit tests and wheel build dry-run (cleaning up the temp wheel directory after inspecting zip entries).
  2. Run `--bootstrap-bayesian-ledger` twice on `supodds`, assert byte-identical SHA-256 across runs, `0` `"unknown"` buckets, and `--verify-bayesian-ledger` exit 0.
  3. Execute all verification gates in `## Verification Contract` (OKF `--strict`, `git diff --check` in both repos, H2 leakage scan, protected-file check, file-size cap check, and all pre/post predicate assertions).
  4. Run the official installed Graphify Skill `--update` (`undirected`) over all modified docs so `detect_incremental` ends at `new_total == 0`, `deleted == 0`, zero leftover `.graphify_*` staging files, and live `graphify query` succeeds.
  5. Remind the user to reload `sports-math` MCP so live MCP calls pick up `U1`'s updated code, and hold all Git commits/pushes until explicit user command (`提交git`).
- **Patterns to follow:** Official Graphify Skill incremental update (`references/update.md`) and `skills/post-review/references/03-巡检与Evo环境.md` §2.
- **Test scenarios:**
  - Integration: double `--bootstrap-bayesian-ledger` produces identical SHA-256 and `verify_ledger_file` exits 0 (`74` rows, `0` `"unknown"` buckets, confirming legacy `受让不败` cards were NOT distorted).
  - Integration: `graphify query "bayesian_select_playbooks"` returns valid nodes with `source_location` and `detect_incremental` reports `new_total=0, deleted=0`.
- **Verification:** Every gate `G1`–`G8` in `## Verification Contract` passes with observed output printed; zero unauthorized Git commits or temp scripts remain.

---

## Verification Contract

All pre-change baselines below were measured directly against the current repository before authoring this plan. Every gate must print both expected and observed values at completion.

| Gate | Scope | Exact Check / Predicate | Measured Pre-Change Baseline | Post-Change Pass Target |
| :---: | :--- | :--- | :--- | :--- |
| G1 | `sports-math` engine & tests (`U1`) | `python -m unittest discover -s tests -v` + `Select-String` for `encoding="utf-8-sig"` in `sports-math/engines/common.py` and `include_contexts:\s*bool\s*=\s*True` in `sports-math/server.py`, `sports-math/engines/bayesian.py` | `BOM_UTF8_SIG=0`, `INC_CTX_TRUE=2` | `unittest` 0 failures (incl. `AE1`–`AE4`), `BOM_UTF8_SIG >= 1`, `INC_CTX_TRUE = 0` |
| G2 | `sports-math` packaging & caps (`U1`) | `pip wheel --no-deps --wheel-dir <temp> .` + zip entry list + file length check | Untested post-U1 | Wheel contains `server.py` + all 6 `engines/*.py`; all files `< 46,080 B`, `server.py < 12,288 B` |
| G3 | Stage 2 cross-host, 21-constraint resolve & SSOT (`U2`) | `Select-String` across `skills/deep-analysis/{SKILL.md,references/01*,references/03*,references/04*}` for `无条件禁\|无条件严禁`, `终态结论仅通过最终文本\|最终回复文本仅输出\|在最终文本仅回传`, `Graphify 3触点\|Graphify 知识图谱三触点`, `5 个常用 MCP`, `常规 7（Query #1–#7）\|常规 4（1 browse \+ 3 resolve）`, `events_count:\s*7.*semantic_calls_count:\s*4`; plus positive check for `欧亚精确转换对标机位` in `skills/deep-analysis/SKILL.md` | `UNCOND_SEND=3`, `FINAL_TEXT_ONLY=3`, `GRAPHIFY3=2`, `MCP5=1`, `CARD_STALE=2`, `SKILL74=1`, `TERM_EURO_AH=0` | All six stale counts `= 0`; `TERM_EURO_AH >= 1`; `events_count: 11` (native `8` + semantic `3`) & `semantic_calls_count: 3` present |
| G4 | Stage 3 & `ingest_spider.py` (`U3`) | `Select-String` in `skills/recommendation/SKILL.md` for `task_id:\|constraints_failed:\s*0`; `py_compile` + `--meta-path` `--no-write` dry-run (`AE5`) | `REC_DRIFT=2`, no `--meta-path` flag | `REC_DRIFT = 0`; `§2` header diff empty; `py_compile` exit 0; `AE5` JSON `"ok": true` |
| G5 | M1/M2 & paths (`U4`) | `Select-String` for `同轮并发调用.*configure_ontology_project` in `03-巡检与Evo环境.md`, `bayesian_health_report\([^)]*include_contexts=True` in `01-论文与庄家复盘.md`, hardcoded `D:/100-工作/200-交易/倍率分析推演` across `SKILL.md` & `03-巡检与Evo环境.md`, and `归档于 \`data/\{销售日\}/journal\.md\`\|单场明细归 \`journal\.md\`` in `04-累计战绩与复盘总表.md` | `M1_RACE=1`, `INC01_TRUE=1`, `HARDCODED=10`, `JOURNAL04=2` | All four counts `= 0`; `主不败` & `客不败` documented in `01`, `03`, and `wiki/evaluation/bayesian-updating-and-eprocess-tracker.md` |
| G6 | Ledger idempotency & OKF (`U5`) | Double `--bootstrap-bayesian-ledger` + SHA-256 compare + `--verify-bayesian-ledger` + OKF `validate.py skills/deep-analysis/wiki --strict` | `74` rows, `sha256=dd86698e877b0085` | `IDEMPOTENT=True`, `UNKNOWN_BUCKETS=0`, `BAYES_LEDGER_OK 74`, OKF `0 errors, 0 warnings` |
| G7 | Hygiene, H2 & protected guard (`U1`–`U5`) | `git diff --check` (both repos), `git diff -- skills/` 7-digit ID regex, protected file status check, size cap check | Clean baseline | `git diff --check` exit 0 (both repos), `H2_7DIGIT_COUNT=0`, `PROTECTED_CHANGES=0`, all edited docs `< 46,080 B` (excluding append-only `wiki/log.md`) |
| G8 | Graphify incremental sync (`U5`) | Official Graphify Skill `--update` + `detect_incremental` + dotfile check + `graphify query "bayesian_select_playbooks"` | 3+ modified docs pending sync | `new_total=0`, `deleted=0`, `0` leftover staging dotfiles, live query hits with `source_location` |

---

## Definition of Done

- **Per-unit completion:** `U1` through `U5` each satisfy their listed Requirements, Test scenarios, and Verification outcomes, with no leftover abandoned or dead-end edits in either working tree.
- **Zero-regression & zero-leakage:** Gates `G1`–`G8` all pass with actual observed outputs recorded; zero temporary scripts (`.py/.ps1/.js/.bat/.sh`, `tmp_*`, `.txt`) exist in either repo; zero protected files were touched.
- **User handoff readiness:** Both repos remain uncommitted awaiting explicit user `提交git` instruction; user is explicitly notified to reload `sports-math` MCP before live production runs use `U1`'s updated server code.
