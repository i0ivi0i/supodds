---
title: 防止战法借壳洗白、路由折叠漏扫与顺热时 alt_flip 警报哑火
date: 2026-12-27
category: architecture-patterns
module: deep-analysis-and-supodds
problem_type: architecture_pattern
component: service_layer
severity: high
applies_when:
  - 在多战法贝叶斯竞选（bayesian_select_playbooks）中出现同桶健康树与漂移树竞争时
  - 向 skills/deep-analysis/wiki/index.md 新增或调整战法路由入口时
  - 推演者在仲裁中维持市场第一项（order[0] == market_top1）需要显式反证门预警时
tags:
  - "playbook-laundering"
  - "wiki-routing"
  - "alt-flip-qualified"
  - "bayesian-bandit"
  - "multi-agent-generalization"
---

# 防止战法借壳洗白、路由折叠漏扫与顺热时 `alt_flip_qualified` 警报哑火

## Context

在 2026-12-27 对 `3003992`（浅盘客让退档 + 高平赔 + 开放大球 + 体彩顺热剪刀差 + 因果 VA 反转）做跨 Agent（反重力与 Codex CLI）隔离盲测时，同一份赛前数据从此前 3/3 命中受让主胜退化为顺选客胜。排查发现并非引擎算力受损，而是三层结构性暗门叠加导致：

1. **路由折叠漏扫**：`skills/deep-analysis/wiki/playbooks/reverse-inducement.md` 的浅盘走两头反杀入口被折叠在 `skills/deep-analysis/wiki/index.md` 路由 6（标题以「跳深盘挂高水」开头）的后半句中，Agent 见到 `-0.25` 浅盘直接划过，未将该健康树传入 `bayesian_select_playbooks`。
2. **战法借壳洗白（Playbook Laundering）**：即使拆出独立路由后，当同桶真正对应“退档止步平半挂低水护热”的 `multi-book-consensus-collapse.md` 处于 `DRIFT_WATCH`（负超额）时，Agent 将同一护热论点借壳塞进 `crushing-vig-suppression.md` 体制 IV，冒用该卡由体制 I/III（逼平/防冷）积累的 `HEALTHY` 正超额评级压过了 `reverse-inducement.md`。
3. **顺选热门时 `alt_flip_qualified` 警报哑火**：`MCP/supodds-mcp/engines/arbiter.py` 仅在 `order[0] != market_top1` 时计算 `calibrated_draw` / `calibrated_underdog` 因果快照；当 Agent 顺选市场热门（`order[0] == market_top1`）时，两项快照均未生成，导致 `alt_flip_qualified` 恒返回 `[]`，显式反证门形同虚设。

## Guidance

1. **一树一显式路由（禁止把独立战法折叠进他卡标题后半句）**：
   - `skills/deep-analysis/wiki/index.md` §三 中每棵独立 `playbooks/*.md` 必须拥有清晰可辨的独立路由入口（现已将 `reverse-inducement.md` 拆为独立路由 7，并同步 `skills/deep-analysis/SKILL.md` 为 10 路由）。
2. **禁止借壳洗白漂移战法（反借壳护栏）**：
   - 严禁把某战法的“正路护热”论点塞进另一棵靠“防冷/逼平”赚取 `HEALTHY` 评级的战法卡里来绕过贝叶斯漂移检验。
   - `skills/deep-analysis/wiki/playbooks/crushing-vig-suppression.md` 已新增 `not:` 条款：当全周期欧指热门净走弱（`C_fav = -1`）且体彩剪刀差 `>= +3.5pp`、又未发生“先退 `0.0` 再回升 `-0.25`”真实恢复结构时，严禁借体制 IV 背书护热，护热竞争解释必须归回 `multi-book-consensus-collapse.md` 接受真实健康度检验。
3. **顺选热门时必须补全反向因果快照以点亮 `alt_flip_qualified`**：
   - `MCP/supodds-mcp/engines/arbiter.py` 在 `order[0] == market_top1` 时同步计算 `calibrated_draw` 与 `calibrated_underdog` 因果快照，确保符合反转条件的非热门侧必写入 `alt_flip_qualified`，迫使推演者直面显式反证门。
   - 回归单测锚定在 `tests/test_arbiter_handoff.py` 的 `test_v3_alt_flip_qualified_populates_calibrated_underdog_when_order_keeps_favorite`。

## Why This Matters

- 贝叶斯更新、汤普森采样与共形预测/VA 只有在“候选树都被正确送入池子、健康度不被借壳冒用、保守顺热时反向警报能拉响”三个前提同时成立时，才能在不同 Agent（反重力、Codex 等）上稳定复现通用博弈判断，而不依赖任何死尺子硬编码。
- 修复上述三处后，反重力随机 3 场与 Codex CLI（`gpt-6.2-sol`）随机 3 场零作弊隔离盲测均达到首选 3/3、亚盘 3/3。

## When to Apply

- 每次向 `skills/deep-analysis/wiki/playbooks/` 新增分支或调整 `not:` 边界时，同步核查 `skills/deep-analysis/wiki/index.md` 是否存在“前句说深盘、后句藏浅盘”的路由折叠。
- 每次发现贝叶斯排序异常翻转时，优先核对“实际传入的战法方向是否与该战法历史赚取 `HEALTHY` 评级的体制一致”，防止借壳洗白。
- 每次向 `arbiter.py` 新增非热门反转通道时，确认 `order[0] == market_top1` 分支同样预计算所需快照并覆盖回归单测。

## Examples

- **修复前**：`arbiter.py` 仅在 `top_order != top_market` 时填充 `calibrated_underdog`，顺选热门时 `alt_flip_qualified` 静默返回 `[]`。
- **修复后**：`arbiter.py` 在 `top_order == top_market` 时同步填充 `calibrated_draw` 与 `calibrated_underdog`，并由 `tests/test_arbiter_handoff.py` 的 `test_v3_alt_flip_qualified_populates_calibrated_underdog_when_order_keeps_favorite` 持续回归锁定。

## Related

- `docs/solutions/architecture-patterns/wiki-probabilistic-first-over-hardcoded-arbiter.md`
- `MCP/supodds-mcp/engines/arbiter.py`
- `skills/deep-analysis/wiki/index.md`
- `skills/deep-analysis/wiki/playbooks/crushing-vig-suppression.md`
- `tests/test_arbiter_handoff.py`
