---
type: Playbook
title: 假摔震仓做阻型（暂时偏移与持续位移）
description: 【本地策略】优势方中盘借利空题材退盘或挂满水制造弃守假象，临盘6小时断崖折返回踩初盘防线完成震仓赶筹。
tags:
- head-fake
- transient-shock
- lineup-window
- reversion
- state-space-model
- kalman-filter
status: stable
stale_after: '2026-12-30T02:53:16Z'
generated:
  by: antigravity/ce-work
  at: '2026-12-14T12:44:00Z'
verified:
- by: process:okf-v0.2-refactor-audit
  at: '2026-11-15T17:54:50.284Z'
  method: 迁移内容保真、YAML与互链核验；非预测盲测或人工审核
- by: process:post-review-okf-audit
  at: '2026-11-25T02:38:00Z'
  method: 洲际杯赛实盘赛后归因核对（1场树命中1/1，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-11-26T02:05:00Z'
  method: 洲际杯赛实盘赛后归因核对（1场not:#1残差排伪验证命中1/1，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-11-28T03:37:00Z'
  method: 五大联赛与次级联赛实盘赛后归因核对（1场回吐护主命中1/1及3场not:#1排伪验证，machine-confirmed，非人工审核）
- by: human:i0ivi0i
  at: '2026-12-09T02:53:16Z'
  method: 人工审批并签署盲测与全仓Walk-Forward零回归回执（冻结样本 3 场，delta_brier=0.000000，delta_log_loss=0.000000，human-reviewed）
sources:
- id: winkelmann_2026_anomaly
  resource: https://arxiv.org/abs/2605.30209v2
  title: 'Winkelmann, Vienken, Deutscher & Langrock — Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football'
- id: macri_2025_dynamic
  resource: https://arxiv.org/abs/2508.05891
  title: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction
- id: bundesliga_2025_odds_info
  resource: https://arxiv.org/abs/2505.21275v1
  title: Winkelmann & Deutscher — Do Betting Markets Sense a Goal Coming? Evidence from the German Bundesliga
- id: local_bayesian_ledger
  resource: settled observations in data/bayesian_tracker.jsonl
  title: 本地赛前契约卡与贝叶斯样本外台账
  usage_count: 18
  last_modified: '2026-12-08T17:50:00Z'
usage_window:
  from: '2026-11-24T12:18:16Z'
  to: '2026-12-08T17:50:00Z'
not:
- term: 【本地策略】Revert Ratio < 0.30 且终盘贴水 >= 1.02，或临盘末段反抽并使终盘贴水高于初盘
  why: 【本地策略】低回吐、终盘高水与临盘反抽共同构成不利于“假摔收网”解释的线索；单个条件不决定真假，也不直接推出赛果方向。
  instead: 【本地策略】复核同一机构、同一主盘口的初盘至终盘贴水，并对照胜平负三项去水概率、亚盘净胜球结算和大小球情景。只有三端证据共同支持走弱时，才把受让方不败列为有条件候选；冲突未解则保留不确定性（参见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md) 与 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）。
- term: 【本地策略】低流动性次级杯赛或友谊赛早盘孤立跳水
  why: 【本地策略】浅资金池单笔注码即可造成水位失真，不具备主流联赛做市商中盘赶筹、临盘首发窗口收网的双向洗盘深度。
  instead: 【本地策略】降低本战法解释权重，按均势或次级市场重新核对三端证据；样本不足时标为缺证（参见 [late-whipsaw-wash](late-whipsaw-wash.md) 与 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)）。
- term: 【本地策略】把赛前已知老伤号或无基本面支撑的局部高频脉冲当成真弃守理由
  why: 【本地策略】旧伤停是否已被定价须结合信息发布时间与后续报价核查。单庄脉冲本身无法识别持久方向。
  instead: 【本地策略】伤停名单本身不足以确认弃守；核查临盘 6 小时报价、首发确认时点、同盘口 Revert Ratio 与平博去水胜率，再与另外两端交叉比较（参见 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md) 与 [tiered-defense-mismatch](tiered-defense-mismatch.md)）。
