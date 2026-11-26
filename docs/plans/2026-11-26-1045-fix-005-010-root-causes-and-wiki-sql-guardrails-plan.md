---
title: 修复 005/010 盲跑实证根因：H2 防泄漏隔离、平手盘客水 SQL、深盘弃守口径与串关风控
date: 2026-11-26
type: fix
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: knowledge-work
---

# 修复 005/010 盲跑实证根因：H2 防泄漏隔离、平手盘客水 SQL、深盘弃守口径与串关风控

## Goal Capsule

- **Objective:** 让足球推演与赛后复盘链路在面对「平手客低水」「深盘持久弃守」「多路由并发冲突」「核心中轴重伤」四类真实场景时，能给出无口径歧义、无未来信息污染、前后台一致且串关风控隔离的稳定判断。
- **Means:** 通过 H2 零泄漏净化与复盘防火墙（KTD1）、Query #3/#5 平手盘动态低水侧追踪（KTD2）、深盘持久高位弃守与全周期欧指双门禁统一（KTD3）、复杂局 Wiki 2–4 篇自适应激活（KTD4）及串关核心伤停隔离（KTD5）一次性闭环修复，不写业务代码、不改 `.db` 表结构、不引入单因子死阈值。
- **Authority Hierarchy:** `AGENTS.md`（十道硬闸门 + H1–H4）> `.github/CONTRIBUTING.md`（11 条原则）> 本 Plan Product Contract > 各 Skill 唯一 Canonical Owner 文件。
- **Stop Conditions:** 任一改动触及 `.db` 七表结构、删除既有 `verified[]` 历史、在 `wiki/` 非 `log.md` 文件残留 7 位场次 ID 或比分、破坏 Query #3/#5 下游既有列名、或在未获主人指令下执行 `git commit/push` 或启动推演业务态，立即停线回报。
- **Execution Profile:** `knowledge-work`（纯 Markdown 规约、OKF Wiki 卡片、内嵌只读 SQL 模板与只读 MCP 验证），单会话由 `ce-work` 顺序执行 U1→U6 并交主人终验。
- **Ownership:** 计划由本轮 `/ce-plan` 产出；实施由主人授权后的 `ce-work` 完成；不自动提交 Git。

---

## Product Contract

### Summary

基于 `2026-11-25` 欧冠 8 场完场复盘及 `2026-11-26` 对周三005（平手客低水开放对攻）与周三010（深盘连退超满水+7核心伤停）双全新盲跑子代理的真实 `transcript.jsonl` 过程监测，本计划一次性修复 6 项已实证定位的系统性缺陷，同时找回旧版体系中经实践验证且符合 H2 量化防劣化红线的核心做市智慧。

### Problem Frame

1. **H2 时间泄漏破口**：赛后复盘向 `skills/deep-analysis/wiki/index.md` §四 `H4/H5` 写入了 7 位场次 ID 与完场比分，并在 5 张 `playbooks/*.md` 的 `verified[].method` 写入了带日期的特定单场归因，导致离线盲跑复演读取目录时即接触未来赛果信息。
2. **Query #3 / #5 平手盘方向盲区**：`skills/deep-analysis/references/01-看数与物理基准.md` 在 `盘口 = '0'` 时固定取 `主水` 作为 `上盘水`，导致客队为低水优势方时 `同盘最高上盘水`、`谷点上盘水` 与 `delta_w_late` 错追主队水，且 `Query #5` `dedup` 未检测 `客水` 变化。
3. **深盘弃守规则双侧越界与口径歧义**：
   - **过松侧（如欧指全周期仍 `15降/3升` 挺热、仅亚盘 `-1.0@1.07`）**：现行 `false-favorite-trap.md` 与 `SKILL.md` 未把「非体彩欧指全周期大面积升热且 `delta_p_pin < 0`」设为解除 `argmax P` 的前置刚性条件，引发盲目推翻强势热门。
   - **过紧与歧义侧（如全周期 `20/20` 升热 `-12.28%` + `-1.75` 连退 `-1.0@1.05~1.13` + 大小球跌 1 球 + 7 核心缺阵）**：`SKILL.md` 第 109 行的「`受让不败>50%`」未定义是 1X2 去水概率还是亚盘不败概率、「`亚盘热门低水0/7`」未界定退档低水归属、`false-favorite-trap.md` `not:#2` 嵌套豁免过绕导致原 Worker 读反并误杀主树，且丢掉了旧版“终盘远高于初盘防线时，中盘峰值后的小幅技术回撤不改持久弃守本质”的判定视角。
