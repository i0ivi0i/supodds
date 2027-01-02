---
type: Playbook
title: 欧亚折合公允均衡与剪刀差反向猎巫破局型（Constantinou 跨市场对齐 & Hegarty 去泡沫回归）
description: 【本地策略】核对平半盘口、欧指公允粗筛区间与零售去水差异，结合盘口时序和胜平负三端评估去泡沫或共识走弱。
tags:
- fair-conversion
- de-bubbling
- sporttery-isolation
- anti-witch-hunt
status: stable
stale_after: '2027-01-23T02:15:40Z'
generated:
  by: antigravity/ce-work
  at: '2026-12-07T10:35:00Z'
verified:
- by: process:okf-v0.2-refactor-audit
  at: '2026-11-15T17:54:50.284Z'
  method: 迁移内容保真、YAML与互链核验；非预测盲测或人工审核
- by: process:post-review-okf-audit
  at: '2026-11-25T02:38:00Z'
  method: 洲际杯赛实盘赛后归因核对（1场树命中1/1，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-11-26T02:05:00Z'
  method: 洲际杯赛实盘赛后归因核对（4场方向命中3/4、1场Noise；1场残差核验，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-11-28T03:37:00Z'
  method: 五大联赛与次级联赛实盘赛后归因核对（5场参与：主树方向命中2/4、2场Noise次选覆、1场临界让位残差，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-09T02:45:47Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 3 场，累计采纳 34 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-14T02:20:35Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 11 场，累计采纳 42 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2027-01-02T02:15:40Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 14 场，累计采纳 45 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
sources:
- id: constantinou_2022_ah_1x2
  resource: https://arxiv.org/abs/2003.09384
  title: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks
- id: hegarty_whelan_2023
  resource: https://mpra.ub.uni-muenchen.de/116925/
  title: 'Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets'
- id: kaunitz_2017_mispricing
  resource: https://arxiv.org/abs/1710.02824
  title: Kaunitz, Zhong & Kreiner — Beating the bookies with their own numbers - and how the online sports betting market is rigged
- id: goto_2026_oo_epc
  resource: https://arxiv.org/abs/2604.17194
  title: 'Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models'
- id: macri_2025_dynamic
  resource: https://arxiv.org/abs/2508.05891
  title: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction
- id: local_bayesian_ledger
  resource: settled observations in data/bayesian_tracker.jsonl
  title: 本地赛前契约卡与贝叶斯样本外台账
  usage_count: 45
  last_modified: '2027-01-01T14:15:29Z'
usage_window:
  from: '2026-11-24T12:18:16Z'
  to: '2027-01-01T14:15:29Z'
not:
- term: 【本地策略】仅凭终盘平手与热门胜率低于 39.5%，或仅凭平半贴水残差 +0.08，判为共识走弱
  why: 【本地策略】仅有 h=0.0 且 π_fav<39.5% 不得触发共识走弱；必须同时核对临盘丢失己方低水优势（w_actual>=w_opp、w_actual>=1.00 或 w_actual>w_fair(0.0)），或确认赛前 24h 内新退至 0.0。早盘已落定 0.0、主水<客水且 w_actual<=w_fair(0.0) 属早盘去泡沫平衡护主。残差 Δ_AH-1X2 = w_actual - w_fair(-0.25) 达到 +0.08 仍只触发报价、去水与结算假设复核，不单独证明弃守；单一机构全周期 delta_p_pin 位移也不能越过跨派系核对。
  instead: 【本地策略】同时核对同一时点主流盘口、平博去水三项概率与同场公允贴水。诊断多机构共识走弱前，先确认：(i) 非体彩 21-book 是否形成主低客高，且欧陆哨兵与交易所必发方向是否同步看弱或反向护主；(ii) 0.0 亚盘是否临盘失去己方低水优势，即 w_actual>=w_opp、w_actual>=1.00 或 w_actual>w_fair(0.0)，或在赛前 24h 内新退档；(iii) delta_w_late 是否来自距最新时间 <=24h 的临盘日内谷点。若早盘已稳定 0.0、主水<客水且 w_actual<=w_fair(0.0)，应保留去泡沫平衡护主解释，不得仅凭早盘退平手或 0.0 盘内低水小幅回弹（仍<0.96且<w_fair(0.0)）踢出第一概率项或强制反锁客胜。
