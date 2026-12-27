---
type: Playbook
title: 体彩单固逼平通杀与本土哨兵共振辨析型（普通胜平负关闭风控与 88% vs 97.5% 断层审计）
description: 【本地策略】中国体彩关闭基础胜平负（普通胜平负未开售）防低赔稳胆穿仓，以及本土特许哨兵（体彩 / 马会）与平博同向共振真防 vs 逆向剪刀差诱买的定量辨析。
tags:
- sporttery-sentinel
- 普通胜平负-closed
- hkjc
- pinnacle-scissors
status: stable
stale_after: '2027-01-17T02:14:56Z'
generated:
  by: codex/gpt-6.1-sol
  at: '2026-11-22T09:24:30Z'
verified:
- by: process:okf-v0.2-refactor-audit
  at: '2026-11-15T17:54:50.284Z'
  method: 迁移内容保真、YAML与互链核验；非预测盲测或人工审核
- by: process:post-review-okf-audit
  at: '2026-11-28T03:37:00Z'
  method: 五大联赛实盘赛后归因核对（1场隔离零售剪刀差降信心与冷平提示验证，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-08T04:36:31Z'
  method: 样本外采纳台账历史回填核对（改写后采纳样本 11 场，累计采纳 11 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-09T02:45:47Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 15 场，累计采纳 15 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-10T02:09:03Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 18 场，累计采纳 18 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-14T02:20:35Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 23 场，累计采纳 23 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-27T02:14:56Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 26 场，累计采纳 26 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
sources:
- id: levitt_2004_bookmaker
  resource: https://www.nber.org/papers/w9422
  title: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER Working Paper 9422, December 2002)
- id: constantinou_2022_ah_1x2
  resource: https://arxiv.org/abs/2003.09384
  title: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks
- id: goto_2026_oo_epc
  resource: https://arxiv.org/abs/2604.17194
  title: 'Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models'
- id: mandadapu_2024_ml_odds
  resource: https://arxiv.org/abs/2403.16282
  title: 'Mandadapu — The Evolution of Football Betting: A Machine Learning Approach to Match Outcome Forecasting and Bookmaker Odds Estimation'
- id: kaunitz_2017_mispricing
  resource: https://arxiv.org/abs/1710.02824
  title: Kaunitz, Zhong & Kreiner — Beating the bookies with their own numbers - and how the online sports betting market is rigged
- id: local_bayesian_ledger
  resource: settled observations in data/bayesian_tracker.jsonl
  title: 本地赛前契约卡与贝叶斯样本外台账
  usage_count: 26
  last_modified: '2026-12-26T12:05:39Z'
usage_window:
  from: '2026-11-26T12:39:22Z'
  to: '2026-12-26T12:05:39Z'
not:
- term: 【本地策略】将中国体彩计入国际主流做市商设防家数统计
  why: 【本地策略】零售和外围机构各自定价。把零售报价等权混入外围共识会改变比较基准。
  instead: 【本地策略】体彩仅作国内散户追热雷达，主流设防计数仅在 主流国际/亚系机构中统计（参见 [consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)）。
- term: 【本地策略】体彩/马会单边降赔但平博全周期（t_0 -> t_latest）逆势净升水或必发走弱、亚盘临场抬满水时跟从特许池
  why: 【本地策略】严禁截取平博日内脉冲高点（t_ext）与终盘对比来伪造“同向降赔（C_i=+1）”；若平博终盘较初盘 t_0 去水概率净下跌、必发热门赔率拉升且皇冠/易胜博亚盘临场抬升至 >=0.98 满水，特许池低赔可作为顺热或掩护出货的复核线索，资金意图仍属假设。
  instead: 【本地策略】若全周期数据确认热门端反向剪刀差，且亚盘退至 0.0 或终盘上盘贴水达到 1.02，优先将体制 III 列为排险解释；对照胜平负三端、多机构、大小球及恢复热门的竞争解释后再定首选与次选。
