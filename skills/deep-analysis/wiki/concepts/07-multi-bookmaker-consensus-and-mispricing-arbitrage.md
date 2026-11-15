---
type: Concept
title: 多庄家群体智慧共识、离群错价套利与机器学习赔率锚定边界
description: 东京大学/剑桥 Kaunitz, Zhong & Kreiner (2017) 跨 32 家机构 479,440 场比赛的群体智慧共识概率（Consensus Probability）、离群错价阈值套利与商业庄家限额封号微观实证，以及 Mandadapu (2024) 机器学习基本面特征工程与赔率逆向合成边界（平局零召回瓶颈）。
tags:
  - multi-bookmaker-consensus
  - mispricing-arbitrage
  - wisdom-of-crowds
  - account-limitation
  - ml-odds-estimation
  - draw-recall-bottleneck
status: stable
generated:
  by: hermes/deep-analysis
  at: "2026-11-15T03:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-15T03:00:00Z"
  method: actuarial-audit
sources:
  - id: kaunitz_2017_mispricing
    resource: https://arxiv.org/abs/1710.02824
    title: "Kaunitz, Zhong & Kreiner (2017) — Beating the Bookies with Their Own Numbers - and\
  \ How the Online Sports Betting Market is Rigged (arXiv:1710.02824v2, pp. 1–30,\
  \ Table 1, Figure 1–6)"
    author: "Lisandro Kaunitz, Shenjun Zhong & Javier Kreiner"
    year: 2017
  - id: mandadapu_2024_ml_odds
    resource: https://arxiv.org/abs/2403.16282
    title: "Mandadapu (2024) — The Evolution of Football Betting: A Machine Learning Approach\
  \ to Match Outcome Forecasting and Bookmaker Odds Estimation (arXiv:2403.16282,\
  \ pp. 1–10, Table I–X, Figure 1)"
    author: "Purnachandra Mandadapu"
    year: 2024
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-08T00:00:00Z"
not:
  - term: 单一机构赔率内部去水转换算法（OO-EPC / Shin / Power）
    why: 本概念卡聚焦跨多家做市商聚合群体智慧共识概率（Consensus Probability）以及检测离群高赔错价（Outlier Mispricing），不重复单一机构三项赔率内部的标准误差去水推导。
    instead: "单一机构或截面去水算法统一调用 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)\
  \ 中的 OO-EPC 工具与理论。"
  - term: 盲目迷信脱离庄家赔率锚点的纯基本面机器学习/技统统计模型（xG / 控球率 / 射门数）
    why: Mandadapu (2024) 实证证明，即便输入 152 维高阶赛场技统（xG、SCA、PPDA 等）并遍历随机森林、SVM 与逻辑回归，纯基本面模型对足球平局的测试集召回率（Recall）也跌至 0.00，总体准确率天花板停滞在 58.65%，无法击败庄家赔率隐含基准。
    instead: "将基本面与技统数据严格作为检验盘赔背离的辅助交叉证据（AGENTS.md §5.2 第 10 条），在 [10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)\
  \ 框架下以多机构盘赔主权为核心。"
---

# 多庄家群体智慧共识、离群错价套利与机器学习赔率锚定边界

> **一句话定位**：为什么任何复杂的纯基本面机器学习模型都难以在样本外击败庄家，但“用庄家自己的数字打败庄家（Beating the Bookies with Their Own Numbers）”却能稳定斩获 $+3.5\% \sim +9.9\%$ 的正期望超额收益？Kaunitz, Zhong & Kreiner (2017) 与 Mandadapu (2024) 从正反两个方向证明了同一条铁律：**单凭球队历史技统（xG、射门、控球率）训练的统计模型在足球三项预测中存在致命的“平局失明症（Draw Recall = 0）”，但聚合全球数十家做市商的去水共识概率（Consensus Probability）则凝聚了全市场最高精度的群体智慧；任何单一机构相对于全网共识的异常离群报价（Outlier Odds），要么是滞后调盘留下的套利错价，要么是商业庄家故意挂高诱买/挂低设防的操纵指纹。**

---

## 一、核心理念与做市商精算机理

### 1.1 为什么“用庄家自己的数字打败庄家”优于构建外部基本面模型？

