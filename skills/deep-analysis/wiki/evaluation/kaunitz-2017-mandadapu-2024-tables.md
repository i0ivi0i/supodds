---
type: Concept
title: Kaunitz (2017) 与 Mandadapu (2024) 的共识错价与机器学习实证表
description: 转录 Kaunitz 等（2017）的跨机构共识错价实验与限额案例，以及 Mandadapu（2024）的英超三分类模型表现与赔率换算方法。
tags:
  - multi-bookmaker-consensus
  - mispricing-arbitrage
  - wisdom-of-crowds
  - account-limitation
  - ml-odds-estimation
  - draw-recall-bottleneck
status: stable
generated: {by: "codex/wiki-provenance-repair", at: "2026-11-21T16:58:20Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: kaunitz_2017_mispricing
    resource: https://arxiv.org/abs/1710.02824
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers - and\
  \ How the Online Sports Betting Market is Rigged (arXiv:1710.02824v2, pp. 1–30,\
  \ Table 1, Figures 1–4, Supplementary Figure 1)"
    x-authors: "Lisandro Kaunitz, Shenjun Zhong & Javier Kreiner"
    year: 2017
  - id: mandadapu_2024_ml_odds
    resource: https://arxiv.org/abs/2403.16282
    title: "Mandadapu (2024) — The Evolution of Football Betting: A Machine Learning Approach\
  \ to Match Outcome Forecasting and Bookmaker Odds Estimation (arXiv:2403.16282,\
  \ pp. 1–10, Tables I–X, Eq. 1)"
    x-authors: "Purnachandra Mandadapu"
    year: 2024
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 单一机构赔率内部去水转换算法（OO-EPC / Shin / Power）
    why: 本概念卡聚焦跨多家做市商聚合群体智慧共识概率（Consensus Probability）以及检测离群高赔错价（Outlier Mispricing），不重复单一机构三项赔率内部的标准误差去水推导。
    instead: "单一机构或截面去水算法统一调用 [01-de-vigging-and-oo-epc](../features/de-vigging-oo-epc.md)\
  \ 中的 OO-EPC 工具与理论。"
  - term: 仅凭比赛技统模型判定相对庄家报价的优势
    why: 该文比较同一英超数据集上的分类表现。平局召回随模型、训练窗口和特征集变化，论文未给出与真实庄家报价的逐场对照。
    instead: "将基本面与技统数据严格作为检验盘赔背离的辅助交叉证据，在 [10-multi-book-consensus-collapse](../playbooks/multi-book-consensus-collapse.md)\
  \ 框架下以多机构盘赔主权为核心。"
---

# 多庄家共识、离群错价与机器学习赔率估算

Kaunitz 等（2017）以多机构平均赔率的倒数估计共识概率，比较两项历史模拟、模拟下注和真实下注。Mandadapu（2024）用两季英超技统比较四种胜、平、负分类器，并给出概率换算十进制赔率的方法。两文的样本与评价指标各异。[^kaunitz_2017_mispricing][^mandadapu_2024_ml_odds]

> 上位概念卡 [consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)。下文均使用 PDF 物理页码，从第一页起计。

## 三、实证数据表与图表

### 3.1 Kaunitz 等（2017）Table 1 与历史模拟

PDF 第 6–9 页，Eq. (1)–(7)。历史终盘数据覆盖 32 家机构、818 个联赛及级别、479,440 场比赛。对某一结果先求各机构赔率的算术均值，再取倒数 $p_{\mathrm{cons}}=1/\operatorname{mean}(\Omega)$。扣除调整项后，原策略的筛选式为 $\max(\Omega)>1/(p_{\mathrm{cons}}-0.05)$。作者试过 $\alpha=0.01$ 至 $0.10$，并称 $0.06$ 与 $0.05$ 同样有利可图，但 $0.05$ 约有两倍的可下注场次。[^kaunitz_2017_mispricing]

#### Table 1（PDF 第 21 页，印刷第 20 页）

| 阶段 | 日期 | 净利润（USD） | 回报率 | 注单数 | 命中率 |
| --- | --- | ---: | ---: | ---: | ---: |
| 历史终盘 | 2005-01-01 至 2015-06-30 | 98,865 | 3.5% | 56,435 | 44.4% |
| 连续赔率（开赛前 1–5 小时） | 2015-09-01 至 2016-02-29 | 34,932 | 9.9% | 6,994 | 47.6% |
| 模拟下注 | 2016-03-06 至 2016-04-19 | 1,128.5 | 5.5% | 407 | 44.5% |
| 真实下注 | 2016-04-23 至 2016-09-18 | 957.5 | 8.5% | 265 | 47.2% |

按 Table 1 转录。第 15 页正文将模拟下注写为三个月、命中率 44.4%，真实下注命中率写作 `47.%`。若按同页所述每笔 50 美元重算，265 笔净利 957.5 美元与原表 8.5% 的回报率不一致。[^kaunitz_2017_mispricing]

- **历史终盘**（PDF 第 11–13 页）。随机基准有放回抽取 56,435 场，按策略中的主胜、平、客胜占比分配随机选项，并取各选项的最高报价，重复 2,000 次。策略与随机基准的平均赔率分别为 2.30 和 3.10，命中率分别为 44.4% 和 38.9%。随机基准平均回报 −3.32%，策略回报高出 10.82 个标准差，作者报告的随机基准尾概率低于十亿分之一。[^kaunitz_2017_mispricing]
- **赛前连续赔率**（PDF 第 13–14 页）。采集到 31,074 场，筛选窗口为开球前 5 小时至 1 小时。策略与随机基准的平均赔率分别为 2.32 和 3.29，随机基准命中率 38.4%、平均回报 +0.2%。策略回报高出 4.80 个标准差，作者报告的尾概率低于百万分之一。[^kaunitz_2017_mispricing]
- **模拟与实盘执行**（PDF 第 14–17 页）。仪表盘约 30% 的报价在交易者核对时已在庄家页面变动。重跑模拟时随机丢弃 30% 样本仍获利，实际限额造成的样本筛选可能并非随机。两阶段合计 672 笔、净利 2,086 美元、回报 6.2%。正文报告合并比较的随机基准回报 −0.7%、$p=0.089$。[^kaunitz_2017_mispricing]

### 3.2 Kaunitz 等（2017）Figures 1–4 与限额截图

| 原图及 PDF 物理页码 | 图示内容 | 原文证据 |
| --- | --- | --- |
| Figure 1，第 22 页 | 横轴是跨机构平均终盘赔率的倒数，纵轴是分箱后的赛果频率。由 0 至 1 按 0.0125 分箱，每箱至少 100 个观测 | 第 11 页给出的主胜、平、客胜 $R^2$ 依次为 0.999、0.995、0.998。[^kaunitz_2017_mispricing] |
| Figure 2，第 23–24 页 | A 为历史终盘，B 为开球前 1–5 小时。横轴为注单序号，纵轴为累计美元收益，右侧为随机基准终点分布 | 两个窗口各自与随机基准对照，见上节。图中没有跟踪同一离群报价向终盘收敛的比例。[^kaunitz_2017_mispricing] |
| Figure 3，第 24–25 页 | 模拟下注和实盘按注单序号接续绘制，累计利润有回撤 | 模拟下注与实盘分别报告 5.5% 和 8.5% 回报。[^kaunitz_2017_mispricing] |
| Figure 4，第 25 页 | 四张下注单的限额实例 | 第 16–17 页报告限额、拒单和人工审核妨碍实验继续。[^kaunitz_2017_mispricing] |

#### Figure 4 A–D（PDF 第 25 页，印刷第 24 页）

| 面板 | 机构 | 图注限额 | 截图提示概述 |
| --- | --- | ---: | --- |
| A | William Hill | 2,428.33 日元 | 注单未提交，输入注额超过允许上限。图注说明当时 5,000 日元约合 50 美元。 |
| B | Interwetten | 11.11 美元 | 超过上限的注额被重设为允许的最高注额。 |
| C | Sportingbet | 1.25 美元 | 未下注，提示可按调整后的注额确认。 |
| D | Betway | 10.45 美元 | 注单提示注额超过允许上限。 |

以上金额来自 Figure 4 图注和截图。附录 Box 1 是术语表（PDF 第 28–29 页），Supplementary Figure 1 是仪表盘与下注历史截图（第 29–30 页）。[^kaunitz_2017_mispricing]

### 3.3 Mandadapu（2024）Tables I–X

PDF 第 3–4 页。FBref 数据覆盖英超 2021–22、2022–23 两季，20 支球队，每季 380 场。以两支球队各自的比赛记录入表，共 **1,520 行 × 52 列**。`3.1.1 的球队视角标签为 `0=平`、`1=胜`、`2=负`。以下类别指标依次为精确率、召回率、F1。[^mandadapu_2024_ml_odds]

#### Tables I、II、IV、V、VII–X：训练窗口与特征集

| 原表 | PDF 页码 | 模型 | 窗口或特征集 | 准确率 | 类别 0 | 类别 1 | 类别 2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| I | 5 | RF | 两季 | 0.64 | 0.34 / 0.17 / 0.23 | 0.72 / 0.75 / 0.74 | 0.66 / 0.83 / 0.74 |
| I | 5 | RF | 一季 | 0.67 | 0.29 / 0.06 / 0.10 | 0.66 / 0.81 / 0.73 | 0.73 / 0.86 / 0.79 |
| I | 5 | RF | 最近 10 轮 | 0.47 | 0 / 0 / 0 | 0.56 / 0.71 / 0.63 | 0.42 / 0.79 / 0.55 |
| II | 5 | RF | 全部特征 | 0.68 | 0.43 / 0.28 / 0.34 | 0.68 / 0.78 / 0.72 | 0.77 / 0.80 / 0.78 |
| II | 5 | RF | RFE | 0.68 | 0.42 / 0.41 / 0.41 | 0.75 / 0.76 / 0.76 | 0.76 / 0.76 / 0.76 |
| II | 5 | RF | 相关性 | 0.62 | 0.30 / 0.31 / 0.31 | 0.67 / 0.68 / 0.64 | 0.75 / 0.73 / 0.74 |
| IV | 6 | SVM | 两季 | 0.66 | 0.37 / 0.33 / 0.34 | 0.79 / 0.74 / 0.76 | 0.71 / 0.80 / 0.75 |
| IV | 6 | SVM | 一季 | 0.72 | 0.50 / 0.34 / 0.41 | 0.76 / 0.81 / 0.79 | 0.77 / 0.85 / 0.81 |
| IV | 6 | SVM | 最近 10 轮 | 0.45 | 0.60 / 0.19 / 0.29 | 0.41 / 0.64 / 0.50 | 0.47 / 0.57 / 0.52 |
| V | 6 | SVM | 全部特征 | 0.72 | 0.50 / 0.41 / 0.45 | 0.77 / 0.80 / 0.78 | 0.76 / 0.81 / 0.79 |
| V | 6 | SVM | RFE | 0.70 | 0.53 / 0.31 / 0.39 | 0.77 / 0.81 / 0.79 | 0.68 / 0.90 / 0.73 |
| V | 6 | SVM | 相关性 | 0.66 | 0.36 / 0.16 / 0.22 | 0.73 / 0.90 / 0.76 | 0.67 / 0.81 / 0.73 |
| VII | 6–7 | KNN | 两季 | 0.62 | 0.25 / 0.03 / 0.06 | 0.60 / 0.83 / 0.70 | 0.58 / 0.75 / 0.71 |
| VII | 6–7 | KNN | 一季 | 0.65 | 0.30 / 0.19 / 0.23 | 0.70 / 0.81 / 0.75 | 0.72 / 0.75 / 0.73 |
| VII | 6–7 | KNN | 最近 10 轮 | 0.68 | 0.50 / 0.19 / 0.27 | 0.73 / 0.81 / 0.77 | 0.58 / 0.33 / 0.75 |
| VIII | 7 | KNN | 全部特征 | 0.62 | 0.25 / 0.03 / 0.06 | 0.60 / 0.83 / 0.70 | 0.58 / 0.75 / 0.71 |
| VIII | 7 | KNN | RFE | 0.65 | 0.30 / 0.19 / 0.23 | 0.70 / 0.81 / 0.75 | 0.72 / 0.75 / 0.73 |
| VIII | 7 | KNN | 相关性 | 0.68 | 0.50 / 0.19 / 0.27 | 0.73 / 0.81 / 0.77 | 0.58 / 0.33 / 0.75 |
| IX | 7 | XGBoost | 两季 | 0.63 | 0.43 / 0.25 / 0.32 | 0.78 / 0.77 / 0.77 | 0.69 / 0.85 / 0.76 |
| IX | 7 | XGBoost | 一季 | 0.68 | 0.33 / 0.06 / 0.11 | 0.74 / 0.81 / 0.77 | 0.67 / 0.90 / 0.77 |
| IX | 7 | XGBoost | 最近 10 轮 | 0.47 | 0.44 / 0.25 / 0.32 | 0.67 / 0.43 / 0.52 | 0.42 / 0.79 / 0.55 |
| X | 7–8 | XGBoost | 全部特征 | 0.63 | 0.33 / 0.05 / 0.11 | 0.74 / 0.81 / 0.77 | 0.67 / 0.90 / 0.77 |
| X | 7–8 | XGBoost | RFE | 0.66 | 0.38 / 0.09 / 0.15 | 0.75 / 0.81 / 0.78 | 0.63 / 0.33 / 0.72 |
| X | 7–8 | XGBoost | 相关性 | 0.66 | 0.20 / 0.16 / 0.23 | 0.71 / 0.75 / 0.73 | 0.66 / 0.35 / 0.74 |

#### Table III：随机森林（RF）第 38 轮预测（PDF 第 5 页）

| 主队 | 客队（原表拼写） | 实际结果 | Predicted 0 | Predicted 1 | Predicted 2 |
| --- | --- | --- | --- | --- | --- |
| Crystal Palace | Nottingham sorest | 0 | 3833 | 1096 | 66 |
| Leeds United | Tottenham | 2 | 1016 | 0 | 3934 |
| Arsenal | 'Outlives | 1 | 568 | 3997 | 435 |
| Leicester City | West Ham | 1 | 3440 | 3 | 1557 |
| Manchester United | Fulham | 1 | 1345 | 3655 | 0 |
| Everton | Bournemouth | 1 | 3336 | 4.57 | 1207 |
| Aston Villa | Brighton | 1 | 390 | 1911 | 2199 |
| Chelsea | Newcastle United | 0 | 2461 | 37 | 2502 |

保留原表拼写和数值。Table VI 将 Crystal Palace 和 Arsenal 的客队分别写作 Nottingham Forest 和 Wolves。Everton 行的 `4.57` 确见原表，预测列保留原始尺度。[^mandadapu_2024_ml_odds]

#### Table VI：支持向量机（SVM）第 38 轮预测（PDF 第 6 页）

| 主队 | 客队（原表拼写） | 实际结果 | Predicted 0 | Predicted 1 | Predicted 2 |
| --- | --- | --- | --- | --- | --- |
| Crystal Palace | Nottingham Forest | 0 | 150 | 150 | 0 |
| Leeds United | Tottenham | 2 | 0 | 0 | 300 |
| Arsenal | Wolves | 1 | 0 | 300 | 0 |
| Leicester City | West Ham | 1 | 150 | 0 | 150 |
| Manchester United | 'Fulham | 1 | 150 | 150 | 0 |
| Everton | Bournemouth | 1 | 0 | 150 | 150 |
| Aston Villa | Brighton | 1 | 0 | 150 | 150 |
| Chelsea | Newcastle United | 0 | 0 | 0 | 300 |

#### 3.3.1 方法与数据口径（PDF 第 2–8 页）

- **特征与评估**。原文比较随机森林（RF）、支持向量机（SVM）、K 近邻（KNN）及 XGBoost（XGB）。第 4 页介绍递归特征消除（RFE）及相关性矩阵，第 8 页讨论 34 个全量特征与 10 个入选特征，并指出 xG、xGA、SCA、GCA 较有影响。第 3 页称用球队的赛季均值替换末轮数据。[^mandadapu_2024_ml_odds]
- **正文与表格差异**。随机森林的最近 10 轮准确率按 Table I 为 0.47（第 4 页正文报 47.73%），RFE 准确率按 Table II 为 0.68（第 5 页正文报 69%）。KNN 的一季及最近 10 轮准确率按 Table VII 为 0.65 和 0.68（第 6–7 页正文分别报 62.67% 和 38.64%）。Table X 的部分 F1 与同列精确率、召回率并不相容，保留原印数值。[^mandadapu_2024_ml_odds]
- **平局与赔率**。平局召回随设置变化，例如 RF 最近 10 轮为 0，使用 RFE 时为 0.41（Tables I–II，第 5 页），SVM 两季为 0.33（Table IV，第 6 页）。第 2–3 页讨论超额概率，Eq. (1) 给出十进制赔率 $O=1/P$。Tables IX–X 报告 XGBoost 的分类表现。论文未提供真实开盘报价与模型估算赔率的逐场实证对照。[^mandadapu_2024_ml_odds]

## 六、学术原典脚注与 PDF 页码

[^kaunitz_2017_mispricing]: Kaunitz、Zhong 与 Kreiner（2017），arXiv:1710.02824v2。PDF 第 6–9 页为共识概率与筛选公式，第 11–17 页为历史模拟、执行及限额叙述，第 21 页为 Table 1，第 22–25 页为 Figures 1–4，第 28–30 页为附录。第 9 页原文 *"The expected value of each bet increases with the α parameter, while the number of games available for betting decreases."*
[^mandadapu_2024_ml_odds]: Mandadapu（2024），arXiv:2403.16282。PDF 第 2–3 页讨论赔率换算，第 3–4 页为数据及实验方法，第 5–8 页为 Tables I–X，第 8 页为讨论和结论。第 3 页原文 *"From each section, 34 pertinent statistics, alongside descriptive columns, are selected, resulting in a comprehensive table with 1520 rows and 52 columns."*
