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

> **数据路径（最高优先）**：唯一持久化真相是 `data/{销售日}/{matchId}.db` 的最终七表。本工位用 `ingest_spider.py` 抓取并导出仓库外临时 JSONL；ETLX 直接读取 JSONL，在 DuckDB 临时表中解析，只写七张最终表。没有 staging 物理表、没有视图、没有 ETLX 之后的 Python 清理、没有第二个库。`{matchId}.md` 仅为可选人类看板。
>
> **EvoOntology 边界**：EvoOntology 是下游只读层，不属于本工位。本工位只交付 `.db` 与可选人类简报，不配置、不校验、不进化本体。Evo 入口与重绑归复盘工位，读契约归分析工位。

## 0. 运行控制台

| # | 检查点 | 何时进入 | 必须通过 | 失败怎么办 | 交付什么 |
|---:|---|---|---|---|---|
| 1 | 接单与边界 | 用户给出赛程、场次或编号 | 场次/销售日/主客队齐全；模式已选 | 缺字段就问；不猜 | 一张自包含工单 |
| 2 | 模式一·赛程 Feed | `抓取赛程` / `获取今日比赛` | Feed 解析完成；`meta.md` 与 `journal.md` 已落盘 | 置顶报警，保留错误 | 赛程索引 |
| 2.5 | 模式三·完场赛果极速流 | 复盘取赛果 / 用户问完赛比分 | 单次 HTTP 请求返回目标场次状态与比分 | 手机端单场兜底，不抓桌面分析页 | 结构化赛果（状态、全场/半场比分） |
| 3 | 模式二·20 端点 | 指定单场或编号 | 20 请求；20 行 JSONL；22 家核销 | 停线；不晋升 | 仓库外 JSONL |
| 4 | ETLX 七表 | JSONL 已过完整性门 | 7 表；0 视图；`GATE_FINAL` 通过 | 保留 `build.db`，不动旧库 | 工作库 |
| 5 | 过验与交接 | ETLX 成功 | 七表行数、哈希、`integrity_check` 通过 | 不交接；回传失败 | 最终 `.db` |

**分支**：`§1` 先选模式。模式一只走 `§2` 后结束；模式二继续 `§3 → §4 → §5`。`§0`、`§6`、`§7`、`§8` 是控制台和附录，不是流水线阶段。

### 0.1 一眼看懂

- **20 个端点** = 3 个基本面核心 + 7 个亚盘 + 7 个大小球 + 2 个全景 + 末位收口的 `1x2d.js` 权威欧指流（实际 **20 个请求**、导出 **20 行 JSONL**，`1x2d.js` 排在第 20 位最后拉取以确保最新时刻赔率）。
- **22 家机构**：完整名册、动态分批核销与 42 槽位见 `references/ingest-contract.md`；本文件不复制 CID 或机构名。**21 个 Euro CID 是名册，不是每次都满额**：核心 4 家必须有，实到 **≥18/21** 才允许落 `.db`；少 1～3 家只记覆盖警告，不伪造行。
- **7 张最终表**、0 视图、`球队基本情况` 14 列；`GATE_FINAL` 是唯一放行门。
- **可选人看板**分六个栏目；**六道防错门**是广告、表格炸裂、死占位、22 家、初盘、时序；另加行数不截断。所有命令在 **Git Bash** 运行；Windows 绝对路径用引号包住；`py -3.13` 是本机 Python 启动器。

## 1. 接单与边界

### 1.1 输入与模式
- 模式一输入：赛程日期、销售日、竞彩编号或“今天/明天”的赛程请求。
- 模式二输入：`matchId`、销售日、主队、客队；缺一项就停，不用常识补。
- 模式三输入：`matchId` 列表或销售日；单次拉取全量赛果流，提取完赛状态与最终比分。
- 本工位只负责物理进货（阶段 0/1 赛程与盘赔数据，赛后完场比分流），不做阶段 2 的盘赔推演，不定胜负，不写卷宗。
- 唯一机器真相：`data/{销售日}/{matchId}.db` 的最终七表。人类简报不是机器输入。

### 1.2 读取门

