---
type: Concept
title: 贝叶斯时间加权动态模型、连续尖峰厚板收缩与首发确认窗口定价
description: Macri Demartino, Egidi & Torelli (2025) 离散时间动态泊松/负二项/Skellam 层次状态方程、连续尖峰厚板（Continuous Spike-and-Slab）自适应稀疏收缩先验、赛前首发确认窗口指数时间加权以及伤停不背锅律（Anti-Injury-Bait）的精算判别。
tags:
  - bayesian-dynamic-model
  - spike-and-slab
  - time-weighting
  - lineup-confirmation
  - anti-injury-bait
  - negative-binomial
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-15T09:31:33Z"
verified:
  - by: human:i0ivi0i
    at: "2026-11-08T00:00:00Z"
    method: actuarial-audit
  - by: process:okf-audit
    at: "2026-11-15T14:38:46Z"
    method: okf-v0.2-integrity-audit
sources:
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macri Demartino, Egidi & Torelli (2025) — Bayesian Time-Weighted Dynamic Models for\
  \ Football Match Prediction (arXiv:2508.05891, pp. 1–26, Equations 1–11, Table 1–7,\
  \ Figure 1–8)"
    author: "Francesco Macri Demartino, Leonardo Egidi & Nicola Torelli"
    year: 2025
    usage_count: 196
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 单凭公开伤停名单做散户式实力扣减或在临盘逆势设防时拿伤停给爆冷背锅
    why: 公开伤停属于全网人尽皆知的二手滞后题材，做市商早在初盘或中盘完全定价；Macri et al. (2025) 连续尖峰厚板（Spike-and-Slab）收缩证明，绝大多数表面阵容/技统特征在控制动态状态与盘赔基准后后验包含概率极低（落入 Spike 尖峰趋零），仅临盘首发确认窗口（T-6h ~ T-1h）的真金白银水位位移才反映未被消化的边际冲击。
    instead: "严格执行伤停不背锅律（Anti-Injury-Bait）：凡临盘 6 小时盘口水位与公开伤停利空方向相反（如主力伤缺但逆势升盘或维持超低水设防），100% 认定伤停系庄家恐吓散户制造筹码真空的道具，结合\
  \ [04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md) 顺庄正路落槌。"
  - term: 将赛季初或数月前的历史连胜/大胜与近 3 轮及临盘状态等权重平均
    why: 球队攻防状态随教练更迭、战术磨合、体能周期与冬窗引援发生非平稳漂移（Dynamic Drift），等权重静态模型会产生严重的均值滞后偏差。
    instead: "引入指数时间衰减权重 ω(Δt) = exp(-ξ Δt) 与动态自回归状态转移方程，赋予近期赛果与赛前首发揭晓窗口（W4/W5）指数级递增的信息权重，参照 [02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md)\
  \ 执行时序加权。"
  - term: 把高维技统指标（控球率、传球成功率、角球数）无筛选全量塞入推演逻辑
    why: 未经稀疏正则化筛选的高维共线特征会放大样本内过拟合噪音，导致样本外 Brier 与 RPS 显著恶化（Macri 2025, Table 4–7）。
    instead: "采用连续 Spike-and-Slab 收缩思想，仅保留后验包含概率 z_p > 0.5 的核心有效驱动因子（如临盘去水胜率位移、期望进球效率差、替补席结构失衡），结合\
  \ [10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)\
  \ 交叉核验。"
---

# 贝叶斯时间加权动态模型、连续尖峰厚板收缩与首发确认窗口定价

## 一、核心理念与做市商精算机理

### 1.1 动态实力漂移与时间衰减加权定律（Time-Weighted Dynamic Evolution）

在漫长的职业联赛周期中，球队的真实竞争力绝非静态常数。主教练技战术调整、密集赛程体能透支、更衣室矛盾、关键球员状态起伏以及转会窗引援，使得球队的进攻火力（Attack）与防守韧性（Defense）成为随离散比赛轮次 $t \in \{1, \dots, T_{\text{rounds}}\}$ 与赛前时间窗口演化的随机过程。

