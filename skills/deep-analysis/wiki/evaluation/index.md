# 评估与原典证据

## 评估与校准方法

> 按概率评分与结果偏见、累计校准、漂移／方法比较、样本外防泄漏的问题查对应方法；方法用于审计与验证，不直接作为单场胜负信号，单场不能支持累计校准结论。

* [概率预测评估、结果偏见隔离、严格局部评分规则与 26 篇学术原典总矩阵](scoring-and-bias-firewall.md) - 结合 Aiyer 等（2023）的医疗情景复现与 Wheatcroft（2019）的足球概率评分模拟，说明赛后先审过程再揭赛果的本地流程，并索引 26 篇论文的执行落点与原典证据。
* [CORP 保序回归可靠性图、PAV 相邻违背者合并算法与 MCB-DSC-UNC 精确分解](corp-calibration-decomposition.md) - 二元预测的 CORP 可靠性图、PAV 保序回归、MCB - DSC + UNC 分解与足球复盘的本地应用。
* [条件预测能力检验（CPA）、博弈论置信序列与随时有效序贯 e-进程](regime-drift-cpa-eprocess.md) - Giacomini & White 的有限窗口预测能力检验、Choe & Ramdas 的随时有效预测比较，以及本地样本外复核口径。
* [预测评估陷阱分类学、数据泄漏防线与德甲多赛季滚动样本外验证](rolling-validation-anti-leakage.md) - 结合 Hewamalage 等（2023）的时间序列评估指南和 Wilkens（2026）的德甲 11 赛季研究，说明防泄漏的滚动验证、概率评分与经济回测，并标记候选假设的本地治理口径。
* [共形预测（LAC / Mondrian / ACI）与 Inductive Venn-Abers 多概率校准边界](conformal-prediction-and-venn-abers.md) - 说明在 `supodds-mcp` MCP 中落地的确定性 LAC 集值不确定性分级、Mondrian 平局欠覆盖预警、ACI 在线步长及 Laplace 平滑 Venn-Abers 边界（公开元数据建立，免改 26 篇既核总矩阵）。
* [市场先验贝叶斯更新、随时有效混合 e-进程、指数遗忘 CUSUM 与 12 桶语境分层探索](bayesian-updating-and-eprocess-tracker.md) - 说明在 `supodds-mcp` MCP (v1.4.0) 中落地的市场基准共轭 Beta 后验、12 桶语境 logit 单重收缩分层、多冲突残差探索路由（`bayesian_select_playbooks`：默认 Bayes-UCB 与 SHA-256 确定性种子 CTS）、Grünwald/Choe-Ramdas 混合 e-进程与 Page-CUSUM 战法漂移预警（公开元数据建立，替代旧固定门槛）。

## 原典证据与实证表

> 需要核对某项结论的原句、页码、实验范围或表格时，沿正文脚注或对应作者年份查阅；总矩阵用于寻找执行落点，不把原典中的样本结果直接当作本场预测概率。

