---
title: "Wiki 纯领域战法树武器库与 OKF v0.2 职责隔离重构计划"
type: refactor
date: 2026-11-16
topic: refactor-wiki-okf-xgboost-3layer
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: knowledge-work
---

## Goal Capsule

**Objective:** 让足球推演 Agent 能按盘口特征找到适用的因果战法树、检查反证并追溯验证依据，而不必在知识库中辨认查询模板、工具接口或执行工位细节。
**Means:** 删除计算契约副本并将执行绑定归还既有工位；Wiki 保留三个并列且内部扁平的知识目录，evaluation/ 将4张评估卡与13张证据卡同层存放、单索引分组，迁移目标为41份 Markdown（KTD2、KTD4）。
**Product Authority:** 本轮主人明确要求 Wiki 成为类似多棵 XGBoost 树的知识武器库，借鉴 XGBoost／MLP 的分层组织并符合 OKF 官方规范，明确排除 MCP、SQL。延续原计划的零业务代码、三层目录、不新增论文与历史冻结边界；本轮授权修订计划，实际迁移待主人批准。
**Execution Profile:** `knowledge-work` (structured OKF v0.2 knowledge bundle migration, cross-repo pointer synchronization, and Graphify incremental sync; zero Python/SQL/runtime code modifications).
**Stop Conditions:** Halt execution immediately if any target card exceeds `46,080` bytes after rewrite, any academic formula/table/footnote is dropped, any Stage 2 SQL/1129 execution instruction is lost from `skills/deep-analysis/`, or any file under `data/*/` is modified.
**Open Blockers:** 无待补充的产品范围问题。迁移执行及最终 OKF 合规验收尚未进行；Graphify 官方语义更新方式须在执行前核实符合宿主零临时脚本边界。

---

## Product Contract

### Summary

本次重构将 `skills/deep-analysis/wiki/` 组织为**特征概念 → 多棵因果战法树 → 评估与证据**的纯 Markdown 领域知识库。目录负责检索，卡片内部的条件分支负责表达知识；只改目录名称不足以完成本次目标。执行 Skill 读取知识并负责实际推演，Wiki 不依赖任何工具供应商、查询接口或任务回执。

### Architectural Intent

| 参考对象 | 借鉴到 Wiki 的结构 | 不作出的能力声明 |
| :--- | :--- | :--- |
| XGBoost 的树集成 | 一张战法卡表达一棵条件树，多张卡覆盖不同盘口机理；以反证和样本外结果约束适用性 | Markdown 卡并非训练所得的梯度提升树；树之间不天然正交，不存在已学得的残差或权重 |
| MLP 的分层变换 | 特征定义与特征组合分开，最终判断与评估分开；上层复用下层概念 | 文件夹不是隐藏层，不提供反向传播、激活函数或自动学习能力 |
| OKF v0.2 | Markdown、知识卡 frontmatter、标准互链、来源、索引及日志 | OKF 不规定三层目录，也不要求模型、数据库、计算节点或专用工具 |

**直接成因已核实：** `skills/deep-analysis/wiki/log.md` 的 `2026-11-15` 条目记录了为对齐 OKF §10 新增 `computations/`；知识卡同时保留工具调用与查询编号，造成领域知识和执行规约交叉维护。官方 §10 是可选扩展；选择纯领域 Bundle 与符合 OKF 不冲突。不能把“支持受证计算”解释成“每个 Wiki 必须承载受证计算”。

| 归属 | 唯一职责 | 不存放的内容 |
| :--- | :--- | :--- |
| `features/` | 定义市场先验、盘口时序、跨市场关系、机构行为与阵容信息的含义、公式及适用范围 | 数据表字段映射、机构编号名册、工具参数 |
| `playbooks/` | 表达“适用条件 → 支撑证据 → 竞争解释／反证 → 条件性判断与失效边界” | 查询编号、调用步骤、任务状态、固定投票权重 |
| `evaluation/` | 保存评分、校准、反泄漏方法及原典证据；证据也可被前两层直接引用 | 比赛账本、运行结果、自动训练流水线 |
| 执行 Skill 与现有计算工具 | 获取数据、确定性计算、选择战法、冲突裁决和输出封存 | Wiki 中的第二份实现或供应商绑定副本 |

沿用已有三层映射，避免另建 `xgboost/` 与 `mlp/` 两套同义知识库。新增的是战法内部的清晰分支表达，不新增训练系统或额外目录层级。

**扁平化取舍：** 当前评估与证据合计17张正文卡，用一份索引的两个标题分组即可清楚导航；再加子目录会多一层跳转、一份索引及额外的相对路径深度。按主人本轮偏好，三大知识目录内部均只放文件。评估方法与原典证据保留各自独立卡片、类型和来源，用索引及标准互链表达关系；不将扁平化误解为合并正文或删除学术证据。此布局符合 OKF §3 的自主目录组织与 §8 的标题分组索引。

```mermaid
flowchart LR
  F["features：领域特征定义"] --> T1["战法树 A"]
  F --> T2["战法树 B"]
  F --> TN["其余战法树"]
  T1 --> J["Wiki 外：执行工位核对反证并裁决"]
  T2 --> J
  TN --> J
  E["evaluation：验证与校准依据"] -.约束.-> J
  S["共享原典证据"] -.支撑.-> F
  S -.支撑.-> T1
  S -.支撑.-> E
```

一张卡内部用标准 Markdown 标题、列表或表格表达树：**场景成立 → 联合证据支持 → 竞争解释是否更强 → 条件性结论**；任一环节缺证或被反证，明确适用性未确认，不增造预测。该表达重排既有知识，不要求在卡中嵌入 Mermaid、代码或自创 YAML 规则语言。

### Problem Frame

当前 `skills/deep-analysis/wiki/`（共 `43` 个 `.md` 文件）存在四类影响检索精度与系统整洁度的结构性问题：

- **职责污染与双写漂移**：`skills/deep-analysis/wiki/computations/`（`index.md` 与 `q1-to-q6-sanctioned-queries.md`）把 `evo-semantic/execute_ontology_query` 与 6 条查询职责与执行绑定混入纯领域知识库；完整 SQL 模板实际驻留主 Skill，，与 `skills/deep-analysis/SKILL.md` 及 `skills/deep-analysis/references/01-看数与物理基准.md` 形成双头维护，违背单一真相源（SSOT）。
- **扁平数字排序与文件名冲突**：当前 `concepts/` 混合了前置输入特征与后置校准评估（`01..12`），`playbooks/` 依赖 `01..11` 序号前缀，且 `concepts/evidence/` 存在双重 `03-`、缺失 `04-`、双重 `05-` 命名冲突，既削弱语义定位，也容易在目录扩容时重演错号。
- **OKF v0.2 信任元数据陈旧与规范边界模糊**：仓库内至少 `18` 张卡片（`concepts/` 下 `01, 02, 04, 08, 09, 10, 11` 共 `7` 张与 `playbooks/` 全部 `11` 张）的 `verified`（`human:i0ivi0i`）时间戳早于 `generated.at`（此现象本身不违反OKF §5.2）（`2026-11-15T09:31:33Z`）；`skills/deep-analysis/wiki/index.md` 第 9 行亦仍引用已不打算落盘的 §10 计算绑定规则。
- **跨仓引用分散但历史不可篡改**：全仓已有 `80` 处活跃指针指向旧路径（横跨 `AGENTS.md`、`README.md`、`skills/deep-analysis/`、`skills/post-review/`），同时 `data/*/` 历史比赛复盘快照属于不可变审计存证，不能随目录迁移一并改写。

### Key Decisions

