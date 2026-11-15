---
type: Concept
title: 全周期倍率时序动力学与三时点两段位移
description: 开球前五大时间窗口特征、物理时间戳绝对升序公理、三时点两段位移计算、四大微观做市形态、状态空间分解（SSM）与高频 1Hz 进球前盘赔微观结构。
tags:
  - timeseries
  - windows
  - delta-surge
  - delta-revert
  - state-space-model
  - kalman-filter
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
  - id: winkelmann_2026_anomaly
    resource: https://arxiv.org/abs/2605.30209
    title: "Winkelmann et al. (2026) — Identifying Abnormal Odds Movements and Market Dynamics\
  \ (arXiv:2605.30209, pp. 1–27, Table 1–4)"
    author: "David Winkelmann, Maya Vienken, Christian Deutscher & Roland Langrock"
    year: 2026
    usage_count: 268
  - id: bundesliga_2025_odds_info
    resource: https://arxiv.org/abs/2502.04321
    title: "Winkelmann & Deutscher (2025) — Do Betting Markets Sense a Goal Coming? High-Frequency\
  \ Odds Information Content and Match Prediction (arXiv:2502.04321 / 2505.21275,\
  \ pp. 1–26, Table 1–8)"
    author: "David Winkelmann & Christian Deutscher"
    year: 2025
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macri (2025) — Bayesian Time-Weighted Dynamic Models for Football Match Prediction\
  \ (arXiv:2508.05891, pp. 1–26, Table 1–7)"
    author: "Francesco Macri Demartino, Leonardo Egidi & Nicola Torelli"
    year: 2025
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial\
  \ Markets? (NBER w9422, pp. 1–35, Table I–VI)"
    author: "Steven D. Levitt"
    year: 2004
  - id: andrikogiannopoulou_2011_bias
    resource: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1786559
    title: "Andrikogiannopoulou & Papakonstantinou (2011) — Market Efficiency and Behavioral\
  \ Biases in the Sports Betting Market (SSRN 1786559, pp. 1–28, Table 1–8)"
    author: "Angie Andrikogiannopoulou & Filippos Papakonstantinou"
    year: 2011
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 用网页行号或“即/早”状态字面替代物理时间戳排序
    why: 源端常将多笔过程变盘均标为“即”，按行号读取会颠倒初盘 t0、极值拐点 t_ext 与终盘 t_latest 的因果方向。
    instead: "严格按变盘时间物理升序提取 t0 = min(t)、t_ext 与 t_latest = max(t) < T_kickoff，参照 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)\
  \ 执行去水时序对比。"
  - term: 只看初终盘两头截面而丢弃日内极值拐点 t_ext
    why: 首末静态对比会抹平中盘升盘假摔或诱买拉升后再回吐的极值回吐率（Revert Ratio），无法区分全市场持久基本面位移 f_t 与单庄瞬态诱盘冲击 e_{it}。
    instead: "完整计算 Δ_surge、Δ_revert 与 Revert Ratio，结合 [01-head-fake](../playbooks/01-head-fake.md)\
  \ 辨析瞬态冲击与持久位移。"
  - term: 将临盘或滚球正常时间衰减与局部微幅跳水当成庄家“预感进球/内幕消息”
    why: 1Hz 高频盘赔与注额实证证明，在控制赛前隐含概率、红牌及期望进球差速率（xgdiff/t）后，做市商（Model 4, β8 = -0.005, CI [-0.012, 0.002]）与彩民（Final SSM, β8 = 0.096, CI [-0.031, 0.222]）在首球发生前均无法预感进球。
    instead: "先剥离赛前骨架锚定与时间二次衰减趋势，仅当观测位移突破状态空间模型（SSM）隐状态 AR(1) 置信带且伴随跨机构同步背离时，才结合 [08-late-whipsaw-wash](../playbooks/08-late-whipsaw-wash.md)\
  \ 启动异常流审计。"
---

# 全周期倍率时序动力学与三时点两段位移

## 一、核心理念与做市商精算机理

### 1.1 物理时间戳绝对升序公理与三时点两段位移

