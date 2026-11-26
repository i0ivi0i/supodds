---
title: "为 deep-analysis 与 sports-math 接入共形预测（LAC + Mondrian + ACI + Venn-Abers）全链路不确定性量化 - Plan"
type: feat
date: 2026-11-26
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# 为 deep-analysis 与 sports-math 接入共形预测（LAC + Mondrian + ACI + Venn-Abers）全链路不确定性量化 - Plan

## Goal Capsule

- **Objective:** 操作者与赛前/赛后系统在每场 1X2 推演中都能获得经有限样本数学校准、零未来函数污染、可复现的不确定性集合（单胆/双选/高熵全包）与平局欠覆盖预警，用以科学约束信心等级、触发冷平复核并自动把高熵混沌局挡在稳健 2 串 1 之外，同时保持 7 列表 N 场全量交付与庄家博弈主权不被死公式取代。
- **Means:** 扩展本地 `sports-math` MCP 新增纯 Python 零依赖共形预测与在线记账算子，建立 `data/conformal_calibration.jsonl` 唯一滚动校准账本，并以低侵入可选块接入 `deep-analysis`、`recommendation`、`post-review` 及 OKF v0.3 评估知识层（KTD1–KTD6）。
- **Authority:** `AGENTS.md` 硬闸门/硬习惯 > `.github/CONTRIBUTING.md` 11 条红线 > OKF v0.3 (`docs/specs/OKF-SPEC-v0.3.md`) > 本计划。
- **Execution Profile:** `code`（含外部本地 MCP 服务 `~/.gemini/services/sports-math/` Python 代码与单测、主仓校准账本冷启动、四大工位规约增量接线、OKF Wiki 评估卡新建与 Graphify 同步）。
- **Stop Conditions:**
  1. `conformal_predict_1x2` 出现未来函数泄漏（同日未完场或晚于 `cutoff_time` 的赛果进入校准窗）或 `n_cal < 20` 时伪造分位数/预测集合；
  2. 任一新增规则将共形预测变成胜负方向一票否决死公式、缩减 7 列表行数，或向 `skills/` 引入球队名、7 位 `matchId`、未经检验的魔数硬阈值；
  3. `sports-math` 回归单测或 `validate.py --strict` 出现任一失败/错误/警告，或除只追加账本 `skills/deep-analysis/wiki/log.md` 外任一新建/修改文档体积 `>= 46,080 B`；
  4. 在未获主人明确“提交git”指令前执行 `git commit`、`git push` 或分支改写（含主仓与 `~/.gemini/services/sports-math/` 两仓）。
- **Owner / Handoff:** 计划获主人确认并授权执行后按 U1–U6 落地；MCP 新工具须重启/刷新 `sports-math` MCP 服务后完成在线工具冒烟验收。

---

## Product Contract

### Summary

为现有足球倍率推演流水线补齐“可校准不确定性量化”缺失拼图：在 `~/.gemini/services/sports-math/server.py` 新增 `conformal_predict_1x2` 与 `conformal_record_outcomes` 两个纯 Python MCP 工具，构建由本仓既有 64 张赛前实盘契约卡冷启动、并由 `post-review` 赛后增量滚更的唯一校准账本 `data/conformal_calibration.jsonl`，随后低侵入接入 `deep-analysis`、`recommendation` 与 OKF v0.3 `evaluation/` 知识层。基于本仓近 11 天 64 场真实卡片的严格时间外推（`N_eval=38`，零未来函数）实测，`α=0.20` 确定性 LAC 已可将高稳局与高雷局有效劈开：`|C|=1`（22 场）双选覆盖率达 `90.9%`、`|C|=2`（6 场）为 `83.3%`，而 `|C|=3` 高熵局（10 场）首选命中骤降至 `30.0%`、双选覆盖跌至 `40.0%`，同时暴露纯边际 LAC 平局覆盖偏低（`18%–27%`）的结构短板，本方案借 Mondrian 类别预警与 ACI 在线滚更予以补全。

### Problem Frame

1. **信心与稳健串关缺少数学覆盖保证：** 现行高/中/低信心与 2 串 1 核心胆筛选主要依赖定性规则与人工对质，无法对给定误覆盖率 $\alpha$ 给出可验证的不确定性集合大小 `|C|` 与历史边际覆盖反馈。
2. **主流 APS 在 `K=3` 足球胜平负下失效：** 对本仓 64 场实盘卡片测算表明，不加随机化的确定性 APS 在 `α=0.20` 下有 `60/64`（`93.8%`）退化为 `{胜,平,负}` 全包废集合，而随机化方案会破坏契约卡审计的可复现性。
3. **平局欠覆盖与赛程分布漂移并存：** 纯边际共形分位数受主客胜高频项主导，在足球三分类中系统性低估平局覆盖率，且杯赛/联赛切换与伤停波动破坏样本可交换性。
4. **严禁心算与零脚本红线：** 按 `AGENTS.md §一/§四` 与 `.github/CONTRIBUTING.md` 第 1 条，概率校准、分位数与保序回归计算禁止交由大模型心算，也不得在主仓倾倒临时脚本，必须全部下沉至 `sports-math` MCP 确定性执行。

### Key Decisions

- **四层一步到位全量上线方案 A** *(session-settled: user-directed — chosen over 仅做算力与 Wiki 的灰度影子版: 用户明确要求直接完整落地至 `deep-analysis` 与全链路并要求 `ce-plan` 成案)* — Governs R1, R2, R3, R4, R5, R6, R7, R8, R9, R10
- **纯 Python 零依赖共形引擎归口 `sports-math` MCP** *(session-settled: user-approved — chosen over 引入 `MAPIE`/`scikit-learn` 重依赖或在主仓写散装脚本: 延续 `sports-math` 零第三方数学依赖风格，严守 `AGENTS.md` 零临时脚本红线)* — Governs R1, R2, R3, R4

### Requirements

#### 算力层与防泄漏边界（`sports-math` MCP）