- term: 【本地策略】未经去水剥离抽水断层直接拿体彩表面赔率与平博表面赔率做差比较
  why: 【假设数值算例】若理论返还率分别为 88% 和 97.5%，倒数账面总概率约为 113.64% 和 102.56%，差约 11.07 个百分点。
  instead: 【本地策略】商业机构与高抽水零售市场分别按 OO-EPC 去水后比较概率差，避免把返还率断层误当方向分歧；零售市场不混入商业共识基准（参见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md)）。
- term: 【本地策略】去水剪刀差处于 3.2 与 3.5 个百分点之间，或平博上盘贴水处于 0.90 与 1.02 之间
  why: 【本地策略】该过渡区间不满足体制 II 或体制 III 的对应界线；单一报价不能确定资金流向。
  instead: 【本地策略】将三端去水概率、全周期赔率方向、亚盘主盘与大小球并列对质，给出证据较强的首选和次选；注明竞争解释，不仅凭区间归类。
- term: 【本地策略】在全周期欧指热门净走弱（`C_fav = -1`）且体彩顺热剪刀差显著偏热（`>= +3.5pp`）、又未发生“先退 `0.0` 再回升 `-0.25`”真实恢复结构时，借本卡 `体制 IV` 的 `HEALTHY` 评级去替顺热护盘背书
  why: 【本地策略】本卡 `HEALTHY` 历史超额主要来自体制 I/III 的逼平与逆向剪刀差防冷，而非浅盘护热；若把“早盘退档后外围挂平半低水护热”论点借壳塞进本卡体制 IV，会绕过同桶 [欧亚折合公允均衡](multi-book-consensus-collapse.md) 的真实 `DRIFT_WATCH` 贝叶斯健康度，形成战法借壳洗白。
  instead: 【本地策略】凡“退档止步平半挂低水护热”的竞争解释必须如实归入 [multi-book-consensus-collapse.md](multi-book-consensus-collapse.md) 接受贝叶斯真实健康度检验；本卡在 `C_fav = -1` 且体彩剪刀差 `>= +3.5pp` 时应如实按体制 III（逆向剪刀差顺热诱买）与 [高赔真空冷门](reverse-inducement.md) 并列对质。
- term: 【本地策略】在中盘（`0.75/1.0`）热门低水 + 开放大球 + 极端高平赔真空（`>= 3.90`）+ 体彩极端顺热剪刀差（`>= +5pp`）且 `Venn-Abers` 大幅砍热抬平叠加 `Mondrian` 平局欠覆盖警报时，借本卡 `体制 II`（本土与外围同向共振真防）替顺热强队洗白
  why: 【本地策略】该结构本质是“强队低水烟雾弹”诱导零售极端扎堆，其真正对应的中盘护热正路树（[multi-book-consensus-collapse.md](multi-book-consensus-collapse.md) 与 [tiered-defense-mismatch.md](tiered-defense-mismatch.md)）常已处于 `DRIFT_ALERT`；若借本卡体制 II 的 `HEALTHY` 评级冒充强队真防，会掩盖正路双树漂移红灯并压制唯一健康主树 [reverse-inducement.md](reverse-inducement.md)。
  instead: 【本地策略】中盘强队低水护盘的竞争解释必须如实归回 [multi-book-consensus-collapse.md](multi-book-consensus-collapse.md) 与 [tiered-defense-mismatch.md](tiered-defense-mismatch.md) 接受真实贝叶斯健康度检验，严禁借本卡体制 II 绕过 `DRIFT_ALERT`，并将体彩极端顺热剪刀差作为散户扎堆信号交给 [reverse-inducement.md](reverse-inducement.md) 参与 `order[0]` 平权竞选。
---

# 战法 09：体彩单固逼平通杀与本土哨兵共振辨析型

## 条件树：适用、支持、反证与结论

