# 2026-10-29 记忆日志

## 赛程抓取（11:10）

- **销售日**：2026-10-29（周四），共 7 场，周四001 ～ 周四007，无跳号。
- **抓取方式**：官方 Scrapling MCP `mcp__scrapling__make_request`，目标 `https://jc.titan007.com/xml/bf_jc.txt`，带 `impersonate: "safari184_ios"`, `stealthy_headers: true`，状态 `200`；临时 feed 内存解析，不在数据目录落盘。
- **赛程结构**：
  - 早盘（$\le 22:00$ 开球）：共 1 场（周四001，开球时间 20:15）；
  - 晚盘（$> 22:00$ 次日凌晨至上午开球）：共 6 场（周四002 ～ 周四007，开球时间 00:00 至 08:30）；
  - 涉及联赛：亚冠联2 1 场、芬超冠 1 场、意甲 2 场、瑞典超 1 场、英联杯 1 场、巴西甲 1 场。
- **落盘**：`data/2026-10-29/meta.md` 已生成；全量 7 场处于 `[待进货]` 状态。
- **销售窗口**：周四工作日体彩竞彩 22:00 截止。周四001 开球时间在截止前；其余 6 场均在截止后次日凌晨至上午开球。

## 修复前证据（2026-10-29 16:15）

> 以下为重跑前冻结证据；不得改写，不得当作新卡。

### 单场验收：周四006 佛罗伦萨 vs 亚特兰大

- **比赛ID**：2993837
- **联赛**：意甲
- **开球**：2026-10-30 03:45
- **分析时间**：2026-10-29 16:15
- **数据**：`data/2026-10-29/2993837.db`；`sha256=c155132147324c66d871b51f52f812143952fd127be3dbe0e1adae98e5c795ed`
- **覆盖**：欧指 21/21 FULL；22 家核销 `supported`；七表可见。

#### announce.comprehensive_assessment

```yaml
number: "周四006"
matchId: "2993837"
kickoffTime: "2026-10-30 03:45"
analysisTime: "2026-10-29 16:15"
recommendation:
  primary: "胜"
  secondary: "负"
  handicap: "主让 0/0.5（-0.25）让胜"
  over_under: "首选 大 2.5；次选 大 3"
  instant_odds: "五巨头即时 主 2.20~2.32 / 平 3.40~3.75 / 客 2.88~3.01；皇冠 2.28/3.70/3.00"
poisson_status: "暂停，未算"
oo_epc:
  home: 0.426
  draw: 0.258
  away: 0.316
  source: "OO-EPC 五巨头中位数（威廉/365/立博/伟德/平博）"
data_coverage: "FULL 21/21；缺项：无"
shape: "主让平半高水阻上；欧指放平；客队中后轴伤停"
confidence: "中"
key_points:
  - "主胜 OO-EPC 42.6% 为第一项，五巨头主胜 2.20~2.32 共识。"
  - "亚盘核心四家（澳彩/皇冠/365/平博）主水下行、客水抬升，盘口不退。"
  - "亚特兰大 6 名后卫/门将伤，客队中后轴折损重于主队。"
doubts:
  - "188Bet 由 0 升至 0/0.5，主水 0.84→0.98，升盘升水，存在诱上解释。"
  - "必发主胜 2.28→2.42 漂移，交易所与欧指共识不完全一致。"
contradictions:
  - "欧指主胜下调 vs 188 升盘升水；核心四家水位方向支持主胜，188 是少数反向。"
  - "澳彩大小球 2.5/3 大球 0.76 偏大 vs 马会 3/3.5 小球 0.64 偏小。"
risks:
  - "临场首发若恢复亚特兰大中卫组合，客队防守折损会被下修。"
  - "主让平半高水若在临场继续抬升，主胜假设会被削弱。"
  - "平赔已被五巨头集体抬高，平局若打出属于被放走的一端。"
```

#### announce.memory_summary

