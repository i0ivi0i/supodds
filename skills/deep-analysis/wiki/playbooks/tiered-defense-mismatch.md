---
type: Playbook
title: 低水深盘超额设防型（伤停逆势死卡门槛）
description: 【本地策略】优势方面临已公开利空时，观察平博与其他机构是否仍守深盘并将上盘贴水维持在约 0.85 或以下，再结合三端证据评估防守解释。
tags:
- anti-injury-bait
- low-water-defense
- step-defense
- sharp-consensus
- spike-and-slab
- time-weighted-bayes
status: stable
stale_after: '2026-12-17T00:00:00Z'
generated:
  by: antigravity/ce-work
  at: '2026-11-26T08:05:00Z'
verified:
- by: process:okf-v0.2-refactor-audit
  at: '2026-11-15T17:54:50.284Z'
  method: 迁移内容保真、YAML与互链核验；非预测盲测或人工审核
- by: process:post-review-okf-audit
  at: '2026-11-25T02:38:00Z'
  method: 洲际杯赛实盘赛后归因核对（4场树命中4/4，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-11-26T02:05:00Z'
  method: 洲际杯赛实盘赛后归因核对（2场1X2方向命中2/2，1场降信心，1场残差压制主胜导致Gap-3失手，machine-confirmed，非人工审核）
sources:
- id: macri_2025_dynamic
  resource: https://arxiv.org/abs/2508.05891
  title: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction
- id: levitt_2004_bookmaker
  resource: https://www.nber.org/papers/w9422
  title: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER Working Paper 9422, December 2002)
- id: winkelmann_2026_anomaly
  resource: https://arxiv.org/abs/2605.30209v2
  title: 'Winkelmann, Vienken, Deutscher & Langrock — Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football'
- id: liang_2026_auditable_llm
  resource: https://arxiv.org/abs/2608.05030v1
  title: 'Liang (2026) — From Score Matrices to Football-Aware Match-State Simulation: An Auditable LLM Harness for Exact-Score Reranking (arXiv:2608.05030v1, pp. 1–9)'
- id: local_bayesian_ledger
  resource: settled observations in data/bayesian_tracker.jsonl
  title: 本地赛前契约卡与贝叶斯样本外台账
  usage_count: 14
  last_modified: '2026-12-05T11:31:00Z'
usage_window:
  from: '2026-11-24T12:18:16Z'
  to: '2026-12-05T11:31:00Z'
not:
- term: 【本地策略】临盘平博与皇冠退盘降档且贴水升至 >=1.00
  why: 【本地策略】退档与升水是与持续低水设防相反的线索；须先确认机构、时点和主盘口一致，再检查其他赛果解释。
  instead: 【本地策略】核对相同机构与主盘的时序，再比较胜平负三项概率、亚盘净胜球结算和大小球情景；只有三端证据共同支持走弱时，才把受让方候选提高优先级（参见 [asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md) 与 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）。
- term: 【本地策略】严重伤停线索与升深盘、>=1.00 高水同时出现
  why: 【本地策略】升深盘与高水并存时，盘口升档不能单独证明优势方受保护；伤停人数只是需核对的背景信息。
  instead: 【本地策略】同时检查主流机构时序、平博胜平负去水概率、大小球和亚盘结算；证据冲突时保留优势方胜、平局与受让方胜的竞争解释（参见 [false-favorite-trap](false-favorite-trap.md) 与 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)）。
- term: 【本地策略】仅凭伤停人数推断实力，或仅凭临盘低水断定优势方必胜
  why: 【本地策略】Macrì 等人的 spike-and-slab 设定调整球队攻防能力动态先验的精度参数，不是伤停名单的因果效应定理，也不识别博彩公司意图。“伤停不背锅律”是本地核验策略。
  instead: 【本地策略】核对伤停发布时间、位置影响与首发，再与同口径赔率时序、胜平负概率、亚盘结算和大小球共同对质；低水只是一条市场证据。若方向冲突，保留不确定性，不把伤停或低水单独当作结论（参见 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md) 与 [bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)）。
- term: 【论文边界】把已为盘赔消化的公开伤停再作主观重复扣分，或把同一伤停/对位从主客两端各扣一次（Double Counting）
  why: Liang (2026, p. 8) 因果归属账本（Causal-Ownership Ledger）要求同一伤停/战术机制仅归唯一归属方记账一次，避免先按盘赔位移计一次、再按伤停叙事重复扣分将概率推离公允终盘。
  instead: 【本地策略】先核对消息首次可见时点与盘赔位移确认是否已消化，同一伤停机制只计归属方一次，再以三端盘赔对质裁决（参见 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)）。