- term: 【本地策略】全周期在当前让球档从未站稳己方低水（<=0.90）且最新亚盘仍由对手方占据 >=5/7 低水（如主低客高 6/7），仅凭短时脉冲降幅误判假摔收网
  why: 【本地策略】真正假摔收网需在同档位将上盘贴水压回 <=0.90 护盘；若 24–48h 反复升档皆悬满水退回，且最新仍由受让方全线占低水，实为上盘天花板阻力与双向锯齿洗盘，而非假摔护上盘（参见 [bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md) 与 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）。
  instead: 【本地策略】否决本树假摔护上盘定性，强制转入 [deep-water-resistance](deep-water-resistance.md) 与 [late-whipsaw-wash](late-whipsaw-wash.md) 核验受让方设防底线，严禁仅因单点 w_actual 略低于 w_fair 忽略 >=5/7 对手低水实证。
- term: 【本地策略】处于贝叶斯 DRIFT_ALERT（或同桶负超额）状态且终盘热门低水 0/7、全网平局普涨/临盘倒戈时，仍凭中盘短暂升水震仓叙事强保热门独赢
  why: 【本地策略】中盘回吐若未在终盘压出己方真实低水防线（<=0.90 且 >=2/7 低水），反与全网平局上涨及后台受让不败冲突，强行套用假摔护热会持续扩大漂移亏损。
  instead: 【本地策略】撤出本树主据地位（仅记竞争解释），移交 [draw-compression-lock](draw-compression-lock.md) 与 [false-favorite-trap](false-favorite-trap.md) §四完成三端对质。
- term: 【本地策略】处于 DRIFT_ALERT 状态且近 3 小时非体彩欧指多数升热（未回压初盘），或优势方存在 >=5 人伤停含核心中轴且缺正式首发时，仍凭亚盘退档后留低水强行判定假摔护热并抢占 1X2 首选
  why: 【本地策略】临盘 3 小时跨机构欧指持续升热或重度伤停叠加无首发时，退档后的亚盘低水常为滞后消化而非洗盘回踩，强行套用假摔护热易叠加进球升级偏误低估平局风险（参见 Macrì-Demartino et al. 2025 与 Liang 2026）。
  instead: 【本地策略】将本树降权为竞争解释，严禁凭此压过受让端或平局反证，移交三端对质并结合近 3 小时欧指共识重新排序。
- term: 【本地策略】平手 `0.0` 均势局（热门去水 `<42%`）中，全网大小球已出现截面大球满水压小水差（同盘同刻 `大水-小水`：`ou_water_cooling>=0.12 & ou_under_water<=0.85`，独立于同档末段时序回暖）且存在体彩负剪刀差（`<=-2pp`）或尖锐领先池背离（`lead_lag_gap<0`）时，仍单凭 `0.0` 水位摇晃回吐与商业庄滞后降赔强行定性为假摔护单边独赢
  why: 【本地策略】依据 Kaplun (2025) 多市场联合识别与 Constantinou (2022) 跨市场均衡视角，平手 `0.0` 打平全额退本且全网大小球暴压小球（压缩分胜负进球空间）叠加领先池/本土盘背离时，`0.0` 水位来回拉锯实为双向洗盘护平而非单边假摔收网，严禁用本树截胡覆盖锁平主树。
  instead: 【本地策略】解除单边假摔护热定性，强制转入 [draw-compression-lock](draw-compression-lock.md)（平手 `0.0` 大小球暴压小球锁平共振，仲裁码 `DRAW_PROTECTION_RESONANCE`）完成胜平负三端对质，优先评估首选【平】、次选留亚盘低水端。
---

# 战法 01：假摔震仓做阻型（暂时偏移与持续位移）

## 条件树：适用、支持、反证与结论

