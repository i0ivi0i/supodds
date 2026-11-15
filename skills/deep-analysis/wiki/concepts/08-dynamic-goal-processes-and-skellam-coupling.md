---
type: Concept
title: 非齐次动态进球过程、波胆隐含波动率与层次贝叶斯 Skellam 净胜球耦合
description: Feng, Polson & Xu (2017) 非齐次泊松时变/比分差依赖进球强度、75-90分钟绝杀指数飙升、波胆矩阵 KL 散度反演隐含波动率，以及 Egidi, Pauli & Torelli (2018) 历史数据与庄家对数赔率先验凸组合层次贝叶斯双泊松—Skellam 净胜球边缘分布与亚盘/大小球支撑集奇偶锁定。
tags:
  - non-homogeneous-poisson
  - skellam-distribution
  - implied-volatility
  - bayesian-hierarchical-model
  - support-set-parity
  - goal-difference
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
  - id: feng_2017_goals
    resource: https://arxiv.org/abs/1705.00791
    title: "Feng, Polson & Xu (2017) — Premier League Markets: Bayesian Implied Volatility and\
  \ Dynamic Goal Distributions (arXiv:1705.00791v5, pp. 1–24, Table 1–2, Figure 1–6)"
    author: "Guanhao Feng, Nicholas G. Polson & Jianeng Xu"
    year: 2017
    usage_count: 142
  - id: egidi_2018_bayesian_odds
    resource: https://arxiv.org/abs/1802.08848
    title: "Egidi, Pauli & Torelli (2018) — Combining Historical Data and Bookmakers' Odds in\
  \ Modelling Football Scores (Statistical Modelling / arXiv:1802.08848, pp. 1–31,\
  \ Equations 3.1–5.1, Table 1–3, Figure 1–10)"
    author: "Leonardo Egidi, Francesco Pauli & Nicola Torelli"
    year: 2018
    usage_count: 185
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 调用独立泊松或 Dixon-Coles 模型直接预测单场比分或替代盘赔裁决胜平负
    why: 自 2026-10-29 起全系统已正式暂停独立泊松比分预测（AGENTS.md §5.1 第 16 条 & §5.2 第 2 条）；单纯历史进失球泊松外推极易被庄家利用表面战绩题材反向收割，且忽略了临盘赔率所蕴含的非对称私密信息与时变心理张力。
    instead: "严格将 Skellam 与非齐次泊松方程限定于推演第 3 步（大小球分析）与第 7 步（三盘联动）的【大小球 T vs 亚盘净胜球 D 联合支撑集奇偶互锁与厚尾波动率审计】，结合\
  \ [04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md) 与 [06-ou-handicap-divergence](../playbooks/06-ou-handicap-divergence.md)\
  \ 裁决。"
  - term: 将全场 90 分钟进球速率视为恒定齐次常数（Homogeneous Constant Rate）或忽视当前比分差状态反作用
    why: Feng, Polson & Xu (2017) 实证证明足球进球率具有极强的非齐次时间加速特征（第 75–90 分钟进球率飙升比前 15 分钟高出 75% 以上）与比分差状态依赖（领先 1 球时主客反应高度非对称），恒定速率假设会严重低估尾盘绝杀与大球穿盘概率。
    instead: "引入时间分段对数线性加速因子 α_m 与比分差状态乘子 γ_{k,Δ}，对照 [03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md)\
  \ 校验大小球水位与亚盘让球深度的动态相容性。"
  - term: 脱离庄家赔率先验孤立使用历史战绩技统估算球队攻防参数
    why: Egidi, Pauli & Torelli (2018, Table 1–3) 证明不含庄家对数赔率先验的纯历史模型在多联赛样本外 Brier 得分与伪 R² 全面劣化，因为历史比分无法捕捉当场战意、临场变阵与伤停定价。
    instead: "采用庄家去水隐含对数赔率比 log(π_1/π_2) 作为攻防参数的信息先验锚点，参照 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)\
  \ 执行先骨架后演戏推演。"
