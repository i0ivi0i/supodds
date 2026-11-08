---
type: Playbook
title: 浅盘平半真防锁平型（抽水最大化与双态概率主权）
description: 均势对决中亚盘退守或死卡平半（-0.25）中高水送打平输半便宜，欧洲五巨头系统性压低平赔（<=3.35）设防锁平；兼顾受让方去水概率主权分流。
tags:
  - quarter-ball
  - draw-lock
  - big-five-draw
  - probability-dominance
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
  - id: levitt_2004_bookmaker
    resource: ../raw/papers/2004_Levitt_NBER_w9422.calibrated.md
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial Markets? (NBER w9422)"
  - id: goto_2026_oo_epc
    resource: ../raw/papers/2604.17194_Forecast_Sports_Outcomes_under_EMH_Odds_Only_Models.calibrated.md
    title: "Goto (2026) — Forecast Sports Outcomes under EMH: Odds-Only Equal-Profitability Confidence (arXiv:2604.17194)"
not:
  - term: 欧洲五巨头平赔临盘全线反弹 >=3.50（平博去水平率 <23%）且亚盘升回 -0.5 半球低水生死盘（no_refund）
    why: 做市商撤回平半输半缓冲池并压低生死盘贴水，锁平吃半水前提已瓦解。
    instead: 改按半球生死盘真实设防评估优势方独赢（参见 concepts/04-handicap-tier-taxonomy）。
  - term: 受让方独赢获平博/澳彩断崖暴砸且受让方 OO-EPC 去水胜率高于平局去水概率
    why: 资金主权与真实防守重心落在受让方直接赢球打穿，而非维持均势闷平。
    instead: 首选直指受让方独赢，平局退居次选对冲（参见 concepts/01-de-vigging-and-oo-epc 去水胜率主权）。
---

# 战法 05：浅盘平半真防锁平型（抽水最大化与双态概率主权）

## 一、做市商精算机理

散户具有极强的“胜负二元偏好（Binary Bias）”与“厌恶平局偏差（Draw Aversion）”，常规赛事平局注码通常仅占 $8\% \sim 15\%$。在均势对决中，做市商将亚盘从半球（`-0.5`）退至平半（`-0.25`）或全程维持平半中高水，向散户释放“买上盘打平只输一半本金”的诱人门槛，将散户资金分流至胜负两头。一旦比赛以平局收场：
- 亚盘端：让球方损失 $50\%$ 本金，受让方仅赢取 $50\%$ 贴水，做市商净赚水位差；
- 欧指端：做市商免于全额赔付任何一方独赢重注，数学期望收益达到最大化（Constantinou 2022 & Levitt 2004）。

## 二、盘赔微观指纹

1. **亚盘平半缓冲池**：
   - 初盘开平手（`0.0`）或半球（`-0.5`），中临盘退守或死卡平半（`-0.25`）中高水（`0.90 ~ 1.02`），拒不升入半球低水生死盘。
2. **五巨头平赔联手收紧（平局生存空间感知机位激活）**：
   - 威廉希尔（`115`）、立博（`82`）、Bet365（`281`）、平博（`177`）、澳彩（`80`）主流平赔系统性压低至 $\le 3.35$（如从 `3.50` 压至 `3.20 ~ 3.30`），平博 OO-EPC 去水平局概率 $\ge 27.5\%$；
   - 大小球稳定在 `2.0 / 2.25 / 2.5` 球区间。
3. **平局真空暴跌收割（平手盘退守与平赔断崖跳水，`source_type: project_heuristic`）**：
   - 初盘平赔高开（$\ge 3.60$），中临盘平赔断崖式暴跌至 $\le 3.10$ 且亚盘同步退守平手（`0.0`）低水时，代表做市商在临盘紧急封死平局赔付敞口。

## 三、落槌与次选防线（双态概率主权分流）

面对浅盘平半下盘格局，必须严格执行**去水概率主权分流**，严禁机械背诵单一结论：
1. **锁平主态（平局设防主导）**：
   - 当五巨头压低平赔（$\le 3.35$），且受让方欧指未获暴砸、平局与受让方去水概率接近或平局更高时：
   - **胜平负首选【平】**，次选配让球方或受让方独赢；**让球锁定受让方 `+1` 让胜/让负**。
2. **受让方爆冷分流态（受让方概率主权主导）**：
   - 当亚盘退平半且让球方挂满水，同时**受让方独赢获得主流机构（如澳彩、平博）断崖式暴砸设防，且受让方 OO-EPC 去水胜率显著高于平局去水概率**（例如受让方去水胜率 $31.4\% >$ 平局 $28.6\%$）时：
   - 说明做市商真实防范的是受让方直接赢球打穿！**胜平负首选必须坚决给【受让方独赢】**，**【平】退居次选对冲**，严禁机械套用锁平死尺把受让方独赢降格。

## 四、反证警戒线 (Falsifiers)

- **升生死盘破平证伪**：若临盘欧洲五巨头平赔全线反弹升破 $\ge 3.50$（平博去水平率跌破 $23\%$），且亚盘逆势升回 `-0.5` 半球低水生死盘、大小球开放大球，则锁平假设彻底证伪。
- **浅盘大球分流证伪（`source_type: project_heuristic`）**：仅限平手（`0.0`）或平半（`-0.25`）浅盘（半球 `-0.5` 及以上禁用），当大小球高开 $\ge 3.0$ 低水且平赔高挂 $\ge 3.60$ 时，比赛呈开放对攻分胜负格局，锁平假设证伪。
- **关联概念与战法**：[01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)、[04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md)、[09-crushing-vig-suppression](09-crushing-vig-suppression.md)。
