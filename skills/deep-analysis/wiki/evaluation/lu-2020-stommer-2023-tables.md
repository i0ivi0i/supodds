---
x-id: 16-lu-2020-stommer-2023-empirical-tables
title: Lu & Lyu (2020) 时序交易黑马检测与 Stömmer (2023) 市场低效多源融合实证表（Evidence Sub-Concept）
type: Concept
description: 汇总 Lu & Lyu (2020) 4,669 场五大联赛时序盘口黑马识别（Odds 加权损失、热门稳定 vs 黑马临盘持续侵蚀特征）与 Stömmer (2023) 足球市场低效性、多源共识胜率提升及专家过度自信警示的样本、方程与边界。
tags:
  - dark-horse-detection
  - sequential-odds-erosion
  - market-inefficiency
  - multi-source-consensus
  - empirical-tables
status: stable
x-domain: football-betting-actuarial
x-parent: ../features/odds-timeseries-dynamics.md
sources:
  - id: lu_2020_dark_horse
    resource: "https://arxiv.org/abs/2008.00682v2"
    title: "Discovering indicators of dark horse of soccer games by deep learning from sequential trading data (arXiv:2008.00682v2, pp. 1–20, Eqs. 1–6, Tables 1–5, Figs. 1–9)"
    x-authors: "Liyao Lu & Qiang Lyu"
    year: 2020
  - id: stommer_2023_inefficiencies
    resource: "https://arxiv.org/abs/2303.16648"
    title: "Beating the average: how to generate profit by exploiting the inefficiencies of soccer betting (arXiv:2303.16648, pp. 1–25, Eqs. 1–18, Tables 1–6)"
    x-authors: "Ralph Stömmer"
    year: 2023
---

# Lu & Lyu (2020) 时序黑马检测与 Stömmer (2023) 市场低效多源融合实证表

## 一、Lu & Lyu (2020, arXiv:2008.00682v2) 核心实证与时序黑马机理

- **研究样本**：4,669 场欧洲顶级联赛比赛（英超 2007–2014、西甲 2008/2010–2014、法甲 2011–2014）的 Betfair 赛前 2 小时真实逐笔交易时序流（`240` 个采样时点 × `60` 维买卖挂单/撤单特征；PDF pp. 4–6, Tables 1–3）。
- **核心发现 1 — 静态低赔（Hot Horse）与黑马价值背离**：
  - 静态最低赔策略 $G_{\min}$ 仅能获得略高于 `50%` 的胜率（如 Microsoft Bing 2017 英超 232 场命中 125 场 = `53.88%`，但在 Betfair 净回报仅 `98.37%`；PDF p. 2, p. 9）。
  - 根因在于静态赔率与公开统计缺乏未公开伤停、更衣室士气等内幕信息，而做市商与知情大资金通过**赛前持续调价与交易流**将潜藏信息编码进时序轨迹（PDF pp. 2–3）。
- **核心发现 2 — 赔率加权目标与黑马检测增益**：
  - 论文提出赔率加权交叉熵损失 $\text{loss} = \frac{1}{B}\sum_{m=1}^{B}(\text{Odds}_y^m \cdot \mathcal{E}(\hat{y}^m)) + \lambda_1\mathcal{L}_1(\theta) + \lambda_2\mathcal{L}_2(\theta)$（Eq. 6, PDF p. 7），赋予中高赔黑马更高梯度权重。
  - 在 87 轮随机 10% 测试集（每轮 467 场）交叉验证下，`1-bet` 与黑马专属策略 `d-bet`（剔除与 $G_{\min}$ 相同的正路场次）平均单位回报均达 `~1.07`，显著跑赢 $G_{\min}$ 与 $G_{\text{rand}}$（`~1.00`；PDF pp. 9–11, Figs. 1–4）。
- **核心发现 3 — 热门 vs 黑马的时序微观指纹（§4.3, PDF pp. 12–17, Figs. 6–9）**：
  - **正路热门（Hot Horse）**：临盘特征曲线平稳、波动小、无持续逆向侵蚀。
  - **黑马爆冷（Dark Horse）**：临盘阶段呈现**持续方向性波动与热门端支持度侵蚀**（热门端买卖信号出现矛盾，而非热门端临近开球持续获得一致正向资金支持）。
- **本系统落点**：支撑 `false-favorite-trap.md` 与 `arbiter.py` 的**「中浅盘退档低水掩护真弃守（Sequential Downgrade Erosion）」**——当亚盘退档至中浅盘（$|h|\le 0.5$）且退档后并非超紧杀水（`ah_fair_water_gap > -0.05`）、同时欧指全周期深跌（`delta_p_fav_full <= -0.04`）且**近 3h 仍在持续抛售热门（`delta_p_fav_3h <= -0.01`）**、尖锐领跌（`lead_lag_gap <= -0.01`）、大小球同步退盘压小（`ou_line_shift < 0` 且 `ou_water_cooling > 0`），而反热门端在全周期与近 3h 持续吸筹时，严禁被退档后的表观低水误判为“去泡沫护盘”。

---

## 二、Stömmer (2023, arXiv:2303.16648) 核心实证与多源共识边界

- **核心数据（Table 3, PDF p. 12；§3.4 & §5, PDF pp. 13, 20–21）**：

| 预测方法 / 信息来源 | 单场胜率 $p$ | 来源与说明 |
| :--- | ---: | :--- |
| 随机猜测 | 33.33% | 基准三分类 |
| 足球专家/推介人（Tipster）直觉建议 | ~43% | 过度自信与叙事偏误（PDF pp. 12–13, [12, 16, 17]） |
| 主队获胜基准（Home Win） | 50.36%–50.42% | 德甲 1963/64–2021/22 长周期（Table 3, PDF p. 12） |
| 预测市场单独预测 | 52.69% | Spann et al. [12] |
| 博彩赔率单独预测 | 52.93% | Spann et al. [12] |
| 预测市场 + 博彩赔率共识 | **53.98%** | 双市场一致显著抬升命中率 |
| 预测市场 + 博彩赔率 + 独立信号三方共识 | **57.11%** | 多源独立信号叠加的实证上限 |

- **市场微结构警示（§5, PDF pp. 20–21）**：
  - 大机构/知情资金的集中仓位驱动不连续跳价，散户成交占比极低（文中类比 NYSE 散户交易量 `<2%`）；盲从媒体名气叙事或单一静态盘口容易落入羊群效应（herding）。
- **本系统落点**：强化**多市场独立共识（欧指尖锐/交易所 + 亚盘档位水位 + 大小球同步联动）**优先于单一静态盘口或伤停/名气叙事；在客场热门遭遇跨市场连续退档与持续抛售时，叠加主场结构性基准优势，避免盲从静态客胜最低赔。

---

## 三、关联概念与战法

- [全周期倍率时序动力学与三时点两段位移](../features/odds-timeseries-dynamics.md)
- [深盘高水派发出货与对攻穿盘解构型](../playbooks/false-favorite-trap.md)
- [欧亚双盘理论折算标尺与去泡沫/弃守双态辨析](../features/asian-handicap-euro-mapping.md)
- [多庄家群体智慧共识、离群错价套利与机器学习赔率锚定边界](../features/consensus-and-mispricing-arbitrage.md)
