---
title: "足球系统 .md 与 skill 官方对齐修复 - Plan"
type: "docs"
date: "2026-11-06"
deepened: "2026-11-06"
artifact_contract: "ce-unified-plan/v1"
product_contract_source: "ce-plan-bootstrap"
execution: "knowledge-work"
---

## Goal Capsule

- Objective: 每场赛前推演都能用官方轨迹证明「七表全查、block 约束已读、结论写满、机构不串位」；同一事实在 `deep-analysis`、`recommendation`、`post-review` 之间只保留一个 owner。
- Means: 先修 `deep-analysis` 的读合同与 `recommendation` 的交付合同，再修 `post-review` 的计数与名册引用；每条新规则标 `official|paper|project_heuristic`；本体规则不动，等 2026-11-10 官方 Evolve 门禁（KTD7）。
- Authority Hierarchy:
  1. `AGENTS.md` 硬闸门与阶段链
  2. EvoOntology 官方 `USAGE.md`、`ontology-interaction-protocol.md`、`evolve-ontology`
  3. 论文原文与 `docs/论文/README.md` 的适用边界
  4. 各 skill 的 owner 合同
  5. 本计划
- Stop Conditions: 改 EvoOntology 源码、写临时脚本、改 `.db` 或抓取代码、在 `AGENTS.md` 堆操作细节、在 2026-11-10 前启动 Evolve、把胜负/平局/伤停规则写进本体、把 `project_heuristic` 写成论文结论、写队名/场次、用单阈值判生死、无轨迹证据宣称七表齐全 → 停线。
- Execution Profile: 纯文字修订 + 一处宿主 MCP 配置；论文只读；不抓取、不推演、不跑比赛。

---

## Product Contract

### Summary

002/008 的 `.db` 抓取正确；错在 Evo「读取输出被截断」与「读合同/交付合同太薄」；010–013 是七表门禁没有真正执行；全仓还有 17/18、20/21、22/23、`semantic_calls >= 1` 四组计数漂移。本计划用官方 `resolve` 返回的 constraints 做覆盖账本，用 `final_answer` 做结论载体，用 `data_ref` 做交付凭证；用论文解释规则背后的机制与边界；用 `project_heuristic` 标出无法论文化的雷达阈值。官方方法、论文、项目启发式三层不得互相冒充；本体规则不动，等官方 Evolve。

### Problem Frame

| 失败面 | 证据 | 后果 |
| :--- | :--- | :--- |
| 读路径误读 | 上一轮把 `browse_semantics(kind="constraint")` 当强制前置；官方 Manifest 明确 `browse` 只用于发现，`resolve` 才返回 constraints | 约束被埋在 26K–31K 字符的 resolve 回执里，且回执 `result_truncated: true`，模型只看到 2K 预览，没有被当成清单消费 |
| 结论合同太薄 | 002 的 `final_answer` 只有 55 字「七表齐全」，没有 7 列结论、没有 evidence ID | 官方轨迹无法用于 Evolve 诊断，交付也无法证明结论来源 |
| 七表门禁空转 | 010 为 5/7；011/012/013 为 4/7；012 无变盘流水却写「平博 1.65 暴跌至 1.30、亚盘从半一狂飙至球半/两球」 | 002/008 原任务的 `ev_sql_05/06/07` 已有 `truncated: true`，final_answer 仍写零截断；技能写了 `events >= 7`，但门禁只数字数不验 truncated，门禁只是文字，不是凭证 |
| 机构串位 | 008 卷宗写「澳彩 1.39、竞彩 1.33」；数据库实际为澳彩 1.33、皇冠 1.39、体彩 1.24 | 违反「机构不得互换」；读者无法复核 |
| 伤停单边 | 002 只写霍芬海姆 8 人，漏水晶宫 3 人（含两名中卫）；012 机械套「伤停不背锅」，勒沃库森 10 人伤停仍追让胜 | 伤停审计不完整，反向博弈变成单向叙事 |
| 计数漂移 | `17 条` 3 处 vs 本体 18 条；`20 个核心 Terms` 1 处 vs 本体 21 条；`22 家` 22 处 vs `23 家` 7 处；`semantic_calls >= 1` 1 处 vs `>= 7` 4 处；`workspace=".evoontology"` 4 处 vs `CURRENT_WORKSPACE` 2 处 | 同一事实多处手抄，规则随文件漂移 |
| 规则来源混淆 | U4 的 `≥3.80`、`≥8`、`1.20–1.35` 是项目启发式，但计划没有标来源；读者会把它当成论文结论 | 过拟合/刻舟求剑；换一场就失效 |

### Root-Cause Verdict

| 假设 | 裁决 | 证据 |
| :--- | :--- | :--- |
| 数据获取错误 | **部分：抓取正确，Evo 读取被截断** | 002 原任务 `task_695bd7fb...` 19 events / 11 SQL，`ev_sql_05_1x2_moves`、`ev_sql_06_ah_moves`、`ev_sql_07_ou_moves` 均 `truncated: true`；008 原任务 `task_4d8a7566...` 13 events / 8 SQL，`ev_sql_05/06/07` 均 `truncated: true`；两条 final_answer 仍写“七表零截断/齐全”。010–013 是任务没执行。详见 § Evidence Correction。 |
| 看漏/看错 | **是** | 002 漏主队伤停、客水用单家；008 机构串位；012 无变盘流水却写变盘故事 |
| 体彩掺入模型 | **否，但叙述误标** | 002/008 去水只用平博；008 文字把澳彩 1.33 写成「竞彩 1.33」；体彩 1.24 未进模型 |
| 新版丢旧版智慧 | **部分** | 主客伤停、高平真空、豪门低赔穿仓三项；「浅盘大球」边界仍在 `01`，但被越界用于半球 |
| 论文缺位 | **是（部分）** | 官方方法解决「怎么读/怎么留痕」，但没有解释「为什么这些规则成立、边界在哪」；U4 的阈值没有论文锚定 |
| 共同根因 | **工具输出截断 + 读合同太薄 + 逆向机位被降级** | 技能只要求「七表齐全」，没有要求读 constraints、写 final_answer、做 CID 对齐；旧版 4 个逆向机位在新版只剩 2 个（启发式，不是论文结论） |

