---
title: Fix meta.md Header Lookup, SQLite Match-Info Verification, and Skill Contracts - Plan
type: fix
date: 2026-11-18
execution: code
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
---

# Fix meta.md Header Lookup, SQLite Match-Info Verification, and Skill Contracts - Plan

## Goal Capsule

- **Objective：** 使赛程多列变更、EvoOntology 语义浏览参数上限与巴西甲 Polymarket 查询不再阻断推演主链路或把错位赛事信息写入正式 SQLite 数据库。
- **Means：** 用 `data/pipeline.md` 按表头列名定位替代下标盲切并仅在 `--verify-db` 核验 `开球时间` 与文本三列（KTD1），收口唯一真源 `skills/deep-analysis/SKILL.md` 的 `limit: 6`（KTD2），以及在 `skills/recommendation/SKILL.md` 收录巴西甲 `series_id` 与默认 `limit=50` 分页（KTD3）。
- **Authority：** `AGENTS.md` 硬闸门与 `.github/CONTRIBUTING.md` 量化防劣化红线优先于本计划；如涉及未授权数据表结构或赛果逻辑改动须立即停线交权。
- **Execution：** 按 `U1` → `U2` → `U3` 独立执行并在 `U3` 收尾跑只读验库与脱离正式库的 ETLX 沙盒构建回归；完成代码与 Skill 改动后按 `AGENTS.md` 维护规则同步 Graphify 增量图谱，禁止擅自 `commit`/`push`。
- **Stop：** 若修复要求修改 SQLite 七表 Schema、重改历史已验收 `data/2026-11-18/*.db` 文件、或新增独立脚本/状态文件，立即停止并汇报原因。

---

## Product Contract

### Summary

把今早实战暴露的两处 Skill 参数滞后与一处 `meta.md` 列错位穿透故障从根因拆除，不做多层正则堆叠，保持 `data/pipeline.md` 与现行七表存储兼容并在一次原子验证中闭环。

### Problem Frame

在 2026-11-18 巴西甲 4 场实战链路中，系统连续暴露三处确定性工程缺口：

第一，今早定制生成的 9 列表 `meta.md` 在第 3 列插入了 `体彩 ID`，而 `data/pipeline.md` 中的 `match_meta` CTE 按固定下标 `f[1]..f[6]` 读取，导致 4 个正式库内的 `"球队基本情况"` 比赛信息行发生列错位（`联赛` 写入 `2042838`、`主队` 写入 `巴西甲`、`客队` 写入 `科里蒂巴`、`开球时间` 写入 `桑托斯`）。同时 `GATE_FINAL` 与 `skills/match-scraper/scripts/ingest_spider.py` 的 `--verify-db` 仅核验 `COUNT(*) WHERE 数据类型='比赛信息' = 1`，放行了全部错位库直到阶段 2 EvoOntology `ev_m1_probe` 才被 `julianday(开球时间)` 拦截。

第二，`evo-semantic` 官方 Schema 对 `browse_semantics.limit` 硬限 `maximum: 6`，但 `skills/deep-analysis/SKILL.md` 内联 MCP 示例与 `skills/deep-analysis/references/04-Worker可靠性协议.md` 的手抄副本均写为 `limit: 8`，导致派单前须人工在工单额外警示。

第三，`skills/recommendation/SKILL.md` 未收录今天实际开售的巴西甲 `series_id=10359`，且其 §1.2.1 默认分页模板仍写 `GET /events/keyset?series_id={id}&closed=false&limit=100`，触发 Gamma API 返回 `HTTP 406 {"error":"gzip_required"}`。

### Requirements

**EvoOntology 与推荐接口契约**

- R1. `skills/deep-analysis/SKILL.md` 中的 `browse_semantics` 参数示例必须满足 `evo-semantic` MCP `limit <= 6` 硬上限，且 Stage 2 MCP 五工具参数清单只保留该处唯一真源，不再在其他手册重复手抄签名。
- R2. `skills/recommendation/SKILL.md` 联赛缓存清单必须收录巴西甲 `series_id=10359`，且 §1.2.1 的 `/events/keyset` 默认分页模板不得触发未带压缩头的 HTTP 406，并在需要超过 50 条大分页时显式提示 `Accept-Encoding: gzip`。

**ETLX 入库与 SQLite 确定性核验**

