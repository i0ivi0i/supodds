---
type: Playbook
title: 大小球卡口诱空型（进球空间压缩与让平卡位）
description: 【本地策略】亚盘深让与大小球报价空间不协调时，交叉核验净胜球、总进球及胜平负结算，比较一球小胜、平局和大胜等竞争解释。
tags:
- ou-cap
- goal-space
- one-goal-margin
- feng-geometry
- skellam-parity
- bivariate-poisson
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
  at: '2026-11-25T02:38:00Z'
  method: 洲际杯赛实盘赛后归因核对（1场树失手0/1，单次待观察未超3次门槛，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-08T04:36:31Z'
  method: 样本外采纳台账历史回填核对（改写后采纳样本 3 场，累计采纳 6 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-15T02:29:31Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 4 场，累计采纳 7 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-30T01:38:58Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 6 场，累计采纳 9 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-31T03:34:48Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 7 场，累计采纳 10 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
sources:
- id: feng_2017_goals
  resource: https://arxiv.org/abs/1604.03614v5
  title: Feng, Polson & Xu — The Market for English Premier League (EPL) Odds
- id: egidi_2018_poisson_odds
  resource: https://arxiv.org/abs/1802.08848
  title: Egidi, Pauli & Torelli — Combining historical data and bookmakers’ odds in modelling football scores
- id: constantinou_2022_ah_1x2
  resource: https://arxiv.org/abs/2003.09384
  title: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks
- id: hegarty_whelan_2023
  resource: https://mpra.ub.uni-muenchen.de/116925/
  title: 'Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets'
- id: local_bayesian_ledger
  resource: settled observations in data/bayesian_tracker.jsonl
  title: 本地赛前契约卡与贝叶斯样本外台账
  usage_count: 10
  last_modified: '2026-12-30T17:06:10Z'
usage_window:
  from: '2026-11-24T12:18:16Z'
  to: '2026-12-30T17:06:10Z'
not:
- term: 【本地策略】临盘平博与主流主盘大小球同步升档至 2.75/3.0 且大球贴水 <=0.88，仍套用本卡的进球空间压缩解释
  why: 同步升档和大球低水是进球空间上调的反证线索，但不构成单一盘口一票否决。3.0 与 2.75 的结算边界不同：总进球恰为 3 时，3.0 走水；2.75 由 2.5 与 3.0 两注各半组成，大球赢半、小球输半。水位不会改变结算规则。高大球赔率可能反映该报价含水隐含的大球概率较低或高价阻大，不能代替三端核对。
  instead: 【本地策略】将平博与主流主盘同步升档至 2.75/3.0 且大球贴水 <=0.88 记为反证线索；逐一按实际盘口核算总进球 3 球及相邻结果的结算，并与胜平负概率和亚盘净胜球风险三端对质。只把水位作为价格线索，不据此改写盘口结算边界或单独否决其他解释。
- term: 【本地策略】亚盘为半一（-0.75）高水且欧指平赔 >=3.50 高悬，仅凭高平赔就直接单挑闷平或锁定优势方一球小胜
  why: 【本地策略】-0.75 下净胜一球上盘赢半、平局全输；高平赔只是价格信息，不能单独证明平局概率或净胜一球最可能。应比较胜平负三种结果、让球各结算区间和大小球所示的总进球空间。
  instead: 【本地策略】完成胜平负（主胜/平/客胜）、亚盘（全赢/赢半/走水/输半/全输，按盘口适用）及大小球结算三端比较后，若多源证据共同支持优势方净胜一球，才将其列作有条件的首选；同时保留平局、净胜两球以上及受让方不败的反证与风险边界（参见 [asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md) 与 [handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)）。
- term: 【本地策略】未核对总进球预期而在大小球 <=2.25 高水场次盲目博取让胜大穿或 3:1/4:0 大比分波胆
  why: 【本地策略】在已知总进球不超过 2 的条件下，优势方净胜至少 2 球的唯一比分是 2:0。赛前大小球报价并不限制实际总进球。
  instead: 【本地策略】把赛前大小球当作价格与市场预期线索，不视为实际总进球上限；比较胜平负三端、亚盘结算与大小球结算，再按证据列比分候选和反证（参见 [goal-processes-skellam](../features/goal-processes-skellam.md)）。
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

设优势方、受让方进球数为 $G_F,G_U$，总进球为 $T=G_F+G_U$，净胜球为 $D=G_F-G_U$。两队进球为非负整数，因此 $|D|\le T$ 且 $T\equiv D\pmod 2$。**仅在总进球 $T\le2$ 成立的前提下的条件枚举**：在该比分子集里，$D\ge2$ 只对应 `2:0`，$D=1$ 只对应 `1:0`，$D=0$ 对应 `0:0` 或 `1:1`。这是整数比分的条件恒等关系，不要求采用泊松模型，也不表示赛前大小球报价能限制实际总进球。

