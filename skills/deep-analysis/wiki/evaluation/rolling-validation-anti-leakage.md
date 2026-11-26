---
type: Concept
title: 预测评估陷阱分类学、数据泄漏防线与德甲多赛季滚动样本外验证
description: 结合 Hewamalage 等（2023）的时间序列评估指南和 Wilkens（2026）的德甲 11 赛季研究，说明防泄漏的滚动验证、概率评分与经济回测，并标记候选假设的本地治理口径。
tags:
  - forecast-evaluation-pitfalls
  - data-leakage-prevention
  - rolling-origin-validation
  - statistical-economic-decoupling
  - wilkens-bundesliga
  - hypothesis-graduation
status: stable
generated: {by: "antigravity/ce-work", at: "2026-11-26T06:15:00Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: hewamalage_2023_pitfalls
    resource: https://doi.org/10.1007/s10618-022-00894-5
    title: "Hewamalage, Ackermann & Bergmeir (2023) — Forecast evaluation for data scientists: common pitfalls and best practices (Data Mining and Knowledge Discovery 37, pp. 788–832, PDF pp. 1–45)"
    x-authors: "Hansika Hewamalage, Klaus Ackermann & Christoph Bergmeir"
    year: 2023
    usage_count: 268
  - id: wilkens_2026_rolling
    resource: https://doi.org/10.1177/22150218261416681
    title: "Wilkens (2026) — Can simple models predict football — and beat the odds? Lessons from the German Bundesliga (Journal of Sports Analytics, PDF pp. 1–18)"
    x-authors: "Sascha Wilkens"
    year: 2026
  - id: wheatcroft_2019_scoring
    resource: https://arxiv.org/abs/1908.08980v1
    title: "Wheatcroft (2019) — Evaluating probabilistic forecasts of football matches: The case against the Ranked Probability Score (arXiv:1908.08980v1, PDF pp. 1–29)"
    x-authors: "Edward Wheatcroft"
    year: 2019
  - id: grady_2026_kellybench
    resource: https://arxiv.org/abs/2604.27865v1
    title: "Grady et al. (2026) — KellyBench: A Benchmark for Long-Horizon Sequential Decision Making (arXiv:2604.27865v1, pp. 1–35, Tables 2, 4, 6–7, Figs. 5, 8)"
    x-authors: "Thomas Grady, Kip Parker, Iliyan Zarov, Henry Course, Chengxi Taylor & Ross Taylor"
    year: 2026
  - id: liang_2026_auditable_llm
    resource: https://arxiv.org/abs/2608.05030v1
    title: "Liang (2026) — From Score Matrices to Football-Aware Match-State Simulation: An Auditable LLM Harness for Exact-Score Reranking (arXiv:2608.05030v1, pp. 1–9, Tables 1–5)"
    x-authors: "Shaopeng Liang"
    year: 2026
  - id: clegg_2026_market_init
    resource: https://arxiv.org/abs/2605.16066v2
    title: "Clegg, Song & Cartlidge (2026) — A market-initialised accelerated failure time model for in-play football forecasting (arXiv:2605.16066v2, pp. 1–27, Tables 1–5, Figs. 1–3)"
    x-authors: "Lawrence Clegg, Zixing Song & John Cartlidge"
    year: 2026
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 在非平稳或有时间顺序要求的盘赔预测任务中，以随机 k 折替代时序验证，或用全序列预处理结果预测过去
    why: 随机切分可能让未来观测进入训练集，也可能把预测任务变成缺失值插补；全序列平滑、分解、归一化亦可能泄漏测试期信息。Hewamalage 等同时指出，满足纯 AR、平稳及误差不相关等条件的特定问题可使用随机 CV，故此处不是对所有时间序列的普遍禁令（PDF pp. 17–19、21–24，§3.5、§4.1.3–4.1.4）。
    instead: "【本地策略】对本项目候选战法和具有漂移风险的盘赔序列，默认采用时间顺序滚动起点验证；待验证假设只用提出后开球的全新样本外比赛检验（参见\
  \ [scoring-and-bias-firewall](scoring-and-bias-firewall.md)）。"
  - term: 迷信高维复杂黑箱特征工程或因单场冷门叠加碎片化死尺子补丁（Over-Parameterization）
    why: Wilkens（2026，PDF pp. 5–8）采用近期 xG、Skellam 与保序校准，并以市场赔率作对照。新增特征需用独立样本检验其增益。
    instead: "【本地策略】坚守奥卡姆剃刀与“先减法、再微调、最后加法”演化纪律：以平博 OO-EPC 去水概率（[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)）为唯一基座，仅叠加跨盘口可解释博弈算子。"
  - term: 把统计准确率（Accuracy）微弱领先直接等同于博彩正期望收益（ROI > 0）
    why: Wilkens（2026，PDF pp. 10、12、15，表 2–5）分别报告概率评分和经济回测。赔率和执行方式会改变模拟回报。
    instead: "【本地策略】复核候选战法时并列报告 IGN、Brier、CORP MCB、市场基准贝叶斯后验及随时有效 e-进程，并结合三端对质，不单独凭固定手数或表面胜率自动晋升/否决。参见 [corp-calibration-decomposition](corp-calibration-decomposition.md) 与 [bayesian-updating-and-eprocess-tracker](bayesian-updating-and-eprocess-tracker.md)。"
  - term: 把大模型推理过程“可审计”或批量喂入学术文献，直接等同于概率已校准或可稳定跑赢收盘赔率
    why: Liang (2026, p. 5) 证明显式推理变量创造可审计性却不创造校准（150/150 全选先破门漏杀全部 8 场 0-0）；Grady 等 (2026, pp. 14–17, Fig. 5) 证明向 Agent 倾倒 30+ 篇论文使专业度停留在 29.5% 且资金下跌，且 5 家前沿模型在 2023/24 英超 5 种子平均全亏。
    instead: "【本地策略】以清晰结构化量规与去水基准约束 Agent 行为（使量规评分由 29.5% 升至 55.0%），严禁脱离原生 1X2 概率底座孤立采信叙事剧本。"
---

# 预测评估陷阱分类学、数据泄漏防线与德甲多赛季滚动样本外验证


---

本卡用于设计按时间推进的验证，区分概率评分、经济回测与候选假设治理。候选假设的样本、支持率和观察期限是【本地策略】，由维护工位负责复核与记录。

## 一、核心理念与做市商精算机理

### 1.1 预测评估中的泄漏与时间切分（Hewamalage 等，2023）

- **预测时点与可得性**。每次预测只使用当时可获得的数据，并将训练窗口、预测起点和预测步长对齐。论文区分固定起点与滚动起点，讨论扩展窗和固定长度滚动窗（PDF pp. 4–6、19–25）。[^hewamalage_2023_pitfalls]
- **预处理隔离**。全序列平滑、分解或归一化可能泄漏未来信息。在论文的随机游走模拟中，表 7 的朴素基准 RMSE 为 3.46，有泄漏模型为 3.12，无泄漏模型为 5.65（PDF pp. 17–19）。[^hewamalage_2023_pitfalls]
- **【本地策略】样本规则先冻结**。筛选条件、窗口与评分口径须先于验证样本确定。用于提出假设或调整阈值的场次不能再计作该版本的独立前瞻验证。

### 1.2 德甲 11 赛季滚动样本外验证（Wilkens，2026）

研究覆盖德甲 2014/15–2024/25 共 11 个赛季。以过去同主客场情境的近期 xG 估计进球强度，经 Skellam 分布得到胜平负概率，再用过去两个赛季逐类别做保序校准。首个样本外赛季为 2016/17，最后为 2024/25（PDF pp. 1、4–7、10、16）。[^wilkens_2026_rolling]

表 2 中，市场各单项二分类评分优于该模型。三分类结果随评分而变：模型和市场的 log-loss 分别为 1.2497 和 1.4075，Brier 分为 0.6254 和 0.5869（PDF p. 10）。[^wilkens_2026_rolling]

按样本内总盈亏优化的平注回测中，同一组样本外选择使用平均收盘赔率和可得最佳赔率时，合计 ROI 分别为 9.5% 与 14.9%。表 5 单独比较注额方法。回报依赖可执行价格，论文也指出限额、佣金和滑点会压低实际收益（PDF pp. 11–12、15）。[^wilkens_2026_rolling]

### 1.3 前沿 LLM Agent 长周期实盘失败谱系与特征退化（Grady 等，2026）

- **全员亏损基准与专家对照（Tables 2, 6–7, pp. 1, 10–20）**：`KellyBench` 在 2023/24 英超全季赔率+伤停/阵容序贯环境中评测 5 大前沿模型各 5 粒种子，平均回报全部为负（`GPT-5.4 -7.9%`、`Claude Opus 4.6 -11.2%`、`GLM-5 -51.6%`、`Gemini 3.1 Pro -66.0%`、`Kimi K2.5 -89.6%`；25 粒种子仅 3 盈 6 爆仓）；人类量化专家凭借极度克制（仅 39 注）与强特征收缩（~260 个特征仅保留 `<10` 个）取得 `+5.1%` ROI 与 `73.1%` 量规评分，远超最强模型 `26.5%`。[^grady_2026_kellybench]
- **四大结构性失效与三类权重泄漏（Table 4, Figs. 5 & 8, pp. 9–18, 31）**：① 平局/长赔误校准（`22/25` 种子）；② 非平稳**升班马/新升级球队**盲区（`22/25` 种子，硬编码跳过特例无法泛化，须回归庄家赔率基准）；③ 知识-行动割裂（`9/25` 未用凯利、`7/25` 写出未调用）；④ **文献倾倒失效 vs 结构化量规有效**（喂 30+ 论文仅 `29.5%` 且资金下滑，明确结构化量规升至 `55.0%`、ROI `-11.2% → -0.7%`）；⑤ **特征贪婪选择退化**（Fig. 8：验证集贪婪选出的每个增量特征均令 22/23 样本外 LogLoss 从 `0.9655` 恶化至 `>0.970`）。另划定**三类参数记忆泄漏**（p. 9）：赛果记忆、整季汇总统计记忆与联网检索泄漏。[^grady_2026_kellybench]

### 1.4 混合可审计 LLM 推理边界与四项负结论（Liang，2026）

Liang 在 2025–26 英超前 150 场测试 `Dixon-Coles 底座 + 可审计 LLM 仿真`（V1–V4）：① **众数比分 $\neq$ 1X2 最优决策**：V1 原生 1X2 准确 `53.33%`（LogLoss `0.9878`），由波胆众数反推仅 `32.0%`，即便 V4 聚合 1X2（`50.0%`）仍低于 V1 原生基线；② **可审计 $\neq$ 已校准与进球升级偏误**：V4 中 150/150 场全选 `first_goal_more_likely` 漏杀全部 8 场 `0-0`，且 `72/100` 场标 `opens_game` 表现更差；③ **尾部覆盖 $\neq$ 命中增益**（覆盖 `77.3%→84.7%` +11 场中 0/11 入 Top-3）；④ **封闭权重 LLM 时间隔离不除参数记忆**（pp. 4–6），真实验真必用事前冻结前瞻测试（详表见 [dmochowski-clegg-liang-grady-ren-tables](dmochowski-clegg-liang-grady-ren-tables.md)）。[^liang_2026_auditable_llm]

---

## 二、数学模型、定理与核心公式推导

### 2.1 预测误差与多模型比较（Hewamalage 等，2023）

点预测指标应与预测目标一致。平方误差对应条件均值，绝对误差对应条件中位数。对真实值可能为零的序列，须特别检查 MAPE 的零分母。原文式（5）–（13）给出基础误差，表 8 列指标，表 9 按序列特征给出选择清单（PDF pp. 26–36）。[^hewamalage_2023_pitfalls]

以原文表 8 的非季节缩放口径为例，令 $E$ 为样本外评估集、$y_1,\ldots,y_n$ 为训练观测，则：

$$\mathrm{MASE}=\frac{\operatorname{mean}_{t\in E}|y_t-\hat y_t|}{\frac1{n-1}\sum_{j=2}^{n}|y_j-y_{j-1}|},\qquad \mathrm{RMSSE}=\sqrt{\frac{\operatorname{mean}_{t\in E}(y_t-\hat y_t)^2}{\frac1{n-1}\sum_{j=2}^{n}(y_j-y_{j-1})^2}}.$$

分母只能使用训练窗，且须核对其是否为零。对多个方法，论文讨论 Friedman 秩检验及拒绝整体原假设后的 Nemenyi 等事后比较，并用临界差异图展示结果。重叠滚动窗不能直接当成独立重复（PDF pp. 37–39）。[^hewamalage_2023_pitfalls]

### 2.2 德甲 xG、Skellam 与滚动回测（Wilkens，2026）

1. **胜平负概率（原式 1–3，PDF pp. 5–7）**。Wilkens 的论文基准模型对同主客场情境最近三场的 xG 取均值，作为独立泊松进球强度 $\lambda_H,\lambda_A$。净胜球 $D=G_H-G_A\sim\mathrm{Skellam}(\lambda_H,\lambda_A)$，按 $D>0,D=0,D<0$ 取三项概率。这是论文方法的忠实记录；**本系统自 2026-10-29 起暂停使用独立泊松推演**，不得将此处的文献描述解读成本地运行建议。进球过程专题见 [goal-processes-skellam](../features/goal-processes-skellam.md)。[^wilkens_2026_rolling]
2. **保序校准与市场基准（PDF pp. 7–10）**。在前两个赛季分别拟合主胜、平局、客胜的单调映射，映射值截断至 $[0.05,0.95]$ 后再归一化。市场概率由十进制赔率 $o_i$ 的倒数同比例归一化，即 $p_i^{\rm mkt}=o_i^{-1}/\sum_j o_j^{-1}$。两套概率都报告样本外 log-loss 与 Brier。[^wilkens_2026_rolling]
3. **经济回测（原式 4–8，PDF pp. 9、11–12、15）**。单位注额的净期望是 $\mathrm{EV}_i=p_i^{\rm model}o_i-1$，相对市场的概率差是 $\Delta p_i=p_i^{\rm model}-p_i^{\rm mkt}$。按赛果在前两赛季搜索条件，以总盈亏、ROI 或 Sharpe 比率分别选参数。参数只应用于下一个赛季，随后向前滚动一年。论文另比较分数凯利与平注的回测结果。[^wilkens_2026_rolling]

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> Hewamalage 等的表 1–9 与 Wilkens 的表 1–5 按 PDF 页码索引至同源证据子卡。
> - **原表、正文概括与物理页码**：[hewamalage-2023-wilkens-2026-tables](hewamalage-2023-wilkens-2026-tables.md)

---

## 四、定价应用与事后审计

### 4.1 【本地策略】市场基准与样本外审计

冻结同期市场去水概率和模型判断，再在同一批样本比较。市场去水口径见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md)。新增解释因素须先记录触发与反证条件，再按时间验证是否有增益。分别记录概率评分（IGN 与 Brier）和经济回测，随回测说明赔率可得性与执行条件。[^wheatcroft_2019_scoring]

