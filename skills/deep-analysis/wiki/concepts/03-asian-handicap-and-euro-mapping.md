---
type: Concept
title: 欧亚双盘理论折算标尺与去泡沫/弃守双态辨析
description: Constantinou (2022) 7级欧亚公允折算锚、亚盘四分盘结算机制、水位5档分级以及 Hegarty & Whelan (2023) 去泡沫均值回归与弃守辨析。
tags:
  - asian-handicap
  - 1x2-mapping
  - de-bubbling
  - liquidation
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
    usage_count: 268
  - id: hegarty_whelan_2023
    resource: ../raw/papers/2023_Hegarty_Whelan_足球赔率预测_双市场_MPRA工作论文.calibrated.md
    title: "Hegarty & Whelan (2023) — Forecasting Football Matches with Dual-Market Odds (MPRA 116925)"
  - id: kaunitz_2017_mispricing
    resource: ../raw/papers/2017_Kaunitz_用庄家赔率寻找足球错价_arXiv_v2.calibrated.md
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers (arXiv:1710.02824)"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-05T23:59:59Z"
not:
  - term: 将处于亚盘档位公允折算区间内的欧指升水一刀切判为做市商弃守
    why: 初盘受散户情绪过度低开后向亚盘公允中枢回升属于去泡沫回归（De-bubbling），并非基本面坍塌弃守。
    instead: 核对亚盘主盘是否稳守原档中低水且欧指未击穿该档位理论上限（参见 playbooks/10-multi-book-consensus-collapse）。
  - term: 混淆亚盘整球走水盘（full_refund）、四分半退盘（half_refund）与半球生死盘（no_refund）的赔付边界
    why: 不同退本结构在平局或净胜1球时的庄散资金清算截然不同（Hegarty & Whelan 2024），不能混用同一水位标尺。
    instead: 在契约卡 regime.ah_tier_and_refund 中显式标定退本结构并匹配对应战法。
---

# 欧亚双盘理论折算标尺与去泡沫/弃守双态辨析

## 一、做市商精算机理

胜平负（1X2）与亚洲让球盘（Asian Handicap, AH）面对截然不同的客群结构与风险敞口：
- **胜平负市场（1X2）**：散户大众情绪的主战场，受豪门光环、主场信仰与厌恶平局偏见（Draw Aversion）严重扭曲；
- **亚洲让球盘（AH）**：通过让球门槛剥离或折算平局、直面净胜球兑付的职业风控池，定价效率显著高于 1X2（Constantinou 2022）。

因此，当欧指与亚盘发生跨市场背离且无法用客观基本面解释时，**亚盘的净胜球防守底线优先于欧指的表面赔率变化**。

## 二、盘赔微观指纹：7 级欧亚公允折算标尺与水位分级

### 1. Constantinou (2022) 欧亚 7 级理论折算刚性锚

| 亚盘让球盘口 | 数学记号 | 对应欧指去水胜率区间 | 对应欧指公允赔率区间（中水基准） | 平局/净胜 1 球结算物理属性 |
| :--- | :---: | :---: | :---: | :--- |
| **平手盘** | `0.0` | $36\% \sim 41\%$ | `2.40 ~ 2.75` | 打平全额退本走水，无损避险 |
| **平手/半球** | `-0.25` | $42\% \sim 49\%$ | `2.03 ~ 2.38`（中枢 `2.20`） | 打平让球方输一半本金，受让方赢一半贴水 |
| **半球盘** | `-0.5` | $50\% \sim 54\%$ | `1.85 ~ 2.00` | 生死门槛：打平让球方全输，净胜 $\ge 1$ 球全赢 |
| **半球/一球** | `-0.75` | $55\% \sim 60\%$ | `1.65 ~ 1.84` | 净胜 1 球让球方仅赢一半贴水，净胜 $\ge 2$ 球全赢 |
| **一球盘** | `-1.0` | $61\% \sim 66\%$ | `1.50 ~ 1.64` | 净胜 1 球全额退本走水，净胜 $\ge 2$ 球全赢 |
| **一球/球半** | `-1.25` | $67\% \sim 71\%$ | `1.38 ~ 1.49` | 净胜 1 球让球方输一半本金，净胜 $\ge 2$ 球全赢 |
| **球半及以上** | $\le -1.5$ | $\ge 72\%$ | $\le 1.37$（`-1.75` 对应 `1.18 ~ 1.25`） | 净胜 1 球全输，必须净胜 $\ge 2$ 球才赢盘 |

### 2. 亚盘水位（贴水）五档风控分级（以 1.90~1.96 基准水计）

- **超低水（$\le 0.82$）**：做市商真金白银死锁赔付敞口，拒不给高额回报（或浅盘诱买稳胆，需结合盘位深浅）；
- **低水（$0.83 \sim 0.88$）**：明确设防保护区间，赔付压力可控；
- **中水（$0.89 \sim 0.96$）**：双向筹码均衡或标准公允定价区间；
- **高水（$0.97 \sim 1.04$）**：赔付阻力显著增大，存在阻上或高位派发双重可能；
- **超高满水（$\ge 1.05$）**：做市商无惧该方向赔付（除非是早盘瞬态假摔并在临盘杀回低水）。

## 三、落槌与次选防线：去泡沫回归 vs 真实弃守

当优势方欧指出现拉升且平博（`177`）同步跟拉时，必须依据 Hegarty & Whelan (2023) 双态法则客观裁决，严禁一刀切判死刑：
1. **去泡沫均值回归（De-bubbling / Equilibrium Discovery）**：
   - 指纹：初盘因散户对名气队的追捧而过度低开（如平半盘初赔仅 `2.05`），后市欧指升至 `2.20 ~ 2.25`，但**亚盘依然稳守平半（`-0.25`）中水（`0.90 ~ 0.96`）未退档**，且欧指仍严格落在 `[2.03, 2.38]` 公允区间内。
   - 裁决：属于挤出初盘散户情绪泡沫、回归真实均衡价格，优势方独赢资格完全保留（参见 [10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)）。
2. **基本面坍塌真实弃守（Liquidation）**：
   - 指纹：欧指直接击穿当前亚盘档位的公允上限（如平半盘欧指飙升至 `> 2.45`），且**平博/皇冠亚盘同步退盘降档或挂 $\ge 1.05$ 超高满水定格**。
   - 裁决：做市商在欧亚双线同步放弃设防，坚决转向受让方下盘。

## 四、反证警戒线 (Falsifiers)

- **禁止单凭欧指升水一票否决**：只要亚盘主盘未退档且贴水控制在 $\le 0.96$ 中低水、欧指未击穿该档位理论上限，严禁将正常去泡沫定性为“弃守诱买”。
- **禁止把副盘超高水当主盘**：多盘口表中深度副盘（如主盘 `-0.25 @ 0.88`，副盘 `-0.5 @ 1.35`）的 `>1.30` 贴水属于衍生盘口正常折算，严禁将其误读为主盘被打爆弃守。
- **关联概念与战法**：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)、[04-handicap-tier-taxonomy](04-handicap-tier-taxonomy.md)、[03-price-over-handicap](../playbooks/03-price-over-handicap.md)。
