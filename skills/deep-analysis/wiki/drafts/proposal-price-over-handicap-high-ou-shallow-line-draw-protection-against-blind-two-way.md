---
type: Playbook
title: 修订提案：price-over-handicap · high-ou-shallow-line-draw-protection-against-blind-two-way
description: 在浅盘（0.0 / -0.25）配高大小球盘口（>= 3.0）场景中细化“大球走两头”禁区：1）平半 -0.25 盘若全网热门低水 0/7（全部受让低水护打平赢半）+ 平博全周期走弱 <= -3.0pp + 后台站受让端 + mondrian_draw_alert 与 venn_abers_overlap 同真且平赔 >= 3.85 时，次选优先纳入平局防范高比分平局；2）平手 0.0 盘若第 3 步大球满水 >= 1.00 压低小球 <= 0.86（首选转小球）+ 首选方实质缺阵 >= 5 人且无首发 + mondrian_draw_alert 与 venn_abers_overlap 同真 + 平赔现 >= 0.35 显著下压时，次选优先纳入平局防范低比分闷平；常规低水护盘均势局不受影响。
tags:
- okf-proposal
- price-over-handicap
- high-ou-shallow-line-draw-protection-against-blind-two-way
status: deprecated
stale_after: '2026-12-31T02:14:46Z'
generated:
  by: process:post-review-okf-audit
  at: '2026-12-10T02:14:46Z'
sources:
- id: constantinou_2022_ah_1x2
  resource: https://arxiv.org/abs/2003.09384
  title: Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks（2022 年接收稿，PDF 30 页）
- id: hegarty_whelan_2023
  resource: https://mpra.ub.uni-muenchen.de/116925/
  title: 'Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets（MPRA 116925，PDF 31 页）'
- id: liang_2026_auditable_llm
  resource: https://arxiv.org/abs/2608.05030v1
  title: Liang (2026) — From Score Matrices to Football-Aware Match-State Simulation (arXiv:2608.05030v1, PDF 9 页)
- id: dimitriadis_2021_corp
  resource: https://doi.org/10.1073/pnas.2016191118
  title: Stable reliability diagrams for probabilistic classifiers（PNAS 118(8), e2016191118，PDF 10 页）
x-target-concept: /playbooks/price-over-handicap.md
x-mechanism-key: high-ou-shallow-line-draw-protection-against-blind-two-way
x-trigger-type: Gap-1
x-affected-section: 三、落槌与次选防线（次选防线、后台受让与大小球交集核对）
x-gap-evidence-dates:
- '2026-12-05'
- '2026-12-07'
- '2026-12-09'
x-fold-count: 1
superseded_by: /playbooks/price-over-handicap.md
---

# 修订提案：price-over-handicap · high-ou-shallow-line-draw-protection-against-blind-two-way

- **目标战法**：[price-over-handicap](../playbooks/price-over-handicap.md)
- **涉及章节**：三、落槌与次选防线（次选防线、后台受让与大小球交集核对）
- **触发机制**：`Gap-1`
- **当前状态**：`status: draft`（待零回归盲测 + 全仓 Walk-Forward 回执与主人审批后合入目标战法正文）

## 拟议增量摘要

在浅盘（0.0 / -0.25）配高大小球盘口（>= 3.0）场景中细化“大球走两头”禁区：1）平半 -0.25 盘若全网热门低水 0/7（全部受让低水护打平赢半）+ 平博全周期走弱 <= -3.0pp + 后台站受让端 + mondrian_draw_alert 与 venn_abers_overlap 同真且平赔 >= 3.85 时，次选优先纳入平局防范高比分平局；2）平手 0.0 盘若第 3 步大球满水 >= 1.00 压低小球 <= 0.86（首选转小球）+ 首选方实质缺阵 >= 5 人且无首发 + mondrian_draw_alert 与 venn_abers_overlap 同真 + 平赔现 >= 0.35 显著下压时，次选优先纳入平局防范低比分闷平；常规低水护盘均势局不受影响。

## 机理与学术依据

依据 Constantinou (2022) 与 Hegarty & Whelan (2023) 四分之一球盘半退本结算机理，-0.25 全网受让低水在平局即兑现下盘赢半收益；依据 Liang (2026) 进球升级偏误与 Dimitriadis (2021) CORP 校准分解，高大小球盘面若伴随大球满水压小与首选方锋线大面积伤停，不可轻率扩大进球预期而一刀切放弃平局。通过双分支四重共振门槛精准护平，避免波及常规低水护主分胜负局。[^constantinou_2022_ah_1x2][^hegarty_whelan_2023][^liang_2026_auditable_llm][^dimitriadis_2021_corp]

## 学术原典脚注

[^constantinou_2022_ah_1x2]: Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks（2022 年接收稿，PDF 30 页）
[^hegarty_whelan_2023]: Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets（MPRA 116925，PDF 31 页）
[^liang_2026_auditable_llm]: Liang (2026) — From Score Matrices to Football-Aware Match-State Simulation (arXiv:2608.05030v1, PDF 9 页)
[^dimitriadis_2021_corp]: Stable reliability diagrams for probabilistic classifiers（PNAS 118(8), e2016191118，PDF 10 页）
