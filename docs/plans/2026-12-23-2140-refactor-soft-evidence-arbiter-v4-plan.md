---
title: Soft-Evidence Unified Arbitration v4 - Plan
type: refactor
date: 2026-12-23
topic: soft-evidence-arbiter-v4
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Soft-Evidence Unified Arbitration v4 - Plan

## Goal Capsule

- **Objective:** 让足球预测系统的胜平负首选裁决真正由概率校准与自适应软证据层协同大模型大脑驱动，彻底摆脱靠新增硬阈值代码分支才能翻盘的“半死尺子”惯性，同时严守样本外表现与防退化底线。
- **Means:** 升级至 `primary-1x2-v4`，解耦纯物理特征流与卡片决策流，拆除 5 条细分硬阈值翻盘分支，并以软证据联合层驱动显式反证门（KTD1–KTD6）。
- **Product Authority:** 本文件 `## Product Contract` 为唯一产品需求真相；`## Planning Contract` 与 `## Implementation Units` 在其约束下定义技术实现与验证门禁。
- **Execution Profile:** 单一交付批（6 个按依赖排序的原子单元 `U1`–`U6`），遵循项目主线规范，未经用户明确指示不擅自创建分支或执行 Git 提交。
- **Stop Conditions:** 若 `U6` 中真实赛前时间戳样本的严格因果滚动样本外评估任一指标（首选命中率、Brier 或 log-loss）未严格优于市场先验，或隔离防退化盲测集出现任何首选退化，立即停止切换默认策略并保留 `primary-1x2-v3`，向用户提交完整缺口报告。
- **Who Finishes:** `ce-work`（或人工实现者）完成 `U1`–`U6` 编码与全量门禁验证，由项目所有者审查样本外报告并确认最终发布与 Git 提交。
- **Open Blockers:** 无（所有前期未决问题均已在 `## Planning Contract` 给出明确决策或受控延迟说明）。

---

## Product Contract

### Summary

本次改造将胜平负仲裁升级为软证据联合仲裁（`primary-1x2-v4`），彻底拆除 5 条细分硬阈值翻盘分支。大模型基于 OKF Wiki 因果与三盘时序拥有完整首选自主权，仲裁只守数据防伪、时序合规、三端对质与显式反证门，不再用硬规则否决翻盘。共形预测、贝叶斯/汤普森采样与纳入亚盘退盘连续特征的残差感知层共同产出校准概率与非热门预警，且须在全部真实赛前时间戳历史样本（剔除 118 场无卡收盘基线 `.db`）的滚动样本外评估中严格跑赢市场先验并实现历史盲测零退化后才允许正式切换。

### Problem Frame

系统确立了“反死尺子、反刻舟求剑、以软概率与多树感知驱动自适应演进”的战略定位，但线上运行机制仍停留在过渡态。后台账本已沉淀 267 场残差特征、157 场共形校准与 647 条贝叶斯追踪记录，然而发布门禁长期将残差与战法融合权重锁定为空字典，导致软模型产出无法进入正式裁决。

与此同时，大模型在识别庄家设局爆冷局并提交非热门首选时，必须通过仲裁层 5 条带固定阈值的细分规则分支才能获得有效回执；每当实盘或盲测遇到新的跨盘结构，系统便容易被迫回到“补条件、加分支、调阈值”的循环，既增加维护脆弱性，也削弱了跨联赛少样本泛化能力。

### Key Decisions

- **采用“大模型主裁 + 软层预警”路线，而非“软融合概率直接接管默认锚”** (session-settled: user-directed — chosen over 软融合概率接管默认锚 + 大模型覆写: 既消除硬规则翻盘太上皇，又在当前样本规模下避免软模型直接替代大模型博弈判断带来过拟合风险)。Governs R1, R2, R4, R6。
- **拆除 5 条手写硬阈值翻盘分支，仲裁退居纯防伪与对质审计** (session-settled: user-directed — chosen over 保留单条物理放行或暂缓拆除旧分支: 彻底根除“遇错加 if 规则”的半死尺子惯性，把翻盘依据交还给软证据预警与三端对质)。Governs R1, R2, R3。
- **以严格样本外胜率、Brier 改进与零盲测退化作为 v4 切换前置硬闸门** (session-settled: user-directed — chosen over 仅看盲测不退化或软性验收: 未经全量滚动样本外证实有效前不强切线上策略，守住当前稳定基线)。Governs R7, R8, R9。
- **保留历史 v1–v3 仲裁回执与累计账本 100% 原样可验真**。不重写或迁移旧日期契约卡，确保历次复盘与统计口径连续无损。Governs R10。

### Actors

- A1. **推演大模型（主裁者）** — 读取 EvoOntology 语义数据、OKF Wiki 战法与软证据联合层输出，独立完成三端对质并提交冻结排序。
- A2. **软证据联合层（校准与预警提供方）** — 汇总共形预测（VA/Mondrian）、贝叶斯更新/汤普森采样（BMA）与残差感知层输出，向主裁者与显式反证门提供连续概率视角和非热门价值预警。
- A3. **仲裁审计器（v4 防伪与门禁方）** — 校验身份、开球前时序、去水基准、三端对质结构完整性与显式反证门，签发不可篡改的仲裁回执。
- A4. **项目所有者（验收与发布者）** — 依据真实赛前时间戳样本的滚动样本外评估结果与隔离盲测集复核报告决定是否切换线上版本。

### Requirements

**仲裁权责与去死尺子**

- R1. 在 `primary-1x2-v4` 下，仲裁审计器不得再因未命中任何硬阈值翻盘规则分支而拒签大模型提交的非热门首选，原 5 条细分硬阈值翻盘分支不得参与 v4 决策门禁。
- R2. 仲裁审计器必须继续对每次提交执行严格的数据防伪、开球前时序截止、去水先验合法性、观测来源防造假及三端对质结构完整性校验，任一基础防伪失败仍须返回 `unverified`。
- R3. 当大模型提交非热门首选时，只要其冻结排序通过 R2 校验并完成针对市场热门与次选的明确反证及失效条件陈述，仲裁审计器即签发 `verified` 回执并记录触发该方向的所有软证据与物理观测来源标签。

**软证据联合层与显式反证门**

- R4. 软证据联合层必须打通共形预测（Venn-Abers 校准与 Mondrian 覆盖监控）、贝叶斯更新/汤普森采样战法后验（BMA）以及残差感知层的联合评估，并把多机构亚盘退盘、满水与同档低水等连续盘面特征纳入残差特征表示而非仅停留在硬规则判断中。
- R5. 软证据联合层的发布与准入机制必须解除“权重长期锁死为空”的僵局，使经滚动样本外因果验证达标的软层信号能在生产推理中输出连续校准概率与可读预警诊断。
- R6. 显式反证门必须以软证据联合层预警（共形反转、平局欠覆盖警报、健康战法后验胜出、残差倾向非热门）叠加多机构物理退盘信号作为触发源：当任一非热门方向亮灯而大模型仍将市场最低赔设为首选时，回执必须列出该候选并强制要求大模型写出针对性反证方可封存。

**切换门禁与历史兼容**

- R7. 正式将线上默认策略切换至 `primary-1x2-v4` 前，解耦后的 17 维残差感知层在全量真实赛前时间戳历史样本（剔除 118 场缺因果时钟的无卡收盘 `.db`，保留 130 场真实赛前时间戳样本并补齐 19 行缺完场时钟的有卡行）的严格因果嵌套滚动样本外评估中，必须同时满足首选命中率严格高于市场先验、Brier 分严格低于市场先验且 log-loss 严格低于市场先验（无未来函数泄漏）。
- R8. 正式切换前，在隔离零作弊防退化盲测集（覆盖爆冷局与正路对照局）上验证 v4 链路，必须达到历史盲测样本零退化；若 R7 或 R8 任一未满足，系统必须保持默认策略不变并输出阻塞原因报告。
- R9. 软证据联合层的训练、校准与预警输出必须严格受当前比赛的 `evidence_cutoff_at` 因果截断约束，禁止任何赛后结果或晚于截止时刻的账本记录泄漏进当场判断。
- R10. 历史 `primary-1x2-v1`、`primary-1x2-v2` 与 `primary-1x2-v3` 回执必须持续保持 100% 历史验真兼容，现有生产账本与历史契约卡不得因升级 v4 而失效或被改写。