4. **Wiki `<=3` 篇刚性上限截断复杂局交叉战法**：当单场同时命中 4–5 条路由时，硬帽 `<=3` 篇直接截断了 `ou-handicap-divergence.md`、`crushing-vig-suppression.md` 或 `head-fake.md`。
5. **极端核心伤停乱局未在串关层隔离**：旧版将单边 `>=5` 伤含核心中轴标为高方差乱局禁作主战，新版取消隔离后将 7 核缺阵且缺首发的场次同时塞入两条 2 串 1，造成相关性叠加全损。
6. **生产 SQL 行数预期漂移**：`01-看数与物理基准.md` 与 `SKILL.md` 仍标称 `Query #5 <= 95`、`Query #6 <= 45`，低于真实高波动欧冠场次实测（`96` / `91` 行，均 `truncated=false`）。

### Requirements

- R1. 彻底清除 `skills/deep-analysis/wiki/` 下除 `log.md` 外全部文件中的 7 位场次 ID、具体比分与可反推单场赛果的日期事件描述，并在 `skills/post-review/references/03-巡检与Evo环境.md` 建立复盘写入防泄漏硬闸门（防止后续复盘再度写入）。
- R2. 修复 `skills/deep-analysis/references/01-看数与物理基准.md` 的 `Query #3` 与 `Query #5`：当 `盘口 = '0'` 时动态跟随当前低水优势侧计算 `上盘水`/`下盘水`/`谷点上盘水`/`delta_w_late`（保留全部既有输出列名并在 `最新让球方向` 显式标 `平手(客低)`/`平手(主低)`/`平手(均水)`）；`Query #5` `dedup` 同步检测 `客水` 变化，并校准 `Query #5/#6` 行数说明与 `SKILL.md §2.2` 一致。
- R3. 在唯一真相源 `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md` 与操作入口 `skills/deep-analysis/SKILL.md` 第 102/109 行消除三处实证口径歧义并找回旧版“持久阶梯高位弃守”视角：
  - 明确「非体彩欧指全周期大面积升热（升热家数 `>= 60%` 且 `delta_p_pin < 0`）」为深盘超满水解除 `argmax P` 的前置必要条件，杜绝在欧指全周期大面积降热门时越界反打；
  - 明确「持久高位弃守」视角：深盘全周期欧指大幅升热且终盘显著滞留于初盘之上（未回踩初盘防线）时，中盘峰值后的局部技术回撤不得单独定性为“回稳正路”；
  - 明确「`同盘热门低水 0/7`」统计口径：已跨档退至更浅盘口的机构计入退档走弱证据，不计作原深盘低水设防；
  - 明确「`受让不败 > 50%`」为 1X2 去水概率 $\pi_{\text{dog}}+\pi_D > 50\%$，并增补「深盘连退弃守双覆对质分支」：当同时满足全周期跨盘连退 `>= 0.5` 档 + 非体彩欧指 `>= 80%` 升热 + 同盘主流超满水/低水 `0` 家 + 大小球同步退盘 + 核心中轴重伤时，允许前台 1X2 首/次选在三端对质后覆盖「受让胜 + 平」（不再因 $\pi_{\text{fav}}>50\%$ 强锁热门必占一席）；
  - 简化重排 `false-favorite-trap.md` `not:#2`，消除嵌套双重否定，避免 Worker 再次误读毙掉主树。
- R4. 在 `skills/deep-analysis/SKILL.md` 第 102 行补充均势平手大球（`0.0` + `OU >= 3.0` + 主客去水差 `<= 3.0pp` + 缺首发）的高比分平局方差提示与次选三端对质要求（只提示风险与对质，不强行推翻更高概率项，严守 Noise 边界）。
- R5. 在 `skills/deep-analysis/SKILL.md` 工位 3 将 Wiki 稀疏激活上限升级为自适应分级：常规局（`wiki_scan.matched <= 2`）维持合读 `<= 3` 篇；复杂多冲突局（`wiki_scan.matched >= 4`）允许合读 `<= 4` 篇（`1` 主树 + `<= 2` 对立/交叉战法树 + `<= 1` 特征卡），Layer 3 `evaluation/` 仍保持赛前 `0` 读。
- R6. 在 `skills/recommendation/SKILL.md` §3.1 第 3 条补充串关核心风控：单边伤停 `>= 5` 人含核心中轴（门将/中卫/中锋）且缺正式首发（`阵容=0行`），或存在前后台方向张力（1X2 站热门而让球站受让）的场次，禁选作「稳健 2 串 1」与「次稳对冲 2 串 1」核心胆，且同一高不确定性场次禁重复出现在两组串关中（单场 7 列表仍 100% 保留）。
- R7. 全部变更完成后须通过 OKF `validate.py --strict`（0 errors, 0 warnings）、实库只读 `Query #3/#5` SQL 回归（验证 `3073143.db` 与 `3073133.db`）、更新 `wiki/log.md`，并明确处理 Graphify 增量同步状态。

### Scope Boundaries

