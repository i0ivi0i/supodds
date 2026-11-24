---
title: "docs: 修复浅盘平半 N 型强锁越界与次选防平误排"
type: docs
execution: knowledge-work
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
date: 2026-11-24
scope:
  - "skills/deep-analysis/SKILL.md"
  - "skills/deep-analysis/references/03-裁决与交接.md"
  - "skills/deep-analysis/wiki/log.md"
---

# 修复计划：修复浅盘平半 N 型强锁越界与次选防平误排

## Goal Capsule

- **Objective**：消除浅盘平半（`-0.25`）推演中「早中盘单次水位回弹强行推翻 8 核第一概率项与公允水护主」以及「误把锁平 `not: #1` 当作禁止将平局纳入次选」两类系统性误判，同时不回退深盘出货与平手盘共识走弱识别能力。
- **Means**：收紧 `SKILL.md` L345 的 N 型二次派发强锁边界（限定深盘高水或临盘 `<= 3h` 且击穿 `w_fair`），在 `SKILL.md` L338 与 `references/03-裁决与交接.md` L11 明确 `not: #1` 仍保留「让球方独赢 + 平」双选对质并补回浅盘小球冷平兜底；严控 `SKILL.md` 字节数不增长（`<= 45,925 B`），并以零剧透隔离双盲复测验收（KTD1–KTD3）。
- **Authority Hierarchy**：`AGENTS.md`（H2 量化防劣化三铁律 / H3 SSOT / H4 省上下文）> 本计划 Product Contract > 局部表述偏好。
- **Stop Conditions**：
  1. 若修改后 `skills/deep-analysis/SKILL.md` 体积突破 `46,080 B` 立即停止并精简；
  2. 若出现队名、场次 ID、裸数字一票否决死尺子立即驳回；
  3. 未获主人明确批示前禁止实施或提交 Git。
- **Execution Profile**：`knowledge-work`（规约微调 + `validate.py --strict` + Graphify 增量同步 + 隔离盲测回归）。

## Product Contract

### Summary & Problem Frame

基于 `2026-11-23` 只读根因审计，数据抓取（`--verify-db` 零违规）、EvoOntology 只读看数（20 项约束全过）与体彩隔离均无异常；两场双选全黑分别暴露：

1. **规则层冲突**：`skills/deep-analysis/SKILL.md#L345` 在 `2026-11-22` 修复平手盘时引入的「`w_actual >= w_opp` 或 `>= 0.98` 或 `> w_fair`」OR 条件未区分平半盘（`-0.25` 半退本结构下 `w_fair` 天然位于 `1.01–1.19`）与临盘时窗，导致开球前约 `7h` 的 `+0.06` 单次回弹强锁翻面，架空了 `wiki/playbooks/head-fake.md#L71`（明示 `delta_w_late` 非单场裁决线）与 `w_actual < w_fair` 公允反证。
2. **执行层误读**：`skills/deep-analysis/references/03-裁决与交接.md#L11` 的「禁套锁平」被误读为排除平局次选，忽略了 `wiki/playbooks/draw-compression-lock.md#L38-L40` `instead` 明确保留的「让球方独赢 + 平」候选，叠加丢失旧版「临盘 `W4/W5` 时窗门禁」与「小球冷平次选兜底」智慧。

### Requirements

- **R1（拔除浅盘平半 N 型一刀切强锁）**：在 `skills/deep-analysis/SKILL.md#L345` 中，非深盘（平手/浅盘）的 `delta_w_late >= +0.05` 默认仅作反证降信心与复核信号；仅当同时满足**临盘窗口（`最新距开球h <= 3`）且实盘击穿同场公允水（`w_actual > w_fair`）**，或属于**深盘高水/掩护出货算子**时，才触发强锁受让不败；严禁在 `w_actual <= w_fair` 的平半盘上以 `w_actual >= w_opp` 或 `>= 0.98` 强行推翻 8 核 OO-EPC 第一概率项。
- **R2（补回浅盘小球次选防平与消除 `not: #1` 误读）**：在 `skills/deep-analysis/SKILL.md#L338` 与 `skills/deep-analysis/references/03-裁决与交接.md#L11` 同步澄清——触及 `draw-compression-lock.md` `not: #1` 仅禁止将「平局」机械抬升为锁平首选，**不禁止**将「平局」纳入次选对质；浅盘平半配主流小球（`<= 2.5` 小水低于大水）且受让胜率与平局概率差距较窄（`<= 2.0pp`，对照表 1 体制 A）时，须将【平】作为次选核心候选完成三端对质。
- **R3（临盘复核操作约定，不改硬门禁）**：明确早中盘（距开球 `> 6h`、首发 0 行）产出的赛前卡属早中盘初判；重点场次在开球前 `1~3h` 首发落地后，按现有 `skills/post-review/references/03-巡检与Evo环境.md` ② 动态复核流程触发一次重抓复核（不新增定时脚本，不设开球时钟接单拦阻）。
- **R4（SSOT、体积与零劣化约束）**：仅修改 `skills/deep-analysis/SKILL.md`（L338、L345）、`skills/deep-analysis/references/03-裁决与交接.md`（L11）与 `skills/deep-analysis/wiki/log.md` 3 个文件；`wiki/playbooks/head-fake.md` 与 `draw-compression-lock.md` 正文本已自洽，只做指针引用不重复抄写；`SKILL.md` 改后严格 `< 46,080 B`（目标 `<= 45,925 B`）；全程禁止写入任何队名、场次 ID 或历史比分（守 `AGENTS.md` H2）。

