---
title: "Superfactory Decoupling and Anti-Overfitting Architecture - Plan"
type: "refactor"
date: "2026-11-05"
artifact_contract: "ce-unified-plan/v1"
product_contract_source: "ce-plan-bootstrap"
execution: "code"
---

## Goal Capsule

- **Objective:** 重构足球倍率分析推演流水线，实现“批量进货 ➔ 集中质检 ➔ 本地无网络逐场推演”的马斯克超级工厂工序解耦，同时彻底拔除推演规约中的一票否决式二元死尺子与偶发案例过拟合，向乔布斯式“零耦合、超高内聚、模块化”架构收敛进化。
- **Means:** 建立基于批次集中抓取与 7 表健康门禁的物理进货缓冲区 (KTD1)；基于做市商博弈第一性原理与学术公理建立去泡沫回归与真实弃守双态辨析机制，破除单一指标死尺子 (KTD2)；贯彻 H2 规约抽象律，清理规约内偶发案例至记忆库，保持推演模型纯抽象化 (KTD3)；规范化四大标准托盘（Tray Contract）消除跨工位私有假设 (KTD4)；在 EvoOntology 只读立宪下实现原子化数据源挂载与多场沙箱隔离 (KTD5)。
- **Authority Hierarchy:**
  1. 真实物理数据与做市商第一性原理（真实时序、净赔付与亚盘净胜球底线）
  2. EvoOntology 只读机位立宪与零脚本门禁
  3. 乔布斯式零耦合/超高内聚契约
  4. 规约抽象化与反过拟合规则
  5. 交付排版与展示格式
- **Stop Conditions:** 任何工位发现数据造假、绕过 EvoOntology 裸读源数据、规约中出现具体球队或历史赛事硬编码、或出现一票否决式死尺子时，立即停线重构。
- **Execution Profile:** 纯本地规约重构与架构收敛，无需引入外部重型依赖，完全基于现有 Python 3.13/3.14、ETLX、EvoOntology MCP 与 Graphify MCP。

---

## Product Contract

### Summary
本方案通过解耦网络 I/O 与本地逻辑推演，将原先“进一场、推一场”的低效单件流升级为“集中批量进货 ➔ 出库健康质检 ➔ 本地无网络逐场高速推演”的超级工厂流水线；并在推演规约层面彻底清除将“退盘升水”、“高平赔”或“剪刀差”一刀切判为死刑的过度拟合死尺子，建立连续概率与做市商双态物理辨析机制，实现各工位 100% 零知识解耦。

### Problem Frame
系统目前存在两大深层架构与认知矛盾：
1. **工序耦合与网络阻塞**：此前推演流水线采用交替串行模式（抓取 1 场 ➔ 挂载 ➔ 派发子代理推演 ➔ 交付 ➔ 抓取下 1 场）。主会话在耗时极长（单场 7~10 分钟）的 LLM 推演期间完全空转，而在抓取阶段又频繁遭遇网络 I/O 等待。更致命的是，一旦某场出现源站数据瑕疵（如重复赔率主键冲突），整条主推演线被迫中断，严重违背高吞吐生产原则。
2. **规约刻舟求剑与过拟合偏见**：在以往的案例复盘中，系统容易将某场具体赛事的偶发特征抽象为绝对的“一票否决死尺子”（例如：将退盘升水无脑定性为庄家弃守、将平赔顶高无脑定性为绝不出平、将公开伤停当做胜负主因）。这种过度拟合导致大模型推演时沦为机械死板的规则解释器，在面对初盘散户溢价释放（De-bubbling）或庄家借题材反向诱空时产生严重误判。

