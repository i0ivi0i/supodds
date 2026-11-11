---
title: Lossless Capture Deduplication and Official Ontology Keyframe Windowing - Plan
type: refactor
date: 2026-11-11
topic: lossless-capture-dedup-and-ontology-keyframes
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Lossless Capture Deduplication and Official Ontology Keyframe Windowing - Plan

## Goal Capsule

- **Objective:** Single-match ingestion finishes without scraping redundant secondary Euro-detail pages or storing consecutive zero-change heartbeats while keeping 100% of genuine bookmaker and Betfair ticks on disk, and Stage 2 analysts receive deterministic, zero-truncation full-extremum keyframes across all 21 Euro bookmakers without LLM filtering.
- **Means:** Retire the seven `eu_*.html` endpoint slots and dispatch `1x2d.js` last (`KTD1`), collapse consecutive zero-change heartbeats in `data/pipeline.md` (`KTD2`), and publish an official `ontology_v6` migration snapshot projecting 1-row-per-bookmaker full 1X2 extrema plus the `T-6h` boundary anchor (`KTD3`, `KTD4`).
- **Authority hierarchy:** `AGENTS.md` hard gates and H1–H3 > Product Contract (`R1`–`R9`) > Planning Contract (`KTD1`–`KTD4`) > Implementation Units (`U1`–`U4`).
- **Execution profile:** `code` (touches `config/datasources.json`, `skills/match-scraper/scripts/ingest_spider.py`, `data/pipeline.md`, `.evoontology/` via official MCP, aligned skill docs, and `graphify-out/graph.json`).
- **Stop conditions:** Stop immediately if any edit deletes genuine price or water ticks in SQLite, mutates any of the 100 historical `data/*/*.db` archives, alters the seven SQLite table names or column schemas, calls `start_evolution_run` or advances `.evoontology/state.json`, breaks `mcp__evoontology__validate_semantics`, creates ad-hoc scripts outside `skills/match-scraper/scripts/ingest_spider.py`, or runs `git commit`/`git push` without an explicit user `"提交git"` command.
- **Completion owner:** `ce-work` or the main session executor, verified through Gates `G1`–`G5`.

---

## Product Contract

### Summary

Retire the seven redundant `eu_*.html` single-bookmaker endpoints at the capture layer so single-match ingestion drops from 26 network requests (27 JSONL rows) to 20 network requests (20 JSONL rows), with `1x2d.js` fetched last to capture the freshest pre-match tick. Keep the seven-table SQLite archive 100% lossless on genuine price movements by collapsing only consecutive identical-odds heartbeat pushes in ETLX. Delegate high-frequency noise reduction (such as Betfair 1-tick bid-ask bounce) exclusively to deterministic SQL window functions in an official `EvoOntology` migration snapshot (`ontology_v6`).

### Problem Frame

Auditing 100 production match databases (`104,962` rows in `欧指变盘`) exposed two distinct sources of volume and cognitive friction. First, the six `eu_*.html` single-bookmaker pages (`eu_1.html`, `eu_3.html`, `eu_8.html`, `eu_12.html`, `eu_47.html`, `eu_48.html`, alongside the skipped `eu_42.html` placeholder) contributed `32,059` rows to `欧指变盘`. Of those rows, `32,020` (`99.88%`) are byte-for-byte duplicates of `1x2d.js` and are never read by the active ontology queries, while the remaining `39` (`0.12%`) exist only because `eu_*.html` was requested ~30 seconds after `1x2d.js`. Every match spends ~23% extra HTTP requests and anti-bot jitter delay fetching unused duplicate HTML.

Second, order-driven exchanges and high-frequency Asian makers—led by Betfair (`机构编号 = 2`, `98` rows in `data/2026-11-11/3110402.db`) and 188Bet (`机构编号 = 42`, `60` Asian Handicap rows)—produce dense 1-tick bid-ask bounce oscillations (`3.45 <-> 3.50` repeated over a dozen times within 40 minutes). Physically deleting tick oscillations before SQLite persistence risks erasing genuine micro-sweeps such as Betfair's 1-minute away-win flash drop to `1.99` at `01:29` in `data/2026-11-11/3110402.db`. Conversely, sending raw high-frequency rows to an LLM hits `EvoOntology`'s 100-row truncation cap or invites hallucination. Furthermore, `ev_sql_05_1x2_moves` currently ranks home-win extrema and minimum draw odds while omitting away-win extrema (`max_a`, `min_a`), maximum draw odds (`max_d`), and the 6-hour pre-kickoff boundary anchor.

### Key Decisions

- **Eliminate `eu_*.html` at the capture source rather than deduplicating after download** `(session-settled: user-directed — chosen over keeping 26 HTTP requests and deduplicating in ETLX SQL: removes 99.88% duplicate network traffic at the source while sequencing 1x2d.js last preserves late ticks)`. Governs `R1`, `R2`, `R5`.
- **Keep `.db` persistence 100% lossless on genuine price ticks and isolate noise reduction to read-only SQL window functions** `(session-settled: user-directed — chosen over lossy physical row deletion in SQLite: protects raw micro-sweep evidence from irreversible loss while shielding the LLM from bid-ask bounce)`. Governs `R3`, `R4`, `R6`, `R7`.
- **Enforce 100% deterministic code/SQL execution for deduplication and keyframe extraction** `(session-settled: user-approved — chosen over LLM-driven filtering or ad-hoc sampling: prevents floating-point timeline hallucinations and guarantees repeatable outputs)`. Governs `R3`, `R6`, `R7`.
- **Ship ontology query upgrades as an official `save_version` migration snapshot without opening a premature `EvolutionSession`** `(session-settled: user-approved — chosen over hand-editing active version files or forcing start_evolution_run before the 30-trajectory / 7-day gate: complies strictly with official ruc-datalab/EvoOntology governance)`. Governs `R8`, `R9`.

### Actors

