---
okf_version: "0.2"
---

# Deep Analysis 庄家做市知识库总索引 (`wiki/index.md`)

> 本目录是 `skills/deep-analysis` 的**剥洋葱树状航空飞行手册（QRH — Quick Reference Handbook）**（遵循 Karpathy LLM Wiki 三层架构与 Google OKF v0.2 规范）。
> **机长与飞行手册配合法则**：机长 SOP（`SKILL.md` + `references/01..03.md`）只管 10 步飞行检查工序；遇到任何盘赔异动或做市陷阱时，先按本索引 **§三【盘赔微元特征快速路由表】** 一层一层剥洋葱定位唯一真家（`concepts/01..12.md` 精算机理或 `playbooks/01..11.md` 战法处方），严禁在工序文件手抄战法与折算表。
>
> > [!IMPORTANT]
> > ### 📖 Google OKF v0.2 官方维护与生命周期宪章（[GoogleCloudPlatform/open-knowledge-format SPEC.md v0.2](https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/SPEC.md)，本地参考册 [OKF-SPEC-v0.2.md](OKF-SPEC-v0.2.md)）
> > 1. **保留文件与目录禁令（§3.1, §8, §9, §11）**：本知识包（Bundle）根目录下仅允许 `index.md`（唯一允许且仅允许携带 `okf_version: "0.2"` frontmatter）、`log.md`（纯 `## YYYY-MM-DD` 倒序日志，严禁写 frontmatter）与官方协议参考册 `OKF-SPEC-v0.2.md`；**严禁在 `wiki/` 下新建 `README.md`、`raw/`、`references/` 子目录或无 frontmatter 的业务散落文档**，全部 19 篇顶刊论文的数学公式、实证表、图表视觉规律与物理页码原句已 100% 消化融合进 `concepts/01..12.md` 与 `playbooks/01..11.md`。
> > 2. **YAML 溯源、信任与排除边界（§4.1, §5.1–§5.3, §7）**：所有 `concepts/01..12.md` 与 `playbooks/01..11.md` 必须携带 `type: Concept | Playbook`、`status: stable | draft | deprecated`、`generated: {by: hermes/deep-analysis, at: <ISO-8601-UTC>}`、`verified: [{by: human:i0ivi0i, at: <ISO-8601-UTC>, method: actuarial-audit}, ...]`（按官方 §5.2/§7 支持列表多验证人，含 `human:<id>` 与自动化盲测回检 `process:blind-test`，对应最高信任层级 `human-reviewed`）、`sources: [{id, resource, title, usage_count?}]`（`resource` 指向官方永久学术 URI，正文用 `[^source_id]` 脚注绑定原句与物理页码；`usage_window: {from, to}` 作为 `sources` 同级键，每次复盘动态刷新实战命中活度）及结构化反证边界 `not: [{term, why, instead}]`；跨文档引用一律使用标准 Markdown 相对路径链接（§6.1，严禁双括号 Wikilink 语法）。
> > 3. **生命周期流转、Fold-Before-Mint 近义防分流归并与防过拟合/防魔数门禁（§5.4, §5.5, Official `web_ingestion_instruction.md` & `AGENTS.md` H2/H3）**：① **OKF 官方 `Route -> Enrich -> Fold -> Four-Gate Mint` 经验进化门禁（根治近义经验碎片化死滞）**：每次赛后复盘提炼经验时，严禁直接新建独立 `draft` 行，必须先调用 `list_concepts()` 扫描全库 12 张 `concepts`、11 张 `playbooks` 与 §四 现有 `draft` 母条目，按**底层做市博弈机理（不区分主客方向、不区分联赛名）**执行三步路由：**Step A（Enrich 现有 `stable` 卡 · 快轨 `Gap-3`）**：若属现有稳定卡片的死尺子或 `not:` 排除边界微调，直接合并修正该卡片正文与 `not:`，刷新 `generated.at`，并拉起零剧透子代理对错题+正例执行双盲回归测试，全中零回归后追加 `verified: {by: process:blind-test, at: <ISO-8601-UTC>}`；**Step B（Fold 归并进现有 `draft` 母条目 · 慢轨合流）**：若新经验与 §四 某条现有 `draft` 母条目共享同一底层精算机理（如仅主客方向或盘位表述不同），**100% 强制归并（Fold）进该母条目，将其泛化为无方向通用表述并直接累加支持票 `+1`（同时刷新 `stale_after` +21 天）**，严禁因措辞不同拆成多条近义假设导致票数分流停滞；**Step C（Four-Gate Mint 新建独立 `draft`）**：唯有与全库 23 张稳定卡及全部现有 `draft` 母条目均正交独立、且通过官方四道门（Topic shape 独立机制、Not meta 非泛泛套话、Citation test 绑定硬公式/论文锚点、Reuse test 跨场次可复用）且同类残差累计复发 $\ge 3$ 次时，才准在 §四 新建一条 `draft`（挂载 +21 天完整 ISO-8601 UTC 时间戳 `stale_after: YYYY-MM-DDTHH:MM:SSZ`）。满 5 场样本外前瞻验证且支持率 $\ge 70\%$（$\ge 4/5$）晋升 `status: stable` 单点并入对应文件并登记 `log.md`，反对 $\ge$ 支持或 `now >= stale_after` 0 触发则标记 `status: deprecated` 日落移除；全包严禁出现具体球队名与 7 位比赛编号。② **防魔数（No Magic Numbers）**：工程端机构 ID 与采集端点统一收敛于 `config/datasources.json`；本知识包内所有赔率/水位数字（如 `3.35`、`1.02`、`0.25`）均源自顶刊实证分位数或亚盘退本精算边界，且**仅作盘赔异常张力警示雷达（Tension Radar），严禁在规约中编写无学术/精算依据的拍脑袋裸数字，严禁将任何单一数字固化为一票否决死尺子**。
> > 4. **受证计算注册契约（§10 `Attested Computation` Contract）**：决定胜负平裁决生死的三大确定性计算——① `devig_oo_epc_batch`（`runtime: mcp/sports-math`，21 家机构 OO-EPC 批量去水）、② `ev_sql_01..09`（`runtime: sqlite/evoontology`，七表零截断与四时点末段导数 `delta_w_late` / `delta_over_late` 查询）、③ `w_fair(h)`（Constantinou 四分盘公允贴水恒等式）——严格遵循 OKF v0.2 §10.3 参数化执行与确定性验签（`attester` 为阶段 3/复盘的 4 条黑盒守恒定律，`truncated == false` 且禁止 Agent 手写篡改计算逻辑）。

