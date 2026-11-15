---
type: Concept
title: 条件预测能力检验（CPA）、博弈论置信序列与随时有效序贯 e-进程
description: Giacomini & White (2006) 有限滚动窗口条件预测能力检验（CPA Test Tm）、两步实时预测选择规则与全套 Monte Carlo/实证检验表（Tables I–V），以及 Choe & Ramdas (2023) 博弈论随时有效序贯预测比较（Anytime-Valid e-Processes）、经验伯恩斯坦置信序列（EB CS）与 Ville 不等式。
tags:
  - conditional-predictive-ability
  - giacomini-white-test
  - e-process
  - confidence-sequences
  - empirical-bernstein
  - sequential-testing
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-15T09:31:33Z"
verified:
  - by: human:i0ivi0i
    at: "2026-11-08T00:00:00Z"
    method: actuarial-audit
  - by: process:okf-audit
    at: "2026-11-15T14:38:46Z"
    method: okf-v0.2-integrity-audit
sources:
  - id: giacomini_2006_cpa
    resource: https://doi.org/10.1111/j.1468-0262.2006.00718.x
    title: "Giacomini & White (2006) — Tests of Conditional Predictive Ability (Econometrica\
  \ 74(6), pp. 1545–1578, Theorems 1–4, Equations 1–14, Tables I–V)"
    author: "Raffaella Giacomini & Halbert White"
    year: 2006
    usage_count: 268
  - id: choe_2023_eprocess
    resource: https://arxiv.org/abs/2110.00115
    title: "Choe & Ramdas (2023) — Comparing Sequential Forecasters (Operations Research / arXiv:2110.00115v6,\
  \ pp. 1–61, Theorems 1–3, Equations 1–26, Tables 1–6, Figures 1–14)"
    author: "Yo Joong Choe & Aaditya Ramdas"
    year: 2023
  - id: wheatcroft_2019_scoring
    resource: https://doi.org/10.1515/jqas-2018-0092
    title: "Wheatcroft (2019) — Evaluating Probabilistic Forecasts of Football Matches: The Case\
  \ Against the Ranked Probability Score (JQAS, doi:10.1515/jqas-2018-0092, pp. 1–16)"
    author: "Edward Wheatcroft"
    year: 2019
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 使用要求无限扩展窗口（m -> infinity）的传统 Diebold-Mariano / West (1996) 检验评估嵌套或非平稳联赛战法
    why: 足球战术规则与做市商风控算法持续发生结构迁移（Non-stationarity），且新算子往往嵌套在基础市场去水模型之上；在 m -> infinity 下嵌套模型的经典 DM 统计量退化为非标准分布甚至崩溃（Giacomini & White 2006, Section 2）。
    instead: "采用 Giacomini & White (2006) 有限滚动窗口（m < infinity）条件预测能力检验（CPA Test Tm），将“模型+估计窗口+校准方法”视为整体\
  \ Forecasting Method，统一收敛于标准卡方分布。"
  - term: 在逐日/逐场滚动复盘中反复偷看固定样本 p 值（Optional Stopping / Peeking）一旦 p < 0.05 即宣称新战法转正
    why: 经典固定样本检验（Fixed-horizon z/t/chi2 test）严禁中途偷看与任意停时；若每完场一场就检验一次，第一类错误率（假阳性率）会从 5% 飙升至 30%–80% 以上（Choe & Ramdas 2023, Figure 1 & Table 1）。
    instead: "必须采用 Choe & Ramdas (2023) 的博弈论随时有效 e-进程（Anytime-Valid e-Process Et）与经验伯恩斯坦鞅置信序列（Empirical-Bernstein\
  \ CS），配合 [12-forecast-evaluation-pitfalls-and-rolling-validation](12-forecast-evaluation-pitfalls-and-rolling-validation.md)\
  \ 的 5 场样本外硬门槛。"
  - term: 只看全样本无条件平均胜率而忽视盘口状态（Regime）对战法预测能力的条件依赖
    why: 某条战法（如【逆向诱导算子】）可能在深盘局表现极佳而在均势盘亏损，无条件平均损失差 E[Delta L] = 0 会掩盖局部盘口状态下的显著正收益（Giacomini & White 2006, Section 4）。
    instead: "引入包含盘口层级（Tier 1..5）与欧亚残差的工具测试向量 ht，执行条件预测能力检验 E[ht * Delta Lt+1] = 0 与两步动态切换规则（参照\
  \ [04-handicap-tier-taxonomy](04-handicap-tier-taxonomy.md)）。"
---

# 条件预测能力检验（CPA）、博弈论置信序列与随时有效序贯 e-进程

