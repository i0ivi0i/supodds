---
okf_version: "0.3"
title: 庄家做市知识库
description: 足球庄家做市精算、欧亚大小球跨市场定价、11张因果战法树与19篇学术原典评估校准知识包；用于赛前推演按需路由与赛后复盘归因审计。
---

# 庄家做市知识库

> 纯领域知识武器库：特征概念、因果战法树、评估与原典证据分别归入三个并列且内部扁平的目录。按市场异动在§三定位相关卡片，核对适用条件、反证和来源；多树共享证据不等于独立多票。目录分层不代表已训练机器学习模型。
> 来源、信任、内容状态与过期时间分别判断；过期不等于证伪或删除，结构迁移不增加使用量、样本外成绩或人工背书。
> 用途入口：变量定义或解释有疑问看特征层，场景支持与反证看战法层，评分、校准与方法比较看评估层，核对论文原句和实证表沿正文脚注看原典证据。九条盘口路由之外仍可按问题查阅，不把未命中某棵战法树等同于没有相关知识；索引摘要用于定位，关键判断回到正文。

## 一、特征概念层

* [特征索引](features/index.md)
* [OO-EPC 等置信收益去水与概率主权基准](features/de-vigging-oo-epc.md)
* [全周期倍率时序动力学与三时点两段位移](features/odds-timeseries-dynamics.md)
* [欧亚双盘理论折算标尺与去泡沫/弃守双态辨析](features/asian-handicap-euro-mapping.md)
* [五大盘口层级做市特征与实盘/错盘分类学](features/handicap-tier-taxonomy.md)
* [做市商产业组织与散户行为偏误剥削（Levitt 净赔付定律与热手/赌徒谬误）](features/bookmaker-io-and-biases.md)
* [多庄家群体智慧共识、离群错价套利与机器学习赔率锚定边界](features/consensus-and-mispricing-arbitrage.md)
* [非齐次动态进球过程、波胆隐含波动率与层次贝叶斯 Skellam 净胜球耦合](features/goal-processes-skellam.md)
* [贝叶斯时间加权动态模型、连续尖峰厚板收缩与首发确认窗口定价](features/lineup-bayesian-dynamics.md)

## 二、因果战法层

* [战法树索引](playbooks/index.md)
### 微观结构与洗盘

* [假摔震仓做阻型（Winkelmann 瞬态冲击 vs 持久位移）](playbooks/head-fake.md)
* [低水深盘超额设防型（伤停逆势死卡门槛）](playbooks/tiered-defense-mismatch.md)
* [深盘高水派发出货与对攻穿盘解构型（Levitt 客场热门陷阱 & Feng 进球几何互锁）](playbooks/false-favorite-trap.md)
* [临盘剧烈摇水洗盘与极端超高水降级型（Volatility Wash & Extreme Outlier）](playbooks/late-whipsaw-wash.md)

### 让球与大小球背离

* [高赔真空冷门通杀型（Levitt 乘积真理与筹码真空）](playbooks/reverse-inducement.md)
* [欧亚背离高位出货型（Constantinou 跨市场均衡破裂）](playbooks/price-over-handicap.md)
* [浅盘平半真防锁平型（抽水最大化与双态概率主权）](playbooks/draw-compression-lock.md)
* [大小球卡口诱空型（进球空间压缩与让平卡位）](playbooks/ou-handicap-divergence.md)
* [深盘假摔驱赶冷平通杀型（Winkelmann 脉冲升盘满水 & 高平赔情绪驱赶雷达）](playbooks/deep-water-resistance.md)

### 多家共识与抽水压制

* [体彩单固逼平通杀与本土哨兵共振辨析型（普通胜平负关闭风控与 88% vs 97.5% 断层审计）](playbooks/crushing-vig-suppression.md)
* [欧亚折合公允均衡与剪刀差反向猎巫破局型（Constantinou 跨市场对齐 & Hegarty 去泡沫回归）](playbooks/multi-book-consensus-collapse.md)

## 三、盘赔微元特征快速路由