- A1. **Ingest Worker (`match-scraper`)** — Executes `skills/match-scraper/scripts/ingest_spider.py` and `etlx` to produce verified single-file `data/{销售日}/{matchId}.db` archives.
- A2. **Read-Only Perceptual Lens (`EvoOntology` MCP)** — Executes grounded, bounded SQL templates (`?mode=ro`) against task-locked `.db` files and enforces `truncated == false`.
- A3. **Deduction Analyst (`deep-analysis`)** — Consumes deterministic keyframes and OO-EPC probabilities to run the 10-step bookmaker game-theory deduction without touching raw files.

### Requirements

**Capture Contract Slimming (`match-scraper` & `config/datasources.json`)**

- R1. `config/datasources.json` removes the seven `eu_*.html` endpoint definitions (`eu_1.html`, `eu_3.html`, `eu_8.html`, `eu_12.html`, `eu_42.html`, `eu_47.html`, `eu_48.html`) and their `required_endpoints` references on bookmaker entries, establishing a 20-request / 20-JSONL-row single-match capture contract while keeping all 22 bookmaker roster definitions intact.
- R2. `skills/match-scraper/scripts/ingest_spider.py` schedules `1x2d.js` as the final network request of every single-match capture wave so the authoritative 21-bookmaker Euro feed reflects the latest pre-match timestamp at completion.

**Lossless ETLX Assembly & Quality Gate (`data/pipeline.md`)**

- R3. `data/pipeline.md` loads `欧指变盘` exclusively from `1x2d.js` (`euro_history`) without altering the seven-table names or column definitions, and collapses consecutive rows per bookmaker where all quoted odds, line, or water columns match the immediately preceding chronological row (`LAG`) across `欧指变盘`, `亚盘变盘`, and `大小球变盘` while retaining 100% of genuine ticks.
- R4. `data/pipeline.md` updates `GATE_FINAL` (`FinalSevenTables`) so `euro_history_sources` asserts `COUNT(DISTINCT "来源端点") = 1` matching `'1x2d.js'` alongside existing seven-table, core-anchor, and `FinalSingleFileJournal` (`journal_mode=delete`, `integrity_check=ok`) assertions.
- R5. `README.md`, `skills/match-scraper/SKILL.md`, `skills/match-scraper/references/ingest-contract.md`, `skills/match-scraper/references/data-integrity-gates.md`, `skills/match-scraper/references/worker-orders.md`, and `skills/post-review/references/03-巡检与Evo环境.md` align all endpoint-count and JSONL-row-count contracts to `20 requests / 20 JSONL rows` with zero stale `27 endpoints / 26 requests / eu_42.html` references.

**Official Deterministic Keyframe Windowing (`.evoontology/` Migration Snapshot)**

- R6. The active ontology's `ev_sql_05_1x2_moves` query template uses deterministic SQLite window functions over `欧指变盘 WHERE 来源端点 = '1x2d.js'` across all 21 tracked Euro bookmakers (with zero bookmaker subsetting or flat `LIMIT`) to output 1 row per bookmaker (`<= 21` rows total, `result.truncated == false`) containing pre-match move count, opening timestamp & 1X2 (`t0`), home/draw/away min & max timestamps & odds, 6-hour pre-kickoff boundary timestamp & 1X2 (`临盘6h起点`), and latest pre-kickoff timestamp & 1X2 (`t_latest`).
- R7. `ev_sql_06_ah_moves`, `ev_sql_07_ou_moves`, `ev_sql_08_late_movement_rebound`, and `ev_sql_09_ou_late_rebound` remain backward-compatible across both newly ingested 20-endpoint `.db` files and all 100 historical `.db` files.
- R8. The ontology update is persisted via `EvoOntology`'s official `save_version` + `validate_semantics` (`passed: true, error_count: 0, warning_count: 0`) + `set_active_version` + `annotate_ontology_version` workflow as an explicitly labeled migration snapshot (`ontology_v6`) without invoking `start_evolution_run` or mutating `.evoontology/state.json`.
- R9. `skills/deep-analysis/references/01-看数与物理基准.md` and `graphify-out/graph.json` synchronize with the 20-endpoint capture contract and `ontology_v6` pointer so `graphify check-update .` and `graphify diagnose multigraph` pass with zero stale files or dangling edges.

### Key Flows

- F1. **Single-Match Lossless Capture & Promotion**
  - **Trigger:** Main session or Stage 1 worker runs `skills/match-scraper/scripts/ingest_spider.py` + `etlx` for a target `matchId`.
  - **Actors:** A1
  - **Steps:** `ingest_spider.py` fetches the 19 fundamental/Asian/O-U/panorama endpoints first and fetches `1x2d.js` as request #20 into a 20-row JSONL in `$TMPDIR`. `etlx -config data/pipeline.md` builds the 7 STRICT tables, strips consecutive zero-change heartbeats while keeping every genuine tick, seals `journal_mode=DELETE`, passes `GATE_FINAL`, and promotes `data/{销售日}/{matchId}.db`.
  - **Outcome:** Single-file SQLite database is ~30% leaner in `欧指变盘`, 100% lossless on genuine market movements, and leaves zero `-wal`/`-shm` sidecars.
  - **Covered by:** R1, R2, R3, R4, R5

- F2. **Deterministic Keyframe Read via Official EvoOntology Task**
  - **Trigger:** Stage 2 analyst runs the 9 standard ontology queries on a newly captured or historical `.db`.
  - **Actors:** A2, A3
  - **Steps:** Analyst resolves active ontology concepts and executes `ev_sql_01` through `ev_sql_09`. `ev_sql_05_1x2_moves` computes exact opening, full 1X2 min/max extrema, `T-6h` boundary anchor, and closing odds for all 21 bookmakers in `<= 21` rows (`truncated: false`).
  - **Outcome:** Analyst receives exact, noise-free turning-point coordinates across all 21 Euro and 7 Asian/O-U makers without raw-row truncation or LLM filtering.
  - **Covered by:** R6, R7, R8, R9

### Acceptance Examples

