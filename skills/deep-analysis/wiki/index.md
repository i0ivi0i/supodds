---
okf_version: "0.2"
---

# Deep Analysis 庄家做市知识库总索引 (`wiki/index.md`)

> 本目录是 `skills/deep-analysis` 的**剥洋葱树状航空飞行手册（QRH — Quick Reference Handbook）**（遵循 Karpathy LLM Wiki 三层架构与 Google OKF v0.2 规范）。
> **机长与飞行手册配合法则**：机长 SOP（`SKILL.md` + `references/01..03.md`）只管 10 步飞行检查工序；遇到任何盘赔异动或做市陷阱时，先按本索引 **§三【盘赔微元特征快速路由表】** 一层一层剥洋葱定位唯一真家（`concepts/01..04.md` 精算机理或 `playbooks/01..11.md` 战法处方），严禁在工序文件手抄战法与折算表。
>
> > [!IMPORTANT]
> > ### 📖 Google OKF v0.2 官方维护与生命周期宪章（[GoogleCloudPlatform/open-knowledge-format SPEC.md v0.2](https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/SPEC.md)）
> > 1. **保留文件与目录禁令（§3.1, §8, §9, §11）**：本知识包（Bundle）根目录下仅允许 `index.md`（唯一允许且仅允许携带 `okf_version: "0.2"` frontmatter）与 `log.md`（纯 `## YYYY-MM-DD` 倒序日志，严禁写 frontmatter）两个保留文件名；**严禁在 `wiki/` 下新建 `README.md` 或无 frontmatter 的散落文档**，其余所有 `.md` 文件均为标准概念文档（`Concept` / `Playbook` / `Reference`）。
> > 2. **YAML 溯源、信任与排除边界（§4.1, §5.1–§5.3, §7）**：所有 `concepts/01..04.md` 与 `playbooks/01..11.md` 必须携带 `type: Concept | Playbook`、`status: stable | draft | deprecated`、`generated: {by: hermes/deep-analysis, at: <ISO-8601-UTC>}`、`verified: {by: human:i0ivi0i, at: <ISO-8601-UTC>, method: actuarial-audit}`（对应最高信任层级 `human-reviewed`）、`sources: [{id, resource, title, usage_count?}]`（`usage_window: {from, to}` 作为 `sources` 同级键）及结构化反证边界 `not: [{term, why, instead}]`；跨文档引用一律使用标准 Markdown 相对路径链接（§6.1，严禁双括号 Wikilink 语法）。
> > 3. **生命周期流转与防死尺子门禁（§5.4, §5.5 & `AGENTS.md` H2/H3）**：单场随机方差（`Noise`）零改规；同类残差短板（`Gap-1/2/3`）累计复发 $\ge 3$ 次方可立项入 §四 孵化池（`status: draft`，挂载 +21 天 ISO-8601 `stale_after`）；满 5 场样本外前瞻验证且支持率 $\ge 70\%$（$\ge 4/5$）晋升 `status: stable` 单点并入对应文件并登记 `log.md`，反对 $\ge$ 支持或到期 0 触发则标记 `status: deprecated` 日落移除；全包严禁出现具体球队名与 7 位比赛编号，由 `test_downstream_contract.py` 自动守门。

---

## 一、核心概念层 (`wiki/concepts/`)

| 页面 | 一句话精算核心 | 关联论文原典 |
| :--- | :--- | :--- |
| [concepts/01-de-vigging-and-oo-epc](concepts/01-de-vigging-and-oo-epc.md) | 东京大学 Goto (2026) OO-EPC 去水、抽水压缩、四大做市流派分工与三大合谋判别算子（掩护出货/共振设防/内幕警报） | `2604.17194`、`2021_Dimitriadis`、`2004_Levitt`、`2017_Kaunitz` |
| [concepts/02-odds-timeseries-dynamics](concepts/02-odds-timeseries-dynamics.md) | 开球前五大博弈时间窗口、物理时间戳升序公理與三时点两段位移 ($\Delta_{\text{surge}}, \Delta_{\text{revert}}$) | `2605.30209`、`2025_Macri`、`2004_Levitt` |
| [concepts/03-asian-handicap-and-euro-mapping](concepts/03-asian-handicap-and-euro-mapping.md) | Constantinou (2022) 欧亚 7 级公允折算标尺、亚盘水位五档分级与去泡沫/弃守双态辨析 | `2022_Constantinou`、`2023_Hegarty_Whelan` |
| [concepts/04-handicap-tier-taxonomy](concepts/04-handicap-tier-taxonomy.md) | 深盘、中盘、浅盘平半、平手盘、反客为主五大层级分类学与浅盘阻上/诱上鉴别 | `2004_Levitt`、`2017_Feng` |

