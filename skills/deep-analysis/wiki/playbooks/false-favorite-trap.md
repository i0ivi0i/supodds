---
type: Playbook
title: 深盘高水派发出货与对攻穿盘解构型（Levitt 客场热门陷阱 & Feng 进球几何互锁）
description: 【本地策略】名气豪门（尤以客场深让 <=-1.0 为甚）升盘挂 >=1.00 满水派发筹码，临盘 6h 平博欧指滞涨反弹，配合 >=3.5 超大球释放受让方进球期望解构穿盘。
tags:
- away-favorite
- high-water-distribution
- over-goals-shootout
- late-rebound
status: stable
stale_after: '2027-01-23T02:15:40Z'
generated:
  by: antigravity/ce-work
  at: '2026-12-14T02:35:00Z'
verified:
- by: process:okf-v0.2-refactor-audit
  at: '2026-11-15T17:54:50.284Z'
  method: 迁移内容保真、YAML与互链核验；非预测盲测或人工审核
- by: process:post-review-okf-audit
  at: '2026-11-25T02:38:00Z'
  method: 洲际杯赛实盘赛后归因核对（5场树命中4/5、失手1/5，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-11-26T02:05:00Z'
  method: 洲际杯赛实盘赛后归因核对（5场方向命中3/5、失手2/5，含1例Gap-3全周期欧指未走弱越界解绑；1场not排伪；machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-09T02:45:47Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 8 场，累计采纳 16 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: human:i0ivi0i
  at: '2026-12-09T02:53:17Z'
  method: 人工审批并签署盲测与全仓Walk-Forward零回归回执（冻结样本 3 场，delta_brier=0.000000，delta_log_loss=0.000000，human-reviewed）
- by: human:i0ivi0i
  at: '2026-12-10T02:43:28Z'
  method: 人工审批并签署盲测与全仓Walk-Forward零回归回执（冻结样本 5 场，delta_brier=0.000000，delta_log_loss=0.000000，human-reviewed）
- by: process:post-review-okf-audit
  at: '2026-12-23T02:35:21Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 3 场，累计采纳 23 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-27T02:14:56Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 5 场，累计采纳 25 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-29T02:00:45Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 6 场，累计采纳 26 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2027-01-02T02:15:40Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 7 场，累计采纳 27 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
sources:
- id: levitt_2004_bookmaker
  resource: https://www.nber.org/papers/w9422
  title: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER Working Paper 9422, December 2002)
- id: feng_2017_goals
  resource: https://arxiv.org/abs/1604.03614v5
  title: Feng, Polson & Xu — The Market for English Premier League (EPL) Odds
- id: macri_2025_dynamic
  resource: https://arxiv.org/abs/2508.05891
  title: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction
- id: andrikogiannopoulou_2011_bias
  resource: https://crete.aueb.gr/2012/papers/papers%20more%20recent/Andrikogiannopoulou.pdf
  title: Andrikogiannopoulou & Papakonstantinou — Market Efficiency and Behavioral Biases in the Sports Betting Market
- id: hegarty_whelan_2023
  resource: https://mpra.ub.uni-muenchen.de/116925/
  title: 'Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets'
- id: dmochowski_2026_profit_bias
  resource: https://arxiv.org/abs/2609.06739v1
  title: 'Dmochowski (2026) — The profit-bias identity in sports betting: bookmaker profit as the public''s prediction error (arXiv:2609.06739v1, pp. 1–23, Eq. 10 & S5)'
- id: lu_2020_dark_horse
  resource: https://arxiv.org/abs/2008.00682v2
  title: Lu & Lyu (2020) — Discovering indicators of dark horse of soccer games by deep learning from sequential trading data (arXiv:2008.00682v2, pp. 1–20, §4.3 & Eq. 6)
- id: stommer_2023_inefficiencies
  resource: https://arxiv.org/abs/2303.16648
  title: 'Stömmer (2023) — Beating the average: how to generate profit by exploiting the inefficiencies of soccer betting (arXiv:2303.16648, pp. 12–13, 20–21, Table 3)'
- id: local_bayesian_ledger
  resource: settled observations in data/bayesian_tracker.jsonl
  title: 本地赛前契约卡与贝叶斯样本外台账
  usage_count: 27
  last_modified: '2027-01-01T14:23:58Z'
usage_window:
  from: '2026-11-24T12:18:16Z'
  to: '2027-01-01T14:23:58Z'
not:
- term: 【本地策略】临盘平博热门胜赔继续单边下砸且亚盘贴水从满水回压至 <=0.85 低水
  why: 【本地策略】做市商在临盘最后窗口完成杀水封口（delta_p_pin > 0 且 Δ_revert < 0），属于中盘洗盘后真实防穿。
  instead: 【本地策略】将假摔回踩与深盘真防列为竞争解释，经三端对质后再作判断（参见 [head-fake](head-fake.md)、[tiered-defense-mismatch](tiered-defense-mismatch.md) 与 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)）。