### 4.2 候选假设的前瞻验证与时效边界

**【本地策略】** 下列为[候选假设池](../index.md)的项目口径。学术研究提供防泄漏与滚动验证方法。

1. **立项复核条件（$\ge 3$ 次同类 Gap 复现；【本地策略】）**：
   - 单场黑单或单次 `[Gap-2 / Gap-3]` 出现时，**严禁立即修改任何战法卡或立项新假设**；
    - 完全相同的博弈偏差机制在跨场次复盘中独立复现 $\ge 3$ 次，可作为提出通用、可证伪假说的本地复核条件；该数值用于抑制单场应激，不单独决定比赛落槌或自动批准规则。
2. **样本外滚动验证与候选规则复核（零前视泄漏贝叶斯/e-进程追踪；【本地策略】）**：
   - **零前视泄漏铁律（Anti-Look-Ahead）**：计入待验证表的每一场验证样本，其开球时间必须**严格晚于该假设写入待验证表的时间戳**（$t_{\text{kickoff}} > t_{\text{hypothesis\_created}}$）；严禁拿提出假设当天的已完场比赛充数！
    - **候选复核与漂移监控口径**：观察提出假设之后、满足 `cutoff_time < kickoff_at` 的赛前全新触发场次，报告市场基准贝叶斯后验（$P(\theta > p_{\text{mkt}})$）、随时有效混合 e-进程（`e_pos` / `e_neg` / `cusum_drift_e`，详归 [bayesian-updating-and-eprocess-tracker](bayesian-updating-and-eprocess-tracker.md)）及 IGN/Brier 损失差，结合三端对质与因果审计后由维护工位裁定，严禁仅凭固定手数或表面胜率自动晋升/改规。