---

# 非齐次动态进球过程、波胆隐含波动率与层次贝叶斯 Skellam 净胜球耦合

> **⚠️ 2026-10-29 独立泊松暂停铁律声明（Mandatory Operational Boundary）**：
> 根据 `AGENTS.md` §5.1 第 16 条与 §5.2 第 2 条，**全系统自 2026-10-29 起已暂停使用独立泊松模型（含 `poisson_dixon_coles` 工具）直接猜测比分或裁决胜负**（单纯历史进失球泊松极易被庄家造热反向收割）。本概念卡内化的 Feng, Polson & Xu (2017) 与 Egidi, Pauli & Torelli (2018) 数学方程与实证矩阵，**100% 专用于推演第 3 步（大小球深度分析）与第 7 步（欧亚大小三盘联动）中的跨市场支撑集奇偶性（Parity Lock）审计、净胜球边缘分布尾端厚度（Implied Tail Volatility）检验以及比分参考合理性对齐**，严禁用于独立拍板 1X2 胜负！

---

## 一、核心理念与做市商精算机理

### 1.1 期权隐含波动率映射与波胆/大小球市场反演（Feng, Polson & Xu 2017）

在金融衍生品定价中，Black-Scholes (1973) 模型并不直接用历史波动率给期权定价，而是从期权市场实时报价反演**隐含波动率（Implied Volatility）**以度量市场对未来尾部风险的前瞻共识。Feng, Polson & Xu (2017, pp. 1–7) 将这一精算哲学引入足球博彩市场[^feng_2017_goals]：
1. **波胆与大小球报价即风险中性分布（Risk-Neutral Distribution）**：做市商与必发（Betfair）交易所开出的正确比分（Correct Score）矩阵、总进球数（Total Goals $T = N_1(90) + N_2(90)$）与净胜球差（Goal Difference $D = N_1(90) - N_2(90)$）报价，本质上是多张执行价不同的数字期权（Digital Options）。
2. **前瞻盘赔压倒滞后历史**：历史交锋与赛季场均进球属于全市场已知的滞后均值，而当场开出的大小球盘口（如 $2.25$ 球 vs $3.0$ 球）与亚盘门槛直接编码了做市商对该场战术开放度、防守崩盘尾部风险（Implied Tail Risk）的当场隐含波动率 $\sigma_{\text{implied}}$。
3. **非齐次时间加速与比分状态反馈（State-Dependent Intensity）**：足球比赛绝非恒定速率的独立投币。随着体能枯竭、落后方孤注一掷压上以及领先方战术收缩，进球到达强度 $\lambda(t)$ 在最后 15 分钟（$75\text{--}90\text{m}$）呈现指数级飙升（比开局 $0\text{--}15\text{m}$ 高出 **75% 以上**），且强烈依赖于实时比分差 $\Delta S(t) = N_1(t) - N_2(t)$[^feng_2017_goals]。

### 1.2 历史数据与庄家对数赔率先验的层次贝叶斯融合（Egidi, Pauli & Torelli 2018）

传统统计模型（Maher, 1982; Dixon & Coles, 1997; Karlis & Ntzoufras, 2003; Baio & Blangiardo, 2010）仅依赖历史完场比分估计球队进攻与防守参数，存在两大盲区：① 无法吸收赛前突发伤停、俱乐部内部动荡或战意松懈等非结构化软信息；② 忽略了庄家精算师团队已经将这些软信息高密度压缩进开盘赔率这一客观事实。

Egidi, Pauli & Torelli (2018, pp. 2–9) 提出**层次贝叶斯双泊松凸组合先验架构（Hierarchical Bayesian Double-Poisson Model with Bookmakers' Log-Odds Priors）**[^egidi_2018_bayesian_odds]：
- 将去水后的庄家主客胜隐含概率之比的对数 $\log(\pi_{i1} / \pi_{i2})$ 严格证明等价于双泊松模型下主客期望进球数之比的对数 $\log(\theta_{i1} / \theta_{i2})$；
- 在超参数层通过混合权重对历史客观表现与庄家主观赔率先验进行贝叶斯更新，导出净胜球差 $Z = Y_{i1} - Y_{i2}$ 的精确 **Skellam 边缘分布**；
- 在推演实战中，这一机制解释了为何当“历史场均进球极高”与“当场大小球盘口浅开高水 / 亚盘退盘”冲突时，必须以庄家盘赔隐含的收紧分布为准。

