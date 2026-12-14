---
module: evo-semantic-binding
date: 2026-12-14
problem_type: database_issue
component: database
severity: high
tags:
  - "evoontology"
  - "sqlite"
  - "concurrency"
  - "serial-binding"
  - "zero-cross-db-leakage"
  - "issue-14"
---

# EvoOntology 多库并发串库与脏读防护（官方 Issue #14 修复前铁律）

## Context

本项目为每场比赛独立生成单库 SQLite 存证 `data/{销售日}/{matchId}.db`（全库七表同构），所有推演看数均通过 `evo-semantic` 官方只读语义层完成。

然而上游 `ruc-datalab/EvoOntology` 的 **Issue #14**（*Support multi-SQLite data_source routing per task/workload & explicit JSON schemas in MCP workflow tools*）截至 2026-12-14 仍处于 `open` 状态：官方仅通过 PR #18 补齐了嵌套 JSON Schema，**尚未支持按任务或目录路由多个 SQLite `.db` 文件**。当前 `execute_ontology_query` 仍受限于共享工作区 `.evoontology/project.json` 中的单一全局 `data_source`。

若多个子代理并发推演不同场次，或子代理擅自调用 `configure_ontology_project(replace=True)`，会静默覆盖全局 `data_source`，导致正在执行 SQL 的另一场次**串库读取错误比赛的赔率表（脏读）**，且错误极其隐蔽。

## Guidance

在官方 Issue #14 正式支持多 SQLite 路由并升级本地 MCP 之前，所有主会话、子代理与外部 CLI（如 Codex CLI）必须严格遵守以下 **4 条零串库、零脏读铁律**：

1. **单写者切库锁**：全仓仅允许**主会话（Central Scheduler）**调用 `configure_ontology_project(replace=True)` 与 `prepare_ontology_workload`；任何推演/盲测子代理严禁自行切库或篡改 `.evoontology/project.json`。
2. **一库一清、严格串行**：同一时刻只允许一个 `.db` 处于活跃查询态。必须等待当前场次子代理完成全部七表 SQL 查询并交回紧凑回执、由主会话调用 `finish_ontology_task` 结单（并确认 `ontology_workflow_status` 返回 `running_tasks: []`）后，才准切换到下一场 `.db`。
3. **首查身份防串号硬断言**：子代理执行 Query #1（`球队基本情况`）后，必须将返回的 `比赛ID`、主队名、客队名与工单逐字比对；只要出现任何不符，立即停线报错，严禁继续执行后续查询或推演。
4. **盲测与排查不留挂起任务**：历史回放、盲测或临时排查任务完成后（含中途 `429` 中断），主会话必须第一时间将其结单（`completed` 或 `interrupted`），防止挂起任务残留导致后续切库状态错乱；且复测同一场次时优先复用 `question_id` 避免 `.evoontology/workload/questions.json` 无谓膨胀。

### 正确串行切换示例

```text
主会话: configure_ontology_project(data_source=".../3003992.db", replace=True)
主会话: prepare_ontology_workload(question_id="...")
  └─> 子代理 A: start_ontology_task -> Query #1 核对 matchId==3003992 -> Query #2..#7 -> 回传回执
主会话: finish_ontology_task(task_id_A, status="completed")  # 确认 running_tasks == []
主会话: configure_ontology_project(data_source=".../3018902.db", replace=True)  # 安全切下一库
```

## Applicability

- 适用于 `倍率分析推演` 全仓所有依赖 `.evoontology/` 的实盘推演、赛后复盘核查、独立盲测及跨宿主（Antigravity / Codex CLI）操作。
- **解除条件**：仅当 `https://github.com/ruc-datalab/EvoOntology/issues/14` 官方正式合入 per-task / directory multi-SQLite routing、本机 `evo-semantic` 完成升级并通过双库并发防串号压测后，方可通过 `/ce-compound-refresh` 解除串行切库限制。
