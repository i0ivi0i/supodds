---
x-id: 15-dmochowski-clegg-liang-grady-ren-empirical-tables
title: Dmochowski (2026)、Clegg 等 (2026)、Liang (2026)、Grady 等 (2026) 与 Ren & Susnjak (2022) 实证表全集（Evidence Sub-Concept）
type: Concept
description: 汇总 Dmochowski (2026) 利润-偏误恒等式、Clegg 等 (2026) 市场联合初始化与校准-ROI 背离、Liang (2026) 可审计 LLM 负结论、Grady 等 (2026) KellyBench 失败谱系及 Ren & Susnjak (2022) 凯利指数分层的样本、方程与实证边界。
tags:
  - profit-bias-identity
  - simpsons-paradox
  - market-initialisation
  - auditable-llm-harness
  - kellybench
  - kelly-index-stratification
  - empirical-tables
status: stable
x-domain: football-betting-actuarial
x-parent: ../features/bookmaker-io-and-biases.md
sources:
  - id: dmochowski_2026_profit_bias
    resource: "https://arxiv.org/abs/2609.06739v1"
    title: "The profit-bias identity in sports betting: bookmaker profit as the public's prediction error (arXiv:2609.06739v1, pp. 1–23, Eq. 10 & S5, Figs. 2–5)"
    x-authors: "Jacek P. Dmochowski"
    year: 2026
  - id: clegg_2026_market_init
    resource: "https://arxiv.org/abs/2605.16066v2"
    title: "A market-initialised accelerated failure time model for in-play football forecasting (arXiv:2605.16066v2, pp. 1–27, Tables 1–5, Figs. 1–3)"
    x-authors: "Lawrence Clegg, Zixing Song & John Cartlidge"
    year: 2026
  - id: liang_2026_auditable_llm
    resource: "https://arxiv.org/abs/2608.05030v1"
    title: "From Score Matrices to Football-Aware Match-State Simulation: An Auditable LLM Harness for Exact-Score Reranking (arXiv:2608.05030v1, pp. 1–9, Tables 1–5)"
    x-authors: "Shaopeng Liang"
    year: 2026
  - id: grady_2026_kellybench
    resource: "https://arxiv.org/abs/2604.27865v1"
    title: "KellyBench: A Benchmark for Long-Horizon Sequential Decision Making (arXiv:2604.27865v1, pp. 1–35, Tables 2, 4, 6–7, Figs. 5, 8)"
    x-authors: "Thomas Grady, Kip Parker, Iliyan Zarov, Henry Course, Chengxi Taylor & Ross Taylor"
    year: 2026
  - id: ren_2022_kelly_index
    resource: "https://arxiv.org/abs/2211.15734v1"
    title: "Predicting Football Match Outcomes with eXplainable Machine Learning and the Kelly Index (arXiv:2211.15734v1, pp. 1–31, Tables 4–10, Figs. 5, 8–9)"
    x-authors: "Yiming Ren & Teo Susnjak"
    year: 2022
not:
  - when: 需要本系统对 3 通道偏误、价格领先、市场初始化边界、LLM 负结论及难度分层的推理规范
    instead: "../features/bookmaker-io-and-biases.md、../features/odds-timeseries-dynamics.md、../features/goal-processes-skellam.md、../features/consensus-and-mispricing-arbitrage.md、../features/lineup-bayesian-dynamics.md 与 rolling-validation-anti-leakage.md"
generated: {by: "antigravity/ce-work", at: "2026-11-26T06:15:00Z"}
---

# Dmochowski (2026)、Clegg 等 (2026)、Liang (2026)、Grady 等 (2026) 与 Ren & Susnjak (2022) 实证表全集

> 本证据子卡汇总五篇开放获取 `arXiv` 论文对照桌面只读档案 `raw/papers/` 原件核验的数据规模、核心方程、实证表格与适用边界。[^dmochowski_2026_profit_bias][^clegg_2026_market_init][^liang_2026_auditable_llm][^grady_2026_kellybench][^ren_2022_kelly_index]

---

## 一、Dmochowski (2026)：利润-偏误恒等式、辛普森悖论与价格领先方向

### 1.1 理论恒等式与 Goldilocks Zone（PDF pp. 4–7, 19–21）