### Scope Boundaries / Non-Goals

- 不修改 `.evoontology` 本体与激活版本；
- 不修改 `match-scraper` 采集脚本或数据库七表结构；
- 不引入皇冠波胆新爬虫；
- 不改动历史 `data/` 卡片、`data/*/journal.md` 或 `skills/post-review/references/04-累计战绩与复盘总表.md`；
- 不执行 `git commit` 或 `git push`。

## Planning Contract

### H1 方案对比与取舍

| 候选方案 | 改动范围 | 优点 | 缺点 / 取舍 |
| :--- | :--- | :--- | :--- |
| **方案 A（采用）** | 仅改 `SKILL.md`（L338、L345）+ `03-裁决与交接.md`（L11）+ `wiki/log.md` | 复用已自洽的 `head-fake.md#L71` 与 `draw-compression-lock.md#L38-L40`，最小手术消除规则冲突与误读，符合 H3/H4 减法优先 | 需严格压缩 `SKILL.md` 新增措辞以维持 `<= 45,925 B` |
| **方案 B（放弃）** | 重写 `head-fake.md` / `draw-compression-lock.md` 正文并新增波胆抓取 | 覆盖表面更多维度 | 与现有 Wiki 正文重复制造第二真源（违 H3），且超出本次根因范围 |

### Key Technical Decisions (KTD)

- **KTD1（平半盘与平手盘的公允水分离）**：平手盘（`0.0`）下 `w_actual >= w_opp` 反映失低水；平半盘（`-0.25`）因半退本结构 `w_fair` 天然 `>= 1.00`，必须以 `w_actual > w_fair` 作为击穿基准，不得拿 `>= 0.98` 或 `>= w_opp` 替代。
- **KTD2（临盘时窗隔离早中盘噪音）**：沿用 `head-fake.md` 表 2 窗口定义（`最新距开球h <= 3` 对应 `W4/W5`），防止开球前 `7~10h` 的单次盘内呼吸触发终盘级强锁。
- **KTD3（`not: #1` 解耦“禁锁平首选”与“次选防平”）**：明晰 `draw-compression-lock.md` `not: #1` 的真实含义是转入 `multi-book-consensus-collapse.md` 保让球方第一主权，而非抹杀平局纳入次选三端对质的资格。

### Consumer Handoff Field Checklist

`cards/{matchId}.yaml`（`card_version: 3`）、`final_answer` JSON、`journal.md` 索引行与 `skills/recommendation/SKILL.md` 7 列表消费字段均**零变更**，下游无需任何适配。

## Implementation Units

### U1. 收紧 `skills/deep-analysis/SKILL.md` L338 与 L345

- **Target**：`D:/100-工作/200-交易/倍率分析推演/skills/deep-analysis/SKILL.md`（L338 步 9 关键点；L345 前后台绝对自洽）。
- **Action**：
  1. **L345 改写方向**：将现有 `N 型二次派发（delta_w_late >= +0.05）仅在深盘高水或终盘破防（w_actual >= w_opp 或 >= 0.98 或 > w_fair）时触发强锁` 收紧为：非深盘（平手/浅盘）下 `delta_w_late >= +0.05` 仅作反证降信心与复核信号；唯有同时满足临盘 `最新距开球h <= 3` 且实盘击穿公允水（`w_actual > w_fair`），或深盘高水/触发【掩护出货算子】时，才触发强锁受让赢盘/受让不败；严禁在 `w_actual <= w_fair` 的平半盘上凭早中盘单次回弹或 `w_actual >= w_opp` / `>= 0.98` 推翻 8 核 OO-EPC 第一概率项。
  2. **L338 改写方向**：在步 9 关键点补齐浅盘小球次选防平句式——浅盘平半配主流小球（`<= 2.5` 小水低于大水）且受让胜率与平局概率差距较窄（`<= 2.0pp`）时，触及 `draw-compression-lock` `not: #1` 仅禁把平局机械抬为首选，仍须将【平】纳入次选三端对质。
  3. **字节预算控制**：精简冗余助词，确保 `SKILL.md` 改后严格 `< 46,080 B`（目标 `<= 45,925 B`），且不改动第 21 节 6 条 SQL。

