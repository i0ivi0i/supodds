# 极简修复方案：高平赔大球走两头 + VA 反转受让独赢对称通道（018 类）

> 日期：2026-12-14  
> 定位：只补 018 暴露的结构对称空白（`CALIBRATED_UNDERDOG_REVERSAL`，与现有平局通道 `CALIBRATED_DRAW_CONSENSUS` 对称），**严禁触碰 011（随机方差局）**，零新 Schema 字段。

---

## 一、核心设计（5 重同时成立才放行，防误杀正路）

当大模型独立定序 `evidence.order[0]` 指向**非热门受让方独赢**（`side in {'H','A'}` 且 `side != market_top`），`arbiter.py` 仅在以下 5 重条件**全部同时满足**时放行 `CALIBRATED_UNDERDOG_REVERSAL`：

1. **浅盘未升档**：`|ah_line_latest| <= 0.25` 且未向热门升盘（`ah_unchanged == true` 或 `ah_line_shift <= 0`）；
2. **高平赔 + 开放大球“走两头”结构（排除平局）**：`draw_odds_top5 >= 3.60` 且 `ou_line >= 3.0`；
3. **欧指全周期反向收敛**：热门全周期走弱（`delta_p_fav_full <= -0.02`）且受让方全周期走强（`delta_p_dog_full >= +0.015`）；
4. **体彩顺热诱盘剪刀差**：`sporttery_scissors_gap >= 0.02`；
5. **因果 VA 校准反转确认**：`conformal_calibration.jsonl` 严格按 `evidence_cutoff_at` 因果计算，`n_cal >= 50` 且 `va_top1_class == side` & `va_top1_vs_raw_top1_reversal == true`。

---

## 二、修改清单（仅改 4 个文件，零新字段）

| # | 文件 | 改动 |
| :-: | :--- | :--- |
| **1** | `MCP/supodds-mcp/engines/arbiter.py` | 新增 `_calibrated_underdog_snapshot` + `_calibrated_underdog_reversal`，接入 `_physical_flip` 返回 `CALIBRATED_UNDERDOG_REVERSAL`（约 25 行） |
| **2** | `skills/deep-analysis/wiki/playbooks/reverse-inducement.md` | 补 1 段「高平赔大球走两头 + VA 反转受让独赢（`CALIBRATED_UNDERDOG_REVERSAL`）」跨联赛通用判据 + 更新 `generated.at` |
| **3** | `skills/deep-analysis/references/03-裁决与交接.md` | §3.2.1 补 1 句单向指针（严守 H3 SSOT） |
| **4** | `MCP/supodds-mcp/tests/test_arbiter.py` | 补 1 正例（018 同构 `H/A` 放行）+ 3 反例（小大球/低平赔拦截、热门未走弱拦截、无体彩剪刀差拦截） |

---

## 三、验收

1. `okf_lifecycle.py --validate`（60/60，0 错 0 警告）+ `--audit-leaks`（0 泄漏）。
2. `pytest MCP/supodds-mcp/tests/test_arbiter.py` 全绿。
3. 重启 Antigravity 加载新版 `supodds-mcp`，做 1 秒探针验真后即可投入真实新赛程（**本次改完即正式进入慢轮冻结期**）。
