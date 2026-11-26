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
  by: "antigravity/ce-work"
  at: "2026-11-26T11:50:00Z"
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER w9422)"
    x-authors: "Steven D. Levitt"
    year: 2004
    usage_count: 268
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2003.09384
    title: "Constantinou (2022) — Investigating the Efficiency of the Asian Handicap Football\
  \ Betting Market with Ratings and Bayesian Networks (arXiv:2003.09384, pp. 1–30,\
  \ Table 1–15, Table A1–A2)"
    x-authors: "Anthony C. Constantinou"
    year: 2022
    usage_count: 268
  - id: hegarty_whelan_2023
    resource: https://mpra.ub.uni-muenchen.de/116925/
    title: "Hegarty & Whelan (2023) — Forecasting Soccer Matches With Betting Odds: A Tale of\
  \ Two Markets (MPRA Paper No. 116925, pp. 1–31, Table 1–7, Figure 1–7)"
    x-authors: "Tadgh Hegarty & Karl Whelan"
    year: 2023
    usage_count: 268
  - id: feng_2017_goals
    resource: https://arxiv.org/abs/1604.03614v5
    title: "Feng, Polson & Xu — The Market for English Premier League (EPL) Odds (arXiv:1604.03614v5)"
    x-authors: "Guanhao Feng, Nicholas Polson & Jianeng Xu"
    year: 2017
  - id: egidi_2018_bayesian_odds
    resource: https://arxiv.org/abs/1802.08848
    title: "Egidi, Pauli & Torelli (2018) — Combining Historical Data and Bookmakers' Odds in\
  \ Modelling Football Scores (arXiv:1802.08848, pp. 1–12, Table 1–3)"
    x-authors: "Leonardo Egidi, Francesco Pauli & Nicola Torelli"
    year: 2018
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macrì Demartino, Egidi & Torelli — Bayesian weighted discrete-time dynamic models for association football prediction (arXiv:2508.05891)"
    x-authors: "Roberto Macrì-Demartino, Leonardo Egidi & Nicola Torelli"
    year: 2025
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 脱离两队攻防底牌机械套用“盘深必下盘、盘浅必上盘”
    why: 【本地策略】实开档位须与预期门槛及全周期水位互证，单个初盘档位不足以定性。
    instead: "先对比理论档位与实开档位界定实盘/错盘（参见 [asian-handicap-euro-mapping](asian-handicap-euro-mapping.md)），再结合水位轨迹区分浅盘阻上与浅盘诱上（参见\
  \ [tiered-defense-mismatch](../playbooks/tiered-defense-mismatch.md)）。"
  - term: 在平手盘（0.0 全退本）套用深盘低赔连降必出的逻辑
    why: 平手盘比分打平时双方全退本。
    instead: "按均势盘三端去水概率与主客防守底线配置双选（参见 [late-whipsaw-wash](../playbooks/late-whipsaw-wash.md)）。"
  - term: 割裂亚盘净胜球差 D 与大小球总进球数 T 的联合奇偶与边界约束
    why: 总进球 T 与净胜球差 D 满足 T >= |D| 且同奇偶。大小球盘口本身不设得分上限。
    instead: "执行推演第 3 步与第 7 步的欧亚大三盘联动奇偶锁校验。"
---

# 五大盘口层级做市特征与实盘/错盘分类学

> **【本地策略】** 本卡统一 `盘口层级`、`退本结构` 与实盘、错盘判读。盘口分类与阈值是本地工具，结算代数与样本频率另附原典。

---

## 一、核心理念与做市商精算机理

### 1.1 “先骨架，后演戏”：实盘 vs 错盘的庄散资金博弈

**【本地策略】** 先记录同一时点的主流机构盘口与水位，用攻防和已知信息估计方向，再核对初终盘和大小球。筹码集中与主动引流属于待验证假设。

### 1.2 五层盘口与三类退本机制

五层盘口用于本系统分流。Constantinou 第 4–5 页与 Hegarty & Whelan 第 17–19 页说明整球、半球和四分盘的结算。四分盘将本金对半分到相邻的整球与半球。[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]

---

## 二、数学模型、定理与核心公式推导

### 2.1 亚盘逐档结算函数与期望净收益通式（Constantinou 2022, Section 2；Hegarty & Whelan 2023, Section 4.1）