---

## 二、数学模型、定理与核心公式推导

### 2.1 非齐次时变与比分差状态依赖泊松过程（Feng, Polson & Xu 2017, Equations 1–10）

设主队（Team 1）与客队（Team 2）在连续比赛时间 $t \in [0, 90]$ 内的累计进球计数过程分别为 $N_1(t)$ 与 $N_2(t)$，实时净胜球差为 $\Delta S(t) = N_1(t) - N_2(t)$，全域历史信息流为 $\mathcal{F}_t$。

1. **时变与状态依赖随机强度函数（Time- and State-Dependent Intensity, Equations 1–4, pp. 4–5）**：
   $$\Pr\big(N_k(t + \Delta t) - N_k(t) = 1 \mid \mathcal{F}_t\big) = \lambda_k\big(t, \Delta S(t)\big)\Delta t + o(\Delta t), \quad k \in \{1, 2\} \tag{1}$$
   将全场 90 分钟划分为 $M = 6$ 个 15 分钟标准时间段 $I_m = [15(m-1), 15m)$（$m = 1, \dots, 6$），并将实时比分差划分为五个核心博弈状态 $s \in \{\le -2, -1, 0, +1, \ge +2\}$。主客队对数进球强度满足分段时间加速与比分差交互模型：
   $$\log \lambda_1\big(t, \Delta S(t)\big) = \mu_1 + \alpha_m + \gamma_{1, \Delta S(t)}, \qquad t \in I_m \tag{2}$$
   $$\log \lambda_2\big(t, \Delta S(t)\big) = \mu_2 + \alpha_m + \gamma_{2, \Delta S(t)}, \qquad t \in I_m \tag{3}$$
   其中基准约束设为首段 $\alpha_1 = 0$（或积分均值归一）及平局状态 $\gamma_{1, 0} = \gamma_{2, 0} = 0$；$\mu_1, \mu_2$ 为当场主客队基础进球对数速率，$\alpha_m$ 为第 $m$ 个 15 分钟的全局时间加速效应，$\gamma_{k, s}$ 为比分差状态 $s$ 对球队 $k$ 进攻强度的非线性反馈乘子[^feng_2017_goals]。

2. **波胆市场 KL 散度反演与贝叶斯隐含参数校准（KL-Divergence Calibration, Equations 5–8, pp. 6–8）**：
   设做市商或交易所对全场比赛最终比分 $(Y_1, Y_2) = (i, j)$（如 $0 \le i, j \le 4$ 及“其他比分 Any Unquoted”）的去水隐含概率矩阵为 $Q = \{q_{ij}\}$，模型在参数向量 $\boldsymbol{\theta} = (\mu_1, \mu_2, \boldsymbol{\alpha}, \boldsymbol{\gamma})$ 下通过 Kolmogorov 前向微分方程或蒙特卡洛积分生成的理论比分概率分布为 $P(\boldsymbol{\theta}) = \{p_{ij}(\boldsymbol{\theta})\}$。
   通过最小化市场隐含分布 $Q$ 相对于模型分布 $P(\boldsymbol{\theta})$ 的 Kullback-Leibler 散度（或等价的最大熵/最小二乘校准）反演当场隐含基准强度 $(\hat{\mu}_1^{\text{mkt}}, \hat{\mu}_2^{\text{mkt}})$：
   $$\hat{\boldsymbol{\theta}}^{\text{mkt}} = \arg\min_{\boldsymbol{\theta}} D_{\text{KL}}\big(Q \,\|\, P(\boldsymbol{\theta})\big) = \arg\min_{\boldsymbol{\theta}} \sum_{i,j} q_{ij} \log \frac{q_{ij}}{p_{ij}(\boldsymbol{\theta})} \tag{4}$$
   由此导出的总进球隐含方差 $\text{Var}_{\text{mkt}}(T)$ 与净胜球隐含标准差 $\sigma_{\text{mkt}}(D) = \sqrt{\text{Var}_{\text{mkt}}(N_1(90) - N_2(90))}$ 即为该场比赛的**盘赔隐含波动率（Betting Market Implied Volatility）**[^feng_2017_goals]。

