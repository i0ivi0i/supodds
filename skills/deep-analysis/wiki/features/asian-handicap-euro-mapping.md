---
type: Concept
title: 欧亚双盘理论折算标尺与去泡沫/弃守双态辨析
description: 亚洲让球结算与走水欠识别的原典依据，以及七级欧亚折算、水位分级和去泡沫判读的本地用法。
tags:
  - asian-handicap
  - 1x2-mapping
  - de-bubbling
  - liquidation
  - split-stake-algebra
  - under-identification
status: stable
generated:
  by: "antigravity/ce-work"
  at: "2026-11-28T05:35:00Z"
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2003.09384
    title: "Constantinou (2022) — Investigating the Efficiency of the Asian Handicap Football\
  \ Betting Market with Ratings and Bayesian Networks (Journal of Sports Analytics\
  \ 8(3), pp. 171–193 / arXiv:2003.09384, pp. 1–30, Table 1–15, Table A1–A2)"
    x-authors: "Anthony C. Constantinou"
    year: 2022
    usage_count: 274
  - id: hegarty_whelan_2023
    resource: https://mpra.ub.uni-muenchen.de/116925/
    title: "Hegarty & Whelan (2023) — Forecasting Soccer Matches With Betting Odds: A Tale of\
  \ Two Markets (MPRA Paper No. 116925, pp. 1–31, Table 1–7, Figure 1–7)"
    x-authors: "Tadgh Hegarty & Karl Whelan"
    year: 2023
    usage_count: 274
  - id: kaunitz_2017_mispricing
    resource: https://arxiv.org/abs/1710.02824
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers (arXiv:1710.02824v2,\
  \ pp. 6–17, Table 1 on p. 21, Figures 1–4)"
    x-authors: "Lisandro Kaunitz, Shenjun Zhong & Javier Kreiner"
    year: 2017
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-10T06:00:00Z"
not:
  - term: 将处于亚盘档位公允折算区间内的欧指升水一刀切判为做市商弃守
    why: 【本地策略】同时检查盘口、贴水与时序，单独的欧指升水不足以判断弃守。
    instead: "核对亚盘主盘是否稳守原档中低水且欧指未击穿该档位理论上限（参见 [multi-book-consensus-collapse](../playbooks/multi-book-consensus-collapse.md)）。"
  - term: 混淆亚盘整球走水盘（全退本）、四分半退盘（半退本）与半球生死盘（无退本）的赔付边界
    why: 不同退本结构在平局或净胜1球时的庄散资金清算截然不同（Hegarty & Whelan 2023, pp. 17–19），不能混用同一水位标尺。
    instead: "在契约卡 退本结构 中显式标定退本结构并匹配 [handicap-tier-taxonomy](handicap-tier-taxonomy.md)\
  \ 与 [draw-compression-lock](../playbooks/draw-compression-lock.md)。"
  - term: 直接对含走水退本的整球或四分盘套用二元倒数和公式计算真实胜率
    why: 整球盘与四分盘存在走水退本概率 P_S1，3 个线性方程含 4 个未知数（P_S2, P_S1, P_W, mu），纯双边赔率代数上欠识别（Hegarty & Whelan 2023, Equations 15–17, p. 18）。
    instead: "结合欧指 1X2 去水概率基准（参见 [de-vigging-oo-epc](de-vigging-oo-epc.md)）与历史盘型走水锚定公式反解跨市场残差。"
---

# 欧亚双盘理论折算标尺与去泡沫/弃守双态辨析

> 本卡用于亚盘结算、走水欠识别与跨市场核对。七级折算、水位五档及去泡沫判读是本地策略，见 §2.5、§四。

---

## 一、核心理念与做市商精算机理

### 1.1 软性零售庄（Soft Bookmakers）与尖锐做市商（Sharp Bookmakers）的二元微观结构