- R1. 在 `~/.gemini/services/sports-math/server.py` 新增纯 Python 工具 `conformal_predict_1x2`，基于输入三端概率 `probs`（支持 `[h, d, a]` 归一化或百分制自动识别并校验正数）、目标名义误覆盖率 `alpha`（默认 `0.20`）、滚动校准窗上限 `window_size`（默认近 `150` 条因果有效样本）与绝对路径 `ledger_path`，确定性输出 LAC 预测集合 `prediction_set`（`["H"|"D"|"A"]`）、集合大小 `set_size`（`1|2|3`）、不确定性分级 `tier`（`HIGH_CONVICTION` / `DUAL_NEEDED` / `HIGH_ENTROPY_NO_PARLAY`）、边际分位数 `q_hat_lac`、ACI 当前生效水平 `alpha_t`、Mondrian 类别条件信息（含 `draw_under_coverage_alert` 布尔标记，仅当 `n_D >= 15` 启用）、Inductive Venn-Abers 边际 PAV 校准区间 `[p_low, p_high]`（仅当有效校准样本 `n_cal >= 50` 启用，采用 Laplace $m=1$ 平滑保证严格落于 `(0, 1)` 且说明三项区间独立求解不强制和为 `1.0`，否则诚实标 `unready`）及原始 `status`；当有效历史样本 `n_cal < 20` 时必须显式返回 `status: "insufficient_calibration"` 且 `set_size: null`，严禁伪造分位数。若传入相对 `ledger_path` 且环境变量 `SPORTS_MATH_CONFORMAL_LEDGER` 未设，直接返回 `INVALID_LEDGER_PATH` 结构化错误。
- R2. `conformal_predict_1x2` 必须实施严格因果时间隔离：调用方传入 `cutoff_time`（ISO-8601 带时区，对应 `evidence_cutoff_at`）或 `cutoff_sales_date`（`YYYY-MM-DD`），算子仅截取严格早于截断边界且已完场的近 `window_size` 条历史校准记录（`kickoff_at <= cutoff_time - 3h`；缺精确 `kickoff_at` 时退回 `sales_date < cutoff_sales_date`），100% 剔除同日未开赛、进行中及未来日期记录与标记 `known_answer_replay=true` 的事后重演记录。
- R3. 新增幂等回写工具 `conformal_record_outcomes`，接收赛后完场批次列表 `records`（含 `match_id`, `sales_date`, `kickoff_at`, `league`, `probs`, `outcome`, `source_card`, `cutoff_time`, `known_answer_replay` 及可选冻结赛前 `alpha_t` 与 `prediction_set`）与 `ledger_path`，校验并拒绝 `known_answer_replay=true` 或非法赛果，按 `(sales_date, kickoff_at, match_id)` 确定性升序处理并用 `match_id` 全局去重追加；当 `n_cal < 20` 时固定写入 `covered_lac: null` 且保持 `alpha_used = alpha_target` 不更新 ACI；当 `n_cal >= 20` 时优先按冻结赛前 `prediction_set` 判定 `err_t`（缺省时仅以 `< kickoff_at - 3h` 严格因果回放判定），并按 Gibbs & Candès (2021) ACI 更新单调步长 $\alpha_{t+1} = \text{clip}(\alpha_t + \gamma(\alpha_{\text{target}} - \text{err}_t), 0.10, 0.40)$（默认 $\gamma = 0.05$，下限 `0.10` 防连冷锁死），写入每行并按时间重排后通过同目录临时文件原子替换落盘。

#### 校准账本与冷启动数据管线

- R4. 确立 `data/conformal_calibration.jsonl` 为全仓唯一滚动校准账本（SSOT），避开被 `.gitignore` 忽略的 `data/.build/` 且由 `data/` 已放行追踪；在 `~/.gemini/services/sports-math/server.py` 提供幂等 CLI 子命令 `--bootstrap-ledger` 与 `--verify-ledger`，从主仓 `data/*/cards/*.yaml` 与同日 `meta.md`（兼容 `journal.md` 完场 provenance 行）确定性冷启动生成，以结构化字段校验赛前界限（严格满足 `odds_cutoff < kickoffTime` 且排除 `analysis_phase != "prematch"` 或 replay 标志，禁止用原始子串 `'事后审计'` 误杀含 Wiki 章节锚点的有效卡），按 `(sales_date, kickoff_at, match_id)` 升序排列、`match_id` 去重、支持双跑哈希一致复现。

#### 推演、串关与复盘规约接线

- R5. 在 `skills/deep-analysis/SKILL.md` 工位 2.1 内联 MCP 签名表与工位 2.3 增列 `conformal_predict_1x2` 调用规范（显式传入 `{当前项目绝对路径}/data/conformal_calibration.jsonl` 与 `evidence_cutoff_at`）：每场在 `devig_oo_epc_batch` 取得平博（`cid=177`）或非体彩共识基准三端概率后紧跟调用 1 次（单场工具总预算保持 `<= 25`）；工位 3 步骤 9/10 接入集合分级参考：`tier == "HIGH_ENTROPY_NO_PARLAY"`（`|C|=3`）须写入 `doubts`/`risks` 并将 `confidence` 上限封顶为「中」；`mondrian.draw_under_coverage_alert == true` 须在步骤 9 显式触发一次平局三端冷平复核，严禁将任何共形输出写成胜负方向一票否决死阈值。
- R6. 在 `skills/deep-analysis/references/03-裁决与交接.md` §3.2 增设向后兼容的可选共形字段：在 `announce.memory_summary.decision.conformal` 记录完整块（`status`, `method`, `alpha_target`, `alpha_t`, `n_cal`, `prediction_set`, `set_size`, `tier`, `q_hat_lac`, `mondrian_draw_alert`, `venn_abers_status`, `venn_abers_p_range`），同时在 `comprehensive_assessment`（前 35 行内）与 `final_answer.verdict` 透出紧凑字段 `conformal_tier` 与 `conformal_set_size`（守住 `final_answer <= 3 KB`）；历史旧卡缺此块仍可通过验签；Worker 与主会话严禁在推演上下文裸读 `data/conformal_calibration.jsonl` 全文。
- R7. 在 `skills/recommendation/SKILL.md` §3.1 第 3 条将从阶段 2 紧凑回执（`final_answer.verdict.conformal_tier` 或恢复读取的 `comprehensive_assessment.conformal_tier`）读到的 `HIGH_ENTROPY_NO_PARLAY`（`|C|=3`）纳入「稳健 2 串 1」与「次稳对冲 2 串 1」核心胆硬排除条件，仅允许留在单场 7 列表及表底「博高赔混投」备选且不重复复用；在可组串场次充足时，稳健 2 串 1 优先吸收 `HIGH_CONVICTION`（`|C|=1`）且无高危标记场次；7 列表本身严守 `Count ≡ N` 不缩表。
- R8. 在 `skills/post-review/SKILL.md`、 `skills/post-review/references/01-论文与庄家复盘.md` 与 `skills/post-review/references/02-报告与记忆.md` 步骤 3.6 接入赛后共形反馈：每次真实完场结算（排除 `cancelled`、`[赛前未推演/不可评分]`、非赛前阶段及已知答案重演）后，在计算 Brier/CORP 时单次批量传入 `{当前项目绝对路径}/data/conformal_calibration.jsonl` 调用 `conformal_record_outcomes` 追加当日完场记录，并在复盘报告的概率打分行附带 `ACI α_t / 原始 OO-EPC 覆盖 vs 我方推荐覆盖` 双轨摘要（严格只作为过程监控，严禁跳过 Aiyer 过程审计或 CORP 分解）。

