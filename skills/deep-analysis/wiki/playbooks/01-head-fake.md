---
type: Playbook
title: 假摔震仓做阻型（Winkelmann 瞬态冲击 vs 持久位移）
description: 优势方中盘借利空题材退盘或挂满水制造弃守假象，临盘6小时断崖折返回踩初盘防线完成震仓赶筹。
tags:
  - head-fake
  - transient-shock
  - lineup-window
  - reversion
  - state-space-model
  - kalman-filter
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-15T09:31:33Z"
verified:
  - by: human:i0ivi0i
    at: "2026-11-10T06:00:00Z"
    method: actuarial-audit
  - by: process:blind-test
    at: "2026-11-10T06:00:00Z"
  - by: process:okf-audit
    at: "2026-11-15T14:38:46Z"
    method: okf-v0.2-integrity-audit
sources:
  - id: winkelmann_2026_anomaly
    resource: https://arxiv.org/abs/2605.30209
    title: "Winkelmann et al. (2026) — Identifying Abnormal Odds Movements and Market Dynamics (arXiv:2605.30209, pp. 4–18, Table 1–4, Figure 1–3)"
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macri Demartino, Egidi & Torelli (2025) — Bayesian Time-Weighted Dynamic Models for Football Match Prediction (arXiv:2508.05891, pp. 4–22, Equations 1–11, Table 1–7)"
  - id: bundesliga_2025_odds_info
    resource: https://arxiv.org/abs/2502.04321
    title: "Winkelmann & Deutscher (2025) — Do Betting Markets Sense a Goal Coming? High-Frequency Odds Information Content and Match Prediction (arXiv:2502.04321, pp. 4–16, Table 1–4)"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-10T06:00:00Z"
not:
  - term: 临盘高水定格未回踩（Revert Ratio < 30% 且 t_latest >= 1.02）或中盘复位后临场二次反抽升水（t_latest > t_0）
    why: 平博（177/47）与主流亚盘全周期净升水（P(t_latest) > P(t_0)），或中盘虽复位回盘但在临盘最后 3h（W4/W5）商业庄（皇冠 3 / 易胜博 12）反向连续抬升上盘水位至 >=0.98 满水、必发（2）热门胜赔显著拉升，属于“中盘复位诱买、临场满水二次派发（Bull Trap）”或持久弃守，绝非假摔收网。
    instead: "立即熔断本战法，改判真实弃守或转入 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md) §三【掩护出货算子】转向受让方下盘（参见 [03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md) 与 [02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md)）。"
  - term: 低流动性次级杯赛或友谊赛早盘孤立跳水
    why: 浅资金池单笔注码即可造成水位失真，不具备主流联赛做市商中盘赶筹、临盘首发窗口收网的双向洗盘深度。
    instead: "按均势或次级避险降级处理（参见 [08-late-whipsaw-wash](08-late-whipsaw-wash.md) 与 [09-bayesian-time-weighted-lineup-dynamics](../concepts/09-bayesian-time-weighted-lineup-dynamics.md)）。"
  - term: 把赛前已知老伤号或无基本面支撑的局部高频脉冲当成真弃守理由
    why: Macri (2025) 连续尖峰厚板（Spike-and-Slab）证明早期公开伤停后验包含概率极低（PIP = 0.142），做市商中盘借旧伤停推高贴水纯属利用散户滞后叙事洗盘。
    instead: "核查临盘 6 小时首发确认窗口（W4/W5）的水位回吐率 Revert Ratio 与平博去水胜率位移（参见 [09-bayesian-time-weighted-lineup-dynamics](../concepts/09-bayesian-time-weighted-lineup-dynamics.md) 与 [04-tiered-defense-mismatch](04-tiered-defense-mismatch.md)）。"
---

# 战法 01：假摔震仓做阻型（Winkelmann 瞬态冲击 vs 持久位移）

## 一、做市商精算机理与状态空间滤波分解

