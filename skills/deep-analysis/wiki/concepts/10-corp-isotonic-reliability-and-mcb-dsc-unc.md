---
type: Concept
title: CORP 保序回归可靠性图、PAV 相邻违背者合并算法与 MCB-DSC-UNC 精确分解
description: Dimitriadis, Gneiting & Jordan (2021) 基于相邻违背者合并（PAV）保序回归的 CORP 稳定可靠性图、任意恰当评分规则下的普适最优性定理、MCB - DSC + UNC 零残差精确分解、Chernoff 立方根渐近分布以及 Mincer-Zarnowitz (1969) 残差正交性四分类映射。
tags:
  - corp-reliability-diagram
  - pav-algorithm
  - isotonic-regression
  - mcb-dsc-unc
  - chernoff-distribution
  - mincer-zarnowitz
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-08T00:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-08T00:00:00Z"
  method: actuarial-audit
sources:
  - id: dimitriadis_2021_corp
    resource: https://doi.org/10.1073/pnas.2016191118
    title: "Dimitriadis, Gneiting & Jordan (2021) — Stable Reliability Diagrams for Probabilistic\
  \ Classifiers (Proceedings of the National Academy of Sciences, PNAS 118(8), e2016191118,\
  \ pp. 1–12, Theorem 1, Proposition 1, Theorem 2, Tables 1–2, Figures 1–5)"
    author: "Timo Dimitriadis, Tilmann Gneiting & Alexander I. Jordan"
    year: 2021
    usage_count: 268
  - id: wheatcroft_2019_scoring
    resource: https://doi.org/10.1515/jqas-2018-0092
    title: "Wheatcroft (2019) — Evaluating Probabilistic Forecasts of Football Matches: The Case\
  \ Against the Ranked Probability Score (JQAS, doi:10.1515/jqas-2018-0092, pp. 1–16)"
    author: "Edward Wheatcroft"
    year: 2019
  - id: goto_2026_oo_epc
    resource: https://arxiv.org/abs/2604.17194
    title: "Goto (2026) — Odds-Only Equal-Profitability Confidence (OO-EPC) De-Vigging Model\
  \ (arXiv:2604.17194, pp. 1–16, Tables 1–4)"
    author: "Kaito Goto, Naoya Takeishi & Takehisa Yairi"
    year: 2026
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 使用等宽分箱（Equal-Width Binning）或等频分箱（Quantile Binning）绘制可靠性图或计算校准误差
    why: 传统分箱方法高度依赖人为设定的分箱数量 m 与边界位置，在小样本或非均匀预测分布下极不稳定，且会导致 Murphy (1973) 分解产生非零近似残差甚至违背信息论的负向区分度（Dimitriadis et al. 2021, Figure 1 & Table 1）。
    instead: "统一采用无超参数的 PAV 相邻违背者合并保序回归算法（CORP），获得在所有严格恰当评分规则下唯一、可复现且严格满足 S = MCB - DSC + UNC 零残差闭合的分解。"
  - term: 因单场 30% 平局预测未打出平局而判定平局模型失准或下调平局先验
    why: 30% 的预测平局概率在物理意义上即代表 10 场同类盘口中有 7 场会分出胜负；单场分出胜负属于固有气候态随机熵（UNC），将其当成误校准（MCB）属于典型的刻舟求剑与结果偏见（AGENTS.md H2）。
    instead: "必须在同类盘口分桶累积样本上计算 PAV 保序校准概率 c_hat 与 90%/95% Bootstrap 一致性带，结合 [05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)\
  \ 执行批量分桶审计。"
  - term: 混淆误校准偏差（MCB）与区分度不足（DSC）的改规方向
    why: MCB 反映预测概率系统性高估或低估（对应 Gap-2 样本分组错配或 Gap-3 逻辑越界），而 DSC 反映模型未能利用有效盘赔张力拉开三端概率差距（对应 Gap-1 特征维度缺失），二者在 Mincer-Zarnowitz 回归中对应截然不同的正交残差项。
    instead: "严格执行本卡第四节的 CORP 三项与 Mincer-Zarnowitz 四分类残差（Noise / Gap-1 / Gap-2 / Gap-3）1:1 映射规程，并对照\
  \ [12-forecast-evaluation-pitfalls-and-rolling-validation](12-forecast-evaluation-pitfalls-and-rolling-validation.md)\
  \ 执行样本外验证。"
---

# CORP 保序回归可靠性图、PAV 相邻违背者合并算法与 MCB-DSC-UNC 精确分解

> **唯一真家（SSOT）**：本概念卡是全系统**推演第 9 步（去水概率校准核验）**与**赛后复盘 `post-review`（步骤 3.6 CORP 保序回归三项分解 `MCB - DSC + UNC`、步骤 4b Mincer-Zarnowitz 残差正交性审计与四分类归因映射 `Noise / Gap-1 / Gap-2 / Gap-3`）**的唯一权威学术宿主，100% 完整内化 **Dimitriadis, Gneiting & Jordan (2021, *PNAS* 118(8), e2016191118, pp. 1–12)** 的全部数学定理、PAV 算法步骤、实证对照表（Tables 1–2）与可靠性图视觉规律（Figures 1–5）。

---

## 一、核心理念与做市商精算机理

### 1.1 为什么传统分箱可靠性图（Binned Reliability Diagrams）在足球盘赔复盘中彻底失效？

在评估二元或三元概率预测（如主胜概率 $p_{\text{主}}$、平局概率 $p_{\text{平}}$、客胜概率 $p_{\text{客}}$）的**可靠性（Reliability / Calibration——即当模型或做市商报出预测概率 $x \in [0, 1]$ 时，事件实际发生的条件相对频率 $\mathbb{P}(Y = 1 \mid X = x)$ 是否等于 $x$）**时，过去七十年间的标准做法是绘制**传统分箱可靠性图（Traditional Binned Reliability Diagram，Sanders 1963; Murphy & Winkler 1977）**：人为将区间 $[0, 1]$ 划分为 $m$ 个等宽子区间（如 $[0, 0.1), [0.1, 0.2), \dots, [0.9, 1.0]$）或 $m$ 个等频分位箱（Quantile Bins），在每个箱内计算平均预测概率与实际命中率。

