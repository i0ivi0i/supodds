---
type: Concept
title: 共形预测（LAC / Mondrian / ACI）与 Inductive Venn-Abers 多概率校准边界
description: 收录 Sadinle et al. (2019) LAC、Romano et al. (2020) APS/RAPS、Vovk (2005) Mondrian、Gibbs & Candès (2021) ACI 与 Vovk & Petej (2014) Venn-Abers 在足球 1X2 三分类不确定性量化与本仓实证边界。
tags:
  - conformal-prediction
  - lac-prediction-set
  - mondrian-conformal
  - adaptive-conformal-inference
  - venn-abers
  - pav-isotonic
status: stable
generated:
  by: "antigravity/ce-work"
  at: "2026-11-29T02:56:00Z"
sources:
  - id: sadinle_2019_lac
    resource: https://doi.org/10.1080/01621459.2017.1395341
    title: "Sadinle, Lei & Wasserman (2019) — Least Ambiguous Set-Valued Classifiers with Bounded Error Levels (JASA 114(525), pp. 223–234; arXiv:1609.00451)"
    x-authors: "Mauricio Sadinle, Jing Lei & Larry Wasserman"
    year: 2019
  - id: romano_2020_aps
    resource: https://arxiv.org/abs/2006.02544
    title: "Romano, Sesia & Candès (2020) — Classification with Valid and Adaptive Coverage (NeurIPS 2020; arXiv:2006.02544)"
    x-authors: "Yaniv Romano, Matteo Sesia & Emmanuel J. Candès"
    year: 2020
  - id: vovk_2005_alrw
    resource: https://doi.org/10.1007/b106715
    title: "Vovk, Gammerman & Shafer (2005) — Algorithmic Learning in a Random World (Springer; Mondrian & Conformal Prediction)"
    x-authors: "Vladimir Vovk, Alex Gammerman & Glenn Shafer"
    year: 2005
  - id: gibbs_2021_aci
    resource: https://arxiv.org/abs/2106.00170
    title: "Gibbs & Candès (2021) — Adaptive Conformal Inference Under Distribution Shift (NeurIPS 2021; arXiv:2106.00170)"
    x-authors: "Isaac Gibbs & Emmanuel J. Candès"
    year: 2021
  - id: vovk_2014_venn_abers
    resource: https://arxiv.org/abs/1211.0025
    title: "Vovk & Petej (2014) — Venn-Abers Predictors (UAI 2014; arXiv:1211.0025)"
    x-authors: "Vladimir Vovk & Ivan Petej"
    year: 2014
not:
  - term: 【论文边界】在 K=3 足球胜平负三分类中直接采用无随机化的确定性 APS 作为主集合构造器
    why: APS 累积排序概率机制在高类别数场景有效，但在 K=3 时对轻微分散的比赛（如强弱差不悬殊时）累积和极易跨越分位阈值；本仓实测确定性 APS 在 α=0.20 下几乎全数退化为全包废集合（失去单胆/双选/高熵分辨力），而引入随机 U(0,1) 平滑则会破坏契约卡与零 Shell 验签的确定性可复现要求。
    instead: "统一选用确定性 LAC（非一致性分数 s=1-p_y）作为 supodds-mcp MCP 主核输出 |C|=1/2/3 不确定性分级，确保完全可复现与有效分化。"
  - term: 【论文边界】忽略类别条件不平衡，仅看边际 LAC 覆盖率就认定平局概率可信或自动踢出平局
    why: Vovk (2005) Mondrian 框架指出边际覆盖保证 ∑ P(Y∈C) ≥ 1-α 并不等价于类别条件覆盖 P(Y∈C | Y=k) ≥ 1-α；本仓早期实测显示纯边际 LAC 主胜与客胜覆盖充足但平局存在系统性欠覆盖倾向。
    instead: "在 conformal_predict_1x2 中并行计算 Mondrian 类别覆盖率与单侧二项得分检验 z_D = (Cov(D) - (1-α_t)) / sqrt((1-α_t)α_t / n_D)，当平局样本数达标且 z_D <= -1.6449（单侧 α=0.05，零魔数）时触发 draw_under_coverage_alert，驱动推演第 9 步开展冷平三端复核。"
  - term: 【本地策略】将共形预测集合 C(X) 或 Venn-Abers 区间当作胜负方向预测或一票否决死阈值
    why: 共形预测提供的是基于历史去水概率分布的有限样本覆盖保证与认知不确定性度量，不感知亚盘退水、临盘洗盘或主副盘背离等做市博弈结构；且三端 1-vs-rest Venn-Abers 各自保序求解，区间端不强制加和为 1.0。
    instead: "严格执行单向非对称认知约束：仅用 |C|=3 与无参数 Venn-Abers 全对手区间重叠（top1_lo_vs_other_max_hi_overlap == true）约束赛前信心封顶「中」与稳健/次稳对冲 2 串 1 排除（不缩减 8 列表 N 场全量交付）；反之 venn_abers_overlap == false（尤其在 |C|=3 高熵盘或 n_cal < 150 的 1D PAV 粗阶梯坪区下）严禁反向充当“单边校准占优”的正面证据锁死 1X2 首选；胜负首选/次选仍由庄家三端对质决定。"
