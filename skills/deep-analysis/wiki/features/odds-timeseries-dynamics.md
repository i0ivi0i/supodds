---
type: Concept
title: 全周期倍率时序动力学与三时点两段位移
description: 本地赛前窗口与报价位移核对，以及 Winkelmann 等对德甲首球前价格与意乙场内注额的独立检验。
tags:
  - timeseries
  - windows
  - delta-surge
  - delta-revert
  - state-space-model
  - kalman-filter
status: stable
generated:
  by: "antigravity/ce-work"
  at: "2026-11-26T06:15:00Z"
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: winkelmann_2026_anomaly
    resource: https://arxiv.org/abs/2605.30209v2
    title: "Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football (arXiv:2605.30209v2)"
    x-authors: "David Winkelmann, Maya Vienken, Christian Deutscher & Roland Langrock"
    year: 2026
    usage_count: 268
  - id: bundesliga_2025_odds_info
    resource: https://arxiv.org/abs/2505.21275v1
    title: "Do Betting Markets Sense a Goal Coming? Evidence from the German Bundesliga (arXiv:2505.21275v1)"
    x-authors: "David Winkelmann & Christian Deutscher"
    year: 2025
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Bayesian weighted discrete-time dynamic models for association football prediction (arXiv:2508.05891)"
    x-authors: "Roberto Macrì-Demartino, Leonardo Egidi & Nicola Torelli"
    year: 2025
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER w9422)"
    x-authors: "Steven D. Levitt"
    year: 2004
  - id: andrikogiannopoulou_2011_bias
    resource: https://crete.aueb.gr/2012/papers/papers%20more%20recent/Andrikogiannopoulou.pdf
    title: "Andrikogiannopoulou & Papakonstantinou (2011) — Market Efficiency and Behavioral\
  \ Biases in the Sports Betting Market (2011 working paper, pp. 1–33, Tables 1–7)"
    x-authors: "Angie Andrikogiannopoulou & Filippos Papakonstantinou"
    year: 2011
  - id: dmochowski_2026_profit_bias
    resource: https://arxiv.org/abs/2609.06739v1
    title: "Dmochowski (2026) — The profit-bias identity in sports betting: bookmaker profit as the public's prediction error (arXiv:2609.06739v1, pp. 1–23, Figs. 3–4)"
    x-authors: "Jacek P. Dmochowski"
    year: 2026
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 用网页行号或“即/早”状态字面替代物理时间戳排序
    why: 源端常将多笔过程变盘均标为“即”，按行号读取会颠倒初盘 t0、极值拐点 t_ext 与终盘 t_latest 的因果方向。
    instead: "严格按变盘时间物理升序提取 t0 = min(t)、t_ext 与 t_latest = max(t) < T_kickoff，参照 [de-vigging-oo-epc](de-vigging-oo-epc.md)\
  \ 执行去水时序对比。"
  - term: 只看初终盘两头截面而丢弃日内极值拐点 t_ext
    why: 首末对比会掩盖中间反转，单庄与多庄同向位移需分别核对。
    instead: "完整计算 Δ_surge、Δ_revert 与 Revert Ratio，结合 [head-fake](../playbooks/head-fake.md)\
  \ 辨析瞬态冲击与持久位移。"
  - term: 将临盘或滚球正常时间衰减与局部微幅跳水当成庄家“预感进球/内幕消息”
    why: 德甲样本的赔率模型与状态空间注额模型中，首球倒计时倒数的 95% 区间均跨零。
    instead: "分开审查赔率和投注额：两篇 Winkelmann 论文的状态空间部分建模投注额或相对投注额，不直接给出赔率位移的置信带。赔率异常须按同口径赔率序列另行建模，并与跨机构变化及其他证据对质；参照 [late-whipsaw-wash](../playbooks/late-whipsaw-wash.md) 启动调查。"
---

# 全周期倍率时序动力学与三时点两段位移

## 一、核心理念与做市商精算机理

### 1.1 物理时间戳绝对升序公理与三时点两段位移

**【本地策略】** 开球前按物理时间比较报价。Levitt 的 NFL 竞赛与 Andrikogiannopoulou 等的足球截面分析可用于检查注额假设。Macrì 等按半季估计攻防精度，不给赛前小时权重。[^levitt_2004_bookmaker][^andrikogiannopoulou_2011_bias][^macri_2025_dynamic]

源端数据库中的变盘流水常将开盘后的多笔过程变动全部标记为 `即`（即时状态）。因此，推演时必须执行**物理时间戳绝对升序公理（`ORDER BY 变盘时间 ASC`）**，并严格过滤开球后（$\ge T_{\text{kickoff}}$）的滚球数据：
- **初盘 $t_0$**：所用数据中最早的同口径报价。
- **中盘拐点 $t_{\mathrm{ext}}$**：用于比较的实际报价或盘口变动节点。
- **最新盘 $t_{\mathrm{latest}}$**：截止时所见最后一笔赛前报价。

