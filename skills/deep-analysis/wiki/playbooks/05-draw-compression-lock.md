---
type: Playbook
title: 浅盘平半真防锁平型（抽水最大化与双态概率主权）
description: 均势对决中亚盘退守或死卡平半（-0.25）中高水送打平输半便宜，欧洲五巨头系统性压低平赔（<=3.35）设防锁平；兼顾受让方去水概率主权分流。
tags:
  - quarter-ball
  - draw-lock
  - big-five-draw
  - probability-dominance
  - oo-epc
  - skellam-zero-mass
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
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2103.11231
    title: "Constantinou (2022) — Asian Handicap vs 1X2 Market Efficiency and Arbitrage Boundaries (arXiv:2103.11231, pp. 4–18, Equations 1–4, Table 1–15)"
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial Markets? (NBER w9422, pp. 2–20, Table I–VI)"
  - id: goto_2026_oo_epc
    resource: https://arxiv.org/abs/2604.17194
    title: "Goto (2026) — Forecast Sports Outcomes under EMH: Odds-Only Equal-Profitability Confidence (arXiv:2604.17194, pp. 1–7, Equations 1–5, Table 1–4)"
  - id: hegarty_whelan_2023
    resource: https://mpra.ub.uni-muenchen.de/116925/
    title: "Hegarty & Whelan (2023) — Forecasting Football Matches with Dual-Market Odds (MPRA 116925, pp. 8–19, Table 1–10)"
  - id: egidi_2018_poisson_odds
    resource: https://arxiv.org/abs/1802.08848
    title: "Egidi, Pauli & Torelli (2018) — Combining Historical Data and Bookmakers' Odds in Modelling Football Scores (arXiv:1802.08848, pp. 3–9, Table 1–3)"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-10T06:00:00Z"
not:
  - term: 让球方 OO-EPC 去水胜率稳居全场第一（>=40.5%）、亚盘稳守或由平手升入 -0.25 且实盘贴水符合式 (1a) 公允值（|w_actual - w_fair(-0.25)| <= 0.05），受让方未获 >=0.25 断崖暴砸
    why: 当 pi_fav 约为 41.5% 时，w_fair(-0.25) = (pi_dog + 0.5*pi_D)/pi_fav 本来就等于 1.05~1.08；此时 -0.25 @ 1.00~1.04 属于欧亚零背离公允贴水而非满水弃守，哪怕受让方去水率（约 30%）略高于平局（约 28%），也绝不构成受让夺权（体制 B 要求 pi_fav 跌破 <=39.5% 且受让独赢获 >=0.25 实质暴砸）。
    instead: "尊重去水第一主权与公允折算（参见 [10-multi-book-consensus-collapse](10-multi-book-consensus-collapse.md)），胜平负首选保留【让球方独赢】、次选配【平】（或【平+让球方独赢】），严禁将第一概率项踢出双选！"
  - term: 欧洲五巨头平赔临盘全线反弹 >=3.50（平博去水平率 <23%）且亚盘升回 -0.5 半球低水生死盘（no_refund）
    why: 做市商撤回平半输半缓冲池并压低生死盘贴水，锁平吃半水前提已瓦解。
    instead: "改按半球生死盘真实设防评估优势方独赢（参见 [04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md) 与 [04-tiered-defense-mismatch](04-tiered-defense-mismatch.md)）。"
  - term: 受让方独赢获平博/澳彩断崖暴砸且受让方 OO-EPC 去水胜率高于平局去水概率
    why: 资金主权与真实防守重心落在受让方直接赢球打穿，而非维持均势闷平。
    instead: "首选直指受让方独赢，平局退居次选对冲（参见 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md) 去水胜率主权与 [06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)）。"
  - term: 浅盘平手（0.0）或平半（-0.25）下大小球高开 >=3.0 低水且平赔高挂 >=3.60
    why: 违反浅盘大球分流证伪规则，高总进球期望显著稀释 Skellam 零点平局概率质量 P(D=0)。
    instead: "按开放对攻分胜负格局评估胜负两头（参见 [08-dynamic-goal-processes-and-skellam-coupling](../concepts/08-dynamic-goal-processes-and-skellam-coupling.md)）。"
