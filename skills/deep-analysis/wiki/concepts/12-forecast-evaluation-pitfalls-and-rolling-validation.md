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
  at: "2026-11-15T03:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-15T03:00:00Z"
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

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 为保持主概念卡 `< 46,080` B 单次零截断直读，Hewamalage et al. (2023, Tables 1–9 & Figures 1–8) 与 Wilkens (2026, Tables 1–5 全部 11 个子面板) 已 100% 无损归档至同源 OKF 证据子卡：
> - **实证全表与 35 项误差矩阵**：[12-hewamalage-wilkens-empirical-tables](evidence/12-hewamalage-wilkens-empirical-tables.md)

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


[^hewamalage_2023_pitfalls]: Hewamalage, Ackermann & Bergmeir (2023), *Forecast evaluation for data scientists* (`arXiv:2203.10716`), pp. 1–47；物理页码原句与 Tables 1–9 见 [12-hewamalage-wilkens-empirical-tables](evidence/12-hewamalage-wilkens-empirical-tables.md)。
[^wilkens_2026_rolling]: Wilkens (2026), *Football match prediction in the German Bundesliga* (`doi:10.3233/JSA-240112`), pp. 1–24；物理页码原句与 Tables 1–5 见 [12-hewamalage-wilkens-empirical-tables](evidence/12-hewamalage-wilkens-empirical-tables.md)。
[^wheatcroft_2019_scoring]: Wheatcroft (2019), *Evaluating probabilistic forecasts of football matches* (`doi:10.1515/jqas-2018-0092`), pp. 1–16；详见 [05-aiyer-wheatcroft-empirical-tables](evidence/05-aiyer-wheatcroft-empirical-tables.md)。
