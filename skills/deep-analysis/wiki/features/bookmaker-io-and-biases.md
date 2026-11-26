---
type: Concept
title: 做市商产业组织与散户行为偏误（Levitt 主动持仓模型与热手/赌徒谬误）
description: Levitt 的 NFL 竞赛选择与庄家期望毛利估算、Andrikogiannopoulou 与 Papakonstantinou 的足球投注偏误研究，以及本地净赔付审计。
tags:
  - levitt-net-payout
  - active-position-taking
  - bettor-biases
  - hot-hand-fallacy
  - gamblers-fallacy
  - draw-longshot-bias
status: stable
generated:
  by: "antigravity/ce-work"
  at: "2026-11-26T06:15:00Z"
verified:
  - by: process:okf-v0.2-refactor-audit
    at: 2026-11-15T17:54:50.284Z
    method: "迁移内容保真、YAML与互链核验；非预测盲测或人工审核"
sources:
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Levitt — How Do Markets Function? An Empirical Analysis of Gambling on the National
  \ Football League (NBER w9422, 2002 年 12 月稿, pp. 1–42, Tables I–VI,
  \ Figures I–IV)"
    x-authors: "Steven D. Levitt"
    year: 2004
  - id: andrikogiannopoulou_2011_bias
    resource: https://crete.aueb.gr/2012/papers/papers%20more%20recent/Andrikogiannopoulou.pdf
    title: "Andrikogiannopoulou & Papakonstantinou (2011) — Market Efficiency and Behavioral\
  \ Biases in the Sports Betting Market (2011 年 5 月工作稿, pp. 1–33, Tables 1–7)"
    x-authors: "Angie Andrikogiannopoulou & Filippos Papakonstantinou"
    year: 2011
  - id: dmochowski_2026_profit_bias
    resource: https://arxiv.org/abs/2609.06739v1
    title: "Dmochowski (2026) — The profit-bias identity in sports betting: bookmaker profit as the public's prediction error (arXiv:2609.06739v1, pp. 1–23, Eq. 10 & S5, Figs. 2–5)"
    x-authors: "Jacek P. Dmochowski"
    year: 2026
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 把做市商当成追求 50-50 双边注额平衡的金融撮合中介（Market-Clearing Broker）
    why: Levitt 的 NFL 竞赛选择存在冷热偏向，论文在明确假设下估算庄家偏离平衡账本可以提高期望毛利。
    instead: "用净赔付恒等式评估各赛果敞口并记录筹码假设，参见 [reverse-inducement](../playbooks/reverse-inducement.md)
  \ 与 [false-favorite-trap](../playbooks/false-favorite-trap.md)。"
  - term: 将纯赔率去水算法（OO-EPC）混同于散户筹码集中度模型
    why: 去水概率根据报价估算，真实筹码分布须另有注额数据。
    instead: "先通过 [de-vigging-oo-epc](de-vigging-oo-epc.md) 获取去水基准概率，再在本卡框架下评估筹码拥挤度与净赔付敞口。"
  - term: 仅凭“公众单边热爱热门”就断定庄家必杀热门，或直接拿池化投注份额相关性推断庄家收割
    why: Dmochowski (2026, pp. 4, 8–9) 证明公众倾向 λ 必须在伴随对应调水 θ 时才能创造超额毛利（θ=0 则超额利润归零）；且 1,139 场混杂热门身份的池化相关性属于辛普森悖论，按庄家看高方分组后完全消失。
    instead: "必须在同一场内同时核对尖锐与商业报价是否存在一致调水 θ 及方向性位移，按主热/客热分层隔离辛普森混杂后再判断诱杀敞口。"
---

# 做市商产业组织与散户行为偏误（Levitt 主动持仓模型与热手/赌徒谬误）

> 本卡区分 NFL 让分竞赛的选择份额、足球胜平负的实际投注样本，以及本地用于检查单场敞口的净现金流模型。

---

