---
name: recommendation
description: "战报交付与串关总装：把 deep-analysis 的 announce 结果装成法定 7 列表、按联赛批量核验 Polymarket 真实链接、生成 2 串 1，并在交付前执行 Count(契约卡)≡N 与零 Shell 轨迹验签。用于「给推荐」「今天买什么」「推荐」或深度分析之后。"
metadata: { "emoji": "🎯" }
---

# 推荐输出（recommendation）

> **唯一职责**：终场零 Shell 验签与总装交付，不改判。阶段 2 已按 1 场 = 1 卡将全部 N 场契约卡落盘至 `data/{销售日}/cards/{matchId}.yaml`（并在 `journal.md` 写 1 行索引，兼容旧日内联卡）；本技能**只负责零 Shell 核验 `Count(cards) ≡ N`、按联赛批量核验 Polymarket 链接，并将 `## 推荐`（7 列表 + 2 串 1 + `paper-application`）追加写入 `journal.md`**，绝不改判、不补塞契约卡、不裸读 `.evoontology/trajectories/*.json`。

**默认玩法**：主人主玩 Polymarket 1X2，默认只推胜负平；亚盘、大小球、比分仅作依据，只有主人明确要求且赛前发布的玩法才单独统计。首选命中、双选覆盖、独立泊松（暂停）分别记录。

**术语**：`announce` = `deep-analysis` 交接包；`OO-EPC` = Goto 去水概率；`四维契约卡` = 首选与次选对冲 / 关键拍板 / 庄家假说与竞争解释 / 可推翻反证；`三端` = 胜/平/负。

## 0. 运行控制台

| # | 检查点 | 做什么 | 通过门 | 失败动作 |
|---|---|---|---|---|
| 1 | 接单 | 收齐本批 `announce` 与 Worker 终态，确认 N、场次、首选/次选、契约卡 | N 场均为 `completed`；资料验收通过 | `blocked`/`not_started`/缺场停线，只交中文阻断报告 |
| 2 | 热封存核验 | 凭阶段 2 主会话已封签的 `< 2 KB` 指针回执与 `finish_ontology_task` 完结凭证核验 N 场契约卡已落盘 `cards/{matchId}.yaml`（常规免全量重读 `cards/*.yaml` 全文，仅跨会话恢复时按顶部 `1..35` 行读取 `worker_receipt + comprehensive_assessment`） | `Count(契约卡) ≡ N`；缺卡停线 | 缺卡退回阶段 2 补写 `cards/{matchId}.yaml`，禁阶段 3 合并补塞 |
| 3 | 批量链接与组装 | 优先查 §1.2 内置 22 联赛 `series_id` 表（未收录至多调 1 次 `/sports`），按去重联赛用 PowerShell `.NET HttpClient + JavaScriptSerializer` 内存过滤拉取 Gamma 赛事 `(slug, title, startTime)` 匹配单场直达链接；映射 7 列表 | 列数、字段、链接全对，第 6 列单行零换行 | 回退对应卡片重拼或标链接态 |
| 4 | 零 Shell 验签 | 核验真实工具轨迹、无降级卡、无假链接、双盘自洽、Wiki 路由 | 全通过 | 报警并阻断 |
| 5 | 交付 | 在 `journal.md` 追加 `## 推荐` 与 2 串 1；直出唯一 7 列表 + 表底 2 串 1 | `cards/` 与 `## 推荐` 闭环；串关资格与组数按 §3.1 | 只补投递，不重算 |

**Worker 终态硬门**：仅 `cards/{matchId}.yaml` 内 `worker_receipt.state=completed`、官方回执有效且契约卡完整封存的场次计入分子（`ready_to_seal` 不计；旧卡缺回执标「历史回执未留存」）。任一场为 `blocked`/`not_started`/缺卡时，只输出“场次 / 阶段 / 最后动作 / 最后工具 / 错误类型 / 重试次数 / 处置”中文阻断报告，禁发 7 列表或 2 串 1。

## 1. 输入与边界

### 1.1 输入与场次口径

- **唯一输入**：`data/{销售日}/cards/{matchId}.yaml`（兼容旧日 `journal.md ## 深度分析`）及本批 `announce` 摘要；**不重写**推导正文。每场必含：发布时间、首选/次选、三端点概率、三端反证、主流机构初终盘、去水口径、伤停核实、泊松状态（暂停）。
- **资料闸门**：亚盘/欧指时序为空、缺三盘主流机构、或只有体彩静态无国际机构 → **停线**。伤停未核实可贴原句继续，禁写“全主力”。
- **全量与首/次选硬门**：`Count(进货) ≡ Count(工单) ≡ Count(推演) ≡ Count(契约卡) ≡ Count(交付行) ≡ N`；第 3 列**首选与次选必为两个不同结果**（全低信心仍全量出表；串关资格见 §3.1）。
- **零场与单场**：筛选后 0 场写空 `## 推荐`（早盘零场不短路晚盘；抓取失败禁走零场分支）；单场进 7 列表，2 串 1 写“今日仅 1 场，无法组串，建议单买”。

