---
name: post-review
description: "复盘审计与图谱自愈：独揽赛后真实赛果抓取、标准 7 列表格胜负平+让球双列真实对账、赛前无卡漏推【🚨 红线报警】、Dimitriadis CORP 概率分解与 OKF v0.2 战法库自愈；并独揽 EvoOntology 环境绑定、赛前建入口、重绑、探针与进化。凡用户话语带有赛后回溯、对账、揭晓比分/赛果、追问红黑/错因/战绩等意图（不限是否出现「复盘」二字）或每日10:30定时触发时使用。"
metadata: { "emoji": "📋" }
---

# 赛后复盘与 Evo 环境总控（post-review）

> **工位定位（纯控制台路由器）**：本技能独揽两大职责——**M1 赛前 EvoOntology 环境绑定与只读探针**、**M2 赛后真实赛果对账、CORP 概率分解、庄家操盘复盘与双轮进化**。主文件只管模式分流、读取门、闭环验收清单与九步路由；算子与模板细节下沉至 `references/01`、`02`、`03`、`04`。

**术语**：`OO-EPC` = Goto (2026) 欧指等利润去水概率（市场映射，非最终预测）；`布莱尔分` = Brier score；`CORP` = Dimitriadis 概率校准/可靠性分解（`Brier = MCB - DSC + UNC`）；`认知契约卡` = 赛前冻结的首选次选对冲/关键拍板/庄家假说/反证条件；`三端` = 胜/平/负；`探针` = EvoOntology 只读校验查询。

## 0. 运行控制台与读取门

| 模式 / 阶段 | 做什么 | 必读参考册（Reading Gate） | 回执 | 失败 / 禁令动作 |
|---|---|---|---|---|
| **M1：赛前 Evo 环境** | 阶段 1→2 按官方协议直连 `data/{销售日}/{matchId}.db`、跑 `validate_semantics` 与只读探针、预建焊死真实 `data_source` 的 `task_id` | `references/03-巡检与Evo环境.md` | `loaded_ref: 03` | 探针未过严禁进入 `deep-analysis`；不读推演、不写推荐 |
| **M2：步骤 1～3.6** | 读赛前推荐、Aiyer 先审过程与反证核验、消费赛果凭证、盘口结算、CORP 分解 | `references/01-论文与庄家复盘.md`（§1–§2） | `loaded_ref: 01` | 缺赛前卡或无官方工具轨迹 → 置顶 `🚨 赛前推演漏场红线报警`，标 `[赛前未推演/不可评分]` |
| **M2：步骤 4～4.6** | 庄家操盘手法大起底（4a–4d）、Constantinou 反事实分析、待验证表 5 场检验 + 21 天日落 | `references/01-论文与庄家复盘.md`（§1 & §3） | `loaded_ref: 01` | 未中首选无切题论文原句（含 `source_location`）→ 拒收；严禁拿偶发事件免责 |
| **M2：步骤 5～8** | 计算当日与累计差量、策略复盘、置顶法定 7 列表报告、更新 `data/{销售日}/journal.md` 与 `references/04-累计战绩与复盘总表.md` | `references/02-报告与记忆.md` + `references/04-累计战绩与复盘总表.md` | `loaded_ref: 02, 04` | 表头按 `skills/recommendation/SKILL.md §2` 单向引用；严禁搞“表二”或重复加账 |
| **M2：步骤 8.5 & 巡检** | Wiki OKF v0.2 沉淀、Graphify 图谱同步、Evo 轨迹核对与 `evolution_status`、三大心跳巡检补漏 | `references/03-巡检与Evo环境.md` | `loaded_ref: 03` | 严守 Eye & Camera Invariant；严禁把胜负战法或单场死尺子写进 `.evoontology` |

## 1. 闭环验收清单（处理状态与方法证据分开）

逐项按真实证据标已核、缺失或待办，分别保存「处理状态 / 方法证据 / 统计写入 / 投递状态」：