两种市场的结算与数据口径不同。
- **1X2** 有主胜、平局和客胜三个赛果。Hegarty & Whelan 的样本存在热门与冷门之间的回报差异（PDF 第 10–15 页）。[^hegarty_whelan_2023]
- **亚洲让球** 有两侧报价，可能全退本或半退本（Constantinou 第 4–5 页，Hegarty & Whelan 第 17–19 页）。[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]

Hegarty & Whelan 比较 22 个联赛、84,230 场比赛的两类市场（PDF 第 7–9、15、28 页）。[^hegarty_whelan_2023]
1. 1X2 按倒数和估计的平均赛前亏损率为 6.46%，三端等额事后亏损率为 7.83%（Table 3）。
2. AH 的平均赛前期望和事后亏损率分别为 3.61%、3.63%（Table 7）。样本中有较弱的反向冷热偏差迹象（第 22–24 页）。
3. Constantinou 的 13 季英超分析也报告亚盘存在低效率（第 1、24–25 页）。[^constantinou_2022_ah_1x2]

Kaunitz 研究跨机构离群报价的筛选和执行，见 [共识与错价](consensus-and-mispricing-arbitrage.md)。[^kaunitz_2017_mispricing]

**【本地策略】** 欧亚背离时先对齐赛果与让球结算，再核对报价时点、盘口和贴水。
结合 [以赔换盘](../playbooks/price-over-handicap.md) 和 [去水](de-vigging-oo-epc.md) 记录备选解释。
盘赔不能单独识别机构掌握的信息或资金分布。

---

## 二、数学模型、定理与核心公式推导

### 2.1 有效市场假设、1X2 定价偏误与 FLB 推导（Hegarty & Whelan 2023, Equations 1–8）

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

**推论（返还率严格随真实概率递增时的归一化方向）**[^hegarty_whelan_2023]：当真实概率不全相同且返还率严格随真实概率增加时，由式（5）–（6）可得，最低返还项有 $\hat P_i>P_i$，最高返还项有 $\hat P_i<P_i$；条件不满足时不保证该方向。

原文另报告表观返还率的近似关系；这是样本模型下的近似，不是恒等式或数学定理：

$$\hat{\mu} \approx \sum_{i=1}^N P_i \mu_i \tag{8}$$

在返还率严格随真实概率增加且各端真实概率不全相同的假设下，概率加权的算术平均返还率高于各端等权平均；Table 3 的 1X2 赛前亏损率 6.46% 和事后三端等额亏损率 7.83% 是该样本的估计值，不是数学证明（PDF 第 14–15 页）。

---

### 2.2 亚盘三类盘口精算代数与“3 方程 4 未知数”走盘欠识别证明（Hegarty & Whelan 2023, Equations 9–32）

设让球优势方（Strong team，$S$）与受让弱势方（Weak team，$W$）的亚盘十进制含本赔率分别为 $O_S$ 与 $O_W$（对应盘中贴水 $w_S = O_S - 1$，$w_W = O_W - 1$）。记净胜球差为 $D = G_S - G_W$。根据让球盘口 $h$ 的尾数结构（`.5`、整数 `.0`、`.25`、`.75`），亚盘的结算代数与概率反演分为以下四类（Hegarty & Whelan 2023, Section 4.1, pp. 17–19；Constantinou 2022, Section 2, pp. 3–5）[^hegarty_whelan_2023][^constantinou_2022_ah_1x2]：

#### 1. 半球生死盘（Handicap Ends in `.5`，如 $-0.5, -1.5, -2.5$，`无退本`）
该盘口没有走水退本（比赛本身仍可打平），仅有强队赢盘（概率 $P_S$）与弱队赢盘（概率 $P_W$）两个完备状态。3 个未知数 $(P_S, P_W, \mu)$ 由 3 个线性方程 $P_S O_S = \mu$、$P_W O_W = \mu$、$P_S + P_W = 1$ **唯一闭式求解**（Equations 9–11, p. 17）：

$$P_S = \frac{1 / O_S}{1 / O_S + 1 / O_W} = \frac{O_W}{O_S + O_W} \tag{9}$$

