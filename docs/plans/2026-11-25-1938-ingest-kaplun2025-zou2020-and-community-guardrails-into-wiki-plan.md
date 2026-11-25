---
title: "按 OKF v0.3 将 Kaplun (2025)、Zou (2020) 与社区工程铁律纳入庄家做市知识库（方案 A）"
type: docs
date: 2026-11-25
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: knowledge-work
---

# 按 OKF v0.3 将 Kaplun (2025)、Zou (2020) 与社区工程铁律纳入庄家做市知识库（方案 A）

## Goal Capsule

- **Objective:** 赛前推演与赛后复盘可在同一 OKF v0.3 知识库内按需检索并核对 21 篇同行评审原典（新增 Kaplun & Butusov 2025、Zou et al. 2020）及三项实战防线（跨市场联合去水一致性探针、平局分桶 CORP 校准与基本面零重复计价、终盘采样双时戳新鲜度），且零断链、零违背 2026-10-29 暂停独立泊松铁律、零改动生产代码。
- **Means:** 通过新建 1 张 OKF v0.3 同源证据子卡，并定点增量更新 8 份现有 Wiki/复盘文档与 3 份索引/日志完成知识入库（KTD1–KTD4）。
- **Authority:** `AGENTS.md` 硬闸门/硬习惯 > `.github/CONTRIBUTING.md` 11 条红线 > OKF v0.3 (`docs/specs/OKF-SPEC-v0.3.md`) > 本计划。
- **Execution Profile:** `knowledge-work`（纯领域知识文档与 OKF 生命周期维护，无 `.py` 代码或 MCP 工具改动）。
- **Stop Conditions:**
  1. 任一原典数值、物理页码或逐字英文原句无法在本地 ODL 提取文档核验；
  2. 修改越界触碰受保护文件（`AGENTS.md`、`skills/deep-analysis/SKILL.md`、`skills/match-scraper/`、`skills/recommendation/`、`data/`、`.evoontology/`）；
  3. 官方校验 `validate.py --strict` 报出任何 `error` 或 `warning`；
  4. 新文本与 2026-10-29 暂停独立泊松铁律或 H2 量化防劣化红线冲突。
- **Owner / Handoff:** 本轮仅交计划等待批示；获批后由执行工位落地实施，收尾按规约增量同步 Graphify，未获明确“提交git”指令不执行 `git commit/push`。

---

## Product Contract

### Summary & Problem Frame

2026-11-25 已完成两篇新论文（Kaplun & Butusov 2025、Zou et al. 2020）的 ODL 原件提取核验与 3 份社区实战讨论存档。对标现行 19 篇学术库与 41 份 OKF Wiki 文件，存在四项可低成本补齐的认知与审计缺口：

1. **多市场联合去水缺少一致性标尺**：现有 `de-vigging-oo-epc.md` 仅覆盖单组互斥市场去水（OO-EPC / Shin / Power），缺少“以 `1X2 + 大小球 + 让球` 联合满足分布一致性来探测跨市场内禀矛盾”的学术依据（Kaplun & Butusov 2025 `sysID`）。
2. **贝叶斯先验过缩与滚球让球失效缺少反证案例**：Zou et al. (2020) 实证证明历史攻防纯生过程在赛前（$T=0$）与亚盘让球净胜球市场明确跑输市场基准，而其“用半程预期量级设定共轭 Gamma 形状参数”可用于解释为何经验方差先验会过缩压制临盘新信号。
3. **平局系统偏误与基本面重复计价缺少独立审计锚点**：整体 1X2 校准看似正常时，平局（Draw）仍可能存在系统性偏低校准误差；同时在市场赔率之上叠加伤停/天气/体能扣分极易产生 Double Counting，离散进球 Copula 则存在 Sklar 非唯一性导致的参数吸噪问题。
4. **终盘采样滞后缺少双时戳对照视角**：现有 SQL 已按 `< kickoff_at` 截断滚球污染并计算 `最新距开球h`，但知识库尚未区分“抓数截止距开球”与“最后实际变盘距开球”，易把爬虫早停采样误判为“临盘零异动”。

### Requirements