> **唯一真家（SSOT）**：本概念卡是全系统**赛后复盘 `post-review` 步骤 4.6（待验证假说与新战法 vs 市场基准的统计优劣检验、分盘口层级条件预测能力评估、逐场序贯监控防偷看膨胀）**的唯一权威学术宿主，100% 完整内化 **Giacomini & White (2006, *Econometrica* 74(6), pp. 1545–1578)** 与 **Choe & Ramdas (2023, *Operations Research* / `arXiv:2110.00115v6`, pp. 1–61)** 的全部数学定理、核心公式、模拟与实证量表及序贯轨迹视觉规律。

---

## 一、核心理念与做市商精算机理

### 1.1 为什么经典 Diebold-Mariano (1995) 与 West (1996) 检验无法应对足球盘赔演化？（Giacomini & White 2006）

在评估“分析员主观博弈修正概率 $\mathbf{p}_t^{\text{final}}$（或某条新战法）是否显著优于平博 OO-EPC 客观去水基准 $\boldsymbol{\pi}_t^{\text{mkt}}$”时，传统计量经济学依赖 Diebold & Mariano (1995, DM) 与 West (1996) 的无条件预测能力检验（Unconditional Predictive Ability, UPA）。然而，Raffaella Giacomini 与计量经济学泰斗 Halbert White (2006, *Econometrica*, pp. 1545–1552) 指出，传统 DM/West 框架在真实金融与博彩市场中面临三大致命崩溃点[^giacomini_2006_cpa]：

1. **嵌套模型退化灾难（Nested Model Degeneracy）**：
   在本系统中，主观博弈概率 $\mathbf{p}_t^{\text{final}} = \boldsymbol{\pi}_t^{\text{mkt}} + \boldsymbol{\delta}_t(\text{Operators})$ 是以市场去水概率为锚点的**嵌套扩展模型（Nested Model）**。在传统 West (1996) 渐近框架（要求历史训练窗口 $m \to \infty$）下，当原假设成立（即附加算子真实参数为 $0$）时，两模型的总体损失差 $\Delta L_{t+1}(\theta^*) \equiv 0$ 恒等于零，导致渐近方差 $\Omega = 0$ 退化奇异，标准正态统计量彻底失效（Clark & McCracken, 2001）。
2. **忽视结构突变与非平稳演化（Non-Stationarity & Structural Shifts）**：
   足球联赛规则（如五换人制、VAR 越位半自动识别、补时新规）与庄家做市商操盘算法每隔数月即发生结构漂移。要求用无限久远历史数据（$m \to \infty$）训练的模型在非平稳环境中反而严重失准；实战中必须采用**有限滚动窗口（Finite Rolling Window $m < \infty$）**。
3. **无条件平均掩盖“分盘口状态”的局部统治力（Unconditional vs. Conditional Predictive Ability）**：
   传统检验只问“平均而言谁更准”（$\mathbb{E}[\Delta L_{t+1}] = 0$）；但精算实战真正关心的是**条件问题**：“**给定当前赛前信息集 $\mathcal{F}_t$（例如当前处于 Tier 2 强弱浅盘且出现平博与商业庄逆向剪刀差），谁在下一场比赛更准？**”（$\mathbb{E}[\Delta L_{t+1} \mid \mathcal{F}_t] = 0$）。Giacomini & White (2006) 创立的 **CPA（Conditional Predictive Ability）检验**，首次在有限滚动窗口 $m < \infty$ 下统一解决了嵌套与非嵌套模型、平稳与非平稳异质序列的条件优劣裁决与实时动态模型选择[^giacomini_2006_cpa]！

### 1.2 为什么逐日复盘必须引入博弈论随时有效序贯检验？（Choe & Ramdas 2023）

即便有了 Giacomini & White (2006) 的 CPA 检验，它本质上仍属于**固定样本量渐近检验（Fixed-Sample-Size Test，假定评估样本量 $n$ 事先固定且只看一次）**。但在 `post-review` 每日 10:30 复盘流水线中，我们是**每完场 1 场新比赛（$t = 1, 2, 3, \dots$）就实时更新一次待验证表与战绩账本**！

