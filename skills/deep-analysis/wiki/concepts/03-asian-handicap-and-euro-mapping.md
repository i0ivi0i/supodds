---
type: Concept
title: 欧亚双盘理论折算标尺与去泡沫/弃守双态辨析
description: Constantinou (2022) 7级欧亚公允折算锚、四分之一球分仓代数与15张实证矩阵，以及 Hegarty & Whelan (2023) 走盘欠识别定理与去泡沫/弃守双态辨析。
tags:
  - asian-handicap
  - 1x2-mapping
  - de-bubbling
  - liquidation
  - split-stake-algebra
  - under-identification
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-15T03:00:00Z"
verified:
  - by: human:i0ivi0i
    at: "2026-11-15T03:00:00Z"
    method: actuarial-audit
  - by: process:blind-test
    at: "2026-11-15T03:00:00Z"
sources:
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2103.11231
    title: "Constantinou (2022) — Investigating the Efficiency of the Asian Handicap Football\
  \ Betting Market with Ratings and Bayesian Networks (Journal of Sports Analytics\
  \ 8(3), pp. 171–193 / arXiv:2103.11231, pp. 1–30, Table 1–15, Table A1–A2)"
    author: "Anthony C. Constantinou"
    year: 2022
    usage_count: 274
  - id: hegarty_whelan_2023
    resource: https://mpra.ub.uni-muenchen.de/116925/
    title: "Hegarty & Whelan (2023) — Forecasting Soccer Matches With Betting Odds: A Tale of\
  \ Two Markets (MPRA Paper No. 116925, pp. 1–31, Table 1–7, Figure 1–7)"
    author: "Tadgh Hegarty & Karl Whelan"
    year: 2023
    usage_count: 274
  - id: kaunitz_2017_mispricing
    resource: https://arxiv.org/abs/1710.02824
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers (arXiv:1710.02824v2,\
  \ pp. 1–17, Table 1–4)"
    author: "Lisandro Kaunitz, Shenjun Zhong & Javier Kreiner"
    year: 2017
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-10T06:00:00Z"
not:
  - term: 将处于亚盘档位公允折算区间内的欧指升水一刀切判为做市商弃守
    why: 初盘受散户情绪过度低开后向亚盘公允中枢回升属于去泡沫回归（De-bubbling），并非基本面坍塌弃守。
    instead: "核对亚盘主盘是否稳守原档中低水且欧指未击穿该档位理论上限（参见 [10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)）。"
  - term: 混淆亚盘整球走水盘（full_refund）、四分半退盘（half_refund）与半球生死盘（no_refund）的赔付边界
    why: 不同退本结构在平局或净胜1球时的庄散资金清算截然不同（Hegarty & Whelan 2023, pp. 17–19），不能混用同一水位标尺。
    instead: "在契约卡 regime.ah_tier_and_refund 中显式标定退本结构并匹配 [04-handicap-tier-taxonomy](04-handicap-tier-taxonomy.md)\
  \ 与 [05-draw-compression-lock](../playbooks/05-draw-compression-lock.md)。"
  - term: 直接对含走水退本的整球或四分盘套用二元倒数和公式计算真实胜率
    why: 整球盘与四分盘存在走水退本概率 P_S1，3 个线性方程含 4 个未知数（P_S2, P_S1, P_W, mu），纯双边赔率代数上欠识别（Hegarty & Whelan 2023, Equations 15–17, p. 18）。
    instead: "结合欧指 1X2 去水概率基准（参见 [01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)）与历史盘型走水锚定公式反解跨市场残差。"
---

# 欧亚双盘理论折算标尺与去泡沫/弃守双态辨析

> **唯一真家（SSOT）**：本概念卡是全系统**推演第 1 步（亚盘赔率分析）、第 2 步（欧指赔率分析）、第 7 步（欧亚跨市场自洽裁决与 `W7` 折合让球核验）及第 9 步（双盘跨市场一致性对齐）**的唯一权威学术宿主，完整内化 Constantinou (2022, `arXiv:2103.11231`, pp. 1–30) 与 Hegarty & Whelan (2023, `MPRA 116925`, pp. 1–31) 的全部数学方程、实证数据表与图表视觉规律。

---

## 一、核心理念与做市商精算机理

### 1.1 软性零售庄（Soft Bookmakers）与尖锐做市商（Sharp Bookmakers）的二元微观结构

胜平负（1X2）与亚洲让球盘（Asian Handicap, AH）面对截然不同的客群结构与风险敞口：
- **胜平负市场（1X2）**：散户大众情绪的主战场，受豪门光环、主场信仰与厌恶平局偏见（Draw Aversion）严重扭曲；
- **亚洲让球盘（AH）**：通过让球门槛剥离或折算平局、直面净胜球兑付的职业风控池，定价效率显著高于 1X2（Constantinou 2022, Table 1–15, pp. 4–22）[^constantinou_2022_ah_1x2]。四分之一球盘（`0.25/0.75`）将注额等分为 $0.5$ 整数盘与 $0.5$ 半球盘，跨市场概率残差 $\Delta_{\text{AH-1X2}} = \pi_{\text{主}}^{\text{AH}} - \pi_{\text{主}}^{\text{1X2}}$ 与跨机构离群错价直接揭示欧指诱买与亚盘真实防线的背离（Hegarty & Whelan 2023, Table 1–7, pp. 8–29；Kaunitz et al. 2017, Table 1–4, pp. 7–12）[^hegarty_whelan_2023][^kaunitz_2017_mispricing]。

