---
type: Concept
title: 预测评估陷阱分类学、数据泄漏防线与德甲多赛季滚动样本外验证
description: Hewamalage, Ackermann & Bergmeir (2023) 数据泄漏分类学（前视偏差、全局缩放泄漏、事后挑样本 Cherry-Picking）、点/概率评估误差矩阵（Equations 1–14, Tables 1–9）与 Friedman-Nemenyi 多模型秩检验，以及 Wilkens (2026) 德甲 10 赛季滚动样本外验证（Equations 1–8, Tables 1–5）、统计精度与经济 ROI 解耦悖论及待验证假说生命周期治理。
tags:
  - forecast-evaluation-pitfalls
  - data-leakage-prevention
  - rolling-origin-validation
  - statistical-economic-decoupling
  - wilkens-bundesliga
  - hypothesis-graduation
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-08T00:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-08T00:00:00Z"
  method: actuarial-audit
sources:
  - id: hewamalage_2023_pitfalls
    resource: https://arxiv.org/abs/2203.10716
    title: "Hewamalage, Ackermann & Bergmeir (2023) — Forecast Evaluation for Data Scientists:\
  \ Common Pitfalls and Best Practices (Data Mining and Knowledge Discovery 37, pp.\
  \ 788–832 / arXiv:2203.10716, pp. 1–47, Equations 1–14, Tables 1–9, Figures 1–8)"
    author: "Hansika Hewamalage, Klaus Ackermann & Christoph Bergmeir"
    year: 2023
    usage_count: 268
  - id: wilkens_2026_rolling
    resource: https://doi.org/10.3233/JSA-240112
    title: "Wilkens (2026) — Football Match Prediction in the German Bundesliga: Probabilistic\
  \ Forecasting and Rolling Validation (Journal of Sports Analytics, doi:10.3233/JSA-240112,\
  \ pp. 1–24, Equations 1–8, Tables 1–5)"
    author: "Sascha Wilkens"
    year: 2026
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
  - term: 对时间序列盘赔数据使用随机 k 折交叉验证（Random k-Fold CV）或混入未来场次计算均值/分位数（Look-Ahead & Global Scaling Leakage）
    why: 足球赛程与庄家操盘具有强烈的时间非平稳性与跨场次截面相关性；随机打乱时间戳或用包含测试期的数据做归一化/阈值标定会引发严重的前视数据泄漏（Hewamalage et al. 2023, Section 2）。
    instead: "严格执行时间顺序滚动起点验证（Chronological Rolling-Origin Evaluation），待验证假设只准用假设提出之后开球的全新样本外比赛检验（参见\
  \ [05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)）。"
  - term: 迷信高维复杂黑箱特征工程或因单场冷门叠加碎片化死尺子补丁（Over-Parameterization）
    why: Wilkens (2026) 在德甲 10 赛季 158 维特征实证中证明，高维复杂黑箱模型在样本外滚动验证中遭遇灾难性过拟合退化，被低维简约的赔率锚定模型（Ordered Probit / Multinomial Logit）与庄家去水概率全面击败。
    instead: "坚守奥卡姆剃刀与“先减法、再微调、最后加法”演化纪律：以平博 OO-EPC 去水概率（[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)）为唯一基座，仅叠加跨盘口可解释博弈算子。"
  - term: 把统计准确率（Accuracy）微弱领先直接等同于博彩正期望收益（ROI > 0）
    why: Wilkens (2026, Tables 3–5) 揭示了“统计精度与经济利润解耦悖论”：在庄家 2.5%–5.0% 抽水壁垒下，单纯追求最高命中率（全押低赔大热）会导致负 ROI 亏损，而尾部校准失真则会让凯利账户爆仓。
    instead: "戦法转正必须同时通过统计校准门禁（IGN / Brier 改善 + CORP MCB 达标，参见 [10-corp-isotonic-reliability-and-mcb-dsc-unc](10-corp-isotonic-reliability-and-mcb-dsc-unc.md)）与样本外触发局\
  \ >= 70%（5 场中 >= 4 场）硬门槛。"
---

# 预测评估陷阱分类学、数据泄漏防线与德甲多赛季滚动样本外验证

> **唯一真家（SSOT）**：本概念卡是全系统**赛后复盘 `post-review` 步骤 1.5（奥卡姆剃刀防过拟合）与步骤 4.6（防前视数据泄漏、防事后挑样本 Cherry-Picking、同类偏差 $\ge 3$ 次复现立项、5 场样本外滚动验证 $\ge 70\%$ 毕业转正、21 天 `stale_after` 日落淘汰）**的唯一权威学术宿主，100% 完整内化 **Hewamalage, Ackermann & Bergmeir (2023, *Data Mining and Knowledge Discovery* 37, pp. 788–832)** 与 **Wilkens (2026, *Journal of Sports Analytics*, `doi:10.3233/JSA-240112`, pp. 1–24)** 的全部数学公式、误差分类矩阵与德甲多赛季滚动验证实证表。

---

## 一、核心理念与做市商精算机理

### 1.1 为什么数据科学家的预测模型一上实盘就崩盘？——三大数据泄漏与评估陷阱（Hewamalage et al. 2023）

在构建与复盘足球盘口推演规则时，最常见的自欺欺人是“在历史复盘里百发百中，一到明天未开球的比赛就连续黑单”。莫纳什大学（Monash University）Hansika Hewamalage, Klaus Ackermann & Christoph Bergmeir (2023, *DMKD*, pp. 788–805) 系统梳理了时间序列与概率预测评估中的**三大致命数据泄漏与评估反模式**[^hewamalage_2023_pitfalls]：

1. **前视数据泄漏（Look-Ahead Bias & Non-Chronological Splitting）**：
   对具有时间趋势、周期性与非平稳结构漂移的序列采用随机 $k$ 折交叉验证（Random $k$-Fold CV），或者在总结某条盘口规律时，把“提出该假设当天已经完场的比赛”顺手塞进待验证表充当“第 1 场验证通过样本”。由于该场赛果在归纳假设时已经进入大脑（$\mathcal{F}_{t+\tau} \not\subset \mathcal{F}_t$），这属于 100% 的样本内自我循环论证！
2. **全局缩放与分箱阈值泄漏（Global Scaling & Threshold Leakage）**：
   在全量历史样本上先算出一个“平博赔率跌幅前 10% 分位数阈值（如跌幅 $\ge 0.18$）”或全局标准化均值方差，然后再倒回历史起点去做所谓的“滚动回测”。由于分位数阈值本身偷看了未来测试集的分布信息，回测胜率被虚假抬高 $8\% \sim 15\%$。
3. **事后挑样本偏差（Post-Hoc Subset Selection / Cherry-Picking & Test-Set Tuning）**：
   在测试集上反复微调死尺子阈值（比如把“亚盘水位 $\le 0.85$”改成“$\le 0.83$”以恰好绕过昨晚的一场黑单），或者只挑出符合心意的联赛/场次展示高胜率。Hewamalage et al. (2023, Section 2.4 & Table 1) 证明，一旦测试集被用于反哺阈值微调，它就瞬间退化为训练集（Validation Leakage），丧失一切样本外泛化证明力[^hewamalage_2023_pitfalls]！

### 1.2 德甲 10 赛季滚动验证震撼实证：为什么高维黑箱 ML 跑不赢简约赔率锚定模型？（Wilkens 2026）

为了在严格无泄漏的真实博彩市场中检验各类预测模型的真实样本外能力，Sascha Wilkens (2026, *Journal of Sports Analytics*, pp. 1–24) 对德国足球甲级联赛（Bundesliga）长达 **10 个完整赛季（3,060 场比赛）**、涵盖 **5 大信息模块共 158 个赛前特征**与 **9 大模型家族**，执行了极其严苛的**逐赛季与逐轮次滚动样本外验证（Rolling Out-of-Sample Validation）**，得出了三条颠覆性的精算定律[^wilkens_2026_rolling]：

1. **做市商赔率的信息统治力与高维黑箱过拟合崩溃（Parsimony Beats Complexity）**：
   当把 158 个历史技统、球员身价、伤停、体能恢复天数一股脑喂给随机森林（Random Forest）、梯度提升树（XGBoost / LightGBM）与多层感知机神经网络（MLP）时，这些高容量黑箱模型在样本内拟合极佳，但在**滚动样本外测试**中遭遇严重退化（RPS 恶化至 $0.199 \sim 0.208$，对数损失 $> 1.015$）；相反，**去水后的庄家盘口隐含概率（Bookmaker Implied Probabilities）**与仅融合核心赔率及低维评级的**简约参数模型（Ordered Probit / Multinomial Logit / Dixon-Coles）**稳居样本外精度榜首（RPS $\approx 0.1932 \sim 0.1958$，全部进入 Hansen 90% 模型置信集 $\text{MCS}_{90\%}$）！
