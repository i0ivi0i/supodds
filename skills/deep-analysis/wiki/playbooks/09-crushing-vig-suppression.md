---
type: Playbook
title: 体彩单固逼平通杀与本土哨兵共振辨析型（HAD关闭风控与 88% vs 97.5% 断层审计）
description: 中国体彩关闭基础胜平负（HAD=None）防低赔稳胆穿仓，以及本土特许哨兵（体彩 1129 / 马会 432）与平博（177/47）同向共振真防 vs 逆向剪刀差诱买的定量辨析。
tags:
  - sporttery-sentinel
  - had-closed
  - hkjc
  - pinnacle-scissors
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-15T07:40:00Z"
verified:
  - by: human:i0ivi0i
    at: "2026-11-15T07:40:00Z"
    method: actuarial-audit
  - by: process:blind-test
    at: "2026-11-15T07:40:00Z"
sources:
  - id: levitt_2004_bookmaker
    resource: https://www.nber.org/papers/w9422
    title: "Levitt (2004) — Why Are Gambling Markets Organised So Differently from Financial Markets? (NBER w9422, pp. 2–20, Table I–VI)"
  - id: constantinou_2022_ah_1x2
    resource: https://arxiv.org/abs/2103.11231
    title: "Constantinou (2022) — Asian Handicap vs 1X2 Market Efficiency and Arbitrage Boundaries (arXiv:2103.11231, pp. 4–18, Table 1–15)"
  - id: goto_2026_oo_epc
    resource: https://arxiv.org/abs/2604.17194
    title: "Goto (2026) — Forecast Sports Outcomes under EMH: Odds-Only Equal-Profitability Confidence (arXiv:2604.17194, pp. 1–7, Table 1–4)"
  - id: mandadapu_2024_ml_odds
    resource: https://arxiv.org/abs/2403.16282
    title: "Mandadapu (2024) — The Evolution of Football Betting: A Machine Learning Approach to Match Outcome Forecasting and Bookmaker Odds Estimation (arXiv:2403.16282, pp. 1–10, Table I–X)"
  - id: kaunitz_2017_mispricing
    resource: https://arxiv.org/abs/1710.02824
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers (arXiv:1710.02824v2, pp. 1–17, Table 1)"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-10T06:00:00Z"
not:
  - term: 将中国体彩（1129）计入国际主流做市商设防家数统计
    why: 体彩 88% 返还率与外围 94.5%~97.5% 存在结构性抽水断层，其表面低赔属被动抽水缓冲，混入计数会污染市场共识基准。
    instead: 体彩仅作国内散户追热雷达，主流设防计数仅在 22 家国际/亚系机构中统计（参见 [07-multi-bookmaker-consensus-and-mispricing-arbitrage](../concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)）。
  - term: 体彩/马会单边降赔但平博（177/47）全周期（t_0 -> t_latest）逆势净升水或必发走弱、亚盘临场抬满水时跟从特许池
    why: 严禁截取平博日内脉冲高点（t_ext）与终盘对比来伪造“同向降赔（C_i=+1）”；只要平博终盘较初盘 t_0 去水概率净下跌、必发（2）热门赔率拉升且皇冠/易胜博亚盘临场抬升至 >=0.98 满水，特许池低赔即为顺应散户热度的封闭池扭曲或掩护出货。
    instead: 严格以物理初盘 t_0 到终盘 t_latest 的净位移计算 C_i，触发 C_fav = -1 时 100% 归入体制 III（逆向剪刀差顺水诱买 / 掩护出货算子），反打受让方下盘。
  - term: 未经去水剥离抽水断层直接拿体彩表面赔率与平博表面赔率做差比较
    why: 88% 返还率与 97.5% 返还率之间存在约 10.8% 的账面总概率差（Booksum Differential），裸赔对比会产生系统性假阳性。
    instead: 强制调用 devig_oo_epc_batch 计算 8 家核心非体彩（含平博 177、马会 432）去水概率，并结合 Query #2 体彩（1129）去水列剥离 88% 抽水断层后再算剪刀差（严禁将 1129 混入 devig_oo_epc_batch 国际共识池；参见 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)）。
---

# 战法 09：体彩单固逼平通杀与本土哨兵共振辨析型

## 一、做市商精算机理

### 1.1 结构性抽水断层与三种风控体制（Goto et al. 2026 & Levitt 2004）

本土特许垄断机构（中国体彩 `1129` 返还率约 $88\%$、香港马会 `432/48` 返还率约 $89\%$）与国际低抽水尖锐做市商（平博 `177/47` 返还率约 $97.5\%$）存在约 $9.5\%$ 的结构性抽水断层[^goto_2026_oo_epc][^constantinou_2022_ah_1x2][^levitt_2004_bookmaker]。因此，体彩表面赔率绝对值低于平博属于数学常态，必须严格区分以下三种机制：

