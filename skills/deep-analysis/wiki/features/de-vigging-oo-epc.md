---
type: Concept
title: OO-EPC 等置信收益去水与概率主权基准
description: Goto 等的 OO-EPC 解析去水、FL-GLM 样本校准，以及本地机构流派与跨流派判读算子。
tags:
  - oo-epc
  - de-vigging
  - overround
  - probability-dominance
  - faction-stratification
  - collusion-operators
status: stable
generated:
  by: "antigravity/ce-work"
  at: "2026-11-28T05:35:00Z"
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: goto_2026_oo_epc
    resource: https://arxiv.org/abs/2604.17194
    title: "Goto, Takeishi & Yairi (2026) — Forecast Sports Outcomes under Efficient Market Hypothesis:\
  \ Theoretical and Experimental Analysis of Odds-Only and Generalised Linear Models\
  \ (arXiv:2604.17194, pp. 1–13, Table 1–7, Figure 1–2)"
    x-authors: "Kaito Goto, Naoya Takeishi & Takehisa Yairi"
    year: 2026
    usage_count: 274
  - id: dimitriadis_2021_corp
    resource: https://doi.org/10.1073/pnas.2016191118
    title: "Dimitriadis, Gneiting & Jordan (2021) — Stable Reliability Diagrams for Probabilistic\
  \ Classifiers (CORP, PNAS 118(8), pp. 1–6)"
    x-authors: "Timo Dimitriadis, Tilmann Gneiting & Alexander I. Jordan"
    year: 2021
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER w9422)"
    x-authors: "Steven D. Levitt"
    year: 2004
  - id: kaunitz_2017_mispricing
    resource: https://arxiv.org/abs/1710.02824
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers (arXiv:1710.02824v2,\
  \ pp. 1–30, Table 1)"
    x-authors: "Lisandro Kaunitz, Shenjun Zhong & Javier Kreiner"
    year: 2017
  - id: egidi_2018_bayesian_odds
    resource: https://arxiv.org/abs/1802.08848
    title: "Egidi, Pauli & Torelli (2018) — Combining Historical Data and Bookmakers' Odds in\
  \ Modelling Football Scores (arXiv:1802.08848, pp. 1–31, Table 1–3)"
    x-authors: "Leonardo Egidi, Francesco Pauli & Nicola Torelli"
    year: 2018
  - id: mandadapu_2024_ml_odds
    resource: https://arxiv.org/abs/2403.16282
    title: "Mandadapu (2024) — The Evolution of Football Betting: A Machine Learning Approach\
  \ to Match Outcome Forecasting and Bookmaker Odds Estimation (arXiv:2403.16282,\
  \ pp. 1–10, Table I–X)"
    x-authors: "Purnachandra Mandadapu"
    year: 2024
  - id: kaplun_2025_multimarket_devig
    resource: https://doi.org/10.3390/math13243976
    title: "Karimov, Koshkin, Kaplun & Butusov (2025) — Domain-Driven Identification of Football Probabilities (Mathematics 13, 3976, pp. 1–22, Tables 1–2, Figures 1–5)"
    x-authors: "Artur Karimov, Aleksandr Koshkin, Dmitrii Kaplun & Denis Butusov"
    year: 2025
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-15T07:40:00Z"
not:
  - term: 心算或比例归一近似替代 OO-EPC
    why: 比例去水与 OO-EPC 采用不同假设。原论文在 Algorithm 5 的正性条件失效时使用比例回退。
    instead: "采用等盈利置信度 OO-EPC 算法获得去水概率与抽水率，区分商业市场与高抽水零售体制（详见 [bookmaker-io-and-biases](bookmaker-io-and-biases.md)）。"
  - term: 单凭欧指 OO-EPC 去水概率直接拍板最终 1X2 结论
    why: 单机构去水估计不能独立解释跨盘口价差，平局偏差需区分机构和算法。
    instead: "对照 [asian-handicap-euro-mapping](asian-handicap-euro-mapping.md)\
  \ 与 [price-over-handicap](../playbooks/price-over-handicap.md) 做欧亚三盘联审。"
  - term: 在深盘（<=-1.0）触发掩护出货算子时前台 1X2 双选仅配“主胜+平局”而机械排除受让方独赢
    why: 【本地策略】深盘筹码集中的方向需要注额验证，净赔付随赔率及资金比例共同变化。
    instead: "触发掩护出货算子时，把受让方独赢与受让方赢盘纳入胜平负三端、亚盘与大小球对质；若跨市场证据指向派发，可在前后台保持双盘自洽的前提下提高受让方爆冷与让负的优先级，并保留竞争解释（详见 [false-favorite-trap](../playbooks/false-favorite-trap.md)\
  \ 与 [multi-book-consensus-collapse](../playbooks/multi-book-consensus-collapse.md)）。"
