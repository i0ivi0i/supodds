# 阶段 2 Worker 可靠性协议

本册是**分析 Worker 生命周期的唯一操作真相源**。阶段 1 进货 Worker 仍归 `skills/match-scraper/references/worker-orders.md`；`03-裁决与交接.md` 仍独占 `announce`、官方回执验签和单场热封存。主会话只负责监督、派单和写卷宗，不替 Worker 调用每个分析工具。

## 状态与回执

- 批次：`prepared -> dispatching -> draining -> complete | incomplete`。请求场次未全部封存有效卡时只能是 `incomplete`。
- 单场：`not_started -> dispatched -> running -> ready_to_seal -> completed`；失败时进入 `retry_pending` 或 `blocked`。`ready_to_seal` 是 Worker 的定稿交接，主会话完成官方终态和封存后才标 `completed`；`blocked` 不得生成卡。
- `N <= 2` 的主会话直推与 `N >= 3` 的宿主原生子代理使用同一协议；每个子代理只接一场，不嵌套派单。

阶段切换和终态只传紧凑 `worker_receipt`，不传长篇推理、全量卷宗或原始 SQL 结果。它与现有 `announce` 分开，不能压缩或改写 `card_version: 3`：

```yaml
worker_receipt:
  matchId: "..."
  batch_id: "..."
  attempt: 0
  task_id: "task_..."
  db_path: "data/{销售日}/{matchId}.db"
  db_sha256: "..."
  ontology_version: "ontology_..."
  state: "running | ready_to_seal | retry_pending | completed | blocked | not_started"
  phase: "接单 | 看数 | 推演 | 落槌 | 交接"
  last_success: "动作与实测时间；没有则写未开始"
  last_tool: "工具名、event_id、返回状态；没有则写未调用"
  error_class: "none | input_error | tool_error | data_constraint_error | worker_timeout | host_failure"
  error_detail: "具体原因；不可观测则写未知，不猜根因"
  heartbeat: "active | unknown | missing"
  coverage_state: "present | valid_empty | missing_or_error"
  retry_count: 0
  disposition: "继续 | 仅重试本场 | 已封存 | 已阻断"
```

封卡时将这份精简 `worker_receipt` 保存到 `announce.memory_summary.data_ref.worker_receipt`；主会话在同一次封卡补丁中将状态由 `ready_to_seal` 更新为 `completed`、处置更新为 `已封存`，其余内容保持原样。旧卡没有该字段时标「历史回执未留存」，不得补造。

工单锁定 `(销售日, matchId, 主客队, 开球时间, db_path, db_sha256, ontology_version, task_id)`；`task_id` 即卡中 `evo_task_id`，规范化后的 `db_path` 须与官方 `data_source` 指向同一文件。初次 `attempt=0`，整场重试 `attempt=1`，全场最多一次且使用新 Task。参数或 SQL 错误先按原生返回修正当前调用；修正 SQL 或范围用新 `event_id`。响应丢失时才按官方幂等能力以原参数取回原事件，不把错误旧事件当新执行。回执保留真实最后成功动作、事件与原时间；补交接不将旧事件改成新核验时间。

## 派单与看数

核销发现本场端点数据缺项时，主会话先核对阶段 1 采集回执，并把已有来源空项凭证原样附在工单正文后（不新增工单字段，格式沿用 `skills/match-scraper/references/worker-orders.md`）；仅按 `01` 规则将其核记为 `valid_empty`。无凭证或疑似漏采时，只将该场退回 `match-scraper` 核对原回执/JSONL；必要时按其现有缓存与刷新规则定向补抓，不重跑整批。仍无凭据则 `blocked`。Worker 不得重复查询同一缺项或自行判空；补抓若改变数据库，须按新哈希重新完成 M1，不在旧 Task 上换源。

派单、M1 重建或恢复前，先按本批、本场、当前尝试、Task、源哈希、本体版本及已有 `analysis_version` 核对卷宗和宿主回执，择一推进：已有完整有效封存则 no-op；已有完整定稿或待终结对象则直接补官方终态或封存；仅缺交接片段则从原结果补该段，合并原对象，不重写裁决、不新派整场。仍在运行则续原 Worker；缺失事实才补对应取证。无法取得原文或完整证据时阻断，不能让新 Worker 凭记忆重造。用户主动重推形成新批并默认刷新，不复用旧批完成状态。

主会话派单前核对工单、真实 `.db` 的哈希、M1 身份探针、Task 返回的固定数据源/版本及必需字段；Worker 缺预建 Task 不得自行 `configure/prepare/start`，交回 M1 owner。不一致时按 `input_error` 停本场，不盲重试。不同 Task 可并行只读；同一 Task 的语义接地、查询和终态事件串行调用。Worker 接受两种官方成功回执：初次 `status == "ok"`，或同一观察重交后的 `status == "already_recorded"` 且嵌套事件原始 `error == false`、原始结果无 `error` 且 `truncated == false`；轨迹预览 `result_truncated == true` 不能冒充实时完整结果。修正后的新查询用新 `event_id`；原查询同 ID 重交只能查原记录，不能无限循环。错误、截断、串场或缺回执不得变成 `completed`。

已终结 Task 不执行新查询；官方完成原文及覆盖凭证足够时只恢复交接。不足时由原 owner 按 M1 和代际围栏决定重建或阻断，不从底层任务 JSON 补取。宿主已核实的 Shell、工具路径、不可用命令和授权边界随工单内联，Worker 不反复试探 `jq`、跨 Shell 桥接或在 Evo 中执行授权外 `PRAGMA`。

