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
generated: {by: "codex/wiki-provenance-repair", at: "2026-11-21T17:44:29Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: winkelmann_2026_anomaly
    resource: https://arxiv.org/abs/2605.30209
    title: "Winkelmann, Vienken, Deutscher & Langrock — Betting Against Integrity: Identifying Match-Fixing Through In-Play Market Dynamics"
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction"
  - id: bundesliga_2025_odds_info
    resource: https://arxiv.org/abs/2505.21275v1
    title: "Winkelmann & Deutscher — Do Betting Markets Sense a Goal Coming? Evidence from the German Bundesliga"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-10T06:00:00Z"
not:
  - term: 【本地策略】临盘高水定格未回踩（Revert Ratio < 30% 且终盘贴水 >= 1.02）或中盘复位后临场二次反抽升水（t_latest > t_0）
    why: 【本地策略】平博与主流亚盘全周期净升水（P(t_latest) > P(t_0)），或中盘虽复位回盘但在临盘最后 3h（W4/W5）商业庄（皇冠 / 易胜博）反向连续抬升上盘水位至 >=0.98 满水、必发热门胜赔显著拉升，属于“中盘复位诱买、临场满水二次派发（Bull Trap）”或持久弃守，绝非假摔收网。
    instead: "【本地策略】立即熔断本战法，改判真实弃守或转入 [01-de-vigging-and-oo-epc](../features/de-vigging-oo-epc.md) §三【掩护出货算子】转向受让方下盘（参见 [03-asian-handicap-and-euro-mapping](../features/asian-handicap-euro-mapping.md) 与 [02-odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）。"
  - term: 【本地策略】低流动性次级杯赛或友谊赛早盘孤立跳水
    why: 【本地策略】浅资金池单笔注码即可造成水位失真，不具备主流联赛做市商中盘赶筹、临盘首发窗口收网的双向洗盘深度。
    instead: "【本地策略】按均势或次级避险降级处理（参见 [08-late-whipsaw-wash](late-whipsaw-wash.md) 与 [09-bayesian-time-weighted-lineup-dynamics](../features/lineup-bayesian-dynamics.md)）。"
  - term: 【本地策略】把赛前已知老伤号或无基本面支撑的局部高频脉冲当成真弃守理由
    why: 【本地策略】旧伤停是否已被定价须结合信息发布时间与后续报价核查。单庄脉冲本身无法识别持久方向。
    instead: "【本地策略】核查临盘 6 小时的报价和实际首发确认时点的水位回吐率 Revert Ratio 与平博去水胜率位移（参见 [09-bayesian-time-weighted-lineup-dynamics](../features/lineup-bayesian-dynamics.md) 与 [04-tiered-defense-mismatch](tiered-defense-mismatch.md)）。"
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

【论文实证】Winkelmann 等（2026）用意乙滚球注额构建零点质量与对数正态混合的状态空间模型，比较观测注额与条件预期以筛查异常。Tables 2–4 的参数对应注额模型。[^winkelmann_2026_anomaly]

【论文实证】Winkelmann 与 Deutscher（2025）在德甲滚球首球前的样本中，未发现博彩公司赔率或彩民相对注额对首球有显著提前反应。该检验的时间轴从开球后开始。[^bundesliga_2025_odds_info]

【本地策略】受状态空间异常筛查启发，比较单家暂时偏移与多机构同步、持续偏移。只把中盘退档或升水、临盘复位看成候选形态。公开伤停与筹码迁移属于待核假设。

### 1.2 【本地策略】三时点回吐率与四时点末段复核

【本地策略】严格按物理时间戳升序提取初盘起点 $t_0 = \min(t)$、日内异动极值点 $t_{\text{ext1}}$、晚间回压拐点 $t_{\text{ext2}}$ 与赛前定格终盘 $t_{\text{latest}} = \max(t) < T_{\text{kickoff}}$，定义前段诱空冲高位移 $\Delta_{\text{surge}}$、末段收网回吐位移 $\Delta_{\text{revert}}$、极值回吐率 $\text{Revert Ratio}$ 与**临盘最后 3 小时末段位移 $\Delta_{\text{late}}$**（详见 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）：

$$\Delta_{\text{surge}} = P(t_{\text{ext1}}) - P(t_0), \quad \Delta_{\text{revert}} = P(t_{\text{latest}}) - P(t_{\text{ext1}}), \quad \text{Revert Ratio} = \frac{|\Delta_{\text{revert}}|}{|\Delta_{\text{surge}}|} = \frac{|P(t_{\text{latest}}) - P(t_{\text{ext1}})|}{|P(t_{\text{ext1}}) - P(t_0)|}, \quad \Delta_{\text{late}} = P(t_{\text{latest}}) - P(t_{\text{ext2}}) \tag{4}$$

- 【本地策略】**【四时点 N 型二次派发熔断铁律（Late-Window Monotonicity Gate，防三时点 `Revert Ratio` 失明）】**：任何真假摔回防必须同时满足 $\text{Revert Ratio} \ge 0.65$ **且临盘最后 3 小时末段位移继续下压或维持低水封口（$\Delta w_{\text{late}} = w(t_{\text{latest}}) - w(t_{\text{ext2}}) \le 0$，终盘上盘贴水 $\le 0.90$）**。若盘口在午间/傍晚回压至局部低水点 $t_{\text{ext2}}$（如 `-1.25 @ 0.90~0.91`）后，在**临盘最后 3 小时（$t_{\text{ext2}} \to t_{\text{latest}}$）方向再次反转向上**——皇冠/易胜博/Bet365/平博上盘水位从晚间低点 $t_{\text{ext2}}$ 同步反抽（$\Delta w_{\text{late}} \ge +0.04 \sim +0.08$ 直逼 `0.95 ~ 0.99` 满水），必发与尖锐欧指同步从晚间低点反抽且全周期终盘劣化于初盘（$O(t_{\text{latest}}) > O(t_0)$，$w(t_{\text{latest}}) > w(t_0)$）——**表面 `Revert Ratio >= 0.65` 立即作废**！定性为“午间拉高复位诱多 + 临场最后 3h 满水二次派发出货（Bull Trap）”，100% 熔断本战法并触发 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) 的【掩护出货算子】！

