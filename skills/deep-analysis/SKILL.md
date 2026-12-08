---
name: deep-analysis
description: "深度分析技能：通过 EvoOntology 只读看数，按 10 步完成胜平负、让球与大小球推演，写【图谱认知基因】与【四维认知契约卡】，分片直写 cards/{matchId}.yaml 并回传紧凑指针回执。用于「深度分析」「分析这场比赛」「详细看看」或赛程索引与进货之后。不抓取、不落库、不写共享总卷宗 meta.md、不排版交付表。"
metadata: { "emoji": "📊" }
---
# 深度分析（deep-analysis · Stage 2 Worker 总手册）

> **分析入口**：阶段 2 Worker（`N<=2` 直推、`N>=3` 子代理）入口；公式、条件、战法按工位 3 读 Wiki 正文，入口摘要不替代。**7 条生产 SQL 唯一归属 [01-看数与物理基准.md](references/01-看数与物理基准.md)**，**`card_version: 3` YAML Schema 与 `pack_card.py` 单源 JSON 契约唯一归属 [03-裁决与交接.md](references/03-裁决与交接.md)**，`02-三盘定价.md` 按题查；禁读 `mcp/*/*.json`、`pack_card.py`、`recommendation/SKILL.md`。**禁触碰共享总卷宗 `meta.md`（或历史旧日 `journal.md`）或提前 `finish_ontology_task`；禁止中间或寒暄 `send_message`。Worker 第10步定稿后，用原生 UTF-8 `write_file` 将单源紧凑 JSON 写入专属 `data/{销售日}/cards/{matchId}.yaml` 再执行 `py -3.13 skills/deep-analysis/scripts/pack_card.py --pack-inplace data/{销售日}/cards/{matchId}.yaml`（确定性校验四守恒/带数字盘口/Bandit/VA/W1-W7、原子覆写规范 `card_version: 3` YAML `<= 18 KB` 并直出 `<= 3 KB` 指针回执），终态按能力单次交付零重复（作为子代理运行且工具表含 `send_message`、可取主会话 `Recipient` 时发 1 次 `send_message` 传该回执 JSON 后最终回复仅写 `DONE`；否则——`N<=2` 主会话直推或无 `send_message` 的子代理宿主——直接输出该回执 JSON），禁刷整卡；单场预算 $\le 25$（常规 `18~23`；`wiki_scan.matched >= 3` 多树冲突局放宽至 $\le 28$），证据不足须补齐并说明超预算**。

## 运行指挥台

