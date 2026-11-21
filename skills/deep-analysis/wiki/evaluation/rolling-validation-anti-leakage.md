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
generated: {by: "codex/wiki-provenance-repair", at: "2026-11-21T17:14:06Z"}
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
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 对时间序列盘赔数据使用随机 k 折交叉验证（Random k-Fold CV）或混入未来场次计算均值/分位数（Look-Ahead & Global Scaling Leakage）
    why: 全序列预处理或引入预测时点未可得的数据，会把测试期信息带入模型。见 Hewamalage 等（2023，PDF pp. 17–19，§3.5）。
    instead: "【本地策略】严格执行时间顺序滚动起点验证（Chronological Rolling-Origin Evaluation），待验证假设只准用假设提出之后开球的全新样本外比赛检验（参见\
  \ [05-forecast-evaluation-and-bias-audit](scoring-and-bias-firewall.md)）。"
  - term: 迷信高维复杂黑箱特征工程或因单场冷门叠加碎片化死尺子补丁（Over-Parameterization）
    why: Wilkens（2026，PDF pp. 5–8）采用近期 xG、Skellam 与保序校准，并以市场赔率作对照。新增特征需用独立样本检验其增益。
    instead: "【本地策略】坚守奥卡姆剃刀与“先减法、再微调、最后加法”演化纪律：以平博 OO-EPC 去水概率（[01-de-vigging-and-oo-epc](../features/de-vigging-oo-epc.md)）为唯一基座，仅叠加跨盘口可解释博弈算子。"
  - term: 把统计准确率（Accuracy）微弱领先直接等同于博彩正期望收益（ROI > 0）
    why: Wilkens（2026，PDF pp. 10、12、15，表 2–5）分别报告概率评分和经济回测。赔率和执行方式会改变模拟回报。
    instead: "【本地策略】战法转正必须同时通过统计校准门禁（IGN / Brier 改善 + CORP MCB 达标，参见 [10-corp-isotonic-reliability-and-mcb-dsc-unc](corp-calibration-decomposition.md)）与样本外触发局\
  \ >= 70%（5 场中 >= 4 场）硬门槛。"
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

---

## 二、数学模型、定理与核心公式推导

### 2.1 预测误差与多模型比较（Hewamalage 等，2023）

点预测指标应与预测目标一致。平方误差对应条件均值，绝对误差对应条件中位数。对真实值可能为零的序列，须特别检查 MAPE 的零分母。原文式（5）–（13）给出基础误差，表 8 列指标，表 9 按序列特征给出选择清单（PDF pp. 26–36）。[^hewamalage_2023_pitfalls]

以原文表 8 的非季节缩放口径为例，令 $E$ 为样本外评估集、$y_1,\ldots,y_n$ 为训练观测，则：

$$\mathrm{MASE}=\frac{\operatorname{mean}_{t\in E}|y_t-\hat y_t|}{\frac1{n-1}\sum_{j=2}^{n}|y_j-y_{j-1}|},\qquad \mathrm{RMSSE}=\sqrt{\frac{\operatorname{mean}_{t\in E}(y_t-\hat y_t)^2}{\frac1{n-1}\sum_{j=2}^{n}(y_j-y_{j-1})^2}}.$$

分母只能使用训练窗，且须核对其是否为零。对多个方法，论文讨论 Friedman 秩检验及拒绝整体原假设后的 Nemenyi 等事后比较，并用临界差异图展示结果。重叠滚动窗不能直接当成独立重复（PDF pp. 37–39）。[^hewamalage_2023_pitfalls]

### 2.2 德甲 xG、Skellam 与滚动回测（Wilkens，2026）

1. **胜平负概率（原式 1–3，PDF pp. 5–7）**。基准模型对同主客场情境最近三场的 xG 取均值，作为独立泊松进球强度 $\lambda_H,\lambda_A$。净胜球 $D=G_H-G_A\sim\mathrm{Skellam}(\lambda_H,\lambda_A)$，按 $D>0,D=0,D<0$ 取三项概率。进球过程专题见 [goal-processes-skellam](../features/goal-processes-skellam.md)。[^wilkens_2026_rolling]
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