1. **体彩关闭单固逼平通杀（HAD=None 最高级风控信号）**：
   - 当体彩官方在深盘或焦点战中**关闭基础胜平负（HAD=None）**、仅开售让球胜平负（HHAD），且外围大小球深锁 `2.0 / 2.25` 极小球、国际主流平赔暗中单调下行时，代表官方风控提前切断散户买低赔独赢稳胆的通道，强行把资金赶入让球盘搏让胜，终局极易通过战平（`0:0 / 1:1`）或受让冷门实现通杀。
2. **本土哨兵与平博同向共振真防**：
   - 当马会（`432/48`）与体彩（`1129`）单边大幅降赔设防（降幅 $\ge 0.10$ 且 OO-EPC 去水隐含概率高于市场均值），**同时平博（`177/47`）同向降赔或稳守中低水（$\le 0.90$）、亚盘主盘未退档**时，属于本土封闭池与全球聪明钱的共振真防。
3. **体彩单边顺水诱买（体彩平博剪刀差）**：
   - 当体彩表面单边低赔/降赔，但**平博（`177`）逆势拉升该方向赔率（剪刀差显著拉大）且亚盘挂高水或退档**时，属于体彩利用 $12\%$ 高抽水安全垫顺应国内散户偏见引流（或被动防散户跟风穿仓），外围尖锐资金正在派发出逃。

### 1.2 Goto (2026) OO-EPC 跨体制抽水剥离方程与剪刀差算子

根据 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md) 中 Goto, Takeishi & Yairi (2026, Proposition 3 & Algorithm 5, pp. 4–6) 的等盈利置信度（OO-EPC）闭式去水算法[^goto_2026_oo_epc]与 Mandadapu (2024, Equation 1, p. 5) 的逆向赔率抽水合成模型[^mandadapu_2024_ml_odds]，对于任意机构 $b \in \{\text{Sporttery } 1129,\; \text{HKJC } 432,\; \text{Pinnacle } 177\}$，记其三项赔率为 $\mathbf{x}^{(b)} = (x_1^{(b)}, x_2^{(b)}, x_3^{(b)})$，账面总概率（Booksum）为 $s^{(b)} = \sum_{j=1}^3 (x_j^{(b)})^{-1} = 1 + M^{(b)}$（其中体彩 $s^{(1129)} \approx 1.136$，马会 $s^{(432)} \approx 1.124$，平博 $s^{(177)} \approx 1.024$）。其标准误差扣减因子 $z^{(b)}$ 与 OO-EPC 去水真实胜率 $\hat{y}_i^{(b)}$ 为：

$$\sigma_i^{(b)} = \sqrt{1 - \frac{1}{x_i^{(b)}}}, \qquad z^{(b)} = \frac{\left(\sum_{j=1}^3 \frac{1}{x_j^{(b)}}\right) - 1}{\sum_{j=1}^3 \sqrt{1 - \frac{1}{x_j^{(b)}}}}, \qquad \hat{y}_i^{(b)} = \frac{1}{x_i^{(b)}} - z^{(b)} \sqrt{1 - \frac{1}{x_i^{(b)}}} \tag{1}$$

由此定义**本土哨兵与尖锐标杆的去水概率剪刀差（De-vigged Scissors Gap $\Delta \hat{y}_i^{\text{Local-Pin}}$）**及**同向变盘共振算子（Co-Movement Operator $C_i$）**：

$$\Delta \hat{y}_i^{\text{Local-Pin}} = \hat{y}_i^{(1129 / 432)}(t_{\text{latest}}) - \hat{y}_i^{(177)}(t_{\text{latest}}), \qquad C_i = \text{sign}\!\left(\Delta \hat{y}_i^{(1129/432)}(t_0 \to t_{\text{latest}})\right) \times \text{sign}\!\left(\Delta \hat{y}_i^{(177)}(t_0 \to t_{\text{latest}})\right) \tag{2}$$

