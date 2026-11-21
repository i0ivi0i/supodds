---
type: Concept
title: 条件预测能力检验（CPA）、博弈论置信序列与随时有效序贯 e-进程
description: Giacomini & White 的有限窗口预测能力检验、Choe & Ramdas 的随时有效预测比较，以及本地样本外复核口径。
tags:
  - conditional-predictive-ability
  - giacomini-white-test
  - e-process
  - confidence-sequences
  - empirical-bernstein
  - sequential-testing
status: stable
generated: {by: "codex/wiki-provenance-repair", at: "2026-11-21T17:03:02Z"}
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: giacomini_2006_cpa
    resource: https://doi.org/10.1111/j.1468-0262.2006.00718.x
    title: "Giacomini & White (2006) — Tests of Conditional Predictive Ability (Econometrica\
  \ 74(6), pp. 1545–1578, §§3–6, Tables I–V)"
    x-authors: "Raffaella Giacomini & Halbert White"
    year: 2006
    usage_count: 268
  - id: choe_2023_eprocess
    resource: https://arxiv.org/abs/2110.00115v6
    title: "Choe & Ramdas (2023) — Comparing Sequential Forecasters (Operations Research / arXiv:2110.00115v6,\
  \ pp. 1–61, Theorems 1–3, Equations 1–26, Tables 1–6, Figures 1–14)"
    x-authors: "Yo Joong Choe & Aaditya Ramdas"
    year: 2023
  - id: wheatcroft_2019_scoring
    resource: https://arxiv.org/abs/1908.08980v1
    title: "Wheatcroft (2019) — Evaluating Probabilistic Forecasts of Football Matches: The Case Against the Ranked Probability Score (arXiv:1908.08980v1)"
    x-authors: "Edward Wheatcroft"
    year: 2019
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 用总体参数极限回答有限窗口预测方法是否等准确
    why: 固定窗口的参数估计不确定性会影响实际预测损失，两种零假设针对的对象不同。
    instead: 用有限窗口预测方法比较，检查混合、矩与协方差条件。
  - term: 逐场重算固定样本检验并在首次显著时停止
    why: 固定时点的误差率保证不适用于连续监控。
    instead: 按适用条件使用置信序列或 e 进程。样本外场数按本地策略复核，见 rolling-validation-anti-leakage.md。
  - term: 仅凭平均损失判断相对表现是否随状态变化
    why: 平均损失可能相近，但赛前状态与相对损失仍可能相关。
    instead: 根据赛前可用信息预先选择测试向量，盘口状态定义见 ../features/handicap-tier-taxonomy.md。
---

# 条件预测能力检验（CPA）、博弈论置信序列与随时有效序贯 e-进程

这张卡说明如何比较赛前已冻结的两套预测。Giacomini & White (2006) 检验有限窗口预测方法的条件或无条件等准确性。Choe & Ramdas (2023) 估计时变平均得分差，并提供可连续监控的序贯检验。CPA 使用损失，数值越小越好。Choe & Ramdas 使用得分，数值越大越好。[^giacomini_2006_cpa][^choe_2023_eprocess]

## 一、核心理念与做市商精算机理

<a id="11-为什么经典-diebold-mariano-1995-与-west-1996-检验无法应对足球盘赔演化giacomini--white-2006"></a>

### 1.1 有限窗口下的条件预测能力（Giacomini & White 2006）

论文将模型、估计方案和窗口一并视为预测方法。有限记忆使参数估计不确定性在样本外长度增长时仍影响预测表现，在定理条件下可比较嵌套或非嵌套模型产生的预测方法。当两套嵌套模型在总体极限下给出相同预测时，基于该极限的损失差方差可能奇异。GW 的有限窗口检验仍要求自身方差非退化。混合条件允许一定依赖与异质性，包括满足定理条件的结构变化。表 II 中两类窗口的误差差异随方法、序列和步长而变（印刷 pp. 1545–1548、1553–1557、1565–1566，PDF 第 1–4、9–13、21–22 页）。[^giacomini_2006_cpa]

