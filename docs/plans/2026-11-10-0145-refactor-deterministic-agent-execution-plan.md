---
title: Deterministic Agent Execution and Three-Foundation Alignment - Plan
type: refactor
date: 2026-11-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Deterministic Agent Execution and Three-Foundation Alignment - Plan

## Goal Capsule

- **Objective:** Single-match and multi-match pre-match deductions complete deterministically in minutes without missing late-window reversals, mixing up match databases, or hitting tool-batch and context-bloat stalls, while keeping all tactical 1X2 judgment inside the LLM rather than rigid business rules.
- **Means:** Add a single-call batch OO-EPC de-vigging tool to `sports-math`, lock a 4-point time-series inflection query (`ev_sql_08`) and namespace-isolated M1 probe (`ev_m1_probe`) in `EvoOntology`, enforce OKF v0.2 progressive disclosure (`index.md` routing with a 2–3 card cap and relocated `OKF-SPEC-v0.2.md`), and verify via `skill-validator` and Graphify sync (`KTD1`, `KTD2`, `KTD3`, `KTD4`).
- **Authority hierarchy:** `AGENTS.md` hard gates and H1–H3 > Product Contract (`R1`–`R9`) > Planning Contract (`KTD1`–`KTD4`) > Implementation Units (`U1`–`U4`).
- **Execution profile:** `code` (modifies `sports-math` Python MCP server, `.evoontology/versions/ontology_v4/*.json`, and `skills/` contracts).
- **Stop conditions:** Stop immediately if any change encodes a hardcoded 1X2 win/draw/loss formula in Python, breaks existing `devig_oo_epc` single-entry compatibility, alters `announce.comprehensive_assessment` or `announce.memory_summary` consumer field names read by `recommendation`, fails `validate_semantics`, or triggers a `git commit`/`git push` without explicit user command.
- **Completion owner:** `ce-work` or the main session executor, finishing with `validate_semantics`, `skill-validator`, and `/graphify . --update` verification before awaiting user approval for the 5th sealed blind test.

---

## Product Contract

### Summary

This plan aligns the Supodds deduction pipeline with the official `ruc-datalab/EvoOntology`, `GoogleCloudPlatform/open-knowledge-format` (OKF v0.2), and `Graphify-Labs/graphify` specifications alongside the six Agent engineering principles. It replaces 42-call sequential de-vigging, ad-hoc SQL inflection hunting, main/worker `event_id` collisions, and full-bundle Wiki context stuffing with a flat batch math tool, a deterministic 4-point SQL slice, progressive disclosure routing, and clean ontology validation.

### Problem Frame

Across four sealed blind tests of `2026-11-05 周四008 桑德兰 vs 萨格勒布迪纳摩 (3075278)`, single-match deduction took 21–24 minutes (51–55 LLM turns) and exhibited wide procedural variance across runs. Inspection of execution logs (`task-2.log` and `task-0.log`) traced the latency and drift to four engineering bottlenecks: (1) `mcp__sports_math__devig_oo_epc` accepts only one `[home, draw, away]` triple per call and Hermes rejects batched local `tool_call` arrays (`tool_call takes exactly one entry for local tools; you sent 38`), forcing 42 sequential round-trips per match; (2) subagents hand-wrote SQL to sample time-series inflections, either hitting column errors (`no such column: 主客队`) and `event_id` collisions (`ev_sql_01_fundamentals already used` after the M1 probe, triggering a 57-second penalty pause) or sampling only 3 points (`t0, t_ext1, t_latest`) that masked the evening low-water bull-trap inflection (`t_ext2`) and final 3-hour water surge (`delta_w_late`); (3) subagents bulk-loaded 350k–450k characters of `references/` and `wiki/` files into a single context window, inflating per-turn TTFT to 40–70 seconds; and (4) `skills/deep-analysis/references/OKF-SPEC-v0.2.md` sat unlinked from `SKILL.md` (triggering a `skill-validator` orphan warning and adding 9,364 tokens to `references/`), while `.evoontology/versions/ontology_v4/` still carried 16 stale descriptions referencing the retired `data/.evo/current.db` hardlink.

### Key Decisions

