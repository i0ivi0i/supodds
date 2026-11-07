---
title: "足球系统 .md 与 skill 官方对齐及本体层去伪重构 - Plan"
type: "docs"
date: "2026-11-06"
artifact_contract: "ce-unified-plan/v1"
product_contract_source: "ce-plan-bootstrap"
execution: "knowledge-work"
---

## Goal Capsule

- **Objective**: 实现推演系统在 EvoOntology 官方语义层（`.evoontology/`）与各工位技能规约（`skills/`）之间的“零耦合/超高内聚/单向依赖”，本体层严守“眼睛/摄像头（The Eye & Camera Invariant）”只读定位（彻底拔除裁决伪规则），推演技能（`deep-analysis`）独揽四流派多机构交叉、无偏去水对比与动态水位方向判决，交付技能（`recommendation`）凭自包含凭证组装法定 7 列表，复盘技能（`post-review`）独揽对账、自愈与官方受控演化门禁，彻底根除“看漏数据、看错数据、体彩噪音与自杀式死规则”导致的方向看反与双选全失。
- **Means**: 严格遵循 `ruc-datalab/EvoOntology` 官方产品规范与乔布斯式极简内聚架构：
  1. **本体层受控演化**：构建候选版本 `v3-c1`，拔除 `term_draw_space_sensor`（平局死刑伪规则）、`term_sentinel_defense`（体彩马会单边降赔设防）、`term_pinnacle_anchor`（平博唯一神），新增 `constraint_odds_devig_before_compare`（去水后对比）与 `constraint_handicap_movement_direction`（动态水位方向）两项 Block 级防看错约束，将欧指变盘查询模板从 7 家扩充至 21 家全量流派，执行 `validate_semantics` 并通过独立 Held-out 样本验证后发布为 `ontology_v4`；
  2. **规约层四流派精修**：在 `skills/deep-analysis/` 中规范四流派无偏去水（$\Delta P_{\text{devig}}$）与水位位移（$\Delta w$）判据，强化【掩护出货算子】与深盘大热出货时的【受让方爆冷通杀落点（Underdog Upset Hedge）】，锁死【Constantinou 2022 双盘自洽硬契约】；
  3. **门禁与环境升级**：在 `skills/recommendation/` 加固法定 7 列表第 6 列多流派对质门禁，在 `skills/post-review/` 升级赛前 Evo 探针与演化生命周期状态机。
- **Authority Hierarchy**:
  1. `AGENTS.md` 硬闸门与阶段链（Central Scheduler，零耦合/超高内聚/单一真相源 SSOT）
  2. EvoOntology 官方规范（`USAGE.md`、`docs/architecture.md`、`ontology-schema.md`、`ontology-interaction-protocol.md`、`evolve-ontology`）
  3. 19 篇顶刊博彩金融学与做市商理论论文（Graphify `graphify-out/graph.json`）
  4. 各工位专用技能规范（`skills/*/SKILL.md`）
  5. 本计划
- **Stop Conditions**:
  - 严禁修改 EvoOntology 核心 Python 源码或宿主环境；
  - 严禁编写任何临时中转脚本（`.py`, `.sh`, `.ps1`）；
  - 严禁直接修改 SQLite 数据库数据或源头抓取代码；
  - 严禁把胜平负预测逻辑、单一阈值死尺子或裁决规则塞入本体层（违反 Eye & Camera Invariant）；
  - 严禁在规约或本体中写入具体队伍名称、历史比赛编号或偶发赛果（违反 `AGENTS.md` H2 硬习惯）；
  - 严禁未经用户明确输入指令擅自执行 `git commit` 或 `git push`（违反 Git 铁律）；
  - 严禁使用参与 Candidate 设计的样本（如 002/008）充当独立验证集（违反 EvoOntology 数据边界）；
  - 严禁在未通过 `validate_semantics` 与只读探针前切换 `active.json`。
- **Execution Profile**: 纯知识型与规约架构重构（`execution: knowledge-work`），通过官方 MCP 工具（`evo-semantic`、`sports-math`）与标准文档编辑完成，零临时脚本，零代码越权。

---

## Product Contract

### Summary
在 2026-11-05 销售日的 002 与 008 推演中，虽然底层 SQLite 数据库 100% 完整无缺，但推演层出现严重误判。经深度实证与轨迹审计确认，病灶不是抓取问题，而是“看数层与决策层”同时出现结构性缺陷：本体层留存了已在规约中删除的旧裁决伪规则（平局死刑、体彩马会设防、平博一神论），标准欧指变盘查询模板把 14 家做市商变盘时序过滤漏看，水位只看静态区间漏看临盘走高弃守，赔率未去水直接比较导致将抽水压缩误当升水。本计划依据 EvoOntology 官方机制完成本体层清理（Candidate `v3-c1` ➔ `ontology_v4`）、增补去水与水位方向 Block 约束、扩充全量 21 家变盘时序，并在 `deep-analysis` 规约中强化四流派对质、三大合谋算子、深盘客胜爆冷对冲与双盘自洽硬契约，各工位通过官方凭证与单向契约交接。