---

## 二、11 大做市商经典操盘战法库 (`wiki/playbooks/`)

> 单点维修契约：每次复盘微调某项战法或更新 `not:` 破局警戒线时，只修改对应的单个战法 `.md` 文件并追加 `wiki/log.md`。

| 编号与页面 | 战法名称 | 盘赔核心指纹 | 真实底牌指向 |
| :--- | :--- | :--- | :--- |
| [playbooks/01-head-fake](playbooks/01-head-fake.md) | 假摔震仓做阻型 | 中盘退盘/挂满水赶筹，临盘 6h 断崖回落且 $t_{\text{latest}} \le t_0$ | 让球优势方独赢 / 赢盘 |
| [playbooks/02-reverse-inducement](playbooks/02-reverse-inducement.md) | 高赔真空冷门通杀型 | 散户扎堆表面低赔 ($\ge 85\%$)，亚盘拒防且大小球锁死 $\le 2.25$ | 高赔冷平或受让冷门通杀 |
| [playbooks/03-price-over-handicap](playbooks/03-price-over-handicap.md) | 欧亚背离高位出货型 | 欧指单边降水引流，亚盘浅开一档卡死或挂满水拒绝承担净胜球兑付 | 受让方下盘不败 |
| [playbooks/04-tiered-defense-mismatch](playbooks/04-tiered-defense-mismatch.md) | 低水深盘超额设防型 | 优势方曝公开伤停/疲劳利空，平博与皇冠逆势死卡深盘贴 $\le 0.85$ 超低水 | 优势方正路打穿 |
| [playbooks/05-draw-compression-lock](playbooks/05-draw-compression-lock.md) | 浅盘平半真防锁平型 | 亚盘退守或死卡 `-0.25` 中高水，五巨头平赔压至 $\le 3.35$（兼顾受让方概率主权分流） | 首选平局（或受让方去水胜率领跑时首选受让独赢） |
| [playbooks/06-ou-handicap-divergence](playbooks/06-ou-handicap-divergence.md) | 大小球卡口诱空型 | 亚盘深让营造大胜氛围，大小球死卡 `2.25/2.5` 满水或退盘锁死总进球上限 | 净胜 1 球（让平 `1:0`）或闷平 |
| [playbooks/07-false-favorite-trap](playbooks/07-false-favorite-trap.md) | 深盘高水派发与对攻解构型 | 客场名气队深让 ($\le -1.0$) 挂 $\ge 1.00$ 满水，临盘平博反弹且大小球 $\ge 3.5$ | 受让方对攻爆冷赢盘 |
| [playbooks/08-late-whipsaw-wash](playbooks/08-late-whipsaw-wash.md) | 临盘剧烈摇水洗盘与异常降级型 | 相邻两档往返跳动 $\ge 4$ 次或单侧出现 $>1.25$ 极端水位噪音 | 查主副盘与三端基准，均势护受让主场或降级避险 |
| [playbooks/09-crushing-vig-suppression](playbooks/09-crushing-vig-suppression.md) | 体彩单固逼平与哨兵共振辨析型 | 体彩关闭 `HAD=None` 逼平通杀；或马会/体彩与平博同向共振 vs 逆向剪刀差诱买 | 单固关闭防冷平；共振信正路，逆向剪刀差信平博 |
| [playbooks/10-multi-book-consensus-collapse](playbooks/10-multi-book-consensus-collapse.md) | 欧亚公允均衡与防反向猎巫型 | 亚盘 `-0.25` 中水稳固，外围欧指在 `[2.03, 2.38]` 公允区间去泡沫，体彩被动杀水 | 尊重外围公允自洽，首选让球优势方独赢 |
| [playbooks/11-deep-water-resistance](playbooks/11-deep-water-resistance.md) | 深盘假摔驱赶冷平通杀型 | 强队中盘脉冲跳档升深盘挂 $\ge 1.05$ 满水，平赔极端顶高 ($\ge 3.90$) 驱赶散户 | 防范 `0:0 / 1:1` 闷平通杀三盘 |