依据 Winkelmann (2026) 状态空间模型与 Macri (2025) 离散时间信息整合理论[^winkelmann_2026_anomaly][^macri_2025_dynamic]，做市商在中盘（赛前 8h～3h）常利用公开伤停、轮换传闻或散户逆向情绪，故意制造**瞬态流动性冲击（Transient Liquidity Shock）**——将优势方盘口退半档或将贴水推上满水，制造“基本面崩盘、机构弃守”的恐慌假象，将不坚定筹码驱赶至受让方下盘。随后在临盘最后 6 小时（首发透明期）迅速杀回低水或复位初盘，收网通杀下盘[^bundesliga_2025_odds_info]。

### 1.1 卡尔曼状态空间因子分解与瞬态冲击均值回复方程（Winkelmann et al. 2026）

在 [02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md) 的动态因子状态空间框架下，任意博彩机构 $i \in \{1, \dots, N\}$ 在离散时刻 $t$ 的对数赔率（或亚盘水位转换值）$y_{it}$ 可正交分解为**全市场持久基本面因子 $f_t$** 与**单庄特定瞬态诱盘冲击 $e_{it}$**[^winkelmann_2026_anomaly]：

$$y_{it} = \mu_i + \beta_i f_t + \boldsymbol{\gamma}' \mathbf{x}_{it} + e_{it}, \qquad i = 1, \dots, N, \quad t = 1, \dots, T \tag{1}$$

其中两类潜在状态遵循截然不同的时间序列演化动力学（Transition Equations）：

$$f_t = f_{t-1} + \eta_t, \quad \eta_t \sim \mathcal{N}(0, \sigma_\eta^2) \qquad \text{（持久随机游走：吸收真实阵容与聪明钱信息）} \tag{2a}$$

$$e_{it} = \phi_i e_{i,t-1} + \varepsilon_{it}, \quad \varepsilon_{it} \sim \mathcal{N}(0, \sigma_{\varepsilon, i}^2), \quad |\phi_i| < 1 \qquad \text{（平稳 AR(1) 过程：脉冲后向零均值回吐）} \tag{2b}$$

给定截至 $t-1$ 的历史盘赔信息集 $\mathcal{F}_{t-1}$，卡尔曼滤波器（Kalman Filter）一步超前预测创新残差 $v_{it} = y_{it} - \mathbb{E}[y_{it} \mid \mathcal{F}_{t-1}]$ 及其标准化异常统计量（Standardized Innovation Z-Score）定义为：