3. **候选假设的到期复核提醒**：
   - **【本地策略】** 项目当前以最后一次触发验证后的 21 天作为复核提醒周期，`stale_after` 记录带时区的绝对时点。到期只触发时效复核，不自动判定假设失效或归档。累计样本外支持率低于 50% 是复核信号，不是一票否决；同时记录支持与反对证据，并分别判断时效和业务淘汰。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **禁止将“样本外平注 ROI 短期为正”当作免除概率校准审计的借口**：
   由于高赔冷门具有较大的单场赔付波动（假设 4 场等额单位注额，其中一场以 $O=4.50$ 命中、其余 3 场未中，则样本 ROI 为 $+12.5\%$），短期正 ROI 可能受单场结果影响；Clegg 等 (2026, Tables 2–5 & Fig. 3B) 在 280 场英超实证中进一步证实校准质量可与模拟 ROI 完全背离——`Zou_{\kappa,\psi}` 校准斜率最差（`0.69`、ECE `0.044`）却获最高模拟 ROI（`+3.2%`），而 `Weibull_{\kappa,\psi}` 的 `+1.0%` 凯利 ROI 剔除前 2 场即转负。因此，候选规则必须并列核验 IGN 与保序校准项 MCB，并报告执行赔率与样本稳健性。[^clegg_2026_market_init]
