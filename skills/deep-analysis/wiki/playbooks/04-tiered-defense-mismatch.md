---
type: Playbook
title: 低水深盘超额设防型（伤停逆势死卡门槛）
description: 优势方面临主力伤停或双赛疲劳等全网明牌利空，但平博与皇冠逆势死卡深盘或跨档升盘并贴 <=0.85 超低水真金白银设防。
tags:
  - anti-injury-bait
  - low-water-defense
  - step-defense
  - sharp-consensus
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-07T00:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-08T00:00:00Z"
  method: actuarial-audit
sources:
  - id: macri_2025_dynamic
    resource: ../raw/papers/2025_Macri_足球贝叶斯加权动态模型_arXiv.calibrated.md
    title: "Macri (2025) — Bayesian Time-Weighted Dynamic Models for Football Match Prediction (arXiv:2508.05891)"
  - id: levitt_2004_bookmaker
    resource: ../raw/papers/2004_Levitt_NBER_w9422.calibrated.md
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial Markets? (NBER w9422)"
not:
  - term: 临盘平博（47）与皇冠（3）断崖退盘降档且贴水升至 >=1.00 高水
    why: 尖锐账本在临盘放弃净胜球门槛并抬高赔付水位，代表知情资金真实撤离而非逆势阻热。
    instead: 改判基本面坍塌真实弃守，转向受让方下盘（参见 concepts/03-asian-handicap-and-euro-mapping）。
  - term: 优势方中轴线毁灭性伤停（>=8 人缺阵且锋线全灭）伴随连跳深盘但挂 >=1.00 满水
    why: 缺乏低水封口与基本面支撑的逆势升盘属于利用逆向心理的空心造势派发。
    instead: 按深盘高水派发或次级避险处理，严禁单挑让胜穿盘（参见 playbooks/07-false-favorite-trap）。
---

# 战法 04：低水深盘超额设防型（伤停逆势死卡门槛）

## 一、做市商精算机理

公开伤停与密集赛程属于全网人尽皆知的二手滞后信息，做市商精算模型早已将其完全定价（Macri 2025）。当某队曝出核心伤停或体能利空、散户普遍看衰并涌向下盘时，若平博（`47`）、皇冠（`3`）、澳彩（`1`）不仅不借势退盘，反而**逆势死卡深盘门槛甚至跨档升盘，并将让球方贴水焊死在 $\le 0.82 \sim 0.85$ 超低水**，说明做市商掌握更深层的战术克制或替补战力底牌，正在利用公开伤停恐吓散户、用真金白银封死赔付敞口（即 `AGENTS.md` 伤停不背锅律）。

## 二、盘赔微观指纹

1. **基本面利空与盘赔强硬逆向背离**：
   - `球队基本情况` 显示优势方存在主力缺阵或客战连败题材；
   - 亚盘拒绝退档，平博（`47`）与皇冠（`3`）全程将上盘贴水压制在 `0.78 ~ 0.86` 低水区间，铁板一块。
2. **三盘共振确认**：
   - 平博（`177`）欧指去水胜率稳居榜首且临盘 6 小时持续收紧（$\Delta_{\text{revert}} \le 0$）；
   - 大小球稳固在 `2.5 / 2.75` 中低水，进攻产出空间未被阉割。

## 三、落槌与次选防线

- **胜平负落槌**：100% 站在做市商真金白银设防一侧，坚决单挑或首选**让球优势方独赢**，将公开伤停直接定性为阻热道具；
- **让球防线**：首选让球方赢盘（让胜/让负穿盘），次选防净胜 1 球（让平）。

## 四、反证警戒线 (Falsifiers)

- **临盘防线瓦解证伪**：若临盘平博与皇冠突然退盘降档并将贴水推高至 $\ge 1.00$，说明真实知情资金正在撤离，超额设防证伪。
- **空心造势反例证伪**：若优势方遭遇毁灭性伤停（如缺阵 $\ge 8$ 人且锋线中轴全灭），做市商虽逆势连跳深盘但**贴水高挂满水或欧指平博滞涨分歧**，属于利用逆向心理的“空心造势出货”，严禁盲目追穿盘。
- **关联概念与战法**：[02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md)、[04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md)、[01-head-fake](01-head-fake.md)。