- **三通道毛利分解（Eq. 10 对称抽水；Prop. S1 Eq. S5 非对称抽水推广）**：设市场隐含无水胜率 $F_m(s)$（补概率 $\bar{F}_m(s)=1-F_m(s)$）、实际主胜概率 $p^*$、主/客净赔付比率 $\phi_h,\phi_v$、尺度因子 $D=2+\phi_h+\phi_v$、均衡抽水 $h=(1-\phi_h\phi_v)/D$、调水偏移（shading）$\theta(s)=p^*-\bar{F}_m(s)$、公众倾向（lean）$\lambda(s)=b_h(s)-p^*$，以及注额-赛果协方差项 $\delta(s)=b_{h,L}(s)-b_{h,W}(s)$（$\delta>0$ 为散户偏钝、$\delta<0$ 为尖锐资金准确度高于市场均值）：
  $$\mathbb{E}[\pi(s)] = h + D\,\theta(s)\,\lambda(s) + D\,F_m(s)\bar{F}_m(s)\,\delta(s)$$
- **Levitt 特例与乘积推论（§S2, Cor. 2–3, pp. 4, 20–21）**：当 $\delta=0$（下注比例与赛果独立）时上式精确退化为 Levitt (2004) Eq. (2)。**推论 2 与 3** 证明：若调水 $\theta=0$，无论公众倾向 $\lambda$ 多偏都不会给庄家带来超额利润；若倾向 $\lambda=0$，单靠调水亦无超额利润。
- **Goldilocks Zone（Prop. 5 & Eq. 17–19, pp. 5–7）**：在偏向热门的公众信念模型下，仅当盘口落在尾部区间（$F_m < \tau$ 或 $F_m > 1-\tau$）时，庄家与小额反向投注者方可同时取得正期望收益。

### 1.2 1,139 场 MLB 让分实证与因果投影（Figures 2–5, pp. 8–13）

| 检验维度 | 样本与规格 | 实证结果（PDF 原文） | 边界与方法学启示 |
| :--- | :--- | :--- | :--- |
| **池化 vs 分组辛普森悖论**（Fig. 2, pp. 8–9, 12） | $N=1,139$ 场 MLB $\pm 1.5$ 让分 | 池化 $\hat{\delta}=+5.8\text{ pp}$ ($p=0.0004$)；按庄家看高方分组后完全消失：主热 $\hat{\delta}=-1.5\text{ pp}$ ($p=0.51, n=608$)，客热 $\hat{\delta}=+0.6\text{ pp}$ ($p=0.79, n=531$) | 禁止对混杂热门方向的池化投注份额相关性直接归因庄家收割 |
| **实得毛利 vs 均衡抽水**（Fig. 5, pp. 9–10, 12） | 同批 1,139 场 | 实得毛利 `5.20%`（95% CI `[0.88%, 9.35%]`）与均衡抽水 `4.39%` 无显著差异；尽管公众倾向达 `+29.6 pp` / `-24.5 pp`，一致调水上界 $\le 3.7\text{ pp}$ | 公众严重偏向热门但无对应调水时，庄家毛利仍贴近理论抽水 |
| **价格 vs 资金流因果**（Fig. 3, pp. 8–10） | Jordà 局部投影 $n=1,090\text{–}1,103$ | `Line → Share`：$h=4\text{h}$ 时 $\hat{\beta}\approx -0.20, t=-3.11, p=0.002$；`Share → Line`：全视野 $|\hat{\beta}|\le 0.010, p>0.27$ | **价格领先注额**而非注额单向驱动调盘 |
| **早盘尖锐转临盘偏钝**（Fig. 4, pp. 10–11） | 主场受让方 $n=256$ | 早盘 $t=-24\text{ 至 }-18\text{h}$ 呈显著尖锐流向（$\hat{\delta}=-8.9\text{ pp}$），临近开球显著转钝（$p=0.038$） | 早期报价窗口更能映照尖锐立场，临盘易混入散户噪音 |

- **原文样本边界（PDF p. 13）**：实证全为两项结果（$\pm 1.5$ 让分），不直接等价于包含平局的三项足球胜平负市场。

---

## 二、Clegg, Song & Cartlidge (2026)：1X2+大小球联合初始化与校准-ROI 背离

### 2.1 联合可识别性与样本设置（Sections 2–4, Eq. 12, Table 1）

