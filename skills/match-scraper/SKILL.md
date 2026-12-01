---
name: match-scraper
description: "马斯克超级工厂工位 1（全权数据进货局）：基于 scrapling-official 的项目适配器，负责球探体育(titan007) 20 个分析端点、22 家做市商核销与七表 SQLite 落盘；出厂交付 data/{销售日}/{matchId}.db。在用户说「抓取赛程」「获取今日比赛」「进货」「拉取推演源数据」或阶段零、阶段一时使用。"
license: Complete terms in LICENSE.txt
metadata:
  homepage: "https://scrapling.readthedocs.io/en/latest/index.html"
  openclaw: "🕷️"
  version: "0.6"
  requires: "python3 (3.13) + pip"
---

# 赛程与推演源数据采集（match-scraper）· 马斯克超级工厂工位 1

> **唯一真相**：`data/{销售日}/{matchId}.db` 最终七表（0 视图）。`ingest_spider.py` 抓 20 端点写入仓库外临时 JSONL；ETLX 在 DuckDB 临时表解析并直接落七张 STRICT 表（无 staging、无第二库）；`{matchId}.md` 仅为可选人看板。EvoOntology 属下游（M1 归 `post-review`，读数归 `deep-analysis`），本工位只交付 `.db`。

## 0. 运行控制台

| # | 检查点 | 触发 / 模式 | 通过门 | 失败动作 | 交付 |
|---:|---|---|---|---|---|
| 1 | 接单 | 给出日期/赛程/ID | 字段齐；模式已选 | 缺字段就问，不猜 | 自包含工单 |
| 2 | 模式一·赛程 | `--mode schedule` | Feed 解析完；原子更新 `meta.md` 赛程区（保留下方 AI 业务段） | 置顶报警保现场 | 赛程索引 |
| 2.5 | 模式三·赛果 | `--mode scores` | 单次流返回状态与比分并更新 `meta.md` | 手机端单场兜底 | `ScoreRecord` |
| 2.6 | 模式四·Polymarket | `--mode polymarket` | 官方 `/public-search` 主路或 `/events?tag_id=100639` 兜底返回精简主赛事 | 结构化重试 | 精简赛事 JSON |
| 3 | 模式二·20 端点 | `--match-id ...` | 20 请求；20 行 JSONL；22 家核销 | 停线不晋升 | 仓库外 JSONL |
| 4 | ETLX 七表 | JSONL 过门后 | 7 表、0 视图、`GATE_FINAL` 0 违规 | 保 `build.db` 护旧库 | 工作库 |
| 5 | 过验交接 | ETLX 成功 | 行数、哈希、`integrity_check=ok` | 停线报故障 | 最终 `.db` |

### 0.1 一眼看懂

- **20 端点** = 3 基本面 + 7 亚盘 + 7 大小球 + 2 全景 + 末位 `1x2d.js` 欧指流（确保终盘最新）。
- **22 家与门禁**：完整 CID、42 槽位、分批核销见 `references/ingest-contract.md`。**核心 4 家必到且实到 ≥18/21** 才落库（少 1~3 家记 `warnings`，禁伪造）。
- **读取门与工单**：抓取前/派单前由主会话单次读 `references/ingest-contract.md`、`data-integrity-gates.md`、`worker-orders.md`（模式三读 `score-stream.md`）；进货 Worker 只收内联工单，**不读磁盘规范**，不思考盘赔，不写 `.md` 当推演源，不用它场补洞，未开盘标 `[官方未开盘]`。

## 1. 模式一·赛程 Feed 与模式三·完场赛果

### 1.1 模式一：`--mode schedule`

