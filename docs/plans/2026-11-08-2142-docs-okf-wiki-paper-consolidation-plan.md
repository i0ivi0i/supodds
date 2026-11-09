---
title: OKF v0.2 Paper Consolidation and Raw Retirement - Plan
type: docs
date: 2026-11-08
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: knowledge-work
---

# OKF v0.2 Paper Consolidation and Raw Retirement - Plan

## Goal Capsule

- **Objective:** 推演工位（`deep-analysis`）与赛后复盘工位（`post-review`）在不依赖 `skills/deep-analysis/wiki/raw/` 目录的情况下，直接从 OKF v0.2 标准卡片（`concepts/01..05.md` 与 `playbooks/01..11.md`）读取全部 19 篇学术论文的定理、公式、实证表结论与带物理页码的英文原句锚点，且知识包 100% 符合 Google OKF v0.2 官方规范。
- **Means:** 将 19 篇学术论文全量消化融合进 `concepts/01..05.md` 与 `playbooks/01..11.md`，将 `sources[].resource` 切换为官方永久学术 URI 并在正文挂接 `[^source_id]` 脚注，解除下游工位与单测对 `raw/` 的路径耦合后删除 `skills/deep-analysis/wiki/raw/` 与根目录冗余的 `SPEC.md`（KTD1, KTD2, KTD3）。
- **Authority hierarchy:** `AGENTS.md` 硬闸门与 H1/H2/H3 > Product Contract (`R1`–`R9`) > Planning Contract (`KTD1`–`KTD5`) > Implementation Units (`U1`–`U6`).
- **Execution profile:** `knowledge-work`（OKF 知识库卡片融合、Skill 规约解耦、契约单测更新与 Graphify 图谱同步）。
- **Stop conditions:** 任何 1 篇论文的核心公式/实证表/原句页码在迁入 `concepts/` 或 `playbooks/` 前不得删除 `raw/`；任何卡片出现具体球队名或 7 位 `matchId` 立即停线（`AGENTS.md` H2）；未经主人明确输入“提交git”绝不执行 `git commit` 或 `git push`（`AGENTS.md` 4.4）。
- **Completion owner:** 当前会话执行代理完成全部单元与验证门禁，并在收尾时交由主人验收。

---

## Product Contract

### Summary

本计划按照 Google Open Knowledge Format (OKF) v0.2 官方规范重构 `skills/deep-analysis/wiki/`。计划将 `wiki/raw/papers/` 下全部 19 篇学术论文（共 536 页精校内容、148 个语义节点）100% 消化融合进 `concepts/01..05.md` 与 `playbooks/01..11.md`，补齐子目录 `index.md` 渐进式披露索引，把所有 `sources[].resource` 升级为官方永久学术 URI（DOI / arXiv / NBER / MPRA / SSRN）并挂接 `[^source_id]` 脚注，切换 `deep-analysis`、`post-review` 与 `test_downstream_contract.py` 的引用路径，最终移除非官方的 `skills/deep-analysis/wiki/raw/` 目录与根目录下的 `SPEC.md` 副本并刷新 `graphify-out/` 图谱。

### Problem Frame

`skills/deep-analysis/wiki/` 目前保留着提炼期遗留的 `raw/` 目录（含 19 篇 `.pdf`、19 篇 `.calibrated.md`、`README.md`、`核对记录.md` 与 `assets/ev_formula.svg`）。当前架构存在三个问题：第一，19 篇论文中有 7 篇评估、校准与行为偏差核心论文（Aiyer 2023、Wheatcroft 2019、Hewamalage 2023、Giacomini & White 2006、Choe & Ramdas 2023、Wilkens 2026、Andrikogiannopoulou 2011）尚未进入 `concepts/`，导致 `post-review` 复盘工位仍硬编码读取 `wiki/raw/papers/`；第二，`concepts/01..04.md` 与 `playbooks/01..11.md` 的 `sources[].resource` 仍指向本地 `../raw/papers/*.calibrated.md`，且缺少正文中绑定物理页码与原句的 `[^source_id]` 脚注；第三，Google OKF v0.2 官方规范不存在 `raw/` 目录，且规定知识包根目录仅允许保留文件 `index.md` 与 `log.md`，本地根目录多出的 `SPEC.md` 违反了 `SPEC.md §3.1` 根目录纯粹性规则。

### Key Decisions

- **KD1. 19 篇论文知识 100% 消化融合进 `concepts/` 与 `playbooks/`，彻底退役 `wiki/raw/`** `(session-settled: user-directed — chosen over keeping wiki/raw/ or creating a third-layer references/ mirror: aligns 100% with Google OKF v0.2 official bundle layout and ensures every paper theorem actively drives deduction and post-review without gathering dust)`. Governs R1, R2, R3, R6, R7.
- **KD2. 新增 `concepts/05-forecast-evaluation-and-bias-audit.md` 承接复盘评估与行为偏差论文** `(session-settled: user-approved — chosen over stuffing evaluation papers into concepts/01..04: preserves clean domain cohesion between pre-match pricing mechanics and post-match calibration/bias auditing)`. Governs R2, R6.
- **KD3. 移除 `wiki/SPEC.md` 本地副本以恢复 OKF §3.1 根目录纯粹性** `(session-settled: user-approved — chosen over leaving SPEC.md at wiki/ root: OKF v0.2 §3.1 treats every non-reserved .md file in the bundle as a concept requiring type frontmatter, and wiki/index.md already links the official specification URL)`. Governs R4, R8.

### Requirements

**一、19 篇论文零遗漏融合与原句页码锚定（Knowledge Completeness）**

- R1. `skills/deep-analysis/wiki/concepts/01..04.md` 必须 100% 吸收各自关联论文的核心定理、完整数学公式、实证表关键结论、适用/失效边界以及带物理页码的英文原句锚点，并将原 `concepts/01` 对 `../raw/assets/ev_formula.svg` 的引用内化为标准 LaTeX 公式块与精算判定表。
- R2. 新建 `skills/deep-analysis/wiki/concepts/05-forecast-evaluation-and-bias-audit.md`，完整吸收 Aiyer (2023)、Wheatcroft (2019)、Dimitriadis (2021)、Hewamalage (2023)、Giacomini & White (2006)、Choe & Ramdas (2023)、Wilkens (2026)、Andrikogiannopoulou (2011) 的核心定理、公式、实证结论与物理页码原句，并内嵌 **19 篇论文执行落点、物理页码、英文原句与十步/复盘映射总表**（原 `raw/papers/README.md` 全部精华）。
- R3. `skills/deep-analysis/wiki/concepts/01..05.md`（5 篇）与 `skills/deep-analysis/wiki/playbooks/01..11.md`（11 篇）的 `sources[].resource` 必须全部切换为官方永久学术 URI（`https://arxiv.org/abs/...`、`https://doi.org/...`、`https://www.nber.org/papers/...`、`https://mpra.ub.uni-muenchen.de/...`、`https://papers.ssrn.com/...`），且正文中每一处定理、公式、实证数据与英文原句引用必须挂接 `[^<source_id>]` Markdown 脚注并在文末定义对应物理页码与原句（遵循 OKF v0.2 §5.1）。