1. **适用入口**：零售市场开售状态或去水剪刀差与尖锐标杆形成张力。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#五反证警戒线-falsifiers)检查真实设防、弃守或其他分流；出现反证线索时，将替代解释纳入三端对质，按整体证据调整判断。
4. **条件性结论分支**：[落槌与次选防线](#四落槌与次选防线)按支持证据与反证的强弱排列候选，并说明例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、做市商精算机理

### 1.1 【本地策略】抽水差、销售状态与三个观察场景

【假设数值算例】用体彩 `88%`、马会 `89%`、平博 `97.5%` 作为理论返还率输入，反映不同账面总概率可造成裸赔落差。这些是假设参数。实际比较使用同一时点的完整报价。

1. 【本地策略】**体彩关闭单固逼平通杀（普通胜平负未开售 最高级风控信号）**：
   - 【本地策略】若官方确认普通胜平负未开售，且仅开让球胜平负，同时外围出现 `2.0 / 2.25` 小球与主流平赔连续走低，复核防平或受让。未开售、停售、数据缺报和是否支持单关分别核对。资金流向属于待核假设。
2. 【本地策略】**本土哨兵与平博同向共振真防**：
   - 【本地策略】当马会与体彩单边大幅降赔设防（降幅 $\ge 0.10$ 且 OO-EPC 去水隐含概率高于市场均值），**同时平博同向降赔或稳守中低水（$\le 0.90$）、亚盘主盘未退档**时，可将本土与外围同向设防列为候选解释，结合三端信号复核。
3. 【本地策略】**体彩单边顺水诱买（体彩平博剪刀差）**：
   - 【本地策略】体彩单边低赔、平博反向及外围亚盘高水或退档时，标记报价背离。缺少注额账本时，顺热或抛售均为待核解释。

### 1.2 Goto (2026) OO-EPC 跨体制抽水剥离方程与剪刀差算子

【论文方法】Goto、Takeishi 与 Yairi（2026）先讨论等盈利条件，再用等盈利置信度定义 OO-EPC，在 Algorithm 5 用标准化项从逆赔率调整概率，并规定不满足该算法条件时使用乘性换算。下式是常用调整分支，细节见 [OO-EPC 去水](../features/de-vigging-oo-epc.md)。[^goto_2026_oo_epc]

$$\sigma_i^{(b)} = \sqrt{1 - \frac{1}{x_i^{(b)}}}, \qquad z^{(b)} = \frac{\left(\sum_{j=1}^3 \frac{1}{x_j^{(b)}}\right) - 1}{\sum_{j=1}^3 \sqrt{1 - \frac{1}{x_j^{(b)}}}}, \qquad \hat{y}_i^{(b)} = \frac{1}{x_i^{(b)}} - z^{(b)} \sqrt{1 - \frac{1}{x_i^{(b)}}} \tag{1}$$

其中 $b$ 表示报价来源，$i,j$ 表示胜、平、负结果，$x_i^{(b)}$ 是该来源对应结果的十进制含本赔率（大于 1）；式 (1) 仅用于论文 Algorithm 5 的适用条件成立时，不满足时按该文指定的乘性换算分支处理。

由此定义**本土哨兵与尖锐标杆的去水概率剪刀差（De-vigged Scissors Gap $\Delta \hat{y}_i^{\text{Local-Pin}}$）**及**同向变盘共振算子（Co-Movement Operator $C_i$）**：

$$\Delta \hat{y}_i^{\text{Local-Pin}} = \hat{y}_i^{(Local)}(t_{\text{latest}}) - \hat{y}_i^{(Pin)}(t_{\text{latest}}), \qquad C_i = \text{sign}\!\left(\Delta \hat{y}_i^{(Local)}(t_0 \to t_{\text{latest}})\right) \times \text{sign}\!\left(\Delta \hat{y}_i^{(Pin)}(t_0 \to t_{\text{latest}})\right) \tag{2}$$

式 (2) 中 $\Delta\hat y_i^{(b)}=\hat y_i^{(b)}(t_{latest})-\hat y_i^{(b)}(t_0)$；$C_i=+1$ 表示两来源同向变化，$C_i=-1$ 表示反向变化，任一端不变时 $C_i=0$。概率差以百分点报告。

> 【本地策略】**【初终盘基准锚定与借伤洗盘恢复门槛复核边界】**：式 (2) 中的 $\Delta \hat{y}_i^{(Pin)}(t_0 \to t_{\text{latest}}) = \hat{y}_i^{(Pin)}(t_{\text{latest}}) - \hat{y}_i^{(Pin)}(t_0)$ **必须严格以物理初盘 $t_0$ 到终盘 $t_{\text{latest}}$ 的全周期净位移为准**，严禁在深盘热门局（$\le -1.0$）截取日内高点伪造同向！凡深盘或常规局中体彩/马会大幅砸低热门使去水剪刀差 $\Delta \hat{y}_{\text{fav}}^{\text{Local-Pin}} \ge +3.5\%$，但平博终盘较初盘净升水（$C_{\text{fav}} = -1$）且亚盘临场反抽抬满水（`末段贴水变化 >= +0.05`）或终盘退守 `0.0` 平手，先列为 **体制 III（逆向剪刀差顺水诱买 / 掩护出货算子）** 优先解释，仍须完成三端与下方恢复门槛反证对质，禁一票否决。
> 【本地策略】**恢复门槛反证**。若受公开伤停影响先从 `-0.5` 退至 `0.0`，随后约 6 小时内至少 `5/7` 家主流机构升回 `-0.25`，平博去水胜率仍居首且约 `≥40.0%`，实际贴水不高于按同场概率计算的平半公允值，且体彩去水剪刀差约 `+2.5–3.2` 个百分点，复核体制 IV，保留优势方独赢候选。

1. 【假设数值算例】按乘性含水定价，给定同一胜率 `50%`，返还率 `97.5%` 与 `88%` 分别对应含水赔率 `1.95` 与 `1.76`。乘性去水恢复同一胜率。实盘使用式（1）时，应以两家完整三项报价重算。
2. 【本地策略】去水后差约 `≥2.5` 个百分点作为复核线索。按式（2）检查初终盘方向，并核对盘口和大小球。
3. 【假设数值算例】体彩主让 `-1` 的三项结算为净胜至少两球对应让胜、净胜一球对应让平、其余对应让负。若结果 $j$ 对应下注份额 $w_j$ 与含本赔率 $O_j$，给定该独立三项池的总注额 $V$，结算净收益为 $V(1-O_jw_j)$。这是本地账本算式，借鉴 Levitt 对报价与持仓的分析。[^levitt_2004_bookmaker] 亚洲让球拆分规则是另一种结算口径，见 Constantinou Tables 1–3。[^constantinou_2022_ah_1x2]

### 1.3 香港马会亚太流动性池与平博的跨市场定价传递机制

【本地策略】观察马会变化领先或落后平博的时间，依据同步后报价记录核对相关性。
- 【本地策略】**马会单边领跌的提前量**：当马会在赛前 3–6 小时率先将某冷门或平局项赔率大幅下调 $\ge 0.12$（使 $\Delta \hat{y}_i^{(HKJC)} \ge +2.8\%$），且平博在随后 60 分钟内同步跟进下调（$C_i = +1$）时，触发 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) 的 `【共振设防算子】`；
- 【本地策略】体彩孤立低赔时，若马会、平博的热门端同步走高且受让端收紧，按背离处理。资金流解释保留为假设。

