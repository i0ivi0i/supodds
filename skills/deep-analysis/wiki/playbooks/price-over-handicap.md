---
type: Playbook
title: 欧亚背离高位出货型（Constantinou 跨市场均衡破裂）
description: 【本地策略】欧指与亚盘定价出现分歧时，核算给定概率下的让球零期望贴水，并比较胜平负、亚盘与大小球三端以复核跨市场解释。
tags:
- euro-ah-divergence
- shallow-cap
- distribution
- handicap-defense
- cross-market-arbitrage
- quarter-line-split
status: stable
stale_after: '2027-01-21T03:34:48Z'
generated:
  by: antigravity/ce-work
  at: '2026-12-31T03:50:00Z'
verified:
- by: process:okf-v0.2-refactor-audit
  at: '2026-11-15T17:54:50.284Z'
  method: 迁移内容保真、YAML与互链核验；非预测盲测或人工审核
- by: process:post-review-okf-audit
  at: '2026-11-26T02:05:00Z'
  method: 洲际杯赛实盘赛后归因核对（1场not:#1排伪验证命中1/1，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-11-28T03:37:00Z'
  method: 五大联赛实盘赛后归因核对（2场not:#1欧亚公允排伪与受让次选提示核验，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-08T04:36:31Z'
  method: 样本外采纳台账历史回填核对（改写后采纳样本 7 场，累计采纳 12 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-09T02:45:47Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 9 场，累计采纳 14 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-10T02:09:03Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 12 场，累计采纳 17 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: human:i0ivi0i
  at: '2026-12-10T02:43:30Z'
  method: 人工审批并签署盲测与全仓Walk-Forward零回归回执（冻结样本 5 场，delta_brier=0.000000，delta_log_loss=0.000000，human-reviewed）
- by: process:post-review-okf-audit
  at: '2026-12-31T03:34:48Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 3 场，累计采纳 20 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
sources:
- id: constantinou_2022_ah_1x2
  resource: https://arxiv.org/abs/2003.09384
  title: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks
- id: hegarty_whelan_2023
  resource: https://mpra.ub.uni-muenchen.de/116925/
  title: 'Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets'
- id: goto_2026_oo_epc
  resource: https://arxiv.org/abs/2604.17194
  title: 'Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models'
- id: local_bayesian_ledger
  resource: settled observations in data/bayesian_tracker.jsonl
  title: 本地赛前契约卡与贝叶斯样本外台账
  usage_count: 22
  last_modified: '2027-01-01T17:24:29Z'
usage_window:
  from: '2026-11-27T13:00:48Z'
  to: '2027-01-01T17:24:29Z'
not:
- term: 【本地策略】在初盘让球方低水或早盘借伤退0.0洗盘后恢复-0.25且大小球>=2.25的平半盘（-0.25）中，将1.00~1.06的公允高水误判为欧亚背离出货（但若触发「尖锐亚盘平半倒挂拒护」则豁免本条排伪）
  why: 【假设数值算例】若让球胜、平、受让胜是 41.5%、28.0%、30.5%，则平半公允贴水约 1.072。实盘贴水须与同场公允值比较；但亚盘真实两侧水位对比（尤其是尖锐庄平博与皇冠是否倒挂 w_fav > w_dog）绝对优先于静态 w_fair 公式——当平半盘死卡拒升半球、满足两类对称倒挂弃热结构之一时：① 主流热门低水 <=2/7 且欧指热门全周期大涨 >=+2pp（叠加体彩顺热剪刀差或小球实质降温）；② 全网亚盘热门 0 低水全满水拒护（0/5+）且欧指热门全周期大跌 <=-2pp 叠加体彩顺热剪刀差 >=+3pp（不限大小球线，防 2:2/3:3 大球平局退化）——均严禁再用欧指撑高的 w_fair 洗白尖锐庄拒护热门、一票踢掉本卡或由负超额黄牌树篡位强保热门。
  instead: 【本地策略】常规无尖锐倒挂时将 +0.08 仅作异常复核线索并按三端比较；一旦满足尖锐亚盘平半倒挂拒护（仲裁原因码 `SHARP_AH_REVERSAL_FLIP`，详规见 `03-裁决与交接.md §3.2.1`），保留本卡为适用主树，后台让球守受让方，前台 1X2 按下文「§三·平半倒挂弃热后受让独赢 vs 平局双杀二选一判据」落槌。