- R1. 新建 OKF v0.3 证据子卡 `skills/deep-analysis/wiki/evaluation/kaplun-2025-zou-2020-tables.md`，完整落盘 Kaplun & Butusov (2025) 与 Zou et al. (2020) 经本地 ODL 原件核验的数据集规模、核心模型方程、实证表格/数值（Kaplun Table 1–2 与 Fig 1–5；Zou Table 1–2 与 Fig 4–6）、适用边界与 PDF 物理页码逐字英文原句。
- R2. 在 `skills/deep-analysis/wiki/features/de-vigging-oo-epc.md` 增设跨市场联合去水一致性探针节（§2.5），显式界定三道防火墙：① 原文排除亚盘走水与四分之一盘（仅 `.5` 线）；② 该模型只用于复原庄家公允估值并度量跨市场矛盾残差，不独立产生正 ROI；③ 严守 2026-10-29 暂停独立泊松铁律，绝不据此裸猜比分或代替盘赔定胜负。
- R3. 在 `skills/deep-analysis/wiki/features/goal-processes-skellam.md`、`skills/deep-analysis/wiki/features/lineup-bayesian-dynamics.md` 与 `skills/deep-analysis/wiki/features/odds-timeseries-dynamics.md` 分别补充：Zou (2020) 赛前及亚盘失效反证与离散 Copula 非唯一性边界、基本面零重复计价（Double Counting）与共轭先验防过缩思路、以及“抓数截止 vs 最后实际变盘”终盘采样新鲜度双时戳核查。
- R4. 在 `skills/deep-analysis/wiki/playbooks/price-over-handicap.md` 补充多市场一致性理论关联，并仅作为定性旁证注释加入 1 句显式标明 `【非同行评审自报线索】` 的欧亚联动异动参考，禁止设立任何数字门限。
- R5. 在 `skills/deep-analysis/wiki/evaluation/corp-calibration-decomposition.md` 与 `skills/post-review/references/01-论文与庄家复盘.md` 新增平局（Draw one-vs-rest）分桶 CORP MCB 独立审计与 Kaplun (2025) 实证观察到的 ECE 分箱不稳佐证。
- R6. 将全库学术原典矩阵由 19 篇扩展至 21 篇，保持 `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md` 文件路径不变（防止跨文档与历史日志断链），同步更新 `scoring-and-bias-firewall.md`、`wiki/index.md`、`wiki/evaluation/index.md`、`skills/post-review/references/01-论文与庄家复盘.md` 与 `skills/deep-analysis/wiki/log.md`。
- R7. 严格遵循 OKF v0.3 诚实信任链（新卡无 `verified`，修改卡刷新 `generated.at` 并原样保留既有 `verified[]` 历史）、H2 量化防劣化三铁律（0 队名、0 场次 ID、0 已知赛果、0 新增死阈值）、单卡体积 `< 46,080 B`、`validate.py --strict` 零错零警告及 Graphify 增量同步。

### Scope Boundaries (Out of Scope)

- 不新增或修改任何 `sports-math` MCP Python 代码、工具签名或数学服务（方案 B 留待后续单独立项）；
- 不修改 `AGENTS.md`、`skills/deep-analysis/SKILL.md`、`skills/match-scraper/`、`skills/recommendation/`、`data/`、`.evoontology/`；
- 不修改 `skills/deep-analysis/wiki/index.md` §四 7 条既有待验证假设的票数、状态或过期时点；
- 不执行任何 `git commit`、`git push` 或分支操作。

### H1 学术与工程对比基线（执行前冻结事实）

