---
name: deep-analysis
description: "深度分析技能：通过 EvoOntology 只读看数，按 10 步完成胜平负、让球与大小球推演，写【图谱认知基因】与【四维认知契约卡】，分片直写 cards/{matchId}.yaml 并回传紧凑指针回执。用于「深度分析」「分析这场比赛」「详细看看」或赛程索引与进货之后。不抓取、不落库、不写共享总卷宗 meta.md、不排版交付表。"
metadata: { "emoji": "📊" }
---
# 深度分析（deep-analysis · Stage 2 Worker 单次直读总手册）

> **分析入口**：阶段 2 Worker（`N<=2` 直推、`N>=3` 子代理）入口，含压缩 SQL 与 `card_version: 3` Schema；公式、条件、战法按工位 3 读 Wiki 正文，入口摘要不替代。`references/01..03` 按题查，不全读；禁读 `mcp/*/*.json`、`recommendation/SKILL.md`。**禁触碰共享总卷宗 `meta.md`（或历史旧日 `journal.md`）或提前 `finish_ontology_task`；无条件禁用 `send_message` 联络主会话/其他代理。Worker 第10步定稿后直接全量写完整卡至专属 `data/{销售日}/cards/{matchId}.yaml`（`state: "ready_to_seal"`，免双抄，目标 `~14 KB`），最终仅回传 `< 2 KB` 指针，禁刷整卡；单场预算 $\le 22$（常规 `16~20`），证据不足须补齐并说明超预算**。

## 运行指挥台

| 状态 | 动作与过门条件 | 失败动作 |
|---|---|---|
| **1. 接单** | 核对 `work_order`、主客队名、`kickoffTime`、证据时点与 M1 绑定 `evo_task_id` | 身份不符/缺 `evo_task_id` → 停线退回主会话 |
| **2. 看数** | 静默执行：1次 `browse_semantics` + 分批 `<=5` `resolve_ontology_task` (`skipped≡[]`) + Query `#1..#6` (`truncated=false`) + `devig_oo_epc_batch`(8核) + Graphify 3触点 | 七表缺行无来源凭证、BLOCKED (`<18`或核心4家缺1)、时序断裂 → 停线 |
| **3. 推演** | 扫 `wiki/index.md#三` → 按工位 3 的渐进阅读与使用核对完成 10 步 (`W1-W7`，泊松固定暂停) | 矛盾未对质或证据不足 → 补证；仍不足 → 停线 |
| **4. 落槌** | 过落槌六问与前后台自洽铁律，定首选 $\neq$ 次选与合法点概率 | 五/六问答不清或自相矛盾 → 停线，不交付 |
| **5. 交接** | **独立定稿后直接全量覆盖落盘 `data/{销售日}/cards/{matchId}.yaml`（`state: "ready_to_seal"`，允许覆盖同场旧卡，仅当宿主拒写提示“需先读”时才按需补读解锁）**；最终对话仅回传 `< 2 KB` 紧凑指针回执（`worker_receipt` + `final_answer` + 1行索引 + 7列表第3~6列草稿，**严禁在对话重贴整卡 YAML**） | 由主会话按 `03/04` 验签、调 `finish_ontology_task(completed)`、将卡内 `state` 翻转为 `completed` 并追加 `meta.md` 的 `## 深度分析索引` |

**严禁红线**：不得脑补/外搜赔率、不得读人类简报 `{matchId}.md`、不得使用 `jq` / `PRAGMA` / 平铺 `LIMIT` / 冗余独立 `SELECT COUNT(*)`、不得用 Shell 裸读 `.evoontology/tasks|trajectories/*.json`、不得跳过 M1 Task 自建环境、**无条件严禁 Stage 2 子代理调用 `send_message` 联系主会话或其他代理（终态结论仅通过最终文本输出回传）**、不得向用户刷屏播报“SQL 打卡口号”。

---

## 工位 1：接单四问与时点边界

1. **身份核对**：M1 探针 `比赛ID`/主客队与 `work_order`（含 `matchId/league/kickoffTime/homeTeam/awayTeam/lotteryNumber/status/db_path/db_sha256/ontology_version/evo_task_id/evidence_cutoff_at/method_notes/prior_contract_card`）逐字一致。
2. **七表可见**：`球队基本情况`、`欧指`、`欧指变盘`、`亚盘`、`亚盘变盘`、`大小球`、`大小球变盘` 在绑定 Task 内可读。
3. **取数与一次绑定核对**：按 [M1工位](../post-review/references/03-巡检与Evo环境.md) 区分新资料重推与历史测试（普通重新分析尽量用新抓资料，不因旧卡已完结而跳过）；Worker 沿用 M1 签发回执在首条查询前执行一次绑定核对，使用本批阶段、快照与截止，不另定截止或自动沿用旧卡。途中开球按原证据完成，标开球后发布，不计赛前成绩。

---

## 工位 2：看数（Active Access 静默视网膜）

### 2.1 语义接地、内联 MCP 签名与做市商核销（严禁读 `mcp/*/*.json` Schema）

- **5 个 MCP 工具内联精确签名（直接调用 `call_mcp_tool`，严禁调用 `read_file` 查看 `mcp/*/*.json`）**：
  1. `ServerName="evo-semantic"`, `ToolName="browse_semantics"`, `Arguments={"workspace": "D:/100-工作/200-交易/倍率分析推演/.evoontology", "query": "比赛 机构 欧指 亚盘 大小球 变盘 伤停 阵容", "version": "{ontology_version}", "limit": 6}`
  2. `ServerName="evo-semantic"`, `ToolName="resolve_ontology_task"`, `Arguments={"workspace": "D:/100-工作/200-交易/倍率分析推演/.evoontology", "task_id": "{evo_task_id}", "mentions": ["<=5个概念"]}`
  3. `ServerName="evo-semantic"`, `ToolName="execute_ontology_query"`, `Arguments={"workspace": "D:/100-工作/200-交易/倍率分析推演/.evoontology", "task_id": "{evo_task_id}", "event_id": "q1_{matchId}", "query": "SELECT ..."}`
  4. `ServerName="sports-math"`, `ToolName="devig_oo_epc_batch"`, `Arguments={"items": [{"cid": 177, "open": [h,d,a], "latest": [h,d,a]}]}`（传 8 家核心非体彩，最多 16 条）
  5. `ServerName="graphify"`, `ToolName="query_graph"`, `Arguments={"project_path": "{当前项目绝对路径}", "question": "...", "mode": "bfs", "depth": 2, "demote_docs": false, "token_budget": 1200}`
