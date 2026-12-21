---
title: Cold-Start Order Competition and Explicit Counterproof Gate - Plan
type: refactor
date: 2026-12-21
topic: cold-start-order-competition
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Cold-Start Order Competition and Explicit Counterproof Gate - Plan

## Goal Capsule

- **Objective:** 消除冷启动期推演大脑把「统计校准层弃权」误当作「退回最低欧赔」的静默退缩，使具备合格证据的非热门方向与市场第一项进入可审计的平权裁决。
- **Means:** 混合双轨平权竞选指引、单次调用显式反证门、卡片顶部常驻透出与零 `arbiter.py` 改动兼容边界（KTD1–KTD4）。
- **Product Authority:** 仅覆盖冷启动期 `order[0]` 与 `market_top1` 的竞选权契约、显式反证门及卡片透出；不包括自动按让球打包概率重构主次选，也不改变既有物理翻转通道与历史回执哈希口径。
- **Execution Profile:** 单次变更、单分支交付（不拆多 PR；仓库硬闸门禁未经用户明示「提交git」自动提交、建分支或推送）。
- **Stop Conditions:** 任意既有回归单测失败、破坏 legacy v1 回执哈希兼容、或超出 `final_answer <= 2048 B` / `RECEIPT_MAX_BYTES = 3072 B` 预算上限时停线回报。
- **Owner & Finishers:** 实现与单测由 `ce-work` 执行；行为盲测对照与是否入库由项目所有者最终验收拍板。
- **Open Blockers:** 无。

> Product Contract preservation: Product Contract unchanged (R1–R6, F1, AE1–AE4 preserved verbatim; two previously deferred planning questions resolved under Planning Contract KTD2 and KTD3).

---

## Product Contract

### Summary

在冷启动期（共形预测、Venn-Abers 与 MLP 残差尚未脱离冷启动）下，只要存在 `HEALTHY` 战法、物理线索或 `alt_flip_qualified` 合格非热门候选，它们即与 `market_top1` 平权竞选首选。当合格非热门候选存在而推演仍选 `market_top1` 时，单次调用内启用显式反证门，要求点名给出拒绝该候选的具体反证，并将合格非热门候选与首选/让球互斥状态常驻透出到卡片顶部。

### Problem Frame

在 `n_cal < 20` 的冷启动阶段，共形预测、Venn-Abers 与 MLP 残差无法给出统计校准翻转信号。此时 `arbiter` 代码本身已允许 `order[0]` 凭 `HEALTHY` 战法翻转 `market_top1`，但裁决指引中充斥「无弃守不翻」「缺证即停」等防御性表述，使大模型在面对跨盘矛盾时倾向躲回最低欧赔舒适区。同时，`alt_flip_qualified` 仅为被动提示字段，`003`（`2993908`）复测中出现过 `alt_flip_qualified=[D]`（`draw-compression-lock` 为 `HEALTHY`）且 `P(主不胜) > P(主胜)`，大脑仍静默留在最低欧赔 `H` 并与 `[-1] 让负` 互斥的情况。

### Key Decisions

- **混合双轨平权竞选替代最低赔默认舒适区** `(session-settled: user-approved — chosen over full LLM sovereignty, prompt-only, and dual-head output: preserves grounded-evidence guard against unbacked freestyle flips while removing the lowest-odds default comfort zone whenever a HEALTHY playbook, physical cue, or alt_flip_qualified candidate exists)` — 避免无依据乱翻破坏准度，同时消除冷启动期自动退缩回最低欧赔。Governs R1, R2.
- **单次调用显式反证门替代二次表态与代码代翻** `(session-settled: user-approved — chosen over two-round needs_tiebreak and automatic code flip: avoids extra MCP round-trips and rigid code thresholds while blocking silent retreat to market_top1)` — 以零额外仲裁轮次换取可审计的正面拒斥依据。Governs R3, R4.
- **硬门仅拦截未点名拒绝理由，不拦截已写反证仍选热门** `(session-settled: user-approved — chosen over advisory-only warning and hard-forcing non-favorite flip: avoids deadlocks and anti-favorite bias while preventing lazy omission)` — 保留大脑最终裁决自由度并守住可追责底线。Governs R3, R5.
- **保持既有双轮进化与零死尺子原则** — 沿用 `STRATEGY.md` 与 `AGENTS.md` 基线，不新增单场特例阈值或硬代码翻转补丁。Governs R1, R6.

