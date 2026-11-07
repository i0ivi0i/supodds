---
type: Playbook
title: 高赔真空冷门通杀型（Levitt 乘积真理与筹码真空）
description: 散户狂热扎堆表面低赔热门（注码占比 >=85%），做市商顺应偏见在低赔端迎合出货，利用高赔冷门端筹码真空实现最小净赔付通杀。
tags:
  - levitt-payout
  - draw-vacuum
  - cold-upset
  - favorite-trap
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
  - id: andrikogiannopoulou_2011
    resource: ../raw/papers/2011_Andrikogiannopoulou_博彩市场效率与行为偏差_工作论文.calibrated.md
    title: "Andrikogiannopoulou & Papakonstantinou (2011) — Market Efficiency and Behavioral Biases in Sports Betting"
  - id: dimitriadis_2021_corp
    resource: ../raw/papers/2021_Dimitriadis_稳定可靠性图_CORP.calibrated.md
    title: "Dimitriadis, Gneiting & Jordan (2021) — Stable Reliability Diagrams for Probabilistic Classifiers (CORP, PNAS)"
not:
  - term: 临盘平赔或冷门端断崖跳水 >=0.30 且亚盘同步退档压死受让方超低水
    why: 冷门端已有大额知情资金涌入并触发机构刚性降赔设防，不再属于散户筹码真空池。
    instead: 改按持久信息位移与欧亚背离出货战法评估（参见 playbooks/03-price-over-handicap）。
  - term: 亚盘跨档升深盘且热门端贴 <=0.82 超低水、大小球开放 >=2.75 低水
    why: 做市商在净胜球与总进球双线用真金白银封死穿盘赔付，热门端属于实盘真防而非迎合出货。
    instead: 转向低水深盘超额设防正路（参见 playbooks/04-tiered-defense-mismatch）。
---

# 战法 02：高赔真空冷门通杀型（Levitt 乘积真理与筹码真空）

## 一、做市商精算机理

做市商在任意赛果 $i$ 上的净赔付风险敞口由**乘积公式**决定：
$$\text{Net Payout}_i = V \cdot (O_i \cdot w_i - 1)$$
其中 $O_i$ 为赔率，$w_i$ 为该项吸收的注码比例。当散户因豪门光环或近期连胜（Gilovich 1985 热手谬误）在表面低赔热门端集中押注 $w_{\text{hot}} \ge 85\%$ 时，即便热门赔率仅 `1.45`，做市商一旦兑付热门仍面临巨额穿仓。反之，平局或受让冷门端表面赔率虽高（$3.60 \sim 5.50$），但因散户筹码几乎为零（$w_{\text{cold}} \le 5\%$），满足 $O_{\text{cold}} \cdot w_{\text{cold}} \ll 1$，成为做市商净赔付最小、通杀全场筹码的暴利落点（Levitt 2004）。

## 二、盘赔微观指纹

1. **欧亚折合严重错位**：
   - 商业机构（立博 `82`、威廉 `115`）极力压低热门独赢赔率充当引流招牌，但亚盘让球门槛偏浅或贴水高企，拒绝为热门穿盘设防；
   - 平博（`177`）在平赔或受让冷门端给出的 OO-EPC 去水隐含概率显著高于商业机构均值。
2. **进球空间锁死**：
   - 大小球深锁在 `2.0 / 2.25` 极小球盘位，全场总进球期望被严格压缩在 $\le 1.8$ 球，天然放大 `0:0`、`1:1` 与 `0:1` 冷门概率。
3. **高平赔真空诱导**：
   - 欧指平赔或冷门赔率长期悬在 `3.50 ~ 4.20+` 区间阻吓散户分流，确保冷门池保持筹码真空。

## 三、落槌与次选防线

- **胜平负落槌**：果断反向狙击**平局**或**受让方冷门独赢**，不与散户在低赔穿仓端共舞；
- **让球防线**：锁定受让方 `+1 / +2` 让胜或让负（下盘全赢）。

## 四、反证警戒线 (Falsifiers)

- **冷门转热证伪**：若临盘欧指平赔或冷门赔率断崖跳水 $\ge 0.30$，且平博与澳彩同步将亚盘退档并压死受让方超低水，说明冷门端已有大额知情资金涌入、不再是真空池，此时应按真实退盘弃守战法（[03-price-over-handicap](03-price-over-handicap.md)）评估。
- **深盘真防证伪**：若亚盘同步跨档升盘并将热门端贴水压死在 $\le 0.82$ 超低水，且大小球打开至 `2.75/3.0` 低水，说明做市商真金白银防热门打穿，严禁强搏冷门。
- **关联概念与战法**：[01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)、[11-deep-water-resistance](11-deep-water-resistance.md)。