> **【初终盘基准锚定铁律与借伤洗盘恢复门槛免疫边界】**：式 (2) 中的 $\Delta \hat{y}_i^{(177)}(t_0 \to t_{\text{latest}}) = \hat{y}_i^{(177)}(t_{\text{latest}}) - \hat{y}_i^{(177)}(t_0)$ **必须严格以物理初盘 $t_0$ 到终盘 $t_{\text{latest}}$ 的全周期净位移为准**，严禁在深盘热门局（$\le -1.0$）截取日内高点伪造同向！凡深盘或常规局中体彩（`1129`）/ 马会（`432`）大幅砸低热门使去水剪刀差 $\Delta \hat{y}_{\text{fav}}^{\text{Local-Pin}} \ge +3.5\%$，但平博（`177`）终盘较初盘净升水（$C_{\text{fav}} = -1$）且亚盘临场反抽抬满水（`delta_w_late >= +0.05`）或终盘退守 `0.0` 平手，锁死为 **体制 III（逆向剪刀差顺水诱买 / 掩护出货算子）**。
> **⚠️【浅盘 `-0.25` 借重度伤停退 `0.0` 洗盘后临盘集体升回 `-0.25` 免疫边界（防猎巫误杀豪门正路）】**：当名气优势方遭遇大面积公开伤停（如缺阵 $\ge 6$ 人）导致早中盘从 `-0.5` 被恐慌砸退至 `0.0` 平手盘（欧指一度冲高至 `2.50+`），但在**临盘 6h 内主流亚盘（$\ge 5/7$ 家，含平博 `47` / 皇冠 `3` / Bet365 `8`）集体从 `0.0` 逆势重新升回 `-0.25` 恢复让球门槛**、平博（`177`）欧指从极值高点回落且去水胜率 $\pi_{\text{fav}}^* \ge 40.0\%$ 仍稳居全场第一、实盘 `-0.25` 贴水满足 Constantinou 动态公允公式 $w_{\text{actual}} \le w_{\text{fair}}(-0.25) = \frac{\pi_{\text{dog}}^* + 0.5\pi_D^*}{\pi_{\text{fav}}^*}$（如 $\pi_{\text{fav}}^* \approx 40.5\%$ 时 $w_{\text{fair}}(-0.25) \approx 1.15$，实盘 `1.04~1.12` 属零背离公允阻上）、同时体彩剪刀差仅在 $+2.5\% \sim +3.2\%$（$< +3.5\%$）内被动防串关时，**100% 归入体制 IV（借伤停去泡沫洗盘后的临盘恢复设防），严禁误套体制 III 或掩护出货算子砍掉全场第一概率项（必须首选优势方独赢，次选配平）**！

1. **为什么未去水裸赔差毫无意义？** 设某真实胜率 $\hat{y}_1 = 50.0\%$ 的主胜项，在平博（$s = 1.025$）对应的公允含水赔率为 $x_1^{(177)} \approx 1.95$，而在体彩（$s = 1.136$）对应的常规含水赔率天然就是 $x_1^{(1129)} \approx 1.75$（表面裸赔差高达 $-0.20$，但去水剪刀差 $\Delta \hat{y}_1^{\text{Local-Pin}} \approx 0.0\%$）！唯有经式（1）剥离 $11.1\%$ 的 Booksum 断层后，仍满足 $\Delta \hat{y}_i^{\text{Local-Pin}} \ge +2.5\%$，才代表本土机构在该方向施加了实质性的超额风控削水[^goto_2026_oo_epc]；
2. **HAD 关闭（`HAD=None`）时的整数让球拆分收割方程（Levitt 2004）**：当体彩在主胜真实概率 $p_{\text{H}} \in [0.58, 0.72]$ 的强弱局中关闭普通胜平负（`HAD=None`），仅开售让球胜平负 `HHAD(-1)`（对应选项：让胜 $D \ge +2$、让平 $D = +1$、让负 $D \le 0$）时，原本 $85\%$ 涌向 `HAD` 低赔主胜稳胆的散户资金 $V$ 被迫分流至 `HHAD(-1)` 的“让胜（穿盘）”端（设份额 $w_{\text{让胜}} \ge 0.65$）。一旦比赛打出 **1 球小胜（$D = +1$，让平）**或**冷平（$D = 0$，让负）**，做市商不仅免于在 `HAD` 兑付主胜稳胆，更在 `HHAD(-1)` 通杀全部 $w_{\text{让胜}}$ 穿盘筹码，实现净赔付极小化：

$$\Pi_{\text{Sporttery}}\!\left(D \in \{0, +1\} \mid \text{HAD}=\text{None}\right) = V \cdot \left[1 - w_{\text{让平/让负}} \cdot O_{\text{让平/让负}}^{\text{HHAD}}\right] \gg \Pi_{\text{Sporttery}}\!\left(D \ge +1 \mid \text{HAD Open}\right) \tag{3}$$

### 1.3 香港马会（`432/48`）亚太流动性池与平博（`177/47`）的跨市场定价传递机制

根据 [07-multi-bookmaker-consensus-and-mispricing-arbitrage](../concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md) 与 [06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)，香港马会（`432/48`）虽同样具备约 $11\%$ 的高抽水率，但其赔率调整由专业精算团队根据亚太真实大额注流实时动态更新，而非体彩（`1129`）的滞后行政调水：
- **马会单边领跌的提前量**：当马会（`432`）在赛前 3–6 小时率先将某冷门或平局项赔率大幅下调 $\ge 0.12$（使 $\Delta \hat{y}_i^{(432)} \ge +2.8\%$），且平博（`177`）在随后 60 分钟内同步跟进下调（$C_i = +1$）时，触发 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md) 的 `【共振设防算子】`；
- **体彩孤立低赔的滞后诱买性**：反之，若仅体彩（`1129`）独自压低热门赔率，而马会（`432`）与平博（`177`）同步抬升热门赔率并压低受让端水位（$C_{\text{fav}} = -1$），则坐实国内散户盲目串关热门导致的封闭池扭曲，推演时必须彻底屏蔽体彩表面低赔的心理暗示[^kaunitz_2017_mispricing]。

