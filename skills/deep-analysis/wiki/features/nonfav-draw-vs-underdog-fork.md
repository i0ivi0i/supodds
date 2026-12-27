---
type: Concept
title: 弃热后条件二元分叉（平局 vs 受让独赢微观结构与因果先验偏移）
description: 确认弃掉市场热门后，在平局与受让独赢之间按亚盘跨档动作与欧指概率净流向差做条件概率分叉核对，替代静态低赔或口头猜测。
tags:
  - nonfav-fork
  - draw-vs-underdog
  - ah-line-shift
  - probability-flow
  - conditional-logit
  - bookmaker-payout
status: stable
generated:
  by: "antigravity/ce-work"
  at: "2026-12-24T05:00:00Z"
verified:
  - by: process:causal-walkforward-audit
    at: "2026-12-24T02:08:00Z"
    method: "真实赛前时钟严格因果 expanding+3h embargo 样本外验证（n_real_nonfav=66, n_oos=46, brier_delta=-0.004433, logloss_delta=-0.008096, oos_hit=65.2% vs market_cond=52.2%，无死尺子参数；非人工审核）"
sources:
  - id: feng_2017_goals
    resource: https://arxiv.org/abs/1604.03614v5
    title: "Feng, Polson & Xu (2017) — The Market for English Premier League (EPL) Odds (arXiv:1604.03614v5)"
    x-authors: "Guanhao Feng, Nicholas Polson & Jianeng Xu"
    year: 2017
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2003.09384
    title: "Constantinou (2022) — Investigating the efficiency of the Asian handicap football betting market with ratings and Bayesian networks (arXiv:2003.09384)"
    x-authors: "Anthony C. Constantinou"
    year: 2022
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Steven D. Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National Football League (NBER Working Paper 9422)"
    x-authors: "Steven D. Levitt"
    year: 2004
  - id: goto_2026_oo_epc
    resource: https://arxiv.org/abs/2604.17194
    title: "Goto, Takeishi & Yairi (2026) — Forecast Sports Outcomes under Efficient Market Hypothesis (arXiv:2604.17194)"
    x-authors: "Goto, Takeishi & Yairi"
    year: 2026
not:
  - term: 在未先完成「是否弃热门」的物理盘口审定前，直接拿条件分叉概率替代三项全概率去强翻正路热门
    why: 本概念刻画的是条件概率 P(平 | 非热门) 与 P(受让独赢 | 非热门)，而非边缘概率 P(非热门)；将其直接当作翻盘开关会误杀真防正路局。
    instead: "先按三盘物理证据、欧亚折算与战法树判定是否解绑市场热门；仅在热门已确认失守或进入非热门双端对质时，启用本卡分叉锚定（参见 [asian-handicap-euro-mapping](asian-handicap-euro-mapping.md) 与 [false-favorite-trap](../playbooks/false-favorite-trap.md)）。"
  - term: 看到市场去水概率中受让独赢略高于平局、或看到高大小球静态盘口，就直接排除平局
    why: 即使市场先验中 p_DOG > p_D，在亚盘死卡原档且欧指概率净流向偏平局的弃热局中，平局往往仍是庄家在亚盘半赔/走水与 1X2 通杀下的最小赔付落点。
    instead: "以平博条件对数赔率比 ln(p_D / p_DOG) 为基准，联合核对亚盘是否跨档、欧指概率净流向差及 supodds-mcp 返回的因果 nonfav_fork 条件概率。"
  - term: 将本概念的二元分叉写成固定阈值或硬编码权重
    why: 写死魔数会退化为刻舟求剑；不同联赛阶段与赔率水位下偏移幅度需随真实赛前样本严格因果更新。
    instead: "由 supodds-mcp 在真实赛前时钟与 3 小时隔离窗口内，用嵌套交叉验证 L2 先验偏移逻辑回归动态估计参数并仅在因果 OOS Brier 与 Log-Loss 双优时启用。"
  - term: 在 nonfav_fork.fork_lean 或 Venn-Abers 已指向平局时，既不加审辨就凭单一 `ah_flat=false` 二次手算乱翻，也反过来把 1 维平博 VA/nonfav_fork 当成一票否决高赔受让独赢的死尺子
    why: 两端都是误区：① 真实冷门样本中平局基率偏高，单凭 `ah_flat=false` 或轻度负向 `flow_diff` 无跨盘支撑就手算翻盘会造成双重计算误杀平局；② 但 `VA` 与回退态 `nonfav_fork` 本质仅是**平博 1 维原始欧赔先验**，完全看不见亚盘满水空壳、受让极低水保护与澳彩等亚洲锐利哨兵独压受让的跨市场信息——高赔受让方在 1 维平博先验上天然低于平局，若写成“有 VA 平局支配就禁选受让独赢”等于永久封死高赔冷门爆冷。
    instead: "将 `nonfav_fork` 与 `VA` 视为单源条件参考锚而非一票否决死尺子：缺独立跨盘支撑时不凭单一 `ah_flat=false` 乱翻；但当多机构跨盘实证（如亚盘零热门低水满水空壳 + 全网压死受让极低水 + 亚洲哨兵显著压低受让独赢 + 大小球拒配合）指向庄家严防受让方爆冷时，允许大模型平权比较「受让独赢 vs 平局」，绝不因平博高赔或 1 维 VA 偏平就剥夺受让独赢的首选或次选资格。"
