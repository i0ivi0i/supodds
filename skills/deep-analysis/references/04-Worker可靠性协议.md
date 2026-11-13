# 阶段 2 Worker 可靠性协议

本册是**分析 Worker 生命周期的唯一操作真相源**。阶段 1 进货 Worker 仍归 `skills/match-scraper/references/worker-orders.md`；`03-裁决与交接.md` 仍独占 `announce`、官方回执验签和单场热封存。主会话只负责监督、派单和写卷宗，不替 Worker 调用每个分析工具。

## 状态与回执

- 批次：`prepared -> dispatching -> draining -> complete | incomplete`。请求场次未全部封存有效卡时只能是 `incomplete`。
- 单场：`not_started -> dispatched -> running -> retry_pending -> completed | blocked`。`not_started` 可作为尚未派单的最终清单状态；`completed` 必须已封存，`blocked` 不得生成卡。
- `N <= 2` 的主会话直推与 `N >= 3` 的宿主原生子代理使用同一协议；每个子代理只接一场，不嵌套派单。

阶段切换和终态只传紧凑 `worker_receipt`，不传长篇推理、全量卷宗或原始 SQL 结果。它与现有 `announce` 分开，不能压缩或改写 `card_version: 3`：

```yaml
worker_receipt:
  matchId: "..."
  batch_id: "..."
  attempt: 0
  task_id: "task_..."
  state: "running | retry_pending | completed | blocked | not_started"
  phase: "接单 | 看数 | 推演 | 落槌 | 交接"
  last_success: "动作与实测时间；没有则写未开始"
  last_tool: "工具名、event_id、返回状态；没有则写未调用"
  error_class: "none | input_error | tool_error | data_constraint_error | worker_timeout | host_failure"
  error_detail: "具体原因；不可观测则写未知，不猜根因"
  heartbeat: "active | unknown | missing"
  retry_count: 0
  disposition: "继续 | 仅重试本场 | 已封存 | 已阻断"
```

工单锁定 `(销售日, matchId, 主客队, 开球时间, db_path, M1 task_id)`。`task_id` 是官方任务身份；同一场初次尝试为 `attempt=0`，整场重试为 `attempt=1`，全场最多一次。每次新的官方任务和查询事件使用新的 `task_id` / `event_id`；不得重复占用旧事件。回执必须带实际最后成功动作与工具响应，不能把“已启动”当“已完成”。

## 派单与看数

主会话派单前核对工单、真实 `.db`、M1 身份探针、任务绑定的数据源及必需字段；不一致时按 `input_error` 停本场，不盲重试。Worker 每次调用官方工具后核对 `task_id`、`event_id`、`ok/error`、`result.truncated`；错参只按工具的结构化错误修正本次调用，使用新 `event_id`，不得无限循环。错误、截断、串场或缺回执不得变成 `completed`。

`finish_ontology_task` 只在十步定稿后调用。主会话核对其官方内存完成回执、Worker 终态与 `announce` 一致后才能热封存；验签细节只按 `03-裁决与交接.md`，本册不复制。Graphify 或论文降级按 `deep-analysis/SKILL.md` 原有边界处理，不伪装成官方看数成功。

## 宿主监督与超时

宿主必须提供可返回的有界等待或查询能力，并由主会话在长任务期间按该能力报告真实进度；没有可有界返回的能力时，**派单前**报 `host_failure`，不启动一个无法监督的批次。期限取宿主可配置的有界等待策略，不在足球规则中写固定分钟数；正常推理仍保持原配置的高档位。

可观测进度时，Worker 在派单、阶段变化、工具返回和终态给出简短回执；只有宿主实际提供活跃信号才标 `heartbeat: active`。宿主无进度流但有有界等待时标 `unknown`，主会话按等待回合报告“仍在等待，当前阶段未知”，不得伪造心跳；真正缺失的预期信号才标 `missing`。正常内部回执不刷屏，长时间等待也不能无声。

等待到期先区分：只是本次轮询到期、宿主仍确认 Worker 活跃，则继续下一个有界等待；本场总期限到期、Worker 确认失联或宿主失败，才停等并说明触发条件、已等待时长、最后成功动作、最后工具及未知点。不能把猜测的网关断流写成已证实根因。

## 单场恢复

工具可恢复错误或确定的本场超时，才可消费一次**整场**重试。先用官方 `finish_ontology_task(status="interrupted")` 关闭该场仍在运行的旧任务；若旧任务无法确认终态，先标本场 `blocked`，不得让两个尝试同时写同场结果。原始任务的迟到回执作废，不得封存，也不得误中断其他场。通过 `post-review` 的 M1 owner 为本场重新绑定并探针，签发新 `task_id` 后只重派本场紧凑工单；不重跑其他比赛、批次或抓取。

重试预算在主会话启动 `attempt=1` **之前**，先单独写入当日 `journal.md` 的 `## 深度分析` 下本场短状态行，记录 `(销售日, batch_id, matchId, attempt, task_id, 触发原因)`；重启先查此行，不能再次消费预算。成功后本场卡仍按 `03` 一场一补丁封存，并将状态行替换为简短完成索引；失败后将状态行替换为最终阻断诊断。状态行不带 `card_version`，不是预测卡，也不计入卡数。

任何失败先归类 `input_error / tool_error / data_constraint_error / worker_timeout / host_failure`。输入不符和数据约束阻断不能盲重试；第二次工具错误、再次超时或不能取得完整回执，终态为 `blocked`。健康场次继续运行，主会话可并行接收回执，但必须逐场串行写卷宗。恢复时先查当日卷宗与官方 `ontology_workflow_status`：已封存不重做，未封存核对旧任务与预算后只续该场，不凭记忆重派整批。

## 单写者与交付

主会话封存前先按 `(销售日, matchId, analysis_version)` 查本批本版是否已存在有效卡；重复终态回执 no-op，旧 `task_id` 或迟到结果不可覆盖。`analysis_version` 沿用 `announce.memory_summary.data_ref.research` 的实际分析时间版本；同一批次只有当前有效尝试可被接纳，历史有效版本保留不覆盖。Worker 不写卷宗、代码或 Git。

本场重试耗尽或无法安全恢复时，主会话在同一状态行写**一条**中文阻断诊断：场次、阶段、最后动作、最后工具及 `event_id`、错误类型与具体原因、`task_id`、重试 `x/1`、最终处置、其他场是否继续。缺失的信息写“未取得”，不猜。阻断行不生成契约卡；请求清单仍含此场。全部请求场次都封存有效卡才能进入推荐；否则只交阻断报告，不交完整 7 列表或 2 串 1。赛后复盘只把诊断当过程事实，绝不冒领为赛前预测。
