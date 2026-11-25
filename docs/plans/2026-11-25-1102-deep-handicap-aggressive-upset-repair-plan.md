---
type: docs
execution: knowledge-work
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
status: completed
created_at: "2026-11-25T11:02:00+08:00"
title: "深盘高水弃守解绑、早盘暗冷警戒与胜平负首选独立最优修复方案"
---

# 深盘高水弃守解绑、早盘暗冷警戒与胜平负首选独立最优修复方案

## 1. Product Contract（目标、已拍板决策与不变量）

- **核心目标**：提升深盘热门场次的 **1X2 胜平负首选准度**，打通「深盘盘不动但持续满水弃守仍被 `argmax P` 锁死在热门首选（008 类）」的放行通道，并为「早盘暗冷未满水（009 类）」建立分级警戒机制。
- **用户已拍板决策**：
  1. **风格定位 — 激进搏冷派**：多维弃守共振成立时，敢于踢掉表面高概率热门，将冷平或受让方直接抬上首选；严禁凭单一弱信号盲目反买。
  2. **补抓边界 — 手动触发制**：接受赛前 1~2 小时临盘复核以获取首发与临盘水压，但**主人未发话绝不自动补抓**；早盘阶段仅显式打警戒标签，等主人明确指令（如 `复核 009`）后再定向补抓。
  3. **冲突优先级 — 优先保胜平负首选准度**：深盘弃守成立且「1X2 最可能赛果」与「亚盘赢半/输半边界」冲突时，前台 `1x2_primary` 按 90 分钟 1X2 真实赛果**独立最优**，不再为了迁就 `-1.25` 赢 1 球输半而把已看穿的冷平压回次选。
- **不变量与非目标**：
  - 严守 `AGENTS.md` **H2**（禁队名、`matchId`、单场硬补丁、一票否决死阈值及未来函数）、**H3**（SSOT 仅改 Canonical Owner）、**Gate 3**（零临时脚本、零 `python -c`）与 **Gate 5**（未获明确“提交 git”绝不 `commit`/`push`）。
  - 本次仅作知识与推演规约修复：**不改动** Scrapling、EvoOntology、`.db` 架构、`data/` 生产库与 `wiki/evaluation/`；**不设**后台自动轮询补抓；**不以**牺牲实质足球智慧为代价强行删减 `SKILL.md`。

## 2. Baseline Evidence（现状体检与根因定位）

- **已排除的嫌疑项（均无罪）**：
  - **Scrapling 数据采集**：双目标场均为 `FULL(21欧+7亚+7大)`，`GATE_FINAL` 0 违规（唯一客观窗口差异为赛前约 7.5 小时截断，官方 22 人首发未出）。
  - **EvoOntology 视网膜看数**：`ontology_v10` 下 `20/20` 块级约束全过、`6` 条 SQL 均 `truncated=false`；高水、退盘、必发回吐与伤停均已准确采集。
  - **Wiki 稀疏激活门**：未吃灰，两场均已实读 `index.md` + 特征卡 + 主/残差两棵战法树（共 4 篇）。
- **实测基线（`2026-11-25 11:02` 磁盘实测）**：
  - `skills/deep-analysis/SKILL.md`（`423` 行 / `45,922 B`）：`盘不动.{0,20}1\.05` = `0`、`临盘搏冷警戒` = `0`、`胜平负首选独立最优` = `0`。
  - `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`（`137` 行 / `13,124 B`）：三项匹配均为 `0`。
  - `skills/deep-analysis/references/03-裁决与交接.md`（`124` 行 / `13,763 B`）：三项匹配均为 `0`。
- **三大结构缺口**：
  1. **008 类丢智慧**：对比旧版 `C:\Users\home\Desktop\旧版足球倍率\SKILL旧版.md`（L1071–1072「盘不动但水位打穿 `>=1.05` 阀值为强弃守信号」、L1468 `argmax P` 与读盘首选脱钩），新版只认“全周期跨盘连退 `>=0.5`”才放行踢掉第一概率，导致死卡原档位但主流齐穿 `>=1.05` 满水时被高表面概率锁死。
  2. **009 类早盘缺警戒**：早盘（距开球 `>3h` 且缺首发）遇到商业欧指普遍微升 + 交易所回吐 + `>=3.25` 开放大球但亚盘仍在中低水（`<=0.95`）的暗冷信号时，缺少显式警戒分流标签，导致主人无法一眼识别“值得临盘补抓确认”的潜在大冷。
  3. **首选独立优先级未写死**：`SKILL.md` L337/L344 未显式锁定深盘弃守时前台 `1x2_primary` 独立按 1X2 真实赛果最优排序。

## 3. Consumer Field Contract（下游契约保真 · H3 SSOT）

- **零破坏性变更**：完整保留 `skills/deep-analysis/references/03-裁决与交接.md` 的 `card_version: 3` 全部字段名称与 `skills/recommendation/SKILL.md` §2 法定 7 列表头（零新增顶层键、零重命名、零改写下游验签逻辑）。
- **`[临盘搏冷警戒]` 落盘落位**：仅写入既有的 `announce.comprehensive_assessment.doubts` 数组及 7 列表第 6 列 `庄家诱盘破译`（严格遵守单行、无 `\n`、无反引号规则）。