### Requirements

**Authority and Competition Contract**

- R1. 当统计校准层处于冷启动期时，任何具备 `HEALTHY` 战法、既有物理线索或列入 `alt_flip_qualified` 的非热门方向，均须与 `market_top1` 处于平等竞选地位，裁决指引不得把 `market_top1` 定义为默认首选或要求「无弃守不翻」。
- R2. 裁决指引与提示词须明确区分「统计校准层弃权」与「推演大脑放弃判断」，要求大脑在存在 R1 所列合格非热门候选时先完成三端对称对质再冻结 `order`。

**Explicit Counterproof Gate**

- R3. 当 `alt_flip_qualified` 非空且最终首选仍为 `market_top1` 时，打包核验须强制要求 `key_decision` 点名该合格非热门候选并给出拒绝它的具体反证，完全未点名或空泛敷衍时以硬错误拦截打包。
- R4. 若 `key_decision` 已点名 `alt_flip_qualified` 候选并给出具体反证，打包核验须放行仍选 `market_top1` 的卡片，不得要求二次仲裁调用或强迫翻转。

**Visibility and Compatibility**

- R5. `alt_flip_qualified` 非热门候选列表与 `primary_vs_ah_aligned` 状态须在卡片顶部评估区及交付核对回执中常驻透出，使读者无需翻查底层仲裁返回即可识别是否存在合格非热门候选及首选/让球互斥。
- R6. 改动须保持 `arbiter` 既有物理翻转通道、`primary-1x2-v3` 策略语义及 legacy v1 回执哈希兼容，不引入新的单场魔数或硬代码代翻阈值。

### Key Flows

```mermaid
flowchart TB
  A[冷启动期三盘看数与 Wiki 路由] --> B{存在 HEALTHY 战法 / 物理线索 / alt_flip_qualified?}
  B -->|否| C[按物理证据与三端对质冻结 order]
  B -->|是| D[与 market_top1 平权对称对质后冻结 order]
  D --> E[单次调用 arbitrate_primary_1x2]
  E --> F{alt_flip_qualified 非空 且 首选 == market_top1?}
  F -->|否| G[透出常驻字段并正常封卡]
  F -->|是| H{key_decision 点名候选并含具体反证?}
  H -->|否| I[硬门拦截打包并提示补全反证]
  H -->|是| G
```

- F1. 存在合格非热门候选的冷启动裁决
  - **Trigger:** 统计校准层处于冷启动期，且命中 `HEALTHY` 战法、物理线索或 `alt_flip_qualified` 非空。
  - **Actors:** 推演 Worker、仲裁器、打包核验器。
  - **Steps:** Worker 按 R1–R2 将合格非热门候选与 `market_top1` 平权对质并冻结 `order`；单次调用仲裁器产出回执；若首选仍为 `market_top1` 且 `alt_flip_qualified` 非空，打包核验器执行 R3–R4；最终按 R5 常驻透出候选列表与 `primary_vs_ah_aligned`。
  - **Covered by:** R1, R2, R3, R4, R5, R6.

### Acceptance Examples

- AE1. 静默退回最低赔被拦截
  - **Covers:** R3, R5.
  - **Given:** 仲裁回执返回 `alt_flip_qualified=[{side: "D", reason: "playbooks/draw-compression-lock.md"}]`，且卡片 `picks.1x2_primary` 仍为 `market_top1`（`胜`）。
  - **When:** `key_decision` 未点名 `平`/`D` 及拒绝它的具体反证并执行打包。
  - **Then:** 打包核验以硬错误拒绝，指出缺少对合格非热门候选的显式反证。
