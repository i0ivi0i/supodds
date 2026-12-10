# 待验证草稿与修订提案池（OKF Drafts）

本页是 [Wiki 总索引](../index.md) 的 OKF v0.3 `status: draft` 候选假设与修订提案入口（无 frontmatter，符合 OKF §8）。

## 活跃草稿（`status: draft`）

* [H1 · 欧亚跨市场浅开/高水阻上](H1.md) - 【本地草稿假设】同机构同时间欧降而亚盘浅卡或升平半挂满水时，经三端比较且排除公允高水与临盘补档压水后，检验受让不败方向在 1X2 影子观测中的样本外正期望。
* [H2 · 四分盘满水+高平+小球卡口](H2.md) - 【本地草稿假设】四分盘（半一 -0.75 half_refund）上盘高水叠加五巨头高平赔与小球卡口时，在排除大小球同步升档与掩护出货后，用于纯亚盘净胜一球口径复盘追踪。
* [H3 · 热门单边连降+极端高平真空](H3.md) - 【本地草稿假设】热门方单边大热连降或强升深盘挂超满水且欧指平赔顶高至极端区间驱赶散户时，检验平局在 1X2 影子观测中的冷平对冲与通杀两头样本外期望。
* [H4 · 深盘满水派发+平博反抽/超大球冷门](H4.md) - 【本地草稿假设】热门深让同盘或退盘挂满水、平博欧指全周期走弱反抽并叠加超大球对攻或大小球退盘压平时，在满足全周期欧指升热或领先盘背离边界下检验 1X2 冷门影子观测期望。
* [H5 · 外围稳/恢复 -0.25 合公允 vs 体彩杀水](H5.md) - 【本地草稿假设】外围亚盘稳守或临盘恢复平半且贴水贴合公允区间、平博去水居首时，识别体彩杀水系被动防穿噪音，检验正路让球方独赢在 1X2 影子观测中的样本外期望。
* [H6 · 均势退/卡 -0.25 + 五巨头平 <= 3.35 锁平](H6.md) - 【本地草稿假设】均势浅盘退守或停在平半送打平输半便宜且五巨头平赔压低至 3.35 及以下设防时，检验按 OO-EPC 概率主权锁平或受让不败在 1X2 影子观测中的样本外期望。
* [H7 · 弱势受让方欧指中临盘微幅单调收紧](H7.md) - 【本地草稿假设】弱势受让方欧指在中盘至临盘出现微幅单调持久收紧而热门方升水时，识别潜在知情资金建仓下盘，用于纯亚盘受让方防穿口径复盘追踪。
* [H8 · 深盘退 0.25 档消化水位后欧指全升+退后 0/7 热门低水+大小球同步退盘](H8.md) - 【本地草稿假设】深盘临盘退 0.25 档后非体彩欧指全周期升热、退后主流亚盘热门低水 0/7 且末段再升水叠加大小球同步退盘时，检验解绑首选至冷平或受让不败的样本外正期望。
* [H9 · 深盘连退 >=0.5 档后新档挂低水掩护（降盘+降水送便宜）](H9.md) - 【本地草稿假设】初盘深让全周期跨档连退 >=0.5 档、非体彩欧指普升且平博暴跌零回吐并叠加开放大球时，即便新档挂低水，检验其是否属降盘降水诱买掩护及 1X2 冷门正期望。

## 已收口 / 退役归档（`status: deprecated`）