---

# OO-EPC 等置信收益去水与概率主权基准

> 本卡用于第 2 步欧指去水。§1.3 是本系统四类机构和三个算子的归口，去水和拟合结果以 Goto 等原典为准。

---

## 一、核心理念与做市商精算机理

### 1.1 有效市场假说（EMH）下的去水刚需与两大心算失真

Goto 等把胜平负报价转换为市场隐含概率。设 $q_i=1/O_i$，在单一胜出市场，账面概率和为 $s=\sum_iq_i$，超额为 $s-1$。归一化估计的质量需要用实际赛果评估。[^goto_2026_oo_epc]

Egidi 研究的是基础归一化或 Shin 后的赔率信息先验。Mandadapu 给出概率与十进制赔率的倒数换算及分类结果，两者均未使用 OO-EPC。[^egidi_2018_bayesian_odds][^mandadapu_2024_ml_odds]

**【本地策略】** 借用市场概率估算给定十进制赔率的净期望 $p_i O_i-1$。Kaunitz 论文的共识和触发式另见 [共识与错价](consensus-and-mispricing-arbitrage.md)。赛后可用 CORP 分解 $\bar S=\mathrm{MCB}-\mathrm{DSC}+\mathrm{UNC}$ 检查概率可靠性。[^kaunitz_2017_mispricing][^dimitriadis_2021_corp]

### 1.2 去水假设与样本检验

- **比例去水** 对各项施加同一比例，相当于 FL-GLM 的 $\beta=1$（Property 5）。Table 4 的拟合点估计为 1.06–1.15。
- **Shin 转换** Table 3 的相关系数为 0.0661–0.1085，$p$ 值为 0.4093–0.6159。机构和赛季均值的比较未检出显著相关，样本没有为论文讨论的 Shin 前提提供显著支持。
- **Power 法** 逐场选指数使概率和归一。Table 4 的 FL-GLM 平均归一化项为 0.95–0.98。
- **传统 GLM** Table 2 的样本中，FL-GLM 显著优于另两种 Logistic 模型。以上是特定数据、指标与模型的比较（PDF 第 8–10 页）。[^goto_2026_oo_epc]

