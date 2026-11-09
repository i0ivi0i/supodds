---
type: Concept
title: 五大盘口层级做市特征与实盘/错盘分类学
description: 深盘、半一中盘、浅盘平半、平手均势盘与受让盘的五大做市分类体系，逐档赔付/退本精算矩阵、Skellam-泊松(T,D)奇偶联动锁与浅盘阻诱鉴别准则。
tags:
  - handicap-tiers
  - false-shallow
  - shallow-resistance
  - taxonomy
  - refund-matrix
  - parity-lock
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-08T00:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-08T00:00:00Z"
  method: actuarial-audit
sources:
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial\
  \ Markets? (NBER w9422 / Economic Journal 114(495), pp. 223–246, Table I–VI)"
    author: "Steven D. Levitt"
    year: 2004
    usage_count: 268
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2103.11231
    title: "Constantinou (2022) — Investigating the Efficiency of the Asian Handicap Football\
  \ Betting Market with Ratings and Bayesian Networks (arXiv:2103.11231, pp. 1–30,\
  \ Table 1–15, Table A1–A2)"
    author: "Anthony C. Constantinou"
    year: 2022
    usage_count: 268
  - id: hegarty_whelan_2023
    resource: https://mpra.ub.uni-muenchen.de/116925/
    title: "Hegarty & Whelan (2023) — Forecasting Soccer Matches With Betting Odds: A Tale of\
  \ Two Markets (MPRA Paper No. 116925, pp. 1–31, Table 1–7, Figure 1–7)"
    author: "Tadgh Hegarty & Karl Whelan"
    year: 2023
    usage_count: 268
  - id: feng_2017_goals
    resource: https://arxiv.org/abs/1705.00791
    title: "Feng, Polson & Xu (2017) — Premier League Odds and Dynamic Goal Distribution (arXiv:1705.00791v5,\
  \ pp. 1–18, Table 1–2)"
    author: "Guanhao Feng, Nicholas G. Polson & Jianeng Xu"
    year: 2017
  - id: egidi_2018_bayesian_odds
    resource: https://arxiv.org/abs/1802.08848
    title: "Egidi, Pauli & Torelli (2018) — Combining Historical Data and Bookmakers' Odds in\
  \ Modelling Football Scores (arXiv:1802.08848, pp. 1–12, Table 1–3)"
    author: "Leonardo Egidi, Francesco Pauli & Nicola Torelli"
    year: 2018
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macri (2025) — Bayesian Time-Weighted Dynamic Models for Football Match Prediction\
  \ (arXiv:2508.05891, pp. 1–14, Table 1–7)"
    author: "Francesco Macri Demartino, Leonardo Egidi & Nicola Torelli"
    year: 2025
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 脱离两队攻防底牌机械套用“盘深必下盘、盘浅必上盘”
    why: 真正具备两球以上实力差的强队开一球/球半属实盘而非错盘；名气大但攻防破产的伪强队开平半已属名气深开错盘。
    instead: "先对比理论档位与实开档位界定实盘/错盘（参见 [03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)），再结合水位轨迹区分浅盘阻上与浅盘诱上（参见\
  \ [04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md)）。"
  - term: 在平手盘（0.0 full_refund）套用深盘低赔连降必出的逻辑
    why: 均势平手盘打平全额退本走水，无明确正路上盘，单边微降常为散户跟风主客题材所致。
    instead: "按均势盘三端去水概率与主客防守底线配置双选（参见 [08-late-whipsaw-wash](../playbooks/08-late-whipsaw-wash.md)）。"
  - term: 割裂亚盘净胜球差 D 与大小球总进球数 T 的联合奇偶与边界约束
    why: 总进球 T = X+Y 与净胜球差 D = X-Y 必须严格满足 T >= |D| 且 T 与 |D| 奇偶同余，一球深盘配小球卡口会直接锁死净胜1球走水（参见 [06-ou-handicap-divergence](../playbooks/06-ou-handicap-divergence.md)）。
    instead: "执行推演第 3 步与第 7 步的欧亚大三盘联动奇偶锁校验。"
---

# 五大盘口层级做市特征与实盘/错盘分类学

> **唯一真家（SSOT）**：本概念卡是全系统**五大盘口层级分类学（`regime.handicap_tier`）、三类退本结构（`regime.ah_tier_and_refund`）、实盘/错盘（浅盘阻上 vs 浅盘诱上）鉴别以及亚盘-大小球 $(T, D)$ 联合奇偶耦合锁**的唯一权威宿主，完整融合 Levitt (2004)、Constantinou (2022)、Hegarty & Whelan (2023)、Feng et al. (2017)、Egidi et al. (2018) 与 Macri (2025) 的精算机制。

---

## 一、核心理念与做市商精算机理

### 1.1 “先骨架，后演戏”：实盘 vs 错盘的庄散资金博弈

读盘的第一步是**“先骨架，后演戏”**：先根据主流亚盘（澳彩 `1`、皇冠 `3`、平博 `47`）的初盘档位与两队客观攻防底牌，界定本场属于**实盘**（盘口与客观实力差匹配）还是**错盘**（盘口显著深于或浅于客观实力差），并锚定其所处的五大盘口层级[^levitt_2004_bookmaker][^constantinou_2022_ah_1x2]。Feng et al. (2017, Table 1–2, pp. 3–12) 证明场上瞬时进球率 $\lambda_i(t, \Delta S_t)$ 在 75–90 分钟呈指数级跃升且受比分差 $\Delta S_t$ 反馈调制；总进球 $T = X+Y$（大小球）与净胜球差 $D = X-Y$（亚盘 Skellam 分布 $P(D=k) = e^{-(\mu_1+\mu_2)}(\mu_1/\mu_2)^{k/2} I_{|k|}(2\sqrt{\mu_1\mu_2})$）共享同一双变量进球过程并满足 $T \equiv |D| \pmod 2$ 与 $T \ge |D|$（Egidi et al. 2018, pp. 3–7；Macri 2025, pp. 4–10）[^feng_2017_goals][^egidi_2018_bayesian_odds][^macri_2025_dynamic]。不同盘口层级的散户筹码分布与做市商风控重心截然不同。