## 一、核心理念与做市商精算机理

### 1.1 博彩市场 vs 金融市场的制度鸿沟：做市商为何拒绝平衡账本？

平衡账本是比较基准。两端按等额下注、每次输掉 110 或净赢 100 时，无走水口径下，庄家每 100 单位名义赢利基数的期望毛利为 5.0%。[^levitt_2004_bookmaker]

Levitt（常引 2004；此处据 NBER w9422）比较平衡账本与主动承担头寸的定价机制（PDF 第 3–11 页）。[^levitt_2004_bookmaker]
1. 样本为 2001–2002 NFL 让分选赛竞赛，285 名参赛者在 242 场比赛上作出 19,770 次等权选择（第 12–14 页）。
2. Table II 排除 6 场零让分比赛后为 19,201 次选择（第 38 页）。这是竞赛选择，单场选中没有直接现金结算。
3. 作者假设竞赛选择份额能代表实际市场分布，并且参与者的汇总偏好不能提供盘口之外的额外信息。

在上述假设下，Table II 推得选手预期赢盘率为 **49.45%**（PDF 第 21 页）。[^levitt_2004_bookmaker]
- 基准为 **5.0%**，按原文名义基数计算，非按每 110 单位实际风险金额计算。
- 代入得 $0.5055\times110-0.4945\times100=6.155$，原文取 **6.16%**，相对增加约 **23%**。
- 两个毛利数字均为估算。

### 1.2 三项市场的赛果条件净赔付恒等式

**【本地策略】** 下式是本地按单一足球三项互斥赛果、同一结果各注同一含本赔率推得的现金流恒等式，不是 Levitt 原式；多价格成交应逐笔汇总实际支付额。

设某场比赛总投注池金额为 $V$，赛果 $i \in \{\text{主胜}, \text{平局}, \text{客胜}\}$ 的十进制赔率为 $O_i$，市场上押注在赛果 $i$ 上的筹码金额占比（筹码集中度）为 $w_i$（满足 $\sum_i w_i = 1$）。当赛果 $i$ 打出时，庄家需要支付的总奖金为 $V \cdot w_i \cdot O_i$，庄家的**净赔付（Net Payout，即庄家净亏损）**为：

$$\text{NetPayout}_i = V \cdot \left(O_i \cdot w_i - 1\right), \qquad \text{BookmakerProfit}_i = V \cdot \left(1 - O_i \cdot w_i\right)$$

在本节的结算假设下，$O_i w_i>1$ 时该结果出现会使本市场净亏损。
- **【假设数值算例】低赔热门**：以 $O_{\text{fav}}=1.45$、$w_{\text{fav}}=82\%$ 为例，乘积为 $1.189$，该结果兑现时净亏损为总奖池的 $18.9\%$。
- **【假设数值算例】同一奖池的其他两端**：平局赔率 $4.30$，筹码占 $12\%$；客胜赔率 $7.00$，筹码占 $6\%$。
  - 若打出平局：$O_{\text{draw}} \times w_{\text{draw}} = 4.30 \times 0.12 = 0.516 < 1$，庄家该赛果下的净收入为总奖池的 **$48.4\%$**（未扣运营成本）。
  - 若打出客胜：$O_{\text{dog}} \times w_{\text{dog}} = 7.00 \times 0.06 = 0.420 < 1$，庄家该赛果下的净收入为总奖池的 **$58.0\%$**（未扣运营成本）。

**【本地策略】** 当报价与假设的筹码拥挤方向背离时，分别检查三端条件净赔付。缺少真实注额时，赔率本身不能唯一反推筹码占比、赛果概率或庄家意图。

### 1.3 个体散户的微观认知偏误

欧洲线上庄家的样本覆盖 **2005 年 10 月至 2009 年 5 月、100 名随机抽样投注者、10,852 场唯一足球比赛**（PDF 第 8 页）及 **22,118 笔终场胜平负投注**（第 29 页 Table 3）。Table 7 的 32,556 条为赛果级观测（第 33 页）。[^andrikogiannopoulou_2011_bias]