* [Goto et al. (2026) OO-EPC 与 FL-GLM 实证数据表全集（Evidence Sub-Concept）](goto-2026-tables.md) - Goto、Takeishi 与 Yairi（2026）对 90,014 场足球比赛和 9 届 Kaggle 篮球竞赛的 Tables 1–7 与 Figures 1–2。
* [Winkelmann (2025, 2026) 高频状态空间与进球预感实证表全集（Evidence Sub-Concept）](winkelmann-2025-2026-tables.md) - 2026 年意乙场内绝对注额状态空间模型使用主客视角镜像后的 235,882 条观测（卡收录 Tables 1–4、Figures 1–3）。2025 年德甲研究检验首球前赔率和相对注额（卡收录 Tables 1–8、Figure 2）。
* [Constantinou (2022) 亚盘与 1X2 实证数据表全集（Evidence Sub-Concept）](constantinou-2022-tables.md) - Constantinou (2022) 13 季英超欧亚对照实证全表（Tables 1–15, A1–A2）与视觉规律图（Figures 1–6）。
* [Hegarty & Whelan (2023) 欧亚走水校正与实证数据表全集（Evidence Sub-Concept）](hegarty-whelan-2023-tables.md) - Hegarty & Whelan (2023) 84,230 场同场欧亚对照、走水欠识别校正与校准图全集（Tables 1–7, Figures 1–7）。
* [Aiyer (2023) & Wheatcroft (2019) 结果偏见与概率评分实证表全集（Evidence Sub-Concept）](aiyer-2023-wheatcroft-2019-tables.md) - Aiyer 等的医疗情景结果偏见复现与扩展（Tables 1–6 为设计与测量等材料，Table 7 比较效应量），以及 Wheatcroft 的足球概率评分模拟（Tables 1–3、Figures 1–7）。
* [26 篇学术原典执行落点与英文原句总矩阵](nineteen-papers-execution-matrix.md) - 汇总 26 篇论文的逐字原句与 PDF 物理页码，并索引 Aiyer 医疗情景复现、Wheatcroft 足球概率评分模拟及各论文在推演和复盘中的项目用法。
* [Levitt（NBER w9422）与 Andrikogiannopoulou 等（2011）原典实证表](levitt-2004-andrikogiannopoulou-2011-tables.md) - 按指定 PDF 核对 NFL 让分选赛竞赛与在线足球胜平负市场的样本、结果和适用边界。
* [Kaunitz (2017) 与 Mandadapu (2024) 的共识错价与机器学习实证表](kaunitz-2017-mandadapu-2024-tables.md) - Kaunitz 等的跨机构共识错价实验与限额案例，以及 Mandadapu 的英超三分类与赔率换算。平局召回随设置变化，随机森林近 10 轮设置报 0.00，一季或两季下 RF、XGB、SVM、KNN 均有非零召回。
* [Feng (2017) 与 Egidi (2018) 动态进球过程与 Skellam 实证表全集（Evidence Sub-Concept）](feng-2017-egidi-2018-tables.md) - Feng 的英超 Skellam 赔率校准与单场动态示例，以及 Egidi 用历史赛果和赔率预测四联赛的实证表与图（两篇各含 Tables 1–3、Figures 1–7）。
* [Macrì-Demartino 等 (2025) 贝叶斯加权动态模型实证表](macri-2025-tables.md) - 德甲、英超和西甲的三种动态方法与六种进球模型的预测评分、MCMC 诊断和原图（Tables 1–7、Figures 1–7）。
* [Dimitriadis et al. (2021) CORP 保序回归可靠性图实证表全集（Evidence Sub-Concept）](dimitriadis-2021-tables.md) - Dimitriadis、Gneiting 与 Jordan（2021）的二元评分规则与尼亚美降水预报评分分解（Tables 1–2），以及 CORP 可靠性、区分度与模拟结果（Figures 1–6）。
* [Giacomini & White (2006) 与 Choe & Ramdas (2023) 序贯预测比较实证表全集（Evidence Sub-Concept）](giacomini-2006-choe-2023-tables.md) - Giacomini & White (2006) 条件预测能力检验实证与 Monte Carlo 表（Tables I–V）及 Choe & Ramdas (2023) 博弈论序贯预测比较原始表格与图示摘要（Tables 1–6, Figures 1–14）。
* [Hewamalage (2023) & Wilkens (2026) 评估陷阱与德甲滚动验证实证表全集（Evidence Sub-Concept）](hewamalage-2023-wilkens-2026-tables.md) - Hewamalage 等的时序预测评估示例与误差指标清单，以及 Wilkens 的德甲 xG 概率模型、滚动校准和样本外回测。
* [Kaplun & Butusov (2025) 与 Zou 等 (2020) 多市场联合去水与滚球动态强度实证表全集（Evidence Sub-Concept）](kaplun-2025-zou-2020-tables.md) - Karimov 等（2025）359,035 场多市场联合去水（Tables 1–2、Figures 1–5）与 Zou 等（2020）8 季英超及 950 场 SBOBet 滚球模型（Tables 1–2、Figures 1–6）。
* [Dmochowski (2026)、Clegg 等 (2026)、Liang (2026)、Grady 等 (2026) 与 Ren & Susnjak (2022) 实证表全集（Evidence Sub-Concept）](dmochowski-clegg-liang-grady-ren-tables.md) - 汇总三通道毛利恒等式与辛普森悖论、1X2+O/U 联合初始化与校准-ROI 背离、可审计 LLM 负结论、KellyBench 长周期失败谱系及跨机构凯利指数分层实证边界。
* [Lu & Lyu (2020) 时序交易黑马检测与 Stömmer (2023) 市场低效多源融合实证表（Evidence Sub-Concept）](lu-2020-stommer-2023-tables.md) - 汇总 4,669 场时序盘口黑马识别（Odds 加权目标、临盘持续侵蚀 vs 热门稳定指纹）及多源共识胜率提升与单源/叙事过度自信警示。