### 1.2 为什么做市商需要五层盘口与三类退本清算机制？

根据 Levitt (2004, Section II–III, pp. 6–20) 的做市商净赔付极小化原理与 Hegarty & Whelan (2023, Section 2.2 & 4.1, pp. 6, 17–27) 的双市场实证[^levitt_2004_bookmaker][^hegarty_whelan_2023]：
1. **将偏态独赢分布拉平为二元均衡分布（Uniformity Optimization）**：在 1X2 市场中，强弱悬殊比赛的主胜概率高达 $70\% \sim 85\%$，散户资金在热门端形成极度拥挤的筹码洪峰（$w \ge 85\%$）。亚盘通过引入以 $0.25$ 球为刻度的虚拟净胜球让步 $h$，将强弱两队的赢盘赔率优化至 $1.92$（贴水 $0.92$，10%–90% 分位区间为 $[1.77, 2.08]$，Hegarty & Whelan 2023, Figure 1, p. 9）附近；
2. **用四分盘分裂代数（Split-Stake Algebra）精确切割“一球小胜”与“平局”的赔付敞口**：在足球比赛中，平局（$D=0$，占比约 $25\% \sim 28\%$）与强队净胜 1 球（$D=+1$，占比约 $22\% \sim 29\%$）是最高频的两个离散净胜球态。做市商通过整球走水盘（`0.0, -1.0`）、四分上输半盘（`-0.25, -1.25`）、半球生死盘（`-0.5, -1.5`）与四分上赢半盘（`-0.75, -1.75`），在相邻整数净胜球之间架设了**半退本金缓冲带（Half-Refund Buffer）**，从而在不改变盘口整数梯度的前提下，将庄家在 $D=0$ 或 $D=+1$ 处的净赔付敞口精确压缩 $50\%$ 或 $100\%$[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]。

---

## 二、数学模型、定理与核心公式推导

### 2.1 亚盘逐档结算函数与期望净收益通式（Constantinou 2022, Section 2；Hegarty & Whelan 2023, Section 4.1）

设主客队全场进球数为 $(X, Y)$，实际净胜球差为 $D = X - Y \in \mathbb{Z}$。对于任意亚盘让球门槛 $h \in \{0, \pm 0.25, \pm 0.5, \pm 0.75, \pm 1.0, \pm 1.25, \pm 1.5, \pm 1.75, \pm 2.0\}$，定义**让球结算净分差（Settlement Score）**为 $\Delta_{\text{AH}} = D + h$（Constantinou 2022, Section 2, pp. 3–5）[^constantinou_2022_ah_1x2]。
- 若 $h$ 为整数（$h \in \mathbb{Z}$）或半整数（$h \in \mathbb{Z} + 0.5$），单笔 $1$ 单位本金注单在十进制含本赔率 $O_S$（让球上盘）与 $O_W$（受让下盘）下的含本回报函数 $\Pi_S(\Delta_{\text{AH}})$ 为：

$$\Pi_S(\Delta_{\text{AH}}) = \begin{cases} O_S, & \Delta_{\text{AH}} > 0 \quad (\text{Full Win 全赢，净利 } O_S - 1) \\ 1, & \Delta_{\text{AH}} = 0 \quad (\text{Void / Push 走水退本，净利 } 0) \\ 0, & \Delta_{\text{AH}} < 0 \quad (\text{Full Loss 全输，净利 } -1) \end{cases} \tag{1}$$

- 若 $h$ 为四分之一球盘（$h \in \mathbb{Z} \pm 0.25$），根据 Constantinou (2022, Section 2.iii, p. 5) 的**四分盘本金等分公理**，系统自动将 $1$ 单位本金拆分为两笔 $0.5$ 单位的独立子注单，分别落入下界盘 $h_1 = h - 0.25$ 与上界盘 $h_2 = h + 0.25$（其中必有一个为整球盘、一个为半球盘）。因此四分盘的总含本回报函数严格等于两个相邻边界盘回报的算术平均：

$$\Pi_S(D; h) = \frac{1}{2}\Pi_S(D + h - 0.25) + \frac{1}{2}\Pi_S(D + h + 0.25) = \begin{cases} O_S, & D + h \ge +0.75 \quad (\text{Full Win 全赢，净利 } +w_S) \\ \frac{1 + O_S}{2}, & D + h = +0.25 \quad (\text{Half-Win 赢半，净利 } +\frac{1}{2}w_S) \\ \frac{1}{2}, & D + h = -0.25 \quad (\text{Half-Loss 输半，净利 } -0.5) \\ 0, & D + h \le -0.75 \quad (\text{Full Loss 全输，净利 } -1.0) \end{cases} \tag{2}$$

其中 $w_S = O_S - 1$ 为盘中贴水。这产生了亚盘最核心的**非对称风险-收益结构（Asymmetric Risk-Reward Profile）**：
1. **在 `.25` 盘（如 `-0.25` 平半盘、`-1.25` 一球/球半盘）中**：当 $D = 0$（平半盘打平）或 $D = +1$（一球/球半盘恰好赢 1 球）时，$D + h = -0.25$，让球上盘处于**输半（Half-Loss，含本回报 $0.5$）**状态，受让下盘处于**赢半（Half-Win，含本回报 $\frac{1+O_W}{2}$）**状态。根据 Hegarty & Whelan (2023, Equations 24–25, p. 19)，在双边等期望返还率 $\mu$ 下，强队全赢（$D+h \ge +0.75$）的真实概率 $P_{S2}$ 与弱队全赢（$D+h \le -0.75$）的真实概率 $P_W$ 满足非对称偏移：