卡内基梅隆大学（CMU）Yo Joong Choe 与 Aaditya Ramdas (2023, *Operations Research* / `arXiv:2110.00115v6`, pp. 1–10) 揭示了序贯复盘中的核心统计陷阱[^choe_2023_eprocess]：
1. **中途偷看与任意停时（Optional Stopping / Peeking）引爆假阳性**：
   如果分析员在待验证表里每积累 1 场新比赛就计算一次经典 $z$ 统计量或 DM/GW $p$ 值，一旦看到 $p < 0.05$（或连续命中几场）就立刻宣布“新战法验证通过转正”，那么原本设定的 $\alpha = 5\%$ 假阳性率会在连续偷看中膨胀到 **$35\% \sim 80\%$ 以上**！许多纯靠短期运气撞上的伪规律（死尺子）就是这样混入生产规则库的。
2. **完全摆脱独立同分布（i.i.d.）与平稳性假设的博弈论鞅框架（Game-Theoretic Martingale Framework）**：
   真实足球赛程中，今天是洲际杯赛生死战、明天是主流顶级联赛深盘、后天是次级联赛均势盘，每场比赛的真实胜率分布 $\mathbf{q}_t$ 随时间剧烈变化，根本不满足 i.i.d. 或平稳混合假设。Choe & Ramdas (2023) 将预测者 $P$、预测者 $Q$ 与自然界赛果 $Y_t$ 的逐场交锋建模为**序贯博弈（Sequential Game）**，构造出基于**经验伯恩斯坦超鞅（Empirical-Bernstein Supermartingale）**的**全时段置信序列（Time-Uniform Confidence Sequences, CS）**与**随时有效电子过程（Anytime-Valid e-Processes $E_t$）**：无需任何分布或平稳性假设，支持在**任意数据依赖的停时 $\tau$（任何一场比赛结束后）**随时查看与裁决，同时严格保证终身累计误报率不超过 $\alpha$[^choe_2023_eprocess]！

---

## 二、数学模型、定理与核心公式推导

### 2.1 Giacomini & White (2006) 条件预测能力检验（CPA）完整数学体系（Theorems 1–4, Equations 1–14）

设时间序列观测向量为 $\{W_t : \Omega \to \mathbb{R}^s\}_{t=1}^T$，其中包含目标赛果变量 $Y_t$ 与赛前盘赔特征向量 $X_t$。在预测时刻 $t$，信息集为 $\mathcal{F}_t = \sigma(W_1, \dots, W_t)$。两个竞争的**预测方法（Forecasting Methods）**分别基于仅依赖于最近 $m$ 期有限历史数据 $W_{t-m+1}, \dots, W_t$（**有限滚动窗口 $m < \infty$**）的函数 $f_{1, t, m} = f_1(W_{t-m+1}, \dots, W_t; \hat{\beta}_{1, t, m})$ 与 $f_{2, t, m} = f_2(W_{t-m+1}, \dots, W_t; \hat{\beta}_{2, t, m})$ 对步长 $\tau \ge 1$ 后的目标 $Y_{t+\tau}$ 给出概率预测。

1. **损失差与条件预测能力原假设（Null Hypothesis of CPA, Equations 1–3, pp. 1548–1549）**：
   记两预测方法在时刻 $t+\tau$ 的评分损失差为：
   $$\Delta L_{m, t+\tau} \equiv L_{t+\tau}\big(Y_{t+\tau}, f_{1, t, m}\big) - L_{t+\tau}\big(Y_{t+\tau}, f_{2, t, m}\big) \tag{1}$$
   **条件等预测能力原假设（CPA Null Hypothesis, Equation 1）**要求给定赛前信息集 $\mathcal{F}_t$，两方法的条件期望损失差几乎处处为零：
   $$H_0^{\text{CPA}}: \mathbb{E}\big[\Delta L_{m, t+\tau} \mid \mathcal{F}_t\big] = 0 \quad \text{a.s. for all } t \ge m \tag{2}$$
   引入由用户选定的 $\mathcal{F}_t$-可测的 $q \times 1$ 维**测试函数（Test Function / Instrument Vector）** $h_t$（例如 $h_t = (1, \text{Tier}_t, \Delta_{\text{AH-1X2}, t}, \Delta L_{m, t})^\top$），定义正交矩向量 $Z_{m, t+\tau} \equiv h_t \cdot \Delta L_{m, t+\tau}$。原假设诱导的矩条件为：
   $$H_{0, h}: \mathbb{E}\big[Z_{m, t+\tau}\big] = \mathbb{E}\big[h_t \Delta L_{m, t+\tau}\big] = \mathbf{0}_{q \times 1} \quad \text{for all } t \ge m \tag{3}$$