| 状态 | 动作与过门条件 | 失败动作 |
|---|---|---|
| **1. 接单** | 核对 `work_order`、主客队名、`kickoffTime`、证据时点与 M1 绑定 `evo_task_id` | 身份不符/缺 `evo_task_id` → 停线退回主会话 |
| **2. 看数** | 静默批查：1次 `browse_semantics` + 同轮并发 3 批 `resolve_ontology_task` (`skipped≡[]`) → **单轮并发批查 Query `#1..#7`**（按 [01 §1.4](references/01-看数与物理基准.md#14-七条生产规范-sqlwindow-压缩版单轮并发批查零截断零冗余) 渲染执行，`truncated=false`）→ 同轮并发 `devig_oo_epc_batch`(8核) + Graphify 1次合并探针 + `read_file("wiki/index.md")` | 七表缺行无来源凭证、BLOCKED (`<18`或核心4家缺1)、时序断裂 → 停线 |
| **3. 推演** | 扫 `wiki/index.md#三` → 按工位 3 的渐进阅读与使用核对完成 10 步 (`W1-W7`，泊松固定暂停) | 矛盾未对质或证据不足 → 补证；仍不足 → 停线 |
| **4. 落槌** | 过落槌六问与前后台自洽铁律，定首选 $\neq$ 次选与合法点概率 | 五/六问答不清或自相矛盾 → 停线，不交付 |
| **5. 交接** | **独立定稿后用原生 UTF-8 `write_file` 将单源紧凑 JSON 写入 `data/{销售日}/cards/{matchId}.yaml`，再调用 `py -3.13 skills/deep-analysis/scripts/pack_card.py --pack-inplace data/{销售日}/cards/{matchId}.yaml`（Schema 归 [03 §3.2](references/03-裁决与交接.md#32-announce-两段官方-schema唯一字段定义源)，未过校验按结构化报错 JSON 1 轮自愈重跑；通过后自动原子落盘 `state: "ready_to_seal"` `<= 18 KB` 规范 YAML 并打印 `<= 3 KB` 指针回执）**；最终对话直接回传该紧凑指针回执（`worker_receipt` + `final_answer <= 2 KB` + `meta_index_row` + `eight_col_base`，**严禁在对话重贴整卡 YAML**） | 由主会话按 `03/04` 验签、调 `finish_ontology_task(completed)`、将卡内 `state` 与 `task_completion` 翻转为 `completed`/`finish_ontology_task` 并追加 `meta.md` 的 `## 深度分析索引` |

**严禁红线**：不得脑补/外搜赔率、不得读人类简报 `{matchId}.md`、不得使用 `jq` / `PRAGMA` / 平铺 `LIMIT` / 冗余独立 `SELECT COUNT(*)`、不得用 Shell 裸读 `.evoontology/tasks|trajectories/*.json`、不得跳过 M1 Task 自建环境、**禁止 Stage 2 子代理在推演途中发送中间或寒暄 `send_message`；终态按工具能力单次交付（子代理含 `send_message` 且可取主会话 `Recipient` 时发 1 次 `send_message` 后回复 `DONE`；否则如 `N<=2` 直推或无 `send_message` 宿主直接输出回执 JSON；派单工单严禁对含 `send_message` 的子代理写“无需调 `send_message`”）**、不得向用户刷屏播报“SQL 打卡口号”。

---

## 工位 1：接单四问与时点边界

1. **身份核对**：M1 探针 `比赛ID`/主客队与 `work_order`（含 `matchId/league/kickoffTime/homeTeam/awayTeam/lotteryNumber/sporttery_goal_line/status/db_path/db_sha256/ontology_version/evo_task_id/evidence_cutoff_at/method_notes/prior_contract_card`）逐字一致。
2. **七表可见**：`球队基本情况`、`欧指`、`欧指变盘`、`亚盘`、`亚盘变盘`、`大小球`、`大小球变盘` 在绑定 Task 内可读。
3. **取数与一次绑定核对**：按 [M1工位](../post-review/references/03-巡检与Evo环境.md) 区分新资料重推与历史测试（普通重新分析尽量用新抓资料，不因旧卡已完结而跳过）；Worker 沿用 M1 签发回执在首条查询前执行一次绑定核对，使用本批阶段、快照与截止，不另定截止或自动沿用旧卡。途中开球按原证据完成，标开球后发布，不计赛前成绩。

---

## 工位 2：看数（Active Access 静默视网膜）

### 2.1 语义接地、内联 MCP 签名与做市商核销（严禁读 `mcp/*/*.json` Schema）

- **8 个 MCP 工具内联精确签名（直接调用 `call_mcp_tool`，严禁调用 `read_file` 查看 `mcp/*/*.json`，严禁裸读 `data/conformal_calibration.jsonl` 或 `data/bayesian_tracker.jsonl` 全文）**：
  1. `ServerName="evo-semantic"`, `ToolName="browse_semantics"`, `Arguments={"workspace": "{CURRENT_WORKSPACE}/.evoontology", "query": "比赛 机构 欧指 亚盘 大小球 变盘 伤停 阵容", "version": "{ontology_version}", "limit": 6}`
  2. `ServerName="evo-semantic"`, `ToolName="resolve_ontology_task"`, `Arguments={"workspace": "{CURRENT_WORKSPACE}/.evoontology", "task_id": "{evo_task_id}", "mentions": ["<=5个概念"]}`
  3. `ServerName="evo-semantic"`, `ToolName="execute_ontology_query"`, `Arguments={"workspace": "{CURRENT_WORKSPACE}/.evoontology", "task_id": "{evo_task_id}", "event_id": "q1_{matchId}", "query": "SELECT ..."}`
  4. `ServerName="supodds-mcp"`, `ToolName="devig_oo_epc_batch"`, `Arguments={"items": [{"cid": 177, "open": [h,d,a], "latest": [h,d,a]}]}`（传 8 家核心非体彩，最多 16 条）
  5. `ServerName="supodds-mcp"`, `ToolName="conformal_predict_1x2"`, `Arguments={"probs": [p_h, p_d, p_a], "cutoff_time": "{evidence_cutoff_at}", "alpha": 0.20, "ledger_path": "{当前项目绝对路径}/data/conformal_calibration.jsonl", "market_features": {...}, "residual_state_path": "{当前项目绝对路径}/data/residual_model_state.json"}`（可选传 `market_features` 与 `residual_state_path` 零额外轮次同返无平滑 VA 自门控与跨市场三盘残差反馈，键表与仲裁见 [03 §3.2](references/03-裁决与交接.md#32-announce-两段官方-schema唯一字段定义源)）
  6. `ServerName="graphify"`, `ToolName="query_graph"`, `Arguments={"project_path": "{当前项目绝对路径}", "question": "...", "mode": "bfs", "depth": 2, "demote_docs": false, "token_budget": 1200}`
  7. `ServerName="supodds-mcp"`, `ToolName="bayesian_select_playbooks"`, `Arguments={"candidate_ids": ["playbooks/..."], "league": "{league}", "league_tier": "{来自初审步1 regime.league_tier}", "ah_tier_and_refund": "{来自初审步1 regime.ah_tier_and_refund}", "cutoff_time": "{evidence_cutoff_at}", "ledger_path": "{当前项目绝对路径}/data/bayesian_tracker.jsonl", "mode": "contextual_ts|advisory_lookup", "seed_key": "{matchId}", "wiki_root": "{当前项目绝对路径}/skills/deep-analysis/wiki", "candidate_directions": {...}, "market_probs": [p_h,p_d,p_a]}`（`matched >= 3` 必调 `mode="contextual_ts"`；`matched == 1..2` 与 `conformal_predict_1x2` 同轮并发调 `mode="advisory_lookup"` 零额外串行轮次；`candidate_ids` **严格仅传 `playbooks/*.md`**，禁混 `H1–H9`/`features/*.md`，细则见 [03 §3.2](references/03-裁决与交接.md#32-announce-两段官方-schema唯一字段定义源)）
  8. `ServerName="supodds-mcp"`, `ToolName="infer_total_goals_tri_market"`, `Arguments={"euro_1x2": [h,d,a], "ah_line": -0.5, "ah_home_water": 0.97, "ah_away_water": 0.95, "ou_line": 2.5, "ou_over_water": 0.92, "ou_under_water": 0.96, "ah_verdict": "[-1] 让负"}`（**总进球三盘联合反演硬武器**：输入平博 177/47 实时三盘与定稿 `picks.ah`，`ah_line` 恒按**主队视角**带符号［主让为负如 `-2.5`，客让主受让为正如 `+1.25`］；直接产出无条件 8 档与 AH 条件贝叶斯后验 $P(T=k \mid \text{picks.ah})$，并将所选 `picks.total_goals` 对应的 `unconditional.all_pairs[picks.total_goals]` 作为 `market_baseline_prob` 写入 `decision.tri_goals` 供赛后 `portfolio:sporttery_goals` 贝叶斯追踪；严禁当独立泊松用于预测 1X2 胜平负）
1. 复用 M1 `evo_task_id` 调用：**1 次 `browse_semantics`** ➔ **同轮并发 3 批 `resolve_ontology_task`（每批 `<= 4` 个 term，单批体积 `< 8 KB` 100% 内存直出，零 `output.txt` 溢出且 `skipped ≡ []`）**：固定用 `Batch 1: ["比赛","机构","阵容","伤停"]`、`Batch 2: ["欧指","亚盘","大小球","欧亚精确转换对标机位"]` 与 `Batch 3: ["变盘","Time Window Dynamics","Commercial Divergence"]`。**兜底截断防线**：仅当未来本体扩容偶发超过宿主持内存阈值并转存 `output.txt` 时，才允许执行 1 次有界读取 `StartLine=1, EndLine=160` 提取约束与 `skipped: []`，严禁通读底层样本！
2. 审视返回的 `mappings` 与全量 `severity: "block"` 约束（记入 `data_ref.constraints_checked`，`constraints_source: "resolve"`）。
3. **法定做市商名册（核销基准）**：
   - **欧指 21 家 CID**（`80澳彩, 545皇冠, 281Bet365, 90易胜博, 177平博, 432香港马会, 115威廉希尔, 82立博, 81伟德, 104Interwetten, 255Bwin, 110SNAI, 2必发, 474利记, 649沙巴, 800马拉松, 482必威, 386优胜客, 826PaddyPower, 16(10Bet), 1129中国体彩`）；核心 4 家 = `177, 281, 545, 80`。**覆盖门槛**：`21/21 = FULL`；`18-20/21 且不缺核心4家 = PARTIAL`（信心最高「中」、禁作串关核心）；`<18 或缺核心4家任一 = BLOCKED` 停线。
   - **亚盘/大小球 7 家 CID**（`1澳彩, 3皇冠, 8Bet365, 12易胜博, 42(188Bet), 47平博, 48香港马会`）。合法空槽凭阶段 1 凭证记 `valid_empty`，不编数、不投票；若缺凭证疑漏采，停本场退回 `match-scraper`。

### 2.2 七条生产规范 SQL（时点口径与索引）

> 在固定 `evo_task_id` 下使用全新 `event_id` **单轮并发批查 Query #1–#7**（七条只读 SQL 互无依赖，官方 `evo-semantic` stdio 循环自动串行落盘零竞态；单轮返回后再同轮并发 `devig_oo_epc_batch` + `query_graph` + `read_file("wiki/index.md")`）；仅接受 `status=="ok"`（或经核验原始事件无误的 `already_recorded`）且 **`truncated==false`** 的完整结果（**7 条完整可读 SQL 唯一归属 [01-看数与物理基准.md §1.4](references/01-看数与物理基准.md#14-七条生产规范-sqlwindow-压缩版单轮并发批查零截断零冗余)**，工位 2 读取后按实参渲染执行）。

**时点凭证与一次绑定核对**：固定凭证由 [M1凭证](../post-review/references/03-巡检与Evo环境.md) 在 `ev_m1_probe` 统一验收一次（`snapshot_captured_at` 留存 M1 凭证，不再作为七查询模板参数）。Worker 在执行 Query #1 前按 M1 原回执核对一次所用值、任务与快照身份，将 `{evidence_cutoff_at}` 与 `{analysis_phase}` 统一替换为带显式时区 ISO-8601 与 `prematch`/`live`；未替换 `{...}` 或错值直接在调用前退回，不另增工具调用，不另定截止或补造采集证明。源表无时区的时间按北京时间（+08:00）比较。

快照采集晚于信息截止、采集回执缺失或指纹不符时，不用于历史盲测。新资料按 M1 分流重新签发；已知答案复演须标注。七查询统一限制信息截止；赛前只取开球前非滚球记录，赛中只取对应阶段的滚球记录，欧指赛中来源还须核实为本场整场胜平负市场。

赛中接单由主会话复用进货工位的原 `ScoreRecord` 及采集回执，经 M1 随 `method_notes` 交付；Worker 不另抓比分、不读人类简报推演。实际比分、状态与凭证位置写入原 `key_points` 和 `data_ref.research.odds_companies_time`。没有可核实赛中资料时按原缺证门禁处理；不把赛前战法阈值自动当作赛中定律。

覆盖率与去水只统计阶段及截止内三项正数报价齐备的机构；名册、七行骨架和 NULL 均不算实到。未覆盖的未来窗口记未观测，继续比较已有证据，不等待固定小时窗口。

**时间口径**：`最新已知t_latest` 表示本批所选阶段截至信息截止的最新行情，不等同于终盘。赛前和赛中各自比较本阶段时序；新资料到达后可重新签发凭证复核，不推断未观测的后续走势。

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

1. **1 次批量去水（`mcp/supodds-mcp` `devig_oo_epc_batch`）**：**只传入 Query #2 中实到的 8 家非体彩核心做市商（`177 平博, 2 必发, 545 皇冠, 281 Bet365, 80 澳彩, 432 香港马会, 115 威廉希尔, 82 立博`）的初盘与最新盘**（最多 `16` 条记录）；**严禁混入 `1129 中国体彩`**（体彩仅以标称赔率+返还率对比平博算剪刀差，见 [看数与物理基准](references/01-看数与物理基准.md)）。
2. **1 次共形+残差校准（`mcp/supodds-mcp` `conformal_predict_1x2`）**：紧跟 `devig_oo_epc_batch` 后以平博（`177`，缺时用非体彩共识）最新去水概率 `[p_h, p_d, p_a]`、`cutoff_time="{evidence_cutoff_at}"`、`ledger_path="{当前项目绝对路径}/data/conformal_calibration.jsonl"` 及可选 `market_features`/`residual_state_path` 调用 1 次 `conformal_predict_1x2`（零额外轮次同返无平滑 VA 自门控与跨市场残差概率；常规局 `matched==1..2` 同轮并发 `bayesian_select_playbooks(mode="advisory_lookup")`；预算控 `<= 25`/`matched>=3` `<= 28`；**严禁裸读 `.jsonl` 全文**；`insufficient_calibration` 诚实留空不补造）。
3. **1 次 Graphify 合并因果探针（`mcp/graphify` `query_graph`）**：将同盘型错题、当场盘口异动与伤停/洗盘反诱导合并为 **单场 1 次 `query_graph` 调用**（`depth=2, token_budget=1200`），严禁同场分拆 3 次重叠 BFS 查询浪费上下文；不可用时降级记录、不阻断。

---

## 工位 3：Wiki 稀疏激活门与 OKF v0.3 消费核对

> **三层稀疏激活门（融合 [OKF v0.3 §8](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/SPEC.md) 渐进披露与 [okf-consume §2/§5](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/skills/okf-consume/SKILL.md) 冲突检索）**：
> 1. **Layer 1 特征层（`features/`，按需 `<=1` 篇）**：仅当折算/盘型/调水或伤停因果有歧义时，按命中路由尾部特征链接按需读对应正文（折算首推 [欧亚折算正文](wiki/features/asian-handicap-euro-mapping.md) §2.2/§2.5，盲反/调水看 [做市商偏误](wiki/features/bookmaker-io-and-biases.md)，伤停重复计价看 [阵容贝叶斯](wiki/features/lineup-bayesian-dynamics.md)；仅有胜/平/负概率不足以定一球盘公允水，缺净胜球概率时不填公允水与残差，**也不据此证明设防；缺口只限制该项推断，不自动反选或否决整场**，其余仍按三端对质）；无上述歧义时静默。
> 2. **Layer 2 战法树（`playbooks/`，XGBoost 双树残差对质，自适应稀疏激活）**：读 `wiki/index.md` §三 9 路由后，**禁只看索引交卷、也禁全库乱翻**；常规局（`wiki_scan.matched == 1..2`）在定格亚盘语境后与 `conformal_predict_1x2` **同轮并发**调用 `bayesian_select_playbooks(mode="advisory_lookup", candidate_directions=..., market_probs=..., wiki_root=...)`（零额外串行轮次，获取单向/双选分轨 `primary_feedback`、OKF 过滤与 `drift_alert_ids`，字段与联合仲裁见 [03 §3.2](references/03-裁决与交接.md#32-announce-两段官方-schema唯一字段定义源)），硬激活 **`1` 棵主战法树** + **`1` 棵对立/残差树**，连同 Layer 1 特征卡合读 `<= 3` 篇；多冲突局（`wiki_scan.matched >= 3`）**必须（非可选）**按工位 2.1 #7 调用一次 `bayesian_select_playbooks`（`mode="contextual_ts"`，`seed_key="{matchId}"`，传 `wiki_root`/`candidate_directions`/`market_probs` 并严格使用 `evidence_cutoff_at` 因果历史；返回须含布尔键 `cold_bucket`，缺键提示重载 `supodds-mcp` MCP；**`candidate_ids` 严格仅传 `playbooks/*.md`** 并按主路由相关性由高到低排序，严禁传入 `H1–H9` 草稿或路由 9 `features/*.md`；若 `matched >= 3` 含路由 9 导致去重战法仅 2 棵，对这 2 棵调用并允许 `shadow_candidates: []` + 命中草稿即合法），**必须冻结写入 `wiki_scan` 全部 4 键**（`context_bucket`、`exploration_mode`、`residual_selected`、`shadow_candidates` 数组，并落盘 `drift_alert_ids` 与 `primary_feedback_applied`），由 `primary_seat` 任主树、优先采 `residual_seat` 任对立/残差挑战树并**先核 `not:`**（**贝叶斯健康度与同桶超额硬护栏 / Bandit Teeth**：① `advisory_status_global == "DRIFT_ALERT"` 的退化树**严禁补位任主树、亦严禁在双树冲突中胜出覆盖 `HEALTHY` 树**，仅作竞争解释写入 `competing_explanation`；② 处于 `DRIFT_WATCH` 且同桶 `exploit_score < 0`、`posterior_mean_c < p_0c_anchor` 的弱势树与 `HEALTHY` 且同桶正超额（`exploit_score > 0`）树冲突时丧失一票否决权——必须同时具备硬跨盘铁证［如亚盘热门低水 `>=2/7` 且无锁平解绑共振/无 `VA` 反超］方可胜出，严禁仅凭单一静态 `w_actual <= w_fair` 抹杀 `HEALTHY` 树与 Venn-Abers/Mondrian 双重校准警报。若 `not:` 证伪 `residual_seat`，顺位改采首个非 `DRIFT_ALERT` 的 `shadow_candidates` 并在 `competing_explanation`/`doubts` 写明舍弃原因；若 `primary_seat` 被 `not:` 证伪则以 `residual_seat` 补为主树、首个非 `DRIFT_ALERT` 的 `shadow_candidates` 补为次席［若均触 `DRIFT_ALERT` 则保留无退化残差并由 `HEALTHY` 主树与三端校准直裁］；`wiki_scan.residual_selected` 记实际采纳树），其余未采纳且能按 `index.md` 路由明确映射纯 1X2 单/双选（`主胜|平|客胜|主不败|客不败`）的战法候选（免强翻全文以守 `<= 4` 篇上限；`受让不败` 仅作纯亚盘 `|h|>=0.75` 提示）赛前冻结写入 `wiki_scan.shadow_candidates`，允许扩至合读 **`<= 4` 篇**（`1` 主树 + `<= 2` 对立/交叉战法树 + `<= 1` 特征卡），**禁拿 `bayesian_select_playbooks` 结论直接修改 OO-EPC 概率**。**`H1–H9` 纯影子观测契约（任意场次适用，不限 `matched`）**：凡当场纯倍率指纹命中 `wiki/index.md#四`（`wiki/drafts/H1.md–H9.md`）显式 1X2 验收型活跃草稿（`H1/H3/H4/H5/H6/H8/H9`）且具唯一 1X2 单/双选方向，直接追加 `{page: "H<k>", direction: "..."}` 至 `wiki_scan.shadow_candidates` 供 `sync_day_ledgers` 无偏累积 e-进程（纯影子收集，严禁传入 `candidate_ids` 或覆盖 `stable` 主/次席；`H2/H7` 为纯亚盘追踪不入此数组）。依 `okf-consume §2` 主动查同题冲突与 `not:/instead` 反证；两树冲突按 `okf-consume §5` 排序裁决（`stable > draft` $\to$ `human-reviewed > machine-confirmed > unverified` $\to$ 未过期 $\to$ 更新 `generated.at`）并写明取舍；仅全扫无适用或全被反证排除时写 `wiki_hits: []` 并记缺口（Gap），**禁造命中/历史记录**。
> 3. **Layer 3 评估层（`evaluation/`，离线训练层，赛前 `0` 读）**：推演态默认静默（0 Token）；仅归赛后 `post-review` 校准权重与规则审计。
>
> **信任、受证计算与封存抽核**：`status` 缺省 `stable`（`stable` 不代表公式验证或预测增益），**缺少可选信任元数据不拒读**；`draft/deprecated` 不作当前主据，`stale_after` 过期仅标复核不判假；同源证据不重复加票。受证计算仅绑参数、不改算式，未过 `attester` 不称 `attested`。`wiki_scan.matched` 记九路由命中；`wiki_hits` 仅列采纳项，须含 `role(primary|residual)`、`page`、`trigger`（机构/时点/证据）、`not_check`（实际否定证据，禁只写 `passed`）、`effect`（对推断的改变/限制）与信任状态，相反解释入 `competing_explanation`，**缺证入 `doubts/risks`**。主会话封存前仅抽核字段完整与无自相矛盾，**免重读 Wiki 全文**；**仅当缺字段、无依据、路径不存在或逻辑冲突时按需补读补算，仍不足则撤回该依据并修订原卡；知识明细只留原卡，不扩充 `final_answer` 或指针回执**。

### 3.1 `W1–W7` 智慧检查与 10 步逐项口径（`[W#]` 写在 `answer` 开头）

| 步骤 | 核心动作与正文导航（公式、条件与反证读取命中章节） | 对应 W 检查 |
|---|---|---|
| **1 亚盘** | 按 [盘口层级与实盘/错盘正文](wiki/features/handicap-tier-taxonomy.md) 定初盘骨架与 `regime`；按 Query #3/#5 时间升序对齐四时点（`t0`, `t_ext1`, `t_ext2`, `t_latest`）与 `delta_w_late`。折算先读 [欧亚定价与退本结构](wiki/features/asian-handicap-euro-mapping.md) §2.5（`0.0` 公允水以己方概率作分母），并核对 Query #3 `亚盘主低客高`、`谷点距最新h`；恢复门槛、强升诱买、深退吸筹分别按 [公允均衡](wiki/playbooks/multi-book-consensus-collapse.md)、[欧亚背离](wiki/playbooks/price-over-handicap.md)、[伪强陷阱](wiki/playbooks/false-favorite-trap.md) 命中章节核对，必要时沿 [三盘导航](references/02-三盘定价.md) 定位。空槽附凭证不投票，严禁取极端水位副盘 | `[W1]` 骨架/`[W2]` 四时点/`[W7]` 折合对实盘 |
| **2 欧指** | 按 `Query #2` 遍历 21 家流派（须并列核验全周期方向与 `非体彩近3h主胜/客胜方向`，严禁只用数日前初盘淹没近 3h 全网反转）并对照 `Query #7` 核心 5 家（2,80,177,281,545）五窗 M4 关键帧及 `devig_oo_epc_batch` `multi_book_consensus`（8 核均值、反抽水加权共识、`dispersion_pp` 与三流派位移，戒除平博单家一言堂；`1129` 仅作偏见剪刀差雷达，禁混入决策均值），核对 `非体彩主低客高`；按 [OO-EPC §1.3](wiki/features/de-vigging-oo-epc.md) 区分两层价格发现领滞层级（领先池：平博 `177` + 有效必发 `2` + 同/退盘亚盘 vs 滞后池：零售商业欧指）与位移/RLM 核对；触发子型 A 标 `[⚡领先盘背离]` + `[🕒临盘纯倍率复核候选]`、触发子型 B 标 `[⚡尖锐-交易所背离]` + `[🚨临盘搏冷警戒]`，严禁因滞后商业欧指 `<60%` 抹杀领先盘信号 | `[W2]` 五阶段与极值位移 |
| **3 大小球** | 按 Query #4/#6 对齐四时点与 `delta_over_late`，结合让球与欧指读 [大小球背离](wiki/playbooks/ou-handicap-divergence.md)；假升盘、伤停诱导或深盘退让冲突时，沿 [九路由](wiki/index.md#三盘赔微元特征快速路由) 查对应战法及相反解释，以正文条件和本场证据比较三端 | `[W2]` 四时点与 `delta_over_late` |
| **4 泊松** | **2026-10-29 起暂停**：`answer` 固定写 `"不做泊松"`，`evidence` 写 `"用户决策：暂停泊松，容易被庄家反向利用"` | — |
| **5 基本面** | 仅用 Query #1 联赛/积分客观背景作 Tversky 小数定律 & Gilovich 热手审计（Mandadapu：平局召回整体偏弱；Ren & Susnjak 2022：均势高难局基本面权重失效、须以庄家盘赔主权接管） | — |
| **6 伤停** | 核对 22 人首发 + 主客伤停同屏并列（`0` 行写 `[阵容未发布: 0行；当前批次标记缺口，收到新阵容数据后可随时复核]`）；**强制按 Query #1 `伤停状态分组` 仅统计 `实质缺阵` 人数**（严禁将 `复出(非缺阵)`、`出战待定` 或 `长期非伤停(资格/回避)` 混算进缺阵总数，更禁拿伤停数洗白大小球退档/升水或亚盘满水背离）；必贴四标签之一（【定价已消化】/【做市借伤恐吓阻上】/【虚假题材诱下】/【真弃守出货】）；严守**因果唯一归属**（Liang 2026：同一伤停/对位只归唯一主客方记一次，已反映于盘赔者禁再主观重复扣分；Grady 2026：升班马等跨季稀疏队优先锚定赔率）；**高危阵容不确定性封顶**：凡 `阵容=0行` 且任一方 `实质缺阵 >= 5` 人或主客实质缺阵差 `>= 3` 人，单场 `confidence` 强制封顶「中」（禁打「高」，写入 `doubts/risks`）；`>=8` 人核心全灭只触发下盘复核，**严禁以伤停单向否定盘口设防** | `[W4]` 首发+伤停去水同屏+标签 |
| **7 合理性** | 逐组判【欧-亚】【亚-大】【欧-大】一致或矛盾（折合差 $\ge 0.5$ 档或同向水位反向即矛盾）；恒定坚守 **后台亚盘净胜球底线优位于前台胜平负**；深盘（$|h|\ge 1.25$）临盘硬升挂超满水（$\ge 1.04$）且主流大小球（$\ge 5/7$）同步退档或大球升水（$\ge 0.98$）反向走冷时，按 [大小球卡口诱空型 §二 #4 / §三](wiki/playbooks/ou-handicap-divergence.md) 禁用让球穿盘（如 `[-1] 让胜`）、单场信心封顶「中」并严禁用伤停叙事洗白；有矛盾必引 Levitt/Dmochowski/Tversky/Gilovich/Constantinou 至少一条学术纠偏，盲反热门前须核实存在对应调水/位移 $\theta$（禁仅凭名气倾向 $\lambda$ 断定杀热） | `[W3]` 三组对照/`[W6]` 学术纠偏 |
| **8 变动** | 跨三市场同步性、先动跟随者与不同已采集时点的共振归纳（体彩五玩法非五家独立加权） | — |
| **9 关键点** | 先写 **胜/平/负三端支撑与风险（含筹码真空度）** $\to$ 定首选 $\neq$ 次选；深盘必双选对冲禁裸奔；推平必证伪受让胜（受让夺权门槛与满锁平共振放行唯一遵从 [浅盘锁平](wiki/playbooks/draw-compression-lock.md) 体制 B 与工位 4–5，禁凭微小去水差一刀切禁平）；OO-EPC第一概率项若获亚盘己方低水>=5/7且w_actual<=w_fair且无24h内新退档，不得仅凭早盘位移踢出首选；反之属 [欧亚背离](wiki/playbooks/price-over-handicap.md) 同步走弱被动抬高w_fair时禁判紧水护主，开放三端公平竞争首选；浅盘平半配主流小2.5低水且|π_客-π_平|<=2.0pp时，触及锁平not:#1仅禁抬平为首选，须将【平】纳入次选三端对质；`0.0` 平手盘配开放大球（`>=3.0`）且主客去水差 `<=3.0pp`、缺正式首发时，须在 `doubts/risks` 显式标出高比分平局方差并完成次选三端对质（不强行推翻更高概率项）；`1129` 剪刀差记于 `evo_block` 不孤立抹杀正路；**深盘弃守解绑、早盘领滞守卫、平半/半球三通道勇敢推平（通道 0/1A/1B/2）与中浅盘临盘全网同步反转解绑唯一归属 [OO-EPC §1.3](wiki/features/de-vigging-oo-epc.md)、[浅盘锁平 §三 #1/#3](wiki/playbooks/draw-compression-lock.md) 与 [伪强陷阱 §四](wiki/playbooks/false-favorite-trap.md)**：满全共识弃守、平半锁平+VA 反超共振（通道 0）、半球前后台自洽锁平（通道 1A 小球锁平 / 通道 1B 常规 `<=2.5` 热门低水 `0/7` + 反抽水共识 `<50%` 去热自洽 / 通道 2 满水弃守高平真空）或四重临盘全网同步反转共振直接解除单家平博 `argmax P` 锁死，按前后台自洽与 1X2 独立最优扶正【平】或受让端最强项为 `1x2_primary`（严禁仅凭平博单家 `w_actual <= w_fair`、退化 `DRIFT_ALERT` 树或距开球 `>3h` 满水局局部回吐一票否决）；早盘触发 `[⚡领先盘背离]`（配 `[🕒临盘纯倍率复核候选]`，若已处于临盘 `<=1.5h` 且首发已确认按伪强陷阱 §四省略复核提示）或 `[⚡尖锐-交易所背离]`（配 `[🚨临盘搏冷警戒]`）时，若 `|h|<=0.5` 且后台 `picks.ah` 已站受让端（`+0.5/+0.25`，受让不败去水 `>50%`）则解除保首选锁死，按亚盘防守底线优位将受让端最强项（受让胜或平）扶正为 `1x2_primary`、原热门退次选对冲（其余 `|h|>=0.75` 保首选不盲反），统一强制信心封顶「中」、完成受让胜 vs 平局三端对质（未获主人发话严禁自动补抓）；将 `conformal_predict_1x2` 返回的 `venn_abers.top1_lo_vs_other_max_hi_overlap` 原样落盘为 `venn_abers_overlap`，凡 `tier == "HIGH_ENTROPY_NO_PARLAY"`（`|C|=3`）或 `venn_abers_overlap == true` 均记入 `doubts/risks` 且信心封顶「中」；凡 `mondrian.draw_under_coverage_alert == true`、后台 `picks.ah` 站受让端（`>= +0.5`）而前台保热门首选，或 `venn_abers.runner_up_class == "D"` 且 `runner_up_vs_raw_second_reversal == true` 时，`1x2_secondary` 须按 [欧亚背离 §三](wiki/playbooks/price-over-handicap.md) 与 [高赔真空 §三](wiki/playbooks/reverse-inducement.md) 执行「平 vs 受让胜」交集复核（含 Step 3/9 大小球一致、`Draw_Vacuum >= 4.00` 与严格无重叠 `venn_abers.runner_up_strict_dominance == true` 禁机械照抄原始 LAC 两头；凡 `runner_up_overlap == true` 且受让方同时获亚盘 `>=5/7` 低水护盘与 OO-EPC 概率高于平局时，严禁仅凭平局预警将受让胜踢出次选，仅作提示非硬否决）（**共形分级与重叠仅作单向风险上限约束：`conformal_predict_1x2` 仅观测平博静态 1X2 去水概率，对亚盘满水挂悬、大小球反向走冷、首发缺席与伤停噪音完全盲视，故 `tier == "HIGH_CONVICTION"` 严禁覆盖由无首发高危伤停（步 6）或深盘跨市场反向撕裂（步 7）触发的「中」信心封顶；`venn_abers_overlap == false` 尤其在 `|C|=3` 或 `n_cal < 150` 粗阶梯坪区下严禁反向充当锁死首选的正面证据，亦严禁充当胜负一票否决死阈值**） | `[W1]` 补全 + `[W7]` 复核 |
| **10 风险** | 专项/通用风险 + 定量 `F1/F2` 认错开关 + 逐条回答 **落槌六问**（看到什么/可能错哪/哪端更弱/矛盾项/敢停否/`>=15%` 压力测试对冲） | — |

---

## 工位 4–5：落槌校验与 `announce` 分片交接

1. **前后台绝对自洽、纯整数让球与总进球数落点映射**：胜平负首/次选各取胜、平、负之一且互异；分歧入风险与竞争解释。缺证按门禁停线。**推演归外围、落点归体彩**：胜负、净胜球与总进球分布 100% 由外围 22 家欧亚大小球联合推演（外围亚盘方向记于 `decision.three_dimensions.margin`，总进球落点严禁盲抄大小球盘口，须在定稿 `picks.ah` 后调用 `supodds-mcp` `infer_total_goals_tri_market` 执行 `1X2 + AH + OU` 三盘联合反演与 AH 条件贝叶斯后验［配合 [goal-processes-skellam §4.1](wiki/features/goal-processes-skellam.md#41-本地策略体彩总进球数2-个相邻档三盘联合自洽推导规约) 与早盘伤停/大球变盘方向综合裁决］，输出体彩 8 档 `{0球..6球, 7+球}` 中 **2 个相邻档** 写入 `picks.total_goals` 如 `1球 / 2球`，并将所选双档的无条件市场基准概率冻结入 `decision.tri_goals.market_baseline_prob`）；当 `work_order.sporttery_goal_line` 为合法官方整数 `±N`（取自 `meta.md` 第 10 列，零体彩赔率注入）时，末步将净胜球预期映射为体彩单选 `picks.ah = "[±N] 让胜|让平|让负"` 并由 `pack_card.py` 强校整数一致；官方 `[未开盘]`/`[待同步]` 时回退外围亚盘 `主/客 ±X.XX`，严禁脑补整数让球数。后台推受让不败时前台双选必含平或受让胜。非深盘同盘回弹 `delta_w_late>=+0.05` 仅作降信心复核，仅在临盘最新距开球 `h<=3` 且 `w_actual > w_fair`，或深盘高水/掩护出货时触发强锁；平半盘 `w_actual<=w_fair`（非 [欧亚背离](wiki/playbooks/price-over-handicap.md) 被动抬高w_fair）且无 24h 新退档、未满锁平共振（五巨头平 `<=3.35` 且 `π_fav<40.5%` 且小 `<=2.25`）时，禁仅凭早中盘同盘回弹推翻 8 核第一项；全周期跨盘连退 `>=0.5` 且欧指全升、亚盘己方低 `0/7` 且 1X2 去水受让不败 `>50%` 时，前台同步站受让端；满锁平共振放行平局居首。**深盘弃守解绑、连退双覆、早盘 `[⚡领先盘背离]` / `[⚡尖锐-交易所背离]`、平半/半球三通道勇敢推平（通道 0/1A/1B/2）与中浅盘临盘全网同步反转解绑细则唯一遵从 [OO-EPC §1.3](wiki/features/de-vigging-oo-epc.md)、[浅盘锁平 §三 #1/#3](wiki/playbooks/draw-compression-lock.md) 与 [伪强陷阱 §四](wiki/playbooks/false-favorite-trap.md)**（本处不重复手抄；`|h|<=0.5` 触发上述任一合法解绑分支且 `picks.ah` 已站受让端时，前台 `1x2_primary` 须同步扶正受让端最强项或【平】禁前后台分裂；未获主人显式发话严禁自动补抓）。首选须与综合点概率或上述合法解绑分支自洽。
2. **分片直写与确定性打包 `cards/{matchId}.yaml`（`card_version: 3`，目标体积 `10–16 KB <= 18 KB`）**：
   - **第一步（原生 UTF-8 单源 JSON + `pack_card.py --pack-inplace` 确定性打包）**：Worker 须在**独立完成第 10 步与最终定稿后**，使用宿主 `write_file`（原生 UTF-8，零临时文件、零 PowerShell ASCII 管道乱码）直接将紧凑单源 JSON 写入 **`data/{销售日}/cards/{matchId}.yaml`**（赛前重推不因同场旧卡已标 `completed` 而跳过，默认禁先读旧卡；仅宿主报错需先读时按需补读），随后执行单行生产脚本：
     `py -3.13 skills/deep-analysis/scripts/pack_card.py --pack-inplace data/{销售日}/cards/{matchId}.yaml`
     - 脚本（`stdlib + PyYAML`、**严格零 `.db` 读取**）自动派生产出冗余骨架（`worker_receipt`、`comprehensive_assessment` 镜像字段、第 4 步泊松、`data_ref` 派生计数、单行 `coverage_manifest`、规范 `final_answer <= 2 KB` 与 `meta_index_row`），并在写盘前执行硬校验（乱码检测、四守恒与动态 `severity=block` 约束全集核对 [绝不回显缺失 ID]、Constantinou 双盘自洽、带符号数字盘口与 `context_bucket` 一致、`matched>=3` 4 键 Bandit / `matched==1..2` `advisory_lookup`、Gate 6b 规则前提硬守门［通道 0 小球/`>=40%`大热解绑/`DRIFT_ALERT` 禁覆盖］、`shadow_candidates` 结构化、Venn-Abers/残差校验、`W1–W7`）。校验失败返回结构化报错 JSON（`exit 1`，保留原 JSON 供 `edit_file` 1 轮修正后重跑，不产出残缺规范卡）；通过后原子覆写规范 `card_version: 3` YAML（`worker_receipt` 第 1 行、`wiki_scan <= L100`、`state: "ready_to_seal"`）并打印 `<= 3 KB` 指针回执（已覆写为规范 YAML 后严禁再次对其执行 `--pack-inplace`）。单源字段速查、联合仲裁、Gate 6b 清单与完整 YAML Schema 唯一归属 [03-裁决与交接.md §3.2](references/03-裁决与交接.md#32-announce-两段官方-schema唯一字段定义源)。
   - **第二步（单次转发 `<= 3 KB` 紧凑指针回执，严禁中间消息与重复回传）**：Worker 终态交付直接转发 `pack_card.py` stdout 产出的紧凑指针回执（作为子代理运行且工具表含 `send_message`、可取主会话 `Recipient` 时发 1 次 `send_message` 传该回执 JSON 后最终回复仅写 `DONE`；否则——`N<=2` 主会话直推或无 `send_message` 的子代理宿主——直接在最终回复输出回执 JSON，严禁两者重复粘贴；含 `card_path`、`card_bytes`、`worker_receipt`、规范 `final_answer <= 2 KB`、`meta_index_row` 与 `eight_col_base`；**第 7 列 `col6_decode` 严格使用「降主赔升平赔」/「升主赔降平赔」完整双动词且单行零反引号**）——**交由主会话核验后调用 `finish_ontology_task(status="completed")`，将卡内 `state` 与 `task_completion` 翻转为 `"completed"`/`"finish_ontology_task"` 并追加 `meta.md` 的 `## 深度分析索引`**。