$$P_{S2} - P_W = \frac{(1 - P_{S1})(O_W - O_S) + P_{S1} O_W}{O_S + O_W} \tag{3}$$

即使双边赔率完全对称（$O_S = O_W = 1.92$），只要半退概率 $P_{S1} > 0$（实证均值 $P_{S1} = 29.26\%$），强队全赢概率 $P_{S2}$ 就比弱队全赢概率 $P_W$ 高出 $\frac{1}{2}P_{S1} \approx 14.63\%$（实证 $42.31\%$ vs $28.43\%$）[^hegarty_whelan_2023]。
2. **在 `.75` 盘（如 `-0.75` 半一盘、`-1.75` 球半/两球盘）中**：当 $D = +1$（半一盘赢 1 球）或 $D = +2$（球半/两球盘赢 2 球）时，$D + h = +0.25$，让球上盘处于**赢半（Half-Win，含本回报 $\frac{1+O_S}{2}$）**状态，受让下盘处于**输半（Half-Loss，含本回报 $0.5$）**状态。由 Hegarty & Whelan (2023, Equations 30–31, p. 19)，全赢概率差反转为：

$$P_{S2} - P_W = \frac{(1 - P_{S1})(O_W - O_S) - P_{S1} O_S}{O_S + O_W} \tag{4}$$

在对称水位下，强队净胜 $\ge 2$ 球全赢穿盘的概率 $P_{S2}$ 反而比弱队不败全赢的概率 $P_W$ 低 $\frac{1}{2}P_{S1} \approx 12.81\%$（实证 $30.42\%$ vs $43.96\%$，半赢率 $P_{S1} = 25.62\%$）。这从数学上严格证明了：**半/一盘（`-0.75`）下强队净胜 $\ge 2$ 球穿盘的基准先验概率仅约 $30.4\%$，远低于散户直觉认为的 $50\%$**！

---

### 2.2 双变量泊松-Skellam 分布与 $(T, D)$ 联合奇偶锁定理（Egidi et al. 2018；Macri 2025；Feng et al. 2017）

设主队全场进球数 $X$ 与客队全场进球数 $Y$ 服从含公共协方差项 $\lambda_0 \ge 0$ 的双变量泊松过程：$X = U_1 + U_0,\ Y = U_2 + U_0$，其中独立分量 $U_1 \sim \text{Poisson}(\mu_1)$、$U_2 \sim \text{Poisson}(\mu_2)$、$U_0 \sim \text{Poisson}(\lambda_0)$（Egidi et al. 2018, Section 2, pp. 3–7；Macri 2025, Section 2, pp. 4–10）[^egidi_2018_bayesian_odds][^macri_2025_dynamic]。
1. **净胜球差 $D = X - Y$ 的 Skellam 边际分布（公共相关项 $\lambda_0$ 精确抵消）**：
   由于 $D = (U_1 + U_0) - (U_2 + U_0) = U_1 - U_2$，公共进攻节奏冲击 $\lambda_0$ 在净胜球差中恒等抵消，$D$ 严格服从以 $(\mu_1, \mu_2)$ 为参数的 **Skellam 分布**：

$$P(D = k) = e^{-(\mu_1 + \mu_2)} \left(\frac{\mu_1}{\mu_2}\right)^{k/2} I_{|k|}\!\left(2\sqrt{\mu_1 \mu_2}\right), \qquad k \in \mathbb{Z} \tag{5}$$

其中 $I_{|k|}(z) = \sum_{m=0}^{\infty} \frac{(z/2)^{2m + |k|}}{m!\,(m + |k|)!}$ 为 $|k|$ 阶第一类修正贝塞尔函数（Modified Bessel Function of the First Kind）。其前两阶矩为：

$$\mathbb{E}[D] = \mu_1 - \mu_2, \qquad \text{Var}(D) = \mu_1 + \mu_2 \tag{6}$$

2. **总进球数 $T = X + Y$ 的分布与 $(T, D)$ 联合雅可比映射（Parity Lock Theorem）**：
   总进球数 $T = U_1 + U_2 + 2U_0$ 的期望与方差为 $\mathbb{E}[T] = \mu_1 + \mu_2 + 2\lambda_0$，$\text{Var}(T) = \mu_1 + \mu_2 + 4\lambda_0$。将主客进球网格 $(X, Y) \in \mathbb{N}_0^2$ 线性变换为大小球与亚盘的联合坐标 $(T, D) = (X+Y, X-Y)$，逆变换为：

$$X = \frac{T + D}{2}, \qquad Y = \frac{T - D}{2} \tag{7}$$

由于 $X, Y$ 必须是非负整数（$X, Y \in \{0, 1, 2, \dots\}$），任意合法的比赛终场状态 $(T, D)$ 必须同时满足**两条刚性数论与几何边界约束（Joint $(T, D)$ Parity & Cone Lock）**[^egidi_2018_bayesian_odds][^feng_2017_goals]：

$$\begin{cases}
\text{锥形下界锁（Cone Bound）：} & T \ge |D| \iff -T \le D \le T \\
\text{奇偶同余锁（Parity Lock）：} & T \equiv |D| \pmod 2 \iff T + D \text{ 为偶数}
\end{cases} \tag{8}$$

因此，给定任意总进球数 $T$ 与净胜球差 $D$ 的联合点概率为：

$$P(T = t, D = d) = \begin{cases} P\!\left(X = \frac{t+d}{2},\; Y = \frac{t-d}{2}\right), & \text{若 } t \ge |d| \text{ 且 } t \equiv |d| \pmod 2 \\ 0, & \text{否则（物理不可能状态，概率严格为 } 0\text{）} \end{cases} \tag{9}$$