- R3. `data/pipeline.md` 装配 `match_meta` 时必须依据 `meta.md` Markdown 表头列名匹配 `场次编号`、`比赛 ID`、`联赛`、`主队`、`客队`、`开球时间`（不依赖固定列位置 `f[1]..f[6]`），使额外人类展示列（如 `体彩 ID`）不再引发列错位。
- R4. 当 `meta.md` 缺失上述任一必需表头或列名被改写时，`match_meta` 不得静音错位落库，必须零行退出并由既有 `team_info_types` 门禁在入库阶段立即阻断。
- R5. `skills/match-scraper/scripts/ingest_spider.py` 的 `--verify-db`（`_verify_sqlite_invariants`）必须在确认 `比赛信息` 行数为 1 的同时，确定性核验该行的 `开球时间` 合法匹配 `YYYY-MM-DD HH:MM` 且 `联赛`、`主队`、`客队` 非空且非纯数字，违者退出码 `1` 并列出具体失败项名称。
- R6. 改动必须严格向后兼容既有仓库外 20 端点 JSONL 与现有七表 SQLite 结构，不得改变 `--verify-db` 命令行参数签名，也不得篡改已过验的 `data/2026-11-18/*.db` 原件内容与 SHA-256 指纹。

### Key Decisions

- **消除手工副本而非双处同步** — 删去 `04-Worker可靠性协议.md` 的 5 条 MCP 签名副本并改回引用 `SKILL.md`，遵循单一真源原则。*Governs R1.*
- **以表头解析拆根而非多层正则补丁** — 用列名寻址从根源消灭 `meta.md` 移位并仅在 `--verify-db` 兜底校时，避免在 `pipeline.md` 两张 `DATA_QUALITY` 门禁复制同类日期正则。*Governs R3, R4, R5.*
- **降分页上限规避强制 gzip** — 默认 keyset 查询使用 `limit=50` 并补记 gzip 触发条件，兼顾免依赖与高分页兼容性。*Governs R2.*

### Scope Boundaries

- **明确不做（Considered and Not Built）：**
  - 不在 `data/pipeline.md` 的 `FinalSevenTables` 与 `FinalSingleFileRows` 追加与 `--verify-db` 重复的多套正则/日期格式门禁（理由：依据 KTD1，`--verify-db` 是唯一确定的发布前 SQLite 强验闸门，重复抄写正则只会制造两套口径；除非未来移除 `--verify-db` 才需回补）。
  - 不修改 `ingest_spider.py` 的 `_write_schedule_files` 8 列输出结构，也不新增独立 JSON 元数据文件或第二套调度状态表（理由：既有 JSONL 免重抓复装流程依赖无额外伴生文件的简洁链路）。
  - 不顺手修改 `data/2026-11-18/*.db`、`cards/*.yaml` 或历史 `data/*/` 目录数据。
- **Deferred to Follow-Up Work：**
  - `skills/match-scraper/scripts/ingest_spider.py` 中 `run_scores_mode`、` _update_meta_scores` 与 `_existing_data_status_map` 仍有 `cells[1]` 假设（目前 `_write_schedule_files` 保证第 2 列为 `比赛 ID`），列为后续顺手按 `"比赛 ID"` 列名统一的独立小改项，不纳入本次修复范围。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **在 `data/pipeline.md` 的 `match_meta` 使用 DuckDB 表头列名定位（`list_position`），并将时间/三列实校集中在 `_verify_sqlite_invariants`** `(session-settled: user-approved — chosen over keeping positional f[1..6] slicing with three layers of regex guards across pipeline.md GATE_FINAL and verify-db: header-name lookup prevents column shift at the source without duplicating validation rules)`。
  - **Rationale:** `match_meta` 对 `meta.md` 每行先去除 CR 与首尾空白并按 `|` 切分，再通过命中包含全套必需列名的表头行解析各字段位置索引，经 `CROSS JOIN` 绑定目标 `match_id` 行。若 `meta.md` 多出额外列（如 9 列表插入 `体彩 ID`），字段仍精确命中目标列；若必需表头缺失，`hdr` 为空使 `match_meta` 输出 0 行，现有 `team_info_types` 规则立即拦截，零新增 SQL 门禁代码。下游 `ingest_spider.py` 的 `_verify_sqlite_invariants` 仅需读取单条 `比赛信息` 行并调用 `datetime.strptime(..., "%Y-%m-%d %H:%M")` 与非空非纯数字检查即可锁定终库底线。
