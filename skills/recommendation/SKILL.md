---
name: recommendation
description: "战报交付与串关总装：把 deep-analysis 的 announce 结果装成法定 8 列表（含胜负平/让球/总进球数）、优先复用 meta.md 第 9 列 Polymarket 真实链接（缺项按 §1.2 补查）、生成 2 串 1，并在交付前执行 Count(契约卡)≡N 与零 Shell 轨迹验签。用于「给推荐」「今天买什么」「推荐」或深度分析之后。"
metadata: { "emoji": "🎯" }
---

# 推荐输出（recommendation）

> **唯一职责**：终场零 Shell 验签与总装交付，不改判。阶段 2 已按 1 场 = 1 卡将全部 N 场契约卡落盘至 `data/{销售日}/cards/{matchId}.yaml`（并在 `meta.md` 的 `## 深度分析索引` 写 1 行索引，`<=2026-11-24` 历史旧日只读兼容旧 `journal.md` 内联卡）；本技能**只负责零 Shell 核验 `Count(cards) ≡ N`、优先复用 meta.md 第 9 列 Polymarket 真实链接（缺项按 §1.2 补查），并将 `## 推荐`（8 列表 + 2 串 1 + `paper-application`）追加写入 `data/{销售日}/meta.md` 的 `<!-- SCRAPER:SCHEDULE:END -->` 下方业务区**，绝不改判、不补塞契约卡、不裸读 `.evoontology/trajectories/*.json`。

**默认玩法**：主人主玩 Polymarket 1X2，默认只推胜负平；亚盘、大小球、比分仅作依据，只有主人明确要求且赛前发布的玩法才单独统计。首选命中、双选覆盖、独立泊松（暂停）分别记录。

**术语**：`announce` = `deep-analysis` 交接包；`OO-EPC` = Goto 去水概率；`四维契约卡` = 首选与次选对冲 / 关键拍板 / 庄家假说与竞争解释 / 可推翻反证；`三端` = 胜/平/负。

## 0. 运行控制台

| # | 检查点 | 做什么 | 通过门 | 失败动作 |
|---|---|---|---|---|
| 1 | 接单 | 收齐本批 `announce` 与 Worker 终态，确认 N、场次、首选/次选、契约卡 | N 场均为 `completed`；资料验收通过 | `blocked`/`not_started`/缺场停线，只交中文阻断报告 |
| 2 | 热封存核验 | 凭阶段 2 主会话已封签的 `< 2 KB` 指针回执与 `finish_ontology_task` 完结凭证核验 N 场契约卡已落盘 `cards/{matchId}.yaml`（常规免全量重读 `cards/*.yaml` 全文，仅跨会话恢复时按顶部 `1..100` 行读取 `worker_receipt + comprehensive_assessment + wiki_scan`；若第 100 行仍落于 `wiki_scan` 内则顺延读完该段） | `Count(契约卡) ≡ N`；缺卡停线 | 缺卡退回阶段 2 补写 `cards/{matchId}.yaml`，禁阶段 3 合并补塞 |
| 3 | 链接复用与组装 | 优先零请求直读 meta.md 第 9 列已核验链接；仅 `[待核验]`/`[链接未核验]` 缺项按 §1.2 官方 Gamma 补查并映射 8 列表 | 列数、字段、链接全对，第 7 列单行零换行 | 回退对应卡片重拼或标链接态 |
| 4 | 零 Shell 验签 | 核验真实工具轨迹、无降级卡、无假链接、双盘自洽、Wiki 路由 | 全通过 | 报警并阻断 |
| 5 | 交付 | 在 `data/{销售日}/meta.md` 追加 `## 推荐` 与 2 串 1；直出唯一 8 列表 + 表底 2 串 1 | `cards/` 与 `## 推荐` 闭环；串关资格与组数按 §3.1 | 只补投递，不重算 |