Hegarty & Whelan (2023, Section 2.1, pp. 5–6) 与 Constantinou (2022, Section 1–2, pp. 1–5) 从产业组织学角度揭示了这两类市场的底层分流机制[^hegarty_whelan_2023][^constantinou_2022_ah_1x2]：
1. **传统胜平负三元离散市场（1X2 / Home-Draw-Away Market）**：
   - 由欧洲传统零售博彩机构（Soft Bookmakers）主导，商业模式建立在**高名义抽水率（Overround 约 $6.46\%$，实际组合亏损率达 $7.83\%$）**、大规模零售广告营销与对持续盈利精明玩家（Informed Bettors）的**限额封号机制（Stake Restrictions & Account Banning）**之上；
   - 散户大众在该市场表现出强烈的**热门-冷门偏差（Favourite-Longshot Bias, FLB）**。做市商无需在三端维持等期望收益，而是顺应散户对高赔冷门的风险偏好（Risk Preference），在客胜与弱队独赢端征收高达 $8.60\% \sim 17.0\%$ 的隐性亏损税。
2. **亚洲让球二元连续市场（Asian Handicap, AH Market）**：
   - 起源于亚洲并由平博（Pinnacle `177/47`）、沙巴（IBC/SBO）、皇冠（Crown `545/3`）等高流动性在线机构主导，全球超过 $70\%$ 的足球博彩成交量汇聚于亚洲盘口池（Kerr 2018；Constantinou 2022, p. 2）；
   - 奉行**低抽水、高成交量、欢迎赢家（Low-Margin, High-Volume, "Winners Welcome"）**准则（平均理论抽水仅 $3.61\%$，平博等尖锐账本低至 $2.0\% \sim 2.5\%$），接纳全球职业博彩辛迪加（Syndicates）的大额对冲注单，并利用聪明钱的订单流实时校准盘位与贴水，甚至将盘赔概率反向出售给软性零售庄作为定价锚；
   - 通过引入以 $0.25$ 球为步长的虚拟净胜球让步（Handicap $h \in \{0, \pm 0.25, \pm 0.5, \pm 0.75, \pm 1.0, \dots\}$），将三元离散赛果压缩为围绕 $50\%\text{-}50\%$ 均衡赔付分布的二元对赌，彻底消除了 1X2 市场中的热门-冷门偏差（Hegarty & Whelan 2023, Section 4.3–4.5, pp. 22–28）。

因此，当欧指与亚盘发生跨市场背离且无法用客观基本面解释时，**亚盘的净胜球防守底线优先于欧指的表面赔率变化**（参见 [03-price-over-handicap](../playbooks/03-price-over-handicap.md) 与 [01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)）。

---

## 二、数学模型、定理与核心公式推导

### 2.1 有效市场假说下的 1X2 定价偏误与 FLB 扭曲定理（Hegarty & Whelan 2023, Equations 1–8）

设一场比赛有 $N$ 个互斥完备赛果（1X2 市场中 $N=3$），真实发生概率为 $P_i$（满足 $\sum_{i=1}^N P_i = 1$），欧洲十进制含本赔率为 $O_i$。在**有效市场且各端等期望回报率**假设下，每投注 $1$ 单位本金的期望含本回报率为常数 $\mu < 1$（Hegarty & Whelan 2023, Section 3.1, p. 10）[^hegarty_whelan_2023]：

$$P_i O_i = \mu, \qquad i = 1, \dots, N \tag{1}$$

结合概率归一条件 $\sum_{i=1}^N P_i = 1$，构成 $N+1$ 个线性方程求解 $N+1$ 个未知数 $(P_1, \dots, P_N, \mu)$，解得期望返还率 $\mu$ 与名义抽水率（Overround $= \sum_{i=1}^N O_i^{-1} - 1$）：

$$\mu = \frac{1}{\sum_{i=1}^N \frac{1}{O_i}}, \qquad \hat{P}_i = \frac{\mu}{O_i} = \frac{1 / O_i}{\sum_{j=1}^N (1 / O_j)} \tag{2}$$

然而，当市场存在**热门-冷门偏差（FLB）**时，不同赛果 $i$ 的真实期望返还率 $\mu_i$ 并非全市场常数，而是真实概率 $P_i$ 的严格递增函数（即冷门端 $\mu_{\text{longshot}} \ll \mu_{\text{favourite}}$）。此时真实定价方程为（Hegarty & Whelan 2023, Section 3.3, p. 13）[^hegarty_whelan_2023]：

$$O_i = \frac{\mu_i}{P_i}, \qquad i = 1, \dots, N \tag{4}$$

若分析员仍机械使用传统倒数和公式（2）估算表观返还率 $\hat{\mu}$ 与表观归一化概率 $\hat{P}_i$，则有：

$$\hat{\mu} = \frac{1}{\sum_{i=1}^N \frac{P_i}{\mu_i}} \tag{5}$$

$$\hat{P}_i = \frac{\hat{\mu}}{O_i} = \frac{\hat{\mu}}{\mu_i / P_i} = \left(\frac{\hat{\mu}}{\mu_i}\right) P_i = \left(\frac{1}{\mu_i \sum_{j=1}^N \frac{P_j}{\mu_j}}\right) P_i \tag{6}$$

将分母展开为自项与交叉项之和：

$$\mu_i \sum_{j=1}^N \frac{P_j}{\mu_j} = P_i + \sum_{j=1, j \neq i}^N P_j \left(\frac{\mu_i}{\mu_j}\right) \tag{7}$$

**定理 1（FLB 对线性归一概率与表观亏损率的双向扭曲）**[^hegarty_whelan_2023]：
1. **冷门高估与热门低估**：当 $i$ 为最低概率冷门项时，$\mu_i < \mu_j\ (\forall j \neq i)$，故所有比率 $\mu_i / \mu_j < 1$，导致式（7）加权和严格小于 $1$，从而 $\hat{P}_i > P_i$（线性比例去水系统性高估冷门概率）；反之，当 $i$ 为最高概率热门项时，$\mu_i / \mu_j > 1$，式（7）严格大于 $1$，从而 $\hat{P}_i < P_i$（线性比例去水系统性低估热门真实胜率）。这从数学上严格证明了为何必须使用 [01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md) 的 Goto (2026) OO-EPC 凸优化去水而非简单比例归一。
2. **表观抽水低估真实亏损**：由一阶泰勒近似，表观返还率满足