| 进入 | 读者 | 必须先读 | 回到 |
|---|---|---|---|
| 模式二抓取前 | 主会话 | `references/ingest-contract.md` + `references/data-integrity-gates.md` | Stage 3 |
| 派单前 | 主会话 | `references/worker-orders.md` | Stage 3 |
| ETLX 前 | 主会话 | `ingest-contract.md` 的 ETLX 段；`data/pipeline.md` | Stage 4 |

进货 Worker 只接收主会话内联的工单，**不读任何磁盘规范**；主会话负责读门，Worker 从第 0 秒执行。

### 1.3 硬边界

- 不抓赛程以外的东西，不做赔率分析，不把 `.md` 当推演数据。
- 未开盘只能写 `[官方未开盘]`；没有真实抓取就不写赔率。
- 任何场次失败都停在本场，不用另一场的数据补洞。

## 2. 模式一·赛程 Feed

### 2.1 直取（扁平 CLI 确定性主路径）

首选直接运行唯一生产脚本 `ingest_spider.py --mode schedule`（内部使用 Scrapling 官方 `FetcherSession(impersonate="safari184_ios", stealthy_headers=True)` 零浏览器请求 `bf_jc.txt`，在代码内完成 `$`/`!`/`^` 确定性拆分、0 基月份换算、按 `rangeDate` 区分当日与跨日预售，并**默认顺手落盘 `data/{YYYY-MM-DD}/meta.md` 与 `journal.md`**）：

```bash
py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode schedule --sales-date {YYYY-MM-DD}
```

（若仅需只读 JSON 而不写文件，可附加 `--no-write`；若遇 HTTP/2 波动，脚本自动降级 HTTP/1.1 或可显式传 `--http1`。）

当且仅当 CLI 报异常需单点诊断时，才退回 `scrapling` MCP 的 `make_request`：

```json
{
  "url": "https://jc.titan007.com/xml/bf_jc.txt?{timestamp}",
  "extraction_type": "text",
  "impersonate": "safari184_ios",
  "stealthy_headers": true
}
```

`index.aspx` 只是人类浏览入口，没有比赛行，不能当数据源。Feed 只在内存解析，读完即弃；禁止落盘 `bf_jc.txt` 或任何 `.txt` 中转文件。仍打不开就置顶报警「🚨 球探赛程 Feed 无法打开，数据通道受阻！」，保留结构化错误 JSON 并停止。

### 2.2 字段与确定性边界

Feed 前段是联赛字典（`!` 分隔）；中段每条比赛记录以 `!` 分隔，字段以 `^` 分隔（均由 `--mode schedule` 在代码内确定性解析，无需大模型手算）：

- `[0]` 比赛 ID；`[1]` 开球时间 `Y,M0,D,h,m,s`（**月份 0 基，`M0 + 1` 为真实月份**）；`[3]` 状态码；`[4]` 竞彩编号；`[5]` 联赛 ID；`[8]` 主队；`[10]` 客队；`[11–14]` 全场/半场比分；`[20]`（或 `[21]`）归属销售日 `rangeDate`。
- 按归属销售日过滤当日开售场次；跨日预售场次自动归入 `cross_day_matches` 备查，绝不误算进当日 `work_order`。

### 2.3 落盘

1. `--mode schedule` 默认顺手原子写入 `data/{YYYY-MM-DD}/meta.md` 赛程总览（自动保留已有的 `[已进货]`/`[已推演]` 状态）并更新 `data/{销售日}/journal.md` 的 `## 赛程抓取（{HH:MM}）` 段。
2. 完成标准：< 1 秒；单次 CLI 调用同时返回结构化 JSON 并完成两份落盘；随后放行到阶段一。

## 2.5 模式三·完场赛果极速流（Score Stream）
- **必读门禁**：抓取完场赛果前可查阅 `references/score-stream.md`（常规直接调下方一行 CLI 即可秒回）。
- **采集通道（扁平 CLI 确定性主路径）**：直接运行：
  ```bash
  py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode scores --sales-date {YYYY-MM-DD} [--match-ids id1,id2]
  ```
  脚本内部自动执行三级确定性状态机：① 先查实时流 `bf_jc.txt`；② 若跨日场次已从实时流滚动清空，自动单次请求历史批量流 `https://jc.titan007.com/handle/JcResult.aspx?d={YYYY-MM-DD}`（<0.2 秒一次性拉回当日全部完场比分、半场比分与官方彩果）；③ 仅当个别 `matchId` 仍缺失时，自动降级请求手机端 `m.titan007.com/analy/Analysis/{matchId}.htm`（~1.1KB）兜底，并**默认顺手将 `data/{销售日}/meta.md` 的状态列更新为 `已完场 (X:Y)`**。
