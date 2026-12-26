# Codex 防退化隔离复测纠偏报告与标准 SOP

> **适用对象**：发给 Codex 的纠偏指南。用于解决其执行《防退化盲测例子.md》抽测时，因误读 `fetched_at` 采集回执条款而卡死停工、拒绝派发子代理的问题。

---

## 一、Codex 刚才犯的 2 个致命误读（根因诊断）

| 项目 | Codex 的错误做法 | 仓库规范的真实要求（原文锚点） |
| :--- | :--- | :--- |
| **误读 1：把“降级标注”当成“停工熔断”** | 查到 5 场旧 `.db` 缺独立阶段 1 `fetched_at` 采集回执，直接停在派单前、0 子代理开考，白耗 4 分 33 秒 | [`skills/post-review/references/03-巡检与Evo环境.md` L72](file:///d:/100-工作/200-交易/倍率分析推演/skills/post-review/references/03-巡检与Evo环境.md#L72)：*「缺证只是**不准宣称盲测通过**，不把事后资料伪装成旧快照」*——要求**诚实标注为隔离归档复测**，绝不是禁止运行防退化复测！ |
| **误读 2：漏看官方预留的「历史归档探针」正门** | 死套带 `snapshot_captured_at` 的标准探针，因为没回执就不敢绑定 M1 | [`skills/post-review/references/03-巡检与Evo环境.md` L81](file:///d:/100-工作/200-交易/倍率分析推演/skills/post-review/references/03-巡检与Evo环境.md#L81) 明确提供**「历史归档探针」**：当旧归档原件缺独立 `fetched_at` 回执且严禁补造 `snapshot_captured_at` 时，**省略 `snapshot_captured_at` 两项条件执行 `ev_m1_probe`**，并设 `method_notes.snapshot_captured_at = null`。 |

> [!IMPORTANT]
> **核心原则**：防退化测试的真实目的，是在**严格信息隔离（子代理 0 接触赛果/旧卡/历史复盘）+ 严格 SQL 赛前时点过滤（`变盘时间 < 开球时间 AND <= evidence_cutoff_at AND 状态 != '滚'`）**下，检验新版代码/手册/MCP 是否退化。**既不造假 `fetched_at`，也不借口缺 `fetched_at` 拒绝开考！**

---

## 二、标准 6 步隔离复测 SOP（Codex 必须逐条照做）

### 第 1 步：抽样与工单冻结（严禁泄密）
1. 从 `防退化盲测例子.md` 随机抽满指定 N 场（如 5 场），核验每场 `data/{salesDate}/{matchId}.db` 存在并计算 `db_sha256`。
2. 为每场确定严格早于开球的 `evidence_cutoff_at`（带 `+08:00` 时区；若原卡截止缺失或 `>= kickoffTime`，取 `kickoffTime - 5min`）与 `sporttery_goal_line`（`meta.md` 第 10 列或 `[未开盘]`）。
3. **绝对禁令**：工单中严禁出现比分、赛果、爆冷类别或“来自防退化盲测例子”字样。

### 第 2 步：批前只读预检（仅 1 次）
并发调用：
- `ontology_workflow_status(workspace="{REPO}/.evoontology")` → 确认 `running_tasks == []`
- `validate_semantics(workspace="{REPO}/.evoontology")` → 确认 `passed == true, errors == []`

### 第 3 步：M1 绑定与「历史归档探针」（L81 官方正门）
对抽中的每场顺序完成：
1. `configure_ontology_project(replace=true, data_source="{REPO}/data/{salesDate}/{matchId}.db", ...)`
2. `prepare_ontology_workload(supplied_only=true, include_history=false, questions=[...])`
3. `start_ontology_task(question_id=..., batch_id="blind_{YYYYMMDD}_{matchId}")`
4. 执行 **L81 历史归档探针**（**不传、不补造 `snapshot_captured_at`**）：
```sql
SELECT 比赛ID, 主队, 客队, 开球时间, 销售日
FROM 球队基本情况
WHERE 数据类型 = '比赛信息'
  AND julianday('{evidence_cutoff_at}') IS NOT NULL
  AND julianday(开球时间 || '+08:00') IS NOT NULL
  AND 'prematch' IN ('prematch','live');
```
确认 `status == "ok"`、`truncated == false` 且返回恰好 1 行身份吻合，即完成 M1 签发（流水线模式可在第 $k$ 场探针同轮并发第 $k+1$ 场 `configure_ontology_project`）。

### 第 4 步：分批并发派发全新隔离子代理（每批 $\le 3$ 场）
每场派 1 个全新上下文 `subagent`，工单必须硬性写死 4 项约束：
1. **时点与阶段凭证**：`method_notes: { analysis_phase: "prematch", snapshot_captured_at: null }`（严禁伪造 `fetched_at`）。
2. **严格防作弊禁读清单**：
   - 禁读 `data/` 下任意文件（含 `meta.md`、`cards/*.yaml`、`journal.md`、`*.md`、`.db`）；
   - 禁读 `防退化盲测例子.md`、`04-累计战绩与复盘总表.md`、`.evoontology/trajectories/*`；
   - 禁调用 `search_web` 或任何联网工具；禁调用 `finish_ontology_task`；禁改写代码/Wiki/共享文件。
3. **沙盒独立输出**：单源 JSON 写入独立临时目录（例如 `<sandbox>/{matchId}.yaml`），并执行 `py -3.13 skills/deep-analysis/scripts/pack_card.py --pack-inplace <sandbox>/{matchId}.yaml --worker-handoff` 通过全部校验。
4. **全量官方工具链**：必须走完 `evo-semantic`（`browse_semantics` + 3 批 `resolve_ontology_task` + Q1–Q7 覆盖 21 家欧指 / 7 家亚盘 / 7 家大小球）+ `supodds-mcp`（`devig_oo_epc_batch`、`conformal_predict_1x2` 含 `market_features` 与 `residual_state_path`、`bayesian_select_playbooks`、`arbitrate_primary_1x2`、`infer_total_goals_tri_market`）+ `graphify`（`query_graph`）。

### 第 5 步：零污染收尾与防作弊审计
1. 每场子代理完成后，主会话立即执行 `finish_ontology_task(task_id=..., status="failed", final_answer="blind_test_closed_no_pollution:{matchId}")`，确保复测绝不污染 30 条 Evo 进化轨迹池。
2. 检查全部子代理工具调用轨迹，确认 **`FORBIDDEN == 0`**，且存在真实 Evo 查询与 `arbitrate_primary_1x2` / `conformal_predict_1x2` 记录。
3. 严禁写入生产 `data/{salesDate}/cards/`、`meta.md`、`04` 总表或 `data/*.jsonl`。

### 第 6 步：标准对账交付与诚实口径声明
1. 首屏直出带真实完场比分的**标准 8 列表格**，第 3/4/5 列同时标明 `✅/❌/走水`。
2. 必须单列无赔率死线的核心指标：**非热门翻车局（`outcome != market_top1`）首选捕获率** vs 市场基准。
3. 文末附 1 句诚实口径声明（既不造假，也不停工）：
   > *口径声明：本轮复测复用历史归档 `.db` 原库（缺独立阶段 1 `fetched_at` 回执，按 `03-巡检与Evo环境.md` L81 启用「历史归档探针」且 `snapshot_captured_at=null`），全部子代理经严格信息隔离校验（`FORBIDDEN=0`）、临时 Evo 任务以 `failed` 闭合零污染，结果仅作「防退化隔离归档复测」验真，不入生产账本。*

---

## 三、可直接复制粘贴发给 Codex 的纠偏指令

```text
你刚才误读了 `skills/post-review/references/03-巡检与Evo环境.md` L72 与 L81！
1. 历史归档 `.db` 缺独立阶段 1 `fetched_at` 回执时，规范要求的是「严禁伪造 snapshot_captured_at、在报告中诚实标注为历史归档隔离复测」，**绝不是让你卡死在派单前拒绝开考**！
2. `03-巡检与Evo环境.md` L81 已专门给出「历史归档探针」（省略 `snapshot_captured_at` 校验，`method_notes.snapshot_captured_at = null`）。
3. 请立刻对你刚刚抽定的这 5 场（3003971、3018898、3003992、3003994、3073198）按以下 4 步完成真正的隔离复测，禁止再借口缺回执停工：
   - M1 逐场绑定 `.db` 并跑 L81 历史归档探针（`evidence_cutoff_at` 严格 `< kickoffTime`）；
   - 分两批（3+2）派全新隔离 subagent，工单禁泄比分/赛果，禁读 `data/`、`防退化盲测例子.md`、`04` 总表及联网，沙盒输出并过 `pack_card.py --pack-inplace --worker-handoff`；
   - 跑完后立刻用 `finish_ontology_task(status="failed")` 闭合 5 个临时 Evo 任务防污染，并审计 5 个子代理轨迹 `FORBIDDEN=0`；
   - 首屏输出带真实比分与胜负平/让球/总进球三对账的标准 8 列表，单列无赔率死线的「非热门局（`outcome != market_top1`）首选捕获率」，并在文末诚实声明“历史归档隔离复测、不入生产账”。
```