| 来源 / 场景 | 核心方法与实证核验结论 | 可借鉴之处 | 不适用与风险边界 | 本次方案 A 取舍 |
| :--- | :--- | :--- | :--- | :--- |
| Kaplun & Butusov (2025) `Mathematics 13, 3976` | 359,035 场、>6,000 联赛、>318.2 万注；先对互斥组去水，再用 Dixon-Coles $(\lambda_1,\lambda_2,\rho)$ + L-BFGS-B 联合拟合 1X2/双选/BTTS/大小球/让球；BS/LogLoss/ECE 优于 11 种单组法，MC 模拟 `|Bias|=9.82` | 跨市场约束消歧与“多市场一致性残差探测”；ECE 分箱不稳佐证严格恰当评分 | 排除含走水/四分盘亚盘；本身只还原庄家估值、不能单跑正 ROI；禁用于裸猜比分 | 入库为去水一致性边界与评估对比基线，绝不恢复独立泊松 |
| Zou, Song & Shi (2020) `Appl. Sci. 10, 2904` | 8 季英超 + 1,520 场 PPC + 950 场 SBOBet；Dixon-Robinson 先验均值 + $r=E(45)$ 共轭 Gamma 动态更新；$T\ge 10'$ 滚球优于赛前，但 $T=0$ RPS `0.2210` 劣于赛前 `0.2020` 且亚盘让球持续亏损 | $r$ 取半程预期防止经验方差 $r\in(30,150)$ 过度收缩；补时加速机制 | 赛前失效、亚盘净胜球失效、依赖滚球进球事件 | 作为反证案例与先验防过缩参考入库 |
| 3 份社区存档（Reddit `1y1n4wz` / `1xvkwy0`、X `@OddAlerts`） | 非同行评审实战经验：防滚球污染与末段采样真空、警惕基本面重复计价、离散 Copula 非唯一、平局分桶检查、欧亚共振自报对照 | 双时戳新鲜度自检、Double Counting 防线、Draw one-vs-rest 分桶 MCB | 禁止写进 `sources[]` 当作学术真理，严禁把 `@OddAlerts` 自报盈利当硬阈值 | 全部以 `【本地策略】` 或 `【非同行评审自报/社区工程线索】` 身份入库 |

---

## Planning Contract

### Key Technical Decisions

- KTD1（保链不更名升级矩阵）：保留 `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md` 文件路径不变，仅升级其 YAML `title/description`、`sources[]`、正文标题与总表为 21 篇。全仓既有内部链接与历史日志无需大面积重构，彻底杜绝断链风险。
- KTD2（同行评审学术来源与社区线索严格隔离）：OKF YAML `sources[]` 字段与正文学术脚注 `[^source_id]` 仅登记 `kaplun_2025_multimarket_devig` 与 `zou_2020_bayesian_inplay`（带 DOI、真实 PDF 页码与逐字英文原句）。3 份社区工程洞察一律标为 `【本地策略】` 或 `【非同行评审社区线索】`，仅作工程护栏说明。
- KTD3（诚实信任链与最小刷新面）：新建证据卡 `kaplun-2025-zou-2020-tables.md` 仅设 `generated` 字段，不伪造 `verified[]`；被修改的现有稳定卡统一将 `generated.at` 刷新为当前执行批次 ISO 时间戳并保留原有 `verified[]` 记录（与 `okf-generate/scripts/validate.py` 的 `info I204` 诚实行为保持一致）。
- KTD4（守死 2026-10-29 暂停独立泊松边界）：Kaplun (2025) 所用 Dixon-Coles 只作为“跨多个互斥市场反演联合概率空间以检出单边报价内在矛盾”的数学概念记录，明确复用 `goal-processes-skellam.md` 中的禁止直接猜比分/替代三端裁决禁令。

### Consumer Handoff Field Checklist

以下字段被下游消费方（`skills/deep-analysis/SKILL.md`、OKF 校验器 `validate.py` 与 `skills/post-review/references/01-论文与庄家复盘.md`）直接解析，改动时**必须保留结构与键名兼容性**：

- **OKF Frontmatter 契约**：`type` (`Concept` / `Playbook`)、`title`、`description`、`tags`、`status` (`stable` 等合法状态)、`generated` (`by`, `at`)、`verified` (仅保留已有历史事件，新卡省略)、`sources[]` (`id`, `resource`, `title`, `x-authors`, `year`)、`not[]` (`term`/`when`, `why`, `instead`)。
- **索引与矩阵解析契约**：`skills/deep-analysis/wiki/index.md` 顶部含 `okf_version: "0.3"`、`title`、`description`，保留 §一至§五目录结构与 §四 待验证池原样；`nineteen-papers-execution-matrix.md` 维持表格 6 列结构（`# | 论文标识 (source_id) | 作者 / 年份 / 权威永久 URI | 主宿主概念卡与战法卡 | 推演十步 / 赛后复盘执行落点 | 物理页码与英文原句锚点`）。
- **复盘脚本检索契约**：`01-论文与庄家复盘.md` §1 保留按需触发对照表与 `[^source_id]`、`wiki/` 相对链接，不破坏 `步骤 1.5～4.6` 锚点名称。

### Assumptions

- 主人已在上一轮明确选定 **方案 A**，即本轮只做知识库与复盘规范入库，不启动 `sports-math` MCP 工具开发。
- 本地 ODL 提取件仍位于桌面只读档案目录 `raw/papers/` 下，作为唯一物理文本与数据核对依据；文档内不直接链接绝对桌面路径，仅登记权威 DOI URI 与物理页码。

