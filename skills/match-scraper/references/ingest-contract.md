# 单场进货契约（20 端点 / 22 家 / JSONL / ETLX）

`GATE_FOR: Stage 3 / Stage 4`
`RETURN_TO: SKILL.md §3 / §4`

Read this before a single-match capture or an ETLX promotion. The single machine contract is `config/datasources.json` (owning both the 20 endpoints and the 22-bookmaker roster); this file explains the project wiring and gives one filled example.

## 1. 20 endpoint keys

20 network requests produce 20 analysis rows in deterministic dispatch order (`1x2d.js` is intentionally dispatched as request #20 at the end of the wave so the authoritative 21-bookmaker Euro feed reflects the freshest pre-match tick).

| # | Key | Tier | URL / mode | Purpose |
|---:|---|---:|---|---|
| 1 | `analysis.html` | 1 | `https://m.titan007.com/analy/Analysis/{mid}.htm` — full HTML | standings, form, line performance |
| 2 | `odds.html` | 1 | `https://m.titan007.com/analy/Lineup/{mid}.htm` — full HTML | lineups, formations, injuries |
| 3 | `analy.json` | 1 | `https://m.titan007.com/analy/shijian/{mid}.htm` — text/JSON | events, xG, in-match stats |
| 4–10 | `ah_1.html`, `ah_3.html`, `ah_8.html`, `ah_12.html`, `ah_42.html`, `ah_47.html`, `ah_48.html` | 2 | `https://m.titan007.com/AsianDetail/{cid}/{mid}.htm` — HTML | Asian handicap history for 7 houses |
| 11–17 | `ou_1.html`, `ou_3.html`, `ou_8.html`, `ou_12.html`, `ou_42.html`, `ou_47.html`, `ou_48.html` | 2 | `https://m.titan007.com/OuDetail/{cid}/{mid}.htm` — HTML | over/under history for 7 houses |
| 18 | `asian_odds.html` | 2 | `https://m.titan007.com/HandicapDataInterface.ashx?scheid={mid}&type=1&oddskind=0` — JSON | Asian initial/latest panorama |
| 19 | `over_under.html` | 2 | `https://m.titan007.com/HandicapDataInterface.ashx?scheid={mid}&type=1&oddskind=1` — JSON | over/under initial/latest panorama |
| 20 | `1x2d.js` | 1 (terminal) | `https://txt.titan007.com/1x2/{mid}.js` — text | 21 Euro CIDs, initial/latest and complete history (fetched last) |

Decode raw bytes with the encoding declared by the endpoint or the page meta. When a history page declares `gb2312`/`GB18030`, use `GB18030`; never force UTF-8 over Chinese text. `1x2d.js` must contain the four core Euro CIDs (80/545/281/177) and at least 18 of the 21-slot roster; missing non-core CIDs are recorded as warnings, never padded with fake rows. `analysis.html` must not be a header-only shell; `odds.html` must contain `lineupObj`; `asian_odds.html` and `over_under.html` must be valid JSON.

## 2. 22-bookmaker roster (SSOT: `config/datasources.json`)

The canonical machine roster (21 Euro CIDs + 7 Asian/OU CIDs including `188Bet` Asian/OU slot `42` with `euro_cid: null`) lives exclusively in `config/datasources.json` (`tracked_bookmakers` array); semantic aliases and cross-market reconciliation live exclusively in `.evoontology/active.json` (`terms.json`). To enforce Single Source of Truth (SSOT), this file does not duplicate the 22-row CID table.

**Coverage rule:** the four market anchors (`80` Macauslot, `545` Crown, `281` Bet365, `177` Pinnacle) are mandatory. The data-admission floor is **18 of 21** Euro CIDs. Missing non-core CIDs are warnings, not fabricated rows (`PARTIAL` for 18–20/21). A valid empty slot needs a successful same-match source response explicitly reporting no data. This proves only what this source returned, not the bookmaker's official offering status; never invent a row.

## 3. JSONL row

Each row is one endpoint. `ItemList.to_jsonl()` writes one JSON object per line outside the repository. Use the current capture's owned path; do not overwrite evidence still needed by a Task. Retain it until empty-slot reconciliation and handoff finish, then use the host's cache cleanup policy.

```json
{"match_id":"{matchId}","endpoint_key":"1x2d.js","content_type":"javascript","content":"...","chars":312540,"raw_sha256":"...","sha256":"...","source_url":"https://txt.titan007.com/1x2/{matchId}.js","fetched_at":"{YYYY-MM-DD HH:MM:SS}","status":200,"state":"ok","empty_state":null,"extraction_type":"text"}
```

Required fields: `match_id`, `endpoint_key`, `content_type`, `content`, `chars`, `raw_sha256`, `sha256`, `source_url`, `fetched_at`, `status`, `state`, `empty_state`, `extraction_type`. `chars` and both hashes must match the payload. `state` is `ok`, `not_offered`, or `failed`. A short JSONL, a missing key, or a mismatched hash blocks promotion.

## 4. ETLX and seven tables

Build one empty working DB, then let ETLX read the JSONL directly. Environment resolution, invocation and promotion order live in `../SKILL.md` §4; use the host's verified native tools and an owned working directory.

`data/pipeline.md` has seven `DDL_*` steps that create exactly seven STRICT tables, in this order: `球队基本情况`, `欧指`, `欧指变盘`, `亚盘`, `亚盘变盘`, `大小球`, `大小球变盘`. `BUILD_FINAL` then loads them through DuckDB. There is no `schema.sql`, staging table, view, second database, or Python cleanup after ETLX.

`球队基本情况` has 14 fixed columns: `比赛ID`, `数据类型`, `联赛`, `主队`, `客队`, `开球时间`, `竞彩编号`, `销售日`, `队伍`, `身份`, `号码`, `姓名`, `位置`, `伤停原因`. Its primary key is `比赛ID + 数据类型 + 队伍 + 身份 + 姓名 + 号码`; match-info rows use an empty string for `号码`, lineup and injury rows use the real number. Row order is match info, home starters, away starters, home bench, away bench, home injuries, away injuries. Lineups are optional and may be absent; injuries remain required.

For `亚盘` and `大小球`, `data/pipeline.md` strictly filters Titan007 `HandicapDataInterface.ashx` (`$.companies[*].details[*]`) to `coalesce((detail->>'num')::INTEGER, 1) = 1` (the official main line `num=1`), enforcing `PRIMARY KEY ("比赛ID", "机构编号")` so each of the 7 tracked bookmakers has exactly 1 main-line summary row (`<= 7` rows total, zero secondary-line `num=2..4` slot cross-contamination).

`GATE_FINAL` runs three ETLX `DATA_QUALITY` rules in strict order (executed via Linking `etlx` + sibling `duckdb.dll` with `ETLX_DEBUG_LOG_LEVEL=info`):
1. `FinalSevenTables` (`duckdb:` attaching `data/.build/build.db` via SQLite scanner: `final_table_total=7`, `final_table_count=7`, `final_view_count=0`, cross-table `final_identity_match=1`, `euro_rows>=18`, `euro_core_anchors=4`, non-empty Euro/Asian/over-under history, `euro_history_sources=1` matching `'1x2d.js'`, `team_info_rows=1 + 阵容 + 伤停`, `team_info_types=1`).
2. `FinalSingleFileRows` (`sqlite3:data/.build/build.db`: pure-SQLite invariant check asserting cross-table `final_identity_match`, `euro_rows>=18`, `euro_core_anchors=4`, non-empty history tables, `euro_history_sources=1`, bounded Asian/OU row counts `1..7`, and `team_info_rows`/`team_info_types`/`14` columns locally without DuckDB network dependency; catches DDL-only empty tables natively).
3. `FinalSingleFileJournal` (`sqlite3:data/.build/build.db` — MUST run LAST because `etlx`'s SQLite driver unconditionally enables `PRAGMA journal_mode = wal` on open: `before_sql` runs `PRAGMA wal_checkpoint(TRUNCATE)` + `PRAGMA journal_mode = DELETE`, then checks `sqlite_master` for `7` final tables and `0` views plus `journal_mode=delete` and `PRAGMA integrity_check=ok`).

Because upstream `etlx` exits `0` even on `Before error` or `violations > 0` (and omits rule names from `DataQualityCheck` stdout lines unless `ETLX_DEBUG_QUERY=true`), promotion MUST BOTH verify `etlx` stdout has zero `Before error`/`ERR:`/`Validation Error`/`success:false`/`violations:[1-9]` tokens (plus three `[map[violations:0]]` lines) AND pass the deterministic local SQLite validator `py -3.13 skills/match-scraper/scripts/ingest_spider.py --verify-db data/.build/build.db --match-id {matchId}` (exits `1` on any missing sidecar/table/row/identity violation).

Promotion and rollback follow `../SKILL.md` §4.2. A pre-existing final DB must not be overwritten by a direct copy. Verify the target before cleaning the owned working DB; do not delete the source first.

A failed build leaves `data/.build/build.db` for inspection and does not touch the old final DB. `Error loading .env file` from ETLX is non-fatal only when exit 0 and the SQLite gates pass; the database check is authoritative.

## 5. Filled happy path

`config/datasources.json` defines the 20 network requests and 20 JSONL rows (`1x2d.js` dispatched 20th). The real archive `data/{销售日}/{matchId}.db` supplies the seven-table structure; do not invent values.

```text
输入
matchId: {matchId}
销售日: {YYYY-MM-DD}
主队 / 客队: 主队A / 客队B
竞彩编号: 场次A
开球时间: {YYYY-MM-DD HH:MM}

动作
按 ../SKILL.md §3–4 使用已核实环境和本场仓库外JSONL，执行抓取、装配、验收、晋升。

结果
请求: 20
JSONL: 20 行，所有 endpoint_key 唯一（第 20 行为 1x2d.js）
ETLX: 7 张表，0 视图，integrity_check=ok
七表实到行数: 取本场装配验收回执；静态亚盘和大小球各最多7行
交付: data/{销售日}/{matchId}.db
```

The example defines the receipt shape, not row-count evidence. Never copy counts from another capture.

## 6. Filled stop-line

An endpoint failure is not a successful capture, even though the script still writes the JSONL and returns 0:

```text
端点 ah_47.html 连续失败
stdout: {"ok": false, "failed": ["ah_47.html"], "items": 20}
JSONL: 20 行，ah_47.html 的 state=failed
exit: 0
最终 .db: 不存在
动作: 保留 JSONL 与错误证据，置顶报警，禁止晋升
```

A fatal exception or JSONL export failure is different:

```text
导出失败
stdout: {"ok": false, "error": "export_failed:..."}
exit: 1
JSONL: 未完成
最终 .db: 不存在
动作: 保留现场，停止本场，不写卷宗
```

The downstream `GATE_FINAL` blocks endpoint failures. Do not convert a failed endpoint into `[官方未开盘]`; that label is only for an official no-offering.

## 7. Optional human brief

The `.md` brief is a view, not a source of truth. When generated, it must contain six war zones: lineups/injuries; standings/form; 22-house Euro table; Asian and over/under initial/latest panorama; 21 history tables; Crown correct-score and China Sports Lottery. Keep the source order for history tables and mark an official no-offering as `[官方未开盘]`. The `.db` remains the only machine input.

The brief must pass these human-view gates:

| Gate | Rule |
|---|---|
| Anti-Ad | Zero marketing lines such as `新球会员` or `下载App` |
| Anti-Collapse | Any text line has `<=35` pipe characters; no nested-table explosion |
| Anti-Placeholder | No dead template `近 0 场 主客相同`; use `[历史无交锋记录]` when true |
| Anti-Omission 22 | All 22 bookmakers appear; missing offers show `[官方未开盘]` |
| Initial Odds | Asian and over/under initial tables each have `>=5` rows |
| Anti-Timeline | No `slice(0,10)` or `[:9]+[-1:]`; keep every history row and source order |
| Anti-Truncation | Real row count, normally 350–2000; never shrink to a fake cap |

The last two gates protect the analysis stage: the brief mirrors source order; only the downstream reader sorts by timestamp ascending.

`RETURN_TO: SKILL.md §3 / §4`
