---
title: "首选已经排好，为什么仲裁仍报 UNRESOLVED_EVIDENCE？"
date: "2026-12-14"
category: workflow-issues
module: deep-analysis-and-supodds
problem_type: workflow_issue
component: service_layer
severity: high
applies_when:
  - "首卷已有三端排序，仲裁返回 UNRESOLVED_EVIDENCE"
  - "需要判断是证据仍有分歧，还是交卷字段缺失或放错层级"
tags: [arbiter, unresolved-evidence, invalidate-if, frozen-order, isolated-replay]
---

# 首选已经排好，为什么仲裁仍报 UNRESOLVED_EVIDENCE？

## 情境

一次隔离复演中，子代理已排好胜平负，写明了推翻首选的条件，未决项也是空数组。仲裁却没有给出正式主次选。复查**实际提交的参数**才发现，条件写进了首选那一项，仲裁在整份证据的顶层找它。

## 排查顺序

1. 先保留首卷和原始回执。检查 `evidence.unresolved` 是否存在且恰为 `[]`。若有真实未决项，保留分歧，不能为通过校验直接清空。
2. 即使数组为空，也要检查 `evidence` 下的四个直属字段。仲裁要求 `public_story`、`pricing_hypothesis`、`alternative`、`invalidate_if` 都是去掉首尾空白后仍有内容的字符串。任一不合格都返回同一个错误码。见 [arbiter.py:35–36](../../../MCP/supodds-mcp/engines/arbiter.py#L35) 和 [arbiter.py:73–75](../../../MCP/supodds-mcp/engines/arbiter.py#L73)。
3. 把两个问题分开写。**什么会推翻首选**写在 `evidence.invalidate_if`。**何时交换第二、第三名**写在 `evidence.cases[order[1]].swap_if`，同处写明 `over` 和 `why_over`。两条条件去掉首尾空白后若相同，会触发另一项检查 `UNRESOLVED_SECONDARY_COMPARISON`。见 [arbiter.py:101–106](../../../MCP/supodds-mcp/engines/arbiter.py#L101)。

## 为什么要分开判断

输入校验先于模型加载。该错误让仲裁直接返回 `unverified`，主次选均为空。此时调整预测权重或修改战法，解决不了字段缺失。见 [arbiter.py:503–516](../../../MCP/supodds-mcp/engines/arbiter.py#L503) 和 [arbiter.py:434–436](../../../MCP/supodds-mcp/engines/arbiter.py#L434)。

## 适用边界

在首次交卷限定的独立复演中，可以用副本定位问题，原卷结论照实保留。报告分开写明冻结排序、输入校验结果和实际仲裁回执。即使首选与赛果相符，校验副本通过也不能补算正式命中。缺采集凭证的回放只作诊断。见 [Worker 可靠性协议:7–11](../../../skills/deep-analysis/references/04-Worker可靠性协议.md#L7)。

## 对照示例

用[合成样本:3–24](../../../MCP/supodds-mcp/tests/arbiter_samples.py#L3)检查胜、平、负的六种排列，每次固定排序、概率和证据原文。

| 只改变一项 | 输入校验结果 |
| --- | --- |
| 把首选失效条件从证据顶层移到首选的 `case` 内，未决项仍为空 | `UNRESOLVED_EVIDENCE` |
| 把同一句话原样移回顶层 | 通过，输入与初始样本完全一致 |
| 从初始样本另取副本，保留顶层条件，加入真实未决项 | `UNRESOLVED_EVIDENCE` |

六种排列均复现上述结果。原场次只在副本上验证了字段位置，未重新提交仲裁。

## 相关资料

- [三端裁决与交接](../../../skills/deep-analysis/references/03-裁决与交接.md#L159)
- [预测策略与代码的职责边界](../architecture-patterns/wiki-probabilistic-first-over-hardcoded-arbiter.md)