### Sequencing

执行按 `U1 → U2 ∥ U3 → U4 → U5` 顺序推进：先建立 U1 证据子卡，确保 U2 与 U3 新增脚注及互链指向有效实体；U2（特征/战法层）与 U3（评估/复盘层）相互独立可并行编辑；U4 统一刷新两份索引与 `log.md`；U5 执行全库严格验真与 Graphify 增量同步。

---

## Implementation Units

### U1. Create OKF v0.3 evidence sub-concept card for Kaplun (2025) and Zou (2020)

- **Goal:** 建立唯一的 2 篇新论文实证表与逐字英文原句档案，使概念卡、战法卡与复盘工位拥有单一真相源（SSOT）。
- **Requirements:** R1, R7
- **Dependencies:** 无
- **Files:**
  - Create `skills/deep-analysis/wiki/evaluation/kaplun-2025-zou-2020-tables.md`
- **Approach:**
  1. 参考 `skills/deep-analysis/wiki/evaluation/goto-2026-tables.md` 编写 OKF v0.3 Frontmatter（`type: Concept`, `status: stable`, `x-domain: football-betting-actuarial`, `x-parent: ../features/de-vigging-oo-epc.md`, `sources[]` 注册 `kaplun_2025_multimarket_devig` DOI `https://doi.org/10.3390/math13243976` 与 `zou_2020_bayesian_inplay` DOI `https://doi.org/10.3390/app10082904`，`not[]` 指向两张父特征卡；不写 `verified[]`）。
  2. **Kaplun & Butusov (2025) 核心归档**：
     - 样本：359,035 场、>6,000 联赛、>3,182,000 个赛果选项（2022-01-01 至 2025-05-12）；
     - 市场覆盖与排除（原文 Table 2 与 §2.2）：涵盖 `1X2`、双选、`BTTS`、总进球、球队进球与半数让球 `P = n + 0.5`，**明确排除含走水与亚洲四分盘**；
     - 数学模型：`sysID` 先对互斥组用 Knowles-Woodland 求 $\hat{p}_{\text{bet}}$，以 $G_{\max}=50$ 的 Dixon-Coles $(\lambda_1,\lambda_2,\rho)$ 参数化联合分布，L-BFGS-B 最小化加权平方残差和，剔除 `< 1%` 数据提供方极端异常值；
     - 实证对照数值：Figure 1（20–120 分箱 ECE 最低且最稳）、Figure 2（100 次 bootstrap 样本 BS 与 LogLoss 最低）、Figure 3（BSS 全分箱领先，0% 与 100% 极端端改善最大）、Figure 5 蒙特卡洛收益收敛（`sysID` `Bias = -9.82`, `MSE = 685,784.36`，显著优于 `goto` ScaledBias `x74.76` / ScaledMSE `x1.76`、`norm` ScaledBias `x35.27` / ScaledMSE `x1.18`、`Rascher` ScaledMSE `x1.48`）；
     - 边界与逐字原句：引用原文明确“旨在还原庄家估值、单跑仍为负期望”，并附 PDF 物理页码与逐字英文原句。
  3. **Zou et al. (2020) 核心归档**：
     - 样本：8 季英超（2009/10–2016/17）OPTA 进球时间；1,520 场 PPC（2013/08–2017/05）；950 场 SBOBet 滚球赔率（1X2 / 大小球 / 亚盘）；570 场 RPS 测试集（2014/15–2015/16）；
     - 模型与 Table 1 参数：Dixon-Robinson 纯生过程先验均值 + 共轭 Gamma 后验均值更新（取半程预期 $r_1 = E_H(45), r_2 = E_A(45)$ 规避经验方差 $r\in(30,150)$ 过缩与经验贝叶斯 $r_h\approx 3, r_a\approx 5$ 过保守）；Table 1 核心参数（含 $a=1.3824$、上半场/全场补时因子 $\rho_1=4.6335, \rho_2=7.7464$）；
     - 实证 Table 2 与滚球回测（Fig 4–6）：对照 Kharrat (2016) 赛前模型最优 RPS `0.2020`，本模型在 `T=0` RPS `0.2210`、`T=5` `0.2030`、`T=10` `0.1983`、`T=45` `0.1529`、`T=70` `0.0942`；大小球（$\tau > 0$，优于 `-3.04%` 抽水）与 1X2（$\tau > 0.06$，优于 `-5.11%` 抽水）滚球正回报，但**亚盘让球持续跑输 `-2.47%` 抽水**（原文结论坦承未能改善净胜球预测），附 PDF 页码与英文原句。
