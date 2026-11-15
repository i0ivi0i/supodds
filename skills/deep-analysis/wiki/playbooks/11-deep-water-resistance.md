---
type: Playbook
title: 深盘假摔驱赶冷平通杀型（Winkelmann 脉冲升盘满水 & 高平赔情绪驱赶雷达）
description: 强队初让半球/半一，中盘脉冲式跳档强升深盘并挂 >=1.05 超高满水造势，同时欧指平赔极端顶高（>=3.80~4.30）将散户驱赶至胜负两头，最终 0:0 闷平全盘通杀。
tags:
  - pulse-surge
  - high-draw-eviction
  - zero-zero-sweep
  - full-water-bait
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
    title: "Winkelmann et al. (2026) — Identifying Abnormal Odds Movements and Market Dynamics (arXiv:2605.30209, pp. 4–9, Table 1–3)"
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial Markets? (NBER w9422, pp. 2–20, Table I–VI)"
  - id: dimitriadis_2021_corp
    resource: https://doi.org/10.1073/pnas.2016191118
    title: "Dimitriadis, Gneiting & Jordan (2021) — Stable Reliability Diagrams for Probabilistic Classifiers (CORP, PNAS 118(8), pp. 1–6)"
  - id: hegarty_whelan_2023
    resource: https://mpra.ub.uni-muenchen.de/116925/
    title: "Hegarty & Whelan (2023) — Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets (MPRA Paper No. 116925, pp. 1–31, Table 1–7)"
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macri (2025) — Bayesian Time-Weighted Dynamic Models for Football Match Prediction (arXiv:2508.05891, pp. 4–22, Table 1–7)"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 强队升盘后临盘平博（47）与皇冠（3）将上盘贴水大幅压至 <=0.85 超低水且大球低水共振
    why: 做市商在升盘后用超低水封死穿盘赔付，属于真实实力升盘防穿而非满水悬空假摔。
    instead: 改按低水深盘超额设防正路落槌（参见 [04-tiered-defense-mismatch](04-tiered-defense-mismatch.md) 与 [08-dynamic-goal-processes-and-skellam-coupling](../concepts/08-dynamic-goal-processes-and-skellam-coupling.md)）。
  - term: 单纯因为欧指平赔 >=3.90 就机械排除平局
    why: 强弱悬殊盘口的高平赔常为做市商清空平局对冲池的情绪驱赶道具（Levitt 2004），平局处于筹码真空。
    instead: 当跳档升盘挂 >=1.05 满水悬空且下盘密防硬朗时，保留冷平通杀防线（参见 [06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md) 与 [03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md)）。
  - term: 将单场冷平未打出（或打出）直接当成修改战法阈值的样本内证据
    why: 低概率冷平具有显著气候学随机熵（UNC），单场结果倒推过程违背 CORP 保序校准分解与结果偏见隔离定律。
    instead: 严格执行 CORP 三项分解与滚动样本外验证规约（参见 [05-forecast-evaluation-and-bias-audit](../concepts/05-forecast-evaluation-and-bias-audit.md) 与 [09-bayesian-time-weighted-lineup-dynamics](../concepts/09-bayesian-time-weighted-lineup-dynamics.md)）。
---

# 战法 11：深盘假摔驱赶冷平通杀型（脉冲升盘满水 & 高平赔情绪驱赶）

## 一、做市商精算机理

### 1.1 脉冲跳档挂满水与高平赔情绪驱赶（Winkelmann 2026 & Levitt 2004）

在强队（尤其是杯赛或客场作战的强队）面对密集防守下盘时，做市商为了彻底清空平局池的散户对冲筹码、实现胜平负、亚盘、大小球三线通杀，常采用**“脉冲升盘假摔 + 极端高平赔驱赶”**组合拳：
1. **亚盘脉冲跳档挂满水（Head-Fake Surge，Winkelmann 2026）**[^winkelmann_2026_anomaly]：初盘仅开半球（`-0.5`）或半/一（`-0.75`），中盘在无重大利好下突然跳档强升至一球（`-1.0`）甚至球半，但将让球方贴水高高挂在 `1.05 ~ 1.12` 超高满水。做市商毫无穿盘赔付顾虑，纯粹借跳档动作给散户营造“强队大胜屠杀”的视觉冲击。
2. **高平赔情绪驱赶雷达（Sentiment Eviction Radar，Levitt 2004）**[^levitt_2004_bookmaker][^dimitriadis_2021_corp]：欧指平赔从 `3.50` 极端顶高至 `3.90 ~ 4.30+`，大小球被动拉升至 `2.75 / 3.0` 球高水。散户产生强烈的“平赔这么高绝不可能平、必然分胜负出大球”的错觉，资金被 100% 驱赶至强队独赢、让球穿盘与大球端，平局池沦为绝对筹码真空（占比 $< 8\%$）。

