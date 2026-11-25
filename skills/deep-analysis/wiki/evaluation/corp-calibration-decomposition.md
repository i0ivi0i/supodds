---
type: Concept
title: CORP 保序回归可靠性图、PAV 相邻违背者合并算法与 MCB-DSC-UNC 精确分解
description: 二元预测的 CORP 可靠性图、PAV 保序回归、MCB - DSC + UNC 分解与足球复盘的本地应用。
tags:
  - corp-reliability-diagram
  - pav-algorithm
  - isotonic-regression
  - mcb-dsc-unc
  - chernoff-distribution
  - mincer-zarnowitz
status: stable
generated: {by: "antigravity/ce-work", at: "2026-11-25T11:45:00Z"}


verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: dimitriadis_2021_corp
    resource: https://doi.org/10.1073/pnas.2016191118
    title: "Stable reliability diagrams for probabilistic classifiers (PNAS 118(8), e2016191118)"


    x-authors: "Timo Dimitriadis, Tilmann Gneiting & Alexander I. Jordan"
    year: 2021
    usage_count: 268
  - id: wheatcroft_2019_scoring
    resource: https://arxiv.org/abs/1908.08980v1
    title: "Wheatcroft (2019) — Evaluating Probabilistic Forecasts of Football Matches: The Case\
  \ Against the Ranked Probability Score (JQAS, doi:10.1515/jqas-2019-0089, pp. 1–16)"
    x-authors: "Edward Wheatcroft"
    year: 2019
  - id: goto_2026_oo_epc
    resource: https://arxiv.org/abs/2604.17194
    title: "Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models (arXiv:2604.17194v1)"

    x-authors: "Kaito Goto, Naoya Takeishi & Takehisa Yairi"
    year: 2026
  - id: kaplun_2025_multimarket_devig
    resource: https://doi.org/10.3390/math13243976
    title: "Domain-Driven Identification of Football Probabilities (Mathematics 2025, 13, 3976, pp. 1–22, Figure 1)"
    x-authors: "Artur Karimov, Aleksandr Koshkin, Dmitrii Kaplun & Denis Butusov"
    year: 2025
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 【本地策略】以人工设置的分箱作为校准审计的唯一依据
    why: 原文图 2 显示，同一组 EMOS 预测用 9、10 或 11 个等宽箱可产生不同图形（PDF 第 3–4 页）。
    instead: "用 CORP 进行校准审计，以 PAV 重校准值和边际事件频率为基准进行评分分解。"
  - term: 【本地策略】因一场比赛未打出预测为 30% 的平局就判模型失准
    why: 【假设数值算例】若平局概率为 30%，分出胜负的概率为 70%，单场赛果不足以识别系统偏差。
    instead: "按同类盘口积累冻结预测并检查一致性带，结合 [预测评分与偏差审计](scoring-and-bias-firewall.md)\
  \ 执行分组审计。"
  - term: 【本地策略】混淆误校准和区分度不足
    why: MCB 衡量原预测与重校准结果的评分差，DSC 衡量常数基准与重校准结果的评分差，不能从分解项唯一反推盘口错因。
    instead: "结合第 2.5 节诊断线索和 [滚动验证与反泄漏](rolling-validation-anti-leakage.md)\
  \ 执行样本外验证，再归因。"

---

# CORP 保序回归可靠性图、PAV 相邻违背者合并算法与 MCB-DSC-UNC 精确分解

> CORP 是二元概率预测的校准与评分分解框架。论文的方法见 PDF 第 3–7 页及附录 C（第 8–9 页），实证读 [证据子卡](dimitriadis-2021-tables.md)。[^dimitriadis_2021_corp] **【本地策略】** 本系统将该框架用于赛前第 9 步及赛后审计步骤 3.6 和 4b。

---

## 一、核心理念与做市商精算机理

### 1.1 传统人工分箱可靠性图的分箱敏感性与适用边界

可靠性图比较预测概率 $x$ 与条件事件概率 $\mathbb{P}(Y=1\mid X=x)$。传统方法在指定的分箱内估算事件频率，详见 PDF 第 1–2 页。[^dimitriadis_2021_corp]