令 $S$ 表示当前计算回报的投注侧，$W$ 为对手，$D_S=G_S-G_W$ 为从该侧视角计算的净胜球差，$h_S$ 为施加在该侧的带符号让球值（让球记负、受让记正），$\Delta_S=D_S+h_S$。因此客队为让球方时，$D_S=G_{客}-G_{主}$；此处不把主减客的定义套用于客让盘。对手侧相应定义 $D_W=-D_S$、$h_W=-h_S$。下列单注回报以 $\Delta_S$ 判断；后文强弱概率记号中的 $S/W$ 分别指强方和弱方。Constantinou 的结算分差示例见 PDF 第 4 页。[^constantinou_2022_ah_1x2]
- 若 $h_S$ 为整数（$h_S \in \mathbb{Z}$）或半整数（$h_S \in \mathbb{Z} + 0.5$），单笔 $1$ 单位本金注单在十进制含本赔率 $O_S$ 下的含本回报函数 $\Pi_S(\Delta_S)$ 为：

$$\Pi_S(\Delta_S) = \begin{cases} O_S, & \Delta_S > 0 \quad (\text{Full Win 全赢，净利 } O_S - 1) \\ 1, & \Delta_S = 0 \quad (\text{Void / Push 走水退本，净利 } 0) \\ 0, & \Delta_S < 0 \quad (\text{Full Loss 全输，净利 } -1) \end{cases} \tag{1}$$

- 若 $h_S$ 为四分之一球盘（$h_S \in \mathbb{Z} \pm 0.25$），将 $1$ 单位本金拆分为两笔 $0.5$ 单位、分别落在 $h_{S,1}=h_S-0.25$ 与 $h_{S,2}=h_S+0.25$ 的子注单。式（2）采用 Hegarty & Whelan 在 PDF 第 18–19 页式（21）–（31）的报价口径：两个半注均按四分盘的同一个报价 $O_S$ 计算回报。Constantinou PDF 第 4 页另举四分盘拆成两个相邻盘口、并分别使用不同赔率的示例；该示例是不同报价口径，不用于推导式（2）。[^hegarty_whelan_2023][^constantinou_2022_ah_1x2]

$$\Pi_S(D_S; h_S) = \frac{1}{2}\Pi_S(D_S + h_S - 0.25) + \frac{1}{2}\Pi_S(D_S + h_S + 0.25) = \begin{cases} O_S, & \Delta_S \ge +0.75 \quad (\text{Full Win 全赢，净利 } +w_S) \\ \frac{1 + O_S}{2}, & \Delta_S = +0.25 \quad (\text{Half-Win 赢半，净利 } +\frac{1}{2}w_S) \\ \frac{1}{2}, & \Delta_S = -0.25 \quad (\text{Half-Loss 输半，净利 } -0.5) \\ 0, & \Delta_S \le -0.75 \quad (\text{Full Loss 全输，净利 } -1.0) \end{cases} \tag{2}$$

其中 $w_S=O_S-1$ 为净利对应的赔率差。式（2）是结算代数，不预设胜率。它产生的半赢、半输取决于同一让球侧的 $\Delta_S$：
1. **`.25` 盘**：在让球方 $h_S=-0.25$ 或 $-1.25$ 时，$D_S=0$ 或 $+1$ 分别使 $\Delta_S=-0.25$，即让球方输半、受让方赢半。令 $P_{S1}$ 为该半输/半赢状态概率，$P_{S2}$ 为让球方全赢概率，$P_W$ 为受让方全赢概率。Hegarty & Whelan 的等期望返还假设及其 PDF 第 19 页式（24）–（26）给出：

$$P_{S2} - P_W = \frac{(1 - P_{S1})(O_W - O_S) + P_{S1} O_W}{O_S + O_W} \tag{3}$$

式（3）是在给定 $P_{S1}$、并假设强弱两侧等期望返还 $\mu$ 时得到的恒等式，不是无需条件的概率定理。若再令两侧报价相同，代数上有 $P_{S2}-P_W=P_{S1}/2$；代入 $P_{S1}=29.26\%$ 仅作示例，差值为 14.63 个百分点。Hegarty & Whelan PDF 第 27 页 Table 6 报告 `.25` 组的样本均值估计为 42.31% 与 28.43%，实际频率为 42.24% 与 28.50%（29,250 场）；这些是该样本的摘要，不是式（3）推出的先验。[^hegarty_whelan_2023]