作者报告热门主胜与客胜相对少押，长赔平局相对多押。Table 5 最长赔平局组的隐含概率为 0.181，实际频率为 0.152，平均实现收益为 −25.029%（PDF 第 31 页）。论文把近期球队战绩相关偏见列为后续研究（第 20 页）。[^andrikogiannopoulou_2011_bias]

---

## 二、数学模型、定理与核心公式推导

### 2.1 Levitt (2004) 做市商预期利润与主动持仓模型

令 $p$ 为热门赢盘概率、$f$ 为资金押在热门的比例、$v$ 为输方多付的佣金。无走水、名义注额固定时，庄家获胜概率按投注份额加权为 $(1-p)f+p(1-f)$。原文 Eq. (1)–(2)（PDF 第 9 页）给出：[^levitt_2004_bookmaker]

$$E[\Pi]=(2+v)(f+p-2pf)-1=\frac v2+(2+v)(f-\tfrac12)(1-2p).$$

当 $f=1/2$ 或 $p=1/2$ 时，期望毛利为 $v/2$。若 $f>1/2$ 且 $p<1/2$，在模型条件内毛利高于该基准。模型未给单场足球注额或结算结果。

### 2.4 Dmochowski (2026) 三通道利润-偏误恒等式、辛普森悖论与 Goldilocks Zone

Dmochowski 将 Levitt (2004) 推广至允许注额比例与赛果相关的情形（Eq. 10 对称抽水；Prop. S1 Eq. S5 非对称抽水），精确把庄家预期毛利率拆为三通道（PDF pp. 4, 19–21）：[^dmochowski_2026_profit_bias]

$$\mathbb{E}[\pi(s)] = h + D\,\theta(s)\,\lambda(s) + D\,F_m(s)\bar{F}_m(s)\,\delta(s)$$

其中 $h=(1-\phi_h\phi_v)/D$ 为均衡抽水，$D=2+\phi_h+\phi_v$，调水偏移 $\theta=p^*-\bar{F}_m$，公众倾向 $\lambda=b_h-p^*$，协方差偏误 $\delta=b_{h,L}-b_{h,W}$；当 $\delta=0$ 时退化为 Levitt 原式。**推论 2 与 3** 表明：仅有公众倾向（$\theta=0$）或仅有调水（$\lambda=0$）均产生零超额毛利。实证 1,139 场 MLB 让分盘发现：池化样本 $\hat{\delta}=+5.8\text{ pp}$（$p=0.0004$）属**辛普森悖论**，按庄家看高方分组后完全消失（主热 $-1.5\text{ pp}, p=0.51$；客热 $+0.6\text{ pp}, p=0.79$）；且虽有 `+29.6 pp / -24.5 pp` 强烈热门倾向，因无对应调水（上界 $\le 3.7\text{ pp}$），实得毛利 `5.20%`（95% CI `[0.88%, 9.35%]`）与均衡抽水 `4.39%` 无显著差异（Fig. 2, 5）。**Prop. 5（Goldilocks Zone，pp. 5–7）** 进一步限定仅当盘口处于概率尾部（$F_m<\tau$ 或 $F_m>1-\tau$）时，庄家与理性小额反向方才存在双赢区间（详表见 [dmochowski-clegg-liang-grady-ren-tables](../evaluation/dmochowski-clegg-liang-grady-ren-tables.md)）。[^dmochowski_2026_profit_bias]

### 2.2 Levitt (2004) 实证回归与方向

Table I 回归热门选择份额，Table II 报告各类选择份额及赢盘率，Table VI 检验汇总偏好是否改善预测（PDF 第 37–38、42 页）。Eq. (1)–(3) 是做市商期望利润模型。[^levitt_2004_bookmaker]

### 2.3 Andrikogiannopoulou & Papakonstantinou (2011) 市场偏误回归