运行生产脚本（内部用 Scrapling `FetcherSession(impersonate="safari184_ios", stealthy_headers=True)` 纯 HTTP 请求 `bf_jc.txt`，确定性解析 `$`/`!`/`^`、0 基月份 `M0+1`、按 `rangeDate` 过滤当日并丢弃跨日预售，默认仅原子更新 `data/{YYYY-MM-DD}/meta.md` 的 `<!-- SCRAPER:SCHEDULE:START/END -->` 赛程区并 100% 保留下方 AI 业务段，不再新建或改写 `journal.md`）：
```bash
py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode schedule --sales-date {YYYY-MM-DD}
```
- 仅需只读 JSON 加 `--no-write`；HTTP/2 波动加 `--http1`；跳过顺带预拉 Polymarket 候选加 `--no-polymarket`；跳过体彩官方让球数拉取加 `--no-sporttery`。Feed 字段：`[0]` ID、`[1]` 开球 `Y,M0,D,h,m,s`、`[3]` 状态、`[4]` 编号、`[5]` 联赛ID、`[8]` 主队、`[10]` 客队、`[11-14]` 比分、`[20/21]` `rangeDate`。`meta.md` 赛程区保留第 9 列 `Polymarket`（二次刷新保留已核验链接）与第 10 列 `体彩让球`（直连 `datasources.json` `sporttery_match_codes` 仅提取官方整数 `goalLine` 如 `-1/+1/-2`，解析层物理丢弃全部体彩赔率；官方无盘记 `[未开盘]`，拉取失败保留缓存或记 `[待同步]`）：Stage 0 顺带返回未核验场次的 `polymarket_candidates`，由主会话匹配后立即调 `--sync-polymarket "<id>=https://polymarket.com/event/<slug>,..." --sales-date {YYYY-MM-DD}` 落盘；离线仅同步 `数据状态` 列时由主会话唯一单写者调用 `--sync-status --sales-date {YYYY-MM-DD}`（`[待进货]/[已进货]/[已推演]`）。
- `index.aspx` 非数据源；禁落盘 `bf_jc.txt` 或 `.txt` 中转。仅 CLI 异常需诊断时用 `scrapling` `make_request`（`url: "https://jc.titan007.com/xml/bf_jc.txt?{ts}"`, `extraction_type: "text"`, `impersonate: "safari184_ios"`, `stealthy_headers: true`）；仍失败置顶报警「🚨 球探赛程 Feed 无法打开，数据通道受阻！」并保错误 JSON。

### 1.2 模式三：`--mode scores`

```bash
py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode scores --sales-date {YYYY-MM-DD} [--match-ids id1,id2]
```
三级确定性状态机：① 实时 `bf_jc.txt` → ② 历史批量流 `JcResult.aspx?d={YYYY-MM-DD}` → ③ 缺失 `matchId` 自动降级手机端 `m.titan007.com/analy/Analysis/{matchId}.htm`（~1.1KB），并顺手更新 `meta.md` 为 `已完场 (X:Y)`。**严禁抓桌面分析页或超 5KB**，仅向上下游交付 `ScoreRecord`（`matchId`, `status`, `score`, `half_score`, `jc_result`）。

### 1.3 模式四：`--mode polymarket`