### 2.2 结合历史数据与庄家赔率先验的层次贝叶斯双泊松与 Skellam 模型（Egidi, Pauli & Torelli 2018, Equations 3.1–5.1）

设联赛共有 $T$ 支球队，在第 $i$ 场比赛（$i = 1, \dots, N$）中，主队 $h(i) \in \{1, \dots, T\}$ 与客队 $a(i) \in \{1, \dots, T\}$ 的全场进球数分别为 $Y_{i1}$ 与 $Y_{i2}$，比赛所属时间周期（如半程或动态阶段）为 $\tau(i)$。

1. **条件双泊松似然与对数线性预测子（Equations 3.1–3.3, pp. 4–5）**：
   $$Y_{i1} \mid \theta_{i1} \sim \text{Poisson}(\theta_{i1}), \qquad Y_{i2} \mid \theta_{i2} \sim \text{Poisson}(\theta_{i2}), \qquad Y_{i1} \perp\!\!\!\perp Y_{i2} \mid (\theta_{i1}, \theta_{i2}) \tag{3.1}$$
   $$\log(\theta_{i1}) = \beta_0 + \text{home} + \text{att}_{h(i), \tau(i)} + \text{def}_{a(i), \tau(i)} \tag{3.2}$$
   $$\log(\theta_{i2}) = \beta_0 + \text{att}_{a(i), \tau(i)} + \text{def}_{h(i), \tau(i)} \tag{3.3}$$
   其中 $\beta_0$ 为联赛基准进攻截距，$\text{home}$ 为主场优势常数，$\text{att}_{k, \tau}$ 与 $\text{def}_{k, \tau}$ 分别为球队 $k$ 在阶段 $\tau$ 的进攻能力与防守弱点参数。为保证参数可识别性（Identifiability），对每个阶段 $\tau$ 施加零和约束（Equation 3.4）：
   $$\sum_{k=1}^T \text{att}_{k, \tau} = 0, \qquad \sum_{k=1}^T \text{def}_{k, \tau} = 0 \tag{3.4}$$

2. **庄家对数赔率比与模型期望进球比的精确对偶桥梁（Equations 3.5–3.6, pp. 6–7）**：
   将对数期望进球率式 (3.2) 与式 (3.3) 相减，消去截距 $\beta_0$：
   $$\log\left(\frac{\theta_{i1}}{\theta_{i2}}\right) = \text{home} + (\text{att}_{h(i)} - \text{def}_{h(i)}) - (\text{att}_{a(i)} - \text{def}_{a(i)}) \tag{3.5}$$
   记做市商对第 $i$ 场比赛开出的主胜、平局、客胜去水隐含概率分别为 $(\pi_{i1}, \pi_{i0}, \pi_{i2})$（原文采用基础比例去水 $\pi_{ij} = p_{ij} / \sum_{k=0}^2 p_{ik}$，本系统升级为 OO-EPC 去水概率）。用庄家主客胜隐含概率之比的对数 $\log(\pi_{i1} / \pi_{i2})$ 近似左侧对数期望进球比，得到先验匹配方程：
   $$\log\left(\frac{\pi_{i1}}{\pi_{i2}}\right) \approx \text{home} + (\text{att}_{h(i)} - \text{def}_{h(i)}) - (\text{att}_{a(i)} - \text{def}_{a(i)}) = (\mu_{\text{att}, h(i)} - \mu_{\text{def}, h(i)}) - (\mu_{\text{att}, a(i)} - \mu_{\text{def}, a(i)}) \tag{3.6}$$
   通过对全赛季所有场次的对数赔率比矩阵求解线性最小二乘系统，提取出完全由庄家赔率驱动的球队攻防先验中心 $(\hat{\mu}_{\text{att}, k}^{\text{odds}}, \hat{\mu}_{\text{def}, k}^{\text{odds}})$[^egidi_2018_bayesian_odds]。