---

## 三、盘赔微元特征快速路由表

| 当场观测到的盘赔微元异动 | 第一优先核查页面 | 强制交叉验证动作 |
| :--- | :--- | :--- |
| 欧指单边连降或拉升，但亚盘卡在浅一档/稳守原档或贴水 $\ge 1.02$ | [playbooks/03-price-over-handicap](playbooks/03-price-over-handicap.md) | 核对 [concepts/03-asian-handicap-and-euro-mapping](concepts/03-asian-handicap-and-euro-mapping.md) 7 级折算锚与去泡沫/弃守双态辨析（`De-bubbling vs Liquidation`） |
| 中盘突然退半档或升满水，临盘 6h 杀回低水 | [playbooks/01-head-fake](playbooks/01-head-fake.md) | 计算 $\Delta_{\text{surge}}$ 与 $\Delta_{\text{revert}}$，确认平博是否同步回踩 |
| 均势局亚盘退/卡 `-0.25`，五巨头平赔 $\le 3.35$ | [playbooks/05-draw-compression-lock](playbooks/05-draw-compression-lock.md) | 比对平局与受让方 OO-EPC 去水概率谁占优 |
| 强队深让 $\le -1.0$ 挂满水，大小球高开 $\ge 3.25/3.5$ | [playbooks/07-false-favorite-trap](playbooks/07-false-favorite-trap.md) | 检查临盘 6h 平博欧指是否滞涨反抽 ($\Delta_{\text{revert}} > 0$) |
| 强队深让 $\le -0.75$，大小球却死卡 `2.25/2.5` 高水 | [playbooks/06-ou-handicap-divergence](playbooks/06-ou-handicap-divergence.md) | 检查平赔是否 $\ge 3.50$（锁 `1:0` 让平）或 $\le 3.30$（防闷平） |
| 强队脉冲升盘挂 $\ge 1.05$ 满水，平赔顶上 `3.90~4.30+` | [playbooks/11-deep-water-resistance](playbooks/11-deep-water-resistance.md) | 检查受让方密防韧性，防范高平赔真空通杀 |
| 体彩关闭 `HAD=None` 仅开让球盘，或与平博剪刀差 $\ge 0.25$ | [playbooks/09-crushing-vig-suppression](playbooks/09-crushing-vig-suppression.md) | 核对 [playbooks/10-multi-book-consensus-collapse](playbooks/10-multi-book-consensus-collapse.md) 排除被动防穿误判 |
| 爆出主力伤停利空，亚盘反升或死焊 $\le 0.85$ 超低水 | [playbooks/04-tiered-defense-mismatch](playbooks/04-tiered-defense-mismatch.md) | 确认非 $\ge 8$ 人毁灭性空心造势后，坚决顺庄打正路 |
| 商业庄单边降赔造势，但平博去水不跟 ($|\Delta P_{\text{devig}}|<1\%$) 且亚盘临盘抬水 ($\Delta w>0$) | [concepts/01-de-vigging-and-oo-epc](concepts/01-de-vigging-and-oo-epc.md) | 核对三大机构合谋算子（掩护出货 / 共振设防 / 内幕警报）与深盘爆冷对冲 |

---

## 四、待验证表（OKF `draft` 假设与残差短板孵化池 — 5 场样本外流转制）