- **Verification:** 文件 UTF-8 无 BOM、字节 `< 46,080 B`，通过 `validate.py --strict` 单文件无报错；所有数值可在对应 ODL `.md` 文件逐一核实。

### U2. Enrich feature and playbook cards with multi-market consistency, double-counting, freshness, and falsifiers

- **Goal:** 将两篇论文的正向机制、反证边界及 3 份社区工程防线精准嵌入相关特征卡与战法卡，绝不引入任何死阈值或恢复独立泊松。
- **Requirements:** R2, R3, R4, R7
- **Dependencies:** U1
- **Files:**
  - Modify `skills/deep-analysis/wiki/features/de-vigging-oo-epc.md`（新增 `kaplun_2025_multimarket_devig` 来源、在 §2.4 后即 line 166 后新增 `### 2.5 跨市场联合去水一致性探针（Kaplun & Butusov 2025）与使用边界`、并在 §六 line 203 后补充脚注）
  - Modify `skills/deep-analysis/wiki/features/goal-processes-skellam.md`（新增 `zou_2020_bayesian_inplay` 来源；在 §1/§2 后补充 Zou 2020 赛前及净胜球亚盘失效反证与离散进球 Copula Sklar 非唯一性边界，更新 §五 与 §六 line 131–143）
  - Modify `skills/deep-analysis/wiki/features/lineup-bayesian-dynamics.md`（在 `not:` line 30、§1.2 line 50、§4.1 line 86 强化“基本面零重复计价 Double Counting 防线”，引用 Zou 2020 半程先验强度 $r=E(45)$ 防过度收缩作为阶段动态更新对照，并注册 `zou_2020_bayesian_inplay` 至 `sources[]` 与 §六 line 110）
  - Modify `skills/deep-analysis/wiki/features/odds-timeseries-dynamics.md`（在 §1.1 line 73 与 §四 line 144 增加“【本地策略】终盘采样新鲜度双时戳自检”：同时对照抓数截止时间与各机构最后实际变盘距开球时长，识别赛前 20–60 分钟爬虫早停导致的假静止盘，显式标明源自社区工程最佳实践线索而非同行评审论文）
  - Modify `skills/deep-analysis/wiki/playbooks/price-over-handicap.md`（在 §1.2 line 83–90 关联 Kaplun 2025 跨市场联合残差标尺概念，并在 §二/§四 增加 1 句显式标注“【非同行评审自报线索】”的欧亚联动异动旁证注释，严禁新增任何数值规则）
- **Approach:**
  1. 严格区分文本身份：凡属 Kaplun (2025) / Zou (2020) 原文机制与数据，附带 `[^source_id]` 与 PDF 物理页码；凡属社区工程经验或自报观察，全部加粗前缀 `【本地策略】` 或 `【非同行评审自报线索】`，且严禁将社区帖列入 `sources[]`。
  2. 每张修改后的卡同步刷新 YAML `generated.at` 为当前执行时间戳，原样保留既有 `verified[]` 数组，同步检查互链与锚点拼写无误。
- **Verification:** 全数通过 `rg` 锚点检索；无队名/场次ID/魔数新增；每张卡字节数 `< 46,080 B`。

### U3. Upgrade evaluation cards, 21-paper master matrix, and post-review draw-bucket audit