- term: 【本地策略】本卡处于 `DRIFT_ALERT`（同桶跑输市场基准）时，仍借“低水+大球=伤停已消化”强压 `HEALTHY` 冷门主树（如 [reverse-inducement](reverse-inducement.md)），忽视强队低水烟雾弹风险
  why: 当庄家借“强队低水 + 大球 + 极端高平赔”制造大众极端扎堆（高体彩剪刀差）时，低水本身正是诱上烟雾弹；样本外贝叶斯漂移与 Venn-Abers 大幅砍热抬平已实证该区间强队被系统性高估。
  instead: 【本地策略】本卡处于 `DRIFT_ALERT` 且 `Venn-Abers` 显著下修热门概率、抬升平局并触发 `Mondrian` 平局预警时，严禁以“伤停已消化”一票否决 [reverse-inducement](reverse-inducement.md) 的冷平/受让首选资格；须如实评估门将/核心防线减员及临盘抬水异动，与 `HEALTHY` 冷门主树平权对质。
---

# 战法 04：低水深盘超额设防型（伤停逆势死卡门槛）

## 条件树：适用、支持、反证与结论

1. **适用入口**：公开利空出现，但盘口逆势升档或锁低水。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹与伤停逆势设防四维审计表)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#四反证警戒线-falsifiers)检查真实设防、弃守或其他分流；反证成立时沿原文指明的替代解释处理，不继续套用本树。
4. **条件性结论分支**：支持证据完整且原有反证未触发，才进入[落槌与次选防线](#三落槌与次选防线)；保留其中全部例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、做市商精算机理与贝叶斯时间加权阵容滤波

【本地策略】“伤停不背锅律”指先核实公开信息及市场是否已经定价，再评估赔率反应；它是本地复核策略，不是 Macrì 等人的原定理。已公开的伤停或密集赛程与多个机构的低水走势相反时，核对消息时间、位置影响、替补与主盘口实际变化。主盘不退且上盘贴水 `≤0.85` 是本卡参考线索（示例观察区间 `0.78–0.85`），不单独确定方向；同时考虑已定价、市场过度反应或盘面另有信息等竞争解释。

### 1.1 论文中的跨期信息借力

【论文方法】Macrì-Demartino 等（2025）对相邻时期球队攻防能力使用 commensurate priors，并为各期、各类能力的精度参数设置连续两成分 spike-and-slab 超先验；近期数据与历史信息相容时收缩更强，冲突时允许较大偏移。该模型不是直接将伤停变量输入为因果效应。Tables 1–4 报告预测比较，Tables 5–7 报告 MCMC 诊断。[^macri_2025_dynamic]

【本地策略】受跨期借力机制启发，记录伤停的发布时间、影响位置与首发确认，把新信息与已经公开的信息分开比对。按 Liang (2026) 因果归属账本边界，同一伤停或战术对位机制严格只归唯一主客方记账一次，严禁主客双方重复计因或叠加在已反映于盘赔的报价上重复扣分。[^liang_2026_auditable_llm] 参见 [首发与历史信息](../features/lineup-bayesian-dynamics.md)。

### 1.2 【假设数值算例】两端净赔付与本地首发残差

【假设数值算例】设两端均为全赢或全输的市场。假定优势方筹码占比从 `78%` 降到 `42%`，受让方占 `58%`，两端含本赔率分别为 `1.80` 和 `2.08`。下式按给定账本做情景测算。Levitt 所用 NFL 竞赛选择份额见 Table II。[^levitt_2004_bookmaker]

$$\text{BookmakerPnL}_{\text{fav wins}} = V(1-1.80\times0.42)=+0.244V, \qquad \text{BookmakerPnL}_{\text{dog wins}}=V(1-2.08\times0.58)=-0.2064V \tag{3}$$

【假设数值算例】$V$ 为该二元结算市场两侧总注额，`1.80` 与 `2.08` 是含本金十进制赔率；`0.42` 与 `0.58` 分别为对应胜出一侧占 $V$ 的注额份额。庄家净盈亏按 $V-OwV$ 计，不含税费、限额或其他投注池。

【本地策略】首发残差可按下式表达。预期方向和尺度须来自可复核的历史基线，并检查计算对象与时点一致。

$$Z_{\text{lineup}} = \frac{\Delta \ell_{\text{actual}}(W_4 \to W_5) - \mathbb{E}[\Delta \ell \mid \Delta \text{Lineup}_{\text{public}}]}{\sigma_{\text{res}}} \tag{4}$$

- 【假设数值算例】若预期对数胜率位移为 `−0.20`、实际为 `+0.08`、残差尺度为 `0.112`，则 $Z_{\text{lineup}}=2.50$。
- 【假设数值算例】在上述账本中，按庄家利润符号，优势方打出时庄家盈利 `+24.4%`，受让方打出时庄家亏损 `−20.64%`。本场若无实测注额，无法判定实际敞口。Winkelmann 等研究意乙滚球注额，v2 使用对数尺度的位置-尺度 Student's t 观测分布（ν > 2）；其 195 条极端高注额观测（175 条球队-比赛序列）中，被重注支持方仅赢 30/175（17.1%），等额跟投 ROI 为 −40%，不支持以高注额异常直接断言必胜或假球。[^winkelmann_2026_anomaly]

---

## 二、盘赔微观指纹与伤停逆势设防四维审计表

1. 【本地策略】**基本面利空与盘赔强硬逆向背离**：
   - 【本地策略】`球队基本情况` 显示优势方存在主力缺阵或客战连败题材；
    - 【本地策略】亚盘拒绝退档，平博与皇冠上盘贴水维持 `≤0.85`；`0.78–0.85` 是示例区间，需确认同盘同向（详见 [handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)）。
2. 【本地策略】**三盘共振确认**：
   - 【本地策略】平博欧指去水胜率稳居榜首且临盘 6 小时持续收紧（$\Delta_{\text{revert}} \le 0$，详见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) 与 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）；
   - 【本地策略】大小球稳固在 `2.5 / 2.75` 中低水，进攻产出空间未被阉割（详见 [goal-processes-skellam](../features/goal-processes-skellam.md)）。