$$P_W = \frac{1 / O_W}{1 / O_S + 1 / O_W} = \frac{O_S}{O_S + O_W} \tag{10}$$

$$\mu = \frac{1}{1 / O_S + 1 / O_W} = \frac{O_S O_W}{O_S + O_W} \tag{11}$$

#### 2. 整球走水盘（Integer Handicap，如 $0.0, -1.0, -2.0$，`全退本`）与走盘欠识别定理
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

**代数结论（由 Hegarty & Whelan 2023 式（15）–（17）整理，PDF p. 18）**[^hegarty_whelan_2023]：
方程组（15）–（17）是由 **3 个独立线性方程构成的含 4 个未知数 $(P_{S2}, P_{S1}, P_W, \mu)$ 的欠定线性系统（Under-identified System）**，自由度为 $4 - 3 = 1$，因此**仅凭亚盘双边报价 $(O_S, O_W)$ 在数学上不存在唯一解**。
- 若强行假设全市场所有比赛的期望返还率 $\mu$ 为固定常数来闭合方程，由于单场实际抽水随比赛显著波动，反解出的概率经常出现 $P < 0$ 或 $P > 1$ 的荒谬越界解（p. 18）；
- 论文采用各有退本盘型的历史均值估计 $P_{S1}$（第 20–21 页）。本地若结合 1X2 须先对齐盘位、队伍和结算事件；代入后还须确认概率落在 $[0,1]$ 内。给定 $P_{S1}$，式 (18)–(20) 给出条件解（PDF p. 18）：

$$P_{S2} = \frac{(1 - P_{S1}) O_W}{O_S + O_W} \tag{18}$$

$$P_W = \frac{(1 - P_{S1}) O_S}{O_S + O_W} \tag{19}$$

$$\mu = P_{S1} + \frac{(1 - P_{S1}) O_S O_W}{O_S + O_W} \tag{20}$$

注意当 $P_{S1} \to 0$ 时，式（18）–（20）连续退化为半球生死盘公式（9）–（11）。

#### 3. 四分之一球分裂盘：上盘输半型（Handicap Ends in `.25`，如 $-0.25, -1.25$，`半退本`）
根据 Constantinou (2022, Section 2.iii, pp. 4–5) 与 Hegarty & Whelan (2023, Sections 2.2、4.1, pp. 18–19) 的四分盘拆分结算说明[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]：投注 $1$ 单位于 $h=-1.25$（或 $-0.25$）时，按该四分盘的同一报价结算，可将本金各 $0.5$ 单位分到相邻的整球线 $h_1=-1.0$（或 $0.0$）与半球线 $h_2=-1.5$（或 $-0.5$）作结算等价表示；若在两条相邻盘口分别按各自市场报价下注，则不再是同一报价结构，以下方程不直接适用。
当强队恰好净胜 $1$ 球（$-0.25$ 盘则为打平，发生概率记为 $P_{S1}$）时：
- **押注强队（上盘）**：在 $-1.0$ 上的 $0.5$ 本金全额退回（$+0.5$），在 $-1.5$ 上的 $0.5$ 本金全输（$0$），合计含本回报为 $1/2$（净亏损 $-0.5$，即**输半 Half-Loss**）；
- **押注弱队（下盘）**：在 $+1.0$ 上的 $0.5$ 本金全额退回（$+0.5$），在 $+1.5$ 上的 $0.5$ 本金按赔率 $O_W$ 全赢（$+0.5 O_W$），合计含本回报为 $\frac{1 + O_W}{2}$（净盈利 $+\frac{O_W - 1}{2}$，即**赢半 Half-Win**）。

因此，`.25` 结尾盘口的三方程四未知数均衡系统为（Equations 21–23, p. 18）[^hegarty_whelan_2023]：