### Problem Frame

| 失败维度 | 物理证据 | 实际后果 |
| :--- | :--- | :--- |
| **本体越权当大脑** | `ontology_v3/terms.json` 中 `term_draw_space_sensor` 内置“平赔≥3.50 执行平局死刑审查”，`term_sentinel_defense` 将体彩/马会单边降水定义为“共振设防”，`term_pinnacle_anchor` 写“唯一核心基准锚” | 子代理第 3 次 `resolve_semantics` 直接请求“平局生存空间感知机位”并触发旧规则，本体与 skill 发生严重双重真相冲突，误将散户追热当做市商设防 |
| **机构时序结构性漏看** | `ev_sql_05_1x2_moves` 标准查询硬编码 `WHERE 机构编号 IN (80, 82, 115, 177, 432, 545, 1129)` | 必发(2)、易胜博(90)、沙巴(649)、Bet365(281)、伟德(81)、Interwetten(104)、Bwin(255)、SNAI(110) 等 14 家机构的变盘时序被 100% 盲目过滤，四流派交叉名存实亡 |
| **水位只看区间不看方向** | 008 盲测卡片写“平博亚盘 0.95 公允中水守住门槛”，忽略临盘水位轨迹：平博 0.93→0.95、皇冠 0.91→0.99、澳彩 0.88→0.91 同向上抬，且中盘曾退一球挂 1.10 超高水 | 违反“主水持续抬升为送水弃守”博弈本质，将做市商深盘门槛虚抬出货误判为设防 |
| **赔率未去水直接对比** | 008 平博主胜 1.41→1.43 主要是 Margin 抽水从 6.79% 压缩至 3.56%，OO-EPC 去水概率为 69.36%→69.11%（未动）；体彩/马会去水主胜高达 77.93%/75.94% | 将平博抽水压缩误判为“逆市升赔”，未能识别体彩/马会零售池散户严重过热的真实剪刀差 |
| **验证集数据泄露与自证** | 002/008 既被用来分析归因和设计规约补丁，又被放回沙箱充当回归验证集 | 违背 EvoOntology 官方数据边界（Candidate-design data and formal-validation data MUST remain separated），无法证明系统泛化能力 |

### Root-Cause Verdict

| 假设项 | 裁决 | 证据与根因链条 |
| :--- | :---: | :--- |
| **数据获取错误** | **否** | SQLite 7 表数据 100% 完整，无采错、无网络截断，无残缺流。 |
| **被热门牵着鼻子走** | **是** | 被 69% 表面去水胜率和一球/球半深盘威慑，不敢防客胜爆冷。 |
| **看漏数据** | **是** | `ev_sql_05` 仅查 7 家，漏看 14 家主流欧指变盘流水。 |
| **看错数据** | **是** | 赔率未去水误读为升水，亚盘水位未读临盘抬升 $\Delta w$ 误读为中水守门。 |
| **体彩干扰** | **是** | 本体 `term_sentinel_defense` 把体彩单边降赔定性为共振设防，误导大模型认贼作父。 |
| **旧版智慧丢失** | **是** | 丢失“主水持续抬升＝送水弃守”与深盘大热必死时的“客胜爆冷通杀落点”。 |
| **本体越权做决策** | **是** | `term_draw_space_sensor` 内置平局死刑审查，本体沦为死板大脑。 |

### Scope Boundaries

- **In-Scope**:
  1. `.evoontology/` 官方受控演化：创建 Candidate `v3-c1`，清理 3 个越权 Terms，新增 2 个 Block Constraints，更新 Mappings 与 Evidence 查询模板，验证并晋升为 `ontology_v4`；
  2. `skills/deep-analysis/` 规约四文件同步重构：`01` 升级 SQL 模板与去水前置、`02` 升级三大算子与客胜爆冷通杀、`03` 锁死双盘自洽契约与第 6 列格式、`SKILL.md` 刷新接口；
  3. `skills/recommendation/` 7 列表交付门禁升级（四流派交叉与双盘自洽校验）；
  4. `skills/post-review/` 赛前探针支持 `ontology_v4`，规范官方 EvolutionSession 门禁；
  5. 独立 Held-out 样本验证协议。