在体育预测与量化博彩文献中，绝大多数研究者试图利用历史比分、积分排名、球员身价与赛场技术统计（如期望进球 xG、射门转化率、传球网络等）构建统计或机器学习模型（如 Dixon & Coles, 1997; Constantinou et al., 2012）。然而，Kaunitz, Zhong & Kreiner (2017, pp. 1–3) 指出了这一传统路径的根本性结构劣势[^kaunitz_2017_mispricing]：
1. **做市商的信息与算力垄断**：大型博彩公司雇佣庞大的精算师团队，不仅拥有远超学术界公开数据集的高频训练指标，还能实时观测全球真金白银的知情资金流（Sharp Order Flow）并动态修正报价；
2. **群体智慧定理（Wisdom of Crowds, Surowiecki 2004）**：即便单家做市商的定价模型存在局部噪音或因自身账本头寸失衡而产生价格扭曲，当将全球 $N \in [10, 32]$ 家主流做市商在同一时刻的去水隐含概率进行截面均值聚合时，各家机构的独立定价误差相互抵消，所得的**多庄家共识概率（Multi-Bookmaker Consensus Probability）**便成为逼近比赛真实客观概率的无偏估计量！

基于这一洞察，Kaunitz et al. (2017) 收集了全球 **32 家主流博彩公司在 2005 年至 2015 年长达 10 年间、覆盖 81 个国家 264 个足球联赛共计 479,440 场足球比赛**的完整历史赔率时序数据。他们完全抛弃一切球队基本面与技统特征，仅利用赔率本身构建“全网共识隐含概率 vs 最高离群报价（Maximum Outlier Odds）”对比引擎：
- 当某家机构开出的最高赔率 $O_{\max}$ 高于全市场共识隐含概率倒数加上安全边际阈值 $(1 + \alpha)$ 时，即表明该机构出现了**滞后错价（Stale / Mispriced Outlier）**或极端孤立诱盘；
- 在长达 10 年的历史回测、5 个月的无资金实盘模拟（Paper Trading）以及 5 个月的真金白银多账户实盘下注（Real-Money Execution）三重检验中，该純赔率共识策略在扣除庄家高达 $5\% \sim 8\%$ 的抽水后，依然持续斩获统计高度显著的正回报（实盘模拟收益率 $+5.5\%$，真金白银实盘收益率 **$+8.5\%$**，$p < 0.0005$）[^kaunitz_2017_mispricing]！

### 1.2 零售博彩市场的微观真相：商业庄家如何对待长期赢家？

既然多机构共识错价策略在数学上如此强大，为什么市场没有通过套利资金迅速消灭这些离群错价？Kaunitz et al. (2017, Section 2.4, pp. 14–18, Figures 5–6) 通过真金白银实盘实验，揭露了在线商业博彩行业秘而不宣的微观操纵机制（*"How the Online Sports Betting Market is Rigged"*）[^kaunitz_2017_mispricing]：
- 在股票或期货交易所中，套利者（Arbitrageurs）通过买入低估资产、卖出高估资产推动价格向有效市场均衡收敛，交易所欢迎套利者提供流动性；
- 但在商业零售博彩市场（如 Bet365、William Hill、Bwin、StanJames、BetVictor 等）中，庄家并非撮合中介，而是直接与赌客对赌的交易对手方；
- 一旦商业庄家的后台风控系统识别出某个账户持续捕捉其滞后离群高赔（即具有正的收盘线价值 Closing Line Value 或正期望收益），庄家并不会仅仅修正自己的定价模型，而是直接对该账户实施**单笔注额限制（Stake Limiting，如将最高可投金额限制到几欧元甚至几美分）**、**人工延时审核拒单（Manual Bet Delay & Rejection）**或**强制封禁账户（Account Closure）**！
- 在 Kaunitz et al. (2017) 为期 5 个月的真金白银实盘测试中，所用的 4 个主流商业庄家账户在短短 **2 至 3 个月内即有 3 个遭到严厉限额封杀**（単笔上限被砍至不足正常注额的 $1/10$）。

