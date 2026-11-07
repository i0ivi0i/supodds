---
type: Playbook
title: 深盘假摔驱赶冷平通杀型（Winkelmann 脉冲升盘满水 & 高平赔情绪驱赶雷达）
description: 强队初让半球/半一，中盘脉冲式跳档强升深盘并挂 >=1.05 超高满水造势，同时欧指平赔极端顶高（>=3.80~4.30）将散户驱赶至胜负两头，最终 0:0 闷平全盘通杀。
tags:
  - pulse-surge
  - high-draw-eviction
  - zero-zero-sweep
  - full-water-bait
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-07T00:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-08T00:00:00Z"
  method: actuarial-audit
sources:
  - id: winkelmann_2026_anomaly
    resource: ../raw/papers/2605.30209_识别异常赔率波动与市场动态.calibrated.md
    title: "Winkelmann et al. (2026) — Identifying Abnormal Odds Movements and Market Dynamics (arXiv:2605.30209)"
  - id: levitt_2004_bookmaker
    resource: ../raw/papers/2004_Levitt_NBER_w9422.calibrated.md
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial Markets? (NBER w9422)"
  - id: dimitriadis_2021_corp
    resource: ../raw/papers/2021_Dimitriadis_稳定可靠性图_CORP.calibrated.md
    title: "Dimitriadis, Gneiting & Jordan (2021) — Stable Reliability Diagrams for Probabilistic Classifiers (CORP, PNAS)"
not:
  - term: 强队升盘后临盘平博（47）与皇冠（3）将上盘贴水大幅压至 <=0.85 超低水且大球低水共振
    why: 做市商在升盘后用超低水封死穿盘赔付，属于真实实力升盘防穿而非满水悬空假摔。
    instead: 改按低水深盘超额设防正路落槌（参见 playbooks/04-tiered-defense-mismatch）。
  - term: 单纯因为欧指平赔 >=3.90 就机械排除平局
    why: 强弱悬殊盘口的高平赔常为做市商清空平局对冲池的情绪驱赶道具（Levitt 2004），平局处于筹码真空。
    instead: 当跳档升盘挂 >=1.05 满水悬空且下盘密防硬朗时，保留冷平通杀防线。
---

# 战法 11：深盘假摔驱赶冷平通杀型（脉冲升盘满水 & 高平赔情绪驱赶）

## 一、做市商精算机理

在强队（尤其是杯赛或客场作战的强队）面对密集防守下盘时，做市商为了彻底清空平局池的散户对冲筹码、实现胜平负、亚盘、大小球三线通杀，常采用**“脉冲升盘假摔 + 极端高平赔驱赶”**组合拳：
1. **亚盘脉冲跳档挂满水（Head-Fake Surge，Winkelmann 2026）**：初盘仅开半球（`-0.5`）或半/一（`-0.75`），中盘在无重大利好下突然跳档强升至一球（`-1.0`）甚至球半，但将让球方贴水高高挂在 `1.05 ~ 1.12` 超高满水。做市商毫无穿盘赔付顾虑，纯粹借跳档动作给散户营造“强队大胜屠杀”的视觉冲击。
2. **高平赔情绪驱赶雷达（Sentiment Eviction Radar，Levitt 2004）**：欧指平赔从 `3.50` 极端顶高至 `3.90 ~ 4.30+`，大小球被动拉升至 `2.75 / 3.0` 球高水。散户产生强烈的“平赔这么高绝不可能平、必然分胜负出大球”的错觉，资金被 100% 驱赶至强队独赢、让球穿盘与大球端，平局池沦为绝对筹码真空（占比 $< 8\%$）。

一旦比赛陷入僵局打出 `0:0` 或 `1:1` 闷平，做市商一次性通杀独赢热门、让球上盘与大球三路重注！

## 二、盘赔微观指纹

1. **跳档满水悬空**：
   - 亚盘中盘跨档强升（$\Delta_{\text{surge}}$ 跳档），但上盘贴水始终悬在 $\ge 1.05$ 满水，临盘拒绝杀水（或临盘闪退回原盘位）。
2. **平赔极端虚顶**：
   - 平博（`177`）与主流商业庄平赔同步推高至 `3.80 ~ 4.30+`，但受让方下盘防守数据硬朗、强队阵地战破密防效率低下。

## 三、落槌与次选防线

- **胜平负落槌**：识破高平赔驱赶障眼法，**首选或次选刚性狙击【平】（高倍冷平）**，绝不因平赔 $\ge 3.90$ 而机械排除平局；
- **让球防线**：锁定受让方 `+1` 让胜/让负（下盘全赢）；
- **比分参考**：重点防范 `0:0`、`1:1` 闷平。

## 四、反证警戒线 (Falsifiers)

- **升盘杀水真防证伪**：若强队升盘后，临盘平博与皇冠将上盘水位大幅下压至 $\le 0.85$ 超低水，且欧指胜赔同步压穿低位、大小球大球贴水压入低水，说明属于真实实力升盘防穿，假摔通杀假设立即证伪。
- **关联概念与战法**：[02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md)、[01-head-fake](01-head-fake.md)、[02-reverse-inducement](02-reverse-inducement.md)。
