---
type: Concept
title: OO-EPC 等置信收益去水与概率主权基准
description: 东京大学 Goto (2026) OO-EPC 凸优化去水算法、FL-GLM 冷热偏差幂律校准、抽水溢价审计、四大做市流派分工与三大跨流派合谋算子（掩护出货/共振设防/内幕警报）。
tags:
  - oo-epc
  - de-vigging
  - overround
  - probability-dominance
  - faction-stratification
  - collusion-operators
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-10T06:00:00Z"
verified:
  - by: human:i0ivi0i
    at: "2026-11-10T06:00:00Z"
    method: actuarial-audit
  - by: process:blind-test
    at: "2026-11-10T06:00:00Z"
sources:
  - id: goto_2026_oo_epc
    resource: https://arxiv.org/abs/2604.17194
    title: "Goto, Takeishi & Yairi (2026) — Forecast Sports Outcomes under Efficient Market Hypothesis:\
  \ Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models\
  \ (arXiv:2604.17194, pp. 1–13, Table 1–7, Figure 1–2)"
    author: "Kaito Goto, Naoya Takeishi & Takehisa Yairi"
    year: 2026
    usage_count: 274
  - id: dimitriadis_2021_corp
    resource: https://doi.org/10.1073/pnas.2016191118
    title: "Dimitriadis, Gneiting & Jordan (2021) — Stable Reliability Diagrams for Probabilistic\
  \ Classifiers (CORP, PNAS 118(8), pp. 1–6)"
    author: "Timo Dimitriadis, Tilmann Gneiting & Alexander I. Jordan"
    year: 2021
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial\
  \ Markets? (NBER w9422, pp. 1–42, Table I–VI)"
    author: "Steven D. Levitt"
    year: 2004
  - id: kaunitz_2017_mispricing
    resource: https://arxiv.org/abs/1710.02824
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers (arXiv:1710.02824v2,\
  \ pp. 1–30, Table 1)"
    author: "Lisandro Kaunitz, Shenjun Zhong & Javier Kreiner"
    year: 2017
  - id: egidi_2018_bayesian_odds
    resource: https://arxiv.org/abs/1802.08848
    title: "Egidi, Pauli & Torelli (2018) — Combining Historical Data and Bookmakers' Odds in\
  \ Modelling Football Scores (arXiv:1802.08848, pp. 1–31, Table 1–3)"
    author: "Leonardo Egidi, Francesco Pauli & Nicola Torelli"
    year: 2018
  - id: mandadapu_2024_ml_odds
    resource: https://arxiv.org/abs/2403.16282
    title: "Mandadapu (2024) — The Evolution of Football Betting: A Machine Learning Approach\
  \ to Match Outcome Forecasting and Bookmaker Odds Estimation (arXiv:2403.16282,\
  \ pp. 1–10, Table I–X)"
    author: "Purnachandra Mandadapu"
    year: 2024
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-10T06:00:00Z"
not:
  - term: 心算或比例归一替代 devig_oo_epc
    why: 比例归一（Multiplicative Conversion）假定庄家在所有赛果上均匀抽水（等价于假设幂律参数 beta=1.0），忽视了庄家在长尾高赔端承担的巨大赔付方差（Favorite-Longshot Bias），且大模型心算极易引入主观迎合偏差。
    instead: "强制调用官方 sports-math 工具 devig_oo_epc 获取无偏去水概率与抽水率（详见 [06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)）。"
  - term: 单凭欧指 OO-EPC 去水概率直接拍板最终 1X2 结论
    why: OO-EPC 仅反映 1X2 单市场隐含共识，且单参数 FLB 去水在高抽水商业机构上存在轻微的平局低估偏差（Goto 2026 Figure 1），无法单独识别欧指降赔引流而亚盘拒不升档的跨市场出货。
    instead: "对照 [03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md)\
  \ 与 [03-price-over-handicap](../playbooks/03-price-over-handicap.md) 做欧亚三盘联审。"
  - term: 在深盘（<=-1.0）触发掩护出货算子时前台 1X2 双选仅配“主胜+平局”而机械排除受让方独赢
    why: 深盘热门注码高度拥挤（>=85%），受让方独赢处于绝对筹码真空（<=5%），做市商掩护出货时的最大净赔付甜点包含受让方直接爆冷赢球（Levitt 2004 乘积真理）。
    instead: "触发掩护出货算子时严禁首选让球优势方独赢；前后台必须满足双盘自洽，后台让球落槌让负（受让赢盘），前台双选必须覆盖受让端爆冷（详见 [07-false-favorite-trap](../playbooks/07-false-favorite-trap.md)\
  \ 与 [10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)）。"
---

# OO-EPC 等置信收益去水与概率主权基准

> **唯一真家（SSOT）**：本概念卡是全系统**推演第 2 步（欧洲指数分析）**、**四大做市流派分工（`尖锐标杆` / `商业散户零售` / `欧陆体系防守哨兵` / `交易所与共识池`）**、**三大跨流派机构合谋判别算子（`【掩护出货算子】` / `【共振设防算子】` / `【内幕警报算子】`）**以及东京大学 Goto, Takeishi & Yairi (2026) **OO-EPC 与 FL-GLM 完整数学理论与 90,014 场实证数据**的唯一权威宿主。

---

## 一、核心理念与做市商精算机理

### 1.1 有效市场假说（EMH）下的去水刚需与两大心算失真

博彩机构开出的胜平负赔率 $(O_{\text{主}}, O_{\text{平}}, O_{\text{客}})$ 并非无偏概率倒数，而是叠加了非对称风险溢价与抽水（Overround / Margin）的报价。在有效市场假说（Efficient Market Hypothesis, EMH; Malkiel, 1989）下，比赛胜负相关的全部公开与半公开信息（主场优势、球员能力、战术体系、伤停与战意）均已被做市商精算团队吸收并映射进实时赔率之中，使得赔率隐含概率的预测精度显著优于官方排名体系（Leitner et al., 2010; Goto et al., 2026, p. 1）[^goto_2026_oo_epc]。大语言模型不具备高精度凸优化浮点运算能力，若在推演中心算去水概率，极易产生两类系统性失真：
1. **迎合偏见（Confirmation Bias）**：为迎合主观倾向捏造虚高概率；
2. **长尾冷门偏差（Favorite-Longshot Bias, FLB）**：简单按比例归一（Proportional / Multiplicative Normalization）假设庄家在热门与冷门上均匀抽水，忽视了庄家在长尾高赔端承担的巨大赔付方差（Griffith, 1949; Hodges et al., 2003）。

