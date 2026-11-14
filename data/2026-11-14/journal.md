# 2026-11-14 记忆日志

## 赛程抓取（04:03）

- **销售日**：2026-11-14（周六），当日开售 **6 场**（周六001 ～ 周六010（共 6 场））。
- **抓取方式**：`ingest_spider.py --mode schedule`，目标 `https://jc.titan007.com/xml/bf_jc.txt?1794600187911`，`impersonate: "safari184_ios"`，状态 `200`。
- **落盘**：`data/2026-11-14/meta.md` 已同步更新。

## 阶段一进货与 M1 验身（04:21）

- 本批 6 场均重新抓取 20/20 端点，状态全 `ok`；每场 ETLX `GATE_FINAL` 通过，7 表、0 视图、SQLite 完整性 `ok`，最终库均已落盘。进货耗时每场 41.7–47.2 秒；首次抓取调试日志泄洪，静默重跑后正常。
- 周六001 `3000179`：`task_c19011c609ca4222b9fb3f3cd6768d68`，`ontology_v7`，SHA256 `7D72D0DB04DE14081496EB835F263638E668FB2CFDA83D986ECF79555E24C64F`；M1 赛程身份一致、未截断。
- 周六002 `3000178`：`task_13d0671b8eb7403cad3c9ed582ffc570`，`ontology_v7`，SHA256 `F6F099AD58C02DE4AE3779D73CFAD8E4ACB494FAF420C27423F1B96739FC570A`；M1 赛程身份一致、未截断。
- 周六005 `2996544`：`task_28f0d7a7de5f44e0823760f8c024d434`，`ontology_v7`，SHA256 `C9341F03CAD0980014B17786F27E5086E0C66AD517657FFE15FBE6DFF7AEC4A6`；M1 赛程身份一致、未截断。
- 周六008 `2996548`：`task_182142c290b54fbeb3afb348de9ec0b8`，`ontology_v7`，SHA256 `7C62970C82694AEE92C71B351F4E95AA03E368A514E5C71712144126F5A31DC7`；M1 赛程身份一致、未截断。
- 周六009 `2996550`：`task_e2706c63079042408024c1f8edb1e446`，`ontology_v7`，SHA256 `BAA410BED93C312C269907F1994AF98DB399BC9DE6CC46DF4AA60CD3765E4CB4`；M1 赛程身份一致、未截断。
- 周六010 `2996545`：`task_5e5d2ceb065847468dbe79b107d899a5`，`ontology_v7`，SHA256 `F15C69A477C16A1F8BB21B78FDCB3C163A4BCD40F5E460C93A3BE6693116164E`；M1 赛程身份一致、未截断。

## 深度分析

### 已封存：周六002｜3000178