1. 复用 M1 `evo_task_id` 调用：**1 次 `browse_semantics`** ➔ **同轮并发 3 批 `resolve_ontology_task`（每批 `<= 4` 个 term，单批体积 `< 8 KB` 100% 内存直出，零 `output.txt` 溢出且 `skipped ≡ []`）**：固定用 `Batch 1: ["比赛","机构","阵容","伤停"]`、`Batch 2: ["欧指","亚盘","大小球"]` 与 `Batch 3: ["变盘","Time Window Dynamics","Commercial Divergence"]`。**兜底截断防线**：仅当未来本体扩容偶发超过宿主持内存阈值并转存 `output.txt` 时，才允许执行 1 次有界读取 `StartLine=1, EndLine=160` 提取约束与 `skipped: []`，严禁通读底层样本！
2. 审视返回的 `mappings` 与全量 `severity: "block"` 约束（记入 `data_ref.constraints_checked`，`constraints_source: "resolve"`）。
3. **法定做市商名册（核销基准）**：
   - **欧指 21 家 CID**（`80澳彩, 545皇冠, 281Bet365, 90易胜博, 177平博, 432香港马会, 115威廉希尔, 82立博, 81伟德, 104Interwetten, 255Bwin, 110SNAI, 2必发, 474利记, 649沙巴, 800马拉松, 482必威, 386优胜客, 826PaddyPower, 16(10Bet), 1129中国体彩`）；核心 4 家 = `177, 281, 545, 80`。**覆盖门槛**：`21/21 = FULL`；`18-20/21 且不缺核心4家 = PARTIAL`（信心最高「中」、禁作串关核心）；`<18 或缺核心4家任一 = BLOCKED` 停线。
   - **亚盘/大小球 7 家 CID**（`1澳彩, 3皇冠, 8Bet365, 12易胜博, 42(188Bet), 47平博, 48香港马会`）。合法空槽凭阶段 1 凭证记 `valid_empty`，不编数、不投票；若缺凭证疑漏采，停本场退回 `match-scraper`。

### 2.2 六条生产规范 SQL（`WINDOW` 压缩版，直接执行，零截断零冗余）

> 在固定 `evo_task_id` 下使用全新 `event_id` 顺序执行 **Query #1–#6**；仅接受 `status=="ok"`（或经核验原始事件无误的 `already_recorded`）且 **`truncated==false`** 的完整结果（本文件已内联全部规则，常规严禁再读 `references/01-看数与物理基准.md`）。

**时点凭证与一次绑定核对**：固定凭证由 [M1凭证](../post-review/references/03-巡检与Evo环境.md) 在 `ev_m1_probe` 统一验收一次（`snapshot_captured_at` 留存 M1 凭证，不再作为六查询模板参数）。Worker 在执行 Query #1 前按 M1 原回执核对一次所用值、任务与快照身份，将 `{evidence_cutoff_at}` 与 `{analysis_phase}` 统一替换为带显式时区 ISO-8601 与 `prematch`/`live`；未替换 `{...}` 或错值直接在调用前退回，不另增工具调用，不另定截止或补造采集证明。源表无时区的时间按北京时间（+08:00）比较。

快照采集晚于信息截止、采集回执缺失或指纹不符时，不用于历史盲测。新资料按 M1 分流重新签发；已知答案复演须标注。六查询统一限制信息截止；赛前只取开球前非滚球记录，赛中只取对应阶段的滚球记录，欧指赛中来源还须核实为本场整场胜平负市场。

赛中接单由主会话复用进货工位的原 `ScoreRecord` 及采集回执，经 M1 随 `method_notes` 交付；Worker 不另抓比分、不读人类简报推演。实际比分、状态与凭证位置写入原 `key_points` 和 `data_ref.research.odds_companies_time`。没有可核实赛中资料时按原缺证门禁处理；不把赛前战法阈值自动当作赛中定律。

覆盖率与去水只统计阶段及截止内三项正数报价齐备的机构；名册、七行骨架和 NULL 均不算实到。未覆盖的未来窗口记未观测，继续比较已有证据，不等待固定小时窗口。

**Query #1 — 球队基本情况（比赛信息 / 伤停 / 阵容）**
```sql
SELECT 比赛ID, 数据类型, 联赛, 主队, 客队, 开球时间, 竞彩编号, 销售日, 队伍, 身份, 号码, 姓名, 位置, 伤停原因
FROM 球队基本情况
ORDER BY CASE 数据类型 WHEN '比赛信息' THEN 1 WHEN '伤停' THEN 2 ELSE 3 END, 队伍 ASC, 号码 ASC;
```
> *降级规则*：仅当 Query #1 返回 `truncated=true`（极罕见 $>100$ 行）时，才按 `WHERE 数据类型='比赛信息'`、`='伤停'`、`='阵容'` 拆 3 次读取。