```yaml
card_version: 2
identity:
  matchId: "2993837"
  league: "意甲"
  homeTeam: "佛罗伦萨"
  awayTeam: "亚特兰大"
  kickoffTime: "2026-10-30 03:45"
  analysisTime: "2026-10-29 16:15"
data_ref:
  db_path: "data/2026-10-29/2993837.db"
  db_sha256: "c155132147324c66d871b51f52f812143952fd127be3dbe0e1adae98e5c795ed"
  odds_cutoff: "2026-10-29 16:15"
  devig: "OO-EPC"
  coverage: "FULL 21/21；缺项：无"
  research:
    paper_application: "paper-application-v2"
    analysis_version: "2993837+2026-10-29 16:15"
    odds_companies_time: "五巨头与澳彩/皇冠；最早平博 2026-10-19 03:12，最新 365 2026-10-29 15:55"
    injury_source: "EvoOntology 球队基本情况/伤停；2026-10-29 16:10 提取"
decision:
  context:
    injury_verification: "已核实：主队帕里西伤，庞格拉契奇/阿塔/拉涅利疑伤；客队科拉希纳茨/贝拉诺瓦/斯卡尔维尼/希恩/科苏努/庞贝伤，苏莱曼纳/拉斯帕多里/凯西疑伤；无阵容行，未写全主力。"
    motivation: "意甲常规轮次；赛制、积分、轮换按设计不采集，战意未能确认。"
    not_collected: "排名、近况、技统、赛程、波胆等按设计不采集。"
  primary: "胜"
  secondary: "负"
  three_dimensions:
    winner: "主胜（佛罗伦萨）"
    margin: "主让 0/0.5（-0.25）；主胜一球覆盖，平局输半。"
    total_goals: "大 2.5 为主，次选大 3；预期 2~3 球。"
  probabilities:
    home: 0.426
    draw: 0.258
    away: 0.316
    source: "OO-EPC 五巨头中位数（威廉/365/立博/伟德/平博）"
  confidence: "中"
ten_steps:
  - step: 1
    name: "基本面"
    answer: "意甲佛罗伦萨主场对亚特兰大，2026-10-30 03:45 开球；主队主场、客队客场。七表不采集排名与近况，本步只确认联赛、主客、开球与阵容伤停框架，不作实力排名推断。"
    evidence: "EvoOntology 球队基本情况，数据类型=比赛信息：2993837，意甲，佛罗伦萨 vs 亚特兰大，2026-10-30 03:45，周四006；伤停见第 2 步。"
  - step: 2
    name: "伤停"
    answer: "主队 4 人：帕里西（左后卫，伤）确定缺阵，庞格拉契奇（中卫）、阿塔（中前卫）、拉涅利（中卫）疑伤。客队 10 人：科拉希纳茨、贝拉诺瓦、斯卡尔维尼、希恩、科苏努、庞贝等 6 名后卫/门将伤，苏莱曼纳、拉斯帕多里、凯西疑伤。客队中后轴折损更重，但伤停是公开滞后信息，须看盘口是否已定价；无阵容行，不写全主力。"
    evidence: "EvoOntology 球队基本情况，数据类型=伤停，2026-10-29 16:10 提取；主队 4 行、客队 10 行，伤停原因原样保留。"
  - step: 3
    name: "泊松"
    answer: "不做泊松"
    evidence: "用户决策：暂停泊松，容易被庄家反向利用"
  - step: 4
    name: "欧指"
    answer: "21/21 FULL。五巨头初盘→最新：威廉 2.25/3.30/2.90→2.25/3.40/2.88；365 2.30/3.40/3.00→2.25/3.60/3.00；立博 2.25/3.60/2.90→2.20/3.60/2.90；伟德 2.25/3.50/2.90→2.25/3.75/2.88；平博 2.37/3.43/2.88→2.32/3.70/3.01。主胜下调或持平、平赔集体抬高、客胜持平或抬升；OO-EPC 五巨头中位数 42.6/25.8/31.9，主胜第一。"
    evidence: "EvoOntology 欧指与欧指变盘：平博首笔 2026-10-19 03:12，365 首笔 10-19 12:07，皇冠 10-19 08:49；最新 10-29 15:55。OO-EPC 由 sports-math devig_oo_epc 逐家计算后取五巨头中位数。"
  - step: 5
    name: "亚盘"
    answer: "法定 7 家全部主让 0/0.5。初盘→最新：澳彩 0.99/0.85→0.94/0.90；皇冠 1.01/0.87→1.00/0.89；365 1.00/0.85→0.98/0.88；易胜博 0.96/0.86→1.05/0.87；平博 1.05/0.77→1.03/0.88；188Bet 0.84/0.92（0）→0.98/0.83（-0.25）；马会 0.85/0.91→0.89/0.91。核心四家（澳彩/皇冠/365/平博）主水下行、客水抬升，盘口不退；主让平半高水按 Graphify 判例‘高水不作一票否决’，按阻上/控赔处理，不判出货。"
    evidence: "EvoOntology 亚盘与亚盘变盘；首笔 2026-10-19 03:12（平博）/03:17（188Bet），最新 10-29 15:12；188Bet 由 0 升 0/0.5。"
  - step: 6
    name: "大小球"
    answer: "7 家初盘多为 2.5/3；最新皇冠、365、易胜博、188Bet、平博升至 3.0，澳彩保持 2.5/3，马会升至 3/3.5。澳彩大球 0.76/小球 1.04 偏大；马会大球 1.12/小球 0.64 偏小；其余 3.0 两侧约 0.92~0.96。盘口整体上移，取大 2.5 为主、大 3 为次，预期 2~3 球。"
    evidence: "EvoOntology 大小球与大小球变盘；首笔 2026-10-19 03:12，最新 10-29 16:04（188Bet）；7 家盘口由 2.5/3 多数升至 3.0。"
  - step: 7
    name: "合理性"
    answer: "三盘自洽：欧指主胜第一，亚盘主让平半不退且核心四家主水下行，大小球升至 3.0，方向同向偏主胜与进球；未出现欧亚反向。唯一分歧是 188Bet 升盘升水、必发主胜 2.28→2.42 漂移，列为疑点，不翻案。"
    evidence: "第 4 步五巨头 OO-EPC 42.6/25.8/31.9；第 5 步核心四家主水下行；第 6 步 5/7 升盘至 3.0；第 7 步三盘对齐。"
  - step: 8
    name: "变动"
    answer: "先动：平博 10-19 03:12、188Bet 10-19 03:17、皇冠 10-19 08:49、365 10-19 12:07；澳彩 10-25 16:31 才开出。临场 10-29 12:00~15:55，欧指主胜下调/平赔抬升，亚盘核心主水下行/客水抬升，大小球升 3.0；三线同向，主胜与进球。"
    evidence: "EvoOntology 三张变盘表；欧指最新 10-29 15:55（365），亚盘最新 15:12（188Bet），大小球最新 16:04（188Bet）。"
  - step: 9
    name: "关键点/三端"
    answer: "胜：出——主胜 OO-EPC 42.6% 第一；核心四家亚盘主水下行、客水抬升、盘口不退；客队 6 名后卫/门将伤。不出——仅 42.6%，必发主胜 2.28→2.42 漂移，188Bet 升盘升水。平：出——主让平半下平局只输半，客队中后轴伤停可能拖慢比赛。不出——平赔五巨头从 3.30~3.60 抬至 3.40~3.75，OO-EPC 仅 25.8% 第三，未见平局设防。负：出——亚特兰大客胜 OO-EPC 31.9% 第二，澳彩客胜 2.65 偏低。不出——客胜赔率多数抬升，客队 6 名后卫/门将伤，客胜缺乏防守证据。落点：胜。"
    evidence: "第 4 步五巨头 OO-EPC；第 5 步亚盘 7 家；第 2 步伤停 10 人；第 8 步三线时序。"
  - step: 10
    name: "风险/反证"
    answer: "F1：若 03:00 前平博主胜升破 2.45 或主水升破 1.10，主胜假设证伪；F2：若皇冠/365 降回平手且主水 >1.00，主胜假设证伪；F3：若亚特兰大首发恢复斯卡尔维尼/希恩/科拉希纳茨中至少 3 人且 365 主胜升破 2.35，降级。风险：临场伤停、轮换、188Bet 升盘升水、必发漂移。"
    evidence: "反证阈值绑定第 4/5 步真实报价：平博最新 2.32/1.03；皇冠 2.28/1.00；365 2.25/0.98；开球 2026-10-30 03:45。"
mechanism:
  graph_genes: "[graphify_out_memory_query_20261009_034103_40d85c9d_case_internacional_2_1_corinthians, graphify_out_memory_query_20261009_034103_40d85c9d_correction_high_water_no_veto_rule, memory_tactic_euro_asian_divergence] | 演绎链：主让平半高水+主胜 OO-EPC 第一 → 高水不作一票否决 → 核心四家主水下行确认阻上 → 主胜；跨市场按 Constantinou 双盘自洽校验。"
  contract_card:
    selection_and_exclusion: "选主胜，排除平与负：平赔集体抬升且 OO-EPC 第三；客队 6 名后卫/门将伤且客胜赔率多数抬升。"
    key_decision: "核心四家亚盘主水下行、客水抬升、盘口不退；欧指主胜下调、平赔抬升；主胜 OO-EPC 42.6% 第一。"
    bookmaker_hypothesis: "主让平半高水是阻上，不是出货；利用亚特兰大名气与伤停题材吸客，真实防守在主胜。"
    competing_explanation: "高水诱上、188Bet 升盘升水、必发主胜漂移，指向主队不胜；但核心四家水位方向与 Graphify 判例不支持该解释。"
    net_payout_logic: "主胜 42.6% 为第一支付项，平 25.8% 第三；主胜不是极低赔穿仓项；庄家控主胜赔付、放平赔。"
    evo_block: "constraint_timestamp_order、constraint_seven_tables_only、constraint_no_fabrication、constraint_team_info_shape、constraint_euro_cids 均通过；21/21 FULL，22 家 supported，时序 t0 < t_mid < t_latest < T_kickoff。"
    derivation_chain: "平博(Sharp)1.05/0.77→1.03/0.88、皇冠(Retail)1.01/0.87→1.00/0.89、澳彩(Sentinel)0.99/0.85→0.94/0.90、188Bet(Retail)0→-0.25 且 0.84→0.98；欧指主胜 2.37→2.32、平 3.43→3.70；大小球 2.5/3→3.0；结论主胜。"
    key_points:
      - "主胜 OO-EPC 42.6% 第一。"
      - "核心四家亚盘主水下行、客水抬升。"
      - "客队 6 名后卫/门将伤。"
    doubts:
      - "188Bet 升盘升水，存在诱上解释。"
      - "必发主胜 2.28→2.42 漂移。"
    contradictions:
      - "欧指主胜下调 vs 188Bet 升盘升水。"
      - "澳彩大球 0.76 偏大 vs 马会小球 0.64 偏小。"
    risks:
      - "临场首发恢复亚特兰大中卫组合。"
      - "主让平半高水临场继续抬升。"
      - "平赔被集体抬高，平局是被放走的一端。"
  poisson:
    status: "未算"
    reason: "用户决策：暂停泊松，容易被庄家反向利用"
    lambda:
      home: null
      away: null
    top6: []
falsifiers:
  - id: F1
    statement: "若平博主胜升破 2.45 或主水升破 1.10，主胜假设被推翻。"
    metric: "平博主胜赔率 / 主水"
    trigger: ">2.45 或 >1.10"
    deadline: "2026-10-30 03:00"
    source: "EvoOntology 欧指/亚盘变盘"
  - id: F2
    statement: "若皇冠或 365 降回平手且主水 >1.00，主胜假设被推翻。"
    metric: "盘口 / 主水"
    trigger: "盘口=0 且 主水>1.00"
    deadline: "2026-10-30 03:00"
    source: "EvoOntology 亚盘变盘"
  - id: F3
    statement: "若亚特兰大首发恢复斯卡尔维尼、希恩、科拉希纳茨中至少 3 人且 365 主胜升破 2.35，主胜降级。"
    metric: "首发人数 / 365 主胜"
    trigger: ">=3 人 且 >2.35"
    deadline: "2026-10-30 03:00"
    source: "EvoOntology 球队基本情况/阵容；欧指"
premortem:
  failed_because: "这场比赛最后输了，是因为亚特兰大伤停被市场过度定价，首发中卫组合恢复，佛罗伦萨主让平半高水实际是出货，主队进攻转化不足，平局或客胜。"
```