```yaml
announce:
  comprehensive_assessment:
    match_header: "周六002 | 3000178 | RB大宫松鼠 vs 山形山神 | 日职乙 | 2026-11-14 13:00 | 分析2026-11-14 10:18"
    picks: {1x2_primary: "胜", 1x2_secondary: "平", ah: "主让半一，上盘", ou_primary: "大3.0（轻倾，3球走水保护）", ou_secondary: "小3.0（反向对冲）"}
    poisson_status: "暂停（未算）"
    oo_epc_probabilities: "平博177：胜57.4805% / 平21.3677% / 负21.1518%；主胜初终+4.95个百分点"
    coverage: "FULL (21/21)；七表九维完整；阵容0行合法valid_empty"
    key_points: ["主胜概率居首，平博主胜1.83降至1.70", "终盘7/7主让半一，门槛未退", "客队两名中卫伤停，阵容0行待临盘复核"]
    doubts: ["平博上盘水晚间低点0.82回升至0.89，delta_w_late=+0.07", "体彩主胜去水62.76%高于平博，仅作散户偏见雷达"]
    contradictions: ["欧指主胜增强与平博亚盘末段反抽存在局部张力", "大小球固定3球，未见结构性反向剪刀差"]
    confidence: "中"
    risks: ["阵容未发布；主队关键位置新增缺阵需重审", "平博退回半球或上盘水升至0.98以上且主胜概率下降至少5个百分点时主选失效", "总进球3球时大小球走水"]
  memory_summary:
    card_version: 3
    identity: {matchId: "3000178", lotteryNumber: "周六002", league: "日职乙", homeTeam: "RB大宫松鼠", awayTeam: "山形山神", kickoffTime: "2026-11-14 13:00", salesDate: "2026-11-14", analysisTime: "2026-11-14 10:18"}
    regime: {league_tier: "次级联赛", ah_tier_and_refund: "中盘半一(-0.75); half_refund", ou_tier: "开放大球(>=2.75)"}
    market_vector:
      ah_line_water: "平博47：半球@0.83 -> 半一@0.93 -> 半一@0.82 -> 半一@0.89；终盘7/7半一"
      euro_1x2: "平博177：1.83/3.95/3.63 -> 1.65极值 -> 1.70/4.31/4.35"
      ou_line_water: "平博47：3@0.86 -> 3@0.82 -> 3@0.86；未降档"
      tier_divergence: "尖锐与商业欧指支持主队；体彩偏低主胜隔离；平博亚盘末段反抽"
      tension_scalars: {delta_p_pin: "+4.95%", revert_ratio: "约27.8%", delta_w_late: "+0.07", delta_over_late: "+0.04", ah_euro_gap: "半一实盘与欧指方向吻合"}
    wiki_scan: {table: "index.md#三", rows: 9, matched: 0}
    wiki_hits: []
    data_ref:
      ontology_version: "ontology_v7"
      evo_task_id: "task_13d0671b8eb7403cad3c9ed582ffc570"
      seven_tables_zero_truncation: true
      db_path: "data/2026-11-14/3000178.db"
      db_sha256: "F6F099AD58C02DE4AE3779D73CFAD8E4ACB494FAF420C27423F1B96739FC570A"
      odds_cutoff: "2026-11-14 03:59（欧指）；亚盘03:36；大小球02:00"
      devig: "devig_oo_epc_batch；21家；唯一一次批量调用"
      euro_coverage: "FULL (21/21)"
      roster_target: 21
      resolved_count: 21
      constraints_checked: ["constraint_seven_tables_only", "constraint_no_fabrication", "constraint_team_info_shape", "constraint_team_info_completeness", "con_seven_tables_zero_limit", "constraint_timestamp_order", "constraint_static_vs_movement_scope", "constraint_movement_no_limit_and_source_dedup", "con_three_market_mandatory_join", "constraint_cross_market_cid_mapping", "constraint_euro_cids", "constraint_anti_injury_falsification", "constraint_movement_time_window_split", "constraint_commercial_vs_sharp_anchor"]
      constraints_total: 14
      constraints_failed: []
      constraints_source: "resolve"
      resolve_truncated: false
      truncated_events: []
      events_count: 18
      semantic_calls_count: 3
      coverage: "FULL (21/21)；七表九维：8 present，1 valid_empty（阵容未发布）"
      coverage_manifest:
        - {dimension: "身份/阵容/伤停", table: "球队基本情况", scope: "比赛信息、阵容、伤停", expected_rows: "比赛信息1、阵容0、伤停3", observed_rows: "比赛信息1、阵容0、伤停3", state: "valid_empty", event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q01_identity", count_event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q02_team_type_counts", result: "ok；truncated=false", empty_reason: "[阵容未发布: 0行, 待开球前30-45m临盘复核]"}
        - {dimension: "欧指静态", table: "欧指", scope: "21家机构", expected_rows: 21, observed_rows: 21, state: "present", event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q03_euro_summary", count_event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q17_seven_table_counts", result: "ok；truncated=false"}
        - {dimension: "亚盘静态", table: "亚盘", scope: "7家机构", expected_rows: 7, observed_rows: 7, state: "present", event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q04_ah_summary", count_event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q17_seven_table_counts", result: "ok；truncated=false"}
        - {dimension: "大小球静态", table: "大小球", scope: "7家机构", expected_rows: 7, observed_rows: 7, state: "present", event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q05_ou_summary", count_event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q17_seven_table_counts", result: "ok；truncated=false"}
        - {dimension: "欧指全时序", table: "欧指变盘", scope: "21家、半开窗口、机构/时间/rowid", expected_rows: 149, observed_rows: 149, state: "present", event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q10_euro_slice_1,evt_13d0671b8eb7403cad3c9ed582ffc570_q11_euro_slice_2,evt_13d0671b8eb7403cad3c9ed582ffc570_q14_euro_four_points", count_event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q06_euro_move_counts,evt_13d0671b8eb7403cad3c9ed582ffc570_q09_euro_slice_counts", result: "ok；truncated=false"}
        - {dimension: "亚盘全时序", table: "亚盘变盘", scope: "7家、机构/时间/rowid", expected_rows: 51, observed_rows: 51, state: "present", event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q12_ah_full,evt_13d0671b8eb7403cad3c9ed582ffc570_q15_ah_four_points", count_event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q07_ah_move_counts", result: "ok；truncated=false"}
        - {dimension: "大小球全时序", table: "大小球变盘", scope: "7家、机构/时间/rowid", expected_rows: 48, observed_rows: 48, state: "present", event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q13_ou_full,evt_13d0671b8eb7403cad3c9ed582ffc570_q16_ou_four_points", count_event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q08_ou_move_counts", result: "ok；truncated=false"}
        - {dimension: "亚盘四时点", table: "亚盘变盘", scope: "7家", expected_rows: 7, observed_rows: 7, state: "present", event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q15_ah_four_points", count_event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q07_ah_move_counts", result: "ok；truncated=false"}
        - {dimension: "大小球四时点", table: "大小球变盘", scope: "7家", expected_rows: 7, observed_rows: 7, state: "present", event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q16_ou_four_points", count_event_id: "evt_13d0671b8eb7403cad3c9ed582ffc570_q08_ou_move_counts", result: "ok；truncated=false"}
      task_completion: {status: "completed", final_answer: "official finish_ontology_task completed; verdict equals decision"}
      worker_receipt: {matchId: "3000178", batch_id: "2026-11-14-acceptance", attempt: 0, state: "completed", phase: "交接", error_class: "none", retry_count: 0, disposition: "已封存", heartbeat: "unknown"}
      research: {paper_application: "paper-application-v2", analysis_version: "3000178+2026-11-14T10:18:00+08:00", odds_companies_time: "截至2026-11-14 03:59", injury_source: "球队基本情况·伤停"}
    decision:
      context: {injury_verification: "阵容0行；主队门将1人、客队中卫2人伤停；核心度未核实", motivation: "欧亚主线支持主队；伤停仅作价格已消化假设", not_collected: "战绩、排名、交锋、技统、赛程密度、波胆、注额账本按设计不采集"}
      primary: "胜"
      secondary: "平"
      three_dimensions: {winner: "主胜首选；平局防守；客胜最弱", margin: "主让半一，上盘方向；平博末段反抽使信心为中", total_goals: "大3.0轻倾；总进球3球附近"}
      probabilities: {home: 0.574805, draw: 0.213677, away: 0.211518, source: "Pinnacle cid=177 latest OO-EPC"}
      confidence: "中"
    ten_steps:
      - {step: 1, name: "亚盘", answer: "[W1][W7] 中盘半一；188Bet、平博由半球升半一，终盘7/7半一。", evidence: "q04、q12、q15；亚盘51行完整"}
      - {step: 2, name: "欧指", answer: "[W2] 平博主胜1.83->1.70，平3.95->4.31，客3.63->4.35；主胜去水+4.95pp。", evidence: "q03、q10、q11、q14、sports-math批量结果"}
      - {step: 3, name: "大小球", answer: "[W2] 主流固定3球；平博3@0.86->3@0.82->3@0.86，delta_over_late=+0.04。", evidence: "q05、q13、q16；大小球48行完整"}
      - {step: 4, name: "泊松", answer: "不做泊松", evidence: "项目决策：泊松暂停"}
      - {step: 5, name: "基本面", answer: "仅确认日职乙、主客队和开球时间；阵容、战绩、排名、交锋等不补造。", evidence: "q01身份结果；阵容0行"}
      - {step: 6, name: "伤停", answer: "[W4] [阵容未发布: 0行, 待开球前30-45m临盘复核]；主队门将1人、客队中卫2人；定价已消化假设。", evidence: "q01_identity；亚盘q12/q15"}
      - {step: 7, name: "合理性", answer: "[W3][W6] 欧指—亚盘总体一致；亚盘—大小球一致；欧指—大小球无结构性冲突。", evidence: "q14、q15、q16、Graphify三触点"}
      - {step: 8, name: "变动", answer: "[W2] 早段升半一，临盘平博上盘水反抽0.07；欧指主胜仍强，信心不升高。", evidence: "q10/q11、q15、q16"}
      - {step: 9, name: "关键点", answer: "[W7] 胜：欧指主胜概率最高、半一共识、客队中卫伤停；平：亚盘末段反抽作防守；负：三端最弱。首选胜，次选平。", evidence: "三端落槌；OO-EPC与7家亚盘终盘一致"}
      - {step: 10, name: "风险", answer: "看到半一共识与主胜增强；可能看错阵容或平博退盘；若反证触发应停；次选平局承担压力。", evidence: "F1/F2绑定阵容、亚盘和平博欧指阈值"}
    mechanism:
      graph_genes: "Anti-Injury-Bait；欧亚折合公允均衡；Late-Window Monotonicity Gate；体彩与平博剪刀差隔离"
      contract_card:
        selection_and_exclusion: "主胜首选，平局次选；不单挑客胜。主胜由平博OO-EPC、亚盘半一共识和多数欧指支持；平局覆盖平博上盘末段反抽与阵容未知。"
        key_decision: "胜 / 平 / 主让半一上盘 / 大3.0轻倾"
        bookmaker_hypothesis: "假设庄家用主队低赔和客队中卫伤停形成主胜热度，再用半一低中水控制净赔付；平博末段反抽提示二次平衡，故不升高信心。"
        competing_explanation: "平博末段反抽可能代表主队上盘承压；澳彩早段主胜走弱、体彩主胜过低也可能放大主胜热度。"
        net_payout_logic: "主队低赔与半一门槛压缩热门赔付；客胜赔率抬高后筹码真空，平局保留反向防守。"
        evo_block: "14项severity=block约束均通过；体彩1129隔离；阵容0行合法未发布；变盘按时间和rowid完整核对；无违背·全量通过"
        derivation_chain: "欧指支持主队 -> 升半一且7/7守半一 -> 大小球固定3球且无反向剪刀差 -> 伤停按价格已消化假设 -> 主胜首选、平局防守。"
        key_points: ["主胜OO-EPC57.48%居首，初终+4.95pp", "终盘亚盘7/7主让半一", "平博末段上盘水反抽0.07"]
        doubts: ["阵容未发布", "体彩与平博主胜概率差异5.28个百分点"]
        contradictions: ["平博欧指主胜增强与亚盘末段反抽局部冲突", "澳彩早段主胜概率下降"]
        risks: ["开球前新增主队中轴缺阵", "平博退回半球或上盘水升至0.98以上"]
      falsifiers:
        - {id: "F1", statement: "阵容发布后主队关键位置大面积缺阵", metric: "阵容记录；亚盘主让半一", trigger: "关键缺阵且平博/皇冠退回半球或主水>=1.00", deadline: "开球前30–45分钟", source: "球队基本情况、亚盘变盘"}
        - {id: "F2", statement: "临盘主队防守门槛瓦解", metric: "平博上盘水、主胜OO-EPC", trigger: "上盘水>=0.98且主胜概率较终盘下降>=5个百分点", deadline: "开球前", source: "亚盘变盘、欧指变盘"}
      premortem: {failed_because: "阵容发布后主队关键位置缺阵，升半一只是热度，或平博反抽被低估。"}
```