- **In Scope:** `skills/deep-analysis/`（`SKILL.md`、`references/01-看数与物理基准.md`、`wiki/index.md`、`wiki/log.md`、`wiki/playbooks/*.md`）、`skills/post-review/references/03-巡检与Evo环境.md`、`skills/recommendation/SKILL.md`。
- **Out of Scope:** 不改动 `AGENTS.md`、不改动 `match-scraper` 爬虫与 `.db` 七表物理 Schema、不修改历史已封存的 `data/2026-11-25/cards/*.yaml` / `meta.md` / `04-累计战绩与复盘总表.md`、不启动 `ontology_v11` 进化、不恢复独立泊松、不执行任何 Git `commit`/`push`。

### Deferred to Follow-Up Work

- **EvoOntology `ontology_v11` 进化（`79/30` 轨迹已满）**：独立于本次规约/SQL/Wiki 修复，待本次修复验收后由主人单独授权启动 `evolve-ontology`。
- **Crown 波胆第四盘接入**：涉及爬虫新增端点与 `.db` 扩表，属独立架构演进，不混入本次纯规约与只读 SQL 精修。
- **Graphify 宿主模型全量重提**：因 `local-openai` 在 `graphify extract .` 存在抽稀缩水拦截，本次实施收尾将按 `03-巡检与Evo环境.md` 走宿主模型官方 `--update` 增量同步或如实保留 2,111 节点完好旧图并汇报。

### Outstanding Questions

- 无阻塞执行的问题（`blocking: 0`）。所有技术抉择已由既有盲跑实证与 H1–H4 规约锁定。

### Sources

- 盲跑实证日志（2026-11-26）：`3073143`（周三005）与 `3073133`（周三010）只读复演 Telemetry 及 `finish_ontology_task` 官方回执。
- 历史旧版智慧对照：`SKILL旧版.md`（L869–874 持久阶梯高位弃守、L1047/1386 前后台自洽、L1468 去水排序非自动首选）与 `下注决策手册.md`（L15–21 极端伤停乱局、L214–223 串关相关性控制）。
- 项目宪法与学术基座：`AGENTS.md`、`.github/CONTRIBUTING.md`、`docs/specs/OKF-SPEC-v0.3.md`、`skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md`（Levitt 2004, Constantinou 2022, Hegarty & Whelan 2023, Hewamalage 2023, Aiyer 2023）。

---

## Planning Contract

### H1 方案对比与取舍（遵循 `AGENTS.md` 硬习惯 H1）

| 参考来源 | 适用场景 | 可借鉴点 | 不适用/拒绝项 | 本计划取舍 |
| :--- | :--- | :--- | :--- | :--- |
| 旧版 `SKILL旧版.md` L869–874 & L1047 | 深盘持久升赔与前后台劈叉 | 终盘显著高于初盘时，峰值后局部技术回撤不改弃守本质；后台受让底线优先对质 | 单因子硬熔断（如仅凭 `Δ>=+0.20` 100% 禁选）违背 H2 防魔数 | 升级为「欧指全周期升热 + 亚盘连退/同盘超满水 + 大小球退盘」多维共振解绑，禁单因子一票否决 |
| 旧版 `下注决策手册.md` §1.1 & §7.3 | 极端核心伤停与多组串关 | 单边 `>=5` 伤含核心中轴作高风险乱局隔离；串关相关性上限 | 整场跳过不做推演（违背全量 1:1 铁律） | 单场 7 列表 100% 保留，仅在 `recommendation` 串关层禁作稳健/次稳胆且禁双串重复复用 |
| Hewamalage (2023) & OKF v0.3 §5 | 知识库生命周期与防前视泄漏 | `wiki/` 仅存跨场抽象规律与机器核验计数，与单场赛果严格时间隔离 | 把 `matchId`/比分写进 `H1–H7` 摘要或 `verified[].method` | 全面清洗 `wiki/` 泄漏并写入 `03-巡检与Evo环境.md` 永久闸门 |

### Key Technical Decisions