> **对本系统的第一性原则启示**：商业零售庄（`281/115/82/255`）之所以经常出现背离平博（`177`）的诡异高赔或低赔，绝不是因为它们“算错了不会改”，而是因为它们通过封杀职业套利客，把自己的盘口变成了一个**只面向娱乐散户的封闭诱捕池**！理解这一微观机制，正是我们在 `deep-analysis` 中区分“商业庄滞后错价”与“商业庄故意掩护出货（`【掩护出货算子】`）”的理论基石。

### 1.3 机器学习基本面预测的天花板与“平局失明症”（Mandadapu 2024）

为了从反面验证“为何不能脱离庄家赔率单靠技统数据推演”，Mandadapu (2024, pp. 1–10) 构建了一个涵盖英超（Premier League）2018–2023 五个完整赛季（共 3,800 支球队场次记录、**152 维高阶赛场技统特征**，源自 FBref / StatsBomb）的机器学习实验平台[^mandadapu_2024_ml_odds]。该研究系统对比了随机森林（Random Forest）、支持向量机（SVM）与多项逻辑回归（Multinomial Logistic Regression）在三类任务上的表现：
1. **三分类胜平负预测（Home / Draw / Away）**：
   即便经过严格的递归特征消除（RFE）、最小绝对收缩与选择算子（Lasso L1）以及相关性过滤，精选出期望进球（`xG`）、非点球期望进球（`npxG`）、射门创造行动（`SCA`）、进球创造行动（`GCA`）、预期助攻（`xAG`）等 19 个核心指标，所有机器学习模型在测试集上的**平局召回率（Draw Recall）全部坍塌为 `0.00`（精确率 `0.00`、F1 分数 `0.00`）**！模型为了最大化整体准确率（最高仅达 $58.65\%$），在数学上彻底放弃了对平局的预测，将所有比赛一刀切地归入主胜或客胜（Tables III–V）。
2. **二分类无平局预测（Home vs. Away）**：
   当强行剔除所有平局场次后，逻辑回归的二分类测试集准确率跃升至 **$75.34\%$**（AUC 达 $0.82 \sim 0.84$，Tables VI–VIII）。这一强烈反差证明：**常规基本面与技统指标（xG、射门、控球）只能刻画主客双方的实力强弱差（一阶矩），却完全无法捕捉决定比赛是否陷入平局僵持的战术默契、防守收缩与做市商平局设防张力**！
3. **逆向赔率估算（Bookmaker Odds Estimation, Equation 1）**：
   当将模型输出的分类概率加上 $5\%$ 固定抽水转化为模拟赔率（Tables IX–X）并与 Bet365 真实赔率对比时，由于机器学习模型在平局上的概率失真，其生成的平局赔率与庄家真实平局防线存在巨大鸿沟。这从实证上锁死了本项目的核心纪律：**基本面与技统数据只能作为背景辅助，绝不能脱离庄家盘赔主线独立定胜负（`AGENTS.md` §5.2 第 10 条）**。

---

## 二、数学模型、定理与核心公式推导

### 2.1 Kaunitz, Zhong & Kreiner (2017) 多庄家群体智慧共识与离群套利方程

设某场足球比赛共有 $i \in \{1, 2, 3\}$（分别代表主胜 Home、平局 Draw、客胜 Away）三个互斥完备结果。在开赛前时刻 $t$，市场上共有 $M_i$ 家活跃博彩公司（$M_i \le 32$）对该比赛开出有效报价。记第 $m \in \{1, \dots, M_i\}$ 家博彩公司对结果 $i$ 开出的十进制赔率为 $O_i^{(m)}$。

1. **单机构去水隐含概率（Individual Implied Probability, Equations 1–2, p. 4）**：
   单家机构 $m$ 对结果 $i$ 的原始赔率倒数为 $1 / O_i^{(m)}$，归一化剥离该机构自身账面抽水后的去水隐含概率为：
   $$p_i^{(m)} = \frac{1 / O_i^{(m)}}{\sum_{j \in \{1,2,3\}} \left(1 / O_j^{(m)}\right)}$$