**二、Google OKF v0.2 结构与渐进式披露合规（OKF Structural Conformance）**

- R4. `skills/deep-analysis/wiki/` 知识包根目录只能存在保留文件 `index.md`（仅含 `okf_version: "0.2"` frontmatter，符合 OKF §8 & §12）与 `log.md`（无 frontmatter，纯 `## YYYY-MM-DD` 倒序日志，符合 OKF §9，并将原 `raw/papers/核对记录.md` 的 536/536 页精校审计摘要并入 `log.md`）；移除根目录下的 `SPEC.md`。
- R5. 新建 `skills/deep-analysis/wiki/concepts/index.md` 与 `skills/deep-analysis/wiki/playbooks/index.md` 子目录索引文件（均不带 YAML frontmatter，每项列出相对路径链接与对应概念/战法的 `description`，符合 OKF §8 渐进式披露规范），并在根 `wiki/index.md` 中更新 `concepts/01..05.md` 导航表与“五、19 篇顶刊学术原典内化与 OKF 溯源矩阵”。

**三、下游工位解耦、清理与图谱/单测闭环（Decoupling & Verification）**

- R6. `skills/deep-analysis/SKILL.md`、`skills/post-review/SKILL.md`、`skills/post-review/references/01-论文与庄家复盘.md` 与 `skills/post-review/references/03-巡检与Evo环境.md` 中所有指向 `wiki/raw/` 的路径引用，必须全部切换为指向 `wiki/concepts/01..05.md` 与 `wiki/playbooks/01..11.md`。
- R7. 在 R1–R6 全部完成且校验通过后，彻底删除 `skills/deep-analysis/wiki/raw/` 目录（42 个文件）。
- R8. 更新 `skills/match-scraper/tests/test_downstream_contract.py` 中的 `test_wiki_okf_v02_conformance`，锁死：根目录下仅 `index.md` 与 `log.md`、`wiki/raw` 不存在、子目录 `concepts/index.md` 与 `playbooks/index.md` 无 frontmatter、16 张卡片（5 张 `Concept` + 11 张 `Playbook`）全部携带永久学术 URI 与正文 `[^source_id]` 脚注、19 篇论文标识符 100% 覆盖、全仓零 `raw/` 残留断链。
- R9. 执行 `/graphify . --update`（使用 `gemini-4-argon-medium`）增量更新 `graphify-out/graph.json`、`graph.html`、`GRAPH_REPORT.md`、`manifest.json` 与 `.graphify_labels.json`，消除旧 `wiki/raw/` 冗余 AST 节点并将新内化的 `concepts/01..05.md` 与 `playbooks/01..11.md` 语义节点接入全仓知识图谱。

### Success Criteria

- `skills/deep-analysis/wiki/raw/` 与 `skills/deep-analysis/wiki/SPEC.md` 已不存在，且 `wiki/`、四大 Skill 与 `test_downstream_contract.py` 中对 `raw/papers`、`raw/assets`、`raw/cases` 的引用数为 `0`。
- 全部 19 篇学术论文的作者/编号、永久 URI、核心公式、实证表关键数值与带物理页码的英文原句锚点 100% 存在于 `concepts/01..05.md` 与 `playbooks/01..11.md` 中，并通过 `[^source_id]` 脚注双向可查。
- `python -m unittest discover -s skills/match-scraper/tests -p "test_*.py"` 全部单测 100% 通过。
- `graphify-out/graph.json` 中 `source_file` 含 `wiki/raw/` 的节点数为 `0`，且 `graph.html`（含社区图例）与 `GRAPH_REPORT.md` 同步刷新。

### Scope Boundaries

- **In scope:** `skills/deep-analysis/wiki/` 全目录重构与 19 篇论文内化、`skills/deep-analysis/SKILL.md`、`skills/post-review/SKILL.md`、`skills/post-review/references/01-论文与庄家复盘.md`、`skills/post-review/references/03-巡检与Evo环境.md`、`skills/match-scraper/tests/test_downstream_contract.py`、以及 `graphify-out/` 图谱同步。
- **Out of scope (Non-goals):**
  - 不修改 `match-scraper` 抓取代码、SQLite 七表结构或 `.evoontology/` 语义映射；
  - 不修改外部备份目录 `D:/100-工作/200-交易/足球预测/温故而知新学习资料` 中的原始论文文件；
  - 不新增或开启任何主人已手动关闭的每日定时任务（`10:30` 赛后复盘、`17:00/21:00` 赛前分析）。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **采用“5 张核心概念卡 + 11 张战法卡 + 19 篇论文全量页码原句矩阵”承接全部 19 篇论文** `(session-settled: user-directed — chosen over keeping wiki/raw/ or adding a separate references/ paper folder: satisfies KD1/KD2 and OKF v0.2's preference for enriching primary concepts directly without a raw/ directory)`.
  - `concepts/01-de-vigging-and-oo-epc.md` 承接：Goto (2026) `2604.17194`、Dimitriadis et al. (2021) `PNAS`、Egidi et al. (2018) `1802.08848`、Mandadapu et al. (2024) `2403.16282`、Kaunitz et al. (2017) `1710.02824`、Levitt (2004) `NBER w9422`；
  - `concepts/02-odds-timeseries-dynamics.md` 承接：Winkelmann et al. (2026) `2605.30209`、Macri (2025) `2508.05891`、德甲高频赔率论文 (2025) `2502.04321`、Levitt (2004) `NBER w9422`、Andrikogiannopoulou & Papakonstantinou (2011) `SSRN 1786559`；
  - `concepts/03-asian-handicap-and-euro-mapping.md` 承接：Constantinou (2022) `2103.11231`、Hegarty & Whelan (2023) `MPRA 116925`、Kaunitz et al. (2017) `1710.02824`；
  - `concepts/04-handicap-tier-taxonomy.md` 承接：Feng et al. (2017) `1705.00791`、Levitt (2004) `NBER w9422`、Constantinou (2022) `2103.11231`、Egidi et al. (2018) `1802.08848`、Macri (2025) `2508.05891`；
  - `concepts/05-forecast-evaluation-and-bias-audit.md`（新建）承接：Aiyer et al. (2023) `SSRN 4390596`、Wheatcroft (2019) `JQAS`、Dimitriadis et al. (2021) `PNAS`、Hewamalage et al. (2023) `2203.10716`、Giacomini & White (2006) `Econometrica`、Choe & Ramdas (2023) `2110.00115`、Wilkens (2026) `JSA`、Andrikogiannopoulou & Papakonstantinou (2011) `SSRN 1786559`，并在文末内嵌 **19 篇论文执行落点、物理页码、英文原句与十步/复盘映射总表**。