* [路由 1：欧降热门，亚盘（亚盘时序）浅卡或 >= 1.02 → 欧亚背离](playbooks/price-over-handicap.md) - 对 [相关概念](features/asian-handicap-euro-mapping.md) $w_{\text{fair}}$：借伤退后恢复属公允；初 `0.0` 受让低水后强升 `-0.25` 满水+大小 $\le 2.0$ 则锁【受让+平】。
* [路由 2：中盘退/满水，临盘回落（亚盘 同盘反弹状态 / 末段贴水变化 <= 0 / 前盘口收盘上盘水） → 假摔震仓](playbooks/head-fake.md) - 对 [相关概念](features/odds-timeseries-dynamics.md) $\Delta_{\text{surge}}/\Delta_{\text{revert}}$；`-0.5` 对手重伤+平 $\ge 4.00$ 次选锁【平】；`末段贴水变化 >= +0.05` 转 [相关概念](features/de-vigging-oo-epc.md)。
* [路由 3：均势退/卡 -0.25（亚盘轨迹），五巨头平 <= 3.35（欧指共识） → 平半锁平](playbooks/draw-compression-lock.md) - 对 [相关概念](features/handicap-tier-taxonomy.md) 与 [相关概念](evaluation/corp-calibration-decomposition.md) 概率主权：强升满水+极小锁【受让+平】，否则保【让球方+平】。
* [路由 4：深让 <= -1.0 满水或连退 1.0 + 平博拉升 >= +0.15 + 大小升至 >= 3.0 → 深盘派发](playbooks/false-favorite-trap.md) - 对 [相关概念](features/bookmaker-io-and-biases.md) 与 [相关战法](playbooks/ou-handicap-divergence.md)：让退大小升+平博暴涨，双选直覆【受让爆冷】。
* [路由 5：深让 <= -0.75，大小（大小球时序）死卡 2.25/2.5 或 2.75 转 3.0 @ >= 1.04 → 大小卡口](playbooks/ou-handicap-divergence.md) - 对 [相关概念](features/goal-processes-skellam.md) $(T,D)$ 奇偶锁，平 $\ge 3.50$ 锁让平，$\le 3.30$ 防闷平。
* [路由 6：脉冲升深盘 >= 1.05 满水（亚盘时序），平 >= 3.90（欧指共识） → 假摔闷平](playbooks/deep-water-resistance.md) - 对 [相关概念](features/bookmaker-io-and-biases.md) 平局厌恶真空，防 `0:0/1:1` 通杀。
* [路由 7：体彩 普通胜平负未开售 或剪刀差（零售市场与尖锐标杆的去水概率差） → 单固共振](playbooks/crushing-vig-suppression.md) - 对 [相关战法](playbooks/multi-book-consensus-collapse.md) 与 [相关概念](features/consensus-and-mispricing-arbitrage.md)：外围恢复 `-0.25` 合公允且平博 $\ge 40\%$ 居首禁砍第一主权。
* [路由 8：爆伤停（首发与伤停），亚盘反升或死焊 <= 0.85（亚盘轨迹） → 低水深盘](playbooks/tiered-defense-mismatch.md) - 对 [相关概念](features/lineup-bayesian-dynamics.md) 伤停不背锅律，非 $\ge 8$ 人空心造势则顺庄。
* [路由 9：商业降赔造势，平博不动（|delta|<1%）且亚 末段贴水变化>0 → 去水与合谋算子](features/de-vigging-oo-epc.md) - 核三大合谋算子与 [相关概念](evaluation/scoring-and-bias-firewall.md)、[相关概念](evaluation/regime-drift-cpa-eprocess.md)、[相关概念](evaluation/rolling-validation-anti-leakage.md)。

## 四、待验证池（OKF draft）

> 以下为既有候选假设及其原样本记录。候选状态与时间值保持原貌；不得将条目存在、结构迁移或来源引用视为已通过样本外验证。