$$\hat{\mu} \approx \sum_{i=1}^N P_i \mu_i \tag{8}$$

由于高概率热门项拥有更高的返还率 $\mu_i$，概率加权平均 $\sum_{i=1}^N P_i \mu_i$ 严格大于等额投注所有端点的算术平均返还率 $\frac{1}{N}\sum_{i=1}^N \mu_i$。因此在 1X2 市场中，表观期望亏损率 $1 - \hat{\mu} = 6.46\%$ 严重低估了等权组合的实际事后亏损率 $7.83\%$（pp. 14–15）。

---

### 2.2 亚盘三类盘口精算代数与“3 方程 4 未知数”走盘欠识别证明（Hegarty & Whelan 2023, Equations 9–32）

设让球优势方（Strong team，$S$）与受让弱势方（Weak team，$W$）的亚盘十进制含本赔率分别为 $O_S$ 与 $O_W$（对应盘中贴水 $w_S = O_S - 1$，$w_W = O_W - 1$）。记净胜球差为 $D = G_S - G_W$。根据让球盘口 $h$ 的尾数结构（`.5`、整数 `.0`、`.25`、`.75`），亚盘的结算代数与概率反演分为以下四类（Hegarty & Whelan 2023, Section 4.1, pp. 17–19；Constantinou 2022, Section 2, pp. 3–5）[^hegarty_whelan_2023][^constantinou_2022_ah_1x2]：

#### 1. 半球生死盘（Handicap Ends in `.5`，如 $-0.5, -1.5, -2.5$，`no_refund`）
不存在平局或走水退本（Refund $= 0$），仅有强队赢盘（概率 $P_S$）与弱队赢盘（概率 $P_W$）两个完备状态。3 个未知数 $(P_S, P_W, \mu)$ 由 3 个线性方程 $P_S O_S = \mu$、$P_W O_W = \mu$、$P_S + P_W = 1$ **唯一闭式求解**（Equations 9–11, p. 17）：

$$P_S = \frac{1 / O_S}{1 / O_S + 1 / O_W} = \frac{O_W}{O_S + O_W} \tag{9}$$

$$P_W = \frac{1 / O_W}{1 / O_S + 1 / O_W} = \frac{O_S}{O_S + O_W} \tag{10}$$

$$\mu = \frac{1}{1 / O_S + 1 / O_W} = \frac{O_S O_W}{O_S + O_W} \tag{11}$$

#### 2. 整球走水盘（Integer Handicap，如 $0.0, -1.0, -2.0$，`full_refund`）与走盘欠识别定理
以强队让 $1$ 球（AH $= -1.0$）为例，比赛存在**三个互斥状态**（Equations 12–14, p. 17）：

$$\begin{aligned}
P_{S2} &= \Pr(\text{强队净胜 } \ge 2 \text{ 球，上盘全赢}) \tag{12}\\
P_{S1} &= \Pr(\text{强队恰好净胜 } 1 \text{ 球，双方全额退本走水 Push}) \tag{13}\\
P_W &= \Pr(\text{打平或弱队赢球，下盘全赢}) \tag{14}
\end{aligned}$$

在有效市场等期望含本回报率 $\mu$ 下，强队注单与弱队注单的期望回报方程及全概率归一条件构成如下方程组（Equations 15–17, p. 18）[^hegarty_whelan_2023]：

$$\begin{cases}
P_{S2} O_S + P_{S1} \cdot 1 = \mu & \text{(15) 强队注单期望含本回报（走水退回 } 1 \text{ 单位本金）} \\
P_W O_W + P_{S1} \cdot 1 = \mu & \text{(16) 弱队注单期望含本回报（走水退回 } 1 \text{ 单位本金）} \\
P_W + P_{S1} + P_{S2} = 1 & \text{(17) 三状态全概率归一条件}
\end{cases}$$

**定理 2（Hegarty & Whelan 2023 走盘概率代数欠识别定理，p. 18）**[^hegarty_whelan_2023]：
方程组（15）–（17）是由 **3 个独立线性方程构成的含 4 个未知数 $(P_{S2}, P_{S1}, P_W, \mu)$ 的欠定线性系统（Under-identified System）**，自由度为 $4 - 3 = 1$，因此**仅凭亚盘双边报价 $(O_S, O_W)$ 在数学上不存在唯一解**。
- 若强行假设全市场所有比赛的期望返还率 $\mu$ 为固定常数来闭合方程，由于单场实际抽水随比赛显著波动，反解出的概率经常出现 $P < 0$ 或 $P > 1$ 的荒谬越界解（p. 18）；
- 正确的闭合方法是先锚定走水退本概率 $P_{S1}$（Hegarty & Whelan 证明赔率对走水率无预测力，采用各盘型历史稳态均值 $\bar{P}_{S1}$；本系统推演时还可结合 1X2 去水胜率 $P_{\text{主}}^{\text{1X2}} = P_{S2} + P_{S1}$ 联合锁死）。给定 $P_{S1}$ 后，其余三个未知量的唯一闭式解为（Equations 18–20, p. 18）：

$$P_{S2} = \frac{(1 - P_{S1}) O_W}{O_S + O_W} \tag{18}$$

$$P_W = \frac{(1 - P_{S1}) O_S}{O_S + O_W} \tag{19}$$

$$\mu = P_{S1} + \frac{(1 - P_{S1}) O_S O_W}{O_S + O_W} \tag{20}$$

注意当 $P_{S1} \to 0$ 时，式（18）–（20）连续退化为半球生死盘公式（9）–（11）。

