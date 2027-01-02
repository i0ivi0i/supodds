---
name: SUPODDS_MATCH_PIPELINE
author: supodds
version: 2.0.0
description: Official ETLX v1.200.10 declarative ELT + DATA_QUALITY pipeline loading one match JSONL into the seven final SQLite tables.
---

<!-- Direct ETLX: one JSONL read, in-memory temp tables, seven final tables. No staging tables, no views, no post-ETLX cleanup. -->
# PIPELINE

```yaml metadata
name: PIPELINE
description: Load one match JSONL directly into the seven final SQLite tables.
runs_as: ELT
active: true
```

## DDL_TEAM_INFO

```yaml metadata
name: DDL_TEAM_INFO
load_conn: "sqlite3:data/.build/build.db"
load_sql: create_team_info
active: true
```

```sql
-- create_team_info
CREATE TABLE "球队基本情况" (
  "比赛ID" TEXT NOT NULL,
  "数据类型" TEXT NOT NULL CHECK ("数据类型" IN ('比赛信息', '阵容', '伤停')),
  "联赛" TEXT,
  "主队" TEXT,
  "客队" TEXT,
  "开球时间" TEXT,
  "竞彩编号" TEXT,
  "销售日" TEXT,
  "队伍" TEXT NOT NULL,
  "身份" TEXT NOT NULL,
  "号码" TEXT NOT NULL,
  "姓名" TEXT NOT NULL,
  "位置" TEXT,
  "伤停原因" TEXT,
  PRIMARY KEY ("比赛ID", "数据类型", "队伍", "身份", "姓名", "号码")
) STRICT;
```

## DDL_EURO

```yaml metadata
name: DDL_EURO
load_conn: "sqlite3:data/.build/build.db"
load_sql: create_euro
active: true
```

```sql
-- create_euro
CREATE TABLE "欧指" (
  "比赛ID" TEXT NOT NULL,
  "机构编号" INTEGER NOT NULL,
  "机构" TEXT NOT NULL,
  "初盘主胜" REAL NOT NULL,
  "初盘平局" REAL NOT NULL,
  "初盘客胜" REAL NOT NULL,
  "初盘返还率(%)" REAL NOT NULL,
  "最新主胜" REAL NOT NULL,
  "最新平局" REAL NOT NULL,
  "最新客胜" REAL NOT NULL,
  "最新返还率(%)" REAL NOT NULL,
  "来源端点" TEXT NOT NULL,
  PRIMARY KEY ("比赛ID", "机构编号")
) STRICT;
```

## DDL_EURO_HISTORY

```yaml metadata
name: DDL_EURO_HISTORY
load_conn: "sqlite3:data/.build/build.db"
load_sql: create_euro_history
active: true
```

```sql
-- create_euro_history
CREATE TABLE "欧指变盘" (
  "比赛ID" TEXT NOT NULL,
  "机构编号" INTEGER NOT NULL,
  "机构" TEXT NOT NULL,
  "变盘时间" TEXT NOT NULL,
  "主胜赔率" REAL NOT NULL,
  "平局赔率" REAL NOT NULL,
  "客胜赔率" REAL NOT NULL,
  "凯利主胜" REAL NOT NULL,
  "凯利平局" REAL NOT NULL,
  "凯利客胜" REAL NOT NULL,
  "来源端点" TEXT NOT NULL,
  PRIMARY KEY ("比赛ID", "机构编号", "变盘时间", "主胜赔率", "平局赔率", "客胜赔率", "来源端点")
) STRICT;
```

## DDL_ASIAN

```yaml metadata
name: DDL_ASIAN
load_conn: "sqlite3:data/.build/build.db"
load_sql: create_asian
active: true
```

```sql
-- create_asian
CREATE TABLE "亚盘" (
  "比赛ID" TEXT NOT NULL,
  "机构编号" INTEGER NOT NULL,
  "机构" TEXT NOT NULL,
  "初盘主水" REAL NOT NULL,
  "初盘盘口" REAL,
  "初盘客水" REAL NOT NULL,
  "最新主水" REAL NOT NULL,
  "最新盘口" REAL,
  "最新客水" REAL NOT NULL,
  "更新时间" TEXT NOT NULL,
  PRIMARY KEY ("比赛ID", "机构编号")
) STRICT;
```

## DDL_ASIAN_HISTORY

```yaml metadata
name: DDL_ASIAN_HISTORY
load_conn: "sqlite3:data/.build/build.db"
load_sql: create_asian_history
active: true
```

```sql
-- create_asian_history
CREATE TABLE "亚盘变盘" (
  "比赛ID" TEXT NOT NULL,
  "机构编号" INTEGER NOT NULL,
  "机构" TEXT NOT NULL,
  "状态" TEXT NOT NULL,
  "变盘时间" TEXT NOT NULL,
  "主水" REAL NOT NULL,
  "盘口" TEXT,
  "客水" REAL NOT NULL,
  PRIMARY KEY ("比赛ID", "机构编号", "变盘时间", "主水", "盘口", "客水")
) STRICT;
```

## DDL_OU

```yaml metadata
name: DDL_OU
load_conn: "sqlite3:data/.build/build.db"
load_sql: create_ou
active: true
```

```sql
-- create_ou
CREATE TABLE "大小球" (
  "比赛ID" TEXT NOT NULL,
  "机构编号" INTEGER NOT NULL,
  "机构" TEXT NOT NULL,
  "初盘大球" REAL NOT NULL,
  "初盘盘口" REAL,
  "初盘小球" REAL NOT NULL,
  "最新大球" REAL NOT NULL,
  "最新盘口" REAL,
  "最新小球" REAL NOT NULL,
  "更新时间" TEXT NOT NULL,
  PRIMARY KEY ("比赛ID", "机构编号")
) STRICT;
```

## DDL_OU_HISTORY

```yaml metadata
name: DDL_OU_HISTORY
load_conn: "sqlite3:data/.build/build.db"
load_sql: create_ou_history
active: true
```

```sql
-- create_ou_history
CREATE TABLE "大小球变盘" (
  "比赛ID" TEXT NOT NULL,
  "机构编号" INTEGER NOT NULL,
  "机构" TEXT NOT NULL,
  "状态" TEXT NOT NULL,
  "变盘时间" TEXT NOT NULL,
  "大球" REAL NOT NULL,
  "盘口" TEXT,
  "小球" REAL NOT NULL,
  PRIMARY KEY ("比赛ID", "机构编号", "变盘时间", "大球", "盘口", "小球")
) STRICT;
```

## BUILD_FINAL

```yaml metadata
name: BUILD_FINAL
table: "球队基本情况"
load_conn: "duckdb:"
load_before_sql:
  - INSTALL sqlite
  - "ATTACH 'data/.build/build.db' AS DB (TYPE SQLITE)"
  - USE DB
load_validation:
  - type: throw_if_empty
    sql: "SELECT 1 FROM read_json_auto('{file}') HAVING COUNT(DISTINCT endpoint_key) = 20 AND SUM(CASE WHEN state = 'failed' THEN 1 ELSE 0 END) = 0"
    msg: "Input JSONL failed 20-endpoint completeness or contains failed endpoint state!"
    active: true
load_sql: build_final_direct
load_after_sql:
  - USE memory
  - DETACH DB
rows_sql: SELECT COUNT(*) AS nrows FROM DB."球队基本情况"
active: true
```