---

## 一、核心概念层 (`wiki/concepts/`)

| 页面 | 一句话精算核心 | 关联论文原典 |
| :--- | :--- | :--- |
| [concepts/01-de-vigging-and-oo-epc](concepts/01-de-vigging-and-oo-epc.md) | 东京大学 Goto (2026) 6 大去水算法对比、OO-EPC 等盈利置信度闭式定理、抽水压缩、四大做市流派分工与三大合谋判别算子（掩护出货/共振设防/内幕警报） | `goto_2026_oo_epc`、`levitt_2004_bookmaker`、`kaunitz_2017_mispricing`、`mandadapu_2024_ml_odds` |
| [concepts/02-odds-timeseries-dynamics](concepts/02-odds-timeseries-dynamics.md) | 开球前五大博弈时间窗口、Winkelmann (2026) 卡尔曼状态空间共同因子 $f_t$ vs 单庄冲击 $e_{it}$、三时点两段位移 ($\Delta_{\text{surge}}, \Delta_{\text{revert}}$) 与德甲 1Hz 高频微结构 | `winkelmann_2026_anomaly`、`bundesliga_2025_inplay`、`macri_2025_dynamic`、`levitt_2004_bookmaker` |
| [concepts/03-asian-handicap-and-euro-mapping](concepts/03-asian-handicap-and-euro-mapping.md) | Constantinou (2022) 欧亚 7 级公允折算标尺、Hegarty & Whelan (2023) 整球盘 3 方程 4 未知数走水欠识别证明、四分盘分仓代数与去泡沫/弃守双态辨析 | `constantinou_2022_ah_1x2`、`hegarty_whelan_2023`、`kaunitz_2017_mispricing` |
| [concepts/04-handicap-tier-taxonomy](concepts/04-handicap-tier-taxonomy.md) | 深盘、中盘、浅盘平半、平手盘、反客为主五大层级分类学、9 档亚盘赔付退本矩阵与总进球/净胜球 $(T, D)$ 奇偶同余互锁 | `constantinou_2022_ah_1x2`、`hegarty_whelan_2023`、`feng_2017_goals`、`egidi_2018_poisson_odds`、`levitt_2004_bookmaker` |
| [concepts/05-forecast-evaluation-and-bias-audit](concepts/05-forecast-evaluation-and-bias-audit.md) | Aiyer (2023) 赛前决策过程与赛果偏见防火墙、Wheatcroft (2019) 对数无知度严格局部评分规则证明与全库 19 篇学术原典总矩阵 | `aiyer_2023_outcome_bias`、`wheatcroft_2019_scoring`、`dimitriadis_2021_corp`、`giacomini_2006_cpa`、`choe_2023_eprocess`、`hewamalage_2023_pitfalls`、`wilkens_2026_rolling` |
| [concepts/06-bookmaker-industrial-organization-and-bettor-biases](concepts/06-bookmaker-industrial-organization-and-bettor-biases.md) | Levitt (2004) 做市商主动持仓对赌与净赔付极小化 $\text{NetPayout}_i = V(O_i w_i - 1)$、Andrikogiannopoulou (2011) 94.9 万笔注单热手与赌徒谬误实证 | `levitt_2004_bookmaker`、`andrikogiannopoulou_2011_biases` |
| [concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage](concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md) | Kaunitz (2017) 32 家机构群体智慧共识概率与离群错价套利、Mandadapu (2024) 技统冗余剔除与平局零召回瓶颈（Draw Recall = 0.00） | `kaunitz_2017_mispricing`、`mandadapu_2024_ml_odds` |
| [concepts/08-dynamic-goal-processes-and-skellam-coupling](concepts/08-dynamic-goal-processes-and-skellam-coupling.md) | Feng (2017) 非齐次泊松 75–90 分钟进球指数级上翘、Egidi (2018) 层次贝叶斯双泊松—赔率对数比先验耦合与 Skellam 净胜球分布 | `feng_2017_goals`、`egidi_2018_poisson_odds` |
| [concepts/09-bayesian-time-weighted-lineup-dynamics](concepts/09-bayesian-time-weighted-lineup-dynamics.md) | Macri (2025) 离散时间动态泊松/负二项/Skellam 状态演化、连续 Spike-and-Slab 稀疏去噪、首发确认窗口指数加权与伤停不背锅律 | `macri_2025_dynamic` |
| [concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc](concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md) | Dimitriadis, Gneiting & Jordan (2021) PAV 保序回归可靠性图、$\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ 正交分解与 Mincer-Zarnowitz 四类残差归因映射 | `dimitriadis_2021_corp`、`wheatcroft_2019_scoring` |
| [concepts/11-conditional-predictive-ability-and-e-processes](concepts/11-conditional-predictive-ability-and-e-processes.md) | Giacomini & White (2006) 有限滚动窗口条件预测能力（CPA）Wald 检验与 Choe & Ramdas (2023) 博弈论随时有效经验伯恩斯坦 e-进程序贯比较 | `giacomini_2006_cpa`、`choe_2023_eprocess` |
| [concepts/12-forecast-evaluation-pitfalls-and-rolling-validation](concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md) | Hewamalage (2023) 数据泄漏与评估反模式分类学、Wilkens (2026) 多赛季滚动验证奥卡姆剃刀定律与 5 场样本外转正/日落治理 | `hewamalage_2023_pitfalls`、`wilkens_2026_rolling` |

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
| [playbooks/10-multi-book-consensus-collapse](playbooks/10-multi-book-consensus-collapse.md) | 欧亚公允均衡与防反向猎巫型 | 亚盘稳守或临盘恢复 `-0.25`（$w_{\text{actual}} \le w_{\text{fair}}(-0.25)+0.05$），平博去水 $\ge 40.0\%$ 居首，体彩被动杀水 | 尊重外围公允自洽与恢复门槛，首选让球优势方独赢 |
| [playbooks/11-deep-water-resistance](playbooks/11-deep-water-resistance.md) | 深盘假摔驱赶冷平通杀型 | 强队中盘脉冲跳档升深盘挂 $\ge 1.05$ 满水，平赔极端顶高 ($\ge 3.90$) 驱赶散户 | 防范 `0:0 / 1:1` 闷平通杀三盘 |

