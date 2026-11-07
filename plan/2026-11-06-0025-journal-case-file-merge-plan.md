---
title: "Journal Case-File Merge - Plan"
type: "docs"
date: "2026-11-06"
artifact_contract: "ce-unified-plan/v1"
product_contract_source: "ce-plan-bootstrap"
execution: "knowledge-work"
---

## Goal Capsule

- **Objective:** 一场比赛的全部资料只有一个家：它被售卖的那一天的文件夹。
- **Means:** 把 `memory/{日期}.md` 并成 `data/{销售日}/journal.md`，删掉 `memory/` 目录，把「复盘日期」钉成「销售日」（KTD1–KTD5）。
- **Authority Hierarchy:**
  1. 主人在 2026-11-06 定下的归档规则：按销售日，跨天不搬家
  2. `AGENTS.md` 阶段链与十道闸门
  3. 本计划的收口
- **Stop Conditions:** 需要改 `.db`、改代码、写脚本、动 `MEMORY.md` 内容时停线。
- **Assumptions:** 每天都有比赛（主人明确），不为「无比赛日」开特例。

---

## Product Contract

### Summary

`data/` 按销售日分，`memory/` 按写作日分，系统有两条日期轴。合并后只剩一条：**打开 `data/2026-10-13/`，就看完这批比赛的一生**——赛程、数据、推演、赛果、复盘。

### Problem Frame

现有结构把同一批比赛切成两半：

| 内容 | 现在落在哪 | 日期轴 |
| :--- | :--- | :--- |
| 赛程、`.db` | `data/{销售日}/` | 销售日 |
| 日志、推演存证、复盘 | `memory/{写作日}.md` | 写作日 |

10-13 卖的比赛，10-15 踢完，10-16 复盘。它的结局写在 `memory/2026-10-16.md` 里。

**10-13 的文件夹因此是残缺的：看得到开头，看不到结局。**

### Requirements

- R1. 日志按销售日归档，不按写作日；跨天不搬家。
- R2. 日志文件名为 `journal.md`，与 `meta.md` 并列；文件名不重复文件夹已有的日期。
- R3. `memory/` 目录必须消失，全仓库不得残留 `memory/` 路径引用。
- R4. `post-review` 的「复盘日期」必须钉死为「销售日」。
- R5. `MEMORY.md` 留在根目录，内容不动——它是长期记忆，不是某一天的卷宗。
- R6. 「当日日志」这个概念名统一为「当日卷宗（journal）」；但四类同名物**不许动**，见下方白名单。

### Success Criteria

- `memory/` 不存在，`memory/` 路径引用为 0。
- 23 个 `data/*/journal.md` 到位，Git 记为 rename 而非删除新建。
- `post-review` 中 `{复盘日期}` 字面量为 0。

### Scope Boundaries

- **In Scope:** 9 个 `.md` 共 18 处路径引用；23 个文件搬迁；`memory/` 目录删除。
- **Deferred:** `meta.md` 与 `journal.md` 的字段合并；`journal.md` 内部章节结构化。
- **Outside:** 改 `.db`；改 Python；改 `MEMORY.md`；新增脚本。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **卷宗按销售日。** 判据唯一：这场比赛哪天卖的。不看抓取、开球、复盘时间。
- KTD2. **文件名用 `journal.md`。** 日期已写在文件夹名上，文件名再写一遍是重复；与 `meta.md` 命名风格一致。
- KTD3. **复盘写回销售日。** `post-review` 的 `{复盘日期}` 全部改为 `{销售日}`，并写明「复盘 10-13 的比赛，无论哪天做，都写回 `data/2026-10-13/journal.md`」。
- KTD4. **`MEMORY.md` 不动。** 它是跨天的长期记忆，本身不按天分，留在根目录才找得到。
- KTD5. **用 `git mv`。** 23 个文件保留历史，验收看 rename 记录，不看文件数。

---

## Implementation Units

### U1. 搬迁 23 个日志

- **Goal:** 让每份日志落进对应销售日的卷宗。
- **Requirements:** R1, R2
- **Files:** `memory/*.md` → `data/{日期}/journal.md`
- **Approach:**
  1. 逐个 `git mv memory/{date}.md data/{date}/journal.md`。
  2. `2026-10-26` 没有 `data/2026-10-26/`，先建目录再搬。
  3. 搬完 `memory/` 应为空。
- **Verification:** `data/*/journal.md` = 23；`memory/` 为空。

### U2. 改主文档 6 处

- **Goal:** 让总控台与说明书指向新路径。
- **Requirements:** R3
- **Files:** `AGENTS.md`（2 处）、`README.md`（3 处）、`STRATEGY.md`（1 处）
- **Approach:**
  1. `AGENTS.md:67` 会话启动「今天与昨天的 `memory/YYYY-MM-DD.md`」→ `data/{销售日}/journal.md`。
  2. `AGENTS.md:215` 唯一落盘出口同步。
  3. `README.md` 的目录树删掉 `memory/` 行，`data/` 行补 `journal.md`。
  4. `README.md:147` 流程图「写入 memory/{销售日}.md」→ `data/{销售日}/journal.md`。
  5. `README.md:74` 与 `STRATEGY.md:56` 的路径表述同步。
- **Verification:** 三个文件 `memory/` 命中 0。

### U3. 改数据工位 2 处