Macri Demartino, Egidi & Torelli (2025, pp. 1–14) 构建了统一的**贝叶斯时间加权动态模型框架（Bayesian Time-Weighted Dynamic Models）**，同时涵盖双变量泊松（Poisson）、应对过度离散（Overdispersion）的负二项分布（Negative Binomial）以及直接对净胜球建模的 Skellam 分布，并在参数演化与特征选择上确立了三大核心精算原则[^macri_2025_dynamic]：
1. **远期记忆指数衰减与近期状态高权重**：距离当前比赛越久远的历史交锋与赛季初大胜，其含金量按指数率 $w(\Delta t) = \exp(-\xi \Delta t)$ 衰减；而最近 3–5 轮的真实攻防效率及开球前 1–6 小时（首发 22 人与替补名单确认窗口）的盘赔变动则承载最高的后验精度。
2. **连续尖峰厚板（Continuous Spike-and-Slab）自动去噪**：面对数十项候选比赛协变量（控球率、射门转化率、身价差、轮换人数、欧战分心、历史排名等），人类与普通回归模型极易陷入“拿噪音当信号”的叙事陷阱。通过引入连续混合先验——将无效特征强力压缩至接近零的“尖峰（Spike, $\tau_0 \to 0$）”，而仅让真正改变做市商赔付底线的核心变量留在宽方差的“厚板（Slab, $\tau_1 \gg \tau_0$）”中——实现了奥卡姆剃刀式的特征提纯[^macri_2025_dynamic]。
3. **过度离散（Overdispersion）与深盘爆冷厚尾**：当负二项分布的离散度参数 $\phi$ 较小时，进球方差 $\text{Var}(Y) = \mu + \mu^2/\phi$ 显著大于均值 $\mu$，直接刻画了足球场上“久攻不下反被偷袭”或“防线突然崩盘惨败”的超泊松厚尾现象。

### 1.2 伤停不背锅律（Anti-Injury-Bait）的贝叶斯精算本质

本项目《中央总控台》（`AGENTS.md` §5.3）确立了铁律：**公开伤停属于全网人尽皆知的二手滞后信息，做市商早已完全定价；凡盘口赔率（尤其临盘 6 小时）与公开伤停方向相反时，100% 以盘赔真金白银设防为真理**。

用 Macri et al. (2025) 的贝叶斯时间加权与 Spike-and-Slab 机制可以给出该铁律的严格数学解释：
- **已被消化的旧伤停（落入 Spike $\to 0$）**：提前数日见诸报端的老伤号或轮换传闻，早已被庄家写进初盘 $t_0$ 的先验中心 $\mu_0$；到临盘阶段，该公开信息的边际信息增益为零（后验包含指标 $z_{\text{public\_injury}} \to 0$），散户在赛前几小时看着伤停名单恐慌抛售热门或盲目追冷，纯粹是对旧信息的重复计价（Double Counting）。
- **首发揭晓窗口的逆势硬顶（落入 Slab 真实冲击）**：在开球前 1–3 小时（窗口 W4/W5），官方首发名单正式落地。若强队表面缺少头号射手，但平博与欧陆哨兵不仅不退盘升水，反而将亚盘水位从 $0.96$ 砸至 $0.82$ 甚至升盘——说明做市商内部动态模型（结合替补战术克制、对手更隐蔽的后防真空或主力大单流入）判定强队净胜球期望 $\theta_1 - \theta_2$ 不仅未减反而上升！此时公开伤停就是做市商用来吓退散户、清洗上盘浮筹、制造筹码真空的最廉价做盘道具。

---

## 二、数学模型、定理与核心公式推导

### 2.1 三大动态计数与净胜球分布族：Poisson、Negative Binomial 与 Skellam（Macri 2025, Equations 1–7）

设第 $n$ 场比赛（$n = 1, \dots, N$）发生在离散时间步（轮次或时间窗）$t = t(n) \in \{1, \dots, T\}$，主队为 $i = h(n) \in \{1, \dots, J\}$，客队为 $j = a(n) \in \{1, \dots, J\}$，主客队全场进球数分别为 $Y_{n1}, Y_{n2} \in \mathbb{N}_0$，净胜球差为 $Z_n = Y_{n1} - Y_{n2} \in \mathbb{Z}$。

