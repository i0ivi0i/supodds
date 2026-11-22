---
x-id: 01-goto-empirical-tables
title: Goto et al. (2026) OO-EPC 与 FL-GLM 实证数据表全集（Evidence Sub-Concept）
type: Concept
description: Goto、Takeishi 与 Yairi（2026）对 90,014 场足球比赛和 9 届 Kaggle 篮球竞赛的 Tables 1–7 与 Figures 1–2。
tags:
  - de-vigging
  - oo-epc
  - fl-glm
  - empirical-tables
  - goto-2026
status: stable
x-domain: football-betting-actuarial
x-parent: ../features/de-vigging-oo-epc.md
sources:
  - id: goto_2026_oo_epc
    resource: "https://arxiv.org/abs/2604.17194"
    title: "Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models"
    x-authors: "Goto, K., Takeishi, N., & Yairi, T."
    year: 2026
    usage_count: 1
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-15T00:00:00Z"
not:
  - when: 需要四大做市流派分工、三大合谋判别算子（掩护出货/共振设防/内幕警报）或 OO-EPC 十步推演法则
    instead: ../features/de-vigging-oo-epc.md
generated: {by: "codex/wiki-provenance-repair", at: "2026-11-21T17:28:19Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
---

# Goto et al. (2026) OO-EPC 与 FL-GLM 实证数据表全集

> 样本口径见 PDF 第 7 页。football-data.co.uk 收录的 2012–2024 赛季比赛共 90,014 场，涉及五家机构。下文均用 PDF 实际页序。[^goto_2026_oo_epc] 父概念：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)。

## 3.1 五大机构去水精度对数损失对比表（Goto Tables 1 & 2）

### Table 1：五种纯赔率去水方法（Odds-Only Methods）在五大机构上的平均自然对数损失（Mean Log-Loss）
PDF 第 8 页。粗体按原表表示与 OO-EPC 比较达到双尾 Bootstrap 显著性阈值 0.05。Bet365 的 Numerical Shin 与 Power、William Hill 的 Power 显著优于 OO-EPC，其余三家由 OO-EPC 显著领先。[^goto_2026_oo_epc]

| Odds-Only Method | Bet365 | Bet&Win | Interwetten | Pinnacle | William Hill |
| --- | ---: | ---: | ---: | ---: | ---: |
| Multiplicative | 1.00372 | 1.00417 | 1.00575 | 1.00449 | 1.00425 |
| Numerical Shin | **1.00336** | 1.00356 | 1.00477 | 1.00432 | 1.00360 |
| Analytical Shin | 1.00362 | 1.00368 | 1.00479 | 1.00430 | 1.00404 |
| Power | **1.00334** | 1.00350 | 1.00455 | 1.00431 | **1.00349** |
| Our Proposed（OO-EPC） | 1.00341 | **1.00349** | **1.00449** | **1.00428** | 1.00359 |

### Table 2：三种广义线性模型（GLMs）在五大机构上的平均自然对数损失（Mean Log-Loss）
PDF 第 9 页。粗体表示 FL-GLM 在双尾 Bootstrap 检验阈值 0.05 下显著优于表中另外两种 GLM。[^goto_2026_oo_epc]

| Generalised Linear Model | Bet365 | Bet&Win | Interwetten | Pinnacle | William Hill |
| --- | ---: | ---: | ---: | ---: | ---: |
| Multinomial Logistic | 1.00573 | 1.00601 | 1.00550 | 1.00557 | 1.00473 |
| Ordered Logistic | 1.00722 | 1.00766 | 1.00684 | 1.00680 | 1.00637 |
| Our Proposed（FL-GLM） | **1.00375** | **1.00404** | **1.00333** | **1.00306** | **1.00239** |

## 3.2 传统去水假设检验（Goto Tables 3 & 4）

### Table 3：各纯赔率方法下“对数损失（Log-Loss）”与“账面总概率（Booksum $s$）”跨赛季相关性检验
PDF 第 9 页。先按机构与赛季组合计算平均对数损失和平均账面总概率，再按方法计算相关性。相关性均为弱正且不显著，未给 Shin 假设提供显著支持。[^goto_2026_oo_epc]

| Odds-Only Method | Log-Loss 与 Booksum 相关系数 | p-value |
| --- | ---: | ---: |
| Multiplicative | 0.1085 | 0.4093 |
| Numerical variant of Shin | 0.0744 | 0.5723 |
| Analytical variant of Shin | 0.0828 | 0.5294 |
| Power | 0.0672 | 0.6097 |
| Our Proposed（OO-EPC） | 0.0661 | 0.6159 |

### Table 4：五大机构 FL-GLM 拟合幂参数与归一化项均值
PDF 第 9 页。五家拟合幂参数均大于 1，拟合归一化项均值均小于 1。[^goto_2026_oo_epc]

| Bookmaker | FL-GLM 的 β | FL-GLM 归一化项均值 |
| --- | ---: | ---: |
| Bet365 | 1.08 | 0.98 |
| Bet&Win | 1.12 | 0.96 |
| Interwetten | 1.15 | 0.95 |
| Pinnacle | 1.06 | 0.97 |
| William Hill | 1.12 | 0.96 |