---

# 共形预测（LAC / Mondrian / ACI）与 Inductive Venn-Abers 多概率校准边界

> **诚实证据声明**：本卡收录之共形预测理论与方法定义依据公开 arXiv/DOI 学术元数据及与本仓同源的 PAV/序贯验证框架建立，**尚未下载本地 PDF 原件进行逐页物理页码与英文原句核验**；本卡不写入虚假 `verified[]`，亦不改动既有 26 篇逐页核验学术总矩阵（[nineteen-papers-execution-matrix](nineteen-papers-execution-matrix.md)）。

## 一、核心理念与四大互补组件

在足球胜平负（1X2，$K=3$）推演中，OO-EPC 去水给出点概率向量 $\hat{\mathbf{p}}=(p_H, p_D, p_A)$，但点概率本身不回答两件事：**① 当前历史分布下需要几个选项才能稳守目标覆盖率 $1-\alpha$？② 联赛/杯赛分布漂移时信心是否正在失真？** 本系统以 `supodds-mcp` MCP 工具 `conformal_predict_1x2` 与 `conformal_record_outcomes` 将四大正交机制串联：

1. **LAC 最小模糊集（Sadinle et al., 2019）**：定义非一致性分数 $s_i = 1 - \hat{p}_{i,y_i}$，对严格因果历史窗内近 $W$ 场计算有限样本分位数 $\hat{q}=\text{sorted}[\min(n-1,\lceil(n+1)(1-\alpha_t)\rceil-1)]$，输出确定性集合 $C(X)=\{k\in\{H,D,A\}: 1-\hat{p}_k\le\hat{q}\}$（空集兜底取 $\arg\max_k \hat{p}_k$）。其分级直接服务决策流：`|C|=1`（`HIGH_CONVICTION`）、`|C|=2`（`DUAL_NEEDED`）、`|C|=3`（`HIGH_ENTROPY_NO_PARLAY`）。[^sadinle_2019_lac]
2. **为何弃用 APS 而取 LAC（Romano et al., 2020 边界）**：APS 按降序累加概率直到超过 $\hat{q}$，理论适配高类别数任务；但在 $K=3$ 足球三分类中，确定性 APS 无随机平滑时绝大多数场次集合大小退化为 $3$，失去不确定性区分能力；若加随机化则会违背本仓契约卡可复现验签原则。[^romano_2020_aps]
3. **Mondrian 类别条件平局监控（Vovk et al., 2005）**：边际覆盖率不保证小类（平局）覆盖达标。本系统在不改变边际 LAC 集合的前提下，于平局校准样本达到最小统计窗（`n_D >= 15`）时计算单侧二项正态近似得分 $z_D = (\widehat{\text{Cov}}(D) - p_0) / \sqrt{p_0(1-p_0)/n_D}$（$p_0 = 1 - \alpha_t$）；当 `z_D <= -1.6449`（标准单侧 $\alpha = 0.05$ 临界值）时触发 `draw_under_coverage_alert` 并透出 `draw_under_coverage_z`，强制在推演第 9 步执行冷平三端复核（随 $1/\sqrt{n_D}$ 自适应收敛，不设固定魔数偏置，仅作预警而非硬推平）。[^vovk_2005_alrw]
4. **ACI 在线自适应步长（Gibbs & Candès, 2021）**：足球赛程非平稳且跨联赛切换频繁，可交换性假设在连冷或赛制切换时短暂失效。赛后复盘按时间因果顺序通过 `conformal_record_outcomes` 执行一步 feedback 更新 $\alpha_{t+1}=\text{clip}(\alpha_t+\gamma(\alpha_{\text{target}}-\text{err}_t), 0.10, 0.40)$（其中下限 `0.10` 防连冷锁死全盘进入 `|C|=3`），与本仓 [regime-drift-cpa-eprocess](regime-drift-cpa-eprocess.md) 的序贯风险控制一脉相承。[^gibbs_2021_aci]

---

## 二、Inductive Venn-Abers 与本仓 PAV 保序底座的耦合

Vovk & Petej (2014) 提出的 Venn-Abers 预测器对二元分类评分运行 **Pool Adjacent Violators（PAV）保序回归**，这与本仓 [corp-calibration-decomposition](corp-calibration-decomposition.md)（Dimitriadis et al., 2021 CORP）使用完全相同的数学底座：[^vovk_2014_venn_abers]