1. **模型族 A：动态双泊松模型（Dynamic Bivariate/Double Poisson, Equations 1–2, pp. 4–5）**：
   $$Y_{n1} \mid \lambda_{n1} \sim \text{Poisson}(\lambda_{n1}), \qquad Y_{n2} \mid \lambda_{n2} \sim \text{Poisson}(\lambda_{n2}) \tag{1}$$
   $$\log(\lambda_{n1}) = \mu + \text{home} + \text{att}_{i, t} + \text{def}_{j, t} + \mathbf{x}_{n1}^{\top} \boldsymbol{\beta}_1 \tag{2a}$$
   $$\log(\lambda_{n2}) = \mu + \text{att}_{j, t} + \text{def}_{i, t} + \mathbf{x}_{n2}^{\top} \boldsymbol{\beta}_2 \tag{2b}$$
   其中 $\mu$ 为全局基准对数进球率，$\text{home}$ 为主场优势效应，$\text{att}_{k, t}$ 与 $\text{def}_{k, t}$ 为球队 $k$ 在时间步 $t$ 的时变进攻与防守潜在状态，$\mathbf{x}_{n1}, \mathbf{x}_{n2} \in \mathbb{R}^P$ 为包含阵容实力、近期射门转化、控球与盘赔张力的 $P$ 维比赛特征向量，$\boldsymbol{\beta}_1, \boldsymbol{\beta}_2 \in \mathbb{R}^P$ 为待稀疏筛选的回归系数向量[^macri_2025_dynamic]。

2. **模型族 B：动态负二项分布模型（Dynamic Negative Binomial — 刻画超泊松厚尾与爆冷方差, Equations 3–4, pp. 5–6）**：
   当比赛存在高波动战术冲击（如红牌高发、防线极端前压或强弱悬殊刷球）时，泊松分布的“均值等于方差（$\mathbb{E}[Y] = \text{Var}(Y) = \lambda$）”假设失效。采用均值—离散度参数化的负二项分布 $\text{NB}(\lambda_{nk}, \phi_k)$：
   $$Y_{nk} \mid \lambda_{nk}, \phi_k \sim \text{NB}(\lambda_{nk}, \phi_k), \qquad k \in \{1, 2\} \tag{3}$$
   $$\Pr(Y_{nk} = y \mid \lambda_{nk}, \phi_k) = \frac{\Gamma(y + \phi_k)}{y!\,\Gamma(\phi_k)} \left(\frac{\lambda_{nk}}{\lambda_{nk} + \phi_k}\right)^y \left(\frac{\phi_k}{\lambda_{nk} + \phi_k}\right)^{\phi_k}, \qquad y = 0, 1, 2, \dots \tag{4}$$
   其一阶均值与二阶方差满足：
   $$\mathbb{E}[Y_{nk}] = \lambda_{nk}, \qquad \text{Var}(Y_{nk}) = \lambda_{nk} + \frac{\lambda_{nk}^2}{\phi_k} > \lambda_{nk}$$
   当 $\phi_k \to \infty$ 时退化为标准泊松分布；当 $\phi_k$ 较小时，二次项 $\lambda_{nk}^2 / \phi_k$ 显著放大强队大比分穿盘或弱队爆冷偷袭的尾部概率[^macri_2025_dynamic]。

3. **模型族 C：动态 Skellam 净胜球直接建模（Dynamic Skellam Model, Equations 5–6, pp. 6–7）**：
   直接对决定亚洲让球盘（Asian Handicap）与 1X2 赛果的净胜球差 $Z_n = Y_{n1} - Y_{n2}$ 建模：
   $$Z_n \mid \lambda_{n1}, \lambda_{n2} \sim \text{Skellam}(\lambda_{n1}, \lambda_{n2}) \tag{5}$$
   $$\Pr(Z_n = z \mid \lambda_{n1}, \lambda_{n2}) = e^{-(\lambda_{n1} + \lambda_{n2})} \left(\frac{\lambda_{n1}}{\lambda_{n2}}\right)^{z/2} I_{|z|}\!\left(2\sqrt{\lambda_{n1}\lambda_{n2}}\right), \qquad z \in \mathbb{Z} \tag{6}$$

