---
title: 四引擎首选裁决与验证计划
type: feat
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# 四引擎首选裁决与验证计划

2026-12-12 修订原计划。本文只规定实施与验收方式，尚未据此调整生产裁决。

## Goal Capsule

- **Objective** 每场首选都能说明做市商如何定价、哪项证据支持该方向，以及另外两项为何更弱。用后续独立批次检验全量首选命中率能否超过同一时点直接选平博最低赔。
- **Means** OO-EPC 只提供市场先验和对照。由 `arbitrate_primary_1x2` 统一裁决，封存、回放和结算共用同一份首选凭证（KTD1、KTD4、KTD5）。
- **Authority Hierarchy** 依次遵守 `AGENTS.md` 硬闸门及 H1–H4、产品要求 R1–R10、技术决策 KTD1–KTD6、实施单元 U1–U6。
- **Stop Conditions**
  - 未过 SC1 的量化分量只做影子评估，线上权重归零。概率可退回市场，首选不得自动跟随。新卡缺有效凭证即 `unverified`，保留工单并退回补证，禁止缩表或补填最低赔。
  - 截止后信息、赛果、队名、场次 ID 进入特征，或 `cid=1129` 进入市场先验时，整次评估作废。
  - 实施、变更稳定战法正文、提交或推送均按各自的授权边界执行。
- **Execution Profile** `code`，涉及 `supodds-mcp`、封卡、交付、Wiki 与赛后结算。
- **Finish & Ship Owner** 用户批准实施后，由 `ce-work` 在本地执行与验证。Git 操作另行授权。

---

## Product Contract

### Summary

首选与最低赔一致也要有独立依据。先按时间梳理初盘、变盘和截止盘，比较欧指、让球与大小球对胜、平、负的支持和反证。再由统一裁决器核验残差、校准、贝叶斯战法与 Wiki 证据，给出首选、次选、来源、理由和信心。赛后按实际首选评分，单独评价概率质量。

### Problem Frame

2026-12-12 复核了三组不同用途的记录。方向一致只能说明结果相同，无法据此认定当时照抄了最低赔。

| 样本 | 已观察结果 | 能回答的问题 |
| :--- | :--- | :--- |
| 12 月 1 日至 9 日封存的 49 张卡 | 43 场首选与卡内市场首位一致。只有 44 场进入本次已结算对照 | 衡量方向重合度。缺失的资格字段按未知处理 |
| 同期已结算 44 场 | 同向 38 场，双方均中 17 场。改选 6 场，系统中 2 场，基准中 3 场，双方均错 1 场。合计首选 19/44，市场 20/44 | 改选净少中 1 场。次选命中另报，不能补记首选 |
| 2026-10-29 至 2026-12-09 旧版滚动回放 | 267 个库，247 场匹配赛果，34 个销售日。市场 146/247，Brier 0.563425，LogLoss 0.951891。原始 VA 142/247，原始残差 146/247。门控后两者均为 146/247，实际启用均为 0 场 | 只作开发基线。旧门槛 `n_wf >= 123` 允许全量回退通过，无法证明模型贡献或新方案提准 |

三个可复现的缺口决定修订范围。

1. `sync.py::_compute_primary_ab_eval` 缺实际首选时用 `raw_top1_cls` 补位。现有 `pack_card.py` Gate 6b 只对部分改选核验依据，同向选择缺少同等核验。
2. `walkforward.py` 按开球时间切折，提取行情后才构造开球前一分钟的截止时间。真实提前决策可能看到后续行情。校准历史也缺少逐场同源的样本外残差分数。
3. 旧状态文件的 `beta_norm_selected = 0.001693`、`OVERFITTING_SIGNAL` 与本次回放末折的参数属于不同快照。旧训练诊断的 Brier 差来自聚合预测，不能定位到首折。初始化和每日重训均能写状态，缺统一的晋升依据。

### Key Decisions

- **首选独立裁决**（session-settled: user-approved）最低赔和反热门都没有优先权。价格反映做市商报价，不能替代真实注额。没有注额账本时，诱导、阻热和净赔付判断均标为可推翻的假设。拒绝用改选比例考核模型。Governs R5, R8, R9, R10.
- **全量与核心分账**（session-settled: user-directed）全量工单逐场留痕，高信心核心单独统计。禁止用子集成绩代替整批成绩。Governs R7, R9.
- **禁止单场补丁**（session-settled: user-approved）只使用可跨场验证的赛前信号，禁止按球队或案例编号写例外。Governs R1, R6, R10.
- **分档改选**（session-settled: user-approved）各档都可改选。中深盘的量化改选比浅盘需要更强的独立支持。具体判据在历史窗内确定。Governs R4, R5, R8.

### Requirements

**信号提取与引擎资格**
- R1. 提取盘口不变与热门缺少低水支持的交互、平局概率变化、大小球水位差及体彩与平博差值。四项定义归 U1。球队和场次标识不得进入预测特征，体彩 `cid=1129` 只参与差值计算。
- R2. 残差模型在 `(FAV, DRAW, DOG)` 坐标中按时间扩窗训练，`min_train >= 80`。保留折级正则化、参数收缩和样本外表现，模型拟合不得自授首选权。
- R3. VA/Mondrian 用逐场样本外分数校准。历史和当前按同一版本、同一输入来源配对。缺合格历史时校准修正归零并注明原因。
- R4. 仅适用且无反证的 `HEALTHY` 战法可参与分层经验贝叶斯估计，形成连续、有界的 `bma_log_odds_shift`。观察、漂移告警及未知状态的战法权重为零。Thompson 抽样只探索低信心非核心候选。