- **联合最小二乘初始化（Eq. 12, p. 12）**：在 Betfair 赛前交易所报价上联合拟合 1X2 与大小球五档门槛 $\mathcal{G}=\{0.5, 1.5, 2.5, 3.5, 4.5\}$ 平方误差最小化，解决单凭 1X2 无法唯一确定绝对进球率 $(\lambda_H,\lambda_A)$ 的不可识别问题。
- **280 场 2024/25 英超（27,710 分钟）协变量对比（Table 1）**：场内累计射门偏差显著优于 xG、PSxG 与历史进球指标（$\Delta\text{BIC}=-51.5$，$\text{LRT}=19.2$；在纳入射门后额外加入 xG 的似然比检验仅 $\text{LRT}=0.5$，无增量贡献）。

### 2.2 校准质量与模拟 ROI 剧烈背离实证（Tables 2, 3, 5 & Fig. 3B, pp. 15–20）

| 模型规格 | 赛前准确率 / LogLoss | 全场分钟准确率 / RPS / LogLoss | 校准斜率 / ECE（vs Betfair `1.01` / `0.013`） | 模拟 ROI 与稳健性边界 |
| :--- | ---: | ---: | ---: | :--- |
| **Betfair 交易所市场基准** | `56.8%` / `0.9755` | `69.5%` / `0.1281` / `0.6831` | `1.01` / `0.013` | 市场价格基准（最准且校准最优） |
| **Weibull（无市场初始化）** | `52.9%` / `0.9985` | — | — | 显着劣于市场初始化方案 |
| **$\text{Weibull}_{\kappa,\psi}$（1X2+O/U 初始化）** | `55.4%` / `0.9747` | `68.5%` / `0.1325` / `0.7063` | 近市场基准（明显优于 Zou） | 37,467 笔凯利 ROI `+1.0%`（95% CI `[-3.8%, +5.9%]`），**剔除前 2 场即转负**（Fig. 3B） |
| **$\text{Zou}_{\kappa,\psi}$（市场初始化复现）** | 同初始框架 | 校准显著退化 | **斜率 `0.69` / ECE `0.044`（最差）** | 在 `0-0` 局第 20 分钟压降进球率 30%、半场压降 50% 过度推平，**却在模拟下注拿走最高 ROI（`+3.2%` 固定 / `+2.5%` 凯利）** |

- **方法学泄露揭露（p. 7 Footnote 4）**：指出 Leriou & Ntzoufras (2025) 将时间区间按**进球发生后的比分**贴标签造成前视泄漏与伪比分形态效应；改用**区间内实际比分**重新标注后，该伪效应消失（$\Delta\text{BIC}=16.1$）。
- **与本系统边界**：严守 2026-10-29 暂停独立泊松边界，仅吸收“1X2+大小球联合消歧机理”与“模拟 ROI 可完全背离概率校准质量”的反证警告。

---

## 三、Liang (2026)：可审计 LLM 推理边界与因果归属账本

### 3.1 2025–26 英超前 150 场 V1–V4 演化对比（Tables 1–3, 5, pp. 2–6）

| 版本 | 模型结构 | 原生/聚合 1X2 准确率 | 精确比分 Top-1 / Top-3 | 概率评分 / 关键观察 |
| :--- | :--- | ---: | ---: | :--- |
| **V1** | 动态分数驱动 Dixon-Coles 底座 | **原生 `53.33%`**（众数比分推 1X2 仅 `32.0%`） | `10.0%` / `26.7%` | LogLoss `0.9878`、Brier `0.5870`、RPS `0.2095` |
| **V2** | 底座 + LLM 标量残差 $\kappa$ | — | — | 320 场总池 LogLoss 微升 `+0.1365%`，但**末段 99 场退化 `-0.2387%`**（全局标量残差失效） |
| **V3** | 三条逐球演化路径模拟 | — | `12.0%` / `30.0%` | 引入路径分支推演 |
| **V4** | 首球突破树 + 失球级联 + 尾部锚点 | 波胆聚合 1X2 `50.0%`（仍低于 V1） | `14.7%` / `30.7%` | 尾部锚点将候选覆盖从 `77.3%` 扩至 `84.7%`（+11 场），但 **0/11 进入 Top-3 命中** |

### 3.2 四项负结论与因果归属账本（pp. 4–9）