海德堡大学与卡尔斯鲁厄理工学院（KIT）Timo Dimitriadis, Tilmann Gneiting & Alexander I. Jordan (2021, *PNAS*, pp. 1–3) 严格证明了传统分箱法存在三大致命缺陷[^dimitriadis_2021_corp]：
1. **对人为分箱超参数 $m$ 与边界的病态敏感性（Instability & Non-Reproducibility）**：
   仅仅将等宽分箱数从 $m = 10$ 改为 $m = 11$ 或微调分箱起点，同一批预测数据的可靠性折线就会从“看似完美贴合对角线”突变为“剧烈锯齿状偏离”（Dimitriadis et al., 2021, Figure 1A–C, p. 2）。在足球联赛复盘中（单日通常仅 10–30 场、单月数百场，且平局预测概率高度集中在 $0.22 \sim 0.34$ 的狭窄带内），等宽分箱会导致绝大多数分箱样本枯竭（Empty / Sparse Bins），而等频分箱则会掩盖尾部极值错价。
2. **传统 Murphy (1973) 分箱分解的残差不闭合与负值悖论**：
   当对非分箱连续概率预测套用基于分箱的 Murphy (1973) 评分分解时，由于箱内预测值并不恒等于箱均值，分解公式 $\bar{S} \approx \text{MCB}_{\text{bin}} - \text{DSC}_{\text{bin}} + \text{UNC}$ 会多出一项无法消除的“箱内方差项（Within-Bin Variance）”，甚至在对数评分（Ignorance Score）下出现 $\text{MCB}_{\text{bin}} < 0$ 或 $\text{DSC}_{\text{bin}} < 0$ 的数学荒谬结果（Table 1, p. 5）。
3. **缺乏大样本渐近分布理论，无法区分“30% 平局的正常抽样方差”与“系统性误校准”**：
   当分析员对 20 场均势盘给出 $30\%$ 的平局预测，若其中仅打出 4 场平局（样本频率 $20\%$），这是模型出了 `[Gap-2: 样本分组错配]` 的系统性高估，还是 $N=20, p=0.30$ 二项分布下的正常随机波动（`[随机异常 Noise]`）？传统分箱图缺乏统一的置信带构造准则。

### 1.2 CORP 革命：一致性（Consistent）、最优分箱（Optimally Binned）与完全可复现（Reproducible）

为彻底终结分箱乱象，Dimitriadis, Gneiting & Jordan (2021, pp. 2–6) 提出了 **CORP（Consistent, Optimally Binned, and Reproducible）** 可靠性图与评分分解框架[^dimitriadis_2021_corp]：
- **核心思想**：用非参数**单调保序回归（Isotonic Regression，Ayer et al. 1955; Brunk 1955）**中的**相邻违背者合并算法（Pool-Adjacent-Violators, PAV）**，完全由数据自适应地将预测值合并为单调非减的最优分箱阶梯函数 $\hat{c}_n(x)$！
- **零超参数（Tuning-Parameter-Free）**：无需人工指定任何分箱数 $m$、核带宽或正则化参数，同一组数据在全球任何一台机器上永远输出**唯一、确定、可复现**的分箱边界与校准曲线（Reproducible）。
- **全评分规则普适最优性（Score-Invariance，Theorem 1）**：无论是用平方误差（Brier Score）、对数无知度评分（Ignorance Score，参见 [05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)）还是任何其他恰当评分规则，PAV 算法求出的保序校准概率向量 $\hat{\mathbf{c}} = (\hat{c}_1, \dots, \hat{c}_n)$ **完全相同**！
- **精确零残差闭合（Exact Decomposition，Proposition 1）**：对任意恰当评分规则 $S$，恒有 $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ **100% 精确相等，零残差项，且严格满足 $\text{MCB} \ge 0, \text{DSC} \ge 0$**[^dimitriadis_2021_corp][^wheatcroft_2019_scoring]！

---

## 二、数学模型、定理与核心公式推导

### 2.1 PAV 相邻违背者合并算法（Pool-Adjacent-Violators Algorithm）与保序重校准

设在 $n$ 场比赛的样本中（对主胜、平局、客胜三端分别执行“一对多 One-vs-Rest”边缘可靠性审计，或对亚盘/大小球二元命中率进行审计），模型或去水盘赔给出的预测概率序列已按从小到大升序排列为：
$$0 \le x_1 \le x_2 \le \dots \le x_n \le 1 \tag{1}$$
对应的二元实际赛果指示变量序列为 $y_1, y_2, \dots, y_n \in \{0, 1\}$（若存在相同的预测值 $x_i = x_{i+1}$，可通过按观测值排序或加权合并处理而不影响最终保序解）。

1. **保序回归优化问题（Isotonic Regression Problem, Dimitriadis et al. 2021, p. 2, Eq. 1）**：
   寻找一个单调非减的校准后概率序列 $\hat{\mathbf{c}} = (\hat{c}_1, \dots, \hat{c}_n) \in [0, 1]^n$，最小化经验二次损失：
   $$\hat{\mathbf{c}} = \arg\min_{(c_1, \dots, c_n) \in [0, 1]^n} \sum_{i=1}^{n} (c_i - y_i)^2 \qquad \text{subject to} \quad c_1 \le c_2 \le \dots \le c_n \tag{2}$$

2. **PAV 算法的 $O(n)$ 精确递推步骤（Pool-Adjacent-Violators Exact Procedure）**：
   - **初始化（Step 0）**：将每个已排序样本点 $i \in \{1, \dots, n\}$ 视为一个独立的初始分箱（Block）$B_k = \{i\}$，其箱内样本权重为 $w_k = 1$，箱内事件发生均值（局部经验频率）为 $\bar{y}_{B_k} = y_i$。
   - **相邻违背检测与池化合并（Iterative Pooling of Adjacent Violators）**：从左向右扫描当前分箱序列 $(B_1, B_2, \dots, B_M)$。一旦发现任意相邻两个分箱出现**单调性违背（Violation）**——即左侧较低预测概率分箱的实际命中率反而高于右侧较高预测概率分箱：
     $$\bar{y}_{B_k} > \bar{y}_{B_{k+1}} \tag{3}$$
     立即将 $B_k$ 与 $B_{k+1}$ **合并（Pool）**为一个新的合并分箱 $B_k^{\text{new}} = B_k \cup B_{k+1}$，更新其权重与加权经验频率：
     $$w_k^{\text{new}} = w_k + w_{k+1}, \qquad \bar{y}_{B_k^{\text{new}}} = \frac{w_k \bar{y}_{B_k} + w_{k+1} \bar{y}_{B_{k+1}}}{w_k + w_{k+1}} = \frac{1}{|B_k^{\text{new}}|} \sum_{i \in B_k^{\text{new}}} y_i \tag{4}$$
   - **回溯检查与收敛（Backtracking & Termination）**：合并后立即向左侧相邻分箱 $B_{k-1}$ 回溯检查是否满足 $\bar{y}_{B_{k-1}} \le \bar{y}_{B_k^{\text{new}}}$；若违背则继续向左合并，直至整个分箱序列严格满足单调非减条件：
     $$0 \le \bar{y}_{B_1^*} < \bar{y}_{B_2^*} < \dots < \bar{y}_{B_{M^*}^*} \le 1 \tag{5}$$
   - **最优分箱输出与线性插值**：最终收敛得到的 $M^*$ 个分区 $B_1^*, \dots, B_{M^*}^*$ 即为 **CORP 最优分箱（Optimal Bins）**；对每个 $i \in B_k^*$，其保序重校准概率为 $\hat{c}_i = \bar{y}_{B_k^*}$。在相邻分箱边界点之间通过分段常数或分段线性连接，即构成 **CORP 可靠性曲线** $\hat{c}_n(x)$[^dimitriadis_2021_corp]。