* [H1 · 欧亚跨市场浅开/高水阻上（宿主：playbooks/price-over-handicap.md）](playbooks/price-over-handicap.md) - `Gap-1｜r=3/3｜2026-10-11｜stale_after: 2026-11-26T00:00:00Z｜4胜/0负/4场｜draft ⏳ 待验证(4/5)`；欧降诱买热门而亚盘浅卡一档或借利空升平半挂满水 $\ge 1.00$、受让压低水且契约卡定性诱买热门时，让球守受让下盘、胜平负双选绑【受让独赢+平】；检查：核验欧亚折合水差 $\Delta_{\text{AH-1X2}}$ 与主副盘区分，双选与诱盘定性对齐；原典：`2022_Constantinou; 2004_Levitt; 2023_Aiyer`。
* [H2 · 四分盘满水+高平+小球卡口（宿主：playbooks/ou-handicap-divergence.md）](playbooks/ou-handicap-divergence.md) - `Gap-2｜r=3/3｜2026-10-11｜stale_after: 2026-11-26T00:00:00Z｜4胜/0负/4场｜draft ⏳ 待验证(4/5)`；四分盘（半一 `-0.75` `half_refund`）上盘挂满水且五巨头平赔 $\ge 3.50$ 叠加小球卡口时，指向净胜 1 球（让平 `1:0/2:1`）而非闷平；检查：平赔 $\ge 3.50$ 时慎推闷平首选、优先核验净胜 1 球让平；原典：`2023_Hegarty_Whelan; 2017_Feng; 2023_Aiyer`。
* [H3 · 热门单边连降+极端高平真空（宿主：playbooks/reverse-inducement.md & playbooks/deep-water-resistance.md）](playbooks/deep-water-resistance.md) - `Gap-1｜r=3/3｜2026-10-17｜stale_after: 2026-11-26T00:00:00Z｜4胜/0负/4场｜draft ⏳ 待验证(4/5)`；热门方（无论主客或强升深盘满水 $\ge 1.05$）单边大热连降但欧指平赔顶高 $\ge 3.90\sim 4.00$ 驱赶散户时，严防 `0:0/1:1` 通杀两头（关联 [playbooks/reverse-inducement.md](playbooks/reverse-inducement.md)）；检查：极低热门或跳档满水且平 $\ge 3.90$ 时次选必做冷平对冲；原典：`2004_Levitt; 2605.30209`。
* [H4 · 名气强队升深盘/重伤+平博反抽/超大球（宿主：playbooks/tiered-defense-mismatch.md & playbooks/false-favorite-trap.md）](playbooks/false-favorite-trap.md) - `Gap-2｜r=3/3｜2026-10-14｜stale_after: 2026-11-27T00:00:00Z｜4胜/0负/4场｜draft ⏳ 待验证(4/5)`；名气强队（强强或客让 $\le -1.0$，或伤停 $\ge 8$ 人中轴全灭）逆势升盘挂满水 $\ge 1.00$、临盘平博滞涨反抽或伴随 $\ge 3.5$ 超大球对攻时防高位空心诱多禁单挑穿盘（关联 [playbooks/tiered-defense-mismatch.md](playbooks/tiered-defense-mismatch.md)）；检查：核查深盘满水+平博反抽+伤停基本面与超大球解构；原典：`2004_Levitt; 2017_Feng; 2605.30209`。
* [H5 · 外围稳/恢复 -0.25 合公允 vs 体彩杀水（宿主：playbooks/crushing-vig-suppression.md & playbooks/multi-book-consensus-collapse.md）](playbooks/multi-book-consensus-collapse.md) - `Gap-3｜r=3/3｜2026-11-02｜stale_after: 2026-11-26T00:00:00Z｜3胜/0负/3场｜draft ⏳ 待验证(3/5)`；外围亚盘稳守或临盘恢复 `-0.25`（贴水合 $w_{\text{fair}}(-0.25) \in [1.02, 1.16]$）且平博去水居首时，体彩杀水系被动防穿（或借伤退平半后临盘折返），禁反向否决正路（关联 [playbooks/crushing-vig-suppression.md](playbooks/crushing-vig-suppression.md)）；检查：核查外围欧亚公允自洽与平博折返方向，隔离体彩噪音；原典：`2022_Constantinou; 2023_Hegarty_Whelan; 2605.30209`。
* [H6 · 均势退/卡 -0.25 + 五巨头平 <= 3.35 锁平（宿主：playbooks/draw-compression-lock.md）](playbooks/draw-compression-lock.md) - `Gap-2｜r=3/3｜2026-11-05｜stale_after: 2026-11-26T00:00:00Z｜3胜/0负/3场｜draft ⏳ 待验证(3/5)`；均势浅盘退/卡 `-0.25` 送打平输半便宜且五巨头平赔压低至 $\le 3.35$ 设防时，按 OO-EPC 概率主权锁【平+让球方】或【受让独赢+平】；检查：核对五巨头平 $\le 3.35$、$w_{\text{fair}}(-0.25)$ 残差与三端去水概率主权；原典：`2022_Constantinou; 2004_Levitt`。
* [H7 · 弱势受让方欧指中临盘微幅单调收紧（宿主：features/odds-timeseries-dynamics）](features/odds-timeseries-dynamics.md) - `Gap-1｜r=3/3｜2026-10-19｜stale_after: 2026-11-26T00:00:00Z｜1胜/0负/1场｜draft ⏳ 待验证(1/5)`；弱势受让方欧指中临盘微幅单调收紧（$f_t$ 持久位移）而热门方升水时警惕知情资金建仓下盘；检查：排查 $\Delta_{\text{revert}} \approx 0$ 持久位移，慎推上盘穿盘；原典：`2605.30209; 2004_Levitt`。

## 五、评估校准层与原典证据

* [评估与证据索引](evaluation/index.md)
* [概率预测评估、结果偏见隔离、严格局部评分规则与 19 篇学术原典总矩阵](evaluation/scoring-and-bias-firewall.md)
* [CORP 保序回归可靠性图、PAV 相邻违背者合并算法与 MCB-DSC-UNC 精确分解](evaluation/corp-calibration-decomposition.md)
* [条件预测能力检验（CPA）、博弈论置信序列与随时有效序贯 e-进程](evaluation/regime-drift-cpa-eprocess.md)
* [预测评估陷阱分类学、数据泄漏防线与德甲多赛季滚动样本外验证](evaluation/rolling-validation-anti-leakage.md)
* [19篇原典总矩阵](evaluation/nineteen-papers-execution-matrix.md)
