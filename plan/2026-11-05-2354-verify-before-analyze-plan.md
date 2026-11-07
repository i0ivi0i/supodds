---
title: "Verify Before Analyze - Plan"
type: "docs"
date: "2026-11-05"
artifact_contract: "ce-unified-plan/v1"
product_contract_source: "ce-plan-bootstrap"
execution: "knowledge-work"
---

## Goal Capsule

- **Objective:** 任何人读这三份文件，都能回答同一个问题：谁在推演前验场，验不过会怎样。验场必须排在推演之前，并且留下可查的证据。
- **Means:** 钉死 M1 的唯一 owner，把顺序锁写进阶段 2，让断言成为 task 的第一条查询（KTD1、KTD2、KTD3）。
- **Authority Hierarchy:**
  1. `AGENTS.md` 阶段链与十道闸门
  2. `skills/post-review/references/03-巡检与Evo环境.md` 的 M1 唯一 owner
  3. 本计划的收口
- **Stop Conditions:** 需要新建脚本、新增文件、改 `.db`、改 EvoOntology 源码或削弱十道闸门时停线。
- **Execution Profile:** 纯文字修订，三个文件，不跑爬虫，不推演。

---

## Product Contract

### Summary

「先验场，再分析」这条顺序，三份文件都写了。但「谁去验」有三个答案，所以它可以被合理地跳过。本计划把 owner 钉成一个，并把断言写进轨迹，让「跑没跑」事后可查。

### Problem Frame

顺序不是问题，责任人是问题。

| 位置 | 谁负责建入口 |
| :--- | :--- |
| `03-巡检与Evo环境.md:76` | 「**不再由主会话**或 `deep-analysis` 持有环境细节」 |
| `03-巡检与Evo环境.md:84` | 「**主会话**在阶段 1 验收时按本节执行，重建硬链接」 |
| `AGENTS.md:91` | 「由 **`post-review`** 建立 Evo 入口并跑只读探针」 |

同一动作三个归属。谁都能说「不是我」。

第二层问题：断言跑完就消失。M1 的探针在 `start_ontology_task` 之前执行，结果不进 task 轨迹。事后无法证明这一场验过身。

第三层问题：顺序只写在散文里。`execute_ontology_query` 不检查你是否先验过，先推后补验照样能跑通。

### Requirements

- R1. M1 的建入口与跑探针必须只有 `post-review` 一个 owner；`03`、`AGENTS.md` 正文与工位表的说法必须一致。
- R2. 阶段 2 必须写明：探针未过，不得调用 `start_ontology_task`。
- R3. 每个 task 的第一条 `execute_ontology_query` 必须是身份断言，事件留在轨迹里可审计。
- R4. 分析工位的接单门必须把「数据源是否本场」列为第一问。
- R5. 「M1 凭证」必须有载体定义：谁写、写什么、写在哪。

### Success Criteria

- `03` 不再出现「主会话……重建硬链接」。
- `AGENTS.md` 阶段 2 含「不得 `start_ontology_task`」。
- `01` 明写第一条查询是身份断言，且 SQL 仍只在 `03` 定义一次。

### Scope Boundaries

- **In Scope:** `skills/post-review/references/03-巡检与Evo环境.md`、`AGENTS.md`、`README.md`、`skills/deep-analysis/references/01-看数与物理基准.md`、`skills/deep-analysis/SKILL.md`。
- **Deferred to Follow-Up Work:** 把身份断言做成工具层硬门（改 EvoOntology 或在 `execute_ontology_query` 外包一层校验）。两者都要破「零脚本」或动上游源码，另议。
- **Outside this product's identity:** 新增脚本；新增凭证文件；改推演逻辑；改任何 `.db`。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **owner 归 `post-review`。** `03:76` 和 `AGENTS.md:91` 已经这么写，只有 `03:84` 一处没改。改一处，不是改三处。
- KTD2. **顺序锁写在 `AGENTS.md` 阶段 2。** 阶段 2 是唯一描述「什么时候可以进推演」的地方，锁放这里最靠前。
- KTD3. **断言进轨迹，用「第一条查询」而不是新凭证文件。** 新增凭证文件会变成第四个交接物；task 轨迹本来就有 `sqlite_query` 事件，直接复用。SQL 仍只在 `03` 定义，`01` 只引用口径，所以不违反单一 owner。

---

## Implementation Units

### U1. 钉死建入口的唯一 owner

- **Goal:** 让三份文件对「谁建入口」只有一个答案。
- **Requirements:** R1
- **Dependencies:** None
- **Files:** `skills/post-review/references/03-巡检与Evo环境.md`
- **Approach:**
  1. 第 84 行「主会话在阶段 1 验收时按本节执行」改为「阶段 1 验收后由 `post-review`（M1 唯一 owner）按本节执行」。
  2. 保留「探针未通过，阶段 2 不得开始」，不改判定。
- **Test expectation:** none — 纯责任归属文字。
- **Verification:** `03` 中「主会话在阶段 1 验收时」命中为 0；「由 `post-review`」命中为 1。

### U2. 阶段 2 加顺序锁

- **Goal:** 让「未过探针就开 task」成为明写的违规。
- **Requirements:** R2
- **Dependencies:** U1
- **Files:** `AGENTS.md`
- **Approach:**
  1. 阶段 2 那句「探针通过才读 `deep-analysis`」后补：「探针未过不得调用 `start_ontology_task`，不得先推后补验。」
  2. 不改十道闸门，不改阶段 0/1/3。
