---
id: 03-hegarty-whelan-empirical-tables
title: Hegarty & Whelan (2023) 欧亚走水校正与实证数据表全集（Evidence Sub-Concept）
type: Concept
description: Hegarty & Whelan (2023) 84,230 场/30万+注单欧亚对照、走水欠识别校正与校准图全集（Tables 1–7, Figures 1–7）。
tags:
  - asian-handicap
  - push-correction
  - empirical-tables
  - hegarty-whelan-2023
status: stable
domain: football-betting-actuarial
parent: ../03-asian-handicap-and-euro-mapping.md
sources:
  - id: hegarty_whelan_2023
    resource: "https://mpra.ub.uni-muenchen.de/116925/"
    title: "Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets"
    author: "Hegarty, T. & Whelan, K."
    year: 2023
    usage_count: 1
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - when: 需要欧亚 7 级公允折算标尺、数学推导或去泡沫/弃守十步推演法则
    instead: ../03-asian-handicap-and-euro-mapping.md
  - when: 需要 Constantinou (2022) Tables 1–15 与 Appendix A1–A2 实证表
    instead: 03-constantinou-empirical-tables.md
generated:
  by: hermes/okf-decomposer-v8
  at: "2026-11-15T03:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-15T03:00:00Z"
  method: actuarial-audit
---

# Hegarty & Whelan (2023) 欧亚走水校正与实证数据表全集

## 三、实证数据表与图表视觉规律转写（Tables & Figures）

### 3.2 Hegarty & Whelan (2023) 实证数据表全集（Tables 1–7）[^hegarty_whelan_2023]

#### Table 1：11 个欧洲足球协会 22 个职业联赛样本构成表（2011/12–2021/22，共 84,230 场比赛 / 252,690 笔 1X2 注单 / 168,460 笔 AH 注单，p. 9）

| 联赛区划代号（Association Code） | 联赛级别数（Number of Divisions） | 覆盖职业联赛名称（Divisions） |
| :--- | :---: | :--- |
| **Assoc-ENG（5 级职业体系）** | 5 | Premier League, Championship, League 1 & 2, Conference |
| **Assoc-SCO（4 级职业体系）** | 4 | Premier League, Championship, League 1 & 2 |
| **Assoc-DEU（甲乙两级体系）** | 2 | Bundesliga 1 & 2 |
| **Assoc-ESP（甲乙两级体系）** | 2 | La Liga 1 & 2 |
| **Assoc-ITA（甲乙两级体系）** | 2 | Serie A & B |
| **Assoc-FRA（甲乙两级体系）** | 2 | Ligue 1 & 2 |
| **Assoc-BEL（顶级甲级联赛）** | 1 | First Division A |
| **Assoc-GRC（顶级超级联赛）** | 1 | Super League 1 |
| **Assoc-NLD（顶级荷甲联赛）** | 1 | Eredivisie |
| **Assoc-PRT（顶级葡超联赛）** | 1 | Primeira Liga |
| **Assoc-TUR（顶级土超联赛）** | 1 | Super Lig |

#### Table 2 & Table 5：1X2 市场（Table 2，p. 12）与 AH 市场（Table 5，p. 24）按隐含胜率十等分位的赔付率 WLS 回归对比表

