---
type: Concept
title: 市场先验贝叶斯更新、随时有效混合 e-进程与指数遗忘 CUSUM 漂移体检
description: 说明在 sports-math MCP (v1.3.0) 与 post-review 中落地的确定性市场先验共轭 Beta 后验、Grünwald/Choe-Ramdas 随时有效检验及 Page-CUSUM 战法老化预警边界（依据公开文献与本仓已有精算卡建立，替代固定 5 场/70% 硬门槛）。
tags:
  - bayesian-updating
  - beta-binomial
  - e-process
  - safe-testing
  - page-cusum
  - concept-drift
status: stable
generated:
  by: "antigravity/ce-work"
  at: "2026-11-26T10:15:00Z"
sources:
  - id: choe_2023_eprocess
    resource: https://arxiv.org/abs/2110.00115v6
    title: "Choe & Ramdas (2023) — Comparing Sequential Forecasters (Operations Research / arXiv:2110.00115v6)"
    x-authors: "Yo Joong Choe & Aaditya Ramdas"
    year: 2023
  - id: grunwald_2024_safe_testing
    resource: https://arxiv.org/abs/1906.07801
    title: "Grünwald, de Heide & Koolen (2024) — Safe Testing (JRSS-B; arXiv:1906.07801)"
    x-authors: "Peter Grünwald, Rianne de Heide & Wouter M. Koolen"
    year: 2024
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Macrì-Demartino, Egidi & Torelli (2025) — Bayesian weighted discrete-time dynamic models for association football prediction (arXiv:2508.05891)"
    x-authors: "Roberto Macrì-Demartino, Leonardo Egidi & Nicola Torelli"
    year: 2025