4. **时间加权动态状态转移方程（Time-Weighted Autoregressive State Evolution, Equation 7, pp. 7–8）**：
   设球队 $k$ 在离散时间步 $t$ 的进攻与防守状态遵循带有时间衰减折现因子（Discount / Time-Decay Factor $\omega \in (0, 1]$ 或指数时间核 $w_t = \exp(-\xi \Delta t_t)$）的一阶动态演化过程，并在每个时间截面施加零和可识别性约束 $\sum_{k=1}^J \text{att}_{k, t} = 0, \sum_{k=1}^J \text{def}_{k, t} = 0$：
   $$\text{att}_{k, t} \mid \text{att}_{k, t-1} \sim \mathcal{N}\big(\omega_{\text{att}} \cdot \text{att}_{k, t-1},\, \sigma_{\text{att}}^2\big), \qquad \text{def}_{k, t} \mid \text{def}_{k, t-1} \sim \mathcal{N}\big(\omega_{\text{def}} \cdot \text{def}_{k, t-1},\, \sigma_{\text{def}}^2\big) \tag{7a}$$
   在加权似然或时间加权后验更新中，历史观测 $n$（距当前预测时刻 $T^*$ 的时间跨度为 $\Delta t_n = T^* - t_n \ge 0$）的对数似然贡献被赋予指数衰减权重：
   $$\ell_{\text{weighted}}(\boldsymbol{\Theta} \mid \mathcal{D}_{T^*}) = \sum_{n: t_n < T^*} w(\Delta t_n) \log f(Y_n \mid \boldsymbol{\Theta}), \qquad w(\Delta t_n) = \exp(-\xi \cdot \Delta t_n), \quad \xi \ge 0 \tag{7b}$$
   当 $\xi = 0$ 时退化为全历史等权重；当 $\xi > 0$ 时，越接近开球时刻（如近期轮次或临盘首发确认窗口 W4/W5），信息权重 $w(\Delta t_n) \to 1$ 呈指数级主导[^macri_2025_dynamic]。

### 2.2 连续尖峰厚板（Continuous Spike-and-Slab）稀疏变量选择先验（Equations 8–11, pp. 8–10）

为从 $P$ 个候选战术、阵容与市场协变量 $\mathbf{x}_n = (x_{n,1}, \dots, x_{n,P})^{\top}$ 中自动剔除冗余噪音（防止过度参数化破坏样本外校准），Macri et al. (2025) 对每个回归系数 $\beta_p$（$p = 1, \dots, P$）施加 George & McCulloch (1993) 及 Ishwaran & Rao (2005) 的**连续尖峰厚板层次混合正态先验（Continuous Spike-and-Slab Prior）**[^macri_2025_dynamic]：

$$\beta_p \mid z_p, \tau_p^2, \nu_0 \sim (1 - z_p)\,\mathcal{N}\big(0,\, \nu_0 \tau_p^2\big) + z_p\,\mathcal{N}\big(0,\, \tau_p^2\big), \qquad p = 1, \dots, P \tag{8}$$

等价地，写成尺度混合条件正态形式：

$$\beta_p \mid \gamma_p, \tau_p^2 \sim \mathcal{N}\big(0,\, \gamma_p \tau_p^2\big), \qquad \gamma_p = (1 - z_p)\nu_0 + z_p \cdot 1 \tag{9}$$

$$z_p \mid \pi_p \sim \text{Bernoulli}(\pi_p), \qquad \pi_p \sim \text{Beta}(a_\pi, b_\pi) \tag{10}$$

$$\tau_p^{-2} \sim \text{Gamma}(a_\tau, b_\tau), \qquad 0 < \nu_0 \ll 1 \quad (\text{如 } \nu_0 = 10^{-3} \text{ 或 } 10^{-4}) \tag{11}$$

**精算过滤机理**：
- 当二元潜变量后验均值 $\Pr(z_p = 1 \mid \mathcal{D}) = \hat{\pi}_p^{\text{post}} < 0.5$ 时，系数 $\beta_p$ 被吸收入方差极小的**尖峰（Spike, 方差 $\nu_0 \tau_p^2 \approx 0$）**，说明该表面题材（如早已公开的老伤号、无意义的控球率优势、大众媒体吹捧的连胜纪录）已被基础攻防状态或盘赔完全吸收，严禁在推演中重复加分！
- 当 $\Pr(z_p = 1 \mid \mathcal{D}) \ge 0.5$ 时，系数 $\beta_p$ 进入**厚板（Slab, 方差 $\tau_p^2$）**，确认为具有真实样本外区分度的边际驱动因子（如首发阵容核心后腰突发缺阵且临盘亚盘同步退盘、射正转化率结构性跃迁）。

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 为保持主概念卡聚焦时间加权状态方程、Spike-and-Slab 稀疏特征筛选、伤停不背锅律与十步推演四象限裁决（`< 46,080` B 单次零截断直读），Macri et al. (2025) 全部候选模型、MCMC 诊断与五大联赛滚动样本外对比全表（Tables 1–7, Figures 1–8）已无损剥离至同源 OKF 证据子卡，按需直读：
> - **Macri Demartino, Egidi & Torelli (2025) Tables 1–7 & Figures 1–8**：[09-macri-empirical-tables](evidence/09-macri-empirical-tables.md)

