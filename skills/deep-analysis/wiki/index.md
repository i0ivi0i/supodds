---
okf_version: "0.3"
title: 庄家做市知识库
description: 足球庄家做市精算、欧亚大小球跨市场定价、11张因果战法树与26篇学术原典评估校准知识包；用于赛前推演按需路由与赛后复盘归因审计。
---

# 庄家做市知识库

> 纯领域知识武器库：特征概念、因果战法树、评估与原典证据分别归入三个并列且内部扁平的目录。按市场异动在§三定位相关卡片，核对适用条件、反证和来源；多树共享证据不等于独立多票。目录分层不代表已训练机器学习模型。
> 来源、信任、内容状态与过期时间分别判断；过期不等于证伪或删除，结构迁移不增加使用量、样本外成绩或人工背书。
> 用途入口：变量定义或解释有疑问看特征层，场景支持与反证看战法层，评分、校准与方法比较看评估层，核对论文原句和实证表沿正文脚注看原典证据。九条盘口路由之外仍可按问题查阅，不把未命中某棵战法树等同于没有相关知识；索引摘要用于定位，关键判断回到正文。

## 一、特征概念层

* [特征概念](features/index.md)
* [OO-EPC 等置信收益去水与概率主权基准](features/de-vigging-oo-epc.md)
* [全周期倍率时序动力学与三时点两段位移](features/odds-timeseries-dynamics.md)
* [欧亚双盘理论折算标尺与去泡沫/弃守双态辨析](features/asian-handicap-euro-mapping.md)
* [五大盘口层级做市特征与实盘/错盘分类学](features/handicap-tier-taxonomy.md)
* [做市商产业组织与散户行为偏误剥削（Levitt 净赔付定律与热手/赌徒谬误）](features/bookmaker-io-and-biases.md)
* [多庄家群体智慧共识、离群错价套利与机器学习赔率锚定边界](features/consensus-and-mispricing-arbitrage.md)
* [非齐次动态进球过程、波胆隐含波动率与层次贝叶斯 Skellam 净胜球耦合](features/goal-processes-skellam.md)
* [贝叶斯时间加权动态模型、连续尖峰厚板收缩与首发确认窗口定价](features/lineup-bayesian-dynamics.md)

## 二、因果战法层

* [因果战法树](playbooks/index.md)
### 微观结构与洗盘

* [假摔震仓做阻型（暂时偏移与持续位移）](playbooks/head-fake.md)
* [低水深盘超额设防型（伤停逆势死卡门槛）](playbooks/tiered-defense-mismatch.md)
* [深盘高水派发出货与对攻穿盘解构型](playbooks/false-favorite-trap.md)
* [临盘剧烈摇水洗盘与极端超高水降级型](playbooks/late-whipsaw-wash.md)

### 让球与大小球背离

* [高赔真空冷门型（足球三端赔付敞口）](playbooks/reverse-inducement.md)
* [欧亚背离高位出货型（Constantinou 跨市场均衡破裂）](playbooks/price-over-handicap.md)
* [浅盘平半真防锁平型（抽水最大化与双态概率主权）](playbooks/draw-compression-lock.md)
* [大小球卡口诱空型（进球空间压缩与让平卡位）](playbooks/ou-handicap-divergence.md)
* [深盘假摔驱赶冷平通杀型（脉冲升盘满水 & 高平赔情绪驱赶）](playbooks/deep-water-resistance.md)

### 多家共识与抽水压制

* [体彩单固逼平通杀与本土哨兵共振辨析型](playbooks/crushing-vig-suppression.md)
* [欧亚折合公允均衡与剪刀差反向猎巫破局型](playbooks/multi-book-consensus-collapse.md)

## 三、盘赔微元特征快速路由