## 4. Implementation Units（U1–U3）

| 单元 | 目标文件（Owner） | 核心修改内容 | 完成标志 |
| :--- | :--- | :--- | :--- |
| **U1 · 战法树补回旧版弃守智慧与早盘警戒** | `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`（§1.3 式(4)、§二、§四） | ① 补齐**深盘盘不动但持续打穿 `>=1.05` 超满水弃守**支路：当 `|h| >= 1.0` 且未退档，但主流亚盘齐穿 `>=1.05`、亚盘己方低水 `0/7`、非体彩欧指大面积升热且大小球退盘/平赔下压时，视同高位弃守解绑 `argmax P`；② 新增**早盘暗冷 `[临盘搏冷警戒]`** 分流：距开球 `>3h` 缺首发且亚盘未满水（`<=0.95`），同时满足商业欧指普遍微升 + 交易所回吐 + 超大球 `>=3.25` 时打标提示手动复核，不盲目强踢正路；③ 在 §四写明**胜平负首选独立最优**，深盘弃守时优先按 90 分钟 1X2 最可能赛果排定 `1x2_primary`，不被 `-1.25` 赢 1 球输半拖住 | 三条新口径结构完整；无任何队名/场次 ID/魔数一票否决；与 §五反证警戒线自洽 |
| **U2 · 推演总控单向指针接入** | `skills/deep-analysis/SKILL.md`（L337 第 9 步、L344 工位 4-5 第 1 条） | 按 SSOT 单向指向 `playbooks/false-favorite-trap.md`，落盘三条硬裁决口径：① 深盘盘不动但主流打穿 `>=1.05` 满水 + 欧升大退共振时解除 `argmax P` 锁定；② 遵循**胜平负首选独立最优**原则决定 `1x2_primary`；③ 早盘暗冷仅标 `[临盘搏冷警戒]` 入 `doubts` 与第 6 列破译，**严禁未获主人指令自动补抓** | 三大谓词可在 `SKILL.md` 命中；L337/L344 与 `false-favorite-trap.md` 无口径冲突 |
| **U3 · 演化日志与全量校验** | `skills/deep-analysis/wiki/log.md`、图谱与 Wiki 校验 | 在 `wiki/log.md` 追加 1 条修订记录（写清原因、学术/经验来源与反过拟合约束）；运行 §5 全部静态验收门禁与 `graphify update .` | G1–G4 全部通过 |

## 5. Verification Gates（可证伪验收门禁 · 纯原生命令）

- **G1 · 新规落地门（基线实测 `0` → 改后须 `>= 1`）**：
  - 在 PowerShell 对 `skills/deep-analysis/SKILL.md` 与 `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md` 执行：
    `Select-String -Path 'skills/deep-analysis/SKILL.md','skills/deep-analysis/wiki/playbooks/false-favorite-trap.md' -Pattern '盘不动.{0,20}1\.05','临盘搏冷警戒','胜平负首选独立最优'`
  - **通过标准**：两文件分别至少命中全部 3 个模式各 `>= 1` 次（共计 `>= 6` 条匹配）。
- **G2 · H2 防过拟合零泄漏门（须恒为 `0`）**：
  - `Select-String -Path 'skills/deep-analysis/SKILL.md','skills/deep-analysis/wiki/playbooks/false-favorite-trap.md' -Pattern '阿森纳|多特|曼城|曼彻斯特城|那不勒斯|3073123|3073088'`
  - **通过标准**：输出为空（`0` 匹配）。
- **G3 · OKF 规范、图谱同步与 Git 卫生门**：
  - 运行 OKF 校验脚本 `validate.py --strict skills/deep-analysis/wiki` → 须 `0 errors, 0 warnings`。
  - 运行 `graphify update .` → 无报错退出。
  - 运行 `git diff --check; git status --short data/` → 零行尾/空白错误，`data/` 无新增未授权修改，且未执行 `git commit`。
- **G4 · 下游契约零破坏核验**：
  - 核对 `skills/deep-analysis/references/03-裁决与交接.md` 与 `skills/recommendation/SKILL.md` 在本轮修改中保持只读未改动（`card_version: 3` 字段名与 7 列表头 100% 原样保留）。

## 6. Risks, Trade-offs & Rollback（风险、权衡与回滚）

1. **假弃守回杀低水风险（误踢正常正路）**：强行单凭高水翻盘容易被庄家中盘洗盘诱导 → 通过**四维共振前置条件**（`>=1.05` + `0/7` 己方低水 + 欧指大面积升热 + 大小球退盘/平赔下压）+ 保留热门入次选 + `F1/F2` 临盘杀水回压反证开关进行对冲。
2. **早盘警戒告警疲劳风险**：几乎每场热门商业盘都有轻微赔率波动 → 严格限制 `[临盘搏冷警戒]` 须**商业欧指普遍微升 + 交易所回吐 + 超大球 `>=3.25`** 三重线索同框才触发，且绝不自动发起后台补抓，把主动权 100% 留给主人。
3. **回滚策略**：全部分发改动局限在 `skills/deep-analysis/` 下的受控文档（不动代码、不动 `.db`、不动 `data/`），若后续评估不达预期，可直接用 `git checkout -- <file>` 一键回滚单文件。
