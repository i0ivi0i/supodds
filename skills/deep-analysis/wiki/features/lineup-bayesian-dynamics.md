---
type: Concept
title: 贝叶斯时间加权动态模型、连续尖峰厚板收缩与首发确认窗口定价
description: Macrì 等用攻防分期精度控制历史借力，本卡将这一模型与本地首发、伤停及盘赔时序核对分开。
tags:
  - bayesian-dynamic-model
  - spike-and-slab
  - time-weighting
  - lineup-confirmation
  - anti-injury-bait
  - negative-binomial
status: stable
generated:
  by: "codex/gpt-6.1-sol"
  at: "2026-11-22T09:26:40Z"
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: macri_2025_dynamic
    resource: https://arxiv.org/abs/2508.05891
    title: "Bayesian weighted discrete-time dynamic models for association football prediction (arXiv:2508.05891)"
    x-authors: "Roberto Macrì-Demartino, Leonardo Egidi & Nicola Torelli"
    year: 2025
    usage_count: 196
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 单凭公开伤停名单做散户式实力扣减或在临盘逆势设防时拿伤停给爆冷背锅
    why: 公开伤停可能已进入报价，跨流派的后续变化可以提供反证。
    instead: "【本地策略】记录消息首次可见时间、官方首发和对应盘赔快照，参考 [分层设防](../playbooks/tiered-defense-mismatch.md)。"
  - term: 对跨阶段攻防状态采用固定权重
    why: Macrì 等用随时期且随攻防类型变化的精度控制向前期状态收缩的程度。
    instead: "按所处阶段核对数据与市场信息，参考 [盘赔时序](odds-timeseries-dynamics.md)。"
  - term: 把精度混合先验当成阵容特征筛选结果
    why: 连续混合先验施加在攻防状态的跨期精度上。
    instead: "【本地策略】用独立的变化证据检验阵容假设，参考 [多机构共识](../playbooks/multi-book-consensus-collapse.md)。"
---

# 贝叶斯时间加权动态模型、连续尖峰厚板收缩与首发确认窗口定价

## 一、核心理念与做市商精算机理

### 1.1 分期攻防状态与自适应历史借力（Time-Weighted Dynamic Evolution）

Macrì Demartino、Egidi 与 Torelli 按半季建模。每期球队攻防能力以上一期为中心，估计分时期、分攻防的演化精度。精度高时更多借用上期信息，精度低时让本期数据有更大影响（PDF 第 6–9 页）。[^macri_2025_dynamic]

### 1.2 伤停不背锅律（Anti-Injury-Bait）的证据边界

**【本地策略】** 先登记消息首次公开时刻、实际首发、替补角色及各机构报价的物理时间。区分早已公开的伤停与公布首发后新增的信息。若市场与伤停叙事相反，继续核对亚盘、欧指与大小球，并记录支持、反证和筹码假设。Macrì 等的研究粒度是半季，未估计赛前小时窗口或球员伤停的因果效应。[^macri_2025_dynamic]
---

## 二、数学模型、定理与核心公式推导

### 2.1 六种进球与净胜球分布（Macrì 等 2025，PDF 第 2–6 页）

论文比较双变量泊松、对角膨胀双变量泊松、双独立泊松、负二项、Skellam、零膨胀 Skellam。对角膨胀增加相同比分状态的质量，零膨胀 Skellam 则增加净胜球为零的质量。球队攻防与主场优势进入进球强度的对数线性式。此处仅列论文比较对象；独立泊松在本系统自 2026-10-29 起暂停用于推演，见 [AGENTS.md](../../../../AGENTS.md)。[^macri_2025_dynamic]

### 2.2 连续尖峰厚板先验（Equations 8–11）

对球队 $i$、攻防类型 $k\in\{\mathrm{att},\mathrm{def}\}$、半季 $\tau\ge2$，论文式 (10) 设

$$\beta^k_{i,\tau}\mid\beta^k_{i,\tau-1},\phi_{k,\tau}\sim N(\beta^k_{i,\tau-1},1/\phi_{k,\tau}).$$