---

## 二、盘赔微观指纹

- 【本地策略】**普通胜平负 开关检查**：核对体彩官方销售状态，区分未开售、停售、数据缺报及单关资格；
- 【本地策略】**去水断层比对**：比较商业市场、马会与体彩各自剥离抽水后的概率，区分结构性抽水差和方向性剪刀差；商业共识与高抽水零售体制分开，并核对平博亚盘水位是否 $\le 0.90$。

---

## 三、精算矩阵与实证对照表

### 3.1 论文样本与本地报价各用其口径

【论文实证】Goto 等的 Table 1 比较去水后的对数损失。Table 4 的 FL-GLM 幂参数和归一化项均值在 Bet365 为 `1.08 / 0.98`，在平博为 `1.06 / 0.97`。体彩和马会未进入这两张表。[^goto_2026_oo_epc]

【论文方法】Mandadapu 讨论赔率换算与比赛结果分类，研究数据为 `1,520` 行、`52` 列。模型结果按该文实验范围解读。[^mandadapu_2024_ml_odds] Kaunitz 等使用多机构平均赔率构造比较基准。[^kaunitz_2017_mispricing]

【本地策略】受去水与多机构比较方法启发，各机构用当期完整报价估计账面总概率。先隔离零售报价，再检查境外市场是否同向。

