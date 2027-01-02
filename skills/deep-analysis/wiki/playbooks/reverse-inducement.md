---
type: Playbook
title: 高赔真空冷门型（足球三端赔付敞口）
description: 用足球胜平负的赔率与注码份额核算条件性赔付敞口，并用欧亚和大小球走势检验热门出货与真实设防两种解释。
tags:
- levitt-payout
- draw-vacuum
- cold-upset
- favorite-trap
- behavioral-bias
- corp-reliability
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
  at: '2026-12-08T04:36:31Z'
  method: 样本外采纳台账历史回填核对（改写后采纳样本 5 场，累计采纳 6 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-10T02:09:03Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 6 场，累计采纳 7 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-29T02:00:45Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 3 场，累计采纳 10 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
- by: process:post-review-okf-audit
  at: '2026-12-31T03:34:48Z'
  method: 样本外采纳台账赛后同步核对（改写后采纳样本 5 场，累计采纳 12 场，贝叶斯状态 HEALTHY，machine-confirmed，非人工审核）
sources:
- id: levitt_2004_bookmaker
  resource: https://www.nber.org/papers/w9422
  title: Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER Working Paper 9422, December 2002)
- id: andrikogiannopoulou_2011_bias
  resource: https://crete.aueb.gr/2012/papers/papers%20more%20recent/Andrikogiannopoulou.pdf
  title: Angie Andrikogiannopoulou & Filippos Papakonstantinou — Market Efficiency and Behavioral Biases in the Sports Betting Market (May 2011 working paper)
- id: dimitriadis_2021_corp
  resource: https://doi.org/10.1073/pnas.2016191118
  title: Dimitriadis, Gneiting & Jordan (2021) — Stable Reliability Diagrams for Probabilistic Classifiers (CORP, PNAS 118(8), pp. 1–6)
- id: gilovich_1985_hot_hand
  resource: https://doi.org/10.1016/0010-0285(85)90010-6
  title: 'Gilovich, Vallone & Tversky (1985) — The Hot Hand in Basketball: On the Misperception of Random Sequences (Cognitive Psychology 17(3), pp. 295–314, Table 1–4)'
- id: tversky_1971_small_numbers
  resource: https://doi.org/10.1037/h0031322
  title: Tversky & Kahneman (1971) — Belief in the Law of Small Numbers (Psychological Bulletin 76(2), pp. 105–110)
- id: dmochowski_2026_profit_bias
  resource: https://arxiv.org/abs/2609.06739v1
  title: 'Dmochowski (2026) — The profit-bias identity in sports betting: bookmaker profit as the public''s prediction error (arXiv:2609.06739v1, pp. 1–23, Eq. 10 & S5)'
- id: local_bayesian_ledger
  resource: settled observations in data/bayesian_tracker.jsonl
  title: 本地赛前契约卡与贝叶斯样本外台账
  usage_count: 13
  last_modified: '2027-01-01T14:14:59Z'
usage_window:
  from: '2026-11-28T12:24:24Z'
  to: '2027-01-01T14:14:59Z'
not:
- term: 【本地策略】临盘平赔或冷门端下降约 0.30 或更多，且亚盘同步退档并压低受让水位
  why: 冷门端重新定价，原筹码真空解释需要重审。资金来源须有注码记录才能确认。
  instead: 对照 [欧指与亚盘背离](price-over-handicap.md) 和 [赔率时序](../features/odds-timeseries-dynamics.md)。