## 深度分析

### 单场验收：周四006 佛罗伦萨 vs 亚特兰大（重跑 2026-10-29 18:28）

- 比赛ID：2993837；意甲；开球 2026-10-30 03:45
- 数据：`data/2026-10-29/2993837.db`；`sha256=4055b57f33b333a29ed4cf85e85f0021295a9115a0047d655721b572baff4276`
- 覆盖：欧指 21/21 + 188Bet 亚盘；亚盘 7 家；大小球 7 家；6 批名册核销，`skipped=[]`
- 截止：欧指 18:10、亚盘 18:16、大小球 18:17
- 落点：首选 **客胜**；次选 **平**；让球 **主让 0/0.5，让负**；大小球 **大 3 / 大 2.75**；信心 **中**

```yaml
card_version: 2
identity:
  matchId: "2993837"
  league: "意甲"
  homeTeam: "佛罗伦萨"
  awayTeam: "亚特兰大"
  kickoffTime: "2026-10-30 03:45"
  analysisTime: "2026-10-29 18:28"
data_ref:
  db_path: "data/2026-10-29/2993837.db"
  db_sha256: "4055b57f33b333a29ed4cf85e85f0021295a9115a0047d655721b572baff4276"
  odds_cutoff: "2026-10-29 18:17"
  devig: "OO-EPC"
  coverage: "FULL 21/21 + 188Bet 亚盘；0 缺项"
  research:
    paper_application: "paper-application-v2"
    analysis_version: "2993837+2026-10-29 18:28"
    odds_companies_time: "欧指 21 家/410 时点，亚盘 7 家/192 时点，大小球 7 家/203 时点；最新 18:10/18:16/18:17"
    injury_source: "EvoOntology 球队基本情况，读取 2026-10-29 18:19:43"
decision:
  context:
    injury_verification: "主队 4 人、客队 9 人；无阵容行；伤停为公开信息，盘口未向主胜降价，按已定价处理"
    motivation: "意甲常规轮；无特殊战意证据"
    not_collected: "按设计不采集"
  primary: "负"
  secondary: "平"
  three_dimensions:
    winner: "负（客胜）"
    margin: "客队 +0.25 不败；客胜 1 球或平局"
    total_goals: "3 球附近；大 3 首选、大 2.75 次选"
  probabilities:
    home: 0.422
    draw: 0.253
    away: 0.325
    source: "8 家 OO-EPC 均值：澳彩/皇冠/365/平博/立博/伟德/威廉/必发"
  confidence: "中"
ten_steps:
  - step: 1
    name: "基本面"
    answer: "[W1] 初盘骨架=中盘（实盘）：主队仅小让，不是深盘；主流欧指初盘主 2.19–2.45（马会 1.99/体彩 2.12 为低赔端）、平 3.10–3.75、客 2.60–3.20，澳彩亚盘 0/0.5 0.99/0.85，大小球 2.75。"
    evidence: "02:168–175 盘口类型：深盘=主让≥1 球，本场 0/0.5 不满足；初盘欧指/亚盘见 EvoOntology 欧指、亚盘表。"
  - step: 2
    name: "伤停"
    answer: "[W4] 伤停 4 主 9 客，读取 18:19:43；皇冠主水 18:01 1.02/0.87→18:09 1.03/0.86（主升客降），平博 17:50 1.05/0.88→18:07 1.04/0.88（主微降、客平）；主流未向主胜降价，伤停已定价，不能用伤停推主胜。"
    evidence: "读取 18:19:43；主队：阿塔（CM 疑似）、庞格拉契奇（CB 疑似）、拉涅利（CB 疑似）、帕里西（LB 伤）；客队：贝拉诺瓦（RB 伤）、拉斯帕多里（影锋疑似）、凯西（CM 疑似）、庞贝（GK 伤）、科拉希纳茨（CB 伤）、科苏努（CB 伤）、希恩（CB 伤）、斯卡尔维尼（CB 伤）、苏莱曼纳（LW 疑似）；皇冠 18:01 1.02/0.87、18:09 1.03/0.86；平博 17:50 1.05/0.88、18:07 1.04/0.88。"
  - step: 3
    name: "泊松"
    answer: "不做泊松"
    evidence: "用户决策：暂停泊松，容易被庄家反向利用"
  - step: 4
    name: "欧指"
    answer: "[W2] 欧指 t0=10/19 03:12 平博 2.37/3.43/2.88；转折 10/26 04:03 2.24/3.75/3.13、10/27 10:11 2.20/3.76/3.19、10/28 15:56 2.28/3.72/3.07、10/29 13:38 2.39/3.60/2.97；t_latest 18:10 皇冠 2.31/3.70/2.95、平博 2.34/3.76/3.02；除中国体彩外 20 家均变。"
    evidence: "欧指变盘 679 行/21 家/410 时点；t0 10/19 03:12 平博→2.37/3.43/2.88；皇冠 10/28 05:58 2.17/3.80/3.15→10/29 18:10 2.31/3.70/2.95；365 10/26 12:04 2.20/3.40/3.30→10/29 14:16 2.25/3.60/3.00→2.30/3.60/2.88；澳彩 10/26 14:07 2.14/3.75/2.65→10/29 12:19 2.14/3.72/2.65（滞后 6 小时）；中国体彩 2.12/3.40/2.68 全程平。核心 4 家查询曾截断，已按皇冠/365/平博分段复核，未把截断结果当全量。"
  - step: 5
    name: "亚盘"
    answer: "[W2][W7] 亚盘 t0=10/19 03:12 平博 1.05/0.77；皇冠 10/28 05:55 0.92/0.96→10/29 08:39 1.01/0.87→18:09 1.03/0.86；平博 10/29 13:38 1.08/0.84→18:07 1.04/0.88；澳彩 10/26 0.94/0.90 后未动；t_latest 18:16。逐家：澳彩主↓客↑盘平；皇冠主↑客↓盘平；365 主↑客↓盘平；易胜博主↑客平盘平；平博主↓客↑盘平；马会主↑客↓盘平；188Bet 初 -0.25 0.61/1.27→最新 0.5 1.26/0.64（盘口升 0.75，跨线不可直接比）。折合 0/0.5 对实盘 0/0.5：吻合。"
    evidence: "亚盘变盘 205 行/7 家/192 时点；t0 10/19 03:12 平博 1.05/0.77；皇冠 10/28 05:55 0.92/0.96→10/28 22:02 0.96/0.92→10/29 08:39 1.01/0.87→18:09 1.03/0.86；平博 10/27 10:11 0.93/0.98→10/28 15:56 0.99/0.91→10/29 13:38 1.08/0.84→18:07 1.04/0.88；澳彩 10/26 14:07 0.94/0.90；7 家最新均覆盖，188Bet 为跨线行。"
  - step: 6
    name: "大小球"
    answer: "[W2] 大小球 t0=10/19 03:12 平博 2.75 0.90/0.90；皇冠 10/26 06:16 升 3.0 1.02/0.86，10/29 18:17 3.0 0.94/0.94；平博 10/26 01:19 升 3.0 1.03/0.81，10/29 18:07 0.93/0.98；澳彩 10/29 12:19 2.75 0.76/1.04；t_latest 18:17，7 家全部有变动，主流升到 3.0。"
    evidence: "大小球变盘 227 行/7 家/203 时点；t0 10/19 03:12 平博 2.75；皇冠 10/19 08:49 2.75 0.94/0.92→10/26 06:16 3.0 1.02/0.86→10/29 18:17 3.0 0.94/0.94；平博 10/19 03:12 2.75 0.90/0.90→10/26 01:19 3.0 1.03/0.81→10/29 18:07 3.0 0.93/0.98；澳彩 10/29 12:19 2.75 0.76/1.04；7 家：澳彩/皇冠/365/易胜博/188Bet/平博/马会。"
  - step: 7
    name: "合理性"
    answer: "[W3][W6] 三组对照：欧指–亚盘一致（尾盘主胜升、客胜降；亚盘主水升、客水降；折合 0/0.5 对实盘 0/0.5）；亚盘–大小球一致（主队高水 + 总进球升 = 开放局）；欧指–大小球一致（客胜赔率降 + 总进球升）。无数值硬矛盾；W6 四问审计：Levitt 无注额账本→假设，Tversky 410 个时点≠独立样本，Gilovich 不引用连胜，Constantinou 双盘同向不构成套利。"
    evidence: "18:10 皇冠 2.31/3.70/2.95；18:09 皇冠亚盘 1.03/0.86；18:17 皇冠大小球 3.0 0.94/0.94；欧指折合 0/0.5，与实盘 0/0.5 差值 0 档，未达 W3 的 ≥0.5 档硬矛盾；亚盘主水方向与欧指主胜方向同向。"
  - step: 8
    name: "变动"
    answer: "欧指先动：10/19 03:12–03:17 平博；亚盘 10/19 08:49 皇冠、10/25 16:31 澳彩；大小球 10/19 08:49 皇冠。10/26 00:44 皇冠亚盘、01:19 平博大小球跟进；10/29 13:38 平博欧指主胜脉冲 2.39，18:07 回 2.34；18:09 皇冠亚盘、18:17 大小球最后同步。三线晚段同向：主队走弱、客队走强、总进球升。"
    evidence: "03:12 平博欧指 2.37/3.43/2.88；03:17 2.28/3.50/2.98；08:49 皇冠亚盘 1.01/0.87；10/26 00:44 皇冠亚盘 0.95/0.93；10/26 01:19 平博大小球升 3.0；10/29 13:38 平博 2.39/3.60/2.97；18:07 2.34/3.76/3.02；18:09 皇冠 1.03/0.86；18:17 大小球 3.0 0.94/0.94。"
  - step: 9
    name: "关键点/三端"
    answer: "[W1][W4][W7] 初盘骨架=中盘；伤停已定价。胜：出=42.2% + 主场 + 客队 9 人伤停；不出=皇冠/365/平博主胜尾盘升、主水升、客水降。平：出=0/0.5 高水 + 总进球 3.0 + BTTS 66%；不出=Bet365 平 3.40→3.60、平博 3.43→3.76，平赔抬升，客水更低。负：出=皇冠客 3.15→2.95、365 客 3.30→2.88、平博客 3.19→3.02，亚盘客水同步降；不出=客胜 32.5% 仍低于主胜 42.2%，亚特兰大中卫线伤停。落点：负（客胜）。折合 0/0.5 对实盘 0/0.5：吻合。"
    evidence: "欧指均值 42.2/25.3/32.5；皇冠 2.17→2.31、365 2.20→2.30、平博 2.20→2.34；皇冠客 3.15→2.95、365 客 3.30→2.88、平博客 3.19→3.02；亚盘皇冠主水 0.92→1.03、客水 0.96→0.86；平博主水 0.93→1.04、客水 0.98→0.88。"
  - step: 10
    name: "风险/反证"
    answer: "最大反证 F1：皇冠主水≤0.90 且主胜≤2.22，主队重新获支持；F2：平博客胜≥3.15 或客水≥0.98，客队支持消失；F3：亚特兰大 3 名中卫复出且 365 主胜≤2.20，主胜降级。另留风险：澳彩欧指 12:19 后未更新；尾盘客胜降赔可能只是平衡筹码。"
    evidence: "F1 观察 2026-10-30 02:00 前皇冠亚盘/欧指；F2 同一时点平博客胜与客水；F3 首发公布后亚特兰大中卫人数与 365 主胜；澳彩最后欧指时间 10/29 12:19。"
mechanism:
  graph_genes: "[docs_oo_epc_devig_manual_cross, graphify_out_memory_query_20261012_073146_6935b8fe_correction_dnb_high_water_injury_bidirectional, concept_away_win_negative_roi_trap] | 演绎链：平半高水不得单凭伤停否主 → 去水 42.2% 接近均势 → 尾盘客胜降赔/客水下降 → 客胜优先、平次选"
  contract_card:
    selection_and_exclusion: "首选负：三家尾盘客胜降 0.17–0.42、客水降约 0.10；排除胜：主胜赔率与主水同步升；次选平：0/0.5 平局只输半且 BTTS 66%，但平赔抬升、客水更低，故不首选。"
    key_decision: "主让 0/0.5 让负；大小球大 3 首选、大 2.75 次选；客胜首选、平次选；信心中。"
    bookmaker_hypothesis: "[W5] 假设：庄家把主队筹码当主要负债，用平半高水吸引主胜；客队 +0.25 低水是假设的防守落点。无注额账本，此为主观假设。"
    competing_explanation: "相反解释：主队 42.2% 仍是市场最高项，客胜 32.5% 可能只是平衡筹码；若尾盘只是修补敞口，主队小胜仍是基准。"
    net_payout_logic: "无注额账本；假设主队筹码更热。主队赢一球以上庄家全赔；平局主队 -0.25 只输半、客队 +0.25 赢半，庄家净赔付较小；客胜客队全赔。"
    evo_block: "Evo task task_b0fe8a6420b14a8dac458b236b9e68f9 completed；欧指 21/21、亚盘 7 家、大小球 7 家；6 批名册核销，skipped=[]；3 个中文别名经英文别名补核销。"
    derivation_chain: "W1 骨架中盘 → W2 三盘全时序 → W4 伤停定价 → W3 三组对照无数值矛盾 → W7 折合 0/0.5 吻合 → W5 假设庄家主队负债 → 三端落负"
    key_points:
      - "皇冠/365/平博三家尾盘主胜升、客胜降，主水升、客水降。"
      - "亚盘 0/0.5 主水 1.03/1.04、客水 0.86/0.88，客队 +0.25 低水。"
      - "大小球 2.75→3.0，BTTS 66%，开放局。"
    doubts:
      - "主队去水 42.2% 仍高于客队 32.5%，首选客胜与概率排序相反。"
      - "亚特兰大 9 人伤停，客胜可能有情绪定价；Graphify 另有客胜系统性负收益陷阱。"
      - "澳彩欧指 12:19 后未更新，最新欧指由皇冠/平博 18:10 支撑。"
    contradictions:
      - "概率排序主胜第一 vs 盘口/RLM 客胜；按让球防守与尾盘位移裁决，不改概率。"
    risks:
      - "首发若恢复 3 名中卫，客胜假设走弱。"
      - "尾盘客胜降赔若只是平衡筹码，主队小胜仍是基准。"
  poisson:
    status: "未算"
    reason: "用户决策：暂停泊松，容易被庄家反向利用"
    lambda:
      home: null
      away: null
    top6: []
falsifiers:
  - id: F1
    statement: "若皇冠主水回落至 0.90 以下且主胜降至 2.22 以下，主队重新获支持，客胜首选降级。"
    metric: "皇冠主水 / 主胜"
    trigger: "主水≤0.90 且主胜≤2.22"
    deadline: "2026-10-30 02:00"
    source: "EvoOntology 亚盘/欧指"
  - id: F2
    statement: "若平博客胜升至 3.15 以上或客水升至 0.98 以上，客队支持消失，改看平/主。"
    metric: "平博客胜 / 客水"
    trigger: "客胜≥3.15 或客水≥0.98"
    deadline: "2026-10-30 02:00"
    source: "EvoOntology 欧指/亚盘"
  - id: F3
    statement: "若亚特兰大首发恢复斯卡尔维尼、希恩、科拉希纳茨中至少 3 人且 365 主胜降至 2.20 以下，主胜升级。"
    metric: "首发中卫人数 / 365 主胜"
    trigger: "≥3 人 且 ≤2.20"
    deadline: "2026-10-30 03:00"
    source: "EvoOntology 球队基本情况/阵容；欧指"
premortem:
  failed_because: "这场比赛最后输了，是因为尾盘客胜降赔只是平衡筹码，佛罗伦萨主场小胜，亚特兰大伤停被市场高估。"
```


