---
name: recommendation
description: "战报交付与串关总装：把 deep-analysis 的 announce 结果装成法定 7 列表、按联赛批量核验 Polymarket 真实链接、生成 2 串 1，并在交付前执行 Count(契约卡)≡N 与零 Shell 轨迹验签。用于「给推荐」「今天买什么」「推荐」或深度分析之后。"
metadata: { "emoji": "🎯" }
---

# 推荐输出（recommendation）

> **唯一职责**：终场零 Shell 验签与清爽总装交付，不改判。在进入本技能（阶段 3）之前，全部 N 场 `announce` 与四维认知契约卡已在阶段 2 按“1 场 = 1 次原子封存（1-Match = 1-Card）”逐场实时落盘至 `data/{销售日}/cards/{matchId}.yaml`（同时在 `data/{销售日}/journal.md` 写入 1 行索引，历史旧日期兼容内联 `journal.md ## 深度分析`）；本 skill **只负责零 Shell 核验 `Count(cards) ≡ N`，按联赛批量核验 Polymarket 链接，随后单独将 `## 推荐`（法定 7 列表 + 2 串 1 + `paper-application`）追加写入 `journal.md`**，绝不改判、绝不在阶段 3 补写或合并封存契约卡、绝不裸读 `.evoontology/trajectories/*.json`。

**默认玩法**：主人主玩 Polymarket 1X2，默认只推荐胜负平；亚盘、大小球、比分只作分析依据，不自动计为投注推荐。只有主人明确要求且赛前实际发布的其他玩法才单独统计；标注观望的不计入命中。首选命中、双选覆盖、独立泊松（暂停）分别记录，不互相替代。

**术语**：`announce` = `deep-analysis` 交接包；`OO-EPC` = Goto 去水概率；`四维契约卡` = 首选与次选对冲 / 关键拍板 / 庄家假说与竞争解释 / 可推翻反证；`三端` = 胜/平/负。

## 0. 运行控制台

| # | 检查点 | 做什么 | 通过门 | 失败动作 |
|---|---|---|---|---|
| 1 | 接单 | 收齐本批 `announce` 两段与 Worker 终态，确认 N、场次、首选/次选、契约卡 | N 场均为 `completed`；资料验收通过 | `blocked`/`not_started`/缺场停线，只交中文阻断报告，不交 7 列表 |
| 2 | 热封存核验 | 核验 N 场契约卡已逐场落盘 `data/{销售日}/cards/{matchId}.yaml`（历史兼容 `journal.md ## 深度分析`）；核验 `ten_steps=10`、`regime`/`market_vector` 齐全、`falsifiers` 非空量化且非空洞 | `Count(契约卡) ≡ N`；缺卡或空洞停线 | 缺卡直接退回阶段 2 逐场补写 `cards/{matchId}.yaml`，严禁阶段 3 合并补塞 |
| 3 | 批量链接与组装 | 整批最多 1 次 `/sports` 查 `series_id`，按**不重复联赛**以 `order=volume&ascending=false` 批量拉取 Gamma 链接，用 `startTime`/`gameStartTime` 匹配并以 CLOB `max(bids)/min(asks)` 核验深度；映射法定 7 列表（第 6 列单行 60~90 字零换行） | 列数、字段、链接格式全对，终端无折行 | 回退对应卡片重拼或标注链接态 |
| 4 | 零 Shell 验签 | 核验真实工具轨迹、无降级卡、无假链接、双盘自洽、Wiki 路由 | 全通过 | 报警并阻断 |
| 5 | 交付 | 在 `journal.md` 追加 `## 推荐` 与 2 串 1；直出唯一 7 列表 + 表底 2 串 1；记投递状态 | `cards/` 与 `## 推荐` 闭环；`N>=2` 且非全观望含 2~3 组 2 串 1 | 只补投递，不重算 |

**Worker 终态硬门**：只有对应 `cards/{matchId}.yaml` 内（顶层或 `data_ref` 下）`worker_receipt.state=completed`、官方回执有效且四维契约卡已完整封存的场次才计入推荐分子。`ready_to_seal` 不计；旧卡缺回执标「历史回执未留存」（历史查看仅原样回显，不作新批推荐）。任一场为 `blocked`/`not_started`/缺卡/只有阻断诊断时，只输出“场次 / 阶段 / 最后动作 / 最后工具 / 错误类型 / 重试次数 / 处置”中文阻断报告，禁止发 7 列表或 2 串 1。

## 1. 输入与边界

### 1.1 输入与场次口径

- **唯一输入**：`data/{销售日}/cards/{matchId}.yaml`（历史回溯兼读 `journal.md ## 深度分析`）及本批 `announce` 摘要；**不再重写**推导正文。每场必含：发布时间、首选/次选、三端点概率、三端关键反证、主流机构初终盘、去水口径、伤停核实、泊松状态（暂停）。
- **资料闸门**：亚盘/欧指时序为空、缺三盘主流机构、或只有体彩静态无国际机构 → **停线**。伤停未核实可贴原句继续，禁写“全主力”。
- **全量与首/次选硬门**：`Count(进货) ≡ Count(工单) ≡ Count(推演) ≡ Count(契约卡) ≡ Count(交付行) ≡ N`；第 3 列**首选与次选必为两个不同结果**（全低信心仍全量出表，2 串 1 写观望）。
- **零场与单场**：筛选后 0 场写空 `## 推荐`（早盘零场不短路晚盘；抓取失败禁走零场分支）；单场进 7 列表，2 串 1 写“今日仅 1 场，无法组串，建议单买”。