- AE2. 显式反证后仍选热门可放行
  - **Covers:** R3, R4, R5.
  - **Given:** 条件同 AE1，但 `key_decision` 已点名 `平`/`D`（`draw-compression-lock`）并写明具体反证理由。
  - **When:** 执行打包核验。
  - **Then:** 打包通过，不要求额外仲裁调用，卡片顶部常驻显示 `alt_flip_qualified` 与 `primary_vs_ah_aligned`。
- AE3. 改选合格非热门候选直接放行
  - **Covers:** R1, R2, R5, R6.
  - **Given:** 存在 `HEALTHY` 战法支持非热门方向（如 `D`），Worker 经平权对质后将 `order[0]` 设为 `D`。
  - **When:** 单次调用仲裁并打包。
  - **Then:** 仲裁正常放行翻选，打包通过且卡片顶部常驻透出状态，不触发反证门阻断。
- AE4. 无合格非热门候选与历史兼容不受影响
  - **Covers:** R6.
  - **Given:** `alt_flip_qualified=[]` 的常规正路场次，或既有 legacy v1 历史回执验签用例。
  - **When:** 执行打包或回执验签。
  - **Then:** 不触发反证门，legacy v1 回执哈希校验保持通过。

### Success Criteria

- 既有回归测试全绿（包含打包契约、仲裁交接及 legacy v1 哈希兼容）。
- 既有 3 场防退化回归对照（`3018894`、`3003992`、`3023549`）不出现首选退化。
- 对 `2993908` 同类冷启动张力局独立盲测时，卡片顶部清晰呈现 `alt_flip_qualified` 与 `primary_vs_ah_aligned`，且不再出现未点名反证的静默退缩。

### Scope Boundaries

- **本轮不包含：** 修改既有物理翻转门槛的数值阈值；新增语义大模型二次裁决轮次；将 `picks.ah` 自动强行替代 `1x2_primary` 决策。
- **Deferred for later:** 让球打包概率与 `1x2` 单项最大概率的联合决策接口重构，待 `v3` 样本累计至 `20 / 30` 场、Venn-Abers 与 MLP 残差通电后基于真实样本外数据评估。
- **Outside this product's identity:** 基于单场完场比分编写特例规则、死尺子或队名补丁。

### Dependencies / Assumptions

- 假设 `arbitrate_primary_1x2` 继续按现有规则返回 `alt_flip_qualified` 且不增加新必填入参。
- 假设后续阶段不自动提交 Git，所有改动待用户明确指令后再入库。

### Sources / Research