### Evidence Correction（2026-11-06 11:xx 实测）

上一版把 `task_4acf...`（002 review）与 `task_b426...`（008 review）当作原任务，误判“7/7 零截断”。实际原任务是：

| 任务 | 轨迹 | events | SQL events | `truncated: true` | final_answer |
| :--- | :--- | ---: | ---: | :--- | :--- |
| 002 | `task_695bd7fb81f342aa8e4d699626cf74d9` | 19 | 11 | `ev_sql_05_1x2_moves`、`ev_sql_06_ah_moves`、`ev_sql_07_ou_moves` | “七表齐全无截断，实到 21/21 FULL” —— 与轨迹不符 |
| 008 | `task_4d8a7566958343e88a6d745ecebfa801` | 13 | 8 | `ev_sql_05`、`ev_sql_06`、`ev_sql_07` | 卡面结论；未声明 3 条 SQL 截断 |
| 002 review | `task_4acf20378ebd421097f4d31afe61dfb7` | 6 | 4 | `ev_sql_06_ah_moves`、`ev_sql_07_ou_moves` | 复盘取证；仍非 7/7 |
| 008 review | `task_b426f3bbcb27491cb2206c5a915f4b35` | 6 | 5 | `ev_sql_06_ah_moves`、`ev_sql_07_ou_moves`、`ev_sql_05_1x2_moves_pin_sport` | 复盘取证；仍非 7/7 |

同时，002 原任务的 8 个 `resolve_semantics` 回执、008 原任务的 5 个回执全部 `result_truncated: true`；模型只看到约 2K 字符预览。约束没有在预览里被完整消费，是“读合同”失效的直接证据。

**修正后的裁决**：抓取层（`match-scraper` 的 21 家欧指、7 表）正确；Evo 读取层与结论层有错。修复必须同时覆盖：

1. `resolve` 回执 `truncated: true` → 不得把预览当全量；用 `browse_semantics(kind="constraint", limit<=6)` 分页读全 block 约束，`constraints_source="browse_semantics"`。
2. SQL `truncated: true` → 按时间切片或聚合重跑，直到每个切片 `truncated=false`；`data_ref.truncated_events` 必须为空；禁止用 `LIMIT` 平铺截断。
3. `final_answer` 必须写 `truncated_events` 与 `constraints_source`；下游按这两个字段验签，不再只看 `events >= 7`。

### Requirements

**读路径与证据**

- R1. 所有技能只按 `start → browse(可选) → resolve → execute → finish` 执行；不得增加「constraint-first browse」作为官方步骤。
- R2. `resolve` 返回后先读 `constraints` 数组；若回执 `result_truncated: true`，不得把预览当全量，必须用 `browse_semantics(kind="constraint", limit<=6)` 分页读全；`data_ref.constraints_checked` 必须列出本体全部 `severity=block` 约束 ID，`constraints_failed` 必须为空，`constraints_source` 为 `resolve` 或 `browse_semantics`；若 `result_truncated: true` 则为 `browse_semantics`；缺一停线。
- R3. 七表证据必须落到轨迹：`events >= 7`、每个切片 `truncated == false`、无平铺 `LIMIT`；若任一 SQL 返回 `truncated: true`，必须按时间切片或聚合重跑，`data_ref.truncated_events` 必须为空；`data_ref.seven_tables_zero_truncation` 必须有轨迹凭证，不得只写布尔值。
- R4. `finish_ontology_task.final_answer` 必须含 7 列结论、OO-EPC 三点概率、AH/OU 结论、每张表的 `event_id`；禁止 55 字 stub。

**机构与规则**

- R5. 所有引用数字必须带 `机构编号`（CID）+ 列名；3 家以上必须按 `机构编号` 对齐；禁止 display-name-only 或整体错位。
- R6. W4 必须主客伤停同屏并列（人数、位置、核心度）；缺一边不合格。`Anti-Injury-Bait` 必须有物理边界：伤停 ≥8 人且攻击群全灭时触发下盘复核，不得机械套「伤停不背锅」。`≥8` 是 `project_heuristic` 雷达，不是论文阈值；论文只支持「伤停是滞后公开信息 + 做市商可利用偏见」（Macri 2025；Levitt 2004）。
- R7. `浅盘大球分流` 只限平手/平半；半球及以上禁用。平局真空拆成两个子模：`02` 拥有「顶高 ≥3.80」子模，`01` ③ 拥有「终平 ≤3.10」子模；`03` W3 只引用，不复制。豪门低赔（1.20–1.35，仅尖锐做市商；体彩 1.24 只作对照，不得触发）必须作为复核触发，不得直接当确认。`≥3.80`、`≤3.10` 与 `1.20–1.35` 是 `project_heuristic` 雷达，不是论文结论；论文只支持「高赔筹码真空/低赔偏见/平局概率/去泡沫」的机制（Levitt 2004；Dimitriadis 2021；Hegarty & Whelan 2023）；触发后仍须三端复核，不得单阈值定生死。

**SSOT 与门禁**