【本地策略】受进球建模与盘口结算启发，`-0.75/-1.0` 等让球遇到大小球 `2.25/2.5` 且大球高水时，核对小胜、平局与大胜的竞争解释。盘口可提示市场预期，不能直接用作总进球分布的截点。

### 1.2 【假设数值算例】半一搭配小球卡口的分池结算

假设赛果为 `1:0`，分别核算亚盘 `-0.75 @ 1.00`、大小球 `2.25 @ 1.02` 和体彩主让 `-1` 三项。式中 $w$ 为相应账本内的下注份额，$r$ 为净贴水，$O$ 为含本赔率。亚盘拆分见 Constantinou Tables 1–3 及 Hegarty–Whelan 对整盘和四分盘的说明。[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]

$$\Pi_{\text{bookie}}^{\text{OU}}(T=1) = w_{\text{over}} - r_{\text{under}}(1 - w_{\text{over}}), \qquad \Pi_{\text{bookie}}^{\text{AH}}(D=+1 \mid -0.75) = 0.5 (1 - w_{\text{fav}}) - 0.5 r_{\text{fav}} w_{\text{fav}} \tag{3a}$$

$$\Pi_{\text{bookie}}^{\text{Hcap-1X2}}(D=+1) = 1 - O_{\text{hcap-D}} w_{\text{hcap-D}} \tag{3b}$$

- 【假设数值算例】若大球份额 `72%`，小球贴水 `0.86`，则大小球池净收益率为 `47.92%`。
- 【假设数值算例】`-0.75` 上盘赢半，`+0.75` 下盘输半，按式（3a）计算该池净收益。
- 【假设数值算例】若体彩让平报价 `3.25`、让平筹码占 `8%`，则该池净收益率为 `74%`。不同池之间按各池注额加权。

---

## 二、盘赔微观指纹与三盘几何耦合审计表

1. 【本地策略】**三盘张力方程背离（大小球与亚盘三盘共振机位报警）**：
   - 【本地策略】让球达 `-0.75/-1.0/-1.25` 时，把 `2.75–3.0` 大小球作为对照情景。没有固定的让球与大小球换算。
   - 【本地策略】实际大小球盘口仅开 `2.25` 或 `2.5` 球高水（$\ge 1.00$），或澳彩、易胜博、平博在大小球端率先退档降盘（详见 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）；均作为待核对的市场线索，而非实际总进球上限。
2. 【本地策略】**四分盘高水与高平赔共振**：
   - 【本地策略】当亚盘为半/一（`-0.75`）高水、欧指平赔高悬（$\ge 3.50$）、大小球报 `2.25/2.5` 时，分别比较优势方一球小胜、平局、净胜两球以上及受让方得分等解释；这些报价不单独确定比分，三端结算与反证核验见 §三（详见 [handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)）。
3. 【本地策略】核对控球、阵型和领先后是否收缩。Feng 的 Tables 1–2 分别是赛前波胆赔率及净胜球概率，不包含教练风格分层的下半场进球降幅。[^feng_2017_goals]
4. 【本地策略】**跨市场反向撕裂（强升挂满水空壳 vs 大小球拒配合，覆及中盘 `-0.5→-0.75` 与深盘 `|h|≥1.25`）**：
   - 【本地策略】当以下跨盘信号在同一临盘窗口共振时触发高危反向撕裂警报（不限深盘，中盘借伤停/热门题材升档至 `-0.75/-1.0` 同理适用）：① 亚盘跨档向上升盘（如 `-0.5→-0.75` 或 `-1.25→-1.50`）或在相邻两档反复摇水；② 升盘后主流亚盘（`>=5/7` 家）**热门端零低水或极少数低水（`ah_fav_low_water_count==0`），持续悬于满水/超高水（`>=1.02–1.07`）而受让端被全网压死在极低水（`<=0.85`，尤以澳彩 `<=0.80` 压低受让水）**，拒绝杀水护上；③ 同窗口主流大小球拒不配合升盘（冲高如 `2.5` 即被打回 `<=2.25`、`ou_line_shift<=0`，或盘口退档/大球拉升走冷）；④ 欧指热门端反而由商业/零售题材单边压低（`sporttery_scissors_gap>0`、`lead_lag_gap<=0`，如对手多人伤停利空头条）。
   - 【本地策略】**反“紧于公允水”数学幻觉与反负超额洗白守卫**：在低总球（`<=2.25`）与商业降欧组合下，欧指折合半一/深盘 `w_fair` 会被天然抬高，**严禁在 `ah_fav_low_water_count==0` 且受让端被压至 `<=0.85` 极低水时，仅凭 `w_actual < w_fair`（`gap<0`）把全网满水空壳误判为“紧水护主”或套用表 2 形态 A 洗白成“1:0 经济小胜”**；更严禁让负超额的本卡残差树压倒正超额 `HEALTHY` 主树（如 [deep-water-resistance](deep-water-resistance.md)）。按 §1.1 $(T, D)$ 恒等式，升档要求更大净胜球而大小球拒扩总进球空间、亚盘全网压低受让水实为高位派发诱上，严禁以“弱队多人伤停”洗白（详见 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)）。