- **Goal:** 赛程抓取写日志时落到销售日卷宗。
- **Requirements:** R1, R3
- **Files:** `skills/match-scraper/SKILL.md`
- **Approach:**
  1. `:90` 「追加 `memory/{YYYY-MM-DD}.md` 的 `## 赛程抓取` 段」→ `data/{销售日}/journal.md`。
  2. `:190` 模式一交付清单同步。
- **Verification:** `memory/` 命中 0。

### U4. 改交付工位 2 处

- **Goal:** 推演存证随销售日归档。
- **Requirements:** R1, R3
- **Files:** `skills/recommendation/SKILL.md`
- **Approach:**
  1. `:111` 「写 `memory/{今天}.md`」→ `data/{销售日}/journal.md`，并把「今天」改为「销售日」。
  2. `:144` 样例路径同步（示例里的文件名一并改，避免教旧路径）。
- **Verification:** `memory/` 命中 0。

### U5. 改复盘工位 8 处并钉死日期口径

- **Goal:** 让复盘写回被复盘那批比赛的销售日，而不是今天。
- **Requirements:** R4
- **Files:** `skills/post-review/SKILL.md`（4）、`references/01`（1）、`references/02`（2）、`references/03`（1）
- **Approach:**
  1. 全部 `memory/{复盘日期}.md` → `data/{销售日}/journal.md`。
  2. 在 `02-报告与记忆.md` 写明：「复盘 N 天前的比赛，写回那批比赛的销售日卷宗；不写今天的文件夹。」
  3. `03` 的 Graphify 段路径同步。
- **Verification:** `memory/` 命中 0；`{复盘日期}` 命中 0。

### U6. 删除空目录

- **Goal:** 让 `memory/` 从仓库消失。
- **Requirements:** R3
- **Files:** `memory/`（目录）
- **Approach:** U1 完成后确认目录为空，再删。
- **Verification:** `test -d memory` 为假。

### U7. 清理概念名 17 行

- **Goal:** 文件夹没了，文档里不能再把「当天的日志」叫 memory。
- **Requirements:** R6
- **Files:** `AGENTS.md`（5）、`deep-analysis/SKILL.md`（3）、`match-scraper/SKILL.md`（2）、`recommendation/SKILL.md`（2）、`README.md`（1）、`post-review/SKILL.md`（1）、`deep-analysis/references/03`（1）、`match-scraper/references/ingest-contract`（1）、`match-scraper/references/worker-orders`（1）
- **Approach:**
  1. 逐行改成「当日卷宗」或「`journal`」，不做全局替换。
  2. 命中短语：`同一批 memory`、`不写 memory`、`当日 memory`、`留在 memory`、`Memory 单写`、`memory 封存`、`在 memory 标`。
  3. 改完读一遍上下文，确保不是把别的 memory 改错。
- **Verification:** 七个短语各自计数为 0。

### 白名单：四类 memory 不许动

全局替换会打断契约。以下必须原样保留：

| 对象 | 为什么不能动 | 现状数 |
| :--- | :--- | ---: |
| `announce.memory_summary` | 工位间交接的字段名，改名即断链 | 14 |
| `recommendation` YAML 的 `memory:` 键 | 交付台账的字段键 | 1 |
| `data/pipeline.md` 的 `USE memory` | ETLX 临时表名，与日志无关 | 2 |
| `graphify ... --memory-dir graphify-out/memory` | Graphify 自己的记忆目录 | 10 |

`sqlite3.connect(":memory:")` 属 Python 内存库，同样不动。

---

## Verification Contract

改动前基线：`memory/` 存在，18 处引用，`journal.md` 为 0。

| 检查 | 命令意图 | 当前 | 目标 |
| :--- | :--- | ---: | ---: |
| 目录消失 | `test -d memory` | 真 | 假 |
| 路径引用清零 | 规则层（`AGENTS/README/STRATEGY/skills`，排除 `graphify-out/memory`） | 18 | 0 |
| 日志到位 | `data/*/journal.md` 计数 | 0 | 23 |
| 旧名残留 | `data/*/{日期}.md` 计数 | 0 | 0 |
| 复盘日期口径 | 全仓 `{复盘日期}` 计数 | 6 | 0 |
| 概念名清零 | U7 七个短语命中行数 | 17 | 0 |
| **复盘归属** | **`写 D+1` 与 `{复盘日期` 命中** | **2 / 3** | **0 / 0** |
| **裸 memory 二轮** | **白名单外 `memory` 命中** | **6** | **0** |
| 白名单不动 | `memory_summary` / `USE memory` / `--memory-dir` | 14 / 2 / 10 | 同 |
| 长期记忆未动 | `MEMORY.md` 在根且内容哈希不变 | 是 | 是 |
| 历史保留 | `git status` 中 rename 数 | 0 | 23 |
| 闸门未削弱 | `AGENTS.md` 闸门表行数 | 10 | 10 |

「路径引用清零」必须同时满足：`memory/` 目录已删，且没有任何文档还在教旧路径。只看目录会漏掉文档。

`data/*/journal.md` 内的历史提及不改：那是当时发生过的记录，不是现行规则。测量范围限定在规则层。

---

## Definition of Done

- [ ] U1–U7 完成，`git status` 显示 23 条 rename 与 14 个 `.md` 修改。
- [ ] 十二条验证达到目标，改动类每条都在改动前确认过失败。
- [ ] `MEMORY.md` 的 SHA256 与改动前一致。
- [ ] `AGENTS.md` 十道闸门一字未改。
- [ ] 未改 `.db`，未写脚本，未新增文件。
- [ ] 未提交 Git，等主人明确指令。