### 3.2 【本地策略】体彩、马会与平博五态联动矩阵

| 联动体制分类 (Regime) | 体彩 `普通胜平负` 状态与去水剪刀差 $\Delta \hat{y}^{\text{Local-Pin}}$ | 平博 与外围亚盘动作 ($C_i, w_S$) | 外围大小球与平赔协同特征 | 做市商底层风控意图还原 | 十步推演条件性结论参考 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 【本地策略】**体制 I：关闭单固逼平通杀 (`普通胜平负未开售` Sweep)** | **`普通胜平负未开售`**（仅开 `让球胜平负 -1`）；让平/让负赔率暗压 | 外围亚盘卡在 `-0.75 / -1.0` 中高水，拒绝升档杀水 | 大小球锁死 `2.0 / 2.25` 极小球；五巨头平赔 $\le 3.35$ | 切断低赔独赢稳胆通道，逼散户买让胜穿盘后以闷平/一球小胜通杀 | **可将【平】（冷平）或受让爆冷列为首选或次选候选，并在三端对质中评估受让 `+1` 的结算** |
| 【本地策略】**体制 II：哨兵-尖锐同向共振真防 (Resonant Defense)** | 马会与体彩 大幅降赔，**$\Delta \hat{y}_i^{\text{Local-Pin}} \ge +2.5\%$** | **$C_i = +1$（两家去水概率同向变动，此处取同向上升）**，亚盘主盘未退且 $w_S \le 0.90$ | 大小球与该方向进球期望几何自洽 | 本土特许机构与尖锐市场报价同向，支持共振设防假设（`【共振设防算子】`） | **经三端对质，若共振方向的证据相对占优，可列为优选并说明竞争解释** |
| 【本地策略】**体制 III：逆向剪刀差顺水诱买 (Scissors Bait)** | 体彩表面单边低赔热门，$\Delta \hat{y}_{\text{fav}}^{\text{Local-Pin}} \ge +3.5\%$ | **$C_{\text{fav}} = -1$（此处体彩概率净升、平博去水概率净降）**，亚盘退档或挂 $\ge 1.02$ 满水 | 平博在平局或受让端去水概率显著高出商业庄 | 可能存在地区报价背离与热门端走弱，筹码变化待核（`【掩护出货算子】`） | **平博与亚盘信号支持评估受让方防线，经三端对质后再排序** |
| 【本地策略】**体制 IV：外围公允区间去泡沫 (De-bubbling Safe)** | 体彩因国内散户串关被动杀水至 `1.80`，剪刀差表面拉大 | 外围亚盘稳守 `-0.25` 中水，平博欧指 `2.20` **严格处于 $[2.03, 2.38]$ 公允区间**（且初盘并非受让方 $\le 0.88$ 低水强升满水） | 平博去水胜率仍居三项第一（$\ge 42\%$），大小球 $\ge 2.25$ | 体彩封闭池被动自保，外围处于健康去泡沫均衡（见战法 10；**注：若初盘 `0.0` 受让方 $\le 0.88$ 低水、后市强升 `-0.25` 全网挂 $\ge 1.00$ 满水配 $\le 2.0$ 极小球，且体彩压低让球方引流，则复核体制 III 的假升盘诱上解释，并与体制 IV 对照**） | **去泡沫解释在三端对质后占优时，可优先评估优势方独赢。若初盘受让低水强升 `-0.25` 满水配 $\le 2.0$ 极小球，可将【受让胜+平】纳入组合比较** |
| 【本地策略】**体制 V：深盘连退 `1.0` 整球盘吸筹爆冷 (Whole-Goal Retreat Trap)** | 体彩主胜同步大幅拉高 $\ge +0.10$，去水主胜率低于平博 $>1.5\%$ | **平博欧指主胜暴涨 $\ge +0.15$（去水暴跌 $\ge 5.0\%$），亚盘从 `1.5/1.25` 连退至 `1.0` 整球盘** | **大小球逆势从 `2.75` 升至 `3.0` 球**，必发平赔狂拉 $\ge +0.50$ 走两头 | 退至 `1.0` 整球盘制造“赢1球走水退本”幻觉吸筹，叠加“让球退、大小升”时，复核强队后防承压的假设 | **核对降维护盘与伤停等竞争解释。三端对质若支持【受让爆冷独赢】，可比较含该赛果的组合（如【负+平】或【胜+负】）** |

