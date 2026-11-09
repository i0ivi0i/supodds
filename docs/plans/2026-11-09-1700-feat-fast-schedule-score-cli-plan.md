---
title: Fast Schedule and Score CLI Consolidation - Plan
type: feat
date: 2026-11-09
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Fast Schedule and Score CLI Consolidation - Plan

## Goal Capsule

- **Objective:** 让主人查询当日开售赛程（模式一）或完场比分（模式三）时，在 1 秒内返回结构化结果并顺手同步本地赛程索引，彻底消除大模型在上下文里手拆 `^` 分隔符与跨日逐场爬网页的 20～90 秒延迟。
- **Means:** 基于 Scrapling 官方 `FetcherSession` 在现有唯一适配器 `skills/match-scraper/scripts/ingest_spider.py` 中新增 `--mode schedule` 与 `--mode scores` 两个扁平子模式（KTD1, KTD2）。
- **Authority:** `AGENTS.md` 硬闸门 > 本计划 Product Contract > 既有 Skill 细节。
- **Execution profile:** 3 个极简实施单元（配置登记 $\rightarrow$ `ingest_spider.py` 两个函数扩展 $\rightarrow$ 路由与文档单向指针更新），严禁新建额外 `.py` 脚本或 `tests/` 目录。
- **Stop conditions:** 触碰胜负推演逻辑、改动 27 端点 ETLX 七表入库契约、或未经授权执行 `git commit`。

---

## Product Contract

### Summary

在 `config/datasources.json` 登记球探网历史完场赛果批量流端点 `jc_result`，并在唯一生产采集脚本 `skills/match-scraper/scripts/ingest_spider.py` 中封装 `--mode schedule`（模式一）与 `--mode scores`（模式三）扁平 CLI 入口，实现确定性分隔符解析、0 基月份换算、跨日历史比分单次批量拉取、默认顺手落盘 `meta.md`/`journal.md` 及结构化 JSON 报错回传。

### Problem Frame

此前仅模式二（单场 27 端点进货）拥有确定性 CLI 封装，而模式一（查赛程）和模式三（查完场比分）每次都需要大模型先读多份 `.md` 规范，再调用通用 MCP 请求拉回原始 `^` 分隔文本并在 Token 流中手算 0 基月份与字段下标；更严重的是，`bf_jc.txt` 次日会滚动清空昨晚完场赛事，导致跨日查比分被迫退化为逐场请求 `Analysis/{matchId}.htm`（N 场耗时 30～90 秒）。

### Key Decisions

- **模式一与模式三收口进唯一生产脚本 `ingest_spider.py`** `(session-settled: user-approved — chosen over keeping raw MCP text parsing in LLM context: deterministic parsing eliminates 20-90s token overhead without adding new script files)` — Governs R1, R2, R4, R5.
- **查询赛程与比分时默认顺手更新本地赛程索引** `(session-settled: user-directed — chosen over read-only no-write default: keeps local data/{sales_date}/meta.md always fresh for subsequent deduction without a second fetch)` — Governs R3.

### Requirements

**确定性边界与扁平工具接口**

- R1. `config/datasources.json` 的 `base_urls` 新增 `jc_result: "https://jc.titan007.com/handle/JcResult.aspx"`，作为跨日完场比分与官方彩果批量流的唯一数据源真相（SSOT）。
- R2. `skills/match-scraper/scripts/ingest_spider.py` 新增 `--mode {ingest,schedule,scores}`（默认 `ingest`，保持现有 `--match-id` 调用 100% 向后兼容）：
  - `--mode schedule --sales-date YYYY-MM-DD`：使用 Scrapling `FetcherSession(impersonate="safari184_ios", stealthy_headers=True)` 请求 `bf_jc.txt`，在代码内完成 `$`/`!`/`^` 拆分、0 基月份（`M0 + 1`）换算、按 `rangeDate`（字段 `[20]`）或竞彩编号过滤当日场次与跨日预售场次，并在 stdout 输出紧凑 JSON。
  - `--mode scores --sales-date YYYY-MM-DD [--match-ids id1,id2]`：先查 `bf_jc.txt`，若目标销售日或指定 `matchId` 已被滚动清空，自动单次请求 `JcResult.aspx?d=YYYY-MM-DD` 批量补齐（仅当单场仍缺失时才用同一 `FetcherSession` 请求手机端 `Analysis/{matchId}.htm` 兜底），直接输出符合 `post-review` 契约的 `ScoreRecord` JSON 列表。
- R3. `--mode schedule` 默认顺手原子更新 `data/{sales_date}/meta.md` 与 `data/{sales_date}/journal.md` 的 `## 赛程抓取` 段落（可通过 `--no-write` 显式关闭）；`--mode scores` 若发现本地已有 `data/{sales_date}/meta.md`，顺手将其状态列同步更新为最新完场比分。

**结构化报错回传与轻量级路由**