#### 评估知识沉淀与图谱验证

- R9. 新建 OKF v0.3 评估概念卡 `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md`（`type: Concept`，不写 `verified[]`，体积 `< 46,080 B`，全篇遵守 H2 零队名/零场次 ID/零魔数边界），收录 Sadinle et al. (2019) LAC、Romano et al. (2020) APS、Vovk (2005) Mondrian、Gibbs & Candès (2021) ACI 与 Vovk & Petej (2014) Venn-Abers 的数学定义、本项目 APS 退化实证边界与 `conformal_predict_1x2` 工程定位，显式标明文献条目依据公开 arXiv/DOI 元数据建立且未做本地 PDF 逐页物理原句核验（诚实证据链）；同步更新 `skills/deep-analysis/wiki/evaluation/index.md`、`skills/deep-analysis/wiki/index.md` §五、`skills/post-review/references/01-论文与庄家复盘.md` §1 触发矩阵与 `skills/deep-analysis/wiki/log.md`。
- R10. 全部改动通过 `~/.gemini/services/sports-math` Python 单元测试、`validate.py --strict`（`0 errors, 0 warnings`）、`git diff --check`、H2 卫生扫盘以及 Graphify 官方宿主模型 `/graphify . --update` 增量同步验证。

### Acceptance Examples

- AE1. **正常赛前校准与高稳单胆输出：** Given `data/conformal_calibration.jsonl` 含 `>= 20` 条早于当前 `cutoff_time` 的完场记录，When `deep-analysis` 在工位 2.3 传入平博 OO-EPC 概率 `[0.66, 0.20, 0.14]` 与 `cutoff_time` 调用 `conformal_predict_1x2`，Then 工具返回 `status: "ok"`、`|C| = 1`、`tier: "HIGH_CONVICTION"`、有效区间 `venn_abers`（当 `n_cal >= 50` 时），且契约卡 `decision.conformal` 完整记录返回字段，`recommendation` 允许其进入稳健 2 串 1 候选。
- AE2. **高熵混沌局限流与串关隔离：** Given 同场平博概率分散使 `conformal_predict_1x2` 返回 `prediction_set: ["H", "D", "A"]` 与 `tier: "HIGH_ENTROPY_NO_PARLAY"`，When `deep-analysis` 裁决落槌并交付 `recommendation`，Then 该场仍保留于 7 列表第 `i` 行（`Count ≡ N`），`decision.confidence` 最高标为「中」并在 `risks` 注明高熵全包，且 `recommendation` 将其排除出稳健/次稳 2 串 1 核心胆。
- AE3. **Mondrian 平局欠覆盖预警复核：** Given 历史校准池平局实测条件覆盖率低于 `1 - alpha - 0.15` 触发 `mondrian.draw_under_coverage_alert: true`，When `deep-analysis` 执行步骤 9，Then 推导文本显式呈现一轮平局三端对比与支撑/排伪检查，不直接强迫推平，而是确保冷平未被边际概率机械抹杀。
- AE4. **小样本与事后重演防污染：** Given 传入严格早于 `cutoff_time` 的历史样本仅 `12` 条（`< 20`），When 调用 `conformal_predict_1x2`，Then 返回 `status: "insufficient_calibration"` 且 `set_size: null`；Given `post-review` 误传 `known_answer_replay: true` 至 `conformal_record_outcomes`，Then 工具拒绝写入该条并返回显式跳过诊断，账本保持原样。

### Scope Boundaries

- **不触碰既有受保护范围：** 严禁修改 `AGENTS.md`、既有 11 张 `skills/deep-analysis/wiki/playbooks/*.md`、`skills/deep-analysis/wiki/index.md` §四（7 条待验证假设池）、`skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md` 的 26 篇原典总计数与 `data/2026-*/*.db` / `cards/*.yaml` 历史原件。
- **不写主仓临时脚本：** 主仓根目录或 `scripts/` 不新增任何 `.py/.ps1/.js/.bat/.sh` 临时脚本或 `tmp_*`/`.txt` 中转文件；共形算力与账本冷启动工具全部封装于外部 `~/.gemini/services/sports-math/` 服务仓内。
- **严禁未授权 Git 动作：** 主仓与 `~/.gemini/services/sports-math/` 均停留工作区未提交状态，等待主人明示 `提交git`。

#### Deferred to Follow-Up Work

- 若主人后续希望将 Sadinle (2019)、Romano (2020)、Gibbs & Candès (2021)、Vovk & Petej (2014) 等共形论文正式纳入 `26 篇 → 30 篇` 学术总矩阵并沉淀逐字英文物理页码原句，须另行下载 PDF 原件至桌面只读档案后再独立立项补录，不在本次直接篡改 26 篇逐页核验矩阵。

### H1 Academic & Open-Source Triage Baseline

| 方法 / 项目 | 权威来源 | 核心机理与本仓实证表现 | 可借鉴之处 | 不适用本系统之处 | 本次取舍 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **LAC (Least Ambiguous Classifier)** | Sadinle, Lei & Wasserman (2019), *JASA* 114(525) / `arXiv:1609.00451` | 非一致性分数 $s=1-\hat{p}_y$；本仓 38 场严格外推下 `α=0.20` 有效分化 `|C|=1/2/3`（双选覆盖 `90.9% / 83.3% / 40.0%`） | 确定性零随机化、最小预期集合体积、与 OO-EPC 三端概率无缝对接 | 纯边际分位易令低频平局类（实测 `18%–27%`）欠覆盖 | **采用为主核** |
| **APS / RAPS** | Romano, Sesia & Candès (2020), *NeurIPS* / `arXiv:2006.02544` | 按降序累积概率构造集合；本仓 `K=3` 不随机化实测 `60/64`（`93.8%`）全包 | 多分类自适应思路清晰，揭示 `K=3` 边界陷阱 | 随机平滑破坏契约卡复现；确定性版集合几乎恒为 3 失去分辨力 | **弃作主核**（仅入 Wiki 反证） |
| **Mondrian CP & SSBC** | Vovk (2005) / Zwart (2025) `arXiv:2509.15349` | 按类别 `{H, D, A}` 分桶检验条件覆盖；小样本用 Beta 修正提示有限样本波动 | 精准捕捉足球平局系统性欠覆盖，触发步骤 9 冷平复核 | 当前平局实测 `n_D=18`，分桶直接硬出集合方差大 | **采用作平局预警信号**（`n_D >= 15` 启用） |
| **ACI (Adaptive Conformal Inference)** | Gibbs & Candès (2021), *NeurIPS* / `arXiv:2106.00170` | 赛后在线反馈 $\alpha_{t+1}=\alpha_t+\gamma(\alpha-\text{err}_t)$ 跟踪覆盖漂移 | 抵抗跨联赛/杯赛分布漂移，且与本仓 `regime-drift-cpa-eprocess.md` 同源互补 | 仅保长期边际覆盖均值，不保单场命中 | **采用作赛后滚更层**（写入 `post-review`） |
| **Venn-Abers + 开源参照** | Vovk & Petej (2014) `arXiv:1211.0025` / `ptocca/VennABERS` / `MAPIE` | 对 1-vs-rest 得分运行双 PAV 保序回归，输出多概率校准区间 $[p_0, p_1]$ | 与本仓 `corp-calibration-decomposition.md` 共用 PAV 基座，区间宽直接度量认知不确定性 | `MAPIE` 依赖重型 `scikit-learn`；`n_cal < 50` 时 PAV 区间易过宽 | **纯 Python 轻量化重写进 `sports-math`**（`n_cal >= 50` 解锁） |