本地应用可预先将盘口层级或已知欧亚差纳入测试向量，考察赛前改动相对于市场概率的损失差是否随状态变化。指定矩条件被拒绝后，具体受益状态还需检验。[^giacomini_2006_cpa]

### 1.2 为什么逐日复盘必须引入博弈论随时有效序贯检验？（Choe & Ramdas 2023）

每场结束后重复检验并在首次显著时停下，会改变固定时点检验的累计误报率。图 7 的模拟中，连续监控使 DM、GW 和 Lai 固定时点方法的累计误判或漏覆盖率超过 0.05。序贯保证针对满足定理条件的单项比较，允许随时查看且无须假定预测和赛果独立同分布或平稳。对多条候选同时监控时，需另行处理整组误差（PDF 第 4、7–8、12–18、53 页）。[^choe_2023_eprocess]

## 二、数学模型、定理与核心公式推导

<a id="21-giacomini--white-2006-条件预测能力检验cpa完整数学体系theorems-14-equations-114"></a>

### 2.1 Giacomini & White (2006) 的 CPA、UPA 与预测选择

设 $\mathcal F_t$ 为预测时点的信息集，$\hat f_{t,m_f}$、$\hat g_{t,m_g}$ 是对 $Y_{t+\tau}$ 的两套预测。$m=\max(m_f,m_g)\le\bar m<\infty$，$n=T-\tau-m+1$。原文式 (3) 的损失差与条件零假设为（印刷 p. 1553，PDF 第 9 页）：

$$\Delta L_{m,t+\tau}=L_{t+\tau}(Y_{t+\tau},\hat f_{t,m_f})-L_{t+\tau}(Y_{t+\tau},\hat g_{t,m_g}),\qquad H_0:\ \mathbb E[\Delta L_{m,t+\tau}\mid\mathcal G_t]=0\quad\text{a.s. for all }t.$$

取 $\mathcal G_t=\mathcal F_t$，用赛前可测的 $q$ 维测试向量 $h_t$ 构造 $Z_{m,t+\tau}=h_t\Delta L_{m,t+\tau}$。原假设蕴含 $\mathbb E[Z_{m,t+\tau}]=0$，给定有限维 $h_t$ 只覆盖它所检验的矩。记 $\bar Z_{m,n}=n^{-1}\sum_{t=m}^{T-\tau}Z_{m,t+\tau}$。

1. **定理 1 与 2，单步 CPA（印刷 pp. 1553–1555，PDF 第 9–11 页）。** 当 $\tau=1$，条件零假设下 $Z_{m,t+1}$ 为鞅差。原文式 (4) 用 $\hat\Omega_n=n^{-1}\sum_{t=m}^{T-1}Z_{m,t+1}Z_{m,t+1}^\top$。在混合、矩和一致正定条件下，$T_{m,n}^h=n\bar Z_{m,n}^\top\hat\Omega_n^{-1}\bar Z_{m,n}\Rightarrow\chi_q^2$。统计量超过 $\chi^2_{q,1-\alpha}$ 时拒绝。定理 2 对式 (5) 的全局备择成立，即充分大的 $n$ 下 $\|\mathbb E[\bar Z_{m,n}]\|^2\ge\delta>0$ 时检验势趋于 1。[^giacomini_2006_cpa]
2. **定理 3，多步 CPA（印刷 p. 1556，PDF 第 12 页）。** 条件零假设下滞后 $j\ge\tau$ 的协方差为零。原文式 (6) 估计至 $\tau-1$ 阶协方差，对每个固定的 $1\le j<\tau$ 取 $w_{n,j}\to1$，以 $\tilde\Omega_n$ 替换单步协方差。定理给出零假设下的卡方极限和式 (5) 全局备择下的一致性。[^giacomini_2006_cpa]

   $$\tilde\Omega_n=\frac1n\sum_{t=m}^{T-\tau} Z_{m,t+\tau}Z_{m,t+\tau}^{\top}+\frac1n\sum_{j=1}^{\tau-1}w_{n,j}\sum_{t=m+j}^{T-\tau}\bigl(Z_{m,t+\tau}Z_{m,t+\tau-j}^{\top}+Z_{m,t+\tau-j}Z_{m,t+\tau}^{\top}\bigr).$$