---

# 弃热后条件二元分叉（平局 vs 受让独赢微观结构与因果先验偏移）

## 一、第一性原理：两阶段条件分解

在足球 1X2 市场中，三项全概率可严格分解为“热门是否打出”与“若热门未打出，结果落入平局还是受让独赢”两个正交层级：[^feng_2017_goals][^goto_2026_oo_epc]

$$P(Y) = P(\text{FAV}) + \bigl(1 - P(\text{FAV})\bigr)\cdot\Bigl[P(\text{DRAW}\mid\neg\text{FAV}) + P(\text{DOG}\mid\neg\text{FAV})\Bigr]$$

- **降维本质**：在有限真实赛前样本下，直接在 14–17 维特征空间做三分类残差容易因自由度过高（数十个参数）被平博先验的信噪比淹没；将焦点收束到**条件二元分叉** $P(\text{DRAW}\mid\neg\text{FAV})$ 后，仅需估计 3 个标量参数（截距 + 2 个正交物理维度），估计方差大幅收敛且完全保持主客互换对称性。[^constantinou_2022_ah_1x2][^levitt_2004_bookmaker]

## 二、跨分裂稳健的两条物理微观规律

在主客对称的 $(\text{FAV}, \text{DRAW}, \text{DOG})$ 坐标下，以下两条盘口信号与平博条件基准 $\ln(p_D / p_{\text{DOG}})$ 构成低维正交分叉锚：

1. **亚盘跨档动作（`ah_flat`: $|\Delta h_{\text{AH}}| = 0$ vs $|\Delta h_{\text{AH}}| \ge 0.25$）**：
   - **死卡原档（`ah_flat = true`）**：庄家全程拒绝向受让方退让盘口档位（常见于浅盘平半死卡拒退平手、或平手盘试升即退回原位）。一旦热门失守，平局在亚盘仅赔半水或走水、而在 1X2 市场通杀胜负两头筹码，在条件基准上向**平局**提供额外正向偏移。[^constantinou_2022_ah_1x2][^levitt_2004_bookmaker]
   - **跨档变盘（`ah_flat = false`）**：仅表示**不再享有死卡原档的额外平局红利**（归零红利项，而非施加负向惩罚）；它**绝不等于“该场必出受让独赢”**——当市场条件基准（`fork_lean == "D"`）或 Venn-Abers 校准仍偏向平局且近 3h 受让独赢未获净流入时，严禁凭 `ah_flat = false` 强行把平局改选成受让独赢。