$$\begin{cases}
P_{S2} O_S + P_{S1} \left(\frac{1}{2}\right) = \mu & \text{(21) 强队注单期望含本回报（含输半退回 } 0.5\text{）} \\
P_W O_W + P_{S1} \left(\frac{1 + O_W}{2}\right) = \mu & \text{(22) 弱队注单期望含本回报（含赢半兑付 } \frac{1+O_W}{2}\text{）} \\
P_W + P_{S1} + P_{S2} = 1 & \text{(23) 三状态全概率归一条件}
\end{cases}$$

给定半退/半赢状态概率 $P_{S1}$ 且所得 $P_{S2},P_W$ 均落在 $[0,1]$ 可行域内时，闭式解为（Equations 24–26, PDF p. 19）[^hegarty_whelan_2023]：

$$P_{S2} = \frac{(1 - P_{S1}) O_W}{O_S + O_W} + \frac{P_{S1}}{2}\left(\frac{O_W}{O_S + O_W}\right) \tag{24}$$

$$P_W = \frac{(1 - P_{S1}) O_S}{O_S + O_W} - \frac{P_{S1}}{2}\left(\frac{O_W}{O_S + O_W}\right) \tag{25}$$

$$\mu = \frac{P_{S1}}{2} + \left(1-\frac{P_{S1}}{2}\right)\frac{O_S O_W}{O_S + O_W} \tag{26}$$

此返还式由式 (21) 与 (24) 代数推出。PDF 第 19 页印刷式 (26) 少了半注对应项。Table 6（第 27 页）的 `.25` 强弱全赢预测均值为 42.31%／28.43%，实际频率为 42.24%／28.50%。[^hegarty_whelan_2023]

#### 4. 四分之一球分裂盘：上盘赢半型（Handicap Ends in `.75`，如 $-0.75, -1.75$，`半退本`）
以强队让半/一（AH $= -0.75$，本金等分于 $-0.5$ 与 $-1.0$）为例，当强队恰好净胜 $1$ 球（概率 $P_{S1}$）时：
- **押注强队（上盘）**：在 $-0.5$ 上的 $0.5$ 本金全赢（$+0.5 O_S$），在 $-1.0$ 上的 $0.5$ 本金退回（$+0.5$），合计含本回报为 $\frac{1 + O_S}{2}$（净盈利 $+\frac{O_S - 1}{2}$，即**赢半 Half-Win**）；
- **押注弱队（下盘）**：在 $+0.5$ 上的 $0.5$ 本金全输（$0$），在 $+1.0$ 上的 $0.5$ 本金退回（$+0.5$），合计含本回报为 $1/2$（净亏损 $-0.5$，即**输半 Half-Loss**）。

其均衡方程组为（Equations 27–29, p. 19）[^hegarty_whelan_2023]：

$$\begin{cases}
P_{S2} O_S + P_{S1} \left(\frac{1 + O_S}{2}\right) = \mu & \text{(27) 强队注单期望含本回报（含赢半兑付 } \frac{1+O_S}{2}\text{）} \\
P_W O_W + P_{S1} \left(\frac{1}{2}\right) = \mu & \text{(28) 弱队注单期望含本回报（含输半退回 } 0.5\text{）} \\
P_W + P_{S1} + P_{S2} = 1 & \text{(29) 三状态全概率归一条件}
\end{cases}$$

给定 $P_{S1}$ 且所得 $P_{S2},P_W$ 均在 $[0,1]$ 内时，闭式解与 `.25` 盘对称（Equations 30–32, PDF p. 19；原文第 32 式仅印编号）：

$$P_{S2} = \frac{(1 - P_{S1}) O_W}{O_S + O_W} - \frac{P_{S1}}{2}\left(\frac{O_S}{O_S + O_W}\right) \tag{30}$$

$$P_W = \frac{(1 - P_{S1}) O_S}{O_S + O_W} + \frac{P_{S1}}{2}\left(\frac{O_S}{O_S + O_W}\right) \tag{31}$$