- KTD2. **`skills/deep-analysis/SKILL.md` 作为 5 个 MCP 工具签名的唯一真源并修正 `"limit": 6`** `(session-settled: user-approved — chosen over editing limit=8 to 6 in both SKILL.md and 04-Worker可靠性协议.md: removing the duplicate block eliminates future schema drift while keeping Worker protocol minimal)`。
  - **Rationale:** `04-Worker可靠性协议.md` 第 16 行已要求仅通读 `skills/deep-analysis/SKILL.md`，删除第 17–22 行重复清单并改为引用 `skills/deep-analysis/SKILL.md §2.1`（保留单场合并调用偏好说明）可永久消除两处参数不一致。
- KTD3. **`skills/recommendation/SKILL.md` §1.2 收录 `巴西甲(bra)=10359` 并将默认 keyset 分页设为 `limit=50`** `(session-settled: user-approved — chosen over forcing a complex gzip wrapper across callers for default 100-item pulls: Gamma API only mandates Accept-Encoding: gzip when limit exceeds 50, while page size 50 already covers typical single-league active fixtures cleanly)`。
  - **Rationale:** 同时在 §1.2.1 一句话注明需要 `limit > 50` 或全量快速拉取时应携带 `Accept-Encoding: gzip`（如 `curl --compressed`），兼顾默认无依赖可执行性与大联赛扩页兜底。

### High-Level Technical Design

```mermaid
flowchart TB
  A["data/YYYY-MM-DD/meta.md (8列标准或9列定制)"] --> B{"match_meta 按表头列名定位<br/>场次编号 / 比赛 ID / 联赛 / 主队 / 客队 / 开球时间"}
  B -->|"缺必需表头 -> 0行"| C["既有 team_info_types 门禁阻断"]
  B -->|"精确对齐取值"| D["写入 data/.build/build.db 球队基本情况"]
  D --> E{"ingest_spider.py --verify-db<br/>校验 比赛信息 行"}
  E -->|"开球时间无效 或 三列空/纯数字"| F["退出码 1: failed_checks 记录原因"]
  E -->|"全部合法且 0 违规"| G["通过验库并交付进入 Stage 2 M1 探针"]
```

### Deferred Implementation Notes

- DuckDB `list_position(cols, '列名')` 与 `list_transform(cols, x -> trim(x))` 在本机已核实的 `etlx` Linking 版 `1.200.10-linking`（含同目录 `duckdb.dll`）中的 exact SQL 语法细节（含无匹配行或 `\r` 处理时的空安全行为）留待 `U3` 执行阶段通过沙盒构建直接验证微调，不在计划文本预写硬编码脚本。

---

## Implementation Units

### U1. Repair EvoOntology MCP Limit and Deduplicate Worker Protocol

**Goal:** 将 `browse_semantics` 参数上限修正为 `6`，并清理 `04-Worker可靠性协议.md` 中重复手抄的 MCP 签名清单。

**Requirements:** R1

**Dependencies:** None

**Files:**
- `skills/deep-analysis/SKILL.md`
- `skills/deep-analysis/references/04-Worker可靠性协议.md`

**Approach:**
1. 在 `skills/deep-analysis/SKILL.md` 内联 MCP 签名清单第 1 项把 `"limit": 8` 修改为 `"limit": 6`，保持其余 4 项工具签名与 `ontology_v9` 批次规则原样不变。
2. 删除 `skills/deep-analysis/references/04-Worker可靠性协议.md` 中重复枚举的 5 条 MCP 调用签名，改以单句指向 `skills/deep-analysis/SKILL.md` 对应章节，同时保留主会话派单时应强调 `resolve` 3 批并发与 `graphify` 单场尽量合并调用的调度说明。

**Patterns to follow:** `AGENTS.md` 硬习惯 H3（唯一真源指针替代手抄副本）

**Test expectation:** none -- pure Markdown skill instruction and single-source pointer cleanup; verified directly by the ripgrep predicates in Verification Contract.

**Verification:** `skills/deep-analysis/` 目录下不再出现 `"limit": 8` 或 `limit: 8`，`SKILL.md` 出现 `"limit": 6`，且 `04-Worker可靠性协议.md` 不再保留 `evo-semantic.browse_semantics(` 副本。

### U2. Add Brasileirao Series ID and Default Page-Size Guard in Polymarket Lookup

**Goal:** 在推荐工位手册补全巴西甲缓存并消除默认分页触发的 Gamma API HTTP 406 报错。

**Requirements:** R2

**Dependencies:** None

**Files:**
- `skills/recommendation/SKILL.md`

**Approach:**
1. 在 `skills/recommendation/SKILL.md` §1.2 第 2 项联赛缓存表中按既定格式 `中文名(abbr)=series_id` 增补 `巴西甲(bra)=10359`。
2. 在 §1.2 第 1 项把默认游标分页查询示例中的 `limit=100` 调整为 `limit=50`，并补充说明当请求 `limit > 50` 时 Gamma API 强制要求 `Accept-Encoding: gzip` 请求头（如 `curl --compressed`）且响应体增大时需放宽 JSON 解析上限。

