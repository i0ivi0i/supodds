# Wiki 非表格随机抽检 P1/P2 收尾修复 PLAN

Created: 2026-11-22

## 1. 背景与本次抽检实锤清单

- **前情定位**：按 [随机抽查 Wiki PLAN](2026-11-21-2310-随机抽查wiki-plan.md) 避开此前已抽检的表格与公式片段，从 `features/`、`playbooks/` 与非表格 `evaluation/` 三层另行随机抽取 4 段核心逻辑（`features/lineup-bayesian-dynamics.md` L42–112、`playbooks/crushing-vig-suppression.md` L50–156、`evaluation/rolling-validation-anti-leakage.md` L51–145、`evaluation/nineteen-papers-execution-matrix.md` L135–214），对照桌面 `C:\Users\home\Desktop\raw\papers\` 原件 PDF（及 ODL v2.5.23 缓存）交叉核验，并顺带跑了一遍全库非表格扫雷。
- **核心结论**：抽检 4 段核心数学推导、样本口径、物理页码与原典事实 **0 处 `P0` 硬伤**；但全库仍揪出 **2 类共 6 项 `P1/P2` 隐患**，均属可一轮清零的边界收口问题。
- **唯一真值基准**：桌面 19 份原件 PDF 与同目录 `manifest.sha256`、`docs/specs/OKF-SPEC-v0.3.md`、`AGENTS.md` §5.2 第 7 条（禁一票否决死阈值、必须三端对质）。
- **范围边界**：
  - **改**：仅修改存在下列 `P1/P2` 瑕疵的 `skills/deep-analysis/wiki/` 卡片与 `skills/deep-analysis/wiki/log.md`；修改卡按 `OKF-SPEC-v0.3.md` 刷新 `generated.at` 并保留原 `verified` 历史时间戳。
  - **不改**：不改 `data/`、`.evoontology/`、生产脚本、`skills/deep-analysis/SKILL.md` 与 `wiki/index.md` 中的 H1–H7 胜负计数/日期/`stale_after`；暂不擅自 `git commit / push`（等主人验收后裁决）。

| 等级 | 问题类别 | 实测定位（文件与行号） | 根因与核验依据 |
| :--- | :--- | :--- | :--- |
| **P1** | 战法“一票否决 / 强制落槌”语气漏网 | `playbooks/crushing-vig-suppression.md` L126/L128/L129/L145；`playbooks/false-favorite-trap.md` L113/L114/L120；`playbooks/deep-water-resistance.md` L117/L125；`playbooks/draw-compression-lock.md` L131；`playbooks/price-over-handicap.md` L137 | 上轮仅清零 `100% 服从/免疫`，但战法矩阵与落槌段仍残留「坚决顺应、强制锁、直接覆盖、严禁单挑、刚性狙击、双选必须、立即证伪」等与 `AGENTS.md` §5.2 第 7 条冲突的强硬表述（`false-favorite-trap.md` 在上轮 Batch 3 未改，L113 仍有 `严禁单挑/直接锁定`）。 |
| **P2** | 论文作者拼写错误（原 PDF 实锤错名） | `evaluation/feng-2017-egidi-2018-tables.md:19`（`Feng, Y.`）；`features/lineup-bayesian-dynamics.md:24`、`features/handicap-tier-taxonomy.md:56`、`features/odds-timeseries-dynamics.md:35`、`evaluation/scoring-and-bias-firewall.md:116`（`Francesco Macri Demartino`）；全库 12 个 `source_id` 存在全名与姓前缩写混用 | 原 PDF p.1 实测：`2017_Feng` 第一作者为 **Guanhao Feng**（非 `Feng, Y.`）；`2025_Macri` 第一作者为 **Roberto Macrì-Demartino**（非 `Francesco`）。各卡 `x-authors` 格式也未统一。 |
| **P2** | 同论文 `resource` 链接版本混用 | `evaluation/nineteen-papers-execution-matrix.md:47`（`hewamalage` 挂 `arXiv:2203.10716`，而本机 PDF 仅印 DOI `10.1007/s10618-022-00894-5`）；`choe_2023_eprocess`、`dimitriadis_2021_corp`、`wheatcroft_2019_scoring` 在不同卡中混用 arXiv 与期刊 DOI 或带/不带版本号 | 本地 `2023_Hewamalage` PDF 全文实测无 `2203.10716`，仅见出版版 DOI；同篇论文跨卡应指同一权威永久 URI（优先已验证的出版 DOI 或与本地 PDF 封面一致的 arXiv 版）。 |
| **P2** | 双 `#` 一级标题 | `evaluation/hewamalage-2023-wilkens-2026-tables.md:50,52`；`evaluation/nineteen-papers-execution-matrix.md:135,139` | 历史迁移合并遗留两个顶层 `#` 标题，影响目录解析与结构整洁。 |
| **P2** | 表格未闭合 `**` 加粗 | `evaluation/hegarty-whelan-2023-tables.md:66,115` | 首列 `**Constant（基准 Decile 1）**`、`**.75**` 等行尾或单元格分隔符与星号/Markdown 解析混排导致脚本检出奇数个 `**` 或渲染歧义，需逐行核查补全/规范空格。 |
| **P2** | 旧数字前缀链接显示名残留 | 全库 36 张卡共 **90 处** `[01-de-vigging-and-oo-epc](...)` 类旧数字前缀链接显示名 | 链接目标已迁为新扁平路径、实际 0 断链，但外显锚文本仍挂旧编号，影响 `deep-analysis` 读卡直观性（只改 `[显示名]`，**绝不改动链接目标与 `log.md` 历史条目**）。 |