- term: 【本地策略】亚盘向热门升深盘、热门端超低水且大小球升至 2.75/3.0 低水，即不经贝叶斯与 VA 校准核对就机械套用本卡或反向机械一票证伪本卡
  why: 低水+大球是热门真防的竞争解释，但也是庄家制造“强队低水烟雾弹”诱导大众极端扎堆（高体彩剪刀差+极端高平赔真空）的常见伪装；若不核对贝叶斯战法健康度与 Venn-Abers 真实校准偏移就机械以本条将健康主树判 `falsified=true`，会把有效杀热信号拱手让给已处 `DRIFT_ALERT` 的正路叙事。
  instead: 对照 [盘层设防](tiered-defense-mismatch.md) 仅作竞争解释并行质询，绝不构成一票自阉证伪；当本卡居贝叶斯 `HEALTHY` 主树、正路树处于 `DRIFT_ALERT`、且 `Venn-Abers` 显著砍低热门概率并大幅抬升平局叠加 `Mondrian` 平局欠覆盖警报与零售极端扎堆时，保留本卡适用资格并与热门平权竞选 `order[0]`。
- term: 【假设数值算例】把赔率达到 3.60 的选项直接认定为赔付敞口最大的一端
  why: 赔付随赔率与注码份额的乘积变化，赔率排序不能代替敞口排序。
  instead: 按三端各自的赔率和注码计算敞口，注码未观测时注明假设。
- term: 【论文边界】仅凭热门名气或假设公众倾向 λ 就断定庄家必杀热门（未见对应调水偏移 θ）
  why: Dmochowski (2026, Eq. 10) 证明庄家超额毛利取决于调水 θ 与公众倾向 λ 的乘积（θ=0 时超额利润归零）；无实质调水或位移证据时单靠热门叙事不可盲反。
  instead: 同场核验平博与主流亚盘/欧指是否存在方向性调水位移，并按主热/客热分组核对，参见 [做市商产业组织](../features/bookmaker-io-and-biases.md)。
---

# 战法 02：高赔真空冷门型（足球三端赔付敞口）

## 条件树：适用、支持、反证与结论