赔率不是从“初盘”到“终盘”的一条直线。在开球前的数十小时内，做市商面对动态变化的伤停情报、散户从众情绪（热手谬误追连胜与赌徒谬误追断龙）以及职业对冲基金的订单流，通过调整盘位与水位来实现**极小化最大净赔付损失（Levitt 2004, Table I–VI）**[^levitt_2004_bookmaker][^andrikogiannopoulou_2011_bias]。Winkelmann et al. (2026) 状态空间模型将任意机构对数赔率或对数注额 $y_{it} = \mu_i + \beta_i f_t + e_{it}$ 分解为全市场持久基本面因子 $f_t$（或连续隐状态 $s_t$）与单庄瞬态诱盘冲击 $e_{it}$（Table 1–4, pp. 4–18）[^winkelmann_2026_anomaly]；德甲高频 1Hz 赔率实证（`arXiv:2502.04321`, Table 1–4, pp. 5–16）与 Macri (2025, Table 1–7, pp. 4–11) 证实临盘 6 小时至首发揭晓窗口的跨机构同步位移具备最高信息权重，而无公开基本面支撑的局部高频脉冲则属于微观结构噪音或情绪洗盘[^bundesliga_2025_odds_info][^macri_2025_dynamic]。

源端数据库中的变盘流水常将开盘后的多笔过程变动全部标记为 `即`（即时状态）。因此，推演时必须执行**物理时间戳绝对升序公理（`ORDER BY 变盘时间 ASC`）**，并严格过滤开球后（$\ge T_{\text{kickoff}}$）的滚球数据：
- **初盘起点 $t_0 = \min(t)$**：时间最早的一笔，代表做市商纯数学模型的初始实力骨架；
- **日内极值拐点 $t_{\text{ext}}$**：开球前盘口跳档或水位达到最高/最低极值的过程节点；
- **最新定格终盘 $t_{\text{latest}} = \max(t) < T_{\text{kickoff}}$**：开球前最后一笔定格报价，代表信息完全透明后的最终风控底线。

由此定义**两段核心位移**与**极值回吐率（Revert Ratio）**：

$$\Delta_{\text{surge}} = P(t_{\text{ext}}) - P(t_0), \qquad \Delta_{\text{revert}} = P(t_{\text{latest}}) - P(t_{\text{ext}})$$

$$\text{Revert Ratio} = \frac{|\Delta_{\text{revert}}|}{|\Delta_{\text{surge}}|} = \frac{|P(t_{\text{latest}}) - P(t_{\text{ext}})|}{|P(t_{\text{ext}}) - P(t_0)|}$$

当 $\Delta_{\text{surge}}$ 与 $\Delta_{\text{revert}}$ 符号相反且 $\text{Revert Ratio} \ge 0.65$（甚至 $> 1.0$ 全额吞没初盘涨幅）**且临盘最后 3 小时（W4/W5 终局窗口）未出现反向二次派发（$\Delta_{\text{late}} \le 0$）**时，锁定单庄瞬态诱盘假动作（Head-Fake）；当 $\Delta_{\text{surge}}$ 与 $\Delta_{\text{revert}}$ 同向递进且 $\text{Revert Ratio} \approx 0$ 时，确认为持久基本面因子 $f_t$ 驱动的阶梯设防。

- **【四时点 N 型二次派发检视铁律（Late-Window Monotonicity Gate，防三时点公式失明）】**：
  当盘口在早中盘经历退盘/升水极值 $t_{\text{ext1}}$ 后，于下午或晚间（W3/W4 初期，如赛前 3~8 小时）回压至局部低水/低赔拐点 $t_{\text{ext2}}$，随后在**临盘最后 3 小时（$t_{\text{ext2}} \to t_{\text{latest}}$）再次反向拉升**时，严禁只用 $(t_0, t_{\text{ext1}}, t_{\text{latest}})$ 三时点套算表面 $\text{Revert Ratio}$！必须单独提取**第四时点末段位移**：
  $$\Delta w_{\text{late}} = w(t_{\text{latest}}) - w(t_{\text{ext2}}), \qquad \Delta O_{\text{late}} = O(t_{\text{latest}}) - O(t_{\text{ext2}})$$
  - **真假摔回防（True Head-Fake）**：在临盘最后 3 小时必须**继续压水或维持低水封口**（$\Delta w_{\text{late}} \le 0$，且终盘上盘贴水处于 $\le 0.90$ 中低水安全区）；
  - **N 型二次派发出货（Bull Trap / Late Distribution）**：哪怕按早盘 $t_{\text{ext1}}$ 算出的表面 $\text{Revert Ratio} \ge 0.65$，只要在**临盘最后 3 小时（$t_{\text{ext2}} \to t_{\text{latest}}$）方向再次反转向上**——多家主流亚盘（如皇冠 `3`、易胜博 `12`、Bet365 `8`、平博 `47`）上盘水位从晚间低点 $t_{\text{ext2}}$ 同步反抽上扬（$\Delta w_{\text{late}} \ge +0.04 \sim +0.08$ 直逼 `0.95 ~ 0.99` 满水），且必发（`2`）/尖锐欧指（`177/281/649/474`）同步从晚间低点反抽、全周期终盘仍劣化于初盘（$O(t_{\text{latest}}) > O(t_0)$，$w(t_{\text{latest}}) > w(t_0)$）——**表面 `Revert Ratio` 立即作废**！定性为“午间复位诱多 + 临场最后 3h 满水二次派发出货”，强制触发 [01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md) 的**【掩护出货算子】**！