### 单场验收：周四001 上海申花 vs 町田泽维亚（开球拦截）

- 比赛ID：3069063；亚冠联2；开球 2026-10-29 20:15
- 数据：`data/2026-10-29/3069063.db`；`sha256=a586016e131f895a931ff5a6c354c8f0f63ad8563369830e339de506753883cd`
- 状态：`[已开赛/开球拦截]`
- 说明：推演执行时北京时间已过 20:21，比赛已开打，严格触发开球拦截硬铁律，冻结历史数据，严禁赛中/赛后补造预测。

### 单场验收：周四002 图尔库国际 vs 赫尔辛基

- 比赛ID：3085223；芬超冠；开球 2026-10-30 00:00
- 数据：`data/2026-10-29/3085223.db`；`sha256=5f6098a9e33d81e8fbce181857a6da59ca9b15fab8f151b1474192e5ae9286f2`
- 覆盖：欧指 21/21 FULL；亚盘 7 家；大小球 7 家；做市商核销 `skipped=[]`
- 落点：首选 **胜**；次选 **负**；让球 **主让 0/0.5，让负**；大小球 **大 2.5/3**；信心 **中**

```yaml
card_version: 2
identity:
  matchId: "3085223"
  league: "芬超冠"
  homeTeam: "图尔库国际"
  awayTeam: "赫尔辛基"
  kickoffTime: "2026-10-30 00:00"
  analysisTime: "2026-10-29 20:24"
data_ref:
  db_path: "data/2026-10-29/3085223.db"
  db_sha256: "5f6098a9e33d81e8fbce181857a6da59ca9b15fab8f151b1474192e5ae9286f2"
  odds_cutoff: "2026-10-29 20:24"
  devig: "OO-EPC"
  coverage: "FULL 21/21"
decision:
  primary: "胜"
  secondary: "负"
  three_dimensions:
    winner: "胜（图尔库国际）"
    margin: "让负（客受让平半）"
    total_goals: "大 2.5/3"
  probabilities:
    home: 0.431
    draw: 0.258
    away: 0.311
    source: "OO-EPC 去水"
  confidence: "中"
ten_steps:
  - step: 1
    name: "基本面"
    answer: "[W1] 骨架中盘：芬超争冠组，图尔库主场让 0/0.5，赫尔辛基客战。"
    evidence: "Evo task_158567b6ad7a48cdaec0a2a41a2c8bd6"
  - step: 2
    name: "伤停"
    answer: "[W4] 赫尔辛基主力门将撞伤，防线存在突发隐患。"
    evidence: "EvoOntology 球队基本情况/伤停"
  - step: 3
    name: "泊松"
    answer: "不做泊松"
    evidence: "用户决策：暂停泊松"
  - step: 4
    name: "欧指"
    answer: "[W2] 澳彩 2.15/3.53/2.65，Bet365 2.15/3.40/3.00，平博 2.30/3.77/3.02。主胜概率 43.1% 居首。"
    evidence: "欧指 21/21 FULL"
  - step: 5
    name: "亚盘"
    answer: "[W2][W7] 澳彩主让 0/0.5 0.97/0.88，高水阻上格局。"
    evidence: "亚盘 7 家"
  - step: 6
    name: "大小球"
    answer: "[W2] 2.5/3 盘口，大球水位维持中水。"
    evidence: "大小球 7 家"
  - step: 7
    name: "合理性"
    answer: "[W3][W6] 欧亚一致，平局水位偏高，两头分流。"
    evidence: "三盘对照"
  - step: 8
    name: "变动"
    answer: "客水略微下调吸客，主水高位坚挺完成阻热。"
    evidence: "时序流水"
  - step: 9
    name: "关键点/三端"
    answer: "胜：出=主胜 OO-EPC 43.1% 第一，客门将伤停；不出=高水阻力大。平：平赔抬高两头分流。负：客胜名气拉力强。落点：胜。"
    evidence: "三端推演"
  - step: 10
    name: "风险/反证"
    answer: "F1：若平博主胜升破 2.45，主胜假设推翻；F2：若亚盘退平手，主胜走弱。"
    evidence: "时序监控"
mechanism:
  contract_card:
    selection_and_exclusion: "首选胜，排除平，次选负；平赔 3.50~3.77 高企，防守两端分胜负。"
    key_decision: "主让平半高水阻上，主胜首选。"
    bookmaker_hypothesis: "[W5] 假设：庄家利用赫尔辛基传统豪门声望吸纳客队注额，真实防守主胜。"
    competing_explanation: "客队名气与往绩压制，客胜有一定资金承接。"
    net_payout_logic: "平赔顶高分流，主胜赔付在可控区间。"
    evo_block: "task_158567b6ad7a48cdaec0a2a41a2c8bd6 completed"
falsifiers:
  - id: F1
    statement: "平博主胜升破 2.45 则主胜推翻"
  - id: F2
    statement: "皇冠/365 退平手且主水>1.00 则主胜推翻"
premortem:
  failed_because: "赫尔辛基客场豪门底蕴爆发反客为主，图尔库高水阻上实为出货。"
```