**Patterns to follow:** `skills/recommendation/SKILL.md` 既有联赛缓存键值对格式

**Test expectation:** none -- instruction-only API lookup contract update; verified via ripgrep predicates matching new `10359` and `limit=50` tokens and removing `limit=100`.

**Verification:** `skills/recommendation/SKILL.md` 包含 `巴西甲(bra)=10359`、`limit=50` 及 gzip 说明，且不再包含 `limit=100`。

### U3. Switch ETLX match_meta to Header-Name Lookup and Validate Match Info in verify-db

**Goal:** 让 ETLX `match_meta` 对 `meta.md` 列顺序/加列完全免疫，并在 `--verify-db` 增加不可伪造的 `比赛信息` 字段完整性校验。

**Requirements:** R3, R4, R5, R6

**Dependencies:** None

**Files:**
- `data/pipeline.md`
- `skills/match-scraper/scripts/ingest_spider.py`

**Approach:**
1. 重写 `data/pipeline.md` 的 `match_meta` CTE：从读取 `data/{YYYY-MM-DD}/meta.md` 文本行起先剥离 `\r` 与首尾 `|` 并清洗每个单元格前后空白；在单独的表头识别 CTE 中定位同时包含 `场次编号`、`比赛 ID`、`联赛`、`主队`、`客队`、`开球时间` 六个规范列名的首行（仅取 1 行），再用 `list_position` 按列名分别提取 6 个字段（`trim(f[idx])`），并与 `endpoint_payload` 的 `match_id` 匹配；绝不触碰下文 `ah`/`ou` 表各自数组索引。
2. 保留 `data/pipeline.md` 现有 `FinalSevenTables` 与 `FinalSingleFileRows` 原样不变，依靠 `match_meta` 无有效表头返回 0 行触发既有 `team_info_types` 阻断门禁。
3. 在 `skills/match-scraper/scripts/ingest_spider.py` 的 `_verify_sqlite_invariants` 中紧接 `info_cnt != 1 or bad_types != 0` 检查之后，当 `info_cnt == 1` 时单条读取 `"球队基本情况"` 中 `数据类型='比赛信息'` 行的 `联赛`、`主队`、`客队`、`开球时间`（与现有只读 SQLite 连接同作用域）：分别检查前三列 `strip()` 非空且 `not value.isdigit()`，并用 `datetime.strptime(kickoff, "%Y-%m-%d %H:%M")` 校验 `开球时间`（可同时核 `销售日` 为 `%Y-%m-%d`），任意失败写入 `failed` 列表（例如 `team_info_meta_invalid:...`）触发非零返回码，不改变 `--verify-db` 入参与成功 JSON 结构。

**Patterns to follow:** `skills/match-scraper/scripts/ingest_spider.py` 中 `_existing_data_status_map` 的表头列名查找习惯及现有 `failed.append(...)` 错误命名风格

**Execution note:** 先不触碰原正式库；若构造回归对比测试，必须在系统临时目录拷贝一份 `meta.md` 与 `2910968.db` 副本及临时 `data/.build/` 验证，测完即清理临时副本并断言 `data/2026-11-18/*.db` SHA-256 零变动。

**Test scenarios:**
- **Happy path（8 列标准赛程装配）：** 使用当前标准 8 列 `data/2026-11-18/meta.md` 与现成 JSONL 在隔离工作库运行 `etlx-windows-linking-amd64.exe`（`1.200.10-linking` + sibling `duckdb.dll`），生成的 `"球队基本情况"` 比赛信息行精确对齐 `2910968 | 巴西甲 | 科里蒂巴 | 桑托斯 | 2026-11-19 06:30 | 周三001 | 2026-11-18`，且 `--verify-db` 返回 `ok=true, violations=0`。
- **Edge case（9 列加列防错位）：** 复制临时项目沙盒并在 `meta.md` 插入 `体彩 ID` 列形成 9 列表后对同一 JSONL 运行 ETLX，`match_meta` 按表头列名跳过 `体彩 ID`，装配出的 `联赛/主队/客队/开球时间` 仍 100% 准确无移位。
- **Error path 1（缺失或改坏表头阻断）：** 临时 `meta.md` 把 `比赛 ID` 改名为 `球探ID` 时，`match_meta` 返回 0 行，`GATE_FINAL` 的 `FinalSevenTables`/`FinalSingleFileRows` 输出 `violations > 0`（`team_info_types` 失败）且 `--verify-db` 返回 exit 1（`team_info_types:info=0,bad=0`）。
- **Error path 2（错位库复现拦截）：** 复制 `2910968.db` 副本并将其 `比赛信息` 行改为今早错位现场（`联赛='2042838'`, `开球时间='桑托斯'`），运行 `--verify-db` 必须退出码 `1`、`ok=false` 且 `failed_checks` 显式列出无效 `联赛` 与无效 `开球时间`。
- **Regression & immutability check：** 对全部 4 个既有正式库 `data/2026-11-18/{2910967,2910968,2910970,2910971}.db` 执行只读 `--verify-db` 均返回 exit `0`（`ok=true, violations=0`），且文件 SHA-256 与修改前完全一致。