> **OKF v0.2 生命周期与残差流转规约**：
> - 本表为全系统唯一候选规律与框架残差短板孵化池（OKF `status: draft`），每条携带归因标签（`Gap-1 特征维度缺失` / `Gap-2 样本分组错配` / `Gap-3 逻辑适用越界`）与 21 天过期日 `stale_after`（ISO-8601）；单场随机异常（`Noise`）只记入当日 `journal.md`，严禁入本池修改规则；
> - **防单场过拟合门禁**：同类残差短板累计出现 $\ge 3$ 次才准正式立项或增补观察维度；满 5 场样本外前瞻检验且支持率 $\ge 70\%$（至少 $4/5$ 场支持） $\rightarrow$ 晋升 `status: stable` 并入对应 `wiki/playbooks/0X-*.md`（或更新其结构化 `not:` 排除边界）；
> - 满 5 场且反对数 $\ge$ 支持数 $\rightarrow$ 标记 `status: deprecated` 证伪移除并记录至 `wiki/log.md`；满 5 场胜率 $40\% \sim 60\%$ $\rightarrow$ 观察期延长至 10 场；
> - 到达 `stale_after`（超过 21 天）无新增有效样本触发（`0 | 0 | 0`） $\rightarrow$ 自动日落移除并记录至 `wiki/log.md`。