- **Test expectation:** none — 纯流程文字。
- **Verification:** `AGENTS.md` 含「不得 `start_ontology_task`」；闸门表仍 10 行。

### U3. 断言成为第一条查询

- **Goal:** 让每场推演都能在轨迹里查到身份断言的记录。
- **Requirements:** R3
- **Dependencies:** U1, U2
- **Files:** `skills/deep-analysis/references/01-看数与物理基准.md`
- **Approach:**
  1. 在步骤 1.2.0 的「启动官方 Task」之后加一条：取得 `task_id` 后，第一条 `execute_ontology_query` 必须是身份断言，通过后才可进入 1.2.1。
  2. 断言口径引用 `skills/post-review/references/03-巡检与Evo环境.md`，本册不复制 SQL。
  3. 断言失败时，`finish_ontology_task(status="failed")` 并停线，不得继续后续批次。
- **Test expectation:** none — 纯流程文字。
- **Verification:** `01` 含「第一条 `execute_ontology_query`」；`01` 不含 `SELECT 比赛ID`。

### U4. 工位表补上 Evo 环境职责

- **Goal:** 让工位表不再把 `post-review` 写成只管赛后。
- **Requirements:** R1
- **Dependencies:** U1
- **Files:** `README.md`
- **Approach:**
  1. `README.md:129` 工位 5 的职责列，在「真实赛果抓取」之前补「Evo 环境绑定与赛前探针、」。
  2. 只改职责列；机械臂列与托盘列不动。
- **Test expectation:** none — 纯责任描述。
- **Verification:** `README.md` 工位 5 行含 `Evo`。

### U5. 接单门补第一问

- **Goal:** 让分析工位在开工前就拒收不是本场的库。
- **Requirements:** R4
- **Dependencies:** U1, U3
- **Files:** `skills/deep-analysis/SKILL.md`
- **Approach:**
  1. 接单门由三问改为四问，新增第 1 问「数据源是否本场」，比对 M1 凭证三值与工单三字段。
  2. 原三问顺延为第 2–4 问；`三问` 三处引用同步改为 `四问`。
  3. 只引用「M1 凭证」，不复述 SQL，不复述 `03` 的验身口径。
- **Test expectation:** none — 纯流程文字。
- **Verification:** `SKILL.md` 含「数据源是否本场」；`SKILL.md` 的「三问」残留为 0。

### U6. 给 M1 凭证一个载体

- **Goal:** 让「未见凭证」这句话可以被执行。
- **Requirements:** R5
- **Dependencies:** U1
- **Files:** `skills/post-review/references/03-巡检与Evo环境.md`
- **Approach:**
  1. 第 8 步后新增第 9 步：三项通过后，主会话在派单消息中写明本场 `比赛ID` / 主队 / 客队 实测三值，即 M1 凭证。
  2. 明确「没有凭证，视为未验场」。
  3. 不新增文件、不新增字段载体，凭证只存在于派单消息。
- **Test expectation:** none — 纯流程文字。
- **Verification:** `03` 含「即 M1 凭证」；`03` 仍只有 1 处 `SELECT 比赛ID`。

---

## Verification Contract

所有门在改动前必须先失败。当前列是实测值。

| 检查 | 命令意图 | 当前 | 目标 |
| :--- | :--- | ---: | ---: |
| owner 唯一 | `03` 搜 `主会话在阶段 1 验收时` | 1 | 0 |
| owner 唯一 | `03` 搜 `由 \`post-review\`` | 0 | 1 |
| 顺序锁 | `AGENTS.md` 搜 `不得调用 \`start_ontology_task\`` | 0 | 1 |
| 断言进轨迹 | `01` 搜 `第一条 \`execute_ontology_query\`` | 0 | 1 |
| 工位表职责一致 | `README.md` 工位 5 行搜 `Evo` | 0 | 1 |
| 接单门含身份问 | `deep-analysis/SKILL.md` 搜 `数据源是否本场` | 0 | 1 |
| 三问残留清零 | `deep-analysis/SKILL.md` 搜 `三问` | 3 | 0 |
| 凭证有载体 | `03` 搜 `即 M1 凭证` | 0 | 1 |
| SQL 单一定义 | 全仓库搜 `SELECT 比赛ID` | 1（在 `03`） | 1（仍在 `03`） |
| 消费方无 SQL | `01` 搜 `SELECT 比赛ID` | 0 | 0 |
| 闸门未削弱 | `AGENTS.md` 闸门表行数 | 10 | 10 |
| 零新增文件 | `git status --short` 的 `??` 数 | 0 | 0 |

`SQL 单一定义` 与 `消费方无 SQL` 必须同时成立：只看总数会漏掉「SQL 被搬走又抄回一份」。

---

## Definition of Done

- [ ] U1–U6 完成，`git status` 只显示五个 `.md`。
- [ ] 十二条验证达到目标，改动类每条都在改动前确认过失败。
- [ ] 全仓库 `SELECT 比赛ID` 仍只出现一次，位于 `03`。
- [ ] `AGENTS.md` 十道闸门一字未改。
- [ ] 未新建脚本，未新增凭证文件，未改 `.db`。
- [ ] 未提交 Git，等主人明确指令。