Table 6 以赛果指示变量为因变量。Table 7 以赛果指示减去终盘隐含概率为因变量，含赛果与赔率分组变量及交互项，标准误按比赛聚类（PDF 第 32–33 页）。个体检验使用下注时赔率（第 16–20 页）。[^andrikogiannopoulou_2011_bias]

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> Levitt 的 Tables I–VI 与 Figures I–IV，以及 Andrikogiannopoulou 与 Papakonstantinou 的 Tables 1–7，见同源证据卡。
> - **实证全表与分布图**：[levitt-2004-andrikogiannopoulou-2011-tables](../evaluation/levitt-2004-andrikogiannopoulou-2011-tables.md)

---

## 四、定价应用与事后审计

### 4.1 赛前十步推演中的“Levitt 净赔付审计”与“热手反诱盘雷达”

**【本地策略】** 初盘把主客、冷热和让球方向分开记录。用市场时序、大小球和亚盘检查筹码拥挤假设，并分别说明热门、平局、冷门兑现时的净赔付。连胜、名气和伤停只作为待检验的叙事；长赔平局是否有额外风险须按同一场的赔率和概率判断。

### 4.2 赛后复盘中的“学术四问”审计落点

- 筹码集中是观察还是假设？实际市场能否检验？
- 盘赔是否给出与筹码假设一致的调水 $\theta$ 与反证（拒绝仅有公众倾向 $\lambda$ 的单边臆断）？
- 是否误把 NFL / MLB 二项让分选择当成足球三项胜平负投注（并核验是否受池化辛普森混杂影响）？
- 是否把近期战绩或单次赛果当成可复现的定价规律？

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **无真实注额账本时的“假设标注铁律”**：
   **【本地策略】** 没有真实注额时，契约卡必须把筹码份额标为假设，记录数据、推断与反证。
2. **反教条边界：并非所有大热热门都会爆冷（禁止孤立死阈值）**：
   Levitt Table II 的热门赢盘率为 48.5%（NFL 竞赛样本）；Dmochowski（PDF p. 13）实证亦来自 MLB $\pm 1.5$ 两项让分而非足球三项 1X2，且证明无对应调水时单纯公众偏向热门并不会自动制造超额杀盘利润，足球 1X2 独赢须结合欧亚调水与去水位移单独评估。[^levitt_2004_bookmaker][^dmochowski_2026_profit_bias]
3. **关联概念与战法路由**：[de-vigging-oo-epc](de-vigging-oo-epc.md)、[handicap-tier-taxonomy](handicap-tier-taxonomy.md)、[odds-timeseries-dynamics](odds-timeseries-dynamics.md)、[scoring-and-bias-firewall](../evaluation/scoring-and-bias-firewall.md)、[reverse-inducement](../playbooks/reverse-inducement.md)、[false-favorite-trap](../playbooks/false-favorite-trap.md)、[deep-water-resistance](../playbooks/deep-water-resistance.md)。

---

## 六、学术原典脚注与物理页码原句锚点


[^levitt_2004_bookmaker]: Levitt，NBER w9422，2002 年 12 月稿，PDF 第 9–10、12–14、21、37–42 页。见 [原典核对表](../evaluation/levitt-2004-andrikogiannopoulou-2011-tables.md)。
[^andrikogiannopoulou_2011_bias]: Andrikogiannopoulou & Papakonstantinou（2011 年 5 月工作稿），PDF 第 8、16–20、29、31–33 页。见 [原典核对表](../evaluation/levitt-2004-andrikogiannopoulou-2011-tables.md)。
[^dmochowski_2026_profit_bias]: Dmochowski (2026), *The profit-bias identity in sports betting*, `arXiv:2609.06739v1`, PDF pp. 1, 4–13, 19–21；实证全表见 [dmochowski-clegg-liang-grady-ren-tables](../evaluation/dmochowski-clegg-liang-grady-ren-tables.md)。