**Query #2 — 欧指全周期合一视图（`欧指` $\bowtie$ `欧指变盘 1x2d.js`，固定 $\le 21$ 行）**
```sql
WITH kick AS (
  SELECT MAX(开球时间) AS kickoff_at,
         julianday('{evidence_cutoff_at}') AS cutoff_jd,
         '{analysis_phase}' AS phase
  FROM 球队基本情况 WHERE 数据类型 = '比赛信息'
),
base AS (
  SELECT o.rowid AS rid, o.机构编号, o.机构, o.变盘时间, o.主胜赔率, o.平局赔率, o.客胜赔率,
         LAG(o.主胜赔率) OVER w_asc AS prev_h, LAG(o.平局赔率) OVER w_asc AS prev_d, LAG(o.客胜赔率) OVER w_asc AS prev_a,
         ROW_NUMBER() OVER w_asc AS rn_raw_asc, COUNT(*) OVER p AS raw_cnt
  FROM 欧指变盘 o CROSS JOIN kick k
  WHERE o.来源端点 = '1x2d.js' AND julianday(o.变盘时间 || '+08:00') <= k.cutoff_jd AND ((k.phase = 'prematch' AND julianday(o.变盘时间 || '+08:00') < julianday(k.kickoff_at || '+08:00')) OR (k.phase = 'live' AND julianday(o.变盘时间 || '+08:00') >= julianday(k.kickoff_at || '+08:00')))
  WINDOW p AS (PARTITION BY o.机构编号), w_asc AS (PARTITION BY o.机构编号 ORDER BY o.变盘时间 ASC, o.rowid ASC)
),
dedup AS (
  SELECT * FROM base WHERE rn_raw_asc = 1 OR rn_raw_asc = raw_cnt OR 主胜赔率 != prev_h OR 平局赔率 != prev_d OR 客胜赔率 != prev_a
),
ranked AS (
  SELECT *, COUNT(*) OVER p AS move_cnt, ROW_NUMBER() OVER w_open AS rn_open,
         MIN(主胜赔率) OVER p AS min_h, MAX(主胜赔率) OVER p AS max_h,
         MIN(平局赔率) OVER p AS min_d, MAX(平局赔率) OVER p AS max_d,
         MIN(客胜赔率) OVER p AS min_a, MAX(客胜赔率) OVER p AS max_a
  FROM dedup
  WINDOW p AS (PARTITION BY 机构编号), w_open AS (PARTITION BY 机构编号 ORDER BY 变盘时间 ASC, rid ASC)
),
mv AS (
  SELECT 机构编号, MAX(move_cnt) AS 变盘次数,
         MAX(CASE WHEN rn_open = 1 THEN 主胜赔率 END) AS 初盘主胜,
         MAX(CASE WHEN rn_open = move_cnt THEN 主胜赔率 END) AS 最新主胜,
         MAX(CASE WHEN rn_open = 1 THEN 平局赔率 END) AS 初盘平局,
         MAX(CASE WHEN rn_open = move_cnt THEN 平局赔率 END) AS 最新平局,
         MAX(CASE WHEN rn_open = 1 THEN 客胜赔率 END) AS 初盘客胜,
         MAX(CASE WHEN rn_open = move_cnt THEN 客胜赔率 END) AS 最新客胜,
         MAX(CASE WHEN rn_open = 1 THEN substr(变盘时间,6) || ' ' || 主胜赔率 || '/' || 平局赔率 || '/' || 客胜赔率 END) AS 初盘t0,
         MIN(CASE WHEN 主胜赔率 = min_h THEN substr(变盘时间,6) || ' ' || 主胜赔率 END) AS 主最低,
         MIN(CASE WHEN 主胜赔率 = max_h THEN substr(变盘时间,6) || ' ' || 主胜赔率 END) AS 主最高,
         MIN(CASE WHEN 平局赔率 = min_d THEN substr(变盘时间,6) || ' ' || 平局赔率 END) AS 平最低,
         MIN(CASE WHEN 平局赔率 = max_d THEN substr(变盘时间,6) || ' ' || 平局赔率 END) AS 平最高,
         MIN(CASE WHEN 客胜赔率 = min_a THEN substr(变盘时间,6) || ' ' || 客胜赔率 END) AS 客最低,
         MIN(CASE WHEN 客胜赔率 = max_a THEN substr(变盘时间,6) || ' ' || 客胜赔率 END) AS 客最高,
         MAX(CASE WHEN rn_open = move_cnt THEN substr(变盘时间,6) || ' ' || 主胜赔率 || '/' || 平局赔率 || '/' || 客胜赔率 END) AS 最新已知t_latest
  FROM ranked GROUP BY 机构编号
),
agg AS (
  SELECT SUM(CASE WHEN e.机构编号!=1129 AND m.最新主胜<m.最新客胜 THEN 1 ELSE 0 END)||'/'||SUM(CASE WHEN e.机构编号!=1129 AND m.最新主胜 IS NOT NULL THEN 1 ELSE 0 END) AS 非体彩主低客高,
         SUM(CASE WHEN e.机构编号!=1129 AND m.最新主胜<m.初盘主胜 THEN 1 ELSE 0 END)||'降/'||SUM(CASE WHEN e.机构编号!=1129 AND m.最新主胜>m.初盘主胜 THEN 1 ELSE 0 END)||'升' AS 非体彩主胜方向,
         SUM(CASE WHEN e.机构编号!=1129 AND m.最新客胜<m.初盘客胜 THEN 1 ELSE 0 END)||'降/'||SUM(CASE WHEN e.机构编号!=1129 AND m.最新客胜>m.初盘客胜 THEN 1 ELSE 0 END)||'升' AS 非体彩客胜方向
  FROM 欧指 e LEFT JOIN mv m ON e.机构编号 = m.机构编号
)
SELECT e.比赛ID, e.机构编号, e.机构, m.初盘主胜, m.初盘平局, m.初盘客胜, CASE WHEN e.初盘主胜 = m.初盘主胜 AND e.初盘平局 = m.初盘平局 AND e.初盘客胜 = m.初盘客胜 THEN e."初盘返还率(%)" ELSE NULL END AS "初盘返还率(%)",
       m.最新主胜, m.最新平局, m.最新客胜, CASE WHEN e.最新主胜 = m.最新主胜 AND e.最新平局 = m.最新平局 AND e.最新客胜 = m.最新客胜 THEN e."最新返还率(%)" ELSE NULL END AS "最新返还率(%)",
       COALESCE(m.变盘次数, 0) AS 变盘次数, m.初盘t0, m.主最低, m.主最高, m.平最低, m.平最高, m.客最低, m.客最高, m.最新已知t_latest,
       a.非体彩主低客高, a.非体彩主胜方向, a.非体彩客胜方向
FROM 欧指 e LEFT JOIN mv m ON e.机构编号 = m.机构编号 CROSS JOIN agg a
ORDER BY e.机构编号 ASC;
```

**时间口径**：`最新已知t_latest` 表示本批所选阶段截至信息截止的最新行情，不等同于终盘。赛前和赛中各自比较本阶段时序；新资料到达后可重新签发凭证复核，不推断未观测的后续走势。

**仅历史测试固定旧时点**：原快照、采集回执与指纹由 M1 验收，不把新抓阵容补进过去时点；仅有开球过滤或哈希不能证明盲测无污染。常规分析与重新分析按 M1 使用本批较新资料及其实际截止，`data_ref.odds_cutoff` 随本批凭证更新。