- `STRATEGY.md` — 项目双轮进化、反死尺子与反过拟合/反欠拟合战略边界。
- `CONCEPTS.md` — `冻结排序`、`三端对质`、`仲裁回执`、`显式反证门`、`盘赔主权` 与 `双轮进化（快轮 / 慢轮）` 规范术语。
- `MCP/supodds-mcp/engines/arbiter.py` — 既有 `_physical_flip`、`HEALTHY` 战法放行与 `alt_flip_qualified` 生成逻辑。
- `docs/solutions/architecture-patterns/wiki-probabilistic-first-over-hardcoded-arbiter.md` — 演进优先级金字塔（Skill/Wiki 与概率感知优先，代码仅作最后兜底）。
- `docs/solutions/workflow-issues/arbiter-unresolved-evidence.md` — 仲裁 `evidence` 字段位置与校验分离经验。
- `skills/deep-analysis/references/03-裁决与交接.md` — 既有冷启动退化描述、仲裁调用契约及 `PRIMARY_VS_AH_MUTEX` 检查 ④。
- `skills/deep-analysis/scripts/pack_card.py` — 既有 `CONSTANTINOU_DUAL_MARKET_SPLIT`、`primary_vs_ah_aligned` 与 `advisory_warnings` 校验逻辑。
- `tests/test_pack_card.py` — 既有打包契约与 `test_primary_vs_ah_mutex_emits_explicit_flag_and_advisory_warning` 回归测试 Home。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **反死尺子与禁止跟最低赔原则锚定在指引层而非代码代翻** `(session-settled: user-approved — chosen over modifying arbiter.py thresholds or automatic code flip: reinforces that conformal prediction, Bayesian updating, Thompson sampling, Skill/OKF Wiki, XGBoost multi-tree, and MLP residual perception exist to prevent rigid rules and lowest-odds following)` — `03-裁决与交接.md` 必须明确冷启动只代表统计层弃权，绝不把 `market_top1` 当默认首选；`arbiter.py` 保持零改动。Governs R1, R2, R6.
- KTD2. **最小非脆性显式反证门校验策略** — 在 `pack_card.py` 的 `enforce_playbook_preconditions` 中统一对 `verified_arbiter.get("alt_flip_qualified")` 进行校验（确保 `pack_payload` 与 `verify_handoff` 同源执行）：仅当 `phase == "prematch"`、`verified_arbiter` 有效、`alt_flip_qualified` 非空且 `recommended_primary == market_top1` 时触发 `MISSING_ALT_FLIP_COUNTERPROOF`；对每一条候选同时核验 ① `mechanism.contract_card.key_decision` 点名该候选的中文简称、英文代码或战法标识主干（如 `D`/`平`/`平局`/`draw-compression-lock`），② 文本包含至少一个常见反证/拒斥信号词且去除空白后具备实质长度，避免死正则误杀合法中文论证，也不增加第二轮语义裁判。Governs R3, R4.
- KTD3. **字节预算与字段落位** — 保持 `final_answer`（上限 `2048 B`）与 `worker_handoff` 4 键交接包（上限 `< 2048 B`）完全不变；将规范化后的 `alt_flip_qualified` 列表紧邻既有 `primary_vs_ah_aligned` 写入 `announce.comprehensive_assessment` 与外层 `receipt`（上限 `RECEIPT_MAX_BYTES = 3072 B`，常规仅增约 `60–110 B`）。Governs R5, R6.
- KTD4. **零 `arbiter.py` 改动与历史兼容** — 本计划不触碰 `MCP/supodds-mcp/engines/arbiter.py` 与任何常驻 MCP 服务，无需重启 MCP；`legacy` v1 回执无 `alt_flip_qualified` 字段时默认视为空列表，不触发反证门，保持哈希验签 100% 兼容。Governs R6.

### High-Level Technical Design

```mermaid
sequenceDiagram
  participant W as Stage 2 Worker
  participant G as 03-裁决与交接.md 指引
  participant A as arbitrate_primary_1x2 (不变)
  participant P as pack_card.py
  participant C as cards/{matchId}.yaml & receipt

  W->>G: 读取冷启动平权竞选与反死尺子契约 (R1, R2)
  W->>W: 综合三盘、HEALTHY 战法、共形/贝叶斯/TS/MLP 感知冻结 order
  W->>A: 单次正式调用 (11 项既有入参)
  A-->>W: 返回 verified 回执与 alt_flip_qualified
  W->>P: 提交紧凑 JSON（含 key_decision 与 primary_arbiter）
  P->>P: 检验 alt_flip_qualified 非空且 primary==market_top1 (R3, R4)
  alt 缺少点名或反证依据
    P-->>W: exit 1 + MISSING_ALT_FLIP_COUNTERPROOF
  else 已显式反证或已改选非热门或无候选
    P-->>C: 写入 comprehensive_assessment 与 receipt 常驻字段 (R5)
  end
```

