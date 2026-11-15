---
title: "阶段 2 看数与去水受证计算契约 (Q1–Q6 & OO-EPC)"
description: "遵循 Google OKF v0.2 §10 Attested Computation 规范，将阶段 2 欧亚大小球时序聚合、关键帧切片与 OO-EPC 去水锁定为受证确定性计算，严禁 LLM 心算或全量裸读流水表。"
type: Attested Computation
status: stable
confidence: 0.99
runtime: sqlite
executor: evo-semantic/execute_ontology_query
attester: evo-semantic/finish_ontology_task
sources:
  - id: okf_spec_v02_sec10
    type: doc
    title: "Open Knowledge Format (OKF) Specification v0.2 — Section 10: Attested Computation"
    uri: "docs/specs/OKF-SPEC-v0.2.md"
  - id: goto_2026_oo_epc
    type: paper
    title: "Forecast Sports Outcomes under Efficient Market Hypothesis: Odds-Only Equal-Profitability Confidence (OO-EPC)"
    uri: "skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md"
verified:
  by: process:blind-test
  at: 2026-11-15T17:00:00Z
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

完整参数化 SQL 模板唯一驻留于 [skills/deep-analysis/SKILL.md](../../SKILL.md) `§1.3`，各查询的受证计算职责如下：

1. **`Query #1`（基本面、伤停、积分与必发/北单快照）**：
   - 一次性联表提取 `matches`、`standings`、`injuries`、`recent_matches`、`future_matches`、`beidan_odds`、`bifa_exchanges`；严禁跨场混读。
2. **`Query #2`（16 家欧指初终盘位移 + 22 家全市场橫截面均值/极差/标准差）**：
   - 在 SQL 内原位完成 `AVG / MIN / MAX / STDEV` 聚合及与平博（`177`）的初终盘差值计算；禁止向 LLM 倾倒非核心机构的冗余列。
3. **`Query #3`（7 家亚盘初盘、极值盘、终盘、跳变次数与前盘口收盘上盘水）**：
   - 利用 `ROW_NUMBER()` 与 `LAG()` 窗口函数原位输出初盘、中盘极值、终盘、最后 2 步贴水差 `delta_w_late` 与变盘拐点前最后一口水位。
4. **`Query #4`（7 家大小球初盘、极值盘、终盘与联动水位）**：
   - 在 SQL 内原位完成 7 家亚洲大小球机构的初终盘与极值盘对齐，支撑 $(T, D)$ 联合奇偶同余互锁核验。
5. **`Query #5`（亚盘主锚机构时序关键帧，单机构 $\le 6$ 行）**：
   - 仅保留每家机构 **6 类关键拐点帧**：`rn_asc = 1`（初盘 $t_0$）、`rn_desc <= 2`（终盘前最后两跳 $t_{\text{pre}}, t_{\text{latest}}$）、`rn_trans_first = 1 / rn_trans_last = 1`（盘口跳变首尾锚点）与 `rn_max_w = 1 / rn_min_w = 1`（全周期最高/最低贴水极值点 $t_{\text{ext}}$），彻底剔除中间静态重复水行。
6. **`Query #6`（欧指五巨头 + 大小球双核时序关键帧，单机构 $\le 6$ 行）**：
   - 采用与 `Query #5` 完全一致的 6 类关键拐点过滤谓词（`rn_asc = 1 OR rn_desc <= 2 OR rn_trans_first = 1 OR rn_trans_last = 1 OR rn_max_w = 1 OR rn_min_w = 1`），在 100% 保留 $\Delta_{\text{surge}}$、$\Delta_{\text{revert}}$ 与变盘时间轴的同时消除冗余流水噪音。

---

## 三、OO-EPC 批量去水受证计算 (`devig_oo_epc_batch`)

- **输入约束**：仅允许传入 `Query #2` 产出的 **8 家非体彩核心机构**（`177` 平博、`2` Bet365、`545` 皇冠、`281` 威廉、`80` 立博、`432` 马会、`115` Oddset、`82` Coral）的初盘与终盘赔率数组；若体彩（`1129`）已开盘则单独追加在数组末尾去水，但**严禁将 `1129` 计入外围商业共识均值**。
- **输出绑定**：返回的 `probabilities_pct` 精确到 `0.01%`，直接冻结写入契约卡 `anchor_audit.pinnacle_1x2.devig_latest_pct` 与 `decision.market_prob_1x2`，禁止任何人工四舍五入篡改或心算替代。

---

## 四、引用脚注

[^okf_spec_v02_sec10]: Google Cloud Platform (2026), *Open Knowledge Format (OKF) Specification v0.2*, Section 10: Attested Computation (`docs/specs/OKF-SPEC-v0.2.md`)。
[^goto_2026_oo_epc]: Goto, Takeishi & Yairi (2026), *Forecast Sports Outcomes under Efficient Market Hypothesis* (`arXiv:2604.17194v1`), pp. 1–13；见 [01-de-vigging-and-oo-epc](../concepts/01-de-vigging-and-oo-epc.md)。
