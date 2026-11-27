---
title: Stage 2 Six-Principles Acceleration and E2E Pipeline Fixes - Plan
type: perf
date: 2026-11-27
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Stage 2 Six-Principles Acceleration and E2E Pipeline Fixes Plan

## Goal Capsule

- **Objective:** Operators running multi-match football prediction pipelines receive complete, post-review-ready predictions and accurate parlay and contextual-ledger settlements faster and at substantially lower output-token cost, while preserving 100% EvoOntology-only match data access, existing pure-odds prediction accuracy, and full post-review auditability.
- **Means:** Apply the Six Architectural Principles across 5 dependency-ordered units (`U1`–`U5`) anchored by `KTD1`–`KTD5`: fix Stage 3/M2 parlay parsing/settlement and zero-miss/nullable-rate rendering (`U1`), unify Stage 2 vs. M2 and bootstrap contextual bucket parity (`U2`), offload Stage 2 card boilerplate assembly, single-source projection, and pre-seal validation to a `stdlib + PyYAML` deterministic packer with structured error feedback (`U3`), switch `Q1–Q7` to single-turn EvoOntology batching while tightening `Q2–Q7` SQL and single-source card authoring contracts (`U4`), and align legacy M1 probe rules plus run a fully isolated scratch-workspace E2E speed/token benchmark (`U5`).
- **Authority and Boundaries:** Planning-only until the user approves execution (`AGENTS.md §2.2 #7`). Implementation spans two repositories: primary repository `supodds` (repo-relative paths below) and sibling local MCP service `[sports-math]` (prefixed `[sports-math] <path>` below). Upstream `EvoOntology` remains 100% unmodified; zero direct `.db` access outside official `evo-semantic` MCP; zero edits to pure-odds playbooks, `devig_oo_epc`/`conformal`/`bayesian` math formulas, or historical `data/` archives; zero mutations to live `.evoontology/trajectories/` or `.evoontology/project.json` during benchmarks; zero unauthorized Git commits or pushes (`AGENTS.md §2.2 #5`).
- **Stop Conditions:** Halt and escalate if (a) any new Stage 2 helper imports `sqlite3` or opens `.db` files directly (violating `KD1`), (b) any existing test in `supodds` (`16` baseline tests) or `[sports-math]` (`42` baseline tests) regresses, (c) `settle_day.py --sales-date 2026-11-26 --phase audit` reaches `>= 5500` UTF-8 bytes or breaks `conservation_all_ok == True`, (d) any rule written under `skills/` introduces team names, 7-digit match IDs, or magic-threshold 1X2 vetoes (violating `H2`), or (e) `pack_card.py`-generated YAML cards fail consumption by `settle_day.py`, `[sports-math] engines/sync.py`, `[sports-math] engines/common.py`, or `recommendation/SKILL.md`.
- **Execution Profile:** `code` (dual-repo deterministic Python tooling + surgical bug fixes + EvoOntology query batching/SQL tightening + unit/integration tests + scratch-isolated replay speed/token benchmark + Graphify incremental sync).

---

## Product Contract

### Summary

A live isolated 3-match full-pipeline benchmark (`M1 -> Stage 2 parallel workers -> Sealing -> Stage 3 -> M2 post-review`) proved that the pipeline is accurate (`3/3` 1X2 primary hits, zero infinite loops, zero SQL truncations) and that post-review is already fast (`3m 19s`), while pinpointing two high-leverage Stage 2 token/latency bottlenecks and four concrete production defects. By eliminating multi-turn sequential `Q1–Q7` thinking overhead via single-turn EvoOntology batching, tightening `Q2–Q7` SQL tokens, moving deterministic card assembly, single-source projection, and pre-seal validation into a flat `stdlib + PyYAML` tool (`--pack-inplace` on native UTF-8 `write_file` payloads strictly downstream of `evo-semantic` MCP), and fixing all four E2E defects, we target `>= 45%` lower Stage 2 output tokens and `>= 35%` faster Stage 2 wall-clock time without losing accuracy or post-review audit depth.

### Problem Frame

Empirical telemetry from the 4-agent E2E benchmark (`26m 39s` wall time, `65` turns, `180` tool calls, `8,963,777` total tokens, `351,070` output tokens) and clean single-match baselines (`666s–782s` wall time and `68.8k–83.6k` output tokens per match) shows that **Stage 2 consumes `64%` of total wall time and `84%` (`294.9k`) of all output tokens**:

1. **Monster Bottleneck #1 — Hand-Typed 32–37 KB YAML Card Duplication & High-Effort Synthesis Turns (`~33k–51k` output+thinking tokens, `5–7.5 min`/match):** Real E2E cards measure `32,195–32,794` UTF-8 bytes (`2.3x` above the `~14 KB` target). Byte profiling of a real `32,794 B` card shows `ten_steps` (`9,819 B`, `30%`), `data_ref` (`4,744 B`, `14.5%`), `comprehensive_assessment` (`4,521 B`, `13.8%`), and `mechanism.contract_card` (`4,505 B`, `13.7%`) rewrite the exact same odds trajectories, player lists, probabilities, and reasoning 3–4 times, driven in part by `03-裁决与交接.md:142`'s unqualified `严禁删减字数`, after which the Worker manually re-types `worker_receipt`, `final_answer`, and `meta_index_row` on the next turn.
2. **Monster Bottleneck #2 — Sequential Multi-Turn `Q1–Q7` Execution & Verbose `24,816 B` SQL Templates:** `skills/deep-analysis/SKILL.md:52` and `01-看数与物理基准.md:39` mandate sequential `Query #1–#7` execution (`顺序执行`) even though all seven read-only SQL queries have zero data dependencies on each other and upstream `EvoOntology`'s synchronous single-threaded stdio MCP loop safely serializes a single-turn batch with zero task-file write races — forcing unnecessary full-context LLM turns and hidden reasoning blocks. Simultaneously, `skills/deep-analysis/references/01-看数与物理基准.md` totals `30,989` UTF-8 bytes (`24,816 B` fenced `Q1–Q7` SQL + `6,173 B` prose), repeating multi-byte CJK column names and `julianday(... || '+08:00')` expressions across 5–7 CTE layers.
3. **Production Bug #1 — Stage 3 Parlay Format, Sporttery Mixed-Leg Parsing & False-Loss Accounting:** `skills/recommendation/SKILL.md:116–117` specifies non-bold bullets (`- 博高赔混投 2 串 1：主队A vs 客队B [+1]让胜（1.72） × ...`), whereas `skills/post-review/scripts/settle_day.py:370` hard-requires `stripped.startswith("- **")`, silently dropping live Stage 3 parlays (`0/0`). Moreover, `_settle_parlays` (`lines 395–425`) splits on bare `[×xX]` (breaking on `"1X2"`), fails on canonical Sporttery `[±N]让胜/让平/让负` legs and `周XNNN` match-code prefixes (`hit=None`), and `lines 871–872` count unparsed `hit=None` parlays in `parlay_cnt` as permanent losses.
4. **Production Bug #2 — Stage 2 vs. M2 & Bootstrap Contextual Bucket Skew (`-0.5` Half-Ball):** When a Worker writes `regime.ah_tier_and_refund: "中盘 ; no_refund"` without a numeric line, Stage 2 `bayesian_select_playbooks` maps `"中盘"` to `national_team:mid` and freezes `wiki_scan.context_bucket: "national_team:mid"`. At M2, `[sports-math] engines/sync.py:133` calls `_enrich_ah_regime(..., ah_pick)` which injects `(-0.5)` and overrides `wiki_scan.context_bucket` into `national_team:even_shallow` (and `[sports-math] engines/bayesian.py:888–893` `bootstrap_from_repo` also ignores `wiki_scan.context_bucket`), causing Stage 2 vs. M2 train-test bucket skew.
5. **Production Bug #3 — Cold-Start/Zero-Denom `None%` & Empty Zero-Miss Sections in Post-Review Markdown:** `skills/post-review/scripts/settle_day.py:1204` renders literal `0/0（None%）` when `conformal_raw_rate is None` (and nullable rates at `lines 1136–1138, 1205` lack `None` guards on zero-denominator slates), while `lines 1167` and `1193` emit empty `❌ 未中（0 场首选未中深度抓包）：` and `🔄 反事实分析（赛前平博真实对账）：` headings on 100%-hit days.
6. **Production Bug #4 — Legacy Probe Self-Contradiction (`03:82` & `04:15`) & `final_answer.coverage` Key Drift:** `skills/post-review/references/03-巡检与Evo环境.md:82` unconditionally filters `AND julianday('{snapshot_captured_at}') IS NOT NULL` (and `skills/deep-analysis/references/04-Worker可靠性协议.md:15` halts with `input_error` when absent), conflicting with `03-巡检与Evo环境.md:72`'s ban on fabricating `snapshot_captured_at` on legacy archives lacking Stage 1 `fetched_at` receipts. Meanwhile `skills/deep-analysis/references/03-裁决与交接.md:137` abbreviates `constraints_checked/total/failed/source` (drifting from `constraints_total`) and specifies `<= 3 KB` while `04:9,25` & `SKILL.md:116` specify `<= 2 KB`.