### 1.2 盘赔微观指纹：开球前五大博弈窗口

| 时间窗口 | 距开球时间 | 市场参与者与信息特征 | 做市商核心动作与审计重点 |
| :--- | :--- | :--- | :--- |
| **1. 初盘骨架期** | 开盘 ～ 赛前 24h | 散户资金极少，纯精算模型定价 | 确立整场比赛的实力基准坐标系（均势盘、中盘或深盘） |
| **2. 早盘试探期** | 赛前 24h ～ 8h | 亚欧先动机构（皇冠/澳彩/平博）试水 | 观察单家局部试水还是多家同向微调（早期伤停外溢） |
| **3. 中盘拉扯期** | 赛前 8h ～ 3h | 散户进场，豪门信仰与舆论发酵 | **脉冲假摔（Head-Fake）高发期**：警惕虚假升盘挂满水诱买 |
| **4. 临盘洗盘期** | 赛前 3h ～ 1h | 官方 22 人首发与替补敲定，信息透明 | 按 Macri (2025) 离散时间加权模型，核查首发公布后的水位急转 |
| **5. 终局出清期** | 赛前 1h ～ 开球 | 职业大单集中出清，假动作消化完毕 | 锁定 $t_{\text{latest}}$ 净赔付底线；最后 6 小时趋势绝对优先于早盘旧题材 |

### 1.3 四大经典微观变盘形态

1. **瞬态脉冲折返（Head-Fake，Winkelmann 2026）**：
   - 指纹：中盘出现单边脉冲式升盘或冲高水位（$\Delta_{\text{surge}}$ 显著），但在临盘迅速退回原盘位并大幅压水（$\Delta_{\text{revert}}$ 反向冲抵，$t_{\text{latest}} \le t_0$）。详见 [01-head-fake](../playbooks/01-head-fake.md)。
2. **持久阶梯位移（Step-Defense，Levitt 2004）**：
   - 指纹：盘位或水位呈现单调、连续的同向台阶下移（如半球 $0.95 \to 0.90 \to$ 平半 $0.82 \to$ 平手 $0.76$），中途无反弹（$\Delta_{\text{surge}}$ 与 $\Delta_{\text{revert}}$ 同向）。代表知情资金持续打入与做市商真实削减门槛。
3. **剧烈震荡洗盘（Volatility Wash）**：
   - 指纹：盘口在相邻两档之间来回跳动 4 次以上，水位高低剧烈交替。做市商通过双向震仓打乱散户持仓信心，驱使资金向中间平局或对立端分流。详见 [08-late-whipsaw-wash](../playbooks/08-late-whipsaw-wash.md)。
4. **死锁不动泄洪（Static Lock）**：
   - 指纹：胜负两头赔率或亚盘剧烈拉锯，唯独平赔或让平赔率全程死锁不动。死锁项往往是做市商精算完毕的安全对冲泄洪池。详见 [05-draw-compression-lock](../playbooks/05-draw-compression-lock.md)。

### 1.4 高频 1Hz 微观结构与零预感基准定理（Winkelmann & Deutscher 2025; Winkelmann et al. 2026）

将博彩市场视为固定截止日（比赛终场哨响）的或有权利要求金融市场（Sauer, 1998; Thaler & Ziemba, 1988），Winkelmann & Deutscher (2025, pp. 3–16) 对顶级联赛全季 306 场比赛（剔除 17 场 0:0 后共 289 场有球赛果、256 场第 6 分钟后首球样本，合 9,425 个 0:0 观测分钟）及 Winkelmann et al. (2026, pp. 6–19) 对次级联赛 3 个赛季 1,097 场比赛（双视角镜像合 235,882 个观测分钟）的 1Hz 原始高频数据进行了计量解剖，确立三大做市商微观铁律[^bundesliga_2025_odds_info][^winkelmann_2026_anomaly]：

