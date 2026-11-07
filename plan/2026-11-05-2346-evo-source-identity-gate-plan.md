---
title: "Evo Source Identity Gate - Plan"
type: "docs"
date: "2026-11-05"
artifact_contract: "ce-unified-plan/v1"
product_contract_source: "ce-plan-bootstrap"
execution: "knowledge-work"
---

## Goal Capsule

- **Objective:** 每次切换到比赛库后，系统能用一条固定查询证明「正在看的确实是这一场」。切错、残留、旧连接三种情况都必须停线。
- **Means:** 把身份断言并入 `post-review` 已有的 M1 探针，并让 `deep-analysis` 只认凭证、不再自带副本（KTD1、KTD2）。
- **Authority Hierarchy:**
  1. `AGENTS.md` 硬闸门与阶段链
  2. `skills/post-review/references/03-巡检与Evo环境.md` 的 M1 唯一 owner
  3. 本计划的收口
- **Stop Conditions:** 需要新建脚本、新增文件、改 `.db`、改 EvoOntology 源码或削弱十道闸门时停线。
- **Execution Profile:** 纯文字修订，两个文件，不跑爬虫，不推演。

---

## Product Contract

### Summary

`post-review` 的探针现在只验证「机构编号能看见」，不验证「这是不是本场」。`deep-analysis` 那边另写了一份比赛ID 断言。两份探针，一份缺身份，一份重复定义。本计划合并成一份。

### Problem Frame

切库是本系统唯一可变的状态。它有三个失败面，现在只有一个被部分覆盖。

| 失败面 | 现状 | 后果 |
| :--- | :--- | :--- |
| 挂错文件 | M1 探针只查机构编号 | 机构编号每场都相同，探针照过 |
| `-wal` / `-shm` 残留 | 重绑只 `rm current.db` | SQLite 可能拿旧共享内存配新主文件 |
| 分析师绕过 | `deep-analysis` 自带一份 SQL | 两处定义，口径迟早分叉 |

证据：

- `03-巡检与Evo环境.md:92-94` 只删 `current.db`，`-wal` / `-shm` 留在原地。当前磁盘上就躺着 `current.db-shm` 32KB 与 `current.db-wal` 0 字节。
- `03-巡检与Evo环境.md:96` 的探针只断言「平博 `177` / 皇冠 `545` 可见」，这两组编号每场都一样。
- `deep-analysis/references/01-看数与物理基准.md:18` 另写一份 `SELECT 比赛ID FROM 球队基本情况 LIMIT 1` 断言。

官方 EvoOntology 的做法是不允许歧义：`workspace.py:63` 写明「ambiguous matches raise instead of selecting an arbitrary database」。我们不换工作区，改用「切完立刻验身」达到同样效果。

### Requirements

- R1. 重绑步骤必须清除 `current.db-wal` 与 `current.db-shm`，再建硬链接。
- R2. M1 探针必须断言比赛身份：`比赛ID`、`主队`、`客队` 三项与 `work_order` 逐字一致。不一致即停线。
- R3. 身份断言的 SQL 与判定标准只能有一个 owner，即 `03-巡检与Evo环境.md`。`deep-analysis` 只保留「无凭证停线」，不得复制 SQL。

### Success Criteria

- `03-巡检与Evo环境.md` 的重绑命令包含 `-wal` 与 `-shm`。
- `03-巡检与Evo环境.md` 的探针段写明三字段断言与停线条件。
- `SELECT 比赛ID` 在整个仓库只出现一次，且位于 `03`。
- `deep-analysis/references/01` 只保留指向 M1 凭证的指针。

### Scope Boundaries

- **In Scope:** `skills/post-review/references/03-巡检与Evo环境.md`、`skills/deep-analysis/references/01-看数与物理基准.md`。
- **Deferred to Follow-Up Work:** 官方「容器 + 每库一个子工作区」方案。它用「歧义即报错」替代可变指针，安全性更高，但会让 `state.json` 与轨迹切成 13 份，演化门槛永远到不了。修改 `data_source` 为任务级参数属上游改动，另议。
- **Outside this product's identity:** 改 EvoOntology 源码；改数据源为宿主工具查询；新增断言脚本；改任何 `.db`。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **身份断言并入 M1 探针，不新建门。** `post-review` 已经是「建入口 + 跑探针」的唯一 owner（`SKILL.md:17`、`:76`），新开一道门等于第二个 owner。
- KTD2. **`deep-analysis` 放弃自带 SQL。** 它是消费方，不是环境 owner。消费方只回答「凭证在不在」，不重复定义「凭证怎么算」。
- KTD3. **用三字段而非只查 `比赛ID`。** `比赛ID` 已经能挡住挂错文件；`主队`/`客队` 额外挡住「`work_order` 里的 `matchId` 本身写错」这一类。三列都在 `球队基本情况` 表内，成本为零。
- KTD4. **不采用官方容器方案。** 见上面 Deferred：安全性收益换来演化停摆，不划算。

