---
title: "Wiki XGBoost Three-Layer & OKF v0.2 Pure-Markdown Refactor - Plan"
type: refactor
date: 2026-11-16
topic: refactor-wiki-okf-xgboost-3layer
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: knowledge-work
---

## Goal Capsule

**Objective:** Reorganize `skills/deep-analysis/wiki/` into a pure Markdown, SQL/MCP-free three-layer XGBoost domain armory that complies strictly with Open Knowledge Format (OKF) v0.2, eliminating file collisions, dual-maintenance execution drift, and stale trust metadata so agents and operators retrieve exact pricing and playbook cards without ambiguity.
**Means:** Remove `computations/` SQL/MCP files and inline MCP/Query leakage from the wiki back to execution skills, restructure all `42` remaining `.md` files into `features/`, `playbooks/`, and `evaluation/` (housing nested `evaluation/evidence/`), strip fragile `01..12` ordinal prefixes, downgrade stale `human:i0ivi0i` review flags on edited/re-linked cards to `machine-confirmed`, and atomically migrate active cross-repo callers and `graphify-out/`.
**Product Authority:** Owner-confirmed architectural scope during brainstorm (`zero business code`, `pure Markdown wiki`, `zero SQL/MCP inside wiki`, `3-layer XGBoost topology`, `no new academic papers`), preserving `AGENTS.md` SSOT boundaries.
**Execution Profile:** `knowledge-work` (structured OKF v0.2 knowledge bundle migration, cross-repo pointer synchronization, and Graphify incremental sync; zero Python/SQL/runtime code modifications).
**Stop Conditions:** Halt execution immediately if any target card exceeds `46,080` bytes after rewrite, any academic formula/table/footnote is dropped, any Stage 2 SQL/1129 execution instruction is lost from `skills/deep-analysis/`, or any file under `data/*/` is modified.
**Open Blockers:** None.

---

## Product Contract

### Summary

本次重构旨在把 `skills/deep-analysis/wiki/` 从“混入 SQL/MCP 执行细节且带有数字前缀冲突的扁平概念堆”，改造为**纯 Markdown、无业务代码、无底层执行语句、严格对齐 OKF v0.2 规范的三层 XGBoost 结构化博弈武器库**。整个知识库只保留领域因果、盘口特征、残差战术树与校准审计标准，彻底剥离 `computations/` 并交还给操作流 Skill，同时以语义命名和目录分层消除检索幻觉与维护双写。

### Problem Frame

当前 `skills/deep-analysis/wiki/`（共 `43` 个 `.md` 文件）存在四类影响检索精度与系统整洁度的结构性问题：

- **职责污染与双写漂移**：`skills/deep-analysis/wiki/computations/`（`index.md` 与 `q1-to-q6-sanctioned-queries.md`）把 `evo-semantic/execute_ontology_query` 与 6 条 SQL 模板混入纯领域知识库，与 `skills/deep-analysis/SKILL.md` 及 `skills/deep-analysis/references/01-看数与物理基准.md` 形成双头维护，违背单一真相源（SSOT）。
- **扁平数字排序与文件名冲突**：当前 `concepts/` 混合了前置输入特征与后置校准评估（`01..12`），`playbooks/` 依赖 `01..11` 序号前缀，且 `concepts/evidence/` 存在双重 `03-`、缺失 `04-`、双重 `05-` 命名冲突，既削弱语义定位，也容易在目录扩容时重演错号。
- **OKF v0.2 信任元数据陈旧与规范边界模糊**：仓库内至少 `18` 张卡片（`concepts/` 下 `01, 02, 04, 08, 09, 10, 11` 共 `7` 张与 `playbooks/` 全部 `11` 张）的 `verified`（`human:i0ivi0i`）时间戳早于 `generated.at`（`2026-11-15T09:31:33Z`）；`skills/deep-analysis/wiki/index.md` 第 9 行亦仍引用已不打算落盘的 §10 计算绑定规则。
- **跨仓引用分散但历史不可篡改**：全仓已有 `80` 处活跃指针指向旧路径（横跨 `AGENTS.md`、`README.md`、`skills/deep-analysis/`、`skills/post-review/`），同时 `data/*/` 历史比赛复盘快照属于不可变审计存证，不能随目录迁移一并改写。

### Key Decisions