**首选裁决与封存**
- R5. `arbitrate_primary_1x2` 是唯一首选出口。分开冻结市场首位、融合概率第一名和最终首选。无论保留热门还是改选，都须说明同一截止时点的独立证据、竞争解释及反证。
- R6. 残差、VA/Mondrian、BMA 分别验证，组合另验。只有 U4 对该版本签发的有效资格才能使量化修正参与正式裁决。单项失败清零该项，剩余分量只能按已验证的配置运行。组合失格时整组退出正式裁决。不得用组合成绩代替单项资格。
- R7. 核心账沿用 `HIGH_CONVICTION`、与市场同向、无未决冲突、无阵容或跨盘限幅的既定条件。风险未知、仅市场回退和探索样本均不进核心。核心资格不得反向决定全量首选。
- R8. 新赛前卡必须携带 `decision.primary_arbiter`。核对身份、来源、时点、首选和次选，以及资格、反证和改选依据。缺失或矛盾时标 `unverified` 并阻止封存。旧卡仅保留原始事实。

**结算反馈与战法归属**
- R9. 分账记录全量、核心、各量化引擎和最终改选。每层分开报可评估、获准、实际贡献和改选数。连续两个独立已结算批次零资格或零改选时发 `ENGINE_DORMANT_ALERT`，只提示复核，禁止为增加改选而调参。
- R10. 分析工位负责三端证据，Wiki 负责适用条件和 `not:` 反证。裁决器负责首选排序。封卡、交付和复盘只核对同一结果。

### Success Criteria

- SC1. 全库严格滚动回放保留 `N_wf >= 240` 的覆盖要求。各候选按 KTD6 在冻结后的独立批次上分别统计 `n_evaluable`。在预定评估期结束且有效配对充分时，须同时满足 `oos_primary_hit_rate > market_fav_hit_rate`、`flip_net_gain > 0`、`brier_delta <= 0.0`、`logloss_delta <= 0.0`，且相对移除该分量的同场判定净多命中。覆盖不足、证据不足或无法配对均报 `INSUFFICIENT_EVIDENCE`，不得晋升。
- SC2. 合成强信号用例能让至少两个独立数学分量产生有界贡献。真实数据逐项报告资格、贡献和失败原因，禁止强制启用。验证升降级路径通过与真实提准获证分开验收。
- SC3. VG6 的两套测试与 OKF 检查通过。封存、交付、每日同步和复盘对同一场的实际首选、来源及命中判定一致。
- SC4. 四场冻结回放只检验行为。获益组检查浅盘不动且热门零低水时能否识别平局或冷门，保护组检查热门低水防守仍在时会否误翻。两组独立报告，均无权证明全月或未来提准。

### Scope Boundaries

**In Scope**
- `MCP/supodds-mcp/` 的特征提取、残差训练与诊断、Venn-Abers/Mondrian 校准、BMA 战法修正、统一裁决、滚动验证和每日分账。
- `skills/deep-analysis/scripts/pack_card.py` 的 Gate 6b 与 `card_version: 3` 加法扩展。新封存必验，旧卡可读。`skills/recommendation/SKILL.md` 只核交付一致性。
- U5、U6 所列分析与交付规约、战法适用条件、`settle_day.py` 和复盘报告。稳定战法正文沿用原审批流程。

**Non-Goals (Considered & Explicitly Excluded)**
- 延续独立泊松模型暂停状态，不改变现有进球数引擎。
- 保持采集、源站端点和七表库结构不变。市场时序来自只读库，证据截止、历史战法版本及风险状态另取既有赛前凭证。缺项按 KTD6 处理。
- 保留历史卡和累计战绩原件。回放只产出独立评估结果。
- 不新增深度网络、整套树模型、资金分配或承诺收益。用配对净多命中场数评价改选。

**Deferred to Follow-Up Work**
- 分联赛在线自动调参另行论证，原计划的每桶 500 场仅作后续评估条件。
- 让球与进球数联合优化另行规划。

### Acceptance Examples

以下均为可控测试条件，具体数字只描述用例。

| 用例 | 给定与操作 | 必须观察到的结果 |
| :--- | :--- | :--- |
| AE1. 浅盘改平 · R1、R5、R8 | 盘口不动、热门零低水、欧指热门走弱。三端证据支持平，已获准的修正使平超过分档门槛 | `recommended_primary = D`，`flipped_from_market = true`。卡片映射为「平」，凭证可核，不查通道口号 |
| AE2. 保留热门 · R5、R7 | 平手盘多家公司持续低水防守热门，欧指同向。再移除独立证据，仅保留低赔 | 前者写清其余两端较弱的依据并保留热门。后者 `unverified`，不能封存或进入核心账 |
| AE3. 降级与告警 · R6、R9 | 残差单独验收仅 LogLoss 恶化。首批结算重跑一次，再结算第二个零资格批次 | 首批即零权，同批重跑不报警。第二批触发该层 `ENGINE_DORMANT_ALERT`，下批直接复评 |
| AE4. 漂移战法 · R4、R8 | 同时提供 `HEALTHY`、`DRIFT_WATCH`、`DRIFT_ALERT`，随后移除健康战法 | 只有健康战法可贡献。移除后 BMA 为零。漂移告警项不得担任主树或冲突胜者 |
| AE5. 候选被拦 · R5、R9 | 市场首位 H，融合第一 D 未过分档门槛，独立证据支持 H。先冻结裁决，后揭晓 D | 首选 H 未中，改选数为 0，保留拦截原因。概率损失按原 `fused_probs` 计算。删掉凭证后不得补算 H 或 D |
| AE6. 提前封存 · R1、R3、R6 | 提前 8 小时封存，随后新增变盘、伤停、战法版本和一场迟报赛果 | 同一截止的先验、特征、校准历史、资格和首选逐项不变。无真实截止的记录只计覆盖缺口 |

---

## Planning Contract

### Key Technical Decisions