3. **定理 4，无条件预测能力检验 UPA（印刷 pp. 1557–1558，PDF 第 13–14 页）。** $\mathcal G_t$ 取平凡信息集时，零假设为各期 $\mathbb E[\Delta L_{m,t+\tau}]=0$。原文式 (8) 为 $t_{m,n,\tau}=\overline{\Delta L}_{m,n}/(\hat\sigma_n/\sqrt n)$，$\hat\sigma_n^2$ 为适当的 HAC 方差估计。定理条件下 $t_{m,n,\tau}\Rightarrow N(0,1)$，双侧拒绝域为 $\lvert t_{m,n,\tau}\rvert>z_{1-\alpha/2}$，其中 $z_p$ 为标准正态的 $p$ 分位数。无条件零假设未限定损失差的依赖结构，一般渐近论证要求 HAC 截断滞后随 $n$ 增加。表 I 模拟用零滞后，表 IV 应用用 $\tau-1$，均为各自的有限样本设定。[^giacomini_2006_cpa]
4. **§4，两步预测选择（印刷 p. 1558，PDF 第 14 页）。** 在样本外区间把 $\Delta L_{m,t+\tau}$ 对 $h_t$ 回归得到 $\hat\delta_n$，并进行 §3 的检验。拒绝时，用 $\hat\delta_n^\top h_T$ 近似下一期条件损失差。大于用户指定的 $c$ 时选 $g$，小于 $c$ 时选 $f$，论文例示 $c=0$。选择 $g$ 的比例为 $I_{n,c}=n^{-1}\sum_{t=m}^{T-\tau}\mathbf1\{\hat\delta_n^\top h_t>c\}$。表 V 实证无论第一步结果都做切换（印刷 p. 1570，PDF 第 26 页）。[^giacomini_2006_cpa]

<a id="22-choe--ramdas-2023-博弈论序贯预测比较与随时有效-e-进程theorems-13-equations-126"></a>

### 2.2 Choe & Ramdas (2023) 的置信序列、e 进程与 p 进程

**得分差与零假设（PDF 第 9–12、16–17 页，式 (7)–(10)、(18)、(21)）。** $p_t$、$q_t$ 为赛果揭晓前作出的两个预测。原文用 $\mathcal G_{t-1}$ 表示包括两份预测和真实条件分布在内的博弈信息集。评分 $S$ 越高越好。令

$$\hat\delta_i=S(p_i,y_i)-S(q_i,y_i),\quad\delta_i=\mathbb E[\hat\delta_i\mid\mathcal G_{i-1}],\quad\hat\Delta_t=t^{-1}\sum_{i=1}^t\hat\delta_i,\quad\Delta_t=t^{-1}\sum_{i=1}^t\delta_i.$$

$\Delta_t>0$ 表示截至 $t$，$p$ 的条件期望得分平均更高。弱零假设 $H_0^w(p,q)$ 为所有 $t$ 都满足 $\Delta_t\le0$，强零假设 $H_0^s(p,q)$ 为所有 $t$ 都满足 $\delta_t\le0$。强零假设蕴含弱零假设，拒绝强零假设只表明至少某一期有优势。[^choe_2023_eprocess]

**定理 1 和 2，置信序列（PDF 第 12–15 页，式 (11)–(17)）。** 记中心化和 $A_t=\sum_{i=1}^t(\hat\delta_i-\delta_i)$。当得分差具有条件次高斯界时，定理 1 可取 $\hat V_t=t$，用次高斯一致边界。对于定理 2，假定 $|\hat\delta_i|\le c/2$，常数 $c>0$，并取开赛前已知且在 $[-c/2,c/2]$ 内的 $\gamma_i$。例如用此前经验平均得分差，首期可取 0。经验方差与指数型界函数为