### Key Flows

```mermaid
flowchart TB
  M[三盘时序与物理观测] --> S[软证据联合层: 共形 + 贝叶斯/汤普森 + 残差感知]
  M --> L[大模型主裁: OKF Wiki + 三端对质]
  S -->|连续校准概率与非热门预警| L
  L -->|提交冻结排序与三端反证| A[v4 仲裁审计器]
  S -->|只读软预警清单| A
  A --> C{基础防伪与三端对质通过?}
  C -->|否| U[返回 unverified 阻断]
  C -->|是| P{首选是否为市场热门且软层有非热门预警?}
  P -->|是| E[签发 verified + 触发显式反证门]
  P -->|否| V[签发 verified 并记录软证据来源标签]
```

- F1. 赛前软证据协同推演与 v4 裁决
  - **Trigger:** 主裁者（A1）完成单场 EvoOntology 语义取数与 OO-EPC 去水基准计算。
  - **Actors:** A1, A2, A3
  - **Steps:** A2 在严格因果截止下运行共形预测、贝叶斯/汤普森采样与残差感知，返回连续校准概率及非热门预警；A1 结合 OKF Wiki 战法完成三端对质并将冻结排序提交给 A3；A3 校验防伪与对质完整性，不以硬阈值否决非热门首选，并在首选留在最低赔且存在非热门预警时激活显式反证门。
  - **Outcome:** 产出带完整软证据溯源的 `verified` 仲裁回执，或因基础防伪/对质缺失返回 `unverified`。
  - **Covered by:** R1, R2, R3, R4, R5, R6, R9

- F2. 样本外门禁验证与 v4 切换发布
  - **Trigger:** 完成软证据联合层特征扩展与 v4 仲裁实现，准备将默认策略由 v3 切换为 v4。
  - **Actors:** A2, A3, A4
  - **Steps:** 在现有全量历史样本上运行严格时序隔离的滚动样本外评估，核验首选命中率与 Brier 分是否双双严胜市场先验；再对隔离防退化盲测集执行零作弊盲测并回归检验历史 v1–v3 回执兼容性；全部通过后由 A4 确认发布切换，任一未达标则保持 v3 默认不变。
  - **Outcome:** 达成“无退化、有统计增益”的受控升级，或输出明确缺口报告停止切换。
  - **Covered by:** R7, R8, R10

### Acceptance Examples

- AE1. 非热门翻盘不再被硬阈值拦死
  - **Covers R1, R2, R3.**
  - **Given:** 某场比赛通过全部数据防伪、开球前时序与三端对质校验，大模型基于盘面退盘与软证据预警将非热门方向排为冻结排序首位，但该场某单项数值恰好落在原 v3 硬阈值之外。
  - **When:** 提交至 v4 仲裁审计器。
  - **Then:** 仲裁返回 `verified`，首选与次选按冻结排序落槌，回执记录对应的软证据与物理来源标签，不再因硬阈值边界拒签。

- AE2. 软层预警驱动显式反证门防滑回低赔舒适区
  - **Covers R4, R6.**
  - **Given:** 软证据联合层（如共形 VA 反转、残差倾向非热门或健康 BMA 战法）对平局或下盘亮起预警，而大模型仍将市场最低赔方向排在首位。
  - **When:** 提交至 v4 仲裁审计器并进入契约卡封存核验。
  - **Then:** 仲裁不强行篡改大模型首选，但必须在回执中暴露该非热门预警候选；若卡片未写出针对该候选的明确反证，封存核验拦截通过。

- AE3. 缺失防伪或三端对质不完整仍严格阻断
  - **Covers R2, R9.**
  - **Given:** 提交存在时间倒挂（`evidence_cutoff_at >= kickoff_at`）、缺失独立非欧指观测来源，或三端对质未给出次选优于第三名的理由与切换条件。
  - **When:** 提交至 v4 仲裁审计器。
  - **Then:** 仲裁直接返回 `unverified` 并给出明确阻断码，绝不因拆除硬阈值翻盘规则而放松基础防伪。

- AE4. 样本外门禁未达标时阻止切换且历史回执不受影响
  - **Covers R7, R8, R10.**
  - **Given:** 候选残差感知层在真实赛前时间戳滚动样本外评估中 Brier 分、log-loss 或首选命中率未能严格优于市场先验，或防退化盲测集出现新增首选退化。
  - **When:** 执行发布前验收门禁。
  - **Then:** 系统阻断默认策略切换至 v4，保留 v3 生产基线；同时全量历史 v1–v3 归档回执验真均返回零错误。

### Success Criteria

- 全量真实赛前时间戳历史样本（当前 130 场 + 补齐完场时钟的 19 场有卡行，彻底剔除 118 场无卡收盘 `.db`）的严格因果嵌套滚动样本外评估中，解耦后的 17 维残差感知层**首选命中率严格高于市场先验**、**Brier 分严格低于市场先验**且 **log-loss 严格低于市场先验**（全程因果隔离、零未来函数泄漏）。
- 隔离零作弊防退化盲测集（覆盖爆冷局与正路对照局）上，v4 链路实现 **100% 历史盲测样本零退化**。
- 现有全量单元测试与历史 `primary-1x2-v1`/`v2`/`v3` 回执回归验真 **100% 通过**，零破坏性变更。
- `primary-1x2-v4` 决策路径中 **0 条**硬编码细分翻盘阈值分支残留，后续遇到新盘面不再需要向仲裁代码堆叠新的 `if` 规则。

### Scope Boundaries

- **不引入新外部数据源或改动爬虫架构**：仅复用现有 `.db` 七表与已入库的多机构欧/亚/大小球特征，不调整 `match-scraper` 抓取协议。
- **不重写 EvoOntology 本体或历史账本**：不触发新的本体演化轮次，不回填或篡改历史已封存的 `cards/*.yaml` 与复盘总表。
- **不在本次改为“软模型自动覆写大模型”**：软证据联合层负责连续校准与非热门预警，最终首选权仍归完成三端对质的大模型主裁（方案 B 暂缓，视后续纯样本外实盘积累再议）。
- **不改动总进球数与体彩让球排版契约**：聚焦 1X2 胜平负仲裁与软证据层解耦，下游推荐表与交接格式保持稳定。

### Dependencies and Assumptions

- 经实盘账本核查，`data/residual_features.jsonl` 的 267 行中，130 行已具备完整真实赛前 `cutoff_time` 与完场 `result_available_at`，19 行有卡记录仅缺 `result_available_at`（可从对应完场核验记录补齐），其余 118 行系无卡 `.db` 收盘基线（依主人拍板彻底剔除，不合成时钟）；`data/conformal_calibration.jsonl`（157 行）与 `data/bayesian_tracker.jsonl`（647 行）具备完整因果时间序列。
- `supodds-mcp` 的热加载机制保持生效，策略切换与回归测试可在不破坏现有工具签名的前提下完成。
- 假设拆除硬阈值翻盘审查后，现有 OKF Wiki 三点接线、三端对质强制校验与升级后的显式反证门足以约束大模型不出现无依据的盲目逆市翻盘；该假设将由 R8 防退化盲测集直接检验。

### Outstanding Questions

**Deferred to Planning**

