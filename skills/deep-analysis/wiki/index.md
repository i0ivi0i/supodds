---
okf_version: "0.2"
---

# Deep Analysis 庄家做市知识库总索引 (`wiki/index.md`)

> **QRH 飞行手册**（遵循 [Google OKF v0.2](https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/SPEC.md) §8 渐进式披露，本地镜像见 `docs/specs/OKF-SPEC-v0.2.md`）：机长 SOP（`SKILL.md`）管 10 步工序；盘赔异动按 **§三** 按需单跳直读 **当场命中 2~3 张卡**，禁盲读未命中卡片。
>
> **束规约与进化门禁**：仅允许 `index.md`（根含 `okf_version: "0.2"`）、`log.md`、`concepts/`（含 [concepts/index.md](concepts/index.md) 与 [concepts/evidence/index.md](concepts/evidence/index.md)）、`playbooks/`（含 [playbooks/index.md](playbooks/index.md)）与 `computations/`（含 [computations/index.md](computations/index.md) 受证计算契约）；禁建 `raw/`、`references/`、`README.md` 与 Wiki 双链语法；禁写具体队名与 7 位编号。复盘执行 `Route -> Enrich -> Fold -> Four-Gate Mint`：Step A（Enrich `stable` + `process:blind-test`）、Step B（Fold `draft` 同机理归并 `+1` 并刷新 `stale_after` +21d UTC）、Step C（Mint 正交独立+过四门+`r>=3` 新建）；满 5 场 $\ge 70\%$ 转正入卡记 `log.md`，反对 $\ge$ 支持或超时日落。三大受证计算（§10，详规见 [q1-to-q6-sanctioned-queries](computations/q1-to-q6-sanctioned-queries.md)）：① `devig_oo_epc_batch`（限 **8 家非体彩核心** `177,2,545,281,80,432,115,82`，**严禁 `1129`**）；② **Query `#1..#6`**；③ Constantinou $w_{\text{fair}}(h)$（机构 ID 归 `config/datasources.json`）。

## 一、核心概念层 (`wiki/concepts/` · [目录索引](concepts/index.md))

* [01-de-vigging-and-oo-epc](concepts/01-de-vigging-and-oo-epc.md) - OO-EPC 去水、四大流派分工与三大合谋算子（掩护出货/共振设防/内幕警报）；绑定 `goto_2026`、`levitt_2004`、`kaunitz_2017`。
* [02-odds-timeseries-dynamics](concepts/02-odds-timeseries-dynamics.md) - 五窗口、状态空间共同因子 $f_t$ vs 单庄冲击 $e_{it}$、$\Delta_{\text{surge}}/\Delta_{\text{revert}}$；绑定 `winkelmann_2026`、`bundesliga_2025`、`macri_2025`。
* [03-asian-handicap-and-euro-mapping](concepts/03-asian-handicap-and-euro-mapping.md) - 欧亚 7 级折算、走水欠识别、四分盘 $w_{\text{fair}}$ 与去泡沫/弃守双态；绑定 `constantinou_2022`、`hegarty_whelan_2023`。
* [04-handicap-tier-taxonomy](concepts/04-handicap-tier-taxonomy.md) - 五大层级、9 档亚盘退本矩阵与 $(T, D)$ 联合奇偶同余互锁；绑定 `constantinou_2022`、`feng_2017`、`egidi_2018`。
* [05-forecast-evaluation-and-bias-audit](concepts/05-forecast-evaluation-and-bias-audit.md) - 结果偏见防火墙、严格局部 IGN 评分与 19 篇总矩阵入口；绑定 `aiyer_2023`、`wheatcroft_2019`。
* [06-bookmaker-industrial-organization-and-bettor-biases](concepts/06-bookmaker-industrial-organization-and-bettor-biases.md) - 主动持仓 $\text{NetPayout}_i = V(O_i w_i - 1)$ 与热手/赌徒谬误；绑定 `levitt_2004`、`andrikogiannopoulou_2011`。
* [07-multi-bookmaker-consensus-and-mispricing-arbitrage](concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md) - 群体共识、离群错价双向裁决与纯技统平局零召回瓶颈；绑定 `kaunitz_2017`、`mandadapu_2024`。
* [08-dynamic-goal-processes-and-skellam-coupling](concepts/08-dynamic-goal-processes-and-skellam-coupling.md) - 非齐次泊松 75–90m 激增、贝叶斯赔率对数比耦合（独立泊松暂停）；绑定 `feng_2017`、`egidi_2018`。
* [09-bayesian-time-weighted-lineup-dynamics](concepts/09-bayesian-time-weighted-lineup-dynamics.md) - 动态负二项/Skellam、Spike-and-Slab 收缩与伤停不背锅律；绑定 `macri_2025`。
* [10-corp-isotonic-reliability-and-mcb-dsc-unc](concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md) - PAV 保序回归可靠性图、$\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ 与四类残差归因；绑定 `dimitriadis_2021`、`wheatcroft_2019`。
* [11-conditional-predictive-ability-and-e-processes](concepts/11-conditional-predictive-ability-and-e-processes.md) - 有限窗口条件预测能力 CPA 与随时有效经验伯恩斯坦 e-进程；绑定 `giacomini_2006`、`choe_2023`。
* [12-forecast-evaluation-pitfalls-and-rolling-validation](concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md) - 防泄漏防挑样本、奥卡姆剃刀定律与 5 场转正/21 天日落；绑定 `hewamalage_2023`、`wilkens_2026`。
* [实证表子概念库 (concepts/evidence/)](concepts/evidence/index.md) - 19 篇学术原典 Tables/Figures 与英文原句总矩阵（13 张子卡，按需直读）。
* [受证计算契约库 (computations/)](computations/index.md) - 阶段 2 看数 `Query #1..#6` 关键帧下推与 `devig_oo_epc_batch` 去水受证计算契约（[q1-to-q6-sanctioned-queries](computations/q1-to-q6-sanctioned-queries.md)）。