3. 【本地策略】**跨机构一致性核对**：
   - 【本地策略】澳彩、马会与平博在让球门槛上保持零档位差，上盘折合水位差 $\Delta_{\text{AH-1X2}} \le 0.00$。

### 表 1：【本地策略】基本面利空与盘赔响应

| 情形 | 报价响应 | 竞争解释与核对动作 |
| :--- | :--- | :--- |
| 【本地策略】已知主力伤停 | 稳守或升深盘，上盘贴水 `0.78–0.85` | 核对替补与首发，保留优势方独赢候选。 |
| 【本地策略】双赛体能劣势 | 临盘约 6 小时阶梯压水，去水概率上升约 1.8 个百分点，大小球坚挺 | 核对轮换、大小球及个别机构是否不同步。 |
| 【本地策略】新发核心伤停 | 主流机构退盘，上盘水位约 `≥1.02` | 复核真实走弱和受让方不败。 |
| 【本地策略】严重伤停伴随孤立升盘 | 例如缺阵至少 8 人，商业庄升档挂 `1.04`，平博欧指滞涨 | 核对 [深盘高水派发](false-favorite-trap.md)，降低穿盘信心。 |

### 表 2：阶梯设防（Step-Defense）与空心造势（Hollow-Pump）微观指标鉴别表

| 鉴别维度 | 低水深盘超额设防型（本战法 Step-Defense） | 空心造势满水派发型（反例 Hollow-Pump） | 欧亚背离浅盘出货型（反例 [price-over-handicap](price-over-handicap.md)） |
| :--- | :--- | :--- | :--- |

【本地策略】表内 `0.85`、`1.00`、$Z_{\text{lineup}}$ 与欧亚残差范围均为本地复核线索，不是论文阈值。贴水 $0.85<w<1.00$、指标缺失或指标相互矛盾时，保留未判定状态；不得只凭表中一项确定方向。
| 【本地策略】**亚盘档位与贴水结构** | 死卡深盘或升档，**终盘贴水 $\le 0.85$（本地参考线索）** | 逆势连跳深盘，但**终盘贴水 $\ge 1.00$** | 欧指狂降，亚盘**浅开一档卡死不升** |
| 【本地策略】**欧亚背离张力 $\Delta_{\text{AH-1X2}}$** | **$\Delta_{\text{AH-1X2}} \in [-0.08,-0.02]$（本地亚盘偏硬线索）** | $\Delta_{\text{AH-1X2}} \ge +0.10$（本地高水线索） | $\Delta_{\text{AH-1X2}} \in [+0.15,+0.30]$（本地拒赔线索） |
| 【本地策略】**首发残差异常度 $Z_{\text{lineup}}$** | **$Z_{\text{lineup}} \ge +2.20$（临盘无视利空强力压水）** | $Z_{\text{lineup}} \le -1.80$（临盘首发揭晓后水位失守） | $Z_{\text{lineup}} \in [-1.50, -0.50]$（亚盘持续滞涨） |
| 【本地策略】**跨机构持续性** | 多机构同向压水并维持至临盘 | 单家突升，其余机构不跟进 | 1X2 和亚盘走势分歧 |
| 【本地策略】**大小球与波胆耦合验证** | 大小球 `2.5/2.75` 低水支撑，`2:0 / 3:0` 波胆紧锁 | 大小球死卡 `2.25` 高水，不支持大胜穿盘 | 大小球压缩，平局波胆 `1:1` 暗降 |
| 【本地策略】**历史可靠性** | 分盘型做样本外校准 | 样本不足时标为缺证 | 分别报告 1X2 与亚盘，避免混算 |
| 【本地策略】**证据解释与裁决** | 利空已定价或被过度反应是竞争解释；三端共同支持时，保留优势方胜候选 | 深盘高水是反向线索；三端共同支持时，将受让方不败列为候选 | 欧指与亚盘背离时对质三端，保留受让方和平局等解释 |

