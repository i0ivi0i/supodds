# Wiki 非表格逻辑、数学公式与全库剩余卡片抽查修复 PLAN

Created: 2026-11-22

## 1. 目标与问题框架

- **前情定位**：上一轮 [Wiki 原典保真修复 PLAN](2026-11-22-0024-wiki-provenance-and-okf-v03-repair-plan.md) 已解决全库表格数字、假引文与 `OKF v0.3` 基本合规；随后针对**非表格部分**（公式推导、概念定义、因果逻辑、`not:` 反证、条件树与索引路由）随机抽查 4 张卡，再次抓出 **3 项 `P0` + 4 项 `P1` + 全库 15 处同类夸张/绝对化用词隐患**。
- **核心目标**：
  1. 彻底根治本次随机抽检已实锤的 `ou-handicap-divergence.md`、`price-over-handicap.md`、`handicap-tier-taxonomy.md`、`corp-calibration-decomposition.md`（及对应 `wiki/index.md` H1–H2）全部 `P0/P1/P2` 问题；
  2. 对**尚未经过非表格逐条逻辑/公式精审**的其余 **16 张方法与战法卡**（6 张其余 `features/` + 8 张其余 `playbooks/` + 2 张其余 `evaluation/` 方法卡）按同一非表格四维尺度完成扫雷与修复，杜绝“结算等价错判、样本均值冒充定理、公式缺前提、正反证阈值打架、`100% 服从` 与 `AGENTS.md` 三端对质冲突”等隐患；
  3. 同步收口 `OKF-SPEC-v0.3.md` §4.1/§5.3（清理无消费方使用的冗余非 `x-` 扩展键或按规范加前缀；保持 `verified` 诚实时间戳与 `generated` 分离）。
