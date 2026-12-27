---
type: Concept
title: 非齐次动态进球过程、波胆隐含波动率与层次贝叶斯 Skellam 净胜球耦合
description: Feng 等以波胆赔率拟合剩余时段的 Skellam 净胜球分布，Egidi 等结合历史与赔率进球率，本卡以比分支撑集检查三盘结算。
tags:
  - non-homogeneous-poisson
  - skellam-distribution
  - implied-volatility
  - bayesian-hierarchical-model
  - support-set-parity
  - goal-difference
status: stable
generated:
  by: "antigravity/ce-work"
  at: "2026-12-05T05:45:00Z"
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: feng_2017_goals
    resource: https://arxiv.org/abs/1604.03614v5
    title: "Feng, Polson & Xu (2017) — The Market for English Premier League (EPL) Odds (arXiv:1604.03614v5)"
    x-authors: "Guanhao Feng, Nicholas Polson & Jianeng Xu"
    year: 2017
    usage_count: 142
  - id: egidi_2018_bayesian_odds
    resource: https://arxiv.org/abs/1802.08848
    title: "Egidi, Pauli & Torelli (2018) — Combining Historical Data and Bookmakers' Odds in\
  \ Modelling Football Scores (Statistical Modelling / arXiv:1802.08848, pp. 1–31,\
  \ Equations 3.1–5.1, Table 1–3, Figure 1–10)"
    x-authors: "Leonardo Egidi, Francesco Pauli & Nicola Torelli"
    year: 2018
    usage_count: 185
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2003.09384
    title: "Constantinou (2022) — Asian handicap settlement rules (arXiv:2003.09384, pp. 4–5)"
    x-authors: "Anthony C. Constantinou"
    year: 2022
  - id: zou_2020_bayesian_inplay
    resource: https://doi.org/10.3390/app10082904
    title: "Zou, Song & Shi (2020) — A Bayesian In-Play Prediction Model for Association Football Outcomes (Applied Sciences 10, 2904, pp. 1–18, Tables 1–2, Figures 1–6)"
    x-authors: "Qingrong Zou, Kai Song & Jian Shi"
    year: 2020
  - id: clegg_2026_market_init
    resource: https://arxiv.org/abs/2605.16066v2
    title: "Clegg, Song & Cartlidge (2026) — A market-initialised accelerated failure time model for in-play football forecasting (arXiv:2605.16066v2, pp. 1–27, Tables 1–5, Figs. 1–3)"
    x-authors: "Lawrence Clegg, Zixing Song & John Cartlidge"
    year: 2026
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 调用独立泊松或 Dixon-Coles 模型直接预测单场比分或替代盘赔裁决胜平负
    why: 【本地策略】自 2026-10-29 起暂停用独立泊松模型直接预测比分或裁决胜负。
    instead: "将论文中的 Skellam 与泊松方程保留为模型背景；本地仅用整数比分恒等关系核对大小球 T 与净胜球 D 的联合支撑及盘口结算，不据此生成概率或方向，参照\
  \ [handicap-tier-taxonomy](handicap-tier-taxonomy.md) 与 [ou-handicap-divergence](../playbooks/ou-handicap-divergence.md)。"
  - term: 将全场 90 分钟进球速率视为恒定齐次常数（Homogeneous Constant Rate）或忽视当前比分差状态反作用
    why: Feng 等允许剩余时段的市场隐含参数随当时比分、赔率和已发生事件更新，单场示例不能给出通用分段进球率。
    instead: "引入时间分段对数线性加速因子 α_m 与比分差状态乘子 γ_{k,Δ}，对照 [asian-handicap-euro-mapping](asian-handicap-euro-mapping.md)\
  \ 校验大小球水位与亚盘让球深度的动态相容性。"
  - term: 脱离庄家赔率先验孤立使用历史战绩技统估算球队攻防参数
    why: Egidi 等比较历史与赔率信息的组合，Tables 1–3 分别报告排名概率与三项平均正确概率。
    instead: "采用庄家去水隐含对数赔率比 log(π_1/π_2) 作为攻防参数的信息先验锚点，参照 [de-vigging-oo-epc](de-vigging-oo-epc.md)\
  \ 执行先骨架后演戏推演。"
  - term: 盲目照抄大小球静态盘口线直接生成体彩总进球数区间（忽略 1X2 与亚盘净胜球支撑集）
    why: 仅凭静态大小球绝对盘口（如深盘配高大球线）映射总进球，会与亚盘退档高水拒穿或深让零封路径严重割裂，违背非负整数比分恒等式 T >= |D| 与跨市场联合消歧原则（Clegg 等 2026；Constantinou 2022）。
    instead: "【本地策略】严格按本卡 §4.1 先以 1X2 与亚盘落点锁定高概率净胜球集合 D，再以大小球全周期升降趋势与末段水位位移求交集，输出自洽的 2 个相邻体彩进球数档。"