### Key Decisions
- **KD1 (session-settled: user-directed — 批次集中进货胜于交替穿插)**: 批量集中进货并经 7 表质检后，再在本地进行高速逐场推演，解耦网络 I/O 波动对推演主线的打扰。*(Governs R1, R2, R3)*
- **KD2 (session-settled: user-directed — 柔性博弈辨析胜于一票否决死尺子)**: 坚决废黜单一赔率变动或阈值的二元排除死尺子，引入连续去水绝对概率（Probability Dominance）与做市商初盘去泡沫（De-bubbling）双态辨析。*(Governs R4, R5, R6)*
- **KD3 (session-settled: user-directed — 纯抽象模型胜于偶发案例刻舟求剑)**: 规约文件只定义数学模型与做市商物理规律，严禁出现具体队名、赛事编号或偶发复盘借口。*(Governs R7)*
- **KD4 (session-settled: user-directed — 乔布斯式零知识解耦胜于跨工位穿透依赖)**: 工位之间仅面向标准托盘（Tray）与 SQLite 7 表唯一真相源交接，绝不暴露或刺探内部私有实现。*(Governs R8, R9)*

### Requirements

#### 超级工厂工序解耦与批次流水线
- R1. 进货工位（`match-scraper`）支持依据 `meta.md` 赛程单批次连续抓取并清洗当期全部比赛数据，生成独立的 `data/{销售日}/{matchId}.db`，单场抓取异常不阻塞其余场次。
- R2. 设立出库健康质检门禁（Warehouse QC Gate），在进货批次完成后集中核验全量 `.db` 的 SQLite 完整性（PRAGMA integrity_check）与七表合规性，生成结构化物料就绪报告。
- R3. 本地推演阶段实现零网络 I/O 依赖，推演子代理仅通过本地已落盘的合格 `.db` 与 EvoOntology 只读探针读取数据，杜绝推演期间的网络超时与源站阻塞。

#### 推演规约防过拟合与去死尺子（Anti-Overfitting & Anti-Dogma）
- R4. 彻底拔除推演规约中一切单一阈值一票否决逻辑，严禁因“升水/升赔”、“全网高平赔”或“体彩剪刀差”直接剥夺该项合法打出资格。
- R5. 建立做市商“初盘散户溢价去泡沫（De-bubbling，Hegarty & Whelan 2023）”与“做市商真实弃守（Liquidation）”双态物理辨析机制，在让球门槛稳健且去水隐含概率领先时，保障名义强方的胜出候选资格。
- R6. 落实“伤停不背锅律（Anti-Injury-Bait）”，确立公开伤停属于二手滞后题材的定性原则，强制以做市商微观盘赔设防为最高物理准则，严禁单凭伤停做散户式战力扣减。

#### 乔布斯式零知识解耦与模块化收敛
- R7. 严格执行 H2 规约抽象律：`skills/` 下的所有推演规约必须 100% 保持纯抽象博弈物理学定义，严禁硬编码任何真实队伍名称、历史场次代号或特定比分；所有实战经验一律下沉至 `MEMORY.md` 战法库。
- R8. 收敛全系统为四大标准化托盘（Tray Contract）：托盘 1（赛程元数据 `meta.md`）、托盘 2（推演工单 `work_order`）、托盘 3（推演交接卡 `announce`）、托盘 4（物理数据库 `.db` 指纹）。
- R9. 杜绝工位越权与私有实现耦合：推演工位不感知抓取端点与爬虫逻辑；交付工位不改写推演首选次选；复盘工位只做客观对账与本体进化，不脑补无卡赛事。

#### EvoOntology 只读立宪与多场数据源隔离
- R10. 坚决维系 EvoOntology“眼睛与摄像头（只读感知切片）”宪法地位，严禁在本体层硬编码业务推演大脑规则，本体层仅提供物理约束对质与数据窗口划分。
- R11. 建立原子化数据源挂载与任务生命周期守卫，在逐场推演时通过安全隔离机制切换 `current.db`，确保当前分析任务与物理数据库严格 1:1 绑定，防止数据串扰。

### Success Criteria
- 效率提升：批次进货模式下，10~15 场比赛抓取入库总耗时压缩至 8~12 分钟，且推演阶段不受任何网络故障中断。
- 质量与防过拟合：规约审查中 0 个具体队名硬编码，0 个单一指标一票否决死尺子；强队去泡沫退盘时能客观结合去水胜率与让球门槛完成公允裁决。
- 架构纯洁度：工位交互 100% 吻合四大托盘契约，数据真相源 100% 收敛至单场 `.db`，系统架构内聚性达到 10/10。