```sql
-- build_final_direct
USE DB;
CREATE TEMP TABLE endpoint_payload AS
SELECT
  match_id,
  endpoint_key,
  content_type,
  coalesce(content, '') AS content,
  coalesce(chars, length(coalesce(content, ''))) AS chars,
  coalesce(raw_sha256, sha256) AS raw_sha256,
  sha256,
  coalesce(source_url, '') AS source_url,
  fetched_at,
  coalesce(status, 0) AS status,
  state,
  empty_state
FROM read_json_auto('{file}');

CREATE TEMP TABLE match_meta AS
WITH all_lines AS (
  SELECT
    unnest(range(1, len(lines_arr) + 1)) AS ln,
    trim(replace(unnest(lines_arr), chr(13), '')) AS raw_line,
    list_transform(
      string_split(trim(trim(replace(unnest(lines_arr), chr(13), '')), '|'), '|'),
      lambda x: trim(x, ' ' || chr(9))
    ) AS f
  FROM (
    SELECT string_split(content, chr(10)) AS lines_arr
    FROM read_text('data/{YYYY-MM-DD}/meta.md')
  ) src
),
hdr AS (
  SELECT
    ln AS hdr_ln,
    list_position(f, '场次编号') AS idx_no,
    coalesce(nullif(list_position(f, '比赛 ID'), 0), list_position(f, '比赛ID')) AS idx_id,
    list_position(f, '联赛') AS idx_lg,
    list_position(f, '主队') AS idx_home,
    list_position(f, '客队') AS idx_away,
    coalesce(nullif(list_position(f, '开球时间'), 0), list_position(f, '开球时间（北京时间）')) AS idx_ko
  FROM all_lines
  WHERE raw_line LIKE '|%'
    AND coalesce(list_position(f, '场次编号'), 0) > 0
    AND (coalesce(list_position(f, '比赛 ID'), 0) > 0 OR coalesce(list_position(f, '比赛ID'), 0) > 0)
    AND coalesce(list_position(f, '联赛'), 0) > 0
    AND coalesce(list_position(f, '主队'), 0) > 0
    AND coalesce(list_position(f, '客队'), 0) > 0
    AND (coalesce(list_position(f, '开球时间'), 0) > 0 OR coalesce(list_position(f, '开球时间（北京时间）'), 0) > 0)
  ORDER BY ln
  LIMIT 1
),
table_end AS (
  SELECT coalesce(
    (SELECT min(a.ln) FROM all_lines a CROSS JOIN hdr h WHERE a.ln > h.hdr_ln AND a.raw_line NOT LIKE '|%'),
    999999999
  ) AS end_ln
),
aligned AS (
  SELECT
    r.f[h.idx_id] AS match_id,
    '{YYYY-MM-DD}' AS sales_date,
    r.f[h.idx_no] AS match_no,
    r.f[h.idx_lg] AS league,
    r.f[h.idx_home] AS home_team,
    r.f[h.idx_away] AS away_team,
    r.f[h.idx_ko] AS kickoff_at,
    'data/{YYYY-MM-DD}/meta.md' AS source
  FROM all_lines r
  CROSS JOIN hdr h
  CROSS JOIN table_end t
  WHERE r.raw_line LIKE '|%'
    AND r.ln > h.hdr_ln
    AND r.ln < t.end_ln
    AND len(r.f) >= greatest(h.idx_no, h.idx_id, h.idx_lg, h.idx_home, h.idx_away, h.idx_ko)
    AND r.f[h.idx_id] NOT LIKE ':%'
    AND r.f[h.idx_id] NOT LIKE '-%'
)
SELECT * FROM aligned
WHERE match_id = (SELECT match_id FROM endpoint_payload LIMIT 1);

CREATE TEMP TABLE euro_snapshot AS
WITH raw AS (
  SELECT
    match_id,
    content
  FROM endpoint_payload
  WHERE endpoint_key = '1x2d.js'
),
js AS (
  SELECT
    match_id,
    regexp_extract(content, 'var game=Array\((.*?)\);', 1) AS game_array
  FROM raw
),
game_rows AS (
  SELECT
    match_id,
    unnest(regexp_extract_all(game_array, '"([^"]*)"', 1)) AS row
  FROM js
),
fields AS (
  SELECT
    match_id,
    string_split(row, '|') AS f
  FROM game_rows
),
snapshots AS (
  SELECT
    match_id,
    (f[1])::INTEGER AS cid,
    f[2] AS record_id,
    f[3] AS bookmaker,
    (f[4])::DOUBLE AS initial_home,
    (f[5])::DOUBLE AS initial_draw,
    (f[6])::DOUBLE AS initial_away,
    (f[7])::DOUBLE AS initial_prob_home,
    (f[8])::DOUBLE AS initial_prob_draw,
    (f[9])::DOUBLE AS initial_prob_away,
    (f[10])::DOUBLE AS initial_return,
    (f[11])::DOUBLE AS latest_home,
    (f[12])::DOUBLE AS latest_draw,
    (f[13])::DOUBLE AS latest_away,
    (f[14])::DOUBLE AS latest_prob_home,
    (f[15])::DOUBLE AS latest_prob_draw,
    (f[16])::DOUBLE AS latest_prob_away,
    (f[17])::DOUBLE AS latest_return,
    trim(f[21]) AS source_time,
    f[22] AS alias
  FROM fields
  WHERE (f[1])::INTEGER IN (80, 545, 281, 90, 177, 432, 115, 82, 81, 104, 255, 110, 2, 474, 649, 800, 482, 386, 826, 16, 1129)
)
SELECT
  match_id, cid, bookmaker, record_id,
  initial_home, initial_draw, initial_away,
  initial_prob_home, initial_prob_draw, initial_prob_away, initial_return,
  latest_home, latest_draw, latest_away,
  latest_prob_home, latest_prob_draw, latest_prob_away, latest_return,
  source_time, alias
FROM snapshots;

CREATE TEMP TABLE euro_history AS
WITH raw AS (
  SELECT
    match_id,
    content
  FROM endpoint_payload
  WHERE endpoint_key = '1x2d.js'
),
js AS (
  SELECT
    match_id,
    regexp_extract(content, 'var gameDetail=Array\((.*?)\);', 1) AS detail_array
  FROM raw
),
detail_rows AS (
  SELECT
    match_id,
    unnest(regexp_extract_all(detail_array, '"([^"]*)"', 1)) AS row
  FROM js
),
detail_parts AS (
  SELECT
    match_id,
    string_split(row, '^') AS p
  FROM detail_rows
),
segments AS (
  SELECT
    match_id,
    p[1] AS record_id,
    string_split(p[2], ';') AS segs,
    len(string_split(p[2], ';')) AS n
  FROM detail_parts
  WHERE length(trim(p[2])) > 0
),
segment_rows AS (
  SELECT
    match_id,
    record_id,
    i,
    list_extract(segs, i) AS seg
  FROM segments,
  generate_series(1, n) AS t(i)
  WHERE length(trim(list_extract(segs, i))) > 0
),
fields AS (
  SELECT
    match_id,
    record_id,
    i - 1 AS source_index,
    string_split(seg, '|') AS f
  FROM segment_rows
),
history AS (
  SELECT
    f.match_id,
    s.cid,
    f.record_id,
    f.source_index,
    trim(f.f[4]) AS ts_local,
    (f.f[8] || '-' || trim(f.f[4])) AS ts_iso,
    (f.f[8])::INTEGER AS year,
    (f.f[1])::DOUBLE AS home,
    (f.f[2])::DOUBLE AS draw,
    (f.f[3])::DOUBLE AS away,
    (f.f[5])::DOUBLE AS kelly_home,
    (f.f[6])::DOUBLE AS kelly_draw,
    (f.f[7])::DOUBLE AS kelly_away
  FROM fields f
  JOIN euro_snapshot s
    ON s.match_id = f.match_id
   AND s.record_id = f.record_id
)
SELECT
  match_id, cid, record_id, source_index, ts_local, ts_iso, year,
  home, draw, away, kelly_home, kelly_draw, kelly_away
FROM history;

CREATE TEMP TABLE asian_odds AS
WITH raw AS (
  SELECT
    match_id,
    content
  FROM endpoint_payload
  WHERE endpoint_key = 'asian_odds.html'
),
companies AS (
  SELECT
    match_id,
    unnest(json_extract(json_extract(content, '$.companies'), '$[*]')) AS company
  FROM raw
),
details AS (
  SELECT
    match_id,
    company,
    unnest(json_extract(company, '$.details[*]')) AS detail
  FROM companies
),
parsed AS (
  SELECT
    match_id,
    (company->>'companyId')::INTEGER AS company_id,
    CASE (company->>'companyId')::INTEGER
      WHEN 1 THEN '澳彩'
      WHEN 3 THEN '皇冠'
      WHEN 8 THEN 'Bet365'
      WHEN 12 THEN '易胜博'
      WHEN 42 THEN '188Bet'
      WHEN 47 THEN '平博'
      WHEN 48 THEN '香港马会'
    END AS bookmaker,
    (detail->>'oddsId')::INTEGER AS odds_id,
    coalesce((detail->>'num')::INTEGER, 1) AS line_num,
    (detail->>'firstHomeOdds')::DOUBLE AS first_home,
    coalesce((detail->>'firstDrawOdds')::DOUBLE, 0.0) AS first_line,
    (detail->>'firstAwayOdds')::DOUBLE AS first_away,
    (detail->>'homeOdds')::DOUBLE AS home,
    coalesce((detail->>'drawOdds')::DOUBLE, 0.0) AS line,
    (detail->>'awayOdds')::DOUBLE AS away,
    (detail->>'modifyTime')::BIGINT AS modify_ts,
    strftime(to_timestamp((detail->>'modifyTime')::BIGINT) AT TIME ZONE 'Asia/Shanghai', '%Y-%m-%d %H:%M') AS modify_iso
  FROM details
  WHERE (company->>'companyId')::INTEGER IN (1, 3, 8, 12, 42, 47, 48)
    AND coalesce((detail->>'num')::INTEGER, 1) = 1
)
SELECT
  match_id, company_id, bookmaker, odds_id, line_num,
  first_home, first_line, first_away, home, line, away,
  modify_ts, modify_iso
FROM parsed;

CREATE TEMP TABLE over_under AS
WITH raw AS (
  SELECT
    match_id,
    content
  FROM endpoint_payload
  WHERE endpoint_key = 'over_under.html'
),
companies AS (
  SELECT
    match_id,
    unnest(json_extract(json_extract(content, '$.companies'), '$[*]')) AS company
  FROM raw
),
details AS (
  SELECT
    match_id,
    company,
    unnest(json_extract(company, '$.details[*]')) AS detail
  FROM companies
),
parsed AS (
  SELECT
    match_id,
    (company->>'companyId')::INTEGER AS company_id,
    CASE (company->>'companyId')::INTEGER
      WHEN 1 THEN '澳彩'
      WHEN 3 THEN '皇冠'
      WHEN 8 THEN 'Bet365'
      WHEN 12 THEN '易胜博'
      WHEN 42 THEN '188Bet'
      WHEN 47 THEN '平博'
      WHEN 48 THEN '香港马会'
    END AS bookmaker,
    (detail->>'oddsId')::INTEGER AS odds_id,
    coalesce((detail->>'num')::INTEGER, 1) AS line_num,
    (detail->>'firstHomeOdds')::DOUBLE AS first_over,
    (detail->>'firstDrawOdds')::DOUBLE AS first_line,
    (detail->>'firstAwayOdds')::DOUBLE AS first_under,
    (detail->>'homeOdds')::DOUBLE AS over,
    (detail->>'drawOdds')::DOUBLE AS line,
    (detail->>'awayOdds')::DOUBLE AS under,
    (detail->>'modifyTime')::BIGINT AS modify_ts,
    strftime(to_timestamp((detail->>'modifyTime')::BIGINT) AT TIME ZONE 'Asia/Shanghai', '%Y-%m-%d %H:%M') AS modify_iso
  FROM details
  WHERE (company->>'companyId')::INTEGER IN (1, 3, 8, 12, 42, 47, 48)
    AND coalesce((detail->>'num')::INTEGER, 1) = 1
)
SELECT
  match_id, company_id, bookmaker, odds_id, line_num,
  first_over, first_line, first_under, over, line, under,
  modify_ts, modify_iso
FROM parsed;

CREATE TEMP TABLE bookmaker_slots AS
WITH payload AS (
  SELECT match_id, endpoint_key, state
  FROM endpoint_payload
),
matches AS (
  SELECT DISTINCT match_id FROM payload
),
roster(bookmaker, euro_cid, ah_cid, ou_cid) AS (
  VALUES
    ('澳彩', 80, 1, 1),
    ('皇冠', 545, 3, 3),
    ('Bet365', 281, 8, 8),
    ('易胜博', 90, 12, 12),
    ('平博', 177, 47, 47),
    ('香港马会', 432, 48, 48),
    ('188Bet', NULL, 42, 42),
    ('威廉希尔', 115, NULL, NULL),
    ('立博', 82, NULL, NULL),
    ('伟德', 81, NULL, NULL),
    ('Interwetten', 104, NULL, NULL),
    ('Bwin', 255, NULL, NULL),
    ('SNAI', 110, NULL, NULL),
    ('必发', 2, NULL, NULL),
    ('利记', 474, NULL, NULL),
    ('沙巴', 649, NULL, NULL),
    ('Marathon', 800, NULL, NULL),
    ('Betway', 482, NULL, NULL),
    ('Unibet', 386, NULL, NULL),
    ('Paddy Power', 826, NULL, NULL),
    ('10Bet', 16, NULL, NULL),
    ('中国体彩', 1129, NULL, NULL)
),
slots AS (
  SELECT
    m.match_id,
    r.bookmaker,
    r.euro_cid,
    r.ah_cid,
    r.ou_cid,
    CASE
      WHEN r.ah_cid IS NULL THEN 'not_offered'
      WHEN EXISTS (
        SELECT 1 FROM payload p
        WHERE p.match_id = m.match_id
          AND p.endpoint_key = 'ah_' || r.ah_cid || '.html'
          AND p.state = 'ok'
      ) THEN 'supported'
      ELSE 'not_offered'
    END AS ah_status,
    CASE
      WHEN r.ou_cid IS NULL THEN 'not_offered'
      WHEN EXISTS (
        SELECT 1 FROM payload p
        WHERE p.match_id = m.match_id
          AND p.endpoint_key = 'ou_' || r.ou_cid || '.html'
          AND p.state = 'ok'
      ) THEN 'supported'
      ELSE 'not_offered'
    END AS ou_status,
    CASE
      WHEN r.euro_cid IS NULL THEN 'not_offered'
      WHEN EXISTS (
        SELECT 1 FROM euro_snapshot e
        WHERE e.match_id = m.match_id
          AND e.cid = r.euro_cid
      ) THEN 'supported'
      ELSE 'not_offered'
    END AS eu_status,
    r.bookmaker AS source_label,
    'euro_cid=' || coalesce(CAST(r.euro_cid AS VARCHAR), 'none')
      || '; ah=' || coalesce(CAST(r.ah_cid AS VARCHAR), 'none')
      || '; ou=' || coalesce(CAST(r.ou_cid AS VARCHAR), 'none')
      AS evidence
  FROM matches m
  CROSS JOIN roster r
)
SELECT
  match_id, bookmaker, euro_cid, ah_cid, ou_cid,
  ah_status, ou_status, eu_status, source_label, evidence
FROM slots;

CREATE TEMP TABLE ah_history AS
WITH endpoints AS (
  SELECT
    match_id,
    endpoint_key,
    content
  FROM endpoint_payload
  WHERE endpoint_key LIKE 'ah_%'
),
matches AS (
  SELECT
    match_id,
    endpoint_key,
    unnest(regexp_extract_all(content, '\|\s*(?:即|早)\s*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|', 0)) AS record
  FROM endpoints
),
fields AS (
  SELECT
    match_id,
    endpoint_key,
    row_number() OVER (PARTITION BY endpoint_key) - 1 AS source_index,
    string_split(record, '|') AS f
  FROM matches
),
parsed AS (
  SELECT
    match_id,
    endpoint_key,
    CASE endpoint_key
      WHEN 'ah_1.html' THEN 1
      WHEN 'ah_3.html' THEN 3
      WHEN 'ah_8.html' THEN 8
      WHEN 'ah_12.html' THEN 12
      WHEN 'ah_42.html' THEN 42
      WHEN 'ah_47.html' THEN 47
      WHEN 'ah_48.html' THEN 48
    END AS company_id,
    source_index,
    trim(f[2]) AS status,
    (trim(f[3]))::DOUBLE AS home,
    trim(f[4]) AS line_text,
    (trim(f[5]))::DOUBLE AS away,
    trim(f[6]) AS ts_local,
    CAST(
      CASE
        WHEN CAST(substr(coalesce((SELECT kickoff_at FROM match_meta LIMIT 1), '{YYYY-MM-DD}'), 6, 2) AS INTEGER) <= 2
          AND CAST(substr(trim(f[6]), 1, 2) AS INTEGER) >= 11
          THEN CAST(substr(coalesce((SELECT kickoff_at FROM match_meta LIMIT 1), '{YYYY-MM-DD}'), 1, 4) AS INTEGER) - 1
        WHEN CAST(substr(coalesce((SELECT kickoff_at FROM match_meta LIMIT 1), '{YYYY-MM-DD}'), 6, 2) AS INTEGER) >= 11
          AND CAST(substr(trim(f[6]), 1, 2) AS INTEGER) <= 2
          THEN CAST(substr(coalesce((SELECT kickoff_at FROM match_meta LIMIT 1), '{YYYY-MM-DD}'), 1, 4) AS INTEGER) + 1
        ELSE CAST(substr(coalesce((SELECT kickoff_at FROM match_meta LIMIT 1), '{YYYY-MM-DD}'), 1, 4) AS INTEGER)
      END
    AS VARCHAR) || '-' || trim(f[6]) AS ts_iso
  FROM fields
)
SELECT
  match_id, endpoint_key, company_id, source_index, status,
  home, line_text, away, ts_local, ts_iso
FROM parsed;

CREATE TEMP TABLE ou_history AS
WITH endpoints AS (
  SELECT
    match_id,
    endpoint_key,
    content
  FROM endpoint_payload
  WHERE endpoint_key LIKE 'ou_%'
),
matches AS (
  SELECT
    match_id,
    endpoint_key,
    unnest(regexp_extract_all(content, '\|\s*(?:即|早)\s*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|', 0)) AS record
  FROM endpoints
),
fields AS (
  SELECT
    match_id,
    endpoint_key,
    row_number() OVER (PARTITION BY endpoint_key) - 1 AS source_index,
    string_split(record, '|') AS f
  FROM matches
),
parsed AS (
  SELECT
    match_id,
    endpoint_key,
    CASE endpoint_key
      WHEN 'ou_1.html' THEN 1
      WHEN 'ou_3.html' THEN 3
      WHEN 'ou_8.html' THEN 8
      WHEN 'ou_12.html' THEN 12
      WHEN 'ou_42.html' THEN 42
      WHEN 'ou_47.html' THEN 47
      WHEN 'ou_48.html' THEN 48
    END AS company_id,
    source_index,
    trim(f[2]) AS status,
    (trim(f[3]))::DOUBLE AS over,
    trim(f[4]) AS line_text,
    (trim(f[5]))::DOUBLE AS under,
    trim(f[6]) AS ts_local,
    CAST(
      CASE
        WHEN CAST(substr(coalesce((SELECT kickoff_at FROM match_meta LIMIT 1), '{YYYY-MM-DD}'), 6, 2) AS INTEGER) <= 2
          AND CAST(substr(trim(f[6]), 1, 2) AS INTEGER) >= 11
          THEN CAST(substr(coalesce((SELECT kickoff_at FROM match_meta LIMIT 1), '{YYYY-MM-DD}'), 1, 4) AS INTEGER) - 1
        WHEN CAST(substr(coalesce((SELECT kickoff_at FROM match_meta LIMIT 1), '{YYYY-MM-DD}'), 6, 2) AS INTEGER) >= 11
          AND CAST(substr(trim(f[6]), 1, 2) AS INTEGER) <= 2
          THEN CAST(substr(coalesce((SELECT kickoff_at FROM match_meta LIMIT 1), '{YYYY-MM-DD}'), 1, 4) AS INTEGER) + 1
        ELSE CAST(substr(coalesce((SELECT kickoff_at FROM match_meta LIMIT 1), '{YYYY-MM-DD}'), 1, 4) AS INTEGER)
      END
    AS VARCHAR) || '-' || trim(f[6]) AS ts_iso
  FROM fields
)
SELECT
  match_id, endpoint_key, company_id, source_index, status,
  over, line_text, under, ts_local, ts_iso
FROM parsed;

CREATE TEMP TABLE injury AS
WITH raw AS (
  SELECT
    match_id,
    content
  FROM endpoint_payload
  WHERE endpoint_key = 'odds.html'
),
lineup_json AS (
  SELECT
    match_id,
    regexp_extract(content, '(?s)var lineupObj\s*=\s*(\{.*?\});', 1) AS lineup
  FROM raw
),
injuries AS (
  SELECT
    match_id,
    'home' AS side,
    unnest(json_extract(lineup, '$.lineup.homeInjury[*]')) AS player
  FROM lineup_json
  UNION ALL
  SELECT
    match_id,
    'away' AS side,
    unnest(json_extract(lineup, '$.lineup.guestInjury[*]')) AS player
  FROM lineup_json
),
parsed AS (
  SELECT
    match_id,
    side,
    row_number() OVER (PARTITION BY side) - 1 AS source_index,
    coalesce(trim(player->>'number', '"'), '') AS number,
    coalesce(trim(player->>'name', '"'), '') AS name,
    coalesce(trim(player->>'Id', '"'), '') AS player_id,
    coalesce(trim(player->>'pos', '"'), '') AS position,
    coalesce(trim(player->>'injuryReson', '"'), '') AS injury_reason,
    coalesce((player->>'captainType')::INTEGER, 0) AS captain_type,
    coalesce((player->>'playerKind')::INTEGER, 0) AS player_kind
  FROM injuries
)
SELECT
  match_id, side, source_index, number, name, player_id,
  position, injury_reason, captain_type, player_kind, 'odds.html' AS source_endpoint
FROM parsed;

CREATE TEMP TABLE lineup AS
WITH raw AS (
  SELECT
    match_id,
    content
  FROM endpoint_payload
  WHERE endpoint_key = 'odds.html'
),
lineup_json AS (
  SELECT
    match_id,
    try_cast(regexp_extract(content, '(?s)var lineupObj\s*=\s*(\{.*?\});', 1) AS JSON) AS lineup
  FROM raw
),
rosters AS (
  SELECT
    match_id,
    'home' AS side,
    'starter' AS role,
    unnest(json_extract(lineup, '$.lineup.homePlayerList[*]')) AS player,
    coalesce(json_extract_string(lineup, '$.lineup.homeFormation'), '') AS formation
  FROM lineup_json
  UNION ALL
  SELECT
    match_id,
    'home' AS side,
    'bench' AS role,
    unnest(json_extract(lineup, '$.lineup.homeBakPlayerList[*]')) AS player,
    coalesce(json_extract_string(lineup, '$.lineup.homeFormation'), '') AS formation
  FROM lineup_json
  UNION ALL
  SELECT
    match_id,
    'away' AS side,
    'starter' AS role,
    unnest(json_extract(lineup, '$.lineup.guestPlayerList[*]')) AS player,
    coalesce(json_extract_string(lineup, '$.lineup.guestFormation'), '') AS formation
  FROM lineup_json
  UNION ALL
  SELECT
    match_id,
    'away' AS side,
    'bench' AS role,
    unnest(json_extract(lineup, '$.lineup.guestBakPlayerList[*]')) AS player,
    coalesce(json_extract_string(lineup, '$.lineup.guestFormation'), '') AS formation
  FROM lineup_json
),
parsed AS (
  SELECT
    match_id,
    side,
    role,
    row_number() OVER (PARTITION BY side, role) - 1 AS source_index,
    coalesce(trim(player->>'number', '"'), '') AS number,
    coalesce(trim(player->>'name', '"'), '') AS name,
    coalesce(trim(player->>'Id', '"'), '') AS player_id,
    coalesce(trim(player->>'pos', '"'), '') AS position,
    formation
  FROM rosters
)
SELECT
  match_id, side, role, source_index, number, name, player_id,
  position, formation, 'odds.html' AS source_endpoint
FROM parsed;

CREATE TEMP TABLE team_stats AS
WITH raw AS (
  SELECT
    content
  FROM endpoint_payload
  WHERE endpoint_key = 'analysis.html'
),
j AS (
  SELECT
    regexp_extract(content, '(?s)var jsonData\s*=\s*(\{.*?\});', 1) AS s
  FROM raw
),
raw_analy AS (
  SELECT
    content
  FROM endpoint_payload
  WHERE endpoint_key = 'analy.json'
),
j_analy AS (
  SELECT
    regexp_extract(content, '(?s)var jsonData\s*=\s*(\{.*?\});', 1) AS s
  FROM raw_analy
),
features AS (
  SELECT
    unnest(json_extract(s, '$.matchFeature.features[*]')) AS feature
  FROM j
),
feature_rows AS (
  SELECT
    'matchFeature' AS section,
    'match' AS side,
    row_number() OVER (PARTITION BY feature->>'title') - 1 AS source_index,
    'matchFeature:' || coalesce(feature->>'title', 'unknown') AS item,
    e.key AS metric,
    try_cast(json_extract_string(feature, '$.' || e.key) AS DOUBLE) AS value,
    CASE
      WHEN try_cast(json_extract_string(feature, '$.' || e.key) AS DOUBLE) IS NULL
      THEN json_extract_string(feature, '$.' || e.key)
    END AS text_value
  FROM features,
  json_each(feature) e
  WHERE e.key <> 'title'
    AND (
      try_cast(feature->>'win' AS DOUBLE) IS NOT NULL
      OR try_cast(feature->>'draw' AS DOUBLE) IS NOT NULL
      OR try_cast(feature->>'loss' AS DOUBLE) IS NOT NULL
    )
),
xg_items AS (
  SELECT
    unnest(json_extract(s, '$.lastXgTechStat.itemList[*]')) AS item
  FROM j_analy
),
xg_sides AS (
  SELECT
    item,
    'home' AS side,
    json_extract(item, '$.home') AS side_obj
  FROM xg_items
  WHERE json_extract(item, '$.home') IS NOT NULL
  UNION ALL
  SELECT
    item,
    'away' AS side,
    json_extract(item, '$.away') AS side_obj
  FROM xg_items
  WHERE json_extract(item, '$.away') IS NOT NULL
),
xg_rows AS (
  SELECT
    'xg' AS section,
    side,
    row_number() OVER (PARTITION BY side) - 1 AS source_index,
    'xg' AS item,
    coalesce(item->>'kind', 'xg') AS metric,
    try_cast(side_obj->>'text' AS DOUBLE) AS value,
    nullif(trim(side_obj->>'text'), '') AS text_value
  FROM xg_sides
),
all_rows AS (
  SELECT * FROM feature_rows
  UNION ALL
  SELECT * FROM xg_rows
)
SELECT
  (SELECT match_id FROM endpoint_payload WHERE endpoint_key = 'analysis.html') AS match_id,
  section, side, item, metric, value, text_value,
  source_index,
  CASE WHEN section = 'xg' THEN 'analy.json' ELSE 'analysis.html' END AS source_endpoint
FROM all_rows
WHERE value IS NOT NULL
   OR nullif(trim(text_value), '') IS NOT NULL;

CREATE TEMP TABLE endpoint_parse_status AS
SELECT
  p.match_id,
  p.endpoint_key,
  CASE
    WHEN p.endpoint_key = '1x2d.js'
      THEN (SELECT COUNT(*) FROM euro_history h WHERE h.match_id = p.match_id)
    WHEN p.endpoint_key = 'analysis.html'
      THEN (SELECT COUNT(*) FROM team_stats t WHERE t.match_id = p.match_id AND t.source_endpoint = 'analysis.html')
    WHEN p.endpoint_key = 'odds.html'
      THEN (SELECT COUNT(*) FROM injury i WHERE i.match_id = p.match_id)
        + (SELECT COUNT(*) FROM lineup l WHERE l.match_id = p.match_id)
    WHEN p.endpoint_key = 'analy.json'
      THEN (SELECT COUNT(*) FROM team_stats t WHERE t.match_id = p.match_id AND t.source_endpoint = 'analy.json')
    WHEN p.endpoint_key LIKE 'ah_%'
      THEN (SELECT COUNT(*) FROM ah_history h WHERE h.match_id = p.match_id AND h.endpoint_key = p.endpoint_key)
    WHEN p.endpoint_key LIKE 'ou_%'
      THEN (SELECT COUNT(*) FROM ou_history h WHERE h.match_id = p.match_id AND h.endpoint_key = p.endpoint_key)
    WHEN p.endpoint_key = 'asian_odds.html'
      THEN (SELECT COUNT(*) FROM asian_odds a WHERE a.match_id = p.match_id)
    WHEN p.endpoint_key = 'over_under.html'
      THEN (SELECT COUNT(*) FROM over_under o WHERE o.match_id = p.match_id)
    ELSE 0
  END AS row_count,
  CASE
    WHEN p.state = 'failed' THEN 'unparsed'
    WHEN p.state = 'not_offered' THEN 'not_offered'
    WHEN p.endpoint_key = 'analy.json'
      AND (SELECT COUNT(*) FROM team_stats t WHERE t.match_id = p.match_id AND t.source_endpoint = 'analy.json') > 0
      THEN 'ok'
    WHEN p.endpoint_key = 'analy.json' THEN 'empty'
    WHEN p.content_type = 'empty' THEN 'empty'
    ELSE 'ok'
  END AS status,
  CASE
    WHEN p.state = 'not_offered' THEN 'declared empty state'
    WHEN p.state = 'failed' THEN 'classification failed; build gate blocks'
    WHEN p.endpoint_key = 'odds.html'
      AND (SELECT COUNT(*) FROM lineup l WHERE l.match_id = p.match_id) > 0
      THEN 'lineup_published'
    WHEN p.endpoint_key = 'odds.html' THEN 'lineup_not_published'
    WHEN p.endpoint_key = 'analy.json'
      AND (SELECT COUNT(*) FROM team_stats t WHERE t.match_id = p.match_id AND t.source_endpoint = 'analy.json') > 0
      THEN 'xg rows parsed'
    WHEN p.endpoint_key = 'analy.json'
      AND (SELECT
             (COALESCE(json_array_length(json_extract(j, '$.lastXgTechStat.itemList')), 0) > 0)
             OR (json_extract(j, '$.lastXgTechStat') IS NOT NULL
                 AND json_extract(j, '$.lastXgTechStat.itemList') IS NULL)
             FROM (SELECT TRY_CAST(regexp_extract(
                     content, '(?s)var jsonData\s*=\s*(\{.*?\});', 1
                   ) AS JSON) AS j
                   FROM endpoint_payload
                   WHERE endpoint_key = 'analy.json') src)
      THEN 'xg_parse_failed'
    WHEN p.endpoint_key = 'analy.json' THEN 'xg_not_present'
    ELSE 'derived from typed tables'
  END AS note
FROM endpoint_payload p;

-- Write only business facts into the seven final tables in the same working DB.
-- Temporary parse tables disappear with this DuckDB connection; the final SQLite file has seven tables only.
-- Fixed human order: match info -> home starters -> away starters -> home bench -> away bench -> home injuries -> away injuries.
INSERT INTO DB."球队基本情况" (
  "比赛ID", "数据类型", "联赛", "主队", "客队", "开球时间", "竞彩编号", "销售日",
  "队伍", "身份", "号码", "姓名", "位置", "伤停原因"
)
SELECT
  "比赛ID", "数据类型", "联赛", "主队", "客队", "开球时间", "竞彩编号", "销售日",
  "队伍", "身份", "号码", "姓名", "位置", "伤停原因"
FROM (
  SELECT
    m.match_id AS "比赛ID", '比赛信息' AS "数据类型", m.league AS "联赛",
    m.home_team AS "主队", m.away_team AS "客队", m.kickoff_at AS "开球时间",
    m.match_no AS "竞彩编号", m.sales_date AS "销售日",
    '比赛' AS "队伍", '比赛' AS "身份", '' AS "号码", '' AS "姓名",
    NULL AS "位置", NULL AS "伤停原因", 0 AS "sort_index"
  FROM match_meta m
  UNION ALL
  SELECT
    l.match_id, '阵容', NULL, NULL, NULL, NULL, NULL, NULL,
    CASE l.side WHEN 'home' THEN '主队' WHEN 'away' THEN '客队' ELSE '未知队伍' END,
    CASE l.role WHEN 'starter' THEN '首发' WHEN 'bench' THEN '替补' ELSE '其他身份' END,
    l.number, l.name, l.position, NULL, l.source_index
  FROM lineup l
  UNION ALL
  SELECT
    i.match_id, '伤停', NULL, NULL, NULL, NULL, NULL, NULL,
    CASE i.side WHEN 'home' THEN '主队' WHEN 'away' THEN '客队' ELSE '未知队伍' END,
    '伤停', i.number, i.name, i.position, i.injury_reason, i.source_index
  FROM injury i
) AS team_info
ORDER BY
  CASE "数据类型" WHEN '比赛信息' THEN 0 WHEN '阵容' THEN 1 ELSE 2 END,
  CASE "身份" WHEN '首发' THEN 0 WHEN '替补' THEN 1 ELSE 2 END,
  CASE "队伍" WHEN '主队' THEN 0 WHEN '客队' THEN 1 ELSE 2 END,
  "sort_index";

INSERT INTO DB."欧指" (
  "比赛ID", "机构编号", "机构",
  "初盘主胜", "初盘平局", "初盘客胜", "初盘返还率(%)",
  "最新主胜", "最新平局", "最新客胜", "最新返还率(%)", "来源端点"
)
SELECT
  e.match_id, e.cid,
  CASE e.cid
    WHEN 80 THEN '澳彩' WHEN 545 THEN '皇冠' WHEN 281 THEN 'Bet365'
    WHEN 90 THEN '易胜博' WHEN 177 THEN '平博' WHEN 432 THEN '香港马会'
    WHEN 115 THEN '威廉希尔' WHEN 82 THEN '立博' WHEN 81 THEN '伟德'
    WHEN 104 THEN 'Interwetten' WHEN 255 THEN 'Bwin' WHEN 110 THEN 'SNAI'
    WHEN 2 THEN '必发' WHEN 474 THEN '利记' WHEN 649 THEN '沙巴'
    WHEN 800 THEN '马拉松' WHEN 482 THEN '必威' WHEN 386 THEN '优胜客'
    WHEN 826 THEN 'Paddy Power' WHEN 16 THEN '10Bet' WHEN 1129 THEN '中国体彩'
    ELSE e.bookmaker
  END,
  e.initial_home, e.initial_draw, e.initial_away, e.initial_return,
  e.latest_home, e.latest_draw, e.latest_away, e.latest_return, '1x2d.js'
FROM euro_snapshot e
ORDER BY e.cid;

-- 欧指变盘 / 亚盘变盘 / 大小球变盘 去重：
-- 1) 同一分钟重复推送完全相同记录只入一条；
-- 2) 按时间升序 + 源站流逆序索引（source_index=0 为最新）还原真实时序后，折叠相邻零变动心跳推送（LAG 全报价列完全一致），100% 保留任何一跳真实赔率/盘口/水位变动。
INSERT INTO DB."欧指变盘" (
  "比赛ID", "机构编号", "机构", "变盘时间",
  "主胜赔率", "平局赔率", "客胜赔率", "凯利主胜", "凯利平局", "凯利客胜", "来源端点"
)
WITH dedup_pk AS (
  SELECT
    h.match_id,
    h.cid,
    h.ts_iso,
    h.home,
    h.draw,
    h.away,
    MIN_BY(h.kelly_home, h.source_index) AS kelly_home,
    MIN_BY(h.kelly_draw, h.source_index) AS kelly_draw,
    MIN_BY(h.kelly_away, h.source_index) AS kelly_away,
    MIN(h.source_index) AS min_source_index
  FROM euro_history h
  GROUP BY h.match_id, h.cid, h.ts_iso, h.home, h.draw, h.away
),
ordered AS (
  SELECT
    p.*,
    LAG(p.home) OVER (PARTITION BY p.match_id, p.cid ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_home,
    LAG(p.draw) OVER (PARTITION BY p.match_id, p.cid ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_draw,
    LAG(p.away) OVER (PARTITION BY p.match_id, p.cid ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_away
  FROM dedup_pk p
)
SELECT
  o.match_id, o.cid,
  CASE o.cid
    WHEN 80 THEN '澳彩' WHEN 545 THEN '皇冠' WHEN 281 THEN 'Bet365'
    WHEN 90 THEN '易胜博' WHEN 177 THEN '平博' WHEN 432 THEN '香港马会'
    WHEN 115 THEN '威廉希尔' WHEN 82 THEN '立博' WHEN 81 THEN '伟德'
    WHEN 104 THEN 'Interwetten' WHEN 255 THEN 'Bwin' WHEN 110 THEN 'SNAI'
    WHEN 2 THEN '必发' WHEN 474 THEN '利记' WHEN 649 THEN '沙巴'
    WHEN 800 THEN '马拉松' WHEN 482 THEN '必威' WHEN 386 THEN '优胜客'
    WHEN 826 THEN 'Paddy Power' WHEN 16 THEN '10Bet' WHEN 1129 THEN '中国体彩'
    ELSE CAST(o.cid AS VARCHAR)
  END,
  o.ts_iso, o.home, o.draw, o.away,
  o.kelly_home, o.kelly_draw, o.kelly_away, '1x2d.js'
FROM ordered o
WHERE o.prev_home IS NULL
   OR o.home <> o.prev_home
   OR o.draw <> o.prev_draw
   OR o.away <> o.prev_away
ORDER BY o.cid, o.ts_iso ASC, o.min_source_index DESC;

INSERT INTO DB."亚盘" (
  "比赛ID", "机构编号", "机构",
  "初盘主水", "初盘盘口", "初盘客水", "最新主水", "最新盘口", "最新客水", "更新时间"
)
WITH ranked AS (
  SELECT a.*,
         row_number() OVER (
           PARTITION BY a.match_id, a.company_id
           ORDER BY a.line_num ASC, a.modify_ts DESC, a.odds_id DESC
         ) AS rn_main
  FROM asian_odds a
  WHERE a.first_home IS NOT NULL
    AND a.first_line IS NOT NULL
    AND a.first_away IS NOT NULL
    AND a.home IS NOT NULL
    AND a.line IS NOT NULL
    AND a.away IS NOT NULL
)
SELECT
  r.match_id, r.company_id, r.bookmaker,
  r.first_home, r.first_line, r.first_away,
  r.home, r.line, r.away, r.modify_iso
FROM ranked r
WHERE r.rn_main = 1
ORDER BY r.company_id;

INSERT INTO DB."亚盘变盘" (
  "比赛ID", "机构编号", "机构", "状态", "变盘时间", "主水", "盘口", "客水"
)
WITH dedup_pk AS (
  SELECT
    h.match_id,
    h.company_id,
    h.ts_iso,
    h.home,
    h.line_text,
    h.away,
    MIN_BY(h.status, h.source_index) AS status,
    MIN(h.source_index) AS min_source_index
  FROM ah_history h
  GROUP BY h.match_id, h.company_id, h.ts_iso, h.home, h.line_text, h.away
),
ordered AS (
  SELECT
    p.*,
    LAG(p.status) OVER (PARTITION BY p.match_id, p.company_id ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_status,
    LAG(p.home) OVER (PARTITION BY p.match_id, p.company_id ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_home,
    LAG(p.line_text) OVER (PARTITION BY p.match_id, p.company_id ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_line_text,
    LAG(p.away) OVER (PARTITION BY p.match_id, p.company_id ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_away
  FROM dedup_pk p
)
SELECT
  o.match_id, o.company_id,
  CASE o.company_id WHEN 1 THEN '澳彩' WHEN 3 THEN '皇冠' WHEN 8 THEN 'Bet365' WHEN 12 THEN '易胜博' WHEN 42 THEN '188Bet' WHEN 47 THEN '平博' WHEN 48 THEN '香港马会' ELSE CAST(o.company_id AS VARCHAR) END,
  o.status, o.ts_iso, o.home, o.line_text, o.away
FROM ordered o
WHERE o.prev_home IS NULL
   OR o.status <> o.prev_status
   OR o.home <> o.prev_home
   OR coalesce(o.line_text, '') <> coalesce(o.prev_line_text, '')
   OR o.away <> o.prev_away
ORDER BY o.company_id, o.ts_iso ASC, o.min_source_index DESC;

INSERT INTO DB."大小球" (
  "比赛ID", "机构编号", "机构",
  "初盘大球", "初盘盘口", "初盘小球", "最新大球", "最新盘口", "最新小球", "更新时间"
)
WITH ranked AS (
  SELECT o.*,
         row_number() OVER (
           PARTITION BY o.match_id, o.company_id
           ORDER BY o.line_num ASC, o.modify_ts DESC, o.odds_id DESC
         ) AS rn_main
  FROM over_under o
  WHERE o.first_over IS NOT NULL
    AND o.first_line IS NOT NULL
    AND o.first_under IS NOT NULL
    AND o."over" IS NOT NULL
    AND o.line IS NOT NULL
    AND o."under" IS NOT NULL
)
SELECT
  r.match_id, r.company_id, r.bookmaker,
  r.first_over, r.first_line, r.first_under,
  r."over", r.line, r."under", r.modify_iso
FROM ranked r
WHERE r.rn_main = 1
ORDER BY r.company_id;

INSERT INTO DB."大小球变盘" (
  "比赛ID", "机构编号", "机构", "状态", "变盘时间", "大球", "盘口", "小球"
)
WITH dedup_pk AS (
  SELECT
    h.match_id,
    h.company_id,
    h.ts_iso,
    h."over",
    h.line_text,
    h."under",
    MIN_BY(h.status, h.source_index) AS status,
    MIN(h.source_index) AS min_source_index
  FROM ou_history h
  GROUP BY h.match_id, h.company_id, h.ts_iso, h."over", h.line_text, h."under"
),
ordered AS (
  SELECT
    p.*,
    LAG(p.status) OVER (PARTITION BY p.match_id, p.company_id ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_status,
    LAG(p."over") OVER (PARTITION BY p.match_id, p.company_id ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_over,
    LAG(p.line_text) OVER (PARTITION BY p.match_id, p.company_id ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_line_text,
    LAG(p."under") OVER (PARTITION BY p.match_id, p.company_id ORDER BY p.ts_iso ASC, p.min_source_index DESC) AS prev_under
  FROM dedup_pk p
)
SELECT
  o.match_id, o.company_id,
  CASE o.company_id WHEN 1 THEN '澳彩' WHEN 3 THEN '皇冠' WHEN 8 THEN 'Bet365' WHEN 12 THEN '易胜博' WHEN 42 THEN '188Bet' WHEN 47 THEN '平博' WHEN 48 THEN '香港马会' ELSE CAST(o.company_id AS VARCHAR) END,
  o.status, o.ts_iso, o."over", o.line_text, o."under"
FROM ordered o
WHERE o.prev_over IS NULL
   OR o.status <> o.prev_status
   OR o."over" <> o.prev_over
   OR coalesce(o.line_text, '') <> coalesce(o.prev_line_text, '')
   OR o."under" <> o.prev_under
ORDER BY o.company_id, o.ts_iso ASC, o.min_source_index DESC;
```

