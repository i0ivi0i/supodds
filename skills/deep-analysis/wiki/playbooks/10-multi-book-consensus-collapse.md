---
type: Playbook
title: 欧亚折合公允均衡与剪刀差反向猎巫破局型（Constantinou 跨市场对齐 & Hegarty 去泡沫回归）
description: 亚盘平半（-0.25）中水稳固且外围欧指严格处于 [2.03, 2.38] 公允折算区间，国内体彩因散户跟风被动杀水拉大剪刀差时，严禁将外围正常去泡沫误判为弃守。
tags:
  - fair-conversion
  - de-bubbling
  - sporttery-isolation
  - anti-witch-hunt
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-07T00:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-08T00:00:00Z"
  method: actuarial-audit
sources:
  - id: constantinou_2022_ah_1x2
    resource: ../raw/papers/2022_Constantinou_亚洲让球与胜平负市场效率_arXiv_v2.calibrated.md
    title: "Constantinou (2022) — Asian Handicap vs 1X2 Market Efficiency and Arbitrage Boundaries (arXiv)"
  - id: hegarty_whelan_2023
    resource: ../raw/papers/2023_Hegarty_Whelan_足球赔率预测_双市场_MPRA工作论文.calibrated.md
    title: "Hegarty & Whelan (2023) — Forecasting Football Matches with Dual-Market Odds (MPRA 116925)"
  - id: kaunitz_2017_mispricing
    resource: ../raw/papers/2017_Kaunitz_用庄家赔率寻找足球错价_arXiv_v2.calibrated.md
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers (arXiv:1710.02824)"
not:
  - term: 外围亚盘实质性退盘至 0.0 平手高水且平博（177）欧指升破 >2.45
    why: 欧指已彻底击穿平半盘 [2.03, 2.38] 理论折算上限且亚盘放弃让球门槛，属于真实基本面弃守而非去泡沫回归。
    instead: 改判真实弃守，转向受让方不败（参见 concepts/03-asian-handicap-and-euro-mapping）。
  - term: 拿国内体彩（1129）被动杀水形成的剪刀差一票否决外围欧亚自洽正路
    why: 体彩封闭池防散户串关穿仓的被动降赔不代表外围做市商出货。
    instead: 只要外围亚盘平半中水稳固且去水胜率居首，坚持优势方独赢首选。
---

# 战法 10：欧亚折合公允均衡与剪刀差反向猎巫破局型

## 一、做市商精算机理

在名气占优的球队客场或浅盘让球局中，常出现两套市场的表面割裂：
1. **外围公开市场（平博 `177/47`、威廉 `115`、立博 `82`、皇冠 `545/3`）**：初盘因散户对名气队的预期偏低（如 `2.05`），后市欧指回升至 `2.20 ~ 2.25`，但亚盘始终稳守**平半（`-0.25`）中水（`0.90 ~ 0.96`）**。依据 Constantinou (2022) 标尺，平半中水对应的理论公允欧指正是 `[2.03, 2.38]`（中枢 `2.20`）。从 `2.05` 升至 `2.25` 属于挤出初盘散户泡沫、回归跨市场无套利均衡的**去泡沫过程（De-bubbling，Hegarty & Whelan 2023）**，绝非做市商弃守。
2. **国内零售池（中国体彩 `1129`）**：由于国内彩民单边跟风买名气队，体彩为了自身封闭池防穿仓，被动将胜赔杀至 `1.80 ~ 1.85`，导致与平博（`2.25`）形成 `0.40+` 的巨幅剪刀差。

若推演者丢失欧亚公允折算标尺，把外围 `2.25` 误判为“高赔弃守”，又把体彩被动杀水当成“诱买必死判官”反向一票否决优势方，就会犯下“反向猎巫”的致命错误。

## 二、盘赔微观指纹

1. **欧亚高度自洽**：
   - 主流亚盘稳守 `-0.25`（平半）中水（`0.88 ~ 0.96`），未退平手、未挂满水；
   - 立博、威廉、皇冠、平博欧指落在 `2.15 ~ 2.28` 之间，100% 契合平半中水公允锚点，且去水胜率稳居三项第一（$\ge 42\%$）。
2. **体彩隔离原则**：
   - 体彩（`1129`）单边低赔仅反映国内散户追热导致的被动削水（Defensive Margin Cut），不改变外围欧亚自洽的真实实力护航。

## 三、落槌与次选防线

- **胜平负落槌**：尊重去水胜率第一主权与欧亚公允自洽，**首选锁定让球优势方独赢**（如 `1:2`、`0:1` 经济型小胜，亚盘赢半控赔），次选配平局对冲；
- **让球防线**：若体彩让球盘让球方门槛过高，让球列配受让方让平/让胜对冲净胜 1 球。

## 四、反证警戒线 (Falsifiers)

- **击穿折算上限真弃守证伪**：唯有当外围亚盘实质性退盘（如从 `-0.25` 退至 `0.0` 平手高水），且平博欧指飙升突破 `> 2.45`（彻底击穿平半盘 `[2.03, 2.38]` 理论上限）时，去泡沫假设才告证伪，转为真实弃守。
- **关联概念与战法**：[03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md)、[05-draw-compression-lock](05-draw-compression-lock.md)、[09-crushing-vig-suppression](09-crushing-vig-suppression.md)。
