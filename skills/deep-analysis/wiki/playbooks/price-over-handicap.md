---
type: Playbook
title: 欧亚背离高位出货型（Constantinou 跨市场均衡破裂）
description: 【本地策略】欧指1X2单边降水营造热门稳胜假象，但亚盘门槛浅开卡死或贴超高满水拒绝承担净胜球兑付风险，属典型胜平负引流出货。
tags:
  - euro-ah-divergence
  - shallow-cap
  - distribution
  - handicap-defense
  - cross-market-arbitrage
  - quarter-line-split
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
  - id: goto_2026_oo_epc
    resource: https://arxiv.org/abs/2604.17194
    title: "Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-10T06:00:00Z"
not:
  - term: 【本地策略】在初盘让球方低水或早盘借伤退0.0洗盘后恢复-0.25且大小球>=2.25的平半盘（-0.25）中，将1.00~1.06的公允高水误判为欧亚背离出货
    why: 【假设数值算例】若让球胜、平、受让胜是 41.5%、28.0%、30.5%，则平半公允贴水约 1.072。实盘贴水须与当前同场公允值比较。
    instead: "【本地策略】严格用式 (1a) 计算真实理论贴水 w_fair(-0.25)；仅当实盘贴水超出 w_fair(h) + 0.08，或【初盘为0.0且受让方<=0.88低水优势、后市强升-0.25却全网挂>=1.00满水（受让<=0.88低水）配<=2.0极小球/体彩名气低赔引流】时，才触发本战法反打受让方不败（参见 [03-asian-handicap-and-euro-mapping](../features/asian-handicap-euro-mapping.md) 与 [10-multi-book-consensus-collapse](multi-book-consensus-collapse.md)）。"
  - term: 【本地策略】临盘 3h 内平博与皇冠亚盘补升一档并将贴水压入 <=0.85 低水
    why: 【本地策略】早盘亚盘浅开属于盘位滞后，临盘跨档补升并封死低水代表真实补建净胜球防线（ah_euro_gap 归零）。
    instead: "【本地策略】改判真防正路（参见 [04-tiered-defense-mismatch](tiered-defense-mismatch.md) 与 [02-odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）。"
  - term: 【本地策略】外围欧指与亚盘处于同档位公允折算区间内，仅国内体彩单边低开
    why: 【假设数值算例】若体彩与外围的理论返还率取 88% 和 97.5%，即使概率一致，报价仍会因抽水不同而有差别。
    instead: "【本地策略】按欧亚公允均衡与体彩隔离原则保留优势方独赢（参见 [10-multi-book-consensus-collapse](multi-book-consensus-collapse.md) 与 [01-de-vigging-and-oo-epc](../features/de-vigging-oo-epc.md)）。"
  - term: 【本地策略】欧指热门赔率拉升且平博同步跟拉，但去水绝对胜率仍稳居榜首且亚盘坚守实盘低水
    why: 【本地策略】将该走势列入去泡沫候选，按同场公允贴水复核。
    instead: "【本地策略】结合去水胜率主权与亚盘净胜球底线保留优势方正路（参见 [03-asian-handicap-and-euro-mapping](../features/asian-handicap-euro-mapping.md) 去泡沫与弃守双态辨析）。"
---

# 战法 03：欧亚背离高位出货型（Constantinou 跨市场均衡破裂）

## 条件树：适用、支持、反证与结论

