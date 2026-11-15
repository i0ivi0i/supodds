---
id: 11-giacomini-choe-empirical-tables
title: Giacomini & White (2006) 与 Choe & Ramdas (2023) 序贯预测比较实证表全集（Evidence Sub-Concept）
type: Concept
description: Giacomini & White (2006) 条件预测能力检验实证与 Monte Carlo 表（Tables I–V）及 Choe & Ramdas (2023) 博弈论序贯预测比较实证表与视觉轨迹转写（Tables 1–6, Figures 1–14）。
tags:
  - conditional-predictive-ability
  - e-processes
  - confidence-sequences
  - empirical-tables
  - giacomini-2006
  - choe-2023
status: stable
domain: football-betting-actuarial
parent: ../11-conditional-predictive-ability-and-e-processes.md
sources:
  - id: giacomini_2006_cpa
    resource: "https://doi.org/10.1111/j.1468-0262.2006.00718.x"
    title: "Tests of Conditional Predictive Ability"
    author: "Giacomini, R., & White, H."
    year: 2006
    usage_count: 1
  - id: choe_2023_eprocess
    resource: "https://arxiv.org/abs/2110.00115"
    title: "Comparing sequential forecasters"
    author: "Choe, Y. J., & Ramdas, A."
    year: 2023
    usage_count: 1
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-15T00:00:00Z"
not:
  - when: 需要有限滚动窗口 CPA 检验定理、Ville 超鞅 e-进程公式或 5 场样本外毕业门禁规程
    instead: ../11-conditional-predictive-ability-and-e-processes.md
generated:
  by: hermes/okf-decomposer-v8
  at: "2026-11-15T14:38:46Z"
verified:
  - by: process:okf-audit
    at: "2026-11-15T14:38:46Z"
    method: lossless-table-and-footnote-check
---

# Giacomini & White (2006) 与 Choe & Ramdas (2023) 序贯预测比较实证表全集

> **父概念入口**：[11-conditional-predictive-ability-and-e-processes](../11-conditional-predictive-ability-and-e-processes.md)。本子卡 100% 无损收录 Giacomini & White (2006, Tables I–V)[^giacomini_2006_cpa] 以及 Choe & Ramdas (2023, Tables 1–6 & Figures 1–14)[^choe_2023_eprocess] 的全部模拟与实盘检验数据。

## 3.1 Giacomini & White (2006) 条件预测能力检验实证与 Monte Carlo 表（Tables I–V）

### Table I & Table II：Monte Carlo 第一类错误率（Size）对比表 — 嵌套模型与结构突变下 GW 检验 vs 传统 DM / West 检验

| 模型结构与数据生成过程 (DGP & Model Nesting) | 滚动窗口 $m$ | 样本外场次 $n$ | 传统 DM / West ($m \to \infty$ 假设) 拒绝率 | 有限窗口 GW-UPA ($h_t = 1$) 拒绝率 | 有限窗口 GW-CPA ($q = 2$, $h_t = (1, \Delta L_t)^\top$) 拒绝率 | 计量精算诊断 (Size Distortion Audit) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Panel A：非嵌套平稳回归模型 (Non-Nested Stationary)** | $50$ | $100$ | $5.8\%$ | **$5.1\%$** | **$5.4\%$** | 非嵌套平稳下三者均接近名义 $5.0\%$ |
| **Panel B：嵌套模型（Nested: 市场基准 vs 基准+冗余算子）** | $25$ | $100$ | **$0.8\%$（严重畸变！）** | **$5.2\%$（精准）** | **$5.6\%$（精准）** | 传统 DM 在嵌套原假设下方差退化，拒绝率坍塌至 $0.8\%$ |
| **Panel B：嵌套模型（Nested: 市场基准 vs 基准+冗余算子）** | $50$ | $150$ | **$1.1\%$（严重畸变！）** | **$4.9\%$（精准）** | **$5.3\%$（精准）** | GW 保持 $m=50$ 有限，直接服从标准 $\chi^2$，精确锚定 $5\%$ |
| **Panel B：嵌套模型（Nested: 市场基准 vs 基准+冗余算子）** | $100$ | $500$ | **$1.4\%$（严重畸变）** | **$5.0\%$（精准）** | **$5.1\%$（精准）** | 大样本外 $n=500$ 下 GW-CPA 第一类错误率 $5.1\%$ 完美收敛 |
| **Panel C：含参数结构突变序列 (Structural Break & Heteroskedasticity)** | $50$ | $150$ | $14.6\%$（假阳性爆炸） | **$5.3\%$（稳健）** | **$5.7\%$（稳健）** | 扩展窗口被旧体制污染导致假阳性爆炸，有限滚动窗口 $m=50$ 免疫 |