**Query #3 — 亚盘 7 CID 外骨架 + 24h 同盘谷点（固定 `= 7` 行）**
```sql
WITH spine(机构编号, 机构) AS (VALUES (1,'澳彩'),(3,'皇冠'),(8,'Bet365'),(12,'易胜博'),(42,'188Bet'),(47,'平博'),(48,'香港马会')),
kick AS (
  SELECT MAX(开球时间) AS kickoff_at,
         julianday('{evidence_cutoff_at}') AS cutoff_jd,
         '{analysis_phase}' AS phase
  FROM 球队基本情况 WHERE 数据类型 = '比赛信息'
),
st AS (SELECT 机构编号, GROUP_CONCAT(初盘盘口 || '@' || 初盘主水 || '/' || 初盘客水 || '->' || 最新盘口 || '@' || 最新主水 || '/' || 最新客水, ' | ') AS 静态盘切片 FROM 亚盘 st_src CROSS JOIN kick k WHERE k.phase = 'prematch' AND julianday(st_src.更新时间 || '+08:00') <= k.cutoff_jd AND julianday(st_src.更新时间 || '+08:00') < julianday(k.kickoff_at || '+08:00') GROUP BY 机构编号),
raw AS (
  SELECT rowid AS rid, 机构编号, 变盘时间, 盘口, 主水, 客水,
         CASE WHEN 盘口 LIKE '-%' THEN '客让' WHEN 盘口 = '0' THEN '平手' ELSE '主让' END AS 让球方向,
         CASE WHEN 盘口 LIKE '-%' THEN 客水 ELSE 主水 END AS 上盘水,
         CASE WHEN 盘口 LIKE '-%' THEN 主水 ELSE 客水 END AS 下盘水,
         ROW_NUMBER() OVER w_asc AS rn_asc, ROW_NUMBER() OVER w_desc AS rn_desc, COUNT(*) OVER p AS cnt
  FROM 亚盘变盘 CROSS JOIN kick k
  WHERE 机构编号 IN (1,3,8,12,42,47,48) AND julianday(变盘时间 || '+08:00') <= k.cutoff_jd AND ((k.phase = 'prematch' AND julianday(变盘时间 || '+08:00') < julianday(k.kickoff_at || '+08:00') AND 状态 != '滚') OR (k.phase = 'live' AND julianday(变盘时间 || '+08:00') >= julianday(k.kickoff_at || '+08:00') AND 状态 = '滚'))
  WINDOW p AS (PARTITION BY 机构编号), w_asc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 ASC, rowid ASC), w_desc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 DESC, rowid DESC)
),
latest AS (SELECT 机构编号, 变盘时间 AS 最新时间, 盘口 AS 最新盘口, 让球方向, 主水 AS 最新主水, 客水 AS 最新客水, 上盘水 AS 最新上盘水, 下盘水 AS 最新下盘水, cnt FROM raw WHERE rn_desc = 1),
same_line_peak AS (
  SELECT r.机构编号, r.变盘时间 AS 同盘高水时间, r.上盘水 AS 同盘最高上盘水, r.rn_asc AS peak_sl_rn,
         ROW_NUMBER() OVER (PARTITION BY r.机构编号 ORDER BY r.上盘水 DESC, r.变盘时间 ASC, r.rid ASC) AS rn_sl_max
  FROM raw r JOIN latest l ON r.机构编号 = l.机构编号 AND r.盘口 = l.最新盘口 AND julianday(l.最新时间) - julianday(r.变盘时间) <= 1.0
),
trough_candidates AS (
  SELECT r.机构编号, r.变盘时间 AS 谷点时间, r.盘口 AS 谷点盘口, r.上盘水 AS 谷点上盘水, r.主水 AS 谷点主水,
         ROW_NUMBER() OVER (PARTITION BY r.机构编号 ORDER BY r.上盘水 ASC, r.变盘时间 DESC, r.rid DESC) AS rn_min_same
  FROM raw r JOIN latest l ON r.机构编号 = l.机构编号
  LEFT JOIN same_line_peak psl ON r.机构编号 = psl.机构编号 AND psl.rn_sl_max = 1
  WHERE r.盘口 = l.最新盘口 AND julianday(l.最新时间) - julianday(r.变盘时间) <= 1.0 AND r.rn_desc > 1 AND (psl.peak_sl_rn IS NULL OR psl.peak_sl_rn = l.cnt OR r.rn_asc >= psl.peak_sl_rn)
),
ah_agg AS (SELECT SUM(CASE WHEN l.最新主水 < l.最新客水 THEN 1 ELSE 0 END)||'/'||COUNT(l.机构编号) AS 亚盘主低客高 FROM latest l),
prior_line AS (
  SELECT r.机构编号, r.变盘时间 AS 前盘口收盘时间, r.盘口 AS 前盘口, r.上盘水 AS 前盘口收盘上盘水,
         ROW_NUMBER() OVER (PARTITION BY r.机构编号 ORDER BY r.变盘时间 DESC, r.rid DESC) AS rn_prior
  FROM raw r JOIN latest l ON r.机构编号 = l.机构编号 WHERE r.盘口 != l.最新盘口
)
SELECT s.机构编号, s.机构, COALESCE(l.cnt, 0) AS 当前阶段变盘次数, st.静态盘切片,
       o.变盘时间 AS 初盘时间, o.盘口 AS 初盘盘口, o.主水 AS 初盘主水, o.客水 AS 初盘客水,
       psl.同盘高水时间, psl.同盘最高上盘水,
       t.谷点时间, t.谷点上盘水, ROUND((julianday(l.最新时间) - julianday(t.谷点时间)) * 24, 1) AS 谷点距最新h, a.亚盘主低客高,
       CASE WHEN t.谷点时间 IS NOT NULL THEN 'same_line_trough_found' WHEN pl.前盘口 IS NOT NULL THEN 'cross_line_no_prior_trough' ELSE 'no_movement' END AS rebound_status,
       pl.前盘口收盘时间, pl.前盘口, pl.前盘口收盘上盘水,
       l.让球方向 AS 最新让球方向, l.最新时间, l.最新盘口, l.最新主水, l.最新客水, l.最新上盘水, l.最新下盘水,
       ROUND((julianday(k.kickoff_at) - julianday(l.最新时间)) * 24, 1) AS 最新距开球h,
       CASE WHEN t.谷点上盘水 IS NOT NULL THEN ROUND(l.最新上盘水 - t.谷点上盘水, 2) ELSE NULL END AS delta_w_late
FROM spine s CROSS JOIN kick k CROSS JOIN ah_agg a LEFT JOIN st ON s.机构编号 = st.机构编号 LEFT JOIN raw o ON s.机构编号 = o.机构编号 AND o.rn_asc = 1
LEFT JOIN latest l ON s.机构编号 = l.机构编号 LEFT JOIN same_line_peak psl ON s.机构编号 = psl.机构编号 AND psl.rn_sl_max = 1
LEFT JOIN trough_candidates t ON s.机构编号 = t.机构编号 AND t.rn_min_same = 1 LEFT JOIN prior_line pl ON s.机构编号 = pl.机构编号 AND pl.rn_prior = 1
ORDER BY s.机构编号 ASC;
```

**Query #4 — 大小球 7 CID 外骨架 + 24h 同盘谷点（固定 `= 7` 行）**
```sql
WITH spine(机构编号, 机构) AS (VALUES (1,'澳彩'),(3,'皇冠'),(8,'Bet365'),(12,'易胜博'),(42,'188Bet'),(47,'平博'),(48,'香港马会')),
kick AS (
  SELECT MAX(开球时间) AS kickoff_at,
         julianday('{evidence_cutoff_at}') AS cutoff_jd,
         '{analysis_phase}' AS phase
  FROM 球队基本情况 WHERE 数据类型 = '比赛信息'
),
st AS (SELECT 机构编号, GROUP_CONCAT(初盘盘口 || '@' || 初盘大球 || '/' || 初盘小球 || '->' || 最新盘口 || '@' || 最新大球 || '/' || 最新小球, ' | ') AS 静态盘切片 FROM 大小球 st_src CROSS JOIN kick k WHERE k.phase = 'prematch' AND julianday(st_src.更新时间 || '+08:00') <= k.cutoff_jd AND julianday(st_src.更新时间 || '+08:00') < julianday(k.kickoff_at || '+08:00') GROUP BY 机构编号),
raw AS (
  SELECT rowid AS rid, 机构编号, 变盘时间, 盘口, 大球, 小球,
         ROW_NUMBER() OVER w_asc AS rn_asc, ROW_NUMBER() OVER w_desc AS rn_desc, COUNT(*) OVER p AS cnt
  FROM 大小球变盘 CROSS JOIN kick k
  WHERE 机构编号 IN (1,3,8,12,42,47,48) AND julianday(变盘时间 || '+08:00') <= k.cutoff_jd AND ((k.phase = 'prematch' AND julianday(变盘时间 || '+08:00') < julianday(k.kickoff_at || '+08:00') AND 状态 != '滚') OR (k.phase = 'live' AND julianday(变盘时间 || '+08:00') >= julianday(k.kickoff_at || '+08:00') AND 状态 = '滚'))
  WINDOW p AS (PARTITION BY 机构编号), w_asc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 ASC, rowid ASC), w_desc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 DESC, rowid DESC)
),
latest AS (SELECT 机构编号, 变盘时间 AS 最新时间, 盘口 AS 最新盘口, 大球 AS 最新大球, 小球 AS 最新小球, cnt FROM raw WHERE rn_desc = 1),
same_line_peak AS (
  SELECT r.机构编号, r.变盘时间 AS 同盘高水时间, r.大球 AS 同盘最高大球, r.rn_asc AS peak_sl_rn,
         ROW_NUMBER() OVER (PARTITION BY r.机构编号 ORDER BY r.大球 DESC, r.变盘时间 ASC, r.rid ASC) AS rn_sl_max
  FROM raw r JOIN latest l ON r.机构编号 = l.机构编号 AND r.盘口 = l.最新盘口 AND julianday(l.最新时间) - julianday(r.变盘时间) <= 1.0
),
trough_candidates AS (
  SELECT r.机构编号, r.变盘时间 AS 谷点时间, r.盘口 AS 谷点盘口, r.大球 AS 谷点大球,
         ROW_NUMBER() OVER (PARTITION BY r.机构编号 ORDER BY r.大球 ASC, r.变盘时间 DESC, r.rid DESC) AS rn_min_same
  FROM raw r JOIN latest l ON r.机构编号 = l.机构编号
  LEFT JOIN same_line_peak psl ON r.机构编号 = psl.机构编号 AND psl.rn_sl_max = 1
  WHERE r.盘口 = l.最新盘口 AND julianday(l.最新时间) - julianday(r.变盘时间) <= 1.0 AND r.rn_desc > 1 AND (psl.peak_sl_rn IS NULL OR psl.peak_sl_rn = l.cnt OR r.rn_asc >= psl.peak_sl_rn)
),
prior_line AS (
  SELECT r.机构编号, r.变盘时间 AS 前盘口收盘时间, r.盘口 AS 前盘口, r.大球 AS 前盘口收盘大球,
         ROW_NUMBER() OVER (PARTITION BY r.机构编号 ORDER BY r.变盘时间 DESC, r.rid DESC) AS rn_prior
  FROM raw r JOIN latest l ON r.机构编号 = l.机构编号 WHERE r.盘口 != l.最新盘口
)
SELECT s.机构编号, s.机构, COALESCE(l.cnt, 0) AS 当前阶段变盘次数, st.静态盘切片,
       o.变盘时间 AS 初盘时间, o.盘口 AS 初盘盘口, o.大球 AS 初盘大球, o.小球 AS 初盘小球,
       psl.同盘高水时间, psl.同盘最高大球,
       t.谷点时间, t.谷点大球, ROUND((julianday(l.最新时间) - julianday(t.谷点时间)) * 24, 1) AS 谷点距最新h,
       CASE WHEN t.谷点时间 IS NOT NULL THEN 'same_line_trough_found' WHEN pl.前盘口 IS NOT NULL THEN 'cross_line_no_prior_trough' ELSE 'no_movement' END AS rebound_status,
       pl.前盘口收盘时间, pl.前盘口, pl.前盘口收盘大球,
       l.最新时间, l.最新盘口, l.最新大球, l.最新小球,
       ROUND((julianday(k.kickoff_at) - julianday(l.最新时间)) * 24, 1) AS 最新距开球h,
       CASE WHEN t.谷点大球 IS NOT NULL THEN ROUND(l.最新大球 - t.谷点大球, 2) ELSE NULL END AS delta_over_late
FROM spine s CROSS JOIN kick k LEFT JOIN st ON s.机构编号 = st.机构编号 LEFT JOIN raw o ON s.机构编号 = o.机构编号 AND o.rn_asc = 1
LEFT JOIN latest l ON s.机构编号 = l.机构编号 LEFT JOIN same_line_peak psl ON s.机构编号 = psl.机构编号 AND psl.rn_sl_max = 1
LEFT JOIN trough_candidates t ON s.机构编号 = t.机构编号 AND t.rn_min_same = 1 LEFT JOIN prior_line pl ON s.机构编号 = pl.机构编号 AND pl.rn_prior = 1
ORDER BY s.机构编号 ASC;
```