- **Out-of-Scope**:
  1. 任何底层网络抓取代码（`match-scraper` 的 Python 爬虫）；
  2. 任何 SQLite 表结构修改（7 表模式不变）；
  3. 任何外部宿主配置修改；
  4. 编写任何临时 `.py` 脚本或辅助切片。
- **Deferred to Follow-Up Work**:
  1. 官方 30 条真实任务轨迹积累完成后的自动化后台触发轮询；
  2. 多语言/国际化赛事元数据映射。

### Requirements

- **R1（本体去决策化与只读视网膜归位）**: 彻底删除本体内容层中包含的裁决规则、预测逻辑和死尺子，本体仅表达实体、字段映射、数据质量和使用范围约束，严守 The Eye & Camera Invariant。
- **R2（无偏去水与水位动态方向双 Block 约束）**: 本体新增 `constraint_odds_devig_before_compare` 与 `constraint_handicap_movement_direction`，推演强制先去水后比赔、强制分析临盘水位方向 $\Delta w$。
- **R3（全量四流派变盘时序零截断覆盖）**: 标准欧指变盘查询模板从 7 家扩充至 21 家全量流派，消除变盘时序结构性盲区。
- **R4（四流派博弈交叉与三大合谋算子精修）**: `deep-analysis` 建立去水概率位移（$\Delta P_{\text{devig}}$）与临盘水位位移（$\Delta w$）双轴审计，严防商业零售庄掩护出货。
- **R5（深盘大热客胜爆冷通杀对冲）**: 深盘低赔热门触发掩护出货时，基于 Levitt (2004) 净赔付乘积真理，做市商通杀全盘的最暴利落点在低筹码受让端，双选必须包含受让端爆冷（客胜或平局）。
- **R6（前后台双盘绝对自洽硬契约）**: 后台让球盘推荐受让方不败（让负/让胜）时，前台胜平负严禁选让球方独赢，严禁前台胜平负反向篡改让球盘。
- **R7（EvoOntology 官方受控演化与独立 Held-out 验证）**: 严格遵循官方 `EvolutionSession` 状态机，冻结 Evolution Pool 与 Validation Reserve，严禁使用设计样本自证，通过结构验证与独立对账后发布 `ontology_v4`。

### Key Decisions

- **KD1（本体去决策化 vs 技能裁决收敛）**: （Governs R1, R2）本体只保留中性数据机位与约束，推演裁决 100% 收敛至 `deep-analysis`，杜绝双真相源。
- **KD2（赔率对比强制 OO-EPC 去水）**: （Governs R2, R4）禁止直接比较原始标称赔率，以剥离做市商抽水率（Margin）波动干扰。
- **KD3（亚盘水位动态方向优于静态区间）**: （Governs R2, R4）以开赛前 6 小时内位移 $\Delta w = w_{\text{latest}} - w_{\text{early}}$ 作为控赔与弃守的判断准则。
- **KD4（深盘出货局次选爆冷对冲）**: （Governs R5, R6）深盘大热出货时，次选不仅防冷平，更必须防客胜爆冷通杀。
- **KD5（官方受控版本发布与独立数据集隔离）**: （Governs R7）采用候选版本 `v3-c1` 经过独立 5 场验证后发布 `ontology_v4`，严禁直接手写覆盖发布版。

---

## Planning Contract

### Key Technical Decisions

- **KTD1（候选版本构建规范）**: 候选版本在 `.evoontology/versions/v3-c1/` 中构建，更新 `terms.json`、`constraints.json`、`mappings.json`、`evidence.json`，并通过官方 MCP 工具 `validate_semantics` 校验后挂牌。
- **KTD2（SQL-05 欧指变盘模板全量化）**: 查询模板重构为：
  `SELECT 比赛ID, 机构编号, 机构, 变盘时间, 主胜赔率, 平局赔率, 客胜赔率, 凯利主胜, 凯利平局, 凯利客胜 FROM 欧指变盘 WHERE 来源端点 = '1x2d.js' ORDER BY 机构编号 ASC, 变盘时间 ASC;`
  完全移除 `机构编号 IN (...)` 的硬编码限制，确保 21 家机构时序完整显影。
- **KTD3（双轴位移计算规范）**:
  - 赔率轴：$\Delta P_{\text{devig}} = P_{\text{latest}} - P_{\text{open}}$（调用 `devig_oo_epc` 计算）；
  - 水位轴：$\Delta w = w_{\text{latest}} - w_{\text{early}}$（开赛前 6 小时内位移）；
  - 若 $\Delta P_{\text{devig}} \le 0$ 且 $\Delta w > 0$，即使让球门槛坚挺，亦判定为做市商送水出货弃守。
