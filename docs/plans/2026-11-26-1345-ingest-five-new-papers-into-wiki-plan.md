---
title: "按 OKF v0.3 将 5 篇实证新原典（Dmochowski/Clegg/Liang/Grady/Ren）纳入庄家做市知识库 - Plan"
type: docs
date: 2026-11-26
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: knowledge-work
---

# 按 OKF v0.3 将 5 篇实证新原典（Dmochowski/Clegg/Liang/Grady/Ren）纳入庄家做市知识库 - Plan

## Goal Capsule

- **Objective:** 赛前推演与赛后复盘可在同一 OKF v0.3 知识库中核验 26 篇学术原典（在现行 21 篇基础上精准吸纳 5 篇经全文精读验真的新原典，8 篇冗余或方法论存疑文献仅留档 `docs/papers/`），补齐「调水×公众倾向乘积项与辛普森悖论、价格领先资金流因果方向、1X2+大小球联合可识别与校准-ROI背离、LLM 可审计不等同校准与因果归属账本、前沿 Agent 长周期失效与升班马非平稳边界、跨机构凯利指数难度分层与 SHAP 权重转移」六大认知与审计盲区，同时保持零断链、不破 2026-10-29 暂停独立泊松铁律、不触碰活跃战法树与生产代码。
- **Means:** 新建 1 张 OKF v0.3 同源证据子卡，并定点增量更新 6 张特征/评估概念卡、1 份复盘手册与 3 份索引/日志，保留历史矩阵文件路径与活跃战法树零扰动（KTD1–KTD4）。
- **Authority:** `AGENTS.md` 硬闸门/硬习惯 > `.github/CONTRIBUTING.md` 11 条红线 > OKF v0.3 (`docs/specs/OKF-SPEC-v0.3.md`) > 本计划。
- **Execution Profile:** `knowledge-work`（纯领域知识文档、复盘手册与 OKF/Graphify 维护，无 `.py` 代码或 MCP 接口改动）。
- **Stop Conditions:**
  1. 任一原典数值、方程、表格、物理页码或逐字英文原句与本地 `docs/papers/` PDF 原件不符；
  2. 改动越界触碰受保护范围（`AGENTS.md`、`skills/deep-analysis/SKILL.md`、`skills/deep-analysis/wiki/playbooks/`、`skills/match-scraper/`、`skills/recommendation/`、`data/`、`.evoontology/`）；
  3. 官方校验 `validate.py --strict` 报出任意 `error` 或 `warning`，或任一修改/新建文件体积 `>= 46,080 B`；
  4. 新增文本引入球队名、具体 `matchId`、已完场比分、未经验证的死阈值魔数，或违背 2026-10-29 暂停独立泊松铁律。
- **Owner / Handoff:** 计划获批后由执行工位落地 U1–U5，收尾增量同步 Graphify；未获明确“提交git”指令不执行 `git commit/push`。

---

## Product Contract

### Summary

从 `docs/papers/` 新下载的 13 篇零重复 arXiv 开源论文中，经全页精读与第一性原理筛查，精选 5 篇高增量实证原典（Dmochowski 2026、Clegg 等 2026、Liang 2026、Grady 等 2026、Ren & Susnjak 2022）按 OKF v0.3 规范纳入 `skills/deep-analysis/wiki/` 与 `skills/post-review/references/01-论文与庄家复盘.md`，将学术原典总矩阵由 21 篇升级至 26 篇，其余 8 篇（含精读发现存在随机 CV 泄漏与交易所委托簿口径错配的 Lu & Lyu 2020）仅留档 `docs/papers/` 不入知识库。

### Problem Frame

现行 21 篇 OKF 知识库在 6 个关键问题上仍有结构性缺口：

1. **做市商利润分解与因果顺序缺失**：仅靠 Levitt (2004) 易被误读为“公众热捧热门 ⇒ 庄家必杀热门”，缺乏调水与公众倾向的精确乘积恒等式、池化样本辛普森悖论警告及价格与资金流因果方向实证。
2. **跨市场联合识别与“校准-ROI 背离”缺少外部交叉检验**：仅纳入 Zou (2020) 自身报告，缺少外部独立交叉检验揭示其校准斜率失真（0.69）却跑出最高模拟 ROI 的“校准-ROI 背离陷阱”，以及 1X2+大小球联合识别 $(\lambda_H,\lambda_A)$ 与事后比分标签泄漏警示。
3. **定量底座+LLM 推理同构架构缺少实证负结论**：缺乏针对可审计 LLM 推理系统的定量评测结论（可审计≠已校准、众数比分≠1X2 最优决策、LLM 叙事进球升级偏误与主客双向重复计因）。
4. **LLM Agent 长周期实战失败谱系空白**：缺乏前沿 LLM Agent 在序贯博彩基准全军覆没的实证机制拆解（知识-行动割裂、非平稳新升级球队盲区、堆文献无效而结构化量规有效、特征贪婪筛选样本外退化）。
5. **比赛可预测难度分层与 SHAP 权重转移缺失**：缺乏按跨机构凯利指数对比赛难度与爆冷率分层及高难局历史统计失灵、庄家赔率全面接管的实证支撑。

