---
id: q1-to-q6-sanctioned-queries
title: "阶段 2 看数与去水受证计算契约 (Q1–Q6 & OO-EPC)"
description: "遵循 Google OKF v0.2 §10 Attested Computation 规范，将阶段 2 欧亚大小球时序聚合、关键帧切片与 OO-EPC 去水锁定为受证确定性计算，严禁 LLM 心算或全量裸读流水表。"
type: Attested Computation
status: stable
confidence: 0.99
runtime: sqlite
computation: ../../SKILL.md
parameters:
  - { name: matchId, type: integer, required: true }
  - { name: evo_task_id, type: string, required: true }
  - { name: odds_items, type: array, required: true }
executor:
  resource: ../../SKILL.md
  tool: evo-semantic/execute_ontology_query
  receipt: [evo_task_id, event_id, rows, truncated, percentages_1x2]
attester:
  resource: ../../../post-review/SKILL.md
  tool: evo-semantic/finish_ontology_task
sources:
  - id: okf_spec_v02_sec10
    type: doc
    title: "Open Knowledge Format (OKF) Specification v0.2 — Section 10: Attested Computation"
    resource: "../../../../docs/specs/OKF-SPEC-v0.2.md"
  - id: goto_2026_oo_epc
    type: paper
    title: "Forecast Sports Outcomes under Efficient Market Hypothesis: Odds-Only Equal-Profitability Confidence (OO-EPC)"
    resource: "../concepts/01-de-vigging-and-oo-epc.md"
generated:
  by: hermes/okf-audit-align
  at: "2026-11-15T14:38:46Z"
verified:
  - by: process:okf-audit
    at: "2026-11-15T14:38:46Z"
    method: okf-v0.2-contract-audit
not:
  - "严禁由大模型在上下文中心算均值、标准差、去水百分比、盘口跳变极值或回吐率"
  - "严禁跳过 Query #2..#6 的 WINDOW 关键帧过滤而直接 SELECT * 倾倒数百行原始变盘流水"
  - "严禁将体彩官方 (1129) 混入 devig_oo_epc_batch 的 8 家商业外围去水均值池"
---

# 阶段 2 看数与去水受证计算契约 (Attested Computation: Q1–Q6 & OO-EPC)

依据 Google [Open Knowledge Format (OKF) v0.2 §10 Attested Computation](../../../../docs/specs/OKF-SPEC-v0.2.md) 规范，代理不得自行心算或凭自由 SQL 扫全表推导统计指标；所有数值聚合、时序变盘关键帧提取与去水概率计算必须作为**受证计算（Attested Computation）**交由确定性运行时执行，并由本体审计器（`attester`）验签闭合[^okf_spec_v02_sec10][^goto_2026_oo_epc]。

---

## 一、受证计算元数据与执行边界

| 契约维度 | 规范绑定值 | 物理与防幻觉作用 |
| :--- | :--- | :--- |
| **`type`** | `Attested Computation` | 声明本节点为 OKF §10 受证确定性计算，禁止大模型自由发挥或近似估算 |
| **`runtime`** | `sqlite` + `sports-math` | SQL 窗口函数在 SQLite C 引擎内完成聚合与关键帧裁剪；去水由 `sports-math` 原生算子执行 |
| **`executor`** | `evo-semantic/execute_ontology_query` & `mcp_sports-math_devig_oo_epc_batch` | 仅允许通过官方受控 MCP 工具调用，每次调用自动记录工具轨迹（Trajectory） |
| **`attester`** | `evo-semantic/finish_ontology_task` | 主会话在封存 `cards/{matchId}.yaml` 前强制校验 6 次 SQL 探针轨迹与 `taskId` 合法性 |

---

## 二、六步受证查询 (`Query #1..#6`) 与关键帧裁剪规约

完整参数化 SQL 模板唯一驻留于 [skills/deep-analysis/SKILL.md](../../SKILL.md) `§2.2`，各查询的受证计算职责如下：

1. **`Query #1`（球队基本情况：比赛信息、伤停与阵容）**：
   - 一次性查询唯一基本面/伤停/阵容表 `球队基本情况`（`数据类型 IN ('比赛信息','伤停','阵容')`，超 100 行才拆段读取）；严禁跨场混读。