- R8. 禁止在 skill 里硬编码会漂移的计数（17/18、20/21、22/23、7/8 批）；改为引用 `validate_semantics` 输出或 constraint IDs。名册拆成 `roster_target`、`resolved_count`、`euro_coverage` 三个字段。
- R9. 官方 Evolve 在 2026-11-10 13:49 前不得启动；之后按 43 条轨迹、70/30 切分、一个 Candidate、盲评执行。现在只做官方兼容修复。
- R10. 每个规则只有一个 owner：`post-review` = Evo 环境/身份探针；`deep-analysis` = 读合同/推演/`data_ref`；`recommendation` = 交付/轨迹验签；`match-scraper` = 数据/名册来源。不得跨工位复制 SQL、名单、计数。
- R11. 每条新规则必须标 `source_type`：`official`（官方文档/约束）、`paper`（`docs/论文/<file>.calibrated.md` 页码 + 短句）、`project_heuristic`（项目雷达）。`project_heuristic` 必须写「雷达，不是判据」与 `待验证 (0/5)`；无来源不写。
- R12. 论文只作透镜，不作新门禁；不得把论文一句话变成一票否决，不得用论文名代替三端裁决；论文的「不适用边界」必须同屏写清。
- R13. 反过拟合：新假设只进 `MEMORY.md` 待验证表，5 场样本外 ≥70% 才转正（Wilkens 2026；`01` §1.5），21 天无触发日落（Giacomini 2006；`docs/论文/README.md`）；技能文字不得写队名、场次编号或偶发比分；不得因单场改永久规则。

### Success Criteria

- `17 条` 全仓 0；`20 个核心 Terms` 全仓 0；`semantic_calls >= 1` 全仓 0；`semantic_calls >= 7` 不再作为硬门；`workspace=".evoontology"` 全仓 0。
- `constraints_checked` 在 `deep-analysis` 的 `03` 与 `recommendation` 的交付门中各出现至少一次，且 002/008/012 复演均为 18/18。
- 002/008/012 复演：`events` 7/7、`final_answer` 含 7 列与 CID 引用；008 的澳彩/皇冠/体彩不再串位；012 不再写无流水的变盘故事。
- 009/011 复演：新规则不翻转已命中的首选。
- U4 每条新规则有 `source_type`；`paper` 条目有 `docs/论文/<file>.calibrated.md` 页码 + 短句；`project_heuristic` 条目标「雷达，不是判据」与 `待验证 (0/5)`；无来源规则 0。
- 新增/修改的 skill 文字无队名、无场次编号、无「必出/必死/一票否决」的单阈值判决；`MEMORY.md` 无重复待验证条目。
- `AGENTS.md` 十道闸门与阶段链一字未改；`git status --short` 只有计划与已改 `.md`；未 commit。

### Scope Boundaries

- **In Scope:** `skills/deep-analysis/SKILL.md`、`skills/deep-analysis/references/01-看数与物理基准.md`、`skills/deep-analysis/references/02-三盘定价.md`、`skills/deep-analysis/references/03-裁决与交接.md`、`skills/recommendation/SKILL.md`、`skills/post-review/SKILL.md`、`skills/post-review/references/03-巡检与Evo环境.md`、`skills/match-scraper` 仅名册指针、`docs/plans/`、`MEMORY.md` 的 `## 待验证`（只更新/查重）、宿主 `config.yaml` 的 `--store`（U1，需批准）。
- **Deferred to Follow-Up Work:** `ontology_v4` Candidate（2026-11-10 后）；per-match workspace/container（11-05 计划 KTD4 已否决，理由是把 `state.json` 与轨迹切成 13 份，演化门槛永远到不了）；把 `data_source` 改为任务级参数。
- **Outside this product's identity:** 改 EvoOntology 源码；改 `.db`；改抓取代码；改 `docs/论文/` 原文或索引；引用 `docs/论文/README.md` 之外的论文；在 `AGENTS.md` 增加操作细节；Git commit。

### Dependencies

- 11-05 身份门已落地：`skills/post-review/references/03-巡检与Evo环境.md` 已含 `current.db-wal` / `current.db-shm` 清理与三字段身份断言。执行前用 `rg -n "current.db-wal|主队"` 确认。
- 宿主 MCP `--store` 修改需要主人批准；未批则记录 `manifest_unavailable`，按 U2 的 resolve 回退继续。
- 官方 Evolve 门禁：2026-11-10 13:49（北京时间）之后。
- 论文原文与索引已存在：`docs/论文/README.md` 的 19 篇；引用前核对同名 `*.calibrated.md` 的 `## Page NN`。

---

## Planning Contract

### Key Technical Decisions

- KTD1. **官方读序是 `resolve` 返回 constraints，不是 browse-first。** 官方 Manifest 说 `browse_semantics` 只用于发现，`resolve_semantics` 才返回 tables、columns、constraints、evidence；因此技能先读 resolve 的 `constraints`，再读 mappings。`(session-settled: user-directed — chosen over my constraint-first browse: official manifest says browse only for discovery, resolve returns constraints.)`
- KTD2. **覆盖账本用 constraint IDs，不用批次数。** `semantic_calls >= 7/8` 是代理指标，会误伤合法的复演任务，也会放过做了 8 次空调用却没有覆盖约束的任务；真正的合同是 `constraints_checked` 全量 + `events` 7/7。
- KTD3. **计数是投影，不是真相。** 17/18、20/21、22/23 的冲突不在 skill 里“改成一个更对的数字”，而是改成引用 `constraints.json` / `terms.json` / `validate_semantics` 的唯一 owner。
- KTD4. **`final_answer` 是官方证据载体。** 官方 `finish_ontology_task` 接受任意 `final_answer`，但轨迹诊断需要结论；因此技能要求结构化 final_answer，不在 runtime 里新增覆盖硬门。
- KTD5. **平局/伤停/豪门规则留在 `deep-analysis`，不进本体。** Eye & Camera Invariant 禁止把胜负预测与盘口战法写进 `.evoontology`；这些规则先做 5 场重点复演（11 场全批作背景），再决定是否采纳；历史回归不计入 5 场样本外。
- KTD6. **`data_ref` 是交付合同。** `deep-analysis` 写 `constraints_checked`、`constraints_total`、`constraints_failed`、`events_count`、`semantic_calls_count`；`recommendation` 只读这些字段，不刺探私有 SQL；`post-review` 独立核验轨迹。
- KTD7. **2026-11-10 前不改本体。** 官方 Evolve 的 7 天/30 轨迹门禁未到；现在只做官方兼容修复，不预写 `constraint_match_identity_anchor` 或 `constraint_final_answer_coverage`。
- KTD8. **`AGENTS.md` 不改。** 十道闸门与阶段链保持短而稳；操作细节全部下沉到 skill reference，避免脑文件膨胀。
- KTD9. **官方方法、论文、项目启发式三层分工。** 官方方法负责「怎么读、怎么留痕、怎么进化」；论文负责「机制为什么成立、边界在哪」；`project_heuristic` 负责「本项目的雷达阈值」。三者不得互相冒充；论文不是新门禁（`docs/论文/README.md`：不能把论文一句话变成新门禁）。
- KTD10. **阈值只做雷达，不做判决。** U4 的 `≥3.80`、`≤3.10`、`≥8`、`1.20–1.35` 全部标 `project_heuristic`；只触发复核，不直接判平/判冷/判下盘；新假设进 `MEMORY.md` 待验证，5 场样本外 ≥70% 才转正（Wilkens 2026；`01` §1.5），21 天无触发日落（Giacomini 2006；`docs/论文/README.md`）。