### Requirements

**原典实证档案（SSOT）**

- R1. 新建 OKF v0.3 证据子卡 `skills/deep-analysis/wiki/evaluation/dmochowski-clegg-liang-grady-ren-tables.md`，完整归档 5 篇入选论文对照 `docs/papers/` 本地 PDF 核验的数据集、关键方程、实证表格/数值、适用边界与物理页码逐字英文原句，不写 `verified[]`。

**特征概念层增强（零死阈值、守泊松禁令）**

- R2. 升级 `skills/deep-analysis/wiki/features/bookmaker-io-and-biases.md` 与 `skills/deep-analysis/wiki/features/odds-timeseries-dynamics.md`，纳入 Dmochowski (2026) 三通道利润-偏误恒等式（含非对称抽水推广与 Levitt 特例）、推论 2/3（调水×公众倾向乘积缺一不可）、1,139 场辛普森悖论分组消解、Goldilocks Zone 尾部边界，以及 Jordà 局部投影“价格领先注额（`Line → Share`）”与主场受让方早盘尖锐→临盘转钝时序规律，并明示其 MLB 二项让分样本边界。
- R3. 升级 `skills/deep-analysis/wiki/features/goal-processes-skellam.md`，纳入 Clegg, Song & Cartlidge (2026) 的 1X2+大小球联合可识别性、市场初始化主导性、对 Zou (2020) 校准失真（斜率 `0.69`、ECE `0.044`）与最高模拟 ROI 背离的外部复验警告，以及 Leriou & Ntzoufras (2025) 事后比分标签泄漏反例，全篇严守 2026-10-29 暂停独立泊松边界。
- R4. 升级 `skills/deep-analysis/wiki/features/consensus-and-mispricing-arbitrage.md`，纳入 Ren & Susnjak (2022) 跨机构凯利指数 Type 1/2/3 难度-爆冷率梯度与高难局 SHAP 特征权重向赔率转移的实证结论，并明示其高置信正回报属极小样本、绝不转化为固定投注阈值。
- R5. 升级 `skills/deep-analysis/wiki/features/lineup-bayesian-dynamics.md`，增补 Liang (2026) 因果归属账本（防止同一伤停/对位机制从主客两队重复计价）及 Grady 等 (2026) 跨季非平稳对象（升班马/新升级球队）应回归市场赔率锚点的边界警示。

**评估防线、总矩阵与复盘体系升级**

- R6. 升级 `skills/deep-analysis/wiki/evaluation/rolling-validation-anti-leakage.md`，纳入 Grady 等 (2026) 三类参数记忆泄漏分类、前沿 LLM Agent 失败谱系、堆文献无效而结构化量规有效与验证集贪婪加特征样本外退化实证，以及 Liang (2026) “可审计≠已校准、众数比分≠1X2最优、LLM 进球升级偏误、封闭权重模型时间隔离不除参数记忆”四项负结论边界。
- R7. 将全库学术原典矩阵由 21 篇升级至 26 篇，保持 `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md` 文件路径不变，同步更新 `scoring-and-bias-firewall.md`、`corp-calibration-decomposition.md`、`wiki/index.md`、`wiki/evaluation/index.md`、`skills/post-review/references/01-论文与庄家复盘.md`（新增 5 条触发行与分层辛普森/进球升级偏误审计）及 `wiki/log.md`。
- R8. 严守 OKF v0.3 诚实信任链（新卡无 `verified[]`，改卡仅刷新 `generated.at` 并原样保留历史 `verified[]`）、H2 量化防劣化三铁律（0 队名、0 场次 ID、0 赛果、0 魔数）、全卡字节 `< 46,080 B`、`validate.py --strict` 零错零警告与 Graphify 增量同步。

### Scope Boundaries

- 不修改任何 `skills/deep-analysis/wiki/playbooks/*.md`（保护已验签的 11 张活跃战法树及其 `verified[]`/`stale_after` 生命周期）；
- 不修改 `AGENTS.md`、`skills/deep-analysis/SKILL.md`、`skills/match-scraper/`、`skills/recommendation/`、`data/`、`.evoontology/` 及任何 `.py` 生产代码；
- 不修改 `skills/deep-analysis/wiki/index.md` §四 7 条既有 `draft` 待验证假设；
- 8 篇未入选论文（Lu & Lyu 2020、Schröder 等 2026、Wang 等 2026、Ye 等 2026、Rezaei & Samadi 2026、Mendes-Neves 等 2025、Galekwa 等 2024、Stömmer 2023）保留于 `docs/papers/` 归档，不写入 OKF `sources[]`；
- 不执行任何 `git commit`、`git push` 或分支操作。