2. **多庄家群体智慧共识概率（Multi-Bookmaker Consensus Probability, Equation 3, p. 4）**：
   聚合全市场全部 $M_i$ 家机构在结果 $i$ 上的去水隐含概率算术均值，定义为**市场共识概率（Consensus Probability）** $\bar{p}_i$（论文中亦直接对原始倒数取均值 $\tilde{p}_i = \frac{1}{M_i}\sum_{m=1}^{M_i} \frac{1}{O_i^{(m)}}$ 作为保守带水共识基准）：
   $$\bar{p}_i = \frac{1}{M_i} \sum_{m=1}^{M_i} p_i^{(m)}, \qquad \tilde{p}_i = \frac{1}{M_i} \sum_{m=1}^{M_i} \frac{1}{O_i^{(m)}}$$
   根据群体智慧大数定律，当 $M_i$ 足够大（如 $M_i \ge 10$）且各机构特质性定价噪音独立分布时，$\bar{p}_i$ 收敛于给定公开信息集 $\mathcal{I}_t$ 下的真实条件概率 $\Pr(Y = i \mid \mathcal{I}_t)$。
3. **最高离群赔率（Maximum Outlier Odds）与期望超额收益率（Expected Excess Return）**：
   定义时刻 $t$ 全市场在结果 $i$ 上可获得的最高赔率（离群极值报价）为：
   $$O_i^{\max} = \max_{m \in \{1, \dots, M_i\}} O_i^{(m)}$$
   若以多庄家共识概率 $\tilde{p}_i$（或去水共识 $\bar{p}_i$）作为真实命中概率的无偏（或保守）估计，则押注最高离群赔率 $O_i^{\max}$ 1 单位资金的**期望净收益率（Expected Return / Edge）**为：
   $$\mathbb{E}[R_i] = \tilde{p}_i \cdot O_i^{\max} - 1 \quad \left(\text{或去水口径 } \text{EV}_i = \bar{p}_i \cdot O_i^{\max} - 1\right)$$
4. **离群错价触发阈值规则（Mispricing Decision Rule, Equations 4–5, pp. 4–5）**：
   引入安全边际阈值参数 $\alpha > 0$（论文基准设定为 $\alpha = 0.05$，即要求至少具备 $5\%$ 的超额安全垫以覆盖模型误差与水位滑点）。当且仅当满足以下不等式时，判定该最高赔率属于统计显著的**离群错价（Mispriced Outlier）**并触发信号：
   $$O_i^{\max} > \frac{1 + \alpha}{\tilde{p}_i} \iff \tilde{p}_i \cdot O_i^{\max} - 1 > \alpha$$
5. **组合投注收益与对立检验策略（Random vs. Maximum-Odds Benchmark, p. 6）**：
   设在样本期内共触发 $N_{\text{bets}}$ 笔符合上述离群条件的注单，每笔注单固定投入 1 单位本金（Flat Staking），第 $k$ 笔注单的实际成交赔率为 $O_k^{\text{exec}}$，指示变量 $\mathbb{I}_k \in \{0, 1\}$ 表示第 $k$ 笔注单是否命中，则累计净收益 $W_{N_{\text{bets}}}$ 与平均投资回报率（ROI）为：
   $$W_{N_{\text{bets}}} = \sum_{k=1}^{N_{\text{bets}}} \left(\mathbb{I}_k \cdot O_k^{\text{exec}} - 1\right), \qquad \text{ROI} = \frac{W_{N_{\text{bets}}}}{N_{\text{bets}}} = \frac{1}{N_{\text{bets}}} \sum_{k=1}^{N_{\text{bets}}} \mathbb{I}_k \cdot O_k^{\text{exec}} - 1$$

---

### 2.2 Mandadapu (2024) 机器学习分类器、特征筛选与逆向赔率合成方程

1. **三分类与二分类多项逻辑回归 / 随机森林 / SVM 概率映射**：
   设比赛特征向量为 $\mathbf{x} \in \mathbb{R}^{d}$（从 152 维原始特征经 RFE、Lasso 与皮尔逊相关系数 $|\rho|$ 筛选降至 $d = 19$ 维），逻辑回归通过 Softmax 函数输出三项预测概率 $\hat{P}(y = c \mid \mathbf{x})$：
   $$\hat{P}(y = c \mid \mathbf{x}) = \frac{\exp\left(\mathbf{w}_c^\top \mathbf{x} + b_c\right)}{\sum_{j \in \{H, D, A\}} \exp\left(\mathbf{w}_j^\top \mathbf{x} + b_j\right)}, \quad c \in \{H, D, A\}$$