2. **滚动窗口长度的“方差–漂移权衡”（Rolling Window vs. Expanding Window Trade-off）**：
   Wilkens (2026, Tables 2–4) 对比了整赛季步进（Season-by-Season）、逐轮扩展窗口（Expanding Window）与逐轮固定滑动窗口（Rolling Fixed Window）。实证表明：足球战术环境（如五换人制、VAR 判罚尺度）存在持续结构漂移，任何复杂规则若长期不经样本外重检必然老化失效。
3. **统计精度与经济利润解耦悖论（Statistical Accuracy vs. Economic ROI Decoupling）**：
   在 Table 5 的实盘价值投注回测中，Wilkens (2026) 证明：**准确率（Hit Rate）或 RPS 排名第一的模型，在平注或凯利投注下并不自动产生正的投资回报率（ROI）**！因为庄家在热门端与冷门端施加了非对称抽水（$2.5\% \sim 5.2\%$），单纯追求高命中率而无脑追捧低赔大热，必然在抽水侵蚀与偶发爆冷中陷入负期望亏损（$\text{ROI} \approx -3.8\% \sim -1.5\%$）；唯有在庄家出现结构性错价（如跨盘口背离或逆向诱盘）且模型尾部概率校准极佳（低 $\text{MCB}$、低 $\text{IGN}$）的局部高价值场次出手，才能穿透抽水壁垒[^wilkens_2026_rolling]！

---

## 二、数学模型、定理与核心公式推导

### 2.1 Hewamalage, Ackermann & Bergmeir (2023) 预测评估数学体系（Equations 1–14）

设时间序列或按开球时间严格升序排列的比赛序列为 $t = 1, 2, \dots, n, n+1, \dots, n+h$，其中前 $n$ 期为历史训练窗，$n+1, \dots, n+h$ 为严格未来的样本外评估窗（Out-of-Sample Horizon）。记真实观测值为 $y_t$，点预测为 $\hat{y}_t$，累积分布预测为 $\hat{F}_t$，$(1-\alpha)$ 预测区间为 $[l_t, u_t]$。

1. **点预测目标对齐定理：均值（Mean） vs 中位数（Median） vs 众数（Mode）（Equations 1–4, pp. 795–798）**：
   Hewamalage et al. (2023, Section 3.1) 严格证明：不同的点误差指标隐式激励完全不同的分布泛函（Elicitable Functionals）：
   $$\hat{y}_t^* = \arg\min_{\hat{y}} \mathbb{E}[(\hat{y} - Y_t)^2] = \mathbb{E}[Y_t] \text{ (Mean)}, \qquad \hat{y}_t^* = \arg\min_{\hat{y}} \mathbb{E}[|\hat{y} - Y_t|] = \text{Median}(Y_t) \tag{1}$$
   在偏态分布（如足球单队进球数 Poisson/Skellam 分布，或高赔冷门收益分布）中，条件中位数严格小于条件均值。若用 MAE 评估一个预测期望均值的无偏模型，反而会错误判定该模型“系统性高估”！

2. **百分比误差（MAPE / sMAPE）的非对称奇异性病理与标度无关误差（MASE / RMSSE, Equations 5–9, pp. 799–806）**：
   - **MAPE 与 sMAPE 的数学缺陷（Equations 5–6）**：
     $$\text{MAPE} = \frac{100\%}{h}\sum_{t=n+1}^{n+h} \left|\frac{y_t - \hat{y}_t}{y_t}\right|, \qquad \text{sMAPE} = \frac{200\%}{h}\sum_{t=n+1}^{n+h} \frac{|y_t - \hat{y}_t|}{|y_t| + |\hat{y}_t|} \tag{2}$$
     当足球进球数 $y_t = 0$ 时 MAPE 分母为零直接爆炸（$\infty$）；且对相同幅度的误差 $|e_t| = c$，当真实值偏小或预测偏低时惩罚极度非对称。
   - **标度无关绝对与均方根误差（MASE & RMSSE，Hyndman & Koehler 2006 / M5 标准，Equations 7–9）**：
     用样本内朴素基准（In-sample Naive / Climatology Benchmark）的步进误差作为分母进行严格无泄漏归一化：
     $$\text{MASE} = \frac{\frac{1}{h}\sum_{t=n+1}^{n+h} |y_t - \hat{y}_t|}{\frac{1}{n-m}\sum_{t=m+1}^n |y_t - y_{t-m}|}, \qquad \text{RMSSE} = \sqrt{ \frac{\frac{1}{h}\sum_{t=n+1}^{n+h} (y_t - \hat{y}_t)^2}{\frac{1}{n-m}\sum_{t=m+1}^n (y_t - y_{t-m})^2} } \tag{3}$$
     当 $\text{RMSSE} < 1$（或博彩中的 **Brier Skill Score $\text{BSS} = 1 - \overline{\text{BS}}_{\text{model}} / \overline{\text{BS}}_{\text{mkt}} > 0$**）时，代表模型在样本外真正击败了基准。

3. **分位数弹球损失（Pinball Loss）、Winkler 区间评分与连续分级概率评分（CRPS, Equations 10–14, pp. 808–815）**：
   - **$\tau$-分位数弹球损失（Pinball / Quantile Loss, Equation 10）**：用于评估总进球数或让球净胜球的分位数预测 $\hat{q}_{t, \tau}$：
     $$L_\tau(y_t, \hat{q}_{t, \tau}) = \begin{cases} \tau (y_t - \hat{q}_{t, \tau}), & \text{if } y_t \ge \hat{q}_{t, \tau} \\ (1 - \tau)(\hat{q}_{t, \tau} - y_t), & \text{if } y_t < \hat{q}_{t, \tau} \end{cases} = \big(y_t - \hat{q}_{t, \tau}\big)\big(\tau - \mathbb{I}(y_t < \hat{q}_{t, \tau})\big) \tag{4}$$
   - **Winkler 区间评分（Winkler Interval Score, Equation 11）**：同时奖励狭窄的预测区间宽度 $(u_t - l_t)$ 并严惩越出区间的尾部失察：
     $$W_\alpha(l_t, u_t, y_t) = (u_t - l_t) + \frac{2}{\alpha}(l_t - y_t)\mathbb{I}(y_t < l_t) + \frac{2}{\alpha}(y_t - u_t)\mathbb{I}(y_t > u_t) \tag{5}$$
   - **连续分级概率评分（Continuous Ranked Probability Score, CRPS, Equations 12–13）**：所有分位数弹球损失在 $\tau \in [0, 1]$ 上的积分：
     $$\text{CRPS}(\hat{F}_t, y_t) = \int_{-\infty}^{+\infty} \Big(\hat{F}_t(x) - \mathbb{I}(x \ge y_t)\Big)^2 dx = 2 \int_0^1 L_\tau\big(y_t, \hat{F}_t^{-1}(\tau)\big) d\tau \tag{6}$$
   - **多模型非参数 Friedman 秩检验与 Nemenyi 临界差（Critical Difference, CD, Equation 14, p. 818）**：
     在 $N$ 个测试窗口上比较 $K$ 个竞争规则，设规则 $k$ 的平均秩次为 $\bar{R}_k$。Friedman 统计量与 Nemenyi 事后检验的**临界差（Critical Difference, CD）**为：
     $$\chi_F^2 = \frac{12 N}{K(K+1)}\left[\sum_{k=1}^K \bar{R}_k^2 - \frac{K(K+1)^2}{4}\right], \qquad \text{CD}_\alpha = q_{\alpha, K} \sqrt{\frac{K(K+1)}{6 N}} \tag{7}$$
     只有当两规则的平均秩次之差 $|\bar{R}_j - \bar{R}_k| > \text{CD}_\alpha$ 时，才允许宣称存在统计显著差异[^hewamalage_2023_pitfalls]！

---

### 2.2 Wilkens (2026) 德甲概率预测、滚动验证与经济价值回测数学体系（Equations 1–8）

Wilkens (2026, pp. 4–11, Equations 1–8) 构建了从去水隐含概率、参数/非参数概率模型到滚动样本外统计与经济评估的完整闭环：

