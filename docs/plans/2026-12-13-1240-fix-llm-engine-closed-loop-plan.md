---
title: "大模型推理与三引擎多树感知真闭环修复 - Plan"
type: fix
date: 2026-12-13
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# 大模型推理与三引擎多树感知真闭环修复 - Plan

**推理归大模型，感知归引擎，仲裁守底线——拆掉“先蒙眼定序、后看引擎”的时序倒挂与边界条款反杀健康树的漏洞，补齐冷启动退化与物理防误杀挡板，让 XGBoost 多树、共形 VA 与贝叶斯真正参与大模型首选推理。**

---

## Goal Capsule

- **目标**　在坚持「胜平负推理权完全归大模型、绝不用死代码替大模型强行覆写」的前提下，修复“共形 VA + 贝叶斯多树健康度”沦为事后摆设的结构断层，让大模型带着全量物理盘口与三引擎感知情报自主落槌首选，同时严防平赔真空、开放大球与浅盘强护热门被误翻。
- **手段**　修订三处核心规约（`SKILL.md`、`03-裁决与交接.md`、`draw-compression-lock.md`）并在 `arbiter.py` 的 `_calibrated_draw_consensus` 补齐三道物理防误杀挡板（不改大模型推理权、不改 `pack_card.py`），完成「感知前置 → 护栏咬合 → 物理守底 → 仲裁放行」闭环（KTD1–KTD3），零新增脚本、零新增串行轮次。
- **权限**　规划态定稿即交权。主人批准后，由主会话按[总控规则](../../AGENTS.md)和[贡献规范](../../.github/CONTRIBUTING.md)实施并运行全量回归与真实仓库 OKF 验收；Git 提交与 Graphify 同步另行按指示执行。
- **停线**　若 `SKILL.md` 超 120 行红线、或平赔真空/开放大球/浅盘强护热门任一负例被误放行、或真实仓库 `okf_lifecycle.py --validate/--audit-leaks` 任一失败，立即停线修正。

---

## Product Contract

### Summary

在 [首选落平与护饵修复方案](2026-12-13-1100-fix-draw-primary-doctrine-plan.md) 与历史账本复活（123 条共形 + 471 条贝叶斯）的基础上，打通最后 1 毫米：把共形预测（VA 校准 + Mondrian 预警）与贝叶斯多树健康度（`HEALTHY / DRIFT_WATCH / DRIFT_ALERT`）从“冻结首选后的事后装饰”前移为“大模型推理首选前的完整感知输入”，同时堵住用边界条款 `not:#5` 一票踢掉唯一 `HEALTHY` 主树、反让负超额 `DRIFT_WATCH` 树篡位主树的漏洞，并在仲裁器补齐物理防误杀挡板。

### Problem Frame

2026-12-13 针对 006 莱万特 vs 阿拉维斯（`3013797`，实果 3:3）的零作弊沙箱复测与方案审阅，暴露出三个叠加断层：

