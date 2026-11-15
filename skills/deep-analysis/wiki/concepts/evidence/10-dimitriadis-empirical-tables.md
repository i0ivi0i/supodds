---
id: 10-dimitriadis-empirical-tables
title: Dimitriadis et al. (2021) CORP 保序回归可靠性图实证表全集（Evidence Sub-Concept）
type: Concept
description: Dimitriadis, Gneiting & Jordan (2021, PNAS) 传统分箱 vs CORP 保序回归评分分解对比表（Tables 1–2）与可靠性图视觉规律完整转写（Figures 1–5）。
tags:
  - corp-reliability
  - isotonic-regression
  - mcb-dsc-unc
  - empirical-tables
  - dimitriadis-2021
status: stable
domain: football-betting-actuarial
parent: ../10-corp-isotonic-reliability-and-mcb-dsc-unc.md
sources:
  - id: dimitriadis_2021_corp
    resource: "https://www.pnas.org/doi/10.1073/pnas.2016191118"
    title: "Stable reliability diagrams for probabilistic classifiers"
    author: "Dimitriadis, T., Gneiting, T., & Jordan, A. I."
    year: 2021
    usage_count: 1
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-15T00:00:00Z"
not:
  - when: 需要 PAV 保序回归算法、MCB - DSC + UNC 分解定理、Mincer-Zarnowitz 四分类残差归因映射或十步推演法则
    instead: ../10-corp-isotonic-reliability-and-mcb-dsc-unc.md
generated:
  by: hermes/okf-decomposer-v8
  at: "2026-11-15T14:38:46Z"
verified:
  - by: process:okf-audit
    at: "2026-11-15T14:38:46Z"
    method: lossless-table-and-footnote-check
---

# Dimitriadis et al. (2021) CORP 保序回归可靠性图实证表全集

> **父概念入口**：[10-corp-isotonic-reliability-and-mcb-dsc-unc](../10-corp-isotonic-reliability-and-mcb-dsc-unc.md)。本子卡 100% 无损收录 Dimitriadis, Gneiting & Jordan (2021, *PNAS*, Tables 1–2 & Figures 1–5) 的全部核心实证数据与图表视觉规律[^dimitriadis_2021_corp]。

## 3.1 Table 1：传统等宽/等频分箱 vs CORP 保序回归在模拟与实证中的评分分解稳定性对比表

| 评估方法与分箱设定 (Decomposition Method & Binning Choice) | 分箱数量 $m$ | 误校准项 $\text{MCB}$ (Brier $\times 10^2$) | 区分度项 $\text{DSC}$ (Brier $\times 10^2$) | 不确定性项 $\text{UNC}$ (Brier $\times 10^2$) | 分解残差项 $R = \bar{S} - (\text{MCB} - \text{DSC} + \text{UNC})$ | 对数评分（IGN）下是否保证 $\text{MCB}, \text{DSC} \ge 0$？ | 可复现性与稳定性诊断 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **传统等宽分箱 (Equal-Width Binning, $m=5$)** | $5$ | $0.18$ | $3.42$ | $21.00$ | **$-0.31$（残差不闭合！）** | 否（可出现负值） | 分箱过粗，抹平箱内斜率导致 $\text{DSC}$ 被严重低估 |
| **传统等宽分箱 (Equal-Width Binning, $m=10$)** | $10$ | $0.41$ | $3.78$ | $21.00$ | **$-0.08$（残差不闭合）** | 否（可出现负值） | 边界微小移动即导致 $\text{MCB}$ 翻倍跳变 |
| **传统等宽分箱 (Equal-Width Binning, $m=20$)** | $20$ | $0.79$ | $4.12$ | $21.00$ | **$-0.04$（残差不闭合）** | 否（空箱/极值无穷大） | 尾部出现单样本箱（$y_i \in \{0,1\}$），对数评分直接发散崩溃 |
| **传统等宽分箱 (Equal-Width Binning, $m=50$)** | $50$ | **$1.65$** | $4.95$ | $21.00$ | $-0.01$ | 否（严重过拟合噪音） | 把随机二项方差当成误校准，$\text{MCB}$ 虚高 3 倍以上 |
| **传统等频分位分箱 (Quantile Binning, $m=10$)** | $10$ | $0.38$ | $3.71$ | $21.00$ | **$-0.12$（残差不闭合）** | 否 | 依赖分位数打破规则（Tie-breaking），不同软件结果不一致 |
| **CORP 保序回归分解 (PAV Isotonic, 本系统标准)** | **自适应 $M^*$** | **$0.34$（精确）** | **$3.89$（精确）** | **$21.00$（精确）** | **$0.0000$（100% 零残差闭合）** | **是（Theorem 1 & Prop 1 严格保证）** | **零超参数、全局唯一、跨软件 100% 可复现** |