1. **适用入口**：欧指造热与亚盘净胜球防守不一致。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹与欧亚精确折算背离审计表)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#四反证警戒线-falsifiers)检查真实设防、弃守或其他分流；反证成立时沿原文指明的替代解释处理，不继续套用本树。
4. **条件性结论分支**：支持证据完整且原有反证未触发，才进入[落槌与次选防线](#三落槌与次选防线)；保留其中全部例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、做市商精算机理与跨市场无套利边界推导

【论文方法】Constantinou 的亚盘结算矩阵给出全赢、全输、半赢、半输及走水的判断。Hegarty 与 Whelan 指出，含走水的双边赔率不能单独识别所有结算概率。Goto 等提供从完整三项报价提取概率估计的方法。[^constantinou_2022_ah_1x2][^hegarty_whelan_2023][^goto_2026_oo_epc]

【本地策略】受结算和跨市场比较方法启发，将 1X2 热门单降、亚盘未跟进或同档升水列为待复核分歧。按同场完整欧指与所需净胜球分项概率计算动态公允贴水。

### 1.1 四分之一复合盘（Quarter-Goal Split）精确数学期望与无套利恒等式（Constantinou 2022）

设 $D$ 为让球方的全场净胜球，$p_H=P(D\ge1)$、$p_D=P(D=0)$、$p_A=P(D\le-1)$、$p_{+1}=P(D=1)$、$p_{\ge2}=P(D\ge2)$。下列关系由亚盘拆分结算及零期望净收益定义推出。[^constantinou_2022_ah_1x2]

$$\mathbb{E}[R(-0.25)] = p_H w_{\text{AH}} - 0.5 p_D - p_A = 0 \implies w_{\text{fair}}(-0.25) = \frac{p_A + 0.5 p_D}{p_H} = \frac{1 - p_H - 0.5 p_D}{p_H} \tag{1a}$$

$$\mathbb{E}[R(-0.50)] = p_H w_{\text{AH}} - (p_D + p_A) = 0 \implies w_{\text{fair}}(-0.50) = \frac{1 - p_H}{p_H} = O_{1\text{X}2}^{\text{fair}} - 1 \tag{1b}$$

$$\mathbb{E}[R(-0.75)] = p_{\ge 2} w_{\text{AH}} + 0.5 p_{+1} w_{\text{AH}} - (p_D + p_A) = 0 \implies w_{\text{fair}}(-0.75) = \frac{p_D + p_A}{p_{\ge 2} + 0.5 p_{+1}} = \frac{1 - p_H}{p_H - 0.5 p_{+1}} \tag{1c}$$

$$\mathbb{E}[R(-1.00)] = p_{\ge 2} w_{\text{AH}} - (p_D + p_A) = 0 \implies w_{\text{fair}}(-1.00) = \frac{1 - p_H}{p_H - p_{+1}} \tag{1d}$$

### 1.2 欧亚跨市场背离张力算子 $\Delta_{\text{AH-1X2}}$ 与抽水剪刀差套利诱杀

令 $\boldsymbol{\theta}$ 包含同场去水三项概率和必要的净胜球分项概率。由式 (1a)–(1d) 定义**欧亚跨市场贴水背离张力算子 $\Delta_{\text{AH-1X2}}$** 与**跨市场隐含胜率差 $\Delta p_{\text{AH-1X2}}$**（详见 [asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)）：

$$\Delta_{\text{AH-1X2}}(h) = w_{\text{actual}}(h) - w_{\text{fair}}(h\mid\boldsymbol{	heta}), \qquad \Delta p_{\text{AH-1X2}} = p_H^{\text{AH}}(h, w_{\text{actual}}) - \pi_H^{\text{1X2}} \tag{2}$$

【论文实证】Hegarty 与 Whelan 的样本包含 84,230 场同场 1X2 与亚盘。Tables 3、7 的样本事前期望亏损率分别为 6.46% 与 3.61%。这两个数来自研究样本的计算口径。[^hegarty_whelan_2023]

【假设数值算例】给定让球方胜率 `64.5%`、恰好净胜一球率 `24.0%`，一球盘公允贴水为 `0.355/(0.645−0.240)≈0.877`，半一盘公允贴水为 `0.355/(0.645−0.120)≈0.676`。若半一实盘贴水 `0.98`，残差约 `+0.304`。本卡把 `+0.08` 留作【本地策略】的参考线索。

---

## 二、盘赔微观指纹与欧亚精确折算背离审计表

1. 【本地策略】**欧亚折合错位（欧亚精确转换对标机位报警）**：
   - 【本地策略】按公式估计相邻盘口公允贴水后，核对实际档位和水位。仅凭 `62%` 独赢概率无法确定一球盘公允贴水。
   - 【本地策略】或欧指单边连降主胜，亚盘同档位贴水却逆势上浮至 $1.00 \sim 1.09$ 满水（$\Delta_{\text{AH-1X2}} \ge +0.08$）。
2. 【本地策略】**尖锐账本与商业账本背离**：
   - 【本地策略】零售商业庄（威廉、立博、Bet365）大幅压低热门欧指吸筹；
   - 【本地策略】尖锐做市商平博欧指高于商业庄均值，且亚盘拒绝降水位设防（详见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md)）。
3. 【本地策略】**进球上限与波胆交叉封锁**：
   - 【本地策略】大小球死卡 `2.25 / 2.50` 中高水，拒绝为热门大比分穿盘提供总进球空间；Crown 波胆中 `1:1` 与 `0:1` 暗降设防。

### 表 1：【假设数值算例】用概率和结算计算贴水差

| 盘口 | 给定概率 | 公允贴水 | 示例实盘贴水 | 实盘减公允 |
| :--- | :--- | ---: | ---: | ---: |
| 【假设数值算例】`-0.25` | 胜 `41.5%`、平 `28.0%`、负 `30.5%` | 1.072 | 1.04 | −0.032 |
| 【假设数值算例】`-0.50` | 胜 `48%` | 1.083 | 1.04 | −0.043 |
| 【假设数值算例】`-0.75` | 胜 `64.5%`、净胜一球 `24%` | 0.676 | 0.98 | +0.304 |
| 【假设数值算例】`-1.00` | 胜 `64.5%`、净胜一球 `24%` | 0.877 | 0.94 | +0.063 |

### 表 2：【本地策略】欧亚背离、去泡沫与补档分流