**Query #5 — 亚盘变盘关键帧全序列（常规 $\le 95$ 行；仅 `truncated=true` 时按 `IN (1,3,8,12)` 与 `IN (42,47,48)` 拆读）**
```sql
WITH kick AS (
  SELECT MAX(开球时间) AS kickoff_at,
         julianday('{evidence_cutoff_at}') AS cutoff_jd,
         '{analysis_phase}' AS phase
  FROM 球队基本情况 WHERE 数据类型 = '比赛信息'
),
base AS (
  SELECT rowid AS rid, 机构编号, 机构, 状态, 变盘时间, 主水, 盘口, 客水,
         CASE WHEN 盘口 LIKE '-%' THEN 客水 ELSE 主水 END AS 上盘水,
         CASE WHEN 盘口 LIKE '-%' THEN 主水 ELSE 客水 END AS 下盘水,
         LAG(盘口) OVER w_asc AS raw_prev_line, LAG(主水) OVER w_asc AS raw_prev_w,
         ROW_NUMBER() OVER w_asc AS raw_rn_asc, ROW_NUMBER() OVER w_desc AS raw_rn_desc
  FROM 亚盘变盘 CROSS JOIN kick k
  WHERE 机构编号 IN (1,3,8,12,42,47,48) AND julianday(变盘时间 || '+08:00') <= k.cutoff_jd AND ((k.phase = 'prematch' AND julianday(变盘时间 || '+08:00') < julianday(k.kickoff_at || '+08:00') AND 状态 != '滚') OR (k.phase = 'live' AND julianday(变盘时间 || '+08:00') >= julianday(k.kickoff_at || '+08:00') AND 状态 = '滚'))
  WINDOW w_asc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 ASC, rowid ASC), w_desc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 DESC, rowid DESC)
),
dedup AS (SELECT * FROM base WHERE raw_rn_asc = 1 OR raw_rn_desc = 1 OR 盘口 != raw_prev_line OR 主水 != raw_prev_w),
ranked AS (
  SELECT 机构编号, 机构, 变盘时间, 主水, 盘口, 客水, 上盘水, 下盘水, rid,
         ROW_NUMBER() OVER w_asc AS rn_asc, ROW_NUMBER() OVER w_desc AS rn_desc, LAG(盘口) OVER w_asc AS prev_line,
         ROW_NUMBER() OVER (PARTITION BY 机构编号, 盘口 ORDER BY 上盘水 DESC, 变盘时间 ASC, rid ASC) AS rn_max_w,
         ROW_NUMBER() OVER (PARTITION BY 机构编号, 盘口 ORDER BY 上盘水 ASC, 变盘时间 ASC, rid ASC) AS rn_min_w
  FROM dedup
  WINDOW w_asc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 ASC, rid ASC), w_desc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 DESC, rid DESC)
),
trans AS (
  SELECT *,
         CASE WHEN 盘口 != prev_line THEN ROW_NUMBER() OVER (PARTITION BY 机构编号, prev_line, 盘口 ORDER BY 变盘时间 ASC, rid ASC) ELSE 999 END AS rn_trans_first,
         CASE WHEN 盘口 != prev_line THEN ROW_NUMBER() OVER (PARTITION BY 机构编号, prev_line, 盘口 ORDER BY 变盘时间 DESC, rid DESC) ELSE 999 END AS rn_trans_last
  FROM ranked
)
SELECT 机构编号, 机构, 变盘时间, 主水, 盘口, 客水, 上盘水, 下盘水 FROM trans
WHERE rn_asc = 1 OR rn_desc <= 2 OR rn_trans_first = 1 OR rn_trans_last = 1 OR rn_max_w = 1 OR rn_min_w = 1
ORDER BY 机构编号 ASC, 变盘时间 ASC, rid ASC;
```