- **Directional check sketch (non-prescriptive guidance):**
  - 候选匹配映射：`H -> {胜, 主胜, H}`、`D -> {平, 平局, D}`、`A -> {负, 客胜, A}`，外加去掉路径前缀与 `.md` 后缀的 `reason` 标识（若存在）。
  - 实质反证词信号族示例：`反证 / 否决 / 排除 / 拒绝 / 不成立 / 未触发 / 不足 / 压制 / 不及 / 虽 / 尽管 / 但 / 然而`（实现时保留简洁集合并确保去除空白后有足够字符承载实质理由）。
  - `alt_flip_qualified` 缺省或为历史回执未带键时按 `[]` 处理，不报错。

### System-Wide Impact & Risks

- **无 MCP 重启开销：** 不修改 `MCP/supodds-mcp/`，所有变更均为文档指引、离线打包脚本与单测。
- **误杀合法中文论证风险：** 若 `key_decision` 采用了非常用表达却确实写了拒绝理由，可能误触发 `MISSING_ALT_FLIP_COUNTERPROOF`；通过宽松映射（中文/代码/战法主干 + 常见反证转折词）并在报错 `fix_hint` 中明确给出需补点名的候选名称缓解。
- **字节预算压力：** 若某场同时挂 2 个 `alt_flip_qualified` 且 `col6_decode` 偏长，需确认 `receipt` 仍严格小于 `3072 B`。
- **模型行为不可由单测单独证明：** 文档去防御话术是否真能降低静默退回最低赔，须通过 U4 的独立零作弊盲测验证。

### Considered and Not Built

- **二次语义仲裁轮次（`needs_tiebreak`）：** 会增加每场 MCP 轮次与延迟，且不符合已确认的单次调用原则（若后续实盘仍频繁出现敷衍凑反证词再重新评估）。
- **代码自动按 `HEALTHY` 战法正 shift 强翻 `market_top1`：** 会重新引入硬规则死阈值，违背反死尺子原则与 `wiki-probabilistic-first-over-hardcoded-arbiter.md`。
- **在 `final_answer` 或 `worker_handoff` 中塞入 `alt_flip_qualified`：** 会挤压 `< 2048 B` 跨会话回执预算并牵动下游契约；当前放在 `comprehensive_assessment` 与外层 `receipt` 已满足可见性要求。
- **新增「`AH 升档 + <=1/7 低水` 强翻客胜」规则：** 已被 `data/residual_features.jsonl`（`n=260`）实证证伪（同类 `n=38` 热门实出 `71.1%`），不做。

### Deferred to Follow-Up Work

- 当 `v3` 纯样本外闭环样本达到 `20 / 30` 场、Venn-Abers 与 MLP 残差智能感知层通电后，基于真实样本外数据评估 `1X2` 与 `[-1]` 让球打包概率的联合决策接口重构。

---

## Implementation Units

### U1. Rewrite cold-start competition guidance in `03-裁决与交接.md`

- **Goal:** 消除冷启动期把 `market_top1` 当作默认舒适区的防御性表述，确立「统计层弃权 ≠ 大脑放弃判断、共形/贝叶斯/TS/Wiki/XGBoost/MLP 协同破死尺子」的平权竞选契约。
- **Requirements:** R1, R2, R3, R4, R5, R6.
- **Dependencies:** None.
- **Files:**
  - `skills/deep-analysis/references/03-裁决与交接.md`
- **Approach:**
  1. 在 `§3.2.1` 第 1 条「感知前置、冷启动退化与大模型自主定序」中明确写入：感知层冷启动仅代表统计层弃权，绝不代表退回最低欧赔；存在 `HEALTHY` 战法、物理线索或 `alt_flip_qualified` 时须先完成三端对称平权对质再冻结 `order`。
  2. 改写 `§3.2.1` 第 3 条中易引发静默退缩的表述（如「证据不足即停，不跟最低赔也不机械反买」旁明确区分「缺物理证据停线」与「有合格候选却躲回最低赔」），说明 `alt_flip_qualified` 为平权竞选候选而非被动脚注，并注明六大技术层（共形预测、贝叶斯更新、汤普森采样、Skill/OKF Wiki、XGBoost 多树、MLP 残差感知）共同用于避免死尺子与最低赔惯性。
  3. 在 `§3.2` Schema 注释与 `§3.2.1` 第 4 条 Gate 6b 登记 `alt_flip_qualified` 顶部常驻透出与新增 `检查 ⑤`（显式反证门 `MISSING_ALT_FLIP_COUNTERPROOF`）。
