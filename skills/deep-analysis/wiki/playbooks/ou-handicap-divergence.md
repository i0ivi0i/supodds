---
type: Playbook
title: 大小球卡口诱空型（进球空间压缩与让平卡位）
description: 【本地策略】亚盘深让营造大胜氛围，但大小球死卡 2.25/2.5 满水或退盘限制总进球上限，精准锁死 1:0 极窄小胜（让平）或闷平冷门。
tags:
  - ou-cap
  - goal-space
  - one-goal-margin
  - feng-geometry
  - skellam-parity
  - bivariate-poisson
status: stable
generated: {by: "codex/wiki-provenance-repair", at: "2026-11-21T17:42:59Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: feng_2017_goals
    resource: https://arxiv.org/abs/1604.03614v5
    title: "Feng, Polson & Xu — The Market for English Premier League (EPL) Odds"
  - id: egidi_2018_poisson_odds
    resource: https://arxiv.org/abs/1802.08848
    title: "Egidi, Pauli & Torelli — Combining historical data and bookmakers’ odds in modelling football scores"
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2003.09384
    title: "Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-10T06:00:00Z"
not:
  - term: 【本地策略】临盘大小球平博与主流主盘同步升档至 2.75/3.0 且大球贴水压入 <=0.88 中低水（注意：严禁把多盘口表或大小球报价时序中大球 >=1.02~1.05 超高满水、小球 <=0.83 低水的 3.0 球记录当成真升档打开进球空间！）
    why: 【本地策略】唯有平博主盘真实升档且大球 <=0.88 低水才代表打开进球上限；若平博/188Bet/易胜博主盘从 3.0 退守 2.75，而皇冠/Bet365在大小球报价时序临盘虽切回 3.0 球但大球高挂 >=1.04 超高满水、小球压死在 <=0.83 低水，这在精算定价上属于“四分之一球换档挂满水拒赔3球以上、实质压死小球（等效仍为 2.75 且封死大胜穿盘空间）”！
    instead: "【本地策略】先以平博主盘升降方向及 3.0 盘口大球贴水是否 <=0.90 验明真伪；凡 3.0 球大球贴水 >=1.02 满水且平博死守 2.75，一律定性为阻大护小（压制热门方进球期望），严禁误读为大小球升回 3.0 打开穿盘空间。"
  - term: 【本地策略】亚盘为半一（-0.75 半退本）高水且欧指平赔 >=3.50 高悬但直接单挑闷平
    why: 【本地策略】半一盘打平全输而净胜1球赢半，高平赔排斥真平局时做市商锁死的是 1:0 经济型小胜（让平）而非 0:0 闷平。
    instead: "【本地策略】胜平负首选优势方 1 球小胜，让球盘锁定让平（参见 [03-asian-handicap-and-euro-mapping](../features/asian-handicap-euro-mapping.md) 与 [04-handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)）。"
  - term: 【本地策略】未核对总进球预期而在大小球 <=2.25 高水场次盲目博取让胜大穿或 3:1/4:0 大比分波胆
    why: 【本地策略】在已知总进球不超过 2 的条件下，优势方净胜至少 2 球的唯一比分是 2:0。赛前大小球报价并不限制实际总进球。
    instead: "【本地策略】严格服从大小球卡口约束，锁死 1:0 让平或受让方 +1 防线（参见 [08-dynamic-goal-processes-and-skellam-coupling](../features/goal-processes-skellam.md)）。"
---

# 战法 06：大小球卡口诱空型（进球空间压缩与让平卡位）

## 条件树：适用、支持、反证与结论

1. **适用入口**：让球深度与总进球空间不相容。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹与三盘几何耦合审计表)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#四反证警戒线-falsifiers)检查真实设防、弃守或其他分流；反证成立时沿原文指明的替代解释处理，不继续套用本树。
4. **条件性结论分支**：支持证据完整且原有反证未触发，才进入[落槌与次选防线](#三落槌与次选防线)；保留其中全部例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、做市商精算机理与 $(T, D)$ 几何相容性定理

【论文方法】Feng 等用 Skellam 过程表达净胜球并拟合英超赔率。Egidi 等通过层级模型结合历史赛果和博彩公司赔率。[^feng_2017_goals][^egidi_2018_poisson_odds]

### 1.1 比分的总进球与净胜球恒等式

设优势方、受让方进球数为 $G_F,G_U$，总进球为 $T=G_F+G_U$，净胜球为 $D=G_F-G_U$。两队进球为非负整数，因此 $|D|\le T$ 且 $T\equiv D\pmod 2$。在给定 $T\le2$ 的比分子集里，$D\ge2$ 只对应 `2:0`，$D=1$ 只对应 `1:0`，$D=0$ 对应 `0:0` 或 `1:1`。这一事实不要求采用泊松模型。

【本地策略】受进球建模与盘口结算启发，`-0.75/-1.0` 等让球遇到大小球 `2.25/2.5` 且大球高水时，核对小胜、平局与大胜的竞争解释。盘口可提示市场预期，不能直接用作总进球分布的截点。

### 1.2 【假设数值算例】半一搭配小球卡口的分池结算

假设赛果为 `1:0`，分别核算亚盘 `-0.75 @ 1.00`、大小球 `2.25 @ 1.02` 和体彩主让 `-1` 三项。式中 $w$ 为相应账本内的下注份额，$r$ 为净贴水，$O$ 为含本赔率。亚盘拆分见 Constantinou Tables 1–3。[^constantinou_2022_ah_1x2]

$$\Pi_{\text{bookie}}^{\text{OU}}(T=1) = w_{\text{over}} - r_{\text{under}}(1 - w_{\text{over}}), \qquad \Pi_{\text{bookie}}^{\text{AH}}(D=+1 \mid -0.75) = 0.5 (1 - w_{\text{fav}}) - 0.5 r_{\text{fav}} w_{\text{fav}} \tag{3a}$$

$$\Pi_{\text{bookie}}^{\text{Hcap-1X2}}(D=+1) = 1 - O_{\text{hcap-D}} w_{\text{hcap-D}} \tag{3b}$$

- 【假设数值算例】若大球份额 `72%`，小球贴水 `0.86`，则大小球池净收益率为 `47.92%`。
- 【假设数值算例】`-0.75` 上盘赢半，`+0.75` 下盘输半，按式（3a）计算该池净收益。
- 【假设数值算例】若体彩让平报价 `3.25`、让平筹码占 `8%`，则该池净收益率为 `74%`。不同池之间按各池注额加权。

---

## 二、盘赔微观指纹与三盘几何耦合审计表

1. 【本地策略】**三盘张力方程背离（大小球与亚盘三盘共振机位报警）**：
   - 【本地策略】让球达 `-0.75/-1.0/-1.25` 时，把 `2.75–3.0` 大小球作为对照情景。没有固定的让球与大小球换算。
   - 【本地策略】实际大小球盘口仅开 `2.25` 或 `2.5` 球高水（$\ge 1.00$），或澳彩、易胜博、平博在大小球端率先退档降盘（详见 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）。
2. 【本地策略】**四分盘高水与高平赔共振**：
   - 【本地策略】当亚盘为半/一（`-0.75`）高水阻上、欧指平赔高悬（$\ge 3.50$ 排斥真平局），而大小球卡死 `2.25/2.5` 时，物理落点高度收敛于优势方 `1:0` 经济型小胜（即体彩让球盘的**让平**，详见 [handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)）。
3. 【本地策略】核对控球、阵型和领先后是否收缩。Feng 的 Tables 1–2 分别是赛前波胆赔率及净胜球概率，不包含教练风格分层的下半场进球降幅。[^feng_2017_goals]

### 表 1：【本地策略】让球档位与大小球卡口对照

| 亚盘档位 | 大小球参考走势 | 复核动作 |
| :--- | :--- | :--- |
| 【本地策略】`-0.50` | `2.00 @ 0.98` 或 `2.25 @ 1.06` | 对照平赔 `≤3.25` 的本地线索，复核平局与小胜。 |
| 【本地策略】`-0.75` | `2.25 @ 0.96–1.04` 或 `2.5` 退 `2.25` | 结合平赔是否约 `≥3.50`，比较净胜一球或平局。 |
| 【本地策略】`-1.00` | `2.25/2.50 @ 1.02` | 评估净胜一球走水及受让方不败。 |
| 【本地策略】`-1.25/-1.50` | `2.50 @ 1.00` 或由 `2.75` 退至 `2.50` | 复核有限进球空间是否支持净胜至少两球。 |

### 表 2：大小球卡口下三大细分共振形态（`1:0` 经济小胜 vs `0:0/1:1` 闷平冷门）微观鉴别表

| 微观审计指标 | 形态 A：半一高水 + 高平赔锁 `1:0` 让平型 | 形态 B：深盘退水 + 低平赔锁 `0:0/1:1` 闷平型 | 形态 C（反证）：临盘大球破锁真穿盘型 |
| :--- | :--- | :--- | :--- |
| 【本地策略】**亚盘档位与贴水走势** | `-0.75 @ 0.98 ~ 1.04` 高水阻上（拒升 `-1.0`） | `-0.75` 退 `-0.50 @ 1.02` 或 `-1.0` 挂满水 | `-0.75 / -1.0` 贴水压入 $\le 0.84$ 低水 |
| 【本地策略】**欧指平赔与去水平率 ([01-de-vigging](../features/de-vigging-oo-epc.md))** | **平赔高悬 $\ge 3.50 \sim 3.80$（排斥真平局）** | **五巨头平赔联手下压 $\le 3.25 \sim 3.35$** | 平赔高企 $\ge 3.90$，优势方去水胜率 $\ge 66\%$ |
| 【本地策略】**大小球盘口与贴水结构** | 死卡 `2.25` 中水或 `2.50 @ 1.02` 高水 | **深锁 `2.00 / 2.25` 极小球，大球满水** | **临盘逆势升档至 `2.75 / 3.0 @ 0.85` 低水** |
| 【本地策略】**比分相容性** | 若按低比分情景分析，比较优势方一球小胜和两球小胜 | 检查 `0:0 / 1:1` 相对报价 | 评估总进球上行时净胜一球与净胜多球的竞争 |
| 【本地策略】**Crown 波胆矩阵最小赔付锚** | **`1:0` 波胆独降压死在 `5.20 ~ 6.00` 极低位** | **`0:0` 与 `1:1` 波胆同步收敛至 `6.00 ~ 7.20`** | `2:0 / 2:1 / 3:0` 波胆集体压低设防 |
| 【本地策略】**十步推演胜平负与让球落槌** | **胜平负锁【优势方胜】，让球精准锁【让平】** | **胜平负防【平局】，让球锁【受让方 +1 赢盘】** | **卡口诱空证伪 $\to$ 顺庄锁【让胜穿盘】** |

---

## 三、落槌与次选防线

- 【本地策略】**让球防线**：严禁盲目单挑深盘让胜穿盘！首选锁定**净胜 1 球（让平）**或受让方下盘保护；
- 【本地策略】**胜平负落槌**：
  - 【本地策略】若欧指平赔高挂（$\ge 3.50$）、平博去水胜率稳居榜首**且未触发【掩护出货算子】**：首选**优势方 1 球小胜**（对应让平）；
  - 【本地策略】大小球退盘且平博、必发热门端同步走弱时，将受让方不败纳入比较。深盘从 `-1.50/-1.25` 连退到 `-1.0`、大小球从 `2.75` 升到 `3.0` 时，单独复核受让方的进攻与热门防守。报价方向不直接给出两队进球期望。
  - 【本地策略】若大小球压至 $\le 2.0 / 2.25$ 极小球且欧指平赔同步下压（$\le 3.30$）：严防 `0:0 / 1:1` 闷平冷门（参见 [draw-compression-lock](draw-compression-lock.md)）。
- 【本地策略】**比分参考**：若低比分获得三盘共振支持，可列 `1:0`、`2:0`、`1:1` 或 `0:0` 为候选，再按波胆与首发复核。
- 【本地策略】**让平与受让 `+1` 组合双保险**：在体彩 `-1` 让球胜平负玩法中，当形态 A（半一高水 + 高平赔 + 2.25 卡口）确立时，直接锁定【让平】为主推锚点；若平赔处于 `3.30 ~ 3.45` 临界区，则采用【让平 + 让负】双选全包 $D \le +1$ 的全部概率空间。

---

## 四、反证警戒线 (Falsifiers)

- 【本地策略】**大球破锁证伪**：若临盘大小球逆势升档至 `2.75 / 3.0` 球且大球水位滑落至 $\le 0.88$ 中低水，表示该大小球盘口向高档或低大球水位移动，卡口诱空假设立即证伪。
- 【本地策略】**亚盘与大小球双线升档共振证伪**：若临盘 3 小时内亚盘从 `-0.75` 升入 `-1.00 @ 0.84` 低水，且大小球同步从 `2.50` 升至 `2.75 @ 0.86`，代表做市商在总进球 $T$ 与净胜球 $D$ 双维度同步上调优势方进攻上限，此时应果断切换至 [tiered-defense-mismatch](tiered-defense-mismatch.md) 顺庄正路。
- 【本地策略】**超大球对攻解构分流证伪**：若亚盘虽挂 `-1.0 / -1.25` 高水，但大小球并非卡在 `2.25` 小球，而是逆势高开在 `3.25 / 3.50` 超大球盘口，则不属于“进球空间压缩卡口”，而是属于 [false-favorite-trap](false-favorite-trap.md) 的“开放对攻释放受让方进球解构穿盘”，此时比分应防 `2:1 / 2:2` 而非 `1:0 / 0:0`。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[draw-compression-lock](draw-compression-lock.md)、[false-favorite-trap](false-favorite-trap.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^feng_2017_goals]: Feng, Polson & Xu — The Market for English Premier League (EPL) Odds。arXiv:1604.03614v5。PDF 第 4–6 页为 Skellam 过程，第 16、17、19 页为 Tables 1–3。
[^egidi_2018_poisson_odds]: Egidi, Pauli & Torelli — Combining historical data and bookmakers’ odds in modelling football scores。arXiv:1802.08848v1。PDF 第 3–7 页为分层建模与赔率信息的使用，第 27 页 Table 3 为三项赛果的平均正确概率。
[^constantinou_2022_ah_1x2]: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks。arXiv:2003.09384v2。PDF 第 4–5 页 Tables 1–3 为亚盘整球、半球、四分球的结算。