---

## 三、盘赔微元特征快速路由表

| 当场观测到的盘赔微元异动（直接对齐 `ev_sql_02..08` 与 `devig_oo_epc_batch` 输出字段） | 第一优先核查页面 | 强制交叉验证动作 |
| :--- | :--- | :--- |
| 欧指单边连降或拉升（`devig_oo_epc_batch.delta_prob_pct` 显著），但亚盘（`ev_sql_03`/`ev_sql_06`）卡在浅一档/稳守原档或贴水 $\ge 1.02$ | [playbooks/03-price-over-handicap](playbooks/03-price-over-handicap.md) | 核对 [concepts/03-asian-handicap-and-euro-mapping](concepts/03-asian-handicap-and-euro-mapping.md) 精确公式 $w_{\text{fair}}(-0.25) = \frac{\pi_{\text{dog}}^* + 0.5\pi_D^*}{\pi_{\text{fav}}^*}$：若初盘让球方低水或早盘 `-0.5` 借伤退 `0.0` 洗盘后恢复 `-0.25` 且大小球 $\ge 2.25$，属公允阻上；**但若初盘 `0.0` 现受让方处于 $\le 0.88$ 低水优势侧、后市强升 `-0.25` 却全网挂 $\ge 1.00$ 满水（受让水 $\le 0.88$）且大小球锁死 $\le 2.0$ 极小盘或体彩名气低赔引流，定性为假升盘满水诱上，强制反转锁【受让胜+平】** |
| 中盘突然退半档或升满水，临盘 6h 杀回低水（**先查 `ev_sql_08.delta_w_late`**：须满足终盘 $P(t_{\text{latest}}) \le P(t_0)$ 且 `delta_w_late <= 0` 无末段反抽） | [playbooks/01-head-fake](playbooks/01-head-fake.md) | 核对 [concepts/02-odds-timeseries-dynamics](concepts/02-odds-timeseries-dynamics.md) 计算 $\Delta_{\text{surge}}$ 与 $\Delta_{\text{revert}}$；**若处于 `-0.5` 生死盘且对手重度伤停引发散户大热、必发热门回升、平赔 $\ge 4.00$ 真空时次选必锁【平】防 `1:1` 通杀**；若 `delta_w_late >= +0.05` 或临盘收于 `>= 0.98` 满水属 N 型二次派发，转入 `concepts/01`【掩护出货算子】 |
| 均势局亚盘退/卡 `-0.25`（`ev_sql_03`），五巨头平赔 $\le 3.35$（`ev_sql_02`） | [playbooks/05-draw-compression-lock](playbooks/05-draw-compression-lock.md) | 核对 [concepts/04-handicap-tier-taxonomy](concepts/04-handicap-tier-taxonomy.md) 半退结构与 [concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc](concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md) 概率主权（**若初盘 `0.0` 受让方 $\le 0.88$ 低水、后市强升 `-0.25` 全网挂 $\ge 1.00$ 满水配 $\le 2.0$ 极小球，严禁选让球方独赢，直接锁【受让胜+平】；否则若 $\pi_{\text{fav}}^* \ge 40.0\%$ 居首且符合 $w_{\text{fair}}(-0.25)$ 公允水，双选必保【让球方独赢+平】**） |
| 强队深让 $\le -1.0$ 挂满水，或**深盘从 `1.5/1.25` 连退至 `1.0` 整球盘 + 平博欧指主胜暴涨 $\ge +0.15$ + 大小球逆势升盘至 $\ge 3.0$ 球 + 必发平赔狂拉 $\ge +0.50$ 走两头** | [playbooks/07-false-favorite-trap](playbooks/07-false-favorite-trap.md) | 核对 [concepts/06-bookmaker-industrial-organization-and-bettor-biases](concepts/06-bookmaker-industrial-organization-and-bettor-biases.md) 与 [playbooks/06-ou-handicap-divergence](playbooks/06-ou-handicap-divergence.md)：**凡亚盘连退 `1.0` 整球盘降低走水门槛吸筹，叠加“让球退、大小升（`2.75 -> 3.0`）”反向剪刀差与平博欧指暴涨 $\ge +0.15$，100% 定性为退档吸筹买命盘与后防崩盘爆冷，严禁误判为降维护盘，双选必须直接覆盖【受让爆冷独赢】（如【负+平】或【胜+负】）** |
| 强队深让 $\le -0.75$，大小球却死卡 `2.25/2.5` 高水，或从 `2.75` 低水切换为 `3.0 @ >=1.04` 超高满水假升盘（`ev_sql_04`/`ev_sql_07`） | [playbooks/06-ou-handicap-divergence](playbooks/06-ou-handicap-divergence.md) | 核对 [concepts/08-dynamic-goal-processes-and-skellam-coupling](concepts/08-dynamic-goal-processes-and-skellam-coupling.md) $(T,D)$ 奇偶锁，检查平赔 $\ge 3.50$（锁 `1:0` 让平）或 $\le 3.30$（防闷平） |
| 强队脉冲升盘挂 $\ge 1.05$ 满水（`ev_sql_06`/`ev_sql_08`），平赔顶上 `3.90~4.30+`（`ev_sql_02`） | [playbooks/11-deep-water-resistance](playbooks/11-deep-water-resistance.md) | 核对 [concepts/06-bookmaker-industrial-organization-and-bettor-biases](concepts/06-bookmaker-industrial-organization-and-bettor-biases.md) 散户平局厌恶偏差与受让方密防韧性，防范高平赔真空通杀 |
| 体彩关闭 `HAD=None` 仅开让球盘，或与平博剪刀差显著（`devig_oo_epc_batch.gap_vs_pin_latest_pct`） | [playbooks/09-crushing-vig-suppression](playbooks/09-crushing-vig-suppression.md) | 核对 [playbooks/10-multi-book-consensus-collapse](playbooks/10-multi-book-consensus-collapse.md) 与 [concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage](concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)（**若早盘借重度伤停退 `0.0` 洗盘后临盘 $\ge 5/7$ 家重升回 `-0.25` 恢复门槛且 $\pi_{\text{fav}}^* \ge 40.0\%$ 居首、$w_{\text{actual}} \le w_{\text{fair}}(-0.25)$，严禁误套体制 III 砍掉第一主权**） |
| 爆出主力伤停利空（`ev_sql_01`），亚盘反升或死焊 $\le 0.85$ 超低水（`ev_sql_03`） | [playbooks/04-tiered-defense-mismatch](playbooks/04-tiered-defense-mismatch.md) | 核对 [concepts/09-bayesian-time-weighted-lineup-dynamics](concepts/09-bayesian-time-weighted-lineup-dynamics.md) Spike-and-Slab 伤停不背锅律，确认非 $\ge 8$ 人空心造势后顺庄打正路 |
| 商业庄单边降赔造势，但平博去水不跟（`devig_oo_epc_batch` 中 `177` 的 `|delta_prob_pct| < 1%`）且亚盘临盘抬水（`ev_sql_08.delta_w_late > 0`） | [concepts/01-de-vigging-and-oo-epc](concepts/01-de-vigging-and-oo-epc.md) | 核对三大机构合谋算子（掩护出货 / 共振设防 / 内幕警报）、[concepts/05-forecast-evaluation-and-bias-audit](concepts/05-forecast-evaluation-and-bias-audit.md)、[concepts/11-conditional-predictive-ability-and-e-processes](concepts/11-conditional-predictive-ability-and-e-processes.md) 与 [concepts/12-forecast-evaluation-pitfalls-and-rolling-validation](concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md) |