- KTD1. **先验与裁决分离**（session-settled: user-approved）。用同一截止的 OO-EPC 概率作为对数偏移模型的起点。先验只进概率计算和基准对照，最终选择走下方裁决表。Governs R5, R6.
- KTD2. **稀疏残差**。保留 8/10 维兼容，评估 14 维特征和带市场偏移的 Elastic-Net。只在内层历史窗确定特征、缩放和正则化。`beta_norm_selected` 在相同尺度上作收缩诊断，不能仅凭系数大小推断准确率。Governs R1, R2.
- KTD3. **同源校准与战法归因**。VA 对其实际输入只计算增量。BMA 用有效样本量收缩健康战法的方向贡献。Wiki 提供适用条件和反证，同一条证据只计一次。Governs R3, R4.
- KTD4. **分档改选与核心隔离**（session-settled: user-directed）。浅盘和中深盘分档校验优势。中深盘量化改选需要独立证据同向，残差与基于同一残差的校准不算两票。Thompson 探索限低信心非核心候选，保留抽样版本和种子。Governs R4, R5, R7.
- KTD5. **封存与验签**。裁决器给出唯一结构化凭证。验卡、交付和赛后只校验或消费，不重新排名。历史无凭证和新卡缺证按不同场景处理。Governs R5, R8, R10.
- KTD6. **时点与资格单写**。U4 统一管理历史切分、样本外评分和版本晋升。相同规则覆盖初始化和每日重训，U1、U2 只提供候选与诊断。Governs R2, R3, R6, R9.

### High-Level Technical Design

以下图表约定输入、输出和权限边界。实现时复用现有生产入口。

#### 数据流与责任

```mermaid
flowchart TD
  T["赛前凭证与截止时点"] --> M["U1 同时点市场先验与跨盘特征"]
  M --> R["U1 残差候选"]
  M --> C["U2 同源 VA 与 Mondrian 校准"]
  R --> C
  T --> P["U6 冻结战法、三端证据与风险"]
  P --> B["U2 健康战法的 BMA 修正"]
  P --> A["U3 唯一首选裁决器"]
  M --> A
  R --> A
  C --> A
  B --> A
  G["U4 截止前有效的资格版本"] --> A
  A --> V["U5 验证凭证、封存与交付"]
  V --> S["U4 结算与独立滚动验证"]
  S -->|只供后续批次| G
```

#### 输入与裁决凭证（KTD1、KTD5）

| 环节 | 必须核对的字段和含义 |
| :--- | :--- |
| 定位 | U3 返回 `matchId`、`db_sha256`、`evidence_cutoff_at`、阶段、用途、策略版本、训练上界、资格版本、输入与结果摘要。由调用方关联宿主调用标识。标识符只关联记录 |
| 市场 | `market_probs`、`market_source`、`market_top1`。用同刻平博 `177` 作主对照，缺失时非体彩共识只作单列诊断，不能绕过既有核心机构覆盖检查。无合格报价不计算 |
| 独立证据 | 分析工位先冻结三端支持与反证、独立排序及各方向成立条件，再看模型候选。记录大众可能追逐的题材、做市商定价假设、同刻欧亚与大小球的支持或矛盾、另一种解释和推翻条件。引用具体时点、伤停体能与适用战法。只填低赔排名或布尔值无效 |
| 模型 | `fused_probs`、`candidate_top1`、各层可用性、授权、实际贡献、风险限制及已触发的反证。残差内部坐标先转回主、平、客，市场首位按三类取值。比较未舍入值，精确并列沿用 `H/D/A` 顺序并留痕，禁止用显示百分比重新排序 |
| 结果 | `recommended_primary`、`recommended_secondary`（不同的 `H/D/A`）、`primary_source`、`confidence`、`flip_reason_codes`、`flipped_from_market`、`high_conviction_eligible`。附引用和拦截原因。有效改选只由最终首选与市场首位是否不同决定 |

#### 裁决顺序与失败处理（KTD4）

| 输入与约束 | 唯一出口的处理 |
| :--- | :--- |
| 证据缺失、三端未对质、来源矛盾或关键反证未解 | 标 `unverified` 并列出待补项。首选、次选和改选状态留空，保留该行，退回分析，不签发正式推荐 |
| 量化轨有效且有非零贡献，候选方向满足预先冻结的支持条件 | 同向也核验证据。异向须通过分档门槛和反证检查。候选与独立首位不同时，说明哪些可验证增量足以改变排序。采纳时记 `primary_source = arbiter_fused`，逐项解释贡献 |
| 量化未获准、无增量或候选被拦 | 裁决器只可采纳已独立核实的三端结论，记 `primary_source = physical_evidence`。异向仍须满足既有物理弃守或战法适用条件，不能把受阻的模型候选重新贴标签放行。缺独立依据回到 `unverified` |
| 已定首选 | 从事先冻结的独立排序中取最靠前且与首选不同、有证据支持的次选。主次选任一缺证均回到 `unverified` |
| 新封存缺凭证或主次选不符 | Gate 6b 拒绝，交付端保留缺口并停线。禁止以裸概率、次选、旧卡模式或文字口号补位 |
| 已封存旧卡缺凭证 | 有明确首选则保留原始历史账并标 `legacy_unverified`，无首选则不可评分。均不能冒领新裁决器贡献或写回历史 |

#### 资格生命周期（KTD6）

```mermaid
stateDiagram-v2
  [*] --> COLD_START
  COLD_START --> EVALUATING: 训练与历史输入就绪
  EVALUATING --> INSUFFICIENT_EVIDENCE: 独立配对样本不足
  EVALUATING --> ACTIVE_ELIGIBLE: SC1 全部通过且版本有效
  EVALUATING --> INELIGIBLE: SC1 指标退化或时序违规
  ACTIVE_ELIGIBLE --> EVALUATING: 到达预先声明的复评点
  ACTIVE_ELIGIBLE --> INELIGIBLE: 授权失效或因果校验失败
  INSUFFICIENT_EVIDENCE --> EVALUATING: 后续批次补足
  INELIGIBLE --> EVALUATING: 新证据或新版本
```

`ENGINE_DORMANT_ALERT` 只提示复核，不改变资格或自动调参。逐引擎以有评价机会且去重后的结算批次计数，连续两批同一条件为零才触发。重跑同批不累加，无机会时显示 `N/A`。下一批直接复评并按条件解除。不能从零改选推断欠拟合，参数收缩、训练与样本外差距及损失变化分别保留作诊断。

#### 概率融合与去重（KTD1、KTD3）