- **Goal:** 把平局分桶 CORP 校准与 ECE 分箱陷阱审计落入评估卡及复盘手册，并将总矩阵升级至 21 篇（保留原文件路径）。
- **Requirements:** R5, R6, R7
- **Dependencies:** U1
- **Files:**
  - Modify `skills/deep-analysis/wiki/evaluation/corp-calibration-decomposition.md`（注册 `kaplun_2025_multimarket_devig` 于 `sources[]`、§1.1 line 69 补充 Kaplun 2025 100 万级样本下 ECE 随 20–120 分箱漂移的佐证、§4.2 Step 3 line 216 补充 `【本地策略】` 平局分桶独立 MCB 检查指令——按联赛/盘型分桶审计平局一对其余边际校准，防止整体 1X2 看似校准良好但平局系统性偏低、§六 line 241 补充脚注）
  - Modify `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md`（文件名不变；将 `title`/`description`/正文 heading lines 3, 4, 135, 139, 143 改为 `21 篇`；`sources[]` line 115 后新增编号 20 `kaplun_2025_multimarket_devig` 与编号 21 `zou_2020_bayesian_inplay`；总矩阵表 line 167 后与脚注区 line 214 后分别增补第 20、21 行与真实原句锚点）
  - Modify `skills/deep-analysis/wiki/evaluation/scoring-and-bias-firewall.md`（同步 lines 3, 4, 154, 156, 181, 232, 234 对总矩阵篇数的提及由 `19 篇` 更新为 `21 篇`，并保留文件名链接 `nineteen-papers-execution-matrix.md` 与原概念架构不变）
  - Modify `skills/post-review/references/01-论文与庄家复盘.md`（将 lines 6, 10 中的 `19 篇` 同步为 `21 篇`；在 line 12–23 论文触发检索表增补 Kaplun 2025 跨市场残差对照与 Zou 2020 先验收缩/让球边界 2 行；在步骤 3.6 line 60–65 增加按平局端单独留存/审视分桶 MCB 与 `0-0/1-1` 低分格系统偏差的复盘说明）
- **Approach:**
  1. 严格校对 `nineteen-papers-execution-matrix.md` 第 20、21 条英文逐字原句，从本地 ODL 提取件精确抄录零修改：
     - `kaplun_2025_multimarket_devig`: *"...we propose a new domain-driven approach that infers true probabilities from betting odds... integrates estimates across multiple groups of betting markets to obtain more robust estimates of true probability."*（PDF 第 1 页，核对完整原句）
     - `zou_2020_bayesian_inplay`: *"Drawing upon a Bayesian method, this paper proposes a dynamic strength model which relaxes assumption of the constant teams' strengths and permits applying in-match performance information to calibrate them."*（PDF 第 1 页，核对完整原句）
  2. 同步刷新上述 3 张 OKF 卡 `generated.at` 并原样保留 `verified[]`。
- **Verification:** `rg` 确认 `19 篇` 在活跃文档中清零、第 20/21 条原典与平局分桶检查全部到位，文件体积 `< 46,080 B`。

### U4. Sync Wiki root index, evaluation index, and OKF log

- **Goal:** 保证 `wiki/` 根目录与评估目录索引、`log.md` 同步反映第 42 张卡片、21 篇原典规模与本次变更审计轨迹。
- **Requirements:** R6, R7
- **Dependencies:** U2, U3
- **Files:**
  - Modify `skills/deep-analysis/wiki/index.md`（line 4 `description` 更新为 `21篇学术原典`；lines 75, 79 标题链接文字更新为 `21 篇学术原典`；§四 lines 60–70 **原封不动**）
  - Modify `skills/deep-analysis/wiki/evaluation/index.md`（lines 7, 21 同步更新 `21 篇`；line 28 末尾注册 `kaplun-2025-zou-2020-tables.md` 条目，文件总数说明与链接对齐）
  - Modify `skills/deep-analysis/wiki/log.md`（在 line 3 `## 2026-11-25` 顶部追加一条本次入库记录，列明改动文件清单、ODL 原件核对口径、社区线索边界及实际 `validate.py --strict` 输出）
- **Approach:** 遵循 `okf-generate` 索引规范，保证 `wiki/index.md` 与 `wiki/evaluation/index.md` 的描述摘要及子卡入口与实际磁盘 42 份文件一一对应。
- **Verification:** 全库互链在 `validate.py --strict` 下零断链。

### U5. Run OKF strict validation, H2/size/link checks, and Graphify incremental sync

- **Goal:** 完成全库合规验真、边界核查与知识图谱同步。
- **Requirements:** R7
- **Dependencies:** U4
- **Files:** 无新增文档编辑（如实同步 `graphify-out/` 产物）
- **Approach:**
  1. 执行 Verification Contract G1–G5 全部只读检验；
  2. 按 `skills/post-review/references/03-巡检与Evo环境.md` 步骤 8.5 运行 Graphify 增量同步（仅增量刷新 `graphify-out/`，若模型端超时或报错如实记录于 `log.md`/汇报中，绝不补造成功）。
- **Verification:** G1–G6 全部完成并留存真实终端输出。

---

## Verification Contract