论文讨论了人工分箱带来的估计问题。固定箱数与边界会影响图形；该文没有给出对所有预测分布都统一最优的固定箱数规则。[^dimitriadis_2021_corp]
1. **分箱敏感性**。
   同一尼亚美 EMOS 样本的 9、10、11 个等宽箱产生不同图形（图 2A–C，PDF 第 3–4 页）。10 箱图中的尖峰说明稀疏箱容易造成波动。在 359,035 场、318.2 万注足球大样本上，Kaplun & Butusov (2025, Section 3.1, Figure 1) 同样证实：当分位箱数量在 20 至 120 间变动时，传统 ECE 数值与各去水方法排名出现明显交叉震荡，必须改以严格局部恰当评分与自适应分箱核验（实证图见 [kaplun-2025-zou-2020-tables](kaplun-2025-zou-2020-tables.md)）。[^kaplun_2025_multimarket_devig]
2. **分解的适用边界**。
   论文第 5 页指出，经典 Murphy Brier 分解在离散口径下精确，不能径直套用到连续预测的任意分箱。原表 1（第 7 页）是二元评分规则表。
3. **抽样不确定性**。
   CORP 用一致性带判断在完全校准的假设下观察到的偏离是否罕见（PDF 第 4 页）。**【假设数值算例】** 20 场均报 30% 平局、实际平 4 场，单凭这个差额不足以判为系统误校准。

### 1.2 CORP 的一致性（Consistent）、自适应分箱与可复现性（Reproducible）

为减少人工选择箱数与边界带来的不稳定性，Dimitriadis, Gneiting & Jordan (2021, pp. 2–6) 提出了 **CORP（Consistent, Optimally Binned, and Reproducible）** 可靠性图与评分分解框架[^dimitriadis_2021_corp]：
- **保序回归**。以 PAV 估计单调非减的条件事件概率，相同拟合值构成水平分段，原文在各个不同预测值之间线性插值（PDF 第 3–4 页）。
- **可复现**。PAV 自适应确定分箱，无须手工指定箱数或边界。
- **有限样本最优性**。在单调约束下，PAV 解适用于恰当评分规则。严格恰当性与非严格恰当性应区分（PDF 第 3–4、7 页）。
- **精确分解**。采用 PAV 重校准和边际事件频率基准时，$\bar{S}=\text{MCB}-\text{DSC}+\text{UNC}$，且恰当评分规则下 MCB、DSC 非负（PDF 第 6 页式 [2]–[3]，第 9 页定理 1）。[^dimitriadis_2021_corp]

---

## 二、数学模型、定理与核心公式推导

### 2.1 PAV 相邻违背者合并算法（Pool-Adjacent-Violators Algorithm）与保序重校准

按原预测概率升序整理二元事件样本。**【本地策略】** 足球胜平负分别按一对其余事件做边缘审计。
$$0 \le x_1 \le x_2 \le \dots \le x_n \le 1 \tag{1}$$
对应观测为 $y_i\in\{0,1\}$。相同原预测值须共用一个拟合概率，可先合并为按样本量加权的初始块。

1. **保序最小二乘**（PDF 第 3–4 页，本卡式（2）为展开写法）。
   寻找一个单调非减的校准后概率序列 $\hat{\mathbf{c}} = (\hat{c}_1, \dots, \hat{c}_n) \in [0, 1]^n$，最小化经验二次损失：
   $$\hat{\mathbf{c}} = \arg\min_{(c_1, \dots, c_n) \in [0, 1]^n} \sum_{i=1}^{n} (c_i - y_i)^2 \quad \text{subject to} \quad c_1 \le c_2 \le \dots \le c_n, \quad (x_i=x_j \implies c_i=c_j)\;\forall i,j \tag{2}$$

