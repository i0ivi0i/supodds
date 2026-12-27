---
name: deep-analysis
description: "深度分析技能：通过 EvoOntology 只读看数，按 10 步完成胜平负、让球与大小球推演，写【图谱认知基因】与【四维认知契约卡】，分片直写 cards/{matchId}.yaml 并回传紧凑指针回执。用于「深度分析」「分析这场比赛」「详细看看」或赛程索引与进货之后。不抓取、不落库、不写共享总卷宗 meta.md、不排版交付表。"
metadata: { "emoji": "📊" }
---
# 深度分析（deep-analysis · Stage 2 Worker 总手册）

> **分析入口**：阶段 2 Worker（`N<=2` 直推、`N>=3` 子代理）入口；公式、条件、战法按工位 3 读 Wiki 正文，入口摘要不替代。**7 条生产 SQL 唯一归属 [01-看数与物理基准.md](references/01-看数与物理基准.md)**，**`card_version: 3` YAML Schema 与 `pack_card.py` 单源 JSON 契约唯一归属 [03-裁决与交接.md](references/03-裁决与交接.md)**，`02-三盘定价.md` 按题查；禁读 `mcp/*/*.json`、`pack_card.py`、`recommendation/SKILL.md`。**禁触碰共享总卷宗 `meta.md`（或历史旧日 `journal.md`）或提前 `finish_ontology_task`。Worker 仅接本场工单，按指定路径与唯一通道交付。首次业务调用前按工单核对本角色能力，缺失或未知即回报具体缺口。路径绑定无效即回 `input_error`，不试读其他目录。第10步定稿后分片写入、打包并交接原始回执，禁刷整卡；单场预算 $\le 25$（常规 `18~23`；`wiki_scan.matched >= 3` 多树冲突局放宽至 $\le 28$），证据不足须补齐并说明超预算**。

## 运行指挥台

