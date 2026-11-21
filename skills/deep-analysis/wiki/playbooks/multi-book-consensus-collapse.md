---
type: Playbook
title: 欧亚折合公允均衡与剪刀差反向猎巫破局型（Constantinou 跨市场对齐 & Hegarty 去泡沫回归）
description: 【本地策略】亚盘平半（-0.25）中水稳固且外围欧指严格处于 [2.03, 2.38] 公允折算区间，国内体彩因散户跟风被动杀水拉大剪刀差时，严禁将外围正常去泡沫误判为弃守。
tags:
  - fair-conversion
  - de-bubbling
  - sporttery-isolation
  - anti-witch-hunt
status: stable
generated: {by: "codex/wiki-provenance-repair", at: "2026-11-21T17:44:29Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2003.09384
    title: "Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks"
  - id: hegarty_whelan_2023
    resource: https://mpra.ub.uni-muenchen.de/116925/
    title: "Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets"
  - id: kaunitz_2017_mispricing
    resource: https://arxiv.org/abs/1710.02824
    title: "Kaunitz, Zhong & Kreiner — Beating the bookies with their own numbers - and how the online sports betting market is rigged"
  - id: goto_2026_oo_epc
    resource: https://arxiv.org/abs/2604.17194
    title: "Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models"
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-10T06:00:00Z"
not:
  - term: 【本地策略】外围主流亚盘（平博/皇冠/Bet365）终盘实质性退守 0.0 平手盘拒不恢复 -0.25 门槛，且平博去水胜率跌破 <39.5%（另核对欧指是否高于 2.50）
    why: 【本地策略】唯有当主流亚盘终盘放弃 -0.25 让球门槛退守 0.0 平手且去水胜率跌破 39.5%（或实盘贴水超出动态公允值 w_fair(-0.25) + 0.08）时，才属于真实基本面弃守；若早中盘借重度伤停退 0.0 洗盘、但临盘 6h 内 >=5/7 家主流亚盘集体重新升回 -0.25 恢复门槛且平博去水 >=40.0% 稳居第一、w_actual <= w_fair(-0.25)，则属于借伤洗盘后恢复设防（高水阻上），严禁误判为真弃守！
    instead: 【本地策略】仅在终盘主流退守 0.0 平手且去水跌破 <39.5% 时改判真实弃守；临盘恢复 -0.25 门槛且 w_actual <= w_fair(-0.25) 时坚持优势方独赢首选（参见 [03-asian-handicap-and-euro-mapping](../features/asian-handicap-euro-mapping.md) 与 [07-multi-bookmaker-consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)）。
  - term: 【本地策略】拿国内体彩被动杀水形成的剪刀差一票否决外围欧亚自洽正路
    why: 【本地策略】体彩封闭池防散户串关穿仓的被动降赔不代表外围做市商出货。
    instead: 【本地策略】只要外围亚盘平半中水稳固且去水胜率居首，坚持优势方独赢首选（参见 [09-crushing-vig-suppression](crushing-vig-suppression.md) 与 [01-de-vigging-and-oo-epc](../features/de-vigging-oo-epc.md)）。
  - term: 【本地策略】把赛前 5 小时向全网共识均值正常收敛的商业庄赔率微调当成内幕崩盘
    why: 【本地策略】多机构均值提供报价比较基准，单家向均值靠拢也可能只是报价修正。Kaunitz 未给出这里的收敛比例。
    instead: 【本地策略】同时核对平博、主流欧亚方向和临盘持续性。赛前 6 小时是本地观察窗口。参见 [首发动态](../features/lineup-bayesian-dynamics.md)。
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

【本地策略】按同场去水三项概率计算平半公允贴水 $w_{\text{fair}}(-0.25)=(p_{\text{dog}}+0.5p_D)/p_{\text{fav}}$。平半中水配欧指 `[2.03, 2.38]` 是本地粗筛区间，需再按完整赔率和实际盘口结算复核。去水方法参见 [OO-EPC](../features/de-vigging-oo-epc.md)。[^goto_2026_oo_epc]

【假设数值算例】外围欧指 `2.05 → 2.25`、亚盘稳在 `-0.25 @ 0.90–0.96`、体彩独赢 `1.80–1.85` 时，先检查外围同期完整三项报价与公允贴水，再比较零售去水报价。报价只能提示竞争解释。

### 1.2 Kaunitz 的多机构基准

【论文方法】历史终盘数据覆盖 32 家机构与 479,440 场。Kaunitz 等对每个结果先求机构含本赔率的算术均值再取倒数，筛选式为 $\max(\Omega)>1/(1/\operatorname{mean}(\Omega)-0.05)$。见 PDF 第 6–9 页式（1）至（7）。[^kaunitz_2017_mispricing]

【本地策略】受多机构比较启发，同一时点核对各机构方向、离群与离散度。本文用去水概率计算离散度，因此使用本地口径。

### 1.3 去泡沫（De-bubbling）与多机构共识崩塌（Consensus Collapse）的定量分界判据

【本地策略】受 Macrì-Demartino 等的跨期比较方法启发，同时检查赛前时序、同场公允贴水与多机构持续性。以下判据是本地复核线索。[^macri_2025_dynamic]

$$\text{Regime}\!\left(t_{\text{latest}}\right) = \begin{cases} \text{De-bubbling / Late Restoration（战法 10 正路保留）}, & \text{若主流 } h_{t_{\text{latest}}} = -0.25,\; w_{\text{actual}} \le w_{\text{fair}}(-0.25) + 0.05,\; \pi_{\text{fav}}^* \ge 40.0\% \text{ 且居首} \\ \text{Multi-Book Consensus Collapse（真弃守）}, & \text{若主流 } h_{t_{\text{latest}}} = 0.0\text{（终盘未恢复 }-0.25\text{）},\; \pi_{\text{fav}}^* < 39.5\%\text{（}O_{\text{1X2}}^{\text{Pin}} > 2.50\text{）} \end{cases} \tag{3}$$

【本地策略】若主流在临盘约 6 小时内退 `0.0` 且未恢复 `-0.25`，平博去水胜率低于约 `39.5%`，复核共识走弱。若主流至少约 `5/7` 家恢复或坚守平半、平博去水胜率仍居首且约 `≥40.0%`，贴水接近同场公允值，保留去泡沫或借伤后恢复解释。

【假设数值算例】取优势方胜、平、受让方胜为 `40% / 28% / 32%`，同场平半公允贴水为 `1.15`。实际水位 `1.05–1.12` 在这个算例中低于公允值。

---

## 二、盘赔微观指纹

1. 【本地策略】**欧亚高度自洽**：
   - 【本地策略】主流亚盘稳守 `-0.25`（平半）中水（`0.88 ~ 0.96`），未退平手、未挂满水；
   - 【本地策略】立博、威廉、皇冠、平博欧指落在 `2.15 ~ 2.28` 之间，可作平半中水的本地粗筛场景，且去水胜率稳居三项第一（$\ge 42\%$）。
2. 【本地策略】**体彩隔离原则**：
   - 【本地策略】体彩单边低赔仅反映国内散户追热导致的被动削水（Defensive Margin Cut），不改变外围欧亚自洽的真实实力护航。

---

## 三、精算矩阵与实证对照表

### 3.1 【本地策略】浅盘平半的公允去泡沫、共识走弱与欧亚背离

| 核心审计维度 | 态 A：欧亚公允去泡沫（De-bubbling 战法 10） | 态 B：双线共振共识崩塌（Multi-Book Liquidation） | 态 C：欧指低开亚盘拒赔（Euro-AH Divergence 战法 03） |
| :--- | :--- | :--- | :--- |
| 【本地策略】**外围亚盘主盘 ($h, w_S$)** | **稳守 `-0.25` 中水（$0.88 \sim 0.96$）**，未退档 | **实质退盘至 `0.0` 平手高水**，或挂 $\ge 1.05$ 满水 | 死卡 `-0.25` 满水（$\ge 1.02$）拒绝升 `-0.5` |
| 【本地策略】**平博与主流欧指轨迹** | 从早盘 `2.05` 回升至 **`2.18 \sim 2.28`**（落在 `[2.03, 2.38]` 内） | 全网单调飙升突破 **`> 2.45`**（击穿平半公允上限） | 商业庄单边压至 `1.85 \sim 1.95`（伪装半球盘） |
| 【本地策略】**跨机构离散度 $\sigma_i$ 与 $ah\_euro\_gap$** | **$\sigma_i < 0.8\%$（高度共识）**，$\lvert ah\_euro\_gap \rvert \le 1.2\%$ | $\sigma_i$ 短暂扩大后在 `> 2.50` 重聚，胜率跌破 $38\%$ | **$\lvert ah\_euro\_gap \rvert > 3.0\%$**（欧指虚高胜率） |
| 【本地策略】**国内体彩 剪刀差定性** | 体彩杀至 `1.82` 属封闭池防串关自保，**物理隔离忽略** | 外围与体彩同步上调弃守，全市场看衰 | 体彩配合商业庄低开引流，掩护外围亚盘出货 |
| 【本地策略】**十步推演标准落槌** | **首选优势方独赢正路**（次选防平局输半） | **果断弃守优势方**，转投受让方赢盘不败 | **服从亚盘底线锁受让下盘**（平或受让独赢） |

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

- 【本地策略】**胜平负落槌**：尊重去水胜率第一主权与欧亚公允自洽，**首选锁定让球优势方独赢**（如 `1:2`、`0:1` 经济型小胜，亚盘赢半控赔），次选配平局对冲（参见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) 与 [bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)）；
- 【本地策略】**让球防线**：若体彩让球盘让球方门槛过高，让球列配受让方让平/让胜对冲净胜 1 球。

