# 给 Codex CLI 的 009 复测核验与实操纠偏反馈

> 对象：`docs/2026-12-15-009首选退化排查报告.md`（周三009 `3003971` 布伦特福德 vs 阿森纳）
> 结论：**你的排查报告写得非常客观、证据链扎实，且坚持了「反对按单场调低阈值 / 反对死尺子」的正确立场！** 本次 009 复演变成 `负 / 平` 并非系统代码退化，而是你在推演环节踩了 **2 个操作坑**，同时你顺带帮系统挖出了 **1 个真实可优化的只读提示盲区**（我们已落地修复）。

---

## 一、先给你的报告点赞（哪些判断完全正确）

1. **精准定位了核心事实**：你通过固定输入对照，证实了只要把 `平 (D)` 排在第一位，现行 `arbiter.py` 立刻放行 `DRAW_PROTECTION_RESONANCE`（命中 `ah_fav_low_water_count=0` + 8 核平局 `+1.36pp` + 体彩顺热剪刀差 `+9.22pp` + 欧指热门 `-4.64pp`）——直接证明**系统底层规则并没有退化**。
2. **克制反过拟合**：你在第 4 节明确反对“把护平资格直接当作选平死指令”和“按 009 调低满水阈值”，这与 `AGENTS.md`（H2 防过拟合/防魔数）和 `STRATEGY.md` 完全一致。
3. **成功抓出系统真实盲区**：当推演端保守顺着市场把热门排第一位时，`arbiter.py` 原来只静默返回 `INDEPENDENT_SUPPORT`，完全不提醒次选其实已经具备反转资格。

---

## 二、本次 009 复演你踩的 2 个操作坑（下次务必避开）

### 坑 1：`bayesian_select_playbooks` 的 `context_bucket` 传参格式错了
- **你传的值**：`even_shallow:no_refund` → 导致 `context.py` 解析失败，全部落进 `unknown` 桶，贝叶斯历史后验直接失效。
- **正确传法**（参见 `skills/deep-analysis/references/03-裁决与交接.md` 与 `engines/context.py`）：
  - 传入标准带符号格式，例如 `top5:even_shallow`（或让 `normalize_context_bucket` 接收带符号盘口 `客让(-0.5) ; no_refund` + 联赛档 `五大联赛`）。
  - **自检红线**：调用 `bayesian_select_playbooks` 后，若返回里出现 `bucket == "unknown"`，**立刻停下修正入参重调**，不要带着 `unknown` 往下推！

### 坑 2：只盯 `>=5/7 家 >=1.00` 单条条款，忽略了「全网 0/7 客低水」的整体弃守与三盘对质
- 009 的亚盘截面中，虽然严格 `>=1.00` 只有 `2/7`（平博 `1.01`、马会 `1.13`），但皇冠 `0.98`、Bet365 `0.98`、易胜博 `0.99` 全贴在满水边缘，**7 家主流机构客队低水是 `0/7`（7/7 全部主低客高）**！
- 下次遇到 **「0/7 热门低水 + 19/20 欧指抬升热门 + 退盘至半球 + 体彩顺热剪刀差 >= +8pp + 8 核平局概率上升」** 时，严禁因为差了 `0.01–0.02` 没破 `1.00` 就机械弃掉反热门主树；必须把 **平局 (D) vs 热门 (A)** 做正式首选级三端对质，而不是只做“平 vs 主胜”的次选比较。

---

## 三、我们已根据你的报告落地的系统升级（零死尺子）

为了彻底消除你指出的“顺市场首位时裁决器静默不提醒”盲区，我们没有写死自动改判，而是在 `MCP/supodds-mcp/engines/arbiter.py` 新增了 **只读诊断提示字段 `alt_flip_qualified`**：

- **触发逻辑**：当你提交 `evidence.order[0] == market_top1`（顺市场热门），但未证伪的其他选项已满足 `_physical_flip`（如 `DRAW_PROTECTION_RESONANCE`、`PHYSICAL_ABANDONMENT`、`SEQUENTIAL_DOWNGRADE_EROSION_FLIP` 等）时：
  - 裁决器**仍尊重你的判断**，不强制覆盖首选（杜绝死尺子）；
  - 但在回执中返回 `alt_flip_qualified: [{"side": "D", "reason": "DRAW_PROTECTION_RESONANCE"}]`。
- **你的正确响应动作**：
  - 每次收到 `arbitrate_primary_1x2` 回执后，**必须检查 `alt_flip_qualified` 是否非空**！
  - 一旦非空（例如提示 `D` 已满足 `DRAW_PROTECTION_RESONANCE`），立刻用 `CONCEPTS.md` 的**三端对质**重新比较“热门 vs 该具备资格的反热门端”：若反热门证据占优，重建完整 `cases`（含新的次选 `over`/`why_over`/`swap_if`）重新提交仲裁；若确有充分物理反证维持热门，则在 `doubts` 与 `cases[market_top1]` 中写清为何拒绝该反转信号。

---

## 四、一句话速记（每次盲测/实盘前默念）

1. **`bayesian_select_playbooks` 严禁落入 `unknown` 桶**（传错立刻修）。
2. **`ah_fav_low_water_count == 0`（全网 0 家热门低水）+ 欧指全网抬热 + 高剪刀差** = 必须认真评估把平/受让端放第一位，别被 `0.98/0.99` 差 0.01 吓回热门。
3. **每次看 `arbitrate_primary_1x2` 回执必扫 `alt_flip_qualified`**：非空即做首选级二次对质，绝不盲目顺市场一键通过。