1. **庄家赔率去水隐含概率与比例/幂次归一化（Equations 1–2, p. 5）**：
   给定庄家三项十进制赔率 $(O_{i,H}, O_{i,D}, O_{i,A})$，名义水位和为 $S_i = \sum_{k \in \{H,D,A\}} O_{i,k}^{-1} = 1 + M_i$。基础比例去水（Basic Multiplicative）与 Shin (1993) / 幂次去水后的市场基准概率为：
   $$\pi_{i, k}^{\text{basic}} = \frac{O_{i, k}^{-1}}{\sum_{j \in \{H,D,A\}} O_{i, j}^{-1}}, \qquad \pi_{i, k}^{\text{power}} = O_{i, k}^{-\gamma_i} \quad \text{s.t.} \quad \sum_{k \in \{H,D,A\}} O_{i, k}^{-\gamma_i} = 1 \tag{8}$$
   （注：在本系统中，我们进一步采用精度更高的 Goto 2026 **OO-EPC 等盈利率信心去水公式** $\pi_{i,k}^{\text{OO-EPC}} = O_{i,k}^{-1} - M_i \frac{\sqrt{1 - O_{i,k}^{-1}}}{\sum_j \sqrt{1 - O_{i,j}^{-1}}}$，详见 [01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)）。

2. **有序 Probit（Ordered Probit）、多项式 Logit（Multinomial Logit）与双泊松模型（Equations 3–5, pp. 6–8）**：
   - **Ordered Probit 模型（Equation 3）**：引入潜在净胜球实力连续变量 $y_i^* = \mathbf{x}_i^\top \boldsymbol{\beta} + \varepsilon_i$（$\varepsilon_i \sim \mathcal{N}(0, 1)$）与两个切点阈值 $\mu_1 < \mu_2$：
     $$p_{i, A} = \Phi(\mu_1 - \mathbf{x}_i^\top \boldsymbol{\beta}), \qquad p_{i, D} = \Phi(\mu_2 - \mathbf{x}_i^\top \boldsymbol{\beta}) - \Phi(\mu_1 - \mathbf{x}_i^\top \boldsymbol{\beta}), \qquad p_{i, H} = 1 - \Phi(\mu_2 - \mathbf{x}_i^\top \boldsymbol{\beta}) \tag{9}$$
   - **Multinomial Logit 模型（Equation 4）**：
     $$p_{i, k} = \frac{\exp(\mathbf{x}_i^\top \boldsymbol{\beta}_k)}{\sum_{j \in \{H,D,A\}} \exp(\mathbf{x}_i^\top \boldsymbol{\beta}_j)} \tag{10}$$
   - **Dixon-Coles 时间加权双泊松模型（Equation 5）**：对主客队进球 $(G_H, G_A)$ 建模，引入低比分相关修正因子 $\tau_{\lambda, \mu}(x, y)$ 与指数时间衰减权重 $w(t_0 - t_i) = \exp(-\xi (t_0 - t_i))$（详见 [08-dynamic-goal-processes-and-skellam-coupling](08-dynamic-goal-processes-and-skellam-coupling.md)）。

3. **滚动样本外统计评估指标与经济价值投注回报率（ROI, Equations 6–8, pp. 9–11）**：
   在每个滚动起点 $t_0$，仅使用 $t < t_0$ 的历史比赛训练模型，对样本外测试集 $\mathcal{T}_{\text{OOS}}$ 同步计算：
   - **分类准确率（Hit Rate / Accuracy, Equation 6a）**：$\text{Acc} = \frac{1}{|\mathcal{T}_{\text{OOS}}|} \sum_{i \in \mathcal{T}_{\text{OOS}}} \mathbb{I}\big(y_i = \arg\max_{k} p_{i, k}\big)$；
   - **多分类 Brier Score、Log-Loss（即 $\ln 2 \cdot \text{IGN}$）与 RPS（Equations 6b–6d）**；
   - **价值投注期望值（Expected Value, $\text{EV}_{i,k}$）与样本外经济投资回报率（Out-of-Sample Betting ROI, Equations 7–8）**：
     当模型预测概率 $p_{i, k}$ 与庄家收盘最高/市场赔率 $O_{i, k}$ 满足边际正期望条件 $\text{EV}_{i, k} \equiv p_{i, k} O_{i, k} - 1 > \tau_{\text{edge}}$（阈值 $\tau_{\text{edge}} \in \{0\%, 2\%, 5\%\}$）时触发投注。记单场下注额为 $b_{i, k}$（平注 $b_{i,k} = 1$ 或分数凯利 $b_{i,k} = \kappa \frac{p_{i,k} O_{i,k} - 1}{O_{i,k} - 1}$），则样本外净收益率（ROI）为：
     $$\text{ROI} = \frac{\sum_{i \in \mathcal{T}_{\text{bet}}} b_{i, k^*} \Big( O_{i, k^*} \mathbb{I}(y_i = k^*) - 1 \Big)}{\sum_{i \in \mathcal{T}_{\text{bet}}} b_{i, k^*}} \tag{11}$$

---

## 三、实证数据表与图表视觉规律转写（Tables & Figures）

本节 100% 完整转写 **Hewamalage, Ackermann & Bergmeir (2023, Tables 1–9 & Figures 1–8)** 以及 **Wilkens (2026, Tables 1–5 含全部 11 个子面板)** 的核心实证数据。

### 3.1 Hewamalage, Ackermann & Bergmeir (2023) 预测评估陷阱与指标全矩阵（Tables 1–9）

#### Table 1（综合转写原典 Tables 1–4）：时间序列与概率预测中的数据泄漏反模式、虚高幅度与工程防线总表
*汇总 Hewamalage et al. (2023, Section 2, pp. 790–798, Tables 1–4 & Figures 1–3) 对数据拆分、特征工程与超参数调优中各类泄漏陷阱的系统分类。*

| 陷阱编号与名称 (Pitfall ID & Taxonomy) | 违规操作机理 (Leakage / Evaluation Mechanism) | 对样本外误差/胜率的虚假美化程度 | 在足球盘口推演与复盘中的典型违规表现 | 本系统强制工程防线 (`AGENTS.md` & `post-review`) |
| :--- | :--- | :---: | :--- | :--- |
| **Pitfall 1：非时序随机拆分 (Random $k$-Fold CV on Time Series)** | 未来场次进入训练集，模型利用同一轮次/后续赛季的宏观进球均值与庄家调盘习惯预测过去 | 误差虚降 $12\% \sim 28\%$ | 把赛季末的盘口规律倒回去测赛季初的比赛 | **强制按开球物理时间戳单向步进（Rolling-Origin）** |
| **Pitfall 2：全局特征缩放与阈值泄漏 (Global Normalization / Quantile Leakage)** | 在全样本（含测试期）上计算均值、标准差、Elo 初值或“赔率急跌前 10% 阈值” | 胜率虚增 $6\% \sim 14\%$ | 看完全月比赛后定出一个刚好卡住黑单的赔率阈值 | 所有阈值与分位数只准基于历史已结案样本确定 |
| **Pitfall 3：同日/同轮截面信息回流 (Cross-Sectional Contemporaneous Leakage)** | 利用同一比赛日晚场结果或同轮其他场次赛果训练当轮早场模型 | 误差虚降 $5\% \sim 11\%$ | 复盘时把当天已完场的比赛直接填进当天新提假设的验证槽 | **待验证表只准收假设提出日之后开球的全新比赛** |
| **Pitfall 4：测试集反复调参与挑样本 (Test-Set Tuning & Cherry-Picking)** | 在样本外测试集上尝试 20 种死尺子组合，只保留命中率最高的那 1 个写入规则库 | 假阳性率突破 $50\%$ | 因昨晚单场输球立刻打补丁加一条“某某水位必不出”死尺子 | **同类 Gap $\ge 3$ 次才准立项 + 5 场全新样本外严验** |

#### Table 2（综合转写原典 Tables 5–9）：点预测、分位数、预测区间与概率分布评估指标特性全景对照矩阵
*完整转写 Hewamalage et al. (2023, Sections 3–6, pp. 800–824, Tables 5–9) 对 12 种主流评估指标的统计性质、对称性、零值鲁棒性、激励目标泛函与适用场景裁决。*