---

# 非齐次动态进球过程、波胆隐含波动率与层次贝叶斯 Skellam 净胜球耦合

> **⚠️ 2026-10-29 独立泊松暂停铁律声明（Mandatory Operational Boundary）**：
> **【本地策略】** 自 2026-10-29 起暂停用独立泊松直接猜比分或裁决胜负。本卡用于第 3 步大小球与第 7 步三盘联动的结算核对。

---

## 一、核心理念与做市商精算机理

### 1.1 期权隐含波动率映射与波胆/大小球市场反演（Feng, Polson & Xu 2017）

Feng、Polson 与 Xu 借用隐含波动率的思路，以波胆报价拟合剩余比赛的 Skellam 净胜球分布。参数可随时点、已发生进球和红牌所反映的市场价格重新估计。第 11–12 页检验 18 场英超赛前校准，第 15–19 页以单场演示滚球更新。[^feng_2017_goals]

### 1.2 历史数据与庄家赔率信息的层次贝叶斯融合（Egidi, Pauli & Torelli 2018）

Egidi 等先用基础归一化或 Shin 将赔率换为三项概率，继而用 Skellam 非线性拟合反推每家机构的隐含进球率。进球似然的均值是历史进球率与赔率侧进球率的凸组合（PDF 第 7–14 页）。[^egidi_2018_bayesian_odds]
---

## 二、数学模型、定理与核心公式推导

### 2.1 剩余时段的 Skellam 过程与波胆校准（Feng, Polson & Xu 2017）

比赛时长标准化为 $t\in[0,1]$。Feng 等写两队进球为独立泊松分量加同一个公共分量，公共分量在净胜球差中抵消。给定当前净胜 $\ell$，全场净胜球是 $\ell$ 加剩余时段的 $\operatorname{Skellam}(\lambda_t^A,\lambda_t^B)$ 增量（PDF 第 4–8 页，Eq. 1–10）。主胜、平局、客胜分别是该终值为正、零、负的事件。[^feng_2017_goals]

将可行的终场波胆减去已发生比分，按分数赔率的 $1/(1+o)$ 换算，归一后按比分差聚合（第 9 页，Eq. 11–12）。设由市场分布算得终场净胜球均值 $\hat m_t$、方差 $\hat v_t$。论文用非负约束拟合两阶矩（第 10 页，Eq. 13–16）：[^feng_2017_goals]

$$\min_{a,b\ge 0}\{[\hat m_t-(\ell+a-b)]^2+[\hat v_t-(a+b)]^2\},\qquad \sigma_{\mathrm{IV},t}=\sqrt{\hat a+\hat b}.$$

### 2.2 历史与赔率进球率的层次贝叶斯模型（Egidi, Pauli & Torelli 2018）

历史侧 $\theta_{m1},\theta_{m2}$ 由主场项及两队攻防项确定，攻防状态按赛季作正态更新，每季施加零和约束（PDF 第 12–13 页，Eq. 3.4–3.6）。赔率侧用各机构的三项概率数值反解隐含进球率，作为正值截断正态观测（第 10–13 页，Eq. 3.2、3.7）。进球率的组合为（第 11 页，Eq. 3.3）：[^egidi_2018_bayesian_odds]