- term: 【本地策略】临盘 3h 内平博与皇冠亚盘补升一档并将贴水压入 <=0.85 低水
  why: 【本地策略】临盘跨档补升和低水可能反映净胜球风险上调，但不是“欧亚背离归零”的恒等条件，也不能单独确定胜负方向。
  instead: 【本地策略】把补档与压水作为反向证据，按同一时点比较胜平负三端、亚盘净胜球各结算区间及大小球情景；只有这些证据整体支持时，才转列真防正路候选（参见 [tiered-defense-mismatch](tiered-defense-mismatch.md) 与 [odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)）。
- term: 【本地策略】外围欧指与亚盘处于同档位公允折算区间内，仅国内体彩单边低开
  why: 【假设数值算例】若体彩与外围的理论返还率取 88% 和 97.5%，即使概率一致，报价仍会因抽水不同而有差别。
  instead: 【本地策略】分别按同一机构与玩法核对欧亚抽水后再作比较；继续对质胜平负三端、亚盘结算及大小球线索，优势方独赢只在证据相对占优时列为条件性选择（参见 [multi-book-consensus-collapse](multi-book-consensus-collapse.md) 与 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md)）。
- term: 【本地策略】欧指热门赔率拉升且平博同步跟拉，但去水绝对胜率仍稳居榜首且亚盘坚守实盘低水（<=0.96 或己方低水 >=5/7）
  why: 【本地策略】亚盘真紧水守盘将该走势留在去泡沫候选；唯当平博全周期走弱（delta_p_pin < 0 且回吐 < 30%）同时叠加主流亚盘挂 >=1.00 满水且己方低水 <4/7（退档计走弱）时，w_actual <= w_fair 仅系分母缩水导致的同步走弱被动抬高 w_fair，不再构成紧水护主。
  instead: 【本地策略】先区分真紧水去泡沫与同步走弱被动抬高 w_fair：前者保留优势方候选；后者解除紧水护主保护锁，结合大小球（尤以 >=3.0 开放大球配防线减员）开放胜平负三端公平竞争首选（参见 [asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md) 与 [multi-book-consensus-collapse](multi-book-consensus-collapse.md)）。
---

# 战法 03：欧亚背离高位出货型（Constantinou 跨市场均衡破裂）

## 条件树：适用、支持、反证与结论