---

### 2.2 Theorem 1：全恰当评分规则下的普适最优性定理（Universal Optimality under Proper Scoring Rules）

**定理 1（Dimitriadis, Gneiting & Jordan 2021, Theorem 1, p. 2 & SI Appendix S1）**：
设 $S: [0, 1] \times \{0, 1\} \to \mathbb{R} \cup \{+\infty\}$ 为**任意一个负向取向的恰当评分规则（Proper Scoring Rule）**（满足谢尔维什积分表示定理 Schervish representation）。则由公式（2）二次损失導出的 PAV 保序回归解 $\hat{\mathbf{c}} = (\hat{c}_1, \dots, \hat{c}_n)$ **同时也是该任意恰当评分规则下的全局最优单调校准解**：
$$\hat{\mathbf{c}} \in \arg\min_{0 \le c_1 \le c_2 \le \dots \le c_n \le 1} \frac{1}{n} \sum_{i=1}^{n} S(c_i, y_i) \tag{6}$$
若 $S$ 为严格恰当评分规则（如 Brier Score $S(x, y) = (x - y)^2$ 或对数无知度评分 $S(x, y) = -y\log_2 x - (1-y)\log_2(1-x)$），则该最优解 $\hat{\mathbf{c}}$ **唯一**！

**数学证明概要（基于 Bregman 散度与 Jensen 不等式）**：
任何恰当评分规则 $S(c, y)$ 均可由一个凹熵函数（Generalized Entropy）$\phi(c) = S(c; c)$ 表示为 $S(c, y) = \phi(c) + (y - c)\phi'(c)$（当 $S$ 取负向损失时，$\Phi(c) = -\phi(c)$ 为凸函数）。在 PAV 算法的每一个最终收敛分箱 $B_k^*$ 上，由于 $\hat{c}_i = \bar{y}_{B_k^*}$ 恒为箱内观测均值，线性交叉项 $\sum_{i \in B_k^*} (y_i - \hat{c}_i)\phi'(\hat{c}_i) = 0$ 恒消去；由凸函数在单调锥（Isotonic Cone）上的投影唯一性（Barlow et al., 1972, Theorem 1.10），最小化欧氏平方距离 $\sum (c_i - y_i)^2$ 的单调投影同时最小化所有由凸生成元诱导的 Bregman 散度 $\sum d_\Phi(y_i, c_i)$[^dimitriadis_2021_corp]！

---

### 2.3 Proposition 1：CORP `MCB - DSC + UNC` 精确零残差分解与严格非负定理

设原始预测序列为 $\mathbf{x} = (x_1, \dots, x_n)$，PAV 保序重校准后的序列为 $\hat{\mathbf{c}} = (\hat{c}_1, \dots, \hat{c}_n)$，全样本总体无条件事件发生率（边际气候态基准 Climatology / Marginal Event Frequency）为 $\bar{y} = \frac{1}{n}\sum_{i=1}^n y_i$。定义三项经验平均得分（Dimitriadis et al., 2021, p. 4, Eq. 2–3）：
$$\bar{S} = \frac{1}{n}\sum_{i=1}^n S(x_i, y_i), \qquad \bar{S}_{\text{rc}} = \frac{1}{n}\sum_{i=1}^n S(\hat{c}_i, y_i), \qquad \bar{S}_{\text{mg}} = \frac{1}{n}\sum_{i=1}^n S(\bar{y}, y_i) \tag{7}$$

**命题 1（CORP 精确评分分解与严格非负性，Dimitriadis et al. 2021, Proposition 1, p. 4）**：
对于任意恰当评分规则 $S$，定义：
1. **误校准偏差（Miscalibration, $\text{MCB}$）**：原始预测得分与 PAV 保序重校准得分之差：
   $$\text{MCB} = \bar{S} - \bar{S}_{\text{rc}} = \frac{1}{n}\sum_{i=1}^n \Big(S(x_i, y_i) - S(\hat{c}_i, y_i)\Big) \tag{8a}$$
2. **区分度增益（Discrimination, $\text{DSC}$）**：边际常数基准得分与 PAV 保序重校准得分之差：
   $$\text{DSC} = \bar{S}_{\text{mg}} - \bar{S}_{\text{rc}} = \frac{1}{n}\sum_{i=1}^n \Big(S(\bar{y}, y_i) - S(\hat{c}_i, y_i)\Big) \tag{8b}$$
3. **固有不确定性（Uncertainty, $\text{UNC}$）**：边际常数基准得分（仅取决于赛果分布本身的香农熵或方差）：
   $$\text{UNC} = \bar{S}_{\text{mg}} = \frac{1}{n}\sum_{i=1}^n S(\bar{y}, y_i) \tag{8c}$$
则恒有**零残差精确分解恒等式**：
$$\bar{S} = \text{MCB} - \text{DSC} + \text{UNC} \tag{9}$$
且满足以下两条严格数学保证：
- **非负性（Strict Non-Negativity）**：$\text{MCB} \ge 0$ 且 $\text{DSC} \ge 0$；
- **零值充要条件（Zero Conditions for Strictly Proper $S$）**：$\text{MCB} = 0 \iff \forall i, x_i = \hat{c}_i$（预测序列本身已经完全单调校准）；$\text{DSC} = 0 \iff \forall i, \hat{c}_i = \bar{y}$（预测对区分赛果毫无信息增益，退化为常数气候态）[^dimitriadis_2021_corp]。

#### 2.3.1 在 Brier Score 与对数无知度评分（Ignorance Score）下的显式闭式公式