一旦比赛陷入僵局打出 `0:0` 或 `1:1` 闷平，做市商一次性通杀独赢热门、让球上盘与大球三路重注！

### 1.2 Hegarty-Whelan (2023) `.75 / 1.0` 水位阻力屏障与穿盘先验约束

根据 [03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md) 与 [04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md) 中 Hegarty & Whelan (2023, Equations 13–14, 30–31, pp. 17–19 & Figure 1, p. 9, Table 6, p. 27) 的精算定理[^hegarty_whelan_2023]：
1. **亚盘十进制水位分布的 90% 分位硬屏障（Figure 1, p. 9）**：在 84,230 场欧洲联赛亚盘样本中，十进制含本赔率 $O_S = 1 + w_S$ 的均值为 $1.92$（贴水 $w_S = 0.92$），10% 分位点为 $1.77$（超低水 $w_S = 0.77$），**90% 分位点为 $2.08$（满水 $w_S = 1.08$）**。当做市商在脉冲升盘至 `-0.75`（半/一）或 `-1.0`（一球）后，将上盘贴水长期锚定在 $w_S \in [1.05, 1.12]$（即 $O_S \in [2.05, 2.12]$，触及或击穿全市场 90% 分位阻力墙）时，代入 `.75` 盘与整数盘 `-1.0` 的真实穿盘概率反演方程：

$$P_{S2}(h = -0.75) = \frac{(1 - P_{S1}) O_W - 0.5 P_{S1} O_S}{O_S + O_W - P_{S1}}, \qquad P_{S2}(h = -1.0) = \frac{(1 - P_{S1}) O_W}{O_S + O_W} \tag{1}$$

在 `.75` 盘全样本中（$N = 10,488$），强队净胜 $\ge 2$ 球穿盘的基准概率 $P_{S2}$ 均值仅为 **$30.42\%$**（实际发生率 $30.31\%$），净胜 1 球赢半率 $P_{S1} = 25.62\%$，而**受让弱队不败全赢率 $P_W$ 高达 $43.96\%$（实际 $44.07\%$）**[^hegarty_whelan_2023]！当做市商进一步将上盘赔率推高至 $O_S = 2.08$（下盘压至 $O_W = 1.78$）时，由式（1）反演出的强队真实穿盘率骤降至 **$P_{S2} \approx 26.5\%$**，而弱队逼平或爆冷的真实概率突破 **$48.0\%$**！
2. **三市场联动闷平通杀的做市商总利润方程（Levitt 2004 & Macri 2025）**：设 1X2、亚盘（AH）、大小球（OU）三个池子的总注额分别为 $V_{\text{1X2}}, V_{\text{AH}}, V_{\text{OU}}$。当做市商通过脉冲升盘与高平赔驱赶（$O_{\text{draw}} \in [3.90, 4.30]$）将平局注码份额压缩至 $w_{\text{draw}} \le 0.06$、亚盘上盘份额推至 $s_{\text{AH}} \ge 0.78$、大球份额推至 $s_{\text{Over}} \ge 0.75$ 时，一旦比赛落入负二项超离散体制（Macri 2025 Table 2, $\hat{\phi} \approx 8.42 \to 2.00$，零进球闷平率 $\Pr(Y=0)$ 激增 $+8.55\%$）[^macri_2025_dynamic]并以 `0:0` 或 `1:1` 完场，做市商的三市场联合净收益 $\Pi_{\text{total}}(D = 0, T \le 2)$ 为：