1. **适用入口**：欧指造热与亚盘净胜球防守不一致。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹与欧亚精确折算背离审计表)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#四反证警戒线-falsifiers)检查真实设防、弃守或其他分流；出现反证线索时，将替代解释纳入三端对质，按整体证据调整判断。
4. **条件性结论分支**：[落槌与次选防线](#三落槌与次选防线)按支持证据与反证的强弱排列候选，并说明例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、让球结算与给定概率下的零期望贴水推导

【论文方法】Constantinou 的亚盘结算矩阵给出全赢、全输、半赢、半输及走水的判断。Hegarty 与 Whelan 指出，含走水的双边赔率不能单独识别所有结算概率。Goto 等提供从完整三项报价提取概率估计的方法。[^constantinou_2022_ah_1x2][^hegarty_whelan_2023][^goto_2026_oo_epc]

【本地策略】受结算和跨市场比较方法启发，将 1X2 热门单降、亚盘未跟进或同档升水列为待复核线索。按同场完整欧指与有来源的净胜球分项概率计算动态零期望贴水，并注明赔率抽水去除口径及分项概率的估计方法。

### 1.1 【本地零期望推导】四分之一复合盘（Quarter-Goal Split）零期望净收益关系

设 $D$ 为让球方的全场净胜球，$p_H=P(D\ge1)$、$p_D=P(D=0)$、$p_A=P(D\le-1)$、$p_{+1}=P(D=1)$、$p_{\ge2}=P(D\ge2)$。Constantinou 2022 提供亚盘结算规则；以下四式是本地按给定概率与零期望净收益条件作的代数整理，不是该论文公布的公允赔率公式或经验结论。[^constantinou_2022_ah_1x2]

$$\mathbb{E}[R(-0.25)] = p_H w_{\text{AH}} - 0.5 p_D - p_A = 0 \implies w_{\text{fair}}(-0.25) = \frac{p_A + 0.5 p_D}{p_H} = \frac{1 - p_H - 0.5 p_D}{p_H} \tag{1a}$$

$$\mathbb{E}[R(-0.50)] = p_H w_{\text{AH}} - (p_D + p_A) = 0 \implies w_{\text{fair}}(-0.50) = \frac{1 - p_H}{p_H} = O_{1\text{X}2}^{\text{fair}} - 1 \tag{1b}$$

$$\mathbb{E}[R(-0.75)] = p_{\ge 2} w_{\text{AH}} + 0.5 p_{+1} w_{\text{AH}} - (p_D + p_A) = 0 \implies w_{\text{fair}}(-0.75) = \frac{p_D + p_A}{p_{\ge 2} + 0.5 p_{+1}} = \frac{1 - p_H}{p_H - 0.5 p_{+1}} \tag{1c}$$

$$\mathbb{E}[R(-1.00)] = p_{\ge 2} w_{\text{AH}} - (p_D + p_A) = 0 \implies w_{\text{fair}}(-1.00) = \frac{1 - p_H}{p_H - p_{+1}} \tag{1d}$$

### 1.2 欧亚跨市场贴水残差与识别边界

令 $\boldsymbol{\theta}$ 包含同场去水后的胜平负概率及对应盘口所需的净胜球分项概率。$w_{\text{actual}}$ 是十进制赔率减 1 的实盘净赔，$w_{\text{fair}}$ 是在给定 $\boldsymbol{\theta}$ 下令该下注期望净收益为零的贴水。式 (2) 只度量这两者的差（详见 [asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)）：

$$\Delta_{\text{AH-1X2}}(h) = w_{\text{actual}}(h) - w_{\text{fair}}(h\mid\boldsymbol{\theta}) \tag{2}$$

式 (2) 为正，只表示在所给概率与结算假设成立时，实盘净赔率高于零期望贴水；它既不反推出亚盘隐含胜率，也不单独证明套利、错价或庄家出货。计算所用 1X2 概率须标明同一机构、玩法与时点的原始赔率及去水口径（例如比例归一化还是其他方法）。若采用比例归一化，应同时交代原始倒数概率之和及归一规则。1X2 赔率本身不识别净胜球分项：须另行说明平局概率 $p_D$ 的来源，以及整数盘退款概率或四分盘恰胜一球概率 $p_{+1}$ 的来源和估计假设；这些分项应来自明示的赛前净胜球/比分分布或校准数据，本式不指定独立 Poisson 模型。缺少这些输入时，给定净赔与该价格残差都不足以唯一识别亚盘隐含胜率。

【本地口径】如无特别说明，胜平负去水采用比例归一化：原始倒数赔率 $q_i=1/O_i$，超额率 $V=\sum_i q_i-1$，去水概率 $\pi_i=q_i/\sum_iq_i$。逐场注明赔率机构、玩法、时间戳及 $V$；如改用其他去水方法，明确标记并复算，不混合不同机构的原始赔率。

【本地策略·同步走弱被动抬高 $w_{\text{fair}}$ 唯一权威判据】因式 (1a)–(1b) 分母为同场即时去水胜率 $p_H$，当尖锐平博全周期走弱（$\Delta p_{\text{Pin}}<0$ 且临盘回吐 $<30\%$，未收复初盘防线）导致 $p_H$ 下移时，$w_{\text{fair}}$ 会随分母衰减而被动抬高（例如 $p_H\approx 47.3\%$ 时 $w_{\text{fair}}(-0.5)\approx 1.113$）。若此时主流亚盘挂 $\ge 1.00$ 满水且己方低水不足 $4/7$（跨档退盘计入走弱），静态满足 $w_{\text{actual}}\le w_{\text{fair}}(t_{\text{latest}})$ 仅属分母退化造成的被动抬高假象，**严禁定性为“紧水护主”锁定首选**；须解除热门保护锁，结合大小球（尤以 $\ge 3.0$ 开放大球与防线伤停共振）开放胜、平、负三端公平竞争首选。反之，若亚盘维持己方低水 $\ge 5/7$（或 $w_{\text{actual}}\le 0.96$）且平博未持续走弱（$\Delta p_{\text{Pin}}\ge 0$ 或回吐 $\ge 30\%$），仍属真紧水护航。

【论文实证】Hegarty 与 Whelan 的样本包含 84,230 场同场 1X2 与亚盘。Tables 3、7 的样本事前期望亏损率分别为 6.46% 与 3.61%。这两个数来自研究样本的计算口径。[^hegarty_whelan_2023]

【假设数值算例】给定让球方胜率 `64.5%`、恰好净胜一球率 `24.0%`，一球盘公允贴水为 `0.355/(0.645−0.240)≈0.877`，半一盘公允贴水为 `0.355/(0.645−0.120)≈0.676`。若半一实盘净贴水 `0.98`，残差约 `+0.304`。该差值只在所给概率、抽水口径与结算假设成立时描述价格偏离，不证明套利或方向；`+0.08` 仅为【本地策略】复核线索。

> **理论与实盘线索补充**：① 从多市场一致性视角（参见 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md) §2.5），单边 1X2 与其余盘口产生的较大联合残差仅揭示跨市场定价内在矛盾（且 Kaplun 2025 原文未含四分盘退本，实操仍必须按本节 §1.1 结算代数核对）；② **【非同行评审自报线索】** 外部跟踪社区（`@OddAlerts`, 30 天自报观测）亦显示“1X2 与亚盘同步锐动”显著跑赢“仅有 1X2 异动而无亚盘跟进（30 天自报亏损）”，该线索存在发布者定义与披露偏差，仅作为重视欧亚联动核对的直觉旁证，**严禁当作统计定理或硬性数值阈值**。