### 1.3 【本地策略】四大做市流派分工与三大机构合谋判别算子（Faction Stratification & Collusion Operators）
以下机构分类、算子参数、时间窗口和分流条件属于本系统规则。报价共振用作复核信号。涉及真实注额、机构意图或内幕的判断须单列证据或标作假设。[^levitt_2004_bookmaker]
1. **四大做市流派全谱系分工（戒除平博一言堂，每场强制至少 2 类不同流派交叉对质）**：
   - ① **尖锐标杆流派** 平博、易胜博、沙巴（IBC/SBO）。
   - ② **商业散户零售流派** 皇冠、Bet365、188Bet、伟德。
   - ③ **欧陆体系防守哨兵流派** 威廉希尔、立博、澳彩、SNAI、Interwetten、Bwin。
   - ④ **交易所与共识池流派** 必发、香港马会、Marathon、Betway、Unibet、Paddy Power、10Bet。
   - **体彩物理隔离** 体彩独立作体彩平博剪刀差，不计入国际机构同向变化的分子和分母。
   - **【两层价格发现领滞层级（Pure-Odds Lead-Lag Hierarchy）】**：高限额尖锐标杆（平博 `177`/`47`）、高流动性交易所（必发 `2`，有效返还率 $\ge 95.0\%$，即账面倒数和 $\le 1.052632$；若 `t0` 初盘返还率 $<95.0\%$ 属早盘薄池高抽水，须改取 `有效初盘t_liq` 或 Query #7 首个 $\ge 95.0\%$ 有效关键帧核算 $\Delta p_{\text{BF}}$，最新盘前仍无有效帧则降级由平博+亚盘判定）与亚盘 7 家主盘共识构成**领先价格发现池**，零售商业欧指为**滞后跟随池**。据此界定两类早盘/临盘领滞背离标签（均严禁由滞后商业欧指 `<60%` 一票抹杀领先信号）：
     - **子型 A · `[⚡领先盘背离]`（尖锐+交易所+同/退盘亚盘领先走弱）**：`177 平博` 净去水走弱（$\Delta p_{\text{Pin}}<0$ 且无临盘反向猛挺热门）、有效 `2 必发`（返还率 $\ge 95\%$；若非核心 4 家的必发合法缺席或低流动性，降级由平博+亚盘判定）同步 $\Delta p_{\text{BF}}<0$，且**同盘或退盘亚盘**（严格排除 `-0.75→-1.0` 等主动升盘自然高水）出现主流 $\ge 5/7$ 满水（$\ge 1.00$）或 $\ge 4/7$ 临盘回弹且原盘热门低水 `0` 家，同时滞后商业欧指全周期升热尚 `<60%`。
     - **子型 B · `[⚡尖锐-交易所背离]`（平博单边挺热 vs 交易所/商业反走）**：平博单边稳守或微挺热门，而有效必发净回吐 $\ge 2.0\text{pp}$ 且商业欧指 $\ge 60\%$ 逆势升热。
