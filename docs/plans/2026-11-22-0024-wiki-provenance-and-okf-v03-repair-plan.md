# Wiki 原典保真修复与 OKF v0.3 合规治理 PLAN

Created: 2026-11-22

## 1. 目标与问题框架

- **核心问题**：前序按 [随机抽查 Wiki PLAN](2026-11-21-2310-随机抽查wiki-plan.md) 执行全库 0 Token 扫雷 + 4 段分层随机精审，实锤 `skills/deep-analysis/wiki/` 存在 **3 类系统性知识失真**（假/改数英文原句、错改/虚构实证表、未标来源或未标“本地策略”的硬阈值私货），且 4 段随机精审 4/4 全中（3 个 `P0` + 1 个 `P1`）。
- **核心目标**：以桌面 `C:\Users\home\Desktop\raw\papers\` 下 **19 份原始论文 PDF**（及同目录下 `opendataloader-pdf v2.5.23` 提取缓存 `manifest.sha256`）为唯一学术真值，对全库 **36 张正文卡 + 索引** 分批做“证据先核、逐卡还原、只写经一手核实内容”的系统性修复；同时全程严守 **`docs/specs/OKF-SPEC-v0.3.md`** 官方 v0.3 规范，不掺杂无根私货、不伪造验证背书。
- **范围边界**：
  - **改**：`skills/deep-analysis/wiki/`（36 张正文卡、`index.md`、`features/index.md`、`playbooks/index.md`、`evaluation/index.md`、`log.md`）；如个别战法无根硬阈值被认定为“本地策略”或被下调/纠偏后，仅对明确受影响的极少数 `skills/deep-analysis/`、`skills/post-review/` 指针或表摘要做同步对齐。
  - **不改**：`data/` 全部比赛库与历史卷宗、`.evoontology/`、生产脚本（`ingest_spider.py` 等）、`docs/specs/OKF-SPEC-v0.3.md`、桌面原 PDF 与原缓存；不主动 `git commit` / `git push`。

---

## 2. 修复与 OKF v0.3 强制规范铁律

1. **唯一真值与零 AI 脑补原则**：
   - 所有学术数字、公式、样本量、表格结构与英文引文，必须逐字/逐格核对 `C:\Users\home\Desktop\raw\papers\` 原件 PDF（及 ODL `.md/.json` 缓存；纯图公式或矢量表页须用 `pypdfium2` 渲染单页 PNG 视觉核对），**找不到的引文或表宁可删除改写为忠实中文概括，绝不编造“英文原句”或凑数**。
   - **彻底废弃桌面旧 `C:\Users\home\Desktop\备份\*.calibrated.md`**，绝不将其作为修复依据。
2. **明确切分「学术原典」与「本地做市策略」**：
   - 凡是源自 19 篇论文的结论、系数与实证数据，必须挂真实存在的 `[^source_id]` 脚注与物理页码；
   - 凡是本项目自研或归纳的实操数值门槛（如 `平赔 <= 3.35`、`5场/70%`、`21天` 等战法规则），如无论文实证支撑，**严禁冒充“论文结论”或混写在学术引用句内**，必须显式标记为 `【本地策略】` 并写清依据/假设边界，或经主人确认后移入/收敛为通用定性判断（严守 `AGENTS.md` §6 H2 量化防劣化铁律）。
3. **100% 符合 `docs/specs/OKF-SPEC-v0.3.md` 官方标准**：
   - **目录与文件纯洁性（§3.2, §8, §9）**：保持三层扁平结构，`index.md`（带 `okf_version: "0.3"`、`title`、`description`）、3 个子索引与 `log.md`（无 frontmatter，§9）结构清晰，全部正文卡带合法 `type`（`Concept` / `Playbook`）。
   - **Frontmatter & 扩展键规范（§4.1, §13.3）**：所有官方标准键保持合规；非标准业务扩展字段优先评估：能收敛归位就收敛，必需保留给消费契约的扩展键（如 `not:`）严格遵循现有消费边界并向官方 `x-` 前缀规范靠拢，逐步清理历史残留的冗余无用非标字段（如无消费方使用的 `id / domain / parent` 遗留键可按需规范化或加 `x-`），确保 `validate.py --strict` **0 errors, 0 warnings**（并尽量压低 `I203` 提示）。
   - **诚实信任链与生命周期（§5.2–§5.5, §7）**：
     - 凡内容被实质性修改的卡片，必须如实更新 `generated: {by: ..., at: <当前UTC ISO-8601>}`；
     - **严禁伪造或顺延旧 `verified`**——修改正文后旧 `verified` 时间早于新 `generated.at`（符合 OKF v0.3 §5.3“未复核旧验证不充当当前背书”）；若未进行新的人工逐字复核或实盘盲测，绝不私自写 `verified: human:i0ivi0i`，只能记真实机器核对（`by: process:okf-v0.3-provenance-repair`，写明真实 `method`）或留空待主人复核后签发；
     - 保留原有的 `usage_window`、`usage_count` 与 `stale_after`，不因修错自动加使用次数或擅自续期。
   - **互链与路径规范（§6）**：全部站内链接与资源字段遵守相对路径规则，确保 `scan.py` 与锚点全数可解析。
4. **单卡体积预算**：修复扩写/重校后的每张 Wiki 卡维持 `< 46,080 B`（单次零截断直读），超限即精简冗余排版或拆清表卡边界。

---

## 3. 分批修复执行路线（先核实清底，再分 4 批按优先序落盘）

> **执行分工（遵守主人分工模式）**：由 **主窗口 Agent** 负责总控、拆单派发、核验真实 PDF 页码铁证与最终 OKF `--strict` 验收；具体逐卡核对 PDF 原件与起草/执行修复工作交由 **`kedaya/gpt-6.1-sol` 子代理** 并发或分批完成，每批控制在少量卡片以防上下文膨胀失真。

### Batch 0：全库问题清底建账（只读核查，零猜想）

1. 将上一轮 0 Token 扫雷中尚未定性的报警项一次性归类清底（重点覆盖：`66` 处引号引文清单、`evaluation/*-tables.md` 表格编号与数值错配清单、`68` 处战法无根硬数值清单、以及 `sources[]` 中非 `x-` 遗留字段 `id / domain / parent` 检查）。
2. 输出一份**按文件聚合的 P0 / P1 / P2 修复台账**（只列真凭实据与对应 PDF 页码），交主窗口核定后开修，避免边修边漏。

### Batch 1：已实锤 P0 重灾卡片与原典表卡急救（最高优先级）

优先修复第一轮抽查已经锁定硬伤的重灾卡片，做到“每改一处都有 PDF 页码/表号实证”：

1. `skills/deep-analysis/wiki/evaluation/kaunitz-2017-mandadapu-2024-tables.md` & 对应 `evaluation/index.md` 摘要：
   - 清理 `Mandadapu (2024)` 虚构的 `Bet365` 对照表、`3,800 行 / 152 列 / Lasso / 58.65% / 平局召回 0.00` 等编造描述，严格还原至 PDF `2403.16282`（pp. 1–10：`1,520 行 × 52 列`、`Tables I–X` 真实模型与准确率，如 RF `10 Match Weeks = 0.47`、XGBoost `Tables IX–X`）；
   - 修正 `Kaunitz (2017)` 脚注虚假数字（还原为 PDF p.11 / p.21 真实值 `44.4% / 6,994 / 407 / 265`）。
2. `skills/deep-analysis/wiki/evaluation/giacomini-2006-choe-2023-tables.md` & `evaluation/regime-drift-cpa-eprocess.md` & `evaluation/index.md`：
   - 对照 `2006_Giacomini` PDF（pp. 17, 22 等），修正 `Table I`（窗口 `25/75/125/150` 与真实零假设）与 `Table II`（实为滚动 vs 扩展窗相对 MSE，非一类错误对比），纠偏“免疫”夸大表述，并核查同卡内 `Choe & Ramdas (2023)` 全表与 `Figures 1–14`。
3. `skills/deep-analysis/wiki/playbooks/reverse-inducement.md` & `skills/deep-analysis/wiki/evaluation/levitt-2004-andrikogiannopoulou-2011-tables.md`：
   - 对照 `2004_Levitt` PDF（p. 21 等）与 `2011_Andrikogiannopoulou` PDF（p. 8 等），修正被篡改的样本与毛利率（Levitt NFL 样本 `5.0% -> 6.16%`，去除 `4.55% -> 11.8%~15.2%` 编造；Andrikogiannopoulou 真实样本 `100 名投注者 / 10,852 场`，去除 `20,429 人 / 310 万笔` 夸大与伪造 t 值），并把推演衍生的足球策略标为 `【本地策略】`。
4. `skills/deep-analysis/wiki/evaluation/aiyer-2023-wheatcroft-2019-tables.md` & `evaluation/scoring-and-bias-firewall.md`：
   - 对照 `2023_Aiyer` PDF（p. 1–16：CloudResearch `N=692` 医疗情景实验等，彻底清除虚构“透明骰子实验”）、`2019_Wheatcroft` PDF（pp. 1–29：仅 `Tables 1–3`，删除虚构的 `Bet365/Kelly Table 5`）。
5. `skills/deep-analysis/wiki/evaluation/hewamalage-2023-wilkens-2026-tables.md` & `evaluation/rolling-validation-anti-leakage.md`：
   - 对照 `2026_Wilkens` PDF（p. 15 `Table 4` 实为平均赔率 vs 最佳赔率对比，而非跨赛季窗口压力测试；核查 `158` 特征等数字）及 `2023_Hewamalage` PDF 全表。

### Batch 2：其余原典表卡（`evaluation/*-tables.md`）与 `nineteen-papers-execution-matrix.md` 全量清查还原

逐份核对剩余所有原典证据卡（`constantinou-2022`、`dimitriadis-2021`、`feng-2017-egidi-2018`、`goto-2026`、`hegarty-whelan-2023`、`macri-2025`、`winkelmann-2025-2026`）及 `evaluation/nineteen-papers-execution-matrix.md`（全库 `42` 处英文引号集中地）：
- 逐条对照对应 PDF 原文核验每张实证表数值与所有英文引文；
- **严格禁止假冒原句**：凡不是逐字摘自 PDF 的英文句子，一律取消引号 `*"..."*` 格式改写为“论文核心结论（附中文精述与真实页码）”，或替换为 PDF 中真正逐字存在的原始英文关键句；
- 对两个库外心理学引用（`gilovich_1985_hot_hand`、`tversky_1971_small_numbers`）通过在线权威摘录核实核心结论，如无原文页码则诚实标明出处边界。

### Batch 3：`features/`（8 卡）与 `playbooks/`（其余 10 卡）边界/口径对齐与 `wiki/index.md` 收口

1. **特征层（8 卡）**：核对 Batch 1 已经暴露的如 `features/de-vigging-oo-epc.md`（P1 漏掉 `2012–2024 / 五家机构` 限定与实验性回退边界）及其余 7 张特征卡公式、实验条件与 `not:` 反证，确保不以偏概全。
2. **战法层（其余 10 卡）**：
   - 将所有无论文支持的实战阈值（`68` 处候选）逐一甄别：属做市经验参数的明确标注 `【本地策略】` 并补齐 `not:` 失灵边界；属伪造“论文证明”的立即剥离假学术外衣；
   - 核对 Batch 1–2 修正后被上游推翻的战法引文（如 `Mandadapu` 平局零召回、`Andrikogiannopoulou` 样本量、`Levitt` 毛利率）在战法正文及 `features/` 中的联动引用，确保全库口径统一。
3. **索引与总矩阵同步**：更新 `wiki/index.md`（`§三` 路由摘要、`§四` 待验证池原典标注）与三个子 `index.md`，确保摘要与正文 100% 一致，不留旧错误摘要。

---

## 4. 验收闸门与收尾流程（每批必过）

1. **抽查 PLAN 复跑扫雷**：每批改完后，按 [随机抽查 Wiki PLAN](2026-11-21-2310-随机抽查wiki-plan.md) §5 第一段重新执行 0 Token 扫雷：
   - **假英文原句（`*"..."*` 未命中）= `0`**；
   - **已核对实证表编号/数值冲突 = `0`**；
   - **无根私货 / 悬空 `sources[]` / 未定义脚注 = `0`**；
   - **内部 Markdown 链接与锚点断链 = `0`**。
2. **OKF v0.3 官方合规强校验**：运行
   - `okf-generate/scripts/validate.py skills/deep-analysis/wiki --strict` → 必须 **`0 errors, 0 warnings`**（重点检查 `generated.at`、`verified` 诚实性、扩展键 `x-` 规范与 `okf_version: "0.3"`）；
   - `okf-consume/scripts/scan.py skills/deep-analysis/wiki --json` → 确认 36 张正文卡、`status`、`trust_tier` 解析无异常。
3. **主窗口交叉抽审**：主窗口对子代理修改的每批卡片，随机抽检 ≥ 2 处修改后的句子/表格直接回查原始 PDF 页，确认彻底根治且无新幻觉、单卡体积 `< 46,080 B`。
4. **诚实留痕与图谱收尾**：
   - 在 `skills/deep-analysis/wiki/log.md` 记清各批实际修改卡片、删除/修正的假引文与假表、最新校验结果（不写“全库人工背书”）；
   - 全部批次通过验收后，询问主人是否确认提交 Git，并按 `skills/post-review/references/03-巡检与Evo环境.md` 调用官方 `graphify extract .` 做图谱增量同步。
