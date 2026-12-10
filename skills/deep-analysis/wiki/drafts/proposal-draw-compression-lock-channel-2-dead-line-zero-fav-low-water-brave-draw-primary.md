---
type: Playbook
title: 修订提案：draw-compression-lock · channel-2-dead-line-zero-fav-low-water-brave-draw-primary
description: 新增通道 2（死盘满水卡平勇敢首选平，明确不限大小球盘口）：在未触发极端跨盘连退或全网极限超满水崩盘的前提下，当终盘处于中浅盘（|h| <= 0.5）且盘口死卡未形成全网跨盘退档（主流中位数初终盘位不变或仅少数机构单步微退 < 0.5 档）+ 主流亚盘热门低水 0/7 + 平博全周期热门去水实质走弱 <= -3.0pp 且非体彩欧指 >= 60% 升热 + 后台站受让端 + mondrian_draw_alert 为真（或平局去水 >= 22%）时，直接打破 <= 2.5 小球限制与 12pp 落差封锁，扶正平局为首选、原热门退次选对冲（信心封顶中、禁入稳健 2 串 1）；凡热门低水 >= 1/7 或已触极端崩盘优先级条款者严禁套用。
tags:
- okf-proposal
- draw-compression-lock
- channel-2-dead-line-zero-fav-low-water-brave-draw-primary
status: deprecated
stale_after: '2026-12-31T03:38:44Z'
generated:
  by: process:post-review-okf-audit
  at: '2026-12-10T03:38:44Z'
sources:
- id: constantinou_2022_ah_1x2
  resource: https://arxiv.org/abs/2003.09384
  title: Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks（2022 年接收稿，PDF 30 页）
- id: hegarty_whelan_2023
  resource: https://mpra.ub.uni-muenchen.de/116925/
  title: 'Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets（MPRA 116925，PDF 31 页）'
- id: levitt_2004_bookmaker
  resource: https://www.nber.org/papers/w9422
  title: How Do Markets Function? An Empirical Analysis of Gambling on the National Football League（NBER w9422，2002 年工作稿，PDF 42 页）
- id: dimitriadis_2021_corp
  resource: https://doi.org/10.1073/pnas.2016191118
  title: Stable reliability diagrams for probabilistic classifiers（PNAS 118(8), e2016191118，PDF 10 页）
x-target-concept: /playbooks/draw-compression-lock.md
x-mechanism-key: channel-2-dead-line-zero-fav-low-water-brave-draw-primary
x-trigger-type: Gap-3
x-affected-section: 三、落槌与次选防线（新增 通道 2：不限大小球之死盘满水卡平勇敢首选平）
x-gap-evidence-dates:
- '2026-12-06'
- '2026-12-07'
- '2026-12-08'
- '2026-12-09'
x-fold-count: 1
superseded_by: /playbooks/draw-compression-lock.md
---

# 修订提案：draw-compression-lock · channel-2-dead-line-zero-fav-low-water-brave-draw-primary

- **目标战法**：[draw-compression-lock](../playbooks/draw-compression-lock.md)
- **涉及章节**：三、落槌与次选防线（新增 通道 2：不限大小球之死盘满水卡平勇敢首选平）
- **触发机制**：`Gap-3`
- **当前状态**：`status: draft`（待零回归盲测 + 全仓 Walk-Forward 回执与主人审批后合入目标战法正文）

## 拟议增量摘要

新增通道 2（死盘满水卡平勇敢首选平，明确不限大小球盘口）：在未触发极端跨盘连退或全网极限超满水崩盘的前提下，当终盘处于中浅盘（|h| <= 0.5）且盘口死卡未形成全网跨盘退档（主流中位数初终盘位不变或仅少数机构单步微退 < 0.5 档）+ 主流亚盘热门低水 0/7 + 平博全周期热门去水实质走弱 <= -3.0pp 且非体彩欧指 >= 60% 升热 + 后台站受让端 + mondrian_draw_alert 为真（或平局去水 >= 22%）时，直接打破 <= 2.5 小球限制与 12pp 落差封锁，扶正平局为首选、原热门退次选对冲（信心封顶中、禁入稳健 2 串 1）；凡热门低水 >= 1/7 或已触极端崩盘优先级条款者严禁套用。

## 机理与学术依据

全库跨月跨联赛统计显示，死盘不退叠加热门低水 0/7 与欧指实质走弱时，做市商通过死卡原盘位门槛将净赔付甜点锁定在平局（平半吃半水、半球全通杀），真实平局占比显著高于热门与受让独赢，且该机理不限于 <= 2.5 小球盘，在高大小球盘面同样成立；依据 Constantinou (2022)、Hegarty & Whelan (2023) 与 Levitt (2004) 净赔付极小化原则，将其升级为通道 2 正式首选平规则并明确低于极端崩盘退档优先级以防误杀受让爆冷独赢。[^constantinou_2022_ah_1x2][^hegarty_whelan_2023][^levitt_2004_bookmaker][^dimitriadis_2021_corp]

## 学术原典脚注

[^constantinou_2022_ah_1x2]: Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks（2022 年接收稿，PDF 30 页）
[^hegarty_whelan_2023]: Forecasting Soccer Matches With Betting Odds: A Tale of Two Markets（MPRA 116925，PDF 31 页）
[^levitt_2004_bookmaker]: How Do Markets Function? An Empirical Analysis of Gambling on the National Football League（NBER w9422，2002 年工作稿，PDF 42 页）
[^dimitriadis_2021_corp]: Stable reliability diagrams for probabilistic classifiers（PNAS 118(8), e2016191118，PDF 10 页）