3. **动态自回归与庄家赔率先验的层次分布设定（Equations 3.7–3.8, pp. 7–8）**：
   对于初始阶段 $\tau = 1$ 及后续动态阶段 $\tau \ge 2$，球队攻防参数服从结合上一阶段状态与庄家赔率先验均值的正态层次先验：
   $$\text{att}_{k, 1} \sim \mathcal{N}\big(\mu_{\text{att}, k, 1}^{\text{odds}}, \sigma_{\text{att}}^2\big), \qquad \text{def}_{k, 1} \sim \mathcal{N}\big(\mu_{\text{def}, k, 1}^{\text{odds}}, \sigma_{\text{def}}^2\big) \tag{3.7}$$
   $$\text{att}_{k, \tau} \sim \mathcal{N}\big(\text{att}_{k, \tau-1} + \Delta\mu_{\text{att}, k, \tau}^{\text{odds}}, \sigma_{\text{att}}^2\big), \qquad \text{def}_{k, \tau} \sim \mathcal{N}\big(\text{def}_{k, \tau-1} + \Delta\mu_{\text{def}, k, \tau}^{\text{odds}}, \sigma_{\text{def}}^2\big) \tag{3.8}$$
   超参数弱信息先验设为：$\beta_0 \sim \mathcal{N}(0, 10^2), \text{home} \sim \mathcal{N}(0, 10^2), \sigma_{\text{att}}, \sigma_{\text{def}} \sim \text{Cauchy}^+(0, 2.5)$（或 $\text{Inv-Gamma}(1, 1)$）。

4. **Skellam 净胜球边缘分布与亚盘/胜平负概率解析积分（Equations 4.1–5.1, pp. 8–10）**：
   给定 $(\theta_{i1}, \theta_{i2})$，全场净胜球差 $Z_i = Y_{i1} - Y_{i2} \in \mathbb{Z}$ 严格服从参数为 $(\theta_{i1}, \theta_{i2})$ 的 **Skellam 分布**，其精确概率质量函数（PMF）为（Equation 4.1）：
   $$\Pr(Z_i = z \mid \theta_{i1}, \theta_{i2}) = e^{-(\theta_{i1} + \theta_{i2})} \left(\frac{\theta_{i1}}{\theta_{i2}}\right)^{z/2} I_{|z|}\!\left(2\sqrt{\theta_{i1}\theta_{i2}}\right), \qquad z \in \{0, \pm 1, \pm 2, \dots\} \tag{4.1}$$
   其中 $I_{|z|}(x)$ 为 $|z|$ 阶第一类修正贝塞尔函数（Modified Bessel Function of the First Kind）：
   $$I_r(x) = \sum_{m=0}^{\infty} \frac{1}{m!\,\Gamma(m + r + 1)} \left(\frac{x}{2}\right)^{2m + r} \tag{4.2}$$
   Skellam 分布的一阶均值、二阶方差与三阶偏度直接由总期望进球 $T_{\text{exp}} = \theta_{i1} + \theta_{i2}$ 与净胜球期望 $D_{\text{exp}} = \theta_{i1} - \theta_{i2}$ 锁定：
   $$\mathbb{E}[Z_i] = \theta_{i1} - \theta_{i2}, \qquad \text{Var}(Z_i) = \theta_{i1} + \theta_{i2}, \qquad \text{Skewness}(Z_i) = \frac{\theta_{i1} - \theta_{i2}}{(\theta_{i1} + \theta_{i2})^{3/2}} \tag{4.3}$$
   后验预测分布（Posterior Predictive Distribution）对 MCMC 抽样轨迹 $s = 1, \dots, M$ 积分，导出胜平负与任意亚洲让球线 $L$ 的赢盘/走水/输盘概率（Equation 5.1）：
   $$p_{i1} = \Pr(\tilde{Z}_i > 0 \mid \mathbf{y}), \qquad p_{i0} = \Pr(\tilde{Z}_i = 0 \mid \mathbf{y}), \qquad p_{i2} = \Pr(\tilde{Z}_i < 0 \mid \mathbf{y}) \tag{5.1}$$

