---
type: Concept
title: OO-EPC 等置信收益去水与概率主权基准
description: 东京大学 Goto (2026) OO-EPC 凸优化去水算法、抽水溢价审计与去水概率主权判定准则。
tags:
  - oo-epc
  - de-vigging
  - overround
  - probability-dominance
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-07T00:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-08T00:00:00Z"
  method: actuarial-audit
sources:
  - id: goto_2026_oo_epc
    resource: ../raw/papers/2604.17194_Forecast_Sports_Outcomes_under_EMH_Odds_Only_Models.calibrated.md
    title: "Goto (2026) — Forecast Sports Outcomes under EMH: Odds-Only Equal-Profitability Confidence (arXiv:2604.17194)"
    usage_count: 268
  - id: dimitriadis_2021_corp
    resource: ../raw/papers/2021_Dimitriadis_稳定可靠性图_CORP.calibrated.md
    title: "Dimitriadis, Gneiting & Jordan (2021) — Stable Reliability Diagrams for Probabilistic Classifiers (CORP, PNAS)"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-05T23:59:59Z"
not:
  - term: 心算或比例归一替代 devig_oo_epc
    why: 比例归一忽略庄家在长尾高赔端承担的巨大赔付方差（Favorite-Longshot Bias），且大模型心算极易引入主观迎合偏差。
    instead: 强制调用官方 sports-math 工具 devig_oo_epc 获取无偏去水概率与抽水率（Margin）。
  - term: 单凭欧指 OO-EPC 去水概率直接拍板最终 1X2 结论
    why: OO-EPC 仅反映 1X2 单市场隐含共识，无法单独识别欧指降赔引流而亚盘拒不升档的跨市场出货。
    instead: 对照 concepts/03-asian-handicap-and-euro-mapping 与 playbooks/03-price-over-handicap 做欧亚三盘联审。
---

# OO-EPC 等置信收益去水与概率主权基准

## 一、做市商精算机理

博彩机构开出的胜平负赔率 $(O_{\text{主}}, O_{\text{平}}, O_{\text{客}})$ 并非无偏概率倒数，而是叠加了非对称风险溢价与抽水（Overround / Margin）的报价。大语言模型不具备高精度凸优化浮点运算能力，若在推演中心算去水概率，极易产生两类系统性失真：
1. **迎合偏见（Confirmation Bias）**：为迎合主观倾向捏造虚高概率；
2. **长尾冷门偏差（Favorite-Longshot Bias, FLB）**：简单按比例归一（Proportional Normalization）假设庄家在热门与冷门上均匀抽水，忽视了庄家在长尾高赔端承担的巨大赔付方差。

本系统统一采用东京大学 Shota Goto (2026) 提出的 **OO-EPC（Equal-Profitability Confidence）** 模型：
- 庄家扣减抽水并非等比均摊，而是依据各赛果项的标准误差 $SE_i = \sqrt{1 - \pi_i}$ 进行等置信度回退扣减；
- 低赔热门端方差极小、抽水率低，高赔长尾端方差极大、风险溢价高；
- 扣减后的三项无偏隐含概率严格满足全概率公理：$\pi_{\text{主}} + \pi_{\text{平}} + \pi_{\text{客}} = 1.000000$。

## 二、盘赔微观指纹与工具调用

在推演第 4 步（欧洲指数分析）提取核心做市机构（平博 `177`、威廉希尔 `115`、立博 `82`、Bet365 `281`、澳彩 `80`、皇冠 `545`）的初盘与最新盘后，必须调用官方 `sports-math` MCP 工具 `devig_oo_epc`：

```python
call_mcp_tool(
    ServerName="sports-math",
    ToolName="devig_oo_epc",
    Arguments={"home_odds": 2.10, "draw_odds": 3.40, "away_odds": 3.55}
)
```

拿到返回的 `probabilities`、`percentages` 与 `margin` 后，按以下三层指纹审计：
1. **抽水率（Margin）风控指纹**：
   - 五大联赛主流商业机构常规抽水在 `4.0% ~ 6.5%`（平博尖锐账本在 `2.0% ~ 3.0%`，中国体彩 `1129` 高达 `11.5% ~ 12.5%`）；
   - 若商业机构单场抽水异常拉升至 `8.0%+`，说明做市商对该场基本面信息透明度存疑，主动提高全盘防守安全垫；
   - **体彩 vs 平博返还率断层校验**：体彩（88% 返还率）表面赔率低于平博（97.5% 返还率）属于数学常态，必须先经 `devig_oo_epc` 剥离抽水断层，比较两者的**去水隐含概率差**，严禁拿未去水的表面赔率差直接判定设防。
2. **抽水压缩 vs 真实概率位移**：
   - 若某机构初盘至终盘三项赔率表面微调，但去水后三项隐含概率变化全部 $|\Delta P_{\text{devig}}| < 1.0\%$，定性为做市商在开球前常规压缩返还率（Margin Compression），严禁过度解读为单边诱盘或阻盘。
3. **去水胜率第一主权（Probability Dominance）**：
   - 凡平博（`177`）终盘 OO-EPC 去水真实胜率依然位居三项第一（$\ge 38\% \sim 40\%$），且亚盘仍维持让球或平手门槛，说明优势方依然掌握基本面与资金主权，严禁因临盘小幅退水或剪刀差将其机械排除出候选篮子。

## 三、落槌与次选防线

- **破除散户半数错觉**：当主胜表面赔率为 `2.10` 时，散户常直觉认为主队胜率过半；而 OO-EPC 去水后真实胜率仅为 `46.06%`，平负合计（不败率）高达 `53.94%`。推演必须以去水真实胜率检验亚盘让球门槛是否深开或浅开。
- **跨市场几何对齐**：将平博与主流欧指的 OO-EPC 去水胜率对照 [03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md) 中的 7 级公允折算标尺，识别欧指低水引流与亚盘净胜球底线的张力。
- **双选篮子覆盖**：当受让方去水胜率显著高于平局去水概率（如受让方去水胜率 $31.4\% >$ 平局 $28.6\%$）且获得主流机构暴砸设防时，首选必须直指受让方独赢，平局退居次选对冲。

## 四、反证警戒线 (Falsifiers)

- **禁止心算伪造**：任何未经过 `devig_oo_epc` 实际调用而手写的百分比，一律视为违规无效。
- **非终局裁决器**：OO-EPC 去水概率反映的是欧指单市场的隐含共识基准，当出现 [03-price-over-handicap](../playbooks/03-price-over-handicap.md)（欧亚背离高位出货）或 [01-head-fake](../playbooks/01-head-fake.md)（脉冲假摔）时，最终落槌必须服从三盘联动与让球防守底线。
- **关联概念与战法**：[02-odds-timeseries-dynamics](02-odds-timeseries-dynamics.md)、[09-crushing-vig-suppression](../playbooks/09-crushing-vig-suppression.md)。