$$\hat V_t=\sum_{i=1}^t(\hat\delta_i-\gamma_i)^2,\qquad \psi_{E,c}(\lambda)=\frac{-\log(1-c\lambda)-c\lambda}{c^2},\quad 0\le\lambda<1/c.$$

中心化过程 $L_t(\lambda)=\exp\{\lambda A_t-\psi_{E,c}(\lambda)\hat V_t\}$ 是检验超鞅。定理 2 的双侧置信序列是 $\hat\Delta_t\pm u_{\alpha/2,c}(\hat V_t)/t$，两侧各用穿越概率为 $\alpha/2$ 的次指数一致边界。以至少 $1-\alpha$ 的概率同时覆盖所有 $t$ 的 $\Delta_t$。文中使用伽马指数混合边界，也给出多项式拼接选择。区间宽度由残差与边界共同决定。[^choe_2023_eprocess]

**定理 3，弱零假设的 e 进程（PDF 第 16–18 页，式 (23)–(26)）。** 在定理 2 的条件下，原文用固定的 $\lambda\in[0,1/c)$，也可按预定的概率分布 $F$ 混合：

$$E_t(\lambda)=\exp\left\{\lambda\sum_{i=1}^{t}\hat\delta_i-\psi_{E,c}(\lambda)\hat V_t\right\},\qquad E_t^{\mathrm{mix}}=\int E_t(\lambda)\,dF(\lambda),\qquad E_0=1.$$

在弱零假设的每个分布下，$E_t(\lambda)$ 逐时由对应的检验超鞅 $L_t(\lambda)$ 支配，因为 $\sum_{i\le t}\delta_i\le0$。e 进程的保证是任意停时 $\tau$ 都有 $\mathbb E_{H_0}[E_\tau]\le1$。由 Ville 不等式或首次越界停时可得 $\Pr_{H_0}(\exists t:E_t\ge1/\alpha)\le\alpha$。随时有效 $p$ 值为 $p_t^{\mathrm{anytime}}=1/\sup_{0\le i\le t}E_i$。[^choe_2023_eprocess]

**阈值和方向（PDF 第 4、7、16–18 页）。** 单向水平 $\alpha=0.05$ 时，$E_t\ge20$ 可拒绝该方向的弱零假设。总水平 0.05 同时监控两方向时，每个方向用 $\alpha/2$，对应图 1 的灰线 $2/\alpha=40$。按推论 1 式 (19)，置信序列下界 $L_t>0$ 时拒绝 $H_0^w(p,q)$，上界 $U_t<0$ 时拒绝反向零假设 $H_0^w(q,p)$。这些结论只涉及截至当前时点的比较。[^choe_2023_eprocess]

**二元 Brier 差的范围与可预测界（PDF 第 9、48–50 页）。** 从原文 $S(p,y)=1-(p-y)^2$ 展开，得 $\hat\delta_t=q_t^2-p_t^2+2(p_t-q_t)y_t$。因此两个可能赛果之间的得分差跨度是 $2|p_t-q_t|$。附录 F.2 的可预测尺度 $c_t$ 另须满足 $|\hat\delta_t|\le c_t/2$ 与 $|\gamma_t|\le c_t/2$。例如可用覆盖两种赛果的最大绝对得分差的两倍，再按命题 7 的严格正值条件选界。式 (110) 可用逐期 $\psi_{E,c_t}(\lambda)$，但 $\lambda$ 要以共同上界 $c_0$ 约束，即 $0\le\lambda<1/c_0$。[^choe_2023_eprocess]

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

Giacomini & White 表 I–V、Choe & Ramdas 表 1–6 及图 1–14 的 PDF 页码、转录和图注概括均在证据子卡。[giacomini-2006-choe-2023-tables](giacomini-2006-choe-2023-tables.md)

## 四、定价应用与事后审计

