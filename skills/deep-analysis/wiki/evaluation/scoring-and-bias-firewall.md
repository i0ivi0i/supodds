---
type: Concept
title: 概率预测评估、结果偏见隔离、局部与非局部评分及 26 篇学术原典总矩阵
description: 结合 Aiyer 等（2023）的医疗情景复现与 Wheatcroft（2019）的足球概率评分模拟，说明赛后先审过程再揭赛果的本地流程，并索引 26 篇论文的执行落点与原典证据。
tags:
  - forecast-evaluation
  - outcome-bias
  - proper-scoring-rules
  - ignorance-score
  - brier-score
  - rps-non-locality
  - master-provenance-matrix
status: stable
generated: {by: "antigravity/ce-work", at: "2026-11-26T06:15:00Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: aiyer_2023_outcome_bias
    resource: https://doi.org/10.5334/irsp.751
    title: "Aiyer et al. (2023) — Outcomes Affect Evaluations of Decision Quality: Replication and Extensions of Baron and Hershey’s (1988) Outcome Bias Experiment 1 (IRSP 36(1):12, PDF pp. 1–16)"
    x-authors: "Sriraj Aiyer, Hoi Ching Kam, Ka Yuk Ng, Nathaniel A. Young, Jiaxin Shi & Gilad Feldman"
    year: 2023
    usage_count: 268
  - id: wheatcroft_2019_scoring
    resource: https://arxiv.org/abs/1908.08980v1
    title: "Wheatcroft (2019) — Evaluating probabilistic forecasts of football matches: The case against the Ranked Probability Score (arXiv:1908.08980v1, PDF pp. 1–29)"
    x-authors: "Edward Wheatcroft"
    year: 2019
  - id: dimitriadis_2021_corp
    resource: https://doi.org/10.1073/pnas.2016191118
    title: "Dimitriadis, Gneiting & Jordan (2021) — Stable Reliability Diagrams for Probabilistic\
  \ Classifiers (PNAS 118(8), e2016191118, pp. 1–12, Theorem 1, Proposition 1, Tables\
  \ 1–2, Figures 1–5)"
    x-authors: "Timo Dimitriadis, Tilmann Gneiting & Alexander I. Jordan"
    year: 2021
  - id: giacomini_2006_cpa
    resource: https://doi.org/10.1111/j.1468-0262.2006.00718.x
    title: "Giacomini & White (2006) — Tests of Conditional Predictive Ability (Econometrica\
  \ 74(6), pp. 1545–1578, Theorems 1–4, Equations 1–14, Tables I–V)"
    x-authors: "Raffaella Giacomini & Halbert White"
    year: 2006
  - id: choe_2023_eprocess
    resource: https://arxiv.org/abs/2110.00115v6
    title: "Choe & Ramdas (2023) — Comparing Sequential Forecasters (Operations Research / arXiv:2110.00115v6,\
  \ pp. 1–61, Theorems 1–3, Equations 1–26, Tables 1–6, Figures 1–14)"
    x-authors: "Yo Joong Choe & Aaditya Ramdas"
    year: 2023
  - id: hewamalage_2023_pitfalls
    resource: https://doi.org/10.1007/s10618-022-00894-5
    title: "Hewamalage, Ackermann & Bergmeir (2023) — Forecast evaluation for data scientists: common pitfalls and best practices (Data Mining and Knowledge Discovery 37, pp. 788–832, PDF pp. 1–45)"
    x-authors: "Hansika Hewamalage, Klaus Ackermann & Christoph Bergmeir"
    year: 2023
  - id: wilkens_2026_rolling
    resource: https://doi.org/10.1177/22150218261416681
    title: "Wilkens (2026) — Can simple models predict football — and beat the odds? Lessons from the German Bundesliga (Journal of Sports Analytics, PDF pp. 1–18)"
    x-authors: "Sascha Wilkens"
    year: 2026
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER Working Paper 9422, December 2002)"
    x-authors: "Steven D. Levitt"
    year: 2002
  - id: andrikogiannopoulou_2011_bias
    resource: https://crete.aueb.gr/2012/papers/papers%20more%20recent/Andrikogiannopoulou.pdf
    title: "Andrikogiannopoulou & Papakonstantinou (2011) — Market Efficiency and Behavioral\
  \ Biases in the Sports Betting Market (AUEB Working Paper PDF, pp. 1–33, Tables 1–8)"
    x-authors: "Angie Andrikogiannopoulou & Filippos Papakonstantinou"
    year: 2011
  - id: feng_2017_goals
    resource: https://arxiv.org/abs/1604.03614v5
    title: "Feng, Polson & Xu (2017) — Premier League Markets: Bayesian Implied Volatility and\
  \ Dynamic Goal Distributions (arXiv:1604.03614v5, pp. 1–24, Tables 1–2, Figures\
  \ 1–6)"
    x-authors: "Guanhao Feng, Nicholas Polson & Jianeng Xu"
    year: 2017
  - id: kaunitz_2017_mispricing
    resource: https://arxiv.org/abs/1710.02824
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers (arXiv:1710.02824v2,\
  \ pp. 1–30, Table 1, Figures 1–6)"
    x-authors: "Lisandro Kaunitz, Shenjun Zhong & Javier Kreiner"
    year: 2017
  - id: egidi_2018_bayesian_odds
    resource: https://arxiv.org/abs/1802.08848
    title: "Egidi, Pauli & Torelli (2018) — Combining Historical Data and Bookmakers' Odds in\
  \ Modelling Football Scores (arXiv:1802.08848, pp. 1–31, Tables 1–3, Figures 1–10)"
    x-authors: "Leonardo Egidi, Francesco Pauli & Nicola Torelli"
    year: 2018
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2003.09384
    title: "Constantinou (2022) — Investigating the Efficiency of the Asian Handicap Football\
  \ Betting Market with Ratings and Bayesian Networks (arXiv:2003.09384, pp. 1–30,\
  \ Tables 1–15)"
    x-authors: "Anthony C. Constantinou"
    year: 2022
  - id: hegarty_whelan_2023
    resource: https://mpra.ub.uni-muenchen.de/116925/
    title: "Hegarty & Whelan (2023) — Forecasting Soccer Matches With Betting Odds: A Tale of\
  \ Two Markets (MPRA 116925, pp. 1–31, Tables 1–7, Figures 1–7)"
    x-authors: "Tadgh Hegarty & Karl Whelan"
    year: 2023
  - id: mandadapu_2024_ml_odds
    resource: https://arxiv.org/abs/2403.16282
    title: "Mandadapu (2024) — The Evolution of Football Betting: A Machine Learning Approach\
  \ to Match Outcome Forecasting and Bookmaker Odds Estimation (arXiv:2403.16282,\
  \ pp. 1–10, Tables I–X)"
    x-authors: "Purnachandra Mandadapu"
    year: 2024
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macri Demartino, Egidi & Torelli (2025) — Bayesian Time-Weighted Dynamic Models for\
  \ Football Match Prediction (arXiv:2508.05891, pp. 1–26, Tables 1–7, Figures 1–8)"
    x-authors: "Roberto Macrì-Demartino, Leonardo Egidi & Nicola Torelli"
    year: 2025
  - id: bundesliga_2025_odds_info
    resource: https://arxiv.org/abs/2505.21275v1
    title: "Winkelmann & Deutscher (2025) — Do Betting Markets Sense a Goal Coming? High-Frequency\
  \ Odds Information Content and Match Prediction (arXiv:2505.21275v1, pp. 1–26, Tables\
  \ 1–8)"
    x-authors: "David Winkelmann & Christian Deutscher"
    year: 2025
  - id: goto_2026_oo_epc
    resource: https://arxiv.org/abs/2604.17194
    title: "Goto (2026) — Odds-Only Equal-Profitability Confidence (OO-EPC) De-Vigging Model\
  \ (arXiv:2604.17194, pp. 1–16, Tables 1–4)"
    x-authors: "Kaito Goto, Naoya Takeishi & Takehisa Yairi"
    year: 2026
  - id: winkelmann_2026_anomaly
    resource: https://arxiv.org/abs/2605.30209v2
    title: "Winkelmann, Vienken, Deutscher & Langrock (2026) — Integrity at Stake: Statistical\
  \ Detection of Anomalous In-Play Betting in Football (arXiv:2605.30209v2, pp. 1–39, Tables\
  \ 1–5)"
    x-authors: "David Winkelmann, Maya Vienken, Christian Deutscher & Roland Langrock"
    year: 2026
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 以单场完场比分倒推赛前推演质量或因单场冷门增设一票否决死尺子
    why: 以事后赛果倒推赛前过程属于结果偏见。Aiyer 等（2023，PDF pp. 5–8）在医疗情景中检验了这一偏见。
    instead: "【本地策略】揭比分前按赛前信息集和认知契约卡核对反证。新假设须有至少 3 次同类独立复现后立项，再以提出后触发的样本外比赛送入市场先验贝叶斯/e-进程体检（[bayesian-updating-and-eprocess-tracker](bayesian-updating-and-eprocess-tracker.md)）；这些是研究流程证据，不是单场比分或单项评分的一票否决，也不自动批准战法（参见 [corp-calibration-decomposition](corp-calibration-decomposition.md) 与 [rolling-validation-anti-leakage](rolling-validation-anti-leakage.md)）。"
  - term: 使用非局部的排序概率评分（RPS）评估足球三分类概率预测并掩盖尾部失准
    why: Wheatcroft（2019，PDF pp. 6–10）区分局部评分和非局部评分。单场 RPS 同时受未发生类别的分配影响，其排序可与 IGN 不同。
    instead: "并用局部的对数无知度评分（IGN）与非局部的多分类 Brier 分数，并送入 [corp-calibration-decomposition](corp-calibration-decomposition.md)\
  \ 执行 PAV 保序分解。"
  - term: 拿提出假设当天的旧比赛或已知赛果回填待验证表支持票
    why: 事后挑选有利样本（Cherry-picking）或混入样本内已知赛果会造成严重的前视偏差（Look-ahead Data Leakage，Hewamalage 2023）。
    instead: "【本地策略】计入待验证表的样本均须来自假设提出之后开球的全新样本外比赛，并遵循 [regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md)\
  \ 与 [rolling-validation-anti-leakage](rolling-validation-anti-leakage.md)\
  \ 的滚动验证规范。"
