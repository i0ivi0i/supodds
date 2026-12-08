---
name: post-review
description: "复盘审计与图谱自愈：独揽赛后真实赛果抓取、标准 8 列表格胜负平+让球+总进球三列真实对账、赛前无卡漏推【🚨 红线报警】、Dimitriadis CORP 概率分解与 OKF v0.3 战法库自愈；并独揽 EvoOntology 环境绑定、赛前建入口、重绑、探针与进化。凡用户话语带有赛后回溯、对账、揭晓比分/赛果、追问红黑/错因/战绩等意图（不限是否出现「复盘」二字）或定时补漏触发时使用。"
metadata: { "emoji": "📋" }
---

# 赛后复盘与 Evo 环境总控（post-review）

> **工位定位**：独揽 **M1 赛前 EvoOntology 环境绑定与只读探针**、**M2 赛后真实赛果对账、CORP 概率分解、庄家操盘复盘与双轮进化**。主文件负责模式分流、闭环门禁与九步路由；算子与模板按需单次读取 `references/01`、`02`、`03`、`04`（无人工确认口令门禁）。

**术语**：`OO-EPC` = Goto (2026) 欧指等利润去水概率；`CORP` = Dimitriadis 校准/可靠性分解（`Brier = MCB - DSC + UNC`）；`认知契约卡` = 赛前冻结的 `data/{销售日}/cards/{matchId}.yaml`（`<=2026-11-24` 历史旧日只读兼容 `journal.md ## 深度分析`）；`三端` = 胜/平/负；`探针` = EvoOntology 只读身份查询。

## 0. 运行控制台（按阶段按需单次加载，禁止前置刷读）

| 模式 / 阶段 | 做什么 | 按需参考册 | 失败 / 禁令动作 |
|---|---|---|---|
| **M1：赛前 Evo 环境** | 阶段 1→2 单写者 `meta.md` 查重、批前 `1x validate_semantics`、直连 `data/{销售日}/{matchId}.db`、跑 `ev_m1_probe`、签发 `task_id` | `references/03-巡检与Evo环境.md` | 探针未过严禁进入 `deep-analysis`；不读推演、不写推荐 |
| **M2：步骤 1～4.6** | Aiyer 先审过程与反证、消费 Mode 3 赛果、盘口结算、CORP 分解、庄家 4a–4d 起底、反事实、贝叶斯/e-进程体检 + 21 天日落 | `references/01-论文与庄家复盘.md` | 缺卡或无官方轨迹 → 置顶 `🚨 赛前推演漏场红线报警`，标 `[赛前未推演/不可评分]`；未中首选缺带 `source_location` 论文原句拒收 |
| **M2：步骤 5～8** | 当日与累计差量统计、满 20 场策略观察、置顶法定 8 列表报告、单写者更新 `meta.md` 业务区与 `04` 总表 | `references/02-报告与记忆.md` + `references/04-累计战绩与复盘总表.md` | 表头单向引用 `skills/recommendation/SKILL.md §2`；严禁增设表二或重复加账 |
| **M2：步骤 8.5 & 巡检** | Wiki OKF v0.3 沉淀、Graphify 图谱同步、Trajectory 验真、`evolution_status` 自进化门禁、三大心跳巡检补漏 | `references/03-巡检与Evo环境.md` | 严守 Eye & Camera Invariant；禁止将胜负战法或死尺子写入 `.evoontology` |

## 1. 闭环验收清单（处理状态与方法证据分开）

逐项标已核、缺失或待办，分别保存「处理状态 / 方法证据 / 统计写入 / 投递状态」：

