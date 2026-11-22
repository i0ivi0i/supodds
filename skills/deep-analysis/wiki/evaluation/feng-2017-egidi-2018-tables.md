---
x-id: 08-feng-egidi-empirical-tables
title: Feng (2017) 与 Egidi (2018) 动态进球过程与 Skellam 实证表全集（Evidence Sub-Concept）
type: Concept
description: Feng 的英超 Skellam 赔率校准与单场动态示例，以及 Egidi 用历史赛果和赔率预测四联赛的实证表与图。
tags:
  - dynamic-goal-processes
  - skellam-distribution
  - empirical-tables
  - feng-2017
  - egidi-2018
status: stable
x-domain: football-betting-actuarial
x-parent: ../features/goal-processes-skellam.md
sources:
  - id: feng_2017_goals
    resource: "https://arxiv.org/abs/1604.03614v5"
    title: "The Market for English Premier League (EPL) Odds"
    x-authors: "Guanhao Feng, Nicholas Polson & Jianeng Xu"
    year: 2017
    usage_count: 1
  - id: egidi_2018_bayesian_odds
    resource: "https://arxiv.org/abs/1802.08848"
    title: "Combining historical data and bookmakers' odds in modelling football scores"
    x-authors: "Leonardo Egidi, Francesco Pauli & Nicola Torelli"
    year: 2018
    usage_count: 1
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-15T00:00:00Z"
not:
  - when: 需要总进球 T 与净胜球 D 联合支撑集奇偶互锁定理、表 3.2C 实操对账矩阵或十步推演法则
    instead: ../features/goal-processes-skellam.md