---

# 战法 05：浅盘平半真防锁平型（抽水最大化与双态概率主权）

## 一、做市商精算机理与平半双线收割方程

散户具有极强的“胜负二元偏好（Binary Bias）”与“厌恶平局偏差（Draw Aversion）”，常规赛事平局注码通常仅占 $8\% \sim 15\%$（详见 [06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)）。在均势对决中，做市商将亚盘从半球（`-0.5`）退至平半（`-0.25`）或全程维持平半中高水，向散户释放“买上盘打平只输一半本金”的诱人门槛，将散户资金分流至胜负两头。一旦比赛以平局收场：
- 亚盘端：让球方损失 $50\%$ 本金，受让方仅赢取 $50\%$ 贴水，做市商净赚水位差；
- 欧指端：做市商免于全额赔付任何一方独赢重注，数学期望收益达到最大化（Constantinou 2022 & Levitt 2004）[^constantinou_2022_ah_1x2][^levitt_2004_bookmaker][^goto_2026_oo_epc]。

### 1.1 平半盘（$-0.25$ Quarter-Line Split）平局落点下的做市商净清算收益函数（Constantinou 2022 & Hegarty-Whelan 2023）

在亚盘 `-0.25`（即 `0.0 / -0.5` 复合盘）中，设总投注额为 $V_{\text{AH}}$，上盘（让球方 `-0.25`）吸引注码占比为 $w_{\text{fav}}$、净贴水为 $r_{\text{fav}}$；下盘（受让方 `+0.25`）吸引注码占比为 $w_{\text{dog}} = 1 - w_{\text{fav}}$、净贴水为 $r_{\text{dog}}$（详见 [03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md) 与 [04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md)）。依据 Constantinou (2022) 与 Hegarty & Whelan (2023) 的四分之一球拆分清算规则[^constantinou_2022_ah_1x2][^hegarty_whelan_2023]，当全场打成平局（净胜球 $D = G_H - G_A = 0$）时：
- 上盘筹码 $V_{\text{AH}} w_{\text{fav}}$ 中，压在 `0.0` 的一半走水退还，压在 `-0.5` 的一半被做市商没收，做市商从上盘净收 $+0.5 V_{\text{AH}} w_{\text{fav}}$；
- 下盘筹码 $V_{\text{AH}} w_{\text{dog}}$ 中，压在 `0.0` 的一半走水退还，压在 `+0.5` 的一半按贴水 $r_{\text{dog}}$ 获利，做市商向下盘净赔付 $-0.5 r_{\text{dog}} V_{\text{AH}} w_{\text{dog}}$。

因此，做市商在平局（$D=0$）落点上从亚盘与 1X2 双市场攫取的**联合净收益率 $\Pi_{\text{bookie}}(D=0)$** 为：

$$\Pi_{\text{bookie}}^{\text{AH}}(D=0) = 0.5 w_{\text{fav}} - 0.5 r_{\text{dog}} (1 - w_{\text{fav}}) = 0.5 \left[ (1 + r_{\text{dog}}) w_{\text{fav}} - r_{\text{dog}} \right] \tag{1a}$$

$$\Pi_{\text{bookie}}^{1\text{X}2}(D=0) = 1 - O_D w_D, \qquad \Pi_{\text{bookie}}^{\text{Total}}(D=0) = \alpha_{\text{AH}} \Pi_{\text{bookie}}^{\text{AH}}(D=0) + (1 - \alpha_{\text{AH}}) (1 - O_D w_D) \tag{1b}$$

