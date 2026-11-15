---
id: 01-goto-empirical-tables
title: Goto et al. (2026) OO-EPC 与 FL-GLM 实证数据表全集（Evidence Sub-Concept）
type: Concept
description: 东京大学 Goto, Takeishi & Yairi (2026) 在 90,014 场欧洲足球比赛及 9 届 Kaggle 预测竞赛上的全部 7 张实证数据表（Tables 1–7）与 2 幅平局偏差图（Figures 1–2）。
tags:
  - de-vigging
  - oo-epc
  - fl-glm
  - empirical-tables
  - goto-2026
status: stable
domain: football-betting-actuarial
parent: ../01-de-vigging-and-oo-epc.md
sources:
  - id: goto_2026_oo_epc
    resource: "https://arxiv.org/abs/2604.17194"
    title: "Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models"
    author: "Goto, K., Takeishi, N., & Yairi, T."
    year: 2026
    usage_count: 1
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-15T00:00:00Z"
not:
  - when: 需要四大做市流派分工、三大合谋判别算子（掩护出货/共振设防/内幕警报）或 OO-EPC 十步推演法则
    instead: ../01-de-vigging-and-oo-epc.md
generated:
  by: hermes/okf-decomposer-v8
  at: "2026-11-15T14:38:46Z"
verified:
  - by: process:okf-audit
    at: "2026-11-15T14:38:46Z"
    method: lossless-table-and-footnote-check
---

# Goto et al. (2026) OO-EPC 与 FL-GLM 实证数据表全集

> **父概念入口**：[01-de-vigging-and-oo-epc](../01-de-vigging-and-oo-epc.md)。本子卡 100% 无损收录 Goto, Takeishi & Yairi (2026, pp. 8–12) 在 90,014 场足球比赛（2012–2024 赛季，五大机构）及 9 届 Kaggle 篮球预测竞赛（2019–2025）上的全部 7 张实证数据表（Tables 1–7）与 2 幅预期平局柱状图（Figures 1–2）[^goto_2026_oo_epc]。

## 3.1 五大机构去水精度对数损失对比表（Goto Tables 1 & 2）

### Table 1：五种纯赔率去水方法（Odds-Only Methods）在五大机构上的平均自然对数损失（Mean Log-Loss）
*样本：$N = 90,014$ 场足球赛。数值越小代表概率准确度与庄家定价还原度越高；粗体表示通过 $0.05$ 双尾 Bootstrap 显著性检验（Goto et al., 2026, p. 8）。*

| 纯赔率去水方法 (Odds-Only Method) | Bet365 (`281`) | Bet&Win (Bwin `255`) | Interwetten (`19`) | Pinnacle (平博 `177`) | William Hill (威廉希尔 `115`) | 跨流派实证结论 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Multiplicative (比例去水)** | 1.00372 | 1.00417 | 1.00575 | 1.00449 | 1.00425 | 全线最差：忽略 FLB，在高抽水哨兵（Interwetten）上失真最剧烈 |
| **Numerical Shin (数值版 Shin)** | **1.00336** | 1.00356 | 1.00477 | 1.00432 | 1.00360 | 仅在 Bet365 上微弱领先，其余四家均劣于 OO-EPC |
| **Analytical Shin (解析版 Shin)** | 1.00362 | 1.00368 | 1.00479 | 1.00430 | 1.00404 | 解析近似在零售与哨兵机构上全面劣于 OO-EPC |
| **Power Conversion (幂律去水)** | **1.00334** | 1.00350 | 1.00455 | 1.00431 | **1.00349** | 在英系商业机构（Bet365、William Hill）上表现优异 |
| **Proposed OO-EPC (等利置信度)** | 1.00341 | **1.00349** | **1.00449** | **1.00428** | 1.00359 | **在多数机构（3/5：Bwin、Interwetten、Pinnacle）上显著夺冠** |

### Table 2：三种广义线性模型（GLMs）在五大机构上的平均自然对数损失（Mean Log-Loss）
*粗体表示在 $0.05$ 双尾 Bootstrap 检验下显著优于所有对比模型（Goto et al., 2026, p. 8）。*

| 广义线性模型 (Generalised Linear Model) | Bet365 (`281`) | Bet&Win (Bwin `255`) | Interwetten (`19`) | Pinnacle (平博 `177`) | William Hill (威廉希尔 `115`) | 实证裁决 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Multinomial Logistic (多项逻辑回归)** | 1.00573 | 1.00601 | 1.00550 | 1.00557 | 1.00473 | 试图重复捕捉 EMH 赔率已蕴含的交叉关系，参数冗余 |
| **Ordered Logistic (序数逻辑回归)** | 1.00722 | 1.00766 | 1.00684 | 1.00680 | 1.00637 | 强加序数结构破坏三项非线性平衡，全线垫底 |
| **Proposed FL-GLM (单参数冷热校准)** | **1.00375** | **1.00404** | **1.00333** | **1.00306** | **1.00239** | **5/5 全线显著夺冠**：单参数精准校正 FLB |