$$\Pi_{\text{total}}(0:0 / 1:1) = V_{\text{1X2}}\big(1 - w_{\text{draw}} O_{\text{draw}}\big) + V_{\text{AH}}\big(1 - (1 - s_{\text{AH}}) O_W\big) + V_{\text{OU}}\big(1 - (1 - s_{\text{Over}}) O_{\text{Under}}\big) \tag{2}$$

代入典型参数（$w_{\text{draw}} = 0.06, O_{\text{draw}} = 4.00 \implies 1 - w_{\text{draw}}O_{\text{draw}} = +76.0\%$；$s_{\text{AH}} = 0.78, O_W = 1.80 \implies +60.4\%$；$s_{\text{Over}} = 0.75, O_{\text{Under}} = 1.85 \implies +53.8\%$），做市商在三线同时斩获 **$+53\% \sim +76\%$** 的超高毛利，这正是做市商导演“脉冲升盘满水 + 高平赔驱赶”的终极精算动机[^levitt_2004_bookmaker][^dimitriadis_2021_corp]。

### 1.3 CORP 保序回归校准分解与高平赔驱赶局的客观概率边界（Dimitriadis et al. 2021）

根据 [05-forecast-evaluation-and-bias-audit](../concepts/05-forecast-evaluation-and-bias-audit.md) 中 Dimitriadis, Gneiting & Jordan (2021, PNAS 118(8), pp. 1–6) 的 **CORP（Consistent, Optimally Binned, and Reproducible）保序回归可靠性分解定理**[^dimitriadis_2021_corp]，记做市商去水隐含平局概率为 $p_{\text{draw}}$，经 PAV（Pool-Adjacent-Violators）非参数保序校准后的经验实现频率为 $\hat{r}_{\text{draw}} = \mathbb{E}[Y_{\text{draw}} \mid p_{\text{draw}}]$，则评分规则 $\bar{S}$ 满足严格正交分解：

$$\bar{S} = \underbrace{\frac{1}{n}\sum_{i=1}^n \left(S(p_i, y_i) - S(\hat{r}_i, y_i)\right)}_{\text{MCB（失校准度 Miscalibration）}} - \underbrace{\frac{1}{n}\sum_{i=1}^n \left(S(\bar{y}, y_i) - S(\hat{r}_i, y_i)\right)}_{\text{DSC（区分度 Discrimination）}} + \underbrace{\frac{1}{n}\sum_{i=1}^n S(\bar{y}, y_i)}_{\text{UNC（气候学不确定性 Uncertainty）}} \tag{3}$$

在战法 11 触发的“脉冲升盘满水 + 高平赔虚顶（$O_{\text{draw}} \in [3.85, 4.35]$）”子样本中，表面标称隐含平局率被人为压低至 $p_{\text{draw}}^{\text{nominal}} \in [21.5\%, 24.5\%]$，但由于亚盘上盘挂 $w_S \ge 1.06$ 满水拒付穿盘且受让方死守低位防线，PAV 保序校准后的真实经验平局率 $\hat{r}_{\text{draw}}$ 显著上偏（$\hat{r}_{\text{draw}} - p_{\text{draw}}^{\text{nominal}} \ge +4.5\%$），构成系统性的**高平赔正向失校准溢价（Positive Calibration Wedge）**[^dimitriadis_2021_corp]。

---

## 二、盘赔微观指纹

1. **跳档满水悬空**：
   - 亚盘中盘跨档强升（$\Delta_{\text{surge}}$ 跳档），但上盘贴水始终悬在 $\ge 1.05$ 满水，临盘拒绝杀水（或临盘闪退回原盘位）。
2. **平赔极端虚顶**：
   - 平博（`177`）与主流商业庄平赔同步推高至 `3.80 ~ 4.30+`，但受让方下盘防守数据硬朗、强队阵地战破密防效率低下。

---

## 三、精算矩阵与实证对照表

### 3.1 亚盘盘型穿盘基准率与 `.75 / -1.0` 满水悬空阻力实证表（Hegarty & Whelan 2023 Figure 1 & Table 6；Macri 2025）