### 1.2 Polymarket 按联赛批量链接核验（Per-League Batched Event Link Lookup）

- **内置 22 联赛 `series_id` 速查表 + 内存三元组投影（防 39 MB JSON-RPC 管道溢出）**：只找对应场次的 **1 条主赛事交易链接**（`https://polymarket.com/event/{slug}`），**严禁拉取 CLOB 订单簿买一/卖一（`clob.polymarket.com/book`）或解析子盘口 `markets/clobTokenIds`**：
  1. **联赛 `series_id` 速查（免调 `/sports`）**：`欧国联(unl)=11446`、`英超(epl)=10188`、`西甲(lal)=10193`、`德甲(bun)=10194`、`意甲(sea)=10203`、`法甲(fl1)=10195`、`欧冠(ucl)=10204`、`欧联(uel)=10209`、`欧协联(conl)=10673`、`荷甲(ere)=10286`、`荷乙(ned2)=12353`、`葡超(por)=10330`、`英冠(elc)=10231`、`德乙(bun2)=10240`、`西乙(es2)=10243`、`意乙(itb)=10242`、`法乙(fl2)=10241`、`日职联(jap)=10360`、`日职乙(ja2)=10443`、`韩K联(kor)=10362`、`美职足(mls)=10189`、`世预赛(wcq)=10365`；**`日联杯`/`天皇杯`等未收录杯赛直接标 `[官方未开盘]`**。仅遇表外联赛时，整批至多调 **1 次** `https://gamma-api.polymarket.com/sports` 在内存过滤 `series`（用下方 `.NET HttpClient + JavaScriptSerializer` 投影，严禁用 `scrapling.make_request` 裸拉 157 KB `/sports`）。
  2. **按成交量倒序 + 仅投影 `(slug, title, startTime)`**：每个去重联赛仅调 **1 次** `GET https://gamma-api.polymarket.com/events?series_id={id}&active=true&closed=false&order=volume&ascending=false&limit=100`（必带 `order=volume&ascending=false` 防主赛事沉入 100 条截断外）。**严禁用 `scrapling.make_request` 直拉 `/events?series_id=...`**（单次未裁剪 JSON 达 39 MB 会撑爆 MCP stdio JSON-RPC 帧上限），**且严禁在 Windows PowerShell 5.1 中裸跑 `curl.exe ... | ConvertFrom-Json`**（`curl` SChannel 大包易触发 `(56) close_notify` 截断，且 PS 5.1 `ConvertFrom-Json` 不会自动拆箱数组并有体积上限）。必须使用纯内存 `.NET HttpClient + JavaScriptSerializer` 一次投影 `< 2 KB`：
     `Add-Type -AssemblyName System.Net.Http, System.Web.Extensions; [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $h = New-Object System.Net.Http.HttpClientHandler; $h.AutomaticDecompression = [System.Net.DecompressionMethods]::GZip -bor [System.Net.DecompressionMethods]::Deflate; $c = New-Object System.Net.Http.HttpClient($h); $c.Timeout = [TimeSpan]::FromSeconds(25); $c.DefaultRequestHeaders.Add("User-Agent","Mozilla/5.0"); $raw = $c.GetStringAsync("https://gamma-api.polymarket.com/events?series_id={id}&active=true&closed=false&order=volume&ascending=false&limit=100").GetAwaiter().GetResult(); $s = New-Object System.Web.Script.Serialization.JavaScriptSerializer -Property @{ MaxJsonLength = 104857600 }; $proj = @($s.DeserializeObject($raw) | Where-Object { $_['slug'] -notmatch '-(more-markets|exact-score|halftime-result|total-corners|first-to-score|player-props|both-teams-to-score)$' } | ForEach-Object { [pscustomobject]@{ slug = $_['slug']; title = $_['title']; startTime = $_['startTime'] } }); ConvertTo-Json -InputObject $proj -Compress`
  3. **真实开球时间配对与展示格式**：内存按对阵、主客顺序与真实开球时间 `startTime`（严禁用 `startDate`/`endDate` 当开球日）配对。第 2 列与第 7 列复用同一 `polymarketUrl`（不挂球探页）。第 7 列格式：`[{主队 vs 客队}](https://polymarket.com/event/{slug})`；未收录写 `[官方未开盘]`；失败写 `[链接未核验]`（队名纯文字）；已关闭写 `[已关闭/不可交易]`。严禁猜 slug。

## 2. 法定 7 列