1. **首球决定性权重与上半场集聚**：在 289 场有进球的比赛中，率先攻入首球的球队最终获胜占 **70.6%**（204 场），被对手逆转占 **10.0%**（29 场），平局占 **19.4%**（56 场），且约 **75%** 的首球发生在上半场[^bundesliga_2025_odds_info]。
2. **做市商刚性轨道 vs 彩民高自相关波动**：在无红牌、无进球的僵局期，做市商赔率具有高度刚性（Rigidity），严格遵循由赛前隐含胜率与剩余时间决定的平滑衰减曲线；而彩民注额（Stakes）则受底层连续隐状态 $s_t$（持续性参数 $\hat{\phi} \approx 0.974\text{--}0.986$）支配，呈现极强的序列自相关与集群脉冲[^bundesliga_2025_odds_info][^winkelmann_2026_anomaly]。
3. **进球零预感定理（No-Anticipation Benchmark）**：在控制赛前隐含胜率、红牌及每分钟累积期望进球差速率（$\text{xgdiff}_{it}/t_{it}$）后，距离首球破门倒计时倒数项 $\text{mintogoal}_{it}^{-1} = 1/(T_i - t)$ 在做市商赔率回归（Model 4: $\hat{\beta}_8 = -0.005, 95\%\text{ CI } [-0.012, 0.002]$）与彩民注额状态空间回归（Final SSM: $\hat{\beta}_8 = 0.096, 95\%\text{ CI } [-0.031, 0.222]$）中均不显著[^bundesliga_2025_odds_info]。这证明合法公开市场无法凭空“预感进球”；反之，任何在无公开技战术或阵容触发条件下偏离状态空间基线的极端盘赔/注额异动，必属做市商主动诱导洗盘或非对称异常资金冲击[^winkelmann_2026_anomaly]。

---

## 二、数学模型、定理与核心公式推导

### 2.1 状态空间对数赔率因子分解与卡尔曼滤波异常检测（Winkelmann et al. 2026）

为分离全市场基本面共识位移与单一机构的瞬态诱盘/异常冲击，设机构 $i \in \{1, \dots, N\}$ 在离散时间步 $t \in \{1, \dots, T\}$ 的对数赔率（或经跨栏转换后的对数注额流）为 $y_{it}$，建立动态因子状态空间模型（Dynamic Factor State-Space Model）[^winkelmann_2026_anomaly]：

1. **量测方程（Measurement Equation）**：
   $$y_{it} = \mu_i + \beta_i f_t + \boldsymbol{\gamma}' \mathbf{x}_{it} + e_{it}, \quad i = 1, \dots, N, \quad t = 1, \dots, T$$
   其中 $\mu_i$ 为机构 $i$ 的基准截距（抽水与水位偏置），$f_t$ 为不可观测的全市场共同基本面因子（Common Market Factor），$\beta_i$ 为机构 $i$ 对基本面因子的载荷系数（尖锐机构平博 $\beta_{\text{sharp}} \approx 1$），$\mathbf{x}_{it}$ 为外生可观测协变量向量，$e_{it}$ 为机构特定瞬态冲击（Idiosyncratic Shock）。

2. **状态转移方程（Transition Equations — 持久随机游走 vs 瞬态 AR(1) 衰减）**：
   共同基本面因子 $f_t$ 遵循随机游走（持久吸收真实阵容、伤停与聪明钱信息），而单庄特定冲击 $e_{it}$ 遵循平稳自回归 AR(1) 过程（脉冲后向均值回吐）：
   $$f_t = f_{t-1} + \eta_t, \qquad \eta_t \sim \mathcal{N}(0, \sigma_\eta^2)$$
   $$e_{it} = \phi_i e_{i,t-1} + \varepsilon_{it}, \qquad \varepsilon_{it} \sim \mathcal{N}(0, \sigma_{\varepsilon, i}^2), \quad |\phi_i| < 1$$

