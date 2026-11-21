---
type: Playbook
title: 低水深盘超额设防型（伤停逆势死卡门槛）
description: 【本地策略】优势方面临主力伤停或双赛疲劳等全网明牌利空，但平博与皇冠逆势死卡深盘或跨档升盘并贴 <=0.85 超低水真金白银设防。
tags:
  - anti-injury-bait
  - low-water-defense
  - step-defense
  - sharp-consensus
  - spike-and-slab
  - time-weighted-bayes
status: stable
generated: {by: "codex/wiki-provenance-repair", at: "2026-11-21T17:42:59Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction"
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Levitt — Why Are Gambling Markets Organised So Differently from Financial Markets?"
  - id: winkelmann_2026_anomaly
    resource: https://arxiv.org/abs/2605.30209
    title: "Winkelmann, Vienken, Deutscher & Langrock — Betting Against Integrity: Identifying Match-Fixing Through In-Play Market Dynamics"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 【本地策略】临盘平博与皇冠断崖退盘降档且贴水升至 >=1.00 高水
    why: 【本地策略】尖锐账本在临盘放弃净胜球门槛并抬高赔付水位，代表知情资金真实撤离而非逆势阻热。
    instead: "【本地策略】改判基本面坍塌真实弃守，转向受让方下盘（参见 [03-asian-handicap-and-euro-mapping](../features/asian-handicap-euro-mapping.md) 与 [02-odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）。"
  - term: 【本地策略】优势方中轴线毁灭性伤停（>=8 人缺阵且锋线全灭）伴随连跳深盘但挂 >=1.00 满水
    why: 【本地策略】缺乏低水封口与基本面支撑的逆势升盘属于利用逆向心理的空心造势派发。
    instead: "【本地策略】按深盘高水派发或次级避险处理，严禁单挑让胜穿盘（参见 [07-false-favorite-trap](false-favorite-trap.md) 与 [09-bayesian-time-weighted-lineup-dynamics](../features/lineup-bayesian-dynamics.md)）。"
  - term: 【本地策略】单凭公开伤停名单人数做散户式实力扣减而无视临盘 6h 低水封口
    why: 【本地策略】伤停影响取决于位置、替代人选和时间。旧伤停是否进入报价先验须由时序证据核查。
    instead: "【本地策略】执行伤停不背锅律（Anti-Injury-Bait），100% 服从临盘低水真金白银设防（参见 [09-bayesian-time-weighted-lineup-dynamics](../features/lineup-bayesian-dynamics.md) 与 [06-bookmaker-industrial-organization-and-bettor-biases](../features/bookmaker-io-and-biases.md)）。"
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

【本地策略】已公开的伤停或密集赛程与多个机构的低水走势相反时，核对消息首次公开时间、替补和主盘口实际变化。深盘不退、上盘水位约 `0.82–0.85` 是本卡的参考指纹。可把赔率已吸收消息、市场过度反应或主盘另有支持列为竞争解释。

### 1.1 论文中的跨期信息借力

【论文方法】Macrì-Demartino 等（2025）让相邻时期的球队能力在数据相容时共享较多历史信息，在数据冲突时降低历史权重。连续尖峰厚板混合用于球队能力动态先验的精度参数。Tables 1–4 是预测成绩，Tables 5–7 是 MCMC 诊断。[^macri_2025_dynamic]

【本地策略】受跨期借力机制启发，记录伤停的发布时间、影响位置与首发确认，把新信息与已经公开的信息分开比对。参见 [首发与历史信息](../features/lineup-bayesian-dynamics.md)。

### 1.2 【假设数值算例】两端净赔付与本地首发残差

【假设数值算例】设两端均为全赢或全输的市场。假定优势方筹码占比从 `78%` 降到 `42%`，受让方占 `58%`，两端含本赔率分别为 `1.80` 和 `2.08`。下式按给定账本做情景测算。Levitt 所用 NFL 竞赛选择份额见 Table II。[^levitt_2004_bookmaker]

$$\text{NetPayout}_{\text{fav}} = V \cdot (1.80 \times 0.42 - 1) = -0.244 V \quad (\text{庄家净赚 } +24.4\%), \qquad \text{NetPayout}_{\text{dog}} = V \cdot (2.08 \times 0.58 - 1) = ＋0.2064 V \quad (\text{下盘穿仓风险}) \tag{3}$$

【本地策略】首发残差可按下式表达。预期方向和尺度须来自可复核的历史基线，并检查计算对象与时点一致。

$$Z_{\text{lineup}} = \frac{\Delta \ell_{\text{actual}}(W_4 \to W_5) - \mathbb{E}[\Delta \ell \mid \Delta \text{Lineup}_{\text{public}}]}{\sigma_{\text{res}}} \tag{4}$$

- 【假设数值算例】若预期对数胜率位移为 `−0.20`、实际为 `+0.08`、残差尺度为 `0.112`，则 $Z_{\text{lineup}}=2.50$。
- 【假设数值算例】在上述账本中，优势方打出时净赔付率为 `−24.4%`，受让方打出时为 `+20.64%`。本场若无实测注额，无法判定实际敞口。Winkelmann 等研究的是意乙滚球注额异常。[^winkelmann_2026_anomaly]

---

## 二、盘赔微观指纹与伤停逆势设防四维审计表

1. 【本地策略】**基本面利空与盘赔强硬逆向背离**：
   - 【本地策略】`球队基本情况` 显示优势方存在主力缺阵或客战连败题材；
   - 【本地策略】亚盘拒绝退档，平博与皇冠全程将上盘贴水压制在 `0.78 ~ 0.86` 低水区间，铁板一块（详见 [handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)）。
2. 【本地策略】**三盘共振确认**：
   - 【本地策略】平博欧指去水胜率稳居榜首且临盘 6 小时持续收紧（$\Delta_{\text{revert}} \le 0$，详见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) 与 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）；
   - 【本地策略】大小球稳固在 `2.5 / 2.75` 中低水，进攻产出空间未被阉割（详见 [goal-processes-skellam](../features/goal-processes-skellam.md)）。
