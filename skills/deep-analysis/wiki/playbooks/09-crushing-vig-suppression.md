---
type: Playbook
title: 体彩单固逼平通杀与本土哨兵共振辨析型（HAD关闭风控与 88% vs 97.5% 断层审计）
description: 中国体彩关闭基础胜平负（HAD=None）防低赔稳胆穿仓，以及本土特许哨兵（体彩 1129 / 马会 432）与平博（177/47）同向共振真防 vs 逆向剪刀差诱买的定量辨析。
tags:
  - sporttery-sentinel
  - had-closed
  - hkjc
  - pinnacle-scissors
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-07T00:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-08T00:00:00Z"
  method: actuarial-audit
sources:
  - id: levitt_2004_bookmaker
    resource: ../raw/papers/2004_Levitt_NBER_w9422.calibrated.md
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial Markets? (NBER w9422)"
  - id: constantinou_2022_ah_1x2
    resource: ../raw/papers/2022_Constantinou_亚洲让球与胜平负市场效率_arXiv_v2.calibrated.md
    title: "Constantinou (2022) — Asian Handicap vs 1X2 Market Efficiency and Arbitrage Boundaries (arXiv)"
  - id: goto_2026_oo_epc
    resource: ../raw/papers/2604.17194_Forecast_Sports_Outcomes_under_EMH_Odds_Only_Models.calibrated.md
    title: "Goto (2026) — Forecast Sports Outcomes under EMH: Odds-Only Equal-Profitability Confidence (arXiv:2604.17194)"
not:
  - term: 将中国体彩（1129）计入国际主流做市商设防家数统计
    why: 体彩 88% 返还率与外围 94.5%~97.5% 存在结构性抽水断层，其表面低赔属被动抽水缓冲，混入计数会污染市场共识基准。
    instead: 体彩仅作国内散户追热雷达，主流设防计数仅在 22 家国际/亚系机构中统计。
  - term: 体彩单边降赔但平博（177/47）逆势升水拉大剪刀差且亚盘退档时跟从体彩
    why: 外围尖锐资金正在派发出逃，体彩低赔仅为顺应散户偏见引流或封闭池被动自保。
    instead: 100% 服从平博与亚盘真实防守底线（若外围仍在公允折算区间内则转入 playbooks/10-multi-book-consensus-collapse）。
---

# 战法 09：体彩单固逼平通杀与本土哨兵共振辨析型

## 一、做市商精算机理

本土特许垄断机构（中国体彩 `1129` 返还率约 $88\%$、香港马会 `432/48` 返还率约 $89\%$）与国际低抽水尖锐做市商（平博 `177/47` 返还率约 $97.5\%$）存在约 $9.5\%$ 的结构性抽水断层。因此，体彩表面赔率绝对值低于平博属于数学常态，必须严格区分以下三种机制：

1. **体彩关闭单固逼平通杀（HAD=None 最高级风控信号）**：
   - 当体彩官方在深盘或焦点战中**关闭基础胜平负（HAD=None）**、仅开售让球胜平负（HHAD），且外围大小球深锁 `2.0 / 2.25` 极小球、国际主流平赔暗中单调下行时，代表官方风控提前切断散户买低赔独赢稳胆的通道，强行把资金赶入让球盘搏让胜，终局极易通过战平（`0:0 / 1:1`）或受让冷门实现通杀。
2. **本土哨兵与平博同向共振真防**：
   - 当马会（`432/48`）与体彩（`1129`）单边大幅降赔设防（降幅 $\ge 0.10$ 且 OO-EPC 去水隐含概率高于市场均值），**同时平博（`177/47`）同向降赔或稳守中低水（$\le 0.90$）、亚盘主盘未退档**时，属于本土封闭池与全球聪明钱的共振真防。
3. **体彩单边顺水诱买（体彩平博剪刀差）**：
   - 当体彩表面单边低赔/降赔，但**平博（`177`）逆势拉升该方向赔率（剪刀差显著拉大）且亚盘挂高水或退档**时，属于体彩利用 $12\%$ 高抽水安全垫顺应国内散户偏见引流（或被动防散户跟风穿仓），外围尖锐资金正在派发出逃。

## 二、盘赔微观指纹

- **HAD 开关检查**：核查体彩 `had` 字段是否为空（仅开 `hhad`）；
- **去水断层比对**：调用 `devig_oo_epc` 分别计算体彩（`1129`）、马会（`432`）与平博（`177`）的去水点概率，并核对平博亚盘（`47`）水位是否 $\le 0.90$。

## 三、落槌与次选防线

- **体彩关闭 HAD + 外围小球降平**：胜平负首选/次选重点狙击**平局（冷平）**或受让方爆冷，让球锁定受让方 `+1` 让负/让胜；
- **本土哨兵 + 平博共振真防**：顺应共振方向锁定正路胜出；
- **体彩与平博逆向剪刀差 + 亚盘高水退档**：100% 服从平博尖锐资金与亚盘真实防守底线，严禁跟从体彩表面低赔。

## 四、反证警戒线 (Falsifiers)

- **HAD 恢复上线证伪**：若临盘体彩重新恢复开售普通胜平负且亚盘超低水护航，单固逼平假设证伪。
- **公允折算区间保护（防反向猎巫）**：若外围平博与主流欧指虽高于体彩，但严格处于当前亚盘档位的 Constantinou 公允折算区间内且亚盘中低水稳固，详见 [10-multi-book-consensus-collapse](10-multi-book-consensus-collapse.md)，严禁拿体彩剪刀差反向一票否决外围正路。
- **关联概念与战法**：[01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)、[05-draw-compression-lock](05-draw-compression-lock.md)。
