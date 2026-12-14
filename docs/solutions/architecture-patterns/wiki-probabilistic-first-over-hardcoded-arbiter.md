---
module: deep-analysis-and-supodds
date: 2026-12-14
problem_type: architecture_pattern
component: service_layer
severity: high
tags:
  - "wiki-first"
  - "probabilistic-evolution"
  - "no-hardcode-default"
  - "routing-wiring"
  - "xgboost-bandit"
  - "mlp-residual"
  - "conformal-prediction"
  - "thompson-sampling"
---

# 架构演进铁律：Skill/Wiki 与概率智能感知优先，代码仅作最后兜底

## Context

在 2026-12-12 至 2026-12-14 连续排查低赔设局平局与受让反杀（如 `3003992`、`3073198`、`3073161`）的过程中，出现过两次典型架构偏差：

1. **过度诉诸硬代码打补丁**：遇到盲区时习惯性先往 `MCP/supodds-mcp/engines/arbiter.py` 写硬规则分支，违背了项目“零业务硬编码、靠大模型博弈 + Wiki 认知 + 概率统计自进化”的第一性原理。
2. **入口路由断头路**：在 `skills/deep-analysis/wiki/playbooks/` 补了新战法条目，甚至改了 `arbiter.py`，却漏接 `skills/deep-analysis/wiki/index.md` 的快速路由表与竞争战法树的 `not:` 排伪项，导致盲测 subagent 根本没翻开目标战法卡，出现“以为修好了、新场次继续掉链子”的假修复。
3. **慢轮过勤导致快轮/MLP 长期冷启动**：持续在旧场次上手动改硬代码，却未积累够 30 场纯样本外闭环实盘，导致 `data/residual_model_state.json`（MLP 残差智能感知层）停留在 `cold_start` (`n_train=0`) 无法自动接管进化。

## Guidance

### 1. 演进优先级金字塔（绝不倒置）

当复盘发现跨联赛可复现的庄家设局盲区时，严格按以下顺序排查与演进：

1. **第一层（优先）：Skill / Wiki 知识图谱闭环**
   - 同步维护三处才算完整闭环：**① 入口扫描路由**（`skills/deep-analysis/wiki/index.md`）➔ **② 因果战法正文与学术依据**（`skills/deep-analysis/wiki/playbooks/*.md`）➔ **③ 竞争战法树的 `not:` 排伪边界**（防止旧树截胡）。
   - 任何只改正文不改入口路由的修改，都视为“未接线半成品”。
2. **第二层（主力）：概率与多树智能感知快轮（每日自动进化）**
   - 依靠 **共形预测（Venn-Abers + Mondrian + ACI）**、**贝叶斯更新与多臂探索（Bayes-UCB / 汤普森采样）**、**XGBoost 多树组合决策** 与 **MLP 残差智能感知层** 在每日真实赛前→赛后闭环中自动更新权重与校准边界。
   - 保证账本因果时间戳真实无泄露（如 `data/conformal_calibration.jsonl` 的 `result_available_at` 必须反映真实完场时刻而非批量重建时间），防止回测或线上误入假冷启动。
3. **第三层（最后兜底）：硬代码（`arbiter.py`）**
   - **代码仅在“最后实在不行”时用于兜底**——例如防止硬门禁误拦、修复数学口径或时间戳 Bug、补齐对称放行漏洞。
   - 严禁把“写死代码阈值”当作日常提升首选准确率的默认手段。

### 2. 示例：正确的闭环接线 vs 错误的硬编码补丁

- **错误做法**：看到一场平手 `0.0` 压小球平局没推中，直接去 `arbiter.py` 加硬阈值，却不更新 `skills/deep-analysis/wiki/index.md` 路由 3 和 `skills/deep-analysis/wiki/playbooks/head-fake.md` 的 `not:` 排伪；结果大模型根本不会进入 `skills/deep-analysis/wiki/playbooks/draw-compression-lock.md`，代码通道形同虚设。
- **正确做法**：先用 `Kaplun (2025)` 多市场联合识别与 `Constantinou (2022)` 跨市场均衡视角在 `skills/deep-analysis/wiki/index.md` 路由 3 + `skills/deep-analysis/wiki/playbooks/draw-compression-lock.md` + `skills/deep-analysis/wiki/playbooks/head-fake.md` 完成三点接线，仅在现有硬门禁确实误拦时对 `MCP/supodds-mcp/engines/arbiter.py` 做最小对称放行，随后冻结手动修改，靠 25–30 场纯样本外实盘喂饱快轮与 MLP 残差层。

## Applicability

- 适用于 `倍率分析推演` 全仓所有预测能力迭代、复盘归因与规则演进任务。
- 凡涉及修改 `MCP/supodds-mcp/engines/arbiter.py` 前，必须先自问：“这件事能不能只通过 **Wiki 三点接线（路由 + 战法 + 排伪）** 或 **快轮数据积累（共形预测 / 贝叶斯 / 汤普森采样 / MLP 残差）** 解决？” 只有确认硬代码门禁构成物理阻塞时，才允许动代码兜底。