`.75` 的等返还率由式 (28)、(31) 推得与修正后的 `.25` 同式。Table 6（第 27 页）的强弱全赢预测均值为 30.42%／43.96%，实际频率为 30.31%／44.07%。[^hegarty_whelan_2023]

---

### 2.3 加权最小二乘（WLS）异方差检验与走盘不可预测性方程（Hegarty & Whelan 2023, Equations 3, 33, 34）

在无退本、只有全赢或全输两个结算值的注单中，若赢时含本回报为 $O$、赢的概率为 $p$，含本回报的方差为 $O^2p(1-p)$。有走水或半退本时应按实际多值结算计算方差。论文用估计的赔付或退本方差构造 WLS（PDF 第 11、20、22 页）；1X2 全样本的标准误按比赛聚类。[^hegarty_whelan_2023]

1. **1X2 分位数赔付偏差回归（Equation 3, p. 11）**：
   $$\Pi_{ijk} = \sum_{\ell=1}^{22} \alpha_\ell L_\ell + \sum_{s=1}^{11} \beta_s S_s + \sum_{d=1}^{10} \gamma_d D_d + v_{ijk} \tag{3}$$
   其中 $L_j$ 为 22 个联赛虚拟变量，$S_k$ 为 11 个赛季虚拟变量，$D_n$ 为隐含胜率十等分位虚拟变量。
2. **亚盘走盘/半退事件可预测性回归（Equation 33, p. 20）**：
   以是否走水或半退为因变量，用联赛、赛季、盘型虚拟变量与主客亚盘赔率作解释变量。PDF 第 20 页式 (33) 重复印出赛季项，此处按正文及 Table 4 的单组赛季虚拟变量解释。
   Table 4 的主客赔率系数为 $0.0316\ (0.0539)$、$0.0235\ (0.0546)$，该规格均未达显著，$R^2=0.003$。[^hegarty_whelan_2023]
3. **亚盘分位数赔付无偏回归（Equation 34, p. 22）**：
   $$\Pi_{ijkq}=\sum_{\ell=1}^{22}\alpha_\ell L_\ell+\sum_{s=1}^{11}\beta_s S_s+\sum_{h=1}^{4}\delta_h H_h+\sum_{d=1}^{10}\gamma_d D_d+v_{ijkq}\tag{34}$$

---

### 2.4 修正 $\pi$-Rating 动态评级与 Beta-Binomial 混合贝叶斯网络（Constantinou 2022, Section 3）

Constantinou (2022, Section 3.1–3.2, pp. 5–10) 构建了专门针对亚盘净胜球差优化的混合模型[^constantinou_2022_ah_1x2]：
1. **针对净胜球优化的修正 $\pi$-Rating 迭代方程（p. 6）**：
   每支球队维护主场评级 $R_{\cdot H}^t$ 与客场评级 $R_{\cdot A}^t$。当主队 $X$ 迎战客队 $Y$ 时，设实际净胜球差为 $\Delta_{oH} = G_{oH} - G_{oA}$（$\Delta_{oA} = G_{oA} - G_{oH}$），先验评级预测净胜球差为 $\Delta_{pH} = G_{pH} - G_{pA} = R_{XH}^{t-1} - R_{YA}^{t-1}$，预测误差为 $e_H = \Delta_{oH} - \Delta_{pH}$，$e_A = \Delta_{oA} - \Delta_{pA}$。
   - **第一项修改（移除边际递减对数压缩函数）**：原版 $\pi$-rating（Constantinou & Fenton 2013）使用 $\Psi(e) = 3 \times \log_{10}(1 + e)$ 弱化大比分净胜球的权重；但在亚盘市场中，结算完全取决于净胜球差 $GD$，故直接移除 $\Psi(e)$，使用线性净胜球误差 $e_H, e_A$；
   - **第二项修改（初期评级乘子）**：第 6 页公式后的定义为双方均未满 38 场时取 $k=3$，否则 $k=1$。同页引入段落写至少一队，口径有出入。