2. **PAV 算法的 $O(n)$ 精确递推步骤（Pool-Adjacent-Violators Exact Procedure）**：
   - **初始化**。将同一预测值的观测置于同一初始块，权重为样本数，块值为事件频率。
   - **相邻违背检测与池化合并（Iterative Pooling of Adjacent Violators）**：从左向右扫描当前分箱序列 $(B_1, B_2, \dots, B_M)$。一旦发现任意相邻两个分箱出现**单调性违背（Violation）**——即左侧较低预测概率分箱的实际命中率反而高于右侧较高预测概率分箱：
     $$\bar{y}_{B_k} > \bar{y}_{B_{k+1}} \tag{3}$$
     立即将 $B_k$ 与 $B_{k+1}$ **合并（Pool）**为一个新的合并分箱 $B_k^{\text{new}} = B_k \cup B_{k+1}$，更新其权重与加权经验频率：
     $$w_k^{\text{new}} = w_k + w_{k+1}, \qquad \bar{y}_{B_k^{\text{new}}} = \frac{w_k \bar{y}_{B_k} + w_{k+1} \bar{y}_{B_{k+1}}}{w_k + w_{k+1}} = \frac{1}{|B_k^{\text{new}}|} \sum_{i \in B_k^{\text{new}}} y_i \tag{4}$$
   - **回溯与收敛**。合并后向左检查新的相邻违背，直到块值非递减。为列出对应的最大水平段，可将相邻同值块继续合并。
     $$0 \le \bar{y}_{B_1^*} \le \bar{y}_{B_2^*} \le \dots \le \bar{y}_{B_{M^*}^*} \le 1 \tag{5}$$
   - **绘图**。块内样本的拟合值为事件频率。论文在相邻的不同原预测值之间作线性插值（PDF 第 4 页）。[^dimitriadis_2021_corp]

---

### 2.2 全恰当评分规则下的保序最优性（Universal Optimality under Proper Scoring Rules）

**PAV 最优性**见 PDF 第 3–4 页及第 7 页的讨论。
在保序约束下，平方损失给出的 PAV 解也能使恰当评分规则的经验损失最小。相同预测值须有相同拟合值。
$$\hat{\mathbf{c}} \in \arg\min_{\substack{0 \le c_1 \le c_2 \le \dots \le c_n \le 1 \\ x_i=x_j \implies c_i=c_j\;\forall i,j}} \frac{1}{n} \sum_{i=1}^{n} S(c_i, y_i) \tag{6}$$
严格恰当规则下可用同一 PAV 拟合值；非严格恰当规则下，也可能有其他最优解。原表 1 使用对数评分 $-y\log x-(1-y)\log(1-x)$。

**依据**。
论文第 3 页援引 Barlow 等人的定理 1.10。Dimitriadis 等人的第 9 页定理 1 则给出评分分解的性质。[^dimitriadis_2021_corp]

---

### 2.3 Theorem 1（原文）：CORP `MCB - DSC + UNC` 精确零残差分解与严格非负定理

原文为附录 C 的 Theorem 1（PDF 第 9 页）；公式依据见 PDF 第 5 页式 [1]、第 6 页式 [2]–[3]。记原预测为 $x_i$，PAV 重校准概率为 $\hat c_i$，边际频率为 $\bar y=n^{-1}\sum_i y_i$。
$$\bar{S} = \frac{1}{n}\sum_{i=1}^n S(x_i, y_i), \qquad \bar{S}_{\text{rc}} = \frac{1}{n}\sum_{i=1}^n S(\hat{c}_i, y_i), \qquad \bar{S}_{\text{mg}} = \frac{1}{n}\sum_{i=1}^n S(\bar{y}, y_i) \tag{7}$$

**CORP 精确分解与非负性**（PDF 第 6 页及附录 C 第 9 页定理 1）。[^dimitriadis_2021_corp]
对于任意恰当评分规则 $S$，定义：
1. **误校准偏差（Miscalibration, $\text{MCB}$）**：原始预测得分与 PAV 保序重校准得分之差：
   $$\text{MCB} = \bar{S} - \bar{S}_{\text{rc}} = \frac{1}{n}\sum_{i=1}^n \Big(S(x_i, y_i) - S(\hat{c}_i, y_i)\Big) \tag{8a}$$
2. **区分度增益（Discrimination, $\text{DSC}$）**：边际常数基准得分与 PAV 保序重校准得分之差：
   $$\text{DSC} = \bar{S}_{\text{mg}} - \bar{S}_{\text{rc}} = \frac{1}{n}\sum_{i=1}^n \Big(S(\bar{y}, y_i) - S(\hat{c}_i, y_i)\Big) \tag{8b}$$
3. **固有不确定性（Uncertainty, $\text{UNC}$）**。边际常数基准得分，仅依赖事件频率和所用评分规则。
   $$\text{UNC} = \bar{S}_{\text{mg}} = \frac{1}{n}\sum_{i=1}^n S(\bar{y}, y_i) \tag{8c}$$