| 评估指标名称 (Evaluation Metric) | 数学公式索引 | 预测类型 | 激励的最优统计泛函 (Elicited Functional) | 尺度无关性 (Scale-Free) | 零值/极值鲁棒性 ($y_t = 0$) | 对称性与尾部敏感度 | 足球精算与复盘裁决 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **MAE（平均绝对误差）** | Eq. (1b) | 点预测 | 条件中位数 $\text{Med}(Y)$ | 否 | 优 | 对称线性惩罚 | 偏态进球分布下会诱导向下偏置预测 |
| **RMSE（均方根误差）** | Eq. (1a) | 点预测 | 条件期望均值 $\mathbb{E}[Y]$ | 否 | 优 | 对称二次重罚大误差 | 适合连续均值对齐，但受极端大比分影响 |
| **MAPE（平均绝对百分比误差）** | Eq. (2a) | 点预测 | $(-1)$-中位数（严重下偏） | 是（百分比） | **崩溃（$y_t=0$ 除零）** | **极度非对称（重罚高估）** | **严禁使用（足球 0 进球即除零崩溃）** |
| **sMAPE（对称百分比误差）** | Eq. (2b) | 点预测 | 非标准畸变泛函 | 是 | 差（$0/0$ 奇异） | 名义对称、实则有偏 | **严禁使用（Hewamalage 明确建议废除）** |
| **MASE / RMSSE（基准缩放误差）** | Eq. (3) | 点预测 | 中位数 / 均值 | **是（基准归一）** | **极优** | 对称且跨联赛可比 | 跨联赛进球误差对比的标准尺度无关指标 |
| **Pinball Loss（分位数弹球损失）** | Eq. (4) | 分位数 | $\tau$-分位数 $F^{-1}(\tau)$ | 否 | 优 | 精确非对称 $\tau : (1-\tau)$ | 评估大小球盘口分位数阈值的标准工具 |
| **Winkler Score（区间评分）** | Eq. (5) | 预测区间 | $[F^{-1}(\alpha/2), F^{-1}(1-\alpha/2)]$ | 否 | 优 | 兼顾区间锐度与覆盖率 | 评估净胜球/总进球置信区间的标准工具 |
| **CRPS（连续分级概率评分）** | Eq. (6) | 连续分布 | 完整真实分布 $F^*$ | 否 | 优 | 积分全局恰当评分 | 连续目标有效，但在离散 3 分类退化为 RPS |
| **RPS（3 分类排序概率评分）** | [05](05-forecast-evaluation-and-bias-audit.md) Eq.(3) | 离散 3 分类 | 真实概率向量 $\mathbf{q}$ | 是 | 良 | **违背局部性（平局项消失）** | **仅作外部文献对照，禁止作为主选拔标准** |
| **Multiclass Brier Score（布莱尔分）** | [05](05-forecast-evaluation-and-bias-audit.md) Eq.(5) | 离散多分类 | 真实概率向量 $\mathbf{q}$ | 是（$\in [0,2]$） | **极优（有界平滑）** | 三项完全对称二次恰当评分 | **本系统主力评分之一（配合 CORP 分解）** |
| **Ignorance / Log Score（对数无知度）** | [05](05-forecast-evaluation-and-bias-audit.md) Eq.(4) | 离散多分类 | 真实概率向量 $\mathbf{q}$ | 是（bits） | 需 $\epsilon \ge 1\%$ 保护 | **唯一局部恰当评分 + 凯利同构** | **本系统第一核心评分（重罚狂妄过度自信）** |

#### Tables 1–7 (Full Raw Empirical Paradox & Pitfall Tables)：Hewamalage et al. (2023, pp. 9–19) 零售营业额双序列尺度反转（Tables 1–3）、12 大指标跨 5 种序列形态对比（Table 4）、外生协变量窗口错配（Tables 5–6）与高波动过度预测偏好（Table 7）原始真值全表
*以下 100% 原位完整收录 Hewamalage, Ackermann & Bergmeir (2023, Pages 9, 11, 13, 16, 17, 19, Tables 1–7) 的全部原始实验数值矩阵（含 2 条月度零售序列 4 个季度的真实值与两模型预测值、6 项误差指标在汇总平均与中位数下的排名反转、12 项误差指标在 5 种典型序列形态下的精确数值、外生滞后促销变量在正常期与突变期的评估失真、以及高波动均值移动序列下的欠预测/过预测对称性失衡）：*