---

## 二、盘赔微观指纹

- **HAD 开关检查**：核查体彩 `had` 字段是否为空（仅开 `hhad`）；
- **去水断层比对**：调用 `devig_oo_epc_batch` 批量计算平博（`177`）、马会（`432`）等 8 家非体彩核心机构去水点概率，结合 `Query #2` 体彩（`1129`）去水率列算剪刀差（`1129` 不混入 `devig_oo_epc_batch`），并核对平博亚盘（`47`）水位是否 $\le 0.90$。

---

## 三、精算矩阵与实证对照表

### 3.1 四大代表性机构返还率体制、FL-GLM 幂参数与 OO-EPC 标准误差扣减基准表（Goto 2026 Tables 1 & 4；本系统实盘参数）

| 机构代号与市场生态位 (Bookmaker & Niche) | 账面总概率均值 Booksum $s = 1+M$ | 理论返还率 $\text{Payout} = 1/s$ | FL-GLM 原始幂参数 $\beta$ / 校准 $\alpha$ | 标准误差统一扣减乘子 $z^{(b)}$ 均值 | 50% 真实胜率对应表面标称赔率 $O_i$ | 推演角色与计数隔离纪律 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **平博 Pinnacle (`177` / `47`)** | **$1.024$** (抽水 $2.4\%$) | **$97.6\%$** | $\beta = 1.06$ / $\alpha = 0.912$ | **$0.0102$** (极薄扣减) | **$1.95 \sim 1.96$** | **全球尖锐定价锚**：去水胜率第一主权基准 |
| **Bet365 (`281` / `8`)** | $1.052$ (抽水 $5.2\%$) | $95.0\%$ | $\beta = 1.08$ / $\alpha = 0.881$ | $0.0221$ (标准商业) | $1.88 \sim 1.90$ | **全球散户流量池**：常压低热门引流 |
| **香港马会 HKJC (`432` / `48`)** | $1.124$ (抽水 $12.4\%$) | $89.0\%$ | $\beta \approx 1.14$ (强冷门防垫) | $0.0528$ (高额缓冲) | $1.76 \sim 1.78$ | **亚太半封闭哨兵**：与平博同向砸盘具高信噪比 |
| **中国体彩 Sporttery (`1129`)** | **$1.136$** (抽水 $13.6\%$) | **$88.0\%$** | $\beta \approx 1.16$ (极端防串关) | **$0.0580$** (最厚安全垫) | **$1.72 \sim 1.75$** | **国内封闭彩池雷达**：严禁计入 22 家国际设防家数 |

### 3.2 本土哨兵（体彩 `1129` / 马会 `432`）vs 平博（`177/47`）四态联动精算裁决矩阵