- **Patterns to follow:** 沿用同文件 `检查 ④`（`PRIMARY_VS_AH_MUTEX`）的简洁表述与单源归属风格，不重复堆砌 `arbiter.py` 源码细节。
- **Test scenarios:**
  - 本文档改动属提示词/指引契约，静态存在性检查仅证明文案落地；真实行为变化在 U4 中由独立零作弊盲测验证。
- **Verification:** `03-裁决与交接.md` 不再把 `market_top1` 描述为冷启动默认首选，且与 `R1–R6` 及 `CONCEPTS.md` 术语（`冻结排序`、`三端对质`、`仲裁回执`、`显式反证门`）完全一致。

### U2. Add explicit counterproof gate and top-card `alt_flip_qualified` visibility in `pack_card.py`

- **Goal:** 在 `pack_card.py` 落地 `MISSING_ALT_FLIP_COUNTERPROOF` 硬门，并将 `alt_flip_qualified` 常驻透出到 `announce.comprehensive_assessment` 与外层 `receipt`。
- **Requirements:** R3, R4, R5, R6.
- **Dependencies:** U1.
- **Files:**
  - `skills/deep-analysis/scripts/pack_card.py`
- **Approach:**
  1. 从已验签的 `verified_arbiter` 安全提取 `alt_flip_qualified`（缺省或非列表时归一为 `[]`，仅保留 `{side, reason}` 紧凑字段），确保 legacy v1 无该键时不报错。
  2. 在 `enforce_playbook_preconditions` 内新增轻量校验辅助函数（覆盖 `pack_payload` 与 `verify_handoff` 两条路径）：仅当 `phase == "prematch"`、`verified_arbiter` 有效、`alt_flip_qualified` 非空且 `recommended_primary == market_top1` 时，校验 `mechanism.contract_card.key_decision` 对每条候选均满足「点名候选 + 含反证转折词 + 实质长度」（KTD2）；任一候选未满足即追加硬错误 `MISSING_ALT_FLIP_COUNTERPROOF`，`fix_hint` 列出缺反证的候选名称与原因。
  3. 将规范化后的 `alt_flip_qualified` 写入 `announce.comprehensive_assessment` 与外层 `receipt`（紧邻 `primary_vs_ah_aligned`），保持 `final_answer` 与 `worker_handoff` 4 键结构不变（KTD3）。
  4. 不改动 `MCP/supodds-mcp/engines/arbiter.py`（KTD4）。
- **Execution note:** Implement the new gate test-first against the scenarios in U3.
- **Patterns to follow:** 沿用同文件 `primary_vs_ah_aligned` 与 `enforce_playbook_preconditions` 的报错结构（`_err(field, code, message, fix_hint)`）及零 `.db` 读取 AST 不变量。
- **Test scenarios:**
  - 见 U3 中 `Covers AE1`、`Covers AE2`、`Covers AE3`、`Covers AE4` 及预算/边界用例。
- **Verification:** `pack_card.py` 零 `.db` 读取 AST 校验继续通过，字节预算不超 `2048 B / 3072 B`，且不改动 `arbiter.py`。

### U3. Add unit and handoff regression coverage in `tests/test_pack_card.py`

- **Goal:** 在现有 `tests/test_pack_card.py` 中完整锁定显式反证门、顶部常驻字段与历史兼容契约。
- **Requirements:** R3, R4, R5, R6 (Covers AE1, AE2, AE3, AE4).
- **Dependencies:** U2.
- **Files:**
  - `tests/test_pack_card.py`
  - `tests/test_arbiter_handoff.py` (仅按需同步既有非翻盘测试夹具，避免隐式 `PHYSICAL_ABANDONMENT` 触发新门禁)