2. **带抽水庄家赔率逆向合成公式（Bookmaker Odds Synthesis with Overround, Equation 1, p. 5）**：
   为将机器学习模型预测的胜率 $\hat{P}_c$ 转化为可与商业庄家（Bet365）直接对标的带水十进制报价，Mandadapu (2024, p. 5, Eq. 1) 定义了带抽水率 $M$（论文取标准商业抽水 $M = 0.05$，即 $5\%$ Overround）的赔率生成方程：
   $$\text{Odds}_c^{\text{ML}} = \frac{1}{\hat{P}_c \cdot (1 + M)} \quad \text{或归一化形式} \quad \text{AdjustedProb}_c = \hat{P}_c + \frac{M}{k}, \quad \text{Odds}_c^{\text{ML}} = \frac{1}{\text{AdjustedProb}_c}$$
   当总隐含概率之和固定为 $\sum_{c} (1 / \text{Odds}_c^{\text{ML}}) = 1 + M = 1.05$ 时，任意一项预测概率 $\hat{P}_c$ 的微小校准失真都会在高赔端通过倒数非线性放大为剧烈的赔率偏差。
3. **多维分类评估指标体系（Precision, Recall, F1-Score, ROC-AUC）**：
   对于类别 $c \in \{H, D, A\}$，记真阳性为 $\text{TP}_c$、假阳性为 $\text{FP}_c$、假阴性为 $\text{FN}_c$：
   $$\text{Precision}_c = \frac{\text{TP}_c}{\text{TP}_c + \text{FP}_c}, \qquad \text{Recall}_c = \frac{\text{TP}_c}{\text{TP}_c + \text{FN}_c}, \qquad F1_c = \frac{2 \cdot \text{Precision}_c \cdot \text{Recall}_c}{\text{Precision}_c + \text{Recall}_c}$$

---

## 三、实证数据表与图表视觉规律转写（证据子卡渐进式路由）

> 为保持主概念卡 `< 46,080` B 单次零截断直读，Kaunitz et al. (2017, Tables 1–4 & Figures 1–6) 与 Mandadapu (2024, Tables I–X & Figure 1 全流程表 §3.3.1) 已 100% 无损归档至同源 OKF 证据子卡：
> - **实证全表与资金曲线**：[07-kaunitz-mandadapu-empirical-tables](evidence/07-kaunitz-mandadapu-empirical-tables.md)

---

## 四、十步推演与赛后复盘执行落点

### 4.1 推演第 2 步与第 6 步：多机构共识坐标系与离群报价双向裁决协议

结合 Kaunitz et al. (2017, Figure 3) 的“离群高赔收敛定理”与本系统 `01-de-vigging-and-oo-epc.md` 的四大流派分工，当我们在欧指表中观测到某家或某几家机构的赔率显著偏离全市场去水共识 $\bar{p}_i$（例如偏离幅度 $|\Delta P| \ge 2.5\%$ 或对应 $\alpha \ge 0.05$）时，绝不能单向解读，必须按**机构生态位 $\times$ 时序收敛方向**执行双向裁决：

1. **情形 A：尖锐标杆（平博 `177`）与欧陆哨兵（`115/82/80`）共同下调某项，唯独少数商业零售庄（`281/545`）高挂离群高赔且临场不降**：
   - **精算定性**：这并非 Kaunitz (2017) 赛前 5 小时那种“即将向共识收敛的滞后错价”，而是典型的**商业庄逆势顶高阻热 / 掩护出货**（违反 Figure 3 收敛律）！
   - **实战动作**：若高挂的是受让冷门端（同时商业庄压低热门端引流），说明商业庄在热门端吸筹出货、高挂冷门防套利，此时触发 `【掩护出货算子】`，坚决信平博与哨兵的设防方向；若高挂的是大热主胜端（平博与亚盘同步升水退盘），则是全市场共振弃守热门（参见 [10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)）。