- KTD2. **遵循 OKF v0.2 §5.1 标准，用外部权威永久 URI + `[^source_id]` 脚注替代本地 `../raw/papers/` 路径**。所有 16 张卡片的 `sources[].resource` 统一填写 `https://arxiv.org/abs/...`、`https://doi.org/...`、`https://www.nber.org/papers/...`、`https://mpra.ub.uni-muenchen.de/...` 或 `https://papers.ssrn.com/...`；正文凡引用某篇论文的公式、实证表或原句，句末必须标注 `[^<source_id>]`，并在卡片底部写出 `[^<source_id>]: <Author (Year)>, <Paper Title>, <Page X>: "<Verbatim English Quote>"`。相应地，`test_downstream_contract.py` 中对 `sources[].resource` 的校验从“检查本地相对路径存在”升级为“校验合法 `https://` 永久学术 URI 且与正文 `[^<source_id>]` 脚注 1:1 闭合”。
- KTD3. **遵循 OKF v0.2 §8 与 §12 的索引规则**。根级 `wiki/index.md` 保持 `okf_version: "0.2"` 单键 frontmatter（OKF §8 & §12 唯一特批）；新建的子目录索引 `wiki/concepts/index.md` 与 `wiki/playbooks/index.md` 严禁包含任何 YAML frontmatter（OKF §8 第 512 行硬性规定），避免被解析器误判为概念文档；移除根目录下的 `wiki/SPEC.md` 副本以通过 `root_md_files == ["index.md", "log.md"]` 门禁。
- KTD4. **先融合、再改指针、后删 `raw/`、最后跑单测与 Graphify 更新的原子顺序**。严格按 `U1 → U2 → U3 → U4 → U5 → U6` 顺序执行，确保在删除 `wiki/raw/` 之前，19 篇论文的全部公式、表格、原句、页码与 536 页精校记录已 100% 落入 `concepts/01..05.md`、`playbooks/01..11.md` 与 `wiki/log.md`。
- KTD5. **复盘工位学术审计直接消费 `concepts/05` 与 `concepts/01..04`**。`skills/post-review/references/01-论文与庄家复盘.md` 中的步骤 1.5（Aiyer 结果偏见隔离）、步骤 2.4（Dimitriadis CORP / Wheatcroft 对数与 Brier 评分 / Choe 序贯比较 / Giacomini 滚动窗口）、步骤 4.4 & 4.6（Hewamalage 防前视泄漏 / Wilkens 样本外滚动验证）统一改为读取 `skills/deep-analysis/wiki/concepts/05-forecast-evaluation-and-bias-audit.md`（及 `01..04.md`），彻底切断对 `wiki/raw/papers/` 与 `.pdf` 的依赖。

### High-Level Technical Design

```mermaid
flowchart TB
  subgraph Raw["待退役脚手架 (wiki/raw/ — 42 files)"]
    P19["19 篇 .calibrated.md + .pdf\n(536 页, 148 个语义节点)"]
    PRM["raw/papers/README.md\n(19 篇落点/页码/原句矩阵)"]
    PAU["raw/papers/核对记录.md\n(536/536 页精校审计)"]
    PSVG["raw/assets/ev_formula.svg"]
  end

  subgraph OKF["Google OKF v0.2 标准知识包 (skills/deep-analysis/wiki/)"]
    IDX["wiki/index.md (okf_version: 0.2)\n+ concepts/index.md & playbooks/index.md (无 frontmatter)"]
    C01_04["concepts/01..04.md\n(内化公式/实证表/页码原句 + [^source_id] 脚注)"]
    C05["concepts/05-forecast-evaluation-and-bias-audit.md\n(7 篇复盘/偏差论文 + 19 篇全量原句页码总表)"]
    PB["playbooks/01..11.md\n(永久学术 URI + [^source_id] 页码原句脚注)"]
    LOG["wiki/log.md\n(并入 536/536 页精校审计与 raw/ 退役记录)"]
  end

  subgraph Consumers["下游工位与守门器"]
    DA["skills/deep-analysis/SKILL.md"]
    PR["skills/post-review/SKILL.md\n& references/01, 03.md"]
    TEST["test_downstream_contract.py\n(零 raw/ + 19 篇覆盖 + 脚注闭合断言)"]
    GRAPH["graphify-out/ (gemini-4-argon-medium 增量同步)"]
  end

  P19 --> C01_04
  P19 --> C05
  P19 --> PB
  PRM --> C05
  PAU --> LOG
  PSVG --> C01_04
  IDX --> C01_04
  IDX --> C05
  IDX --> PB
  C01_04 --> DA
  C05 --> PR
  PB --> DA
  OKF --> TEST
  OKF --> GRAPH
```

### 19 篇论文向 OKF 卡片全量无损映射表（Directional Guidance）