- **KTD4（第 6 列破译四要素结构化）**:
  战报第 6 列“庄家诱盘破译”强制执行四要素排版：
  `[初盘形态] -> [四流派去水对质(尖锐/零售/哨兵/共识)] -> [临盘水位位移Δw] -> [算子裁决(掩护出货/共振设防/内幕警报)]`。
- **KTD5（独立 Held-out 测试集选取）**:
  选取 2026-11-04 销售日的 5 场已完赛数据库（如 3075251、3075252、3075253、3075254、3075255）作为独立评估集，严禁包含 002（3075305）和 008（3075278）。
- **KTD6（全库 H2 零过拟合铁律）**: 全量規约与本体严格禁用具体队伍名称、历史比赛编号或偶发赛果。

### High-Level Technical Design

#### 1. 全系统零耦合模块化分层流转架构

```mermaid
flowchart TD
    subgraph DataLayer [数据物理真相层 (match-scraper)]
        DB[(7 表 SQLite 数据库\ndata/{销售日}/{matchId}.db)]
    end

    subgraph PerceptionLayer [官方只读感知层 (EvoOntology MCP: evo-semantic)]
        Manifest[Session Manifest\n版本: ontology_v4]
        Browse[browse_semantics\n概念发现与定位]
        Resolve[resolve_semantics\n字段映射与 Block 约束]
        Constraints[Block 约束门禁\n1. 赔率去水后对比\n2. 亚盘水位动态方向\n3. 21家变盘零截断]
    end

    subgraph DecisionLayer [纯逻辑推演决策大脑 (deep-analysis)]
        Math[sports-math MCP\ndevig_oo_epc 凸优化去水]
        FourStreams[四大做市商流派对质\n1. 尖锐标杆 (平博/易胜博/沙巴)\n2. 商业零售 (皇冠/365/188/伟德)\n3. 体系哨兵 (威廉/立博/澳彩/SNAI)\n4. 交易所/共识 (必发/马会/Marathon)]
        Operators[三大合谋判别算子\n- 掩护出货 (大热必死)\n- 共振设防 (正路打穿)\n- 内幕警报 (防让球不败)]
        UnderdogHedge[深盘大热客胜爆冷对冲\nUnderdog Upset Hedge (Levitt 2004)]
        HardLock[Constantinou 2022 双盘自洽硬契约\nAH 让负/让胜 <=> 1X2 含平/客胜]
    end

    subgraph DeliveryLayer [战报交付与封存 (recommendation)]
        SevenCol[法定 7 列表\n第3列胜负平 / 第4列让球 / 第6列诱盘破译]
        Poly[Polymarket 真实链接核验]
        Journal[当日卷宗落盘\ndata/{销售日}/journal.md]
    end

    subgraph ReviewLayer [复盘与受控演化 (post-review)]
        Audit[真实赛果对账 & CORP 概率分解]
        EvoSession[EvoOntology EvolutionSession\n30场门禁 -> Pool 70% / Reserve 30% -> Candidate 评估]
    end

    DB -->|只读挂载| PerceptionLayer
    PerceptionLayer -->|无偏机位与约束回执| DecisionLayer
    DecisionLayer -->|四维认知契约卡| DeliveryLayer
    DeliveryLayer -->|已交付战报| ReviewLayer
    ReviewLayer -->|受控演化评估| PerceptionLayer
```

#### 2. EvoOntology 官方受控演化生命周期

```mermaid
stateDiagram-v2
    [*] --> Parent_v3: 当前基线 ontology_v3
    Parent_v3 --> Diagnose: 008 轨迹审计 (词条越权 / 14家漏看 / 水位方向缺失)
    Diagnose --> Design_Candidate: 设计局部补丁 (Content + Constraint)
    Design_Candidate --> Candidate_v3_c1: 生成 versions/v3-c1/
    Candidate_v3_c1 --> Validate_Semantics: 结构与引用合规校验
    Validate_Semantics --> Held_Out_Evaluation: 独立 5 场 Held-out 样本盲测对账
    Held_Out_Evaluation --> Accept_Gate: 评估提升且无回归
    Accept_Gate --> Published_v4: 发布 ontology_v4 并切换 active.json
    Published_v4 --> [*]
```

### Assumptions

1. 本地各比赛 SQLite 数据库物理完整，包含全量 21 家欧指及变盘记录；
2. FastMCP `sports-math` 服务稳定运行，`devig_oo_epc` 算法输出无偏差；
3. 演化生命周期严格遵循官方标准，不绕过 `validate_semantics`。

### Sequencing & Dependencies

