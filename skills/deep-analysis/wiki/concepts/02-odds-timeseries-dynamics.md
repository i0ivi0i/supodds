---
type: Concept
title: 全周期倍率时序动力学与三时点两段位移
description: 开球前五大时间窗口特征、物理时间戳绝对升序公理、三时点两段位移计算与四大微观做市形态。
tags:
  - timeseries
  - windows
  - delta-surge
  - delta-revert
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
    usage_count: 268
  - id: macri_2025_dynamic
    resource: ../raw/papers/2025_Macri_足球贝叶斯加权动态模型_arXiv.calibrated.md
    title: "Macri (2025) — Bayesian Time-Weighted Dynamic Models for Football Match Prediction (arXiv:2508.05891)"
  - id: levitt_2004_bookmaker
    resource: ../raw/papers/2004_Levitt_NBER_w9422.calibrated.md
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial Markets? (NBER w9422)"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-05T23:59:59Z"
not:
  - term: 用网页行号或“即/早”状态字面替代物理时间戳排序
    why: 源端常将多笔过程变盘均标为“即”，按行号读取会颠倒初盘 t0、极值拐点 t_ext 与终盘 t_latest 的因果方向。
    instead: 严格按变盘时间物理升序提取 t0 = min(t)、t_ext 与 t_latest = max(t) < T_kickoff。
  - term: 只看初终盘两头截面而丢弃日内极值拐点 t_ext
    why: 首末静态对比会抹平中盘升盘假摔或诱买拉升后再回吐的极值回吐率（Revert Ratio）。
    instead: 完整计算 Δ_surge、Δ_revert 与 Revert Ratio，结合 playbooks/01-head-fake 辨析瞬态冲击与持久位移。
---

# 全周期倍率时序动力学与三时点两段位移

## 一、做市商精算机理

赔率不是从“初盘”到“终盘”的一条直线。在开球前的数十小时内，做市商面对动态变化的伤停情报、散户从众情绪以及职业对冲基金的订单流，通过调整盘位与水位来实现**极小化最大净赔付损失（Levitt 2004）**。

源端数据库中的变盘流水常将开盘后的多笔过程变动全部标记为 `即`（即时状态）。因此，推演时必须执行**物理时间戳绝对升序公理（`ORDER BY 变盘时间 ASC`）**，并严格过滤开球后（$\ge T_{\text{kickoff}}$）的滚球数据：
- **初盘起点 $t_0 = \min(t)$**：时间最早的一笔，代表做市商纯数学模型的初始实力骨架；
- **日内极值拐点 $t_{\text{ext}}$**：开球前盘口跳档或水位达到最高/最低极值的过程节点；
- **最新定格终盘 $t_{\text{latest}} = \max(t) < T_{\text{kickoff}}$**：开球前最后一笔定格报价，代表信息完全透明后的最终风控底线。

由此定义**两段核心位移**：
$$\Delta_{\text{surge}} = P(t_{\text{ext}}) - P(t_0), \qquad \Delta_{\text{revert}} = P(t_{\text{latest}}) - P(t_{\text{ext}})$$

## 二、盘赔微观指纹：开球前五大博弈窗口

| 时间窗口 | 距开球时间 | 市场参与者与信息特征 | 做市商核心动作与审计重点 |
| :--- | :--- | :--- | :--- |
| **1. 初盘骨架期** | 开盘 ～ 赛前 24h | 散户资金极少，纯精算模型定价 | 确立整场比赛的实力基准坐标系（均势盘、中盘或深盘） |
| **2. 早盘试探期** | 赛前 24h ～ 8h | 亚欧先动机构（皇冠/澳彩/平博）试水 | 观察单家局部试水还是多家同向微调（早期伤停外溢） |
| **3. 中盘拉扯期** | 赛前 8h ～ 3h | 散户进场，豪门信仰与舆论发酵 | **脉冲假摔（Head-Fake）高发期**：警惕虚假升盘挂满水诱买 |
| **4. 临盘洗盘期** | 赛前 3h ～ 1h | 官方 22 人首发与替补敲定，信息透明 | 按 Macri (2025) 离散时间加权模型，核查首发公布后的水位急转 |
| **5. 终局出清期** | 赛前 1h ～ 开球 | 职业大单集中出清，假动作消化完毕 | 锁定 $t_{\text{latest}}$ 净赔付底线；最后 6 小时趋势绝对优先于早盘旧题材 |

## 三、四大经典微观变盘形态

1. **瞬态脉冲折返（Head-Fake，Winkelmann 2026）**：
   - 指纹：中盘出现单边脉冲式升盘或冲高水位（$\Delta_{\text{surge}}$ 显著），但在临盘迅速退回原盘位并大幅压水（$\Delta_{\text{revert}}$ 反向冲抵，$t_{\text{latest}} \le t_0$）。详见 [01-head-fake](../playbooks/01-head-fake.md)。
2. **持久阶梯位移（Step-Defense，Levitt 2004）**：
   - 指纹：盘位或水位呈现单调、连续的同向台阶下移（如半球 $0.95 \to 0.90 \to$ 平半 $0.82 \to$ 平手 $0.76$），中途无反弹（$\Delta_{\text{surge}}$ 与 $\Delta_{\text{revert}}$ 同向）。代表知情资金持续打入与做市商真实削减门槛。
3. **剧烈震荡洗盘（Volatility Wash）**：
   - 指纹：盘口在相邻两档之间来回跳动 4 次以上，水位高低剧烈交替。做市商通过双向震仓打乱散户持仓信心，驱使资金向中间平局或对立端分流。详见 [08-late-whipsaw-wash](../playbooks/08-late-whipsaw-wash.md)。
4. **死锁不动泄洪（Static Lock）**：
   - 指纹：胜负两头赔率或亚盘剧烈拉锯，唯独平赔或让平赔率全程死锁不动。死锁项往往是做市商精算完毕的安全对冲泄洪池。详见 [05-draw-compression-lock](../playbooks/05-draw-compression-lock.md)。

## 四、反证警戒线 (Falsifiers)

- **禁止伪造变盘节点**：源端数据库某机构只有 2 行变盘记录时，如实按 2 行分析，严禁为了凑齐“五阶段表格”而凭空编造中间时间戳。
- **禁止早盘锚定偏见**：当临盘 6 小时（$t_{\text{ext}} \to t_{\text{latest}}$）发生结构性反向折返时，早盘的旧叙事立即作废，严禁刻舟求剑沿用早盘方向。
- **关联概念与战法**：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)、[03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)。
