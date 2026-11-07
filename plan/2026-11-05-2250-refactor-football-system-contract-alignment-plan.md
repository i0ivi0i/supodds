---
title: "Football System Contract Alignment - Plan"
type: "docs"
date: "2026-11-05"
artifact_contract: "ce-unified-plan/v1"
product_contract_source: "ce-plan-bootstrap"
execution: "knowledge-work"
---

## Goal Capsule

- **Objective:** 让足球推演系统的**规则文本**与系统实际运行方式一致：批量进货的编排有明确归属、ETL 去重规则有唯一 owner、推演规约内部不再自相矛盾。完成后，任何执行者读规约即可跑出与现在相同的流程，无需临场发明，也无需新增任何脚本。
- **Means:** 只改已有 Markdown 规约与技能文件的文字，零新增文件、零新增脚本（KTD1）。
- **Authority Hierarchy:**
  1. `AGENTS.md` 硬闸门（零脚本、数据真实、EvoOntology 只读）
  2. 七表 SQLite 唯一真相源
  3. 各 skill 的工位契约
  4. 本 plan 的修正意见
- **Stop Conditions:** 任何改动需要新建 `.py`/`.sh`/`.ps1` 或改动生产脚本时，立即停线；任何改动削弱 `AGENTS.md` 硬闸门时，立即停线。
- **Execution Profile:** 纯文本编辑，逐条验证。不跑爬虫、不推演、不改数据库。

---

## Product Contract

### Summary
本方案修补足球系统里四处**规则文本与真实运行脱节**的地方：批量进货无编排归属、ETL 去重无规则 owner、以及推演规约内部两处自相矛盾的死尺子。全部为文字修订，不改任何代码。

### Problem Frame
系统当前能跑，但**规则讲不清自己怎么跑**。三个具体症状：

1. **批量进货是临时发明的流程**：`AGENTS.md` 的调度纪律只规定了派单批次，没规定进货批次。执行者每次都要临场决定"抓一场还是抓一批"，导致流程不稳定。
2. **`pipeline.md` 的 `SELECT DISTINCT` 没有规则出处**：去重逻辑已写进 SQL（HEAD 提交 `bc21de2`），但 `match-scraper` 的规则文件里一个字都没写。下次有人重写这条 SQL，会重新引入主键冲突。
3. **推演规约内部自相矛盾**：`01` 第 172 行要求"退盘升水必须双态辨析、严禁机械判弃守"，第 246 行却写"名气方浅让或退盘是弃守高危信号"；`02` 第 196 行强制"首选必须果断单挑【平局】"，与全系统"严禁一票否决"的原则直接冲突。

这三类问题的共同点是：**同一件事在两处有两种说法，或根本没有说法**。这正是"零耦合/超高内聚"要消除的东西——不是缺代码，是缺唯一真相源。

### Requirements

#### 编排归属
- R1. `AGENTS.md` 的调度纪律必须写明进货阶段的批次规定：一次抓完当期全部待进货场次，逐场落盘与质检，再进入推演。
- R2. 进货批次规定必须复用现有 `ingest_spider.py` 与 `pipeline.md` ETLX 链路，不得引入新脚本。

#### 规则唯一真相源
- R3. `match-scraper` 的规则文件必须写明：`欧指变盘` 等变盘表按七项主键整行去重，同一时刻三项赔率完全相同的重复推送只入一条；同一分钟内的真实调价必须保留。

#### 规约内部一致性
- R4. `01-看数与物理基准.md` 中"名气方退盘"的表述必须与同文件的双态辨析（去泡沫回归 vs 真实弃守）一致，不得保留单向死亡判定。
- R5. `02-三盘定价.md` 中关于高平赔深盘的落槌条款必须是柔性对冲建议，不得保留"必须单挑平局"的强制命令。

### Success Criteria
- 任意执行者只读 `AGENTS.md` + `match-scraper/SKILL.md`，就能复现"批量进货 → 逐场质检 → 逐场推演"的完整流程，无需询问。
- 在 `skills/deep-analysis/references/` 中搜索"必须果断单挑"、"弃守高危信号"，命中数为 0。
- 在 `skills/deep-analysis/` 中搜索具体场次编号（如 `2993837`），命中数为 0。