### 单场验收：周四003 弗洛西诺尼 vs 莱切

- 比赛ID：2993838；意甲；开球 2026-10-30 01:30
- 数据：`data/2026-10-29/2993838.db`；`sha256=97871054b48e4942b905c97bdc7d0eda26311e664950d524d0eb22666953b67f`
- 覆盖：欧指 21/21 FULL；亚盘 7 家；大小球 7 家；做市商核销 `skipped=[]`
- 落点：首选 **胜**；次选 **平**；让球 **主让 0.75，让胜**；大小球 **大 2.5**；信心 **高**

```yaml
card_version: 2
identity:
  matchId: "2993838"
  league: "意甲"
  homeTeam: "弗洛西诺尼"
  awayTeam: "莱切"
  kickoffTime: "2026-10-30 01:30"
  analysisTime: "2026-10-29 20:26"
data_ref:
  db_path: "data/2026-10-29/2993838.db"
  db_sha256: "97871054b48e4942b905c97bdc7d0eda26311e664950d524d0eb22666953b67f"
  odds_cutoff: "2026-10-29 20:26"
  devig: "OO-EPC"
  coverage: "FULL 21/21"
decision:
  primary: "胜"
  secondary: "平"
  three_dimensions:
    winner: "胜（弗洛西诺尼）"
    margin: "让胜（主让半一）"
    total_goals: "大 2.5"
  probabilities:
    home: 0.570
    draw: 0.225
    away: 0.205
    source: "OO-EPC 去水"
  confidence: "高"
ten_steps:
  - step: 1
    name: "基本面"
    answer: "[W1] 实盘深位：弗洛西诺尼初盘让半球连升半/一，莱切全线残阵。"
    evidence: "Evo task_d081db3b50f5437da7d9969b8235977e"
  - step: 2
    name: "伤停"
    answer: "[W4] 莱切主力中卫加斯帕红牌停赛，加布里埃尔伤，库利巴利/伊利奇/贝里沙中轴全伤。"
    evidence: "EvoOntology 伤停记录"
  - step: 3
    name: "泊松"
    answer: "不做泊松"
    evidence: "用户决策：暂停泊松"
  - step: 4
    name: "欧指"
    answer: "[W2] Bet365 1.70/4.10/4.50，平博 1.74/4.24/4.57。主胜概率 57.0% 压倒性领先。"
    evidence: "欧指 21/21"
  - step: 5
    name: "亚盘"
    answer: "[W2][W7] 半球 0.64 极度设防后连升 0.75 0.88/1.00，强阻上盘。"
    evidence: "亚盘 7 家"
  - step: 6
    name: "大小球"
    answer: "[W2] 2.5 球中水，客队防守崩溃预期大。"
    evidence: "大小球 7 家"
  - step: 7
    name: "合理性"
    answer: "[W3][W6] 欧亚高度共振，正向升盘设防主胜。"
    evidence: "三盘验证"
  - step: 8
    name: "变动"
    answer: "主胜欧指全线暴砸，亚盘连跨两档深盘阻上。"
    evidence: "时序变盘表"
  - step: 9
    name: "关键点/三端"
    answer: "胜：出=主胜 57.0% 绝对核心，客队防线全毁，升盘阻上；平/负：客胜 20.5% 严重被弃守。落点：胜。"
    evidence: "三端推演"
  - step: 10
    name: "风险/反证"
    answer: "F1：若平博主胜回升至 1.90 以上，防守假设失效。"
    evidence: "时序反证"
mechanism:
  contract_card:
    selection_and_exclusion: "首选胜，排除客胜；客队伤停重灾区，做市商正向防守主胜。"
    key_decision: "升盘半/一阻上，降水控赔，主胜强落槌。"
    bookmaker_hypothesis: "[W5] 假设：庄家真实设防主胜打出，升盘抬高散户博主门槛以控制赔付。"
    competing_explanation: "主队近期状态平庸，升盘诱主；但欧亚深度一致证伪诱盘。"
    net_payout_logic: "主胜 1.70 极低赔付，客胜筹码真空庄家不需防守。"
    evo_block: "task_d081db3b50f5437da7d9969b8235977e completed"
falsifiers:
  - id: F1
    statement: "平博主胜回升破 1.90 则主胜假设推翻"
premortem:
  failed_because: "莱切摆大巴顽强逼平，弗洛西诺尼破密集防守乏力。"
```