### 已封存：周六001｜3000179

```yaml
announce:
  comprehensive_assessment:
    match_header: "周六001 | 3000179 | 湘南海洋 vs 横滨FC | 日职乙 | 2026-11-14 13:00 | 分析2026-11-14 10:37"
    picks: {1x2_primary: "负（横滨FC胜）", 1x2_secondary: "平", ah: "横滨FC -0.25（主队受让+0.25）", ou_primary: "小2.75", ou_secondary: "小2.5"}
    poisson_status: "暂停（未算）"
    oo_epc_probabilities: "平博177：主26.72% / 平25.12% / 客48.16%；客胜初终+1.32个百分点"
    coverage: "FULL（七表7/7；九维9/9；欧指21/21）；阵容0行合法valid_empty"
    key_points: ["平博客胜去水48.16%居首", "平博与188Bet升客让半球但客水1.02高挂，Bet365回撤平半", "大小球主线2.5/3偏小，限制客队大胜"]
    doubts: ["阵容未发布，伤停无法绑定首发", "最新物理变盘早于真正临盘6小时窗口", "亚盘半球与平半存在机构分歧"]
    contradictions: ["欧指客胜增强与半球高客水并存", "体彩与平博客胜剪刀差3.43个百分点", "小球保护平局但平赔未形成强压缩"]
    confidence: "低（⚠️观望）"
    risks: ["临盘两家以上回撤平半且客水升高", "大小球升档并大球低水", "主队实际首发优于伤停记录"]
  memory_summary:
    card_version: 3
    identity: {matchId: "3000179", lotteryNumber: "周六001", league: "日职乙", homeTeam: "湘南海洋", awayTeam: "横滨FC", kickoffTime: "2026-11-14 13:00", salesDate: "2026-11-14", analysisTime: "2026-11-14 10:37"}
    regime: {league_tier: "次级联赛", ah_tier_and_refund: "客让平半(-0.25)主线；局部客让半球", ou_tier: "标准偏小（主线2.5/3）"}
    market_vector:
      ah_line_water: "P47/P42由客让平半升客让半球、客水1.02；P8回客让平半、客水0.78"
      euro_1x2: "P177：3.31/3.56/2.04 -> 3.53/3.74/2.02；客胜OO-EPC48.16%"
      ou_line_water: "P47：2.5/3大0.97/小0.79 -> 大0.98/小0.86；部分机构退2.5"
      tier_divergence: "尖锐盘支持客胜，亚洲盘升档不一致，体彩隔离为散户雷达"
      tension_scalars: {delta_p_pin: "主-0.94pp / 平-0.38pp / 客+1.32pp", revert_ratio: "未统一计算", delta_w_late: "P47 +0.02", delta_over_late: "P47 +0.02", ah_euro_gap: "半球与平半分歧，不强行折算"}
    wiki_scan: {table: "index.md#三", rows: 9, matched: 2}
    wiki_hits:
      - {page: "playbooks/03-price-over-handicap", status: "stable", not_check: "passed", trigger: "客胜概率居首但亚盘升半球高水且Bet365回撤平半", effect: "保留客胜，AH降级为客让平半，拒追分歧半球"}
      - {page: "playbooks/06-ou-handicap-divergence", status: "stable", not_check: "passed", trigger: "主线2.5/3、小球偏低水、部分退2.5", effect: "进球空间收缩，限制客队大胜叙事"}
    data_ref:
      ontology_version: "ontology_v7"
      evo_task_id: "task_c19011c609ca4222b9fb3f3cd6768d68"
      seven_tables_zero_truncation: true
      db_path: "data/2026-11-14/3000179.db"
      db_sha256: "7D72D0DB04DE14081496EB835F263638E668FB2CFDA83D986ECF79555E24C64F"
      odds_cutoff: "物理变盘最新2026-11-14 04:03；未取得真正临盘6小时报价"
      devig: "OO-EPC；Goto-OO-EPC-Batch；21家一次完成"
      euro_coverage: "FULL (21/21)"
      roster_target: 21
      resolved_count: 21
      constraints_total: 18
      constraints_failed: []
      constraints_source: "resolve"
      resolve_truncated: false
      truncated_events: []
      events_count: 22
      semantic_calls_count: 4
      coverage: "FULL（七表7/7；九维9/9；欧指21/21）"
      coverage_manifest:
        - {dimension: "身份", state: "present", expected_rows: 1, observed_rows: 1, event_id: "ev_q_identity_c19011c609ca4222b9fb3f3cd6768d68", count_event_id: "ev_count_all_tables_c19011c609ca4222b9fb3f3cd6768d68", result: "ok; truncated=false"}
        - {dimension: "阵容", state: "valid_empty", expected_rows: "官方发布子类型", observed_rows: 0, event_id: "ev_q_personnel_c19011c609ca4222b9fb3f3cd6768d68", count_event_id: "ev_q_personnel_counts_c19011c609ca4222b9fb3f3cd6768d68", result: "ok; truncated=false", empty_reason: "阵容未发布"}
        - {dimension: "伤停", state: "present", expected_rows: "源数据决定", observed_rows: 7, event_id: "ev_q_personnel_c19011c609ca4222b9fb3f3cd6768d68", count_event_id: "ev_q_personnel_counts_c19011c609ca4222b9fb3f3cd6768d68", result: "ok; truncated=false"}
        - {dimension: "欧指静态", state: "present", expected_rows: 21, observed_rows: 21, event_id: "ev_q_euro_static_c19011c609ca4222b9fb3f3cd6768d68", count_event_id: "ev_count_all_tables_c19011c609ca4222b9fb3f3cd6768d68", result: "ok; truncated=false"}
        - {dimension: "亚盘静态", state: "present", expected_rows: 7, observed_rows: 7, event_id: "ev_q_ah_static_c19011c609ca4222b9fb3f3cd6768d68", count_event_id: "ev_count_all_tables_c19011c609ca4222b9fb3f3cd6768d68", result: "ok; truncated=false"}
        - {dimension: "大小球静态", state: "present", expected_rows: 7, observed_rows: 7, event_id: "ev_q_ou_static_c19011c609ca4222b9fb3f3cd6768d68", count_event_id: "ev_count_all_tables_c19011c609ca4222b9fb3f3cd6768d68", result: "ok; truncated=false"}
        - {dimension: "欧指变盘", state: "present", expected_rows: 149, observed_rows: 149, event_id: "ev_q_euro_keyframes_c19011c609ca4222b9fb3f3cd6768d68", count_event_id: "ev_count_euro_moves_c19011c609ca4222b9fb3f3cd6768d68", result: "44+77+28=149；truncated=false"}
        - {dimension: "亚盘变盘", state: "present", expected_rows: 67, observed_rows: 67, event_id: "ev_q_ah_keyframes_c19011c609ca4222b9fb3f3cd6768d68", count_event_id: "ev_count_ah_moves_c19011c609ca4222b9fb3f3cd6768d68", result: "关键帧36行、四时点7/7；truncated=false"}
        - {dimension: "大小球变盘", state: "present", expected_rows: 54, observed_rows: 54, event_id: "ev_q_ou_keyframes_c19011c609ca4222b9fb3f3cd6768d68", count_event_id: "ev_count_ou_moves_c19011c609ca4222b9fb3f3cd6768d68", result: "关键帧38行、四时点7/7；truncated=false"}
      task_completion: {status: "completed", final_answer: "official finish_ontology_task completed; verdict equals decision"}
      worker_receipt: {matchId: "3000179", batch_id: "2026-11-14-acceptance", attempt: 0, state: "completed", phase: "交接", error_class: "none", retry_count: 0, disposition: "已封存", audit: "登记参数错误未进入有效覆盖；整场重试0"}
      research: {paper_application: "paper-application-v2", analysis_version: "3000179+2026-11-14T10:37:00+08:00", odds_companies_time: "物理变盘最新2026-11-14 04:03", injury_source: "球队基本情况/伤停；阵容合法未发布"}
    decision:
      context: {injury_verification: "阵容0行合法未发布；主队伤停6人、客队1人，仅作已披露题材", motivation: "平博客胜48.16%居首，但半球高客水、Bet365回撤平半与小球低水构成观望", not_collected: "战绩、排名、交锋、技统、赛程密度按七表设计不采集"}
      primary: "负（横滨FC胜）"
      secondary: "平"
      three_dimensions: {winner: "客胜优先，平局防守", margin: "客让平半优先，不追分歧半球", total_goals: "小2.75优先"}
      probabilities: {home: 0.267248, draw: 0.251164, away: 0.481588, source: "平博177最新OO-EPC"}
      confidence: "低（⚠️观望）"
    ten_steps:
      - {step: 1, name: "亚盘", answer: "[W1/W7] 客让平半为主线；两家升半球高客水，Bet365回平半，拒追半球。", evidence: "亚盘静态、全时序、四时点事件"}
      - {step: 2, name: "欧指", answer: "[W2] 平博客胜2.04->2.02，客胜OO-EPC48.16%居首；主平概率走弱。", evidence: "欧指静态与OO-EPC批量结果"}
      - {step: 3, name: "大小球", answer: "[W3] 主线2.5/3，平博小球0.79->0.86，部分机构退至2.5，整体偏小。", evidence: "大小球静态与四时点事件"}
      - {step: 4, name: "泊松", answer: "不做泊松。", evidence: "项目规约：泊松暂停"}
      - {step: 5, name: "基本面", answer: "仅确认日职乙身份与主客队，不补七表外战绩、排名和技统。", evidence: "身份探针"}
      - {step: 6, name: "伤停", answer: "阵容0行合法未发布；伤停主队6人、客队1人，不能单独作为盘口反证。", evidence: "人员与计数事件"}
      - {step: 7, name: "合理性", answer: "欧指支持客胜；亚盘半球高水与平半分歧降低强度；小球保护平局。", evidence: "OO-EPC、亚盘四时点、大小球四时点"}
      - {step: 8, name: "变动", answer: "[W8] 三张变盘表均完成全量覆盖，但最新物理报价早于真正临盘6小时，不能冒充临盘。", evidence: "计数、切片和四时点事件"}
      - {step: 9, name: "关键点", answer: "[W9] 客胜第一概率项，平局受小球保护；体彩剪刀差隔离；首选负、次选平、AH客让平半、小2.75。", evidence: "OO-EPC与三盘联审"}
      - {step: 10, name: "风险", answer: "[W10] 半球回平半升客水、大小球升档低大水、阵容实际改善均可推翻当前低信心结论。", evidence: "F1/F2证伪器"}
    mechanism:
      graph_genes: ["战法03欧亚折合错位", "战法05平半保护", "战法06大小球卡口", "伤停不背锅律", "体彩散户雷达隔离"]
      contract_card:
        selection_and_exclusion: "首选负、次选平；AH客让平半；OU小2.75；拒绝追分歧半球。"
        key_decision: "客胜方向成立但强度中等，交易表达降级为客让平半与小2.75，信心低。"
        bookmaker_hypothesis: "假设升半球高客水制造强度视觉并保留赔付空间；Bet365回平半显示机构未完全同向；体彩固定低赔只作散户题材。"
        competing_explanation: "主队伤停可能真实削弱进攻，但阵容未发布、半球高水和Bet365回撤不足以确认客队强穿。"
        net_payout_logic: "低总进球压缩净胜球空间；客胜仍是最高单项概率，平局作为小球结构下的对冲。"
        evo_block: "无违背·全量通过；赔率去水、CID、时序、三盘、伤停边界均通过"
        derivation_chain: "客胜去水居首 -> 半球高水与平半分歧 -> 小球低水与阵容未发布 -> 顺客胜但降级为平半优先并防平。"
        key_points: ["客胜OO-EPC48.16%", "半球高客水与平半分歧", "小球主线2.5/3"]
        doubts: ["阵容未发布", "缺少临盘6小时新增报价", "机构更新时间不同步"]
        contradictions: ["欧指客胜增强与半球高客水并存", "两家升半球与Bet365回平半并存", "小球保护平局但平赔未压缩"]
        risks: ["半球回平半升客水", "大小球升档低大水", "主队实际首发优于伤停记录"]
      falsifiers:
        - {id: "F1", statement: "客让方向被削弱", metric: "平博47、皇冠3、平博177", trigger: "两家回平半且客水>=1.00，客胜概率<=45%", deadline: "开球前30分钟", source: "亚盘变盘、欧指变盘"}
        - {id: "F2", statement: "低比分约束失效", metric: "亚盘与大小球", trigger: "大小球升至2.75/3.0且大球<=0.88，同时客让半球客水<=0.90", deadline: "开球前30分钟", source: "大小球变盘、亚盘变盘"}
      premortem: {failed_because: "把升半球高水和体彩低赔误读为一致真防，忽略Bet365回撤平半与小球限制，未充分防平。"}
```

