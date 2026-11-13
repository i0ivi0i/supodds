# 03 巡检与 Evo 环境

GATE_FOR: 步骤 8.5 / 心跳巡检 / EvoOntology 环境 / 进化
RETURN_TO: 执行步骤 8.5

### 步骤 8.5：官方知识库与图谱同步（Wiki SSOT & Graphify Graph Sync）

在完成记忆入账后，将复盘经验单向沉淀至全仓唯一真相源 `skills/deep-analysis/wiki/`，严禁在 `graphify-out/` 下维护任何平行错题本或第二套 Wiki：
1. **单向治理流转与 OKF v0.2 动态信任/活度刷新（Governance States & Provenance/Trust Refresh in Canonical Wiki）**：
   - **`retired / deprecated`（治理状态：假设被证伪淘汰或到期日落）**：针对步骤 4.6 判定为【已淘汰（证伪废弃，`status: deprecated`）】或 `now >= stale_after`（ISO-8601 UTC 完整时间戳，21 天未触发）的假设，从 `skills/deep-analysis/wiki/index.md` 活跃待验证表移除并记录至 `wiki/log.md`；
   - **`adopted / stable`（治理状态：快慢双轨内化转正与元数据刷新）**：
     - **慢轨转正（`Gap-1/2`）**：满 5 场样本外前瞻验证且支持率 $\ge 70\%$ 的成熟经验，单点并入 `skills/deep-analysis/wiki/playbooks/01..11.md`；
     - **快轨修复（`Gap-3`）**：针对现有 `stable` 卡片的死尺子或 `not:` 排除边界漏洞，直接修正卡片并经零剧透子代理盲测（`process:blind-test`）零回归验收；
     - **OKF v0.2 Frontmatter 強制刷新（`SPEC.md` §5.1–§5.3, §7）**：凡在复盘中被修改或实战触发的 `concepts/*.md` 与 `playbooks/*.md`，必须同步刷新 `generated.at` 与 `usage_window.to` 为最新 ISO-8601 UTC 时间戳，累加 `sources[].usage_count` 实战调用活度，并在 `verified` 列表中记录 `process:blind-test` 与 `human:i0ivi0i` 双重验真时间戳，同时追加 `wiki/log.md`（严禁写入具体队名或历史场次编号，恪守 `AGENTS.md` H2）。
2. **图谱同步（Graphify Graph Sync，唯一操作宿主，AST + 文档语义双通道）**：
   每当 `AGENTS.md`、`skills/*/SKILL.md`、`skills/*/references/*.md`、`skills/deep-analysis/wiki/*.md` 或核心 `.json`（`config/datasources.json`、`.evoontology/versions/`）发生修改时，在改动收尾或赛后复盘结束（准备提交 Git 前）严格按本机官方 `graphify-local-maintenance` 技能执行双通道增量同步（严禁仅跑 `--code-only` 漏掉 `.md` 语义节点）：先将变更 `.md` 的语义节点与关系同步至 `.graphify_semantic.json` 与 `.graphify_cached.json`，再运行 `_rebuild.py` 重建 `graphify-out/graph.json`、`graph.html`、`GRAPH_REPORT.md` 与 `manifest.json`，最后运行 `doctor` 确认健康度检查 `Exit Code 0`（按官方 Step 9 仅清理临时中间文件，严禁删除本地 `graph.html` 与 `GRAPH_REPORT.md`），使图谱节点 100% 镜像唯一真家。
3. **注入官方诚实证据链标准（Honesty Rules）**：
   所有复盘报告与经验总结中引述的学术论文原句、定理或战法，**强制要求带入真实确凿的 `source_location` 与 `[^source_id]` 物理页码锚点**（包含具体 OKF 概念/战法文件名与行号/页码，如 `source_location: "skills/deep-analysis/wiki/concepts/03-asian-handicap-and-euro-mapping.md#L102"`、`source_location: "skills/deep-analysis/wiki/concepts/06-bookmaker-industrial-organization-and-bettor-biases.md#L85"` 或 `source_location: "skills/deep-analysis/wiki/concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md#L60"`），坚决杜绝“幻觉论文”、“口头断言”或凭空编造引用。