$$\begin{aligned}
R_{XH}^t &= R_{XH}^{t-1} + e_H \lambda k, &\qquad R_{XA}^t &= R_{XA}^{t-1} + \gamma \left(R_{XH}^t - R_{XH}^{t-1}\right) \\
R_{YA}^t &= R_{YA}^{t-1} + e_A \lambda k, &\qquad R_{YH}^t &= R_{YH}^{t-1} + \gamma \left(R_{YA}^t - R_{YA}^{t-1}\right)
\end{aligned} \tag{35}$$

第 13 页 Figure 2 与第 14 页 Table 6 报告，在该数据和 $k=3$ 的设定下，限制双方至少已赛 38 场的 9,073 个比赛实例，最优学习率为 $\lambda=0.018,\ \gamma=0.70$。[^constantinou_2022_ah_1x2]

2. **Beta-Binomial 混合贝叶斯网络（Hybrid BN）条件概率方程（pp. 8–10）**：
   网络由评级差 $RD$ 输入，依 Table 4 划为 23 档。模型连接控球、射门、射正和进球。式 (35)–(40) 是本卡整理编号。
   - **节点 i（评级差高斯混合密度）**：
      $$f(RD \mid RDL=k) = \frac{1}{\sqrt{2\pi\sigma_k^2}} e^{-\frac{(RD - \mu_k)^2}{2\sigma_k^2}}, \qquad -\infty < RD < \infty,\quad k=1,\ldots,23 \tag{36}$$
   - **节点 ii（主队控球率 Beta 分布，客队为 $1-P$）**：
      $$f(P \mid RDL=k) = \frac{P^{a_k-1}(1-P)^{\beta_k-1}}{\mathrm{B}(a_k, \beta_k)}, \qquad P \in [0,1],\quad a_k,\beta_k>0,\quad k=1,\ldots,23 \tag{37}$$
      其中 $a_k,\beta_k$ 是该评级差档下的 Beta 形状参数，分别对应主、客队控球时间。
   - **节点 iii–viii（射门、射正与进球的层级 Beta-Binomial 过程）**：
      主队每控球分钟射门率 $p(SM) \sim \text{Beta}(a, \beta) \mid RDL$，其形状参数来自射门数与控球分钟中未射门数；总射门数按论文记法 $S \sim \text{Binomial}(n=P\times90,p=p(SM))$（客队 $n=(1-P)\times90$）。标准二项分布要求整数 $n$；若 $P\times90$ 非整数，须说明相应的离散化或近似定义，不能直接把非整数 $n$ 代入阶乘式：
     $$f(k, n, p) = \Pr(k \mid n, p) = \Pr(S = k) = \frac{n!}{k!(n-k)!} p^k (1-p)^{n-k} \tag{38}$$
     同理，射正率 $p(ST) \sim \text{Beta}(a_{\text{on}}, \beta_{\text{off}}) \mid RDL$，射正数 $ST \sim \text{Binomial}(S, p(ST))$；射正转化率 $p(G) \sim \text{Beta}(a_{\text{goal}}, \beta_{\text{saved}}) \mid RDL$，进球数 $G \sim \text{Binomial}(ST, p(G))$。
   - **节点 ix–xi（赛果映射节点）**：
     $$1\text{X}2 = \begin{cases} \text{“Home win”}, & G_{oH} > G_{oA} \\ \text{“Away win”}, & G_{oH} < G_{oA} \\ \text{“Draw”}, & G_{oH} = G_{oA} \end{cases}, \qquad GD = G_{oH} - G_{oA} \tag{39}$$
     节点 $AH$ 根据 $GD$ 与当场盘口 $h$ 输出强弱两队赢盘概率。
   - **价值投注阈值判据（Betting Decision Threshold $\theta$，p. 18）**：
     设模型预测某赛果无偏概率为 $p_{\text{model}}$，庄家开出赔率 $O_{\text{market}}$ 对应的未归一化隐含概率为 $p_{\text{payoff}} = 1 / O_{\text{market}}$，定义赔付溢价差（Payoff Discrepancy）：
     $$\theta = p_{\text{model}} - \frac{1}{O_{\text{market}}} \tag{40}$$
     当差值超过回测设定的阈值时纳入模拟。整球和四分盘的期望回报须另按退本处理。