### 1.2 Polymarket 按联赛批量链接核验（Per-League Batched Gamma + CLOB）

- **整批至多 1 次 `/sports` 映射 + 按联赛批量发现**：对本批 N 场提取去重后的联赛集合：
  1. **联赛枚举（单批≤1次）**：未掌握官方 `series_id` 时，整批最多发起 **1 次** `GET https://gamma-api.polymarket.com/sports`（带 `Accept-Encoding: gzip`）拿全批联赛的 `series_id`（若已知明确 `slug`，可直查 `GET /events?slug={slug}`；禁用模糊搜词猜词）。
  2. **按成交量倒序防截断**：每个去重联赛仅调用 **1 次** `GET https://gamma-api.polymarket.com/events?series_id={id}&active=true&closed=false&order=volume&ascending=false&limit=100`（`limit>50` 须带 `Accept-Encoding: gzip`）。Polymarket 事件常带占位 `startDate`，必须按 `order=volume&ascending=false` 排序，防止真实 1X2 盘口沉到 100 条截断之外。
  3. **真实开球时间窗口匹配**：内存按对阵、主客顺序、1X2 与**真实开球时间**（优先取 event 的 `startTime`，缺省取嵌套 market 的 `gameStartTime`；**严禁用列表页 `startDate`/`endDate` 充当开球日**）逐场配对；未收录该联赛或未开出该场写 `[官方未开盘]`。
- **CLOB 真实买一/卖一算价与展示格式**：匹配成功后取官方 `slug` 与 `tokenId`，调用 `GET https://clob.polymarket.com/book?token_id={tokenId}`。**禁止直取 `bids[0]`/`asks[0]`**（CLOB `/book` 返回的 `bids` 升序、`asks` 降序，最优盘口在数组末尾），须全档位取 `best_bid = max(price)`、`best_ask = min(price)` 核验买卖深度与可交易性。第 2 列队名与第 7 列复用同一 `polymarketUrl`（不挂球探页）。第 7 列格式：`[{主队 vs 客队}（{价}¢/{倍}倍）](https://polymarket.com/event/{slug})`；确未收录写 `[官方未开盘]`；请求失败/未确认写 `[链接未核验]`（队名纯文字）；已关闭写 `[已关闭/不可交易]`。严禁猜 slug 或编链接。

## 2. 法定 7 列

| 列 | 表头 | 规则 |
|---|---|---|
| 1 | 场次/时间 | 编号 + 开球时间；编号缺失写 `-` |
| 2 | 对阵双方 | 主队 vs 客队；与 `.db` 双向核验，链接见 §1.2 |
| 3 | 胜负平 | **首选 + 次选**，两项不同，不折行；禁止写“终审人话指令” |
| 4 | 让球 | 亚盘主盘口与物理净胜球三维推演选项（如 `主-0.25 谨慎防平`）；体彩仅作软辅助，不强求 `letBall`、禁止脑补让球数 |
| 5 | 胜/平/负点概率（OO-EPC去水） | `胜 XX.X% / 平 XX.X% / 负 XX.X%`（禁止 `0.xx` 小数；未执行写“未执行”，禁止写“真实赛果剧本”） |
| 6 | 庄家诱盘破译 | **人类友好单行精炼版（60~90字）**：用流畅大白话写清【核心伤停/背景 + 两类以上国际流派机构(`平博(177)`/`皇冠(545)`/`澳彩(80)`，体彩(`1129`)仅作软辅助不强制)初终盘与水位关键动作 + 庄家真实意图与落槌结论】；**严禁在单元格内出现任何换行符（`\n`）或反引号代码式键名（如 `` `最新客胜赔率=2.17` ``），确保终端表格一眼看懂、绝不撑爆乱码**（完整四时点轨迹封存于 `cards/{matchId}.yaml`） |
| 7 | Polymarket 真实链接 | 链接格式与不可用状态见 §1.2 |

- 只交唯一一张 7 列表（2 串 1 放表底，严禁分核心/次级两张表）；比分、亚盘、大小球默认只作分析依据。

## 3. 执行与交付门禁

### 3.1 机械组装、双盘自洽与 2 串 1 硬规则

1. **机械单射**：按 `matchId` 从契约卡原样映射 7 列字段，不手打、不改判；主人要过程时转发卡片摘要。
2. **双盘自洽门禁（Constantinou 2022 Hard-Lock）**：让球选受让方不败（让负/让胜）时，第 3 列胜负平双选必须包含受让端（平局或受让方胜），发现分裂立即拦截退回！
3. **2 串 1 必出硬规则**：本批有效未开赛且非观望场次 `N >= 2` 时，**表底必出 `2~3` 组「2 串 1」**（每组每场仅**单一确定选项**，禁塞双选；第 1 组**稳健 2 串 1** = 最高确定性首选；第 2~3 组**次稳对冲 / 博高赔混投** = 支持胜负平×让球混投或冷平/让平；慎串 ⚠️ 不入；算不出联合概率写“缺失”）。仅 `N < 2` 或全场观望输出 `0` 组并写原因。

