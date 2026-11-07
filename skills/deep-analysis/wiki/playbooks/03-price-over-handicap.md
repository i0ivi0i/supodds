---
type: Playbook
title: 欧亚背离高位出货型（Constantinou 跨市场均衡破裂）
description: 欧指1X2单边降水营造热门稳胜假象，但亚盘门槛浅开卡死或贴超高满水拒绝承担净胜球兑付风险，属典型胜平负引流出货。
tags:
  - euro-ah-divergence
  - shallow-cap
  - distribution
  - handicap-defense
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
not:
  - term: 临盘 3h 内平博（47）与皇冠（3）亚盘补升一档并将贴水压入 <=0.85 低水
    why: 早盘亚盘浅开属于盘位滞后，临盘跨档补升并封死低水代表真实补建净胜球防线（ah_euro_gap 归零）。
    instead: 改判真防正路（参见 playbooks/04-tiered-defense-mismatch）。
  - term: 外围欧指与亚盘处于同档位公允折算区间内，仅国内体彩（1129）单边低开
    why: 体彩 88% 返还率与外围 97.5% 存在结构性断层，外围并未发生跨市场背离。
    instead: 按欧亚公允均衡与体彩隔离原则保留优势方独赢（参见 playbooks/10-multi-book-consensus-collapse）。
---

# 战法 03：欧亚背离高位出货型（Constantinou 跨市场均衡破裂）

## 一、做市商精算机理

根据 Constantinou (2022) 跨市场无套利均衡理论，同一场比赛的 1X2 胜平负赔率与亚洲让球盘（AH）之间存在刚性的几何折算关系（见 [03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md)）。当做市商在散户云集的 1X2 市场单边大幅下调热门胜赔（制造“基本面大好、机构力挺”的视觉冲击），却在直面净胜球兑付的亚盘上**浅开一档卡死不升**（如欧指 `1.45` 理论应让一球 `-1.0`，亚盘却全程卡死半/一 `-0.75` 送“赢 1 球即赢半”的便宜），或维持原盘挂 $\ge 1.04$ 超高满水，即构成跨市场均衡破裂——欧指为引流广告，亚盘拒赔才是真实底牌。

## 二、盘赔微观指纹

1. **欧亚折合错位（欧亚精确转换对标机位报警）**：
   - 欧指去水胜率已达更高一档让球门槛（如去水胜率 $62\%$ 对应 `-1.0` 一球盘），但皇冠（`3`）、平博（`47`）亚盘死守 `-0.75` 半/一或 `-0.5` 半球拒不升盘；
   - 或欧指单边连降主胜，亚盘同档位贴水却逆势上浮至 $1.00 \sim 1.09$ 满水。
2. **尖锐账本与商业账本背离**：
   - 零售商业庄（威廉、立博、Bet365）大幅压低热门欧指吸筹；
   - 尖锐做市商平博（`177/47`）欧指高于商业庄均值，且亚盘拒绝降水位设防。

## 三、落槌与次选防线

- **让球防守优先律**：欧亚冲突时，100% 服从亚盘防守底线，直接锁定**受让方让胜/让负（下盘）**；
- **胜平负落槌**：首选**平局**或**受让方爆冷独赢**；当契约卡定性为“诱客/主受让保护”时，胜平负双选必须强制配【主胜 + 平】，严禁反选【平 + 负】把受让方独赢排除在篮子外。

## 四、反证警戒线 (Falsifiers)

- **临盘补档压水证伪**：若临盘 3 小时内平博与皇冠亚盘补升一档（对齐欧指理论档位）并将贴水压入 $\le 0.85$ 低水，说明属于早盘亚盘滞后、临盘真实补防，出货假设立即证伪。
- **关联概念与战法**：[04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md)、[07-false-favorite-trap](07-false-favorite-trap.md)。