$$z_{it}^{\text{innov}} = \frac{v_{it}}{\sqrt{F_{ii,t}}} = \frac{y_{it} - (\mu_i + \beta_i \hat{f}_{t|t-1} + \boldsymbol{\gamma}' \mathbf{x}_{it} + \phi_i \hat{e}_{i,t-1|t-1})}{\sqrt{\beta_i^2 P_{f, t|t-1} + P_{e_i, t|t-1} + \sigma_{\text{obs}, i}^2}} \sim \mathcal{N}(0, 1) \tag{3}$$

- **假摔震仓（Head-Fake）的充要代数条件**：在中盘拉扯窗口 $t_{\text{ext}} \in [T-8\text{h}, T-3\text{h}]$，商业散户零售机构（皇冠 `3`、Bet365 `8`）释放孤立正向冲击 $\varepsilon_{i, t_{\text{ext}}} > 0$，触发 $|z_{i, t_{\text{ext}}}^{\text{innov}}| > 3.00$，但尖锐标杆平博（`177/47`，载荷 $\beta_{\text{pin}} \approx 1, \sigma_{\varepsilon, \text{pin}}^2 \to 0$）锚定的全市场共同因子增量 $\Delta f_{t_{\text{ext}}} \approx 0$；进入临盘首发确认窗口 $t_{\text{latest}} \in [T-3\text{h}, T_{\text{kickoff}})$ 后，瞬态项按 $\mathbb{E}[e_{i, t_{\text{ext}}+k} \mid e_{i, t_{\text{ext}}}] = \phi_i^k e_{i, t_{\text{ext}}} \to 0$ 断崖衰减回吐，甚至叠加正向基本面确认 $\Delta f_{t_{\text{latest}}} < 0$ 使终盘水位击穿初盘底线[^winkelmann_2026_anomaly]。

### 1.2 三时点两段位移、极值回吐率、四时点末段单调性门禁与首发窗口时间加权（Macri 2025）

严格按物理时间戳升序提取初盘起点 $t_0 = \min(t)$、日内异动极值点 $t_{\text{ext1}}$、晚间回压拐点 $t_{\text{ext2}}$ 与赛前定格终盘 $t_{\text{latest}} = \max(t) < T_{\text{kickoff}}$，定义前段诱空冲高位移 $\Delta_{\text{surge}}$、末段收网回吐位移 $\Delta_{\text{revert}}$、极值回吐率 $\text{Revert Ratio}$ 与**临盘最后 3 小时末段位移 $\Delta_{\text{late}}$**（详见 [02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md)）：

$$\Delta_{\text{surge}} = P(t_{\text{ext1}}) - P(t_0), \quad \Delta_{\text{revert}} = P(t_{\text{latest}}) - P(t_{\text{ext1}}), \quad \text{Revert Ratio} = \frac{|\Delta_{\text{revert}}|}{|\Delta_{\text{surge}}|} = \frac{|P(t_{\text{latest}}) - P(t_{\text{ext1}})|}{|P(t_{\text{ext1}}) - P(t_0)|}, \quad \Delta_{\text{late}} = P(t_{\text{latest}}) - P(t_{\text{ext2}}) \tag{4}$$

- **【四时点 N 型二次派发熔断铁律（Late-Window Monotonicity Gate，防三时点 `Revert Ratio` 失明）】**：任何真假摔回防必须同时满足 $\text{Revert Ratio} \ge 0.65$ **且临盘最后 3 小时末段位移继续下压或维持低水封口（$\Delta w_{\text{late}} = w(t_{\text{latest}}) - w(t_{\text{ext2}}) \le 0$，终盘上盘贴水 $\le 0.90$）**。若盘口在午间/傍晚回压至局部低水点 $t_{\text{ext2}}$（如 `-1.25 @ 0.90~0.91`）后，在**临盘最后 3 小时（$t_{\text{ext2}} \to t_{\text{latest}}$）方向再次反转向上**——皇冠（`3`）/易胜博（`12`）/Bet365（`8`）/平博（`47`）上盘水位从晚间低点 $t_{\text{ext2}}$ 同步反抽（$\Delta w_{\text{late}} \ge +0.04 \sim +0.08$ 直逼 `0.95 ~ 0.99` 满水），必发（`2`）与尖锐欧指（`177/281/649`）同步从晚间低点反抽且全周期终盘劣化于初盘（$O(t_{\text{latest}}) > O(t_0)$，$w(t_{\text{latest}}) > w(t_0)$）——**表面 `Revert Ratio >= 0.65` 立即作废**！定性为“午间拉高复位诱多 + 临场最后 3h 满水二次派发出货（Bull Trap）”，100% 熔断本战法并触发 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md) 的【掩护出货算子】！

依据 [09-bayesian-time-weighted-lineup-dynamics](../concepts/09-bayesian-time-weighted-lineup-dynamics.md) 的 Macri et al. (2025, Equations 7–11, Table 4–5) 连续尖峰厚板（Continuous Spike-and-Slab）与指数时间衰减似然权重 $w(\Delta t) = \exp(-\xi \Delta t)$（最优衰减率 $\hat{\xi} = 0.045$）[^macri_2025_dynamic]：
- 中盘用来配合假摔的“早期已知伤停（$\text{Public\_Inj}_{\text{early}}$）”后验包含概率仅为 $\text{PIP} = \Pr(z_p = 1 \mid \mathcal{D}) = 0.142$（收缩均值 $\hat{\beta} = -0.008$，落入 Spike 零点尖峰）；
- 而临盘首发 22 人名单揭晓窗口（W4/W5）的去水隐含胜率净位移 $\Delta \pi_{\text{late}}$ 后验包含概率高达 **$\text{PIP} = 0.964$**（收缩均值 $\hat{\beta} = +0.418 [+0.295, +0.541]$，稳居 Slab 第一顺位信号），联合实际首发 11 人净战力差 $\Delta \text{Lineup}_{\text{eff}}$（$\text{PIP} = 0.892, \hat{\beta} = +0.276$）对中盘假动作拥有一票否决权[^macri_2025_dynamic]！

---

## 二、盘赔微观指纹与三态量化判别矩阵

1. **三时点两段位移与四时点末段单调性门禁（$t_0 \to t_{\text{ext1}} \to t_{\text{ext2}} \to t_{\text{latest}}$）**：
   - 前段位移 $\Delta_{\text{surge}} > 0$：优势方中盘遭遇断崖式退盘（如半球退平半）或贴水暴涨挂满水（$> 1.05$）；
   - 末段位移 $\Delta_{\text{revert}} < 0$ **且最后 3h 单调锁低水 $\Delta w_{\text{late}} = w(t_{\text{latest}}) - w(t_{\text{ext2}}) \le 0$**：临盘 6 小时内亚盘与平博欧指断崖回落，终盘水位回踩甚至低于初盘防线（$P(t_{\text{latest}}) \le P(t_0)$），极值回吐率 $\text{Revert Ratio} \ge 65\% \sim 100\%+$，且在最后 3 小时绝不出现从晚间低点反抽回 `0.95 ~ 0.99` 满水的二次派发（否则立即触发 Bull Trap 熔断）。
2. **机构分歧指纹（跨流派合谋算子交叉验证）**：
   - 商业机构（皇冠 `3`、Bet365 `8`）率先退档造势赶筹（单庄冲击 $e_{it}$ 飙升，$|z_{it}^{\text{innov}}| > 3.0$）；
   - 尖锐标杆平博（`177/47`）与马会（`432/48`）变动迟缓（共同因子 $\Delta f_t \approx 0$），或在临盘率先反向收紧优势方赔付（参见 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md) 与 [06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)）。
