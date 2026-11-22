---
x-id: 05-aiyer-wheatcroft-empirical-tables
title: Aiyer (2023) & Wheatcroft (2019) 结果偏见与概率评分实证表全集（Evidence Sub-Concept）
type: Concept
description: Aiyer 等的医疗情景结果偏见复现实验与 Wheatcroft 的足球概率评分模拟，附原表数据和 PDF 物理页码。
tags:
  - outcome-bias
  - proper-scoring-rules
  - empirical-tables
  - aiyer-2023
  - wheatcroft-2019
status: stable
x-domain: football-betting-actuarial
x-parent: scoring-and-bias-firewall.md
sources:
  - id: aiyer_2023_outcome_bias
    resource: "https://doi.org/10.5334/irsp.751"
    title: "Outcomes Affect Evaluations of Decision Quality: Replication and Extensions of Baron and Hershey’s (1988) Outcome Bias Experiment 1"
    x-authors: "Sriraj Aiyer, Hoi Ching Kam, Ka Yuk Ng, Nathaniel A. Young, Jiaxin Shi & Gilad Feldman"
    year: 2023
    usage_count: 1
  - id: wheatcroft_2019_scoring
    resource: "https://arxiv.org/abs/1908.08980v1"
    title: "Evaluating probabilistic forecasts of football matches: The case against the Ranked Probability Score"
    x-authors: "Wheatcroft, E."
    year: 2019
    usage_count: 1
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - when: 需要结果偏见防火墙规则、IGN/Brier 公式或复盘过程盲审步骤
    instead: scoring-and-bias-firewall.md
  - when: 需要全库 19 篇学术原典执行落点总矩阵
    instead: nineteen-papers-execution-matrix.md