---

## 四、待验证表（OKF `draft` 假设与残差短板孵化池 — 5 场样本外流转制）

> **OKF v0.2 生命周期、Fold-Before-Mint 近义归并与残差流转规约**：
> - 本表为全系统唯一候选规律与框架残差短板孵化池（OKF `status: draft`），每条携带归因标签（`Gap-1 特征维度缺失` / `Gap-2 样本分组错配` / `Gap-3 逻辑适用越界`）与 21 天过期时间戳 `stale_after`（ISO-8601 UTC）；单场随机异常（`Noise`）只记入当日 `journal.md`，严禁入本池修改规则；
> - **官方 `Route -> Enrich -> Fold -> Four-Gate Mint` 防分流铁律**：复盘新提炼的经验，① 若已被现有 `concepts/01..12` 或 `playbooks/01..11` 收录（或属其 `not:` 边界微调），直接走快轨 Enrich 稳定卡，严禁残留在本表当僵尸条目；② 若与本表某条现有 `draft` 母条目共享同一底层精算机理（不区分主客队方向、不区分深浅盘微调），**强制归并（Fold）进同一母条目并合流累加支持票**，严禁拆成多条近义假设导致票数被分流卡死在 `1/5`、`2/5`；③ 仅当与全库稳定卡及本表母条目均正交独立且累计复发 $\ge 3$ 次时，才准 Mint 新建母条目；
> - **毕业转正与日落门禁**：满 5 场样本外前瞻检验且支持率 $\ge 70\%$（至少 $4/5$ 场支持） $\rightarrow$ 晋升 `status: stable` 单点并入对应 `wiki/playbooks/0X-*.md`（或更新其结构化 `not:` 排除边界）并从本活跃表归档至 `wiki/log.md`；满 5 场且反对数 $\ge$ 支持数 $\rightarrow$ 标记 `status: deprecated` 证伪移除并记录至 `wiki/log.md`；满 5 场胜率 $40\% \sim 60\%$ $\rightarrow$ 观察期延长至 10 场；到达 `stale_after`（超过 21 天）无新增有效样本触发 $\rightarrow$ 自动日落移除并记录至 `wiki/log.md`。