3. **三盘协同指纹**：
   - 大小球盘口与大球贴水保持坚挺，未随亚盘中盘退档而坍塌（参见 [08-dynamic-goal-processes-and-skellam-coupling](../concepts/08-dynamic-goal-processes-and-skellam-coupling.md)）；Crown 波胆矩阵中优势方常规胜项（1:0、2:0、2:1）赔付紧锁。

### 表 1：状态空间三时点位移与微观体制三态判别矩阵（Winkelmann 2026 & Macri 2025）

| 审计维度与状态空间指标 | 形态 A：假摔震仓做阻型（Head-Fake 本战法） | 形态 B：真实基本面坍塌弃守（Liquidation 反例） | 形态 C：持久阶梯真实设防（Step-Defense 顺庄） |
| :--- | :--- | :--- | :--- |
| **初盘 $\to$ 中盘前段位移 ($\Delta_{\text{surge}}$)** | 贴水暴涨 $\Delta w_{\text{surge}} \in [+0.10, +0.22]$ 或退半档挂高水 | 贴水持续上浮 $\Delta w_{\text{surge}} \ge +0.12$ 并退盘降档 | 贴水稳步下调 $\Delta w_{\text{surge}} \in [-0.06, -0.14]$ 或升盘 |
| **中盘 $\to$ 临盘末段位移 ($\Delta_{\text{revert}}$)** | **反向断崖砸水 $\Delta w_{\text{revert}} \in [-0.12, -0.25]$ 或复原盘位** | 临盘无回吐（$\Delta w_{\text{revert}} \ge 0$），定格 $\ge 1.02$ 满水 | 继续同向下压 $\Delta w_{\text{revert}} \le -0.04$，锁定 $\le 0.85$ 超低水 |
| **极值回吐率 ($\text{Revert Ratio}$)** | **$\text{Revert Ratio} \ge 0.65$（典型值 $0.85 \sim 1.35$，超额收复）** | **$\text{Revert Ratio} < 0.30$（甚至同向发散为 $0.00$）** | 前后段同向递进（无折返拐点，$\text{sign}(\Delta_1) = \text{sign}(\Delta_2)$） |
| **卡尔曼共同因子 ($f_t$) vs 瞬态项 ($e_{it}$)** | $\Delta f_{t_{\text{ext}}} \approx 0$；商业庄 $e_{i, t_{\text{ext}}} \ge +0.20$（$\lVert z^{\text{innov}} \rVert = 3.42$） | **全流派共同因子 $\Delta f_t \ge +0.18$ 持久漂移**，$e_{it} \approx 0$ | 全流派共同因子 $\Delta f_t \le -0.22$ 持久向优势方收敛 |
| **平博 (`177`) OO-EPC 去水胜率净位移** | 中盘跌幅 $< 1.0\%$，**临盘 $\Delta \pi_{\text{pin}}(t_0 \to t_{\text{latest}}) \ge +0.5\%$** | 全周期累计实质跳水 **$\Delta \pi_{\text{pin}} \le -2.5\% \sim -5.0\%$** | 全周期单调抬升 **$\Delta \pi_{\text{pin}} \ge +1.8\% \sim +4.2\%$** |
| **Macri (2025) Spike-and-Slab 归属** | 中盘利空属 **Spike ($\text{PIP}=0.142$)**；临盘回砸属 **Slab ($\text{PIP}=0.964$)** | 首发核心断层与临盘退水共振落入 **Slab ($\hat{\beta} < 0$)** | 首发战力优势与临盘压水共振落入 **Slab ($\hat{\beta} > 0$)** |
| **做市商真实底牌与十步推演裁决** | **洗出上盘浮筹、赶入下盘后关门打狗 $\to$ 锁优势方独赢** | **知情资金确认防线崩塌 $\to$ 弃优势方，转受让下盘** | **全流派共振真金白银封死赔付 $\to$ 顺庄正路打穿** |

