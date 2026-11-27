# 阶段 2 Worker 可靠性协议（主会话调度器独占 · Worker 无需读取）

> **受众边界**：本册专供主会话调度器控制 `N <= 2` 直推或 `N >= 3` 原生并行子代理的生命周期、重试与原子热封存；阶段 2 分析 Worker 无需加载本册。阶段 1 进货仍归 `skills/match-scraper/references/worker-orders.md`；卡片 Schema 与四守恒验签归 `03-裁决与交接.md`。

## 1. 状态机与紧凑回执

- **批次状态**：`prepared -> dispatching -> draining -> complete | incomplete`（任一请求场次未完成有效热封存则必为 `incomplete`）。
- **单场状态**：`not_started -> dispatched -> running -> ready_to_seal -> completed | retry_pending | blocked`（`blocked` 禁建契约卡；Worker 定稿直写本场专属分片 `cards/{matchId}.yaml` 置 `state: "ready_to_seal"`，主会话在官方完结验签后翻转为 `completed`）。
- 每个 Worker 只处理一场，不嵌套派单；定稿后用原生 UTF-8 `write_file` 将单源紧凑 JSON 写入 `cards/{matchId}.yaml` 并调用 `py -3.13 skills/deep-analysis/scripts/pack_card.py --pack-inplace data/{销售日}/cards/{matchId}.yaml`（确定性预封签校验 + 规范 YAML 原子落盘），终态在对话中**仅转发脚本产出的 `<= 3 KB` 紧凑指针回执**（含 `card_path`、`worker_receipt`、`final_answer <= 2 KB`、`meta_index_row` 与 `seven_col_base`，**严禁在对话重复打印整卡 YAML**），由主会话完成 `finish_ontology_task` 并将 `cards/{matchId}.yaml` 的 `state` 与 `task_completion` 翻转为 `"completed"`/`"finish_ontology_task"`。

## 2. 派单前核验、去重与看数异常处理

时点与阶段凭证沿用 [M1签发工位](../../post-review/references/03-巡检与Evo环境.md)（M1 每份绑定快照统一验收一次并保留派单与封存哈希核对，不在本册另定一套）；随原工单完整传递并按分析工位执行。