- 残差特征向量从当前 14 维平滑扩展以纳入多机构亚盘退盘/满水/同档低水等连续特征时，如何设计版本化特征兼容方案以同时兼顾旧特征行与新实时提取，并在 267 场样本下选择最优正则化或模型族（L2/Elastic-Net/XGBoost/MLP 残差）跑赢市场先验？
- 软证据联合层的非热门预警触发标准应如何用连续分位、后验优势或覆盖告警统一表达，避免把旧的硬阈值换个地方重新写死？
- `qualification` 准入评估与发布策略文件如何调整，才能在不放宽反泄漏与样本外正向增益底线的前提下，让达标软层摆脱长期空权重状态？
- `v3` 与 `v4` 并存阶段如何通过显式策略切换开关完成“先验证、达标再切默认”的零风险演进？

### Sources

- 产品战略与反死尺子定位：`STRATEGY.md`
- 领域统一术语表（冻结排序、三端对质、显式反证门、双轮进化）：`CONCEPTS.md`
- 当前仲裁实现（`primary-1x2-v3`、v1/v2 历史兼容及 5 条硬阈值翻盘函数）：`MCP/supodds-mcp/engines/arbiter.py:18-20`, `MCP/supodds-mcp/engines/arbiter.py:111-347`, `MCP/supodds-mcp/engines/arbiter.py:492-500`
- 当前发布门禁与线上空策略状态（`MIN_COVERAGE = 240`、`publication.policy = {}`、`n_wf = 267`）：`MCP/supodds-mcp/engines/qualification.py:22-35`, `data/residual_model_state.json`
- 当前 14 维残差模型与新亚盘退盘特征现状：`MCP/supodds-mcp/engines/residual_model.py:19`, `MCP/supodds-mcp/engines/residual_model.py:358`, `MCP/supodds-mcp/engines/residual_model.py:605`, `MCP/supodds-mcp/engines/feature_extractor.py:27-47`
- 本地账本规模实证：`data/residual_features.jsonl`（267 行）、`data/conformal_calibration.jsonl`（157 行）、`data/bayesian_tracker.jsonl`（647 行）
- 机构演进经验：`docs/solutions/architecture-patterns/wiki-probabilistic-first-over-hardcoded-arbiter.md`, `docs/solutions/workflow-issues/arbiter-unresolved-evidence.md`
- 打包门禁与交接规约：`skills/deep-analysis/scripts/pack_card.py:570-765`, `skills/deep-analysis/references/03-裁决与交接.md:140-223`
- 科学计算栈依赖声明：`MCP/supodds-mcp/pyproject.toml`（已内置 `numpy>=2.0`, `scipy>=1.14`, `scikit-learn>=1.5`）
- 前序相关计划文档：`docs/plans/2026-12-21-1355-refactor-cold-start-order-competition-plan.md`, `docs/plans/2026-12-22-1701-feat-ah-retreat-observability-and-equal-footing-plan.md`

---

## Planning Contract

### Product Contract Preservation

changed: R7（经评审实证核查并由项目所有者拍板选项 A：彻底剔除 118 场缺因果时钟的无卡收盘基线 `.db`，将 R7 与 Success Criteria 收敛为全量真实赛前时间戳有卡样本［130 场 + 补齐完场时钟的 19 场］并明确验收对象为解耦后的 17 维残差感知层；其余 R1–R6、R8–R10、A1–A4、F1–F2、AE1–AE4 均原样保留）。

### Key Technical Decisions

- KTD1. **解耦“真实赛前时间戳 `.db` 特征流”与“LLM 卡片决策流”** (session-settled: user-approved — chosen over 继续用新版 LLM 卡片验签门禁锁死残差训练: 当前 `data/residual_features.jsonl` 中除 118 行无卡收盘基线外，其余 ~149 场真实赛前时间戳有卡样本因缺少 `v3` LLM 回执被 `_reason()` 拒收，导致残差模型锁死在 `n_train=3` 的假冷启动；解耦后残差训练与滚动样本外评估直接消费全部真实赛前时间戳样本的纯物理特征与赛果，而 BMA 战法后验与实盘卡片对账仍严格仅认 `verified` 卡片；共形 VA/Mondrian 与 BMA 通过 `U3` 因果单测与 `U6` 隔离盲测联合验证)。Governs R4, R5, R7, R9。
- KTD2. **版本化扩展 17 维特征向量（`FEATURE_NAMES_17` / `vector_17`）并保留 `vector_14` 与 `raw_tri_market_features` 零破坏兼容** (session-settled: user-approved — chosen over 直接原地改写 `vector_14`: 将 `ah_retreated_books_ratio`、`ah_full_water_books_ratio`、`ah_same_line_low_water_ratio` 仅在特征向量化函数内按 `count / n_ah_books` 派生为第 15–17 维，绝不向 `raw_tri_market_features` 新增键，使历史 `v1`–`v3` 冻结回执的 `source_error()` 与 `vector_14` 校验 100% 保持绿灯)。Governs R4, R10。
- KTD3. **在现有 `numpy / scipy / scikit-learn` 栈内执行严格因果嵌套的多族先验偏移残差选优（纯 JSON 序列化 + 纯标准库推理）** (session-settled: user-approved — chosen over 引入 `xgboost` / `torch` 新依赖或直接使用不支持先验偏移与 JSON 序列化的 `HistGradientBoostingClassifier`/`MLPClassifier`: 在严格 expanding + 3h embargo 内折上嵌套执行多族候选选优——对比 L2/Elastic-Net 市场偏移多元逻辑回归、基于 `DecisionTreeRegressor` 逐类负梯度构建的扁平 JSON 浅层残差树、以及 `scipy.optimize.minimize` 拟合的单隐层 L2 偏移 MLP 矩阵；候选选择仅看先前已结算验证折，R7 仅对单条嵌套因果 OOS 预测流检验 `oos_primary_hit_rate > market_fav_hit_rate`、`brier_delta < 0` 与 `logloss_delta < 0`)。Governs R4, R5, R7, R9。
- KTD4. **新建 `primary-1x2-v4` 策略，禁用软覆写并隔离历史 `v1`–`v3` 验真** (session-settled: user-directed — chosen over 原地删除旧代码破坏历史回执或允许 `arbiter_fused` 覆写大模型首选: 将 `arbiter._physical_flip()` 的 5 条旧分支明确锁定到 `strategy == 'primary-1x2-v3'`，`LEGACY_STRATEGIES` 扩充至 `{'primary-1x2-v1', 'primary-1x2-v2', 'primary-1x2-v3'}` 专司历史回执验真（保持单数 `LEGACY_STRATEGY = 'primary-1x2-v1'` 用于 v1 schema 校验）；`v4` 路径跳过 5 条硬阈值翻盘函数且在 `_choose` 中禁用 `arbiter_fused` 自动覆写，始终以大模型 `order[0]` 落槌并固定 `primary_source='physical_evidence'`，`arbiter_fused` 枚举仅保留给 `v1`–`v3` 历史验真，`_verify_receipt` 对 `v4` 豁免 `_physical_flip()` 核查并严格做 `_check` 与确定性 `_decide` 重放)。Governs R1, R2, R3, R10。
- KTD5. **软证据联合预警驱动 `alt_flip_qualified`（显式反证门），与预注册 `policy.weights` 彻底解耦** (session-settled: user-directed — chosen over 复用 `policy.weights` 破坏预注册赛程或继续用 5 条硬阈值: 在 `residual_model_state.json`（状态版本升至 `4`，兼容版本 `3` 读取）新增独立只读 `advisory_residual` 资格块，不触碰 `qualification.py` 的预注册 `policy.weights`；`v4` 推理时无条件构建并冻结 `receipt['candidates']['soft_advisory']`——跨策略版本汇总因果 `score_source=='market'` 的共形 VA/Mondrian、走 `select_playbooks(mode='advisory_lookup')` 的健康 BMA 战法、`advisory_residual` 残差首选及极简多机构物理退盘事实［`ret>=2` 伴欧指走弱］——在 `order[0] == market_top1` 时聚合写入 `alt_flip_qualified`，直接复用 `pack_card.py` 既有的标签无关 Check 5 显式反证门)。Governs R1, R5, R6。
- KTD6. **双版本受控并存、受控盲测通道与硬闸门达标后单点切换默认策略** (session-settled: user-approved — chosen over 编码中途直接切换默认 `STRATEGY` 或提前改写线上规约: `U1`–`U5` 保持默认 `STRATEGY = 'primary-1x2-v3'` 且不改 `03-裁决与交接.md`；在 `arbiter.py` 提供只读环境变量 `SPORTS_MATH_ARBITER_STRATEGY`（仿照 `SPORTS_MATH_RESIDUAL_STATE`）供 `U6` 隔离盲测经真实 MCP 路由至 `v4` 并注入按盲测日严格截止于 `cutoff - 3h` 的时点冻结残差状态，仅当 R7 与 R8 双双过线后，才在 `U6` 最后一步落盘正式 `data/residual_model_state.json`、切换默认 `STRATEGY = 'primary-1x2-v4'` 并同步更新 `03-裁决与交接.md`)。Governs R7, R8, R9, R10。
- KTD7. **拒绝合成时钟：彻底剔除 118 场无卡收盘基线 `.db`，纯物理残差覆盖门槛同步对齐真实赛前样本规模** (session-settled: user-directed — chosen over 对 118 场无卡 `.db` 按 `kickoff_at - 4h` 确定性重提取并加代理完场时钟: 宁缺毋滥，彻底杜绝收盘线与赛前盘分布混杂或任何合成时间戳；纯物理流严格要求真实 `cutoff_time < kickoff_at <= result_available_at`，对 19 行已有真实 `cutoff_time` 的有卡记录从对应完场核验日志补齐真实 `result_available_at`，并将纯物理 `advisory_residual` 最小样本覆盖门槛由 `MIN_COVERAGE = 240` 独立调整为匹配真实赛前样本的门槛［`MIN_ADVISORY_COVERAGE = 120`、`MIN_ADVISORY_OOS = 40`，保持预注册 `policy.weights` 原 `MIN_COVERAGE = 240` 不变］)。Governs R5, R7, R9。