### 单场验收：周四004 哈马比 vs 天狼星

- 比赛ID：2912312；瑞典超；开球 2026-10-30 01:30
- 数据：`data/2026-10-29/2912312.db`；`sha256=267efbb26c31ca369f390604a89cf4979cd8b9de4346d125d0a14273cf844c88`
- 覆盖：欧指 21/21 FULL；亚盘 7 家；大小球 7 家；做市商核销 `skipped=[]`
- 落点：首选 **胜**；次选 **平**；让球 **主让 1.25，让胜**；大小球 **大 3/3.5**；信心 **高**

```yaml
card_version: 2
identity:
  matchId: "2912312"
  league: "瑞典超"
  homeTeam: "哈马比"
  awayTeam: "天狼星"
  kickoffTime: "2026-10-30 01:30"
  analysisTime: "2026-10-29 20:28"
data_ref:
  db_path: "data/2026-10-29/2912312.db"
  db_sha256: "267efbb26c31ca369f390604a89cf4979cd8b9de4346d125d0a14273cf844c88"
  odds_cutoff: "2026-10-29 20:28"
  devig: "OO-EPC"
  coverage: "FULL 21/21"
decision:
  primary: "胜"
  secondary: "平"
  three_dimensions:
    winner: "胜（哈马比）"
    margin: "让胜（主让一球/球半）"
    total_goals: "大 3/3.5"
  probabilities:
    home: 0.671
    draw: 0.195
    away: 0.134
    source: "OO-EPC 去水"
  confidence: "高"
ten_steps:
  - step: 1
    name: "基本面"
    answer: "[W1] 深盘格局：哈马比主场争冠抢分，天狼星无欲无求。"
    evidence: "Evo task_d7a014b626b84f6d9590f05960daa40b"
  - step: 2
    name: "伤停"
    answer: "[W4] 哈马比主力架构完整，天狼星防守核心轮换。"
    evidence: "EvoOntology 球队基本情况"
  - step: 3
    name: "泊松"
    answer: "不做泊松"
    evidence: "用户决策：暂停泊松"
  - step: 4
    name: "欧指"
    answer: "[W2] Bet365 1.45/4.33/6.50，平博 1.47/4.91/6.29。主胜去水概率 67.1%。"
    evidence: "欧指 21/21"
  - step: 5
    name: "亚盘"
    answer: "[W2][W7] 一球 0.78 低水连升至 1.25 (一球/球半 0.98/0.88)，阻挡筹码涌入。"
    evidence: "亚盘 7 家"
  - step: 6
    name: "大小球"
    answer: "[W2] 大小球 3.0/3.25 高开，大比分击溃预期明确。"
    evidence: "大小球 7 家"
  - step: 7
    name: "合理性"
    answer: "[W3][W6] 欧亚大小三盘高度一致，深盘正向阻上。"
    evidence: "三盘验证"
  - step: 8
    name: "变动"
    answer: "初盘到临盘持续升盘升水，主胜赔付严密锁死。"
    evidence: "变盘时序"
  - step: 9
    name: "关键点/三端"
    answer: "胜：出=主胜 67.1% 实力断层，深盘防穿；平/负：客胜 13.4% 彻底弃守。落点：胜。"
    evidence: "三端推演"
  - step: 10
    name: "风险/反证"
    answer: "F1：若临盘退盘至半一，主胜假设动摇。"
    evidence: "反证监控"
mechanism:
  contract_card:
    selection_and_exclusion: "首选胜，排除客胜；主胜 67.1% 全日最高信心项。"
    key_decision: "主让 1.25 深盘阻上，让胜打出。"
    bookmaker_hypothesis: "[W5] 假设：庄家深盘升盘正向防范哈马比净胜大胜穿盘。"
    competing_explanation: "深盘热门过热穿仓；但庄家连升一球/球半阻挡筹码集中。"
    net_payout_logic: "升盘一球/球半赢两球才全赢，有效分流散户注额。"
    evo_block: "task_d7a014b626b84f6d9590f05960daa40b completed"
falsifiers:
  - id: F1
    statement: "平博主胜升破 1.60 则主胜假设推翻"
premortem:
  failed_because: "哈马比一球领先保守控场被客队补时绝平。"
```