### U2. 澄清 `skills/deep-analysis/references/03-裁决与交接.md` L11

- **Target**：`D:/100-工作/200-交易/倍率分析推演/skills/deep-analysis/references/03-裁决与交接.md`（L11 `W3` 检查行）。
- **Action**：将 `禁套锁平并转引 playbooks/multi-book-consensus-collapse.md` 澄清为 `禁套锁平首选（仍保留平局纳入次选对质）并转引 playbooks/multi-book-consensus-collapse.md`。

### U3. 更新日志、OKF 校验与 Graphify 增量同步

- **Targets**：`D:/100-工作/200-交易/倍率分析推演/skills/deep-analysis/wiki/log.md`、`graphify-out/graph.json`。
- **Action**：
  1. 在 `wiki/log.md` 追加一条简洁维护记录（写清收紧平半 N 型强锁边界与次选防平澄清，严禁写入任何队名、场次 ID 或历史赛果）；
  2. 运行 OKF `validate.py --strict` 验证 `skills/deep-analysis/wiki`；
  3. 按 `skills/post-review/references/03-巡检与Evo环境.md §8.5` 调用官方增量入口更新 Graphify 图谱，并核对受影响节点与完成状态。

### U4. 隔离双盲回归验收（`cache/scratch/blind_*` 沙箱）

- **Action**：在不触碰生产 `data/` 与 `journal.md` 的前提下，派独立 Subagent 于隔离沙箱中对以下 4 类既有赛前 `.db` 快照做零剧透双盲复测（不提供任何赛果提示）：
  1. **高压修复样本 A（KTD1 + KTD2）**：浅盘平半公允护主 + 早中盘单次水位回弹样本，验证不再越界强锁翻面、保留 8 核第一概率项；
  2. **防平补漏样本 B（KTD3）**：浅盘平半 + 主流小 2.5 低水 + 客平窄差样本，验证不再误读 `not: #1` 排斥平局，将【平】纳入次选对质；
  3. **反例不回归样本 C**：既有深盘高水或真实破防（`w_actual > w_fair`）样本，验证受让不败识别能力零回退；
  4. **无偏随机抽检样本 D**：从未纳入本轮诊断池的独立销售日场次，验证无副作用漂移。

## Verification Contract

1. **G1（N 型宽松 OR 条件清除）**
   - 断言命令：`rg -n 'w_actual >= w_opp 或 >= 0\.98 或 > w_fair' skills/deep-analysis/SKILL.md`
   - 改前实测基线：`1` 命中（`L345`）；改后预期：`0` 命中。
2. **G2（新边界与次选防平落地）**
   - 断言命令：`rg -n '最新距开球h <= 3|w_actual > w_fair|纳入次选' skills/deep-analysis/SKILL.md skills/deep-analysis/references/03-裁决与交接.md`
   - 改前实测基线：`0` 命中；改后预期：`>= 2` 命中且同时覆盖 `SKILL.md` 与 `03-裁决与交接.md`。
3. **G3（体积上限、OKF 严格校验与格式洁净）**
   - 断言命令：
     - `(Get-Item 'skills/deep-analysis/SKILL.md').Length`（改前实测：`45925`，改后须 `< 46080` 且目标 `<= 45925`）；
     - OKF `validate.py --strict skills/deep-analysis/wiki`（预期 `0 errors, 0 warnings`）；
     - `git diff --check`（预期退出码 `0`）。
4. **G4（防过拟合与隔离盲测）**
   - 断言：`git diff skills/` 中不得出现具体队名或 7 位比赛 ID（`0` 命中）；U4 隔离沙箱 4 场双盲复测全部产出符合 KTD1–KTD3，且 `git status --short data/` 无非预期改动。

## Definition of Done

- U1–U3 已完成且仅改动 `scope` 内文件（外加官方 Graphify 图谱产物）；
- G1–G4 全部实测通过并打印实测输出；
- U4 隔离双盲 4 场验收全部通过，生产 `data/` 与 `04-累计战绩与复盘总表.md` 保持洁净；
- 未在未经主人授权的情况下执行 `git commit` 或 `git push`。