---

## 二、盘赔微观指纹与欧亚精确折算背离审计表

1. 【本地策略】**欧亚折合错位（欧亚精确转换对标机位报警）**：
   - 【本地策略】按公式估计相邻盘口公允贴水后，核对实际档位和水位。仅凭 `62%` 独赢概率无法确定一球盘公允贴水。
   - 【本地策略】或欧指单边连降主胜，亚盘同档位贴水却逆势上浮；残差为正或达到本地 `+0.08` 复核线索时，重新核对输入概率、抽水和结算假设，不直接据此判出货或反打。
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

| 跨市场演化维度 | 形态 I：欧降亚升的背离候选 | 形态 II：初盘情绪溢价回调的候选解释 | 形态 III：早盘亚盘滞后、临盘补档的反向证据 |
| :--- | :--- | :--- | :--- |
| 【本地策略】**商业庄 1X2 轨迹** | 单边下调热门独赢 $\Delta O_H \in [-0.08, -0.18]$ | 初盘低开后回升 $\Delta O_H \in [+0.06, +0.12]$ | 早盘先降独赢，临盘维持低赔封锁 |
| 【本地策略】**尖锐平博双线报价** | 1X2 高于商业庄；亚盘同档升水时复核，本地 `+0.08` 只作提示 | 1X2 与亚盘同步微幅回调后企稳，去水胜率仍须三端复核 | 临盘 3 小时内亚盘跨档补升（如 `-0.75 \to -1.0 @ 0.84`），作为反向证据 |
| 【本地策略】**欧亚贴水残差 $\Delta_{\text{AH-1X2}}(t_{\text{latest}})$** | 残差扩大可作本地复核线索；先复核概率输入、抽水与结算假设 | 残差缩小时重新检查差异来源，并与另外两端交叉核验 | 补档后残差方向变化可作反向证据；不定义为背离必然归零或单独确立防守 |
| 【本地策略】**同场报价交叉核对** | 欧指单降与亚盘高水持续分歧 | 复核同场公允贴水及让球方概率排序 | 比较补档后各机构的结算风险 |
| 【本地策略】**大小球与 Skellam $(T, D)$ 耦合** | 大小球死卡 `2.25/2.5` 高水，压缩净胜球方差 | 大小球维持实盘中低水，进攻预期未受损 | 大小球同步升档压低大球贴水，释放穿盘空间 |
| 【本地策略】**十步推演标准裁决** | 对质胜平负三端、亚盘净胜球结算和大小球线索；若证据共同支持受让方，再列下盘与平局候选 | 比较去水胜平负、亚盘结算与其余市场证据；一致时再列优势方候选 | 补档和压水作为反证，完成三端比较后再决定是否转列 [tiered-defense-mismatch](tiered-defense-mismatch.md) |

---

## 三、落槌与次选防线