## 心跳与主动巡检补漏（Heartbeat & Patrol）

> 本节是系统唯一法定巡检清单（SSOT），直接定义心跳与巡检的完整规则；不依赖任何外部文件。巡检时读取实时北京时间与每日卷宗，按实际场次、处理状态、待办和投递回执检查，不以标题存在判完成。补漏抓取独家调度官方 Scrapling Spider/原生流水线礼貌排队直取（单域名单并发），严禁调用外部独立浏览器（如 browseros-neo），严禁编写任何临时脚本。先查同一批次是否有仍在运行的 Cron/子任务，有则不重复启动。永久缺失赛前资料记「已完成但部分指标不可评分」，不伪称完整方法验证，不无限重跑。

> 本节的心跳是巡检/Cron 节拍，不是阶段 2 分析 Worker 的活跃心跳。阶段 2 Worker 的有界等待、状态回执、超时、重试与恢复唯一按 `skills/deep-analysis/references/04-Worker可靠性协议.md` 执行；本节不重复定义。

### 1. 心跳 vs Cron 使用边界

- **使用心跳时**：多个检查可批量处理（赛前补漏 + 临盘复核 + 赛后补漏在一次轮询中）；需要来自最近消息的对话上下文；时间可略微漂移（每 ~30 分钟一次）。
- **使用 Cron 时**：精确时间很重要（11:10 赛程同步、17:00/21:00 赛前分析合一、10:30 赛后复盘）；任务需从主会话历史中隔离；想使用不同模型或思考级别。
- **保持安静 (HEARTBEAT_OK) 条件**：深夜（23:00-08:00）除非紧急；自上次检查以来无新内容；刚检查过（<30分钟）；已完成且无待办、无投递错误。
- **主动工作边界**：阅读和组织当日卷宗；回顾和更新 `references/04-累计战绩与复盘总表.md` 与 `skills/deep-analysis/wiki/`；更新文档与对账。
- **Worker 阻断边界**：发现 `【Worker阻断诊断】` 只核对过程事实与待办状态；不把阻断行当契约卡，不重建预测，不计入赛前成绩分母。能安全恢复时只续该场，不能恢复时保留原因并结束本轮。

### 2. 自动巡检补漏清单（不限制用户主动重新分析）

#### ① 赛前分析补漏清单

- **触发条件**：当前时间 **$\ge 17:00$（早盘仅补 $\le 22:00$ 场次）或 $\ge 21:00$（晚盘全量补漏）** 且 **未过当日竞彩销售截止**（周一至五 22:00、周六日 23:00）。赛前分析只有一条 Cron（17:00 与 21:00 各响一次）；补漏按开球窗口切场次。
- **状态机流转**：
  - 有 `## 跳过分析` → 跳过；
  - 有 `## 推荐` 或 `## 推荐（时间）` → 先按本地日期、早晚窗口和本批范围定位记录，取最新有效版本。核对本批全部 matchId 是否已处理及发布状态；只续未完成且尚未开球的场次。已存待发布内容只补投递，不重算；开球后禁止补成赛前预测。只有全部处理且无待办才跳过；
  - 有以 `## 赛程抓取` 开头的 section 且无 `## 深度分析` → 先核该 section 场次是否为零：非零则从深度分析步骤续做；零场则核该零场是否成功采集凭证，失败空返回按赛程失败待办恢复，成功核实的当日全量零场方可跳过；
  - 有 `## 深度分析` 但无 `## 推荐` → 从推荐步骤续做；
  - 什么都没有 → 执行赛前全流程；
  - 晚盘巡检同时核尚未开球的早盘待办，只续真实缺项；已开始场次严禁补成赛前预测。

#### ② 临盘决战动态复核补漏清单（开球前 30~45 分钟）