### Official vs Project Adaptation

| 项 | 官方做法 | 本项目做法 | 性质 |
| :--- | :--- | :--- | :--- |
| Session Manifest | MCP 启动带 `--store <workspace-root>`，返回 `Active constraints: N (block=N)` | U1 补 `--store`；未批则 U2 用 resolve 回退 | 官方前置 |
| 约束读取 | `resolve_semantics` 返回 constraints | 技能先读 constraints，再读 mappings | 官方输出用法 |
| 结论 | `finish_ontology_task(final_answer=...)` | 结构化 7 列 final_answer | 官方字段用法 |
| 覆盖门 | Runtime 只做确定性校验，不强制 block | 项目级 `constraints_checked` 合同 | **项目适配，不是官方 runtime 保证** |
| 进化 | 7 天/30 轨迹、70/30、Parent/Candidate 盲评 | 2026-11-10 后执行 | 官方门禁 |
| 名册/计数 | `validate_semantics` 返回结构计数 | 技能引用输出，不硬编码 | 官方 SSOT |

### Source Triad

| 层 | 来源 | 能做什么 | 不能做什么 |
| :--- | :--- | :--- | :--- |
| Official | EvoOntology 官方文档、`constraints.json`、`validate_semantics` | 规定读序、七表、`final_answer`、Evolve 门禁 | 不解释盘口机制，不判定胜负 |
| Paper | `docs/论文/` 的 19 篇原文与 `*.calibrated.md` | 解释机制、边界、反过拟合；提供可回查原句 | 不证明本项目赚钱；不替代三端；一句话不是门禁 |
| Project heuristic | `MEMORY.md` 待验证表、旧版 skill、本计划 U4 | 触发复核的雷达 | 不是论文；不单独定生死；5 场≥70% 才转正 |

### Sequencing

1. U1（宿主 manifest）可与 U2 并行；未批则跳过，不阻塞 U2。
2. U2 先落地，U3 依赖 U2 的 `data_ref` 字段。
3. U4 依赖 U2 的读合同；先做 5 场重点复演（11 场全批作背景），再改规则文字。
4. U5 依赖 U2；先审计名册，再改计数引用。
5. U6 在 2026-11-10 后执行；U7 在 U2–U5 完成后执行。

---

## Implementation Units

### U1. 恢复官方 Session Manifest 绑定

- Goal: 让 `read_resource("evo-semantic://session-manifest")` 返回 `Active constraints: 18 (block=18)`，恢复官方会话提醒。
- Requirements: R1, R9
- Dependencies: 主人批准宿主配置修改
- Files: 宿主配置 `%LOCALAPPDATA%/hermes/config.yaml`（不在仓库）
- Approach:
  1. 在 `mcp_servers.evoontology.args` 末尾增加 `--store` 与 `{CURRENT_WORKSPACE}/.evoontology` 的绝对路径（`SemanticLayer.load` 期望含 `active.json` 的工作区目录；不是项目根）。
  2. 重启 evoontology MCP，调用 `read_resource` 核对 manifest。
  3. 若主人不批，记录 `manifest_unavailable`，不阻塞 U2；U2 的 resolve 回退仍可读 constraints。
- Test expectation: manifest 显示 18 条 block；未批则记录回退状态。
- Verification: V1.

### U2. 修 `deep-analysis` 读合同与 final_answer

- Goal: 每次任务先读 resolve 的 constraints，再查七表；`data_ref` 与 `final_answer` 能证明覆盖与结论。
- Requirements: R1, R2, R3, R4, R5
- Dependencies: U1（可选）
- Files: `skills/deep-analysis/SKILL.md`、`skills/deep-analysis/references/01-看数与物理基准.md`、`skills/deep-analysis/references/03-裁决与交接.md`
- Approach:
  1. 主文件 `start_ontology_task` 的 `workspace` 改为 `{CURRENT_WORKSPACE}/.evoontology`，与 `01` 一致；删除相对路径写法。
  2. 在 `01 §1.2` 增加「resolve 后先读 constraints」：列出本次返回的全部 `severity=block` constraint ID；若 `resolve` 回执 `truncated: true`，用 `browse_semantics(kind="constraint", limit<=6)` 分页读全，`constraints_source="browse_semantics"`；若回执完整，`constraints_source="resolve"`；再读 mappings/evidence；不得先查表后补约束。
  3. 删除 `17 条` 硬编码；改为「覆盖 `constraints.json` 中全部 `severity=block` 约束；数量以 `validate_semantics` 返回为准」。
  4. 把 `01` 的 `len(semantic_calls) >= 7` 与 `03` 的 `len(semantic_calls) >= 7` 改为 `constraints_checked` 全量 + `events >= 7` + `truncated_events == []`；`semantic_calls_count` 只记录，不设批次数硬门。
  5. 在 `03` 的 `marketRead` 增加 CID 引用：每个数字带 `机构编号` + 列名；3 家以上按 `机构编号` 对齐；禁止 display-name-only。
  6. 在 `03` 的 `data_ref` 模板增加 `constraints_checked`、`constraints_total`、`constraints_failed`、`constraints_source`、`truncated_events`、`events_count`、`semantic_calls_count`。
  7. 在 `03` 的 `finish_ontology_task` 段增加 `final_answer` 合同：`identity`、`probabilities`（OO-EPC）、`verdict`（primary/secondary/AH/OU）、`evidence`（`ev_sql_01`–`ev_sql_07`）、`coverage`（constraints/events/`truncated_events`/`constraints_source`）；禁止 55 字摘要。