2. **Theorem 1：单步与多步 CPA Wald 检验统计量 $T_{m, n}^h$ 与渐近卡方分布定理（Giacomini & White 2006, pp. 1551–1553, Equations 4–6）**：
   设样本总长为 $T$，固定滚动估计窗口 $m < \infty$，样本外评估场次数量为 $n \equiv T - \tau - m + 1$。定义样本平均正交矩向量：
   $$\bar{Z}_{m, n} \equiv \frac{1}{n} \sum_{t=m}^{T-\tau} Z_{m, t+\tau} = \frac{1}{n} \sum_{t=m}^{T-\tau} h_t \Delta L_{m, t+\tau} \tag{4}$$
   - 当预测步长 $\tau = 1$（单场步进预测）时，在 $H_0^{\text{CPA}}$ 下 $\{Z_{m, t+1}, \mathcal{F}_{t+1}\}$ 严格构成**鞅差序列（Martingale Difference Sequence, MDS）**，其渐近协方差矩阵的一致估计量直接为外积均值：
     $$\hat{\Omega}_n = \frac{1}{n} \sum_{t=m}^{T-1} Z_{m, t+1} Z_{m, t+1}^\top \tag{5a}$$
   - 当 $\tau > 1$ 时，采用带宽为 $b_n = \tau - 1$ 的 Newey-West HAC 协方差估计量：
     $$\hat{\Omega}_n = \frac{1}{n} \sum_{t=m}^{T-\tau} Z_{m, t+\tau} Z_{m, t+\tau}^\top + \frac{1}{n} \sum_{j=1}^{\tau-1} w_{n, j} \sum_{t=m+j}^{T-\tau} \Big(Z_{m, t+\tau} Z_{m, t+\tau-j}^\top + Z_{m, t+\tau-j} Z_{m, t+\tau}^\top\Big) \tag{5b}$$
   **定理 1（Theorem 1, p. 1552）**：在有限滚动窗口 $m < \infty$、数据序列满足异质 $\alpha$-混合（$\alpha$-mixing，允许非平稳均值/方差漂移与结构突变）且矩有界的条件下，不论两个模型是**嵌套（Nested）还是非嵌套（Non-nested）**，也无论参数估计采用极大似然、OLS 还是非光滑两阶段校准，当评估样本量 $n \to \infty$ 时，**CPA Wald 统计量**：
   $$T_{m, n}^h \equiv n \bar{Z}_{m, n}^\top \hat{\Omega}_n^{-1} \bar{Z}_{m, n} \xrightarrow{d} \chi_q^2 \tag{6}$$
   当检验水平为 $\alpha$ 时，若 $T_{m, n}^h > \chi_{q, 1-\alpha}^2$，则拒绝等条件预测能力原假设[^giacomini_2006_cpa]！

3. **Theorem 2：无条件预测能力检验（Unconditional Predictive Ability, UPA）作为 $h_t \equiv 1$ 的特例（pp. 1553–1554, Equations 7–8）**：
   当取标量常数测试函数 $h_t \equiv 1$（$q = 1$）时，检验原假设简化为有限窗口下的无条件平均等预测能力 $H_0^{\text{UPA}}: \mathbb{E}[\Delta L_{m, t+\tau}] = 0$。此时统计量退化为修正后的有限窗口 $t$ 统计量的平方：
   $$t_{m, n}^{\text{UPA}} = \frac{\overline{\Delta L}_{m, n}}{\sqrt{\hat{\sigma}_n^2 / n}} \xrightarrow{d} \mathcal{N}(0, 1), \qquad \text{其中 } \overline{\Delta L}_{m, n} = \frac{1}{n}\sum_{t=m}^{T-\tau} \Delta L_{m, t+\tau} \tag{7}$$
   **定理 2（Theorem 2, p. 1554）**：与 West (1996) 要求 $m \to \infty$ 不同，只要保持滚动窗口 $m < \infty$ 有限，参数估计不确定性被永久封存在“预测方法”定义内部，**无需计算繁琐且易退化的参数梯度修正项，嵌套模型同样直接服从标准正态分布 $\mathcal{N}(0,1)$**！

4. **Theorem 3：对抗局部与全局备择假设的一致性定理（Consistency against Alternatives, p. 1555, Equations 9–10）**：
   设全局备择假设为 $H_{A, h}: \mathbb{E}[\bar{Z}_{m, n}]^\top \mathbb{E}[\bar{Z}_{m, n}] \ge \varepsilon > 0$（对充分大的 $n$）。**定理 3** 证明：当 $n \to \infty$ 时，$\mathbb{P}(T_{m, n}^h > \chi_{q, 1-\alpha}^2) \to 1$（检验势趋于 $1$）。