- AE1. **Betfair Flash Sweep Preserved While Bid-Ask Bounce Collapses in Read View**
  - **Covers:** R3, R6, R7
  - **Given:** Match `data/2026-11-11/3110402.db` (`kickoff_at = 2026-11-11 18:00`) where Betfair (`cid=2`) has 98 genuine ticks in `1x2d.js`, including a 1-minute away-win flash drop to `1.99` at `2026-11-11 01:29` and 13 back-and-forth ticks between `3.45` and `3.50` from `11:28` to `12:08`.
  - **When:** `data/pipeline.md` assembles `build.db` and `EvoOntology` executes `ev_sql_05_1x2_moves`.
  - **Then:** `欧指变盘` retains all 98 genuine Betfair ticks, while `ev_sql_05_1x2_moves` returns 1 deterministic row for Betfair showing `变盘次数=98`, `初盘t0=11-10 20:13 3.1/3.35/2.12`, `主最低=11-10 20:13 3.1`, `主最高=11-11 01:30 3.5`, `平最低=11-10 20:13 3.35`, `平最高=11-11 15:25 3.75`, `客最低=11-11 01:29 1.99`, `客最高=11-11 14:03 2.24`, `临盘6h起点=11-11 11:54 3.45/3.65/2.14` (the active quote at `12:00 = kickoff - 6h`), and `终盘t_latest=11-11 15:32 3.25/3.75/2.22` with `result.truncated == false`.

- AE2. **Consecutive Zero-Change Heartbeat Deduplication**
  - **Covers:** R3
  - **Given:** A bookmaker feed pushes `(2026-11-11 10:00, 2.10, 3.40, 3.20)` followed by `(2026-11-11 10:15, 2.10, 3.40, 3.20)` with no intermediate change, and later `(2026-11-11 10:30, 2.05, 3.40, 3.30)`.
  - **When:** `BUILD_FINAL` in `data/pipeline.md` loads `欧指变盘`.
  - **Then:** Only `(10:00, 2.10, 3.40, 3.20)` and `(10:30, 2.05, 3.40, 3.30)` are inserted, omitting the redundant `10:15` heartbeat row.

- AE3. **Backward Compatibility on Historical Dual-Source Databases**
  - **Covers:** R6, R7
  - **Given:** Any of the 100 existing `data/*/*.db` archives containing both `1x2d.js` and legacy `eu_*.html` rows in `欧指变盘`.
  - **When:** `execute_ontology_query` runs `ev_sql_01` through `ev_sql_09` under `ontology_v6`.
  - **Then:** All 9 queries succeed with `result.truncated == false` and zero errors without modifying the historical `.db` files.

### Success Criteria

- Single-match capture via `skills/match-scraper/scripts/ingest_spider.py` issues `20` HTTP requests (down from `26`, `-23%` network load) with `1x2d.js` as request #20, and `ETLX` exits `0` with `FinalSevenTables = 0` and `FinalSingleFileJournal = 0`.
- Across all 100 existing `.db` archives and a fresh 20-endpoint live build, `ev_sql_01` through `ev_sql_09` return `result.truncated == false` (`<= 21` rows on `ev_sql_05_1x2_moves`) and surface 100% of home, draw, and away extrema.
- `mcp__evoontology__validate_semantics` passes with `error_count: 0, warning_count: 0`, and `.evoontology/state.json` remains unchanged (`evolution_due: false`).
- `graphify diagnose multigraph` and `graphify check-update .` report zero stale files and zero broken edges.

### Scope Boundaries

**In Scope**

- Removing the 7 `eu_*.html` endpoints and retiring dead `skip_request` / secondary-`eu` branches per `R1`, `R2`, and `R5`.
- Adding consecutive zero-change heartbeat deduplication (`LAG`) and updating `FinalSevenTables` in `data/pipeline.md` per `R3` and `R4`.
- Publishing `ontology_v6` with full-extremum + `T-6h` boundary windowing and synchronizing `skills/deep-analysis/references/01-看数与物理基准.md` and `graphify-out/graph.json` per `R6`–`R9`.

**Out of Scope (Non-Goals)**

- **Lossy tick deletion or time-bucket downsampling inside SQLite `.db` files:** Rejected so raw Betfair and Asian maker micro-movements remain 100% auditable on disk.
- **Rewriting or migrating the 100 historical `data/*/*.db` archives:** Existing archives remain immutable physical records; backward compatibility is handled in SQL.
- **Altering the seven SQLite table names or column schemas:** Downstream contracts remain unchanged.
- **Starting an official `EvolutionSession` (`start_evolution_run`):** Deferred until `.evoontology/state.json` naturally reaches its 30-trajectory and 7-day threshold.
- **Creating a new `tests/` directory or ad-hoc `.py` test scripts:** Considered and not built because the repository has zero `tests/*.py` files (`skills/match-scraper/scripts/ingest_spider.py` is the sole Python file in `skills/`) and `AGENTS.md` §4.3 enforces the Zero-Script Invariant.

### Dependencies / Assumptions

- Assumes `txt.titan007.com/1x2/{matchId}.js` (`1x2d.js`) continues to carry the complete 21-bookmaker Euro history (verified across 100 production `.db` files at `99.88%` superset parity with `eu_*.html`).
- Depends on host-installed CLI tools (`etlx` `v1.156.2`, `sqlite3` `v3.54.1`, `skill-validator`, `graphify`) resolved via standard host environment variables at execution time, plus the `EvoOntology` MCP server.

### Sources / Research