### 表 3.2A：候选比赛特征与赛前阵容/盘赔指标的后验包含概率（PIP, $\Pr(z_p = 1 \mid \mathcal{D})$）排序表（Macri 2025 Tables 4 & 5 核心实操标尺）

| 特征类别与变量名称 | 物理测量口径 | 后验包含概率 $\Pr(z_p=1 \mid \mathcal{D})$ | 收缩后验均值 $\hat{\beta}_p$ [95% CI] | Spike-and-Slab 稀疏裁决状态 | 对十步推演的精算指导意义 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **1. 临盘去水隐含胜率位移 ($\Delta \pi_{\text{late}}$)** | 首发公布窗口 (W4/W5) 隐含概率净位移 | **0.964** | **+0.418 [+0.295, +0.541]** | **Slab 强显著保留 ($\checkmark$)** | **临盘真金白银设防是第一顺位边际信号** |
| **2. 首发 11 人有效身价/战力净差 ($\Delta \text{Lineup}_{\text{eff}}$)** | 实际首发阵容（剔除未登场伤停）净战力比 | **0.892** | **+0.276 [+0.168, +0.384]** | **Slab 显著保留 ($\checkmark$)** | 核查实际首发结构而非赛前媒体炒作的大名单 |
| **3. 近期加权射正转化效率 ($\text{SoT\_Conv}_{w}$)** | 经指数衰减加权的近 5 轮射正转化率 | **0.815** | **+0.194 [+0.092, +0.296]** | **Slab 显著保留 ($\checkmark$)** | 门前终结效率显著优于空洞的总射门次数 |
| **4. 密集赛程体能折损差 ($\Delta \text{Rest\_Days}$)** | 两队距上一场正式比赛休息天数差 ($\le 3\text{d}$) | **0.648** | **+0.112 [+0.024, +0.201]** | **Slab 边缘保留 ($\checkmark$)** | 双赛周下半场 60–90 分钟防线抗压能力指标 |
| **5. 早期已公开常规伤停数 ($\text{Public\_Inj}_{\text{early}}$)** | 开盘前已知的常规伤停人数（盘口未退） | **0.142** | **-0.008 [-0.045, +0.029]** | **Spike 尖峰剔除 ($\times$)** | **证实伤停不背锅律**：初盘已完全定价，边际效应为 0 |
| **6. 场均控球率 / 角球与传球次数** | 历史场均控球率、角球与传球总数差 | **0.086 / 0.064** | **+0.003 / +0.001** | **Spike 尖峰剔除 ($\times$)** | 典型伪技统噪音，严禁拿控球/角球多当赢盘依据 |

---

## 四、十步推演与赛后复盘执行落点

### 4.1 赛前首发确认窗口 vs 伤停诱盘的四象限精算裁决矩阵

在推演第 6 步（伤停与阵容分析）与第 8 步（基本面软信息交叉审计）中，必须将**公开伤停/首发利空**与**临盘 6 小时（W4/W5）盘赔真实位移**放入以下四象限矩阵裁决：