- [ ] **先审过程，再揭比分，且比分必经一手物理存证硬门禁（Aiyer 2023 & Score Provenance Gate）**：取比分前先运行纯只读盲审 `py -3.13 skills/post-review/scripts/settle_day.py --sales-date {D} --phase audit`（`<8 KB` 零截断、物理屏蔽全部全场/半场比分；`<=2026-11-24` 旧日兼容 `journal.md`）完成第 ④ 项【反证触发判定】（`[未触发]` / `[已触发]`）；已触发未降级判【过程违规】；已知答案标事后审计。**揭晓或对账完场比分时，依次运行 `ingest_spider.py --mode scores --sales-date {D} --quiet` 与 `settle_day.py --sales-date {D} --phase settle`（`<8 KB` 零截断，含真实半场比分），并调 `read_file("data/{销售日}/meta.md", StartLine=1, EndLine=40)` 互核一手存证！**
- [ ] **底层物理存证体检**：核验 `data/{销售日}/{matchId}.db` 为最终七表、0 视图（`球队基本情况` 含比赛信息/阵容/伤停，六张盘赔表非空）；人类简报 `.md` 不作物理基准。
- [ ] **严禁轻浮免责**：禁止以“绝杀/红牌/折射/天气”免责；未命中必查三张 `*变盘` 表 `t0 / t_ext / t_latest` 与 `Δ_surge / Δ_revert`。
- [ ] **三端与 10 步过程对账**：核查 `ten_steps`（`settle_day.py --phase audit` 自动验 `10/10` 与 `W` 标签；`0/10` 标「未按 10 步留痕，不可评分」）；常规复盘凭契约卡 `data_ref` + `evolution_status` 闭环（避免复盘新建任务污染轨迹池），**仅当 `data_ref` 残缺或疑有伪造时**才按需下钻 `.db` `*变盘` 表抽查 2 个 W2 锚点，不符标 `[锚点不实]`；10/28 的 14 场固定写「未按十步留痕，不可评分」。
- [ ] **EvoOntology 视网膜零 Shell 轨迹核验**：结合契约卡 `data_ref`（`task_id`、`db_sha256`、`ontology_version`、`task_completion` 幂等重放回执）与 `evolution_status(workspace="{CURRENT_WORKSPACE}/.evoontology")`，按 `skills/deep-analysis/references/03-裁决与交接.md` **4 条黑盒守恒定律** 零 Shell 核验闭环（**严禁读取或打印 `.evoontology/trajectories/*.json` 全文**，禁止轮询）；不手抄验签算式、不刺探推演内部查询名；触发 `block` 约束时卡内须有反向对质。
- [ ] **阶段 2 Worker 阻断诊断**：若 `meta.md`（或历史旧日 `journal.md`）存在 `【Worker阻断诊断】`，按 `skills/deep-analysis/references/04-Worker可靠性协议.md` 核对场次、错误与处置，该场标 `[赛前未推演/不可评分]`，严禁补造预测。
- [ ] **论文原句与 CORP 分解**：每场至少 1 句带 `source_location` 原文；有概率时算 `Brier = MCB - DSC + UNC`（无概率写「无概率，只记命中」）。
- [ ] **待验证同源归并与生命周期维护**：按 `references/01-论文与庄家复盘.md` 的本地样本外状态机作业务判定，按 `references/03-巡检与Evo环境.md` §8.5 单点维护来源、时效、验证与退役追溯；不复制门槛或自动追加人工签名。

## 2. M2 赛后复盘九步执行总览（Step 1–9 Router）

> **章节导航**：步骤 1（本页）→ 步骤 1.5～4.6（`references/01`）→ 步骤 5～8（`references/02` + `04`）→ 步骤 8.5（`references/03`）→ 步骤 9（本页）。

### 步骤 1：读取推荐记录与全量 1:1 漏场红线拦截

1. 读取 `data/{销售日}/meta.md` 的 `## 推荐` / `## 推荐（*）`（`<=2026-11-24` 历史旧日若 `meta.md` 无业务段则只读回退 `journal.md`）与 `data/{销售日}/cards/{matchId}.yaml`（历史旧日无 `cards/` 时退回 `journal.md ## 深度分析`），并纳入前 3 天 `### 待复盘` 场次（补复盘计入原推荐日并替换旧贡献，严禁重复入账）。
2. **当日及前 3 天均无推荐**：告知主人无需复盘，在 `data/{销售日}/meta.md` 末尾（`<!-- SCRAPER:SCHEDULE:END -->` 下方）写入 `## 赛后复盘\n{日期} 无推荐记录，无需复盘。` 后结束。
3. **全量 N 场 1:1 对账与红线报警（无免责候补池）**：
   - 当期开售全部 N 场 100% 纳入【胜负平】+【让球】+【总进球数】三列对账及累计分母。
   - 若 `meta.md` 存在但缺失赛前契约卡或缺少官方 Evo/Graphify 工具轨迹，**置顶红色高危警报**：
     `> [!CAUTION] 🚨 赛前推演漏场红线报警：发现当期开售场次 {编号} {主队} vs {客队} (ID: {matchId}) 赛前未推演或缺失官方工具调用轨迹！`
     表格标 `[赛前未推演/不可评分]`（不计入推荐分母），严禁赛后脑补预测冒领命中！

### 步骤 1.5～4.6：先审过程、取赛果、结算、CORP 与庄家起底（归属 `references/01`）