**Verification:** `data/pipeline.md` 的 `match_meta` 已无 `trim(f[1..6])` 并使用 6 处 `list_position`；`ingest_spider.py` 的 `_verify_sqlite_invariants` 包含 `%Y-%m-%d %H:%M` 与文本三列非空非纯数字校验；4 个既有 `.db` 全过 `--verify-db` 且错位副本被 exit 1 拦下。

---

## Verification Contract

| Check ID | Target | Pre-Change Baseline (Observed) | Post-Change Acceptance Predicate & Expected Result | Unit |
| :--- | :--- | :--- | :--- | :--- |
| V1 | `skills/deep-analysis/SKILL.md` 与 `skills/deep-analysis/references/04-Worker可靠性协议.md` | `rg -n -e '\"limit\": 8' -e 'limit: 8' skills/deep-analysis/SKILL.md skills/deep-analysis/references/04-Worker可靠性协议.md` 返回 2 处匹配（line 37 与 line 18）；`rg -n 'evo-semantic\.browse_semantics\(' skills/deep-analysis/references/04-Worker可靠性协议.md` 返回 1 处匹配 | 同两条限定文件范围的 `rg` 均返回 exit `1`（0 匹配）；且 `rg -n '\"limit\": 6' skills/deep-analysis/SKILL.md` 返回 1 处匹配 | U1 |
| V2 | `skills/recommendation/SKILL.md` | `rg -n -e '10359' -e 'limit=50' skills/recommendation/SKILL.md` 返回 exit `1`（0 匹配）；`rg -n 'limit=100' skills/recommendation/SKILL.md` 返回 1 处匹配（line 40） | `rg -n 'limit=100' skills/recommendation/SKILL.md` 返回 exit `1`（0 匹配）；`rg -n -e '10359' -e 'limit=50' skills/recommendation/SKILL.md` 命中 `巴西甲(bra)=10359` 与 `limit=50` | U2 |
| V3 | `data/pipeline.md` (`match_meta`) | `rg -n 'list_position' data/pipeline.md` 返回 0 匹配；line `247-253` 存在 6 处 `trim(f[1..6])` | `data/pipeline.md` 的 `match_meta` CTE 区间出现 6 次 `list_position(`，且同区间不再出现固定数字下标 `trim(f[数字])`（`ah`/`ou` 表下方既有数组下标不受影响） | U3 |
| V4 | `skills/match-scraper/scripts/ingest_spider.py` | 现有 `--verify-db data/2026-11-18/2910968.db --match-id 2910968` 返回 `ok=true, violations=0`；`_verify_sqlite_invariants` 内无 `%Y-%m-%d %H:%M` 检查 | 4 个现有正式库重跑 `--verify-db` 均返回 exit `0, violations=0`；错位测试副本返回 exit `1, ok=false`；ETLX `1.200.10-linking` 8 列/9 列沙盒构库测试均对齐无移位且坏表头被阻断 | U3 |

---

## Definition of Done

1. `U1`–`U3` 全部完成，`Verification Contract` 中的 `V1`–`V4` 全部执行并通过实测输出核验。
2. 4 份已封存库 `data/2026-11-18/{2910967,2910968,2910970,2910971}.db` 与对应 `cards/*.yaml`、`journal.md`、`meta.md` 保持原封不动，沙盒测试产物与 `data/.build/` 已清理无残留。
3. 未新增任何临时脚本（`.py/.ps1/.js/.bat/.sh`）、`.txt` 中转文件或第二套配置状态文件。
4. 按 `AGENTS.md §8` 规则针对本次修改过的 `skills/` 与 `data/pipeline.md` 执行 Graphify 增量图谱同步（不创建 Git 分支、不执行 `git commit`/`git push`）。