- KTD1. **Wiki 零泄漏 SSOT 分层**（Governs R1）：单场 `matchId`、比分与赛果归因仅存 `data/{销售日}/meta.md` 与 `skills/deep-analysis/wiki/log.md`（赛前 Worker 零读取）；`wiki/index.md` §四与 `wiki/playbooks/*.md` 的 `verified[].method` 仅存抽象统计与泛化边界，杜绝盲测时间泄漏。
- KTD2. **Query #3/#5 平手盘动态低水侧保名升级**（Governs R2）：不增删破坏下游的字段名；在 `Query #3` 保留全部现有列名，对 `最新盘口 = '0'` 按 `最新客水 < 最新主水` 动态把 `上盘水/谷点上盘水/delta_w_late` 绑定至真实低水优势侧，并将 `最新让球方向` 细化为 `平手(客低)` / `平手(主低)` / `平手(均水)`；`Query #5` `dedup` 补全 `客水` 变动检测并对 `0` 盘同步捕获双边极值。
- KTD3. **深盘弃守双侧对齐与单一真相源收口**（Governs R3, R4）：完整精算判据（含全周期欧指升热前提、持久高位弃守、同盘低水 `0/7` 退档口径、简化版 `not:#2`）唯一落盘 `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`；`skills/deep-analysis/SKILL.md` 第 102/109 行只做简洁口径锚定（定义 `受让不败>50%` 为 1X2 去水口径，并挂接深盘连退弃守双覆对质分支与平手大球方差提示），避免跨文件双份手抄（H3/H4）。
- KTD4. **Wiki 稀疏激活自适应配额**（Governs R5）：`wiki_scan.matched <= 2` 维持合读 `<= 3` 篇（零额外 Token 税）；仅当 `wiki_scan.matched >= 4` 时放宽至 `<= 4` 篇（`1` 主树 + `<=2` 交叉/对立树 + `<=1` 特征卡），兼顾复杂盘面覆盖率与上下文预算。
- KTD5. **串关核心伤停隔离下沉至 `recommendation`**（Governs R6）：保持阶段 2（纯推演）与阶段 3（总装串关）零耦合，仅在 `skills/recommendation/SKILL.md` §3.1 第 3 条增加串关胆资格过滤与去重规则，不反向干预单场 1X2 首/次选。

### High-Level Technical Design

> 方向性架构草图（非代码实现，展示本次 5 个模块间的单向契约与防泄漏边界）：

```text
[Stage 1 .db 物理原件 (只读不变)]
        │
        ▼
[U2: 01-看数与物理基准.md · Query #3/#5]
  ├─ 盘口='0' 动态识别 平手(客低)/平手(主低) → 上盘水 & delta_w_late 对齐低水优势侧
  └─ Query #5 dedup 覆盖 主水+客水，更新行数参考上限
        │
        ▼
[U4: deep-analysis/SKILL.md · 工位 3 Wiki 自适应稀疏门]
  ├─ matched <= 2 → 合读 <= 3 篇 (维持省 Token)
  └─ matched >= 4 → 合读 <= 4 篇 (防复杂多冲突局误截断交叉战法)
        │  (U1 保证 wiki/index.md & playbooks/*.md 零 matchId/比分时间泄漏)
        ▼
[U3: false-favorite-trap.md (SSOT) + SKILL.md 第 102/109 行]
  ├─ 必要前提：非体彩欧指全周期升热(>=60%, delta_p_pin<0) → 阻断 007 类过松越界
  ├─ 持久高位弃守：终盘显著高于初盘时，峰值微弹不判回稳 + 同盘低水 0 家(退档计走弱)
  ├─ 明确口径：受让不败>50% = 1X2去水；连退弃守共振放行 受让胜+平 双覆对质 → 消除 010 僵死
  └─ 平手大球(0.0 + >=3.0 + 差<=3pp) 标方差对质（不强改首选）
        │
        ▼
[U5: recommendation/SKILL.md · §3.1 串关风控隔离]
  └─ 单边>=5核心伤停+缺首发 或 前后台张力 → 禁入稳健/次稳胆 & 禁双串重复，单场 7 列表全留
        │
        ▼
[U1: post-review/references/03-巡检与Evo环境.md · 步骤 8.5.1 H2 防火墙]
  └─ 赛后回写 wiki/index.md & playbooks/*.md 强制剥离 matchId/比分/队名（仅留 meta.md & log.md）
```

### Assumptions

- EvoOntology 激活本体 `ontology_v10` 无需修改即可直接执行更新后的 `Query #3/#5`（七表物理列名零变动）。
- `skills/deep-analysis/references/03-裁决与交接.md` 的 `card_version: 3` Schema 与四守恒定律无需变更，所有下游消费者（`recommendation`、`post-review`）100% 向后兼容。

### Implementation Constraints

- 严守 H2（`wiki/` 与 `skills/` 规约正文严禁出现任何队名、7 位 `matchId`、具体比赛比分或无精算依据的裸魔数）。
- 严守 H3（规则定义只落单一 Canonical Owner，下游只放单向指针）。
- 严守 H4（只写正道、精炼无废话，不保留已废旧规则措辞形成叠床架屋）。
- 严守 Gate 3（零临时脚本，不用 `python -c`）与 Gate 5（不 `git commit`/`push`）。

### Sequencing