- **Empirical 100-DB Audit (2026-11-11):** Across 100 `data/*/*.db` archives (`104,962` `欧指变盘` rows), `eu_*.html` wrote `32,059` rows, of which `32,020` (`99.88%`) matched `1x2d.js` verbatim and `0` rows were read by `ontology_v5`; consecutive zero-change heartbeats accounted for `1,104` Euro rows, `40` Asian Handicap rows, and `23` Over/Under rows.
- **Whelan (2023/2025), *"Agreeing to Disagree: The Economics of Betting Exchanges"* & Flepp, Nüesch & Franck (2017, *QREF*):** Establishes that Betfair limit-order-book last-traded and best-quote series bounce between back and lay minimum ticks without underlying probability changes.
- **Hardiman, Richmond & Hutzler (2010, *New Journal of Physics*, `12` 105001):** Demonstrates anti-persistent trader-driven microstructure noise ($H < 0.5$) in short-horizon Betfair football odds returns.
- **Aït-Sahalia, Mykland & Zhang (2005, *Review of Financial Studies*, `18`(2), 351–416) & Guillaume, Dacorogna, Olsen et al. (1997, *Finance and Stochastics*, `1`, 95–129):** Justifies retaining full raw observations on disk while projecting intrinsic directional-change and extremum keyframes rather than fixed-interval calendar subsampling.
- **Repo Touchpoints:** `config/datasources.json`, `skills/match-scraper/scripts/ingest_spider.py`, `data/pipeline.md`, `.evoontology/versions/ontology_v5/evidence.json`, `docs/plans/2026-11-10-1023-refactor-official-trinity-zero-truncation-plan.md`.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **20-Endpoint Manifest with Terminal `1x2d.js` Dispatch and Dead-Branch Retirement** `(session-settled: user-directed — chosen over keeping 26 HTTP requests plus the eu_42.html skip_request placeholder: cuts 6 redundant network round-trips and 6–18s of anti-bot jitter per match while guaranteeing 1x2d.js captures the latest pre-match tick)`. Cites `R1, R2, R5`.
  - Remove `eu_1.html`, `eu_3.html`, `eu_8.html`, `eu_12.html`, `eu_42.html`, `eu_47.html`, `eu_48.html` (and unused `base_urls.compensate_detail`) from `config/datasources.json`, leaving 20 active endpoints while keeping all 22 `tracked_bookmakers` entries intact (`188Bet` retains `euro_cid: null, change_cid: 42, required_endpoints: ["ah_42.html", "ou_42.html"]`).
  - Update `build_request_plan()` in `skills/match-scraper/scripts/ingest_spider.py` to hold `1x2d.js` out of Tier 1 and append it as the 20th `RequestPlan` item after Tier 2 (`ah_*`, `ou_*`, `asian_odds.html`, `over_under.html`). Update `_validate_contract()` and `_cached_capture_is_valid()` from `27` to `20`, narrow `TABLE_GROUPS` to `frozenset({"ah", "ou"})`, and delete dead `skip_request` / `spec.group == "eu"` branches.

- KTD2. **Chronological `LAG()` Zero-Change Heartbeat Deduplication in DuckDB ELT (`data/pipeline.md`)** `(session-settled: user-directed — chosen over lossy tick-size filtering or time-window downsampling in SQLite: removes consecutive zero-information duplicate pushes while preserving 100% of genuine 1-tick price and Kelly/water changes)`. Cites `R3, R4`.
  - Delete `CREATE TEMP TABLE eu_detail_history`, its `endpoint_parse_status` `LIKE 'eu_%'` branch, and its `UNION ALL` arm in `INSERT INTO DB."欧指变盘"`.
  - Deduplicate exact same-timestamp identical rows while preserving `MIN(source_index)` for intra-minute ordering (`ORDER BY cid/company_id ASC, ts_iso ASC, min_source_index DESC`, because Titan007 lists newest ticks at `source_index = 0`). Compute `LAG()` per bookmaker over quoted columns (`(home, draw, away)` for `欧指变盘`; `(status, home, line_text, away)` for `亚盘变盘`; `(status, over, line_text, under)` for `大小球变盘`) and retain rows where `prev IS NULL` or any quoted value changed.
  - Update `FinalSevenTables` in `data/pipeline.md` to assert `20` endpoint status rows and `(SELECT COUNT(*) FROM DB."欧指变盘" WHERE "来源端点" <> '1x2d.js') = 0 AND (SELECT COUNT(DISTINCT "来源端点") FROM DB."欧指变盘") = 1`.

- KTD3. **Single-Row-Per-Bookmaker Full-Extremum & `T-6h` Boundary Windowing in `ev_sql_05_1x2_moves`** `(session-settled: user-approved — chosen over multi-row raw/partial keyframe dumps and over LLM-side filtering: compresses 500–1,400 Euro rows into <= 21 deterministic rows with zero truncation and 100% home/draw/away extremum visibility)`. Cites `R6, R7`.
  - Derive `kickoff_at` and `t6h_cut = strftime('%Y-%m-%d %H:%M', datetime(MAX(开球时间), '-6 hours'))` from `球队基本情况 WHERE 数据类型 = '比赛信息'` (verified non-null across `100/100` production `.db` files) and filter `欧指变盘` by `来源端点 = '1x2d.js' AND (kickoff_at IS NULL OR 变盘时间 <= kickoff_at)`.
  - Deduplicate consecutive identical `(主胜赔率, 平局赔率, 客胜赔率)` rows in SQL for legacy DB compatibility, rank `rn_open`, `rn_close`, `rn_min_h`, `rn_max_h`, `rn_min_d`, `rn_max_d`, `rn_min_a`, `rn_max_a`, and `rn_late6h` (`ORDER BY CASE WHEN 变盘时间 <= t6h_cut THEN 0 ELSE 1 END ASC, CASE WHEN 变盘时间 <= t6h_cut THEN 变盘时间 END DESC, 变盘时间 ASC, rid ASC` so `rn_late6h = 1` selects the active quote at `T-6h` or falls back to `t0` if opened inside 6 hours), and aggregate `GROUP BY 机构编号, 机构` into `12` columns (`机构编号, 机构, 变盘次数, 初盘t0, 主最低, 主最高, 平最低, 平最高, 客最低, 客最高, 临盘6h起点, 终盘t_latest`).

- KTD4. **Official `ontology_v6` Migration Snapshot Protocol (`evolve-ontology` Governance)** `(session-settled: user-approved — chosen over mutating ontology_v5 in place or invoking start_evolution_run prematurely: honors EvoOntology's immutable version store and preserves the 30-trajectory / 7-day evolution checkpoint)`. Cites `R8, R9`.
  - Clone all 5 baseline record arrays (`21` terms, `20` relations, `10` mappings, `20` constraints, `19` evidence) from `.evoontology/versions/ontology_v5/`, update `ev_sql_05_1x2_moves` and `ev_v1_euro_movement_dual_source` in `evidence.json`, `map_euro_movement` in `mappings.json`, and `constraint_movement_no_limit_and_source_dedup` in `constraints.json`, then publish `ontology_v6` through `mcp__evoontology__save_version`, `validate_semantics`, `set_active_version`, and `annotate_ontology_version` (`[Migration Snapshot — not an EvolutionSession acceptance]`).