- **Direct per-task `.db` snapshot binding without `data/.evo/current.db`** `(session-settled: user-approved — chosen over shared mutable hardlink data/.evo/current.db: prevents cross-match data contamination during multi-match concurrent deduction)`. Governs `R3`, `R5`.
- **Four-point N-shape late-window monotonicity gate (`delta_w_late`) and full-water O/U fake-upgrade filter** `(session-settled: user-approved — chosen over 3-point Revert Ratio >= 0.65 alone: prevents misclassifying evening low-water lure followed by final 3-hour full-water distribution as a V-shaped Head-Fake)`. Governs `R4`.
- **Additive batch de-vigging tool (`devig_oo_epc_batch`) alongside existing `devig_oo_epc`** `(session-settled: user-approved — chosen over replacing devig_oo_epc signature in place: collapses 42 per-match tool calls into 1 while preserving backward compatibility)`. Governs `R1`, `R2`.
- **Relocating `OKF-SPEC-v0.2.md` to `wiki/` and capping per-match on-demand Wiki reads to 2–3 matched cards** `(session-settled: user-approved — chosen over loading all 12 concepts and 11 playbooks into context: eliminates skill-validator orphan warnings and enforces OKF v0.2 progressive disclosure)`. Governs `R6`, `R7`.

### Requirements

**Tool Interface Design & Deterministic Math (`sports-math` MCP)**
- R1. `C:/Users/home/.gemini/services/sports-math/server.py` exposes a flat batch tool `devig_oo_epc_batch(items)` that computes Goto (2026) OO-EPC de-vigged probabilities, bookmaker margins (`margin_open`, `margin_latest`), and opening-to-latest de-vigged probability shifts (`delta_p_home`, `delta_p_draw`, `delta_p_away`) for up to all 21 bookmakers in a single tool call, plus each bookmaker's de-vigged probability gap against Pinnacle (`cid=177`) when Pinnacle is present in the batch.
- R2. `C:/Users/home/.gemini/services/sports-math/server.py` retains the existing `devig_oo_epc(home_odds, draw_odds, away_odds)` tool unchanged and returns structured, self-correcting error messages naming the offending bookmaker `cid`/label and invalid field when any odds triple is `<= 1.0` or malformed.

**Deterministic Boundary & Context Isolation (`EvoOntology` & Pre-Match Probe)**
- R3. `skills/post-review/references/03-巡检与Evo环境.md` and `skills/deep-analysis/references/01-看数与物理基准.md` isolate the M1 pre-check identity probe event ID as `ev_m1_probe` (or instruct the worker to inspect existing events via `ontology_workflow_status` before querying) so the worker's 8 standard queries (`ev_sql_01_fundamentals` through `ev_sql_08_late_movement_rebound`) never collide with the main session's M1 probe and never read raw `.evoontology/tasks/*.json` files via `read_file`.
- R4. `.evoontology/versions/ontology_v4/evidence.json` and `skills/deep-analysis/references/01-看数与物理基准.md` upgrade `ev_sql_08_late_movement_rebound` to a deterministic 4-point full-cycle trajectory query across all 7 Asian Handicap bookmakers (`1, 3, 8, 12, 42, 47, 48`) that outputs opening (`t0`), early/mid-session high-water or line-drop extremum (`t_ext1`), evening low-water inflection (`t_ext2`), closing snapshot (`t_latest`), and late-window water displacement (`delta_w_late = w_latest - w_ext2`).
- R5. `.evoontology/versions/ontology_v4/constraints.json` and `.evoontology/versions/ontology_v4/evidence.json` replace all 16 stale text mentions of `data/.evo/current.db` with the task-locked `data/{销售日}/{matchId}.db` snapshot description and pass `mcp__evoontology__validate_semantics` with 0 errors and 0 warnings.

**Lightweight Routing, Progressive Disclosure & Graph-First Navigation (`OKF v0.2` & `Graphify`)**
- R6. `skills/deep-analysis/references/OKF-SPEC-v0.2.md` is moved to `skills/deep-analysis/wiki/OKF-SPEC-v0.2.md` (with `skills/deep-analysis/wiki/index.md` updated to link `OKF-SPEC-v0.2.md` locally), eliminating the `skill-validator` orphan file warning on `skills/deep-analysis` and reducing `skills/deep-analysis/references/` token volume by 9,364 tokens.
- R7. `skills/deep-analysis/SKILL.md` and `skills/deep-analysis/references/01-看数与物理基准.md` enforce OKF v0.2 §8 progressive disclosure and Graphify MCP navigation (`query_graph`, `get_node`, `get_neighbors`, `shortest_path`): after running the 8 deterministic SQL queries and `devig_oo_epc_batch`, the analyst scans `wiki/index.md` §三 and opens at most 2–3 matched `wiki/playbooks/` or `wiki/concepts/` files via `read_file`, never bulk-reading unmatched cards.