### High-Level Technical Design

#### 双流解耦与软证据联合层数据流

```mermaid
flowchart TB
  DB[真实赛前时间戳有卡 .db 约 130-149 场] --> FE[feature_extractor: vector_14 兼容 + vector_17 派生比率]
  FE --> PM[纯物理因果流: 剔除 118 场无卡收盘基线, cutoff < kickoff <= result_available]
  PM --> RM[residual_model: expanding + 3h embargo 嵌套多族选优]
  PM --> CF[conformal: 跨版本 market 因果校准 VA + Mondrian]

  CARDS[实盘 verified cards/*.yaml] --> CL[LLM 卡片流: 严禁混入未验签旧卡]
  CL --> BMA[bayesian: 12 桶战法后验 advisory_lookup + Thompson/UCB + 漂移检测]

  RM --> SE[软证据联合快照: 冻结于 receipt.candidates.soft_advisory]
  CF --> SE
  BMA --> SE
  SE --> STATE[residual_model_state.json v4: 只读 advisory_residual 块, 不改 policy.weights]
```

#### `primary-1x2-v4` 裁决、显式反证门与切换闸门

```mermaid
flowchart TB
  IN[11 项标准输入 + 冻结排序 order] --> CHK[_check: 防伪 / 时钟 / 去水 / 三端对质]
  CHK -->|任一失败| UNV[返回 unverified + 阻断码]
  CHK -->|通过| SNAP[加载因果软证据快照: residual + VA/Mondrian + BMA]
  SNAP --> BR{order首位 == market_top1?}
  BR -->|否: 大模型翻盘| VER1[签发 verified: 跳过 5 条硬 if, 记软证据/物理标签]
  BR -->|是: 选市场热门| WARN{软证据预警或物理退盘存在非热门?}
  WARN -->|是| VER2[签发 verified + 填充 alt_flip_qualified 触发 Gate 6b 显式反证门]
  WARN -->|否| VER3[签发 verified + INDEPENDENT_SUPPORT]

  U6G{U6 切换闸门: 真实赛前滚动命中率&Brier&LogLoss三胜先验 AND 盲测零退化?}
  U6G -->|是| CUT[切换 STRATEGY = primary-1x2-v4]
  U6G -->|否| HOLD[保持 primary-1x2-v3 并输出缺口诊断]
```

### System-Wide Impact

- **账本与状态文件**：`data/residual_features.jsonl` 保持追加/只增不删语义，保留 `vector_14` 并在新版本同步写入 `vector_17`；`data/residual_model_state.json` 升级至状态版本 `4`（`qualification._snapshot` 兼容 `(3, 4)`，迁移路径检查整个 `LEGACY_STRATEGIES`），以独立只读 `advisory_residual` 块承载纯物理残差资格，不改动预注册 `policy.weights`。
- **下游交接与打包器**：`skills/deep-analysis/scripts/pack_card.py` 仅调整 Gate 6b Check 1（对 `primary-1x2-v4` 已验签平局卡放行，不再检查旧 `v3` 硬标签白名单）；Gate 6b Check 5（`_check_alt_flip_counterproof`）本就标签无关，直接承接 `v4` 软证据预警码无需改动生产逻辑。`skills/deep-analysis/references/03-裁决与交接.md` 仅在 `U6` 过线切换默认策略时同步更新。
- **既有契约零破坏**：`supodds-mcp` 对外暴露的 `arbitrate_primary_1x2` 11 项入参签名与 `server.py` 热加载机制均保持不变；`skills/recommendation/` 交付表、总进球数与体彩让球排版不受影响。
- **工具与测试契约**：严禁在实现与验证过程中编写临时脚本或调用 `python -c`；全量测试统一通过 `py -3.13 -m pytest MCP/supodds-mcp/tests -q` 与 `py -3.13 -m pytest tests -q` 执行。

### Risks and Dependencies

- **风险 1（约 130–149 场真实赛前样本下非线性模型过拟合）**：在 `n≈130–149`、维度 `d=17` 的小样本场景下，树模型或 MLP 容易在内折过拟合导致样本外 Brier 劣化。*缓解*：U2 强制在 expanding + 3h embargo 严格嵌套样本外内折上以 L2 市场偏移逻辑回归为强基线，所有非线性候选须启用强正则化与概率收缩（damping），且仅以严格样本外 log-loss + Brier + 首选命中率共同达标者胜出；若线性偏移逻辑回归本身已最优则自然胜出，绝不硬上过拟合模型。
- **风险 2（拆硬门禁后大模型出现无依据乱猜冷门）**：移除 5 条硬 `if` 后，若大模型脱离盘面依据强行翻冷门可能导致正路局退化。*缓解*：保留全部 R2 三端对质与非欧指独立来源校验，保留 `DRIFT_ALERT` 禁主树门禁，并在 U6 的隔离盲测集中同时纳入正路对照局（如 `3023559`、`3023565`、`2981565`）与爆冷局验证零退化。
- **风险 3（历史 `v1`–`v3` 回执验真回归）**：修改 `arbiter.py` 或 `qualification.py` 可能意外破坏既有 262 + 127 个单测或已封存卡片的 `verify_receipt`。*缓解*：严格隔离 `LEGACY_STRATEGIES` 历史验证分支，所有改动均须先跑通既有测试套件不降级。
- **风险 4（真实赛前滚动样本外门禁未过线导致无法切换 `v4`）**：剔除 118 场收盘基线后，有效样本外场次约 50–69 场，统计检验力更紧；若纯市场特征无法同时满足首选命中率、Brier 与 log-loss 严格三胜市场先验，按 KTD6 与 Stop Conditions 必须诚实阻断切换、保留 `v3` 并输出特征贡献与消融诊断报告，绝不放水或捏造指标。