**定理 3（亚盘让球档位与大小球盘口的联合奇偶锁死效应）**：
- **偶净胜球态（$D \in \{0, \pm 2, \pm 4\}$）只能由偶总进球数（$T \in \{0, 2, 4, 6\}$）产生**：例如平局 $D = 0$ 只能对应 $0\text{-}0\ (T=0)$、$1\text{-}1\ (T=2)$、$2\text{-}2\ (T=4)$；强队净胜 2 球穿盘 $D = +2$ 只能对应 $2\text{-}0\ (T=2)$、$3\text{-}1\ (T=4)$、$4\text{-}2\ (T=6)$（绝不可能出现 $T=1$ 或 $T=3$ 的净胜 2 球）；
- **奇净胜球态（$D \in \{\pm 1, \pm 3\}$）只能由奇总进球数（$T \in \{1, 3, 5\}$）产生**：例如强队恰好净胜 1 球 $D = +1$ 只能对应 $1\text{-}0\ (T=1)$、$2\text{-}1\ (T=3)$、$3\text{-}2\ (T=5)$。
- **精算推论**：当亚盘开出一球（`-1.0`）或半/一（`-0.75`）深盘，但大小球盘口被死死压制在 `2.0 / 2.25` 小球低水（即做市商判定 $T \le 2$ 的概率极高）时，一旦主队丢 1 球（$Y \ge 1$），若要净胜 $\ge 2$ 球穿盘（$D \ge +2$），由式（8）必有 $T = D + 2Y \ge 2 + 2 = 4$ 球（直接击穿小球防线）！因此在 `T <= 2` 的小球封顶约束下，主队赢球的唯一高发路径被压缩为 $1\text{-}0\ (T=1, D=+1)$ 或 $2\text{-}0\ (T=2, D=+2)$，一球小胜走水/赢半的概率 $P(D=+1 \mid T \le 2)$ 急剧膨胀（参见 [06-ou-handicap-divergence](../playbooks/06-ou-handicap-divergence.md)）。

3. **比赛末段非齐次状态依赖进球强度（Feng, Polson & Xu 2017, Section 2–4, pp. 3–12）**[^feng_2017_goals]：
   设时刻 $t \in [0, 90]$ 时的实时净胜球差为 $\Delta S_t = X_t - Y_t$。主客队的瞬时进球强度 $\lambda_i(t, \Delta S_t)$ 并非齐次常数，而是满足状态调制方程：

$$\lambda_i(t, \Delta S_t) = \lambda_{i,0}(t) \cdot \exp\left(\gamma_i(\Delta S_t) + \eta_i \cdot \mathbb{I}(t \in [75, 90])\right) \tag{10}$$

当强队在 $t = 75$ 分钟仅以 $1\text{-}0$（$\Delta S_t = +1$）领先时，若当场为半球盘（`-0.5`），强队已满足赢盘条件且领先收缩（$\gamma_H(+1) < 0$），倾向于守住 1 球小胜；而在 `75–90` 分钟落后方倾巢而出导致绝杀/扳平的边际进球率跃升约 $1.6 \sim 2.0$ 倍，直接决定了 `-0.75 / -1.0` 盘口在末段是从 $D=+1$（走水/赢半）跃迁至 $D=+2$（反击穿盘）还是坍缩回 $D=0$（被绝平爆冷）。

---

### 2.3 做市商档位选择与错盘（诱上/阻上）的净赔付极小化模型（Levitt 2004）

设散户在看到盘口门槛 $h$ 与上盘贴水 $w_S = O_S - 1$ 后，涌入上盘的注额占比为 $s(h, w_S) \in [0, 1]$，总注额为 $V$。做市商在强队穿盘（状态 $S_2$，概率 $p_2$）、强队恰好净胜 1 球或打平（边际状态 $S_1$，概率 $p_1$，含本退还比例为 $\rho_S(h) \in \{0, 0.5, 1, \frac{1+O_S}{2}\}$）与弱队赢盘（状态 $W$，概率 $p_W$）三个状态下的净现金流（庄家利润 $\Pi_{\text{book}}$）分别为[^levitt_2004_bookmaker]：

$$\begin{aligned}
\Pi_{\text{book}}(S_2) &= V \cdot \left[1 - s(h, w_S) \cdot O_S\right] \\
\Pi_{\text{book}}(S_1) &= V \cdot \left[1 - s(h, w_S) \cdot \rho_S(h) - \big(1 - s(h, w_S)\big) \cdot \rho_W(h)\right] \\
\Pi_{\text{book}}(W) &= V \cdot \left[1 - \big(1 - s(h, w_S)\big) \cdot O_W\right]
\end{aligned} \tag{11}$$

由此立即推导出**错盘（浅盘诱上 vs 浅盘阻上）的精算判别式**：
- **浅盘诱上（False Shallow Bait）**：当做市商掌握内部信息知晓强队真实穿盘率 $p_2$ 极低（真实不胜率 $p_W$ 极高），但散户因强队名气依然重注强队时，若开深盘（如 `-1.0`）会吓退部分散户；做市商故意**降档浅开（如仅开 `-0.5` 或 `-0.25`）并搭配中低水（$w_S \le 0.85$）**，使散户误以为“门槛极低且水位安全”，将上盘注码占比 $s(h, w_S)$ 推高至 $\ge 80\%$，最终在状态 $W$（下盘打出）下实现 $\Pi_{\text{book}}(W) = V[1 - (1-s)O_W] \gg 0$ 的最大化通杀收割！
- **浅盘阻上（Shallow High-Water Resistance）**：当强队真实胜率 $p_2$ 极高（正路必出），做市商为防止 $\Pi_{\text{book}}(S_2) = V[1 - s \cdot O_S] \ll 0$ 穿仓，必须压低上盘筹码占比 $s(h, w_S)$。此时做市商稳守让球门槛不退，但长期挂出**高水/满水（$w_S \in [0.98, 1.06]$）**，利用散户“怕高水爆冷”的心理将资金驱赶至受让端（降低 $s$），在开赛前最后窗口再迅速降水锁死赔付。

---