**Downstream Contract Preservation & Graph Sync**
- R8. All downstream handoff fields consumed by `skills/recommendation/SKILL.md` (`announce.comprehensive_assessment` and `announce.memory_summary` v3 top-level and nested keys: `card_version`, `identity`, `regime`, `market_vector`, `wiki_scan`, `wiki_hits`, `data_ref`, `decision`, `ten_steps`, `mechanism`, `falsifiers`, `premortem`) remain 100% intact and accept `devig_oo_epc_batch` alongside `devig_oo_epc` as valid native OO-EPC de-vigging proof.
- R9. Upon completing all file updates, `graphify-out/graph.json`, `graphify-out/graph.html`, and `graphify-out/GRAPH_REPORT.md` are incrementally synchronized with `/graphify . --update` per `skills/post-review/references/03-巡检与Evo环境.md` Step 8.5.

### Success Criteria

- `skill-validator check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki skills/deep-analysis` reports 0 orphan file warnings and `references/` total tokens `< 40,000` (down from `47,491`).
- `mcp__evoontology__validate_semantics(version="ontology_v4", workspace="D:/100-工作/200-交易/倍率分析推演/.evoontology")` returns `passed: true, error_count: 0, warning_count: 0`, with `0` occurrences of `current.db` in `.evoontology/versions/ontology_v4/`.
- A single call to `devig_oo_epc_batch` processes all 21 bookmakers' opening and latest 1X2 odds from `3075278.db` in `< 0.1s` and returns identical de-vigged probabilities to 42 individual `devig_oo_epc` calls (within `1e-4` rounding tolerance).
- Running the upgraded `ev_sql_08_late_movement_rebound` on `data/2026-11-05/3075278.db` deterministically surfaces Crown (`3`) and Easybets (`12`) dropping to `0.91` at `t_ext2` (`19:50~21:50`) and surging `+0.08` (`delta_w_late = +0.08`) to `0.99` full water at `t_latest` (`01:36~01:40`) in a single query with `truncated: false`.

### Scope Boundaries

**In Scope**
- Adding `devig_oo_epc_batch` and structured parameter error messages to `C:/Users/home/.gemini/services/sports-math/server.py` (and mirroring the tool contract in repo docs).
- Upgrading `ev_sql_08_late_movement_rebound` and cleaning `current.db` references in `.evoontology/versions/ontology_v4/evidence.json` and `constraints.json`.
- Isolating `ev_m1_probe` in `skills/post-review/references/03-巡检与Evo环境.md` and `skills/deep-analysis/references/01-看数与物理基准.md`.
- Moving `OKF-SPEC-v0.2.md` to `skills/deep-analysis/wiki/OKF-SPEC-v0.2.md` and enforcing progressive disclosure (max 2–3 matched Wiki cards) in `skills/deep-analysis/`.

**Out of Scope (Non-Goals)**
- **Writing Python scripts to judge match outcomes or auto-select 1X2 picks:** Forbidden by `AGENTS.md` §1.1 ("零业务代码") and H2; Python/SQL computes only objective de-vigged probabilities and 4-point time-series coordinates, while strategic interpretation stays 100% in the LLM.
- **Modifying `match-scraper` spider or ETL logic (`ingest_spider.py`):** Existing `.db` files already passed `GATE_FINAL` and `PRAGMA journal_mode=DELETE;`.
- **Executing the 5th sealed blind test inside this plan's implementation pass:** The user explicitly instructed `"先不急着启动第五次"`; the 5th blind test runs only after the plan is implemented and approved.

#### Deferred to Follow-Up Work