---

## Planning Contract

### Key Technical Decisions

- KTD1. **选用确定性 LAC 作为集值预测主核并明文放弃 APS：** 实证表明足球 `K=3` 下确定性 APS 于 `α=0.20` 有 `60/64` 退化为全包而失去筛选意义，而随机化 APS 破坏契约卡与零 Shell 验签的可复现性；LAC 在保证 `|C|=1/2/3` 清晰分层的条件下 100% 确定可复现 *(session-settled: user-directed — aligns with Plan Option A)*。
- KTD2. **双层补偿平局欠覆盖与时序漂移（Mondrian 预警 + ACI 滚更）：** 针对本仓实测边际 LAC 平局覆盖 `18%–27%` 的现象，不强行用大方差类条件硬覆盖三端排序，而是当 `n_D >= 15` 且平局条件覆盖低于 `1 - alpha_t - 0.15` 时抛出 `mondrian_draw_alert` 驱动 `deep-analysis` 步骤 9 三端复核，同时在 `post-review` 用 ACI（$\gamma=0.05$）按场滚更 $\alpha_t$ 抵抗联赛/杯赛漂移。
- KTD3. **纯 Python 零外部依赖合入 `sports-math` MCP 并托管冷启动：** 在 `~/.gemini/services/sports-math/server.py` 用 Python 标准库（`bisect`/`math`/`json`/`datetime`）实现 LAC、Mondrian、PAV Venn-Abers 与 ACI，不引入 `numpy`/`scikit-learn`/`MAPIE`，保证子毫秒执行并彻底消除大模型心算及主仓临时脚本 *(session-settled: user-approved — consolidated math in `sports-math` MCP)*。
- KTD4. **校准账本选址 `data/conformal_calibration.jsonl` 而非 `data/.build/`：** 实查 `.gitignore` 第 56 行明确忽略 `data/.build/`，且主仓既有 64 张卡片每日结果需要随代码版本化审计追踪，故将 SSOT 账本定位于 `data/conformal_calibration.jsonl`（默认不纳入 `.graphifyignore` 排除外的图谱节点，受 `data/` 整目录屏蔽保护不会被 Graphify 当代码文档误抓）。
- KTD5. **跨仓调用强传绝对工作区路径：** `sports-math/server.py` 作为用户级 stdio MCP 运行且 `mcp_config.json` 未锁定项目 `cwd`，故推演与复盘内联签名必须像 `evo-semantic`/`graphify` 一样显式传入 `{当前项目绝对路径}/data/conformal_calibration.jsonl`（同时保留环境变量 `SPORTS_MATH_CONFORMAL_LEDGER` 作可选回退）；算子收到未设环境变量的相对路径时直接报 `INVALID_LEDGER_PATH`，且缺 `cutoff_time` 与 `cutoff_sales_date` 时拒算以堵死未来函数通道。
- KTD6. **Wiki OKF 诚实未页审边界：** 4 篇共形原典当前尚未下载本地 PDF 原件，故新建 `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md` 严守 OKF v0.3 诚实原则（不写 `verified[]`，不虚构物理 PDF 页码与逐字原句，仅引永久 arXiv/DOI URI 与精确数学公式，不更改 26 篇既核矩阵计数）。

### High-Level Technical Design

```mermaid
flowchart TB
  Cards["历史 cards/*.yaml + meta.md 完场比分"] -->|"U2: --bootstrap-ledger 冷启动"| Ledger["data/conformal_calibration.jsonl (SSOT)"]
  PostReview["post-review 步骤 3.6 赛后完场对账"] -->|"U4: conformal_record_outcomes (去重+ACI滚更)"| Ledger
  DeepAnalysis["deep-analysis 工位 2.3 (OO-EPC 8核概率 + cutoff_time)"] -->|"U3: conformal_predict_1x2 (严格筛选 t < cutoff)"| SportsMath["sports-math MCP (纯Python LAC/Mondrian/PAV)"]
  Ledger -->|"只读历史校准窗"| SportsMath
  SportsMath -->|"prediction_set, |C|, tier, draw_alert, VA区间"| ContractCard["cards/{matchId}.yaml (decision.conformal)"]
  ContractCard -->|"|C|=3 限流信心封顶 + 串关隔离"| Rec["recommendation §3.1 7列表与2串1"]
```

| 数据载体 | 核心字段定义 | 写入方与读取方 | 不变式与边界 |
| :--- | :--- | :--- | :--- |
| `data/conformal_calibration.jsonl` | `match_id`, `sales_date`, `kickoff_at`, `league`, `probs` (`[h,d,a]`), `outcome` (`H\|D\|A`), `lac_score`, `alpha_target`, `alpha_used`, `covered_lac`, `source_card` | 写入：`--bootstrap-ledger` / `conformal_record_outcomes`；读取：`conformal_predict_1x2` | 每行唯一 `match_id`；按 `(sales_date, kickoff_at, match_id)` 升序；禁写 `known_answer_replay`；大模型推演时禁直读全文 |
| `conformal_predict_1x2` 返回 JSON | `status`, `n_cal`, `alpha_target`, `alpha_t`, `q_hat_lac`, `prediction_set`, `set_size`, `tier`, `mondrian` (`{class_counts, class_cov, draw_under_coverage_alert}`), `venn_abers` (`{status, intervals_1x2}`) | 输出：`sports-math` MCP；消费：`deep-analysis` 工位 2.3/步骤 9 & `03-裁决与交接.md` | `n_cal < 20` 返 `insufficient_calibration`；缺 `cutoff_time` & `cutoff_sales_date` 报错拒算 |
| `decision.conformal` (可选 YAML 块) + 紧凑透出字段 | `status`, `method`, `alpha_target`, `alpha_t`, `n_cal`, `prediction_set`, `set_size`, `tier`, `q_hat_lac`, `mondrian_draw_alert`, `venn_abers_status`, `venn_abers_p_range`；并在 `comprehensive_assessment` 与 `final_answer.verdict` 透出 `conformal_tier`、`conformal_set_size` | 写入：`deep-analysis`；验签/消费：`03` / `recommendation` | 仅在 `status=="ok"` 时填全，否则保留 `status: "insufficient_calibration"` 诚实记录；缺省向后兼容旧卡 |