- **U1 (本体 Candidate `v3-c1` 越权拔除)** ➔ 前置任务，解除双真相源；
- **U2 (本体增补 Block 约束与 SQL-05 扩充)** ➔ 依赖 U1，完善感知规范；
- **U3 (deep-analysis 01 文件升级)** ➔ 依赖 U2，对齐标准看数模板；
- **U4 (deep-analysis 02 文件做市商算子升级)** ➔ 依赖 U3，激活四流派对质与客胜爆冷对冲；
- **U5 (deep-analysis 03 文件裁决与交接加固)** ➔ 依赖 U4，锁死双盘自洽契约；
- **U6 (recommendation 与 post-review 门禁升级)** ➔ 依赖 U5，打通交付与赛前探针；
- **U7 (独立 Held-Out 评估与 `ontology_v4` 发布)** ➔ 依赖 U1~U6，全闭环验收。

---

## Implementation Units

### U1. EvoOntology 官方受控演化：构建 Candidate `v3-c1` 并拔除本体越权裁决伪规则

- **Goal**: 在 `.evoontology/versions/` 下创建候选版本 `v3-c1`，彻底拔除包含平局死刑、体彩马会设防、平博一神论等决策大脑逻辑的越权词条，让本体纯粹回归只读视网膜。
- **Requirements**: R1, KD1.
- **Dependencies**: 无.
- **Files**:
  - `.evoontology/versions/v3-c1/terms.json`
  - `.evoontology/versions/v3-c1/relations.json`
  - `.evoontology/versions/v3-c1/constraints.json`
  - `.evoontology/versions/v3-c1/mappings.json`
  - `.evoontology/versions/v3-c1/evidence.json`
- **Approach**:
  1. 复制 `versions/ontology_v3/` 全量文件至新建的 `versions/v3-c1/`；
  2. 审查并重构 `terms.json`：
     - 删除 `term_draw_space_sensor`（原定义包含“平赔≥3.50 执行平局死刑审查”），替换为纯中性物理指标汇聚；
     - 重构 `term_sentinel_defense`，删除将体彩/马会单边降水直接定性为“共振设防”的越权描述，改写为“特许机构赔付变动感知机位”；
     - 重构 `term_pinnacle_anchor`，删除“作为检验商业庄造热与体彩顺水诱盘的唯一核心基准锚”的一神论定性，改写为“尖锐做市商无偏去水基准锚”；
  3. 同步清理 `relations.json` 中关联到旧死刑规则的 `rel_scissors_filters_sentinel` 等诱导性边。
- **Patterns to follow**: EvoOntology `ontology-schema.md` 第 3 条设计原则：“Separation of Knowledge and Execution（本体不存储 agent strategies, execution workflows, hidden rules）”。
- **Test scenarios**:
  - **Happy path**: 检查 `v3-c1/terms.json`，所有词条定义均为客观中性描述，零胜负平推演指令；
  - **Edge cases**: 确保删除旧词条后，没有遗留悬空的孤立 Relation 或 Constraint；
  - **Error and failure paths**: 若存在引用悬空，`validate_semantics` 将报错拦截。
- **Verification**: 运行校验脚本，确认 `v3-c1` 中不再包含“平局死刑”、“共振设防”等决策词条。

---

### U2. EvoOntology 增补双 Block 级防看错约束与扩充全量 21 家欧指变盘模板

- **Goal**: 在 `v3-c1` 中新增两项 Block 级防看错约束（赔率去水后对比、亚盘水位动态方向），并将 `ev_sql_05_1x2_moves` 扩充至 21 家全量流派，消除看错与漏看。
- **Requirements**: R2, R3, KD2, KD3.
- **Dependencies**: U1.
- **Files**:
  - `.evoontology/versions/v3-c1/constraints.json`
  - `.evoontology/versions/v3-c1/mappings.json`
  - `.evoontology/versions/v3-c1/evidence.json`
- **Approach**:
  1. 在 `constraints.json` 中新增：
     - `constraint_odds_devig_before_compare` (severity: block)：凡对比不同机构间赔率走势或计算单机构时间位移时，必须先调用 `devig_oo_epc` 剥离抽水率变化，严禁将抽水率压缩（Margin Compression）误读为赔率变动或主力设防；
     - `constraint_handicap_movement_direction` (severity: block)：分析亚盘水位时，必须显式输出开赛前 6 小时内的水位位移 $\Delta w = w_{\text{latest}} - w_{\text{early}}$。持续抬升（$\Delta w > 0$）判定为送水弃守，持续压低（$\Delta w < 0$）方为控赔设防，严禁脱离动态方向仅看静态水位区间；
  2. 在 `evidence.json` 与 `mappings.json` 中重构 `ev_sql_05_1x2_moves`：
     - 移除 `AND 机构编号 IN (80, 82, 115, 177, 432, 545, 1129)`；
     - 改为读取全量 21 家欧洲 CID 变盘时序，确保必发、易胜博、沙巴、365、伟德等主流做市商全部显影；
  3. 执行 `validate_semantics` 确保 `v3-c1` 结构合法性。