- Full 30-trajectory paired `Parent vs Candidate` evolution evaluation in `EvoOntology` (`start_evolution_run` / `accept_evolution`): deferred until daily live/blind trajectories accumulate to the official 30-task threshold.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Additive Batch OO-EPC Tool with Pinnacle Benchmark Delta in `sports-math`** `(session-settled: user-approved — chosen over modifying devig_oo_epc in place: preserves existing single-triple callers while eliminating 42-call tool loops)`. Governing `R1, R2`. `C:/Users/home/.gemini/services/sports-math/server.py` will add `@mcp.tool() def devig_oo_epc_batch(items: list[dict]) -> str`. Each item accepts `cid` (or `bookmaker`), `open_odds` (`[h, d, a]`), and optional `latest_odds` (`[h, d, a]`). The function vectorizes `_devig_oo_epc_core` across all rows in memory, computes `margin_open`, `margin_latest`, `open_prob`, `latest_prob`, and `delta_prob` (`latest_prob - open_prob` in percentage points), and if `cid == 177` (or `bookmaker == "平博"`) is present in `items`, automatically appends `gap_vs_pinnacle` (`latest_prob - pin_latest_prob`) for every commercial/sentinel/retail bookmaker. If any entry has `len != 3` or `odds <= 1.0`, it returns a structured JSON error naming the exact `cid`, field (`open_odds` vs `latest_odds`), and received value so the LLM can self-correct in one turn.
- KTD2. **Deterministic 4-Point Window-Function SQL for `ev_sql_08_late_movement_rebound` (OKF v0.2 §10 Attested Computation Pattern)** `(session-settled: user-approved — chosen over LLM-authored ad-hoc SQL queries: guarantees identical 4-point inflection coordinates across every subagent run)`. Governing `R4, R5`. In `.evoontology/versions/ontology_v4/evidence.json` and `skills/deep-analysis/references/01-看数与物理基准.md`, `ev_sql_08_late_movement_rebound` will use pure SQLite window functions over `亚盘变盘 WHERE 状态 != '滚'` for all 7 Asian Handicap bookmakers (`机构编号 IN (1, 3, 8, 12, 42, 47, 48)`) to deterministically compute:
  1. Opening state `t0`: `初盘时间, 初盘盘口, 初盘主水, 初盘客水` (`rn_asc = 1`);
  2. Early/mid extremum `t_ext1`: maximum home water (`max_w_time, max_w_line, max_w`) and distinct lines traversed (`GROUP_CONCAT(DISTINCT 盘口)`);
  3. Pre-close low-water inflection `t_ext2`: minimum home water reached after the opening/mid-peak (`min_w_after_peak_time, min_w_after_peak_line, min_w_after_peak`) prior to the final snapshot;
  4. Closing state `t_latest` & Late-Window Derivative: `最新时间, 最新盘口, 最新主水, 最新客水` (`rn_desc = 1`) and `ROUND(最新主水 - min_w_after_peak, 2) AS delta_w_late`.
- KTD3. **M1 Probe Namespace Isolation (`ev_m1_probe`) and Zero-Raw-JSON Boundary** `(session-settled: user-approved — chosen over sharing ev_sql_01_fundamentals between main session and worker: prevents duplicate event_id errors and 57-second tool circuit-breaker pauses)`. Governing `R3`. `skills/post-review/references/03-巡检与Evo环境.md` §3 step 5 will record the main session's M1 identity check under `event_id="ev_m1_probe"`, leaving `ev_sql_01_fundamentals` through `ev_sql_08_late_movement_rebound` completely unused for the `deep-analysis` worker. If a worker ever receives an `"already used"` error from `execute_ontology_query`, `01-看数与物理基准.md` instructs it to append a retry suffix (e.g., `_r1`) rather than re-submitting the identical `event_id` 3 times.
- KTD4. **OKF v0.2 Bundle Hygiene and Progressive Disclosure Gate** `(session-settled: user-approved — chosen over keeping OKF-SPEC-v0.2.md in references/ and listing all 12 concept files as mandatory reads: drops references/ tokens by 20% and keeps subagent context under 40k tokens)`. Governing `R6, R7, R8`. Move `skills/deep-analysis/references/OKF-SPEC-v0.2.md` to `skills/deep-analysis/wiki/OKF-SPEC-v0.2.md` and update `skills/deep-analysis/wiki/index.md` line 11 and `skills/deep-analysis/SKILL.md` to link it. In `skills/deep-analysis/references/01-看数与物理基准.md`, replace the bulk 12-concept enumeration with a strict OKF v0.2 §8 progressive disclosure rule: read `wiki/index.md` first, match the current match's deterministic signals from `ev_sql_01..08` + `devig_oo_epc_batch` against `index.md` §三, and call `read_file` on **at most 2–3 matched `wiki/` pages**.

### High-Level Technical Design