## 二、11 大做市商操盘战法库 (`wiki/playbooks/` · [目录索引](playbooks/index.md))

* [01-head-fake · 假摔震仓](playbooks/01-head-fake.md) - 中盘退盘/满水，临盘回落且终盘 $\le$ 初盘；指向让球优势方独赢/赢盘。
* [02-reverse-inducement · 高赔真空](playbooks/02-reverse-inducement.md) - 散户扎堆低赔，亚盘拒防且大小 $\le 2.25$；指向高赔冷平或受让通杀。
* [03-price-over-handicap · 欧亚背离](playbooks/03-price-over-handicap.md) - 欧降引流，亚盘浅卡或满水拒赔净胜球；指向受让方下盘不败。
* [04-tiered-defense-mismatch · 低水深盘](playbooks/04-tiered-defense-mismatch.md) - 曝伤停/疲劳，平博皇冠逆势死卡 $\le 0.85$；指向优势方正路打穿。
* [05-draw-compression-lock · 平半锁平](playbooks/05-draw-compression-lock.md) - 退/卡 `-0.25` 中高水，五巨头平 $\le 3.35$；指向首选平（或受让领跑）。
* [06-ou-handicap-divergence · 大小卡口](playbooks/06-ou-handicap-divergence.md) - 亚深让，大小死卡 `2.25/2.5` 满水或退盘；指向净胜 1 球让平或闷平。
* [07-false-favorite-trap · 深盘派发](playbooks/07-false-favorite-trap.md) - 客让 $\le -1.0$ 满水 $\ge 1.00$，平博反弹+大 $\ge 3.5$；指向受让方对攻爆冷赢盘。
* [08-late-whipsaw-wash · 摇水降级](playbooks/08-late-whipsaw-wash.md) - 往返跳 $\ge 4$ 次或单侧 $>1.25$ 极端水；查主副盘降级避险。
* [09-crushing-vig-suppression · 单固共振](playbooks/09-crushing-vig-suppression.md) - 体彩 `HAD=None`；或体彩/马会与平博剪刀差；单固防平，剪刀差信平博。
* [10-multi-book-consensus-collapse · 公允自洽](playbooks/10-multi-book-consensus-collapse.md) - 稳/恢复 `-0.25`（$w \le w_{\text{fair}}+0.05$），平博 $\ge 40\%$；尊重自洽，首选让球方。
* [11-deep-water-resistance · 假摔闷平](playbooks/11-deep-water-resistance.md) - 中盘脉冲升深盘 $\ge 1.05$ 满水，平 $\ge 3.90$；防 `0:0/1:1` 闷平通杀。

## 三、盘赔微元特征快速路由