2. **三大跨流派机构合谋判别算子（Pinnacle × Retail × Sentinel 双轴测度）**：
   - ① **【掩护出货算子】** 检查特许或商业报价与平博分化、欧亚贴水背离和交易所方向。参考参数为去水剪刀差至少 3.5 个百分点、平博相对初盘下降至少 1.5 个百分点或欧亚贴水差至少 `+0.08`，以及亚盘退档或临盘贴水上升至少 `+0.04`。用全周期同口径核对。
     - **浅盘复核** 平手升平半、守平半或退档后恢复平半时，比较动态公允贴水。`+0.05` 为本地复核参照。恢复平半的典型本地情景为临盘 6 小时内至少 5/7 家恢复盘位，且平博让球方去水概率居首并达到 40%。若初盘偏向现受让方（贴水 ≤0.88，现让球方 ≥0.96），升平半后强方报价仍 ≥2.40、上盘贴水 ≥1.00，且大小球线 ≤2.0，另核对假升盘诱上解释。公允计算见 [欧亚折算 §2.5](asian-handicap-euro-mapping.md#L262)。
     - **深盘复核** 整球档退档伴随大球升档、优势方去水下跌时，审查受让独赢、平局及退本分支。`-1.50/-1.25` 退至 `-1.00`，同时参考平博独赢涨幅 `+0.15`、去水胜率下移 5 个百分点、大小球 `2.75→3.0` 及必发平赔抬升 `+0.50`，作为本地组合示例。**【假设数值算例】** 优势方筹码占 85%、受让方独赢占 5% 只用于比较净赔付情景。[净赔付恒等式](bookmaker-io-and-biases.md#L69) [多机构共识](../playbooks/multi-book-consensus-collapse.md)
   - ② **【共振设防算子】** 对照跨流派同步变动、亚盘稳守或升档。贴水 `0.85–0.88`、平博去水抬升 `1.5` 个百分点作复核参数。[分层设防](../playbooks/tiered-defense-mismatch.md)
   - ③ **【内幕警报算子】** 单庄急调且受让端出现同盘位跨市场响应时登记异常。亚盘贴水下降 `0.08` 可作提示，进一步核对停盘、采样时差及公开消息。[压赔压制](../playbooks/crushing-vig-suppression.md)

---

## 二、数学模型、定理与核心公式推导

以下公式整理自 Goto 等（PDF 第 3–7、11 页），以足球单场仅一个胜出赛果为主要应用范围。[^goto_2026_oo_epc]

### 2.1 四类现有纯赔率去水算法数学定义（Algorithms 1–4）

设比赛共有 $k$ 个完备互斥赛果（足球 1X2 市场中 $k=3$），最终胜出赛果数为 $t$（标准独赢市场 $t=1$）。做市商报价向量为 $\mathbf{x} = [x_1, x_2, \dots, x_k]$，赔率倒数向量为 $\mathbf{x}^{-1} = [x_1^{-1}, x_2^{-1}, \dots, x_k^{-1}]$（其中 $x_i^{-1} = 1/x_i$），账面总概率（Booksum）定义为 $s = \sum_{i=1}^{k} x_i^{-1}$。

1. **Algorithm 1：比例去水法（Multiplicative Conversion）**：
   $$s = \frac{1}{t} \sum_{i=1}^{k} x_i^{-1}, \qquad \hat{y}_i = \frac{x_i^{-1}}{s} = \frac{t \cdot x_i^{-1}}{\sum_{j=1}^{k} x_j^{-1}}, \quad i = 1, \dots, k$$
2. **Algorithm 2：Shin 转换数值变体（Numerical Variant of Shin Conversion, Štrumbelj 2014）**：
   设收敛阈值 $\delta = 10^{-12}$，初始化前步与当前步内幕交易者比例 $z_\alpha = 0,\; z_\beta = 1/\delta$，账面总和 $s = \sum_{i=1}^{k} x_i^{-1}$。当 $|z_\alpha - z_\beta| > \delta$ 时循环迭代更新：
   $$z_\alpha \leftarrow z_\beta, \qquad z_\beta \leftarrow \frac{\sum_{i=1}^{k} \sqrt{z_\alpha^2 + 4(1 - z_\alpha)\frac{x_i^{-2}}{s}} - 2}{k - 2}$$
   收敛后输出隐含概率向量：
   $$\hat{y}_i = \frac{\sqrt{z_\beta^2 + 4(1 - z_\beta)\frac{x_i^{-2}}{s}} - z_\beta}{2(1 - z_\beta)}, \quad i = 1, \dots, k$$
3. **Algorithm 3：Shin 转换解析变体（Analytical Variant of Shin Conversion, Kizildemir et al. 2025）**：
   对每个赛果 $i$ 计算互补向量 $c_i$、分项内幕参数 $z_i$、未归一化概率 $\hat{y}_i$ 与归一化因子 $t^*$：
   $$c_i = x_i^{-1} - (s - x_i^{-1}) = 2x_i^{-1} - s, \qquad z_i = \frac{(s - 1)(c_i^2 - s)}{s(c_i^2 - 1)}$$
   $$\hat{y}_i = \frac{\sqrt{z_i^2 + 4(1 - z_i)\frac{x_i^{-2}}{s}} - z_i}{2(1 - z_i)}, \qquad t^* = \frac{1}{t}\sum_{i=1}^{k} \hat{y}_i, \qquad \bar{\hat{y}}_i = \frac{\hat{y}_i}{t^*}$$
4. **Algorithm 4：幂律去水法（Power Conversion, Clarke et al. 2017）**：
   初始化幂常数 $\beta = 1.0$ 与极小正步长 $\alpha > 0$，当 $\sum_{i=1}^{k} x_i^{-\beta} > t$ 时递增 $\beta \leftarrow \beta + \alpha$，终止时输出：
   $$\hat{y}_i = x_i^{-\beta}, \quad i = 1, \dots, k$$

### 2.2 Shin 转换的极限（Propositions 1 & 2）

原文在第 3–4 页讨论内幕参数趋零的极限。数值变体在单一胜出且概率和为 1 的约束下得到 $s\to1$。解析变体归一化后的极限为比例转换。若 $s=t$，限值等于赔率倒数。不能仅由归一化后概率和为 $t$ 反推出 $s=t$。[^goto_2026_oo_epc]

### 2.3 OO-EPC 等盈利置信度去水模型推导（Proposition 3 & Algorithm 5）

- **Proposition 3（做市商等利目标下的独立注单线性律）**：*做市商无论哪种赛果打出均获得相同利润率的目标（Sumpter, 2016），隐含了押注在各赛果上的独立注单数量与该赛果的赔率倒数 $x_i^{-1}$ 呈严格线性正比关系。*
  **证明**：设与各赛果独立注单数量成正比的权重向量为 $\mathbf{b} = [b_1, b_2, \dots, b_k]$。当赛果 $j$ 最终胜出时，做市商获得的利润率为 $1 - \frac{b_j x_j}{\sum_{i=1}^{k} b_i}$。当做市商在任意赛果下获得相等利润率时：
  $$1 - \frac{b_1 x_1}{\sum_{i=1}^{k} b_i} = 1 - \frac{b_2 x_2}{\sum_{i=1}^{k} b_i} = \dots = 1 - \frac{b_k x_k}{\sum_{i=1}^{k} b_i} \iff b_1 x_1 = b_2 x_2 = \dots = b_k x_k$$
  当取 $b_i = x_i^{-1} = 1/x_i$（$\forall i$）时，恒有 $x_1^{-1} x_1 = x_2^{-1} x_2 = \dots = x_k^{-1} x_k = 1$。因此各赛果的独立注单量正比于其赔率倒数 $x_i^{-1}$，证毕。$\blacksquare$

- **Algorithm 5（OO-EPC 闭式去水算法）**：
  由于独立注单样本量正比于 $x_i^{-1}$，选项 $i$ 的赔率倒数标准误差（Standard Error, SE）分母即为 $x_i^{-1}$：
  $$\sigma_i = \sqrt{\frac{x_i^{-1}\left(1 - x_i^{-1}\right)}{x_i^{-1}}} = \sqrt{1 - x_i^{-1}}, \quad i = 1, \dots, k$$
  为使所有赔率倒数扣减相同倍数 $z$ 的标准误差后总和恰好等于成功赛果数 $t$，统一扣减系数 $z$ 为：
  $$z = \frac{\left(\sum_{i=1}^{k} x_i^{-1}\right) - t}{\sum_{i=1}^{k} \sigma_i} = \frac{\left(\sum_{i=1}^{k} x_i^{-1}\right) - t}{\sum_{i=1}^{k} \sqrt{1 - x_i^{-1}}}$$
记 $q_i=x_i^{-1}$。论文 Algorithm 5 第 6 步严格要求对每项 $z<q_i/\sigma_i$，即每个候选输出 $q_i-z\sigma_i>0$。若任一项不满足，包括等于零，作者在实验中按 Algorithm 1 对同一组赔率做比例回退（PDF 第 5–6 页）。足球样本正性约束通过率超过 99.9%。
  $$\hat{y}_i = x_i^{-1} - z\sigma_i = \frac{1}{x_i} - \left(\frac{\sum_{j=1}^{k} x_j^{-1} - t}{\sum_{j=1}^{k} \sqrt{1 - x_j^{-1}}}\right)\sqrt{1 - \frac{1}{x_i}}, \quad i = 1, \dots, k$$

### 2.4 FL-GLM 广义线性模型、等价性质与双参数平局扩展（Algorithm 6, Proposition 4, Properties 5–6, Proposition 7）

- **Algorithm 6（FL-GLM 单参数冷热校准模型）**：给定历史比赛赔率倒数矩阵 $X^{-1}$ 与真实赛果独热矩阵 $Y$，通过梯度上升迭代更新唯一参数 $\beta$ 以最大化多项对数似然：
  $$\hat{Y}_{ij} = X_{ij}^{-\beta}, \qquad \bar{\hat{Y}}_{ij} = \frac{\hat{Y}_{ij}}{\sum_{m=1}^{k} \hat{Y}_{im}} = \frac{X_{ij}^{-\beta}}{\sum_{m=1}^{k} X_{im}^{-\beta}}, \qquad \ln L = \sum_{i=1}^{n} \sum_{j=1}^{k} Y_{ij} \ln \bar{\hat{Y}}_{ij}$$
- **Proposition 4**：*当传统幂律回归 $\hat{y} = \exp(\beta_0) X^{-\beta}$ 的固定截距项 $\exp(\beta_0)$ 被自适应归一化项 $\exp(\beta_{0,i}) = 1 / \sum_{j=1}^{k} X_{ij}^{-\beta}$ 替换时，幂律回归严格等价于 FL-GLM。*
- **Property 5**：*当 $\beta = 1.0$ 时，FL-GLM 退化为比例去水法（Algorithm 1）：$\bar{\hat{Y}}_{ij} = X_{ij}^{-1} / \sum_{m=1}^{k} X_{im}^{-1}$。*
- **Property 6**：*当移除归一化分母（即假定 $\sum_{j=1}^{k} \hat{Y}_{ij} = 1$）并将 $\beta$ 替换为逐场参数向量时，FL-GLM 退化为幂律去水法（Algorithm 4）：$\bar{\hat{Y}}_i = x^{-\beta}$。*
- **Proposition 7（对数损失与赔率比）** 对同一赛果，若 $L_B-L_A=\ln(O_B/O_A)$，则 $O_B/O_A=\exp(L_B-L_A)$。均值差对应几何平均比率。该式不包含实际投注份额，不能直接给出庄家现金毛利。原文第 7 页的比值方向与所写指数符号有出入，此处按定义推导。[^goto_2026_oo_epc]
- **双幂平局扩展（PDF 第 11 页）** 属于未来工作。作者假设若平局冷热偏差更弱，拟合出的平局幂小于决胜幂。该稿未报告双幂扩展的实证结果。[^goto_2026_oo_epc]

### 2.5 跨市场联合去水一致性探针（Kaplun & Butusov 2025）与使用边界

Karimov、Koshkin、Kaplun 与 Butusov（2025）在 359,035 场比赛上将单个互斥组的去水外推升级为跨市场联合反演（`sysID`）：将胜平负、双选、双方进球、大小球与半数让球等所有已知玩法联立为对未知比分分布的约束方程，并以 Dixon–Coles 参数向量 $(\lambda_1, \lambda_2, \rho)$ 在 $G_{\max}=50$ 网格上通过 `L-BFGS-B` 最小化加权平方残差和。其在 Bootstrap BS/Log-Loss、全分箱 BSS 与蒙特卡洛累积利润收敛上均优于 11 种单市场去水方法（实证全表见 [kaplun-2025-zou-2020-tables](../evaluation/kaplun-2025-zou-2020-tables.md)）。[^kaplun_2025_multimarket_devig]

**三道项目隔离防线（严禁越界）**：
1. **玩法范围限制**：原文 Table 2 与 §2.2 明确**排除**含走水退本（push/void）的整数盘及亚洲四分之一盘（仅保留 $P = n + 0.5$ 半数线）；跨市场核对四分之一亚盘时仍须结合 [欧亚双盘理论折算标尺](asian-handicap-euro-mapping.md)。[^kaplun_2025_multimarket_devig]
2. **仅作庄家估值复原，不可单跑盈利**：原文 §3.3 明言该方法旨在贴近单一做市商内部真值估计，受 5–15% 抽水压制，不能仅靠还原概率单独产生正 ROI；实操中异常大残差（原文 `<1%` 极值场）只作“**单边市场与其余盘口内禀矛盾探针**”。
3. **【本地策略】守死 2026-10-29 暂停独立泊松边界**：跨市场一致性概念仅用于反审 `1X2 + 亚盘 + 大小球` 之间是否矛盾与是否充分吸收流动性；**严禁**借反演所得 $(\lambda_1, \lambda_2, \rho)$ 绕开三端对质、直接预测单场比分或裁决胜平负（见 [goal-processes-skellam](goal-processes-skellam.md)）。
---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

足球样本为 football-data.co.uk **2012–2024 赛季、90,014 场、五家机构**（PDF 第 7 页）。另有 **9 届 Kaggle 大学篮球预测竞赛**的解法结果（第 11–12 页 Tables 5–7），其中 5 届进入前 10%。参赛方案含其他处理，成绩不能单独归因于 OO-EPC。[^goto_2026_oo_epc]

Table 1（第 8 页）中 OO-EPC 在 Bet&Win、Interwetten、Pinnacle 的对数损失比较领先。Bet365 的 Numerical Shin、Power 及 William Hill 的 Power 显著优于 OO-EPC。Figure 1（第 8–9 页）报告 OO-EPC 在部分机构显著低估平局，Pinnacle 和 William Hill 未达显著。[^goto_2026_oo_epc]

下表是第 9 页 **Table 4** 的两项原指标。全部 Tables 1–7、Figures 1–2 见 [Goto 证据表](../evaluation/goto-2026-tables.md)。[^goto_2026_oo_epc]

| Bookmaker | FL-GLM 的 β | FL-GLM 归一化项均值 |
| --- | ---: | ---: |
| Bet365 | 1.08 | 0.98 |
| Bet&Win | 1.12 | 0.96 |
| Interwetten | 1.15 | 0.95 |
| Pinnacle | 1.06 | 0.97 |
| William Hill | 1.12 | 0.96 |

---

## 四、定价应用与事后审计

**【本地策略】** 分别保留商业机构、交易所、零售体制的报价快照。用同机构初终盘的去水变化、账面超额和实际让球贴水核对。抽水数值、平博领跑和机构集中只提供参考，记录替代解释与反证。盘口折算见 [欧亚折算](asian-handicap-euro-mapping.md)。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **【本地策略】** 使用数学工具计算去水，保留所用机构、三项完整报价、时间戳与概率口径。
2. **论文回退边界** §2.3 的比例回退只对应原实验的正性条件不满足。它不等同于跨机构最高价拼盘、低账面概率和或输入缺失的业务处置规则。[^goto_2026_oo_epc]
3. **【本地策略】** 当平局概率影响结论时，结合机构差异和 [平局压缩](../playbooks/draw-compression-lock.md) 核查。
4. **【本地策略】** 按三盘结算解释背离。参见 [以赔换盘](../playbooks/price-over-handicap.md) 与 [假摔](../playbooks/head-fake.md)。
5. **关联路由**：[odds-timeseries-dynamics](odds-timeseries-dynamics.md)、[scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)、[bookmaker-io-and-biases](bookmaker-io-and-biases.md)、[consensus-and-mispricing-arbitrage](consensus-and-mispricing-arbitrage.md)、[crushing-vig-suppression](../playbooks/crushing-vig-suppression.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^goto_2026_oo_epc]: Goto, Takeishi & Yairi (2026), *Forecast Sports Outcomes under Efficient Market Hypothesis* (`arXiv:2604.17194v1`), pp. 1–13, Alg. 1–6, Prop. 1–7；实证全表见 [goto-2026-tables](../evaluation/goto-2026-tables.md)。
[^dimitriadis_2021_corp]: Dimitriadis, Gneiting & Jordan (2021), *Stable reliability diagrams for probabilistic classifiers* (`PNAS 118(8)`), pp. 1–6；见 [dimitriadis-2021-tables](../evaluation/dimitriadis-2021-tables.md)。
[^levitt_2004_bookmaker]: Levitt，NBER w9422，PDF 第 9–10、21 页。[原典证据表](../evaluation/levitt-2004-andrikogiannopoulou-2011-tables.md)
[^kaunitz_2017_mispricing]: Kaunitz 等，arXiv:1710.02824v2，PDF 第 6–9 页。[原典证据表](../evaluation/kaunitz-2017-mandadapu-2024-tables.md)
[^egidi_2018_bayesian_odds]: Egidi 等，arXiv:1802.08848，PDF 第 7–14 页。[原典证据表](../evaluation/feng-2017-egidi-2018-tables.md)
[^mandadapu_2024_ml_odds]: Mandadapu (2024), *The Evolution of Football Betting* (`arXiv:2403.16282`), pp. 1–10；见 [kaunitz-2017-mandadapu-2024-tables](../evaluation/kaunitz-2017-mandadapu-2024-tables.md)。
[^kaplun_2025_multimarket_devig]: Karimov, Koshkin, Kaplun & Butusov (2025), *Domain-Driven Identification of Football Probabilities* (`Mathematics` 13, 3976, DOI: `10.3390/math13243976`), pp. 1–22；实证全表见 [kaplun-2025-zou-2020-tables](../evaluation/kaplun-2025-zou-2020-tables.md)。