### Scope Boundaries
- **In Scope:**
  - 编排调度升级：批量集中进货脚本调度与出库 7 表健康质检脚本/函数。
  - 规约深度重构：审查并修改 `AGENTS.md`、`skills/deep-analysis/SKILL.md`、`references/01-看数与物理基准.md`、`references/02-三盘定价.md` 与 `references/03-裁决与交接.md`。
  - 记忆库与案例剥离：将规约内偶发案例迁入 `MEMORY.md` 战法库。
  - 托盘契约卡规范化：固定工单与回传结构。
- **Deferred to Follow-Up Work:**
  - EvoOntology 多工作区并发（Multi-Eye Workspace）：目前保持单挂载点逐场高速排队推演；待未来官方多 workspace 调度成熟后再引入真并行。
  - 泊松分布模型恢复评估：当前继续保持暂停状态。
- **Outside this product's identity:**
  - 任何形式的网格式规则暴力枚举或死板打分表。
  - 任何试图让本体层充当决策大脑的代码实现。

### Acceptance Examples
- AE1 (超级工厂进货与质检): 给定包含 8 场比赛的 `meta.md`，执行批量进货，网络抓取与 ETL 连续执行并落盘 8 个 `.db`，随后出库质检返回 8 场全部 `GATE_FINAL: 0 violations, integrity: ok`，期间无人工干预。
- AE2 (去泡沫双态辨析裁决): 某强队初盘客让半球，临盘因公开伤停消息退至客让平半中水，但尖锐机构（平博）去水后该客胜隐含概率依然排全场第一（41.2%）。推演子代理能够正确识别为初盘溢价去泡沫（De-bubbling），而绝非真实出货弃守，合法保留客胜为首选候选。
- AE3 (规约纯抽象性过检): 全局运行正则扫描 `skills/deep-analysis/`，未发现任何具体球队名称（如“阿森纳”、“AC米兰”、“曼城”等）或场次编号（如“周二005”），纯抽象博弈模型过验 100%。

---

## Planning Contract

### Key Technical Decisions

- **KTD1. 超级工厂批处理流水线架构设计 (session-settled: user-directed — 批次集中进货胜于交替穿插)**
  将以往的交替式主线程阻塞结构重构为“流水线料架缓冲模型”。进货工序一次性打通全天数据，落盘合格 SQLite 物理库；设立独立出库质检器；推演端实现纯本地只读消费，主会话不再在 LLM 算力消耗期间等待爬虫 I/O。
  *(Governs R1, R2, R3)*

- **KTD2. 废黜单一指标一票否决，确立连续概率与三盘张力博弈心法 (session-settled: user-directed — 柔性博弈辨析胜于一票否决死尺子)**
  根据做市商博弈理论（Levitt 2004, Constantinou 2022, Hegarty & Whelan 2023），废除“单边升赔即弃守”、“高平赔即无平”、“体彩低赔剪刀差即一票反选”三条死尺子。裁决核心以“OO-EPC 去水绝对优势度 + 亚盘净胜球物理防守底线”为准绳，将指标位移视为状态辨析线索而非死刑判决。
  *(Governs R4, R5, R6)*

- **KTD3. 规约物理定律纯抽象化与实战案例彻底剥离 (session-settled: user-directed — 纯抽象模型胜于偶发案例刻舟求剑)**
  推演规约（`skills/deep-analysis`）中严禁写入具体赛事特例。所有针对特定比赛的历史教训、庄家特定诱盘手法的归纳，一律收录于 `MEMORY.md` 战法库；规约只陈述抽象的博弈状态机、做市商净赔付约束与数学折合公理。
  *(Governs R7)*

- **KTD4. 乔布斯式四大标准托盘与零知识解耦契约 (session-settled: user-directed — 乔布斯式零知识解耦胜于跨工位穿透依赖)**
  工位交互严格基于四份标准化凭证：
  1. `meta.md`：赛程状态托盘
  2. `work_order`：不可变输入托盘
  3. `announce`：自包含推演契约卡（四维认知卡 + 图谱基因）
  4. `.db`：七表唯一真相源物理文件
  任何工位不得向下游暴露、也不得上游探查私有过程逻辑（如内部 SQL 代码代号、网页解析 xpath 等）。
  *(Governs R8, R9)*