`finish_ontology_task(status="completed")` 只在十步定稿、完整覆盖核销后调用；中断关闭按下方“单场恢复”，不要求先生成成功卡。Worker 先回传 `ready_to_seal`、定稿的 `announce`、与 `decision` 一致的完整 `final_answer` 及成功查询覆盖回执；主会话将精确的 `final_answer` 和提交状态保存在卡内 `data_ref.task_completion`，并在卷宗写入**待终结状态**（原样保留卡与 Worker 回执，明确标记未封存、不计卡、不对外发布），再按原文调用 `finish_ontology_task`。官方回执与工单、哈希、Worker 回执和卡片一致，才在**单独一次补丁**中将状态替换为本场完整卡并标 `completed`；保留卡内的精确提交参数供恢复与复盘重查。验签细节只按 `03-裁决与交接.md`。

## 宿主监督与超时

宿主必须提供可返回的有界等待或查询能力，并由主会话在长任务期间按该能力报告真实进度；没有可有界返回的能力时，**派单前**报 `host_failure`，不启动一个无法监督的批次。期限取宿主可配置的有界等待策略，不在足球规则中写固定分钟数；正常推理仍保持原配置的高档位。

可观测进度时，Worker 在派单、阶段变化、工具返回和终态给出简短回执；只有宿主实际提供活跃信号才标 `heartbeat: active`。宿主无进度流但有有界等待时标 `unknown`，主会话按等待回合报告“仍在等待，当前阶段未知”，不得伪造心跳；真正缺失的预期信号才标 `missing`。正常内部回执不刷屏，长时间等待也不能无声。

单次有界等待到期、查询状态或催进度，只结束本次等待，**不得**发送宿主中断/取消信号；主人明确要求停止，或期限/宿主故障已进入单场恢复时，再按下方代际围栏处理。

等待到期先区分：只是本次轮询到期、宿主仍确认 Worker 活跃，则继续下一个有界等待；本场总期限到期、Worker 确认失联或宿主失败，才停等并说明触发条件、已等待时长、最后成功动作、最后工具及未知点。不能把猜测的网关断流写成已证实根因。

## 单场恢复

工具可恢复错误或确定的本场超时，才可消费一次**整场**重试。先按下方围栏和中断意图规则结束该场旧任务；旧任务无法确认终态则标 `blocked`，不得让两个尝试同时写同场结果。原始任务的迟到回执作废，不得封存，也不得误中断其他场。通过 `post-review` 的 M1 owner 为本场重新绑定并探针，签发新 `task_id` 后只重派本场紧凑工单；不重跑其他比赛、批次或抓取。

重试预算在主会话启动 `attempt=1` **之前**，先单独写入当日 `journal.md` 的 `## 深度分析` 下本场短状态行，记录 `(销售日, batch_id, matchId, attempt, task_id, 触发原因)`；重启先查此行，不能再次消费预算。定稿后将此状态更新为待终结状态，成功时按 `03` 一场一补丁替换为完整卡；失败时替换为阻断诊断。状态不是已封存卡，不计入卡数。

任何失败先归类 `input_error / tool_error / data_constraint_error / worker_timeout / host_failure`。输入不符和数据约束阻断不能盲重试；第二次工具错误、再次超时或不能取得完整回执，终态为 `blocked`。健康场次继续运行，主会话可并行接收回执，但必须逐场串行写卷宗。**任何宿主中断或超时恢复先做代际围栏**：必须由宿主确认旧 Worker 已停止且在途调用已返回或取消；无法确认时，不得续做、终结旧 Task、重抓该场或新建同场 Task，直接保留 `blocked`。其他任务仍可继续，新的共享配置绑定仍须满足 M1 独占条件。确认无在途写入后，先把中断意图、`task_id`、最终状态和完整 `final_answer` 写入卷宗，再用完全相同的参数调用 `finish_ontology_task(status="interrupted")`；响应丢失时重复同一调用，官方相同终态应幂等返回，直到取得官方回执或明确阻断。存在待终结状态时同样先核对任务身份、源哈希和原样保存的完整 `final_answer`，再幂等重放 `status="completed"`；回执不一致、缺失原文或官方终态不可核验时阻断，绝不猜测或补造。其他未封存场次按旧任务与预算只续本场，不重派整批。

## 单写者与交付

只有本批本版**已封存的完整卡段**计入卡数，不按待终结对象中的 `card_version` 字符串计数。`analysis_version` 沿用卡中实际分析时间版本；历史有效版本保留，旧 Task 或迟到结果不覆盖当前尝试。入口 no-op 核验沿用上述派单规则，封存前再次核对；Worker 不写卷宗、代码或 Git。

本场重试耗尽或无法安全恢复时，主会话在同一状态行写**一条**中文阻断诊断：场次、阶段、最后动作、最后工具及 `event_id`、错误类型与具体原因、`task_id`、重试 `x/1`、最终处置、其他场是否继续。缺失的信息写“未取得”，不猜。阻断行不生成契约卡；请求清单仍含此场。全部请求场次都封存有效卡才能进入推荐；否则只交阻断报告，不交完整 7 列表或 2 串 1。赛后复盘只把诊断当过程事实，绝不冒领为赛前预测。