### Sequencing

按严格依赖线性推进：`U1`（特征 17 维派生扩展与无损回填）→ `U2`（纯物理流解耦 + 嵌套因果多族先验偏移残差选优 + 只读 `advisory_residual` 资格块）→ `U3`（跨版本 market 共形/BMA 软证据联合预警并冻结进 `candidates`）→ `U4`（`primary-1x2-v4` 策略、禁用软覆写、环境变量路由与 `v1`–`v3` 历史隔离）→ `U5`（`pack_card.py` Gate 6b 兼容适配）→ `U6`（因果滚动样本外门禁 + 时点冻结隔离盲测零退化验收 + 达标后切换默认策略与更新 `03-裁决与交接.md`）。

---

## Implementation Units

### U1. Feature Vector v17 Expansion and Deterministic .db Backfill

- **Goal:** 在零破坏 `vector_14` 兼容的前提下，扩展 `FEATURE_NAMES_17` / `vector_17` 纳入多机构亚盘退盘、满水与同档低水归一化比率特征，并支持从本地只读 `.db` 确定性无损提取全部 267 场 17 维特征。
- **Requirements:** Advances R4, R9, R10; implements KTD2.
- **Dependencies:** None.
- **Files:**
  - `MCP/supodds-mcp/engines/feature_extractor.py`
  - `MCP/supodds-mcp/engines/walkforward.py`
  - `MCP/supodds-mcp/tests/test_feature_extractor.py`（单元测试缝隙：校验 14/17 维同构、缺测 `None` 保持与只读 `.db` 一致性；不覆盖跨场滚动训练）
- **Approach:**
  1. 在 `feature_extractor.py` 新增 `FEATURE_NAMES_17 = FEATURE_NAMES_14 + ("ah_retreated_books_ratio", "ah_full_water_books_ratio", "ah_same_line_low_water_ratio")`，仅在 `extract_feature_dict` 与 `vectorize_market_features` 内按 `count / n_ah_books` 派生（`n_ah_books <= 0` 或字段缺失时返回 `None`），**绝不向 `raw_tri_market_features` 新增键**，保持原 `FEATURE_NAMES_14`、`vector_14` 与既有 `v3` 归档回执 `source_error()` 100% 字节兼容（per KTD2）。
  2. 扩展 `vectorize_market_features` 与 `extract_features_from_db` 支持 `dim=17` 并输出 `vector_17`，保证离线 `.db` 提取与在线 `market_features` 向量化严格数学同构。
  3. 在 `walkforward.py` 的只读样本发现路径同步携带 `vector_17` 与 `source_db` 因果时间戳，确保历史样本可确定性重算 17 维向量且严格遵守 `cutoff_time < kickoff_at`。
- **Execution note:** Implement feature ratio math and offline/online isomorphism test-first before touching downstream training.
- **Patterns to follow:** Mirror `FEATURE_NAMES_8` → `FEATURE_NAMES_10` → `FEATURE_NAMES_14` progression and `_is_strict_finite_number` handling in `MCP/supodds-mcp/engines/feature_extractor.py`.
- **Test scenarios:**
  - 正常路径：当 7 家亚盘机构中 4 家退盘、2 家满水、4 家同档低水时，`vector_17` 前 14 维与 `vector_14` 完全一致，后 3 维精确为 `4/7`、`2/7`、`4/7`。
  - 边界路径：旧 `market_features` 缺少 3 个新计数键或 `n_ah_books == 0` 时，后 3 维返回 `None` 而非 `0.0`，不抛异常。
  - 同构路径：对真实只读测试 `.db` 调用 `extract_features_from_db` 与在线 `vectorize_market_features(raw_tri_market_features, 17, market_probs)` 差值 `< 1e-12`。
  - 兼容路径：请求 `dim=14` 时行为与既有 14 维测试 100% 一致，且已归档 `v3` 卡片经 `qualification.source_error()` 校验保持 `None`（不报 `FEATURE_MISMATCH`）。
- **Verification:** `test_feature_extractor.py` 全绿；既有 `MCP/supodds-mcp/tests` 中涉及 `vector_14` 的全部测试零失败。

### U2. Decoupled Pure-Market Residual Model and Non-Linear Challenger Selection

- **Goal:** 解耦纯物理 `.db` 特征流与 LLM 卡片流，解除 `residual_model` 因缺少旧版 LLM 回执导致的假冷启动，并在 267 场严格因果 expanding + 3h embargo 滚动评估上实现线性偏移逻辑回归与轻量树/MLP 残差候选的同口径自动选优与发布状态生成。
- **Requirements:** Advances R4, R5, R7, R9; implements KTD1, KTD3.
- **Dependencies:** U1.
- **Files:**
  - `MCP/supodds-mcp/engines/residual_model.py`
  - `MCP/supodds-mcp/engines/qualification.py`
  - `MCP/supodds-mcp/engines/arbiter.py`（仅扩展 `score_candidates` 接受 `active_dim in (14, 17)`、按 `model_family` 调度并接收显式 `strategy`）
  - `MCP/supodds-mcp/engines/sync.py`
  - `MCP/supodds-mcp/tests/test_residual_model.py`（单元测试缝隙：校验 17 维拟合、纯 JSON 序列化/标准库推理、多族对称性与嵌套因果选优）
  - `MCP/supodds-mcp/tests/test_qualification.py`（集成测试缝隙：校验双流解耦、只读 `advisory_residual` 发布块与状态版本 `(3, 4)` 迁移兼容）
- **Approach:**
  1. 在 `residual_model.py` 支持 17 维输入与状态版本 `4`（兼容 `version=2/3` 读取），在 `(FAV, DRAW, DOG)` 对称坐标下保持主客互换不变性，并以纯 JSON 可导出、纯标准库在线推理实现多族精确先验偏移候选（per KTD3）：L2/Elastic-Net 市场偏移多元逻辑回归、基于 `sklearn.tree.DecisionTreeRegressor` 逐类负梯度（`y_onehot - p_curr`）构建并导出为扁平 JSON 节点数组的浅层残差树、以及 `scipy.optimize.minimize` 拟合的单隐层 L2 偏移 MLP（`log_prior + W2 @ tanh(W1 @ x + b1)`，导出为浮点矩阵）。`predict_residual_1x2` 与 `arbiter.score_candidates` 按 `model_family` 分发推理且接受 `active_dim in (14, 17)`。
  2. 在 expanding + 3h embargo 滚动内折中**严格嵌套模型族与超参选择**（遵循现有 `_select_penalty` 仅在先前已结算验证折上评分的模式），生成单条无事后挑优泄漏的严格因果 OOS 预测流（per KTD3）。
  3. 在 `qualification.py` 分离两条因果流并保持现有预注册 `policy.weights`（`MIN_COVERAGE = 240`）与 `valid_grant()` 完整不变（per KTD1, KTD5, KTD7）：纯物理市场流**彻底剔除缺 `cutoff_time` 的 118 场无卡收盘基线 `.db`**，严格校验 `cutoff_time < kickoff_at <= result_available_at`（对 19 行已有真实 `cutoff_time` 的有卡记录允许从对应完场核验日志补齐真实 `result_available_at`，绝不合成时钟），不要求 `v3` LLM 回执；LLM 卡片流保持原 `_prepare` 口径专司 BMA 战法后验与实盘对账。当单条嵌套因果 OOS 预测流在真实赛前样本上同时满足 `n_real_clocked >= MIN_ADVISORY_COVERAGE (120)`、`n_oos >= MIN_ADVISORY_OOS (40)`、`oos_primary_hit_rate > market_fav_hit_rate`、`brier_delta < 0`、`logloss_delta < 0` 且 `causal_ok == True` 时，在 `residual_model_state.json` 写入独立只读 `advisory_residual` 资格块（`eligible: true`）；否则诚实标为 `eligible: false`。
  4. 升级 `qualification._snapshot` 接受状态版本 `(3, 4)`，并使 `qualification._publication_candidate` 与 `walkforward.run_walkforward_backtest` 在状态迁移时遍历整个 `arbiter.LEGACY_STRATEGIES`（保持单数 `LEGACY_STRATEGY = 'primary-1x2-v1'` 不动），避免 `v3→v4` 或状态 v4 升版时触发 `ValueError`；同步检查 `sync.py` 不破坏 `sync_day_ledgers` 返回结构。