#### 3. 四分之一球分裂盘：上盘输半型（Handicap Ends in `.25`，如 $-0.25, -1.25$，`half_refund`）
根据 Constantinou (2022, Section 2.iii, p. 5) 与 Hegarty & Whelan (2023, Section 2.2 & 4.1, pp. 6, 18–19) 的**四分盘本金等分法则（Quarter-Goal Split-Stake Algebra）**[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]：投注 $1$ 单位本金于四分盘 $h = -1.25$（或 $-0.25$），等价于将本金严格拆分为两笔各 $0.5$ 单位的独立注单，分别押注于相邻的**整球盘 $h_1 = -1.0$（或 $0.0$）**与**半球盘 $h_2 = -1.5$（或 $-0.5$）**。
当强队恰好净胜 $1$ 球（$-0.25$ 盘则为打平，发生概率记为 $P_{S1}$）时：
- **押注强队（上盘）**：在 $-1.0$ 上的 $0.5$ 本金全额退回（$+0.5$），在 $-1.5$ 上的 $0.5$ 本金全输（$0$），合计含本回报为 $1/2$（净亏损 $-0.5$，即**输半 Half-Loss**）；
- **押注弱队（下盘）**：在 $+1.0$ 上的 $0.5$ 本金全额退回（$+0.5$），在 $+1.5$ 上的 $0.5$ 本金按赔率 $O_W$ 全赢（$+0.5 O_W$），合计含本回报为 $\frac{1 + O_W}{2}$（净盈利 $+\frac{O_W - 1}{2}$，即**赢半 Half-Win**）。

因此，`.25` 结尾盘口的三方程四未知数均衡系统为（Equations 21–23, p. 18）[^hegarty_whelan_2023]：

$$\begin{cases}
P_{S2} O_S + P_{S1} \left(\frac{1}{2}\right) = \mu & \text{(21) 强队注单期望含本回报（含输半退回 } 0.5\text{）} \\
P_W O_W + P_{S1} \left(\frac{1 + O_W}{2}\right) = \mu & \text{(22) 弱队注单期望含本回报（含赢半兑付 } \frac{1+O_W}{2}\text{）} \\
P_W + P_{S1} + P_{S2} = 1 & \text{(23) 三状态全概率归一条件}
\end{cases}$$

给定半退/半赢状态概率 $P_{S1}$ 后，闭式解为（Equations 24–26, p. 19）[^hegarty_whelan_2023]：

$$P_{S2} = \frac{(1 - P_{S1}) O_W}{O_S + O_W} + \frac{P_{S1}}{2}\left(\frac{O_W}{O_S + O_W}\right) \tag{24}$$

$$P_W = \frac{(1 - P_{S1}) O_S}{O_S + O_W} - \frac{P_{S1}}{2}\left(\frac{O_W}{O_S + O_W}\right) \tag{25}$$

$$\mu = \frac{P_{S1}}{2} + \frac{(1 - P_{S1}) O_S O_W}{O_S + O_W} \tag{26}$$

> **注（源文公式校勘说明，p. 19）**：式（24）–（26）完整保留 Hegarty & Whelan (2023) 第 19 页印刷原式；代数上将式（24）代入式（21）可得精确项 $\mu = \frac{P_{S1}}{2}\left(1 + \frac{O_S O_W}{O_S + O_W}\right) + \frac{(1 - P_{S1})O_S O_W}{O_S + O_W}$。其核心精算物理意义在于：在 `.25` 盘中，弱队在两个状态（不败 $P_W$ 与一球小负/平局 $P_{S1}$）下均能获利，而强队仅在 $P_{S2}$ 单一状态下获利；为维持双边期望回报相等，**强队获得全额赔付的真实概率 $P_{S2}$ 必须显著高于弱队获得全额赔付的概率 $P_W$**（实证均值为 $42.31\%$ vs $28.43\%$，见表 6）。

#### 4. 四分之一球分裂盘：上盘赢半型（Handicap Ends in `.75`，如 $-0.75, -1.75$，`half_refund`）
以强队让半/一（AH $= -0.75$，本金等分于 $-0.5$ 与 $-1.0$）为例，当强队恰好净胜 $1$ 球（概率 $P_{S1}$）时：
- **押注强队（上盘）**：在 $-0.5$ 上的 $0.5$ 本金全赢（$+0.5 O_S$），在 $-1.0$ 上的 $0.5$ 本金退回（$+0.5$），合计含本回报为 $\frac{1 + O_S}{2}$（净盈利 $+\frac{O_S - 1}{2}$，即**赢半 Half-Win**）；
- **押注弱队（下盘）**：在 $+0.5$ 上的 $0.5$ 本金全输（$0$），在 $+1.0$ 上的 $0.5$ 本金退回（$+0.5$），合计含本回报为 $1/2$（净亏损 $-0.5$，即**输半 Half-Loss**）。

其均衡方程组为（Equations 27–29, p. 19）[^hegarty_whelan_2023]：

$$\begin{cases}
P_{S2} O_S + P_{S1} \left(\frac{1 + O_S}{2}\right) = \mu & \text{(27) 强队注单期望含本回报（含赢半兑付 } \frac{1+O_S}{2}\text{）} \\
P_W O_W + P_{S1} \left(\frac{1}{2}\right) = \mu & \text{(28) 弱队注单期望含本回报（含输半退回 } 0.5\text{）} \\
P_W + P_{S1} + P_{S2} = 1 & \text{(29) 三状态全概率归一条件}
\end{cases}$$

给定 $P_{S1}$ 后的闭式解与 `.25` 盘严格镜像对称（Equations 30–32, p. 19，原文第 32 式仅印编号）：

$$P_{S2} = \frac{(1 - P_{S1}) O_W}{O_S + O_W} - \frac{P_{S1}}{2}\left(\frac{O_S}{O_S + O_W}\right) \tag{30}$$

$$P_W = \frac{(1 - P_{S1}) O_S}{O_S + O_W} + \frac{P_{S1}}{2}\left(\frac{O_S}{O_S + O_W}\right) \tag{31}$$

