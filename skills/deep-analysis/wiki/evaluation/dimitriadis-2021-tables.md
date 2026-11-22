---
x-id: 10-dimitriadis-empirical-tables
title: Dimitriadis et al. (2021) CORP 保序回归可靠性图实证表全集（Evidence Sub-Concept）
type: Concept
description: Dimitriadis、Gneiting 与 Jordan（2021）的二元评分规则与尼亚美降水预报评分分解（Tables 1–2），以及 CORP 可靠性、区分度与模拟结果（Figures 1–6）。
tags:
  - corp-reliability
  - isotonic-regression
  - mcb-dsc-unc
  - empirical-tables
  - dimitriadis-2021
status: stable
x-domain: football-betting-actuarial
x-parent: corp-calibration-decomposition.md
sources:
  - id: dimitriadis_2021_corp
    resource: "https://www.pnas.org/doi/10.1073/pnas.2016191118"
    title: "Stable reliability diagrams for probabilistic classifiers"
    x-authors: "Dimitriadis, T., Gneiting, T., & Jordan, A. I."
    year: 2021
    usage_count: 1
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-15T00:00:00Z"
not:
  - when: 需要 PAV 保序回归算法、MCB - DSC + UNC 分解定理、Mincer-Zarnowitz 四分类残差归因映射或十步推演法则
    instead: corp-calibration-decomposition.md
generated: {by: "codex/wiki-provenance-repair", at: "2026-11-21T17:28:19Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
---

# Dimitriadis et al. (2021) CORP 保序回归可靠性图实证表全集

> 论文的实证案例是尼日尔尼亚美 2016 年 7–9 月的降水概率预报，共 92 个预测值（PDF 第 1–2 页）。ENS 是 ECMWF 的 52 成员集合预测，EPC 是扩展概率气候态基准，EMOS 是经集合模型输出统计后处理的 ENS，Logistic 是纯数据驱动的统计预报。父概念见 [corp-calibration-decomposition](corp-calibration-decomposition.md)。[^dimitriadis_2021_corp]

## 3.1 Table 1：二元事件的概率评分规则

PDF 第 7 页。表 1 列出评分规则的解析式及其恰当性。[^dimitriadis_2021_corp]

| Score | Propriety | $S(x,y)$ |
| --- | --- | --- |
| Brier | Strict | $(x-y)^2$ |
| Logarithmic | Strict | $-y\log x-(1-y)\log(1-x)$ |
| Misclassification error | Nonstrict | $\mathbf{1}(x<\tfrac12,\,y=1)+\mathbf{1}(x>\tfrac12,\,y=0)+\tfrac12\mathbf{1}(x=\tfrac12)$ |

## 3.2 Table 2：降水概率预报的 CORP Brier 分解

PDF 第 7 页。按原表保留三位小数，分项舍入后可能与显示的总分末位不同。[^dimitriadis_2021_corp]

| Forecast | $\bar{S}_X$ | MCB | DSC | UNC |
| --- | ---: | ---: | ---: | ---: |
| ENS | 0.266 | 0.066 | 0.044 | 0.244 |
| EPC | 0.234 | 0.022 | 0.032 | 0.244 |
| EMOS | 0.232 | 0.018 | 0.030 | 0.244 |
| Logistic | 0.206 | 0.017 | 0.056 | 0.244 |

## 3.3 Dimitriadis, Gneiting & Jordan (2021) 图表视觉规律

| 原图与 PDF 页码 | 面板与原文结论 |
| --- | --- |
| Figure 1，第 2 页 | ENS（A/B）、EPC（C/D）、Logistic（E/F）。左列固定为 10 个等宽箱，右列用 CORP 与 90% 一致性带。横轴为原预测值，纵轴为条件事件概率，底部为 92 个预测值的分布。 |
| Figure 2，第 3 页 | 同一 EMOS 样本用 9、10、11 个等宽箱（A–C）会得到不同形状。10 箱图的尖峰说明稀疏箱容易出现不稳定估计（正文第 4 页）。D 为 CORP 与 90% 一致性带，分解数值见表 2。 |
| Figure 3，第 5 页 | 模拟样本量 1,024。预测值均匀分布，A/B 离散、C/D 连续，真实条件事件概率为 $\sqrt{x}$。A/C 用 90% 一致性带，B/D 用 90% 置信带。A 使用离散渐近理论，B–D 使用重抽样。 |
| Figure 4，第 6 页 | 上排为一致性带，下排为置信带。比较均匀、线性密度和 Beta 混合三种预测值分布在离散与连续情形下的逐点平均覆盖率。名义覆盖率为 90%，共 1,000 次模拟。正文第 5 页指出覆盖率总体接近名义水平或略偏保守，尤其在大样本下。 |
| Figure 5，第 8 页 | EMOS（A）与 Logistic（B）的 CORP 区分度图。上方直方图显示原预测分布，右侧显示 PAV 重校准后的分布。Logistic 的重校准分布更分散，DSC 较大，而两者 MCB 接近（正文第 7 页及表 2）。 |
| Figure 6，第 9 页 | 以 1,000 次模拟的平均 MSE 比较 CORP 和传统分箱对条件事件概率的估计。图示模拟设置中，CORP 的 MSE 在所示各样本量均较低，优势在非均匀且取值多时更明显（正文第 8 页）。 |

以上图号、面板和样本口径均取自本版 PDF。[^dimitriadis_2021_corp]

---

## 学术原典脚注与物理页码锚点

[^dimitriadis_2021_corp]: Dimitriadis, T., Gneiting, T., & Jordan, A. I. (2021), *Stable reliability diagrams for probabilistic classifiers*, *PNAS* 118(8), e2016191118. PDF 共 10 页，Tables 1–2 均在第 7 页。