## 三、实证数据表与图表视觉规律转写（Tables & Figures）

### 3.1 五大盘口层级做市指纹总表（SSOT 核心分类表）

| 盘口层级 | 亚盘区间 | 散户心理与注码偏度 | 做市商核心风控重心 | 典型衍生战法映射 |
| :--- | :---: | :--- | :--- | :--- |
| **1. 深盘局** | $\le -1.0$（一球及以上） | 散户盲信豪门大胜穿盘，独赢低赔端筹码高度拥挤 | 严格区分“超低水真防穿盘”与“升盘满水高位派发 / 小球卡口锁 1 球小胜” | [06-ou-handicap-divergence](../playbooks/06-ou-handicap-divergence.md)、[07-false-favorite-trap](../playbooks/07-false-favorite-trap.md)、[11-deep-water-resistance](../playbooks/11-deep-water-resistance.md) |
| **2. 中盘生死/四分盘** | `-0.5`（半球）至 `-0.75`（半/一） | 半球为生死关口（赢球全赢、打平全输）；半一提供净胜 1 球赢半缓冲 | 核查欧指是否折合一球却卡死半一超低水拒不升盘（浅盘诱上），或半一高水实防净胜 1 球（让平） | [03-price-over-handicap](../playbooks/03-price-over-handicap.md)、[04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md) |
| **3. 浅盘平半局** | `-0.25`（平手/半球） | 散户贪图“打平只输半”的便宜涌入让球方，或厌恶平局分流两头 | 双态分流：① 五巨头压平赔 $\le 3.35$ 锁平通吃上盘半数本金；② 受让方去水胜率领跑且暴砸时防受让方独赢 | [05-draw-compression-lock](../playbooks/05-draw-compression-lock.md)、[10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md) |
| **4. 均势平手局** | `0.0`（平手盘） | 无明确正路上盘，散户受主客场与近期连胜/连败题材左右 | 严禁套用“低赔热门连降必出”；平局点概率未破 $45\%$ 前双选优先保留主场或低水防守端不败 | [02-reverse-inducement](../playbooks/02-reverse-inducement.md)、[08-late-whipsaw-wash](../playbooks/08-late-whipsaw-wash.md) |
| **5. 客让/强让反客为主局** | 客让 `-0.25` 及以上 | 散户受主队主场声势或客队历史低胜率误导，不敢信客队让球 | 弱旅或客队逆势跨档让球且临盘压低水，往往代表持久信息位移（真防客胜）；若客场名气队升盘挂满水且欧指反弹则为派发 | [04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md)、[07-false-favorite-trap](../playbooks/07-false-favorite-trap.md) |

---

### 3.2 错盘辨析：浅盘阻上 vs 浅盘诱上核心鉴别矩阵

当基本面强势方开出的亚盘显著浅于理论档位（例如排名、近况、主客场全面碾压，理论应让半/一或一球，实际仅开半球或平半）时，必须结合**盘变与水位轨迹**区分阻上与诱上：

| 鉴别维度 | 浅盘诱上（False Shallow Bait） | 浅盘阻上（Shallow High-Water Resistance） |
| :--- | :--- | :--- |
| **盘口轨迹** | 初盘偏浅，后市**始终维持浅盘拒不升档**（或从深盘退回浅盘定格） | 初盘偏浅或正常，后市顶住压力稳守门槛 |
| **水位特征** | 让球方给**中低水甚至超低水（$\le 0.85$）**，让散户觉得“门槛低且稳赚” | 让球方长期挂**高水（$0.98 \sim 1.06$）**制造“赢盘太难、随时爆冷”的恐慌 |
| **欧亚联动** | 欧指单边压低主胜配合造热，但平博亚盘拒绝升盘承担净胜球风险 | 平博与主流欧指去水胜率稳固，大小球与进攻底牌支撑 |
| **真实底牌** | **让球方不胜（平局或受让方爆冷）** | **让球方顺利胜出（高水阻挡散户跟风成功）** |

---

### 3.3 全量 9 档亚盘（`0.0` 至 `-2.0`）逐档赔付、退本与庄家净现金流精算矩阵（Constantinou 2022 Table 1–3；Hegarty & Whelan 2023 Section 4.1）

设上盘（让球优势方 $S$）十进制赔率为 $O_S = 1 + w_S$，下盘（受让弱势方 $W$）十进制赔率为 $O_W = 1 + w_W$，单笔注额为 $1$ 单位本金。下表完整给出从 `0.0` 到 `-2.0` 共 9 个标准档位在各净胜球差 $D = G_S - G_W$ 下的**上盘含本回报 / 下盘含本回报 / 退本分类标签**（契约卡 `regime.ah_tier_and_refund`）：

| 亚盘档位 $h$ | 契约退本标签 | 子盘拆分结构 | $D \le -1$（强队输球） | $D = 0$（双方打平） | $D = +1$（强队净胜 1 球） | $D = +2$（强队净胜 2 球） | $D \ge +3$（强队净胜 $\ge 3$ 球） |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`0.0`（平手）** | `full_refund` | 整球单盘 `0` | 上 `0` / 下 `$O_W$`（下全赢） | **上 `1.0` / 下 `1.0`（全退走水 Void）** | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-0.25`（平/半）** | `half_refund` | `0.5 @ 0.0` + `0.5 @ -0.5` | 上 `0` / 下 `$O_W$`（下全赢） | **上 `0.5`（输半）/ 下 `$\frac{1+O_W}{2}$`（赢半）** | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-0.5`（半球）** | `no_refund` | 半球生死单盘 `-0.5` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-0.75`（半/一）** | `half_refund` | `0.5 @ -0.5` + `0.5 @ -1.0` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | **上 `$\frac{1+O_S}{2}$`（赢半）/ 下 `0.5`（输半）** | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-1.0`（一球）** | `full_refund` | 整球单盘 `-1.0` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | **上 `1.0` / 下 `1.0`（全退走水 Void）** | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-1.25`（一/球半）** | `half_refund` | `0.5 @ -1.0` + `0.5 @ -1.5` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | **上 `0.5`（输半）/ 下 `$\frac{1+O_W}{2}$`（赢半）** | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-1.5`（球半）** | `no_refund` | 半球生死单盘 `-1.5` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-1.75`（球半/两）** | `half_refund` | `0.5 @ -1.5` + `0.5 @ -2.0` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | **上 `$\frac{1+O_S}{2}$`（赢半）/ 下 `0.5`（输半）** | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-2.0`（两球）** | `full_refund` | 整球单盘 `-2.0` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | **上 `1.0` / 下 `1.0`（全退走水 Void）** | 上 `$O_S$` / 下 `0`（上全赢） |