此处 $N(\mu,1/\phi)$ 的第二参数是方差；$\phi_{k,\tau}$ 按半季和攻防类型变化、各队共用，不是逐球员伤停系数。$\phi$ 越大，当前状态先验越集中于上期状态，历史借力越强；$\phi$ 趋近零时先验更分散，当前数据影响相对增大。首个时期 $\tau=1$ 无前期状态，论文另设 proper diffuse 初始化先验，不套用上述转移式。模型对每个半季的球队攻防状态施加零和约束 $\sum_i\beta^{\mathrm{att}}_{i,\tau}=\sum_i\beta^{\mathrm{def}}_{i,\tau}=0$，以保证可识别性（PDF 第 6–8 页，式（6）、（7）、（10））。[^macri_2025_dynamic]

式（11）的连续混合先验为

$$\phi_{k,\tau}\sim(1-\pi)\,\mathcal{N}_+(100,0.1)+\pi\,\mathcal{N}_+(0,5),\qquad \pi=0.99,$$

其中 $\mathcal{N}_+(\mu,\sigma)$ 表示下界截于零、位置参数为 $\mu$、标准差为 $\sigma$ 的正态分布。$\pi$ 是厚板成分的先验概率，故该研究设置为厚板 $0.99$、尖峰 $0.01$；这些超参数是论文应用设置，不是普适先验定律（PDF 第 8–9 页，式（11）及应用设置）。[^macri_2025_dynamic]

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

研究用德甲、英超、西甲 **2020/21–2024/25 五季**，每季拆成两个阶段，考察末轮、最后三轮和下半季（PDF 第 9 页）。[^macri_2025_dynamic]

### 表 3.2A：三联赛预测评估与收敛诊断

Tables 1–2 报告 Brier／ACP（PDF 第 12–13 页），Tables 3–4 报告 RPS／伪 R²（第 18 页），Tables 5–7 报告 MCMC 的 R̂ 与有效样本量（第 21–22 页）。原表没有阵容或盘口特征的后验包含概率。见 [原典证据表](../evaluation/macri-2025-tables.md)。[^macri_2025_dynamic]
---

## 四、定价应用与事后审计

### 4.1 赛前首发确认窗口 vs 伤停诱盘的四象限精算裁决矩阵

**【本地策略】** 以可信的阵容消息方向和跨市场变化方向设四个检查场景。按实际公布时间选窗口，门槛和时点均作为当场证据条件。

| 阵容信息 | 盘赔表现 | 复核动作 |
| --- | --- | --- |
| 新增利空 | 让球与去水概率反向加强 | 核对替补角色、对手阵容与多家同向证据。 |
| 新增利空 | 多家同步退档或升水 | 复核同盘位、同结果的独立佐证，记录替代解释。 |
| 已公开利空 | 盘口基本稳定 | 保留初盘已消化的假设，避免重复计价。 |
| 消息未确认或彼此冲突 | 机构分化 | 保留两种解释，写清可推翻当前判断的报价与阵容条件。 |

### 4.2 十步推演与复盘具体衔接

赛前记录首次可见的阵容消息、对应价盘和推翻条件。赛后只使用当时可用信息重建证据链。见 [分层设防](../playbooks/tiered-defense-mismatch.md) 与 [多机构共识](../playbooks/multi-book-consensus-collapse.md)。
---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **【本地策略】** 无首发存证时，把名单及位置变化标为假设。
2. **【本地策略】** 新教练、冬窗和阵容变化可以提示历史状态漂移。按证据强弱复核，半季精度与赛前小时权重分别评估。
3. **关联概念与战法**：[de-vigging-oo-epc](de-vigging-oo-epc.md)、[odds-timeseries-dynamics](odds-timeseries-dynamics.md)、[handicap-tier-taxonomy](handicap-tier-taxonomy.md)、[goal-processes-skellam](goal-processes-skellam.md)、[head-fake](../playbooks/head-fake.md)、[tiered-defense-mismatch](../playbooks/tiered-defense-mismatch.md)、[multi-book-consensus-collapse](../playbooks/multi-book-consensus-collapse.md)。

---

## 六、学术原典脚注与物理页码原句锚点

[^macri_2025_dynamic]: Macrì Demartino、Egidi 与 Torelli，arXiv:2508.05891，PDF 第 2–9、12–13、18、21–22 页。见 [原典证据表](../evaluation/macri-2025-tables.md)。