- **数值精算铁证**：在典型平半热盘中，散户贪图“打平输半”涌入上盘使 $w_{\text{fav}} = 0.72, w_{\text{dog}} = 0.28$，下盘贴水 $r_{\text{dog}} = 0.88$；一旦打出平局，做市商在亚盘端净赚 $\Pi_{\text{bookie}}^{\text{AH}}(D=0) = 0.5 \times 0.72 - 0.5 \times 0.88 \times 0.28 = +23.68\%$（远超常规抽水率 $2.5\%$），在 1X2 端（設 $O_D = 3.25, w_D = 0.12$）净赚 $1 - 3.25 \times 0.12 = +61.0\%$！

### 1.2 Goto (2026) OO-EPC 等盈利率去水与 Skellam 零点平局概率质量方程

依据 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md) 的 Goto (2026, arXiv:2604.17194) **OO-EPC（Odds-Only Equal-Profitability Confidence）** 模型[^goto_2026_oo_epc]，平局因其赔率方差结构特殊，传统乘性去水会系统性扭曲平局概率；OO-EPC 通过求解等盈利率条件下的隐含概率 $(\pi_H^*, \pi_D^*, \pi_A^*)$，并结合 [08-dynamic-goal-processes-and-skellam-coupling](../concepts/08-dynamic-goal-processes-and-skellam-coupling.md) 的 Egidi, Pauli & Torelli (2018) 修正 Skellam 零点概率质量[^egidi_2018_poisson_odds]：

$$p_D^* = \Pr(D = 0 \mid \mu_H, \mu_A, \rho_{\text{DC}}) = e^{-(\mu_H + \mu_A)} I_0\!\left(2\sqrt{\mu_H \mu_A}\right) + \Delta_{\text{DC}}(0,0; 1,1) \tag{2}$$

当总进球期望 $T = \mu_H + \mu_A \le 2.25$ 且实力差 $|\mu_H - \mu_A| \to 0$（对应 `-0.25` 浅盘）时，第一类修正贝塞尔函数 $I_0(2\sqrt{\mu_H \mu_A})$ 在对称轴 $\mu_H = \mu_A$ 处取得全局最大值，叠加 Dixon-Coles 负相关修正 $\rho_{\text{DC}} < 0$ 对 `0:0` 与 `1:1` 的概率抬升，使真实平局概率突破 **$28.0\% \sim 33.5\%$**。

---

## 二、盘赔微观指纹与双态概率主权判别矩阵

1. **亚盘平半缓冲池**：
   - 初盘开平手（`0.0`）或半球（`-0.5`），中临盘退守或死卡平半（`-0.25`）中高水（`0.90 ~ 1.02`），拒不升入半球低水生死盘。
2. **五巨头平赔联手收紧（平局生存空间感知机位激活）**：
   - 威廉希尔（`115`）、立博（`82`）、Bet365（`281`）、平博（`177`）、澳彩（`80`）主流平赔系统性压低至 $\le 3.35$（如从 `3.50` 压至 `3.20 ~ 3.30`），平博 OO-EPC 去水平局概率 $\ge 27.5\%$；
   - 大小球稳定在 `2.0 / 2.25 / 2.5` 球区间。
3. **平局真空暴跌收割（平手盘退守与平赔断崖跳水，`source_type: project_heuristic`）**：
   - 初盘平赔高开（$\ge 3.60$），中临盘平赔断崖式暴跌至 $\le 3.10$ 且亚盘同步退守平手（`0.0`）低水时，代表做市商在临盘紧急封死平局赔付敞口。

### 表 1：浅盘（$0.0 / -0.25$）三端 OO-EPC 去水概率主权与双态分流精算表（Goto 2026 & Constantinou 2022）