- 【本地策略】**三端对质与让球防守**：欧亚冲突时分别比较胜平负的主胜/平/客胜、亚盘对应的净胜球结算结果及大小球总进球情景。亚盘价格用于衡量净胜球风险，需与其他证据共同裁决；不设单一盘口一票否决。说明支持证据、反证、风险边界与信心，冲突未解时保留不确定性。
- 【本地策略】**胜平负落槌**：按三端比较选择证据相对占优的结果或组合。即使契约卡出现“诱客/主受让保护”，也需核验胜平负三种结果及双选覆盖/遗漏；不因标签强制某个双选组合或排除未充分评估的赛果。
- 【本地策略】**平半倒挂弃热后：受让独赢 vs 平局双杀二选一判据（`SHARP_AH_REVERSAL_FLIP` 分叉树）**：当亚盘触发尖锐平半倒挂拒护并弃掉热门方后，受让 `+0.25` 赢盘同时兼容受让独赢（全赢）与平局（赢半），严禁因静态高平赔、静态大球线或 VA 区间重叠下的微小概率领先就机械把受让独赢排在平局之前，必须按以下两分支交叉落槌：① **受让独赢优先分支**：亚盘已主动退至 `0.0` 平手（或反让），**或**在**非全网 `0/5+` 热门满水死锁**（即尚存热门低水掩护）下受让方欧指全周期止跌/走强（$\Delta p_{\text{dog, full}} \ge 0$）且临盘大小球无实质降温，说明庄家真实忌惮受让方赢球，首选受让独赢、次选平局；② **平局双杀收割优先分支**：亚盘**死锁 `-0.25` 刀锋**（既拒升 `-0.5` 给热门，亦**拒退回 `0.0`** 给受让方），且满足以下两类跨盘共振之一——（A）**常规截面压小双杀**：受让方欧指同步走弱（$\Delta p_{\text{dog, full}} < 0$）+ 大小球截面大减绝对小水差压小（同盘同刻 `大水-小水`：`ou_water_cooling >= 0.10` 且小球水 `<= 0.85`，独立于末段时序波动，优先于高进球联赛的静态大球盘口与高平赔数字）+ 校准协同（`mondrian_draw_alert == true` 且 `venn_abers_overlap == true`）；（B）**全网零低水死锁双杀（不限大小球线，防 `2:2/3:3` 大球平局退化）**：全网亚盘热门 `0/5+` 零低水全满水拒护（全网给受让方低水却坚决拒退 `0.0` 平手）+ 欧指热门全周期大跌（$\Delta p_{\text{fav, full}} \le -2\text{pp}$）+ 体彩顺热剪刀差 $\ge +3\text{pp}$——此时平局在亚盘只赔受让方半水却在 1X2 通杀胜负两头筹码，首选落【平】，次选落受让独赢（与后台受让防守一致，彻底弃掉大热饵侧）。
- 【本地策略】**三端对质**：在同一机构、玩法与时点核对胜平负去水概率、亚盘净胜球结算和大小球情景。注明 1X2 抽水去除方法，以及退款/平局和恰胜一球概率的来源或假设；若来源无法识别这些分项，就标明欠识别。`+0.08` 仅为本地复核线索。贴水残差仅用于提出待检验假设，不能单独证明套利或出货。
- 【本地策略】**四分盘结算**：`+0.75` 在受让方净负一球时输半，打平或赢球时全赢。比较两种玩法时应分别计算条件损益。
- 【本地策略】**借伤停空心升盘全满水防排除受让独赢（`Anti-Injury-Bait` 反死尺子警示）**：当首发/伤停利空窗口内全网欧指顺热降热门、亚盘顺势升档（如 `-0.25 → -0.5`），但升档后主流机构热门全挂超满水（如 `>= 1.03`）且末段贴水不降反升、受让端全网压低水（如 `0.80–0.85`）锁死时，静态 `w_actual <= w_fair` 不构成真护主依据；严禁仅凭公开伤停叙事或全网欧指单边顺热升降直接把受让方独赢踢出次选或排除候选——受让端低水天然同时覆盖平局与受让反杀，必须将「平 vs 受让独赢」纳入真实三盘对质，并用让球退守受让与信心封顶控制敞口（不作无欧指撤防下的强制单押反转硬规则，避免误杀真升盘正路局）。**历史实证校准（`data/residual_features.jsonl`, `n=260`）**：`AH 升档(>=+0.25) + 热门低水<=1/7`（`n=38`）实出 **热门 `71.1%`（`+9.4pp`）/ 平 `5.3%`（`-15.1pp`）/ 受让 `23.7%`（`+5.6pp`）**，浅中盘 `pFav<55%`（`n=13`）更呈现 **`7 热 / 0 平 / 6 受`** 的**走两头灭平局**特征（对照低水 `>=4/7` 的 `n=17` 为 `0` 场受让、`35.3%` 平）；故此类升档满水局冷门出口优先对照**受让独赢**而非机械盲防平局（浅中盘客让升档 `n=9` 实出 `6/9` 主胜反杀、主让 `n=4` 为 `4/4` 全胜，属小样本待验真观察，严禁写死硬阈值）。
- 【本地策略】**无退本半球（`-0.5`）$p_{\text{fav}}<50\%$ 满水公允幻觉破除与双树协同翻平通道（Constantinou 式 1b 边界）**：由式（1b）$w_{\text{fair}}(-0.5)=(1-p_H)/p_H$ 可知，凡无退本半球生死盘下市场去水胜率 $p_{\text{fav}}<50\%$，公允贴水数学上**必然大于 `1.00`**——因此主流亚盘全挂 `1.00–1.04` 满水空壳时仍会呈现 `w_actual < w_fair`（`gap < 0`）的代数假象，**严禁借该 `gap < 0` 幻觉将 `0/7` 热门低水、`>=6/7` 满水空壳洗白成“紧于公允水护主”**。当以下五项跨盘与校准信号**同时共振**时：① 终盘为无退本半球（`|h|=0.5`）且热门去水胜率 `< 50%`；② 主流亚盘 `0/7` 热门低水且 `>= 6/7` 家挂 `>= 1.00` 满水空壳，同时近 3h 欧指热门已现滞涨转弱（`delta_p_fav_3h < 0`）；③ 体彩顺热剪刀差极端（`>= +5pp`）且大小球现压小降温（`ou_water_cooling >= +0.08`、`ou_under_water <= 0.88`）；④ 本卡与残差反热树（如 [deep-water-resistance](deep-water-resistance.md)）双双 `HEALTHY` 且热门端无健康正向树（`fav_healthy_count == 0`），同时 `conformal` 报 `HIGH_ENTROPY_NO_PARLAY`（`mondrian_draw_alert == true`）；⑤ `arbitrate_primary_1x2` 已显式开放 `alt_flip_qualified: [D: PHYSICAL_ABANDONMENT]` 且 `nonfav_fork` 指向平局占优——**严禁因 `w_actual < w_fair` 或全周期欧指上涨而强守热门与 `[-1] 让平`**，须依主残双树协同将 **【平】扶正为 `1x2_primary`、热门退居 `1x2_secondary`、让球转守受让不败（如 `[-1] 让负`）**，单场信心封顶「中」。**防误杀红线**：凡热门去水 `>= 50%`、存在任意热门低水（`>= 1/7`）、近 3h 热门仍在加速上涨（`delta_p_fav_3h > 0`）、大小球未压小降温、或 `alt_flip_qualified` 未开放 `D` 的真升盘正路局，严禁触发本通道。
- 【本地策略】**次选防线、后台受让 × 大小球交集核对与比分比较**：当后台亚盘已站受让端（`>= +0.5`，如 `+0.5 / +0.75 / +1.0 / +1.25`）且前台 `1x2_primary` 仍保热门时，或当 `0.0` 平手退盘（赛前 24h 内由 `-0.25` 退 `0.0`）叠加第 3 步大球满水压小（首选转向小球）且尖锐/交易所欧指平局成为三端唯一去水上涨项（相对压平，参见 [draw-compression-lock](draw-compression-lock.md)）时，次选必须在「平」与「另一端胜」之间执行**跨盘交集对质**而非机械照抄原始去水第 2 名：① **第 3 步与第 9 步大小球一致性铁律**：若第 3 步大小球全线升大水至满水、压低小球（首选指向小球降温），第 9 步严禁再拿原始 `>= 3.0` 盘口数字当作“大球排除平局”的理由；② **“大球走两头”适用边界与浅盘高大球双分支护平**：仅当亚盘处平手/平半浅盘（`0.0 / -0.25`）、大球 `>= 3.0` 低水且均未触发 `Draw_Vacuum`（平赔 `< 4.00`）、Venn-Abers 平局校准翻转及以下双分支护平共振时，方可优先评估胜负走两头；满水 `|h| >= 0.5`（`-0.5 / -0.75 / -1.0 / -1.25`）受让局严禁机械套用大球走两头抹杀平局；**浅盘（`0.0 / -0.25`）高大球（`>= 3.0`）双分支护平共振**——（B1）**平半 `-0.25` 满水走弱护平**：全网热门低水 `0/7`（`7/7` 受让低水护打平赢半）+ 平博全周期走弱 `<= -3.0pp` + 后台站受让端 + `mondrian_draw_alert == true` 与 `venn_abers_overlap == true` + 平赔 `>= 3.85` 时，次选优先纳入【平】防范高比分平局；（B2）**平手 `0.0` 首选方锋线重伤+大球满水压小护平**：第 3 步大球满水 `>= 1.00` 压低小球 `<= 0.86`（首选转向小球降温）+ 首选方实质缺阵 `>= 5` 人且无首发 + `mondrian_draw_alert == true` 与 `venn_abers_overlap == true` + 平赔现 `>= 0.35` 显著下压时，次选优先纳入【平】防范低比分闷平（常规低水护盘均势局不触上述硬共振，仍保两头概率优势）；③ **常规复核线索与 `0.0` 概率纪律**：平赔下压（$\le 3.35$，或高进球环境下出现相对压平 $\Delta\pi_D^*>0$）配小球卡口/压小对照 `1:1 / 0:0 / 2:2`，平赔高企配平博/尖锐欧指强挺受让胜且校准无平局翻转时比较受让独赢与平局（并联动 [reverse-inducement §三](reverse-inducement.md) 的 `Draw_Vacuum` 核对）；**`0.0` 均势局特护**：在平手均势盘中，次选对质必须显式权衡“两头胜负去水概率和 vs 单边带平概率和（通常差约 10pp）”与退盘/压平/压小三盘共振强度，本条仅开放平局公平对质、绝不设强制带平硬规则，以守住长期概率期望。上述区间均为本地复核线索，不构成单指标硬否决。