### Consumer Handoff Field Checklist

1. `skills/deep-analysis/SKILL.md` → `skills/deep-analysis/references/03-裁决与交接.md`：内联 `conformal_predict_1x2` 参数名（`probs`, `cutoff_time`, `cutoff_sales_date`, `alpha`, `window_size`, `ledger_path`）与 `cards/{matchId}.yaml` 中 `decision.conformal`、`comprehensive_assessment.conformal_tier/set_size`、`final_answer.verdict.conformal_tier/set_size` 逐一对齐。
2. `skills/deep-analysis/references/03-裁决与交接.md` → `skills/recommendation/SKILL.md`：§3.1 优先从 `< 2 KB final_answer.verdict`（或恢复路径前 35 行 `comprehensive_assessment`）读取 `conformal_tier`（精确枚举 `HIGH_CONVICTION` / `DUAL_NEEDED` / `HIGH_ENTROPY_NO_PARLAY`）与 `conformal_set_size`（`1|2|3`），免全量重读 `cards/*.yaml` 且保留 `final_answer <= 3 KB` 上限。
3. `skills/post-review/` → `sports-math/server.py`：`post-review` 传入 `conformal_record_outcomes` 的单条记录必须带 `match_id`, `sales_date`, `kickoff_at`, `league`, `probs`, `outcome`, `source_card`, `cutoff_time`, `known_answer_replay` 及可选冻结赛前 `alpha_t` 与 `prediction_set`，并保持 `02-报告与记忆.md` 唯一 7 列表头不变。
4. `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md` → `validate.py --strict` & `skills/post-review/references/01-论文与庄家复盘.md`：具备完整 OKF v0.3 Frontmatter（`type: Concept`, `status: stable`, `generated`, `sources[]`, `not[]`, 无 `verified[]`），并与评估目录及 `01` 触发矩阵双向对齐。

### Assumptions

- 主机环境运行 `sports-math` MCP 时具备读写 `data/conformal_calibration.jsonl` 所在工作区路径的本地文件权限。
- 当前本仓 64 张 `data/2026-11-15..25/cards/*.yaml` 仅按结构化赛前边界（`odds_cutoff < kickoffTime`、`analysis_phase == "prematch"` 且无 replay 标记）接入冷启动，早盘极少数 `odds_cutoff == kickoffTime` 边界卡及缺赛前完场对应记录将按 R4 严格排除不硬凑。
- 实施阶段 U1 改动 `~/.gemini/services/sports-math/server.py` 后，需在 U6 末尾由宿主重启/重连 `sports-math` MCP 服务方能执行在线工具冒烟测试。

### Risks & Dependencies

- **MCP 热重载依赖：** 已驻留内存的 `sports-math` MCP 进程在 `server.py` 修改后不会自动热重载新工具，U1 验证须先跑独立 `unittest` + 直接调用模块函数证明正确，并在 U6 提示重启/刷新 MCP 连接后执行在线工具调用。
- **平局小样本波动风险：** 本仓当前冷启动平局样本仅 `n_D = 18`（刚越过 `min_class_cal = 15` 门槛），Mondrian 平局条件分位数与覆盖率前期方差较大；因此计划将其硬约束为“预警触发三端冷平复核”，严禁直接作自动化强推平或一票否决。
- **跨仓边界风险：** `~/.gemini/services/sports-math/` 是独立 Git 仓库（`i0ivi0i/OO-EPC-MCP`），改动后须同样遵守“未经主人明示不执行 `git commit/push`”红线。

### Sequencing

按 `U1 → U2 → (U3 ∥ U4 ∥ U5) → U6` 顺序执行：U1 先落地 `sports-math` 确定性引擎与完整单测套件；U2 基于 U1 的 `--bootstrap-ledger` 产出并核验 `data/conformal_calibration.jsonl` 账本基线；U3（`deep-analysis` + `03` Schema）、U4（`recommendation` + `post-review`）与 U5（OKF 评估卡与索引日志）可并行改动；U6 执行全仓 OKF 严格校验、H2 防泄漏检查与 Graphify 宿主模型增量同步（并在 MCP 重连后验证在线 `conformal_predict_1x2`）。

---

## Implementation Units

### U1. Extend `sports-math` MCP with deterministic conformal prediction and ACI ledger tools

- **Goal:** 在零外部数学依赖前提下，为本地 `sports-math` MCP 增加经充分单测覆盖的 `conformal_predict_1x2` 与 `conformal_record_outcomes` 工具及 `--bootstrap-ledger` CLI 入口。
- **Requirements:** R1, R2, R3
- **Dependencies:** None
- **Files:**
  - Modify: `~/.gemini/services/sports-math/server.py`
  - Modify: `~/.gemini/services/sports-math/tests/test_server.py`
  - Modify: `~/.gemini/services/sports-math/README.md`
  - Modify: `~/.gemini/services/sports-math/pyproject.toml`（版本号 `1.1.1 -> 1.2.0`、keywords 补 `conformal-prediction`，并在 `[project.optional-dependencies]` 增列 `bootstrap = ["pyyaml>=6.0"]`）