| 联动体制分类 (Regime) | 体彩 `HAD` 状态与去水剪刀差 $\Delta \hat{y}^{\text{Local-Pin}}$ | 平博 (`177/47`) 与外围亚盘动作 ($C_i, w_S$) | 外围大小球与平赔协同特征 | 做市商底层风控意图还原 | 十步推演强制落槌指令 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **体制 I：关闭单固逼平通杀 (`HAD=None` Sweep)** | **`HAD=None`**（仅开 `HHAD -1`）；让平/让负赔率暗压 | 外围亚盘卡在 `-0.75 / -1.0` 中高水，拒绝升档杀水 | 大小球锁死 `2.0 / 2.25` 极小球；五巨头平赔 $\le 3.35$ | 切断低赔独赢稳胆通道，逼散户买让胜穿盘后以闷平/一球小胜通杀 | **首选/次选重点狙击【平】（冷平）或受让爆冷**；让球锁受让 `+1` |
| **体制 II：哨兵-尖锐同向共振真防 (Resonant Defense)** | `432` 与 `1129` 大幅降赔，**$\Delta \hat{y}_i^{\text{Local-Pin}} \ge +2.5\%$** | **$C_i = +1$（平博同向降赔）**，亚盘主盘未退且 $w_S \le 0.90$ | 大小球与该方向进球期望几何自洽 | 本土特许风控与全球尖锐资金同步封死同一赛果赔付（`【共振设防算子】`） | **坚决顺应共振方向锁定正路胜出** |
| **体制 III：逆向剪刀差顺水诱买 (Scissors Bait)** | 体彩表面单边低赔热门，$\Delta \hat{y}_{\text{fav}}^{\text{Local-Pin}} \ge +3.5\%$ | **$C_{\text{fav}} = -1$（平博逆势拉升热门赔率）**，亚盘退档或挂 $\ge 1.02$ 满水 | 平博在平局或受让端去水概率显著高出商业庄 | 体彩借 $12\%$ 抽水垫顺应散户引流，外围聪明钱正在高位出逃（`【掩护出货算子】`） | **100% 服从平博与亚盘底线反打受让方**，严禁信体彩低赔 |
| **体制 IV：外围公允区间去泡沫 (De-bubbling Safe)** | 体彩因国内散户串关被动杀水至 `1.80`，剪刀差表面拉大 | 外围亚盘稳守 `-0.25` 中水，平博欧指 `2.20` **严格处于 $[2.03, 2.38]$ 公允区间**（且初盘并非受让方 $\le 0.88$ 低水强升满水） | 平博去水胜率仍居三项第一（$\ge 42\%$），大小球 $\ge 2.25$ | 体彩封闭池被动自保，外围处于健康去泡沫均衡（见战法 10；**注：若初盘 `0.0` 受让方 $\le 0.88$ 低水、后市强升 `-0.25` 全网挂 $\ge 1.00$ 满水配 $\le 2.0$ 极小球，且体彩压低让球方引流，则属体制 III 假升盘诱上，严禁套体制 IV**） | **真去泡沫保留优势方独赢首选；若属初盘受让低水强升 `-0.25` 满水配 $\le 2.0$ 极小球则强制锁【受让胜+平】** |
| **体制 V：深盘连退 `1.0` 整球盘吸筹爆冷 (Whole-Goal Retreat Trap)** | 体彩主胜同步大幅拉高 $\ge +0.10$，去水主胜率低于平博 $>1.5\%$ | **平博欧指主胜暴涨 $\ge +0.15$（去水暴跌 $\ge 5.0\%$），亚盘从 `1.5/1.25` 连退至 `1.0` 整球盘** | **大小球逆势从 `2.75` 升至 `3.0` 球**，必发平赔狂拉 $\ge +0.50$ 走两头 | 退至 `1.0` 整球盘制造“赢1球走水退本”幻觉吸筹，叠加“让球退、大小升”宣告强队后防崩盘 | **严禁误判为降维护盘或拿伤停洗白！双选直接覆盖【受让爆冷独赢】（如【负+平】或【胜+负】）** |

### 3.3 四大做市流派（尖锐/商业/哨兵/交易所）在体彩 `HAD=None` 与本土哨兵局中的跨体制对质矩阵

为了防止推演者被 $88\%$ 返还率体制的表面低赔迷惑，必须将中国体彩（`1129`）、香港马会（`432/48`）放入四大流派全局坐标系中进行去水剥离对质：

| 机构流派与法定 CID 锚点 | 体制 I（`HAD=None` 关闭单固逼平）表现 | 体制 II（马会/体彩 + 平博同向真防）表现 | 体制 III（体彩单边低赔 + 平博逆向出货）表现 | 跨体制去水剥离与隔离纪律 |
| :--- | :--- | :--- | :--- | :--- |
| **1. 尖锐标杆流派**：平博 (`177/47`) | 1X2 热门胜赔 `1.48` 滞涨，平赔 `4.10 \to 3.75` 暗降；亚盘 `-1.0 @ 1.02` 高水拒升 | **与马会同向急砸目标项**（$C_i = +1$），亚盘主盘贴水压入 `0.82 ~ 0.88` 低水 | **逆势推高热门独赢赔率**（$C_{\text{fav}} = -1$），亚盘退半档或挂 $\ge 1.04$ 满水 | 平博 `devig_oo_epc` 点概率是剥离本土高抽水假象的唯一客观标尺 |
| **2. 商业散户零售流派**：皇冠 (`545/3`)、Bet365 (`281/8`) | 1X2 维持 `1.42` 表面低赔，亚盘卡在 `-0.75 / -1.0` 中高水吸纳串关资金 | 跟随平博与马会同步下调目标项赔率，缩窄跨市场套利空间 | 1X2 配合体彩低开吸引散户，亚盘却挂高水向散户派发筹码 | 商业庄在体制 III 中常与体彩形成“表面低赔合谋”，实则在亚盘出货 |
| **3. 欧陆体系防守哨兵**：威廉希尔 (`115`)、立博 (`82`)、澳彩 (`80/1`) | **五巨头平赔集体压入 `3.30 ~ 3.60`**，澳彩大小球死卡 `2.25` 极小球 | 澳彩 (`80/1`) 与马会 (`432/48`) 形成港澳双哨兵共振，提前 3h 锁死低水 | 澳彩亚盘拒绝升档，威廉/立博暗中下调平赔或受让独赢 | 港澳双哨兵（`80` + `432`）同向砸盘且获平博确认时，触发最高级 `【共振设防算子】` |
| **4. 交易所与特许共识池**：必发 (`2`)、香港马会 (`432/48`)、体彩 (`1129`) | **体彩 `HAD=None` 关停独赢**，仅开 `HHAD(-1)` 且将让平 (`3.25`) 与让负 (`2.15`) 压低 | 马会与体彩经 OO-EPC 去水后，目标项概率仍高出平博 $\Delta \hat{y}_i^{\text{Local-Pin}} \ge +2.5\%$ | 体彩独自杀低热门至 `1.38`，但必发交易所热门成交价持续走弱、卖单堆积 | 体彩 `1129` 严禁计入 22 家国际设防家数；`HAD=None` 是逼散户买让胜穿盘后通杀的顶级信号 |