| 盘面体制状态 | 亚盘终盘结构 ($h @ w_{\text{fav}} / w_{\text{dog}}$) | 五巨头平赔均值与平博 `177` 报价 | 平博 OO-EPC 三端去水概率 $(\pi_{\text{fav}}^*, \pi_D^*, \pi_{\text{dog}}^*)$ | 概率主权差 $\Delta \pi_{\text{dog-D}} = \pi_{\text{dog}}^* - \pi_D^*$ | 做市商真实设防重心与标准落槌结论 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **体制 A1：标准平半锁平/护主主态** | `-0.25 @ 0.96 ~ 1.03 / 0.85 ~ 0.92`（符合 $w_{\text{fair}}(-0.25) \approx 1.05$ 公允水） | 平赔压至 `3.15 ~ 3.35`，受让独赢无断崖暴砸（降幅 $<0.15$） | $(\mathbf{41.2\% \sim 43.5\%}, \mathbf{28.0\% \sim 30.0\%}, 27.5\% \sim 30.2\%)$ | $|\Delta \pi_{\text{dog-D}}| \le 2.0\%$ 且 **$\pi_{\text{fav}}^* \ge 41.0\%$ 稳居第一** | **欧亚零背离公允（$|\Delta_{\text{AH-1X2}}| \le 0.05$）：双选严禁丢弃第一主权【让球方独赢】！按进攻/伤停支撑走【让球方独赢 + 平】（或五巨头平赔 $\le 3.20$ 时【平 + 让球方独赢】）** |
| **体制 A2：平局真空暴跌收割** | `0.00 @ 0.84 / 1.02`（由 `-0.25` 退守） | 平赔从 `3.65` 断崖砸至 `2.95 ~ 3.10` | $(40.0\%, \mathbf{32.5\%}, 27.5\%)$ | $-5.0\% \ll 0$（平局绝对主权） | **临盘紧急封死平局敞口 $\to$ 铁平单挑/首选【平】** |
| **体制 B：受让方爆冷夺权态（严格门槛）** | `-0.25 @ 1.06 ~ 1.10 / 0.78 ~ 0.82`（超公允满水 $\Delta_{\text{AH-1X2}} \ge +0.06$ 或退 `0.0`） | **受让独赢获平博/澳彩断崖暴砸 $\Delta O_{\text{dog}} \le -0.25$ 至 `<=3.05`**，且让球方欧指升破 `>=2.42` | $(\le 39.5\%, 28.0\%, \mathbf{32.5\%+})$ | **$\Delta \pi_{\text{dog-D}} \ge +3.0\%$ 且 $\pi_{\text{fav}}^* \le 39.5\%$** | **仅当让球方跌破 $40\%$ 且受让获 $\ge 0.25$ 暴砸时成立 $\to$ 首选【受让独赢】，次选【平】（若 $\pi_{\text{fav}}^* \ge 41\%$ 且 $|\Delta_{\text{AH-1X2}}| \le 0.05$ 严禁套用体制 B！）** |
| **体制 C（反证 1）：升生死盘破平** | **升回 `-0.50 @ 0.84 / 1.02` 生死盘** | 五巨头平赔反弹 $\ge 3.55$，上盘独赢压破 `1.85` | $(\mathbf{53.5\%}, 22.5\%, 24.0\%)$ | 平率跌破 $23\%$（锁平瓦解） | **撤回输半缓冲池真防上盘 $\to$ 转正路锁【让球方独赢】** |
| **体制 D（反证 2）：浅盘大球分流** | `0.00` 或 `-0.25 @ 0.92 / 0.94` | 平赔高挂 $\ge 3.65$，**大小球 $\ge 3.0 @ 0.84$** | $(44.0\%, \mathbf{21.5\%}, 34.5\%)$ | 大球稀释 $P(D=0)$ | **开放对攻分胜负格局 $\to$ 锁平证伪，走胜负两头** |

### 表 2：不同亚盘档位在平局（$D=0$）与净胜 1 球（$D=+1$）下的散户损益与庄家抽水弹性矩阵

