---
title: "首选落平与庄家护饵裁决微调 - Plan"
type: fix
date: 2026-12-13
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# 首选落平与庄家护饵裁决微调 - Plan

**拆掉锁死首选落平的四道硬门，让系统按“护侧 vs 饵侧”双向盘口证据落槌，并严防平赔真空与去泡沫误翻。**

---

## Goal Capsule

- **目标**　在零权冷启动与常规赛前推演下，只要盘口呈现庄家护平双向指纹（含高水拒护型与平手死卡不升盘型），仲裁器与打包门禁均能放行首选落平；同时拦截平赔真空弃平局与去泡沫止步热门局。
- **手段**　在 `arbiter.py` 新增 `DRAW_PROTECTION_RESONANCE` 双向护平放行通道（升级 `primary-1x2-v3`，向下兼容 `v1/v2` 旧卡验签），同步解绑 `pack_card.py` Gate 6b、`03-裁决与交接.md` 与 `draw-compression-lock.md` 的五项全满死锁。
- **权限**　规划态定稿即交权。主人批准后，由主会话按[总控规则](../../AGENTS.md)和[贡献规范](../../.github/CONTRIBUTING.md)实施、运行全量回归测试并增量同步 Graphify；Git 提交另行授权。
- **停线**　若既有 `v1/v2` 旧卡历史验签出现破坏、或 `SKILL.md` 超 120 行红线、或负例（平赔真空/去泡沫止步）被误放行，立即停线修正。

---

## Product Contract

### Summary

承接[精准抓平心法](../supodds-精准抓平心法.md)与[首选落槌心法](../supodds-首选落槌心法-与庄共舞.md)，将「首选 = 读完庄家盘口语言后的护侧真实仓位」落实到确定性仲裁器、打包门禁与推演规约中；去水 `argmax` 退回证据之一，不再被冷启动五项硬共振死锁。

### Problem Frame

[三盘联动方案](2026-12-13-0027-fix-三盘联动与历史校准恢复-plan.md)对齐了三盘特征口径与三端比较理由，但“平该出现在首选时仍未出现”，根因是现行代码与规约存在四道结构性死锁：