- **Patterns to follow**: EvoOntology `ontology-schema.md` 第 4 节 Constraint 规范（明确 `trigger_keywords`、`severity: block`、`evidence_refs`）。
- **Test scenarios**:
  - **Happy path**: `validate_semantics` 返回 status: ok，0 errors；
  - **Edge cases**: `ev_sql_05` 查询在 21 家机构下无截断返回（truncated=false）；
  - **Error and failure paths**: 若约束格式错误或引用不存在的 term，校验工具返回具体错误信息。
- **Verification**: 运行 `validate_semantics` 对 `v3-c1` 进行全面结构验收，输出 `Validation SUCCESSFUL`。

---

### U3. 修订 `skills/deep-analysis/`：看数与物理基准同步升级（01 文件）

- **Goal**: 更新推演技能的看数规约，对齐 `v3-c1` 的 21 家变盘查询模板与去水前置原则。
- **Requirements**: R3, R4, KD2.
- **Dependencies**: U2.
- **Files**:
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `skills/deep-analysis/SKILL.md`
- **Approach**:
  1. 将 SQL-05 欧指变盘标准查询模板升级为全量 21 家 CID；
  2. 明确规定看数执行顺序：提取变盘流水 ➔ 调用 `devig_oo_epc` 剥离抽水 ➔ 计算去水概率位移 $\Delta P_{\text{devig}}$ 与亚盘水位位移 $\Delta w$；
  3. 在 `SKILL.md` 的门禁清单中增加对这两项位移的物理引用核验。
- **Patterns to follow**: `AGENTS.md` 第 4.1 节“数据真实性”与第 5.3 节“先时序，后推演”。
- **Test scenarios**:
  - **Happy path**: 检查 01 文件，SQL-05 包含全量 21 家机构，去水前置原则白纸黑字载入；
  - **Edge cases**: 确保没有遗留 `IN (80, 82, 115, 177, 432, 545, 1129)` 的旧硬编码；
  - **Failure paths**: 全文检索队名与具体比赛编号，确保 0 违规。
- **Verification**: 全文搜索确认 SQL-05 无抽稀硬编码，H2 扫描 0 队名。

---

### U4. 修订 `skills/deep-analysis/`：三盘定价与做市商合谋算子精修（02 文件）

- **Goal**: 在三盘定价规约中精修三大合谋算子，引入 $\Delta P_{\text{devig}}$ 与 $\Delta w$ 双轴测度，并增加深盘大热必死时的客胜爆冷通杀落点对冲。
- **Requirements**: R4, R5, KD3, KD4.
- **Dependencies**: U3.
- **Files**:
  - `skills/deep-analysis/references/02-三盘定价.md`
- **Approach**:
  1. 精修【掩护出货算子】：商业零售庄（皇冠/365/伟德/马会/体彩）单边大幅下调主胜造势（去水概率大幅虚增），而尖锐做市商（平博/易胜博/沙巴）去水胜率不变或走低，且亚盘水位在开赛前 6 小时内同向上抬（$\Delta w > 0$）甚至降盘退档 ➔ 强制判定为大热出货局，**严禁首选让球方独赢**；
  2. 强化【深盘大热客胜爆冷通杀落点（Underdog Upset Hedge）】：
     - 根据 Levitt (2004) 净赔付乘积真理，在一球/球半（-1.25+）深盘热门局中，散户筹码过度扎堆让球优势方（$w_{\text{home}} \ge 85\%$），导致客胜筹码绝对真空（$w_{\text{away}} \le 5\%$）；
     - 当触发掩护出货算子时，做市商通杀全盘的最暴利落点在低筹码受让端（客胜爆冷或受让不败）；
     - 严禁机械地仅以“冷平”作为唯一对冲，双选必须包含受让端爆冷，彻底消灭“看懂让负却在 1X2 排除客胜”的精神分裂病灶；
  3. 精修【共振设防算子】与【内幕警报算子】。
- **Patterns to follow**: Levitt (2004) NBER w9422 净赔付乘积理论与 Constantinou (2022) 二元连续优位性。
- **Test scenarios**:
  - **Happy path**: 规约清晰定义深盘大热局中掩护出货触发后的客胜爆冷对冲逻辑；
  - **Edge cases**: 明确区分“散户泡沫释放（De-bubbling）”与“做市商真实弃守”；
  - **Failure paths**: H2 检查，通篇无桑德兰、萨格勒布迪纳摩或 008 等具体词汇。
