---
title: "Work Order Contract Closure - Plan"
type: "docs"
date: "2026-11-05"
artifact_contract: "ce-unified-plan/v1"
product_contract_source: "ce-plan-bootstrap"
execution: "knowledge-work"
---

## Goal Capsule

- **Objective:** 执行者读到 `work_order` 时，只有一个托盘归属、一套字段名。抓取批次与停线口径不再互相打架。
- **Means:** 补齐托盘 2 的定义并对齐文字，不新增任何文件（KTD1、KTD2、KTD3）。
- **Authority Hierarchy:**
  1. `AGENTS.md` 硬闸门（零脚本、数据真实、EvoOntology 只读）
  2. `skills/deep-analysis/SKILL.md` 的接单门字段定义
  3. 本计划的契约收口
- **Stop Conditions:** 改动需要新建脚本、新增文件、修改 SQL 或削弱 `AGENTS.md` 十道闸门时，立即停线。
- **Execution Profile:** 纯文字修订，不跑爬虫，不推演，不改数据库。

---

## Product Contract

### Summary

`work_order` 被登记成托盘 1，但它真正的托盘 2 在 `README.md` 里根本没有定义。本计划补上定义并对齐文字，不新增文件。

### Problem Frame

`work_order` 是阶段 0 交给阶段 1 的场次清单。它不承担范围判定——范围由 `meta.md` 的开球时间列加用户指定时段直接得出。

它现在有四处文字缺口：

1. **托盘 2 没有定义。** `README.md` 只登记托盘 1、3、4、5，没有托盘 2。而 `skills/deep-analysis/SKILL.md:56` 说「托盘 2 = `work_order`」。这个托盘在架构文档里不存在。
2. **托盘归属写错。** `README.md:129` 说 `work_order` 随托盘 1 进入推演；托盘 1 的正式定义是 `meta.md` 加 `.db`，不含 `work_order`。
3. **字段名有单复数两种写法。** `skills/deep-analysis/SKILL.md:86` 与 `:92` 用 `work_order`，`:88` 用 `work_orders`。
4. **抓取上限有两种说法。** `AGENTS.md:90` 要求 `work_order` 内的场次一次抓完；`skills/match-scraper/SKILL.md:194` 写「多场按 1–3 场串行」。

同一个词承载多种含义，正是「零耦合、超高内聚」要消除的东西。

### Requirements

**契约归属**

- R1. `work_order` 必须归属零件托盘 2，且该托盘必须在 `README.md` 有明确定义。
- R3. `work_order` 交接包的名称在全仓库必须只有一种写法：`work_order`。`counts.work_orders` 是统计标签，不属交接包名称，保持原样。

> R2 已撤销。原计划要求把 `work_order` 落盘为 `data/{销售日}/work_order.json`。复核后确认 `meta.md` 的开球时间列已足够界定范围，新增文件属过度设计。

**批次与停线**

- R4. 「1–3 场」必须只表示派单批次上限，不得作为 `work_order` 的抓取总量上限。
- R5. 闸门 9 与阶段 1 必须同用 `work_order` 界定范围；跳过的场次必须计入交付停线清单，不得缩表。

### Success Criteria

- `README.md` 出现「零件托盘 2」的定义，并与 `deep-analysis` 的说法一致。
- `work_order` 与「托盘 1」不再出现在同一句。
- `work_orders` 在 `skills/deep-analysis/` 命中为 0。
- 「多场按 1–3 场串行」在仓库中命中为 0。

### Scope Boundaries

- **In Scope:** `AGENTS.md`、`README.md`、`skills/deep-analysis/SKILL.md`、`skills/match-scraper/SKILL.md` 四处文字。
- **Deferred to Follow-Up Work:** `README.md` 的架构图补托盘 2 与托盘 5 两个节点。该图现在只画了 T1、T3、T4，属既有缺口，与文字对齐分开处理。EvoOntology 的 `data_source` 改为任务级参数以实现并行推演，另立方案。
- **Outside this product's identity:** 新增任何文件；改写 `skills/recommendation/SKILL.md` 的统计标签；修改推演逻辑；修改 `data/pipeline.md` 的 SQL。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **不为 `work_order` 新增落盘文件。** (session-settled: user-directed — chosen over 落盘 `work_order.json`: `meta.md` 的开球时间列已能界定早场晚场，第三个文件没有消除任何歧义)
- KTD2. **托盘编号以 `deep-analysis` 的定义为准，并回填 `README.md`。** 消费方定义交接包编号；`README.md` 缺托盘 2 是登记遗漏，不是另一种编号方案。
- KTD3. **「1–3 场」保留为派单批次上限。** 它与 `AGENTS.md` 调度纪律「每批最多三个单场子代理」已经一致。改动方向是补全语义，不是删除数字。