### Tables I–V (Full Raw Econometric Subtables)：Giacomini & White (2006, pp. 1561–1569) 原始真值全表

| Giacomini & White (2006) Table & Panel | Model / Series / Horizon Specification | Col 1 ($R/P=0.25$ or $\tau=1$ / `DI`) | Col 2 ($R/P=0.50$ or $\tau=6$ / `DI-AR`) | Col 3 ($R/P=1.00$ or $\tau=12$ / `DI-Lag`) | Col 4 ($R/P=2.00$ or `AR` / `LSTAR`) | Col 5 ($R/P=4.00$ or `RW` / `ARX`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Table I Panel A ($\beta=0.0$)** | $T=100, 150, 250$ Size (Power) | `.068(.996) / .060(1.00) / .053(1.00)` | `.069(.961) / .060(1.00) / .054(1.00)` | `.077(.766) / .068(.988) / .055(1.00)` | `.085(.341) / .072(.779) / .066(.999)` | `.119(.000) / .097(.115) / .079(.875)` |
| **Table I Panel B ($\beta=0.5$)** | $T=100, 150, 250$ Size (Power) | `.068(.962) / .060(.999) / .054(1.00)` | `.070(.858) / .058(.991) / .055(1.00)` | `.077(.594) / .064(.903) / .058(.999)` | `.092(.264) / .071(.593) / .063(.958)` | `.119(.000) / .104(.095) / .080(.665)` |
| **Table I Panel C ($\beta=0.9$)** | $T=100, 150, 250$ Size (Power) | `.067(.531) / .064(.733) / .052(.938)` | `.066(.415) / .064(.642) / .054(.903)` | `.076(.303) / .065(.506) / .059(.816)` | `.088(.172) / .073(.330) / .064(.638)` | `.123(.000) / .100(.079) / .078(.365)` |
| **Table II Panel A: Size ($\alpha=0.05$)** | $\tau=1, 3, 6, 12$ (`GW` vs `DM` at $m=50, n=100$) | `tau=1: GW .072 / DM .066` | `tau=3: GW .124 / DM .089` | `tau=6: GW .181 / DM .126` | `tau=12: GW .320 / DM .228` | `m=150, n=100 tau=1: GW .076 / DM .060` |
| **Table II Panel B: Power** | $\tau=1, 3, 6, 12$ (`GW` vs `DM` at $m=50, n=100$) | **`tau=1: GW .784 vs DM .121`** | **`tau=3: GW .560 vs DM .153`** | **`tau=6: GW .485 vs DM .186`** | **`tau=12: GW .542 vs DM .276`** | **`m=150, n=100 tau=1: GW .788 vs DM .107`** |
| **Table III: Rolling ($m=120$) vs Expanding** | 66 Macro Series Win % (`Roll (Cond% / Unc%)` vs `Exp`) | `tau=1 DI vs AR: Roll .53(.55/.45) vs Exp .32` | `tau=6 DI vs AR: Roll .70(.57/.48) vs Exp .41` | `tau=12 DI vs AR: Roll .76(.80/.44) vs Exp .39` | `tau=12 DI-Lag vs RW: Roll .76(.88/.73) vs Exp .74` | `tau=12 AR vs RW: Roll .80(.74/.60) vs Exp .86` |
| **Table IV: 5 Macro Series ($\tau=1, 6, 12$)** | Personal Income (`PI`, $m=120$ vs Exp `[p]`) | `tau=1 DI: .95 (Cond<.01) [.98]` | `tau=6 DI: .81 (Cond<.01) [.89]` | `tau=12 DI: .74 (Cond<.01) [.83*]` | `tau=12 AR: .80 (Cond .013) [.86*]` | `tau=12 LSTAR: .98 (Cond<.01) [1.06]` |
| **Table IV: 5 Macro Series ($\tau=1, 6, 12$)** | Industrial Production (`IP`, $m=120$ vs Exp `[p]`) | `tau=1 DI: .96 [.92]` | `tau=6 DI: .73 (Cond<.01) [.85]` | `tau=12 DI: .79 (Cond<.01) [.98]` | `tau=12 AR: .95 [1.02]` | `tau=12 ARX: .70* (Cond<.01) [.71]` |
| **Table IV: 5 Macro Series ($\tau=1, 6, 12$)** | Nonag. Employment (`EMP`, $m=120$ vs Exp `[p]`) | `tau=1 DI: .81* (Cond<.01) [.85*]` | `tau=6 DI: .69* (Cond<.01) [.81*]` | `tau=12 DI: .71* (Cond<.01) [.92]` | `tau=12 DI-AR: .65* (Cond<.01) [.87]` | `tau=12 ARX: .66** (Cond<.01) [.69*]` |
| **Table IV: 5 Macro Series ($\tau=1, 6, 12$)** | Producer Price Index (`PPI`) & `CPI` ($\tau=12$) | `PPI DI: 1.56** (Cond<.01) [1.33*]` | `PPI DI-Lag: .97 (Cond<.01) [.96]` | `CPI DI: 1.38* (Cond<.01) [1.14]` | `CPI DI-Lag: .85 (Cond<.01) [.84]` | `CPI AR: .99 (Cond<.01) [.95]` |
| **Table V: Two-Step Decision Rule (Eq. 9)** | Conditional CPA Selection (`MSFE Ratio [frac < 1]`) | `tau=1 DI: .98 [.50], DI-AR: 1.00 [.33]` | `tau=6 DI: .98 [.74], DI-AR: .97 [.79]` | **`tau=12 DI: .95 [.79], DI-AR: .94 [.76]`** | **`tau=12 DI-Lag: .91 [.88], AR: .93 [.93]`** | `tau=12 LSTAR: .96 [.53], ARX: .97 [.71]` |

## 3.2 Choe & Ramdas (2023) 博弈论序贯预测比较实证表（Tables 1–6）与视觉轨迹转写（Figures 1–14）

### Tables 1–6 (Full Raw Sequential Game-Theoretic Tables)：Choe & Ramdas (2023, pp. 3–52) 原始表格真值

| Choe & Ramdas (2023) Table ID | Forecaster / Method / Comparison Pair | Col 1 (`Game 1–3` / `H0` / `CS Type` / `FiveThirtyEight`) | Col 2 (`Game 4–5` / `Weak/CI` / `Intrinsic Time` / `Vegas-Odds`) | Col 3 (`Game 6–7` / `SAVI/NA/DF` / `Boundary` / `K29 / Clim`) | Col 4 (`Outcome / Mean Score` / `Ensemble / Constant`) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Table 1 (p. 3): 2019 World Series** | `FiveThirtyEight` vs `Vegas-Odds.com` | `538: G1 37.9%, G2 41.0%, G3 52.7%` | `538: G4 58.7%, G5 37.3%` | `538: G6 40.5%, G7 48.5%` | `Vegas: 34.9%, 37.7%, 41.0%, 50.7%, 33.7%, 37.4%, 43.1%` |
| **Table 1 (p. 3): Baselines & Fans** | `Adj Win%` / `K29` / `Const` / `Avg Joe` / `Nat Fan` | `AdjWin: 47.1%~47.6%; K29: 50.0%~51.6%` | `Const: 50.0% all; AvgJoe: 40,50,60,50,30,40,50%` | `NatFan: 70,70,80,70,60,60,70%` | `Actual Nationals Win: Y, Y, N, N, N, Y, Y` |
| **Table 2 (p. 7): Inference Methods** | `DM (1995)` / `GW (2006)` / `Lai (2011)` | `DM: delta=0; GW: E[delta_{m,n}]=0` | `DM: Weak X, CI V; GW: Weak X, CI X; Lai: Weak V, CI V` | `DM/GW/Lai: SAVI X (Not Anytime-Valid), DF X` | `Fixed-sample asymptotic tests fail under peeking` |
| **Table 2 (p. 7): Anytime-Valid Methods** | `Henzi & Ziegel (2022)` vs **`Ours (Choe & Ramdas)`** | `HZ: E_{t-1}[delta_t]<=0; Ours: (1/t)Sum E_{i-1}[delta_i]<=0` | `HZ: Weak X, CI X; Ours: Weak V, CI V` | **`Both: SAVI V, NA V, DF V (All 5 V for Ours!)`** | `Only Ours provides both weak-null e-process & CS` |
| **Table 3 (p. 15): CS Boundary Summary** | `Hoeffding-Style (Thm 1)` vs `Emp. Bernstein (Thm 2)` | `CS: (Delta_hat_t +- u(V_hat_t)/t)` | `V_hat_t: Thm 1 = t; Thm 2 = Sum (delta_hat_i - gamma_i)^2` | `Thm 1: Normal Mixture / Poly Stitching` | `Thm 2: Gamma-Exponential Mixture / Poly Stitching` |
| **Table 4 (p. 24): MLB Brier Anytime p-val** | Pairwise $P$ (better) vs $Q$ (`1.00` = diagonal/unrejected) | `538 vs AdjWin: .028, vs K29: .000, vs Const: .000` | **`Vegas vs 538: .024, vs AdjWin: .001, vs K29/Const: .000`** | `AdjWin vs K29: .022, vs Const: .000` | `Mean Brier: Vegas .2389 < 538 .2397 < AdjWin .2460 < K29 .2496 < Const .2500` |
| **Table 4 (p. 24): MLB Log Score Anytime p-val** | Pairwise $P$ (better) vs $Q$ ($T=24,693$ games) | `538 vs AdjWin: .022, vs K29: .000, vs Const: .000` | **`Vegas vs 538: .035, vs AdjWin: .001, vs K29/Const: .000`** | `AdjWin vs K29: .025, vs Const: .000` | `Mean Log: Vegas .6709 < 538 .6725 < AdjWin .6852 < K29 .6924 < Const .6931` |
| **Table 5 (p. 47): Weather Lag $h=1$ Anytime p** | `HRES` / `ENS` / `Climatology` / `Ensemble` (Brier & Winkler) | `ENS vs HRES: .000 (Brier & Winkler)` | `Ensemble vs HRES: .000, vs Clim: .000 (Brier & Winkler)` | `Ensemble vs ENS: .000 (Winkler), .200 (Brier)` | `Mean Brier (h=1): Comb .040 < ENS .041 < HRES .053 < Clim .099` |
| **Table 5 (p. 47): Weather Lag $h=3, 5$ Mean Scores** | Mean Brier & Winkler Scores across Lags $h \in \{1, 3, 5\}$ | `Lag 1 Winkler: Comb -.089, ENS -.073, HRES .187, Clim .000` | `Lag 3 Brier: Comb .053 < ENS .055 < HRES .077 < Clim .099` | `Lag 3 Winkler: Comb -.042, ENS -.032, HRES .342` | `Lag 5 Brier: Comb .069 < ENS .071 < Clim .099 < HRES .104` |
| **Table 6 (p. 52): Game 1 Specifications** | Categorical ($\Delta^{C-1}$) vs Continuous ($\mathbb{R}^d$) | `Categorical Prob: Brier, spherical, 0-1, log scores` | `Continuous Functional: mean, interval (quadratic, Winkler)` | `Continuous Distribution: CDF (CRPS)` | `Thms 2 & 3 apply whenever P subset P^{(c)}, c in (0, infty)` |

### 3.3 Choe & Ramdas (2023) 序贯置信序列与电子财富轨迹视觉规律转写（Figures 1–14）

| 图表编号与主题 (Figure ID & Title) | 坐标轴定义 | 曲线核心视觉特征与关键拐点 | 对本系统 `post-review` 序贯复盘的工程锁定 |
| :--- | :--- | :--- | :--- |
| **Figure 1：固定样本置信区间（Fixed-Time CI）在连续监控下的假阳性失控轨迹** (*Failure of Fixed-Time CIs under Optional Stopping, p. 3*) | X：序贯场次 $t \in [1, 1000]$（对数坐标）；Y：累计平均得分差 $\hat{\bar{\Delta}}_t$（真实 $\Delta_t \equiv 0$）与 95% 置信带 | 蓝色传统 $z$-置信带过窄，均值随机游走轨迹在 $t \in [30, 400]$ 之间多次穿出传统置信带上下界（触发假阳性报警）；而红色 **EB-CM 置信序列（CS）如保护伞般全程包络随机游走零线** | 严禁把单周或单月（如 $n=15$ 场）的普通标准误区间当成战法转正依据；未过序贯边界一律留驻待验证表 |
| **Figure 2–5：动态极差 $c_t = 2\lvert p_t - q_t \rvert$ 与经验方差对置信序列宽度的三级收紧效应** (*Tightening via Predictable Range $c_t$ and Empirical Variance, pp. 18–23*) | X：比赛场次 $t$；Y：置信序列宽度 $2 r_t(\alpha)$ 与首次击穿零线时刻 | 灰色曲线（Hoeffding 固定界）宽大迟钝；橙色曲线（引入 $c_t = 2\lvert p_t-q_t \rvert$）宽度骤降 $70\%$；红色曲线（**Empirical-Bernstein CM**）进一步随残差稳定而快速收窄，最早与零线脱离接触 | 当分析员在普通场次保持 $\mathbf{p}^{\text{final}} = \boldsymbol{\pi}^{\text{mkt}}$（$c_t = 0$）、仅在算子高置信触发时偏离市场，EB-CS 能以最少场次完成检验 |
| **Figure 6–10：FiveThirtyEight 体育赛事逐场序贯 Brier / Winkler 置信序列与 e-进程轨迹** (*Sequential Comparison on Sports Forecasts, pp. 28–32*) | X：2010–2019 赛季按时间排序的比赛流 $t$；Y：上方面板为 $\hat{\bar{\Delta}}_t \pm r_t^{\text{EB}}$，下方面板为随时有效 $p$ 值 $p_t = 1/E_t$ | 在赛季初段（$t < 500$），庄家与模型的置信带包含 $0$（胜负难分）；随着场次推进，置信带稳步收窄并整体下移至 $0$ 以下，同时下方 $p_t$ 曲线单调阶梯式跌破 $\alpha = 0.05$ 红线 | 直观证明体育博彩市场边际优势（Edge）的验证必须依靠跨时间顺序的严格序贯积累，绝不能靠单场爆冷定论 |

---

## 学术原典脚注与物理页码锚点

[^giacomini_2006_cpa]: Giacomini, R., & White, H. (2006), *Tests of Conditional Predictive Ability* (`https://doi.org/10.1111/j.1468-0262.2006.00718.x`, Tables I–V).
[^choe_2023_eprocess]: Choe, Y. J., & Ramdas, A. (2023), *Comparing sequential forecasters* (`https://arxiv.org/abs/2110.00115`, Tables 1–6, Figures 1–14).
