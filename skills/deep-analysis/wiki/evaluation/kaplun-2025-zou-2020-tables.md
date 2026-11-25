---
x-id: 14-kaplun-zou-empirical-tables
title: Kaplun & Butusov (2025) 与 Zou 等 (2020) 多市场联合去水与滚球动态强度实证表全集（Evidence Sub-Concept）
type: Concept
description: Karimov、Koshkin、Kaplun 与 Butusov（2025）359,035 场多市场联合去水（Tables 1–2、Figures 1–5），以及 Zou、Song 与 Shi（2020）8 季英超与 950 场 SBOBet 贝叶斯滚球模型（Tables 1–2、Figures 1–6）。
tags:
  - multi-market-devigging
  - dixon-coles
  - bayesian-inplay
  - empirical-tables
  - kaplun-2025
  - zou-2020
status: stable
x-domain: football-betting-actuarial
x-parent: ../features/de-vigging-oo-epc.md
sources:
  - id: kaplun_2025_multimarket_devig
    resource: "https://doi.org/10.3390/math13243976"
    title: "Domain-Driven Identification of Football Probabilities (Mathematics 2025, 13, 3976, pp. 1–22, Tables 1–2, Figures 1–5)"
    x-authors: "Artur Karimov, Aleksandr Koshkin, Dmitrii Kaplun & Denis Butusov"
    year: 2025
  - id: zou_2020_bayesian_inplay
    resource: "https://doi.org/10.3390/app10082904"
    title: "A Bayesian In-Play Prediction Model for Association Football Outcomes (Applied Sciences 2020, 10, 2904, pp. 1–18, Tables 1–2, Tables A1–A2, Figures 1–6)"
    x-authors: "Qingrong Zou, Kai Song & Jian Shi"
    year: 2020
not:
  - when: 需要本系统 OO-EPC 去水口径、四大流派分工与 2026-10-29 独立泊松暂停边界的推演约束
    instead: "../features/de-vigging-oo-epc.md 与 ../features/goal-processes-skellam.md"
generated: {by: "antigravity/ce-work", at: "2026-11-25T11:45:00Z"}
---

# Kaplun & Butusov (2025) 与 Zou 等 (2020) 多市场联合去水与滚球动态强度实证表全集

> 本证据子卡忠实转写两篇开放获取期刊论文的样本规模、核心参数、实证对比表与原始局限边界，全部数值对照本地 ODL 提取原件核对。[^kaplun_2025_multimarket_devig][^zou_2020_bayesian_inplay] 父概念：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)。

---

## 一、Kaplun & Butusov (2025)：多市场联合去水与领域驱动概率识别

### 1.1 数据集与研究范围（Section 2.1–2.2, Table 1–2）

- **样本规模与来源**：自建数据集涵盖 **359,035 场**足球比赛、超过 **6,000 个**各级联赛与杯赛（含低级别、青年与半职业赛事）、超过 **3,182,000 个**赛果投注选项，时间跨度为 **2022 年 1 月 1 日至 2025 年 5 月 12 日**，赔率采集自一家大型欧洲博彩公司尽可能临近开球前的赛前十进制报价（开源仓库：`https://github.com/cuamckuu/domain-driven-soccer-probs`）。
- **Table 1 历史研究规模对比（部分代表）**：Maher (1982) 约 5,544 场、Dixon & Coles (1997) 6,629 场、Crowder et al. (2002) 10,426 场、Greenhough et al. (2002) 153,000 场、Baker & McHale (2015) 206,843 场、本论文 **359,035 场**。
- **Table 2 纳入玩法与严格排除范围（Section 2.2）**：纳入 `Home/Draw/Away`、双选（`Home or Draw` / `Either win` / `Away or Draw`）、`Both teams to score (Yes/No)`、总进球 `Over/Under P`、主/客队进球 `Over/Under P`、以及带参让球 `Home/Away with handicap P`。原文显式声明**排除“走水/退本（push/void）”及“亚洲四分之一/整球让球与大小球”**：所有带参盘口 $P$ 严格限制为半数线 $P = n + 0.5$（$n \in \mathbb{Z}$；总进球与球队进球还要求 $P > 0$）。

### 1.2 联合反演模型 `sysID`（Section 2.3–2.4）

1. **十一类单组基准去水法（Section 2.3）**：在二元互斥组内比较 `naive`、`norm`（比例归一）、`knowles`（Knowles–Woodland）、`Gandar`、`Rascher`（Shin 闭式）、`ratio`（Odds Ratio）、`prop`（Buchdahl 比例抽水）、`balance`、`jsd`（Jensen–Shannon 距离）、`eig`（期望信息增益）与 `goto`（Goto Conversion）。
2. **领域降维与约束最优化（Section 2.4.1–2.4.4）**：将有限比分空间截断至 $G_{\max}=50$（$(\,51\times 51\,)$ 网格），引入 Dixon–Coles 三参数 $\theta = (\lambda_1, \lambda_2, \rho)$，通过有界 `L-BFGS-B` 最小化各玩法指示概率 $P_{\text{bet}}(\theta)$ 与单组去水基准 $\hat{p}_{\text{bet}}$ 之间的加权平方误差：
   $$L(\lambda_1, \lambda_2, \rho) = \frac{1}{W}\sum_{\text{bet}\in B} \big(w(\text{bet})\cdot(P_{\text{bet}} - \hat{p}_{\text{bet}})\big)^2$$
   实证实验采用 `Knowles–Woodland` 作为内层 $\hat{p}_{\text{bet}}$ 估计、常权重与 MSE 损失，并剔除拟合残差极大的异常比赛（不足全样本 1%，主要归因于外部数据源罕见错价）。