---

## Implementation Units

### U1. 托盘 2 定义与名称对齐

- **Goal:** 让托盘 2 在架构文档中存在，并让 `work_order` 的写法只有一种。
- **Requirements:** R1, R3
- **Dependencies:** None
- **Files:** `README.md`, `skills/deep-analysis/SKILL.md`
- **Approach:**
  1. `README.md:129`：把「`work_order` 随托盘 1 进入推演」改为「**零件托盘 2**：`work_order`（阶段 0 场次清单），随托盘 2 进入推演」。该句同时完成定义与归属。
  2. `skills/deep-analysis/SKILL.md:88`：把 `work_orders` 改为 `work_order`。同文件第 86 行定义字段、第 92 行写派单，两处都用单数。
  3. 不改 `skills/recommendation/SKILL.md:188` 的 `counts.work_orders`；它是统计标签，不是交接包名称。
- **Test expectation:** none — 纯契约文字，无行为代码。
- **Verification:** `README.md` 出现「零件托盘 2」；托盘 1 与 `work_order` 不再同句；`work_orders` 在 `skills/deep-analysis/` 命中为 0。

### U2. 抓取批次语义补全

- **Goal:** 让「1–3 场」只表示派单批次，不再限制 `work_order` 的抓取总量。
- **Requirements:** R4
- **Dependencies:** U1
- **Files:** `skills/match-scraper/SKILL.md`
- **Approach:**
  1. 第 194 行的「多场按 1–3 场串行」改为「每批 1–3 场派单，批次间串行，直到 `work_order` 抓完」。
  2. 保留同句的「同一域名单并发」，不改并发约束。
  3. 不改第 212 行「下一场仍按单场串行」；它与逐场抓取一致。
- **Test expectation:** none — 纯契约文字。
- **Verification:** 「多场按 1–3 场串行」命中为 0；「直到 `work_order` 抓完」命中为 1。

### U3. 闸门 9 用词与跳过口径

- **Goal:** 让闸门 9 与阶段 1 用同一个范围词，并写清跳过场次在交付阶段仍要停线。
- **Requirements:** R5
- **Dependencies:** U1
- **Files:** `AGENTS.md`
- **Approach:**
  1. 第 84 行闸门 9：「当期应分析 N 场全部进表」改为「`work_order` 内 N 场全部进表」。
  2. 第 90 行阶段 1 末尾补一句：「跳过的场次计入交付停线清单，不得缩表。」
  3. 不改十道闸门的其余九条与判定列。
- **Test expectation:** none — 纯契约文字。
- **Verification:** 「当期应分析」命中为 0；「停线清单」命中为 1；闸门表仍为 10 行。

---

## Verification Contract

所有门在改动前必须先失败。下表当前列是实测命中数。

| 检查 | 命令意图 | 当前 | 目标 |
| :--- | :--- | ---: | ---: |
| 托盘 2 有定义 | `README.md` 搜 `零件托盘 2` | 0 | 1 |
| 托盘归属唯一 | `README.md` 搜 `work_order.*托盘 1` | 1 | 0 |
| 字段名统一 | `skills/deep-analysis` 搜 `work_orders` | 1 | 0 |
| 统计标签不改 | `skills/recommendation/SKILL.md` 搜 `counts.*work_orders` | 1 | 1 |
| 批次语义 | `skills/match-scraper/SKILL.md` 搜 `多场按 1–3 场串行` | 1 | 0 |
| 范围词统一 | `AGENTS.md` 搜 `当期应分析` | 1 | 0 |
| 闸门未被削弱 | `AGENTS.md` 闸门表行数 | 10 | 10 |
| 零新增文件 | `git status --short` 的 `??` 数 | 0 | 0 |

`统计标签不改`、`闸门未被削弱`、`零新增文件` 是无增长守卫，配合前面几条规则保留门使用。

---

## Definition of Done

- [ ] U1–U3 全部完成，`git status` 只显示四个 `.md`，无新增文件。
- [ ] 八条验证达到目标值，且改动类每条都在改动前确认过失败。
- [ ] `AGENTS.md` 十道闸门判定列一字未改。
- [ ] `skills/recommendation/SKILL.md` 一字未改。
- [ ] 未新建脚本，未修改 `data/pipeline.md`。
- [ ] 未提交 Git，等主人明确指令。
