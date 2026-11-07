---
type: Playbook
title: 深盘高水派发出货与对攻穿盘解构型（Levitt 客场热门陷阱 & Feng 进球几何互锁）
description: 名气豪门（尤以客场深让 <=-1.0 为甚）升盘挂 >=1.00 满水派发筹码，临盘 6h 平博欧指滞涨反弹，配合 >=3.5 超大球释放受让方进球期望解构穿盘。
tags:
  - away-favorite
  - high-water-distribution
  - over-goals-shootout
  - late-rebound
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
  - id: feng_2017_goals
    resource: ../raw/papers/2017_Feng_英超赔率与动态进球分布_arXiv_v5.calibrated.md
    title: "Feng et al. (2017) — Premier League Odds and Dynamic Goal Distribution (arXiv)"
  - id: macri_2025_dynamic
    resource: ../raw/papers/2025_Macri_足球贝叶斯加权动态模型_arXiv.calibrated.md
    title: "Macri (2025) — Bayesian Time-Weighted Dynamic Models for Football Match Prediction (arXiv:2508.05891)"
not:
  - term: 临盘平博（177）热门胜赔继续单边下砸且亚盘（47）贴水从满水回压至 <=0.85 低水
    why: 做市商在临盘最后窗口完成杀水封口（delta_p_pin > 0 且 Δ_revert < 0），属于中盘洗盘后真实防穿。
    instead: 改按假摔回踩或深盘真防处理（参见 playbooks/01-head-fake 与 playbooks/04-tiered-defense-mismatch）。
  - term: 大小球收敛在 2.5/2.75 常规防守盘位且受让方预期进球极低
    why: 未出现 >=3.25/3.5 超大球开放对攻，受让方缺乏破门解构深盘的进攻期望。
    instead: 核查大小球卡口与净胜 1 球让平边界（参见 playbooks/06-ou-handicap-divergence）。
---

# 战法 07：深盘高水派发出货与对攻穿盘解构型

## 一、做市商精算机理

Levitt (2004) 实证表明，客场名气热门（Visiting Favorites）往往吸引超过 $68\%$ 的公众盲目注码，但实际赢盘率显著低于 $50\%$。当名气豪门（尤其是客场作战或强强对话）在亚盘从一球（`-1.0`）强升至一球/球半（`-1.25`），但**让球方贴水居高不下挂满水（$\ge 1.00 \sim 1.06$）**时，做市商并非在“升盘阻上”，而是顺应散户“豪门必穿”的狂热偏见，在最高赔付水位大口向散户派发（Distribution）上盘筹码。

同时，若大小球高开或飙升至 `3.25 / 3.5` 球超大球盘，依据 Feng (2017) 进球几何互锁原理，这意味着做市商明牌释放了**受让方下盘至少攻入 $1.2 \sim 1.5$ 球**的进攻期望。一旦受让方破门（进 1 球甚至 2 球），深让方想要赢盘必须攻入 3 至 4 球，穿盘防线在开放对攻中被彻底解构。

## 二、盘赔微观指纹

1. **深盘满水派发**：
   - 名气强队深让（$\le -1.0$），或中盘跳档升至 `-1.25 / -1.5`，但皇冠（`3`）与平博（`47`）上盘贴水长期挂在 $\ge 1.00$ 满水，拒绝杀水控赔。
2. **临盘 6 小时平博欧指反抽（$\Delta_{\text{revert}} > 0$）**：
   - 平博（`177`）热门独赢赔率在早盘压低后，于临盘最后 6 小时出现明显滞涨甚至逆势反弹回升（如从 `1.44` 反抽至 `1.51+`），受让方独赢赔率同步暴跌。
3. **超大球对攻解构**：
   - 大小球高开 `3.25 / 3.5` 球，指向高比分对攻而非单边零封屠杀。

## 三、落槌与次选防线

- **让球防线**：严禁单挑深盘让胜/让负穿盘！直接锁定**受让方 `+1 / +2` 让球胜出**或净胜 1 球（让平）；
- **胜平负落槌**：警惕开放对攻下的高比分冷门（如 `2:2`、`3:2`），双选必须做冷平或受让方爆冷对冲。

## 四、反证警戒线 (Falsifiers)

- **临盘杀水封口证伪**：若临盘平博欧指继续单边下砸（如跌破 `1.40`），且亚盘贴水从满水断崖回压至 $\le 0.85$ 低水、大小球控制在 `2.5 / 2.75` 常规盘位，说明做市商在临盘完成真金白银封口设防，派发假设立即证伪。
- **关联概念与战法**：[02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md)、[04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md)、[03-price-over-handicap](03-price-over-handicap.md)、[06-ou-handicap-divergence](06-ou-handicap-divergence.md)。