- **立宪禁令**：严禁抓取桌面版分析页（`zq.titan007.com`）或详情页；严禁单场数据传输超 5KB。
- **交付凭证**：面向下游 `post-review` 工位仅交付标准 `ScoreRecord` 业务字典（`matchId`, `status: completed`, `score: {home, away}`, `half_score`, `jc_result`），严禁跨工位暴露底层 URL 与网络指纹。

## 3. 模式二·20 端点

### 3.1 主路径

```bash
JSONL="C:/Users/home/AppData/Local/hermes/cache/scratch/match-{matchId}.jsonl"
py -3.13 skills/match-scraper/scripts/ingest_spider.py \
  --match-id {matchId} --sales-date {YYYY-MM-DD} \
  --home {主队} --away {客队} \
  --output "$JSONL" [--force]
```

脚本按 `config/datasources.json` 发 **20 个请求**（先抓 19 个基本面与亚盘/大小球端点，最后第 20 位请求 `1x2d.js` 全量 21 家欧指流），导出 **20 行**分析端点 JSONL；`ah_42.html`、`ou_42.html` 仍按 42 槽位正常抓取。机器契约只有 `config/datasources.json`；完整键表在 `ingest-contract.md`。

同一输出文件 10 分钟内、且缓存是同一场比赛的完整 20 行时自动跳过（输出 `ok:false` + `cached:true`）；只有主人明确说“重新分析”才加 `--force`。不得用旧盘口补新场。

### 3.2 22 家与空态

法定 22 家、21 个 Euro CID、独立 42 槽位、动态分批核销、完整 CID 表都在 `ingest-contract.md`。抓取后逐家核销：
- **核心 4 家**见 `ingest-contract.md`；缺失 → 失败，整场停线。
- 核心齐、实到 **≥18/21** → 可落 `.db`；缺 1～3 家写入 `warnings`，不伪造行。
- 实到 **<18** → 失败，停线。
- `188Bet` 亚盘/大小球独立槽位（`ah_42.html` / `ou_42.html`）未开盘空态记 `not_offered`，不单独卡死；欧指主时序唯一以 `1x2d.js` 为准。
官方未开盘项写 `[官方未开盘]`；绝不静默漏报，绝不伪造一行。

### 3.3 防串号与防假成功

- URL 与 `matchId` 显式绑定；返回报文双向核验主队/客队；对阵不符立即丢弃重拉。
- 特征词断言：亚盘 `Crown 亚让/让球`；欧指 `百家做市/返还率`；大小球 `高于/低于`。命中错位即阻断。
- 按 manifest 或页面 meta 声明的编码解码；历史变盘页若声明 `gb2312`/`GB18030`，按 `GB18030`；不得用默认 UTF-8 强解汉字。
- `1x2d.js` 必须含 **名册核心 4 家**原始行、可反序列化，且实到 **≥18/21**；缺失的 1～3 家写入 `warnings`，不得补假行。`analysis.html` 不得是只有表头的空壳；`odds.html` 必须含 `lineupObj`；`asian_odds.html` / `over_under.html` 必须是有效 JSON。
- 页面 `<tr>` 少于 2 且含动态脚本时，升阶 `browser_fetch(network_idle=true)`；仍空就判失败，不把空壳当成功。
- 403/429：先退避；仍失败就升阶；不得把 WAF 页面写成正常数据。

### 3.4 失败的真实行为

端点失败时，脚本仍写出 20 行 JSONL，`state=failed`，stdout 为 `{"ok":false,"failed":[...]}`，退出码 **0**。这是“采集完成但有失败端点”，不是成功；下游 `GATE_FINAL` 阻断晋升。**只缺 1～3 个非核心欧指 CID 时，`1x2d.js` 保持 `state=ok`，把缺失写入 `warnings`。**

致命异常或 JSONL 导出失败时，退出码 **1**，不写完整 JSONL。两种情况都保留现场；不把失败端点改写为 `[官方未开盘]`。

### 3.5 MCP 降级诊断