3. 【本地策略】**跨流派零分歧锁定**：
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
| 【本地策略】**亚盘档位与贴水结构** | 死卡深盘或升档，**终盘贴水 $\le 0.85$（赔付封口）** | 逆势连跳深盘，但**终盘贴水 $\ge 1.00 \sim 1.08$ 满水** | 欧指狂降，亚盘**浅开一档卡死不升** |
| 【本地策略】**欧亚背离张力 $\Delta_{\text{AH-1X2}}$** | **$\Delta_{\text{AH-1X2}} \le -0.02 \sim -0.08$（亚盘比欧指更硬）** | $\Delta_{\text{AH-1X2}} \ge +0.10$（盘深水高，赔付敞口敞开） | $\Delta_{\text{AH-1X2}} \ge +0.15 \sim +0.30$（严重拒赔） |
| 【本地策略】**首发残差异常度 $Z_{\text{lineup}}$** | **$Z_{\text{lineup}} \ge +2.20$（临盘无视利空强力压水）** | $Z_{\text{lineup}} \le -1.80$（临盘首发揭晓后水位失守） | $Z_{\text{lineup}} \in [-1.50, -0.50]$（亚盘持续滞涨） |
| 【本地策略】**跨机构持续性** | 多机构同向压水并维持至临盘 | 单家突升，其余机构不跟进 | 1X2 和亚盘走势分歧 |
| 【本地策略】**大小球与波胆耦合验证** | 大小球 `2.5/2.75` 低水支撑，`2:0 / 3:0` 波胆紧锁 | 大小球死卡 `2.25` 高水，不支持大胜穿盘 | 大小球压缩，平局波胆 `1:1` 暗降 |
| 【本地策略】**历史可靠性** | 分盘型做样本外校准 | 样本不足时标为缺证 | 分别报告 1X2 与亚盘，避免混算 |
| 【本地策略】**做市商真实底牌与标准裁决** | **利空实为赶筹阻热道具 $\to$ 100% 顺庄锁优势方胜出** | **拉高门槛制造假强派发 $\to$ 反向锁受让方下盘** | **欧指广告引流出货 $\to$ 锁受让方下盘 + 防平** |

---

## 三、落槌与次选防线

- 【本地策略】**胜平负落槌**：100% 站在做市商真金白银设防一侧，坚决单挑或首选**让球优势方独赢**，将公开伤停直接定性为阻热道具；
- 【本地策略】**让球防线**：首选让球方赢盘（让胜/让负穿盘），次选防净胜 1 球（让平）。
- 【本地策略】**CORP 可靠性核验**：有足够同口径的样本外预测时，用 [保序校准](../evaluation/corp-calibration-decomposition.md) 核查概率。单场低水不提供校准频率。
- 【本地策略】**整数盘走水缓冲垫与深盘穿盘弹性**：若逆势封锁在 `-1.00 @ 0.80` 整数一球盘，优势方净胜 1 球即全额退还本金（Push），净胜 $\ge 2$ 球全赢；若逆势升入 `-1.25 / -1.50 @ 0.84`，则表明做市商连 1 球小胜走水都不愿给予，直接防范 2 球以上大胜穿盘。

---

## 四、反证警戒线 (Falsifiers)

- 【本地策略】**临盘防线瓦解证伪**：若临盘平博与皇冠突然退盘降档并将贴水推高至 $\ge 1.00$，说明真实知情资金正在撤离，超额设防证伪。
- 【本地策略】**空心造势反例证伪**：若优势方遭遇毁灭性伤停（如缺阵 $\ge 8$ 人且锋线中轴全灭），做市商虽逆势连跳深盘但**贴水高挂满水或欧指平博滞涨分歧**，属于利用逆向心理的“空心造势出货”，严禁盲目追穿盘。
- 【本地策略】**大小球退档萎缩证伪**：若亚盘虽维持低水但大小球在临盘跌破 `2.25` 球且大球高水，需防范优势方仅以 `1:0` 经济型小胜收场（此时深盘 `-1.25/-1.5` 无法打穿，应退守独赢或让平，参见 [ou-handicap-divergence](ou-handicap-divergence.md)）。
- 【本地策略】**平博欧指滞涨与亚盘孤立低水背离证伪**：若某家商业亚盘表面贴出 `0.82` 低水，但平博欧指去水胜率在临盘 6 小时反而逆势下跌（$\Delta \pi_{\text{pin}} \le -1.5\%$）且平博亚盘维持 `0.98+` 高水，则属商业庄单边诱上假护盘，必须以平博双线真实水位为准。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[head-fake](head-fake.md)、[deep-water-resistance](deep-water-resistance.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^macri_2025_dynamic]: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction。arXiv:2508.05891v1。PDF 第 7–10 页为跨期借力与应用设定。Tables 1–4 见第 12、13、18 页，Tables 5–7 见第 21–22 页。
[^levitt_2004_bookmaker]: Levitt — Why Are Gambling Markets Organised So Differently from Financial Markets?。NBER w9422，2002 年 12 月稿。PDF 第 21 页为条件毛利推算，第 38 页 Table II 为 NFL 竞猜选择份额与赢盘率。
[^winkelmann_2026_anomaly]: Winkelmann, Vienken, Deutscher & Langrock — Betting Against Integrity: Identifying Match-Fixing Through In-Play Market Dynamics。arXiv:2605.30209。PDF 第 11、15、17、19 页 Tables 1–4 为意乙滚球注额统计和模型参数。