3. **卡尔曼滤波（Kalman Filter）与平滑器（Kalman Smoother）标准化创新异常检验统计量**：
   将状态向量记为 $\boldsymbol{\alpha}_t = (f_t, e_{1t}, \dots, e_{Nt})'$，状态转移矩阵为 $\mathbf{T}$，系统矩阵为 $\mathbf{Z}_t$。给定截至 $t-1$ 的信息集 $\mathcal{F}_{t-1}$，一步超前预测误差（One-step-ahead Innovation）及其协方差矩阵为：
   $$\mathbf{v}_t = \mathbf{y}_t - \mathbf{Z}_t \hat{\boldsymbol{\alpha}}_{t|t-1}, \qquad \mathbf{F}_t = \mathbf{Z}_t \mathbf{P}_{t|t-1} \mathbf{Z}_t' + \mathbf{H}_t$$
   定义机构 $i$ 在时刻 $t$ 的**标准化预测创新统计量（Standardized Innovation / Anomaly Z-Score）**与**结构性状态冲击残差（Smoothed State Shock）**：
   $$z_{it}^{\text{innov}} = \frac{v_{it}}{\sqrt{F_{ii,t}}} \sim \mathcal{N}(0, 1), \qquad u_{it}^{\text{state}} = \frac{\hat{\varepsilon}_{it|T}}{\sqrt{\text{Var}(\hat{\varepsilon}_{it|T})}}$$
   - 当全市场多机构同步出现 $|f_t - f_{t-1}| / \sigma_\eta > 2.58$ 且 $|e_{it}|$ 极小时：**真实基本面重定价（Resonant Defense）**；
   - 当仅单一商业机构出现 $|z_{it}^{\text{innov}}| > 3.0$ 而全市场共同因子 $\Delta f_t \approx 0$，随后按 $\phi_i^k$ 衰减回吐：**脉冲假摔诱盘（Head-Fake）或局部异常订单冲击**[^winkelmann_2026_anomaly]。

### 2.2 两部跨栏对数正态 ARX(1) 状态空间模型与 HMM 网格似然逼近（Winkelmann et al. 2026）

针对每分钟球队绝对折算注额 $y_t = \text{staketeam}_{ijt} \ge 0$（含 $9.4\%$ 市场开放期零注额与 $9.8\%$ 封盘期），Winkelmann et al. (2026, pp. 13–18, Equations 1–2) 建立了包含惊讶度进球冲击的两部跨栏状态空间模型（Hurdle Log-Normal ARX(1) SSM）[^winkelmann_2026_anomaly]：

1. **零注额跨栏概率方程（Gini 胜负悬念度驱动）**：
   设三项去水隐含概率的基尼系数为 $\text{Gini}_t \in [0, 1]$（$\text{Gini}_t$ 越接近 $1$ 代表比赛胜负越无悬念，空注率越高，相关系数 $r = 0.41$）。当市场开放（$\text{open}_t = 1$）时，零注额概率 $\pi_t = \Pr(y_t = 0)$ 为：
   $$\pi_t = \text{logit}^{-1}\left(\alpha_0 + \alpha_1 \text{Gini}_t + \alpha_2 \text{Gini}_t^2 + \alpha_3 \text{minute}_t + \alpha_4 \text{minute}_t \cdot \text{Gini}_t + \alpha_5 \text{minute}_t \cdot \text{Gini}_t^2\right)$$

2. **正注额对数正态观测方程与 ARX(1) 隐状态方程**：
   $$\log(y_t) \mid (y_t > 0) \sim \mathcal{N}(\mu_t, \sigma), \qquad \mu_t = \nu_t + s_t$$
   $$\nu_t = \beta_0 + \beta_1 \text{avg\_stakes\_team} + \beta_2 \text{improbteam\_start} + \beta_3 \text{redcard\_team}_t + \beta_4 \text{redcard\_opponent}_t + \beta_5 \text{scorediff\_team}_t + \beta_6 \text{minute}_t + \beta_7 \text{minute}_t^2 + \beta_8 \text{halftime}_t$$
   $$s_t = \phi s_{t-1} + \sum_{w=1}^3 \omega_w \frac{I_w}{\text{goal\_team}_t^{(w)}} + \omega_4 \text{xg\_diff}_t + \omega_5 \text{halftime}_t + \sigma_s \epsilon_t, \qquad \epsilon_t \sim \mathcal{N}(0, 1)$$
   其中 $w \in \{1, 2, 3\}$ 按进球方赛前隐含胜率 $p_{\text{pre}}$ 将进球划分为**冷门惊奇进球（$w=1, p_{\text{pre}} \le 0.25$）**、**次惊奇进球（$w=2, 0.25 < p_{\text{pre}} \le 0.50$）**与**热门预期内进球（$w=3, p_{\text{pre}} > 0.50$）**，$\text{goal\_team}_t^{(w)}$ 为距该类进球发生后流逝的分钟数。

