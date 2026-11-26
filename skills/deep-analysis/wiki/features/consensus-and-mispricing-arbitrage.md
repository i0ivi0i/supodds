---
type: Concept
title: 多庄家群体智慧共识、离群错价套利与机器学习赔率锚定边界
description: Kaunitz 等以跨机构平均赔率识别离群报价，Mandadapu 比较英超比赛技术统计的三分类效果，本卡区分两篇论文的证据与本地盘口判读。
tags:
  - multi-bookmaker-consensus
  - mispricing-arbitrage
  - wisdom-of-crowds
  - account-limitation
  - ml-odds-estimation
  - draw-recall-bottleneck
status: stable
generated:
  by: "antigravity/ce-work"
  at: "2026-11-26T06:15:00Z"
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: kaunitz_2017_mispricing
    resource: https://arxiv.org/abs/1710.02824
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers - and\
  \ How the Online Sports Betting Market is Rigged (arXiv:1710.02824v2, pp. 1–30,\
  \ Table 1, Figures 1–4)"
    x-authors: "Lisandro Kaunitz, Shenjun Zhong & Javier Kreiner"
    year: 2017
  - id: mandadapu_2024_ml_odds
    resource: https://arxiv.org/abs/2403.16282
    title: "Mandadapu (2024) — The Evolution of Football Betting: A Machine Learning Approach\
  \ to Match Outcome Forecasting and Bookmaker Odds Estimation (arXiv:2403.16282,\
  \ pp. 1–10, Table I–X, Figure 1)"
    x-authors: "Purnachandra Mandadapu"
    year: 2024
  - id: ren_2022_kelly_index
    resource: https://arxiv.org/abs/2211.15734v1
    title: "Ren & Susnjak (2022) — Predicting Football Match Outcomes with eXplainable Machine Learning and the Kelly Index (arXiv:2211.15734v1, pp. 1–31, Tables 4–10, Figs. 5, 8–9)"
    x-authors: "Yiming Ren & Teo Susnjak"
    year: 2022
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 单一机构赔率内部去水转换算法（OO-EPC / Shin / Power）
    why: 本概念卡聚焦跨多家做市商聚合群体智慧共识概率（Consensus Probability）以及检测离群高赔错价（Outlier Mispricing），不重复单一机构三项赔率内部的标准误差去水推导。
    instead: "单一机构或截面去水算法统一调用 [de-vigging-oo-epc](de-vigging-oo-epc.md)\
  \ 中的 OO-EPC 工具与理论。"
  - term: 盲目迷信脱离庄家赔率锚点的纯基本面机器学习/技统统计模型（xG / 控球率 / 射门数）
    why: Mandadapu 的平局召回随训练窗口与特征集变化，整体准确率不能代替逐类别评价，也不能据此判断相对真实开盘报价的优劣。
    instead: "将基本面与技统数据严格作为检验盘赔背离的辅助交叉证据，在 [multi-book-consensus-collapse](../playbooks/multi-book-consensus-collapse.md)\
  \ 框架下以多机构盘赔主权为核心。"
---

# 多庄家群体智慧共识、离群错价套利与机器学习赔率锚定边界

> 多机构共识是比较报价的参照。两篇论文分别检验离群赔率筛选与球队视角三分类，适用样本与评估指标不同。

---

## 一、核心理念与做市商精算机理

### 1.1 为什么“用庄家自己的数字打败庄家”优于构建外部基本面模型？

Kaunitz 等没有建立基本面对照模型。其历史终盘数据来自 **32 家机构、818 个联赛及级别、479,440 场比赛**（PDF 第 6–11 页）。先以跨机构平均赔率估计共识，再筛选高于调整后阈值的报价。Table 1（PDF 第 21 页）分列四个阶段：[^kaunitz_2017_mispricing]

| 口径 | 注单数 | 命中率 | 原表回报率 |
| --- | ---: | ---: | ---: |
| 历史终盘 | 56,435 | 44.4% | 3.5% |
| 赛前 1–5 小时的连续赔率 | 6,994 | 47.6% | 9.9% |
| 模拟下注 | 407 | 44.5% | 5.5% |
| 真实下注 | 265 | 47.2% | 8.5% |

PDF 第 15 页正文将模拟组命中率写为 44.4%，实盘写作 `47.%`。上表取 Table 1。实盘组按正文每笔 50 美元和净利 957.5 美元重算，与表中 8.5% 不一致。模拟与实盘合计对随机基准的比较为 $p=0.089$（第 15–16 页）。[^kaunitz_2017_mispricing]

### 1.2 零售博彩市场的微观真相：商业庄家如何对待长期赢家？

Kaunitz 等在真实下注中记录了限额、人工核验与拒单。报价在核对时也可能已经变动，实验因此面临执行限制（PDF 第 14–17 页及第 25 页 Figure 4）。Figure 3 展示的是累计利润轨迹。限额记录本身无法识别某一笔离群报价的定价意图。[^kaunitz_2017_mispricing]