1. **适用入口**：中盘退档／升水后，临盘回落并守住初盘防线。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹与三态量化判别矩阵)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#四反证警戒线-falsifiers)检查真实设防、弃守或其他分流；反证成立时沿原文指明的替代解释处理，不继续套用本树。
4. **条件性结论分支**：支持证据完整且原有反证未触发，才进入[落槌与次选防线](#三落槌与次选防线)；保留其中全部例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、做市商精算机理与状态空间滤波分解

【论文实证】Winkelmann 等（2026）用意乙滚球注额构建零点质量与位置-尺度 Student's t 分布混合观测模型（对数尺度，ν > 2），比较观测注额与条件预期以筛查异常。Tables 2–4 报告模型参数。新增第 23–28 页 Outlier analysis 以一步预测 99.8% 分位数标记 195 条极端高注额观测（175 条球队-比赛序列）；被重注支持方仅赢 30/175（17.1%），等额跟投 ROI 为 −40%。该样本内结果不支持将高注额异常本身视为必胜信号或假球证据。[^winkelmann_2026_anomaly]

【论文实证】Winkelmann 与 Deutscher（2025）在德甲滚球首球前的样本中，未发现博彩公司赔率或彩民相对注额对首球有显著提前反应。该检验的时间轴从开球后开始。[^bundesliga_2025_odds_info]

【本地策略】受状态空间异常筛查启发，比较单家暂时偏移与多机构同步、持续偏移。只把中盘退档或升水、临盘复位看成候选形态。公开伤停与筹码迁移属于待核假设。

### 1.2 【本地策略】三时点回吐率与四时点末段复核

【本地策略】仅使用开球前报价，按物理时间戳升序取初盘 $t_0=\min\{t:t<T_{\text{kickoff}}\}$、异动极值 $t_{\text{ext1}}$、临盘最后 3 小时内的回压点 $t_{\text{ext2}}$ 与终盘 $t_{\text{latest}}=\max\{t:t<T_{\text{kickoff}}\}$。若末段窗口内没有可比回压点，则 $\Delta w_{\text{late}}$ 不可计算。$w_{\text{fav}}(t)$ 表示同一机构、同一主盘口与同一让球方向的上盘贴水；盘口或方向不匹配时不作差。定义前段位移、回吐位移、极值回吐率与临盘最后 3 小时位移（详见 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）：

$$\Delta_{\text{surge}} = w_{\text{fav}}(t_{\text{ext1}}) - w_{\text{fav}}(t_0), \quad \Delta_{\text{revert}} = w_{\text{fav}}(t_{\text{latest}}) - w_{\text{fav}}(t_{\text{ext1}}), \quad \text{Revert Ratio} = \frac{|\Delta_{\text{revert}}|}{|\Delta_{\text{surge}}|}, \quad \Delta w_{\text{late}} = w_{\text{fav}}(t_{\text{latest}}) - w_{\text{fav}}(t_{\text{ext2}}) \tag{4}$$

【本地策略】仅当 $|\Delta_{\text{surge}}|>0$ 时 Revert Ratio 有定义；分母为零、缺少同盘口报价或任一时点不在开球前时，标为不可计算，不据此分类。

【本地策略】**四时点末段复核线索**：当 $\text{Revert Ratio} \ge 0.65$、$\Delta w_{\text{late}} \le 0$ 且终盘上盘贴水 $\le 0.90$ 同时出现时，假摔解释获得支持，但仍须核对平博去水概率、其他主流机构及大小球。若晚间低点后末段反抽（例如 $\Delta w_{\text{late}} \ge +0.04$）并伴随终盘贴水高于初盘、平博热门概率回落等迹象，则作为相反证据，降低本战法解释权重；这些本地观察值不是论文结论或单场裁决线。
【本地策略】$0.30 \le \text{Revert Ratio}<0.65$、缺少任一时点或指标不可计算时属于未判定区；不得按阈值空档补作支持或反证结论。

【论文方法】Macrì-Demartino 等（2025）对相邻时期球队能力的先验精度使用连续尖峰厚板混合，在近期与历史数据相容时多借历史信息，不相容时少借。Tables 4–5 分别报告预测评分与 MCMC 诊断。[^macri_2025_dynamic]

【本地策略】受跨期借力思路启发，按公告与报价的物理时点核对旧伤停、首发和后续位移。临盘窗口是本地观察口径。

---

## 二、盘赔微观指纹与三态量化判别矩阵

1. 【本地策略】**三时点两段位移与四时点末段单调性门禁（$t_0 \to t_{\text{ext1}} \to t_{\text{ext2}} \to t_{\text{latest}}$）**：
   - 【本地策略】前段位移 $\Delta_{\text{surge}} > 0$：优势方中盘遭遇断崖式退盘（如半球退平半）或贴水暴涨挂满水（$> 1.05$）；
   - 【本地策略】末段位移 $\Delta_{\text{revert}} < 0$、$\Delta w_{\text{late}} \le 0$、终盘贴水不高于初盘且 $\text{Revert Ratio} \ge 0.65$，可共同支持短时回吐解释。末段回升至 `0.95–0.99` 是需核对的反向线索，不单独定性为派发。
2. 【本地策略】**机构分歧指纹（跨流派合谋算子交叉验证）**：
   - 【本地策略】观察商业机构是否先出现孤立退档，并核对其他机构同一时点的报价。
   - 【本地策略】观察平博与马会变动是否较慢，或是否在临盘反向收紧优势方赔率。参见 [去水口径](../features/de-vigging-oo-epc.md)。
3. 【本地策略】**三盘协同指纹**：
   - 【本地策略】大小球盘口与大球贴水保持坚挺，未随亚盘中盘退档而坍塌（参见 [goal-processes-skellam](../features/goal-processes-skellam.md)）；Crown 波胆矩阵中优势方常规胜项（1:0、2:0、2:1）赔付紧锁。

### 表 1：【本地策略】假摔、持续走弱与阶梯设防判别矩阵

| 盘口与时序审计维度（本地指标） | 形态 A：假摔震仓做阻型（Head-Fake 本战法） | 形态 B：真实基本面坍塌弃守（Liquidation 反例） | 形态 C：持久阶梯真实设防（Step-Defense 顺庄） |
| :--- | :--- | :--- | :--- |
| 【本地策略】**未判定区** | $0.30 \le \text{Revert Ratio}<0.65$、关键报价缺失，或 A/B/C 条件均未满足：不归类 | $0.30 \le \text{Revert Ratio}<0.65$、关键报价缺失，或 A/B/C 条件均未满足：不归类 | 单一水位或概率信号不足，或条件不完整时不归类 |
| 【本地策略】**初盘 $\to$ 中盘前段位移 ($\Delta_{\text{surge}}$)** | 贴水暴涨 $\Delta w_{\text{surge}} \in [+0.10, +0.22]$ 或退半档挂高水 | 贴水持续上浮 $\Delta w_{\text{surge}} \ge +0.12$ 并退盘降档 | 贴水稳步下调 $\Delta w_{\text{surge}} \in [-0.06, -0.14]$ 或升盘 |
| 【本地策略】**中盘 $\to$ 临盘末段位移 ($\Delta_{\text{revert}}$)** | **反向回吐 $\Delta w_{\text{revert}} \in [-0.25, -0.12]$ 或复原盘位** | 临盘无回吐（$\Delta w_{\text{revert}} \ge 0$）且终盘贴水 $\ge 1.02$ | 继续同向下压且终盘贴水 $\le 0.85$ |
| 【本地策略】**极值回吐率 ($\text{Revert Ratio}$)** | **$\text{Revert Ratio} \ge 0.65$（本地支持线索；示例值 $0.85 \sim 1.35$）** | **$\text{Revert Ratio}<0.30$ 且终盘贴水高位、无末段回吐时为反向线索** | 前后段同向递进且无折返拐点 |
| 【本地策略】**单家与跨机构时序** | 局部起伏且随后回吐 | 多机构同向走弱且末段未回吐 | 多机构同向收紧且维持到临盘 |
| 【本地策略】**平博 OO-EPC 去水胜率净位移** | 中盘跌幅小于 1.0 个百分点，临盘较初盘增加至少 0.5 个百分点 | 全周期下滑约 2.5–5.0 个百分点 | 全周期同向上升约 1.8–4.2 个百分点 |
| 【本地策略】**决策** | 保留优势方独赢候选 | 复核受让不败 | 结合大小球检查优势方穿盘 |

### 表 2：【本地策略】赛前五个观察窗口

| 窗口 | 时间 | 核对对象 |
| :--- | :--- | :--- |
| 【本地策略】W1 | 开盘至距开球 24 小时 | 记录初始档位和水位。 |
| 【本地策略】W2 | 距开球 24–8 小时 | 核对资讯发布时间和机构响应。 |
| 【本地策略】W3 | 距开球 8–3 小时 | 定位冲高点并核对欧亚与大小球。 |
| 【本地策略】W4 | 距开球 3–1 小时 | 核对回吐、实际首发发布时间与二次反抽。 |
| 【本地策略】W5 | 距开球 1 小时内 | 定格赛前可用报价并复核各市场方向。 |

---

## 三、落槌与次选防线

- 【本地策略】**胜平负三端对质**：分别比较优势方胜、平局、受让方胜的去水概率与证据；若假摔线索与盘口、欧指及大小球共同支持优势方，再将优势方独赢列为有条件候选。证据不齐或冲突未解时保留平局、受让方等竞争结果，不以单一水位定胜负；
- 【本地策略】**【半球生死盘 `-0.5` + 受让方重度伤停大热 + 高平赔 $\ge 4.00$ 真空防平铁律】**：在 `-0.5` 半球生死盘（`无退本`）且受让方曝出重度公开伤停（如缺阵 $\ge 6\sim 8$ 人、后防中轴重创）导致全网散户单边重注让球方独赢与大球时：
  1. 【本地策略】若必发交易所让球方独赢成交价在临盘较中盘低点实质回升（如从 `1.85` 退回 `1.93`），且平博/商业庄将平赔高高顶在 $\ge 4.00 \sim 4.25$ 制造平局筹码绝对真空（而受让方独赢因防线残缺并无真实打穿力）：
  2. 【本地策略】如怀疑筹码集中在独赢与大球端，保留平局对冲。假设打出 `1:1`，`-0.5` 让球和 `3.0/3.25` 大球均输，三池总敞口仍取决于各池实际注额。
- 【本地策略】**让球防线**：优势方净胜 1 球（让平）或完胜穿盘（让胜/让负穿盘），严禁在退半档震仓后过度逆向排除 OO-EPC 最高概率项（参见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md)）。
- 【本地策略】**跨市场赔付校验**：若假设下盘注额在中盘增加，按 [做市商净赔付](../features/bookmaker-io-and-biases.md) 逐池核算。没有注额账本时将筹码迁移保留为假设。
- 【假设数值算例】中盘受让 `+0.5 @ 0.82`，并假定同一时点让球方真实独赢概率为 `63.5%`。按全输或全赢结算，受让下注的期望亏损为 `1 - 1.82 × (1 - 0.635) = 33.57%`。该概率是算例输入，不能从临盘 `-0.75` 水位直接读取。