- term: 【本地策略】大小球收敛在 2.5/2.75 常规防守盘位且受让方预期进球极低（未触发高水退盘压缩弃守共振时）
  why: 【本地策略】常规小球仅限制“对攻穿盘”子支路；但若同时满足深盘 `|h|>=1.0` + 核心（平博/易胜博/皇冠/Bet365 任一）破 `>=1.05` 超满水 + 主流 `>=5/7` 站 `>=1.00` + 同盘热门低水 `0` 家（已跨档退浅机构计退档走弱、不计原盘低水） + 非体彩欧指全周期升热（`>=60%` 且 `delta_p_pin < 0`） + 大小球退盘或平赔下压，则直接放行主树高位弃守，不受本条否决。
  instead: 【本地策略】常规小球情景核查大小球卡口与净胜 1 球让平边界（参见 [ou-handicap-divergence](ou-handicap-divergence.md) 与 [goal-processes-skellam](../features/goal-processes-skellam.md)）；触发上述弃守共振则按 §四放行冷平或受让端居首选。
- term: 【本地策略】初盘散户情绪溢价释放（De-bubbling）但亚盘主盘未退档且贴水 <=0.94 中低水，或仅有热门名气倾向 λ 而无实质调水偏移 θ（若触发「深盘退档低水诱热四重撤防共振」或「中浅盘退档时序黑马侵蚀五重共振」则豁免本条排伪）
  why: 【本地策略】欧指小幅回升且亚盘未退档（或仅微退 0.25 档且退档后实水仍超紧杀水 `ah_fair_water_gap <= -0.06`、或尖锐领跌不足、近 3h 已止跌且平赔/大小球未共振撤防）时仅在挤出早盘散户名气泡沫并回归公允折算区间；且 Dmochowski (2026, Eq. 10) 证明仅有公众倾向 λ 而无对应调水 θ 时超额杀盘毛利归零。但若同时出现以下任一跨市场撤防共振，严禁误判为去泡沫护盘：（A）**深盘退档低水诱热四重撤防共振**——① 初盘深让（`|h_open| >= 1.0`）退至更浅盘后挂表观低水且未达超紧杀水（`ah_fair_water_gap > -0.06`）、② 欧指热门全周期暴跌（`delta_p_fav_full <= -0.04` 且 `lead_lag_gap <= -0.02`）、③ 8 核平局概率显著抬升（`delta_p_draw_full >= +0.01`）、④ 大小球满水压小（`ou_water_cooling >= +0.15` 且 `ou_under_water <= 0.85`）；（B）**中浅盘退档时序黑马侵蚀五重共振（Lu & Lyu 2020 §4.3）**——① 亚盘退档至中浅盘（`ah_line_shift <= -0.25`、`|h_latest| <= 0.5`）且未达超紧杀水（`ah_fair_water_gap > -0.05`）、② 欧指全周期深跌且近 3h 仍在持续抛售热门未止跌（`delta_p_fav_full <= -0.04` 且 `delta_p_fav_3h <= -0.01`）、③ 领先尖锐池领跌于商业池（`lead_lag_gap <= -0.01`）、④ 大小球同步退盘且截面压小（`ou_line_shift < 0` 且 `ou_water_cooling > 0`）、⑤ 反热门端（受让胜或平）在全周期（`>= +2.0pp`）与近 3h（`>= +0.5pp`）双窗持续吸筹。
  instead: 【本地策略】常规未退档或温和回调时保留优势方独赢候选（参见 [欧亚折算](../features/asian-handicap-euro-mapping.md) 与 [做市商产业组织](../features/bookmaker-io-and-biases.md)）；命中（A）按 `DRAW_PROTECTION_RESONANCE` 放行首选【平】；命中（B）按 `SEQUENTIAL_DOWNGRADE_EROSION_FLIP` 解除热门首选锁死，近 3h 增幅向受让独赢倾斜（`delta_p_dog_3h >= delta_p_draw_3h`）时勇敢扶正**受让黑马胜居首、平局次选**（双选留平），否则首选平局、次选受让胜（参见 [Lu & Lyu 2020 实证表](../evaluation/lu-2020-stommer-2023-tables.md)）。
---

# 战法 07：深盘高水派发出货与对攻穿盘解构型

## 条件树：适用、支持、反证与结论