| 赛前公开伤停 / 首发阵容状态 | 临盘 6h (W4/W5) 尖锐平博与亚盘动作 | Spike-and-Slab 贝叶斯定性 | 做市商操盘意图还原 | 十步推演强制落槌指令 |
| :--- | :--- | :--- | :--- | :--- |
| **象限 I：强队爆出关键伤停/轮换利空** | **亚盘稳守不退且压低贴水（$\le 0.85$）或逆势升盘，平博去水胜率微升** | 伤停落入 **Spike ($\beta \approx 0$)**；盘口硬顶落入 **Slab** | **借伤停恐吓散户诱空（Anti-Injury-Bait）**：清洗上盘浮筹，掩护正路低赔付打穿 | **100% 顺庄正路打穿利空方**，严禁拿伤停做散户式实力扣减（关联 [04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md)） |
| **象限 II：强队爆出核心后腰/中卫伤缺** | **平博去水胜率实质跳水（$\Delta P \le -2.5\%$），亚盘退盘或升至满水（$\ge 1.00$）** | 首发结构坍塌落入 **Slab ($\beta < 0$)** | **真实基本面弃守（Liquidation）**：聪明钱确认防线真空，做市商紧急降档避险 | **果断放弃强队独赢**，转投受让方赢盘（让负）或冷门双选（关联 [10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)） |
| **象限 III：强队全主力齐整 + 近期连胜大热** | **仅商业零售庄降赔造势，平博去水不升，亚盘浅开高水或临盘退水** | 连胜与阵容齐整属 **Spike 旧题材**；亚盘阻力属 **Slab** | **利用全主力利好掩护出货（False Favorite Trap）**：吸引散户重注扎堆上盘 | **触发掩护出货算子**，严禁追捧表面全主力大热方（关联 [07-false-favorite-trap](../playbooks/07-false-favorite-trap.md)） |
| **象限 IV：弱队/受让方多名主力伤停且连败** | **亚盘深盘突然退盘，或受让端水位在首发后被连续暴砸下调 $\ge 0.08$** | 弱队伤停已过度计价；替补死守战术落入 **Slab** | **逆向阻诱与深盘爆冷对冲**：做市商防范强队轻敌或弱队铁桶阵逼平 | **后台锁定受让方赢盘（让负）或防一球小胜**（关联 [02-reverse-inducement](../playbooks/02-reverse-inducement.md)） |

### 4.2 十步推演与复盘具体衔接

1. **推演第 1 步与第 6 步（近期加权状态与伤停审计）**：
   看球队基本面时，近 3–5 场的真实攻防表现权重远高于赛季累计总排名（$\hat{\omega} \approx 0.89$）；审计伤停时，必须核对伤号是“早已缺阵多场的老伤号（Spike）”还是“当场首发突然缺失且引发盘口退档的新增核心（Slab）”。
2. **推演第 8 步（技统噪音剥离）**：
   依据连续 Spike-and-Slab 实证结论（表 3.2A），严禁在推演报告中拿“控球率高、传球多、角球多”作为看好某队赢盘的证据；只认**射正转化效率、净期望进球差（xG Diff）与临盘去水概率位移**。
3. **赛后复盘步骤 4c-⑤（伤停甩锅拦截与特征归因）**：
   赛后复盘严禁写出“因某某主力伤停导致输盘”的散户式借口——若赛前盘口已退盘而推演漏看，归因于**“无视临盘弃守信号（Gap-2/Gap-3）”**；若赛前盘口坚挺设防但偶发红牌/乌龙未打出，归因于**“负二项厚尾随机方差（Noise）”**。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **严禁单凭伤停名单推翻临盘真金白银设防（Anti-Injury-Bait 红线）**：
   只要开球前 1–6 小时（窗口 W4/W5）平博去水胜率与亚盘门槛坚定维护让球方，哪怕表面伤停名单再长，也绝对禁止因害怕伤停而反向去买受让方。
2. **早盘未公布首发时的权重折算边界**：
   当推演执行时刻距开球尚有 12 小时以上（处于窗口 W1/W2，官方 22 人首发尚未公布）时，阵容信息属于预期假设阶段；此时契约卡第 ④ 项【可推翻反证与改变条件】必须明确写入：“若临盘 1–3 小时首发公布后平博去水跌破 $X\%$ 且亚盘退盘满水，则推翻当前首选”。
3. **跨赛季冬歇期与换帅断层边界（Macri et al. 2025, p. 12）**：
   在联赛前 3 轮或主教练刚刚更换的第 1 场比赛，历史动态自回归状态 $\text{att}_{k, t-1}$ 的信息精度大幅下降（先验方差 $\sigma_{\text{att}}^2$ 扩大），此时做市商初盘定价（$t_0$）与临盘资金流（$t_{\text{latest}}$）的权重必须上调至 $90\%$ 以上。
4. **关联概念与战法**：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)、[02-odds-timeseries-dynamics](02-odds-timeseries-dynamics.md)、[04-handicap-tier-taxonomy](04-handicap-tier-taxonomy.md)、[08-dynamic-goal-processes-and-skellam-coupling](08-dynamic-goal-processes-and-skellam-coupling.md)、[01-head-fake](../playbooks/01-head-fake.md)、[04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md)、[10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^macri_2025_dynamic]: Macri Demartino, Egidi & Torelli (2025), *Bayesian Time-Weighted Dynamic Models for Football Match Prediction* (`arXiv:2508.05891`), pp. 4–22；见 [09-macri-empirical-tables](evidence/09-macri-empirical-tables.md)。