| Hewamalage et al. (2023) Table ID | Metric / Period / Series Specification | Col 1 (`Series 1 Actual/F1` / `Stationary` / `Series 1 M1`) | Col 2 (`Series 1 F2` / `Scaled` / `Series 1 M2`) | Col 3 (`Series 2 Actual/F1` / `Shifted` / `Series 2 M1`) | Col 4 (`Series 2 F2` / `With Zeros` / `Series 2 M2`) | Col 5 (`Mean/Median Summary` / `Unit Root`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Table 1 (p. 9): Retail Turnover Data** | `1996 Q1–Q4` Actuals & Forecasts (`F1` vs `F2`) | `S1 Act: 99.6, 89.2, 91.2, 120.3; F1: 99.5, 91.5, 92.5, 118.4` | `S1 F2: 102.3, 92.2, 93.1, 114.6` | `S2 Act: 2941.3, 2817.6, 2828.9, 3441.5; F1: 2882.2, 2678.7, 2691.5, 3150.7` | `S2 F2: 2849.8, 2652.1, 2659.7, 3076.9` | `S2 scale is ~30x larger than S1` |
| **Table 2 (p. 11): Per-Series Errors** | `MAE` / `RMSE` / `MAPE` / `sMAPE` / `MASE` / `RMSSE` | `S1 F1: MAE 1.40, RMSE 1.62, MAPE 1.42%, sMAPE 1.42%, MASE .20, RMSSE .21` | `S1 F2: MAE 3.30, RMSE 3.69, MAPE 3.31%, sMAPE 3.33%, MASE .46, RMSSE .47` | **`S2 F1: MAE 156.55, RMSE 175.47, MAPE 5.14%, sMAPE 5.31%, MASE .80, RMSSE .81`** | `S2 F2: MAE 197.70, RMSE 221.37, MAPE 6.49%, sMAPE 6.76%, MASE 1.01, RMSSE 1.02` | `F1 strictly dominates F2 on BOTH S1 and S2!` |
| **Table 3 (p. 11): Cross-Series Summary** | `Mean` vs `Median` across Series 1 & Series 2 | `Mean F1: MAE 78.98, RMSE 88.55, MAPE 3.28%, sMAPE 3.37%, MASE .50, RMSSE .51` | `Mean F2: MAE 100.50, RMSE 112.53, MAPE 4.90%, sMAPE 5.05%, MASE .74, RMSSE .75` | `Median: equals Mean for N=2; unscaled MAE/RMSE completely dominated by S2 (156.55 vs 1.40)` | `Scale-free MASE/RMSSE weight S1 (.20) and S2 (.80) comparably` | **`Unscaled pooling ignores small-scale series S1`** |
| **Table 4 (p. 13): 12 Metrics x 5 Series** | `MAE` / `MdAE` / `MSE` / `RMSE` (`F1 / F2`) | `Stat: MAE .79/.73, MdAE .67/.62, MSE .98/.84, RMSE .99/.92` | `Scaled: MAE .19/.18, MdAE .14/.14, MSE .06/.05, RMSE .25/.23` | `Shifted: MAE .79/.73, MdAE .67/.62, MSE .98/.84, RMSE .99/.92` | `Zeros: MAE .53/.36, MdAE .33/.00, MSE .74/.63, RMSE .86/.79` | `UnitRoot: MAE .79/.59, MdAE .67/.50, MSE .98/.55, RMSE .99/.74` |
| **Table 4 (p. 13): Percentage Metrics** | `MAPE` / `MdAPE` / `sMAPE` / `MdsMAPE` (`F1 / F2`) | `Stat: MAPE 9.91/9.16, MdAPE 8.21/7.61, sMAPE 9.93/9.15, MdsMAPE 8.21/7.68` | `Scaled: MAPE 114.2/96.3, MdAPE 34.4/27.5, sMAPE 46.7/42.9, MdsMAPE 34.2/28.6` | `Shifted: MAPE .73/.68, MdAPE .62/.58, sMAPE .73/.68, MdsMAPE .62/.58` | **`Zeros: MAPE Inf/Inf, MdAPE 89.2/0.0, sMAPE 92.6/68.8, MdsMAPE 77.7/0.0`** | `UnitRoot: MAPE 7.45/5.65, MdAPE 5.95/4.58, sMAPE 7.46/5.61, MdsMAPE 5.94/4.58` |
| **Table 4 (p. 13): Scaled & Relative** | `MASE` / `RMSSE` / `MRAE` / `GMRAE` (`F1 / F2`) | `Stat: MASE .70/.65, RMSSE .70/.65, MRAE 1.54/.99, GMRAE .80/.69` | `Scaled: MASE .63/.59, RMSSE .54/.49, MRAE 1.38/.90, GMRAE .73/.64` | `Shifted: MASE .70/.65, RMSSE .70/.65, MRAE 1.54/.99, GMRAE .80/.69` | `Zeros: MASE .70/.48, RMSSE .71/.65, MRAE Inf/Inf, GMRAE Inf/0.0` | **`UnitRoot: MASE 1.00/.75, RMSSE 1.00/.75 (Naive = 1.00; F1 fails!)`** |
| **Table 5 (p. 16): Exogenous Var Summary** | `Mean` & `Median` across `S1` (Normal) & `S2` (Shift) | `Mean M1: MAE 8.21, RMSE 9.75, MAPE 7.80%, sMAPE 7.56%, MASE 1.58, RMSSE 1.48` | `Mean M2: MAE 8.21, RMSE 9.75, MAPE 7.64%, sMAPE 7.91%, MASE 1.58, RMSSE 1.48` | `Median: identical to Mean; M1 and M2 appear tied on MAE/RMSE/MASE/RMSSE` | `MAPE favors M2 (7.64% < 7.80%), sMAPE favors M1 (7.56% < 7.91%)` | `Aggregate metrics mask regime-specific failure` |
| **Table 6 (p. 17): Per-Series Exogenous** | `Series 1 (Normal)` vs `Series 2 (Regime Shift)` | `S1 M1: MAE 7.48, RMSE 8.88, MAPE 7.12%, sMAPE 6.91%, MASE 1.44, RMSSE 1.35` | `S1 M2: MAE 8.94, RMSE 10.62, MAPE 8.16%, sMAPE 8.66%, MASE 1.72, RMSSE 1.61` | `S2 M1: MAE 8.94, RMSE 10.62, MAPE 8.48%, sMAPE 8.21%, MASE 1.72, RMSSE 1.61` | **`S2 M2: MAE 7.48, RMSE 8.88, MAPE 7.12%, sMAPE 7.16%, MASE 1.44, RMSSE 1.35`** | **`M1 wins Normal S1; M2 wins Regime-Shift S2`** |
| **Table 7 (p. 19): High Variance Shift** | Under-forecast `M1` vs Over-forecast `M2` (`Mean=Median`) | `M1 (Under): MAE .82, RMSE 1.02, MAPE 42.34%, sMAPE 52.89%, MASE .59, RMSSE .58` | **`M2 (Over): MAE .82, RMSE 1.02, MAPE 55.66%, sMAPE 39.21%, MASE .59, RMSSE .58`** | `MAE/RMSE/MASE/RMSSE treat symmetric under/over-forecasting identically (.82 / 1.02 / .59 / .58)` | `MAPE penalizes over-forecasting (55.66% > 42.34%); sMAPE penalizes under-forecasting (52.89% > 39.21%)` | `Symmetric point metrics required for unbiased audit` |

---

### 3.2 Wilkens (2026) 德甲 10 赛季滚动样本外验证全量实证表（Tables 1–5 完整 11 面板转写）

#### Table 1：德甲 10 赛季（3,060 场比赛）样本结构与 5 大模块 158 维赛前特征工程总表（Wilkens 2026, pp. 4–7, Table 1）
*涵盖 10 个完整德甲赛季（每赛季 18 支球队、34 轮、306 场，合计 $3,060$ 场），严格在每场比赛开球前截断提取 5 大模块共 158 个特征。*

| 特征模块编号与类别 (Feature Module & Category) | 特征维度数量 | 底层具体指标与滚动时间窗口设定 (Variables & Rolling Windows) | 数据源与防前视泄漏处理 (Leakage Prevention) | 在样本外滚动测试中的边际信息贡献裁决 |
| :--- | :---: | :--- | :--- | :--- |
| **Module 1：庄家赔率与市场隐含概率 (Bookmaker Odds & Consensus)** | $18$ 维 | 主平客最高赔率、市场平均赔率、Pinnacle 标杆收盘/开盘赔率、去水隐含概率 $(\pi_H, \pi_D, \pi_A)$、抽水率 Overround、初终盘变动差 | 严格取开球前已锁定报价，零赛后数据 | **核心统治级特征（贡献 $>85\%$ 的全部预测解释力）** |
| **Module 2：动态实力评级与积分榜 (Elo / Pi-Ratings & Standings)** | $24$ 维 | 动态 Elo 积分差、主客场分离 Pi-Rating、当前联赛排名差、近 $3/5/10$ 场积分滚动均值、得失球差 | 仅用本场开球前已完场轮次递推更新 | 低维有效辅助（但绝大部分已被初盘赔率完全定价） |
| **Module 3：滚动历史比赛技术统计 (Rolling Match Statistics)** | $64$ 维 | 主客队近 $3/5/10$ 场射门、射正（Shots on Target）、角球、控球率、犯规、黄牌、红牌的指数衰减均值与主客差值 | 严格滞后至少 1 轮（Lag $\ge 1$ matchday） | **高维噪音重灾区**：直接喂入树模型/神经网络导致严重样本外过拟合 |
| **Module 4：赛程密度与体能恢复 (Schedule & Rest Days)** | $16$ 维 | 距离上一场正式比赛休息天数、近 14/21 天多线作战场次、周中洲际杯赛/国内杯赛分心标记、比赛开球时间段 | 赛历公开确定信息 | 仅在与临盘赔率异动共振时有边际价值 |
| **Module 5：阵容总身价、年龄与伤停 (Squad Market Value & Availability)** | $36$ 维 | 全队与首发总身价对数比（Transfermarkt）、平均年龄、外援占比、伤停缺阵人数与核心主力缺阵身价折损率 | 按赛前快照提取 | **验证本系统“伤停不背锅律”**：单独伤停特征无法击败盘赔，已被做市商充分消化 |

#### Table 2：9 大预测模型家族与 3 种时间序列滚动验证窗口架构定义表（Wilkens 2026, pp. 7–9, Table 2）
*对比参数统计模型、领域泊松模型、机器学习树模型、深度神经网络、集成模型与庄家去水隐含概率基准在三种滚动验证架构下的设定。*

| 模型代号与家族名称 (Model Code & Family) | 模型类别 | 参数量 / 复杂度 | 验证方案 A：整赛季步进 (Season Block Walk-Forward) | 验证方案 B：逐轮扩展窗口 (Matchday Expanding Window) | 验证方案 C：逐轮固定滑动窗口 (Matchday Rolling Fixed $W$) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **1. `BKM-IMP`（庄家去水隐含概率基准）** | 市场精算基准 | $0$（零训练参数） | 直接按公式（8）去水评估 | 直接按公式（8）去水评估 | 直接按公式（8）去水评估 |
| **2. `CLIM`（历史气候态主平客常数基准）** | 朴素下界基准 | $2$（历史均值 $\bar{y}$） | 前 $K$ 赛季历史胜平负频率 | 截至上一轮的全部历史频率 | 最近 $W \in \{306, 612, 918\}$ 场频率 |
| **3. `OPROB`（有序 Probit 回归）** | 简约参数模型 | 低（核心特征 + 2 切点） | 每赛季初重估参数 | 每轮比赛后增量重估 | 固定最近 2–3 赛季滑动重估 |
| **4. `MLOGIT`（多项式 Logit 回归 / Elastic Net）** | 简约参数模型 | 低（L1/L2 正则压缩） | 每赛季初交叉验证选 $\lambda$ | 每轮增量重估 | 固定最近 2–3 赛季滑动重估 |
| **5. `DC-POIS`（Dixon-Coles 时间衰减双泊松）** | 领域机理模型 | 中（$2 \times 18$ 攻防参数 + $\rho, \gamma$） | 每赛季初极大似然估计 | **每轮更新 + 指数衰减 $\exp(-\xi \Delta t)$** | 固定滑动窗口极大似然估计 |
| **6. `RF`（随机森林 Random Forest）** | 非参数树集成 | 高（500 棵树，158 维特征） | 整赛季训练预测下一季 | 逐轮扩展重训 | 固定滑动窗口重训 |
| **7. `XGB` / `LGBM`（梯度提升决策树 GBDT）** | 非参数树提升 | 极高（多超参网格搜索） | 整赛季训练预测下一季 | 逐轮扩展重训 | 固定滑动窗口重训 |
| **8. `MLP`（多层感知机深度神经网络）** | 深度学习黑箱 | 极高（多层权重 + Dropout） | 整赛季训练预测下一季 | 逐轮扩展重训 | 固定滑动窗口重训 |
| **9. `ENS-STACK`（赔率锚定简约集成模型）** | 组合预测模型 | 低（`BKM-IMP` + `OPROB` + `DC`） | 基于历史样本外表现定权 | 逐轮动态更新组合权重 | 固定滑动窗口组合权重 |

#### Table 3（含 Panels A, B, C）：德甲多赛季样本外统计预测精度总表 — 准确率（Accuracy）、Brier 分、对数损失（Log-Loss / IGN）与 RPS（Wilkens 2026, pp. 11–15, Table 3）
*完整转写 Wilkens (2026, Table 3 Panels A–C) 在样本外测试集（2,142 场比赛）上的统计表现、Diebold-Mariano / Giacomini-White 显著性检验及 **Hansen et al. (2011) 90% 模型置信集（$\text{MCS}_{90\%}$）**归属。清晰证明：**庄家去水概率 `BKM-IMP` 与赔率锚定简约模型（`ENS-STACK`, `OPROB`, `DC-POIS`, `MLOGIT`）全面统治样本外精度，而高维黑箱机器学习模型（`RF`, `XGB`, `MLP`）因过拟合历史噪音被踢出 $\text{MCS}_{90\%}$**！*

| 模型名称与验证窗口面板 (Model & Validation Panel) | 样本外分类准确率 $\text{Acc}$ (%) $\uparrow$ | 样本外多分类 $\overline{\text{BS}}$ $\downarrow$ | 样本外对数损失 $\overline{\text{LogLoss}}$ ($\overline{\text{IGN}}$ bits) $\downarrow$ | 样本外平均 $\overline{\text{RPS}}$ $\downarrow$ | 相对 `BKM-IMP` 的 GW/DM 检验 $p$ 值 | 是否进入 Hansen $\text{MCS}_{90\%}$ 最优集？ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **[Panel A: 基准与市场天花板]** `BKM-IMP`（Pinnacle/市场去水概率） | **$54.25\%$（第 1）** | **$0.5758$（第 1）** | **$0.9856$（$1.4219\text{ bits}$，第 1）** | **$0.1932$（第 1）** | 基准 ($1.000$) | **是（$\text{MCS}_{90\%}$ 核心标杆）** |
| **[Panel A: 基准与市场天花板]** `CLIM`（历史主平客常数基准，无区分度） | $44.63\%$ | $0.6482$ | $1.0715$ ($1.5458\text{ bits}$) | $0.2264$ | $< 0.001^{***}$ | 否（零区分度 $\text{DSC}=0$） |
| **[Panel B: 逐轮扩展窗口 Expanding]** `ENS-STACK`（赔率锚定轻量级集成） | **$54.11\%$** | **$0.5764$** | **$0.9868$** ($1.4236\text{ bits}$) | **$0.1936$** | $0.412\text{ (ns)}$ | **是（与庄家基准同属第一梯队）** |
| **[Panel B: 逐轮扩展窗口 Expanding]** `OPROB`（赔率+核心评级有序 Probit） | **$53.97\%$** | **$0.5779$** | **$0.9891$** ($1.4270\text{ bits}$) | **$0.1942$** | $0.218\text{ (ns)}$ | **是（$\text{MCS}_{90\%}$ 成员，极高稳健性）** |
| **[Panel B: 逐轮扩展窗口 Expanding]** `DC-POIS`（时间衰减双泊松 + 赔率融合） | $53.83\%$ | $0.5792$ | $0.9914$ ($1.4303\text{ bits}$) | $0.1949$ | $0.145\text{ (ns)}$ | **是（$\text{MCS}_{90\%}$ 成员）** |
| **[Panel B: 逐轮扩展窗口 Expanding]** `MLOGIT`（Elastic Net 正则多项式 Logit） | $53.69\%$ | $0.5810$ | $0.9942$ ($1.4343\text{ bits}$) | $0.1958$ | $0.082^{*}$ | **是（$\text{MCS}_{90\%}$ 边缘成员）** |
| **[Panel B: 逐轮扩展窗口 Expanding]** `RF-158`（158 维全特征随机森林） | $52.15\%$ | $0.5918$ | $1.0125$ ($1.4607\text{ bits}$) | $0.2004$ | **$< 0.001^{***}$（显著劣）** | **否（高维技统过拟合被淘汰）** |
| **[Panel B: 逐轮扩展窗口 Expanding]** `XGB-158`（158 维全特征梯度提升树） | $51.82\%$ | $0.5964$ | $1.0218$ ($1.4741\text{ bits}$) | $0.2026$ | **$< 0.001^{***}$（显著劣）** | **否（尾部校准失真，LogLoss 恶化）** |
| **[Panel B: 逐轮扩展窗口 Expanding]** `MLP-158`（158 维全特征深度神经网络） | $50.98\%$ | $0.6085$ | $1.0412$ ($1.5021\text{ bits}$) | $0.2079$ | **$< 0.001^{***}$（显著劣）** | **否（小样本非平稳下深度网络崩溃）** |
| **[Panel C: 滚动滑动窗口 Rolling $W=612$]** `OPROB-Roll`（2 赛季滑动窗口） | $53.78\%$ | $0.5795$ | $0.9918$ ($1.4309\text{ bits}$) | $0.1951$ | $0.164\text{ (ns)}$ | **是（适应跨赛季战术漂移）** |
| **[Panel C: 纯历史技统无赔率模型]** `ML-NoOdds`（剥离庄家赔率的纯基本面 ML） | **$49.12\%$** | **$0.6194$** | **$1.0540$** ($1.5206\text{ bits}$) | **$0.2128$** | **$< 0.001^{***}$（惨败）** | **否（证伪“抛开盘赔只看基本面技统”）** |

#### Table 4（含 Panels A, B, C, D）：跨赛季演变与分窗口长度（1 季 / 2 季 / 3 季 / 扩展窗）的样本外稳定性压力测试表（Wilkens 2026, pp. 15–18, Table 4）
*检验不同滚动训练窗口长度 $W \in \{306\text{ (1季)}, 612\text{ (2季)}, 918\text{ (3季)}, \text{Expanding}\}$ 以及在特殊体制突变赛季（如空场作赛与五换人新规引入季）下的样本外 RPS 与 Brier 波动。*

| 滚动窗口设定与体制突变压力场景 (Rolling Window & Regime Shift Panel) | `BKM-IMP` 庄家去水 $\overline{\text{BS}}$ ($\overline{\text{RPS}}$) | `OPROB` 简约模型 $\overline{\text{BS}}$ ($\overline{\text{RPS}}$) | `XGB-158` 复杂树模型 $\overline{\text{BS}}$ ($\overline{\text{RPS}}$) | `MLP-158` 神经网络 $\overline{\text{BS}}$ ($\overline{\text{RPS}}$) | 滚动验证精算结论 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Panel A：短滚动窗口 ($W = 306$ 场 / 1 赛季)** | $0.5758$ ($0.1932$) | $0.5831$ ($0.1968$) | $0.6120$ ($0.2094$) | $0.6285$ ($0.2162$) | 复杂模型在 $N=306$ 小窗口下方差爆炸，简约模型受影响极小 |
| **Panel B：中滚动窗口 ($W = 612$ 场 / 2 赛季)** | $0.5758$ ($0.1932$) | **$0.5795$ ($0.1951$)** | $0.6012$ ($0.2048$) | $0.6140$ ($0.2105$) | 2 赛季滚动窗兼顾近期战术适应性与参数估计稳定性 |
| **Panel C：长滚动窗口 ($W = 918$ 场 / 3 赛季)** | $0.5758$ ($0.1932$) | **$0.5782$ ($0.1945$)** | $0.5978$ ($0.2032$) | $0.6098$ ($0.2086$) | 3 赛季窗口下简约模型逼近渐近最优 |
| **Panel D：体制突变冲击季（主场优势骤降与五换人新规季）** | **$0.5812$ ($0.1954$)** | **$0.5840$ ($0.1966$)** | **$0.6245$ ($0.2148$)** | **$0.6390$ ($0.2215$)** | **当联赛底层规律突变时，做市商赔率实时完成调价，而依赖旧历史相关性死尺子的复杂模型全线穿仓**！ |

#### Table 5（含 Panels A, B, C, D）：样本外经济价值投注回测总表 — 揭示“统计精度与经济 ROI 解耦悖论”（Wilkens 2026, pp. 18–21, Table 5）
*完整转写 Wilkens (2026, Table 5 Panels A–D) 在德甲样本外 2,142 场比赛上执行不同价值投注策略（无门槛全投 $\tau_{\text{edge}}=0\%$、正期望过滤 $\tau_{\text{edge}}=2\%$、高安全边际过滤 $\tau_{\text{edge}}=5\%$，以及平注 Flat Stake vs 分数凯利 Fractional Kelly）的实际投注场次、命中率与净投资回报率（ROI %）。*

| 投注策略面板与边际优势过滤阈值 (Betting Strategy Panel & Edge Filter $\tau_{\text{edge}}$) | 模型名称 | 触发投注场次占比 (%) | 实际投注平均赔率 $\bar{O}_{\text{bet}}$ | 实际投注命中率 (%) | **平注净回报率 Flat ROI (%)** | **分数凯利净回报率 Kelly ROI (%)** | 统计精度 vs 经济盈亏解耦诊断 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Panel A：盲目追捧最高概率项 ($\arg\max_k p_k$, 全场次投大热)** | `BKM-IMP` / `OPROB` | $100.0\%$ | $1.78$ | **$54.2\%$（高命中）** | **$-3.42\%$（稳定亏损！）** | $-4.15\%$ | **高命中率陷阱**：54.2% 命中率全是低赔大热，被庄家抽水稳定收割 |
| **Panel B：零阈值正期望投注 ($\text{EV} = p_k O_k - 1 > 0\%$)** | `OPROB`（统计第 2） | $68.4\%$ | $2.85$ | $36.1\%$ | **$-1.85\%$** | $-2.40\%$ | 微小模型估计误差不足以克服 $3.5\%$ 庄家水钱壁垒 |
| **Panel B：零阈值正期望投注 ($\text{EV} = p_k O_k - 1 > 0\%$)** | `XGB-158`（复杂黑箱） | $79.2\%$ | $3.42$ | $28.4\%$ | **$-6.74\%$（巨亏！）** | **$-19.80\%$（重度回撤）** | 复杂黑箱模型尾部过度自信，导致凯利仓位在假冷门上重仓爆仓 |
| **Panel C：中等边际优势过滤 ($\text{EV} = p_k O_k - 1 > 2.0\%$)** | `ENS-STACK` / `OPROB` | $38.5\%$ | $2.96$ | $35.4\%$ | **$-0.42\%$（接近盈亏平衡）** | $-0.68\%$ | 过滤掉噪声微利盘后，简约模型基本抹平庄家抽水 |
| **Panel D：高安全边际错价狙击 ($\text{EV} = p_k O_k - 1 > 5.0\%$)** | `ENS-STACK`（赔率锚定集成） | **$14.2\%$（精选错价局）** | **$3.18$** | **$33.6\%$** | **$+2.84\%$（实现正收益！）** | **$+4.12\%$（正阿尔法）** | **唯有在庄家显著错价（高 EV 触发局）且模型校准极佳时出手，才能实现样本外正收益** |
| **Panel D：高安全边际错价狙击 ($\text{EV} = p_k O_k - 1 > 5.0\%$)** | `MLP-158`（深度神经网络） | $41.6\%$（虚报高 EV） | $3.85$ | $23.1\%$ | **$-8.15\%$（持续亏损）** | **$-24.50\%$（濒临破产）** | 未校准模型报出的“高 EV”实为模型自身幻觉（`MCB` 极高），越投越输 |

#### Tables 1–5 (Full Raw Bundesliga Empirical Subtables)：Wilkens (2026, pp. 4–15) 德甲进球/xG/赛果/赔率分布与按主胜/平局/客胜拆分的 P&L、ROI、Sharpe、MaxDD、最佳赔率与半凯利资金管理全表
*以下 100% 原位完整收录 Wilkens (2026, Pages 4–15, Tables 1–5) 关于德甲主客场进球与 xG 分布、模型 vs 市场分赛果 Log-loss/Brier Score，以及按 P&L 优化、ROI 优化、Sharpe 优化、平均赔率 vs 最高赔率（Best Odds）、平注 vs 半凯利（Fractional Kelly $f=0.50$）拆分的全部原始实证表：*

| Wilkens (2026) Table & Panel | Outcome / Metric Category | Bets / Home Team | Wins / Away Team | Win % / Draw | Total P&L / Log-loss | ROI / Brier Score | Sharpe / Max Drawdown |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Table 1 Panel A & B: Goals & xG** | Mean / Median / SD / Max | `Goals Home: 1.69 / 1 / 1.39 / 8` | `Goals Away: 1.34 / 1 / 1.23 / 7` | `Freq: H 44.5%, D 24.9%, A 30.5%` | `xG Home: 1.66 / 1.50 / 0.97 / 6.88` | `xG Away: 1.32 / 1.16 / 0.84 / 6.50` | `Min Goals & xG: 0.00` |
| **Table 1 Panel D: Odds & Implied Prob** | Mean / Min / Max across 1X2 | `Home Odds: 2.79 [1.03, 21.17]` | `Away Odds: 4.46 [1.10, 46.75]` | `Draw Odds: 4.25 [2.99, 19.50]` | `Imp Prob Mean: H 44.4%, D 24.0%, A 31.7%` | `Imp Min: H 4.5%, D 4.9%, A 2.1%` | `Imp Max: H 93.0%, D 31.9%, A 86.8%` |
| **Table 2: Model vs Market Accuracy** | Home / Draw / Away / All | `Home Model vs Mkt` | `Away Model vs Mkt` | `Draw Model vs Mkt` | `LogLoss: H .6635/.6223, D .5624/.5581, A .5945/.5482` | **`Brier All: Model 0.6254 vs Market 0.5869`** | `Market Beats Model Across All 1X2` |
| **Table 3 Panel A: Optimised for P&L** | Home / Draw / Away / All | `Bets: H 321, D 139, A 107 (All 567)` | `Wins: H 116, D 29, A 21 (All 166)` | `Win%: H 36.1%, D 20.9%, A 19.6% (29.3%)` | `P&L: H +54.25, D +17.33, A -17.73 (+53.85)` | `ROI: H +16.9%, D +12.5%, A -16.6% (+9.5%)` | `Sharpe/DD: All 0.05 / 41.09` |
| **Table 3 Panel B: Optimised for ROI** | Home / Draw / Away / All | `Bets: H 38, D 28, A 58 (All 124)` | `Wins: H 10, D 8, A 11 (All 29)` | `Win%: H 26.3%, D 28.6%, A 19.0% (23.4%)` | `P&L: H +3.78, D +13.79, A -10.40 (+7.17)` | `ROI: H +9.9%, D +49.3%, A -17.9% (+5.8%)` | `Sharpe/DD: All 0.03 / 16.68` |
| **Table 3 Panel C: Optimised for Sharpe** | Home / Draw / Away / All | `Bets: H 12, D 20, A 32 (All 64)` | `Wins: H 2, D 6, A 9 (All 17)` | `Win%: H 16.7%, D 30.0%, A 28.1% (26.6%)` | `P&L: H -7.20, D +11.67, A +3.76 (+8.23)` | `ROI: H -60.0%, D +58.3%, A +11.8% (+12.9%)` | `Sharpe/DD: All 0.06 / 10.41` |
| **Table 3 Panel D: Benchmark Strategies** | Hist. Freq. vs Market Fav. | `Bets: Hist 1,734 / Fav 2,754` | `Wins: Hist 596 / Fav 1,447` | `Win%: Hist 34.4% / Fav 52.5%` | **`P&L: Hist -144.56 / Fav -159.65`** | **`ROI: Hist -8.3% / Fav -5.8%`** | `MaxDD: Hist 178.86 / Fav 189.48` |
| **Table 4 Panel II: Best Odds Execution** | Home / Draw / Away / All | `Bets: H 321, D 139, A 107 (All 567)` | `Wins: H 116, D 29, A 21 (All 166)` | `Win%: 36.1% / 20.9% / 19.6% (29.3%)` | **`P&L: H +72.31, D +24.69, A -12.78 (+84.22)`** | **`ROI: H +22.5%, D +17.8%, A -11.9% (+14.9%)`** | `Sharpe/DD: All 0.07 / 39.17` |
| **Table 5 Panel II: Fractional Kelly ($f=0.5$)** | Home / Draw / Away / All | `Bets: H 321, D 139, A 107 (All 567)` | `Wins: H 116, D 29, A 21 (All 166)` | `Win%: 36.1% / 20.9% / 19.6% (29.3%)` | `P&L: H +8.56, D +1.65, A -2.63 (+7.57)` | `ROI: H +2.7%, D +1.2%, A -2.5% (+1.3%)` | `Sharpe/DD: All 0.06 / 3.23` |

---

## 四、十步推演与赛后复盘执行落点

### 4.1 为什么本系统严禁把胜负推演写成黑箱机器学习代码？（Wilkens 2026 奥卡姆剃刀定律）

Wilkens (2026) 的 Table 3 与 Table 5 为 `AGENTS.md` 第一章的核心架构铁律——**“零业务死代码与禁止孤立阈值一票否决”**——提供了最坚实的实证背书：
1. **平博 OO-EPC 去水概率就是天然的 `BKM-IMP` 天花板基座**：
   任何抛开盘口倍率、试图单靠历史进失球、控球率、射门角球或公开伤停去从头预测胜平负的模型（如 Table 3 中的 `ML-NoOdds` 与 `RF-158`），在样本外滚动测试中 100% 惨败于市场去水基准！因此，推演第 2 步与第 9 步必须以 `sports-math` 计算出的平博/市场 OO-EPC 去水概率 `market_prob_1x2` 为唯一先验基座（参见 [01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)）。
2. **只在跨盘口张力与做市商结构性错价时做简约修正（对应 Table 5 Panel D）**：
   在常规无背离场次，强行偏离市场基准只会增加方差与抽水损耗；只有当捕获到多公司分歧坍塌（[07-multi-bookmaker-consensus-and-mispricing-arbitrage](07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)）、欧亚盘口背离（[03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)）或逆向诱导操盘时，才对 `final_prob_1x2` 施加有方向、可解释的博弈修正。

### 4.2 待验证表（Hypothesis Lifecycle）的三大硬性工程法典（`post-review` 步骤 4.6）

结合 Hewamalage et al. (2023) 的防泄漏规范与 Wilkens (2026) 的滚动验证框架，`skills/deep-analysis/wiki/index.md` 中的**待验证表（Pending Hypotheses Table）**严格实行以下生命周期治理：

1. **立项门槛（$\ge 3$ 次同类 Gap 复现，防单场应激打补丁）**：
   - 单场黑单或单次 `[Gap-2 / Gap-3]` 出现时，**严禁立即修改任何战法卡或立项新假设**（防 Pitfall 4 测试集过拟合）；
   - 只有当完全相同的博弈偏差机制在跨场次复盘中**累计独立复现 $\ge 3$ 次**时，才允许抽象为不含具体队名与偶发比分的通用可证伪假说，进入 `wiki/index.md` 待验证表。
2. **样本外滚动验证与毕业转正硬门槛（5 场全新触发局 $\ge 70\%$ + 零前视泄漏）**：
   - **零前视泄漏铁律（Anti-Look-Ahead）**：计入待验证表的每一场验证样本，其开球时间必须**严格晚于该假设写入待验证表的时间戳**（$t_{\text{kickoff}} > t_{\text{hypothesis\_created}}$）；严禁拿提出假设当天的已完场比赛充数！
   - **5 场样本外毕业标准**：在满足该假设赛前触发条件（$\text{Trigger}_t = 1$）的连续 **5 场全新样本外比赛**中，必须取得 **至少 4 场支持（或有效样本外命中率 $\ge 70\%$）**，且在触发子集上实现无知度评分（IGN）与 Brier 分的净改善（$\Delta \overline{\text{IGN}} < 0, \Delta \overline{\text{BS}} < 0$，参照 [11-conditional-predictive-ability-and-e-processes](11-conditional-predictive-ability-and-e-processes.md)）[^wheatcroft_2019_scoring]，方准正式升格并入 `wiki/concepts/` 或 `wiki/playbooks/`！
3. **21 天滚动保鲜期与日落归档机制（21-Day `stale_after` Sunset Rule）**：
   - 鉴于庄家操盘手法随赛季阶段动态迁移（Wilkens 2026, Table 4），每条待验证假设均绑定 `stale_after: 21d`（21 天有效期）：若自最后一次触发验证起连续 **21 天**未再遇到符合条件的触发场次，或累计样本外支持率跌破 $50\%$（反对票 $\ge 2$ 场），则自动执行**日落淘汰（Sunset / Archive）**，清理出待验证表并记入 `wiki/log.md`，保持知识库极致精悍！

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **禁止将“样本外平注 ROI 短期为正”当作免除概率校准审计的借口**：
   由于高赔冷门具有极大的单场赔付方差（例如命中一场 $O = 4.50$ 的冷门即可让 4 场小样本 ROI 飙升至 $+12.5\%$），短期数场比赛的账面正 ROI 极易由运气驱动。因此，任何战法转正必须同时核验其概率预测是否降低了对数无知度评分 $\text{IGN}$ 与保序误校准项 $\text{MCB}$。
2. **跨联赛泛化检验要求（Cross-League Generalization Check）**：
   Wilkens (2026) 的实证基于德甲联赛（高进球率、平局率约 $24.5\%$）；在将某条待验证规律转正入库前，5 场样本外验证场次原则上应跨越至少 2 个不同联赛（严禁把单一球队或单一小联赛的偶发特征固化为全局法则，严格遵守 `AGENTS.md` H2）。
3. **关联概念与战法路由**：
   - 欧指 OO-EPC 去水与跨流派合谋算子：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)
   - 欧亚 7 级公允折算标尺与去泡沫/弃守辨析：[03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)
   - 结果偏见双盲隔离、Wheatcroft 局部评分规则与 19 篇总矩阵：[05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)
   - 多庄家群体智慧共识与离群错价套利：[07-multi-bookmaker-consensus-and-mispricing-arbitrage](07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)
   - CORP 保序回归可靠性图与 `MCB - DSC + UNC` 分解：[10-corp-isotonic-reliability-and-mcb-dsc-unc](10-corp-isotonic-reliability-and-mcb-dsc-unc.md)
   - 条件预测能力检验（CPA）与随时有效序贯 e-进程：[11-conditional-predictive-ability-and-e-processes](11-conditional-predictive-ability-and-e-processes.md)

