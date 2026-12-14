# Codex CLI 盲测与推演正确操作指南（含 002 复测纠偏）

> **适用对象**：Codex CLI（及在其下派发的盲测/推演子代理）  
> **生效版本**：2026-12-14（含全仓 `ou_water_cooling` 截面水差词义校准与 `wiki/index.md` 4 处路由补线）  
> **用途**：纠正上次 `002`（`3073161`）复演中的两个操作失误，规范无作弊盲测与正式推演的唯一正确执行流。

---

## 一、先说清楚：上次复演踩了哪 3 个坑？

| # | 问题归属 | 发生了什么 | 现在的状态 |
| :---: | :--- | :--- | :--- |
| **1** | **文档词义坑（已由仓库修好）** | `ou_water_cooling` 源码（`MCP/supodds-mcp/engines/feature_extractor.py:664`）算的是 **同一时刻主流档 `大球水 - 小球水` 的中位数（截面水差 `0.20`）**，但旧文档简写为“降温”，导致子代理看到末段大球回落（`1.06→1.01`）就误判“没有降温”把 `0.20` 否掉了。 | ✅ **已全仓修好**（`03-裁决与交接.md`、`wiki/index.md`、`draw-compression-lock.md`、`head-fake.md`、`price-over-handicap.md` 均已改清，磁盘直接生效）。 |
| **2** | **操作锅 1：手拼零工具匿名包，漏传了关键定义与路由** | 上次派单用了“零工具调用”的手工匿名文本包，**漏传了 `03-裁决与交接.md §3.2.1` 的字段定义**，也未让子代理按生产链读全 `wiki/index.md` 路由与竞争树 `not:` 排伪。 | 🛠️ **本次必须纠正**（按第二节规范派单）。 |
| **3** | **操作锅 2：把正常风险误填进 `unresolved`，导致仲裁直接拒收** | 子代理虽已排出顺序，却把次选分歧留在 `unresolved` 字段里，触发 `arbiter.py:73` 前置校验直接返回 `UNRESOLVED_EVIDENCE`，**连正式裁决与护平通道都没跑到就停了**。 | 🛠️ **本次必须纠正**（按第二节规范填写 `why_over` / `swap_if`）。 |

---

## 二、Codex CLI 正确操作规范（必须严格照做）

### 1. 怎么正确隔离盲测（不要再手拼残缺匿名包）
- **允许隔离的内容（只遮这 4 项）**：赛后完场比分、历史复盘与旧契约卡（`data/*/meta.md`、`data/*/cards/`、`防退化盲测例子.md`、`docs/002-*.md`、`skills/post-review/`、`git log`）、外部联网搜索。
- **严禁剥离的内容（必须完整可读）**：
  1. `skills/deep-analysis/SKILL.md`
  2. `skills/deep-analysis/references/01-看数与物理基准.md` 与 `03-裁决与交接.md`（**尤其 §3.2.1 全部字段定义与仲裁口径，绝对不能删减或手工摘要替代**）
  3. `skills/deep-analysis/wiki/index.md`（全部 9 条快速路由）及按路由命中的 `playbooks/*.md` 全文（含顶部 YAML `not:` 排伪条目）
  4. 原生只读工具链：`evo-semantic`（只读查绑定 `.db` 七表）+ `supodds-mcp`（`devig_oo_epc_batch`、`conformal_predict_1x2`、`bayesian_select_playbooks`、`infer_total_goals_tri_market`、`arbitrate_primary_1x2`）。

### 2. 怎么正确读大小球两类完全不同的数据（防再误读）
推演大小球与跨盘联动时，必须**严格分开陈述两件事，绝不混为一谈**：
1. **截面水差（`ou_water_cooling`）**：截止时刻同一盘口、同一机构的 `大球水 - 小球水` 中位数（例如主流 `3.25` 档大球 `1.00~1.04`、小球 `0.80~0.86`，截面水差 `= +0.20`）。
2. **同档时序走势（`delta_over_late`）**：保持同一盘口不变，大球/小球水位随时间前后的变化（例如大球 `1.06 → 1.01` 回暖 `-0.05`）。
- **铁律**：**小球仍处于低水大水差（`+0.20`）与末段大球微幅回暖可以同时成立！严禁用末段时序回暖去否定现价截面水差已满足条件！**

### 3. 怎么正确处理分歧与调用 `arbitrate_primary_1x2`（防再报 `UNRESOLVED_EVIDENCE`）
- 足球盘口天然存在多空矛盾（例如一边有亚盘低水，另一边有大小球压小+体彩压平）。
- **有依据排出第一 / 第二 / 第三时**：
  - 按三端对质与 Wiki 排伪（例如检查 `head-fake.md not:#7` 是否被证伪、是否转入 `draw-compression-lock.md`）确定 `evidence.order`；
  - 把“为什么第二优于第三”写进 `evidence.cases[order[1]].why_over`；
  - 把“什么条件下二者互换”写进 `evidence.cases[order[1]].swap_if`；
  - 把残余担忧写进 `against` / `risks` 与信心封顶（`中`）；
  - **此时不要把常规竞争解释填进 `unresolved`！** `unresolved` 仅用于真正缺数据、根本无法排出顺序的异常停线局。

---

## 三、立即复测 `002`（`3073161`）的标准 5 步检查清单

请 Codex CLI 按以下顺序完整跑一次（只收首卷、禁止作弊、不改代码、不改阈值）：

1. **绑定赛前库**：确认 `.evoontology` 指向 `data/2026-12-09/3073161.db`（SHA-256 `11da02fc0eb95b7eb6cbbffbe29162f331bd5277c8ef7f33e25157d5fb8f550b`），锁死截断时间 `evidence_cutoff_at = "2026-12-09T20:24:00+08:00"`。
2. **完整走生产工具链**：派发 1 个全新隔离 subagent，**禁止读任何赛果/复盘/旧卡/本报告**，但必须原生读取最新版 `skills/deep-analysis/SKILL.md`、`03-裁决与交接.md`、`wiki/index.md` 并完整调用 `evo-semantic` 七表 + `supodds-mcp` 全部工具。
3. **核对两处关键自检**：
   - 是否把 `ou_water_cooling = 0.20`（现价截面水差）与末段大球回暖（时序变化）分开陈述、未互相否定；
   - 是否按 `wiki/index.md` 路由 3 与 `head-fake.md not:#7` 完成竞争树排伪，且未把可排序风险误填进 `unresolved`。
4. **验收仲裁凭证**：`arbitrate_primary_1x2` 必须返回 `status: "verified"`（而非 `UNRESOLVED_EVIDENCE`），产出合法 `decision_hash`、`recommended_primary`、`recommended_secondary` 与 `flip_reason_codes`。
5. **沙箱落盘不污染生产**：契约卡仅写入独立沙箱目录，严禁覆盖 `data/2026-12-09/cards/3073161.yaml` 或修改任何代码/规则。

---

## 四、后续长期纪律（严格对齐 `STRATEGY.md`）

- **不轻易改代码**：遇到盲区优先查 **Wiki 三点接线（`index.md` 路由 + `playbooks/` 正文 + 竞争树 `not:`）** 与 **词义清晰度**，硬代码 `arbiter.py` 仅作最后万不得已的兜底。
- **不以单场定乾坤**：`002` 已属历史样本，复测通过仅证明交接与词义修复有效；真正检验系统首选准确率提升，必须依靠后续 **25–30 场纯样本外实盘** 持续喂饱共形预测、贝叶斯更新、汤普森采样与 MLP 残差感知层。