1. **众数比分 $\neq$ 1X2 最优决策**：V1 按最可能单场比分推导胜平负仅 `32.0%`，远劣于直接聚合概率分布的 `53.33%`。
2. **可审计性 $\neq$ 概率校准与叙事升级偏误**：V4 中 **150/150 场全部**选择 `first_goal_more_likely`，导致全部 8 场 `0-0` 零进球平局均被漏杀；`72/100` 场被标记为 `opens_game` 且准确率低于稳守/收口剧本，暴露 LLM 系统性“高估进球扩大战果”偏误。
3. **因果归属账本（Causal-Ownership Ledger, p. 8）**：同一战术对位或伤停事件若同时在主队报告与客队报告分别记分，会导致结构性重复计价；须在单一账本中明确唯一归属。
4. **封闭权重模型污染边界（pp. 4, 6）**：仅做时间截断输入隔离无法排除封闭权重 LLM 训练期已记忆历史赛果的可能，真正验真必须靠事前冻结的前瞻检验。

---

## 四、Grady 等 (2026)：KellyBench 长周期决策失败谱系与特征退化

### 4.1 2023/24 英超全季 5 种子序贯基准（Tables 2, 4, 6–7 & Figs. 5, 8, pp. 10–20, 31）

| 参赛系统 | 5 种子平均季末 ROI / 结果 | 量规专业度评分（Rubric） | 核心机制观察（PDF 原文） |
| :--- | ---: | ---: | :--- |
| **人类量化专家基准** | **`+5.1%`**（正向盈利） | **`73.1%`** | 全季仅精挑 **39 注**，主动将约 260 个特征收缩保留至 **`< 10` 个** |
| **GPT-5.4** | `-7.9%`（原文摘要约 `-8%`） | — | 全部 25 个前沿 LLM 种子中仅 3 盈 6 爆仓 |
| **Claude Opus 4.6** | `-11.2%` | `26.5%` | 基线失血，靠堆叠论文未能实质提升 |
| **GLM-5 / Gemini 3.1 Pro / Kimi K2.5** | `-51.6%` / `-66.0%` / `-89.6%` | — | GLM-5 自行写下 3 条针对固定 25% 平局偏误的自我批评却从未在代码/决策中落地 |

### 4.2 失败谱系、提示工程对照与特征不稳定性

1. **三大高频失败（Table 4）**：平局/长赔系统性误校准（`22/25` 种子）、非平稳新升级球队（升班马）状态盲区（`22/25` 种子——硬编码剔除个别队伍无法跨季泛化，最稳妥对策是退回庄家赔率锚点）、以及“知道但不用”的知识-行动割裂（`9/25` 完全未用凯利资金管理、`7/25` 写出函数却未调用）。
2. **文献倾倒失效 vs 结构化量规有效（Fig. 5, pp. 16–17）**：向 Opus 4.6 一次性灌输 30+ 篇学术论文使其量规仅微升至 `29.5%` 且资金继续回撤；改用清晰评估量规与结构化约束后，专业度跳升至 `55.0%`、ROI 从 `-11.2%` 收窄至 `-0.7%`。
3. **验证集贪婪加特征样本外退化（Fig. 8, p. 31）**：在非平稳足球市场中，通过验证集贪婪向前选出的每一个增量特征，在 2022/23 样本外均导致 LogLoss 全面劣化（从 `0.9655` 恶化至 `> 0.970`）。
4. **三类模型权重泄漏分类（p. 9）**：赛果记忆（Result knowledge）、整季汇总统计记忆（Season-level stats，如单季超高场均进球或异常低平局率）与在线联网查询泄漏。

---

## 五、Ren & Susnjak (2022)：跨机构凯利指数难度分层与 SHAP 权重转移

### 5.1 凯利指数定义与 1,140 场英超难度分层（Eqs. 13–16, Tables 4–8, Figs. 5, 8, pp. 12–22）

- **样本与计算**：覆盖 `2019–2021` 三季英超 **1,140 场**、**6 家机构**（含 Pinnacle、Bet365、William Hill 等）。设某赛果在所有机构中的均值赔率为 $\overline{O}_j$，市场理论返还率基准 $F_{99}=(\sum_j 1/\overline{O}_j)^{-1}$，则第 $i$ 家机构在该赛果上的凯利指数为 $K_i = (O_i / \overline{O}_i)\,F_{99}$（即机构赔率相对市场平均赔率的超额比例，等价于低抽水/高赔倾斜程度）。