* [修订提案：draw-compression-lock · channel-2-dead-line-zero-fav-low-water-brave-draw-primary](proposal-draw-compression-lock-channel-2-dead-line-zero-fav-low-water-brave-draw-primary.md) - 目标：`/playbooks/draw-compression-lock.md`；替代：`/playbooks/draw-compression-lock.md`；新增通道 2（死盘满水卡平勇敢首选平，明确不限大小球盘口）：在未触发极端跨盘连退或全网极限超满水崩盘的前提下，当终盘处于中浅盘（|h| <= 0.5）且盘口死卡未形成全网跨盘退档（主流中位数初终盘位不变或仅少数机构单步微退 < 0.5 档）+ 主流亚盘热门低水 0/7 + 平博全周期热门去水实质走弱 <= -3.0pp 且非体彩欧指 >= 60% 升热 + 后台站受让端 + mondrian_draw_alert 为真（或平局去水 >= 22%）时，直接打破 <= 2.5 小球限制与 12pp 落差封锁，扶正平局为首选、原热门退次选对冲（信心封顶中、禁入稳健 2 串 1）；凡热门低水 >= 1/7 或已触极端崩盘优先级条款者严禁套用。
* [修订提案：false-favorite-trap · extreme-super-high-water-collapse-exempts-primary-gap-guard](proposal-false-favorite-trap-extreme-super-high-water-collapse-exempts-primary-gap-guard.md) - 目标：`/playbooks/false-favorite-trap.md`；替代：`/playbooks/false-favorite-trap.md`；在 §四③ 中与“全周期跨盘连退 >= 0.5 档”并列纳入数学等价的“单步退档至中浅盘（|h| <= 0.5）后全网继续跌穿极限超满水（核心尖锐或主流任一 >= 1.05 且 >= 5/7 站 >= 1.00、delta_w_late >= +0.10 零回吐，且至少 1 家亚洲或主流标杆已率先连退 >= 0.5 档）”，须同时满足非体彩欧指 >= 80% 升热、同盘热门低水 0 家、平博全周期跌幅 <= -8.0pp 且临盘未回稳以及大小球退盘或大球升水走冷，方可豁免护栏 a 的 12pp 落差限制并开放受让胜与平双覆对质。
* [修订提案：false-favorite-trap · shallow-unbind-draw-preservation-and-primary-gap-guard](proposal-false-favorite-trap-shallow-unbind-draw-preservation-and-primary-gap-guard.md) - 目标：`/playbooks/false-favorite-trap.md`；替代：`/playbooks/false-favorite-trap.md`；修正中浅盘全共识解绑的 1X2 落槌与双选结构：当亚盘退至半球满水确认受让不败合集 >50%、但热门去水仍显著高于受让胜且平局概率 >=20% 时，解绑优先在后台让球兑现受让不败；若前台仍决定解绑扶正受让端，或遇 VA 重叠且全网受让低水时，1X2 双选须优先保留平局对冲，严禁仅凭开放大球盘机械切掉平局导致受让端赢盘但胜平负双黑。
* [修订提案：head-fake · head-fake-late-euro-rebound-and-missing-lineup-gate](proposal-head-fake-head-fake-late-euro-rebound-and-missing-lineup-gate.md) - 目标：`/playbooks/head-fake.md`；替代：`/playbooks/head-fake.md`；在 DRIFT_ALERT 状态下收紧假摔回吐判定：当近3小时非体彩欧指多数升热且未回压初盘，或优势方存在 >=5 人伤停含核心中轴且缺正式首发时，禁止仅凭亚盘退档后留低水判定为假摔护热并抢占 1X2 首选，须降权为竞争解释并交由三端对质。
* [修订提案：price-over-handicap · high-ou-shallow-line-draw-protection-against-blind-two-way](proposal-price-over-handicap-high-ou-shallow-line-draw-protection-against-blind-two-way.md) - 目标：`/playbooks/price-over-handicap.md`；替代：`/playbooks/price-over-handicap.md`；在浅盘（0.0 / -0.25）配高大小球盘口（>= 3.0）场景中细化“大球走两头”禁区：1）平半 -0.25 盘若全网热门低水 0/7（全部受让低水护打平赢半）+ 平博全周期走弱 <= -3.0pp + 后台站受让端 + mondrian_draw_alert 与 venn_abers_overlap 同真且平赔 >= 3.85 时，次选优先纳入平局防范高比分平局；2）平手 0.0 盘若第 3 步大球满水 >= 1.00 压低小球 <= 0.86（首选转小球）+ 首选方实质缺阵 >= 5 人且无首发 + mondrian_draw_alert 与 venn_abers_overlap 同真 + 平赔现 >= 0.35 显著下压时，次选优先纳入平局防范低比分闷平；常规低水护盘均势局不受影响。
