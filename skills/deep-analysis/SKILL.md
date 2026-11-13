---
name: deep-analysis
description: "深度分析技能：通过 EvoOntology 只读看数，按 10 步完成胜平负、让球与大小球推演，写【图谱认知基因】与【四维认知契约卡】，输出 announce 交接。用于「深度分析」「分析这场比赛」「详细看看」或赛程索引与进货之后。不抓取、不落库、不写卷宗、不排版交付表。"
metadata: { "emoji": "📊" }
---
# 深度分析（deep-analysis）

## 运行指挥台

| 状态 | 下一步 | 过门条件 | 失败动作 |
|---|---|---|---|
| 接单 | 核对工单、身份与证据时点 | 工单完整、身份一致、证据时点明确 | 身份不符、工单残缺或证据无法核实 → 返回缺口 |
| 看数 | 建 Evo Task，按 `01 §1.2–1.4` 完成全维概念接地、法定做市商名册核销与七表动态查询 | 概念全接地、七表（含 3 张 `*变盘` 表与 `阵容`+`伤停`）全查询、`coverage_status` 无 Gap/Block、时序成立 | 看不见、漏解概念、漏查变盘/阵容表、核销不完整或时序断裂 → 停线 |
| 推演 | 按固定 10 步走完，三端都写证据 | 10 步齐全，三端为何出/为何不出写清，Graphify 三触点已查 | 证据不足、未查图谱或时序矛盾 → 回看数补证；仍不足 → 停线 |
| 落槌 | 过落槌五问，定首选/次选 | 三端裁决成立，首选≠次选，点概率合法 | 五问答不清或证据打架 → 停线，不交付 |
| 交接与热封存 | 写两张卡，调 `finish_ontology_task` 锁死最终裁决，装 `announce` 两段并由主会话**当场立即追加热封存入 `data/{销售日}/journal.md` 的 `## 深度分析`** | 字段齐全，`final_answer.verdict` 与 `decision` 100% 一致，已完成本场热封存 | 字段缺失、裁决不一致或未当场热封存 → 停线，回落槌修正 |

**唯一停线总则**：任何硬门失败 → 停线；Graphify/论文不可用只降级并记录；不得用常识补赔率。停线只回到上一工位或主会话，不跨阶段硬推。

**阅读顺序**：先本页状态，再当前工位四格，再按读取门读当前 reference；不跳读。

**阶段 2 Worker 可靠性**：多场子代理与主会话直推均先读 `references/04-Worker可靠性协议.md`；该册是状态、进度、超时、整场重试与恢复的唯一操作真家。本技能仍只负责看数、推演和 `announce`，不拥有卷宗写入。