此时强队在两个状态（净胜 $\ge 2$ 球全赢、净胜 $1$ 球赢半）下获利，弱队仅在不败状态下全赢，因此强队全赢（净胜 $\ge 2$ 球）的概率 $P_{S2}$（均值 $30.42\%$）显著低于弱队全赢（下盘不败）的概率 $P_W$（均值 $43.96\%$）。

---

### 2.3 加权最小二乘（WLS）异方差检验与走盘不可预测性方程（Hegarty & Whelan 2023, Equations 3, 33, 34）

由于博彩注单赔付 $\Pi$ 服从二项/多项分布，在有效市场下赔率为 $O$、真实胜率为 $p$ 的注单赔付方差为 $\text{Var}(\Pi) = O^2 p(1-p)$，存在严重异方差（Pope & Peel 1989）。Hegarty & Whelan (2023, pp. 11, 20, 22) 采用以 $O_{ijk}^2 P_{ijk}(1 - P_{ijk})$ 为权重的**加权最小二乘回归（WLS）**并在比赛层级聚类标准误（Clustered at Match Level）[^hegarty_whelan_2023]：

1. **1X2 分位数赔付偏差回归（Equation 3, p. 11）**：
   $$\Pi_{ijk} = \sum_{j=1}^{22} \alpha_j L_j + \sum_{k=1}^{11} \beta_k S_k + \sum_{n=1}^{10} \gamma_n D_n + v_{ijk} \tag{3}$$
   其中 $L_j$ 为 22 个联赛虚拟变量，$S_k$ 为 11 个赛季虚拟变量，$D_n$ 为隐含胜率十等分位虚拟变量。
2. **亚盘走盘/半退事件可预测性回归（Equation 33, p. 20）**：
   $$R_{ijkq} = \sum_{j=1}^{22} \alpha_j L_j + \sum_{k=1}^{11} \beta_k S_k + \sum_{n=1}^{11} \beta_n S_n + \sum_{q=1}^3 \delta_q H_q + \eta_1 O_{iH} + \eta_2 O_{iA} + u_{ijkq} \tag{33}$$
   其中 $R_{ijkq} \in \{0, 1\}$ 为是否发生走水/半退的指示变量，$H_q$ 为三类可走水盘型（整数盘、`.25` 盘、`.75` 盘）虚拟变量，$O_{iH}, O_{iA}$ 为主客亚盘赔率。实证得 $\hat{\eta}_1 = 0.0316\ (0.0539)$、$\hat{\eta}_2 = 0.0235\ (0.0546)$ 均完全不显著（$R^2 = 0.003$），证明**赔率高低不包含特定比赛是否走水的边际信息，走水率仅由盘口尾数类型决定**。
3. **亚盘分位数赔付无偏回归（Equation 34, p. 22）**：
   $$\Pi_{ijkq} = \sum_{k=1}^{22} \alpha_j L_j + \sum_{k=1}^{11} \beta_k S_k + \sum_{q=1}^4 \delta_q H_q + \sum_{n=1}^{10} \gamma_n D_n + v_{ijkq} \tag{34}$$

---

### 2.4 修正 $\pi$-Rating 动态评级与 Beta-Binomial 混合贝叶斯网络（Constantinou 2022, Section 3）

Constantinou (2022, Section 3.1–3.2, pp. 5–10) 构建了专门针对亚盘净胜球差优化的混合模型[^constantinou_2022_ah_1x2]：
1. **针对净胜球优化的修正 $\pi$-Rating 迭代方程（p. 6）**：
   每支球队维护主场评级 $R_{\cdot H}^t$ 与客场评级 $R_{\cdot A}^t$。当主队 $X$ 迎战客队 $Y$ 时，设实际净胜球差为 $\Delta_{oH} = G_{oH} - G_{oA}$（$\Delta_{oA} = G_{oA} - G_{oH}$），先验评级预测净胜球差为 $\Delta_{pH} = G_{pH} - G_{pA} = R_{XH}^{t-1} - R_{YA}^{t-1}$，预测误差为 $e_H = \Delta_{oH} - \Delta_{pH}$，$e_A = \Delta_{oA} - \Delta_{pA}$。
   - **第一项修改（移除边际递减对数压缩函数）**：原版 $\pi$-rating（Constantinou & Fenton 2013）使用 $\Psi(e) = 3 \times \log_{10}(1 + e)$ 弱化大比分净胜球的权重；但在亚盘市场中，结算完全取决于净胜球差 $GD$，故直接移除 $\Psi(e)$，使用线性净胜球误差 $e_H, e_A$；
   - **第二项修改（新升班马加速收敛乘子 $k$）**：当对阵双方历史已赛场次不足一个完整顶级联赛赛季（$< 38$ 场）时，引入加速乘子 $k = 3$（否则 $k = 1$）。完整状态更新方程组为：

$$\begin{aligned}
R_{XH}^t &= R_{XH}^{t-1} + e_H \lambda k, &\qquad R_{XA}^t &= R_{XA}^{t-1} + \gamma \left(R_{XH}^t - R_{XH}^{t-1}\right) \\
R_{YA}^t &= R_{YA}^{t-1} + e_A \lambda k, &\qquad R_{YH}^t &= R_{YH}^{t-1} + \gamma \left(R_{YA}^t - R_{YA}^{t-1}\right)
\end{aligned} \tag{35}$$

在 9,073 场双方已满 38 场的联赛样本上，全局最优超参数为 **$\lambda = 0.018, \gamma = 0.7, k = 3$**，平均净胜球绝对误差降至 $e = 1.2283$（均方误差 $e^2 = 1.509$，显著优于原版模型的 $e^2 = 2.625$，p. 12）。