1. **适用入口**：热门深让满水、尖锐赔率反抽与开放进球空间联动。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#五反证警戒线-falsifiers)检查真实设防、弃守或其他分流；出现反证线索时，将替代解释纳入三端对质，按整体证据调整判断。
4. **条件性结论分支**：[落槌与次选防线](#四落槌与次选防线)按支持证据与反证的强弱排列候选，并说明例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、做市商精算机理

### 1.1 论文样本与本地高水假设

【论文实证】Levitt 的 NFL 竞猜赛样本中，客场热门获得同类比赛选择的 68.2%，按选择计的赢盘率为 47.8%（Table II，PDF 第 38 页）。第 21 页在给定条件下将毛利率从 5.0% 推算到 6.16%。[^levitt_2004_bookmaker]

【论文实证】Andrikogiannopoulou 与 Papakonstantinou 的工作稿使用一家欧洲庄家的 100 名随机抽取投注者、10,852 场足球比赛样本。Table 3 汇总 22,118 笔投注，Table 6 用线性概率模型比较实际赛果和隐含概率。[^andrikogiannopoulou_2011_bias]

【本地策略】受持仓与定价机制启发，客场热门由 `-1.0` 升至 `-1.25` 且上盘挂 `1.00–1.08` 时，核对平博欧指是否反抽、大小球是否变化，以及报价是否落实到主盘。无实际注额时，将筹码集中和高水派发保留为假设。

【假设数值算例】简化为全赢或全输的两项市场。热门获得 `70%` 筹码且含本赔率 `2.04`，热门打出时做市商净收益率为 `1 − 0.70 × 2.04 = −42.8%`。四分盘须另计半输、半赢或走水。

### 1.2 总进球和净胜球须分别识别

【论文方法】Feng 等用 Skellam 过程拟合英超即时赔率。Table 2 比较赛前净胜球的市场概率与拟合概率，Table 3 给出单场的等效全场进球参数。[^feng_2017_goals] Hegarty 与 Whelan 区分走水、半退和全赢，指出只凭含退本机制的双边赔率不能唯一识别结果分布。[^hegarty_whelan_2023]

【本地策略】大小球 `3.25/3.5` 与深让高水并存时，检查受让方进攻信号和净胜球分布。盘口不是进球期望。

【假设数值算例】若另行给定期望总进球 $M$ 和期望净胜 $d$，受让方期望进球为 $(M-d)/2$。固定 $d=1.25$，把 $M$ 从 `2.50` 改到 `3.50`，受让方的期望从 `0.625` 变为 `1.125`。

### 1.3 【本地策略】首发窗口去泡沫与弃守分流

Macrì-Demartino 等的动态先验按时期对球队能力借历史信息。[^macri_2025_dynamic] 本卡受跨期比较思路启发，取赛前约 6 小时为本地复核窗口，同时核对实际首发发布时间。以下条件作为分流线索。

$$\text{State}(t_{\text{latest}}) = \begin{cases} \text{De-bubbling（挤出名气泡沫，正路保留）}, & \text{若 } h_{t_{\text{latest}}} = h_{t_0},\; w_S \le 0.94,\; O_{\text{fav}}^{\text{Pin}} \in \mathcal{I}_{\text{fair}}(h_{t_0}) \\ \text{Liquidation（高位满水派发，穿盘解构）}, & \text{若非体彩欧指全周期升热家数}\ge 60\% \text{ 且 } \Delta p_{\text{Pin}}<0,\; \text{并满足 }\big(w_S(t_{\text{latest}}) \ge 1.00,\; \Delta_{\text{revert}}^{\text{Pin}} > 0,\; \text{且 } M_{\text{OU}} \ge 3.25 \text{ 或退盘}\big) \\ & \text{或深盘盘不动但核心尖锐/主流（平博/易胜博/皇冠/Bet365 任一）破 } \ge 1.05 \text{ 超满水且主流亚盘（} \ge 5/7 \text{）站上 } \ge 1.00 \text{ 满水、同盘热门低水 } 0 \text{ 家（退档计走弱）且大小球退盘或平赔下压} \end{cases} \tag{4}$$

---

## 二、盘赔微观指纹

1. 【本地策略】**深盘满水派发与全周期欧指硬前提**：
   - 【本地策略】名气强队深让（$\le -1.0$），或中盘跳档升至 `-1.25 / -1.5`，但皇冠与平博上盘贴水长期挂在 $\ge 1.00$ 满水，拒绝杀水控赔。**全周期欧指硬前提**：解除 $\arg\max P$ 必须同时满足非体彩欧指全周期升热家数 $\ge 60\%$ 且 $\Delta p_{\text{Pin}} < 0$；若非体彩欧指全周期仍大面积降热门，严禁仅凭亚盘高水越界推翻热门。
   - 【本地策略】**盘不动打穿 >=1.05 强弃守与持久高位弃守**：深盘（$|h| \ge 1.0$）虽未跨盘退档，但**核心尖锐/主流（平博/易胜博/皇冠/Bet365 任一）破 $\ge 1.05$ 超满水且主流亚盘（$\ge 5/7$）站上 $\ge 1.00$ 满水**（低返还零售庄随返还率差异自然落于 `1.00~1.04`）、**同盘热门低水 `0` 家**（已跨档退浅机构计退档走弱证据，不计作原深盘低水设防）、非体彩欧指全周期升热（$\ge 60\%$ 且 $\Delta p_{\text{Pin}} < 0$）且大小球退盘或平赔下压时，直接解绑 $\arg\max P$ 且不被 `not:#2` 否决。**持久高位弃守原则**：当全周期欧指大面积升热且终盘显著滞留于初盘之上（未回踩初盘防线）时，中盘峰值后的局部技术回撤不得单独定性为“回稳正路”。
2. 【本地策略】**临盘 6 小时平博欧指反抽（$\Delta_{\text{revert}} > 0$）**：
   - 【本地策略】平博热门独赢赔率在早盘压低后，于临盘最后 6 小时出现明显滞涨甚至逆势反弹回升（如从 `1.44` 反抽至 `1.51+`），受让方独赢赔率同步暴跌（触发 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) 的 `【掩护出货算子】` 与 `Underdog Upset Hedge`）。