* [路由 1：欧降热门，亚盘（Q3/Q5）浅卡或 >= 1.02 → 欧亚背离](playbooks/03-price-over-handicap.md) - 对 [concepts/03](concepts/03-asian-handicap-and-euro-mapping.md) $w_{\text{fair}}$：借伤退后恢复属公允；初 `0.0` 受让低水后强升 `-0.25` 满水+大小 $\le 2.0$ 则锁【受让+平】。
* [路由 2：中盘退/满水，临盘回落（Q3 rebound_status / delta_w_late <= 0 / 前盘口收盘上盘水） → 假摔震仓](playbooks/01-head-fake.md) - 对 [concepts/02](concepts/02-odds-timeseries-dynamics.md) $\Delta_{\text{surge}}/\Delta_{\text{revert}}$；`-0.5` 对手重伤+平 $\ge 4.00$ 次选锁【平】；`delta_w_late >= +0.05` 转 [concepts/01](concepts/01-de-vigging-and-oo-epc.md)。
* [路由 3：均势退/卡 -0.25（Q3），五巨头平 <= 3.35（Q2） → 平半锁平](playbooks/05-draw-compression-lock.md) - 对 [concepts/04](concepts/04-handicap-tier-taxonomy.md) 与 [concepts/10](concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md) 概率主权：强升满水+极小锁【受让+平】，否则保【让球方+平】。
* [路由 4：深让 <= -1.0 满水或连退 1.0 + 平博拉升 >= +0.15 + 大小升至 >= 3.0 → 深盘派发](playbooks/07-false-favorite-trap.md) - 对 [concepts/06](concepts/06-bookmaker-industrial-organization-and-bettor-biases.md) 与 [playbooks/06](playbooks/06-ou-handicap-divergence.md)：让退大小升+平博暴涨，双选直覆【受让爆冷】。
* [路由 5：深让 <= -0.75，大小（Q4/Q6）死卡 2.25/2.5 或 2.75 转 3.0 @ >= 1.04 → 大小卡口](playbooks/06-ou-handicap-divergence.md) - 对 [concepts/08](concepts/08-dynamic-goal-processes-and-skellam-coupling.md) $(T,D)$ 奇偶锁，平 $\ge 3.50$ 锁让平，$\le 3.30$ 防闷平。
* [路由 6：脉冲升深盘 >= 1.05 满水（Q3/Q5），平 >= 3.90（Q2） → 假摔闷平](playbooks/11-deep-water-resistance.md) - 对 [concepts/06](concepts/06-bookmaker-industrial-organization-and-bettor-biases.md) 平局厌恶真空，防 `0:0/1:1` 通杀。
* [路由 7：体彩 HAD=None 或剪刀差（gap_vs_pin_latest_pct） → 单固共振](playbooks/09-crushing-vig-suppression.md) - 对 [playbooks/10](playbooks/10-multi-book-consensus-collapse.md) 与 [concepts/07](concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md)：外围恢复 `-0.25` 合公允且平博 $\ge 40\%$ 居首禁砍第一主权。
* [路由 8：爆伤停（Q1），亚盘反升或死焊 <= 0.85（Q3） → 低水深盘](playbooks/04-tiered-defense-mismatch.md) - 对 [concepts/09](concepts/09-bayesian-time-weighted-lineup-dynamics.md) 伤停不背锅律，非 $\ge 8$ 人空心造势则顺庄。
* [路由 9：商业降赔造势，平博不动（|delta|<1%）且亚 delta_w_late>0 → 去水与合谋算子](concepts/01-de-vigging-and-oo-epc.md) - 核三大合谋算子与 [concepts/05](concepts/05-forecast-evaluation-and-bias-audit.md)、[concepts/11](concepts/11-conditional-predictive-ability-and-e-processes.md)、[concepts/12](concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md)。

## 四、待验证池（OKF `draft` — 5 场样本外流转制）

> **Step A/B/C**：`r>=3` 立项（`Noise` 仅记 `journal.md`）；同机理强制 Fold 合流；5 场前瞻 $\ge 70\%$ 转正，反对 $\ge$ 支持或超 21d 日落入 `log.md`。