2. **欧指概率净流向差（`flow_diff` $= \Delta p_{\text{DRAW,full}} - \Delta p_{\text{DOG,full}} = 2\,\Delta p_{\text{DRAW,full}} + \Delta p_{\text{FAV,full}}$）**：
   - 依概率守恒恒等式 $\Delta p_{\text{FAV}} + \Delta p_{\text{DRAW}} + \Delta p_{\text{DOG}} = 0$，无需额外采集字段即可精确计算离开热门的份额（或在欧指推高热门时两端的抗跌强度）究竟净流向平局还是净流向受让独赢。[^goto_2026_oo_epc]
   - `flow_diff` 仅作为**小权重连续微调项**输入因果模型（轻度负值如 `-1pp ~ -4pp` 仅微调不到 `1pp`）；避免脱离跨盘证据把单一全周期 `flow_diff < 0` 机械当作翻盘开关，但也绝不用 1 维平博先验去封杀跨市场多机构共振指向受让独赢的真实信号。

## 三、因果先验偏移估计与实操用法（`conformal_predict_1x2.nonfav_fork`）

`supodds-mcp` 的 `conformal_predict_1x2` 在传入 `market_features` 时零额外轮次同步返回 `nonfav_fork` 诊断块：

$$\operatorname{logit}\hat P(\text{DRAW}\mid\neg\text{FAV}) = \ln\!\left(\frac{p_D}{p_{\text{DOG}}}\right) + \hat\alpha + \hat\beta_1 \cdot \mathbb{I}(|\Delta h_{\text{AH}}| = 0) + \hat\beta_2 \cdot (\Delta p_{\text{DRAW,full}} - \Delta p_{\text{DOG,full}})$$

- **严格因果门禁**：参数 $(\hat\alpha, \hat\beta_1, \hat\beta_2)$ 仅在真实赛前时钟非热门样本上经 expanding + 3 小时隔离窗口与嵌套 L2 选择动态拟合；仅当样本外 `brier_delta < 0` 与 `logloss_delta < 0` 双达标且满足 3 小时因果截止时 `eligible = true`，否则诚实回退至平博条件基准（`fork_shift_logit = 0.0`）。
- **与大模型博弈协同（防双重计算，也防 1 维平博 VA 死尺子封杀高赔爆冷）**：当第 1–8 步物理盘口、战法树与三端对质已确认弃掉 `market_top1` 时，将 `nonfav_fork` 与 `venn_abers` 作为**1 维平博单源条件参考锚**，与跨市场多机构实证联合裁决：
  - **防无证二次手算**：若仅有 `ah_flat=false` 或轻度 `flow_diff < 0` 而无独立跨盘受让保护支撑，不脱离模型凭口头直觉乱翻；
  - **防 1 维平博死尺子（高赔受让独赢平权通道）**：`VA` 与回退态 `nonfav_fork` 只看平博单家原始欧赔、对亚盘水位与多机构分歧盲视（高赔受让方在 1 维先验上必然低于平局）。当存在**独立于平博 1 维欧赔的跨市场受让爆冷实证**——例如多机构亚盘热门零低水满水空壳且全网压死受让极低水、叠加非平博锐利哨兵（如澳彩欧指受让独赢显著压低于平博/欧洲同行且亚盘受让极低水）或近 3h 尖锐资金反灌受让——严禁以“平博高赔”或“1 维 VA 平局支配”一票剥夺受让独赢的首选/次选资格，须由大模型在「受让独赢 vs 平局」之间平权对质落槌。

## 四、关联知识与原典锚点

- **关联页面**：[de-vigging-oo-epc](de-vigging-oo-epc.md)、[asian-handicap-euro-mapping](asian-handicap-euro-mapping.md)、[goal-processes-skellam](goal-processes-skellam.md)、[price-over-handicap](../playbooks/price-over-handicap.md)、[false-favorite-trap](../playbooks/false-favorite-trap.md)、[reverse-inducement](../playbooks/reverse-inducement.md)。

[^feng_2017_goals]: Feng, Polson & Xu (2017)，arXiv:1604.03614v5，Skellam 净胜球分布与 $P(D=0)$ 平局质量同总进球强度的耦合。
[^constantinou_2022_ah_1x2]: Constantinou (2022)，arXiv:2003.09384，亚盘让球结算结构与 1X2 跨市场均衡比较。
[^levitt_2004_bookmaker]: Steven D. Levitt，NBER Working Paper 9422，做市商净赔付极小化与公众偏误剥削机制。
[^goto_2026_oo_epc]: Goto, Takeishi & Yairi (2026)，arXiv:2604.17194，OO-EPC 无偏三项去水概率基准。