- Test expectation: 002 复演的 `constraints_checked` 18/18（来自 `resolve` 全量输出；若 `result_truncated: true` 则来自 `browse_semantics` 分页读取，不是 2K 预览）、`events` 7/7、`truncated_events == []`、`final_answer` 含 7 列与 evidence ID。
- Verification: V2, V3, V4, V7.

### U3. 修 `recommendation` 交付验签

- Goal: 交付前只认 `data_ref` 覆盖账本，不再用 `semantic_calls >= 1` 的弱门。
- Requirements: R3, R4, R5, R8, R10
- Dependencies: U2
- Files: `skills/recommendation/SKILL.md`
- Approach:
  1. §3.4 第 5 条：把 `len(semantic_calls) >= 1` 改为 `len(data_ref.constraints_checked) == data_ref.constraints_total` 且 `data_ref.constraints_failed == []` 且 `data_ref.constraints_source in ("resolve","browse_semantics")`（若 `resolve_truncated` 为 true 则必须为 `"browse_semantics"`）；`semantic_calls_count` 只作辅助记录。
  2. `constraints_checked` 不能只看自报：按 `post-review/03` 的轨迹验签口径，读取 `evo_task_id` 轨迹里 `resolve` 回执的 constraint IDs，核对 `data_ref.constraints_checked` 是它的子集；不是子集 → 阻断。`semantic_calls` 的 2K 预览截断不是通过条件，必须结合 `constraints_source`。本技能只引用，不复制 SQL。
  3. 保留 `events >= 7`、每个切片 `truncated == false`、无 LIMIT；`data_ref.truncated_events == []`；增加 `data_ref.events_count == 7` 的显式核对。
  4. 第 6 列增加 CID 引用规则：3 家以上必须按 `机构编号` 对齐；禁止 display-name-only；数字必须带列名。
  5. 身份探针只引用 `post-review/03` 的 M1 凭证，不复制 SQL。
- Test expectation: 008 复演在修复前因缺少 `constraints_checked` 被阻断；修复后通过，且澳彩/皇冠/体彩不再串位。
- Verification: V5, V8.

### U4. 修平局、伤停与低赔规则边界（论文锚定 + 反过拟合）

- Goal: 让 002 的平局真空、012 的伤停陷阱有可执行边界；008 只做 CID 与三盘复核，不靠体彩 1.24 触发低赔雷达；每条规则有 `source_type`，阈值只做雷达，不翻转 009/011 的正确首选。
- Requirements: R6, R7, R11, R12, R13
- Dependencies: U2
- Files: `skills/deep-analysis/references/02-三盘定价.md`、`skills/deep-analysis/references/01-看数与物理基准.md`、`skills/deep-analysis/references/03-裁决与交接.md`、`MEMORY.md` 的 `## 待验证`（只更新/查重）
- Approach:
  1. `02` 的「浅盘大球分流」已有「平手/平半」边界；不改规则，改 `03` W3 的引用门：半球及以上引用该机位即判不合格。
  2. `02` 的「形态二：深盘假摔驱赶冷平通杀型」是「顶高 ≥3.80」子模的 owner；`01` 3.0.1 ③ 是「终平 ≤3.10」子模的 owner；`03` W3 增加平局真空子检查，只引用两者，不复制规则，不新增 W8。
  3. `02` 增加「豪门低赔穿仓」复核触发：强方 1.20–1.35（仅尖锐做市商；体彩 1.24 只作对照，不得触发）+ 平博不跟降 + 亚盘/大小球不支撑；触发只要求三端复核，不直接判冷。
  4. `01` 第 6 步 / `03` W4 增加「主客伤停同屏并列」：人数、位置、核心度；缺一边不合格。伤停 ≥8 人且锋线核心全灭时触发下盘复核，不直接判下盘。
  5. **来源审计**：每条新规则标 `source_type`。`official` 引官方文档/约束；`paper` 引 `docs/论文/<file>.calibrated.md` 的 `## Page NN` + 短句；`project_heuristic` 写「雷达，不是判据」+ `待验证 (0/5)`。`≥3.80`、`≤3.10`、`≥8`、`1.20–1.35` 全部是 `project_heuristic`，不得写成论文结论。
  6. **论文只做透镜**：用 Levitt 2004（偏见定价）、Constantinou 2022（跨市场）、Hegarty & Whelan 2023（去泡沫 vs 弃守）、Winkelmann 2026（瞬态 vs 持久）、Feng 2017（进球几何）、Macri 2025（重大状态变化）、Dimitriadis 2021（平局概率）、Wheatcroft 2019（概率评分）解释机制与边界；论文不替代三端，不新增门禁，不因论文名跳过错判。
  7. **反过拟合**：复用 `MEMORY.md` 已有伤停≥8 与高平待验证条目，不新增重复；新假设标 `待验证 (0/5)`，5 场样本外 ≥70% 才转正，21 天无触发日落；技能文字不写队名/场次/偶发比分；不得因单场改永久规则。
  8. 技能文字只写通用条件，不写 002/008 队名；案例留在本计划与复盘记录。
  9. 加 5 场重点复演门：002 纳入平局、012 复核下盘、008 只做 CID 与三盘复核（体彩 1.24 不作低赔雷达）、009/011 不翻转；任一正确首选被翻转 → 缩窄或拒绝该条；论文锚点不替代三端；历史回归不计入 `待验证` 的 5 场样本外。