本系统统一采用东京大学 Kaito Goto, Naoya Takeishi & Takehisa Yairi (2026) 提出的 **OO-EPC（Odds-Only Equal-Profitability-Confidence）** 模型与 **FL-GLM（Favourite-Longshot-Bias-Adjusted Generalised Linear Model）** 理论框架[^goto_2026_oo_epc]：
- 庄家扣减抽水并非等比均摊，而是依据各赛果项的标准误差 $\sigma_i = \sqrt{1 - x_i^{-1}}$（或记作 $SE_i = \sqrt{1 - \pi_i}$）进行等置信度回退扣减，满足等盈利置信度条件 $(x_i^{-1} - \hat{y}_i)/\sqrt{1 - x_i^{-1}} = z$（即 $(q_i - \pi_i)/\sqrt{1 - \pi_i} = c$，Goto et al., 2026, Algorithm 5, Table 1–4, pp. 2–9）[^goto_2026_oo_epc]；
- 低赔热门端方差极小、抽水率低，高赔长尾端方差极大、风险溢价高[^levitt_2004_bookmaker]；
- 扣减后的三项无偏隐含概率严格满足全概率公理：$\pi_{\text{主}} + \pi_{\text{平}} + \pi_{\text{客}} = 1.000000$，并作为层次贝叶斯模型中的庄家先验基准（Egidi et al. 2018, Table 1–3, pp. 3–9；Mandadapu 2024, Table I–X, pp. 2–8）[^egidi_2018_bayesian_odds][^mandadapu_2024_ml_odds]；
- **跨机构去水共识与期望值（EV）精算**：当目标机构报价 $O_i^{\text{target}}$ 偏离平博/多机构去水共识 $\pi_i^{\text{OO-EPC}}$ 时，期望收益率为 $\text{EV}_i = \pi_i^{\text{OO-EPC}} \cdot O_i^{\text{target}} - 1$（Kaunitz et al. 2017, Table 1, pp. 6–12）[^kaunitz_2017_mispricing]，赛后通过 CORP 保序回归校准度分解 $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ 审计概率可靠性（Dimitriadis et al. 2021, pp. 1–6）[^dimitriadis_2021_corp]。

### 1.2 传统去水算法（Multiplicative / Shin / Power）与传统多参数 GLM 的四重理论证伪

Goto et al. (2026, pp. 2–6, 8–10) 在 90,014 场欧洲足球比赛（2012–2024 赛季，覆盖五大机构）上从公理推导与实证检验两个层面，系统证伪了现有纯赔率去水方法与传统广义线性模型的隐含假设：

1. **比例去水法（Multiplicative Conversion, Chernov & Vovk 2009）的“等额期望亏损假设”破产**：
   比例去水法假定赌客在所有赛果上承受相等的期望亏损率 $(1 - t/s)$（其中 $t$ 为胜出赛果数，$s = \sum x_i^{-1}$ 为账面总概率 Booksum）。根据 Goto et al. (2026) 的 **Property 5**，比例去水法等价于在 FL-GLM 模型中强行假设幂指数 $\beta = 1.0$（即市场不存在任何 FLB）。然而 Table 4 实证显示，五大机构的拟合幂参数 $\beta$ 全部显著大于 $1.0$（介于 $1.06 \sim 1.15$，校准倒数口径 $\alpha = 1/\beta \in [0.864, 0.912] < 1.0$），证明比例去水系统性高估冷门胜率、低估热门胜率。
2. **Shin 转换（Numerical Shin, Štrumbelj 2014; Analytical Shin, Kizildemir et al. 2025）的“内幕交易驱动抽水假设”破产**：
   Shin (1991, 1992) 假设庄家通过压低高赔率来防范占比为 $z$ 的内幕知情交易者（Insiders）。Goto et al. (2026) 通过 **Proposition 1** 与 **Proposition 2** 严格证明：无论是假设仅胜出赛果存在内幕者的数值变体，还是允许任意赛果存在内幕者的解析变体，当内幕比例趋于零（$z_\beta \to 0$ 或 $z_i \to 0$）时，均导出账面总概率 $s \to t$（即赔率退化为无抽水公平赔率）。这意味着：**若 Shin 假说成立，则抽水越薄（Booksum $s$ 越小）的市场，由于参与其中的知情内幕者越少，其赔率精度应当越差（Log-Loss 越高）**。但 Table 3 跨赛季实证表明，五大机构的平均 Booksum 与平均 Log-Loss 之间仅呈微弱正相关（$r \in [0.0661, 0.1085]$，即抽水越厚反而误差略大），且 $p$-value 全部高达 $0.4093 \sim 0.6159$（远超 $0.05$），彻底证伪了 Shin 转换的核心前提。
3. **幂律去水法（Power Conversion, Clarke et al. 2017）的“无截距归一化假设”破产**：
   Power 去水法通过数值迭代寻找常数 $\beta$ 使 $\sum_{i=1}^k x_i^{-\beta} = t$。根据 **Property 6**，该算法等价于在幂律回归 $\hat{y}_i = \exp(\beta_0) x_i^{-\beta}$ 中强行假定归一化截距项恒等于 $1.0$。然而 Table 4 显示，五大机构未强行截断前的平均归一化项均显著偏离 $1.0$（原始分母均值 $0.95 \sim 0.98 < 1.0$，校准倒数口径 $\bar{Y} \in [1.024, 1.094] > 1.0$），证明无截距幂律假设与真实赔率分布矛盾。
4. **传统多参数 GLM（Multinomial & Ordered Logistic Regression）的“重复拟合 EMH 已捕获关系”破产**：
   多项逻辑回归（Baxter, 1990）试图拟合不同选项赔率间的组合关系，序数逻辑回归（McCullagh, 1980）试图拟合赔率间的序数等级关系。然而在 EMH 下，做市商开出的赔率本身已经完整吸收了选项间的相对强弱与序数信息；用多参数模型重复拟合这些关系只会引入过拟合噪音，导致样本外 Log-Loss 全面劣于仅用单参数修正 FLB 的 FL-GLM（Table 2）。

### 1.3 四大做市流派分工与三大机构合谋判别算子（Faction Stratification & Collusion Operators）

1. **四大做市流派全谱系分工（戒除平博一言堂，每场强制至少 2 类不同流派交叉对质）**：
   - ① **尖锐标杆流派（Low-Margin Sharp Anchor）**：平博（Pinnacle `177/47`）、易胜博（`12`）、沙巴（IBC/SBO）——抽水极低（`2.0%~2.5%`）、欢迎职业大单套利，其 OO-EPC 去水概率位移 $\Delta P_{\text{devig}}$ 与亚盘水位位移 $\Delta w$ 代表真实聪明钱底牌；
   - ② **商业散户零售流派（Mass-Retail Market Makers）**：皇冠（Crown `545/3`）、Bet365（`281/8`）、188Bet（`42`）、伟德（`81`）——直面全球海量散户注码，常通过单边压低热门标称赔率营造“稳胜”假象引流出货；
   - ③ **欧陆体系防守哨兵流派（European System Sentinels）**：威廉希尔（William Hill `115/9`）、立博（Ladbrokes `82`）、澳彩（Macauslot `80/1`）、SNAI（`110`）、Interwetten（`19`）、Bwin（`255`）——擅长在本土联赛与平局/受让端提前锁死赔付安全垫；
   - ④ **交易所与共识池流派（Exchange & Consensus Pool）**：必发（Betfair `2`）、香港马会（HKJC `432/48`）、Marathon、Betway、Unibet、Paddy Power、10Bet——提供市场撮合深度与特许资金池交叉印证。
   - **⚠️ 中国体彩（`1129`）物理隔离铁律**：体彩返还率约 $88\%$，不属于国际做市流派，**100% 隔离于“X 家主流机构同向下调/设防”计数分子分母之外**；唯一法定用途是与平博（`177`）比对【体彩平博剪刀差】（详见 [09-crushing-vig-suppression](../playbooks/09-crushing-vig-suppression.md) 与 [10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)）。