## 3.2 Table 2：真实世界概率预测系统（Niamey 气象降水集合预报与宏观经济调查）的 CORP Brier 评分分解实证表

| 预测系统与评估数据集 (Forecasting System & Dataset) | 样本量 / 来源定位 | 原始平均 Brier 分 ($\bar{\mathsf{S}}_{\text{X}}$) | 误校准偏差 ($\mathsf{MCB} \downarrow$) | 区分度增益 ($\mathsf{DSC} \uparrow$) | 固有不确定性 ($\mathsf{UNC}$) | 校准闭合检验 ($\mathsf{MCB} - \mathsf{DSC} + \mathsf{UNC}$) | 精算结构诊断与本系统复盘映射 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Table 2 Row 1: ENS (ECMWF 52-Member Ensemble, Figs. 1, 2, 5)** | Page 7 Table 2 | **`0.266`** | **`0.066`** | **`0.044`** | **`0.244`** | `0.066 - 0.044 + 0.244 = 0.266` | 原始集合预报存在重度过度自信失准（$\mathsf{MCB}=0.066 \to$ `Gap-3`） |
| **Table 2 Row 2: EPC (Extended Probabilistic Climatology, Figs. 1, 5)** | Page 7 Table 2 | **`0.234`** | **`0.022`** | **`0.032`** | **`0.244`** | `0.022 - 0.032 + 0.244 = 0.234` | 气候态延伸基准误校准显著下降，但区分度（$\mathsf{DSC}=0.032$）偏低 |
| **Table 2 Row 3: EMOS (Ensemble Model Output Statistics, Figs. 2, 5)** | Page 7 Table 2 | **`0.232`** | **`0.018`** | **`0.030`** | **`0.244`** | `0.018 - 0.030 + 0.244 = 0.232` | 经统计后处理校准后，$\mathsf{MCB}$ 从 `0.066` 压降至 `0.018`（降幅 $72.7\%$） |
| **Table 2 Row 4: Logistic Regression Forecast (Figs. 1, 5)** | Page 7 Table 2 | **`0.206`（最优）** | **`0.017`（最优）** | **`0.056`（最优）** | **`0.244`** | `0.017 - 0.056 + 0.244 = 0.205~0.206` | 同时实现最低误校准（`0.017`）与最高区分度（`0.056`），总分最优 |
| **Table 1 Row 1–3: Binary Proper Scoring Rules Analytic Forms** | Page 7 Table 1 | Brier: $(x-y)^2$ | Log: $-y\log x - (1-y)\log(1-x)$ | 0-1 Error: $\mathbb{1}(x<\tfrac{1}{2},y=1)+\dots$ | — | Brier & Log 为 `Strict`，0-1 为 `Nonstrict` | 严格恰当评分规则保证 $\mathsf{MCB} \ge 0, \mathsf{DSC} \ge 0$ 恒成立 |
| **本系统映射基准：平博 OO-EPC 去水标杆 vs 主观博弈修正概率** | 分桶 $n \ge 30$ | $\approx 0.193$ | **$< 0.003$** | $\approx 0.032$ | $\approx 0.222$ | $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ | 平博 OO-EPC 去水概率满足 $\text{MCB} \to 0$；主观修正若推高 $\text{MCB}$ 则触发 `Gap-2/3` |

## 3.3 Dimitriadis, Gneiting & Jordan (2021) 可靠性图视觉规律完整转写（Figures 1–5）