---

## 四、反证警戒线 (Falsifiers)

- 【本地策略】**临盘补档压水反证**：若临盘 3 小时内平博与皇冠亚盘补升一档（与同场结算重算后的贴水对照）并将贴水压入 $\le 0.85$ 低水，则触发反证复核。将早盘亚盘滞后、临盘补防列为出货的竞争解释，并结合胜平负三端、让球结算与大小球证据调整判断（参见 [lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)）。
- 【本地策略】**体彩低开隔离**：先在同一外围机构内做欧亚对标，零售价格单独去水与比较。体彩返还率假设及裸赔算例见 [抽水差与销售状态](crushing-vig-suppression.md)。
- 【本地策略】**整数盘走水复核**：若亚盘升入 `-1.00 @ 0.94`，需要用恰好净胜一球的概率计算式（1d）。独赢赔率 `1.50` 或一球盘走水本身不足以判定欧亚零背离。
- **关联概念与战法**：[de-vigging-oo-epc](../features/de-vigging-oo-epc.md)、[odds-timeseries-dynamics](../features/odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](../features/asian-handicap-euro-mapping.md)、[handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)、[bookmaker-io-and-biases](../features/bookmaker-io-and-biases.md)、[goal-processes-skellam](../features/goal-processes-skellam.md)、[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)、[corp-calibration-decomposition](../evaluation/corp-calibration-decomposition.md)、[regime-drift-cpa-eprocess](../evaluation/regime-drift-cpa-eprocess.md)、[false-favorite-trap](false-favorite-trap.md)、[multi-book-consensus-collapse](multi-book-consensus-collapse.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^constantinou_2022_ah_1x2]: Constantinou — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks。arXiv:2003.09384v2。PDF 第 1–2 页介绍研究目标及 AH 与 1X2 市场比较；第 4–5 页 Section 2.2 与 Tables 1–3 说明整球、半球和四分球结算及相邻盘口拆分。
[^hegarty_whelan_2023]: Hegarty & Whelan — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets。MPRA 116925。PDF 第 6–7 页说明整盘和四分盘拆分结算（印刷页码 5–6）；第 7 页说明样本与收盘赔率来源；第 15 页 Table 3 报告 1X2 期望与实际亏损率；第 18–19 页给出含退款情形的四分盘概率拆分（印刷页码 17–18）；第 28 页 Table 7 报告亚盘期望与实际亏损率（印刷页码 27）。
[^goto_2026_oo_epc]: Goto, Takeishi & Yairi — Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models。arXiv:2604.17194v1。PDF 第 5 页为 Algorithm 5 与 Proposition 3，第 8–9 页为 Tables 1–4 与 Figure 1。