2. **三大跨流派机构合谋判别算子（Pinnacle × Retail × Sentinel 双轴测度）**：
   - ① **【掩护出货算子】（特许/商业做热诱买 vs 尖锐/交易所逆势派发）**：特许彩池（体彩 `1129` / 马会 `432`）或部分商业庄单边大幅压低热门标称赔率造势（与平博形成 $\ge +3.5\%$ 的去水剪刀差），但尖锐标杆平博（`177`）**全周期（严格按初盘 $t_0 \to$ 终盘 $t_{\text{latest}}$ 核算，严禁截取日内脉冲高点 $t_{\text{ext}}$ 伪造降赔）** OO-EPC 去水胜率实质逆向下跌（$\Delta P_{\text{devig}}(t_0 \to t_{\text{latest}}) \le -1.5\%$，或出现真實欧亚背离 $\Delta_{\text{AH-1X2}} = w_{\text{actual}} - w_{\text{fair}}(h) \ge +0.08$）、必发交易所（`2`）热门胜赔较初盘明显拉升、欧陆哨兵（威廉 `115` / 10Bet `16`）逆势压低受让独赢或平赔，且亚盘（皇冠 `3` / 易胜博 `12` / 平博 `47`）退盘或在临盘最后 3–6 小时内上盘水位实质恶化（$\Delta w_{\text{late}} \ge +0.04$） ➔ **定性为掩护出货，严禁首选让球优势方独赢，亦严禁误套《战法 01 假摔震仓》或《战法 09 共振真防》**。
     - **【浅盘公允高水、升盘阻上与借伤洗盘恢复 `-0.25` 门槛免疫边界 vs 初盘受让低水强升满水诱上否决律】**：在平手升平半（`0.0 -> -0.25`）、死守平半（`-0.25`）或**早中盘借重度公开伤停（如缺阵 $\ge 6$ 人）从 `-0.5` 恐慌退至 `0.0` 平手洗盘后、临盘 6h 内主流 $\ge 5/7$ 家亚盘（含平博 `47` / 皇冠 `3` / Bet365 `8`）集体重新升回 `-0.25` 恢复让球门槛**的浅盘局中，只要让球方平博（`177`）终盘 OO-EPC 去水胜率 $\pi_{\text{fav}}^* \ge 40.0\%$ 稳居三项第一、实盘贴水满足 $\Delta_{\text{AH-1X2}} = w_{\text{actual}} - w_{\text{fair}}(-0.25) \le +0.05$ 且**未触发下方假升盘诱上条件**，即属零背离公允自洽、升盘或临盘恢复门槛高水阻上护上盘，免疫【掩护出货算子】。**但若同时满足：① 初盘为 `0.0`（平手）且现受让方在初盘处于 $\le 0.88$ 低水优势侧（现让球方初盘 $\ge 0.96$ 高水）；② 后市逆初盘强升至平半（`0.25` 或客让 `-0/0.5`），但平博欧指让球方独赢仍 $\ge 2.40$（$\pi_{\text{fav}}^* < 41.5\%$）且全市场主流亚盘临盘让球方水位 100% 高挂 $\ge 1.00$ 满水/超高水（受让方压在 $\le 0.88$ 低水）；③ 大小球死锁在 $\le 2.0$ 球极小盘（或体彩 `1129` / 马会 `432` 借名气与伤停单边压低让球方引流），则 100% 触发【掩护出货算子（平手强升平半满水诱上）】，严禁选让球方独赢，双选强制反转锁定受让方不败（【受让胜+平】）！**
     - **深盘大热客胜/受让爆冷对冲与退档整球盘吸筹警报（Underdog Upset Hedge，Levitt 2004 乘积真理）**：在深盘热门局（让球 $\le -1.0$ 或 $-1.25$）中，散户筹码过度拥挤于优势方（$w_{\text{fav}} \ge 85\%$），受让方独赢处于全市场绝对筹码真空（$w_{\text{dog}} \le 5\%$）。触发【掩护出货算子】（含**亚盘从 `1.5/1.25` 深盘连退至 `1.0` 整球盘降低走水门槛吸筹 + 平博欧指主胜暴涨 $\ge +0.15$ 去水暴跌 $\ge 5.0\%$ + 大小球逆势从 `2.75` 升至 `3.0` 球大盘 + 必发平赔大幅拉高 $\ge +0.50$ 走两头**）时，做市商最小净赔付落点直指受让端爆冷（受让方独赢或冷平），后台让球盘强制落槌【让负】（受让方赢盘），前台 1X2 **严禁以“1球小胜走水也赢半下盘”或“双方伤停对冲”为借口保留热门独赢为首选**，双选必须直接覆盖**受让方爆冷独赢**（如【负+平】或【胜+负】）！
   - ② **【共振设防算子】（全流派真金白银封口）**：优势方虽伴随公开伤停或轮换利空，但欧陆哨兵、商业零售庄与尖锐平博同步压低赔率与亚盘贴水（$\le 0.85 \sim 0.88$），且平博 OO-EPC 去水绝对胜率实质性抬升（$\Delta P_{\text{devig}} \ge +1.5\%$）、亚盘稳守或升档 $\rightarrow$ **定性为全流派共振设防，顺庄正路打穿**（参见 [04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md)）。
   - ③ **【内幕警报算子】（暗度陈仓锁让球/防逼平）**：商业零售庄表面下调平赔引流，而欧陆哨兵锁死高平赔却在让球盘受让端/一球门槛贴极限超低水，或尖锐平博在临盘独自单边暴砸受让端且亚盘同步下砸 $\ge 0.08$ 水（或体彩关闭单固 `HAD=None`） $\rightarrow$ **定性为暗度陈仓，锁定让球不败（让平/让负）或冷平通杀**（参见 [09-crushing-vig-suppression](../playbooks/09-crushing-vig-suppression.md)）。

---

## 二、数学模型、定理与核心公式推导