* [路由 1：热门欧赔下调而亚盘未跟进](playbooks/price-over-handicap.md) - 核对[同场欧亚折算](features/asian-handicap-euro-mapping.md)、主副盘和临盘修复。
* [路由 2：中盘退档、临盘回踩或频繁摇水/极端高水](playbooks/head-fake.md) - 用[报价时序](features/odds-timeseries-dynamics.md)核对回吐、多家同步及末段反抽；相邻档位反复摇水或出现 >1.25 极端贴水见[剧烈摇水洗盘](playbooks/late-whipsaw-wash.md)。
* [路由 3：均势退守/停在平半(含VA重叠锁平通道0)或平手、或半球临界(<=50.5%/反抽水<50%且热门低水<=1/7)配小球锁死或去热自洽压平](playbooks/draw-compression-lock.md) - 核对[让球结算](features/handicap-tier-taxonomy.md)、大小球和三端去水概率。累计概率校准见 [CORP](evaluation/corp-calibration-decomposition.md)。
* [路由 4：热门深让高水或退盘，平博反抽且大小球走高](playbooks/false-favorite-trap.md) - 核对[条件性赔付敞口](features/bookmaker-io-and-biases.md)及[让球与大小球背离](playbooks/ou-handicap-divergence.md)。
* [路由 5：深让与偏低大小球预期并存](playbooks/ou-handicap-divergence.md) - 按[总进球、净胜球与比分相容性](features/goal-processes-skellam.md)核查一球小胜、平局与大胜各端。
* [路由 6：跳深盘挂高水、高平赔抬升或热门拥挤真空](playbooks/deep-water-resistance.md) - 用大小球和受让方防守检验冷平解释；低赔热门拥挤配高赔筹码真空见[高赔真空冷门](playbooks/reverse-inducement.md)，按[赔付敞口](features/bookmaker-io-and-biases.md)核实调水 θ 与注码假设。
* [路由 7：体彩普通胜平负未开售或零售去水概率分歧](playbooks/crushing-vig-suppression.md) - 核对[外围欧亚折算与时序](playbooks/multi-book-consensus-collapse.md)及[跨机构共识](features/consensus-and-mispricing-arbitrage.md)。
* [路由 8：公开伤停后亚盘反升或守深盘低水](playbooks/tiered-defense-mismatch.md) - 核对[消息时点、首发与替补](features/lineup-bayesian-dynamics.md)及多家主盘变化。
* [路由 9：商业降赔、标杆平稳而亚盘末段升水](features/de-vigging-oo-epc.md) - 用本地跨机构算子对照去水方向与亚盘时序。复核方法见[评估与原典证据](evaluation/index.md)。

## 四、待验证池（OKF draft）

> 以下为既有候选假设及冷启动参考计数。盘口数值是本地候选条件，原典编号用于定位方法背景。`2605.30209` 对应意乙滚球注额异常研究。Aiyer 对应医疗情景结果偏见复现，用于本地复盘的过程审计。所有候选假设转正与淘汰均由 `post-review` 调用 `supodds-mcp` (`bayesian_health_report`) 按市场先验贝叶斯后验与随时有效 e-进程动态裁决（历史无逐场基准的旧计数仅作冷启动注记保留，不倒推补造）。**逐项验收口径分流（2026-11-27 锁死）**：显式 1X2 验收型（`H1 / H3 / H4 / H5 / H6 / H8 / H9`）命中时按下方固定 1X2 方向写入 `wiki_scan.shadow_candidates`（严禁传入 `bayesian_select_playbooks.candidate_ids`，严禁覆盖 `stable` 战法）；纯亚盘/净胜球验收型（`H2 / H7`）标为 `[纯亚盘复盘追踪，不入1X2 shadow_candidates]`，避免 1 球小胜输半盘被 1X2 误杀。