2. **Beta-Binomial 混合贝叶斯网络（Hybrid BN）条件概率方程（pp. 8–10）**：
   网络以先验评级差 $RD = R_{XH}^{t-1} - R_{YA}^{t-1}$ 为唯一可观测输入节点，离散化为 23 个评级差层级 $RDL \in \{1, \dots, 23\}$（步长 $0.165$），并沿时间因果链 **控球率 $P \to$ 射门数 $S \to$ 射正数 $ST \to$ 进球数 $G \to (1\text{X}2, GD, AH)$** 逐层传递：
   - **节点 i（评级差高斯混合密度）**：
     $$f(RD \mid \mu, \sigma^2, RDL) = \left[\frac{1}{\sqrt{2\pi\sigma^2}} e^{-\frac{(RD - \mu)^2}{2\sigma^2}} \,\middle|\, RDL\right], \qquad -\infty < RD < \infty \tag{36}$$
   - **节点 ii（主队控球率 Beta 分布，客队为 $1-P$）**：
     $$f(P \mid a, \beta, RDL) = \left(\frac{P^{a-1}(1-P)^{\beta-1}}{\text{Beta}(a, \beta)} \,\middle|\, RDL\right), \qquad P \in [0, 1] \tag{37}$$
     其中 $a$ 为主队控球分钟数，$\beta$ 为客队控球分钟数。
   - **节点 iii–viii（射门、射正与进球的层级 Beta-Binomial 过程）**：
     主队每控球分钟射门率 $p(SM) \sim \text{Beta}(a, \beta) \mid RDL$，总射门数 $S \sim \text{Binomial}(n = P \times 90, p = p(SM))$（客队 $n = (1-P)\times 90$）：
     $$f(k, n, p) = \Pr(k \mid n, p) = \Pr(S = k) = \frac{n!}{k!(n-k)!} p^k (1-p)^{n-k} \tag{38}$$
     同理，射正率 $p(ST) \sim \text{Beta}(a_{\text{on}}, \beta_{\text{off}}) \mid RDL$，射正数 $ST \sim \text{Binomial}(S, p(ST))$；射正转化率 $p(G) \sim \text{Beta}(a_{\text{goal}}, \beta_{\text{saved}}) \mid RDL$，进球数 $G \sim \text{Binomial}(ST, p(G))$。
   - **节点 ix–xi（赛果映射节点）**：
     $$1\text{X}2 = \begin{cases} \text{“Home win”}, & G_{oH} > G_{oA} \\ \text{“Away win”}, & G_{oH} < G_{oA} \\ \text{“Draw”}, & G_{oH} = G_{oA} \end{cases}, \qquad GD = G_{oH} - G_{oA} \tag{39}$$
     节点 $AH$ 根据 $GD$ 与当场盘口 $h$ 输出强弱两队赢盘概率。
   - **价值投注阈值判据（Betting Decision Threshold $\theta$，p. 18）**：
     设模型预测某赛果无偏概率为 $p_{\text{model}}$，庄家开出赔率 $O_{\text{market}}$ 对应的未归一化隐含概率为 $p_{\text{payoff}} = 1 / O_{\text{market}}$，定义赔付溢价差（Payoff Discrepancy）：
     $$\theta = p_{\text{model}} - \frac{1}{O_{\text{market}}} \tag{40}$$
     当 $\theta \ge \theta_{\text{threshold}}$ 时执行单位平注（£1）。

---

### 2.5 本系统实操标尺：Constantinou (2022) 欧亚 7 级理论折算刚性锚与水位五档分级

#### 1. Constantinou (2022) 欧亚 7 级理论折算刚性锚与四分盘精确公允贴水公式

> **【平半 `-0.25` 精确公允贴水恒等式（防将 $40\%\sim 42\%$ 胜率下的公允高水误判为欧亚背离）】**：
> 在 `-0.25` 平半盘（`0.5 @ 0.0` + `0.5 @ -0.5`）下，给定平博（`177`）OO-EPC 去水三端概率 $(\pi_H^*, \pi_D^*, \pi_A^*)$，让球方理论零抽水公允贴水严格由 Constantinou (2022) 四分盘分仓均衡式决定：
> $$w_{\text{fair}}(-0.25) = \frac{1 - \pi_H^* - 0.5\pi_D^*}{\pi_H^*} = \frac{\pi_A^* + 0.5\pi_D^*}{\pi_H^*}$$
> **精算铁律**：当让球方去水胜率 $\pi_H^* \in [40.0\%, 42.5\%]$（稳居三项第一）且 $\pi_D^* \in [25.0\%, 29.0\%]$ 时，代入上式得**理论公允贴水本来就是 $w_{\text{fair}}(-0.25) \in [1.02, 1.16]$（高水/超高满水），对应含水公允欧指可达 `2.28 ~ 2.48`**！此时亚盘开出 `-0.25 @ 1.00 ~ 1.12`（或由 `0.0` 升入 `-0.25 @ 1.00 ~ 1.12`，又或早中盘借大面积公开伤停恐慌退至 `0.0` 平手洗盘后、临盘 6h 内主流 $\ge 5/7$ 家机构重新升回 `-0.25 @ 1.00 ~ 1.12` 恢复让球门槛）满足跨市场背离 $\Delta_{\text{AH-1X2}} = w_{\text{actual}} - w_{\text{fair}}(-0.25) \le +0.05$（尤其当 $w_{\text{actual}} \le w_{\text{fair}}(-0.25)$ 时属于零背离偏强设防），**100% 属于欧亚完全公允自洽或临盘恢复门槛高水阻上护上盘**，严禁拿 $45\%$ 胜率对应的中水（`0.88~0.92`）或静态 `[2.03, 2.38]` 当死标尺伪造“击穿上限真弃守”或误触发掩护出货算子砍掉第一概率项！