### High-Level Technical Design

```mermaid
sequenceDiagram
    autonumber
    participant S as ingest_spider.py (Stage 1)
    participant T as Titan007 Feeds
    participant E as ETLX v1.156.2 (data/pipeline.md)
    participant DB as data/{date}/{matchId}.db
    participant O as EvoOntology MCP (ontology_v6)
    participant A as deep-analysis Subagent

    S->>T: Requests 1..19 (analysis, odds, analy, 7x ah_*, 7x ou_*, 2x panorama)
    T-->>S: Payloads validated (TABLE_GROUPS = ah, ou)
    S->>T: Request 20 LAST: 1x2d.js (21 Euro CIDs)
    T-->>S: Freshest pre-match 1X2 history -> 20-row JSONL in $TMPDIR
    S->>E: etlx -config data/pipeline.md -date {date} -file $JSONL
    E->>E: DuckDB TEMP parse + LAG() collapse consecutive 0-change heartbeats
    E->>DB: Insert 7 STRICT tables + FinalSevenTables(0) + FinalSingleFileJournal(DELETE, ok)
    A->>O: resolve_ontology_task + execute_ontology_query(ev_sql_01..09)
    O->>DB: Read-only (?mode=ro) window-function queries (WHERE 来源端点='1x2d.js')
    DB-->>O: ev_sql_05 returns <= 21 rows (t0 + H/D/A min/max + T-6h + t_latest, truncated=false)
    O-->>A: Deterministic full-extremum coordinates (zero bounce noise, zero LLM filtering)
```

*Directional SQL window sketch for `ev_sql_05_1x2_moves` (non-prescriptive guidance for `U3`):*

```text
kick      := MAX(开球时间) AS kickoff_at, datetime(MAX(开球时间), '-6 hours') AS t6h_cut FROM 球队基本情况 WHERE 数据类型='比赛信息'
base      := 欧指变盘 WHERE 来源端点='1x2d.js' AND (kickoff_at IS NULL OR 变盘时间 <= kickoff_at)
dedup     := keep first, last, and rows where (主胜赔率, 平局赔率, 客胜赔率) != LAG(...) OVER (PARTITION BY 机构编号 ORDER BY 变盘时间 ASC, rowid ASC)
ranked    := ROW_NUMBER() per 机构编号 for:
               open (ts ASC), close (ts DESC),
               min_h / max_h, min_d / max_d, min_a / max_a (tie-broken by earliest ts ASC),
               late6h (prefer latest ts <= t6h_cut, fallback earliest ts > t6h_cut)
projection:= 1 row per 机构编号 (<= 21 rows):
               机构编号, 机构, 变盘次数, 初盘t0, 主最低, 主最高, 平最低, 平最高, 客最低, 客最高, 临盘6h起点, 终盘t_latest
```

### System-Wide Impact

- **Capture & Cache Boundary (`match-scraper`):** Existing 10-minute scratch JSONL cooldown files with 27 rows miss `_cached_capture_is_valid()` (`len(lines) == 20`) and trigger a fresh 20-row fetch instead of feeding legacy caches into the updated pipeline.
- **Historical Archive Compatibility (`post-review` & blind replays):** All 100 existing `data/*/*.db` archives keep their dual-source `欧指变盘` rows untouched on disk; `ev_sql_05_1x2_moves` filters `WHERE 来源端点 = '1x2d.js'` and deduplicates in-query so blind replays and post-reviews work identically across old and new `.db` files.
- **Downstream Handoff Stability (`deep-analysis` -> `recommendation` -> `post-review`):** None of `announce.comprehensive_assessment`, `announce.memory_summary` (`card_version: 3`), or the 4 Black-Box Conservation Laws (`len(events) >= 9`, `truncated_events == []`, `ontology_version == active_version`) change field names or counts; `ontology_version` dynamically tracks `.evoontology/active.json` (`ontology_v6`).

### Risks & Dependencies

| Risk | Impact | Mitigation / Disposition |
|---|---|---|
| Reverse-chronological source array order (`source_index = 0` is latest in `1x2d.js`, `ah_*.html`, `ou_*.html`) | Ordering `LAG()` by `source_index ASC` when two ticks share the same minute (`HH:MM`) would invert intra-minute order | Order `LAG()` partitions by `ts_iso ASC, min_source_index DESC` across `euro_history`, `ah_history`, and `ou_history` in `U2` |
| Bookmaker opens Euro odds later than `kickoff - 6h` | A strict `WHERE 变盘时间 <= t6h_cut` filter would yield `NULL` for `临盘6h起点` | Use conditional `ORDER BY CASE WHEN 变盘时间 <= t6h_cut THEN 0 ELSE 1 END ASC` in `U3` so late-opening makers fall back to `t0` |
| `save_version` full-array overwrite in `EvoOntology` | Passing partial arrays drops untouched terms, relations, mappings, or constraints | Clone all 5 JSON files from `ontology_v5` in full, verify exact record counts (`21 / 20 / 10 / 20 / 19`), and pass `validate_semantics` before `set_active_version` |
| Live test fixture kicks off before execution begins | Capturing a started match violates pre-match boundary rules (`kickoff > now`) | Compare `data/{销售日}/meta.md` kickoff times against live host clock at `U1`/`U2` execution time; if `2026-11-11` late fixtures have kicked off, sync the current sales date schedule first |
| Graphify `#479` shrink guard (`to_json(force=False)`) | Consolidating markdown headings or dropping `_origin == "semantic"` anchor IDs causes `graphify` to refuse overwrite | Preserve existing canonical semantic node IDs for modified `.md`/`.json` files and emit compensating semantic nodes for `ontology_v6` per `graphify-local-maintenance` in `U4` |

---

## Implementation Units

### U1. Slim Single-Match Capture Contract to 20 Endpoints with Terminal `1x2d.js`