`U1`（清除现有泄漏并立防火墙）→ `U2`（修 `Query #3/#5` SQL 与行数口径）→ `U3`（修 `false-favorite-trap.md` 与 `SKILL.md` 裁决口径）→ `U4`（升级 `SKILL.md` 工位 3 自适应篇数上限）→ `U5`（补充 `recommendation/SKILL.md` 串关核心伤停隔离）→ `U6`（全量门禁检验、实库 SQL 只读回测、`wiki/log.md` 记账与 Graphify 同步收尾）。注：`U1`、`U2`、`U5` 互不冲突可并行落盘，`U3` 与 `U4` 同改 `SKILL.md` 需串行合批写入。

---

## Implementation Units

### U1. H2 零泄漏清洗与复盘写入防火墙

- **Goal:** 彻底清除 `wiki/` 活跃知识文件的场次 ID、具体比分与日期单场剧透，并在 `post-review` 建立永久防泄漏约束。
- **Requirements:** R1, KTD1
- **Dependencies:** 无
- **Files:**
  - `skills/deep-analysis/wiki/index.md`（L64–L70）
  - `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`（L20–L23）
  - `skills/deep-analysis/wiki/playbooks/multi-book-consensus-collapse.md`（L20–L23）
  - `skills/deep-analysis/wiki/playbooks/tiered-defense-mismatch.md`（L22–L25）
  - `skills/deep-analysis/wiki/playbooks/head-fake.md`（L22–L25）
  - `skills/deep-analysis/wiki/playbooks/price-over-handicap.md`（L19–L22）
  - `skills/post-review/references/03-巡检与Evo环境.md`（L17–L22）
- **Approach:**
  1. 改写 `wiki/index.md` `H4` 与 `H5`：删除 `3073095`、`3073120`、`3073133`、`3073192` 及 `(2:0)/(0:3)/(2:1)/0:1`、具体日期 `11-25 欧冠` 字样，仅保留泛化统计（`4胜/2负/6场（66.7%）`、`4胜/0负/4场`）与抽象机理说明（如“欧指全周期仍挺热下 2 场失手；全周期大面积升热+退球+核心重伤场次不可单凭非超大球否决”）。
  2. 改写上述 5 张 `playbooks/*.md` 最新一条 `verified[].method`：保留 `by: process:post-review-okf-audit`、`at` 时间戳及既有历史 `verified[]` 条目，仅将 `method` 中的 `2026-11-25欧冠` 等单日事件提示泛化为 `洲际杯赛实盘赛后归因核对（<抽象命中/失手计数>，machine-confirmed，非人工审核）`。
  3. 在 `skills/post-review/references/03-巡检与Evo环境.md` 步骤 `8.5.1` 第 3–4 项增补硬规则：`wiki/index.md` §四与 `playbooks/*.md` 的 `verified[].method` 严禁写入 7 位 `matchId`、队名、具体比分或可反推单场赛果的日期事件描述（单场明细只落 `data/{销售日}/meta.md` 与 `wiki/log.md`）。
- **Test Scenarios:**
  - 扫描 `skills/deep-analysis/wiki/` 下除 `log.md` 外全部 `.md` 文件，正则匹配 7 位场次 ID 应为 `0` 处（改前实测 `2` 处：`index.md:67,68`）。
  - 扫描 5 张 `playbooks/*.md` 的 `verified[].method`，确认既有 `okf-v0.2-refactor-audit` 与 `2026-11-25T02:38:00Z` 历史条目 100% 完整保留。
- **Verification:** 运行 Verification Contract Gate G1 与 G2。

### U2. 修复 Query #3/#5 平手盘客低水追踪并校准行数上限说明

- **Goal:** 消除 `盘口 = '0'` 且客队低水时的 `上盘水`/`delta_w_late` 方向盲区与 `Query #5` 客水去重漏行，并对齐 `Query #5/#6` 常规行数预期。
- **Requirements:** R2, KTD2
- **Dependencies:** 无
- **Files:**
  - `skills/deep-analysis/references/01-看数与物理基准.md`（L21–L22, L107–L159, L211–L283）
  - `skills/deep-analysis/SKILL.md`（L70–L71，仅同步行数预期文本，不复制 SQL）
- **Approach:**
  1. **改造 `Query #3`**：先在 `raw_base` 中按 `机构编号` 计算 `rn_asc / rn_desc / cnt`，再通过 `latest_side` 判定各机构当前低水侧（`盘口 LIKE '-%'` → `'客'`；`盘口 = '0' AND 客水 < 主水` → `'客'`；其余 → `'主'`）；在 `raw` 中按 `latest_side` 动态绑定 `上盘水`/`下盘水`（客低平手盘时 `上盘水 = 客水`、`下盘水 = 主水`），并将 `让球方向` 输出为 `'客让'` / `'主让'` / `'平手(客低)'` / `'平手(主低)'` / `'平手(均水)'`。保持输出列集合与既有列名 100% 不变。
  2. **改造 `Query #5`**：在 `base` 增加 `LAG(客水) OVER w_asc AS raw_prev_aw`，`dedup` 条件升级为 `raw_rn_asc = 1 OR raw_rn_desc = 1 OR 盘口 != raw_prev_line OR 主水 != raw_prev_w OR 客水 != raw_prev_aw`；同步按最新低水侧动态定义 `盘口 = '0'` 的 `上盘水`/`下盘水`，确保 `rn_max_w / rn_min_w` 捕获真实低水侧极值。
  3. **更新行数说明**：将 `01-看数与物理基准.md`（L21–22, L211, L249）与 `SKILL.md`（L70–71）的常规行数参考调为 `Query #5` `<= 110` 行、`Query #6` `<= 95` 行（仍以 `truncated=true` 作为唯一拆读触发条件）。