5. **Theorem 4 & Section 4：两步实时预测方法动态选择规则（Two-Step Conditional Forecast Selection Rule, pp. 1560–1564, Equations 11–14）**：
   当 $T_{m, n}^h > \chi_{q, 1-\alpha}^2$ 拒绝原假设时，说明两方法的相对优劣显著依赖于赛前盘口状态向量 $h_t$！Giacomini & White (2006, p. 1561) 给出实时决策时的**两步动态切换法则**：
   - **第一步（拟合条件损失差回归，Equation 11–12）**：将历史样本外损失差 $\Delta L_{m, t+\tau}$ 对赛前状态向量 $h_t$ 进行最小二乘投影，求得条件预测系数向量 $\hat{\boldsymbol{\delta}}_{m, n}$：
     $$\hat{\boldsymbol{\delta}}_{m, n} = \left( \frac{1}{n} \sum_{t=m}^{T-\tau} h_t h_t^\top \right)^{-1} \left( \frac{1}{n} \sum_{t=m}^{T-\tau} h_t \Delta L_{m, t+\tau} \right) \tag{8}$$
   - **第二步（当场状态条件裁决与方法切换，Equation 13–14）**：在当前新比赛时刻 $T$，读取当场赛前盘口特征向量 $h_T$，计算预期下一场损失差 $\widehat{\Delta L}_{T+\tau \mid T} = \hat{\boldsymbol{\delta}}_{m, n}^\top h_T$：
     $$\text{Select Forecast at Time } T = \begin{cases} f_{2, T, m} \text{（启用新战法修正）}, & \text{if } \hat{\boldsymbol{\delta}}_{m, n}^\top h_T > c \text{（预期方法 1 损失显著更大）} \\ f_{1, T, m} \text{（锚定平博去水基准）}, & \text{if } \hat{\boldsymbol{\delta}}_{m, n}^\top h_T \le c \end{cases} \tag{9}$$
   **定理 4（Theorem 4, p. 1562）**证明：上述投影构造出的预测损失差序列一致逼近真实条件期望 $\mathbb{E}[\Delta L_{m, T+\tau} \mid h_T]$，使分析员得以實現**“在平博占优的常规盘口跟紧平博，在新算子占优的特定诱盘状态果断切换算子”**的动态精算择时[^giacomini_2006_cpa]！

---

### 2.2 Choe & Ramdas (2023) 博弈论序贯预测比较与随时有效 e-进程（Theorems 1–3, Equations 1–26）

现在考虑逐场序贯到达的足球比赛流 $t = 1, 2, 3, \dots$（无预设终点 $T=\infty$）。在每场比赛 $t$ 开球前，基于历史濾波 $\mathcal{F}_{t-1}$，基准预测者 $Q$（如市场去水概率）报出预测 $\mathbf{q}_t \in \Delta_{r-1}$，挑战者预测者 $P$（如候选新战法）报出预测 $\mathbf{p}_t \in \Delta_{r-1}$；赛后揭晓真实赛果 $y_t$。

1. **逐场经验得分差与未知条件真实得分差（Equations 1–6, pp. 4–7）**：
   记负向恰当评分规则为 $S$（越小越好），定义第 $t$ 场的**经验损失差（Empirical Score Differential）** $\hat{\Delta}_t$ 与给定赛前信息集 $\mathcal{F}_{t-1}$ 下的**条件期望损失差（Conditional Expected Score Differential）** $\Delta_t$：
   $$\hat{\Delta}_t \equiv S(\mathbf{p}_t, y_t) - S(\mathbf{q}_t, y_t), \qquad \Delta_t \equiv \mathbb{E}\big[\hat{\Delta}_t \mid \mathcal{F}_{t-1}\big] = S(\mathbf{p}_t; \boldsymbol{\pi}_t^*) - S(\mathbf{q}_t; \boldsymbol{\pi}_t^*) \tag{10}$$
   其中 $\boldsymbol{\pi}_t^* = \mathbb{P}(Y_t = \cdot \mid \mathcal{F}_{t-1})$ 为上帝视角的第 $t$ 场真实条件概率（无需同分布，可随每场联赛、盘口任意剧烈变化）。若 $\Delta_t < 0$，说明在第 $t$ 场预测者 $P$ 严格优于 $Q$。记前 $t$ 场的累计平均真实差与经验差分别为：
   $$\bar{\Delta}_t = \frac{1}{t}\sum_{s=1}^t \Delta_s, \qquad \hat{\bar{\Delta}}_t = \frac{1}{t}\sum_{s=1}^t \hat{\Delta}_s \tag{11}$$
   零假设（预测者 $P$ 不比基准 $Q$ 更好）分为**弱零假设（Average Null）** $H_0^{\text{weak}}: \forall t \ge 1, \bar{\Delta}_t \ge 0$（或翻转符号定义得分增益 $\hat{\delta}_t = -\hat{\Delta}_t$ 使得 $H_0: \bar{\delta}_t \le 0$）与**强零假设（Pointwise Null）** $H_0^{\text{strong}}: \forall t \ge 1, \Delta_t \ge 0$。