---

### 3.4 亚盘盘型经验频率、退本率与主客/强弱亏损率实证表（Hegarty & Whelan 2023 Tables 3, 4, 6, 7）

Hegarty & Whelan (2023, pp. 15, 21, 27–28) 对欧洲 22 个联赛 84,230 场比赛（168,460 笔亚盘注单）按盘型尾数的完整统计拆解如下[^hegarty_whelan_2023]：

| 亚盘盘型类别（Handicap Category） | 样本场次 $N$ | 占总场次比例 | 强队全赢率 $P_{S2}$（预测 / 实际） | 弱队全赢率 $P_W$（预测 / 实际） | 走水或半退发生率 $P_{S1}$ | WLS 走水率相对整数盘系数（Table 4） | 对应 1X2 vs AH 强弱亏损率对比（Table 3 & 7） |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **平手盘（`h = 0.0` 子集）** | 14,320 | **17.00%** | 纳入整数盘统计 | 纳入整数盘统计 | 约 $28.3\%$（平局全退） | 基准组（Integer Baseline） | 1X2 平局注单平均亏损 **$7.96\%$** |
| **非零整数盘（`h = ±1.0, ±2.0`）** | 9,410 | **11.17%** | 纳入整数盘统计 | 纳入整数盘统计 | 约 $28.3\%$（净胜 $k$ 球全退） | 基准组（Integer Baseline） | — |
| **整数走水盘合计（Integer Total）** | **23,730** | **28.17%** | **$35.85\%$ / $35.50\%$** | **$35.82\%$ / $36.17\%$** | **$28.33\%$（全额退本）** | $0.0000$（Baseline） | 强弱全赢概率严格对称（$\approx 35.8\%$） |
| **`.25` 上输半盘（`±0.25, ±1.25`）** | **29,250** | **34.73%** | **$42.31\%$ / $42.24\%$** | **$28.43\%$ / $28.50\%$** | **$29.26\%$（上输半/下赢半）** | **`+0.00884* (0.00400)`** | 市场第一大主力盘型（占 $34.73\%$）；半退率最高 |
| **`.50` 生死盘（`±0.50, ±1.50`）** | **20,762** | **24.65%** | **$49.46\%$ / $48.89\%$** | **$50.54\%$ / $51.11\%$** | **$0.00\%$（无走水）** | 不适用（无退本状态） | 强弱胜率紧贴 $50\%\text{-}50\%$ 生死线 |
| **`.75` 上赢半盘（`±0.75, ±1.75`）** | **10,488** | **12.45%** | **$30.42\%$ / $30.31\%$** | **$43.96\%$ / $44.07\%$** | **$25.62\%$（上赢半/下输半）** | **`-0.0260*** (0.00521)`** | 强队净胜 $\ge 2$ 球全赢率仅 $30.31\%$；半赢率 $25.62\%$ |
| **全样本总计（All AH Matches）** | **84,230** | **100.00%** | — | — | 含退本盘共 $63,468$ 场（$75.35\%$） | 赔率系数 $0.0316 / 0.0235$ 不显著 | AH 强队亏 $4.17\%$ vs 弱队亏 **$3.28\%$**（1X2 强亏 $6.84\%$ vs 弱亏 **$8.70\%$**） |

> **关键做市商洞察**：在全部 84,230 场欧洲联赛中，**`.25` 结尾的四分盘（主为 `-0.25` 平半盘）占比高达 $34.73\%$（29,250 场），居所有盘型之首**；且高达 **$75.35\%$（63,468 场）**的比赛落在含有退本/半退缓冲机制的盘口（Integer、`.25`、`.75`）上，仅有 $24.65\%$ 落在纯粹二元生死的 `.5` 半球盘上。这印证了做市商极度依赖退本缓冲带来精细调节净赔付。

---

### 3.5 亚盘净胜球差 $D$ 与大小球总进球数 $T$ 联合奇偶锁（Joint $(T, D)$ Parity Lock）完全映射矩阵

依据 §2.2 式（7）–（9）的 $T \ge |D|$ 与 $T \equiv |D| \pmod 2$ 定理，下表给出常见总进球数 $T \in \{0, 1, 2, 3, 4, 5\}$ 与净胜球差 $D \in \{-2, -1, 0, +1, +2, +3\}$ 的唯一合法比分 $(X:Y)$、禁止格（`∅` 概率严格为 $0$）及三盘联动结算含义：