**【本地策略 · 终盘采样新鲜度双时戳自检（源自非同行评审社区工程最佳实践线索）】**：必须严格区分**抓数截止距开球时长**（$T_{\text{kickoff}} - \text{evidence\_cutoff\_at}$）与**最后实际变盘距开球时长**（$T_{\text{kickoff}} - \max(t)$）。一方面确保全部记录满足 $t < T_{\text{kickoff}}$ 以杜绝滚球价格混入终盘；另一方面当抓数时间明显早于开球（例如距开球超过 20–60 分钟的稀疏采样盲区）或两者差值偏大时，应如实标注“末段采样截断/信息真空”，严禁把早停采样错判为“临盘零异动”。

**【本地定义】** $P(t)$ 是固定口径的单一标量序列，优先使用同一赛果方向的去水概率；若分析赔率、水位或盘口档位，应分别构造同量纲序列，不跨口径直接相减。

由此定义**两段核心位移**与**极值回吐率（Revert Ratio）**：

$$\Delta_{\text{surge}} = P(t_{\text{ext}}) - P(t_0), \qquad \Delta_{\text{revert}} = P(t_{\text{latest}}) - P(t_{\text{ext}})$$

$$\text{Revert Ratio} = \frac{|\Delta_{\text{revert}}|}{|\Delta_{\text{surge}}|} = \frac{|P(t_{\text{latest}}) - P(t_{\text{ext}})|}{|P(t_{\text{ext}}) - P(t_0)|}$$

**【本地策略】** 仅在起段位移非零时计算回吐率。$t_{\mathrm{ext}}$ 是按事先选定的概率方向与观察区间标记的局部极值点，不由五个小时窗口自动决定；若有多个候选拐点，应逐一列出或先固定选择规则。同一计算须保持赛果方向、去水口径、机构集合及盘口档位一致。两段反向且回吐比例较大，才构成折返；`0.65` 仅作复核提示。同向位移与回吐比例大小分开记录。

若中盘出现两次拐点，单列末段位移 $P(t_{\mathrm{latest}})-P(t_{\mathrm{ext2}})$，并与初终盘变化比对。末段回抽、水位从低点反升、跨机构同步变化，都可能削弱原来的假摔解释。另见 [掩护出货算子](de-vigging-oo-epc.md)。

### 1.2 盘赔微观指纹：开球前五大博弈窗口

**【本地策略】** 下列五个小时窗口是本地切片口径，边界用于报价归档，不等于论文分组或统计检验窗口；它们也不替代 $t_0,t_{\mathrm{ext}},t_{\mathrm{latest}}$ 的实际时点定义。按左闭右开区间归档，某窗没有报价时留空，不从相邻窗补造。首发公布以实际存证为准。

| 窗口 | 距开球 | 核对对象 |
| --- | --- | --- |
| 初盘 | 开盘至距开球 24 小时前 | 最早报价及初始盘位 |
| 早盘 | 距开球 24 至 8 小时 | 各机构最早调盘的方向 |
| 中盘 | 距开球 8 至 3 小时 | 同向或反向脉冲与拐点 |
| 临盘 | 距开球 3 至 1 小时 | 更新盘口及当时已可见的首发信息 |
| 终盘 | 距开球最后 1 小时至开球 | 以观察截止前的报价核对末段是否延续 |

### 1.3 四大经典微观变盘形态

**【本地策略】** 记录四种形态：脉冲折返、持久阶梯位移、反复震荡、盘口稳定而其他市场变化。形态描述可由报价复核，庄家动机与资金方向须另有证据。见 [假摔](../playbooks/head-fake.md) 与 [临盘折返](../playbooks/late-whipsaw-wash.md)。

### 1.4 德甲首球前检验与意乙场内注额样本

德甲 2018/19 赛季剔除 17 场无进球后余 289 场；首球在第 6 分钟或之后的 256 场进入首球前样本。原始投注记录为 1 Hz，聚合成分钟观测。PDF 第 5 页正文称该 0:0 样本含 9,245 分钟；赔率回归 Tables 2–3（PDF pp. 11–12）列 9,425 条观测。论文未解释此处 180 条差异，故保留两种原文口径，不推定其中一个是勘误。相对注额 Tables 4、7、8 为 9,185 条（PDF pp. 16、25–26）。[^bundesliga_2025_odds_info]