### 4.1 赛前推演与赛后复盘中的“Giacomini-White 条件择时 + Choe-Ramdas 序贯监控”双引擎规程

1. **本地策略，预先冻结触发条件。** 新战法和市场基准须使用赛前冻结的各自概率。只有满足赛前触发条件 $\xi_t=1$ 的样本才纳入该假设的考察序列。Choe & Ramdas §F.1 式 (96)、(101) 对这种可预测子集给出支持。其 e 进程的乘积只含 $\xi_i=1$ 的项，未入选场次乘子为 1。足球盘口触发规则由项目定义（PDF 第 47–48 页）。[^choe_2023_eprocess]
2. **本地策略，候选复核口径。** 同类 Gap 累计至少 3 次后，以假设提出后开球的至少 5 场新触发局做样本外复核。方向命中以 5 场至少 4 场，或按有效场次计算命中率 $\ge70\%$。对同批样本，主观修正相对平博基准的平均无知度损失差与 Brier 损失差均应小于 0，适用时另记 $E_K>1$ 为正向证据信号。统计拒绝仍使用事先选定的检验水平与方向。实际状态转移由维护工位负责。[候选假设池](../index.md)

无知度和 Brier 是可用于足球概率预测的评分。Wheatcroft 的 v1 式 (2)–(3) 给出 Brier 损失和 $-\log_2 p(y)$，比较依据是论文中的模拟（PDF 第 1、6–7 页）。直接使用原始无知度损失差可能无界。三分类赛果的 e 进程若使用 Brier 等有界评分，应按其具体尺度选一致界。Choe & Ramdas 的二元 Winkler 对数评分是为无界得分另作的单侧构造，不能直接套用于三分类（PDF 第 24、51–52 页，§D、§G）。[^wheatcroft_2019_scoring][^choe_2023_eprocess]

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **事前冻结。** GW 的测试向量须在预测时点可测。Choe & Ramdas 的子集指示器、可预测中心与界也须在当期结果揭晓前确定。赛后改写规则再把同一批比赛当成前瞻证据，会破坏原检验的适用条件。[^giacomini_2006_cpa][^choe_2023_eprocess]
2. **窗口与到期。** 窗口长度会影响参数估计与纳入的历史制度。**本地策略**的 21 天是候选观察安排，`stale_after` 记绝对到期时点，到期触发复核。
3. **关联概念与战法路由**
   - 欧指 OO-EPC 去水与概率基准 [de-vigging-oo-epc](../features/de-vigging-oo-epc.md)
   - 五大盘口层级 [handicap-tier-taxonomy](../features/handicap-tier-taxonomy.md)
   - 结果偏见与评分 [scoring-and-bias-firewall](scoring-and-bias-firewall.md)
   - CORP 可靠性图与评分分解 [corp-calibration-decomposition](corp-calibration-decomposition.md)
   - 滚动样本外验证与反泄漏 [rolling-validation-anti-leakage](rolling-validation-anti-leakage.md)

---

## 六、学术原典脚注与物理页码原句锚点

[^giacomini_2006_cpa]: Giacomini & White (2006), *Tests of Conditional Predictive Ability*, *Econometrica* 74(6), pp. 1545–1578。PDF 第 9–14 页对应定理 1–4 与 §4。表格见[证据子卡](giacomini-2006-choe-2023-tables.md)。
[^choe_2023_eprocess]: Choe & Ramdas (2023), *Comparing Sequential Forecasters*, [arXiv:2110.00115v6](https://arxiv.org/abs/2110.00115v6)。PDF 第 7–18 页给出定义与定理，第 47–50 页给出附录 F 的两种扩展。表格见[证据子卡](giacomini-2006-choe-2023-tables.md)。
[^wheatcroft_2019_scoring]: Wheatcroft (2019), *Evaluating probabilistic forecasts of football matches: the case against the ranked probability score*, [arXiv:1908.08980v1](https://arxiv.org/abs/1908.08980v1)，PDF 第 1、6–7 页。