- term: 【本地策略】拿国内体彩被动杀水形成的剪刀差一票否决外围欧亚自洽正路
  why: 【本地策略】体彩封闭池防散户串关穿仓的被动降赔不代表外围做市商出货。
  instead: 【本地策略】把外围亚盘平半、同场公允贴水与去水胜平负三端一并核对；若多端共同支持优势方，才保留其独赢候选。体彩报价单独作为一条证据，不能一票否决其他结果（参见 [crushing-vig-suppression](crushing-vig-suppression.md) 与 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md)）。
- term: 【本地策略】把赛前 5 小时向全网共识均值正常收敛的商业庄赔率微调当成内幕崩盘
  why: 【本地策略】多机构均值提供报价比较基准，单家向均值靠拢也可能只是报价修正。Kaunitz 未给出这里的收敛比例。
  instead: 【本地策略】同时核对平博、主流欧亚方向和临盘持续性。赛前 6 小时是本地观察窗口。参见 [首发动态](../features/lineup-bayesian-dynamics.md)。
- term: 【本地策略】在非 0.0 让球盘中将同步走弱被动抬高 w_fair 误判为紧水去泡沫护主
  why: 【本地策略】优势方去水胜率下移会数学性推高分母外的公允净水，令主流满水或临盘升水机械呈现实水低于公允假象。
  instead: 【本地策略】非 0.0 让球盘若伴随领先池去水走弱与主流满水或临盘升水，排除本树去泡沫保护，唯一转交 [price-over-handicap](price-over-handicap.md) 核对判据并开放三端竞争。
- term: 【本地策略】在平半或半球盘已满足锁平解绑共振（热门低水 0/7 且后台站受让端、配 VA 重叠/平局区间反超或反抽水共识跌破 50%）时，仍仅凭静态 w_actual <= w_fair 强保热门独赢
  why: 【本地策略】平半打平吃上盘半水本就是静态公允水下的做市甜点，半球热门低水 0/7 且多机构反抽水共识跌破 50% 时后台已站受让不败；退化或低超额公允树不得以单点贴水残差反杀高胜率锁平树与 Venn-Abers/Mondrian 双重校准警报。
  instead: '【本地策略】立即退出本树强保热门结论，移交 [draw-compression-lock](draw-compression-lock.md) §三 #1/#3 通道 0/1A/1B 执行前后台自洽与三端对质。'
---

# 战法 10：欧亚折合公允均衡与剪刀差反向猎巫破局型

## 条件树：适用、支持、反证与结论