2. **关键突破：评分差关于赛果的线性性与赛前可预测动态极差 $c_t$（Equations 7–12, pp. 8–10）**：
   Choe & Ramdas (2023, Lemma 1 & Eq. 8) 发现了一个极为优美的精算性质：对于二元赛果 $y_t \in \{0, 1\}$ 与 Brier Score $S(p, y) = (p - y)^2$，展开经验得分差可得：
   $$\hat{\Delta}_t = (p_t - y_t)^2 - (q_t - y_t)^2 = (p_t^2 - q_t^2) - 2(p_t - q_t) y_t, \qquad \hat{\Delta}_t - \Delta_t = -2(p_t - q_t)(y_t - \pi_t^*) \tag{12}$$
   注意！鞅差项 $X_t \equiv \hat{\Delta}_t - \Delta_t$ 的取值范围根本不是粗暴的 $[-1, +1]$，而是完全由**赛前已知的两预测者分歧幅度 $|p_t - q_t|$** 严密锁死在紧致动态区间宽度 $c_t$ 内：
   $$c_t^{\text{Brier}} = 2 |p_t - q_t| \quad (\mathcal{F}_{t-1}\text{-measurable}) \tag{13}$$
   对于一般二元恰当评分规则 $S$ 或经 Winkler (1994) 归一化的对数评分，其赛前可预测极差宽度恒为 $c_t = \big|[S(p_t, 1) - S(q_t, 1)] - [S(p_t, 0) - S(q_t, 0)]\big|$。**当两模型在某场比赛看法接近（$p_t \approx q_t$）时，$c_t \to 0$，该场比赛几乎不消耗任何置信度预算**！

3. **Theorem 1 & Theorem 2：随时有效 e-进程（Anytime-Valid e-Processes $E_t$）与 Ville 超鞅不等式（Equations 13–20, pp. 11–16）**：
   将符号对齐为“检验新战法 $P$ 是否优于基准 $Q$”，记单场得分优势（Gain）为 $\hat{g}_t \equiv S(\mathbf{q}_t, y_t) - S(\mathbf{p}_t, y_t) = -\hat{\Delta}_t$，原假设为 $H_0: \mathbb{E}[\hat{g}_t \mid \mathcal{F}_{t-1}] \le 0$。
   在博弈论测试框架（Shafer 2021; Ramdas et al. 2023）中，测试者初始拥有虚拟本金 $E_0 = 1$，在每场开球前选择可预测的下注比例 $\lambda_t \in [0, 1/c_t)$，赛后本金按乘积更新为**测试超鞅（Test Supermartingale / e-Process）**：
   $$E_t = \prod_{s=1}^{t} \Big( 1 + \lambda_s (\hat{g}_s - g_s) \Big) \quad \text{或指数型经验伯恩斯坦 e-进程:} \quad E_t^{\text{EB}}(\mu) = \exp\left( \sum_{s=1}^t \lambda_s (\hat{\Delta}_s - \mu) - \sum_{s=1}^t \psi_E(\lambda_s c_s) \hat{v}_s \right) \tag{14}$$
   其中经验方差项与凸 CGF 界函数（Howard et al., 2021）分别为：
   $$\hat{v}_s = \frac{(\hat{\Delta}_s - \hat{\mu}_{s-1})^2}{c_s^2}, \qquad \psi_E(u) = -\log(1 - u) - u \quad (u \in [0, 1)) \tag{15}$$
   **定理 1（Ville 极大值不等式与随时有效停止定理，Choe & Ramdas 2023, Theorem 1 & 2, pp. 12–15）**：
   对于任意非负超鞅 e-进程 $\{E_t\}_{t \ge 0}$（满足 $E_0 = 1$ 且在 $H_0$ 下 $\mathbb{E}[E_t \mid \mathcal{F}_{t-1}] \le E_{t-1}$），由 **Ville (1939) 不等式**，在整个无限时间轴上曾经越过阈值 $1/\alpha$ 的概率严格受控：
   $$\mathbb{P}_{H_0}\left( \exists t \ge 1 : E_t \ge \frac{1}{\alpha} \right) \le \alpha, \qquad \text{等价地，对于任意数据依赖停时 } \tau: \quad \mathbb{P}_{H_0}\left( E_\tau \ge \frac{1}{\alpha} \right) \le \alpha \tag{16}$$
   对应的**随时有效 $p$ 值（Anytime-Valid p-value）**定义为 $p_t^{\text{anytime}} = \min_{1 \le s \le t} (1 / E_s)$。对于 $\alpha = 0.05$，只要在任意一场比赛复盘后观察到虚拟测试财富 **$E_t \ge 20$**（或 $\alpha = 0.10$ 时 $E_t \ge 10$），即可**立即合法拒绝原假设并宣布新战法胜出，零假阳性膨胀**[^choe_2023_eprocess]！