| 假设母条目（Canonical Hypothesis — 主客通用、同源归并） | 残差分类 | 复发计数 `r/3` | 提出日期 | `stale_after` | 当场检查动作与目标宿主卡 | 关联论文 | 支持 | 反对 | 样本 | OKF 状态与进度 |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- | ---: | ---: | ---: | :--- |
| 欧亚跨市场浅开/高水阻上（欧降诱买热门而亚盘浅卡一档或借利空升平半挂满水 $\ge 1.00$、受让压低水）且认知契约卡定性“诱买热门”时，让球守受让下盘，胜平负双选强制绑定【受让独赢+平】 | `Gap-1` | `3/3` | 2026-10-11 | 2026-11-26T00:00:00Z | 核验欧亚折合水差 $\Delta_{\text{AH-1X2}}$ 与主副盘区分，双选方向与诱盘定性严格对齐（目标宿主：`playbooks/03`） | `2022_Constantinou`；`2004_Levitt`；`2023_Aiyer` | 4 | 0 | 4 | `draft` ⏳ 待验证 (4/5) |
| 四分盘（半一 `-0.75` `half_refund`）上盘挂满水且五巨头平赔高企（$\ge 3.50$）叠加小球卡口时，指向净胜 1 球（让平 `1:0/2:1`）而非直接闷平 | `Gap-2` | `3/3` | 2026-10-11 | 2026-11-26T00:00:00Z | 平赔 $\ge 3.50$ 时慎推闷平首选、优先核验净胜 1 球让平（目标宿主：`playbooks/06`） | `2023_Hegarty_Whelan`；`2017_Feng`；`2023_Aiyer` | 4 | 0 | 4 | `draft` ⏳ 待验证 (4/5) |
| 热门方（无论主客或强升深盘挂满水 $\ge 1.05$）单边大热连降，但欧指平赔极端顶高（$\ge 3.90\sim 4.00$）驱赶散户分流时，严防高平赔筹码真空 `0:0/1:1` 通杀两头 | `Gap-1` | `3/3` | 2026-10-17 | 2026-11-26T00:00:00Z | 极低热门大热或跳档满水且平赔 $\ge 3.90$ 时，次选必做冷平防守对冲（目标宿主：`playbooks/02` & `11`） | `2004_Levitt`；`2605.30209` | 4 | 0 | 4 | `draft` ⏳ 待验证 (4/5) |
| 名气强队（强强对话或客场深让 $\le -1.0$，或伤停 $\ge 8$ 人中轴全灭）逆势升盘挂满水（$\ge 1.00$）、临盘 6h 平博滞涨反抽或伴随 $\ge 3.5$ 超大球对攻时，防范高位空心诱多，严禁单挑穿盘 | `Gap-2` | `3/3` | 2026-10-14 | 2026-11-27T00:00:00Z | 核查深盘满水 + 临盘 6h 平博反抽 + 伤停基本面与超大球对攻解构（目标宿主：`playbooks/04` & `07`） | `2004_Levitt`；`2017_Feng`；`2605.30209` | 4 | 0 | 4 | `draft` ⏳ 待验证 (4/5) |
| 外围亚盘稳守或临盘恢复 `-0.25`（实盘贴水符合动态公允 $w_{\text{fair}}(-0.25) \in [1.02, 1.16]$）且平博去水居首时，体彩单边杀水系被动防穿（或借伤退平半后临盘平博折返回跌），严禁反向否决正路 | `Gap-3` | `3/3` | 2026-11-02 | 2026-11-26T00:00:00Z | 核查外围欧亚动态公允自洽与临盘 6h 平博折返方向，物理隔离体彩噪音（目标宿主：`playbooks/09` & `10`） | `2022_Constantinou`；`2023_Hegarty_Whelan`；`2605.30209` | 3 | 0 | 3 | `draft` ⏳ 待验证 (3/5) |
| 均势浅盘退/卡 `-0.25` 送打平输半便宜且五巨头平赔压低至 $\le 3.35$ 设防时，按 OO-EPC 去水概率主权锁定【平+让球方】或受让夺权态【受让独赢+平】 | `Gap-2` | `3/3` | 2026-11-05 | 2026-11-26T00:00:00Z | 核对五巨头平赔 $\le 3.35$、$w_{\text{fair}}(-0.25)$ 公允残差与三端去水概率主权（目标宿主：`playbooks/05`） | `2022_Constantinou`；`2004_Levitt` | 3 | 0 | 3 | `draft` ⏳ 待验证 (3/5) |
| 弱势受让方欧指在中临盘微幅单调收紧（状态空间共同因子 $f_t$ 持久位移）而热门方升水时，警惕知情资金暗中建仓下盘 | `Gap-1` | `3/3` | 2026-10-19 | 2026-11-26T00:00:00Z | 弱势方微降且热门升水时排查 $\Delta_{\text{revert}} \approx 0$ 的持久位移，慎推上盘穿盘（目标宿主：`concepts/02`） | `2605.30209`；`2004_Levitt` | 1 | 0 | 1 | `draft` ⏳ 待验证 (1/5) |