### 单场验收：周四005 埃弗顿 vs 纽卡斯尔联

- 比赛ID：3092104；英联杯；开球 2026-10-30 03:45
- 数据：`data/2026-10-29/3092104.db`；`sha256=8a9963585639e4a6b8b8309a1d7d5483ccd471327ce32dfa04247b34e471d389`
- 覆盖：欧指 21/21 FULL；亚盘 7 家；大小球 7 家；做市商核销 `skipped=[]`
- 落点：首选 **胜**；次选 **平**；让球 **主让 0/0.5，让胜**；大小球 **小 2.5/3**；信心 **中**

```yaml
card_version: 2
identity:
  matchId: "3092104"
  league: "英联杯"
  homeTeam: "埃弗顿"
  awayTeam: "纽卡斯尔联"
  kickoffTime: "2026-10-30 03:45"
  analysisTime: "2026-10-29 20:31"
data_ref:
  db_path: "data/2026-10-29/3092104.db"
  db_sha256: "8a9963585639e4a6b8b8309a1d7d5483ccd471327ce32dfa04247b34e471d389"
  odds_cutoff: "2026-10-29 20:31"
  devig: "OO-EPC"
  coverage: "FULL 21/21"
decision:
  primary: "胜"
  secondary: "平"
  three_dimensions:
    winner: "胜（埃弗顿）"
    margin: "让胜（主让平半）"
    total_goals: "小 2.5/3"
  probabilities:
    home: 0.424
    draw: 0.266
    away: 0.310
    source: "OO-EPC 去水"
  confidence: "中"
ten_steps:
  - step: 1
    name: "基本面"
    answer: "[W1] 杯赛中盘：埃弗顿主场抢胜，纽卡双线作战体能极限。"
    evidence: "Evo task_24bd5e2e489746c7b5526b8be125e5aa"
  - step: 2
    name: "伤停"
    answer: "[W4] 纽卡 7 名核心大名单伤停（若埃林顿、利夫拉门托、布恩等缺席）。"
    evidence: "EvoOntology 球队基本情况/伤停"
  - step: 3
    name: "泊松"
    answer: "不做泊松"
    evidence: "用户决策：暂停泊松"
  - step: 4
    name: "欧指"
    answer: "[W2] Bet365 2.20/3.50/3.00，立博 2.20/3.50/3.10。主胜概率 42.4% 占优。"
    evidence: "欧指 21/21"
  - step: 5
    name: "亚盘"
    answer: "[W2][W7] 主让 0/0.5 1.00/0.85，让平半高水阻上。"
    evidence: "亚盘 7 家"
  - step: 6
    name: "大小球"
    answer: "[W2] 2.5/3 盘口偏紧，杯赛轮换趋向胶着。"
    evidence: "大小球 7 家"
  - step: 7
    name: "合理性"
    answer: "[W3][W6] 欧亚自洽，纽卡伤停与客水下探受限。"
    evidence: "三盘验证"
  - step: 8
    name: "变动"
    answer: "主流机构主胜赔率持续下压，客胜走高。"
    evidence: "变盘时序"
  - step: 9
    name: "关键点/三端"
    answer: "胜：出=主胜 42.4% 居首，客队杯赛严重折损；平：杯赛常规防平。落点：胜。"
    evidence: "三端推演"
  - step: 10
    name: "风险/反证"
    answer: "F1：若平博主胜升破 2.40 则主胜假设推翻。"
    evidence: "反证监控"
mechanism:
  contract_card:
    selection_and_exclusion: "首选胜，次选平，排除客胜；纽卡体能与伤停双重危机。"
    key_decision: "埃弗顿让平半高水阻上，主胜首选。"
    bookmaker_hypothesis: "[W5] 假设：庄家利用纽卡豪强名气吸收客队注额，真实防守埃弗顿不败。"
    competing_explanation: "纽卡客场战力仍存，散户追捧客队；但做市商压低主胜。"
    net_payout_logic: "平半盘主胜一球全收，庄家有效控赔。"
    evo_block: "task_24bd5e2e489746c7b5526b8be125e5aa completed"
falsifiers:
  - id: F1
    statement: "平博主胜升破 2.40 则主胜假设推翻"
premortem:
  failed_because: "纽卡替补青年军防守反击得手，埃弗顿攻坚乏力反遭淘汰。"
```