- **KTD5. EvoOntology 挂载环境安全隔离与逐场生命周期守卫**
  在多场分析时，主调度器在进入单场推演前，原子化执行硬链接更新：`mklink /H data\.evo\current.db data\{销售日}\{matchId}.db`，校验指纹一致后再启动 `start_ontology_task`；推演完成后显式调用 `finish_ontology_task`。保证推演工位的只读视网膜始终聚焦于当前唯一比赛。
  *(Governs R10, R11)*

### High-Level Technical Design

#### 超级工厂工序解耦流水线拓扑

```mermaid
flowchart TB
  subgraph Phase0 [阶段 0: 赛程索引]
    M0[match-scraper 模式一] --> Meta[data/销售日/meta.md]
    Meta --> Sched[主调度器生成工单清单]
  end

  subgraph Phase1 [阶段 1: 超级工厂批次进货与质检]
    Sched --> BatchIngest[批次连续抓取 JSONL]
    BatchIngest --> ETLX[ETLX 管道批量清洗落盘]
    ETLX --> RawDBs[data/销售日/*.db 物理货架]
    RawDBs --> QCGate{仓库出库质检 QC Gate}
    QCGate -->|PRAGMA OK & 7表完整| QualifiedPool[合格物料池]
    QCGate -->|缺表或损坏| Quarantine[隔离报警·标记重抓]
  end

  subgraph Phase2 [阶段 2: 本地纯逻辑推演闭环]
    QualifiedPool --> MountLoop[逐场原子挂载 current.db]
    MountLoop --> EvoTask[EvoOntology 只读任务绑定]
    EvoTask --> DeepWorker[deep-analysis 纯逻辑推演]
    DeepWorker --> Devig[sports-math OO-EPC 去水]
    DeepWorker --> Graph[Graphify 图谱认知触点]
    DeepWorker --> Announce[标准 announce 契约卡]
  end

  subgraph Phase3 [阶段 3: 交付与记忆封存]
    Announce --> RecEngine[recommendation 7列表交付]
    Announce --> MemoryDaily[memory/YYYY-MM-DD.md 存证]
    MemoryDaily --> Finish[当期推演闭环]
  end
```

#### 做市商博弈双态物理辨析机制状态机

```mermaid
flowchart TD
  Start[观察到强队盘口位移: 亚盘退盘 或 欧指大幅升赔] --> CheckDom{平博去水绝对概率 Dominance}
  
  CheckDom -->|依然全场第一 >= 38%~40%| CheckAH{亚盘是否守住让球门槛?}
  CheckDom -->|被对手反超 跌入次席| Liquidation[定性为做市商真实弃守出货 Liquidation]
  
  CheckAH -->|仍处合理让球门槛 如平半中低水| Debubbling[定性为初盘散户溢价去泡沫 De-bubbling]
  CheckAH -->|彻底崩塌沦为受让方| Liquidation
  
  Debubbling --> InjuryCheck{是否存在公开利空伤停题材?}
  InjuryCheck -->|存在大众瞩目伤停| BaitAudit[判定为庄家借伤停恐吓阻上 / 制造高赔筹码真空]
  InjuryCheck -->|无特殊题材| PureBalancing[判定为纯粹挤压大众情绪泡沫回归公允中枢]
  
  BaitAudit --> FinalDecision[强队依然具备合法首选胜出资格 / 严禁一票否决]
  PureBalancing --> FinalDecision
  Liquidation --> FadeFavorite[顺应做市商弃守 / 首选反向打出下盘]
```

### System-Wide Impact
- 性能与耗时：全天数据集中抓取由过去的离散 130 分钟降至本地高速推演约 50 分钟以内，减少无谓等待。
- 稳定性：数据清洗故障在进入推演阶段前全部隔离，彻底杜绝推演子代理启动后因数据缺失导致的算力浪费与死锁。
- 规范性：消除规则间的内在矛盾，彻底消灭“因一票否决而选出低概率荒谬赛果”的认知失调问题。