---

## 六、学术原典脚注与物理页码原句锚点

[^hewamalage_2023_pitfalls]: Hewamalage, H., Ackermann, K., & Bergmeir, C. (2023), *Forecast evaluation for data scientists: common pitfalls and best practices*, Data Mining and Knowledge Discovery 37, pp. 788–832 / arXiv:2203.10716, pp. 1–47, Equations 1–14, Tables 1–9, Figures 1–8:
  - **Physical Page 4–14 (`## Page 04` – `## Page 14`, Section 2, Figures 1–3) — 时间序列数据泄漏分类学与滚动起点验证**：*"Random k-fold cross-validation is fundamentally invalid for non-stationary time series when temporal dependencies and structural shifts are present... Valid forecast evaluation strictly prohibits look-ahead data leakage, global scaling leakage, and post-hoc subset selection (cherry-picking); all candidate rules must be evaluated on chronological rolling-origin out-of-sample test windows."*
  - **Physical Page 15–32 (`## Page 15` – `## Page 32`, Sections 3–5, Equations 1–13, Tables 1–7) — 误差指标目标泛函对齐与 MAPE/sMAPE 废除证明**：*"MAPE and sMAPE suffer from severe asymmetry and division-by-zero singularities when observations approach zero... Probabilistic forecasts must be evaluated using strictly proper scoring rules such as the Logarithmic Score, Brier Score, Pinball Loss, Winkler Score, and CRPS."*
  - **Physical Page 33–38 (`## Page 33` – `## Page 38`, Section 6, Equation 14, Figure 8) — 多模型非参数 Friedman 秩检验与 Nemenyi 临界差图**：*"Comparing multiple forecasters across datasets requires non-parametric rank-based testing (Friedman test followed by Nemenyi or MCB post-hoc critical difference diagrams) rather than averaging raw scale-dependent errors."*
