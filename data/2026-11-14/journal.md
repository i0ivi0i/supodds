# 2026-11-14 记忆日志

## 赛程抓取（14:25）

- **销售日**：2026-11-14（周六），当日开售 **16 场**（周六001 ～ 周六016（共 16 场））。
- **抓取方式**：`ingest_spider.py --mode schedule`，目标 `https://jc.titan007.com/xml/bf_jc.txt?1794637502662`，`impersonate: "safari184_ios"`，状态 `200`。
- **落盘**：`data/2026-11-14/meta.md` 已同步更新。

## 阶段一进货与 M1 验身（04:21）

- 本批 6 场均重新抓取 20/20 端点，状态全 `ok`；每场 ETLX `GATE_FINAL` 通过，7 表、0 视图、SQLite 完整性 `ok`，最终库均已落盘。进货耗时每场 41.7–47.2 秒；首次抓取调试日志泄洪，静默重跑后正常。
- 周六001 `3000179`：`task_c19011c609ca4222b9fb3f3cd6768d68`，`ontology_v7`，SHA256 `7D72D0DB04DE14081496EB835F263638E668FB2CFDA83D986ECF79555E24C64F`；M1 赛程身份一致、未截断。
- 周六002 `3000178`：`task_13d0671b8eb7403cad3c9ed582ffc570`，`ontology_v7`，SHA256 `F6F099AD58C02DE4AE3779D73CFAD8E4ACB494FAF420C27423F1B96739FC570A`；M1 赛程身份一致、未截断。
- 周六005 `2996544`：`task_28f0d7a7de5f44e0823760f8c024d434`，`ontology_v7`，SHA256 `C9341F03CAD0980014B17786F27E5086E0C66AD517657FFE15FBE6DFF7AEC4A6`；M1 赛程身份一致、未截断。
- 周六008 `2996548`：`task_182142c290b54fbeb3afb348de9ec0b8`，`ontology_v7`，SHA256 `7C62970C82694AEE92C71B351F4E95AA03E368A514E5C71712144126F5A31DC7`；M1 赛程身份一致、未截断。
- 周六009 `2996550`：`task_e2706c63079042408024c1f8edb1e446`，`ontology_v7`，SHA256 `BAA410BED93C312C269907F1994AF98DB399BC9DE6CC46DF4AA60CD3765E4CB4`；M1 赛程身份一致、未截断。
- 周六010 `2996545`：`task_5e5d2ceb065847468dbe79b107d899a5`，`ontology_v7`，SHA256 `F15C69A477C16A1F8BB21B78FDCB3C163A4BCD40F5E460C93A3BE6693116164E`；M1 赛程身份一致、未截断。

## 重新推演与流程观察（12:36请求，001/002/005）