```mermaid
flowchart TB
  subgraph Stage1_M1["Stage 1->2: M1 Pre-Check (post-review)"]
    DB["data/{date}/{matchId}.db\n(journal_mode=DELETE)"] --> StartTask["start_ontology_task\n(locks data_source in task_id)"]
    StartTask --> Probe["execute_ontology_query\n(event_id = ev_m1_probe)"]
  end

  subgraph Stage2_Deterministic["Stage 2a: Deterministic Perception (deep-analysis)"]
    Probe --> Resolve["browse_semantics + resolve_ontology_task\n(21 Euro CIDs + 7 AH CIDs)"]
    Resolve --> SQL8["execute_ontology_query x8\n(ev_sql_01 .. ev_sql_08 4-Point Slice:\nt0, t_ext1, t_ext2, t_latest, delta_w_late)"]
    SQL8 --> BatchMath["devig_oo_epc_batch (1 call)\n(21 bookmakers open/latest OO-EPC,\nmargins, delta_p, gap_vs_pinnacle)"]
  end

  subgraph Stage2_Routing["Stage 2b: Lightweight Routing & Graph-First (OKF v0.2 + Graphify)"]
    BatchMath --> GraphQ["Graphify MCP (Touchpoints 1-3)\n(query_graph / get_node / get_neighbors)"]
    GraphQ --> IndexRoute["Read wiki/index.md #Section3\n(Match deterministic tension scalars)"]
    IndexRoute --> ProgressiveRead["Selective read_file (Cap: 2-3 pages)\n(Only matched playbooks/concepts;\nverify YAML not: boundary)"]
  end

  subgraph Stage2_Verdict["Stage 2c: Tactical Adjudication & Handoff"]
    ProgressiveRead --> TenSteps["10-Step Deduction + W1-W7\n+ 4D Contract Card"]
    TenSteps --> FinishTask["finish_ontology_task\n(Zero-Knowledge Conservation Check)"]
  end
```

### System-Wide Impact

- **Consumer Compatibility (`skills/recommendation/SKILL.md`):** `recommendation` verifies `announce.comprehensive_assessment` and `announce.memory_summary` v3 fields plus the 4 black-box trajectory conservation laws defined in `skills/deep-analysis/references/03-裁决与交接.md` (§417–423). All consumer field names remain identical; `03-裁决与交接.md` and `recommendation/SKILL.md` treat `devig_oo_epc_batch` and `devig_oo_epc` as equivalent native OO-EPC proofs.
- **EvoOntology Semantic Validation:** Updating `.evoontology/versions/ontology_v4/evidence.json` and `constraints.json` keeps `ontology_v4` as the active version while ensuring `validate_semantics` passes with zero errors and zero warnings.
- **Knowledge Graph Synchronization:** Modifying `skills/` and `.evoontology/versions/ontology_v4/` requires running `/graphify . --update` at completion so `graphify-out/graph.json` reflects the updated SQL evidence and OKF file paths.

---

## Implementation Units

### U1. Add Batch OO-EPC De-Vigging and Structured Error Feedback to `sports-math` MCP

- **Goal:** Enable single-call batch OO-EPC de-vigging across all 21 bookmakers' opening and latest 1X2 odds with automatic Pinnacle (`177`) scissor-gap calculation and self-correcting error payloads.
- **Requirements:** `R1`, `R2` (`KTD1`)
- **Dependencies:** None
- **Files:**
  - `C:/Users/home/.gemini/services/sports-math/server.py` *(external local MCP service file explicitly named in scope)*
- **Approach:**
  1. Extract the pure numerical OO-EPC solver from `devig_oo_epc` into an internal helper `_solve_oo_epc(home_odds: float, draw_odds: float, away_odds: float) -> dict` so both single and batch tools share one SSOT implementation.
  2. Keep `devig_oo_epc(home_odds, draw_odds, away_odds)` intact, enhancing its error return to specify which parameter (`home_odds`, `draw_odds`, or `away_odds`) violated `> 1.0`.
  3. Add `@mcp.tool() def devig_oo_epc_batch(items: list[dict]) -> str` accepting a list of bookmaker dicts (`{"cid": 177, "name": "平博", "open": [1.41, 4.91, 7.60], "latest": [1.43, 4.86, 6.72]}`).
  4. Compute opening and latest OO-EPC probabilities, `margin_open_pct`, `margin_latest_pct`, and `delta_prob_pct` (`latest - open` for home/draw/away) for each item; when Pinnacle (`cid=177` or `name="平博"`) is present in `items`, compute `gap_vs_pin_latest_pct` (`bookmaker_latest_prob - pin_latest_prob`) for each item.
  5. Return structured JSON with `count`, `pinnacle_anchor`, `results`, and `errors` (listing exact offending `cid` and field on bad input instead of raising an unhandled exception).
- **Execution note:** Verify the new function via direct Python import smoke check against the 21-bookmaker odds of `3075278` before proceeding.
- **Patterns to follow:** `C:/Users/home/.gemini/services/sports-math/server.py` (`devig_oo_epc` FastMCP `@mcp.tool()` decorator and JSON string return pattern).
- **Test scenarios:**
  - **Happy path (21-bookmaker batch with Pinnacle anchor):** Passing 21 bookmakers with `open` and `latest` triples (including `cid=177` Pinnacle `[1.41, 4.91, 7.60] -> [1.43, 4.86, 6.72]` and `cid=1129` Sporttery `[1.36, 4.40, 6.35] -> [1.28, 4.75, 7.50]`) returns all 21 de-vigged rows in one call, matching single `devig_oo_epc` outputs to 4 decimal places and reporting `delta_prob_pct` and `gap_vs_pin_latest_pct`.
  - **Edge case (opening-only or missing Pinnacle):** Passing items where `latest` is omitted or `cid=177` is absent computes all available triples and sets `pinnacle_anchor: null` without failing.
  - **Error path (invalid odds `<= 1.0` or wrong array length):** Passing an item with `open: [0.95, 3.50, 4.20]` or `latest: [1.40, 4.50]` returns a structured error object naming the `cid`, offending field, and value (`All odds must be > 1.0`) without crashing the batch or server.
