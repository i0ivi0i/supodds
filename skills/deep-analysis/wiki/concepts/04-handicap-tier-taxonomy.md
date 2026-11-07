---
type: Concept
title: 五大盘口层级做市特征与实盘/错盘分类学
description: 深盘、半一中盘、浅盘平半、平手均势盘与受让盘的五大做市分类体系，以及浅盘阻上与浅盘诱上的核心鉴别准则。
tags:
  - handicap-tiers
  - false-shallow
  - shallow-resistance
  - taxonomy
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
    usage_count: 268
  - id: constantinou_2022_ah_1x2
    resource: ../raw/papers/2022_Constantinou_亚洲让球与胜平负市场效率_arXiv_v2.calibrated.md
    title: "Constantinou (2022) — Asian Handicap vs 1X2 Market Efficiency and Arbitrage Boundaries (arXiv)"
  - id: feng_2017_goals
    resource: ../raw/papers/2017_Feng_英超赔率与动态进球分布_arXiv_v5.calibrated.md
    title: "Feng et al. (2017) — Premier League Odds and Dynamic Goal Distribution (arXiv)"
usage_window:
  from: "2026-10-10T00:00:00Z"
  to: "2026-11-05T23:59:59Z"
not:
  - term: 脱离两队攻防底牌机械套用“盘深必下盘、盘浅必上盘”
    why: 真正具备两球以上实力差的强队开一球/球半属实盘而非错盘；名气大但攻防破产的伪强队开平半已属名气深开错盘。
    instead: 先对比理论档位与实开档位界定实盘/错盘，再结合水位轨迹区分浅盘阻上与浅盘诱上。
  - term: 在平手盘（0.0 full_refund）套用深盘低赔连降必出的逻辑
    why: 均势平手盘打平全额退本走水，无明确正路上盘，单边微降常为散户跟风主客题材所致。
    instead: 按均势盘三端去水概率与主客防守底线配置双选（参见 playbooks/08-late-whipsaw-wash）。
---

# 五大盘口层级做市特征与实盘/错盘分类学

## 一、做市商精算机理

读盘的第一步是**“先骨架，后演戏”**：先根据主流亚盘（澳彩 `1`、皇冠 `3`、平博 `47`）的初盘档位与两队客观攻防底牌，界定本场属于**实盘**（盘口与客观实力差匹配）还是**错盘**（盘口显著深于或浅于客观实力差），并锚定其所处的五大盘口层级。不同盘口层级的散户筹码分布与做市商风控重心截然不同。

## 二、五大盘口层级做市指纹

| 盘口层级 | 亚盘区间 | 散户心理与注码偏度 | 做市商核心风控重心 | 典型衍生战法映射 |
| :--- | :---: | :--- | :--- | :--- |
| **1. 深盘局** | $\le -1.0$（一球及以上） | 散户盲信豪门大胜穿盘，独赢低赔端筹码高度拥挤 | 严格区分“超低水真防穿盘”与“升盘满水高位派发 / 小球卡口锁 1 球小胜” | [06-ou-handicap-divergence](../playbooks/06-ou-handicap-divergence.md)、[07-false-favorite-trap](../playbooks/07-false-favorite-trap.md)、[11-deep-water-resistance](../playbooks/11-deep-water-resistance.md) |
| **2. 中盘生死/四分盘** | `-0.5`（半球）至 `-0.75`（半/一） | 半球为生死关口（赢球全赢、打平全输）；半一提供净胜 1 球赢半缓冲 | 核查欧指是否折合一球却卡死半一超低水拒不升盘（浅盘诱上），或半一高水实防净胜 1 球（让平） | [03-price-over-handicap](../playbooks/03-price-over-handicap.md)、[04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md) |
| **3. 浅盘平半局** | `-0.25`（平手/半球） | 散户贪图“打平只输半”的便宜涌入让球方，或厌恶平局分流两头 | 双态分流：① 五巨头压平赔 $\le 3.35$ 锁平通吃上盘半数本金；② 受让方去水胜率领跑且暴砸时防受让方独赢 | [05-draw-compression-lock](../playbooks/05-draw-compression-lock.md)、[10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md) |
| **4. 均势平手局** | `0.0`（平手盘） | 无明确正路上盘，散户受主客场与近期连胜/连败题材左右 | 严禁套用“低赔热门连降必出”；平局点概率未破 $45\%$ 前双选优先保留主场或低水防守端不败 | [02-reverse-inducement](../playbooks/02-reverse-inducement.md)、[08-late-whipsaw-wash](../playbooks/08-late-whipsaw-wash.md) |
| **5. 客让/强让反客为主局** | 客让 `-0.25` 及以上 | 散户受主队主场声势或客队历史低胜率误导，不敢信客队让球 | 弱旅或客队逆势跨档让球且临盘压低水，往往代表持久信息位移（真防客胜）；若客场名气队升盘挂满水且欧指反弹则为派发 | [04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md)、[07-false-favorite-trap](../playbooks/07-false-favorite-trap.md) |

## 三、错盘辨析：浅盘阻上 vs 浅盘诱上

当基本面强势方开出的亚盘显著浅于理论档位（例如排名、近况、主客场全面碾压，理论应让半/一或一球，实际仅开半球或平半）时，必须结合**盘变与水位轨迹**区分阻上与诱上：

| 鉴别维度 | 浅盘诱上（False Shallow Bait） | 浅盘阻上（Shallow High-Water Resistance） |
| :--- | :--- | :--- |
| **盘口轨迹** | 初盘偏浅，后市**始终维持浅盘拒不升档**（或从深盘退回浅盘定格） | 初盘偏浅或正常，后市顶住压力稳守门槛 |
| **水位特征** | 让球方给**中低水甚至超低水（$\le 0.85$）**，让散户觉得“门槛低且稳赚” | 让球方长期挂**高水（$0.98 \sim 1.06$）**制造“赢盘太难、随时爆冷”的恐慌 |
| **欧亚联动** | 欧指单边压低主胜配合造热，但平博亚盘拒绝升盘承担净胜球风险 | 平博与主流欧指去水胜率稳固，大小球与进攻底牌支撑 |
| **真实底牌** | **让球方不胜（平局或受让方爆冷）** | **让球方顺利胜出（高水阻挡散户跟风成功）** |

## 四、反证警戒线 (Falsifiers)

- **禁止脱离基本面空谈深浅**：真正具备两球以上碾压实力的榜首强队开出一球/球半属于**实盘**而非深盘错盘；名气大但攻防破产的伪强队开出平半已属**名气深开错盘**。
- **禁止单凭一瞬间的水位定冷热**：必须将【盘位 + 水位 + 时间序列（$t_0 \to t_{\text{ext}} \to t_{\text{latest}}$）+ 22 家机构共识度】四维联审，单截面的 0.80 水或 1.05 水不能单独作为拍板依据。
- **关联概念与战法**：[03-asian-handicap-and-euro-mapping](03-asian-handicap-and-euro-mapping.md)。