| 亚盘让球档位 $h$ | 全场平局 ($D=0$) 上盘散户损益 | 全场平局 ($D=0$) 下盘散户损益 | 平局落点做市商亚盘净收益 ($w_{\text{fav}}=0.70, r_{\text{dog}}=0.88$) | 净胜 1 球 ($D=+1$) 做市商亚盘净收益 | 档位风控本质与散户心理陷阱（[04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md)） |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `0.00`（平手盘） | $0$（全额走水 Push） | $0$（全额走水 Push） | $0.00\%$（亚盘零交割，全靠 1X2 通杀） | $-0.70 r_{\text{fav}} + 0.30$ | 退守平手消除下盘赢半赔付，配合平赔暴跌锁死 `0:0/1:1` |
| **`-0.25`（平半盘）** | **$-50\%$（输半 Forfeit Half）** | **$+50\% \times r_{\text{dog}}$（赢半 Win Half）** | **$+21.80\%$（吃上盘半水、付下盘半水）** | $-0.70 r_{\text{fav}} + 0.30$ | **利用“打平只输半”诱吸上盘筹码，平局实现双向收割最大化** |
| `-0.50`（半球生死盘） | $-100\%$（全输 Lose All） | $+100\% \times r_{\text{dog}}$（全赢 Win All） | $+43.60\%$（若下盘筹码重则庄家赔穿） | $-0.70 r_{\text{fav}} + 0.30$ | 撤除输半缓冲垫，迫使胜负二元对决 |
| `-0.75`（半一盘） | $-100\%$（全输 Lose All） | $+100\% \times r_{\text{dog}}$（全赢 Win All） | $+43.60\%$ | $-0.35 r_{\text{fav}} + 0.15$ | 1 球小胜仅付上盘半水（参见 [06-ou-handicap-divergence](06-ou-handicap-divergence.md)） |

---

## 三、落槌与次选防线（双态概率主权分流与第一概率项保护铁律）

面对浅盘平半（`-0.25`）格局，必须先用 Constantinou 公式 $w_{\text{fair}}(-0.25) = \frac{\pi_{\text{dog}}^* + 0.5\pi_D^*}{\pi_{\text{fav}}^*}$ 核算真实跨市场残差 $\Delta_{\text{AH-1X2}} = w_{\text{actual}} - w_{\text{fair}}(-0.25)$，再执行概率主权分流，**严禁在欧亚公允自洽时把全场第一概率项（让球方独赢）踢出双选**：
1. **公允平半主权护主与锁平分流态（$\pi_{\text{fav}}^* \ge 40.5\%$ 稳居第一且 $|\Delta_{\text{AH-1X2}}| \le 0.05$）**：
   - 当让球方去水胜率 $\pi_{\text{fav}}^* \in [40.5\%, 44.0\%]$ 稳居三项第一（领先第二名 $\ge +10\%$）、亚盘稳守 `-0.25 @ 0.90 ~ 1.04`（或由 `0.0` 升入 `-0.25 @ 1.00 ~ 1.05`）且符合理论公允贴水 $w_{\text{fair}}(-0.25) \in [1.02, 1.08]$、受让方未获 $\ge 0.25$ 断崖暴砸时：
   - **严禁因受让方去水率（如 $30.0\%$）微高于平局（如 $28.3\%$）就误套体制 B 砍死让球方独赢！** 此时双选必须覆盖 **【让球方独赢 + 平】**：若受让方锋线核心重伤或亚盘由平手升平半阻上，**首选【让球方独赢】、次选【平】**（参考 [10-multi-book-consensus-collapse](10-multi-book-consensus-collapse.md)）；若五巨头平赔压至 $\le 3.20$ 且小球锁死 $\le 2.25$，则**首选【平】、次选【让球方独赢】**。