- Test expectation: 002 的三端复核包含平局；012 触发下盘复核；008 只做 CID 与三盘复核，体彩 1.24 不触发低赔雷达；009/011 首选不变；每条规则有 `source_type`，阈值处有「雷达」；无队名/场次；无重复待验证。
- Verification: V7, V9, V10, V15–V18.

### U5. 修 SSOT 计数与名册

- Goal: 消除 17/18、20/21、22/23 的漂移；把「目标名册 / 实到核销 / 欧指覆盖」拆成三个字段。
- Requirements: R8, R10
- Dependencies: U2
- Files: `skills/deep-analysis/SKILL.md`、`skills/deep-analysis/references/01-看数与物理基准.md`、`skills/deep-analysis/references/02-三盘定价.md`、`skills/post-review/SKILL.md`、`skills/post-review/references/03-巡检与Evo环境.md`、`skills/match-scraper/SKILL.md`（仅指针）
- Approach:
  1. 删除 `17 条`、`20 个核心 Terms` 硬编码；改为「以 `validate_semantics` 返回为准」。
  2. 把 `post-review/SKILL.md:31` 与 `post-review/03:124` 的 `len(semantic_calls) >= 7` 改为 `constraints_checked` + `events`；`semantic_calls_count` 只记录，不设批次数硬门。
  3. 把 `skills/post-review/SKILL.md` 与 `post-review/03` 的 `workspace=".evoontology"` 改为 `{CURRENT_WORKSPACE}/.evoontology`；与 `deep-analysis` 的写法一致。
  4. 把 `22 家` 拆成 `roster_target`（法定目标，先按 `MEMORY.md` 的 23 家审计）、`resolved_count`（本场 resolve 成功数）、`euro_coverage`（21/21 CID）；不再用一个数字表达三件事。
  5. 通过 Evo 只读任务跑 `ev_sql_02` / `ev_sql_03`，审计 11-05 三场 DB 的 `欧指` distinct CID 与 `亚盘` distinct 机构；结果写入本计划 Appendix B，不在 skill 里猜。
  6. 名册唯一 owner 仍是 `term_bookmaker` + `constraint_euro_cids`；skill 只引用，不复制完整名单。
- Test expectation: skill 中不再出现硬编码的 17/20/22/23 计数；Appendix B 有审计表。
- Verification: V2, V6, V11.

### U6. 官方 Evolve（deferred）

- Goal: 用 43 条轨迹诊断「反复漏读、从未探索」的维度；只打一个 Candidate；盲评通过才发 `ontology_v4`。
- Requirements: R9
- Dependencies: 2026-11-10 13:49 后；U2–U5 完成
- Files: 无（运行时）
- Approach:
  1. `evolution_status` 确认 due；冻结 43 条轨迹；70/30 切分。
  2. 诊断 002/008/012 的漏读属于 Content、Tool 还是 Schema；010–013 的缺表是任务执行还是约束缺失。
  3. 只打一个 Candidate；Parent/Candidate 盲评；`E_c == 0 && W_c > W_p` 才 accept。
  4. 若诊断指向 Content，才新增 constraint；不得现在手写 `constraint_match_identity_anchor` 或 `constraint_final_answer_coverage`。
- Test expectation: evolution run record 与 evaluation 完整；未达门禁不启动。
- Verification: V12.

### U7. 复演与交付

- Goal: 用 002/008/012 + 009/011 做一次完整复演，证明修复有效且无回归。
- Requirements: R2–R8, R11–R13
- Dependencies: U2–U5
- Files: 无（只读复演；不写当日卷宗）
- Approach:
  1. 按 `post-review/03` 重绑到目标 `.db`，跑只读 Evo 任务；不改 `.db`。
  2. 记录 `constraints_checked`、`constraints_source`、`resolve_truncated`、`events_count`、`truncated_events`、`final_answer`、CID 引用、三端裁决与每条规则的 `source_type`；若任一 SQL `truncated: true`，先按时间切片/聚合重跑，不得把截断结果写进最终答案。
  3. 与原始首选对比：002/008/012 应改善或至少可解释；009/011 不得翻转；论文锚点不替代三端，5 场重点复演是历史回归，不是统计证明，不计入 5 场样本外。
  4. 复演结果只写本计划的验收记录，不冒充赛前预测。
- Test expectation: 5 场复演全部有轨迹凭证；002/008/012 达到 Success Criteria；009/011 不变；source_type 审计通过。
- Verification: V7–V10, V13, V15–V18.

---

## Verification Contract

所有门在改动前必须先失败。当前值是 2026-11-06 10:53 的实测。