### 1.3 实证对比与蒙特卡洛收益收敛（Section 3, Figures 1–5）

- **Figure 1（ECE 分箱敏感性，20–120 分位箱）**：传统 ECE 对分箱数量极度敏感且多种单市场方法排名反复交叉，而 `sysID (Proposed)` 在全部分箱方案中均保持最低 ECE（约 0.008 水准，其余多位于 0.010–0.017 区间）。
- **Figure 2（100 次自助法 Bootstrap 严格评分分布）**：在全量 318.2 万注样本重抽样下，`sysID` 取得所有方法中最低的 **Brier Score**（图轴区间 `0.2145–0.2160`，`sysID` 居中约 `0.2146`）与最低 **Log-Loss**（图轴区间 `0.617–0.622`，`sysID` 居中约 `0.617`）。
- **Figure 3（分箱 Brier 技巧分 BSS）**：相对 `naive` 基准，`sysID` 在各概率分箱均实现正向 BSS 且领先全部对比法，在接近 `0%` 与 `100%` 的极端概率区间增益最显著。
- **Figure 4（Metric MDS 相似性投影）**：各单组非朴素方法呈紧密聚集簇，而 `sysID` 在相关距离投影空间中显著独立成簇。
- **Figure 5（1,000 次蒙特卡洛模拟利润分布，单注本金 $1/O_b$）**：

| 去水方法（Method） | 模拟相对历史累积利润 `Bias` / 倍率 | `MSE` / 相对 `sysID` 倍率 | 论文归位说明 |
| :--- | ---: | ---: | :--- |
| **`sysID` (Proposed)** | **`-9.82`**（`x1.00`） | **`685,784.36`**（`x1.00`） | 多市场联合反演基准，最贴近庄家内部真值 |
| `norm`（比例归一） | `|ScaledBias| = x35.27` | `ScaledMSE = x1.18` | 线性比例去水 |
| `Gandar` | `|ScaledBias| = x37.87` | `ScaledMSE = x1.15` | 乘积修正均衡 |
| `prop`（比例抽水） | `|ScaledBias| = x58.08` | `ScaledMSE = x1.40` | Buchdahl 赔率比例抽水 |
| `EIG` | `|ScaledBias| = x59.26` | `ScaledMSE = x1.41` | 信息增益启发法 |
| `Rascher`（Shin 闭式） | `|ScaledBias| = x60.03` | `ScaledMSE = x1.48` | 二元内幕交易均衡近似 |
| `ratio`（Odds Ratio） | `|ScaledBias| = x60.19` | `ScaledMSE = x1.39` | 等优势比假设 |
| `JSD` | `|ScaledBias| = x60.27` | `ScaledMSE = x1.47` | 对数赔率对称散度 |
| `goto`（Goto Conversion） | `|ScaledBias| = x74.76` | `ScaledMSE = x1.76` | 标准误比例扣减 |
| `balance` | `|ScaledBias| = x81.18` | `ScaledMSE = x1.83` | 线性全额减除启发法 |
| `Knowles` | `|ScaledBias| = x1203.71` | `ScaledMSE = x204.52` | 内层单组均值近似（未联合前偏差显著） |
| `naive`（未去水） | `|ScaledBias| = x12034.09` | `ScaledMSE = x20352.43` | 未剔除抽水 |

- **原文声明局限（Section 3.3 & Section 4）**：① 模型旨在**还原**单一做市商内部真值而非超越做市商——由于 5–15% 庄家抽水存在，所有非朴素方法按其估计下注仍呈显著负期望收益；② 参数唯一性无法严格证明，须同时包含胜平负类玩法与带参数（大小球/让球）玩法以压缩退化解；③ 跨多家机构 Belief Fusion 仅列为未来工作。

---

## 二、Zou, Song & Shi (2020)：贝叶斯滚球动态强度模型

### 2.1 数据构成与先验设置（Sections 2–4.2）

- **数据样本（Section 4.1–4.4）**：① 8 个英超赛季（`2009/2010–2016/2017`）OPTA 逐分钟进球数据用于拟合 Dixon–Robinson (1998) 纯生过程先验；② `2013/08–2017/05` 共 **1,520 场**用于区间命中率与后验预测检验（PPC）；③ **950 场** SBOBet 滚球赔率（`2013/08–2015/05` 与 `2017/01–2017/05`）覆盖 1X2、大小球与亚盘让球；④ `2014/15–2015/16` 共 **570 场**样本外用于对比赛前球员模型基准。
- **Table 1 · 八季英超退化参数最大似然估计与标准误**：