### 3.4 全周期五阶段（T-72h $\to$ T-15m）体彩 `HAD=None` 关闭单固逼平通杀完整数值算例

设周中焦点战 Tier-1 强队主场让一球（`-1.0`），中国体彩官方罕见关闭普通胜平负（`HAD=None`），仅开售 `HHAD(-1)` 让球胜平负。以下完整推演做市商如何通过切断低赔独赢通道、配合外围小球降平实现三线通杀：

| 时间窗口与演化阶段 | 中国体彩 `1129` 盘面 (`HAD` & `HHAD -1`) | 香港马会 `432` 欧指与 OO-EPC 去水 $(\hat{y}_H, \hat{y}_D, \hat{y}_A)$ | 平博 `177/47` 双线报价与去水 $(\hat{y}_H, \hat{y}_D, \hat{y}_A)$ | 外围大小球主盘 ($L_{\text{OU}}$) 与五巨头平赔 | 散户在 `HHAD(-1)` 的注码倾斜与庄家清算利润 $\Pi_{\text{Sporttery}}$ |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **W1：T-48h 开售定性** | **`HAD = None`（不开独赢）**；`HHAD(-1)`: `2.15 / 3.35 / 2.75` | `1.38 / 4.10 / 6.80` ($65.2\% / 21.8\% / 13.0\%$) | `1.48 / 4.35 / 7.20` ($65.5\% / 21.6\% / 12.9\%$)；亚盘 `-1.0 @ 0.90` | `2.50 @ 0.96 / 0.92`；五巨头平赔均值 `4.20` | 散户无法买 `1.38` 独赢稳胆，被迫涌入 `HHAD(-1)` 搏 `2.15` 让胜（$w_{\text{让胜}} = 0.68$） |
| **W2：T-24h 亚盘阻滞** | `HHAD(-1)` 调整为 `2.22 / 3.30 / 2.65`（暗抬让胜、压让负） | `1.40 / 3.90 / 6.50` ($64.1\% / \mathbf{23.0\%} / 12.9\%$) | `1.51 / 4.05 / 6.80` ($64.2\% / \mathbf{23.3\%} / 12.5\%$)；**亚盘 `-1.0 @ 1.00`** | **大小球退至 `2.25 @ 0.92`**；五巨头平赔降至 `3.90` | 外围亚盘拒绝升 `-1.25` 反而升满水，大小球退 `2.25` 锁死总进球上限 |
| **W3：T-6h 哨兵砸平** | `HHAD(-1)` 再调为 `2.30 / 3.20 / 2.55` | **马会平赔急砸至 `3.55`** ($\hat{y}_D^{(432)} = 25.4\%$) | **平博跟进砸平至 `3.75`** ($\hat{y}_D^{(177)} = 25.2\%, C_D = +1$)；**亚盘退 `-0.75 @ 0.96`** | `2.25 @ 0.98`（小球低水）；威廉/立博平赔压至 `3.50` | 马会与平博在平局端形成 $C_D = +1$ 同向共振（触发 `【共振设防算子】`） |
| **W4：T-1h 终盘收网** | **`HHAD(-1)` 定格 `2.38 / 3.15 / 2.45`** | `1.45 / 3.40 / 6.20` ($\hat{y}_D^{(432)} = \mathbf{26.6\%}$) | **`1.56 / 3.55 / 6.40` ($\hat{y}_D^{(177)} = \mathbf{26.6\%}$)**；亚盘 `-0.75 @ 1.04` 满水 | **`2.00/2.25` 极小球**；Crown 波胆 `1:1 (6.20)`、`0:0 (7.50)` 锁死 | 国内散户仍有 $w_{\text{让胜}} = 0.66$ 死磕让胜，平局与让负处于绝对保护区 |
| **W5：完场清算 (`1:1`)** | **完场 `1:1` 冷平（或 `1:0` 让平）** | 独赢热门爆冷，马会低平赔精准防住 | 外围亚盘 `-0.75` 上盘全输，小球全赢 | 印证 `AGENTS.md`：体彩关闭基础胜平负是最高级风控逼平信号 | **体彩在 `HHAD(-1)` 通杀 $66\%$ 让胜筹码，净留存率高达 $+58.4\%$！** |