$$Y_{mj}\mid\theta_{mj},\lambda_{mj},p_{mj}\sim\operatorname{Poisson}(r_{mj}),\qquad r_{mj}=p_{mj}\theta_{mj}+(1-p_{mj})\lambda_{mj},\qquad p_{mj}\sim\operatorname{Beta}(a,b).$$

给定正的两队进球率 $r_1,r_2$ 且条件独立时，$D=Y_1-Y_2$ 的点概率为

$$\Pr(D=d\mid r_1,r_2)=e^{-(r_1+r_2)}(r_1/r_2)^{d/2}I_{|d|}(2\sqrt{r_1r_2}),\qquad \operatorname{Var}(D\mid r_1,r_2)=r_1+r_2.$$

$I_{|d|}$ 为第一类修正贝塞尔函数。积分消去不确定率后，方差还含条件均值的方差；两队胜率比与期望进球率比之间没有所称的对数恒等关系。

### 2.3 总进球 $T$ 与净胜球 $D$ 的联合支撑集奇偶恒等式

任意非负整数比分都满足 $Y_1=(T+D)/2$ 与 $Y_2=(T-D)/2$，故联合支撑集为

$$T\ge |D|,\qquad T\equiv |D|\pmod 2.$$

例如 $T=2$ 时，$D$ 仅可为 $-2,0,+2$。当 $D=+1$ 时，$T$ 只能取正奇数。这是比分恒等式，概率权重需要另有模型与数据。

### 2.4 滚球动态强度反证与离散 Copula 边界（Zou et al. 2020；社区工程线索）

1. **赛前与亚盘净胜球失效反证（Zou, Song & Shi 2020）**：该研究以 Dixon–Robinson 纯生过程先验加半程期望形状参数 $r_1=E_H(45), r_2=E_A(45)$ 的共轭 Gamma 后验按分钟更新强度，并统计补时进球集中度因子（$\rho_1=4.6335, \rho_2=7.7464$，Table 1）。但在 570 场英超测试集中，赛前开球时点（$T=0$）RPS 为 `0.2210`，显著劣于赛前基准（`0.2020`），直到滚球 $T\ge 10$ 分钟吸收场内进球后才反超；且在 950 场 SBOBet 滚球回测中，尽管大小球（$\tau>0$）与 1X2（$\tau>0.06$）实现正回报，**亚盘让球仍持续跑输 `-2.47%` 抽水（Figure 5）**，作者结论坦承该模型未能改善净胜球差预测（全表见 [kaplun-2025-zou-2020-tables](../evaluation/kaplun-2025-zou-2020-tables.md)）。[^zou_2020_bayesian_inplay]
2. **【本地策略 / 非同行评审社区工程线索】离散 Copula 欠识别与解析网格优势**：依据实战社区反馈，足球进球属离散计数，Sklar 定理仅保证连续边缘分布下 Copula 的唯一性；当强行在离散 `0-0 / 1-0 / 0-1 / 1-1` 低分格上叠加复杂 Copula 时，相关性参数易吸收边缘强度误差且不如按联赛（梯队）校验基础校正稳健。凡联合分布明确时，应优先使用解析计算得分网格而非蒙特卡洛随机抽样（避免尾部抽样噪音），且始终服从 2026-10-29 独立泊松暂停边界。

### 2.5 市场联合初始化、校准-ROI 背离与事后标签泄漏（Clegg, Song & Cartlidge 2026）