| 解释变量（Decile / Bet Type） | Table 2 (1X2 Spec 1) 系数 | Table 2 (1X2 Spec 1) 标准误 | Table 2 (1X2 Spec 2) 系数 | Table 2 (1X2 Spec 2) 标准误 | Table 5 (AH Market) 系数 | Table 5 (AH Market) 标准误 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Constant（基准 Decile 1）** | $0.8374^{***}$ | $(0.0148)$ | $0.8287^{***}$ | $(0.0162)$ | $0.9763^{***}$ | $(0.00860)$ |
| **Decile 2** | $0.0255$ | $(0.0182)$ | $0.0222$ | $(0.0182)$ | $-0.0114$ | $(0.00944)$ |
| **Decile 3** | $0.0575^{**}$ | $(0.0174)$ | $0.0500^{**}$ | $(0.0176)$ | $-0.0164$ | $(0.00945)$ |
| **Decile 4** | $0.0727^{***}$ | $(0.0168)$ | $0.0620^{***}$ | $(0.0171)$ | $-0.0035$ | $(0.00835)$ |
| **Decile 5** | $0.0938^{***}$ | $(0.0166)$ | $0.0826^{***}$ | $(0.0170)$ | $-0.0077$ | $(0.00927)$ |
| **Decile 6** | $0.1013^{***}$ | $(0.0163)$ | $0.0951^{***}$ | $(0.0164)$ | $-0.0124$ | $(0.00965)$ |
| **Decile 7** | $0.0938^{***}$ | $(0.0153)$ | $0.0983^{***}$ | $(0.0154)$ | $-0.0200$ | $(0.01203)$ |
| **Decile 8** | $0.0916^{***}$ | $(0.0156)$ | $0.0985^{***}$ | $(0.0163)$ | $-0.0177$ | $(0.01166)$ |
| **Decile 9** | $0.0920^{***}$ | $(0.0152)$ | $0.0995^{***}$ | $(0.0160)$ | $-0.0184^{*}$ | $(0.00915)$ |
| **Decile 10（最高胜率热门）** | $0.1295^{***}$ | $(0.0167)$ | $0.1373^{***}$ | $(0.0174)$ | $-0.0248^{*}$ | $(0.00998)$ |
| **Bet Type: Away（客胜虚拟变量）** | — | — | $0.0053$ | $(0.0073)$ | — | — |
| **Bet Type: Draw（平局虚拟变量）** | — | — | $0.0246^{*}$ | $(0.0110)$ | — | — |
| **样本量 $N$（控制联赛/赛季效应）** | $252,690$ | — | $252,690$ | — | $168,460$ | — |

> **核心实证发现**：在 1X2 市场（Table 2），常数项（Decile 1 最低概率冷门）平均返还率仅为 $0.8374$（净亏 $16.26\%$），而 Decile 10 系数高达 $+0.1295^{***}$（返还率升至 $0.9669$），证伪了 1X2 市场的等返还率假设；且在控制概率分位数后，平局返还率反而显著高出 $+0.0246^{*}$（散户厌恶平局导致平赔并未被过度压榨）。相反，在亚盘市场（Table 5），常数项高达 $0.9763^{***}$，Decile 2–8 系数全部接近 $0$ 且统计不显著，Decile 9–10 甚至呈微弱负向（$-0.0184^{*}, -0.0248^{*}$），**证明亚盘彻底消除了热门-冷门偏差**。

#### Table 3 & Table 7：1X2 市场（Table 3，p. 15）与亚盘市场（Table 7，p. 28）事前期望亏损率（Ex Ante）与事后实际亏损率（Ex Post）对比总表

| 投注组合策略（Betting Strategy） | 1X2 市场亏损率（Table 3） | 1X2 市场注单数 $N$ | 亚盘 AH 市场亏损率（Table 7） | 亚盘 AH 市场注单数 $N$ |
| :--- | :---: | :---: | :---: | :---: |
| **Ex Ante Expected Loss Rate（事前倒数和隐含期望亏损率 $1 - \hat{\mu}$）** | **6.46% (`0.0646`)** | 84,230 | **3.61% (`0.0361`)** | 84,230 |
| **Actual Loss Rate: All Bets（全部赛果等额投注实际亏损率）** | **7.83% (`0.0783`)** | 252,690 | **3.63% (`0.0363`)** | 168,460 |
| **Actual Loss Rate: Home & Away Bets（仅主胜与客胜注单）** | **7.77% (`0.0777`)** | 168,460 | **3.63% (`0.0363`)** | 168,460 |
| **Actual Loss Rate: Home Bets Only（仅押主队）** | 6.94% (`0.0694`) | 84,230 | 4.11% (`0.0411`) | 84,230 |
| **Actual Loss Rate: Away Bets Only（仅押客队）** | 8.60% (`0.0860`) | 84,230 | 3.16% (`0.0316`) | 84,230 |
| **Actual Loss Rate: Draw Bets Only（仅押平局）** | 7.96% (`0.0796`) | 84,230 | —（亚盘无独立平局注单） | — |
| **Actual Loss Rate: Strong / Favorite Bets（仅押让球优势方）** | 6.84% (`0.0684`) | 72,504 | 4.17% (`0.0417`)* | 69,910* |
| **Actual Loss Rate: Weak / Underdog Bets（仅押受让弱势方）** | 8.70% (`0.0870`) | 72,504 | 3.28% (`0.0328`)* | 69,910* |