| 死锁层 | 现行实现（源码/规约） | 心法反例与后果 |
|---|---|---|
| 1. 仲裁器漏掉“死卡平手不升盘” | [arbiter.py](../../MCP/supodds-mcp/engines/arbiter.py#L119-L129) 零权时仅认 `ah_fav_low_water_count == 0` 或 `ah_fair_water_gap >= 0.06` | 平手盘客低水 `7/7` 却死卡 `0.0` 拒升客让 + 平赔压缩 + 小球低水（心法卡利亚里形态），因低水计数非 0 被 `MISSING_PHYSICAL_FLIP_PROOF` 枪毙 |
| 2. 仲裁器只查饵侧、不查护平侧 | `_physical_flip` 未读取 `draw_odds_top5`、`delta_p_draw_*`、`ou_line`/`ou_under_water`、`ah_unchanged` | 缺少“饵侧 + 护平侧”双向共振通道，只能走单边弃守 |
| 3. 五项硬共振成纯锚挡箭牌 | [draw-compression-lock.md](../../skills/deep-analysis/wiki/playbooks/draw-compression-lock.md#L152-L165) 与 [pack_card.py](../../skills/deep-analysis/scripts/pack_card.py#L602-L613) 强卡五项全满（含 `mondrian/VA`） | 校准样本不足时 `mondrian/VA` 不就绪，五项全满 = 物理零触发，退回最低倍率 |
| 4. 两份心法未接入推演链路 | 两文档仅存于 `docs/`，未在 [03-裁决与交接.md](../../skills/deep-analysis/references/03-裁决与交接.md#L155-L170) 建立护/饵判定与弃守开关口径 | Worker 仍按旧规约把平局藏进次选层 |

### Requirements

- R1. **双向护平物理放行**：在量化零权或未授权时，只要盘口满足「饵侧成立（高水拒护/崩退 或 浅盘死卡不升盘）+ 护平侧共振（平赔压缩/小球护持/平局缓冲）+ 非平赔真空 + 非去泡沫止步」，仲裁器须允许 `order[0] = "D"` 成为合法首选，并返回显式原因码。
- R2. **负例硬拦截**：平赔高挂真空（庄家弃平）与退档止步中深盘且多家低水护持（去泡沫 ≠ 弃守）均不得借护平通道翻离市场首选。
- R3. **解除冷启动死锁**：`mondrian_draw_alert` 与 `venn_abers` 在护平物理判定中为加分/诊断层，不再作为冷启动阻塞门槛；打包门禁 Gate 6b 与仲裁器口径统一，不二次误杀已验签的护平首选卡。
- R4. **规约接入护/饵框架**：在裁决规约与锁平战法中明确「护侧 / 饵侧」判定与「去泡沫 vs 弃守开关」，单向引用两份心法文档，且保持 [SKILL.md](../../skills/deep-analysis/SKILL.md) `<= 120` 行。
- R5. **向后兼容与双口径记账**：已封存的 `primary-1x2-v1` / `v2` 旧卡验签零破坏；赛后复盘区分「首选抓平」与「次选防平」独立统计，严禁为抓平而抓平。

### Scope Boundaries

只改仲裁放行逻辑、Gate 6b 对齐、裁决/锁平规约及对应单元测试。不新增外部抓数端点、不改 7 表 SQL、不新增 `market_features` 维度（复用现有 `tri_market_features` 已算字段）、不写队名或场次特例、不修改历史已封存业务卡。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **策略升版 `primary-1x2-v3` 保护旧卡验签**（R1、R5）。`arbiter.py` 中 `_verify_receipt` 会重跑 `_decide` 比对 `result_sha256`。将现行默认策略升为 `STRATEGY = 'primary-1x2-v3'`，保留 `LEGACY_STRATEGIES = {'primary-1x2-v1', 'primary-1x2-v2'}` 供历史卡按原规则复核；新卡走 `v3` 并享有护平双向通道。
- KTD2. **新增 `DRAW_PROTECTION_RESONANCE` 双向护平放行**（R1、R2）。在 `_physical_flip(x, side, candidates, strategy)` 中，当 `strategy == 'primary-1x2-v3'` 且 `side == 'D'` 时，在保留原 `PHYSICAL_ABANDONMENT`（高水拒护/弃守型）基础上，新增护平双向共振判定（全部字段直接复用现有 `market_features`，零新增特征）：
  1. **来源证据**：`evidence.sources` 中 `ah`、`euro`、`ou` 均须已实测（`missing=False`）并被 `cases['D']['refs']` 引用。
  2. **两道反例挡板（任一命中即拒）**：
     - **平赔真空挡板**：`draw_odds_top5 >= 3.45` 且无平局去水正向抬升（`delta_p_draw_full <= 0` 且 `delta_p_draw_3h <= 0`）→ 属庄家弃平，禁止走护平通道。
     - **去泡沫止步挡板**：`abs(ah_line_latest) >= 0.75` 且 `ah_fav_low_water_count >= 2` → 属中深盘止步护热门（去泡沫 ≠ 弃守），禁止走护平通道。
  3. **饵侧成立（满足其一）**：
     - 高水拒护/崩退：`no_defence`（`ah_fav_low_water_count == 0`）或 `easing`（热门去水净回吐 `< 0`）或 `ah_fair_water_gap > 0`；
     - 浅盘死卡不升盘：`abs(ah_line_latest) <= 0.25` 且盘口未向热门升档（`ah_unchanged is True` 或 `ah_line_shift <= 0`）。
  4. **护平侧成立（至少满足 2 项独立护平信号）**：
     - 平赔压缩：`draw_odds_top5 <= 3.30` 或平局去水实质抬升（`delta_p_draw_full >= 0.01` 或 `delta_p_draw_3h >= 0.005`）；
     - 小球护持：`ou_line <= 2.25` 或（`ou_line == 2.5` 且 `ou_under_water <= 0.88`）或 `ou_water_cooling > 0`；
     - 浅盘平局缓冲：`abs(ah_line_latest) <= 0.25` 且（`ah_unchanged is True` 或 `ah_line_shift <= 0`）；
     - 零售剪刀差辅助：`sporttery_scissors_gap` 指示外围压平/体彩追热（作为加分项，缺失不阻塞）。
- KTD3. **Gate 6b 信任仲裁器正式凭证，消除双重打架**（R3）。`pack_card.py` 的 Gate 6b Check 1 改为：若 `verified_arbiter` 已存在且 `flip_reason_codes` 含 `DRAW_PROTECTION_RESONANCE` 或 `PHYSICAL_ABANDONMENT`，直接放行不再用旧版“通道 0 必须 `ou_under_water <= 0.85` 且 `0/7` 低水”二次拦截；仅对无正式仲裁凭证的诊断卡保留原有特征完整性核对。
- KTD4. **拆掉五项全满锁死，接入护/饵与弃守开关口径**（R3、R4）。在 [03-裁决与交接.md](../../skills/deep-analysis/references/03-裁决与交接.md) §3.2.1 增加「护侧 / 饵侧判定」与「去泡沫 vs 弃守开关」要求并单向指针引向两份心法文档；同步修订 [draw-compression-lock.md](../../skills/deep-analysis/wiki/playbooks/draw-compression-lock.md) 的 `not:#1` 与 §三通道描述，解除 `mondrian/VA` 冷启动硬锁。[SKILL.md](../../skills/deep-analysis/SKILL.md) 仅做等行精简替换（保持 `<= 119` 行）。

### High-Level Technical Design

```mermaid
flowchart TD
    A["tri_market_features + 三端 sources"] --> B{"side == D 且翻离市场?"}
    B -- 否 --> C["原 PHYSICAL_ABANDONMENT / BMA 通道"]
    B -- 是 --> D{"平赔真空 或 去泡沫止步?"}
    D -- 是 --> E["拦截: 禁走护平通道"]
    D -- 否 --> F{"饵侧成立 + 护平侧 >= 2 项?"}
    F -- 是 --> G["放行: DRAW_PROTECTION_RESONANCE"]
    F -- 否 --> C
    G --> H["pack_card Gate 6b 信任正式凭证放行"]
```

---

## Implementation Units

### U1. Arbiter draw-protection channel (`primary-1x2-v3`)

- **目标与归属**　R1、R2、R5，KTD1、KTD2。
- **文件**　`MCP/supodds-mcp/engines/arbiter.py`、`MCP/supodds-mcp/tests/test_arbiter.py`。
- **做法**
  1. 将 `STRATEGY` 升级为 `'primary-1x2-v3'`，保留 `LEGACY_STRATEGIES = {'primary-1x2-v1', 'primary-1x2-v2'}`；`_verify_receipt(..., historical=True)` 按记录自身 `strategy_version` 路由对应 `_physical_flip` 语义，确保旧卡回放验签 100% 兼容。
  2. 在 `_physical_flip` 为 `v3` 新增 `_draw_protection_resonance(x, strategy)`，实现 KTD2 的两道反例挡板（平赔真空、去泡沫止步）+ 双向护平共振，命中返回 `'DRAW_PROTECTION_RESONANCE'`。
  3. 在 `test_arbiter.py` 新增 5 组合成单测（不含队名/场号）：① 高水拒护+压平放行；② 平手 7/7 低水死卡不升+压平+小球低水放行；③ 平赔 3.50 真空拦截；④ 中深盘 `-0.75` 止步 + `5/7` 低水去泡沫拦截；⑤ `v2` 历史凭证回放验签零破坏。

### U2. Pack card Gate 6b alignment

- **目标与归属**　依赖 U1。R3、R5，KTD3。
- **文件**　`skills/deep-analysis/scripts/pack_card.py`、`tests/test_pack_card.py`、`tests/test_arbiter_handoff.py`。
- **做法**
  1. 更新 `pack_card.py` 对 `primary-1x2-v3` 策略版本的认可（含 `--verify-handoff`），并在 Gate 6b Check 1 中放行已带 `DRAW_PROTECTION_RESONANCE` / `PHYSICAL_ABANDONMENT` 正式仲裁凭证的平局首选卡。
  2. 在 `test_pack_card.py` 与 `test_arbiter_handoff.py` 补测：`v3` 护平首选卡通过打包与 `--verify-handoff` 验签；无凭证乱翻仍被拦截。

### U3. Doctrine integration in rules & playbook

- **目标与归属**　依赖 U1、U2。R3、R4、R5，KTD4。
- **文件**　`skills/deep-analysis/references/03-裁决与交接.md`、`skills/deep-analysis/wiki/playbooks/draw-compression-lock.md`、`skills/deep-analysis/SKILL.md`（严守 `<= 120` 行）。
- **做法**
  1. 在 `03-裁决与交接.md` §3.2.1 明确首选 = 护侧仓位，要求三端对质写清「护侧 / 饵侧」与「去泡沫 vs 弃守开关」，更新 Gate 6b 与 `primary-1x2-v3` 说明，并单向指针引用[精准抓平心法](../supodds-精准抓平心法.md)与[首选落槌心法](../supodds-首选落槌心法-与庄共舞.md)。
  2. 修订 `draw-compression-lock.md` 的 `not:#1` 与 §三，拆掉冷启动五项全满硬锁，将 `mondrian/VA` 明确为加分与诊断层，保留平赔真空与去泡沫反例。
  3. 仅在 `SKILL.md` 第 107 行（第 9 步）做等行指针精简，不增行数，确保现有行数测试通过。
  4. 按维护规约，实施完成后增量同步 Graphify，并运行 `tests/test_okf_lifecycle.py` 核验 Wiki 合规性。

---

## Verification Contract

| 验收项 | 命令与检查范围 | 通过条件 |
|---|---|---|
| V1 仲裁单测 | `python -m pytest -q MCP/supodds-mcp/tests/test_arbiter.py` | 5 组新用例（2 正例 + 2 负例 + 1 旧版兼容）及原有全部用例通过 |
| V2 交接与封卡 | `python -m pytest -q tests/test_arbiter_handoff.py tests/test_pack_card.py` | `v3` 护平首选卡打包与 `--verify-handoff` 全过，`SKILL.md <= 120` 行通过 |
| V3 Wiki 合规 | `python -m pytest -q tests/test_okf_lifecycle.py` | `draw-compression-lock.md` 通过 OKF 规范与泄漏审计 |
| V4 样本回测对照 | 实施后选取[平局例子](../../平局例子.md)中未污染场次及同期非平局场次做离线/隔离对照 | 分别报告「首选抓平」与「次选防平」命中数及误翻数，禁止混报 |

---

## Definition of Done

- U1–U3 全部落地，V1–V3 自动化测试 100% 通过。
- `v1/v2` 历史已封存卡验签零回归，负例（平赔真空/去泡沫）拦截率 100%。
- Graphify 完成增量同步，无未授权 Git 提交、无生产数据或历史卡改动。