本节完整收录 Goto, Takeishi & Yairi (2026, pp. 2–7, 11) 的全部 6 个核心算法（Algorithms 1–6）、5 个理论命题（Propositions 1–4, 7）与 2 个等价性质（Properties 5–6）的严格数学推导。

### 2.1 四类现有纯赔率去水算法数学定义（Algorithms 1–4）

设比赛共有 $k$ 个完备互斥赛果（足球 1X2 市场中 $k=3$），最终胜出赛果数为 $t$（标准独赢市场 $t=1$）。做市商报价向量为 $\mathbf{x} = [x_1, x_2, \dots, x_k]$，赔率倒数向量为 $\mathbf{x}^{-1} = [x_1^{-1}, x_2^{-1}, \dots, x_k^{-1}]$（其中 $x_i^{-1} = 1/x_i$），账面总概率（Booksum）定义为 $s = \sum_{i=1}^{k} x_i^{-1}$。

1. **Algorithm 1：比例去水法（Multiplicative Conversion）**：
   $$s = \frac{1}{t} \sum_{i=1}^{k} x_i^{-1}, \qquad \hat{y}_i = \frac{x_i^{-1}}{s} = \frac{t \cdot x_i^{-1}}{\sum_{j=1}^{k} x_j^{-1}}, \quad i = 1, \dots, k$$
2. **Algorithm 2：Shin 转换数值变体（Numerical Variant of Shin Conversion, Štrumbelj 2014）**：
   设收敛阈值 $\delta = 10^{-12}$，初始化前步与当前步内幕交易者比例 $z_\alpha = 0,\; z_\beta = 1/\delta$，账面总和 $s = \sum_{i=1}^{k} x_i^{-1}$。当 $|z_\alpha - z_\beta| > \delta$ 时循环迭代更新：
   $$z_\alpha \leftarrow z_\beta, \qquad z_\beta \leftarrow \frac{\sum_{i=1}^{k} \sqrt{z_\alpha^2 + 4(1 - z_\alpha)\frac{x_i^{-2}}{s}} - 2}{k - 2}$$
   收敛后输出隐含概率向量：
   $$\hat{y}_i = \frac{\sqrt{z_\beta^2 + 4(1 - z_\beta)\frac{x_i^{-2}}{s}} - z_\beta}{2(1 - z_\beta)}, \quad i = 1, \dots, k$$
3. **Algorithm 3：Shin 转换解析变体（Analytical Variant of Shin Conversion, Kizildemir et al. 2025）**：
   对每个赛果 $i$ 计算互补向量 $c_i$、分项内幕参数 $z_i$、未归一化概率 $\hat{y}_i$ 与归一化因子 $t^*$：
   $$c_i = x_i^{-1} - (s - x_i^{-1}) = 2x_i^{-1} - s, \qquad z_i = \frac{(s - 1)(c_i^2 - s)}{s(c_i^2 - 1)}$$
   $$\hat{y}_i = \frac{\sqrt{z_i^2 + 4(1 - z_i)\frac{x_i^{-2}}{s}} - z_i}{2(1 - z_i)}, \qquad t^* = \frac{1}{t}\sum_{i=1}^{k} \hat{y}_i, \qquad \bar{\hat{y}}_i = \frac{\hat{y}_i}{t^*}$$
4. **Algorithm 4：幂律去水法（Power Conversion, Clarke et al. 2017）**：
   初始化幂常数 $\beta = 1.0$ 与极小正步长 $\alpha > 0$，当 $\sum_{i=1}^{k} x_i^{-\beta} > t$ 时递增 $\beta \leftarrow \beta + \alpha$，终止时输出：
   $$\hat{y}_i = x_i^{-\beta}, \quad i = 1, \dots, k$$

### 2.2 Shin 转换极限命题与证明（Propositions 1 & 2）

- **Proposition 1**：*当成功赛果数 $t=1$ 时，随着内幕交易者比例 $z_\beta \to 0$，数值版 Shin 转换（Algorithm 2）下的博彩赔率逼近公平赔率（$s \to 1$）。*
  **证明**：对 Algorithm 2 的 $\hat{y}_i$ 取 $z_\beta \to 0$ 极限：
  $$\lim_{z_\beta \to 0} \hat{y}_i = \lim_{z_\beta \to 0} \frac{\sqrt{z_\beta^2 + 4(1 - z_\beta)\frac{x_i^{-2}}{s}} - z_\beta}{2(1 - z_\beta)} = \frac{\sqrt{4 \cdot \frac{x_i^{-2}}{s}}}{2} = \frac{x_i^{-1}}{\sqrt{s}}$$
  对全部 $k$ 个赛果求和并代入全概率归一化条件 $\sum_{i=1}^{k} \hat{y}_i = 1$：
  $$\lim_{z_\beta \to 0} \sum_{i=1}^{k} \hat{y}_i = \sum_{i=1}^{k} \frac{x_i^{-1}}{\sqrt{s}} = \frac{1}{\sqrt{s}} \sum_{i=1}^{k} x_i^{-1} = \frac{s}{\sqrt{s}} = \sqrt{s} = 1 \implies s = 1$$
  故当 $z_\beta \to 0$ 时必有 $s \to 1$，证毕。$\blacksquare$

- **Proposition 2**：*随着内幕交易者比例 $z_i \to 0$，解析版 Shin 转换（Algorithm 3）下的博彩赔率逼近公平赔率（$s = t$）。*
  **证明**：对 Algorithm 3 的中间概率 $\hat{y}_i$ 取 $z_i \to 0$ 极限得 $\lim_{z_i \to 0} \hat{y}_i = \frac{x_i^{-1}}{\sqrt{s}}$，求和得 $\lim_{z_i \to 0} \sum_{i=1}^{k} \hat{y}_i = \sqrt{s}$。此时归一化因子 $t^* = \frac{1}{t}\sum_{i=1}^{k} \hat{y}_i \to \frac{\sqrt{s}}{t}$，归一化概率收敛为：
  $$\bar{\hat{y}}_i = \frac{\hat{y}_i}{t^*} \xrightarrow{z_i \to 0} \frac{x_i^{-1} / \sqrt{s}}{\sqrt{s} / t} = \frac{x_i^{-1} \cdot t}{s}$$
  结合 $z_i = \frac{(s-1)(c_i^2 - s)}{s(c_i^2 - 1)} \to 0$ 导出账面总概率满足 $s = t$，证毕。$\blacksquare$

### 2.3 OO-EPC 等盈利置信度去水模型推导（Proposition 3 & Algorithm 5）