3. **Kitagawa 高维积分离散化与 HMM 前向递归算法（Equations 1–2）**：
   精确似然函数需计算 $T$ 重积分：
   $$L_T(\Theta) = \int \cdots \int f(s_1) f(y_1 \mid s_1, x_1^{(1)}) \prod_{t=2}^T f(s_t \mid s_{t-1}, x_t^{(2)}) f(y_t \mid s_t, x_t^{(1)}) \, ds_T \dots ds_1 \tag{1}$$
   将连续隐状态区间 $[-b_0, b_m]$（取 $[-3, 3]$）划分为 $m$ 个等宽网格 $B_i = (b_{i-1}, b_i)$（步长 $h = (b_m - b_0)/m$，中点 $b_i^*$，取 $m=95 \sim 100$），转化为复杂度 $\mathcal{O}(T m^2)$ 的隐马尔可夫矩阵连乘：
   $$L_T(\Theta) \approx h^T \sum_{i_1=1}^m \cdots \sum_{i_T=1}^m f(b_{i_1}^*) f(y_1 \mid b_{i_1}^*, x_1^{(1)}) \prod_{t=2}^T f(b_{i_t}^* \mid b_{i_{t-1}}^*, x_t^{(2)}) f(y_t \mid b_{i_t}^*, x_t^{(1)}) = \boldsymbol{\delta} \mathbf{P}(y_1) \boldsymbol{\Gamma} \mathbf{P}(y_2) \cdots \boldsymbol{\Gamma} \mathbf{P}(y_T) \mathbf{1} \tag{2}$$

### 2.3 德甲 1Hz 进球倒计时回归与零一膨胀 Beta 状态空间模型（Winkelmann & Deutscher 2025）

1. **去水隐含概率与做市商四阶递进回归方程（Equations 1–4, pp. 5, 9–11）**：
   去水隐含概率定义为 $\text{improb}_{itj} = \frac{1/O_{itj}}{1/O_{ith} + 1/O_{itd} + 1/O_{ita}}$。记首球破门方在分钟 $t$ 的场内隐含胜率条件期望为 $\mathbb{E}(\text{improb}_{it}) = \nu_{it}$，距离首球破门的倒计时分钟数为 $\text{mintogoal}_{it} = T_i - t$，四阶检验模型为[^bundesliga_2025_odds_info]：
   $$\text{Model 1: } \nu_{it} = \beta_0 + \beta_1 \cdot \text{improbpre}_{t} \tag{3}$$
   $$\text{Model 2: } \nu_{it} = \beta_0 + \beta_1 \cdot \text{improbpre}_i + \beta_2 \cdot t_{it} + \beta_3 \cdot t_{it}^2 + \beta_4 \cdot \text{improbpre}_i \cdot t_{it} \tag{4}$$
   $$\text{Model 3: } \nu_{it} = \text{Model 2} + \beta_5 \cdot \text{redcardteam}_{it} + \beta_6 \cdot \text{redcardopp}_{it} + \beta_7 \cdot \frac{\text{xgdiff}_{it}}{t_{it}} \tag{5}$$
   $$\text{Model 4: } \nu_{it} = \text{Model 3} + \beta_8 \cdot \text{mintogoal}_{it}^{-1} \tag{6}$$