| ID | 检查 | 当前 | 目标 |
| :--- | :--- | ---: | ---: |
| V1 | `read_resource("evo-semantic://session-manifest")` | `Ontology layer: uninitialized.` | `Active constraints: 18 (block=18)`，或记录 `manifest_unavailable` 回退 |
| V2 | 全仓 `17 条`（`rg -n '17 条' AGENTS.md skills`） | 3 | 0 |
| V3 | 全仓 `workspace=".evoontology"` | 4 | 0 |
| V4 | 全仓 `constraints_checked` | 0 | ≥3（`01`、`03`、`recommendation`） |
| V5 | 全仓 `semantic_calls) >= 1`；`semantic_calls) >= 7` | 1；4 | 0；0（硬门） |
| V6 | 全仓 `20 个核心 Terms` | 1 | 0 |
| V7 | 002 复演：`constraints_checked` / `events` / `truncated` / `final_answer` | 原任务 19 events / 11 SQL，3 条变盘 SQL `truncated: true`；final_answer 55 字；平局排除 | 18/18（来自 `browse_semantics`）；7/7；`truncated_events=[]`；7 列 + evidence ID；三端含平局 |
| V8 | 008 复演：CID 对齐 + 截断修复 | 原任务 13 events / 8 SQL，3 条变盘 SQL `truncated: true`；澳彩/皇冠/体彩错位 | 每个数字带 CID + 列名；3 家以上按 `机构编号` 对齐；`truncated_events=[]` |
| V9 | 012 复演：无流水的变盘故事 | 4/7 表，仍写暴跌/狂飙 | 无 `欧指变盘`/`亚盘变盘`/`大小球变盘` 事件则不得写变盘故事 |
| V10 | 009/011 复演：正确首选 | 已命中 | 不翻转 |
| V11 | 名册计数 | `22 家` 22 处；`23 家` 7 处 | skill 无硬编码计数；Appendix B 有审计表 |
| V12 | 官方 Evolve | `days_since_checkpoint = 2.87 < 7` | 2026-11-10 13:49 前不启动；之后按 43 轨迹/70-30/盲评 |
| V13 | `git status --short` | ` M .evoontology/state.json`；计划被 `.gitignore:84` 忽略 | 只有 `.evoontology/state.json`（Evo 运行态）与已改 `.md`；计划用 `git status --ignored` 确认；无脚本、无 `.db`、无 commit |
| V14 | `AGENTS.md` 十道闸门 | 10 行 | 10 行；`git diff -- AGENTS.md` 为空 |
| V15 | U4 规则的 `source_type` | 0 | 每条新规则有 `official / paper / project_heuristic`；`paper` 有页码+短句；`project_heuristic` 有「雷达」+`待验证 (0/5)` |
| V16 | 反过拟合扫描（仅 U4/U7 新增/修改文字） | 0 | 无队名/场次编号；无「必出/必死/一票否决」单阈值判决；论文名不当结论 |
| V17 | `MEMORY.md` 待验证 | 0 | 复用已有条目；新条目 `待验证 (0/5)`；5 场≥70% 才转正；21 天日落 |
| V18 | 论文引用完整性 | 0 | 只引 `docs/论文/README.md` 19 篇；`*.calibrated.md` 的 `## Page NN` 可核对；无未登记论文/引文 |

V4 的 `constraints_checked` 必须与 `evo_task_id` 轨迹的 `semantic_calls[*].constraints[*].id` 交叉核对；只写字段不算通过。`recommendation` 只引用 `post-review/03` 的口径，不复制 SQL。

**Failed gate rule:** 若门在改动后仍失败，先重读实际写出的句子，再判断是句子错还是 pattern 错；不得为了过门改正确内容。所有 `file:line` 以实际文件为准，不凭记忆。

---

## Definition of Done

- U2–U5、U7 完成；U1 完成或记录 `manifest_unavailable` 回退；U6 在 2026-11-10 后按门禁执行，不作为本次完成条件；`git status --short` 只显示 `.evoontology/state.json`（Evo 运行态）；计划文件被 `.gitignore:84` 忽略；未新建脚本、未改 `.db`、未提交 Git。
- V1–V18 全部达到目标；V2–V6、V11、V15–V18 的当前值已在改动前实测并记录；V4 的轨迹交叉核对已通过。
- U4 每条规则有 `source_type`；`≥3.80`/`≤3.10`/`≥8`/`1.20–1.35` 标 `project_heuristic`；无队名/场次；无重复 `MEMORY.md` 条目。
- 002/008/012 复演：`constraints_checked` 18/18、`events` 7/7、`final_answer` 含 7 列与 evidence ID；008 CID 对齐；012 不再写无流水变盘。
- 009/011 复演：首选不翻转。
- `AGENTS.md` 十道闸门与阶段链一字未改。
- 官方 Evolve 未在 2026-11-10 13:49 前启动；`ontology_v4` Candidate 未预写。

---

## Appendix

### A. 当前 `ontology_v3` 的 18 条 block 约束

1. `constraint_timestamp_order`
2. `constraint_seven_tables_only`
3. `constraint_no_fabrication`
4. `constraint_team_info_shape`
5. `constraint_euro_cids`
6. `constraint_static_vs_movement_scope`
7. `constraint_team_info_completeness`
8. `constraint_ah_ou_mainline_disambiguation`
9. `constraint_cross_market_cid_mapping`
10. `constraint_movement_no_limit_and_source_dedup`
11. `constraint_movement_time_window_split`
12. `constraint_commercial_vs_sharp_anchor`
13. `constraint_handicap_water_grounding`
14. `con_seven_tables_zero_limit`
15. `con_sporttery_pinnacle_crosscheck`
16. `con_ah_open_to_close_full_chain`
17. `con_three_market_mandatory_join`
18. `constraint_anti_injury_falsification`

### B. 22/23 名册差异（待 U5 审计）

- skill 的 22 家：澳彩、皇冠、平博、Bet365、易胜博、香港马会、188Bet、威廉希尔、立博、伟德、Interwetten、Bwin、SNAI、必发、利记、沙巴、Marathon、Betway、Unibet、Paddy Power、10Bet、中国体彩。
- `MEMORY.md` 的 23 家：14 家核心（澳彩/皇冠/365/易胜博/平博/威廉/立博/伟德/Interwetten/Bwin/SNAI/必发/马会/188）+ 2 家终端（Polymarket/体彩）+ 2 家老庄（SBO/沙巴）+ 5 家论文样本（Marathon/Betway/Unibet/Paddy/10Bet）。
- 差异：22 家含利记，缺 SBO 与 Polymarket；23 家含 SBO 与 Polymarket，缺利记。U5 用 `ev_sql_02`/`ev_sql_03` 审计 11-05 三场 DB 的实际机构，再决定 `roster_target`、`resolved_count`、`euro_coverage` 三个字段的值；本计划不预先断言哪个数字正确。

### C. 官方原文依据