### Scope Boundaries
- **In Scope:** 四个已有文件的文字修订（`AGENTS.md`、`skills/match-scraper/SKILL.md`、`skills/deep-analysis/references/01-看数与物理基准.md`、`skills/deep-analysis/references/02-三盘定价.md`、`skills/deep-analysis/references/03-裁决与交接.md`）。
- **Deferred to Follow-Up Work:** EvoOntology `data_source` 从固定路径改为任务级参数（多 workspace 并行推演）。需改 `.evoontology/project.json` 契约层，另立方案。
- **Outside this product's identity:** 新增任何调度脚本或质检脚本；把推演规则写进本体层；恢复泊松模型。

---

## Planning Contract

### Key Technical Decisions

- **KTD1. 零新增文件，只改已有文字 (session-settled: user-directed — 零脚本闸门胜于新建自动化脚本)**
  批量进货不需要代码：现有 `ingest_spider.py` 逐场调用 N 次即可，质检用 ETLX 输出的 `violations` 与 SQLite 内置 `PRAGMA integrity_check`。新建脚本既违反硬闸门第 3 条，也把"调度纪律"这件本该由主会话执行的事，错误地固化成了代码。
  *(Governs R1, R2)*

- **KTD2. 去重规则归 `match-scraper`，SQL 只做实现**
  `pipeline.md` 是 ETL 实现文件，不是规则文件。规则必须写在 `match-scraper/SKILL.md` 或 `references/data-integrity-gates.md`，SQL 只是它的实现。这样重写 SQL 的人会先读到规则。
  *(Governs R3)*

- **KTD3. 死尺子只修矛盾处，不重写整段**
  `01` 第 172 行、`02` 第 100 行附近已有完整的双态辨析机制，是正确的。只需把与之打架的孤立句子改写成同一套语言，不新增章节、不重写机制。
  *(Governs R4, R5)*

### Assumptions
- 执行者具备修改 Markdown 规约的权限，且改动后由主人人工复读确认语义。
- `data/pipeline.md` 的 `SELECT DISTINCT` 已在 HEAD（`bc21de2`），本次不再改 SQL。

---

## Implementation Units

### U1. 在 `AGENTS.md` 写明进货批次纪律
- **Goal:** 让"一次抓完、逐场质检、再逐场推演"成为书面纪律，不再靠临场判断。
- **Requirements:** R1, R2
- **Dependencies:** None
- **Files:** `AGENTS.md`
- **Approach:**
  1. 在第三章「工位与调度」的**调度纪律**段落后追加一条「进货纪律」，三句话说明：一次抓完当期全部待进货场次；抓完逐场跑七表质检；质检通过的才进入推演队列。
  2. 明确写出"用现有 `ingest_spider.py` 逐场调用，不新建脚本"。
  3. 不改动已有的派单批次规定（每批最多三个子代理）。
- **Test expectation:** none — 纯规约文字，无行为代码。
- **Verification:** 读 `AGENTS.md` 第三章，能看懂进货阶段的完整顺序与所用工具。

### U2. 给 ETL 去重规则一个 owner
- **Goal:** 让 `pipeline.md` 里的 `SELECT DISTINCT` 有规则出处，防止被后来的改写者删掉。
- **Requirements:** R3
- **Dependencies:** None
- **Files:** `skills/match-scraper/SKILL.md`
- **Approach:**
  1. 在 §3 模式二（27 端点）之后、§4 ETLX 之前，加一小段「变盘表去重律」。
  2. 内容：三张变盘表按七项主键整行去重；同一时刻三项赔率完全相同的重复推送只入一条；同一分钟内的真实调价必须保留。
  3. 一句话点明这条规则的实现位置是 `data/pipeline.md` 的 `SELECT DISTINCT`，规则 owner 在本文件。