意乙 2018/19–2020/21 数据库覆盖 1,097 场、32 支球队。论文另记 4 场缺数与 1 场雾中断被剔除，主客镜像后有 235,882 条球队视角分钟观测（PDF pp. 8–9）；`stake_team` 均值为 1.19、中位数为 0.37（Table 1，p. 11）。这组观测用于球队注额的状态空间模型。[^winkelmann_2026_anomaly]

---

## 二、数学模型、定理与核心公式推导

### 2.1 【本地策略】多机构同步位移与单庄残差

在相同盘口、时点、赛果方向和赔率口径下，比较多机构共同位移，单列与该方向不一致的单庄报价。区分共同变动和局部变动，分别核对报价持续性、采样时差及缺失。此处是描述性对照。Winkelmann 等（2026）的 Figure B1 展示各队平均注额（PDF p. 37）；Figure 1 为逐分钟平均注额（p. 10）；Figure 2 为状态空间结构（p. 13）。[^winkelmann_2026_anomaly]

### 2.2 两部跨栏 Location-Scale Student-t ARX(1) 状态空间模型与 HMM 网格似然逼近（Winkelmann et al. 2026）

**原文模型并非**通用因子式 $y_{it}=\mu_i+\beta_i f_t+e_{it}$。意乙研究按球队-比赛分钟序列建模绝对注额。跨栏部分为 $\Pr(y_t=0)=\tau_t$、$\Pr(y_t>0)=1-\tau_t$；关盘时 $\tau_t=1$，开盘时零注额概率由 Gini、标准化分钟及交互项建模。正注额的对数服从自由度 $\nu>2$ 的位置-尺度 Student-t 分布：

$$\log(y_t)\mid y_t>0=\mu_t+\sigma\sqrt{\frac{\nu-2}{\nu}}\,\xi_t,\qquad \xi_t\sim t_\nu,\qquad \operatorname{Var}(\log(y_t)\mid y_t>0)=\sigma^2.$$

其中 $\mu_t=\eta_t+s_t$、$\eta_t=x_t^{(1)\top}\beta$；状态方程为 $s_t=\phi s_{t-1}+x_t^{(2)\top}\gamma+\sigma_s\epsilon_t$，$|\phi|<1$、$\sigma_s>0$、$\epsilon_t\sim N(0,1)$，平稳初态 $s_1\sim N(0,\sigma_s^2/(1-\phi^2))$。$x_t^{(1)}$ 与 $x_t^{(2)}$ 分别进入观测位置和状态转移。Gini 越低表示赛果不确定性越高（PDF pp. 9–14、16–18）。[^winkelmann_2026_anomaly]

全模型的状态转移含进球后的衰减项、xG 差和中场休息。连续状态积分按网格离散，并以隐马尔可夫前向递推近似似然（PDF pp. 13–14，式（1）–（2））。模型诊断使用一步向前预测分布与 PIT 分位数伪残差 $r_t=\Phi^{-1}(u_t)$；零注额部分 Brier 分数为 0.074（较常率基准改善约 12.5%），log loss 为 0.260（改善约 16.4%；PDF pp. 19–23）。这是意乙球队视角绝对注额模型；不能将其隐状态误称为赔率因子或赔率置信带。[^winkelmann_2026_anomaly]

### 2.3 德甲首球倒计时回归与零一膨胀 Beta 状态空间模型

德甲论文的赔率部分是回归，不是状态空间模型：因变量为先得分方的场内去水隐含胜率，逐步纳入赛前概率、时间、红牌、每分钟 xG 差及首球倒计时倒数。另一个相对注额模型采用零一膨胀 Beta 观测，$y_t$ 的均值为 $\mu_t=\operatorname{logit}^{-1}(\eta_t)$、$\eta_t=x_t^\top\beta+s_t$，隐状态为 $s_t=\rho s_{t-1}+\sigma_s\epsilon_t$、$|\rho|<1$、$\sigma_s>0$，平稳初态为 $s_1\sim N(0,\sigma_s^2/(1-\rho^2))$（PDF 第 12–16 页）。故两篇论文均不支持把 $y_{it}=\mu_i+\beta_i f_t+e_{it}$ 当作其原式；上式至多是另一种通用因子模型写法。[^bundesliga_2025_odds_info]

倒计时倒数的系数在赔率 Model 4 为 $-0.005$（95% CI $[-0.012,0.002]$；第 12 页 Table 3），在注额 Final SSM 为 $0.096$（95% CI $[-0.031,0.222]$；第 16 页 Table 4）。这两个规格均未检出显著首球前调整。距首球时间只能在已知首球后计算（第 4 页脚注 2）。[^bundesliga_2025_odds_info]

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 意乙 Tables 1–5（PDF pp. 11, 15, 17, 19, 27）报告描述统计、Student-t 基线和协变量模型及异常注额案例。Figures 1–9 与附录 Figures A1、B1、C1、D1、E1 的图表索引见 [Winkelmann 证据表](../evaluation/winkelmann-2025-2026-tables.md)。德甲 Tables 1–8 报告样本统计及回归。[^winkelmann_2026_anomaly][^bundesliga_2025_odds_info]