1. **适用入口**：热门低赔拥挤，而高赔端筹码真空与小球空间共同成立。该入口只定位原有适用场景，不单独确定胜负。
2. **支持分支**：逐项核对[盘赔微观指纹](#二盘赔微观指纹与三端乘积敞口核算表)及原有精算矩阵；条件不成立或缺乏证据时，本树适用性未确认。
3. **竞争解释分支**：对照[反证警戒线](#四反证警戒线-falsifiers)检查真实设防、弃守或其他分流；反证成立时沿原文指明的替代解释处理，不继续套用本树。
4. **条件性结论分支**：支持证据完整且原有反证未触发，才进入[落槌与次选防线](#三落槌与次选防线)；保留其中全部例外与对冲边界。
5. **缺证与失效出口**：不能核实支持／反证时标明未覆盖或缺证；不补造概率，不把多棵树引用的同一事实重复当作独立证据。

此树是下文既有论证的导航与分支组织；公式、数值条件、原典和反例仍以下文逐项证据为准。

## 一、做市商精算机理与非清盘均衡优化

### 1.1 论文证据与适用边界

- **Levitt（常引 2004，本卡使用 NBER w9422 工作稿）**：研究线上 NFL 让分选赛竞赛。竞赛等权计分，单场选择无直接现金兑付。Table II 中，客场热门获得同组 68.2% 的选择，按选择计赢盘 47.8%（PDF p. 38）。作者以竞赛代表总体投注及汇总偏好不增加信息为假设，估得期望毛利率从 5.0% 升至 6.16%（PDF p. 21）。[^levitt_2004_bookmaker]
- **Andrikogiannopoulou 与 Papakonstantinou（2011 年 5 月稿）**：一家欧洲庄家的 100 名随机抽样在线投注者、10,852 场唯一足球比赛（PDF p. 8）。作者发现相对少押热门主胜与客胜、相对多押长赔平局（PDF pp. 13、31）。这也是本战法的竞争解释。长赔率本身不能确认平局端注码稀少。球队近期战绩引发的偏见列为未来研究（PDF p. 20）。原表见[论文实证表](../evaluation/levitt-2004-andrikogiannopoulou-2011-tables.md)。[^andrikogiannopoulou_2011_bias]
- **Dmochowski（2026）**：在允许注额分布与赛果相关的三通道毛利恒等式（Eq. 10 / Eq. S5）中，明确超额毛利核心项为调水 $\theta$ 与公众倾向 $\lambda$ 的乘积，若 $\theta=0$ 则即便公众极度拥挤热门，做市商超额利润亦归零（实证源自 1,139 场 MLB 二项让分盘，非足球三项 1X2 直接等价，本地仅作反盲反边界）。[^dmochowski_2026_profit_bias]

### 1.2 【本地策略】三端敞口核算

将固定赔率胜平负视为同一投注池。设 $V$ 为总注码，$w_i$ 为赛果 $i$ 的注码份额，$O_i$ 为该端成交十进制赔率。赛果发生时，含本金的兑付为 $VO_iw_i$，庄家净留存率为 $R_i=1-O_iw_i$。同一端有多笔不同成交价时，$O_i$ 用该端按注码加权的成交赔率。

若用假设概率 $p_i$ 计算，期望留存率为 $1-\sum_i p_iO_iw_i$，其中 $\sum_i p_i=\sum_i w_i=1$。单一结果的低兑付只刻画该结果发生时的账面敞口。赛果概率与注码份额需各自取证。盘口和去水数据可帮助比较竞争解释，无实盘注码时将份额明确标为假设。

## 二、盘赔微观指纹与三端乘积敞口核算表

**【本地策略】** 以下价格与水位是检查盘面的观察标尺。结合时序、跨机构报价和反证使用。只有注码记录能验证筹码集中或真空。

1. **欧亚错位**。比较商业机构热门独赢与亚盘门槛、水位，并比较平博与商业机构在平局和冷门端的去水概率。参考 [欧亚折合](../features/asian-handicap-euro-mapping.md)、[盘口分层](../features/handicap-tier-taxonomy.md) 与 [OO-EPC 去水](../features/de-vigging-oo-epc.md)。
2. **进球空间**。`2.0 / 2.25` 是原策略的小球观察盘位。结合大小球两侧价格评估总进球空间和低比分平局、冷门的相容性。参考 [进球过程](../features/goal-processes-skellam.md)。
3. **高赔与注码**。`3.50–4.20+` 是原策略的高平赔示例，`85%+` 是热门份额的假设条件。将高赔端筹码真空作为待核假设，并与 2011 年稿中的长赔平局相对多押解释对照。[^andrikogiannopoulou_2011_bias]

### 表 1｜【假设数值算例】足球三端敞口与留存率

A 为一组假想胜平负分布。B、C 为各自独立的单端反例。赔率、概率、注码及盘口均为设定值。利润率按设定值逐项计算。

| 场景与赛果 | 十进制赔率 $O_i$ | 假设概率 $p_i$ | 假设注码份额 $w_i$ | 兑付比 $O_i w_i$ | 庄家留存率 $1-O_i w_i$ | 投注者期望收益率 $O_i p_i-1$ | 假设盘口 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| A · 热门主胜 | 1.45 | 58.0% | 86.0% | 1.247 | −24.7% | −15.90% | 亚盘 `-0.75 @ 1.04` |
| A · 平局 | 3.90 | 25.5% | 9.0% | 0.351 | +64.9% | −0.55% | 高平赔情境 |
| A · 冷门客胜 | 5.20 | 16.5% | 5.0% | 0.260 | +74.0% | −14.20% | 大小球 `2.25` |
| B · 热门端 | 1.42 | 68.5% | 76.0% | 1.0792 | −7.92% | −2.73% | 亚盘 `-1.25 @ 0.80`，大小球 `3.0` |
| C · 冷门端 | 3.10 | 29.0% | 28.0% | 0.868 | +13.2% | −10.10% | 冷门赔率回落 |

### 表 2｜【本地策略】行为假设及应查证据

| 解释假设 | 核查方向 |
| --- | --- |
| 热手叙事或外推短期连胜 | 查赔率是否早已重定价。对照 [偏差审计](../evaluation/scoring-and-bias-firewall.md) 与 [大小球及让球背离](ou-handicap-divergence.md)。 |
| 情感偏好或平局回避 | 查本场实际注码。把平局回避和长赔平局相对多押列为竞争解释，比较去水概率时只把它视为价格证据。 |
| 亏损后追注 | 需要账户历史才能识别。仅有晚场或高赔时不判定追损，另查 [首发信息时序](../features/lineup-bayesian-dynamics.md)。 |

## 三、落槌与次选防线

**【本地策略】** 条件树支持分支充分时，将平局或受让方独赢纳入胜平负对质，逐项说明另两端为何较弱。**高平赔大球走两头 + VA 反转受让独赢通道（`CALIBRATED_UNDERDOG_REVERSAL`）**：当浅盘（`|h| <= 0.25` 且未向热门升盘）同时满足五重跨盘条件——① 高平赔（`draw_odds_top5 >= 3.60`）与开放大球（`ou_line >= 3.0`）形成表观走两头格局（**反死尺子警示**：若处于 `0.0` 平手盘且亚盘出现脉冲试升即退拒升、临盘大小球冲高回落降温 `delta_over_late > 0` 或交易所/本土哨兵显著压平，严禁把高平+大球机械当作“排除平局”——`0.0` 盘打平全额走水零亚盘赔付，庄家恰可借高平赔驱赶筹码至胜负两头并在 `1:1 / 2:2` 通杀 1X2）、② 全周期欧指热门走弱（`delta_p_fav_full <= -0.02`）且受让方净涨（`delta_p_dog_full >= +0.015`）、③ 体彩顺热剪刀差（`sporttery_scissors_gap >= +0.02`）证实零售追热、④ 因果 Venn-Abers 校准（`n_cal >= 50`）已把该受让方独赢反转排第一——严禁因亚盘在浅盘仍挂热门低水就机械锁死热门首选，允许大模型综合裁决首选受让方独赢、热门退次选。**强队低水烟雾弹与多引擎共振杀热通道**：面对中盘（`0.75/1.0`）热门低水 + 开放大球（`2.75/3.0`）+ 极端高平赔真空（`>=3.90–4.30`）格局，严禁把“强队低水”等同于“真强队必胜”而自动证伪本卡——当①本卡在同桶居贝叶斯 `HEALTHY` 正超额主树、而顺热正路树（[tiered-defense-mismatch](tiered-defense-mismatch.md) 等）处于 `DRIFT_ALERT` 负超额；②因果 `Venn-Abers` 校准大幅下修热门概率并显著抬高平局概率（叠加 `Mondrian` 平局欠覆盖警报）；③体彩顺热剪刀差显著偏热（零售极端扎堆）且存在热门关键防线/门将减员或临盘尾段多机构微幅抬水吐水迹象时，本卡保持 `applicable=true, falsified=false`，将**【平】（高赔真空通杀）**与热门平权纳入 `order[0]` 首选竞选，而非机械降格为次选。**Dmochowski (2026) 无调水撤防（$\theta=0$）防误杀红线**：上述烟雾弹通道仅在存在真实做市撤防/滞后（如亚盘未全网升档低水、尖锐滞后 `lead_lag_gap<=0` 或全周期热门走弱）时方可翻掉热门首选；**凡同时满足①全网亚盘实升一档（`ah_line_shift>=+0.25`、`ah_retreated_books_count==0`）且 `>=6/7` 热门低水（`ah_fair_water_gap<0` 真紧水）；②尖锐领先池大幅领涨热门（`lead_lag_gap>0` 且 `delta_p_fav_full>=+0.03`）；③ `arbitrate_primary_1x2` 给出 `alt_flip_qualified==[]`（无物理翻盘资格）——即属 Dmochowski $\theta=0$ 零撤防真护盘正路，严禁借 `SYMMETRIC_INDEPENDENT_FLIP` 翻掉热门首选，本卡仅锁定【平】作次选防线并封顶信心至「中」！****`Draw_Vacuum` 高平筹码真空次选不排斥守卫**：当处于 `0.0` 平手零赔付拒升结构、或全网平博/主流欧指平赔顶高（如 `>= 3.70–4.00`）伴随亚盘热门拒升/临盘升水或退盘时，严禁因平赔高企或开放大球线（如 `>= 3.0`）直接将平局一票踢出 `1x2_secondary`——开放对攻盘口天然兼容 `2:2` 等高比分冷平，必须对照 [price-over-handicap §三](price-over-handicap.md) 完成「平 vs 另一端胜」的真实三盘联动对质。受让 `+1 / +2` 为备选盘口，按实际盘口和结算规则复核。对照 [CORP 校准](../evaluation/corp-calibration-decomposition.md) 检查相同盘面的样本外覆盖率。商业欧指与基准概率差 `3.5` 个百分点、亚盘折合水位差 `0.08` 是原策略的比较标尺，单场越过标尺不能推出历史覆盖率显著较高。

## 四、反证警戒线 (Falsifiers)

**【本地策略】** 以下数值为本地观察标尺，随同联赛、盘口和时段的波动一起评估。单项不决定赛果。

- **冷门转热**。平赔或冷门赔率下降约 `0.30` 或更多，且平博、澳彩亚盘同步退档并压低受让水位时，重审冷门端敞口及重新定价原因。见 [欧指与亚盘背离](price-over-handicap.md)。
- **热门真防竞争解释（非一票证伪）**。亚盘跨档升盘压低水且大小球升到 `2.75 / 3.0` 低水时，将 [盘层设防](tiered-defense-mismatch.md) 纳入竞争解释对照；但若该正路树处于 `DRIFT_ALERT`、本卡居 `HEALTHY` 主树且 `VA / Mondrian` 显著砍热抬平，严禁借本条将本卡机械标为 `falsified=true`。
- **欧亚同向**。热门赔率如 `1.45`，平博去水胜率不低于商业机构均值，且亚盘稳在 `-1.0 / -1.25 @ 0.86` 一带时，检查去水概率与让球走势是否共同支持热门。
- **关联概念与战法**。[赔率时序](../features/odds-timeseries-dynamics.md)、[做市商产业组织](../features/bookmaker-io-and-biases.md)、[盘口漂移](../evaluation/regime-drift-cpa-eprocess.md)、[深盘阻力](deep-water-resistance.md)。

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

其他方法与行为背景阅读。[^dimitriadis_2021_corp][^gilovich_1985_hot_hand][^tversky_1971_small_numbers]

[^levitt_2004_bookmaker]: Steven D. Levitt，NBER Working Paper 9422，2002 年 12 月稿。物理页 pp. 12–14（竞赛）、p. 21（期望毛利）、p. 38（Table II）。
[^andrikogiannopoulou_2011_bias]: Angie Andrikogiannopoulou 与 Filippos Papakonstantinou，2011 年 5 月工作稿。物理页 p. 8（样本）、pp. 13、31（赛果分组）、p. 20（未来研究）。
[^dimitriadis_2021_corp]: Dimitriadis、Gneiting 与 Jordan，*Stable Reliability Diagrams for Probabilistic Classifiers*。
[^gilovich_1985_hot_hand]: Gilovich、Vallone 与 Tversky，*The Hot Hand in Basketball: On the Misperception of Random Sequences*。
[^tversky_1971_small_numbers]: Tversky 与 Kahneman，*Belief in the Law of Small Numbers*。
[^dmochowski_2026_profit_bias]: Dmochowski (2026)，*The profit-bias identity in sports betting* (`arXiv:2609.06739v1`)，物理页 pp. 4、8–9、19–21（Eq. 10 / Eq. S5）。