```bash
py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode polymarket --sales-date {YYYY-MM-DD} [--match-ids id1,id2] [--utc-dates YYYY-MM-DD] [--query 队名] [--series-id id] [--meta-path PATH] [--events-status active|closed|all]
```
默认按 `meta.md` 开球时间自动换算 UTC 日期并走官方 `/public-search?events_tag=soccer`；传入 `--series-id` 时切入 `/events?tag_id=100639&event_date=` 兜底（匹配与状态口径归 [recommendation/SKILL.md §1.2](../recommendation/SKILL.md#12-polymarket-按日期联赛批量链接核验fast-official-two-tier-lookup)）。

## 2. 模式二·20 端点采集

```text
{python} skills/match-scraper/scripts/ingest_spider.py --match-id {matchId} --sales-date {YYYY-MM-DD} --home {主队} --away {客队} --output {jsonl} [--force]
```
按 `config/datasources.json` 发 20 请求（`1x2d.js` 末位；`ah_42.html`/`ou_42.html` 维持 42 槽位），写 20 行仓库外 JSONL。取数前按 [M1 状态分流](../post-review/references/03-巡检与Evo环境.md#3-m1-原生绑定与探针步骤零终端零轮询) 决策；需刷新时加 `--force` 绕过 10 分钟完整缓存（`ok:false, cached:true`），历史测试不覆盖原快照。常规日志用 `WARNING`，主会话只取摘要。

### 2.1 核销、防串号与失败语义

- **22 家核销**：核心 4 家缺失或实到 `<18/21` → 失败停线；缺 1~3 家非核心写入 `warnings`（`state=ok`）正常落库；`188Bet` 独立槽位空态记 `not_offered` 不卡死；未开盘标 `[官方未开盘]`。
- **防串号与编码**：URL 绑 `matchId`、双向核验主客队；特征词断言（亚盘 `Crown 亚让/让球`、欧指 `百家做市/返还率`、大小球 `高于/低于`）；按 meta 声明 `GB18030` 解码；`analysis.html` 禁空壳、`odds.html` 含 `lineupObj`、亚欧大小全景 JSON 必合法。`<tr> < 2` 含动态脚本时升阶 `browser_fetch(network_idle=true)`；403/429 先退避再升阶，禁把 WAF 当数据。
- **真实失败行为**：端点失败仍写 20 行 JSONL（`state=failed`, stdout `{"ok":false,"failed":[...]}`, exit `0`），由 `GATE_FINAL` 阻断；致命异常或导出失败 exit `1`。均保留现场，禁改标未开盘。
- **MCP 单端点诊断**：仅诊断单端点或 Spider 不可用时：`open_request_session(impersonate=safari184_ios)` → `session_make_request`（脚本 `text`/分析 `html`/历史表 `markdown` + `#odds2 table`/全景 JSON）→ `close_session`（选择器读 `config/datasources.json`）。

## 3. ETLX 七表、GATE_FINAL 与抗封纪律

1. **环境与空库装配**：解析官方 Linking 版 `etlx`（优先 `$env:ETLX_BIN`；扫描 `%LOCALAPPDATA%\etlx\*-linking*\etlx-windows-linking-amd64.exe` 时**必须按语义版本号降序选取最新版** `Sort-Object { [version]($_.Directory.Name -replace '-.*$','') } -Descending | Select-Object -First 1` 并断言版本 `>= 1.200.10`，严禁按字母序误选旧版 `1.156.x-linking` 引发 `$1 slice` 参数报错）并强制核验同目录存在 sibling `duckdb.dll`（仅 static 版无 `duckdb.dll` 时立即停线）；确保 `data/.build/` 目录存在（保留既有故障现场），设置 `ETLX_DEBUG_LOG_LEVEL=info` 后调用：
   `{etlx} -config {project_root}/data/pipeline.md -date {销售日} -file {jsonl}`
   建 7 张 STRICT 最终表（`球队基本情况`、`欧指`、`欧指变盘`、`亚盘`、`亚盘变盘`、`大小球`、`大小球变盘`）并用 DuckDB `TEMP TABLE` 装载（禁 `py -3.13 -c`）。
2. **`GATE_FINAL` 日志审计、确定性强验与原子晋升**：上游 `etlx` CLI 即使报错/违规也可能 exit `0`，晋升前必须：① 设置 `ETLX_DEBUG_LOG_LEVEL=info` 核验 `etlx` 输出包含 **0 条** `Before error`/`ERR:`/`Validation Error`/`success:false`/`violations:[1-9]`，且 `FinalSevenTables`、`FinalSingleFileJournal`、`FinalSingleFileRows` 三项返回 `[map[violations:0]]`；② 执行确定性强验 `py -3.13 skills/match-scraper/scripts/ingest_spider.py --verify-db data/.build/build.db --match-id {matchId}` 并断言 exit `0`（`"ok":true, "violations":0`）。确认无活跃读者、保留回滚副本后原子替换，过验哈希后再清工作库与副本。
3. **纪律与交付**：单域名单并发（1.0–3.0s 抖动，`safari184_ios`，403/429 指数退避）；禁临时脚本与 `.txt` 中转；按 `match-scraper` 模式交付 `meta.md` 赛程、`{matchId}.db` 或 `ScoreRecord`。

## 4. 参考文件（仅一级指针）

| 文件 | 何时读 |
|---|---|
| `references/score-stream.md` | 模式三抓取完场赛果前 |
| `references/ingest-contract.md` | 模式二抓取前；ETLX 前 |
| `references/data-integrity-gates.md` | 模式二抓取前 |
| `references/worker-orders.md` | 主会话派单前 |

通用 Scrapling CLI/Spider 模板归 `scrapling-official`。