| 总进球数 $T = X+Y$ | 大小球 `2.5` 结算 | $D = -2$（客净胜 2） | $D = -1$（客净胜 1） | $D = 0$（双方打平） | $D = +1$（主净胜 1：`-1` 走水 / `-0.75` 赢半） | $D = +2$（主净胜 2：`-1/-1.25/-1.5` 穿盘） | $D = +3$（主净胜 3：深盘大穿） |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`T = 0`（0 球）** | **Under 小球** | `∅`（违反 $T \ge \lvert D \rvert$） | `∅`（违反 $T \ge \lvert D \rvert$） | **`0:0`**（偶同余合法） | `∅`（违反 $T \ge \lvert D \rvert$） | `∅`（违反 $T \ge \lvert D \rvert$） | `∅`（违反 $T \ge \lvert D \rvert$） |
| **`T = 1`（1 球）** | **Under 小球** | `∅`（违反 $T \ge \lvert D \rvert$） | **`0:1`**（奇同余合法） | `∅`（奇偶冲突） | **`1:0`**（奇同余合法：小球一球小胜核心解） | `∅`（违反 $T \ge \lvert D \rvert$） | `∅`（违反 $T \ge \lvert D \rvert$） |
| **`T = 2`（2 球）** | **Under 小球** | **`0:2`**（偶同余合法） | `∅`（奇偶冲突） | **`1:1`**（偶同余合法） | `∅`（奇偶冲突：$T=2$ 绝无可能净胜 1 球） | **`2:0`**（偶同余合法：小球穿盘唯一解） | `∅`（违反 $T \ge \lvert D \rvert$） |
| **`T = 3`（3 球）** | **Over 大球** | `∅`（奇偶冲突） | **`1:2`**（奇同余合法） | `∅`（奇偶冲突） | **`2:1`**（奇同余合法：大球一球小胜卡口解） | `∅`（奇偶冲突：$T=3$ 绝无可能净胜 2 球） | **`3:0`**（奇同余合法） |
| **`T = 4`（4 球）** | **Over 大球** | **`1:3`**（偶同余合法） | `∅`（奇偶冲突） | **`2:2`**（偶同余合法） | `∅`（奇偶冲突） | **`3:1`**（偶同余合法：主丢球后穿盘最低门槛） | `∅`（奇偶冲突） |
| **`T = 5`（5 球）** | **Over 大球** | `∅`（奇偶冲突） | **`2:3`**（奇同余合法） | `∅`（奇偶冲突） | **`3:2`**（奇同余合法） | `∅`（奇偶冲突） | **`4:1`**（奇同余合法） |

---

### 3.6 Constantinou (2022) 23 级实力评级差（RDL）向期望净胜球与亚盘档位的物理映射转写（Figure 3 & Figure 4，pp. 14, 17）

结合 Constantinou (2022) Figure 3（p. 14）与 Figure 4（p. 17）的实证坐标，将先验评级差层级 $RDL \in \{1, \dots, 23\}$ 与期望净胜球 $\mathbb{E}[GD]$、控球率 $P$、射正差 $\Delta ST$ 及对应理论亚盘档位转写如下：

| 评级差层级分组（RDL Regime） | 先验评级差区间 $RD = R_{XH}^{t-1} - R_{YA}^{t-1}$ | 主队期望控球率 $P$（Fig. 4a） | 主客射正差 $\Delta ST$（Fig. 4c） | 期望净胜球 $\mathbb{E}[GD]$（Fig. 3 & 4d） | 对应本系统五大盘口层级与理论亚盘锚 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`RDL 1 ~ 3`（主队极强统治级）** | $RD \in [1.765, +\infty)$ | $60\% \sim 65\%$ | $+4.8 \sim +6.5$ 次 | **$+1.75 \sim +2.18$ 球** | **第 1 层：深盘局**（球半 `-1.5` 至两球 `-2.0`） |
| **`RDL 4 ~ 6`（主队明显强队）** | $RD \in [1.270, 1.765)$ | $56\% \sim 60\%$ | $+3.2 \sim +4.8$ 次 | **$+1.10 \sim +1.70$ 球** | **第 1 层：深盘局**（一球 `-1.0` 至一球/球半 `-1.25`） |
| **`RDL 7 ~ 10`（主队中盘优势）** | $RD \in [0.610, 1.270)$ | $52\% \sim 56\%$ | $+1.8 \sim +3.2$ 次 | **$+0.55 \sim +1.05$ 球** | **第 2 层：中盘生死/四分局**（半球 `-0.5` 至半/一 `-0.75`） |
| **`RDL 11 ~ 13`（主队微弱主场优势）** | $RD \in [0.115, 0.610)$ | $49\% \sim 52\%$ | $+0.6 \sim +1.8$ 次 | **$+0.20 \sim +0.50$ 球** | **第 3 层：浅盘平半局**（平/半 `-0.25`） |
| **`RDL 14 ~ 15`（主客实力均势对冲）** | $RD \in [-0.215, 0.115)$ | $47\% \sim 49\%$ | $-0.3 \sim +0.6$ 次 | **$-0.10 \sim +0.18$ 球** | **第 4 层：均势平手局**（平手盘 `0.0`） |
| **`RDL 16 ~ 19`（客队反客为主浅中让）** | $RD \in [-0.875, -0.215)$ | $42\% \sim 47\%$ | $-2.5 \sim -0.3$ 次 | **$-0.75 \sim -0.15$ 球** | **第 5 层：客让局**（客让平/半 `+0.25` 至客让半/一 `+0.75`） |
| **`RDL 20 ~ 23`（客队豪门深盘强让）** | $RD \in (-\infty, -0.875)$ | $35\% \sim 42\%$ | $-5.0 \sim -2.5$ 次 | **$-1.38 \sim -0.80$ 球** | **第 5 层：客让深盘局**（客让一球 `+1.0` 至球半 `+1.5`） |

---

## 四、十步推演与赛后复盘执行落点

### 4.1 十步推演中的档位定性与三盘耦合审计

1. **第 1 步（亚盘初盘骨架与实盘/错盘定性）**：
   - 对照两队基本面实力差（§3.6 RDL 期望净胜球映射）与 [03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md) 的 7 级折算标尺，先判定初盘属于五大盘口层级中的哪一层（写入契约卡 `regime.handicap_tier`），以及退本属性属于 `full_refund`、`half_refund` 还是 `no_refund`（写入 `regime.ah_tier_and_refund`）；
   - 若基本面强队开盘显著浅于理论档位，立即启动 §3.2 **浅盘阻上 vs 浅盘诱上**四维矩阵审查：拒绝升档且挂 $\le 0.85$ 超低水顺滑吸筹者定性为**浅盘诱上**；稳守门槛且挂 $0.98 \sim 1.06$ 高水阻截并在临盘回落者定性为**浅盘阻上**。