- **Test Scenarios:**
  - 在 `data/2026-11-25/3073143.db`（平手客低水）上经 EvoOntology 只读执行新 `Query #3`：`status=="ok"`, `truncated==false`, 返回 `7` 行，6 家客低水机构 `最新让球方向 = '平手(客低)'`，`最新上盘水` 等于 `最新客水`（如平博 `0.90`），`delta_w_late` 反映客水末段回弹而非主水。
  - 在 `data/2026-11-25/3073133.db`（客让 `-1` / `-0.5/1`）上经 EvoOntology 只读执行新 `Query #3` 与 `Query #5`：`status=="ok"`, `truncated==false`，客让盘行为与旧版完全等价，且 `Query #5` 保留全部有效客水异动帧。
- **Verification:** 运行 Verification Contract Gate G3 与 G6（实库只读执行）。

### U3. 消除深盘弃守口径歧义、简化 `not:#2` 并找回持久高位弃守视角

- **Goal:** 统一 `false-favorite-trap.md` 与 `SKILL.md` 第 102/109 行的深盘弃守解绑条件，消除 `007` 过松越界与 `010` 口径僵死/读反 `not:#2` 两类对称缺陷，并补充均势平手大球方差对质提示。
- **Requirements:** R3, R4, KTD3
- **Dependencies:** U1（避免同文件冲突）
- **Files:**
  - `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`（L39–L49, L87, L95, L122）
  - `skills/deep-analysis/SKILL.md`（L102, L109）
- **Approach:**
  1. **重构 `false-favorite-trap.md`（唯一精算定义源）**：
     - 简化 `not:#2` 为无嵌套双句：常规小球不适用“对攻穿盘”子支路；但若同时满足【深盘 `|h|>=1.0` + 核心（平博/易胜博/皇冠/Bet365 任一）破 `>=1.05` 超满水 + 主流 `>=5/7` 站 `>=1.00` + 同盘热门低水 `0` 家（已跨档退浅机构计退档走弱、不计原盘低水）+ **非体彩欧指全周期大面积升热（升热家数 `>= 60%` 且 `delta_p_pin < 0`）** + 大小球退盘或平赔下压】的弃守共振，则直接放行主树高位弃守，不受 `not:#2` 否决。
     - 在 `§一.3` / `§二.1` / `§四` 明确两条边界：① **全周期欧指硬前提**（若非体彩欧指全周期仍大面积降热门、`delta_p_pin` 未实质转负，严禁仅凭亚盘高水越界推翻 `argmax P`）；② **持久高位弃守原则**（若欧指全周期大面积升热且终盘显著滞留初盘之上未回踩初盘防线，中盘峰值后的小幅技术回撤不得单独定性为“回稳正路”）；③ **深盘连退弃守双覆对质**：当同时满足跨盘连退 `>=0.5` 档 + 非体彩 `>=80%` 升热 + 同盘低水 `0` 家 + 大小球退盘 + 核心中轴重伤时，前台 1X2 三端对质应开放「受让胜 + 平」双覆候选，不因 $\pi_{\text{fav}}>50\%$ 强锁热门必占一席。
  2. **精简对齐 `skills/deep-analysis/SKILL.md`（L102, L109）**：
     - 显式锚定「`受让不败 > 50%`」指 **1X2 去水概率 $\pi_{\text{dog}}+\pi_D > 50\%$**；
     - 显式锚定「`同盘热门低水 0 家`」（退档机构计走弱不计原盘低水）与「`非体彩欧指全周期升热 >=60%`」前置条件，通过指针指向 `false-favorite-trap.md`，不再堆砌重复长句；
     - 在第 102 行第 9 步追加 1 句平手大球提示：`0.0` 平手盘配开放大球（`>=3.0`）且主客去水差 `<=3.0pp`、缺正式首发时，须在 `doubts/risks` 显式标出高比分平局（如 `2:2`）方差并完成次选三端对质（不强行推翻更高概率项）。