---

## 四、落槌与次选防线

- 【本地策略】**体彩关闭 普通胜平负 + 外围小球降平**：三端对质后，若证据占优，可将**平局（冷平）**或受让方爆冷列为首选或次选，并把受让方 `+1` 让负/让胜纳入结算比较；
- 【本地策略】**本土哨兵 + 平博共振真防**：经三端对质，若共振方向的证据相对占优，可列为优选并说明竞争解释；
- 【本地策略】**体彩与平博逆向剪刀差 + 亚盘高水退档**：优先采信平博与亚盘全周期防守底线作为受让方/排险证据，经三端对质后不盲从体彩表面低赔（参见 [bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md) 与 [consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)）。

---

## 五、反证警戒线 (Falsifiers)

- 【本地策略】**普通胜平负恢复上线反证**：若临盘体彩重新恢复开售普通胜平负且亚盘超低水护航，触发反证复核。重新确认销售状态，结合三端证据比较防平与优势方设防解释。
- 【本地策略】**公允折算区间保护**：欧亚对比应依同场去水三项概率与具体结算计算动态公允贴水。零售裸赔差不单独构成走弱反证。参见 [欧亚共识变化](multi-book-consensus-collapse.md)。
- 【本地策略】**单固开售且三盘超低水共振反证**：若体彩正常开售普通胜平负（`普通胜平负` 正常开启）或开出单场固定奖（单固），同时外围亚盘升入 `-1.25 / -1.50 @ 0.80` 超低水、大小球开放 `3.0` 低水，则触发反证复核。将亚盘与大小球低水纳入三端比较，若整体证据更支持正路设防，再调整候选排序。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[draw-compression-lock](draw-compression-lock.md)、[multi-book-consensus-collapse](multi-book-consensus-collapse.md)。

---

## 六、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^levitt_2004_bookmaker]: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League。NBER w9422，2002 年 12 月稿。PDF 第 21 页为条件毛利推算，第 38 页 Table II 为 NFL 竞猜选择份额与赢盘率。
[^constantinou_2022_ah_1x2]: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks。arXiv:2003.09384v2。PDF 第 4–5 页 Tables 1–3 为亚盘整球、半球、四分球的结算。
[^goto_2026_oo_epc]: Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models。arXiv:2604.17194v1。PDF 第 5 页为 Algorithm 5 与 Proposition 3，第 8–9 页为 Tables 1–4 与 Figure 1。
[^mandadapu_2024_ml_odds]: Mandadapu — The Evolution of Football Betting: A Machine Learning Approach to Match Outcome Forecasting and Bookmaker Odds Estimation。arXiv:2403.16282。PDF 第 2–3 页为赔率换算与数据，第 5–8 页为 Tables I–X。
[^kaunitz_2017_mispricing]: Kaunitz, Zhong & Kreiner — Beating the bookies with their own numbers - and how the online sports betting market is rigged。arXiv:1710.02824v2。PDF 第 6–9 页为共识基准与筛选式，第 11–17 页为回测及实盘叙述，第 21 页为 Table 1。