2. **`Query #2`（21 家欧指静态对照 + `1x2d.js` 全周期时序关键帧，固定 $\le 21$ 行）**：
   - 将 `欧指`（21 CIDs）与 `欧指变盘`（仅过滤 `来源端点='1x2d.js'` 且 `变盘时间 <= kickoff_at`）按 `机构编号` 对齐，SQL 原位产出 `变盘次数`、初盘 `t0`、胜平负各自最值时间戳、`T-6h` 参考与终盘 `t_latest`。
3. **`Query #3`（亚盘 7 CID 外骨架 + 静态切片 + 无锁同盘回弹，固定 $= 7$ 行）**：
   - 基于 7 家核心机构外骨架 `IN (1,3,8,12,42,47,48)` 左连 `亚盘` 静态切片与 `亚盘变盘`（`状态 != '滚'`），SQL 原位输出初盘 `t0`、同盘高/低谷极值、前盘口收盘水、终盘与末段贴水导数 `delta_w_late`（禁 `T-6h` 锁与伪 `0`）。
4. **`Query #4`（大小球 7 CID 外骨架 + 静态切片 + 无锁同盘回弹，固定 $= 7$ 行）**：
   - 基于同一 7 家核心机构外骨架 `IN (1,3,8,12,42,47,48)` 对齐 `大小球` 与 `大小球变盘`（`状态 != '滚'`），SQL 原位输出初终盘、同盘高低水谷点与 `delta_over_late`，支撑欧亚大三盘联动校验。
5. **`Query #5`（亚盘 7 CID 变盘时序关键帧全序列，常规 $\le 95$ 行，单机构 $\le 6$ 类关键拐点）**：
   - 从 `亚盘变盘`（`状态 != '滚'` 且 `机构编号 IN (1,3,8,12,42,47,48)`）提取每家机构 **6 类关键拐点帧**：`rn_asc = 1`（初盘 `t0`）、`rn_desc <= 2`（终盘前最后两跳）、`rn_trans_first = 1 / rn_trans_last = 1`（盘口跳变首尾锚点）与 `rn_max_w = 1 / rn_min_w = 1`（同盘口最高/最低贴水极值点）；仅 `truncated=true` 时按 `IN (1,3,8,12)` 与 `IN (42,47,48)` 拆读。
6. **`Query #6`（大小球 7 CID 变盘时序关键帧全序列，常规 $\le 45$ 行，单机构 $\le 6$ 类关键拐点）**：
   - 对 `大小球变盘`（`状态 != '滚'` 且 `机构编号 IN (1,3,8,12,42,47,48)`）采用与 `Query #5` 完全一致的 6 类关键拐点过滤谓词（`rn_asc = 1 OR rn_desc <= 2 OR rn_trans_first = 1 OR rn_trans_last = 1 OR rn_max_w = 1 OR rn_min_w = 1`），在 100% 保留大小球变盘时间轴的同时消除冗余流水噪音。

---

## 三、OO-EPC 批量去水受证计算 (`devig_oo_epc_batch`)

- **输入约束**：仅允许传入 `Query #2` 产出的 **8 家非体彩核心机构**（`177` 平博、`2` 必发、`545` 皇冠、`281` Bet365、`80` 澳彩、`432` 香港马会、`115` 威廉希尔、`82` 立博）的初盘与最新盘赔率数组；若对比 `1129` 中国体彩（低返还率商业零售盘），仅作与平博（`177`）剪刀差雷达对照，**严禁将 `1129` 混入外围商业共识均值**。
- **输出绑定**：直接取工具返回的 `prob_1x2`（`home/draw/away`）与 `percentages_1x2`（`0.01%` 文本）写入契约卡 `decision.probabilities`（`source: "平博(177)最新OO-EPC"`）与各家 `anchor_audit`，禁止任何人工四舍五入篡改或心算替代。

---

## 四、引用脚注

[^okf_spec_v02_sec10]: Google Cloud Platform (2026), *Open Knowledge Format (OKF) Specification v0.2*, Section 10: Attested Computation (`docs/specs/OKF-SPEC-v0.2.md`)。
[^goto_2026_oo_epc]: Goto, Takeishi & Yairi (2026), *Forecast Sports Outcomes under Efficient Market Hypothesis* (`arXiv:2604.17194v1`), pp. 1–13；见 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)。