2. **彩民相对注额零一膨胀 Beta 状态空间方程（BEINF-SSM, Equation 5, pp. 13–15）**：
   对每分钟首球破门方相对注额占比 $y_t = \text{stakerel}_{it} \in [0, 1]$，采用三参数混合密度 $y_t \sim \text{BEINF}(\mu_t, \sigma, \pi, \lambda)$（其中 $\Pr(y_t=0)=\pi, \Pr(y_t=1)=\lambda$，开区间 $(0,1)$ 内服从精度为 $\gamma = \frac{\mu(1-\mu)}{\sigma^2}-1$ 的 Beta 分布），条件均值 $\mu_{it} = \text{logit}^{-1}(\nu_{it} + s_t)$ 耦合 AR(1) 隐状态 $s_t = \phi s_{t-1} + \sigma_s \epsilon_t$ 与线性预测子[^bundesliga_2025_odds_info]：
   $$\nu_{it} = \beta_0 + \beta_1 \cdot \text{improbpre}_i + \beta_2 \cdot t_{it} + \beta_3 \cdot \text{redcardteam}_{it} + \beta_4 \cdot \text{redcardopp}_{it} + \beta_5 \cdot \text{home}_t + \beta_6 \cdot \text{volumediff}_t + \beta_7 \cdot \frac{\text{xgdiff}_{it}}{t_{it}} + \beta_8 \cdot \text{mintogoal}_{it}^{-1} \tag{7}$$

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 为保持主概念卡聚焦五窗口切片、卡尔曼状态空间共同因子 $f_t$ vs 单庄冲击 $e_{it}$ 与十步推演落地（`< 46,080` B 单次零截断直读），Winkelmann et al. (2026) 与 Winkelmann & Deutscher (2025) 全部高频回归实证表（Tables 1–8）已无损剥离至同源 OKF 证据子卡，按需直读：
> - **Winkelmann (2025, 2026) Tables 1–8 & Figure 2**（235,882 分钟跨栏状态空间回归表、德甲 1Hz 进球倒计时零预感检验表与 18 俱乐部注额相关性矩阵）：[02-winkelmann-empirical-tables](evidence/02-winkelmann-empirical-tables.md)

### 图 3.3A：卡尔曼共同市场因子 $f_t$ vs 单庄瞬态诱盘冲击 $e_{it}$ 分离轨迹（Winkelmann et al. 2026, Figures 1–3 核心实操矩阵）

| 时间窗口节点 | 全市场共同因子 $f_t$ (基本面基准) | 单一商业机构冲击 $e_{it}$ (Head-Fake 轨迹) | 标准化创新 $\lvert z_{it}^{\text{innov}} \rvert$ | 0:0 僵局期每分钟平均折算注额 ($y_t$) | 做市商盘赔定性与操盘裁决 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **开盘/早盘 ($t_0 \sim T-12\text{h}$)** | $0.00 \to +0.02$ (平稳锚定) | $0.00 \to +0.01$ (白噪音波动) | $0.35 < 1.96$ | $1.85 \to 0.95$ (早盘首峰回落) | 初盘实力骨架确立，无异常信息冲击 |
| **中盘拉扯期 ($T-6\text{h} \sim T-2\text{h}$)** | $+0.02 \to +0.03$ (平博纹丝不动) | **$+0.01 \to +0.24$ (单庄虚升诱买)** | **$3.42 > 3.00$ (触发警报)** | $0.90 \to 1.15$ (散户跟风追入) | **瞬态诱盘脉冲（Head-Fake）**：仅商业庄孤立异动 |
| **中场/首发窗口 (Halftime / $T-1\text{h}$)** | $+0.03 \to -0.11$ (真实方向显露) | $+0.24 \to +0.05$ (按 $\phi^k$ 快速回吐) | $2.15$ (回归过程) | **$1.15 \to 1.42$ (+23.7% 脉冲)** | 释放早期泡沫，$\Delta_{\text{revert}}$ 反向吞没 $\Delta_{\text{surge}}$ |
| **终局/尾盘 ($T-15\text{m}$ / $75\text{--}90\text{m}$)** | **$-0.11 \to -0.28$ (全流派共振下砸)** | $+0.05 \to 0.00$ (瞬态冲击完全消散) | $0.60$ (全网对齐) | $1.42 \to 1.92$ (尾盘二次洪峰) | **持久阶梯位移（Step-Defense）**：锁定 $t_{\text{latest}}$ 底牌 |

---

## 四、十步推演与赛后复盘执行落点

1. **推演第 1 步（物理时间戳锚定与三时点提取）**：
   强制按 `ORDER BY 变盘时间 ASC` 提取初盘 $t_0$、极值拐点 $t_{\text{ext}}$ 与赛前定格终盘 $t_{\text{latest}} < T_{\text{kickoff}}$，严禁读取网页行号或混入开球后滚球记录。
2. **推演第 2 步与第 3 步（欧亚三时点两段位移与卡尔曼因子辨析）**：
   计算平博（`177/47`）与主流商业机构的 $\Delta_{\text{surge}}$、$\Delta_{\text{revert}}$ 及 $\text{Revert Ratio}$。若商业庄中盘大幅升水/降赔而平博不动（共同因子 $\Delta f_t \approx 0$，单庄冲击 $e_{it}$ 突出），且临盘回吐率 $\text{Revert Ratio} \ge 0.65$，直接触发 [01-head-fake](../playbooks/01-head-fake.md) 或 [08-late-whipsaw-wash](../playbooks/08-late-whipsaw-wash.md)。
