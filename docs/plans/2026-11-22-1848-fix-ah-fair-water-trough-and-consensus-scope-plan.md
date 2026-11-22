# EvoOntology 官方自进化（`ontology_v9 -> v10`）与平手公允水／同盘谷点修复 PLAN

Created: 2026-11-22

## 1. 背景、官方架构定位与实锤根因

- **触发事实（官方触发器已就绪）**：经实查 `.evoontology/` 与 [EvoOntology 官方核心](https://github.com/ruc-datalab/EvoOntology)（本机已安装 `4c33f9b`）：
  - 当前激活本体 `ontology_v9`（`21 terms / 10 mappings / 20 relations / 20 constraints / 18 evidence`）自 `2026-11-15T09:27:22Z` `run_4` 发布后，已累积 **62 条合法新轨迹（其中 55 条 `completed`）** 且经过 **7.06 天**，`evolution_status` 已官方判定 **`evolution_due: true`**。
  - 回查 `2026-11-21` 英超周六015 真实轨迹 `task_ede71806c460432da0b3457660020d19`（`3003953.db`）与契约卡 `data/2026-11-21/cards/3003953.yaml`，**数据进货 21/21 与体彩 1129 隔离均无异常**，无需复活泊松/波胆。翻车由 **EvoOntology 官方定义的“Content + Tool”三维感知层缺失** 与 **Wiki 博弈层盲区** 共同导致：
    1. **Content/Schema 缺派生口径，导致公式算反**：`ontology_v9` 中 `term_euro_ah_conversion` 仅笼统描述 `177 vs 47`，缺少 `0.0` 平手盘/`-0.25`/`-0.5` 对称公允水派生关系（**己方概率作分母**：$w_{\text{fair}}(0.0,\text{主})=\pi_A/\pi_H$）与防倒算约束；同时 `wiki/features/asian-handicap-euro-mapping.md` §2.5 也漏列 `0.0` 通式，导致 Worker 算反成 `P_H/P_A=1.074`，把平博 `0.90`（比 `0.931` 更紧护主）误判成看衰主队 `-0.17`。
    2. **Tool/Mapping 缺 24h 临盘谷点时效边界**：`term_headfake_surge` 与 `Query #3/#4` 只按 `盘口 = 最新盘口` 搜最低水，未限定临盘 24h 相对窗口，把 **17 天前（`11-04 0.77`）** 与 **5 天前（`11-16 0.78`）** 远古旧水当成临盘谷点算出虚高 `delta_w_late = +0.13 / +0.09`。
    3. **Tool 返回 21 行裸数缺少流派聚合校验，导致看漏/看反**：官方 `trajectory.py` 对超过 `2,000` 字符的原始输出会截断轨迹摘要；`Query #2` 返回 21 行纯裸表让大模型肉眼数，Worker 漏看了 `21/21` 欧指主胜全低于客胜、且必发/立博/马会/Bwin/SNAI 全在降主赔或升客赔的事实，仅盯平博单家退水套用 `multi-book-consensus-collapse.md` 判负。
- **官方原则红线（`Eye & Camera Invariant` + `AGENTS.md` §5–§6）**：
  - `.evoontology` **只进化数据感知、语义口径、只读 SQL 聚合与硬约束**（`Terms / Mappings / Relations / Constraints / Evidence`），**严禁写入任何胜负结论或盘口战法**；
  - 所有文档与本体**不写任何队名、联赛、场次编号或偶发比分**（禁刻舟求剑）；**不加数据库表、不设一票否决魔数阈值、不复活泊松/波胆**；单文件 `< 46,080 B`；严格遵守官方 `evolve-ontology` 四步状态机（**70/30 冻结切分、Validation Reserve 盲审、零负面回归**）。

---

## 2. 双轨协同架构（EvoOntology 负责“高速看全看准” + Wiki 负责“精准博弈”）

> **不修改**：`data/pipeline.md` 七表结构、`data/` 历史 `.db` 原件与历史 `cards/*.yaml`、`skills/match-scraper/`、`skills/recommendation/`（仅同步版本号示例）、`skills/post-review/`。

| 层级与目标（Repo 相对路径） | SSOT 唯一职责 | 核心修复动作（高速、零遗漏、防刻舟求剑） |
| :--- | :--- | :--- |
| **`.evoontology/versions/v9-c1 -> ontology_v10`**（`Content + Tool + Schema`） | 语义感知层唯一权威源（`resolve_semantics` + `execute_ontology_query`） | 1. **补齐公允水对称派生（`term_euro_ah_conversion` + 约束）**：明确 `0.0` 平手盘（$\pi_{\text{对手}}/\pi_{\text{己方}}$）、`-0.25`、`-0.5` 的己方概率作分母校验约束，并保留单批 `< 10 KB` 零 `output.txt` 溢出体积上限；<br>2. **收紧同盘谷点 24h 窗口口径（`term_headfake_surge` / `map_asian_handicap` / `map_over_under` / `constraint_handicap_movement_direction`）**：约束 `same_line_trough` 仅取距离 `l.最新时间 <= 24h`（`<= 1.0` 天）内的同盘谷点并暴露 `谷点距最新h`，隔离跨周远古旧水；<br>3. **新增 SQL 级方向计数聚合映射（防漏看/看反，`map_euro_odds` / `constraint_commercial_vs_sharp_anchor`）**：在不增加任何一次 MCP 调用的前提下，用 **SQL 窗口汇总列**直接吐出 `非体彩主低客高家数`、`初终与近 24h 升降方向统计(降主/升主/降客/升客)`，把“肉眼数 21 家方向”下沉给确定性 SQL。 |
| **`skills/deep-analysis/SKILL.md`**（Query #2/#3/#4 + 工位 3 指向） | 阶段 2 SQL 模板与操作入口（`< 46,080 B`） | 1. **Query #2 增高速防漏聚合（0 额外调用）**：利用窗口函数在现有 `<=21` 行直接附带**非体彩主低客高家数、初终与近 24h 降主/升主/降客/升客机构计数**（精简列名控行宽，确保 `truncated=false`）；<br>2. **Query #3 / #4 锁定 24h 同盘谷点窗口**：`same_line_peak` 与 `trough_candidates` 限定 `julianday(l.最新时间) - julianday(r.变盘时间) <= 1.0`，保留 `谷点距最新h`，并在亚盘输出露出同盘主水占优家数；<br>3. 更新卡模板与工位指引的 `ontology_version` 至 `ontology_v10`，单文件体积压在 `<= 45,500 B`。 |
| **`skills/deep-analysis/wiki/features/asian-handicap-euro-mapping.md`** | 欧亚公允水数学公式唯一定义源 | 在 §2.5 补全 `0.0` 平手盘（主 $\pi_A/\pi_H$、客 $\pi_H/\pi_A$）与 `-0.5` 半球盘的闭合公允净贴水通式，明确“对立面在分子、己方在分母”与 `w_actual < w_fair` 偏紧护主解释，核查 `#L262` 行号锚点稳定性。 |
| **`skills/deep-analysis/wiki/playbooks/multi-book-consensus-collapse.md`** | 均势/平半去泡沫与共识走弱唯一战法源 | 1. 严格区分**临盘从 `-0.25` 突发退 `0.0` 且失去亚盘低水优势** vs **早盘已稳定 `0.0` 且主流亚盘 `0.0` 主水持续低于客水、全市场欧指主胜低于客胜且符合 `0.0` 盘区间（`36%~40%`）**；<br>2. 在 `not:` 与表 3.1 明确必须联合欧陆哨兵（立博/威廉/澳彩/SNAI/马会）、交易所（必发）与全网 `h<a` 家数比三端对质，禁止仅凭平博单一初终位移推翻全市场低水主胜。 |
| **`skills/deep-analysis/references/03-裁决与交接.md` & `04-Worker可靠性协议.md`** | `W1–W7` 验签与版本指针唯一源 | 在 `W2`/`W7` 写入“谷点距最新 `<=24h` 核查”与“公允水己方分母防倒算校验”；同步 `04` 与 `recommendation/SKILL.md` 示范文本中的 `ontology_v9 -> ontology_v10` 指针（只改版本号字符，不动逻辑）。 |
| **`skills/deep-analysis/wiki/log.md`** | 知识与演化诚实留痕 | 记录本次官方 `run_5` 进化实测结果与三层修复验真摘要。 |

---

## 3. 按 EvoOntology 官方 `$evolve-ontology` 完整流程分步实施

### Step 0 & Step 1：冻结官方进化批次、70/30 切分与轨迹诊断（主窗口通过官方 MCP 驱动）
1. **检查并启动 `run_5`**：调用 `evolution_run_status` 确认无进行中任务后，调用 `start_evolution_run(parent_version="ontology_v9", profile="full", max_rounds=4)` 与 `confirm_trajectory_sources` 持久化轨迹来源（仅记录路径与范围，不复制文件）。
2. **70/30 严格时间切分**：将 `run_4` 断点（`task_562f4dff...`）之后的 55 条 `completed` 轨迹按时间升序切分为 **前 70%（38 条）Evolution Pool** 与 **后 30%（17 条）Validation Reserve**；**设计阶段严禁偷看 Validation Reserve 结论或答案**。
3. **归因诊断（Evolution Pool）**：对近期误判与截断轨迹定位到 `Content`（缺 `0.0` 公允水派生约束）、`Tool`（Query #3/#4 缺 24h 谷点边界 & Query #2 缺 SQL 流派聚合统计导致的看漏/截断）两条主机制。

### Step 2：构建 Candidate `v9-c1` + 协同落盘 `SKILL.md` / `wiki/` / `03`（≤ 2 固定复用 `kedaya/gpt-6.1-sol` 子代理）
1. **本体候选 `v9-c1`（主窗口通过官方 MCP 执行）**：
   - 调用 `begin_evolution_round(hypothesis=..., candidate_version="v9-c1")`；
   - 调用 `save_version(version="v9-c1", records=...)` 提交紧致优化后的 5 份 JSON（确保 3 批并发 `resolve_ontology_task` 仍保持 `< 10 KB` 内存直出、0 `output.txt` 溢出，且严格不写入任何战法结论或队名）；
   - 调用 `validate_semantics(version="v9-c1")` 确认 `passed: true, errors: []`（此时保持 `active.json` 仍指向 `ontology_v9` 不变！）。
2. **Wiki 与执行规约同步（复用 `Hooke` 与 `Archimedes` 2 个子代理，严格 disjoint write scope）**：
   - **`Hooke`（Wiki 层）**：更新 `features/asian-handicap-euro-mapping.md` 与 `playbooks/multi-book-consensus-collapse.md`（刷新 `generated.at`、保留原 `verified`、`0` 队名/`0` 场次号/`0` 死阈值，保护 `#L262` 等锚点）。
   - **`Archimedes`（工位与验收层）**：更新 `skills/deep-analysis/SKILL.md`（Query #2 流派方向聚合 + Query #3/#4 24h 谷点边界，控体积 `< 45,500 B`）与 `skills/deep-analysis/references/03-裁决与交接.md`（`W2/W7` 验签口径）。

### Step 3：Parent (`ontology_v9`) vs Candidate (`v9-c1`) 官方匿名 LLM Judge 门控与发布
1. **SQL 实库全量实测**：在 `2026-11-21` 全部 7 个 `.db` 上只读验证新版 `Query #1..#6` 全部 `truncated=false`、0 报错、方向统计与 24h 谷点精准无误。
2. **官方 Validation Reserve 匿名 A/B 评估**：从后 30%（17 条 Validation Reserve）抽样代表性赛前任务（涵盖均势盘、退盘、深盘、让球异动），在隔离 `v9` vs `v9-c1` 上匿名 A/B 比对并经独立裁判评估，确认 **`E_c == 0` 且 `W_c > W_p`、历史合格场景零回归**。
3. **官方发布与可视化**：
   - 调用 `record_evolution_evaluation` 写入规范 `gate_input`；
   - 调用 `accept_evolution(new_version="ontology_v10")` 自动校验、发布 `ontology_v10`、切换 `active.json` 并推进 `state.json` Checkpoint（`new_trajectories: 0, evolution_due: false`）；
   - 调用 `annotate_ontology_version(version="ontology_v10", ...)` 与 `finalize_evolution_run(open_browser=false)` 生成最新探索面板；
   - 同步更新 `SKILL.md` / `04` / `recommendation/SKILL.md` 中的版本号示例为 `ontology_v10`。

### Step 4：主窗口全库终验 + 无剧透隔离重推 015（不改写历史战报）
1. **静态与 OKF 全检**：`validate.py --strict` **41 files: 0 errors, 0 warnings**、`deep-analysis/SKILL.md < 46,080 B`、全仓 `0` 断链/错锚、新增内容 `0` 队名/`0` 场次ID/`0` 死阈值、`0` 临时脚本。
2. **无剧透隔离重推 015 与对照场次（仅内存输出，不改 `data/2026-11-21/cards/*.yaml`）**：
   - 绑定原 `3003953.db` 与原赛前截止 `2026-11-21T20:20:40+08:00`，按全新 `ontology_v10` + 新 SQL + 新 Wiki 跑完整 `resolve_ontology_task` + `execute_ontology_query` + `devig_oo_epc_batch` + 10 步推演（严禁读取 `meta.md` 完场比分与旧卡），验证是否自然算出 `0.0` 公允水 `0.931`、看清全市场主低水占优并得出**主胜核心方向**；同步复测 1 场对照场次（如 `3003952` 切尔西 1:4 利兹联）确认零回归；
   - 更新 `wiki/log.md`，明确标注属于已知原结果背景下的机制复验与官方 `run_5` 晋升实录，检查 `git diff --check`，向主人交卷等待提交授权。

---

## 4. 完成标准（Done）

- 官方 `evolve-ontology` `run_5` 闭环完成并经独立匿名 Judge 门控晋升 **`ontology_v10`**（`validate_semantics` 通过、70/30 切分合规、`.evoontology` 零战法注入）；
- `Query #2` 具备 SQL 级非体彩主客占优/流派方向聚合计数（防看漏/看反），`Query #3/#4` 锁定 24h 同盘谷点窗口并露出 `谷点距最新h`，7 个 `.db` 实跑 `truncated=false` 且 `SKILL.md < 46,080 B`；
- `asian-handicap-euro-mapping.md` 与 `multi-book-consensus-collapse.md` 修复 `0.0` 公允公式与均势护主边界，`validate.py --strict` 维持 `0 errors, 0 warnings`；
- 隔离复推 `3003953` 自然命中主胜且对照场次无回归，未改写历史 `.db` 与 `2026-11-21` 历史契约卡。