## 3.3 平局低估偏差柱状图视觉规律转写（Goto Figures 1 & 2）

### Figure 1 转写：五种纯赔率方法的预期与实际平局数
PDF 第 9 页，按图例与各组柱位置逐柱抄录。双尾泊松检验见第 8 页，阈值为 0.05。[^goto_2026_oo_epc]

| Bookmaker | Multiplicative | Numerical variant of Shin | Analytical variant of Shin | Power | Ours（OO-EPC） | Actual Draws |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bet365 | 23575.9 | 23299.6 | 23006.8 | 23119 | 23095.3 | 23649 |
| Bet&Win | 23583.6 | 23242.2 | 22871.7 | 23029.8 | 22985.6 | 23534 |
| Interwetten | 22812.8 | 22450.6 | 22051.6 | 22221.4 | 22176.2 | 22528 |
| Pinnacle | 23373.6 | 23226.6 | 23075 | 23133.6 | 23120.1 | 23414 |
| William Hill | 23583.8 | 23266.9 | 22925.9 | 23054 | 23033.7 | 23224 |

显著低估平局的方法按原文分组。Bet365 为两种 Shin、Power 与 OO-EPC，Bet&Win 和 Interwetten 为 Analytical Shin、Power 与 OO-EPC，Pinnacle 和 William Hill 仅 Analytical Shin。Multiplicative 在五家均无显著差异。作者据此提出平局冷热偏差可能弱于决胜结果的假设。[^goto_2026_oo_epc]

### Figure 2 转写：三种广义线性模型的预期与实际平局数
PDF 第 10 页。第 8 页报告 FL-GLM 在 Bet365、Bet&Win、Interwetten、William Hill 显著低估平局，在 Pinnacle 未达显著。两种 Logistic 模型在五家均无显著差异。[^goto_2026_oo_epc]

| Bookmaker | Multinomial Logistic | Ordered Logistic | Ours（FL-GLM） | Actual Draws |
| --- | ---: | ---: | ---: | ---: |
| Bet365 | 11767 | 11797.9 | 11523 | 11900 |
| Bet&Win | 11804.3 | 11837.7 | 11389.6 | 11720 |
| Interwetten | 11341.3 | 11368 | 10947.3 | 11195 |
| Pinnacle | 11752.5 | 11784.8 | 11478.8 | 11652 |
| William Hill | 11574 | 11603.4 | 11398.2 | 11624 |

## 3.4 Kaggle 年度体育预测竞赛真实不确定性检验表（Goto Tables 5–7）

### Table 5：Kaggle 竞赛结果（PDF 第 11 页）

| Iteration | Result |
| --- | --- |
| 2019 Mens | No Medal |
| 2019 Womens | Silver Medal (95th percentile) |
| 2021 Mens | No Medal |
| 2021 Womens | Silver Medal (90th percentile) |
| 2022 Mens | No Medal |
| 2022 Womens | Gold Medal (98th percentile) |
| 2023 Combined | No Medal |
| 2024 Combined | Bronze Medal (91st percentile) |
| 2025 Combined | Bronze Medal (90th percentile) |

同页正文另报告，9 届有 5 届进前 10%。在参与者名次均匀且各次独立的假设下，普通参与者达到或超过该次数的二项概率约为 0.0009。作者说明参赛解另有数据处理，竞赛分析不支持将成绩因果归于 OO-EPC。[^goto_2026_oo_epc]

### Table 6：竞赛奖牌成功率（PDF 第 12 页）

| Success Criteria | Success Rate | p-value for Average Participant |
| --- | ---: | ---: |
| Medals | 5/9 = 55.6% | 0.0038 |
| Silver Medals | 3/9 = 33.3% | 0.0229 |
| Gold Medals | 1/9 = 11.1% | 0.1225 |
| Medals for Women’s included Iterations | 5/6 = 83.3% | 0.0005 |
| Silver Medals for Women’s included Iterations | 3/6 = 50.0% | 0.0080 |
| Gold Medals for Women’s included Iterations | 1/6 = 16.7% | 0.0867 |

### Table 7：独立赛制下的奖牌对数损失阈值（PDF 第 12 页）

| Iteration | Gold Medal | Silver Medal | Bronze Medal |
| --- | ---: | ---: | ---: |
| 2019 Mens | 0.43815 | 0.45214 | 0.46116 |
| 2019 Womens | 0.34042 | 0.36147 | 0.37425 |
| 2021 Mens | 0.56942 | 0.58990 | 0.60065 |
| 2021 Womens | 0.40776 | 0.43979 | 0.45302 |
| 2022 Mens | 0.58480 | 0.60358 | 0.61141 |
| 2022 Womens | 0.41333 | 0.42675 | 0.43643 |

同年同奖牌级别的女篮阈值均更低。作者将含女篮届次成绩更好的原因表述为假设。[^goto_2026_oo_epc]

---

## 学术原典脚注与物理页码锚点

[^goto_2026_oo_epc]: Goto, K., Takeishi, N., & Yairi, T. (2026), *Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models* (arXiv:2604.17194v1, PDF pp. 7–12).