- 对每个类别 $k\in\{H,D,A\}$，在严格早于当前截断时点 `cutoff_time - 3h` 的 $n_{\text{cal}}\ge 50$ 条因果历史点上分别假设测试点标签 $y^*\in\{0,1\}$ 拟合一次 1D PAV，并以 Laplace $m=1$ 平滑（$(\sum y + 1)/(n_{\text{blk}}+2)$）确保校准区间 $[p_{\text{low}}, p_{\text{high}}]$ 严格落在开区间 $(0,1)$。
- 区间宽度 $p_{\text{high}}-p_{\text{low}}$ 度量当前预测的认知不确定性（Epistemic Uncertainty）；需注意 1-vs-rest 三端各自独立保序求解，三端区间中点不强制加和为 $1.0$，且原始排序第 3 项的校准上界 $p_{\text{high}}(\text{top3})$ 在实盘中可能高于第 2 项。
- **无参数全对手保序占优检验（`top1_lo_vs_other_max_hi_overlap`）与次选保序支配诊断（`runner_up_*`）**：不设任何拍脑袋宽度魔数，先检验领先项校准下界是否严格高于其余两项的最高校准上界：$p_{\text{low}}(\text{top1}) \le \max_{c\ne\text{top1}} p_{\text{high}}(c)$；一旦重叠为 `true`（卡内透出为 `venn_abers_overlap: true`），表明保序校准尚未确立单边优势，赛前信心封顶「中」且禁入「稳健 2 串 1」与「次稳对冲 2 串 1」。同时对非 `top1` 的两个次选候选按校准中点排序，无参数透出 `runner_up_class`、`runner_up_strict_dominance`（$p_{\text{low}}(\text{runner\_up}) > p_{\text{high}}(\text{third})$）、`runner_up_overlap` 与 `runner_up_vs_raw_second_reversal`（是否与原始 OO-EPC 第 2 名发生校准翻转）。当 `runner_up_class == "D"` 且 `runner_up_vs_raw_second_reversal == true`（尤其伴随 `runner_up_strict_dominance == true`）时，**严禁仅凭原始未校准 LAC 集合（如 `[H, A]`）机械抄录次选而跳过平局**，必须在第 9 步执行平局 vs 受让胜跨盘对质（仍仅作提示信号而非硬否决）。反之，在中等校准样本期（`50 <= n_cal < 150`），1D PAV 会将较宽的原始概率段池化入同一粗阶梯坪区（例如 `47%~58%` 映射至同一 `[p_low, p_high]`），故 **`venn_abers_overlap: false`（尤其伴随 `HIGH_ENTROPY_NO_PARLAY` `|C|=3` 时）绝不构成锁死热门首选的正面数学背书**，亦不充当 1X2 方向一票否决死阈值（深盘早盘价格发现盲区由 `[⚡领先盘背离]` 协同守卫）。

---

## 三、严守因果隔离与工程护栏

1. **零未来函数过滤**：`conformal_predict_1x2` 必须显式接收带时区 `cutoff_time`（或 `cutoff_sales_date`），仅截取 `kickoff_at <= cutoff_time - 3h` 的已完场正式赛前记录，并彻底剔除 `known_answer_replay=true` 事后重演场。
2. **小样本诚实降级**：有效因果样本 `n_cal < 20` 时必须返回 `status: "insufficient_calibration"` 且 `set_size: null`（账本前 19 条亦标 `covered_lac: null` 且不更新 `alpha_t`），严禁凑数。
3. **上下文零膨胀**：大模型推演严格禁止直接读取 `data/conformal_calibration.jsonl` 全文，只传工作区绝对路径与单场概率由 `supodds-mcp` MCP 在内存中计算后返回 `< 0.5 KB` 紧凑 JSON；本卡归属赛前 `0` 读层（仅随按需诊断与赛后 `post-review` 查阅）。

---

## 四、参考文献（公开学术元数据 URI）

[^sadinle_2019_lac]: Mauricio Sadinle, Jing Lei & Larry Wasserman (2019). *Least Ambiguous Set-Valued Classifiers with Bounded Error Levels*. JASA, 114(525), 223–234. `https://doi.org/10.1080/01621459.2017.1395341` / `https://arxiv.org/abs/1609.00451`.
[^romano_2020_aps]: Yaniv Romano, Matteo Sesia & Emmanuel J. Candès (2020). *Classification with Valid and Adaptive Coverage*. NeurIPS 2020. `https://arxiv.org/abs/2006.02544`.
[^vovk_2005_alrw]: Vladimir Vovk, Alex Gammerman & Glenn Shafer (2005). *Algorithmic Learning in a Random World*. Springer. `https://doi.org/10.1007/b106715`.
[^gibbs_2021_aci]: Isaac Gibbs & Emmanuel J. Candès (2021). *Adaptive Conformal Inference Under Distribution Shift*. NeurIPS 2021. `https://arxiv.org/abs/2106.00170`.
[^vovk_2014_venn_abers]: Vladimir Vovk & Ivan Petej (2014). *Venn-Abers Predictors*. UAI 2014. `https://arxiv.org/abs/1211.0025`.
