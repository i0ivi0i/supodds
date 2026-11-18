---
title: 赛前卡片覆写与 API 链接核验精简 - Plan
type: docs
date: 2026-11-18
execution: knowledge-work
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
---

# 赛前卡片覆写与 API 链接核验精简 - Plan

## Goal Capsule

- Objective：让主人取得本轮新版分析报告，减少写卡返工和链接核验的多余等待。
- Means：修正现有写卡说明，收口官方 API 核验的结束条件，见 KTD1、KTD2。
- Authority：主人本轮要求、现行项目硬边界优先于本计划。
- Execution：人工编辑限两份 Markdown 操作手册；官方图谱收尾按 R5。本计划不授权改代码、提交或推送 Git。
- Stop：实施若需要新增模块、字段、脚本或修改 Hermes 内部源码，停止扩大范围并说明原因。

## Product Contract

### Summary

赛前重新分析允许新版卡替换同场旧卡。
Polymarket 链接按官方 API 核验，查齐后结束，不自动追加浏览器检查。

### Problem Frame

`skills/deep-analysis/SKILL.md` 的写卡步骤直接要求 `write_file`，还写有当前宿主工具不接受的 `Overwrite=true`，但没有解释替换已有文件的读取前置条件。
这会让执行者误把工具拒写当成赛前卡不可替换；本次反复拦截的完整历史原因仍未确认，不宣称工具本身有缺陷。
`skills/recommendation/SKILL.md` 已规定官方 API 查询，本轮接口核验六场后又追加浏览器导航并发生超时，产生额外等待。
本计划删减不必要的动作，不以网络超时证明架构缺陷。

### Requirements

**卡片替换**

- R1. 比赛未开场时，重新分析定稿后可以替换同场旧卡；旧卡的 `completed` 只表示旧轮次完成，不禁止新轮次写入。
- R2. 使用现有写入工具满足先读后写条件，不反复提交相同的失败覆写；新卡使用本轮数据、任务和截止凭证。

**链接核验**

- R3. 复用官方 API 返回的赛事凭证；核对本批全部主赛事后立即结束链接核验，不自动启动浏览器。
- R4. API 失败沿用现有一次重试和状态标记，不增加浏览器回退；失败不得冒充官方未开盘。

**范围与兼容**

- R5. 人工编辑限下述 U1、U2 两份手册，保持既有契约卡字段、逐场封存和推荐交付合同不变；唯一文件范围例外是既有官方 Graphify 同步流程生成的图谱及其配套产物，不得手工改写。

### Scope Boundaries

不新增备份系统、锁、状态文件、检查层、采集脚本或测试框架。
旧版留存沿用现有主会话交接方式，不再要求 Worker 建立第二份备份。
不修改历史比赛卡、数据库、EvoOntology 本体、战法、时点查询或定时任务。
不调整赛中、赛后和历史测试的 M1 分流；本计划不允许新资料冒充旧赛前记录。
浏览器本身的超时原因不在本次修复范围；移除不必要的访问即可消除这一步对交付的影响。

## Planning Contract

### Key Technical Decisions

- KTD1. **用现有文件工具完成替换。** 在独立推演定稿后，完整读取当前目标文件，再用宿主支持的写入工具替换；新文件直接创建。删除 `Overwrite=true` 这一宿主特定假参数，不增加自制覆写器。实际拒写时只按错误提示补齐读取条件；文件变化则读取当前版本，不原样重复失败请求。Governs R1、R2。
- KTD2. **结束条件归链接工位。** 在 `recommendation` 的现有执行边界中明确 R3、R4，复用原端点、分页、匹配和一次重试规则，不另建链接检测服务。(session-settled: user-directed — chosen over API 后追加浏览器核验：主人要求按官方 API 完成核验并删除额外等待。) Governs R3、R4。
- KTD3. **规则只改唯一执行入口。** 写卡说明归 `deep-analysis` 工位 4–5，链接说明归 `recommendation` §1.2；同文件前面的简述只指向本文件执行步骤。既有交接附录无需同步复制本次规则。Governs R5。

### Assumptions

这是操作手册微调，不修改工具底层权限，也不承诺消除所有文件写入错误或网络超时。
当前写入工具的真实参数与先读后写要求由宿主工具说明决定，不把某一宿主的参数写成通用合同。
`skills/recommendation/SKILL.md` 已有未提交修改；实施只在现有内容上追加最小必要约束，不还原该文件。

## Implementation Units

### U1. 修正赛前新卡替换说明