- **触发条件**：针对当日推荐中且尚未开赛的场次，当前时间处于 **开球前 30~45 分钟** 区间；
- **双轨刷新与视网膜看数**：
  - 检查是否有正式首发出炉或终盘剧烈异动的推演场次；
  - 启动临盘复核流水线：独家调度官方 Scrapling Spider/原生流水线礼貌排队直取（单域名单并发）最新微观首发与终盘流水；
  - **严禁只写单一 .md**：必须首先原子覆盖更新底层无损物理存证 `data/{销售日}/{matchId}.db`（最终七表；20 个分析端点回执与哈希留在抓取层 JSONL），再同步重新渲染可选人类可视化简报 `data/{销售日}/{matchId}.md`；
  - **看数必经 EvoOntology**：大模型严禁直接使用 `read_file` 裸视海量原始长文本，必须且只能依托 EvoOntology 官方 MCP 工具按 `coverage_status` 完成语义接地，并按 mapping 路径全量提取微观活水数据；
  - 输入原「认知契约卡」与新批次，由大模型通盘复核，驱动状态机输出【维持原判】、【微调修正】或【物理熔断】；
  - 若出现网络抓取失败、字段缺失或时点冲突，置顶报警并记录待办，绝不伪造复核记录。
- **执行分工**：刷新数据走 `skills/match-scraper`；复核推演走 `skills/deep-analysis` 的“方法校准与临盘复核（进入十步前）”；本技能只负责巡检触发、状态机与记录，不另写抓取脚本。

#### ③ 赛后复盘补漏清单

- **触发条件**：**当前时间 $\ge 10:30$**，检查昨日与前 3 天的推荐及复盘，并沿既有待办引用追踪更早延期场次；
- **补漏执行**：
  - 无复盘记录：按 post-review 启动；无推荐则记录无推荐，不增加统计；
  - 有复盘标题但状态不明：核实场次表、未结赛果、入账标识和投递记录一次，不直接视为完成；
  - 仍有待办/执行失败：只恢复可补部分；源站超时按技能重试一次，仍失败记原因和下次检查时点，不在同轮循环；
  - 已完成但部分指标不可评分：保留缺失说明，不反复抓数据伪造旧赛前证据；有新可核证据才重新评估；
  - 报告完成但投递失败/不明：查调度器投递记录，有成功回执则补标，没有则恢复报告投递，不重跑统计；
  - 补完同步销掉原日待办，累计按旧贡献替换新贡献；延期不因超过三天变为取消。

## EvoOntology 环境绑定、Task 级真实路径快照与探针（唯一 owner）

> 本节是 EvoOntology 环境的唯一 owner。`match-scraper` 只交付 `.db`；`deep-analysis` 只读使用并停线；不再由主会话或 `deep-analysis` 持有环境细节。

### 1. 官方原生真实路径直连（彻底废除可变硬链接别名）
- 严格遵循 `ruc-datalab/EvoOntology` 官方 `evoontology/workflow.py`（`start_task` 快照锁定 `task["data_source"]` + `execute_query` 按 `task["data_source"]` 以 `?mode=ro` 纯只读 URI 打开）与 `workload-experience.md` 原生设计：**数据源直接绑定每场比赛真实的物理存证路径 `D:/100-工作/200-交易/倍率分析推演/data/{销售日}/{matchId}.db`**。
- **严禁创建或使用 `data/.evo/current.db` 等可变硬链接/软链接别名**：共享可变硬链接不仅会因同 inode 写入污染历史 `.db` 原件，还会绕过官方 `source_key(question["data_source"]) == source_key(project["data_source"])` 防串门校验，导致多场次切换或并发时“场次看串门”。
- 只读查询由 `execute_ontology_query(task_id, query, event_id)` 直接打开该 `task_id` 内部快照锁定的真实 `data/{销售日}/{matchId}.db`（SQLite `?mode=ro` 只读模式），绝不修改底层数据库。

### 2. 赛前触发（阶段 1→2）与多场次批量无串门并发调度
- 本场 `.db` 过 `GATE_FINAL` 后，阶段 1 验收后由 `post-review`（M1 唯一 owner）按本节执行官方 MCP 直连绑定、预建该场专属 `task_id` 并跑首条只读身份探针；探针未通过，阶段 2 不得开始。
- **支持日常十几场/几十场批量零串门推演**：因为 `start_ontology_task` 在创建瞬间已将该场真实的 `D:/.../data/{销售日}/{matchId}.db` 绝对路径快照焊死在 `.evoontology/tasks/{task_id}.json` 的 `data_source` 字段中，后续对该 `task_id` 的所有 `resolve_ontology_task`、`execute_ontology_query` 与 `finish_ontology_task` 均 100% 独立读取该 `task_id` 自身的 `data_source`（完全不依赖全局 `project.json`）。因此主会话可按批（每批最多 3 场）依次为每场预建并验身各自的 `task_id`，再将各场专属 `evo_task_id` 分发给并行子代理同时推演，**物理级根除多场次看串门**！