| 状态 | 动作与过门条件 | 失败动作 |
|---|---|---|
| **1. 接单** | 核对 `work_order`、主客队名、`kickoffTime`、证据时点与 M1 绑定 `evo_task_id` | 身份不符/缺 `evo_task_id` → 停线退回主会话 |
| **2. 看数** | 静默批查：1次 `browse_semantics` + 同轮并发 3 批 `resolve_ontology_task` (`skipped≡[]`) → **单轮并发批查 Query `#1..#7`**（按 [01 §1.4](references/01-看数与物理基准.md#14-七条生产规范-sqlwindow-压缩版单轮并发批查零截断零冗余) 渲染执行，`truncated=false`）→ 同轮并发 `devig_oo_epc_batch`(8核) + Graphify 1次合并探针 + 读取 `wiki/index.md` | 七表缺行无来源凭证、BLOCKED (`<18`或核心4家缺1)、时序断裂 → 停线 |
| **3. 推演** | 扫 `wiki/index.md#三` → 按工位 3 的渐进阅读与使用核对完成 10 步 (`W1-W7`，泊松固定暂停) | 矛盾未对质或证据不足 → 补证；仍不足 → 停线 |
| **4. 落槌** | 过落槌六问与前后台自洽校验。新赛前卡按 [03 §3.2.1](references/03-裁决与交接.md#321-赛前首选裁决与交接) 核验正式仲裁返回与主次选一致 | 五/六问答不清或自相矛盾 → 停线，不交付 |
| **5. 交接** | 按 [03 §3.3](references/03-裁决与交接.md) 分片直写、打包并一次转发四字段回执，禁回传整卡 | 由主会话按 `03/04` 验签、调 `finish_ontology_task(completed)`、将卡内 `state` 与 `task_completion` 翻转为 `completed`/`finish_ontology_task` 并追加 `meta.md` 的 `## 深度分析索引` |

**严禁红线**：不得脑补/外搜赔率、不得读人类简报 `{matchId}.md`、不得使用 `jq` / `PRAGMA` / 平铺 `LIMIT` / 冗余独立 `SELECT COUNT(*)`、不得用 Shell 裸读 `.evoontology/tasks|trajectories/*.json`、不得跳过 M1 Task 自建环境、**途中不发聊天心跳，终态遵从单场工单**、不得向用户刷屏播报“SQL 打卡口号”。

---

## 工位 1：接单四问与时点边界

1. **身份核对**：M1 探针 `比赛ID`/主客队与 `work_order`（含 `matchId/league/kickoffTime/homeTeam/awayTeam/lotteryNumber/sporttery_goal_line/status/db_path/db_sha256/ontology_version/evo_task_id/evidence_cutoff_at/method_notes/prior_contract_card`）逐字一致；`sporttery_goal_line`（`±N` 或显式 `[未开盘]`）为派单必填项，漏传即退回补齐，禁因漏传静默回退外围亚盘。
2. **七表可见**：`球队基本情况`、`欧指`、`欧指变盘`、`亚盘`、`亚盘变盘`、`大小球`、`大小球变盘` 在绑定 Task 内可读。
3. **取数与一次绑定核对**：按 [M1工位](../post-review/references/03-巡检与Evo环境.md) 区分新资料重推与历史测试（普通重新分析尽量用新抓资料，不因旧卡已完结而跳过）；Worker 沿用 M1 签发回执在首条查询前执行一次绑定核对，使用本批阶段、快照与截止，不另定截止或自动沿用旧卡。途中开球按原证据完成，标开球后发布，不计赛前成绩。

---

## 工位 2：看数（Active Access 静默视网膜）

### 2.1 语义接地、内联 MCP 签名与做市商核销（严禁读 `mcp/*/*.json` Schema）

- **9 个 MCP 工具内联精确签名（服务、工具名与业务入参如下；使用宿主原生入口或标准 `tools/call`。`call_mcp_tool` 及下列 `ServerName`/`ToolName`/`Arguments` 外层参数名仅为宿主示例，不是必需接口；宿主服务别名须有目录或调用定义证明同一服务归属。文件读写使用宿主获准的 UTF-8 能力。严禁查看 `mcp/*/*.json`，严禁裸读 `data/conformal_calibration.jsonl` 或 `data/bayesian_tracker.jsonl` 全文（但通过下方 `supodds-mcp` 工具按 `cutoff_time` 因果截断调用是法定只读算力入口，隔离盲测与正式推演均须照常调用，不属禁读 `data/`）**：
  1. `ServerName="evo-semantic"`, `ToolName="browse_semantics"`, `Arguments={"workspace": "{CURRENT_WORKSPACE}/.evoontology", "query": "比赛 机构 欧指 亚盘 大小球 变盘 伤停 阵容", "version": "{ontology_version}", "limit": 6}`
  2. `ServerName="evo-semantic"`, `ToolName="resolve_ontology_task"`, `Arguments={"workspace": "{CURRENT_WORKSPACE}/.evoontology", "task_id": "{evo_task_id}", "mentions": ["<=5个概念"]}`
  3. `ServerName="evo-semantic"`, `ToolName="execute_ontology_query"`, `Arguments={"workspace": "{CURRENT_WORKSPACE}/.evoontology", "task_id": "{evo_task_id}", "event_id": "q1_{matchId}", "query": "SELECT ..."}`
  4. `ServerName="supodds-mcp"`, `ToolName="devig_oo_epc_batch"`, `Arguments={"items": [{"cid": 177, "open": [h,d,a], "latest": [h,d,a]}]}`（传 8 家核心非体彩，最多 16 条）
  5. `ServerName="supodds-mcp"`, `ToolName="conformal_predict_1x2"`, `Arguments={"probs": [p_h, p_d, p_a], "cutoff_time": "{evidence_cutoff_at}", "alpha": 0.20, "ledger_path": "{当前项目绝对路径}/data/conformal_calibration.jsonl", "market_features": {...}, "residual_state_path": "{当前项目绝对路径}/data/residual_model_state.json"}`（可选传 `market_features` 与 `residual_state_path` 同返 VA 与跨市场三盘残差诊断，键表与仲裁见 [03 §3.2](references/03-裁决与交接.md#32-announce-两段官方-schema唯一字段定义源)）
  6. `ServerName="graphify"`, `ToolName="query_graph"`, `Arguments={"project_path": "{当前项目绝对路径}", "question": "...", "mode": "bfs", "depth": 2, "demote_docs": false, "token_budget": 1200}`
  7. `ServerName="supodds-mcp"`, `ToolName="bayesian_select_playbooks"`, `Arguments={"candidate_ids": ["playbooks/..."], "league": "{league}", "league_tier": "{来自初审步1 regime.league_tier}", "ah_tier_and_refund": "{来自初审步1 regime.ah_tier_and_refund}", "cutoff_time": "{evidence_cutoff_at}", "ledger_path": "{当前项目绝对路径}/data/bayesian_tracker.jsonl", "mode": "contextual_ts|advisory_lookup", "seed_key": "{matchId}", "wiki_root": "{当前项目绝对路径}/skills/deep-analysis/wiki", "candidate_directions": {...}, "market_probs": [p_h,p_d,p_a], "confidence": null, "high_conviction_eligible": null}`（`matched >= 3` 调 `mode="contextual_ts"`，感知前置时仅在 1–8 步物理封顶已确属 `LOW` 时填 `"LOW"/false`，否则传 `null` 并诚实退化为确定性 UCB 排序；`matched == 1..2` 与 `conformal_predict_1x2` 同轮并发调 `mode="advisory_lookup"`；`candidate_ids` **严格仅传 `playbooks/*.md`**，禁混 `H1–H9`/`features/*.md`，细则见 [03 §3.2](references/03-裁决与交接.md#32-announce-两段官方-schema唯一字段定义源)）
  8. `ServerName="supodds-mcp"`, `ToolName="infer_total_goals_tri_market"`, `Arguments={"euro_1x2": [h,d,a], "ah_line": -0.5, "ah_home_water": 0.97, "ah_away_water": 0.95, "ou_line": 2.5, "ou_over_water": 0.92, "ou_under_water": 0.96, "ah_verdict": "[-1] 让负"}`（**总进球三盘联合反演硬武器**：输入平博 177/47 实时三盘［缺盘或单家显著离群于皇冠/澳彩/365主流时改用多机构主流中位三盘］与定稿 `picks.ah`，`ah_line` 恒按**主队视角**带符号［主让为负如 `-2.5`，客让主受让为正如 `+1.25`］；直接产出无条件 8 档与 AH 条件贝叶斯后验 $P(T=k \mid \text{picks.ah})$，并将所选 `picks.total_goals` 对应的 `unconditional.all_pairs[picks.total_goals]` 作为 `market_baseline_prob` 写入 `decision.tri_goals` 供赛后 `portfolio:sporttery_goals` 贝叶斯追踪；严禁当独立泊松用于预测 1X2 胜平负）
  9. `ServerName="supodds-mcp"`, `ToolName="arbitrate_primary_1x2"`。新赛前卡按 [03 §3.2.1](references/03-裁决与交接.md#321-赛前首选裁决与交接) 传 11 项。保留宿主调用标识与原始返回，工具缺失或未核实即停封。
1. 复用 M1 `evo_task_id` 调用：**1 次 `browse_semantics`** ➔ **同轮并发 3 批 `resolve_ontology_task`（每批 `<= 4` 个 term，单批体积 `< 8 KB` 100% 内存直出，零 `output.txt` 溢出且 `skipped ≡ []`）**：固定用 `Batch 1: ["比赛","机构","阵容","伤停"]`、`Batch 2: ["欧指","亚盘","大小球","欧亚精确转换对标机位"]` 与 `Batch 3: ["变盘","Time Window Dynamics","Commercial Divergence"]`。**兜底截断防线**：仅当未来本体扩容偶发超过宿主持内存阈值并转存 `output.txt` 时，才允许执行 1 次有界读取 第 1–160 行 提取约束与 `skipped: []`，严禁通读底层样本！
2. 审视返回的 `mappings` 与全量 `severity: "block"` 约束（记入 `data_ref.constraints_checked`，`constraints_source: "resolve"`）。
3. **法定做市商名册（核销基准）**：
   - **欧指 21 家 CID**（`80澳彩, 545皇冠, 281Bet365, 90易胜博, 177平博, 432香港马会, 115威廉希尔, 82立博, 81伟德, 104Interwetten, 255Bwin, 110SNAI, 2必发, 474利记, 649沙巴, 800马拉松, 482必威, 386优胜客, 826PaddyPower, 16(10Bet), 1129中国体彩`）；核心 4 家 = `177, 281, 545, 80`。**覆盖门槛**：`21/21 = FULL`；`18-20/21 且不缺核心4家 = PARTIAL`（信心最高「中」、禁作串关核心）；`<18 或缺核心4家任一 = BLOCKED` 停线。
   - **亚盘/大小球 7 家 CID**（`1澳彩, 3皇冠, 8Bet365, 12易胜博, 42(188Bet), 47平博, 48香港马会`）。合法空槽凭阶段 1 凭证记 `valid_empty`，不编数、不投票；若缺凭证疑漏采，停本场退回 `match-scraper`。

### 2.2 七条生产规范 SQL（时点口径与索引）

> 在固定 `evo_task_id` 下使用全新 `event_id` **单轮并发批查 Query #1–#7**（七条只读 SQL 互无依赖，官方 `evo-semantic` stdio 循环自动串行落盘零竞态；单轮返回后再同轮并发 `devig_oo_epc_batch` + `query_graph` + 读取 `wiki/index.md`）；仅接受 `status=="ok"`（或经核验原始事件无误的 `already_recorded`）且 **`truncated==false`** 的完整结果（**7 条完整可读 SQL 唯一归属 [01-看数与物理基准.md §1.4](references/01-看数与物理基准.md#14-七条生产规范-sqlwindow-压缩版单轮并发批查零截断零冗余)**，工位 2 读取后按实参渲染执行）。

**时点凭证与一次绑定核对**：固定凭证由 [M1凭证](../post-review/references/03-巡检与Evo环境.md) 在 `ev_m1_probe` 统一验收一次（`snapshot_captured_at` 留存 M1 凭证，不再作为七查询模板参数）。Worker 在执行 Query #1 前按 M1 原回执核对一次所用值、任务与快照身份，仅将 `{evidence_cutoff_at}` 替换为带显式时区的 ISO-8601 时间；未替换 `{...}` 或错值直接在调用前退回，不另增工具调用，不另定截止或补造采集证明。源表无时区的时间按北京时间（+08:00）比较。

快照采集晚于信息截止、采集回执缺失或指纹不符时，不宣称严格合规历史盲测；经 M1 历史归档探针放行的归档隔离复测（`snapshot_captured_at: null`）照常完成七表取数与推演并如实标注。通过 `evo-semantic` 对预绑定 `task_id` 执行 `browse_semantics` / `resolve_ontology_task` / `execute_ontology_query` 属官方只读取证，服务端内部事件记录不构成业务文件写入；隔离复测仅禁读 `data/` 赛果文本/旧卡与修改仓库文件，无状态及严格按 `evidence_cutoff_at` 因果截断的只读 MCP 算力（`devig_oo_epc_batch` / `conformal_predict_1x2` / `bayesian_select_playbooks` / `arbitrate_primary_1x2` / `infer_total_goals_tri_market`）与只读图谱（`graphify`）绝不泄漏当场或未来赛果，任何隔离复测与实盘均照常必跑。新资料按 M1 分流重新签发；已知答案复演须标注。所有接单时间共用一个取价口径：仅用严格早于开球且不晚于信息截止的报价，亚盘、大小球同时排除滚球。

比赛状态仅用于调度和发布标注。推演不读取比分、比赛进程、赛果或滚球，不要求此类凭证。开球后采集的阵容、伤停缺赛前时点证明时不作方向依据。

覆盖率与去水只统计阶段及截止内三项正数报价齐备的机构；名册、七行骨架和 NULL 均不算实到。未覆盖的未来窗口记未观测，继续比较已有证据，不等待固定小时窗口。

**时间口径**：`最新已知t_latest` 是上述范围内的最后一笔可用报价。已开球仍按初盘至赛前末盘推演，交付注明开球后发布，不计赛前成绩。

**仅历史测试固定旧时点**：原快照、采集回执与指纹由 M1 验收，不把新抓阵容补进过去时点；仅有开球过滤或哈希不能证明盲测无污染。常规分析与重新分析按 M1 使用本批较新资料及其实际截止，`data_ref.odds_cutoff` 随本批凭证更新。

| 查询 | 目标表与作用域 | 返回行上限与降级规则（SQL 正文见 [01 §1.4](references/01-看数与物理基准.md#14-七条生产规范-sqlwindow-压缩版单轮并发批查零截断零冗余)） |
|---|---|---|
| **Query #1** | `球队基本情况`（比赛信息 / 伤停 / 阵容） | 常规 `< 100` 行；仅 `truncated=true` 时按 `数据类型` 拆 3 次读取 |
| **Query #2** | `欧指` $\bowtie$ `欧指变盘` (`1x2d.js`) 全周期合一视图 | 固定 $\le 21$ 行（含非体彩主低客高与方向聚合） |
| **Query #3** | `亚盘` + `亚盘变盘` 7 CID 外骨架 + 24h 同盘谷点 | 固定 `= 7` 行（含 `rebound_status` 与 `delta_w_late`） |
| **Query #4** | `大小球` + `大小球变盘` 7 CID 外骨架 + 24h 同盘谷点 | 固定 `= 7` 行（含 `rebound_status` 与 `delta_over_late`） |
| **Query #5** | `亚盘变盘` 7 CID 变盘关键帧全序列 | 常规 $\le 110$ 行；仅 `truncated=true` 时按 `IN (1,3,8,12)` 与 `IN (42,47,48)` 拆读 |
| **Query #6** | `大小球变盘` 7 CID 变盘关键帧全序列 | 常规 $\le 95$ 行；仅 `truncated=true` 时按 CID 拆读 |
| **Query #7** | `欧指变盘` 核心 5 家 (`2,80,177,281,545`) 五窗 M4 关键帧全序列 | 单家有效变盘 $\le 34$ 行无损直出、$> 34$ 行触发 M4，常规 $\le 85$ 行；仅 `truncated=true` 或 `interrupted` 时按 `IN (2,177)` 与 `IN (80,281,545)` 拆读 |

### 2.3 核心 8 家 `devig_oo_epc_batch`、共形预测校准与 Graphify 单次合并探针

1. **一次批量去水**。按 [看数与物理基准](references/01-看数与物理基准.md) 将同场 Evo 关键帧与八核有效报价交给 `devig_oo_epc_batch(items, snapshot)`。保留未舍入先验与原始 `market_features`。体彩只作独立对照，缺测项连同标志传递。
2. **1 次共形+残差校准（`mcp/supodds-mcp` `conformal_predict_1x2`）**：完成 §3.1 第 1–8 步物理盘口初审与 `wiki/index.md` 路由初筛后、**按 [03 §3.2.1](references/03-裁决与交接.md#321-赛前首选裁决与交接) 冻结最终 `evidence.order` 之前**，以平博 `results[cid=177].latest.unrounded_probs`（H/D/A，缺失时不得用共识顶替正式来源）、`cutoff_time="{evidence_cutoff_at}"`、`ledger_path="{当前项目绝对路径}/data/conformal_calibration.jsonl"` 及可选 `market_features`/`residual_state_path` 调用 1 次 `conformal_predict_1x2`，并**同轮并发** `bayesian_select_playbooks` 获取全部感知信号后再由大模型自主定序（预算控 `<= 25`/`matched>=3` `<= 28`；**严禁裸读 `.jsonl` 全文**；`insufficient_calibration` 或 `cold_bucket=true` 按 03 §3.2.1 显式退化）。
3. **1 次 Graphify 合并因果探针（`mcp/graphify` `query_graph`）**：将同盘型错题、当场盘口异动与伤停/洗盘反诱导合并为 **单场 1 次 `query_graph` 调用**（`depth=2, token_budget=1200`），严禁同场分拆 3 次重叠 BFS 查询浪费上下文；不可用时降级记录、不阻断。

---

## 工位 3：Wiki 稀疏激活门与 OKF v0.3 消费核对

> **三层稀疏激活门（融合 [OKF v0.3 §8](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/SPEC.md) 渐进披露与 [okf-consume §2/§5](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/skills/okf-consume/SKILL.md) 冲突检索）**：
> 1. **Layer 1 特征层（`features/`，按需 `<=1` 篇）**：仅当折算/盘型/调水或伤停因果有歧义时，按命中路由尾部特征链接按需读对应正文（折算首推 [欧亚折算正文](wiki/features/asian-handicap-euro-mapping.md) §2.2/§2.5，盲反/调水看 [做市商偏误](wiki/features/bookmaker-io-and-biases.md)，伤停重复计价看 [阵容贝叶斯](wiki/features/lineup-bayesian-dynamics.md)；仅有胜/平/负概率不足以定一球盘公允水，缺净胜球概率时不填公允水与残差，**也不据此证明设防；缺口只限制该项推断，不自动反选或否决整场**，其余仍按三端对质）；无上述歧义时静默。
> 2. **Layer 2 战法树（`playbooks/`，XGBoost 双树残差对质，自适应稀疏激活）**：读 `wiki/index.md` §三 10 路由后，**禁只看索引交卷、也禁全库乱翻**；常规局（`wiki_scan.matched == 1..2`）在**冻结最终 `evidence.order` 之前**与 `conformal_predict_1x2` **同轮并发**调用 `bayesian_select_playbooks(mode="advisory_lookup", candidate_directions=..., market_probs=..., wiki_root=...)`（零额外串行轮次，获取单向/双选分轨 `primary_feedback`、OKF 过滤与 `drift_alert_ids`，字段与联合仲裁见 [03 §3.2](references/03-裁决与交接.md#32-announce-两段官方-schema唯一字段定义源)），硬激活 **`1` 棵主战法树** + **`1` 棵对立/残差树**，连同 Layer 1 特征卡合读 `<= 3` 篇；多冲突局（`wiki_scan.matched >= 3`）**必须（非可选）**按工位 2.1 #7 在冻结 `order` 之前调用一次 `bayesian_select_playbooks`（`mode="contextual_ts"`，`seed_key="{matchId}"`，传 `wiki_root`/`candidate_directions`/`market_probs` 并严格使用 `evidence_cutoff_at` 因果历史；返回须含布尔键 `cold_bucket`，缺键提示重载 `supodds-mcp` MCP；**`candidate_ids` 严格仅传 `playbooks/*.md`** 并按主路由相关性由高到低排序，严禁传入 `H1–H9` 草稿或路由 10 `features/*.md`；若 `matched >= 3` 含路由 10 导致去重战法仅 2 棵，对这 2 棵调用并允许 `shadow_candidates: []` + 命中草稿即合法），**必须冻结写入 `wiki_scan` 全部 4 键**（`context_bucket`、`exploration_mode`、`residual_selected`、`shadow_candidates` 数组，并落盘 `drift_alert_ids` 与 `primary_feedback_applied`），由 `primary_seat` 任主树、优先采 `residual_seat` 任对立/残差挑战树并**先核 `not:`**（**贝叶斯软降权与同桶超额护栏 / Bandit Teeth**：① 漂移战法按连续 e-过程可靠性 `drift_weight = 2/(1+cusum_drift_e)` 软降权（非一刀切死封）：存在 `HEALTHY` 树时，`DRIFT_ALERT` 严禁篡位主树或在冲突中覆盖健康树；仅当全命中皆处漂移且无健康树时，允许按 `primary_soft_downweighted/residual_soft_downweighted` 软降权补位保留结构化参考（杜绝硬封禁致 `wiki_hits: []` 吃灰）；② 处于 `DRIFT_WATCH` 且同桶 `exploit_score < 0`、`posterior_mean_c < p_0c_anchor` 的弱势树与 `HEALTHY` 且同桶正超额（`exploit_score > 0`）树冲突时丧失一票否决权——当存在唯一 `HEALTHY` 正超额主树且 `VA` 反超时**严禁借边界条款一票踢掉健康树或由负超额 `DRIFT_WATCH` 树篡位 `primary`**，必须直面冲突由大模型综合裁决；仅在 `cold_bucket == true` 或无 `VA` 反超且具备硬跨盘铁证时方可退回物理护主。若 `not:` 证伪 `residual_seat`，顺位优先改采健康 `shadow_candidates`（无健康则软降权补位）并在 `competing_explanation`/`doubts` 写明舍弃原因；若 `primary_seat` 被真实物理反证推翻则以 `residual_seat` 补为主树、`shadow_candidates` 补为次席；`wiki_scan.residual_selected` 记实际采纳树），其余未采纳且能按 `index.md` 路由明确映射纯 1X2 单/双选（`主胜|平|客胜|主不败|客不败`）的战法候选（免强翻全文以守 `<= 4` 篇上限；`受让不败` 仅作纯亚盘 `|h|>=0.75` 提示）赛前冻结写入 `wiki_scan.shadow_candidates`，允许扩至合读 **`<= 4` 篇**（`1` 主树 + `<= 2` 对立/交叉战法树 + `<= 1` 特征卡），**禁拿 `bayesian_select_playbooks` 结论直接修改 OO-EPC 概率**。**`H1–H9` 纯影子观测契约（任意场次适用，不限 `matched`）**：凡当场纯倍率指纹命中 `wiki/index.md#四`（`wiki/drafts/H1.md–H9.md`）显式 1X2 验收型活跃草稿（`H1/H3/H4/H5/H6/H8/H9`）且具唯一 1X2 单/双选方向，直接追加 `{page: "H<k>", direction: "..."}` 至 `wiki_scan.shadow_candidates` 供 `sync_day_ledgers` 无偏累积 e-进程（纯影子收集，严禁传入 `candidate_ids` 或覆盖 `stable` 主/次席；`H2/H7` 为纯亚盘追踪不入此数组）。依 `okf-consume §2` 主动查同题冲突与 `not:/instead` 反证；两树冲突按 `okf-consume §5` 排序裁决（`stable > draft` $\to$ `human-reviewed > machine-confirmed > unverified` $\to$ 未过期 $\to$ 更新 `generated.at`）并写明取舍；仅全扫无适用或全被反证排除时写 `wiki_hits: []` 并记缺口（Gap），**禁造命中/历史记录**。
> 3. **Layer 3 评估层（`evaluation/`，离线训练层，赛前 `0` 读）**：推演态默认静默（0 Token）；仅归赛后 `post-review` 校准权重与规则审计。
>
> **信任、受证计算与封存抽核**：`status` 缺省 `stable`（`stable` 不代表公式验证或预测增益），**缺少可选信任元数据不拒读**；`draft/deprecated` 不作当前主据，`stale_after` 过期仅标复核不判假；同源证据不重复加票。受证计算仅绑参数、不改算式，未过 `attester` 不称 `attested`。`wiki_scan.matched` 记十路由命中；`wiki_hits` 仅列采纳项，须含 `role(primary|residual)`、`page`、`trigger`（机构/时点/证据）、`not_check`（实际否定证据，禁只写 `passed`）、`effect`（对推断的改变/限制）与信任状态，相反解释入 `competing_explanation`，**缺证入 `doubts/risks`**。主会话封存前仅抽核字段完整与无自相矛盾，**免重读 Wiki 全文**；**仅当缺字段、无依据、路径不存在或逻辑冲突时按需补读补算，仍不足则撤回该依据并修订原卡；知识明细只留原卡，不扩充 `final_answer` 或指针回执**。

### 3.1 `W1–W7` 智慧检查与 10 步逐项口径（`[W#]` 写在 `answer` 开头）

| 步骤 | 核心动作与正文导航（公式、条件与反证读取命中章节） | 对应 W 检查 |
|---|---|---|
| **1 亚盘** | 按 [盘口层级与实盘/错盘正文](wiki/features/handicap-tier-taxonomy.md) 定初盘骨架与 `regime`；按 Query #3/#5 时间升序对齐四时点（`t0`, `t_ext1`, `t_ext2`, `t_latest`）与 `delta_w_late`。折算先读 [欧亚定价与退本结构](wiki/features/asian-handicap-euro-mapping.md) §2.5（`0.0` 公允水以己方概率作分母），并核对 Query #3 `亚盘主低客高`、`谷点距最新h`；恢复门槛、强升诱买、深退吸筹分别按 [公允均衡](wiki/playbooks/multi-book-consensus-collapse.md)、[欧亚背离](wiki/playbooks/price-over-handicap.md)、[伪强陷阱](wiki/playbooks/false-favorite-trap.md) 命中章节核对，必要时沿 [三盘导航](references/02-三盘定价.md) 定位。空槽附凭证不投票，严禁取极端水位副盘 | `[W1]` 骨架/`[W2]` 四时点/`[W7]` 折合对实盘 |
| **2 欧指** | 按 `Query #2` 遍历 21 家流派（须并列核验全周期方向与 `非体彩近3h主胜/客胜方向`，严禁只用数日前初盘淹没近 3h 全网反转；并单独核查主流机构平赔异常降幅如单家降 $\ge 0.30$ 防被大球叙事淹没）并对照 `Query #7` 核心 5 家（2,80,177,281,545）五窗 M4 关键帧及 `devig_oo_epc_batch` `multi_book_consensus`（8 核均值、反抽水加权共识、`dispersion_pp` 与三流派位移，戒除平博单家一言堂——**平博仅作低抽水基准尺而非圣杯**，亚洲/杯赛/低流动性早盘须与澳彩/皇冠/马会/365/必发等跨流派多机构群交叉质询，平博单家背离多机构共振时严禁一言堂否决全网信号；`1129` 仅作偏见剪刀差雷达，禁混入决策均值），核对 `非体彩主低客高`；按 [OO-EPC §1.3](wiki/features/de-vigging-oo-epc.md) 区分两层价格发现领滞层级（领先池：平博 `177` + 有效必发 `2` + 同/退盘亚盘 vs 滞后池：零售商业欧指）与位移/RLM 核对；触发子型 A 标 `[⚡领先盘背离]` + `[🕒临盘纯倍率复核候选]`、触发子型 B 标 `[⚡尖锐-交易所背离]` + `[🚨临盘搏冷警戒]`，严禁因滞后商业欧指 `<60%` 抹杀领先盘信号 | `[W2]` 五阶段与极值位移 |
| **3 大小球** | 按 Query #4/#6 对齐四时点与 `delta_over_late`，结合让球与欧指读 [大小球背离](wiki/playbooks/ou-handicap-divergence.md)；假升盘、伤停诱导或深盘退让冲突时，沿 [九路由](wiki/index.md#三盘赔微元特征快速路由) 查对应战法及相反解释，以正文条件和本场证据比较三端 | `[W2]` 四时点与 `delta_over_late` |
| **4 泊松** | **2026-10-29 起暂停**：`answer` 固定写 `"不做泊松"`，`evidence` 写 `"用户决策：暂停泊松，容易被庄家反向利用"` | — |
| **5 基本面** | 仅用 Query #1 联赛/积分客观背景作 Tversky 小数定律 & Gilovich 热手审计（Mandadapu：平局召回整体偏弱；Ren & Susnjak 2022：均势高难局基本面权重失效、须以庄家盘赔主权接管） | — |
| **6 伤停** | 核对 22 人首发 + 主客伤停同屏并列（`0` 行写 `[阵容未发布: 0行；当前批次标记缺口，收到新阵容数据后可随时复核]`）；**强制按 Query #1 `伤停状态分组` 仅统计 `实质缺阵` 人数**（严禁将 `复出(非缺阵)`、`出战待定` 或 `长期非伤停(资格/回避)` 混算进缺阵总数，更禁拿伤停数洗白大小球退档/升水或亚盘满水背离）；必贴四标签之一（【定价已消化】/【做市借伤恐吓阻上】/【虚假题材诱下】/【真弃守出货】）；严守**因果唯一归属**（Liang 2026：同一伤停/对位只归唯一主客方记一次，已反映于盘赔者禁再主观重复扣分；Grady 2026：升班马等跨季稀疏队优先锚定赔率）；**高危阵容不确定性封顶**：凡 `阵容=0行` 且任一方 `实质缺阵 >= 5` 人或主客实质缺阵差 `>= 3` 人，单场 `confidence` 强制封顶「中」（禁打「高」，写入 `doubts/risks`）；`>=8` 人核心全灭只触发下盘复核，**严禁以伤停单向否定盘口设防** | `[W4]` 首发+伤停去水同屏+标签 |
| **7 合理性** | 逐组判【欧-亚】【亚-大】【欧-大】一致或矛盾（折合差 $\ge 0.5$ 档或同向水位反向即矛盾）；恒定坚守 **后台亚盘净胜球底线优位于前台胜平负**；深盘（$|h|\ge 1.25$）临盘硬升挂超满水（$\ge 1.04$）且主流大小球（$\ge 5/7$）同步退档或大球升水（$\ge 0.98$）反向走冷时，按 [大小球卡口诱空型 §二 #4 / §三](wiki/playbooks/ou-handicap-divergence.md) 禁用让球穿盘（如 `[-1] 让胜`）、单场信心封顶「中」并严禁用伤停叙事洗白；有矛盾必引 Levitt/Dmochowski/Tversky/Gilovich/Constantinou 至少一条学术纠偏，盲反热门前须核实存在对应调水/位移 $\theta$（禁仅凭名气倾向 $\lambda$ 断定杀热） | `[W3]` 三组对照/`[W6]` 学术纠偏 |
| **8 变动** | 跨三市场同步性、先动跟随者与不同已采集时点的共振归纳（体彩五玩法非五家独立加权） | — |
| **9 关键点** | 先同轮获取 `conformal` 与 `bayesian` 全量感知，再按 [03 §3.2.1](references/03-裁决与交接.md#321-赛前首选裁决与交接) 综合护侧/饵侧、去泡沫 vs 弃守开关与多树 Bandit Teeth 自主对质三端并冻结排序、次选取舍与两条反证。按路由检验 [OO-EPC](wiki/features/de-vigging-oo-epc.md)、[浅盘锁平](wiki/playbooks/draw-compression-lock.md)、[伪强陷阱](wiki/playbooks/false-favorite-trap.md) 适用条件。遇平局覆盖预警、受让防守与热门背离、浅盘高总球转冷或次位反转，复核 [欧亚背离](wiki/playbooks/price-over-handicap.md) 与 [高赔真空](wiki/playbooks/reverse-inducement.md) 竞争解释。开放盘仍审查高比分平局风险。浅盘早盘背离站受让端、`tier=HIGH_ENTROPY_NO_PARLAY` 或 `venn_abers_overlap=true` 写入 `doubts/risks` 且信心封顶「中」。校准高信心不能解除伤停、跨盘冲突上限。 | `[W1]` 补全 + `[W7]` 复核 |
| **10 风险** | 专项/通用风险 + 定量 `F1/F2` 认错开关 + 逐条回答 **落槌六问**（看到什么/可能错哪/哪端更弱/矛盾项/敢停否/`>=15%` 压力测试对冲） | — |

---

## 工位 4–5：落槌校验与 `announce` 分片交接

1. **前后台绝对自洽、纯整数让球与总进球数落点映射**：新赛前卡只采用 [03 §3.2.1](references/03-裁决与交接.md#321-赛前首选裁决与交接) 正式返回的不同主次选。以下条件用于质询独立证据。与凭证有冲突时停封核对，禁止手改主次选。**推演归外围、落点归体彩**：胜负、净胜球与总进球分布 100% 由外围 22 家欧亚大小球联合推演（外围亚盘方向记于 `decision.three_dimensions.margin`，总进球落点严禁盲抄大小球盘口，须在定稿 `picks.ah` 后调用 `supodds-mcp` `infer_total_goals_tri_market` 执行 `1X2 + AH + OU` 三盘联合反演与 AH 条件贝叶斯后验［配合 [goal-processes-skellam §4.1](wiki/features/goal-processes-skellam.md#41-本地策略体彩总进球数2-个相邻档三盘联合自洽推导规约) 与早盘伤停/大球变盘方向综合裁决］，输出体彩 8 档 `{0球..6球, 7+球}` 中 **2 个相邻档** 写入 `picks.total_goals` 如 `1球 / 2球`，并将所选双档的无条件市场基准概率冻结入 `decision.tri_goals.market_baseline_prob`）；当 `work_order.sporttery_goal_line` 为合法官方整数 `±N`（取自 `meta.md` 第 10 列，零体彩赔率注入）时，末步将净胜球预期映射为体彩单选 `picks.ah = "[±N] 让胜|让平|让负"` 并由 `pack_card.py` 强校整数一致；官方 `[未开盘]`/`[待同步]` 时回退外围亚盘 `主/客 ±X.XX`，严禁脑补整数让球数。核对后台受让保护覆盖的两种赛果。出现水位回弹或退档时，以同档公允水和跨盘反证复核风险，主次选沿用原凭证。未获主人指令不另行补抓。
2. **分片直写与确定性打包 `cards/{matchId}.yaml`（`card_version: 3`）**：
   - **第一步（原生 UTF-8 单源 JSON + `pack_card.py --pack-inplace` 确定性打包）**：Worker 须在**独立完成第 10 步与最终定稿后**，使用宿主获准的 UTF-8 写入能力（零临时文件、零 PowerShell ASCII 管道乱码），按单场工单已解析的专属卡路径写入紧凑单源 JSON（赛前重推不因同场旧卡已标 `completed` 而跳过，旧卡处置遵从工单），随后在实际项目根目录用项目要求的 Python 环境执行生产脚本；下列 `py -3.13` 仅示范 Windows 启动方式，脚本路径与参数不变，含空格或中文的路径按宿主参数边界传递，引号不得成为路径字符：
     `py -3.13 skills/deep-analysis/scripts/pack_card.py --pack-inplace data/{销售日}/cards/{matchId}.yaml --worker-handoff`
     - 脚本（`stdlib + PyYAML`、**严格零 `.db` 读取**）自动派生产出冗余骨架（`worker_receipt`、`comprehensive_assessment` 镜像字段、第 4 步泊松、`data_ref` 派生计数、单行 `coverage_manifest`、规范 `final_answer <= 2 KB` 与 `meta_index_row`），并在写盘前执行硬校验（乱码检测、四守恒与动态 `severity=block` 约束全集核对 [绝不回显缺失 ID]、Constantinou 双盘自洽、带符号数字盘口与 `context_bucket` 一致、`matched>=3` 4 键 Bandit / `matched==1..2` `advisory_lookup`、Gate 6b 规则前提硬守门［通道 0 小球/`>=40%`大热解绑/`DRIFT_ALERT` 禁覆盖］、`shadow_candidates` 结构化、Venn-Abers/残差校验、`W1–W7`）。校验失败返回结构化报错 JSON（`exit 1`，保留原 JSON 供宿主 UTF-8 编辑能力 1 轮修正后重跑，不产出残缺规范卡）；通过后原子覆写规范 `card_version: 3` YAML（`worker_receipt` 第 1 行、`wiki_scan <= L100`、`state: "ready_to_seal"`）并打印跨会话四字段回执（已覆写为规范 YAML 后严禁再次对其执行 `--pack-inplace`）。单源字段速查、联合仲裁、Gate 6b 清单与完整 YAML Schema 唯一归属 [03-裁决与交接.md §3.2](references/03-裁决与交接.md#32-announce-两段官方-schema唯一字段定义源)。
   - **第二步（按 03 §3.3 单次转发紧凑指针回执，严禁中间消息与重复回传）**：Worker 终态交付直接转发 `pack_card.py` stdout 产出的紧凑指针回执（按单场工单指定的唯一方式交付，不可删减指针或改写第三列；**第 7 列 `col6_decode` 严格使用「降主赔升平赔」/「升主赔降平赔」完整双动词且单行零反引号**）——**交由主会话依 03 §3.3 核验独立仲裁调用记录后调用 `finish_ontology_task(status="completed")`，将卡内 `state` 与 `task_completion` 翻转为 `"completed"`/`"finish_ontology_task"` 并追加 `meta.md` 的 `## 深度分析索引`**。
