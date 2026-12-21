---
title: "混合测试文件必须用 pytest 全跑，禁止用 unittest 冒充全绿"
module: test-verification
date: "2026-12-21"
category: workflow-issues
problem_type: workflow_issue
component: testing_framework
severity: high
applies_when:
  - "修改 pack_card.py、仲裁校验或任何 tests/ 下的文件后需要汇报回归全绿"
  - "测试文件同时包含 unittest.TestCase 类方法和顶层 def test_* 裸函数"
tags:
  - "pytest"
  - "unittest"
  - "false-green"
  - "test-discovery"
  - "verification"
  - "pack-card"
---

# 混合测试文件必须用 `pytest` 全跑，禁止用 `unittest` 冒充全绿

## Context

`tests/test_pack_card.py` 是典型的混合测试文件：文件内同时包含 **17 个 `unittest.TestCase` 类方法** 与 **4 个顶层裸 `pytest` 函数**：

- `test_snapshot_batch_matches_offline_raw_vector`（`tests/test_pack_card.py:768`）
- `test_snapshot_physical_chronology_missing_and_round_trip`（`tests/test_pack_card.py:838`）
- `test_snapshot_local_and_offset_cutoffs_have_identical_quotes`（`tests/test_pack_card.py:872`）
- `test_sql_and_offline_exclude_live_state_aliases`（`tests/test_pack_card.py:880`）

在新增 Gate 6b 检查⑤（`MISSING_ALT_FLIP_COUNTERPROOF`）后，执行 `py -3.13 -m unittest tests/test_pack_card.py` 返回 `Ran 17 tests ... OK`（exit `0`），**静默跳过了全部 4 个裸函数**。随后外部暂存包验证 `pytest tests/test_pack_card.py` 立即暴露真实红灯：`test_snapshot_batch_matches_offline_raw_vector` 因沿用默认锁平 `key_decision` 而触发 `MISSING_ALT_FLIP_COUNTERPROOF`（`1 failed, 20 passed`）。

同类「静默假通过」模式也出现在本次会话的另一处：把 `meta.sporttery_goal_line` 的键缺失/`""` 与合法 `[未开盘]` 合并折成 `""`，导致缺字段静默退回 `客 +0.5` 而未报警（已由 `pack_card.py` 硬门与 `tests/test_pack_card.py` 专测锁死）。

## Guidance

1. **全仓验证唯一命令（禁止 `unittest`）**：修改任何打包、裁决、交接或测试代码后，汇报「通过」前**必须**使用 `pytest` 跑全量目录，禁止以 `python -m unittest` 替代：
   - 根套件：`py -3.13 -m pytest tests -q`（当前基线 `127 passed`）
   - MCP 引擎套件：`py -3.13 -m pytest MCP/supodds-mcp/tests -q`（当前基线 `259 passed, 26 subtests passed`）
2. **核对收集数反常**：如果某次局部运行报告的用例数明显少于平时，先怀疑收集器漏跑裸函数或参数化用例，**不得**只看 `OK` / exit `0` 就宣称全绿。
3. **新增门禁必配快照用例排查**：新增任何 `pack_card.py` 阻断门禁后，务必用 `pytest` 覆盖全文件（含顶层快照端到端函数），确认所有真实 `arbiter.decide` 夹具的叙事（`key_decision`）与 `picks` 结论一致；不要改写 `_make_valid_payload()` 的默认锁平叙事以免牵连其他用例，只需在对应测试内局部覆写。

## Applicability

适用于本项目所有主会话、子代理与外部 CLI（如 Codex CLI）的本地验收与发包前自检。由于仓库当前没有 `CODING_STANDARDS.md`、`pytest.ini` 或 `pyproject.toml`，本规则作为 `docs/solutions/workflow-issues/` 中的常驻经验记录保留。

- **已验证修复**：`tests/test_pack_card.py:807` 已局部补齐 `key_decision` 显式反证；`py -3.13 -m pytest tests -q` 与 `py -3.13 -m pytest MCP/supodds-mcp/tests -q` 均已实测全绿。
- **相关排查**：遇到 `pack_card` / `arbiter` 缺键或静默回退问题时，先核对「缺失 / 空值」是否被折叠进了合法空状态（如 `[未开盘]`）。