### 表 1：【本地策略】让球档位与大小球卡口对照

| 亚盘档位 | 大小球参考走势 | 复核动作 |
| :--- | :--- | :--- |
| 【本地策略】`-0.50` | `2.00 @ 0.98` 或 `2.25 @ 1.06` | 对照平赔 `≤3.25` 的本地线索，复核平局与小胜。 |
| 【本地策略】`-0.75` | `2.25 @ 0.96–1.04` 或 `2.5` 退 `2.25` | 结合平赔是否约 `≥3.50`，比较净胜一球或平局。 |
| 【本地策略】`-1.00` | `2.25/2.50 @ 1.02` | 评估净胜一球走水及受让方不败。 |
| 【本地策略】`-1.25/-1.50` | `2.50 @ 1.00` 或由 `2.75` 退至 `2.50` | 复核有限进球空间是否支持净胜至少两球。 |

### 表 2：大小球卡口下三大细分共振形态（`1:0` 经济小胜 vs `0:0/1:1` 闷平冷门）微观鉴别表

| 微观审计指标 | 形态 A：半一高水 + 高平赔的一球小胜候选 | 形态 B：退水 + 低平赔的平局候选 | 形态 C：大球升档与低水的进球空间反证 |
| :--- | :--- | :--- | :--- |
| 【本地策略】**亚盘档位与贴水走势** | `-0.75 @ 0.98 ~ 1.04` 高水阻上（拒升 `-1.0`） | `-0.75` 退 `-0.50 @ 1.02` 或 `-1.0` 挂满水 | `-0.75 / -1.0` 贴水压入 $\le 0.84$ 低水 |
| 【本地策略】**欧指平赔与去水平率 ([de-vigging-oo-epc](../features/de-vigging-oo-epc.md))** | 平赔高悬 $\ge 3.50 \sim 3.80$ 仅是含水报价线索；比较去水平局概率 | 五巨头平赔联手下压 $\le 3.25 \sim 3.35$，仍须核去水概率 | 平赔高企 $\ge 3.90$，同时比较优势方去水胜率及其他两端 |
| 【本地策略】**大小球盘口与贴水结构** | 死卡 `2.25` 中水或 `2.50 @ 1.02` 高水 | **深锁 `2.00 / 2.25` 极小球，大球满水** | **临盘逆势升档至 `2.75 / 3.0 @ 0.85` 低水** |
| 【本地策略】**比分相容性** | 若按低比分情景分析，比较优势方一球小胜和两球小胜 | 检查 `0:0 / 1:1` 相对报价 | 评估总进球上行时净胜一球与净胜多球的竞争 |
| 【本地策略】**Crown 波胆矩阵最小赔付锚** | **`1:0` 波胆独降压死在 `5.20 ~ 6.00` 极低位** | **`0:0` 与 `1:1` 波胆同步收敛至 `6.00 ~ 7.20`** | `2:0 / 2:1 / 3:0` 波胆集体压低设防 |
| 【本地策略】**十步推演胜平负与让球落槌** | 三端对质后，若优势方胜及净胜一球均获支持，再将【优势方胜/让平】列为条件性首选 | 三端对质后，若平局证据更强，纳入【平局】与对应受让结算 | 重新比较三端及净胜球分布；支持优势方穿盘时才将【让胜】列为候选 |

---

## 三、落槌与次选防线

- 【本地策略】**三端比较与让球防线**：不凭单一盘口或水位锁定方向。逐项比较胜平负主胜/平/客胜、让球全赢/赢半/走水/输半/全输及大小球结算；根据独立证据强弱决定首选与次选。若证据冲突，明确反证、风险和未能确认的部分，不强行落成单一路径。
- 【本地策略】**胜平负落槌**：
  - 【本地策略】若欧指平赔高挂（$\ge 3.50$）、平博去水优势方胜率居首且未触发【掩护出货算子】，还须与亚盘净胜球结算、大小球情景及替代解释逐项对质；只有一球小胜证据相对占优时，才将其列为条件性首选（对应让平）。
  - 【本地策略】大小球退盘且平博、必发热门端同步走弱时，将受让方不败纳入比较。深盘从 `-1.50/-1.25` 连退到 `-1.0`、大小球从 `2.75` 升到 `3.0` 时，单独复核受让方的进攻与热门防守。报价方向不直接给出两队进球期望。
  - 【本地策略】若大小球压至 $\le 2.0 / 2.25$ 极小球且欧指平赔同步下压（$\le 3.30$）：严防 `0:0 / 1:1` 闷平冷门（参见 [draw-compression-lock](draw-compression-lock.md)）。