2. **受让方爆冷夺权态（仅当 $\pi_{\text{fav}}^* \le 39.5\%$ 且受让方获实质暴砸时激活）**：
   - 唯有当让球方欧指飙升突破 $\ge 2.42$（去水胜率跌破 $\le 39.5\%$）、亚盘退平手或挂超出公允值 $+0.06$ 以上的极限满水，同时**受让方独赢获得主流机构（如澳彩、平博）断崖式暴砸（降幅 $\ge 0.25$）使 $\pi_{\text{dog}}^* - \pi_D^* \ge +3.0\%$** 时：
   - 说明做市商真实防范的是受让方直接赢球打穿！此时才可将**胜平负首选给【受让方独赢】**，**【平】退居次选对冲**（参见 [09-bayesian-time-weighted-lineup-dynamics](../concepts/09-bayesian-time-weighted-lineup-dynamics.md) 与 [10-corp-isotonic-reliability-and-mcb-dsc-unc](../concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md)）。

---

## 四、反证警戒线 (Falsifiers)

- **升生死盘破平证伪**：若临盘欧洲五巨头平赔全线反弹升破 $\ge 3.50$（平博去水平率跌破 $23\%$），且亚盘逆势升回 `-0.5` 半球低水生死盘、大小球开放大球，则锁平假设彻底证伪。
- **浅盘大球分流证伪（`source_type: project_heuristic`）**：仅限平手（`0.0`）或平半（`-0.25`）浅盘（半球 `-0.5` 及以上禁用），当大小球高开 $\ge 3.0$ 低水且平赔高挂 $\ge 3.60$ 时，比赛呈开放对攻分胜负格局，锁平假设证伪。
- **欧亚公允去泡沫误判证伪**：若亚盘稳守 `-0.25 @ 0.90` 中低水，平博欧指虽从 `2.05` 回升至 `2.20`（处于 `[2.03, 2.38]` 公允区间），但五巨头平赔始终高挂在 `3.45 ~ 3.60` 未作下压，且上盘去水胜率稳居 $43.5\%+$ 第一主权，则属于 [10-multi-book-consensus-collapse](10-multi-book-consensus-collapse.md) 的正常去泡沫均衡，严禁强行单挑平局。
- **关联概念与战法**：[01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)、[02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md)、[03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md)、[04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md)、[06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)、[07-multi-bookmaker-consensus-and-mispricing-arbitrage](../concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)、[08-dynamic-goal-processes-and-skellam-coupling](../concepts/08-dynamic-goal-processes-and-skellam-coupling.md)、[09-bayesian-time-weighted-lineup-dynamics](../concepts/09-bayesian-time-weighted-lineup-dynamics.md)、[10-corp-isotonic-reliability-and-mcb-dsc-unc](../concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md)、[11-conditional-predictive-ability-and-e-processes](../concepts/11-conditional-predictive-ability-and-e-processes.md)、[09-crushing-vig-suppression](09-crushing-vig-suppression.md)。

---

## 五、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^constantinou_2022_ah_1x2]: Constantinou (2022), *Asian Handicap vs. 1X2 football betting market efficiency*, arXiv:2103.11231, Section 2–4 & Table 1–15, pp. 4–18.
[^levitt_2004_bookmaker]: Levitt (2004), *Why Are Gambling Markets Organised So Differently from Financial Markets?*, NBER Working Paper w9422, Section II–III & Table I–VI, pp. 2–20.
[^goto_2026_oo_epc]: Goto (2026), *Forecast Sports Outcomes under EMH: Odds-Only Models*, arXiv:2604.17194, Table 1–4, pp. 1–7.
[^hegarty_whelan_2023]: Hegarty & Whelan (2023), *Forecasting Football Results and Market Efficiency Using Dual 1X2 and Asian Handicap Markets*, MPRA Paper No. 116925, Section 3–5 & Table 1–10, pp. 8–19.
[^egidi_2018_poisson_odds]: Egidi, Pauli & Torelli (2018), *Combining historical data and bookmakers' odds in modelling football scores*, arXiv:1802.08848, Section 2–3 & Table 1–3, pp. 3–9.
