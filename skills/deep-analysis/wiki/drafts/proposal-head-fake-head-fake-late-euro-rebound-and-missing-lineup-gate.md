---
type: Playbook
title: 修订提案：head-fake · head-fake-late-euro-rebound-and-missing-lineup-gate
description: 在 DRIFT_ALERT 状态下收紧假摔回吐判定：当近3小时非体彩欧指多数升热且未回压初盘，或优势方存在 >=5 人伤停含核心中轴且缺正式首发时，禁止仅凭亚盘退档后留低水判定为假摔护热并抢占 1X2 首选，须降权为竞争解释并交由三端对质。
tags:
- okf-proposal
- head-fake
- head-fake-late-euro-rebound-and-missing-lineup-gate
status: deprecated
stale_after: '2026-12-30T02:49:59Z'
generated:
  by: process:post-review-okf-audit
  at: '2026-12-09T02:49:59Z'
sources:
- id: winkelmann_2026_anomaly
  resource: https://arxiv.org/abs/2605.30209v2
  title: 'Winkelmann, Vienken, Deutscher & Langrock (2026) — Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football (arXiv:2605.30209v2, PDF 39 页)'
- id: macri_2025_dynamic
  resource: https://arxiv.org/abs/2508.05891
  title: Bayesian weighted discrete-time dynamic models for association football prediction（arXiv:2508.05891v1，PDF 26 页）
- id: liang_2026_auditable_llm
  resource: https://arxiv.org/abs/2608.05030v1
  title: Liang (2026) — From Score Matrices to Football-Aware Match-State Simulation (arXiv:2608.05030v1, PDF 9 页)
x-target-concept: /playbooks/head-fake.md
x-mechanism-key: head-fake-late-euro-rebound-and-missing-lineup-gate
x-trigger-type: DRIFT_ALERT
x-affected-section: frontmatter.not & 四、反证警戒线
x-gap-evidence-dates:
- '2026-11-26'
- '2026-12-06'
- '2026-12-08'
x-fold-count: 1
superseded_by: /playbooks/head-fake.md
---

# 修订提案：head-fake · head-fake-late-euro-rebound-and-missing-lineup-gate

- **目标战法**：[head-fake](../playbooks/head-fake.md)
- **涉及章节**：frontmatter.not & 四、反证警戒线
- **触发机制**：`DRIFT_ALERT`
- **当前状态**：`status: draft`（待零回归盲测 + 全仓 Walk-Forward 回执与主人审批后合入目标战法正文）

## 拟议增量摘要

在 DRIFT_ALERT 状态下收紧假摔回吐判定：当近3小时非体彩欧指多数升热且未回压初盘，或优势方存在 >=5 人伤停含核心中轴且缺正式首发时，禁止仅凭亚盘退档后留低水判定为假摔护热并抢占 1X2 首选，须降权为竞争解释并交由三端对质。

## 机理与学术依据

贝叶斯台账显示假摔战法已累计触发显著漂移警报，核心失效集中在两种越界：一是临盘 3 小时非体彩欧指持续走弱升热却被退档后的亚盘低水掩盖；二是优势方多伤且缺正式首发时，把伤停未消化完的滞后低水误判成洗盘回踩，叠加进球升级偏误低估平局风险。收紧反证条款可防止漂移战法反复压过更稳健的竞争解释。[^winkelmann_2026_anomaly][^macri_2025_dynamic][^liang_2026_auditable_llm]

## 学术原典脚注

[^winkelmann_2026_anomaly]: Winkelmann, Vienken, Deutscher & Langrock (2026) — Integrity at Stake: Statistical Detection of Anomalous In-Play Betting in Football (arXiv:2605.30209v2, PDF 39 页)
[^macri_2025_dynamic]: Bayesian weighted discrete-time dynamic models for association football prediction（arXiv:2508.05891v1，PDF 26 页）
[^liang_2026_auditable_llm]: Liang (2026) — From Score Matrices to Football-Aware Match-State Simulation (arXiv:2608.05030v1, PDF 9 页)