---

# 概率预测评估、结果偏见隔离、局部与非局部评分及 26 篇学术原典总矩阵

> 本卡为推演第 9–10 步的概率冻结、赛后复盘步骤 1.5 的过程盲审，以及步骤 3.6、4b、4.6 的评分、残差与样本外审计提供方法背景。26 篇论文总矩阵入口见 §4.2。

---

> **领域说明与本地策略分离**：下文有限样本数字保留为既有项目验证口径的解释与算例，不是 OKF、CPA 或 e-进程论文规定的统一门槛；实际状态转移、复核与记录由维护工位负责。知识卡不触发自动晋升、续期或删除。

## 一、核心理念与做市商精算机理

### 1.1 结果偏见与医疗情景复现（Aiyer 等，2023）

Aiyer、Kam、Ng、Young、Shi 与 Feldman 预注册复现并扩展了 Baron 和 Hershey（1988）的实验 1。研究经 CloudResearch 招募 Amazon Mechanical Turk 参与者，排除后主样本为 $N=692$。论文把原来的被试内设计改为被试间设计，随机分配到「医生／患者作决定」与「手术成功／失败」交叉形成的四组。各组面对同一冠状动脉搭桥手术情景，题面给出的手术死亡风险为 8%（PDF pp. 4–6，表 4–5）。[^aiyer_2023_outcome_bias]