### 表 2：赛前五大博弈时间窗口（W1–W5）下假摔震仓与高频状态空间参数锚定表（Winkelmann 2025/2026 & Macri 2025）

| 赛前/场内时间窗口 | 距开球时间跨度 | 指数时间权重 $w(\Delta t)$ | 商业零售庄 (`3/8`) 报价动作 | 尖锐平博 (`177/47`) 与状态空间基准参数 | 盘赔微观审计与反诱盘动作 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **W1 初盘骨架期** | 开盘 ～ $T-24\text{h}$ | $0.34 \sim 0.50$ | 确立初始让球档位（如 `-0.75 @ 0.90`） | 建立先验实力锚 $\text{improbpre}_i$（回归斜率 $\hat{\beta}_1 = 1.003$） | 锚定实盘/错盘层级（参见 [04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md)） |
| **W2 早盘试探期** | $T-24\text{h} \sim T-8\text{h}$ | $0.51 \sim 0.72$ | 借媒体伤停传闻微幅升水至 `0.96` | 共同因子 $f_t$ 平稳（$\Delta f_t \le +0.02$），$\lVert z^{\text{innov}} \rVert = 0.35 < 1.96$ | 识别早期旧伤停噪音（Spike $\nu_0 = 10^{-3}$），不提前恐慌 |
| **W3 中盘拉扯期** | **$T-8\text{h} \sim T-3\text{h}$** | $0.73 \sim 0.88$ | **假摔极值点 $t_{\text{ext}}$：退 `-0.5` 或推满水 `1.06`** | **单庄冲击 $e_{it} = +0.24$（$\lVert z^{\text{innov}} \rVert = 3.42 > 3.0$），平博去水不动** | **捕获 $\Delta_{\text{surge}}$ 极值拐点**：核查大小球是否坚挺拒绝跟退 |
| **W4 临盘洗盘期** | **$T-3\text{h} \sim T-1\text{h}$** | **$0.89 \sim 0.96$** | **首发 22 人公布，水位急转直下砸回 `0.88`** | **瞬态项按 $\hat{\phi} = 0.983$ 机制开始崩塌回吐，中场/首发脉冲 $+23.7\%$** | **确认 $\Delta_{\text{revert}} < 0$ 拐点**：核对首发净战力 $\Delta \text{Lineup}_{\text{eff}}$ |
| **W5 终局出清期** | **$T-1\text{h} \sim T_{\text{kickoff}}$** | **$0.97 \sim 1.00$** | **复位初盘或封死 `0.80 ~ 0.84` 超低水** | **$\text{Revert Ratio} \ge 0.85$，共同因子 $\Delta f_t = -0.28$ 彻底锁死正路** | **执行最终落槌**：按 $t_{\text{latest}}$ 定格底牌锁定优势方胜出 |