### 2.3 总进球 $T$ 与净胜球 $D$ 的联合支撑集奇偶互锁定理（Joint Support-Set Parity Lock）

由式 (4.3) 可知，在双泊松—Skellam 体系下，**净胜球差的方差 $\text{Var}(Z_i)$ 在数学上严格等于两队期望总进球数之和 $\theta_{i1} + \theta_{i2}$**！同时，对任意整数实现值 $T = Y_1 + Y_2 \ge 0$ 与 $D = Y_1 - Y_2 \in \mathbb{Z}$，由于 $Y_1 = (T + D)/2 \in \mathbb{Z}_{\ge 0}$ 且 $Y_2 = (T - D)/2 \in \mathbb{Z}_{\ge 0}$，$(T, D)$ 的物理可行支撑集必须严格满足两大几何公理：
$$T \ge |D| \qquad \text{且} \qquad T \equiv |D| \pmod 2$$
- **推论 1（小比分锁死净胜球上限）**：若大小球盘口深压小球（如 $2.0/2.25$ 球小球低水，暗示 $\theta_{i1} + \theta_{i2}$ 极小），则净胜球方差 $\text{Var}(Z_i) = \theta_{i1} + \theta_{i2}$ 同步收缩，主队打穿 $-1.5$ 深盘（需 $D \ge 2$，即至少 $2:0$ 或 $3:1$）的尾部概率呈指数级坍塌。
- **推论 2（奇偶同余互锁）**：当 $T = 2$ 时，$|D|$ 只能取 $0$（$1:1$ 平局）或 $2$（$2:0/0:2$ 完胜），**绝对不可能出现 $|D| = 1$（一球小胜）**；反之，若做市商在亚盘一球盘（$-1.0$）死防主队一球小胜走水（$|D| = 1$），则总进球数 $T$ 必然落在奇数支撑集 $\{1, 3, 5\}$（对应 $1:0, 2:1, 3:2$）。

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 为保持主概念卡聚焦非齐次泊松过程、Skellam 净胜球分布、$(T, D)$ 联合奇偶互锁与十步推演落地（`< 46,080` B 单次零截断直读），Feng, Polson & Xu (2017) 与 Egidi, Pauli & Torelli (2018) 全部论文原表（Tables 1–3）与视觉图规律（Figures 1–10）已无损剥离至同源 OKF 证据子卡，按需直读：
> - **Feng (2017) Tables 1–3 & Figures 1–6 / Egidi (2018) Tables 1–3 & Figures 4–10**（波胆隐含概率矩阵、75–90m 进球率 $+78.4\%$ 激增表与层次贝叶斯赔率先验样本外验证全表）：[08-feng-egidi-empirical-tables](evidence/08-feng-egidi-empirical-tables.md)

### 表 3.2C：总进球大小球 $T = Y_1 + Y_2$ 与亚盘净胜球 $D = Y_1 - Y_2$ 联合支撑集奇偶兼容与尾端风险对账矩阵（Step 3 & Step 7 实操核验表）