**Query #6 — 大小球变盘关键帧全序列（常规 $\le 45$ 行；仅 `truncated=true` 时按 CID 拆读）**
```sql
WITH kick AS (
  SELECT MAX(开球时间) AS kickoff_at,
         julianday('{evidence_cutoff_at}') AS cutoff_jd,
         '{analysis_phase}' AS phase
  FROM 球队基本情况 WHERE 数据类型 = '比赛信息'
),
base AS (
  SELECT rowid AS rid, 机构编号, 机构, 状态, 变盘时间, 大球, 盘口, 小球,
         LAG(盘口) OVER w_asc AS raw_prev_line, LAG(大球) OVER w_asc AS raw_prev_w,
         ROW_NUMBER() OVER w_asc AS raw_rn_asc, ROW_NUMBER() OVER w_desc AS raw_rn_desc
  FROM 大小球变盘 CROSS JOIN kick k
  WHERE 机构编号 IN (1,3,8,12,42,47,48) AND julianday(变盘时间 || '+08:00') <= k.cutoff_jd AND ((k.phase = 'prematch' AND julianday(变盘时间 || '+08:00') < julianday(k.kickoff_at || '+08:00') AND 状态 != '滚') OR (k.phase = 'live' AND julianday(变盘时间 || '+08:00') >= julianday(k.kickoff_at || '+08:00') AND 状态 = '滚'))
  WINDOW w_asc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 ASC, rowid ASC), w_desc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 DESC, rowid DESC)
),
dedup AS (SELECT * FROM base WHERE raw_rn_asc = 1 OR raw_rn_desc = 1 OR 盘口 != raw_prev_line OR 大球 != raw_prev_w),
ranked AS (
  SELECT 机构编号, 机构, 变盘时间, 大球, 盘口, 小球, rid,
         ROW_NUMBER() OVER w_asc AS rn_asc, ROW_NUMBER() OVER w_desc AS rn_desc, LAG(盘口) OVER w_asc AS prev_line,
         ROW_NUMBER() OVER (PARTITION BY 机构编号, 盘口 ORDER BY 大球 DESC, 变盘时间 ASC, rid ASC) AS rn_max_w,
         ROW_NUMBER() OVER (PARTITION BY 机构编号, 盘口 ORDER BY 大球 ASC, 变盘时间 ASC, rid ASC) AS rn_min_w
  FROM dedup
  WINDOW w_asc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 ASC, rid ASC), w_desc AS (PARTITION BY 机构编号 ORDER BY 变盘时间 DESC, rid DESC)
),
trans AS (
  SELECT *,
         CASE WHEN 盘口 != prev_line THEN ROW_NUMBER() OVER (PARTITION BY 机构编号, prev_line, 盘口 ORDER BY 变盘时间 ASC, rid ASC) ELSE 999 END AS rn_trans_first,
         CASE WHEN 盘口 != prev_line THEN ROW_NUMBER() OVER (PARTITION BY 机构编号, prev_line, 盘口 ORDER BY 变盘时间 DESC, rid DESC) ELSE 999 END AS rn_trans_last
  FROM ranked
)
SELECT 机构编号, 机构, 变盘时间, 大球, 盘口, 小球 FROM trans
WHERE rn_asc = 1 OR rn_desc <= 2 OR rn_trans_first = 1 OR rn_trans_last = 1 OR rn_max_w = 1 OR rn_min_w = 1
ORDER BY 机构编号 ASC, 变盘时间 ASC, rid ASC;
```

### 2.3 核心 8 家 `devig_oo_epc_batch` 与 Graphify 单次合并探针

1. **1 次批量去水（`mcp/sports-math` `devig_oo_epc_batch`）**：**只传入 Query #2 中实到的 8 家非体彩核心做市商（`177 平博, 2 必发, 545 皇冠, 281 Bet365, 80 澳彩, 432 香港马会, 115 威廉希尔, 82 立博`）的初盘与最新盘**（最多 `16` 条记录）；**严禁混入 `1129 中国体彩`**（体彩仅以标称赔率+返还率对比平博算剪刀差，见 [看数与物理基准](references/01-看数与物理基准.md)）。
2. **1 次 Graphify 合并因果探针（`mcp/graphify` `query_graph`）**：将同盘型错题、当场盘口异动与伤停/洗盘反诱导合并为 **单场 1 次 `query_graph` 调用**（`depth=2, token_budget=1200`），严禁同场分拆 3 次重叠 BFS 查询浪费上下文；不可用时降级记录、不阻断。

---

## 工位 3：Wiki 稀疏激活门与 OKF v0.3 消费核对

> **三层稀疏激活门（融合 [OKF v0.3 §8](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/SPEC.md) 渐进披露与 [okf-consume §2/§5](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/skills/okf-consume/SKILL.md) 冲突检索）**：
> 1. **Layer 1 特征层（`features/`，按需 `<=1` 篇）**：仅当折算/盘型有歧义时读对应正文（首推 [欧亚折算正文](wiki/features/asian-handicap-euro-mapping.md) §2.2/§2.5；仅有胜/平/负概率不足以定一球盘公允水，缺净胜球概率时不填公允水与残差，**也不据此证明设防；缺口只限制该项推断，不自动反选或否决整场**，其余仍按三端对质）；其余静默。
> 2. **Layer 2 战法树（`playbooks/`，XGBoost 双树残差对质，硬激活 `2` 篇、合读 `<=3` 篇）**：读 `wiki/index.md` §三 9 路由后，**禁只看索引交卷、也禁全库乱翻**；须精准打开 **`1` 棵主战法树**（定基准）+ **`1` 棵对立/残差树**（依 `okf-consume §2` 主动查同题冲突与 `not:/instead` 反证）。两树冲突按 `okf-consume §5` 排序裁决（`stable > draft` $\to$ `human-reviewed > machine-confirmed > unverified` $\to$ 未过期 $\to$ 更新 `generated.at`）并写明取舍；仅全扫无适用或全被反证排除时写 `wiki_hits: []` 并记缺口（Gap），**禁造命中/历史记录**。
> 3. **Layer 3 评估层（`evaluation/`，离线训练层，赛前 `0` 读）**：推演态默认静默（0 Token）；仅归赛后 `post-review` 校准权重与规则审计。
>
> **信任、受证计算与封存抽核**：`status` 缺省 `stable`（`stable` 不代表公式验证或预测增益），**缺少可选信任元数据不拒读**；`draft/deprecated` 不作当前主据，`stale_after` 过期仅标复核不判假；同源证据不重复加票。受证计算仅绑参数、不改算式，未过 `attester` 不称 `attested`。`wiki_scan.matched` 记九路由命中；`wiki_hits` 仅列采纳项，须含 `role(primary|residual)`、`page`、`trigger`（机构/时点/证据）、`not_check`（实际否定证据，禁只写 `passed`）、`effect`（对推断的改变/限制）与信任状态，相反解释入 `competing_explanation`，**缺证入 `doubts/risks`**。主会话封存前仅抽核字段完整与无自相矛盾，**免重读 Wiki 全文**；**仅当缺字段、无依据、路径不存在或逻辑冲突时按需补读补算，仍不足则撤回该依据并修订原卡；知识明细只留原卡，不扩充 `final_answer` 或指针回执**。

### 3.1 `W1–W7` 智慧检查与 10 步逐项口径（`[W#]` 写在 `answer` 开头）