> *注：Table 7 中 Strong/Weak 子样本（69,910 场）剔除了平手盘（Zero handicap $h=0$，共 $84,230 - 69,910 = 14,320$ 场）。在亚盘中，下盘受让方实际亏损率（$3.28\%$）与客队亏损率（$3.16\%$）甚至略低于让球方（$4.17\%$）与主队（$4.11\%$），与 1X2 市场下盘巨亏 $8.70\%$ 形成鲜明反差。

#### Table 4：亚盘走水/半退事件（Refunds）WLS 预测回归表（63,468 场含退本机制比赛，p. 21）

| 解释变量（基准：2011 赛季整数盘 Integer Handicap） | 回归系数（Coefficients） | 聚类标准误（Standard Errors） | 统计显著性与精算含义 |
| :--- | :---: | :---: | :--- |
| **Home Odds（主队亚盘赔率 $O_{iH}$）** | $0.0316$ | $(0.0539)$ | 不显著（$p > 0.50$）：主队赔率高低不预测是否走水 |
| **Away Odds（客队亚盘赔率 $O_{iA}$）** | $0.0235$ | $(0.0546)$ | 不显著（$p > 0.50$）：客队赔率高低不预测是否走水 |
| **2012 Season** | $-0.00235$ | $(0.00831)$ | 不显著：跨年走水率高度平稳 |
| **2013 Season** | $-0.00360$ | $(0.00866)$ | 不显著 |
| **2014 Season** | $0.00493$ | $(0.00855)$ | 不显著 |
| **2015 Season** | $-0.00215$ | $(0.00851)$ | 不显著 |
| **2016 Season** | $0.00493$ | $(0.00855)$ | 不显著 |
| **2017 Season** | $-0.00449$ | $(0.00836)$ | 不显著 |
| **2018 Season** | $-0.00210$ | $(0.00826)$ | 不显著 |
| **2019 Season** | $0.00353$ | $(0.00856)$ | 不显著 |
| **2020 Season** | $0.000989$ | $(0.00836)$ | 不显著 |
| **2021 Season** | $0.00952$ | $(0.00838)$ | 不显著 |
| **Handicap Type ending `.25`** | $0.00884^{*}$ | $(0.00400)$ | 显著偏高（$p < 0.05$）：`.25` 盘半退率（$29.26\%$）高于整数盘（$28.33\%$） |
| **Handicap Type ending `.75`** | $-0.0260^{***}$ | $(0.00521)$ | 极显著偏低（$p < 0.001$）：`.75` 盘半赢率（$25.62\%$）低于整数盘 |
| **样本量 $N$ / 拟合优度 $R^2$** | $N = 63,468$ | $R^2 = 0.003$ | 走水率仅取决于盘口尾数类型（`.0 / .25 / .75`），与单场水位无关 |

#### Table 6：四大亚盘盘型（Integer / `.25` / `.5` / `.75`）模型反演概率与实际赛果频率校准总表（p. 27 / ODL p. 705）