# GATE_FINAL

```yaml metadata
name: GATE_FINAL
description: "Data quality gate for the seven final tables."
runs_as: DATA_QUALITY
active: true
```

## FinalSevenTables

```yaml metadata
name: FinalSevenTables
description: "Seven tables, zero views, 20 data status rows, 22 bookmaker status rows."
connection: "duckdb:"
before_sql:
  - INSTALL sqlite
  - "ATTACH 'data/.build/build.db' AS DB (TYPE SQLITE)"
query: gate_final_direct
column: violations
check_only: true
after_sql:
  - USE memory
  - DETACH DB
active: true
```

```sql
-- gate_final_direct
WITH checks(gate, observed, expected) AS (
  SELECT 'final_table_total',
    (SELECT COUNT(*) FROM duckdb_tables() WHERE database_name = 'DB'), 7
  UNION ALL SELECT 'final_table_count',
    (SELECT COUNT(*) FROM duckdb_tables()
      WHERE database_name = 'DB'
        AND table_name IN ('球队基本情况', '欧指', '欧指变盘', '亚盘', '亚盘变盘', '大小球', '大小球变盘')), 7
  UNION ALL SELECT 'final_view_count',
    (SELECT COUNT(*) FROM duckdb_views() WHERE database_name = 'DB'), 0
  UNION ALL SELECT 'final_identity_match',
    CASE
      WHEN (SELECT COUNT(*) FROM DB."球队基本情况") > 0
       AND (SELECT COUNT(*) FROM DB."欧指") > 0
       AND (SELECT COUNT(*) FROM DB."欧指变盘") > 0
       AND (SELECT COUNT(*) FROM DB."亚盘") > 0
       AND (SELECT COUNT(*) FROM DB."亚盘变盘") > 0
       AND (SELECT COUNT(*) FROM DB."大小球") > 0
       AND (SELECT COUNT(*) FROM DB."大小球变盘") > 0
       AND (SELECT COUNT(DISTINCT "比赛ID") FROM (
             SELECT "比赛ID" FROM DB."球队基本情况"
             UNION ALL SELECT "比赛ID" FROM DB."欧指"
             UNION ALL SELECT "比赛ID" FROM DB."欧指变盘"
             UNION ALL SELECT "比赛ID" FROM DB."亚盘"
             UNION ALL SELECT "比赛ID" FROM DB."亚盘变盘"
             UNION ALL SELECT "比赛ID" FROM DB."大小球"
             UNION ALL SELECT "比赛ID" FROM DB."大小球变盘"
           )) = 1
      THEN 1 ELSE 0
    END, 1
  UNION ALL SELECT 'euro_rows_floor',
    CASE WHEN (SELECT COUNT(*) FROM DB."欧指") >= 18 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'euro_core_anchors',
    CASE WHEN (SELECT COUNT(DISTINCT "机构编号") FROM DB."欧指"
               WHERE "机构编号" IN (80, 545, 281, 177)) = 4 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'euro_history_rows',
    CASE WHEN (SELECT COUNT(*) FROM DB."欧指变盘") > 0 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'euro_history_sources',
    CASE WHEN (SELECT COUNT(*) FROM DB."欧指变盘" WHERE "来源端点" <> '1x2d.js') = 0
          AND (SELECT COUNT(DISTINCT "来源端点") FROM DB."欧指变盘") = 1 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'asian_rows',
    CASE WHEN (SELECT COUNT(*) FROM DB."亚盘") BETWEEN 1 AND 7
          AND (SELECT COUNT(*) FROM DB."亚盘") = (SELECT COUNT(DISTINCT "机构编号") FROM DB."亚盘") THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'asian_history_rows',
    CASE WHEN (SELECT COUNT(*) FROM DB."亚盘变盘") > 0 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'ou_rows',
    CASE WHEN (SELECT COUNT(*) FROM DB."大小球") BETWEEN 1 AND 7
          AND (SELECT COUNT(*) FROM DB."大小球") = (SELECT COUNT(DISTINCT "机构编号") FROM DB."大小球") THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'ou_history_rows',
    CASE WHEN (SELECT COUNT(*) FROM DB."大小球变盘") > 0 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'team_info_rows',
    CASE
      WHEN (SELECT COUNT(*) FROM DB."球队基本情况") =
           1
           + (SELECT COUNT(*) FROM DB."球队基本情况" WHERE "数据类型" = '阵容')
           + (SELECT COUNT(*) FROM DB."球队基本情况" WHERE "数据类型" = '伤停')
      THEN 1 ELSE 0
    END, 1
  UNION ALL SELECT 'team_info_types',
    CASE
      WHEN (SELECT COUNT(*) FROM DB."球队基本情况" WHERE "数据类型" = '比赛信息') = 1
       AND (SELECT COUNT(*) FROM DB."球队基本情况" WHERE "数据类型" NOT IN ('比赛信息', '阵容', '伤停')) = 0
      THEN 1 ELSE 0
    END, 1
)
SELECT COALESCE(SUM(CASE WHEN observed = expected THEN 0 ELSE 1 END), 0) AS violations FROM checks;
```