| 亚盘让球盘口 | 数学记号 | 对应欧指去水胜率区间 | 对应欧指公允赔率区间（中水~高水连续映射） | 平局/净胜 1 球结算物理属性 |
| :--- | :---: | :---: | :--- | :--- |
| **平手盘** | `0.0` | $36\% \sim 40\%$ | `2.45 ~ 2.75`（中水） | 打平全额退本走水，无损避险 |
| **平手/半球** | `-0.25` | $40\% \sim 49\%$ | `2.03 ~ 2.48`（中水 `2.15~2.28`；**$\pi_H^* \in [40\%, 42.5\%]$ 对应欧指 `2.28~2.48` 配公允高水 `1.00~1.15`，以 $w_{\text{fair}}(-0.25)$ 动态公允值为唯一标尺**） | 打平让球方输一半本金，受让方赢一半贴水 |
| **半球盘** | `-0.5` | $50\% \sim 54\%$ | `1.85 ~ 2.00` | 生死门槛：打平让球方全输，净胜 $\ge 1$ 球全赢 |
| **半球/一球** | `-0.75` | $55\% \sim 60\%$ | `1.65 ~ 1.84` | 净胜 1 球让球方仅赢一半贴水，净胜 $\ge 2$ 球全赢 |
| **一球盘** | `-1.0` | $61\% \sim 66\%$ | `1.50 ~ 1.64` | 净胜 1 球全额退本走水，净胜 $\ge 2$ 球全赢 |
| **一球/球半** | `-1.25` | $67\% \sim 71\%$ | `1.38 ~ 1.49` | 净胜 1 球让球方输一半本金，净胜 $\ge 2$ 球全赢 |
| **球半及以上** | $\le -1.5$ | $\ge 72\%$ | $\le 1.37$（`-1.75` 对应 `1.18 ~ 1.25`） | 净胜 1 球全输，必须净胜 $\ge 2$ 球才赢盘 |

#### 2. 亚盘水位（贴水）五档风控分级（以 1.90~1.96 基准水计）

- **超低水（$\le 0.82$）**：做市商真金白银死锁赔付敞口，拒不给高额回报（或浅盘诱买稳胆，需结合盘位深浅）；
- **低水（$0.83 \sim 0.88$）**：明确设防保护区间，赔付压力可控；
- **中水（$0.89 \sim 0.96$）**：双向筹码均衡或标准公允定价区间；
- **高水（$0.97 \sim 1.04$）**：赔付阻力显著增大，存在阻上或高位派发双重可能；
- **超高满水（$\ge 1.05$）**：做市商无惧该方向赔付（除非是早盘瞬态假摔并在临盘杀回低水）。

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 为保持主概念卡聚焦公式推导、7 级折算标尺与十步推演落地（`< 46,080` B 单次零截断直读），两篇顶刊全部实证数据表（Tables）与视觉图规律（Figures）已无损剥离至同源 OKF 证据子卡，按需直读：
> - **Constantinou (2022) Tables 1–15, A1–A2 & Figures 1–6**（39,995 场欧亚对照与模拟实战利润曲线）：[03-constantinou-empirical-tables](evidence/03-constantinou-empirical-tables.md)
> - **Hegarty & Whelan (2023) Tables 1–7 & Figures 1–7**（84,230 场欧亚亏损率对比、走水校正实证检验与 20 分位校准图）：[03-hegarty-whelan-empirical-tables](evidence/03-hegarty-whelan-empirical-tables.md)

---

## 四、十步推演与赛后复盘执行落点

### 4.1 落槌与次选防线：去泡沫回归（De-bubbling）vs 真实弃守（Liquidation）

当优势方欧指出现拉升且平博（`177`）同步跟拉时，必须依据 Hegarty & Whelan (2023) 双态法则与 Constantinou (2022) 7 级折算标尺客观裁决，严禁一刀切判死刑：
1. **去泡沫均值回归与借伤洗盘恢复门槛（De-bubbling / Late Line Restoration）**：
   - 指纹：① 初盘因散户对名气队的追捧而过度低开（如平半盘初赔仅 `2.05`），后市欧指升至 `2.20 ~ 2.45`（去水胜率 $\pi_{\text{fav}}^* \ge 40.0\%$ 仍稳居三项第一），亚盘稳守平半（`-0.25`）且实盘贴水符合动态公允公式 $w_{\text{actual}} \le w_{\text{fair}}(-0.25) + 0.05$；或 ② **借重伤恐慌退 `0.0` 洗盘后临盘集体恢复 `-0.25` 门槛（Anti-Injury-Bait Restoration）**：让球方因曝光大面积公开伤停（如缺阵 $\ge 6$ 人）在早中盘从 `-0.5` 被恐慌砸退至 `0.0` 平手盘（欧指一度冲高至 `2.50+`），但在**临盘 6h 内主流亚盘（$\ge 5/7$ 家，含平博 `47` / 皇冠 `3` / Bet365 `8`）集体从 `0.0` 逆势重新升回 `-0.25` 恢复让球门槛**、平博欧指从高点回落定格于 $\pi_{\text{fav}}^* \ge 40.0\%$（全场第一）且实盘贴水满足 $w_{\text{actual}} \le w_{\\text{fair}}(-0.25)$（如 $\pi_{\text{fav}}^* \approx 40.5\%$ 时 $w_{\text{fair}}(-0.25) \approx 1.15$，实盘 `1.04~1.12` 属零背离公允阻上）！
   - 裁决：属于挤出初盘散户泡沫或借重度伤停恐慌洗盘后的临盘恢复设防（高水阻上护上盘），优势方独赢第一主权完全保留，首选锁定让球优势方独赢（参见 [10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)）。