| # | 论文标识 (`source_id`) | 权威永久 URI (`sources[].resource`) | 主概念宿主 | 战法/复盘宿主 | 必须内化的核心公式、实证表与带页码英文原句锚点 |
|---|---|---|---|---|---|
| 1 | `levitt_2004_bookmaker` | `https://www.nber.org/papers/w9422` | `concepts/02`, `concepts/04`, `concepts/01` | `playbooks/02, 05, 07, 11` | 净赔付极小化 $\text{Net Payout}_i = V(O_i w_i - 1)$；Table I–VI（大众热门偏差使庄家在失衡注码下毛利率更高）；p.2, p.20 原句 |
| 2 | `giacomini_2006_cpa` | `https://doi.org/10.1111/j.1468-0262.2006.00718.x` | `concepts/05` | `post-review/references/01` | 条件预测能力检验 Wald 统计量 $T_m$、有限滚动窗口 $m < \infty$ 优于无限扩张窗口；p.1545–1547 原句 |
| 3 | `andrikogiannopoulou_2011_bias` | `https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1786559` | `concepts/05`, `concepts/02` | `playbooks/07` | 个体账户实证：散户对连胜热手外推（Hot-hand fallacy）与连败赌徒谬误（Gambler's fallacy）；Table 1–8；p.11–18 原句 |
| 4 | `feng_2017_dynamic_goals` | `https://arxiv.org/abs/1705.00791` | `concepts/04` | `playbooks/04, 06` | 非齐次泊松强度 $\lambda_i(t)$、75–90 分钟与落后态进球率跃升、Skellam 净胜球分布与大小球几何相容；Table 1–2；p.3–6 原句 |
| 5 | `kaunitz_2017_mispricing` | `https://arxiv.org/abs/1710.02824` | `concepts/01`, `concepts/03` | `playbooks/10` | 多庄共识均值 vs 离群滞后最高赔率（Outlier pricing）、样本外与实盘正收益及封号限额实证；Table 1–4；p.6–9 原句 |
| 6 | `egidi_2018_bayesian_odds` | `https://arxiv.org/abs/1802.08848` | `concepts/01`, `concepts/04` | `playbooks/06` | 层次贝叶斯双泊松将去水庄家概率作为先验锚点（Bookmaker prior）融合攻防速率；Table 1–3；p.3–7 原句 |
| 7 | `wheatcroft_2019_scoring` | `https://doi.org/10.1515/jqas-2018-0092` | `concepts/05` | `post-review/references/01` | 严格恰当评分规则对比：对数得分 $\text{IGN} = -\log_2 p_y$ vs RPS vs Brier，RPS 对极端概率失真不敏感；Table 1–5；p.5–8 原句 |
| 8 | `dimitriadis_2021_corp` | `https://doi.org/10.1073/pnas.2016191118` | `concepts/05`, `concepts/01` | `post-review/references/01` | CORP PAV 保序回归可靠性图与精确三项分解 $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$；p.2–4 原句 |
| 9 | `constantinou_2022_ah` | `https://arxiv.org/abs/2103.11231` | `concepts/03`, `concepts/04` | `playbooks/03, 04, 06, 10` | 14 联赛 39,995 场 AH vs 1X2 效率对比、0.25/0.75 四分盘分裂赔付期望与 7 级公允折算标尺；Table 1–15；p.11–14 原句 |
| 10 | `aiyer_2023_outcome_bias` | `https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4390596` | `concepts/05` | `post-review/references/01` | 结果偏见（Outcome Bias）实证：严禁以事后随机赛果倒推赛前决策质量，必须按赛前信息集正交剥离；Table 1–7；p.2–6 原句 |
| 11 | `choe_2023_eprocess` | `https://arxiv.org/abs/2110.00115` | `concepts/05` | `post-review/references/01` | 基于电子过程（e-processes）与置信序列的随时有效序贯预测器比较，消除可选停止（Optional stopping）假阳性；p.4–8 原句 |
| 12 | `hegarty_whelan_2023_dual` | `https://mpra.ub.uni-muenchen.de/116925/` | `concepts/03`, `concepts/01` | `playbooks/02, 03, 07, 10, 11` | 30 万场 1X2 与亚盘联合实证：收盘盘口有效性与跨市场隐含胜率差剥离去泡沫（De-bubbling）vs 弃守（Liquidation）；Table 1–10；p.8–14 原句 |
| 13 | `hewamalage_2023_pitfalls` | `https://arxiv.org/abs/2203.10716` | `concepts/05` | `post-review/references/01` | 预测评估反模式：严禁前视数据泄漏（Look-ahead bias）、严禁事后挑样本（Cherry-picking）与非恰当指标；Table 1–9；p.12–18 原句 |
| 14 | `mandadapu_2024_ml_odds` | `https://arxiv.org/abs/2403.16282` | `concepts/01` | `playbooks/05, 10` | 庄家赔率隐含概率 $\pi_i = 1/O_i$ 与抽水 $M = \sum (1/O_i) - 1$ 浓缩高维赛前信息，脱离赔率的复杂模型无法击败庄家基准；Table 1–5；p.2–4 原句 |
| 15 | `macri_2025_dynamic` | `https://arxiv.org/abs/2508.05891` | `concepts/02`, `concepts/04` | `playbooks/01, 08, 10` | 动态时间衰减双变量泊松模型：临近开球（$t \to T$）的盘口位移融合高权重首发/内幕信息；Table 1–7；p.4–9 原句 |
| 16 | `bundesliga_2025_odds_info` | `https://arxiv.org/abs/2502.04321` | `concepts/02` | `playbooks/01, 08` | 德甲高频赔率时序分解：区分基本面实质信息冲击（Fundamental shift）与瞬态微观结构噪音（Microstructure noise）；Table 1–4；p.5–9 原句 |
| 17 | `goto_2026_oo_epc` | `https://arxiv.org/abs/2604.17194` | `concepts/01` | `playbooks/05, 09, 10` | OO-EPC 等置信收益去水公式 $\pi_i$ 与 $SE_i = \sqrt{1-\pi_i}$ 非对称扣水，全面击败等比/Shin/幂次去水；Table 1–4；p.3–6 原句 |
| 18 | `wilkens_2026_rolling` | `https://doi.org/10.3233/JSA-240112` | `concepts/05` | `post-review/references/01` | 德甲博彩实证：复杂模型样本内过拟合、样本外亏损，必须坚持奥卡姆剃刀与滚动样本外回测（Rolling out-of-sample validation）；Table 1–11；p.8–14 原句 |
| 19 | `winkelmann_2026_anomaly` | `https://arxiv.org/abs/2605.30209` | `concepts/02` | `playbooks/01, 08, 09` | 状态空间与卡尔曼滤波分离单庄特质性诱盘冲击 $e_{it}$（瞬态假摔）与全市场共同基本面因子 $f_t$（持久位移）；Table 1–3；p.4–8 原句 |

---

## Implementation Units

### U1. 深化 `concepts/01..04.md` 并内化 12 篇盘赔定价与时序论文

