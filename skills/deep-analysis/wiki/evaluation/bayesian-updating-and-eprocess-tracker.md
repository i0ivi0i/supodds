---
type: Concept
title: 市场先验贝叶斯更新、随时有效混合 e-进程、指数遗忘 CUSUM 与 12 桶语境分层探索
description: 说明在 supodds-mcp MCP (v1.5.0) 与 deep-analysis / post-review 中落地的市场先验共轭 Beta 后验、12 桶语境 logit 单重收缩分层、冷桶调用方主席保护与多冲突残差探索路由（SHA-256 确定性种子 CTS 默认与 Bayes-UCB 兼容）、Grünwald/Choe-Ramdas 随时有效检验及 Page-CUSUM 战法老化预警边界。
tags:
  - bayesian-updating
  - beta-binomial
  - e-process
  - safe-testing
  - page-cusum
  - concept-drift
  - contextual-bandit
status: stable
generated:
  by: "antigravity/ce-work"
  at: "2026-11-28T05:35:00Z"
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
  - id: russo_2018_ts
    resource: https://arxiv.org/abs/1707.02038
    title: "Russo, Van Roy, Kazerouni, Osband & Wen (2018) — A Tutorial on Thompson Sampling (Foundations and Trends in Machine Learning)"
    x-authors: "Daniel J. Russo, Benjamin Van Roy, Abbas Kazerouni, Ian Osband & Zheng Wen"
    year: 2018
  - id: kaufmann_2012_bayes_ucb
    resource: https://proceedings.mlr.press/v22/kaufmann12.html
    title: "Kaufmann, Cappé & Garivier (2012) — On Bayesian Upper Confidence Bounds for Bandit Problems (AISTATS)"
    x-authors: "Emilie Kaufmann, Olivier Cappé & Aurélien Garivier"
    year: 2012
  - id: hong_2022_hierarchical
    resource: https://proceedings.mlr.press/v151/hong22c.html
    title: "Hong, Kveton, Zaheer & Ghavamzadeh (2022) — Hierarchical Bayesian Bandits (AISTATS)"
    x-authors: "Joey Hong, Branislav Kveton, Manzil Zaheer & Mohammad Ghavamzadeh"
    year: 2022