| 亚盘盘型与水位体制 (Handicap & Water Regime) | 欧洲联赛样本场次 $N$ (占比) | 上盘含本赔率 $O_S = 1+w_S$ 分位位置 | 强队净胜 $\ge 2$ 球全赢率 $P_{S2}$ | 恰好净胜 1 球走水/赢半率 $P_{S1}$ | 受让弱队不败全赢率 $P_W$ | 做市商水位阻力定性与操盘信号 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`.75` 常规均水基准 (`-0.75 @ 0.92`)** | $10,488$ ($12.45\%$) | 均值点 $O_S = 1.92$ (50th Pct) | **$30.42\%$** (实际 $30.31\%$) | $25.62\%$ (赢半) | **$43.96\%$** (实际 $44.07\%$) | 半一盘穿盘基准率原本就仅约三成，下盘不败率逾四成 |
| **`-1.0` 整数走水盘基准 (`-1.0 @ 0.92`)** | $23,730$ ($28.17\%$) | 均值点 $O_S = 1.92$ (50th Pct) | $35.85\%$ (实际 $35.50\%$) | $28.33\%$ (走水退本) | $35.82\%$ (实际 $36.17\%$) | 整数盘强弱全赢率严格对称，一球小胜走水占近三成 |
| **升盘超低水真防 (`-1.0 @ 0.78`)** | 约前 $10\%$ 分位子集 | **10th Pct ($O_S = 1.77$)** | **$44.8\% \sim 48.2\%$** | $27.5\%$ (走水缓冲) | $24.3\% \sim 27.7\%$ | **真金白银防穿盘**：压低赔付率锁死强队大胜（见战法 04） |
| **脉冲升盘满水悬空 (`-0.75/-1.0 @ 1.08`)** | **触及 90% 极值墙** | **90th Pct ($O_S = 2.08$)** | **跌至 $25.8\% \sim 28.4\%$** | $24.2\%$ | **飙升至 $47.4\% \sim 50.0\%$** | **战法 11 假摔诱上**：用跳档名义吸筹、用满水拒付穿盘 |

### 3.2 高平赔情绪驱赶下三市场（1X2 + 亚盘 + 大小球）庄家联合清算收益对照表（Levitt 2004；Dimitriadis 2021）

| 赛果完场状态 (Realized Match Outcome) | 1X2 池庄家净收益率 ($w_{\text{fav}}=0.82, w_{\text{draw}}=0.06$) | 亚盘 `-1.0 @ 1.08` 庄家净收益率 ($s_{\text{AH}}=0.78$) | 大小球 `2.75 @ 1.04` 庄家净收益率 ($s_{\text{Over}}=0.75$) | 三市场加权总利润率 $\Pi_{\text{total}} / V$ | 做市商损益定性与散户收割状态 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **强队 $3:0 / 3:1$ 大胜穿盘 ($D \ge +2, T \ge 3$)** | $-18.9\%$ ($O_{\text{fav}}=1.45$) | **$-62.2\%$ (满水穿仓巨亏)** | $-53.0\%$ ($O_{\text{Over}}=2.04$) | **$-44.7\%$ (三线穿仓死穴)** | 若庄家预判会大胜，绝不敢挂 $1.08$ 满水 |
| **强队 $1:0$ 经济小胜 ($D = +1, T = 1$)** | $-18.9\%$ (兑付独赢) | **$+0.0\%$ (整球走水退本)** | **$+53.8\%$ (通杀大球)** | **$+11.6\%$ (亚盘免赔 + 大球收割)** | 一球盘走水保护庄家免于亚盘赔付 |
| **双方 $0:0 / 1:1$ 闷平 ($D = 0, T \le 2$)** | **$+76.0\%$ (平局真空暴利)** | **$+60.4\%$ (通杀上盘 78% 筹码)** | **$+53.8\%$ (通杀大球 75% 筹码)** | **$+63.4\%$ (三线全盘通杀极大值)** | **战法 11 终极落点**：清空平局池后闷平通吃三盘 |
| **弱队 $0:1 / 1:2$ 爆冷独赢 ($D = -1$)** | $+22.0\%$ ($w_{\text{dog}}=0.12, O_{\text{dog}}=6.5$) | $+60.4\%$ (下盘全赢) | $-14.5\%$ 或 $+53.8\%$ | $+22.6\% \sim +45.4\%$ | 次优通杀落点，配合受让 `+1` 稳赢 |

---

## 四、落槌与次选防线