generated: {by: "codex/wiki-provenance-repair", at: "2026-11-21T17:03:05Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
---

# Aiyer (2023) & Wheatcroft (2019) 实证数据表与图表全集

## 三、实证数据表与图表视觉规律转写（Tables & Figures）

本卡按 PDF 物理页定位。Aiyer 等复现了 Baron 和 Hershey 的实验 1，并添加扩展测量。Wheatcroft 的 2019 年预印本以两个模拟比较三种足球概率评分。[^aiyer_2023_outcome_bias][^wheatcroft_2019_scoring]

### 3.1 Aiyer 等（2023）医疗情景结果偏见复现

通过 CloudResearch/TurkPrime 在 MTurk 招募 707 人，筛除未完成者后为 705 人，按其余预注册条件排除后主分析为 **692 人**。参与者随机分入医生或患者决策 × 手术成功或失败四组，评的是实施手术的决定。情景设定中术中死亡风险固定为 8%。[^aiyer_2023_outcome_bias]

| 原表 | PDF 页 | 内容 |
| --- | --- | --- |
| Table 1 | 3 | 复现相似度分类。效应假说、操控和主要度量延续原研究，受试人群、线上设置和组间设计有变化。 |
| Table 2 | 4 | 两项原研究假说是成功组评价更高，以及自述不应看结果者也有偏见。扩展假说涉及结果重要性、责任和感知规范，并提出相应中介假说。 |
| Table 3 | 4 | 两份预注册都包括原研究假说、功效分析与排除条件。扩展假说和对因变量的 2 × 2 ANOVA 仅见于其中一份。 |
| Table 4 | 5 | 四组实验设计。决策质量量表 −3 至 3，结果重要性与感知规范 1 至 5，责任 1 至 7。 |

#### Table 5 · 四组测量均值（标准差），PDF p. 6

| 指标 | 医生成功（173） | 患者成功（171） | 医生失败（172） | 患者失败（176） |
| --- | ---: | ---: | ---: | ---: |
| 决策评价 | 1.81（0.84） | 1.76（0.79） | 0.45（1.55） | 0.90（1.36） |
| 结果重要性 | 4.49（0.82） | 4.40（0.77） | 4.13（1.04） | 4.28（0.91） |
| 责任 | 5.88（1.02） | 6.13（0.97） | 5.23（1.36） | 5.78（1.21） |
| 他人也会这样做 | 4.03（0.68） | 4.06（0.62） | 3.71（0.87） | 3.86（0.75） |

#### Table 6 · 评价理由编码计数，PDF p. 8

| 编码 | 医生成功 | 医生失败 | 患者成功 | 患者失败 | 合计 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 结果 | 45 | 19 | 28 | 24 | 116 |
| 伦理顾虑 | 16 | 29 | 3 | 0 | 48 |
| 其他 | 108 | 123 | 139 | 153 | 523 |
| 不明确 | 8 | 4 | 6 | 0 | 18 |
| 合计 | 177 | 175 | 176 | 177 | 705 |

本表沿用原表的 705 条口径。仅转写计数，原表「其他」所印百分比与该行计数及总数不一致。[^aiyer_2023_outcome_bias]

#### Table 7 · 原研究与复现的 Cohen’s d（95% 置信区间），PDF p. 8

| 决策者 | 原研究配对样本 | 复现独立样本 | 复现判定 |
| --- | --- | --- | --- |
| 患者 | 0.21 [−0.23, 0.66] | 0.77 [0.62, 0.93] | 检出信号，方向相同 |
| 医生 | 0.53 [0.06, 0.99] | 1.10 [0.94, 1.26] | 检出信号，方向相同 |
| 所有情景汇总 | 0.90 [0.37, 1.42] | — | — |

决策质量的结果主效应为 F(1, 688) = 152.37，p < .001（p. 7）。自述不应考虑结果的受试者也出现结果偏见，正文报告 d = 0.64、95% CI [0.21, 1.08]（p. 8）。图 1（p. 7）显示成功组对同一选择评分更高，且失败时医生获评低于患者。图 2（p. 9）、图 3–4（p. 10）分别呈现结果重要性、感知责任和感知规范。配对与独立样本的效应量须谨慎对照。[^aiyer_2023_outcome_bias]

### 3.2 Wheatcroft（2019）足球概率评分对照

#### Table 1 · Constantinou 与 Fenton 的五场假想比赛，PDF p. 8

每个向量按主胜、平局、客胜排列。末列记录 Constantinou 与 Fenton 在给定赛果下的偏好。[^wheatcroft_2019_scoring]

| 场次 | α | β | 给定赛果 | 原案例偏好 |
| --- | --- | --- | --- | --- |
| 1 | (1, 0, 0) | (0.9, 0.1, 0) | 主胜 | α |
| 2 | (0.8, 0.1, 0.1) | (0.5, 0.25, 0.25) | 主胜 | α |
| 3 | (0.35, 0.3, 0.35) | (0.6, 0.3, 0.1) | 平局 | α |
| 4 | (0.6, 0.25, 0.15) | (0.6, 0.15, 0.25) | 主胜 | α |
| 5 | (0.57, 0.33, 0.1) | (0.6, 0.2, 0.2) | 主胜 | α |

#### Table 2 · 图 1–2 配色，PDF p. 10

| 颜色 | IGN | RPS | Brier |
| --- | --- | --- | --- |
| 绿 | α | β | β |
| 蓝 | β | α | β |
| 红 | β | β | α |
| 青绿 | α | α | β |
| 棕 | α | β | α |
| 紫 | β | α | α |
| 黄 | β | β | β |
| 黑 | α | α | α |

图 1–2（pp. 11–12）的每个点是一种假定的赛果分布，位置由主胜和平局概率决定，颜色表示各规则在该分布下按期望分数偏好的候选预测。作者据此反对凭单次赛果给预测质量定论（pp. 8–13）。[^wheatcroft_2019_scoring]

#### Table 3 · 模拟使用的英格兰五级联赛数据，PDF p. 26

| 联赛 | 最早赛季 | 场数 |
| --- | --- | ---: |
| 英超 | 2005/2006 | 6460 |
| 英冠 | 2005/2006 | 6624 |
| 英甲 | 2005/2006 | 6624 |
| 英乙 | 2005/2006 | 6624 |
| 英格兰全国联赛 | 2005/2006 | 6488 |

作者取数据中各赛果的最高赔率，将倒数归一化，构造第二个模拟所用的概率分布（p. 26）。Table 1–3 即该版本的全部原表。[^wheatcroft_2019_scoring]

#### 3.2.1 Wheatcroft (2019) 图表视觉规律转写（Figures 1–7）

图 3–4（pp. 19–20）比较不同样本量下各评分规则选中真实分布预测系统的概率。第五场在几乎所有受测样本量下 IGN 都领先，第四场 IGN 和 Brier 相近且优于 RPS，第三场极小样本存在例外（pp. 17–18）。图 5–7（pp. 22–24）展示第二个模拟中的候选预测对及识别表现。两个候选分布较接近时，IGN 通常比 Brier 更能选中真实分布，Brier 通常优于 RPS。候选分布差异较大时，Brier 与 RPS 通常没有显著差异。作者据两个模拟推荐 IGN，并保留对不同类型的不完美预测仍需研究的限定（p. 25）。[^wheatcroft_2019_scoring]

IGN 只取实际发生类别的预测概率，Brier 和 RPS 同时受其他类别的分配影响。RPS 使用累积概率，因而纳入类别顺序（pp. 3–7）。[^wheatcroft_2019_scoring]

> **【本地策略】** 揭比分前先冻结赛前证据、概率和反证条件，用当时可取得的信息盲审过程。失手后不倒推当时应弃用某机构报价，也不补写未证实的内幕。概率评分按系统的 IGN/Brier 口径累计，复盘规则见[评分与结果偏见](scoring-and-bias-firewall.md)。

## 学术原典脚注与物理页码锚点

[^aiyer_2023_outcome_bias]: Aiyer、Kam、Ng、Young、Shi 与 Feldman（2023），*Outcomes Affect Evaluations of Decision Quality: Replication and Extensions of Baron and Hershey’s (1988) Outcome Bias Experiment 1*，DOI 10.5334/irsp.751。PDF p. 3 表 1，p. 4 表 2–3，p. 5 表 4 及样本筛选，p. 6 表 5，p. 7 图 1 与主分析，p. 8 表 6–7，pp. 9–10 图 2–4。
[^wheatcroft_2019_scoring]: Edward Wheatcroft（2019），*Evaluating probabilistic forecasts of football matches: The case against the Ranked Probability Score*，arXiv:1908.08980v1。PDF pp. 3–7 三种评分，pp. 8、10、26 表 1–3，pp. 11–12、19–20、22–24 图 1–7，p. 25 结论。