## FinalSingleFileRows

```yaml metadata
name: FinalSingleFileRows
description: "Pure-SQLite row, identity, and CID invariants catching DDL-only empty/partial tables locally without DuckDB network dependency."
connection: "sqlite3:data/.build/build.db"
query: gate_sqlite_final_rows
column: violations
check_only: true
active: true
```

```sql
-- gate_sqlite_final_rows
WITH checks(gate, observed, expected) AS (
  SELECT 'final_identity_match',
    CASE
      WHEN (SELECT COUNT(*) FROM "球队基本情况") > 0
       AND (SELECT COUNT(*) FROM "欧指") > 0
       AND (SELECT COUNT(*) FROM "欧指变盘") > 0
       AND (SELECT COUNT(*) FROM "亚盘") > 0
       AND (SELECT COUNT(*) FROM "亚盘变盘") > 0
       AND (SELECT COUNT(*) FROM "大小球") > 0
       AND (SELECT COUNT(*) FROM "大小球变盘") > 0
       AND (SELECT COUNT(DISTINCT "比赛ID") FROM (
             SELECT "比赛ID" FROM "球队基本情况"
             UNION ALL SELECT "比赛ID" FROM "欧指"
             UNION ALL SELECT "比赛ID" FROM "欧指变盘"
             UNION ALL SELECT "比赛ID" FROM "亚盘"
             UNION ALL SELECT "比赛ID" FROM "亚盘变盘"
             UNION ALL SELECT "比赛ID" FROM "大小球"
             UNION ALL SELECT "比赛ID" FROM "大小球变盘"
           )) = 1
      THEN 1 ELSE 0
    END, 1
  UNION ALL SELECT 'euro_rows_floor',
    CASE WHEN (SELECT COUNT(*) FROM "欧指") >= 18 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'euro_core_anchors',
    CASE WHEN (SELECT COUNT(DISTINCT "机构编号") FROM "欧指"
               WHERE "机构编号" IN (80, 545, 281, 177)) = 4 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'euro_history_rows',
    CASE WHEN (SELECT COUNT(*) FROM "欧指变盘") > 0 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'euro_history_sources',
    CASE WHEN (SELECT COUNT(*) FROM "欧指变盘" WHERE "来源端点" <> '1x2d.js') = 0
          AND (SELECT COUNT(DISTINCT "来源端点") FROM "欧指变盘") = 1 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'asian_rows',
    CASE WHEN (SELECT COUNT(*) FROM "亚盘") BETWEEN 1 AND 7
          AND (SELECT COUNT(*) FROM "亚盘") = (SELECT COUNT(DISTINCT "机构编号") FROM "亚盘") THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'asian_history_rows',
    CASE WHEN (SELECT COUNT(*) FROM "亚盘变盘") > 0 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'ou_rows',
    CASE WHEN (SELECT COUNT(*) FROM "大小球") BETWEEN 1 AND 7
          AND (SELECT COUNT(*) FROM "大小球") = (SELECT COUNT(DISTINCT "机构编号") FROM "大小球") THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'ou_history_rows',
    CASE WHEN (SELECT COUNT(*) FROM "大小球变盘") > 0 THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'team_info_rows',
    CASE
      WHEN (SELECT COUNT(*) FROM "球队基本情况") =
           1
           + (SELECT COUNT(*) FROM "球队基本情况" WHERE "数据类型" = '阵容')
           + (SELECT COUNT(*) FROM "球队基本情况" WHERE "数据类型" = '伤停')
      THEN 1 ELSE 0
    END, 1
  UNION ALL SELECT 'team_info_types',
    CASE
      WHEN (SELECT COUNT(*) FROM "球队基本情况" WHERE "数据类型" = '比赛信息') = 1
       AND (SELECT COUNT(*) FROM "球队基本情况" WHERE "数据类型" NOT IN ('比赛信息', '阵容', '伤停')) = 0
      THEN 1 ELSE 0
    END, 1
  UNION ALL SELECT 'team_info_cols',
    CASE WHEN (SELECT COUNT(*) FROM pragma_table_info('球队基本情况')) = 14 THEN 1 ELSE 0 END, 1
)
SELECT COALESCE(SUM(CASE WHEN observed = expected THEN 0 ELSE 1 END), 0) AS violations FROM checks;
```

