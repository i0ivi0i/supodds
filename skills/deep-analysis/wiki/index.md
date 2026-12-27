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
* [弃热后条件二元分叉（平局 vs 受让独赢微观结构与因果先验偏移）](features/nonfav-draw-vs-underdog-fork.md)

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

* [路由 1：热门欧赔下调而亚盘未跟进，或 0.25 浅盘死卡拒升+全网 0/5+ 热门零低水满水拒护+欧指热跌(<=-2pp)+体彩顺热剪刀差(>=+3pp，不限大小球线)](playbooks/price-over-handicap.md) - 核对[同场欧亚折算](features/asian-handicap-euro-mapping.md)、主副盘和临盘修复。
* [路由 2：中盘退档、临盘回踩或频繁摇水/极端高水](playbooks/head-fake.md) - 用[报价时序](features/odds-timeseries-dynamics.md)核对回吐、多家同步及末段反抽；相邻档位反复摇水或出现 >1.25 极端贴水见[剧烈摇水洗盘](playbooks/late-whipsaw-wash.md)。
* [路由 3：均势退守/停在平半(含VA重叠锁平通道0)或平手(含平手0.0均势<42%配大小球截面压小水差[同刻大水-小水ou_water_cooling>=0.12&ou_under<=0.85]与体彩压平/领先池背离)、或极致小球主动退盘(ou_line<=2.0&ou_line_shift<0配平赔<=3.15+VA翻平，含0.0升-0.25)、或半球临界(<=50.5%/反抽水<50%且热门低水<=1/7)配小球锁死或去热自洽压平](playbooks/draw-compression-lock.md) - 核对[让球结算](features/handicap-tier-taxonomy.md)、大小球和三端去水概率。累计概率校准见 [CORP](evaluation/corp-calibration-decomposition.md)。
* [路由 4：热门深让高水或退盘，平博反抽且大小球走高，或深盘退档挂表观低水配尖锐领跌(lead_lag_gap<=-2pp)+平涨+大小球满水压小(ou_water_cooling>=0.15)四重撤防，或退档至中浅盘(|h|<=0.5且非超紧杀水gap>-0.05)配全周期欧指深跌(<=-4pp)+近3h续跌(<=-1pp)+尖锐领跌(<=-1pp)+大小球退盘压小时序黑马侵蚀](playbooks/false-favorite-trap.md) - 核对[条件性赔付敞口](features/bookmaker-io-and-biases.md)、[Lu & Lyu (2020) 时序黑马检测](evaluation/lu-2020-stommer-2023-tables.md)及[让球与大小球背离](playbooks/ou-handicap-divergence.md)。
* [路由 5：深让与偏低大小球预期并存](playbooks/ou-handicap-divergence.md) - 按[总进球、净胜球与比分相容性](features/goal-processes-skellam.md)核查一球小胜、平局与大胜各端。
* [路由 6：跳深盘挂高水、高平赔抬升或热门拥挤阻力](playbooks/deep-water-resistance.md) - 用大小球和受让方防守检验冷平与受让独赢竞争解释。
* [路由 7：高赔筹码真空、中盘强队低水烟雾弹（`0.75/1.0` 热门低水 + 开放大球 + 高平赔真空 + 体彩显著顺热剪刀差 + VA 砍热抬平/Mondrian 预警），或浅盘未升走两头对称反杀（`|h|<=0.25` 退/卡盘 + 高平赔 + 开放大球 + 欧指热跌受涨 + 体彩顺热剪刀差 + VA 反转受让方第一）](playbooks/reverse-inducement.md) - 按[赔付敞口](features/bookmaker-io-and-biases.md)核实调水 θ、零售扎堆与注码假设，避免中盘强队低水或浅盘表观低水漏传本树。
* [路由 8：体彩普通胜平负未开售或零售去水概率分歧](playbooks/crushing-vig-suppression.md) - 核对[外围欧亚折算与时序](playbooks/multi-book-consensus-collapse.md)及[跨机构共识](features/consensus-and-mispricing-arbitrage.md)。
* [路由 9：公开伤停后亚盘反升或守深盘低水](playbooks/tiered-defense-mismatch.md) - 核对[消息时点、首发与替补](features/lineup-bayesian-dynamics.md)及多家主盘变化。
* [路由 10：商业降赔、标杆平稳而亚盘末段升水](features/de-vigging-oo-epc.md) - 用本地跨机构算子对照去水方向与亚盘时序。复核方法见[评估与原典证据](evaluation/index.md)。

## 四、待验证池（OKF draft）

