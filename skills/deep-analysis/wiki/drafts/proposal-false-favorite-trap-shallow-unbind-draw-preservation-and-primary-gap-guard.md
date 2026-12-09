---
type: Playbook
title: 修订提案：false-favorite-trap · shallow-unbind-draw-preservation-and-primary-gap-guard
description: 修正中浅盘全共识解绑的 1X2 落槌与双选结构：当亚盘退至半球满水确认受让不败合集 >50%、但热门去水仍显著高于受让胜且平局概率 >=20% 时，解绑优先在后台让球兑现受让不败；若前台仍决定解绑扶正受让端，或遇 VA 重叠且全网受让低水时，1X2 双选须优先保留平局对冲，严禁仅凭开放大球盘机械切掉平局导致受让端赢盘但胜平负双黑。
tags:
- okf-proposal
- false-favorite-trap
- shallow-unbind-draw-preservation-and-primary-gap-guard
status: deprecated
stale_after: '2026-12-30T02:50:01Z'
generated:
  by: process:post-review-okf-audit
  at: '2026-12-09T02:50:01Z'
sources:
- id: constantinou_2022_ah_1x2
  resource: https://arxiv.org/abs/2003.09384
  title: Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks（2022 年接收稿，PDF 30 页）
- id: dmochowski_2026_profit_bias
  resource: https://arxiv.org/abs/2609.06739v1
  title: Dmochowski (2026) — The profit-bias identity in sports betting (arXiv:2609.06739v1, PDF 23 页)
- id: hegarty_whelan_2023
  resource: https://mpra.ub.uni-muenchen.de/116925/
  title: 'Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets（MPRA 116925，PDF 31 页）'
x-target-concept: /playbooks/false-favorite-trap.md
x-mechanism-key: shallow-unbind-draw-preservation-and-primary-gap-guard
x-trigger-type: Gap-3
x-affected-section: 四、落槌与次选防线 (§四② 中浅盘全共识解绑)
x-gap-evidence-dates:
- '2026-11-26'
- '2026-12-06'
- '2026-12-07'
- '2026-12-08'
x-fold-count: 1
superseded_by: /playbooks/false-favorite-trap.md
---

# 修订提案：false-favorite-trap · shallow-unbind-draw-preservation-and-primary-gap-guard

- **目标战法**：[false-favorite-trap](../playbooks/false-favorite-trap.md)
- **涉及章节**：四、落槌与次选防线 (§四② 中浅盘全共识解绑)
- **触发机制**：`Gap-3`
- **当前状态**：`status: draft`（待零回归盲测 + 全仓 Walk-Forward 回执与主人审批后合入目标战法正文）

## 拟议增量摘要

修正中浅盘全共识解绑的 1X2 落槌与双选结构：当亚盘退至半球满水确认受让不败合集 >50%、但热门去水仍显著高于受让胜且平局概率 >=20% 时，解绑优先在后台让球兑现受让不败；若前台仍决定解绑扶正受让端，或遇 VA 重叠且全网受让低水时，1X2 双选须优先保留平局对冲，严禁仅凭开放大球盘机械切掉平局导致受让端赢盘但胜平负双黑。

## 机理与学术依据

跨多日 Gap-3 复盘显示，中浅盘半一退半球满水时受让不败概率超过 50%，但拆分到 1X2 三端时平局往往占去两成以上；若在热门仍大幅领先受让胜时强行翻盘并采用胜负双选切掉平局，极易出现后台让球命中而前台胜平负双选全漏的割裂。收紧解绑落槌与双选留平边界，可让欧亚跨市场逻辑在三端真正自洽。[^constantinou_2022_ah_1x2][^dmochowski_2026_profit_bias][^hegarty_whelan_2023]

## 学术原典脚注

[^constantinou_2022_ah_1x2]: Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks（2022 年接收稿，PDF 30 页）
[^dmochowski_2026_profit_bias]: Dmochowski (2026) — The profit-bias identity in sports betting (arXiv:2609.06739v1, PDF 23 页)
[^hegarty_whelan_2023]: Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets（MPRA 116925，PDF 31 页）