### H1 Academic Triage Baseline

| # | 论文 / arXiv ID | 本地 PDF 文件 | 核心方法与精读核验事实 | 可借鉴之处 | 不适用与缺陷边界 | 本次取舍 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Dmochowski (2026) `arXiv:2609.06739v1` | `docs/papers/2026_Dmochowski_2609.06739_profit-bias-identity-bookmaker.pdf` (23 pp.) | 三通道毛利分解 $\mathbb{E}[\pi]=h+D\theta\lambda+DF_m\bar{F}_m\delta$；1,139 场 MLB 池化 $\hat\delta=+5.8\text{ pp}$ 分组后消失；`Line → Share` 单向因果 ($p=0.002$) | 调水×公众倾向乘积防火墙、辛普森悖论消解、价格领先资金流、Goldilocks 尾部条件 | 样本为二项 MLB 让分 ($\pm 1.5$)，非三项足球 1X2 | **入选** |
| 2 | Clegg, Song & Cartlidge (2026) `arXiv:2605.16066v2` | `docs/papers/2026_Clegg_2605.16066_market-calibrated-1x2-over-under.pdf` (27 pp.) | 280 场英超 27,710 分钟；1X2+O/U 联合最小二乘消歧；`Zou_{\kappa,\psi}` 校准最差（斜率 `0.69`、ECE `0.044`）却获最高模拟 ROI `+3.2%`；揭露 Leriou (2025) 事后标签泄漏 | 1X2+O/U 联合可识别性、校准与模拟 ROI 背离警告、事后标签泄漏审计 | 仅 280 场滚球，Weibull 凯利 ROI 剔除前 2 场即转负；不恢复泊松推演 | **入选** |
| 3 | Liang (2026) `arXiv:2608.05030v1` | `docs/papers/2026_Liang_2608.05030_score-matrices-auditable-llm-football.pdf` (9 pp.) | 150 场英超 V1–V4 演进：V1 原生 1X2 `53.3%` 优于 V4 波胆聚合 `50.0%` 与众数 `32.0%`；V4 150/150 选先破门、72/100 标扩大战果 | 可审计≠已校准、众数比分≠1X2最优、LLM 进球升级偏误、因果归属账本 | 封闭权重 LLM 无法排除参数记忆；不能独立胜过原生 1X2 基线 | **入选** |
| 4 | Grady et al. (2026) `arXiv:2604.27865v1` | `docs/papers/2026_Grady_2604.27865_kellybench-sequential-betting.pdf` (35 pp.) | 2023/24 英超 5 种子基准：5 大前沿 LLM 平均全亏（`-7.9%` 至 `-89.6%`），人类量化 `+5.1%` 仅投 39 注保留 `<10` 特征；喂 30+ 论文反退步而结构化量规提分至 `55.0%` | 五大 LLM 失败谱系、升班马非平稳回归市场锚点、特征贪婪退化、三类记忆泄漏 | 仅单季英超模拟基准；不能拿具体升班马名称硬编码 | **入选** |
| 5 | Ren & Susnjak (2022) `arXiv:2211.15734v1` | `docs/papers/2022_Ren_2211.15734_xai-kelly-index-football-1x2.pdf` (31 pp.) | 1,140 场英超 6 庄；凯利指数划分 Type 1/2/3（冷门率 `4–7% → 17–20% → 49–54%`）；Fig. 8 SHAP 显示难局历史统计失灵由庄家赔率接管 | 跨机构凯利指数难度分层、不确定性过滤与 SHAP 赔率主权实证 | 全体投注全亏；高置信正回报仅约 11 场极小样本，严禁作死阈值 | **入选** |
| 6 | Lu & Lyu (2020) `arXiv:2008.00682v2` | `docs/papers/2020_Lu_2008.00682_dark-horse-upset-sequential-odds.pdf` (20 pp.) | 4,669 场用高赔偏置损失函数跑深度学习捕获黑马；**精读核出**：跨 2007–2014 采用随机 10% CV 切分、依赖 Betfair 委托簿挂撤单、黑马准确率仅 `34%` | 表面切中“时序黑马”主题，警示非时序 CV 与交易所口径陷阱 | 违背时序防泄漏原则、数据与固定赔率 `.db` 不兼容、作者 p. 12 自承难提炼稳定黑马指标 | **留档淘汰** |
| 7 | Schröder et al. (2026) `arXiv:2607.24573v1` | `docs/papers/2026_Schroder_2607.24573_llm-soccerarena-benchmark.pdf` | 2026 世界杯 104 场前瞻实盘评测 7 个 LLM，联网检索仅微降 Brier `0.023` | 佐证前瞻时间戳留存原则 | 与 Liang/Grady 评估结论高度重叠，且无市场做市机理 | **留档淘汰** |
| 8 | Wang et al. (2026) `arXiv:2607.18084v2` | `docs/papers/2026_Wang_2607.18084_worldcuparena-deep-research-football.pdf` | 对比 Deep-Research Agent 与赔率基线，胜平负提升微弱 | 佐证深度搜索难稳穿收盘赔率 | 评估维度与 Liang/Grady 重叠，偏大模型基准而非盘赔结构 | **留档淘汰** |
| 9 | Ye et al. (2026) `arXiv:2609.28876v2` | `docs/papers/2026_Ye_2609.28876_forecast-dojo-llm-markets.pdf` | 1,568 场 Polymarket 时间切分回放；12 模型全劣于市场收盘；轨迹微调使学生模型由 `34.8%` 升至 `42.8%` | 强化先验市场基准权威与轨迹微调思路 | 泛预测市场回放，非足球欧亚大小球做市核心 | **留档淘汰** |
| 10 | Rezaei & Samadi (2026) `arXiv:2606.24171v1` | `docs/papers/2026_Rezaei_2606.24171_world-cup-sdr-elo-histories.pdf` | 用 SIR/SAVE 对近期 Elo 历史序列降维后入泊松双回归预测杯赛 | 排名动量轨迹优于静态单点 Elo | 纯基本面泊松建模，无市场做市与盘口联动机制 | **留档淘汰** |
| 11 | Mendes-Neves et al. (2025) `arXiv:2501.05873v1` | `docs/papers/2025_MendesNeves_2501.05873_forecasting-soccer-distributions.pdf` | Elo + ML 预测射门数量/质量分布 | 射门质量辅助理解比赛表现 | 纯技统分布建模，缺少欧亚盘口博弈机制 | **留档淘汰** |
| 12 | Galekwa et al. (2024) `arXiv:2410.21484v1` | `docs/papers/2024_Galekwa_2410.21484_ml-sports-betting-review.pdf` | 跨项目体育博彩 ML 系统综述 | 仅作背景索引查阅 | 二手文献综述，非一手做市或防泄漏新实证 | **留档淘汰** |
| 13 | Stömmer (2023) `arXiv:2303.16648v2` | `docs/papers/2023_Stommer_2303.16648_beating-average-soccer-inefficiencies.pdf` | 超几何分布逼近德国 TOTO 13 场彩池低效 | 组合覆盖思维参考 | 脱离固定赔率做市与亚盘定价领域 | **留档淘汰** |