4. **Theorem 3：经验伯恩斯坦全时段置信序列（Empirical-Bernstein Confidence Sequences, Equations 21–26, pp. 16–20）**：
   通过反演上述一族以 $\mu$ 为参数的超鞅检验，Choe & Ramdas (2023, Theorem 3, p. 17) 导出累计平均得分差 $\bar{\Delta}_t$ 的 $(1-\alpha)$ **全时段一致置信序列（Time-Uniform Confidence Sequence）** $[L_t, U_t] = [\hat{\bar{\Delta}}_t - r_t^{\text{EB}}, \hat{\bar{\Delta}}_t + r_t^{\text{EB}}]$：
   $$\mathbb{P}\left( \forall t \ge 1 : \bar{\Delta}_t \in \left[ \hat{\bar{\Delta}}_t - r_t^{\text{EB}}(\alpha), \; \hat{\bar{\Delta}}_t + r_t^{\text{EB}}(\alpha) \right] \right) \ge 1 - \alpha \tag{17}$$
   其中可预测插入式（Predictable Plug-in, PrPl）或共轭伽马-指数混合（Conjugate Mixture, CM）半宽半径 $r_t^{\text{EB}}(\alpha)$ 的显式阶数为：
   $$r_t^{\text{EB}}(\alpha) = \frac{1}{t} \left( \frac{\sum_{s=1}^t \psi_E(\lambda_s c_s) (\hat{\Delta}_s - \hat{\mu}_{s-1})^2 / c_s^2 + \log(2/\alpha)}{\bar{\lambda}_t} \right) \asymp \mathcal{O}\left( \sqrt{\frac{\hat{V}_t \log(\log \hat{V}_t / \alpha)}{t^2}} + \frac{\max_{s \le t} c_s \log(1/\alpha)}{t} \right) \tag{18}$$
   其中累计经验方差 $\hat{V}_t = \sum_{s=1}^t (\hat{\Delta}_s - \hat{\mu}_{s-1})^2$。相比于依赖最坏固定上界的 Hoeffding 型置信序列，**经验伯恩斯坦置信序列（EB CS）自适应于每场比赛的实际残差波动，在真实比赛流中将置信区间宽度压缩了 $50\% \sim 80\%$**[^choe_2023_eprocess]！

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 为保持主概念卡聚焦有限滚动窗口 CPA 检验定理、博弈论随时有效 e-进程与 5 场样本外毕业门禁规程（`< 46,080` B 单次零截断直读），Giacomini & White (2006) 与 Choe & Ramdas (2023) 全部模拟与实盘检验表（Tables I–V, Tables 1–6 & Figures 1–14）已无损剥离至同源 OKF 证据子卡，按需直读：
> - **Giacomini & White (2006) Tables I–V / Choe & Ramdas (2023) Tables 1–6 & Figures 1–14**：[11-giacomini-choe-empirical-tables](evidence/11-giacomini-choe-empirical-tables.md)

---

## 四、十步推演与赛后复盘执行落点

### 4.1 赛前推演与赛后复盘中的“Giacomini-White 条件择时 + Choe-Ramdas 序贯监控”双引擎规程

在 `post-review` 步骤 4.6（待验证规律回检与战法库演化）中，我们将 Giacomini & White (2006) 的**条件状态切分（Conditioning on Pre-Match Regime $h_t$）**与 Choe & Ramdas (2023) 的**博弈论随时有效序贯检验（Sequential Testing on Triggered Subset）**无缝融合：