---

## 三、落槌与次选防线

- 【本地策略】**胜平负三端对质**：比较优势方胜、平局、受让方胜的去水概率，再核对主盘净胜球结算及大小球。只有证据共同支持时，才将优势方独赢列为有条件首选；公开伤停不直接定性为阻热道具。若三端冲突，保留次选与不确定性。
- 【本地策略】**让球防线**：先按盘口结算分别评估优势方穿盘、走水和受让方赢盘，再与胜平负及大小球相互核验；不因低水单独排除净胜 1 球或其他结果。
- 【本地策略】**CORP 可靠性核验**：有足够同口径的样本外预测时，用 [保序校准](../evaluation/corp-calibration-decomposition.md) 核查概率。单场低水不提供校准频率。
- 【本地策略】**整数盘走水缓冲垫与深盘穿盘弹性**：`-1.00` 盘净胜 1 球走水、净胜 2 球以上全赢；`-1.25` 盘净胜 1 球输半、净胜 2 球以上全赢；`-1.50` 盘净胜 2 球才全赢。逆势升入 `-1.25 / -1.50 @ 0.84` 可列为大胜线索，仍须与胜平负、大小球及实际盘口报价交叉核验。

---

## 四、反证警戒线 (Falsifiers)

- 【本地策略】**临盘防线反向线索**：若临盘平博与皇冠退盘降档并将贴水推高至 $\ge1.00$，将其作为不利于持续低水设防解释的线索；再核对欧指去水概率、大小球和机构持续性，不据此单独断言资金意图。
- 【本地策略】**空心造势竞争解释**：严重伤停与逆势升深盘、高水或欧指滞涨分歧并存时，检查是否存在空心造势解释；在胜平负、亚盘结算及大小球证据未支持穿盘前，不把优势方穿盘列为无条件结论。
- 【本地策略】**大小球退档萎缩证伪**：若亚盘虽维持低水但大小球在临盘跌破 `2.25` 球且大球高水，需防范优势方仅以 `1:0` 经济型小胜收场（此时深盘 `-1.25/-1.5` 无法打穿，应退守独赢或让平，参见 [ou-handicap-divergence](ou-handicap-divergence.md)）。
- 【本地策略】**强队低水烟雾弹反审（贝叶斯漂移 + VA 砍热抬平共振）**：当本卡处于 `DRIFT_ALERT`、而对立冷门树（如 [reverse-inducement](reverse-inducement.md)）居 `HEALTHY` 正超额主树，且 `Venn-Abers` 显著砍低热门概率并大幅抬升平局（叠加 `Mondrian` 预警与高体彩剪刀差/高平赔真空）时，低水极可能是庄家吸引大众扎堆的“强队烟雾弹”而非真实设防——此时严禁以本卡强压健康冷门树，必须将冷平/受让平权纳入 `order[0]` 裁决。
- 【本地策略】**平博欧指与亚盘背离线索**：若商业亚盘贴出 `0.82` 低水，但平博去水胜率在临盘 6 小时下跌（$\Delta \pi_{\text{pin}} \le -1.5\%$）且平博亚盘维持 `0.98+` 高水，可把商业庄单边诱上列为竞争解释；仍须对照其他机构、大小球与三项胜平负，不把平博单一指标作为唯一裁决依据。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[head-fake](head-fake.md)、[deep-water-resistance](deep-water-resistance.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^macri_2025_dynamic]: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction。arXiv:2508.05891v1。PDF 第 7–10 页为跨期借力与应用设定。Tables 1–4 见第 12、13、18 页，Tables 5–7 见第 21–22 页。
[^levitt_2004_bookmaker]: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League。NBER w9422，2002 年 12 月稿。PDF 第 21 页为条件毛利推算，第 38 页 Table II 为 NFL 竞猜选择份额与赢盘率。
[^winkelmann_2026_anomaly]: Winkelmann, Vienken, Deutscher & Langrock — Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football。arXiv:2605.30209v2。PDF 第 11、15、17、19、27 页 Tables 1–5 为意乙滚球注额统计、Student-t 状态空间模型参数与极端异常注单。
[^liang_2026_auditable_llm]: Liang (2026) — From Score Matrices to Football-Aware Match-State Simulation: An Auditable LLM Harness for Exact-Score Reranking。arXiv:2608.05030v1。PDF 第 8 页为因果归属账本（Causal-Ownership Ledger）去双计原则。