### Risks & Dependencies
- 风险 1：若某日存在部分场次盘口开盘极晚（如早上才开盘的边缘赛事），早间批次可能抓到未开盘状态。
  *对策*：批次进货以开售与开盘清单为准，未开盘场次在质检阶段清晰标记 `[官方未开盘]`，留待临盘批次补充，不阻断已开盘场次。
- 风险 2：去死尺子后，大模型如果走向另一个极端（无视真实出货、盲目信任豪门），可能造成冷门漏网。
  *对策*：通过“亚盘净胜球物理底线（是否沦为受让方）”与“去水绝对胜率是否被反超”作为硬性对质指标，形成双向约束平衡。

### Sources & Research
- Hegarty, M., & Whelan, C. (2023). *De-bubbling and Market Efficiency in Sports Betting*. (初盘散户溢价释放理论)
- Levitt, S. D. (2004). *Why are gambling markets organised so differently to financial markets?* Economic Journal. (做市商偏见引流与净赔付最大化模型)
- Constantinou, A. C. (2022). *Cross-Market Arbitrage and Axiomatic Pricing in European Football*. (欧亚大小球三盘数学映射公理)
- Wheatcroft, E. (2019). *Evaluating probabilistic forecasts in football*. (连续概率胜于二元阈值)

---

## Implementation Units

### U1. 解耦流水线 — 批次集中进货与仓库出库健康质检门禁
- **Goal:** 实现批量化进货与出库 7 表健康质检脚本/函数，将网络 I/O 集中跑完，输出物料质检健康报告。
- **Requirements:** R1, R2, R3
- **Dependencies:** None
- **Files:**
  - `skills/match-scraper/SKILL.md`
  - `skills/match-scraper/scripts/batch_ingest.py` (新增批次调度器)
  - `skills/match-scraper/tests/test_batch_ingest.py` (新增测试)
- **Approach:**
  1. 编写轻量批次进货调度程序，接收销售日或比赛 ID 清单，串行调用现存的 `ingest_spider.py` 与 `pipeline.md` ETL，保持单并发与 1.0~3.0s 随机延迟；
  2. 对生成的 `.db` 运行标准出库质检（PRAGMA integrity_check，七表计数，GATE_FINAL 验证）；
  3. 输出格式化健康度摘要表（MatchId, 状态, 7表行数, 质检结论），合规者进入合格物料池，违规者标记跳过。
- **Patterns to follow:** `skills/match-scraper/scripts/ingest_spider.py`
- **Test Scenarios:**
  - Happy path: 输入 3 场比赛 ID，成功批量生成 3 个 `.db`，质检全部通过并返回 summary 字典。
  - Edge case: 某场比赛源站返回同分钟同赔率重复记录，ETL 依赖 `DISTINCT` 修复正常入库且质检为 0 violations。
  - Error path: 某场比赛网络 403/429 报错，进货工序安全捕获异常，记录该场失败，但继续处理剩余场次。
- **Verification:** 运行单元测试验证批次进货与质检逻辑正常，生成合规报告。

---