【论文方法】Macrì-Demartino 等（2025）对相邻时期球队能力的先验精度使用连续尖峰厚板混合，在近期与历史数据相容时多借历史信息，不相容时少借。Tables 4–5 分别报告预测评分与 MCMC 诊断。[^macri_2025_dynamic]

【本地策略】受跨期借力思路启发，按公告与报价的物理时点核对旧伤停、首发和后续位移。临盘窗口是本地观察口径。

---

## 二、盘赔微观指纹与三态量化判别矩阵

1. 【本地策略】**三时点两段位移与四时点末段单调性门禁（$t_0 \to t_{\text{ext1}} \to t_{\text{ext2}} \to t_{\text{latest}}$）**：
   - 【本地策略】前段位移 $\Delta_{\text{surge}} > 0$：优势方中盘遭遇断崖式退盘（如半球退平半）或贴水暴涨挂满水（$> 1.05$）；
   - 【本地策略】末段位移 $\Delta_{\text{revert}} < 0$ **且最后 3h 单调锁低水 $\Delta w_{\text{late}} = w(t_{\text{latest}}) - w(t_{\text{ext2}}) \le 0$**：临盘 6 小时内亚盘与平博欧指断崖回落，终盘水位回踩甚至低于初盘防线（$P(t_{\text{latest}}) \le P(t_0)$），极值回吐率 $\text{Revert Ratio} \ge 65\% \sim 100\%+$，且在最后 3 小时绝不出现从晚间低点反抽回 `0.95 ~ 0.99` 满水的二次派发（否则立即触发 Bull Trap 熔断）。