则恒有**零残差精确分解恒等式**：
$$\bar{S} = \text{MCB} - \text{DSC} + \text{UNC} \tag{9}$$
且满足以下两条严格数学保证：
- **非负性**。$\text{MCB} \ge 0$ 且 $\text{DSC} \ge 0$。
- **零值条件**。原预测对各预测值的经验事件频率已校准时，MCB 为零。重校准预测为常数时，DSC 为零。若评分严格恰当，对应的逆命题也成立。论文定理 2 讨论 Brier 下 CORP 与经典分解相合的条件（第 9 页）。[^dimitriadis_2021_corp]

#### 2.3.1 在 Brier Score 与对数无知度评分（Ignorance Score）下的显式闭式公式

以下是按本文评分定义展开的公式。**【本地策略】** 本系统采用 Brier 与以 2 为底的对数损失。
1. **二次 Brier Score（$S(x, y) = (x - y)^2$）下的 CORP 闭式分解**：
   利用 PAV 分箱内 $\sum_{i \in B_k^*} (y_i - \hat{c}_i) = 0$ 的正交性质，可得：
   $$\text{MCB}_{\text{Brier}} = \frac{1}{n}\sum_{i=1}^n \Big[(x_i - y_i)^2 - (\hat{c}_i - y_i)^2\Big], \qquad \text{DSC}_{\text{Brier}} = \frac{1}{n}\sum_{i=1}^n (\hat{c}_i - \bar{y})^2, \qquad \text{UNC}_{\text{Brier}} = \bar{y}(1 - \bar{y}) \tag{10}$$
   **【本地策略】** 胜平负 Brier 分数按三个一对其余二元评分相加，因此三端分解各项也可相加。
2. **对数无知度评分（Ignorance Score，$S(x, y) = -y\log_2 x - (1-y)\log_2(1-x)$）下的 CORP 闭式分解**：
   PAV 分块均值可用于化简 DSC；MCB 保留逐场原始损失与重校准损失之差，因为原始预测可能在同一 PAV 块内变化。
   $$\text{MCB}_{\text{IGN}}=\frac{1}{n}\sum_i [S(x_i,y_i)-S(\hat c_i,y_i)],\quad \text{DSC}_{\text{IGN}}=\frac{1}{n}\sum_i D_{\mathrm{KL},2}(\mathrm{Bern}(\hat c_i)\,\|\,\mathrm{Bern}(\bar y)),\quad \text{UNC}_{\text{IGN}}=H_2(\bar y)\tag{11}$$
   其中 $H_2$ 为二元熵，$D_{\mathrm{KL},2}$ 使用以 2 为底的对数。

   Wheatcroft（2019）PDF 第 6 页定义多类别 Brier、RPS 与 IGN 评分，并指出不同恰当评分规则可能对不完美预测给出不同排序；此处仅将其作为评分选择与解释背景，不把该论点归为 CORP 结果。[^wheatcroft_2019_scoring]

---

### 2.4 PAV 可靠性曲线的渐近分布与不确定性带

论文区分取值数量固定且有限的离散预测，与连续分布的预测值；渐近结果也要求预测值边际分布与真实条件事件概率（CEP）满足相应正则条件。离散情形下，CEP 对预测值单调非减，估计误差按 $n^{1/2}$ 缩放后收敛到正态混合分布。连续情形下，CEP 需单调且光滑；用于 Chernoff 渐近结果的条件包括 CEP 可微且导数严格为正，误差按 $n^{1/3}$ 缩放。上述渐近理论以预测值与结果组成的样本独立，或至少可交换为前提（PDF 第 4–5 页；附录 B 第 8 页比较近水平 CEP 下的效率反例）。[^dimitriadis_2021_corp]

附录 B 还报告：真实 CEP 接近水平时，CORP 的效率可略低于仅使用少量箱的传统分箱估计。因此，分箱方法对箱数和边界敏感，但不应概括为在所有数据条件下都失效。[^dimitriadis_2021_corp]



**一致性带与置信带**（PDF 第 4–6 页）。[^dimitriadis_2021_corp]
1. 一致性带在完全校准假设下围绕对角线建立，表示该假设下的抽样波动范围。图 1–3 的一致性带为 90%。
2. 置信带围绕 CORP 估计建立，重抽样使用 PAV 校准后的概率。图 3B、3D 展示 90% 置信带。
3. 图 4 的 1,000 次是覆盖率模拟的重复次数。论文提示区间构造依赖样本独立或至少可交换。
   **【本地策略】** 落在一致性带内表示图上未见足够的偏离证据。应结合样本依赖及独立的样本外检验判断。