| 假设条目 | 残差分类 | 复发计数 `r/3` | 提出日期 | `stale_after` | 当场检查动作 | 关联论文 | 支持 | 反对 | 样本 | OKF 状态与进度 |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- | ---: | ---: | ---: | :--- |
| 欧亚反向拉扯（欧诱主/亚偏客）两端分流防冷平，让负守底线 | `Gap-1` | `3/3` | 2026-10-11 | 2026-11-22 | 审视平局与受让防线，结合大小球验真 | `2022_Constantinou`；`2004_Levitt` | 4 | 0 | 4 | `draft` ⏳ 待验证 (4/5) |
| 四分盘（半一 `half_refund`）满水与高平赔指向净胜1球（让平）而非直接闷平 | `Gap-2` | `3/3` | 2026-10-11 | 2026-11-22 | 平赔 $\ge 3.50$ 时慎推平局首选、优先核验净胜1球让平 | `2023_Hegarty_Whelan`；`2023_Aiyer` | 4 | 0 | 4 | `draft` ⏳ 待验证 (4/5) |
| 强强对话中豪门单边升盘降水防范“高位诱多”冷门 | `Gap-2` | `3/3` | 2026-10-14 | 2026-11-22 | 强强对决升盘降水时严格核对客队防反威胁与亚盘贴水 | `2605.30209`；`2004_Levitt` | 3 | 0 | 3 | `draft` ⏳ 待验证 (3/5) |
| 极端盘水异动（$>1.25$ 超高水/断崖跳水）不得单一拍板定生死 | `Gap-3` | `3/3` | 2026-10-10 | 2026-11-22 | 核查主副盘与三端基准，证据打架时审慎降级观望 | `2004_Levitt`；`2026_Wilkens` | 2 | 0 | 2 | `draft` ⏳ 待验证 (2/5) |
| 伤停未从分析页核实不得写成全主力 | `Gap-1` | `3/3` | 2026-10-10 | 2026-11-22 | 核对 `球队基本情况` 阵容与伤停字段，空名单不脑补全主力 | `2023_Hewamalage`；`2023_Aiyer` | 2 | 0 | 2 | `draft` ⏳ 待验证 (2/5) |
| 欧指客胜大热连降至低位但平赔极端高挂（$\ge 4.00$）时，防高平赔真空通杀 | `Gap-1` | `3/3` | 2026-10-17 | 2026-11-22 | 极低客胜大热且平赔 $\ge 4.00$ 时做冷平防守对冲 | `2004_Levitt`；`2605.30209` | 2 | 0 | 2 | `draft` ⏳ 待验证 (2/5) |
| 均势浅盘退平半送打平输半便宜且五巨头平赔压低至 $\le 3.35$ 设防时，按去水概率主权锁定平局或受让独赢 | `Gap-2` | `3/3` | 2026-11-05 | 2026-11-26 | 核对五巨头平赔 $\le 3.35$ 与受让方/平局去水概率高低 | `2022_Constantinou`；`2004_Levitt` | 2 | 0 | 2 | `draft` ⏳ 待验证 (2/5) |
| 欧指深让折合一球而亚盘卡死半一超低水拒不升盘，优先防范“浅盘诱上”冷门 | `Gap-1` | `3/3` | 2026-10-12 | 2026-11-22 | 推主胜前核验欧亚折合错位与半一门槛便宜诱筹 | `2004_Levitt`；`2022_Constantinou` | 1 | 0 | 1 | `draft` ⏳ 待验证 (1/5) |
| 认知契约卡定性“诱客”时，胜平负双选必须配“胜+平”而不得反选“平+负” | `Gap-3` | `3/3` | 2026-10-12 | 2026-11-22 | 双选方向与受让让胜篮子及诱盘定性严格对齐 | `2023_Aiyer`；`2021_Dimitriadis` | 1 | 0 | 1 | `draft` ⏳ 待验证 (1/5) |
| 极低主胜大热且平赔高挂时，警惕做市商利用平赔真空区通杀大众主胜筹码 | `Gap-1` | `3/3` | 2026-10-19 | 2026-11-22 | 极低主胜大热且平赔高挂时做冷平防守对冲 | `2004_Levitt`；`2605.30209` | 1 | 0 | 1 | `draft` ⏳ 待验证 (1/5) |
| 弱势方客胜中盘微幅单调收紧且主胜升水，警惕知情资金持久位移 | `Gap-1` | `3/3` | 2026-10-19 | 2026-11-22 | 弱势方客胜微降且主胜升水时慎推让胜，排查持久位移 | `2605.30209`；`2004_Levitt` | 1 | 0 | 1 | `draft` ⏳ 待验证 (1/5) |
| 客场名气强队深让（$\le -1.0$）贴满水（$\ge 1.00$）且临盘6h平博客胜滞涨反弹、大小球 $\ge 3.5$ 高开时，严禁单挑穿盘 | `Gap-2` | `3/3` | 2026-11-05 | 2026-11-26 | 核查深盘满水 + 临盘6h欧指反弹 + 超大球对攻解构 | `2004_Levitt`；`2017_Feng` | 1 | 0 | 1 | `draft` ⏳ 待验证 (1/5) |
| 亚盘客让平半中水稳固、欧指吻合 `2.03~2.38` 公允区间时，体彩单边杀水系被动防穿，严禁反向一票否决客胜 | `Gap-3` | `3/3` | 2026-11-05 | 2026-11-26 | 核查外围欧亚是否处于公允区间内自洽 | `2022_Constantinou`；`2023_Hegarty_Whelan` | 1 | 0 | 1 | `draft` ⏳ 待验证 (1/5) |
| 深盘热门假摔强升盘贴满水（$\ge 1.05$）且平赔极端顶高（$\ge 3.90$）驱赶散户时，防范 0-0 闷平通杀两头 | `Gap-1` | `3/3` | 2026-11-05 | 2026-11-26 | 核查跳档升盘是否挂满水且平赔极端虚顶 | `2605.30209`；`2004_Levitt` | 1 | 0 | 1 | `draft` ⏳ 待验证 (1/5) |
| 伤停 $\ge 8$ 人且前锋中轴全灭时做市商逆势连跳深盘，警惕空心造势出货，严禁盲目追让胜穿盘 | `Gap-3` | `1/3` | 2026-11-06 | 2026-11-27 | 排查极端伤停下跳档升盘是否缺乏低水与基本面支撑 | `2004_Levitt`；`2026_Wilkens` | 1 | 0 | 1 | `draft` ⏳ 待验证 (1/5) |
| 客队借主队停赛利空由平手升客让平半但上盘挂满水（$\ge 1.00$）、主受让压低水（$\le 0.88$）时，警惕诱客且勿将副盘当主盘 | `Gap-1` | `1/3` | 2026-11-01 | 2026-11-22 | 核实亚盘变盘主盘口水位与多盘口表主副盘区分 | `2004_Levitt`；`2022_Constantinou` | 0 | 0 | 0 | `draft` ⏳ 待验证 (0/5) |
| 主队借伤停利空早盘升水退平半、但临盘6h平博主胜大幅折返回跌且亚盘主水压低水（$\le 0.90$）时，警惕体彩单边降客胜诱多 | `Gap-3` | `1/3` | 2026-11-02 | 2026-11-23 | 临盘6h变盘位移与平博体彩背离核验 | `2004_Levitt`；`2605.30209` | 0 | 0 | 0 | `draft` ⏳ 待验证 (0/5) |

---

## 五、19 篇顶刊学术原典库 (`wiki/raw/papers/`)