2. **跨联赛泛化检验要求（Cross-League Generalization Check）**：
   Wilkens 的实证范围是德甲（PDF p. 4）。**【本地策略】** 候选规则的跨联赛可迁移性须单独评估；如有足够可比触发样本，可覆盖多个联赛，不能把德甲结果直接外推。[^wilkens_2026_rolling]
3. **关联概念与战法路由**：
   - 欧指 OO-EPC 去水与跨流派合谋算子：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)
   - 欧亚 7 级公允折算标尺与去泡沫/弃守辨析：[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)
   - 结果信息隔离、Wheatcroft 局部评分规则与 26 篇总矩阵：[scoring-and-bias-firewall](scoring-and-bias-firewall.md)
   - 多庄家群体智慧共识与离群错价套利：[consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)
   - CORP 保序回归可靠性图与 `MCB - DSC + UNC` 分解：[corp-calibration-decomposition](corp-calibration-decomposition.md)
   - 条件预测能力检验（CPA）与随时有效序贯 e-进程：[regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md)

---

## 六、学术原典脚注与物理页码原句锚点


[^hewamalage_2023_pitfalls]: Hewamalage、Ackermann 与 Bergmeir（2023），DOI 10.1007/s10618-022-00894-5。PDF pp. 17–19 为泄漏与表 7，pp. 20–25 为切分，pp. 26–39 为误差指标与模型比较。详见 [hewamalage-2023-wilkens-2026-tables](hewamalage-2023-wilkens-2026-tables.md)。
[^wilkens_2026_rolling]: Wilkens（2026），DOI 10.1177/22150218261416681。PDF pp. 4–8 为样本与模型，p. 10 为概率评分，pp. 11–12、15–16 为经济回测、稳健性与边界。详见 [hewamalage-2023-wilkens-2026-tables](hewamalage-2023-wilkens-2026-tables.md)。
[^wheatcroft_2019_scoring]: Wheatcroft（2019），arXiv:1908.08980v1，PDF p. 6 定义 IGN 与 Brier。详见 [aiyer-2023-wheatcroft-2019-tables](aiyer-2023-wheatcroft-2019-tables.md)。
[^grady_2026_kellybench]: Grady et al. (2026), *KellyBench*, `arXiv:2604.27865v1`, PDF pp. 1–3, 9–20, 31；实证全表见 [dmochowski-clegg-liang-grady-ren-tables](dmochowski-clegg-liang-grady-ren-tables.md)。
[^liang_2026_auditable_llm]: Liang (2026), *From Score Matrices to Football-Aware Match-State Simulation*, `arXiv:2608.05030v1`, PDF pp. 1–9；实证全表见 [dmochowski-clegg-liang-grady-ren-tables](dmochowski-clegg-liang-grady-ren-tables.md)。
[^clegg_2026_market_init]: Clegg, Song & Cartlidge (2026), `arXiv:2605.16066v2`, PDF pp. 15–20 (Tables 2–5, Fig. 3B)；实证全表见 [dmochowski-clegg-liang-grady-ren-tables](dmochowski-clegg-liang-grady-ren-tables.md)。
