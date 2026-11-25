---
type: refactor
execution: hybrid
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
status: completed
created_at: "2026-11-25T12:15:00+08:00"
title: "合并 journal.md 至单一每日总卷宗 meta.md（SSOT 与区块护栏重构方案）"
---

# 合并 journal.md 至单一每日总卷宗 meta.md（SSOT 与区块护栏重构方案）

## 1. Product Contract（目标、已拍板决策与不变量）

- **核心目标**：消除每日目录下 `meta.md` 与 `journal.md` 的双份功能重叠，将新销售日的赛程抓取、进货状态、推演索引、推荐战报与赛后复盘统一收敛为**唯一真相源 `data/{销售日}/meta.md`**（单场全量契约卡仍独立落盘 `data/{销售日}/cards/{matchId}.yaml`，物理底层仍归 `data/{销售日}/{matchId}.db`）。
- **主人已拍板 3 项决策**：
  1. **新老划断（选项 A）**：自本方案落地起，新销售日只生成与维护单一 `meta.md`（彻底停写 `journal.md`）；历史旧日期（`2026-11-24` 及以前）的 `journal.md` 原封不动，规约保留只读回退兼容。
  2. **唯一文件名**：保留并定名为 `meta.md`。
  3. **上下分栏**：顶部机器区块保留全量赛程与实时比分（`ingest_spider.py` 负责），下方业务区块仅呈现实际推演与复盘场次（主会话单写者负责）。
- **不变量与红线**：
  - **区块防覆写铁律**：`ingest_spider.py`（`--mode schedule`、`--mode scores`、`--sync-status`）只能局部更新 `<!-- SCRAPER:SCHEDULE:START --> ... <!-- SCRAPER:SCHEDULE:END -->` 区块，**绝对不得抹除或篡改下方 AI 写入的 `## 深度分析索引` / `## 推荐` / `## 赛后复盘` / `## 跳过分析`**。
  - **历史只读零污染**：不动任何 `data/2026-11-24` 及更早历史目录，不动 `skills/post-review/references/04-累计战绩与复盘总表.md` 中的历史日期链接。
  - **Gate 3 & Gate 5 红线**：零临时脚本（不落盘 `.py/.ps1/.js/.bat/.sh`）、未获明确“提交 git”绝不执行 `commit` / `push`。

## 2. Baseline Evidence（现状实测基线）

- **实测基线（`2026-11-25 12:14` 磁盘检索实测）**：
  - **生产脚本**：`skills/match-scraper/scripts/ingest_spider.py`（`2` 处 `journal.md` 引用：`L1224`、`L1280–1291` 创建/改写 `journal.md`；`L1270` `_atomic_write_text(meta_path, ...)` 当前全量覆写 `meta.md`；`SCRAPER:SCHEDULE:START` / `SCRAPER:SCHEDULE:END` 当前均为 `0` 处）。
  - **总控与四大 Skill 活规约（共 `10` 个文件、`39` 处 `journal.md` 引用）**：
    - `AGENTS.md`（`6` 处）
    - `skills/match-scraper/SKILL.md`（`3` 处）
    - `skills/deep-analysis/SKILL.md`（`4` 处）、`references/03-裁决与交接.md`（`1` 处）、`references/04-Worker可靠性协议.md`（`4` 处）
    - `skills/recommendation/SKILL.md`（`5` 处）
    - `skills/post-review/SKILL.md`（`8` 处）、`references/01-论文与庄家复盘.md`（`2` 处）、`references/02-报告与记忆.md`（`4` 处）、`references/03-巡检与Evo环境.md`（`2` 处）
  - **历史免动白名单**：`skills/post-review/references/04-累计战绩与复盘总表.md`（`3` 处历史战绩索引）、`data/*` 历史目录、`docs/plans/*`、`skills/deep-analysis/wiki/log.md`（保留原样不改）。

## 3. Unified `meta.md` Block Contract（区块边界与双写隔离契约）

新销售日 `data/{销售日}/meta.md` 采用单文件上下双区架构，机器写者与 AI 写者严格隔离：

```markdown
<!-- SCRAPER:SCHEDULE:START -->
# {销售日} 竞彩足球赛程与【推演源数据】总览 (meta.md)
...元信息...
## 今日全量赛程与【推演源数据】索引表
| 场次编号 | 比赛 ID | 联赛 | 主队 | 客队 | 开球时间 | 状态 | 数据状态 |
...全量赛程行...
<!-- SCRAPER:SCHEDULE:END -->

## 深度分析索引
...（1 行/场链接 cards/{matchId}.yaml）...

## 推荐（...）
...（法定 7 列表 + 2 串 1）...

## 赛后复盘
...（SCORE-PROVENANCE-GATE + 7 列对账表 + 复盘结论）...
```

- **无标记旧 `meta.md` 保护**：若 `ingest_spider.py` 刷新一个尚无 `<!-- SCRAPER:SCHEDULE:END -->` 的已有 `meta.md`，自动匹配首个业务标题 `^## (深度分析索引|深度分析|推荐|赛后复盘|跳过分析)` 并完整保留该标题起至文末的全部内容，随后重新包裹在 `<!-- SCRAPER:SCHEDULE:END -->` 之后，确保历史/过渡文件零丢失。

## 4. Implementation Units（U1–U4）