- **Verification**: 检索 02 文件，确认三大合谋算子与深盘客胜爆冷对冲逻辑完整闭环。

---

### U5. 修订 `skills/deep-analysis/`：裁决与交接硬契约加固（03 文件）

- **Goal**: 锁死 Constantinou (2022) 双盘自洽硬契约，规范法定 7 列表第 6 列破译格式。
- **Requirements**: R5, R6.
- **Dependencies**: U4.
- **Files**:
  - `skills/deep-analysis/references/03-裁决与交接.md`
- **Approach**:
  1. 加固【前后台双盘绝对自洽硬契约（Constantinou 2022 Hard-Lock）】：
     - 后台让球盘若判定为受让方赢盘/不败（如让负/让胜），前台胜平负（1X2）双选必须严格包含受让端（平局或受让方胜）；
     - 严禁前台胜平负选择主胜独赢时反向篡改后台让球盘判定；
  2. 规范第 6 列“庄家诱盘破译”契约卡输出规范：必须显式呈现四流派对质与动态水位位移 $\Delta w$。
- **Patterns to follow**: Constantinou (2022) JSA 双盘自洽原则与 `AGENTS.md` 第 5.3 节。
- **Test scenarios**:
  - **Happy path**: 规约明确禁止前后台双盘分裂；
  - **Edge cases**: 次选配置规则明确在深盘出货局必须覆盖受让端；
  - **Failure paths**: 确认旧自杀规则 0 命中。
- **Verification**: 检查 03 文件，双盘硬互斥契约明确为单向最高裁决权。

---

### U6. 修订 `skills/recommendation/` 与 `skills/post-review/`：交付门禁与进化环境对接

- **Goal**: 升级战报交付门禁以检验第 6 列四流派破译，升级赛前 Evo 探针以支持 `ontology_v4`，并规范受控进化流程。
- **Requirements**: R7.
- **Dependencies**: U5.
- **Files**:
  - `skills/recommendation/SKILL.md`
  - `skills/post-review/SKILL.md`
  - `skills/post-review/references/03-巡检与Evo环境.md`
- **Approach**:
  1. 在 `recommendation/SKILL.md` 的检查点 4（门禁）中，增加对第 6 列四流派对质与双盘自洽的严格校验；
  2. 在 `post-review/SKILL.md` 与 `03-巡检与Evo环境.md` 中：
     - 将赛前只读探针基线版本升级为 `ontology_v4`（当发布后）；
     - 严格落实 EvoOntology 官方进化触发规则：30 场门禁、70/30 分区、严禁使用验证集设计 Candidate。
- **Patterns to follow**: EvoOntology `USAGE.md` 第 4 节“Evolution loop: EvolutionSession”。
- **Test scenarios**:
  - **Happy path**: recommendation 门禁准确识别不自洽的推演并拦截；
  - **Edge cases**: post-review 探针准确读取并验证新版本；
  - **Failure paths**: 违规使用自证样本被 post-review 门禁报警。
- **Verification**: 全文核查 recommendation 与 post-review 规范，各工位职责严格超高内聚。

---

### U7. 独立 Held-Out 测试集回放评估与 Candidate 晋升发布 (`ontology_v4`)

- **Goal**: 在隔离环境中选取 5 场未参与设计的历史完赛样本，运行 Parent (`ontology_v3`) 与 Candidate (`v3-c1`) 的对比评估，验证通过后正式发布 `ontology_v4` 并切换 `active.json`。
- **Requirements**: R7, KD5.
- **Dependencies**: U1, U2, U3, U4, U5, U6.
- **Files**:
  - `.evoontology/active.json`
  - `.evoontology/versions/ontology_v4/`
  - `docs/plans/2026-11-06-ce-work-execution-report.md`
- **Approach**:
  1. 选取 5 场 2026-11-04 销售日的已完赛独立比赛（不包含 002/008）；
  2. 启动只读对比回放，检验 Candidate `v3-c1` 是否能消除截断、消除漏看、正确去水并执行双盘自洽；
  3. 对比两版本指标，确认无退化且感知能力提升；
  4. 调用官方工具将 `v3-c1` 正式发布为 `ontology_v4`，更新 `active.json`；
  5. 在执行报告中完整记录演化评估结论。