### U2. 拔除推演规约单一阈值死尺子与二元排除逻辑
- **Goal:** 全面审查并修正 `skills/deep-analysis/references/` 中的绝对化死尺子，恢复大模型基于连续概率的博弈分析主权。
- **Requirements:** R4
- **Dependencies:** None
- **Files:**
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `skills/deep-analysis/references/02-三盘定价.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
  - `skills/deep-analysis/tests/test_anti_dogma_rules.py`
- **Approach:**
  1. 审查 `01-看数与物理基准.md`：清理将商业庄与平博剪刀差直接一票反向否决的表述，强调外围公允盘口与亚盘防守底线；
  2. 审查 `02-三盘定价.md`：清理“单边升赔 $\ge 0.20$ 必须判弃守”等僵化阈值，改为“需评估初盘去泡沫与筹码重新平衡”；
  3. 审查 `03-裁决与交接.md`：明确禁止因平赔极高（如 $\ge 3.80$）而一票否决平局，强调冷平筹码真空特性。
- **Patterns to follow:** `AGENTS.md` 5.3 节反豪门双标律
- **Test Scenarios:**
  - Happy path: 规约文本断言测试，确认不再包含“100% 判定为弃守”、“绝对不可选择”等二元死尺语句。
  - Integration: 模拟单边升赔且体彩剪刀差拉大的盘面，规约能够引导子代理结合去水概率与亚盘门槛进行柔性综合推演。
- **Verification:** 运行文本断言测试确认全部死尺子表述已被柔性多因子表述替代。

---

### U3. 建立做市商双态物理辨析机制（去泡沫回归 vs 真实弃守）
- **Goal:** 在推演规约核心章节建立成体系的“初盘去泡沫回归（De-bubbling） vs 机构真实弃守（Liquidation）”物理判据。
- **Requirements:** R5, R6
- **Dependencies:** U2
- **Files:**
  - `skills/deep-analysis/references/02-三盘定价.md`
  - `skills/deep-analysis/references/01-看数与物理基准.md`
- **Approach:**
  1. 明确定义两态物理特征向量：
     - 去泡沫回归：初盘受名气深开 ➔ 临盘退盘释放散户溢价 ➔ 平博去水胜率依然全场第一（Dominance $\ge 38\% \sim 40\%$） ➔ 亚盘仍保持合法让球门槛 ➔ 具备合法胜出候选资格；
     - 真实弃守出货：初盘基准坍塌 ➔ 连续退档沦为受让方 ➔ 去水胜率被对手反超 ➔ 平博大幅送水 ➔ 判定为机构彻底放弃防守；
  2. 严密绑定“伤停不背锅律”：公开伤停为做市商制造恐吓、驱赶散户筹码的低成本道具，坚决以真金白银盘赔走势为主轴。
- **Patterns to follow:** Hegarty & Whelan (2023) 论文框架
- **Test Scenarios:**
  - Happy path: 强队退盘但去水胜率保持 45%，符合去泡沫判据，进入合法首选候选池。
  - True liquidation path: 强队退盘沦为受让方，去水胜率降至 30% 被反超，符合真实弃守判据，果断排除首选。
- **Verification:** 检验规约中的状态机定义逻辑清晰无歧义。

---

### U4. 规约纯抽象化治理与实战案例彻底收敛剥离
- **Goal:** 落实 H2 抽象立宪铁律，全面审计并拔除 `skills/` 下所有规约中的具体球队名称、场次代号与偶发比分，实战经验统归记忆库。
- **Requirements:** R7
- **Dependencies:** U2, U3
- **Files:**
  - `skills/deep-analysis/SKILL.md`
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `skills/deep-analysis/references/02-三盘定价.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
  - `MEMORY.md` (增补战法库)
- **Approach:**
  1. 运行全局正则扫描，提取规约中残留的历史具体场次（如特定球队、历史对阵）；
  2. 将具体实战教训与案例归纳为战法模式，写入 `MEMORY.md` 战法库与待验证表；
  3. 将规约正文中的案例替换为抽象数学符号与做市商博弈变量（如 Team A, Team B, Handicap -0.25, Market Maker P）。
- **Patterns to follow:** `AGENTS.md` 硬习惯 H2
- **Test Scenarios:**
  - Audit test: 运行脚本扫描 `skills/deep-analysis/` 下所有 `.md` 文件，确保包含的具体俱乐部名命中数为 0。
- **Verification:** 自动化扫描通过，无具体队名污染。

---

### U5. 乔布斯式四大标准托盘（Tray Contract）与零耦合收敛
- **Goal:** 固化工位交接的标准契约卡格式，消除跨工位刺探与私有实现依赖。
- **Requirements:** R8, R9
- **Dependencies:** U1
- **Files:**
  - `AGENTS.md` (微调工位交接章节)
  - `skills/deep-analysis/SKILL.md` (强化托盘标准定义)
  - `skills/recommendation/SKILL.md` (核对托盘消费)
- **Approach:**
  1. 明确四大托盘定义：托盘 1（`meta.md`）、托盘 2（`work_order`）、托盘 3（`announce` 两段）、托盘 4（`.db`）；
  2. 消除字段隐式依赖：推演端不向交付端泄漏内部 SQL 编号；交付端严禁篡改推演端的 `primary` 与 `secondary` 裁决；
  3. 确保全系统规则、映射唯一真相源，严禁跨工位手抄并存。