- **Goal:** Retire the seven `eu_*.html` endpoints from `config/datasources.json` and `skills/match-scraper/scripts/ingest_spider.py` while dispatching `1x2d.js` as the 20th request.
- **Requirements:** R1, R2 (`F1`, `KTD1`)
- **Dependencies:** None
- **Files:**
  - `config/datasources.json`
  - `skills/match-scraper/scripts/ingest_spider.py`
- **Approach:**
  1. Apply `KTD1` to `config/datasources.json`: update top-level `description` to `单场20个分析采集端点`, remove `base_urls.compensate_detail`, trim `"eu_*.html"` / `"eu"` references from the 7 `tracked_bookmakers` entries without altering the 22-bookmaker roster, and delete the 7 `eu_*.html` endpoint objects.
  2. Apply `KTD1` to `skills/match-scraper/scripts/ingest_spider.py`: update docstrings/help text and contract/cache assertions from `27` to `20`, narrow `TABLE_GROUPS` to `frozenset({"ah", "ou"})`, remove dead `skip_request` and secondary `eu` branches in `assess_payload()` / `_fill_missing()`, and move `1x2d.js` to the final slot of `build_request_plan()`.
- **Execution note:** Check the live host clock against `data/2026-11-11/meta.md` before running live capture (`3083967` or `3012853`, kickoff `2026-11-12 03:00`, or a newer unstarted fixture if executed later).
- **Patterns to follow:** `load_contract()`, `_validate_contract()`, and `build_request_plan()` in `skills/match-scraper/scripts/ingest_spider.py`.
- **Test scenarios:**
  - **Happy path (`Covers F1`):** `load_contract(ROOT)` reports `len(contract.endpoints) == 20`, `len(contract.bookmakers) == 22`, `len(contract.euro_cids) == 21`, `len(contract.change_cids) == 7`, and `build_request_plan(contract, "3083967")[-1].key == "1x2d.js"` with total length `20`.
  - **Edge case (cooldown cache validation):** Passing a legacy 27-line JSONL file to `_cached_capture_is_valid()` returns `False`, whereas a complete 20-line same-match JSONL with `state in {"ok", "not_offered"}` returns `True`.
  - **Error path (manifest drift):** `_validate_contract()` raises `ValueError` if an endpoint key is duplicated or total endpoints differ from `20`.
- **Verification:** `load_contract()` and `build_request_plan()` validate cleanly with 20 endpoints and `1x2d.js` at index `19`, and a live `ingest_spider.py --mode ingest` run on an unstarted match produces `"ok": true, "items": 20, "failed": []`.

### U2. Lossless Consecutive-Heartbeat Deduplication and Single-Source Gate in `data/pipeline.md`

- **Goal:** Remove secondary `eu_detail_history` ingestion from `data/pipeline.md`, collapse consecutive zero-change heartbeats across all three movement tables, and enforce single-source `'1x2d.js'` validation in `GATE_FINAL`.
- **Requirements:** R3, R4 (`F1`, `AE1`, `AE2`, `KTD2`)
- **Dependencies:** U1
- **Files:**
  - `data/pipeline.md`
- **Approach:**
  1. Remove `eu_detail_history` and its `endpoint_parse_status` / `UNION ALL` references in `data/pipeline.md` per `KTD2`.
  2. Wrap the `INSERT INTO DB."欧指变盘"`, `INSERT INTO DB."亚盘变盘"`, and `INSERT INTO DB."大小球变盘"` statements with deterministic DuckDB `LAG()` CTEs ordered by `ts_iso ASC, min_source_index DESC` per `KTD2`, keeping all seven `DDL_*` schemas and `FinalSingleFileJournal` untouched.
  3. Update `FinalSevenTables` (`gate_final_direct`) description and `euro_history_sources` check per `KTD2`.
- **Execution note:** Back up any prior target `.db` in `$TMPDIR` before live promotion verification, and verify zero `-wal`/`-shm` sidecars remain afterward.
- **Patterns to follow:** `WITH ranked AS (...)` window CTEs in `data/pipeline.md` (`BUILD_FINAL` and `GATE_FINAL`).
- **Test scenarios:**
  - **Happy path (`Covers F1`):** Running `etlx -config data/pipeline.md` on the 20-row JSONL from `U1` exits `0` with `FinalSevenTables` (`violations = 0`) and `FinalSingleFileJournal` (`violations = 0`), producing 7 STRICT tables, 0 views, `journal_mode = delete`, `integrity_check = ok`, and `SELECT DISTINCT 来源端点 FROM 欧指变盘` equal to `'1x2d.js'`.
  - **Edge case (`Covers AE2` — consecutive zero-change heartbeat vs genuine bounce):** Adjacent identical `(home, draw, away)` or `(status, water, line)` pushes collapse to the earlier timestamp row, while a genuine `A -> B -> A` 1-tick bounce retains all three rows in SQLite.
  - **Error path (corrupt or empty Euro history):** If `1x2d.js` yields zero history rows, `euro_history_rows` and `euro_history_sources` in `FinalSevenTables` return `violations > 0`, blocking promotion.
- **Verification:** `ETLX` builds and promotes a live 20-endpoint `.db` with `0` violations across both `DATA_QUALITY` gates, zero consecutive identical heartbeat rows exist in the three `*变盘` tables of the promoted `.db`, and zero `-wal`/`-shm` sidecars survive.

### U3. Publish Official `ontology_v6` Migration Snapshot with Full-Extremum `ev_sql_05_1x2_moves`

- **Goal:** Publish `ontology_v6` via official `EvoOntology` MCP tools so `ev_sql_05_1x2_moves` returns full 1X2 min/max extrema plus the `T-6h` boundary anchor in `<= 21` rows (`result.truncated == false`) across new and historical databases.
- **Requirements:** R6, R7, R8 (`F2`, `AE1`, `AE3`, `KTD3`, `KTD4`)
- **Dependencies:** U2
- **Files:**
  - `.evoontology/active.json`
  - `.evoontology/versions/ontology_v6/terms.json`
  - `.evoontology/versions/ontology_v6/relations.json`
  - `.evoontology/versions/ontology_v6/mappings.json`
  - `.evoontology/versions/ontology_v6/constraints.json`
  - `.evoontology/versions/ontology_v6/evidence.json`
  - `.evoontology/reports/ontology_v6.json`