| 比赛分层 | 判别规则 | 场次（共 1,140 场） | 实测平局率区间 | 实测冷门率（Upset） | 最优 ML 准确率 | SHAP 核心特征权重 |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| **Type 1（明朗局）** | 多家机构存在 $K > 1$ | 293 场 | `16.0–21.1%` | `4–7%` | `70.0%` | 历史战绩 / Elo 特征占主导 |
| **Type 2（胶着局）** | 仅 1 家机构存在 $K > 1$ | 292 场 | `21.8–25.3%` | `17–20%` | `52.7%` | 历史特征与庄家赔率共同贡献 |
| **Type 3（高难均势局）** | 无任何机构出现 $K > 1$ | 555 场（约占半数） | `23.6–29.5%` | **`49–54%`** | `41.1%` | **历史统计几乎无用，庄家赔率预测估计全面接管**（Fig. 8, p. 21） |

- **经济回测与极小样本警示（Table 10 & Fig. 9, pp. 23–24）**：不加筛选对全部比赛下注在 6 家机构上**全数亏损**（`-4.1%` 至 `-6.7%`）；虽报告在 Pinnacle（`+1.4%`）或高置信保守筛选下可录得正回报，但 `Type 1 + 高置信 >= 70%` 三季合计仅覆盖约 **11 场**极小样本。因此本系统**严禁将高置信百分比或 $K>1$ 写成机械下注硬阈值**，仅采用其“比赛不确定性分级与串关审慎隔离”的实证发现。

---

## 六、学术原典脚注与逐字英文原句锚点

[^dmochowski_2026_profit_bias]: Dmochowski (2026), *The profit-bias identity in sports betting: bookmaker profit as the public's prediction error*, `arXiv:2609.06739v1`, PDF pp. 1, 4–13, 19–21.
    - PDF p. 1（Abstract）：*"The identity resolves the book's margin into exactly three channels: its hold, the product of its price shading and the public's lean, and the covariance between bet share and outcome. A lean is thus worthless without shading, and shading is worthless without a lean."*

[^clegg_2026_market_init]: Clegg, Song & Cartlidge (2026), *A market-initialised accelerated failure time model for in-play football forecasting*, `arXiv:2605.16066v2`, PDF pp. 1, 7, 12, 15–20.
    - PDF p. 1（Abstract）：*"A comparison with a market-implied Poisson model, a Cox process and a Bayesian birth process, all initialised from the same pre-match odds, confirms that market initialisation is the dominant driver of predictive accuracy."*
    - PDF p. 12（1X2 + Over/Under 联合消歧）：*"These additional probabilities resolve an identifiability issue: match outcome probabilities alone are consistent with many combinations of $(\lambda_H, \lambda_A)$ at different absolute scoring levels."*

[^liang_2026_auditable_llm]: Liang (2026), *From Score Matrices to Football-Aware Match-State Simulation: An Auditable LLM Harness for Exact-Score Reranking*, `arXiv:2608.05030v1`, PDF pp. 1–9.
    - PDF p. 1（Abstract）：*"Large language models (LLMs) can reason about such concepts, yet are not calibrated probability engines. We combine both components through an auditable information harness."*
    - PDF p. 5（审计边界）：*"exposing an implicit decision creates an auditable variable, but does not create calibration."*

[^grady_2026_kellybench]: Grady, Parker, Zarov, Course, Taylor & Taylor (2026), *KellyBench: A Benchmark for Long-Horizon Sequential Decision Making*, `arXiv:2604.27865v1`, PDF pp. 1–3, 9–20, 31.
    - PDF p. 1（Abstract）：*"We find that all frontier models evaluated lose money on average over the course of the season for five seeds. The best performing model achieves an average return of -8%, and many models experiencing ruin across seeds."*
    - PDF p. 3（估计误差与破产警示）：*"A predictive model that is more accurate than the public on average need not be profitable, and can lead to ruin if the edge on some bets is wrongly estimated."*

[^ren_2022_kelly_index]: Ren & Susnjak (2022), *Predicting Football Match Outcomes with eXplainable Machine Learning and the Kelly Index*, `arXiv:2211.15734v1`, PDF pp. 1, 12–24.
    - PDF p. 1（Abstract）：*"The novelty of this research lies in the utilisation of the Kelly Index to first classify matches into categories where each one denotes the different levels of predictive difficulty."*
    - PDF p. 21（高难局 SHAP 权重转移）：*"Meanwhile, in predicting the Type 3 matches, historical data appears to be inconsequential. The features based on bookmakers’ prediction estimates still have the advantage in predicting these matches."*