- [ ] **先审过程，再揭比分，且比分必经一手物理存证硬门禁（Aiyer 2023 & Score Provenance Gate）**：取比分前先提取全部 N 场契约卡并完成第 ④ 项【反证触发判定】（`[未触发]` / `[已触发]`）；反证已触发却未降级直接定性为【过程违规 / 执拗死扛】；已知答案标事后审计。**揭晓或对账完场比分时，当前回合必须先调用 `read_file("data/{销售日}/meta.md")`（或 `match-scraper` 模式三）核实一手物理存证并打印 `[SCORE-PROVENANCE-GATE] source=data/{销售日}/meta.md:<line> match_id=<ID> full_time=<H:A> half_time=<h:a>`，严禁采信上下文压缩摘要或对话记忆中的比分！**
- [ ] **底层物理存证体检**：核验 `data/{销售日}/{matchId}.db` 为最终七表、0 视图（`球队基本情况` 含比赛信息/阵容/伤停，六张赔率与变盘表非空）；人类简报 `.md` 仅作可选看板，绝不作唯一物理基准。
- [ ] **严禁轻浮借口归因**：严禁以“闪电丢球/红牌/绝杀/天气”免责；未命中必须穿透三张 `*变盘` 表排查 `t0 / t_ext / t_latest` 与 `Δ_surge / Δ_revert`（Winkelmann 2026 & Levitt 2004）。
- [ ] **胜/平/负三端与 10 步过程对账**：核查 `announce.memory_summary.ten_steps`（过程分 = 有效项 / 10，`0/10` 标「未按 10 步留痕，不可评分」；另列 `W1–W7` 通过数 `x/7`）；随机抽 2 个 W2 时间锚点回查 `*变盘` 表，不符标 `[锚点不实]`；10/28 的 14 场固定写「未按十步留痕，不可评分」。
- [ ] **EvoOntology 视网膜与 Graphify 零 Shell 轨迹核验**：调用官方 MCP `ontology_workflow_status(workspace="{CURRENT_WORKSPACE}/.evoontology")` 与 `evolution_status(workspace="{CURRENT_WORKSPACE}/.evoontology")`，结合 `journal.md` 中赛前已热封存契约卡的 `data_ref` 凭证，按 `skills/deep-analysis/references/03-裁决与交接.md` 的 **4 条黑盒守恒定律** 零 Shell 核验赛前轨迹闭环（**严禁调用 `exec_command` / `Get-Content` 打印 `.evoontology/trajectories/*.json` 全文污染上下文**）；恪守零知识解耦，不重复手抄验签算式、不刺探推演内部私有查询名称；触发 `block` 约束或机位阻断时契约卡须有反向破译对质。
- [ ] **阶段 2 Worker 阻断过程证据**：若当日 `journal.md` 出现 `【Worker阻断诊断】`，按 `skills/deep-analysis/references/04-Worker可靠性协议.md` 核对场次、阶段、最后动作、工具、错误类型、重试次数和最终处置；该场标为 `[赛前未推演/不可评分]`，不得补造 `announce`、赛前预测或命中结果。
- [ ] **论文原句与 CORP 布莱尔分解**：每场至少引用 1 句带真实 `source_location` 的论文原文；有赛前点概率时按 `01 §2` 执行 `Brier = MCB - DSC + UNC` 分解（无概率写「无概率，只记命中」）。
- [ ] **待验证表同源归并（Fold-Before-Mint）、物理变更与 21 天日落**：复盘新经验严格按 Google 官方 OKF `Route -> Enrich -> Fold -> Four-Gate Mint` 路由——已被稳定卡收录或属 `not:` 微调的走快轨 Enrich（加 `process:blind-test`）；与现有待验证母条目共享底层精算机理（不区分主客方向）的强制 Fold 合流累加支持票（严禁拆成近义碎片）；满 5 场按支持率 $\ge 70\%$ 转正并入 `skills/deep-analysis/wiki/playbooks/` 或淘汰，超 21 天零触发自动归档，并追加 `skills/deep-analysis/wiki/log.md`。