- **Goal:** 将 Goto (2026)、Dimitriadis (2021)、Egidi (2018)、Mandadapu (2024)、Kaunitz (2017)、Levitt (2004)、Winkelmann (2026)、Macri (2025)、德甲赔率 (2025)、Andrikogiannopoulou (2011)、Constantinou (2022)、Hegarty & Whelan (2023)、Feng (2017) 在盘赔定价、去水、时序与让球分档维度的全部核心公式、实证表结论与带页码英文原句 100% 融合进 `concepts/01..04.md`，消除对 `raw/assets/ev_formula.svg` 与 `../raw/papers/` 的依赖。
- **Requirements:** R1, R3 (KD1)
- **Dependencies:** None
- **Files:**
  - `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md` (modify)
  - `skills/deep-analysis/wiki/concepts/02-odds-timeseries-dynamics.md` (modify)
  - `skills/deep-analysis/wiki/concepts/03-asian-handicap-and-euro-mapping.md` (modify)
  - `skills/deep-analysis/wiki/concepts/04-handicap-tier-taxonomy.md` (modify)
  - `skills/match-scraper/tests/test_downstream_contract.py` (test)
- **Approach:**
  1. 在 `concepts/01` 中补充 Egidi (2018) 层次贝叶斯庄家先验锚定公式与 Table 1–3 结论、Mandadapu (2024) 隐含概率与抽水基准公式、Kaunitz (2017) 32 家机构共识与离群错价 Table 1–4 实证、Goto (2026) OO-EPC 优化方程与 Table 1–4 评分对比，并将原本引用 `ev_formula.svg` 的期望值判定内化为标准 LaTeX 公式块 $\text{EV}_i = \pi_i^{\text{OO-EPC}} \cdot O_i - 1$。
  2. 在 `concepts/02` 中补充 Winkelmann (2026) 状态空间方程 $y_{it} = \mu_i + \beta_i f_t + e_{it}$ 与 Table 1–3 脉冲/持久分解、Macri (2025) 时间衰减权重公式与临盘 6h 首发信息含量、德甲赔率论文 (2025, `2502.04321`) 基本面位移 vs 微观结构噪音分解、Levitt (2004) Table I–VI 庄家在不平衡账本下利用散户偏见获利的实证数据、Andrikogiannopoulou (2011) 散户追连胜/赌连败断龙的盘口挤压效应。
  3. 在 `concepts/03` 中补充 Constantinou (2022) 39,995 场 14 联赛 AH vs 1X2 RPS/Brier 实证与四分盘（`0.25/0.75`）半赢半退期望公式 $\mathbb{E}[R]$、Hegarty & Whelan (2023) 30 万场初终盘效率回归方程与跨市场去泡沫/弃守定量判据、Kaunitz (2017) 跨庄滞后价差套利边界。
  4. 在 `concepts/04` 中补充 Feng (2017) 非齐次泊松强度 $\lambda_i(t)$ 随领先/平局/落后状态及 75–90 分钟跃升的 Table 1–2 实证数据与 Skellam 净胜球分布公式 $P(D = k) = e^{-(\mu_1+\mu_2)} (\mu_1/\mu_2)^{k/2} I_{|k|}(2\sqrt{\mu_1\mu_2})$。
  5. 将四张概念卡 `sources[].resource` 全部改为 KTD1/KTD2 映射表中的永久学术 URI，并在正文与文末补齐 `[^<source_id>]` 脚注（含物理页码与英文原句）。保留 `concepts/01` 与 `concepts/03` 中已由 `test_captain_sop_and_qrh_wiki_ssot_cohesion` 锁死的全部算子名称与 7 级折算表字面量。
- **Patterns to follow:** `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md` 现有 OKF v0.2 frontmatter 结构与 `skills/deep-analysis/wiki/SPEC.md` §5.1 脚注规范。
- **Test scenarios:**
  - **Happy path:** 读取 `concepts/01..04.md`，验证每张卡片的 `sources[].resource` 均为 `https://` 永久学术 URI，且正文包含 `[^source_id]` 引用与文末 `[^source_id]:` 物理页码英文原句定义。
  - **Edge case:** 验证 `concepts/01` 与 `concepts/03` 中原有 SSOT 锚点（`尖锐标杆`、`【掩护出货算子】`、`Underdog Upset Hedge`、`1.18 ~ 1.25`）一字不差保留。
  - **Failure path:** 搜索 `concepts/01..04.md` 中是否残留 `../raw/` 或 `ev_formula.svg`，预期匹配数为 `0`。
- **Verification:** `concepts/01..04.md` 无任何 `raw/` 引用，且所有声明的 `sources[].id` 在正文与文末均有匹配的 `[^id]` 脚注。

### U2. 新建 `concepts/05-forecast-evaluation-and-bias-audit.md` 并内化 7 篇评估/偏差论文与 19 篇总矩阵

- **Goal:** 创建第 5 张核心概念卡 `concepts/05-forecast-evaluation-and-bias-audit.md`，完整承接复盘评估、概率校准、序贯检验、滚动样本外验证、行为偏差 7 篇论文及原 `raw/papers/README.md` 的 19 篇论文全量执行落点与物理页码原句总表。
- **Requirements:** R2, R3 (KD1, KD2, KTD1, KTD2)
- **Dependencies:** U1
- **Files:**
  - `skills/deep-analysis/wiki/concepts/05-forecast-evaluation-and-bias-audit.md` (create)
  - `skills/match-scraper/tests/test_downstream_contract.py` (test)
- **Approach:**
  1. 按照 OKF v0.2 标准编写 frontmatter（`type: Concept`、`status: stable`、`generated`、`verified`、`usage_window`、8 条 `sources` 永久学术 URI、结构化 `not:` 排除列表）。
  2. 第一节“结果偏见隔离与行为偏差审计”：融合 Aiyer (2023) 结果偏见（Outcome Bias）正交剥离矩阵与 Table 1–7 实证、Andrikogiannopoulou (2011) 热手谬误与赌徒谬误实证（对应 Tversky 小数定律与 Gilovich 热手审计）。
  3. 第二节“严格恰当评分规则与 CORP 可靠性分解”：融合 Wheatcroft (2019) 对数得分（Ignorance Score $\text{IGN} = -\log_2 p_y$）、Brier Score 与 RPS 的数学性质及 Table 1–5 实证对比，以及 Dimitriadis et al. (2021) CORP PAV 保序回归可靠性分解 $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ 与 Mincer-Zarnowitz 校准斜率审计。
  4. 第三节“滚动样本外验证、序贯比较与评估反模式防线”：融合 Giacomini & White (2006) 有限滚动窗口条件预测能力检验（CPA Test $T_m$）、Choe & Ramdas (2023) 随时有效 e-process 与置信序列（消除满 5 场/10 场监控中的可选停止偏误）、Hewamalage et al. (2023) 防前视数据泄漏与防事后挑样本铁律、Wilkens (2026) 奥卡姆剃刀与滚动样本外证伪法则（支撑 5 场样本外 `draft -> stable/deprecated` 门禁）。
  5. 第四节“19 篇顶刊学术原典全量执行落点、物理页码与英文原句总矩阵”：将原 `raw/papers/README.md` 中全部 19 篇论文的精算核心、十步推演/赛后复盘挂载点、物理页码、英文原句锚点与适用/失效边界完整迁入本节，并挂接 19 个 `[^source_id]` 脚注。