---

## 2. 分批修复路线（严控 ≤ 2 Subagent 并发）

> **执行分工**：由主窗口统一派单与终验（不一次并发超过 **2 个** `kedaya/gpt-6.1-sol` 子代理）；所有修改严守 `AGENTS.md` §5–§6（仅收口语气、元数据、标题与排版，**绝不删改实证数字、公式与原有边界条件**）。

### Batch 1：P1 战法语气与三端对质口径收口（1 个 Subagent）

- **目标文件（5 张）**：
  - `skills/deep-analysis/wiki/playbooks/crushing-vig-suppression.md`
  - `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`
  - `skills/deep-analysis/wiki/playbooks/deep-water-resistance.md`
  - `skills/deep-analysis/wiki/playbooks/draw-compression-lock.md`
  - `skills/deep-analysis/wiki/playbooks/price-over-handicap.md`
- **具体动作**：
  1. 将「坚决顺应、强制锁、直接覆盖、严禁单挑、直接锁定、刚性狙击、双选必须」替换为条件性、三端对质措辞（例如「作为优选方向并经三端对质确认」「列为首选/次选候选并保留竞争解释」）；
  2. 将各卡 `反证警戒线` 中的「立即证伪」统一改为「触发反证复核，改按竞争解释/替代分支处理」（不设单一指标一票否决）；
  3. 对这 5 张实际修改的战法卡刷新 `generated.at`（UTC ISO-8601 `Z`），保留原 `verified` 历史时间戳。

### Batch 2：P2 作者名、URI、双 H1、加粗语法与旧链接显示名统一清理（1 个 Subagent，可与 Batch 1 并发）

- **目标范围**：
  1. **作者名全库纠偏**：对照 19 份 PDF 第 1 页，将 `feng_2017_goals` 的 `Feng, Y.` 修正为 `Guanhao Feng, Nicholas G. Polson & Jianeng Xu`（或统一使用全库同一标准格式）；将 `macri_2025_dynamic` 的 `Francesco Macri Demartino` 修正为 `Roberto Macrì-Demartino, Leonardo Egidi & Nicola Torelli`，并统一 19 篇论文在 `sources[].x-authors` 的拼写；
  2. **同源 `resource` 权威 URI 统一**：
     - `hewamalage_2023_pitfalls` 统一为 `https://doi.org/10.1007/s10618-022-00894-5`（与本地 PDF p.1 一致）；
     - `wheatcroft_2019_scoring`、`dimitriadis_2021_corp`、`choe_2023_eprocess` 各自在全库统一为同一权威永久 URI（优先经确认可对应本地 PDF 的 DOI 或 arXiv 标准链接）；
  3. **结构与排版清理**：
     - 将 `evaluation/hewamalage-2023-wilkens-2026-tables.md`（L50/L52）与 `evaluation/nineteen-papers-execution-matrix.md`（L135/L139）的冗余首个 `#` 一级标题合并为唯一 `#` 标题，次级结构降为 `##`；
     - 核查并修复 `evaluation/hegarty-whelan-2023-tables.md:66,115`（及全库表格）中 `**` 与 LaTeX 星号 `$0.8374^{***}$` 或换行导致的加粗配对异常；
     - 全库批量清理 90 处 `[01-...]` 旧数字前缀显示名（统一替换为对应新文件名 slug 或清晰中文概念/战法名，**不改目标路径、不碰 `wiki/log.md` 历史条目**）；
  4. 对本批修改的所有正文卡刷新 `generated.at`，保留原 `verified` 历史时间戳，单卡体积控制在 `< 46,080 B`。

---

## 3. 主窗口验收与收尾清单

1. **零残留扫描**：
   - 全库检索 `坚决顺应|强制锁|直接覆盖|严禁单挑|刚性狙击|双选必须|立即证伪|Feng, Y\.|Francesco Macri` → **0 命中**；
   - 全库检查同 `source_id` 跨卡 `resource` 与 `x-authors` → **1 组 1 对 1 完全一致**；
   - 检查全库 36 张正文卡 H1 数量（每卡严格 `= 1`）、表格 `**` 配对与 90 处旧数字前缀显示名（`0` 残留）。
2. **OKF v0.3 与互链终验**：
   - 实测 `C:\Users\home\.codex\skills\okf-generate\scripts\validate.py skills/deep-analysis/wiki --strict` → **41 files checked: 0 errors, 0 warnings**；
   - 实测 `okf-consume/scripts/scan.py`、内部 Markdown 链接与锚点 **0 断链**、25 处英文引文 **100% 命中原 PDF**、`git diff --check` 通过；
   - 在 `skills/deep-analysis/wiki/log.md` 追加本轮抽检+收尾修复实录；确认 `data/`、`.evoontology/` 与生产代码零改动。
3. **最终交付**：向主人汇报验证结果，由主人拍板是否 `git commit & push` 及按官方 `graphify extract .` 增量刷新图谱。