- **Goal**：实现 R1、R2，保留 R5。
- **Dependencies**：无。
- **Files**：`skills/deep-analysis/SKILL.md`，仅运行指挥台交接行与工位 4–5 的写入说明。
- **Approach**：按 KTD1、KTD3 替换当前直接覆写指令，保留独立推演先于读取旧结论的顺序；不改下方 YAML 示例及最终回传字段。
- **Test scenarios**：
  1. 同场已有 `completed` 旧卡：新轮次定稿后正常读取并替换，不因旧状态跳过。
  2. 目标文件不存在：直接创建完整新卡，不增加旧卡读取或备份步骤。
  3. 工具提示读取不完整或文件变化：补齐当前读取，不反复发送相同失败内容。
  4. 实际进入赛中或事后分析：沿用 M1 标签和历史保护，本次规则不得重写其归属。
- **Verification**：检查两处说明一致，`Overwrite=true` 不再出现；整段 YAML 与回传合同保持原样。不新增测试文件，不为验证手册重新推演比赛。

### U2. 收口官方 API 核验

- **Goal**：实现 R3、R4，保留 R5。
- **Dependencies**：无，与 U1 独立。
- **Files**：`skills/recommendation/SKILL.md`，仅 §1.2 的执行边界与结束条件。
- **Approach**：按 KTD2 明确“官方 API 核验完成即结束；不启动浏览器补验或回退”，不复制端点名单、不修改现有一次重试规则。
- **Test scenarios**：
  1. API 返回完整本批赛事：原字段匹配成功即输出链接，无浏览器调用。
  2. API 首次失败：只沿用原一次重试；仍失败标 `[链接未核验]`。
  3. 第一页未收齐：沿原游标分页补齐，不误标 `[官方未开盘]`。
  4. 官方返回已关闭或附属赛事：沿用原状态与主赛事过滤，不靠网页兜底。
- **Verification**：核对新增结束句、原分页和错误标记互不冲突，保留七列表、组合资格与交接字段。不新增测试文件，不发起新的网页访问。

## Verification Contract

本次写计划不运行测试，也不修改目标手册。
实施验收只做本次文档差异与合同检查；真实运行行为留到下一次主人授权的正常任务观察，不擅自重跑这批比赛。

| 检查 | 当前基线 | 实施后预期 |
|---|---|---|
| U1 假参数 | `skills/deep-analysis/SKILL.md` 的 `Overwrite=true` 精确匹配 1 处 | 精确匹配 0 处，替换说明包含 KTD1 顺序 |
| U1 赛前替换 | 工位 4–5 未明确已有完成卡的替换步骤 | 该步骤明确 R1、R2，已有旧卡与新文件两种路径均可执行 |
| U2 结束条件 | 现有“集齐本批主赛事即停”，但没有明确排除浏览器追加检查 | §1.2 含 U2 规定的结束句，沿用原分页和失败状态 |
| 下游兼容 | 当前 YAML 示例、最终回传和交付合同 | 三者字段与形状不变，按下方清单逐项核对 |
| 改动范围 | 两份手册已有内容及工作区改动 | 人工差异仅限 U1、U2 指定说明；官方图谱生成物按 R5 例外核对，无新代码、脚本或运行态数据改写 |

**下游字段核对清单**：

- `worker_receipt`：保留 `state/matchId/evo_task_id/ontology_version/db_path/db_sha256`，新卡仍为 `ready_to_seal`，由主会话沿原完成流程翻转。
- `announce`：保留 `comprehensive_assessment` 与 `memory_summary` 全部现有字段；不缩减十步推演、覆盖清单或证据。
- `data_ref`：保留版本、Task、数据库指纹、`odds_cutoff`、覆盖字段、`task_completion` 与研究凭证。
- 最终回传：保留 `card_path/worker_receipt/final_answer/journal_index_row/seven_col_draft`；`final_answer` 保留 `identity/probabilities/verdict/evidence/coverage/source`。
- `delivery`：保留 `table/parlay/links/gate/memory/counts`；七列表头与全量场次数不变。

实施后使用 `git diff --check` 检查文档空白错误，并核对本次差异。
两份手册属于规约修改，收尾按 `skills/post-review/references/03-巡检与Evo环境.md` 的既有官方入口同步 Graphify；失败保留旧图并如实报告，不另建刷新器。

## Definition of Done

- U1、U2 的操作说明可直接执行，无相互冲突指令。
- Verification Contract 的文本和字段核对完成，保留原有工作区改动。
- 无新增防御层、测试框架、文件替换模块或浏览器回退。
- Graphify 收尾状态单独报告；真实运行与提速未观察时明确标未验证。

## Sources

- `skills/deep-analysis/SKILL.md`：运行指挥台、工位 4–5 写入步骤及完整卡片 Schema。
- `skills/deep-analysis/references/03-裁决与交接.md`：官方完成回执与主会话封存合同，仅作兼容核对。
- `skills/recommendation/SKILL.md`：§1.2 官方查询、§3.2 验签、§5 重试及 §6 交接。
- `data/2026-11-17/journal.md`：本轮六卡完成记录及 API 核验后浏览器两次超时的记录，不作为预测数据来源。
- `.github/CONTRIBUTING.md`：轻量路由、单一真相源、并发边界与改动审批约定。