---

## 五、19 篇顶刊学术原典消化融合总导航（OKF v0.2 Consolidated Provenance）

> 全部 19 篇顶刊学术论文（536/536 页精校验证 + 285 个结构化表格）的数学公式、实证表、图表视觉规律、物理页码英文原句锚点与适用边界已 100% 消化融合进 `concepts/01..12.md` 与 `playbooks/01..11.md`（完整 19 篇总矩阵见 [concepts/05-forecast-evaluation-and-bias-audit](concepts/05-forecast-evaluation-and-bias-audit.md) §四）：

1. **去水数学、四大流派分工与三大合谋判别算子**：[concepts/01-de-vigging-and-oo-epc](concepts/01-de-vigging-and-oo-epc.md)（Goto, Takeishi & Yairi 2026 `2604.17194` OO-EPC 闭式去水与 90,014 场实证）+ [concepts/06-bookmaker-industrial-organization-and-bettor-biases](concepts/06-bookmaker-industrial-organization-and-bettor-biases.md)（Levitt 2004 `NBER w9422` 做市商主动持仓与净赔付极小化、Andrikogiannopoulou 2011 `SSRN 1786559` 94.9 万笔注单热手与赌徒谬误）+ [concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage](concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)（Kaunitz 2017 `1710.02824` 32 家机构群体共识与离群套利、Mandadapu 2024 `2403.16282` 19 维技统提纯与平局零召回瓶颈）。
2. **时序动力学、动态进球过程与首发信息整合**：[concepts/02-odds-timeseries-dynamics](concepts/02-odds-timeseries-dynamics.md)（Winkelmann 2026 `2605.30209` 状态空间共同因子 vs 单庄脉冲假摔、Bundesliga 2025 `2502.04321` 1Hz 高频微结构）+ [concepts/08-dynamic-goal-processes-and-skellam-coupling](concepts/08-dynamic-goal-processes-and-skellam-coupling.md)（Feng 2017 `1705.00791` 非齐次泊松 75–90 分钟进球激增、Egidi 2018 `1802.08848` 层次贝叶斯双泊松—赔率对数比耦合与 Skellam 分布）+ [concepts/09-bayesian-time-weighted-lineup-dynamics](concepts/09-bayesian-time-weighted-lineup-dynamics.md)（Macri 2025 `2508.05891` 离散时间动态负二项/Skellam、连续 Spike-and-Slab 收缩与伤停不背锅律）。
3. **欧亚跨市场均衡、走水欠识别定理与盘口层级互锁**：[concepts/03-asian-handicap-and-euro-mapping](concepts/03-asian-handicap-and-euro-mapping.md)（Constantinou 2022 `2103.11231` 欧亚 7 级折算与 39,995 场四分盘分裂期望、Hegarty & Whelan 2023 `MPRA 116925` 整球盘 3 方程 4 未知数走水欠识别定理与去泡沫 vs 弃守辨析）+ [concepts/04-handicap-tier-taxonomy](concepts/04-handicap-tier-taxonomy.md)（五大盘口层级分类学、9 档亚盘赔付退本精算矩阵与总进球/净胜球 $(T, D)$ 联合奇偶同余互锁）。
4. **结果偏见隔离、严格局部评分与 CORP 保序分解**：[concepts/05-forecast-evaluation-and-bias-audit](concepts/05-forecast-evaluation-and-bias-audit.md)（Aiyer 2023 `SSRN 4390596` 赛前决策过程与赛果偏见防火墙、Wheatcroft 2019 `JQAS` 对数无知度严格局部评分规则与 RPS 非局部性缺陷证明 + 19 篇原典总矩阵）+ [concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc](concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md)（Dimitriadis, Gneiting & Jordan 2021 `PNAS e2016191118` CORP PAV 保序回归可靠性图、$\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ 正交分解与 Mincer-Zarnowitz 残差归因映射）。
5. **滚动条件预测能力检验、随时有效 e-进程与防数据泄漏治理**：[concepts/11-conditional-predictive-ability-and-e-processes](concepts/11-conditional-predictive-ability-and-e-processes.md)（Giacomini & White 2006 `Econometrica` 有限滚动窗口条件预测能力 CPA 检验、Choe & Ramdas 2023 `2110.00115` 博弈论随时有效经验伯恩斯坦置信序列与 e-进程）+ [concepts/12-forecast-evaluation-pitfalls-and-rolling-validation](concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md)（Hewamalage 2023 `2203.10716` 数据泄漏与挑样本反模式、Wilkens 2026 `JSA` 奥卡姆剃刀滚动验证与 5 场样本外毕业/21 天日落规则）。