---

## Planning Contract

### Key Technical Decisions

- KTD1. 保链不更名升级至 26 篇且零扰动战法层：保留 `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md` 文件路径不变，全部新机理下沉至 `features/` 与 `evaluation/` 概念层，不修改已通过 `process:post-review-okf-audit` 验签的 11 张 `skills/deep-analysis/wiki/playbooks/*.md`，杜绝断链与非必要重验。
- KTD2. 单张聚合证据子卡承接 5 篇原典实证表：新建唯一实证归档子卡 `skills/deep-analysis/wiki/evaluation/dmochowski-clegg-liang-grady-ren-tables.md`（目标体积 `16–24 KB`，严格 `< 46,080 B`），对照 `docs/papers/` PDF 原件集中落盘方程、表格、页码与逐字原句，父卡仅写精炼机理并通过脚注单向指向，同时严控 `nineteen-papers-execution-matrix.md` 升级后体积 `< 42 KB`（基线 `30,932 B`）。
- KTD3. 方法论缺陷与同质冗余一票淘汰：精读核实 Lu & Lyu (2020) 采用非时序随机 10% CV 切分且依赖 Betfair 委托簿挂撤单流（与固定赔率 SQLite 不兼容），其余 7 篇与已有/入选文献高度重叠或属非赔率领域，全部不写入 OKF `sources[]`，坚守 `减法优先` 原则。
- KTD4. 严守诚实信任链、H2 防泄漏与独立泊松禁令：新建证据卡不写 `verified[]`；改卡刷新 `generated.at` 并原样保留历史 `verified[]`；全部新文本零具体球队名（统一以“升班马/新升级球队”泛化）、零场次 ID、零魔数硬阈值（Ren 2022 仅作难度分层与不确定性诊断，Clegg 2026 仅作 1X2+O/U 可识别与校准-ROI 背离反证，绝不恢复独立泊松裁决）。

### Consumer Handoff Field Checklist

以下结构被下游消费方（`skills/deep-analysis/SKILL.md`、`validate.py` 与 `skills/post-review/references/01-论文与庄家复盘.md`）直接解析，必须保持完全兼容：

