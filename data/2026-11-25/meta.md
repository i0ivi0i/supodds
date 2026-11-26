<!-- SCRAPER:SCHEDULE:START -->
# 2026-11-25 竞彩足球赛程与【推演源数据】总览 (meta.md)

- **销售日期**：2026-11-25 (周三)
- **赛事总场次**：9 场
- **场次序列**：周三003 ～ 周三011（共 9 场）
- **体彩销售窗口**：至 22:00 截止 (工作日窗口)
- **更新时间**：2026-11-26 00:28 (实时拉取)
- **数据源**：Scrapling `ingest_spider.py --mode schedule` 抓取 `https://jc.titan007.com/xml/bf_jc.txt?1795624124182`，状态 `200`，`impersonate: "safari184_ios"`；内存流式解析

---

## 今日全量赛程与【推演源数据】索引表

| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 | Polymarket |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 周三003 | 3073104 | 欧冠杯 | 萨巴赫 | 巴塞罗那 | 2026-11-26 01:45 | 已完场 (1:4) | [已推演] | [萨巴赫 vs 巴塞罗那](https://polymarket.com/event/ucl-sf-fcb-2026-11-25) |
| 周三004 | 3073192 | 欧冠杯 | 布拉格斯拉维亚 | 比利亚雷亚尔 | 2026-11-26 01:45 | 已完场 (0:1) | [已推演] | [布拉格斯拉维亚 vs 比利亚雷亚尔](https://polymarket.com/event/ucl-slp-vil-2026-11-25) |
| 周三005 | 3073143 | 欧冠杯 | 葡萄牙体育 | 曼彻斯特联 | 2026-11-26 04:00 | 已完场 (2:2) | [已推演] | [葡萄牙体育 vs 曼彻斯特联](https://polymarket.com/event/ucl-spo-mnu-2026-11-25) |
| 周三006 | 3073095 | 欧冠杯 | 国际米兰 | 斯图加特 | 2026-11-26 04:00 | 已完场 (2:0) | [已推演] | [国际米兰 vs 斯图加特](https://polymarket.com/event/ucl-int-stu-2026-11-25) |
| 周三007 | 3073120 | 欧冠杯 | 布鲁日 | 利物浦 | 2026-11-26 04:00 | 已完场 (0:3) | [已推演] | [布鲁日 vs 利物浦](https://polymarket.com/event/ucl-bru-liv-2026-11-25) |
| 周三008 | 3073107 | 欧冠杯 | 马德里竞技 | 维京 | 2026-11-26 04:00 | 已完场 (2:0) | [已推演] | [马德里竞技 vs 维京](https://polymarket.com/event/ucl-atm-vf-2026-11-25) |
| 周三009 | 3073111 | 欧冠杯 | 巴黎圣日耳曼 | 罗马 | 2026-11-26 04:00 | 已完场 (2:2) | [已推演] | [巴黎圣日耳曼 vs 罗马](https://polymarket.com/event/ucl-psg-rom-2026-11-25) |
| 周三010 | 3073133 | 欧冠杯 | 里尔 | 拜仁慕尼黑 | 2026-11-26 04:00 | 已完场 (2:1) | [已推演] | [里尔 vs 拜仁慕尼黑](https://polymarket.com/event/ucl-lil-bay-2026-11-25) |
| 周三011 | 3008354 | 英冠 | 斯托克城 | 米尔沃尔 | 2026-11-26 04:00 | 已完场 (2:1) | [待进货] | [斯托克城 vs 米尔沃尔](https://polymarket.com/event/elc-sto-mil-2026-11-25) |
<!-- SCRAPER:SCHEDULE:END -->

## 深度分析索引

| 场次编号 | 比赛 ID | 对阵 | 首选 / 次选 | 让球 | 信心 | 契约卡 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 周三003 | 3073104 | 萨巴赫 vs 巴塞罗那 | 负 / 平 | 萨巴赫 +3.25 | 中 | [cards/3073104.yaml](cards/3073104.yaml) |
| 周三004 | 3073192 | 布拉格斯拉维亚 vs 比利亚雷亚尔 | 负 / 胜 | 比利亚雷亚尔 -0.25（竞彩主+1：首选让平 / 次选让胜） | 中 | [cards/3073192.yaml](cards/3073192.yaml) |
| 周三005 | 3073143 | 葡萄牙体育 vs 曼彻斯特联 | 负 / 胜 | 曼彻斯特联 0 | 中 | [cards/3073143.yaml](cards/3073143.yaml) |
| 周三006 | 3073095 | 国际米兰 vs 斯图加特 | 胜 / 平 | 斯图加特 +1.5 | 中 | [cards/3073095.yaml](cards/3073095.yaml) |
| 周三007 | 3073120 | 布鲁日 vs 利物浦 | 平 / 负 | 布鲁日 +1（防1球让平） | 中 | [cards/3073120.yaml](cards/3073120.yaml) |
| 周三008 | 3073107 | 马德里竞技 vs 维京 | 胜 / 平 | 马德里竞技 -2.5（防受让+2.5） | 中 | [cards/3073107.yaml](cards/3073107.yaml) |
| 周三009 | 3073111 | 巴黎圣日耳曼 vs 罗马 | 胜 / 平 | 罗马 +1.25（竞彩让平/让负） | 中 | [cards/3073111.yaml](cards/3073111.yaml) |
| 周三010 | 3073133 | 里尔 vs 拜仁慕尼黑 | 负 / 平 | 里尔 +1.0（主+1让胜/让平） | 中 | [cards/3073133.yaml](cards/3073133.yaml) |

## 推荐

> **口径与封存**：`paper-application-v2` ｜ `ontology_v10` ｜ `Count = 8/8`（周三003～周三010 全部 `completed`，周三003/周三008 为 `PARTIAL 20/21 缺1129`，其余 6 场 `FULL 21/21`）｜ `odds_cutoff = 2026-11-26T00:35:28+08:00` ｜ 独立泊松：暂停（未算）。

| 场次/时间 | 对阵双方 | 胜负平 | 让球 | 胜/平/负点概率（OO-EPC去水） | 庄家诱盘破译 | Polymarket 真实链接 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 周三003 11-26 01:45 | [萨巴赫 vs 巴塞罗那](https://polymarket.com/event/ucl-sf-fcb-2026-11-25) | 首选：**负**｜次选：**平** | 萨巴赫 +3.25 | 胜 1.5% / 平 5.5% / 负 93.0% | 欧指18家升主赔并14家降客赔，平博93.0%配必发92.6%锁客胜；但客8伤停下亚盘升-3.25后临盘回弹至0.99，大小球退4.5/4.75限穿盘，防+3.25 | [萨巴赫 vs 巴塞罗那](https://polymarket.com/event/ucl-sf-fcb-2026-11-25) |
| 周三004 11-26 01:45 | [布拉格斯拉维亚 vs 比利亚雷亚尔](https://polymarket.com/event/ucl-slp-vil-2026-11-25) | 首选：**负**｜次选：**胜** | 比利亚雷亚尔 -0.25（竞彩主+1：首选让平 / 次选让胜） | 胜 32.1% / 平 26.2% / 负 41.8% | 外围降主胜赔升客胜赔去泡沫，平博负-0.25水1.05仍低于公允1.08且无退档，体彩1.78剪刀差诱客；主伤11客伤5已定价，未见首发防主爆冷 | [布拉格斯拉维亚 vs 比利亚雷亚尔](https://polymarket.com/event/ucl-slp-vil-2026-11-25) |
| 周三005 11-26 04:00 | [葡萄牙体育 vs 曼彻斯特联](https://polymarket.com/event/ucl-spo-mnu-2026-11-25) | 首选：**负**｜次选：**胜** | 曼彻斯特联 0 | 胜 36.0% / 平 25.8% / 负 38.3% | 11-25 17时欧亚同步升主赔降客赔，7家亚盘客水0.84至0.91严防低于平博0.94公允水，体彩压低主赔隔离，大小球齐升3/3.5压缩平局，借曼联七伤诱主实护客不败 | [葡萄牙体育 vs 曼彻斯特联](https://polymarket.com/event/ucl-spo-mnu-2026-11-25) |
| 周三006 11-26 04:00 | [国际米兰 vs 斯图加特](https://polymarket.com/event/ucl-int-stu-2026-11-25) | 首选：**胜**｜次选：**平** | 斯图加特 +1.5 | 胜 69.5% / 平 16.5% / 负 14.1% | 欧指18家降主赔升客赔，平博必发稳守69%且体彩1.23杀水防穿；客7伤已定价，亚盘1.5满水1.06兼188退1.25叠加大小球退3.75，谨防主1球小胜或4.80低平防线。 | [国际米兰 vs 斯图加特](https://polymarket.com/event/ucl-int-stu-2026-11-25) |
| 周三007 11-26 04:00 | [布鲁日 vs 利物浦](https://polymarket.com/event/ucl-bru-liv-2026-11-25) | 首选：**平**｜次选：**负** | 布鲁日 +1（防1球让平） | 胜 20.4% / 平 20.4% / 负 59.2% | 商业全周期降客胜且体彩压至1.38造热，但亚盘-1核心平博1.07与易胜博1.06超满水、5家破1.00且热门低水0家，叠利物浦8人伤停及5核临盘升客胜降平赔，弃守解绑推平防负。 | [布鲁日 vs 利物浦](https://polymarket.com/event/ucl-bru-liv-2026-11-25) |
| 周三008 11-26 04:00 | [马德里竞技 vs 维京](https://polymarket.com/event/ucl-atm-vf-2026-11-25) | 首选：**胜**｜次选：**平** | 马德里竞技 -2.5（防受让+2.5） | 胜 89.5% / 平 7.5% / 负 3.0% | 平博降主赔升平赔压至1.11，六家亚盘冲高回稳2.5球低中水并末段压水，四家大小球抬至4.0球与深盘共振护主穿，缺体彩与首发仅防三中卫伤停冷平。 | [马德里竞技 vs 维京](https://polymarket.com/event/ucl-atm-vf-2026-11-25) |
| 周三009 11-26 04:00 | [巴黎圣日耳曼 vs 罗马](https://polymarket.com/event/ucl-psg-rom-2026-11-25) | 首选：**胜**｜次选：**平** | 罗马 +1.25（竞彩让平/让负） | 胜 64.4% / 平 19.8% / 负 15.8% | 初盘深让退档后临盘四家回弹一球球半高水派发，非体彩全数升主赔降平赔且体彩压水，大小球稳守三球半开放格局，防一球小胜输半与冷平，去水主胜六成四配受让防线。 | [巴黎圣日耳曼 vs 罗马](https://polymarket.com/event/ucl-psg-rom-2026-11-25) |
| 周三010 11-26 04:00 | [里尔 vs 拜仁慕尼黑](https://polymarket.com/event/ucl-lil-bay-2026-11-25) | 首选：**负**｜次选：**平** | 里尔 +1.0（主+1让胜/让平） | 胜 16.3% / 平 23.4% / 负 60.3% | 拜仁七核伤停致客让一球半连退一球挂满水，20家非体彩升客赔降平赔且大小球退二点七五，体彩杀客赔1.38诱买穿盘，防一球走水或冷平，推负次平守里尔+1.0。 | [里尔 vs 拜仁慕尼黑](https://polymarket.com/event/ucl-lil-bay-2026-11-25) |

- **稳健 2 串 1**：国际米兰 vs 斯图加特 胜（1.42） × 巴黎圣日耳曼 vs 罗马 胜（1.53）｜联合 44.70%
- **次稳对冲 2 串 1**：国际米兰 vs 斯图加特 胜（1.42） × 里尔 vs 拜仁慕尼黑 负（1.63）｜联合 41.90%
- **博高赔混投 2 串 1**：布鲁日 vs 利物浦 平（4.58） × 里尔 vs 拜仁慕尼黑 负（1.63）｜联合 12.31%

## 赛后复盘

处理状态：已完成
方法证据：完整（8/8 赛前契约卡 `completed` + `ontology_v10` 官方任务回执；`2026-11-26T00:35:28+08:00` 截断均缺 22 人首发 `0` 行；`F1/F2` `[截止00:35未触发，开球前未二次补抓]`）
统计写入：已入账；入账键及旧/新贡献：`2026-11-25_周三003..010_v3`（总场次 `293→301`，1X2 命中 `173→177`，亚盘 `276/117.0→283/120.5`，串关 `76/24→79/24`（2串1 `60/18→63/18`），欧冠杯 `33/21→41/25`，残差 `Noise 5→7 / Gap-3 1→3`）
投递状态：已就绪（主对话直出）

### [SCORE-PROVENANCE-GATE] 一手物理赛果核验
- `[SCORE-PROVENANCE-GATE] source=data/2026-11-25/meta.md:17 match_id=3073104 full_time=1:4 half_time=0:1`
- `[SCORE-PROVENANCE-GATE] source=data/2026-11-25/meta.md:18 match_id=3073192 full_time=0:1 half_time=0:0`
- `[SCORE-PROVENANCE-GATE] source=data/2026-11-25/meta.md:19 match_id=3073143 full_time=2:2 half_time=1:0`
- `[SCORE-PROVENANCE-GATE] source=data/2026-11-25/meta.md:20 match_id=3073095 full_time=2:0 half_time=0:0`
- `[SCORE-PROVENANCE-GATE] source=data/2026-11-25/meta.md:21 match_id=3073120 full_time=0:3 half_time=0:1`
- `[SCORE-PROVENANCE-GATE] source=data/2026-11-25/meta.md:22 match_id=3073107 full_time=2:0 half_time=2:0`
- `[SCORE-PROVENANCE-GATE] source=data/2026-11-25/meta.md:23 match_id=3073111 full_time=2:2 half_time=1:1`
- `[SCORE-PROVENANCE-GATE] source=data/2026-11-25/meta.md:24 match_id=3073133 full_time=2:1 half_time=0:1`

### 📊 赛前推演与赛果全对账总表（标准 7 列 · 胜负平+让球双对账）

| 场次/时间 | 对阵双方 | 胜负平 | 让球 | 胜/平/负点概率（OO-EPC去水） | 庄家诱盘破译 | Polymarket 真实链接 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 周三003 11-26 01:45 | [萨巴赫 1:4 巴塞罗那](https://polymarket.com/event/ucl-sf-fcb-2026-11-25) | 首选：**负**｜次选：**平** ✅ 首选中 | 萨巴赫 +3.25 ✅ 赢半 | 胜 1.5% / 平 5.5% / 负 93.0% | 欧指18家升主赔并14家降客赔，平博93.0%配必发92.6%锁客胜；客8伤停下亚盘升-3.25临盘回弹0.99、大小球退4.5/4.75，1:4恰好卡3球净胜赢半 | [萨巴赫 vs 巴塞罗那](https://polymarket.com/event/ucl-sf-fcb-2026-11-25) |
| 周三004 11-26 01:45 | [布拉格斯拉维亚 0:1 比利亚雷亚尔](https://polymarket.com/event/ucl-slp-vil-2026-11-25) | 首选：**负**｜次选：**胜** ✅ 首选中 | 比利亚雷亚尔 -0.25（竞彩主+1：首选让平 / 次选让胜） ✅ 全赢 | 胜 32.1% / 平 26.2% / 负 41.8% | 外围去泡沫且平博-0.25水1.05低于公允1.08未退档，物理隔离体彩1.78剪刀差，0:1精准兑现客胜与让平全赢 | [布拉格斯拉维亚 vs 比利亚雷亚尔](https://polymarket.com/event/ucl-slp-vil-2026-11-25) |
| 周三005 11-26 04:00 | [葡萄牙体育 2:2 曼彻斯特联](https://polymarket.com/event/ucl-spo-mnu-2026-11-25) | 首选：**负**｜次选：**胜** ❌ 双选未中 | 曼彻斯特联 0 ⚪ 走水 | 胜 36.0% / 平 25.8% / 负 38.3% | 欧亚翻客低水守0.94公允线且大球跳3/3.5命中2:2大球对攻剧本，36%/26%/38%均势局被平局撕破，0.0走水全退本 | [葡萄牙体育 vs 曼彻斯特联](https://polymarket.com/event/ucl-spo-mnu-2026-11-25) |
| 周三006 11-26 04:00 | [国际米兰 2:0 斯图加特](https://polymarket.com/event/ucl-int-stu-2026-11-25) | 首选：**胜**｜次选：**平** ✅ 首选中 | 斯图加特 +1.5 ❌ 全输 | 胜 69.5% / 平 16.5% / 负 14.1% | 欧指18家降主赔配必发69.2%保主胜首选命中；亚盘误判-1.5满水1.06与大球退3.75限穿盘，客7伤下半场0:0下下半场2:0穿盘 | [国际米兰 vs 斯图加特](https://polymarket.com/event/ucl-int-stu-2026-11-25) |
| 周三007 11-26 04:00 | [布鲁日 0:3 利物浦](https://polymarket.com/event/ucl-bru-liv-2026-11-25) | 首选：**平**｜次选：**负** ❌ 首选未中（次选覆盖✅） | 布鲁日 +1（防1球让平） ❌ 全输 | 胜 20.4% / 平 20.4% / 负 59.2% | 非体彩欧指全周期15降/3升客胜且平博必发稳守59%，赛前误用-1@1.07超满水越界推平居首遭0:3正路打穿（小3.5/4命中） | [布鲁日 vs 利物浦](https://polymarket.com/event/ucl-bru-liv-2026-11-25) |
| 周三008 11-26 04:00 | [马德里竞技 2:0 维京](https://polymarket.com/event/ucl-atm-vf-2026-11-25) | 首选：**胜**｜次选：**平** ✅ 首选中 | 马德里竞技 -2.5（防受让+2.5） ❌ 全输 | 胜 89.5% / 平 7.5% / 负 3.0% | 半场2:0锁定胜局命中主胜首选；主3中卫伤停下半场停火未再进球，2:0止步被卡死在-2.5门槛外半球遗憾输盘 | [马德里竞技 vs 维京](https://polymarket.com/event/ucl-atm-vf-2026-11-25) |
| 周三009 11-26 04:00 | [巴黎圣日耳曼 2:2 罗马](https://polymarket.com/event/ucl-psg-rom-2026-11-25) | 首选：**胜**｜次选：**平** ❌ 首选未中（次选覆盖✅） | 罗马 +1.25（竞彩让平/让负） ✅ 全赢 | 胜 64.4% / 平 19.8% / 负 15.8% | 双边锋ACL重伤+20/20升主赔至1.53+-1.25挂1.07满水+3.5大球低水，精准命中2:2对攻脚本、次选平与罗马+1.25全赢 | [巴黎圣日耳曼 vs 罗马](https://polymarket.com/event/ucl-psg-rom-2026-11-25) |
| 周三010 11-26 04:00 | [里尔 2:1 拜仁慕尼黑](https://polymarket.com/event/ucl-lil-bay-2026-11-25) | 首选：**负**｜次选：**平** ❌ 双选未中 | 里尔 +1.0（主+1让胜/让平） ✅ 全赢 | 胜 16.3% / 平 23.4% / 负 60.3% | 拜仁7核伤停+-1.75退至-1.0@1.05~1.13超满水+大球退1球至2.75，让球站里尔+1.0全赢，但1X2误以not:#2压制反冷致双选落空 | [里尔 vs 拜仁慕尼黑](https://polymarket.com/event/ucl-lil-bay-2026-11-25) |

- **✅ 首选命中（4 场）**：
  - `3073104` 萨巴赫 `1:4` 巴萨：`1X2 负✅` + `萨巴赫 +3.25 赢半✅`（`Brier=0.0081, IGN=0.1047`）；📚 `feng_2017_goals` (`skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md#L162`, PDF p. 1) — *"Given a matrix of market odds on all possible score outcomes, we estimate the expected scoring rates for each team."*
  - `3073192` 布拉格斯拉维亚 `0:1` 比利亚雷亚尔：`1X2 负✅` + `比利亚雷亚尔 -0.25 ✅全赢`（`Brier=0.5102, IGN=1.2591`）；外围`-0.25@1.05 <= w_fair 1.0804` 去泡沫+体彩 `1.78` 物理隔离命中 `H5` 第 4 场样本外验证；📚 `constantinou_2022_ah_1x2` (`skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md#L167`, PDF p. 1) — *"The results are based on 13 English Premier League seasons and are compared to the traditional market, where the bets are for win, lose or draw."*
  - `3073095` 国际米兰 `2:0` 斯图加特：`1X2 胜✅` + `斯图加特 +1.5 ❌`（`Brier=0.1403, IGN=0.5260`）；📚 `goto_2026_oo_epc` (`skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md#L175`, PDF p. 1) — *"Firstly, we propose an odds-only method to convert betting odds to probabilities without using historical data for model fitting."*
  - `3073107` 马德里竞技 `2:0` 维京：`1X2 胜✅` + `马竞 -2.5 ❌`（`Brier=0.0176, IGN=0.1600`）；📚 `kaunitz_2017_mispricing` (`skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md#L163`, PDF p. 2) — *"Instead of building a forecasting model to compete with bookmakers predictions, we exploited the probability information implicit in the odds publicly available in the marketplace to find bets with mispriced odds."*
- **❌ 首选未中·次选覆盖 / 双选未中（4 场，全量过程盲审+残差归因+反事实 P&L）**：
  - `[欧冠] 葡萄牙体育 2:2 曼彻斯特联` | 首选 负 / 次选 胜 → ❌ 双选未中（`曼联 0 ⚪走水`，`大3/3.5 ✅`）| `e = (-0.3595, +0.7421, -0.3826)`（`Brier=0.8263, IGN=1.9551`）| 反事实 P&L（Pin177 `2.72/3.75/2.56`）：负 `-1.00u`、胜 `-1.00u`、平 `+2.75u`、AH `0.00u` | 归因：**`[随机异常 Noise]`**（`UNC`：两队去水 `36.0%/38.3%` 本属均势互破，`0.0` 全退本妥善吸收了 `2:2` 方差且 `3/3.5` 大球全中，严禁因单场高比分平局强行调换胜与平顺序）。📚 论文锚点：`dimitriadis_2021_corp` (`skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md#L166`, PDF p. 1) — *"CORP is based on nonparametric isotonic regression and implemented via the pool-adjacent-violators (PAV) algorithm—essentially, the CORP reliability diagram shows the graph of the PAV-(re)calibrated forecast probabilities."*
  - `[欧冠] 布鲁日 0:3 利物浦` | 首选 平 / 次选 负 → ❌ 首选未中（次选 负 ✅覆盖；`布鲁日 +1 ❌`）| `e = (-0.2036, -0.2041, +0.4077)`（`Brier=0.2493, IGN=0.7556`）| 反事实 P&L（Pin177 `4.59/4.58/1.66`）：平 `-1.00u`、负 `+0.66u`、AH `-1.00u` | 归因：**`[Gap-3: 逻辑适用越界]`**（`MCB`：非体彩欧指全周期仍为 `15降/3升` 客胜、`delta_p_pin = -0.89%` 且 `P_away=59.23%` 远超 `P_draw=20.41%`，`false-favorite-trap` 在缺少欧指全周期走弱共振与 `-3.4h` 首发未知下越界解除 `argmax P` 推平居首）。📚 论文锚点：`hegarty_whelan_2023` (`skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md#L170`, PDF p. 2) — *"Conversely, we document how a betting market that has emerged in recent years, the Asian handicap market, can generate efficient forecasts for the same set of matches using a new methodology for mapping its odds into probabilities."*
  - `[欧冠] 巴黎圣日耳曼 2:2 罗马` | 首选 胜 / 次选 平 → ❌ 首选未中（次选 平 ✅覆盖；`罗马 +1.25 ✅全赢`，`大3.5 ✅`）| `e = (-0.6437, +0.8017, -0.1580)`（`Brier=1.0820, IGN=2.3342`）| 反事实 P&L（Pin177 `1.53/4.69/5.77`）：胜 `-1.00u`、平 `+3.69u`、AH 全赢 | 归因：**`[随机异常 Noise]`**（`UNC`：平博与必发 `64.37%/64.22%` 一致，`risks#3` 明确预警“防 2:2 高位平局通杀主胜”，次选平+罗马+1.25+大3.5三线均命中）。📚 论文锚点：`aiyer_2023_outcome_bias` (`skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md#L185`, PDF p. 1) — *"Outcome bias is the phenomenon whereby decisions which resulted in successful outcomes were rated more favorably than when the same decisions resulted in failures."*
  - `[欧冠] 里尔 2:1 拜仁慕尼黑` | 首选 负 / 次选 平 → ❌ 双选未中（`里尔 +1.0 ✅全赢`，`小2.75 ❌输半`）| `e = (+0.8372, -0.2339, -0.6033)`（`Brier=1.1196, IGN=2.6188`）| 反事实 P&L（Pin177 `5.63/4.03/1.63`）：负 `-1.00u`、平 `-1.00u`、主 `+4.63u`、AH `+1.0` 全赢 | 归因：**`[Gap-3: 逻辑适用越界]`**（`MCB`：拜仁缺诺伊尔/凯恩/奥利塞/迪亚兹/格纳布里等 7 核心，20/20 非体彩齐升客赔 `delta_p_pin=-12.28%`、`-1.75` 连退 `-1.0@1.05~1.13` 且大球暴跌整 1 球至 `2.75`，但残差树仅因 `OU<3.25`（`not:#2`）与近 12h `1.72->1.63` 微弹反胜主树，压制主胜入双选）。📚 论文锚点：`levitt_2004_bookmaker` (`skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md#L159`, PDF p. 2) — *"Bookmakers are more skilled at predicting the outcomes of games than bettors and are able to systematically exploit bettor biases by choosing prices that deviate from the market clearing price."*
- **🌿 OKF v0.3 步骤 8.5.1 生命周期与 `H1–H7` 样本外审计**：
  - **战法树归因**：`multi-book-consensus-collapse.md`（方向命中 `3/4`，`1` 次 `Noise`）；`false-favorite-trap.md`（方向命中 `3/5`：助中 `3073104`+3.25、`3073111`+1.25/平、`3073133`+1.0/爆冷信号，失手 `3073095`-1.5 与 `3073120` 0:3 越界解绑；`3073107` 被 `not:#1/#3` 正确排除）；`tiered-defense-mismatch.md`（`3073104`/`3073095` 1X2 ✅，`3073143` 仅降信心，`3073133` 残差压制导致 1X2 失手）；`head-fake.md`（`3073111` `not:#1` 排伪 ✅）；`price-over-handicap.md`（`3073192` `not:#1` 排伪 ✅）。全部 5 卡已保留历史 `verified[]` 并追加 `process:post-review-okf-audit` 验证、续期 `stale_after: "2026-12-17T00:00:00Z"`。
  - **待验证池 `H1–H7` 样本外追踪**：`H5` 于 `3073192` 真实命中（`3/3 -> 4/4` ⏳）；`H4` 严格触发 `3073095` 与 `3073120` 均失手（`4胜/0负 -> 4胜/2负/6场 66.7% < 70%`，保留 `draft` 并 Fold 并入 `3073120/3073133` `Gap-3` 边界收紧线索）；`H1, H2, H3, H6, H7` 本轮未满足触发前提且已过 `2026-11-26T00:00:00Z`，按规不自动续期，标记待人工/后续样本复核。
- **📈 当日战绩 & 概率**：`1X2` 首选 **`4 / 8`（`50.0%`）**｜双选覆盖 **`6 / 8`（`75.0%`）**；`AH` **`3.5 / 7`（`50.0%`，不含走水 1 场）**；`2串1` **`0 / 3`（`0.0%`）**；3 端 Brier 均分 **`0.4942`**｜IGN 均分 **`1.2142` bits**。

### 样本数据（`card_version: 3`）

| matchId | 联赛 | 主队 vs 客队 | 比分 | 胜平负命中（首选/覆盖分列） | 亚盘命中 | 大小球严格(首选) | 大小球覆盖(首或次) | 三端有向残差 (e_主,e_平,e_客) | 残差分类 |
| ------ | ---- | ----------- | ---- | --------------------- | -------- | --------------- | ------------------ | ------------------------- | -------- |
| 3073104 | 欧冠 | 萨巴赫 vs 巴塞罗那 | 1:4 | 首选✅；覆盖✅ | 赢半 | 输半 | 赢半 | (-0.02,-0.06,+0.07) | 命中免标 |
| 3073192 | 欧冠 | 布拉格斯拉维亚 vs 比利亚雷亚尔 | 0:1 | 首选✅；覆盖✅ | ✅ | ✅ | ✅ | (-0.32,-0.26,+0.58) | 命中免标 |
| 3073143 | 欧冠 | 葡萄牙体育 vs 曼彻斯特联 | 2:2 | 首选❌；覆盖❌ | 走水 | ✅ | ✅ | (-0.36,+0.74,-0.38) | Noise |
| 3073095 | 欧冠 | 国际米兰 vs 斯图加特 | 2:0 | 首选✅；覆盖✅ | ❌ | ✅ | ✅ | (+0.31,-0.16,-0.14) | 命中免标 |
| 3073120 | 欧冠 | 布鲁日 vs 利物浦 | 0:3 | 首选❌；覆盖✅ | ❌ | ✅ | ✅ | (-0.20,-0.20,+0.41) | Gap-3 |
| 3073107 | 欧冠 | 马德里竞技 vs 维京 | 2:0 | 首选✅；覆盖✅ | ❌ | ❌ | ✅ | (+0.11,-0.08,-0.03) | 命中免标 |
| 3073111 | 欧冠 | 巴黎圣日耳曼 vs 罗马 | 2:2 | 首选❌；覆盖✅ | ✅ | ✅ | ✅ | (-0.64,+0.80,-0.16) | Noise |
| 3073133 | 欧冠 | 里尔 vs 拜仁慕尼黑 | 2:1 | 首选❌；覆盖❌ | ✅ | 输半 | ❌ | (+0.84,-0.23,-0.60) | Gap-3 |