| 跨市场演化维度 | 形态 I：欧降亚升逆向背离（本战法核心出货） | 形态 II：初盘散户泡沫挤出（De-bubbling 假背离） | 形态 III：早盘亚盘滞后临盘补档（真防正路） |
| :--- | :--- | :--- | :--- |
| 【本地策略】**商业庄 1X2 轨迹** | 单边下调热门独赢 $\Delta O_H \in [-0.08, -0.18]$ | 初盘低开后回升 $\Delta O_H \in [+0.06, +0.12]$ | 早盘先降独赢，临盘维持低赔封锁 |
| 【本地策略】**尖锐平博 双线报价** | 1X2 高于商业庄；**亚盘同档升水 $\Delta w \ge +0.08$** | 1X2 与亚盘同步微幅回调后企稳，去水胜率居首 | **临盘 3h 内亚盘跨档补升（如 `-0.75 \to -1.0 @ 0.84`）** |
| 【本地策略】**欧亚背离算子 $\Delta_{\text{AH-1X2}}(t_{\text{latest}})$** | **终盘背离扩大至 $\Delta_{\text{AH-1X2}} \ge +0.12 \sim +0.30$** | 终盘背离收敛归零 $\lVert \Delta_{\text{AH-1X2}} \rVert \le 0.04$ | 终盘背离彻底消除 $\Delta_{\text{AH-1X2}} \le -0.02$（超额设防） |
| 【本地策略】**同场报价交叉核对** | 欧指单降与亚盘高水持续分歧 | 复核同场公允贴水及让球方概率排序 | 比较补档后各机构的结算风险 |
| 【本地策略】**大小球与 Skellam $(T, D)$ 耦合** | 大小球死卡 `2.25/2.5` 高水，压缩净胜球方差 | 大小球维持实盘中低水，进攻预期未受损 | 大小球同步升档压低大球贴水，释放穿盘空间 |
| 【本地策略】**十步推演标准裁决** | **100% 服从亚盘防守底线 $\to$ 锁受让方下盘 + 防冷平** | **剥离早期情绪溢价 $\to$ 按终盘实盘去水胜率顺正路** | **改判 [tiered-defense-mismatch](tiered-defense-mismatch.md) 顺庄正路** |

---

## 三、落槌与次选防线

- 【本地策略】**让球防守优先律**：欧亚冲突时，100% 服从亚盘防守底线，直接锁定**受让方让胜/让负（下盘）**；
- 【本地策略】**胜平负落槌**：首选**平局**或**受让方爆冷独赢**；当契约卡定性为“诱客/主受让保护”时，胜平负双选必须强制配【主胜 + 平】，严禁反选【平 + 负】把受让方独赢排除在篮子外。
- 【本地策略】**双线损耗审计**：分别验证 1X2 和亚盘的样本外表现。贴水残差仅用于提出待检验假设。
- 【本地策略】**四分盘结算**：`+0.75` 在受让方净负一球时输半，打平或赢球时全赢。比较两种玩法时应分别计算条件损益。
- 【本地策略】**次选防线与比分收敛**：若欧指平赔同步下压（$\le 3.35$）且大小球卡在 `2.25` 球，比分首选 `1:1 / 0:0`；若欧指平赔高企（$\ge 3.60$）而受让方独赢获平博暗降支撑，须严防 `0:1 / 1:2` 受让方直接爆冷赢球，次选仅保留优势方 `1:0` 赢半走水防线。

---

## 四、反证警戒线 (Falsifiers)

- 【本地策略】**临盘补档压水证伪**：若临盘 3 小时内平博与皇冠亚盘补升一档（与同场结算重算后的贴水对照）并将贴水压入 $\le 0.85$ 低水，说明属于早盘亚盘滞后、临盘真实补防，出货假设立即证伪（参见 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)）。
- 【本地策略】**体彩低开隔离**：先在同一外围机构内做欧亚对标，零售价格单独去水与比较。体彩返还率假设及裸赔算例见 [抽水差与销售状态](crushing-vig-suppression.md)。
- 【本地策略】**整数盘走水复核**：若亚盘升入 `-1.00 @ 0.94`，需要用恰好净胜一球的概率计算式（1d）。独赢赔率 `1.50` 或一球盘走水本身不足以判定欧亚零背离。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[false-favorite-trap](false-favorite-trap.md)、[multi-book-consensus-collapse](multi-book-consensus-collapse.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^constantinou_2022_ah_1x2]: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks。arXiv:2003.09384v2。PDF 第 4–5 页 Tables 1–3 为亚盘整球、半球、四分球的结算。
[^hegarty_whelan_2023]: Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets。MPRA 116925。PDF 第 15、28 页 Tables 3、7 为期望与实际亏损率，第 18–19 页为亚盘识别与拆分，第 27 页 Table 6 为盘型分组。
[^goto_2026_oo_epc]: Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models。arXiv:2604.17194v1。PDF 第 5 页为 Algorithm 5 与 Proposition 3，第 8–9 页为 Tables 1–4 与 Figure 1。
