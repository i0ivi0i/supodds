---
type: docs
execution: knowledge-work
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
status: completed
created_at: "2026-11-24T16:46:00+08:00"
title: "OKF v0.3 生命周期 × 赛后复盘全自动智慧进化闭环方案"
---

# OKF v0.3 生命周期 × 赛后复盘全自动智慧进化闭环方案

## 1. Product Contract（目标与边界）

- **核心目标**：把「赛前稀疏激活推理（`cards/{matchId}.yaml`）→ 赛后复盘归因（`post-review`）→ OKF v0.3 官方生命周期自愈（`usage_count` / `usage_window` / `verified` / `stale_after` / `status` / `superseded_by`）→ 下轮冲突排序裁决（`okf-consume §5`）」连成单向、可审计、零噪音的闭环，实现 `XGBoost 多树决策 + MLP 分层校准 + OKF 生命周期治理` 的协同进化。
- **不变量与非目标**：
  1. **严守 `okf-generate` Rule 4**：机器复盘绝不伪造 `human:` 签名；仅追加 `process:post-review-okf-audit` 验证事件（`machine-confirmed`），且严格保留既有 `verified[]` 历史。
  2. **真实证据链**：`usage_count` 仅按 `usage_window` 内真实 `cards/*.yaml` 命中累算；未发生真实使用或未复核的卡严禁虚增计数或虚续时效。
  3. **退役可追溯**：`status: deprecated` 概念绝不物理删除，必须保留原定义、`verified` 历史、原因说明及合法 `superseded_by`（以 `/` 开头，遵循 OKF §6.2）。
  4. **评估层静态隔离**：`skills/deep-analysis/wiki/evaluation/` 下的 17 篇学术实证表保持静态原典属性，不硬加人工 `stale_after`。
  5. **体积与 Git 红线**：`skills/deep-analysis/SKILL.md` 严格保持 `< 46,080 B`；未获主人明确指令绝不执行 `git commit` / `git push`。

## 2. Baseline Evidence（现状体检）

- **OKF 概念库全量扫描（共 `36` 篇概念卡，不含 `index.md` / `log.md`）**：
  - `draft=0`、`deprecated=0`、`has_stale_after=0`、`has_human_verified=0`、`has_usage_count=29`（静态旧窗口，未与近期复盘联动）。
  - `validate.py --strict` 显示 `36/36` 均触发 `info I204`（`verified` 早于 `generated.at`，在 `okf-consume §4.1` 语义下等价于 `unverified`）。
- **结构断点**：
  1. `skills/deep-analysis/SKILL.md#L371-L372` 的 `wiki_scan` 缺少胜出树归属字段，`wiki_hits[]` 缺少 `role`、`direction`、`trust_tier` 字段，导致赛后复盘只能纯文本猜测哪棵树支持了哪一端。
  2. `skills/post-review/references/03-巡检与Evo环境.md#L16` 存在已失效的标题锚点 `#工位-3wiki-渐进路由与判断核对`（工位 3 已升级为 `#工位-3wiki-稀疏激活门与-okf-v03-消费核对`），且缺少机器可执行的 4 步 OKF 生命周期自动反哺口径。

## 3. Consumer Field Contract（消费者字段契约 · H3 SSOT）

> 遵循 `AGENTS.md` H3 与 `ce-plan` 下游契约保真要求：保留既有 `card_version: 3` 全部字段名称，仅做向后兼容的最小增量。

| 写入字段（Producer: `SKILL.md` L371–L372） | 枚举 / 格式 | 下游消费者 | 用途与向后兼容口径 |
| :--- | :--- | :--- | :--- |
| `wiki_scan.conflict_winner` | `"primary" \| "residual" \| "none"` | `03-裁决与交接.md`、`post-review/03` | 记录主树与残差树按 OKF §5 对质后的胜出方；旧卡缺失记为 `legacy_untagged` |
| `wiki_scan.conflict_reason`（可选） | 短字符串（`<=60` 字） | `03-裁决与交接.md`、`post-review/01` | 说明胜出依据（`not:` 排除 / 状态优先 / 信任优先 / 时效优先） |
| `wiki_hits[].role` | `"primary" \| "residual" \| "feature"` | `03-裁决与交接.md`、`post-review/03` | 区分主战法树、对立残差树与特征层 |
| `wiki_hits[].direction` | `"主胜" \| "平" \| "客胜" \| "受让不败" \| "让球方" \| "仅降信心"` | `post-review/03`（自动归因） | 赛后直接对照完场比分与让球结算自动判 `tree_hit / tree_miss` |
| `wiki_hits[].trust_tier` | `"human-reviewed" \| "machine-confirmed" \| "unverified"` | `03-裁决与交接.md`、`post-review/03` | 赛前读取时按 `okf-consume §4.1` 如实落盘该卡当前信任等级 |