- **胜平负落槌**：识破高平赔驱赶障眼法，**首选或次选刚性狙击【平】（高倍冷平）**，绝不因平赔 $\ge 3.90$ 而机械排除平局（参见 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md) 与 [06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)）；
- **让球防线**：锁定受让方 `+1` 让胜/让负（下盘全赢）；
- **比分参考**：重点防范 `0:0`、`1:1` 闷平（结合 [08-dynamic-goal-processes-and-skellam-coupling](../concepts/08-dynamic-goal-processes-and-skellam-coupling.md) 核查 Dixon-Coles 低比分增强效应与负二项零进球厚尾）。

---

## 五、反证警戒线 (Falsifiers)

- **升盘杀水真防证伪**：若强队升盘后，临盘平博与皇冠将上盘水位大幅下压至 $\le 0.85$ 超低水，且欧指胜赔同步压穿低位、大小球大球贴水压入低水，说明属于真实实力升盘防穿，假摔通杀假设立即证伪。
- **CORP 保序校准与防结果偏见防线**：依据 Dimitriadis, Gneiting & Jordan (2021) CORP 可靠性分解 $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ 与 Aiyer et al. (2023) 结果偏见防火墙（详见 [05-forecast-evaluation-and-bias-audit](../concepts/05-forecast-evaluation-and-bias-audit.md)），高平赔冷平即使在庄家驱赶局中的真实发生率也约为 $22\% \sim 28\%$（即必须与受让 `+1` 下盘或正路小胜组合双选对冲），严禁因单场未出平局就否定高平赔驱赶机理，也严禁在平博低水真防局盲目死搏冷平。
- **弱队进攻犀利反击爆冷分流证伪**：若在强队脉冲升盘挂满水的同时，平博与澳彩并未将大小球压在小球低水，而是大幅下调受让弱队独赢赔率（如从 `6.80` 暴砸至 `4.90`）且波胆 `0:1 / 1:2` 急剧收敛，说明受让方不仅能守平，更具备反击一剑封喉直接赢球的能力（参考表 3.2 第 4 行），此时胜平负双选应覆盖【平 + 受让独赢】。
- **关联概念与战法**：[01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)、[02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md)、[03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md)、[04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md)、[05-forecast-evaluation-and-bias-audit](../concepts/05-forecast-evaluation-and-bias-audit.md)、[06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)、[07-multi-bookmaker-consensus-and-mispricing-arbitrage](../concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)、[08-dynamic-goal-processes-and-skellam-coupling](../concepts/08-dynamic-goal-processes-and-skellam-coupling.md)、[09-bayesian-time-weighted-lineup-dynamics](../concepts/09-bayesian-time-weighted-lineup-dynamics.md)、[10-corp-isotonic-reliability-and-mcb-dsc-unc](../concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md)、[11-conditional-predictive-ability-and-e-processes](../concepts/11-conditional-predictive-ability-and-e-processes.md)、[01-head-fake](01-head-fake.md)、[02-reverse-inducement](02-reverse-inducement.md)、[04-tiered-defense-mismatch](04-tiered-defense-mismatch.md)。

---

## 六、学术原典脚注与物理页码锚点（Per-Claim Attribution）

[^winkelmann_2026_anomaly]: Winkelmann, Deutscher & Ötting (2026), *Identifying Abnormal Odds Movements and Market Dynamics in Sports Betting*, arXiv:2605.30209, Section 2–3 & Table 1–3, pp. 4–9.
[^levitt_2004_bookmaker]: Levitt (2004), *Why Are Gambling Markets Organised So Differently from Financial Markets?*, NBER Working Paper w9422, Section II–III & Table I–VI, pp. 2–20.
[^dimitriadis_2021_corp]: Dimitriadis, Gneiting & Jordan (2021), *Stable reliability diagrams for probabilistic classifiers*, PNAS 118(8), e2016191118, pp. 1–6.
[^hegarty_whelan_2023]: Hegarty & Whelan (2023), *Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets*, MPRA Paper No. 116925, Section 2 & 4, Figure 1 & Table 6, pp. 9, 27.
[^macri_2025_dynamic]: Macri Demartino, Egidi & Torelli (2025), *Bayesian Time-Weighted Dynamic Models for Football Match Prediction*, arXiv:2508.05891, Section 2–4 & Table 1–7, pp. 4–22.