- **零业务代码映射 XGBoost 模块化架构** *(session-settled: user-approved — chosen over adding Python XGBoost model training/prediction scripts: preserve AGENTS.md zero-business-code discipline while borrowing feature separation and conditional-tree organization without claiming trained residuals, orthogonality, or model weights)* — Governs R1, R3, R8.
- **Wiki 纯 Markdown 化并彻底移除 SQL/MCP** *(session-settled: user-directed — chosen over keeping or slimming wiki/computations/: per OKF SPEC §11, Attested Computation §10 is optional, so pure domain bundles stay free of SQL and MCP wiring while skills/deep-analysis/SKILL.md and references/01 remain sole owners of query execution)* — Governs R1, R2, R6, R12.
- **三大知识目录内部扁平化** *(session-settled: user-directed — chosen over retaining a nested evidence directory: 主人本轮偏好扁平结构；evaluation/ 内评估与证据同层存放，统一索引按标题分组；替代旧版嵌套设计，保留三层职责与全部知识正文)* — Governs R3, R4, R6.
- **全量语义命名与子索引无 Frontmatter** *(session-settled: user-approved — chosen over retaining 01..12 ordinal prefixes: eliminate number-collision bugs by naming cards semantically and keeping every directory index.md free of YAML frontmatter per OKF §8)* — Governs R4, R5.
- **不引入新学术论文与新指标** *(session-settled: user-directed — chosen over simultaneously adding Hubacek 2019, new base_margin theory, or RPS metrics: lock structural migration and link integrity first without altering domain predictions)* — Governs R8.
- **诚实回退审阅状态并保留相对路径** *(session-settled: user-approved — chosen over backdating human verification timestamps or forcing absolute URLs: modified or re-linked cards honestly revert to machine-confirmed under the local conservative review policy until owner sign-off; OKF §5.3 only defines the resulting tier, and cards keep standard relative `../` Markdown links for both OKF compatibility and GitHub/IDE clickability)* — Governs R5, R7.
- **活跃引用原子迁移与历史快照冻结** *(session-settled: user-approved — chosen over rewriting sealed match histories: update all active callers, docs, and graphify-out/ in one migration pass while leaving data/*/ strictly untouched)* — Governs R6, R7, R9, R10.

### Requirements

#### Pure Domain Armory & Boundary Isolation

R1. `skills/deep-analysis/wiki/` 必须 100% 保持纯 `.md` 文档资产；严禁在 `wiki/` 内存放任何 `.py`、`.sql`、`.ps1`、`.sh`、`.json`、数据库脚本或执行型 `references/` 目录。
R2. 完全删除 `skills/deep-analysis/wiki/computations/`（含两份文件）；六段生产 SQL 与工具执行入口由 `skills/deep-analysis/SKILL.md` 持有，名册与覆盖解释归 `skills/deep-analysis/references/01-看数与物理基准.md`。删除前逐项确认没有执行规则丢失；Phase 1 落库仍由 `data/pipeline.md` 约束，不另建副本。

#### Three-Layer Domain Knowledge Topology & OKF v0.2 Compliance

R3. `skills/deep-analysis/wiki/` 根目录仅保留根入口 `index.md`、变更日志 `log.md` 与 `3` 个顶层语义子目录（按当前迁移清单共 `41` 个 `.md`；该数量不是未来知识扩充上限）：
- `features/`（`1` 份 `index.md` + `8` 张特性卡片）：承载市场先验与去水、时序、欧亚映射、盘型分类、庄家行为、共识、进球与阵容概念；不把它称为已存在的 `base_margin` 模型输入接口。
- `playbooks/`（`1` 份 `index.md` + `11` 张战术卡片）：承载多棵因果条件树，并在 `playbooks/index.md` 与根 `wiki/index.md` 中按【微观结构与洗盘 / 让球与大小球背离 / 多家共识与抽水压制】三大簇组织索引；不声称树之间天然正交。
- `evaluation/`（`1` 份 `index.md` + `4` 张评估卡片 + `13` 份实证论文数据卡，共18份文件）：评估与证据同层存放，索引按“评估与校准方法”“原典证据与实证表”分组；不设子目录。
R4. 彻底移除 `features/`、`playbooks/` 与 `evaluation/` 下所有 `01..12` 数字序号前缀，解决当前 `evidence/` 中 `03-` 重复、`04-` 缺失与 `05-` 重复问题：`concepts/` 中的 `12` 张卡片严格按既定语义映射迁入 `features/` 与 `evaluation/`（见下表）；`playbooks/` `11` 张卡片剥离 `01..11` 前缀，命名为 `head-fake.md`、`reverse-inducement.md`、`price-over-handicap.md`、`tiered-defense-mismatch.md`、`draw-compression-lock.md`、`ou-handicap-divergence.md`、`false-favorite-trap.md`、`late-whipsaw-wash.md`、`crushing-vig-suppression.md`、`multi-book-consensus-collapse.md`、`deep-water-resistance.md`；`evaluation/` `13` 张卡片采用无冲突作者-年份/主题语义短名（如 `nineteen-papers-execution-matrix.md`、`goto-<year>-tables.md` 等）。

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
- 三份子目录导航 `features/index.md`、`playbooks/index.md`、`evaluation/index.md` 均不得包含 YAML frontmatter。
- 每张正文知识卡具备有效 YAML 与非空 `type`。按本地保守策略，迁移内容实际核对后才记录 `process:` 机器验证；不假冒主人签字，不把格式核对写成战法有效性验证。OKF §5.2 允许 `verified` 与 `generated.at` 独立，旧时间戳本身不是违规依据。保留来源、未知扩展字段和生命周期；不因改名刷新观测窗口、使用次数或样本外成绩。同步互链及真实 `[^source_id]` 脚注。文件体积预算是本项目选择，不是宿主通用上限或 OKF 要求。

```mermaid
flowchart TB
  subgraph Exec["Execution Skills (SQL & MCP Owners)"]
    DA["skills/deep-analysis/SKILL.md & references/01"]
    PL["data/pipeline.md (Stage 1 ETLX)"]
    PR["skills/post-review/SKILL.md"]
  end

  subgraph Wiki["skills/deep-analysis/wiki/ (41 Pure .md Files · OKF v0.2)"]
    Root["index.md & log.md"]
    F["features/ (8 Market Feature Concept Cards)"]
    P["playbooks/ (11 Conditional Domain Trees)"]
    E["evaluation/ (4 Scoring & Calibration Cards)"]
    EV["13 Empirical Table Cards（同目录文件）"]
  end

  DA -->|"Reads domain cards (no wiki SQL)"| Root
  PR -->|"Audits & updates log/cards"| Root
  Root --> F
  Root --> P
  Root --> E
  E --> EV
  PL -.->|"Stage 1 落库数据供 Stage 2 只读分析"| DA
```

#### Cross-Repo Integration, Graphify & Freeze Guards

R6. 原子级同步迁移全仓全部活跃跨文档引用，迁移后活跃引用中不得残留 `wiki/concepts/`、`wiki/computations/` 或任何旧数字前缀路径：
- `AGENTS.md` 与 `README.md` 中的知识库目录总览与概念/战术索引路径。
- `skills/deep-analysis/SKILL.md`、`skills/deep-analysis/references/02-三盘定价.md` 与 `skills/deep-analysis/references/03-裁决与交接.md`（其中 `SKILL.md` 清除 `computations/` 指向并完整保留 `1129` 剪刀差规则正文）。
- `skills/post-review/SKILL.md` 及其 `references/01-论文与庄家复盘.md`、`02-报告与记忆.md`、`03-巡检与Evo环境.md`、`04-累计战绩与复盘总表.md` 中的旧 `wiki/` 路径；`skills/recommendation/SKILL.md` 的占位示例 `playbooks/demo.md` 已无数字前缀且保留不变。
R7. 在 `skills/deep-analysis/wiki/log.md` 追加本次三层领域战法树 重构与 `computations/` 剥离的完整迁移流水与新旧路径对照摘要。
R8. 严格维持内容与代码冻结边界：不新增论文、指标、预测脚本或胜负规则。允许修改文件归属、语义名称、索引、互链与审阅状态，并将既有战法重排为可追溯条件树；不得增造条件、阈值、概率、投票权重或样本外成绩。
R9. 历史不可变审计保护：严禁修改 `data/*/` 目录下任何既往销售日的 `journal.md`、`meta.md`、`*.db` 或已封存 `cards/*.yaml` 契约卡中的历史路径文本。
R10. 知识库目录迁移与活跃调用点更新完成后，按 `skills/post-review/` 收尾规约执行 `graphify-out/` 增量同步，清理失效旧路径图谱节点并重新锚定 `features/`、`playbooks/` 与 `evaluation/` 因果边。
R11. 每张战法卡均明确：适用场景、特征组合、支撑证据、竞争解释／反证、条件性结论、失效或缺证分支。每个判断节点能追溯原有内容与来源；仅改目录名不能满足本条。多树冲突交由已有执行裁决规约处理，Wiki 不新增加权集成机制。
R12. 活跃 Wiki 不依赖生产表名与字段映射、供应商 ID 名册、查询编号、工具参数、任务回执及执行 Skill 路径。保留领域数学和“商业市场与零售市场分离观察”等原理；具体机构编号、输入池和调用实现归执行工位。历史 `log.md` 可用文字记载曾有的实现，但不能成为活跃执行入口。
R13. 迁移同时对齐 OKF §5 的生命周期、来源与信任语义，并修订既有维护工位以持续遵守；维护机制的唯一操作归属仍为 `skills/post-review/references/03-巡检与Evo环境.md` §8.5。Wiki 只保存知识、来源与状态，不复制维护步骤或新增定时任务。

#### Official Lifecycle and Maintenance

以下按官方 `SPEC.md` §5.1–5.5、§7–9 与 README 区分格式语义和项目维护策略；不把官方示例或参考 Agent 的实现当额外规范。

| 对象 | 官方含义 | 本项目维护边界 |
| :--- | :--- | :--- |
| `status` | `draft` 尚未审阅、可能不完整；`stable` 可供使用且为缺省值；`deprecated` 保留链接和历史、已非当前知识 | 维持现有样本外晋升／淘汰规则。机器核对迁移格式不能晋升战法，也不改变原状态。 |
| `stale_after` | 带时区的绝对时刻，`now >= stale_after` 即过期；过期与内容状态、信任层级分别判断 | 包含等号边界。阅读、移动文件或刷新生成时间均不自动续期；有新证据并完成复核后才按现有项目策略决定是否续期。过期本身不自动改变 `status` 或删除卡片。 |
| `generated` | 当前内容的产出者及最近有意义变更时间 | 真实改写后更新产出记录；仅阅读、改文件位置或重建索引不伪称知识得到重新验证。时间值带显式 UTC 偏移。 |
| `verified` 与信任层级 | 实际验证事件；无记录为 unverified，仅非人类验证为 machine-confirmed，含 `human:` 为 human-reviewed。与 `generated.at` 独立，是提示信号而非访问控制 | 按 R5 执行本地保守迁移降级策略，核对后才写对应记录；只做格式检查不能冒称原典内容复核或盲测。人工审核只能据实际发生的人工确认记录，维护工位不得自动追加主人签名。 |
| `sources`、使用与来源时效 | 每项 `resource` 可追溯；`usage_count` 是所标 `usage_window` 内的实际使用信号，`last_modified` 表示来源自身改变 | 不将改名、一般触发或改卡机械换算为使用次数。不清零、累加或扩展观测窗口来刷新外观；只在有真实统计依据时更新。来源改动与知识再生成分别记录。 |
| 索引、日志与退役 | 索引用于渐进发现；日志按日期倒序记录变化。`deprecated` 知识保留以供链接与历史追溯 | 退役知识退出活跃推荐，但保留既有文件、退役原因及适用的替代指针；待验证池合并／淘汰在原有日志保留原因、归属与追溯信息，不只删一行。当前结构迁移仍是41份文件，不为本条新建归档目录或模型。 |

**维护触发与唯一写者：** 复用现有赛后复盘、维护检查与主人明确要求，由 `post-review` 负责单写者更新；触发范围内先检查状态、过期时点、来源变化和已有验证，再决定复核、归并、晋升、标记退役或维持原样，最后同步受影响索引、日志与检索图谱。源资料不可得时记录未复核原因，不续期、不新增验证背书。此处描述维护结果，具体操作仅在归属附录维护。

**本地策略标注：** “3次复现、5场／70%、延至10场、21天日落、Route → Enrich → Fold → Four-Gate Mint”均为本项目策略，实际阈值与转移条件继续只由现有 `skills/post-review/references/01-论文与庄家复盘.md` 持有。本次不变更这些门槛；仅纠正“OKF Canonical Fold”等官方归属误称，并由维护附录单向引用，避免第二份状态机。

官方没有规定统一的周期时长，也不要求安装其示例 Agent、建立数据库或定时守护进程。源文档变化、到期检查与实际验证驱动维护；不得把日志倒序或移动目录当知识已最新的证明。

### Acceptance Examples

AE1. **执行边界隔离校验**：`skills/deep-analysis/wiki/` 全目录递归扫描仅包含 `41` 个 `.md` 文件且不存在 `computations/` 子目录；主会话与 `Stage 2` 推演仍可从 `skills/deep-analysis/SKILL.md` 与 `skills/deep-analysis/references/01-看数与物理基准.md` 完整获取 Query `#1..#6` 与 `1129` 剪刀差规则。
AE2. **OKF 诚实信任态校验**：对所有被移动、重命名或修改正文互链的卡片执行检查时，迁移内容未经主人重新复核时，按本地保守策略完成真实核对后记录机器验证；不得仅因时间戳先后认定违反OKF；全部 3 个子目录 `index.md` 第 1 行均无 `---` frontmatter。
AE3. **零断链与无序碰撞校验**：`evaluation/` 下 `13` 份实证卡文件名全部采用作者/主题语义短名且无重复序号前缀；全仓活跃目录（排除 `data/*/`、`docs/plans/`、`docs/specs/OKF-SPEC-v0.2.md` 示例）检索 `wiki/concepts/`、`wiki/computations/` 或旧 `playbooks/0`..`11` 路径时命中数为 `0`。
AE4. **历史快照零污染校验**：迁移完成后校验 `data/*/` 下既有的 `journal.md` 与 `cards/*.yaml` 均无未授权写入，`graphify-out/` 查询新节点 `features/`、`playbooks/`、`evaluation/` 可正常解析邻接关系且无孤儿旧路径节点。
AE5. **战法树验收**：逐张检查11张战法卡，能够从条件追到支持、反证和条件性结论；证据不足的分支不产生编造预测。每个节点对应原有知识，不把同源证据在多棵树中计为独立票。
AE6. **更换工具仍成立**：在纸面上更换查询接口或机构编号，Wiki 的领域知识无需改动；执行工位负责适配。命中文本关键词只是排查入口，不能替代这项职责核验。
AE7. **生命周期维护验收**：分别走读尚未到期、刚好到期、已退役、来源变化但未复核、真实机器／人工复核五类场景；到期按含等号边界标记陈旧而不自动删除，缺证不续期或冒签，退役可追溯，结构迁移不增加样本成绩或使用次数。

### Scope Boundaries

**In Scope:**
- 删除 `skills/deep-analysis/wiki/computations/` 下 `2` 个文件并清除根 `wiki/index.md` 对 §10 SQL/MCP 的引用。
- 重组 `skills/deep-analysis/wiki/` 为 `features/`（9份）、`playbooks/`（12份）、`evaluation/`（18份），连同根 `index.md` 与 `log.md` 共41份纯 Markdown；三个目录内均不再嵌套目录。
- 剥离全部内容卡与实证卡的 `01..12` 数字前缀并重塑相对互链、YAML 诚实状态、溯源脚注及 `wiki/log.md`。
- 原子迁移 `AGENTS.md`、`README.md`、`skills/deep-analysis/` 与 `skills/post-review/` 中全部活跃旧路径，并同步更新 `graphify-out/`。
- 按 R13 修正现有维护工位的来源、时效和验证语义及官方归属标注；继续沿用既有业务状态机，不新建维护系统。

**Out of Scope:**
- 在仓库内编写、训练或运行任何 XGBoost `.py` 模型脚本或变更 `sports-math` / `ETLX` 代码逻辑。
- 新增 Hubáček (2019)、`base_margin` 公式正文、RPS 指标或任意尚未录入知识库的新学术论文摘要。
- 修改或重写 `data/*/` 下任何历史比赛复盘 `journal.md`、`.db` 或 `cards/*.yaml` 存证。
- 修改 `docs/specs/OKF-SPEC-v0.2.md` 原文或 `skills/recommendation/SKILL.md` 的虚拟演示占位 `playbooks/demo.md`。
- 执行 `git commit`、`git push` 或建立临时 Git 分支（未获主人明确指令不触碰 Git 写入）。

### Success Criteria

- `skills/deep-analysis/wiki/` 仅存在 `index.md`、`log.md` 与 `features/`、`playbooks/`、`evaluation/`（内部均为单层文件）共 `41` 个纯 `.md` 文件，无 `computations/`、无非 Markdown 文件、无任何超过 `46,080` 字节的单文件。
- 所有 `3` 个子目录 `index.md` 无 YAML frontmatter，根 `wiki/index.md` 携带 `okf_version: "0.2"` 且无 §10 执行依赖陈述。
- 每张知识卡相对 Markdown 链接、YAML 字段与正文 `[^source_id]` 脚注引用及对应定义可完整解析，审阅记录与实际核验范围一致；OKF §5.2 允许验证早于最近内容更新，不能仅凭时间顺序认定造假。
- 全仓活跃文件（`AGENTS.md`、`README.md`、`skills/`）零残留 `wiki/concepts/`、`wiki/computations/` 或数字前缀 `playbooks/01..11` 引用，`Stage 2` Query `#1..#6` 执行链路完好无损。
- `data/*/` 历史快照零变更，`graphify-out/` 增量重建完成且旧路径节点清理干净。
- 生命周期与维护工位通过 AE7；官方格式语义与项目业务门槛可明确区分，后续维护不自动续期、改样本成绩或追加人工签字。

### Dependencies / Assumptions

- 本仓 `docs/specs/OKF-SPEC-v0.2.md` 维持当前 OKF v0.2 规约权威口径（`type` 唯一必填，§10 可选，子索引无 frontmatter）。
- `skills/deep-analysis/SKILL.md` 持有六段查询与执行入口；`references/01-看数与物理基准.md` 持有名册与覆盖解释。删除前按 R2 核对，不假定附录也有六段 SQL。
- `.graphifyignore` 与 `.gitignore` 不含硬编码旧子目录排除规则，可平滑配合 `graphify-out/` 增量重索引。

### Outstanding Questions

#### Resolve Before Planning

None.

#### Deferred to Planning

- 在 `ce-plan` 生成逐文件迁移映射时，逐一核读 `concepts/evidence/` `13` 份文件现有正文与来源元数据，锁定各作者论文精确出版年份后缀，确保新文件名零推测、零冲突。
- 在 `ce-plan` 实施阶段核验当前工作区 `graphify-out/` 增量更新与旧节点清理的具体 CLI/MCP 调用参数，防止残留悬空边。

### Sources / Research

以下官方原文已于 `2026-11-16` 通过只读 HTTP 核对；本轮没有重新审查全部足球论文：

- [GoogleCloudPlatform/open-knowledge-format SPEC v0.2](https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/SPEC.md)：§3 目录按领域自主组织；§5.2 明确 `verified` 与 `generated.at` 独立；§8 索引；§10 可选受证计算；§11 合规。未采用可选计算类型，不影响纯领域 Bundle 合规。
- [XGBoost 官方树集成说明](https://xgboost.readthedocs.io/en/stable/tutorials/model.html)：监督学习、加法树模型、目标函数与训练；本项目只借鉴组织思想，不声称实现这些学习机制。
- [scikit-learn 官方 MLP 说明](https://scikit-learn.org/stable/modules/neural_networks_supervised.html)：输入、隐藏变换、输出及学习权重；用于明确分层类比的边界。
- [OKF 官方 README](https://github.com/GoogleCloudPlatform/open-knowledge-format#readme) 与 [SPEC §5](https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/SPEC.md#5-provenance-trust-and-lifecycle)：已核对状态、过期、使用信号、验证事件与供应商无关边界；README 中参考 Agent 只是生产 OKF 的一种实现。
- [官方退役卡示例](https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/bundles/acme_retail/metrics/gross-margin-legacy.md)与[稳定卡示例](https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/bundles/acme_retail/metrics/gross-margin.md)：退役保留历史、指向替代知识；稳定卡按来源复核时点设时效，未要求统一周期。
- [官方生成提示](https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/src/reference_agent/prompts/reference_instruction.md)与[增补提示](https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/src/reference_agent/prompts/web_ingestion_instruction.md)：参考实现会先读现有卡、保留原有结构及元数据、按证据增补。用于理解维护做法，不引入其中的数据库、SQL 或工具依赖；若示例与 SPEC 有差异，以 SPEC 为准。

**官方约束与项目策略分开验收：** 三层目录、零工具绑定、41份迁移文件、文件体积预算、机器审阅降级均为本项目选择，不是 OKF 强制要求。“100% 符合 OKF”意味着满足适用条款，不意味着启用所有可选能力。只有迁移完成并逐项核验后，才可宣称完成合规验收。

- `docs/specs/OKF-SPEC-v0.2.md` — 核对 OKF v0.2 必填字段（`type`）、§5.3 信任状态回退语义、§8 子目录 `index.md` 禁 YAML frontmatter 规则及 §10 可选性。
- `skills/deep-analysis/wiki/index.md` 与 `skills/deep-analysis/wiki/computations/q1-to-q6-sanctioned-queries.md` — 核实第 9 行 §10 遗留声明及 `computations/` 对 `skills/deep-analysis/SKILL.md` SQL/MCP 规范的重复拷贝。
- `skills/deep-analysis/SKILL.md`、`skills/deep-analysis/references/01-看数与物理基准.md`、`02-三盘定价.md`、`03-裁决与交接.md` — 盘点执行边界与活跃路径调用行号。
- `skills/post-review/SKILL.md`、`skills/post-review/references/01-论文与庄家复盘.md`、`02-报告与记忆.md`、`03-巡检与Evo环境.md`、`04-累计战绩与复盘总表.md`、`AGENTS.md`、`README.md`、`data/pipeline.md` — 盘点全部 `80` 处活跃指针与 Stage 1 `ETLX` / Stage 2 `evo-semantic` 读写隔离界限。
- 外部文献与官方规范对照（`GoogleCloudPlatform/open-knowledge-format` 与足球赔率 XGBoost 模块化文献 `Hubacek et al. 2019`、`Baboota & Kaur 2019`、`Lewandowski & Chlebus 2021`、`Wilkens 2026`、`Mandadapu 2024`）— 用于确立 3 层结构隐喻与纯文本规范边界（不新增论文正文）。

---

## Planning Contract

Product Contract updated for the owner's current multi-tree knowledge-armory direction (R11/R12); earlier file mappings and freeze constraints retained; the retained `Deferred to Planning` specifics (exact `13` empirical evidence publication-year slugs, live inline SQL/MCP leak inventory inside cards, line-anchor drift inside `skills/post-review/references/03-巡检与Evo环境.md`, and the deletion-pruning Graphify `--update` sequence) are resolved below and in `## Output Structure`, `## Implementation Units`, and `## Verification Contract`.

### Key Technical Decisions

KTD1. Zero-SQL/Zero-MCP Pure Domain Bundle Boundary: Delete `skills/deep-analysis/wiki/computations/` (`computations/index.md` and `computations/q1-to-q6-sanctioned-queries.md`) AND rewrite all inline active execution bindings found by disk inspection inside `skills/deep-analysis/wiki/index.md` (`9` lines including `Q1..Q6` shorthands in `§三`), `concepts/01-de-vigging-and-oo-epc.md` (`5` lines embedding `devig_oo_epc_batch` JSON, `sports-math` MCP, and `SQL`), `concepts/06-bookmaker-industrial-organization-and-bettor-biases.md` (`1` line citing `skills/post-review/references/01-论文与庄家复盘.md`), `concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md` (`2` lines citing `sports-math` / `devig_oo_epc` and `skills/post-review/references/04-累计战绩与复盘总表.md`), `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md` (`1` line citing `sports-math`), and `playbooks/09-crushing-vig-suppression.md` (`2` lines citing `devig_oo_epc_batch` and `Query #2`) into pure actuarial/domain wording, while retaining all Stage 2 SQL templates, `execute_ontology_query`, `devig_oo_epc_batch`, and `1129` scissor-isolation enforcement solely inside `skills/deep-analysis/SKILL.md` and `skills/deep-analysis/references/01-看数与物理基准.md` (and Stage 1 ETLX schema solely inside `data/pipeline.md` and `skills/match-scraper/SKILL.md`). (session-settled: user-directed — chosen over slimming `wiki/computations/`: eliminates dual-maintenance SQL/MCP leakage inside domain cards while keeping runtime execution intact). Governs R1, R2, R6, R12.

KTD2. 三个并列目录内部扁平化：features/ 为8张特征卡与1份索引，playbooks/ 为11张战法卡与1份索引，evaluation/ 为4张评估卡、13张原典证据卡与1份分组索引；加根索引和日志共41份文件。13份证据卡保留本计划映射表已核定的语义文件名、来源与内容。旧 concepts/evidence/index.md 的导航并入 evaluation/index.md 的证据分组后退出，不增加第二份索引。（session-settled: user-directed — chosen over a nested evidence directory: 主人本轮提出扁平化优先；以索引分组保留知识类型，替代原版嵌套布局。）Governs R3, R4, R8.

KTD3. 按 R5 分别核验官方索引规则和本地审阅策略。保留根索引版本、三份无 frontmatter 子索引、§三九行路由及§四假设池的语义定位；真实可点链接使用完整标题对应的锚点。保留36张卡的来源、生命周期、未知字段和稳定标识；迁移内容核对后才记录机器验证，不因重命名改变观察窗口、使用次数或试验成绩。OKF §5.2 允许审阅与生成时间独立，不按时间先后认定造假。（本地保守审阅降级延续原计划已记录的 user-approved 决定；官方时间语义经本轮核实纠正。）Governs R5, R7.

KTD4. 按统一迁移映射同步全部 Markdown、YAML 路径和脚注：根入口到卡使用 layer/file.md；三个并列知识目录互引使用 ../target-layer/file.md；evaluation/ 内评估卡与证据卡互引均使用同目录 file.md。保留稳定 id、来源脚注及真实目标，不沿用旧证据卡的 ../../ 路径深度；核对所有41份文件的链接、脚注定义和来源ID，文件预算仍按 R5。（session-settled: user-approved — chosen over bundle-root /... links alone: 标准相对链接兼容 OKF 与 GitHub/IDE；路径深度按本轮扁平布局修正。）Governs R4, R5, R8.

KTD5. Atomic Cross-Repo Caller Migration & Verified Line-Anchor Refresh With Historical `data/*/` Freeze: Atomically update all `40` verified legacy external path tokens and architectural overviews across `AGENTS.md` (`5` tokens across lines `15, 102, 103`), `README.md` (lines `122, 130, 132, 149, 235, 262, 294`), `skills/deep-analysis/SKILL.md` (`2` tokens on lines `259, 275`, removing the `computations/` link while keeping `1129` scissor-gap logic verbatim), `skills/deep-analysis/references/02-三盘定价.md` (`12` tokens across lines `3..29` including comma-grouped shorthand lists `concepts/03, 04, 06` and `playbooks/07, 11`), `skills/deep-analysis/references/03-裁决与交接.md` (`3` tokens on line `11`), `skills/post-review/references/01-论文与庄家复盘.md` (`16` tokens across lines `10..22, 77..81, 93, 109`), `skills/post-review/references/03-巡检与Evo环境.md` (`2` lines on `L11, L16` plus recomputing real post-migration `#L` anchors after verifying current lines `03@102`, `06@85`, `10@60` on disk are blank/`---` stale drift), while auditing `skills/post-review/SKILL.md`, `02-报告与记忆.md`, and `04-累计战绩与复盘总表.md` for clean directory/section compatibility and keeping `skills/recommendation/SKILL.md` (`playbooks/demo.md`), `docs/specs/OKF-SPEC-v0.2.md`, `data/pipeline.md`, and ALL `data/*/` historical logs untouched. (session-settled: user-approved — chosen over rewriting immutable historical match ledgers: eliminates active link rot while honoring audit immutability). Governs R6, R9.

KTD6. Deletion-Aware Graphify `--update` Merge & Audit Log Entry: Document the complete old-to-new migration mapping under `## 2026-11-16` at the top of `skills/deep-analysis/wiki/log.md` (citing only surviving relative paths—describing `computations/` removal in prose rather than broken links—and checking file size stays `< 46,080` bytes), then run the official `graphify` incremental `--update` workflow (`detect_incremental` populating `deleted_files` as `prune_sources` into `build_merge(..., root=INPUT_PATH)` alongside semantic extraction for the `41` restructured `.md` files, regenerating `graphify-out/graph.json`, `GRAPH_REPORT.md`, `graph.html`, and `manifest.json`) so all `1,773` legacy `source_file` occurrences across `wiki/computations/`, `wiki/concepts/`, and numbered `wiki/playbooks/` are pruned cleanly with zero ghost edges. (session-settled: user-approved — chosen over partial graph patching or leaving `1,773` stale node references in `graph.json`: follows `skills/post-review/references/03-巡检与Evo环境.md` §8.5 and `graphify/references/update.md`). Governs R7, R10.

KTD7. 生命周期维护继续归现有 `post-review` 工位：在 `references/03-巡检与Evo环境.md` §8.5 单点修正元数据刷新、到期复核和退役保留语义，业务晋升／日落条件继续引用 `references/01-论文与庄家复盘.md`，不复制数值或另建守护进程。按 AE7 检查实际维护输出，不能只验目录与字段存在。（session-settled: user-directed — chosen over checking only directory layout: 主人要求同时遵守官方周期与生命周期维护方法，采用官方状态／时效语义而不虚构统一周期。）Governs R5, R7, R13.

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

  subgraph PureWiki["skills/deep-analysis/wiki/ (41 Pure Domain .md · 0 SQL / 0 MCP)"]
    IDX["index.md (Root okf_version: 0.2, §1..§5) & log.md (ISO Changelog)"]
    L1["features/ (9 .md: index.md + 8 Feature Prior Cards)"]
    L2["playbooks/ (12 .md: index.md + 11 Conditional Trees in 3 Clusters)"]
    L3["evaluation/ (18 .md: index.md + 4 Method Cards + 13 Evidence Cards)"]
    EV["13 Year-Anchored Paper Cards（同目录文件）"]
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
  U1 --> U4["U4. Build flat evaluation/ (4 + 13 Cards + 1 index.md)"]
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

以下数量沿用原计划的开工前盘点，供迁移定位；本轮已核读关键文件和官方规范，但未重新执行原计划全部计数。执行开工时刷新这些易变数值，不把旧盘点当本次验收结果：

- **Inside `skills/deep-analysis/wiki/` (`43` files currently -> `41` target files)**:
  - `computations/` holds `2` files (`index.md`, `q1-to-q6-sanctioned-queries.md`) to remove completely.
  - `36` files currently carry two-digit numeric filename prefixes (`12` in `concepts/`, `13` in `concepts/evidence/`, `11` in `playbooks/`), including `03-` collision (`2` files), missing `04-` (`0` files), and `05-` collision (`2` files) in `concepts/evidence/`.
  - `18` cards (`concepts/{01,02,04,08,09,10,11}.md` + all `11` `playbooks/01..11-*.md`) currently hold stale `human:i0ivi0i` verification timestamps older than their `generated.at` (`2026-11-15T09:31:33Z`), `12` additional cards hold pre-refactor `human:i0ivi0i@2026-11-15T03:00:00Z`, and `6` evidence cards already carry `machine-confirmed` (`process:okf-audit`).
  - Non-log wiki files currently exhibit `32` lines matching active execution bindings (`29` SQL/MCP/Query lines matching `execute_ontology_query`, `finish_ontology_task`, `devig_oo_epc`, `computations/`, `Query #`, `SELECT`, `MCP`, `evo-semantic`, `sports-math` + `3` operational skill-path lines inside `concepts/06` & `concepts/10`) plus `6` lines containing `Q[1-6]` Query shorthands inside `wiki/index.md`.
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
| SQL/MCP leakage survives inside leaf cards (`concepts/01`, `10`, `12`, `playbooks/09`) after deleting `computations/` | High | Strip inline `devig_oo_epc_batch` JSON payloads, `Query #2` SQL references, `Q1..Q6` tags, and skill paths during `U1..U4`; apply Gate 2 semantic boundary review under R12; keyword matches are inspection candidates, not proof. |
| Stale `#L102`/`#L85`/`#L60` anchors in `skills/post-review/references/03-巡检与Evo环境.md` (`L16`) become dead or empty-line targets after moving files | Medium | Recompute real post-edit heading/equation line numbers in target `features/` and `evaluation/` files after `U2` and `U4` settle, then verify the anchor reaches the intended claim, not merely a non-blank line. |
| Graphify `--update` leaves `1,773` ghost `source_file` hits if `deleted_files` are not passed to `prune_sources` with `root=` | Medium | Follow `graphify/references/update.md` (`detect_incremental` + `build_merge(..., prune_sources=deleted, root=INPUT_PATH)`) cleanly in `U7` and assert `0` legacy hits via Gate 8. |
| Rewritten cards or expanded `log.md` cross `46,080` bytes (causing host `read_file` truncation) | Medium | Trim verbose boilerplate/broken links cleanly without touching any mathematical rules or paper tables, and assert every `.md` file `< 46,080` B (`wiki/index.md <= 15,000` B) in Gate 5. |

### Assumptions and Sequencing Rationale

- 本轮调用 ce-plan 授权修订计划，不授权迁移 Wiki 或执行 Git 写入；工程实施按 AGENTS.md §4.5 在计划定稿后交主人批准。
- Zero-script discipline (`AGENTS.md` §4.3): execution edits Markdown directly using file read/write/edit tools and concise inline PowerShell file moves/deletions with zero temporary `.py`/`.ps1`/`.js`/`.sh` files or `.txt` dumps left on disk.
- Execution ordering: `U1` locks root topology and target filenames (`## Output Structure`) -> `U2` (`features/`), `U3` (`playbooks/`), and `U4` (`evaluation/`) 可按互斥目标目录安排，但源 concepts/ 的删除由主会话在 U2/U4 均完成后单写者处理 -> `U5` (`AGENTS.md`, `README.md`, `skills/`) and `U6` (`wiki/log.md`) run after `U2..U4` line counts stabilize -> `U7` (`graphify-out/` `--update` + full verification gates `G1..G9`) closes the refactor.

---

## Output Structure

Target directory layout under `skills/deep-analysis/wiki/` (`41` pure `.md` files total; zero `computations/` directory, zero `raw/`, zero `references/`):

```text
skills/deep-analysis/wiki/
├── index.md                                                # Root TOC (only file with okf_version: "0.2"; <= 15,000 B)
├── log.md                                                  # Chronological ISO 8601 directory changelog (no frontmatter)
├── features/                                               # Layer 1: 8 market/lineup feature concepts (9 files)
│   ├── index.md                                            # Sub-index (NO YAML frontmatter, OKF §8)
│   ├── asian-handicap-euro-mapping.md
│   ├── bookmaker-io-and-biases.md
│   ├── consensus-and-mispricing-arbitrage.md
│   ├── de-vigging-oo-epc.md
│   ├── goal-processes-skellam.md
│   ├── handicap-tier-taxonomy.md
│   ├── lineup-bayesian-dynamics.md
│   └── odds-timeseries-dynamics.md
├── playbooks/                                              # Layer 2: 11 conditional domain trees in 3 clusters (12 files)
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
└── evaluation/                                             # 18 files: 1 index + 4 methods + 13 evidence cards; no subdirectories
    ├── index.md                                            # Two groups: methods / original evidence; NO YAML frontmatter
    ├── corp-calibration-decomposition.md
    ├── regime-drift-cpa-eprocess.md
    ├── rolling-validation-anti-leakage.md
    ├── scoring-and-bias-firewall.md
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

Complete `43 -> 41` file migration manifest inside `skills/deep-analysis/wiki/` (verified pre-change sizes and post-change trust states):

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
| `concepts/evidence/index.md` | 将13条导航并入统一索引后删除旧索引 | `evaluation/index.md`（证据分组，不另建文件） | `4,091` | No frontmatter (OKF §8) |
| `concepts/evidence/01-goto-empirical-tables.md` | Move, rename, re-link | `evaluation/goto-2026-tables.md` | `11,807` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/02-winkelmann-empirical-tables.md` | Move, rename, re-link | `evaluation/winkelmann-2025-2026-tables.md` | `16,629` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/03-constantinou-empirical-tables.md` | Move, rename, re-link | `evaluation/constantinou-2022-tables.md` | `32,740` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/03-hegarty-whelan-empirical-tables.md` | Move, rename, re-link | `evaluation/hegarty-whelan-2023-tables.md` | `16,237` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/05-aiyer-wheatcroft-empirical-tables.md` | Move, rename, re-link | `evaluation/aiyer-2023-wheatcroft-2019-tables.md` | `34,205` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/05-nineteen-papers-execution-matrix.md` | Move, rename, re-link | `evaluation/nineteen-papers-execution-matrix.md` | `34,329` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/06-levitt-andrikogiannopoulou-empirical-tables.md` | Move, rename, re-link | `evaluation/levitt-2004-andrikogiannopoulou-2011-tables.md` | `39,543` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/07-kaunitz-mandadapu-empirical-tables.md` | Move, rename, re-link | `evaluation/kaunitz-2017-mandadapu-2024-tables.md` | `31,398` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/08-feng-egidi-empirical-tables.md` | Move, rename, re-link | `evaluation/feng-2017-egidi-2018-tables.md` | `17,052` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/09-macri-empirical-tables.md` | Move, rename, re-link | `evaluation/macri-2025-tables.md` | `14,402` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/10-dimitriadis-empirical-tables.md` | Move, rename, re-link | `evaluation/dimitriadis-2021-tables.md` | `10,302` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/11-giacomini-choe-empirical-tables.md` | Move, rename, re-link | `evaluation/giacomini-2006-choe-2023-tables.md` | `13,994` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `concepts/evidence/12-hewamalage-wilkens-empirical-tables.md` | Move, rename, re-link | `evaluation/hewamalage-2023-wilkens-2026-tables.md` | `37,522` | `machine-confirmed` (`process:okf-v0.2-refactor-audit`) |
| `playbooks/index.md` | Rewrite in 3 domain-mechanism clusters | `playbooks/index.md` | `2,188` | No frontmatter (OKF §8) |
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

**Goal:** Eliminate the `computations/` SQL/MCP sub-bundle and upgrade `skills/deep-analysis/wiki/index.md` into a pure-domain three-layer root TOC (`<= 15,000` bytes) while preserving `okf_version: "0.2"` and the machine-referenced `## 三` / `## 四` section anchors.

**Requirements:** R1, R2, R3, R5, R12

**Dependencies:** None (`U1` initiates the migration)

**Files:**
- Delete: `skills/deep-analysis/wiki/computations/index.md`
- Delete: `skills/deep-analysis/wiki/computations/q1-to-q6-sanctioned-queries.md` (and remove empty directory `skills/deep-analysis/wiki/computations/`)
- Modify: `skills/deep-analysis/wiki/index.md`
- Read-only verification against: `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/01-看数与物理基准.md`, `data/pipeline.md`

**Approach:**
1. 按 R2 核对主 Skill 中六段生产 SQL、去水入口与隔离规则，核对附录中的名册／覆盖口径。必要执行规则如仅在 Wiki 存在，先归入既有唯一归属处，再删除计算卡；不新增并行副本。
2. Rewrite `skills/deep-analysis/wiki/index.md` keeping ONLY `okf_version: "0.2"` in YAML frontmatter (OKF §12):
   - Update header summary blockquote to declare the pure-domain three-layer topology (`features/`, `playbooks/`, `evaluation/`, `index.md`, `log.md`), forbid SQL/MCP/scripts inside `wiki/`, and strip all `§10`/`computations/`, `devig_oo_epc_batch`, `Query #1..#6`, and `config/datasources.json` mentions.
   - Structure `## 一、特征概念层（8 张盘口与阵容卡）` pointing to [features/index.md](features/index.md) and all `8` feature slugs.
   - Structure `## 二、因果战法层（11 张条件树，三大集群）` pointing to [playbooks/index.md](playbooks/index.md) and grouping the `11` unnumbered playbooks under three sub-headings (`微观结构与洗盘`, `让球与大小球背离`, `多家共识与抽水压制`).
   - Preserve `## 三、盘赔微元特征快速路由` (`index.md#三`) with `9` exact rows, rewriting `Q1..Q6` tags into pure market labels (`首发与伤停`, `欧指共识`, `亚盘轨迹`, `大小球时空`) and updating all `playbooks/` and `features/`/`evaluation/` targets without altering betting heuristics.
   - Preserve `## 四、待验证池（OKF draft — 5 场样本外流转制）` keeping `H1..H7` verbatim in hypotheses, gap tags, `r=3/3`, win/loss tallies, and `stale_after` timestamps while updating host links to `playbooks/<slug>.md` and `features/odds-timeseries-dynamics.md`.
   - Structure `## 五、评估校准层与 19 篇学术原典`，指向唯一的 [evaluation/index.md](evaluation/index.md)；方法与证据由该索引分组，19篇矩阵直链 `evaluation/nineteen-papers-execution-matrix.md`，不增加中间索引。

**Patterns to follow:** `docs/specs/OKF-SPEC-v0.2.md` §8 and §12; existing `skills/deep-analysis/wiki/index.md` bullet formatting `* [Title](relpath) - description`.

**Test scenarios:**
- Covers AE1: Verify `skills/deep-analysis/wiki/computations/` no longer exists and `skills/deep-analysis/wiki/index.md` holds zero `computations/`, `devig_oo_epc_batch`, `Query #`, or `Q1..Q6` matches.
- Covers AE2 & AE3: Verify `wiki/index.md` stays `<= 15,000` bytes, preserves `## 三` (`9` rows) and `## 四` (`H1..H7`), and has zero unresolvable internal links once `U2..U4` complete.

**Verification:** Root `wiki/index.md` parses valid `okf_version: "0.2"` YAML, renders clean three-layer links matching `## Output Structure`, and `computations/` directory is absent.

---

### U2. Build Layer 1 Feature Prior Armory (`features/`)

**Goal:** Migrate the `8` pre-game feature prior cards out of `concepts/` into unnumbered `features/*.md`, build frontmatter-free `features/index.md`, purge residual active execution bindings, update internal links, and reset YAML provenance to honest `machine-confirmed`.

**Requirements:** R1, R2, R3, R4, R5, R8, R12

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
2. 按迁移映射更新8张卡的 YAML 与正文路径，保留 `type`、来源、生命周期、未知扩展字段及 `not:` 的领域语义。已有文档 `id` 保持稳定；文件改名不要求改稳定标识，不为缺少可选 `id` 的卡增造字段。按 R12 移出生产绑定。
3. Purge domain-alien tool/skill references while preserving `100%` mathematical rules:
   - In `features/de-vigging-oo-epc.md`: replace `not:` `devig_oo_epc_batch` / `sports-math` mentions and section IV's raw `{"ServerName": "sports-math", "ToolName": "devig_oo_epc_batch", ...}` JSON + `SQL 直接观察` + `devig_oo_epc_batch（或 devig_oo_epc）` phrasing with pure mathematical terms (`等盈利置信度 OO-EPC 去水算法（Algorithm 5，区分商业市场与高抽水零售体制，不以比例归一近似替代）`).
   - In `features/bookmaker-io-and-biases.md`: replace the hard reference to `skills/post-review/references/01-论文与庄家复盘.md` with domain framing (`在赛后偏差与庄家做市审计中，本概念卡支撑三大核心审计问询：`), keeping the three substantive questions verbatim.
4. 按 R5 在实际核对后更新生成／机器验证记录，注明核对范围为格式、内容保真和迁移互链。`usage_window`、使用次数与假设成绩不因本次迁移更新。
5. Delete the original `8` files under `concepts/` once new files pass link/size verification; remove `concepts/index.md` alongside `U4` cleanup once `concepts/` is empty.

**Patterns to follow:** `docs/specs/OKF-SPEC-v0.2.md` §4–§8; `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md` existing frontmatter/footnote structure minus SQL/MCP payload.

**Test scenarios:**
- Covers AE2: Every file in `features/` except `features/index.md` contains `type: Concept`, `verified` has only `process:` actor (`machine-confirmed`), machine verification recorded only after the actual migration check, and `features/index.md` line 1 contains no `---`.
- Covers AE3: Zero files under `features/` begin with `\d\d-`, zero active execution bindings exist, and every relative path resolves to a real target in the three flat knowledge directories.

**Verification:** `features/` contains exactly `9` pure `.md` files (`< 46,080` bytes each), zero legacy `concepts/` or numbered `playbooks/` links remain, and all equations/footnotes match pre-move content after path-only rewriting.

---

### U3. Purify Layer 2 Conditional Domain Playbook Armory (`playbooks/`)

**Goal:** Strip `01..11` ordinal prefixes from all `11` tactical playbooks, scrub residual SQL/MCP mentions from `crushing-vig-suppression.md`, organize `playbooks/index.md` by three domain-mechanism clusters without YAML frontmatter, update all cross-links, and reset trust to honest `machine-confirmed`.

**Requirements:** R1, R2, R3, R4, R5, R8, R11, R12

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
1. Rewrite `skills/deep-analysis/wiki/playbooks/index.md` (zero YAML frontmatter per OKF §8) grouping all `11` unnumbered playbooks under three clear domain-mechanism clusters:
   - `## 一、微观结构与洗盘（Microstructure & Shakeout）`: `head-fake.md`, `tiered-defense-mismatch.md`, `false-favorite-trap.md`, `late-whipsaw-wash.md`
   - `## 二、让球与大小球背离（Handicap & Totals Divergence）`: `reverse-inducement.md`, `price-over-handicap.md`, `draw-compression-lock.md`, `ou-handicap-divergence.md`, `deep-water-resistance.md`
   - `## 三、多家共识与抽水压制（Consensus & Vig Scissors）`: `crushing-vig-suppression.md`, `multi-book-consensus-collapse.md`
   - 对11张卡逐张执行 R11：按既有内容整理适用条件、特征组合、证据、反证、条件性结论、失效边界。节点须能定位原文；原文没覆盖的分支标“未覆盖／缺证”，不得补出新胜负规则。
   - 特征含义引用 `features/`，原典证据引用已有证据卡；同一事实不能因命中多张战法而当成多份独立支持。多树冲突仍由现有执行工位裁决。
   - 按 R12 检查工具、查询、供应商编号与名册、字段映射和任务回执依赖，不仅清除 MCP／SQL 字样。
2. 按映射更新11张卡的正文、脚注与 YAML 互链，保留稳定 `id`、`type: Playbook`、来源、生命周期和既有领域条件。按 R11 重排条件树，并按 R12 移出执行绑定。
3. In `playbooks/crushing-vig-suppression.md` (`not:` rule `#3` and `§二` `去水断层比对`): replace `devig_oo_epc_batch` and `Query #2` operational strings with pure domain equivalents (`OO-EPC 批量去水模型` and `全周期商业市场去水基准与零售市场偏差`) while retaining the domain principle of separating retail-market bias from the commercial baseline; move provider IDs and the eight-book input roster out of the wiki under R12.
4. Refresh `generated.at` to migration UTC and set `verified: [{ by: process:okf-v0.2-refactor-audit, at: "<REFACTOR_UTC>", method: "okf-v0.2-xgboost-3layer-refactor" }]` across all `11` playbooks (removing all stale `2026-11-08` / `2026-11-10` / `2026-11-15T07:40:00Z` `human:i0ivi0i` stamps).

**Patterns to follow:** `docs/specs/OKF-SPEC-v0.2.md` §5.2–5.3 & §8; `skills/deep-analysis/wiki/playbooks/09-crushing-vig-suppression.md` equations/tables structure minus MCP tool identifiers.

**Test scenarios:**
- Covers AE2 & AE3: `playbooks/index.md` groups all `11` unnumbered `.md` files into `3` clusters with zero YAML frontmatter; `playbooks/` holds zero `\d\d-` files, zero `devig_oo_epc` / `Query #2` strings, no fabricated human stamps and a truthful migration-review record, and `0` broken links.
- Covers AE5 & AE6: 对11张卡分别沿已有支持分支、反证分支及缺证分支走读；检查每个判断节点的原文来源，确认更换工具接口或供应商编号无需改动知识卡。不执行新预测或新增模型测试脚本。

**Verification:** `playbooks/` holds `12` pure `.md` files (`< 46,080` bytes each), all `11` playbooks resolve their `../features/` and `../evaluation/` links cleanly.

---

### U4. Build Flat Evaluation and Evidence Armory (`evaluation/`)

**Goal:** 将4张评估方法卡和13张原典证据卡直接放入 evaluation/，用单份索引分组，保留内容与来源并退出旧 concepts/ 层级。

**Requirements:** R1, R2, R3, R4, R5, R8, R12；按 KTD2、KTD4 执行。

**Dependencies:** U1；与 U2/U3 共用本计划唯一映射，源目录清理由主会话在迁移核对完成后处理。

**Files:**
- Create: `skills/deep-analysis/wiki/evaluation/index.md`（无 frontmatter，包含两个导航分组）
- Move & Update: `concepts/05-forecast-evaluation-and-bias-audit.md` → `skills/deep-analysis/wiki/evaluation/scoring-and-bias-firewall.md`
- Move & Update: `concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md` → `skills/deep-analysis/wiki/evaluation/corp-calibration-decomposition.md`
- Move & Update: `concepts/11-conditional-predictive-ability-and-e-processes.md` → `skills/deep-analysis/wiki/evaluation/regime-drift-cpa-eprocess.md`
- Move & Update: `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md` → `skills/deep-analysis/wiki/evaluation/rolling-validation-anti-leakage.md`
- Move, Rename & Update: 13份 `concepts/evidence/` 正文卡按 `Output Structure` 映射直接迁入 `skills/deep-analysis/wiki/evaluation/`；不改变任何卡片内容的归属与来源。
- Merge navigation then remove: `skills/deep-analysis/wiki/concepts/evidence/index.md` 的13条导航并入统一索引的证据分组；旧 `concepts/index.md` 随特征／评估分流退出。
- Remove obsolete source directories only after verification: `skills/deep-analysis/wiki/concepts/evidence/`、`skills/deep-analysis/wiki/concepts/`；不创建任何目标子目录。

**Approach:**
1. 在唯一的 `evaluation/index.md` 设置“评估与校准方法”与“原典证据与实证表”两个标题分组，分别直链4张与13张卡；索引条目描述沿用知识卡元数据。整合旧导航后退出旧索引，不另建证据索引。
2. 同步17张卡的正文、脚注和 YAML 路径。指向特征卡用 `../features/<slug>.md`，指向战法用 `../playbooks/<slug>.md`，本目录内方法卡与证据卡互引均用 `<slug>.md`。尤其核对原证据卡 `parent:`、`derived_from.parent`、`not[].instead` 和 `sources[].resource`，去除旧的目录深度假设。
3. 保留稳定 id、type、来源、生命周期及所有公式、表格、英文原句、论文ID和页码。19篇原典矩阵按新路径更新落点，评估正文与对应证据仍相互可达；只调整位置与链接，不合并证据正文、不增加指标。
4. 按 R12 移出工具与执行工位绑定。CORP 卡的工具调用改为 OO-EPC 算法表述，账本路径改为领域审计概念；保留 MCB/DSC/UNC、PAV、Gap-1/2/3 及既有数学。滚动验证卡同样保留确定性去水含义。
5. 按 R5、R13 在真实核对后记录内容产出和机器验证范围，保持观测窗口、使用量与试验成绩。迁移不产生新人工签字或战法有效性背书。
6. 在 U2/U3/U4 的目标引用齐备且验收后清理旧源文件与旧索引；主会话验证源目录内没有未迁移知识后才移除空目录。

**Patterns to follow:** `docs/specs/OKF-SPEC-v0.2.md` §3、§5、§6、§8；现有原典证据卡 frontmatter 与脚注；不照搬旧嵌套目录。

**Test scenarios:**
- Covers AE2 & AE3: evaluation/ 恰有18份 `.md` 和0个子目录，唯一 index.md 不含 YAML frontmatter，两组导航完整覆盖17张正文卡，无重复或漏项。
- Covers AE3: 方法卡→证据卡、证据卡→方法卡均以同目录路径可达；全部 YAML 路径、Markdown 链接和脚注来源解析成功，无旧深度路径或执行绑定。
- Covers R8: Dimitriadis 卡的 `Q0–Q4` 与 Hewamalage/Wilkens 卡的 `1996 Q1–Q4` 等学术内容保持原貌；13份证据正文和4份评估正文均可按旧新映射逐项比对。

**Verification:** 完成18份文件、零子目录、单索引双分组和17张卡的来源／内容／互链核对；旧 concepts/ 清理完成，目标文件均小于46,080字节。

---
### U5. Atomic Cross-Repo Caller Migration and Anchor Synchronization

**Goal:** Atomically update every active caller pointer across `AGENTS.md`, `README.md`, `skills/deep-analysis/`, and `skills/post-review/`, refreshing broken `#L` anchors in `03-巡检与Evo环境.md` against actual final lines while leaving `data/*/` historical snapshots, `data/pipeline.md`, `docs/specs/OKF-SPEC-v0.2.md`, and `skills/recommendation/SKILL.md` (`playbooks/demo.md`) untouched.

**Requirements:** R2, R5, R6, R9, R12, R13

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
3. Update `skills/deep-analysis/SKILL.md`: remove `[q1-to-q6-sanctioned-queries](wiki/computations/q1-to-q6-sanctioned-queries.md)` from `§2.3` while keeping `1129` scissor-gap + `devig_oo_epc_batch` `8`-book filter intact (`[01-看数与物理基准](references/01-看数与物理基准.md)` as appendix reference), and update `§3.1` Step 1 link to `wiki/features/asian-handicap-euro-mapping.md`. Preserve the section-three semantic locator and nine routing rows; inspect whether `#三` is a semantic pointer or a clickable fragment and use the actual rendered heading fragment for clickable links.
4. Update `skills/deep-analysis/references/02-三盘定价.md` and `03-裁决与交接.md`: expand every shorthand/link (`concepts/03, 04, 06` -> `features/asian-handicap-euro-mapping.md`, `features/handicap-tier-taxonomy.md`, `features/bookmaker-io-and-biases.md`; `playbooks/03, 04, 05, 07, 08, 10, 11` -> unnumbered slugs; line `3` `../wiki/concepts/*` -> `../wiki/features/*`, `../wiki/evaluation/*`).
5. Update `skills/post-review/references/01-论文与庄家复盘.md` (`§1`, `4b`, `4c`, `4d`): map all `16` `concepts/02..12` and `playbooks/03..09` mentions (plus line `109` template example) to `features/` and `evaluation/` slugs (`05`/`10`/`11`/`12` -> `evaluation/*`, `02`/`03`/`06`/`09` -> `features/*`, `playbooks/03, 05, 06, 09` -> `playbooks/<slug>.md`). Keep `§1`'s note on `23` core stable cards (`8` feature + `4` evaluation + `11` playbook = `23` cards!) accurate (`features/ + evaluation/ + playbooks/`, excluding `13` evidence tables).
6. Update `skills/post-review/references/03-巡检与Evo环境.md` (`§8.5` lines `11, 16`): replace `wiki/playbooks/01..11.md` with `wiki/playbooks/*.md`; read the actual post-`U2`/`U4` lines in `features/asian-handicap-euro-mapping.md`, `features/bookmaker-io-and-biases.md`, and `evaluation/corp-calibration-decomposition.md` so the three example `source_location` `#L` anchors point to real non-blank headings/formulas inside the final files rather than broken pre-refactor line numbers.
7. Run cross-repo grep excluding `data/`, `docs/plans/`, `docs/specs/OKF-SPEC-v0.2.md`, `.evoontology/`, `graphify-out/`, and `wiki/log.md` to confirm zero residual legacy tokens (`0/40`) and intact `Stage 2` SQL/1129 rules.
8. 按 R13／KTD7 修改维护附录 §8.5：以真实复核分别更新内容产出、验证、来源使用和到期信息；移除“改卡即累加使用／延长窗口”和自动追加 `human:i0ivi0i` 的动作。来源不变不刷新 `last_modified`，缺统计依据不改使用量。保留项目既有晋升与日落政策并单向引用其唯一归属。
9. 在 `references/01-论文与庄家复盘.md` 中将“OKF Canonical Fold”等名称标清为项目策略；相关生成／验证刷新措辞改为指向维护附录，停止复制字段动作。保留原有阈值、样本外要求和实际待验证成绩；退役／合并保留原有知识与追溯记录，过期复核和业务淘汰分别判断。

**Patterns to follow:** Existing cross-reference conventions in `AGENTS.md` and `skills/post-review/references/01-论文与庄家复盘.md`.

**Test scenarios:**
- Covers AE1 & AE3: Stage 2 SQL `Query #1..#6` and `1129` rules remain intact in `skills/deep-analysis/SKILL.md` and `references/01-看数与物理基准.md`; legacy external token grep hits `0`; `skills/recommendation/SKILL.md#L94` still retains `playbooks/demo.md`.
- Covers AE4: protected data files, including data/pipeline.md, have no task-attributable changes against the opening snapshot.
- Covers AE7: 纸面走读未到期、等于过期时点、已退役、来源变更但无法复核、真实机器／人工复核的处理结果；到期不自动删除或变更状态，不因读卡／改名续期，不生成缺乏事实的使用计数或人工签名。沿用既有维护入口，不新建周期任务。

**Verification:** 活跃调用方无旧路径，引用到达预期知识；维护附录是元数据更新唯一操作归属，业务门槛保持原值并完成 AE7 走读。

---

### U6. Prepend Refactor Changelog Entry (`skills/deep-analysis/wiki/log.md`)

**Goal:** Record the complete `2026-11-16` domain-tree three-layer restructuring, `computations/` retirement, SQL/MCP purification, OKF trust recalibration, and `43 -> 41` path mapping in `skills/deep-analysis/wiki/log.md` per OKF §9.

**Requirements:** R5, R7, R12

**Dependencies:** `U1`, `U2`, `U3`, `U4` (so all linked target paths exist cleanly).

**Files:**
- Modify: `skills/deep-analysis/wiki/log.md`

**Approach:**
1. Prepend a concise `## 2026-11-16` section immediately below `# OKF Log` at the top of `skills/deep-analysis/wiki/log.md` (OKF v0.2 §9 newest-first chronological rule, no YAML frontmatter).
2. Summarize cleanly:
   - Deletion of `computations/` (`index.md`, `q1-to-q6-sanctioned-queries.md`) and purging of inline SQL/MCP/skill leaks inside domain cards (`SKILL.md` & `references/01` remain sole owners of `Query #1..#6`, `devig_oo_epc_batch`, and `1129` execution);
   - 三大目录内部扁平化：features/ 8张特征卡，playbooks/ 11张战法卡，evaluation/ 同层17张方法／证据卡；加三份子索引和根两文件共41份，移除数字前缀并保留全部原典内容；
   - OKF v0.2 sub-index frontmatter removal (`features/index.md`, `playbooks/index.md`, `evaluation/index.md`) and honest `machine-confirmed` trust calibration (`process:okf-v0.2-refactor-audit`);
   - Atomic migration of cross-repo pointers (`AGENTS.md`, `README.md`, `skills/deep-analysis/`, `skills/post-review/`) and `graphify-out/` pruning.
3. 全量处理日志互链：新增条目只链存续路径；旧条目中计算卡链接改为不带链接的历史路径文字，迁移卡链接更新至新目标，不改历史事件事实。日志仍只作历史记录，不保留活跃执行入口；总大小 `< 46,080` B。

**Patterns to follow:** `docs/specs/OKF-SPEC-v0.2.md` §9; existing `## 2026-11-15` entry formatting in `skills/deep-analysis/wiki/log.md`.

**Test scenarios:**
- Covers R7 & R5: `log.md` starts with `# OKF Log` -> `## 2026-11-16` -> `## 2026-11-15`, stays `< 46,080` bytes, and introduces `0` broken Markdown links inside `## 2026-11-16`.

**Verification:** `log.md` byte size `< 46,080` B, ISO date heading `## 2026-11-16` present at top, and all Markdown links inside the new entry resolve on disk.

---

### U7. Graphify Incremental Synchronization and End-to-End Gate Verification

**Goal:** Synchronize `graphify-out/` via deletion-aware incremental update so all legacy `wiki/` node paths are pruned and re-anchored to the `41` restructured domain files, then execute the full post-change verification suite without writing any temporary scripts.

**Requirements:** R10, R1..R9, R11, R12, R13

**Dependencies:** `U1`, `U2`, `U3`, `U4`, `U5`, `U6` (all disk edits finished).

**Files:**
- Update via Graphify workflow: `graphify-out/graph.json`, `graphify-out/GRAPH_REPORT.md`, `graphify-out/graph.html`, `graphify-out/manifest.json` (plus Graphify build state sidecars)
- Read-only verification across: `skills/`, `AGENTS.md`, `README.md`, `data/`, `graphify-out/graph.json`

**Approach:**
1. Follow `skills/post-review/references/03-巡检与Evo环境.md` (`§8.5` item 2) and Graphify incremental protocol (`graphify/references/update.md`): run `detect_incremental` using `graphify-out/.graphify_root` and `.graphifyignore` exclusions so the `39+` deleted/moved `wiki/` paths appear in `deleted_files` and the restructured `.md` files appear in `new_files` (never altering `.graphifyignore` unless missing an exclusion; verified wiki files are not excluded by `.graphifyignore`; never add them as an exclusion).
2. Perform semantic extraction for changed/moved Markdown documents per `graphify` (`--update` pipeline), run `build_merge(..., graph_path='graphify-out/graph.json', prune_sources=deleted, root=INPUT_PATH, ...)` so obsolete `computations/`, `concepts/`, and `playbooks/01..11-*` nodes/edges are pruned completely before regenerating `GRAPH_REPORT.md`, `graph.html`, and saving the updated `manifest.json` (remembering Graphify temp cleanup of `.graphify_*` transient staging files while leaving `graph.json`, `GRAPH_REPORT.md`, `graph.html`, `manifest.json` clean, and NOT running `git commit`/`push`).
3. Verify Graphify retrieval directly via `mcp/graphify` (`query_graph` / `graph_stats` with explicit `project_path` and `demote_docs=false`) against `features/`, `playbooks/`, and `evaluation/` nodes to ensure real causal edges resolve with zero stale legacy `source_file` attributes.
4. 核对 `Verification Contract` 的 G1..G9 实际结果；只读工具检查保护文件、目录、引用与字段，战法树和维护语义按对应场景走读。无本次数据修改或新增临时脚本，不把计划中写有检查项当作已经通过。

**Patterns to follow:** `skills/post-review/references/03-巡检与Evo环境.md` §8.5; `graphify/references/update.md` `detect_incremental` -> `build_merge(..., prune_sources=..., root=...)`.

**Test scenarios:**
- Covers AE4: `graphify-out/graph.json` contains `0` `source_file` paths matching `skills/deep-analysis/wiki/(computations/|concepts/|playbooks/(0[1-9]|1[0-1])-)`, active nodes cover the reorganized `features/`, `playbooks/`, and `evaluation/` files, and protected files have no task-attributable changes relative to the opening snapshot.

**Verification:** 最终修改后 G1..G9 全部有真实核对依据，检索定位到新知识；未完成来源或受阻步骤如实列明，不报完成。

---

## Verification Contract

本节是后续迁移的验收方案，不表示已执行或已通过。原计划的关键词计数不足以证明 SQL 保留与知识边界，本轮改为检查实际内容。只用现有工具与有界只读检查，不新增测试脚本，不套用 TDD。

| Gate | 验收对象 | 通过条件 |
| :--- | :--- | :--- |
| G1 | 目录与文件清单 | 按迁移映射得到41份 `.md`（根2 + features9 + playbooks12 + evaluation18）；三个子索引存在，三目录内部均无子目录；旧 concepts/、computations/ 已退出，无新增执行文件。 |
| G2 | 领域／执行职责 | 按 R12 逐卡检查执行语句、调用参数、查询编号、生产字段映射、供应商ID名册及任务回执。关键词命中逐项判断，说明“禁止工具绑定”的文字不作为污染；历史日志只作历史记录。 |
| G3 | 官方 OKF | 按官方适用条款核验有效 YAML、非空 `type`、保留未知扩展字段、路径语义、来源与信任记录、索引和日志约定；子索引无 frontmatter，根索引保留版本。不得用仅含几个键的正则命中代替 YAML 有效性。 |
| G4 | 本地保守审阅策略 | 迁移内容核对完成后才记录真实机器验证；不伪造人工签字。机器核对仅说明格式与迁移一致性，不说明已验证战法有效性。`verified.at < generated.at` 本身不是 OKF 不合规。 |
| G5 | 内容与阅读预算 | 公式、表格、英文原句、论文ID和页码完整；既有条件、反例、状态与假设成绩不变。每份Wiki文件 `< 46,080` B，根索引 `<= 15,000` B；这些是项目预算。 |
| G6 | 全量互链与来源 | 核对所有Wiki文档（含旧日志）的 Markdown 链接、真实标题锚点、脚注引用／定义及 YAML 路径；同目录裸文件名与 `../` 路径均覆盖。计算卡旧日志链接改为历史文字，迁移卡链接改为新目标。 |
| G7 | 活跃引用、执行能力与冻结文件 | 全部活跃调用方指向新路径；六段生产 SQL 相对开工基线逐段完整，去水接口与输入隔离规则保持原意；不能只数工具名或1129字样。保护文件相对开工快照无本次差异。 |
| G8 | Graphify 与战法树 | 所有新来源完成语义提取，旧来源节点被清理；指定项目的真实检索能返回新路径及有效定位。11张战法卡全部通过 AE5/AE6 的支持、反证与缺证走读。 |
| G9 | 官方生命周期与持续维护 | 按 R13／AE7 走读内容状态、到期、来源、验证与退役保留；维护单点归属明确，无自动续期／冒签／虚增使用量，业务转正与日落门槛保持原值并标清为项目政策。 |

**开工基线：** 先记录工作区及暂存区已有改动并读取相关文件；本轮开始时 `graphify-out/graph.json` 已有 `MM` 状态，后续执行必须重新核实并保留。保护对象相对开工状态核验，不要求先清空工作区，不以“Git状态为空”代替“本次没改”。

**执行完整性：** 在删除计算卡前，核对六段生产查询和其截断／覆盖边界已由 `skills/deep-analysis/SKILL.md` 持有；机构名册与覆盖解释归 `references/01-看数与物理基准.md`。Wiki 删除内容如含执行工位缺失的必要规则，先在既有唯一归属处保留，再删副本；不得默认已有两个文件都包含完整 SQL。

**验收范围：** 不改历史 `data/*/` 来消除旧路径；历史契约中的原路径由本计划与Wiki日志的新旧映射追溯。`docs/plans/` 等历史文档不作为活跃旧路径残留报错。示例虚拟链接须单独识别，不能把它当生产目标或删改实际知识来通过检查。

**报告口径：** 分别说明“OKF适用条款符合”“知识迁移完整”“执行接口保留”“战法有效性证据”；只报告真实核验结论，未测不写通过。

---
## Definition of Done

- [ ] `U1` completed: `skills/deep-analysis/wiki/computations/` deleted (`0` SQL/MCP files left in `wiki/`) and root `wiki/index.md` updated cleanly with `okf_version: "0.2"`, `<= 15,000` bytes, pure-domain §三 routing rows (`9` rows, `Q1..Q6` tags removed), preserved §四 `draft` pool, and three-layer navigation (`§一`, `§二`, `§五`).
- [ ] `U2` completed: `skills/deep-analysis/wiki/features/` populated with `features/index.md` (no YAML frontmatter) plus `8` unnumbered feature cards stripped of SQL/MCP/skill leaks, re-linked across the bundle, and tagged honestly as `machine-confirmed`.
- [ ] `U3` completed: 11张战法均满足 R11 的条件、支持、反证、条件性结论及缺证分支；按 R12 清除执行绑定，三簇索引及互链有效。
- [ ] `U4` completed: evaluation/ 的18份文件（1份分组索引 + 4张评估卡 + 13张证据卡）全部完成；无子目录、无执行绑定，17张正文的公式／表格／来源／互链完整，旧 concepts/ 退出。
- [ ] `U5` completed: All `32` legacy lines (`40` tokens) across `AGENTS.md`, `skills/deep-analysis/`, and `skills/post-review/` plus `README.md` migrated cleanly; `post-review/references/03#L16` anchors re-anchored to real post-edit lines; `Stage 2` SQL/1129, `recommendation/SKILL.md` `playbooks/demo.md`, `data/pipeline.md`, `docs/specs/OKF-SPEC-v0.2.md`, and `data/*/` untouched.
- [ ] `U5` 生命周期维护同时满足 R13／AE7：维护语义在既有附录单点持有，不冒签、不虚增、不因迁移续期，过期和退役分别处理，项目验证门槛没有变更。
- [ ] `U6` completed: `skills/deep-analysis/wiki/log.md` opens with a structured `## 2026-11-16` entry documenting all removed, renamed, and migrated files (`< 46,080` bytes total, `0` broken links).
- [ ] `U7` completed: `graphify-out/` 完成官方语义增量与旧来源清理，G1..G9 均有真实通过证据，无新增临时脚本；保留开工时已有暂存／工作区改动，本次不暂存或提交。