### 1.3 机器学习基本面预测与平局识别（Mandadapu 2024）

FBref 数据覆盖英超 **2021–22、2022–23 两季**，每场按两队各记一行，共 **1,520 行 × 52 列**，其中包含描述字段。实验讨论全量 34 个统计特征和筛出的 10 个特征，对比 RF、SVM、KNN 与 XGBoost，考察不同训练窗口、递归特征消除（RFE）与相关性筛选（PDF 第 3–8 页）。[^mandadapu_2024_ml_odds]

原表类别为球队视角 `0=平、1=胜、2=负`。每格为精确率／召回率／F1。以下选录用窗口与特征集区分平局表现，完整结果见 §三。[^mandadapu_2024_ml_odds]

| 原表与设置 | 准确率 | 平 | 胜 | 负 |
| --- | ---: | --- | --- | --- |
| I · RF 最近 10 轮（p. 5） | 0.47 | 0 / 0 / 0 | 0.56 / 0.71 / 0.63 | 0.42 / 0.79 / 0.55 |
| II · RF 全部特征（p. 5） | 0.68 | 0.43 / 0.28 / 0.34 | 0.68 / 0.78 / 0.72 | 0.77 / 0.80 / 0.78 |
| II · RF 递归特征消除（p. 5） | 0.68 | 0.42 / 0.41 / 0.41 | 0.75 / 0.76 / 0.76 | 0.76 / 0.76 / 0.76 |
| IV · SVM 最近 10 轮（p. 6） | 0.45 | 0.60 / 0.19 / 0.29 | 0.41 / 0.64 / 0.50 | 0.47 / 0.57 / 0.52 |
| V · SVM 全部特征（p. 6） | 0.72 | 0.50 / 0.41 / 0.45 | 0.77 / 0.80 / 0.78 | 0.76 / 0.81 / 0.79 |
| VII · KNN 最近 10 轮（p. 7） | 0.68 | 0.50 / 0.19 / 0.27 | 0.73 / 0.81 / 0.77 | 0.58 / 0.33 / 0.75 |
| IX · XGBoost 最近 10 轮（p. 7） | 0.47 | 0.44 / 0.25 / 0.32 | 0.67 / 0.43 / 0.52 | 0.42 / 0.79 / 0.55 |

KNN 最近 10 轮准确率在正文与原表之间不一致，且原表负类 F1 与同列精确率、召回率不相容。本卡按原表呈现。单一窗口中的零召回不能外推至其他模型、联赛或特征集。

---

## 二、数学模型、定理与核心公式推导

### 2.1 Kaunitz, Zhong & Kreiner (2017) 多庄家群体智慧共识与离群套利方程

论文对同一赛果、同一时点的机构赔率集合 $\Omega=\{O_b:b\in B\}$ 求算术均值后取倒数（PDF 第 7 页，Eq. 1）。每单位净收益为 $E[\Pi]=p_{\text{real}}(O-1)+(1-p_{\text{real}})(-1)=p_{\text{real}}O-1$，再用历史拟合截距调整（第 8–9 页，Eq. 2–7）。[^kaunitz_2017_mispricing]

$$p_{\text{cons}}=\left(\frac{1}{|B|}\sum_{b\in B}O_b\right)^{-1},\qquad p_{\text{real}}\approx p_{\text{cons}}-\alpha,\qquad \max_{b\in B}O_b>\frac{1}{p_{\text{cons}}-\alpha}$$

主胜、平局、客胜的历史回归截距分别为 $0.034$、$0.057$、$0.037$；下注模拟另在 $0.01$ 至 $0.10$ 间比较并采用 $\alpha=0.05$（PDF 第 8–9 页）。这是该样本的校准与回测设置，不是普适常数；使用时须满足 $p_{\text{cons}}-\alpha>0$。**【本地策略】** 同时点先逐家去水、再对概率聚合用于盘口对比；这一口径不等同于论文的平均赔率倒数。

---

### 2.2 Mandadapu (2024) 机器学习分类器、特征筛选与逆向赔率合成方程

PDF 第 2–3 页 Eq. (1) 给出十进制赔率 $O=1/P$，并讨论庄家超额概率；Tables IX–X（第 7–8 页）报告 XGBoost 分类表现。该稿未给出按固定抽水重建真实开盘赔率的逐场对照。模型评估应结合各类别精确率、召回率和 F1。[^mandadapu_2024_ml_odds]

### 2.3 跨机构凯利指数难度分层与 SHAP 赔率主权转移（Ren & Susnjak 2022）

Ren & Susnjak 在 `2019–2021` 三季英超 1,140 场（6 家主流机构含 Pinnacle、Bet365、William Hill）上定义跨机构凯利指数 $K_i=(O_i/\overline{O}_i)\,F_{99}$，其中 $F_{99}=(\sum_j 1/\overline{O}_j)^{-1}$（Eqs. 13–16，PDF pp. 12–14），按存在 $K>1$ 的机构数量把比赛划分为三类难度层级（Tables 4–8, Figs. 5, 8）：[^ren_2022_kelly_index]