---

## Implementation Units

### U1. M1 重绑与身份探针收口

- **Goal:** 让重绑流程自带清残留与验身，切错立刻停线。
- **Requirements:** R1, R2
- **Dependencies:** None
- **Files:** `skills/post-review/references/03-巡检与Evo环境.md`
- **Approach:**
  1. 第 2 步命令块：`rm -f data/.evo/current.db` 后增加 `rm -f data/.evo/current.db-wal data/.evo/current.db-shm`，并说明理由（残留共享内存会配错主文件）。
  2. 第 3 步之后增加「校验硬链接真实指向」：用 `fsutil hardlink list` 或 inode 比对，确认入口与目标 `.db` 是同一文件，不是副本。
  3. 第 4 步探针拆成两段：先跑身份断言，再跑原有的机构可见性断言。
  4. 身份断言固定为：
     ```sql
     SELECT 比赛ID, 主队, 客队
     FROM 球队基本情况
     WHERE 数据类型 = '比赛信息'
     LIMIT 1;
     ```
     与 `work_order` 的 `matchId` / `homeTeam` / `awayTeam` 逐字比对。任一不一致，立即停线，不得进入阶段 2。
  5. 第 5 步门禁文字补上「身份断言通过」为进入 `deep-analysis` 的前提。
- **Test expectation:** none — 纯流程文字。
- **Verification:** 见 Verification Contract 第 1–3 条。

### U2. 消费方去掉重复 SQL

- **Goal:** 让身份断言的 SQL 只有一处定义。
- **Requirements:** R3
- **Dependencies:** U1
- **Files:** `skills/deep-analysis/references/01-看数与物理基准.md`
- **Approach:**
  1. 第 18 行删除内联的 `SELECT 比赛ID FROM 球队基本情况 LIMIT 1;` 与判定细节。
  2. 改为：数据源挂接与验身以 `post-review` M1 探针凭证为准；未见凭证或凭证未过，立即停线，不得裸推。
  3. 保留「严禁张冠李戴或并发串库」这句，它是行为约束，不是 SQL 定义。
- **Test expectation:** none — 纯流程文字。
- **Verification:** 见 Verification Contract 第 4 条。

---

## Verification Contract

所有门在改动前必须先失败。当前列是实测值。

| 检查 | 命令意图 | 当前 | 目标 |
| :--- | :--- | ---: | ---: |
| 清残留 | `03` 搜 `current.db-wal` | 0 | 1 |
| 清残留 | `03` 搜 `current.db-shm` | 0 | 1 |
| 身份断言 | `03` 搜 `主队` 且在探针段 | 0 | 1 |
| SQL 单一定义 | 全仓库搜 `SELECT 比赛ID` | 1（在 `01:18`） | 1（在 `03`） |
| 消费方去重 | `01` 搜 `SELECT 比赛ID` | 1 | 0 |
| 指针保留 | `01` 搜 `M1 探针凭证` | 0 | 1 |
| 闸门未削弱 | `AGENTS.md` 闸门表行数 | 10 | 10 |
| 零新增文件 | `git status --short` 的 `??` 数 | 0 | 0 |

`SQL 单一定义` 是一条移动门：计数不变，位置必须从 `01` 移到 `03`。只看数字会误判通过，必须同时核对文件。

---

## Definition of Done

- [ ] U1、U2 完成，`git status` 只显示两个 `.md`。
- [ ] 八条验证达到目标，且每条都在改动前确认过失败。
- [ ] 全仓库 `SELECT 比赛ID` 只出现一次，位于 `03`。
- [ ] `AGENTS.md` 与十道闸门一字未改。
- [ ] 未新建脚本，未改 `.db`，未改 EvoOntology 源码。
- [ ] 未提交 Git，等主人明确指令。