- 【本地策略】**比分参考**：若低比分获得三盘共振支持，可列 `1:0`、`2:0`、`1:1` 或 `0:0` 为候选，再按波胆与首发复核。
- 【本地策略】**体彩 `-1` 让球胜平负比较**：形态 A 只提供待检验线索；结合三端比较后，若净胜一球证据相对占优，可将【让平】列为条件性首选。平赔 `3.30 ~ 3.45` 可作本地复核提示，不自动触发双选；如选择【让平 + 让负】，须核实其覆盖范围、遗漏结果及组合风险。
- 【本地策略】**强升满水空壳 + 大小球拒配合（§二 #4 跨市场反向撕裂）执行约束**：跨盘共振成立时——① **禁止给出让球端穿盘方向（如体彩 `[-1] 让胜` 或外围上盘）**，让球/亚盘优先核验受让下盘防线（如 `[-1] 让负` / 受让 `+0.75/+1.5`）；② **单场 `confidence` 强制封顶「中」**（静态 1X2 共形 `HIGH_CONVICTION` 不得覆盖，禁入稳健 2 串 1）；③ **胜平负 1X2 严禁套用“形态 A 经济小胜”直接保热门，必须把「受让独赢 vs 冷平」与热门平权纳入 `order[0]` 三端对质**——若同时观测到亚洲锐利哨兵（如澳彩欧指受让独赢显著低于欧洲同行 `>=0.70–1.00` 且澳彩亚盘受让端压至 `<=0.80` 极低水、平博临盘上盘继续抬水且商业领跌 `lead_lag_gap<=0`），须重点审视受让方爆冷独赢与冷平两类杀热剧本，不再把高赔受让方一票排除。

---

## 四、反证警戒线 (Falsifiers)

- 【本地策略】**大球破锁反证**：若临盘大小球主流主盘与平博同步升档至 `2.75 / 3.0`，大球水位降至 $\le 0.88$，此为进球空间上调的反证线索。核实同一机构及时序，并与亚盘净胜球风险、胜平负去水概率三端对质；冲突时标明未定，不由该单一水位自动否决其他解释。
- 【本地策略】**亚盘与大小球双线升档共振反证**：若临盘 3 小时内亚盘从 `-0.75` 升入 `-1.00 @ 0.84` 低水，且平博与主流大小球主盘同步从 `2.50` 升至 `2.75 @ 0.86`，记录为净胜球与总进球空间同步上调的反向证据；再与胜平负三端去水概率对质，证据整体支持时才转列 [tiered-defense-mismatch](../playbooks/tiered-defense-mismatch.md) 候选。
- 【本地策略】**超大球对攻解构分流反证**：若亚盘虽挂 `-1.0 / -1.25` 高水，但大小球主盘开在 `3.25 / 3.50`，则“低总进球空间”这一支持条件不足；结合受让方进球能力、胜平负和亚盘结算，比较 [false-favorite-trap](false-favorite-trap.md) 的开放对攻解释。`2:1 / 2:2` 可作相容比分示例，不据盘口单独排除 `1:0 / 0:0`。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[draw-compression-lock](draw-compression-lock.md)、[false-favorite-trap](false-favorite-trap.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^feng_2017_goals]: Feng, Polson & Xu — The Market for English Premier League (EPL) Odds。arXiv:1604.03614v5。PDF 第 4–6 页为 Skellam 过程，第 16、17、19 页为 Tables 1–3。
[^egidi_2018_poisson_odds]: Egidi, Pauli & Torelli — Combining historical data and bookmakers’ odds in modelling football scores。arXiv:1802.08848v1。PDF 第 3–7 页介绍分层模型及赔率信息，第 10–11 页第 3 节给出条件独立 Poisson 比分模型、通过 Skellam 分布将三项赔率映射为隐含进球强度并构造增强数据；第 27 页 Table 3 报告三项赛果平均正确概率。该模型假设不构成本卡比分条件枚举的前提。
[^constantinou_2022_ah_1x2]: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks。arXiv:2003.09384v2。PDF 第 4–5 页 Section 2.2 与 Tables 1–3 说明整球、半球和四分球盘口结算；四分盘拆为相邻盘口的两笔半注。
[^hegarty_whelan_2023]: Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets。MPRA 116925。PDF 第 6–7 页说明整盘结果与 .25/.75 四分盘拆分结算；第 18–19 页列出含退款情形的四分盘概率拆分关系。
