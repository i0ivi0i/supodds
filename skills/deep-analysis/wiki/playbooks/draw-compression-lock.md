---
type: Playbook
title: 浅盘平半真防锁平型（抽水最大化与双态概率主权）
description: 【本地策略】均势对决中亚盘退守或死卡平半（-0.25）且五巨头压低平赔（<=3.35）、平博去水平率达到27.5%时，作为平局风险候选；须核算动态公允水并完成胜平负三端对质。
tags:
- quarter-ball
- draw-lock
- big-five-draw
- probability-dominance
- oo-epc
- skellam-zero-mass
status: stable
stale_after: '2027-01-23T02:15:40Z'
generated:
  by: antigravity/ce-work
  at: '2026-12-14T12:44:00Z'
verified:
- by: process:okf-v0.2-refactor-audit
  at: '2026-11-15T17:54:50.284Z'
  method: 迁移内容保真、YAML与互链核验；非预测盲测或人工审核
- by: process:post-review-okf-audit
  at: '2026-11-28T03:37:00Z'
  method: 五大联赛实盘赛后归因核对（1场满锁平共振残差胜出命中1/1，machine-confirmed，非人工审核）
- by: human:i0ivi0i
  at: '2026-12-10T03:50:07Z'
  method: 人工审批并签署盲测与全仓Walk-Forward零回归回执（冻结样本 3 场，delta_brier=0.000000，delta_log_loss=0.000000，human-reviewed）
- by: process:post-review-okf-audit
  at: '2026-12-29T02:00:45Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 3 场，累计采纳 11 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-30T01:38:58Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 5 场，累计采纳 13 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-31T03:34:48Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 6 场，累计采纳 14 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2027-01-02T02:15:40Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 9 场，累计采纳 17 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
sources:
- id: constantinou_2022_ah_1x2
  resource: https://arxiv.org/abs/2003.09384
  title: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks
- id: levitt_2004_bookmaker
  resource: https://www.nber.org/papers/w9422
  title: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER Working Paper 9422, December 2002)
- id: goto_2026_oo_epc
  resource: https://arxiv.org/abs/2604.17194
  title: 'Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models'
- id: hegarty_whelan_2023
  resource: https://mpra.ub.uni-muenchen.de/116925/
  title: 'Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets'
- id: egidi_2018_poisson_odds
  resource: https://arxiv.org/abs/1802.08848
  title: Egidi, Pauli & Torelli — Combining historical data and bookmakers’ odds in modelling football scores
- id: andrikogiannopoulou_2011_bias
  resource: https://crete.aueb.gr/2012/papers/papers%20more%20recent/Andrikogiannopoulou.pdf
  title: Andrikogiannopoulou & Papakonstantinou — Market Efficiency and Behavioral Biases in the Sports Betting Market
- id: local_bayesian_ledger
  resource: settled observations in data/bayesian_tracker.jsonl
  title: 本地赛前契约卡与贝叶斯样本外台账
  usage_count: 17
  last_modified: '2027-01-01T17:24:29Z'
usage_window:
  from: '2026-11-27T14:12:01Z'
  to: '2027-01-01T17:24:29Z'
not:
- term: 【本地策略】让球方 OO-EPC 去水胜率稳居全场第一（>=40.5%）、亚盘稳守或由平手升入 -0.25 且实盘贴水符合本文落槌段的动态公允值（|w_actual - w_fair(-0.25)| <= 0.05），受让方未获 >=0.25 断崖暴砸（但若触发下方「双向护平共振解绑」或「三引擎联席共识解绑」则豁免本条禁平封锁）
  why: 【假设数值算例】让球胜、平、受让胜取 41.5%、28.0%、30.5%，则平半公允贴水为 (0.305 + 0.5 × 0.28) / 0.415 ≈ 1.072。常规下实盘贴水贴近公允值不能单判弃守；但当①饵侧成立（热门高水拒护/崩退，或浅盘死卡 0.0/-0.25 不升盘）且护平侧共振（平赔多家压低 <=3.30 或平局去水实质上升 + 小球护持或体彩剪刀差），或②浅盘未升档满足三引擎联席共识（`CALIBRATED_DRAW_CONSENSUS`：n_cal>=50、VA 平局严格反超第一、Mondrian 预警、cold_bucket==false 且本卡为唯一 HEALTHY 且 beats_market_favorite==true 主树、热门无健康正向战法，且通过平赔真空/开放大球/浅盘强护热门三道挡板），或③**极致小球浅盘锁平豁免**（浅盘 `|h|<=0.25` 即使由 `0.0` 升 `-0.25` 挂低水，只要同时出现 `ou_line<=2.0` 且 `ou_line_shift<0` 主动退至极致小球 + 五巨头平赔 `<=3.15` 且平局全周期/近 3h 双涨 [`delta_p_draw_full>=+0.01 & delta_p_draw_3h>0`] + 近 3h 热门停滞转弱 [`delta_p_fav_3h<0`] + VA 翻平 `va_top1_reversal==true` 与 Mondrian 预警），或④**平手 `0.0` 大小球截面压小锁平共振**（亚盘死锁 `0.0` 平手不升让球 + 市场均势热门去水 `<42%` + 全网大小球截面大减绝对小水差压小 [`ou_water_cooling>=0.12 & ou_under_water<=0.85`，属同盘同刻 `大水-小水` 现价截面差，独立于同档末段时序回暖]，不限静态大球盘口与平博高平赔掩护 + 存在体彩负剪刀差 `<= -2pp` / 欧指平局走强 / 尖锐领先池背离 `lead_lag_gap<0` 之一佐证）时，严禁再以静态公允水、静态大球线或高平赔掩护锁死窄优热门首选。
  instead: '【本地策略】常规未满上述解绑时，将去水概率排序与公允贴水纳入三端对质（参见 [multi-book-consensus-collapse](multi-book-consensus-collapse.md)）；一旦满足双向护平共振（`DRAW_PROTECTION_RESONANCE`）或三引擎联席共识（`CALIBRATED_DRAW_CONSENSUS`），直接豁免本条封锁并按 §三 #1 由大模型综合裁决首选【平】、热门退次选。'