- 请求范围：主人选择周六001、002、005共3场。重新抓取，不沿用04:21批次数据或旧判；历史封存卡保留。
- 赛程刷新：12:37:58，16场；本轮只处理指定3场。当前宿主无其他活跃子代理；已列举后台进程，未发现旧进货进程。本轮不改动旧008/009/010的库与Task。
- 进货均使用现有生产脚本加`--force`，同域名单并发；每场20/20端点、20个`ok`、`failed=[]`；ETLX `FinalSevenTables=0`、`FinalSingleFileJournal=0`，7表/0视图、`journal_mode=delete`、`integrity_check=ok`。先复制后清理build，各场build/最终库哈希一致。
- 001：抓取12:40:47–12:41:33，12:41:38晋升；七表行数按比赛信息/欧指/欧指变盘/亚盘/亚盘变盘/大小球/大小球变盘为48/21/307/7/152/7/130；SHA256 `584120a34e73fbe18ef7ada357b966bedcc2f0c11419314709f838d0f8ca8de9`；新Task `task_4c763afbff4a4cbb832bb92b77467f4c`。
- 002：抓取12:42:23–12:43:05，12:43:10晋升；七表行数44/21/405/7/167/7/93；SHA256 `aa8fcffba9efc47061a60ad5eb0d491338e88188597c29e02f852c26ae4d91b8`；新Task `task_bf78f7be770e4c08b6d0e4a2ad6171be`。
- 005：抓取12:43:58–12:44:43，12:44:48晋升；七表行数9/21/97/7/46/7/51；SHA256 `883bc194f7a16ea92d63a2fabe4635a8b572036f26bc4d699b0506e26b0b0de1`；新Task `task_63adf6d9ad1747ca91c1d47bd6834a0c`。
- M1：官方`validate_semantics`实返`passed=true,version=ontology_v7,errors=[]`；三场均串行`configure→prepare→start→ev_m1_probe`，身份各1行、`status=ok`、`truncated=false`；12:47:35复核3场哈希一致，库冻结直至封存。
- 阶段2已派3个互斥单场Worker：001=`sa-0-d220217c`、002=`sa-0-88695c7a`、005=`sa-0-529a1a22`。Worker不写卷宗、不改库、不结束Task，定稿由主会话验签后逐场热封存。001/002途中开球继续使用冻结赛前证据，若开球后发布则明确标注，不计作原赛前发布。
- 过程观测（仅已实测）：官方`ontology_workflow_status`单次返回354,951字符，沿用本次溢出回执不重取；抓取DEBUG日志001为15,651行/1,157,224字节，002为15,677行/1,148,097字节，005为12,767行/947,805字节，已重定向仓库外日志避免上下文泄洪；首场ETLX还打印整段质检SQL，后两场重定向日志后按需核对两条`violations:0`。
- 主会话自身返工：尝试用`jq`压缩官方状态回执时发现未安装，退出127；改用PowerShell读取同一官方回执后取得3个旧Task身份，未重复请求远端。提前检索尚未生成的002 ETLX日志一次返回文件不存在，随后等待进程完成再读，未重跑抓取。
- 13:18–13:19实查Worker日志：宿主三者均仍显示`running`，已运行约28–30分钟；并非无工具返回。001于13:18:27开始流式输出`ready_to_seal`交接卡，002于13:16:02声明定稿完成，005于13:10:46声明三端裁决形成。以上均为过程状态，不是已封存凭证。
- 工具日志快照（13:19）：001为59次调用/59次返回，其中SQL19、事件登记2、时钟7；002为60/60，其中SQL22、登记4、时钟8；005为56/56，其中SQL17、登记4、时钟2。各调用返回记录耗时累计分别46.6/47.2/44.2秒，存在并行且不含模型生成/传输等待，不能据此把余时全部归为无用功。
- 已复现的共性返工：三场均尝试未安装的`jq`各一次；三场均尝试七表之外的schema/pragma自检，被只读授权器以`not authorized`拒绝各一次，随后缩回七表范围成功。002另有一次静态表读取`变盘时间`失败后修正。未发现同一报错无限原样重试的证据。
- 收尾低效实证：三场在12:58–13:02已报告主干数据齐备，之后仍多次补登记、重算覆盖数量、读时钟或查相近图谱。001的13:10:12、002的13:09:13/13:13:37、005的13:16:15包含`VALUES`输入约束ID/事件ID再计数的自检；这种做法只能数输入项，不能独立证明官方轨迹或约束验收，本轮不接纳其作为验签依据。005修正四时点峰谷顺序及002核查单报价零导数属于有效纠错，不能算无用功。
- 主会话已向002/005发送收尾纠偏：停止新增重复自检，以现有真实覆盖直接交接，缺口如实阻断；未停止健康分析、未压低推理档位、未重抓或重派。本次质询发现主会话在等待阶段没有主动带回阶段进度，后续报告需区分工具推进与最终交接状态。
- 13:19状态：`draining`，当时尚未封存本轮新卡；无证据判定三场死循环，已确认存在多余收尾动作与监督反馈不足。
- 14:18调查收口：本轮状态为`incomplete`，推演保持暂停；001于13:22:28、005于13:23:53返回`ready_to_seal`，均未完成本轮官方终态及热封存；002在网络断流和碎片续接之后，于13:26:42被主会话为排查WSL弹窗主动停止，13:26:43返回`interrupted`，无完整最终交接卡。宿主当前无活跃子代理，不重派、不把旧卡或碎片补成新卡。本轮新卡0/3，不生成七列表或二串一。
- 本轮完整live日志核对：001/002/005工具调用与返回分别59/59、60/60、56/56，共175/175；工具日志所记耗时合计46.6/47.2/44.2秒；无无限原样重试证据。002实际模型断流见13:02:29、13:18:27、13:26:30日志，最终中断直接原因是显式停止，不能统称“卡死”。三场物理库SHA256仍与12:47冻结指纹一致。详细证据与待批准微调见[本轮三场独立审计](../../docs/2026-11-14-分析推演验收过程可靠性审计报告.md#11-1236-请求的三场重新推演实测独立批次1418核查)。
- 主人补充审计范围：近期网络有波动，网络相关问题暂忽略；报告只将重复劳动、无效核验、上下文负担、规则冲突和封存交接列为优化对象，不把模型等待总时长算作浪费。

## 重新推演与流程观察（14:25新批，005/008/009）

- 本轮用于实测完整采集、推演、封存与交付。14:25刷新赛程后，001/002已经开赛，改选尚未开赛的周六005、008、009；不与12:36批次混算。近期网络波动按主人要求排除在流程优化范围外，正常长时间思考不视为卡死。
- 三场已重新强制抓取，每场20/20、失败0；通过生产ETLX七表门禁后逐场晋升。14:40:36复核数据库指纹与派单一致；进入阶段2后冻结三场库，不在Worker运行期间覆盖。
- M1官方校验`passed=true, version=ontology_v7, errors=[]`。三场按顺序完成`configure→prepare→start→ev_m1_probe`，身份各1行、`status=ok`、`truncated=false`；各Task固定独立数据源。
- 周六005：布雷达 vs 埃门，2026-11-14 23:30；`task_b536453b3061433daf3a3948aabbb60a`；SHA256 `b5a175ba3eca089fb786407a9310c3a10cb5800fa500ffc0037ebcf658e7c125`；Worker `sa-0-3dac9779`；批次`2026-11-14_1430_reanalysis_2996544`，首次尝试`attempt=0`。
- 周六008：罗达JC vs 福伦丹，2026-11-15 03:00，归属11月14日销售日；`task_5599bde3d9c4450d9cb9d3817668cce0`；SHA256 `896d94987b685b3cc3cedea990c98e7d69d5e835c2926ea7257715c07a243d7e`；Worker `sa-1-176965a2`；批次`2026-11-14_1430_reanalysis_2996548`，首次尝试`attempt=0`。
- 周六009：瓦尔韦克 vs 邓伯什，2026-11-15 03:00，归属11月14日销售日；`task_d1c94d84e3314df49ae07a417a9ce25f`；SHA256 `e92250fbf8537ad3fc3bf238bbc67e5513203516df00396c9f4d6dbb464b4239`；Worker `sa-2-58a112dd`；批次`2026-11-14_1430_reanalysis_2996550`，首次尝试`attempt=0`。
- 过程实测：抓取将大段响应打印到终端；装配首次Shell命令语法错误，第二次遗漏`data/.build`前置目录，补齐后生产链路成功。两处是主会话命令构造返工，不归因于数据库或网络；无失败无限重复证据。
- 输入纠偏：已向三个Worker补齐工单缺省字段并告知`jq`未安装、Evo仅授权七表查询；不再重复尝试已知失败的环境探测，不接纳手填编号计数作为验签。未改业务规约、核心代码或推理档位。
- 本批派单后状态快照为`draining`：当时等待三个独立Worker的真实定稿回执；`ready_to_seal`不算完成。每场由主会话先写待终结状态、再提交官方终态、单独封存；新批未满3张有效卡前不进入推荐。
- 本批调查收口：卷宗已有005/008/009三张有效封存卡及各自官方`completed`回执。主人明确本次以流程调查为主后，停止链接核查和推荐总装，已关闭`supodds-delivery-1114`，不声称七列表已交付。迟到的`deleg_503324e1`与16:32已完成交接的`deleg_e9f7cb71`使用同批同场同Task、同哈希和`attempt=0`，属于重复续派；第二份完整live日志仅有读时钟，却把旧Evo事件写成17:04新核验，不采纳为新核验，不覆盖16:19版009卡。证据和处置详见[本轮审计第12节](../../docs/2026-11-14-分析推演验收过程可靠性审计报告.md#12-1425新批次及迟到回传调查005008009)。

## 深度分析

### 已封存：周六005｜2996544｜2026-11-14 14:55

本场完整卡已单独封存。官方完成回执`task_b536453b3061433daf3a3948aabbb60a`返回`task_status=completed`，固定数据源、ontology_v7及终审裁决与原交接一致；源库SHA256复核未变。赔率证据截止14:31:40，分析时间14:55不等于发布时间；本批全部验收后才统一交付。父会话原生计数`parent_005_count_attest`只补验签，不改Worker裁决。

```yaml
announce:
  comprehensive_assessment:
    match_header: "周六005 | 2996544 | 荷乙 | 布雷达 vs 埃门 | 开球2026-11-14 23:30 | 分析2026-11-14 14:55"
    analysis_type: "全新赛前冻结证据重推；无前序卡，不混入冻结后新证据"
    analysisUrl: "https://m.titan007.com/analy/Analysis/2996544.htm"
    picks:
      1x2_primary: 胜
      1x2_secondary: 平
      ah: "布雷达-1.0，防净胜1球走水；-1.25观望，不追深盘"
      ou: "首选小3.25（低信心）；次选观望，不另造未采集盘口"
    poisson_status: "暂停（未算）"
    oo_epc_probabilities:
      home: 0.65445
      draw: 0.189946
      away: 0.155604
      source: "平博177最新盘1.50/4.79/5.72，唯一一次devig_oo_epc_batch，全21家初即同批计算"
      opening: {home: 0.608389, draw: 0.203569, away: 0.188042}
      delta_prob_pct: {home: 4.61, draw: -1.36, away: -3.24}
    final_probabilities:
      home: 0.65445
      draw: 0.189946
      away: 0.155604
      source: "三盘审查后保留平博OO-EPC锚点，不作缺乏校准依据的数值加减；风险通过次选、盘口选择及信心度表达"
    coverage: "FULL 21/21；欧指缺项[]；亚盘7/7；大小球7/7；七表九维接受结果均原生ok、truncated=false"
    formation: "初盘主让1球深盘；最新4家守1球、3家升1.25；大小球7家均守3.25"
    cognition:
      operator: "共振设防假设为主，但只确认主胜方向；深盘穿盘共振尚未成立"
      draw_defense: "高平赔及升档满水触发冷平雷达，保留平局次选；未满足将冷平升级首选的证据链"
      late_window: "17:30才进入T-6h；冻结证据最晚14:29，不能称终盘或临盘资金交割结论"
    key_points:
      - "平博主胜去水由60.84%升至65.44%，皇冠、澳彩、威廉及马会同向支持，主胜并非只有体彩低赔背书。"
      - "皇冠1球主水0.86降至0.75；澳彩0.84降至0.81，易胜博0.85降至0.83，原1球防线没有撤销。"
      - "365、188、平博分别在14:17、14:20、14:21升1.25，新档上盘水1.00/1.02/1.06；只有单条新档报价，不能将跨档加水冒充同盘反抽。"
    doubts:
      - "首发为0行；双方伤停名单可见，但核心度、实际出场权重及轮换未核实。"
      - "必发最新记录停在11-13 21:51，不能用其旧报价证明14:17之后升档阶段的同步反向交易。"
      - "大小球未随让球升档，且多家小球赔付受压，主胜与大胜、大球须分开判断。"
    contradictions:
      - "欧指-亚盘：主胜方向一致；1球/1.25门槛出现跨机构分歧，不能从65.44%主胜率直接推出赢1.25。"
      - "亚盘-大小球：让球部分升档而总进球仍3.25，大球水未形成一致低水，存在大胜兑现幅度张力。"
      - "欧指-大小球：主胜强化与大球走弱并不否定主胜，但反驳主胜必伴随4球以上的叙事。"
    confidence: 中
    confidence_by_market: {胜平负: 中, 让球: 低, 大小球: 低}
    risks:
      - "证据冻结距开球约8.97小时，T-6h及首发确认窗口均尚未覆盖。"
      - "冷平仍有18.99%市场概率，已配置次选；客胜15.56%未归零，但不在当前双选覆盖范围。"
      - "1球盘净胜1球走水，1.25盘净胜1球输半；不得混称主胜即赢盘。"
      - "小3.25为弱倾向，开放进球空间下4球尾部仍须防范；没有计算比分分布或大小球点概率。"
  memory_summary:
    card_version: 3
    identity: {matchId: "2996544", league: 荷乙, homeTeam: 布雷达, awayTeam: 埃门, kickoffTime: "2026-11-14 23:30", analysisTime: "2026-11-14 14:55"}
    regime:
      league_tier: 次级联赛
      ah_tier_and_refund: "深盘：初盘主让1.0/full_refund；最新1.0与1.25并存，1.25为half_refund"
      ou_tier: "开放大球3.25；小球有赔付保护，不等于低总进球锁死"
    market_vector:
      ah_line_water: >
        平博47：11-09 00:12，1球0.99/0.79；00:13主水1.01；00:15降0.83；11-14 11:34仍1球0.85/1.00；14:21升1.25，1.06/0.81。
        皇冠3：11-09 01:55，1球0.86/0.96；11-12 06:39为0.79/1.03；11-14 14:16为0.77/1.12，14:26为0.75/1.14。
        澳彩1：11-09 17:40，1球0.84/0.94；11-10 05:17为0.85/0.93；11-14 14:27为0.81/0.97。
      euro_1x2: >
        平博177：11-09 00:12，1.59/4.29/4.59；00:13为1.60/4.25/4.58，00:15为1.51/4.47/5.15；11-14 14:12为1.53/4.69/5.44，14:21为1.50/4.79/5.72。
        威廉115：11-09 01:14，1.53/4.20/5.00；11-14 14:17为1.50/4.33/5.00。
        皇冠545：11-09 01:55，1.51/4.45/4.70；11-12 06:39为1.47/4.55/5.00；11-14 14:26为1.45/4.60/5.10。
      ou_line_water: >
        平博47：11-09 00:12，3.25大0.91/小0.85；00:13大球0.95，00:17大球0.91；11-14 14:12大0.95/小0.88，14:21大0.93/小0.90。
        皇冠3：11-09 01:55，3.25大0.93/小0.87；11-14 12:05大0.99/小0.87，12:18大0.97/小0.89。七家全周期均未改变3.25门槛。
      tier_divergence: >
        尖锐平博主胜去水+4.61个百分点；商业皇冠+2.75、365-0.80，后者以抽水压缩和小幅分歧处理；哨兵澳彩+1.93、威廉+1.20，立博不动；共识池马会+3.07、必发-0.64，但必发报价陈旧；体彩主胜较平博高5.53个百分点，仅作散户偏见雷达，不进入外围方向计数。
      tension_scalars:
        delta_p_pin: "+4.61个百分点（主胜）"
        revert_ratio: "未使用回吐率；跨盘口不得直接计算同盘回吐"
        delta_w_late: "T-6h未到，严格临盘导数不可观测；365/188/平博最新1.25各仅1行，同盘前序拐点为null"
        delta_over_late: "T-6h未到；全周期低点至最新值不冒充临盘导数，详见十步及四时点事件"
        ah_euro_gap: "欧指65.44%按档位雷达约对应主让1球；实际1球吻合、1.25深一档；走水/半退欠识别，不伪造精确公允水差"
    wiki_scan: {table: "index.md#三", rows: 9, matched: 3, interpretation: "核查升档满水/高平赔，以及体彩与平博差异；命中用于审查，不等于整套战法成立"}
    wiki_hits:
      - {page: "concepts/01-de-vigging-and-oo-epc", status: stable, not_check: passed, trigger: "体彩与平博主胜去水差5.53个百分点；平博全周期主胜概率实际增加4.61个百分点", effect: "隔离体彩；掩护出货的尖锐反向核心条件不成立，不能单凭剪刀差砍掉主胜"}
      - {page: "concepts/03-asian-handicap-and-euro-mapping", status: stable, not_check: passed, trigger: "1球升1.25后贴水1.00/1.02/1.06，且最新新档各仅1行", effect: "严格区分full_refund和half_refund；不使用二元倒数和伪造深盘真实胜率，不跨档计算同盘反抽"}
      - {page: "playbooks/11-deep-water-resistance", status: stable, not_check: passed, trigger: "平博1.25挂1.06且平赔4.79，满足冷平雷达的局部特征", effect: "次选保留平；但初盘已是1球、皇冠原档压至0.75、平博主胜继续下调，且无新档持续悬空证据，故不升级为完整假升盘通杀定性"}
    decision: &decision005_1455
      context: {injury_verification: "阵容0行；主队2人、客队6人伤停，核心度及出场权重未核实", motivation: "战意未能确认", not_collected: "战绩、排名、技统、往绩、赛程密度等按设计不采集"}
      primary: 胜
      secondary: 平
      AH: "布雷达-1.0，防净胜1球走水；-1.25观望，不追深盘"
      OU: "首选小3.25（低信心）；次选观望，不另造未采集盘口"
      three_dimensions: {winner: "胜，次选平", margin: "布雷达-1.0，防净胜1球走水；-1.25观望，不追深盘", total_goals: "首选小3.25（低信心）；次选观望，不另造未采集盘口"}
      probabilities: {home: 0.65445, draw: 0.189946, away: 0.155604, source: "三盘审查后保留平博OO-EPC锚点，不作无校准依据的数值修正"}
      confidence: 中
    data_ref:
      ontology_version: ontology_v7
      evo_task_id: "task_b536453b3061433daf3a3948aabbb60a"
      seven_tables_zero_truncation: true
      constraints_checked: &constraints005_1455 [constraint_seven_tables_only, constraint_no_fabrication, constraint_team_info_shape, constraint_team_info_completeness, con_seven_tables_zero_limit, con_sporttery_pinnacle_crosscheck, constraint_odds_devig_before_compare, constraint_ah_ou_mainline_disambiguation, constraint_handicap_water_grounding, con_ah_open_to_close_full_chain, constraint_handicap_movement_direction, con_three_market_mandatory_join, constraint_timestamp_order, constraint_static_vs_movement_scope, constraint_movement_no_limit_and_source_dedup, constraint_euro_cids, constraint_cross_market_cid_mapping, constraint_anti_injury_falsification, constraint_movement_time_window_split, constraint_commercial_vs_sharp_anchor]
      constraints_total: 20
      constraints_failed: []
      constraints_source: resolve
      resolve_truncated: false
      truncated_events: []
      events_count: 13
      semantic_calls_count: 3
      roster_target: "欧指21CID；亚盘/大小球独立7CID"
      resolved_count: "欧指21；亚盘7；大小球7；两批各5个语义概念均resolved"
      euro_coverage: "FULL 21/21，missing=[]"
      db_path: "data/2026-11-14/2996544.db"
      db_sha256: "b5a175ba3eca089fb786407a9310c3a10cb5800fa500ffc0037ebcf658e7c125"
      odds_cutoff: "2026-11-14 14:31:40"
      cutoff_provenance: "工单给定冻结上限；Evo确认库内欧指最晚14:29、亚盘及大小球最晚14:27，无超上限报价；不将报价时间冒充精确抓取结束时间"
      devig: OO-EPC
      coverage: "FULL 21/21，missing=[]"
      coverage_manifest:
        - dimension: 1
          table: "球队基本情况：比赛信息、伤停、阵容"
          scope: "比赛ID=2996544，全部子类型"
          expected_rows: {比赛信息: 1, 伤停: 8, 阵容: 0, 总数: 9}
          observed_rows: {比赛信息: 1, 伤停: 8, 阵容: 0, 总数: 9}
          state: present
          event_id: w2996544_fundamentals
          count_event_id: w2996544_count_acceptance
          result: "ok，无error，truncated=false"
          empty_reason: "阵容为valid_empty：M1强制抓取及GATE_FINAL=0凭证已提供，冻结库名单0行；仅认定本次数据未提供阵容，不声称已核实外部网站发布状态"
        - {dimension: 2, table: 欧指, scope: "比赛ID=2996544，全部21家初即赔率与返还率", expected_rows: 21, observed_rows: 21, state: present, event_id: w2996544_euro_summary, count_event_id: w2996544_count_acceptance, result: "ok，无error，truncated=false"}
        - {dimension: 3, table: 亚盘, scope: "比赛ID=2996544，CID=1/3/8/12/42/47/48", expected_rows: 7, observed_rows: 7, state: present, event_id: w2996544_ah_ou_summary, count_event_id: parent_005_count_attest, result: "合并返回14行，其中亚盘7行；ok，无error，truncated=false"}
        - {dimension: 4, table: 大小球, scope: "比赛ID=2996544，CID=1/3/8/12/42/47/48", expected_rows: 7, observed_rows: 7, state: present, event_id: w2996544_ah_ou_summary, count_event_id: parent_005_count_attest, result: "合并返回14行，其中大小球7行；ok，无error，truncated=false"}
        - dimension: 5
          table: 欧指变盘
          scope: "来源端点=1x2d.js，时间<=14:31:40且<23:30；机构编号!=2与=2互斥全覆盖"
          expected_rows: {非必发: 92, 必发: 19, 原始合计: 111, 机构聚合: 21}
          observed_rows: {非必发: 92, 必发: 19, 原始合计: 111, 机构聚合: 21}
          state: present
          event_id: [w2996544_euro_full_nonexchange, w2996544_euro_full_exchange, w2996544_euro_extrema]
          count_event_id: w2996544_count_acceptance
          result: "三个结果均ok，无error，truncated=false；三端极值与首次时间保留；T-6h行数全部0"
        - {dimension: 6, table: 亚盘变盘, scope: "全部7家，状态!=滚，时间<=14:31:40且<23:30，按机构/时间/rowid升序", expected_rows: 62, observed_rows: 62, state: present, event_id: w2996544_ah_full, count_event_id: parent_005_count_attest, result: "ok，无error，truncated=false；读取完整原始流水，无LIMIT、无遗漏中间跳档"}
        - {dimension: 7, table: 大小球变盘, scope: "全部7家，状态!=滚，时间<=14:31:40且<23:30，按机构/时间/rowid升序", expected_rows: 55, observed_rows: 55, state: present, event_id: w2996544_ou_full, count_event_id: parent_005_count_attest, result: "ok，无error，truncated=false；读取完整原始流水，无LIMIT"}
        - {dimension: 8, table: 亚盘变盘, scope: "全7家四时点、动态让球方向及最新盘口可比性", expected_rows: 7, observed_rows: 7, state: present, event_id: w2996544_fourpoints, count_event_id: w2996544_count_acceptance, result: "合并14行中AH7行；ok，无error，truncated=false；新升1.25的3家同盘前序不存在，导数保留null", empty_reason: "临盘6h窗口尚未开始，严格临盘导数valid_empty；不是采集遗漏，也不填假0"}
        - {dimension: 9, table: 大小球变盘, scope: "全7家四时点、大球极值及同盘末段变化", expected_rows: 7, observed_rows: 7, state: present, event_id: w2996544_fourpoints, count_event_id: w2996544_count_acceptance, result: "合并14行中OU7行；ok，无error，truncated=false；马会仅1行，无可比较前序", empty_reason: "临盘6h尚未开始；马会单一报价不伪造中盘转折或水位导数"}
      task_completion:
        status: completed
        final_answer:
          identity: {matchId: "2996544", homeTeam: 布雷达, awayTeam: 埃门, kickoffTime: "2026-11-14 23:30"}
          probabilities: {home: 0.65445, draw: 0.189946, away: 0.155604, devig_method: devig_oo_epc_batch, source: "平博177最新盘1.50/4.79/5.72；全21家初即唯一批次", interpretation: "市场去水锚点；三盘审查后保留，未进行独立经验校准"}
          verdict: *decision005_1455
          evidence: [w2996544_count_all, w2996544_fundamentals, w2996544_count_scopes, w2996544_euro_summary, w2996544_ah_ou_summary, w2996544_ah_full, w2996544_ou_full, w2996544_euro_full_nonexchange, w2996544_count_acceptance, w2996544_euro_full_exchange, w2996544_euro_extrema, w2996544_fourpoints, w2996544_time_integrity]
          coverage:
            constraints_checked: *constraints005_1455
            constraints_total: 20
            constraints_failed: []
            constraints_source: resolve
            resolve_truncated: false
            events_count: 13
            truncated_events: []
            semantic_calls_count: 3
            seven_tables_zero_truncation: true
            euro_coverage: "FULL 21/21，missing=[]"
            details_owner: "announce.memory_summary.data_ref.coverage_manifest"
          source: {db_path: "data/2026-11-14/2996544.db", db_sha256: "b5a175ba3eca089fb786407a9310c3a10cb5800fa500ffc0037ebcf658e7c125", ontology_version: ontology_v7, task_id: "task_b536453b3061433daf3a3948aabbb60a", odds_cutoff: "2026-11-14 14:31:40"}
      worker_receipt:
        matchId: "2996544"
        batch_id: "2026-11-14_1430_reanalysis_2996544"
        attempt: 0
        task_id: "task_b536453b3061433daf3a3948aabbb60a"
        db_path: "data/2026-11-14/2996544.db"
        db_sha256: "b5a175ba3eca089fb786407a9310c3a10cb5800fa500ffc0037ebcf658e7c125"
        ontology_version: ontology_v7
        state: completed
        phase: 交接
        last_success: "2026-11-14 15:05:55，传输恢复后复核实时时钟与数据库哈希；14:55完成的裁决未改动"
        last_tool: "terminal / sha256sum，exit_code=0，哈希与M1一致；最后Evo查询w2996544_time_integrity为ok、truncated=false"
        error_class: none
        error_detail: "无业务阻断；交接响应发生一次网络传输中断，续交原任务，不重跑，不计流程缺陷"
        heartbeat: unknown
        coverage_state: present
        retry_count: 0
        disposition: 已封存
      research: {paper_application: paper-application-v2, analysis_version: "2996544+2026-11-14 14:55", odds_companies_time: "21家欧指/7家亚盘/7家大小球；冻结上限14:31:40；最晚实际报价分别14:29/14:27/14:27", injury_source: "本任务球队基本情况8条伤停；阵容0条；未联网补人事信息"}
      parent_attestation: "官方完成回执已核对task_status=completed、固定数据源、版本、裁决与哈希；parent_005_count_attest为完整未裁剪计数，与Worker实时覆盖一致。semantic_calls有两批resolve，卡中semantic_calls_count=3沿用Worker的browse加两批resolve口径；不把完成回执的裁剪预览冒充完整实时取数。final_answer保持Worker原文，task_completion保留本次精确提交参数供幂等恢复。"
    ten_steps:
      - step: 1
        name: 亚盘
        answer: >
          [W1][W2][W7] 初盘为主让1球深盘，不是均势浅盘。折合约1球对实盘1球：吻合；最新1.25深一档，须区分退本结构。
          澳彩=正常偏设防；皇冠=阻上；365=阻上但新档待验；易胜博=正常偏设防；188=阻上但新档待验；平博=异常待验（升档满水，不能直接定弃守）；马会=阻上。首选保留布雷达1球防线，不追1.25。
        evidence: |
          静态7行与完整流水62行逐家核对，全部主让，主水即上盘水。四时点以下均为“截至冻结时点”的全周期坐标，并非T-6h临盘坐标：
          澳彩：t0=11-09 17:40，1球0.84；ext1=11-10 05:17，1球0.85；ext2=同一已观测前序0.85；latest=11-14 14:27，1球0.81。Δsurge=+0.01，同盘峰值至最新=-0.04，前序低点至最新=-0.04。
          皇冠：t0/ext1=11-09 01:55，1球0.86；ext2=11-14 14:16，1球0.77；latest=14:26，1球0.75。Δsurge=0，同盘峰值至最新=-0.11，前序低点至最新=-0.02。
          365：t0=11-09 19:09，1球0.85；旧档11-14 13:45降0.80、13:47回0.83；latest/ext1=14:17，升1.25主水1.00。新档无ext2，导数null；跨档+0.15不得解释成同盘升水。
          易胜博：t0=11-13 01:29，1球0.85；ext1=11-14 12:08，0.93；ext2=12:22，0.86；latest=14:19，0.83。Δsurge=+0.08，同盘峰值至最新=-0.10，前序低点至最新=-0.03。
          188：t0=11-09 00:17，1球0.83；旧档11-14 14:17降至0.78；latest/ext1=14:20，升1.25主水1.02。新档无ext2，导数null；跨档+0.19不可作同盘反抽。
          平博：t0=11-09 00:12，1球0.99；旧档00:13升1.01、00:15降0.83；11-14 11:34为1球0.85；latest/全周期ext1=14:21，升1.25主水1.06。新档无ext2，导数null；跨档+0.07不构成已确认N型派发。
          亚洲欧美：t0/ext1=11-12 22:24，1球0.88；ext2=11-14 13:45，0.81；latest=13:47，0.77。Δsurge=0，同盘峰值至最新=-0.11，前序低点至最新=-0.04。
          14:17至14:21，365→188→平博先后升档，未证明同秒协同；皇冠随后在14:26压低原1球主水。
          证据：w2996544_ah_ou_summary、w2996544_ah_full、w2996544_fourpoints。
          一句话：主胜底线增强，但1.25的净胜2球兑付尚未封口。
      - step: 2
        name: 欧指
        answer: >
          [W2] 主胜为首端，平局承担次选。尖锐平博主胜去水实增4.61个百分点，与皇冠、澳彩、威廉、马会同向；365、必发、沙巴的小幅反向不能抹去，但均未形成主胜概率主权转移。体彩只作偏见雷达。算子裁决为共振设防假设占优，掩护出货与内幕警报证据不足。
        evidence: |
          21家初即一次batch去水，errors=[]；全部111条变盘按非必发92+必发19互斥读取，另保留21家三端极值及首次时间。
          平博：t0=11-09 00:12，1.59/4.29/4.59；ext1=00:13，1.60/4.25/4.58；回压点=00:15，1.51/4.47/5.15；latest=11-14 14:21，1.50/4.79/5.72。主胜原始Δsurge=+0.01、峰值至最新=-0.10，14:12至14:21为1.53→1.50。OO-EPC主/平/客=65.4450%/18.9946%/15.5604%，初终主胜+4.61个百分点。
          皇冠：11-09 01:55的1.51/4.45/4.70→11-12 06:39的1.47/4.55/5.00→11-14 14:26的1.45/4.60/5.10；主胜去水+2.75。
          澳彩：11-09 17:40的1.45/4.30/5.00→11-10 03:41主胜1.42→06:52回1.43→11-14 14:27的1.41/4.55/5.05；主胜去水+1.93。
          威廉：11-09 01:14的1.53/4.20/5.00→11-14 14:17的1.50/4.33/5.00；无中间变盘，主胜去水+1.20。
          365：主胜全周期1.49/1.53往返；客胜11-13 15:12触6.00，latest=11-14 13:59的1.53/4.20/5.75。主胜去水-0.80，抽水下降3.99个百分点，不能把裸赔升0.04夸成实质弃守。
          必发：t0=11-10 02:03的1.50/4.50/5.00；平赔11-12 02:30触4.00；latest=11-13 21:51的1.54/4.70/5.50。主胜去水-0.64，未覆盖本次升档时段。
          乐彩：11-12 19:31的1.45/4.25/4.80→11-14 13:44的1.41/4.35/5.10→13:47的1.39/4.40/5.30，主胜去水+3.07。
          其余逐家核查：10Bet主胜1.52→峰1.54→1.51；伟德主胜不动、平赔4.40→4.33→4.40；立博单一报价无变动；易胜博主胜1.51不动、平4.10→4.30、客5.00→5.60；Interwetten主胜1.53→1.55→1.53，平赔早期最高4.40；SNAI主胜1.52不动、平4.25/4.50往返后收4.50；Bwin主胜1.52不动、平4.20→4.33；优胜客1.50→1.54→1.49；利记1.50→1.52→1.47；必威主胜1.50不动、平4.33→4.50、客4.75→5.00；沙巴1.52→1.55，主胜去水-0.78；马拉松及Paddy Power单一报价，无中盘变盘。
          体彩1.42→1.37→1.35；最新主胜去水70.9748%，较平博高5.53个百分点，明确隔离，不用于决定主胜。所有机构T-6h行数0，不将截至当前的最新盘标成终盘。
          证据：w2996544_euro_summary、w2996544_euro_full_nonexchange、w2996544_euro_full_exchange、w2996544_euro_extrema及唯一batch。
          一句话：外围主胜强化真实存在，商业和交易所分歧主要限制信心与穿盘幅度。
      - step: 3
        name: 大小球
        answer: >
          [W2] 初盘为开放3.25，七家全周期均未升降门槛。首选小3.25，次选观望；仅为低信心倾向，主要判断区间2至3球，不制造未采集的第二档盘口。澳彩=看小；皇冠=看小但末段回压大球；365=正常偏看小；易胜博=看小；188=正常；平博=正常略偏小；马会=正常、无变动。
        evidence: |
          全部55条主盘流水与7行静态表一致。四时点均为冻结前全周期坐标：
          澳彩：t0=11-09 17:40，3.25大0.89；ext1/latest=11-14 14:27，大0.92/小0.80；前序低点0.89，Δsurge=+0.03、低点至最新+0.03，最后一跳0.90→0.92。
          皇冠：t0=11-09 01:55，大0.93；ext1/ext2=11-14 12:05，大0.99；latest=12:18，大0.97/小0.89；Δsurge=+0.06、峰值回压=-0.02。
          365：t0/ext1=11-09 19:09，大0.95；ext2=11-14 11:52，大0.93；latest=12:03，大0.95/小0.85；Δsurge=0、低点至最新+0.02。
          易胜博：t0/ext2=11-13 01:29，大0.94；ext1/latest=11-14 12:08，大1.01/小0.84；Δsurge=+0.07，未出现已确认回落，不把初盘低点称晚间拐点。
          188：t0=11-09 00:17，大0.90；ext1=11-12 09:42，大0.92；ext2=11-14 11:52，大0.90；latest=14:20，大0.90/小0.84；Δsurge=+0.02、峰值回压=-0.02、低点至最新0。
          平博：t0=11-09 00:12，大0.91；ext1=00:13，大0.95；ext2=00:17，大0.91；latest=11-14 14:21，大0.93/小0.90；Δsurge=+0.04、全周期低点至最新+0.02，最后14:12的0.95回到0.93。
          亚洲欧美：11-12 19:31仅一条3.25大0.85/小0.85；无中盘变盘、无可识别末段导数。严格delta_over_late不可观测，因为17:30窗口尚未开始；上述全周期差值不冒充临盘指标。
          证据：w2996544_ah_ou_summary、w2996544_ou_full、w2996544_fourpoints。
          一句话：不支持由让球升档直接外推大球，亦没有极小球锁平条件。
      - {step: 4, name: 泊松, answer: 不做泊松, evidence: "用户决策：暂停泊松，容易被庄家反向利用"}
      - step: 5
        name: 基本面
        answer: "只确认荷乙正式赛、主客队及开球身份；战意未能确认，不用排名或近期战绩补叙事。"
        evidence: >
          比赛信息1行，比赛ID2996544、布雷达、埃门、荷乙、2026-11-14 23:30、周六005，与M1及工单一致。近期战绩、排名、技统、往绩、赛程密度按设计不采集。无前序卡，method_notes无既定战法，按首次分析执行。来源w2996544_fundamentals；Graphify物理基准节点skills_deep_analysis_wiki_concepts_03_asian_handicap_and_euro_mapping_concept用于净胜球结算边界，不引入外部球队事实。
      - step: 6
        name: 伤停
        answer: >
          [W4][阵容未发布: 0行, 待开球前30-45m临盘复核] 此处指冻结库未提供名单，外部实际发布状态未另核。主队2人、客队6人，核心度均未核实；定性为【定价已消化】假设，不按人数对球队单向扣分，不声称全主力。
        evidence: |
          主队：20号塞恩蒂恩斯，前腰，未知的损伤；55号加利迪，左边锋，被征召到国家队。
          客队：12号弗莱迪·奎斯佩尔，前腰，脚踝损伤；16号D.巴朗，守门员，跟腱断裂；19号A·詹森，中前卫，膝关节损伤；20号奎斯佩尔，后腰，膝关节损伤；5号沃特，右后卫，脚踝手术；6号斯塔林，后腰，十字韧带损伤。
          阵容0行，无法核实22人首发及替补；出场、核心度和伤情首次公开时间均无证据。与盘赔并列：平博1球0.99起步后早期降至0.83，最新升1.25；皇冠原1球0.75。这些事实支持报价仍保护主队，但不能证明伤停是变盘原因或有内幕资金。来源w2996544_fundamentals、w2996544_ah_full、w2996544_euro_full_nonexchange。
      - step: 7
        name: 合理性
        answer: >
          [W3][W6] 欧指-亚盘：方向一致、穿盘幅度存在分歧；亚盘-大小球：存在让球加深而进球门槛不升的张力；欧指-大小球：主胜强化与大球水走弱存在叙事张力，但非主胜逻辑冲突。让球盘优先：不以低主胜赔宣传1.25必穿，保留1球而观望1.25。Constantinou/Hegarty纠偏是区分退本结构与欠识别，Levitt纠偏是体彩低赔不等于真实注额。
        evidence: >
          平博主胜65.44%落在1球档位参考区间；皇冠1球0.75与平博1.25主水1.06不能直接横比水位。3.25并非小球锁死，也没有让球退档、大小球升档的防线崩盘组合。冷平雷达虽触发，但平博主胜继续降、皇冠原档继续压水，不满足尖锐与亚洲防线共同弃守。不借0.98/1.05孤立水位或体彩差值一票否决。原始三盘与全周期结果均可追溯；未另算EV、CLV或深盘公允概率。
      - step: 8
        name: 变动
        answer: >
          初判主胜，经最新冻结阶段的升档及原档压水维持；将“主胜强化”与“穿盘已经锁定”拆开，后者不成立。有分先后跟进，尚无T-6h三线同步证据，不套假摔回防或N型二次派发。
        evidence: >
          平博11-09 00:15已完成早期主水与主胜降价，不能把这段早期调整说成今日临盘资金回流。今日马会13:45至13:47先压1球主水，36514:17升1.25，18814:20升，平博14:21升并把欧指主胜1.53降到1.50，皇冠14:26把1球主水压至0.75。大小球没有相应升档；必发最新停在昨晚，不能参与本轮同步性证明。三张变盘表T-6h行数均0。证据w2996544_count_scopes、w2996544_ah_full、w2996544_ou_full、w2996544_euro_extrema、w2996544_time_integrity。
      - step: 9
        name: 关键点
        answer: >
          [W1][W4][W7] 初盘深盘1球；折合1球与原档吻合，1.25需另验。胜：尖锐概率实升、皇冠原档低水与多流派支持，首选胜；平：高平赔、新档满水及尚未确认的穿盘幅度提供防守理由，次选平；负：仍有尾部可能，但平博客胜4.59升至5.72，多家抬客赔，亚盘无撤销1球防线，不如平局适合当前防守。让球布雷达-1.0，防净胜1球走水；大小球弱倾向小3.25。
        evidence: >
          三端竞争解释：主胜不只靠65.44%数字，还得到亚盘原档控赔；平局保留不是因为高平必出，而是其18.99%概率高于客胜15.56%，且外围没有形成客胜共同压价、亚盘撤销主让门槛的证据链。主队与客队伤停核心度均未核实，不参与机械实力扣分。关键点：主胜强化真实存在；1.25穿盘未确认；高平赔不排平。疑点：首发缺失、临盘窗口未到、必发报价滞后。矛盾：主胜共振强于穿盘和大球共振，按玩法分别降信心。证据：上述七表全量结果、唯一21家batch及Graphify定向节点核查。
      - step: 10
        name: 风险
        answer: >
          主胜首选、平局次选，整体中信心；布雷达-1.0防走水，-1.25观望；小3.25仅低信心倾向。不因已完成取数便把早中盘判断升格为临盘确认。
        evidence: |
          落槌六问：
          1. 看到了什么：布雷达主让1球起步；皇冠原档压至0.75，平博主胜去水升至65.44%，三家新升1.25，但大小球仍3.25。
          2. 可能看错什么：升档可能是短暂造势，后续撤档或首发变化可推翻当前判断；F1/F2均为待观察条件，未声称已触发。
          3. 哪端更弱：客胜缺少独赢压价和让球撤防支持；平局仍有18.99%市场概率并具备高平赔防守价值，故平优先于负作次选。
          4. 矛盾与不确定：新1.25只有单条报价、大小球没有同步强化、首发及真正临盘轨迹缺失，限制让球与大小球信心。
          5. 敢不敢停：1.25明确观望；若后续身份、时序或覆盖失效则停线，不以旧卡填洞。
          6. 反证压力：平局18.99%已由次选覆盖；客胜15.56%仍是未覆盖尾部，不宣称双选安全或穷尽风险。整体不升高信心，不将本场当成无条件串关核心。
          泊松及比分分布均未计算，不编造大小球点概率。
    mechanism:
      graph_genes: >
        [skills_deep_analysis_wiki_concepts_03_asian_handicap_and_euro_mapping_concept, skills_deep_analysis_wiki_playbooks_11_deep_water_resistance_doc]；演绎链：先分清1球走水与1.25半退边界，再核查升档满水是否具有持续性，高平赔只触发冷平审查，不代替三端证据。
      contract_card:
        selection_and_exclusion: >
          首选胜、次选平。胜端具有平博主胜去水实升、皇冠原1球压水及多流派同向支持；平端具有高平赔、新档满水和穿盘幅度未确认的防守理由；负端仍有15.56%市场概率，但平博客胜4.59升至5.72，多家抬高客赔，未见亚盘整体撤销主让1球底线，暂不进入双选。不将客胜概率归零，也不把平局次选说成已识别真实资金真空。
        key_decision: >
          保留主胜主权，将1X2、净胜球和总进球分开裁决。主胜强化不等于净胜2球已经封口：选择原1球门槛、防净胜1球走水，新1.25观望；小3.25仅弱倾向。
        bookmaker_hypothesis: >
          假设：初盘主让1球已确立优势骨架；尖锐平博主胜去水+4.61个百分点，商业皇冠+2.75、哨兵澳彩+1.93及威廉+1.20、共识池马会+3.07，方向以共振设防解释更合适。最新皇冠仍压原1球主水至0.75，平博、365和188则升1.25重新报价，可能同时提高上盘兑现门槛、利用客队较多公开伤停放大散户大胜预期。当前只支持主胜方向，不证明全部机构真防穿盘，也不证明存在出货资金。
        competing_explanation: >
          竞争解释一：1.25高水是升档后的正常价格重置，而非弃守；皇冠原1球低水及平博主胜继续下降支持这一解释。竞争解释二：升档满水与高平赔构成短暂造势，实际落点可能只有小胜甚至冷平；但新档各仅1条、尚无持续悬空或撤档证据，不能据此直接反打平负。365、必发及沙巴主胜去水微降须保留，但抽水压缩、报价时点不同限制其反向解释力度。
        net_payout_logic: >
          无注额账本，无法确认筹码集中度或计算真实净赔付最小端。假设大众会把主队低独赢赔、客队6人伤停和升1.25串成大胜叙事；做市商可通过提高净胜球门槛减少仅胜1球时的上盘兑付。因此主胜、小胜走水及冷平需要分别防守，不能以赔率低高直接推断庄家赔付多少。
        evo_block: >
          【无违背·全量通过】两批resolve各处理5项、skipped=[]；任务固定ontology_v7的20项适用block约束逐项核对。七表全部经指定Task读取，初即及三张变盘表均有原生ok、truncated=false结果；体彩与平博同批去水并隔离，21家名册完整；亚盘按主客方向读取真实浮点水位，静态与权威主盘交叉核对；变盘严格按时间和rowid升序，来源端点及截止条件一致。【Levitt 2004散户偏见雷达】体彩主胜去水比平博高5.53个百分点，但平博自身主胜实升，不能仅凭剪刀差一票否决主胜。T-6h尚未到，时间窗口明确分离；新1.25无前序同盘拐点，导数保留null，不用跨档水差制造N型派发或假摔回防。伤停与盘口并列，未作为单一胜负判据。
        derivation_chain: >
          尖锐平博与商业皇冠、哨兵澳彩/威廉同向强化主胜，原1球防线压水但部分机构新升1.25仍挂高水；大小球守3.25且未共振压低大球，故假设主胜设防强于大胜兑现，落胜防平、守1球不追1.25。
        key_points: ["外围多流派支持主胜，体彩不是决策来源。", "原1球防线仍在，新1.25不能与旧档直接比较水差。", "大小球不强化大胜叙事，胜平负与穿盘信心分开。"]
        doubts: ["阵容0行，核心度及轮换未核实。", "T-6h未到，升档持续性未知。", "必发报价滞后，不能证明本轮同步反向。"]
        contradictions: ["1球低水与1.25高水并存，净胜球门槛尚无统一落点。", "主胜强化与大小球不升档形成兑现幅度张力。"]
        risks: ["冻结后撤档、首发变化可能推翻判断。", "冷平已覆盖，客胜尾部未覆盖。", "小3.25证据较弱，4球以上尾部不能排除。"]
    falsifiers:
      - {id: F1, statement: "若后续尖锐与亚洲防线共同撤退，主胜设防假设失效，应降级或改判。", metric: "平博177主胜赔率；平博47与皇冠3主盘口及上盘水", trigger: "进入17:30后的赛前窗口，平博主胜升至>=1.65，且平博与皇冠均退至主让0.75或更浅并挂上盘水>=0.98；须联合核对，非单阈值自动裁决", deadline: "2026-11-14 23:00", source: "待主会话用新抓库及Evo临盘复核；本Worker未获取冻结后证据"}
      - {id: F2, statement: "若升档后出现同档低水与大球同步强化，应推翻不追1.25及弱小球的防守假设。", metric: "平博47及365/188至少一家同档1.25水位；大小球主盘与大球水", trigger: "后续确认主让1.25持续存在，平博及365/188至少一家在该档压至上盘水<=0.88，同时主要大小球机构守3.25或更高且大球水<=0.88；须结合连续报价而非单点", deadline: "2026-11-14 23:00", source: "待主会话临盘复核；本场当前新档各只有1条，尚未触发"}
    premortem:
      failed_because: >
        假设性事前验尸：这场比赛最后输了，是因为我们把早中盘的主胜共振当成了临盘仍能持续的设防；新1.25只是短暂造势，首发或后续报价改变了原1球底线，而客队反击兑现了未覆盖的独赢尾部。此为风险推演，不是赛果记录。
```

### 已封存：周六008｜2996548｜2026-11-14 15:14

本场完整卡已单独封存。官方完成回执`task_5599bde3d9c4450d9cb9d3817668cce0`返回`task_status=completed`，固定数据源、ontology_v7、身份、裁决和源库SHA256均一致。证据截止14:32:25，分析时间15:14不等于终盘发布时间；真正T-6h从21:00开始。本批全部验收后才统一交付。

```yaml
announce:
  comprehensive_assessment:
    match_header: "周六008 | 2996548 | 荷乙 | 罗达JC vs 福伦丹 | 开球2026-11-15 03:00 | 分析2026-11-14 15:14"
    analysis_type: "全新赛前冻结证据重推；不混入冻结后证据"
    analysisUrl: "https://m.titan007.com/analy/Analysis/2996548.htm"
    picks:
      1x2_primary: 胜
      1x2_secondary: 负
      ah: "观望：主流罗达JC -0.5，主胜方向保留，但不硬推半球穿盘"
      ou: "首选小3.25；次选大3.25（反向防穿，均低信心）"
    poisson_status: "暂停（未算）"
    oo_epc_probabilities:
      anchor: "平博177"
      home: 0.500496
      draw: 0.235232
      away: 0.264272
      opening_to_latest_pp: {home: -0.97, draw: 0.28, away: 0.70}
      method: "devig_oo_epc_batch，全21家唯一单次调用，errors=[]"
    final_probabilities:
      home: 0.500496
      draw: 0.235232
      away: 0.264272
      source: "三盘综合审查后保留市场锚点，未主观抬高首选概率"
    coverage: "FULL，21/21，缺项=[]；亚盘7/7、大小球7/7；七表接受片原生ok、truncated=false"
    shape_tags:
      - "中盘半球生死盘，no_refund"
      - "六家半球主盘稳档，马会平半为持续差异报价"
      - "主水上移但未出现全市场退档"
      - "3.25开放进球门槛，大球水位温和上移"
      - "T-6h窗口尚未开始"
    cognition_retained: "区分抽水压缩、历史反抽与真正临盘弃守；不拿体彩裸赔或单家高水直接反向定胜负。"
    key_points:
      - "主流六家从初盘到截止均维持罗达JC让半球；平博主胜去水仍为50.05%，对应半球档位，不能因表面升赔直接宣布弃守。"
      - "皇冠与澳彩客胜去水分别达到31.10%、31.08%，均高于其平局项；福伦丹独赢承担本次反向对冲，平局不能替代客胜风险。"
      - "大小球七家全程3.25，未形成退盘锁小；大球水位普遍上移，只支持谨慎偏小，不能推成低比分必然。"
    doubts:
      - "平博与皇冠、澳彩对客胜的定价分歧仍在，尚无临盘窗口验证。"
      - "首发0行，客队伤停未披露，主队已披露伤员的核心度未知。"
    contradictions:
      - "欧指—亚盘：平博折合半球与主流实盘大体吻合；皇冠、澳彩欧指相对偏向客队，但亚盘仍维持半球，属于局部张力。"
      - "亚盘—大小球：主水上移保护客方，同时3.25门槛未降；只削弱主队穿盘把握，不能合成强锁平信号。"
      - "欧指—大小球：开放门槛与较高平赔支持分胜负，但平博最新平赔4.26降至3.94、威廉3.90降至3.60，平局风险重新受到照顾。"
    operator_verdict:
      cover_distribution: "证据不足，未确认为掩护出货；平博全周期主胜去水仅-0.97个百分点，必发首末主胜同为1.95，且尚无临盘6h证据"
      resonance_defense: "不成立；尖锐、商业、哨兵未形成同步降赔降水"
      insider_alarm: "未确认；没有尖锐临盘独立急砸和主盘协同证据"
      sporttery_radar: "体彩主胜去水较平博仅高0.59个百分点，虽方向相反，仅作Levitt散户偏见雷达，不进入胜负决策"
    confidence: 低
    risks:
      - "证据截止距离开球12.459722小时，未覆盖21:00起的T-6h窗口；本卡不是终盘判断。"
      - "平局市场锚点23.52%未进入本次胜负双选，不能把两头配置理解成已覆盖全部主要风险。"
      - "若平博与皇冠在真正临盘共同退至主让0.25，并继续提高主队水位，主胜首选应撤回复核。"
      - "若大小球升到3.5且平博、皇冠大球水压至0.88以下，小球倾向应撤回复核。"
      - "无真实注额账本，关于引流、控赔和净赔付的解释均属假设。"

  memory_summary:
    card_version: 3
    identity:
      matchId: "2996548"
      league: 荷乙
      homeTeam: 罗达JC
      awayTeam: 福伦丹
      kickoffTime: "2026-11-15 03:00"
      analysisTime: "2026-11-14 15:14"
    regime:
      league_tier: 次级联赛
      ah_tier_and_refund: "中盘生死：主流罗达JC -0.5，no_refund；马会-0.25，half_refund，单独处理"
      ou_tier: "开放大球：3.25"
    market_vector:
      ah_line_water: >
        平博47：11-08 03:42主让0.5，0.88/0.88；11-08 04:46主水0.93，11-13 20:26主水0.88，11-14 13:36主水0.94、客水0.89，未退档。皇冠3：11-09 02:00主让0.5，0.94/0.88；11-14 12:48主水0.98，12:50主水0.96，14:28同分钟1.03后收1.02、客水0.86，未退档。澳彩1：11-09 17:40主让0.5，0.91/0.87；11-14 12:09为0.97/0.81，单调抬主水，无中盘折返。
      euro_1x2: >
        平博177：11-08 03:42为1.88/3.85/3.52；11-13 20:26为1.87/4.20/3.42；11-14 03:04为1.89/4.26/3.46，13:36为1.94/3.94/3.54。威廉115：1.91/3.75/3.30至11-14 12:11的1.85/3.90/3.30，再至13:34的1.91/3.60/3.30。皇冠545：11-09 02:00为1.94/3.90/3.05，14:28为2.02/3.85/2.90，持续收紧客胜。
      ou_line_water: >
        平博47：11-08 03:42，3.25大0.88/小0.87；11-08 04:47大0.89；11-13 20:26大0.88；11-14 13:36大0.91/小0.91。皇冠3：11-09 02:00大0.90/小0.90，11-14 13:59大0.95/小0.91。澳彩1：11-09 17:40大0.85/小0.87，11-14 12:10大0.89/小0.83。
      tier_divergence: >
        尖锐平博主胜50.05%、易胜博48.96%；商业Bet365主胜49.39%、伟德49.42%、皇冠46.53%；哨兵立博50.29%、威廉49.32%、澳彩46.78%；共识池必发49.18%，首末报价相同但过程有摆动。体彩主胜50.64%，仅作散户雷达，未参与国际共识方向计数。
      tension_scalars:
        delta_p_pin: "首选胜：初终盘-0.97个百分点"
        revert_ratio: "不使用单一回吐率跨盘裁决；平博历史主水0.93→0.88→0.94，末段历史反抽+0.06；真正delta_w_late、delta_over_late均不适用，因为T-6h尚未开始"
        ah_euro_gap: "平博半球等价主胜49.3473%，减欧指50.0496%为-0.7023个百分点；公允半球主水0.998018，实盘0.94，残差-0.058018，无正向超额派发残差"
    wiki_scan: {table: "index.md#三", rows: 9, matched: 3}
    wiki_hits:
      - {page: "concepts/01-de-vigging-and-oo-epc", status: stable, not_check: "passed", trigger: "平博全周期主胜去水-0.97个百分点，同时亚盘历史低点至最新主水+0.06", effect: "识别抽水压缩与历史反抽，否定把本次早中盘证据强套临盘掩护出货"}
      - {page: "playbooks/09-crushing-vig-suppression", status: stable, not_check: "passed", trigger: "体彩主胜去水+1.21个百分点，平博-0.97个百分点，方向相反；最新主胜去水差仅+0.59个百分点", effect: "隔离体彩叙事，不将其降赔当作真防，也不因弱剪刀差反向砍掉主胜"}
      - {page: "concepts/03-asian-handicap-and-euro-mapping", status: stable, not_check: "passed", trigger: "作为欧亚公允交叉验证：平博主胜50.05%，主流维持半球", effect: "按半球no_refund精算；未把升水一票否决；马会平半不套半球公式"}

    data_ref:
      ontology_version: ontology_v7
      evo_task_id: "task_5599bde3d9c4450d9cb9d3817668cce0"
      seven_tables_zero_truncation: true
      constraints_checked: [constraint_seven_tables_only, constraint_no_fabrication, constraint_team_info_shape, constraint_team_info_completeness, con_seven_tables_zero_limit, con_sporttery_pinnacle_crosscheck, constraint_odds_devig_before_compare, constraint_ah_ou_mainline_disambiguation, constraint_handicap_water_grounding, con_ah_open_to_close_full_chain, constraint_handicap_movement_direction, con_three_market_mandatory_join, constraint_timestamp_order, constraint_static_vs_movement_scope, constraint_movement_no_limit_and_source_dedup, constraint_euro_cids, constraint_cross_market_cid_mapping, constraint_anti_injury_falsification, constraint_movement_time_window_split, constraint_commercial_vs_sharp_anchor]
      constraints_total: 20
      constraints_failed: []
      constraints_source: resolve
      resolve_truncated: false
      truncated_events: []
      events_count: 13
      semantic_calls_count: 3
      roster_target: 28
      resolved_count: 28
      roster_basis: "21个欧指CID及7个亚洲CID分别核销；欧指名册含体彩，但胜负推演隔离体彩"
      euro_coverage: "FULL，21/21，缺项=[]"
      db_path: "data/2026-11-14/2996548.db"
      db_sha256: "896d94987b685b3cc3cedea990c98e7d69d5e835c2926ea7257715c07a243d7e"
      odds_cutoff: "2026-11-14 14:32:25"
      cutoff_basis: "沿用M1抓取结束边界；Evo核对库内最新报价不越界。欧指最新14:28，亚盘14:30，大小球14:01；不把报价时间冒充抓取结束时间。"
      devig: OO-EPC
      coverage: "FULL，21/21，缺项=[]；亚盘7/7、大小球7/7"
      coverage_manifest:
        - dimension: "1 赛事身份、阵容、伤停"
          table: "球队基本情况：比赛信息、阵容、伤停"
          scope: "比赛ID2996548；全部子类型，未单独过滤伤停"
          expected_rows: 2
          observed_rows: 2
          state: present
          event_id: w2996548_fundamentals_v1
          count_event_id: w2996548_window_counts_v1
          result: "ok；无error；truncated=false"
          empty_reason: "阵容0行、客队伤停0行：标记未发布/未披露；不认定全主力"
        - {dimension: "2 欧指初即全景", table: 欧指, scope: "全部21家，同一行初盘及最新三项、返还率", expected_rows: 21, observed_rows: 21, state: present, event_id: w2996548_euro_v1, count_event_id: w2996548_counts_v1, result: "ok；无error；truncated=false"}
        - {dimension: "3 亚盘初即总览", table: 亚盘, scope: "1、3、8、12、42、47、48；静态7行，与完整主盘流水交叉锚定", expected_rows: 7, observed_rows: 7, state: present, event_id: w2996548_static_ah_ou_v2, count_event_id: w2996548_counts_v1, result: "ok；无error；truncated=false"}
        - {dimension: "4 大小球初即总览", table: 大小球, scope: "1、3、8、12、42、47、48；静态7行，与完整主盘流水交叉锚定", expected_rows: 7, observed_rows: 7, state: present, event_id: w2996548_static_ah_ou_v2, count_event_id: w2996548_counts_v1, result: "ok；无error；truncated=false"}
        - dimension: "5 欧指全流派极值及时间窗口"
          table: 欧指变盘
          scope: "全部21家；来源1x2d.js；时间<=2026-11-14 14:32:25且严格早于开球；聚合覆盖完整147行"
          expected_rows: 147
          observed_rows: 147
          state: present
          event_id: [w2996548_euro_flow_summary_v1, w2996548_euro_flow_key_v1, w2996548_temporal_crosscheck_v1]
          count_event_id: [w2996548_counts_v1, w2996548_window_counts_v1]
          result: "均ok；无error；truncated=false；逐机构原始数、全局三端极值及首末时间覆盖"
          empty_reason: "临盘6h自2026-11-14 21:00开始，截止前尚未发生；没有伪造6h锚点"
        - {dimension: "6 亚盘主盘全时序", table: 亚盘变盘, scope: "7家全机构；状态非滚；按机构、变盘时间、rowid升序；全部原始行", expected_rows: 72, observed_rows: 72, state: present, event_id: w2996548_ah_flow_v1, count_event_id: w2996548_counts_v1, result: "ok；无error；truncated=false；逐机构4/9/11/7/32/8/1，无跨档遗漏"}
        - {dimension: "7 大小球主盘全时序", table: 大小球变盘, scope: "7家全机构；状态非滚；按机构、变盘时间、rowid升序；全部原始行", expected_rows: 48, observed_rows: 48, state: present, event_id: w2996548_ou_flow_v1, count_event_id: w2996548_counts_v1, result: "ok；无error；truncated=false；逐机构3/3/2/6/25/8/1，全程3.25"}
        - {dimension: "8 亚盘四时点及方向", table: 亚盘变盘, scope: "全部72原始行派生7机构四时点；让球方向动态对齐；无折返不编造拐点", expected_rows: 7, observed_rows: 7, state: present, event_id: w2996548_fourpoints_v2, count_event_id: w2996548_counts_v1, result: "ok；无error；truncated=false；与原始全流核对", empty_reason: "真正delta_w_late不适用：T-6h尚未开始；历史反抽另名保留"}
        - {dimension: "9 大小球四时点及方向", table: 大小球变盘, scope: "全部48原始行派生7机构四时点；全周期极值与原始全流对照", expected_rows: 7, observed_rows: 7, state: present, event_id: w2996548_fourpoints_v2, count_event_id: w2996548_counts_v1, result: "ok；无error；truncated=false；与原始全流核对", empty_reason: "真正delta_over_late不适用：T-6h尚未开始；未把回溯低点命名为晚间拐点"}
      task_completion:
        status: completed
        final_answer:
          identity: {matchId: "2996548", homeTeam: 罗达JC, awayTeam: 福伦丹, kickoffTime: "2026-11-15 03:00"}
          probabilities: {home: 0.500496, draw: 0.235232, away: 0.264272, devig_method: devig_oo_epc_batch, source: "平博177最新欧指OO-EPC市场基准"}
          verdict: &decision008_1514
            context:
              injury_verification: "主队披露1人：29号哈尔迪，中锋，感冒；核心度无法核实。客队伤停0条，表示未披露，不能认定无人缺阵。阵容0条，待开球前30—45分钟复核。"
              motivation: "战意未能确认"
              not_collected: "近期战绩、排名、交锋、技统、赛程密度按设计不采集"
            primary: "胜"
            secondary: "负"
            AH: "观望：主流罗达JC -0.5，主胜方向保留，但不硬推半球穿盘"
            OU: "首选小3.25；次选大3.25（反向防穿，均低信心）"
            three_dimensions:
              winner: "胜为首选、负为次选；平局保留显著风险，不作串关核心"
              margin: "主胜分支偏小胜；受让端受到局部保护，净胜球证据不足，亚盘观望"
              total_goals: "谨慎偏2—3球；4球及以上为主要反证，不计算比分分布"
            probabilities: {home: 0.500496, draw: 0.235232, away: 0.264272, source: "最终综合点概率暂沿用平博OO-EPC锚点；三盘对质未提供足够依据作额外数值修正，市场映射不等于赛果保证"}
            confidence: "低"
          evidence: [w2996548_counts_v1, w2996548_fundamentals_v1, w2996548_euro_v1, w2996548_static_ah_ou_v2, w2996548_ah_flow_v1, w2996548_ou_flow_v1, w2996548_euro_flow_summary_v1, w2996548_window_counts_v1, w2996548_euro_flow_key_v1, w2996548_fourpoints_v2, w2996548_crossmarket_math_v1, w2996548_boundary_reconcile_v2, w2996548_temporal_crosscheck_v1]
          coverage:
            accepted_events_count: 13
            constraints_checked: [constraint_seven_tables_only, constraint_no_fabrication, constraint_team_info_shape, constraint_team_info_completeness, con_seven_tables_zero_limit, con_sporttery_pinnacle_crosscheck, constraint_odds_devig_before_compare, constraint_ah_ou_mainline_disambiguation, constraint_handicap_water_grounding, con_ah_open_to_close_full_chain, constraint_handicap_movement_direction, con_three_market_mandatory_join, constraint_timestamp_order, constraint_static_vs_movement_scope, constraint_movement_no_limit_and_source_dedup, constraint_euro_cids, constraint_cross_market_cid_mapping, constraint_anti_injury_falsification, constraint_movement_time_window_split, constraint_commercial_vs_sharp_anchor]
            constraints_total: 20
            constraints_failed: []
            constraints_source: resolve
            resolve_truncated: false
            events_count: 13
            truncated_events: []
            semantic_calls_count: 3
            seven_tables_zero_truncation: true
          source: {db_path: "data/2026-11-14/2996548.db", db_sha256: "896d94987b685b3cc3cedea990c98e7d69d5e835c2926ea7257715c07a243d7e", ontology_version: ontology_v7, task_id: "task_5599bde3d9c4450d9cb9d3817668cce0", odds_cutoff: "2026-11-14 14:32:25"}
      worker_receipt:
        matchId: "2996548"
        batch_id: "2026-11-14_1430_reanalysis_2996548"
        attempt: 0
        task_id: "task_5599bde3d9c4450d9cb9d3817668cce0"
        db_path: "data/2026-11-14/2996548.db"
        db_sha256: "896d94987b685b3cc3cedea990c98e7d69d5e835c2926ea7257715c07a243d7e"
        ontology_version: ontology_v7
        state: completed
        phase: 交接
        last_success: "2026-11-14 15:14:55，十步定稿；15:25:52 Worker结束回传，源文件SHA256复核未变化"
        last_tool: "w2996548_temporal_crosscheck_v1：status=ok、truncated=false；官方finish回执task_status=completed"
        error_class: none
        error_detail: "两次字段查询错误已用新事件修正；一份先后关系不合格的极值汇总已作废，未计入最终覆盖"
        heartbeat: unknown
        coverage_state: present
        retry_count: 0
        disposition: 已封存
      research: {paper_application: paper-application-v2, analysis_version: "2996548+2026-11-14 15:14", odds_companies_time: "欧指21家、亚盘7家、大小球7家；冻结至14:32:25，实际报价末端分别14:28/14:30/14:01", injury_source: "本Task内球队基本情况；本轮M1新库，未联网补证"}
      parent_attestation: "官方finish回执返回task_status=completed；任务固定数据源、ontology_v7、身份、裁决与源SHA256均一致。parent_008_count_attest为未裁剪完整计数：欧指21、欧指变盘147、亚盘7/72、大小球7/48，机构集合完整。完成回执大结果只作官方终态凭证，不冒充完整实时取数。"
    decision: *decision008_1514
    ten_steps:
      - step: 1
        name: 亚盘
        answer: |
          [W1][W2][W7] 初盘骨架为中盘半球生死盘，非深盘；以可见盘赔判为标准半球骨架，不凭未采集战绩断言实力实盘或错盘。折合半球对实盘半球大体吻合，主胜保留，穿盘不足以高信心。七家方向：澳彩、皇冠诱上预警；Bet365、易胜博正常；188Bet、平博正常但优势减弱；马马会异常差异报价，持续平半不能当作全市场退档。这些均为盘赔解释假设，不代表已看到筹码。
        evidence: |
          静态7行与72行权威主盘流水一致：除马会持续主让0.25外，其余六家一直主让0.5，无跨档。澳彩11-09 17:40主水0.91至11-14 12:09为0.97；皇冠0.94至0.98、回0.96、14:28为1.02；365早段0.95，回压至12:51的0.90，14:30回0.95；易胜博0.94→0.98→0.94→0.96；188为0.89→0.91→0.86→0.93；平博为0.88→0.93→0.88→0.94；马会11-12 22:24主让0.25，0.80/0.97，仅一条。真正临盘6h尚未开始，以上反抽不得当作晚间delta_w_late。
      - step: 2
        name: 欧指
        answer: |
          [W2] 主胜仍为各流派的单项领先方向，但并非共振真防。平博初终三端去水变动均不足1个百分点，主要是抽水压缩伴轻微重配，不把主胜1.88升1.94直接判为基本面弃守。皇冠、澳彩对客胜保护更明显，因此反向对冲选择负，非机械选平。掩护出货、共振设防、内幕警报三个算子均未获得充分确认。
        evidence: |
          单次devig_oo_epc_batch全21家成功，errors=[]。平博1.88/3.85/3.52→1.94/3.94/3.54，去水51.02/23.25/25.73%→50.05/23.52/26.43%，主胜-0.97个百分点，margin7.57%→5.18%。皇冠客胜去水29.35%→31.10%，澳彩28.38%→31.08%；Bet365主胜50.84%→49.39%，伟德50.16%→49.42%，威廉49.65%→49.32%，立博49.26%→50.29%，并未同向弃守。必发首末主胜均1.95，体彩较平博最新仅高0.59个百分点，隔离于决策。全21家极值汇总覆盖147行；T-6h锚点尚不存在，未以最新报价冒充。
      - step: 3
        name: 大小球
        answer: |
          [W2] 七家初终均3.25，开放进球空间未被关闭。大球贴水普遍温和上移，边际偏小，首选小3.25、次选大3.25反向防穿，均低信心；不把3.25自动读成必大，也不把升大水读成低比分锁死。
        evidence: |
          48行全流、7行静态互证，无盘口升降。澳彩大0.85→0.89，皇冠0.90→0.95，365大0.90→0.93；易胜博0.91→0.94→0.91→0.98；188大0.86→0.87→0.85→0.89；平博0.88→0.89→0.88→0.91；马会11-12 19:31为大0.97/小0.74，仅一条。上述为历史变化，真正delta_over_late不适用，未到临盘6h。
      - step: 4
        name: 泊松
        answer: "不做泊松"
        evidence: "用户决策：暂停泊松"
      - step: 5
        name: 基本面
        answer: "仅确认荷乙正式赛身份与销售日；不借排名、近期战绩或队名声望给胜负追加权重。战意未能确认。"
        evidence: "球队基本情况核对：2996548、荷乙、罗达JC主场、福伦丹客场、2026-11-15 03:00开球、周六008、2026-11-14销售日，与工单一致；其余背景按设计未采集。"
      - step: 6
        name: 伤停
        answer: |
          [W4] [阵容未发布: 0行, 待开球前30-45m临盘复核]。主队已披露1人、客队未披露；主客核心度与22人首发均不能确认。定价已消化作为工作假设：不拿单条感冒记录推算战力损失，也不把主流半球维持解释成已确认全主力。
        evidence: "主队29号哈尔迪，中锋，伤停原因原句“感冒”；客队伤停0条，表示伤停未核实。与平博半球主水0.88→0.94、皇冠0.94→1.02及双方欧指时序并列审查；没有临盘6h或首发证据支持伤停导致弃守的因果断言。"
      - step: 7
        name: 合理性
        answer: |
          [W3][W6] 欧指—亚盘：平博基本一致，商业/哨兵存在局部矛盾；亚盘—大小球：盘口骨架一致，主水和大球水同时上移对“主队轻松大胜”构成反证；欧指—大小球：开放门槛与较高平赔基本一致，但最新平赔回落与偏小水位形成防平张力。Constantinou纠偏：半球按no_refund比较，不能套整球走水逻辑。Levitt纠偏：体彩低赔与国内追热只作雷达，不能充当外围真防。让球盘优先，局部欧指张力按风险处理，亚盘观望、整场降为低信心。
        evidence: |
          平博半球双边0.94/0.89折合主胜49.3473%，对欧指50.0496%，残差-0.7023个百分点；皇冠对应47.9381%对46.5312%，澳彩47.8836%对46.7829%，差异不足以证明整档坍塌，却足以否定全市场同向强防。平博半球公允主水0.998018，实盘0.94，残差-0.058018，未形成超额派发水差。大小球全程3.25，不能引用浅盘大球分流或小球锁死剧本；无真正临盘必发反弹证据，不能强套半球伤停大热防平机制。
      - step: 8
        name: 变动
        answer: |
          初判为主队半球优势；后续主水上移削弱穿盘把握，但主流未退档、平博去水主胜位移有限，维持主胜单项首选。皇冠、澳彩较持续的客胜保护支持负为次选；威廉与立博的平赔收紧则保留平局风险，不被两头判断抹掉。本次只形成早中盘结论，没有终盘同步性结论。
        evidence: |
          澳彩早在11-10已收紧客胜，随后亚盘主水持续上移；皇冠11-14 12:18后逐步将客胜3.05压至14:28的2.90，同期亚盘主水由0.95附近升至1.02。平博11-13 20:26主水0.88，11-14 13:36升0.94；欧指同一最新时点为1.94/3.94/3.54，大小球仍3.25。365欧指12:30短暂回1.86，14:25再到1.95，亚盘14:28曾0.98、14:30回0.95，存在往返而非单调强防。七家亚盘T-6h内0行，大小球T-6h内0行，不把各公司异步更新时间解释为同一分钟资金合谋。
      - step: 9
        name: 关键点
        answer: |
          [W1][W4][W7] 骨架：中盘半球生死盘；平博欧指折合半球对实盘半球大体吻合，不能误判全面弃守。胜：六家持续半球及平博50.05%提供支撑；主水上移、皇冠澳彩护客与首发未知构成压力，保留首选但低信心。平：平博最新平赔回落、威廉和立博压平提供支撑；但并非五巨头一致锁平，3.25未降，且受让方独赢去水与保护证据更强，不足以把平排在客胜之前。负：皇冠澳彩客胜去水均约31.1%、受让水受到照顾，是本场最具体的反向防穿分支；但平博客胜最新3.54、主流半球未卸载，尚不足以取代主胜首选。首选胜，次选负；亚盘观望。
        evidence: |
          平博市场锚点胜50.0496%、平23.5232%、负26.4272%；皇冠胜46.5312%、平22.3734%、负31.0954%；澳彩胜46.7829%、平22.1359%、负31.0812%。平博主水0.94、皇冠1.02、澳彩0.97，均未退主让0.5；受让水分别0.89、0.86、0.81。双方伤停及阵容缺口并列保留，未作为否定盘口的单一理由。
      - step: 10
        name: 风险
        answer: |
          六问封口：看到身份一致、六家半球不退、主水上移及3.25稳档；可能把早中盘去泡沫误读为最终防线，F1/F2用于后续证伪；主胜单项最强，客胜受让保护强于平局，但三端均有存续理由；公司分歧、阵容未发布和临盘尚未开始使信心降为低；若后续退档或证据断裂，撤回方向并观望；客胜与平局威胁均超过15%，次选覆盖客胜，平局仍有缺口，因此亚盘观望、不得作为串关核心。
        evidence: |
          截止距开球12.459722小时；真正T-6h起点为2026-11-14 21:00。F1：平博与皇冠共同退到主让0.25且主水仍在0.98及以上，或平博主胜升至2.10及以上并获至少一家主流退档确认，则撤回主胜首选。F2：平博与皇冠大小球共同升至3.5且大球水压至0.88及以下，则撤回小3.25倾向。阈值仅为本场反证复核开关，不是通用胜负公式。不做泊松，不承诺命中率，不给投注金额。
    mechanism:
      graph_genes: |
        [skills_deep_analysis_wiki_concepts_01_de_vigging_and_oo_epc_oo_epc_等置信收益去水与概率主权基准, skills_deep_analysis_wiki_concepts_03_asian_handicap_and_euro_mapping_欧亚双盘理论折算标尺与去泡沫_弃守双态辨析, skills_deep_analysis_wiki_playbooks_09_crushing_vig_suppression_体彩单固逼平通杀与本土哨兵共振辨析型]；先核对半球结算与全周期轨迹，再以全机构OO-EPC剥离抽水；检查尖锐、商业、哨兵和共识池分歧，隔离体彩，区分历史反抽与真正临盘信号，最后保留主胜并配置客胜反向防穿。
      contract_card:
        selection_and_exclusion: "首选胜、次选负，平局仍保留23.52%的市场风险，不作归零排除。主胜依赖六家半球骨架和尖锐第一概率项，而非体彩低赔；客胜依赖澳彩、皇冠的实际去水增量及受让水保护；平局有最新回压，但缺乏足够广泛和足够临近开球的同步锁平证据。本卡不强推亚盘。"
        key_decision: "平博、皇冠、澳彩三家均维持主让半球，没有真实退档；平博全周期主胜去水仅-0.97个百分点，不支持宣布弃守，也不足以支持高信心穿盘。"
        bookmaker_hypothesis: "假设：初盘半球将罗达JC定为单项优势端；尖锐平博约50%主胜，商业皇冠与哨兵澳彩保护客队，威廉和立博给平局留安全垫，形成分歧而非统一出货。做市商可能维持半球并提高主队回报吸纳主胜偏好，同时压低受让赔付控制风险；没有注额账本，不能说已看到资金集中。"
        competing_explanation: "一是主水上移主要是早盘抽水压缩及双向重配，半球持续说明主队仍能正常兑现；二是皇冠、澳彩率先保护客胜，真正临盘可能退至平半；三是平博和威廉压平可能是低比分均衡，但3.25未降、客胜保护更具体，当前不足以将平升为首选。"
        net_payout_logic: "假设主胜偏好筹码较拥挤，则提高主队半球回报而压低受让水，可兼顾吸纳主胜和控制客方赔付。但本场没有筹码份额，无法计算三端实际净赔付排名，更不能断言某个冷门必为庄家最小赔付落点。"
        evo_block: "【无违背·最终接受覆盖通过】ontology_v7两批resolve均processed_count=5、skipped=[]；20项block约束逐项核对，身份、七表、人员三子类型、21/7机构名册、变盘来源及时间边界均过验；所有接受事件原生status=ok、无error、truncated=false。体彩与平博差仅0.59个百分点，体彩不作独立设防依据；历史反抽与临盘6h分开；两个字段错误事件和一份时序失格汇总已排除。"
        derivation_chain: "尖锐平博维持主胜主权，商业皇冠与哨兵澳彩护客、英系哨兵留平；六家半球未退但主水上移，欧指去水仅温和重配；3.25未降、进球空间仍开放；假设为优势减弱而非确认弃守，胜首选、负对冲，亚盘观望、大小谨慎偏小。"
        key_points: [主流半球骨架全程存续, 客胜得到澳彩与皇冠具体保护, 真实临盘窗口尚未开始]
        doubts: [平博与皇冠澳彩客胜概率分歧, 阵容未发布且客队伤停未披露]
        contradictions: [主水上移削弱穿盘但未退半球, 3.25开放与平赔回落形成张力]
        risks: [临盘退档可能推翻主胜首选, 平局未进入双选, 小球仅边际倾向]
    falsifiers:
      - id: F1
        statement: "若真正临盘形成主流共同退档，主胜骨架存续假设失效。"
        metric: "平博47、皇冠3主盘档位及主水；平博177主胜赔率"
        trigger: "平博与皇冠共同退至主让0.25且主水均>=0.98；或平博主胜>=2.10并获至少一家主流退档确认"
        deadline: "2026-11-15 03:00前，重点核查2026-11-14 21:00起T-6h窗口"
        source: "后续如获授权刷新，仅用本场新库经EvoOntology读取；本Worker未获取后续证据"
      - id: F2
        statement: "若总进球门槛与低水共同上移，小3.25倾向失效。"
        metric: "平博47、皇冠3大小球主盘及大球水位"
        trigger: "两家均升至3.5且大球水位均<=0.88"
        deadline: "2026-11-15 03:00前"
        source: "同场大小球及大小球变盘，经EvoOntology核实"
    premortem:
      failed_because: "这场比赛最后输了，是因为我把尚未进入临盘窗口的半球存续看得过重，低估了皇冠与澳彩护客继续扩散的可能；或者最新压平最终演变为平局，而胜负双选留下的平局缺口没有得到覆盖。此句为事前压力测试，不是已发生赛果。"
```

### 已封存：周六009｜2996550｜2026-11-14 16:19

本场完整十步与四维契约卡已恢复并单独封存。官方任务task_d1c94d84e3314df49ae07a417a9ce25f按精确提交对象重放，返回task_status=completed；源库SHA256与工单一致。主会话此前分段落盘不完整并提前标为已封存，现已恢复Worker交接缺段和历史卡分隔。CID48按本次来源无报价核销，不计方向票；补充来源观察不回填2026-11-14 14:33:12冻结赔率或冻结前名单事实。

```yaml
announce:
  comprehensive_assessment:
    match_header: "周六009 | 2996550 | 瓦尔韦克 vs 邓伯什 | 开球2026-11-15 03:00 | 分析2026-11-14 16:19北京时间；证据冻结2026-11-14 14:33:12"
    analysis_type: "全新赛前冻结证据重推；补充来源只用于合法空项核销，不改变冻结赔率"
    analysisUrl: "https://m.titan007.com/analy/Analysis/2996550.htm"
    picks:
      1x2_primary: 胜
      1x2_secondary: 负
      ah: "客队受让+0.5（低信心保护方向）"
      ou: "首选小3.5；次选小3.25"
    poisson_status: "暂停（未算）"
    oo_epc_probabilities: "平博CID177，OO-EPC冻结盘：胜47.7547% / 平23.0427% / 负29.2026%；市场基准，不伪称独立校准模型概率"
    final_probabilities: {home: 0.477547, draw: 0.230427, away: 0.292026, source: "平博CID177冻结最新盘OO-EPC；市场基准，不是独立校准预测器"}
    coverage: "七表九维查询及来源核销完成；所有接受的Evo查询原生ok且truncated=false；欧指21/21 FULL，大小球7/7；亚盘6家有报价/7槽位，CID48由补充来源凭证核销为本次来源无报价，不计方向票，也不称七家均有报价"
    key_points:
      - "[W1/W2/W7] 亚盘初始骨架为主让半球；已有报价六家中五家仍在半球，一家易胜博退至平/半。六家方向报价不构成七家方向共识。"
      - "[W2/W3] 平博主胜由1.90变为2.03、客胜由3.34变为3.23；OO-EPC主胜仍为最高单项47.75%。平博亚盘主让半球主水1.03，折算主胜47.27%，与欧指基准相差约-0.48个百分点。"
      - "[W3] 进球线多数维持3.5，平博、皇冠、365、易胜博、188的小球水低于大球；马会同线偏大，澳彩降至3/3.5且该线大球低水，均作为反证。"
    doubts:
      - "亚盘五家半球主水0.98至1.06、对侧水0.78至0.82；易胜博单家退至平/半且主水0.78，方向与其他报价不同。"
      - "体彩最新主胜OO-EPC53.26%，较平博高5.51个百分点；但两者从初盘位移接近，不能将横截面差距冒充资金流。"
      - "补充阵容来源四个名单数组均为空；只说明该来源此次没有提供名单，不证明官方首发已发布或确认为空。"
    contradictions:
      - "欧指仍以主胜为最高单项且亚盘多数维持主让半球；同时平博主胜概率较初盘下降、五家主水偏高、客胜概率上升。故主胜只作首选概率端，客胜列次选对冲，信心低。"
      - "大小球多数守3.5且偏低水保护小球；澳彩降至3/3.5并压低该线大球水位。未到临盘窗口，不能把单家公司变化解释成全市场进球方向。"
    confidence: 低
    risks:
      - "证据截止尚未进入开球前六小时窗口，后续盘位、水位及赔率变化不在本次冻结判断内。"
      - "首发名单来源为空，核心球员是否出场无法确认，需开球前30至45分钟复核。"
      - "五家半球主水偏高；若后续重新低水护住半球，客队受让保护判断会减弱。"
      - "小球判断依赖3.5主线的多数低小球水；澳彩降至3/3.5是反证。"
    process_notes:
      odds_cutoff: "冻结赔率仍为约2026-11-14 14:33:12；补充来源观察发生在主会话后续，不回填为冻结时点赔率或名单证据"
      source_empty_handling: "马会CID48槽位：本次m.titan007来源返回无数据；不表述为马会官方确认未开盘，不参与方向投票。阵容：补充来源四个列表数组为空；不表述为官方确认未发布。"

  memory_summary:
    card_version: 3
    identity: {matchId: "2996550", lotteryNumber: "周六009", league: 荷乙, homeTeam: 瓦尔韦克, awayTeam: 邓伯什, kickoffTime: "2026-11-15 03:00", salesDate: "2026-11-14", analysisTime: "2026-11-14 16:19"}
    regime:
      league_tier: 次级联赛
      ah_tier_and_refund: "中盘生死(-0.5), no_refund；数据库盘口写0.5，表示主队让半球。当前已报价六家中五家为半球，一家易胜博为平/半。"
      ou_tier: "开放大球(>=2.75)，主线多数3.5"
    market_vector:
      ah_line_water: "平博CID47：t0=2026-11-08 03:42，0.5@主水0.90/客水0.87；当前最新=2026-11-14 12:16，0.5@1.03/0.82。0.85低水点在2026-11-08 04:33，早于当前高点；不把跨日长窗差值称作临盘delta_w_late。"
      euro_1x2: "平博CID177：t0=2026-11-08 03:42，1.90/4.03/3.34；主胜低点1.74在2026-11-08 04:02；冻结最新12:16为2.03/4.02/3.23。无开球前六小时数据。"
      ou_line_water: "平博CID47：t0=2026-11-08 03:42，3.5@大0.96/小0.80；高大球水0.99在2026-11-14 03:06，低点0.96在06:25；冻结最新12:16为3.5@大0.98/小0.85。变化早于T-6h，不称临盘delta_over_late。"
      tier_divergence: "尖锐锚平博177/47；商业零售皇冠545/3、Bet365 281/8；哨兵威廉115、立博82、澳彩80/1、香港马会432/48；交易所/共识池必发2；体彩1129独立作为本土散户雷达，不计入外围方向票数。"
      tension_scalars:
        delta_p_pin: "-2.75个百分点（平博OO-EPC主胜初盘至冻结最新）"
        revert_ratio: "不计算反转率：缺少T-6h至开球窗口；欧指早期主胜低点1.74，冻结最新主胜赔率2.03"
        delta_w_late: "未到T-6h，不适用；易胜博单家14:25由0.5变为0/0.5，主水0.78/客水1.10，不替代全市场末段导数"
        delta_over_late: "未到T-6h，不适用"
        ah_euro_gap: "-0.48个百分点：平博半球双边水折算主胜47.27%，对照平博欧指OO-EPC主胜47.75%"
    wiki_scan: {table: "index.md#三", rows: 9, matched: 2}
    wiki_hits:
      - {page: "concepts/03-asian-handicap-and-euro-mapping", status: stable, not_check: passed, trigger: "平博主胜从初盘50.51%降至47.75%，多数亚盘维持主让半球；半球水位折算主胜约47.27%", effect: "识别为半档结构差和较高主水的风险张力，不仅凭欧指升赔判弃守，也不把静态线稳定解释为主胜已获强保护"}
      - {page: "playbooks/09-crushing-vig-suppression", status: stable, not_check: passed, trigger: "体彩1129最新主胜OO-EPC53.26%，平博177为47.75%，冻结横截面差5.51个百分点", effect: "体彩与平博均从初盘下修主胜概率，位移近似；没有临盘亚盘反抽或盘口退至平手证据，故不套逆向剪刀差掩护出货定性"}

    data_ref:
      ontology_version: ontology_v7
      evo_task_id: "task_d1c94d84e3314df49ae07a417a9ce25f"
      seven_tables_zero_truncation: true
      constraints_checked: [constraint_seven_tables_only, constraint_no_fabrication, constraint_team_info_shape, constraint_team_info_completeness, con_seven_tables_zero_limit, constraint_euro_cids, constraint_cross_market_cid_mapping, con_sporttery_pinnacle_crosscheck, constraint_odds_devig_before_compare, constraint_ah_ou_mainline_disambiguation, constraint_handicap_water_grounding, con_ah_open_to_close_full_chain, constraint_handicap_movement_direction, con_three_market_mandatory_join, constraint_timestamp_order, constraint_static_vs_movement_scope, constraint_movement_no_limit_and_source_dedup, constraint_anti_injury_falsification, constraint_movement_time_window_split, constraint_commercial_vs_sharp_anchor]
      constraints_total: 20
      constraints_failed: []
      constraints_source: resolve
      resolve_truncated: false
      truncated_events: []
      events_count: 13
      semantic_calls_count: 3
      roster_target: "欧指21家；亚盘7槽；大小球7槽"
      resolved_count: "欧指21/21；大小球7/7；亚盘6家有报价，CID48槽位来源无报价、valid_empty，不参与方向票"
      euro_coverage: "FULL 21/21，无缺项"
      db_path: "data/2026-11-14/2996550.db"
      db_sha256: "e92250fbf8537ad3fc3bf238bbc67e5513203516df00396c9f4d6dbb464b4239"
      odds_cutoff: "2026-11-14 14:33:12；后续来源观测不回填赔率"
      devig: "OO-EPC，devig_oo_epc_batch单次覆盖21家"
      coverage: "七表九维完整核销；欧指21/21，大小球7/7，亚盘6家报价+1个来源无报价槽"
      coverage_manifest:
        - dimension: "1 赛事身份、阵容与伤停"
          table: "球队基本情况（比赛信息/阵容/伤停）"
          scope: "matchId=2996550；三种数据类型"
          expected_rows: "比赛信息1、伤停3、阵容0"
          observed_rows: "比赛信息1、伤停3、阵容0"
          state: present
          event_id: w2996550_identity_v1
          count_event_id: w2996550_counts_compact_v1
          result: "ok；truncated=false"
          empty_reason: "parent009_lineup_empty_source：后续来源四数组均为空；仅证明该来源本次未提供名单，非官方确认、非14:33前历史证明"
        - {dimension: "2 欧指21家初即基准", table: 欧指, scope: "全21个法定Euro CID", expected_rows: 21, observed_rows: 21, state: present, event_id: w2996550_euro_static_v1, count_event_id: w2996550_counts_compact_v1, result: "ok；truncated=false；CID齐全"}
        - {dimension: "3 亚盘主表", table: 亚盘, scope: "CID1/3/8/12/42/47/48七槽", expected_rows: "7个槽位", observed_rows: "6条报价+CID48来源空项", state: present, event_id: w2996550_ah_ou_static_v1, count_event_id: w2996550_counts_compact_v1, result: "ok；truncated=false；CID48不作方向票", empty_reason: "parent009_hkjc_no_quote_source：比赛身份一致的实时页面在指数变化处显示没有数据；不等同马会官方确认未开盘"}
        - {dimension: "4 大小球主表", table: 大小球, scope: "七家亚洲CID", expected_rows: 7, observed_rows: 7, state: present, event_id: w2996550_ah_ou_static_v1, count_event_id: w2996550_counts_compact_v1, result: "ok；truncated=false"}
        - dimension: "5 欧指全时序"
          table: 欧指变盘
          scope: "21家；来源1x2d.js；早于开球且截至14:33:12"
          expected_rows: 153
          observed_rows: 153
          state: present
          event_id: w2996550_euro_trajectory_v1
          count_event_id: w2996550_counts_compact_v1
          result: "ok；truncated=false；覆盖三端极值、时间锚点及窗口计数"
        - {dimension: "6 亚盘全链", table: 亚盘变盘, scope: "六家有报价CID1/3/8/12/42/47；状态非滚球；全量时间序", expected_rows: 91, observed_rows: 91, state: present, event_id: w2996550_ah_full_v1, count_event_id: w2996550_counts_compact_v1, result: "ok；truncated=false；CID48为来源无报价valid_empty"}
        - {dimension: "7 大小球全链", table: 大小球变盘, scope: "七家CID；机构互斥分片完整读取", expected_rows: 142, observed_rows: 142, state: present, event_id: [w2996550_ou_full_other_v1, w2996550_ou_full_8_v1], count_event_id: w2996550_counts_compact_v1, result: "两片均ok；truncated=false；合计相符"}
        - {dimension: "8 亚盘四时点", table: 亚盘变盘, scope: "六家有报价完整时序；区分早中盘与T-6h", expected_rows: 6, observed_rows: 6, state: present, event_id: w2996550_fourpoints_v1, count_event_id: w2996550_counts_compact_v1, result: "ok；truncated=false；未到临盘6h，不造导数", empty_reason: "CID48参见来源无报价凭证，不补四时点"}
        - {dimension: "9 大小球四时点", table: 大小球变盘, scope: "七家CID；早中盘与T-6h窗口", expected_rows: 7, observed_rows: 7, state: present, event_id: w2996550_fourpoints_v1, count_event_id: w2996550_counts_compact_v1, result: "ok；truncated=false；当前未到临盘6h"}
      task_completion:
        status: completed
        final_answer:
          identity: {matchId: "2996550", homeTeam: "瓦尔韦克", awayTeam: "邓伯什", kickoffTime: "2026-11-15 03:00"}
          probabilities: {home: 0.477547, draw: 0.230427, away: 0.292026, devig_method: "devig_oo_epc_batch", source: "平博CID177冻结最新盘OO-EPC；市场基准，不是独立校准预测器"}
          verdict: {primary: "胜", secondary: "负", AH: "客队受让 +0.5（低信心保护方向）", OU: "首选小 3.5；次选小 3.25", confidence: "低"}
          evidence: [w2996550_count_scope_v1, w2996550_identity_v1, w2996550_euro_static_v1, w2996550_ah_ou_static_v1, w2996550_ah_full_v1, w2996550_ou_full_other_v1, w2996550_ou_full_8_v1, w2996550_counts_compact_v1, w2996550_euro_trajectory_v1, w2996550_empty_bounds_v1, w2996550_fourpoints_v1, w2996550_crossmarket_calibration_v1, w2996550_resume_identity_boundary_v1, parent009_hkjc_no_quote_source, parent009_lineup_empty_source]
          coverage:
            asian_handicap_roster: "6家有报价/7槽；CID48本次来源无报价，valid_empty，不参与方向票"
            constraints_checked: [constraint_seven_tables_only, constraint_no_fabrication, constraint_team_info_shape, constraint_team_info_completeness, con_seven_tables_zero_limit, constraint_euro_cids, constraint_cross_market_cid_mapping, con_sporttery_pinnacle_crosscheck, constraint_odds_devig_before_compare, constraint_ah_ou_mainline_disambiguation, constraint_handicap_water_grounding, con_ah_open_to_close_full_chain, constraint_handicap_movement_direction, con_three_market_mandatory_join, constraint_timestamp_order, constraint_static_vs_movement_scope, constraint_movement_no_limit_and_source_dedup, constraint_anti_injury_falsification, constraint_movement_time_window_split, constraint_commercial_vs_sharp_anchor]
            constraints_failed: []
            constraints_source: resolve
            constraints_total: 20
            euro_coverage: "FULL 21/21"
            events_count: 13
            lineup: "数据库0行；后续来源四列表为空，非官方确认、非冻结前历史名单证明"
            odds_cutoff: "2026-11-14 14:33:12；后续来源观察未回填赔率"
            resolve_truncated: false
            semantic_calls_count: 3
            seven_table_zero_truncation: true
            truncated_events: []
          source: {db_path: "data/2026-11-14/2996550.db", db_sha256: "e92250fbf8537ad3fc3bf238bbc67e5513203516df00396c9f4d6dbb464b4239", odds_cutoff: "2026-11-14 14:33:12", ontology_version: "ontology_v7", task_id: "task_d1c94d84e3314df49ae07a417a9ce25f"}
      worker_receipt:
        matchId: "2996550"
        batch_id: "2026-11-14_1430_reanalysis_2996550"
        attempt: 0
        task_id: "task_d1c94d84e3314df49ae07a417a9ce25f"
        db_path: "data/2026-11-14/2996550.db"
        db_sha256: "e92250fbf8537ad3fc3bf238bbc67e5513203516df00396c9f4d6dbb464b4239"
        ontology_version: ontology_v7
        state: completed
        phase: 交接
        last_success: "2026-11-14 16:19，原Task身份、冻结时点与六家亚盘报价/一槽来源无报价核销已复核；十步分析与裁决完成"
        last_tool: "w2996550_resume_identity_boundary_v1：status=ok、truncated=false；官方finish回执task_status=completed"
        error_class: none
        error_detail: "无；补充来源仅用于核销空项，不改变冻结赔率"
        heartbeat: unknown
        coverage_state: present
        retry_count: 0
        disposition: 已封存
      research:
        paper_application: paper-application-v2
        analysis_version: "2996550+2026-11-14 16:19"
        odds_companies_time: "欧指、亚盘、大小球仅使用不晚于2026-11-14 14:33:12的Task绑定数据库数据；全市场没有T-6h窗口行"
        injury_source: "球队基本情况伤停3条；名单来源补证发生在冻结时点后，不据此断言官方名单状态"
      parent_attestation: "官方finish回执返回task_status=completed；任务固定数据源、ontology_v7、身份、裁决和源SHA256一致。parent009_hkjc_no_quote_source与parent009_lineup_empty_source只核销合法空项，不改变冻结赔率。13个接受Evo查询均status=ok且truncated=false；不把来源空项算作报价方向票。"
    decision:
      context:
        injury_verification: "数据库伤停3条：主队佐格德拉格（2号，右后卫，未知损伤）；客队阿克曼（15号，中卫，未知损伤）及I·布马萨乌迪（40号，左边锋，被征召到国家队）。阵容数据库0行；补充来源四名单数组为空，但不是官方确认或冻结前名单证明。"
        motivation: "工单仅提供赛前冻结证据；无可用战意、排名或近期战绩，不作推断。"
        not_collected: "近期战绩、排名、技术统计、交锋与赛程密度按设计不采集；不联网补入。"
      primary: 胜
      secondary: 负
      AH: "客队受让+0.5（低信心保护方向）"
      OU: "首选小3.5；次选小3.25"
      three_dimensions:
        winner: "首选主胜、次选客胜。主胜仍是平博与21家欧指市场中最高单项，且五家亚盘报价保留主让半球；但主胜升赔、平博概率下移及亚盘多家高主水令优势有限，客胜比平局更有市场支撑，故客胜作对冲。"
        margin: "让球方向不追主让半球；低信心保护客队+0.5。六家有报价机构中五家维持主让半球但当前上盘水偏高，易胜博单家退至平/半低主水，市场未形成一致的主队强保护。"
        total_goals: "首选小3.5，次选小3.25。多数3.5报价小球水较低；澳彩降至3/3.5是反证。"
      probabilities: {home: 0.477547, draw: 0.230427, away: 0.292026, source: "平博CID177冻结最新盘的OO-EPC，devig_oo_epc_batch；市场先验，不是单独预测器"}
      confidence: 低
    ten_steps:
      - step: 1
        name: 亚盘
        answer: "[W1][W2][W7] 初盘骨架为均势至中盘的主让半球(-0.5)，不是深盘。七槽逐项交代：澳彩CID1主让0.5，最新主/客水0.98/0.80，描述为对侧水位压低、偏保护受让端；皇冠CID3主让0.5，1.06/0.82，类似偏保护受让端；Bet365 CID8主让0.5，1.00/0.80，类似偏保护受让端；易胜博CID12退至主让0/0.5，0.78/1.10，单家偏保护主队、与其余报价反向；188Bet CID42主让0.5，0.99/0.78，偏保护受让端；平博CID47主让0.5，1.03/0.82，偏保护受让端；香港马会CID48本次来源无报价，valid_empty，不计方向票。以上是赔率结构标签，不是资金/注额观测。按平博OO-EPC主胜47.75%作七级盘位参照约为平半档，实盘多数半球，结构上深约0.25档；但平博半球双边价格折算主胜47.27%，与欧指基准接近，故不把这半档差机械判成弃守。"
        evidence: "亚盘静态w2996550_ah_ou_static_v1；全链w2996550_ah_full_v1；计数w2996550_counts_compact_v1；四时点w2996550_fourpoints_v1；欧亚校准w2996550_crossmarket_calibration_v1。平博t0为2026-11-08 03:42，主让0.5@0.90/0.87；最新2026-11-14 12:16为0.5@1.03/0.82。"
      - step: 2
        name: 欧指
        answer: "[W2] 21家初即覆盖完整。平博初盘1.90/4.03/3.34，冻结最新2.03/4.02/3.23；OO-EPC胜平负由50.51/22.14/27.36%变为47.75/23.04/29.20%，位移-2.75/+0.91/+1.85个百分点。主胜仍为单项最高，客胜端在锐度锚及多家商业报价中受压。皇冠最新2.05/3.95/2.77，澳彩1.98/3.85/2.78；与平博对照，商业报价对客胜更积极压低，但这只是报价分歧，不是已观测筹码。体彩1129最新OO-EPC主胜53.26%，比平博高5.51个百分点；初盘差约5.59个百分点，且两边主胜位移接近，不能据此称差距扩大或形成单边诱买。"
        evidence: "w2996550_euro_static_v1为21/21零截断；w2996550_euro_trajectory_v1覆盖153条物理变盘记录及21家聚合极值；devig_oo_epc_batch单次结果count=21，errors=[]。"
      - step: 3
        name: 大小球
        answer: "[W2] 开盘主线为3.5。当前平博仍3.5，大/小水0.98/0.85；皇冠1.00/0.86，Bet365 0.91/0.80，易胜博1.06/0.79，188Bet 0.94/0.81，均显示3.5线小球水较低；香港马会48为3.5、0.81/0.89，本次报价偏大球一侧。澳彩下调至3/3.5，大球0.73/小球0.99，显示该较低盘口的大球一侧受保护。七家时间序列共142行；Bet365有91行围绕3.5反复调整水位，未改变主线。整体偏小3.5，澳彩降线为关键反证。"
        evidence: "静态w2996550_ah_ou_static_v1；流水分片w2996550_ou_full_other_v1、w2996550_ou_full_8_v1；四时点w2996550_fourpoints_v1；均status=ok、truncated=false。"
      - step: 4
        name: 泊松
        answer: "不做泊松。"
        evidence: "用户决策：暂停泊松，容易被庄家反向利用。"
      - step: 5
        name: 基本面
        answer: "只确认荷乙瓦尔韦克主场对邓伯什，开球2026-11-15 03:00、销售日2026-11-14；其余实力、名次、战意和近期表现没有可用证据，不补写。"
        evidence: "w2996550_identity_v1与w2996550_resume_identity_boundary_v1均原生ok、truncated=false，身份一致。"
      - step: 6
        name: 伤停
        answer: "[W4] [阵容未发布: 0行（球队基本情况阵容子类）；补充来源四个名单数组为空，非官方确认，待开球前30-45m复核]。数据库伤停3条：主队佐格德拉格（2号，右后卫，未知损伤）；客队阿克曼（15号，中卫，未知损伤）、I·布马萨乌迪（40号，左边锋，被征召到国家队）。定性为【伤停未核实/阵容未核实】；没有首发名单，不能推断全主力或伤停核心度，也不按人头扣减球队强弱。赔率显示的主胜升赔与让球水位已单独列入盘赔判断，不能归因于伤停。"
        evidence: "伤停及阵容类型由w2996550_identity_v1查至零截断；parent009_lineup_empty_source为冻结时点后来源观测，只证明四数组此次为空。伤停与欧指/亚盘时序分别对照w2996550_euro_trajectory_v1、w2996550_ah_full_v1。"
      - step: 7
        name: "合理性"
        answer: "[W3][W6] 欧指—亚盘：平博1X2主胜47.75%，亚盘半球价格折算主胜47.27%，差约-0.48个百分点，概率价格大致吻合；按线级参照则实盘较约平半折合深0.25档，五家半球盘的高主水与单家易胜博退档构成风险。亚盘—大小球：多数主让半球维持而3.5小球水偏低，整体倾向主队小胜/受让端有韧性，未形成强穿盘共振。欧指—大小球：主胜仍第一但下移，3.5多数偏小；可容纳主胜但不支持高信心大胜。三组均不是绝对矛盾，主要冲突是欧洲胜负赔率对客队改善与多数亚盘保持主让半球并存。Levitt净赔付视角提醒：没有注额账本，只能把做市意图称为假设；Constantinou折算防止把半档结构差直接误报为弃守。无具体成交量，Tversky/Gilovich热度及热手不能从报价替代。"
        evidence: "欧亚校准w2996550_crossmarket_calibration_v1；Pin OO-EPC与21家报价w2996550_euro_static_v1、devig批次；七家大小球静态及全链为w2996550_ah_ou_static_v1和w2996550_ou_full_other_v1/w2996550_ou_full_8_v1。"
      - step: 8
        name: "变动"
        answer: "[W2] 初盘至当前：平博主胜从1.90定格2.03，早期曾到1.74；没有后续T-6h区间可用于计算临盘回撤率。多数亚洲主让半球报价由开盘主水约0.86-0.90走至当前约0.98-1.06（易胜博单家退至平/半且主水0.78）；大小球主线多数维持3.5，澳彩降至3/3.5，Bet365以水位来回摆动为主。当前宿主时间约16:19，开球前六小时窗口起于21:00；截至14:33:12没有该窗口报价。因此，初判“主队微优但不稳”尚未被晚盘强化或证伪，绝不把当前最新称为终盘。"
        evidence: "全市场窗口核对w2996550_euro_trajectory_v1及w2996550_fourpoints_v1；四时点输出明确标注“未到临盘6h”。"
      - step: 9
        name: "关键点/三端"
        answer: "[W3][W4] 胜：主胜仍是平博及21家欧指最高单项，且五家有报价亚盘维持主让半球；反证为主胜去水下移、半球高主水和易胜博单家退档。平：小球3.5与主胜优势收窄提供平局空间，但平博平局23.04%低于客胜29.20%，平赔没有足够同步压低的设防证据，故不列入双选；仍保留为主要漏选风险。负：平博客胜概率较初盘上升1.85个百分点，多家商业公司压低客胜赔率，且亚洲多数报价压低受让侧水位；对主让半球构成对冲，故列次选而非首选。首选落点：【胜】；次选落点：【负】。关键点：①主胜概率仍居首但优势不宽；②客胜端是更强的反向对冲，尤其不能把商业/体彩与锐度锚的横截面差误解为注额。疑点：无阵容证据且缺临盘六小时数据。矛盾：主队仍受让球门槛支持，但赔率趋势未同步增强。"
        evidence: "Pin OO-EPC概率及位移来自devig_oo_epc_batch；21家静态欧指w2996550_euro_static_v1；六家亚盘全链w2996550_ah_full_v1；主客盘口校准w2996550_crossmarket_calibration_v1。"
      - step: 10
        name: "风险"
        answer: "风险与六问：①看到的是冻结于14:33:12的三盘报价，所有数据仍早于开球，且无T-6h样本；②可能看错的是欧指主胜升赔仅为跨时段价格平衡，未必代表优势流失；F1反证为平博OO-EPC主胜回升至半球盘公平线附近或以上（50%），且多数仍报价的主流亚盘在主让半球将主水压回低水区间(<=0.88)，则客队+0.5保护判断需重审；③弱端为平局，因平博去水概率低于客胜且未见足以压低平赔的多公司同步证据，但小球信号仍令平局不能忽略；④核心不确定是主胜与客胜报价趋势分歧、阵容来源空和未到临盘；⑤若后续源仍无名单或市场方向打架，应停止加信心，不补常识；⑥若临盘多数机构将总进球主线抬至3.75或以上并对大球给出低水(<=0.88)，则小3.5判断被实质反证，应撤回或重审。假设破产回看：若最终双选失手，可能是主胜优势并未如冻结赔率下移所暗示地减弱，而客队改善只是返还率与商业定价调整；小球也可能被澳彩降至3/3.5的进球侧支持推翻。"
        evidence: "风险阈值来自已读取的亚盘水位五档及T-6h时序契约；后续是否触发只可由新鲜Evo数据确认，本次未调用未来报价。"
    mechanism:
      graph_genes: "[skills_deep_analysis_wiki_concepts_02_odds_timeseries_dynamics_concept, skills_deep_analysis_wiki_concepts_03_asian_handicap_and_euro_mapping_concept]；演绎链：冻结时序区分早中盘与临盘→用OO-EPC统一比较不同返还率→以实际让球盘位和双边水核对欧指主胜概率→将来源无报价槽隔离出方向票→因亚盘高水、赔率向客队移动且阵容/临盘证据未到，降低置信并作客队保护。"
      contract_card:
        selection_and_exclusion: "首选胜、次选负；让球保护客队+0.5。胜仍是平博OO-EPC最高单项且多数亚盘维持主让半球；客胜去水概率高于平局且多家欧指报价向客胜缩短，故以客胜为次选。平局不入双选：其平博概率23.04%低于客胜29.20%，且冻结证据未见多家一致压平；但3.5小球倾向使平局仍是重要反证风险。不是把平局概率归零。"
        key_decision: "低信心选择主胜为概率首项，客胜对冲；亚盘不追主让半球，取客队+0.5保护；总进球首选小3.5、次选小3.25。"
        bookmaker_hypothesis: "假设：尖锐锚仍将主队定为单项最大概率，但将主胜评估下修；多数亚洲报价通过维持半球而给出高主水，同时压低受让侧水位以控制客队方向赔付风险。商业欧指及体彩的主队去水水平高于平博，但各自初盘差距已存在，当前位移没有显示剪刀差进一步扩大。此假设不代表看见注额或真实筹码。"
        competing_explanation: "竞争解释：主胜赔率走高可能是早期极值后的去泡沫/报价再平衡，主让半球未普遍退档且静态概率价格近似匹配，优势方仍可能兑现；若临盘主水回落或阵容利好确认，客队保护结论会减弱。"
        net_payout_logic: "无注额账本，只能按报价假设：主胜仍是市场单项最高端，庄家同时面对该端概率与赔率变化；当前半球高主水、受让侧压水以及客胜欧指下压让赔付风险不能由单一主胜低价判断。"
        evo_block: "resolve返回的20项适用severity=block约束均逐项对质，无违背；包括七表只读与零截断、身份与基本情况子类型完整性、机构CID体系、去水前置、主副盘区分、亚盘方向/水位、欧亚大小球联合、物理时间升序、变盘无盲LIMIT、伤停需与盘赔并列、临盘窗口切分及商业庄/平博对照。六家报价完整提取；CID48有主会话登记的本次来源无报价凭证，不等同马会官方确认未开盘，不参与方向票。"
        derivation_chain: "四流派对质（平博锐度锚/商业零售/港澳哨兵/交易所与本土体彩隔离）→主胜赔率上行与客胜改善，但主让半球多数留档且高主水→总进球3.5多数小球水偏低、澳彩独自降线→主队仍是最高概率端、客胜是更强反向覆盖，落主胜/客胜双选并压低信心。"
        key_points: ["平博主胜OO-EPC 47.75%仍最高，但较初盘下降2.75个百分点；冻结时点未进入T-6h。", "当前六家亚盘报价中五家仍主让半球，报价的主水多在0.98以上；易胜博单家平/半低主水，市场并非单向。", "小3.5有多数机构报价支持，但澳彩3/3.5大球低水构成反证。"]
        doubts: ["体彩/香港马会/商业零售与平博的主胜横截面概率差异较大，不能观察真实注额。", "来源未提供阵容名单；后续首发变化可能改变价格。", "当前尚未进入开球前六小时，临盘流向未知。"]
        contradictions: ["欧洲去水仍以主胜最高，但概率下移、客胜端改善；亚盘留主让半球，同时上盘水偏高。", "大球线维持较高的3.5，但多数现价偏小；澳彩移至3/3.5。"]
        risks: ["冻结赔率之后的临盘可能重估主胜、客胜或总进球，当前判断不代表终盘。", "阵容来源空，不可据此确认伤停严重度或首发框架。", "受让槽CID48无报价，不得将其算作受让方向支持票或反对票。"]
    falsifiers:
      - id: "F1"
        statement: "半球盘对主队的防守增强，客队+0.5保护逻辑削弱。"
        metric: "平博177 OO-EPC主胜概率；有报价主让半球机构的主水。"
        trigger: "后续冻结前复核时平博主胜OO-EPC达到或超过50%，且多数有报价主让半球机构主水回到<=0.88。"
        deadline: "开球前，且仅使用该时点前已可用的Evo赔率。"
        source: "Evo最新欧指/亚盘静态与变盘表；不得使用赛果。"
      - id: "F2"
        statement: "小3.5总进球判断被市场重新定价反证。"
        metric: "大小球主线与大球水位。"
        trigger: "临盘主流机构中至少5个有效报价将主线升至3.75或以上，且大球水位<=0.88。"
        deadline: "开球前，且不得把该未来观察写回本次14:33:12冻结证据。"
        source: "Evo大小球静态与变盘表；来源无报价机构不计入分子或分母。"
    premortem:
      failed_because: "如果这场最终判断失手，可能是主胜赔率上行并未代表主队真实概率继续下修，且客胜改善没有转化成比赛优势；同时澳彩降至3/3.5的大球低水可能比其他机构3.5线的小球低水更早反映真实进球空间。"
```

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