- **Type 1（多家 $K>1$，293 场）**：平局率 `16.0–21.1%`，冷门率仅 `4–7%`，最优模型准确 `70.0%`，SHAP 显示历史战绩与 Elo 主导；
- **Type 2（单家 $K>1$，292 场）**：平局率 `21.8–25.3%`，冷门率 `17–20%`，准确降至 `52.7%`；
- **Type 3（零家 $K>1$，555 场）**：占样本近半，平局率 `23.6–29.5%`，冷门率飙升至 **`49–54%`**，模型准确跌至 `41.1%`；**Fig. 8（p. 21）SHAP 证明在高难局中历史统计变得无足轻重，由庄家赔率估计全面接管预测权威**（实证全表见 [dmochowski-clegg-liang-grady-ren-tables](../evaluation/dmochowski-clegg-liang-grady-ren-tables.md)）。[^ren_2022_kelly_index]

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 原典汇总涵盖 Kaunitz 的 Table 1 与 Figures 1–4，以及 Mandadapu 的 Tables I–X。
> - **实证全表与资金曲线**：[kaunitz-2017-mandadapu-2024-tables](../evaluation/kaunitz-2017-mandadapu-2024-tables.md)

---

## 四、定价应用与事后审计

### 4.1 推演第 2 步与第 6 步：多机构共识坐标系与离群报价双向裁决协议

**【本地策略】** 同一时点以逐家去水共识为参照，比较离群幅度、变动方向及临盘是否持续。$|\Delta P|\ge 2.5$ 个百分点可作提醒线；报价差不提供庄家动机或成交可得性的证据。

- 商业机构高挂且其他流派继续向相反方向变化时，同时检验报价滞后和局部定价两种解释。以同盘位亚盘、大小球及后续报价互证。参见 [multi-book-consensus-collapse](../playbooks/multi-book-consensus-collapse.md)。
- 单家低挂时，先排除抽水、停盘和采样时差，再核对亚盘与大小球是否同向。参见 [draw-compression-lock](../playbooks/draw-compression-lock.md) 和 [crushing-vig-suppression](../playbooks/crushing-vig-suppression.md)。

### 4.2 推演第 4/5/7 步：逐类别评价与三端落槌纪律

**【本地策略】** 基本面和技术统计用于交叉检验。单独评估平局，再用同一时点的三项去水概率、亚盘退本结构与大小球约束核对三端，记录反证。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **执行边界**：Kaunitz 的回测、模拟和真实下注为不同口径。离群报价可能变化或无法成交，Figure 3 不提供报价收敛检验。[^kaunitz_2017_mispricing]
2. **【本地策略】体彩物理隔离**：体彩单列用于体彩与平博的价差对照，不计入国际机构去水共识。
3. **模型评价边界与凯利指数极小样本禁忌**：平局召回是分类设置下的指标，不能直接用作单场平局概率；Ren & Susnjak (2022, Table 10 & Fig. 9) 全量下注在 6 家机构上均亏损（`-4.1%` 至 `-6.7%`），其 `Type 1 + 高置信 >= 70%` 正回报三季合计仅约 **11 场**极小样本，**严禁将 `70%` 或 $K>1$ 写成机械投注硬阈值**，仅作比赛不确定性分层与审慎过滤旁证。[^mandadapu_2024_ml_odds][^ren_2022_kelly_index]
4. **关联概念与战法路由**：[de-vigging-oo-epc](de-vigging-oo-epc.md)、[asian-handicap-euro-mapping](asian-handicap-euro-mapping.md)、[bookmaker-io-and-biases](bookmaker-io-and-biases.md)、[crushing-vig-suppression](../playbooks/crushing-vig-suppression.md)、[multi-book-consensus-collapse](../playbooks/multi-book-consensus-collapse.md)。

---

## 六、学术原典脚注与物理页码原句锚点


[^kaunitz_2017_mispricing]: Kaunitz, Zhong & Kreiner (2017), *Beating the Bookies with Their Own Numbers* (`arXiv:1710.02824v2`), pp. 1–30；物理页码原句与四阶段实盘表见 [kaunitz-2017-mandadapu-2024-tables](../evaluation/kaunitz-2017-mandadapu-2024-tables.md)。
[^mandadapu_2024_ml_odds]: Mandadapu (2024), *The Evolution of Football Betting* (`arXiv:2403.16282v1`), pp. 1–10；物理页码原句与 Tables I–X 见 [kaunitz-2017-mandadapu-2024-tables](../evaluation/kaunitz-2017-mandadapu-2024-tables.md)。
[^ren_2022_kelly_index]: Ren & Susnjak (2022), *Predicting Football Match Outcomes with eXplainable Machine Learning and the Kelly Index*, `arXiv:2211.15734v1`, PDF pp. 1, 12–24；实证全表见 [dmochowski-clegg-liang-grady-ren-tables](../evaluation/dmochowski-clegg-liang-grady-ren-tables.md)。