1. **立项门槛（$\ge 3$ 次同类 Gap 复现，防单场应激打补丁）**：
   - 单场黑单或单次 `[Gap-2 / Gap-3]` 出现时，**严禁立即修改任何战法卡或立项新假设**；
   - 只有当完全相同的博弈偏差机制在跨场次复盘中**累计独立复现 $\ge 3$ 次**时，才允许抽象为不含具体队名与偶发比分的通用可证伪假说，进入 `wiki/index.md` 待验证表。
2. **样本外滚动验证与毕业转正硬门槛（5 场全新触发局 $\ge 70\%$ + 零前视泄漏）**：
   - **零前视泄漏铁律（Anti-Look-Ahead）**：计入待验证表的每一场验证样本，其开球时间必须**严格晚于该假设写入待验证表的时间戳**（$t_{\text{kickoff}} > t_{\text{hypothesis\_created}}$）；严禁拿提出假设当天的已完场比赛充数！
   - **5 场样本外毕业标准**：在满足该假设赛前触发条件（$\text{Trigger}_t = 1$）的连续 **5 场全新样本外比赛**中，必须取得 **支持率 $\ge 70\%$（满 5 场时至少 4 场支持）**，且在触发子集上实现无知度评分（IGN）与 Brier 分的净改善（$\Delta \overline{\text{IGN}} < 0, \Delta \overline{\text{BS}} < 0$，参照 [regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md)），方准正式升格并入 对应知识卡！
3. **21 天滚动保鲜期与日落归档机制（21-Day `stale_after` Sunset Rule）**：
   - **【本地策略】** 以最后一次触发验证为起点，观察 21 天，`stale_after` 记录带时区的绝对时点。到期且未再触发时进入时效复核。累计样本外支持率跌破 50% 时进入反证复核。应同时记录支持票与反对票，过期和业务淘汰分别判断，退役仍保留知识与追溯记录。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **禁止将“样本外平注 ROI 短期为正”当作免除概率校准审计的借口**：
   由于高赔冷门具有极大的单场赔付方差（例如命中一场 $O = 4.50$ 的冷门即可让 4 场小样本 ROI 飙升至 $+12.5\%$），短期数场比赛的账面正 ROI 极易由运气驱动。因此，任何战法转正必须同时核验其概率预测是否降低了对数无知度评分 $\text{IGN}$ 与保序误校准项 $\text{MCB}$。
2. **跨联赛泛化检验要求（Cross-League Generalization Check）**：
   Wilkens 的实证范围是德甲（PDF p. 4）。【本地策略】拟转正的 5 场样本外验证原则上覆盖至少 2 个不同联赛。[^wilkens_2026_rolling]
3. **关联概念与战法路由**：
   - 欧指 OO-EPC 去水与跨流派合谋算子：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)
   - 欧亚 7 级公允折算标尺与去泡沫/弃守辨析：[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)
   - 结果信息隔离、Wheatcroft 局部评分规则与 19 篇总矩阵：[scoring-and-bias-firewall](scoring-and-bias-firewall.md)
   - 多庄家群体智慧共识与离群错价套利：[consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)
   - CORP 保序回归可靠性图与 `MCB - DSC + UNC` 分解：[corp-calibration-decomposition](corp-calibration-decomposition.md)
   - 条件预测能力检验（CPA）与随时有效序贯 e-进程：[regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md)

---

## 六、学术原典脚注与物理页码原句锚点


[^hewamalage_2023_pitfalls]: Hewamalage、Ackermann 与 Bergmeir（2023），DOI 10.1007/s10618-022-00894-5。PDF pp. 17–19 为泄漏与表 7，pp. 20–25 为切分，pp. 26–39 为误差指标与模型比较。详见 [hewamalage-2023-wilkens-2026-tables](hewamalage-2023-wilkens-2026-tables.md)。
[^wilkens_2026_rolling]: Wilkens（2026），DOI 10.1177/22150218261416681。PDF pp. 4–8 为样本与模型，p. 10 为概率评分，pp. 11–12、15–16 为经济回测、稳健性与边界。详见 [hewamalage-2023-wilkens-2026-tables](hewamalage-2023-wilkens-2026-tables.md)。
[^wheatcroft_2019_scoring]: Wheatcroft（2019），arXiv:1908.08980v1，PDF p. 6 定义 IGN 与 Brier。详见 [aiyer-2023-wheatcroft-2019-tables](aiyer-2023-wheatcroft-2019-tables.md)。