| 亚盘盘口尾数类型（Handicap Type） | 结算状态（Outcome State） | 反演计算概率均值（Mean of Calculated Probabilities） | 实际赛果发生频率（Fraction of Actual Outcomes） | 子样本场次 $N$（总计 84,230 场） |
| :--- | :--- | :---: | :---: | :---: |
| **Integer（整数走水盘 $0.0, \pm 1.0, \pm 2.0$）** | Strong team win bet（让球强队全赢 $P_{S2}$） | **0.3585** | **0.3550** | 23,730 |
| **Integer（整数走水盘 $0.0, \pm 1.0, \pm 2.0$）** | Weak team win bet（受让弱队全赢 $P_W$） | **0.3582** | **0.3617** | 23,730 |
| **Integer（整数走水盘 $0.0, \pm 1.0, \pm 2.0$）** | Refund（全额退本走水 $P_{S1}$） | **0.2833** | **0.2833** | 23,730 |
| **Handicap Type `.25`（如 $\pm 0.25, \pm 1.25$）** | Strong team bet wins（让球强队全赢 $P_{S2}$） | **0.4231** | **0.4224** | 29,250 |
| **Handicap Type `.25`（如 $\pm 0.25, \pm 1.25$）** | Weak team bet wins（受让弱队全赢 $P_W$） | **0.2843** | **0.2850** | 29,250 |
| **Handicap Type `.25`（如 $\pm 0.25, \pm 1.25$）** | Partial refund / Half-win for weak team（上输半/下赢半 $P_{S1}$） | **0.2926** | **0.2926** | 29,250 |
| **Handicap Type `.5`（如 $\pm 0.5, \pm 1.5$）** | Strong team bet wins（让球强队全赢 $P_S$） | **0.4946** | **0.4889** | 20,762 |
| **Handicap Type `.5`（如 $\pm 0.5, \pm 1.5$）** | Weak team bet wins（受让弱队全赢 $P_W$） | **0.5054** | **0.5111** | 20,762 |
| **Handicap Type `.5`（如 $\pm 0.5, \pm 1.5$）** | Refund（无走水） | **0.0000** | **0.0000** | 20,762 |
| **Handicap Type `.75`（如 $\pm 0.75, \pm 1.75$）** | Strong team bet wins（让球强队净胜 $\ge 2$ 全赢 $P_{S2}$） | **0.3042** | **0.3031** | 10,488 |
| **Handicap Type `.75`（如 $\pm 0.75, \pm 1.75$）** | Weak team bet wins（受让弱队不败全赢 $P_W$） | **0.4396** | **0.4407** | 10,488 |
| **Handicap Type `.75`（如 $\pm 0.75, \pm 1.75$）** | Partial refund / Half-win for strong team（上赢半/下输半 $P_{S1}$） | **0.2562** | **0.2562** | 10,488 |

> **注**：Hegarty & Whelan (2023, Footnote 10, p. 25) 规定在整数盘 $h=0$（平手盘）中将主队记为“Strong team”。四类盘型样本之和为 $23,730 + 29,250 + 20,762 + 10,488 = 84,230$ 场，其中存在走水/半退的样本为 $23,730 + 29,250 + 10,488 = 63,468$ 场（恰好对应 Table 4 的 $N = 63,468$）。在所有盘型中，公式（9）–（31）反演出的预测概率与实际赛果发生率的偏差均在 $0.0007 \sim 0.0057$ 以内，$t$ 检验全部无法拒绝无偏原假设。

---

### 3.3 Hegarty & Whelan Figures 1–7 视觉规律结构化转写