- **OKF Frontmatter 契约**：`type` (`Concept`)、`title`、`description`、`tags`、`status` (`stable`)、`generated` (`by`, `at`)、`verified`（改卡原样保留历史、新卡省略）、`sources[]` (`id`, `resource`, `title`, `x-authors`, `year`)、`not[]` (`term`/`when`, `why`, `instead`)。
- **矩阵表 6 列契约**：`# | 论文标识 (source_id) | 作者 / 年份 / 权威永久 URI | 主宿主概念卡 (特征与评估概念) 与战法卡 (语义战法) | 推演十步 / 赛后复盘执行落点 | 物理页码与英文原句锚点（Verbatim Anchor）`；`scoring-and-bias-firewall.md` 不重复堆砌后增论文 `sources[]`，唯一真源留在 `nineteen-papers-execution-matrix.md`。
- **索引与复盘契约**：`skills/deep-analysis/wiki/index.md` 保持 `okf_version: "0.3"` 与 §四 7 条待验证池一字不动；`skills/post-review/references/01-论文与庄家复盘.md` 保持 `GATE_FOR`、`RETURN_TO` 与 `步骤 1.5～4.6` 锚点不变。

### Assumptions

- 5 篇入选 PDF 原件已完整留存于 `docs/papers/`，作为数值、方程、页码与英文原句的唯一核对底稿；Wiki `sources[].resource` 统一登记永久公开 `https://arxiv.org/abs/...` URI，不写本地绝对路径。
- 本计划获主人批复后再进入实施阶段。

### Sequencing

按 `U1 → U2 ∥ U3 → U4 → U5` 顺序推进：U1 先建 5 篇同源证据子卡，保证 U2（特征层 5 卡）与 U3（评估层 4 卡及复盘手册）脚注互链全部指向有效实体；U4 同步根索引、评估目录索引与 `wiki/log.md`；U5 运行全量严格验真（G1–G6）与 Graphify 增量同步。

---

## Implementation Units

### U1. Create OKF v0.3 evidence sub-concept card for the 5 newly vetted papers

- **Goal:** 建立 5 篇入选原典的唯一实证表格、方程边界与逐字原句档案（SSOT），供特征卡、评估卡与复盘手册单向引用。
- **Requirements:** R1, R8
- **Dependencies:** 无
- **Files:**
  - Create `skills/deep-analysis/wiki/evaluation/dmochowski-clegg-liang-grady-ren-tables.md`
- **Approach:**
  1. 参照 `skills/deep-analysis/wiki/evaluation/kaplun-2025-zou-2020-tables.md` 编写 OKF v0.3 Frontmatter（`x-id: 15-dmochowski-clegg-liang-grady-ren-empirical-tables`, `type: Concept`, `status: stable`, `x-domain: football-betting-actuarial`, `x-parent: ../features/bookmaker-io-and-biases.md`，注册 `dmochowski_2026_profit_bias`、`clegg_2026_market_init`、`liang_2026_auditable_llm`、`grady_2026_kellybench`、`ren_2022_kelly_index` 至 `sources[]`，省略 `verified[]`，设 `not[]` 指回父概念卡）。
  2. 忠实归档 Dmochowski (2026, `2609.06739v1`, 23 pp.)：Eq. 10 与 Prop. S1 Eq. S5 三通道毛利分解 $\mathbb{E}[\pi(s)]=h+D\theta(s)\lambda(s)+DF_m(s)\bar{F}_m(s)\delta(s)$、Levitt 特例 (§S2, $\delta=0$)、Cor. 2–3（调水与倾向缺一不可）、Prop. 5 & Eq. 17–19 Goldilocks Zone 尾部双赢条件、1,139 场 MLB 让分辛普森悖论实证（Fig. 2 池化 $\hat\delta=+5.8\text{ pp}, p=0.0004$ vs 主热 $\hat\delta=-1.5\text{ pp}, p=0.51, n=608$ / 客热 $\hat\delta=+0.6\text{ pp}, p=0.79, n=531$）、Fig. 5 实得毛利 `5.20%` (95% CI `[0.88%, 9.35%]`) vs 均衡抽水 `4.39%`、Fig. 3 Jordà 局部投影 `Line → Share` ($h=4\text{h}, \hat\beta\approx -0.20, t=-3.11, p=0.002$) vs `Share → Line` ($|\hat\beta|\le 0.010, p>0.27$) 与 Fig. 4 主场受让方早盘尖锐转钝（$t=-24\text{ to }-18\text{h}, \hat\delta=-8.9\text{ pp}, p=0.038$），标明二项 MLB 让分样本边界（p. 13）。
  3. 忠实归档 Clegg, Song & Cartlidge (2026, `2605.16066v2`, 27 pp.)：280 场英超 27,710 分钟、Eq. 12 联合拟合 1X2+O/U $\mathcal{G}=\{0.5,1.5,2.5,3.5,4.5\}$ 解决 $(\lambda_H,\lambda_A)$ 不可识别性、Table 1 射门偏离（$\Delta\text{BIC}=-51.5, \text{LRT}=19.2$；给定射门 xG $\text{LRT}=0.5$）、Tables 2/3/5 市场初始化对比（`Weibull_{\kappa,\psi}` 全分钟 `68.5%` / RPS `0.1325` vs Betfair `69.5%` / `0.1281`；`Zou_{\kappa,\psi}` 斜率 `0.69` / ECE `0.044` 校准最差却获最高模拟 ROI `+3.2%` 固定 / `+2.5%` 凯利；`Weibull_{\kappa,\psi}` 37,467 笔 `+1.0%` ROI 剔除前 2 场转负 Fig. 3B）与 p. 7 Footnote 4 Leriou & Ntzoufras (2025) 事后比分标签泄漏（$\Delta\text{BIC}=16.1$ 消解）。
  4. 忠实归档 Liang (2026, `2608.05030v1`, 9 pp.)、Grady et al. (2026, `2604.27865v1`, 35 pp.) 与 Ren & Susnjak (2022, `2211.15734v1`, 31 pp.) 的核心表数值、边界条件（升班马以“新升级球队”泛化，零球队名）及 §六 5 篇核验英文逐字原句。