| 断层 | 现行规约/代码铁证 | 直接后果 |
|---|---|---|
| **1. 时序倒挂（先交卷，后体检）** | [SKILL.md#L81](../../skills/deep-analysis/SKILL.md#L81)、[#L90](../../skills/deep-analysis/SKILL.md#L90) 与 [03-裁决与交接.md#L155-L158](../../skills/deep-analysis/references/03-裁决与交接.md#L155-L158) 强制大模型**先冻结 `evidence.order[0]`，再调 `conformal_predict_1x2` 与 `bayesian_select_playbooks`** | 大模型蒙眼定完首选 `H` 才看到「VA 平局 `39.2%` 全场第一 + Mondrian 预警 + 贝叶斯将锁平树评为唯一 `HEALTHY (+0.23)`、将主胜树亮红黄牌」，首选已锁死，三引擎沦为摆设 |
| **2. 边界条款反杀健康树，弱势黄牌树篡位** | [draw-compression-lock.md#L67-L69](../../skills/deep-analysis/wiki/playbooks/draw-compression-lock.md#L67-L69) `not:#5` 划定平赔 `3.35–3.50` 边界；`not:#1` 与 `03#L11 W3` 未对齐 `CALIBRATED_DRAW_CONSENSUS` | 大模型拿 `not:#5` 将唯一 `HEALTHY` 树标为 `applicable: false` 踢出冲突，同桶 20 中 6（`-0.1869`）的 `DRIFT_WATCH` 黄牌树不战而胜篡位主树 |
| **3. 仲裁器联席通道缺物理防误杀挡板** | [arbiter.py#L156-L170](../../MCP/supodds-mcp/engines/arbiter.py#L156-L170) `_calibrated_draw_consensus` 仅查浅盘未升档，未复核平赔真空、开放大球与浅盘强护热门，且未在规约写明冷启动退化契约 | 感知前置后若遇平赔 `3.60` 真空、大球 `3.0` 低水或浅盘强低水护主，易被 VA 欠覆盖诱导误翻为平局；冷桶半就绪态易撞墙 `MISSING_PHYSICAL_FLIP_PROOF` |

### Requirements

- R1. **推理权归大模型，不写死代码覆写**：绝不在 `arbiter.py` 中用硬编码替大模型强行篡改 `evidence.order[0]`；所有胜平负最终推理与排序仍由大模型自主完成。
- R2. **感知前置、零增轮次与冷启动退化**：将 `conformal_predict_1x2` 与 `bayesian_select_playbooks` 前移至“完成 1–8 步物理看数与战法初筛之后、冻结最终 `evidence.order` 之前”同轮并发，写明 `confidence` 前移入参契约及 `cold_bucket / insufficient_calibration` 显式退化表。
- R3. **规约与仲裁器门槛 1:1 对齐、堵住 `not:#5` 反杀**：在规约中显式对齐 `arbiter.py` 机器门槛（`cold_bucket==false`、`single_1x2_posterior.advisory_status=="HEALTHY"`、`beats_market_favorite==true`、`n_cal>=50`、`direction=="D"`）；同步对齐 `not:#1`、`not:#5` 与 `03#L11 W3`；强化 Bandit Teeth，严禁负超额 `DRIFT_WATCH` 树在存在唯一 `HEALTHY` 树且 `VA` 反超时篡位主树。
- R4. **物理防误杀三道挡板**：仅限浅盘（`|h| <= 0.25`）未向热门升档格局激活 `CALIBRATED_DRAW_CONSENSUS`，并在 `arbiter.py` 与规约中统一拦截：① **平赔真空**（`draw_odds_top5 >= 3.45` 且无平局去水上升）；② **开放大球**（`ou_line >= 3.0` 且非小球护持）；③ **浅盘强护热门**（主流亚盘热门低水占绝对多数 `>= 5/7` 且 `ah_fair_water_gap < 0` 且热门去水正向走强、同时无平赔压缩且无平局去水上升）；中深盘（`|h| >= 0.5`）照旧隔离。
- R5. **合规与真实仓库验收**：`SKILL.md` 严守 `<= 120` 行上限与既有关键词约束；修订 `draw-compression-lock.md` 须按 OKF v0.3 §5.3 更新 `generated.at` 并通过真实仓库 `okf_lifecycle.py --validate` 与 `--audit-leaks`；`CALIBRATED_DRAW_CONSENSUS` 首选落平赛后独立双口径记账。

### Scope Boundaries

修改三处规约/战法（`SKILL.md`、`03-裁决与交接.md`、`draw-compression-lock.md`）、`arbiter.py` 的 `_calibrated_draw_consensus` 物理挡板，以及对应测试文件。**不修改 `pack_card.py`**（现网第 577 行已原生放行 `CALIBRATED_DRAW_CONSENSUS`，第 644–683 行已实现 `DRIFT_ALERT` 禁覆盖）、不改 SQL、不新增 MCP 工具、不改历史业务卡、不写队名或场次特例。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **两段式感知-推理闭环 + 前移入参及冷启动退化契约**（R1、R2）。
  - **新链路（零增轮次）**：第 1–8 步物理三盘初审 + 扫 `wiki/index.md` 确定候选战法与 `context_bucket` → **同轮并发调用 `conformal_predict_1x2` + `bayesian_select_playbooks`** → **大模型综合「物理护/饵 + 多树健康度 + VA/Mondrian」自主完成第 9 步三端对质并冻结最终 `evidence.order`** → 调用 `arbitrate_primary_1x2` 签发正式凭证。
  - **前移入参契约（解决 `SKILL.md#L43` 时序依赖）**：`candidate_ids`、`candidate_directions`、`market_probs`、`context_bucket` 均由第 1–8 步纯客观产出；`confidence` 与 `high_conviction_eligible` 仅在 1–8 步物理封顶已确属 `LOW` 且非高确信时填 `"LOW"/false`，否则传 `null`（诚实声明此时 `contextual_ts` 退化为确定性 UCB 排序，不影响多树健康度、`drift_alert_ids` 与 `primary_feedback`）。
  - **冷启动显式退化表**：
    1. `conformal` 返回 `insufficient_calibration` 或 `venn_abers.status != "ok"`（`n_cal < 50`）→ `CALIBRATED_DRAW_CONSENSUS` 失活且不作平局正反证，退回物理三盘与 `DRAW_PROTECTION_RESONANCE` / `PHYSICAL_ABANDONMENT`；
    2. `bayesian` 返回 `cold_bucket == true` 或 `causal_rows == 0` → Bandit Teeth 与 `CALIBRATED_DRAW_CONSENSUS` 同步失活（严禁仅凭 VA 单引擎翻平），退回物理盘口与 OKF v0.3 优先级；
    3. 缺 `pinnacle_177` → 不激活联席共识。
- KTD2. **Bandit Teeth 咬合 + 规约/代码 1:1 机器门槛 + 物理三道防误杀挡板**（R3、R4）。
  - **1:1 机器门槛对齐**：规约与 `arbiter.py` 统一口径，`CALIBRATED_DRAW_CONSENSUS` 须同时满足：`cold_bucket == false`、`single_1x2_posterior.advisory_status == "HEALTHY"`、`beats_market_favorite == true`、`n_cal >= 50`、`va_top1_class == "D"`、`mondrian_draw_alert == true`、`fav_healthy_count == 0`，且 `playbooks[]` 传规范 `entity_id`、`context_bucket`、`direction: "D"`、`falsified: false`。
  - **三道物理防误杀挡板（落地于 `arbiter.py` `_calibrated_draw_consensus` 并同步写进规约）**：
    1. **平赔真空挡板**：`draw_odds_top5 >= 3.45` 且无平局去水正向抬升（`delta_p_draw_full <= 0` 且 `delta_p_draw_3h <= 0`）→ 拒绝；
    2. **开放大球挡板**：`ou_line >= 3.0` 且非小球护持（`ou_under_water > 0.88` 且 `ou_water_cooling <= 0`）→ 拒绝；
    3. **浅盘强护热门挡板**：主流亚盘热门低水占比 `>= 5/7`（`ah_fav_low_water_count >= 5`）且 `ah_fair_water_gap < 0` 且热门去水正向走强（`delta_p_fav_full > 0` 且 `delta_p_fav_3h > 0`），同时无平赔压缩（`draw_odds_top5 > 3.30`）且无平局去水上升（`delta_p_draw_full <= 0` 且 `delta_p_draw_3h <= 0`）→ 拒绝（注：若平局近段正向上升承接弃筹且平赔 `< 3.45`，仍允许大模型结合三引擎自主裁决）。
  - **跨文件统一**：`draw-compression-lock.md` 的 `not:#1` 与 `not:#5`（豁免上限统一收口至 `< 3.45` 或平局去水上升）以及 `03-裁决与交接.md#L11`（W3）同步并列豁免 `CALIBRATED_DRAW_CONSENSUS`，彻底消除跨文件打架；存在唯一 `HEALTHY` 正超额主树且 `VA` 反超时，严禁以 `not:#5` 一票踢掉健康树或由负超额 `DRIFT_WATCH` 树篡位 `primary`。
- KTD3. **复用现有 Gate 6b，不改 `pack_card.py`，补足正负向端到端回归**（R4、R5）。`pack_card.py` 第 577 行已原生放行 `CALIBRATED_DRAW_CONSENSUS`、第 644–683 行已强制拦截 `DRIFT_ALERT` 任主树，无需改源码；在测试中补齐正例打包验签及三道挡板负例拦截测试。

### High-Level Technical Design

```mermaid
flowchart LR
    A["Evo 七表赛前数据 + devig"] --> B["第 1-8 步物理三盘初审 + 扫 wiki/index.md"]
    B --> C["同轮并发感知: conformal(VA/Mondrian) + bayesian(多树健康度)"]
    C --> D{"两引擎均就绪?"}
    D -- 否 --> E["显式退化: 纯物理三盘与既有通道"]
    D -- 是 --> F["大模型综合推理: 物理护/饵 + Bandit Teeth + VA 校准"]
    E --> G["大模型自主冻结 evidence.order"]
    F --> G
    G --> H["arbitrate_primary_1x2 (v3 核验 + 三道物理挡板)"]
    H --> I["现有 pack_card Gate 6b 验签封卡"]
```

---

## Implementation Units

### U1. Reorder perception, align W3/03#L157 & add cold-start fallback (`SKILL.md` & `03-裁决与交接.md`)

- **目标与归属**　R1、R2、R3、R5，KTD1、KTD2。
- **文件**　`skills/deep-analysis/SKILL.md`（**严格原地等行替换，保持 `<= 119` 行**，保留 `>= 2` 处 `contextual_ts` 与 `03` 锚点，零 7 位数字）、`skills/deep-analysis/references/03-裁决与交接.md`。
- **做法**
  1. 修改 `SKILL.md` 第 43、81、90、107 行：前移 `conformal_predict_1x2` 与 `bayesian_select_playbooks` 至冻结 `evidence.order` 之前同轮并发；明确前移时 `confidence` 入参契约与冷启动退化；强化 Bandit Teeth 禁止负超额 `DRIFT_WATCH` 树在有 `HEALTHY` 树与 `VA` 反超时篡位主树。
  2. 修改 `03-裁决与交接.md` 第 11 行（W3 对齐 `CALIBRATED_DRAW_CONSENSUS`）、第 155–160 行（去除第 157 行“在冻结后检查通道 0”、同步感知前置与冷启动退化表）及第 166 行（补齐 1:1 机器门槛与三道物理防误杀挡板口径）。

### U2. Align `not:#1` / `not:#5` & OKF metadata (`draw-compression-lock.md`)

- **目标与归属**　依赖 U1。R3、R4、R5，KTD2。
- **文件**　`skills/deep-analysis/wiki/playbooks/draw-compression-lock.md`。
- **做法**
  1. 在 `not:#1`（第 55–57 行）并列豁免 `CALIBRATED_DRAW_CONSENSUS`（满足 1:1 机器门槛且未触三道物理挡板）。
  2. 修订 `not:#5`（第 67–69 行）与正文 §三：豁免上限统一对齐 `< 3.45`（或存在平局去水上升），明确浅盘未升档且满足三引擎联席共识时不得借 `not:#5` 一票踢掉本卡。
  3. 按 OKF v0.3 §5.3 同步更新 `generated.at`（诚实回落 `unverified` 或待主人签署），正文严禁出现 7 位数字、队名或比分。

### U3. Add physical guards in `arbiter.py` & end-to-end positive/negative tests

- **目标与归属**　依赖 U1、U2。R3、R4、R5，KTD2、KTD3。
- **文件**　`MCP/supodds-mcp/engines/arbiter.py`、`MCP/supodds-mcp/tests/test_arbiter.py`、`tests/test_arbiter_handoff.py`。
- **做法**
  1. 在 `arbiter.py` 的 `_calibrated_draw_consensus` 补齐 KTD2 三道物理防误杀挡板（平赔真空、开放大球、浅盘强护热门）。
  2. 在 `test_arbiter.py` 补 3 组负例拦截单测（`draw_odds_top5=3.60` 真空、`ou_line=3.0` 开放大球、浅盘 `6/7` 低水且主胜双涨无压平强护热门）并确认原有正例通过。
  3. 在 `tests/test_arbiter_handoff.py` 补 1 条 `CALIBRATED_DRAW_CONSENSUS` 打包与 `--verify-handoff` 端到端回归（复用现有 `pack_card.py`）。

---

## Verification Contract

| 验收项 | 命令与检查范围 | 通过条件 |
|---|---|---|
| V1 规约与真实仓库 OKF 验收 | `py -3.13 -m pytest -q tests/test_pack_card.py tests/test_okf_lifecycle.py` + `py -3.13 skills/post-review/scripts/okf_lifecycle.py --validate` + `py -3.13 skills/post-review/scripts/okf_lifecycle.py --audit-leaks` | `SKILL.md <= 120` 行及关键词硬检全过；真实仓库 `wiki/` 通过 OKF v0.3 校验与零泄漏审计 |
| V2 仲裁正负例与交接回归 | `py -3.13 -m pytest -q MCP/supodds-mcp/tests/test_arbiter.py tests/test_arbiter_handoff.py` | 三道物理防误杀负例 100% 拦截；`CALIBRATED_DRAW_CONSENSUS` 正例打包与 `--verify-handoff` 100% 通过；`v1/v2` 旧卡兼容零回归 |
| V3 零作弊行为实测（正负双测） | 实施并重载 `supodds-mcp` 后，用隔离零作弊子代理实测（优先今天 `15:00` 后未开赛场次，至少含 1 场浅盘强护热门对照；核查 `transcript.jsonl` 与 `FORBIDDEN=0`） | `arbitrate_primary_1x2` 入参 `evidence.cases`/`playbooks` 与第 9 步真实消费同场 `conformal`/`bayesian` 信号；有唯一 `HEALTHY` 树时 `DRIFT_WATCH` 负超额树不再篡位 `primary`；浅盘强护热门不被误翻 |

---

## Definition of Done

- U1–U3 全部落地，V1–V2 自动化测试与真实仓库 OKF CLI 校验 100% 通过，**无 `arbiter.py` 硬编码覆写大模型决策、未修改 `pack_card.py`**。
- `SKILL.md` 保持 `<= 119` 行，`draw-compression-lock.md` 合规更新 `generated.at`，无生产数据或历史卡改动，无未授权 Git 提交。
- V3 实测确认三引擎感知前置闭环与浅盘强护防误杀双双生效，并将「三引擎联席首选落平」纳入后续实盘独立双口径追踪。