- **Execution note:** Enforce strict causal embargo checks (no row with `result_available_at > cutoff - 3h` may enter any inner or outer training fold) via dedicated leakage tests first.
- **Patterns to follow:** Mirror `_validated_folds`, `_to_canonical_probs` / `_from_canonical_probs` symmetry, and `_publish` atomic staging in `MCP/supodds-mcp/engines/residual_model.py` and `qualification.py`.
- **Test scenarios:**
  - 正常路径：输入 `>= 120` 条仅含 `.db` 物理特征与赛果的因果样本（无 `v3` LLM 回执），纯物理流成功脱离 `cold_start`，输出非空 `oos_predictions` 与多族候选对比诊断。
  - 对称性路径：将测试集全部样本的 `H`/`A` 概率与结果互换，预测概率与选优结果精确对称互换（`< 1e-9`）。
  - 防泄漏路径：将某场赛果时间设为晚于后一场截止时间减 3 小时，断言该场严格被排除在后一场的内/外折训练集之外（`causal_ok == True`）。
  - 负向门禁路径：构造纯噪音或 `logloss_delta >= 0` 的合成数据，断言 `advisory_residual.eligible == False` 且 `policy.weights` 保持 `{}`。
  - 纯标准库与序列化路径：校验浅层残差树与单隐层偏移 MLP 的导出状态可经 `json.dumps` + `arbiter.digest` 确定性哈希，且不依赖 `sklearn`/`scipy` 即可由 `predict_residual_1x2` 精确推理。
  - 隔离与迁移路径：断言纯物理行不混入 BMA 战法历史；从既有 `version=3`、`strategy_version='primary-1x2-v3'` 状态迁移至 `version=4`/`v4` 不抛 `ValueError`。
- **Verification:** `test_residual_model.py` 与 `test_qualification.py` 全绿；`sync.py` 相关测试零回归。

### U3. Soft-Evidence Unified Advisory and Explicit Counterproof Trigger Engine

- **Goal:** 构建统一的因果软证据快照组装器，汇总残差感知层、共形预测（VA 反转 + Mondrian 平局欠覆盖警报）、贝叶斯/汤普森采样健康战法后验及极简多机构物理退盘观测，产出连续软概率视角与 `alt_flip_qualified` 预警清单。
- **Requirements:** Advances R4, R5, R6, R9; implements KTD5.
- **Dependencies:** U2.
- **Files:**
  - `MCP/supodds-mcp/engines/arbiter.py`
  - `MCP/supodds-mcp/engines/conformal.py`（仅补充跨策略版本汇总因果 `score_source=='market'` 行的软预警查询口径，保留 `score_source=='residual'` 严格版本隔离）
  - `MCP/supodds-mcp/tests/test_arbiter.py`（单元+集成测试缝隙：校验四个软证据源在因果截断、跨版本切换 Day 1 及回执确定性重放下的表现）
- **Approach:**
  1. 在 `conformal.py` 为策略无关的 `pinnacle_177` 市场流（`score_source=='market'`）提供跨策略版本汇总的因果校准查询，避免切换 `v4` 首日因版本分桶重置 `n_cal=1` 导致 VA/Mondrian 失活；对依赖模型版本的 `score_source=='residual'` 保持严格版本隔离。
  2. 在 `arbiter.py` 封装纯函数式软证据聚合层，按 `evidence_cutoff_at` 因果读取四路信号：只读 `advisory_residual` 首选偏离市场热门（`SOFT_RESIDUAL_EDGE`）、跨版本 market 共形 VA 反转（`CONFORMAL_VA_REVERSAL`）、Mondrian 平局欠覆盖警报（`MONDRIAN_DRAW_ALERT`）、通过 `BayesianTrackerEngine.select_playbooks(mode='advisory_lookup')` 获取的健康且击败市场热门的 BMA 战法（`BMA_HEALTHY_PLAYBOOK`），外加极简多机构物理退盘观测（`AH_RETREAT_OBSERVED`，严格复用已有 `ret>=2` 伴欧指走弱事实，不引入任何新细分魔数）。
  3. 在 `arbitrate_primary_1x2` 中**无条件**构建该软证据快照（含 `order[0] == market_top1` 时）并冻结写入 `receipt['candidates']['soft_advisory']`，保证 `_verify_receipt` 的 `_decide` 重放完全离线确定性且不重读磁盘账本；任一子引擎冷启动或缺失时返回 `available: false` 安全降级。
  4. 输出去重、按 `evidence.order` 排序且剔除已证伪（`falsified=True`）方向的预警列表，作为 `v4` 显式反证门的唯一 `alt_flip_qualified` 来源（per KTD5）。
- **Patterns to follow:** Mirror `_calibrated_draw_snapshot`, `_calibrated_underdog_snapshot`, and `score_candidates` causal cutoff plumbing in `MCP/supodds-mcp/engines/arbiter.py`.
- **Test scenarios:**
  - Covers AE2. 正常预警路径：残差层首选指向 `A` 或共形 VA 反转指向 `D` 而大模型仍提交 `order=['H','D','A']`（市场热门 `H`）时，`alt_flip_qualified` 准确列出对应非热门方向与软证据标签。
  - 多源叠加路径：当残差、VA 与物理退盘同时指向同一非热门方向时，预警清晰归并，不重复刷屏且保持确定性排序。
  - 证伪过滤路径：若某非热门方向已被大模型基于合法 `counter_ref` 证伪（`falsified=True`），不进入 `alt_flip_qualified`。
  - 因果与冷启动路径：所有账本晚于 `evidence_cutoff_at` 时，软引擎安全退化为 `available=False`，仅保留当前盘面已观测物理退盘信号，不崩不泄未来数据。
- **Verification:** 新增软证据聚合与预警单测全部通过，既有 `conformal`/`bayesian` 测试零回归。

### U4. Primary-1x2-v4 Arbiter Strategy (Decommission 5 Hard Threshold Flips, Preserve v1-v3 History)

- **Goal:** 实现 `primary-1x2-v4` 裁决路径，彻底移除 5 条细分硬阈值翻盘拦截分支，同时保留 100% 历史 `v1`/`v2`/`v3` 验真兼容；本单元结束时默认 `STRATEGY` 仍保持 `primary-1x2-v3`，待 `U6` 硬门禁全部通过后再切换。
- **Requirements:** Advances R1, R2, R3, R6, R10; implements KTD4, KTD5, KTD6.
- **Dependencies:** U3.
- **Files:**
  - `MCP/supodds-mcp/engines/arbiter.py`
  - `MCP/supodds-mcp/engines/qualification.py`
  - `MCP/supodds-mcp/tests/test_arbiter.py`（单元测试缝隙：校验 v4 放行非热门翻盘、保留 R2 防伪、触发软预警及 v1–v3 历史回执验真）
  - `MCP/supodds-mcp/tests/test_qualification.py`（回归测试缝隙：校验 v3 与 v4 策略版本验签互不干扰）