成功组对同一手术决定的整体评价高于失败组。即便在自述评价时不应考虑结果的参与者中，仍观察到结果偏见。论文还测量了结果重要性、感知责任与社会规范（PDF pp. 7–12）。[^aiyer_2023_outcome_bias]

**【本地策略】** 先按赛前信息与冻结的契约卡核对反证，再揭晓赛果、计算概率评分。医疗实验为隔离结果信息提供动机，足球审计流程见 §4.1。

### 1.2 足球概率评分比较（Wheatcroft，2019）

Wheatcroft 的 2019 年预印本区分期望评分与一次结果的评分。表 1 复列 Constantinou 与 Fenton 的五场假想比赛，表 2 为图 1–2 的配色。若不知道生成结果的分布，一次赛果的得分无法确立哪种评分规则普遍更好（PDF pp. 7–12）。[^wheatcroft_2019_scoring]

模拟一从假想比赛的候选分布重复生成结果。模拟二以历史赔率构造候选分布，再抽样生成赛果与不完美的对照预测，表 3 列示英格兰五级联赛数据。两项实验比较有限样本中辨认真实生成分布的能力。IGN 总体表现优于 RPS 和 Brier，Brier 相对 RPS 的优势较小。作者把结论限定于该模拟设计，并指出不同评分对各类不完美预测的偏好仍需研究（PDF pp. 15–26）。[^wheatcroft_2019_scoring]