| 参数 | 估计值 (s.e.) | 参数 | 估计值 (s.e.) | 含义说明 |
| :--- | ---: | :--- | ---: | :--- |
| $\tau_{10}$ | `0.9793 (0.0423)` | $\kappa_{10}$ | `1.1213 (0.0586)` | 1:0 比分主/客攻防状态乘子 |
| $\tau_{01}$ | `1.0403 (0.0579)` | $\kappa_{01}$ | `1.0818 (0.0588)` | 0:1 比分主/客攻防状态乘子 |
| $\tau_{21}$ | `0.9175 (0.0389)` | $\kappa_{21}$ | `1.0994 (0.0609)` | $x+y>1,\;x-y\ge 1$ 主领先乘子 |
| $\tau_{12}$ | `1.1449 (0.0696)` | $\kappa_{12}$ | `1.0417 (0.0599)` | $x+y>1,\;x-y\le -1$ 客领先乘子 |
| $\xi_1$ | `0.5851 (0.0390)` | $\xi_2$ | `0.4028 (0.0333)` | 随比赛时间推移连续速率变化 |
| $\rho_1$ | `4.6335 (0.2759)` | $\rho_2$ | `7.7464 (0.3585)` | 上半场 `(44,45]` 与下半场 `(89,90]` 补时集中度因子 |
| $a$ | `1.3824 (0.0243)` | — | — | 主场优势乘子 |

- **共轭 Gamma 先验形状参数选择（Section 3.3）**：作者指出按先验估计方差匹配得出 $r \in (30, 150)$ 会使后验几乎不吸收赛中信息；经验贝叶斯得出主队 $r_h \approx 3$、客队 $r_a \approx 5$ 仍对场均仅 ~1.2 球的客队过缩；最终提出取半场期望进球数 **$r_1 = E_H(45),\; r_2 = E_A(45)$**，实现“上半场温和微调、下半场强化校准”。

### 2.2 样本外 RPS 与 SBOBet 滚球回测实证（Sections 4.4–6, Table 2, Figures 4–6）

- **Table 2 · 570 场样本外 RPS（对比 Kharrat 2016 赛前球员模型最优基准 `0.2020`）**：

| 时点 $T$（分钟） | 0（赛前开球） | 5 | 10 | 20 | 45（半场） | 70 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Approximation Bayesian model** | **`0.2210`** | `0.2030` | **`0.1983`** | `0.1966` | `0.1529` | `0.0942` |
| **Pure birth process model** | **`0.2210`** | `0.2149` | `0.2093` | `0.1987` | `0.1512` | `0.0942` |

- **Figures 4–6 · SBOBet 每 5 分钟单注回测（5–85 分钟共 17 时点，$P(A)\cdot \text{Odds}(A)-1 > \tau$）**：
  - **大小球市场（Figure 4）**：市场平均抽水 `-3.04%`；贝叶斯模型在阈值 $\tau > 0$ 即实现正平均收益（命中率稳定在约 `48%→47%`），纯生过程大幅跑输 `-3.04%`（命中率跌至约 `46%→36%`）。
  - **胜平负 1X2 市场（Figure 6）**：市场平均抽水 `-5.11%`；贝叶斯模型在 $\tau > 0.06$ 后稳定取得正平均收益并随 $\tau$ 上升，纯生过程始终无法盈利。
  - **亚盘点差让球市场（Figure 5，关键失效反证）**：市场平均抽水 `-2.47%`；**两个模型均无法取得正回报**，作者在 Section 6 结论中明确承认该模型**未能提升净胜球差（goal difference）与亚盘让球的预测精度**。

---

## 三、学术原典脚注与逐字英文原句锚点

[^kaplun_2025_multimarket_devig]: Karimov, Koshkin, Kaplun & Butusov (2025), *Mathematics* 13, 3976, DOI: `https://doi.org/10.3390/math13243976`。
    - PDF p. 1（Abstract）：*"In this study, we present a novel approach that integrates estimates across multiple groups of betting markets to obtain more robust estimates of true probability."*
    - PDF p. 1（Abstract，实证表现）：*"We compare our approach with a wide range of existing methods, using a large dataset of 359035 matches from more than 6000 leagues. The proposed method achieves the lowest log-loss and the best probability calibration among all tested approaches."*

[^zou_2020_bayesian_inplay]: Zou, Song & Shi (2020), *Applied Sciences* 10(8), 2904, DOI: `https://doi.org/10.3390/app10082904`。
    - PDF p. 1（Abstract，核心方法）：*"Drawing upon a Bayesian method, this paper proposes a dynamic strength model which relaxes assumption of the constant teams’ strengths and permits applying in-match performance information to calibrate them."*
    - PDF p. 1（Abstract，净胜球失效界定）：*"An empirical study demonstrates that although the Bayesian model fails to achieve improvement in goal difference prediction, it registers clear achievements with regard to the prediction of the total number of goals and Win/Draw/Loss outcome prediction."*