```text
市场先验 → 加入合格的残差偏移 → 得到本场校准输入 P_in
校准偏移 = log(P_calibrated) − log(P_in)
融合概率 = softmax(log(P_in) + 有界校准偏移 + 有界战法偏移)
融合概率第一名 → 独立证据与分档检查 → 最终首选或未核实
```

归一化后统一处理零概率，非有限输入拒收。偏移统一居中，每层只加权一次，再限制总偏移。所有量化权重为零时 `fused_probs = market_probs`，该等式不能生成首选。通过逐层消融检验同源证据重复贡献。

#### 时点、评分与晋升（KTD6）

1. **先定时点**。M1 的 `evidence_cutoff_at` 与卡片 `announce.memory_summary.data_ref.odds_cutoff` 同一瞬间且早于开球。统一时区后按时间戳升序，先传截止再提取。只保留截止时已可见的非滚球记录。同一截止的场次成组隔离。缺可信截止或版本的行留在覆盖报告，收盘诊断另列，禁止用开球前一分钟代填。
2. **隔离未来信息**。训练行自身的特征不得晚于其自身截止。内外折均要求 `train.kickoff_at <= min(test.evidence_cutoff_at) - 3h`，且赛果首次可证实可用时间 `result_available_at` 不晚于同一缓冲边界。无可信赛果时间不能进当时训练、校准或后验。若只知本次首次结算时间，保守从此次起算，重跑不得前移。预测、证据与状态版本先冻结，目标赛果只在评分时关联。
3. **择模与验收分离**。在更早的内层时间窗选择超参数、权重、特征和分档阈值。依据开发期按销售日分块的波动与预期可检出的增益，事先确定所需有效配对数和复评批界，连同策略版本、训练更新规则、样本范围写入 U4 评估报告。未预定或未达到时不晋升。对未参与选择的后续整批逐场生成样本外预测。旧 247 场已用于诊断和选型，不能复用作独立验收。更换策略须重新划定后续批次，不得反复挑选有利终点。
4. **独立测贡献**。市场、残差、VA/Mondrian、BMA 和组合使用同场同刻的基准。影子评估允许未获正式授权的候选按预定配置出分，不影响实盘。单项仅打开待测分量，VA 依输入来源分开评估。组合只用当折之前已有单项资格的分量。每项与移除该项的同场结果配对，整个组合与纯物理裁决配对。线上资格仅对后续批次生效，禁止用市场回退充当候选成绩。
5. **按最终选择评分**。回放重调同一裁决器，按 `recommended_primary` 评分。线上结算核对实际交付与冻结凭证后评分。`flip_net_gain = flip_wins - flip_losses_to_market`，两者均错记零，同一配对集内净增应等于双方命中数之差。Brier、LogLoss 和校准只用冻结的概率向量，差值均为候选减同场市场。报告逐批配对差和按销售日分块的不确定区间，不将样本内领先外推为保证。

| 统计范围 | 分母与边界 |
| :--- | :--- |
| 全量工单与全库 | 分列工单 N、库总数、匹配赛果数、真实截止数、缺失原因、冷启动、回退、已核实与未核实。全量首选单列已命中数、已核实可评分数及覆盖率，缺行不得宣称全量提准 |
| 全库 `N_wf` | 沿用回放报告的 `n_wf`，按场次去重，要求有赛果、有效开球时间和可用赛前市场基线。冷启动及市场回退计入覆盖。缺真实决策截止的历史场次仅可列为覆盖诊断，不能按收盘数据还原当时选择 |
| 逐轨 `n_evaluable` | 只计策略冻结后具有真实样本外候选、同刻平博基准、合格赛前输入、最终裁决和赛果的配对场。排除冷启动、纯市场回退和缺证。有效候选被拦但有独立裁决时照计。保留同向及零改选场。消融比较报共同配对数和单侧缺失，不得从缺失中记增益 |
| 使用情况 | 分列候选可评估、线上获准、实际非零贡献、实际改变方向、被拦、改对、改错和双方均错。核心账只取 R7 通过行。各轨分母可不同，横比另报共同交集 |

仅用旧 247 场且至少 80 场起训时，最多剩 167 场可作开发外折，真实时点筛选还会减少。当前独立验收需靠冻结后的新批次积累。空集、全回退或只在核心子集领先均不得晋升。

### Alternative Approaches Considered (H1 Academic & Open-Source Comparison)

