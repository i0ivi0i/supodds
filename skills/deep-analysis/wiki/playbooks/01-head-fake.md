---
type: Playbook
title: 假摔震仓做阻型（Winkelmann 瞬态冲击 vs 持久位移）
description: 优势方中盘借利空题材退盘或挂满水制造弃守假象，临盘6小时断崖折返回踩初盘防线完成震仓赶筹。
tags:
  - head-fake
  - transient-shock
  - lineup-window
  - reversion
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
  - id: macri_2025_dynamic
    resource: ../raw/papers/2025_Macri_足球贝叶斯加权动态模型_arXiv.calibrated.md
    title: "Macri (2025) — Bayesian Time-Weighted Dynamic Models for Football Match Prediction (arXiv:2508.05891)"
not:
  - term: 临盘高水定格未回踩（Revert Ratio < 30% 且 t_latest >= 1.02）
    why: 平博（177/47）与主流亚盘同步退档并以高水收盘属于知情资金持久信息位移（真弃守），而非瞬态震仓。
    instead: 改判真实弃守，转向受让方下盘（参见 concepts/03-asian-handicap-and-euro-mapping 去泡沫与弃守辨析）。
  - term: 低流动性次级杯赛或友谊赛早盘孤立跳水
    why: 浅资金池单笔注码即可造成水位失真，不具备主流联赛做市商中盘赶筹、临盘收网的双向洗盘深度。
    instead: 按均势或次级避险降级处理（参见 playbooks/08-late-whipsaw-wash）。
---

# 战法 01：假摔震仓做阻型（Winkelmann 瞬态冲击 vs 持久位移）

## 一、做市商精算机理

依据 Winkelmann (2026) 状态空间模型与 Macri (2025) 离散时间信息整合理论，做市商在中盘（赛前 8h～3h）常利用公开伤停、轮换传闻或散户逆向情绪，故意制造**瞬态流动性冲击（Transient Liquidity Shock）**——将优势方盘口退半档或将贴水推上满水，制造“基本面崩盘、机构弃守”的恐慌假象，将不坚定筹码驱赶至受让方下盘。随后在临盘最后 6 小时（首发透明期）迅速杀回低水或复位初盘，收网通杀下盘。

## 二、盘赔微观指纹

1. **三时点两段位移（$t_0 \to t_{\text{ext}} \to t_{\text{latest}}$）**：
   - 前段位移 $\Delta_{\text{surge}} > 0$：优势方中盘遭遇断崖式退盘（如半球退平半）或贴水暴涨挂满水（$> 1.05$）；
   - 末段位移 $\Delta_{\text{revert}} < 0$：临盘 6 小时内亚盘与平博欧指断崖回落，终盘水位回踩甚至低于初盘防线（$P(t_{\text{latest}}) \le P(t_0)$）。
2. **机构分歧指纹**：
   - 商业机构（皇冠 `3`、Bet365 `8`）率先退档造势赶筹；
   - 尖锐标杆平博（`177/47`）与马会（`432/48`）变动迟缓，或在临盘率先反向收紧优势方赔付。
3. **三盘协同指纹**：
   - 大小球盘口与大球贴水保持坚挺，未随亚盘中盘退档而坍塌；Crown 波胆矩阵中优势方常规胜项（1:0、2:0、2:1）赔付紧锁。

## 三、落槌与次选防线

- **胜平负落槌**：首选直接锁定**优势方独赢**；
- **让球防线**：优势方净胜 1 球（让平）或完胜穿盘（让胜/让负穿盘），严禁在退半档震仓后过度逆向排除 OO-EPC 最高概率项。

## 四、反证警戒线 (Falsifiers)

- **未回踩证伪**：若临盘至开球前 $t_{\text{latest}}$ 水位始终停留在 $\ge 1.02$ 高位未能回踩初盘（$\Delta_{\text{revert}} \ge 0$），或平博（`177/47`）同步退盘并以高水定格，定性为**持久信息位移（真弃守）**，严禁强套假摔。
- **关联概念与战法**：[02-odds-timeseries-dynamics](../concepts/02-odds-timeseries-dynamics.md)、[04-tiered-defense-mismatch](04-tiered-defense-mismatch.md)、[08-late-whipsaw-wash](08-late-whipsaw-wash.md)。