## 3.2 传统去水假设证伪表（Goto Tables 3 & 4）

### Table 3：各纯赔率方法下“对数损失（Log-Loss）”与“账面总概率（Booksum $s$）”跨赛季相关性检验
*直接证伪 Shin 转换 Propositions 1 & 2 隐含的“低抽水对应低精度（负相关）”假说（Goto et al., 2026, p. 9）。*

| 纯赔率去水方法 (Odds-Only Method) | Log-Loss 与 Booksum 相关系数 $r$ | 显著性 $p$-value | 统计检验结论 |
| :--- | :---: | :---: | :--- |
| **Multiplicative (比例去水)** | $+0.1085$ | $0.4093$ | 微弱正相关且不显著（$p > 0.05$），否定 Shin 假设 |
| **Numerical variant of Shin** | $+0.0744$ | $0.5723$ | 不显著（$p = 0.5723$），无证据支持内幕比例驱动账面抽水 |
| **Analytical variant of Shin** | $+0.0828$ | $0.5294$ | 不显著（$p = 0.5294$），解析版 Shin 前提同样不成立 |
| **Power Conversion (幂律去水)** | $+0.0672$ | $0.6097$ | 不显著（$p = 0.6097$） |
| **Proposed OO-EPC (本文方法)** | $+0.0661$ | $0.6159$ | 相关性最低，对不同抽水厚度免疫性最强 |

### Table 4：五大机构 FL-GLM 拟合幂指数与归一化截距项完整对照表
*同时列出论文 ODL 原文口径（$\beta > 1$、归一化分母均值 $\text{Mean } \sum_{j=1}^k \hat{Y}_{ij} < 1$）与校准稿倒数口径（$\alpha = 1/\beta < 1$、95% CI 及账面均值 $\bar{Y} > 1$），证伪 Multiplicative（$\beta=1$）与 Power（归一化项 $=1$）两大假设（Goto et al., 2026, p. 9）。*

| 博彩机构与流派定位 | 原始 FL-GLM 幂参数 $\beta$ | 原始归一化项均值 $\text{Mean } \sum_{j=1}^k \hat{Y}_{ij}$ | 校准稿幂常数 $\alpha$ | 校准稿 $\alpha$ 的 95% CI | 校准稿均值归一化项 $\bar{Y}$ | 做市流派微观指纹解读 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Pinnacle (尖锐标杆 `177`)** | **1.06** | **0.97** | **0.912** | $[0.906, 0.918]$ | **1.024** | 抽水最薄（2.4%），FLB 最小（$\beta=1.06$），定价最接近真实概率 |
| **Bet365 (商业散户零售 `281`)** | **1.08** | **0.98** | **0.881** | $[0.875, 0.887]$ | **1.052** | 标准商业抽水（5.2%），中等冷门风险溢价 |
| **William Hill (欧陆哨兵 `115`)** | **1.12** | **0.96** | **0.879** | $[0.873, 0.885]$ | **1.058** | 抽水 5.8%，高赔端压价显著（$\beta=1.12$） |
| **Bet&Win (欧陆哨兵 `255`)** | **1.12** | **0.96** | **0.875** | $[0.869, 0.881]$ | **1.068** | 抽水 6.8%，对长尾冷门施加高额安全垫 |
| **Interwetten (欧陆哨兵 `19`)** | **1.15** | **0.95** | **0.864** | $[0.858, 0.870]$ | **1.094** | **抽水最厚（9.4%）且 FLB 最强（$\beta=1.15$）**：一旦独降冷门即高危设防 |

## 3.3 平局低估偏差柱状图视觉规律转写（Goto Figures 1 & 2）

### Figure 1 转写：五种纯赔率去水方法隐含的预期平局场次 vs 实际平局场次（$N = 90,014$ 场）
*视觉规律与精算定理：由于平局通常处于 $3.10 \sim 4.50$ 的中长赔区间，所有对三项施加无差别 FLB 扣减的去水方法（Numerical Shin、Analytical Shin、Power、OO-EPC）都会过度削减平局概率，导致预期平局总数低于真实平局数；而不做 FLB 修正的 Multiplicative 反而与真实平局数吻合。这证明**平局的冷热偏差（FLB）显著弱于主客胜决胜项**（Goto et al., 2026, pp. 8–10）。*