### Key Decisions

- KD1. **Strict EvoOntology-Only Match Data Access Boundary** *(session-settled: user-directed — chosen over reading SQLite `.db` directly via a custom Python tool or modifying upstream `EvoOntology`: all match data reading/querying remains 100% inside official `evo-semantic` MCP; upstream `EvoOntology` stays untouched; new Stage 2 tooling strictly processes post-query reasoning payloads and never opens `.db` files)*. Governs `R3`, `R4`, `R5`, `R7`.
- KD2. **Deterministic Card Packer & Validator (`stdlib + PyYAML`) in `supodds` via In-Place Native UTF-8 Packing (Six Principles 1, 5, 6)** *(session-settled: user-approved — chosen over continuing hand-typed 35 KB YAML writes or adding card persistence to pure-math `[sports-math]`: keeps `supodds` card schema and validation self-contained in `skills/deep-analysis/scripts/pack_card.py` with zero new third-party dependencies beyond `settle_day.py`'s `PyYAML`, eliminates 3–4x prose duplication via deterministic single-source projection into canonical `card_version: 3` YAML, validates dynamically against `.evoontology/versions/{ontology_version}/constraints.json` without echoing missing constraint IDs, uses `--pack-inplace <card_path>` after native UTF-8 `write_file` to bypass Windows PowerShell 5.1 ASCII stdin corruption cleanly with zero temp files, and returns structured actionable JSON errors + canonical `<= 3 KB` pointer receipts)*. Governs `R3`, `R4`, `R6`, `R7`.
- KD3. **Unified `-0.5` Context Bucket Parity Without Migrating Historical Ledgers or Breaking Step-1 Taxonomy** *(session-settled: user-approved — chosen over re-bucketing `-0.5` to `mid` and migrating 95 historical `bayesian_tracker.jsonl` rows: preserves existing numerical cutoffs `0/0.25/0.5 -> even_shallow`, `0.75/1.0 -> mid`, `>1.0 -> deep`, makes both `[sports-math] engines/sync.py` and `engines/bayesian.py` `bootstrap_from_repo` respect valid canonical `wiki_scan.context_bucket` when present, and requires an explicit signed numeric handicap line in Stage 2 `regime.ah_tier_and_refund` while preserving `handicap-tier-taxonomy.md`'s Chinese tier labels)*. Governs `R2`, `R3`, `R6`.
- KD4. **Single-Turn EvoOntology `Q1–Q7` Batching & Lossless SQL Tightening Without a CLI SQL Printer** *(chosen over sequential `Q1–Q7` turns or writing a `--render-sql` script: single-turn batched `Q1–Q7` via `evo-semantic` eliminates up to 6 full-context LLM turns and thinking blocks within `KD1` with zero write race in EvoOntology's single-threaded stdio server, while tightening `Q2–Q7` in `01-看数与物理基准.md` with internal short ASCII CTE aliases and exact Chinese final `SELECT` columns cuts both input read and output emit tokens without adding tool turns)*. Governs `R5`, `R7`.
- KD5. **Zero-Regression Protection for Accuracy and Already-Fast Post-Review** *(session-settled — chosen over re-architecting M2 or touching betting playbooks/math: leaves `wiki/playbooks/`, `devig_oo_epc`/`conformal`/`bayesian` math formulas, and `post-review`'s `3m 19s` architecture untouched, fixing only the concrete E2E defects)*. Governs `R1`, `R2`, `R6`, `R7`.

### Requirements

#### Capability A — E2E Production Defect Fixes

- R1. Update `skills/post-review/scripts/settle_day.py` so: (a) `parse_meta_md` (`lines 370–385`) parses both bold (`- **<label>**：<body>`) and non-bold (`- <label>：<body>`) parlay bullets matching `skills/recommendation/SKILL.md:116–117` whenever `"串"` appears in the label and the pre-`[｜|]` body contains Unicode `×` or whitespace-delimited `\s+[xX]\s+` (skipping `0\s*组` and non-leg notes such as `"1X2"` explanations); (b) `_settle_parlays` (`lines 395–425`) splits legs with `×` or `\s+[xX]\s+`, strips optional `周XNNN` match-code prefixes, parses Sporttery `[±N]让胜/让平/让负` legs accurately, and `lines 871–872` exclude `parse_status == "manual_check_required"` (`hit is None`) parlays from automatic `parlays_count` loss denominators; (c) all nullable rate percentages at `lines 1136–1138` and `1204–1205` render cleanly (`冷启动未就绪` for `conformal_raw_rate is None`, `—` for other zero-denominator rates — zero literal `None%`); and (d) `lines 1167–1198` collapse empty miss/counterfactual headers into one clean confirmation line strictly when `ds['evaluated_count'] > 0 and missed_count == 0` (preserving non-zero miss rendering byte-for-byte).
- R2. Update `[sports-math] engines/sync.py` AND `[sports-math] engines/bayesian.py:888–893` (`bootstrap_from_repo`) so both extract `wiki_scan.context_bucket`, validate it against `VALID_CONTEXT_BUCKETS`, and pass explicit `context_bucket` into `BayesianTrackerEngine` / `resolve_context_parts` when valid (falling back to existing `_enrich_ah_regime` + `resolve_context_parts` for legacy cards without `wiki_scan.context_bucket`, touching zero existing historical rows); update `skills/deep-analysis/references/03-裁决与交接.md:43` so `regime.ah_tier_and_refund` requires an explicit signed numeric handicap line (e.g., `(-0.25)`, `(-0.5)`, `(-1.0)`) while preserving `handicap-tier-taxonomy.md`'s Chinese tier labels.

#### Capability B — Deterministic Stage 2 Card Packer, Single-Source Projection & Structured Error Loop

- R3. Implement a deterministic production script `skills/deep-analysis/scripts/pack_card.py` (`stdlib + PyYAML` — zero new third-party dependencies beyond `settle_day.py`; strictly zero `sqlite3` imports, zero `.db` reads, zero network calls, zero temp files outside atomic target replace) exposing one flat interface (`--pack-inplace <card_path> [--repo-root <path>]` as primary Stage 2 workflow after native UTF-8 `write_file`, plus `--stdin --write [--output <path>] [--repo-root <path>]` for programmatic/test invocation; no unused `--dry-run` or `--validate` modes):
  - Accepts a documented compact single-source JSON payload (schema specified in `U3` and quick-referenced in `03-裁决与交接.md`) containing distinct machine-parseable `picks.{ah,ou}` + `col6_decode` separate from `decision.three_dimensions` rationale, explicit Worker-supplied `data_ref.constraints_source` (never auto-defaulted), nullable cold-start `conformal`, and explicit `meta.{sales_date,code,analysis_phase,known_answer_replay}` persisted to `data_ref.research.analysis_phase` and top-level `known_answer_replay` (when `true`).
  - Eliminates cross-section prose duplication by deterministically auto-deriving boilerplate (`worker_receipt`, `comprehensive_assessment.{match_header,picks,poisson_status,oo_epc_probabilities,coverage,confidence,conformal_tier,conformal_set_size,venn_abers_overlap}`, `memory_summary.card_version: 3`, `identity`, `data_ref` derived fields, Step 4 Poisson `"不做泊松"`) AND deterministically projecting `comprehensive_assessment.{key_points,doubts,contradictions,risks}` from concise canonical synthesis bullets when not overridden, so written `card_version: 3` YAML stays cleanly `<= 18 KB` (`10–16 KB` typical).
  - Deterministically validates all pre-seal contracts before writing disk: mojibake guard (rejecting ASCII `??` runs or missing CJK in Chinese analytical fields), identity & `prematch` `odds_cutoff < kickoffTime`, `primary != secondary`, normalized 1X2 probabilities, parenthesis-stripped Constantinou dual-market self-consistency (handling both `+X`/受让不败 and Sporttery `[±N]让胜/让负`), Four Conservation Laws pre-checks (`seven_tables_zero_truncation == true`, `resolve_truncated == false`, `truncated_events == []`, `constraints_failed == []`, `constraints_source == "resolve"`, full dynamic set match of Worker-supplied `constraints_checked` against `.evoontology/versions/{ontology_version}/constraints.json` `severity == "block"` IDs — emitting ONLY `observed_count` vs `expected_count` and prompting to re-run missing `resolve_ontology_task` batches, NEVER echoing verbatim missing constraint IDs per `03-裁决与交接.md:130` — plus token-based 7 canonical table coverage in `coverage_manifest` with zero `truncated=true`), `ten_steps == 10` (`step 4 == "不做泊松"`, zero `"..."` placeholders, `[W1]`–`[W3]`/`[W6]`/`[W7]` tags on required steps, `[W4]` on Step 6, `W5` `"假设"` in `bookmaker_hypothesis`), mandatory 4-key bandit on `matched >= 3` (or `>= 3` playbook hits) + structured `[{page, direction}]` validation on ANY non-empty `shadow_candidates` regardless of `matched`, latest-clause numeric handicap line in `regime.ah_tier_and_refund` matching `wiki_scan.context_bucket` strictly by numeric bucket (`context.py:82–162`) without rejecting `handicap-tier-taxonomy.md` Chinese tier labels, 3-way boolean `venn_abers_overlap` parity when `venn_abers_status == "ok"`, `F1`/`F2` falsifiers & `premortem`, and hard caps `final_answer <= 2048` UTF-8 bytes & outer pointer receipt `<= 3072` UTF-8 bytes.
  - On validation failure, exits non-zero without mutating canonical YAML (for `--pack-inplace`, leaves the raw JSON file intact for 1-turn edit/retry) and emits structured actionable JSON (`status: "error"`, `errors: [{field, code, message, fix_hint}]`).
  - On pass, atomically writes canonical `card_version: 3` YAML (`sort_keys=False`, `allow_unicode=True`, wide line width, `worker_receipt` on line 1, `wiki_scan` within lines `1–100`) and prints ONE `<= 3072 B` JSON pointer receipt containing `card_path`, `card_bytes`, `advisory_warnings`, `worker_receipt`, `final_answer` (`<= 2048 B`, canonical `constraints_checked/constraints_total/constraints_failed/constraints_source` keys), `meta_index_row`, and `seven_col_base`.
- R4. Ensure `pack_card.py`-generated `card_version: 3` YAML cards preserve 100% of fields and line-order invariants consumed by `skills/post-review/scripts/settle_day.py`, `[sports-math] engines/sync.py`, `[sports-math] engines/common.py`, and `skills/recommendation/SKILL.md` (including `lines 1–100` cross-session recovery and `04-Worker可靠性协议.md:27` single-line `edit_file` sealing).

#### Capability C — Single-Turn EvoOntology `Q1–Q7` Batching, SQL Tightening & Contract Alignment

- R5. Update `skills/deep-analysis/SKILL.md:52` and `skills/deep-analysis/references/01-看数与物理基准.md:39` to replace sequential `Q1–Q7` execution (`顺序执行`) with **single-turn batched `Q1–Q7` execution** (plus concurrent `devig_oo_epc_batch` + `query_graph` + `wiki/index.md` read once `Q1–Q7` return), and tighten `Q2–Q7` SQL in `01-看数与物理基准.md` using `ko_jd` + clean short ASCII internal CTE column aliases (preserving exact Chinese output column names in final `SELECT` and `+08:00` symmetry on `最新距开球h` in `Q3`/`Q4`), reducing fenced `Q1–Q7` SQL from `24,816 B` to `<= 18,500 B` (`>= 25%` cut) and total file size from `30,989 B` to `<= 24,800 B`, verified against frozen pre-change golden outputs on an automated synthetic 7-table in-memory SQLite fixture.
- R6. Wire `pack_card.py --pack-inplace` and single-source non-repeating card contracts across `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/03-裁决与交接.md` (including: concise `<= 20`-line JSON input schema quick-reference, aligning `line 12` `[W4]` to Step 6 matching `SKILL.md:102,105`, aligning `line 137` `final_answer <= 2048 B` & canonical `constraints_checked/constraints_total/constraints_failed/constraints_source` keys, and rewriting `line 142` from unqualified `严禁删减字数` to `核心证据与四维反证零删减、跨段零重复手抄`), and `skills/deep-analysis/references/04-Worker可靠性协议.md` (aligning receipt `<= 3 KB` / `final_answer <= 2 KB`, updating `line 15` to allow absent `snapshot_captured_at` on pre-receipt legacy archives per `03-巡检与Evo环境.md:72,82`); update `skills/post-review/references/03-巡检与Evo环境.md:82` with an explicit 2-variant `ev_m1_probe` clause resolving the line `72` vs. line `82` legacy-archive conflict.

#### Capability D — Regression Tests & Isolated Speed/Token Verification

- R7. Add targeted unit/integration tests in `tests/test_settle_day.py`, `tests/test_pack_card.py` (including frozen 7-table SQL equivalence, consumer round-trip with simulated sealing, mojibake guard, and PowerShell UTF-8 stdin tests), and `[sports-math] tests/test_contextual_bayesian.py` (covering both `sync_day_ledgers` and `bootstrap_from_repo`), run OKF strict validation + Graphify incremental sync, and verify measurable Stage 2 wall-clock (`>= 35%` reduction) and output-token (`>= 45%` reduction, logging visible vs. reasoning tokens separately) gains on a fully isolated scratch-workspace replay benchmark (`data/` AND `.evoontology/` cloned to scratch) with zero regression.

### Success Criteria

- SC1. Stage 2 generated `cards/{matchId}.yaml` drops from `32,195–32,794` UTF-8 bytes to `<= 18,432` bytes (`~45–55%` reduction) with zero loss of post-review evidence or downstream consumer fields.
- SC2. Stage 2 per-match total output tokens drop by `>= 45%` vs. clean replay baseline (`68.8k–83.6k` -> `<= 38k` output tokens/match, tracking visible vs. reasoning tokens separately) and Stage 2 per-match wall-clock time drops by `>= 35%` vs. clean replay baseline (`666s–782s` -> `<= 430s`/match) under strict EvoOntology-only data access.
- SC3. All four E2E defects resolve cleanly on unit + scratch-isolated verification: non-bold and Sporttery mixed Stage 3 parlays parse/settle cleanly without false-loss accounting, `wiki_scan.context_bucket` parity eliminates Stage 2 vs. M2 & bootstrap skew (`0` mismatched buckets), cold-start/zero-denom rates emit zero `None%`, and 0-miss days (`evaluated_count > 0`) collapse empty miss headings cleanly.

### Scope Boundaries

#### Outside This Product's Identity (Explicit Non-Goals)

- Modifying upstream `EvoOntology` (`evoontology 1.1.0`) package files or bypassing `evo-semantic` MCP to query `.db` directly via `sqlite3` (violates `KD1`).
- Altering pure-odds playbooks under `skills/deep-analysis/wiki/playbooks/` or `devig_oo_epc` / `conformal` / `bayesian` mathematical formulas in `[sports-math]` (violates `KD5`).
- Re-architecting M2 `post-review` (`3m 19s` is already lean and passed `quality_gate: PASSED` first try) or migrating the 95 historical rows in `data/bayesian_tracker.jsonl` (violates `KD3` and `KD5`).
- Building a CLI `--render-sql` helper script that only prints SQL to stdout (adds tool turns without cutting LLM `execute_ontology_query` argument tokens, per `KD4`).
- Adding unused `--dry-run` or `--validate <card_path>` YAML re-validation modes to `pack_card.py` (`settle_day.py --phase audit` already owns post-write YAML auditing, keeping `pack_card.py` one flat packing interface).
- Adding card YAML persistence or `.evoontology` constraint inspection inside `[sports-math]` (violates repo responsibility separation, per `KD2`).
- Combining `Q3+Q5` or `Q4+Q6` into fewer SQL calls (risks breaching EvoOntology's `100`-row truncation ceiling).

#### Deferred to Follow-Up Work

- Optional `--seal` CLI helper for Main Session post-`finish_ontology_task` card state flipping (current `edit_file` path is already fast and zero-shell; revisit only if Stage 2 sealing exceeds `15%` of total pipeline time on `N >= 10` slates).
- Parallelizing M1 serial setup beyond existing `ev_m1_probe` + next `configure_ontology_project` overlap (requires upstream `EvoOntology` multi-source task isolation, out of scope under `KD1`).

### Acceptance Examples

- AE1. **Non-Bold & Sporttery Mixed Parlay Settlement + Zero-Miss/Nullable-Rate Rendering (`R1`):**
  - **Given:** A `meta.md` `## 推荐` block containing `- 博高赔混投 2 串 1：主队A vs 客队B [+1]让胜（1.72） × 主队C vs 客队D 平局（3.14）｜联合 8.12%`, a qualification bullet `- 串关资格说明：本轮 1X2 高熵不足两场，稳健 0 组`, `3/3` primary hits (`evaluated_count=3, missed_count=0`), and `conformal_raw_total == 0` (`conformal_raw_rate is None`).
  - **When:** `settle_day.py` executes `--phase settle` and `--phase render`.
  - **Then:** `parse_meta_md` parses `1` parlay (ignoring the `"1X2"` qualification bullet), `_settle_parlays` settles the `[+1]让胜` leg deterministically (`parlays_count == 1`), rendered markdown contains `冷启动未就绪` (zero `None%` anywhere across `lines 1136–1138` and `1204–1205`), and emits the single zero-miss confirmation line instead of empty `❌ 未中` / `🔄 反事实分析` headers.
- AE2. **Stage 2 vs. M2 & Bootstrap Context Bucket Parity (`R2`):**
  - **Given:** A settled prematch card with `regime.league_tier: "国家队赛事"`, `regime.ah_tier_and_refund: "中盘(-0.5) ; no_refund"`, `decision.three_dimensions.margin: "主队 -0.5"`, and `wiki_scan.context_bucket: "national_team:mid"`.
  - **When:** Both `[sports-math] sync_day_ledgers` AND `BayesianTrackerEngine.bootstrap_from_repo` process the card.
  - **Then:** Every emitted `bayesian_tracker.jsonl` row for that match (`portfolio:1x2_primary`, `primary`, `residual`, `shadow`) stores `context_bucket == "national_team:mid"` and `ah_tier == "mid"`, while a legacy card omitting `wiki_scan.context_bucket` preserves existing `_enrich_ah_regime` (`even_shallow`) classification unchanged.
- AE3. **In-Place Deterministic Card Packing, Non-Echo Constraint Guard & Self-Correction (`R3`, `R4`):**
  - **Given:** A Worker writes a compact single-source JSON payload via native UTF-8 `write_file` to `data/{sales_date}/cards/{matchId}.yaml` with one missing `severity == "block"` constraint and a flat-string `shadow_candidates` list on `matched: 4`, then invokes `py -3.13 skills/deep-analysis/scripts/pack_card.py --pack-inplace data/{sales_date}/cards/{matchId}.yaml`.
  - **When:** `pack_card.py` runs.
  - **Then:** It exits `1`, leaves the raw JSON untouched without overwriting a corrupt card, and emits structured JSON listing both errors — reporting ONLY `observed=20, expected=21` and instructing the Worker to re-run missing `resolve_ontology_task` batches (NEVER echoing the missing constraint ID); after the Worker resolves and updates the payload and re-runs `--pack-inplace`, it exits `0`, atomically rewrites canonical `card_version: 3` YAML (`<= 18 KB`, `worker_receipt` line 1, `wiki_scan` within lines `1–100`) passing `settle_day._extract_card` (after simulated sealing of `state` + `task_completion`) and `[sports-math] iter_settled_prematch_cards`, and prints a `<= 3072 B` JSON pointer receipt containing canonical `final_answer` (`<= 2048 B`), `worker_receipt`, and `meta_index_row`.
- AE4. **Tightened EvoOntology SQL Equivalence (`R5`):**
  - **Given:** All 7 SQL blocks parsed directly from the updated `skills/deep-analysis/references/01-看数与物理基准.md`.
  - **When:** Executed in `tests/test_pack_card.py` against a synthetic 7-table in-memory SQLite fixture covering `prematch` and `live` phases, `0.0` / `-0.25` / `-0.5` / `+1.0` handicaps, `> 34`-move M4 compaction, empty-slot CIDs, and `+08:00` timestamp boundaries.
  - **Then:** Total fenced `Q1–Q7` SQL size is `<= 18,500` bytes (`>= 25%` smaller than `24,816 B`), total file size is `<= 24,800` bytes, and every query produces 100% identical column names and row values to the frozen pre-change golden outputs (including exact `最新距开球h` with zero `-8.0h` timezone drift).

---

## Planning Contract

### H1 External Prior-Art Comparison

| Reference / Prior Art | Scenario / Mechanism | What We Borrow | What We Do NOT Adopt and Tradeoff |
| :--- | :--- | :--- | :--- |
| Anthropic, *Building Effective Agents* (2024) | Separating deterministic workflow scaffolding from LLM reasoning; collapsing independent read turns into parallel tool batches | Batch independent `Q1–Q7` EvoOntology queries in 1 turn and push schema assembly, conservation checks, and receipt building to deterministic Python (`pack_card.py`) while reserving LLM budget for odds reasoning | Do NOT replace probabilistic multi-market reasoning with hard-coded rule trees (preserves `AGENTS.md §1.1` zero-business-code reasoning) |
| Anthropic, *Writing Effective Tools for Agents* (2025) | Flat, high-signal tool contracts with token-efficient responses and actionable self-correcting error messages | Design `pack_card.py` as one flat `--pack-inplace` interface returning `<= 3 KB` canonical pointer receipts and field-level `fix_hint` errors (without leaking missing constraint IDs) | Do NOT expose speculative multi-subcommand CRUD flags (`--dry-run`/`--validate`) or dump full 30 KB YAML back into LLM stdout |
| MCP Token-Efficiency Patterns (Single-Source Projection + Compact Query Templates) | Avoiding redundant multi-section prose serialization and redundant query tokens across tool calls | Collect each analytical fact once in compact JSON, auto-project consumer mirrors deterministically, and compact internal SQL CTE aliases while preserving output schemas | Do NOT bypass official `evo-semantic` MCP or invent custom SQLite side-channels (hard-locked by `KD1`) |

### Key Technical Decisions

- KTD1. **Strict Separator Parlay Parser, Sporttery Mixed-Leg Settlement & Nullable-Rate Renderer (`U1`):** In `skills/post-review/scripts/settle_day.py:370–385` and `399`, match bold or non-bold `## 推荐` bullets whose pre-colon label contains `"串"` and whose pre-`[｜|]` body contains Unicode `×` or whitespace-delimited `\s+[xX]\s+` (skipping `0\s*组` and `"1X2"` prose). In `_settle_parlays` (`lines 395–425`), strip optional `周XNNN` prefixes, parse Sporttery `[±N]让胜/让平/让负` legs cleanly, and exclude `manual_check_required` (`hit is None`) parlays from automatic `parlays_count` loss denominators (`lines 871–872`). Guard zero-miss collapsing at `lines 1167–1198` with `ds['evaluated_count'] > 0 and missed_count == 0`, and guard all nullable percentage rates at `lines 1136–1138` and `1204–1205` (`冷启动未就绪` for `conformal_raw_rate is None`, `—` for other zero-denom rates).
- KTD2. **Frozen `wiki_scan.context_bucket` Priority Across `sync.py` & `bootstrap_from_repo` + Numeric-Only AH Validation (`U2`):** Import `VALID_CONTEXT_BUCKETS` in `[sports-math] engines/sync.py` and pass explicit `"context_bucket": frozen_cb` into `portfolio:1x2_primary` and `_maybe_add` records whenever valid; also pass `context_bucket=(ms.get("wiki_scan") or {}).get("context_bucket")` in `[sports-math] engines/bayesian.py:889` (`bootstrap_from_repo`, zero effect on pre-2026-11-27 cards). In `skills/deep-analysis/references/03-裁决与交接.md:43`, require an explicit signed numeric handicap line (e.g., `(-0.25)`, `(-0.5)`, `(-1.0)`) while preserving `handicap-tier-taxonomy.md` Chinese tier labels.
- KTD3. **Zero-DB `stdlib + PyYAML` In-Place Card Packer, Single-Source Projection & Non-Echo Dynamic Constraint Guard (`U3`):** Create `skills/deep-analysis/scripts/pack_card.py` (`stdlib + PyYAML`, clear missing-PyYAML error matching `settle_day.py:34–37`, zero `sqlite3` imports, zero `.db` reads). Primary mode `--pack-inplace <card_path>` reads compact single-source JSON written by native UTF-8 `write_file` (plus `--stdin --write` for programmatic/test use), enforces a mojibake guard, validates Worker-supplied `constraints_checked` dynamically against `.evoontology/versions/{ontology_version}/constraints.json` (`severity == "block"`, emitting only count shortfall without verbatim IDs), validates all pre-seal gates (`odds_cutoff < kickoffTime`, `primary != secondary`, parenthesis-stripped Constantinou dual-market check, token-based 7-table `coverage_manifest`, `ten_steps=10`, `[W1–W3]/[W4]@step6/[W6]/[W7]` + `W5` `"假设"`, `matched >= 3` 4-key bandit, structured `shadow_candidates` whenever non-empty, numeric-line `context_bucket` parity mirroring `context.py:82–162`, 3-way boolean `venn_abers_overlap`, `F1`/`F2`, `final_answer <= 2048 B`, outer receipt `<= 3072 B`), projects single-source summaries into `comprehensive_assessment` and canonical `card_version: 3` YAML (`sort_keys=False`, `allow_unicode=True`, `width=4096`, `worker_receipt` line 1, `wiki_scan` within lines `1–100`), persists `data_ref.research.analysis_phase` & `known_answer_replay`, atomically replaces the target card, and prints the `<= 3072 B` canonical pointer receipt.
- KTD4. **Single-Turn EvoOntology `Q1–Q7` Batching, Internal-Alias SQL Tightening & Single-Source Authoring (`U4`):** Switch `SKILL.md:52` and `01-看数与物理基准.md:39` from sequential `Q1–Q7` to single-turn batched `Q1–Q7` (followed by parallel `devig_oo_epc_batch` + `query_graph` + `wiki/index.md`). Tighten `Q2–Q7` in `01-看数与物理基准.md` with precomputed `ko_jd`, `+08:00` symmetry on `最新距开球h`, and readable short ASCII internal CTE aliases (keeping exact Chinese final `SELECT` column names) to hit fenced `Q1–Q7 <= 18,500 B` and file `<= 24,800 B` (verified via frozen golden in-memory SQLite tests). Wire `pack_card.py --pack-inplace`, concise input schema quick-ref, `[W4]` step-6 alignment (`03:12`), `final_answer <= 2048 B` / receipt `<= 3072 B` & canonical `constraints_total/constraints_failed/constraints_source` keys (`03:137`), non-duplication prose rule (`03:142`), and legacy `snapshot_captured_at` exemption (`04:15`) across `SKILL.md`, `03`, and `04`.
- KTD5. **Explicit 2-Variant `ev_m1_probe` Legacy Clause & Fully Isolated Scratch-Workspace Benchmark (`U5`):** Document standard vs. legacy-archive `ev_m1_probe` clauses in `skills/post-review/references/03-巡检与Evo环境.md:82`, run dual-repo unit suites + OKF strict check + Graphify incremental sync, and run the `G8` 3-match speed/token benchmark inside a scratch sandbox cloning BOTH `data/` AND `.evoontology/{active.json,versions/ontology_v10/}` (zero mutation to live `.evoontology/trajectories/` or repo `data/`), verifying `sync_day_ledgers` via fresh `[sports-math] server.py` stdio subprocess (or user MCP reload) and evaluating strictly deterministic process/speed/token/bug-fix gates while logging replay hits as accuracy telemetry.

### High-Level Technical Design

```mermaid
flowchart TB
  M1["M1 Main Session (EvoOntology Bind + ev_m1_probe)"] --> W1["Stage 2 Worker (EvoOntology MCP Only: browse + 3x resolve + 1-Turn Batched Q1..Q7)"]
  W1 --> MATH["Parallel Turn: devig_oo_epc_batch + conformal + optional bandit + query_graph + wiki/index.md"]
  MATH --> WF["Native UTF-8 write_file: Compact Single-Source JSON -> cards/{matchId}.yaml"]
  WF --> PACK["pack_card.py --pack-inplace (stdlib + PyYAML, Zero .db Reads)"]
  PACK -->|"Validation Fail (exit 1)"| ERR["Structured Actionable Error JSON (field, code, fix_hint; No Echoed Constraint IDs)"]
  ERR -->|"1-Turn Self-Fix"| WF
  PACK -->|"Validation Pass (exit 0)"| CARD["Atomic Rewrite cards/{matchId}.yaml (card_version: 3, <= 18 KB, wiki_scan <= L100)"]
  PACK -->|"Stdout <= 3 KB"| RCPT["Canonical Pointer Receipt (worker_receipt + final_answer <= 2 KB + meta_index_row)"]
  RCPT --> SEAL["Main Session: finish_ontology_task + Flip state=completed & verified_by + meta.md Index"]
  CARD --> REC["Stage 3 recommendation (7-Col Table + Parlays)"]
  CARD --> M2["M2 post-review (settle_day.py + sports-math sync_day_ledgers)"]
  REC --> M2
```

### Downstream Consumer Field Contract

`pack_card.py` emits canonical `card_version: 3` YAML preserving 100% of keys and top-100-line ordering read across all four downstream consumers:

| Consumer | File Reference | Required Card Keys & Invariants Verified by `pack_card.py` |
| :--- | :--- | :--- |
| `settle_day.py` | `skills/post-review/scripts/settle_day.py:492–637` | `worker_receipt.{state,matchId,ontology_version,last_tool}` (`task_completion.verified_by == "finish_ontology_task"` on sealed cards), `announce.comprehensive_assessment.{picks.{1x2_primary,1x2_secondary,ah,ou},oo_epc_probabilities,confidence,conformal_tier,conformal_set_size,venn_abers_overlap}`, `announce.memory_summary.{identity,data_ref.{ontology_version,odds_cutoff,seven_tables_zero_truncation,constraints_failed,resolve_truncated,task_completion,research.analysis_phase},decision,wiki_scan,wiki_hits,ten_steps,falsifiers}` |
| `[sports-math] common.py` | `[sports-math] engines/common.py:353–401` | `known_answer_replay`, `announce.comprehensive_assessment.oo_epc_probabilities`, `announce.memory_summary.{identity.kickoffTime,data_ref.{odds_cutoff,research.analysis_phase},decision.probabilities}` |
| `[sports-math] sync.py` & `bayesian.py` | `[sports-math] engines/sync.py:121–215`, `engines/bayesian.py:888–893` | `announce.memory_summary.{regime.{league_tier,ah_tier_and_refund},decision.{primary,three_dimensions.margin,conformal.{prediction_set,alpha_t}},wiki_scan.{context_bucket,shadow_candidates},wiki_hits[]}` |
| `recommendation` | `skills/recommendation/SKILL.md:20,73,82–83` | `worker_receipt` on line 1, `comprehensive_assessment` + `wiki_scan` within lines `1–100`, plus full `memory_summary.{card_version,identity,regime,market_vector,wiki_scan,wiki_hits,data_ref,decision,ten_steps,mechanism,falsifiers,premortem}` |

### Sequencing and Dependencies

- `U1` (`settle_day.py` Bug 1 & Bug 3) and `U2` (`[sports-math] engines/sync.py` + `engines/bayesian.py` + `03-裁决与交接.md:43` Bug 2) are independent and execute first to stabilize downstream consumers.
- `U3` (`pack_card.py` + `tests/test_pack_card.py`) depends on `U1` and `U2` and verifies direct round-trip compatibility against both `settle_day._extract_card` (after simulated sealing) and `[sports-math] sync_day_ledgers` / `bootstrap_from_repo`.
- `U4` (`01-看数与物理基准.md` batching + SQL tightening and `SKILL.md` / `03` / `04` wiring) depends on `U3`'s finalized `--pack-inplace` JSON schema and receipt contract.
- `U5` (`03-巡检与Evo环境.md` L82 legacy probe fix + full dual-repo suites + OKF + Graphify + scratch-isolated 3-match replay benchmark) runs last after `U1`–`U4` pass unit suites.

---

## Implementation Units

### U1. Fix Parlay Parsing/Settlement and Zero-Miss / Nullable-Rate Rendering in `settle_day.py`

- **Goal:** Ensure `settle_day.py` parses bold and non-bold Stage 3 parlays (including Sporttery `[±N]让胜/让平/让负` mixed legs and `周XNNN` prefixes) without false-loss accounting, eliminates all `None%` outputs, and collapses empty zero-miss headers cleanly.
- **Requirements:** `R1`, `R7`.
- **Dependencies:** None.
- **Files:**
  - `skills/post-review/scripts/settle_day.py` (lines `370–430`, `868–876`, `1134–1142`, `1165–1210`)
  - `tests/test_settle_day.py`
- **Approach:**
  - In `parse_meta_md` (`lines 370–385`), match any bullet starting with `"- "` whose pre-colon label (stripping optional `**`) contains `"串"` AND whose pre-`[｜|]` body contains Unicode `×` OR whitespace-delimited `\s+[xX]\s+`, while skipping `0\s*组` / `` `0 组` `` and qualification prose containing `"1X2"`.
  - In `_settle_parlays` (`lines 395–425`), split legs using `r"\s*×\s*|\s+[xX]\s+"`, strip optional leading match codes (`周[一二三四五六日]\d{3}`), and add deterministic settlement for Sporttery handicap legs (`[+N]`/`[-N]` + `让胜`/`让平`/`让负` evaluated against `(home_goals + N) - away_goals`). At `lines 871–872`, exclude `parse_status == "manual_check_required"` (`hit is None`) parlays from automatic `parlays_count` loss denominators (report count of manual-check parlays separately).
  - In `render` (`lines 1167–1198`), when `ds['evaluated_count'] > 0 and missed_count == 0`, emit one clean line (`✅ **零失手复核**：今日已评估场次胜平负首选全中（0 场首选未中，免深度抓包与反事实对账）。`) instead of empty `❌ 未中` / `🔄 反事实分析` headers; when `evaluated_count == 0`, omit miss headers cleanly without claiming a sweep; when `missed_count > 0`, preserve existing output byte-for-byte.
  - Guard all nullable percentage interpolations across `lines 1136–1138` and `1204–1205`: format `conformal_raw_rate is None` as `"冷启动未就绪"` and any other `None` rate (`ah_rate`, `1x2_primary_rate`, `1x2_dual_rate`, `parlays_total.rate`) as `"—"` (zero literal `None%`).
- **Test Scenarios:**
  - Parse non-bold Sporttery mixed parlay `- 博高赔混投 2 串 1：主队A vs 客队B [+1]让胜（1.72） × 主队C vs 客队D 平局（3.14）｜联合 8.12%`, bold `- **稳健 2 串 1**：周日001 主队A vs 客队B 胜 × ...`, while ignoring `- 串关资格说明：本轮 1X2 高熵，稳健 0 组`; assert `manual_check_required` legs do not increment automatic loss denominator.
  - Render a synthetic 3-hit/0-miss cold-start day (`conformal_raw_rate=None`, all-push `ah_rate=None`) AND a 0-evaluated-match day; assert zero `"None%"`, presence of `"冷启动未就绪"` and `"—"`, zero false sweep on `0` evaluated matches, and presence of `"零失手复核"` only when `evaluated_count > 0 and missed_count == 0`.
  - Confirm golden `2026-11-26` (3-miss) render and `audit` tests remain unchanged.
- **Verification:** `py -3.13 -m unittest discover -s tests` passes with all `16` baseline tests plus new `U1` tests.

### U2. Unify Stage 2 vs. M2 & Bootstrap Context Bucket Parity (`-0.5` Half-Ball)

- **Goal:** Guarantee that both `sync_day_ledgers` and `bootstrap_from_repo` record Bayesian observations into the exact canonical context bucket frozen at Stage 2, and require an explicit signed numeric handicap line in `regime.ah_tier_and_refund` without clashing with Step 1's Chinese tier taxonomy.
- **Requirements:** `R2`, `R7`.
- **Dependencies:** None.
- **Files:**
  - `[sports-math] engines/sync.py` (lines `10–25`, `126–215`)
  - `[sports-math] engines/bayesian.py` (lines `885–900`)
  - `[sports-math] tests/test_contextual_bayesian.py`
  - `skills/deep-analysis/references/03-裁决与交接.md` (line `43`)
- **Approach:**
  - In `[sports-math] engines/sync.py`, import `VALID_CONTEXT_BUCKETS` from `.context`. Read `raw_cb = clean_str((ms.get("wiki_scan") or {}).get("context_bucket")).lower()` and set `frozen_cb = raw_cb if raw_cb in VALID_CONTEXT_BUCKETS else None`. When `frozen_cb` is present, pass `"context_bucket": frozen_cb` into both `portfolio:1x2_primary` (`line 158`) and `_maybe_add` (`line 193`) records.
  - In `[sports-math] engines/bayesian.py:888–893` (`bootstrap_from_repo`), pass `context_bucket=(ms.get("wiki_scan") or {}).get("context_bucket")` into `resolve_context_parts(...)` (leaving pre-2026-11-27 cards without `wiki_scan.context_bucket` unchanged).
  - In `skills/deep-analysis/references/03-裁决与交接.md:43`, mandate an explicit signed numeric handicap line in parentheses (e.g., `"中盘(-0.5) ; no_refund"` / `"深盘(-1.0) ; full_refund"` / `"浅盘(-0.25) ; half_refund"`) matching `handicap-tier-taxonomy.md` Chinese tier names while noting that `sports-math` bucket resolution uses the numeric line (`0/0.25/0.5 -> even_shallow`, `0.75/1.0 -> mid`, `>1.0 -> deep`).
- **Test Scenarios:**
  - Unit test in `[sports-math] tests/test_contextual_bayesian.py` feeding a settled card with `regime.league_tier="国家队赛事"`, `regime.ah_tier_and_refund="中盘(-0.5) ; no_refund"`, `margin="主队 -0.5"`, and `wiki_scan.context_bucket="national_team:mid"` into BOTH `sync_day_ledgers` AND `bootstrap_from_repo`, asserting all emitted rows record `context_bucket == "national_team:mid"`.
  - Unit tests verifying legacy cards omitting `wiki_scan.context_bucket` fall back identically to `_enrich_ah_regime` (`even_shallow`) and invalid `context_bucket` values fall back safely without crashing.
- **Verification:** `py -3.13 -m unittest discover -s <sports-math>/tests` passes (`42` baseline + new `U2` tests).

### U3. Build Deterministic Stage 2 Card Packer & Validator (`pack_card.py`)

- **Goal:** Offload Stage 2 boilerplate assembly, single-source prose projection, pre-seal validation, and `<= 3 KB` pointer receipt generation into one flat, zero-DB `stdlib + PyYAML` script operating cleanly on native UTF-8 `write_file` payloads.
- **Requirements:** `R3`, `R4`, `R7`.
- **Dependencies:** `U1`, `U2`.
- **Files:**
  - `skills/deep-analysis/scripts/pack_card.py` (new production script; owner: `deep-analysis` skill; readers: Stage 2 Workers & `tests/test_pack_card.py`)
  - `tests/test_pack_card.py` (new test suite)
- **Approach:**
  - **Flat CLI surface:** `--pack-inplace <card_path> [--repo-root <path>]` (primary Stage 2 workflow: reads compact JSON written by native UTF-8 `write_file` to `data/{sales_date}/cards/{matchId}.yaml`, validates, atomically rewrites canonical `card_version: 3` YAML in place, prints `<= 3 KB` pointer receipt) plus `--stdin --write [--output <path>] [--repo-root <path>]` (for programmatic/test invocation with UTF-8 stdin reconfiguration). Emit an actionable `PyYAML` import error matching `settle_day.py:34–37` if absent. Strictly zero `sqlite3` imports and zero `.db` reads (`KD1`).
  - **Explicit compact input JSON schema:**
    - `meta`: `{sales_date, code, matchId, league, homeTeam, awayTeam, kickoffTime, analysisTime, analysis_phase, known_answer_replay, evo_task_id, ontology_version, db_path, db_sha256, odds_cutoff, odds_companies_time, injury_source}` (`known_answer_replay` optional default `false`; `analysis_phase` persisted to `data_ref.research.analysis_phase`, `known_answer_replay: true` persisted top-level).
    - `regime`: `{league_tier, ah_tier_and_refund, ou_tier}`.
    - `market_vector`: `{ah_line_water, euro_1x2, ou_line_water, tier_divergence, tension_scalars:{delta_p_pin,revert_ratio,ah_euro_gap}}`.
    - `wiki_scan` & `wiki_hits`: canonical objects/lists.
    - `data_ref`: `{seven_tables_zero_truncation, constraints_checked, constraints_failed, constraints_source, resolve_truncated, truncated_events, events_count, semantic_calls_count, resolved_count, euro_coverage, coverage, devig, coverage_manifest}` (`constraints_source` explicitly supplied by Worker, never auto-defaulted).
    - `picks`: `{1x2_primary, 1x2_secondary, ah, ou, confidence}` (machine-parseable `ah`/`ou` tokens separate from `decision.three_dimensions` rationale) + `col6_decode` (60–90 CJK-char single-line Stage 3 decode, zero `\n`, zero backtick keys).
    - `decision`: `{context:{injury_verification,motivation}, three_dimensions:{winner,margin,total_goals}, probabilities:{home,draw,away,source}, conformal:{status,alpha_t,n_cal,prediction_set,set_size,tier,q_hat_lac,mondrian_draw_alert,venn_abers_status,venn_abers_p_range,venn_abers_overlap}}` (nullable fields allowed on `insufficient_calibration`).
    - `synthesis` (optional override or single-source bullets): `{key_points, doubts, contradictions, risks}` (concise `<= 3–4` bullets each, projected cleanly into `comprehensive_assessment` without repeating `ten_steps`/`contract_card`).
    - `ten_steps`: 9 reasoning steps (`1..3, 5..10`; Step 4 `"不做泊松"` auto-injected cleanly if omitted) with concise single-source `answer` + compact numeric/event `evidence`.
    - `mechanism`: `{graph_genes, contract_card:{selection_and_exclusion,key_decision,bookmaker_hypothesis,competing_explanation,net_payout_logic,evo_block,derivation_chain}}`.
    - `falsifiers`: `[F1, F2]`, `premortem`: `{failed_because}`.
  - **Deterministic pre-seal validation gates (exit `1`, zero YAML overwrite, structured JSON `errors: [{field, code, message, fix_hint}]`):**
    1. Mojibake guard rejecting ASCII `??` runs or missing CJK characters in Chinese analytical fields (`fix_hint` advises native UTF-8 `write_file` + `--pack-inplace` or PowerShell UTF-8 encoding).
    2. Identity & time checks: valid `odds_cutoff` ISO-8601 with TZ; `odds_cutoff < kickoffTime` when `analysis_phase == "prematch"`.
    3. Decision & math checks: `primary != secondary`, valid 1X2 enum, normalized positive probabilities (`0.98 <= sum <= 1.02`), and parenthesis-stripped Constantinou dual-market check (handling `+X`/受让不败 and Sporttery `[±N]让胜/让负`).
    4. Four Conservation Laws pre-checks: `seven_tables_zero_truncation == True`, `resolve_truncated == False`, `truncated_events == []`, `constraints_failed == []`, `constraints_source == "resolve"`, dynamic set validation of `constraints_checked` against `.evoontology/versions/{ontology_version}/constraints.json` (`severity == "block"`, returning ONLY `observed_count` vs `expected_count` and prompting to re-run missing `resolve_ontology_task` batches — NEVER echoing verbatim missing constraint IDs), and token-based 7 canonical table coverage in `coverage_manifest` (`球队基本情况`, `欧指`, `欧指变盘`, `亚盘`, `亚盘变盘`, `大小球`, `大小球变盘`) with zero `truncated=true`.
    5. `ten_steps` & `W1–W7` checks: exact 10 steps (`1..10`), non-empty `answer`/`evidence`, zero `"..."` placeholders, Step 4 `"不做泊松"`, `[W1]`/`[W2]`/`[W3]`/`[W6]`/`[W7]` on required steps, `[W4]` on Step 6, and `W5` `"假设"` inside `bookmaker_hypothesis`.
    6. Bandit, shadow & context-bucket checks: `matched >= 3` (or `>= 3` playbook hits) => all 4 bandit keys (`exploration_mode`, valid 12-bucket `context_bucket`, non-empty `residual_selected`, `shadow_candidates` list); ANY non-empty `shadow_candidates` (even when `matched <= 2`, e.g., `H1–H6` drafts) validated as `[{page, direction}]` dicts with valid 1X2 directions; `regime.ah_tier_and_refund` parsed via latest-clause numeric handicap logic mirroring `[sports-math] engines/context.py:82–162` to assert numeric presence and parity with `wiki_scan.context_bucket` without rejecting `handicap-tier-taxonomy.md` Chinese tier labels.
    7. Venn-Abers check: when `venn_abers_status == "ok"`, enforce boolean `venn_abers_overlap` mirrored identically into `decision.conformal`, `comprehensive_assessment`, and `final_answer.verdict`.
    8. `F1`/`F2` falsifiers, `premortem.failed_because`, `col6_decode` single-line no-backtick check, and hard byte caps (`final_answer <= 2048 B`, outer pointer receipt `<= 3072 B`; `card_bytes > 18,432 B` emits non-blocking `advisory_warnings`).
  - **Canonical YAML & Receipt Emission:** Emit `sort_keys=False`, `allow_unicode=True`, `width=4096` YAML keeping `worker_receipt` on line 1 (`state: "ready_to_seal"`), `task_completion: {status: "ready_to_seal", verified_by: "pending_finish_ontology_task"}`, `comprehensive_assessment` + `wiki_scan` within lines `1–100`, and single-line `coverage_manifest` entries. Print ONE `<= 3072 B` JSON pointer receipt (`status`, `card_path`, `card_bytes`, `advisory_warnings`, `worker_receipt`, canonical `final_answer <= 2048 B`, `meta_index_row`, `seven_col_base`).
- **Test Scenarios:**
  - Happy-path `--pack-inplace` packing of a compact single-source JSON payload produces `<= 16 KB` `card_version: 3` YAML (`worker_receipt` on line 1, `wiki_scan` within lines `1–100`), `<= 3072 B` pointer receipt, `<= 2048 B` `final_answer` with canonical `constraints_total/constraints_failed/constraints_source` keys, and passes BOTH `settle_day._extract_card` (after simulated sealing flipping `worker_receipt.state="completed"` AND `data_ref.task_completion={"status":"completed","verified_by":"finish_ontology_task"}`) AND `[sports-math] iter_settled_prematch_cards` / `sync_day_ledgers` / `bootstrap_from_repo` cleanly (including verifying `analysis_phase="live"` and `known_answer_replay=true` are persisted and excluded by `common.py`).
  - Negative tests verifying structured `errors[]` (zero YAML overwrite) for: missing 1 of 21 `ontology_v10` block constraints (asserting verbatim missing ID is NOT echoed in `message`/`fix_hint`!), ASCII `??` mojibake, `primary == secondary`, Constantinou split (with parenthetical AH notes & Sporttery `[-1]让负`), missing `[W5]` `"假设"`, `"..."` placeholder, `matched >= 3` missing bandit key or flat-string `shadow_candidates`, `matched == 1` with malformed `shadow_candidates`, `regime.ah_tier_and_refund` missing numeric line or numeric-bucket mismatch (while allowing `中盘(-0.5)` / `深盘(-1.0)`), `venn_abers_status == "ok"` with null overlap, `prematch` `odds_cutoff >= kickoffTime`, and `final_answer > 2048 B`.
  - Windows PowerShell UTF-8 `--stdin --write` subprocess integration test proving zero mojibake, plus AST test asserting `pack_card.py` has zero `sqlite3` imports or `.db` opens.
- **Verification:** `py -3.13 -m unittest discover -s tests` passes with full `test_pack_card.py` coverage.

### U4. Batch `Q1–Q7`, Tighten SQL Templates, and Wire `pack_card.py` Single-Source Contracts

- **Goal:** Eliminate up to 6 sequential EvoOntology query turns via single-turn `Q1–Q7` batching, cut `Q1–Q7` SQL tokens by `>= 25%` with zero semantic drift, and wire `--pack-inplace` + single-source card conciseness across Stage 2 manuals.
- **Requirements:** `R4`, `R5`, `R6`, `R7`.
- **Dependencies:** `U3`.
- **Files:**
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `skills/deep-analysis/SKILL.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
  - `skills/deep-analysis/references/04-Worker可靠性协议.md`
  - `tests/test_pack_card.py` (add frozen golden 7-table SQL equivalence test class for `01-看数与物理基准.md`)
- **Approach:**
  - Switch `SKILL.md:52` and `01-看数与物理基准.md:39` from sequential `Q1–Q7` (`顺序执行`) to **single-turn batched `Q1–Q7`** (invoking all 7 independent read-only `execute_ontology_query` calls in one parallel turn, followed by one concurrent turn for `devig_oo_epc_batch` + `query_graph` + `wiki/index.md` read once `Q1–Q7` return; retry individual `event_id`s only if truncated).
  - Tighten `Q2–Q7` in `skills/deep-analysis/references/01-看数与物理基准.md` using precomputed `ko_jd`, explicit `+08:00` symmetry on `最新距开球h` in `Q3`/`Q4` (`ROUND((k.ko_jd - julianday(l.lt||'+08:00'))*24, 1)`), and clean readable short ASCII internal CTE column aliases (preserving 100% identical Chinese output column names in final `SELECT`). Target: fenced `Q1–Q7` SQL `<= 18,500 B` (down from `24,816 B`, `>= 25%` cut) and total file `<= 24,800 B` (down from `30,989 B`).
  - Add a frozen golden SQL equivalence test in `tests/test_pack_card.py` that parses `Q1–Q7` from `01-看数与物理基准.md`, executes them on a synthetic 7-table in-memory SQLite fixture (`prematch` + `live`, `0.0`/`-0.25`/`-0.5`/`+1.0`, `> 34`-move M4 compaction, empty CIDs, `+08:00` offsets), and asserts exact column names and exact row parity against pinned pre-change baseline expectations.
  - Update `SKILL.md` (`lines 8, 18, 52, 113–116`), `03-裁决与交接.md` (`lines 12, 137–142`), and `04-Worker可靠性协议.md` (`lines 9, 15, 16, 25–26`):
    1. Make native UTF-8 `write_file` (compact single-source JSON to `cards/{matchId}.yaml`) + `py -3.13 skills/deep-analysis/scripts/pack_card.py --pack-inplace data/{销售日}/cards/{matchId}.yaml` the canonical Stage 2 card-write & pointer-receipt path, adding a concise `<= 20`-line JSON input schema quick-reference in `03-裁决与交接.md`;
    2. Align `03-裁决与交接.md:12` `[W4]` to Step 6 (`第6步`), rewrite `03-裁决与交接.md:142` from unqualified `严禁删减字数` to `核心证据与四维反证零删减、跨段零重复手抄` (with explicit single-source conciseness budgets so cards land at `10–16 KB <= 18 KB`), and unify `final_answer <= 2048 B` / outer receipt `<= 3072 B` & canonical `constraints_checked/constraints_total/constraints_failed/constraints_source` keys across `03:137`, `04:9,25`, and `SKILL.md:116`;
    3. Add a 1-clause exemption at `04-Worker可靠性协议.md:15` noting that `snapshot_captured_at` may be absent on pre-receipt legacy archives per `03-巡检与Evo环境.md:72,82` (disqualifying blind-test claims without triggering `input_error`).
- **Test Scenarios:**
  - Automated size & frozen 7-table SQL equivalence tests passing on `01-看数与物理基准.md`.
  - OKF strict validation (`skills/deep-analysis/wiki/`) confirming zero schema/pointer breakage.
  - `H2` audit confirming zero team names, zero 7-digit match IDs, and zero magic 1X2 vetoes introduced under `skills/`.
- **Verification:** `py -3.13 -m unittest discover -s tests` passes; `01-看数与物理基准.md <= 24,800 B`; fenced `Q1–Q7` SQL `<= 18,500 B`.

### U5. Fix Legacy `ev_m1_probe` Clause, Sync Graphify, and Run Scratch-Isolated E2E Speed/Token Benchmark

- **Goal:** Resolve the M1 legacy-archive probe contradiction, sync Graphify, and empirically prove wall-clock, token, and bug-fix wins inside a 100% isolated scratch workspace (protecting live `data/` AND live `.evoontology/`).
- **Requirements:** `R6`, `R7`.
- **Dependencies:** `U1`, `U2`, `U3`, `U4`.
- **Files:**
  - `skills/post-review/references/03-巡检与Evo环境.md` (line `82`)
- **Approach:**
  - Update `skills/post-review/references/03-巡检与Evo环境.md:82` to specify two explicit `ev_m1_probe` clauses: (a) standard live/receipt-present probe retaining `AND julianday('{snapshot_captured_at}') IS NOT NULL AND julianday('{snapshot_captured_at}') <= julianday('{evidence_cutoff_at}')`, and (b) legacy-archive replay probe when `snapshot_captured_at` is absent on pre-receipt archives (omitting the `snapshot_captured_at` filter so operators never violate line `72`, while keeping identity, `evidence_cutoff_at`, `开球时间`, and `analysis_phase` checks intact).
  - Run full unit suites in both `supodds` and `[sports-math]`, verify `settle_day.py --sales-date 2026-11-26 --phase audit`, run OKF `validate.py --strict`, and execute `graphify extract .` incremental sync.
  - Execute the `G8` isolated 3-match replay benchmark (`2026-11-15`: `006`, `008`, `010`) inside a scratch sandbox outside the repo that clones BOTH `data/2026-11-15/{2981563,2981565,2981468}.db` (plus a properly fenced scratch `meta.md` containing `<!-- SCRAPER:SCHEDULE:START/END -->`) AND `.evoontology/{active.json,versions/ontology_v10/}` — pointing ALL `evo-semantic` MCP calls and `pack_card.py --repo-root` strictly at that scratch directory (zero mutation to live `.evoontology/trajectories/` or `.evoontology/project.json`). Verify updated `sync_day_ledgers` via a fresh `[sports-math] server.py` stdio subprocess (or explicit user MCP reload) against scratch-only ledgers with `known_answer_replay: false` strictly inside scratch; verify parallel Stage 2 Workers executing `pack_card.py --pack-inplace` smoothly; record visible vs. reasoning output tokens, wall time, card bytes, `settle_day.py` audit/settle/render outputs, and observed replay accuracy telemetry.
- **Test Scenarios:**
  - Confirm `03-巡检与Evo环境.md` L72/L82 and `04-Worker可靠性协议.md` L15 are mutually consistent.
  - Confirm live `.evoontology/trajectories/` file count and repo `git status` remain 100% untouched by `G8`.
- **Verification:** All gates `G1`–`G8` pass with exact observed metrics printed.

---

## Verification Contract

Every gate below was executed against the unchanged baseline and verified to fail (or paired as a no-growth regression guard) before implementation:

| Gate | Unit | Exact Verification Command / Predicate | Measured Pre-Change Baseline (Failing) | Post-Change Pass Criterion |
| :--- | :--- | :--- | :--- | :--- |
| G1 | `U1` | `py -3.13 -m unittest discover -s tests` covering non-bold + Sporttery `[±N]` parlays, `"1X2"` skip, `manual_check_required` exclusion, nullable rates, and 0-miss / 0-evaluated rendering | `16` baseline tests; `settle_day.py:370` requires `"- **"`, `L399` breaks on `"1X2"` & `[+1]让胜`, `L871` books `hit=None` as loss, `L1204/1205/1138` allow `None%`, `L1167/1193` emit empty miss headers | All baseline + new `U1` tests pass (`>= 20` tests); non-bold & Sporttery parlays parse cleanly, `hit=None` excluded from losses, zero `None%`, 0-miss/0-evaluated guarded |
| G2 | `U2` | `(Select-String -Path "<sports-math>/engines/sync.py" -Pattern "context_bucket").Count` + check `[sports-math] engines/bayesian.py:889` + `py -3.13 -m unittest discover -s "<sports-math>/tests"` + inspect `03-裁决与交接.md:43` | `sync_context_bucket=0`; `bayesian.py:889` omits `context_bucket`; `42` baseline tests; `03-裁决与交接.md:43` omits mandatory numeric handicap lines | `sync_context_bucket >= 2`; `bayesian.py:889` passes `context_bucket`; `sports-math` tests pass (`>= 46` tests) verifying `national_team:mid` parity in both `sync` & `bootstrap`; `03:43` mandates signed numeric lines |
| G3 | `U3` | `Test-Path "skills/deep-analysis/scripts/pack_card.py"` + `py -3.13 -m unittest discover -s tests -p "test_pack_card.py"` + AST check for zero `sqlite3`/`.db` access | `pack_card_exists=False` | `pack_card.py` exists, zero `sqlite3`/`.db` access, zero unused `--dry-run`/`--validate` flags, passes all positive, negative, non-echo constraint, mojibake, top-100-line YAML order, simulated-seal `settle_day` + `sports-math` round-trip, and PowerShell UTF-8 tests |
| G4 | `U4` | Measure `(Get-Item "skills/deep-analysis/references/01-看数与物理基准.md").Length` + fenced `Q1–Q7` SQL bytes + frozen golden 7-table SQLite equivalence test | `01-看数与物理基准.md = 30,989 B`; fenced `Q1–Q7` SQL = `24,816 B`; `0` automated SQL equivalence tests; `SKILL.md:52` & `01:39` specify `顺序执行` | File `<= 24,800 B`, fenced `Q1–Q7` SQL `<= 18,500 B` (`>= 25%` cut), single-turn `Q1–Q7` batching specified, and 7/7 frozen golden SQL equivalence tests pass (including exact `+08:00` `最新距开球h`) |
| G5 | `U4` | `(Select-String -Path "skills/deep-analysis/SKILL.md","skills/deep-analysis/references/03-裁决与交接.md","skills/deep-analysis/references/04-Worker可靠性协议.md" -Pattern "pack_card\.py").Count` + inspect `03:12,137,142` & `04:15` | `doc_pack_refs=0`; `old_cov_keys=1` (`constraints_checked/total/failed/source`); `03:142` says `严禁删减字数`; `04:15` lacks legacy `snapshot_captured_at` exemption | `doc_pack_refs >= 3`; `old_cov_keys == 0`; canonical `constraints_total/constraints_failed/constraints_source` & `final_answer <= 2 KB` / receipt `<= 3 KB` aligned; `03:12,142` and `04:15` updated cleanly |
| G6 | `U5` | Inspect `skills/post-review/references/03-巡检与Evo环境.md:82` for explicit standard vs. legacy-archive `ev_m1_probe` clause | `L82` unconditionally asserts `AND julianday('{snapshot_captured_at}') IS NOT NULL`, conflicting with `L72` | Standard and legacy-archive probe clauses documented cleanly with zero contradiction to `L72` or `04:15` |
| G7 | `U1–U5` | `py -3.13 -m unittest discover -s tests` + `sports-math` unittest + `settle_day.py --sales-date 2026-11-26 --phase audit` + OKF strict check + `graphify extract .` | Regression guard baseline: `16` `supodds` tests, `42` `sports-math` tests, `2026-11-26` audit `< 5500 B` & `conservation_all_ok=True` | Zero regressions across both suites, `2026-11-26` audit `< 5500 B` & `scores_masked=True` & `conservation_all_ok=True`, OKF `0` errors, Graphify synced |
| G8 | `U5` | Scratch-isolated 3-match replay benchmark (`2026-11-15` with BOTH scratch `data/` AND scratch `.evoontology/` clone + fresh `[sports-math] server.py` stdio subprocess) logging visible vs. reasoning tokens separately | Baseline: `32,195–32,794 B`/card, `68.8k–83.6k` output tokens/match, `666s–782s`/match; parlay `0/0`, `-0.5` bucket skew, `None%`, empty miss headings | Deterministic pass: cards `<= 18,432 B`, total output tokens `<= 38k`/match (`>= 45%` cut, visible vs. reasoning logged), wall time `<= 430s`/match (`>= 35%` cut), `conservation_all_ok == True`, `0` bucket skew, `0` `None%`/empty-miss defects, EvoOntology-only queries verified, live `.evoontology/trajectories/` untouched; replay 1X2/parlay hits logged as accuracy telemetry |

---

## Definition of Done

### Global Criteria

- All 5 implementation units (`U1`–`U5`) are complete and verified against gates `G1`–`G8` with exact observed outputs printed.
- Zero `.db` direct reads or upstream `EvoOntology` modifications exist anywhere in the diff (`KD1`), and live `.evoontology/trajectories/` & `data/` remain untouched by benchmarks.
- Zero team names, 7-digit match IDs, or magic-threshold 1X2 vetoes exist in modified `skills/` rules (`H2`).
- Zero temporary scripts, abandoned prototype files, or stray scratch/test artifacts exist in either repository's `git status` (`AGENTS.md §2.2 #3`).
- Zero unauthorized `git commit` or `git push` commands are executed (`AGENTS.md §2.2 #5`).

### Per-Unit Completion

- U1. `settle_day.py` parses bold/non-bold & Sporttery mixed parlays cleanly, excludes unparsed legs from automatic losses, eliminates all `None%` outputs, guards zero-miss/zero-evaluated rendering, and passes `G1`.
- U2. `[sports-math] engines/sync.py` and `engines/bayesian.py` (`bootstrap_from_repo`) honor valid canonical `wiki_scan.context_bucket`, `03-裁决与交接.md:43` mandates signed numeric handicap lines, and `G2` passes.
- U3. `skills/deep-analysis/scripts/pack_card.py` and `tests/test_pack_card.py` pass `G3`, including `--pack-inplace`, non-echo constraint checks, mojibake guard, top-100-line YAML order, simulated-seal consumer round-trips, and Windows PowerShell UTF-8 tests.
- U4. `01-看数与物理基准.md` and `SKILL.md` / `03` / `04` satisfy `G4` and `G5` with single-turn `Q1–Q7` batching and 7/7 frozen golden SQL equivalence verified.
- U5. `03-巡检与Evo环境.md` satisfies `G6`, dual-repo suites + OKF + Graphify satisfy `G7`, and the scratch-isolated 3-match replay benchmark empirically meets `G8`.