- **Verification:** `grep -c "def devig_oo_epc_batch" "C:/Users/home/.gemini/services/sports-math/server.py"` outputs `1`, and a Python smoke invocation on `3075278` odds returns `status: "success"` with 21 processed bookmakers.

### U2. Upgrade `ev_sql_08` to Deterministic 4-Point Trajectory Slice and Clean `ontology_v4` Metadata

- **Goal:** Make the 4-point N-shape trajectory (`t0`, `t_ext1`, `t_ext2`, `t_latest`, `delta_w_late`) a deterministic SQL computation in `EvoOntology` and purge all 16 stale `data/.evo/current.db` references from `ontology_v4`.
- **Requirements:** `R4`, `R5` (`KTD2`)
- **Dependencies:** None
- **Files:**
  - `.evoontology/versions/ontology_v4/evidence.json`
  - `.evoontology/versions/ontology_v4/constraints.json`
- **Approach:**
  1. In `.evoontology/versions/ontology_v4/evidence.json`, update `ev_sql_08_late_movement_rebound` (`query` and `result`) to cover all 7 Asian Handicap bookmakers (`机构编号 IN (1, 3, 8, 12, 42, 47, 48)`) and compute: opening snapshot (`初盘时间, 初盘盘口, 初盘主水`), peak-water extremum (`极值高水时间, 极值高水盘口, 最高主水`), post-peak low-water inflection (`晚间低水拐点时间, 晚间低水盘口, 拐点最低主水`), closing snapshot (`最新时间, 最新盘口, 最新主水, 最新客水`), and `ROUND(最新主水 - 拐点最低主水, 2) AS delta_w_late`.
  2. In `.evoontology/versions/ontology_v4/evidence.json` (15 occurrences) and `.evoontology/versions/ontology_v4/constraints.json` (line 315, 1 occurrence), replace `data/.evo/current.db` with `data/{销售日}/{matchId}.db (task-locked read-only SQLite snapshot)`.
  3. Run `mcp__evoontology__validate_semantics` on `ontology_v4` to confirm schema and cross-reference integrity.
- **Execution note:** Test the upgraded `ev_sql_08_late_movement_rebound` query against `data/2026-11-05/3075278.db` via read-only SQLite to verify that Crown (`3`) and Easybets (`12`) output `拐点最低主水 = 0.91`, `最新主水 = 0.99`, and `delta_w_late = 0.08`.
- **Patterns to follow:** `.evoontology/versions/ontology_v4/evidence.json` (`ev_sql_06_ah_moves` CTE window function style).
- **Test scenarios:**
  - **Happy path (4-point N-shape detection on `3075278.db`):** Running the upgraded `ev_sql_08_late_movement_rebound` SQL on `data/2026-11-05/3075278.db` returns 7 rows (bookmakers `1, 3, 8, 12, 42, 47, 48`) with `delta_w_late = 0.08` for Crown (`3`) and Easybets (`12`), `0.05` for Bet365 (`8`), and `0.03` for Pinnacle (`47`).
  - **Edge case (monotonic trajectory with no late rebound):** On a match where home water decreases monotonically to close (`最新主水 == 拐点最低主水`), `delta_w_late` evaluates to `0.0`, confirming a genuine Head-Fake or continuous tightening (`delta_w_late <= 0`).
  - **Integration scenario (EvoOntology semantic validator):** `mcp__evoontology__validate_semantics(version="ontology_v4", workspace="D:/100-工作/200-交易/倍率分析推演/.evoontology")` returns `passed: true, error_count: 0, warning_count: 0`.
- **Verification:** `grep -c "current\.db" .evoontology/versions/ontology_v4/constraints.json .evoontology/versions/ontology_v4/evidence.json` returns `0` for both files, `grep -c "delta_w_late" .evoontology/versions/ontology_v4/evidence.json` returns `>= 1`, and `validate_semantics` passes with 0 errors/warnings.