2. **第 3 步 & 第 7 步（大小球与亚盘 $(T, D)$ 联合奇偶锁审计）**：
   - 对照 §3.5 联合奇偶锁矩阵，检查亚盘让球门槛 $h$ 与大小球盘口 $T$ 是否存在结构性卡口。凡深盘（`-1.0 / -1.25`）伴随大小球退盘或高水卡死在 `2.25 / 2.5`、且客队具备破门能力（$Y \ge 1$ 概率高）时，由于客队进 1 球后主队穿盘必须打入 $\ge 3$ 球（总进球 $T \ge 4$），小球约束直接锁死主队最多一球小胜（$2\text{-}1$，对应 $D=+1$ 让平）或平局（$1\text{-}1$，对应 $D=0$），触发 [06-ou-handicap-divergence](../playbooks/06-ou-handicap-divergence.md)。
3. **第 8 步 & 第 9 步（三端落槌与让球玩法校准）**：
   - 在半/一盘（`-0.75`）与一球盘（`-1.0`）中，牢记 Hegarty & Whelan (2023) Table 6 的实证基准：`.75` 盘强队净胜 $\ge 2$ 球全赢穿盘率仅 $30.31\%$，恰好净胜 1 球（赢半）占 $25.62\%$；因此除非大小球大球低水共振且亚盘超低水真防穿盘，否则严禁盲目单挑让胜穿盘，必须重点防范净胜 1 球（让平）或下盘受让爆冷。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

- **禁止脱离基本面空谈深浅**：真正具备两球以上碾压实力的榜首强队开出一球/球半属于**实盘**而非深盘错盘；名气大但攻防破产的伪强队开出平半已属**名气深开错盘**。
- **禁止单凭一瞬间的水位定冷热**：必须将【盘位 + 水位 + 时间序列（$t_0 \to t_{\text{ext}} \to t_{\text{latest}}$）+ 22 家机构共识度】四维联审，单截面的 0.80 水或 1.05 水不能单独作为拍板依据。
- **禁止在均势平手盘（`0.0`）硬套上盘模版**：Hegarty & Whelan (2023) Table 6 证明整数盘强弱全赢概率完全对称（$35.50\%$ vs $36.17\%$，平局走水 $28.33\%$），平手盘不存在天然正路上盘，严禁套用深盘“低赔连降必出”逻辑。
- **关联概念与战法**：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)、[02-odds-timeseries-dynamics](02-odds-timeseries-dynamics.md)、[03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)、[05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)、[03-price-over-handicap](../playbooks/03-price-over-handicap.md)、[04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md)、[05-draw-compression-lock](../playbooks/05-draw-compression-lock.md)、[06-ou-handicap-divergence](../playbooks/06-ou-handicap-divergence.md)、[07-false-favorite-trap](../playbooks/07-false-favorite-trap.md)、[08-late-whipsaw-wash](../playbooks/08-late-whipsaw-wash.md)、[11-deep-water-resistance](../playbooks/11-deep-water-resistance.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^levitt_2004_bookmaker]: Levitt (2004), *Why Are Gambling Markets Organised So Differently from Financial Markets?*, NBER Working Paper w9422 (Economic Journal 114(495), pp. 223–246), Section II–III & Table I–VI, pp. 6–20: "By setting handicap thresholds and prices strategically against predictable public wagering concentrations, bookmakers minimize worst-case payout exposure while maximizing expected profit."
[^constantinou_2022_ah_1x2]: Constantinou (2022), *Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks*, arXiv:2103.11231, Section 2–3 & Table 1–15, pp. 3–17: "Whole-goal handicaps provide a full stake refund (push) on a tied handicap margin, whereas half-goal handicaps eliminate draws entirely and quarter-goal handicaps split stakes across both regimes... Specifically, traditional AH introduces a goal deficit to the team more likely to win before kick-off."
[^hegarty_whelan_2023]: Hegarty & Whelan (2023), *Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets*, MPRA Paper No. 116925, Section 2.2 & Section 4.1–4.5, Equations (9)–(34) & Table 1–7, pp. 6, 17–28: "Our calculated probabilities based on the Asian Handicap odds predict that for handicaps ending in .25, the bet on the strong team will earn a full payout 42% of the time and the bet on the weak team will earn a full payout 28% of the time, while for handicaps ending in .75, the bet on the strong team earns a full payout 30% of the time and the weak team earns a full payout 44% of the time." (p. 25).
[^feng_2017_goals]: Feng, Polson & Xu (2017), *Dynamic goal scoring processes and Premier League betting market efficiency*, arXiv:1705.00791v5, Section 2–4 & Table 1–2, pp. 3–12: "Goal arrivals follow a non-homogeneous time- and state-dependent Poisson process where scoring intensity accelerates sharply in the final 15 minutes and depends non-linearly on the current goal differential $\Delta S_t$, coupling total-goals (Over/Under) and goal-difference (Asian Handicap) distributions."
[^egidi_2018_bayesian_odds]: Egidi, Pauli & Torelli (2018), *Combining historical data and bookmakers' odds in modelling football scores*, arXiv:1802.08848, Section 2–3, pp. 3–7: "Jointly modeling home and away goal counts $(X, Y)$ links the marginal distribution of total goals $X+Y$ directly to the Skellam-type distribution of goal difference $X-Y$."
[^macri_2025_dynamic]: Macri (2025), *Bayesian Time-Weighted Dynamic Models for Football Match Prediction*, arXiv:2508.05891, Section 2–3 & Table 1–7, pp. 4–10: "Bivariate dynamic Poisson intensities govern both the 1X2 outcome probabilities and the implied Over/Under goal thresholds as kick-off approaches."