| 单元 | 目标文件（Owner） | 核心修改内容 | 完成标志 |
| :--- | :--- | :--- | :--- |
| **U1 · 爬虫区块护栏与停写 `journal.md`** | `skills/match-scraper/scripts/ingest_spider.py` | 重构 `_write_schedule_files`（L1215–1291）：用 `<!-- SCRAPER:SCHEDULE:START -->` 与 `<!-- SCRAPER:SCHEDULE:END -->` 包裹赛程区；刷新已有 `meta.md` 时原样保留 `END` 标记之后（或旧业务标题起）的全部业务内容；彻底停写/停建 `journal.md`；返回 `meta_path`（JSON 保留 `"meta_path"` 并设 `"journal_path": null` 以保接口平滑）；同步更新 L1705 `--no-write` 帮助文案；核验 `_update_meta_scores` 与 `--sync-status` 不碰业务区 | `SCRAPER:SCHEDULE:START/END` 各 `>= 1`；零写 `journal.md` 路径 |
| **U2 · 总控与前三大 Skill 规约收敛** | `AGENTS.md`、`match-scraper/SKILL.md`、`deep-analysis/SKILL.md` & `03`/`04`、`recommendation/SKILL.md` | 将当日索引、批占位、`## 推荐` 落盘指向收敛为 `data/{销售日}/meta.md`（目标 `< 40 KB`）；将单写者规范更新为“爬虫仅写 `SCRAPER:SCHEDULE` 区、主会话仅写业务区”；对历史旧日期保留“仅当旧 `meta.md` 无业务段且存在旧 `journal.md` 时只读回退”说明 | 7 份文件无任何“写入 `journal.md`”指令 |
| **U3 · `post-review` 复盘与巡检收敛** | `skills/post-review/SKILL.md`、`references/01`、`02`、`03` | 赛后复盘读写、单写者锁及心跳巡检状态机（`03` L44）统一收敛为单读/单写 `data/{销售日}/meta.md`（只读兼容旧日 `journal.md`），巡检少读一份文件 | 4 份文件无任何“写入 `journal.md`”指令 |
| **U4 · 静态扫雷 + 防覆写实测 + 图谱同步** | 全仓校验与只读沙箱验证 | 执行 G1–G4 全部门禁（含内存/临时目录实测 `_write_schedule_files` 反复刷新不覆盖 Zone 2 且不新建 `journal.md`，测后即删临时目录）并运行 `graphify update .` | G1–G4 全部通过 |

## 5. Verification Gates（可证伪验收门禁）

- **G1 · 代码区块护栏与停写门（基线 `0` → 改后 `>= 2`）**：
  - `Select-String -Path 'skills/match-scraper/scripts/ingest_spider.py' -Pattern 'SCRAPER:SCHEDULE:START|SCRAPER:SCHEDULE:END'` 须命中起止标记各 `>= 1` 次；
  - `Select-String -Path 'skills/match-scraper/scripts/ingest_spider.py' -Pattern 'journal_path\s*=|journal\.md'` 须无写入/创建路径（最多仅保留 `"journal_path": None` 兼容字段或帮助注释）。
- **G2 · 活规约残留扫雷门（10 份活文件）**：
  - `Select-String -Path 'AGENTS.md','skills/match-scraper/SKILL.md','skills/deep-analysis/SKILL.md','skills/deep-analysis/references/*.md','skills/recommendation/SKILL.md','skills/post-review/SKILL.md','skills/post-review/references/01-*.md','skills/post-review/references/02-*.md','skills/post-review/references/03-*.md' -Pattern 'journal\.md'`
  - **通过标准**：所有命中行必须仅属“历史旧日期（`<= 2026-11-24`）只读兼容”白名单；**零处**新增或残留“写入/追加/落盘到 `journal.md`”。
- **G3 · `ingest_spider.py` 编译与区块防覆写实测门**：
  - `python -m py_compile skills/match-scraper/scripts/ingest_spider.py` 通过；
  - 用 `tempfile.TemporaryDirectory()` 原位调用 `_write_schedule_files` 验证：① 首次生成含 `START/END` 标记、不生成 `journal.md`；② 在 `END` 后人工写入 `## 深度分析索引` / `## 推荐` / `## 赛后复盘`，再跑一次 `_write_schedule_files` 刷新赛程后，下方业务区内容**100% 字节级无损保留**且仍无 `journal.md`。
- **G4 · Git 卫生与图谱门**：
  - `git diff --check` 无空白报错；`graphify update .` 成功完成；`git status --short data/` 无新增历史旧目录修改；未执行 `git commit`。

## 6. Risks & Rollback（风险与回滚）

1. **爬虫刷新冲掉推荐/复盘风险** → 通过 `<!-- SCRAPER:SCHEDULE:END -->` 显式哨兵 + 无标记文件业务标题回退保留 + G3 实测三重锁定；此外爬虫仅负责顶部赛程与比分，永不解析或修改下方文本。
2. **历史旧日期只读断链风险** → 保留新老划断只读回退规则，历史 `data/2026-11-24` 及以前目录完全不动，`04-累计战绩与复盘总表.md` 零改动。
3. **回滚策略**：所有改动局限在 `ingest_spider.py` 与受控 Markdown 规约，异常时可按文件直接 `git checkout` 一键还原。