---

### 2.5 【本地策略】本系统欧亚 7 级折算标尺与水位五档分级

#### 1. 七级折算参考与四分盘公允贴水公式

> 给定同一场的主胜、平局、客胜概率 $(\pi_H,\pi_D,\pi_A)$，按分注结算推导零期望净贴水（Constantinou 第 5 页、Hegarty & Whelan 第 18–19 页）。[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]
> `0.0` 平手盘（全退本，平局走水）：$$w_{\mathrm{fair}}(0.0,\text{主})=\pi_A/\pi_H,\qquad w_{\mathrm{fair}}(0.0,\text{客})=\pi_H/\pi_A$$（己方概率在分母，对手概率在分子）。
> `-0.25` 平半盘（半退本）：$$w_{\mathrm{fair}}(-0.25,\text{让})=(\pi_{\text{受让}}+0.5\pi_D)/\pi_{\text{让}}$$
> `-0.5` 半球盘（无退本）：$$w_{\mathrm{fair}}(-0.5,\text{让})=(\pi_D+\pi_{\text{受让}})/\pi_{\text{让}}$$
> **防倒算检查：** 分母始终为所评估一方的 1X2 去水胜率；对比同场实盘净贴水时，$w_{\text{actual}} < w_{\text{fair}}$ 表示亚盘贴水比 1X2 去水更紧（护该侧；唯当实盘已站上 $w_{\text{actual}} \ge 1.00$ 超满水且全网热门低水 `0` 家［`ah_fav_low_water_count == 0`］叠加全周期欧指走弱构成同步走弱被动抬高 $w_{\text{fair}}$ 时，严禁因 `ah_fair_water_gap < 0` 误判为紧水护该侧，归 [price-over-handicap](../playbooks/price-over-handicap.md)），$w_{\text{actual}} > w_{\text{fair}}$ 表示亚盘给水更松（不可将分母倒算并反解为看衰）。
> **【假设数值算例】** 主胜 40.0%–42.5%、平局 25.0%–29.0% 时，按各端点组合计算，平半公允贴水约 1.01–1.19，平半含本赔率约 2.01–2.19。主胜的 1X2 公允赔率约 2.35–2.50。
> **【本地策略】** 下表是粗档参考，赔率列按左侧胜率倒数换算。深让需结合净胜球分布。

| 亚盘让球盘口 | 数学记号 | 本地参考去水胜率 | 对应 1X2 公允赔率（约） | 边界结算 |
| --- | --- | --- | --- | --- |
| 平手 | `0.0` | 36%–40% | 2.50–2.78 | 平局退本 |
| 平手/半球 | `-0.25` | 40%–49% | 2.04–2.50 | 平局上盘输半 |
| 半球 | `-0.5` | 50%–54% | 1.85–2.00 | 净胜一球全赢 |
| 半球/一球 | `-0.75` | 55%–60% | 1.67–1.82 | 净胜一球赢半 |
| 一球 | `-1.0` | 61%–66% | 1.52–1.64 | 净胜一球退本 |
| 一球/球半 | `-1.25` | 67%–71% | 1.41–1.49 | 净胜一球输半 |
| 球半及以上 | `≤ -1.5` | ≥72% | ≤1.39 | 净胜一球全输，更深盘口按各档结算 |

#### 2. 【本地策略】亚盘水位五档

以两位小数贴水分类。超低水 `≤0.82`、低水 `0.83–0.88`、中水 `0.89–0.96`、高水 `0.97–1.04`、超高水 `≥1.05`。同一水位可对应不同盘位与解释，应结合时序和跨市场证据。

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> - **Constantinou** Tables 1–15、A1–A2 与 Figures 1–6，结算见 PDF 第 4–5 页，评级见第 8、13–16 页。[证据表](../evaluation/constantinou-2022-tables.md)
> - **Hegarty & Whelan** Tables 1–7 与 Figures 1–7，84,230 场，走水及亏损见 PDF 第 20–21、27–28 页。[证据表](../evaluation/hegarty-whelan-2023-tables.md)