- term: 【本地策略】欧洲五巨头平赔临盘全线反弹 >=3.50（平博去水平率 <23%）且亚盘升回 -0.5 半球低水生死盘（无退本）
  why: 【本地策略】做市商撤回平半输半缓冲池并压低生死盘贴水，锁平吃半水前提已瓦解。
  instead: 【本地策略】将半球生死盘真实设防列入竞争解释，经三端对质后评估优势方独赢（参见 [handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md) 与 [tiered-defense-mismatch](tiered-defense-mismatch.md)）。
- term: 【本地策略】受让方独赢获平博/澳彩断崖暴砸且受让方 OO-EPC 去水胜率高于平局去水概率
  why: 【本地策略】报价方向支持受让方独赢这一竞争解释。是否强于平局取决于三端对质。
  instead: 【本地策略】经三端对质，若证据相对占优，可将受让方独赢列为首选候选、平局列为次选候选（参见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) 去水胜率主权与 [bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)）。
- term: 【本地策略】浅盘平手（0.0）或平半（-0.25）下大小球高开 >=3.0 低水且平赔高挂 >=3.60（未触发下方 §三
  why: 【本地策略】大小球与平赔同时偏向开放走势时，本卡需要检验胜负分流。盘口不是总进球上限；若第 3 步大小球大球升至满水（>=1.00）压低小球（首选转向小球），或同时满足 §三
  instead: 【本地策略】将开放对攻作为竞争解释，与平局分支一并对质（参见 [goal-processes-skellam](../features/goal-processes-skellam.md)）；若大球满水压小且欧指出现相对压平转入次选平局三端对质，若命中 §三
- term: 【本地策略】平赔处于 3.35 与 3.50 之间、平博去水平率处于 23% 与 27.5% 之间，或让球方去水胜率处于 39.5% 与 40.5% 之间
  why: 【本地策略】这些区间未达到本卡常规绝对锁平支持线或受让方夺权线，仅作无三引擎共识时的边界提示；若浅盘（|h|<=0.25）未向热门升档、平赔 <3.45（或存在平局去水正向上升）且满足三引擎联席共识（n_cal>=50、VA 平局反超第一、Mondrian 预警、cold_bucket==false、本卡为唯一 HEALTHY 且 beats_market_favorite==true 主树、热门端无健康正向战法，且未触发开放大球或浅盘强护热门挡板），严禁借本边界条款将本卡一票标为不适用并由负超额 DRIFT_WATCH 树篡位主树。
  instead: 【本地策略】常规无三引擎共识时对照平博及五巨头三项赔率、动态公允水、大小球与初终盘综合排序；满足三引擎联席共识时保留本卡为适用主树参与双树终审，由大模型结合物理盘口与多树健康度自主裁决首选（仲裁原因码 `CALIBRATED_DRAW_CONSENSUS`）。
---

# 战法 05：浅盘平半真防锁平型（抽水最大化与双态概率主权）

## 条件树：适用、支持、反证与结论