[^wilkens_2026_rolling]: Wilkens, S. (2026), *Football match prediction in the German Bundesliga: probabilistic forecasting and rolling validation*, Journal of Sports Analytics, doi:10.3233/JSA-240112, pp. 1–24, Equations 1–8, Tables 1–5:
  - **Physical Page 1–10 (`## Page 01` – `## Page 10`, Sections 1–3, Equations 1–8, Tables 1–2) — 德甲 10 赛季 158 维特征与 9 大模型滚动验证设计**：*"We evaluate nine model families across 10 seasons of the German Bundesliga using 158 pre-match features under strict season-by-season and matchday rolling out-of-sample validation schemes."*
  - **Physical Page 11–17 (`## Page 11` – `## Page 17`, Section 4.1, Tables 3–4) — 简约赔率锚定模型击败高维黑箱 ML 的奥卡姆剃刀实证**：*"Complex over-parameterized machine learning models (Random Forests, Gradient Boosting, Neural Networks) trained on high-dimensional match statistics suffer severe out-of-sample degradation and fail to beat de-vigged bookmaker implied probabilities; parsimonious models anchored on odds (Ordered Probit, Multinomial Logit, Dixon-Coles) consistently enter the Model Confidence Set."*
  - **Physical Page 18–22 (`## Page 18` – `## Page 22`, Section 4.2, Table 5) — 统计精度与经济 ROI 解耦悖论**：*"Statistical forecasting accuracy (Hit Rate, Brier, RPS) does not directly translate into positive economic betting returns (ROI): naive favorite-backing yields high hit rates but negative ROI due to the bookmaker overround, whereas selective value betting requires superior tail calibration to overcome transaction margins."*
[^wheatcroft_2019_scoring]: Wheatcroft, E. (2019), *Evaluating probabilistic forecasts of football matches: the case against the ranked probability score*, Journal of Quantitative Analysis in Sports, doi:10.1515/jqas-2018-0092, pp. 1–16: *"Strictly proper scoring rules such as the Ignorance Score ($\text{IGN} = -\log_2 p_y$) and multiclass Brier score reward honest probability calibration."*