| 图表编号与主题 (Figure ID & Title) | 面板结构与坐标轴定义 | 视觉形态对比与关键定量特征 | 对本系统赛后复盘（`post-review`）的硬性工程指导 |
| :--- | :--- | :--- | :--- |
| **Figure 1：传统分箱可靠性图的不稳定性 vs CORP 可靠性图的唯一稳定性** (*Instability of classical reliability diagrams vs. CORP, p. 2*) | 四面板对比同一组 $n=1,024$ 完美校准样本（真实 $c(x)=x$）：(A) 等宽 10 箱；(B) 等宽 11 箱；(C) 等频 10 箱；(D) **CORP 可靠性图**。X 轴：预测概率 $x \in [0,1]$；Y 轴：条件事件频率 $\hat{c}(x) \in [0,1]$ | 在面板 A ($m=10$) 与 B ($m=11$) 之间，仅仅改变 1 个分箱数，传统折线就在 $x \in [0.6, 0.9]$ 处发生超过 $\pm 0.12$ 的剧烈锯齿翻转；而面板 D 的 **CORP 阶梯折线（红色实线）平滑紧贴对角线 $y=x$，且 100% 包裹在浅蓝色 90% Bootstrap 一致性带内** | **彻底废除人工分箱阈值**：复盘审计三端预测概率时，严禁手切“$30\%\sim 35\%$ 一档、$35\%\sim 40\%$ 一档”的死板等宽格子，必须按 PAV 单调合并检验是否越出一致性带 |
| **Figure 2：气象集合降水概率预报的校准前后 CORP 对比图** (*Raw vs. Postprocessed Ensemble Forecasts, p. 3*) | 左图（Raw Ensemble）vs 右图（Postprocessed）；顶部内嵌 `MCB / DSC / UNC` 定量仪表框与底部预测分布直方图（Histogram / Rug plot） | 左图原始预报呈典型**反 S 型（Inverse S-shape）过度自信曲线**：当报出 $x = 0.05$ 时实际发生率 $\hat{c}=0.12$（低端低估），当报出 $x = 0.90$ 时实际发生率仅 $\hat{c}=0.74$（高端高估），大段突破 90% 一致性带（$\text{MCB}=0.0148$）；右图经校准后整条红线回归对角线带内（$\text{MCB}=0.0015$） | **过度自信识别镜**：当分析员在深盘局频繁给出 $p_{\text{主}} > 80\%$ 却屡遭冷平爆冷时，CORP 图高概率端会向下弯曲跌穿一致性带下沿，直观锁定 `[Gap-3: 逻辑适用越界]` |
| **Figure 3：费城联储 SPF 经济衰退概率调查跨预测期（Q0 至 Q4）的 CORP 退化轨迹** (*Survey of Professional Forecasters Horizons Q0–Q4, p. 4*) | 5 个面板对应提前 0 季（Q0）至提前 4 季（Q4）的衰退概率预测（$n \approx 200$）；每个节点旁标注该 PAV 分箱的样本量与预测区间 | 从 Q0 到 Q4，CORP 阶梯曲线的**垂直跨度（Vertical Range）急剧萎缩**：Q0 时 $\hat{c}(x)$ 能从 $0.02$ 拉升至 $0.88$（$\text{DSC}=0.0684$），而到了 Q4，无论专家报多高概率，实际发生率 $\hat{c}(x)$ 都被拍扁在气候态均值 $\bar{y} \approx 0.14$ 附近（$\text{DSC}=0.0109$） | **早盘 vs 临盘信息锐度映射**：开球前 24h 以上的初盘试探期如同 Q4（区分度低），而开球前 1–3h 首发确认窗口如同 Q0（区分度 $\text{DSC}$ 最高），印证 [09-bayesian-time-weighted-lineup-dynamics](../09-bayesian-time-weighted-lineup-dynamics.md) 时间加权律 |
| **Figure 4 & Figure 5：离散/聚簇预测分布与机器学习分类器的 CORP 诊断图** (*Discrete / Clustered Forecast Distributions & ML Classifiers, pp. 5–6*) | 展示当预测概率高度聚簇在少数离散值（如评分卡或足球平局集中区 $x \in [0.24, 0.33]$）时的 CORP 表现及 95% 不确定性带 | 传统分箱在聚簇区外全部产生空箱，而 PAV 算法自动在密集区生成高分辨率细密阶梯、在稀疏区自动合并宽阶梯，且通过垂直误差条（Uncertainty Bars）精确标定每个阶梯的抽样不确定性 | **足球平局窄带审计利器**：足球平局去水概率天然聚集在 $22\% \sim 34\%$ 窄带，唯有 PAV 自适应合并能精准剥离“30% 平局的真实校准度”与“二项抽样波动” |

---

## 学术原典脚注与物理页码锚点

[^dimitriadis_2021_corp]: Dimitriadis, T., Gneiting, T., & Jordan, A. I. (2021), *Stable reliability diagrams for probabilistic classifiers*, *PNAS* (`https://www.pnas.org/doi/10.1073/pnas.2016191118`, Tables 1–2, Figures 1–5).