1. **适用入口**：浅盘平半停留、平赔压缩并核对三端概率主权。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹与双态概率主权判别矩阵)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#四反证警戒线-falsifiers)检查真实设防、弃守或其他分流；出现反证线索时，将替代解释纳入三端对质，按整体证据调整判断。
4. **条件性结论分支**：[落槌与次选防线](#三落槌与次选防线双态概率分流与第一概率项复核)按支持证据与反证的强弱排列候选，并说明例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、做市商精算机理与平半双线收割方程

【本地策略】受盘口拆分与持仓风险机制启发，将半球退平半、平赔收紧与大小球空间一起核查。只有实际或假设账本才能比较哪种结果对做市商更有利。Levitt 的 NFL 样本及条件毛利推算见 PDF 第 21、38 页。[^levitt_2004_bookmaker]

### 1.1 平半盘（$-0.25$ Quarter-Line Split）平局落点下的做市商净清算收益函数（Constantinou 2022 & Hegarty-Whelan 2023）

在亚盘 `-0.25`（即 `0.0 / -0.5` 复合盘）中，设让球方为 F、受让方为 U，$D_F=G_F-G_U$；主队让客队时 $D_F=G_H-G_A$，客队让主队时 $D_F=G_A-G_H$。设总投注额为 $V_{AH}$，上盘份额为 $w_{fav}$、净贴水为 $r_{fav}$；下盘份额为 $w_{dog}=1-w_{fav}$、净贴水为 $r_{dog}$（净贴水赔率不含返还本金，十进制含本赔率为 $1+r$）。依据 Constantinou (2022) 与 Hegarty & Whelan (2023) 的四分之一球拆分清算规则[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]，当 $D_F=0$ 时：
- 【本地策略】上盘筹码 $V_{\text{AH}} w_{\text{fav}}$ 中，压在 `0.0` 的一半走水退还，压在 `-0.5` 的一半被做市商没收，做市商从上盘净收 $+0.5 V_{\text{AH}} w_{\text{fav}}$；
- 【本地策略】下盘筹码 $V_{\text{AH}} w_{\text{dog}}$ 中，压在 `0.0` 的一半走水退还，压在 `+0.5` 的一半按贴水 $r_{\text{dog}}$ 获利，做市商向下盘净赔付 $-0.5 r_{\text{dog}} V_{\text{AH}} w_{\text{dog}}$。

因此，做市商在平局（$D=0$）落点上从亚盘与 1X2 双市场攫取的**联合净收益率 $\Pi_{\text{bookie}}(D=0)$** 为：

$$\Pi_{\text{bookie}}^{\text{AH}}(D=0) = 0.5 w_{\text{fav}} - 0.5 r_{\text{dog}} (1 - w_{\text{fav}}) = 0.5 \left[ (1 + r_{\text{dog}}) w_{\text{fav}} - r_{\text{dog}} \right] \tag{1a}$$

$$\Pi_{\text{bookie}}^{1\text{X}2}(D_F=0) = 1 - O_D w_D, \qquad \Pi_{\text{bookie}}^{\text{Total}}(D_F=0) = \alpha_{\text{AH}} \Pi_{\text{bookie}}^{\text{AH}}(D_F=0) + (1 - \alpha_{\text{AH}}) (1 - O_D w_D) \tag{1b}$$

其中 $O_D$ 是 1X2 十进制含本平赔，$w_D$ 是该池押平份额，$\Pi^{AH}$ 与 $\Pi^{1X2}$ 分别按各自市场总注额计算的净收益率；$\alpha_{AH}=V_{AH}/(V_{AH}+V_{1X2})$ 是亚盘占两池总注额的比例。两池总注额不同时按此比例加权，不直接相加收益率。

- 【假设数值算例】上盘份额 `72%`、下盘份额 `28%`、下盘贴水 `0.88`，打平时亚盘净收益率 `23.68%`。若 1X2 平赔 `3.25`、平局筹码 `12%`，该池净收益率 `61%`。合计需按各池总注额加权。

### 1.2 论文方法与平局概率边界

【论文实证】Goto 等的 Figure 1 比较五家机构赔率去水后预期与实际的平局计数。乘性方法在五家均未见显著差异，OO-EPC 在 Bet365、Bet&Win 与 Interwetten 显著低估。[^goto_2026_oo_epc] Egidi 等把历史信息和博彩公司赔率结合建模，并在 Table 3 比较三项赛果的平均正确概率。[^egidi_2018_poisson_odds]

【本地策略】同场分别读取市场去水平局率和本地判断，大小球只提供总进球信息。实际平局概率还取决于两队强弱差与比分分布。

---

## 二、盘赔微观指纹与双态概率主权判别矩阵

1. 【本地策略】**亚盘平半缓冲池**：
   - 【本地策略】初盘开平手（`0.0`）或半球（`-0.5`），中临盘退守或死卡平半（`-0.25`）中高水（`0.90 ~ 1.02`），拒不升入半球低水生死盘。
2. 【本地策略】**五巨头平赔联手收紧与相对压平（平局生存空间感知机位激活）**：
   - 【本地策略】**绝对锁平（常规/低进球环境 `O/U <= 2.5`）**：威廉希尔、立博、Bet365、平博、澳彩主流平赔系统性压低至 $\le 3.35$（如从 `3.50` 压至 `3.20 ~ 3.30`），平博 OO-EPC 去水平局概率 $\ge 27.5\%$，大小球稳定在 `2.0 / 2.25 / 2.5` 球区间。
   - 【本地策略】**相对压平复核线索（高进球联赛基准校正，`Andrikogiannopoulou 2011 & Levitt 2004` 泄洪阀）**：平赔高低须结合该联赛天然进球环境与初即相对位移（$\Delta\pi_D^*$）解读，严禁拿常规 `<=3.35` 一刀切误杀高进球环境（`O/U >= 3.0`）的相对压平避险信号。[^andrikogiannopoulou_2011_bias] 若高进球环境叠加密集退盘（如 `-0.25 -> 0.0`）中，平博/交易所欧指平局成为三端**唯一去水上涨项**（$\Delta\pi_D^* > 0$ 且主流商业平赔显著下修）同时第 3 步大小球大球推至满水（`>= 1.00`）压低小球（首选转向小球），须将平局纳入次选三端对质（见 [price-over-handicap §三](price-over-handicap.md)）；**概率纪律护栏**：在 `0.0` 均势盘中两头胜负原始概率和通常高于单边带平约 `10pp`，本条仅作条件对质复核线索，绝不设强制推平或强制带平硬规则。
3. 【本地策略】**平局真空暴跌收割（平手盘退守与平赔断崖跳水，`source_type: project_heuristic`）**：
   - 【本地策略】初盘平赔高开（$\ge 3.60$），中临盘平赔断崖式暴跌至 $\le 3.10$ 且亚盘同步退守平手（`0.0`）低水时，代表做市商在临盘紧急封死平局赔付敞口。
4. 【本地策略】**半球临界生死盘（$|h|=0.5$）前后台自洽双子通道（Constantinou 二元零缓冲扩展）**：
   - 【本地策略】半球生死盘（`no_refund`）无 1 球赢球输盘缓冲，亚盘 `-0.5` 与 1X2 热门独赢数学 1:1 对应（$P(\text{AH}+0.5)\equiv P(D)+P(\text{dog})$）。当后台 `picks.ah` 已站受让端（`+0.5` / 体彩受让不败）且满足以下任一子通道时，须按 §三 #3 执行前后台自洽解绑，彻底杜绝“后台看穿守受让不败、前台却被退化树强保热门独赢”的认知分裂：
     - **通道 1A（小球锁平共振）**：热门去水胜率 $\pi_{\text{fav}}^*\le 50.5\%$ + 主流亚盘热门低水 `<= 1/7` + 大小球锁死 `<= 2.25`（或主流 `2.5` 小球水 $\le 0.82$）+ 欧指多流派同步压平（$\Delta\pi_D^*>0$ 或体彩与外围同向压平 $C_D=+1$）+ `mondrian_draw_alert == true`；
     - **通道 1B（常规盘 `<=2.5` 临界失守去热自洽）**：主流亚盘**热门低水 `0/7`**（且受让方占 `>=4/7` 低水或平水以上防线）+ `multi_book_consensus` 反抽水加权热门共识已跌破 `50.0%`（即全市场共识下受让不败合集 `>50.0%`，哪怕平博单家卡在 `<=50.5%`）+ 平博与多流派全周期热门去水实质回吐（$\Delta\pi_{\text{fav}}\le -2.5\text{pp}$）且平局去水普遍抬升（$\Delta\pi_D\ge +1.5\text{pp}$）+ 大小球未开放至超大球（`<= 2.5`，排除 `>=2.75/3.0` 对攻分流）+ `mondrian_draw_alert == true` 且 Venn-Abers 平局区间严格支配受让胜（`runner_up_class == "D"` 且 `runner_up_strict_dominance == true`）。

### 表 1：【本地策略】浅盘去水概率与分流矩阵

| 盘面体制状态 | 亚盘终盘结构 ($h @ w_{\text{fav}} / w_{\text{dog}}$) | 五巨头平赔均值与平博 报价 | 平博 OO-EPC 三端去水概率 $(\pi_{\text{fav}}^*, \pi_D^*, \pi_{\text{dog}}^*)$ | 概率主权差 $\Delta \pi_{\text{dog-D}} = \pi_{\text{dog}}^* - \pi_D^*$ | 做市商真实设防重心与标准落槌结论 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| 【本地策略】**体制 A：平半护主与平局风险并存** | `-0.25 @ 0.96 ~ 1.03 / 0.85 ~ 0.92`（以同场三项概率计算动态公允水，$|\Delta_{AH-1X2}|\le0.05$） | 平赔 `3.15 ~ 3.35`，受让独赢无断崖暴砸（降幅 $<0.15$） | $(\mathbf{41.2\% \sim 43.5\%}, \mathbf{27.5\% \sim 30.0\%}, 27.5\% \sim 30.2\%)$；每组实际概率须同源且合计 100% | $|\Delta\pi_{dog-D}|\le2.0$ 个百分点且 $\pi_{fav}^*\ge40.5\%$ 稳居第一 | 全部条件同时成立时，将让球方独赢与平的双选纳入比较，三端对质后确定是否采用及排序。区间是本地筛查线，概率范围不是任意组合均可同时成立 |
| 【假设数值算例】平赔跳水（只示范概率与报价读数，不定义切换线） | `0.00 @ 0.84 / 1.02`（由 `-0.25` 退守） | 平赔由 `3.65` 至 `2.95–3.10` | `(40.0%, 32.5%, 27.5%)` | `−5.0` 个百分点 | 该算例落在 A/B 让球方概率分界区内，须三端对质；不据此另设状态或直接定首选。 |
| 【本地策略】**体制 B：受让方夺权竞争解释** | `-0.25 @ 1.06 ~ 1.10 / 0.78 ~ 0.82`（超公允满水 $\Delta_{AH-1X2}\ge+0.06$），或退 `0.0` 且己方失去低水优势（`w_actual >= w_opp`、`w_actual >= 1.00` 或 `w_actual > w_fair(0.0)`） | 受让独赢降幅 $\le-0.25$ 至 `3.05`，且让球方欧指 $\ge2.42$ | $(\le39.5\%, 28.0\%, \mathbf{32.5\%+})$ | $\Delta\pi_{dog-D}\ge3.0$ 个百分点且 $\pi_{fav}^*\le39.5\%$ | 全部条件同时成立时提高受让独赢优先级。若 `0.0` 仍全网主低客高且主水低于公允水，不得借体制 B 排除第一概率项。概率处于 `39.5%–40.5%` 或辅助条件不全时，按三端证据排序。 |
| 【假设数值算例】**体制 C（反证 1）：升生死盘破平** | **升回 `-0.50 @ 0.84 / 1.02` 生死盘** | 五巨头平赔反弹 $\ge 3.55$，上盘独赢压破 `1.85` | $(\mathbf{53.5\%}, 22.5\%, 24.0\%)$ | 平率跌破 $23\%$（锁平瓦解） | **撤回输半缓冲池 $\to$ 复核上盘设防。经三端对质，可将【让球方独赢】列为候选** |
| 【假设数值算例】**体制 D（反证 2）：浅盘大球分流** | `0.00` 或 `-0.25 @ 0.92 / 0.94` | 平赔高挂 $\ge 3.65$，**大小球 $\ge 3.0 @ 0.84$** | $(44.0\%, \mathbf{21.5\%}, 34.5\%)$ | 大球稀释 $P(D=0)$ | **开放对攻线索 $\to$ 复核锁平假设，比较胜平负三端（严禁机械排除平局：若 `0.0` 盘反复试升即退拒升 + 大小球冲高回落降温 `delta_over_late > 0` + 交易所/哨兵压平，则平局属高比分冷平通杀两头焦点）** |

### 表 2：【假设数值算例】不同亚盘在平局与净胜一球时的结算

| 亚盘让球档位 $h$ | 全场平局 ($D=0$) 上盘散户损益 | 全场平局 ($D=0$) 下盘散户损益 | 平局落点做市商亚盘净收益 ($w_{\text{fav}}=0.70, r_{\text{dog}}=0.88$) | 净胜 1 球 ($D=+1$) 做市商亚盘净收益 | 档位风控本质与散户心理陷阱（[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)） |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 【假设数值算例】`0.00`（平手盘） | $0$（全额走水 Push） | $0$（全额走水 Push） | $0.00\%$（亚盘零交割，全靠 1X2 通杀） | $-0.70 r_{\text{fav}} + 0.30$ | 退守平手消除下盘赢半赔付，配合平赔暴跌锁死 `0:0/1:1` |
| 【假设数值算例】**`-0.25`（平半盘）** | **$-50\%$（输半 Forfeit Half）** | **$+50\% \times r_{\text{dog}}$（赢半 Win Half）** | **$+21.80\%$（吃上盘半水、付下盘半水）** | $-0.70 r_{\text{fav}} + 0.30$ | **利用“打平只输半”诱吸上盘筹码，平局实现双向收割最大化** |
| 【假设数值算例】`-0.50`（半球生死盘） | $-100\%$（全输 Lose All） | $+100\% \times r_{\text{dog}}$（全赢 Win All） | $+43.60\%$（若下盘筹码重则庄家赔穿） | $-0.70 r_{\text{fav}} + 0.30$ | 撤除输半缓冲垫，迫使胜负二元对决 |
| 【假设数值算例】`-0.75`（半一盘） | $-100\%$（全输 Lose All） | $+50\% \times r_{\text{dog}}$（赢半、半注走水） | $+56.80\%$ | $-0.35 r_{\text{fav}} + 0.15$ | 1 球小胜时上盘半注赢盘、半注走水；下盘半注输盘、半注走水 |

---
## 三、落槌与次选防线（双态概率分流与第一概率项复核）

【本地策略】面对浅盘平半（`-0.25`）格局，先用按拆分结算推得的公允贴水公式 $w_{\text{fair}}(-0.25) = \frac{\pi_{\text{dog}}^* + 0.5\pi_D^*}{\pi_{\text{fav}}^*}$ 核算真实跨市场残差 $\Delta_{\text{AH-1X2}} = w_{\text{actual}} - w_{\text{fair}}(-0.25)$，再把欧亚公允程度与三端概率排序作为分流线索，核对让球方独赢、平局与受让方独赢的支持证据和反证：
1. 【本地策略】**公允平半主权护主与锁平分流态（$\pi_{\text{fav}}^* \ge 40.5\%$ 稳居第一且 $|\Delta_{\text{AH-1X2}}| \le 0.05$）**：
   - 【本地策略】当让球方去水胜率 $\pi_{\text{fav}}^* \in [40.5\%, 44.0\%]$ 稳居三项第一（领先第二名 $\ge +10\%$）、亚盘稳守 `-0.25 @ 0.90 ~ 1.04`（或由 `0.0` 升入 `-0.25 @ 1.00 ~ 1.05`）且实盘贴水与同场动态公允值接近、受让方未获 $\ge 0.25$ 断崖暴砸时：
   - 【本地策略】受让方去水率（如 $30.0\%$）微高于平局（如 $28.3\%$），仅是复核体制 B 的线索。可将 **【让球方独赢 + 平】** 列为候选组合，并与受让方独赢完成三端对质。受让方锋线核心重伤或亚盘由平手升平半阻上且热门获 `>=2/7` 低水，可作为提高【让球方独赢】排序的证据（参考 [multi-book-consensus-collapse](multi-book-consensus-collapse.md)）。
   - 【本地策略】**双向护平共振与三引擎联席解绑（通道 0 · 打破冷启动死锁与边界误杀）**：当浅盘（`0.0` 平手死卡拒升盘或 `-0.25` 平半）满足**双向护平证据**（`DRAW_PROTECTION_RESONANCE`）或**三引擎联席共识**（`CALIBRATED_DRAW_CONSENSUS`，详规见 `03-裁决与交接.md §3.2.1`）时，豁免 `not:#1`/`not:#5` 封锁，由大模型综合盘口与多树健康度自主裁决扶正 **【平】为 `1x2_primary`、原热门退居 `1x2_secondary`**（单场信心封顶「中」、禁入稳健 2 串 1）：① **双向物理路径**：饵侧高水拒护/崩退或浅盘死卡不升盘 + 护平侧 `>=2` 项独立信号（必含五巨头平赔压低 `<=3.30` 或平局去水实质上升，配合小球护持/浅盘缓冲/体彩剪刀差），校准未就绪时不阻塞；② **三引擎联席路径**：浅盘未向热门升档 + `n_cal>=50` 且 VA 平局严格反超第一 + Mondrian 预警 + `cold_bucket==false` 且本卡为唯一 `HEALTHY` 且 `beats_market_favorite==true` 主树（热门无健康正向战法）。**防误杀红线**：平赔高挂真空（`>= 3.45` 且无平局去水上升）、开放大球（`>= 3.0` 且非小球护持）、中深盘退档止步低水（`|h| >= 0.75` 且 `>= 2/7` 低水）或浅盘强护热门（`>= 5/7` 低水且 `ah_fair_water_gap < 0` 且热门全周期与近段双涨、同时无压平且无平局去水上升）时，严禁套用本解绑。
2. 【本地策略】**受让方爆冷夺权态（复核线索为 $\pi_{\text{fav}}^* \le 39.5\%$ 且受让方获实质暴砸）**：
   - 【本地策略】同时核对三项：让球方欧指 $\ge 2.42$ 且去水胜率 $\le 39.5\%$；亚盘平半满水且高于公允水至少 $0.06$，或退至 `0.0` 且失去己方低水优势（`w_actual >= w_opp`、`w_actual >= 1.00` 或 `w_actual > w_fair(0.0)`）；主流机构受让方独赢降幅 $\ge 0.25$，且 $\pi_{\text{dog}}^* - \pi_D^* \ge +3.0\%$。
   - 【本地策略】若 `0.0` 仍全网主低客高且主水低于公允水，保留第一概率项参与三端对质，不得据体制 B 将其踢出首选候选。
   - 【本地策略】可将做市商防受让方独赢列为竞争解释。经三端对质，若整体证据支持，可将**【受让方独赢】列为首选候选、【平】列为次选候选**（参见 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md) 与 [corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)）。