| 图表编号与物理页码 | 坐标轴与图例结构（Axes & Legend） | 关键视觉特征与数值拐点（Key Coordinates & Visual Regimes） | 证明的做市商精算规律（Actuarial Takeaway） |
| :--- | :--- | :--- | :--- |
| **Hegarty-Whelan Fig. 1**（p. 9） | 亚盘十进制赔率分布直方图（横轴：$O \in [1.6, 2.4]$，Winsorized $0.001$；纵轴：Density $\in [0, 4]$） | 红色虚线均值 `Mean = 1.92`（即 `0.92` 水），蓝色虚线 `10th Percentile = 1.77`（`0.77` 超低水），浅蓝虚线 `90th Percentile = 2.08`（`1.08` 满水） | 不同于美式让分盘固定赔率调盘口，足球亚盘以 $0.25$ 球离散锁定盘口、通过调节水位（$1.77 \sim 2.08$）吸收注额失衡与四分盘非对称收益 |
| **Hegarty-Whelan Fig. 2**（p. 12） | 1X2 市场 252,690 注按隐含胜率十等分位的平均含本回报柱状图（横轴分位均值：$0.14, 0.22, 0.26, 0.27, 0.29, 0.31, 0.34, 0.40, 0.48, 0.63$；纵轴：$[0.80, 1.00]$） | 柱高从左端 `0.14` 分位的 `$0.83`（亏损 `17%`）陡峭单调攀升至右端 `0.63` 分位的 `$0.98`（亏损仅 `2%`） | 直观证实 1X2 市场存在强烈的非线性热门-冷门偏差（FLB），盲目博取无亚盘支撑的 1X2 极端长尾冷门将遭受 $17\%$ 的庄家抽水剥削 |
| **Hegarty-Whelan Fig. 3**（p. 14） | 1X2 市场 20 个隐含概率分位数的校准图（横轴：事前隐含胜率；纵轴：事后实际胜率；红实线为 $45^\circ$ 线） | 蓝色实际胜率线在低概率端系统性位于 $45^\circ$ 线下方，在高概率端系统性位于 $45^\circ$ 线上方（WLS 强烈拒绝斜率 $=1$） | 1X2 传统归一化概率在两端失真：冷门实际胜率远低于赔率暗示值，热门实际胜率高于简单倒数归一化值 |
| **Hegarty-Whelan Fig. 4**（p. 16） | 1X2 市场按事前期望亏损率排序的 20 分位实际事后亏损率图（横轴：$[0.04, 0.08]$；纵轴：$[0.04, 0.10]$） | 除最左侧第 1 分位点外，其余 19 个分位的蓝色菱形虚线（Ex Post Loss）全部高悬于红色 $45^\circ$ 线之上（均值 $7.83\% > 6.46\%$） | 在 1X2 市场中，由于 FLB 的存在，使用标准 Overround 公式估算的抽水率系统性低估了真实亏损风险 |
| **Hegarty-Whelan Fig. 5**（p. 23） | 亚盘 168,460 注按全赢概率十等分位的平均含本回报柱状图（横轴分位均值：$0.26, 0.30, 0.33, 0.35, 0.38, 0.40, 0.43, 0.46, 0.49, 0.53$；纵轴：$[0.80, 1.00]$） | 十根柱高平稳整齐排列在 `0.96 ~ 0.97` 窄幅区间内（`0.26` 分位亏损 `3.5%`，`0.48` 分位亏损 `4.1%`），无单调倾斜 | 证明在相同的胜率跨度 $[0.26, 0.48]$ 内，1X2 市场冷门亏损率比热门高出 $50\%$ 以上（$9.4\%$ vs $6.1\%$），而亚盘完全平坦无偏 |
| **Hegarty-Whelan Fig. 6**（p. 26） | 亚盘 168,460 注 20 分位全赢概率校准图（横轴：事前预测全赢概率 $\in [0.25, 0.55]$；纵轴：实际全赢比例 $\in [0.25, 0.55]$） | 蓝色虚线（Fraction of Winning Bets）与红色 $45^\circ$ 对角实线严丝合缝重合，WLS 回归无法拒绝斜率 $=1$ | 证明经过走水率校准后的亚盘隐含概率公式（9）–（31）是真实净胜球胜率的无偏一致估计量 |
| **Hegarty-Whelan Fig. 7**（p. 29） | 亚盘 20 分位事前期望亏损率 vs 事后实际亏损率图（横轴：$[0.025, 0.050]$；纵轴标签：$0.025, 0.035, 0.045$） | 蓝色事后亏损曲线围绕红色 $45^\circ$ 线紧贴交织波动，全局均值 $3.63\%$ 与事前期望 $3.61\%$ 几乎完全相等 | 亚盘做市商不靠扭曲概率收割，而是严格维持透明、可预测的低抽水率（$3.61\%$），因此亚盘水位异动 $100\%$ 反映真实风险重定价 |

---

## 学术原典脚注与物理页码锚点

[^hegarty_whelan_2023]: Hegarty & Whelan (2023), *Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets*, UCD / MPRA Paper No. 116925, pp. 1–31, Section 2–5, Equations (1)–(34), Table 1–7 & Figure 1–7: "Again assuming the expected payout for all $1 bets is $\mu$, then market efficiency implies $P_{S2}O_S + P_{S1} = \mu$, $P_W O_W + P_{S1} = \mu$, $P_W + P_{S1} + P_{S2} = 1$. This is a system of three linear equations in four unknowns (the three probabilities and the expected return) so there is no unique solution... In contrast, we find that the Asian handicap betting market behaves in an efficient manner for the same set of matches. This market shows no pattern of favorite-longshot bias, its implied probabilities are unbiased and its implied ex ante expected loss rates accurately predict the actual ex post loss rates." (pp. 18, 30).