- **Approach:**
  1. 在 `arbiter.py` 定义 `STRATEGY_V4 = 'primary-1x2-v4'`，将 `_physical_flip()` 内部 5 条旧分支条件从 `strategy == STRATEGY` 精确锁定为 `strategy == 'primary-1x2-v3'`，保持 `LEGACY_STRATEGY = 'primary-1x2-v1'` 不动并将 `'primary-1x2-v3'` 纳入历史验真支持集合（切换默认后归入 `LEGACY_STRATEGIES`），确保 `_verify_receipt(..., historical=True)` 对 `v1`、`v2`、`v3` 全部按原策略精确验真（per KTD4）。
  2. 在 `_choose` 与 `_decide` 中为 `primary-1x2-v4` 建立干净分支：彻底禁用 `arbiter_fused` 自动覆写与 5 条细分硬阈值翻盘函数；只要输入通过完整 `_check`（防伪、开球前时钟、去水先验、三端对质及次选 `over`/`why_over`/`swap_if`），无论 `order[0]` 是否等于 `market_top1` 均始终以大模型 `order[0]` 落槌 `recommended_primary`（`primary_source='physical_evidence'`，活跃残差输出仅作 `fused_probs` 诊断与 `SOFT_RESIDUAL_EDGE` 预警），并在 `flip_reason_codes` 记录实测软证据标签（无软标签时记录 `LLM_THREE_WAY_JUDGMENT`）。
  3. 在 `_verify_receipt()` 中对 `version == STRATEGY_V4` 豁免 `_physical_flip()` 权限核查（依赖 `_check`、`receipt['candidates']['soft_advisory']` 冻结快照及精确 `_decide` 确定性重放），同时 `arbiter_fused` 验真分支继续保留给 `v1`–`v3` 历史回执。
  4. 本单元保持模块默认常量 `STRATEGY = 'primary-1x2-v3'`，新增只读环境变量 `SPORTS_MATH_ARBITER_STRATEGY`（仿照既有 `SPORTS_MATH_RESIDUAL_STATE`，仅接受合法策略名且被 `arbitrate_primary_1x2` 与 `verify_receipt` 同步读取），供 `U6` 隔离盲测在不修改 MCP 11 项入参签名与默认 `STRATEGY` 的前提下走真实 MCP 路由至 `v4`（per KTD6）。
- **Execution note:** Keep all existing `v1`/`v2`/`v3` tests passing verbatim before and after adding `v4` branch.
- **Patterns to follow:** Mirror `LEGACY_STRATEGY` / `LEGACY_STRATEGIES` version dispatch in `_check`, `_decide`, and `_verify_receipt` (`MCP/supodds-mcp/engines/arbiter.py`).
- **Test scenarios:**
  - Covers AE1. `v4` 放行路径：某场通过 R2 防伪与三端对质，大模型将非热门排在 `order[0]` 且数值故意不满足原 `v3` 5 条硬阈值中任何一条；在 `v3` 下返回 `unverified`，在 `v4` 下返回 `verified` 并准确落槌 `order[:2]` 且携带软证据或 `LLM_THREE_WAY_JUDGMENT` 标签。
  - Covers AE3. `v4` 防伪守门路径：在 `v4` 下分别构造时间倒挂、缺非欧指来源、缺 `invalidate_if`、次选 `swap_if` 与 `invalidate_if` 重复、将 `falsified=True` 排进前二，全部必须返回 `unverified`。
  - Covers AE2. `v4` 显式反证门透出路径：在 `v4` 下大模型提交 `order[0] == market_top1` 且软证据层对非热门亮灯，回执 `status == 'verified'` 且 `alt_flip_qualified` 包含对应软证据候选。
  - Covers AE4. 历史回执兼容路径：分别构造 `v1`、`v2`、`v3` 已签名生产回执，在 `historical=True` 下全部通过 `_verify_receipt`（返回 `[]`），且篡改任一字段立即报 `ARBITER_DIGEST_MISMATCH` 或 `ARBITER_RESULT_MISMATCH`。
- **Verification:** `MCP/supodds-mcp/tests/test_arbiter.py` 与 `test_qualification.py` 100% 通过。

### U5. Packager Gate 6b Alignment for v4

- **Goal:** 升级 `pack_card.py` Gate 6b Check 1 对 `primary-1x2-v4` 平局验签卡的兼容放行，并端到端测试既有标签无关的 Check 5 显式反证门对 5 类新软证据预警标签的拦截与放行（不提前改写线上 `03-裁决与交接.md`）。
- **Requirements:** Advances R1, R6, R10; implements KTD5, KTD6.
- **Dependencies:** U4.
- **Files:**
  - `skills/deep-analysis/scripts/pack_card.py`
  - `tests/test_pack_card.py`（集成测试缝隙：校验打包器对 `v4` 卡片的验签、Gate 6b Check 1 兼容与既有 Check 5 软证据显式反证门拦截/放行）
- **Approach:**
  1. 更新 `pack_card.py` 的 Gate 6b Check 1：凡经 `primary-1x2-v4` 正式验签（`status == 'verified'`）的平局首选卡直接放行，不再检查旧 `v3` 硬标签白名单；对历史 `v1`–`v3` 卡片与无仲裁凭证卡片保持原有校验兼容。
  2. 保持 `pack_card.py` 既有的标签无关 Gate 6b Check 5（`_check_alt_flip_counterproof`）生产代码不变（不添加冗余标签白名单），在 `tests/test_pack_card.py` 针对 `SOFT_RESIDUAL_EDGE`、`CONFORMAL_VA_REVERSAL`、`MONDRIAN_DRAW_ALERT`、`BMA_HEALTHY_PLAYBOOK`、`AH_RETREAT_OBSERVED` 补齐拦截（`MISSING_ALT_FLIP_COUNTERPROOF`）与写清反证后放行的完整覆盖。
- **Patterns to follow:** Mirror `_check_alt_flip_counterproof` and `_normalize_alt_flip_qualified` in `skills/deep-analysis/scripts/pack_card.py:539-605`.
- **Test scenarios:**
  - Covers AE1. `v4` 平局首选打包路径：`v4` 验签卡以 `LLM_THREE_WAY_JUDGMENT` / `SOFT_RESIDUAL_EDGE` 选平局且引用 `draw-compression-lock` 时，Gate 6b Check 1 直接放行不误报 `PLAYBOOK_PRECONDITION_VIOLATION`。
  - Covers AE2. 软预警拦截与放行路径：`v4` 回执选 `market_top1` 且 `alt_flip_qualified` 含 `SOFT_RESIDUAL_EDGE`（或 `CONFORMAL_VA_REVERSAL`）时，缺反证报 `MISSING_ALT_FLIP_COUNTERPROOF`，写出明确点名反证后退出码 `0`。
  - 漂移防线路径：`DRIFT_ALERT` 战法仍被 Gate 6b Check 3 严禁担任 `role='primary'` 或覆盖 `HEALTHY` 战法。
  - 历史兼容路径：既有 `v1`/`v2`/`v3` 测试卡片在 `tests/test_pack_card.py` 中全部维持原断言通过。
- **Verification:** `tests/test_pack_card.py` 及全量 `tests/` 100% 通过。

### U6. Real-Clock Causal Walk-Forward Gate, Zero-Cheating Blind Verification and Controlled Default Cutover