$$P_{S2} - P_W = \frac{(1 - P_{S1})(O_W - O_S) - P_{S1} O_S}{O_S + O_W} \tag{4}$$

2. **`.75` 盘**：当让球方 $h_S=-0.75$ 且 $D_S=+1$ 时，$\Delta_S=+0.25$，让球方赢半、受让方输半；令该概率为 $P_{S1}$。Hegarty & Whelan 的等期望返还假设及 PDF 第 19 页式（27）–（31）给出式（4）。它同样是给定 $P_{S1}$ 与双边等期望返还假设下的恒等式，不是无条件先验。两侧报价相同时，式（4）简化为 $P_{S2}-P_W=-P_{S1}/2$；代入 $P_{S1}=25.62\%$ 仅作示例，差值为 −12.81 个百分点。Table 6 的 `.75` 组样本均值估计为 30.42% 与 43.96%，实际频率为 30.31% 与 44.07%（10,488 场）。这些数值分别是样本估计与样本频率，不据此设定通用先验。[^hegarty_whelan_2023]
---

### 2.2 双变量泊松-Skellam 分布与 $(T, D)$ 联合奇偶约束（整数比分恒等式；自研整理）

先区分模型假设与比分恒等式。Feng 第 4–5 页令两队各自的进球过程为 Poisson，并允许公共项为独立的非负整数值过程；公共项不必是 Poisson。把 $X=U_1+U_0$、$Y=U_2+U_0$ 且令三个分量相互独立、各自服从 Poisson，属于更具体的三独立泊松分量假设。Egidi 第 10–11 页讨论给定进球率下的独立双泊松特例（此时 $\lambda_0=0$）；Macrì 第 2–5 页讨论足球动态模型中的 Poisson、双变量 Poisson 与 Skellam 形式。[^feng_2017_goals][^egidi_2018_bayesian_odds][^macri_2025_dynamic]

以下 $(T,D)$ 关系只由整数比分推得，是本卡整理的数学恒等式，并非 Egidi 或 Macrì 原论文定理。额外写出三独立泊松模型仅用于说明某个概率分布假设下的推导；与本系统暂停独立泊松推演边界（详见 [进球过程与停用边界](goal-processes-skellam.md)）相容之处仅限于数学记录，不构成实际推演许可。

在三独立泊松分量这一额外模型设定下，令其均值为 $\mu_1,\mu_2,\lambda_0$。定义 $D=X-Y$ 仅表示主队减客队，用于本节比分恒等式（不同于 §2.1 的让球方视角差值）。
1. **净胜球差 $D = X - Y$ 的 Skellam 边际分布（公共相关项 $\lambda_0$ 精确抵消）**：
   由于 $D = (U_1 + U_0) - (U_2 + U_0) = U_1 - U_2$，公共进攻节奏冲击 $\lambda_0$ 在净胜球差中恒等抵消，$D$ 严格服从以 $(\mu_1, \mu_2)$ 为参数的 **Skellam 分布**：

$$P(D = k) = e^{-(\mu_1 + \mu_2)} \left(\frac{\mu_1}{\mu_2}\right)^{k/2} I_{|k|}\!\left(2\sqrt{\mu_1 \mu_2}\right), \qquad k \in \mathbb{Z} \tag{5}$$

其中 $I_{|k|}(z) = \sum_{m=0}^{\infty} \frac{(z/2)^{2m + |k|}}{m!\,(m + |k|)!}$ 为 $|k|$ 阶第一类修正贝塞尔函数（Modified Bessel Function of the First Kind）。其前两阶矩为：

$$\mathbb{E}[D] = \mu_1 - \mu_2, \qquad \text{Var}(D) = \mu_1 + \mu_2 \tag{6}$$

2. **总进球数 $T = X + Y$ 与 $(T, D)$ 的联合映射及奇偶约束**：
   总进球数 $T = U_1 + U_2 + 2U_0$ 的期望与方差为 $\mathbb{E}[T] = \mu_1 + \mu_2 + 2\lambda_0$，$\text{Var}(T) = \mu_1 + \mu_2 + 4\lambda_0$。将主客进球网格 $(X, Y) \in \mathbb{N}_0^2$ 线性变换为大小球与亚盘的联合坐标 $(T, D) = (X+Y, X-Y)$，逆变换为：