**Worker 终态硬门**。新赛前卡必须有阶段 2 独立仲裁验签结果和 Evo 完成证明。仅 `cards/{matchId}.yaml` 内 `worker_receipt.state=completed`、官方回执有效且契约卡完整封存的场次计入分子（`ready_to_seal` 不计；旧卡缺回执标「历史回执未留存」）。任一场为 `blocked`/`not_started`/缺卡时，只输出“场次 / 阶段 / 最后动作 / 最后工具 / 错误类型 / 重试次数 / 处置”中文阻断报告，禁发 8 列表或 2 串 1。

## 1. 输入与边界

### 1.1 输入与场次口径

- **唯一输入**：`data/{销售日}/cards/{matchId}.yaml`（`<=2026-11-24` 历史旧日只读兼容 `journal.md ## 深度分析`）及本批 `announce` 摘要；**不重写**推导正文。每场必含：发布时间、首选/次选、三端点概率、三端反证、主流机构初终盘、去水口径、伤停核实、泊松状态（暂停）。
- **资料闸门**：亚盘/欧指时序为空、缺三盘主流机构、或只有体彩静态无国际机构 → **停线**。伤停未核实可贴原句继续，禁写“全主力”。
- **全量与首/次选硬门**：`Count(进货) ≡ Count(工单) ≡ Count(推演) ≡ Count(契约卡) ≡ Count(交付行) ≡ N`；第 3 列**首选与次选必为两个不同结果**（全低信心仍全量出表；串关资格见 §3.1）。
- **零场与单场**：筛选后 0 场写空 `## 推荐`（早盘零场不短路晚盘；抓取失败禁走零场分支）；单场进 8 列表，2 串 1 写“今日仅 1 场，无法组串，建议单买”。

### 1.2 Polymarket 按日期/联赛批量链接核验（Fast Official Two-Tier Lookup）