- **Patterns to follow**: EvoOntology `EvolutionSession` Finalization 协议（deterministic validation -> publish as ontology_vN+1 -> update active.json -> advance checkpoint）。
- **Test scenarios**:
  - **Happy path**: 5 场独立样本回放全部符合全量 21 家时序覆盖与双盘自洽，`active.json` 成功切至 `ontology_v4`；
  - **Edge cases**: 回放过程零数据截断、零工具报错；
  - **Failure paths**: 若出现不可接受的回归，状态机转为 Reject，不推进 active 版本。
- **Verification**: 检查 `active.json` 确认显示 `ontology_v4`，`versions/ontology_v4/` 完整存在。

---

## Verification Contract

### Automated Verification Commands

1. **本体层零决策词条扫描**:
   ```bash
   grep -E "平局死刑|共振设防|唯一核心基准锚" .evoontology/versions/v3-c1/terms.json
   # 预期输出: 空 (0 命中)
   ```
2. **规约层自杀式伪规则扫描**:
   ```bash
   grep -rn "平赔顶高.*顺理成章主推分胜负" skills/deep-analysis/
   # 预期输出: 空 (0 命中)
   ```
3. **H2 零过拟合词条扫描**:
   ```bash
   grep -rn -E "水晶宫|霍芬海姆|桑德兰|萨格勒布|3075305|3075278|周四002|周四008" skills/deep-analysis/
   # 预期输出: 空 (0 命中)
   ```
4. **SQL-05 欧指变盘模板全量化扫描**:
   ```bash
   grep -rn "AND 机构编号 IN (80, 82, 115, 177, 432, 545, 1129)" skills/deep-analysis/ .evoontology/versions/v3-c1/
   # 预期输出: 空 (0 命中，已被全量查询替代)
   ```
5. **EvoOntology 官方语义结构验证**:
   调用 `validate_semantics(workspace="...", version="v3-c1")`
   预期输出: `{"valid": true, "errors": []}`

### Quality Gates

| # | 门禁名称 | 失败条件 (Predicate) | 当前基线 | 预期目标 |
| :---: | :--- | :--- | :--- | :--- |
| **G1** | 本体零决策门禁 | `v3-c1/terms.json` 包含预测/死刑词条 | 3 处违规词条 | 0 处违规 |
| **G2** | 伪规则清除门禁 | `skills/deep-analysis/` 出现平赔顶高分胜负 | 0 处 (已切除) | 严格保持 0 处 |
| **G3** | H2 零过拟合门禁 | `skills/deep-analysis/` 出现队名/比赛编号 | 0 处 | 严格保持 0 处 |
| **G4** | 欧指变盘覆盖门禁 | SQL-05 查询硬编码截断 7 家 CID | 2 处硬编码 | 0 处 (全量覆盖) |
| **G5** | 双盘自洽硬门禁 | 后台让负但前台双选排除受让端 | 允许前台单挑主胜 | 强制包含受让端 |
| **G6** | 官方语义合法门禁 | `validate_semantics` 返回 errors 非空 | 未对 v3-c1 验证 | 100% 结构合法 (0 errors) |
| **G7** | 独立验证隔离门禁 | 使用 002/008 作为唯一验收样本 | 存在数据泄露 | 5 场独立样本 100% 隔离 |

---

## Definition of Done

### Global Completion Criteria
- [ ] 所有 Implementation Units (U1~U7) 均按依赖顺序完成实施与审计；
- [ ] Quality Gates (G1~G7) 全部通过且提供真实的运行命令输出证据；
- [ ] EvoOntology 正式发布 `ontology_v4`，`active.json` 完成原子更新；
- [ ] 5 场独立 Held-out 历史比赛在密封环境中完成回放，无看错、无漏看、无前后台精神分裂；
- [ ] 全程严格执行零临时脚本硬闸门；
- [ ] 未经主人明确输入指示，绝不执行 `git commit` 或 `git push`；
- [ ] 执行过程与验收证据完整落盘至 `docs/plans/2026-11-06-ce-work-execution-report.md`。

### Unit Checklist
- [ ] **U1**: Candidate `v3-c1` 建立并拔除 3 个越权 Terms
- [ ] **U2**: 新增 2 项 Block 约束并扩充全量 21 家变盘模板
- [ ] **U3**: 修订 `deep-analysis` 01 文件与看数规范
- [ ] **U4**: 修订 `deep-analysis` 02 文件做市商三大算子与客胜爆冷对冲
- [ ] **U5**: 修订 `deep-analysis` 03 文件锁死双盘自洽契约
- [ ] **U6**: 修订 `recommendation` 与 `post-review` 交付及探针门禁
- [ ] **U7**: 独立 Held-out 样本回放验收并晋升发布 `ontology_v4`
