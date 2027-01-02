# 03 巡检与 Evo 环境

GATE_FOR: 步骤 8.5 / 心跳巡检 / EvoOntology 环境 / 进化
RETURN_TO: 执行步骤 8.5

### 步骤 8.5：官方知识库与图谱同步（Wiki SSOT & Graphify Graph Sync）

经验单向沉淀至唯一真相源 `skills/deep-analysis/wiki/`，严禁在 `graphify-out/` 建平行错题本：
1. **OKF 生命周期、来源与信任维护（本工位唯一元数据操作归属）**：
   - **先辨触发与唯一写者**：复用赛后复盘、现有维护检查或主人要求；同批只由当前主会话写知识、索引、日志。先读取目标知识与来源，再按 [本地验证状态机](01-论文与庄家复盘.md#步骤-46待验证回检与同源合流项目策略) 判定归并、晋升或业务淘汰；不新增后台定时任务。以下元数据语义取自 OKF v0.3 §5、§7–9；业务样本门槛属于本项目。
   - **状态与过期独立**：缺省 status 为 stable；draft 表示待审，stable 表示可用，deprecated 保留历史且不作当前知识。按带时区的绝对时点比较 now >= stale_after（含等号）；到期只标记陈旧并进入复核，不自动改状态、续期或删除。读取、移位、重建索引与格式检查均不是时效复核。
   - **产出与验证分开**：实际有意义改写后记录真实 generated.by/at；verified 只记已经发生、范围明确的核对或盲测，允许早于最近产出时间。机器迁移核对不得标为预测盲测；只有主人实际确认了相应内容，才能记录 human:i0ivi0i，不得自动补签。保留未知扩展字段，时间值使用 ISO-8601 且带显式 UTC 偏移。
   - **来源、使用与观测窗口**：每项来源保留可追溯 resource，脚注标签对应 sources[].id；来源内容实际变化才更新 last_modified。usage_count 只统计 usage_window 内真实可核实的使用，修改卡、一般触发或重命名不自动加数；无统计凭证不改计数或窗口。
   - **复核与续期**：源材料变化或到期时核对证据、适用边界和已有验证；复核实际完成且按本地策略有新有效证据时，才记录验证并决定新的绝对到期时点。资料不可得则注明未复核原因，保留原到期值与陈旧标记，不新增背书。
   - **归并与退役可追溯**：同机理候选归并、转正或业务淘汰按本地状态机办理；deprecated 卡保留原文件、原因与适用的替代指针，退出活跃推荐。候选移出活跃池前，在日志保存泛化内容、状态、原时点、样本摘要、淘汰／归并原因与去向，不只删除一行；不将到期本身当作反证。
   - **知识使用回看**：复用当期赛前卡与实际读取内容，按 [分析工位 3](../../deep-analysis/SKILL.md#工位-3wiki-稀疏激活门与-okf-v03-消费核对) 核对采纳、反证排除与缺证原因；在已检查范围确无适用场景才这样说明，无记录写“不明”。长期未引用先查场景、数据和导航，旧路径按既有迁移日志核对，不强用、不删卡或补造历史。实际观察仍留原卷宗，只将已证实的泛化知识修正归并至 Wiki；有入口、有使用依据和有预测增益分开报告，不新增台账。比较新旧方法时按 [论文复盘](01-论文与庄家复盘.md#1-论文应用回检) 的既有评估方法，预先固定版本、同一信息截止及样本选择；缺公平对照只报过程观察，已知答案重放不称盲测，单场不能支持累计 CORP 校准结论，后验建议与 e-进程信号见 [贝叶斯与e-进程](../../deep-analysis/wiki/evaluation/bayesian-updating-and-eprocess-tracker.md)，不代替因果审计。
   - **步骤 8.5.1 · OKF v0.3 确定性生命周期闭环（`okf_lifecycle.py`，替代手工操作）**：
     1. **日常赛后单行同步**：在步骤 3.6 `sync_day_ledgers` 完成后，直接执行：
        `py -3.13 skills/post-review/scripts/okf_lifecycle.py --sync-day {D}`（历史库首次抗洗白回填或全量重算用 `--backfill-from-ledger`）。
        - **诚实计量与抗洗白门禁**：基于真实完场赛前契约卡与 `data/bayesian_tracker.jsonl` 刷新 OKF §5.1 合规来源 `local_bayesian_ledger`（`usage_count` + 顶层 `usage_window`）；仅对当日有真实采纳（`primary`/`residual`，排除纯影子）、`cutoff_time >= generated.at`、`HEALTHY` 且改写后采纳样本 `>= 3` 的战法追加 `by: "process:post-review-okf-audit"` 与 21 天 `stale_after`；0 样本、失手或漂移告警卡仅记 `wiki/log.md` 不洗白；**严禁自动写 `human:`**。
        - **原子写盘、官方严格校验与防泄漏审计**：仅重建 frontmatter 并字节级保留正文与未知键，倒序追加 `wiki/log.md`（无 frontmatter），写盘后自动跑官方 `validate.py --strict`（`--validate`），失败全量回滚；可用 `--status-summary`（直调官方 `scan.py --json`）与 `--audit-leaks`（剥离 DOI/URL 后拦截 `playbooks/` 与 `drafts/` 元数据及 `verified[].method` 内 7 位 `matchId`/比分/队名）随时审计。
     2. **日更资格与风险**。`sync_day_ledgers.primary_ab_eval` 及其 `high_conviction_track` 是全库配对诊断，按 `by_status` 分看新旧卡。当日回验只用 [步骤 5](02-报告与记忆.md)。核心领先、物理依据带来的收益或全库汇总均不能证明数学层获准或全量提准。
        - **资格**。按 `qualification` 分报残差、VA/Mondrian、BMA 及组合的评估状态，结合 `residual_health.health_state` 核对整体状态与是否过期。日更后的资格仅影响后续批次，不回填赛前权限。缺回执标未核验。核查 `health.alerts.stale_playbooks`、`market_vector_drift_warnings` 与训练状态，疑似过拟合、欠拟合或漂移须追查原因。仅凭健康摘要不能填 CORP 或认定获准。
        - **使用与休眠**。`primary_accounting.engines` 列当日逐层可用、获准、非零贡献、改变方向、被拦。`primary_accounting.alerts` 截至该销售日，`engine_activity` 反映全库。当前策略只计已核实、非已知答案且该层可用的批次，按销售日去重。连续两个可评批次同一项 `authorized` 或 `changed_primary` 均为零，报 `ENGINE_DORMANT_ALERT` 并列层、批次和归零项。无机会记 `N/A`，重跑不累加。后续可评批次重算，条件消失解除。只提示复核数据、资格与反证，不自动改权或为消警强行改选。
     3. **战法正文演化提案与审批收口闭环（严禁算法自动改写 `stable` 正文）**：
        - **稳定战法边界**。`draw-compression-lock`、`false-favorite-trap` 只说明适用条件、因果解释和 `not:` 反证。按赛前引用分别核查采纳、反证排除与缺证，记录来源。不另设首选权重，不因模型获准移除反证。正文禁写场次标识、队名或比分。未通过下列提案、验证与审批的调整仅记待验证项，保留原文。
        - **建卡 / 同源归并（`--propose-delta`）**：当贝叶斯/e-进程触发 `PROMOTE_RECOMMENDED` / `STRONG_EVIDENCE` / `DEPRECATE_RECOMMENDED` / `DRIFT_ALERT`、三元诊断报 `UNDERFITTING_SIGNAL` 或跨 `>= 3` 个不同销售日 `meta.md` 复现同机理 `Gap-1/2/3` 时，复盘代理经标准输入运行 `py -3.13 skills/post-review/scripts/okf_lifecycle.py --propose-delta --proposal-stdin`：脚本校验论文 ID 存在于 `nineteen-papers-execution-matrix.md` 及触发凭证后，在 `skills/deep-analysis/wiki/drafts/` 生成或同源归并 `status: draft` 提案卡（不改原 `stable` 正文）并刷新 `drafts/index.md` 与 `wiki/log.md`。
        - **盲测 + Walk-Forward 门禁与审批收口（`--finalize-proposal`）**：仅当产出合规零回归盲测 + 全仓严格时间序列 Walk-Forward 回测回执 JSON（须含 `frozen_match_ids >= 3`、`pre_post_primary_non_regression: true`、`delta_brier <= 0`、`delta_log_loss <= 0`、`blind_cutoff_verified: true`、`walkforward_gate_passed: true`）并获主人明确审批后，代理先用 `edit_file` 对目标 `stable` 正文作最小增量修订，再执行：
          `py -3.13 skills/post-review/scripts/okf_lifecycle.py --finalize-proposal <proposal_path> --blind-test-receipt <receipt_path> [--human-approver i0ivi0i]`
          脚本核验回执后递增目标卡 `generated.at`（显式传 `--human-approver i0ivi0i` 升格 `human-reviewed`，未传依 OKF §5.3 回落 `unverified`）、将原提案卡保留在 `drafts/` 并转 `status: deprecated` + 带前导 `/` 的 `superseded_by: "/playbooks/<slug>.md"`、倒序写 `wiki/log.md`、过官方 `--validate` 并输出 `graphify_sync_required: true`，随后按下项触发官方 Graphify 增量同步。
     4. **四场行为盲测**。主会话预先锁定两场潜在纠偏与两场热门保护，不择优替换。独立新上下文只收本册 M1 核准的原始赛前快照与截止，隔离赛果、旧结论、组别与后验战法。按 M1 核实绑定原件的 `fetched_at`、`db_sha256` 与截止，走官方 EvoOntology 只读取证。逐场先冻结选择及依据，再揭晓并核对任务终态、宿主轨迹与禁读项命中数 `FORBIDDEN=0`。仅实际中止的任务按 M1 标 `interrupted`。
        - **分组核验**。逐场对照新旧首选、支持证据、是否改选、拦截原因和得失。浅盘不动、热门零低水且欧指热门走弱时，若独立证据支持平局或冷门且获准修正满足裁决条件，应能纠偏。热门低水防守仍在、欧指同向且有独立依据时应保留，只有低赔则未核实。条件未触发报未覆盖，不强翻，不按答案调参。
        - **结论边界**。缺真实采集凭证、信息隔离失效或已知答案只记普通复演。四场任一缺项均不报盲测通过。不封正式卡、不写生产账、不入训练。盲测只检验行为，不代替全库 Walk-Forward、独立晋升或全量增益验证。
   - **单向收尾**：知识、候选池与受影响索引／日志一次核对后，按下项同步图谱；实际未发生的样本、盲测、来源更新或人工审核均不写。知识库保存领域知识和状态，不回抄本操作手册。
2. **图谱维护（Graphify 官方流程，唯一更新入口）**：核心规约、Skill、`wiki/` 或论文修改收尾时，调用官方完整提取入口 `graphify extract .`，由 Graphify 复用增量清单与缓存、调度已配置模型后端并生成图谱；不等 Git 提交，也不逐文件重复触发。需要宿主模型时使用已安装的官方 Graphify Skill 增量入口（Codex 为 `$graphify . --update`），完整遵循其流程并如实说明所用方式。范围遵循 `.graphifyignore`，排除比赛快照与运行态文件。
   - **触发边界**：`graphify update` 与 Git hooks 只更新代码结构；官方 Watch 对文档只写 `needs_update` 标记，不能替代语义提取。不新增常驻脚本或定时任务。
   - **职责与验收**：检测、语义提取、去重、合并、聚类、缓存／清单及导出归官方流程；项目只负责调用与验收，不另写刷新器、不自行拼接节点或补写成功标记，不用零散底层库调用代替完整入口。核对官方完成状态、本批来源覆盖、文件指纹及检索的 `source_file/source_location`；不得用图谱修改时间或节点数宣称全部最新。
   - **查询与失败**：MCP 查询显式传当前项目绝对路径 `project_path` 与 `demote_docs=false`。认证、截断或提取失败时保留旧图、列明未完成来源与原因，不原样循环重试，不删现有 HTML 与报告。
3. **诚实证据链（Honesty Rules）**：引述论文原句或战法必须附真实 `source_location` 与 `[^source_id]`（如 `source_location: "skills/deep-analysis/wiki/features/asian-handicap-euro-mapping.md#L262"`、`skills/deep-analysis/wiki/features/bookmaker-io-and-biases.md#L69`、`skills/deep-analysis/wiki/evaluation/corp-calibration-decomposition.md#L125`），杜绝幻觉引用。

## 心跳与主动巡检补漏（Heartbeat & Patrol，唯一 SSOT）

> 巡检读取实时北京时间与每日卷宗，按实际场次与投递回执检查。补漏抓取独家调度 `match-scraper` 礼貌排队（单域名单并发），禁临时脚本。先查同批是否有 Cron/子任务在跑，禁止轮询或重复启动；永久缺失资料记「已完成但部分指标不可评分」，不伪造旧证据。阶段 2 Worker 超时与恢复归 `skills/deep-analysis/references/04-Worker可靠性协议.md`。

### 1. 心跳 vs Cron 使用边界

- **心跳（巡检）**：批量检查未完成项、数据更新、动态复核与赛后补漏；用户主动要求时不等待下一次巡检。
- **Cron（可选保底）**：定时任务只负责发现未完成与新数据，不决定能否接单；用户主动指定比赛时立即执行。
- **保持安静（HEARTBEAT_OK）**：巡检无新资料且无待办时保持安静；用户主动要求时照常接单，不以时钟拦截。
- **Worker 阻断边界**：发现 `【Worker阻断诊断】` 只核对过程事实与待办，不当契约卡、不重建预测、不入分母；安全时仅续该场。

### 2. 自动巡检补漏清单（不限制用户主动重推）

#### ① 赛前分析补漏清单
- **触发**：收到用户指定、发现未完成场次或检测到新数据；不按固定时刻、销售截止或距开球剩余时长筛选。
- **状态机**（单读 `data/{销售日}/meta.md`，`<=2026-11-24` 历史旧日若 `meta.md` 无业务段则只读兼容旧 `journal.md`）：有 `## 跳过分析` → 跳过；有 `## 推荐` → 按 [M1 状态分流](#3-m1-原生绑定与探针步骤零终端零轮询) 核对缺项、迟到交付或赛后审计，不自动新开赛中分析；仅有赛程表 → 非零场续阶段 1/2（零场需核实零场凭证后跳过）；已有全部 `cards/{matchId}.yaml`（或 `## 深度分析索引`）但无 `## 推荐` → 续阶段 3；什么都没有 → 全流程。涉及取数均先过 M1 状态分流。

#### ② 数据更新后的动态复核补漏清单（随时可触发）
- **触发**：用户要求、收到新赔率/首发/伤停，或检测到物理 `.db` 更新；不要求距开球特定分钟数。
- **双轨刷新**：先按 M1 状态分流确认本批允许刷新，再执行：
  - 核查正式首发与终盘剧烈异动，经 `match-scraper` 礼貌排队重抓并**原子更新唯一物理存证 `data/{销售日}/{matchId}.db`（七表、0 视图；停旧 Task 后新签复核 `task_id`，禁重写人类简报 `.md`）**；
  - 经 EvoOntology 语义通道重跑 6 个标准 SQL 并结合原契约卡复核，输出【维持原判】、【微调修正】或【物理熔断】；抓取或校验失败置顶报警并记待办，绝不伪造记录。

#### ③ 赛后复盘补漏清单（当前已暂停自动触发）
- **暂停开关**：**智能自动复盘已暂停**。定时巡检仅可记录/提醒「有新完场待复盘」或「待办未销账」，**严禁自动启动 `post-review`、严禁自动入账或修改三账/`04` 总表**；日常查比分与红黑仅走 `match-scraper --mode scores` 快查。
- **按需执行**：仅当主人明确口头指定「复盘」及目标场次（或全量复盘）时，才按原销售日启动 `post-review`（指定单场或多场时传入 `settle_day.py --match-ids id1,id2`，仅做指定场次审计/结算/dry-run 渲染，不覆写整日 `meta.md` 或误记整日 `04` 总表）；全量复盘完成后再销账原日待办。

## EvoOntology 环境绑定、Task 级真实路径快照与探针（唯一 Owner）

> 本节是 EvoOntology 环境绑定的唯一 Owner；`match-scraper` 只交 `.db`，`deep-analysis` 只消费已签发 `task_id`。

### 1. 官方真实路径直连（禁可变硬链接别名）
- 严格遵循 `ruc-datalab/EvoOntology` `workflow.py`（`start_task` 锁定 `task["data_source"]` + `execute_query` 以 `?mode=ro` 打开）：直接绑定物理路径 `{CURRENT_WORKSPACE}/data/{销售日}/{matchId}.db`。
- **严禁 `data/.evo/current.db` 等可变硬链接/软链接**：同 inode 写入会污染历史原件并绕过 `source_key` 防串门校验。

### 2. 赛前 M1 单写者查重、批量单次验身与并发边界
进入本节首轮前先过[可靠性协议 §2 的能力核对](../../deep-analysis/references/04-Worker可靠性协议.md#2-派单前核验去重与看数异常处理)。
- **单写者批前必检与批内标记**：M1 改写 `.evoontology` 全局指针与 `project.json` 仅由唯一主会话顺序执行。**每次新批开始（写入 `[进行中]` 或调用 `configure_ontology_project` 前）必须无条件单次调用** `ontology_workflow_status(workspace)`（仅 1 次，禁轮询）核查是否存在其他并发会话或心跳残留的 `running` Task（全新检出仓若因 `.evoontology/project.json` 未落盘返回 `Missing EvoOntology project context`，视同空初始态 `running_tasks == []`）；若发现活跃未知 `running` Task 或归属冲突，立即停线汇报 `host_failure` 且**不写入** `[进行中]` 占位行，严禁强抢。
- **批前只读先验，第 2 轮起再写 `configure_ontology_project`（消除写前读竞态 + 流水线交叠预建）**：每个批次/销售日首轮**仅允许并发展开两项只读调用**：`ontology_workflow_status(workspace="{CURRENT_WORKSPACE}/.evoontology")` + `validate_semantics(workspace="{CURRENT_WORKSPACE}/.evoontology")`（无需按 N 场重复调用 `validate_semantics`）；确认无未知 `running` Task 后，再于**第 2 轮**起向 `data/{销售日}/meta.md`（`<!-- SCRAPER:SCHEDULE:END -->` 下方）写入本批 `[进行中]` 占位行（写完批即清除或替换为索引）并调第 1 场 `configure_ontology_project`。由于官方 `start_ontology_task` 会在启动瞬间把当前 `project.json` 的 `data_source` 与 `ontology_version` **值拷贝快照**进该 `task_id` 对象，故第 $k$ 场 `start_ontology_task` 返回后，**下一轮即可同轮并发执行第 $k$ 场 `ev_m1_probe` 与第 $k+1$ 场 `configure_ontology_project(replace=true)`**（不会覆盖已启动旧 `task_id` 的绑定源，节省 $N+1$ 轮串行等待）；全部签发后再派发阶段 2 并行只读（禁轮询），按工单锁死 `db_sha256`，临盘重抓前必先结束旧 Task。

### 3. M1 原生绑定与探针步骤（零终端、零轮询）
0. **取数前状态分流（主会话执行，唯一规则归属）**：先核实任务目的，再用进货工位的赛程／状态凭证核实比赛状态。常规预测、重新分析或刷新重推，尽量抓取较新数据，按本批实际采集截止重新签发，不自动沿用旧卡截止；未开赛标赛前，已开赛标开球后发布，完场标事后复演，不计赛前预测。历史测试、盲测或明确指定过去时点的复演才固定原快照；赛后对账保留原预测，不重写历史。状态不明先核实，不把已开赛或完场自动当成历史测试；新资料不得覆盖历史测试原件。盲测核实状态时不读取或传递目标赛果，未见答案且采集与信息隔离凭证齐全才称盲测；已见答案标复演，缺证如实说明。
1. 确认 `data/{销售日}/{matchId}.db` 已过 `GATE_FINAL`（七表、0 视图）并计算 `db_sha256` 冻结原件（文件创建/修改时间在普通重推仅作文件新旧快查，不替代真实 `fetched_at`、回执或比赛开球时间）。
   - **本批信息时点（唯一签发归属）**：`work_order.evidence_cutoff_at` 是本批资料的信息截止，不是接单时间窗口。常规分析与刷新重推采用本批全部取数完成后的真实冻结时点，不沿用旧卡截止；现有最终报价不因报价日期早于今天而自动失效，无新报价时照实使用已知最终报价。固定过去时点的测试／复演采用指定截止；未指定时沿用原卡截止，无原卡则用原快照的真实采集时点，缺凭证不补造。时间用带显式时区的 ISO-8601，不用距开球小时数限制接单。
   - **快照采集凭证**：复用进货回执中绑定该 `db_sha256` 的原始 `fetched_at`，以本批输入最晚的真实采集时间填写 `method_notes.snapshot_captured_at`；禁止用文件修改时间、最大变盘时间或当前时间补造历史采集凭证。历史盲测要求采集不晚于目标截止；**缺独立 `fetched_at` 回执只是不准宣称严格合规盲测通过，严禁借此卡死停工或拒绝派单——历史归档防退化复测直走下方第 5 步「历史归档探针」（`method_notes.snapshot_captured_at: null`）并诚实标注为归档隔离复测，不把事后资料伪装成旧快照。**
   - **发布阶段**：`method_notes.analysis_phase` 保留 `prematch`（赛前）或 `live`（开球后发布）以隔离统计，不切换报价来源。只核验身份、开球时间和赛程状态，无需查比分；工单不传比分、赛况或结果。历史盲测与已见答案仍按上方分流，取价统一遵循 [分析工位 §2.2](../../deep-analysis/SKILL.md#22-七条生产规范-sql时点口径与索引)。
   - **签发与留痕**：每份绑定快照在 M1 统一验收一次固定凭证并随工单交付，Worker 按 [分析工位1与2](../../deep-analysis/SKILL.md) 执行一次绑定核对后渲染七查询（快照、截止、阶段或本体版本变化须重新签发，不改旧 Task 绑定，并保留派单前与封存前哈希核对）。最终卡复用 `data_ref.odds_cutoff` 保存信息截止，原 `research.odds_companies_time` 保存阶段、采集时点与来源指针；不增加数据库列或平行台账。
2. **先复用已签发凭证**：仅在本场有效 `task_id`、`ev_m1_probe` 与契约卡齐全，且阶段、快照、截止、哈希与本体版本均匹配时复用（按 `04-Worker可靠性协议.md` 核对；普通重新分析尽量刷新，不因旧卡已完结而跳过），**禁止调用总表轮询或按场重复建入口**。
3. **验证激活本体（整批 1 次）**：`validate_semantics(workspace="{CURRENT_WORKSPACE}/.evoontology")` → 确认 `passed: true`、`errors: []` 与 `version`。
4. **独占绑定与同步 Workload（每场串行）**：
   - `configure_ontology_project(workspace="{CURRENT_WORKSPACE}/.evoontology", replace=true, project={"schema_version": 1, "mode": "rolling_trajectory", "data_source": "{CURRENT_WORKSPACE}/data/{销售日}/{matchId}.db", "workload_source": {"type": "project_workload"}, "evaluation": {"type": "llm_judge"}, "boundary": {"strategy": "rolling_trajectory"}})`（Windows 盘符统一大写如 `D:/...`，与 `workload/questions.json` 严格一致，防 `start_ontology_task` 报不同数据源）；
   - `prepare_ontology_workload(workspace="{CURRENT_WORKSPACE}/.evoontology", questions=[{"question": "读取比赛 {matchId} 七表开球前且不晚于信息截止的非滚球变盘时序", "topics": ["比赛信息", "欧指", "亚盘", "大小球", "变盘", "阵容", "伤停"]}], supplied_only=true, include_history=false)`，取得绑定本场 `.db` 哈希的 `questions[0].id`。
5. **启动 `task_id` 与首条身份暨固定凭证探针（`ev_m1_probe`）**：
   - `start_ontology_task(workspace="{CURRENT_WORKSPACE}/.evoontology", question_id=returned_question_id, batch_id="{销售日}_{matchId}")` 取得 `task_id`；
   - **标准探针（具备阶段 1 `snapshot_captured_at` 采集回执时）**：`execute_ontology_query(workspace="{CURRENT_WORKSPACE}/.evoontology", task_id=task_id, event_id="ev_m1_probe", query="SELECT 比赛ID, 主队, 客队, 开球时间, 销售日 FROM 球队基本情况 WHERE 数据类型 = '比赛信息' AND julianday('{evidence_cutoff_at}') IS NOT NULL AND julianday('{snapshot_captured_at}') IS NOT NULL AND julianday('{snapshot_captured_at}') <= julianday('{evidence_cutoff_at}') AND julianday(开球时间 || '+08:00') IS NOT NULL AND '{analysis_phase}' IN ('prematch','live');")`（同一探针统一验收固定时点、采集不晚于截止、合法开球时间与阶段枚举，仍只查 1 行 `5` 列身份，不新增调用或返回列）；
   - **历史归档探针（旧归档原件缺独立阶段 1 `fetched_at` 回执、依上文 L72 严禁补造 `snapshot_captured_at` 时）**：省略 `snapshot_captured_at` 两项条件，执行 `SELECT 比赛ID, 主队, 客队, 开球时间, 销售日 FROM 球队基本情况 WHERE 数据类型 = '比赛信息' AND julianday('{evidence_cutoff_at}') IS NOT NULL AND julianday(开球时间 || '+08:00') IS NOT NULL AND '{analysis_phase}' IN ('prematch','live');`（仅用于已标注非盲测的历史归档复演，仍严格核验身份、有效截止与阶段枚举）；
   - 确认 `status == "ok"` 且 `result.truncated == false`（或同 `event_id` 合法 `already_recorded` 且 `result_truncated == false`），返回恰好 1 行（无效凭证／未替换占位符／采集晚于截止返回 0 行）且 `比赛ID/主队/客队/开球时间/销售日` 与工单及 `db_sha256` 吻合方可签发；不符即失败闭合本 Task 并停线。
6. **签发 M1 凭证**：将 `(销售日, matchId, homeTeam, awayTeam, kickoffTime, db_path, db_sha256, ontology_version, task_id, evidence_cutoff_at)`、上列 `method_notes` 时点与阶段凭证及探针结果随工单交付阶段2；派单前与封存前复核哈希。

### 4. 七表/字段变更与运行态提交边界
- **重抓/改表**：七表结构不变时临盘重抓须先闭合旧 Task 再签新 `task_id`；`ALTER/DROP/RENAME` 时须同步更新 `mappings.json` / `evidence.json` 后跑 `validate_semantics` 与真实探针。
- **Git 边界**：可提交 `active.json`、`versions/*`（`evidence.source` 用逻辑名）；**严禁提交** `project.json`、`state.json`、`workload/questions.json`、`tasks/`、`trajectories/`、`reports/`、`visualizations/`、`evolution/`。

## 官方 EvoOntology 自进化闭环与防噪音立宪

### 1. 官方任务轨迹核对（只读）
复盘按 `skills/deep-analysis/references/03-裁决与交接.md` 核验契约卡内的 Task 身份、`data_ref` 覆盖凭证与完成回执；历史完成回执丢失时用卡内 `data_ref.task_completion` 原参数幂等重放 `finish_ontology_task` 取回，严禁裸读轨迹 JSON、禁止补造工具结果或拿汇总计数字段充当单场证据；缺原参数或覆盖凭证标 `[赛前证据不足]`。

### 1.1 工作区挂起任务治理（Stale Task Integrity per `workspace-integrity.md`）
仅当 `meta.md`（或历史旧日 `journal.md`）记录与现场疑似冲突或需清理遗留挂起任务时，才调用官方 `ontology_workflow_status` 检查是否存在残留 `running` Task；严禁删底层任务文件，也不把其他并发批次的活跃任务当遗留任务。核对 `meta.md` 与归属确认确为已中止旧任务后，仅闭合对应 `task_id`（`finish_ontology_task(status="interrupted")`）；归属不明先阻断环境切换或演进。**`finish_ontology_task` 的 `final_answer` 严格限制 `<= 2048 B`（外层指针回执 `<= 3 KB`）**，防止后续 `ontology_workflow_status` 溢出 `46 KB`；若发生溢出截断，最多允许 **1 次** 有界尾读/状态核查。

### 2. 进化门禁唤醒与全自动自进化闭环（`evolve-ontology`）
复盘末尾必须调用 `evolution_status(workspace="{CURRENT_WORKSPACE}/.evoontology")`：
- 样本未达标（`new_trajectories < 30`）：记录当前累积进度（如 `新轨迹: X/30 场，距上次 Checkpoint: Y 天`），防止仅因跨过 7 天但样本不足 30 场而触发欠采样空转；
- 样本达标（**`evolution_due: true` 且 `new_trajectories >= 30`**，无需苦等 7 天时间锁）：无需等待人工指令，立即加载 `evolve-ontology` 全自动执行 `EvolutionSession` 闭环：
  1. **恢复或启动轮次**：`evolution_run_status`（有则 `resume_evolution_run`，无则 `start_evolution_run(parent_version=<active_version>, profile="full", max_rounds=4)`）+ `confirm_trajectory_sources`；
  2. **70/30 冻结切分**：前 70% Evolution Pool 诊断取数截断/极性/盲区并设计 `vN-c1`；后 30% Validation Reserve 严格保留（设计期禁窥）；
  3. **候选构建与校验**：`begin_evolution_round(candidate_version="vN-c1", hypothesis=...)` → `save_version` → `validate_semantics(version="vN-c1")`（必须 `passed: true`、`errors: []`，保持 `active.json` 不变）；
  4. **独立保留池实测与采纳**：`record_evolution_evaluation` 记录 `gate_input`，严格执行 **$\text{Accept} \iff (E_c == 0) \land (W_c > W_p)$**——通过自动 `accept_evolution(new_version="ontology_vN+1")` → `annotate_ontology_version` → `visualize_ontology(open_browser=false)`；未通过则继续同 `run_N` 迭代或保留原版并汇报。

### 3. 防刻舟求剑与防死尺子五大禁令
1. **严守 Eye & Camera Invariant**：`.evoontology` 仅进化数据感知层（`Terms / Mappings / Relations / Constraints`），**绝对禁止将胜负预测或盘口战法写入 `.evoontology` JSON**；博弈规律统一入 `skills/deep-analysis/wiki/`（OKF v0.3）与 Graphify，禁硬编码孤立数字死尺子。
2. **偶发不可抗力禁入本体**：红牌、乌龙、折射、罢赛属随机方差，严禁入本体或战法规则。
3. **独立 30% Validation Reserve 隔离**：严禁拿训练集自圆其说。
4. **零负面回归门禁**：Candidate 必须提升感知覆盖率且 **历史合格轨迹负面回归严格为 0%**，不达标即 Reject。
5. **禁设强制选最高去水概率的死尺子**：名义概率非庄家收割落点，保留识别大热必死与博取高赔冷门的主权，只需出具盘赔物理弃守证据。

RETURN_TO: 执行步骤 8.5