1. **适用入口**：浅盘公允折算自洽，而零售杀水容易引起反向误判。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#五反证警戒线-falsifiers)检查真实设防、弃守或其他分流；反证成立时沿原文指明的替代解释处理，不继续套用本树。
4. **条件性结论分支**：支持证据完整且原有反证未触发，才进入[落槌与次选防线](#四落槌与次选防线)；保留其中全部例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、做市商精算机理

### 1.1 【本地策略】欧亚公允贴水与零售报价隔离

【论文实证】Constantinou 的 Tables 1–3 描述不同盘口的结算。Hegarty 与 Whelan 的 Table 6 按盘型对照预测和实际频率，其中 `.25` 分组有 29,250 场，半退事件实际频率为 29.26%。[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]

【本地策略】平半上盘 $-0.25$ 的公允净贴水由零期望结算推得：胜球全赢，平局一半走水、一半输，受让方胜全输，因此 $w_{\text{fair}}(-0.25)=(p_{\text{dog}}+0.5p_D)/p_{\text{fav}}$。这里 $p_{\text{fav}},p_D,p_{\text{dog}}$ 须来自同一时点、同一 1X2 市场的去水概率，且 $p_{\text{fav}}>0$；实际贴水 $w_{\text{actual}}$ 指不含返还本金的净赔率。定义 $\Delta_{\text{AH-1X2}}=w_{\text{actual}}-w_{\text{fair}}(-0.25)$。平半与欧指 `[2.03, 2.38]` 是本地粗筛线索，不代替同场完整报价、抽水与实际结算复核。平半结算依 Constantinou 的盘口规则[^constantinou_2022_ah_1x2]；去水方法参见 [OO-EPC](../features/de-vigging-oo-epc.md)。[^goto_2026_oo_epc]

【假设数值算例】外围欧指 `2.05 → 2.25`、亚盘稳在 `-0.25 @ 0.90–0.96`、体彩独赢 `1.80–1.85` 时，先检查外围同期完整三项报价与公允贴水，再比较零售去水报价。报价只能提示竞争解释。

### 1.2 Kaunitz 的多机构基准

【论文方法】历史终盘数据覆盖 32 家机构与 479,440 场。Kaunitz 等对每个结果先求机构含本赔率的算术均值再取倒数，筛选式为 $\max(\Omega)>1/(1/\operatorname{mean}(\Omega)-0.05)$。见 PDF 第 6–9 页式（1）至（7）。[^kaunitz_2017_mispricing]

【本地策略】受多机构比较启发，同一时点核对各机构方向、离群与离散度。本文用去水概率计算离散度，因此使用本地口径。

### 1.3 去泡沫（De-bubbling）与多机构共识崩塌（Consensus Collapse）的定量分界判据

【本地策略】受 Macrì-Demartino 等的跨期比较方法启发，同时检查赛前时序、同场公允贴水与多机构持续性。以下阈值均为本地复核线索，不是论文结论或赛果定理。[^macri_2025_dynamic]

$$
\text{Regime}(t_{\text{latest}})=\begin{cases}
\text{去泡沫／恢复线索}, & h=-0.25,\; \Delta_{\text{AH-1X2}}\le +0.05,\; \pi_{\text{fav}}^*\ge 40.0\%\text{且居首}\\
\text{早盘去泡沫／平衡护主}, & h=0.0\text{且早盘定盘，无临盘失低水或新退档},\\
& w_{\text{actual}}<w_{\text{opp}},\; w_{\text{actual}}\le w_{\text{fair}}(0.0),\; \text{去水主胜概率居首}\\
\text{共识走弱候选}, & h=0.0,\quad \left[\begin{aligned}&\text{临盘 }(w_{\text{actual}}\ge w_{\text{opp}}\ \lor\ w_{\text{actual}}\ge1.00\ \lor\ w_{\text{actual}}>w_{\text{fair}}(0.0))\\&\text{或赛前 24 小时内由 }-0.25\text{ 新退至 }0.0\end{aligned}\right],\\
& \pi_{\text{fav}}^*<39.5\%,\; O_{\text{1X2}}^{\text{Pin}}>2.50\\
\text{未判定}, & \text{其余组合或关键数据缺失}
\end{cases} \tag{3}
$$

【本地策略】式（3）中的去泡沫支持余量 `+0.05` 是本地筛查线，贴水残差 `+0.08` 是进一步复核提示，两者不是相互替代的裁决阈值；`+0.05 < Δ_AH-1X2 < +0.08` 明确归入未判定。仅有 `h=0.0` 与 `π_fav^*<39.5%` 仍不足以进入共识走弱分支，必须同时满足临盘失低水（`w_actual≥w_opp`、`w_actual≥1.00` 或 `w_actual>w_fair(0.0)`）或赛前 `24h` 内新退档，并核对 $O_{\text{1X2}}^{\text{Pin}}>2.50$。早盘平手稳守主低水、`w_actual≤w_fair(0.0)` 且主胜居首，归入去泡沫／平衡护主；早盘退平手或 `0.0` 盘内低水小幅回弹但仍 `<0.96` 且 `<w_fair(0.0)`，不得单独踢出第一概率项或强制反锁客胜。残差达到或超过 `+0.08` 时仍须复核公允值、来源与结算，完成三端对质。

【本地策略】失低水指临盘己方净贴水满足 $w_{\text{actual}}\ge w_{\text{opp}}$、$w_{\text{actual}}\ge1.00$ 或 $w_{\text{actual}}>w_{\text{fair}}(0.0)$。新退档指开球前 24 小时内由 `-0.25` 新退至 `0.0`，即使低水暂未丢失也纳入复核。早盘护主用亚盘主低客高家数（约 `5/7` 为观察线索）、非体彩主低客高的覆盖程度及主胜去水概率居首交叉验证。平手参考区间 `36%–40%` 用于核对定价，概率本身不决定是否弃守。

【本地策略】单一机构全周期 `delta_p_pin` 位移（尤其赛前早期去泡沫日）不得覆盖跨派系核对。诊断前逐项确认：(i) 非体彩 21-book 的主低客高是否成立，且欧陆哨兵与交易所必发方向是否同步看弱或反向护主；(ii) `0.0` 亚盘水位是否确实朝该侧不利地移动，或仍低于 `w_{\text{fair}}(0.0)` 并护该侧；(iii) `delta_w_late` 是否来自距最新时间 `<=24h` 的临盘日内谷点，而非陈旧的跨日谷点。

【本地策略】主流恢复或坚守平半、平博去水胜率约 `≥40.0%` 且居首、贴水接近同场公允值（且未触发 `not: #4`），支持去泡沫或临盘恢复解释。约 `5/7` 家补档只作观察线索，须结合胜平负、亚盘与大小球核对。盘口与概率不相配或关键证据缺失时，保留未判定。

【假设数值算例】取优势方胜、平、受让方胜为 `40% / 28% / 32%`，同场平半公允贴水为 `1.15`。实际水位 `1.05–1.12` 在这个算例中低于公允值。

---

## 二、盘赔微观指纹

1. 【本地策略】**欧亚高度自洽**：
   - 【本地策略】主流亚盘稳守 `-0.25`（平半）中水（`0.88 ~ 0.96`），未退平手、未挂满水；
   - 【本地策略】立博、威廉、皇冠、平博欧指落在 `2.15 ~ 2.28` 之间，可作平半中水的本地粗筛场景；去水热门胜率需至少约 `40.0%` 且居三项第一，之后再核对公允贴水。
2. 【本地策略】**体彩隔离原则**：
   - 【本地策略】体彩单边低赔仅反映国内散户追热导致的被动削水（Defensive Margin Cut），不改变外围欧亚自洽的真实实力护航。

---

## 三、精算矩阵与实证对照表

### 3.1 【本地策略】浅盘平半的公允去泡沫、共识走弱与欧亚背离

| 核心审计维度 | 态 A：欧亚公允去泡沫（De-bubbling 战法 10） | 态 B：双线共振共识崩塌（Multi-Book Liquidation） | 态 C：欧指低开亚盘拒赔（Euro-AH Divergence 战法 03） |
| :--- | :--- | :--- | :--- |
| 【本地策略】**外围亚盘主盘 ($h, w_S$)** | 稳守 `-0.25` 中水（$0.88 \sim 0.96$），或早盘已定 `0.0` 且主水低于客水、不高于公允水 | 终盘 `0.0` 且临盘失低水（主水 `>=` 客水、`>=1.00` 或高于公允水），或赛前 `24h` 内由 `-0.25` 新退至 `0.0` | 死卡 `-0.25` 满水（$\ge 1.02$）拒绝升 `-0.5` |
| 【本地策略】**平博与主流欧指轨迹** | 平半回升可参考 `2.05` 至 `2.18–2.28`。早盘平手稳守主低水时，核对去水主胜仍居首 | `π_fav^*<39.5%` 且核对 $O_{\text{1X2}}^{\text{Pin}}>2.50$，并满足上行盘口条件 | 商业庄单边压至 `1.85 \sim 1.95`（伪装半球盘） |
| 【本地策略】**跨机构离散度 $\sigma_i$ 与 $ah\_euro\_gap$** | **$\sigma_i < 0.8\%$（本地高度共识线索）**，$\lvert ah\_euro\_gap \rvert \le 1.2\%$ | 离散度扩大仅提示复核，按式（3）及跨派系方向共同评估 | **$\lvert ah\_euro\_gap \rvert > 3.0\%$**（欧指虚高胜率线索） |
| 【本地策略】**平手状态、单家位移与时效审计** | 核对亚盘及非体彩主低客高。平手盘内主水微幅回弹后仍 `<0.96` 且低于公允水时，保留护主解释 | 单家 `delta_p_pin` 不替代非体彩主低客高、欧陆哨兵与必发方向核验。使用 `delta_w_late` 时核对谷点距最新报价 `<=24h` | 核对跨派系方向、实盘与公允水及谷点时效，再评估欧亚是否背离 |
| 【本地策略】**国内体彩 剪刀差定性** | 体彩杀至 `1.82` 属封闭池防串关自保，**物理隔离忽略** | 外围与体彩同步上调弃守，全市场看衰 | 体彩配合商业庄低开引流，掩护外围亚盘出货 |
| 【本地策略】**十步推演标准落槌** | 三端对质后，若证据一致则保留优势方候选；早盘平手低水护主不得仅因退平手或盘内回水降为反向结论 | 只有 `0.0` 同时失去己方低水优势或 `24h` 内新退档，且概率、欧指和跨派系证据共同支持时，才把受让方不败列为竞争候选 | 把受让方及平局列入竞争解释，与胜平负概率、亚盘结算和大小球共同裁决 |

### 3.2 【论文实证】Kaunitz 四阶段 Table 1（PDF 第 21 页）[^kaunitz_2017_mispricing]

| 阶段 | 注数 | 命中率 | 原表回报率 | 原表净收益（美元） |
| :--- | ---: | ---: | ---: | ---: |
| 历史终盘 | 56,435 | 44.4% | 3.5% | 98,865 |
| 连续赔率，赛前 1–5 小时 | 6,994 | 47.6% | 9.9% | 34,932 |
| 模拟下注 | 407 | 44.5% | 5.5% | 1,128.5 |
| 真实下注 | 265 | 47.2% | 8.5% | 957.5 |

【本地策略】真实下注一行按原表照录。若按 PDF 第 15 页所述每笔 50 美元和 265 笔反算，净收益 957.5 美元对应约 7.23%。正文与表格还有精度及时间描述差异。详见 [原表核对](../evaluation/kaunitz-2017-mandadapu-2024-tables.md)。

---

## 四、落槌与次选防线

- 【本地策略】**胜平负三端对质**：比较热门胜、平局与受让方胜的同源去水概率，再与平半公允贴水、盘口时序及大小球交叉核验。只有多端证据共同支持时才把优势方独赢列为有条件首选；保留对平局或受让方的反证与风险边界（参见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) 与 [bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)）；
- 【本地策略】**让球防线**：若体彩让球盘让球方门槛过高，让球列配受让方让平/让胜对冲净胜 1 球。