- **Proposition 3（做市商等利目标下的独立注单线性律）**：*做市商无论哪种赛果打出均获得相同利润率的目标（Sumpter, 2016），隐含了押注在各赛果上的独立注单数量与该赛果的赔率倒数 $x_i^{-1}$ 呈严格线性正比关系。*
  **证明**：设与各赛果独立注单数量成正比的权重向量为 $\mathbf{b} = [b_1, b_2, \dots, b_k]$。当赛果 $j$ 最终胜出时，做市商获得的利润率为 $1 - \frac{b_j x_j}{\sum_{i=1}^{k} b_i}$。当做市商在任意赛果下获得相等利润率时：
  $$1 - \frac{b_1 x_1}{\sum_{i=1}^{k} b_i} = 1 - \frac{b_2 x_2}{\sum_{i=1}^{k} b_i} = \dots = 1 - \frac{b_k x_k}{\sum_{i=1}^{k} b_i} \iff b_1 x_1 = b_2 x_2 = \dots = b_k x_k$$
  当取 $b_i = x_i^{-1} = 1/x_i$（$\forall i$）时，恒有 $x_1^{-1} x_1 = x_2^{-1} x_2 = \dots = x_k^{-1} x_k = 1$。因此各赛果的独立注单量正比于其赔率倒数 $x_i^{-1}$，证毕。$\blacksquare$

- **Algorithm 5（OO-EPC 闭式去水算法）**：
  由于独立注单样本量正比于 $x_i^{-1}$，选项 $i$ 的赔率倒数标准误差（Standard Error, SE）分母即为 $x_i^{-1}$：
  $$\sigma_i = \sqrt{\frac{x_i^{-1}\left(1 - x_i^{-1}\right)}{x_i^{-1}}} = \sqrt{1 - x_i^{-1}}, \quad i = 1, \dots, k$$
  为使所有赔率倒数扣减相同倍数 $z$ 的标准误差后总和恰好等于成功赛果数 $t$，统一扣减系数 $z$ 为：
  $$z = \frac{\left(\sum_{i=1}^{k} x_i^{-1}\right) - t}{\sum_{i=1}^{k} \sigma_i} = \frac{\left(\sum_{i=1}^{k} x_i^{-1}\right) - t}{\sum_{i=1}^{k} \sqrt{1 - x_i^{-1}}}$$
  若满足全正性约束 $\forall i,\; z < \frac{x_i^{-1}}{\sigma_i}$（在 90,014 场足球历史库中满足率 $> 99.9\%$），则直接输出 OO-EPC 去水概率向量；否则回退运行 Algorithm 1：
  $$\hat{y}_i = x_i^{-1} - z\sigma_i = \frac{1}{x_i} - \left(\frac{\sum_{j=1}^{k} x_j^{-1} - t}{\sum_{j=1}^{k} \sqrt{1 - x_j^{-1}}}\right)\sqrt{1 - \frac{1}{x_i}}, \quad i = 1, \dots, k$$

### 2.4 FL-GLM 广义线性模型、等价性质与双参数平局扩展（Algorithm 6, Proposition 4, Properties 5–6, Proposition 7）

- **Algorithm 6（FL-GLM 单参数冷热校准模型）**：给定历史比赛赔率倒数矩阵 $X^{-1}$ 与真实赛果独热矩阵 $Y$，通过梯度上升迭代更新唯一参数 $\beta$ 以最大化多项对数似然：
  $$\hat{Y}_{ij} = X_{ij}^{-\beta}, \qquad \bar{\hat{Y}}_{ij} = \frac{\hat{Y}_{ij}}{\sum_{m=1}^{k} \hat{Y}_{im}} = \frac{X_{ij}^{-\beta}}{\sum_{m=1}^{k} X_{im}^{-\beta}}, \qquad \ln L = \sum_{i=1}^{n} \sum_{j=1}^{k} Y_{ij} \ln \bar{\hat{Y}}_{ij}$$
- **Proposition 4**：*当传统幂律回归 $\hat{y} = \exp(\beta_0) X^{-\beta}$ 的固定截距项 $\exp(\beta_0)$ 被自适应归一化项 $\exp(\beta_{0,i}) = 1 / \sum_{j=1}^{k} X_{ij}^{-\beta}$ 替换时，幂律回归严格等价于 FL-GLM。*
- **Property 5**：*当 $\beta = 1.0$ 时，FL-GLM 退化为比例去水法（Algorithm 1）：$\bar{\hat{Y}}_{ij} = X_{ij}^{-1} / \sum_{m=1}^{k} X_{im}^{-1}$。*
- **Property 6**：*当移除归一化分母（即假定 $\sum_{j=1}^{k} \hat{Y}_{ij} = 1$）并将 $\beta$ 替换为逐场参数向量时，FL-GLM 退化为幂律去水法（Algorithm 4）：$\bar{\hat{Y}}_i = x^{-\beta}$。*
- **Proposition 7（Log-Loss 与做市商赔付率等价定理）**：*自然对数损失函数 $L(y, \hat{y}) = -\frac{1}{N}\sum_{i=1}^{N}\sum_{j=1}^{3} y_{ij} \ln(\hat{y}_{ij})$ 精确捕获做市商盈利能力。*
  **证明**：设对同一胜出赛果，庄家 A 与庄家 B 的赔率分别为 $x_A, x_B$，相对赔付比率为 $u = x_B / x_A$。两者在该赛果上的对数损失之差为 $v = -\ln(x_B^{-1}) + \ln(x_A^{-1}) = \ln(x_B / x_A)$，故 $u = \exp(-v)$（或逆向比率 $\exp(v)$），证明平均 Log-Loss 之差直接决定公平赔率下的平均赔付比率，证毕。$\blacksquare$
- **双指数平局扩展模型（Two-Parameter Draw-Specific Extension, Goto et al. 2026, p. 11）**：为消除单一全局参数 $\beta$ 对平局概率的系统性低估，将决胜项（主胜/客胜）与平局项分离赋予独立幂参数 $\beta_{\text{decisive}}$ 与 $\beta_{\text{draw}}$（满足 $\beta_{\text{draw}} < \beta_{\text{decisive}}$）：
  $$\hat{Y}_{\text{decisive}} = X_{\text{decisive}}^{-\beta_{\text{decisive}}}, \qquad \hat{Y}_{\text{draw}} = X_{\text{draw}}^{-\beta_{\text{draw}}}, \qquad p\left(D \mid \{\beta_{\text{decisive}}, \beta_{\text{draw}}\}\right) = \sum_{i=1}^{n} \sum_{j=1}^{k} Y_{ij} \ln \bar{\hat{Y}}_{ij}$$

---

## 三、实证数据表与图表视觉规律转写（Tables & Figures）

本节完整重构 Goto et al. (2026, pp. 8–12) 在 90,014 场足球比赛（2012–2024 赛季，五大机构）及 9 届 Kaggle 篮球预测竞赛（2019–2025）上的全部 7 张实证数据表（Tables 1–7）与 2 幅预期平局柱状图（Figures 1–2）。

### 3.1 五大机构去水精度对数损失对比表（Goto Tables 1 & 2）