- R4. 当 `--mode schedule` 或 `--mode scores` 遇到 HTTP 异常、WAF 拦截、空流或参数缺失时，捕获异常并在 stdout 返回统一结构化错误 JSON：`{"ok": false, "mode": "...", "error_code": "...", "message": "...", "retryable": true/false, "suggested_action": "..."}`。
- R5. `AGENTS.md`、`skills/match-scraper/SKILL.md`、`skills/match-scraper/references/score-stream.md` 与 `skills/post-review/references/01-论文与庄家复盘.md` 同步更新为优先调用 `ingest_spider.py --mode schedule|scores` 扁平入口，轻量快查无需预读多份参考册或自动触发重型九步复盘。

### Scope Boundaries

- **Out of scope:** 不修改 `--mode ingest` 的 27 端点 Spider 逻辑、不修改 `data/pipeline.md` ETLX 七表入库、不新建任何额外 `.py` 文件、不在仓库内创建 `tests/` 目录。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **复用 Scrapling 官方 `FetcherSession` + HTTP/1.1 自动降级** `(session-settled: user-approved — chosen over raw urllib/requests or launching headless browsers: follows official D4Vinci/Scrapling session reuse with safari184_ios TLS fingerprint and sub-200ms latency)` — `schedule` 与 `scores` 模式直接复用脚本内现有的 `FetcherSession(impersonate="safari184_ios", stealthy_headers=True, timeout=15)` 配置与 `_session_kwargs`（含 HTTP/2 失败自动切 HTTP/1.1 重试），零浏览器开销。Covers R1, R2, R4.
- KTD2. **解析 `bf_jc.txt` 与 `JcResult.aspx` 的统一状态机** — 两个端点共享 `$` 分段结构（第 0 段联赛字典、第 1 段 `!` 分隔的比赛行，`JcResult.aspx` 额外带第 2 段官方彩果字典）。比赛行按 `^` 切分：`[0]=matchId`、`[1]=kickoff(Y,M0,D,h,m,s)`、`[3]=state`、`[4]=code`、`[5]=leagueId`、`[8]=home(简,繁,短)`、`[10]=away(简,繁,短)`、`[11]=homeScore`、`[12]=awayScore`、`[13]=homeHalf`、`[14]=awayHalf`、`[20]=rangeDate(Y,M0,D,...)`。销售日归属直接由 `[20]`（`rangeDate`）确定，彻底杜绝跨日凌晨场次误算。Covers R2, R3.

---

## Implementation Units

### U1. Register `jc_result` Endpoint in `config/datasources.json`

- **Goal:** 在唯一数据源契约中登记球探按日期批量查询完场比分的官方端点。
- **Requirements:** R1
- **Dependencies:** None
- **Files:** `config/datasources.json`
- **Approach:** 在 `datasources.primary_odds.base_urls` 下新增 `"jc_result": "https://jc.titan007.com/handle/JcResult.aspx"`，并在 `Contract` 加载器中暴露该 URL。
- **Test scenarios:**
  - **Happy path:** 读取 `config/datasources.json` 校验 JSON 语法合法，且 `datasources.primary_odds.base_urls.jc_result` 等于 `"https://jc.titan007.com/handle/JcResult.aspx"`。
- **Verification:** `config/datasources.json` 包含 `jc_result` 键且 `load_contract()` 解析无报错。

### U2. Add `--mode schedule` and `--mode scores` to `skills/match-scraper/scripts/ingest_spider.py`

- **Goal:** 在现有唯一采集脚本内实现毫秒级赛程拉取、顺手落盘 `meta.md`/`journal.md`、跨日完场比分批量获取与结构化报错回传。
- **Requirements:** R2, R3, R4 (KTD1, KTD2)
- **Dependencies:** U1
- **Files:** `skills/match-scraper/scripts/ingest_spider.py`
- **Approach:**
  1. 在 `parser()` 中将 `--match-id` 改为按模式校验（`--mode` 可选 `ingest` | `schedule` | `scores`，默认 `ingest`；当 `--mode ingest` 时要求 `--match-id`），新增可选参数 `--match-ids`（逗号分隔）与 `--no-write`（关闭默认顺手落盘）。
  2. 新增确定性解析函数 `parse_jc_feed(text: str, sales_date: str)`：解析 `$` 三段结构、0 基月份时间转换、状态码映射（`-1 -> completed`, `0 -> not_started`, `1/2/3 -> in_progress`, `-10/-12/-13/-14 -> cancelled`），按 `[20]` `rangeDate` 精确切分 `today_matches` 与 `cross_day_matches`。
  3. 新增 `run_schedule_mode()`：用 `FetcherSession` 拉取 `bf_jc.txt`，默认顺手原子写入/更新 `data/{sales_date}/meta.md`（保留已有的 `[已进货]`/`[已推演]` 数据状态标记）与 `data/{sales_date}/journal.md` 赛程段，打印 JSON 结果。
  4. 新增 `run_scores_mode()`：先拉 `bf_jc.txt`；若目标 `sales_date` 或 `--match-ids` 未全覆盖，用同一 `FetcherSession` 请求 `JcResult.aspx?d={sales_date}` 一次性补齐完场比分与彩果；若仍有缺失单场则请求 `m.titan007.com/analy/Analysis/{matchId}.htm` 兜底；顺手更新 `meta.md` 状态列并输出 `ScoreRecord` 标准 JSON。