- Manifest: “Call `resolve_semantics` with the concepts you plan to use; it returns the corresponding tables, columns, constraints, and supporting evidence.”
- Manifest: “Use `browse_semantics` only when you need to discover what concepts are available.”
- Interaction Protocol: “`browse_semantics` supports discovery; `resolve_semantics` supports database grounding.”
- Evolve: “Do not default to patching existing components. First determine whether the system is doing something wrong, missing something necessary, or structurally unsuitable.”
- Evolve: “Never evolve noise into the ontology layer.”

### D. 当前实测（2026-11-06 10:53）

- `17 条`: 3（`deep-analysis/SKILL.md:120`、`01:45`、`post-review/03:97`）。
- `20 个核心 Terms`: 1（`post-review/03:97`）。
- `22 家`: 22 处；`23 家`: 7 处（全在 `MEMORY.md`）。
- `semantic_calls >= 1`: 1 处（`recommendation/SKILL.md:121`）；`semantic_calls >= 7`: 4 处。
- `workspace=".evoontology"`: 4 处（`deep-analysis/SKILL.md:24`、`:25`、`post-review/SKILL.md:66`、`post-review/03:130`）。
- `constraints_checked`: 0。
- `final_answer`: 2 处（`deep-analysis/SKILL.md:28`、`01:87`）。

### E. 论文锚定与边界

只列与修复直接相关的论文与项目规则，不逐篇打卡。短句取自 `docs/论文/README.md` 的「可回查原文短句」列；执行时打开同名 `*.calibrated.md` 的 `## Page NN` 核对。论文只解释机制与边界，不证明本项目能赚钱，也不替代三端裁决。

| 修复点 | 来源／页 | 可回查短句 | 来源支持什么 | 来源不证明什么 | 用法 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| R2/R3 证据、时序、防偷看 | Winkelmann 2026，p1/12；Hewamalage 2023，p17；Aiyer 2023，p2 | “identifying abnormal betting patterns... distinguishing between transient liquidity shocks and persistent information shifts.”；“Data leakage refers to the inadvertent use of data from the test set”；“the judge processes only the information available to the decision-maker at the time of a decision.” | 异动分瞬态/持久；防事后切样本；复盘先审当时可知依据 | 不能证明具体比分；通用时间序列不是足球专属；医疗决策迁移不是准确率证据 | movement 分类；时点/版本留存；过程与结果分开 |
| R4 三点概率与平局校准 | Wheatcroft 2019，p2；Dimitriadis 2021，p1；Goto 2026，p1/3 | “A score is proper if, in expectation, it favours a forecast that consists of the distribution from which the outcome is drawn”；“the predicted probabilities are matched by ex post observed frequencies”；“we propose an odds-only model based on equal profit for confidence (OO-EPC)...” | 概率评分；30% 平局正常；OO-EPC 去水 | 偏好 ignorance，不证明 Brier 最好；小样本不能宣称校准；模型不是真实发生率 | 三点概率落盘；CORP；OO-EPC 对照 |
| R5 跨市场与多公司 | Constantinou 2022，p11；Kaunitz 2017，p7/14–16；Feng 2017，p1 | “the BN model assumes no temporal relationships.”；“Sometimes bookmakers offer odds above fair value either to compete to attract clients or to maintain a balanced book to avoid getting overly exposed to risk.”；“Given a matrix of market odds on all possible score outcomes, we estimate the expected scoring rates for each team.” | 跨市场核验；多公司共识/离群；进球几何 | BN 部分可能用未来资料；单家升降不是必出；1/平均赔率≠逐家去水；Feng 含滚球动态，不能用于赛前偷看 | CID 对齐；三盘联审；多机构基准 |
| R6 伤停 | Levitt 2004，p2；Macri 2025，p1 | “choosing prices that deviate from the market clearing price.”；“allows rapid adjustments when teams experience substantial changes” | 做市商可利用大众偏见；重大伤停可快速调整 | NFL 不是足球；无注额不能识别唯一机制；不是固定慢衰减 | 主客同屏；伤停只做雷达 |
| R7 高平/低赔 | Levitt 2004；Dimitriadis 2021；Hegarty & Whelan 2023，p18；Winkelmann 2026 | “This is a system of three linear equations in four unknowns (the three probabilities and the expected return) so there is no unique solution.” | 高赔真空/低赔偏见/平局概率/去泡沫 vs 弃守/假摔 | **不证明 `≥3.80`、`≤3.10` 或 `1.20–1.35` 的具体阈值**；不授权一票优先；两项水位不能独自识别退款率 | 阈值只做雷达；三端定生死；体彩 1.24 只对照 |
| R8/R9 样本外/Evolve | Wilkens 2026，p7；Giacomini 2006，p2；Choe 2023，p1 | “all results and reliability plots are strictly out-of-sample with respect to their calibration window”；“what data to use for estimation.”；“valid at arbitrary data-dependent stopping times” | 滚动样本外；冻结假设；长期比较 | 德甲/模拟不外推实盘收益；5 场不是统计证实；棒球/天气不能直接套 | 5 场≥70%；21 天日落；官方 Evolve |
| R11/R12 论文边界 | `docs/论文/README.md` | “不要求每场十九篇打卡”“不能把论文一句话变成新门禁” | 论文是透镜，不是门禁 | 不是论文原文，是项目索引规则 | source_type；不新增门禁 |
| R13 反过拟合 | Wilkens 2026；Giacomini 2006；`01-论文与庄家复盘.md` §1.5；`AGENTS.md` H2；`docs/论文/README.md` | “all results and reliability plots are strictly out-of-sample”；“必须经过后续至少 5 场未经剪裁的实战样本滚动检验（达标率 ≥70%）”；“满 21 天无触发执行日落归档”；“严禁刻舟求剑与锚定偏见” | 新假设待验证；不写队名；不因单场改永久规则 | 单场因果不能证明；5 场不是统计证实；论文不外推实盘 | 待验证 (0/5)；skill 只写通用条件 |

**读法**：同一修复点有多篇论文时，先看「来源不证明什么」；只要有一条边界被越过，就退回 `project_heuristic` 雷达，不得写成死规则。