#### Table 1：五种纯赔率去水方法（Odds-Only Methods）在五大机构上的平均自然对数损失（Mean Log-Loss）
*样本：$N = 90,014$ 场足球赛。数值越小代表概率准确度与庄家定价还原度越高；粗体表示通过 $0.05$ 双尾 Bootstrap 显著性检验（Goto et al., 2026, p. 8）。*

| 纯赔率去水方法 (Odds-Only Method) | Bet365 (`281`) | Bet&Win (Bwin `255`) | Interwetten (`19`) | Pinnacle (平博 `177`) | William Hill (威廉希尔 `115`) | 跨流派实证结论 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Multiplicative (比例去水)** | 1.00372 | 1.00417 | 1.00575 | 1.00449 | 1.00425 | 全线最差：忽略 FLB，在高抽水哨兵（Interwetten）上失真最剧烈 |
| **Numerical Shin (数值版 Shin)** | **1.00336** | 1.00356 | 1.00477 | 1.00432 | 1.00360 | 仅在 Bet365 上微弱领先，其余四家均劣于 OO-EPC |
| **Analytical Shin (解析版 Shin)** | 1.00362 | 1.00368 | 1.00479 | 1.00430 | 1.00404 | 解析近似在零售与哨兵机构上全面劣于 OO-EPC |
| **Power Conversion (幂律去水)** | **1.00334** | 1.00350 | 1.00455 | 1.00431 | **1.00349** | 在英系商业机构（Bet365、William Hill）上表现优异 |
| **Proposed OO-EPC (等利置信度)** | 1.00341 | **1.00349** | **1.00449** | **1.00428** | 1.00359 | **在多数机构（3/5：Bwin、Interwetten、Pinnacle）上显著夺冠** |

#### Table 2：三种广义线性模型（GLMs）在五大机构上的平均自然对数损失（Mean Log-Loss）
*粗体表示在 $0.05$ 双尾 Bootstrap 检验下显著优于所有对比模型（Goto et al., 2026, p. 8）。*

| 广义线性模型 (Generalised Linear Model) | Bet365 (`281`) | Bet&Win (Bwin `255`) | Interwetten (`19`) | Pinnacle (平博 `177`) | William Hill (威廉希尔 `115`) | 实证裁决 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Multinomial Logistic (多项逻辑回归)** | 1.00573 | 1.00601 | 1.00550 | 1.00557 | 1.00473 | 试图重复捕捉 EMH 赔率已蕴含的交叉关系，参数冗余 |
| **Ordered Logistic (序数逻辑回归)** | 1.00722 | 1.00766 | 1.00684 | 1.00680 | 1.00637 | 强加序数结构破坏三项非线性平衡，全线垫底 |
| **Proposed FL-GLM (单参数冷热校准)** | **1.00375** | **1.00404** | **1.00333** | **1.00306** | **1.00239** | **5/5 全线显著夺冠**：单参数精准校正 FLB |

### 3.2 传统去水假设证伪表（Goto Tables 3 & 4）

#### Table 3：各纯赔率方法下“对数损失（Log-Loss）”与“账面总概率（Booksum $s$）”跨赛季相关性检验
*直接证伪 Shin 转换 Propositions 1 & 2 隐含的“低抽水对应低精度（负相关）”假说（Goto et al., 2026, p. 9）。*

| 纯赔率去水方法 (Odds-Only Method) | Log-Loss 与 Booksum 相关系数 $r$ | 显著性 $p$-value | 统计检验结论 |
| :--- | :---: | :---: | :--- |
| **Multiplicative (比例去水)** | $+0.1085$ | $0.4093$ | 微弱正相关且不显著（$p > 0.05$），否定 Shin 假设 |
| **Numerical variant of Shin** | $+0.0744$ | $0.5723$ | 不显著（$p = 0.5723$），无证据支持内幕比例驱动账面抽水 |
| **Analytical variant of Shin** | $+0.0828$ | $0.5294$ | 不显著（$p = 0.5294$），解析版 Shin 前提同样不成立 |
| **Power Conversion (幂律去水)** | $+0.0672$ | $0.6097$ | 不显著（$p = 0.6097$） |
| **Proposed OO-EPC (本文方法)** | $+0.0661$ | $0.6159$ | 相关性最低，对不同抽水厚度免疫性最强 |

#### Table 4：五大机构 FL-GLM 拟合幂指数与归一化截距项完整对照表
*同时列出论文 ODL 原文口径（$\beta > 1$、归一化分母均值 $\text{Mean } \sum_{j=1}^k \hat{Y}_{ij} < 1$）与校准稿倒数口径（$\alpha = 1/\beta < 1$、95% CI 及账面均值 $\bar{Y} > 1$），证伪 Multiplicative（$\beta=1$）与 Power（归一化项 $=1$）两大假设（Goto et al., 2026, p. 9）。*

| 博彩机构与流派定位 | 原始 FL-GLM 幂参数 $\beta$ | 原始归一化项均值 $\text{Mean } \sum_{j=1}^k \hat{Y}_{ij}$ | 校准稿幂常数 $\alpha$ | 校准稿 $\alpha$ 的 95% CI | 校准稿均值归一化项 $\bar{Y}$ | 做市流派微观指纹解读 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Pinnacle (尖锐标杆 `177`)** | **1.06** | **0.97** | **0.912** | $[0.906, 0.918]$ | **1.024** | 抽水最薄（2.4%），FLB 最小（$\beta=1.06$），定价最接近真实概率 |
| **Bet365 (商业散户零售 `281`)** | **1.08** | **0.98** | **0.881** | $[0.875, 0.887]$ | **1.052** | 标准商业抽水（5.2%），中等冷门风险溢价 |
| **William Hill (欧陆哨兵 `115`)** | **1.12** | **0.96** | **0.879** | $[0.873, 0.885]$ | **1.058** | 抽水 5.8%，高赔端压价显著（$\beta=1.12$） |
| **Bet&Win (欧陆哨兵 `255`)** | **1.12** | **0.96** | **0.875** | $[0.869, 0.881]$ | **1.068** | 抽水 6.8%，对长尾冷门施加高额安全垫 |
| **Interwetten (欧陆哨兵 `19`)** | **1.15** | **0.95** | **0.864** | $[0.858, 0.870]$ | **1.094** | **抽水最厚（9.4%）且 FLB 最强（$\beta=1.15$）**：一旦独降冷门即高危设防 |

### 3.3 平局低估偏差柱状图视觉规律转写（Goto Figures 1 & 2）

#### Figure 1 转写：五种纯赔率去水方法隐含的预期平局场次 vs 实际平局场次（$N = 90,014$ 场）
*视觉规律与精算定理：由于平局通常处于 $3.10 \sim 4.50$ 的中长赔区间，所有对三项施加无差别 FLB 扣减的去水方法（Numerical Shin、Analytical Shin、Power、OO-EPC）都会过度削减平局概率，导致预期平局总数低于真实平局数；而不做 FLB 修正的 Multiplicative 反而与真实平局数吻合。这证明**平局的冷热偏差（FLB）显著弱于主客胜决胜项**（Goto et al., 2026, pp. 8–10）。*