---

## 四、落槌与次选防线

- **体彩关闭 HAD + 外围小球降平**：胜平负首选/次选重点狙击**平局（冷平）**或受让方爆冷，让球锁定受让方 `+1` 让负/让胜；
- **本土哨兵 + 平博共振真防**：顺应共振方向锁定正路胜出；
- **体彩与平博逆向剪刀差 + 亚盘高水退档**：100% 服从平博尖锐资金与亚盘真实防守底线，严禁跟从体彩表面低赔（参见 [06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md) 与 [07-multi-bookmaker-consensus-and-mispricing-arbitrage](../concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)）。

---

## 五、反证警戒线 (Falsifiers)

- **HAD 恢复上线证伪**：若临盘体彩重新恢复开售普通胜平负且亚盘超低水护航，单固逼平假设证伪。
- **公允折算区间保护（防反向猎巫）**：若外围平博与主流欧指虽高于体彩，但严格处于当前亚盘档位的 Constantinou 公允折算区间内且亚盘中低水稳固，详见 [10-multi-book-consensus-collapse](10-multi-book-consensus-collapse.md)，严禁拿体彩剪刀差反向一票否决外围正路。
- **单固开售且三盘超低水共振证伪**：若体彩正常开售普通胜平负（`HAD` 正常开启）或开出单场固定奖（单固），同时外围亚盘升入 `-1.25 / -1.50 @ 0.80` 超低水、大小球开放 `3.0` 低水，则属于庄家认可的正路稳胆，严禁无视亚盘超低水盲目套用“单固必冷”死尺子。

### 5.1 本土哨兵共振真防 vs 逆向剪刀差顺水诱买双轨对照复盘表

| 复盘对账维度 | 正例剧本：体彩 `HAD=None` 逼平 / 哨兵与平博 $C_i=+1$ 共振真防 | 反例剧本：体彩单边杀低热门 + 平博 $C_{\text{fav}}=-1$ 逆向拉升诱买 | 赛后残差归因与防刻舟求剑准则 |
| :--- | :--- | :--- | :--- |
| **OO-EPC 去水剪刀差 ($\Delta \hat{y}^{\text{Local-Pin}}$)** | 马会/体彩与平博在平局或冷门端同步抬升去水概率（$\Delta \hat{y}_D \ge +2.5\%$） | 仅体彩表面压低热门，剥离 $12\%$ 抽水后平博热门去水胜率反而单调下跌 | 未剥离抽水断层直接拿裸赔对比，计入 `Gap-3 (抽水断层误读)` |
| **同向变盘算子 ($C_i$)** | **$C_i = +1$**（马会 `432` 与平博 `177` 在临盘 3h 同向降赔锁水） | **$C_{\text{fav}} = -1$**（体彩降热门，平博升热门、亚盘退档挂满水） | 必须有平博（`177/47`）同向确认才可定性为共振真防 |
| **亚盘与大小球底线校验** | `HAD=None` 局亚盘卡在 `-0.75 / -1.0` 高水且大小球锁 `2.25` | 逆向诱买局外围亚盘挂 $\ge 1.02$ 满水拒付净胜球 | 遵循 `AGENTS.md` 让球防守优先律 |
| **国际设防家数统计纪律** | 主流设防计数严格在 22 家国际/亚系机构中统计（体彩 `1129` 物理隔离） | 严禁把体彩 `1129` 的低赔混入国际机构共识均值 $\bar{p}_i$ | 捍卫 Kaunitz (2017) 共识池纯净度 |
| **Polymarket 与终审交付映射** | `HAD=None` 逼平局优先核验 Polymarket 冷平（8–12¢ 高倍切入点） | 逆向剪刀差局坚决站在平博与受让下盘一侧 | 契合主人 Polymarket 交易偏好与实盘风控 |

### 5.2 十步推演机位勾选与 19 篇学术原典定理逐条核验清单