- **Test Scenarios:**
  - 对照「欧指全周期 `15降/3升` + 亚盘 `-1.0@1.07`」场景：因不满足“非体彩欧指全周期升热 `>=60%`”，规则清晰阻断 `argmax P` 越界翻转。
  - 对照「欧指 `20/20` 升热（`-12.28%`）+ `-1.75` 退 `-1.0@1.05~1.13` + 188Bet 退 `-0.75` + 大小球跌 1 球 + 7 核缺阵」场景：同盘低水清晰记 `0` 家、不被 `not:#2` 误杀、不因近 12h 小幅回撤误判回稳，且开放「受让胜 + 平」双覆对质。
  - 对照「`0.0` 平手 + `3/3.5` 大球 + `36% vs 38.3%`」场景：显式提示高比分平局方差但不破坏概率排序自洽。
- **Verification:** 运行 Verification Contract Gate G4。

### U4. 升级工位 3 Wiki 自适应稀疏激活上限（`<=3` → 复杂局 `<=4`）

- **Goal:** 防止多路由并发冲突局（`wiki_scan.matched >= 4`）因硬性 `<=3` 篇上限盲目截断关键交叉战法卡，同时保持常规局零额外上下文开销。
- **Requirements:** R5, KTD4
- **Dependencies:** U3（同改 `SKILL.md`）
- **Files:**
  - `skills/deep-analysis/SKILL.md`（L85）
- **Approach:**
  - 将 `SKILL.md` L85 中「硬激活 `2` 篇、合读 `<=3` 篇」升级为：「常规局（`wiki_scan.matched <= 2`）硬激活 `1` 主树 + `1` 对立/残差树，连同 Layer 1 特征卡合读 `<= 3` 篇；复杂多冲突局（`wiki_scan.matched >= 4`）允许扩至合读 `<= 4` 篇（`1` 主树 + `<= 2` 对立/交叉战法树 + `<= 1` 特征卡）」，严禁全库乱翻，Layer 3 `evaluation/` 仍保持赛前 `0` 读。
- **Test Scenarios:**
  - 常规局（命中 `<=2` 路由）：读取上限保持 `<=3` 篇，Token 零增长。
  - 复杂局（命中 `4–5` 路由）：可同时读入 `false-favorite-trap`、`tiered-defense-mismatch`、`ou-handicap-divergence`（或 `crushing-vig-suppression`）与 `asian-handicap-euro-mapping`，不再出现“配额已满被迫跳过第 3 棵交叉战法树”。
- **Verification:** 运行 Verification Contract Gate G4（含 L85 断言）。

### U5. 串关层增加核心中轴重伤与前后台张力隔离

- **Goal:** 避免高方差极端核心伤停局或前后台张力场次被选为「稳健/次稳 2 串 1」胆材或在多组串关中重复暴露相关性风险。
- **Requirements:** R6, KTD5
- **Dependencies:** 无
- **Files:**
  - `skills/recommendation/SKILL.md`（L73）
- **Approach:**
  - 在 `skills/recommendation/SKILL.md` §3.1 第 3 条（「2 串 1 必出硬规则」）的稳健/次稳资格约束中新增两句：① 单边伤停 `>= 5` 人且涉及核心中轴（门将/中卫/中锋）同时缺少正式首发（`阵容=0行`），或卡内存在前后台方向张力（1X2 站热门而让球站受让）的场次，**禁选作「稳健 2 串 1」与「次稳对冲 2 串 1」核心胆**（仅可留在单场 7 列表及「博高赔混投」的受让/冷平侧）；② 同一高不确定性场次禁在多组 2 串 1 中重复复用，避免单一冷门引发多串团灭。
- **Test Scenarios:**
  - 模拟 8 场欧冠（含 1 场客队 7 核缺阵+缺首发+让球站受让）：单场 7 列表仍完整呈现 8 行（Count ≡ 8），但该场自动排除出稳健/次稳 2 串 1 核心胆，且不会同时出现在 2 组串关中。
- **Verification:** 运行 Verification Contract Gate G5。

### U6. OKF 严格校验、实库只读 SQL 回归、日志记账与图谱收尾

- **Goal:** 端到端验证全部修改满足 OKF 规范、SQL 零截断与预期行为，并完成 `wiki/log.md` 记账与 Graphify 同步收尾。
- **Requirements:** R7
- **Dependencies:** U1, U2, U3, U4, U5
- **Files:**
  - `skills/deep-analysis/wiki/log.md`（顶部追加本次升级条目）
  - Graphify 输出（如运行宿主模型 `--update` 增量同步）