| 博彩机构 (Bookmaker) | Multiplicative 预期平局数 | Numerical Shin 预期平局数 | Analytical Shin 预期平局数 | Power 预期平局数 | OO-EPC 预期平局数 | 真实发生平局数 (Actual Draws) | 双尾泊松检验（$p < 0.05$）显著低估平局的方法 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Bet365** | 23,575.9 | 23,299.6 | 23,226.6 | 23,119.0 | 23,133.6 | **23,649** | Numerical Shin, Analytical Shin, Power, OO-EPC |
| **Bet&Win (Bwin)** | 23,583.6 | 23,242.2 | 23,266.9 | 23,029.8 | 23,054.0 | **23,534** | Analytical Shin, Power, OO-EPC |
| **Interwetten** | 22,812.8 | 22,450.6 | 23,006.8 | 22,221.4 | 22,051.0 | **22,528** | Analytical Shin, Power, OO-EPC |
| **Pinnacle (平博)** | 23,373.6 | 22,871.7 | 23,075.0 | 23,095.3 | 23,120.1 | **23,414** | 仅 Analytical Shin（**平博下 OO-EPC 平局无显著低估**） |
| **William Hill** | 23,583.8 | 22,925.9 | 23,033.7 | 22,985.6 | 22,176.0 | **23,224** | Analytical Shin（及高抽水端单参数过度扣减） |

### Figure 2 转写：三种广义线性模型（GLMs）隐含的预期平局场次 vs 实际平局场次（测试集子样本）
*视觉规律：单参数 FL-GLM 在 4 家商业机构上显著低估平局（唯独在 Pinnacle 上不显著），而拥有类别独立参数的 Multinomial / Ordered Logistic 无显著平局偏差（Goto et al., 2026, p. 10）。*

| 博彩机构 (Bookmaker) | Multinomial Logistic 预期平局 | Ordered Logistic 预期平局 | FL-GLM (Ours) 预期平局 | 测试集真实平局 (Actual Draws) | 双尾泊松检验（$p < 0.05$）结论 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Bet365** | 11,767.0 | 11,797.9 | 11,523.0 | **11,900** | FL-GLM 显著低估（$-377.0$ 场）；逻辑回归无偏差 |
| **Bet&Win (Bwin)** | 11,804.3 | 11,837.7 | 11,389.6 | **11,720** | FL-GLM 显著低估（$-330.4$ 场）；逻辑回归无偏差 |
| **Interwetten** | 11,341.3 | 11,368.0 | 10,947.3 | **11,195** | FL-GLM 显著低估（$-247.7$ 场）；逻辑回归无偏差 |
| **Pinnacle (平博)** | 11,752.5 | 11,784.8 | 11,478.8 | **11,652** | **无显著偏差**（Pinnacle 尖锐盘下无需额外平局补偿） |
| **William Hill** | 11,574.0 | 11,603.4 | 11,398.2 | **11,624** | FL-GLM 显著低估（$-225.8$ 场）；逻辑回归无偏差 |

## 3.4 Kaggle 年度体育预测竞赛真实不确定性检验表（Goto Tables 5–7）

### Table 5, Table 6 & Table 7：2019–2025 Kaggle NCAA 篮球预测竞赛战绩、二项分布显著性与男女篮 Log-Loss 奖牌阈值对比

| 竞赛届次与组别 (Table 5) | 实盘结果与百分位 (Result) | 评估标准 (Table 6 Criteria) | 成功率与二项检验 $p$-value | 2019–2022 独立赛制届次 (Table 7) | 金牌 / 银牌 / 铜牌 Log-Loss 阈值 |
| :--- | :--- | :--- | :---: | :--- | :---: |
| **2019 Mens / Womens** | 无奖牌 / **银牌 (95th)** | **Top 10% 完赛率 (5/9)** | $55.6\%$ ($p = 0.0009^{***}$) | **2019 Mens vs Womens** | 男 $0.43815 / 0.45214 / 0.46116$ vs 女 **$0.34042 / 0.36147 / 0.37425$** |
| **2021 Mens / Womens** | 无奖牌 / **银牌 (90th)** | **总奖牌率 (5/9)** | $55.6\%$ ($p = 0.0038^{**}$) | **2021 Mens vs Womens** | 男 $0.56942 / 0.58990 / 0.60065$ vs 女 **$0.40776 / 0.43979 / 0.45302$** |
| **2022 Mens / Womens** | 无奖牌 / **金牌 (98th)** | **银牌及以上率 (3/9)** | $33.3\%$ ($p = 0.0229^{*}$) | **2022 Mens vs Womens** | 男 $0.58480 / 0.60358 / 0.61141$ vs 女 **$0.41333 / 0.42675 / 0.43643$** |
| **2023 Combined** | 无奖牌 | **金牌率 (1/9)** | $11.1\%$ ($p = 0.1225$) | **含女篮届次总奖牌率 (5/6)** | $83.3\%$ ($p = 0.0005^{***}$) |
| **2024 / 2025 Combined** | **铜牌 (91st) / 铜牌 (90th)** | **含女篮银牌+ / 金牌率** | $50.0\%$ ($p = 0.0080^{**}$) / $16.7\%$ ($p = 0.0867$) | **信噪比结论** | 赛果噪音越小，OO-EPC 优势越显著 |

---

## 学术原典脚注与物理页码锚点

[^goto_2026_oo_epc]: Goto, K., Takeishi, N., & Yairi, T. (2026), *Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models* (`https://arxiv.org/abs/2604.17194`, Tables 1–7, Figures 1–2, pp. 8–12).