| 列 | 表头 | 规则 |
|---|---|---|
| 1 | 场次/时间 | 编号 + 开球时间；编号缺失写 `-` |
| 2 | 对阵双方 | 主队 vs 客队；与 `.db` 双向核验，链接见 §1.2 |
| 3 | 胜负平 | **首选 + 次选**，两项不同，不折行；禁写“终审人话指令” |
| 4 | 让球 | 亚盘主盘口与净胜球推演选项（如 `主-0.25 谨慎防平`）；体彩仅作辅助，不脑补让球数 |
| 5 | 胜/平/负点概率（OO-EPC去水） | `胜 XX.X% / 平 XX.X% / 负 XX.X%`（禁 `0.xx` 小数；未执行写“未执行”，禁写“真实赛果剧本”） |
| 6 | 庄家诱盘破译 | **人类友好单行精炼版（60~90字）**：用大白话写清【核心伤停/背景 + 两类以上国际流派(`平博(177)`/`皇冠(545)`/`澳彩(80)`，体彩`1129`仅软辅助)初终盘与水位动作 + 庄家意图与落槌】；**严禁在单元格内出现换行符（`\n`）或反引号代码键名（如 `` `最新客胜赔率=2.17` ``），确保终端表格一眼看懂**（完整轨迹封存于 `cards/{matchId}.yaml`） |
| 7 | Polymarket 真实链接 | 链接格式与不可用状态见 §1.2 |

- 只交唯一一张 7 列表（2 串 1 放表底，严禁分两张表）；比分、亚盘、大小球默认只作依据。

## 3. 执行与交付门禁

### 3.1 机械组装、双盘自洽与 2 串 1 硬规则

1. **机械单射**：按 `matchId` 从契约卡原样映射 7 列字段，不手打、不改判；主人要过程时转发卡片摘要。
2. **双盘自洽门禁（Constantinou 2022 Hard-Lock）**：让球选受让方不败（让负/让胜）时，第 3 列胜负平双选必含受让端（平局或受让胜），分裂立即拦截！
3. **2 串 1 必出硬规则**：有效未开赛场次 `N >= 2` 且至少两场符合串关风险条件时，**表底必出 `2~3` 组「2 串 1」**（每组每场仅**单一确定选项**，禁塞双选；第 1 组**稳健 2 串 1** = 最高确定性首选；第 2~3 组**次稳对冲 / 博高赔混投** = 胜负平×让球混投或冷平/让平；慎串 ⚠️ 不入；算不出联合概率写“缺失”）。不足两场可组串时输出 `0` 组并写明数量与原因；单场首选与次选仍须全量交付。

### 3.2 零 Shell 验签与追加落盘（Pre-Render Validation Gate）