- **Patterns to follow:** `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md`
- **Test scenarios:**
  - **Happy path:** 检查 `concepts/05-forecast-evaluation-and-bias-audit.md` 包含全部 19 篇论文的 `sources` 永久 URI 与 `[^source_id]` 脚注定义，且包含 `MCB`、`DSC`、`UNC`、`Outcome Bias`、`e-process`、`Mincer-Zarnowitz` 等核心定理。
  - **Edge case:** 检查全文不包含任何具体球队名或 7 位数字 `matchId`（`AGENTS.md` H2）。
- **Verification:** `concepts/05-forecast-evaluation-and-bias-audit.md` 存在且通过 OKF v0.2 frontmatter 与 19 篇论文锚点完整性校验。

### U3. 升级 `playbooks/01..11.md` 为官方永久学术 URI 与 `[^source_id]` 页码原句脚注

- **Goal:** 将 11 张实战战法卡 `playbooks/01..11.md` 中的 `sources[].resource` 全部从 `../raw/papers/*.calibrated.md` 切换为官方永久学术 URI，并在每张战法卡的“一、做市商精算机理”与“四、反证警戒线”中挂接 `[^source_id]` 脚注与物理页码英文原句锚点。
- **Requirements:** R3 (KD1, KTD1, KTD2)
- **Dependencies:** U1, U2
- **Files:**
  - `skills/deep-analysis/wiki/playbooks/01-head-fake.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/02-reverse-inducement.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/03-price-over-handicap.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/04-tiered-defense-mismatch.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/05-draw-compression-lock.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/06-ou-handicap-divergence.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/07-false-favorite-trap.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/08-late-whipsaw-wash.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/09-crushing-vig-suppression.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/10-multi-book-consensus-collapse.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/11-deep-water-resistance.md` (modify)
- **Approach:**
  1. 逐张更新 `playbooks/01..11.md` 顶部 YAML `sources:` 中的 `resource:` 为对应论文的永久 `https://` URI。
  2. 在每张战法卡正文中引用论文定理处插入 `[^<source_id>]` 脚注标记，并在卡片末尾补齐带物理页码与英文原句的脚注定义（例如 `[^levitt_2004_bookmaker]: Levitt (2004), NBER w9422, p. 2 & p. 20, Table III–V: "bookmakers are more skilled at predicting outcomes than bettors and systematically exploit bettor biases."`）。
  3. 保持每张战法卡原有的 `type: Playbook`、`status: stable`、`generated`、`verified`、`not:` 结构与跨卡片相对路径链接不变，并在涉及赛后复盘边界处按需增加指向 `../concepts/05-forecast-evaluation-and-bias-audit.md` 的链接。
- **Patterns to follow:** `skills/deep-analysis/wiki/SPEC.md` §5.1 Per-claim attribution
- **Test scenarios:**
  - **Happy path:** 遍历 `playbooks/01..11.md`，验证每张卡片 `sources[].resource` 均以 `https://` 开头，且正文与文末均含匹配的 `[^source_id]` 脚注。
  - **Failure path:** 搜索 `playbooks/01..11.md` 中是否残留 `../raw/papers/`，预期匹配数为 `0`。
- **Verification:** 11 张战法卡零 `raw/` 引用，且所有 `sources[].id` 脚注 100% 闭合。

### U4. 规范化 `wiki/index.md`、`wiki/log.md` 与子目录 `index.md` 并清理 `wiki/SPEC.md`

- **Goal:** 按 Google OKF v0.2 §3.1、§8、§9、§12 规范更新 `wiki/index.md` 与 `wiki/log.md`，新建无 frontmatter 的 `concepts/index.md` 与 `playbooks/index.md`，并移除知识包根目录下的冗余文件 `wiki/SPEC.md`。
- **Requirements:** R4, R5 (KD3, KTD3)
- **Dependencies:** U1, U2, U3
- **Files:**
  - `skills/deep-analysis/wiki/index.md` (modify)
  - `skills/deep-analysis/wiki/log.md` (modify)
  - `skills/deep-analysis/wiki/concepts/index.md` (create)
  - `skills/deep-analysis/wiki/playbooks/index.md` (create)
  - `skills/deep-analysis/wiki/SPEC.md` (delete)
- **Approach:**
  1. 更新 `skills/deep-analysis/wiki/index.md`：
     - 保持顶部 `okf_version: "0.2"` 单键 frontmatter 与官方 `SPEC.md` 链接；
     - 在“一、核心概念层 (`wiki/concepts/`)”表格中新增第 5 行 `[concepts/05-forecast-evaluation-and-bias-audit](concepts/05-forecast-evaluation-and-bias-audit.md)`，并链接子目录索引 `[concepts/index.md](concepts/index.md)`；
     - 在“二、11 大做市商经典操盘战法库 (`wiki/playbooks/`)”中链接子目录索引 `[playbooks/index.md](playbooks/index.md)`；
     - 保持“三、盘赔微元特征快速路由表”（9 行）与“四、待验证表”不变；
     - 将“五、19 篇顶刊学术原典库”重构为“五、19 篇顶刊学术原典 OKF 内化与溯源总表”，列出全部 19 篇论文的官方永久学术 URI、核心定理、以及它们在 `concepts/01..05.md` 与 `playbooks/01..11.md` 中的宿主卡片链接，彻底移除所有 `raw/papers/*.calibrated.md` 路径。
  2. 新建 `skills/deep-analysis/wiki/concepts/index.md` 与 `skills/deep-analysis/wiki/playbooks/index.md`：严格按 OKF v0.2 §8 编写（无 YAML frontmatter，使用 `# Heading` + `* [Title](relative-url.md) - description` 列表枚举各自目录下的 5 张概念卡和 11 张战法卡）。
  3. 更新 `skills/deep-analysis/wiki/log.md`：在 `## 2026-11-08` 下追加本次“19 篇顶刊论文（536/536 页精校内容、148 个语义节点）100% 内化融合进 `concepts/01..05.md` 与 `playbooks/01..11.md`、补齐 `concepts/index.md` 与 `playbooks/index.md`、退役 `wiki/raw/` 与根目录 `SPEC.md` 副本”的完整审计记录（保留原 `raw/papers/核对记录.md` 的 19 篇页数核对台账摘要）。
  4. 删除 `skills/deep-analysis/wiki/SPEC.md` 本地副本（恢复 `wiki/` 根目录仅含 `index.md` 与 `log.md` 的 OKF §3.1 合规态）。