3. 【本地策略】**半球临界生死盘（$|h|=0.5$）前后台自洽解绑通道（通道 1A / 1B · 扶正【平】）**：
   - 【本地策略】终盘为 `|h|=0.5` 半球生死盘（`no_refund`；`|h|>=0.75` 具 1 球小胜缓冲严禁套用）且后台 `picks.ah` 已站受让端（`+0.5` / 体彩受让不败），满足以下**任一子通道全部硬条件**时，解除热门 $\arg\max P$ 首选锁死，勇敢扶正 **【平】为 `1x2_primary`、原热门退居 `1x2_secondary` 对冲**（单场信心封顶「中」、禁入稳健 2 串 1）：
     - **通道 1A（小球锁平）**：① 热门去水胜率 $\pi_{\text{fav}}^*\le 50.5\%$ 且主流亚盘热门低水 `<= 1/7`；② 大小球锁死低进球空间（`<= 2.25` 或主流 `2.5` 小球水 $\le 0.82$）；③ 欧指多流派同步压平（$\Delta\pi_D^*>0$ 或体彩与外围同向压平 $C_D=+1$）；④ `mondrian_draw_alert == true` 且三端对质确认平局不弱于受让胜（受让胜未获暴砸反超）。
     - **通道 1B（常规盘 `<=2.5` 临界失守去热自洽）**：① 主流亚盘**热门低水 `0/7`**（且受让方占 `>=4/7` 低水或平水以上防线）；② `devig_oo_epc_batch` 反抽水多机构共识热门已跌破 `50.0%`（受让不败共识 `>50.0%`，哪怕平博单家卡在 `<=50.5%`）；③ 平博与多流派全周期热门去水净回吐 $\le -2.5\text{pp}$ 且平局去水净上涨 $\ge +1.5\text{pp}$；④ 大小球未升入开放超大球（`<= 2.5`）；⑤ `mondrian_draw_alert == true` 且 Venn-Abers 平局区间严格支配受让胜（`runner_up_class == "D"` 且 `runner_up_strict_dominance == true`）。
   - 【本地策略】**防误杀红线**：凡亚盘热门获 `>=2/7` 低水（通道 1B 更严格要求 `0/7`）、反抽水多机构共识热门仍 `>50.5%`、全周期热门未实质走弱（通道 1B 要求 $\le -2.5\text{pp}$）、大小球开放（`>=2.75` 低水大球）或后台 `picks.ah` 仍站热门让球端时，严禁套用本通道，仍守强队赢球基本盘。