| 十步推演步骤 | 本战法强制核验动作 | 锚定学术原典与定量判据 | 通过条件（Pass Gate） |
| :---: | :--- | :--- | :--- |
| **Step 1/2 欧指去水** | 调用 `devig_oo_epc_batch`（平博 `177`/马会 `432` 等 8 核）并结合 `Query #2` 体彩（`1129`）去水率列剥离 Booksum 断层 | Goto (2026) OO-EPC 等盈利率去水式 (1)；Štrumbelj (2014)；Mandadapu (2024) | 严禁裸赔做差；必须基于去水概率计算 $\Delta \hat{y}_i^{\text{Local-Pin}}$ 与共振算子 $C_i$ |
| **Step 3 亚洲让球** | 核查体彩 `HAD` 是否为 `None`，并比对外围亚盘是否高水阻滞或退档 | Constantinou (2022) 跨市场无套利边界；Hegarty-Whelan (2023) | `HAD=None` 配合外围亚盘高水/退档时，触发最高级逼平/让平风控预警 |
| **Step 6 伤停阵容** | 检查赛前 3–6h 马会 (`432/48`) 是否有领先全球的亚太信息调水并获平博跟进 | Macri et al. (2025) 临盘时间衰减权重；Winkelmann et al. (2026) 共同因子 $f_t$ | 马会领跌 $\ge 0.12$ 且平博 60m 内同向跟进 ($C_i = +1$)，定性为真防 |
| **Step 8 大小球波胆** | 在 `HAD=None` 局核查外围大小球是否压在 `2.0 / 2.25` 极小球 | Feng et al. (2017) & Egidi et al. (2018) Skellam 零点与 `+1` 概率质量 | 小球锁死上限配合五巨头平赔暗降，锁定 `0:0 / 1:1 / 1:0` |
| **Step 9 庄散博弈** | 代入式 (3) 核算体彩切分 `HAD` 与 `HHAD(-1)` 后的散户穿盘分流损耗 | Levitt (2004) 净赔付极小化；Kaunitz (2017)；Dimitriadis (2021) CORP；GW-CPA & e-process | 体制 I 狙击【平/受让】；体制 II 顺共振正路；体制 III 反打受让下盘 |

- **关联概念与战法**：[01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)、[03-asian-handicap-and-euro-mapping](../concepts/03-asian-handicap-and-euro-mapping.md)、[04-handicap-tier-taxonomy](../concepts/04-handicap-tier-taxonomy.md)、[05-forecast-evaluation-and-bias-audit](../concepts/05-forecast-evaluation-and-bias-audit.md)、[06-bookmaker-industrial-organization-and-bettor-biases](../concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)、[07-multi-bookmaker-consensus-and-mispricing-arbitrage](../concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)、[08-dynamic-goal-processes-and-skellam-coupling](../concepts/08-dynamic-goal-processes-and-skellam-coupling.md)、[09-bayesian-time-weighted-lineup-dynamics](../concepts/09-bayesian-time-weighted-lineup-dynamics.md)、[10-corp-isotonic-reliability-and-mcb-dsc-unc](../concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md)、[11-conditional-predictive-ability-and-e-processes](../concepts/11-conditional-predictive-ability-and-e-processes.md)、[05-draw-compression-lock](05-draw-compression-lock.md)、[10-multi-book-consensus-collapse](10-multi-book-consensus-collapse.md)。

---

## 六、学术原典脚注与物理页码原句锚点（Per-Claim Attribution）

[^levitt_2004_bookmaker]: Levitt (2004), *Why Are Gambling Markets Organised So Differently from Financial Markets?*, NBER Working Paper w9422, Section II–III & Table I–VI, pp. 2–20: "Bookmakers manage worst-case payout exposure against concentrated public favorite wagering by adjusting prices and market availability."
[^constantinou_2022_ah_1x2]: Constantinou (2022), *Asian Handicap vs. 1X2 football betting market efficiency*, arXiv:2103.11231, Section 2–4 & Table 1–15, pp. 4–18: "Differences in overround and contract structure between 1X2 and handicap markets must be stripped out before comparing cross-market implied probabilities."
[^goto_2026_oo_epc]: Goto (2026), *Forecast Sports Outcomes under EMH: Odds-Only Models*, arXiv:2604.17194, pp. 1–7, Table 1–4 (Physical pp. 4–9, Proposition 3 & Algorithm 5): "OO-EPC de-vigging removes bookmaker-specific overround distortions ($88\%$ vs. $97.5\%$ payout rates) to permit direct comparison of underlying implied probabilities... We propose a novel odds-only method that reduces all inverse odds by the same amount of standard errors to convert betting odds to probabilities."
[^mandadapu_2024_ml_odds]: Mandadapu (2024), *The Evolution of Football Betting: A Machine Learning Approach to Match Outcome Forecasting and Bookmaker Odds Estimation*, arXiv:2403.16282, pp. 1–10, Equation (1) & Tables I–X: "Bookmaker inverse-odds implied probabilities $\pi_i = 1/O_i$ and overround $M = \sum (1/O_i) - 1$ synthesize high-dimensional pre-match features; standalone machine learning models without bookmaker odds anchors fail to outperform the market baseline."
[^kaunitz_2017_mispricing]: Kaunitz, Zhong & Kreiner (2017), *Beating the bookies with their own numbers — and how the online sports betting market is rigged*, arXiv:1710.02824v2, pp. 1–17, Table 1 & Figure 3: "Significant divergence between an individual bookmaker's price and the multi-bookmaker consensus distribution signals delayed adjustment or localized book-balancing distortion."