### 1.3 评估与审计知识域的四卡模块化拓扑（Unit U5 架构总览）

遵循全系统“超高内聚 / 零耦合 / 唯一真相源（SSOT）”准则，概率预测评估与赛后复盘审计的 7 篇核心顶刊被精确解耦为 4 张原子概念卡：
- **[scoring-and-bias-firewall](scoring-and-bias-firewall.md)（本卡）**：Aiyer 等的医疗结果偏见证据、本地过程盲审、Wheatcroft 的评分比较与 26 篇论文总矩阵。
- **[corp-calibration-decomposition](corp-calibration-decomposition.md)**：执掌 **Dimitriadis, Gneiting & Jordan (2021)** PAV 相邻违背者合并保序回归、CORP 可靠性图、`MCB - DSC + UNC` 精确零残差分解，以及 Mincer-Zarnowitz (1969) 残差正交性四分类映射（`Noise / Gap-1 / Gap-2 / Gap-3`）[^dimitriadis_2021_corp]；
- **[regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md)**：执掌 **Giacomini & White (2006)** 有限滚动窗口条件预测能力检验（CPA Test $T_m$）与两步实时预测选择规则，以及 **Choe & Ramdas (2023)** 博弈论经验伯恩斯坦置信序列（EB CS）与随时有效电子过程（Anytime-Valid e-Processes $E_t$）[^giacomini_2006_cpa][^choe_2023_eprocess]；
- **[rolling-validation-anti-leakage](rolling-validation-anti-leakage.md)**：Hewamalage 等的防泄漏与评估方法、Wilkens 的德甲 11 赛季滚动验证，以及本地候选假设治理。[^hewamalage_2023_pitfalls][^wilkens_2026_rolling]

---

## 二、数学模型、定理与核心公式推导

### 2.1 恰当评分规则与三种评分函数（Wheatcroft，2019）

设 $\mathbf p=(p_H,p_D,p_A)$ 为和为 1 的预测分布，$\mathbf e$ 为胜、平、负类别的 one-hot 结果向量。以下损失越低越好；恰当性指真实分布 $\mathbf q$ 使期望损失最优，严格恰当性要求最优分布唯一。原 PDF p. 6 式（1）–（3）中的 Brier 与 RPS 均未除以类别数；此处 RPS 明确采用本地 $1/(r-1)$ 归一化，因此固定类别数下只差常数倍，数值不能与论文原表直接比较。[^wheatcroft_2019_scoring]