---

### 2.5 【本地策略】Mincer-Zarnowitz (1969) 残差诊断与四分类归因映射（`Noise / Gap-1 / Gap-2 / Gap-3`）

赛后审计步骤 4b 使用 Mincer–Zarnowitz (1969) 式回归作为残差诊断，并与 CORP 分解交叉验证。此处为本地策略；1969 年原典不在本地 21 篇 PDF 库中，本节不声称已据原典核验其细节。以下映射表是本系统归因口径。

$$y_{i,k} = \alpha_k + \beta_k p_{i,k} + \boldsymbol{\gamma}_k^\top \mathbf{z}_i + \varepsilon_{i,k}, \qquad \text{或等价残差形式} \quad e_{i,k} = y_{i,k} - p_{i,k} = \alpha_k + (\beta_k - 1) p_{i,k} + \boldsymbol{\gamma}_k^\top \mathbf{z}_i + \varepsilon_{i,k} \tag{13}$$
其中 $\mathbf{z}_i$ 只用赛前可见特征。对给定回归设定检验 $H_0: \alpha_k=0,\beta_k=1,\boldsymbol{\gamma}_k=\mathbf{0}$。分解与回归结果是诊断线索。归因仍需核对样本、盘口和赛前证据。

| 【本地策略】残差归因 | CORP 线索 | 回归线索 | 盘口诊断 | 复盘动作 |
| :--- | :--- | :--- | :--- | :--- |
| **`[随机异常 Noise]`** | 关注 UNC | 未发现稳定的有向残差规律 | 已有预测和反证记录，单场偏差可由赛果随机性解释 | 记录结果，避免因一次失手改规 |
| **`[Gap-1: 特征维度缺失]`** | 比较 DSC | 赛前可见特征对残差有解释力 | 检查遗漏信号是否在不同批次可复现 | 样本外验证后再更新读取项 |
| **`[Gap-2: 样本分组错配]`** | 检查同组 MCB | 组内截距偏移 | 检查盘口层级及市场口径 | 对照 [盘口分层](../features/handicap-tier-taxonomy.md) 后再验证路由 |
| **`[Gap-3: 逻辑适用越界]`** | 检查同组 MCB | 校准斜率偏离或反转 | 检查盘口或伤停证据是否支持原推演 | 用赛前反证和样本外表现验证适用边界 |

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 图表证据见下列子卡。表 1 是评分规则，表 2 是降水概率预报的 CORP Brier 分解。
> - [Dimitriadis 原表 1–2 与原图 1–6](dimitriadis-2021-tables.md)。原表均在 PDF 第 7 页，图见第 2–3、5–6、8–9 页。[^dimitriadis_2021_corp]

---

## 四、定价应用与事后审计

### 4.1 赛前十步推演第 9 步（双源点概率对齐与反过度自信校准）

**【本地策略】** 分别冻结并保留两套胜平负概率。
1. **`市场去水概率`**。从平博或市场共识的封存赔率按项目选定口径计算。Goto 的比较指标是平均自然对数损失（PDF 第 8–9 页表 1–2），本地 MCB 需以实际样本另行估计。[^goto_2026_oo_epc]
2. **`最终判断概率`**。保留分析员根据赛前盘口证据修正的三端概率。
3. **证据记录**。
   若最终判断明显偏离市场基准，在契约卡中写清跨盘口同向证据和反证。**【假设数值算例】** 市场去水主胜 55%，最终判断为 75%，原样封存两者与理由，赛后以累计样本检查是否过度自信。

### 4.2 赛后复盘步骤 3.6 与步骤 4b 的标准化执行流水线

**【本地策略】** 赛后对赛前冻结的概率开展以下审计。
1. **Step 1（三端有向残差向量计算）**：
   对当日已完场且有赛前封存卡的每场比赛 $i$，读取完场独热向量 $\mathbf{y}_i = (y_{\text{主}}, y_{\text{平}}, y_{\text{客}}) \in \{0, 1\}^3$，计算有向残差向量 $\mathbf{e}_i = \mathbf{y}_i - \mathbf{p}_i^{\text{final}}$、单场多分类 Brier 分 $\text{BS}_i = \|\mathbf{e}_i\|_2^2$ 与单场对数无知度评分 $\text{IGN}_i = -\log_2(p_{i, y^*})$。