- **Test expectation:** none — 纯规约文字。
- **Verification:** 在 `skills/match-scraper/` 搜索"去重"，能命中本段；`pipeline.md` 的 `SELECT DISTINCT` 与之语义一致。

### U3. 修 `01` 的单向死亡判定
- **Goal:** 让"名气方退盘"不再被一句话判死，与同文件的双态辨析对齐。
- **Requirements:** R4
- **Dependencies:** None
- **Files:** `skills/deep-analysis/references/01-看数与物理基准.md`
- **Approach:**
  1. 定位第 246 行「名气方浅让或退盘是弃守高危信号」。
  2. 改为：名气方的浅让或退盘只是风险线索，须结合去水绝对胜率与亚盘门槛判定是初盘溢价去泡沫回归，还是真实弃守。
  3. 不改动第 172 行的双态辨析段，它是正确基准。
- **Test expectation:** none — 纯规约文字。
- **Verification:** 在 `01` 中搜索"弃守高危信号"，命中数为 0；搜索"去泡沫"，第 172 行与第 246 行使用同一套判据。

### U4. 修 `02` 的强制单挑平局
- **Goal:** 把"首选必须果断单挑平局"改为柔性对冲建议，消除与全系统反一票否决原则的冲突。
- **Requirements:** R5
- **Dependencies:** None
- **Files:** `skills/deep-analysis/references/02-三盘定价.md`
- **Approach:**
  1. 定位第 196 行「落槌执行门禁（Anti-Draw-Veto 强制首选/双选对冲）」。
  2. 保留"不要把高平赔误读为强队必打出"的合理提醒，删除"首选必须果断单挑平局"的强制命令。
  3. 改为：高平赔深盘时重点审计平局筹码真空与冷平对冲价值，可考虑以平局作搏冷或次选对冲；若首选客胜，让球盘应重点防范受让方赢盘；最终由大模型结合全盘张力柔性裁决。
- **Test expectation:** none — 纯规约文字。
- **Verification:** 在 `02` 中搜索"必须果断单挑"，命中数为 0。

### U5. 清掉 `03` 里的具体场次编号
- **Goal:** 恢复 H2 抽象律，规约不登记具体赛事代号。
- **Requirements:** 无直接 R；属 H2 硬习惯。
- **Dependencies:** None
- **Files:** `skills/deep-analysis/references/03-裁决与交接.md`
- **Approach:**
  1. 定位第 310 行引用 `memory/2026-10-29.md` 与 `2993837` 的说明行。
  2. 改为不指名的表述：字段形状以上方模板为准，实战填充示例归 `MEMORY.md` 战法库，本册不登记具体场次编号。
- **Test expectation:** none — 纯规约文字。
- **Verification:** 在 `skills/deep-analysis/` 中搜索 `2993837`，命中数为 0。

---

## Verification Contract

| 检查 | 命令意图 | 通过条件 |
| :--- | :--- | :--- |
| 零新增脚本 | `git status --short` | 只有 5 个 `.md` 被标记修改，无 `??` 的 `.py`/`.sh`/`.ps1` |
| 死尺子清除 | 在 `skills/deep-analysis/references/` 搜 `必须果断单挑`、`弃守高危信号` | 各 0 命中 |
| 抽象律恢复 | 在 `skills/deep-analysis/` 搜 `2993837` | 0 命中 |
| 去重规则有 owner | 在 `skills/match-scraper/` 搜 `去重` | ≥1 命中 |
| 进货纪律有归属 | 在 `AGENTS.md` 搜 `进货纪律` 或批次规定 | ≥1 命中 |
| 硬闸门未削弱 | 读 `AGENTS.md` 第二章十道闸门 | 十条逐字未变 |

---

## Definition of Done

- [ ] 五个文件按 U1–U5 改完，`git status` 只显示这五个 `.md`，没有任何新增脚本或新增文件。
- [ ] 五条 verification 全部通过。
- [ ] `AGENTS.md` 十道硬闸门一字未改。
- [ ] 改动未提交 Git（等主人明确指令）。
- [ ] 主人复读这五处改动，确认语义符合本意。