- 读取 `references/01-论文与庄家复盘.md`，执行四步无损极速正道：① **1.5** 跑 `settle_day.py --phase audit`（`<5.5 KB` 严格零 `.db` 零比分盲审）+ `evolution_status`；② **2–3.6 & 4.6** 跑 `ingest_spider.py --mode scores --quiet` → `settle_day.py --phase settle`（`<8 KB` 严守零 `.db`，含半场与当日分歧快报）+ 扁平单调 `mcp/supodds-mcp` `sync_day_ledgers`（1 调完成 Conformal + Bayesian + `.db` 10 维三盘特征入库与 `market_vector_drift_warnings` 抽核 + 阻尼残差重训 + 全量 `N` 场双轨 A/B 主账与 `high_conviction_track` 只读辅账 + CORP `MCB/DSC` 三元防劣化健康体检）；③ **4a–4.5** 精读全部 `deep_review_cards[]`（**1X2 或亚盘任一未中场**）完整卡 + 完整直读 `nineteen-papers-execution-matrix.md` 完成 MZ 三问/庄家五维/反事实深度诊断；④ **5–8** 将纯博弈诊断 JSON 喂给 `settle_day.py --phase render --diagnosis-stdin --apply`，过**防敷衍硬门禁**后自动贴原句并两阶段原子落盘 `meta.md` + `04` 总表。

### 步骤 5～8：差量统计、8 列表报告与单写者落盘（归属 `references/02` & `04`）

- 读取 `references/02-报告与记忆.md` 与 `references/04-累计战绩与复盘总表.md`：① 计算当日与 `04` 总表差量（`matchId + 发布版本 + 指标` 去重），满 20 场做策略复盘（提案只入 `wiki/`，不写进 `04`）；② 最顶部置顶唯一标准 8 列表格（表头引用 `recommendation/SKILL.md §2`，第 2 列带比分，第 3/4/5 列三标 `✅/❌/走水/赢半/输半`，禁设表二）；③ 单写者更新 `data/{销售日}/meta.md`（原位替换下方 `## 赛后复盘`，绝不触碰顶部 `<!-- SCRAPER:SCHEDULE:START/END -->` 赛程区）与 `04` 总表。

### 步骤 8.5：Wiki OKF v0.3 沉淀与 Evo 自进化闭环（归属 `references/03`）

- 读取 `references/03-巡检与Evo环境.md`：步骤 8.5.1 直接运行确定性维护脚本 `py -3.13 skills/post-review/scripts/okf_lifecycle.py --sync-day {D}` 自动完成抗洗白 OKF v0.3 元数据同步、`wiki/log.md` 倒序记录与官方 `validate.py --strict` 校验（触发改法信号时走 `--propose-delta --proposal-stdin` → 零回归盲测 + Walk-Forward 回执 → 审批后 `--finalize-proposal` 闭环）；若改动正文或完成提案收口则增量同步 `graphify-out/graph.json`；调用 `evolution_status(workspace="{CURRENT_WORKSPACE}/.evoontology")`（禁裸读轨迹 JSON），只要满足 **`evolution_due: true` 且 `new_trajectories >= 30`**（样本充足即刻触发，无需苦等 7 天）即全自动驱动 `EvolutionSession` 70/30 验证与晋升。

### 步骤 9：交互与定时推送

- **交互**：首屏直出带【胜负平 + 让球 + 总进球数】三对账的标准 8 列表格，随后附精炼错因剖析与累计统计（文末签名 `足球庄家倍率精算师`）。
- **定时**：只输出最终报告交调度器投递，有回执标已投递；失败首行输出 `[CRON_FAILURE]` 并列位置与待办。

## 3. 特殊场景、心跳巡检与单写者边界

- **未全部完场 / 延期取消**：先复盘已完场场次；未完场写入或替换 `## 赛后复盘` 下的 `### 待复盘`（`比赛 | 比赛ID | 推荐 | 原因`）；超 3 天保留「延期/待赛果」，明确取消记「取消」（不入统计分母）。首次无历史数据时，累计 = 当日，跳过策略复盘。
- **心跳巡检与 M1 Evo 环境**：三大巡检状态机（未完成补漏、数据更新动态复核、赛后补漏）与 M1 官方 `.db` 直连绑定/单写者查重/探针唯一定义于 `references/03-巡检与Evo环境.md`。未开赛按赛前推演，已开赛按当前可核实状态分析，完场按已知答案事后审计；阶段标签不能阻止用户随时发起请求。
- **单写者**：复盘读 D、写回 D 的卷宗，只替换 `## 赛后复盘`，绝不跨文件污染。