generated: {by: "codex/gpt-6.1-sol", at: "2026-11-22T09:26:40Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
---

# Feng (2017) 与 Egidi (2018) 动态进球过程与 Skellam 实证表全集

本卡按两份 arXiv PDF 的物理页标注原表和图。Feng 的 1,520 场英超校准与单场滚球赔率示例是两项不同分析。Egidi 的预测用历史赛果与庄家赔率两路信息，检验四个联赛。[^feng_2017_goals][^egidi_2018_bayesian_odds]

关联概念见 [goal-processes-skellam](../features/goal-processes-skellam.md)。

<a id="31-feng-polson--xu-2017-交易所波胆矩阵与动态进球实证表tables-13"></a>
<a id="表-31a典型深盘强弱对阵主队深度热门-home-heavy-fav-vs-客队受让弱旅-away-dog波胆隐含概率与模型拟合对比表feng-2017-table-1"></a>
<a id="表-31b全场-6-个-15-分钟分段进球率与比分差状态依赖参数估计表feng-2017-table-2--section-3"></a>
<a id="表-31cladbrokes-赛前波胆赔率原表table-1市场隐含净胜球-vs-skellam-概率分布原表table-2-hatlambdaa--233-hatlambdab--144与全场-11-个时间节点动态隐含波动率原表table-3"></a>

## 3.1 Feng、Polson 与 Xu 的赛前赔率与动态进球模型

研究用 2012–2016 年的 1,520 场英超作校准，每季 380 场。另用 Ladbrokes 的 18 场比赛、238 个分差结果比较模型与市场概率。下列三表来自埃弗顿对西汉姆联的单场示例（第 11–19 页）。[^feng_2017_goals]

### Table 1：Ladbrokes 赛前波胆分数赔率（第 16 页）

| 主队进球 \ 客队进球 | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 11/1 | 12/1 | 28/1 | 66/1 | 200/1 | 450/1 |
| 1 | 13/2 | 6/1 | 14/1 | 40/1 | 100/1 | 350/1 |
| 2 | 7/1 | 7/1 | 14/1 | 40/1 | 125/1 | 225/1 |
| 3 | 11/1 | 11/1 | 20/1 | 50/1 | 125/1 | 275/1 |
| 4 | 22/1 | 22/1 | 40/1 | 100/1 | 250/1 | 500/1 |
| 5 | 50/0 | 50/1 | 90/1 | 150/1 | 400/1 | — |
| 6 | 100/1 | 100/1 | 200/1 | 250/1 | — | — |
| 7 | 250/1 | 275/1 | 375/1 | — | — | — |
| 8 | 325/1 | 475/1 | — | — | — | — |

短横为原表空白。主队 5 球、客队 0 球在 PDF 印为 `50/0`，按原貌保留，不能当作可计算的分数赔率。

### Table 2：赛前净胜球的市场与 Skellam 概率（第 17 页）

| 概率（%） | -4 | -3 | -2 | -1 | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 市场 | 1.70 | 2.03 | 4.88 | 12.33 | 21.93 | 22.06 | 16.58 | 9.82 | 4.72 | 2.23 |
| Skellam | 0.78 | 2.50 | 6.47 | 13.02 | 19.50 | 21.08 | 16.96 | 10.61 | 5.37 | 2.27 |

原表给出赛前 $\hat{\lambda}^A=2.33$、$\hat{\lambda}^B=1.44$，并按印刷精度报告概率。

### Table 3：单场比赛的等效全场进球参数与隐含波动率（第 19 页）

| 指标（$t$ 为已进行时间比例） | 0 | 0.11 | 0.22 | 0.33 | 0.44 | 0.50 | 0.61 | 0.72 | 0.83 | 0.94 | 1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $\hat{\lambda}_t^A/(1-t)$ | 2.33 | 2.51 | 2.53 | 2.46 | 1.89 | 1.85 | 2.12 | 2.12 | 2.61 | 4.61 | 0 |
| $\hat{\lambda}_t^B/(1-t)$ | 1.44 | 1.47 | 1.59 | 1.85 | 2.17 | 2.17 | 2.56 | 2.90 | 3.67 | 5.92 | 0 |
| $(\hat{\lambda}_t^A+\hat{\lambda}_t^B)/(1-t)$ | 3.78 | 3.98 | 4.12 | 4.31 | 4.06 | 4.02 | 4.68 | 5.03 | 6.28 | 10.52 | 0 |
| $\sigma_{IV,t}$ | 1.94 | 1.88 | 1.79 | 1.70 | 1.50 | 1.42 | 1.35 | 1.18 | 1.02 | 0.76 | 0 |

终场列 `0` 依原表呈现。在 $t=1$ 时代入比例式分母为零。表中对剩余时间做了归一化，不能把结果当作跨场次固定分段进球率。

<a id="32-egidi-pauli--torelli-2018-层次贝叶斯赔率先验模型样本外验证全表tables-13"></a>
<a id="表-32a四大联赛争冠前三table-1与保级倒数前三table-2后验排名概率实际积分及三项投注平均正确概率table-3-barp原图真值表"></a>
<a id="表-32a-2四大模型架构设定与先验信息源对比表egidi-2018-section-34"></a>
<a id="表-32b欧洲主流联赛下半程190-场样本外预测brier-score伪-r2-与正确率全面对比表egidi-2018-tables-2--3-pp-1519"></a>

## 3.2 Egidi、Pauli 与 Torelli 的排名与三项概率检验

样本覆盖德甲、英超、西甲、意甲的 2007/08 至 2016/17 赛季，前九季训练，第十季测试，共用七家庄家的三项赔率。模型把历史估计与赔率反推的进球率作凸组合。论文报告 MCMC 5,000 次迭代，前 1,000 次预热（第 12–14 页）。[^egidi_2018_bayesian_odds]

### Table 1：四联赛前三名后验概率（第 22 页）

| 联赛 | 球队 | P(第一) | P(第二) | P(第三) | 实际名次 | 实际积分 |
| --- | --- | --- | --- | --- | --- | --- |
| 德甲 | Bayern Munich | 0.8168 | 0.1508 | 0.0248 | 1 | 82 |
| 德甲 | RB Leipzig | 0.008 | 0.0284 | 0.0608 | 2 | 67 |
| 德甲 | Dortmund | 0.1332 | 0.4712 | 0.1856 | 3 | 64 |
| 英超 | Chelsea | 0.1396 | 0.1592 | 0.1584 | 1 | 93 |
| 英超 | Tottenham | 0.1096 | 0.132 | 0.1424 | 2 | 86 |
| 英超 | Man City | 0.3904 | 0.2004 | 0.1388 | 3 | 78 |
| 西甲 | Real Madrid | 0.3868 | 0.4844 | 0.1076 | 1 | 93 |
| 西甲 | Barcelona | 0.5652 | 0.3536 | 0.0728 | 2 | 90 |
| 西甲 | Ath Madrid | 0.046 | 0.1348 | 0.5556 | 3 | 78 |
| 意甲 | Juventus | 0.592 | 0.2335 | 0.107 | 1 | 91 |
| 意甲 | Roma | 0.1535 | 0.263 | 0.2595 | 2 | 87 |
| 意甲 | Napoli | 0.206 | 0.2965 | 0.213 | 3 | 86 |

### Table 2：四联赛后三名后验概率（第 22 页）

| 联赛 | 球队 | P(第一降级) | P(第二降级) | P(第三降级) | 实际名次 | 实际积分 |
| --- | --- | --- | --- | --- | --- | --- |
| 德甲 | Wolfsburg | 0.0212 | 0.0236 | 0.0064 | 16 | 37 |
| 德甲 | Ingolstadt | 0.0952 | 0.0904 | 0.0912 | 17 | 32 |
| 德甲 | Darmstadt | 0.1192 | 0.1552 | 0.2528 | 18 | 25 |
| 英超 | Hull | 0.1384 | 0.1512 | 0.1428 | 18 | 34 |
| 英超 | Middlesbrough | 0.118 | 0.1448 | 0.1812 | 19 | 28 |
| 英超 | Sunderland | 0.1272 | 0.1228 | 0.1144 | 20 | 24 |
| 西甲 | Sp Gijon | 0.1132 | 0.1112 | 0.1016 | 18 | 31 |
| 西甲 | Osasuna | 0.1464 | 0.174 | 0.228 | 19 | 22 |
| 西甲 | Granada | 0.138 | 0.1748 | 0.2476 | 20 | 20 |
| 意甲 | Empoli | 0.0795 | 0.066 | 0.0415 | 18 | 32 |
| 意甲 | Palermo | 0.132 | 0.1765 | 0.1205 | 19 | 26 |
| 意甲 | Pescara | 0.1215 | 0.178 | 0.46 | 20 | 18 |

### Table 3：三项结果的平均正确概率（第 27 页）

| 联赛 | 模型 | Shin | 基本归一化 |
| --- | --- | --- | --- |
| Bundesliga | 0.4010 | 0.4100 | 0.4072 |
| Premier League | 0.4349 | 0.4516 | 0.4480 |
| La Liga | 0.4553 | 0.4584 | 0.4549 |
| Serie A | 0.4430 | 0.4554 | 0.4507 |

该指标取实际发生结果的预测概率再求平均。Shin 在表中四个联赛均高于模型，模型仅在西甲高于基本归一化。两种赔率基准取七家庄家的平均（第 25、27 页）。

<a id="图-33a全场-90-分钟非齐次进球强度加速曲线与比分差反馈轨迹坐标表feng-polson--xu-2017-figures-16-pp-1420"></a>

## 3.3 核心图表视觉规律结构化转写（Figures Transcription）

| 论文与 PDF 页 | 原图与正文所示 |
| --- | --- |
| Feng Figure 1（7） | 假定双方强度相同，随共同进球率上升，平局概率下降，分差分布变宽。 |
| Feng Figure 2（11） | 单场赛前及中场分差分布与模拟路径。中场面板以当时赔率更新。 |
| Feng Figure 3（12） | 18 场的分差概率与市场总体接近。右侧对数赔率分位图存在尾端差异。 |
| Feng Figure 4（14） | 1,520 场的市场胜率与平局概率关系。原型 Skellam 低估平局概率，第二种平局膨胀做法拟合更接近。右图比较分组市场主胜概率与主胜频率。 |
| Feng Figure 5（16） | 单场多个时点的市场与模型分差概率并列比较，使用表 3 的估计参数。 |
| Feng Figure 6（17–18） | 单场赔率反推的胜平负概率随进球和红牌等赛事事件更新，黑线为隐含波动率。 |
| Feng Figure 7（19） | 动态曲线与固定强度之和的曲线比较。按剩余时间折算的参数在示例末段升高，但原表中也有回落。 |
| Egidi Figure 1（9） | 西甲三项赔率的 Shin 概率和倒数归一化概率对照。 |
| Egidi Figure 2（16） | 英超球队历季攻防参数及后验 50% 区间。升班前缺失该级别比赛的区间较宽。 |
| Egidi Figure 3（17） | 2,754 场德甲训练样本的主客混合权重后验 50% 区间，按权重排序。 |
| Egidi Figure 4（19） | 四联赛实际与后验复制数据的净胜球分布作预测检验。 |
| Egidi Figure 5（21） | 皇马对巴萨、桑普多利亚对尤文的比分预测分布。方框标记实际比分，深浅表示后验概率。 |
| Egidi Figure 6（23–24） | 联赛积分的后验 50% 区间与实际积分，整体接近，也有莱比锡、切尔西等偏差。 |
| Egidi Figure 7（26） | 七家庄家下两种投注策略的期望利润与标准误，按四个联赛分面。 |

【本地策略】赛前推演仅用开球前证据。滚球图用于理解赛事信息如何进入价格，不把单场轨迹当作固定盘口触发条件。

## 学术原典脚注与物理页码锚点

[^feng_2017_goals]: Feng, Polson & Xu (2017), *The Market for English Premier League (EPL) Odds*, arXiv:1604.03614v5。Tables 1–3 见 PDF 第 16、17、19 页，Figures 1–7 见第 7–19 页。
[^egidi_2018_bayesian_odds]: Egidi, Pauli & Torelli (2018), *Combining historical data and bookmakers' odds in modelling football scores*, arXiv:1802.08848v1。Tables 1–2 见 PDF 第 22 页，Table 3 见第 27 页，Figures 1–7 见第 9–26 页。