只在单端点诊断或 Spider 不可用时使用，不得冒充 20 端点批量装配：

1. `open_request_session`（`impersonate=safari184_ios`）。
2. 同会话 `session_make_request`：脚本/JSON 走 `text`；分析 DOM 走 `html`；历史表走 `markdown` + `#odds2 table`；全景表走 JSON。
3. `close_session` 释放句柄。

选择器和编码由 `config/datasources.json` 提供；Worker 不手写选择器。

## 4. ETLX 七表与晋升

### 4.1 建空库并装配

```bash
set -e
JSONL="C:/Users/home/AppData/Local/hermes/cache/scratch/match-{matchId}.jsonl"
mkdir -p data/.build && rm -f data/.build/build.db
ETLX="C:/Users/home/AppData/Local/etlx/1.156.2-linking/etlx-windows-linking-amd64.exe"
"$ETLX" -config data/pipeline.md -date {销售日} -file "$JSONL"
```

禁止用 `py -3.13 -c` 建库。`data/pipeline.md` 先建 7 张 STRICT 最终表（`球队基本情况`、`欧指`、`欧指变盘`、`亚盘`、`亚盘变盘`、`大小球`、`大小球变盘`），再用 DuckDB 内存 `TEMP TABLE` 装载（0 视图、无 staging、无第二库；完整字段 Schema 与 `GATE_FINAL` 断言唯一定义见 `references/ingest-contract.md` 与 `references/data-integrity-gates.md`）。

### 4.2 GATE_FINAL 与晋升

`data/pipeline.md` 的 `# GATE_FINAL`（`DATA_QUALITY`）包含 `FinalSevenTables` 与 `FinalSingleFileJournal`（原生 `before_sql` 自动执行 `PRAGMA wal_checkpoint(TRUNCATE)` 与 `PRAGMA journal_mode = DELETE`，并断言 `journal_mode=delete` 且 `integrity_check=ok`，确保下游 `?mode=ro` 纯只读连接零 `-wal`/`-shm` 伴生文件）。确认两项 `violations=0` 后晋升至最终库：
```bash
[ -f "data/{销售日}/{matchId}.db" ] && cp "data/{销售日}/{matchId}.db" "data/{销售日}/{matchId}.db.previous"
cp data/.build/build.db "data/{销售日}/{matchId}.db" && rm -rf data/.build
```
失败时保留 `data/.build/build.db` 供检查，不动旧库。

## 5. 过验、交接与抗封禁令

- **交付物**：模式一交付 `data/{销售日}/meta.md` + `journal.md` 赛程段；模式二交付 `data/{销售日}/{matchId}.db`（七表、0 视图，`GATE_FINAL=0`，主客队与 `matchId` 一致）；模式三交付结构化 `ScoreRecord` 并更新 `meta.md`。Worker 只回传文件与证据，不写卷宗、不思考盘赔。
- **核心禁令与抗封纪律**（完整细则见 `references/data-integrity-gates.md`）：
  1. **零临时脚本与原样入库**：唯一生产脚本为 `scripts/ingest_spider.py`；禁止写任何临时脚本、`python -c` 或 `.txt` 中转；七表原样投影源值，禁止聚合估算或用行号代替时间戳。
  2. **单并发与隐身退避**：同一域名单并发（1.0–3.0s 随机抖动，`impersonate=safari184_ios`，403/429 指数退避）；任何端点失败或 `<18/21` 欧指缺失立即停线保留现场，严禁伪造 `[官方未开盘]` 或跨场补洞（仅缺 1～3 个非核心欧指 CID 时按 `PARTIAL` 继续）。

## 8. 参考文件

| 文件 | 何时读 | 读完回到 |
|---|---|---|
| `references/score-stream.md` | 模式三抓取完场赛果前 | Stage 2.5 |
| `references/ingest-contract.md` | 模式二抓取前；ETLX 前 | Stage 3 / Stage 4 |
| `references/data-integrity-gates.md` | 模式二抓取前 | Stage 3 |
| `references/worker-orders.md` | 主会话派单前 | Stage 3 |

参考文件只保持一级；不要把参考文件再链接到另一个参考文件。通用 Scrapling 安装、CLI、Docker、Shadow DOM、Spider 模板与迁移手册归 `scrapling-official`，本技能只保留项目适配规则。