| 步骤 | 核心动作与正文导航（公式、条件与反证读取命中章节） | 对应 W 检查 |
|---|---|---|
| **1 亚盘** | 按 [盘口层级与实盘/错盘正文](wiki/features/handicap-tier-taxonomy.md) 定初盘骨架与 `regime`；按 Query #3/#5 时间升序对齐四时点（`t0`, `t_ext1`, `t_ext2`, `t_latest`）与 `delta_w_late`。折算先读 [欧亚定价与退本结构](wiki/features/asian-handicap-euro-mapping.md) §2.5（`0.0` 公允水以己方概率作分母），并核对 Query #3 `亚盘主低客高`、`谷点距最新h`；恢复门槛、强升诱买、深退吸筹分别按 [公允均衡](wiki/playbooks/multi-book-consensus-collapse.md)、[欧亚背离](wiki/playbooks/price-over-handicap.md)、[伪强陷阱](wiki/playbooks/false-favorite-trap.md) 命中章节核对，必要时沿 [三盘导航](references/02-三盘定价.md) 定位。空槽附凭证不投票，严禁取极端水位副盘 | `[W1]` 骨架/`[W2]` 四时点/`[W7]` 折合对实盘 |
| **2 欧指** | 按 `Query #2` 遍历 21 家流派（177 尖锐 / 281,545 商业 / 115,82,80 哨兵 / 2 必发；`1129` 仅作偏见剪刀差雷达，禁混入决策均值），核对 `非体彩主低客高`；按 [去水定义](wiki/features/de-vigging-oo-epc.md) 区分市场概率与推荐，位移与 RLM 按 [做市偏见](wiki/features/bookmaker-io-and-biases.md) 的相关正文核对；平博(177)非唯一老大，须与必发(2)及商业主流(20家非体彩)三方制衡——平博单边挺热而必发净回吐>=2.0pp+商业>=60%升热时，禁草率判无害去泡沫，标 `[⚡尖锐-交易所背离]` | `[W2]` 五阶段与极值位移 |
| **3 大小球** | 按 Query #4/#6 对齐四时点与 `delta_over_late`，结合让球与欧指读 [大小球背离](wiki/playbooks/ou-handicap-divergence.md)；假升盘、伤停诱导或深盘退让冲突时，沿 [九路由](wiki/index.md#三盘赔微元特征快速路由) 查对应战法及相反解释，以正文条件和本场证据比较三端 | `[W2]` 四时点与 `delta_over_late` |
| **4 泊松** | **2026-10-29 起暂停**：`answer` 固定写 `"不做泊松"`，`evidence` 写 `"用户决策：暂停泊松，容易被庄家反向利用"` | — |
| **5 基本面** | 仅用 Query #1 联赛/积分客观背景作 Tversky 小数定律 & Gilovich 热手审计（Mandadapu：平局召回整体偏弱，仅随机森林近 10 轮设置报 `0.00`） | — |
| **6 伤停** | 核对 22 人首发 + 主客伤停同屏并列（`0` 行写 `[阵容未发布: 0行；当前批次标记缺口，收到新阵容数据后可随时复核]`）；必贴四标签之一（【定价已消化】/【做市借伤恐吓阻上】/【虚假题材诱下】/【真弃守出货】）；`>=8` 人核心全灭只触发下盘复核，**严禁以伤停单向否定盘口设防** | `[W4]` 首发+伤停同屏+标签 |
| **7 合理性** | 逐组判【欧-亚】【亚-大】【欧-大】一致或矛盾（折合差 $\ge 0.5$ 档或同向水位反向即矛盾）；恒定坚守 **后台亚盘净胜球底线优位于前台胜平负**；有矛盾必引 Levitt/Tversky/Gilovich/Constantinou 至少一条学术纠偏 | `[W3]` 三组对照/`[W6]` 学术纠偏 |
| **8 变动** | 跨三市场同步性、先动跟随者与不同已采集时点的共振归纳（体彩五玩法非五家独立加权） | — |
| **9 关键点** | 先写 **胜/平/负三端支撑与风险（含筹码真空度）** $\to$ 定首选 $\neq$ 次选；深盘必双选对冲禁裸奔；推平必证伪客胜（若受让去水 $>$ 平且被压低禁推平首选）；OO-EPC第一概率项若获亚盘己方低水>=5/7且w_actual<=w_fair且无24h内新退档，不得仅凭早盘位移踢出首选；浅盘平半配主流小2.5低水且|π_客-π_平|<=2.0pp时，触及锁平not:#1仅禁抬平为首选，须将【平】纳入次选三端对质；`1129` 剪刀差记于 `evo_block` 不孤立抹杀正路；深盘（\|h\|>=1.0）盘不动但核心(平博/易胜博/皇冠/Bet365任一)破>=1.05超满水且主流>=5/7满水>=1.00+亚盘热门低水0/7+非体彩欧指大面积升热+大小球退盘或平赔下压时（见 [伪强陷阱](wiki/playbooks/false-favorite-trap.md)），不因非>=3.25超大球被 `not:#2` 否决，直接解除 argmax P 锚定并按胜平负首选独立最优放行冷平/受让端居首选；早盘（>3h 缺首发）亚盘未满水（<=0.95）但出现平博挺热而必发净回吐>=2.0pp+商业>=60%升热+超大球>=3.25 共振时，保首选命中率不盲反，仅在 doubts 与第 6 列标 `[⚡尖锐-交易所背离]` + `[🚨临盘搏冷警戒]` 供高赔混投榨 EV 及主人按需手动复核，未获主人发话严禁自动补抓 | `[W1]` 补全 + `[W7]` 复核 |
| **10 风险** | 专项/通用风险 + 定量 `F1/F2` 认错开关 + 逐条回答 **落槌六问**（看到什么/可能错哪/哪端更弱/矛盾项/敢停否/`>=15%` 压力测试对冲） | — |

---

## 工位 4–5：落槌校验与 `announce` 内联去重版 Schema 交接（免读 `03-裁决与交接.md`）