- **零业务代码映射 XGBoost 模块化架构** *(session-settled: user-approved — chosen over adding Python XGBoost model training/prediction scripts: preserve AGENTS.md zero-business-code discipline while adopting XGBoost's structural separation of priors, residual trees, and out-of-sample evaluation)* — Governs R1, R3, R8.
- **Wiki 纯 Markdown 化并彻底移除 SQL/MCP** *(session-settled: user-directed — chosen over keeping or slimming wiki/computations/: per OKF SPEC §11, Attested Computation §10 is optional, so pure domain bundles stay free of SQL and MCP wiring while skills/deep-analysis/SKILL.md and references/01 remain sole owners of query execution)* — Governs R1, R2, R6.
- **极简三层 XGBoost 根目录拓扑** *(session-settled: user-approved — chosen over five-layer top directory or flat concepts/: merge model scoring/calibration and empirical paper tables under evaluation/ + evaluation/evidence/ alongside features/ and playbooks/)* — Governs R3, R4, R6.
- **全量语义命名与子索引无 Frontmatter** *(session-settled: user-approved — chosen over retaining 01..12 ordinal prefixes: eliminate number-collision bugs by naming cards semantically and keeping every directory index.md free of YAML frontmatter per OKF §8)* — Governs R4, R5.
- **不引入新学术论文与新指标** *(session-settled: user-directed — chosen over simultaneously adding Hubacek 2019, new base_margin theory, or RPS metrics: lock structural migration and link integrity first without altering domain predictions)* — Governs R8.
- **诚实回退审阅状态并保留相对路径** *(session-settled: user-approved — chosen over backdating human verification timestamps or forcing absolute URLs: modified or re-linked cards honestly revert to machine-confirmed per OKF §5.3 until owner sign-off, and cards keep standard relative `../` Markdown links for both OKF compatibility and GitHub/IDE clickability)* — Governs R5, R7.
- **活跃引用原子迁移与历史快照冻结** *(session-settled: user-approved — chosen over rewriting sealed match histories: update all active callers, docs, and graphify-out/ in one migration pass while leaving data/*/ strictly untouched)* — Governs R6, R7, R9, R10.

### Requirements

#### Pure Domain Armory & Boundary Isolation

R1. `skills/deep-analysis/wiki/` 必须 100% 保持纯 `.md` 文档资产；严禁在 `wiki/` 内存放任何 `.py`、`.sql`、`.ps1`、`.sh`、`.json`、数据库脚本或执行型 `references/` 目录。
R2. 完全删除 `skills/deep-analysis/wiki/computations/`（含 `computations/index.md` 与 `computations/q1-to-q6-sanctioned-queries.md`）；Phase 2 推演所需的 `evo-semantic/execute_ontology_query` 检索指令、6 条 SQL 口径与 `1129` 剪刀差触发阈值继续由 `skills/deep-analysis/SKILL.md` 与 `skills/deep-analysis/references/01-看数与物理基准.md` 独占维护，Phase 1 落库继续由 `data/pipeline.md` 约束，禁止把 SQL 模板或 MCP 工具签名回写进 `wiki/` 任意文件。

#### Three-Layer XGBoost Topology & OKF v0.2 Compliance

R3. `skills/deep-analysis/wiki/` 根目录仅保留根入口 `index.md`、变更日志 `log.md` 以及严格对应 XGBoost 模块职责的 `3` 个顶层语义子目录（全库收敛为 `42` 个 `.md` 文件）：
- `features/`（`1` 份 `index.md` + `8` 张特性卡片）：承载全局先验 `base_margin` 与去水/时序/欧亚映射/盘型分类/庄家微观行为/共识离散/动态进球/贝叶斯阵容输入特征。
- `playbooks/`（`1` 份 `index.md` + `11` 张战术卡片）：承载正交残差博弈树，并在 `playbooks/index.md` 与根 `wiki/index.md` 中按【微观结构与洗盘 / 让球与大小球背离 / 多家共识与抽水压制】三大簇组织索引。
- `evaluation/`（`1` 份 `index.md` + `4` 张评估卡片）及其二级子目录 `evaluation/evidence/`（`1` 份 `index.md` + `13` 份实证论文数据卡）：承载预测评分、防偏差防火墙、CORP 校准、区间漂移监测与滚动反泄漏验证及其底层论文证据。
R4. 彻底移除 `features/`、`playbooks/` 与 `evaluation/evidence/` 下所有 `01..12` 数字序号前缀，解决当前 `evidence/` 中 `03-` 重复、`04-` 缺失与 `05-` 重复问题：`concepts/` 中的 `12` 张卡片严格按既定语义映射迁入 `features/` 与 `evaluation/`（见下表）；`playbooks/` `11` 张卡片剥离 `01..11` 前缀，命名为 `head-fake.md`、`reverse-inducement.md`、`price-over-handicap.md`、`tiered-defense-mismatch.md`、`draw-compression-lock.md`、`ou-handicap-divergence.md`、`false-favorite-trap.md`、`late-whipsaw-wash.md`、`crushing-vig-suppression.md`、`multi-book-consensus-collapse.md`、`deep-water-resistance.md`；`evaluation/evidence/` `13` 张卡片采用无冲突作者-年份/主题语义短名（如 `nineteen-papers-execution-matrix.md`、`goto-<year>-tables.md` 等）。

| 原路径（`skills/deep-analysis/wiki/concepts/`） | 目标图层 | 目标文件名（语义无前缀） |
| :--- | :--- | :--- |
| `01-de-vigging-and-oo-epc.md` | `features/` | `de-vigging-oo-epc.md` |
| `02-odds-timeseries-dynamics.md` | `features/` | `odds-timeseries-dynamics.md` |
| `03-asian-handicap-and-euro-mapping.md` | `features/` | `asian-handicap-euro-mapping.md` |
| `04-handicap-tier-taxonomy.md` | `features/` | `handicap-tier-taxonomy.md` |
| `06-bookmaker-industrial-organization-and-bettor-biases.md` | `features/` | `bookmaker-io-and-biases.md` |
| `07-multi-bookmaker-consensus-and-mispricing-arbitrage.md` | `features/` | `consensus-and-mispricing-arbitrage.md` |
| `08-dynamic-goal-processes-and-skellam-coupling.md` | `features/` | `goal-processes-skellam.md` |
| `09-bayesian-time-weighted-lineup-dynamics.md` | `features/` | `lineup-bayesian-dynamics.md` |
| `05-forecast-evaluation-and-bias-audit.md` | `evaluation/` | `scoring-and-bias-firewall.md` |
| `10-corp-isotonic-reliability-and-mcb-dsc-unc.md` | `evaluation/` | `corp-calibration-decomposition.md` |
| `11-conditional-predictive-ability-and-e-processes.md` | `evaluation/` | `regime-drift-cpa-eprocess.md` |
| `12-forecast-evaluation-pitfalls-and-rolling-validation.md` | `evaluation/` | `rolling-validation-anti-leakage.md` |

R5. 严格执行 OKF v0.2（对照 `docs/specs/OKF-SPEC-v0.2.md`）结构约束：
- 仅根 `skills/deep-analysis/wiki/index.md` 持有顶层索引元数据（`okf_version: "0.2"`），且改写其第 9 行与导航正文，移除对 §10 `computations/` 的强绑定叙述。
- 子目录导航 `features/index.md`、`playbooks/index.md`、`evaluation/index.md` 与 `evaluation/evidence/index.md` 均不得包含 YAML frontmatter。
- 每张正文知识卡必须具备合法 `type` 字段；因路径迁移与互链重构触发正文或 YAML 更新的卡片（含原 `18` 张审阅时间戳早于 `generated.at` `2026-11-15T09:31:33Z` 的卡片），如未逐卡获主人当面签字，必须如实将审阅信任态回退为 `machine-confirmed` 并更新 `generated.at`，禁止倒填或伪造 `human:i0ivi0i` 时间戳；卡片内全部互链、溯源脚注（`[src: ...]`）与相对 `../` Markdown 链接必须同步更新并通过零断链核验，单文件体积保持单次 `46,080` 字节可完整读取上限内。

```mermaid
flowchart TB
  subgraph Exec["Execution Skills (SQL & MCP Owners)"]
    DA["skills/deep-analysis/SKILL.md & references/01"]
    PL["data/pipeline.md (Stage 1 ETLX)"]
    PR["skills/post-review/SKILL.md"]
  end

  subgraph Wiki["skills/deep-analysis/wiki/ (42 Pure .md Files · OKF v0.2)"]
    Root["index.md & log.md"]
    F["features/ (base_margin + 8 Feature Cards)"]
    P["playbooks/ (11 Orthogonal Residual Booster Trees)"]
    E["evaluation/ (4 Scoring & Calibration Cards)"]
    EV["evaluation/evidence/ (13 Empirical Table Cards)"]
  end

  DA -->|"Reads domain cards (no wiki SQL)"| Root
  PR -->|"Audits & updates log/cards"| Root
  Root --> F
  Root --> P
  Root --> E
  E --> EV
  DA -.->|"Runs evo-semantic SQL Q1-Q6 directly"| PL
```

#### Cross-Repo Integration, Graphify & Freeze Guards

R6. 原子级同步迁移全仓全部活跃跨文档引用，迁移后活跃引用中不得残留 `wiki/concepts/`、`wiki/computations/` 或任何旧数字前缀路径：
- `AGENTS.md` 与 `README.md` 中的知识库目录总览与概念/战术索引路径。
- `skills/deep-analysis/SKILL.md`、`skills/deep-analysis/references/02-三盘定价.md` 与 `skills/deep-analysis/references/03-裁决与交接.md`（其中 `SKILL.md` 清除 `computations/` 指向并完整保留 `1129` 剪刀差规则正文）。
- `skills/post-review/SKILL.md` 及其 `references/01-论文与庄家复盘.md`、`02-报告与记忆.md`、`03-巡检与Evo环境.md`、`04-累计战绩与复盘总表.md` 中的旧 `wiki/` 路径；`skills/recommendation/SKILL.md` 的占位示例 `playbooks/demo.md` 已无数字前缀且保留不变。
R7. 在 `skills/deep-analysis/wiki/log.md` 追加本次三层 XGBoost 重构与 `computations/` 剥离的完整迁移流水与新旧路径对照摘要。
R8. 严格维持内容与代码冻结边界：禁止在本次重构中新增 Hubáček (2019)、`base_margin` 理论扩展、RPS 指标或任何 `.py` 预测脚本；仅改动文件归属、文件名、目录索引、相对互链、YAML 诚实审阅状态与跨仓指针。
R9. 历史不可变审计保护：严禁修改 `data/*/` 目录下任何既往销售日的 `journal.md`、`meta.md`、`*.db` 或已封存 `cards/*.yaml` 契约卡中的历史路径文本。
R10. 知识库目录迁移与活跃调用点更新完成后，按 `skills/post-review/` 收尾规约执行 `graphify-out/` 增量同步，清理失效旧路径图谱节点并重新锚定 `features/`、`playbooks/` 与 `evaluation/` 因果边。

### Acceptance Examples

AE1. **执行边界隔离校验**：`skills/deep-analysis/wiki/` 全目录递归扫描仅包含 `42` 个 `.md` 文件且不存在 `computations/` 子目录；主会话与 `Stage 2` 推演仍可从 `skills/deep-analysis/SKILL.md` 与 `skills/deep-analysis/references/01-看数与物理基准.md` 完整获取 Query `#1..#6` 与 `1129` 剪刀差规则。
AE2. **OKF 诚实信任态校验**：对所有被移动、重命名或修改正文互链的卡片执行检查时，若未经主人逐卡复核签字，其 YAML 中不再保留早于 `generated.at` 的旧 `human:i0ivi0i` 审核声明，而诚实标为 `machine-confirmed`；全部 4 个子目录 `index.md` 第 1 行均无 `---` frontmatter。
AE3. **零断链与无序碰撞校验**：`evaluation/evidence/` 下 `13` 份实证卡文件名全部采用作者/主题语义短名且无重复序号前缀；全仓活跃目录（排除 `data/*/`、`docs/plans/`、`docs/specs/OKF-SPEC-v0.2.md` 示例）检索 `wiki/concepts/`、`wiki/computations/` 或旧 `playbooks/0`..`11` 路径时命中数为 `0`。
AE4. **历史快照零污染校验**：迁移完成后校验 `data/*/` 下既有的 `journal.md` 与 `cards/*.yaml` 均无未授权写入，`graphify-out/` 查询新节点 `features/`、`playbooks/`、`evaluation/` 可正常解析邻接关系且无孤儿旧路径节点。

### Scope Boundaries

**In Scope:**
- 删除 `skills/deep-analysis/wiki/computations/` 下 `2` 个文件并清除根 `wiki/index.md` 对 §10 SQL/MCP 的引用。
- 重组 `skills/deep-analysis/wiki/` 为 `features/`（`9` 份）、`playbooks/`（`12` 份）、`evaluation/`（`5` 份）与 `evaluation/evidence/`（`14` 份），连同根 `index.md` 与 `log.md` 共 `42` 个纯 `.md` 文件。
- 剥离全部内容卡与实证卡的 `01..12` 数字前缀并重塑相对互链、YAML 诚实状态、溯源脚注及 `wiki/log.md`。
- 原子迁移 `AGENTS.md`、`README.md`、`skills/deep-analysis/` 与 `skills/post-review/` 中全部活跃旧路径，并同步更新 `graphify-out/`。

**Out of Scope:**
- 在仓库内编写、训练或运行任何 XGBoost `.py` 模型脚本或变更 `sports-math` / `ETLX` 代码逻辑。
- 新增 Hubáček (2019)、`base_margin` 公式正文、RPS 指标或任意尚未录入知识库的新学术论文摘要。
- 修改或重写 `data/*/` 下任何历史比赛复盘 `journal.md`、`.db` 或 `cards/*.yaml` 存证。
- 修改 `docs/specs/OKF-SPEC-v0.2.md` 原文或 `skills/recommendation/SKILL.md` 的虚拟演示占位 `playbooks/demo.md`。
- 执行 `git commit`、`git push` 或建立临时 Git 分支（未获主人明确指令不触碰 Git 写入）。

### Success Criteria

- `skills/deep-analysis/wiki/` 仅存在 `index.md`、`log.md` 与 `features/`、`playbooks/`、`evaluation/`（含 `evaluation/evidence/`）共 `42` 个纯 `.md` 文件，无 `computations/`、无非 Markdown 文件、无任何超过 `46,080` 字节的单文件。
- 所有 `4` 个子目录 `index.md` 无 YAML frontmatter，根 `wiki/index.md` 携带 `okf_version: "0.2"` 且无 §10 执行依赖陈述。
- 每张知识卡相对 Markdown 链接、YAML 字段与正文 `[src: ...]` 脚注可完整解析，且不存在 `verified.at < generated.at` 的虚假人工信任背书。
- 全仓活跃文件（`AGENTS.md`、`README.md`、`skills/`）零残留 `wiki/concepts/`、`wiki/computations/` 或数字前缀 `playbooks/01..11` 引用，`Stage 2` Query `#1..#6` 执行链路完好无损。
- `data/*/` 历史快照零变更，`graphify-out/` 增量重建完成且旧路径节点清理干净。

### Dependencies / Assumptions

- 本仓 `docs/specs/OKF-SPEC-v0.2.md` 维持当前 OKF v0.2 规约权威口径（`type` 唯一必填，§10 可选，子索引无 frontmatter）。
- `skills/deep-analysis/SKILL.md` 与 `skills/deep-analysis/references/01-看数与物理基准.md` 继续保有完整 Query `#1..#6`、`devig_oo_epc_batch` 与 `1129` 剪刀差执行口径，无需 `computations/` 兜底。
- `.graphifyignore` 与 `.gitignore` 不含硬编码旧子目录排除规则，可平滑配合 `graphify-out/` 增量重索引。

### Outstanding Questions

#### Resolve Before Planning

None.

#### Deferred to Planning

- 在 `ce-plan` 生成逐文件迁移映射时，逐一核读 `concepts/evidence/` `13` 份文件现有正文与来源元数据，锁定各作者论文精确出版年份后缀，确保新文件名零推测、零冲突。
- 在 `ce-plan` 实施阶段核验当前工作区 `graphify-out/` 增量更新与旧节点清理的具体 CLI/MCP 调用参数，防止残留悬空边。

### Sources / Research

- `docs/specs/OKF-SPEC-v0.2.md` — 核对 OKF v0.2 必填字段（`type`）、§5.3 信任状态回退语义、§8 子目录 `index.md` 禁 YAML frontmatter 规则及 §10 可选性。
- `skills/deep-analysis/wiki/index.md` 与 `skills/deep-analysis/wiki/computations/q1-to-q6-sanctioned-queries.md` — 核实第 9 行 §10 遗留声明及 `computations/` 对 `skills/deep-analysis/SKILL.md` SQL/MCP 规范的重复拷贝。
- `skills/deep-analysis/SKILL.md`、`skills/deep-analysis/references/01-看数与物理基准.md`、`02-三盘定价.md`、`03-裁决与交接.md` — 盘点执行边界与活跃路径调用行号。
- `skills/post-review/SKILL.md`、`skills/post-review/references/01-论文与庄家复盘.md`、`02-报告与记忆.md`、`03-巡检与Evo环境.md`、`04-累计战绩与复盘总表.md`、`AGENTS.md`、`README.md`、`data/pipeline.md` — 盘点全部 `80` 处活跃指针与 Stage 1 `ETLX` / Stage 2 `evo-semantic` 读写隔离界限。
- 外部文献与官方规范对照（`GoogleCloudPlatform/open-knowledge-format` 与足球赔率 XGBoost 模块化文献 `Hubacek et al. 2019`、`Baboota & Kaur 2019`、`Lewandowski & Chlebus 2021`、`Wilkens 2026`、`Mandadapu 2024`）— 用于确立 3 层结构隐喻与纯文本规范边界（不新增论文正文）。

---

## Planning Contract

Product Contract preserved unchanged from `ce-brainstorm`; all `Deferred to Planning` specifics (exact `13` empirical evidence publication-year slugs, live inline SQL/MCP leak inventory inside cards, line-anchor drift inside `skills/post-review/references/03-巡检与Evo环境.md`, and the deletion-pruning Graphify `--update` sequence) are resolved below and in `## Output Structure`, `## Implementation Units`, and `## Verification Contract`.

### Key Technical Decisions

KTD1. Zero-SQL/Zero-MCP Pure Domain Bundle Boundary: Delete `skills/deep-analysis/wiki/computations/` (`computations/index.md` and `computations/q1-to-q6-sanctioned-queries.md`) AND rewrite all inline SQL/MCP/skill-path leaks found by disk inspection inside `skills/deep-analysis/wiki/index.md` (`9` lines including `Q1..Q6` shorthands in `§三`), `concepts/01-de-vigging-and-oo-epc.md` (`5` lines embedding `devig_oo_epc_batch` JSON, `sports-math` MCP, and `SQL`), `concepts/06-bookmaker-industrial-organization-and-bettor-biases.md` (`1` line citing `skills/post-review/references/01-论文与庄家复盘.md`), `concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md` (`2` lines citing `sports-math` / `devig_oo_epc` and `skills/post-review/references/04-累计战绩与复盘总表.md`), `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md` (`1` line citing `sports-math`), and `playbooks/09-crushing-vig-suppression.md` (`2` lines citing `devig_oo_epc_batch` and `Query #2`) into pure actuarial/domain wording, while retaining all Stage 2 SQL templates, `execute_ontology_query`, `devig_oo_epc_batch`, and `1129` scissor-isolation enforcement solely inside `skills/deep-analysis/SKILL.md` and `skills/deep-analysis/references/01-看数与物理基准.md` (and Stage 1 ETLX schema solely inside `data/pipeline.md` and `skills/match-scraper/SKILL.md`). (session-settled: user-directed — chosen over slimming `wiki/computations/`: eliminates dual-maintenance SQL/MCP leakage inside domain cards while keeping runtime execution intact). Governs R1, R2, R6.

KTD2. Exact Three-Layer Directory & 13 Collision-Free Evidence Slugs: Migrate all `42` surviving `.md` files into `features/` (`1` `index.md` + `8` cards), `playbooks/` (`1` `index.md` + `11` cards grouped into three clusters), `evaluation/` (`1` `index.md` + `4` cards), and `evaluation/evidence/` (`1` `index.md` + `13` cards), locking every `evidence/` filename directly to its verified paper authors and publication years inspected on disk (`goto-2026-tables.md`, `winkelmann-2025-2026-tables.md`, `constantinou-2022-tables.md`, `hegarty-whelan-2023-tables.md`, `aiyer-2023-wheatcroft-2019-tables.md`, `nineteen-papers-execution-matrix.md`, `levitt-2004-andrikogiannopoulou-2011-tables.md`, `kaunitz-2017-mandadapu-2024-tables.md`, `feng-2017-egidi-2018-tables.md`, `macri-2025-tables.md`, `dimitriadis-2021-tables.md`, `giacomini-2006-choe-2023-tables.md`, `hewamalage-2023-wilkens-2026-tables.md`) so the `03-` / missing-`04-` / `05-` prefix collisions vanish permanently. (session-settled: user-approved — chosen over five top directories or retaining ordinal numbers: yields deterministic single-hop semantic discovery without renaming instability). Governs R3, R4, R8.

KTD3. OKF v0.2 Sub-Index Purity, Section-Anchor Stability, & Honest Trust Reset: Keep YAML frontmatter `okf_version: "0.2"` strictly limited to root `skills/deep-analysis/wiki/index.md` and keep `features/index.md`, `playbooks/index.md`, `evaluation/index.md`, and `evaluation/evidence/index.md` frontmatter-free per `docs/specs/OKF-SPEC-v0.2.md` §8; preserve headings `## 一` through `## 五` inside root `wiki/index.md` (`§一` Feature Prior Layer, `§二` Orthogonal Residual Playbooks in 3 clusters, `§三` 9-row Feature-to-Playbook Routing Table preserving runtime `index.md#三` & `rows: 9` contract in `skills/deep-analysis/SKILL.md` and `references/03-裁决与交接.md`, `§四` OKF `draft` Hypothesis Pool preserving `wiki/index.md §四` contract in `skills/post-review/references/01-论文与庄家复盘.md`, and `§五` Evaluation Layer & 19-Paper Source Matrix); preserve every surviving `36` card's `type`, `status`, `sources`, `usage_window`, and `not:` guardrails while refreshing `generated.at` to migration UTC and resetting `verified` cleanly to `[{ by: process:okf-v0.2-refactor-audit, at: "<T_UTC>", method: "okf-v0.2-xgboost-3layer-refactor" }]` (`machine-confirmed` trust tier per OKF §5.3), removing all `18` stale `human:i0ivi0i` stamps whose timestamps already predate `2026-11-15T09:31:33Z` plus the `12` pre-refactor `human:` stamps on modified files without backdating or fabricating human review. (session-settled: user-approved — chosen over retaining stale or backdated `human:` signatures: enforces truthful OKF §5.2–5.3 provenance without breaking downstream section contracts). Governs R5, R7.

KTD4. Complete Frontmatter + Body + Footnote Relative Link Graph Rewriting: Update ALL relative `.md` references—including both Markdown links `[label](...)` and indented YAML frontmatter path fields (`not[].instead`, `derived_from.parent`, `sources[].resource` when bundle-internal)—across all `42` wiki files according to exact post-move directory depth (`root -> layers = ./layer/file`, `features <-> playbooks <-> evaluation = ../target-layer/file`, `features|playbooks -> evaluation/evidence = ../evaluation/evidence/file`, `evaluation -> evaluation/evidence = evidence/file`, `evaluation/evidence -> evaluation = ../file`, `evaluation/evidence -> features|playbooks = ../../target-layer/file`), updating each card's footnote targets `[^source_id]` to resolve `100%` within the bundle and ensuring every file remains strictly under `46,080` bytes (with root `wiki/index.md <= 15,000` bytes). Notice existing cards use standard `[^source_id]` Markdown footnotes per OKF §5.1 rather than literal `[src: ...]`; preserve and validate `[^source_id]` + bottom anchor links atomically. (session-settled: user-approved — chosen over bundle-root `/...` links alone: works identically for OKF v0.2 consumers and GitHub/IDE relative file navigation). Governs R5, R8.

KTD5. Atomic Cross-Repo Caller Migration & Verified Line-Anchor Refresh With Historical `data/*/` Freeze: Atomically update all `40` verified legacy external path tokens and architectural overviews across `AGENTS.md` (`5` tokens across lines `15, 102, 103`), `README.md` (lines `122, 130, 132, 149, 235, 262, 294`), `skills/deep-analysis/SKILL.md` (`2` tokens on lines `259, 275`, removing the `computations/` link while keeping `1129` scissor-gap logic verbatim), `skills/deep-analysis/references/02-三盘定价.md` (`12` tokens across lines `3..29` including comma-grouped shorthand lists `concepts/03, 04, 06` and `playbooks/07, 11`), `skills/deep-analysis/references/03-裁决与交接.md` (`3` tokens on line `11`), `skills/post-review/references/01-论文与庄家复盘.md` (`16` tokens across lines `10..22, 77..81, 93, 109`), `skills/post-review/references/03-巡检与Evo环境.md` (`2` lines on `L11, L16` plus recomputing real post-migration `#L` anchors after verifying current lines `03@102`, `06@85`, `10@60` on disk are blank/`---` stale drift), while auditing `skills/post-review/SKILL.md`, `02-报告与记忆.md`, and `04-累计战绩与复盘总表.md` for clean directory/section compatibility and keeping `skills/recommendation/SKILL.md` (`playbooks/demo.md`), `docs/specs/OKF-SPEC-v0.2.md`, `data/pipeline.md`, and ALL `data/*/` historical logs untouched. (session-settled: user-approved — chosen over rewriting immutable historical match ledgers: eliminates active link rot while honoring audit immutability). Governs R6, R9.

KTD6. Deletion-Aware Graphify `--update` Merge & Audit Log Entry: Document the complete old-to-new migration mapping under `## 2026-11-16` at the top of `skills/deep-analysis/wiki/log.md` (citing only surviving relative paths—describing `computations/` removal in prose rather than broken links—and checking file size stays `< 46,080` bytes), then run the official `graphify` incremental `--update` workflow (`detect_incremental` populating `deleted_files` as `prune_sources` into `build_merge(..., root=INPUT_PATH)` alongside semantic extraction for the `42` restructured `.md` files, regenerating `graphify-out/graph.json`, `GRAPH_REPORT.md`, `graph.html`, and `manifest.json`) so all `1,773` legacy `source_file` occurrences across `wiki/computations/`, `wiki/concepts/`, and numbered `wiki/playbooks/` are pruned cleanly with zero ghost edges. (session-settled: user-approved — chosen over partial graph patching or leaving `1,773` stale node references in `graph.json`: follows `skills/post-review/references/03-巡检与Evo环境.md` §8.5 and `graphify/references/update.md`). Governs R7, R10.

### High-Level Technical Design

#### Pure Three-Layer Knowledge Armory Architecture & Execution Separation

```mermaid
flowchart TB
  subgraph ExternalExec["External Operational & Data Skills (SQL / MCP / Ledger Writers)"]
    AG["AGENTS.md & README.md (Central Router & Architecture Overview)"]
    MS["skills/match-scraper/SKILL.md & data/pipeline.md (Stage 1 ETLX)"]
    DA["skills/deep-analysis/SKILL.md & references/01..03 (Stage 2 Q1-Q6 SQL & 8-Book OO-EPC)"]
    PR["skills/post-review/SKILL.md & references/01..04 (Stage 3/M2 Audit & Draft Promotion)"]
  end

  subgraph PureWiki["skills/deep-analysis/wiki/ (42 Pure Domain .md · 0 SQL / 0 MCP)"]
    IDX["index.md (Root okf_version: 0.2, §1..§5) & log.md (ISO Changelog)"]
    L1["features/ (9 .md: index.md + 8 Feature Prior Cards)"]
    L2["playbooks/ (12 .md: index.md + 11 Residual Trees in 3 Clusters)"]
    L3["evaluation/ (5 .md: index.md + 4 Calibration/Audit Cards)"]
    EV["evaluation/evidence/ (14 .md: index.md + 13 Year-Anchored Paper Cards)"]
  end

  subgraph Graph["Retrieval Index Artifact"]
    GR["graphify-out/graph.json & manifest.json (Pruned & Re-indexed)"]
  end

  DA -->|"Reads index.md#三 + 2-3 matching cards"| IDX
  PR -->|"Promotes draft hits & updates log/cards"| IDX
  AG -->|"Routes domain pointers"| IDX
  IDX --> L1
  IDX --> L2
  IDX --> L3
  L3 --> EV
  PureWiki -->|"graphify --update (prune_sources)"| GR
  MS -.->|"Writes 7 SQLite tables (never reads wiki SQL)"| DA
```

#### Implementation Unit Execution & Verification Dependency Flow

```mermaid
flowchart LR
  U1["U1. Delete computations/ & Upgrade Root wiki/index.md"] --> U2["U2. Build features/ (8 Prior Cards + index.md)"]
  U1 --> U3["U3. Clean playbooks/ (11 Trees + 3-Cluster index.md)"]
  U1 --> U4["U4. Build evaluation/ & evaluation/evidence/ (4 + 13 Cards + 2 index.md)"]
  U2 --> U5["U5. Atomic Cross-Repo Caller Migration & Anchor Sync"]
  U3 --> U5
  U4 --> U5
  U2 --> U6["U6. Prepend 2026-11-16 Migration Entry in wiki/log.md"]
  U3 --> U6
  U4 --> U6
  U5 --> U7["U7. Graphify Incremental Sync & Full Gate Verification"]
  U6 --> U7
```

### System-Wide Impact & Pre-Change Baseline Inventory

Direct read-only disk inspection (`2026-11-16`) establishes exact pre-change counts across every impacted surface (all verified directly against workspace files without estimation):

- **Inside `skills/deep-analysis/wiki/` (`43` files currently -> `42` target files)**:
  - `computations/` holds `2` files (`index.md`, `q1-to-q6-sanctioned-queries.md`) to remove completely.
  - `36` files currently carry two-digit numeric filename prefixes (`12` in `concepts/`, `13` in `concepts/evidence/`, `11` in `playbooks/`), including `03-` collision (`2` files), missing `04-` (`0` files), and `05-` collision (`2` files) in `concepts/evidence/`.
  - `18` cards (`concepts/{01,02,04,08,09,10,11}.md` + all `11` `playbooks/01..11-*.md`) currently hold stale `human:i0ivi0i` verification timestamps older than their `generated.at` (`2026-11-15T09:31:33Z`), `12` additional cards hold pre-refactor `human:i0ivi0i@2026-11-15T03:00:00Z`, and `6` evidence cards already carry `machine-confirmed` (`process:okf-audit`).
  - Non-log wiki files currently exhibit `32` lines matching SQL/MCP/skill-path leaks (`29` SQL/MCP/Query lines matching `execute_ontology_query`, `finish_ontology_task`, `devig_oo_epc`, `computations/`, `Query #`, `SELECT`, `MCP`, `evo-semantic`, `sports-math` + `3` operational skill-path lines inside `concepts/06` & `concepts/10`) plus `6` lines containing `Q[1-6]` Query shorthands inside `wiki/index.md`.
  - Maximum single-file size in `wiki/` is `39,543` bytes (`06-levitt-andrikogiannopoulou-empirical-tables.md`), safely below `46,080` bytes; `wiki/log.md` is `35,110` bytes (target entry concise enough to keep `log.md < 46,080` bytes); `wiki/index.md` is `14,763` bytes (keep `<= 15,000` bytes).
- **External active callers (`32` matching lines / `40` direct legacy path tokens across `6` files + `README.md` descriptions)**:
  - `AGENTS.md` (`5` tokens across `L15, L102, L103`); `skills/deep-analysis/SKILL.md` (`2` tokens on `L259, L275`); `skills/deep-analysis/references/02-三盘定价.md` (`12` tokens across `L3, L7, L9, L10, L16, L19, L20, L21, L27, L29`); `skills/deep-analysis/references/03-裁决与交接.md` (`3` tokens on `L11`); `skills/post-review/references/01-论文与庄家复盘.md` (`16` tokens across `L10, L14..22, L77, L80, L81, L93, L109`); `skills/post-review/references/03-巡检与Evo环境.md` (`2` lines on `L11, L16`, where `L16` anchors `#L102`, `#L85`, `#L60` currently resolve to blank/`---` lines in target files and will be re-anchored accurately); `README.md` (`7` `wiki/` mentions in lines `122, 130, 132, 149, 235, 262, 294`); `skills/post-review/SKILL.md`, `02-报告与记忆.md`, `04-累计战绩与复盘总表.md` (already point generically to `wiki/index.md §四` and `wiki/playbooks/`).
  - Note on discrepancy vs `Product Contract`: the brainstorm's coarse `~80` estimate summed comma-expanded refs, internal links, and general `wiki/` mentions; the exact regex scan across external active files measures `32` matching lines (`40` legacy tokens across `6` files) + `README.md` + `38` non-log internal leak/`Q[1-6]` lines + internal cross-links—all covered atomically across `U1..U5`.
- **Untouched / Immutable Surfaces**:
  - `data/*/` historical match snapshots (`journal.md`, `meta.md`, `*.db`, `cards/*.yaml`), `data/pipeline.md` (Stage 1 ETLX schema; zero `wiki/` references), `skills/recommendation/SKILL.md` (`L94` placeholder `playbooks/demo.md`), and `docs/specs/OKF-SPEC-v0.2.md` remain `100%` unchanged (`0` diffs).
- **Retrieval Graph (`graphify-out/`)**:
  - `graphify-out/graph.json` currently holds `1,773` `source_file` hits pointing to `wiki/computations/`, `wiki/concepts/`, or numbered `wiki/playbooks/01..11-*`, across `43` distinct wiki file groups (`1,940` total `wiki` `source_file` occurrences).

### Risks and Mitigations

| Risk | Severity | Mitigation |
| :--- | :--- | :--- |
| Indented YAML frontmatter links (`derived_from.parent`, `not[].instead`) missed by Markdown-body-only link rewrites | High | Rewrite and verify BOTH Markdown links `[text](path.md)` and bare YAML `.md` relative paths across every card in `U2..U4`, backed by Gate 6 full YAML+body link resolution. |
| Renaming `wiki/index.md` section headers breaks downstream `index.md#三` or `wiki/index.md §四` contracts | High | Preserve headings `## 一` through `## 五` inside `wiki/index.md` (`§三` holds the exact `9`-row routing table; `§四` holds `H1..H7` `draft` pool) and validate via Gate 3. |
| SQL/MCP leakage survives inside leaf cards (`concepts/01`, `10`, `12`, `playbooks/09`) after deleting `computations/` | High | Strip inline `devig_oo_epc_batch` JSON payloads, `Query #2` SQL references, `Q1..Q6` tags, and skill paths during `U1..U4`; enforce Gate 2 ASCII leak grep (`0` hits). |
| Stale `#L102`/`#L85`/`#L60` anchors in `skills/post-review/references/03-巡检与Evo环境.md` (`L16`) become dead or empty-line targets after moving files | Medium | Recompute real post-edit heading/equation line numbers in target `features/` and `evaluation/` files after `U2` and `U4` settle, then assert non-blank anchor content in Gate 7. |
| Graphify `--update` leaves `1,773` ghost `source_file` hits if `deleted_files` are not passed to `prune_sources` with `root=` | Medium | Follow `graphify/references/update.md` (`detect_incremental` + `build_merge(..., prune_sources=deleted, root=INPUT_PATH)`) cleanly in `U7` and assert `0` legacy hits via Gate 8. |
| Rewritten cards or expanded `log.md` cross `46,080` bytes (causing host `read_file` truncation) | Medium | Trim verbose boilerplate/broken links cleanly without touching any mathematical rules or paper tables, and assert every `.md` file `< 46,080` B (`wiki/index.md <= 15,000` B) in Gate 5. |

### Assumptions and Sequencing Rationale

- Direct user re-invocation of `/ce-plan` after scoping confirms all resolved brainstorm choices and deferred year/Graphify details as execution authority without re-asking settled questions.
- Zero-script discipline (`AGENTS.md` §4.3): execution edits Markdown directly using file read/write/edit tools and concise inline PowerShell file moves/deletions with zero temporary `.py`/`.ps1`/`.js`/`.sh` files or `.txt` dumps left on disk.
- Execution ordering: `U1` locks root topology and target filenames (`## Output Structure`) -> `U2` (`features/`), `U3` (`playbooks/`), and `U4` (`evaluation/` + `evaluation/evidence/`) may run concurrently on disjoint target directories -> `U5` (`AGENTS.md`, `README.md`, `skills/`) and `U6` (`wiki/log.md`) run after `U2..U4` line counts stabilize -> `U7` (`graphify-out/` `--update` + full verification gates `G1..G8`) closes the refactor.

---

## Output Structure

Target directory layout under `skills/deep-analysis/wiki/` (`42` pure `.md` files total; zero `computations/` directory, zero `raw/`, zero `references/`):

```text
skills/deep-analysis/wiki/
├── index.md                                                # Root TOC (only file with okf_version: "0.2"; <= 15,000 B)
├── log.md                                                  # Chronological ISO 8601 directory changelog (no frontmatter)
├── features/                                               # Layer 1: Prior base_margin & 8 market/lineup features (9 files)
│   ├── index.md                                            # Sub-index (NO YAML frontmatter, OKF §8)
│   ├── asian-handicap-euro-mapping.md
│   ├── bookmaker-io-and-biases.md
│   ├── consensus-and-mispricing-arbitrage.md
│   ├── de-vigging-oo-epc.md
│   ├── goal-processes-skellam.md
│   ├── handicap-tier-taxonomy.md
│   ├── lineup-bayesian-dynamics.md
│   └── odds-timeseries-dynamics.md
├── playbooks/                                              # Layer 2: 11 orthogonal residual booster trees in 3 clusters (12 files)
│   ├── index.md                                            # Sub-index grouped by 3 clusters (NO YAML frontmatter, OKF §8)
│   ├── crushing-vig-suppression.md
│   ├── deep-water-resistance.md
│   ├── draw-compression-lock.md
│   ├── false-favorite-trap.md
│   ├── head-fake.md
│   ├── late-whipsaw-wash.md
│   ├── multi-book-consensus-collapse.md
│   ├── ou-handicap-divergence.md
│   ├── price-over-handicap.md
│   ├── reverse-inducement.md
│   └── tiered-defense-mismatch.md
└── evaluation/                                             # Layer 3: Calibration, firewall, rolling validation & evidence (19 files total)
    ├── index.md                                            # Sub-index (NO YAML frontmatter, OKF §8)
    ├── corp-calibration-decomposition.md
    ├── regime-drift-cpa-eprocess.md
    ├── rolling-validation-anti-leakage.md
    ├── scoring-and-bias-firewall.md
    └── evidence/                                           # Nested empirical tables & 19-paper sentence matrix (14 files)
        ├── index.md                                        # Sub-index (NO YAML frontmatter, OKF §8)
        ├── aiyer-2023-wheatcroft-2019-tables.md
        ├── constantinou-2022-tables.md
        ├── dimitriadis-2021-tables.md
        ├── feng-2017-egidi-2018-tables.md
        ├── giacomini-2006-choe-2023-tables.md
        ├── goto-2026-tables.md
        ├── hegarty-whelan-2023-tables.md
        ├── hewamalage-2023-wilkens-2026-tables.md
        ├── kaunitz-2017-mandadapu-2024-tables.md
        ├── levitt-2004-andrikogiannopoulou-2011-tables.md
        ├── macri-2025-tables.md
        ├── nineteen-papers-execution-matrix.md
        └── winkelmann-2025-2026-tables.md
```

Complete `43 -> 42` file migration manifest inside `skills/deep-analysis/wiki/` (verified pre-change sizes and post-change trust states):

| Current Path | Action | Target Path | Current Bytes | Target YAML Trust State |
| :--- | :--- | :--- | :--- | :--- |
| `index.md` | Rewrite (`okf_version: "0.2"` kept) | `index.md` | `14,763` | Root exception (`okf_version` only) |
| `log.md` | Prepend `## 2026-11-16` entry | `log.md` | `35,110` | No frontmatter (OKF §9) |
| `computations/index.md` | Delete | `(deleted)` | `259` | Removed (`R2`) |
| `computations/q1-to-q6-sanctioned-queries.md` | Delete | `(deleted)` | `6,956` | Removed (`R2`) |
| `concepts/index.md` | Delete (split into `features/` & `evaluation/`) | `(replaced)` | `2,714` | Sub-indexes carry no frontmatter |
| `(new)` | Create sub-index | `features/index.md` | `0` | No frontmatter (OKF §8) |
| `(new)` | Create sub-index | `evaluation/index.md` | `0` | No frontmatter (OKF §8) |
| `concepts/01-de-vigging-and-oo-epc.md` | Move, scrub SQL/MCP, re-link | `features/de-vigging-oo-epc.md` | `33,880` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/02-odds-timeseries-dynamics.md` | Move, re-link | `features/odds-timeseries-dynamics.md` | `28,330` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/03-asian-handicap-and-euro-mapping.md` | Move, re-link | `features/asian-handicap-euro-mapping.md` | `36,963` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/04-handicap-tier-taxonomy.md` | Move, re-link | `features/handicap-tier-taxonomy.md` | `34,025` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/06-bookmaker-industrial-organization-and-bettor-biases.md` | Move, scrub skill ref, re-link | `features/bookmaker-io-and-biases.md` | `25,644` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md` | Move, re-link | `features/consensus-and-mispricing-arbitrage.md` | `22,193` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/08-dynamic-goal-processes-and-skellam-coupling.md` | Move, re-link | `features/goal-processes-skellam.md` | `25,227` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/09-bayesian-time-weighted-lineup-dynamics.md` | Move, re-link | `features/lineup-bayesian-dynamics.md` | `22,383` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/05-forecast-evaluation-and-bias-audit.md` | Move, re-link | `evaluation/scoring-and-bias-firewall.md` | `36,770` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md` | Move, scrub tool/skill ref, re-link | `evaluation/corp-calibration-decomposition.md` | `31,164` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/11-conditional-predictive-ability-and-e-processes.md` | Move, re-link | `evaluation/regime-drift-cpa-eprocess.md` | `28,879` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md` | Move, scrub tool ref, re-link | `evaluation/rolling-validation-anti-leakage.md` | `25,188` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/index.md` | Move & rewrite links | `evaluation/evidence/index.md` | `4,091` | No frontmatter (OKF §8) |
| `concepts/evidence/01-goto-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/goto-2026-tables.md` | `11,807` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/02-winkelmann-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/winkelmann-2025-2026-tables.md` | `16,629` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/03-constantinou-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/constantinou-2022-tables.md` | `32,740` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/03-hegarty-whelan-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/hegarty-whelan-2023-tables.md` | `16,237` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/05-aiyer-wheatcroft-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/aiyer-2023-wheatcroft-2019-tables.md` | `34,205` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/05-nineteen-papers-execution-matrix.md` | Move, rename, re-link | `evaluation/evidence/nineteen-papers-execution-matrix.md` | `34,329` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/06-levitt-andrikogiannopoulou-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/levitt-2004-andrikogiannopoulou-2011-tables.md` | `39,543` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/07-kaunitz-mandadapu-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/kaunitz-2017-mandadapu-2024-tables.md` | `31,398` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/08-feng-egidi-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/feng-2017-egidi-2018-tables.md` | `17,052` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/09-macri-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/macri-2025-tables.md` | `14,402` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/10-dimitriadis-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/dimitriadis-2021-tables.md` | `10,302` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/11-giacomini-choe-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/giacomini-2006-choe-2023-tables.md` | `13,994` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/12-hewamalage-wilkens-empirical-tables.md` | Move, rename, re-link | `evaluation/evidence/hewamalage-2023-wilkens-2026-tables.md` | `37,522` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/index.md` | Rewrite in 3 XGBoost clusters | `playbooks/index.md` | `2,188` | No frontmatter (OKF §8) |
| `playbooks/01-head-fake.md` | Rename, re-link | `playbooks/head-fake.md` | `22,799` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/02-reverse-inducement.md` | Rename, re-link | `playbooks/reverse-inducement.md` | `16,496` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/03-price-over-handicap.md` | Rename, re-link | `playbooks/price-over-handicap.md` | `18,783` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/04-tiered-defense-mismatch.md` | Rename, re-link | `playbooks/tiered-defense-mismatch.md` | `17,346` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/05-draw-compression-lock.md` | Rename, re-link | `playbooks/draw-compression-lock.md` | `19,433` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/06-ou-handicap-divergence.md` | Rename, re-link | `playbooks/ou-handicap-divergence.md` | `18,867` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/07-false-favorite-trap.md` | Rename, re-link | `playbooks/false-favorite-trap.md` | `18,312` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/08-late-whipsaw-wash.md` | Rename, re-link | `playbooks/late-whipsaw-wash.md` | `17,021` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/09-crushing-vig-suppression.md` | Rename, scrub MCP/Query, re-link | `playbooks/crushing-vig-suppression.md` | `21,273` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/10-multi-book-consensus-collapse.md` | Rename, re-link | `playbooks/multi-book-consensus-collapse.md` | `19,420` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/11-deep-water-resistance.md` | Rename, re-link | `playbooks/deep-water-resistance.md` | `17,844` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |

---

## Implementation Units

### U1. Root Wiki Boundary Cleanup and Index Three-Layer Upgrade

**Goal:** Eliminate the `computations/` SQL/MCP sub-bundle and upgrade `skills/deep-analysis/wiki/index.md` into a pure-domain XGBoost three-layer root TOC (`<= 15,000` bytes) while preserving `okf_version: "0.2"` and the machine-referenced `## 三` / `## 四` section anchors.

**Requirements:** R1, R2, R3, R5

**Dependencies:** None (`U1` initiates the migration)

**Files:**
- Delete: `skills/deep-analysis/wiki/computations/index.md`
- Delete: `skills/deep-analysis/wiki/computations/q1-to-q6-sanctioned-queries.md` (and remove empty directory `skills/deep-analysis/wiki/computations/`)
- Modify: `skills/deep-analysis/wiki/index.md`
- Read-only verification against: `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/01-看数与物理基准.md`, `data/pipeline.md`

**Approach:**
1. Confirm before deleting `computations/` that `skills/deep-analysis/SKILL.md` (`§2.2` and `§2.3`) and `skills/deep-analysis/references/01-看数与物理基准.md` (`§1.1` and `§1.2`) already hold full `Query #1..#6` SQL recipes, `8`-bookmaker `devig_oo_epc_batch` filtering, and `1129` isolation logic (`data/pipeline.md` continues owning Stage 1 ETLX schema). Delete both files and remove `computations/`.
2. Rewrite `skills/deep-analysis/wiki/index.md` keeping ONLY `okf_version: "0.2"` in YAML frontmatter (OKF §12):
   - Update header summary blockquote to declare the pure-domain three-layer topology (`features/`, `playbooks/`, `evaluation/`, `evaluation/evidence/`, `index.md`, `log.md`), forbid SQL/MCP/scripts inside `wiki/`, and strip all `§10`/`computations/`, `devig_oo_epc_batch`, `Query #1..#6`, and `config/datasources.json` mentions.
   - Structure `## 一、特征输入层（base_margin 与 8 张盘口特性卡）` pointing to [features/index.md](features/index.md) and all `8` feature slugs.
   - Structure `## 二、博弈残差层（11 张正交战法树，三大集群）` pointing to [playbooks/index.md](playbooks/index.md) and grouping the `11` unnumbered playbooks under three sub-headings (`微观结构与洗盘`, `让球与大小球背离`, `多家共识与抽水压制`).
   - Preserve `## 三、盘赔微元特征快速路由` (`index.md#三`) with `9` exact rows, rewriting `Q1..Q6` tags into pure market labels (`首发与伤停`, `欧指共识`, `亚盘轨迹`, `大小球时空`) and updating all `playbooks/` and `features/`/`evaluation/` targets without altering betting heuristics.
   - Preserve `## 四、待验证池（OKF draft — 5 场样本外流转制）` keeping `H1..H7` verbatim in hypotheses, gap tags, `r=3/3`, win/loss tallies, and `stale_after` timestamps while updating host links to `playbooks/<slug>.md` and `features/odds-timeseries-dynamics.md`.
   - Structure `## 五、评估校准层与 19 篇学术原典` pointing to [evaluation/index.md](evaluation/index.md), all `4` evaluation cards, and [evaluation/evidence/index.md](evaluation/evidence/index.md) + `nineteen-papers-execution-matrix.md`.

**Patterns to follow:** `docs/specs/OKF-SPEC-v0.2.md` §8 and §12; existing `skills/deep-analysis/wiki/index.md` bullet formatting `* [Title](relpath) - description`.

**Test scenarios:**
- Covers AE1: Verify `skills/deep-analysis/wiki/computations/` no longer exists and `skills/deep-analysis/wiki/index.md` holds zero `computations/`, `devig_oo_epc_batch`, `Query #`, or `Q1..Q6` matches.
- Covers AE2 & AE3: Verify `wiki/index.md` stays `<= 15,000` bytes, preserves `## 三` (`9` rows) and `## 四` (`H1..H7`), and has zero unresolvable internal links once `U2..U4` complete.

**Verification:** Root `wiki/index.md` parses valid `okf_version: "0.2"` YAML, renders clean three-layer links matching `## Output Structure`, and `computations/` directory is absent.

---

### U2. Build Layer 1 Feature Prior Armory (`features/`)

**Goal:** Migrate the `8` pre-game feature prior cards out of `concepts/` into unnumbered `features/*.md`, build frontmatter-free `features/index.md`, purge residual SQL/MCP/skill-path leaks, update internal links, and reset YAML provenance to honest `machine-confirmed`.

**Requirements:** R1, R2, R3, R4, R5, R8

**Dependencies:** `U1` (naming manifest locked); coordinates target link paths with `U3` and `U4` via `## Output Structure`.

**Files:**
- Create: `skills/deep-analysis/wiki/features/index.md` (no YAML frontmatter)
- Move & Update: `concepts/01-de-vigging-and-oo-epc.md` -> `skills/deep-analysis/wiki/features/de-vigging-oo-epc.md`
- Move & Update: `concepts/02-odds-timeseries-dynamics.md` -> `skills/deep-analysis/wiki/features/odds-timeseries-dynamics.md`
- Move & Update: `concepts/03-asian-handicap-and-euro-mapping.md` -> `skills/deep-analysis/wiki/features/asian-handicap-euro-mapping.md`
- Move & Update: `concepts/04-handicap-tier-taxonomy.md` -> `skills/deep-analysis/wiki/features/handicap-tier-taxonomy.md`
- Move & Update: `concepts/06-bookmaker-industrial-organization-and-bettor-biases.md` -> `skills/deep-analysis/wiki/features/bookmaker-io-and-biases.md`
- Move & Update: `concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md` -> `skills/deep-analysis/wiki/features/consensus-and-mispricing-arbitrage.md`
- Move & Update: `concepts/08-dynamic-goal-processes-and-skellam-coupling.md` -> `skills/deep-analysis/wiki/features/goal-processes-skellam.md`
- Move & Update: `concepts/09-bayesian-time-weighted-lineup-dynamics.md` -> `skills/deep-analysis/wiki/features/lineup-bayesian-dynamics.md`

**Approach:**
1. Create `skills/deep-analysis/wiki/features/index.md` following OKF §8 (`# Heading` + `* [Title](slug.md) - description` matching each card's frontmatter `description`, strictly zero YAML `---` frontmatter).
2. In all `8` cards, strip ordinal number prefixes cleanly and update every YAML + body relative path (`../concepts/06...` or `02-odds...` -> `./...` when targeting `features/`, `../playbooks/<slug>.md` when targeting `playbooks/`, `../evaluation/<slug>.md` when targeting `evaluation/`, `../evaluation/evidence/<slug>.md` when targeting `evidence/`). Preserve YAML `id` (update to clean semantic `slug`), `type: Concept`, `title`, `description`, `tags`, `status`, `sources`, `usage_window`, and all `not:` rules (`term`, `why`, `instead`).
3. Purge domain-alien tool/skill references while preserving `100%` mathematical rules:
   - In `features/de-vigging-oo-epc.md`: replace `not:` `devig_oo_epc_batch` / `sports-math` mentions and section IV's raw `{"ServerName": "sports-math", "ToolName": "devig_oo_epc_batch", ...}` JSON + `SQL 直接观察` + `devig_oo_epc_batch（或 devig_oo_epc）` phrasing with pure mathematical terms (`等盈利置信度 OO-EPC 批量去水算法（Algorithm 5，仅聚合 8 家核心非体彩并隔离高抽水商业体制，严禁用比例归一或心算估算替代）`).
   - In `features/bookmaker-io-and-biases.md`: replace the hard reference to `skills/post-review/references/01-论文与庄家复盘.md` with domain framing (`在赛后偏差与庄家做市审计中，本概念卡支撑三大核心审计问询：`), keeping the three substantive questions verbatim.
4. Set `generated: { by: "<producer>", at: "<REFACTOR_UTC>" }`, update `usage_window.to` only if preserving window consistency, and set `verified: [{ by: process:okf-v0.2-refactor-audit, at: "<REFACTOR_UTC>", method: "okf-v0.2-xgboost-3layer-refactor" }]` across all `8` cards so `0` stale pre-refactor `human:i0ivi0i` claims remain.
5. Delete the original `8` files under `concepts/` once new files pass link/size verification; remove `concepts/index.md` alongside `U4` cleanup once `concepts/` is empty.

**Patterns to follow:** `docs/specs/OKF-SPEC-v0.2.md` §4–§8; `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md` existing frontmatter/footnote structure minus SQL/MCP payload.

**Test scenarios:**
- Covers AE2: Every file in `features/` except `features/index.md` contains `type: Concept`, `verified` has only `process:` actor (`machine-confirmed`), `verified.at >= generated.at`, and `features/index.md` line 1 contains no `---`.
- Covers AE3: Zero files under `features/` begin with `\d\d-`, zero SQL/MCP/skill-path leaks exist, and every relative path under `features/` resolves to a real target in `features/`, `playbooks/`, `evaluation/`, or `evaluation/evidence/`.

**Verification:** `features/` contains exactly `9` pure `.md` files (`< 46,080` bytes each), zero legacy `concepts/` or numbered `playbooks/` links remain, and all equations/footnotes match pre-move content.

---

### U3. Purify Layer 2 Orthogonal Residual Playbook Armory (`playbooks/`)

**Goal:** Strip `01..11` ordinal prefixes from all `11` tactical playbooks, scrub residual SQL/MCP mentions from `crushing-vig-suppression.md`, organize `playbooks/index.md` by three XGBoost tactical clusters without YAML frontmatter, update all cross-links, and reset trust to honest `machine-confirmed`.

**Requirements:** R1, R2, R3, R4, R5, R8

**Dependencies:** `U1`; coordinates `features/` and `evaluation/` link targets with `U2` and `U4` via `## Output Structure`.

**Files:**
- Modify: `skills/deep-analysis/wiki/playbooks/index.md` (no YAML frontmatter)
- Rename & Update (`11` cards):
  - `01-head-fake.md` -> `head-fake.md`
  - `02-reverse-inducement.md` -> `reverse-inducement.md`
  - `03-price-over-handicap.md` -> `price-over-handicap.md`
  - `04-tiered-defense-mismatch.md` -> `tiered-defense-mismatch.md`
  - `05-draw-compression-lock.md` -> `draw-compression-lock.md`
  - `06-ou-handicap-divergence.md` -> `ou-handicap-divergence.md`
  - `07-false-favorite-trap.md` -> `false-favorite-trap.md`
  - `08-late-whipsaw-wash.md` -> `late-whipsaw-wash.md`
  - `09-crushing-vig-suppression.md` -> `crushing-vig-suppression.md`
  - `10-multi-book-consensus-collapse.md` -> `multi-book-consensus-collapse.md`
  - `11-deep-water-resistance.md` -> `deep-water-resistance.md`

**Approach:**
1. Rewrite `skills/deep-analysis/wiki/playbooks/index.md` (zero YAML frontmatter per OKF §8) grouping all `11` unnumbered playbooks under three clear XGBoost residual-tree clusters:
   - `## 一、微观结构与洗盘（Microstructure & Shakeout）`: `head-fake.md`, `tiered-defense-mismatch.md`, `false-favorite-trap.md`, `late-whipsaw-wash.md`
   - `## 二、让球与大小球背离（Handicap & Totals Divergence）`: `reverse-inducement.md`, `price-over-handicap.md`, `draw-compression-lock.md`, `ou-handicap-divergence.md`, `deep-water-resistance.md`
   - `## 三、多家共识与抽水压制（Consensus & Vig Scissors）`: `crushing-vig-suppression.md`, `multi-book-consensus-collapse.md`
2. In each of the `11` cards: update `id` to match semantic slug, preserve `type: Playbook`, `title`, `description`, `tags`, `status`, `sources`, `usage_window`, and all operational matrices / `not:` conditions, rewrite all cross-links (`../concepts/05...` -> `../evaluation/scoring-and-bias-firewall.md`, other `../concepts/*` -> `../features/<slug>.md`, sibling `01..11-*` -> `<slug>.md`) in both YAML `not[].instead` and body/footnote prose.
3. In `playbooks/crushing-vig-suppression.md` (`not:` rule `#3` and `§二` `去水断层比对`): replace `devig_oo_epc_batch` and `Query #2` operational strings with pure domain equivalents (`OO-EPC 批量去水模型` and `全周期欧指去水概率基准与 1129 体彩去水概率列`) while keeping the `8`-book pool boundary (`177/432/...`) and `1129` isolation math intact.
4. Refresh `generated.at` to migration UTC and set `verified: [{ by: process:okf-v0.2-refactor-audit, at: "<REFACTOR_UTC>", method: "okf-v0.2-xgboost-3layer-refactor" }]` across all `11` playbooks (removing all stale `2026-11-08` / `2026-11-10` / `2026-11-15T07:40:00Z` `human:i0ivi0i` stamps).

**Patterns to follow:** `docs/specs/OKF-SPEC-v0.2.md` §5.2–5.3 & §8; `skills/deep-analysis/wiki/playbooks/09-crushing-vig-suppression.md` equations/tables structure minus MCP tool identifiers.

**Test scenarios:**
- Covers AE2 & AE3: `playbooks/index.md` groups all `11` unnumbered `.md` files into `3` clusters with zero YAML frontmatter; `playbooks/` holds zero `\d\d-` files, zero `devig_oo_epc` / `Query #2` strings, zero `human:` stamps older than `generated.at`, and `0` broken links.

**Verification:** `playbooks/` holds `12` pure `.md` files (`< 46,080` bytes each), all `11` playbooks resolve their `../features/` and `../evaluation/` links cleanly.

---

### U4. Build Layer 3 Evaluation Armory and Collision-Free Evidence Vault (`evaluation/` + `evaluation/evidence/`)

**Goal:** Consolidate the `4` post-hoc evaluation/calibration concepts into `evaluation/` and the `13` empirical paper-table cards into collision-free `evaluation/evidence/<author-year-tables>.md`, create two frontmatter-free sub-indexes, purge residual tool/skill leaks, fix indented YAML & body relative paths, and retire the obsolete `concepts/` hierarchy cleanly.

**Requirements:** R1, R2, R3, R4, R5, R8

**Dependencies:** `U1`; coordinates relative targets with `U2` and `U3` via `## Output Structure`.

**Files:**
- Create: `skills/deep-analysis/wiki/evaluation/index.md` (no YAML frontmatter)
- Move & Update (`4` evaluation cards):
  - `concepts/05-forecast-evaluation-and-bias-audit.md` -> `skills/deep-analysis/wiki/evaluation/scoring-and-bias-firewall.md`
  - `concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md` -> `skills/deep-analysis/wiki/evaluation/corp-calibration-decomposition.md`
  - `concepts/11-conditional-predictive-ability-and-e-processes.md` -> `skills/deep-analysis/wiki/evaluation/regime-drift-cpa-eprocess.md`
  - `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md` -> `skills/deep-analysis/wiki/evaluation/rolling-validation-anti-leakage.md`
- Move & Rewrite: `concepts/evidence/index.md` -> `skills/deep-analysis/wiki/evaluation/evidence/index.md` (no YAML frontmatter)
- Move, Rename & Update (`13` evidence cards per exact `## Output Structure` table): `goto-2026-tables.md`, `winkelmann-2025-2026-tables.md`, `constantinou-2022-tables.md`, `hegarty-whelan-2023-tables.md`, `aiyer-2023-wheatcroft-2019-tables.md`, `nineteen-papers-execution-matrix.md`, `levitt-2004-andrikogiannopoulou-2011-tables.md`, `kaunitz-2017-mandadapu-2024-tables.md`, `feng-2017-egidi-2018-tables.md`, `macri-2025-tables.md`, `dimitriadis-2021-tables.md`, `giacomini-2006-choe-2023-tables.md`, `hewamalage-2023-wilkens-2026-tables.md`
- Delete obsolete files/dirs once verified: `skills/deep-analysis/wiki/concepts/index.md`, `skills/deep-analysis/wiki/concepts/evidence/`, and `skills/deep-analysis/wiki/concepts/`

**Approach:**
1. Create frontmatter-free `evaluation/index.md` (linking the `4` evaluation cards plus `[实证论文数据卡库 (evidence/)](evidence/index.md)`) and migrate/rewrite frontmatter-free `evaluation/evidence/index.md` (updating all `13` bullets to new year-anchored semantic filenames).
2. Inside the `4` `evaluation/` cards:
   - Update `id` and cross-links: links pointing to the `8` prior concepts use `../features/<slug>.md`, links to `playbooks/` use `../playbooks/<slug>.md`, links to empirical tables use `evidence/<slug>.md`, and links among the `4` evaluation cards use sibling filenames.
   - Purge tool/skill leakage: in `corp-calibration-decomposition.md` (`§4.1` and `§4.2`), replace `由 sports-math 的 devig_oo_epc 工具` with `经由等盈利置信度（OO-EPC）去水算法` and replace `skills/post-review/references/04-累计战绩与复盘总表.md` / `04-累计战绩与复盘总表.md` operational skill references with domain terms (`赛后概率校准复盘与累计账本审计`, keeping all `MCB/DSC/UNC`, PAV, and `Gap-1/2/3` equations intact); in `rolling-validation-anti-leakage.md`, replace `以 sports-math 计算出的` with `以确定性 OO-EPC 算法计算出的`.
   - Set `generated.at` to migration UTC and `verified: [{ by: process:okf-v0.2-refactor-audit, at: "<REFACTOR_UTC>", method: "okf-v0.2-xgboost-3layer-refactor" }]`.
3. Inside all `13` `evaluation/evidence/` cards:
   - Inspect BOTH YAML frontmatter (`derived_from.parent`, `not[].instead`) AND Markdown body/footnotes: references to the `8` feature concepts become `../../features/<slug>.md`; references to the `4` evaluation concepts become `../<slug>.md`; references to `playbooks/` stay `../../playbooks/<slug>.md`; sibling evidence links (e.g., `hegarty-whelan-2023-tables.md` citing `constantinou-2022-tables.md`) use new sibling filenames without prefixes; `nineteen-papers-execution-matrix.md` updates all `wiki/` location cells in its `19`-paper table to `features/`, `playbooks/`, `evaluation/`, and `evaluation/evidence/` slugs without altering any academic paper ID, URI, page number, or verbatim English quote!
   - Update `generated.at` and normalize `verified` across all `13` evidence cards to `[{ by: process:okf-v0.2-refactor-audit, at: "<REFACTOR_UTC>", method: "okf-v0.2-xgboost-3layer-refactor" }]` so `human:i0ivi0i` cards that were edited (`03`, `05`, `06`, `07`, `12` etc.) honestly become `machine-confirmed`.
4. After all `4` evaluation + `13` evidence files pass size (`< 46,080` B) and path-resolution verification, remove the old files inside `concepts/evidence/` and `concepts/`, plus `concepts/index.md` and the now-empty `concepts/` folder.

**Patterns to follow:** `docs/specs/OKF-SPEC-v0.2.md` §5.1–5.3 & §8; `skills/deep-analysis/wiki/concepts/evidence/01-goto-empirical-tables.md` frontmatter schema.

**Test scenarios:**
- Covers AE2 & AE3: `evaluation/` holds `5` files and `evaluation/evidence/` holds `14` files with zero duplicate numeric prefixes (`0` files matching `^\d{2}-`); neither `evaluation/index.md` nor `evaluation/evidence/index.md` starts with `---`; `dimitriadis-2021-tables.md` preserves macro horizons `Q0–Q4` and `hewamalage-2023-wilkens-2026-tables.md` preserves `1996 Q1–Q4` verbatim while `evaluation/` holds zero `sports-math` / `devig_oo_epc` / `skills/post-review` leaks.

**Verification:** `skills/deep-analysis/wiki/concepts/` no longer exists; every `parent:`, `not[].instead`, body link, and footnote target inside `evaluation/` and `evaluation/evidence/` resolves on disk; max file size `< 46,080` B (`06-levitt` baseline `39,543` B remains safely bounded).

---

### U5. Atomic Cross-Repo Caller Migration and Anchor Synchronization

**Goal:** Atomically update every active caller pointer across `AGENTS.md`, `README.md`, `skills/deep-analysis/`, and `skills/post-review/`, refreshing broken `#L` anchors in `03-巡检与Evo环境.md` against actual final lines while leaving `data/*/` historical snapshots, `data/pipeline.md`, `docs/specs/OKF-SPEC-v0.2.md`, and `skills/recommendation/SKILL.md` (`playbooks/demo.md`) untouched.

**Requirements:** R2, R6, R9

**Dependencies:** `U2`, `U3`, `U4` (so target file paths and exact post-edit `#L` line anchors inside `features/` and `evaluation/` exist on disk).

**Files:**
- Modify: `AGENTS.md` (lines around `15, 102, 103`, plus `29, 111, 131` check)
- Modify: `README.md` (directory/workflow lines around `122, 130, 132, 149, 235, 262, 294`)
- Modify: `skills/deep-analysis/SKILL.md` (`§2.3` line `259` removing `computations/` link while preserving `1129` scissor explanation, `§3.1` Step 1 line `275` `features/asian-handicap-euro-mapping.md`, verify `index.md#三` on lines `16, 266, 317`)
- Modify: `skills/deep-analysis/references/02-三盘定价.md` (`12` references across header/tables/bullets -> `../features/*` and `../playbooks/*`)
- Modify: `skills/deep-analysis/references/03-裁决与交接.md` (`§3.1` `W3` row line `11` `playbooks/draw-compression-lock.md` & `playbooks/multi-book-consensus-collapse.md`)
- Modify: `skills/post-review/references/01-论文与庄家复盘.md` (`§1` lines `10..22` mapping prose + `9`-row table + `4b` lines `77, 80, 81` + `4c` line `93` + `4d` line `109` template `features/<slug>.md` / `evaluation/<slug>.md` and `§1` `23` cards -> `23` feature+evaluation+playbook cards / `36` total domain+evidence cards clarity check)
- Modify: `skills/post-review/references/03-巡检与Evo环境.md` (`§8.5` item `1` `wiki/playbooks/<slug>.md` instead of `01..11.md`, and item `3` `source_location` paths + verified live `#L` anchors inside `features/asian-handicap-euro-mapping.md`, `features/bookmaker-io-and-biases.md`, and `evaluation/corp-calibration-decomposition.md`)
- Verify read-only compatibility (no edit unless drift found): `skills/post-review/SKILL.md`, `skills/post-review/references/02-报告与记忆.md`, `skills/post-review/references/04-累计战绩与复盘总表.md`
- Explicitly untouchable: `skills/recommendation/SKILL.md` (`playbooks/demo.md`), `data/pipeline.md`, `docs/specs/OKF-SPEC-v0.2.md`, all `data/*/`

**Approach:**
1. Update `AGENTS.md`: replace `wiki/concepts/06-...` (`§1.1`), `wiki/concepts/03-...` + `playbooks/10-...` (`§5.3`), and `wiki/concepts/09-...` + `playbooks/04-...` (`§5.3`) with exact `features/` and unnumbered `playbooks/` targets.
2. Update `README.md`: update `skills/deep-analysis/` and `skills/post-review/` table/tree descriptions to reflect the pure-domain three-layer XGBoost OKF v0.2 wiki (`features/`, `playbooks/`, `evaluation/`).
3. Update `skills/deep-analysis/SKILL.md`: remove `[q1-to-q6-sanctioned-queries](wiki/computations/q1-to-q6-sanctioned-queries.md)` from `§2.3` while keeping `1129` scissor-gap + `devig_oo_epc_batch` `8`-book filter intact (`[01-看数与物理基准](references/01-看数与物理基准.md)` as appendix reference), and update `§3.1` Step 1 link to `wiki/features/asian-handicap-euro-mapping.md`. Keep `wiki/index.md#三` unchanged since `U1` preserves `## 三`.
4. Update `skills/deep-analysis/references/02-三盘定价.md` and `03-裁决与交接.md`: expand every shorthand/link (`concepts/03, 04, 06` -> `features/asian-handicap-euro-mapping.md`, `features/handicap-tier-taxonomy.md`, `features/bookmaker-io-and-biases.md`; `playbooks/03, 04, 05, 07, 08, 10, 11` -> unnumbered slugs; line `3` `../wiki/concepts/*` -> `../wiki/features/*`, `../wiki/evaluation/*`).
5. Update `skills/post-review/references/01-论文与庄家复盘.md` (`§1`, `4b`, `4c`, `4d`): map all `16` `concepts/02..12` and `playbooks/03..09` mentions (plus line `109` template example) to `features/` and `evaluation/` slugs (`05`/`10`/`11`/`12` -> `evaluation/*`, `02`/`03`/`06`/`09` -> `features/*`, `playbooks/03, 05, 06, 09` -> `playbooks/<slug>.md`). Keep `§1`'s note on `23` core stable cards (`8` feature + `4` evaluation + `11` playbook = `23` cards!) accurate (`features/ + evaluation/ + playbooks/`, excluding `13` evidence tables).
6. Update `skills/post-review/references/03-巡检与Evo环境.md` (`§8.5` lines `11, 16`): replace `wiki/playbooks/01..11.md` with `wiki/playbooks/*.md`; read the actual post-`U2`/`U4` lines in `features/asian-handicap-euro-mapping.md`, `features/bookmaker-io-and-biases.md`, and `evaluation/corp-calibration-decomposition.md` so the three example `source_location` `#L` anchors point to real non-blank headings/formulas inside the final files rather than broken pre-refactor line numbers.
7. Run cross-repo grep excluding `data/`, `docs/plans/`, `docs/specs/OKF-SPEC-v0.2.md`, `.evoontology/`, `graphify-out/`, and `wiki/log.md` to confirm zero residual legacy tokens (`0/40`) and intact `Stage 2` SQL/1129 rules.

**Patterns to follow:** Existing cross-reference conventions in `AGENTS.md` and `skills/post-review/references/01-论文与庄家复盘.md`.

**Test scenarios:**
- Covers AE1 & AE3: Stage 2 SQL `Query #1..#6` and `1129` rules remain intact in `skills/deep-analysis/SKILL.md` and `references/01-看数与物理基准.md`; legacy external token grep hits `0`; `skills/recommendation/SKILL.md#L94` still retains `playbooks/demo.md`.
- Covers AE4: `git status --porcelain -- data` shows `0` changed paths (except `data/pipeline.md` explicitly verified unchanged too!).

**Verification:** `0` legacy `wiki/concepts/`, `wiki/computations/`, or numbered `playbooks/01..11` pointers exist anywhere in active repo docs/skills; all `#L` line references across `skills/` resolve within target file line bounds on non-empty content.

---

### U6. Prepend Refactor Changelog Entry (`skills/deep-analysis/wiki/log.md`)

**Goal:** Record the complete `2026-11-16` XGBoost three-layer restructuring, `computations/` retirement, SQL/MCP purification, OKF trust recalibration, and `43 -> 42` path mapping in `skills/deep-analysis/wiki/log.md` per OKF §9.

**Requirements:** R5, R7

**Dependencies:** `U1`, `U2`, `U3`, `U4` (so all linked target paths exist cleanly).

**Files:**
- Modify: `skills/deep-analysis/wiki/log.md`

**Approach:**
1. Prepend a concise `## 2026-11-16` section immediately below `# OKF Log` at the top of `skills/deep-analysis/wiki/log.md` (OKF v0.2 §9 newest-first chronological rule, no YAML frontmatter).
2. Summarize cleanly:
   - Deletion of `computations/` (`index.md`, `q1-to-q6-sanctioned-queries.md`) and purging of inline SQL/MCP/skill leaks inside domain cards (`SKILL.md` & `references/01` remain sole owners of `Query #1..#6`, `devig_oo_epc_batch`, and `1129` execution);
   - Three-layer XGBoost migration (`features/` `[8]`, `playbooks/` `[11]` in 3 clusters, `evaluation/` `[4]` + `evaluation/evidence/` `[13]`, `42` files total) with all `01..12` prefixes removed and collision-free paper-year slugs locked;
   - OKF v0.2 sub-index frontmatter removal (`features/index.md`, `playbooks/index.md`, `evaluation/index.md`, `evaluation/evidence/index.md`) and honest `machine-confirmed` trust calibration (`process:okf-v0.2-refactor-audit`);
   - Atomic migration of cross-repo pointers (`AGENTS.md`, `README.md`, `skills/deep-analysis/`, `skills/post-review/`) and `graphify-out/` pruning.
3. Ensure clickable relative links inside `## 2026-11-16` point ONLY to surviving paths (`features/...`, `playbooks/...`, `evaluation/...`, `index.md`), refer to deleted `computations/` in inline backticks rather than dead Markdown links, and keep `log.md` total size well under `46,080` bytes (current `35,110` bytes allows ~`10 KB` headroom; target a crisp ~`1.5–2.5 KB` entry).

**Patterns to follow:** `docs/specs/OKF-SPEC-v0.2.md` §9; existing `## 2026-11-15` entry formatting in `skills/deep-analysis/wiki/log.md`.

**Test scenarios:**
- Covers R7 & R5: `log.md` starts with `# OKF Log` -> `## 2026-11-16` -> `## 2026-11-15`, stays `< 46,080` bytes, and introduces `0` broken Markdown links inside `## 2026-11-16`.

**Verification:** `log.md` byte size `< 46,080` B, ISO date heading `## 2026-11-16` present at top, and all Markdown links inside the new entry resolve on disk.

---

### U7. Graphify Incremental Synchronization and End-to-End Gate Verification

**Goal:** Synchronize `graphify-out/` via deletion-aware incremental update so all legacy `wiki/` node paths are pruned and re-anchored to the `42` restructured domain files, then execute the full post-change verification suite without writing any temporary scripts.

**Requirements:** R10, R1..R9

**Dependencies:** `U1`, `U2`, `U3`, `U4`, `U5`, `U6` (all disk edits finished).

**Files:**
- Update via Graphify workflow: `graphify-out/graph.json`, `graphify-out/GRAPH_REPORT.md`, `graphify-out/graph.html`, `graphify-out/manifest.json` (plus Graphify build state sidecars)
- Read-only verification across: `skills/`, `AGENTS.md`, `README.md`, `data/`, `graphify-out/graph.json`

**Approach:**
1. Follow `skills/post-review/references/03-巡检与Evo环境.md` (`§8.5` item 2) and Graphify incremental protocol (`graphify/references/update.md`): run `detect_incremental` using `graphify-out/.graphify_root` and `.graphifyignore` exclusions so the `39+` deleted/moved `wiki/` paths appear in `deleted_files` and the restructured `.md` files appear in `new_files` (never altering `.graphifyignore` unless missing an exclusion; verified `.graphifyignore` cleanly includes `skills/deep-analysis/wiki/`).
2. Perform semantic extraction for changed/moved Markdown documents per `graphify` (`--update` pipeline), run `build_merge(..., graph_path='graphify-out/graph.json', prune_sources=deleted, root=INPUT_PATH, ...)` so obsolete `computations/`, `concepts/`, and `playbooks/01..11-*` nodes/edges are pruned completely before regenerating `GRAPH_REPORT.md`, `graph.html`, and saving the updated `manifest.json` (remembering Graphify temp cleanup of `.graphify_*` transient staging files while leaving `graph.json`, `GRAPH_REPORT.md`, `graph.html`, `manifest.json` clean, and NOT running `git commit`/`push`).
3. Verify Graphify retrieval directly via `mcp/graphify` (`query_graph` / `graph_stats` with explicit `project_path` and `demote_docs=false`) against `features/`, `playbooks/`, and `evaluation/` nodes to ensure real causal edges resolve with zero stale legacy `source_file` attributes.
4. Execute every check in `## Verification Contract` (`G1..G8`) in read-only PowerShell sessions and assert exit code `0` on all checks, `0` changes under `data/`, and `0` stray script files in workspace root.

**Patterns to follow:** `skills/post-review/references/03-巡检与Evo环境.md` §8.5; `graphify/references/update.md` `detect_incremental` -> `build_merge(..., prune_sources=..., root=...)`.

**Test scenarios:**
- Covers AE4: `graphify-out/graph.json` contains `0` `source_file` paths matching `skills/deep-analysis/wiki/(computations/|concepts/|playbooks/(0[1-9]|1[0-1])-)`, active nodes cover the reorganized `features/`, `playbooks/`, `evaluation/`, and `evaluation/evidence/` files, and `git status --porcelain -- data` outputs nothing.

**Verification:** All `8` gates in `## Verification Contract` pass after the final edit with zero warnings or leftover temporary scripts, and `query_graph` returns valid new-topology citations.

---

## Verification Contract

All verification commands below were executed against the unchanged repository on `2026-11-16` to record exact pre-change failing baselines (`Current Baseline`). Every gate fails on the unchanged repository (or passes its protected freeze baseline) and must output `PASS` post-refactor with zero temporary script files created on disk.

### Gate Summary Matrix

| Gate | Requirement | Current Baseline (Measured `2026-11-16`) | Target Post-Refactor State |
| :--- | :--- | :--- | :--- |
| G1. Pure Markdown & Topology Count | R1, R2, R3, AE1 | `43` files, `0` non-`.md`, `computations/` & `concepts/` present (`forbidden=2`), `3` missing target dirs | `42` files, `0` non-`.md`, `computations/` & `concepts/` absent, `4/4` target dirs (`9 + 12 + 5 + 14 + 2 = 42`) |
| G2. Zero SQL/MCP Leak & Zero Numeric Prefixes | R2, R4, AE3 | `36` numeric-prefixed files, `2/2` evidence `03-`/`05-` collisions, `leak1=32` (`29` SQL/MCP + `3` skill-path lines) + `leak2=6` `index.md` `Q[1-6]` lines | `0` numeric-prefixed files, `0` prefix collisions, `0` SQL/MCP/skill-path leaks in active wiki files |
| G3. OKF v0.2 Structural & Anchor Conformance | R5, AE2 | Root `index.md` valid (`okf_version: "0.2"`), `3` missing sub-indexes (`features/`, `evaluation/`, `evaluation/evidence/`) | Root `index.md` carries `okf_version: "0.2"` (`<= 15,000` B) & `## 三`/`## 四`; all `4` sub-`index.md` have `0` FM; all `36` cards carry `type:` |
| G4. Honest `machine-confirmed` Provenance | R5, AE2 | `66` provenance findings across `30` `human:` cards (`18` stale `human:` `< generated.at`, `12` missing `process:`) | `0` cards with `verified.at < generated.at`, `0` unreviewed stale `human:` claims (`36` cards cleanly `machine-confirmed`) |
| G5. File Size Read-Budget Guard | R5 | Max wiki file `39,543` B (`oversized=0`, `index.md` `14,763` B, `log.md` `35,110` B) | Every `.md` file `< 46,080` B; `wiki/index.md <= 15,000` B |
| G6. Wiki Internal Relative Link & YAML Path Integrity | R4, R5, AE3 | `0` pre-move broken internal links (legacy paths under `concepts/` & `playbooks/01..11` intact) | `0` broken Markdown links `[...](...)`, `0` broken YAML relative paths (`parent:`, `instead:`, `resource:`), all footnotes resolved |
| G7. Atomic External Callers, Anchors & Stage 2 Preservation | R2, R6, R9, AE1, AE3, AE4 | `extHits=32` matching lines (`40` legacy tokens across `6` external files), `anchors=3` broken `#L` anchors, `Stage 2` `9+2` intact, `dataDirty=0` | `0` legacy token hits outside excluded logs/specs/history; `0` dead `#L` anchors in `skills/`; `Stage 2` SQL/1129 intact; `0` `data/` diffs |
| G8. Graphify Pruning & Zero Script Hygiene | R10, AE4 | `graph.json` has `gLegacy=1773`, `gFeat=0`, `gEval=0`; `tmp=0` root scripts | `0` legacy `wiki` `source_file` hits in `graph.json`; new layer nodes indexed & queryable; `0` temp `.py/.ps1/.js/.sh` scripts |

### Executable Read-Only Verification Predicates (Windows PowerShell)

#### G1 + G2 + G5. Topology, File Budget, Prefix Removal, and Pure Domain Check

```powershell
$wikiRoot = (Resolve-Path 'skills/deep-analysis/wiki').Path
$all = Get-ChildItem $wikiRoot -Recurse -File
$md = $all | Where-Object { $_.Extension -eq '.md' }
$nonMd = $all | Where-Object { $_.Extension -ne '.md' }
$layers = @('features','playbooks','evaluation','evaluation/evidence')
$missing = $layers | Where-Object { -not (Test-Path (Join-Path $wikiRoot $_)) }
$forbidden = @('computations','concepts','raw','references') | Where-Object { Test-Path (Join-Path $wikiRoot $_) }
$ord = @($md | Where-Object { $_.Name -match '^\d{2}-' })
$oversized = @($md | Where-Object { $_.Length -ge 46080 })
$idxBytes = (Get-Item (Join-Path $wikiRoot 'index.md')).Length
$wikiNonLog = $md | Where-Object { $_.Name -ne 'log.md' }
$asciiLeak = 'execute_ontology_query|finish_ontology_task|devig_oo_epc|computations/|Query #|\bSELECT\b|\bMCP\b|evo-semantic|sports-math|skills/(?:post-review|deep-analysis/references|deep-analysis/SKILL)'
$leak1 = @($wikiNonLog | Select-String -Pattern $asciiLeak -CaseSensitive -Encoding UTF8)
$leak2 = @(Select-String -Path (Join-Path $wikiRoot 'index.md') -Pattern 'Q[1-6]' -CaseSensitive -Encoding UTF8)
$countsOk = (
  $md.Count -eq 42 -and $nonMd.Count -eq 0 -and $missing.Count -eq 0 -and $forbidden.Count -eq 0 -and
  (Get-ChildItem (Join-Path $wikiRoot 'features') -File).Count -eq 9 -and
  (Get-ChildItem (Join-Path $wikiRoot 'playbooks') -File).Count -eq 12 -and
  (Get-ChildItem (Join-Path $wikiRoot 'evaluation') -File).Count -eq 5 -and
  (Get-ChildItem (Join-Path $wikiRoot 'evaluation/evidence') -File).Count -eq 14
)
if (-not $countsOk -or $ord.Count -ne 0 -or $oversized.Count -ne 0 -or $idxBytes -gt 15000 -or $leak1.Count -ne 0 -or $leak2.Count -ne 0) {
  Write-Error "G1/G2/G5 FAIL: md=$($md.Count) nonMd=$($nonMd.Count) missing=$($missing.Count) forbidden=$($forbidden.Count) ord=$($ord.Count) oversized=$($oversized.Count) idx=$idxBytes leak1=$($leak1.Count) leak2=$($leak2.Count)"
  exit 1
}
'G1_G2_G5_PASS'
```

#### G3 + G4 + G6. OKF v0.2 Compliance, Honest Provenance, and Full Internal Link / YAML Integrity

```powershell
$wikiRoot = (Resolve-Path 'skills/deep-analysis/wiki').Path
$rootIdxText = [System.IO.File]::ReadAllText((Join-Path $wikiRoot 'index.md'), [System.Text.Encoding]::UTF8)
if ($rootIdxText -notmatch '(?s)^---\r?\nokf_version:\s*"0\.2"\r?\n---' -or $rootIdxText -notmatch '(?m)^## 三、' -or $rootIdxText -notmatch '(?m)^## 四、') {
  Write-Error "G3 FAIL: Root index.md missing okf_version or preserved §三/§四 headings"; exit 1
}
$errors = @()
foreach ($sub in @('features','playbooks','evaluation','evaluation/evidence')) {
  $subIdx = Join-Path $wikiRoot "$sub/index.md"
  if (-not (Test-Path $subIdx)) { $errors += "MISSING_SUBINDEX: $sub/index.md"; continue }
  $st = [System.IO.File]::ReadAllText($subIdx, [System.Text.Encoding]::UTF8)
  if ($st -match '^(?s)---\r?\n') { $errors += "SUBINDEX_HAS_FM: $sub/index.md" }
}
$cards = Get-ChildItem $wikiRoot -Recurse -Filter '*.md' | Where-Object { $_.Name -notin @('index.md','log.md') }
foreach ($c in $cards) {
  $txt = [System.IO.File]::ReadAllText($c.FullName, [System.Text.Encoding]::UTF8)
  $rel = $c.FullName.Replace($wikiRoot + '\','').Replace('\','/')
  if ($txt -notmatch '(?s)^---\r?\n(.*?)\r?\n---') { $errors += "NO_FM: $rel"; continue }
  $fm = $matches[1]
  if ($fm -notmatch '(?m)^type:\s*\S+') { $errors += "NO_TYPE: $rel" }
  if ($fm -match 'by:\s*human:') { $errors += "UNREVIEWED_HUMAN_STAMP: $rel" }
  if ($fm -notmatch 'by:\s*process:') { $errors += "NO_MACHINE_CONFIRMED: $rel" }
  if ($fm -match '(?s)generated:.*?at:\s*"?([^"\s]+)"?') {
    $g = [DateTimeOffset]::Parse($matches[1])
    foreach ($vm in [regex]::Matches($fm, 'by:\s*\S+\s+at:\s*"?([^"\s]+)"?')) {
      if ([DateTimeOffset]::Parse($vm.Groups[1].Value) -lt $g) { $errors += "STALE_VERIFIED: $rel" }
    }
  } else { $errors += "NO_GEN_AT: $rel" }
  foreach ($ym in [regex]::Matches($fm, '(\.\.?/[^\s"\)\]]+\.md)')) {
    if (-not (Test-Path (Join-Path $c.DirectoryName $ym.Groups[1].Value))) { $errors += "BROKEN_YAML_REL in ${rel}: $($ym.Groups[1].Value)" }
  }
}
$allMd = Get-ChildItem $wikiRoot -Recurse -Filter '*.md'
foreach ($f in $allMd) {
  $rel = $f.FullName.Replace($wikiRoot + '\','').Replace('\','/')
  $raw = [System.IO.File]::ReadAllText($f.FullName, [System.Text.Encoding]::UTF8)
  $scrub = [regex]::Replace($raw, '`[^`]+`', '')
  foreach ($lm in [regex]::Matches($scrub, '\[[^\]]+\]\(([^)#\s][^)\s]*?)(?:#[^)\s]*)?\)')) {
    $t = $lm.Groups[1].Value
    if ($t -match '^https?://') { continue }
    if (-not (Test-Path (Join-Path $f.DirectoryName $t))) { $errors += "BROKEN_MD_LINK in ${rel}: $t" }
  }
}
if ($errors.Count -ne 0) { $errors | ForEach-Object { Write-Error $_ }; exit 1 }
'G3_G4_G6_PASS'
```

#### G7 + G8. Cross-Repo Zero Legacy Tokens, Line Anchors, Stage 2 Survival, Immutable `data/`, and Graphify Pruning

```powershell
$extFiles = @('AGENTS.md','README.md') + (Get-ChildItem 'skills' -Recurse -Filter '*.md' -File | Where-Object { $_.FullName -notmatch '\\wiki\\' } | ForEach-Object { $_.FullName })
$extRx = 'wiki/computations|q1-to-q6|wiki/concepts|concepts/(?:evidence|\d{2}[^\s\)]*|\*)|playbooks/(?:0[1-9]|1[0-1])[^\s\)]*'
$extHits = @($extFiles | ForEach-Object { Select-String -Path $_ -Pattern $extRx -Encoding UTF8 })
$stage2 = @(Select-String -Path 'skills/deep-analysis/SKILL.md' -Pattern 'execute_ontology_query|devig_oo_epc_batch|1129' -Encoding UTF8)
$ref01 = @(Select-String -Path 'skills/deep-analysis/references/01-看数与物理基准.md' -Pattern '1129|devig_oo_epc_batch' -Encoding UTF8)
$demoOk = (Get-Content 'skills/recommendation/SKILL.md' -Encoding UTF8 | Select-String -Pattern 'playbooks/demo\.md').Count -ge 1
$dataDirty = @(git status --porcelain -- data)
$anchorErrors = @()
foreach ($sf in (Get-ChildItem 'skills' -Recurse -Filter '*.md' -File)) {
  $sc = [System.IO.File]::ReadAllText($sf.FullName, [System.Text.Encoding]::UTF8)
  foreach ($am in [regex]::Matches($sc, '([^\s"`\(\)]+\.md)#L(\d+)')) {
    $p = $am.Groups[1].Value; $ln = [int]$am.Groups[2].Value
    $resolved = if (Test-Path $p) { Resolve-Path $p } elseif (Test-Path (Join-Path $sf.DirectoryName $p)) { Resolve-Path (Join-Path $sf.DirectoryName $p) } else { $null }
    if (-not $resolved) { $anchorErrors += "DEAD_FILE in $($sf.Name): $p#L$ln"; continue }
    $lines = [System.IO.File]::ReadAllLines($resolved.Path, [System.Text.Encoding]::UTF8)
    if ($ln -lt 1 -or $ln -gt $lines.Count -or [string]::IsNullOrWhiteSpace($lines[$ln-1]) -or $lines[$ln-1].Trim() -eq '---') { $anchorErrors += "BAD_ANCHOR in $($sf.Name): $p#L$ln" }
  }
}
$gtxt = [System.IO.File]::ReadAllText((Resolve-Path 'graphify-out/graph.json'), [System.Text.Encoding]::UTF8)
$gLegacy = [regex]::Matches($gtxt, '"source_file":\s*"skills/deep-analysis/wiki/(?:computations/|concepts/|playbooks/(?:0[1-9]|1[0-1])-)[^"]*"').Count
$gFeat = [regex]::Matches($gtxt, '"source_file":\s*"skills/deep-analysis/wiki/features/[^"]*"').Count
$gEval = [regex]::Matches($gtxt, '"source_file":\s*"skills/deep-analysis/wiki/evaluation/[^"]*"').Count
$tmpScripts = @(Get-ChildItem -File | Where-Object { $_.Extension -in @('.py','.ps1','.js','.bat','.sh') })
if ($extHits.Count -ne 0 -or $stage2.Count -lt 3 -or $ref01.Count -lt 2 -or -not $demoOk -or $dataDirty.Count -ne 0 -or $anchorErrors.Count -ne 0 -or $gLegacy -ne 0 -or $gFeat -eq 0 -or $gEval -eq 0 -or $tmpScripts.Count -ne 0) {
  Write-Error "G7/G8 FAIL: extHits=$($extHits.Count) s2=$($stage2.Count) r01=$($ref01.Count) demo=$demoOk dataDirty=$($dataDirty.Count) anchors=$($anchorErrors.Count) gLegacy=$gLegacy gFeat=$gFeat gEval=$gEval tmp=$($tmpScripts.Count)"
  exit 1
}
'G7_G8_PASS'
```

Also verify manually via `mcp/graphify` `query_graph(project_path="<workspace-root>", question="OO-EPC 去水与平半锁平退盘张力", demote_docs=false)` that returned `source_file` citations point cleanly to `features/`, `playbooks/`, and `evaluation/`.

---

## Definition of Done

- [ ] `U1` completed: `skills/deep-analysis/wiki/computations/` deleted (`0` SQL/MCP files left in `wiki/`) and root `wiki/index.md` updated cleanly with `okf_version: "0.2"`, `<= 15,000` bytes, pure-domain §三 routing rows (`9` rows, `Q1..Q6` tags removed), preserved §四 `draft` pool, and three-layer navigation (`§一`, `§二`, `§五`).
- [ ] `U2` completed: `skills/deep-analysis/wiki/features/` populated with `features/index.md` (no YAML frontmatter) plus `8` unnumbered feature cards stripped of SQL/MCP/skill leaks, re-linked across the bundle, and tagged honestly as `machine-confirmed`.
- [ ] `U3` completed: `skills/deep-analysis/wiki/playbooks/` populated with `3`-cluster `playbooks/index.md` (no YAML frontmatter) plus `11` unnumbered tactical cards, `crushing-vig-suppression.md` purified of MCP/Query identifiers, and all trust metadata honestly updated.
- [ ] `U4` completed: `skills/deep-analysis/wiki/evaluation/` (`evaluation/index.md` + `4` cards) and `evaluation/evidence/` (`evaluation/evidence/index.md` + `13` exact-year-slug empirical cards) populated cleanly with `0` SQL/MCP leaks, `0` prefix collisions, intact `19`-paper anchors/tables, valid YAML/body cross-links, and obsolete `concepts/` removed.
- [ ] `U5` completed: All `32` legacy lines (`40` tokens) across `AGENTS.md`, `skills/deep-analysis/`, and `skills/post-review/` plus `README.md` migrated cleanly; `post-review/references/03#L16` anchors re-anchored to real post-edit lines; `Stage 2` SQL/1129, `recommendation/SKILL.md` `playbooks/demo.md`, `data/pipeline.md`, `docs/specs/OKF-SPEC-v0.2.md`, and `data/*/` untouched.
- [ ] `U6` completed: `skills/deep-analysis/wiki/log.md` opens with a structured `## 2026-11-16` entry documenting all removed, renamed, and migrated files (`< 46,080` bytes total, `0` broken links).
- [ ] `U7` completed: `graphify-out/` incrementally updated via deletion-pruning `--update`, Gates `G1..G8` return `PASS` after final edits with `0` temp scripts on disk, and workspace changes remain unstaged/uncommitted awaiting explicit owner Git instruction.