- **Patterns to follow:** `skills/deep-analysis/wiki/SPEC.md` §8 Index files & §9 Log files
- **Test scenarios:**
  - **Happy path:** 检查 `wiki/` 根目录下 `.md` 文件列表严格等于 `["index.md", "log.md"]`；检查 `concepts/index.md` 与 `playbooks/index.md` 不以 `---` 开头且链接全部有效。
  - **Failure path:** 检查 `wiki/index.md` 与 `wiki/log.md` 中无任何指向 `raw/` 的 Markdown 链接。
- **Verification:** `wiki/` 根目录与子目录索引 100% 满足 OKF v0.2 §3.1、§8、§9、§12 规范。

### U5. 解耦下游 Skill 对 `wiki/raw/` 的引用并彻底删除 `skills/deep-analysis/wiki/raw/`

- **Goal:** 将 `deep-analysis` 与 `post-review` 中指向 `wiki/raw/` 的全部路径切换为 `wiki/concepts/01..05.md` 与 `wiki/playbooks/01..11.md`，随后物理删除 `skills/deep-analysis/wiki/raw/` 目录。
- **Requirements:** R6, R7 (KD1, KTD4, KTD5)
- **Dependencies:** U1, U2, U3, U4
- **Files:**
  - `skills/deep-analysis/SKILL.md` (modify)
  - `skills/post-review/SKILL.md` (modify)
  - `skills/post-review/references/01-论文与庄家复盘.md` (modify)
  - `skills/post-review/references/03-巡检与Evo环境.md` (modify)
  - `skills/deep-analysis/wiki/raw/` (delete directory tree — 42 files)
- **Approach:**
  1. 修改 `skills/deep-analysis/SKILL.md`：更新目录树，移除 `├── raw/` 行，标注 `concepts/ (01..05.md + index.md)` 与 `playbooks/ (01..11.md + index.md)`。
  2. 修改 `skills/post-review/SKILL.md`：将输入源与引用路径中的 `skills/deep-analysis/wiki/raw/papers/` 替换为 `skills/deep-analysis/wiki/concepts/05-forecast-evaluation-and-bias-audit.md`（及 `concepts/01..04.md`）。
  3. 修改 `skills/post-review/references/01-论文与庄家复盘.md`：将步骤 1.5、2.4、4.4、4.6 及底料说明中指向 `skills/deep-analysis/wiki/raw/papers/` 与 `.pdf`/`.calibrated.md` 的引用，全部更新为直接读取 `skills/deep-analysis/wiki/concepts/05-forecast-evaluation-and-bias-audit.md` 与 `concepts/01..04.md` 中的内化定理、公式、实证表及 `[^source_id]` 页码原句锚点。
  4. 修改 `skills/post-review/references/03-巡检与Evo环境.md`：将步骤 9 中对 `wiki/raw/papers/` 与 `wiki/raw/cases/` 的引用更新为 `wiki/concepts/01..05.md` 与 `wiki/playbooks/01..11.md`。
  5. 确认 U1–U4 全部落盘无误后，删除 `skills/deep-analysis/wiki/raw/` 整个目录。
- **Patterns to follow:** `AGENTS.md` §六 H3 唯一真相源（SSOT）单向指针契约
- **Test scenarios:**
  - **Happy path:** `skills/deep-analysis/wiki/raw` 目录不存在；`post-review` 全部规约文件正常指向 `wiki/concepts/05-forecast-evaluation-and-bias-audit.md`。
  - **Edge case:** 保留 `01-论文与庄家复盘.md` 中由单测锁死的 `Noise`、`Gap-1`、`Gap-2`、`Gap-3`、`Mincer-Zarnowitz`、`stale_after` 全部关键字。
  - **Failure path:** 在 `skills/` 全目录搜索 `wiki/raw` 或 `raw/papers` 或 `raw/assets` 或 `raw/cases`，仅允许在 `test_downstream_contract.py` 的反面断言（`assertFalse((wiki / "raw").exists())`）中出现。
- **Verification:** `test ! -d skills/deep-analysis/wiki/raw` 返回 0，且全仓业务规约零 `raw/` 残留。

### U6. 升级 `test_downstream_contract.py` 守门单测并执行 Graphify 增量图谱同步

- **Goal:** 更新 `skills/match-scraper/tests/test_downstream_contract.py` 以锁死 Google OKF v0.2 无 `raw/` 架构与 19 篇论文全量内化契约，运行全量单元测试，并用 `gemini-4-argon-medium` 增量更新 `graphify-out/` 图谱产物。
- **Requirements:** R8, R9 (KTD2, KTD3, KTD4)
- **Dependencies:** U5
- **Files:**
  - `skills/match-scraper/tests/test_downstream_contract.py` (modify)
  - `graphify-out/graph.json` (modify)
  - `graphify-out/graph.html` (modify)
  - `graphify-out/GRAPH_REPORT.md` (modify)
  - `graphify-out/manifest.json` (modify)
  - `graphify-out/.graphify_labels.json` (modify)