- **Execution note:** 修改脚本后直接通过真实 CLI 命令（今日 `2026-11-09` 赛程与昨日 `2026-11-08` 30 场完场比分）做端到端冒烟验证，不在仓库新建 `tests/` 目录。
- **Test scenarios:**
  - **Happy path (schedule):** 运行 `py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode schedule --sales-date 2026-11-09`，在 1 秒内返回 `{"ok": true, "mode": "schedule", "sales_date": "2026-11-09", "count": 0, "cross_day_count": 4, ...}` 且 `data/2026-11-09/meta.md` 格式完整。
  - **Happy path (historical scores):** 运行 `py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode scores --sales-date 2026-11-08`，自动命中 `JcResult.aspx?d=2026-11-08`，在 1 秒内返回 30 场 `status: "completed"` 的 `ScoreRecord`（如 `3000528` 町田泽维亚 `0-0` 广岛三箭，`3013752` 马竞 `1-2` 巴萨）。
  - **Edge case (backward compatibility):** 原有 `--match-id` 参数在不传 `--mode` 时默认走 `ingest` 模式，缺 `--match-id` 时返回结构化错误 JSON `{"ok": false, "error_code": "MISSING_MATCH_ID", ...}`。
- **Verification:** `schedule`、`scores`、以及缺参错误回传三条命令均在 1 秒内输出合法 JSON。

### U3. Update Lightweight Routing and Skill Contracts

- **Goal:** 在顶层路由与采集/复盘规约中接入 `--mode schedule` 和 `--mode scores` 扁平命令，实现轻量快查免读长文档、秒级直出。
- **Requirements:** R5
- **Dependencies:** U2
- **Files:** `AGENTS.md`, `skills/match-scraper/SKILL.md`, `skills/match-scraper/references/score-stream.md`, `skills/post-review/references/01-论文与庄家复盘.md`
- **Approach:**
  1. 更新 `skills/match-scraper/SKILL.md` §2（模式一）与 §2.5（模式三）：将主路径改为直接执行 `py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode schedule|scores --sales-date {YYYY-MM-DD}`，`mcp__scrapling__make_request` 退居为脚本异常时的诊断备用。
  2. 更新 `skills/match-scraper/references/score-stream.md`：写入 `JcResult.aspx?d={YYYY-MM-DD}` 跨日批量流规则与 `--mode scores` 扁平调用说明。
  3. 更新 `AGENTS.md` §2.4 阶段路由表与 `skills/post-review/references/01-论文与庄家复盘.md` 步骤 2：明确区分“轻量查赛程/查比分（直接调 `--mode schedule|scores` 秒回并顺手更新 `meta.md`）”与“全量进货推演 / 九步深度复盘”。
- **Test scenarios:**
  - **Happy path:** 检索 `skills/match-scraper/SKILL.md`、`skills/match-scraper/references/score-stream.md` 与 `AGENTS.md`，确认 `--mode schedule` 与 `--mode scores` 均已写入对应章节，且 `skill-validator check` 无新增结构错误。
- **Verification:** 规约文档与 CLI 行为 100% 对齐，收尾运行 Graphify 增量更新同步图谱。

---

## Verification Contract

| Gate ID | Target files | Exact command | Expected pre-change baseline | Expected post-change output |
| :--- | :--- | :--- | :--- | :--- |
| G1 | `config/datasources.json` | `rg -c '"jc_result":' config/datasources.json` | Exit 1 (`0` matches) | `1` |
| G2 | `skills/match-scraper/scripts/ingest_spider.py` | `py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode schedule --sales-date 2026-11-09` | Exit 2 (`unrecognized arguments: --mode`) | Exit 0, stdout JSON with `"ok": true, "mode": "schedule"` |
| G3 | `skills/match-scraper/scripts/ingest_spider.py` | `py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode scores --sales-date 2026-11-08` | Exit 2 (`unrecognized arguments: --mode`) | Exit 0, stdout JSON with `"ok": true, "mode": "scores", "count": 30` |
| G4 | `skills/match-scraper/SKILL.md`, `skills/match-scraper/references/score-stream.md`, `AGENTS.md` | `rg -c -- '--mode (schedule\|scores)' skills/match-scraper/SKILL.md skills/match-scraper/references/score-stream.md AGENTS.md` | `0` matches across all 3 files | `>= 1` match in each of the 3 files |

---

## Definition of Done

- All 4 verification gates (`G1`–`G4`) pass with real tool output.
- `--mode ingest` (existing 27-endpoint single-match capture) remains 100% backward-compatible.
- No temporary files, no extra `.py` scripts, and no `tests/` directory created in the repository.
- Graphify incremental update (`graphify-out/graph.json`) synced after doc edits, and working tree left uncommitted per `AGENTS.md` §4.4 until user explicitly commands `提交git`.