| 博彩机构 (Bookmaker) | Multiplicative 预期平局数 | Numerical Shin 预期平局数 | Analytical Shin 预期平局数 | Power 预期平局数 | OO-EPC 预期平局数 | 真实发生平局数 (Actual Draws) | 双尾泊松检验（$p < 0.05$）显著低估平局的方法 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Bet365** | 23,575.9 | 23,299.6 | 23,226.6 | 23,119.0 | 23,133.6 | **23,649** | Numerical Shin, Analytical Shin, Power, OO-EPC |
| **Bet&Win (Bwin)** | 23,583.6 | 23,242.2 | 23,266.9 | 23,029.8 | 23,054.0 | **23,534** | Analytical Shin, Power, OO-EPC |
| **Interwetten** | 22,812.8 | 22,450.6 | 23,006.8 | 22,221.4 | 22,051.0 | **22,528** | Analytical Shin, Power, OO-EPC |
| **Pinnacle (平博)** | 23,373.6 | 22,871.7 | 23,075.0 | 23,095.3 | 23,120.1 | **23,414** | 仅 Analytical Shin（**平博下 OO-EPC 平局无显著低估**） |
| **William Hill** | 23,583.8 | 22,925.9 | 23,033.7 | 22,985.6 | 22,176.0 | **23,224** | Analytical Shin（及高抽水端单参数过度扣减） |

#### Figure 2 转写：三种广义线性模型（GLMs）隐含的预期平局场次 vs 实际平局场次（测试集子样本）
*视觉规律：单参数 FL-GLM 在 4 家商业机构上显著低估平局（唯独在 Pinnacle 上不显著），而拥有类别独立参数的 Multinomial / Ordered Logistic 无显著平局偏差（Goto et al., 2026, p. 10）。*

| 博彩机构 (Bookmaker) | Multinomial Logistic 预期平局 | Ordered Logistic 预期平局 | FL-GLM (Ours) 预期平局 | 测试集真实平局 (Actual Draws) | 双尾泊松检验（$p < 0.05$）结论 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Bet365** | 11,767.0 | 11,797.9 | 11,523.0 | **11,900** | FL-GLM 显著低估（$-377.0$ 场）；逻辑回归无偏差 |
| **Bet&Win (Bwin)** | 11,804.3 | 11,837.7 | 11,389.6 | **11,720** | FL-GLM 显著低估（$-330.4$ 场）；逻辑回归无偏差 |
| **Interwetten** | 11,341.3 | 11,368.0 | 10,947.3 | **11,195** | FL-GLM 显著低估（$-247.7$ 场）；逻辑回归无偏差 |
| **Pinnacle (平博)** | 11,752.5 | 11,784.8 | 11,478.8 | **11,652** | **无显著偏差**（Pinnacle 尖锐盘下无需额外平局补偿） |
| **William Hill** | 11,574.0 | 11,603.4 | 11,398.2 | **11,624** | FL-GLM 显著低估（$-225.8$ 场）；逻辑回归无偏差 |

### 3.4 Kaggle 年度体育预测竞赛真实不确定性检验表（Goto Tables 5–7）

#### Table 5, Table 6 & Table 7：2019–2025 Kaggle NCAA 篮球预测竞赛战绩、二项分布显著性与男女篮 Log-Loss 奖牌阈值对比

| 竞赛届次与组别 (Table 5) | 实盘结果与百分位 (Result) | 评估标准 (Table 6 Criteria) | 成功率与二项检验 $p$-value | 2019–2022 独立赛制届次 (Table 7) | 金牌 / 银牌 / 铜牌 Log-Loss 阈值 |
| :--- | :--- | :--- | :---: | :--- | :---: |
| **2019 Mens / Womens** | 无奖牌 / **银牌 (95th)** | **Top 10% 完赛率 (5/9)** | $55.6\%$ ($p = 0.0009^{***}$) | **2019 Mens vs Womens** | 男 $0.43815 / 0.45214 / 0.46116$ vs 女 **$0.34042 / 0.36147 / 0.37425$** |
| **2021 Mens / Womens** | 无奖牌 / **银牌 (90th)** | **总奖牌率 (5/9)** | $55.6\%$ ($p = 0.0038^{**}$) | **2021 Mens vs Womens** | 男 $0.56942 / 0.58990 / 0.60065$ vs 女 **$0.40776 / 0.43979 / 0.45302$** |
| **2022 Mens / Womens** | 无奖牌 / **金牌 (98th)** | **银牌及以上率 (3/9)** | $33.3\%$ ($p = 0.0229^{*}$) | **2022 Mens vs Womens** | 男 $0.58480 / 0.60358 / 0.61141$ vs 女 **$0.41333 / 0.42675 / 0.43643$** |
| **2023 Combined** | 无奖牌 | **金牌率 (1/9)** | $11.1\%$ ($p = 0.1225$) | **含女篮届次总奖牌率 (5/6)** | $83.3\%$ ($p = 0.0005^{***}$) |
| **2024 / 2025 Combined** | **铜牌 (91st) / 铜牌 (90th)** | **含女篮银牌+ / 金牌率** | $50.0\%$ ($p = 0.0080^{**}$) / $16.7\%$ ($p = 0.0867$) | **信噪比结论** | 赛果噪音越小，OO-EPC 优势越显著 |

---

## 四、十步推演与赛后复盘执行落点

在**推演第 2 步（欧洲指数分析）**提取核心做市机构（平博 `177`、威廉希尔 `115`、立博 `82`、Bet365 `281`、澳彩 `80`、皇冠 `545`）的初盘与最新盘后，必须调用官方 `sports-math` MCP 工具 `devig_oo_epc`：

```python
call_mcp_tool(
    ServerName="sports-math",
    ToolName="devig_oo_epc",
    Arguments={"home_odds": 2.10, "draw_odds": 3.40, "away_odds": 3.55}
)
```

拿到返回的 `probabilities`、`percentages` 与 `margin` 后，按以下四项规约执行盘赔微观指纹审计与落槌：

1. **抽水率（Margin）风控指纹审计**：
   - 五大联赛主流商业机构常规抽水在 `4.0% ~ 6.5%`（平博尖锐账本在 `2.0% ~ 3.0%`，中国体彩 `1129` 高达 `11.5% ~ 12.5%`）；
   - 若商业机构单场抽水异常拉升至 `8.0%+`，说明做市商对该场基本面信息透明度存疑，主动提高全盘防守安全垫；
   - **体彩 vs 平博返还率断层校验**：体彩（88% 返还率）表面赔率低于平博（97.5% 返还率）属于数学常态，必须先经 `devig_oo_epc` 剥离抽水断层，比较两者的**去水隐含概率差**，严禁拿未去水的表面赔率差直接判定设防。
