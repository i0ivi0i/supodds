# 深盘退档低水诱热收割（015 类）优雅修复方案

> 日期：2026-12-13  
> 目标：在不新增任何 Schema 字段、不误伤真去泡沫正路主胜的前提下，打通「深盘（`|h_open| >= 1.0`）退档至 `-0.75` 挂低水诱热 + 欧指热门暴跌 + 欧指平局大涨 + 大小球满水压小」四重撤防共振的首选抓平通道。

---

## 一、病灶定位（Evo 一手实证 + `arbiter.py` 源码）

1. **`arbiter.py` L135 一刀切锁死**：`_draw_protection_resonance` 中 `if abs(ah_line) >= 0.75 and low_cnt >= 2: return False` 把所有退档至 `-0.75` 后挂表观低水的盘口一票封死，哪怕尖锐庄已从 `-1.25` 连退两档、欧指主胜暴跌 `-7.74pp`、全网平赔暴降 `-0.42~-0.80`、大小球 `6/7` 冲破满水压小。
2. **`false-favorite-trap.md` `not:#3` 误杀**：把“降门槛（`-1.25/-1.0 → -0.75`）后挂低水造便宜饵”与“未退档的真去泡沫护主”混为一谈，导致大模型将深盘连退错判为去泡沫。

---

## 二、极简优雅修改清单（零新字段 / 零魔改 / SSOT）

| # | 文件 | 改动内容 | 防过拟合 / 反误杀挡板 |
| :-: | :--- | :--- | :--- |
| **1** | `MCP/supodds-mcp/engines/arbiter.py`（`_draw_protection_resonance` L134–136，仅增约 8 行） | 保留原有 `|h| >= 0.75 & low_cnt >= 2` 护栏，仅当复用既有 `market_features` 同时满足**四重撤防共振**时豁免：<br>① 深度退档：`abs(ah_line_open) >= 1.0` 且 `abs(ah_line_latest) < abs(ah_line_open)`；<br>② 欧指热门暴跌：`delta_p_fav_full <= -0.04`；<br>③ 欧指平局大涨：`delta_p_draw_full >= 0.02`；<br>④ 大小球满水压小：`ou_water_cooling >= 0.15` 且 `ou_under_water <= 0.85`。 | 四重同时成立才放行：常规 `-0.75` 稳盘、普通 `-1.0→-0.75` 温和去泡沫（无平赔大涨/无大小球满水压小）**100% 仍被拦截**，`pack_card.py` 无需改动 |
| **2** | `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`（`not:#3` + `generated.at`） | 明确区分「未退档/温和回调的真去泡沫」与「深盘退档低水诱热（四重撤防共振豁免 `not:#3` 排伪，按 `DRAW_PROTECTION_RESONANCE` 放行首选【平】、次选保留主胜或受让防线）」。 | 通用跨联赛做市因果，禁写队名/场次 ID |
| **3** | `skills/deep-analysis/references/03-裁决与交接.md`（§3.2.1） | 在 `DRAW_PROTECTION_RESONANCE` 说明中补 1 句单向指针指向 `false-favorite-trap.md` `not:#3` 深盘退档低水诱热豁免。 | 严守 H3 SSOT，不重复抄写细节 |
| **4** | `MCP/supodds-mcp/tests/test_arbiter.py` | 新增 1 个正例（`-1.0→-0.75` 7/7 低水 + 四重共振 → `verified` + `DRAW_PROTECTION_RESONANCE` + `D/H`）+ 2 个反例（① 温和去泡沫无平局大涨/无压小 → 拦截；② 稳盘 `-0.75→-0.75` → 拦截）。 | 锁死防误杀回归底线 |

---

## 三、验收步骤

1. `py -3.13 skills/post-review/scripts/okf_lifecycle.py --validate`（0 errors, 0 warnings）与 `--audit-leaks`（0 leaks）。
2. `py -3.13 -m pytest MCP/supodds-mcp/tests/test_arbiter.py tests/test_arbiter_handoff.py` 全绿。
3. 因改动了 `arbiter.py`，执行完后请主人重启 Antigravity 加载新版 `supodds-mcp`，我先做 1 秒实时探针验真，再派全新零作弊子代理盲测 **015 (`3003997`)**（验首选 `平`）并确认 `FORBIDDEN=0`。
4. 不动 Git，暂不跑 Graphify。
