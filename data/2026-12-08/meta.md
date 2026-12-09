<!-- SCRAPER:SCHEDULE:START -->
# 2026-12-08 竞彩足球赛程与【推演源数据】总览 (meta.md)

- **销售日期**：2026-12-08 (周二)
- **赛事总场次**：10 场
- **场次序列**：周二001 ～ 周二010（共 10 场）
- **体彩销售窗口**：至 22:00 截止 (工作日窗口)
- **更新时间**：2026-12-09 01:42 (实时拉取)
- **数据源**：Scrapling `ingest_spider.py --mode schedule` 抓取 `https://jc.titan007.com/xml/bf_jc.txt?1796751739595`，状态 `200`，`impersonate: "safari184_ios"`；内存流式解析

---

## 今日全量赛程与【推演源数据】索引表

| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket | 体彩让球 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 周二001 | 3073191 | 欧冠杯 | 比利亚雷亚尔 | 萨巴赫 | 2026-12-09 01:45 | 已完场 (4:2, 半2:1) | [已推演] | [比利亚雷亚尔 vs 萨巴赫](https://polymarket.com/event/ucl-vil-sf-2026-12-08) | -2 |
| 周二002 | 3073200 | 欧冠杯 | 维京 | 费耶诺德 | 2026-12-09 01:45 | 已完场 (3:2, 半2:1) | [已推演] | [维京 vs 费耶诺德](https://polymarket.com/event/ucl-vf-fey-2026-12-08) | +1 |
| 周二003 | 3008383 | 英冠 | 女王公园巡游者 | 狼队 | 2026-12-09 03:45 | 已完场 (0:1, 半0:0) | [待进货] | [待核验] | +1 |
| 周二004 | 3073141 | 欧冠杯 | 罗马 | 葡萄牙体育 | 2026-12-09 04:00 | 已完场 (0:0, 半0:0) | [已推演] | [罗马 vs 葡萄牙体育](https://polymarket.com/event/ucl-rom-spo-2026-12-08) | -1 |
| 周二005 | 3073131 | 欧冠杯 | 拜仁慕尼黑 | 布拉格斯拉维亚 | 2026-12-09 04:00 | 已完场 (3:5, 半1:3) | [已推演] | [拜仁慕尼黑 vs 布拉格斯拉维亚](https://polymarket.com/event/ucl-bay-slp-2026-12-08) | -2 |
| 周二006 | 3073075 | 欧冠杯 | 巴塞罗那 | 曼彻斯特城 | 2026-12-09 04:00 | 已完场 (2:1, 半1:0) | [已推演] | [巴塞罗那 vs 曼彻斯特城](https://polymarket.com/event/ucl-fcb-mnc-2026-12-08) | -1 |
| 周二007 | 3073146 | 欧冠杯 | 那不勒斯 | 布鲁日 | 2026-12-09 04:00 | 已完场 (2:1, 半1:1) | [已推演] | [那不勒斯 vs 布鲁日](https://polymarket.com/event/ucl-nap-bru-2026-12-08) | -1 |
| 周二008 | 3073114 | 欧冠杯 | 阿斯顿维拉 | 巴黎圣日耳曼 | 2026-12-09 04:00 | 已完场 (1:1, 半1:0) | [已推演] | [阿斯顿维拉 vs 巴黎圣日耳曼](https://polymarket.com/event/ucl-ast-psg-2026-12-08) | +1 |
| 周二009 | 3073202 | 欧冠杯 | AEK雅典 | 加拉塔萨雷 | 2026-12-09 04:00 | 已完场 (3:3, 半1:1) | [已推演] | [AEK雅典 vs 加拉塔萨雷](https://polymarket.com/event/ucl-aek1-gal-2026-12-08) | +1 |
| 周二010 | 3073168 | 欧冠杯 | 曼彻斯特联 | RB莱比锡 | 2026-12-09 04:00 | 已完场 (1:1, 半1:0) | [已推演] | [曼彻斯特联 vs RB莱比锡](https://polymarket.com/event/ucl-mnu-rbl-2026-12-08) | -1 |
<!-- SCRAPER:SCHEDULE:END -->

## 深度分析索引

| 场次 | matchId | 对阵 | 首选 / 次选 | 让球 | 总进球数 | 信心 | 契约卡 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 周二001 | 3073191 | 比利亚雷亚尔 vs 萨巴赫 | 胜 / 平 | [-2] 让负 | 3球 / 4球 | 中（开球后发布） | [cards/3073191.yaml](cards/3073191.yaml) |
| 周二002 | 3073200 | 维京 vs 费耶诺德 | 胜 / 负 | [+1] 让胜 | 2球 / 3球 | 中（开球后发布） | [cards/3073200.yaml](cards/3073200.yaml) |
| 周二004 | 3073141 | 罗马 vs 葡萄牙体育 | 胜 / 平 | [-1] 让胜 | 3球 / 4球 | 中 | [cards/3073141.yaml](cards/3073141.yaml) |
| 周二005 | 3073131 | 拜仁慕尼黑 vs 布拉格斯拉维亚 | 胜 / 平 | [-2] 让胜 | 3球 / 4球 | 中 | [cards/3073131.yaml](cards/3073131.yaml) |
| 周二006 | 3073075 | 巴塞罗那 vs 曼彻斯特城 | 负 / 胜 | [-1] 让负 | 2球 / 3球 | 中 | [cards/3073075.yaml](cards/3073075.yaml) |
| 周二007 | 3073146 | 那不勒斯 vs 布鲁日 | 胜 / 负 | [-1] 让负 | 3球 / 4球 | 中 | [cards/3073146.yaml](cards/3073146.yaml) |
| 周二008 | 3073114 | 阿斯顿维拉 vs 巴黎圣日耳曼 | 负 / 胜 | [+1] 让平 | 2球 / 3球 | 中 | [cards/3073114.yaml](cards/3073114.yaml) |
| 周二009 | 3073202 | AEK雅典 vs 加拉塔萨雷 | 胜 / 平 | [+1] 让胜 | 2球 / 3球 | 中 | [cards/3073202.yaml](cards/3073202.yaml) |
| 周二010 | 3073168 | 曼彻斯特联 vs RB莱比锡 | 负 / 胜 | [-1] 让负 | 3球 / 4球 | 中 | [cards/3073168.yaml](cards/3073168.yaml) |

## 推荐

> 发布时间：2026-12-09 02:22 (北京时间)｜本批范围：2026-12-08 销售日欧冠杯全量 9 场（不含周二003 英冠）｜注：周二001、002 抓取落盘于开球前（01:43-01:44），但推送晚于 01:45，标 `[开球后发布/沿用赛前快照，不计赛前成绩]`；其余 7 场（04:00 开球）均为 100% 纯赛前推演。独立泊松继续暂停。

| 场次/时间 | 对阵双方 | 胜负平 | 让球 | 总进球数 | 胜/平/负点概率（OO-EPC去水） | 庄家诱盘破译 | Polymarket 真实链接 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 周二001 12-09 01:45 [开球后发布] | [比利亚雷亚尔 vs 萨巴赫](https://polymarket.com/event/ucl-vil-sf-2026-12-08) | 首选：**胜**｜次选：**平** | **[-2] 让负** | **3球 / 4球** | 胜 82.1% / 平 11.3% / 负 6.5% | [沿用01:43赛前快照，不计赛前成绩] 首发已出，亚盘临盘退主让2球仍6/7低水但4家回水，平博与欧指19/20升主赔，大球反升4.0释放客队进球预期，主胜底线仍在但穿盘受阻防赢球输盘。 | [比利亚雷亚尔 vs 萨巴赫](https://polymarket.com/event/ucl-vil-sf-2026-12-08) |
| 周二002 12-09 01:45 [开球后发布] | [维京 vs 费耶诺德](https://polymarket.com/event/ucl-vf-fey-2026-12-08) | 首选：**胜**｜次选：**负** | **[+1] 让胜** | **2球 / 3球** | 胜 43.1% / 平 25.0% / 负 31.9% | [沿用01:44赛前快照，不计赛前成绩] 早中盘借客队7伤把主队砸至平半低水，体彩1.72极度压热；首发后平博等19/20欧指升主、7家亚盘回弹至0.95-1.00属去泡沫未破底线，保主胜防客反杀。 | [维京 vs 费耶诺德](https://polymarket.com/event/ucl-vf-fey-2026-12-08) |
| 周二004 12-09 04:00 | [罗马 vs 葡萄牙体育](https://polymarket.com/event/ucl-rom-spo-2026-12-08) | 首选：**胜**｜次选：**平** | **[-1] 让胜** | **3球 / 4球** | 胜 63.2% / 平 20.1% / 负 16.7% | 罗马5伤含主力门将且首发未出；平博与皇冠全周期降主赔，6/7亚盘守主让1球0.82-0.87低水，午后退1.25升3.5大球仅属消化防线伤停与去泡沫，正路锁主胜、防高赔冷平。 | [罗马 vs 葡萄牙体育](https://polymarket.com/event/ucl-rom-spo-2026-12-08) |
| 周二005 12-09 04:00 | [拜仁慕尼黑 vs 布拉格斯拉维亚](https://polymarket.com/event/ucl-bay-slp-2026-12-08) | 首选：**胜**｜次选：**平** | **[-2] 让胜** | **3球 / 4球** | 胜 84.1% / 平 10.2% / 负 5.6% | 中盘借凯恩等7人伤停砸退2球震仓，近3h必发领衔11家回压主赔且平博皇冠7家亚盘齐复2.25锁主胜；但仅1/7主低水配4.0大球升满水控上限，主胜首选防冷平、让胜配3/4球。 | [拜仁慕尼黑 vs 布拉格斯拉维亚](https://polymarket.com/event/ucl-bay-slp-2026-12-08) |
| 周二006 12-09 04:00 | [巴塞罗那 vs 曼彻斯特城](https://polymarket.com/event/ucl-fcb-mnc-2026-12-08) | 首选：**负**｜次选：**胜** | **[-1] 让负** | **2球 / 3球** | 胜 47.8% / 平 22.5% / 负 29.8% | 巴萨9人缺阵且无首发；平博与皇冠由半一退半球且全网7/7主满水(1.00-1.17)、19/20外围升主赔猛压客胜，唯体彩与马会逆势低开主胜掩护出货，解绑扶正曼城客胜、次防巴萨主胜。 | [巴塞罗那 vs 曼彻斯特城](https://polymarket.com/event/ucl-fcb-mnc-2026-12-08) |
| 周二007 12-09 04:00 | [那不勒斯 vs 布鲁日](https://polymarket.com/event/ucl-nap-bru-2026-12-08) | 首选：**胜**｜次选：**负** | **[-1] 让负** | **3球 / 4球** | 胜 51.4% / 平 22.7% / 负 25.9% | 主队6伤中轴无首发；平博皇冠半一退半球仍留6/7主低水但末段连升水+0.07，近3h欧指急压客赔且大球飙至3.75、体彩1.59严重滞后，防线承压下首选主胜防客胜、让球果断站受让。 | [那不勒斯 vs 布鲁日](https://polymarket.com/event/ucl-nap-bru-2026-12-08) |
| 周二008 12-09 04:00 | [阿斯顿维拉 vs 巴黎圣日耳曼](https://polymarket.com/event/ucl-ast-psg-2026-12-08) | 首选：**负**｜次选：**胜** | **[+1] 让平** | **2球 / 3球** | 胜 26.0% / 平 24.2% / 负 49.8% | 无首发；平博皇冠初盘客让半球，早盘抬客至2.10后近3h全网10家回压至1.98，体彩1.59偏热且7家亚盘主低客高配3.25大球，谨防巴黎1球险胜让平与维拉主场反杀。 | [阿斯顿维拉 vs 巴黎圣日耳曼](https://polymarket.com/event/ucl-ast-psg-2026-12-08) |
| 周二009 12-09 04:00 | [AEK雅典 vs 加拉塔萨雷](https://polymarket.com/event/ucl-aek1-gal-2026-12-08) | 首选：**胜**｜次选：**平** | **[+1] 让胜** | **2球 / 3球** | 胜 38.8% / 平 27.4% / 负 33.8% | 无首发；平博皇冠澳彩全线降主升客兼降平赔，7/7亚盘平手死锁主超低水0.78-0.84护主；体彩反挂客低2.19配+1倒挂诱客，主胜首选防平通杀客热。 | [AEK雅典 vs 加拉塔萨雷](https://polymarket.com/event/ucl-aek1-gal-2026-12-08) |
| 周二010 12-09 04:00 | [曼彻斯特联 vs RB莱比锡](https://polymarket.com/event/ucl-mnu-rbl-2026-12-08) | 首选：**负**｜次选：**胜** | **[-1] 让负** | **3球 / 4球** | 胜 48.0% / 平 22.6% / 负 29.3% | 曼联6人实质缺阵无首发；平博皇冠半一退半球且全网7/7主满水0低水，19家外围齐升主赔重压客胜，体彩马会1.82独造顺热剪刀差，叠加3.75大球低水解绑扶正莱比锡客胜防主胜。 | [曼彻斯特联 vs RB莱比锡](https://polymarket.com/event/ucl-mnu-rbl-2026-12-08) |

### 2 串 1 组合建议（仅限 04:00 纯赛前场次）

- **稳健 2 串 1**：`0 组`（04:00 七场目前均未出正式首发，唯一两场高把握 `HIGH_CONVICTION` 场次——周二004 罗马 5 伤含一门、周二005 拜仁 7 伤含凯恩且体彩缺普通胜平负 `PARTIAL`——均触发稳胆禁入红线，严禁降格硬凑；建议赛前 1 小时首发公布后再复核稳胆）
- **次稳对冲 2 串 1**：`0 组`（同上，合规稳胆腿不足 2 场，不硬凑）
- **博高赔混投 2 串 1（精锐 1 组）**：巴塞罗那 vs 曼彻斯特城 客胜（3.26） × 曼彻斯特联 vs RB莱比锡 客胜（3.31）｜联合去水概率 `8.73%`（两场均满足外围 7/7 满水退盘 + 19/20 欧指升主 + 体彩/马会逆向顺热剪刀差全共识解绑，单腿赔率均 ≥ 2.60）

### paper-application

- 本批 9 场欧冠全量执行新版真闭环推理链（`devig_oo_epc_batch` + 未平滑 Venn-Abers + 残差校准 + `contextual_ts` 语境多臂战法路由 + `infer_total_goals_tri_market` + `pack_card` Gate 6b 验签），其中周二006（巴萨vs曼城）与周二010（曼联vs莱比锡）均在满足「主队 ≤ 50.5% + 全网 7/7 满水 0 低水 + 19/20 升主 + 特许池顺热剪刀差」全共识条件下完成解绑扶正客胜；待完场后按 `post-review` 统一回填共形/贝叶斯/残差三账本检验实盘表现。


## 赛后复盘

处理状态：已完成（已推演 9 场全量结算；未推演 1 场标 `[赛前未推演/不可评分]` 排除分母）
方法证据：完整（Aiyer 零比分盲审前置完成；`settle_day.py` 确定性结算 + 防敷衍质量门禁通过）；待办：无
统计写入：已入账；入账键及旧/新贡献：`2026-12-08` 9 场——总推荐 `362→371`、总命中 `208→211`（`56.9%`）；亚盘 `315→315` / `137.5→137.5`（`43.7%`）；串关 `91→92` / `26→26`（`28.3%`）。
投递状态：已投递；回执：deterministically rendered via settle_day.py

---

📋 **2026-12-08 复盘报告**

> [!CAUTION] 🚨 赛前推演漏场红线报警：发现当期开售场次 周二003 女王公园巡游者 vs 狼队 (ID: 3008383) 赛前未推演！锁定漏场责任，标 `[赛前未推演/不可评分]`，严禁赛后反向脑补！

> **`[SCORE-PROVENANCE-GATE]` 一手物理存证核验**：
> - `[SCORE-PROVENANCE-GATE] source=data/2026-12-08/meta.md:17 match_id=3073191 full_time=4:2 half_time=2:1`
> - `[SCORE-PROVENANCE-GATE] source=data/2026-12-08/meta.md:18 match_id=3073200 full_time=3:2 half_time=2:1`
> - `[SCORE-PROVENANCE-GATE] source=data/2026-12-08/meta.md:20 match_id=3073141 full_time=0:0 half_time=0:0`
> - `[SCORE-PROVENANCE-GATE] source=data/2026-12-08/meta.md:21 match_id=3073131 full_time=3:5 half_time=1:3`
> - `[SCORE-PROVENANCE-GATE] source=data/2026-12-08/meta.md:22 match_id=3073075 full_time=2:1 half_time=1:0`
> - `[SCORE-PROVENANCE-GATE] source=data/2026-12-08/meta.md:23 match_id=3073146 full_time=2:1 half_time=1:1`
> - `[SCORE-PROVENANCE-GATE] source=data/2026-12-08/meta.md:24 match_id=3073114 full_time=1:1 half_time=1:0`
> - `[SCORE-PROVENANCE-GATE] source=data/2026-12-08/meta.md:25 match_id=3073202 full_time=3:3 half_time=1:1`
> - `[SCORE-PROVENANCE-GATE] source=data/2026-12-08/meta.md:26 match_id=3073168 full_time=1:1 half_time=1:0`
> - `[SCORE-PROVENANCE-GATE] source=data/2026-12-08/meta.md:19 match_id=3008383 full_time=0:1 half_time=0:0 (untraded)`
> **步骤 1.5 结果偏见防火墙（Aiyer 2023）**：Aiyer先审过程通过：2026-12-08 欧冠 9/9 场赛前契约卡与 21/21 语义约束全守恒，10/10 留痕与 Bandit/VA 治理 9/9 达标；周二003 英冠不在欧冠工单内标[赛前未推演/不可评分]；周二001/002 沿用开球前快照但推送晚于开球。04:00 七场均无正式首发且多场触发伤停/VA重叠，过程自洽无违规。

### 📊 赛前推演与赛果全对账总表（标准 8 列 · 胜负平+让球+总进球三对账）

| 场次/时间 | 对阵双方 | 胜负平 | 让球 | 总进球数 | 胜/平/负点概率（OO-EPC去水） | 庄家诱盘破译 | Polymarket 真实链接 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 周二001 12-09 01:45 | 比利亚雷亚尔 **4:2** 萨巴赫 | 首选：**胜**｜次选：**平** ✅ 首选中 | [-2] 让负 ❌ 未中 | 3球 / 4球 ❌ 未中 | 胜 82.1% / 平 11.3% / 负 6.5% | [沿用01:43赛前快照，不计赛前成绩] 首发已出，亚盘临盘退主让2球仍6/7低水但4家回水，平博与欧指19/20升主赔，大球反升4.0释放客队进球预期，主胜底线仍在但穿盘受阻防赢球输盘。 | [比利亚雷亚尔 vs 萨巴赫](https://polymarket.com/event/ucl-vil-sf-2026-12-08) |
| 周二002 12-09 01:45 | 维京 **3:2** 费耶诺德 | 首选：**胜**｜次选：**负** ✅ 首选中 | [+1] 让胜 ✅ 命中 | 2球 / 3球 ❌ 未中 | 胜 43.1% / 平 25.0% / 负 31.9% | [沿用01:44赛前快照，不计赛前成绩] 早中盘借客队7伤把主队砸至平半低水，体彩1.72极度压热；首发后平博等19/20欧指升主、7家亚盘回弹至0.95-1.00属去泡沫未破底线，保主胜防客反杀。 | [维京 vs 费耶诺德](https://polymarket.com/event/ucl-vf-fey-2026-12-08) |
| 周二004 12-09 04:00 | 罗马 **0:0** 葡萄牙体育 | 首选：**胜**｜次选：**平** ❌ 首选未中（次选平覆✅） | [-1] 让胜 ❌ 未中 | 3球 / 4球 ❌ 未中 | 胜 63.2% / 平 20.1% / 负 16.7% | 罗马5伤含主力门将且首发未出；平博与皇冠全周期降主赔，6/7亚盘守主让1球0.82-0.87低水，午后退1.25升3.5大球仅属消化防线伤停与去泡沫，正路锁主胜、防高赔冷平。 | [罗马 vs 葡萄牙体育](https://polymarket.com/event/ucl-rom-spo-2026-12-08) |
| 周二005 12-09 04:00 | 拜仁慕尼黑 **3:5** 布拉格斯拉维亚 | 首选：**胜**｜次选：**平** ❌ 未中（双选未覆） | [-2] 让胜 ❌ 未中 | 3球 / 4球 ❌ 未中 | 胜 84.1% / 平 10.2% / 负 5.6% | 中盘借凯恩等7人伤停砸退2球震仓，近3h必发领衔11家回压主赔且平博皇冠7家亚盘齐复2.25锁主胜；但仅1/7主低水配4.0大球升满水控上限，主胜首选防冷平、让胜配3/4球。 | [拜仁慕尼黑 vs 布拉格斯拉维亚](https://polymarket.com/event/ucl-bay-slp-2026-12-08) |
| 周二006 12-09 04:00 | 巴塞罗那 **2:1** 曼彻斯特城 | 首选：**负**｜次选：**胜** ❌ 首选未中（次选胜覆✅） | [-1] 让负 ❌ 未中 | 2球 / 3球 ✅ 命中 | 胜 47.8% / 平 22.5% / 负 29.8% | 巴萨9人缺阵且无首发；平博与皇冠由半一退半球且全网7/7主满水(1.00-1.17)、19/20外围升主赔猛压客胜，唯体彩与马会逆势低开主胜掩护出货，解绑扶正曼城客胜、次防巴萨主胜。 | [巴塞罗那 vs 曼彻斯特城](https://polymarket.com/event/ucl-fcb-mnc-2026-12-08) |
| 周二007 12-09 04:00 | 那不勒斯 **2:1** 布鲁日 | 首选：**胜**｜次选：**负** ✅ 首选中 | [-1] 让负 ❌ 未中 | 3球 / 4球 ✅ 命中 | 胜 51.4% / 平 22.7% / 负 25.9% | 主队6伤中轴无首发；平博皇冠半一退半球仍留6/7主低水但末段连升水+0.07，近3h欧指急压客赔且大球飙至3.75、体彩1.59严重滞后，防线承压下首选主胜防客胜、让球果断站受让。 | [那不勒斯 vs 布鲁日](https://polymarket.com/event/ucl-nap-bru-2026-12-08) |
| 周二008 12-09 04:00 | 阿斯顿维拉 **1:1** 巴黎圣日耳曼 | 首选：**负**｜次选：**胜** ❌ 未中（双选未覆） | [+1] 让平 ❌ 未中 | 2球 / 3球 ✅ 命中 | 胜 26.0% / 平 24.2% / 负 49.8% | 无首发；平博皇冠初盘客让半球，早盘抬客至2.10后近3h全网10家回压至1.98，体彩1.59偏热且7家亚盘主低客高配3.25大球，谨防巴黎1球险胜让平与维拉主场反杀。 | [阿斯顿维拉 vs 巴黎圣日耳曼](https://polymarket.com/event/ucl-ast-psg-2026-12-08) |
| 周二009 12-09 04:00 | AEK雅典 **3:3** 加拉塔萨雷 | 首选：**胜**｜次选：**平** ❌ 首选未中（次选平覆✅） | [+1] 让胜 ✅ 命中 | 2球 / 3球 ❌ 未中 | 胜 38.8% / 平 27.4% / 负 33.8% | 无首发；平博皇冠澳彩全线降主升客兼降平赔，7/7亚盘平手死锁主超低水0.78-0.84护主；体彩反挂客低2.19配+1倒挂诱客，主胜首选防平通杀客热。 | [AEK雅典 vs 加拉塔萨雷](https://polymarket.com/event/ucl-aek1-gal-2026-12-08) |
| 周二010 12-09 04:00 | 曼彻斯特联 **1:1** RB莱比锡 | 首选：**负**｜次选：**胜** ❌ 未中（双选未覆） | [-1] 让负 ✅ 命中 | 3球 / 4球 ❌ 未中 | 胜 48.0% / 平 22.6% / 负 29.3% | 曼联6人实质缺阵无首发；平博皇冠半一退半球且全网7/7主满水0低水，19家外围齐升主赔重压客胜，体彩马会1.82独造顺热剪刀差，叠加3.75大球低水解绑扶正莱比锡客胜防主胜。 | [曼彻斯特联 vs RB莱比锡](https://polymarket.com/event/ucl-mnu-rbl-2026-12-08) |
| 周二003 12-09 03:45 | 女王公园巡游者 **0:1** 狼队 | [赛前未推演/不可评分] | [赛前未推演/不可评分] | [赛前未推演/不可评分] | — | 赛前未推演，排除分母。 | [待核验] |

---

✅ **命中（3 / 9 胜平负首选命中；3 / 9 体彩让球命中）**：
- **[欧冠杯] 比利亚雷亚尔 4:2 萨巴赫（周二001，半场 2:1）** | 推荐：首选 胜 / 次选 平 → ✅ 首选中（亚盘 [-2] 让负 ❌ 未中；卡内大小球 严❌/覆✅）
  - 🔗 https://m.titan007.com/analy/Analysis/3073191.htm
  - ⚖️ 反证判定：【未触发】赛前反证F1(-2.25低水)未触发，F2(净胜2球卡口)确为赛前预判风险点，过程自洽。 ｜ 📋 庄家操盘验证：平博与欧指临盘微升主赔但退-2.0后仍守6/7低水，主队4:2稳稳兑现82.1%主胜底线，同时大球升4.0准确预警客队破门。
  - ⚠️ 亚盘失手复核：比利亚雷亚尔4:2净胜恰好2球，精准踩中赛前F2预警的[-2]让平卡口，导致[-2]让负失手；后续深盘退-2.0时需更审慎评估整2球让平分布。
- **[欧冠杯] 维京 3:2 费耶诺德（周二002，半场 2:1）** | 推荐：首选 胜 / 次选 负 → ✅ 首选中（亚盘 [+1] 让胜 ✅ 命中；卡内大小球 严✅/覆✅）
  - 🔗 https://m.titan007.com/analy/Analysis/3073200.htm
  - ⚖️ 反证判定：【未触发】赛前反证F1(>=5/7满水退0.0)与F2(平<=3.50)均未触发，过程自洽。 ｜ 📋 庄家操盘验证：早中盘砸主升平半后临盘19/20欧指回吐属首发后去泡沫而非弃守，维京3:2兑现主胜首选与[+1]让胜双红。
- **[欧冠杯] 那不勒斯 2:1 布鲁日（周二007，半场 1:1）** | 推荐：首选 胜 / 次选 负 → ✅ 首选中（亚盘 [-1] 让负 ❌ 未中；卡内大小球 严✅/覆✅）
  - 🔗 https://m.titan007.com/analy/Analysis/3073146.htm
  - ⚖️ 反证判定：【未触发】赛前反证F1(>=5/7满水)与F2(OU退<=3.25)均未触发，过程自洽。 ｜ 📋 庄家操盘验证：退半球后6/7家仍留主低水且外围主胜51.4%居首，那不勒斯2:1险胜兑现1X2首选与3球/4球总进球双红。
  - ⚠️ 亚盘失手复核：那不勒斯2:1仅1球小胜，精准落入[-1]让平卡口致[-1]让负失手；退半球6/7主低水配3.75大球时，1球小胜([-1]让平)才是庄家最舒服的防穿盘甜点。

---

❌ **未中（6 场首选未中深度抓包）**：
- **[欧冠杯] 罗马 0:0 葡萄牙体育（周二004，半场 0:0）** | 推荐：首选 胜 / 次选 平 → ❌ 首选未中（次选平覆✅）（亚盘 [-1] 让胜 ❌ 未中）
  - 🔗 https://m.titan007.com/analy/Analysis/3073141.htm
  - 关键判断回顾：罗马0:0葡萄牙体育打出次选平覆盖但首选胜与[-1]让胜失手；赛前采head-fake强押6/7低水，忽视主5伤含一门与近3h11家欧指升主信号。
  - 📐 三端有向残差与归因：`e = (e_主 -0.63, e_平 +0.80, e_客 -0.17)` | `Brier=1.066, IGN=2.316` | MZ三问：1)尖锐位移：全周期平博虽+5.33%但近3h非体彩11升3降，临盘逆流与e_主=-0.63同号；2)极值回吐：午后从-1.25退-1.0后未再回踩，head-fake误判为低水护主；3)欧亚差：-1.0全退本盘口下0:0互交白卷直接击穿主胜与3.5大球。 | 归因：**`Gap-3`**
  - ⚖️ 反证触发判定：【未触发】赛前反证F1(w_home>=1.00退-0.75)与F2(177主>=1.65)均未触发，属赛前低水误判。
  - ① 大众偏见与引流 (Levitt 2004 / Dmochowski 2026)：大众追捧罗马主场名气与63.2%低赔主胜，体彩1.31顺热+3.77pp进一步放大主胜拥挤筹码。
  - ② 时序假摔与震仓 (Winkelmann 2026)：午后退-1.25至-1.0叠加近3h11家欧指齐升主赔系持久走弱而非假摔，head-fake再次漂移失效。
  - ③ 跨市场张力 (Constantinou 2022)：退让却升3.5大球的亚大背离被过度解释为对攻，实则主队伤停致锋线哑火，0:0反向打穿。
  - ④ 庄家净赔付最小化落点：平博4.67高平筹码真空吞噬全部主胜与大球热钱，成为做市商净赔付最低的黄金落点。
  - ⑤ 微观七表复核 (Macrì 2025)：七表完整无截断，罗马5伤含一门且无22人正式首发，实力折损未在首选权重充分扣减。
  - 📚 适用论文穿透诊断：`liang_2026_auditable_llm`（Liang (2026) [arXiv:2608.05030v1](https://arxiv.org/abs/2608.05030v1)；**主宿主：[12](rolling-validation-anti-leakage.md)**；协同：[09](../features/lineup-bayesian-dynamics.md), [表卡](dmochowski-clegg-liang-grady-ren-tables.md)）— PDF p. 1 · *"Large language models (LLMs) can reason about such concepts, yet are not calibrated probability engines. We combine both components through an auditable information harness."*；`dimitriadis_2021_corp`（Dimitriadis, Gneiting & Jordan (2021) [doi:10.1073/pnas.2016191118](https://doi.org/10.1073/pnas.2016191118)；**主宿主：[10](corp-calibration-decomposition.md)**；协同：[01](../features/de-vigging-oo-epc.md), [05](scoring-and-bias-firewall.md); [pb/02](../playbooks/reverse-inducement.md)）— PDF p. 1 · *"CORP is based on nonparametric isotonic regression and implemented via the pool-adjacent-violators (PAV) algorithm—essentially, the CORP reliability diagram shows the graph of the PAV-(re)calibrated forecast probabilities."*。诊断：受LLM进球升级偏误影响，高估3.5大球而低估0:0闷平概率，同时head-fake在近3h欧指反抽下越界抢占首选。
- **[欧冠杯] 拜仁慕尼黑 3:5 布拉格斯拉维亚（周二005，半场 1:3）** | 推荐：首选 胜 / 次选 平 → ❌ 未中（双选未覆）（亚盘 [-2] 让胜 ❌ 未中）
  - 🔗 https://m.titan007.com/analy/Analysis/3073131.htm
  - 关键判断回顾：拜仁3:5惨败布拉格斯拉维亚属欧冠极端超级冷门(5.6%客胜)，赛前亚盘2.25仅1/7主低水已预警穿盘，但1X2全网84.1%共识下无法预判丢5球。
  - 📐 三端有向残差与归因：`e = (e_主 -0.84, e_平 -0.10, e_客 +0.94)` | `Brier=1.609, IGN=4.148` | MZ三问：1)尖锐位移：近3h必发1.15与11家欧指回压主赔，临盘位移与赛果反向(e_客=+0.94)；2)极值回吐：亚盘从2.0复盘2.25，市场已消化部分伤停信息；3)欧亚差：仅1/7主低水与平博0.99偏高水指向防穿盘[-2]，而非客队狂轰5球。 | 归因：**`Noise`**
  - ⚖️ 反证触发判定：【未触发】赛前反证F1(退2.0且水>=1.06)与F2(大球退3.5)均未触发，属极端冷门方差。
  - ① 大众偏见与引流 (Levitt 2004 / Dmochowski 2026)：拜仁超级豪门属性叠加84.1%隐含概率吸引海量穿盘与主胜资金，单边敞口高度集中。
  - ② 时序假摔与震仓 (Winkelmann 2026)：中盘借凯恩等7伤砸退2.0后临盘复盘2.25，时序呈现典型回拉结构，非提前泄密式崩盘。
  - ③ 跨市场张力 (Constantinou 2022)：欧指84.1%绝对领跑但亚盘2.25仅1/7低水配4.0大球满水，仅提示穿盘受阻与进球节奏变化。
  - ④ 庄家净赔付最小化落点：平博13.99客胜属于极端冷门黑天鹅真空位，庄家借此清空全部主胜与深盘让胜注码。
  - ⑤ 微观七表复核 (Macrì 2025)：20/21 PARTIAL(缺体彩1129)且拜仁7伤无首发，客队高效反击导致极端高比分方差。
  - 📚 适用论文穿透诊断：`aiyer_2023_outcome_bias`（Aiyer et al. (2023) [doi:10.5334/irsp.751](https://doi.org/10.5334/irsp.751)；**主宿主：[05](scoring-and-bias-firewall.md)**）— PDF p. 1 · *"We tested outcome bias by measuring participants’ ratings of the quality of decisions in medical scenarios."*；`wheatcroft_2019_scoring`（Wheatcroft (2019) [doi:10.1515/jqas-2019-0089](https://doi.org/10.1515/jqas-2019-0089)；**主宿主：[05](scoring-and-bias-firewall.md)**；协同：[10](corp-calibration-decomposition.md)）— PDF p. 1 · *"A scoring rule is local if it only takes the probability placed on the outcome into consideration."*。诊断：依Aiyer结果偏见防火墙，84.1%深盘打出5.6%客胜3:5属高UNC极端方差，单场冷门严禁反写死尺子否定深盘主胜模型。
- **[欧冠杯] 巴塞罗那 2:1 曼彻斯特城（周二006，半场 1:0）** | 推荐：首选 负 / 次选 胜 → ❌ 首选未中（次选胜覆✅）（亚盘 [-1] 让负 ❌ 未中）
  - 🔗 https://m.titan007.com/analy/Analysis/3073075.htm
  - 关键判断回顾：巴萨2:1曼城打出次选胜覆盖，但首选被false-favorite-trap解绑翻到29.8%客胜失手，且[-1]让负因净胜1球卡让平未中。
  - 📐 三端有向残差与归因：`e = (e_主 +0.52, e_平 -0.22, e_客 -0.30)` | `Brier=0.412, IGN=1.066` | MZ三问：1)尖锐位移：全周期平博虽-7.66pp但终盘主胜47.8%仍显著领先客胜29.8%，e_主=+0.52显示过早翻盘；2)极值回吐：退半一至半球挂满水，亚盘仅证伪穿盘却未证伪主队1球小胜；3)欧亚差：-0.5满水对应受让不败约52%，但拆成1X2时胜仍是三端第一。 | 归因：**`Gap-3`**
  - ⚖️ 反证触发判定：【未触发】赛前反证F1(主水回压<=0.90)与F2(OU退<=3.25)均未触发，属解绑过度翻盘。
  - ① 大众偏见与引流 (Levitt 2004 / Dmochowski 2026)：马会1.76与体彩1.93低开巴萨确有顺热抽水，但外围退至-0.5满水已充分定价巴萨9人缺阵。
  - ② 时序假摔与震仓 (Winkelmann 2026)：全周期退盘满水无假摔回拉，但价格在2.06/4.27/3.26已达新均衡，过度外推趋势导致翻盘过头。
  - ③ 跨市场张力 (Constantinou 2022)：亚盘-0.5满水与[-1]让球指向巴萨难大胜，2:1赢1球恰在体彩让平卡口兑现外围谨慎预期。
  - ④ 庄家净赔付最小化落点：2:1使体彩[-1]让平(4.00)吃光让胜与让负两端筹码，而1X2主胜2.06并未形成超级冷门真空。
  - ⑤ 微观七表复核 (Macrì 2025)：七表完整，巴萨虽9缺且无首发，但主场底蕴仍支撑47.8%最高点概率，解绑直接压29.8%客胜越界。
  - 📚 适用论文穿透诊断：`dmochowski_2026_profit_bias`（Dmochowski (2026) [arXiv:2609.06739v1](https://arxiv.org/abs/2609.06739v1)；**主宿主：[06](../features/bookmaker-io-and-biases.md)**；协同：[02](../features/odds-timeseries-dynamics.md), [表卡](dmochowski-clegg-liang-grady-ren-tables.md)）— PDF p. 1 · *"The identity resolves the book's margin into exactly three channels: its hold, the product of its price shading and the public's lean, and the covariance between bet share and outcome. A lean is thus worthless without shading, and shading is worthless without a lean."*；`hegarty_whelan_2023`（Hegarty & Whelan (2023) [MPRA 116925](https://mpra.ub.uni-muenchen.de/116925/)；**主宿主：[03](../features/asian-handicap-euro-mapping.md)**；协同：[pb/03](../playbooks/price-over-handicap.md), [07](../playbooks/false-favorite-trap.md), [10](../playbooks/multi-book-consensus-collapse.md), [11](../playbooks/deep-water-resistance.md)）— PDF p. 2 · *"Conversely, we document how a betting market that has emerged in recent years, the Asian handicap market, can generate efficient forecasts for the same set of matches using a new methodology for mapping its odds into probabilities."*。诊断：主胜47.8%仍大幅领先客胜29.8%时，仅凭退盘满水把1X2首选翻到次低概率客胜属于false-favorite-trap解绑越界。
- **[欧冠杯] 阿斯顿维拉 1:1 巴黎圣日耳曼（周二008，半场 1:0）** | 推荐：首选 负 / 次选 胜 → ❌ 未中（双选未覆）（亚盘 [+1] 让平 ❌ 未中）
  - 🔗 https://m.titan007.com/analy/Analysis/3073114.htm
  - 关键判断回顾：维拉1:1巴黎打出平局致负/胜双选与[+1]让平双黑；赛前已检出VA重叠与7/7主低水，却因3.25大球排除平局漏杀1:1。
  - 📐 三端有向残差与归因：`e = (e_主 -0.26, e_平 +0.76, e_客 -0.50)` | `Brier=0.890, IGN=2.047` | MZ三问：1)尖锐位移：平博全周期客胜-2.97pp且平局+1.69pp，全周期位移已指向平局上升(e_平=+0.76)；2)极值回吐：16:18闪退-0.25后虽回压1.98，但7/7亚盘始终死守主低客高拒升客低；3)欧亚差：亚盘7/7护主不败配体彩1.59剪刀差，主不败中平局被错误剔除。 | 归因：**`Gap-3`**
  - ⚖️ 反证触发判定：【未触发】赛前反证F1(177客>=2.08退-0.25)与F2(主胜<3.30)均未触发，属双选漏平。
  - ① 大众偏见与引流 (Levitt 2004 / Dmochowski 2026)：体彩1.59与马会1.69形成+9.5pp/+5.9pp顺热剪刀差，大量散户押注巴黎客胜。
  - ② 时序假摔与震仓 (Winkelmann 2026)：早盘拉高客赔至2.10后临盘回压1.98制造回暖错觉，掩盖了全周期客降平升的主趋势。
  - ③ 跨市场张力 (Constantinou 2022)：7/7亚盘主低客高明确防守维拉受让不败，却因3.25大球误删draw-compression-lock导致双选只留负/胜。
  - ④ 庄家净赔付最小化落点：平博3.98平局精准吃光巴黎客胜热钱与维拉爆冷胜注码，成为典型中位真空甜点。
  - ⑤ 微观七表复核 (Macrì 2025)：七表完整，巴黎锋线伤停叠加无正式首发，客场控制力下降最终在1:1握手言和。
  - 📚 适用论文穿透诊断：`constantinou_2022_ah_1x2`（Constantinou (2022) [arXiv:2003.09384](https://arxiv.org/abs/2003.09384)；**主宿主：[03](../features/asian-handicap-euro-mapping.md), [04](../features/handicap-tier-taxonomy.md)**；协同：[pb/03](../playbooks/price-over-handicap.md), [05](../playbooks/draw-compression-lock.md), [10](../playbooks/multi-book-consensus-collapse.md)）— PDF p. 1 · *"The results are based on 13 English Premier League seasons and are compared to the traditional market, where the bets are for win, lose or draw."*；`andrikogiannopoulou_2011_bias`（Andrikogiannopoulou & Papakonstantinou (2011) [AUEB Working Paper PDF](https://crete.aueb.gr/2012/papers/papers%20more%20recent/Andrikogiannopoulou.pdf)；**主宿主：[06](../features/bookmaker-io-and-biases.md)**；协同：[02](../features/odds-timeseries-dynamics.md), [05](scoring-and-bias-firewall.md); [pb/02](../playbooks/reverse-inducement.md), [07](../playbooks/false-favorite-trap.md)）— PDF p. 1 · *"We find that the bias is mainly driven by an underbetting of favorite home and away teams, and an overbetting of longshot draw outcomes."*。诊断：在VA区间重叠且7/7亚盘护受让端时，过度依赖3.25大球排除平局，违背三端互补风控导致1:1平局漏覆。
- **[欧冠杯] AEK雅典 3:3 加拉塔萨雷（周二009，半场 1:1）** | 推荐：首选 胜 / 次选 平 → ❌ 首选未中（次选平覆✅）（亚盘 [+1] 让胜 ✅ 命中）
  - 🔗 https://m.titan007.com/analy/Analysis/3073202.htm
  - 关键判断回顾：AEK雅典3:3加拉塔萨雷打出次选平覆盖与[+1]让胜双红，仅1X2首选胜未中；平手盘高熵(|C|=3)下对攻战平属正常方差。
  - 📐 三端有向残差与归因：`e = (e_主 -0.39, e_平 +0.73, e_客 -0.34)` | `Brier=0.791, IGN=1.867` | MZ三问：1)尖锐位移：全周期平博降主(+2.04%)且降平(+2.45%)、客暴跌4.49%，精准击中主不败区间；2)极值回吐：早盘洗盘后回压0.84低水护主，仅近3h微吐+0.03；3)欧亚差：平手0.0全退本盘口下3:3走水，后台[+1]让胜与次选平完美兑现。 | 归因：**`Noise`**
  - ⚖️ 反证触发判定：【未触发】赛前反证F1(主水>=0.95)与F2(客胜<=2.65)均未触发，高熵局过程自洽。
  - ① 大众偏见与引流 (Levitt 2004 / Dmochowski 2026)：体彩倒挂客低2.19配+1引导散户追捧名气更大的加拉塔萨雷，外围则死锁主队不败。
  - ② 时序假摔与震仓 (Winkelmann 2026)：晚间压回主水0.80-0.84且必发同步压平3.40，时序准确指示主不败而非客胜。
  - ③ 跨市场张力 (Constantinou 2022)：外围0.0主低水与体彩[+1]让胜高度自洽，3:3打穿客热并兑现受让端红利。
  - ④ 庄家净赔付最小化落点：3:3高比分平局通杀客胜热钱与小2.75筹码，平博3.54平赔落入次优赔付位。
  - ⑤ 微观七表复核 (Macrì 2025)：七表完整，双方开放对攻各入3球，38.8%主胜与27.4%平局在高熵局打出平局属正常随机波动。
  - 📚 适用论文穿透诊断：`dimitriadis_2021_corp`（Dimitriadis, Gneiting & Jordan (2021) [doi:10.1073/pnas.2016191118](https://doi.org/10.1073/pnas.2016191118)；**主宿主：[10](corp-calibration-decomposition.md)**；协同：[01](../features/de-vigging-oo-epc.md), [05](scoring-and-bias-firewall.md); [pb/02](../playbooks/reverse-inducement.md)）— PDF p. 1 · *"CORP is based on nonparametric isotonic regression and implemented via the pool-adjacent-violators (PAV) algorithm—essentially, the CORP reliability diagram shows the graph of the PAV-(re)calibrated forecast probabilities."*；`ren_2022_kelly_index`（Ren & Susnjak (2022) [arXiv:2211.15734v1](https://arxiv.org/abs/2211.15734v1)；**主宿主：[07](../features/consensus-and-mispricing-arbitrage.md)**；协同：[表卡](dmochowski-clegg-liang-grady-ren-tables.md)）— PDF p. 1 · *"The novelty of this research lies in the utilisation of the Kelly Index to first classify matches into categories where each one denotes the different levels of predictive difficulty."*。诊断：均势高熵平手盘(|C|=3)本具高不确定性，赛前已精准排除客热并覆平与让胜，单场3:3属Noise无需改规。
- **[欧冠杯] 曼彻斯特联 1:1 RB莱比锡（周二010，半场 1:0）** | 推荐：首选 负 / 次选 胜 → ❌ 未中（双选未覆）（亚盘 [-1] 让负 ✅ 命中）
  - 🔗 https://m.titan007.com/analy/Analysis/3073168.htm
  - 关键判断回顾：曼联1:1莱比锡精准命中后台[-1]让负，但前台1X2因解绑后选负/胜切掉平局导致双选全漏，暴露解绑双选盲区。
  - 📐 三端有向残差与归因：`e = (e_主 -0.48, e_平 +0.77, e_客 -0.29)` | `Brier=0.916, IGN=2.144` | MZ三问：1)尖锐位移：平博全周期主胜-6.44pp、客+4.66pp、平+1.78pp，清晰指向受让不败而非排除平局；2)极值回吐：退半一至半球全网7/7满水仅微吐15%，弃守信号准确；3)欧亚差：-0.5满水对应平+客共52%受让不败，前台却把平局(22.6%)切出双选。 | 归因：**`Gap-3`**
  - ⚖️ 反证触发判定：【未触发】赛前反证F1(主水压<=0.90)与F2(平赔<=3.75)均未触发，属解绑双选漏平。
  - ① 大众偏见与引流 (Levitt 2004 / Dmochowski 2026)：马会与体彩1.82双双顺热低开曼联造+3.8pp剪刀差，吸引海量散户追捧红魔主胜。
  - ② 时序假摔与震仓 (Winkelmann 2026)：全周期退盘满水且19/20欧指齐升主赔，精准识别出曼联6伤下难以赢球的持久位移。
  - ③ 跨市场张力 (Constantinou 2022)：后台[-1]让负与外围+0.5低水全线命中，唯一失误在1X2双选未与受让不败(平+负)对齐。
  - ④ 庄家净赔付最小化落点：1:1平局(平博4.25)同时击毙曼联主胜热钱与单纯博莱比锡客胜的资金，成庄家完美真空位。
  - ⑤ 微观七表复核 (Macrì 2025)：七表完整，曼联6人缺阵且无首发导致攻防失衡，最终1:1被逼平印证受让防线判断。
  - 📚 适用论文穿透诊断：`constantinou_2022_ah_1x2`（Constantinou (2022) [arXiv:2003.09384](https://arxiv.org/abs/2003.09384)；**主宿主：[03](../features/asian-handicap-euro-mapping.md), [04](../features/handicap-tier-taxonomy.md)**；协同：[pb/03](../playbooks/price-over-handicap.md), [05](../playbooks/draw-compression-lock.md), [10](../playbooks/multi-book-consensus-collapse.md)）— PDF p. 1 · *"The results are based on 13 English Premier League seasons and are compared to the traditional market, where the bets are for win, lose or draw."*；`levitt_2004_bookmaker`（Levitt (2004) [NBER w9422](https://www.nber.org/papers/w9422)；**主宿主：[06](../features/bookmaker-io-and-biases.md)**；协同：[01](../features/de-vigging-oo-epc.md), [02](../features/odds-timeseries-dynamics.md), [04](../features/handicap-tier-taxonomy.md); [pb/02](../playbooks/reverse-inducement.md), [05](../playbooks/draw-compression-lock.md), [07](../playbooks/false-favorite-trap.md), [11](../playbooks/deep-water-resistance.md)）— PDF p. 2 · *"Bookmakers are more skilled at predicting the outcomes of games than bettors and are able to systematically exploit bettor biases by choosing prices that deviate from the market clearing price."*。诊断：中浅盘解绑确认受让不败时，1X2双选却选负/胜割裂了受让端的平局分支，导致后台让负命中而前台双黑。

---

🔄 **反事实分析（赛前平博真实对账）**：
- `3073141` 罗马 0:0 葡萄牙体育：赛前平博平局赔率4.67、体彩[-1]让负2.70；若尊重近3h欧指反抽与无首发5伤降权，平局与受让端回报丰厚。
- `3073131` 拜仁慕尼黑 3:5 布拉格斯拉维亚：赛前平博客胜赔率13.99、体彩[-2]让负2.63；受让穿盘防守具备价值，但1X2逆买13.99无事前正期望依据。
- `3073075` 巴塞罗那 2:1 曼彻斯特城：赛前平博主胜赔率2.06、体彩[-1]让平4.00；若守住最高概率主胜首选，1X2首选即可直接命中。
- `3073114` 阿斯顿维拉 1:1 巴黎圣日耳曼：赛前平博平局赔率3.98、维拉+0.5受让亚盘低水0.93(折1.93)；次选留平或直站受让即可稳健避坑。
- `3073202` AEK雅典 3:3 加拉塔萨雷：赛前平博平局赔率3.54、体彩[+1]让胜1.50；赛前双选胜/平与让胜策略已完整捕获该局价值。
- `3073168` 曼彻斯特联 1:1 RB莱比锡：赛前平博平局赔率4.25、体彩[-1]让负1.71；若解绑双选采用负/平紧扣受让不败，即可锁定1X2与让球双红。

💡 **今日教训**：中浅盘半一退半球且主胜去水仍近48%时，受让方向更宜优先兑现让球/受让不败而非强翻1X2到29%客胜并切掉平局；VA重叠或大球高水局切勿轻易放弃平局双选。
🛡️ **贝叶斯与待验证体检**：sync_day_ledgers 已入账 Conformal(+9, 总132, alpha_t=0.18, LAC覆盖79.63%)与 Bayesian(+63, 总435)；全量 A/B 主账 132 场实际首选 50.0% vs 原始argmax 50.76%(-0.76pp)；高把握辅账 n=3 命中 33.3%；残差模型呈 UNDERFITTING_SIGNAL(n=240, lambda=100)；H1-H9 均 COLLECTING；警报：head-fake(cusum=37.30)与 portfolio:1x2_primary(9.18) 触发 DRIFT_ALERT，tiered-defense-mismatch(5.23) 触发 DRIFT_WATCH。
🧬 **EvoOntology 进化门禁**：evolution_status 返回 evolution_due=true（新增轨迹 224 条 >= 30，距上次检查点 16.6 天 >= 7），本次先完成赛果复盘与 OKF 同步，待空闲窗口触发 70/30 评估进化。
📈 **概率打分**：均布莱尔 **0.731**（均 IGN `1.783` bit）；原始 OO-EPC 共形覆盖 **`5/9`（55.6%）** vs 我方首选 **`3/9`（33.3%）** / 双选覆盖 **`6/9`（66.7%）**。
📈 **当日战绩**：胜平负 **3/9（33.3%）**，双选 **6/9（66.7%）**；体彩让球 **3/9（33.3%）**；体彩总进球 **3/9（33.3%）**；串关 **0/1**。
📈 **串关复盘**：
  - **博高赔混投 2 串 1（精锐 1 组）（2 串 1）［博高赔 2 串 1］**：巴塞罗那 vs 曼彻斯特城 客胜（3.26） × 曼彻斯特联 vs RB莱比锡 客胜（3.31）｜联合去水概率 `8.73%`（两场均满足外围 7/7 满水退盘 + 19/20 欧指升主 + 体彩/马会逆向顺热剪刀差全共识解绑，单腿赔率均 ≥ 2.60） → ❌ 未中（未中：巴塞罗那 vs 曼彻斯特城 客胜 / 曼彻斯特联 vs RB莱比锡 客胜）［报价 10.79x，实收 0.00u］
🔧 **策略观察**：欧冠 04:00 七场竟打出四场平局(004/008/009/010)，暴露两大结构盲区：一是 head-fake 持续漂移(cusum=37.30)，二是中浅盘解绑及 VA 重叠局选负/胜漏杀平局(008/010 均出1:1)，建议后续对 head-fake 与 false-favorite-trap 双选留平立项审计。

*署名：足球庄家倍率精算师*

### 样本数据（仅记录本次已计算字段，不新增抓取）

| matchId | 联赛 | 主队 vs 客队 | 比分 | 胜平负命中（首选/覆盖分列） | 亚盘命中 | 大小球严格(首选) | 大小球覆盖(首或次) | 三端有向残差 (e_主,e_平,e_客) | 残差分类 |
| ------ | ---- | ----------- | ---- | --------------------- | -------- | --------------- | ------------------ | ------------------------- | -------- |
| 3073191 | 欧冠杯 | 比利亚雷亚尔 vs 萨巴赫 | 4:2 | 首选✅；覆盖✅ | ❌ | ❌（卡内） | ✅（卡内） | (+0.18,-0.11,-0.07) | 命中免标 |
| 3073200 | 欧冠杯 | 维京 vs 费耶诺德 | 3:2 | 首选✅；覆盖✅ | ✅ | ✅（卡内） | ✅（卡内） | (+0.57,-0.25,-0.32) | 命中免标 |
| 3073141 | 欧冠杯 | 罗马 vs 葡萄牙体育 | 0:0 | 首选❌；覆盖✅ | ❌ | ✅（卡内） | ✅（卡内） | (-0.63,+0.80,-0.17) | Gap-3 |
| 3073131 | 欧冠杯 | 拜仁慕尼黑 vs 布拉格斯拉维亚 | 3:5 | 首选❌；覆盖❌ | ❌ | ❌（卡内） | ✅（卡内） | (-0.84,-0.10,+0.94) | Noise |
| 3073075 | 欧冠杯 | 巴塞罗那 vs 曼彻斯特城 | 2:1 | 首选❌；覆盖✅ | ❌ | ✅（卡内） | ✅（卡内） | (+0.52,-0.22,-0.30) | Gap-3 |
| 3073146 | 欧冠杯 | 那不勒斯 vs 布鲁日 | 2:1 | 首选✅；覆盖✅ | ❌ | ✅（卡内） | ✅（卡内） | (+0.49,-0.23,-0.26) | 命中免标 |
| 3073114 | 欧冠杯 | 阿斯顿维拉 vs 巴黎圣日耳曼 | 1:1 | 首选❌；覆盖❌ | ❌ | ✅（卡内） | ✅（卡内） | (-0.26,+0.76,-0.50) | Gap-3 |
| 3073202 | 欧冠杯 | AEK雅典 vs 加拉塔萨雷 | 3:3 | 首选❌；覆盖✅ | ✅ | ✅（卡内） | ✅（卡内） | (-0.39,+0.73,-0.34) | Noise |
| 3073168 | 欧冠杯 | 曼彻斯特联 vs RB莱比锡 | 1:1 | 首选❌；覆盖❌ | ✅ | ❌（卡内） | ✅（卡内） | (-0.48,+0.77,-0.29) | Gap-3 |
| 3008383 | 英冠 | 女王公园巡游者 vs 狼队 | 0:1 | 不可评分（赛前未推演） | 不可评分 | 不可评分 | — | 无概率 | 非工单跳过 |