not:
  - term: 在终局 1X2 胜平负裁决、推荐主/次选或赛后 e-进程评分中引入无种子随机抽签
    why: 终局 1X2 结论若掺入无种子随机性会破坏契约卡可复现性与零 Shell 验签；且足球赛后提供完整公开赛果，不需在主结论上随机牺牲准确率。
    instead: "终局 1X2 裁决保持 100% 确定性；在 wiki_scan.matched >= 3 的多树冲突局默认通过带 SHA-256 确定性种子（seed_key=matchId）的 contextual_ts（兼容 Bayes-UCB）为次/对立挑战席（residual_seat）执行受控探索排座，同时在冷桶（非 DRIFT_ALERT 候选 max(n_context) < 3）保护调用方盘赔首位主树不被跨桶全局高频样本覆盖。"
  - term: 在赛前推演阶段直接拿历史战法后验胜率叠加或覆盖平博 OO-EPC 基准概率（Double Counting）
    why: 公开战绩与常见市场信号大多已被尖锐收盘赔率消化，赛前强行叠加历史胜率修正概率会引发重复计价与偏差放大。
    instead: "绝不拿历史胜率修正 OO-EPC 1X2 概率；仅允许在 post-review 赛后全信息体检与 wiki_scan.matched >= 3 多冲突局中调用 bayesian_select_playbooks 作主/次/影子战法树排座参考。"
  - term: 以 [随机异常 Noise] 借口跳过赛前定向失手入账 bayesian_tracker.jsonl
    why: 仅把命中留账而事后剔除失手会制造严重的幸存者偏差，导致 Beta 后验与 e_pos 虚高、掩盖真实漂移。
    instead: "Noise 仅阻断单场应激改规，所有满足 cutoff_time < kickoff_at 的赛前正式定向失手与冻结 shadow 候选均须无偏全量入账。"
  - term: 由贝叶斯或 CUSUM 报警自动改写 playbooks/*.md 正文、删除旧规则或增设死阈值
    why: 算法统计检验负责量化证据与亮灯预警，但无法分辨假正例、联赛结构切换或盘口前提边界；未经人类/因果审计的自动改写违背双态权限与 Aiyer 结果偏见防火墙。
    instead: "PROMOTE_RECOMMENDED / DRIFT_ALERT 仅作维护建议信号，必须经因果审计后按 OKF 流程单点修订。"
---

# 市场先验贝叶斯更新、随时有效混合 e-进程、指数遗忘 CUSUM 与 12 桶语境分层探索

> **诚实证据声明**：本卡引用的 `Choe & Ramdas (2023)` 与 `Macrì 等 (2025)` 已在本仓兄弟卡片核验原文；`Grünwald, de Heide & Koolen (2024)` Safe Testing、`Russo 等 (2018)` 汤普森采样、`Kaufmann 等 (2012)` Bayes-UCB 及 `Hong 等 (2022)` 分层贝叶斯 Bandit 均仅依据公开学术元数据与本仓既有序贯评估框架整理，**尚未另行下载上述 PDF 原件作逐页引用核验**；本卡不写入虚假 `verified[]`，亦不修改既有 26 篇逐页核验总矩阵（[nineteen-papers-execution-matrix](nineteen-papers-execution-matrix.md)）。

## 一、核心理念与五层统计机制

传统固定硬门槛（“满 5 场且 $\ge 70\%$”）存在三项结构性失真：**忽略赔率基准难度**（1.30 低赔 4/5 并无超额信息）、**逐日偷看膨胀 I 类错误**、以及**转正战法缺少持续老化雷达**。本系统通过 `supodds-mcp` MCP 工具（`bayesian_record_outcomes`、`bayesian_health_report`、`bayesian_select_playbooks`）在零随机（或确定性 SHA-256 种子）、纯标准库下构建五层联动机制：

1. **市场锚定弱先验共轭 Beta 更新（`M_0 = 4.0`）**：对按时间顺序入账且基准概率 $p_{0,i}\in[0.02, 0.98]$ 的定向样本 $y_i\in\{0,1\}$，令平均市场基准 $\bar{p}_0=\frac{1}{n}\sum p_{0,i}$，构建先验与后验 $\alpha_{\text{full}}=M_0\bar{p}_0+\sum y_i$、$\beta_{\text{full}}=M_0(1-\bar{p}_0)+\sum(1-y_i)$；由 `math.lgamma` + Lentz 连分式精确求值正则化不完全贝塔函数 $I_{\bar{p}_0}(\alpha,\beta)$，直接输出后验均值、90% 可信区间与跑赢市场后验概率 $P(\theta > \bar{p}_0)=1 - I_{\bar{p}_0}(\alpha,\beta)$。
2. **随时有效异质基准混合博彩 e-进程（Grünwald 等 2024；Choe & Ramdas 2023）**：针对每场不同赔率难度 $p_{0,i}$，在固定凯利网格 $\Lambda=(0.10, 0.20, 0.35, 0.50)$ 上采用均匀 `1/4` 混合权重构造非负超鞅财富过程：
   $$E_t^+ = \frac{1}{4}\sum_{\lambda\in\Lambda}\prod_{i=1}^t\left(1+\lambda\frac{y_i-p_{0,i}}{p_{0,i}}\right),\qquad E_t^- = \frac{1}{4}\sum_{\lambda\in\Lambda}\prod_{i=1}^t\left(1-\lambda\frac{y_i-p_{0,i}}{1-p_{0,i}}\right).$$
   因 $1+\lambda(y_i-p_{0,i})/p_{0,i}\ge 1-\lambda>0$ 且 $1-\lambda(y_i-p_{0,i})/(1-p_{0,i})\ge 1-\lambda>0$，分别在零假设 $H_0^+: \mathbb{E}[y_i\mid\mathcal{F}_{i-1}]\le p_{0,i}$ 与 $H_0^-: \mathbb{E}[y_i\mid\mathcal{F}_{i-1}]\ge p_{0,i}$ 下构成精确检验超鞅，支持每日复盘随时查看而不膨胀误报率（Ville 不等式 $\Pr_{H_0^+}(\exists t: E_t^+\ge 1/\alpha)\le\alpha$；`E_pos >= 20.0` 对应 $\alpha=0.05$ 严格阈值，`E_pos >= 5.0` 作轻量探索筛查信号）。[^choe_2023_eprocess][^grunwald_2024_safe_testing]
3. **指数遗忘 Beta（$\gamma = 0.95$）与重置型 Page-CUSUM 漂移检测**：借鉴动态时变收缩思想（Macrì 等 2025），对既核稳定实体同时维护指数衰减有效样本 $N_{\text{dec}}=\sum \gamma^{n-i}$ 与加权后验，并配对自 `1.0` 重置的反向 Page-CUSUM：
   $$R_t^-(\lambda)=\max\left(1.0,\, R_{t-1}^-(\lambda)\left(1-\lambda\frac{y_t-p_{0,t}}{1-p_{0,t}}\right)\right),\qquad D_t^- = \frac{1}{4}\sum_{\lambda\in\Lambda} R_t^-(\lambda),$$
   使过去累积的高连胜垫层不会掩盖近期庄家反制造成的系统性失灵。[^macri_2025_dynamic]
4. **纯 1X2 单/双选口径边界、草稿纯影子收集与诚实冷启动**：`wiki_hits[].direction` 与赛前冻结 `wiki_scan.shadow_candidates[]` 支持对纯 1X2 单选（`主胜`/`平`/`客胜`）及 1X2 双选（`主不败` 按 $\pi_H+\pi_D$、`客不败` 按 $\pi_A+\pi_D$，自举聚合上限封顶 `1.0 - 1e-6` 后经基准夹逼）自动映射 OO-EPC `p_baseline`（写入 `observation_role`: `primary | residual | shadow`）；`wiki_scan.shadow_candidates[]` 同步接纳两类记录——① `matched >= 3` 时未采纳的纯 1X2 `playbooks/*.md` 候选，② 任意场次命中 `wiki/index.md#四` 显式 1X2 验收型草稿（`H1/H3/H4/H5/H6`）的 `{page: "H<k>", direction}` 纯影子追踪条目（绝不传入 `bayesian_select_playbooks.candidate_ids`，亦由 `sync_day_ledgers` 自动按 `observation_role: "shadow"` 无偏入账）；纯亚盘型草稿（`H2/H7`）与纯亚盘方向 `受让不败`/`让球方` 及 `仅降信心` 严格跳过 1X2 自动累算（实盘入账遇非空不支持方向返回 `UNSUPPORTED_DIRECTION` 结构化跳过）；既有 `H1–H7` 无逐场结构化卡密期的历史计数仅作冷启动信息备注保留，不倒推捏造历史基准。
5. **12 桶语境留一平滑 logit 收缩分层、草稿双席隔离与紧凑体检（v1.5+）**：将每场规范化至 `4×3 = 12` 个语境桶 `context_bucket = "{league_tier}:{ah_tier}"`（`top5 | continental_cup | national_team | other_domestic` × `even_shallow (<0.75) | mid (0.75–1.0) | deep (>=1.25)`）。为彻底消除单条样本双重计分与 `0/1 → 0.02` logit 过罚悬崖，跨桶迁移严格采用**留当前桶外（leave-context-out）共轭平滑 logit 偏移**（Hong 等 2022）：令桶外样本 $n_{\text{other}}=n_{\text{global}}-n_c$、$s_{\text{other}}=s_{\text{global}}-s_c$ 及桶外均值基准 $g_{\text{other}}$，仅当 $n_{\text{other}}>0$ 时先作共轭平滑 $\tilde{p}_{\text{other}}=(s_{\text{other}}+M_0 g_{\text{other}})/(n_{\text{other}}+M_0)$（`M_0=4.0`），再计算 $\delta_{\text{logit}}=\text{logit}(\tilde{p}_{\text{other}})-\text{logit}(g_{\text{other}})$（$n_{\text{other}}=0$ 时 $\delta_{\text{logit}}=0$），语境先验中心 $\mu_{0,c} = \text{clip}(\sigma(\text{logit}(p_{0,c,\text{anchor}}) + \delta_{\text{logit}}), 0.02, 0.98)$，进而更新当前桶共轭后验 $\text{Beta}(M_{\text{ctx}}\mu_{0,c}+s_c,\, M_{\text{ctx}}(1-\mu_{0,c})+n_c-s_c)$（`M_ctx=4.0`）。在 `wiki_scan.matched >= 3` 的多冲突局，强制传入纯 `playbooks/*.md` 候选并在严格因果历史（`row.cutoff_time < row.kickoff_at` 且 `row.kickoff_at <= cutoff_time - 3h`）上运行 `bayesian_select_playbooks`：引擎层将 `entity_type == "draft"` 隔离出 `primary_seat` 与 `residual_seat`（当存在非草稿候选时）；当非 `DRIFT_ALERT` 候选在当前桶的最大观测数 `max(n_context) < 3`（`cold_bucket: true`）时，`primary_seat` 保留调用方按当场盘赔匹配度排序的首个非 `DRIFT_ALERT` 战法（防跨桶全局高频战法垄断稀疏桶主席），一旦桶内任一健康战法累积 `n_context >= 3`（暖桶），则切换由 `posterior_mean_c - p_0c_anchor` 扣减 `DRIFT_WATCH (-0.05)` / `DRIFT_ALERT (-0.15)` 惩罚稳健主导 `primary_seat`；`residual_seat` 优先排除 `DRIFT_ALERT`，Stage 2 默认启用 **SHA-256 确定性种子 Contextual Thompson Sampling**（`mode="contextual_ts"`，`seed_key="{matchId}"`，Russo 等 2018；保留 **Bayes-UCB 90% 分位超额** `beta_ppf(0.90, a_c, b_c) - p_0c_anchor` 兼容，Kaufmann 等 2012），同分按 `candidate_ids` 调用方顺序破平（`tie_break_policy: "caller_order"`），未采纳的纯 1X2 单/双选候选冻结为 `shadow` 并在赛后做全信息反事实更新。`bayesian_health_report` 默认 `include_contexts=False`，仅输出全局/`role_counts`/`context_counts`（`<=12` 桶），传显式 `context_bucket` 时自动展开该桶 `contexts` 下钻。[^russo_2018_ts][^kaufmann_2012_bayes_ucb][^hong_2022_hierarchical]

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
[^russo_2018_ts]: Russo, D. J., Van Roy, B., Kazerouni, A., Osband, I., & Wen, Z. (2018). *A Tutorial on Thompson Sampling*. Foundations and Trends in Machine Learning / [arXiv:1707.02038](https://arxiv.org/abs/1707.02038)（公开元数据）。
[^kaufmann_2012_bayes_ucb]: Kaufmann, E., Cappé, O., & Garivier, A. (2012). *On Bayesian Upper Confidence Bounds for Bandit Problems*. AISTATS / [PMLR v22](https://proceedings.mlr.press/v22/kaufmann12.html)（公开元数据）。
[^hong_2022_hierarchical]: Hong, J., Kveton, B., Zaheer, M., & Ghavamzadeh, M. (2022). *Hierarchical Bayesian Bandits*. AISTATS / [PMLR v151](https://proceedings.mlr.press/v151/hong22c.html)（公开元数据）。
