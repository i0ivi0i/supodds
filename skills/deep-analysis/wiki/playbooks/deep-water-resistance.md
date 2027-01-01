---
type: Playbook
title: 深盘假摔驱赶冷平通杀型（Winkelmann 脉冲升盘满水 & 高平赔情绪驱赶雷达）
description: 【本地策略】强队初让半球/半一，中盘脉冲式跳档强升深盘并挂 >=1.05 超高满水造势，同时欧指平赔极端顶高（>=3.80~4.30）将散户驱赶至胜负两头，最终 0:0 闷平全盘通杀。
tags:
- pulse-surge
- high-draw-eviction
- zero-zero-sweep
- full-water-bait
status: stable
stale_after: '2027-01-21T03:34:48Z'
generated:
  by: antigravity/ce-work
  at: '2026-12-06T02:45:00Z'
verified:
- by: process:okf-v0.2-refactor-audit
  at: '2026-11-15T17:54:50.284Z'
  method: 迁移内容保真、YAML与互链核验；非预测盲测或人工审核
- by: process:post-review-okf-audit
  at: '2026-12-23T02:35:21Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 3 场，累计采纳 9 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-27T02:14:56Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 4 场，累计采纳 10 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-29T02:00:45Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 5 场，累计采纳 11 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-31T03:34:48Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 7 场，累计采纳 13 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
sources:
- id: winkelmann_2026_anomaly
  resource: https://arxiv.org/abs/2605.30209v2
  title: 'Winkelmann, Vienken, Deutscher & Langrock — Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football'
- id: levitt_2004_bookmaker
  resource: https://www.nber.org/papers/w9422
  title: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER Working Paper 9422, December 2002)
- id: dimitriadis_2021_corp
  resource: https://doi.org/10.1073/pnas.2016191118
  title: Dimitriadis, Gneiting & Jordan — Stable reliability diagrams for probabilistic classifiers
- id: hegarty_whelan_2023
  resource: https://mpra.ub.uni-muenchen.de/116925/
  title: 'Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets'
- id: macri_2025_dynamic
  resource: https://arxiv.org/abs/2508.05891
  title: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction
- id: local_bayesian_ledger
  resource: settled observations in data/bayesian_tracker.jsonl
  title: 本地赛前契约卡与贝叶斯样本外台账
  usage_count: 13
  last_modified: '2026-12-30T17:13:35Z'
usage_window:
  from: '2026-11-26T12:39:22Z'
  to: '2026-12-30T17:13:35Z'
not:
- term: 【本地策略】强队升盘后临盘平博与皇冠将上盘贴水大幅压至 <=0.85 超低水且大球低水共振
  why: 【本地策略】做市商在升盘后用超低水封死穿盘赔付，属于真实实力升盘防穿而非满水悬空假摔。
  instead: 【本地策略】复核低水深盘设防这一竞争解释，经三端对质后再确定方向（参见 [tiered-defense-mismatch](tiered-defense-mismatch.md) 与 [goal-processes-skellam](../features/goal-processes-skellam.md)）。
- term: 【本地策略】单纯因为欧指平赔 >=3.90 就机械排除平局
  why: 【本地策略】高平赔是报价信号。仅凭报价无法得知平局端注额，仍需对照大小球、欧亚时序和受让方防守证据。
  instead: 【本地策略】当跳档升盘挂 >=1.05 满水悬空且下盘密防硬朗时，将冷平纳入三端对质，按支持证据与反证评估（参见 [bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md) 与 [asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)）。
- term: 【本地策略】将单场冷平未打出（或打出）直接当成修改战法阈值的样本内证据
  why: 【本地策略】单场结果不足以估计概率校准或修改规则。
  instead: 【本地策略】严格执行 CORP 三项分解与滚动样本外验证规约（参见 [scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md) 与 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)）。
---

# 战法 11：深盘假摔驱赶冷平通杀型（脉冲升盘满水 & 高平赔情绪驱赶）

## 条件树：适用、支持、反证与结论