- **兼容处理**：历史旧卡（缺失上述增量键）在复盘时统一标为 `legacy_untagged`，仅做常规赛果对账，不强行补写或计入自动化树胜率分母。

## 4. Implementation Units（U1–U4）

| 单元 | 目标文件 | 核心修改内容 | 完成标志 |
| :--- | :--- | :--- | :--- |
| **U1 · 决策卡 Schema 最小增量** | `skills/deep-analysis/SKILL.md`（L371–L372）、`skills/deep-analysis/references/03-裁决与交接.md` | 在 `wiki_scan` 增加 `conflict_winner`（及可选 `conflict_reason`）；在 `wiki_hits[]` 注释与交接核验清单补全 `role`、`direction`、`trust_tier` 三键，预计仅增 `~80 B` | `SKILL.md < 46,080 B`；交接清单与 Schema 字段 1:1 一致 |
| **U2 · 复盘 OKF 自动反哺引擎** | `skills/post-review/references/03-巡检与Evo环境.md`（§8.5） | ① 修复 L16 失效锚点；② 新增 `步骤 8.5.1（OKF 生命周期四步自动反哺）`：树胜负归因 → 实证 `usage_count`/`usage_window` 回写 → 追加 `process:post-review-okf-audit` 验证与 21 天 `stale_after` → 达标晋升 `stable` 或 `>=5` 场反例退役为 `status: deprecated` + `superseded_by: "/playbooks/..."` 并写 `wiki/log.md` | 锚点可解析；四步写回逻辑闭环且严守 `Noise` 禁入与 `human:` 禁伪造 |
| **U3 · 11 篇战法卡基线时效激活** | `skills/deep-analysis/wiki/playbooks/*.md`（11 篇）、`skills/deep-analysis/wiki/log.md` | 为活跃 `playbooks/` 的 11 篇稳定战法卡统一补齐初始 21 天绝对复核期 `stale_after: "2026-12-15T00:00:00Z"`（对齐项目 21 天观察周期，保留原 `verified[]` 与未知键，不虚增 `usage_count`）；`evaluation/` 17 篇保持不动；在 `wiki/log.md` 记 1 条更新日志 | `validate.py --strict` `0 errors, 0 warnings`；11 篇均有合法 RFC 3339 `stale_after` |
| **U4 · 静态门禁 + 单场隔离盲测** | 全仓校验与只读验证（不落盘 `data/`） | ① 验 `SKILL.md < 46,080 B`；② 跑 `validate.py --strict skills/deep-analysis/wiki`；③ 验 `git diff --check`、零 H2 泄漏及 `graphify update .`；④ 跑 1 场零剧透隔离盲测，核验 Worker 回执实出 `wiki_scan.conflict_winner` 与带 `role/direction/trust_tier` 的 `wiki_hits[]` | 所有门禁全绿；`git status --short data/` 为空 |

## 5. Risks & Rollback（风险与止损）

1. **过拟合/噪音污染**：单场门柱、红牌等随机方差可能误伤战法树 → `Step 8.5.1` 强制先过 `[随机异常 Noise]` 隔离，仅 `Gap-1/2/3` 同类累计 `>= 3` 次且经 `>= 5` 场样本外 `>= 70%` 才准晋升/改规，严禁单场补丁。
2. **信任虚标风险**：把机器巡检误标成 `human-reviewed` → 强制锁定复盘写入 actor 为 `process:post-review-okf-audit`；只有主人明确书面确认并授权才记录 `human:i0ivi0i`。
3. **体积超限风险**：`SKILL.md` 当前 `45,701 B` → `U1` 仅增量约 `80 B`（预计 `~45,780 B`），仍远低于 `46,080 B` 上限；若意外超限则将示例注释精简归入 `03-裁决与交接.md`（不删实质规则）。
4. **回滚策略**：所有改动均在工作区 Git 受控文件内（不动 `data/` 生产库与 `.evoontology` 版本定义），异常时可按单文件直接 `git checkout` 还原。