$$X = \frac{T + D}{2}, \qquad Y = \frac{T - D}{2} \tag{7}$$

由 $X,Y$ 为非负整数可直接推出联合约束，无需假定进球分布。

$$\begin{cases}
\text{锥形下界锁（Cone Bound）：} & T \ge |D| \iff -T \le D \le T \\
\text{奇偶同余锁（Parity Lock）：} & T \equiv |D| \pmod 2 \iff T + D \text{ 为偶数}
\end{cases} \tag{8}$$

因此，给定任意总进球数 $T$ 与净胜球差 $D$ 的联合点概率为：

$$P(T = t, D = d) = \begin{cases} P\!\left(X = \frac{t+d}{2},\; Y = \frac{t-d}{2}\right), & \text{若 } t \ge |d| \text{ 且 } t \equiv |d| \pmod 2 \\ 0, & \text{否则（物理不可能状态，概率严格为 } 0\text{）} \end{cases} \tag{9}$$

**【自研整理的整数比分恒等式】亚盘净胜球差与总进球数的联合奇偶约束**：
- $D$ 为偶数时 $T$ 为偶数。例如 $D=0$ 可对应 `0:0`、`1:1`、`2:2`，$D=2$ 可对应 `2:0`、`3:1`、`4:2`。
- $D$ 为奇数时 $T$ 为奇数。例如 $D=1$ 可对应 `1:0`、`2:1`、`3:2`。
- **【假设数值算例】** 在 $T\le2$ 的条件分支中，主胜仅可能是 `1:0` 或 `2:0`。若客队已有一球且主队净胜至少两球，则 $T=D+2Y\ge4$。盘口报价本身不保证 $T\le2$。
- Feng 的 Table 3 是一场比赛在不同时点的赔率参数及隐含波动率（PDF 第 19 页）。模型见 [进球过程](goal-processes-skellam.md)。[^feng_2017_goals]

---

### 2.3 【本地策略】用净现金流比较档位与退本状态

设 $s(h,w_S)$ 为上盘资金占比、$V$ 为本市场总注额，$\rho_S,\rho_W$ 为边际状态每单位注的含本返还。以下是依据结算规则写出的现金流。Levitt 的 NFL 估算见 [做市商产业组织](bookmaker-io-and-biases.md)。[^levitt_2004_bookmaker]

$$\begin{aligned}
\Pi_{\text{book}}(S_2) &= V \cdot \left[1 - s(h, w_S) \cdot O_S\right] \\
\Pi_{\text{book}}(S_1) &= V \cdot \left[1 - s(h, w_S) \cdot \rho_S(h) - \big(1 - s(h, w_S)\big) \cdot \rho_W(h)\right] \\
\Pi_{\text{book}}(W) &= V \cdot \left[1 - \big(1 - s(h, w_S)\big) \cdot O_W\right]
\end{aligned} \tag{11}$$

**【本地策略】** 浅盘配低水、浅盘配高水作为两条对立解释。分别比较结算，检查全周期水位与欧指、大小球能否佐证。由报价推测的注额占比标为假设。

---

## 三、实证数据表与图表视觉规律转写（Tables & Figures）

### 3.1 【本地策略】五大盘口层级做市指纹总表（SSOT 核心分类表）