---

## 四、定价应用与事后审计

### 4.1 落槌与次选防线：去泡沫回归（De-bubbling）vs 真实弃守（Liquidation）

**【本地策略】** 欧指拉升时同时检验去泡沫与弃守。若主要亚盘保住门槛、终盘贴水接近 $w_{\mathrm{fair}}$，可保留去泡沫解释。广泛退档、下调去水胜率及同盘位贴水持续恶化时，增加对弃守的审查。贴水差 `+0.05` 或 `+0.08` 是复核提示，须结合初终盘、大小球及机构分化。[多机构共识](../playbooks/multi-book-consensus-collapse.md) · [以赔换盘](../playbooks/price-over-handicap.md) · [假热门](../playbooks/false-favorite-trap.md)

**【本地策略】** `0.0` 平手盘中，主水低于同场公允水 $w_{\mathrm{fair}}(0.0,\text{主})$ 和客水，且主流亚盘以主低客高为主，说明亚盘相对 1X2 仍偏紧护主。同盘主水从超低水微幅回弹至低中水，终盘仍 `<0.96` 且低于公允水时，按盘内均衡解读，不得单凭回弹判为弃守或二次出货。

### 4.2 跨市场定价核对维度

- **【本地策略】第 1 步与 `W7`** 对齐主要亚盘与平博去水快照，比较 §2.5，填写 `欧亚折合差`（浅、深、吻合）。筛选主盘时检查双边报价与盘口。`<0.65` 或 `>1.25` 仅作副盘复核提示。
- **【本地策略】第 2、7、9 步** 检查同一结果的跨流派定价和三盘结算，按 `03-裁决与交接.md §3.3` 的前后台对齐契约交付。
- 按盘型填写 `退本结构`。整球全退本、四分盘半退本、半球无退本。Table 6 的 28.33%、29.26%、25.62% 是三类样本退本频率（PDF 第 27 页）。[^hegarty_whelan_2023]

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

- **【本地策略】** 区分主盘与副盘。欧指单独升水、短时贴水尖峰及某一参考档位均不足以确定弃守。
- **评估边界** Constantinou 的贝叶斯网络使用留一法（PDF 第 11 页）。Tables 10–11、13–14 是逐季事后寻优。[^constantinou_2022_ah_1x2]
- **关联概念与战法**：[de-vigging-oo-epc](de-vigging-oo-epc.md)、[odds-timeseries-dynamics](odds-timeseries-dynamics.md)、[handicap-tier-taxonomy](handicap-tier-taxonomy.md)、[scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)、[price-over-handicap](../playbooks/price-over-handicap.md)、[draw-compression-lock](../playbooks/draw-compression-lock.md)、[multi-book-consensus-collapse](../playbooks/multi-book-consensus-collapse.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^constantinou_2022_ah_1x2]: Constantinou (2022), *Investigating the efficiency of the Asian handicap football betting market* (`arXiv:2003.09384`), pp. 1–30；物理页码原句与 Tables 1–15 全表见 [constantinou-2022-tables](../evaluation/constantinou-2022-tables.md)。
[^hegarty_whelan_2023]: Hegarty & Whelan（2023），MPRA 116925，PDF 第 10–28 页。[原典证据表](../evaluation/hegarty-whelan-2023-tables.md)
[^kaunitz_2017_mispricing]: Kaunitz, Zhong & Kreiner (2017), *Beating the bookies with their own numbers* (`arXiv:1710.02824v2`), pp. 1–30；详见 [kaunitz-2017-mandadapu-2024-tables](../evaluation/kaunitz-2017-mandadapu-2024-tables.md)。