- **Patterns to follow:** Hexagonal Ports & Adapters Architecture
- **Test Scenarios:**
  - Contract test: 验证 mock `work_order` 到 `announce` 的字段映射严格对齐，无悬挂依赖与未知字段。
- **Verification:** 工位契约接口测试 100% 通过。

---

### U6. EvoOntology 挂载与任务生命周期自动化守卫
- **Goal:** 规范单场分析时 `data/.evo/current.db` 的原子切换与 Evo Task 注册/完成生命周期，杜绝跨场数据污染。
- **Requirements:** R10, R11
- **Dependencies:** U1, U5
- **Files:**
  - `skills/deep-analysis/SKILL.md`
  - `skills/post-review/SKILL.md`
- **Approach:**
  1. 确立推演前的挂载守卫动作：物理检查目标 `.db` 存在 ➔ 原子更新 `current.db` 硬链接 ➔ 校验指纹一致 ➔ 启动 Evo Task；
  2. 确立推演后的闭环守卫动作：生成标准 `announce` ➔ 显式调用 `finish_ontology_task` 记录轨迹；
  3. 严禁在推演期间变更 `current.db` 指向，确保推演期间数据库沙箱严格 1:1 稳定。
- **Patterns to follow:** `data/.evo/current.db` 硬链接模式
- **Test Scenarios:**
  - Integration: 模拟连续两场不同比赛推演，切换挂载点后核验 `probe_match_info` 查询返回的比赛 ID 严格与当前工单一致。
- **Verification:** 挂载切换流程安全可靠，零数据串扰。

---

## Verification Contract

### 自动化质量门禁与测试命令

1. **规约抽象化审计 (Anti-Overfitting Abstract Audit):**
   ```bash
   python -c "
   import re, glob
   files = glob.glob('skills/deep-analysis/**/*.md', recursive=True)
   forbidden = ['阿森纳', 'AC米兰', '曼城', '皇家马德里', '巴塞罗那', '拜仁', '巴黎圣日耳曼', '尤文图斯', '利物浦', '切尔西', '国际米兰']
   violations = []
   for f in files:
       content = open(f, encoding='utf-8').read()
       for w in forbidden:
           if w in content:
               violations.append((f, w))
   if violations:
       print('FAILED: Found concrete team names in abstract skills:', violations)
       exit(1)
   print('PASSED: 100% Abstract Domain Models in deep-analysis skills.')
   "
   ```

2. **死尺子排查审计 (Anti-Dogma Audit):**
   ```bash
   python -c "
   import re, glob
   files = glob.glob('skills/deep-analysis/references/*.md')
   patterns = [r'100% 判定为弃守', r'一票否决', r'绝对不可选择', r'绝不出平']
   violations = []
   for f in files:
       content = open(f, encoding='utf-8').read()
       for p in patterns:
           if re.search(p, content):
               violations.append((f, p))
   if violations:
       print('FAILED: Found binary dogmatic rules in references:', violations)
       exit(1)
   print('PASSED: Zero binary dogmatic rules detected.')
   "
   ```

3. **四大托盘契约与 SQLite 质检回归:**
   ```bash
   python -m unittest discover -s skills/match-scraper/tests -p "test_*.py"
   ```

---

## Definition of Done

- [ ] **超级工厂批次进货已实现**：网络 I/O 集中执行，输出合规物料清单，推演过程实现 100% 离线确定性。
- [ ] **规约死尺子已拔除**：单一阈值一票否决逻辑全面退出规约，替换为连续去水概率与双态物理辨析机制。
- [ ] **规约纯抽象化过检**：`skills/deep-analysis/` 目录下 0 具体队名、0 偶发场次硬编码，实战案例全部收敛至 `MEMORY.md`。
- [ ] **乔布斯式契约化闭环**：四大标准托盘字段定义完备，工位之间 100% 零知识解耦。
- [ ] **EvoOntology 只读立宪稳固**：本体层守住只读机位，多场数据源原子切换安全可靠。