| 盘口层级 | 亚盘区间 | 散户心理与注码偏度 | 做市商核心风控重心 | 典型衍生战法映射 |
| :--- | :---: | :--- | :--- | :--- |
| **1. 深盘局** | $\le -1.0$（一球及以上） | 散户盲信豪门大胜穿盘，独赢低赔端筹码高度拥挤 | 严格区分“超低水真防穿盘”与“升盘满水高位派发 / 小球卡口锁 1 球小胜” | [ou-handicap-divergence](../playbooks/ou-handicap-divergence.md)、[false-favorite-trap](../playbooks/false-favorite-trap.md)、[deep-water-resistance](../playbooks/deep-water-resistance.md) |
| **2. 中盘生死/四分盘** | `-0.5`（半球）至 `-0.75`（半/一） | 半球为生死关口（赢球全赢、打平全输）；半一提供净胜 1 球赢半缓冲 | 核查欧指是否折合一球却卡死半一超低水拒不升盘（浅盘诱上），或半一高水实防净胜 1 球（让平） | [price-over-handicap](../playbooks/price-over-handicap.md)、[tiered-defense-mismatch](../playbooks/tiered-defense-mismatch.md) |
| **3. 浅盘平半局** | `-0.25`（平手/半球） | 平局使让球方输半 | 同时检查平赔压缩、受让方独赢及强方全赢的证据 | [平局压缩](../playbooks/draw-compression-lock.md)、[多机构共识](../playbooks/multi-book-consensus-collapse.md) |
| **4. 均势平手局** | `0.0`（平手盘） | 平局全退本 | 分辨三端概率、主客表现和报价变化 | [反向诱导](../playbooks/reverse-inducement.md)、[临盘折返](../playbooks/late-whipsaw-wash.md) |
| **5. 客让/强让反客为主局** | 客让 `-0.25` 及以上 | 散户受主队主场声势或客队历史低胜率误导，不敢信客队让球 | 弱旅或客队逆势跨档让球且临盘压低水，往往代表持久信息位移（真防客胜）；若客场名气队升盘挂满水且欧指反弹则为派发 | [tiered-defense-mismatch](../playbooks/tiered-defense-mismatch.md)、[false-favorite-trap](../playbooks/false-favorite-trap.md) |

---

### 3.2 【本地策略】错盘辨析：浅盘阻上 vs 浅盘诱上核心鉴别矩阵

当基本面强势方开出的亚盘显著浅于理论档位（例如排名、近况、主客场全面碾压，理论应让半/一或一球，实际仅开半球或平半）时，必须结合**盘变与水位轨迹**区分阻上与诱上：

| 鉴别维度 | 浅盘诱上（False Shallow Bait） | 浅盘阻上（Shallow High-Water Resistance） |
| :--- | :--- | :--- |
| **盘口轨迹** | 初盘偏浅，后市**始终维持浅盘拒不升档**（或从深盘退回浅盘定格） | 初盘偏浅或正常，后市顶住压力稳守门槛 |
| **水位特征** | 让球方给**中低水甚至超低水（$\le 0.85$）**，让散户觉得“门槛低且稳赚” | 让球方长期挂**高水（$0.98 \sim 1.06$）**制造“赢盘太难、随时爆冷”的恐慌 |
| **欧亚联动** | 欧指单边压低主胜配合造热，但平博亚盘拒绝升盘承担净胜球风险 | 平博与主流欧指去水胜率稳固，大小球与进攻底牌支撑 |
| **待检验的结果分支** | 平局或受让方爆冷 | 让球方胜出 |

---

### 3.3 全量 9 档亚盘（`0.0` 至 `-2.0`）逐档赔付、退本与庄家净现金流精算矩阵（Constantinou 2022 Table 1–3；Hegarty & Whelan 2023 Section 4.1）

设上盘（让球优势方 $S$）十进制赔率为 $O_S = 1 + w_S$，下盘（受让弱势方 $W$）十进制赔率为 $O_W = 1 + w_W$，单笔注额为 $1$ 单位本金。下表完整给出从 `0.0` 到 `-2.0` 共 9 个标准档位在各净胜球差 $D = G_S - G_W$ 下的**上盘含本回报 / 下盘含本回报 / 退本分类标签**（契约卡 `退本结构`）：