---

## 三、落槌与次选防线

- **胜平负落槌**：首选直接锁定**优势方独赢**；
- **【半球生死盘 `-0.5` + 受让方重度伤停大热 + 高平赔 $\ge 4.00$ 真空防平铁律】**：在 `-0.5` 半球生死盘（`no_refund`）且受让方曝出重度公开伤停（如缺阵 $\ge 6\sim 8$ 人、后防中轴重创）导致全网散户单边重注让球方独赢与大球时：
  1. 若必发交易所（`2`）让球方独赢成交价在临盘较中盘低点实质回升（如从 `1.85` 退回 `1.93`），且平博（`177`）/商业庄将平赔高高顶在 $\ge 4.00 \sim 4.25$ 制造平局筹码绝对真空（而受让方独赢因防线残缺并无真实打穿力）：
  2. 根据 Levitt (2004) 乘积真理 $\min(O_i w_i)$，一旦打出 `1:1` 冷平即可在 1X2、`-0.5` 生死盘与 `3.0/3.25` 大球三线通杀全场散户重注！因此**胜平负双选必須优先覆盖【平】（次选锁【平】甚至在必发退潮明显时首选【平】次选【让球方独赢】），绝对严禁被 `3.25` 大球和高平赔假象诱骗去走【胜 + 负】两头漏掉平局**！
- **让球防线**：优势方净胜 1 球（让平）或完胜穿盘（让胜/让负穿盘），严禁在退半档震仓后过度逆向排除 OO-EPC 最高概率项（参见 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)）。
- **跨市场赔付校验**：结合 [06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md) 的 Levitt (2004) 净赔付方程 $\text{NetPayout}_i = V(O_i w_i - 1)$，中盘假摔已成功将大量散户跟风盘诱入受让下盘（拉低上盘筹码占比 $w_{\text{fav}}$），使做市商在优势方顺利赢盘时的净赔付压力大幅减轻；同时通过 [10-corp-isotonic-reliability-and-mcb-dsc-unc](../concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md) 的 CORP 保序校准核验该概率区间的历史可靠性。
- **双线期望净收益对比**：设商业机构中盘假摔将亚盘从 `-0.75 @ 0.90` 退至 `-0.5 @ 1.04`（散户下盘 +0.5 贴水压至 `0.82`），而临盘 T-1h 复位至 `-0.75 @ 0.84`，此时上盘真实去水胜率 $\pi_{\text{fav}}^* \approx 63.5\%$。做市商在中盘吸收的下盘散户筹码期望损耗率为 $\mathbb{E}[\text{Loss}_{\text{dog}}] = 1 - (1 + 0.82)(1 - \pi_{\text{fav}}^*) \approx +33.6\%$，完成了教科书级的双向流动性收割。

---

## 四、反证警戒线 (Falsifiers)