---

## 五、反证警戒线 (Falsifiers)

- 【本地策略】**击穿折算上限真弃守证伪**：唯有当外围主流亚盘（平博 / 皇冠 / Bet365）在终盘实质性退守 `0.0` 平手盘（未恢复 `-0.25` 门槛），且平博去水胜率跌破 $39.5\%$（欧指飙升突破 `> 2.50`）时，去泡沫假设才告证伪，转为真实弃守；**反之，若早中盘借大面积公开伤停退至 `0.0` 平手洗盘、但临盘 6h 内主流 $\ge 5/7$ 家亚盘集体从 `0.0` 重新升回 `-0.25` 恢复让球门槛且 $\pi_{\text{fav}}^* \ge 40.0\%$ 居首、$w_{\text{actual}} \le w_{\text{fair}}(-0.25)$，则属于借伤洗盘后临盘恢复设防（高水阻上），严禁误判为真弃守！**
- 【本地策略】**受让方概率主权夺权证伪**：若在平半盘下，受让方独赢在临盘获得平博与澳彩断崖式暴砸，导致受让方 OO-EPC 去水胜率反超平局甚至逼近让球方（$\pi_{\text{fav}}^* \le 39.5\%$），则转入 [draw-compression-lock](draw-compression-lock.md) 的受让方爆冷分流态。
- 【本地策略】**亚盘超额满水悬空拒赔与初盘受让低水强升满水诱上证伪**：① 若外围欧指虽停留在 `2.05 ~ 2.20`（另用同场三项去水概率计算公允贴水），但平博与皇冠亚盘将 `-0.25` 上盘贴水推高至 `1.04 ~ 1.08` 满水（真实残差 $\Delta_{\text{AH-1X2}} = w_{\text{actual}} - w_{\text{fair}}(-0.25) \ge +0.08$），此时不再满足公允贴水条件，应转入 [price-over-handicap](price-over-handicap.md) 防范平局或受让爆冷；② **【初盘受让低水强升 `-0.25` 满水配极小球诱上强制证伪】**：**若初盘为 `0.0`（平手）且现受让方在初盘处于 $\le 0.88$ 低水优势侧（现让球方初盘 $\ge 0.96$ 高水），后市逆初盘强升至平半（`0.25` 或客让 `-0/0.5`），但平博欧指让球方独赢仍 $\ge 2.40$（$\pi_{\text{fav}}^* < 41.5\%$）、全市场主流亚盘临盘让球方水位 100% 高挂 $\ge 1.00$ 满水/超高水（受让方压在 $\le 0.88$ 低水），且伴随大小球死锁在 $\le 2.0$ 球极小盘（或体彩 / 马会 借名气与伤停将让球方欧指压至远低于平博引流），则 100% 证伪本战法，定性为“初盘底牌看受让、借名气强升平半满水诱上”，严禁选让球方独赢，双选强制反转锁定受让方不败（【受让胜+平】）！**（反之，若初盘让球方低水或早盘 `-0.5` 借伤退 `0.0` 洗盘后临盘恢复 `-0.25` 且大小球 $\ge 2.25$，则实盘 `1.00 ~ 1.12` 满足 $w_{\text{actual}} \le w_{\text{fair}}(-0.25)$ 属零背离公允阻上）。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[consensus-and-mispricing-arbitrage](../features/consensus-and-mispricing-arbitrage.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[draw-compression-lock](draw-compression-lock.md)、[crushing-vig-suppression](crushing-vig-suppression.md)。

---

## 六、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^constantinou_2022_ah_1x2]: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks。arXiv:2003.09384v2。PDF 第 4–5 页 Tables 1–3 为亚盘整球、半球、四分球的结算。
[^hegarty_whelan_2023]: Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets。MPRA 116925。PDF 第 15、28 页 Tables 3、7 为期望与实际亏损率，第 18–19 页为亚盘识别与拆分，第 27 页 Table 6 为盘型分组。
[^kaunitz_2017_mispricing]: Kaunitz, Zhong & Kreiner — Beating the bookies with their own numbers - and how the online sports betting market is rigged。arXiv:1710.02824v2。PDF 第 6–9 页为共识基准与筛选式，第 11–17 页为回测及实盘叙述，第 21 页为 Table 1。
[^goto_2026_oo_epc]: Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models。arXiv:2604.17194v1。PDF 第 5 页为 Algorithm 5 与 Proposition 3，第 8–9 页为 Tables 1–4 与 Figure 1。
[^macri_2025_dynamic]: Macrì-Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction。arXiv:2508.05891v1。PDF 第 7–10 页为跨期借力与应用设定。Tables 1–4 见第 12、13、18 页，Tables 5–7 见第 21–22 页。