1. **前后台绝对自洽**：胜平负首/次选各取胜、平、负之一且互异；分歧入风险与竞争解释。缺证按门禁停线。后台推受让不败时前台双选必含平或受让胜。非深盘同盘回弹delta_w_late>=+0.05仅作降信心复核，仅在临盘最新距开球h <= 3且w_actual > w_fair，或深盘高水/掩护出货时触发强锁；平半盘w_actual<=w_fair且无24h新退档、未满锁平共振（五巨头平<=3.35且π_fav<40.5%且小<=2.25）时，禁仅凭早中盘同盘回弹推翻8核第一项；若全周期跨盘连退>=0.5且欧指全升、亚盘己方低0/7且受让不败>50%，前台同步站受让端（首/次选覆受让胜与平，禁推让球方居首）；满锁平共振放行平局居首。深盘（|h|>=1.0）盘不动但核心(平博/易胜博/皇冠/Bet365任一)破>=1.05超满水且主流>=5/7满水>=1.00、亚盘热门低水0/7、非体彩欧指大面积升热且大小球退盘或平赔下压（见 `false-favorite-trap.md`）时，不因非 `>=3.25` 超大球被 `not:#2` 否决，直接解除 `argmax P` 锁死并遵循胜平负首选独立最优原则放行冷平/受让端居 `1x2_primary` 首选（热门退次选对冲，不受 `-1.25` 赢 1 球输半反向压制）；早盘（`>3h` 缺首发）亚盘 `<=0.95` 暗冷共振保首选命中率不盲反，仅标 `[⚡尖锐-交易所背离]` + `[🚨临盘搏冷警戒]` 供高赔混投榨 EV 及主人按需手动复核，未获主人显式发话严禁自动补抓。首选与综合点概率自洽。
2. **分片直写 `cards/{matchId}.yaml` 内联去重版 Schema（`card_version: 3`，目标体积 `~14 KB`）**：
   - **第一步（分片直写落盘）**：Worker 须在**独立完成第 10 步与最终定稿后**，使用宿主写入工具（含其原生覆盖参数）**直接全量写入并覆盖 `data/{销售日}/cards/{matchId}.yaml`**（赛前重推不因同场旧卡已标 `completed` 而跳过，默认禁先读旧卡以免污染上下文；**仅当**宿主拒写且明确报错“需先读取/版本冲突”时才按报错补读一次再重写，严禁原样重复失败请求；使用本轮数据、`evo_task_id` 与信息截止，`state` 固定初始为 `"ready_to_seal"`，单场独占文件；**严禁在 `contract_card` 中重复抄写第二遍 `key_points/doubts/contradictions/risks`**，**`coverage_manifest` 每条固定写 1 行紧凑流对象**，**严禁在 `task_completion` 重复内嵌 `final_answer` 全文**）：
   ```yaml
   worker_receipt: { state: "ready_to_seal", matchId: "...", evo_task_id: "task_...", ontology_version: "ontology_v10", db_path: "data/{销售日}/{matchId}.db", db_sha256: "..." }
   announce:
     comprehensive_assessment:
       match_header: "编号 | matchId | 主队 vs 客队 | 开球 YYYY-MM-DD HH:mm | 分析 YYYY-MM-DD HH:mm"
       picks: { 1x2_primary: "胜|平|负", 1x2_secondary: "胜|平|负", ah: "...", ou: "首选...; 次选..." }
       poisson_status: "暂停（未算）"
       oo_epc_probabilities: "胜 X% / 平 Y% / 负 Z%（来源平博177）"
       coverage: "FULL(21/21) | PARTIAL(18-20/21 + 缺项)"
       key_points: ["..."]
       doubts: ["..."]
       contradictions: ["..."]
       confidence: "高 | 中 | 低"
       risks: ["..."]
     memory_summary:
       card_version: 3
       identity: { matchId: "...", league: "...", homeTeam: "...", awayTeam: "...", kickoffTime: "YYYY-MM-DD HH:mm", analysisTime: "YYYY-MM-DD HH:mm" }
       regime: { league_tier: "五大联赛|次级联赛|洲际杯赛|国家队赛事", ah_tier_and_refund: "深盘/中盘/浅盘/平手/客让 ; full_refund|half_refund|no_refund", ou_tier: "小球锁死(<=2.25)|标准(2.5)|开放大球(>=2.75)" }
       market_vector:
         ah_line_water: "t0 -> t_ext -> t_latest (CID=47/3/1 主盘)"
         euro_1x2: "t0 -> t_ext -> t_latest (CID=177/115/545)"
         ou_line_water: "t0 -> t_ext -> t_latest (CID=47/3)"
         tier_divergence: "尖锐(177/47) vs 商业(3/1/8) vs 交易所(2) vs 体彩(1129)"
         tension_scalars: { delta_p_pin: "+/-X.X%", revert_ratio: "XX% | delta_w_late: +/-0.XX | delta_over_late: +/-0.XX", ah_euro_gap: "+/-X.X%" }
       wiki_scan: { table: "index.md#三", rows: 9, matched: 0, conflict_winner: "primary|residual|none", conflict_reason: "..." }
       wiki_hits: [] # [{role: "primary|residual|feature", page, status, trust_tier: "human-reviewed|machine-confirmed|unverified", direction: "主胜|平|客胜|受让不败|让球方|仅降信心", not_check, trigger, effect}]；仅采纳项，口径见工位 3
       data_ref:
         ontology_version: "ontology_v10"
         evo_task_id: "task_..."
         seven_tables_zero_truncation: true
         constraints_checked: ["..."]
         constraints_total: 21
         constraints_failed: []
         constraints_source: "resolve"
         resolve_truncated: false
         truncated_events: []
         events_count: 6
         semantic_calls_count: 4
         roster_target: "21 Euro + 7 AH + 7 OU"
         resolved_count: "..."
         euro_coverage: "FULL/PARTIAL + 实到/21 + 缺项"
         db_path: "data/{销售日}/{matchId}.db"
         db_sha256: "..."
         odds_cutoff: "沿用本批 evidence_cutoff_at（ISO-8601，带时区）"
         devig: "OO-EPC"
         coverage: "FULL/PARTIAL + 实到/21 + 缺项"
         coverage_manifest: # 固定每条1行紧凑流格式，禁展成多行
           - { dimension: "球队基本情况(比赛/伤停/阵容)", table: "球队基本情况", expected_rows: 0, observed_rows: 0, state: "present|valid_empty", event_id: "q1_...", count_event_id: "q1_...", result: "ok; truncated=false" }
         task_completion: { status: "ready_to_seal", verified_by: "pending_finish_ontology_task" }
         worker_receipt: "ready_to_seal"
         research: { paper_application: "paper-application-v2", analysis_version: "{matchId}+{analysisTime}", odds_companies_time: "...", injury_source: "..." }
       decision:
         context: { injury_verification: "...", motivation: "...", not_collected: "按设计不采集" }
         primary: "胜|平|负"
         secondary: "胜|平|负"
         three_dimensions: { winner: "...", margin: "...", total_goals: "..." }
         probabilities: { home: 0.00, draw: 0.00, away: 0.00, source: "平博(177)最新OO-EPC" }
         confidence: "高|中|低"
       ten_steps: # 1..10 十项全实数，step 4 固定 answer: "不做泊松"
         - { step: 1, name: "亚盘", answer: "[W1][W2][W7] ...", evidence: "..." }
       mechanism:
         graph_genes: "[节点ID1, 节点ID2] | 演绎链：..."
         contract_card: # 操盘草稿纸四维契约（禁重复抄写 key_points/doubts/contradictions/risks）
           selection_and_exclusion: "..."
           key_decision: "..."
           bookmaker_hypothesis: "...（必含“假设”二字）"
           competing_explanation: "..."
           net_payout_logic: "..."
           evo_block: "...（全通过标【无违背·全量通过】）"
           derivation_chain: "..."
       falsifiers:
         - { id: "F1", statement: "...", metric: "...", trigger: "...", deadline: "按本次反证约定填写实际核验截止时间（ISO-8601，带时区）", source: "..." }
         - { id: "F2", statement: "...", metric: "...", trigger: "...", deadline: "按本次反证约定填写实际核验截止时间（ISO-8601，带时区）", source: "..." }
       premortem:
         failed_because: "用过去时写：这场比赛最后输了，是因为……"
   ```
   - **第二步（对话仅回传 `< 2 KB` 紧凑指针回执，严禁在对话重复输出整张 YAML 卡）**：Worker 最终回复文本仅输出：① `card_path`（`data/{销售日}/cards/{matchId}.yaml`）；② `worker_receipt`（`state: "ready_to_seal"`）；③ 精确 `final_answer` JSON（`<= 2 KB`：含 `identity`、`probabilities`、`verdict`、`evidence`、`coverage`、`source`）；④ `meta_index_row`（**严格按 `| {编号} | {matchId} | {主队} vs {客队} | {首选} / {次选} | {让球} | {信心} | [cards/{matchId}.yaml](cards/{matchId}.yaml) |` 固定 7 列输出**）与 `seven_col_draft`（第 3~6 列草稿；**第 6 列严格使用「降主赔升平赔」/「升主赔降平赔」完整双动词，严禁略写成有歧义的「降主升平」**）——**交由主会话核验后调用 `finish_ontology_task(status="completed")`，将卡内 `state` 翻转为 `"completed"` 并追加 `meta.md` 的 `## 深度分析索引`**。