### U3. Relocate `OKF-SPEC-v0.2.md` and Enforce Lightweight Routing, M1 Namespace Isolation, and Progressive Disclosure in Skills

- **Goal:** Eliminate the `skill-validator` orphan warning on `deep-analysis`, isolate `ev_m1_probe` from worker SQL event IDs, wire `devig_oo_epc_batch` and the 4-point `ev_sql_08` into the reading contract, and cap per-match Wiki reads to 2–3 matched cards.
- **Requirements:** `R3`, `R4`, `R6`, `R7`, `R8` (`KTD2`, `KTD3`, `KTD4`)
- **Dependencies:** `U1`, `U2`
- **Files:**
  - `skills/deep-analysis/wiki/OKF-SPEC-v0.2.md` *(moved from `skills/deep-analysis/references/OKF-SPEC-v0.2.md`)*
  - `skills/deep-analysis/wiki/index.md`
  - `skills/deep-analysis/SKILL.md`
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `skills/deep-analysis/references/02-三盘定价.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
  - `skills/post-review/references/03-巡检与Evo环境.md`
  - `skills/recommendation/SKILL.md`
- **Approach:**
  1. Move `skills/deep-analysis/references/OKF-SPEC-v0.2.md` to `skills/deep-analysis/wiki/OKF-SPEC-v0.2.md` and update `skills/deep-analysis/wiki/index.md` (line 11) and `skills/deep-analysis/wiki/log.md` to reference `OKF-SPEC-v0.2.md` under `wiki/`.
  2. In `skills/post-review/references/03-巡检与Evo环境.md` (§3 step 5), change the M1 pre-check identity probe `event_id` from `"ev_sql_01_fundamentals"` to `"ev_m1_probe"`, reserving `ev_sql_01_fundamentals`..`ev_sql_08_late_movement_rebound` exclusively for the `deep-analysis` worker.
  3. In `skills/deep-analysis/references/01-看数与物理基准.md`:
     - Sync `ev_sql_08_late_movement_rebound` SQL with `U2`'s 4-point deterministic query (`delta_w_late`);
     - Instruct the analyst to call `devig_oo_epc_batch` once (or `devig_oo_epc` for single triples) instead of looping 42 sequential calls;
     - Add the **Event ID & Zero-Raw-JSON Isolation Rule**: never call `read_file` on `.evoontology/tasks/*.json` or `.evoontology/trajectories/*.json` during deduction; if an `event_id` collision ever occurs, append `_r1` instead of retrying the identical `event_id`;
     - Replace the 12-concept bulk list at Step 2 with **OKF v0.2 §8 Progressive Disclosure**: read `wiki/index.md` first, match the current match's deterministic tension scalars against `index.md` §三, and `read_file` **最多只准按需点开当场命中的 2~3 篇 `wiki/` 战法或概念卡** (never bulk-loading unmatched cards).
  4. In `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/02-三盘定价.md`, `skills/deep-analysis/references/03-裁决与交接.md`, and `skills/recommendation/SKILL.md`, update tool references so `devig_oo_epc_batch` (and `devig_oo_epc`) are recognized as the official `sports-math` OO-EPC de-vigging tools while preserving every `announce.comprehensive_assessment` and `announce.memory_summary` consumer field unchanged.
- **Patterns to follow:** `skills/deep-analysis/SKILL.md` (`GATE_FOR` / `RETURN_TO` state-machine routing and zero-coupling handoff rules).
- **Test scenarios:**
  - **Happy path (`skill-validator` check on `skills/deep-analysis`):** Running `skill-validator check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki skills/deep-analysis` reports 0 errors, 0 orphan file warnings, and `references/` total tokens `< 40,000`.
  - **Edge case (`event_id` collision prevention):** Main session runs M1 probe with `event_id="ev_m1_probe"`, and worker subsequently runs `event_id="ev_sql_01_fundamentals"` on the same `task_id` with 0 collision errors.
  - **Integration scenario (Consumer contract preservation):** Checking `skills/recommendation/SKILL.md` against `skills/deep-analysis/references/03-裁决与交接.md` confirms all 12 top-level `announce.memory_summary` v3 keys (`card_version` through `premortem`) and `announce.comprehensive_assessment` keys remain unchanged.
- **Verification:** `test ! -f skills/deep-analysis/references/OKF-SPEC-v0.2.md && test -f skills/deep-analysis/wiki/OKF-SPEC-v0.2.md` exits `0`, `grep -c "ev_m1_probe" skills/post-review/references/03-巡检与Evo环境.md` returns `>= 1`, and `grep -c "最多只准按需点开.*2~3" skills/deep-analysis/references/01-看数与物理基准.md` returns `>= 1`.

### U4. Synchronize Graphify Knowledge Graph and Run Full Gate Audit

- **Goal:** Synchronize `graphify-out/` with the updated skill contracts and ontology definitions so Graphify MCP queries (`query_graph`, `get_node`, `get_neighbors`, `shortest_path`) reflect the new 4-point gate and batch de-vigging workflow.
- **Requirements:** `R9`
- **Dependencies:** `U1`, `U2`, `U3`
- **Files:**
  - `graphify-out/graph.json`
  - `graphify-out/graph.html`
  - `graphify-out/GRAPH_REPORT.md`
  - `graphify-out/manifest.json`
- **Approach:**
  1. Execute `/graphify . --update` workflow per `skills/post-review/references/03-巡检与Evo环境.md` Step 8.5 to incrementally re-extract modified files and regenerate `graphify-out/graph.json`, `graph.html`, `GRAPH_REPORT.md`, and `manifest.json`, cleaning up any `.graphify_*` temporary files.
  2. Query `mcp__graphify__query_graph` for `devig_oo_epc_batch` / `Late-Window Monotonicity Gate` and run `git diff --check` across the repository.
- **Test expectation:** `none -- knowledge-graph artifact regeneration and repository integrity verification verified by MCP query and git diff --check`.
- **Verification:** `git diff --check` exits `0` with empty output, and `mcp__graphify__graph_stats` confirms the updated graph is loaded with 0 temporary `.graphify_*` files remaining in the repo root.

---

## Verification Contract

| Gate ID | Target Files | Exact Command / Predicate | Pre-Change Baseline (Measured) | Required Post-Change Output |
| :--- | :--- | :--- | :--- | :--- |
| `VG1` | `C:/Users/home/.gemini/services/sports-math/server.py` | `grep -c "def devig_oo_epc_batch" "C:/Users/home/.gemini/services/sports-math/server.py"` | `0` | `1` |
| `VG2` | `skills/deep-analysis/references/01-看数与物理基准.md`, `.evoontology/versions/ontology_v4/evidence.json` | `grep -c "delta_w_late" skills/deep-analysis/references/01-看数与物理基准.md .evoontology/versions/ontology_v4/evidence.json` | `0` in both files | `>= 1` in both files |
| `VG3` | `.evoontology/versions/ontology_v4/constraints.json`, `.evoontology/versions/ontology_v4/evidence.json` | `grep -c "current\.db" .evoontology/versions/ontology_v4/constraints.json .evoontology/versions/ontology_v4/evidence.json` | `constraints.json:1`, `evidence.json:15` | `0` in both files |
| `VG4` | `skills/deep-analysis/references/OKF-SPEC-v0.2.md`, `skills/deep-analysis/wiki/OKF-SPEC-v0.2.md` | `test ! -f skills/deep-analysis/references/OKF-SPEC-v0.2.md && test -f skills/deep-analysis/wiki/OKF-SPEC-v0.2.md && skill-validator check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki skills/deep-analysis` | `references/OKF-SPEC-v0.2.md` exists (`47,491` tokens, 1 orphan warning) | Exit `0` or `2` with `0` orphan warnings and `references/` total `< 40,000` tokens |
| `VG5` | `skills/deep-analysis/references/01-看数与物理基准.md`, `skills/post-review/references/03-巡检与Evo环境.md` | `grep -c "最多只准按需点开.*2~3" skills/deep-analysis/references/01-看数与物理基准.md && grep -c "ev_m1_probe" skills/post-review/references/03-巡检与Evo环境.md` | `0` and `0` | `>= 1` and `>= 1` |
| `VG6` | `.evoontology/versions/ontology_v4/` | `mcp__evoontology__validate_semantics(version="ontology_v4", workspace="D:/100-工作/200-交易/倍率分析推演/.evoontology")` | `passed: true` (with stale `current.db` strings) | `passed: true, error_count: 0, warning_count: 0` |

---

## Definition of Done

- All four Implementation Units (`U1`–`U4`) are completed in dependency order.
- Verification gates `VG1` through `VG6` pass with their exact post-change outputs printed as evidence.
- `skills/recommendation/SKILL.md` consumer contract (`announce.comprehensive_assessment` and `announce.memory_summary` v3 fields) is preserved without breaking changes.
- `git diff --check` returns 0 whitespace or conflict errors, and no `.graphify_*`, `*.db-wal`, `*.db-shm`, or ad-hoc script files exist in the working tree.
- No `git commit` or `git push` is executed without explicit user authorization (`AGENTS.md` §4.4).