| Reference / Prior Art | Applicable Context | What We Borrow | What Does Not Apply | Decision & Trade-Off |
| :--- | :--- | :--- | :--- | :--- |
| [Goto 等的市场去水](https://arxiv.org/abs/2604.17194) 与 [Levitt 的定价研究](https://www.nber.org/papers/w9422) | 隐含概率、做市动机 | 以同刻报价建立基准，检验价格与跨盘证据是否冲突 | 去水不能恢复注额，其他运动的结论不能直接认定本场诱盘 | 保留 OO-EPC 和可证伪的定价假设。增量由本项目验证（KTD1） |
| [Cawley 与 Talbot](https://www.jmlr.org/papers/v11/cawley10a.html) 与 [滚动预测原点](https://otexts.com/fpp3/tscv.html) | 时序选型与验收 | 把选择过程置于历史窗，留出未来批次 | 随机拆分和按行数设置间隔无法处理不同开球时间或延迟赛果 | 以真实可用时间切分，牺牲部分覆盖换取可复现的赛前对照（KTD6） |
| 现有 `conformal.py`、`bayesian.py` | 概率校准与战法反馈 | 保留区间、后验和漂移状态 | 不能把同一证据重复加权，区间变窄也不等于首选提准 | 分源校准，有界修正，分别消融（KTD3、KTD4） |
| 稀疏偏移模型与整套树模型 | 识别跨盘交互 | 显式建模盘口不动和水位组合 | 当前样本不足以支持按联赛反复搜索复杂交互 | 先与既有正则化基线同窗对照。新增特征允许被淘汰（KTD2） |

### System-Wide Impact

- **兼容与上线**。先以只读回放和隔离的影子候选验证。待工具、卡片、交付和结算消费者齐备后，同一版本切换新封存入口。旧记录按既有封存批次识别，禁止新卡自行声明旧版以免验。回滚恢复上一整套兼容版本，拒读混合版本。
- **写入边界**。源库只读。候选特征与模型状态通过既有原子写入器保存，绑定相同代次、训练上界和数据摘要，最后发布资格。发布失败保持上一完整可验证版本，失效授权零权。评估默认只读，测试不得覆盖生产状态。
- **交接**。`announce.memory_summary.decision.primary_arbiter` 持有完整凭证，`announce.comprehensive_assessment.picks` 保留正式选择。第六列仍展示原始 OO-EPC，融合概率单存。外层只传现有指针和必要引用，沿用原有大小上限。

### Risks & Mitigation

- **热门偏差与反向偏差**。分开报保留热门、改平、改冷及未决样本。用同场对照检查每次改选的得失。四场行为回放不参与定阈值。
- **同源证据与误归因**。残差、校准、Wiki 或 BMA 引用同一底层信号时，保留来源标识，按消融结果报告边际贡献。若获益完全来自独立物理判断，量化层不得凭这组收益晋升。
- **体彩混入市场基准**。`_resolve_market_probs` 和 `CORE_EURO_8_CIDS` 排除 `1129`。单独读取体彩报价，只用于同向差值 `p_1129 - p_177`。任一端缺失则保留缺失标记。
- **线上与回放漂移**。共用 `vectorize_market_features` 和同一裁决实现。特征顺序、空值掩码或资格版本不匹配即拒用该分量，保留原因。
- **回放与交付混淆**。U3 的公开工具只允许正式用途。影子候选、盲测结果和未经核实的选择均不得进入实盘成绩。

---

## Implementation Units

执行顺序为 U1 → U2 → U3 → U4 → U5 → U6。每个单元先用现有入口复现缺口并建立失败用例，再改实现。以下验证均为执行阶段目标。

### U1. 同时点跨盘特征与残差候选

- **Goal** 在实际截止时点生成一致的线上与离线特征，提供可独立评估的残差候选。
- **Requirements:** R1, R2, R6
- **Dependencies:** None
- **Files:**
  - `MCP/supodds-mcp/engines/feature_extractor.py`
  - `MCP/supodds-mcp/engines/residual_model.py`
  - `MCP/supodds-mcp/engines/diagnostics.py`
  - `MCP/supodds-mcp/tests/test_residual_and_diagnostics.py`
- **Approach:**
  1. 按 KTD2、KTD6 在行情过滤前传入真实截止。`FEATURE_NAMES_14` 追加四项。`dead_line_draw_trap` 表示浅盘不动、热门零低水与热门概率走弱的交互。`delta_p_draw_full` 用相同机构的平局概率由初盘到截止的变化。`ou_water_cooling` 取同一盘口大球水位减小球水位。`sporttery_scissors_gap` 取同刻同方向的体彩与平博差值，独立取值，禁止混入先验。
  2. 明确水位两端、公司覆盖与初终盘配对。缺任一所需端点时保留缺失标记，不得写成零低水或零差值。以训练折估计缺失填充值，仅在同一特征版本内复用。特征阈值由内窗选择，禁止以案例倒推常数。
  3. `fit_residual_model` 接收带时点的样本或经验证的折索引。比较既有 L2 与稀疏候选，缩放、特征筛选和惩罚选择均在各内层训练折拟合。只返回参数、样本外概率、折级损失、收缩与收敛原因。`evaluate_ternary_health` 保留诊断，不得写生产 `health_state` 或 `residual_feedback_eligible`。
- **Patterns to follow** 复用只读 SQLite 入口、残差对称坐标和 CORP 分解恒等式检查（误差 `< 1e-9`）。
- **Test scenarios:**
  - 强信号合成样本能学习正确方向，交换主客后结果对称。弱信号可收缩到零，二者均无授予资格的副作用。
  - 冻结库副本与线上 `vectorize_market_features` 的 14 维向量逐项相同。仅改副本中的体彩报价时，只有 `sporttery_scissors_gap` 改变，`market_probs` 逐位不变。
  - 提前封存、乱序变盘、同刻两场、缺少体彩或大球水位、旧维度状态及不收敛分别测试。检查 AE6，任何截止后更新均不改动既有特征。
- **Verification** `py -3.13 -m pytest MCP/supodds-mcp/tests/test_residual_and_diagnostics.py -q` 覆盖 VG1 和折级诊断。

### U2. 分源校准与贝叶斯战法修正

- **Goal** 用真实样本外历史估计校准和战法的增量，限制同源证据重复计权。
- **Requirements:** R3, R4, R7
- **Dependencies:** U1
- **Files:**
  - `MCP/supodds-mcp/engines/conformal.py`
  - `MCP/supodds-mcp/engines/bayesian.py`
  - `MCP/supodds-mcp/tests/test_contextual_bayesian.py`
  - `MCP/supodds-mcp/tests/test_server.py`
- **Approach:**
  1. 按 KTD3、KTD6 消费逐场样本外分数。保留独立市场流和残差输入流，记录当时的来源、资格、截止、模型版本和训练上界。残差有效时用当时可得的残差修正分数，否则用市场流。禁止用全量模型回填历史或混用两种分数拟合。缺同源历史时保留区间诊断并将校准权重置零。
  2. `conformal.py` 以区间宽度和分类覆盖偏差估计有界的 `va_mondrian_logit_shift`，只修正当前输入。`bayesian.py` 对匹配的健康单向战法按 `n_eff / (n_eff + m_shrink)` 收缩，汇总居中的 `bma_log_odds_shift`。限幅值、收缩量和可靠性映射只在内窗估计并冻结。
  3. `DRIFT_ALERT`、`DRIFT_WATCH`、已命中反证、仅双选或未知历史状态的战法均无首选权。先定非核心探索范围，记录种子与实际候选，保证回放可复现。扩展账本的 `engine:` 类型、实体名白名单、写入校验和重建映射，禁止当作战法再次训练。实体清单归 U4。
- **Patterns to follow** 复用 `ConformalEngine._filter_causal`、`BayesianTrackerEngine._filter_causal_rows`，二者均执行 KTD6。
- **Test scenarios:**
  - 两条方向一致的健康战法产生有界、居中的平局修正。AE4 仅留观察或告警战法时修正为零。单独统计战法命中反证的原因。
  - 残差有效、无效、历史不够和来源不匹配四种输入分别验算。改动未来标签不得改变过去的校准输出。相同抽样种子与冻结输入应重现同一候选集。
  - 所有战法均无观测时，三项修正均为零且无非有限值。开球或赛果可用时间超出 KTD6 的缓冲边界时，VA 与 BMA 历史均排除该场。
- **Verification** `py -3.13 -m pytest MCP/supodds-mcp/tests/test_contextual_bayesian.py MCP/supodds-mcp/tests/test_server.py -q` 覆盖 VG2。

### U3. 统一首选裁决器 `arbitrate_primary_1x2`

- **Goal** 在线工具和回放共用一个确定性裁决函数。把市场方向、模型候选、独立三端判断和最终选择分别留痕。
- **Requirements:** R5, R6, R7
- **Dependencies:** U1, U2
- **Files:**
  - `MCP/supodds-mcp/engines/arbiter.py` (new)
  - `MCP/supodds-mcp/engines/__init__.py`
  - `MCP/supodds-mcp/server.py`
  - `MCP/supodds-mcp/tests/test_server.py`
- **Approach:**
  1. 按 KTD1、KTD4、KTD5 实现 `arbitrate_primary_1x2`。显式输入同刻先验、盘口层级、独立三端结论与引用、候选战法和方向、反证、风险限制、校准与贝叶斯结果。资格从截止前有效的已发布状态读取，拒绝凭调用方自报启用。
  2. 按裁决顺序表分别判定同向、异向、受阻与未核实。保留数学候选被拦的理由。量化失格时对独立证据使用相同核验标准。检查主次选互异，输出与市场不同的最终选择才算改选。
  3. `server.py` 注册一个扁平工具，只暴露正式模式。回放在同一函数内传入冻结的历史资格或隔离的候选配置。影子结果标明用途，禁止封存成实盘。工具凭证绑定当场、证据截止、输入摘要、版本和结果，可与实际调用记录逐项核对。
- **Patterns to follow** 复用 `server.py` 的扁平工具参数与结构化错误码。U4 完成前仅用测试夹具提供授权，生产默认零权。
- **Test scenarios:**
  - AE1 验证浅盘独立支持与有效修正共同促成改平。相同修正用于中深盘时，缺第二项独立支持或未达到相应优势门槛，均不得由量化路径改选。
  - AE2、AE3、AE5 分别覆盖全部零权但有独立依据、仅有低赔、过期资格、候选被拦。零权时概率回到先验，有效物理改选仍须留证，缺证不返回首选。异常状态不得被 `argmax` 覆盖。
  - 用相同先验构造三组证据，分别得到保留热门、合法改选与未核实。再用相反的主客方向、平局为市场首位、并列概率、空风险字段和已知反证验证判定。任何改选、风险不明或探索均不进核心账。
- **Verification** `py -3.13 -m pytest MCP/supodds-mcp/tests/test_server.py -q` 覆盖 VG3 及正式 MCP 调用。

### U4. 样本外评估、资格晋升与结算归因

- **Goal** 统一候选评估与线上决策的时点、评分和资格。每次结算能解释实际首选来自哪里。
- **Requirements** R3, R5, R6, R7, R9
- **Dependencies:** U1, U2, U3
- **Files:**
  - `MCP/supodds-mcp/engines/walkforward.py`
  - `MCP/supodds-mcp/engines/common.py`
  - `MCP/supodds-mcp/engines/sync.py`
  - `MCP/supodds-mcp/engines/bayesian.py`
  - `tests/test_evolution_replay.py`
- **Approach:**
  1. 按 KTD6 将 `common.py` 读取的赛前字段与计分标签分开，先对全量登记覆盖。按真实截止、版本和输入摘要关联历史战法、方向、上下文、反证与阵容风险。禁止把当下 Wiki、当下状态、原卡最终首选或目标赛果当作候选输入。未核实风险不得默认为无风险。
  2. `walkforward.py` 逐折留存残差样本外概率、当时资格和分数来源供 U2 校准。分别回放 Market、Residual、VA/Mondrian、BMA、Unified Arbiter，并列出移除待测分量的配对结果。候选和线上轨分开。除纯市场对照外均调用 U3，保存候选、实际首选、来源、改选及被拦原因。新策略的独立验收从冻结后首个完整批次开始。
  3. U4 的同一晋升函数是 `residual_feedback_eligible`、各分量资格、组合资格和正式 `health_state` 的唯一写入者。`--bootstrap-state` 与 `sync_day_ledgers` 只能交候选给它。执行 SC1 全部条件，含 `logloss_delta <= 0.0`。同时核对待测分量带来正的配对首选增量。数据不足、仅物理判断获益、版本不符或指标失败均不得授予该项权重。新版本不得继承旧资格。
  4. `sync.py::_compute_primary_ab_eval` 删除实际首选缺失时的 `raw_top1_cls` 补位。新卡按 KTD5 核实交付版本，冲突或无凭证单列 `unverified`。旧卡保留有出处的实际选择，不得用概率倒推。以原始市场概率、各轨概率分别计算 Brier、LogLoss 与 CORP 分解。
  5. `data/bayesian_tracker.jsonl` 按完整实体名分流 `portfolio:1x2_primary`、`portfolio:high_conviction_primary`、`portfolio:sporttery_goals`。逐层记录 `engine:residual`、`engine:va_mondrian`、`engine:bma_playbooks` 与 `engine:arbiter_flips`。记录候选方向、获准状态、贡献及移除该层后首选是否改变。无方向不得虚构命中。`engine_telemetry` 报应写、实写、去重和拒收原因，区分有效重跑与全部拒收。
- **Patterns to follow** 复用 `common.py` 和 `residual_model.py` 的原子写入器。资格、评估区间与配置摘要存入既有 `data/residual_model_state.json` 的版本化区块。逐场样本外分数、真实可用时间及证据引用随既有特征与校准记录保存。每次日更区分策略版本与按冻结规则重训的参数代次。
- **Test scenarios:**
  - AE5、AE6 加入真实截止缺失、未来赛果、同批泄露、候选被拦、双方均错、旧卡缺首选和交付不符。逐场比对线上与回放凭证，未核实行只保留覆盖，不得成为伪命中。
  - 构造全库覆盖 239 与 240 场的边界，以及覆盖达标但独立配对不足、零贡献、全回退、仅 LogLoss 退化、单项退化但组合获益的情形。首次与日更须同判。模拟发布中断、过期授权和重跑，拒用混合代次。
  - 校准层连续两批无改选而其他层有改选时，只有校准层触发对应告警。重复同步、全量重建、非法实体和总账与核心账同时写入均校验持久化行及分账计数。
  - 回放前后逐库比对 SHA-256，确认未改源库、未新增 `-wal` 或 `-shm`。
- **Verification** `py -3.13 -m pytest tests/test_evolution_replay.py -q` 验证机制。`py -3.13 MCP/supodds-mcp/engines/walkforward.py --repo-root .` 做只读覆盖和配对评估。真实晋升另按 VG4，禁止把旧门槛的成功状态作为结论。

### U5. 封卡与交付核对首选来源

- **Goal** 同向、改选使用同一份正式裁决凭证。新卡缺证停线，旧卡不改写。
- **Requirements:** R5, R7, R8, R10
- **Dependencies:** U3, U4
- **Files:**
  - `skills/deep-analysis/scripts/pack_card.py`
  - `skills/deep-analysis/SKILL.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
  - `skills/recommendation/SKILL.md`
  - `tests/test_pack_card.py`
- **Approach**
  1. `03-裁决与交接.md` §3.2 负责卡片字段，§3.2.1 说明核验顺序。分析工位的工具清单、第 9 步及工位 4–5 指向该处。把 U3 正式返回值原样交给 `pack_card.py`，写入 `announce.memory_summary.decision.primary_arbiter`。保留 `card_version: 3`，禁止用卡片自报版本选择旧校验。
  2. 打包时按 KTD5 比对阶段、身份、库摘要、真实截止、市场来源、版本和输入摘要。复用 `_CLASS_TO_CN` 将 `H/D/A` 转成胜、平、负，首选和次选逐项核对 `comprehensive_assessment.picks.1x2_primary/1x2_secondary` 与 `memory_summary.decision.primary/secondary`。用未舍入市场首位及最终首选核对 `flipped_from_market`。
  3. `enforce_playbook_preconditions` 保留 Gate 6b 的战法前提与漂移禁令。检查改平或双选排除原有 ≥40% 热门时，量化路径须有有效授权、非零贡献、分档通过和独立支持。物理路径须有预先冻结的三端依据、适用条件和反证检查。引用具体战法必须满足该战法前提。仅凭 `active_engines` 非空、布尔值或通道口号均不足以放行。错误提示只要求补证或纠正冲突，不建议填回最低赔。
  4. 主会话在封存前用本场实际 MCP 调用记录核对调用标识、输入及结果摘要和主次选。找不到正式调用、影子冒用或任一不符均记 `unverified`，不得翻转至 `completed`。交付工位沿用已核指针与完结证明，零 Shell 核对全量行，不重排。第六列仍取 OO-EPC。
- **Patterns to follow** 打包器不读源库。完整证据留卡内，沿用 `final_answer <= 2048 B`、打包器 `receipt <= 3072 B` 与跨会话指针 `< 2 KB`。`18432 B` 是卡片提醒线。
- **Test scenarios**
  - AE1、AE2、AE4 分别验证三个方向的编码、同向证据及合法改选。覆盖主次互换、重复、错误阶段、跨场复用、错截止、错版本、假授权、零贡献冒充量化和证据不足。
  - 无独立依据丢弃热门仍触发 `FAVORITE_DROPPED_WITHOUT_UNBIND_PROOF`。漂移告警战法担任主树或冲突胜者仍触发 `DRIFT_ALERT_OVERRIDE_FORBIDDEN`。影子禁封，历史卡只读。验证指针恢复、大小边界、交付变更和缺一场时整批停线。
- **Verification** `py -3.13 -m pytest tests/test_pack_card.py -q` 校验打包端。另用真实工具回执走一次隔离交接，替换调用记录后必须阻断封存。

### U6. 战法反证、实际首选对账与四场行为回放

- **Goal** 让每个赛后结论都能追溯到当时的选择。分开验证战法适用性、计分准确性和未来批次的提准效果。
- **Requirements** R5, R7, R8, R9, R10
- **Dependencies:** U4, U5
- **Files:**
  - `skills/deep-analysis/wiki/playbooks/draw-compression-lock.md`
  - `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`
  - `skills/post-review/SKILL.md`
  - `skills/post-review/references/02-报告与记忆.md`
  - `skills/post-review/references/03-巡检与Evo环境.md`
  - `skills/post-review/scripts/settle_day.py`
  - `tests/test_settle_day.py`
- **Approach**
  1. 两张 `stable` 战法卡只定义适用条件、因果解释与 `not:` 反证。记录采纳、反证排除、缺证及其引用，不另设首选权重，不因模型获准删除反证。禁止写入赛例标识、球队或比分。涉及正文调整按维护工位 §8.5.1 先提案，满足盲测、全库验证及明确审批后才修改并收口。未获准时保留原文并记录待验证项。
  2. `settle_day.py` 按 U5 的交付事实与 U4 的计分规则对账，禁止用概率向量还原首选。旧卡有明确选择才记历史成绩，未推演、缺证和冲突分别保留。主次选分开计分。赛果只在揭晓后用于结算，按 KTD6 保留最早可核实的可用时间。
  3. 复盘保持表格先出。随后列出全量覆盖与同场市场对照、核心账、改选净增、逐层资格和休眠告警。显示未核实数、分母和来源，缺平博的非体彩共识另报。对照 `sync_day_ledgers` 的实际持久化计数，不以整批返回成功代替逐项核对。
  4. 预先锁定两场潜在纠偏和两场热门保护样本。新上下文仅接收 M1 核准的原始赛前快照与截止，隔离赛果、旧结论、组别和后验战法。按官方 EvoOntology 只读链路完成取证，先冻结输出再揭晓。核对采集凭证、任务终态和宿主轨迹，禁读项命中数须为零（`FORBIDDEN=0`）。仅实际中止的任务按 M1 标 `interrupted`。不封正式卡、不写生产账、不参与训练。缺原始采集时间或已知答案则仅作普通回放。
- **Patterns to follow** 沿用 `02-报告与记忆.md`、OKF 生命周期和官方 Graphify 增量同步。实施阶段仅在实际修改规约或 Wiki 后按维护工位同步并核对来源。
- **Test scenarios**
  - AE3、AE5 核对总账、核心账、校准层单独停用、改选双方均错、未核实、次选命中和重复同步。两份计分输出的逐场方向、命中数、分母与缺口必须一致。
  - SC4 逐场记录证据支持、是否改选、拦截原因及改选得失。保护组不得无证据误翻。目标答案不可作为输入或调参依据。若适用条件未出现，报告用例未覆盖。
- **Verification** `py -3.13 -m pytest tests/test_settle_day.py -q` 验证计分。另按 VG6、VG7 核对知识库与盲测凭证。

---

## Verification Contract

以下是实施时的验收目标。当前基线来自代码核对及旧回放。按 U1–U6 所列命令留下变更前失败用例、变更后实际输出与版本。回归检查和真实晋升各自报告。

| 编号 | 检查对象 | 当前缺口 | 通过条件 |
| :--- | :--- | :--- | :--- |
| **VG1** | U1 特征与时点 | 现有 8/10 维，缺四项新特征 | 同场同刻 14 维线上与离线最大差 `< 1e-9`。只改体彩时先验逐位不变。AE6 截止后数据对结果无影响 |
| **VG2** | U2 校准与战法 | 缺逐场同源残差校准及 `bma_log_odds_shift` | 不混源、不重复叠加。缺历史、漂移和反证命中均零权。AE4、冷启动、同源消融和种子重放通过 |
| **VG3** | U3 正式工具与回放 | `arbiter.py` 和工具均不存在 | 同一先验在不同证据下分别产生有据同向、合法改选、未核实。核对来源、资格和反证。AE1、AE2、AE5 通过，在线与同配置回放结果一致 |
| **VG4** | U4 资格及实际增益 | 旧回放两项启用均为 0，门控后均与市场同分 | 机制按 AE3、AE6 验证首次发布与日更决定一致，仅 LogLoss 恶化即零权。实际晋升须满足 SC1 全部条件，逐轨列出有效配对、首选命中差、改选净增、Brier 差、`logloss_delta <= 0.0` 及消融差。残差、VA/Mondrian、BMA、组合分别判定，空集、纯回退或只有物理收益均不得通过 |
| **VG5** | U5 封卡至 U6 结算 | 缺 `primary_arbiter`，缺首选时存在市场补位 | 三方向主次映射均通过。换场、篡改、假资格、漂移越权、影子和新卡缺证均被拦截。旧卡无首选不可评分。实际交付、封卡、同步与复盘逐行相符 |
| **VG6** | 测试、持久化与知识库 | 配合 VG1–VG5 的回归检查 | 下列命令均成功。核实分账互不覆盖、重跑幂等、拒收可见、单层停用单独告警。OKF 校验错误和警告均为 0，元数据审计泄漏为 0。另核对战法正文及实际变更的图谱来源 |
| **VG7** | U6 四场行为回放 | 旧案例已知结果，无法充当新策略独立验收 | 四场均有合格快照、独立上下文、`FORBIDDEN=0` 和先裁决后揭晓记录。两组逐场比对新旧选择及理由。纠偏组满足 AE1 条件时须能改选，保护组满足 AE2 条件时须保留，未触发则记未覆盖。不得强翻、择优替换或事后补证。缺一项即不得报告盲测通过 |

在仓库根目录分别执行 VG6，保留每条退出码与实际结果。

```powershell
py -3.13 -m pytest tests/ MCP/supodds-mcp/tests/ -q
py -3.13 skills/post-review/scripts/okf_lifecycle.py --validate
py -3.13 skills/post-review/scripts/okf_lifecycle.py --audit-leaks
```

VG4 使用 U4 只读命令，需逐折凭证时追加 `--include-folds`。以报告的时点、轨道、分母和通过字段核实结论。非零退出须区分执行错误、证据不足与指标未过。带 `--bootstrap-state` 的写入、日更发布、故障注入与回滚只在隔离测试环境验证。

---

## Definition of Done

1. **工程验收**。U1–U6 已实施，VG1–VG3、VG4 的机制测试、VG5–VG6 有实际通过记录。未完成的知识库提案、VG7 盲测及真实晋升分别列明状态，不能用单元测试替代。
2. **影子评估**。冻结候选与后续批界。未获准时保留零权和明确原因，继续积累独立配对。证据不够标 `INSUFFICIENT_EVIDENCE`，已证实无效的实验分支退出候选，不因未获准改用最低赔作首选。
3. **正式授权**。仅 VG4 真实证据通过的分量及其已验证组合可获对应权限。报告生效版本、适用范围和复评点。全量提准结论另须完整覆盖，四场盲测或核心账领先均不能替代。VG1–VG7 及适用审批均有通过凭证后才能宣称整项完成。
4. **交付边界**。源库摘要不变，无新增数据库旁文件、临时脚本或中转数据。历史卡与既有战绩不改写。未获明确授权，不提交、不推送、不改分支。