### 3. 官方 MCP 原生绑定与预建验身步骤（零终端命令）
1. 确认目标 `data/{销售日}/{matchId}.db` 已过 `GATE_FINAL`，七表与 0 视图无异常。
2. **清理异常挂起任务（`workspace-integrity`）**：调用 `ontology_workflow_status(workspace="D:/100-工作/200-交易/倍率分析推演/.evoontology")` 检查 `running_tasks`；若存在非本批正在运行的遗留挂起任务，调用 `finish_ontology_task(task_id=..., status="interrupted")` 优雅归档。
3. **验证当前激活本体（每批次一次）**：运行 `validate_semantics(workspace="D:/100-工作/200-交易/倍率分析推演/.evoontology")`（针对 `.evoontology/active.json` 当前激活版本，验证全部核心 Terms、Mappings、Relations 与 Block Constraints 通过，`passed: true, error_count: 0, warning_count: 0`）。
4. **绑定本场真实 `.db` 路径并同步 Workload**：
   - 调用 `configure_ontology_project(workspace="D:/100-工作/200-交易/倍率分析推演/.evoontology", replace=true, project={"schema_version": 1, "mode": "rolling_trajectory", "data_source": "D:/100-工作/200-交易/倍率分析推演/data/{销售日}/{matchId}.db", "workload_source": {"type": "project_workload"}, "evaluation": {"type": "llm_judge"}, "boundary": {"strategy": "rolling_trajectory"}})`；
   - 紧接着调用 `prepare_ontology_workload(workspace="D:/100-工作/200-交易/倍率分析推演/.evoontology", questions=[{"question": "读取比赛 {matchId} 七表全量赛前数据与变盘时序", "topics": ["比赛信息", "欧指", "亚盘", "大小球", "变盘", "阵容", "伤停"]}], supplied_only=true, include_history=false)`，由官方 `v1.1.0` 哈希引擎生成绑定本场真实 `.db` 路径的专属 `question_id`（`questions[0].id`），彻底避免多场预建时 `Question belongs to a different data source` 冲突。
5. **启动本场专属 `task_id` 并执行首条 SQL 身份断言探针（`ev_m1_probe`，与子代理命名空间物理隔离）**：
   - 调用 `start_ontology_task(workspace="D:/100-工作/200-交易/倍率分析推演/.evoontology", question_id=returned_question_id, batch_id="{销售日}_{matchId}")` 取得本场专属 `task_id`（此时 `tasks/{task_id}.json` 已永久焊死本场真实 `.db` 路径）；
   - 调用 `execute_ontology_query(workspace="D:/100-工作/200-交易/倍率分析推演/.evoontology", task_id=task_id, event_id="ev_m1_probe", query="SELECT 比赛ID, 数据类型, 联赛, 主队, 客队, 开球时间, 竞彩编号, 销售日, 队伍, 身份, 号码, 姓名, 位置, 伤停原因 FROM 球队基本情况 ORDER BY CASE 数据类型 WHEN '比赛信息' THEN 1 WHEN '伤停' THEN 2 ELSE 3 END, 队伍 ASC, 号码 ASC;")`（注：主会话预建探针统一使用独立事件 ID `ev_m1_probe`，与阶段 2 `deep-analysis` 查询事件完全解耦隔离，物理根除主从 `event_id` 冲突）；
   - 核验返回的 `比赛信息` 行：`比赛ID` / `主队` / `客队` 必须与 `work_order` 的 `matchId` / `homeTeam` / `awayTeam` 逐字一致，且 `truncated: false`。任一不一致即调用 `finish_ontology_task(status="failed")` 并停线，不得进入阶段 2。