- **Brier（原式 1）**：$\operatorname{BS}(\mathbf p,\mathbf e)=\sum_j(p_j-e_j)^2$。
- **RPS（【本地归一化口径】）**：$\operatorname{RPS}(\mathbf p,\mathbf e)=\frac{1}{r-1}\sum_{k=1}^{r-1}(\sum_{j=1}^k(p_j-e_j))^2$，类别按序排列，$r$ 为类别数；Wheatcroft 原式没有前面的 $1/(r-1)$。
- **IGN（原式 3）**：$\operatorname{IGN}(\mathbf p, y)=-\log_2 p_y$，其中 $y$ 是实际赛果，单位为比特。

### 2.2 局部性与足球三项 RPS 的展开

IGN 只看实际赛果的预测概率。Brier 和 RPS 一般还取决于未发生类别如何分配概率。原文在其讨论的有限分类设定下引用既有结果，指出 IGN 兼具恰当性和局部性（PDF pp. 6–7、25）。[^wheatcroft_2019_scoring]

将本地归一化 RPS 代入胜、平、负三项，可得 $\operatorname{RPS}=\big[(p_H-e_H)^2+(p_A-e_A)^2\big]/2$，因为 $p_H+p_D=1-p_A$。平局项没有单独列出，但平局概率仍由两端概率共同确定，平局实现时两端指示值均为零。此展开只使用概率和为 1 的约束，不改变恰当性或局部性分类。[^wheatcroft_2019_scoring]

### 2.3 相对 IGN 的解释

同批赛果上两套预测的相对 IGN 可用比特解释。若定义 $\Delta=\overline{\mathrm{IGN}}_B-\overline{\mathrm{IGN}}_A$，则 $2^\Delta$ 是 A 相对 B 对实际发生结果所赋概率比的几何平均（PDF pp. 14–15）。[^wheatcroft_2019_scoring]

### 2.4 医疗情景的测量与效应量（Aiyer 等，2023）

研究以七点量表（−3 至 +3）测量决策质量。两因素被试间 ANOVA 的结果主效应为 $F(1,688)=152.37$、$p<.001$、Cohen $f=.47$。按决策者分组的 Welch 检验中，成功组相对失败组的 Cohen $d$ 为医生 $1.10$（95% CI $[.94,1.26]$）、患者 $.77$（95% CI $[.62,.93]$）。自述不应考虑结果的子组效应为 $d=.64$（95% CI $[.21,1.08]$）。复现与原研究方向一致，两种设计的效应量应谨慎比较（PDF pp. 5–8，表 4–7）。[^aiyer_2023_outcome_bias]

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 表格、图示和对应页码见同源证据子卡。
> - **Aiyer 等（2023）表 1–7、图 1–4 与 Wheatcroft（2019）表 1–3、图 1–7**：[aiyer-2023-wheatcroft-2019-tables](aiyer-2023-wheatcroft-2019-tables.md)

## 四、定价应用与事后审计

### 4.1 赛前十步推演与赛后复盘的硬性执行动作

1. **赛前推演第 9–10 步（点概率冻结与反证条件前置封存）**：
   - 在生成 `赛前判断记录` 认知契约卡时，冻结三项去水点概率 `市场去水概率` 与最终主观修正概率 `最终判断概率`（满足 $\sum p_k=1$），并记录**第 ④ 项【可推翻反证与改变条件（Falsifier）】**。**【假设数值算例】**：若临盘平博去水主胜低于 $48.0\%$ 且亚盘退至平半高水，则重查主胜逻辑；此数字不是通用阈值。