2. **抽水压缩 vs 真实概率位移辨析**：
   - 若某机构初盘至终盘三项赔率表面微调，但去水后三项隐含概率变化全部 $|\Delta P_{\text{devig}}| < 1.0\%$，定性为做市商在开球前常规压缩返还率（Margin Compression），严禁过度解读为单边诱盘或阻盘。
3. **去水胜率第一主权（Probability Dominance）与平局去水补偿**：
   - 凡平博（`177`）终盘 OO-EPC 去水真实胜率依然位居三项第一（$\ge 38\% \sim 40\%$），且亚盘仍维持让球或平手门槛，说明优势方依然掌握基本面与资金主权，严禁因临盘小幅退水或剪刀差将其机械排除出候选篮子；
   - 依据 Goto et al. (2026, Figure 1)，Pinnacle（`177`）上的 OO-EPC 平局概率无显著低估，而高抽水欧陆哨兵（如 Interwetten `19`、Bwin `255`）上的 OO-EPC 平局概率会因统一 FLB 扣减被低估约 $0.5\% \sim 1.5\%$，故审计平局设防时必须以平博 OO-EPC 平局概率为主锚。
4. **落槌与次选防线**：
   - **破除散户半数错觉**：当主胜表面赔率为 `2.10` 时，散户常直觉认为主队胜率过半；而 OO-EPC 去水后真实胜率仅为 `46.06%`，平负合计（不败率）高达 `53.94%`。推演必须以去水真实胜率检验亚盘让球门槛是否深开或浅开。
   - **跨市场几何对齐**：将平博与主流欧指的 OO-EPC 去水胜率对照 [03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md) 中的 7 级公允折算标尺，识别欧指低水引流与亚盘净胜球底线的张力。
   - **双选篮子覆盖**：当受让方去水胜率显著高于平局去水概率（如受让方去水胜率 $31.4\% >$ 平局 $28.6\%$）且获得主流机构暴砸设防时，首选必须直指受让方独赢，平局退居次选对冲。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **禁止心算伪造**：任何未经过 `devig_oo_epc` 实际调用而手写的百分比，一律视为违规无效。
2. **非负约束边界（Algorithm 5 Step 6）**：当跨机构拼凑最高赔率导致账面总概率 $s \le t$，或极端悬殊赛事中超长赔率满足 $z \ge x_i^{-1}/\sigma_i$ 时，OO-EPC 会触发非负边界回退至比例去水法（Goto et al., 2026, p. 6）。
3. **高抽水商业盘的平局低估修正边界**：在 Interwetten、Bwin 等高抽水机构（$s > 1.06$）上，单参数 FLB 去水会过度压缩平局（Goto et al., 2026, pp. 9–11），严禁仅凭商业机构单参数去水后的平局微降就否定平局设防，必须结合 [05-draw-compression-lock](../playbooks/05-draw-compression-lock.md) 与平博去水值交叉验证。
4. **非终局裁决器**：OO-EPC 去水概率反映的是欧指单市场的隐含共识基准，当出现 [03-price-over-handicap](../playbooks/03-price-over-handicap.md)（欧亚背离高位出货）或 [01-head-fake](../playbooks/01-head-fake.md)（脉冲假摔）时，最终落槌必须服从三盘联动与让球防守底线。
5. **关联概念与战法路由**：[02-odds-timeseries-dynamics](02-odds-timeseries-dynamics.md)、[05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)、[06-bookmaker-industrial-organization-and-bettor-biases](06-bookmaker-industrial-organization-and-bettor-biases.md)、[07-multi-bookmaker-consensus-and-mispricing-arbitrage](07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)、[09-crushing-vig-suppression](../playbooks/09-crushing-vig-suppression.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^goto_2026_oo_epc]: Goto, Takeishi & Yairi (2026), *Forecast Sports Outcomes under Efficient Market Hypothesis: Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models*, arXiv:2604.17194v1, pp. 1–13, Algorithms 1–6, Propositions 1–4 & 7, Properties 5–6, Tables 1–7, Figures 1–2: "We propose a novel odds-only method that reduces all inverse odds by the same amount of standard errors to convert betting odds to probabilities, so bookmakers have the same level of confidence for each outcome that the odds cannot provide a long-term profit for bettors... Proposition 3. The same profit for the bookmaker regardless of the outcome implies a linear relationship between the amount of independent bets placed... All the odds-only methods that attempt to adjust for the favourite-longshot bias, which are numerical Shin, analytical Shin, power, and our proposed method, tend to underestimate the number of draws."
[^dimitriadis_2021_corp]: Dimitriadis, Gneiting & Jordan (2021), *Stable reliability diagrams for probabilistic classifiers*, PNAS 118(8), e2016191118, pp. 1–6: "Consistent, optimally binned, and reproducible (CORP) reliability diagrams via the pool-adjacent-violators (PAV) algorithm yield an exact decomposition of any proper scoring rule into miscalibration (MCB), discrimination (DSC), and uncertainty (UNC): $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$."
[^levitt_2004_bookmaker]: Levitt (2004), *Why Are Gambling Markets Organised So Differently from Financial Markets?*, NBER Working Paper w9422, pp. 2–20, Table I–VI: "Bookmakers do not simply attempt to balance the book; instead, they are more skilled at predicting outcomes than bettors and systematically exploit bettor biases by choosing prices that deviate from the market clearing price to maximize expected profit."
[^kaunitz_2017_mispricing]: Kaunitz, Zhong & Kreiner (2017), *Beating the bookies with their own numbers — and how the online sports betting market is rigged*, arXiv:1710.02824v2, pp. 1–17, Table 1: "By aggregating the consensus implied probability across 32 bookmakers over 479,440 football matches, outlier odds that deviate significantly from the market consensus yield positive expected returns out-of-sample."
[^egidi_2018_bayesian_odds]: Egidi, Pauli & Torelli (2018), *Combining historical data and bookmakers' odds in modelling football scores*, arXiv:1802.08848, pp. 3–9, Table 1–3: "Incorporating de-vigged bookmaker implied log-odds ratios as informative priors on team attack and defense parameters in a hierarchical Bayesian double Poisson model significantly improves out-of-sample predictive accuracy."
[^mandadapu_2024_ml_odds]: Mandadapu (2024), *The Evolution of Football Betting: A Machine Learning Approach to Match Outcome Forecasting and Bookmaker Odds Estimation*, arXiv:2403.16282, pp. 1–10, Table I–X: "Bookmaker inverse-odds implied probabilities $\pi_i = 1/O_i$ and overround $M = \sum (1/O_i) - 1$ synthesize high-dimensional pre-match features; standalone machine learning models without bookmaker odds anchors fail to outperform the market baseline."
