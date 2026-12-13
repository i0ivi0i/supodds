# 彻底打通闭环修复方案（平半倒挂弃热后「受让胜 vs 平」分叉 + Residual v3 脱壳）

> 日期：2026-12-13  
> 目标：根治 016 类「亚盘死卡平半倒挂 + 受让方欧指同步走弱 + 大小球临盘降温」时仍把平局压在次选的结构漏斗，并合法解除 `residual_model_state.json` 停留在旧 `v2` 导致的 `MISSING_RESULT_CLOCK` 死锁（严守 H2 反过拟合/反泄漏，绝不伪造 `ACTIVE` 权重）。

---

## 一、双根因证据（实查源码与 016 裁决日志）

1. **Wiki 战法缺「弃热后分叉树」**：
   - `MCP/supodds-mcp/engines/arbiter.py` 的 `_sharp_ah_reversal_flip` 已允许 `side='D'` 且不被高平赔拦截；
   - 但 `skills/deep-analysis/wiki/playbooks/price-over-handicap.md`（`not:#1` / `§三`）与 `03-裁决与交接.md`（`§3.2.1`）仅写“由大模型自主裁决平局或受让独赢”，未定义**受让独赢 vs 平局双杀**的跨盘物理分叉；
   - 导致 016 现场大模型见 `VA: H 35.6% > D 33.1%`（仅差 `2.4pp` 且 `venn_abers_overlap=true`）与德甲平赔 `4.02`，忽视了「受让方欧指全周期大跌 `-4.27pp` + 亚盘拒退 `0.0` 平手 + 大小球退档降温 `+0.145` + Mondrian `z=-2.58`」，把本应首选的 `平` 压到了次选。
2. **`residual_model_state.json` 卡在旧 `v2` 壳层导致 MLP/BMA 长期吃灰**：
   - `data/residual_model_state.json` 仍为 `version: 2`、`active_dim: 10`、无 `max_result_available_at` 与 `publication` 字段；
   - 致使 `conformal_predict_1x2` 每次报错 `MISSING_RESULT_CLOCK`，`arbitrate_primary_1x2` 每次走 `policy.reason = "NO_PUBLICATION"`，`residual` 与 `bma_playbooks` 全部 `contributed: false`。

---

## 二、修改清单（超高内聚 / SSOT / 零魔数）

| 模块 | 文件 | 具体改动 | 防过拟合 / H2-H4 约束 |
| :---: | :--- | :--- | :--- |
| **1. Wiki SSOT** | `skills/deep-analysis/wiki/playbooks/price-over-handicap.md` | 在 `not:#1` 与 `§三` 新增通用做市分叉「**平半倒挂弃热后：受让独赢 vs 平局双杀**」：<br>- **受让独赢**：亚盘退至 `0.0` 平手/反让，或受让方欧指止跌走强（$\Delta p_{\text{dog,full}}\ge 0$）且无小球降温；<br>- **平局双杀**：满足 `SHARP_AH_REVERSAL_FLIP` 弃热，且同时出现①死锁 `-0.25` 拒退 `0.0`、②受让方欧指同步走弱（$\Delta p_{\text{dog,full}}<0$）、③临盘大小球降温（`ou_water_cooling>=0.10` 且小球水 `<=0.85`）、④`mondrian_draw_alert=true` 且 `venn_abers_overlap=true`（动态降温优先于静态高平赔/高大球数字）；次选落受让独赢。 | 通用跨联赛做市因果，禁写队名/场次ID；保留受让独赢正常通路，防误杀真下盘冷胜 |
| **2. 裁决指针** | `skills/deep-analysis/references/03-裁决与交接.md` | §3.2.1 增加 1 句单向指针指向 `price-over-handicap.md` 弃热分叉，并明确：高进球联赛触发 `SHARP_AH_REVERSAL_FLIP` + 动态小球降温时，静态 `draw_odds_top5 >= 3.45` 不再一票排除首选平。 | 严守 H3 SSOT，不重复抄写分叉细则 |
| **3. 仲裁单测** | `MCP/supodds-mcp/tests/test_arbiter.py` | 新增 016 同构正例测试（`draw_odds_top5=4.02, ou_line=3.5, ou_water_cooling=0.145, ou_under_water=0.84, side='D'` 零阻塞返回 `verified` + `SHARP_AH_REVERSAL_FLIP` + `D/H`）与反例测试（受让方走强且无降温时不触发强制翻平）。 | 零代码魔改，仅锁死物理合同回归 |
| **4. Residual v3 脱壳诊断与合法刷新** | `data/residual_model_state.json`（经现有官方 `sync_day_ledgers` / `walkforward.py` 检查） | 用现有官方入口诊断 `residual_features.jsonl`（247 行）的 `v3` Walk-Forward 资格：若具备合规样本则合法刷新至 `v3`（含 `publication` 结构与 `max_result_available_at`）；若样本未达 `ACTIVE` 门槛则如实落 `v3` 影子/观察态并给出距 `ACTIVE` 还差多少场正式 `v3` 赛前卡，**绝不伪造权重**。 | 严守 H2 反泄漏、零临时脚本（只调现有官方生产入口） |

---

## 三、验证与验收标准

1. `py -3.13 skills/deep-analysis/scripts/okf_lifecycle.py --validate` → `0 errors, 0 warnings`；`--audit-leaks` → `0 leaks`。
2. `py -3.13 -m pytest MCP/supodds-mcp/tests tests/test_arbiter_handoff.py` → 全绿（含新增 `SHARP_AH_REVERSAL_FLIP` 翻平正反例）。
3. 重启/无需重启校验后，派 1 个全新零作弊 `self` subagent 盲测 **016 (`3018894`)** 与 **015 (`3003997`)**：
   - 016 期望：**首选 `平` / 次选 `胜`** + **`[+1] 让胜`**，`FORBIDDEN=0`；
   - 015 期望：维持 **`胜 / 平`**（去泡沫护栏不误杀），`FORBIDDEN=0`。
4. **不动 Git**，**暂不跑 Graphify**（按主人约定）。