- **Approach:**
  1. Build the 5 full arrays from `.evoontology/versions/ontology_v5/` and update `ev_sql_05_1x2_moves`, `ev_v1_euro_movement_dual_source`, `map_euro_movement`, and `constraint_movement_no_limit_and_source_dedup` per `KTD3` and `KTD4`.
  2. Persist, validate, activate, and annotate `ontology_v6` strictly through `mcp__evoontology__save_version`, `validate_semantics`, `set_active_version`, and `annotate_ontology_version` per `KTD4`.
  3. Run a read-only `EvoOntology` probe task on `data/2026-11-11/3110402.db` and the `U2` `.db` (closing probe tasks via `finish_ontology_task(status="interrupted")`), and run read-only (`?mode=ro`) regression of `ev_sql_01..09` across all 100 historical `.db` archives while verifying SHA-256 immutability.
- **Execution note:** Never hand-write files inside `.evoontology/versions/ontology_v6/` or touch `.evoontology/state.json`.
- **Patterns to follow:** `.evoontology/reports/ontology_v5.json` (`links` array shape) and `evolve-ontology` (`Migration snapshots are not evolution` & `Schema v1 Compliance Invariant`).
- **Test scenarios:**
  - **Happy path (`Covers F2, AE1`):** Executing `ev_sql_05_1x2_moves` via `mcp__evoontology__execute_ontology_query` on `data/2026-11-11/3110402.db` returns `21` rows (`result.truncated == false`), and Betfair (`机构编号 = 2`) surfaces `变盘次数 = 98`, `客最低 = '11-11 01:29 1.99'`, `主最高 = '11-11 01:30 3.5'`, `客最高 = '11-11 14:03 2.24'`, `临盘6h起点 = '11-11 11:54 3.45/3.65/2.14'`, and `终盘t_latest = '11-11 15:32 3.25/3.75/2.22'`.
  - **Edge case (late-opening bookmaker after `T-6h`):** When a bookmaker's earliest `1x2d.js` timestamp is later than `kickoff_at - 6 hours`, `临盘6h起点` falls back to its earliest pre-match quote rather than returning `NULL`.
  - **Integration & backward compatibility (`Covers AE3`):** Running `ev_sql_01` through `ev_sql_09` read-only (`?mode=ro`) across all 100 historical `data/*/*.db` archives and the `U2` `.db` yields `0` SQL errors and `0` row-truncated queries (`max_rows <= 21` on `ev_sql_05`, `<= 100` across all 9 queries), with all 100 historical `.db` SHA-256 digests unchanged.
- **Verification:** `.evoontology/active.json` points to `"ontology_v6"`, `validate_semantics` passes (`0` errors, `0` warnings), `.evoontology/state.json` is unchanged, and all 9 standard SQL templates pass across old and new `.db` files with `truncated == false`.

### U4. Align Skill Contracts, Validate Skills, and Synchronize Graphify Two-Tier Knowledge Graph

- **Goal:** Align scraper, analysis, and patrol docs to the 20-endpoint contract and `ontology_v6` Euro keyframe coordinates, pass `skill-validator`, and synchronize `graphify-out/graph.json`.
- **Requirements:** R5, R9 (`F1`, `F2`, `KTD1`, `KTD4`)
- **Dependencies:** U1, U2, U3
- **Files:**
  - `README.md`
  - `skills/match-scraper/SKILL.md`
  - `skills/match-scraper/references/ingest-contract.md`
  - `skills/match-scraper/references/data-integrity-gates.md`
  - `skills/match-scraper/references/worker-orders.md`
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `skills/post-review/references/03-巡检与Evo环境.md`
  - `graphify-out/graph.json`