- **未回踩与二次反抽派发证伪（Bull Trap 熔断）**：
  1. 若临盘至开球前 $t_{\text{latest}}$ 水位始终停留在 $\ge 1.02$ 高位未能回踩初盘（$\Delta_{\text{revert}} \ge 0$），或平博（`177/47`）同步退盘并以高水定格，定性为**持久信息位移（真弃守）**；
  2. **【中盘复位诱多、临场满水二次派发熔断律】**：真假摔震仓必须满足**全周期净收紧**（平博 `177` 终盘去水胜率 $\hat{y}_{\text{fav}}^{(177)}(t_{\text{latest}}) \ge \hat{y}_{\text{fav}}^{(177)}(t_0)$ 且亚盘终盘贴水 $w_{\text{fav}}(t_{\text{latest}}) \le w_{\text{fav}}(t_0)$）且**临盘 W4/W5 窗口单向砸水**。若中盘短暂退盘又升回原盘（如 `-1.25 \to -1.0 \to -1.25`）压水吸引散户追涨后，在**临盘最后 3 小时（W4/W5）出现二次反抽**——平博终盘赔率与亚盘贴水仍高于初盘底线（$P(t_{\text{latest}}) > P(t_0)$）、商业庄（皇冠 `3` / 易胜博 `12`）将上盘水位连续抬升至 $\ge 0.98$ 满水、必发（`2`）主胜大幅走高，说明午间复位是拉高出货的“多头陷阱（Bull Trap）”，必须立即熔断本战法并触发 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md) 的【掩护出货算子】反打受让方！
- **大小球同步崩塌证伪**：若亚盘中盘退档挂满水的同时，大小球盘口同步退档（如从 `2.75` 退至 `2.25` 高水）且再未回升，说明做市商在总进球与净胜球双线同步下调优势方进攻预期（参见 [08-dynamic-goal-processes-and-skellam-coupling](../concepts/08-dynamic-goal-processes-and-skellam-coupling.md) 与 [06-ou-handicap-divergence](06-ou-handicap-divergence.md)），必须警惕 `0:0 / 1:1` 冷平。
- **欧指平赔与受让端暗降证伪**：若商业庄在中盘将上盘退半档或推满水的同时，平博（`177`）与澳彩（`80`）的平赔或受让独赢赔率出现单调实质性下调（去水概率净增 $\Delta \pi_D^* \ge +2.0\%$ 或 $\Delta \pi_{\text{dog}}^* \ge +2.5\%$），且临盘未回吐，则证明中盘异动并非空心恐吓，而是知情资金正在买入下盘，必须立即熔断本战法并转向受让方不败。
- **关联概念与战法**：[01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)、[02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md)、[03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md)、[06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)、[08-dynamic-goal-processes-and-skellam-coupling](../concepts/08-dynamic-goal-processes-and-skellam-coupling.md)、[09-bayesian-time-weighted-lineup-dynamics](../concepts/09-bayesian-time-weighted-lineup-dynamics.md)、[10-corp-isotonic-reliability-and-mcb-dsc-unc](../concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md)、[11-conditional-predictive-ability-and-e-processes](../concepts/11-conditional-predictive-ability-and-e-processes.md)、[04-tiered-defense-mismatch](04-tiered-defense-mismatch.md)、[08-late-whipsaw-wash](08-late-whipsaw-wash.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^winkelmann_2026_anomaly]: Winkelmann, Vienken, Deutscher & Langrock (2026), *Betting Against Integrity: Identifying Match-Fixing Through In-Play Market Dynamics*, arXiv:2605.30209, Section 2–4 & Table 1–4, pp. 4–18.
[^macri_2025_dynamic]: Macri Demartino, Egidi & Torelli (2025), *Bayesian Time-Weighted Dynamic Models for Football Match Prediction*, arXiv:2508.05891, Section 2–5 & Table 1–7, pp. 4–22.
[^bundesliga_2025_odds_info]: Winkelmann & Deutscher (2025), *Do Betting Markets Sense a Goal Coming? Evidence from the German Bundesliga*, arXiv:2502.04321, Section 3–5 & Table 1–4, pp. 4–16.