2. 【本地策略】**机构分歧指纹（跨流派合谋算子交叉验证）**：
   - 【本地策略】观察商业机构是否先出现孤立退档，并核对其他机构同一时点的报价。
   - 【本地策略】观察平博与马会变动是否较慢，或是否在临盘反向收紧优势方赔率。参见 [去水口径](../features/de-vigging-oo-epc.md)。
3. 【本地策略】**三盘协同指纹**：
   - 【本地策略】大小球盘口与大球贴水保持坚挺，未随亚盘中盘退档而坍塌（参见 [goal-processes-skellam](../features/goal-processes-skellam.md)）；Crown 波胆矩阵中优势方常规胜项（1:0、2:0、2:1）赔付紧锁。

### 表 1：【本地策略】假摔、持续走弱与阶梯设防判别矩阵

| 审计维度与状态空间指标 | 形态 A：假摔震仓做阻型（Head-Fake 本战法） | 形态 B：真实基本面坍塌弃守（Liquidation 反例） | 形态 C：持久阶梯真实设防（Step-Defense 顺庄） |
| :--- | :--- | :--- | :--- |
| 【本地策略】**初盘 $\to$ 中盘前段位移 ($\Delta_{\text{surge}}$)** | 贴水暴涨 $\Delta w_{\text{surge}} \in [+0.10, +0.22]$ 或退半档挂高水 | 贴水持续上浮 $\Delta w_{\text{surge}} \ge +0.12$ 并退盘降档 | 贴水稳步下调 $\Delta w_{\text{surge}} \in [-0.06, -0.14]$ 或升盘 |
| 【本地策略】**中盘 $\to$ 临盘末段位移 ($\Delta_{\text{revert}}$)** | **反向断崖砸水 $\Delta w_{\text{revert}} \in [-0.12, -0.25]$ 或复原盘位** | 临盘无回吐（$\Delta w_{\text{revert}} \ge 0$），定格 $\ge 1.02$ 满水 | 继续同向下压 $\Delta w_{\text{revert}} \le -0.04$，锁定 $\le 0.85$ 超低水 |
| 【本地策略】**极值回吐率 ($\text{Revert Ratio}$)** | **$\text{Revert Ratio} \ge 0.65$（典型值 $0.85 \sim 1.35$，超额收复）** | **$\text{Revert Ratio} < 0.30$（甚至同向发散为 $0.00$）** | 前后段同向递进（无折返拐点，$\text{sign}(\Delta_1) = \text{sign}(\Delta_2)$） |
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

- 【本地策略】**胜平负落槌**：首选直接锁定**优势方独赢**；
- 【本地策略】**【半球生死盘 `-0.5` + 受让方重度伤停大热 + 高平赔 $\ge 4.00$ 真空防平铁律】**：在 `-0.5` 半球生死盘（`无退本`）且受让方曝出重度公开伤停（如缺阵 $\ge 6\sim 8$ 人、后防中轴重创）导致全网散户单边重注让球方独赢与大球时：
  1. 【本地策略】若必发交易所让球方独赢成交价在临盘较中盘低点实质回升（如从 `1.85` 退回 `1.93`），且平博/商业庄将平赔高高顶在 $\ge 4.00 \sim 4.25$ 制造平局筹码绝对真空（而受让方独赢因防线残缺并无真实打穿力）：
  2. 【本地策略】如怀疑筹码集中在独赢与大球端，保留平局对冲。假设打出 `1:1`，`-0.5` 让球和 `3.0/3.25` 大球均输，三池总敞口仍取决于各池实际注额。
- 【本地策略】**让球防线**：优势方净胜 1 球（让平）或完胜穿盘（让胜/让负穿盘），严禁在退半档震仓后过度逆向排除 OO-EPC 最高概率项（参见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md)）。
- 【本地策略】**跨市场赔付校验**：若假设下盘注额在中盘增加，按 [做市商净赔付](../features/bookmaker-io-and-biases.md) 逐池核算。没有注额账本时将筹码迁移保留为假设。
- 【假设数值算例】中盘受让 `+0.5 @ 0.82`，并假定同一时点让球方真实独赢概率为 `63.5%`。按全输或全赢结算，受让下注的期望亏损为 `1 - 1.82 × (1 - 0.635) = 33.57%`。该概率是算例输入，不能从临盘 `-0.75` 水位直接读取。