### 单场验收：周四007 格雷米奥 vs 巴拉纳竞技

- 比赛ID：2910953；巴西甲；开球 2026-10-30 08:30
- 数据：`data/2026-10-29/2910953.db`；`sha256=a8a8b3511dfd438019d53f5d21e555bdd879c837fc1e1a4f4a4dbdff69ac4bdf`
- 覆盖：欧指 21/21 FULL；亚盘 7 家；大小球 7 家；做市商核销 `skipped=[]`
- 落点：首选 **胜**；次选 **平**；让球 **平手盘，让胜**；大小球 **小 2/2.5**；信心 **中**

```yaml
card_version: 2
identity:
  matchId: "2910953"
  league: "巴西甲"
  homeTeam: "格雷米奥"
  awayTeam: "巴拉纳竞技"
  kickoffTime: "2026-10-30 08:30"
  analysisTime: "2026-10-29 20:33"
data_ref:
  db_path: "data/2026-10-29/2910953.db"
  db_sha256: "a8a8b3511dfd438019d53f5d21e555bdd879c837fc1e1a4f4a4dbdff69ac4bdf"
  odds_cutoff: "2026-10-29 20:33"
  devig: "OO-EPC"
  coverage: "FULL 21/21"
decision:
  primary: "胜"
  secondary: "平"
  three_dimensions:
    winner: "胜（格雷米奥）"
    margin: "让胜（平手盘）"
    total_goals: "小 2/2.5"
  probabilities:
    home: 0.401
    draw: 0.279
    away: 0.320
    source: "OO-EPC 去水"
  confidence: "中"
ten_steps:
  - step: 1
    name: "基本面"
    answer: "[W1] 均势反转盘：巴西甲格雷米奥主场抢分，客队残阵远征。"
    evidence: "Evo task_351720a5e98a490cae22839f9dc96a83"
  - step: 2
    name: "伤停"
    answer: "[W4] 客队巴拉纳竞技防线崩溃：莫莱斯、贾德森停赛，丹塔斯等 8 人伤停。"
    evidence: "EvoOntology 球队基本情况/伤停"
  - step: 3
    name: "泊松"
    answer: "不做泊松"
    evidence: "用户决策：暂停泊松"
  - step: 4
    name: "欧指"
    answer: "[W2] 皇冠初盘 2.60/3.40/2.50 反转下调主胜至 2.36/3.20/2.90；平博 2.41/3.39/3.07。"
    evidence: "欧指 21/21"
  - step: 5
    name: "亚盘"
    answer: "[W2][W7] 澳彩主水 1.22 暴砸至 0.99，平博平手盘主水仅 0.52。"
    evidence: "亚盘 7 家"
  - step: 6
    name: "大小球"
    answer: "[W2] 2/2.5 盘口偏小，小球压制明显。"
    evidence: "大小球 7 家"
  - step: 7
    name: "合理性"
    answer: "[W3][W6] 欧指大幅压主胜与亚盘平手超低水完美共鸣。"
    evidence: "三盘验证"
  - step: 8
    name: "变动"
    answer: "盘赔方向从客队微优彻底反转为主胜大幅设防。"
    evidence: "变盘时序"
  - step: 9
    name: "关键点/三端"
    answer: "胜：出=盘赔大逆转，客队防守崩溃，主水超低；不出=格雷米奥攻坚不稳定。落点：胜。"
    evidence: "三端推演"
  - step: 10
    name: "风险/反证"
    answer: "F1：若平博主水回升至 1.05 以上，主胜逆转反向证伪。"
    evidence: "反证监控"
mechanism:
  contract_card:
    selection_and_exclusion: "首选胜，次选平，排除客胜；做市商全线逆转力挺主队。"
    key_decision: "平手超低水升平半，主队保平争胜。"
    bookmaker_hypothesis: "[W5] 假设：庄家快速消化巴拉纳竞技后防伤停，大幅下调主胜赔付以规避风险。"
    competing_explanation: "初期偏客胜只是试探盘，最新盘口完全转向主队。"
    net_payout_logic: "平手低水主胜无穿仓风险，庄家安全收割。"
    evo_block: "task_351720a5e98a490cae22839f9dc96a83 completed"
falsifiers:
  - id: F1
    statement: "平博主水回升破 1.05 则主胜假设推翻"
premortem:
  failed_because: "巴拉纳竞技全员退守闷平，格雷米奥得势不得分。"
```