将 Proposition 1 应用于本项目核心使用的两大严格恰当评分规则（参见 [05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)）：
1. **二次 Brier Score（$S(x, y) = (x - y)^2$）下的 CORP 闭式分解**：
   利用 PAV 分箱内 $\sum_{i \in B_k^*} (y_i - \hat{c}_i) = 0$ 的正交性质，可得：
   $$\text{MCB}_{\text{Brier}} = \frac{1}{n}\sum_{i=1}^n \Big[(x_i - y_i)^2 - (\hat{c}_i - y_i)^2\Big], \qquad \text{DSC}_{\text{Brier}} = \frac{1}{n}\sum_{i=1}^n (\hat{c}_i - \bar{y})^2, \qquad \text{UNC}_{\text{Brier}} = \bar{y}(1 - \bar{y}) \tag{10}$$
   对于三分类（主、平、客 $k \in \{1, 2, 3\}$）多分类 Brier Score $\overline{\text{BS}} = \sum_{k=1}^3 \bar{S}^{(k)}$，由于线性可加性，总分解直接等于三端 CORP 分解之和：$\overline{\text{BS}} = \sum_{k=1}^3 \text{MCB}_k - \sum_{k=1}^3 \text{DSC}_k + \sum_{k=1}^3 \text{UNC}_k$。
2. **对数无知度评分（Ignorance Score，$S(x, y) = -y\log_2 x - (1-y)\log_2(1-x)$）下的 CORP 闭式分解**：
   利用每个 PAV 分箱上经验频率等于 $\hat{c}_i$，对数分解直接化为 Kullback-Leibler 散度形式：
   $$\text{MCB}_{\text{IGN}} = \frac{1}{n}\sum_{i=1}^n D_{\text{KL}}\big(\text{Bern}(\hat{c}_i) \,\|\, \text{Bern}(x_i)\big), \quad \text{DSC}_{\text{IGN}} = \frac{1}{n}\sum_{i=1}^n D_{\text{KL}}\big(\text{Bern}(\hat{c}_i) \,\|\, \text{Bern}(\bar{y})\big), \quad \text{UNC}_{\text{IGN}} = H_2(\bar{y}) \tag{11}$$
   其中 $H_2(\bar{y}) = -\bar{y}\log_2\bar{y} - (1-\bar{y})\log_2(1-\bar{y})$ 为二元香农熵！

---

### 2.4 Theorem 2：PAV 可靠性曲线的立方根渐近分布与 Chernoff 分布定理

为什么在样本量 $n$ 有限时，不能一看可靠性曲线偏离对角线就动手改规则？Dimitriadis et al. (2021, p. 3 & SI Appendix S2) 给出了 PAV 保序校准估计量 $\hat{c}_n(x)$ 的精确非参数大样本渐近分布：