```text
接单: 核对 work_order + 开球时间 + 主客队 + 证据时点
看数(遵循 ruc-datalab/EvoOntology 官方 Active Access 协议，后台静默执行，严禁在聊天框刷屏播报“X条零截断 SQL 已完成”口号，严禁提前 finish_ontology_task):
  Step A: 复用/启动 Evo Task -> browse_semantics + resolve_ontology_task(每批<=5，按需接地七表映射与约束)
  Step B: 静默调用 execute_ontology_query 零截断读取七表全量与变盘关键帧/四时点导数(确保每次返回 result.truncated == false；若遇 error 或 truncated: true 自动修正查询参数重试)
  Step C: 唯一单次调用 devig_oo_epc_batch(items=21家机构，严禁再调单点 devig_oo_epc) + mcp__graphify__query_graph
推演: 读 wiki/index.md §三 路由表 -> 按需最多点开 2~3 篇真实命中的 wiki/ 卡片 -> 走完10步三维落槌
交接与单场原子热封存(1-Match = 1-Patch Hard Lock): 每定稿 1 场的 decision 后立即调用该场 finish_ontology_task(获取官方内存完成回执，确保 final_answer.verdict 与 decision 100% 一致) -> 组装本场 announce 两段 -> 趁本场记忆最鲜活时当场立即单独执行 1 次 apply_patch 追加写入 data/{销售日}/journal.md 的 `## 深度分析` -> 本场落盘成功后才准处理下一场(严禁将 2 场及以上契约卡合并成一个 patch，严禁等全部场次算完再与 7 列表一起集中封存，严禁调用 exec_command 裸读 .evoontology/trajectories/*.json)
```

**禁止**：跳读、无回执继续、旧快照补洞、人类简报当输入、夹带展示表、向用户刷屏喊内部 SQL 打卡口号、用 `exec_command` 裸读 `.evoontology/tasks/*.json` 或 `.evoontology/trajectories/*.json`。

工具错误与截断先按 `01` 修正本次调用；整场失败、失联、迟到回执与重试预算只按 `04` 处理，不让 Worker 自行重跑整批。

**参考文件与读取门**

| 进入 | 必读 | 回执 | 回到 |
|---|---|---|---|
| 工位 2：看数 | `references/01-看数与物理基准.md` | `REF01_LOADED` | 工位 2 |
| 阶段 2 Worker 派单/恢复 | `references/04-Worker可靠性协议.md` | `WORKER_PROTOCOL_LOADED` | 主会话调度器 |
| 第 1~3 步 | `references/02-三盘定价.md` + `wiki/index.md` §三 路由表 | `REF02_LOADED` + `WIKI_INDEX_LOADED` | `3.0` 索引第 1~3 步 |
| 第 1~6 步（写盘前） | `references/03-裁决与交接.md` 的 W1–W7 | `REF03_LOADED` | `3.0` 索引第 1~6 步 |
| 第 4~6 步 | `references/01-看数与物理基准.md` | `REF01_LOADED` | `3.0` 索引第 4~6 步 |
| 第 7~10 步 | `references/03-裁决与交接.md` + `wiki/index.md` §三 路由表 | `REF03_LOADED` + `WIKI_INDEX_LOADED` | `3.0` 索引第 7~10 步 |
| 工位 5：交接 | 若 `REF03_LOADED` 不在日志，补读 `03` | `REF03_LOADED` | 工位 5 |

`第 N 步` 指十步推演；`步骤 1` 指看数入口。执行细节在 `references/`，做市战法库（`wiki/playbooks/01..11`）、精算与复盘评估概念（`wiki/concepts/01..12`，含内化的 19 篇论文永久学术 URI 与物理页码原句锚点）及活跃待验证池内聚于 `wiki/index.md`。缺少 `loaded_ref` / `return_to` 回执视为未读停线。

**Wiki 强制触发与渐进式披露（禁止只挂名不读，禁止全量鲸吞，强制核验 OKF `status: stable` 与 `not:` 排除边界）**：每次推演必须实际打开 `wiki/index.md` §三「盘赔微元特征快速路由表」，用当场初盘/中盘/临盘的真实水位、四时点末段导数 `delta_w_late` 与赔率逐行比对；命中任一行就把对应 `concepts/0X-*.md` 或 `playbooks/0X-*.md` 读进上下文（遵循 OKF v0.2 §8 渐进式披露原则：**每场最多只准按需点开当场命中的 2~3 篇 `wiki/` 卡片**，严禁把未命中的其余卡片全量 `read_file` 塞满上下文），并校验该页 YAML frontmatter 满足 `status: stable` 且本场 `regime` / `market_vector` 未触碰其结构化 `not:` 排除边界（若命中 `not:` 排除项则按其 `instead` 转向对应战法，严禁强套；`status: draft | deprecated` 条目严禁作为正式裁决依据）。结果写进契约卡 `wiki_hits`：命中写 `[{page: "playbooks/05-draw-compression-lock", status: "stable", not_check: "passed", trigger: "...", effect: "..."}]`；未命中写 `[]`，并在 `wiki_scan` 记 `{table: "index.md#三", rows: 9, matched: 0}`。只写“按需参考”而拿不出 `wiki_hits` 的推演，视为未使用知识库，`recommendation` 退回。

**核心术语**

- **核销**：在 Evo Task 内按 `01 §1.2` 动态分批完成语义接地与做市商核销（每批 `<=5`）；`roster_target` / `resolved_count` / `euro_coverage` 写入 `data_ref`；`skipped ≡ []` 且 `coverage_status` 完整方为合格。
- **欧指覆盖分级（硬规则）**：实到 **21/21 = FULL**；**18–20/21 且缺项不含核心 4 家 = PARTIAL**（列缺项、信心不高于「中」、不做串关核心）；**<18 或核心 4 家缺一 = BLOCKED**（停线）。
- **OO-EPC**：`sports-math` 的 `devig_oo_epc_batch`（全量 21 家机构唯一批量去水工具；单点 `devig_oo_epc` 仅作无 `ev_sql_02` 时的异常补算兜底）去水概率；是市场映射，不是最终预测。
- **三端**：胜、平、负都写“为何出/为何不出”；平局必须写客胜更弱的当场证据。

**边界**：本技能只做看数、推演、写卡、交接；不抓取、不落库、不改 Evo 环境、不写卷宗、不排版交付表。数据只经 EvoOntology 官方工具；Graphify 查三个固定触点。

## 工位 1：接单

**做什么**：核对工单、开球时间、比赛身份与本次分析目的。

**过门条件**：工单齐全、身份一致、证据时点明确；不因临近开球省略工序。

**失败动作**：身份不符、工单残缺或证据无法核实 → 交回主会话补齐；不因已开赛、已完场或途中开球停线。

### 接单门（四问）

1. **数据源是否本场**：M1 凭证 `比赛ID` / 主队 / 客队与工单 `matchId` / `homeTeam` / `awayTeam` 逐字一致？未过 → 停线。
2. **七表事实是否到手**：`欧指`、`欧指变盘`、`亚盘`、`亚盘变盘`、`大小球`、`大小球变盘`、`球队基本情况` 在 Evo 中可见？
3. **Evo/Graphify 是否可用**：Evo Task 能否建立，Graphify 能否查询？
4. **数据边界与停线**：七表之外公开数据按设计跳过，不补不编；Evo 不可见、`coverage_status` 不完整、时序不成立或证据不足 → 停线。

### 工单与分析师契约

`work_order` 必含并原样保留：`matchId`、`league`、`kickoffTime`、`homeTeam`、`awayTeam`、`analysisUrl`、`lotteryNumber`、`status`、`ingestSpec`、`zeroExplorationRule`、`evoontologyRetina`、`contextSummary`、`method_notes`（`adopted_methods` / `active_hypotheses` / `league_profile`）、`prior_contract_card`（填满的输入 `work_order`、输出 `announce` 与停线完整样例见 `references/03-裁决与交接.md`）。

- **子代理派单零 SQL 硬编码律（对齐官方 `_MAX_RESOLVE = 5` 动态接地协议）**：主会话在 `N >= 3` 派发单场子代理工单时，只传递场次身份与预建 `evo_task_id`，**严禁在派单提示词中手写任何 `SELECT` 语句或臆造表名**；子代理必须严格按 `references/01-看数与物理基准.md §1.2.2` 分 **2 批**（每批 `len(mentions) <= 5`，防止触发官方 `_MAX_RESOLVE = 5` 的 `skipped` 截断）调用 `resolve_ontology_task`，完全从激活本体返回的 `mappings` 与 `evidence` 动态获取真实中文七表查询。

- **方法校准与临盘复核**：读取 `method_notes` 与 `prior_contract_card`（缺失时读本技能 `wiki/index.md`）；只通过 EvoOntology 读本场七表，不读原始 SQLite、不读 `{matchId}.md`、不写临时脚本。
- **分析时点与防未来函数**：默认用新抓证据重推：未开赛看赛前，已开赛看可核实局势，完场后标「已知答案复演」；赛果审计归 `post-review`。仅明确要求还原历史判断或盲测时，才将赔率、伤停与基本面限定于指定时点当时可用的证据，不能只剔除滚球行。复用 `odds_cutoff` 与实际分析时间说明边界；途中开球继续完成原证据分析并标「开球后发布」，不冒充赛前发布；已知答案或开球后发布的结果不计原赛前成绩，已知答案不计盲测。赛前语义不冒充滚球能力，缺证据如实说明。

## 工位 2：看数

**做什么**：建 Evo Task，按 `references/01-看数与物理基准.md §1.2–1.4` 及官方 `ontology-interaction-protocol.md` 静默完成语义接地（`<= 3` 次调用）与 `execute_ontology_query` 零截断查齐本场七表（覆盖七表全维度与四时点末段导数，严禁平铺 `LIMIT`，严禁向用户刷屏播报 SQL 完成口号，严禁在看数阶段提前调用 `finish_ontology_task`），核对比赛身份、欧指覆盖（`21/21 = FULL`，`18–20 = PARTIAL`，`<18 = BLOCKED`）、时序与约束。

**过门条件**：`semantic_calls` 接地完整，七表 `events` 均有真实零截断回执（`len(events) >= 9` 且每条 `truncated == false`），`coverage_status` 完整，时间轴成立。FULL/PARTIAL 继续；BLOCKED 停线。

**失败动作**：七表不可见、漏解概念、漏查任一表或 `阵容` 子行、出现 `LIMIT` 截断、欧指 BLOCKED 或身份不符 → 停线退回。

**进入门**：必读 `references/01-看数与物理基准.md`（回执 `REF01_LOADED`）。

## 工位 3：推演

**做什么**：先用 `method_notes` 与 `wiki/index.md` 做方法校准，扫描当前激活本体的全部 `severity=block` 感知硬约束（赔率去水前置、亚盘动态水位方向、全七表零截断、体彩 1129 vs 平博 177 剪刀差对质、亚盘初终全链、三盘共振联审与平局空间张力审计），再按固定 10 步推演（`1 亚盘 → 2 欧指 → 3 大小球 → 4 泊松 → 5 基本面 → 6 伤停 → 7 合理性 → 8 变动 → 9 关键点/三端 → 10 风险/反证`）；查 `01 §3.0.2` 三个固定知识触点；写三端证据与两张卡。

**过门条件**：10 步齐全，三端证据写清，核心感知约束显式对质无矛盾，三触点已查。

**失败动作**：证据不足、约束背离未解释、三端写不清或时序矛盾 → 回看数补证；仍不足 → 停线。阵容未核实标「伤停未核实」，禁止写成全主力。

### 3.0 十步索引与校准

1. **方法校准**：读取 `work_order.method_notes`（为空时参考 `wiki/index.md` 战法路由与待验证表）。
2. **临盘复核**：有 `prior_contract_card` 时对照最新盘面检验反证阈值；无则标「无前序卡，按首次分析」。
3. **十步读取门**（十步合同定义见 `references/03-裁决与交接.md`）：
   - 第 1–3 步：`references/02-三盘定价.md` + `wiki/index.md`
   - 第 1–6 步（写盘前）：`references/03-裁决与交接.md` 的 W1–W7
   - 第 4–6 步：`references/01-看数与物理基准.md`
   - 第 7–10 步：`references/03-裁决与交接.md` + `wiki/index.md`

`REF03_LOADED` 覆盖第 1–6 步 W 表与第 7–10 步正文；`RETURN_TO: 3.0索引第1~10步`。

## 工位 4：落槌

**做什么**：按 `references/03-裁决与交接.md` 的三维落槌与落槌五问做最后校验；不重造卡片。

**过门条件**：三维落槌成立，风险清单完成，落槌五问能逐条回答。

**失败动作**：三端证据不成立或五问答不清 → 停线，不进入交接。

**产出**：最终首选/次选/观望结论与五问答案；不通过则停线。

**落槌五问**：看到什么 / 可能看错什么 / 哪端更弱 / 矛盾与不确定 / 敢不敢停；完整问法见 `references/03-裁决与交接.md`。

## 工位 5：交接

**做什么**：把两张卡定稿，在确认第 10 步最终裁决后调用 `finish_ontology_task` 锁死轨迹（确保 `final_answer.verdict` 与 `decision` 100% 逐字一致），再装入 `announce` 两段；只做结构化交接，不做交付排版。

**过门条件**：两张卡定稿，`announce` 两段字段齐全，概率合法。

**交接物**：标准零件托盘 3（`announce` 两段）。

**失败动作**：`announce` 字段缺失，或夹带人类报告/原始盘口展示表 → 停线，回落槌工位修正。

**产出**：可被 `recommendation` 直接消费的 `announce.comprehensive_assessment` 与 `announce.memory_summary`；交接完成标志成立。

**`announce` 两段契约（唯一字段权威归 `references/03-裁决与交接.md`）**：

- `announce.comprehensive_assessment`：单场推荐方向（胜平负首选/次选、让球、大小球）、泊松状态（暂停，固定未算）、OO-EPC 去水概率、数据覆盖（FULL/PARTIAL + 实到/21 + 缺项）、形态标记、认知留存、关键点/疑点/矛盾、信心度与风险。
- `announce.memory_summary`：包含 `card_version`（`3`）、`identity`、`regime`、`market_vector`、`wiki_scan`、`wiki_hits`、`data_ref`、`ten_steps`、`decision`、`mechanism`、`falsifiers`、`premortem` 十二个顶层结构块；二级字段列表、10 步有效项口径与 4 条黑盒轨迹守恒定律**唯一定义在 `references/03-裁决与交接.md`**，主文件不重复手抄二级字段名。

**进入门**：完整 `announce` 写法与 YAML 只在 `references/03-裁决与交接.md`；`REF03_LOADED` 不在日志则先补读。字段缺失或夹带展示表 → 停线。

**交接完成标志**：两段都完整；首选、次选、点概率、信心度、风险与两张卡都在；`recommendation` 不需要猜字段。