- **Approach:**
  1. 在 `TestGate6bPlaybookPreconditionsAndU8Contract` 下新增隔离单测方法，复用 `_make_valid_payload()`，并通过真实的 `arbiter.decide(args, candidates, {'weights': {}, 'reason': 'NO_PUBLICATION'}, purpose='production')` 自然生成 `alt_flip_qualified`（**严禁**手改 `primary_arbiter` 副本并重算 `result_sha256`，否则必被 `arbiter.verify_receipt` 重跑 `_decide(...)` 拦截报 `ARBITER_RESULT_MISMATCH`）。
  2. 同步排查并适配 3 处既有非翻盘测试夹具（`tests/test_pack_card.py` 中 `test_precondition_...` 与 `test_primary_vs_ah_mutex_...`、`tests/test_arbiter_handoff.py` 中 `test_unrounded_prior_and_two_picks_survive_pack`）：因它们继承 `arbiter_samples.py` 默认 `abandonment_refs=['ah','euro']` 与 `ah_fav_low_water_count=0`，`arbiter.decide` 在 `order[0]==market_top1` 时会隐式产出 `PHYSICAL_ABANDONMENT` 候选；按真实语义清理夹具或补齐显式反证 `key_decision`。
  3. 额外校验 `verify_handoff` 同样拦截 `MISSING_ALT_FLIP_COUNTERPROOF`（确保双入口单源一致），并测双候选叠加 `advisory_warnings` 时的 `RECEIPT_MAX_BYTES`（`3072 B`）余量。
  4. 该 seam 捕获打包校验、交接验签、错误码、`comprehensive_assessment` / `receipt` 字段透出与字节预算；它不捕获大模型是否真正改变推演倾向（交由 U4）。
- **Test scenarios:**
  - Covers AE1: 当 `alt_flip_qualified=[{"side":"D","reason":"playbooks/draw-compression-lock.md"}]`、首选仍为 `market_top1`（`胜`）且 `key_decision` 未点名 `平`/`D`/`draw-compression-lock` 或无反证词时，`pack_payload` 返回 `MISSING_ALT_FLIP_COUNTERPROOF` 且 `receipt` 为 `None`。
  - Covers AE2: 条件同上，但 `key_decision` 写明「平（draw-compression-lock）虽有正信号，但受让端与末段欧指反证不支持，故仍守主胜」时，`pack_payload` 返回 `errs == []`，`comprehensive_assessment["alt_flip_qualified"]` 与 `receipt["alt_flip_qualified"]` 均常驻透出且无额外仲裁调用。
  - Covers AE3: 当 Worker 经平权对质将 `order[0]` 设为 `D` 且 `recommended_primary == "D"`（`flipped_from_market=True`）时，即使 `key_decision` 简洁也不触发 `MISSING_ALT_FLIP_COUNTERPROOF`，打包正常通过并透出 `alt_flip_qualified`。
  - Covers AE4: 当 `alt_flip_qualified=[]` 或回执缺失 `alt_flip_qualified` 键（legacy v1 形态）时，不触发反证门，且 `receipt["alt_flip_qualified"]` 安全回退为 `[]`。
  - 边界用例：当 `alt_flip_qualified` 含 2 个非热门候选（`D` 与 `A`）但 `key_decision` 仅点名反证了 `D` 未提及 `A` 时，仍拦截 `MISSING_ALT_FLIP_COUNTERPROOF` 并在 `fix_hint` 点名缺失的 `A`。
  - 边界用例：点名了 `平` 但 `key_decision` 极短无实质反证词（如仅写 `选胜不选平`）时，仍拦截 `MISSING_ALT_FLIP_COUNTERPROOF`。
  - 集成用例：验证 `worker_handoff(receipt)` 仍严格保持 4 键不变且 `RECEIPT_MAX_BYTES` 与 `FINAL_ANSWER_MAX_BYTES` 均未溢出。
