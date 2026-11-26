---
type: Concept
title: Hewamalage (2023) & Wilkens (2026) 评估陷阱与德甲滚动验证实证表全集（Evidence Sub-Concept）
description: Hewamalage 等的时序预测评估示例与误差指标清单，以及 Wilkens 的德甲 xG 概率模型、滚动校准和样本外回测。
tags:
  - forecast-evaluation-pitfalls
  - data-leakage-prevention
  - rolling-origin-validation
  - statistical-economic-decoupling
  - wilkens-bundesliga
  - hypothesis-graduation
status: stable
generated: {by: "codex/gpt-6.1-sol", at: "2026-11-22T09:26:40Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: hewamalage_2023_pitfalls
    resource: https://doi.org/10.1007/s10618-022-00894-5
    title: "Forecast evaluation for data scientists: common pitfalls and best practices"
    x-authors: "Hansika Hewamalage, Klaus Ackermann & Christoph Bergmeir"
    year: 2023
    usage_count: 268
  - id: wilkens_2026_rolling
    resource: https://doi.org/10.1177/22150218261416681
    title: "Can simple models predict football — and beat the odds? Lessons from the German Bundesliga"
    x-authors: "Sascha Wilkens"
    year: 2026
  - id: wheatcroft_2019_scoring
    resource: https://arxiv.org/abs/1908.08980v1
    title: "Evaluating probabilistic forecasts of football matches: The case against the Ranked Probability Score"
    x-authors: "Edward Wheatcroft"
    year: 2019
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 用随机 k 折评估非平稳盘赔时序，或用测试期参与缩放与阈值拟合
    why: 训练、预处理或选阈值可能用到预测起点之后才可获得的信息。
    instead: "【本地策略】按开球时间做滚动起点验证，候选假设由提出后开球的新样本检验，见 [评分与结果偏见](scoring-and-bias-firewall.md)。"
  - term: 因单场冷门堆叠高维特征或添加零碎补丁
    why: 增加参数后仍需用独立的后续样本检验解释与增益。
    instead: "【本地策略】先减法、再微调、最后加法。以 [平博 OO-EPC 去水概率](../features/de-vigging-oo-epc.md) 为基座，仅叠加可跨盘口解释的算子。"
  - term: 用命中率直接判断投注收益
    why: 命中率没有计入赔率和每次下注的盈亏。
    instead: "【本地策略】分别核查 IGN/Brier、[CORP 校准误差](corp-calibration-decomposition.md)与样本外表现，转正和复核由维护工位执行。"
---

# Hewamalage (2023) & Wilkens (2026) 实证数据表全集

> **上位主概念卡** [rolling-validation-anti-leakage](rolling-validation-anti-leakage.md)

> **【本地策略】** 赛后复盘做简约性审计，按时间截断排查泄漏，避免事后挑样本。本项目本地规则规定同类偏差至少 3 次复现后立项，随后使用市场先验 Beta 后验与随时有效 e-进程（[bayesian-updating-and-eprocess-tracker](bayesian-updating-and-eprocess-tracker.md)）配合 21 天 `stale_after` 到期复核判断；状态转移与记录由维护工位按 `01-论文与庄家复盘.md` 步骤 4.6 执行，本卡不触发自动晋升、续期或删除。1X2 概率评分沿用 [IGN/Brier 与结果偏见防火墙](scoring-and-bias-firewall.md)，RPS 作外部对照。Wheatcroft 预印本 PDF pp. 6–7 定义及区分这三种评分。[^wheatcroft_2019_scoring]

## 三、实证数据表与图表视觉规律转写（Tables & Figures）

以下页码均为 PDF 物理页。Hewamalage 的期刊印刷页从 788 开始。[^hewamalage_2023_pitfalls]

### 3.1 Hewamalage、Ackermann 与 Bergmeir（2023）预测评估陷阱（Tables 1–9）

#### Table 1 · 模拟随机游走的滚动起点 RMSE，PDF p. 9

| 随机森林 | 支持向量机 | 神经网络 | 朴素预测 |
| ---: | ---: | ---: | ---: |
| 1.01 | 1.00 | 0.98 | 0.96 |

#### Tables 2–3 · FiLM 复跑与汇率 Autoformer 对照，PDF p. 11

表 2 的 FiLM 预测步长为 720。表 3 比较汇率数据集上的朴素预测、Autoformer 复跑与 Autoformer 原论文。[^hewamalage_2023_pitfalls]

| FiLM 试次 | MSE | MAE |
| ---: | ---: | ---: |
| 1 | 1.100 | 0.798 |
| 2 | 1.302 | 0.869 |
| 3 | 1.491 | 0.940 |
| 4 | 1.218 | 0.841 |
| 5 | 1.261 | 0.855 |

| 预测步长 | 朴素 MAE / MSE | Autoformer 复跑 MAE / MSE | Autoformer 原论文 MAE / MSE |
| ---: | ---: | ---: | ---: |
| 96 | 0.192 / 0.078 | 0.279 / 0.149 | 0.323 / 0.197 |
| 192 | 0.282 / 0.158 | 0.399 / 0.299 | 0.369 / 0.300 |
| 336 | 0.388 / 0.287 | 0.504 / 0.460 | 0.524 / 0.509 |
| 720 | 0.694 / 0.817 | 0.963 / 1.552 | 0.941 / 1.447 |

#### Table 4 · 单变量预测基准比较，PDF p. 13

| 模型 | ETTh1（720）MSE / MAE | ECL（960）MSE / MAE |
| --- | ---: | ---: |
| Informer | 0.269 / 0.435 | 0.582 / 0.608 |
| Informer（标准自注意力） | 0.257 / 0.421 | 0.594 / 0.638 |
| LongTrans | 0.273 / 0.463 | 0.624 / 0.645 |
| Reformer | 2.112 / 1.436 | 7.019 / 5.105 |
| LSTMa | 0.683 / 0.768 | 1.545 / 1.006 |
| DeepAR | 0.658 / 0.707 | 0.657 / 0.683 |
| ARIMA | 0.659 / 0.766 | 1.370 / 0.982 |
| Prophet | 2.735 / 3.253 | 6.901 / 4.264 |
| DHR-ARIMA | 0.140 / 0.297 | 0.433 / 0.499 |

#### Tables 5–7 · 预测起点与泄漏实验，PDF pp. 16、17、19

| 原表 | 设置 | RMSE（按模型列示） |
| --- | --- | --- |
| Table 5 | 图 6a 的序列 | 朴素（滚动起点）31.23，朴素（固定起点）37.10，ETS 29.93 |
| Table 6 | 固定起点的单位根序列 | 随机森林 3.18，支持向量机 17.88，神经网络 35.22，ARIMA 6.44，朴素 3.04 |
| Table 7 | 单位根序列上的数据泄漏实验 | 朴素 3.46，有泄漏模型 3.12，无泄漏模型 5.65 |

表 7 对朴素基准的检验 p 值为 0.067（有泄漏）和 1.85 × 10⁻⁶（无泄漏）。有泄漏的版本在整条序列上做经验模态分解，表面上优于朴素基准。只用起点时可见信息重新分解后，误差高于朴素基准。正文还讨论平滑、归一化与跨序列时间错位的泄漏风险（pp. 17–19）。随机交叉验证是否适用取决于平稳性、误差序列相关等条件。图 9–11 比较窗口与划分方法（pp. 20–25）。[^hewamalage_2023_pitfalls]

#### Tables 8–9 · 点预测误差定义与选用清单，PDF pp. 29–33、35–36

| 原表 | 内容 |
| --- | --- |
| Table 8（期刊 pp. 816–820） | 按不缩放、百分比、相对误差、相对度量、缩放误差、秩与计数、变换、变化率及其他类别列定义。举例包括 RMSE、MAPE/sMAPE、MRAE、RelMAE、MASE、RMSSE 与 RMSLE。 |
| Table 9（期刊 pp. 822–823） | 按平稳性、季节性、趋势、单位根、异方差、伴随尺度变化的结构断点、间歇性与离群点核查适用性，并列不同跨序列尺度处理和指标缩放口径。 |

正文提醒逐点用真实值缩放会遇到零分母，用基准误差缩放也会在基准无误差时遇到问题。图 12（p. 37）提供误差指标选择流程。第 4.3 节讨论显著性检验，Friedman 秩检验若拒绝所有方法无显著差异的原假设，再做事后比较，Nemenyi 和其他方法按比较目标选用。图 13–14（pp. 38–39）给出临界差图和检验选择流程。[^hewamalage_2023_pitfalls]

### 3.2 Wilkens（2026）德甲 11 赛季滚动样本外验证（Tables 1–5）

2014/15–2024/25 共 11 个赛季、3,366 场。模型用按主客场角色分别计算的近期 xG 均值，基础设定取过去三次同主客场角色的比赛，再用 Skellam 分布生成胜平负概率。保序回归分别校准三个类别，用此前两季拟合并滚动到下一季，校准后的概率再归一化。样本外评价覆盖 2016/17–2024/25（pp. 4–10）。[^wilkens_2026_rolling]

#### Table 1 · 进球、xG、赛果及赔率，PDF p. 4

| 统计量 | 主队进球 | 客队进球 | 主队 xG | 客队 xG |
| --- | ---: | ---: | ---: | ---: |
| 均值 | 1.69 | 1.34 | 1.66 | 1.32 |
| 中位数 | 1 | 1 | 1.50 | 1.16 |
| 标准差 | 1.39 | 1.23 | 0.97 | 0.84 |
| 最小值 | 0 | 0 | 0.00 | 0.00 |
| 最大值 | 8 | 7 | 6.88 | 6.50 |

| 统计量 | 主胜 | 平局 | 客胜 |
| --- | ---: | ---: | ---: |
| 赛果频率 | 44.5% | 24.9% | 30.5% |
| 赔率均值 | 2.79 | 4.25 | 4.46 |
| 最低赔率 | 1.03 | 2.99 | 1.10 |
| 最高赔率 | 21.17 | 19.50 | 46.75 |
| 市场隐含概率均值 | 44.4% | 24.0% | 31.7% |
| 市场隐含概率最小值 | 4.5% | 4.9% | 2.1% |
| 市场隐含概率最大值 | 93.0% | 31.9% | 86.8% |

#### Table 2 · 模型与市场的概率评分，PDF p. 10

| 赛果口径 | Log-loss 模型 | Log-loss 市场 | Brier 模型 | Brier 市场 |
| --- | ---: | ---: | ---: | ---: |
| 主胜 | 0.6635 | 0.6223 | 0.2348 | 0.2166 |
| 平局 | 0.5624 | 0.5581 | 0.1876 | 0.1861 |
| 客胜 | 0.5945 | 0.5482 | 0.2030 | 0.1842 |
| 三分类 | 1.2497 | 1.4075 | 0.6254 | 0.5869 |

前三行分别将某赛果与其余赛果作二分类。末行以完整三分类向量评分。市场的三个二分类分数及三分类 Brier 均较低，模型的三分类 Log-loss 较低。[^wilkens_2026_rolling]

#### Table 3 · 按样本内优化目标和赛果列示样本外回测，PDF p. 12

研究在此前两季内按赛果分别网格搜索，再将参数用于下一季（p. 11）。下表保留原表各行。Max DD 表示最大回撤。[^wilkens_2026_rolling]

| 面板 | 类别 | 注数 | 命中 | 命中率 | 盈亏 | ROI | Sharpe | Max DD |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A · 盈亏 | 主胜 | 321 | 116 | 36.1% | 54.25 | 16.9% | 0.10 | 21.97 |
| A · 盈亏 | 平局 | 139 | 29 | 20.9% | 17.33 | 12.5% | 0.05 | 20.41 |
| A · 盈亏 | 客胜 | 107 | 21 | 19.6% | −17.73 | −16.6% | −0.09 | 36.63 |
| A · 盈亏 | 合计 | 567 | 166 | 29.3% | 53.85 | 9.5% | 0.05 | 41.09 |
| B · ROI | 主胜 | 38 | 10 | 26.3% | 3.78 | 9.9% | 0.05 | 7.00 |
| B · ROI | 平局 | 28 | 8 | 28.6% | 13.79 | 49.3% | 0.20 | 8.00 |
| B · ROI | 客胜 | 58 | 11 | 19.0% | −10.40 | −17.9% | −0.10 | 23.79 |
| B · ROI | 合计 | 124 | 29 | 23.4% | 7.17 | 5.8% | 0.03 | 16.68 |
| C · Sharpe | 主胜 | 12 | 2 | 16.7% | −7.20 | −60.0% | −0.63 | 7.26 |
| C · Sharpe | 平局 | 20 | 6 | 30.0% | 11.67 | 58.3% | 0.23 | 7.00 |
| C · Sharpe | 客胜 | 32 | 9 | 28.1% | 3.76 | 11.8% | 0.06 | 9.62 |
| C · Sharpe | 合计 | 64 | 17 | 26.6% | 8.23 | 12.9% | 0.06 | 10.41 |
| D · 基准 | 历史频率 | 1,734 | 596 | 34.4% | −144.56 | −8.3% | −0.05 | 178.86 |
| D · 基准 | 市场热门 | 2,754 | 1,447 | 52.5% | −159.65 | −5.8% | −0.06 | 189.48 |

#### Tables 4–5 · 执行赔率与注额方法对照，PDF p. 15

两表面板 I 与表 3 面板 A 同值，均使用平均赔率、固定注额。表 4 面板 II 只将执行赔率替换为数据中记录的最佳收盘赔率，下注选择沿用原信号。表 5 面板 II 保留同一批选择，只改为半凯利（f = 0.50）。两表均沿用按盈亏优化的选择。[^wilkens_2026_rolling]

| 原表面板 | 类别 | 注数 | 命中 | 命中率 | 盈亏 | ROI | Sharpe | Max DD |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Table 4 · II | 主胜 | 321 | 116 | 36.1% | 72.31 | 22.5% | 0.12 | 21.34 |
| Table 4 · II | 平局 | 139 | 29 | 20.9% | 24.69 | 17.8% | 0.07 | 19.24 |
| Table 4 · II | 客胜 | 107 | 21 | 19.6% | −12.78 | −11.9% | −0.06 | 33.75 |
| Table 4 · II | 合计 | 567 | 166 | 29.3% | 84.22 | 14.9% | 0.07 | 39.17 |
| Table 5 · II | 主胜 | 321 | 116 | 36.1% | 8.56 | 2.7% | 0.11 | 2.36 |
| Table 5 · II | 平局 | 139 | 29 | 20.9% | 1.65 | 1.2% | 0.09 | 1.16 |
| Table 5 · II | 客胜 | 107 | 21 | 19.6% | −2.63 | −2.5% | −0.13 | 4.59 |
| Table 5 · II | 合计 | 567 | 166 | 29.3% | 7.57 | 1.3% | 0.06 | 3.23 |

市场热门基准命中率为 52.5%，ROI 为 −5.8%。按盈亏优化的回测中，收益主要来自主胜，客胜合计亏损。赛季差异见图 7（p. 13），xG 回看长度敏感性见 pp. 14–15 正文。论文把回测收益视为上界，指出流动性、交易摩擦与账户限额会影响实际兑现（p. 12）。[^wilkens_2026_rolling]

## 六、学术原典脚注与物理页码原句锚点

[^hewamalage_2023_pitfalls]: Hansika Hewamalage、Klaus Ackermann 与 Christoph Bergmeir（2023），*Forecast evaluation for data scientists: common pitfalls and best practices*，Data Mining and Knowledge Discovery 37，788–832，DOI 10.1007/s10618-022-00894-5。PDF pp. 9、11、13、16、17、19 为表 1–7，pp. 29–33 为表 8，pp. 35–36 为表 9，pp. 37–39 为测试与选择配图。
[^wilkens_2026_rolling]: Sascha Wilkens（2026），*Can simple models predict football — and beat the odds? Lessons from the German Bundesliga*，Journal of Sports Analytics，DOI 10.1177/22150218261416681。PDF p. 4 表 1，pp. 5–8 模型与校准，p. 10 表 2，pp. 11–12 滚动网格搜索与表 3，p. 15 表 4–5。
[^wheatcroft_2019_scoring]: Edward Wheatcroft（2019），*Evaluating probabilistic forecasts of football matches: The case against the Ranked Probability Score*，arXiv:1908.08980v1。PDF pp. 6–7 为三种评分的定义、恰当性和局部性。