1. **适用入口**：中盘脉冲升深挂满水与高平赔驱赶同时出现。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#五反证警戒线-falsifiers)检查真实设防、弃守或其他分流；出现反证线索时，将替代解释纳入三端对质，按整体证据调整判断。
4. **条件性结论分支**：[落槌与次选防线](#四落槌与次选防线)按支持证据与反证的强弱排列候选，并说明例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、做市商精算机理

### 1.1 【本地策略】升盘高水与高平赔并存

【论文方法】Winkelmann 等（2026）对滚球注额使用零点质量与位置-尺度 Student's t 分布混合观测模型（对数尺度，ν > 2），并按观测值与条件预期的偏离筛查异常；Tables 2–4 报告模型参数。新增第 23–28 页 Outlier analysis 以一步预测 99.8% 分位数标记 195 条极端高注额观测（175 条球队-比赛序列）；被重注支持方仅赢 30/175（17.1%），等额跟投 ROI 为 −40%。该样本内结果不支持将高注额异常本身视为必胜信号或假球证据。[^winkelmann_2026_anomaly] Levitt 使用 NFL 竞猜选择及让分分析定价与持仓，毛利推算使用其论文给定的样本代表性及赔率等假设。[^levitt_2004_bookmaker]

【本地策略】受异常筛查与敞口机制启发，核对从 `-0.5/-0.75` 跳到 `-1.0` 或更深后是否持续挂 `1.05–1.12` 高水，以及平赔是否由约 `3.50` 抬到 `3.90–4.30` 并与大小球、受让方防守形成可解释的分歧。筹码迁移是待核假设。

### 1.2 论文中的半一盘样本与结算

【论文实证】Hegarty 与 Whelan 的 Table 6 中，`.75` 分组有 10,488 场。强方全赢的预测均值为 30.42%，实际为 30.31%。弱方全赢的预测均值为 43.96%，实际为 44.07%。强方赢半的实际频率为 25.62%。分组来自该研究样本，不能从总体比例直接指定某场。[^hegarty_whelan_2023]

【本地策略】区分半一净胜一球赢半和一球盘净胜一球走水。估计全赢概率需要额外的分项概率信息。

### 1.3 校准方法的适用边界

【论文方法】CORP 用保序回归构造可靠性图，并将恰当评分分解为误校准、区分度和不确定性。Dimitriadis 等的实例是降水概率。Macrì-Demartino 等比较按时期变化的足球进球模型与预测成绩。[^dimitriadis_2021_corp][^macri_2025_dynamic]

【本地策略】在足量且同口径的样本外预测上核对平局可靠性，按盘型检查。高平赔与单场赛果不足以给出校准后的真实频率。

---

## 二、盘赔微观指纹

1. 【本地策略】**跳档满水悬空（含中盘 `-0.5→-0.75` 与深盘 `-0.75→-1.0+`）**：
   - 【本地策略】亚盘借公开利好/对手伤停题材跨档强升（$\Delta_{\text{surge}}$ 跳档），但升盘后主流亚盘热门端**零低水（`0/7` 低水）、持续悬于 `>=1.02–1.07+` 满水、受让端全网压死 `<=0.85` 极低水**，临盘拒绝杀水（平博甚至继续抬水）或闪退回原盘位。若同期叠加大小球拒不配合（冲高被打回 `<=2.25` 或全网走冷），按 [大小球卡口诱空型 §二 #4 / §三](ou-handicap-divergence.md) 执行反向撕裂约束，**严禁仅因中盘 `-0.75` 未达 `-1.0` 或 `w_actual < w_fair` 幻觉而自我排伪**。
2. 【本地策略】**平赔虚顶与亚洲哨兵暗护受让（反 `3.80` 死尺子）**：
   - 【本地策略】平赔处于 `3.45–4.30+` 高悬区即构成筹码驱赶线索（**严禁拿 `平赔 < 3.80` 作死尺子否决本卡**）；当亚洲锐利哨兵（如澳彩欧指受让方独赢显著压低于平博/皇冠同行，同时澳彩亚盘受让端挂 `<=0.80` 极低水）暗护受让方、且欧洲商业零售端单边追捧热门（`lead_lag_gap <= 0`、`sporttery_scissors_gap > 0`）时，说明做市商不仅防范冷平、更直接设防**受让方反击爆冷独赢**。

---

## 三、精算矩阵与实证对照表

### 3.1 【本地策略】升盘后的水位分流

| 观察形态 | 复核对象 |
| :--- | :--- |
| 【本地策略】升至 `-1.0` 后压至约 `0.78` | 核对多机构及大球是否同步。参见 [阶梯设防](tiered-defense-mismatch.md)。 |
| 【本地策略】升至 `-0.75/-1.0` 后悬在约 `1.08` | 同档对比初终盘并核对受让方防守及大小球。 |

### 3.2 【假设数值算例】三池按赛果结算

【假设数值算例】假定三个池注额相等。1X2 的强方、平局、弱方份额为 `82% / 6% / 12%`，含本赔率为 `1.45 / 4.00 / 6.50`。亚盘 `-1.0` 上盘份额 `78%`，两端赔率 `2.08 / 1.80`。大小球 `2.75` 大球份额 `75%`，两端赔率 `2.04 / 1.85`。

| 算例赛果 | 1X2 | 亚盘 | 大小球 | 三池总注额口径 |
| :--- | ---: | ---: | ---: | ---: |
| 【假设数值算例】`3:0` | −18.90% | −62.24% | −26.50%（大球赢半） | −35.88% |
| 【假设数值算例】`3:1` | −18.90% | −62.24% | −53.00% | −44.71% |
| 【假设数值算例】`1:0` | −18.90% | 0%（走水） | +53.75% | +11.62% |
| 【假设数值算例】`0:0 / 1:1` | +76.00% | +60.40% | +53.75% | +63.38% |
| 【假设数值算例】`0:1 / 1:2` | +22.00% | +60.40% | 分别 +53.75% / −26.50% | 分别 +45.38% / +18.63% |

这个算例只说明给定的筹码与赔率如何改变条件结算收益。它不提供各个赛果的发生概率。

---

## 四、落槌与次选防线

- 【本地策略】**胜平负落槌（冷平 vs 受让独赢对称分叉）**：结合欧亚时序、大小球拒配合及受让端极低水完成三端对称对质——当本卡居贝叶斯 `HEALTHY` 正超额主树且触发跨档零低水满水空壳时，**严禁被负超额残差树以“1:0 经济小胜”直接压回热门**；若受让端获亚洲哨兵显性压低独赢赔率与极低受让水（`<=0.80`）、商业追热而尖锐滞后/抬水，须将**【受让独赢】与【平】平权纳入首选竞选**（参见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) 与 [bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)）；
- 【本地策略】**让球防线**：比较受让方 `+1` 让胜/让负（下盘全赢）与其他净胜球结算情景，整体证据支持时可列为候选防线；
- 【本地策略】**比分参考**：重点防范 `0:0`、`1:1` 闷平（结合 [goal-processes-skellam](../features/goal-processes-skellam.md) 核查 Dixon-Coles 低比分增强效应与负二项零进球厚尾）。

---

## 五、反证警戒线 (Falsifiers)

- 【本地策略】**升盘杀水真防反证**：若强队升盘后，临盘平博与皇冠将上盘水位大幅下压至 $\le 0.85$ 超低水，且欧指胜赔同步压穿低位、大小球大球贴水压入低水，则触发反证复核，将真实升盘防穿纳入竞争解释。经三端对质后，按整体证据调整假摔通杀假设的权重。
- 【本地策略】**校准反证**：以 [评分与结果偏见核对](../evaluation/scoring-and-bias-firewall.md) 检查足量样本外预测。单场冷平出现或落空都不能估计该形态的真实平局率。
- 【本地策略】**受让端走强分流**：若受让独赢从 `6.80` 下调至 `4.90`，且波胆 `0:1 / 1:2` 同向收敛，复核受让独赢作为平局的竞争解释。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[head-fake](head-fake.md)、[reverse-inducement](reverse-inducement.md)、[tiered-defense-mismatch](tiered-defense-mismatch.md)。

---

## 六、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^winkelmann_2026_anomaly]: Winkelmann, Vienken, Deutscher & Langrock — Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football。arXiv:2605.30209v2。PDF 第 11、15、17、19、27 页 Tables 1–5 为意乙滚球注额统计、Student-t 状态空间模型参数与极端异常注单。
[^levitt_2004_bookmaker]: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League。NBER w9422，2002 年 12 月稿。PDF 第 21 页为条件毛利推算，第 38 页 Table II 为 NFL 竞猜选择份额与赢盘率。
[^dimitriadis_2021_corp]: Dimitriadis, Gneiting & Jordan — Stable reliability diagrams for probabilistic classifiers。PNAS 118(8), e2016191118。PDF 第 1–3 页为可靠性图、降水应用与评分分解，第 7 页 Table 2 为 Brier 分解。
[^hegarty_whelan_2023]: Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets。MPRA 116925。PDF 第 15、28 页 Tables 3、7 为期望与实际亏损率，第 18–19 页为亚盘识别与拆分，第 27 页 Table 6 为盘型分组。
[^macri_2025_dynamic]: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction。arXiv:2508.05891v1。PDF 第 7–10 页为跨期借力与应用设定。Tables 1–4 见第 12、13、18 页，Tables 5–7 见第 21–22 页。