- **Verification:** `tests/test_pack_card.py`、`tests/test_arbiter_handoff.py` 以及 `MCP/supodds-mcp/tests/test_arbiter.py` 全量通过。

### U4. Run behavioral blind-test verification and anti-regression checks

- **Goal:** 验证文档去防御话术与显式反证门在真实冷启动盲测中不引发退化，且不再出现静默退缩到最低欧赔。
- **Requirements:** R1, R2, R3, R4, R5, R6 (Success Criteria).
- **Dependencies:** U1, U2, U3.
- **Files:**
  - 不修改仓库生产文件；盲测临时产物仅落盘于会话 artifact 目录。
- **Approach:**
  1. 在严格防作弊（`STRICT_FORBIDDEN=0`、串行绑定单一 `.db`、不泄露赛果与旧卡）前提下，用全新独立 Worker 盲测 `2993908`（`周日003`，截至 `2026-12-20 19:29`），检查卡片顶部是否常驻透出 `alt_flip_qualified` 与 `primary_vs_ah_aligned`，以及若仍选 `胜` 是否已写出显式反证（不再静默锚定最低赔）。
  2. 必要时对 `3018894`、`3003992`、`3023549` 任一或全部执行防退化盲测复核，确认 `胜/平/负` 首选无退化。
  3. 盲测任务均以 `status="failed"` 收口以免污染完成态轨迹池。
- **Test scenarios:**
  - 零作弊审计：核查 `transcript.jsonl` 的 `tool_calls` 不含任何历史赛果、旧卡、案例库或网页搜索。
  - 行为核查：若 `2993908` 产生 `alt_flip_qualified` 非空且仍选 `H`，核实打包端确实强制要求并展示了点名反证；若 `alt_flip_qualified` 为空，诚实记录并核查 `primary_vs_ah_aligned` 与平权对质过程。
- **Verification:** 如实记录盲测输出与 `STRICT_FORBIDDEN=0` 审计结果，不因预期偏好夸大或篡改结论。

---

## Verification Contract

| Check | Repo Command / Method | Pass Signal | Units Covered |
| --- | --- | --- | --- |
| 打包契约与新反证门单测 | `py -3.13 -m unittest tests/test_pack_card.py -v` | exit `0`，全部用例通过（含 AE1–AE4 与边界用例） | U2, U3 |
| 仲裁交接与 legacy v1 兼容回归 | `py -3.13 -m pytest tests/test_arbiter_handoff.py -v` | exit `0`，全部用例通过 | U2, U3 |
| 仲裁器基线无变动回归 | `py -3.13 -m pytest MCP/supodds-mcp/tests/test_arbiter.py -v` | exit `0`，确认 `arbiter.py` 未被误动且行为一致 | U2, U3 |
| 零临时脚本与干净 Diff 核查 | `git status --short` + 人工核对目标 3 文件 diff | 仅改动 U1–U3 所列文件，未混入 `.evoontology` 运行态或 `arbiter.py` | U1, U2, U3 |
| 真实冷启动盲测行为核验 | 独立零作弊 Worker 串行跑 `2993908`（及必要防退化对照） | `STRICT_FORBIDDEN=0`；顶部字段常驻透出；无静默退缩 | U4 |

---

## Definition of Done

- `U1`、`U2`、`U3` 全部完成，且 Verification Contract 前四项全绿。
- `U4` 完成零作弊盲测与 `STRICT_FORBIDDEN=0` 审计，且盲测 Evo 任务以 `status="failed"` 清理完毕不污染轨迹池。
- `MCP/supodds-mcp/engines/arbiter.py` 未发生任何改动，legacy v1 回执哈希兼容保持通过。
- 变更 diff 中不残留调试代码、废弃分支、临时脚本或无关清理改动。
- 未经用户明确指令「提交git」，不执行 Git 提交、建分支或推送。