- **Goal:** 在全部真实赛前时间戳历史样本（剔除 118 场无卡收盘基线 `.db`，保留 130 场真实赛前时间戳 + 补齐完场时钟的 19 场有卡行）上执行严格因果嵌套滚动样本外验收与时点冻结隔离零作弊防退化盲测复核；仅当 R7 与 R8 全部硬指标过线时，将线上默认策略切换为 `primary-1x2-v4` 并更新 `03-裁决与交接.md`；否则保持 `v3` 默认并交付诊断报告。
- **Requirements:** Advances R7, R8, R9, R10; implements KTD6, KTD7.
- **Dependencies:** U1, U2, U3, U4, U5.
- **Files:**
  - `MCP/supodds-mcp/engines/walkforward.py`
  - `MCP/supodds-mcp/engines/arbiter.py`（仅当 R7+R8 全部达标时将 `STRATEGY` 默认值切换为 `'primary-1x2-v4'`，并将 `'primary-1x2-v3'` 归入 `LEGACY_STRATEGIES`）
  - `skills/deep-analysis/references/03-裁决与交接.md`（仅当 R7+R8 全部达标并切换默认 `STRATEGY` 后同步更新 `3.2.1` 裁决说明，移除旧 5 条硬阈值描述并写明软证据联合层与显式反证门）
  - `data/residual_features.jsonl` & `data/residual_model_state.json`（R7 过线后先输出暂存路径供 R8 盲测注入；仅在 R7+R8 全部通过后由官方 `walkforward.py --bootstrap-state` 原子落盘正式路径，严禁手工编造）
  - `tests/` & `MCP/supodds-mcp/tests/`（全量回归护航）
- **Approach:**
  1. 在 `walkforward.py` 严格执行 KTD7 真实赛前时间戳口径（剔除 118 场缺 `cutoff_time` 的无卡收盘基线 `.db`，保留 130 场真实赛前时间戳样本并从完场核验记录补齐 19 行有卡样本的真实 `result_available_at`），运行严格因果嵌套滚动样本外评估（expanding + 3h embargo），对比 17 维嵌套选优预测流与 `pinnacle_177` 市场先验，核查三项硬指标：`oos_primary_hit_rate > market_fav_hit_rate`、`brier_delta < 0` 与 `logloss_delta < 0`（per R7, KTD3, KTD7）。
  2. 若 R7 未过线，按 Stop Conditions 立即停止默认切换，保留 `STRATEGY = 'primary-1x2-v3'` 与原 `03-裁决与交接.md` 不动，输出完整嵌套评估指标与特征消融诊断供主人决策。
  3. 若 R7 过线，针对每个盲测日期生成严格截止于 `cutoff - 3h`（排除盲测当日及之后全部比赛）的**时点冻结**候选 `residual_model_state` 暂存文件；在隔离零作弊防退化盲测中注入 `SPORTS_MATH_ARBITER_STRATEGY=primary-1x2-v4` 与对应时点的 `SPORTS_MATH_RESIDUAL_STATE`，按 EvoOntology 单库串行规约覆盖爆冷局与正路对照局（如 `3003994`、`2993896`、`3018898`、`3018894`、`3003971`、`3023559`、`3023565`），审计 `TOOL_CALL_FORBIDDEN=0`、断言每场回执 `strategy_version == 'primary-1x2-v4'` 且不触发 `INVALID_OR_STALE_PUBLICATION` / `causal_cutoff_fallback`，并关闭临时 Evo 任务 `status="failed"`，核查 100% 零退化（per R8, R9）。
  4. 仅在 R7 与 R8 双双 100% 通过后，原子落盘正式 `data/residual_features.jsonl` 与 `data/residual_model_state.json`，切换 `arbiter.py` 默认 `STRATEGY = 'primary-1x2-v4'`，同步更新 `skills/deep-analysis/references/03-裁决与交接.md`，运行两套全量 `pytest`、历史 `v1`–`v3` 回执验真回归及 OKF 校验（不擅自执行 Git 提交）。
- **Execution note:** Treat R7 and R8 as non-negotiable binary go/no-go gates; never loosen thresholds, drop matches, or hand-tune constants to force a pass.
- **Patterns to follow:** Mirror `walkforward.py` `--bootstrap-state` atomic publication flow and the isolated zero-cheating blind-test audit discipline recorded in `docs/solutions/database-issues/evoontology-single-db-serial-binding-guard.md`.
- **Test scenarios:**
  - Covers AE4. 门禁阻断路径：当滚动样本外嵌套预测流中 `brier_delta >= 0`、`logloss_delta >= 0` 或 `oos_primary_hit_rate <= market_fav_hit_rate` 时，发布流程拒绝切换并保持 `STRATEGY == 'primary-1x2-v3'` 与原 `03-裁决与交接.md`。
  - Covers AE4. 盲测阻断路径：若防退化盲测集出现任一场首选退化或未命中 `strategy_version == 'primary-1x2-v4'`，阻止默认切换并保留旧基线。
  - 双过线切换路径：R7 与 R8 全绿并切换 `STRATEGY = 'primary-1x2-v4'` 后，全量单测、OKF 校验与历史 `v1`–`v3` 归档回执验真零失败。
- **Verification:** 严格因果嵌套滚动评估报告明确记录 `oos_primary_hit_rate > market_fav_hit_rate`、`brier_delta < 0` 且 `logloss_delta < 0`；时点冻结盲测集 100% 零退化且 `TOOL_CALL_FORBIDDEN=0`；全量单元测试与 OKF 校验绿灯。

---

## Verification Contract

| Check | Command / Evidence | Scope | Pass Criterion |
| :--- | :--- | :--- | :--- |
| Supodds 引擎单测 | `py -3.13 -m pytest MCP/supodds-mcp/tests -q` | U1–U6 | 100% passed，零失败零跳过（覆盖 17 维派生同构、纯 JSON/标准库推理、因果防泄漏、v4 裁决、v1–v3 历史兼容） |
| 根仓集成与打包单测 | `py -3.13 -m pytest tests -q` | U5, U6 | 100% passed（`test_pack_card.py` 等全部绿灯） |
| 严格因果嵌套滚动样本外门禁 | `py -3.13 MCP/supodds-mcp/engines/walkforward.py`（只读评估 / 达标后 `--bootstrap-state`） | U2, U6 | `causal_ok=True`，`oos_primary_hit_rate > market_fav_hit_rate`、`brier_delta < 0` 且 `logloss_delta < 0` |
| 时点冻结隔离零作弊防退化盲测 | EvoOntology 单库串行 + `SPORTS_MATH_ARBITER_STRATEGY=primary-1x2-v4` + 时点冻结 `SPORTS_MATH_RESIDUAL_STATE` | U6 | 覆盖爆冷与正路对照样本 100% 零退化，`TOOL_CALL_FORBIDDEN=0`，`strategy_version=='primary-1x2-v4'`，无 `INVALID_OR_STALE_PUBLICATION`，临时 Evo 任务全关 |
| OKF Wiki 与规约完整性 | `py -3.13 skills/post-review/scripts/okf_lifecycle.py --validate` | U6 | `0 errors, 0 warnings` |

---

## Definition of Done

- **U1–U5 全部落地并过测**：17 维特征派生提取（零破坏 `raw_tri_market_features`）、纯物理流与卡片流解耦、严格因果嵌套多族先验偏移残差选优、跨版本 market 共形/BMA 软证据联合预警、`primary-1x2-v4` 策略（禁用 `arbiter_fused` 覆写、0 条旧硬阈值翻盘分支）及 `pack_card.py` Gate 6b 适配全部完成并通过两套全量 `pytest`。
- **U6 硬闸门实证达标（或诚实阻断）**：严格因果嵌套滚动样本外首选命中率、Brier 分与 log-loss 全面严胜市场先验、时点冻结隔离零作弊防退化盲测 100% 零退化后方才切换默认 `STRATEGY = 'primary-1x2-v4'` 并更新 `03-裁决与交接.md`；若未达标则保持 `v3` 默认不变并交付完整诊断报告。
- **历史零破坏**：既有 `primary-1x2-v1`/`v2`/`v3` 历史回执与已封存 `data/*/cards/*.yaml` 100% 保持原样可验真。
- **无废弃代码与越界动作**：清理所有实验性探索代码与未采用分支，严禁残留临时脚本或中间文件，且未经用户明确发出 `提交git` 指令绝不执行任何 Git 提交或推送。