- **Approach:**
  - 新增纯 Python 标准库类 `ConformalEngine`，封装：规范化时戳解析（无时区默认按 `+08:00` 解析后再转 UTC 比较）、相对 `ledger_path` 防护（环境变量未设时返回 `INVALID_LEDGER_PATH`）、近 `window_size`（默认 `150`）因果过滤与确定性 LAC 有限样本高分位 $\hat{q}=\text{sorted}[ \min(n-1, \lceil (n+1)(1-\alpha_t) \rceil - 1) ]$、基于最新 `alpha_used` 的 ACI 状态读取与批内按 `(sales_date, kickoff_at, match_id)` 升序更新（$\gamma=0.05$，`[0.10, 0.40]` 截断，且 `n_cal < 20` 记 `covered_lac: null` 不更新 `alpha_t`）、按 `{H, D, A}` 分类的 Mondrian 条件覆盖率计算（`n_D >= 15` 触发 `draw_under_coverage_alert`）以及纯 Python One-vs-Rest PAV 算法直接对全量 `n_cal >= 50` 因果校准点计算二元 Inductive Venn-Abers 边际区间 `[p_low, p_high]`（采用 Laplace $m=1$ 平滑保证严格 $0 < p_{\text{low}} \le p_{\text{high}} < 1$，并注明三项区间不强制和为 `1.0`）。
  - 注册 `@mcp.tool() def conformal_predict_1x2(...)` 与 `@mcp.tool() def conformal_record_outcomes(...)`；同时在 `server.py` `__main__` 分支增加 `--bootstrap-ledger`（函数内惰性 `import yaml`，缺失时明确报错引导）与 `--verify-ledger`（纯标准库核验行数、顺序、唯一 `match_id` 并打印 `LEDGER_OK <count>`），默认无参数仍运行 `mcp.run()`。
  - 在 `tests/test_server.py` 保留既有 4 条 OO-EPC 测试并新增 `TestConformalEngine` 测试类。
- **Test Scenarios:**
  1. *Happy path（充足样本 + LAC 集合分层 + Venn-Abers）：* 构造 60 条按日期递增的校准记录，分别输入高置信 `[0.72, 0.18, 0.10]` 与均势 `[0.35, 0.33, 0.32]`，验证输出 `status == "ok"`、`tier` 分别为 `HIGH_CONVICTION` 与 `HIGH_ENTROPY_NO_PARLAY`、`venn_abers.status == "ok"` 且每个结果满足 `0 < p_low <= p_high < 1`。
  2. *Strict causal temporal cutoff（防未来函数泄漏）：* 账本含同日尚未开球（距 `cutoff_time` 不足 3 小时）及未来日期记录且故意赋予极高残差 `0.99`，验证 `conformal_predict_1x2` 自动剔除这些记录并给出与无未来记录时比特一致的 `q_hat_lac`。
  3. *Small sample degradation（小样本诚实退化）：* 仅传入 19 条有效历史记录，验证返回 `status == "insufficient_calibration"`、`n_cal == 19`、`set_size is None` 且不抛异常。
  4. *Mondrian draw alert（平局欠覆盖预警）：* 构造 `n_D == 16` 且其中 12 场平局未被边际 LAC 覆盖，验证 `mondrian.draw_under_coverage_alert is True`。
  5. *Idempotent recording & ACI update & replay guard：* 对同一 `match_id` 连续两次调用 `conformal_record_outcomes`，验证账本行数仅增 1；传入 `known_answer_replay=True` 验证被拒收且返回跳过原因；验证乱序批次先按 `(sales_date, kickoff_at, match_id)` 重排再更新，连续未覆盖时 `alpha_t` 下调且始终落于 `[0.10, 0.40]`。
- **Verification:** `python -m unittest discover -s ~/.gemini/services/sports-math/tests -v` 全部通过（>= 10 个测试，0 failure/error），且 `server.py` 新增两处 `@mcp.tool()` 定义。

### U2. Bootstrap `data/conformal_calibration.jsonl` from historical pre-match cards

- **Goal:** 生成并验证包含本仓现有 64 张实盘卡片中所有合规赛前-完场配对记录的唯一定时校准账本 `data/conformal_calibration.jsonl`。
- **Requirements:** R4
- **Dependencies:** U1
- **Files:**
  - Create: `data/conformal_calibration.jsonl`
- **Approach:**
  - 执行 `python "$env:USERPROFILE\.gemini\services\sports-math\server.py" --bootstrap-ledger --repo-root . --output data/conformal_calibration.jsonl`：用 `yaml.safe_load` 兼容解析混排与单行流式 YAML `data/*/cards/*.yaml`，仅提取含真实赛前 OO-EPC 概率（`decision.probabilities` 或 `oo_epc_probabilities`）、结构化校验 `odds_cutoff < kickoffTime` 且 `analysis_phase == "prematch"`（不以原始子串 `'事后审计'` 过滤）、并能从同日 `meta.md`（回退 `journal.md` `[SCORE-PROVENANCE-GATE]` 行以兼容早期场次）一对一匹配到合法完场 `H:A` 比分的记录；按 `(sales_date, kickoff_at, match_id)` 升序回放（前 `n_cal < 20` 条置 `covered_lac: null` 且保持 `alpha_used = alpha_target`），写入 UTF-8 JSONL 并用 `--verify-ledger` 验真。
  - 验证重复执行两次生成内容的 SHA-256 哈希完全一致（确定性可复现），确认零重复 `match_id` 且每行严格早于后一天 `cutoff`。
- **Test Scenarios:**
  1. *Deterministic reproducibility：* 连续两次运行冷启动并比对文件 SHA-256，验证零漂移。
  2. *Integrity & ordering check：* 遍历 JSONL 验证行数 `>= 50`、`match_id` 唯一无重、`probs` 和约为 `1.0`、`outcome` 属于 `{"H","D","A"}`、时戳单调非降。
- **Verification:** `data/conformal_calibration.jsonl` 落盘，脚本校验输出 `UNIQUE_MATCH_IDS == LINE_COUNT >= 50` 且两次冷启动哈希一致。

### U3. Wire conformal calibration into `deep-analysis` workflow and contract card schema

- **Goal:** 将 `conformal_predict_1x2` 集成进赛前 Stage 2 Worker 的看数与裁决步骤，并将 `decision.conformal` 可选字段正式定型于唯一 Schema 文档。
- **Requirements:** R5, R6
- **Dependencies:** U1, U2
- **Files:**
  - Modify: `skills/deep-analysis/SKILL.md`
  - Modify: `skills/deep-analysis/references/03-裁决与交接.md`
- **Approach:**
  - 在 `skills/deep-analysis/SKILL.md` 工位 2.1 内联 MCP 签名列表第 5/6 位补充 `conformal_predict_1x2` 的 `ServerName="sports-math"` 精确调用模板（`ledger_path` 固定写 `"{当前项目绝对路径}/data/conformal_calibration.jsonl"`）；在工位 2.3 增加“紧跟 `devig_oo_epc_batch` 后以平博（或非体彩共识）概率及 `evidence_cutoff_at` 单次调用 `conformal_predict_1x2`（严禁裸读 `data/conformal_calibration.jsonl` 全文）”；在工位 3 步骤 9/10 写入 `|C|=3` 信心封顶「中」与 `mondrian_draw_alert` 触发冷平三端复核规则（明文声明不作胜负一票否决）。
  - 在 `skills/deep-analysis/references/03-裁决与交接.md` §3.2 `announce.memory_summary.decision` 内增列可选对象 `conformal`，并在 `comprehensive_assessment`（前 35 行）及 `final_answer.verdict` 透出紧凑字段 `conformal_tier`、`conformal_set_size`（总体积 `<= 3 KB`），说明字段映射与旧卡缺省兼容规则；确保 `SKILL.md` 与 `03` 均不超出 `46,080 B` 读取上限且既有 7 条生产 SQL 与四守恒定律完整保留。