1. **阶段 2 单卡落盘校验**：进入阶段 3 时，全部 N 场须已写入 `data/{销售日}/cards/{matchId}.yaml`（兼容旧日 `journal.md ## 深度分析`）；`ready_to_seal`/`retry_pending` 或仅含阻断诊断的不计卡。通过下方验签后，**仅在 `journal.md` 末尾追加 `## 推荐`（7 列表 + 2 串 1 + `paper-application`）**，严禁阶段 3 把长卡再写进 `journal.md`。
2. **零 Shell 轨迹验签与防空洞门禁**：
   - 汇总 Worker 终态：仅 `completed` 计入 `Count(cards)`；含 `blocked` / `not_started` 立即停线交阻断报告；
   - 核验每卡 `data_ref` 本体身份、版本、覆盖清单与硬约束通过标记完整封存，复用卡内回执；仅回执缺失时用 `data_ref.task_completion` 原参数幂等重放 `finish_ontology_task`，禁按场轮询或裸读轨迹 JSON；
   - **时点验签**：卡内 `data_ref.odds_cutoff`、`db_sha256` 与主会话交付的本批 M1 公开凭证一致；只核对凭证，不自行改截止、换阶段或读取提供方私有实现；
   - **Wiki 路由校验**：`wiki_scan` 含完整九路由扫描记录，`wiki_hits` 数组必须存在、允许为空；复用阶段 2 已核对的采纳依据或原 `competing_explanation` 中的无适用项／反证排除理由。有采纳项时核对路径与章节、stable（含缺省）、否定自检、当场证据及 `effect`；`matched` 是路由匹配数，不要求等于采纳项数。缺扫描或用空数组掩盖缺证仍退回分析工位；必要时只读原卡对应段，不重读全库或改判，具体使用核对归 [分析工位 3](../deep-analysis/SKILL.md#工位-3wiki-渐进路由--10-步推演核心准则已内联-02-三盘定价-核心标尺)。
   - **防降级校验**：必含 `regime`、`market_vector`（含 `delta_w_late`、`delta_over_late`）、图谱基因、四维契约卡与十步实证（含四时点轨迹与首发/伤停核实，禁空洞占位）。任一不符按 `blocked` 拦截。
3. **推送**：全通过后落盘并直出唯一 7 列表 + 2 串 1（超 4000 字符用 `⬇️ 接下文` / `⬆️ 接上文` 拆条；原样保留分析卡的赛前、赛中、开球后发布或已知答案复演标签）。

## 4. 输入→输出与阻断示例（泛化占位，禁写历史队名）

### 4.1 输入契约卡节选（`data/{销售日}/cards/100001.yaml`）

```yaml
worker_receipt: { state: "completed", matchId: "100001", task_id: "task_demo_01", db_sha256: "DEMO_SHA256", ontology_version: "ontology_v9", last_tool: "finish_ontology_task" }
announce:
  comprehensive_assessment:
    match_header: "周日001 | 100001 | 主队A vs 客队B | 开球 MM-DD HH:MM"
    picks: { 1x2_primary: "平", 1x2_secondary: "负", ah: "主队A +0.5", ou: "小2.5" }
    oo_epc_probabilities: "胜 24.84% / 平 22.91% / 负 52.25%（平博177）"
    poisson_status: "暂停（未算）"
  memory_summary:
    card_version: 3
    identity: { matchId: "100001", league: "示例甲", homeTeam: "主队A", awayTeam: "客队B", kickoffTime: "MM-DD HH:MM" }
    regime: { ah_tier_and_refund: "客让(-0.5) ; full_refund", ou_tier: "中性(2.5)" }
    market_vector: { delta_w_late: "+0.14", delta_over_late: "+0.03" }
    wiki_scan: { table: "index.md#三", rows: 9, matched: 1 }
    wiki_hits: [{ page: "playbooks/demo.md", status: "stable", not_check: "passed", trigger: "平赔压低至2.95且客水+0.14", effect: "约束首选与次选的比较；泛化示例，实际须定位真实章节" }]
    data_ref: { constraints_failed: 0, seven_tables_zero_truncation: true, task_completion: { status: "completed" } }
    ten_steps: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    falsifiers: [{ id: "F1", trigger: "平博47客让-0.5水跌破<=0.82", deadline: "按本次反证约定填写实际核验截止时间（ISO-8601，带时区）" }]
```

### 4.2 正常交付输出（7 列表 + 2 串 1）

直接复用 §2 表头；单行示例与表底 2 串 1：
```markdown
| 周日001 MM-DD HH:MM | [主队A vs 客队B](https://polymarket.com/event/league-home-away-yyyy-mm-dd) | 首选：**平局**｜次选：**客胜** | **[+1] 让胜** | 胜 24.84% / 平 22.91% / 负 52.25% | 【初盘】客让半球0.79 →【中盘】客水0.93，主胜欧指下跌 →【临盘】抬客胜送水，防主队拿分 | [主队A vs 客队B](https://polymarket.com/event/league-home-away-yyyy-mm-dd) |

- 稳健 2 串 1：主队A vs 客队B 平局（4.08） × 主队C vs 客队D 胜（1.85）｜联合 11.74%
- 博高赔混投 2 串 1：主队A vs 客队B [+1]让胜（1.72） × 主队C vs 客队D 平局（3.12）｜联合 15.80%
```

### 4.3 停线阻断输出示例（`N=3` 但 `Count(cards)=2` 时禁发残表）

```markdown
⛔ 阶段 3 阻断报告（缺卡停线，禁发 7 列表 / 2 串 1）
- 场次：100003（主队E vs 客队F）｜阶段：阶段 3 热封存核验
- 最后动作：核验 cards/100003.yaml｜最后工具：read_file
- 错误类型：worker_receipt.state=ready_to_seal（未完结封卡）｜重试次数：0
- 处置：已退回阶段 2 执行官方 Task 完结与单卡热封存后再重进阶段 3。
```

## 5. 特殊场景与禁入红线

- **特殊场景**：追问已分析单场直接给该行，未分析转 `deep-analysis`；扩展亚盘/大小球/比分时仅出与 1X2 自洽比分；链接失败重试 1 次；停止时保留状态；零/单场按 §1.1。
- **红线**：不重做分析、不改首/次选/让球/点概率；不缩表、不拆两表、不漏 2 串 1；不伪造链接/回执/契约卡；禁写临时脚本或 `.txt` 中转。

## 6. 交接

```yaml
delivery:
  table: "唯一单张法定 7 列，N 行"
  parlay: "表底 2 串 1：按 §3.1 的资格与组数规则；不影响 N 场单场交付"
  links: "Polymarket 单场直达链接（按联赛批量 Gamma 匹配 slug）及状态"
  gate: "Count(进货) == Count(工单) == Count(推演) == Count(cards/{matchId}.yaml) == Count(交付行) == N"
  memory: "cards/{matchId}.yaml + journal.md(索引 + ## 推荐 + paper-application)"
  counts: {ingested: N, work_orders: N, analyzed: N, cards: N, delivered: N}
```