4. 【本地策略】**死盘满水卡平勇敢首选平（通道 2 · 不限大小球盘口，严格低于极端崩盘退档优先级）**：
   - 【本地策略】**优先级硬锁（高于本条）**：必须先核验 [false-favorite-trap §四③](false-favorite-trap.md) 极端跨盘连退（`>=0.5` 档）或单步极限超满水崩盘双覆条款；凡已命中 `§四③`（且受让胜获实质暴砸占优）者，严禁由本通道截胡，仍按 `§四③` 优先开放受让胜首选兼平对冲。
   - 【本地策略】**五项硬共振（全满即刻扶正【平】为 `1x2_primary`，明确不限大小球盘口，豁免 `<=2.5`、`not:#4` 与 `12pp` 落差封锁）**：在未触发 `§四③` 的前提下，若同时满足：① 终盘处于中浅盘（$|h|\le 0.5$，平半或半球）且**盘口死卡未形成全网跨盘退档**（主流中位数初终盘位不变，或仅少数机构单步微退 `< 0.5` 档）；② 主流亚盘**热门低水 `0/7`**（全线高水/满水派发筹码，受让端占压倒性低水）；③ 平博全周期热门去水实质走弱（$\Delta p_{\text{fav}}^{\text{full}} \le -3.0\text{pp}$）且非体彩欧指全周期升热家数 $\ge 60\%$；④ 后台 `picks.ah` 已站受让端（`+0.25 / +0.5`）；⑤ `mondrian_draw_alert == true`（或平博去水平率 $\ge 22.0\%$）——无论大小球开在 `2.25` 还是 `3.25 / 3.75`，直接解除热门 $\arg\max P$ 锁死，勇敢扶正 **【平】为 `1x2_primary`、原热门退居 `1x2_secondary` 对冲**（单场信心封顶「中」、禁入稳健 2 串 1），并于 `reasoning` 显式标注 `通道 2` 与五项实证锚点。
   - 【本地策略】**防误杀红线**：凡主流亚盘热门低水 `>= 1/7`、或全周期平博热门未实质走弱（$\Delta p_{\text{fav}}^{\text{full}} > -3.0\text{pp}$）、或已触发 `false-favorite-trap §四③` 极端崩盘双覆条款、或全网已跨盘连退 `>= 0.5` 档时，严禁套用通道 2。