> 位于 `skills/deep-analysis/wiki/raw/papers/`（含 19 篇 `.pdf` 原文、19 篇 `.calibrated.md` 精校译文、`README.md` 与 `核对记录.md`），作为只读学术底料（Layer 1 Raw Sources）：

1. **做市商定价与散户偏见**：[2004_Levitt_NBER_w9422](raw/papers/2004_Levitt_NBER_w9422.calibrated.md)（极小化最大净赔付损失）、[2011_Andrikogiannopoulou_博彩市场效率与行为偏差_工作论文](raw/papers/2011_Andrikogiannopoulou_博彩市场效率与行为偏差_工作论文.calibrated.md)（热手谬误与赌徒谬误）。
2. **欧亚跨市场均衡与去泡沫**：[2022_Constantinou_亚洲让球与胜平负市场效率_arXiv_v2](raw/papers/2022_Constantinou_亚洲让球与胜平负市场效率_arXiv_v2.calibrated.md)（欧亚折算与套利边界）、[2023_Hegarty_Whelan_足球赔率预测_双市场_MPRA工作论文](raw/papers/2023_Hegarty_Whelan_足球赔率预测_双市场_MPRA工作论文.calibrated.md)（去泡沫均值回归 vs 弃守）。
3. **去水算法与市场共识**：[2604.17194_Forecast_Sports_Outcomes_under_EMH_Odds_Only_Models](raw/papers/2604.17194_Forecast_Sports_Outcomes_under_EMH_Odds_Only_Models.calibrated.md)（Goto OO-EPC 等置信收益去水）、[2017_Kaunitz_用庄家赔率寻找足球错价_arXiv_v2](raw/papers/2017_Kaunitz_用庄家赔率寻找足球错价_arXiv_v2.calibrated.md)（多机构共识与离群错价）、[2403.16282_足球博彩演进_机器学习预测与庄家赔率估算](raw/papers/2403.16282_足球博彩演进_机器学习预测与庄家赔率估算.calibrated.md)。
4. **时序动力学与信息整合**：[2605.30209_识别异常赔率波动与市场动态](raw/papers/2605.30209_识别异常赔率波动与市场动态.calibrated.md)（Winkelmann 状态空间与脉冲假摔）、[2025_Macri_足球贝叶斯加权动态模型_arXiv](raw/papers/2025_Macri_足球贝叶斯加权动态模型_arXiv.calibrated.md)（临盘离散时间信息加权）、[2025_德甲赔率能否预感进球_arXiv_v1](raw/papers/2025_德甲赔率能否预感进球_arXiv_v1.calibrated.md)。
5. **总进球与净胜球几何相容性**：[2017_Feng_英超赔率与动态进球分布_arXiv_v5](raw/papers/2017_Feng_英超赔率与动态进球分布_arXiv_v5.calibrated.md)（大小球与让球净胜球支撑集互锁）、[1802.08848_结合历史数据与庄家赔率预测足球比分](raw/papers/1802.08848_结合历史数据与庄家赔率预测足球比分.calibrated.md)。
6. **概率校准、评分与结果偏见审计**：[2021_Dimitriadis_稳定可靠性图_CORP](raw/papers/2021_Dimitriadis_稳定可靠性图_CORP.calibrated.md)（CORP 可靠性分解）、[2019_Wheatcroft_足球概率预测评分](raw/papers/2019_Wheatcroft_足球概率预测评分.calibrated.md)（严格恰当评分规则）、[2023_Aiyer_结果偏见与决策评价](raw/papers/2023_Aiyer_结果偏见与决策评价.calibrated.md)（过程理性 vs 结果偏见）、[2023_Hewamalage_预测评估陷阱与最佳实践](raw/papers/2023_Hewamalage_预测评估陷阱与最佳实践.calibrated.md)、[2026_Wilkens_德甲预测与滚动验证](raw/papers/2026_Wilkens_德甲预测与滚动验证.calibrated.md)、[2023_Choe_序贯预测者比较_arXiv_v6](raw/papers/2023_Choe_序贯预测者比较_arXiv_v6.calibrated.md)、[2006_Giacomini_条件预测能力检验](raw/papers/2006_Giacomini_条件预测能力检验.calibrated.md)。