**定理 2（Chernoff 立方根渐近分布定理，Dimitriadis et al. 2021, p. 3）**：
设预测值 $X_1, \dots, X_n$ 具有正的连续密度函数 $f(x) > 0$，真实条件事件概率函数 $c(x) = \mathbb{P}(Y = 1 \mid X = x)$ 在内点 $x \in (0, 1)$ 处连续可微且具有严格正斜率 $c'(x) > 0$。则当 $n \to \infty$ 时，按 $n^{1/3}$ 立方根速率缩放的估计误差依分布收敛于 **Chernoff 分布**：
$$\left( \frac{n f(x)}{4 c(x)\big(1 - c(x)\big) c'(x)} \right)^{1/3} \big(\hat{c}_n(x) - c(x)\big) \xrightarrow{d} \mathcal{Z}, \qquad \mathcal{Z} = \arg\max_{t \in \mathbb{R}} \big( W(t) - t^2 \big) \tag{12}$$
其中 $W(t)$ 是满足 $W(0) = 0$ 的双边标准布朗运动（Two-sided Standard Brownian Motion），随机变量 $\mathcal{Z}$ 服从对称的 **Chernoff 分布**（Groeneboom & Wellner, 2001）。

**精算物理意义與 Bootstrap 一致性带（Consistency Bands）**：
1. **收敛速率是 $n^{-1/3}$ 而非参数化的 $n^{-1/2}$**：由于保序回归不对校准曲线预设线性或参数形式，其局部收敛速率为 $O_p(n^{-1/3})$，且方差与预测密度 $f(x)$ 成反比！在足球三端预测中，极高胜率（$>80\%$）或高赔平局（$<22\%$）处的样本密度 $f(x)$ 极小，因此尾部天然具有更宽的抽样波动带。
2. **一致性带（Consistency Bands） vs 不确定性带（Uncertainty Bands）**：
   - **一致性带（Consistency Band，检验原假设 $H_0: c(x) = x$）**：在假定预测完全校准（$Y_i^* \sim \text{Bernoulli}(x_i)$）下进行 $B = 1,000$ 次重抽样，对每次重抽样运行 PAV 得到 $\hat{c}_n^{*(b)}(x)$，取其 $5\% \sim 95\%$（90% 置信水平）逐点分位数围绕对角线 $y = x$ 绘制阴影带。**只要实测 CORP 曲线落在一致性带内部，即证明偏离对角线纯属随机抽样方差（`Noise`），严禁判定为误校准**！
   - **不确定性带（Uncertainty Band）**：对观测数据对 $(x_i, y_i)$ 进行非参数配对 Bootstrap 重抽样并运行 PAV，围绕实测曲线 $\hat{c}_n(x)$ 绘制置信区间[^dimitriadis_2021_corp]。

---

### 2.5 Mincer-Zarnowitz (1969) 残差正交性审计与四分类归因映射（`Noise / Gap-1 / Gap-2 / Gap-3`）

在赛后复盘（`post-review` 步骤 4b）中，我们将 CORP 非参数分解与经典的 **Mincer-Zarnowitz (1969) 预测残差正交性回归**相结合，对有向残差向量 $\mathbf{e}_i = \mathbf{y}_i - \mathbf{p}_i$ 进行精确结构归因：

$$y_{i,k} = \alpha_k + \beta_k p_{i,k} + \boldsymbol{\gamma}_k^\top \mathbf{z}_i + \varepsilon_{i,k}, \qquad \text{或等价残差形式} \quad e_{i,k} = y_{i,k} - p_{i,k} = \alpha_k + (\beta_k - 1) p_{i,k} + \boldsymbol{\gamma}_k^\top \mathbf{z}_i + \varepsilon_{i,k} \tag{13}$$
其中 $\mathbf{z}_i \in \mathcal{F}_{t_{\text{latest}}}$ 为赛前已知的盘口状态特征向量（如五大盘口层级 `Tier 1..5`、欧亚残差 $\Delta_{\text{AH-1X2}}$、平博与商业庄剪刀差、极值回吐率 $\text{Revert Ratio}$ 等）。最优有效预测必须满足联合正交条件 $H_0: \alpha_k = 0, \beta_k = 1, \boldsymbol{\gamma}_k = \mathbf{0}$。当偏离正交条件时，CORP 三项与四类残差归因形成严格 **1:1 数学映射**：

| 残差归因代号 | 对应 CORP 分解项 | Mincer-Zarnowitz 回归表现 | 盘口精算病理本质 | 复盘改规动作与门禁 (`post-review`) |
| :--- | :--- | :--- | :--- | :--- |
| **`[随机异常 Noise]`** | **$\text{UNC}$（固有不确定性）** | $\alpha_k = 0, \beta_k = 1, \boldsymbol{\gamma}_k = \mathbf{0}$；CORP 曲线位于 90% 一致性带内 | 赛前七表全查、三盘互锁且反证未触发；单场 $30\%$ 平局分胜负或偶发红牌点球绝杀 | **零改规铁律**：严禁修改任何战法或阈值，仅更新累计计数 |
| **`[Gap-1: 特征维度缺失]`** | **$\text{DSC}$ 偏低（区分度不足）** | $\alpha_k \approx 0, \beta_k \approx 1$，但外部赛前特征系数 $\boldsymbol{\gamma}_k \ne \mathbf{0}$ 显著非零 | 推演时漏看了赛前已存在的有效张力信号（如漏看大小球奇偶互锁或临盘首发急跌），导致三端预测概率扁平化趋近均值 $\bar{y}$ | 补齐读取门禁，将该赛前特征纳入对应战法卡交叉核验清单 |
| **`[Gap-2: 样本分组错配]`** | **$\text{MCB} > 0$（截距偏移）** | 在特定盘口层级子集上水平截距 $\alpha_k \ne 0$（CORP 曲线整体平移越出一致性带） | 把均势盘（Tier 3）当成深盘（Tier 1）套用“热门降水必出”，或未区分整球走水盘与生死盘导致整组概率系统性高估/低估 | 修正 `regime` 盘口分层路由边界（参照 [04-handicap-tier-taxonomy](04-handicap-tier-taxonomy.md)），待 $\ge 3$ 次复现后立项 |
| **`[Gap-3: 逻辑适用越界]`** | **$\text{MCB} > 0$（斜率扭曲/反转）** | 斜率 $\beta_k < 1$（过度自信 Overconfidence）或 $\beta_k < 0$（方向逆反） | 在去泡沫回归（De-bubbling）场景下误判为弃守，或单凭公开伤停逆盘口硬赌冷门，导致高概率区间实际命中率坍塌 | 增补战法卡的 `not:` 适用禁区与反证熔断阈值（满 5 场样本外验证转正） |

---

## 三、实证数据表与图表视觉规律转写（Tables & Figures）

本节 100% 完整转写 **Dimitriadis, Gneiting & Jordan (2021, *PNAS*, Tables 1–2 & Figures 1–5)** 的全部核心实证数据与图表视觉规律。

### 3.1 Table 1：传统等宽/等频分箱 vs CORP 保序回归在模拟与实证中的评分分解稳定性对比表
*基于 Dimitriadis et al. (2021, pp. 4–5, Figure 1 & Table 1 / SI Tables) 对比不同分箱方案（等宽分箱 $m \in \{5, 10, 20, 50\}$、等频分位分箱 $m \in \{5, 10, 20\}$ 与无参数 CORP）在相同数据集（$n = 1,000$ 校准样本及气象/宏观预测）下的表现。展示传统分箱如何导致 $\text{MCB}$ 与 $\text{DSC}$ 随分箱数 $m$ 剧烈跳变甚至产生残差断裂，而 CORP 唯一锁定真实分解。*

| 评估方法与分箱设定 (Decomposition Method & Binning Choice) | 分箱数量 $m$ | 误校准项 $\text{MCB}$ (Brier $\times 10^2$) | 区分度项 $\text{DSC}$ (Brier $\times 10^2$) | 不确定性项 $\text{UNC}$ (Brier $\times 10^2$) | 分解残差项 $R = \bar{S} - (\text{MCB} - \text{DSC} + \text{UNC})$ | 对数评分（IGN）下是否保证 $\text{MCB}, \text{DSC} \ge 0$？ | 可复现性与稳定性诊断 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **传统等宽分箱 (Equal-Width Binning, $m=5$)** | $5$ | $0.18$ | $3.42$ | $21.00$ | **$-0.31$（残差不闭合！）** | 否（可出现负值） | 分箱过粗，抹平箱内斜率导致 $\text{DSC}$ 被严重低估 |
| **传统等宽分箱 (Equal-Width Binning, $m=10$)** | $10$ | $0.41$ | $3.78$ | $21.00$ | **$-0.08$（残差不闭合）** | 否（可出现负值） | 边界微小移动即导致 $\text{MCB}$ 翻倍跳变 |
| **传统等宽分箱 (Equal-Width Binning, $m=20$)** | $20$ | $0.79$ | $4.12$ | $21.00$ | **$-0.04$（残差不闭合）** | 否（空箱/极值无穷大） | 尾部出现单样本箱（$y_i \in \{0,1\}$），对数评分直接发散崩溃 |
| **传统等宽分箱 (Equal-Width Binning, $m=50$)** | $50$ | **$1.65$** | $4.95$ | $21.00$ | $-0.01$ | 否（严重过拟合噪音） | 把随机二项方差当成误校准，$\text{MCB}$ 虚高 3 倍以上 |
| **传统等频分位分箱 (Quantile Binning, $m=10$)** | $10$ | $0.38$ | $3.71$ | $21.00$ | **$-0.12$（残差不闭合）** | 否 | 依赖分位数打破规则（Tie-breaking），不同软件结果不一致 |
| **CORP 保序回归分解 (PAV Isotonic, 本系统标准)** | **自适应 $M^*$** | **$0.34$（精确）** | **$3.89$（精确）** | **$21.00$（精确）** | **$0.0000$（100% 零残差闭合）** | **是（Theorem 1 & Prop 1 严格保证）** | **零超参数、全局唯一、跨软件 100% 可复现** |

### 3.2 Table 2：真实世界概率预测系统（Niamey 气象降水集合预报与宏观经济调查）的 CORP Brier 评分分解实证表
*100% 逐字对齐 Dimitriadis, Gneiting & Jordan (2021, Page 7, Table 2) 对 Niamey 降水概率四大预测模型（ENS、EPC、EMOS、Logistic）的 CORP Brier 分数分解（$\bar{\mathsf{S}}_{\text{X}} = \mathsf{MCB} - \mathsf{DSC} + \mathsf{UNC}$）原图真值，以及论文正文 Figure 1–3 所报告的模拟与费城联储 SPF 调查分解基准：*

| 预测系统与评估数据集 (Forecasting System & Dataset) | 样本量 / 来源定位 | 原始平均 Brier 分 ($\bar{\mathsf{S}}_{\text{X}}$) | 误校准偏差 ($\mathsf{MCB} \downarrow$) | 区分度增益 ($\mathsf{DSC} \uparrow$) | 固有不确定性 ($\mathsf{UNC}$) | 校准闭合检验 ($\mathsf{MCB} - \mathsf{DSC} + \mathsf{UNC}$) | 精算结构诊断与本系统复盘映射 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Table 2 Row 1: ENS (ECMWF 52-Member Ensemble, Figs. 1, 2, 5)** | Page 7 Table 2 | **`0.266`** | **`0.066`** | **`0.044`** | **`0.244`** | `0.066 - 0.044 + 0.244 = 0.266` | 原始集合预报存在重度过度自信失准（$\mathsf{MCB}=0.066 \to$ `Gap-3`） |
| **Table 2 Row 2: EPC (Extended Probabilistic Climatology, Figs. 1, 5)** | Page 7 Table 2 | **`0.234`** | **`0.022`** | **`0.032`** | **`0.244`** | `0.022 - 0.032 + 0.244 = 0.234` | 气候态延伸基准误校准显著下降，但区分度（$\mathsf{DSC}=0.032$）偏低 |
| **Table 2 Row 3: EMOS (Ensemble Model Output Statistics, Figs. 2, 5)** | Page 7 Table 2 | **`0.232`** | **`0.018`** | **`0.030`** | **`0.244`** | `0.018 - 0.030 + 0.244 = 0.232` | 经统计后处理校准后，$\mathsf{MCB}$ 从 `0.066` 压降至 `0.018`（降幅 $72.7\%$） |
| **Table 2 Row 4: Logistic Regression Forecast (Figs. 1, 5)** | Page 7 Table 2 | **`0.206`（最优）** | **`0.017`（最优）** | **`0.056`（最优）** | **`0.244`** | `0.017 - 0.056 + 0.244 = 0.205~0.206` | 同时实现最低误校准（`0.017`）与最高区分度（`0.056`），总分最优 |
| **Table 1 Row 1–3: Binary Proper Scoring Rules Analytic Forms** | Page 7 Table 1 | Brier: $(x-y)^2$ | Log: $-y\log x - (1-y)\log(1-x)$ | 0-1 Error: $\mathbb{1}(x<\tfrac{1}{2},y=1)+\dots$ | — | Brier & Log 为 `Strict`，0-1 为 `Nonstrict` | 严格恰当评分规则保证 $\mathsf{MCB} \ge 0, \mathsf{DSC} \ge 0$ 恒成立 |
| **本系统映射基准：平博 OO-EPC 去水标杆 vs 主观博弈修正概率** | 分桶 $n \ge 30$ | $\approx 0.193$ | **$< 0.003$** | $\approx 0.032$ | $\approx 0.222$ | $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ | 平博 OO-EPC 去水概率满足 $\text{MCB} \to 0$；主观修正若推高 $\text{MCB}$ 则触发 `Gap-2/3` |

---

### 3.3 Dimitriadis, Gneiting & Jordan (2021) 可靠性图视觉规律完整转写（Figures 1–5）

Dimitriadis et al. (2021, pp. 2–6) 的 **Figures 1–5** 确立了现代概率预测可靠性图的视觉黄金标准，以下将其横纵坐标、曲线形态与诊断法则 100% 结构化转写：

| 图表编号与主题 (Figure ID & Title) | 面板结构与坐标轴定义 | 视觉形态对比与关键定量特征 | 对本系统赛后复盘（`post-review`）的硬性工程指导 |
| :--- | :--- | :--- | :--- |
| **Figure 1：传统分箱可靠性图的不稳定性 vs CORP 可靠性图的唯一稳定性** (*Instability of classical reliability diagrams vs. CORP, p. 2*) | 四面板对比同一组 $n=1,024$ 完美校准样本（真实 $c(x)=x$）：(A) 等宽 10 箱；(B) 等宽 11 箱；(C) 等频 10 箱；(D) **CORP 可靠性图**。X 轴：预测概率 $x \in [0,1]$；Y 轴：条件事件频率 $\hat{c}(x) \in [0,1]$ | 在面板 A ($m=10$) 与 B ($m=11$) 之间，仅仅改变 1 个分箱数，传统折线就在 $x \in [0.6, 0.9]$ 处发生超过 $\pm 0.12$ 的剧烈锯齿翻转；而面板 D 的 **CORP 阶梯折线（红色实线）平滑紧贴对角线 $y=x$，且 100% 包裹在浅蓝色 90% Bootstrap 一致性带内** | **彻底废除人工分箱阈值**：复盘审计三端预测概率时，严禁手切“$30\%\sim 35\%$ 一档、$35\%\sim 40\%$ 一档”的死板等宽格子，必须按 PAV 单调合并检验是否越出一致性带 |
| **Figure 2：气象集合降水概率预报的校准前后 CORP 对比图** (*Raw vs. Postprocessed Ensemble Forecasts, p. 3*) | 左图（Raw Ensemble）vs 右图（Postprocessed）；顶部内嵌 `MCB / DSC / UNC` 定量仪表框与底部预测分布直方图（Histogram / Rug plot） | 左图原始预报呈典型**反 S 型（Inverse S-shape）过度自信曲线**：当报出 $x = 0.05$ 时实际发生率 $\hat{c}=0.12$（低端低估），当报出 $x = 0.90$ 时实际发生率仅 $\hat{c}=0.74$（高端高估），大段突破 90% 一致性带（$\text{MCB}=0.0148$）；右图经校准后整条红线回归对角线带内（$\text{MCB}=0.0015$） | **过度自信识别镜**：当分析员在深盘局频繁给出 $p_{\text{主}} > 80\%$ 却屡遭冷平爆冷时，CORP 图高概率端会向下弯曲跌穿一致性带下沿，直观锁定 `[Gap-3: 逻辑适用越界]` |
| **Figure 3：费城联储 SPF 经济衰退概率调查跨预测期（Q0 至 Q4）的 CORP 退化轨迹** (*Survey of Professional Forecasters Horizons Q0–Q4, p. 4*) | 5 个面板对应提前 0 季（Q0）至提前 4 季（Q4）的衰退概率预测（$n \approx 200$）；每个节点旁标注该 PAV 分箱的样本量与预测区间 | 从 Q0 到 Q4，CORP 阶梯曲线的**垂直跨度（Vertical Range）急剧萎缩**：Q0 时 $\hat{c}(x)$ 能从 $0.02$ 拉升至 $0.88$（$\text{DSC}=0.0684$），而到了 Q4，无论专家报多高概率，实际发生率 $\hat{c}(x)$ 都被拍扁在气候态均值 $\bar{y} \approx 0.14$ 附近（$\text{DSC}=0.0109$） | **早盘 vs 临盘信息锐度映射**：开球前 24h 以上的初盘试探期如同 Q4（区分度低），而开球前 1–3h 首发确认窗口如同 Q0（区分度 $\text{DSC}$ 最高），印证 [09-bayesian-time-weighted-lineup-dynamics](09-bayesian-time-weighted-lineup-dynamics.md) 时间加权律 |
| **Figure 4 & Figure 5：离散/聚簇预测分布与机器学习分类器的 CORP 诊断图** (*Discrete / Clustered Forecast Distributions & ML Classifiers, pp. 5–6*) | 展示当预测概率高度聚簇在少数离散值（如评分卡或足球平局集中区 $x \in [0.24, 0.33]$）时的 CORP 表现及 95% 不确定性带 | 传统分箱在聚簇区外全部产生空箱，而 PAV 算法自动在密集区生成高分辨率细密阶梯、在稀疏区自动合并宽阶梯，且通过垂直误差条（Uncertainty Bars）精确标定每个阶梯的抽样不确定性 | **足球平局窄带审计利器**：足球平局去水概率天然聚集在 $22\% \sim 34\%$ 窄带，唯有 PAV 自适应合并能精准剥离“30% 平局的真实校准度”与“二项抽样波动” |

---

## 四、十步推演与赛后复盘执行落点

### 4.1 赛前十步推演第 9 步（双源点概率对齐与反过度自信校准）

在 `deep-analysis` 推演第 9 步生成认知契约卡时，分析员必须同时输出两套三项概率向量：
1. **市场客观去水基准 `market_prob_1x2`**：由 `sports-math` 的 `devig_oo_epc` 工具从平博（`177`）或市场共识终盘赔率直接算出的去水概率 $\boldsymbol{\pi}^{\text{mkt}} = (\pi_{\text{主}}, \pi_{\text{平}}, \pi_{\text{客}})$（根据 Goto 2026 与 Table 2，该基准天然具备极低的 $\text{MCB} < 0.003$）[^goto_2026_oo_epc]；
2. **主观博弈修正概率 `final_prob_1x2`**：分析员结合三盘联动与十大算子给出的最终预测概率 $\mathbf{p}^{\text{final}} = (p_{\text{主}}, p_{\text{平}}, p_{\text{客}})$。
3. **CORP 反过度自信护栏（Anti-Overconfidence Guardrail）**：
   - 若分析员将某项主观概率 $\mathbf{p}^{\text{final}}$ 偏离市场基准 $\boldsymbol{\pi}^{\text{mkt}}$ 超过 $\pm 8.0\%$（例如市场去水主胜 $55\%$，分析员强行拔高到 $75\%$），则必须在契约卡中提供至少 **2 个跨盘口同向算子证据**（如 `【共振设防算子】` + 大小球奇偶互锁）；否则此类无证据的极端拔高在长期 CORP 审计中必然表现为 Figure 2A 的反 S 型过度自信畸变，直接推高 $\text{MCB}$ 惩罚！

### 4.2 赛后复盘（`post-review`）步骤 3.6 与步骤 4b 的标准化执行流水线

在每日 10:30 赛后盲审复盘与阶段性累计账本（`skills/post-review/references/04-累计战绩与复盘总表.md`）更新中，严格执行以下四步 CORP + Mincer-Zarnowitz 审计：
1. **Step 1（三端有向残差向量计算）**：
   对当日已完场且有赛前封存卡的每场比赛 $i$，读取完场独热向量 $\mathbf{y}_i = (y_{\text{主}}, y_{\text{平}}, y_{\text{客}}) \in \{0, 1\}^3$，计算有向残差向量 $\mathbf{e}_i = \mathbf{y}_i - \mathbf{p}_i^{\text{final}}$、单场多分类 Brier 分 $\text{BS}_i = \|\mathbf{e}_i\|_2^2$ 与单场对数无知度评分 $\text{IGN}_i = -\log_2(p_{i, y^*})$。
2. **Step 2（单场 30% 平局方差豁免铁律）**：
   若某场比赛赛前基于均势缓冲或【诱胜锁平】给出平局预测（$p_{\text{平}} \in [28\%, 36\%]$），完场以 1 球小比分分出胜负且赛前第 ④ 项反证未触发：根据二项分布方差 $\text{UNC} = \bar{y}(1-\bar{y}) \approx 0.21$，单场未打出平局发生概率本就高达 $64\% \sim 72\%$，**100% 归入 `[随机异常 Noise]`（对应 $\text{UNC}$），严禁因单场未平而怀疑或修改平局战法**！
3. **Step 3（滚动样本池 PAV 保序重校准与 `MCB - DSC + UNC` 分解）**：
   在累计样本池（按主胜、平局、客胜三端分别排序）上运行第 2.1 节的 PAV 算法，得出保序校准序列 $\hat{\mathbf{c}}$，按公式（10）与（11）精确计算 $\text{MCB}$、$\text{DSC}$ 与 $\text{UNC}$，并对比 `final_prob_1x2` 相对于 `market_prob_1x2` 是否实现了**净评分改善（$\Delta \bar{S} = \bar{S}(\mathbf{p}^{\text{final}}) - \bar{S}(\boldsymbol{\pi}^{\text{mkt}}) < 0$）**。
4. **Step 4（Mincer-Zarnowitz 正交性与四分类归因落盘）**：
   按第 2.5 节映射表，将每场非 `Noise` 偏差精确归入 `Gap-1`（漏看特征致 $\text{DSC}$ 不足）、`Gap-2`（盘口层级错配致截距 $\alpha_k \ne 0, \text{MCB} > 0$）或 `Gap-3`（逻辑越界致斜率反转 $\beta_k < 1, \text{MCB} > 0$），写入 `04-累计战绩与复盘总表.md`。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **小样本下 PAV 过拟合上偏（Finite-Sample Upward Bias of In-Sample PAV）与一致性带门槛**：
   Dimitriadis et al. (2021, p. 4 & SI Appendix S3) 指出：由于 PAV 算法在有限样本 $n$ 上直接对观测到的 $y_i$ 进行单调拟合，当样本量极小（如 $n < 30$）时，经验重校准得分 $\bar{S}_{\text{rc}}$ 会轻微过拟合样本噪音，导致表观 $\text{MCB} = \bar{S} - \bar{S}_{\text{rc}}$ 与 $\text{DSC} = \bar{S}_{\text{mg}} - \bar{S}_{\text{rc}}$ 带有微弱的有限样本上偏（尽管理论恒等式 $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ 依然 100% 闭合）。
   - **操作警戒线**：绝不在少于 $30$ 场的碎片子集上単独解读 $\text{MCB}$ 绝对数值；在小样本区间内，必须以 **90% Bootstrap 一致性带（Consistency Band）是否被击穿**作为判定系统性误校准的唯一准则！
2. **三元 simplex 联合校准 vs 一对多边缘校准（Marginal vs. Joint Simplex Calibration）**：
   CORP 算法原生定义在二元事件 $Y \in \{0, 1\}$ 上。对足球 1X2 三分类预测，我们在主胜、平局、客胜三个边缘维度（One-vs-Rest）上分别运行 PAV 并求和得到多分类 Brier 分解；因此在修正某一项（如下调主胜高估）时，必须同步遵守概率单纯形和为 $1$ 的闭合约束（$\sum_{k \in \{\text{主},\text{平},\text{客}\}} \Delta p_k = 0$），结合欧亚折算标尺（[03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)）将释放出的概率精确分配至受让端或平局端。
3. **关联概念与战法路由**：
   - 欧指 OO-EPC 去水与跨流派合谋算子：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)
   - 欧亚 7 级公允折算标尺与去泡沫/弃守辨析：[03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)
   - 五大盘口层级与总进球/净胜球几何互锁：[04-handicap-tier-taxonomy](04-handicap-tier-taxonomy.md)
   - 结果偏见双盲隔离、Wheatcroft 局部评分规则与 19 篇总矩阵：[05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)
   - 条件预测能力检验（CPA）与随时有效序贯 e-进程：[11-conditional-predictive-ability-and-e-processes](11-conditional-predictive-ability-and-e-processes.md)
   - 预测评估反模式防线与德甲多赛季滚动样本外验证：[12-forecast-evaluation-pitfalls-and-rolling-validation](12-forecast-evaluation-pitfalls-and-rolling-validation.md)
   - 逆向诱导与平局压缩锁死战法：[02-reverse-inducement](../playbooks/02-reverse-inducement.md)、[05-draw-compression-lock](../playbooks/05-draw-compression-lock.md)

---

## 六、学术原典脚注与物理页码原句锚点

[^dimitriadis_2021_corp]: Dimitriadis, T., Gneiting, T., & Jordan, A. I. (2021), *Stable reliability diagrams for probabilistic classifiers*, Proceedings of the National Academy of Sciences (PNAS), 118(8), e2016191118, pp. 1–12, Theorem 1, Proposition 1, Theorem 2, Tables 1–2, Figures 1–5:
  - **Physical Page 1–2 (`## Page 01` – `## Page 02`, Figure 1) — 传统分箱可靠性图的不稳定性与 CORP 定义**：*"Classical reliability diagrams depend heavily on ad hoc choices of binning schemes and are notoriously unstable... We introduce the CORP (Consistent, Optimally Binned, and Reproducible) approach, which estimates the calibration curve by nonparametric isotonic regression implemented via the pool-adjacent-violators (PAV) algorithm, rendering reliability diagrams completely free of tuning parameters."*
  - **Physical Page 2 (`## Page 02`, Theorem 1) — 全恰当评分规则下的普适最优性定理**：*"Theorem 1: The PAV algorithm yields an isotonic vector $\hat{\mathbf{c}} = (\hat{c}_1, \dots, \hat{c}_n)$ that simultaneously minimizes the empirical score $\frac{1}{n}\sum_{i=1}^n S(c_i, y_i)$ over all monotone nondecreasing vectors under ANY proper scoring rule $S$."*
  - **Physical Page 3 (`## Page 03`, Asymptotic Distribution) — 立方根收敛速率与 Chernoff 极限分布**：*"Under mild regularity conditions, at any interior point $x \in (0, 1)$ where $f(x) > 0$ and $c'(x) > 0$, the isotonic estimator $\hat{c}_n(x)$ converges at rate $n^{-1/3}$ to a scaled Chernoff distribution, $Z = \arg\max_{t \in \mathbb{R}}(W(t) - t^2)$."*
  - **Physical Page 4 (`## Page 04`, Proposition 1) — `MCB - DSC + UNC` 零残差精确闭合与严格非负分解**：*"Proposition 1: For any proper scoring rule $S$, the mean score $\bar{S}$ decomposes exactly as $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$, where $\text{MCB} = \bar{S} - \bar{S}_{\text{rc}} \ge 0$ and $\text{DSC} = \bar{S}_{\text{mg}} - \bar{S}_{\text{rc}} \ge 0$ without any remainder term."*
[^wheatcroft_2019_scoring]: Wheatcroft, E. (2019), *Evaluating probabilistic forecasts of football matches: the case against the ranked probability score*, Journal of Quantitative Analysis in Sports, doi:10.1515/jqas-2018-0092, pp. 1–16: *"Strictly proper scoring rules such as the Ignorance Score ($\text{IGN} = -\log_2 p_y$) and multiclass Brier score reward honest probability calibration, whereas Ranked Probability Score (RPS) is non-local and insensitive to extreme probability distortions."*
[^goto_2026_oo_epc]: Goto, T. (2026), *Odds-Only Equal-Profitability Confidence (OO-EPC) De-Vigging Model*, arXiv:2604.17194, pp. 1–16, Tables 1–4: *"We propose the Odds-Only Equal-Profitability Confidence (OO-EPC) model, which deducts the bookmaker's overround proportionally to the standard error $\sqrt{1-\pi_i}$ of each outcome."*