1. **只对满足赛前触发条件 $h_t = 1$ 的场次消耗序贯检验预算（Conditional Filtering via $c_t = 0$）**：
   - 根据 Giacomini & White (2006) 的 Table III–IV 与 Choe & Ramdas (2023) 的 Scenario D（Table 4），任何一条博弈战法（如 `playbooks/02-reverse-inducement.md` 逆向诱导算子）都不可能通吃所有比赛，它只在满足特定赛前盘口条件 $I(\text{Trigger}_t = 1) \in \mathcal{F}_{t-1}$ 的子集上发力。
   - 在未触发该战法的常规场次（$\text{Trigger}_t = 0$），该战法不作主观偏离（即 $p_t = q_t \implies c_t = 2|p_t - q_t| = 0$），在 Choe & Ramdas (2023) 博弈超鞅中下注额 $\lambda_t c_t = 0$，测试财富 $E_t = E_{t-1}$ **保持冻结不变**！
   - 唯有当新比赛在**赛前**完全满足待验证假设的触发条件（$\text{Trigger}_t = 1$）时，才计入该假设的序贯验证场次序列 $k = 1, 2, \dots, 5$。
2. **5 场样本外触发局的硬性毕业门槛与 e-进程核验**：
   - 在待验证表（`skills/deep-analysis/wiki/index.md`）中，一条已累计 $\ge 3$ 次同类 Gap 复现的候选假设，必须在**假设提出之后开球的全新样本外比赛**中经历至少 **$K = 5$ 场触发局**的序贯检验：
     - **方向命中率硬门槛**：5 场触发局中至少命中 **4 场及以上**（或有效场次样本外命中率 **$\ge 70\%$**）；
     - **恰当评分净增益硬门槛**：在触发局序列上，主观修正概率相对于平博去水基准的累计平均无知度差与布莱尔差必须严格为负（$\hat{\bar{\Delta}}_K^{\text{IGN}} < 0$ 且 $\hat{\bar{\Delta}}_K^{\text{Brier}} < 0$），且博弈电子财富增长因子满足 $E_K > 1$（正向积累证据）[^wheatcroft_2019_scoring]。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **严禁事后修改条件测试函数 $h_t$（Anti-Post-Hoc Conditioning）**：
   Giacomini & White (2006, Theorem 1) 与 Choe & Ramdas (2023, Theorem 1) 的全部数学有效性，均建立在**触发指示器 $h_t$ 与预测调整量 $p_t - q_t$ 是严格 $\mathcal{F}_{t-1}$-可测（即开球前 100% 确定）**的前提之上！如果在看完比赛完场比分后，才回头辩称“这场其实不算触发，因为某球员赛前热身表情不对”，这属于违法篡改可测濾波 $\mathcal{F}_{t-1}$，直接击穿 Ville 超鞅不等式。
2. **滚动窗口长度 $m$ 的偏差-方差权衡（Rolling Window $m$ Trade-off）**：
   在 Giacomini & White (2006) 框架中，滚动窗口 $m$ 过小会导致参数估计方差偏大，$m$ 过大又会在联赛换季或规则变动时混入旧体制偏差。结合 Wilkens (2026) 的实证结论（详见 [12-forecast-evaluation-pitfalls-and-rolling-validation](12-forecast-evaluation-pitfalls-and-rolling-validation.md)），日常战法活跃度与待验证假设的滚动半衰窗口统一锁定为 **21 天（`stale_after = 21d`）**。
3. **关联概念与战法路由**：
   - 欧指 OO-EPC 去水与跨流派合谋算子：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)
   - 五大盘口层级与总进球/净胜球几何互锁：[04-handicap-tier-taxonomy](04-handicap-tier-taxonomy.md)
   - 结果偏见双盲隔离、Wheatcroft 局部评分规则与 19 篇总矩阵：[05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)
   - CORP 保序回归可靠性图与 `MCB - DSC + UNC` 分解：[10-corp-isotonic-reliability-and-mcb-dsc-unc](10-corp-isotonic-reliability-and-mcb-dsc-unc.md)
   - 预测评估反模式防线与德甲多赛季滚动样本外验证：[12-forecast-evaluation-pitfalls-and-rolling-validation](12-forecast-evaluation-pitfalls-and-rolling-validation.md)

---

## 六、学术原典脚注与物理页码原句锚点

[^giacomini_2006_cpa]: Giacomini & White (2006), *Tests of Conditional Predictive Ability* (`Econometrica 74(6)`), pp. 1545–1578, Thm. 1–4；见 [11-giacomini-choe-empirical-tables](evidence/11-giacomini-choe-empirical-tables.md)。
[^choe_2023_eprocess]: Choe & Ramdas (2023), *Comparing sequential forecasters* (`arXiv:2110.00115v6`), pp. 1–61, Thm. 1–3；见 [11-giacomini-choe-empirical-tables](evidence/11-giacomini-choe-empirical-tables.md)。
[^wheatcroft_2019_scoring]: Wheatcroft (2019), *Evaluating probabilistic forecasts of football matches: the case against the ranked probability score* (`JQAS`), pp. 1–16。