1. **派单前核对与一次绑定校验**：校验 `work_order`、`.db` SHA-256、M1 身份探针、固定 `ontology_version`、`evidence_cutoff_at`、`snapshot_captured_at`（历史归档原件缺 Stage 1 `fetched_at` 回执时按 `03-巡检与Evo环境.md:72,82` 允许缺省并仅限制不可宣称盲测，不触发 `input_error`）、`analysis_phase` 与预建 `evo_task_id`；快照、截止、阶段或本体版本任一变化须退回 M1 重签（不一致按 `input_error` 停本场，Worker 缺 Task 禁自行 `configure/prepare/start`）。Worker 在执行 Query #1–#7 单轮并发批查前利用 M1 原回执执行**一次模板绑定核对**（不增加工具调用）：只接受带显式时区 ISO-8601 的 `evidence_cutoff_at` 与 `prematch`/`live`，任何未替换占位符 `{...}` 或错误输入在调用前立即返回；Worker 不另定截止、不重造采集证明。宿主不可用工具/路径限制随工单内联，禁 Worker 试探 `jq`/`PRAGMA`。**主会话必须在 Stage 2 子代理工单内强制内联下列硬规则与唯一真源指针**（**严禁 Worker 任何轮次调用 `read_file` 翻读 `mcp/*/*.json`、`pack_card.py` 或 `recommendation/SKILL.md`**，签名与 JSON 键名已分别内联于 `SKILL.md §2.1` 与 `03-裁决与交接.md §3.2`）：
   - **硬规则与 T1 并行起跑**：以 [分析手册](../SKILL.md) 为入口，工具预算及必要正文读取按 [工位 3](../SKILL.md#工位-3wiki-稀疏激活门与-okf-v03-消费核对) 执行，不复制公式或战法摘要进工单；**T1 首轮即可并发 `read_file(SKILL.md, 01, 03, wiki/index.md)` + `browse_semantics(limit=6)` + 3 批 `resolve_ontology_task`（工单内联固定 3 批 mentions：`["比赛","机构","阵容","伤停"]` / `["欧指","亚盘","大小球","欧亚精确转换对标机位"]` / `["变盘","Time Window Dynamics","Commercial Divergence"]`，直接省 1 整轮）**；T2 **单轮并发批查 Query #1–#7**；定稿后用 `write_file("data/{销售日}/cards/{matchId}.yaml")` 一次写齐符合 `03-裁决与交接.md §3.2` 字数预算的单源紧凑 JSON 并执行 `py -3.13 skills/deep-analysis/scripts/pack_card.py --pack-inplace data/{销售日}/cards/{matchId}.yaml`（目标首次打包即落 `12–16 KB <= 18 KB` 零警告零重写）；**禁止途中 `send_message`，终态单次交付零重复**（自动回传最终回复的宿主直接输出该 `<= 3 KB` 回执 JSON、不调 `send_message`；需显式回传的宿主发 1 次 `send_message` 后最终回复仅写 `DONE`）。
   - **7 个常用 MCP 扁平调用签名（唯一真源指针）**：派单工单内联参数统一以 [SKILL.md §2.1](../SKILL.md#21-语义接地内联-mcp-签名与做市商核销严禁读-mcpjson-schema) 为唯一真源（含 `browse_semantics limit=6`、`{ontology_version}` 3 批并发 `resolve` 及 `graphify` 合并单次调用以节省预算）。
2. **去重幂等推进**：派单/恢复前先核查 `data/{销售日}/cards/{matchId}.yaml`（`<=2026-11-24` 历史旧日只读兼容 `journal.md`）与宿主回执：① 已有完整有效封存 $\to$ no-op；② 已有完整 `ready_to_seal` 待终结卡片文件 $\to$ 直接补调用官方完结并翻转 `state: "completed"`；③ 仅缺片段 $\to$ 只补原对象，禁新派整场；④ 用户要求重新分析则开新批，按 M1 取数并重新签发；前三项是原批恢复，不得据此跳过用户的新重推请求。历史测试原件不得覆盖。
3. **端点缺项与退回**：核对阶段 1 采集回执并附空项凭证后才准标 `valid_empty`；无凭证或疑漏采仅将该场退回 `match-scraper` 补抓（禁重跑整批）；若 `.db` 哈希变化须新建 M1 Task，不在旧 Task 换源。

## 3. 宿主有界监督、提交顺序与单场重试（`attempt <= 1`）

- **有界等待**：派单前须确认宿主支持有界等待（否则报 `host_failure`）；到期仅结束当轮等待、**严禁发中断取消信号**，按宿主信号如实写 `heartbeat: active | unknown`，禁伪造心跳。总期限到期/确认失联方停等并报告触发条件与最后已知动作。
- **官方完结与分片封存严格顺序（One-Worker-Per-Card + 主会话免全读封签）**：
  1. Worker 用原生 UTF-8 `write_file` 将单源紧凑 JSON 写入本场独立分片 `data/{销售日}/cards/{matchId}.yaml` 并运行 `py -3.13 skills/deep-analysis/scripts/pack_card.py --pack-inplace data/{销售日}/cards/{matchId}.yaml` 产出规范 `card_version: 3` YAML（`state: "ready_to_seal"`），随后按宿主接口单次转发脚本输出的 `<= 3 KB` 紧凑指针回执（含 `worker_receipt`、`final_answer <= 2 KB`、`meta_index_row` 与 `seven_col_base`；需显式回传的宿主发 1 次 `send_message` 至主会话 `Recipient`，否则直接在最终回复输出；不在 Worker 内提前 `finish_ontology_task` 或写共享总卷宗 `meta.md`）；
  2. 主会话先按 [分析工位 3](../SKILL.md#工位-3wiki-稀疏激活门与-okf-v03-消费核对) 抽核原卡 `wiki_scan`/`wiki_hits` 结构与逻辑自洽（免重读 Wiki 全文，仅疑点按需补读对应章节），并执行两项刚性预封签校验：① 若 `wiki_scan.matched >= 3`（或 `playbooks/` 命中 $\ge 3$），核验 `exploration_mode`（`bayes_ucb|contextual_ts`）、`context_bucket`、`residual_selected` 与 `shadow_candidates`（须为 `[{page, direction}]` 结构化对象数组，严禁照抄 `bayesian_select_playbooks` 返回的纯字符串列表）四键齐全；② 若 `decision.conformal.venn_abers_status == "ok"`，核验 `decision.conformal.venn_abers_overlap`、`comprehensive_assessment.venn_abers_overlap` 与 `final_answer.verdict.venn_abers_overlap` 三处均为布尔值且完全一致（缺失或分裂即告警并排查 `sports-math` MCP 是否未重启重载）；任一缺项按缺段在原卡补齐后再凭 Worker `<= 3 KB` 指针回执（内含 `final_answer <= 2 KB`）提交 `finish_ontology_task(status="completed", final_answer=...)` 并完成四守恒核对；
  3. 确认官方完成回执有效后，主会话用轻量 `edit_file` 将 `data/{销售日}/cards/{matchId}.yaml` 顶部的 `state: "ready_to_seal"` 翻转为 `"completed"`（并填入 `task_completion`），同时在 `data/{销售日}/meta.md` 的 `## 深度分析索引` 更新 1 行紧凑已完成索引（含 `cards/{matchId}.yaml` 路径）。整批（或单场重推）封卡结束后，由主会话运行 `py -3.13 skills/match-scraper/scripts/ingest_spider.py --sync-status --sales-date {销售日}` 将 `meta.md` 赛程区同步为 `[已推演]`（保留下方业务段）。
  - 若 `ontology_workflow_status` 因历史遗留超 `46 KB` 触发截断溢出：仅允许执行 **1 次** 有界 `StartLine/EndLine` 读尾确认 `running_tasks`，禁止整本轮询或重查。
- **整场重试与代际围栏（最多 1 次）**：仅可恢复工具错或确认超时可耗用 `attempt=1`——① 先在 `data/{销售日}/meta.md` 写入占用重试记录；② **代际围栏**：必先由宿主确认旧 Worker 停止且无在途调用（否则直接标 `blocked`），再用完全相同参数调用 `finish_ontology_task(status="interrupted")` 结束旧 Task；③ 经 M1 owner 签发新 `task_id` 后仅重派本场，迟到回执一律作废。第二次失败/违背约束/`blocked` 时写单条中文【Worker阻断诊断】（含场次、最后动作/工具/`event_id`、错因、`task_id`、重试 `1/1`）；未全部封存前禁止进阶段 3 交付 7 列表。