---

## 五、反证警戒线 (Falsifiers)

- 【本地策略】**共识走弱与临盘补档反证**：主流终盘为 `0.0`、平博去水热门胜率 `<39.5%` 且欧指 `>2.50` 仍不足以构成共识走弱候选；还须核实临盘失低水（`w_actual>=w_opp`、`w_actual>=1.00` 或 `w_actual>w_fair(0.0)`）或赛前 `24h` 内新退档，并与受让方和平局概率、大小球及机构一致性对质。若临盘约 6 小时内至少 `5/7` 家补档升回 `-0.25`，且热门概率 `≥40.0%` 并居首、同场贴水不高于公允值，则补档构成反向证据；早盘平手主低水且 `w_actual<=w_fair(0.0)` 时，早期退平手或盘内低水回弹本身不是弃守证据。
- 【本地策略】**受让方概率主权夺权证伪**：受让方独赢临盘实质降赔且去水概率反超平局时，按 [draw-compression-lock](draw-compression-lock.md) 的体制 B 核对亚盘失低水与其余条件，再评估受让方独赢。
- 【本地策略】**贴水与初盘结构反证线索**：若平半实盘相对同场公允贴水的残差 $\Delta_{\text{AH-1X2}}\ge+0.08$，该数值只触发复核；按 [price-over-handicap](price-over-handicap.md) 核验欧指、亚盘和大小球，不能单独推出弃守。初盘为平手、受让方低水而后升平半满水并伴随极小球时，作为受让方走强的竞争解释；需再比较同源三项概率和净胜球结算。相反，早盘退平手后临盘补档且贴水不高于同场公允值，是恢复防守的反向证据，不自动证明优势方胜出。
- 【本地策略】**单家位移与跨派系时效证伪**：单一机构全周期 `delta_p_pin` 位移，尤其赛前早期去泡沫日，不得覆盖跨派系核对，也不得单独诊断多机构共识走弱。诊断前必须核对：(i) 非体彩 21-book 主低客高是否成立，且欧陆哨兵与交易所必发方向是否同步看弱或反向护主；(ii) `0.0` 亚盘水位是否朝该侧不利地移动，或仍低于 `w_{\text{fair}}(0.0)` 并护该侧；(iii) `delta_w_late` 是否来自距最新时间 `<=24h` 的临盘日内谷点，而非陈旧跨日谷点。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[draw-compression-lock](draw-compression-lock.md)、[crushing-vig-suppression](crushing-vig-suppression.md)。

---

## 六、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^constantinou_2022_ah_1x2]: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks。arXiv:2003.09384v2。PDF 第 4–5 页 Tables 1–3 为亚盘整球、半球、四分球的结算。
[^hegarty_whelan_2023]: Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets。MPRA 116925。PDF 第 15、28 页 Tables 3、7 为期望与实际亏损率，第 18–19 页为亚盘识别与拆分，第 27 页 Table 6 为盘型分组。
[^kaunitz_2017_mispricing]: Kaunitz, Zhong & Kreiner — Beating the bookies with their own numbers - and how the online sports betting market is rigged。arXiv:1710.02824v2。PDF 第 6–9 页为共识基准与筛选式，第 11–17 页为回测及实盘叙述，第 21 页为 Table 1。
[^goto_2026_oo_epc]: Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models。arXiv:2604.17194v1。PDF 第 5 页为 Algorithm 5 与 Proposition 3，第 8–9 页为 Tables 1–4 与 Figure 1。
[^macri_2025_dynamic]: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction。arXiv:2508.05891v1。PDF 第 7–10 页为跨期借力与应用设定。Tables 1–4 见第 12、13、18 页，Tables 5–7 见第 21–22 页。