3. 【本地策略】**超大球对攻解构**：
   - 【本地策略】大小球高开 `3.25 / 3.5` 球，指向高比分对攻而非单边零封屠杀。
4. 【本地策略】**两层价格发现领滞分流：`[⚡领先盘背离]`（子型 A）与 `[⚡尖锐-交易所背离]`（子型 B）**：
   - 权威定义归 [de-vigging-oo-epc §1.3](../features/de-vigging-oo-epc.md)。早盘（距开球 `>3h` 或缺正式首发）下：
     - **子型 A · `[⚡领先盘背离]` + `[🕒临盘纯倍率复核候选]`**：平博（`177`）+ 有效必发（`2`，返还率 $\ge 95\%$；合法缺席/低流动性时由平博+亚盘降级判定）+ **同盘或退盘亚盘**（严格排除主动升盘如 `-0.75→-1.0` 自然高水）率先走弱，而滞后商业欧指全周期升热尚 `<60%`。此时按盘口容错分层处理：**若 $|h|\ge 0.75$（热门去水 $>50\%$、仍具赢 1 球缓冲且亚盘未翻受让）不凭早盘背离机械推翻 `1x2_primary`；反之若 $|h|\le 0.5$（受让不败合集 $>50\%$、无赢球输盘缓冲）且后台亚盘防线 `picks.ah` 已站受让端（`+0.5/+0.25`），则依让球防守底线优位解除保首选锁死，将受让端最强项（开放大球配客压取受让胜、小球压平取平）扶正为 `1x2_primary`、原热门退居次选对冲**。同时强制执行三项纯倍率防线：① 信心上限封顶「中」，禁入「稳健 2 串 1」与「次稳对冲 2 串 1」，若入「博高赔混投」仅限取**受让/冷平高赔侧（无论居首/次选）**；② 第 9 步 `selection_and_exclusion` 必须显式完成**受让胜 vs 平局**三端对质（禁仅因平局原始去水略高 1~2pp 机械抹杀受让独赢）；③ 在 `doubts` 与交付第 6 列亮出 `[⚡领先盘背离]` + `[🕒临盘纯倍率复核候选]`，供主人按需于赛前 `<=1.5h` 临盘下令纯倍率复核（**未获主人显式发话严禁自动补抓**）。
     - **子型 B · `[⚡尖锐-交易所背离]` + `[🚨临盘搏冷警戒]`**：平博单边挺热而有效必发净回吐 $\ge 2.0\text{pp}$ + 商业欧指 $\ge 60\%$ 逆势升热（早盘亚盘 $\le 0.95$ 叠加超大球 $\ge 3.25$）。保首选稳健命中率不盲反，适用与子型 A 统一的串关护栏（禁作稳健/次稳对冲胆，仅受让/冷平端可入博高赔混投），同样禁未获发话自动补抓。

---

## 三、精算矩阵与实证对照表

### 3.1 【本地策略】热门深让与大小球分流矩阵