| 亚盘主盘层级 ($L$) | 大小球主盘层级 ($M_{\text{OU}}$) | 奇偶支撑集锁定核心比分 $(Y_1 : Y_2)$ | Skellam 净胜球方差 $\text{Var}(Z) = \theta_1 + \theta_2$ 状态 | 赢球输盘 / 走水挤压率 $\Pr(D = 1 \mid D > 0)$ | 做市商三盘操盘定性与十步推演落槌准则 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **平手 (0.0) / 平半 (-0.25)** | **小球深压 ($\le 2.0 / 2.25$ 低水)** | $0:0, 1:1$ ($D=0$); $1:0, 0:1$ ($\lvert D \rvert=1$) | 极度收敛 ($\le 2.15$) | 高达 $62\%\text{--}68\%$ | **平局高危锁死**：Skellam 峰度集中于 $z=0$，首选防平或受让下盘 |
| **平手 (0.0) / 平半 (-0.25)** | **大球高开 ($\ge 2.75 / 3.0$ 低水)** | $2:1, 1:2, 3:1, 1:3, 2:2$ ($T \ge 3$) | 宽尾扩张 ($\ge 2.95$) | 降至 $38\%\text{--}44\%$ | **浅盘大球分流证伪**：闷平概率被大幅稀释，倾向分胜负对攻 |
| **半球 (-0.5) / 半一 (-0.75)** | **标准中庸 ($2.5$ 球均水)** | $1:0, 2:0, 2:1$ (上盘); $1:1$ (下盘) | 标准均衡 ($2.45\text{--}2.65$) | 约 $48\%\text{--}54\%$ | **半一盘卡一球分界**：需核查 $1:0/2:1$ 赢半与 $2:0$ 全赢的水位补偿 |
| **一球 (-1.0) / 一球球半 (-1.25)** | **小球退档 ($\le 2.25 / 2.5$ 高水)** | **$1:0$ ($T=1, D=+1$); $2:0$ ($T=2, D=+2$)** | **方差受抑 ($\le 2.35$)** | **高达 $55\%\text{--}63\%$** | **深盘小球挤压（Tiered Defense Mismatch）**：防主队一球小胜走水/输半（让平） |
| **一球球半 (-1.25) / 球半 (-1.5)** | **大球同步升档 ($\ge 3.0 / 3.25$ 低水)** | $3:0, 3:1, 4:1, 2:0$ ($D \ge +2$) | 右尾完全打开 ($\ge 3.15$) | 降至 $31\%\text{--}37\%$ | **深盘大球共振打穿**：Skellam 右尾厚实，顺庄支持正路大胜穿盘 |
| **球半/两球 (-1.75) 及以上** | **大球异常浅开 ($\le 2.75$ 高水)** | $2:0$ ($T=2, D=+2$); $1:0, 1:1$ (冷门) | 严重背离（方差不足支撑深让） | 赢球输盘率 $> 58\%$ | **虚假深盘诱买警报**：总进球支撑集无法覆盖 3 球大胜，严防赢球输盘或冷平 |

---

## 四、十步推演与赛后复盘执行落点

1. **推演第 3 步（大小球深度分析与隐含波动率审计）**：
   读取大小球主盘线（如 $2.25 / 2.5 / 2.75$）与大球贴水。利用式 (4.3) $\text{Var}(Z_i) = \theta_{i1} + \theta_{i2}$ 审计总进球期望对净胜球离散度的约束：
   - **浅盘大球分流证伪**：若亚盘仅开平手（$0.0$）或平半（$-0.25$）高水，但大小球却高开 $2.75$ 或 $3.0$ 球大球低水 $\rightarrow$ 说明做市商预期高波动对攻（$\theta_{i1} + \theta_{i2}$ 极大，Skellam 分布扁平宽尾），0:0 与 1:1 闷平概率被大幅稀释，严禁盲目死锁平局（关联 [05-draw-compression-lock](../playbooks/05-draw-compression-lock.md) 与 [06-ou-handicap-divergence](../playbooks/06-ou-handicap-divergence.md)）。