- **Approach:**
  1. Update `README.md`, `skills/match-scraper/SKILL.md`, `skills/match-scraper/references/ingest-contract.md` (endpoint table #1–#20 with `1x2d.js` last and example item counts `20`), `skills/match-scraper/references/data-integrity-gates.md` (replacing stale `27 endpoints` and retired `tests/test_*.py` mentions with current `ingest_spider.py` checks), `skills/match-scraper/references/worker-orders.md`, and `skills/post-review/references/03-巡检与Evo环境.md` (`20 个分析端点`).
  2. Update `skills/deep-analysis/references/01-看数与物理基准.md` (§1.4 Dimension 5) so analysts expect the 1-row-per-bookmaker full-cycle coordinate row (`初盘t0`, `主/平/客最高最低极值`, `临盘6h起点`, `终盘t_latest` across all 21 CIDs, `truncated: false`) without hardcoding raw SQL (`AGENTS.md` H3 SSOT).
  3. Run `skill-validator` across `skills/`, then run the official two-tier Graphify incremental update per `graphify-local-maintenance` (`detect_incremental` -> AST + semantic extraction preserving existing `_origin == "semantic"` node IDs and adding `ontology_v6` nodes so `to_json(force=False)` passes shrink protection -> `build_merge` -> `graphify export html` -> `save_manifest` -> explicit Step 9 temporary sidecar cleanup keeping `.graphify_labels.json`, `graph.html`, `GRAPH_REPORT.md`, `manifest.json`, and `cache/`).
- **Execution note:** Do not use `graphify update . --code-only` (semantic docs/JSON changed) and do not run wildcard `rm -f graphify-out/.graphify_*`.
- **Patterns to follow:** `skills/deep-analysis/references/01-看数与物理基准.md` (§1.4 SSOT rule) and `graphify-local-maintenance`.
- **Test scenarios:**
  - **Happy path:** Scoped regex scan in Gate `G1` across the 9 owned config/code/doc files returns `0` matches.
  - **Skill lint gate:** `skill-validator` passes all 4 skills (`deep-analysis`, `match-scraper`, `post-review`, `recommendation`) with `0` errors and `0` warnings.
  - **Graph health & shrink guard:** `to_json(force=False)` succeeds without `--force`, `graphify diagnose multigraph` reports `0` broken/dangling edges, and `graphify check-update .` reports up to date.
- **Verification:** Gate `G1` returns `0` matches, `skill-validator` exits `0`, and `graphify diagnose multigraph` + `graphify check-update .` pass cleanly.

---

## Verification Contract

Pre-change falsifiability baselines measured on `2026-11-11`: Gate `G1` fails with `70` stale matches across the 9 target files; Gate `G2` fails because `len(endpoints) == 27` and `plan[-1].key == "over_under.html"`; Gate `G3`/`G4` fail because `active_version == "ontology_v5"` and `ev_sql_05_1x2_moves` returns `74` rows on `data/2026-11-11/3110402.db` without away-win max or `T-6h` columns. Resolve `ETLX_BIN`, `SQLITE_BIN`, `SKILL_VALIDATOR_BIN`, and `GRAPHIFY_BIN` from the host environment before running gates.

| Gate ID | Scope / Units | Exact Command / Check | Pass Criterion |
|---|---|---|---|
| G1 | Stale 27-endpoint & `eu_*.html` removal (`U1`, `U2`, `U4`) | `rg -n -e '27\s*(个|端点|行|endpoints)' -e '26\s*(个)?请求' -e 'eu_(1|3|8|12|42|47|48)\.html' -e 'eu_detail_history' config/datasources.json skills/match-scraper/scripts/ingest_spider.py data/pipeline.md README.md skills/match-scraper/SKILL.md skills/match-scraper/references/ingest-contract.md skills/match-scraper/references/data-integrity-gates.md skills/match-scraper/references/worker-orders.md skills/post-review/references/03-巡检与Evo环境.md` | `0` matches (exit code `1` from `rg` with empty stdout; pre-change baseline: `70` hits) |
| G2 | Live 20-endpoint capture + ETLX promotion (`U1`, `U2`) | On an unstarted fixture from `data/{销售日}/meta.md` (`kickoff > now`), run `py -3.13 skills/match-scraper/scripts/ingest_spider.py --match-id <id> --sales-date <date> --home <home> --away <away> --output "$JSONL" --force`, then `"$ETLX_BIN" -config data/pipeline.md -date <date> -file "$JSONL"`, then inspect `data/<date>/<id>.db` via `"$SQLITE_BIN"` | Spider prints `"ok": true, "items": 20, "failed": []` with line 20 `endpoint_key == "1x2d.js"`; ETLX exits `0` with `FinalSevenTables = 0` and `FinalSingleFileJournal = 0`; SQLite reports `7` tables, `0` views, `delete,ok`, `DISTINCT 来源端点 == '1x2d.js'`, `0` consecutive identical heartbeat rows, and `0` `-wal`/`-shm` sidecars |
| G3 | Official `EvoOntology` semantics & checkpoint integrity (`U3`) | Call `mcp__evoontology__validate_semantics(version="ontology_v6")`, `mcp__evoontology__list_versions`, and `mcp__evoontology__ontology_workflow_status` against `.evoontology`; inspect `.evoontology/state.json` | `active_version == "ontology_v6"`, `passed: true, error_count: 0, warning_count: 0`, `running_tasks == []`, and `.evoontology/state.json` retains `evolution_due: false` and unchanged `checkpoint_trajectory` |
| G4 | Live `ev_sql_05` keyframe proof & 100-DB backward compatibility (`U3`) | Execute `ev_sql_01..09` via `mcp__evoontology__execute_ontology_query` on `data/2026-11-11/3110402.db` and the new `U2` `.db`, and verify read-only (`?mode=ro`) execution across all 100 historical `data/*/*.db` archives | `9/9` queries return `result.truncated == false` and `error: null`; `ev_sql_05_1x2_moves` returns `<= 21` rows with Betfair (`2`) showing `11-11 01:29 1.99` (`客最低`) and `11-11 11:54 3.45/3.65/2.14` (`临盘6h起点`); `0` historical `.db` SHA-256 hashes changed |
| G5 | Skill validator & Graphify two-tier health (`U4`) | Run `"$SKILL_VALIDATOR_BIN" check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki skills`, `"$GRAPHIFY_BIN" diagnose multigraph`, and `"$GRAPHIFY_BIN" check-update .` | `skill-validator` passes all 4 skills (`0` errors, `0` warnings); `graphify diagnose multigraph` reports `0` broken edges; `graphify check-update .` reports up to date; `graphify-out/.graphify_labels.json` preserved |

---

## Definition of Done

- **Per-unit completion:**
  - `U1` is done when `config/datasources.json` and `skills/match-scraper/scripts/ingest_spider.py` enforce the 20-endpoint manifest with `1x2d.js` dispatched 20th, dead `skip_request` / secondary-`eu` branches removed, and all 22 bookmakers intact.
  - `U2` is done when `data/pipeline.md` removes `eu_detail_history`, collapses consecutive zero-change heartbeats across `欧指变盘`, `亚盘变盘`, and `大小球变盘` while keeping 100% of genuine ticks, and passes `FinalSevenTables` and `FinalSingleFileJournal` on a live 20-endpoint capture with zero `-wal`/`-shm` sidecars.
  - `U3` is done when `ontology_v6` is saved, validated, activated, and annotated as a migration snapshot via official `EvoOntology` MCP tools, `ev_sql_05_1x2_moves` returns `<= 21` full-extremum + `T-6h` rows (`truncated == false`), `.evoontology/state.json` is untouched, and all 100 historical `.db` archives remain read-compatible and byte-unchanged.
  - `U4` is done when all owned documentation files reflect the 20-endpoint contract and `ontology_v6` Euro keyframe shape, Gate `G1` returns `0` matches, `skill-validator` passes with `0` warnings, and `graphify-out/graph.json` passes `diagnose multigraph` and `check-update .`.
- **Global completion & workspace hygiene:**
  - Gates `G1` through `G5` have all executed with real tool output confirming pass criteria.
  - Temporary scratch JSONL probes, `data/.build/`, and Graphify Step 9 temporary sidecars are cleaned up, zero experimental or abandoned edits remain in the diff, and no `git commit` or `git push` has been run without explicit user instruction.