- **Approach:**
  1. 更新 `test_downstream_contract.py` 中的 `test_wiki_okf_v02_conformance`：
     - 断言 `root_md_files == ["index.md", "log.md"]` 且 `not (wiki / "raw").exists()`；
     - 断言 `(wiki / "concepts" / "index.md").exists()` 与 `(wiki / "playbooks" / "index.md").exists()`，且两者均不带 YAML frontmatter（`not text.startswith("---")`）；
     - 断言概念卡与战法卡总数 `len(cp_files) == 16`（5 张 `concepts/01..05.md` + 11 张 `playbooks/01..11.md`）；
     - 断言每张卡片的 `sources[].resource` 均为合法 `https://` 永久学术 URI（包含 `arxiv.org`、`doi.org`、`nber.org`、`mpra.ub.uni-muenchen.de` 或 `papers.ssrn.com`），且每个 `sources[].id` 在正文与文末均有匹配的 `[^<id>]` 与 `[^<id>]:` 脚注；
     - 断言全部 19 篇论文的唯一学术标识（`w9422`、`1468-0262.2006.00718`、`1786559`、`1705.00791`、`1710.02824`、`1802.08848`、`jqas-2018-0092`、`2016191118`、`2103.11231`、`4390596`、`2110.00115`、`116925`、`2203.10716`、`2403.16282`、`2508.05891`、`2502.04321`、`2604.17194`、`JSA-240112`、`2605.30209`）100% 出现在 `concepts/01..05.md` 与 `wiki/index.md` §五中；
     - 断言全仓 Markdown 文件（除 `log.md` 历史退役记录字面说明外）不包含任何指向 `raw/papers`、`raw/assets`、`raw/cases` 的链接。
  2. 运行 `python -m unittest discover -s skills/match-scraper/tests -p "test_*.py" -v` 验证 79 条单测全部通过。
  3. 按 `skills/post-review/references/03-巡检与Evo环境.md` 步骤 8.5 执行 Graphify 增量更新，使用 `gemini-4-argon-medium` 对新增/修改的 `wiki/concepts/01..05.md`、`wiki/playbooks/01..11.md`、`wiki/index.md`、`wiki/log.md` 及 `post-review` 文件抽取最新语义节点与边，清理已删除的 `wiki/raw/` 节点，并重新生成 `graphify-out/graph.html`（保留全部社区图例）与 `GRAPH_REPORT.md`。
- **Execution note:** 先更新并运行 `test_downstream_contract.py` 确认全部契约单测通过，最后执行 Graphify 图谱增量刷新并复跑一次单测。
- **Patterns to follow:** `skills/post-review/references/03-巡检与Evo环境.md` 步骤 8.5
- **Test scenarios:**
  - **Happy path:** `python -m unittest discover -s skills/match-scraper/tests -p "test_*.py" -v` 79 条测试全部 `OK`。
  - **Integration scenario:** 检查 `graphify-out/graph.json` 中不存在 `source_file` 以 `skills/deep-analysis/wiki/raw/` 开头的节点，且新增的 `concepts/05-forecast-evaluation-and-bias-audit.md` 在 `graph.json` 中拥有 AST 与语义节点。
- **Verification:** 单元测试 100% 通过，`graphify-out/` 五大产物（`graph.json`、`graph.html`、`GRAPH_REPORT.md`、`manifest.json`、`.graphify_labels.json`）同步更新完毕。

---

## Verification Contract

> **基线实测记录（Pre-change baseline measured on 2026-11-08）：**
> - `RAW_DIR_EXISTS=1`（当前 `skills/deep-analysis/wiki/raw/` 存在，含 42 个文件）
> - `CONCEPT_05_EXISTS=0`（当前 `concepts/05-forecast-evaluation-and-bias-audit.md` 不存在）
> - `CONCEPTS_INDEX_EXISTS=0`、`PLAYBOOKS_INDEX_EXISTS=0`（当前子目录 `index.md` 不存在）
> - `WIKI_ROOT_SPEC_EXISTS=1`（当前 `wiki/SPEC.md` 存在于根目录，导致 `test_wiki_okf_v02_conformance` 根目录文件检查失败）
> - 业务规约与卡片中 `raw/` 匹配行数 = `54` 行

| Gate ID | Target Units | Exact Command / Predicate | Pre-change Baseline | Post-change Pass Target |
|---|---|---|---|---|
| G1 | U4, U5 | `test ! -d skills/deep-analysis/wiki/raw && test ! -f skills/deep-analysis/wiki/SPEC.md && echo PASS` | Fails (`RAW_DIR_EXISTS=1`, `WIKI_ROOT_SPEC_EXISTS=1`) | Outputs `PASS` (exit code 0) |
| G2 | U2, U4 | `test -f skills/deep-analysis/wiki/concepts/05-forecast-evaluation-and-bias-audit.md && test -f skills/deep-analysis/wiki/concepts/index.md && test -f skills/deep-analysis/wiki/playbooks/index.md && echo PASS` | Fails (`0`, `0`, `0`) | Outputs `PASS` (exit code 0) |
| G3 | U1, U3, U4, U5 | `grep -rn "raw/" skills/deep-analysis/wiki/index.md skills/deep-analysis/wiki/concepts/ skills/deep-analysis/wiki/playbooks/ skills/deep-analysis/SKILL.md skills/post-review/SKILL.md skills/post-review/references/01-论文与庄家复盘.md skills/post-review/references/03-巡检与Evo环境.md \| wc -l` | `54` | `0` |
| G4 | U1, U2, U3, U6 | `python -m unittest discover -s skills/match-scraper/tests -p "test_*.py"` | Fails on `root_md_files` (`SPEC.md` present) and legacy `raw/papers` assertions once `raw/` is removed | `Ran 79 tests ... OK` (exit code 0) |
| G5 | U6 | `python -c "import json; g=json.load(open('graphify-out/graph.json',encoding='utf-8')); raw=[n for n in g['nodes'] if str(n.get('source_file','')).startswith('skills/deep-analysis/wiki/raw/')]; c05=[n for n in g['nodes'] if n.get('source_file')=='skills/deep-analysis/wiki/concepts/05-forecast-evaluation-and-bias-audit.md']; assert len(raw)==0 and len(c05)>0, (len(raw), len(c05)); print('PASS', len(g['nodes']), len(c05))"` | Fails (`len(raw)==748`, `len(c05)==0`) | Outputs `PASS <total_nodes> <c05_nodes>` (exit code 0) |

---

## Definition of Done

- [ ] `U1`–`U6` 全部按依赖顺序执行完毕，无遗留临时文件或半成品。
- [ ] 全部 19 篇学术论文的永久学术 URI、核心公式、实证表结论与带物理页码的英文原句锚点已 100% 内化至 `concepts/01..05.md` 与 `playbooks/01..11.md`，并通过 `[^source_id]` 脚注闭合。
- [ ] `skills/deep-analysis/wiki/raw/` 与 `skills/deep-analysis/wiki/SPEC.md` 已删除，`concepts/index.md` 与 `playbooks/index.md` 已建立。
- [ ] 验证门禁 `G1`、`G2`、`G3`、`G4`、`G5` 全部实测通过并输出真实终端证据。
- [ ] 遵守 Git 红线（`AGENTS.md` 4.4）：保持本地工作区干净修改状态，未获主人“提交git”指令前不执行 `git commit` 或 `git push`。