- **唯一真值基准**：桌面 `C:\Users\home\Desktop\raw\papers\` 下 **19 份原件 PDF**（及同目录 ODL v2.5.23 缓存）、`docs/specs/OKF-SPEC-v0.3.md` 与 `AGENTS.md` §5–§6（禁一票否决死阈值、三端落槌、暂停独立泊松）。
- **范围边界**：
  - **改**：`skills/deep-analysis/wiki/` 内存在公式/逻辑/反证/索引瑕疵的卡片与 `wiki/log.md`；如确有需要同步微调 `wiki/index.md` H1–H7 原典或摘要口径，保持原有胜负计数与到期时间不动。
  - **不改**：`data/` 比赛库与历史卷宗、`.evoontology/`、生产脚本、`skills/deep-analysis/SKILL.md` SQL 查询、桌面原 PDF/缓存；不主动 `git commit / push`。

---

## 2. 本次抽检已实锤问题与全库同类扫雷要点

1. **已实锤 P0（必须立即根治）**：
   - `skills/deep-analysis/wiki/playbooks/ou-handicap-divergence.md`（L33）：错误断言 `3.0` 高水“等效仍为 `2.75` 且封死大胜穿盘空间”（反例：进 3 球时 `3.0` 走水而 `2.75` 赢半/输半，水位不改变盘口结算边界）。
   - `skills/deep-analysis/wiki/features/handicap-tier-taxonomy.md`（L115）：把 Hegarty & Whelan Table 6（PDF p. 27）的样本均值 `30.42%`（实际频率 `30.31%`）冒充成“数学上严格证明”，并无据臆造“散户直觉 `50%`”。
   - `skills/deep-analysis/wiki/evaluation/corp-calibration-decomposition.md`（L99, L117）：式 (2)、(6) 保序拟合遗漏同预测值必须同拟合值约束（$x_i = x_j \implies c_i = c_j$，Dimitriadis PDF pp. 3–4）。
2. **已实锤 P1（必须全部闭环）**：
   - `ou-handicap-divergence.md`（L32, L34, L114, L124）& `wiki/index.md`（H2）：`not:` 同时出现 `<= 0.88` 与 `<= 0.90` 导致 `0.89` 悬空；§四漏同步主盘条件；§三直接落槌小胜未做三端对质；H2 漏掉平博去水居首与掩护出货排除；`T <= 2` 比分枚举未标“仅在已知总进球条件下成立”。
   - `price-over-handicap.md`（L34, L64, L80, L123, L131）& `wiki/index.md`（H1）：式 (2) 混入制表符 `\t`；欠识别条件下未写明抽水/平局假设；正文把 `+0.08` 写成参考、`not:` 却写成 `>+0.08` 直接反打且称补档即归零；§三出现“100% 服从”违反 `AGENTS.md` 三端对质铁律；H1 漏公允高水与补档反证。
   - `handicap-tier-taxonomy.md`（L96, L101, L110, L119）：式 (1)–(4) 客让时 `D = 主 - 客` 与上盘回报定义错位；式 (2) 需明示两子注同用四分盘报价（Hegarty pp. 18–19）；`.25` 盘 `42.31% / 28.43%` 须标样本预测均值（实际频率 `42.24% / 28.50%`）；明确 `(T, D)` 奇偶锁为整数比分恒等式而非论文定理，且三独立泊松为额外假设（不违反暂停独立泊松政策）。
   - `corp-calibration-decomposition.md`（L67, L125, L162, L177）：收紧“传统分箱彻底失效”为原文“对分箱敏感（附录 B 另有反例）”；补齐 $\sqrt{n}$ / $n^{1/3}$ 渐近分布应用前提（单调光滑、可交换/独立）；标题 `Proposition 1` 改为原文 `Theorem 1`（PDF p. 9）；补齐 Wheatcroft 脚注正文引用或说明。
3. **全库同类扫雷提前定位到的线索**：
   - `crushing-vig-suppression.md`（L82, L120, L130）、`tiered-defense-mismatch.md`（L40）与 `price-over-handicap.md` 一样存在 `100% 服从` / `100% 免疫` 等绝对化表述（易与 `AGENTS.md` §5.2 第 7 条“禁一票否决、必须三端对质”冲突）；
   - `asian-handicap-euro-mapping.md`（L165）等处的“等效/等价”需复核是否犯了与大小球卡类似的结算混淆；
   - 全库另有 9 份 `evaluation/*-tables.md` 仍带历史非 `x-` 扩展键 `id / domain / parent`（`I203` 提示），需核查下游是否消费并按 `OKF-SPEC-v0.3.md` §4.1 决定清理或前缀化。

---

## 3. 分批修复与全库非表格排查路线（严控 ≤ 2 Subagent 并发）

> **执行分工**：**主窗口 Agent** 负责派单拆分、控制并发（同时最多 **2 个** `kedaya/gpt-6.1-sol` 子代理）、核验真实 PDF 页码/数学推导与最终全量验收；**`kedaya/gpt-6.1-sol` 子代理**负责对照原 PDF 逐卡核查并落盘修改。

### Batch 1：先修本次已实锤的 4 张卡 + 对应 `wiki/index.md` H1/H2（2 个并发 Subagent）

- **Subagent 1-A**：修复 `playbooks/ou-handicap-divergence.md` & `playbooks/price-over-handicap.md`（解决 1 项 P0 结算错误、2 项 P1 反证/阈值冲突与公式 `\t` 排版，补全 Egidi/Hegarty 页码），并输出同步建议供调整 `wiki/index.md` H1/H2。
- **Subagent 1-B**：修复 `features/handicap-tier-taxonomy.md` & `evaluation/corp-calibration-decomposition.md`（解决 2 项 P0、2 项 P1 公式条件与夸张表述、以及 `Theorem 1` 等 P2）。

### Batch 2：其余 6 张 `features/` + 2 张 `evaluation/` 方法卡非表格精审与修复（2 个并发 Subagent）

覆盖对象（跳过已审的 `de-vigging-oo-epc.md` 与刚修的 `handicap-tier-taxonomy.md` / `corp-calibration-decomposition.md`）：
- **Subagent 2-A（`features/` 前 4 张）**：`asian-handicap-euro-mapping.md`、`bookmaker-io-and-biases.md`、`consensus-and-mispricing-arbitrage.md`、`goal-processes-skellam.md`；
- **Subagent 2-B（`features/` 后 2 张 + `evaluation/` 2 张方法卡）**：`lineup-bayesian-dynamics.md`、`odds-timeseries-dynamics.md`、`scoring-and-bias-firewall.md`、`rolling-validation-anti-leakage.md`（顺查 `regime-drift-cpa-eprocess.md` 是否有遗漏公式前提）。

重点核对四关：**公式条件/符号方向**（如客让反转、近似 vs 恒等式）→ **定理归属**（自研 vs 论文原定理）→ **绝对化措辞**（清理“彻底失效/数学证明/等效”）→ **边界与 `not:` 自洽**。

### Batch 3：其余 8 张 `playbooks/` 非表格逻辑/反证精审与 OKF 收口（2 个并发 Subagent）

覆盖对象（跳过已深查的 `reverse-inducement.md`、`ou-handicap-divergence.md`、`price-over-handicap.md`）：
- **Subagent 3-A（前 4 张）**：`crushing-vig-suppression.md`、`deep-water-resistance.md`、`draw-compression-lock.md`、`false-favorite-trap.md`；
- **Subagent 3-B（后 4 张）**：`head-fake.md`、`late-whipsaw-wash.md`、`multi-book-consensus-collapse.md`、`tiered-defense-mismatch.md`。

重点核对四关：
1. **区间与边界无缝**：同一指标在正文与 `not:` 中的阈值是否一致（如 `0.88` vs `0.90` 不可留盲区）；
2. **禁止一票否决与假等价**：清理 `100% 服从 / 100% 免疫 / 水位改变盘口等价` 表述，改为符合 `AGENTS.md` §5.2 的三端对质裁决边界；
3. **条件树 ➔ 正文 ➔ `not:` ➔ 落槌闭环**：反证成立时 `instead` 指针是否真实可达且口径无矛盾；
4. **H3–H7 与 `wiki/index.md` 一致性**：同步对照 H1–H7 摘要是否漏掉关键前提或排除项，**绝不改动 H1–H7 的样本胜负计数、日期与 `stale_after`**。

### Batch 4：OKF v0.3 规范收口、主窗口验收与留痕

1. **OKF v0.3 扩展键审计**：由主窗口核实全库 9 份表卡中无消费方使用的 `id / domain / parent` 非 `x-` 键是否可按 `docs/specs/OKF-SPEC-v0.3.md` §4.1 清理或转为 `x-` 前缀（必需给下游消费的 `not:` 保留），并将本次修改的全部卡片刷新 `generated.at`、保留原 `verified` 历史时间戳。
2. **主窗口交叉验证**：
   - 复跑全库非表格扫描器（`等效/数学证明/彻底失效/100% 服从` 等危险措辞清零，25 处英文引文 100% 命中原 PDF，0 断链）；
   - 实测 `okf-generate/scripts/validate.py skills/deep-analysis/wiki --strict`（必须 `0 errors, 0 warnings`）与 `okf-consume/scripts/scan.py`；
   - 主窗口抽查修改后的公式与 `not:` 条目直接对照 PDF 页核验，确认全部达标且单卡 `< 46,080 B`；
   - 更新 `skills/deep-analysis/wiki/log.md` 本轮诚实记录，等待主人确认是否提交 Git 与执行官方 `graphify extract .` 同步。

---

## 4. 完成标准（Done）

- 已抽检的 3 项 `P0` 与 4 项 `P1` 100% 修复并通过主窗口回查复算；
- 全库其余 16 张未查非表格逻辑卡全部完成一轮专项排查与纠偏；
- `validate.py --strict` 维持 `41 files: 0 errors, 0 warnings`，0 断链、0 假引文、无非法新增脚本、未碰 `data/` 与 `.evoontology/`。