- **Verification:** 文件 UTF-8 无 BOM、字节 `< 30,000 B`（严格 `< 46,080 B`），`validate.py --strict` 无报错且零球队名/零魔数。

### U2. Enrich five feature concept cards with bookmaker identity, causal lead, market-init falsifiers, Kelly stratification, and causal ownership

- **Goal:** 将 5 篇原典的正向机理与反证边界精准嵌入 5 张特征概念卡，保持活跃战法树零改动。
- **Requirements:** R2, R3, R4, R5, R8
- **Dependencies:** U1
- **Files:**
  - Modify `skills/deep-analysis/wiki/features/bookmaker-io-and-biases.md`（基线 `10,129 B`；`sources[]` line 33 后增 `dmochowski_2026_profit_bias`；`not[]` line 44 后增反“仅凭公众倾向断定庄家必杀或池化相关性”；§2.1 line 101 后增 §2.4 三通道恒等式、推论 2/3、辛普森悖论与 Goldilocks Zone；§4.2 审计四问补分组核验；§五 标明 MLB 二项让分样本边界；§六 line 149 后补脚注；刷新 `generated.at` 并保留 `verified[]`）
  - Modify `skills/deep-analysis/wiki/features/odds-timeseries-dynamics.md`（基线 `15,123 B`；`sources[]` line 47 后增 `dmochowski_2026_profit_bias`；§1.1 line 90 后或 §2.1 后增 Dmochowski Fig. 3–4 价格领先注额 `Line → Share` 因果方向与主场受让方早盘尖锐转钝时序对照；§六 line 167 后补脚注；刷新 `generated.at` 并保留 `verified[]`）
  - Modify `skills/deep-analysis/wiki/features/goal-processes-skellam.md`（基线 `11,757 B`；`sources[]` line 44 后增 `clegg_2026_market_init`；§2.4 line 114 后增 §2.5 市场联合初始化、1X2+O/U 消歧、对 Zou 2020 校准斜率 `0.69` vs 最高模拟 ROI 背离的外部复验警告及 Leriou 2025 事后标签泄漏；§五 line 144 与 §六 line 154 同步更新；严守 2026-10-29 暂停独立泊松铁律；刷新 `generated.at` 并保留 `verified[]`）
  - Modify `skills/deep-analysis/wiki/features/consensus-and-mispricing-arbitrage.md`（基线 `10,342 B`；`sources[]` line 34 后增 `ren_2022_kelly_index`；§2.2 line 108 后增 §2.3 跨机构凯利指数 $K_i$、Type 1/2/3 冷门率梯度与高难局 SHAP 权重向赔率转移；§五 line 136 后明示高置信正回报系极小样本、禁作死阈值；§六 line 145 后补脚注；刷新 `generated.at` 并保留 `verified[]`）
  - Modify `skills/deep-analysis/wiki/features/lineup-bayesian-dynamics.md`（基线 `9,546 B`；`sources[]` line 31 后增 `liang_2026_auditable_llm` 与 `grady_2026_kellybench`；§1.2 line 57 后补 Liang 因果归属账本防主客双向重复计因与 Grady 非平稳新升级球队回归市场赔率锚点警示；§六 line 118 后补脚注；刷新 `generated.at` 并保留 `verified[]`）
- **Approach:** 实证细节统一由脚注指向 U1 证据子卡，杜绝跨卡复制大表（H3）；全部改卡只更新 `generated.at` 并原样保留历史 `verified[]`；零队名、零魔数（H2）。
- **Verification:** 5 卡均 `< 46,080 B`，`rg` 确认 5 个新 `source_id` 到位且脚注闭合。