3. **推演第 6 步与第 8 步（首发窗口时间加权与伤停不背锅律）**：
   在赛前 1–6 小时（窗口 4/5）结合 [09-bayesian-time-weighted-lineup-dynamics](09-bayesian-time-weighted-lineup-dynamics.md) 审计首发敲定后的真实资金流向；凡临盘共同因子 $f_t$ 逆公开伤停利空而刚性设防，100% 认定伤停已被初盘消化或用作诱空题材。
4. **赛后复盘步骤 4b-② 与 4c-②（时序拐点归因审计）**：
   回检赛前契约卡记录的 `delta_p_pin` 与 `revert_ratio`，核查是否将中盘瞬态脉冲 $e_{it}$ 误判为持久趋势 $f_t$，或是否在临盘 6 小时结构性折返后仍犯早盘锚定偏见。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **禁止伪造变盘节点**：源端数据库某机构只有 2 行变盘记录时，如实按 2 行分析（此时 $t_{\text{ext}}$ 退化为端点，$\Delta_{\text{revert}} = 0$），严禁为了凑齐“五阶段表格”而凭空编造中间时间戳。
2. **禁止早盘锚定偏见**：当临盘 6 小时（$t_{\text{ext}} \to t_{\text{latest}}$）发生跨流派同步的结构性反向折返时，早盘的旧叙事立即作废，严禁刻舟求剑沿用早盘方向。
3. **禁止将微观噪音神化为进球预感**：依据 Winkelmann & Deutscher (2025) 零预感定理，无基本面与跨市场支撑的孤立微幅跳水（$|P_{\text{devig}}| < 1.0\%$）属于正常抽水压缩或散户随机簇拥，严禁脑补“内幕消息”。
4. **高悬念失衡与封盘边界**：当比赛进入深盘极端失衡（$\text{Gini}_t \to 1$）或临场突发事件封盘期（$\text{open}_t = 0$）时，单分钟相对注额易受极小分母扭曲，必须以平博与欧陆哨兵的持久水位底线为准。
5. **关联概念与战法**：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)、[03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)、[05-forecast-evaluation-and-bias-audit](05-forecast-evaluation-and-bias-audit.md)、[08-dynamic-goal-processes-and-skellam-coupling](08-dynamic-goal-processes-and-skellam-coupling.md)、[09-bayesian-time-weighted-lineup-dynamics](09-bayesian-time-weighted-lineup-dynamics.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^winkelmann_2026_anomaly]: Winkelmann, Vienken, Deutscher & Langrock (2026), *Betting Against Integrity: Identifying Match-Fixing Through In-Play Market Dynamics* (`arXiv:2605.30209`), pp. 4–18；见 [02-winkelmann-empirical-tables](evidence/02-winkelmann-empirical-tables.md)。
[^bundesliga_2025_odds_info]: Winkelmann & Deutscher (2025), *Do Betting Markets Sense a Goal Coming? Evidence from the German Bundesliga* (`arXiv:2502.04321`), pp. 4–16；见 [02-winkelmann-empirical-tables](evidence/02-winkelmann-empirical-tables.md)。
[^macri_2025_dynamic]: Macri Demartino, Egidi & Torelli (2025), *Bayesian Time-Weighted Dynamic Models for Football Match Prediction* (`arXiv:2508.05891`), pp. 4–11；见 [09-macri-empirical-tables](evidence/09-macri-empirical-tables.md)。
[^levitt_2004_bookmaker]: Levitt (2004), *Why Are Gambling Markets Organised So Differently from Financial Markets?* (`NBER w9422`), pp. 10–22；见 [06-levitt-andrikogiannopoulou-empirical-tables](evidence/06-levitt-andrikogiannopoulou-empirical-tables.md)。
[^andrikogiannopoulou_2011_bias]: Andrikogiannopoulou & Papakonstantinou (2011), *Market Efficiency and Behavioral Biases in the Sports Betting Market* (`SSRN 1786559`), pp. 11–20；见 [06-levitt-andrikogiannopoulou-empirical-tables](evidence/06-levitt-andrikogiannopoulou-empirical-tables.md)。