> 以下基线均于 2026-11-25 规划前在工作区实测取得，任何一项不达预期即停线排错。

### G1. OKF v0.3 全库严格校验
- **命令:** `python "C:\Users\home\.gemini\config\plugins\okf\skills\okf-generate\scripts\validate.py" "skills/deep-analysis/wiki" --strict`
- **当前基线（实测）:** `41 files checked: 0 errors, 0 warnings, 68 info. The bundle is conformant.`
- **通过标准:** 严格输出 `42 files checked: 0 errors, 0 warnings`（新增 1 张证据子卡使检查文件数从 `41` 增至 `42`，且 `errors == 0`、`warnings == 0`）。

### G2. 新学术原典与跨卡互链落地门禁
- **命令:** `rg -n -e "kaplun_2025_multimarket_devig" -e "zou_2020_bayesian_inplay" skills/deep-analysis/wiki skills/post-review/references/01-论文与庄家复盘.md`
- **当前基线（实测）:** `0` 命中。
- **通过标准:** 在 `kaplun-2025-zou-2020-tables.md`、`de-vigging-oo-epc.md`、`goal-processes-skellam.md`、`lineup-bayesian-dynamics.md`、`corp-calibration-decomposition.md`、`nineteen-papers-execution-matrix.md` 与 `01-论文与庄家复盘.md` 中至少命中 `14` 行；且无任何社区帖 URL 被写入 OKF `sources[]`。

### G3. 21 篇计数一致与历史路径保链门禁
- **命令:** `rg -n "19 篇|19篇" skills/deep-analysis/wiki/index.md skills/deep-analysis/wiki/evaluation/index.md skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md skills/deep-analysis/wiki/evaluation/scoring-and-bias-firewall.md skills/post-review/references/01-论文与庄家复盘.md`
- **当前基线（实测）:** 含上述 5 文件在内共命中 `15+` 处（`log.md` 历史记录保留不动）。
- **通过标准:** 输出 `0` 命中，且 `Test-Path "skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md"` 返回 `True`。

### G4. 三项社区工程防线落地门禁
- **命令:** `rg -n -e "重复计价|Double Counting" -e "抓数截止|最后实际变盘" -e "平局.*分桶|Draw one-vs-rest" skills/deep-analysis/wiki/features/lineup-bayesian-dynamics.md skills/deep-analysis/wiki/features/odds-timeseries-dynamics.md skills/deep-analysis/wiki/evaluation/corp-calibration-decomposition.md skills/post-review/references/01-论文与庄家复盘.md`
- **当前基线（实测）:** 仅 `lineup-bayesian-dynamics.md:94` 存在 1 处“重复计价”，其余 3 份文件命中数为 `0`。
- **通过标准:** 4 份目标文件均命中对应防线关键词（每文件至少 1 行新增/更新命中）。

### G5. 受保护边界、单卡体积上限与 H2/Diff 纯净门禁
- **命令（核查边界与格式）:**
  1. `git status --short` 确认本次增量改动**仅限** `docs/plans/`、`skills/deep-analysis/wiki/`、`skills/post-review/references/01-论文与庄家复盘.md`（及 `graphify-out/`），未修改 `AGENTS.md`、`skills/deep-analysis/SKILL.md`、`skills/match-scraper/`、`skills/recommendation/`、`data/`、`.evoontology/`；
  2. 核查所有新建与修改的 Markdown 文件字节数均严格 `< 46,080`；
  3. 人工/检索核查新增 `git diff` 中无任何球队名、具体 `matchId`、已完场赛果或未经授权的硬阈值魔数；
  4. `git diff --check` 退出码为 `0`。

### G6. Graphify 增量同步
- **动作:** 执行 `skills/post-review/references/03-巡检与Evo环境.md` 步骤 8.5 的 Graphify 增量更新，实录完成状态与实际命令输出。

---

## Definition of Done

1. U1–U5 全部完成且上述 G1–G6 实测输出完整留存；
2. 42 份 OKF 知识库文件全量通过 `validate.py --strict`（`0 errors, 0 warnings`），新卡、改卡全部 `< 46,080 B`；
3. 2026-10-29 暂停独立泊松边界、H2 量化防劣化三铁律及同源学术/非同行评审隔离规则无任何破损；
4. 未写任何 `.py/.ps1/.js/.bat/.sh` 临时脚本或 `.txt` 中间文件，未执行 `git commit` 或 `git push`。