### U3. Upgrade evaluation cards, 26-paper master matrix, and post-review audit handbook

- **Goal:** 把前沿 Agent 长周期失效谱系、可审计≠已校准与反泄漏负结论落入评估层和复盘手册，并把原典计数一致升级至 26 篇。
- **Requirements:** R6, R7, R8
- **Dependencies:** U1
- **Files:**
  - Modify `skills/deep-analysis/wiki/evaluation/rolling-validation-anti-leakage.md`（基线 `13,738 B`；`sources[]` line 34 后增 `grady_2026_kellybench`、`liang_2026_auditable_llm`、`clegg_2026_market_init`；`not[]` line 48 后增“把 LLM 推理可审计或文献堆叠等同校准/可盈利”；§1.2 line 72 后增 §1.3 Grady 2026 失败谱系、结构化量规效果与特征贪婪退化，及 §1.4 Liang 2026 四项负结论；§五 line 127 补 Clegg 2026 校准-ROI 背离铁证，line 133 `21 篇` → `26 篇`；§六 line 145 后补 3 条脚注；刷新 `generated.at` 并保留 `verified[]`）
  - Modify `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md`（基线 `30,932 B`，增量严控 `<= 7 KB` 保总体积 `< 42 KB`；路径不变；lines 3, 4, 145, 147, 149, 153 `21 篇` → `26 篇`；`sources[]` line 125 后增 #22–#26；总矩阵表 line 179 后增 #22–#26 行；§六 line 228 后增 5 条精炼脚注；刷新 `generated.at` 并保留 `verified[]`）
  - Modify `skills/deep-analysis/wiki/evaluation/scoring-and-bias-firewall.md`（基线 `24,509 B`；lines 3, 4, 154, 156, 181, 232, 234 `21 篇` → `26 篇`；不复制新增 `sources[]`；刷新 `generated.at` 并保留 `verified[]`）
  - Modify `skills/deep-analysis/wiki/evaluation/corp-calibration-decomposition.md`（基线 `22,125 B`；lines 183, 240 `21 篇` → `26 篇`；刷新 `generated.at` 并保留 `verified[]`）
  - Modify `skills/post-review/references/01-论文与庄家复盘.md`（基线 `17,913 B`；lines 6, 10 `21 篇` → `26 篇`；lines 12–24 触发矩阵新增 5 行覆盖 `dmochowski_2026_profit_bias`、`clegg_2026_market_init`、`liang_2026_auditable_llm`、`grady_2026_kellybench`、`ren_2022_kelly_index`；line 93 步骤 4c-① 增补调水与公众倾向同步核验说明）
- **Approach:** 5 条新增原句锚点严格对照 `docs/papers/` PDF 原件逐字抄录，零改写。
- **Verification:** 活跃文件中 `21 篇|21篇` 清零（`log.md` 历史保留），`nineteen-papers-execution-matrix.md` 体积严格 `< 46,080 B`。

### U4. Sync Wiki root index, evaluation index, and OKF log

- **Goal:** 使根索引、评估目录索引及 `wiki/log.md` 与磁盘 43 份 OKF 文件和 26 篇原典保持 1:1 一致。
- **Requirements:** R7, R8
- **Dependencies:** U2, U3
- **Files:**
  - Modify `skills/deep-analysis/wiki/index.md`（lines 4, 75, 79 `21篇/21 篇` → `26篇/26 篇`；§四 lines 60–70 **原封不动**）
  - Modify `skills/deep-analysis/wiki/evaluation/index.md`（lines 7, 21 `21 篇` → `26 篇`；line 29 末尾新增 `dmochowski-clegg-liang-grady-ren-tables.md` 条目）
  - Modify `skills/deep-analysis/wiki/log.md`（在 `## 2026-11-26` 顶部追加本次 5 篇入库与 8 篇淘汰审计记录及 G1–G6 实测输出）
- **Verification:** `validate.py --strict` 识别 43 份文件且零断链。

### U5. Run OKF strict validation, H2/size/link checks, and Graphify incremental sync

- **Goal:** 完成全库合规验真、边界核查与知识图谱增量同步。
- **Requirements:** R8
- **Dependencies:** U4
- **Files:** 无新增文档编辑（增量同步 `graphify-out/` 产物）
- **Approach:** 执行 Verification Contract G1–G5 全部命令留证，随后按 `skills/post-review/references/03-巡检与Evo环境.md` 步骤 8.5 运行 Graphify 增量同步并如实记录输出。
- **Verification:** G1–G6 全部完成并留存真实终端输出。

---

## Verification Contract

> 以下基线均于 2026-11-26 13:41 +08:00 在工作区实测取得。

### G1. OKF v0.3 全库严格校验