> 以下 9 项活跃待验证假设已迁移为独立 OKF v0.3 `status: draft` 概念卡（统一收口于 [drafts/index.md](drafts/index.md)）。转正与淘汰均由 `post-review` 调用 `supodds-mcp`（`bayesian_health_report`）按市场先验贝叶斯后验与随时有效 e-进程动态裁决。**逐项验收口径分流（2026-11-27 锁死）**：显式 1X2 验收型（`H1 / H3 / H4 / H5 / H6 / H8 / H9`）命中时按下方固定 1X2 方向写入 `wiki_scan.shadow_candidates`（严禁传入 `bayesian_select_playbooks.candidate_ids`，严禁覆盖 `stable` 战法）；纯亚盘/净胜球验收型（`H2 / H7`）标为 `[纯亚盘复盘追踪，不入1X2 shadow_candidates]`。

* [待验证草稿与修订提案池](drafts/index.md)
* [H1 · 欧亚跨市场浅开/高水阻上](drafts/H1.md) - `1X2 shadow方向：主不败 | 客不败（按受让方；禁写受让不败）`（宿主：[price-over-handicap](playbooks/price-over-handicap.md)）。
* [H2 · 四分盘满水+高平+小球卡口](drafts/H2.md) - `[纯亚盘复盘追踪，不入1X2 shadow_candidates]`（宿主：[ou-handicap-divergence](playbooks/ou-handicap-divergence.md)）。
* [H3 · 热门单边连降+极端高平真空](drafts/H3.md) - `1X2 shadow方向：平`（双宿主：[reverse-inducement](playbooks/reverse-inducement.md) & [deep-water-resistance](playbooks/deep-water-resistance.md)）。
* [H4 · 深盘满水派发+平博反抽/超大球冷门](drafts/H4.md) - `1X2 shadow方向：主不败 | 客不败 | 平（单场择唯一显式1X2方向；禁写受让不败）`（宿主：[false-favorite-trap](playbooks/false-favorite-trap.md)）。
* [H5 · 外围稳/恢复 -0.25 合公允 vs 体彩杀水](drafts/H5.md) - `1X2 shadow方向：主胜 | 客胜（按让球方；禁写让球方）`（双宿主：[crushing-vig-suppression](playbooks/crushing-vig-suppression.md) & [multi-book-consensus-collapse](playbooks/multi-book-consensus-collapse.md)）。
* [H6 · 均势退/卡 -0.25 + 五巨头平 <= 3.35 锁平](drafts/H6.md) - `1X2 shadow方向：平 | 主不败 | 客不败（单场择唯一主方向；严禁写受让不败）`（宿主：[draw-compression-lock](playbooks/draw-compression-lock.md)）。
* [H7 · 弱势受让方欧指中临盘微幅单调收紧](drafts/H7.md) - `[纯亚盘复盘追踪，不入1X2 shadow_candidates]`（宿主：[odds-timeseries-dynamics](features/odds-timeseries-dynamics.md)）。
* [H8 · 深盘退 0.25 档消化水位后欧指全升+退后 0/7 热门低水+大小球同步退盘](drafts/H8.md) - `1X2 shadow方向：平 | 主不败 | 客不败（单场择唯一显式1X2方向；禁写受让不败）`（宿主：[false-favorite-trap](playbooks/false-favorite-trap.md)）。
* [H9 · 深盘连退 >=0.5 档后新档挂低水掩护（降盘+降水送便宜）](drafts/H9.md) - `1X2 shadow方向：平 | 主不败 | 客不败（单场择唯一显式1X2方向；禁写受让不败）`（宿主：[false-favorite-trap](playbooks/false-favorite-trap.md)）。

## 五、评估校准层与原典证据

* [评估与原典证据](evaluation/index.md)
* [概率预测评估、结果偏见隔离、严格局部评分规则与 26 篇学术原典总矩阵](evaluation/scoring-and-bias-firewall.md)
* [CORP 保序回归可靠性图、PAV 相邻违背者合并算法与 MCB-DSC-UNC 精确分解](evaluation/corp-calibration-decomposition.md)
* [条件预测能力检验（CPA）、博弈论置信序列与随时有效序贯 e-进程](evaluation/regime-drift-cpa-eprocess.md)
* [预测评估陷阱分类学、数据泄漏防线与德甲多赛季滚动样本外验证](evaluation/rolling-validation-anti-leakage.md)
* [共形预测（LAC / Mondrian / ACI）与 Inductive Venn-Abers 多概率校准边界](evaluation/conformal-prediction-and-venn-abers.md)
* [市场先验贝叶斯更新、随时有效混合 e-进程、指数遗忘 CUSUM 与 12 桶语境分层探索](evaluation/bayesian-updating-and-eprocess-tracker.md)
* [26 篇学术原典执行落点与英文原句总矩阵](evaluation/nineteen-papers-execution-matrix.md)
* [Lu & Lyu (2020) 时序交易黑马检测与 Stömmer (2023) 市场低效多源融合实证表](evaluation/lu-2020-stommer-2023-tables.md)