---

## 四、定价应用与事后审计

**【本地策略】** 第 1 步按物理时间记录初盘、实际拐点、最新盘、**抓数截止距开球时长与最后实际变盘距开球时长**。第 2、3 步对齐让球、大小球和去水报价后比较两段位移。第 6、8 步核对实际首发发布时间，并记录公开题材是否已有相应报价变化。复盘对照赛前可得快照，记录漏判的拐点和反证。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **【本地策略】** 只有初盘与最新盘时只报告首末差，回吐率不可判定。
2. **【本地策略】** 多机构同步折返时复核原来的解释，记录缺报、停盘与换档。
3. **价格领先注额与早盘尖锐转钝时序对照（Dmochowski 2026）**：Dmochowski 在 1,090–1,103 场 MLB 让分盘的 Jordà 局部投影检验中证实**价格变化领先投注份额变化**（`Line → Share` 于 $h=4\text{h}$ 达 $\hat{\beta}\approx -0.20, t=-3.11, p=0.002$；反向 `Share → Line` 在全部时间视野均不显著 $|\hat{\beta}|\le 0.010, p>0.27$），且在主场受让方（$n=256$）中观察到早盘 $t=-24\text{ 至 }-18\text{h}$ 显著偏尖锐（$\hat{\delta}=-8.9\text{ pp}$）并在临近开球时转向偏钝（$p=0.038$，Figures 3–4）。该证据支撑本卡以早中盘调盘轨迹检验做市意图而非臆断“散户资金反向推盘”，但引用时须明示其为两项 MLB 让分样本，不可直接照搬至三项足球胜平负。[^dmochowski_2026_profit_bias]
4. **论文边界** 德甲结论限于指定首球前样本与规格。意乙样本以一步预测分布 99.8% 分位数标记 195 条注额观测，等额跟投 ROI 为 -40%；这些异常不构成单向赢盘或操纵凭证。论文在 2018/19–2020/21 意乙样本内未发现标记高注额对应赛果操纵或知情优势；模型仅在样本内建立、只检测单分钟尖峰且排除平局（超过 80% 注额位于主胜或客胜方向）。[^bundesliga_2025_odds_info][^winkelmann_2026_anomaly]
5. **关联概念与战法**：[de-vigging-oo-epc](de-vigging-oo-epc.md)、[asian-handicap-euro-mapping](asian-handicap-euro-mapping.md)、[bookmaker-io-and-biases](bookmaker-io-and-biases.md)、[scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)、[goal-processes-skellam](goal-processes-skellam.md)、[lineup-bayesian-dynamics](lineup-bayesian-dynamics.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^winkelmann_2026_anomaly]: Winkelmann、Vienken、Deutscher 与 Langrock，*Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football*，arXiv:2605.30209v2，PDF pp. 8–30、37–39；包含 Student-t 跨栏状态空间模型及 195 条异常观测（等额跟投 ROI -40%）。[原典证据表](../evaluation/winkelmann-2025-2026-tables.md)
[^bundesliga_2025_odds_info]: Winkelmann 与 Deutscher，arXiv:2505.21275v1，PDF 第 4–5、9–16、25–26 页。[原典证据表](../evaluation/winkelmann-2025-2026-tables.md)
[^macri_2025_dynamic]: Macrì Demartino、Egidi 与 Torelli，arXiv:2508.05891，PDF 第 7–9 页。[原典证据表](../evaluation/macri-2025-tables.md)
[^levitt_2004_bookmaker]: Levitt，NBER w9422，PDF 第 12–14、21 页。[原典证据表](../evaluation/levitt-2004-andrikogiannopoulou-2011-tables.md)
[^andrikogiannopoulou_2011_bias]: Andrikogiannopoulou & Papakonstantinou（2011），PDF 第 8、29、31–33 页。[原典证据表](../evaluation/levitt-2004-andrikogiannopoulou-2011-tables.md)
[^dmochowski_2026_profit_bias]: Dmochowski (2026), *The profit-bias identity in sports betting*, `arXiv:2609.06739v1`, PDF pp. 8–11 (Figs. 3–4)；实证全表见 [dmochowski-clegg-liang-grady-ren-tables](../evaluation/dmochowski-clegg-liang-grady-ren-tables.md)。