- **命令:** `python "$env:USERPROFILE\.gemini\config\plugins\okf\skills\okf-generate\scripts\validate.py" "skills/deep-analysis/wiki" --strict`
- **当前基线（实测）:** `42 files checked: 0 errors, 0 warnings, 68 info. The bundle is conformant.`
- **通过标准:** 严格输出 `43 files checked: 0 errors, 0 warnings`（新增 1 张证据子卡使文件数由 `42` 增至 `43`，且 `errors == 0`、`warnings == 0`）。

### G2. 5 篇新原典 `source_id` 落地与 8 篇未入选文献隔离门禁

- **命令 1:** `rg -n -e "dmochowski_2026_profit_bias" -e "clegg_2026_market_init" -e "liang_2026_auditable_llm" -e "grady_2026_kellybench" -e "ren_2022_kelly_index" skills/deep-analysis/wiki skills/post-review/references/01-论文与庄家复盘.md`
- **当前基线（实测）:** `0` 命中。
- **通过标准:** 在新建证据卡、5 张特征卡、2 张评估卡与复盘手册中累计命中 `>= 30` 行且 5 个 ID 全数命中。
- **命令 2:** `rg -n -e "2008\.00682" -e "2607\.24573" -e "2607\.18084" -e "2609\.28876" -e "2606\.24171" -e "2501\.05873" -e "2410\.21484" -e "2303\.16648" skills/deep-analysis/wiki/features skills/deep-analysis/wiki/evaluation skills/deep-analysis/wiki/playbooks`
- **当前基线（实测）:** `0` 命中。
- **通过标准:** 仍为 `0` 命中，确保 8 篇留档淘汰文献未写入知识库核心目录。

### G3. 26 篇计数一致与历史路径保链门禁

- **命令:** `rg -n "21 篇|21篇" skills/deep-analysis/wiki/index.md skills/deep-analysis/wiki/evaluation/index.md skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md skills/deep-analysis/wiki/evaluation/scoring-and-bias-firewall.md skills/deep-analysis/wiki/evaluation/corp-calibration-decomposition.md skills/deep-analysis/wiki/evaluation/rolling-validation-anti-leakage.md skills/post-review/references/01-论文与庄家复盘.md`
- **当前基线（实测）:** 跨上述 7 份活跃文件共命中 `23` 行（`log.md` 历史记录保留不动）。
- **通过标准:** 输出 `0` 命中，且 `Test-Path "skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md"` 返回 `True`。

### G4. 六大核心盲区机制落地门禁

- **命令:** `rg -n -e "辛普森悖论|Goldilocks" -e "Line.*Share|价格领先" -e "0\.69|事后比分标签" -e "因果归属账本|进球升级偏误" -e "知识-行动割裂|结构化量规" -e "凯利指数|Type 3" skills/deep-analysis/wiki/features skills/deep-analysis/wiki/evaluation/rolling-validation-anti-leakage.md skills/post-review/references/01-论文与庄家复盘.md`
- **通过标准:** 6 组机制关键词在对应宿主卡中均有命中。

### G5. 受保护边界、单卡体积上限与 H2/Diff 纯净门禁

1. `git status --short` 确认本次增量改动**仅限** `docs/plans/`、`skills/deep-analysis/wiki/`（不含 `playbooks/`）、`skills/post-review/references/01-论文与庄家复盘.md`（及 `graphify-out/`），未修改 `AGENTS.md`、`skills/deep-analysis/SKILL.md`、`skills/deep-analysis/wiki/playbooks/`、`skills/match-scraper/`、`skills/recommendation/`、`data/`、`.evoontology/`；
2. 所有新建与修改 Markdown 文件字节数严格 `< 46,080 B`（重点核验 `nineteen-papers-execution-matrix.md` 从 `30,932 B` 增量后仍 `< 46,080 B`）；
3. 核查新增 `git diff` 零具体球队名（含禁止出现具体升班马俱乐部名）、零 7 位场次 ID、零已完场赛果、零未经授权魔数硬阈值；
4. `git diff --check` 退出码 `0`。

### G6. Graphify 增量同步

- 按 `skills/post-review/references/03-巡检与Evo环境.md` 步骤 8.5 增量同步 `graphify-out/`，并如实记录终端输出结果。

---

## Definition of Done

1. U1–U5 全部完成且上述 G1–G6 实测输出完整留证；
2. 43 份 OKF 知识库文件全量通过 `validate.py --strict`（`0 errors, 0 warnings`），新卡、改卡全部 `< 46,080 B`，11 张活跃 `playbooks/` 零扰动；
3. 2026-10-29 暂停独立泊松边界、H2 量化防劣化三铁律与 8 篇淘汰文献隔离边界无任何破损；
4. 未写任何 `.py/.ps1/.js/.bat/.sh` 临时脚本或 `.txt` 中间文件，未执行 `git commit` 或 `git push`。