* [H1 · 欧亚跨市场浅开/高水阻上（宿主：playbooks/price-over-handicap.md）](playbooks/price-over-handicap.md) - `Gap-1｜r=3/3｜2026-10-11｜stale_after: 2026-12-18T00:00:00Z｜历史冷启动基线：4胜/0负/4场｜1X2 shadow方向：主不败 | 客不败（按受让方；禁写受让不败）｜draft ⏳ 2026-11-27 首接 shadow_candidates 结构化观测（前序 0 观测系未接线，非证伪）`；同机构同时间欧降而亚盘浅卡或升平半挂满水（`+0.08` 仅作复核线索），经三端比较且排除公允高水与临盘补档压水后，让球守受让下盘、胜平负双选兼顾【受让独赢+平】；检查：同机构同时间公允贴水折算、主副盘与补档反证；原典：`2022_Constantinou; 2004_Levitt; 2023_Aiyer`。
* [H2 · 四分盘满水+高平+小球卡口（宿主：playbooks/ou-handicap-divergence.md）](playbooks/ou-handicap-divergence.md) - `Gap-2｜r=3/3｜2026-10-11｜stale_after: 2026-12-18T00:00:00Z｜历史冷启动基线：4胜/0负/4场｜[纯亚盘复盘追踪，不入1X2 shadow_candidates]｜draft ⏳ 2026-11-27 续期观察（净胜 1 球亚盘口径，归赛后亚盘结算追踪）`；四分盘（半一 `-0.75` `half_refund`）上盘高水且五巨头平赔 $\ge 3.50$ 叠加小球卡口时，须先排除平博与主流大小球主盘同步升档且大球 $\le 0.88$ 及掩护出货，结合平博去水胜率居首与三端对质核验 1 球小胜（高平赔不单独定让平）；检查：三端对质与大小球同步升档反证；原典：`2023_Hegarty_Whelan; 2017_Feng; 2023_Aiyer`。
* [H3 · 热门单边连降+极端高平真空（宿主：playbooks/reverse-inducement.md & playbooks/deep-water-resistance.md）](playbooks/deep-water-resistance.md) - `Gap-1｜r=3/3｜2026-10-17｜stale_after: 2026-12-18T00:00:00Z｜历史冷启动基线：4胜/0负/4场｜1X2 shadow方向：平｜draft ⏳ 2026-11-27 首接 shadow_candidates 结构化观测（前序 0 观测系未接线，非证伪）`；热门方（无论主客或强升深盘满水 $\ge 1.05$）单边大热连降但欧指平赔顶高 $\ge 3.90\sim 4.00$ 驱赶散户时，严防 `0:0/1:1` 通杀两头（关联 [playbooks/reverse-inducement.md](playbooks/reverse-inducement.md)）；检查：极低热门或跳档满水且平 $\ge 3.90$ 时次选必做冷平对冲；原典：`2004_Levitt; 2605.30209`。
* [H4 · 深盘满水派发+平博反抽/超大球冷门（宿主：playbooks/false-favorite-trap.md）](playbooks/false-favorite-trap.md) - `Gap-2/Gap-3｜r=3/3｜2026-10-14｜stale_after: 2026-12-18T00:00:00Z｜历史冷启动基线：4胜/2负/6场｜1X2 shadow方向：主不败 | 客不败 | 平（显式1X2冷门/受让方不败口径，对齐 false-favorite-trap.md §四；禁写受让不败）｜draft ⏳ 2026-11-27 首接 shadow_candidates 结构化观测（前序 0 观测系未接线，纯倍率口径）`；热门深让（$|h| \ge 1.0$）同盘/退盘挂满水 $\ge 1.00$、平博欧指全周期走弱反抽（$\Delta p_{\text{Pin}} < 0$）并伴随 $\ge 3.25$ 超大球对攻或大小球退盘/平赔下压时，防高位空心诱多冷门（冷平或受让不败）；**样本外 Fold 边界**：欧指全周期仍挺热下失手 2 场，仅在全周期欧指升热或触发 `[⚡领先盘背离]` 条件下记录 1X2 影子观测；原典：`2004_Levitt; 2017_Feng; 2605.30209`。
* [H5 · 外围稳/恢复 -0.25 合公允 vs 体彩杀水（宿主：playbooks/crushing-vig-suppression.md & playbooks/multi-book-consensus-collapse.md）](playbooks/multi-book-consensus-collapse.md) - `Gap-3｜r=3/3｜2026-11-02｜stale_after: 2026-12-17T00:00:00Z｜历史冷启动基线：4胜/0负/4场｜1X2 shadow方向：主胜 | 客胜（按让球方；禁写让球方）｜draft ⏳ 2026-11-27 首接 shadow_candidates 结构化观测（观察窗延续）`；外围亚盘稳守或临盘恢复 `-0.25`（贴水合 $w_{\text{fair}}(-0.25) \in [1.02, 1.16]$）且平博去水居首时，体彩杀水系被动防穿（或借伤退平半后临盘折返），禁反向否决正路（关联 [playbooks/crushing-vig-suppression.md](playbooks/crushing-vig-suppression.md)）；检查：核查外围欧亚公允自洽与平博折返方向，隔离体彩噪音；原典：`2022_Constantinou; 2023_Hegarty_Whelan; 2605.30209`。
* [H6 · 均势退/卡 -0.25 + 五巨头平 <= 3.35 锁平（宿主：playbooks/draw-compression-lock.md）](playbooks/draw-compression-lock.md) - `Gap-2｜r=3/3｜2026-11-05｜stale_after: 2026-12-18T00:00:00Z｜历史冷启动基线：3胜/0负/3场｜1X2 shadow方向：平 | 主不败 | 客不败（单场择唯一主方向，严禁写受让不败）｜draft ⏳ 2026-11-27 首接 shadow_candidates 结构化观测（前序 0 观测系未接线，非证伪）`；均势浅盘退/卡 `-0.25` 送打平输半便宜且五巨头平赔压低至 $\le 3.35$ 设防时，按 OO-EPC 概率主权锁【平+让球方】或【受让独赢+平】；检查：核对五巨头平 $\le 3.35$、$w_{\text{fair}}(-0.25)$ 残差与三端去水概率主权；原典：`2022_Constantinou; 2004_Levitt`。
* [H7 · 弱势受让方欧指中临盘微幅单调收紧（宿主：features/odds-timeseries-dynamics）](features/odds-timeseries-dynamics.md) - `Gap-1｜r=3/3｜2026-10-19｜stale_after: 2026-12-18T00:00:00Z｜历史冷启动基线：1胜/0负/1场｜[纯亚盘复盘追踪，不入1X2 shadow_candidates]｜draft ⏳ 2026-11-27 续期观察（受让方亚盘防穿口径，归赛后亚盘结算追踪）`；弱势受让方欧指中临盘微幅单调收紧（$f_t$ 持久位移）而热门方升水时警惕知情资金建仓下盘；检查：排查 $\Delta_{\text{revert}} \approx 0$ 持久位移，慎推上盘穿盘；原典：`2605.30209; 2004_Levitt`。
* [H8 · 深盘退 0.25 档消化水位后欧指全升+退后 0/7 热门低水+大小球同步退盘（宿主：playbooks/false-favorite-trap.md）](playbooks/false-favorite-trap.md) - `Gap-3｜r=1/1｜2026-11-27｜stale_after: 2026-12-18T00:00:00Z｜历史冷启动基线：0胜/0负/0场｜1X2 shadow方向：平 | 主不败 | 客不败（单场择唯一显式1X2冷门/受让不败方向；禁写受让不败）｜draft ⏳ 2026-11-27 新建纯影子前瞻观测（0 样本冷启动；严禁直接改写 false-favorite-trap §四 稳定阈值，待 bayesian_health_report 样本外 e-进程裁决）`；深盘（$|h| \ge 1.0$）临盘向下退档 `0.25` 档消化部分水位后，非体彩欧指全周期升热 $\ge 80\%$ 且 $\Delta p_{\text{Pin}} < 0$、退盘后主流亚盘热门低水 `0/7` 且末段再升水至 $\ge 0.98$、叠加大小球同步退盘压小球时，检验解绑 $\arg\max P$ 将冷平或受让不败置入 1X2 首选是否具备跨场正期望；检查：退盘后亚盘回压热门低水（$\le 0.88$）或大小球不降反升则排除；原典：`2004_Levitt; 2017_Feng; 2022_Constantinou; 2026_Dmochowski`。
* [H9 · 深盘连退 >=0.5 档后新档挂低水掩护（降盘+降水送便宜）（宿主：playbooks/false-favorite-trap.md）](playbooks/false-favorite-trap.md) - `Gap-1｜r=1/1｜2026-11-30｜stale_after: 2026-12-21T00:00:00Z｜历史冷启动基线：0胜/0负/0场｜1X2 shadow方向：平 | 主不败 | 客不败（单场择唯一显式1X2冷门/受让不败方向；禁写受让不败）｜draft ⏳ 2026-11-30 新建纯影子前瞻观测（0 样本冷启动；严禁凭单场样本放宽 false-favorite-trap §四 0/7 稳定门槛，待 bayesian_health_report 样本外 e-进程裁决）`；初盘深让（$|h_{t_0}| \ge 1.0$）全周期跨档连退 $\ge 0.5$ 档、非体彩欧指全周期升热 $\ge 80\%$ 且平博去水暴跌 $\Delta p_{\text{Pin}} \le -5.0\%$ 零回吐（`Revert < 30%`）、叠加开放大球（$\ge 3.0$）时，即使退盘后新档位挂出低水（看似贴合退后公允水），检验其是否属做市商“降盘+降水送便宜”诱买掩护、1X2 受让不败/冷门是否具样本外正期望；检查：若退盘系早盘一次性去泡沫且临盘回踩升档或平博回吐 $\ge 30\%$ 则排除；原典：`2004_Levitt; 2026_Dmochowski; 2022_Constantinou`。

## 五、评估校准层与原典证据

* [评估与原典证据](evaluation/index.md)
* [概率预测评估、结果偏见隔离、严格局部评分规则与 26 篇学术原典总矩阵](evaluation/scoring-and-bias-firewall.md)
* [CORP 保序回归可靠性图、PAV 相邻违背者合并算法与 MCB-DSC-UNC 精确分解](evaluation/corp-calibration-decomposition.md)
* [条件预测能力检验（CPA）、博弈论置信序列与随时有效序贯 e-进程](evaluation/regime-drift-cpa-eprocess.md)
* [预测评估陷阱分类学、数据泄漏防线与德甲多赛季滚动样本外验证](evaluation/rolling-validation-anti-leakage.md)
* [共形预测（LAC / Mondrian / ACI）与 Inductive Venn-Abers 多概率校准边界](evaluation/conformal-prediction-and-venn-abers.md)
* [市场先验贝叶斯更新、随时有效混合 e-进程、指数遗忘 CUSUM 与 12 桶语境分层探索](evaluation/bayesian-updating-and-eprocess-tracker.md)
* [26 篇学术原典执行落点与英文原句总矩阵](evaluation/nineteen-papers-execution-matrix.md)