2. **【本地策略】赛后复盘步骤 1.5（结果偏见防火墙）**：
   - 复盘启动时，**严禁先看比赛完场比分**！必须第一步仅凭赛前终盘数据核对契约卡第 ④ 项反证是否触发，先打出过程合规标记（`[反证未触发·过程合规]` 或 `[反证已触发·执拗死扛]`），第二步才允许揭晓完场比分计算残差。
3. **赛后复盘步骤 3.6 & 4b & 4.6（评分分解与样本外演化）**：
   - 同步计算每场比赛的 **多分类 Brier 分数**与 **对数无知度评分（IGN）**（废除单一 RPS 崇拜），送入 [corp-calibration-decomposition](corp-calibration-decomposition.md) 执行 PAV 保序分解，按 [regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md) 与 [rolling-validation-anti-leakage](rolling-validation-anti-leakage.md) 执行滚动窗口与随时有效序贯检验。

---

### 4.2 26 篇顶刊学术原典全量执行落点、物理页码与英文原句总矩阵

> 26 篇论文的执行落点和来源锚点见 [nineteen-papers-execution-matrix](nineteen-papers-execution-matrix.md)（保留历史文件名防断链），供赛后复盘步骤 8.5 与学术审计查阅。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **禁止拿单场无知度评分（IGN）或 Brier 分的高低替代过程盲审（Anti-Single-Match-Score-Worship）**：
   Wheatcroft 比较的是重复结果下的平均评分。单场 IGN 取实际赛果的概率。**【假设数值算例】**：实际打平且预测平局概率为 $30\%$ 时，IGN 为 $-\log_2(0.30)\approx1.737$ 比特；分胜负时则取胜方的预测概率（PDF pp. 6、14–16）。过程盲审和样本层面的校准分别记录。校准方法见 [corp-calibration-decomposition](corp-calibration-decomposition.md)。[^wheatcroft_2019_scoring]
2. **对数无知度评分（IGN）的零概率边界与本地概率下限**：
   $\lim_{p_y\to0}(-\log_2p_y)=+\infty$，所以零概率会令已发生结果的 IGN 无穷大。**【本地策略】** 若采用尾部下限 $\epsilon=0.01$，对三项已归一化概率使用 $p'_j=\epsilon+(1-3\epsilon)p_j$，则 $\sum_jp'_j=1$ 且各项不低于 $\epsilon$；这是本地平滑选择，不是 Wheatcroft 的评分定理或足球随机性的数学结论。
3. **关联概念与战法路由**：
   - 欧指 OO-EPC 去水与跨流派合谋算子：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)[^goto_2026_oo_epc]
   - 全周期赔率时序动力学与极值回吐率：[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)[^bundesliga_2025_odds_info][^winkelmann_2026_anomaly]
   - 欧亚 7 级公允折算标尺与去泡沫/弃守辨析：[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]
   - 五大盘口层级与总进球/净胜球几何互锁：[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)
   - 做市商主动持仓剥削与散户热手/赌徒谬误：[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)[^levitt_2004_bookmaker][^andrikogiannopoulou_2011_bias]
   - 多庄家群体智慧共识与离群错价套利：[consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)[^kaunitz_2017_mispricing][^mandadapu_2024_ml_odds]
   - 非齐次动态进球过程与层次贝叶斯 Skellam 耦合：[goal-processes-skellam](../features/goal-processes-skellam.md)[^feng_2017_goals][^egidi_2018_bayesian_odds]
   - 贝叶斯时间加权动态模型与首发确认窗口：[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)[^macri_2025_dynamic]
   - CORP 保序回归可靠性图与 `MCB - DSC + UNC` 分解：[corp-calibration-decomposition](corp-calibration-decomposition.md)[^dimitriadis_2021_corp]
   - 条件预测能力检验（CPA）与随时有效序贯 e-进程：[regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md)[^giacomini_2006_cpa][^choe_2023_eprocess]
   - 预测评估反模式防线与德甲多赛季滚动样本外验证：[rolling-validation-anti-leakage](rolling-validation-anti-leakage.md)[^hewamalage_2023_pitfalls][^wilkens_2026_rolling]