6. **签发 M1 凭证（含预建 `evo_task_id`）**：身份探针通过后，主会话在 `work_order` 中写明本场已绑定的 **`evo_task_id`**、真实 `data_source` 路径以及实测 `比赛ID` / `主队` / `客队` 三值（即 M1 凭证）。分析师接单后直接复用该 `evo_task_id`（无需再调 `start_ontology_task`，或通过 `ontology_workflow_status` 核对该 `task_id` 的 `data_source` 为本场真实 `.db`），继续执行 `browse_semantics`、`resolve_ontology_task` 与其余维度的 `execute_ontology_query`，最后闭合 `finish_ontology_task`。

### 4. 七表或字段变更
- 七表名与列名不变：临盘复核重写当前 `data/{销售日}/{matchId}.db` 后，按第 3 节新建复核 `task_id` 即可直读最新数据。
- 若 `ALTER`/`DROP`/`RENAME` 七表或列名：同步更新 Mapping 与 Evidence，再跑 `validate_semantics` 和真实探针；`validate_semantics` 只校验本体结构，不校验底层列是否存在。

### 5. 运行态提交边界
- 可提交：`active.json`、`versions/*`；`evidence.source` 用逻辑库名，不写绝对路径。
- 不提交：`project.json`、`state.json`、`workload/questions.json`、`tasks/`、`trajectories/`、`reports/`、`visualizations/`、`evolution/`。
- 不把本机绝对路径、任务轨迹或运行态回执写进可提交的本体版本。

## 官方 EvoOntology 活体自进化闭环与防噪音立宪

复盘不是记流水账，而是驱动知识图谱与语义本体自愈自进化的源头活水。必须严格遵循 `ruc-datalab/EvoOntology` 官方四步闭环与防刻舟求剑纪律：

### 1. 官方任务轨迹核对（只读，`evolve-ontology` 轨迹验真）
赛前分析已通过官方任务闭环完成并由 `finish_ontology_task` 记录（任务 `batch_id` 固定为 `{销售日}_{matchId}`）。复盘遵循零知识解耦，直接凭赛前已热封存契约卡的 `data_ref` 与官方 MCP `ontology_workflow_status` 按 `skills/deep-analysis/references/03-裁决与交接.md` 的 **4 条黑盒守恒定律** 零 Shell 核验官方轨迹凭证（版本与终态守恒、语义接地无截断守恒、动态硬约束守恒、七表零截断全覆盖守恒，严禁调用 `exec_command` 裸读轨迹 JSON 全文），本处不重复手抄验签算式，也不刺探推演内部私有查询名称；**绝对禁止用 `write_file` 另写 `task_{销售日}_{matchId}.json` 之类的自定义轨迹，也绝对禁止手工补造工具结果**。若本场没有官方轨迹、漏查七表任一张表或存在 `LIMIT` 截断，如实标注 `[赛前未记录完整官方轨迹]`，不补造、不冒充。

### 1.1 工作区挂起任务治理（Stale Task Integrity per workspace-integrity.md）
当发现 `.evoontology/tasks/` 中存在遗留未闭合的 `running` 状态任务时，**绝对严禁直接删除任务文件**；必须严格遵循官方 `workspace-integrity.md` 规范，调用 `mcp__evoontology__finish_ontology_task(task_id=..., status="interrupted")` 将挂起任务置为中断状态进行优雅闭合，确保活动任务归零后再执行本体演进或环境切换。