---

## 四、反证警戒线 (Falsifiers)

- 【本地策略】**未回踩与二次反抽派发证伪（Bull Trap 熔断）**：
  1. 【本地策略】若临盘至开球前水位仍 $\ge 1.02$ 且未回踩初盘，或平博同步退盘并高水定格，将其列为不利于短时回吐解释的证据；须再核对胜平负三项、亚盘结算和大小球，才判断是否转向真实走弱。
  2. 【本地策略】若中盘退档后复位、但 W4/W5 多家同步反抽（例如水位升至 $\ge 0.98$）、平博终盘去水热门概率低于初盘且必发热门赔率走高，则这些共同迹象削弱假摔解释。若三端进一步共同支持受让方，再列受让方候选；不自动触发反打。
- 【本地策略】**大小球同步走弱线索**：若亚盘退档挂水伴随大小球从 `2.75` 退至 `2.25` 且未回升，可将较低进球预期列入竞争解释，并复核 `0:0 / 1:1` 等平局路径；此信号仍须与胜平负和亚盘结算一起判断（参见 [goal-processes-skellam](../features/goal-processes-skellam.md) 与 [ou-handicap-divergence](ou-handicap-divergence.md)）。
- 【本地策略】**DRIFT_ALERT 临盘欧指反抽与重伤无首发熔断**：当本战法处于贝叶斯 `DRIFT_ALERT` 状态，且同时出现近 3 小时非体彩欧指多数升热（升多降少、未回压初盘）或优势方存在 $\ge 5$ 人伤停含核心中轴且缺正式首发时，禁止仅凭亚盘退档后留低水判定假摔护热并抢占 1X2 首选，须降权为竞争解释并交由三端对质（防伤停未消化与进球升级偏误漏杀平局）。
- 【本地策略】**欧指平赔与受让端暗降证伪**：若商业庄在中盘将上盘退半档或推满水的同时，平博与澳彩的平赔或受让独赢赔率出现单调实质性下调（去水概率净增 $\Delta \pi_D^* \ge +2.0\%$ 或 $\Delta \pi_{\text{dog}}^* \ge +2.5\%$），且临盘未回吐，则降低短时扰动解释的权重，并复核受让方不败。缺少注额时，资金变化是待核假设。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[tiered-defense-mismatch](tiered-defense-mismatch.md)、[late-whipsaw-wash](late-whipsaw-wash.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^winkelmann_2026_anomaly]: Winkelmann, Vienken, Deutscher & Langrock — Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football。arXiv:2605.30209v2。PDF 第 11、15、17、19、27 页 Tables 1–5 为意乙滚球注额统计、Student-t 状态空间模型参数与极端异常注单。
[^macri_2025_dynamic]: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction。arXiv:2508.05891v1。PDF 第 7–10 页为跨期借力与应用设定。Tables 1–4 见第 12、13、18 页，Tables 5–7 见第 21–22 页。
[^bundesliga_2025_odds_info]: Winkelmann & Deutscher — Do Betting Markets Sense a Goal Coming? Evidence from the German Bundesliga。arXiv:2505.21275v1。PDF 第 11–12 页 Tables 2–3 为赔率模型，第 16 页 Table 4 为相对注额模型与结论。