---

## 六、学术原典脚注与物理页码原句锚点

[^aiyer_2023_outcome_bias]: Aiyer、Kam、Ng、Young、Shi 与 Feldman（2023），DOI 10.5334/irsp.751。PDF pp. 4–6 招募、实验设计和量表，pp. 7–8 主分析与效应量，pp. 8–12 扩展测量与讨论。见 [aiyer-2023-wheatcroft-2019-tables](aiyer-2023-wheatcroft-2019-tables.md)。
[^wheatcroft_2019_scoring]: Wheatcroft（2019），arXiv:1908.08980v1。PDF pp. 6–7 评分与局部性，pp. 8、10、26 表 1–3，pp. 16–25 两项模拟与讨论。见 [aiyer-2023-wheatcroft-2019-tables](aiyer-2023-wheatcroft-2019-tables.md)。
[^dimitriadis_2021_corp]: Dimitriadis, Gneiting & Jordan (2021), *Stable reliability diagrams* (`doi:10.1073/pnas.2016191118`); 详见 [corp-calibration-decomposition](corp-calibration-decomposition.md)。
[^giacomini_2006_cpa]: Giacomini & White (2006), *Tests of Conditional Predictive Ability* (`doi:10.1111/j.1468-0262.2006.00718.x`); 详见 [regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md)。
[^choe_2023_eprocess]: Choe & Ramdas (2023), *Comparing sequential forecasters* ([arXiv:2110.00115v6](https://arxiv.org/abs/2110.00115v6)); 详见 [regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md)。
[^hewamalage_2023_pitfalls]: Hewamalage、Ackermann 与 Bergmeir（2023），DOI 10.1007/s10618-022-00894-5。见 [rolling-validation-anti-leakage](rolling-validation-anti-leakage.md)。
[^wilkens_2026_rolling]: Wilkens（2026），DOI 10.1177/22150218261416681。见 [rolling-validation-anti-leakage](rolling-validation-anti-leakage.md)。
[^levitt_2004_bookmaker]: Levitt (2004), *NBER w9422*; 详见 [bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)。
[^andrikogiannopoulou_2011_bias]: Andrikogiannopoulou & Papakonstantinou (2011), *AUEB Working Paper PDF*; 详见 [bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)。
[^feng_2017_goals]: Feng, Polson & Xu (2017), *arXiv:1604.03614v5*; 详见 [goal-processes-skellam](../features/goal-processes-skellam.md)。
[^kaunitz_2017_mispricing]: Kaunitz, Zhong & Kreiner (2017), *arXiv:1710.02824*; 详见 [consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)。
[^egidi_2018_bayesian_odds]: Egidi, Pauli & Torelli (2018), *arXiv:1802.08848*; 详见 [goal-processes-skellam](../features/goal-processes-skellam.md)。
[^constantinou_2022_ah_1x2]: Constantinou (2022), *arXiv:2003.09384*; 详见 [asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)。
[^hegarty_whelan_2023]: Hegarty & Whelan (2023), *MPRA 116925*; 详见 [asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)。
[^mandadapu_2024_ml_odds]: Mandadapu (2024), *arXiv:2403.16282*; 详见 [consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)。
[^macri_2025_dynamic]: Macri Demartino, Egidi & Torelli (2025), *arXiv:2508.05891*; 详见 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)。
[^bundesliga_2025_odds_info]: Winkelmann & Deutscher (2025), *arXiv:2505.21275v1*; 详见 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)。
[^goto_2026_oo_epc]: Goto (2026), *arXiv:2604.17194*; 详见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md)。
[^winkelmann_2026_anomaly]: Winkelmann et al. (2026), *Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football*, arXiv:2605.30209v2, pp. 1–39, Tables 1–5; 详见 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)。