### 2. 进化门禁唤醒检测与全自动自进化闭环（Autonomous Evolution Loop per `evolve-ontology`）
复盘流程末尾必须调用 `mcp__evoontology__evolution_status(workspace="{CURRENT_WORKSPACE}/.evoontology")`：
- 若未同时满足双阈值（`new_trajectories < 30` 或 `days_since_checkpoint < 7`，遵循 `evolve-ontology` Preflight Gate 双阈值铁律防止欠采样空跑）：在复盘报告末尾记录当前累积进度（例如：`新轨迹: 7/30 场，距上次 Checkpoint: 2.1/7 天，未达进化门禁`）；
- 若同时满足双阈值（`evolution_due: true` 且 `new_trajectories >= 30` 且 `days_since_checkpoint >= 7`）：**无需停机等待人工指令，直接在复盘尾步加载 `evolve-ontology` 技能并全自动执行官方 `EvolutionSession` 状态机闭环**：
  1. **恢复或启动进化轮次**：先调用 `evolution_run_status` 检查是否存在未完结 `run_N`（有则 `resume_evolution_run`，无则调用 `start_evolution_run(parent_version=<active_version>, profile="full", max_rounds=4)`）并调用 `confirm_trajectory_sources` 确认 `.evoontology/trajectories/` 轨迹源；
  2. **70/30 冻结切分与轨迹诊断**：按时间序将新增轨迹切分为 **Evolution Pool（前 70%，用于诊断取数截断、字段极性或概念接地盲区并设计候选 `vN-c1`）** 与 **Validation Reserve（后 30%，保留用于成对实测，严禁设计阶段窥探）**；
  3. **候选构建与结构校验**：调用 `begin_evolution_round(candidate_version="vN-c1", hypothesis=...)` -> `save_version(version="vN-c1", records=...)` -> `validate_semantics(version="vN-c1")`（必须满足 `valid: true, error_count: 0, warning_count: 0`，保持 `active.json` 不变）；
  4. **独立保留池实测与门禁裁决**：在保留池上对比 `vN-c1` 与父版本并调用 `record_evolution_evaluation` 记录 `gate_input`；严格执行官方采纳硬门禁 **$\text{Accept} \iff (E_c == 0) \land (W_c > W_p)$**——通过则自动调用 `accept_evolution(new_version="ontology_vN+1")`（原子发布新版本、自动切换 `.evoontology/active.json` 为 `ontology_vN+1`、推进 `state.json` Checkpoint）-> `annotate_ontology_version` -> `visualize_ontology(open_browser=false)`；未通过则调用 `record_evolution_round` 在同一 `run_N` 内迭代下一候选或保留原版本，并在复盘战报中直接汇报本次全自动进化结果。

### 3. 防刻舟求剑与防死尺子四大禁令（Anti-Noise & Anti-Dead-Ruler Iron Laws）
1. **严守 Eye & Camera Invariant（感知进化归 EvoOntology，博弈认知进化归 `deep-analysis/wiki/` 与 Graphify 图谱）**：`.evoontology` 只是只读视网膜，其 Candidate 进化仅针对数据感知层（`Terms / Mappings / Relations / Block Constraints`、Tool 层与 Schema 层，解决看错列与漏看变盘/阵容表），**绝对禁止将比赛胜负预测或盘口战法写入 `.evoontology` JSON**；跨联赛、跨机构的做市博弈因果机制（如平博低水测谎、本土哨兵连降真防、首发前后两段式假摔震仓 `Δ_surge / Δ_revert`）统一通过本册步骤 8.5 单点沉淀至 `skills/deep-analysis/wiki/`（OKF v0.2）并同步 `graphify-out/graph.json`，且**绝对禁止将 $2.10 \to 4.00$ 或单一场次的孤立数字硬编码为死尺子！**
2. **偶发不可抗力严禁入本体**：凡因红牌罚下、意外乌龙折射、单方罢赛等突发偶发因素导致的赛果偏差，一律归为不可抗力随机方差，**绝对禁止将此类个案作为规则演化进入本体！**
3. **独立双盲验证池隔离（Validation Reserve）**：所有提出的 Candidate 补丁，必须在独立的 Validation Reserve（30% 保留池）上与 Parent 进行双盲对照测试，严禁拿训练集本身自圆其说；
4. **零负面回归合并门禁（Zero Regression Gate）**：Candidate 在独立验证集上必须同时满足：① 数据概念解析与表列接地覆盖率（`Terms & Mappings`）提升；② **历史已通过的合格任务轨迹负面回归率严格为 0%（决不能治好一个新病打翻三个旧病）**！不达标者强制判定为 Reject，宁缺毋滥，保持本体 100% 纯净度！
5. **严禁在规约或门禁中设立“强制包含去水最高概率项”的死尺子**：名义数学概率是市场表面出清价，绝不等于做市商诱买收割的最终落点。系统保留识别庄家“大热必死”、博取高赔冷门与对冲双平的完全主权；反向搏冷只需出具盘赔物理弃守证据，绝不设立任何限制推演选项的僵化概率死尺子。



RETURN_TO: 执行步骤 8.5