## 2. M2 赛后复盘九步执行总览（Step 1–9 Router）

> **内部章节导航**：步骤 1（本页）→ 步骤 1.5～4.6（读 `01-论文与庄家复盘.md`）→ 步骤 5～8（读 `02-报告与记忆.md`）→ 步骤 8.5（读 `03-巡检与Evo环境.md`）→ 步骤 9（本页）。

### 步骤 1：读取推荐记录与全量 1:1 漏场红线拦截

1. 读取 `data/{销售日}/journal.md` 中的 `## 推荐` 与 `## 推荐（*）`，并检查前 3 天（`{销售日-1}`～`{销售日-3}`）标记为 `### 待复盘` 的场次一并纳入（补复盘计入原推荐日贡献，按新值替换旧值，严禁两天重复入账）。
2. **若当日及前 3 天均无推荐记录**：告知主人无需复盘，并在 `data/{销售日}/journal.md` 写入 `## 赛后复盘\n{日期} 无推荐记录，无需复盘。` 后结束流程。
3. **全量 N 场 1:1 对账与红线报警（杜绝免责候补池）**：
   - 当期开售全部 N 场 100% 纳入【胜负平】与【让球】双列对账及累计统计分母。
   - 若 `meta.md` 存在但赛前未推演、缺失契约卡，或缺失符合官方任务规范的 EvoOntology 官方工具轨迹与 Graphify 调用，**必须置顶输出红色高危警报**：
     `> [!CAUTION] 🚨 赛前推演漏场红线报警：发现当期开售场次 {编号} {主队} vs {客队} (ID: {matchId}) 赛前未推演或缺失官方工具调用轨迹！`
     表格内强制标 `[赛前未推演/不可评分]`（不计入推荐分母），严禁赛后反向脑补预测冒领命中！

### 步骤 1.5～3.6：先审过程、取赛果、逐场结算与 CORP 概率打分（归属 `references/01` §2）

- **必读门禁**：进入步骤 1.5 前必须读取 `references/01-论文与庄家复盘.md`（`loaded_ref: 01`）。
- **执行要点**：① 按 `01 §2 步骤 1.5` 先审 N 场过程并输出 `【反证触发判定】`；② 按 `01 §2 步骤 2` 消费 `match-scraper` 模式三交付的标准赛果凭证字典进行分流（完场结算/未完场挂起）；③ 按 `01 §2 步骤 3` 执行胜平负、亚盘（含四分之一球盘拆注 `H₁ = H - 0.25, H₂ = H + 0.25`）、大小球、比分与串关核对；④ 完成 `Brier = MCB - DSC + UNC` 概率分解（泊松按 2026-10-29 铁律保持暂停，免去简表自评；推平分胜负不得因单场方差惩罚降权）。

### 步骤 4～4.6：庄家操盘大起底、残差归因、反事实与待验证回检（归属 `references/01` §3）

- **执行要点**：按 `references/01-论文与庄家复盘.md §3` 依次完成 **4a 命中偷师**、**4b 失误抓包（三端有向残差 $\mathbf{e}_i = \mathbf{y}_i - \mathbf{p}_i$、Mincer-Zarnowitz 正交三问与 `Noise / Gap-1 / Gap-2 / Gap-3` 归因打卡；单场 `Noise` 零改规，同类 `Gap` 累计 $\ge 3$ 次才入池）**、**4c 五维质询（Levitt / Winkelmann / Constantinou / 净赔付乘积 / 技统复核）**、**4d 战法库提炼（按官方 OKF `Route -> Enrich -> Fold -> Four-Gate Mint` 优先归并扩充，严防近义经验分流停滞）**，随后严格按顺序执行 **4.5 反事实分析** 与 **4.6 待验证表样本外回检与同源合流（OKF `draft -> stable | deprecated` 5 场检验 + `stale_after` 21 天日落 + 物理更新 `skills/deep-analysis/wiki/index.md` 母条目打卡数与 `wiki/log.md`）**。