| 联动盘面 | 复核动作 |
| :--- | :--- |
| 【本地策略】`-1.25` 低水（约 `≤0.84`），大小球 `2.75/3.0` | 核对欧亚是否一致收紧，再评估净胜至少两球。 |
| 【本地策略】`-1.25` 高水（约 `≥1.02`），大小球 `2.25/2.5` | 转 [小球卡口](ou-handicap-divergence.md)，检查一球小胜或冷平。 |
| 【本地策略】`-1.25/-1.50` 高水（约 `≥1.04`），大小球 `3.25/3.5` 或更高 | 核对受让方进攻。上盘净胜一球时 `-1.25` 输半、`-1.50` 全输。 |
| 【本地策略】深盘退至一球，大小球从 `2.75` 升 `3.0` | 若平博热门胜赔又上行约 `+0.15`、必发平赔上行约 `+0.50`，把受让独赢纳入竞争解释。 |

---

## 四、落槌与次选防线

- 【本地策略】**让球防线**：对照胜平负三端与大小球，比较深盘让胜/让负穿盘、**受让方 `+1 / +2` 让球胜出**或净胜 1 球（让平）的结算情景，再按证据排序；
- 【本地策略】**胜平负落槌**：警惕开放对攻下的高比分冷门（如 `2:2`、`3:2`）以及**“亚盘从 `1.5/1.25` 深盘连退至 `1.0` 整球盘降低走水门槛吸筹 + 平博欧指主胜暴涨 $\ge +0.15$（去水暴跌 $\ge 5.0\%$）+ 大小球逆势升盘至 `3.0` 球 + 必发平赔大幅拉高 $\ge +0.50$ 走两头”的强队防线承压情景**。核对公开伤停能否解释退盘，并与受让方爆冷独赢、冷平和优势方胜出完成三端对质；凡满水 `-0.75 / -1.0` 未达首选解绑线而后台已站受让端且遇高平 `Draw_Vacuum`（$\ge 4.00$）时，`1x2_secondary` 取舍（平 vs 受让胜）严格遵从 [price-over-handicap §三](price-over-handicap.md) 与 [reverse-inducement §三](reverse-inducement.md) 交集核对（不放宽下述首选解绑红线）。证据占优时，可将**受让方爆冷独赢**或冷平列为首选或次选候选（参见 [consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md) 与 [scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)）。
- 【本地策略】**胜平负首选独立最优、早盘领滞守卫与深盘连退双覆对质（唯一规约真源）**：
  - **领滞守卫分流（早盘 & 临盘滞后未齐）**：若满足子型 A `[⚡领先盘背离]`（滞后商业欧指全周期升热尚 `<60%`）或子型 B `[⚡尖锐-交易所背离]` 且未达全共识解绑前提：在 $|h|\ge 0.75$（亚盘仍站让球方）下保 $\arg\max P$ 首选不盲反；**唯在 $|h|\le 0.5$（受让不败合集 $>50\%$）且子型 A 令后台 `picks.ah` 已站受让端（`+0.5/+0.25`）时，解除 $\arg\max P$ 锁死，按前后台自洽与三端对质扶正受让端最强项（受让胜或平）为 `1x2_primary`、原热门退居 `1x2_secondary`**。全程严格执行 §二 #4 三项纯倍率防线（信心封顶「中」、禁入稳健/次稳对冲 2 串 1 仅受让/冷平高赔侧可入博高赔混投、第 9 步必做受让胜 vs 平局三端对质，且未获主人发话严禁自动补抓）；标签精确配对——子型 A 配 `[🕒临盘纯倍率复核候选]`（若已处于临盘 `<=1.5h` 且首发已确认，仍保持信心封顶与稳健/对冲串关禁入但省略 `[🕒临盘纯倍率复核候选]` 复核提示），子型 B 配 `[🚨临盘搏冷警戒]`。
  - **临盘/全共识解绑前提**：满足非体彩欧指全周期升热家数 $\ge 60\%$ 且 $\Delta p_{\text{Pin}} < 0$ 时：① 若深盘（$|h|\ge 1.0$）盘不动但核心（平博/易胜博/皇冠/Bet365 任一）破 `>=1.05` 超满水且主流亚盘（`>=5/7`）站上 `>=1.00` 满水、同盘热门低水 `0` 家（退档计走弱）伴大小球退盘或平赔下压，不因非 `>=3.25` 超大球被 `not:#2` 否决，直接解除 $\arg\max P$ 锁死并按 90 分钟 1X2 真实赛果准度独立最优放行冷平或受让端居 `1x2_primary` 首选（热门退次选对冲，不受 `-1.25` 赢 1 球输半反向压制）；② **中浅盘全共识解绑（单调性一致条款、解绑落差保护与双选留平铁律）**：若终盘为中浅盘（$|h|\le 0.5$，无深盘赢 1 球缓冲）且热门去水 $\le 50.5\%$、非体彩欧指全周期升热 $\ge 60\%$、平博与有效必发双走弱（$\Delta p_{\text{Pin}}<0$ 且 $\Delta p_{\text{BF}}<0$）、主流亚盘 `>=5/7` 挂满水（`>=1.00`）、同盘热门低水 `<=1/7` 且后台 `picks.ah` 已站受让端（`+0.5/+0.25`，受让不败去水 `>50%`），则解除 $\arg\max P$ 锁死，但须严格执行两道三端自洽护栏：**（a）解绑落差保护（仅限单步微退，不覆盖下文 ③ 深度崩盘与通道 2 死盘卡平）**：当全周期仅退档 `< 0.5` 档（如 `-0.75 → -0.5`）或临盘已止跌回稳，且热门去水仍显著高于受让胜（差距 $\ge 12\text{pp}$）且平局去水 $\ge 20\%$ 时，优先在后台让球盘兑现受让不败，前台 1X2 不机械将首选直接翻给次低概率受让胜（若触 [draw-compression-lock §三 #4](draw-compression-lock.md) 通道 2 死盘满水卡平共振，则豁免本条 `12pp` 封锁直接扶正【平】为 `1x2_primary`、原热门退次选对冲）；**（b）受让双选留平铁律**：凡前台决定解绑站受让端，或遇 `venn_abers_overlap == true` 且全网多数亚盘受让低水时，1X2 双选**必须优先保留平局对冲**（如受让胜 + 平，或主胜 + 平），严禁仅凭开放大球盘机械切出胜/负双选而舍弃平局导致受让端赢盘但胜平负双黑（**早中盘局部回吐免误杀细则**：`Revert < 30%` 仅作为已入临盘 `<=3h` 且回吐伴随亚盘杀水回压 `<=0.94` 时的真实回稳反证；距开球 `>3h` 或回吐后亚盘仍 `>=5/7` 满水 `>=1.00`、热门低水 `<=1/7` 且平博/必发全周期仍净走弱 `<= -2.0pp`［或叠加体彩顺热剪刀差 `>=+3.5pp` + 高平真空 `>=3.90`］时，不得以局部技术反弹阻断解绑；三端对质中凡 `mondrian_draw_alert == true` 且高平真空 `>=3.90` 且 Venn-Abers 平局区间支配受让胜，勇敢扶正 **【平】** 为 `1x2_primary`，信心封顶「中」禁入稳健 2 串 1）；③ **深盘连退或极限超满水弃守双覆对质（优先级高于护栏 a）**：当同时满足「全周期跨盘连退 $\ge 0.5$ 档（如 `-1.0 → -0.5`），**或**单步退档至中浅盘（$|h|\le 0.5$）后全网继续跌穿极限超满水（核心尖锐/主流任一 $\ge 1.05$ 且 $\ge 5/7$ 站 $\ge 1.00$、`delta_w_late >= +0.10` 零回吐，且至少 1 家亚洲/主流标杆已率先连退 $\ge 0.5$ 档）」+ 非体彩欧指 $\ge 80\%$ 全周期升热 + 同盘热门低水 `0` 家 + 满足「大小球同步退盘/大球升水走冷」与「平博全周期跌幅 $\le -8.0\text{pp}$ 且临盘仍未回稳（`delta_w_late >= +0.04` 或 `delta_p_fav_3h < 0`）」（纯跨盘连退 $\ge 0.5$ 档满足后者任一即放行；单步极限超满水须二者同齐）时，直接豁免护栏（a）的 `12pp` 落差限制，前台 `1x2` 三端对质开放「受让胜 + 平」双覆候选（按受让胜 vs 平局去水与盘赔强弱排定首/次选），不因 $\pi_{\text{fav}}$ 仍居第一强锁已崩盘的热门必占一席（未同时满足上述铁锁的单步微退仍受护栏 a 严格保护）。
  - **④ 临盘全网同步反转解绑（Late Multi-Book Steam Reversal，破除单家平博一言堂，含中浅盘与深盘首发窗雪崩）**：即使全周期因早盘冲高呈现 $\Delta p_{\text{Pin}} > 0$ 且单家平博欧亚静态残差仍为 $w_{\text{actual}}\le w_{\text{fair}}$，只要满足下列任一跨流派硬共振，即**解除全周期 $\Delta p_{\text{Pin}} < 0$ 死尺子与热门 $\arg\max P$ 首选锁死**（强制信心封顶「中」、禁入稳健/次稳对冲 2 串 1）：
    - **④a 中浅盘临盘反转（$|h|\le 0.5$）**：① `Query #2` `非体彩近3h` 窗口中活跃非体彩欧指 $\ge 60\%$ 同步压低受让胜（或平）且抬升热门；② 亚盘全网 $\ge 5/7$ 站上 $\ge 1.00$ 满水 + 同盘受让低水 $\ge 5/7$ + 临盘回弹 `delta_w_late >= +0.05`，且后台 `picks.ah` 已站受让端（`+0.5/+0.25`）；③ `Query #7` 与 `devig_oo_epc_batch` `multi_book_consensus` 共同确认尖锐/交易所（`177`/`2`）与亚洲/商业核心（`80`/`545`/`281`）在近 3h 窗口同向回吐热门（非单家离群噪点）；④ 完成受让胜 vs 平局三端对质（开放大球配全网降受让胜不降平 $\to$ 扶正受让胜；小球配压平 $\to$ 扶正平），将受让端最强项扶正为 `1x2_primary`、原热门退居 `1x2_secondary` 对冲。
    - **④b 深盘首发窗临盘雪崩（$|h|\ge 1.0$）**：早盘压热后，于首发公布后的临盘 `<=3h` 窗口突发全网跨盘撤防——① `非体彩近3h` $\ge 60\%$ 同步抬升热门（`delta_p_fav_3h <= -2pp`）；② 主流亚盘 $\ge 5/7$ 冲上 $\ge 1.00$ 满水（含核心尖锐破 $\ge 1.05$ 且同盘热门低水 `0/7`、受让端全低水）；③ 大小球多数同步退盘或压小降温（叠加核心主力轮换/减员与体彩顺热剪刀差显著偏热）；④ 本卡居 `HEALTHY` 主树且仲裁 `alt_flip_qualified` 已亮 `PHYSICAL_ABANDONMENT`（叠 `Mondrian` 平局欠覆盖预警）——此时**严禁因全周期 $\Delta p_{\text{Pin}}$ 仍略大于 0 或尾段微幅回弹就机械锁死热门首选**，直接解锁【平】（深盘高平真空通杀）或受让端与热门平权竞选 `1x2_primary`（热门退居 `1x2_secondary` 对冲，前后台让球同步对齐受让不败）；未同时满足上述跨盘硬共振时严禁越界盲反。
  - **⑤ 中浅盘退档时序黑马侵蚀解绑（Sequential Downgrade Erosion，Lu & Lyu 2020 §4.3）**：当亚盘由更深盘退档至中浅盘（`ah_line_shift <= -0.25`、`|h_latest| <= 0.5`）后虽在新档挂表观低水，但未达超紧杀水护盘（`ah_fair_water_gap > -0.05`），且**同时满足四项跨市场持续侵蚀铁证**：① 欧指全周期深跌（`delta_p_fav_full <= -0.04`）且**近 3h 仍未止跌续跌（`delta_p_fav_3h <= -0.01`）**；② 尖锐/交易所领先池跌幅深于滞后商业池（`lead_lag_gap <= -0.01`）；③ 大小球同步退盘且截面大高小低（`ou_line_shift < 0` 且 `ou_water_cooling > 0`）；④ 目标反热门端在全周期（`>= +2.0pp`）与近 3h（`>= +0.5pp`）双窗持续吸筹——此时不受新档低水与 `not:#3` 误杀，经 `SEQUENTIAL_DOWNGRADE_EROSION_FLIP` 解除热门首选锁死：若近 3h 资金增幅向受让独赢倾斜（`delta_p_dog_3h >= delta_p_draw_3h`）则扶正**受让黑马胜居首、平局次选**（双选留平），否则首选平局、次选受让胜。[^lu_2020_dark_horse][^stommer_2023_inefficiencies]
  - **⑥ 多机构真退盘弃守识别（区分 `ret >= 2` 真退盘与 `ret == 0` 浅开升盘噪声）**：亚盘低水计数不得混淆“从自身开盘真退盘后的新档低水”与“主盘位低水护盘”——267 场实证（精确解析 `0.5/1` 四分盘，以 `2026-11-18` 前后时序切分）表明：`ret == 0` 浅开/升盘场（`n=157`）热门胜率 `59.9%`（`+3.7pp`），单家退盘（`ret == 1, n=35`）热门胜率 `60.0%`（`+9.3pp`），均严禁视作弃守；唯**多机构真退盘 `ah_retreated_books_count >= 2`** 且满足以下任一稳定信号并叠加欧指热门走弱时，经 `PHYSICAL_ABANDONMENT` 解锁平局与受让胜的等权三端竞争：① **`ah_same_line_low_water_count == 0`**（`n=22`，热门胜率 `27.3%`，期望差 `-22.3pp`，前后两半 `-21.2pp / -22.6pp` 均稳定；其中 `ret >= 3` 子集 `n=16` 热门仅 `25.0%` / 弱队爆冷 `50.0%`）；② **`ah_full_water_books_count >= 4`**（`n=14`，热门胜率 `21.4%`，期望差 `-26.9pp`）；③ **中位线实质退档叠加欧指重挫（`ah_line_shift <= -0.25` 且 `delta_p_fav_full <= -0.05`）**（`n=23`，热门胜率仅 `34.8%` vs 期望 `53.3%` 即 `-18.5pp`，**弱队爆冷 `39.1%` 反超热门**，前后两半 `-7.6pp(12) / -30.5pp(11)` 均负——退到浅档后的表观低水不得当作护盘遮羞布）。**严禁代码硬逼胜/平/负**：须由大模型结合共形预测、贝叶斯更新、汤普森采样、OKF Wiki 与 XGBoost/MLP 残差信号弹性落槌；而 `ret >= 2 & same_line_low == 1` 无中位退档重挫（`n=5`）热门胜率 `80.0%`，严禁硬编码放宽或剔除单一慢庄（早盘 `>3h` 异动只标临盘 `<=2h` 复核）。

---

## 五、反证警戒线 (Falsifiers)

- 【本地策略】**临盘杀水封口反证**：若临盘平博欧指继续单边下砸（如跌破 `1.40`），且亚盘贴水从满水断崖回压至 $\le 0.85$ 低水、大小球控制在 `2.5 / 2.75` 常规盘位，则触发反证复核，将临盘真实设防与派发作为竞争解释。完成三端对质后按整体证据调整排序。
- 【本地策略】**去泡沫分流**：欧指上浮但让球档位稳定、贴水约 `≤0.94` 且与同场动态公允贴水接近时，保留热门独赢候选。同时依 Dmochowski (2026) 利润-偏误恒等式，仅有热门公众倾向 $\lambda$ 而无跨机构调水偏移 $\theta$ 时，做市商超额杀盘毛利归零，严禁凭名气倾向盲反热门。[^dmochowski_2026_profit_bias]
- 【本地策略】**小球卡口分流**：深让高水伴随 `2.25/2.50` 大小球的大球高水时，转 [大小球与让球背离](ou-handicap-divergence.md) 检查小胜和冷平。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[price-over-handicap](price-over-handicap.md)、[ou-handicap-divergence](ou-handicap-divergence.md)。

---

## 六、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^levitt_2004_bookmaker]: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League。NBER w9422，2002 年 12 月稿。PDF 第 21 页为条件毛利推算，第 38 页 Table II 为 NFL 竞猜选择份额与赢盘率。
[^feng_2017_goals]: Feng, Polson & Xu — The Market for English Premier League (EPL) Odds。arXiv:1604.03614v5。PDF 第 4–6 页为 Skellam 过程，第 16、17、19 页为 Tables 1–3。
[^macri_2025_dynamic]: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction。arXiv:2508.05891v1。PDF 第 7–10 页为跨期借力与应用设定。Tables 1–4 见第 12、13、18 页，Tables 5–7 见第 21–22 页。
[^andrikogiannopoulou_2011_bias]: Andrikogiannopoulou & Papakonstantinou — Market Efficiency and Behavioral Biases in the Sports Betting Market。2011 年 5 月工作稿。PDF 第 8 页为样本，第 29 页 Table 3 为下注描述统计，第 32 页 Table 6 为赛果线性概率回归。
[^hegarty_whelan_2023]: Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets。MPRA 116925。PDF 第 15、28 页 Tables 3、7 为期望与实际亏损率，第 18–19 页为亚盘识别与拆分，第 27 页 Table 6 为盘型分组。
[^dmochowski_2026_profit_bias]: Dmochowski (2026) — The profit-bias identity in sports betting: bookmaker profit as the public's prediction error。arXiv:2609.06739v1。PDF 第 4、8–9、19–21 页 Eq. 10 & Eq. S5 为调水 $\theta$ 与倾向 $\lambda$ 乘积三通道毛利恒等式及无调水零超额利润证明。
[^lu_2020_dark_horse]: Lu & Lyu (2020) — Discovering indicators of dark horse of soccer games by deep learning from sequential trading data。arXiv:2008.00682v2。PDF 第 4–17 页为 4,669 场欧洲顶级联赛时序交易数据、Eq. 6 赔率加权损失及 §4.3 热门稳定 vs 黑马临盘持续侵蚀指纹。
[^stommer_2023_inefficiencies]: Stömmer (2023) — Beating the average: how to generate profit by exploiting the inefficiencies of soccer betting。arXiv:2303.16648。PDF 第 12–13 页 Table 3 为多源共识胜率提升与单源/推介人过度自信对照，第 20–21 页为机构主导价格跳跃分析。