2. **基本面坍塌真实弃守、初盘受让低水假升盘诱上与深盘退整球吸筹（Liquidation & Bull-Trap Inducement）**：
   - 指纹：① 平博去水胜率跌破平半盘下界（$\pi_{\text{fav}}^* < 39.5\%$，欧指持续飙升定格 `> 2.50`），且平博/皇冠等主流亚盘在终盘实质性退守 `0.0` 平手盘拒不恢复 `-0.25` 门槛，或实盘贴水显著劣于理论公允值（$w_{\text{actual}} > w_{\text{fair}}(h) + 0.08$）；或 ② **【初盘受让低水强升 `-0.25` 满水配极小球诱上态】**：初盘为 `0.0`（平手）且现受让方处于 $\le 0.88$ 低水优势侧（现让球方初盘 $\ge 0.96$ 高水），后市逆初盘强升 `-0.25`（或 `-0/0.5`），但平博欧指让球方仍 $\ge 2.40$、全市场亚盘临盘让球方 100% 高挂 $\ge 1.00$ 满水（受让方压 $\le 0.88$ 低水）且大小球锁死 $\le 2.0$ 球极小盘（或体彩/马会名气低赔引流）；或 ③ **【深盘连退 `1.0` 整球盘吸筹 + 大小球逆升 `3.0` 防线崩盘态】**：亚盘从 `1.5/1.25` 连退至 `1.0` 整球盘（利用“赢 1 球走水退本”白嫖心理吸筹），平博欧指主胜暴涨 $\ge +0.15$（去水胜率暴跌 $\ge 5.0\%$），大小球逆势从 `2.75` 升至 `3.0` 球大盘（“让球退、大小升”防线崩盘剪刀差），且必发平赔大幅拉高 $\ge +0.50$ 走两头。
   - 裁决：做市商在实质放弃让球优势方并诱买出货，严禁拿公开伤停替退盘/满水洗白，坚决转向受让方下盘（参见 [03-price-over-handicap](../playbooks/03-price-over-handicap.md) 与 [07-false-favorite-trap](../playbooks/07-false-favorite-trap.md)）。

### 4.2 十步推演与契约卡字段映射清单

- **第 1 步（亚盘分析）& `W7` 检查**：提取 7 家亚洲机构主盘（剔除贴水 $< 0.65$ 或 $> 1.25$ 的副盘切片），用平博（`177`）OO-EPC 去水公平赔率对照 §2.5 的 7 级折算标尺，输出 `折合 X 对实盘 Y：浅、深、吻合`，并写入契约卡 `market_vector.tension_scalars.ah_euro_gap`；
- **第 2 步（欧指分析）**：结合 [01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md) 审查软性商业庄（皇冠/365）与尖锐标杆（平博）的定价偏离，识别利用 1X2 市场 FLB 制造的诱买；
- **第 7 步 & 第 9 步（前后台跨市场对齐）**：严格遵循 `03-裁决与交接.md §3.3` 的前后台对齐契约——凡后台亚盘推荐受让方赢盘不败，前台 1X2 双选必须包含受让方拿分项（平局或受让独赢），严禁前后台分裂；
- **契约卡 `regime.ah_tier_and_refund`**：按 §2.2 与 Table 6 显式标定 `full_refund`（整球走水，$P_{S1} \approx 28.33\%$）、`half_refund`（`.25` 上输半 $P_{S1} \approx 29.26\%$；`.75` 上赢半 $P_{S1} \approx 25.62\%$）或 `no_refund`（`.5` 生死盘，$P_{S1} = 0$）。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

- **禁止单凭欧指升水一票否决**：只要亚盘主盘未退档且贴水控制在 $\le 0.96$ 中低水、欧指未击穿该档位理论上限，严禁将正常去泡沫定性为“弃守诱买”。
- **禁止把副盘超高水当主盘**：多盘口表中深度副盘（如主盘 `-0.25 @ 0.88`，副盘 `-0.5 @ 1.35`）的 `>1.30` 贴水属于衍生盘口正常折算，且 Constantinou (2022, Footnote *, p. 3) 明确指出副盘流动性极低、抽水更高，严禁将其误读为主盘被打爆弃守。
- **警惕 Constantinou (2022) 贝叶斯网络 LOOCV 的跨期边界（Temporal Look-Ahead Caveat，p. 11）**：Constantinou (2022, Section 4.2, p. 11) 的 $\pi$-rating 严格按时间递推（$t-1 \to t$），但其 BN 条件概率表采用全样本留一法交叉验证（LOOCV），在回测早期赛季时包含了后续赛季的射门-进球转化分布。本系统严禁照搬任何固定回测阈值 $\theta$（Constantinou 在 Section 6.iv, p. 25 证明最优 $\theta$ 跨赛季剧烈波动，单季事后寻优的 Table 10–11, 13–14 不可在实盘复现，且最大化单季 ROI 反而降低长期总 ROI），仅吸收其欧亚折算机理与双盘自洽律（参见 [05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)）。
- **关联概念与战法**：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)、[02-odds-timeseries-dynamics](02-odds-timeseries-dynamics.md)、[04-handicap-tier-taxonomy](04-handicap-tier-taxonomy.md)、[05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)、[03-price-over-handicap](../playbooks/03-price-over-handicap.md)、[05-draw-compression-lock](../playbooks/05-draw-compression-lock.md)、[10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^constantinou_2022_ah_1x2]: Constantinou (2022), *Investigating the efficiency of the Asian handicap football betting market* (`arXiv:2103.11231`), pp. 1–30；物理页码原句与 Tables 1–15 全表见 [03-constantinou-empirical-tables](evidence/03-constantinou-empirical-tables.md)。
[^hegarty_whelan_2023]: Hegarty & Whelan (2023), *Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets* (`MPRA 116925`), pp. 1–33；物理页码原句与 Tables 1–7 全表见 [03-hegarty-whelan-empirical-tables](evidence/03-hegarty-whelan-empirical-tables.md)。
[^kaunitz_2017_mispricing]: Kaunitz, Zhong & Kreiner (2017), *Beating the bookies with their own numbers* (`arXiv:1710.02824v2`), pp. 1–30；详见 [07-kaunitz-mandadapu-empirical-tables](evidence/07-kaunitz-mandadapu-empirical-tables.md)。