---

## 四、反证警戒线 (Falsifiers)

- 【本地策略】**升生死盘破平反证**：若临盘欧洲五巨头平赔全线反弹升破 $\ge 3.50$（平博去水平率跌破 $23\%$），且亚盘逆势升回 `-0.5` 半球低水生死盘、大小球开放大球，则触发反证复核，将优势方设防列为竞争解释，完成三端对质后再调整排序。
- 【本地策略】**浅盘大球分流反证（`source_type: project_heuristic`）**：仅限平手（`0.0`）或平半（`-0.25`）浅盘（半球 `-0.5` 及以上禁用），当大小球高开 $\ge 3.0$ **低水**且平赔高挂 $\ge 3.60$ 时，触发反证复核，将开放对攻列为竞争解释，比较胜、平、负各端的证据；若出现以下任一压平降温结构，严禁拿静态 `>= 3.0` 与高平赔数字机械排除平局——① 第 3 步大小球大球升至满水（`>= 1.00`）压低小球（首选转向小球）且出现相对压平（$\Delta\pi_D^* > 0$）；② **`0.0` 平手盘零赔付拒升与高比分冷平驱赶（反死尺子条款）**：亚盘从让球退回 `0.0` 并死卡拒升（含首发窗口短暂试升 `-0.25` 即迅速回退 `0.0`）+ 临盘多机构同步抬高该热门水位降低对手水位 + 大小球由高位回落降温（`delta_over_late > 0`）+ 交易所或零售哨兵压平（如必发/体彩平局去水明显抬升或显著低于平博），此时高平赔更可能是向胜负两头驱赶筹码、借 `0.0` 全退本零赔付通杀 1X2 的诱盘工具，必须把【平】纳入首要竞争与次选对质（严禁直接切 `胜/负` 弃平）。
- 【本地策略】**欧亚公允去泡沫反证**：若亚盘稳守 `-0.25 @ 0.90` 中低水，平博欧指虽从 `2.05` 回升至 `2.20`（处于 `[2.03, 2.38]` 公允区间），但五巨头平赔始终高挂在 `3.45 ~ 3.60` 未作下压，且上盘去水胜率稳居 $43.5\%+$ 第一主权，则触发反证复核，比较 [multi-book-consensus-collapse](multi-book-consensus-collapse.md) 的去泡沫解释与防平解释，经三端对质后按整体证据排序。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[crushing-vig-suppression](crushing-vig-suppression.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^constantinou_2022_ah_1x2]: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks。arXiv:2003.09384v2。PDF 第 4–5 页 Tables 1–3 为亚盘整球、半球、四分球的结算。
[^levitt_2004_bookmaker]: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League。NBER w9422，2002 年 12 月稿。PDF 第 21 页为条件毛利推算，第 38 页 Table II 为 NFL 竞猜选择份额与赢盘率。
[^goto_2026_oo_epc]: Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models。arXiv:2604.17194v1。PDF 第 5 页为 Algorithm 5 与 Proposition 3，第 8–9 页为 Tables 1–4 与 Figure 1。
[^hegarty_whelan_2023]: Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets。MPRA 116925。PDF 第 15、28 页 Tables 3、7 为期望与实际亏损率，第 18–19 页为亚盘识别与拆分，第 27 页 Table 6 为盘型分组。
[^egidi_2018_poisson_odds]: Egidi, Pauli & Torelli — Combining historical data and bookmakers’ odds in modelling football scores。arXiv:1802.08848v1。PDF 第 3–7 页为分层建模与赔率信息的使用，第 27 页 Table 3 为三项赛果的平均正确概率。
[^andrikogiannopoulou_2011_bias]: Andrikogiannopoulou & Papakonstantinou — Market Efficiency and Behavioral Biases in the Sports Betting Market。2011 年 5 月工作稿。PDF 第 8 页为样本，第 29 页 Table 3 为下注描述统计，第 32 页 Table 6 为赛果线性概率回归与市场定价偏误分析。