- **Approach:**
  1. 在 `skills/deep-analysis/wiki/log.md` 顶部记录本次修复范围、实测验证指标与 H2 清洗结论（不写未来剧透，记录工程变更事实）。
  2. 执行 `validate.py --strict skills/deep-analysis/wiki` 确认 `0 errors, 0 warnings`。
  3. 经 EvoOntology 临时只读任务对 `data/2026-11-25/3073143.db` 与 `data/2026-11-25/3073133.db` 跑新 `Query #3` 与 `Query #5` 冒烟验证并闭合任务（`running_tasks: []`）。
  4. 执行 Verification Contract 全部门禁 G1–G6 与 `git diff --check`；按 `03-巡检与Evo环境.md` 如实处理 Graphify 同步（优先宿主模型官方 `--update` 增量，若跳过则保留 2,111 节点旧图并列明待同步清单）；绝不执行 `git commit/push`。
- **Test Scenarios:**
  - `validate.py --strict` 返回 `0 errors, 0 warnings`；`ontology_workflow_status` 返回 `running_tasks: []`；`git diff --check` 退出码 `0`。
- **Verification:** 运行 Verification Contract Gate G1–G7。

---

## Verification Contract

> 每条门禁均已对照改前磁盘实测基线设计，确保未改前必败（可证伪），改后打印实测输出。

| Gate | 对应单元 | 验证命令 / 断言（改前实测基线 → 改后目标） |
| :--- | :---: | :--- |
| **G1** | U1 | PowerShell 扫描 `skills/deep-analysis/wiki/`（排除 `log.md`）正则 `307\d{4}\|298\d{4}\|299\d{4}\|300\d{4}`：改前实测 **`2` 行命中**（`index.md:67,68`）→ 改后必须 **`0` 行**。 |
| **G2** | U1, U6 | `py -3.13 'C:\Users\home\.gemini\config\plugins\okf\skills\okf-generate\scripts\validate.py' --strict skills\deep-analysis\wiki`：输出 **`0 errors, 0 warnings`**；且 `skills/post-review/references/03-巡检与Evo环境.md` 命中 `严禁写入[^。\n]{0,20}matchId` 计数从 **`0` → `>= 1`**。 |
| **G3** | U2 | `Select-String -Path 'skills\deep-analysis\references\01-看数与物理基准.md'`：① 旧静态表达式 `CASE WHEN 盘口 LIKE '-%' THEN 客水 ELSE 主水 END AS 上盘水` 从 **`2` 处 → `0` 处**；② 新动态标签 `平手\(客低\)` 从 **`0` → `>= 1`**、`raw_prev_aw` 从 **`0` → `>= 1`**；③ `Query #5`/`#6` 常规上限在 `01.md` 与 `SKILL.md` 一致更新为 `110`/`95`。 |
| **G4** | U3, U4 | `Select-String` 检查 `skills\deep-analysis\SKILL.md` 与 `skills\deep-analysis\wiki\playbooks\false-favorite-trap.md`：① `SKILL.md` 命中 `wiki_scan\.matched >= 4` 与 `<= 4`（改前 `0` → 改后 `>=1`）；② `SKILL.md` 命中 `1X2` 去水口径说明与 `同盘热门低水` 退档口径（改前 `0` → 改后 `>=1`）；③ `false-favorite-trap.md` 命中 `全周期` 欧指升热前提与 `持久高位弃守`（改前 `0` → 改后 `>=1`）。 |
| **G5** | U5 | `Select-String -Path 'skills\recommendation\SKILL.md' -Pattern '核心中轴\|前后台方向张力\|重复复用'`：改前 **`0` 处** → 改后 **`>= 2` 处**（且保留 `Count` 全量与 `2 串 1` 既有结构）。 |
| **G6** | U2, U6 | 经 EvoOntology 只读冒烟执行新 `Query #3` / `Query #5`：① `3073143.db` `Query #3` 返回 `7` 行、`truncated=false`、6 家 `最新让球方向='平手(客低)'` 且平博 `47` `最新上盘水=0.90`；② `3073133.db` `Query #3/#5` 均 `status=ok, truncated=false`；③ 闭合后 `ontology_workflow_status` 显示 `running_tasks: []`。 |
| **G7** | U6 | `git diff --check` 退出码 `0`；确认 `data/2026-11-25/cards/*.yaml`、`data/2026-11-25/meta.md`、`skills/post-review/references/04-累计战绩与复盘总表.md` 在本次改动中零修改。 |

---

## Definition of Done

1. U1–U6 全部按序落地，所有改动严格限定在 Scope Boundaries 文件集合内，无历史资产篡改、无 `.db` 改动、无 Git 自动提交。
2. Gate G1–G7 全部实测执行并贴出观察值（全部通过，`0` 项跳过）。
3. `skills/deep-analysis/wiki/log.md` 已记录本次变更，Graphify 同步状态已按实核验并明确回报。
4. 全部规约文件体积保持 `< 46 KB`（单次 `read_file` 零截断）且符合 `AGENTS.md` 硬习惯 H1–H4 与 `.github/CONTRIBUTING.md` 11 条原则。
