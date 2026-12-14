# 双向精准校准方案（放行 009 极致小球锁平 + 收紧 008 超紧水真去泡沫误翻）

> 日期：2026-12-14  
> 依据：2026-12-13 晚 6 场真实赛前推演完场复盘（009 桑德兰 `2:2` 漏翻平；008 阿森纳 `4:1` 误翻平）。  
> 目标：在不新增任何 Schema 字段、严守 H2 反过拟合原则下，完成「该翻平不拦死、不该翻不误伤」双向校准。

---

## 一、双边实证对照（零猜测，全来自已落盘契约卡）

| 场景 | 真实赛果 | 关键物理特征 | 病灶 |
| :--- | :---: | :--- | :--- |
| **009 桑德兰 vs 诺丁汉森林**（漏翻平） | `2:2` | `ou_line = 2.0`（由 `2.25` 主动退档）、`draw_odds_top5 = 3.10`（平局去水 `31.1%`）、`delta_p_draw_full = +1.84pp` & `3h = +0.32pp`、`delta_p_fav_3h = -0.03pp < 0`、`va_top1_reversal = true` + `Mondrian` 预警 | `arbiter.py` 已放行，但 `draw-compression-lock.md not:#1` 未豁免「由 `0.0` 升 `-0.25` 但叠加 `2.0` 极致小球 + 低平赔 + VA 翻平 + 近 3h 热门转弱」，致大模型自降主树 |
| **008 阿森纳 vs 伯恩茅斯**（误翻平） | `4:1` | `-1.0 → -0.75` 仅退 0.25 档，退档后实水 `0.81` 比公允 `0.907` **超紧 `ah_fair_water_gap = -0.0965`**、`lead_lag_gap = -0.0113`（远弱于 015 曼城的 `-0.0295` 与 `-0.038`）、`va_top1_reversal = false` | `deep_downgrade_trap` 缺少「排除 `-0.75` 超紧杀水（`gap <= -0.06`）」与「尖锐显著领跌（`lead_lag_gap <= -0.02`）」两道防误杀挡板 |

---

## 二、修改清单（仅改 3 文件，零新字段）

| # | 文件 | 具体改动 | 防过拟合校验 |
| :-: | :--- | :--- | :--- |
| **1** | `skills/deep-analysis/wiki/playbooks/draw-compression-lock.md`（`not:#1` + `generated.at`） | 新增「极致小球浅盘锁平豁免」：浅盘 `|h| <= 0.25` 即使由 `0.0` 升 `-0.25` 挂低水，只要同时满足① `ou_line <= 2.0` 且 `ou_line_shift < 0`、② `draw_odds_top5 <= 3.15` 且 `delta_p_draw_full >= +0.01` & `delta_p_draw_3h > 0`、③ `delta_p_fav_3h < 0`（近 3h 热门停滞转弱）、④ `va_top1_reversal == true`（VA 翻平）与 `mondrian_draw_alert == true`，则豁免 `not:#1` 封锁，保留主树并按 `DRAW_PROTECTION_RESONANCE` 裁决首选【平】。 | 四重同时成立才豁免，常规 `2.5/2.75` 升平半低水局绝不误翻 |
| **2** | `MCP/supodds-mcp/engines/arbiter.py`（`_draw_protection_resonance` `deep_downgrade_trap`）与 `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`（`not:#3`） | 在 `deep_downgrade_trap` 中收紧两项既有特征挡板：<br>① `ah_fair_water_gap > -0.06`（排除退至 `-0.75` 后仍超紧杀水护主的真去泡沫）；<br>② `lead_lag_gap <= -0.02`（要求尖锐先行庄跌幅显著深于商业庄 `>= 2pp`）。 | 015 曼城（`gap=-0.038, lead_lag=-0.0295`）照常通过；008 阿森纳（`gap=-0.0965, lead_lag=-0.0113`）精准拦截不误翻 |
| **3** | `MCP/supodds-mcp/tests/test_arbiter.py` | ① 新增 009 同构正例（`0.0→0.25, ou_line=2.0, draw_odds=3.10, delta_p_fav_3h=-0.0003` → `verified` + `DRAW_PROTECTION_RESONANCE`）；<br>② 新增 008 同构反例（`gap=-0.0965` 或 `lead_lag_gap=-0.0113` → `unverified` 拦截）。 | 锁死双向防回归 |

---

## 三、验收标准

1. `okf_lifecycle.py --validate`（60/60, 0 errors, 0 warnings）与 `--audit-leaks`（0 leaks）。
2. `pytest MCP/supodds-mcp/tests/test_arbiter.py` 全绿（含新增 009 正例 + 008 反例 + 原 015 正例不回归）。
3. 改了 `arbiter.py`，完成后需重启 Antigravity 加载新版 `supodds-mcp`；不动 Git，待主人授权后再提交。