依据：[官方赛事发现与足球主客队说明](https://docs.polymarket.com/market-data/discover-markets#sports)、[公开搜索接口](https://docs.polymarket.com/api-reference/search/search-markets-events-and-profiles)、[赛事列表接口](https://docs.polymarket.com/api-reference/events/list-events)。公开数据无需认证；严禁沿用旧版 `events/keyset` 全系列拉取（会混入海量历史球员/角球附属盘致 10+ MB 断流与超慢）。

0. **零成本快车道（Stage 0 已预埋至 `meta.md` 第 9 列 `Polymarket`）**：
   先读 `data/{销售日}/meta.md` 赛程索引表的第 9 列 `Polymarket`。若该场已缓存真实 `https://polymarket.com/event/{slug}` 或 `[官方未开盘]`/`[已关闭/不可交易]`，**直接复用，0 网络请求 / 0 秒 / 0 额外 Token**；仅当存在 `[待核验]` 或 `[链接未核验]` 缺项时，才执行下方步骤 1～2 补查并回写 `--sync-polymarket`。
1. **主路一键批量查（官方 `/public-search`，实测 ~2 秒全齐）**：
   直接运行生产脚本：
   `py -3.13 skills/match-scraper/scripts/ingest_spider.py --mode polymarket --sales-date {YYYY-MM-DD} [--match-ids id1,id2]`（可附加 `--meta-path <PATH>` 覆盖默认 `meta.md` 路径，或 `--events-status active|closed|all` 查已结算事件，默认 `active`）
   脚本依据 `meta.md` 真实开球时间自动换算 UTC 日期（北京时间减 8h），调用官方 `GET https://gamma-api.polymarket.com/public-search?q={UTC日期}&events_tag=soccer&events_status=active&limit_per_type=50`（按 `pagination.hasMore` 续页），在内存过滤全部附属后缀并返回精简主赛事列表（仅含 `slug/url/title/startTime/active/closed/teams/tags`，零大包/CLOB 污染）。
2. **定向补查与兜底（实时 `/sports` + `tag_id=100639` + `event_date`）**：
   - 个别冷门或未匹配场次，用 `--query "{英文队名}"` 单场补搜；若已有官方 `slug` 可直调 `GET https://gamma-api.polymarket.com/events/slug/{slug}` 复核。
   - 仍未命中且需按联赛穷举确认未开盘时，**整批先复用一次 `GET https://gamma-api.polymarket.com/sports` 获取最新官方 `series`**（严禁手抄或硬编码易过期的静态 `series_id` 死表），再传 `--series-id {series} --utc-dates {UTC日期}` 走官方 `GET /events?series_id={id}&tag_id=100639&event_date={UTC日期}&closed=false&limit=50`。
3. **执行与输出边界**：仅调官方 Gamma API；仅保留 `slug/title/startTime/active/closed/teams.ordering`，严禁把原始大包或 CLOB/子盘口塞进上下文，集齐本批主赛事即止。
4. **真实配对**：用主客队、`teams[].ordering`（有值时）、真实开球 `startTime` 对齐工单，核对 `active/closed`；不以 `startDate/endDate` 代替开球时间。排除 `-more-markets`、`-exact-score`、`-halftime-result`、`-second-half-result`、`-total-corners`、`-first-to-score`、`-player-props`、`-both-teams-to-score`、`-total-goals`、`-spread`、`-btts`、`-draw-no-bet` 等附属事件，保留已核验主赛事。
5. **链接与状态**：只用官方实际返回的 `slug` 生成 `https://polymarket.com/event/{slug}`；第 2、8 列复用同一链接，第 8 列格式为 `[{主队 vs 客队}](https://polymarket.com/event/{slug})`。官方查询覆盖本批范围且确认未收录才写 `[官方未开盘]`；超时、截断、匹配不明或尚未查完写 `[链接未核验]`；已关闭写 `[已关闭/不可交易]`。失败按 §5 重试一次仍败记 `[链接未核验]` 并保留报错，不猜 slug、不重算预测，失败不得冒充 `[官方未开盘]`。

## 2. 法定 8 列

| 列 | 表头 | 规则 |
|---|---|---|
| 1 | 场次/时间 | 编号 + 开球时间 + 距开球时效徽章（按 `kickoffTime - analysisTime` 判定：`🟢 临盘终审` `≤65min` 或首发已落盘、`🟡 未出首发` `65min~6h`、`🟠 距开赛过久` `>6h`［仅作早鸟参考，建议临盘复核］；已开球按列 3 标开球后发布；编号缺失写 `-`） |
| 2 | 对阵双方 | 主队 vs 客队；与 `.db` 双向核验，链接见 §1.2 |
| 3 | 胜负平 | 原样使用 `eight_col_base.col3_1x2`，保留隐藏凭证，首选与次选互异且不折行。每批表前以宿主实际发出时刻写一行 `<!-- published_at=带时区的ISO时间 -->`。至发布时已开球的场次照常交付，标开球后发布，不带赛前凭证。 |
| 4 | 让球 | 体彩官方整数让球落点（如 `[+1] 让胜` / `[-2] 让平`，`±N` 唯一取自 `meta.md` 第 10 列官方 `goalLine`，由外围三盘净胜球分布映射，禁脑补让球数；若该场 `[未开盘]`/`[待同步]` 则回退外围亚盘 `主/客 ±X.XX`） |
| 5 | 总进球数 | 体彩官方 8 档 `{0球..6球, 7+球}` 中由欧亚大小球三盘联合推导出的 **2 个相邻进球数区间**（规范格式如 `1球 / 2球`、`2球 / 3球`、`6球 / 7+球`），不猜单场精确比分、不硬编码死阈值 |
| 6 | 胜/平/负点概率（OO-EPC去水） | 仅按 `decision.probabilities` 展示原始 OO-EPC `胜 XX.X% / 平 XX.X% / 负 XX.X%`，禁用 `fused_probs`、校准值或残差替换 |
| 7 | 庄家诱盘破译 | **人类友好单行精炼版（60~90字）**：用大白话写清【核心伤停/背景 + 两类以上国际流派(`平博(177)`/`皇冠(545)`/`澳彩(80)`，体彩`1129`仅软辅助)初终盘与水位动作 + 庄家意图与落槌】（若卡内含 `[⚡领先盘背离]`、`[🕒临盘纯倍率复核候选]`、`[⚡尖锐-交易所背离]` 或 `[🚨临盘搏冷警戒]` 须置顶前置亮出）；**严禁在单元格内出现换行符（`\n`）或反引号代码键名（如 `` `最新客胜赔率=2.17` ``），确保终端表格一眼看懂**（完整轨迹封存于 `cards/{matchId}.yaml`） |
| 8 | Polymarket 真实链接 | 链接格式与不可用状态见 §1.2 |

- 只交唯一一张 8 列表（2 串 1 放表底，严禁分两张表）；比分与外围亚盘/大小球默认只作依据，体彩让球与体彩总进球独立计账。

## 3. 执行与交付门禁

### 3.1 机械组装、双盘自洽与 2 串 1 硬规则

1. **按工单顺序逐场映射**。每个 `matchId` 恰好一行，原样使用已核字段。第三列不得手打、换序或删除隐藏注释。主人要过程时转发卡片摘要。
2. **双盘自洽门禁（Constantinou 2022 Hard-Lock）**：让球选受让方不败（让负/让胜）时，第 3 列胜负平双选必含受让端（平局或受让胜），分裂立即拦截！
3. **2 串 1 组串与正期望纯度硬规则**：本批有效推演场次 `N >= 2` 且符合各档准入条件时，按实有合格腿输出「2 串 1」（每组每场仅**单一确定选项**并必填赛前平博欧赔小数报价 `（X.XX）`［亚盘腿折算 `1+港水`］供 `post-review` 核算等额 ROI，禁塞双选；第 1 组**稳健 2 串 1** = 最高确定性首选；第 2~3 组**次稳对冲 / 博高赔混投** = 胜负平×让球混投或冷平/受让高赔）。**核心胆禁入红线**：挂有 `[⚡领先盘背离]` + `[🕒临盘纯倍率复核候选]` 或 `[⚡尖锐-交易所背离]` + `[🚨临盘搏冷警戒]` 标记、低信心慎串 ⚠️、`PARTIAL`、单边伤停 `>= 5` 人含核心中轴（门将/中卫/中锋）且缺正式首发（`阵容=0行`）、前后台方向张力（1X2 站热门而让球站受让）、平手/浅盘高难均势局（三端去水差距紧凑且跨机构无显著单边共识，Ren & Susnjak 2022 Type 3）、共形 `HIGH_ENTROPY_NO_PARLAY`（`|C|=3`）或 `venn_abers_overlap == true`（取自回执 `final_answer.verdict` 或 `comprehensive_assessment`）的场次，统一禁选作「稳健 2 串 1」与「次稳对冲 2 串 1」核心胆（在可组串场次充足时，「稳健 2 串 1」优先吸收 `HIGH_CONVICTION` `|C|=1` 且 `venn_abers_overlap != true` 且无高危标记场次；不足 2 场则稳健/次稳对冲均输出 `0 组` 并写明原因，严禁降格硬凑）。**「博高赔混投 2 串 1」正期望纯度门禁（宁出 1 组精锐，绝不拉护主场凑数）**：① **准入硬门槛**：仅限契约卡具备至少一项**显式反热门做市异动信号**的场次——挂有 `[⚡领先盘背离]` / `[⚡尖锐-交易所背离]`、后台外围亚盘方向（`decision.three_dimensions.margin` / `picks.ah` 对应受让端如 `+` 盘、`[+1] 让胜` 或 `[-1] 让负`）已站受让端或 `1x2_primary` 已是平/受让端、或亚盘脉冲升盘退档/末段同盘升水（`delta_w_late >= +0.05`）叠加零售逆向剪刀差（`>= 3.5pp`）明确防冷平/受让爆冷——方可提取其**受让或冷平高赔侧（平博赔率 `>= 2.60`，无论其在卡内居次选或已解绑升格为 1X2 首选）**入池；② **外围真护主场物理剔除**：凡外围欧亚同向紧水护航热门（外围亚盘站让球 `-` 盘或 `0.0` 低水侧、`w_actual <= w_fair`、无领滞背离且无脉冲退档升水）仅因 `|C|=3`、`VA 重叠` 或缺首发被禁入稳胆的场次，**严禁反买其受让/冷平次选充当博高赔炮灰**；③ **互斥与组数**：同一场次禁在多组 2 串 1 中重复复用；合格反热门异动场次为 `2~3` 场时**仅输出最优 `1 组` 精锐「博高赔混投 2 串 1」**（`>= 4` 场均具显式反热门异动时方可拆为互斥 `2 组`，`< 2` 场则输出 `0 组`；算不出联合概率写“缺失”）；单场首选与次选仍须全量交付。

### 3.2 零 Shell 验签与追加落盘（Pre-Render Validation Gate）

1. **阶段 2 单卡落盘校验**：进入阶段 3 时，全部 N 场须已写入 `data/{销售日}/cards/{matchId}.yaml`（`<=2026-11-24` 历史旧日只读兼容 `journal.md ## 深度分析`）；`ready_to_seal`/`retry_pending` 或仅含阻断诊断的不计卡。通过下方验签后，**仅在 `data/{销售日}/meta.md` 的 `<!-- SCRAPER:SCHEDULE:END -->` 下方业务区末尾追加 `## 推荐`（8 列表 + 2 串 1 + `paper-application`）**，严禁阶段 3 把长卡再写进 `meta.md`。
2. **零 Shell 轨迹验签与防空洞门禁**：
   - 汇总 Worker 终态：仅 `completed` 计入 `Count(cards)`；含 `blocked` / `not_started` 立即停线交阻断报告；
   - 核验每卡 `data_ref` 本体身份、版本、覆盖清单、硬约束及官方完成证明。新赛前行逐一比对阶段 2 已核指针、封卡与第三列的场次、主次选、调用标识和结果摘要。缺证、重复、漏行、串场或任一不符，整批停在落盘前，交还阶段 2 核实。禁止交付工位自行补签、重算、裸读轨迹或发部分表。
   - **时点验签**：卡内 `data_ref.odds_cutoff`、`db_sha256` 与主会话交付的本批 M1 公开凭证一致；只核对凭证，不自行改截止、换阶段或读取提供方私有实现；
   - **Wiki 路由与语境探索校验**：`wiki_scan` 含完整九路由扫描记录，`wiki_hits` 数组必须存在、允许为空；复用阶段 2 按 [分析工位 3](../deep-analysis/SKILL.md#工位-3wiki-稀疏激活门与-okf-v03-消费核对) 与 `04 §3` 完成的预封签核对及原卡采纳／排除依据（跨会话恢复时读取前 `1..100` 行覆核 `wiki_scan`，未完整时顺延读完该段）。对新封存场次（`sales_date >= 2026-11-27`，历史 `< 2026-11-27` 旧卡只读豁免），凡 `wiki_scan.matched >= 3` 必须核验 `exploration_mode`（`bayes_ucb|contextual_ts`）、`context_bucket`、`residual_selected` 与 `shadow_candidates`（须为 `[{page, direction}]` 结构化对象数组，禁纯字符串列表）四键齐全，缺项退回阶段 2 原卡补齐。`matched` 是路由匹配数，不要求等于采纳项数；缺扫描、缺核对或用空数组掩盖缺证仍退回分析工位；必要时只读原卡对应段，不重读全库或改判。
   - **防降级校验**：必含 `regime`、`market_vector`（含 `delta_w_late`、`delta_over_late`）、图谱基因、四维契约卡与十步实证（含四时点轨迹与首发/伤停核实，禁空洞占位）。任一不符按 `blocked` 拦截。
3. **推送**：全通过后落盘并直出唯一 8 列表 + 2 串 1（超 4000 字符用 `⬇️ 接下文` / `⬆️ 接上文` 拆条；原样保留分析卡的赛前、开球后发布或已知答案复演标签）。

## 4. 输入→输出与阻断示例（泛化占位，禁写历史队名）

### 4.1 输入契约卡节选（`data/{销售日}/cards/100001.yaml`）

```yaml
worker_receipt: { state: "completed", matchId: "100001", evo_task_id: "task_demo_01", db_sha256: "DEMO_SHA256", ontology_version: "ontology_v10" }
announce:
  comprehensive_assessment:
    match_header: "周日001 | 100001 | 主队A vs 客队B | 开球 MM-DD HH:MM"
    picks: { 1x2_primary: "平", 1x2_secondary: "负", ah: "[+1] 让胜", total_goals: "1球 / 2球", ou: "小2.5" }
    oo_epc_probabilities: "胜 24.84% / 平 22.91% / 负 52.25%（平博177）"
    poisson_status: "暂停（未算）"
  memory_summary:
    card_version: 3
    identity: { matchId: "100001", league: "示例甲", homeTeam: "主队A", awayTeam: "客队B", kickoffTime: "MM-DD HH:MM" }
    regime: { ah_tier_and_refund: "客让(-0.5) ; full_refund", ou_tier: "中性(2.5)" }
    market_vector: { delta_w_late: "+0.14", delta_over_late: "+0.03" }
    wiki_scan: { table: "index.md#三", rows: 9, matched: 1 }
    wiki_hits: [] # 泛化结构示例未提供真实阅读与适用性证据；实际填写见分析工位 3
    data_ref: { constraints_failed: [], seven_tables_zero_truncation: true, task_completion: { status: "completed" } }
    ten_steps: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    falsifiers: [{ id: "F1", trigger: "平博47客让-0.5水跌破<=0.82", deadline: "按本次反证约定填写实际核验截止时间（ISO-8601，带时区）" }]
```

### 4.2 正常交付输出（8 列表 + 2 串 1）

直接复用 §2 表头；单行示例与表底 2 串 1：
```markdown
| 周日001 MM-DD HH:MM 🟢临盘终审 | [主队A vs 客队B](https://polymarket.com/event/league-home-away-yyyy-mm-dd) | 首选：**平局**｜次选：**客胜** | **[+1] 让胜** | **1球 / 2球** | 胜 24.84% / 平 22.91% / 负 52.25% | 【初盘】客让半球0.79 →【中盘】客水0.93，主胜欧指下跌 →【临盘】抬客胜送水，防主队拿分 | [主队A vs 客队B](https://polymarket.com/event/league-home-away-yyyy-mm-dd) |

- 稳健 2 串 1：主队A vs 客队B 平局（4.08） × 主队C vs 客队D 胜（1.85）｜联合 11.74%
- 博高赔混投 2 串 1：主队A vs 客队B [+1]让胜（1.72） × 主队C vs 客队D 平局（3.12）｜联合 15.80%
```

### 4.3 停线阻断输出示例（`N=3` 但 `Count(cards)=2` 时禁发残表）

```markdown
⛔ 阶段 3 阻断报告（缺卡停线，禁发 8 列表 / 2 串 1）
- 场次：100003（主队E vs 客队F）｜阶段：阶段 3 热封存核验
- 最后动作：核验 cards/100003.yaml｜最后工具：read_file
- 错误类型：worker_receipt.state=ready_to_seal（未完结封卡）｜重试次数：0
- 处置：已退回阶段 2 执行官方 Task 完结与单卡热封存后再重进阶段 3。
```

## 5. 特殊场景与禁入红线

- **特殊场景**：追问已分析单场直接给该行，未分析转 `deep-analysis`；扩展亚盘/大小球/比分时仅出与 1X2 自洽比分；链接失败重试 1 次；停止时保留状态；零/单场按 §1.1。
- **红线**：不重做分析、不改首/次选/让球/点概率；不缩表、不拆两表、不漏 2 串 1；不伪造链接/回执/契约卡；禁写临时脚本或 `.txt` 中转。

## 6. 交接

```yaml
delivery:
  table: "唯一单张法定 8 列，N 行"
  parlay: "表底 2 串 1：按 §3.1 的资格与组数规则；不影响 N 场单场交付"
  links: "Polymarket 单场直达链接（优先复用 meta.md 第 9 列，缺项走 §1.2 官方 Gamma 补查）及状态"
  gate: "Count(进货) == Count(工单) == Count(推演) == Count(cards/{matchId}.yaml) == Count(交付行) == N"
  memory: "cards/{matchId}.yaml + meta.md(赛程 + 深度分析索引 + ## 推荐 + paper-application)"
  counts: {ingested: N, work_orders: N, analyzed: N, cards: N, delivered: N}
```