- **Test Scenarios:**
  - *Execution note:* 本单元为纯指令/Schema 变更，测试场景通过静态字段与门禁结构核对验证：
    1. 检查 `skills/deep-analysis/SKILL.md` 同时包含 `conformal_predict_1x2`、`{当前项目绝对路径}/data/conformal_calibration.jsonl`、严禁直读 `conformal_calibration.jsonl` 与“不作一票否决”防死阈值条款，且单场工具预算与 `W1–W7` 完整留存。
    2. 检查 `skills/deep-analysis/references/03-裁决与交接.md` `decision.conformal` 与 Planning Contract 扁平 Schema 一致（含 `status`，映射 `mondrian.draw_under_coverage_alert -> mondrian_draw_alert`、`venn_abers.status/intervals_1x2 -> venn_abers_status/venn_abers_p_range`），且 `comprehensive_assessment` 与 `final_answer.verdict` 已透出 `conformal_tier`、`conformal_set_size`。
- **Verification:** `G3` 门禁实测关键字计数达标且两份文件均 `< 46,080 B`。

### U4. Wire high-entropy parlay gating into `recommendation` and feedback loop into `post-review`

- **Goal:** 在 `recommendation` §3.1 锁定高熵全包场次不得担任稳健 2 串 1 核心胆，并在 `post-review` 步骤 3.6 建立赛后真实完场追加记账与 ACI 汇报闭环。
- **Requirements:** R7, R8
- **Dependencies:** U1, U2
- **Files:**
  - Modify: `skills/recommendation/SKILL.md`
  - Modify: `skills/post-review/SKILL.md`
  - Modify: `skills/post-review/references/01-论文与庄家复盘.md`
  - Modify: `skills/post-review/references/02-报告与记忆.md`
- **Approach:**
  - 在 `skills/recommendation/SKILL.md` §3.1 第 3 条现有核心胆排除列表末尾并入从紧凑回执 `final_answer.verdict.conformal_tier`（或前 35 行 `comprehensive_assessment.conformal_tier`）读到的 `"HIGH_ENTROPY_NO_PARLAY"`（`|C|=3`），补充稳健 2 串 1 优先吸收 `HIGH_CONVICTION`（`|C|=1`）场次，保持法定 7 列表头、全量 N 行交付与高赔混投逻辑不被破坏。
  - 在 `skills/post-review/SKILL.md` 步骤 3.6、`references/01-论文与庄家复盘.md` 步骤 3.6 及 `references/02-报告与记忆.md` §2 概率打分行（`📈 概率打分`）补入：完场结算后对具冻结赛前概率且 `odds_cutoff < kickoffTime`、`analysis_phase == "prematch"` 的正式场次，单次批量传入 `{当前项目绝对路径}/data/conformal_calibration.jsonl` 与冻结 `prediction_set/alpha_t` 调用 `conformal_record_outcomes` 回写账本（严格跳过 `known_answer_replay`、未推演及取消场），输出 `ACI α_t / 原始 OO-EPC 覆盖 vs 我方推荐覆盖`，并补充 `01` §1 论文触发矩阵共形一行。
- **Test Scenarios:**
  - *Execution note:* 本单元为规约与流程接线，通过静态契约一致性核对验证：
    1. 核对 `skills/recommendation/SKILL.md` §2 法定 7 列表头逐字未改且 §3.1 含 `HIGH_ENTROPY_NO_PARLAY` 与 `HIGH_CONVICTION`。
    2. 核对 `skills/post-review/` 明确排除已知答案重演写入 `conformal_record_outcomes`，且不新增第二张交付表。
- **Verification:** `G4` 门禁实测全部关键字命中且修改文件均 `< 46,080 B`。

### U5. Author OKF v0.3 conformal evaluation concept card and update indices

- **Goal:** 按 OKF v0.3 规范沉淀共形预测与 Venn-Abers 的领域数学机制、本仓 APS 实测边界及反证条款至 `wiki/evaluation/`，同步更新索引与日志。
- **Requirements:** R9
- **Dependencies:** U1, U2
- **Files:**
  - Create: `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md`
  - Modify: `skills/deep-analysis/wiki/evaluation/index.md`
  - Modify: `skills/deep-analysis/wiki/index.md`
  - Modify: `skills/deep-analysis/wiki/log.md`
- **Approach:**
  - 新建 `conformal-prediction-and-venn-abers.md`：包含规范 `Concept` YAML frontmatter（不写 `verified[]`，`status: stable`，5 条权威 `sources[]` 使用真实 arXiv/DOI URI，3 条以上结构化 `not:` 边界涵盖“不可对 `K=3` 足球机械照搬未校准 APS”“不可忽略平局类条件欠覆盖”“不可用共形集合代替庄家三端方向裁决”），正文清晰区分论文原式与本仓样本外测算边界，诚实标注本卡文献基于公开 arXiv/DOI 元数据建立、尚未核对本地 PDF 逐页原句。
  - 在 `wiki/evaluation/index.md` 与 `wiki/index.md` §五 增列该评估卡单向指针，绝不修改 `wiki/index.md` §三 9 条路由与 §四 7 条待验证池、绝不更改 `26 篇` 既有总矩阵计数；在 `wiki/log.md` 顶部登记本轮建设摘要。
- **Test Scenarios:**
  - *Execution note:* 本单元为知识文档构建，通过 OKF 严格模式校验与 H2 防泄漏检测验证：
    1. 执行 `validate.py --strict` 验证新增评估卡及 `wiki/` 整包 0 error、0 warning。
    2. 检查新建卡片不含 `verified[]`、不含任何队名或 7 位 `matchId`、且显式包含未下载本地 PDF 原件的诚实证据声明。
- **Verification:** `validate.py "skills/deep-analysis/wiki" --strict` 输出 `44 files checked: 0 errors, 0 warnings`。

### U6. End-to-end validation, Graphify sync, and MCP smoke check