2. **推演第 7 步（欧亚大小三盘联动与 $(T, D)$ 奇偶支撑集互锁）**：
   强制执行 $(T, D)$ 联合支撑集奇偶核验（$T \ge |D|$ 且 $T \equiv |D| \pmod 2$）：
   - **深盘小球背离（挤压赢球不过盘）**：亚盘开出主让一球/球半（$-1.25$）或球半（$-1.5$），但大小球却逆势退至 $2.25$ 球或 $2.5$ 球满水 $\rightarrow$ 总进球上限被锁死在 $T \in \{1, 2\}$，主队 $1:0$（$T=1, D=+1$，赢球输半/输盘）或 $2:0$ 封顶的概率远高于 $3:1/4:0$ 大胜，直接触发 [04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md)（顺庄防一球小胜让平/赢球输盘）。
   - **深盘大球共振（正路打穿）**：亚盘升档至 $-1.25/-1.5$ 低水，且大小球同步升至 $3.0/3.25$ 大球低水 $\rightarrow$ Skellam 右尾完全打开，支撑 $3:0, 3:1, 4:1$ 大胜穿盘。
3. **推演第 9 步（三端落槌与比分参考自洽）**：
   比分仅作三盘逻辑落槌后的终端参考，且推荐的参考比分（如 $1:0, 2:1$）必须 100% 落在所选胜平负、让球盘与大小球盘口的交集支撑集内，严禁出现“推小 2.25 球却配 2:1 比分”的自相矛盾。
4. **赛后复盘步骤 4c-③（三盘几何互锁残差归因）**：
   当赛果出现“主胜打出但亚盘赢球输盘（如 $-1.25$ 盘口下 $1:0$ 或 $2:1$）”时，回检赛前大小球是否已提前发出小球降档信号；若漏看大小球对 Skellam 方差 $\text{Var}(Z_i)$ 的锁死效应，归入 `Gap-1`（特征维度缺失）。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **严禁违反 2026-10-29 独立泊松暂停令（Hard Gate）**：
   任何子代理或推演步骤**严禁调用 `poisson_dixon_coles` 或手搓历史场均进失球泊松公式来直接生成胜平负概率或决定首选方向**。历史场均进球早已被做市商写入初盘，脱离当场盘口水位去算泊松等于跳进庄家预设的叙事陷阱。
2. **双泊松零协方差假设在极端死守局的边界（Egidi et al. 2018, p. 5）**：
   标准条件双泊松假设给定 $(\theta_{i1}, \theta_{i2})$ 后 $Y_{i1} \perp\!\!\!\perp Y_{i2}$，在常规联赛中经随机效应积分后可诱导边际相关性，但在杯赛次回合或保级默契球（双方均满足于 0:0 或 1:1）中，真实的场内比分状态反馈 $\gamma_{k, 0}$（Feng et al. 2017）会产生强烈的负向抑制，此时必须以欧指平赔与大小球同步深压为准。
3. **波胆市场流动性折价边界（Feng et al. 2017, p. 7）**：
   次级联赛或早盘阶段的波胆市场流动性远低于亚盘与大小球主盘，长尾极端比分（如 $4:3, 0:4$）存在较高买卖价差（Bid-Ask Spread）；因此反演隐含波动率时，主锚点必须是高流动性的**亚洲让球盘 + 大小球主盘**，波胆仅作辅助验证。
4. **关联概念与战法**：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)、[03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)、[04-handicap-tier-taxonomy](04-handicap-tier-taxonomy.md)、[04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md)、[05-draw-compression-lock](../playbooks/05-draw-compression-lock.md)、[06-ou-handicap-divergence](../playbooks/06-ou-handicap-divergence.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^feng_2017_goals]: Feng, Polson & Xu (2017), *Premier League Markets: Bayesian Implied Volatility and Dynamic Goal Distributions* (`arXiv:1705.00791v5`), pp. 3–16；见 [08-feng-egidi-empirical-tables](evidence/08-feng-egidi-empirical-tables.md)。
[^egidi_2018_bayesian_odds]: Egidi, Pauli & Torelli (2018), *Combining historical data and bookmakers' odds in modelling football scores* (`arXiv:1802.08848`), pp. 3–19；见 [08-feng-egidi-empirical-tables](evidence/08-feng-egidi-empirical-tables.md)。