* [H1 · 欧亚跨市场浅开/高水阻上（宿主：playbooks/03）](playbooks/03-price-over-handicap.md) - `Gap-1｜r=3/3｜2026-10-11｜stale_after: 2026-11-26T00:00:00Z｜4胜/0负/4场｜draft ⏳ 待验证(4/5)`；欧降诱买热门而亚盘浅卡一档或借利空升平半挂满水 $\ge 1.00$、受让压低水且契约卡定性诱买热门时，让球守受让下盘、胜平负双选绑【受让独赢+平】；检查：核验欧亚折合水差 $\Delta_{\text{AH-1X2}}$ 与主副盘区分，双选与诱盘定性对齐；原典：`2022_Constantinou; 2004_Levitt; 2023_Aiyer`。
* [H2 · 四分盘满水+高平+小球卡口（宿主：playbooks/06）](playbooks/06-ou-handicap-divergence.md) - `Gap-2｜r=3/3｜2026-10-11｜stale_after: 2026-11-26T00:00:00Z｜4胜/0负/4场｜draft ⏳ 待验证(4/5)`；四分盘（半一 `-0.75` `half_refund`）上盘挂满水且五巨头平赔 $\ge 3.50$ 叠加小球卡口时，指向净胜 1 球（让平 `1:0/2:1`）而非闷平；检查：平赔 $\ge 3.50$ 时慎推闷平首选、优先核验净胜 1 球让平；原典：`2023_Hegarty_Whelan; 2017_Feng; 2023_Aiyer`。
* [H3 · 热门单边连降+极端高平真空（宿主：playbooks/02 & 11）](playbooks/11-deep-water-resistance.md) - `Gap-1｜r=3/3｜2026-10-17｜stale_after: 2026-11-26T00:00:00Z｜4胜/0负/4场｜draft ⏳ 待验证(4/5)`；热门方（无论主客或强升深盘满水 $\ge 1.05$）单边大热连降但欧指平赔顶高 $\ge 3.90\sim 4.00$ 驱赶散户时，严防 `0:0/1:1` 通杀两头（关联 [playbooks/02](playbooks/02-reverse-inducement.md)）；检查：极低热门或跳档满水且平 $\ge 3.90$ 时次选必做冷平对冲；原典：`2004_Levitt; 2605.30209`。
* [H4 · 名气强队升深盘/重伤+平博反抽/超大球（宿主：playbooks/04 & 07）](playbooks/07-false-favorite-trap.md) - `Gap-2｜r=3/3｜2026-10-14｜stale_after: 2026-11-27T00:00:00Z｜4胜/0负/4场｜draft ⏳ 待验证(4/5)`；名气强队（强强或客让 $\le -1.0$，或伤停 $\ge 8$ 人中轴全灭）逆势升盘挂满水 $\ge 1.00$、临盘平博滞涨反抽或伴随 $\ge 3.5$ 超大球对攻时防高位空心诱多禁单挑穿盘（关联 [playbooks/04](playbooks/04-tiered-defense-mismatch.md)）；检查：核查深盘满水+平博反抽+伤停基本面与超大球解构；原典：`2004_Levitt; 2017_Feng; 2605.30209`。
* [H5 · 外围稳/恢复 -0.25 合公允 vs 体彩杀水（宿主：playbooks/09 & 10）](playbooks/10-multi-book-consensus-collapse.md) - `Gap-3｜r=3/3｜2026-11-02｜stale_after: 2026-11-26T00:00:00Z｜3胜/0负/3场｜draft ⏳ 待验证(3/5)`；外围亚盘稳守或临盘恢复 `-0.25`（贴水合 $w_{\text{fair}}(-0.25) \in [1.02, 1.16]$）且平博去水居首时，体彩杀水系被动防穿（或借伤退平半后临盘折返），禁反向否决正路（关联 [playbooks/09](playbooks/09-crushing-vig-suppression.md)）；检查：核查外围欧亚公允自洽与平博折返方向，隔离体彩噪音；原典：`2022_Constantinou; 2023_Hegarty_Whelan; 2605.30209`。
* [H6 · 均势退/卡 -0.25 + 五巨头平 <= 3.35 锁平（宿主：playbooks/05）](playbooks/05-draw-compression-lock.md) - `Gap-2｜r=3/3｜2026-11-05｜stale_after: 2026-11-26T00:00:00Z｜3胜/0负/3场｜draft ⏳ 待验证(3/5)`；均势浅盘退/卡 `-0.25` 送打平输半便宜且五巨头平赔压低至 $\le 3.35$ 设防时，按 OO-EPC 概率主权锁【平+让球方】或【受让独赢+平】；检查：核对五巨头平 $\le 3.35$、$w_{\text{fair}}(-0.25)$ 残差与三端去水概率主权；原典：`2022_Constantinou; 2004_Levitt`。
* [H7 · 弱势受让方欧指中临盘微幅单调收紧（宿主：concepts/02）](concepts/02-odds-timeseries-dynamics.md) - `Gap-1｜r=3/3｜2026-10-19｜stale_after: 2026-11-26T00:00:00Z｜1胜/0负/1场｜draft ⏳ 待验证(1/5)`；弱势受让方欧指中临盘微幅单调收紧（$f_t$ 持久位移）而热门方升水时警惕知情资金建仓下盘；检查：排查 $\Delta_{\text{revert}} \approx 0$ 持久位移，慎推上盘穿盘；原典：`2605.30209; 2004_Levitt`。

## 五、19 篇学术原典总导航（536/536 Pages Verified）

* [05-nineteen-papers-execution-matrix](concepts/evidence/05-nineteen-papers-execution-matrix.md) - 全库 19 篇顶刊原典完整执行落点与英文原句总矩阵；按专题实证子卡入口见 [concepts/evidence/](concepts/evidence/)。