| 亚盘档位 $h$ | 契约退本标签 | 子盘拆分结构 | $D \le -1$（强队输球） | $D = 0$（双方打平） | $D = +1$（强队净胜 1 球） | $D = +2$（强队净胜 2 球） | $D \ge +3$（强队净胜 $\ge 3$ 球） |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`0.0`（平手）** | `全退本` | 整球单盘 `0` | 上 `0` / 下 `$O_W$`（下全赢） | **上 `1.0` / 下 `1.0`（全退走水 Void）** | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-0.25`（平/半）** | `半退本` | `0.5 @ 0.0` + `0.5 @ -0.5` | 上 `0` / 下 `$O_W$`（下全赢） | **上 `0.5`（输半）/ 下 `$\frac{1+O_W}{2}$`（赢半）** | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-0.5`（半球）** | `无退本` | 半球生死单盘 `-0.5` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-0.75`（半/一）** | `半退本` | `0.5 @ -0.5` + `0.5 @ -1.0` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | **上 `$\frac{1+O_S}{2}$`（赢半）/ 下 `0.5`（输半）** | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-1.0`（一球）** | `全退本` | 整球单盘 `-1.0` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | **上 `1.0` / 下 `1.0`（全退走水 Void）** | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-1.25`（一/球半）** | `半退本` | `0.5 @ -1.0` + `0.5 @ -1.5` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | **上 `0.5`（输半）/ 下 `$\frac{1+O_W}{2}$`（赢半）** | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-1.5`（球半）** | `无退本` | 半球生死单盘 `-1.5` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | 上 `$O_S$` / 下 `0`（上全赢） | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-1.75`（球半/两）** | `半退本` | `0.5 @ -1.5` + `0.5 @ -2.0` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | **上 `$\frac{1+O_S}{2}$`（赢半）/ 下 `0.5`（输半）** | 上 `$O_S$` / 下 `0`（上全赢） |
| **`-2.0`（两球）** | `全退本` | 整球单盘 `-2.0` | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | 上 `0` / 下 `$O_W$`（下全赢） | **上 `1.0` / 下 `1.0`（全退走水 Void）** | 上 `$O_S$` / 下 `0`（上全赢） |

---

### 3.4 亚盘盘型经验频率与 Constantinou 23 级实力评级差（证据子卡渐进式路由）

> Hegarty & Whelan PDF 第 27 页 Table 6 汇总 84,230 场比赛。`.25` 组（29,250 场）让球方全赢概率的样本均值估计为 42.31%（实际频率 42.24%），受让方全赢为 28.43%（实际频率 28.50%），半输/半赢概率为 29.26%；`.75` 组（10,488 场）让球方全赢概率的样本均值估计为 30.42%（实际频率 30.31%），受让方全赢为 43.96%（实际频率 44.07%），半赢/半输概率为 25.62%。[^hegarty_whelan_2023]
> - [Hegarty & Whelan 证据表](../evaluation/hegarty-whelan-2023-tables.md)
> - Constantinou 的 23 档评级差见 Table 4（PDF 第 8 页）、Figure 3（第 13–14 页）及 Table 8（第 16 页）。[^constantinou_2022_ah_1x2] [Constantinou 证据表](../evaluation/constantinou-2022-tables.md)

---

### 3.5 亚盘净胜球差 $D$ 与大小球总进球数 $T$ 联合奇偶锁（Joint $(T, D)$ Parity Lock）完全映射矩阵

依据 §2.2 式（7）–（9）的整数比分恒等式 $T \ge |D|$ 与 $T \equiv |D| \pmod 2$，下表给出常见总进球数 $T \in \{0, 1, 2, 3, 4, 5\}$ 与净胜球差 $D \in \{-2, -1, 0, +1, +2, +3\}$ 的唯一合法比分 $(X:Y)$、禁止格（`∅` 概率严格为 $0$）及三盘联动结算含义：

| 总进球数 $T = X+Y$ | 大小球 `2.5` 结算 | $D = -2$（客净胜 2） | $D = -1$（客净胜 1） | $D = 0$（双方打平） | $D = +1$（主净胜 1：`-1` 走水 / `-0.75` 赢半） | $D = +2$（主净胜 2：`-1/-1.25/-1.5` 穿盘） | $D = +3$（主净胜 3：深盘大穿） |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`T = 0`（0 球）** | **Under 小球** | `∅`（违反 $T \ge \lvert D \rvert$） | `∅`（违反 $T \ge \lvert D \rvert$） | **`0:0`**（偶同余合法） | `∅`（违反 $T \ge \lvert D \rvert$） | `∅`（违反 $T \ge \lvert D \rvert$） | `∅`（违反 $T \ge \lvert D \rvert$） |
| **`T = 1`（1 球）** | **Under 小球** | `∅`（违反 $T \ge \lvert D \rvert$） | **`0:1`**（奇同余合法） | `∅`（奇偶冲突） | **`1:0`**（奇同余合法：小球一球小胜核心解） | `∅`（违反 $T \ge \lvert D \rvert$） | `∅`（违反 $T \ge \lvert D \rvert$） |
| **`T = 2`（2 球）** | **Under 小球** | **`0:2`**（偶同余合法） | `∅`（奇偶冲突） | **`1:1`**（偶同余合法） | `∅`（奇偶冲突：$T=2$ 绝无可能净胜 1 球） | **`2:0`**（偶同余合法：小球穿盘唯一解） | `∅`（违反 $T \ge \lvert D \rvert$） |
| **`T = 3`（3 球）** | **Over 大球** | `∅`（奇偶冲突） | **`1:2`**（奇同余合法） | `∅`（奇偶冲突） | **`2:1`**（奇同余合法：大球一球小胜卡口解） | `∅`（奇偶冲突：$T=3$ 绝无可能净胜 2 球） | **`3:0`**（奇同余合法） |
| **`T = 4`（4 球）** | **Over 大球** | **`1:3`**（偶同余合法） | `∅`（奇偶冲突） | **`2:2`**（偶同余合法） | `∅`（奇偶冲突） | **`3:1`**（偶同余合法：主丢球后穿盘最低门槛） | `∅`（奇偶冲突） |
| **`T = 5`（5 球）** | **Over 大球** | `∅`（奇偶冲突） | **`2:3`**（奇同余合法） | `∅`（奇偶冲突） | **`3:2`**（奇同余合法） | `∅`（奇偶冲突） | **`4:1`**（奇同余合法） |

---

## 四、定价应用与事后审计

### 4.1 十步推演中的档位定性与三盘耦合审计

**【本地策略】** 第 1 步登记 `盘口层级` 与 `退本结构`。档位与预期不同，按 §3.2 检验两种解释。

第 3、7 步按 §3.5 核对深让与大小球的比分交集，区分大小球报价和实际得分约束。第 8、9 步分别写清全赢、退本和失守路径，并对齐前台和后台赛果。参见 [欧亚折算](asian-handicap-euro-mapping.md) 及 [大小球与让球背离](../playbooks/ou-handicap-divergence.md)。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

- **【本地策略】** 档位与水位须结合基本面、全周期时序及跨机构共识。
- 整数盘全组的强弱全赢实际频率为 35.50% 与 36.17%，走水频率 28.33%（Table 6，PDF 第 27 页）。这一组包含不同整数盘口，平手盘按主队为强方编码。[^hegarty_whelan_2023]
- **关联概念与战法**：[de-vigging-oo-epc](de-vigging-oo-epc.md)、[odds-timeseries-dynamics](odds-timeseries-dynamics.md)、[asian-handicap-euro-mapping](asian-handicap-euro-mapping.md)、[scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)、[price-over-handicap](../playbooks/price-over-handicap.md)、[tiered-defense-mismatch](../playbooks/tiered-defense-mismatch.md)、[draw-compression-lock](../playbooks/draw-compression-lock.md)、[ou-handicap-divergence](../playbooks/ou-handicap-divergence.md)、[false-favorite-trap](../playbooks/false-favorite-trap.md)、[late-whipsaw-wash](../playbooks/late-whipsaw-wash.md)、[deep-water-resistance](../playbooks/deep-water-resistance.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^levitt_2004_bookmaker]: Levitt，NBER w9422，PDF 第 9–10、21 页。[原典证据表](../evaluation/levitt-2004-andrikogiannopoulou-2011-tables.md)
[^constantinou_2022_ah_1x2]: Constantinou (2022), *Investigating the efficiency of the Asian handicap football betting market* (`arXiv:2003.09384`), PDF 第 4–5 页为盘口结算和四分盘分拆报价示例；见 [constantinou-2022-tables](../evaluation/constantinou-2022-tables.md)。
[^hegarty_whelan_2023]: Hegarty & Whelan (2023), *Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets* (`MPRA 116925`), PDF 第 18–19 页式（21）–（31）及第 27 页 Table 6；见 [hegarty-whelan-2023-tables](../evaluation/hegarty-whelan-2023-tables.md)。
[^feng_2017_goals]: Feng、Polson 与 Xu，arXiv:1604.03614v5，PDF 第 4–5、19 页。[原典证据表](../evaluation/feng-2017-egidi-2018-tables.md)
[^egidi_2018_bayesian_odds]: Egidi、Pauli 与 Torelli，arXiv:1802.08848，PDF 第 10–11 页。[原典证据表](../evaluation/feng-2017-egidi-2018-tables.md)
[^macri_2025_dynamic]: Macrì Demartino、Egidi 与 Torelli，arXiv:2508.05891，PDF 第 2–5 页。[原典证据表](../evaluation/macri-2025-tables.md)