---

## 四、反证警戒线 (Falsifiers)

- 【本地策略】**未回踩与二次反抽派发证伪（Bull Trap 熔断）**：
  1. 【本地策略】若临盘至开球前 $t_{\text{latest}}$ 水位始终停留在 $\ge 1.02$ 高位未能回踩初盘（$\Delta_{\text{revert}} \ge 0$），或平博同步退盘并以高水定格，定性为**持久信息位移（真弃守）**；
  2. 【本地策略】**【中盘复位诱多、临场满水二次派发熔断律】**：真假摔震仓必须满足**全周期净收紧**（平博 终盘去水胜率 $\hat{y}_{\text{fav}}^{(Pin)}(t_{\text{latest}}) \ge \hat{y}_{\text{fav}}^{(Pin)}(t_0)$ 且亚盘终盘贴水 $w_{\text{fav}}(t_{\text{latest}}) \le w_{\text{fav}}(t_0)$）且**临盘 W4/W5 窗口单向砸水**。若中盘短暂退盘又升回原盘（如 `-1.25 \to -1.0 \to -1.25`）压水吸引散户追涨后，在**临盘最后 3 小时（W4/W5）出现二次反抽**——平博终盘赔率与亚盘贴水仍高于初盘底线（$P(t_{\text{latest}}) > P(t_0)$）、商业庄（皇冠 / 易胜博）将上盘水位连续抬升至 $\ge 0.98$ 满水、必发主胜大幅走高，说明午间复位是拉高出货的“多头陷阱（Bull Trap）”，必须立即熔断本战法并触发 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) 的【掩护出货算子】反打受让方！
- 【本地策略】**大小球同步崩塌证伪**：若亚盘中盘退档挂满水的同时，大小球盘口同步退档（如从 `2.75` 退至 `2.25` 高水）且再未回升，说明做市商在总进球与净胜球双线同步下调优势方进攻预期（参见 [goal-processes-skellam](../features/goal-processes-skellam.md) 与 [ou-handicap-divergence](ou-handicap-divergence.md)），必须警惕 `0:0 / 1:1` 冷平。
- 【本地策略】**欧指平赔与受让端暗降证伪**：若商业庄在中盘将上盘退半档或推满水的同时，平博与澳彩的平赔或受让独赢赔率出现单调实质性下调（去水概率净增 $\Delta \pi_D^* \ge +2.0\%$ 或 $\Delta \pi_{\text{dog}}^* \ge +2.5\%$），且临盘未回吐，则降低短时扰动解释的权重，并复核受让方不败。缺少注额时，资金变化是待核假设。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[tiered-defense-mismatch](tiered-defense-mismatch.md)、[late-whipsaw-wash](late-whipsaw-wash.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^winkelmann_2026_anomaly]: Winkelmann, Vienken, Deutscher & Langrock — Betting Against Integrity: Identifying Match-Fixing Through In-Play Market Dynamics。arXiv:2605.30209。PDF 第 11、15、17、19 页 Tables 1–4 为意乙滚球注额统计和模型参数。
[^macri_2025_dynamic]: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction。arXiv:2508.05891v1。PDF 第 7–10 页为跨期借力与应用设定。Tables 1–4 见第 12、13、18 页，Tables 5–7 见第 21–22 页。
[^bundesliga_2025_odds_info]: Winkelmann & Deutscher — Do Betting Markets Sense a Goal Coming? Evidence from the German Bundesliga。arXiv:2505.21275v1。PDF 第 11–12 页 Tables 2–3 为赔率模型，第 16 页 Table 4 为相对注额模型与结论。