not:
  - term: 在胜平负赛后评估或单场推演中引入汤普森采样（Thompson Sampling）或随机探索抽签
    why: 足球赛果在开赛后对所有候选假设与方向均完整公开（全信息反馈），不存在必须靠随机牺牲准确率来换取未知臂奖励的部分反馈困境；随机抽签会破坏契约卡与零 Shell 验签的可复现性。
    instead: "采用纯确定性市场先验 Beta 后验与随时有效混合 e-进程，按市场赔率难度客观评估真实超额 Alpha。"
  - term: 在赛前推演阶段直接拿历史战法后验胜率叠加或覆盖平博 OO-EPC 基准概率（Double Counting）
    why: 公开战绩与常见市场信号大多已被尖锐收盘赔率消化，赛前强行叠加人工或历史胜率修正会引发重复计价与偏差放大。
    instead: "将自动化贝叶斯更新严格限定在 post-review 赛后体检、待验证晋升筛选与老化预警视图中，赛前推演零入侵。"
  - term: 以 [随机异常 Noise] 借口跳过赛前定向失手入账 bayesian_tracker.jsonl
    why: 仅把命中留账而事后剔除失手会制造严重的幸存者偏差，导致 Beta 后验与 e_pos 虚高、掩盖真实漂移。
    instead: "Noise 仅阻断单场应激改规，所有满足 cutoff_time < kickoff_at 的赛前正式定向失手必须无偏全量入账。"
  - term: 由贝叶斯或 CUSUM 报警自动改写 playbooks/*.md 正文、删除旧规则或增设死阈值
    why: 算法统计检验负责量化证据与亮灯预警，但无法分辨假正例、联赛结构切换或盘口前提边界；未经人类/因果审计的自动改写违背双态权限与 Aiyer 结果偏见防火墙。
    instead: "PROMOTE_RECOMMENDED / DRIFT_ALERT 仅作维护建议信号，必须经因果审计后按 OKF 流程单点修订。"
---

# 市场先验贝叶斯更新、随时有效混合 e-进程与指数遗忘 CUSUM 漂移体检

> **诚实证据声明**：本卡引用的 `Choe & Ramdas (2023)` 与 `Macrì 等 (2025)` 已在本仓兄弟卡片核验原文；`Grünwald, de Heide & Koolen (2024)` Safe Testing 及非平稳遗忘 Beta 框架依据公开学术元数据与本仓既有序贯评估脉络整理，**尚未另行下载该篇 PDF 原件作逐页引用核验**；本卡不写入虚假 `verified[]`，亦不修改既有 26 篇逐页核验总矩阵（[nineteen-papers-execution-matrix](nineteen-papers-execution-matrix.md)）。

## 一、核心理念与四层统计机制

传统固定硬门槛（“满 5 场且 $\ge 70\%$”）存在三项结构性失真：**忽略赔率基准难度**（1.30 低赔 4/5 并无超额信息）、**逐日偷看膨胀 I 类错误**、以及**转正战法缺少持续老化雷达**。本系统通过 `sports-math` MCP 工具 `bayesian_record_outcomes` 与 `bayesian_health_report` 在零随机、纯标准库下构建四层联动机制：

1. **市场锚定弱先验共轭 Beta 更新（`M_0 = 4.0`）**：对按时间顺序入账且基准概率 $p_{0,i}\in[0.02, 0.98]$ 的定向样本 $y_i\in\{0,1\}$，令平均市场基准 $\bar{p}_0=\frac{1}{n}\sum p_{0,i}$，构建先验与后验 $\alpha_{\text{full}}=M_0\bar{p}_0+\sum y_i$、$\beta_{\text{full}}=M_0(1-\bar{p}_0)+\sum(1-y_i)$；由 `math.lgamma` + Lentz 连分式精确求值正则化不完全贝塔函数 $I_{\bar{p}_0}(\alpha,\beta)$，直接输出后验均值、90% 可信区间与跑赢市场后验概率 $P(\theta > \bar{p}_0)=1 - I_{\bar{p}_0}(\alpha,\beta)$。
2. **随时有效异质基准混合博彩 e-进程（Grünwald 等 2024；Choe & Ramdas 2023）**：针对每场不同赔率难度 $p_{0,i}$，在固定凯利网格 $\Lambda=(0.10, 0.20, 0.35, 0.50)$ 上采用均匀 `1/4` 混合权重构造非负超鞅财富过程：
   $$E_t^+ = \frac{1}{4}\sum_{\lambda\in\Lambda}\prod_{i=1}^t\left(1+\lambda\frac{y_i-p_{0,i}}{p_{0,i}}\right),\qquad E_t^- = \frac{1}{4}\sum_{\lambda\in\Lambda}\prod_{i=1}^t\left(1-\lambda\frac{y_i-p_{0,i}}{1-p_{0,i}}\right).$$
   因 $1+\lambda(y_i-p_{0,i})/p_{0,i}\ge 1-\lambda>0$ 且 $1-\lambda(y_i-p_{0,i})/(1-p_{0,i})\ge 1-\lambda>0$，分别在零假设 $H_0^+: \mathbb{E}[y_i\mid\mathcal{F}_{i-1}]\le p_{0,i}$ 与 $H_0^-: \mathbb{E}[y_i\mid\mathcal{F}_{i-1}]\ge p_{0,i}$ 下构成精确检验超鞅，支持每日复盘随时查看而不膨胀误报率（Ville 不等式 $\Pr_{H_0^+}(\exists t: E_t^+\ge 1/\alpha)\le\alpha$；`E_pos >= 20.0` 对应 $\alpha=0.05$ 严格阈值，`E_pos >= 5.0` 作轻量探索筛查信号）。[^choe_2023_eprocess][^grunwald_2024_safe_testing]
3. **指数遗忘 Beta（$\gamma = 0.95$）与重置型 Page-CUSUM 漂移检测**：借鉴动态时变收缩思想（Macrì 等 2025），对既核稳定实体同时维护指数衰减有效样本 $N_{\text{dec}}=\sum \gamma^{n-i}$ 与加权后验，并配对自 `1.0` 重置的反向 Page-CUSUM：
   $$R_t^-(\lambda)=\max\left(1.0,\, R_{t-1}^-(\lambda)\left(1-\lambda\frac{y_t-p_{0,t}}{1-p_{0,t}}\right)\right),\qquad D_t^- = \frac{1}{4}\sum_{\lambda\in\Lambda} R_t^-(\lambda),$$
   使过去累积的高连胜垫层不会掩盖近期庄家反制造成的系统性失灵。[^macri_2025_dynamic]
4. **纯 1X2 口径边界与诚实冷启动**：`wiki_hits[].direction` 仅对纯 1X2 方向（`主胜`/`平`/`客胜`）自动映射 OO-EPC `p_baseline`；亚盘 `受让不败` / `让球方` 及降信心标记不混用 1X2 双选概率；既有 `H1–H7` 无逐场结构化卡密期的历史计数仅作冷启动信息备注保留，不倒推捏造历史基准。

## 二、生命周期状态流转口径（唯一引用 `01-论文与庄家复盘.md` 步骤 4.6）

| 实体类型 | 状态 | 判定核心 | 后续人工/因果审计动作 |
| :--- | :--- | :--- | :--- |
| `draft`（`H1–H7`） | `COLLECTING` | `n_obs < 5` 或未满足下方阈值 | 继续样本外前瞻收集 |
| `draft`（`H1–H7`） | `PROMOTE_RECOMMENDED` / `STRONG_EVIDENCE` | `n_obs >= 5` 且 `p_beat_market >= 0.90` 且 `e_pos >= 5.0`（`>= 20.0` 强证据） | 过因果审计后并入 `playbooks/`，记 `wiki/log.md` |
| `draft`（`H1–H7`） | `DEPRECATE_RECOMMENDED` | `n_obs >= 5` 且 `p_below_market >= 0.85` 且 `e_neg >= 5.0` | 标 `deprecated` 移出活跃池并记原因 |
| `draft`（`H1–H7`） | `STALE_REVIEW` | `as_of >= stale_after` 且仍处于 `COLLECTING` | 进入时效复核，不自动删除 |
| `playbook` / `feature` / `portfolio` | `HEALTHY` / `DRIFT_WATCH` / `DRIFT_ALERT` | 监控 `decayed_n_eff`、`decayed_p_below_market`（`>=0.80`/`0.90`）与 `cusum_drift_e`（`>=5.0`/`8.0`） | 触发复核是否 `Gap-3` 越界并 `Enrich not:` |

## 三、关联路由与学术脚注

- 序贯检验原典与置信序列：[regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md)
- 共形不确定性集合与 Venn-Abers 边界：[conformal-prediction-and-venn-abers](conformal-prediction-and-venn-abers.md)
- 贝叶斯时间加权动态攻防模型：[lineup-bayesian-dynamics](../features/lineup-bayesian-dynamics.md)

[^choe_2023_eprocess]: Choe, Y. J., & Ramdas, A. (2023). *Comparing Sequential Forecasters*. Operations Research / [arXiv:2110.00115v6](https://arxiv.org/abs/2110.00115v6).
[^grunwald_2024_safe_testing]: Grünwald, P., de Heide, R., & Koolen, W. M. (2024). *Safe Testing*. Journal of the Royal Statistical Society Series B / [arXiv:1906.07801](https://arxiv.org/abs/1906.07801)（公开元数据）。
[^macri_2025_dynamic]: Macrì-Demartino, R., Egidi, L., & Torelli, N. (2025). *Bayesian weighted discrete-time dynamic models for association football prediction*. [arXiv:2508.05891](https://arxiv.org/abs/2508.05891).