## FinalSingleFileJournal

```yaml metadata
name: FinalSingleFileJournal
description: "MUST run LAST: checkpoint WAL, enforce single-file DELETE journal mode (countering etlx sqlite3 WAL init hook), and verify sqlite_master table/view counts plus integrity_check=ok."
connection: "sqlite3:data/.build/build.db"
before_sql:
  - "PRAGMA wal_checkpoint(TRUNCATE)"
  - "PRAGMA journal_mode = DELETE"
query: gate_sqlite_single_file
column: violations
check_only: true
active: true
```

```sql
-- gate_sqlite_single_file
WITH checks(gate, observed, expected) AS (
  SELECT 'sqlite_table_total',
    (SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'), 7
  UNION ALL SELECT 'sqlite_table_count',
    (SELECT COUNT(*) FROM sqlite_master
      WHERE type = 'table'
        AND name IN ('球队基本情况', '欧指', '欧指变盘', '亚盘', '亚盘变盘', '大小球', '大小球变盘')), 7
  UNION ALL SELECT 'sqlite_view_count',
    (SELECT COUNT(*) FROM sqlite_master WHERE type = 'view'), 0
  UNION ALL SELECT 'sqlite_journal_mode',
    CASE WHEN lower((SELECT journal_mode FROM pragma_journal_mode)) = 'delete' THEN 1 ELSE 0 END, 1
  UNION ALL SELECT 'sqlite_integrity_check',
    CASE WHEN lower((SELECT integrity_check FROM pragma_integrity_check LIMIT 1)) = 'ok' THEN 1 ELSE 0 END, 1
)
SELECT COALESCE(SUM(CASE WHEN observed = expected THEN 0 ELSE 1 END), 0) AS violations FROM checks;
```