1. **1X2 + 大小球联合消歧与市场初始化主导性（Eq. 12, Tables 1–2, 5）**：Clegg 等（280 场英超、27,710 分钟）指出单凭 1X2 概率与无数对 $(\lambda_H,\lambda_A)$ 相容；在 Betfair 1X2 与大小球 $\mathcal{G}=\{0.5,1.5,2.5,3.5,4.5\}$ 报价上联合最小二乘反演，使 `Weibull_{\kappa,\psi}` 赛前准确率由无初始化 `52.9%` 升至 `55.4%`（全分钟 `68.5%` / RPS `0.1325` vs Betfair `69.5%` / `0.1281`）；场内协变量以累计射门偏差最优（$\Delta\text{BIC}=-51.5, \text{LRT}=19.2$；纳入射门后 xG 无增量 $\text{LRT}=0.5$）。[^clegg_2026_market_init]
2. **对 Zou (2020) 过度推平与“校准-ROI 背离”外部复验（Tables 2, 3, 5 & Fig. 3B）**：同批 Betfair 初始化对比显示，`Zou_{\kappa,\psi}` 在 `0-0` 比赛第 20 分钟将进球率压降 30%、半场压降 50% 导致过度推平，取得全场**最差概率校准**（斜率 `0.69`、ECE `0.044` vs Betfair `1.01` / `0.013`），**却在同一批回测中录得最高模拟 ROI（`+3.2%` 固定 / `+2.5%` 凯利）**；而 `Weibull_{\kappa,\psi}` 37,467 笔 `+1.0%` ROI（95% CI `[-3.8%, +5.9%]`）剔除前 2 场即转负。[^clegg_2026_market_init]
3. **事后比分标签前视泄漏（p. 7 Footnote 4）**：揭露 Leriou & Ntzoufras (2025) 将时间区间按**进球发生后的比分**标注引入了前视泄漏与伪比分形态效应；改用**区间内实际比分**后该效应消失（$\Delta\text{BIC}=16.1$）。（全表见 [dmochowski-clegg-liang-grady-ren-tables](../evaluation/dmochowski-clegg-liang-grady-ren-tables.md)，本系统仍严格遵守 2026-10-29 暂停独立泊松边界。）[^clegg_2026_market_init]

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> Feng 原表依次为单场赛前波胆（第 16 页）、市场与 Skellam 净胜球概率（第 17 页）和随场更新的进球参数与隐含波动率（第 19 页）。Egidi 的表 1–2 是四联赛排名后验概率（第 22 页），表 3 是三项平均正确概率（第 27 页）。见 [原典证据表](../evaluation/feng-2017-egidi-2018-tables.md)。[^feng_2017_goals][^egidi_2018_bayesian_odds]

### 表 3.2C：总进球与净胜球联合支撑集实操核验

**【假设数值算例】** 下表只示范比分与结算关系，场景没有经验概率。

| 让球方盘口 | 比分条件 | 上盘结算与总进球 |
| --- | --- | --- |
| `0.0` / `-0.25` | `0:0` 或 `1:1` | 两个比分下，`0.0` 均走水，`-0.25` 均输半。总进球分别为 0 和 2。[^constantinou_2022_ah_1x2] |
| `-0.75` / `-1.0` / `-1.25` | `1:0` | 依次赢半、走水、输半，总进球为 1。 |
| `-1.5` | `2:0` 或 `3:1` | 均全赢，总进球分别为 2 和 4。 |
| `-1.75` | `2:0` | 上盘赢半，总进球为 2。 |

---

## 四、定价应用与事后审计

**【本地策略】** 第 3 步记录大小球线和两侧水位，第 7 步按本卡核对比分的 $(T,D)$ 与实际结算。深让配小球时，检查全赢所需比分与小球允许的比分有哪些交集。小球报价不排除大球兑现，也不单独确定比分分布。第 9 步仅展示与所述三盘判断一致的参考比分。赛后按赛前所见报价核对是否漏查半赢、走水或输半。见 [大小球与让球背离](../playbooks/ou-handicap-divergence.md)。

### 4.1 【本地策略】体彩总进球数（2 个相邻档）三盘联合自洽推导规约

严禁脱离 `1X2` 与 `AH` 结论盲目照抄大小球静态盘口线直填 `picks.total_goals`；须按三步求跨市场交集（遵守 2026-10-29 暂停独立泊松边界、零魔数）：