- **Goal:** 验证全量系统静态合规、H2/H3 红线零违背、Graphify 知识图谱零缩水增量更新，并在 MCP 服务刷新后完成在线工具冒烟实测。
- **Requirements:** R10
- **Dependencies:** U1, U2, U3, U4, U5
- **Files:**
  - Modify: `graphify-out/graph.json`（及生成产物 `graphify-out/GRAPH_REPORT.md`、`graphify-out/graph.html`、`graphify-out/manifest.json`）
- **Approach:**
  - 按 `Verification Contract` 串联执行 `G1`–`G6`。
  - 依照官方 Graphify Skill `/graphify . --update` 流程对本轮主仓新增/修改的 `.md` 文档执行宿主模型并行语义提取与 `build_merge` 无损导出（直接复用 `build_merge` 返回的图对象保留 `_replaced_sources`，严禁 `force=True`），清理临时文件并验证 `detect_incremental` 返回 `new_total=0, deleted=0`；`~/.gemini/services/sports-math/` 在独立路径不受主仓 `.graphifyignore` 影响。
  - U6 验收阶段以独立子进程启动 `~/.gemini/services/sports-math/server.py` stdio MCP 客户端执行 `conformal_predict_1x2` 端到端协议冒烟实测（确保 `G7` 可在当前会话内闭环），并在交付时提醒主人重载/刷新全局 `sports-math` MCP 连接后即可在后续推演会话中直接调用在线工具，全程不执行任何 `git commit/push`。
- **Test Scenarios:**
  1. *End-to-end verification sweep:* 执行 `G1`–`G6` 全部命令断言 0 失败。
  2. *Graphify lossless merge & query:* 增量合并后运行 `graphify query "conformal_predict_1x2 Venn-Abers Mondrian"` 确认新节点与跨文件引用边缘可检索。
  3. *Stdio MCP protocol smoke call:* 通过 stdio 客户端拉起最新 `server.py` 子进程，调用 `conformal_predict_1x2` 传入测试概率 `[0.65, 0.22, 0.13]`、合法 `cutoff_time` 与绝对 `ledger_path`，确认返回 `status: "ok"` 且与 `U1` 单测输出一致。
- **Verification:** `G1`–`G7` 全绿且主仓与 `sports-math` 仓 `git status` 干净清晰无临时垃圾文件。

---

## Verification Contract

| 门禁 | 覆盖单元 | Pre-Change Baseline（实测） | 校验命令与断言 | Expected Post-Change Output |
| :--- | :--- | :--- | :--- | :--- |
| G1 · MCP 引擎与单测 | U1 | `G1_conformal_in_server=0`；现有 `test_server.py` 4 个 OO-EPC 测试通过 | `python -m unittest discover -s "$env:USERPROFILE\.gemini\services\sports-math\tests" -v; (Select-String -Path "$env:USERPROFILE\.gemini\services\sports-math\server.py" -Pattern "def conformal_predict_1x2|def conformal_record_outcomes").Count` | 全部 `>= 10` 个单测 `OK`；方法定义计数为 `2` |
| G2 · 校准账本基线 | U2 | `G2_ledger_exists=False` | `(Test-Path "data/conformal_calibration.jsonl"); python "$env:USERPROFILE\.gemini\services\sports-math\server.py" --verify-ledger data/conformal_calibration.jsonl --min-rows 50` | `True` 且打印 `LEDGER_OK` 与行数 `>= 50`（零重复/严格升序） |
| G3 · 推演层接线 | U3 | `G3_deep_analysis_conformal=0`；`SKILL.md=25628 B`，`03=14310 B` | `(Select-String -Path "skills/deep-analysis/SKILL.md","skills/deep-analysis/references/03-裁决与交接.md" -Pattern "conformal_predict_1x2|decision\.conformal|conformal:").Count; (Get-Item "skills/deep-analysis/SKILL.md").Length; (Get-Item "skills/deep-analysis/references/03-裁决与交接.md").Length` | 命中计数 `>= 4`；两文件均 `< 46080` |
| G4 · 推荐与复盘接线 | U4 | `G4_rec_postreview_conformal=0`；`rec=17212 B`，`pr01=19220 B` | `(Select-String -Path "skills/recommendation/SKILL.md","skills/post-review/SKILL.md","skills/post-review/references/01-论文与庄家复盘.md","skills/post-review/references/02-报告与记忆.md" -Pattern "conformal_record_outcomes|HIGH_ENTROPY_NO_PARLAY|conformal-prediction-and-venn-abers").Count` | 命中计数 `>= 4`；`recommendation/SKILL.md` §2 7 列表头零改动 |
| G5 · OKF 知识包合规 | U5 | `G5_wiki_conformal_exists=False`；当前共 43 个文件 | `(Test-Path "skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md"); python "$env:USERPROFILE\.gemini\config\plugins\okf\skills\okf-generate\scripts\validate.py" "skills/deep-analysis/wiki" --strict` | `True` 且输出 `44 files checked: 0 errors, 0 warnings`；`playbooks/` 与 `wiki/index.md` §四零修改 |
| G6 · H2 与仓库卫生 | U3–U5 | 主仓当前分支 `main`，待检 | `git diff --check; git diff -- skills/ | Select-String -Pattern '^\+.*\b\d{7}\b'` | `git diff --check` 退出码 `0`；`skills/` 新增行无 7 位 `matchId` 泄漏 |
| G7 · 图谱与 stdio 冒烟 | U6 | 待 U5 新文档落地后更新 | `/graphify . --update` 后运行 `detect_incremental` 与 `graphify query "conformal_predict_1x2 Venn-Abers Mondrian"`；并经 stdio MCP 客户端子进程调用 `server.py` `conformal_predict_1x2` | `new_total=0 deleted=0`，图谱检索命中新卡与工具节点；stdio MCP 子进程调用返回 `status: "ok"` |

---

## Definition of Done

- **全局完成准则：** U1–U6 全部完成且 `G1`–`G7` 全量通过；无未授权 `git commit`/`push`；主仓根目录与 `data/.build/` 未残留任何临时脚本、测试碎片或 `.graphify_*` 中间文件。
- **分单元边界：** 严禁 `conformal_predict_1x2` 读取晚于 `cutoff_time` 的数据或替代三端胜平负博弈主权；严禁将 `|C|=3` 扩权为删除 7 列表行数的理由；严禁伪造 `verified[]` 或物理页码原句。
- **运维交接要求：** 执行完毕后须明确向用户指出两项待确认事项——（1）在宿主端重载/刷新全局 `sports-math` MCP 连接并执行 1 次在线工具抽验，以激活长驻服务中的两项新工具；（2）审阅本地工作区变更（含主仓与 `~/.gemini/services/sports-math/`）后按需下达 `提交git` 指令。