### 已封存：周六005｜2996544

```yaml
announce:
  comprehensive_assessment:
    match_header: "周六005 | 2996544 | 荷乙 | 布雷达 vs 埃门 | 2026-11-14 23:30 | 分析2026-11-14 10:21"
    picks: {1x2_primary: "胜", 1x2_secondary: "平", ah: "[主让1] 让胜；次防让平", ou: "小3.25"}
    poisson_status: "暂停（未算）"
    oo_epc_probabilities: "平博177：胜63.9482% / 平19.5224% / 负16.5294%"
    coverage: "FULL (21/21)；七表九维完整；阵容0行合法valid_empty"
    key_points: ["7家亚盘均主让1且未退档", "平博主胜去水60.84%升至63.95%", "客队伤停8条、阵容未发布、大小球3.25小球偏低水"]
    doubts: ["T-6h资金交割尚未开始", "主让1存在净胜1球让平风险", "阵容0行需临盘复核"]
    contradictions: ["无硬性三盘矛盾；小球倾向限制净胜球扩张", "体彩与平博剪刀差只作偏见雷达"]
    confidence: "中"
    risks: ["17:30后至少3家退至主让0.75或更浅", "平博主胜反弹至1.60以上且亚盘抬水", "主队门将或锋线核心缺阵"]
  memory_summary:
    card_version: 3
    identity: {matchId: "2996544", lotteryNumber: "周六005", league: "荷乙", homeTeam: "布雷达", awayTeam: "埃门", kickoffTime: "2026-11-14 23:30", salesDate: "2026-11-14", analysisTime: "2026-11-14 10:21:01+08:00"}
    regime: {league_tier: "次级联赛", ah_tier_and_refund: "深盘(<=-1.0); 主让1整球; full_refund", ou_tier: "开放大球(>=2.75); 实盘3.25"}
    market_vector:
      ah_line_water: "7家均主让1；平博0.99->0.86；终盘未退档"
      euro_1x2: "平博177初盘1.59/4.29/4.59，最新1.53/4.62/5.35；主胜去水+3.11pp"
      ou_line_water: "7家固定3/3.5；小球多处低水"
      tier_divergence: "平博主胜增强；商业盘未形成退守共振；体彩仅作偏见雷达"
      tension_scalars: {delta_p_pin: "主胜+3.11pp；平-0.83pp；客-2.27pp", delta_w_late: "平博+0.03", delta_over_late: "平博+0.03", ah_euro_gap: "欧指主胜与主让1方向吻合", revert_ratio: "未计算；T-6h尚未开始"}
    wiki_scan: {table: "index.md#三", rows: 9, matched: 2}
    wiki_hits:
      - {page: "concepts/03-asian-handicap-and-euro-mapping", status: "stable", not_check: "passed", trigger: "平博主胜60.84%->63.95%，亚盘7家主让1未退", effect: "欧亚方向吻合；小球倾向仅降低净胜球信心"}
      - {page: "playbooks/09-crushing-vig-suppression", status: "stable", not_check: "passed", trigger: "体彩主胜67.14% vs 平博63.95%", effect: "体彩隔离，不独立否决外围方向"}
    data_ref:
      ontology_version: "ontology_v7"
      evo_task_id: "task_28f0d7a7de5f44e0823760f8c024d434"
      seven_tables_zero_truncation: true
      db_path: "data/2026-11-14/2996544.db"
      db_sha256: "C9341F03CAD0980014B17786F27E5086E0C66AD517657FFE15FBE6DFF7AEC4A6"
      odds_cutoff: "2026-11-14 03:24"
      devig: "OO-EPC；唯一一次devig_oo_epc_batch；21家"
      euro_coverage: "FULL (21/21)"
      roster_target: 21
      resolved_count: 21
      constraints_total: 13
      constraints_failed: []
      constraints_source: "resolve"
      resolve_truncated: false
      truncated_events: []
      events_count: 10
      semantic_calls_count: 3
      coverage: "FULL (21/21)；七表九维present或valid_empty"
      coverage_manifest:
        - {dimension: "身份、基本面、阵容、伤停", state: "present；阵容valid_empty", expected_rows: 9, observed_rows: 9, event_id: "ev_2996544_sql01_fundamentals_001", count_event_id: null, result: "ok；truncated=false", empty_reason: "阵容0行，官方未发布"}
        - {dimension: "欧指初终盘", state: "present", expected_rows: 21, observed_rows: 21, event_id: "ev_2996544_sql02_euro_summary_001", count_event_id: null, result: "ok；truncated=false"}
        - {dimension: "亚盘初终盘", state: "present", expected_rows: 7, observed_rows: 7, event_id: "ev_2996544_sql03_ah_summary_001", count_event_id: null, result: "ok；truncated=false"}
        - {dimension: "大小球初终盘", state: "present", expected_rows: 7, observed_rows: 7, event_id: "ev_2996544_sql04_ou_summary_001", count_event_id: null, result: "ok；truncated=false"}
        - {dimension: "变盘计数", state: "present", expected_rows: 147, observed_rows: 147, event_id: "ev_2996544_movement_counts_001", count_event_id: "ev_2996544_movement_counts_001", result: "ok；truncated=false"}
        - {dimension: "欧指全时序", state: "present", expected_rows: 78, observed_rows: 21, event_id: "ev_2996544_sql05_euro_moves_002", count_event_id: "ev_2996544_movement_counts_001", result: "确定性聚合；ok；truncated=false"}
        - {dimension: "亚盘全时序与末段导数", state: "present", expected_rows: 34, observed_rows: 27, event_id: "ev_2996544_sql06_ah_moves_001", count_event_id: "ev_2996544_movement_counts_001", result: "关键帧完整；ok；truncated=false"}
        - {dimension: "大小球全时序与末段导数", state: "present", expected_rows: 35, observed_rows: 24, event_id: "ev_2996544_sql07_ou_moves_001", count_event_id: "ev_2996544_movement_counts_001", result: "关键帧完整；ok；truncated=false"}
        - {dimension: "亚盘四时点", state: "present", expected_rows: 7, observed_rows: 7, event_id: "ev_2996544_sql08_ah_late_001", count_event_id: "ev_2996544_movement_counts_001", result: "ok；truncated=false"}
        - {dimension: "大小球四时点", state: "present", expected_rows: 7, observed_rows: 7, event_id: "ev_2996544_sql09_ou_late_001", count_event_id: "ev_2996544_movement_counts_001", result: "ok；truncated=false"}
      task_completion: {status: "completed", final_answer: "official finish_ontology_task completed; verdict equals decision"}
      worker_receipt: {matchId: "2996544", batch_id: "2026-11-14-acceptance", attempt: 0, state: "completed", phase: "交接", error_class: "none", retry_count: 0, disposition: "已封存", audit: "1次SQL构造错误已修正；未执行整场重试"}
      research: {paper_application: "paper-application-v2", analysis_version: "2996544+2026-11-14T10:21:01+08:00", odds_companies_time: "截至2026-11-14 03:24；T-6h尚未开始", injury_source: "球队基本情况·伤停"}
      graphify_note: "图谱用于机制参考，不作为赔率事实"
    decision:
      context: {injury_verification: "客队伤停8条、主队2条；阵容0行，最终首发未取得", motivation: "按设计不采集积分、近况、战意和真实注额", not_collected: "最终首发、替补、真实注额、赛果与赛后信息"}
      primary: "胜"
      secondary: "平"
      three_dimensions: {winner: "主胜首选，平局次选；客胜缺少尖锐盘与亚盘退守支持", margin: "主让1整球首选让胜，次防让平；净胜1球是主要风险", total_goals: "小3.25；大球盘口偏高且小球水位较低"}
      probabilities: {home: 0.639482, draw: 0.195224, away: 0.165294, source: "平博177最新OO-EPC"}
      confidence: "中"
    ten_steps:
      - {step: 1, name: "亚盘", answer: "[W1/W2/W7] 7家均主让1整球，最新仍7/7主让1，未退档；折合让球与实盘吻合。", evidence: "ev_2996544_sql03_ah_summary_001、ev_2996544_sql06_ah_moves_001、ev_2996544_sql08_ah_late_001"}
      - {step: 2, name: "欧指", answer: "[W2] 平博主胜1.59->1.53，主胜去水60.84%->63.95%；商业盘轻微分歧，未形成退守。", evidence: "ev_2996544_sql02_euro_summary_001、ev_2996544_sql05_euro_moves_002、ev_2996544_math_oo_epc_batch_001"}
      - {step: 3, name: "大小球", answer: "[W2] 7家固定3/3.5，大球多高水，小球多低水；delta_over_late平博+0.03。", evidence: "ev_2996544_sql04_ou_summary_001、ev_2996544_sql07_ou_moves_001、ev_2996544_sql09_ou_late_001"}
      - {step: 4, name: "泊松", answer: "不做泊松。", evidence: "项目决策：泊松暂停"}
      - {step: 5, name: "基本面", answer: "七表只提供身份、伤停和阵容子类型；积分、近况、战意和注额按设计不采集。", evidence: "ev_2996544_sql01_fundamentals_001"}
      - {step: 6, name: "伤停", answer: "[W4] [阵容未发布: 0行, 待开球前30-45m临盘复核]；主队伤停2条、客队8条；定价已消化，待阵容复核。", evidence: "ev_2996544_sql01_fundamentals_001、ev_2996544_graph_injury_conflict_001"}
      - {step: 7, name: "合理性", answer: "[W3/W6] 欧指—亚盘一致；亚盘—大小球基本一致；欧指—大小球无硬冲突。", evidence: "三盘查询、ev_2996544_graph_market_mechanism_001"}
      - {step: 8, name: "变动", answer: "[W2] T-6h尚未开始；当前只能确认主让1稳定、平博主胜净降、大小球3.25，不能冒充临盘资金交割。", evidence: "四时点与变盘计数事件"}
      - {step: 9, name: "关键点", answer: "主胜概率主权、主让1稳定和客队较多伤停支持主胜；3.25小球倾向提高净胜1球风险。首选胜、次选平；让胜次防让平；小3.25。", evidence: "OO-EPC、亚盘全链、大小球全链、Graphify"}
      - {step: 10, name: "风险", answer: "T-6h后退档、平博主胜反弹、主队核心缺阵或大小球降至3.0并转大球低水都应降级，不用早盘证据硬撑。", evidence: "F1至F3证伪器"}
    mechanism:
      graph_genes: ["Concept 03：欧亚双盘理论折算与深盘防守", "Concept 01：OO-EPC概率主权", "战法09：体彩与平博剪刀差隔离", "OU/AH三盘联动"]
      contract_card:
        selection_and_exclusion: "首选胜、次选平；让胜首选、让平次防；小3.25。客胜缺少尖锐盘与亚盘退守支持。"
        key_decision: "主胜首选；平局次选；让胜首选、让平次防；小3.25。"
        bookmaker_hypothesis: "无注额账本，仅作假设：平博177与亚洲主盘维持主队防守底线；体彩1129高抽水顺应散户热度，不视为国际共振真防。"
        competing_explanation: "主队低赔可能吸收热门筹码，主让1也可能只防一球小胜；3.25小球倾向支持该竞争解释。"
        net_payout_logic: "主胜热门与主让1控制大胜赔付；主队一球小胜时让平成为平衡落点；小球低水压低大比分扩张。"
        evo_block: "无违背·全量通过；七表接受片均truncated=false；体彩、CID、时序和伤停边界均通过"
        derivation_chain: "平博主胜上升 + 7家主让1不退 + 3.25小球低水 + 客队多位置伤停 + 体彩隔离 -> 主胜；整球与小球上限 -> 让平次防。"
        key_points: ["主让1稳定", "平博主胜去水60.84%->63.95%", "客胜去水18.80%->16.53%", "大小球固定3.25且小球偏低水", "客队伤停多但阵容未发布"]
        doubts: ["T-6h尚未开始", "阵容0行", "一球小胜让平风险", "体彩与平博差异不能单独解释"]
        contradictions: ["无硬性欧亚方向矛盾", "小球倾向提高一球小胜风险"]
        risks: ["主流退到0.75或更浅", "平博主胜反弹至1.60以上", "主队门将或锋线核心缺阵"]
      falsifiers:
        - {id: "F1", statement: "主让1防守底线失效", metric: "亚盘主盘与平博47上盘水", trigger: "17:30后至少3/7家退至0.75或更浅，或平博主水持续>=1.00", deadline: "开球前30分钟", source: "亚盘、亚盘变盘"}
        - {id: "F2", statement: "平博主胜概率主权反转", metric: "平博177主胜赔率与OO-EPC", trigger: "主胜赔率>=1.60，或主胜OO-EPC<61%并伴随亚盘抬水", deadline: "开球前30分钟", source: "欧指、欧指变盘、OO-EPC"}
        - {id: "F3", statement: "小3.25逻辑失效", metric: "大小球盘口与大球水位", trigger: "盘口<=3.0且至少3/7家大球<=0.85", deadline: "开球前30分钟", source: "大小球、大小球变盘"}
      premortem: {failed_because: "T-6h后主让1退档或主队核心缺阵推翻早盘优势；另一种是主队只赢一球，主胜命中但让胜失败。"}
```