### 3.2 零 Shell 验签与追加落盘（Pre-Render Validation Gate）

1. **阶段 2 单卡落盘校验**：进入阶段 3 时，全部 N 场必须已由阶段 2 写入 `data/{销售日}/cards/{matchId}.yaml`（历史兼容 `journal.md ## 深度分析`）；仍处于待终结状态（如 `ready_to_seal`/`retry_pending`）或仅含阻断诊断的场次不计卡。主会话通过下方验签后，**仅在 `journal.md` 末尾追加写入 `## 推荐`（7 列表 + 2 串 1 + `paper-application`）**，严禁阶段 3 把全套长卡再写入 `journal.md`。
2. **零 Shell 轨迹验签与防空洞门禁**：
   - 汇总 Worker 终态：仅 `completed` 计入 `Count(cards)`；含 `blocked` / `not_started` 立即停线交阻断报告；
   - 核验每卡 `data_ref` 内的本体身份、版本、覆盖清单与硬约束通过标记已完整封存，复用卡内已有回执；仅回执缺失时用 `data_ref.task_completion` 原参数幂等重放 `finish_ontology_task`，禁按场轮询或裸读轨迹 JSON；
   - **Wiki 路由校验**：必含非空 `wiki_scan` 与 `wiki_hits` 命中凭证（含页面路径、稳定状态、否定自检通过及引用当场数字）；
   - **防降级校验**：必含 `regime`、`market_vector`（含 `delta_w_late`、`delta_over_late`）、图谱认知基因、四维契约卡与十步实证字段（含四时点变盘轨迹与首发/伤停核实，禁空洞占位）。任一不符按 `blocked` 拦截。
3. **推送**：全通过后落盘并直出唯一 7 列表 + 2 串 1（超 4000 字符用 `⬇️ 接下文` / `⬆️ 接上文` 拆条；开球后标“迟到报告”）。

## 4. 输入→输出与阻断示例（泛化占位，禁写历史队名）

### 4.1 输入契约卡节选（`data/{销售日}/cards/100001.yaml`）

```yaml
worker_receipt: { state: "completed", matchId: "100001", task_id: "task_demo_01", db_sha256: "DEMO_SHA256", ontology_version: "ontology_v8", last_tool: "finish_ontology_task" }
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
    wiki_scan: { matched: 1 }
    wiki_hits: [{ page: "playbooks/demo.md", status: "stable", not_check: "passed", trigger: "平赔压低至2.95且客水+0.14" }]
    data_ref: { constraints_failed: 0, seven_tables_zero_truncation: true, task_completion: { status: "completed" } }
    ten_steps: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    falsifiers: [{ id: "F1", trigger: "平博47客让-0.5水跌破<=0.82", deadline: "开球前30m" }]
```

### 4.2 正常交付输出（7 列表 + 2 串 1）

直接复用 §2 表头；单行示例与表底 2 串 1：
```markdown
| 周日001 MM-DD HH:MM | [主队A vs 客队B](https://polymarket.com/event/league-home-away-yyyy-mm-dd) | 首选：**平局**｜次选：**客胜** | **[+1] 让胜** | 胜 24.84% / 平 22.91% / 负 52.25% | 【初盘】客让半球0.79 →【中盘】客水0.93，主胜欧指下跌 →【临盘】抬客胜送水，防主队拿分 | [主队A vs 客队B（平局 24.5¢ / 4.08倍）](https://polymarket.com/event/league-home-away-yyyy-mm-dd) |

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

- **特殊场景**：追问已分析单场直接给该行，未分析转 `deep-analysis`；调整高亮时后台仍全量闭环；要求扩展亚盘/大小球/比分时仅出与 1X2 自洽比分；链接失败重试 Gamma/CLOB 一次；停止时保留状态不扩搜；零/单场按 §1.1。
- **红线**：不重做分析、不改首/次选/让球/点概率；不缩表、不设候补池、不拆两表、不漏 2 串 1；不伪造链接/回执/契约卡；不写临时脚本或 `.txt` 中转。

## 6. 交接

```yaml
delivery:
  table: "唯一单张法定 7 列，N 行"
  parlay: "表底 2 串 1：N>=2 时必出 2~3 组（仅 N<2 或全观望时为 0 组）"
  links: "Polymarket 链接（按联赛批量 Gamma + CLOB 深度核验）及状态"
  gate: "Count(进货) == Count(工单) == Count(推演) == Count(cards/{matchId}.yaml 契约卡) == Count(交付行) == N"
  memory: "cards/{matchId}.yaml + journal.md(索引 + ## 推荐 + paper-application)"
  status: "处理状态 / 方法证据 / 统计写入 / 投递状态"
  counts: {ingested: N, work_orders: N, analyzed: N, cards: N, delivered: N}
```