1. **先由 `1X2 + AH` 锁定净胜球支撑集 $\mathcal{D}$**：
   - **深盘受让拒穿情景**（外围亚盘全周期退档或高水阻上、后台已判受让不败如 `[-2] 让负` / `[+2] 让胜`）：强队穿盘效率受质疑，$\mathcal{D}$ 收敛于低净胜球 $\{0, 1, 2\}$，禁止盲跟高位大球线直推 `4球 / 5球` 以上，须先核验低穿盘相容比分（如 `1:0 / 2:0 / 2:1` 对应的 $T \in \{1, 2, 3\}$）是否与大球端存在背离。
   - **深让低水真防穿盘情景**（外围深让低水真防穿盘且弱队进攻受制）：须同时核验“零封小穿”（如 `2:0`，$T=2$）与“大穿/对攻”（$T \in \{3, 4\}$）两类支撑集，禁止无视零封路径仅凭高位大球盘跳过 `2球`。
   - **均势/中浅盘与小球卡口情景**：按恒等式 $T \ge |D|$ 与 $T \equiv |D| \pmod 2$（$D=0 \Rightarrow T \in \{0,2\}$；$|D|=1 \Rightarrow T \in \{1,3\}$）把主次选赛果映射至相邻总进球档；调用 `infer_total_goals_tri_market` 时须优先采用与已定 `1X2 / AH` 方向一致的条件后验，严禁在已判浅盘锁平或低总球压小情景下盲抄无条件边际分布（如无视 `0:0 / 1:1` 路径机械直填 `2球 / 3球`）。
2. **再叠加大小球动态位移定高低侧**：不以静态盘口绝对值一刀切，而以 `OU` 全周期 `t0 -> t_ext -> t_latest` 升降档与 `delta_over_late` 决定偏向——同步升档且大球低水时在 $(1X2, AH)$ 相容区间中取偏高相邻档；同步退档或大球升水压小时取偏低相邻档。
3. **数学支撑集硬自洽核验（$T \ge |D|$）**：所选 `a球 / b球` 必须至少存在一个非负整数比分 $(Y_1, Y_2)$ 同时满足已拍板的 `picks.ah`（例如 `[-2] 让胜` 要求 $Y_1 - Y_2 \ge 3 \Rightarrow T \ge 3$，绝不可与 `0球 / 1球` 或 `1球 / 2球` 组合），由 `pack_card.py` 在封卡前做确定性校验。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **【本地策略】** 执行 2026-10-29 独立泊松暂停规则。
2. **模型边界**：条件独立和由赔率估计参数均有样本边界。Feng 单场滚球演示不可外推为跨比赛的固定分钟规律；Zou 等实证亦表明纯进球计数强度在赛前（$T=0$）与亚盘净胜球维度不具备超越市场的能力，且 Clegg 等外部复验进一步证实其过度压平致校准斜率低至 `0.69`、与模拟正 ROI 完全背离，不可据此恢复独立泊松或移植至赛前让球裁决。[^egidi_2018_bayesian_odds][^feng_2017_goals][^zou_2020_bayesian_inplay][^clegg_2026_market_init]
3. **【本地策略】** 波胆报价稀疏时只用于辅助核对，记录时点与缺失项。

---

## 六、学术原典脚注与物理页码原句锚点

[^feng_2017_goals]: Feng、Polson 与 Xu，arXiv:1604.03614v5，PDF 第 4–12、15–19 页。见 [原典证据表](../evaluation/feng-2017-egidi-2018-tables.md)。
[^egidi_2018_bayesian_odds]: Egidi、Pauli 与 Torelli，arXiv:1802.08848，PDF 第 7–14、22、27 页。见 [原典证据表](../evaluation/feng-2017-egidi-2018-tables.md)。
[^constantinou_2022_ah_1x2]: Constantinou (2022), arXiv:2003.09384, PDF pp. 4–5, quarter-goal settlement examples.
[^zou_2020_bayesian_inplay]: Zou, Song & Shi (2020), *Applied Sciences* 10(8), 2904, DOI: `10.3390/app10082904`, PDF pp. 1, 8–16; 实证全表见 [kaplun-2025-zou-2020-tables](../evaluation/kaplun-2025-zou-2020-tables.md)。
[^clegg_2026_market_init]: Clegg, Song & Cartlidge (2026), *A market-initialised accelerated failure time model for in-play football forecasting*, `arXiv:2605.16066v2`, PDF pp. 1, 7, 12, 15–20；实证全表见 [dmochowski-clegg-liang-grady-ren-tables](../evaluation/dmochowski-clegg-liang-grady-ren-tables.md)。