2. **Step 2（单场偏差）**。
   单场未打出平局不足以判定误校准或确定具体错因。先按当时证据核对反证。
3. **Step 3（滚动样本池 PAV 保序重校准与 `MCB - DSC + UNC` 分解）**：
   在累计样本池（按主胜、平局、客胜三端分别排序）上运行第 2.1 节的 PAV 算法，得出保序校准序列 $\hat{\mathbf{c}}$，按公式（10）与（11）精确计算 $\text{MCB}$、$\text{DSC}$ 与 $\text{UNC}$，并对比 `最终判断概率` 相对于 `市场去水概率` 是否实现了**净评分改善（$\Delta \bar{S} = \bar{S}(\mathbf{p}^{\text{final}}) - \bar{S}(\boldsymbol{\pi}^{\text{mkt}}) < 0$）**。
   - **【本地策略】平局分桶与分联赛独立审计（Draw one-vs-rest MCB Check；源自非同行评审社区工程最佳实践线索）**：累计样本充足时，必须将**平局一对其余（Draw one-vs-rest）**及不同进球率联赛分层单列核对 $\text{MCB}$ 与可靠性偏差，防止整体 1X2 看似校准良好却掩盖平局或低分盘口上的系统性低估（单场未平仍绝不降权）。
4. **Step 4（Mincer-Zarnowitz 正交性与四分类归因落盘）**：
   结合第 2.5 节诊断线索、样本外核验和当时的赛前证据记录复盘归因。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **小样本与区间解释**。
   论文第 4–6 页讨论小样本可用重抽样估计区间，并提示样本独立性或可交换性。
   **【本地策略】** 同一时点冻结预测，积累样本再比较 MCB、DSC 和总分。估计带与评分分解共同解释。
2. **三元 simplex 联合校准 vs 一对多边缘校准（Marginal vs. Joint Simplex Calibration）**：
   CORP 原文以二元事件为对象。**【本地策略】** 一对其余分解用于边缘校准诊断。若把重校准结果用于胜平负预测，另核对三项之和为 1。盘口背景见 [欧亚折算](../features/asian-handicap-euro-mapping.md)。
3. **关联概念与战法路由**：
   - 欧指 OO-EPC 去水与跨流派合谋算子：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)
   - 欧亚 7 级公允折算标尺与去泡沫/弃守辨析：[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)
   - 五大盘口层级与总进球/净胜球几何互锁：[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)
   - 结果偏见双盲隔离、Wheatcroft 局部评分规则与 21 篇总矩阵：[scoring-and-bias-firewall](scoring-and-bias-firewall.md)
   - 条件预测能力检验（CPA）与随时有效序贯 e-进程：[regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md)
   - 预测评估反模式防线与德甲多赛季滚动样本外验证：[rolling-validation-anti-leakage](rolling-validation-anti-leakage.md)
   - 逆向诱导与平局压缩锁死战法：[reverse-inducement](../playbooks/reverse-inducement.md)、[draw-compression-lock](../playbooks/draw-compression-lock.md)

---

## 六、学术原典脚注与物理页码原句锚点

[^dimitriadis_2021_corp]: Dimitriadis、Gneiting 与 Jordan（2021），*Stable reliability diagrams for probabilistic classifiers*，PNAS 118(8)，e2016191118。PDF 共 10 页，计算见第 5–6 页，附录 C 的定理 1–2 在第 9 页。实证见 [dimitriadis-2021-tables](dimitriadis-2021-tables.md)。
[^wheatcroft_2019_scoring]: Wheatcroft（2019），*Evaluating probabilistic forecasts of football matches: the case against the ranked probability score*，doi:10.1515/jqas-2019-0089。
[^goto_2026_oo_epc]: Goto、Takeishi 与 Yairi（2026），*Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models*，arXiv:2604.17194v1。PDF 第 8–9 页，见 [goto-2026-tables](goto-2026-tables.md)。
[^kaplun_2025_multimarket_devig]: Karimov, Koshkin, Kaplun & Butusov (2025), *Domain-Driven Identification of Football Probabilities*, *Mathematics* 13, 3976, DOI: `10.3390/math13243976`, Section 3.1, Figure 1；见 [kaplun-2025-zou-2020-tables](kaplun-2025-zou-2020-tables.md)。