### 步骤 5～8：差量统计、策略复盘、7 列表报告与记忆落盘（归属 `references/02` & `04`）

- **必读门禁**：进入步骤 5 前必须读取 `references/02-报告与记忆.md` 与 `references/04-累计战绩与复盘总表.md`（`loaded_ref: 02, 04`）。
- **执行要点**：① 按 `02 §1` 计算当日命中率与 `references/04-累计战绩与复盘总表.md` 差量（`matchId + 发布版本 + 指标` 去重），满 20 场做策略复盘；② 按 `02 §2` 生成复盘报告，**最顶部强制置顶唯一一张标准 7 列表格**（表头按 `skills/recommendation/SKILL.md §2`，第 2 列带完场比分，第 3 列【胜负平】与第 4 列【让球】同时标 `✅ 命中 / ❌ 未中 / 走水 / 赢半 / 输半`，严禁增设“表二”）；③ 按 `02 §3` 单写者规则更新 `data/{销售日}/journal.md`（替换同名 `## 赛后复盘`）与 `references/04-累计战绩与复盘总表.md`。

### 步骤 8.5：Wiki OKF v0.2 沉淀与 EvoOntology 全自动自进化闭环（归属 `references/03`）

- **必读门禁**：进入步骤 8.5 前必须读取 `references/03-巡检与Evo环境.md`（`loaded_ref: 03`）。
- **执行要点**：按 `03` 将复盘经验单向沉淀至唯一真家 `skills/deep-analysis/wiki/`（OKF v0.2 `draft -> stable | deprecated`）并同步 `graphify-out/graph.json`；调用官方 MCP `ontology_workflow_status` 与 `evolution_status(workspace="{CURRENT_WORKSPACE}/.evoontology")`（严禁裸读轨迹 JSON 全文）检查是否达双阈值进化门禁（`new_trajectories >= 30` 且 `days_since_checkpoint >= 7`）——达标即按 `03 §2` 全自动驱动官方 `EvolutionSession` 状态机完成候选验证、晋升 `ontology_vN+1` 与自动切换 `.evoontology/active.json`。

### 步骤 9：交互与定时推送

- **交互会话**：第一视觉直接呈现带【胜负平 + 让球】双列对账（✅/❌/走水）的标准 7 列表格，随后附精炼错因剖析与累计统计。
- **定时会话**：只返回最终报告由调度器投递，有真实回执才标已投递；执行失败时首行单独输出 `[CRON_FAILURE]` 并列明已保存位置与待办。

## 3. 特殊场景、心跳巡检与单写者边界

- **未全部完场 / 延期取消**：先复盘已完场场次；未完场写入或替换 `## 赛后复盘` 下的 `### 待复盘` 表（列：`比赛 | 比赛ID | 推荐 | 原因`）；超过 3 天未完场保留「延期/待赛果」，仅来源明确取消才记「取消」（不计入统计分母）。首次复盘无历史数据时，累计统计 = 当日统计，跳过策略复盘。
- **心跳巡检与 Evo 环境（唯一 Owner）**：赛前补漏、开球前 30–45 分钟临盘动态复核、赛后复盘补漏三大巡检状态机，以及赛前真实 `data/{销售日}/{matchId}.db` 官方直连绑定、Task 级快照与探针规约，完整定义于 `references/03-巡检与Evo环境.md`（未读不得巡检或重绑）。
- **单写者铁律**：复盘读 D、写回 D 的卷宗；同一批日志只由一个主会话/编排写入，只替换目标文件中的 `## 赛后复盘`，绝不跨文件污染。