2. **情形 B：全市场多机构共识（Consensus $\bar{p}_i$）高度一致，某家高抽水哨兵或特许机构（如澳彩 `80`、Interwetten `19`、香港马会 `432`）独自把平局或冷门压低到远低于全网共识（负向离群 $O_i^{(m)} \ll 1/\bar{p}_i$）**：
   - **精算定性**：高抽水机构主动放弃吸金竞争力、强行把赔率砸穿全网共识下限，代表其针对该赛果启动了最高级别的净赔付锁死防御（触发 `【共振设防算子】` 或 `【内幕警报算子】`）。
   - **实战动作**：立即调取亚盘与大小球检验该防守项是否具备跨盘口支撑（详见 [05-draw-compression-lock](../playbooks/05-draw-compression-lock.md) 与 [09-crushing-vig-suppression](../playbooks/09-crushing-vig-suppression.md)）。

### 4.2 推演第 4/5/7 步：克服基本面“平局失明症”的三端落槌纪律

依据 Mandadapu (2024, Tables III–V & VI–VIII) 的实证结论：
- **基本面技统只管“分胜负强弱（Binary Tilt）”，盘赔微元才管“平局存亡（Draw Viability）”**：在推演第 4 步（基本面分析）与第 5 步（交锋与近况）中，xG、射正、控球率与近期积分只能用来判断“如果不打平，主胜和客胜谁占优（对应二分类 $75.34\%$ 准确率）”，**绝不能用“两队近期很少打平”或“进攻数据好”来排除平局**！
- **平局裁决100%交由盘赔张力**：判断一场球是否出平，必须且只能看：① 平博与哨兵机构的 OO-EPC 平局去水概率与压缩幅度；② 亚盘是否卡在 `-0.25` 高水、`-0.5` 生死盘高水阻上或 `0.0` 平手盘均水吸筹；③ 大小球是否压在 `2.0 / 2.25` 小球低水锁死 `0-0 / 1-1` 比分支持集。

---

## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)

1. **离群高赔的“滞后错价 vs 弃守陷阱”混淆警戒线（Kaunitz Figure 3 Boundary）**：
   Kaunitz et al. (2017) 的离群套利策略建立在“同时持有 32 家机构账户、专门在赛前 1–5 小时狙击尚未调盘的滞后软庄高赔”之上；而在固定彩池（如中国竞彩或单一平台）推演胜平负方向时，我们的目标是**利用多机构共识 $\bar{p}_i$ 识别真实胜率最高或庄家设防最严的方向**，绝不是去买某家商业庄孤立高挂、全网尖锐庄都在抛售的“假高赔弃守项”！
2. **体彩（`1129`）物理隔离边界**：
   在计算多机构去水共识概率 $\bar{p}_i = \frac{1}{M}\sum_{m=1}^M p_i^{(m)}$ 时，分母 $M$ 仅限国际主流做市流派（尖锐标杆 + 商业零售 + 欧陆哨兵 + 交易所/马会），中国体彩（`1129`）因 $88\%$ 返还率体制差异，严禁混入国际机构共识均值计算（仅单独用于计算【体彩平博剪刀差】）。
3. **纯技统模型禁用红线**：
   严禁在推演报告中写出“根据两队场均射门/控球率/xG 测算本场平局概率极低”此类外行话术——Mandadapu (2024, Tables III–V) 已证明纯技统模型对平局的召回率为 `0.00`。
4. **关联概念与战法路由**：[01-de-vigging-and-oo-epc](01-de-vigging-and-oo-epc.md)、[03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)、[06-bookmaker-industrial-organization-and-bettor-biases](06-bookmaker-industrial-organization-and-bettor-biases.md)、[09-crushing-vig-suppression](../playbooks/09-crushing-vig-suppression.md)、[10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)。

---

## 六、学术原典脚注与物理页码原句锚点


[^kaunitz_2017_mispricing]: Kaunitz, Zhong & Kreiner (2017), *Beating the Bookies with Their Own Numbers* (`arXiv:1710.02824v2`), pp. 1–30；物理页码原句与四阶段实盘表见 [07-kaunitz-mandadapu-empirical-tables](evidence/07-kaunitz-mandadapu-empirical-tables.md)。
[^mandadapu_2024_ml_odds]: Mandadapu (2024), *The Evolution of Football Betting* (`arXiv:2403.16282v1`), pp. 1–10；物理页码原句与 Tables I–X 见 [07-kaunitz-mandadapu-empirical-tables](evidence/07-kaunitz-mandadapu-empirical-tables.md)。
