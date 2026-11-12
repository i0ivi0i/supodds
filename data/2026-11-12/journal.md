# 2026-11-12 记忆日志

## 赛程抓取（20:21）

- **销售日**：2026-11-12（周四），当日开售 **6 场**（周四001 ～ 周四006（共 6 场））。
- **抓取方式**：`ingest_spider.py --mode schedule`，目标 `https://jc.titan007.com/xml/bf_jc.txt?1794486078753`，`impersonate: "safari184_ios"`，状态 `200`。
- **落盘**：`data/2026-11-12/meta.md` 已同步更新。
- **阶段一物理进货与 M1 验收（`GATE_FINAL=0`，欧指 `21/21 FULL`）**：
  - `data/2026-11-12/2981457.db`（`周四001 土耳其 vs 比利时`，SHA256: `6202db721402bdfab581b555167af8a02d248715f44383955bfcce08c1f03413`）
  - `data/2026-11-12/2981555.db`（`周四002 亚美尼亚 vs 塞浦路斯`，SHA256: `3bf6501bc98f728516e4bed3ebff4593c059a90b31c75f4be511c74fa3306b32`）
  - `data/2026-11-12/2981556.db`（`周四003 阿尔巴尼亚 vs 芬兰`，SHA256: `195b54f0a284de0d9037c201a34ade8373fbbbd18bdb096b988cd7fce1198104`）
  - `data/2026-11-12/2981558.db`（`周四004 黑山 vs 拉脱维亚`，SHA256: `a29f6a5f6fcba83d9531c283b6c7d2bf7549a8d59a5b3d735c28fbeae1ad9719`）
  - `data/2026-11-12/2981460.db`（`周四005 英格兰 vs 克罗地亚`，SHA256: `5d2e32c8aa8f57ad02db547398b1889145354966939d9ca4fd68cf6f9063d208`）
  - `data/2026-11-12/2981459.db`（`周四006 捷克 vs 西班牙`，SHA256: `fcd97cff5bc66812384b9d06fee9da6914953fb9d5966c9baee720503e32c487`）

---

## 深度分析

### 周四001 欧国联：土耳其 vs 比利时 (`matchId=2981457`)

#### announce.comprehensive_assessment

```yaml
match_header: "周四001 | 2981457 | 土耳其 vs 比利时 | 开球 2026-11-13 01:00 | 分析 2026-11-12 20:52"
picks:
  1x2_primary: "平"
  1x2_secondary: "胜"
  ah: "[+1] 让胜（土耳其受让 +0.5 赢盘）"
  ou: "首选 大 3.25；次选 大 3.0"
poisson_status: "暂停（未算）"
oo_epc_probabilities: "胜 26.9% / 平 23.5% / 负 49.5%（平博 177 即时盘 3.56/4.05/1.98 OO-EPC 去水；综合修正概率：胜 28.5% / 平 25.5% / 负 46.0%）"
coverage: "FULL (21/21，无缺项)"
key_points:
  - "[W1/W2] 亚盘从初盘客让 -0.75 全线退守 -0.5 生死盘，且临盘客水剧烈反抽至 0.97~0.99 满水（平博 47 delta_w_late=+0.14，皇冠 3 +0.14），触发 N 型满水派发。"
  - "[W2] 必发(2)与皇冠(545)欧指客胜从 1.71 暴涨至 2.00/1.97（去水暴跌 -7.12%/-7.83%），唯体彩(1129)逆势压低客胜至 1.71（剪刀差 +5.09%）顺应名气引流。"
  - "[W4] 比利时锋线核心卢卡库、奥彭达与后腰奥纳纳、拉维亚 4 大中轴缺阵，盘口同步退档升满水属【真弃守出货】。"
doubts:
  - "[阵容未发布: 0行, 待开球前30-45m临盘复核] 赛前首发未出，需防临盘最后30分钟水位回落。"
contradictions:
  - "[W3/W6] 体彩(1129)与马会(432)客胜 1.71 偏低 vs 平博(177)/必发(2)/皇冠(545)退盘升水（Levitt 2004 散户偏见纠偏 + Constantinou 2022 让球防守优先），锁定土耳其受让不败。"
confidence: "中"
risks:
  - "若临盘30m平博(47)与皇冠(3)重回客让-0.75或将-0.5客水砸回<=0.86（触发F1），则弃守假说推翻。"
```

#### announce.memory_summary

```yaml
card_version: 3
identity:
  matchId: "2981457"
  league: "欧国联"
  homeTeam: "土耳其"
  awayTeam: "比利时"
  kickoffTime: "2026-11-13 01:00"
  analysisTime: "2026-11-12 20:52"
regime:
  league_tier: "国家队赛事"
  ah_tier_and_refund: "客让 ; no_refund(半球生死-0.5/-1.5)"
  ou_tier: "开放大球(>=2.75)"
market_vector:
  ah_line_water: "t0(-0.5/1 @ 0.85~0.90) -> t_ext2(15:01平博退-0.5 @ 0.85客水 / 13:42皇冠-0.5 @ 0.83) -> t_latest(-0.5 @ 0.99/0.97/0.90 客队上盘水, CID=47/3/1)"
  euro_1x2: "t0(3.49/3.87/1.94 | 4.30/4.50/1.71) -> t_latest(3.56/4.05/1.98 | 3.50/3.80/1.85 | 3.50/4.05/1.97, CID=177/115/545)"
  ou_line_water: "t0(3.0 @ 0.79 / 3.25 @ 1.00) -> t_ext(3.25 @ 1.07~1.08) -> t_latest(3.25 @ 0.99/0.98 大球水, CID=47/3)"
  tier_divergence: "尖锐(177/47: 客胜1.98升水, 亚盘退-0.5@0.99满水 delta_w_late=+0.14) vs 商业(545/281: 客胜从1.71/1.70暴涨至1.97/1.95) vs 交易所(必发2: 客胜1.71->2.00暴跌-7.12%) vs 体彩散户雷达(1129: 客胜1.73->1.71剪刀差+5.09%诱客隔离)"
  tension_scalars:
    delta_p_pin: "-0.25% (平博177客胜49.80%->49.55%; 必发2客胜56.99%->49.86%暴跌-7.12%)"
    revert_ratio: "100% | delta_w_late: +0.14 (平博+0.14收0.99满水, 皇冠+0.14收0.97, 188Bet+0.17, 澳彩+0.10, Bet365+0.05收0.98) | delta_over_late: +0.01 (平博+0.01, 皇冠-0.03)"
    ah_euro_gap: "+0.03水差 (平博-0.5公允客水1.018, 实盘0.99但从-0.75退档且末段反抽+0.14满水阻兑付)"
wiki_scan:
  table: "index.md#三"
  rows: 9
  matched: 2
wiki_hits:
  - page: "concepts/01-de-vigging-and-oo-epc"
    status: "stable"
    not_check: "passed"
    trigger: "体彩(1129)压客胜1.71(去水54.64%)与平博(177)1.98(49.55%)形成+5.09%逆向剪刀差，必发(2)/皇冠(545)客胜暴跌-7.12%/-7.83%且亚盘临盘反抽delta_w_late=+0.14至0.99满水"
    effect: "触发【掩护出货算子】，识破零售端借比利时名气低赔吸筹、外围退盘满水派发筹码，锁定土耳其[+1]让胜与双选【平+胜】"
  - page: "playbooks/07-false-favorite-trap"
    status: "stable"
    not_check: "passed"
    trigger: "客场名气强队比利时从-0.75退至-0.5挂0.97~0.99满水，伴随3.25球大盘互捅预期"
    effect: "防范客让名气队高水派发与防线对攻解构，坚定支持主场土耳其受让抢分"
data_ref:
  ontology_version: "ontology_v7"
  evo_task_id: "task_ffab86d0620c49e1869582e6aa95daf6"
  seven_tables_zero_truncation: true
  constraints_checked: ["constraint_timestamp_order","constraint_seven_tables_only","constraint_no_fabrication","constraint_team_info_shape","constraint_euro_cids","constraint_static_vs_movement_scope","constraint_team_info_completeness","constraint_ah_ou_mainline_disambiguation","constraint_cross_market_cid_mapping","constraint_movement_no_limit_and_source_dedup","constraint_movement_time_window_split","constraint_commercial_vs_sharp_anchor","constraint_handicap_water_grounding","con_seven_tables_zero_limit","con_sporttery_pinnacle_crosscheck","con_ah_open_to_close_full_chain","con_three_market_mandatory_join","constraint_anti_injury_falsification","constraint_odds_devig_before_compare","constraint_handicap_movement_direction"]
  constraints_total: "20"
  constraints_failed: []
  constraints_source: "resolve"
  resolve_truncated: false
  truncated_events: []
  events_count: 14
  semantic_calls_count: 2
  roster_target: "21"
  resolved_count: "21"
  euro_coverage: "FULL (21/21)"
  db_path: "data/2026-11-12/2981457.db"
  db_sha256: "6202db721402bdfab581b555167af8a02d248715f44383955bfcce08c1f03413"
  odds_cutoff: "2026-11-12 20:09"
  devig: "OO-EPC"
  coverage: "FULL (21/21)"
  research:
    paper_application: "paper-application-v2"
    analysis_version: "2981457+2026-11-12 20:52"
    odds_companies_time: "21家欧指与7家亚盘/大小球截至2026-11-12 20:09"
    injury_source: "球队基本情况表（主队4人伤停，客队4人伤停；阵容0行）"
decision:
  context:
    injury_verification: "[阵容未发布: 0行, 待开球前30-45m临盘复核] 主队土耳其缺伊尔迪兹、巴尔达克彻、穆尔杜尔、西米尔(4人)；客队比利时缺卢卡库、奥彭达、A·奥纳纳、拉维亚(4人)"
    motivation: "欧国联焦点战，以盘赔退档升满水为准"
    not_collected: "按设计不采集"
  primary: "平"
  secondary: "胜"
  three_dimensions:
    winner: "首选平局，次选土耳其主胜"
    margin: "[+1] 让胜（土耳其受让 +0.5 赢盘）"
    total_goals: "小 3.25 / 大 3.0（2:2 或 2:1）"
  probabilities:
    home: 0.285
    draw: 0.255
    away: 0.460
    source: "基于平博(177)OO-EPC基准(26.9%/23.5%/49.5%)结合必发/皇冠客胜暴跌-7%与亚盘退-0.5满水反抽修正"
  confidence: "中"
ten_steps:
  - {step: 1, name: "亚盘", answer: "[W1][W2][W7] 初盘中盘（客让-0.75退-0.5生死盘 no_refund）；折合-0.5对实盘-0.5吻合但末段反抽满水；7家从-0.75退-0.5且上盘客水反抽至0.97~0.99（delta_w_late=+0.14），支持土耳其+0.5下盘。", evidence: "ev_sql_03/08：皇冠(3)/Bet365(8)/188Bet(42)初盘-0.5/1退至-0.5；平博(47)15:01拐点0.85反抽至19:34的0.99(delta_w_late=+0.14)，皇冠(3)0.83反抽至0.97(+0.14)，Bet365(8)收0.98(+0.05)。"}
  - {step: 2, name: "欧指", answer: "[W2] 21/21 FULL；平博(177)客胜1.94->1.98，必发(2)1.71->2.00(-7.12%)、皇冠(545)1.71->1.97(-7.83%)、Bet365(281)1.70->1.95大举弃守客胜，体彩(1129)1.71孤立诱客。", evidence: "ev_sql_02与devig_oo_epc_batch：平博177去水26.94%/23.51%/49.55%，必发2主胜去水+5.27%、皇冠主胜+5.35%。"}
  - {step: 3, name: "大小球", answer: "[W2] 7家稳守3/3.5(3.25球)中高水0.91~1.00，支持开放进球（首选大3.25，次选大3.0）。", evidence: "ev_sql_04/09：平博(47)3.0@0.79升3/3.5@0.99(delta_over_late=+0.01)，皇冠(3)3/3.5@0.98(-0.03)，188Bet(42)0.94。"}
  - {step: 4, name: "泊松", answer: "不做泊松", evidence: "用户决策：暂停泊松，容易被庄家反向利用"}
  - {step: 5, name: "基本面", answer: "欧国联土耳其主场迎战比利时，比利时纸面名气占优易吸散户重注，盘口退档满水暴露客胜风险。", evidence: "ev_sql_01：比赛ID=2981457，欧国联，周四001，2026-11-13 01:00。"}
  - {step: 6, name: "伤停", answer: "[W4] [阵容未发布: 0行, 待开球前30-45m临盘复核] 主队伤停4人（伊尔迪兹、巴尔达克彻等），客队伤停4人（卢卡库、奥彭达、奥纳纳、拉维亚中轴全伤），盘赔同步退档满水定性为【真弃守出货】。", evidence: "ev_sql_01共9行（阵容0行，伤停8行）：比利时双中锋与双后腰同时缺阵，平博/皇冠/必发同步拉升客胜赔率并退盘。"}
  - {step: 7, name: "合理性", answer: "[W3][W6] 欧指–亚盘一致（外围欧降主升客与亚盘退-0.5满水同步弃客）、亚盘–大小球矛盾（退盘满水配3.25大球指向2:2/2:1主队爆冷）、欧指–大小球一致；经Levitt(2004)与Constantinou(2022)纠偏，锁定受让主不败。", evidence: "Winkelmann(2026)末段导数delta_w_late=+0.14>=+0.05且收0.99满水，触发N型二次派发Bull Trap。"}
  - {step: 8, name: "变动", answer: "早盘商业庄1.70低开造势，午后退盘-0.5短暂压水至0.83~0.85诱上，晚间19:30–20:09集体反抽至0.97~0.99满水派发，锁定【平+胜】。", evidence: "ev_sql_08显示平博/皇冠/188Bet在13:42–15:01假摔降水后，晚间20:06–20:09一致反抽+0.14~+0.17。"}
  - {step: 9, name: "关键点", answer: "[W1][W4][W7] 初盘中盘(-0.75退-0.5)，折合-0.5对实盘-0.5满水偏弱；[阵容未发布: 0行, 待开球前30-45m临盘复核] 客中轴4核伤停【真弃守出货】；三维落槌首选【平】、次选【胜】，[+1]让胜。", evidence: "平：大球3.25配-0.5满水，2:2/1:1通杀生死盘上盘；胜：必发与皇冠主胜去水暴涨+5.3%，土耳其主场具备2:1反杀能力；负：比利时锋线与后腰全灭且亚盘0.99满水拒防。"}
  - {step: 10, name: "风险", answer: "核心风险为赛前首发未出及比利时个人能力偷鸡；落槌六问全过，信心【中】。", evidence: "若临盘30m客水回落<=0.86则触发F1；当前双选【平+胜】与[+1]让胜完全自洽。"}
mechanism:
  graph_genes: "[掩护出货算子, 战法07：深盘高水派发与对攻解构型] | 演绎链：皇冠/必发初盘1.71低开吸筹 ➔ 卢卡库等4核缺阵下外围客胜暴涨至1.98~2.00 ➔ 亚盘从-0.75退-0.5且临盘反抽+0.14至0.99满水(体彩1.71逆向诱客) ➔ 锁土耳其[+1]让胜与平/胜。"
  contract_card:
    selection_and_exclusion: "首选【平】（25.5%）、次选【胜】（28.5%），保留客胜（46.0%）但因N型满水派发排除于双选外。物理弃守证据：①必发(2)与皇冠(545)客胜从1.71暴涨至2.00/1.97（去水暴跌-7.12%/-7.83%）；②主流亚盘从-0.75退守-0.5且晚间上盘客水反抽+0.14至0.97~0.99满水。"
    key_decision: "识别平博(47)/皇冠(3)晚间delta_w_late=+0.14反抽0.99满水为【N型二次派发（Bull Trap）】，隔离体彩(1129)1.71诱买噪音，锁定受让主不败。"
    bookmaker_hypothesis: "【假设】在无真实注额账本前提下：[初盘形态] 商业庄以1.71配-0.75高开利用比利时名气吸筹 -> [四流派去水对质] 必发(2)/皇冠(545)/Bet365(281)将客胜推高至1.95~2.00，平博(177)升至1.98，唯体彩(1129)压1.71（剪刀差+5.09%）引导散户追客 -> [临盘水位位移Δw] 亚盘退-0.5并在午后0.83假摔后晚间反抽至0.97~0.99满水（delta_w_late=+0.14） -> [算子裁决] 触发【掩护出货算子】，假设庄家借比利时名气向散户派发-0.5满水筹码，真实底牌看土耳其主场抢分。"
    competing_explanation: "竞争解释为“退-0.5高水仅是借卢卡库伤停阻上”。不占优原因：必发交易所客胜同步暴跌7.12%且晚间交割期水位不降反升至0.99满水，毫无临盘回防迹象。"
    net_payout_logic: "比利时作为大众热门集中度高，若1球赢盘庄家在0.99满水下赔付沉重；一旦打出2:2或2:1主不败，庄家通杀全部客胜与-0.5上盘重注。"
    evo_block: "【无违背·全量通过】体彩(1129)与平博(177)剪刀差+5.09%标定为【Levitt 2004 散户偏见雷达】隔离；20条block约束全过。"
    derivation_chain: "核心做市推导链：必发(2)/皇冠(545)客胜暴涨至2.00/1.97对冲体彩(1129)1.71诱买 ➔ 亚盘从-0.75退-0.5且临盘反抽delta_w_late=+0.14至0.99满水 ➔ 大小球3.25开放对攻放大比利时残阵防线漏洞 ➔ 触发掩护出货算子，落槌土耳其受让不败。"
    key_points: ["亚盘从-0.75退-0.5且临盘反抽+0.14至0.99满水", "必发/皇冠客胜从1.71暴涨至2.00/1.97", "体彩1.71逆向剪刀差+5.09%隔离"]
    doubts: ["赛前首发未出，需防临盘最后30m水位回落"]
    contradictions: ["体彩/马会1.71低赔 vs 外围全线退盘升水（按掩护出货算子裁决）"]
    risks: ["比利时若靠个人能力反击小胜将击穿+0.5防线"]
falsifiers:
  - {id: F1, statement: "若开球前30m平博(47)与皇冠(3)重升回-0.75或将-0.5客水砸至<=0.86，则弃守假设证伪。", metric: "亚盘盘口与客水(CID=47,3)", trigger: "盘口=-0.75 或 -0.5客水<=0.86", deadline: "2026-11-13 00:55", source: "亚盘变盘"}
  - {id: F2, statement: "若平博(177)客胜回落跌破<=1.82，则客胜派发证伪。", metric: "平博(177)客胜赔率", trigger: "最新客胜<=1.82", deadline: "2026-11-13 00:55", source: "欧指变盘"}
premortem:
  failed_because: "这场比赛最后输了（比利时客场赢球穿盘），是因为土耳其同样缺阵伊尔迪兹与巴尔达克彻4名主力，后防在高位对攻中被比利时替补锋线反击打穿。"
```

### 周四002 欧国联：亚美尼亚 vs 塞浦路斯 (`matchId=2981555`)

#### announce.comprehensive_assessment

```yaml
match_header: "周四002 | 2981555 | 亚美尼亚 vs 塞浦路斯 | 开球 2026-11-13 01:00 | 分析 2026-11-12 20:52"
picks:
  1x2_primary: "负"
  1x2_secondary: "平"
  ah: "[-1] 让负（塞浦路斯平手盘 0.0 低水不败）"
  ou: "首选 小 2.0；次选 小 2.25"
poisson_status: "暂停（未算）"
oo_epc_probabilities: "胜 32.3% / 平 32.3% / 负 35.5%（平博 177 即时盘 2.99/2.99/2.73 OO-EPC 去水；综合修正概率：胜 30.5% / 平 33.0% / 负 36.5%）"
coverage: "FULL (21/21，无缺项)"
key_points:
  - "[W1/W2] 6家主流亚盘从初盘主让 0/0.5 全线退至 0 平手盘，且主水顶死 1.00~1.04 满水、客水压至 0.80~0.85 低水（皇冠 delta_w_late=+0.24，Bet365 +0.25），主队优势彻底瓦解。"
  - "[W2] 平博(177)客胜从 3.29 暴砸至 2.73（去水 35.48% 跃升 +7.30% 反超主胜 2.99 的 32.26% 夺取第一主权），澳彩(80)客胜砸至 2.40、必发(2)砸至 2.74。"
  - "[W2] 大小球全线从 2/2.5 退守 2.0 球低水，指向 0:1 客胜或 0:0 闷平。"
doubts:
  - "[阵容未发布: 0行, 待开球前30-45m临盘复核] 马会(432)主胜仍留 2.43 低位，与主流退平手存在局部温差。"
contradictions:
  - "[W3/W6] 欧指–亚盘–大小球三盘高度一致（退平手客低水 + 欧指客胜夺权 + 2.0极小球），无结构性矛盾。"
confidence: "高"
risks:
  - "若临盘亚盘重回主让0/0.5或平博(177)主胜砸回<=2.50（触发F1），则反转客胜逻辑失效。"
```

#### announce.memory_summary

```yaml
card_version: 3
identity:
  matchId: "2981555"
  league: "欧国联"
  homeTeam: "亚美尼亚"
  awayTeam: "塞浦路斯"
  kickoffTime: "2026-11-13 01:00"
  analysisTime: "2026-11-12 20:52"
regime:
  league_tier: "国家队赛事"
  ah_tier_and_refund: "平手(0.0) ; full_refund(整球走水0/-1)"
  ou_tier: "小球锁死(<=2.25)"
market_vector:
  ah_line_water: "t0(0/0.5 @ 0.90~0.93) -> t_ext1(0/0.5 @ 1.05~1.15满水) -> t_latest(0 @ 1.04/1.04/1.02 主满水 vs 0.85/0.85/0.82 客低水, CID=47/3/1)"
  euro_1x2: "t0(2.21/3.25/3.29 | 2.17/3.20/3.05) -> t_latest(2.99/2.99/2.73 | 2.75/2.90/2.50 | 2.70/2.95/2.53, CID=177/115/545)"
  ou_line_water: "t0(2/2.5 @ 0.80~0.82) -> t_ext(2/2.5 @ 1.05~1.11满水) -> t_latest(2.0 @ 0.80/0.81, CID=47/3)"
  tier_divergence: "尖锐(177/47: 客胜2.73去水35.48%暴涨+7.30%反超主胜32.26%夺权, 亚盘退0客水0.85) vs 亚洲哨兵(80/545: 澳彩客胜2.40去水38.02%, 皇冠2.53) vs 交易所(必发2: 客胜2.74去水36.33%) vs 体彩(1129: 2.74/2.72/2.46同步倒向客胜与平)"
  tension_scalars:
    delta_p_pin: "+7.30% (平博177首选客胜从28.17%飙升至35.48%，主胜从43.28%崩塌-11.01%至32.26%)"
    revert_ratio: "0% (单边持久反转位移) | delta_w_late: +0.24 (皇冠+0.24、Bet365+0.25、澳彩+0.12将主水顶上1.00~1.04满水，客水压至0.80~0.85) | delta_over_late: -0.01 (退守2.0球)"
    ah_euro_gap: "-0.05水差 (平博0.0盘公允客水w_fair=0.3226/0.3548=0.909，实盘客水0.80~0.85显著低于公允水，强力护客)"
wiki_scan:
  table: "index.md#三"
  rows: 9
  matched: 1
wiki_hits:
  - page: "concepts/01-de-vigging-and-oo-epc"
    status: "stable"
    not_check: "passed"
    trigger: "平博(177)客胜去水+7.30%、必发(2)+6.87%、澳彩(80)+8.15%、皇冠(545)+6.81%四流派同步大举压低客胜并把亚盘从0/0.5退至0平手客低水(0.80~0.85)"
    effect: "触发【共振设防算子】与【内幕警报算子】，确认做市商全线反转夺权支持客队塞浦路斯，锁定首选【负】、次选【平】与[-1]让负"
data_ref:
  ontology_version: "ontology_v7"
  evo_task_id: "task_401bc27b085b48d19a5585c0b3ea5923"
  seven_tables_zero_truncation: true
  constraints_checked: ["constraint_timestamp_order","constraint_seven_tables_only","constraint_no_fabrication","constraint_team_info_shape","constraint_euro_cids","constraint_static_vs_movement_scope","constraint_team_info_completeness","constraint_ah_ou_mainline_disambiguation","constraint_cross_market_cid_mapping","constraint_movement_no_limit_and_source_dedup","constraint_movement_time_window_split","constraint_commercial_vs_sharp_anchor","constraint_handicap_water_grounding","con_seven_tables_zero_limit","con_sporttery_pinnacle_crosscheck","con_ah_open_to_close_full_chain","con_three_market_mandatory_join","constraint_anti_injury_falsification","constraint_odds_devig_before_compare","constraint_handicap_movement_direction"]
  constraints_total: "20"
  constraints_failed: []
  constraints_source: "resolve"
  resolve_truncated: false
  truncated_events: []
  events_count: 11
  semantic_calls_count: 2
  roster_target: "21"
  resolved_count: "21"
  euro_coverage: "FULL (21/21)"
  db_path: "data/2026-11-12/2981555.db"
  db_sha256: "3bf6501bc98f728516e4bed3ebff4593c059a90b31c75f4be511c74fa3306b32"
  odds_cutoff: "2026-11-12 20:07"
  devig: "OO-EPC"
  coverage: "FULL (21/21)"
  research:
    paper_application: "paper-application-v2"
    analysis_version: "2981555+2026-11-12 20:52"
    odds_companies_time: "21家欧指与7家亚盘/大小球截至2026-11-12 20:07"
    injury_source: "球队基本情况表（主队0人，客队1人；阵容0行）"
decision:
  context:
    injury_verification: "[阵容未发布: 0行, 待开球前30-45m临盘复核] 主队0人披露；客队塞浦路斯缺前锋卡库利斯(1人)，盘口逆伤停全线倒向客队属【做市借伤恐吓阻上/真防客队】"
    motivation: "欧国联保级/排名卡位战，盘口真金白银反转支持客队"
    not_collected: "按设计不采集"
  primary: "负"
  secondary: "平"
  three_dimensions:
    winner: "首选塞浦路斯客胜，次选平局"
    margin: "[-1] 让负（塞浦路斯平手盘低水不败）"
    total_goals: "小 2.0（次选 小 2.25，倾向 0:1 或 0:0）"
  probabilities:
    home: 0.305
    draw: 0.330
    away: 0.365
    source: "基于平博(177)即时OO-EPC去水(32.3%/32.3%/35.5%)结合澳彩(38.0%)/必发(36.3%)与亚盘0.0客低水(0.80~0.85)微调"
  confidence: "高"
ten_steps:
  - {step: 1, name: "亚盘", answer: "[W1][W2][W7] 初盘浅盘(0/0.5)全线退至0平手盘且客水压至0.80~0.85低水（主水1.00~1.04满水）；折合客让0.0低水对实盘0.0吻合偏强护客，7家一致支持塞浦路斯不败。", evidence: "ev_sql_03/08：平博(47)/皇冠(3)/Bet365(8)/澳彩(1)/易胜博(12)/188Bet(42)全员从0/0.5退至0平手，主水1.00~1.04、客水0.80~0.85(皇冠delta_w_late=+0.24, Bet365+0.25)。"}
  - {step: 2, name: "欧指", answer: "[W2] 21/21 FULL；平博(177)主胜从2.21崩至2.99(-11.01%)、客胜从3.29砸至2.73(+7.30%跃居第一)，澳彩(80)客胜2.40、威廉(115)2.50、必发(2)2.74四流派共振反转。", evidence: "ev_sql_02与devig_oo_epc_batch：平博177去水32.26%/32.26%/35.48%，澳彩80客胜38.02%，体彩1129同步倒向2.46(36.11%)。"}
  - {step: 3, name: "大小球", answer: "[W2] 主流从2/2.5满水(1.05~1.11)退盘至2.0球低水(0.77~0.81)，锁死总进球上限，首选小2.0、次选小2.25。", evidence: "ev_sql_04/09：平博(47)/皇冠(3)/Bet365(8)/188Bet(42)在19:36–19:49将2/2.5顶至1.05~1.11满水后退守2.0球@0.77~0.81。"}
  - {step: 4, name: "泊松", answer: "不做泊松", evidence: "用户决策：暂停泊松，容易被庄家反向利用"}
  - {step: 5, name: "基本面", answer: "欧国联C级弱旅对话，亚美尼亚主场名气溢价被市场彻底挤干，做市商真金白银倒向塞浦路斯。", evidence: "ev_sql_01：比赛ID=2981555，欧国联，周四002，2026-11-13 01:00。"}
  - {step: 6, name: "伤停", answer: "[W4] [阵容未发布: 0行, 待开球前30-45m临盘复核] 主队0人，客队缺前锋卡库利斯(1人)；客队伤停下盘口反而退平手压客低水，定性为【定价已消化/真防客胜】。", evidence: "ev_sql_01共2行（阵容0行，客队伤停1行）：11号卡库利斯肌肉问题。"}
  - {step: 7, name: "合理性", answer: "[W3][W6] 欧指–亚盘一致（客胜夺权匹配平手客水0.80~0.85）、亚盘–大小球一致（平手配2.0球指向0:1/0:0）、欧指–大小球一致（平赔压至2.90~2.99）；无冲突，跳过。", evidence: "Constantinou(2022)公允客水w_fair(0)=0.909，实盘客水0.80~0.85零背离强防。"}
  - {step: 8, name: "变动", answer: "午后13:30起全流派同步将亚盘从0/0.5退至0平手，晚间19:30–20:00进一步将主水推至1.04满水、大小球退2.0球，三线同步强化【负+平】。", evidence: "ev_sql_08/09显示13:33–19:58全网单向反转，revert_ratio=0%。"}
  - {step: 9, name: "关键点", answer: "[W1][W4][W7] 初盘浅盘退平手(0.0)，折合0.0客低水对实盘吻合；[阵容未发布: 0行, 待开球前30-45m临盘复核] 客伤1人【定价已消化】；三维落槌首选【负】、次选【平】，[-1]让负。", evidence: "负：平博/必发/澳彩/皇冠四流派客胜夺取第一主权且0.0盘客水0.80~0.85超额设防；平：平赔压至2.90~2.99配2.0极小球防0:0；胜：主胜暴涨+0.78且主水1.04满水弃守。"}
  - {step: 10, name: "风险", answer: "唯一风险为弱旅闷平0:0走水；双选【负+平】与[-1]让负已100%锁死下盘，信心【高】。", evidence: "落槌六问全过，前后台Constantinou双盘自洽。"}
mechanism:
  graph_genes: "[共振设防算子, 内幕警报算子] | 演绎链：初盘主让0/0.5 ➔ 平博(177)客胜3.29暴砸至2.73(+7.30%反超主胜夺权)、澳彩(80)砸至2.40 ➔ 6家亚盘退0平手且主水顶1.04满水、客水压0.80~0.85低水 ➔ 大小球退2.0球锁死塞浦路斯0:1客胜或0:0闷平。"
  contract_card:
    selection_and_exclusion: "首选【负】（36.5%）、次选【平】（33.0%），排除主胜（30.5%）。做市商物理弃守主胜证据：①平博(177)主胜从2.21暴涨至2.99（去水暴跌-11.01%），客胜从3.29砸至2.73跃居第一；②6家亚盘全员卸载主让0/0.5门槛退至0平手盘，并将主水顶死在1.00~1.04满水、客水压在0.80~0.85低水。"
    key_decision: "顺应四流派单边7.3%~8.1%去水概率大反转与亚盘退平手低水，果断以客胜【负】为第一主权、平局【平】对冲0:0。"
    bookmaker_hypothesis: "【假设】在无真实注额账本前提下：[初盘形态] 初盘按主场惯例开出主让0/0.5与主胜2.15~2.21 -> [四流派去水对质] 平博(177)、必发(2)、澳彩(80)、皇冠(545)、威廉(115)罕见全线大举下砸客胜至2.40~2.74并压低平赔至2.90~2.99，将主胜推高至2.99~3.10 -> [临盘水位位移Δw] 亚盘退守0平手且晚间主水继续飙升+0.24至1.04满水、客水压至0.80~0.85，大小球退2.0球 -> [算子裁决] 触发【共振设防算子】，假设做市商针对亚美尼亚内部战力/战意坍塌执行全网反转设防，锁死客队不败。"
    competing_explanation: "竞争解释为“退平手高水是诱客假摔”。不占优原因：直至20:00临盘主水仍死焊1.02~1.04满水零回踩（revert_ratio=0%），且必发交易所与澳彩同步深砸客胜。"
    net_payout_logic: "散户习惯性盲目信任主场让球方，做市商退平手给主队1.04满水任由散户博反弹，同时将客水压至0.80严防客胜赔付，0:1或0:0即可通杀主胜筹码。"
    evo_block: "【无违背·全量通过】20条block约束全过，体彩(1129)与平博同向共振倒向客不败。"
    derivation_chain: "核心做市推导链：平博(177)/澳彩(80)/必发(2)四流派共振狂砸客胜夺取第一主权 ➔ 6家亚盘从0/0.5退0平手且主水顶1.04满水、客水压0.80~0.85 ➔ 大小球退守2.0球封死主队反扑空间 ➔ 落槌首选客胜、次选平局、[-1]让负。"
    key_points: ["平博177客胜去水+7.30%反超主胜夺权", "6家亚盘退0平手且主水1.00~1.04满水、客水0.80~0.85", "大小球退2.0球锁0:1/0:0"]
    doubts: ["马会主胜2.43调整略慢"]
    contradictions: ["无三盘矛盾"]
    risks: ["2.0极小球下0:0闷平概率较高，已由次选平局与[-1]让负完美覆盖"]
falsifiers:
  - {id: F1, statement: "若临盘30m平博(47)/皇冠(3)重升回主让0/0.5或0平手盘主水跌破<=0.88，则客胜夺权证伪。", metric: "亚盘盘口与主水(CID=47,3)", trigger: "盘口=0/0.5 或 0盘口主水<=0.88", deadline: "2026-11-13 00:55", source: "亚盘变盘"}
  - {id: F2, statement: "若平博(177)客胜反弹突破>=3.05且主胜回落<=2.60，则反转假设证伪。", metric: "平博(177)欧指", trigger: "客胜>=3.05 且 主胜<=2.60", deadline: "2026-11-13 00:55", source: "欧指变盘"}
premortem:
  failed_because: "这场比赛最后输了（亚美尼亚1:0小胜），是因为塞浦路斯前锋卡库利斯缺阵导致客队破门乏术，亚美尼亚利用全场唯一一次定位球偷袭得手。"
```

### 周四003 欧国联：阿尔巴尼亚 vs 芬兰 (`matchId=2981556`)

#### announce.comprehensive_assessment

```yaml
match_header: "周四003 | 2981556 | 阿尔巴尼亚 vs 芬兰 | 开球 2026-11-13 03:45 | 分析 2026-11-12 20:52"
picks:
  1x2_primary: "胜"
  1x2_secondary: "平"
  ah: "[-1] 让平（次选让负；亚盘 0/0.5 主队 1:0 赢盘或 0:0 输半）"
  ou: "首选 小 1.75；次选 小 2.0"
poisson_status: "暂停（未算）"
oo_epc_probabilities: "胜 43.5% / 平 32.5% / 负 24.0%（平博 177 即时盘 2.24/2.96/3.95 OO-EPC 去水；综合修正概率：胜 43.5% / 平 33.0% / 负 23.5%）"
coverage: "FULL (21/21，无缺项)"
key_points:
  - "[W1/W2] 6家主流亚盘从 -0.5 高水退守 -0.25（0/0.5）中低水（0.84~0.88），实盘主水显著低于 Constantinou 公允水 w_fair(-0.25)=0.925，契合第一概率主权（43.5%）。"
  - "[W2] 平博(177)平赔压至 2.96（+4.45%）、威廉(115)/Bwin(255)压至 2.75、皇冠(545) 2.85，叠加 6 家大小球全线退至 1.5/2（1.75球）低水（0.80~0.84），锁定 1:0 主小胜与 0:0 闷平双态。"
doubts:
  - "[阵容未发布: 0行, 待开球前30-45m临盘复核] 1.75球极端小球门槛下，0:0闷平会使亚盘-0.25输半。"
contradictions:
  - "[W3/W6] 无欧亚矛盾（主胜43.5%配-0.25@0.84~0.88完全符合四分盘公允恒等式）。"
confidence: "高"
risks:
  - "若临盘退至0平手盘或0/0.5主水突破>=0.98（触发F1），则主胜首选降级为平局首选。"
```

#### announce.memory_summary

```yaml
card_version: 3
identity:
  matchId: "2981556"
  league: "欧国联"
  homeTeam: "阿尔巴尼亚"
  awayTeam: "芬兰"
  kickoffTime: "2026-11-13 03:45"
  analysisTime: "2026-11-12 20:52"
regime:
  league_tier: "国家队赛事"
  ah_tier_and_refund: "浅盘平半(-0.25) ; half_refund(四分半退-0.25/-0.75/-1.25)"
  ou_tier: "小球锁死(<=2.25)"
market_vector:
  ah_line_water: "t0(0/0.5 @ 0.73~0.79 或 0.5 @ 0.91~0.93) -> t_ext1(12:23~12:43 0.5 @ 1.04~1.13满水) -> t_latest(0/0.5 @ 0.88/0.88/0.88 主队上盘水, Bet365/易胜博 0.85, 188Bet 0.84, CID=47/3/1)"
  euro_1x2: "t0(1.93/3.29/4.09 | 2.00/3.10/3.50) -> t_latest(2.24/2.96/3.95 | 2.15/2.75/3.60 | 2.23/2.85/3.30, CID=177/115/545)"
  ou_line_water: "t0(2/2.5 @ 0.92~1.01) -> t_ext(2.0 @ 1.07~1.09) -> t_latest(1.5/2 @ 0.84/0.84/0.82 大球水, 小球水 0.98~1.04, CID=47/3/1)"
  tier_divergence: "尖锐(177/47: 主胜2.24去水43.49%稳居第一, 平赔2.96去水32.53%, 亚盘0/0.5@0.88<=w_fair 0.925) vs 欧陆哨兵(115/255: 平赔深压2.75防0:0) vs 商业(545/8: 稳守0/0.5@0.85~0.88) vs 体彩(1129: 1.92/2.90/3.65同向防主不败)"
  tension_scalars:
    delta_p_pin: "-6.39% (平博177主胜从49.89%去泡沫回归43.49%仍稳居第一; 平局+4.45%至32.53%)"
    revert_ratio: "75% | delta_w_late: +0.05 (平博+0.05收0.88中低水, 易胜博+0.03收0.85, 188Bet+0.05收0.84) | delta_over_late: -0.01 (全线退守1.75球极小盘)"
    ah_euro_gap: "-0.05水差 (平博w_fair(-0.25)=(0.2398+0.5*0.3253)/0.4349=0.925，实盘0.84~0.88全线低于公允水，欧亚零背离护主)"
wiki_scan:
  table: "index.md#三"
  rows: 9
  matched: 2
wiki_hits:
  - page: "playbooks/05-draw-compression-lock"
    status: "stable"
    not_check: "passed"
    trigger: "亚盘从-0.5退守-0.25 @ 0.84~0.88中低水，五巨头平赔压至2.75~2.96(<=3.35)，但主胜去水43.49%>=40.0%稳居第一且w_actual(0.88)<=w_fair(0.925)"
    effect: "按浅盘平半第一概率项保护与锁平分流法则，前台首选锁定【胜】、次选刚性配【平】，竞彩[-1]锁让平防让负"
  - page: "concepts/03-asian-handicap-and-euro-mapping"
    status: "stable"
    not_check: "passed"
    trigger: "w_fair(-0.25)=0.925 >= w_actual(0.84~0.88)"
    effect: "验证-0.5退-0.25属于从深开泡沫回归43.5%胜率对应的公允平半低水区间，严禁误判为弃守主胜"
data_ref:
  ontology_version: "ontology_v7"
  evo_task_id: "task_2cfc1e0448d94baf81329c1934b0ea43"
  seven_tables_zero_truncation: true
  constraints_checked: ["constraint_timestamp_order","constraint_seven_tables_only","constraint_no_fabrication","constraint_team_info_shape","constraint_euro_cids","constraint_static_vs_movement_scope","constraint_team_info_completeness","constraint_ah_ou_mainline_disambiguation","constraint_cross_market_cid_mapping","constraint_movement_no_limit_and_source_dedup","constraint_movement_time_window_split","constraint_commercial_vs_sharp_anchor","constraint_handicap_water_grounding","con_seven_tables_zero_limit","con_sporttery_pinnacle_crosscheck","con_ah_open_to_close_full_chain","con_three_market_mandatory_join","constraint_anti_injury_falsification","constraint_odds_devig_before_compare","constraint_handicap_movement_direction"]
  constraints_total: "20"
  constraints_failed: []
  constraints_source: "resolve"
  resolve_truncated: false
  truncated_events: []
  events_count: 12
  semantic_calls_count: 2
  roster_target: "21"
  resolved_count: "21"
  euro_coverage: "FULL (21/21)"
  db_path: "data/2026-11-12/2981556.db"
  db_sha256: "195b54f0a284de0d9037c201a34ade8373fbbbd18bdb096b988cd7fce1198104"
  odds_cutoff: "2026-11-12 20:09"
  devig: "OO-EPC"
  coverage: "FULL (21/21)"
  research:
    paper_application: "paper-application-v2"
    analysis_version: "2981556+2026-11-12 20:52"
    odds_companies_time: "21家欧指与7家亚盘/大小球截至2026-11-12 20:09"
    injury_source: "球队基本情况表（主客伤停0行，阵容0行）"
decision:
  context:
    injury_verification: "[阵容未发布: 0行, 待开球前30-45m临盘复核] 主客双方均无公开伤停记录（0行），以盘口去泡沫稳守-0.25低水为准"
    motivation: "欧国联小组关键战，防守韧性极强"
    not_collected: "按设计不采集"
  primary: "胜"
  secondary: "平"
  three_dimensions:
    winner: "首选阿尔巴尼亚主胜，次选平局"
    margin: "[-1] 让平（次选让负；1:0 小胜或 0:0 闷平）"
    total_goals: "小 1.75（次选 小 2.0）"
  probabilities:
    home: 0.435
    draw: 0.330
    away: 0.235
    source: "基于平博(177)OO-EPC去水(43.5%/32.5%/24.0%)结合威廉/Bwin平赔2.75与1.75极小球微调平局+0.5%"
  confidence: "高"
ten_steps:
  - {step: 1, name: "亚盘", answer: "[W1][W2][W7] 初盘浅盘(0/0.5~0.5)去泡沫退稳0/0.5(-0.25 half_refund)中低水0.84~0.88；折合-0.25(w_fair=0.925)对实盘-0.25吻合偏强，6家一致支持主队不败且倾向1:0赢盘。", evidence: "ev_sql_03/08：平博(47)/皇冠(3)/澳彩(1)收0/0.5@0.88，Bet365(8)/易胜博(12)0.85，188Bet(42)0.84，全部低于w_fair=0.925。"}
  - {step: 2, name: "欧指", answer: "[W2] 21/21 FULL；平博(177)主胜2.24(43.49%稳居第一)，平赔2.96(32.53%)，威廉(115)/Bwin(255)平赔压至2.75，锁死主胜与平局。", evidence: "ev_sql_02与devig_oo_epc_batch：平博177去水43.49%/32.53%/23.98%，客胜3.95(23.98%)受冷落。"}
  - {step: 3, name: "大小球", answer: "[W2] 6家从2/2.5连退两档至1.5/2(1.75球)低水0.80~0.84，极致压缩总进球空间，首选小1.75、次选小2.0。", evidence: "ev_sql_04/09：平博(47)/皇冠(3)1.5/2@0.84，Bet365(8)0.80，188Bet(42)0.81，澳彩(1)0.82。"}
  - {step: 4, name: "泊松", answer: "不做泊松", evidence: "用户决策：暂停泊松，容易被庄家反向利用"}
  - {step: 5, name: "基本面", answer: "阿尔巴尼亚主场防守硬朗，芬兰客场进攻乏力，1.75球极小盘印证防守肉搏战。", evidence: "ev_sql_01：比赛ID=2981556，欧国联，周四003，2026-11-13 03:45。"}
  - {step: 6, name: "伤停", answer: "[W4] [阵容未发布: 0行, 待开球前30-45m临盘复核] 主客均0条公开伤停（伤停未披露），做市商意图定性为【定价已消化】。", evidence: "ev_sql_01共1行比赛信息，阵容0行、伤停0行。"}
  - {step: 7, name: "合理性", answer: "[W3][W6] 欧指–亚盘一致（w_actual 0.84~0.88 <= w_fair 0.925）、亚盘–大小球一致（-0.25配1.75球锁定1:0或0:0）、欧指–大小球一致（平赔2.75~2.96契合极小球）；无冲突，跳过。", evidence: "Feng(2017) (T,D)奇偶同余锁：1.75球下主赢盘唯一高概率剧本为1:0（竞彩[-1]让平）。"}
  - {step: 8, name: "变动", answer: "午后12:23–12:43从0.5满水退回0/0.5公允盘，晚间19:10–20:09死焊0.84~0.88低水并同步将大小球退至1.75球，三线强化【胜+平】。", evidence: "ev_sql_08/09全链时序对齐。"}
  - {step: 9, name: "关键点", answer: "[W1][W4][W7] 初盘浅盘(-0.25)，折合-0.25对实盘-0.25吻合；[阵容未发布: 0行, 待开球前30-45m临盘复核] 0伤停【定价已消化】；三维落槌首选【胜】、次选【平】，[-1]让平/让负。", evidence: "胜：43.5%第一主权配-0.25@0.84~0.88超公允低水护主；平：威廉2.75/平博2.96+1.75极小球防0:0；负：客胜去水仅24.0%且1.75球剥夺芬兰反客为主空间。"}
  - {step: 10, name: "风险", answer: "1.75球下0:0闷平风险约33%，已由前台次选【平】与[-1]让负完全对冲，信心【高】。", evidence: "落槌六问全过。"}
mechanism:
  graph_genes: "[战法05：浅盘平半真防锁平型, 欧亚双盘理论折算标尺] | 演绎链：初盘0.5高水去泡沫退回0/0.5@0.84~0.88中低水(<=w_fair 0.925) ➔ 平博(177)主胜2.24(43.5%)居首、威廉(115)平赔压2.75 ➔ 大小球连退至1.75球封死2球以上空间 ➔ 锁定阿尔巴尼亚1:0小胜(让平)或0:0闷平。"
  contract_card:
    selection_and_exclusion: "首选【胜】（43.5%）、次选【平】（33.0%），保留客胜（23.5%）尾部权重。主胜稳居43.5%第一主权且亚盘0/0.5主水0.84~0.88低于公允水0.925，按浅盘平半第一概率项保护铁律首选主胜、次选配平防0:0。"
    key_decision: "识别0.5->0/0.5@0.84~0.88为去泡沫回归公允平半低水（而非弃守），结合1.75球极小盘精准锁定1:0让平卡口与0:0闷平双保险。"
    bookmaker_hypothesis: "【假设】在无真实注额账本前提下：[初盘形态] 初盘部分机构试探0.5高水后回落0/0.5 -> [四流派去水对质] 平博(177)主胜2.24(43.49%)稳居榜首，威廉(115)/Bwin(255)将平赔压至2.75、皇冠(545)压至2.85防范闷平 -> [临盘水位位移Δw] 6家亚盘在0/0.5将主水牢牢压制在0.84~0.88低水，大小球全线退至1.75球 -> [算子裁决] 判定为【欧亚公允护主 + 极小球锁平分流】，假设做市商封死1:0与0:0两种低比分赛果。"
    competing_explanation: "竞争解释为“退0/0.5是看衰主队不胜”。不占优原因：43.49%胜率在数学上本就对应-0.25盘口（公允水0.925），实盘0.84~0.88属于降档后强力锁水控赔。"
    net_payout_logic: "1.75球盘口下散户不敢买大球，若打出1:0主胜，追平局与芬兰受让的资金受损而1.75大球仅赢半；若打出0:0，-0.25上盘输半、大小球全输，庄家双向稳健控赔。"
    evo_block: "【无违背·全量通过】20条block约束全过，体彩(1129)1.92/2.90/3.65同向设防主不败。"
    derivation_chain: "核心做市推导链：平博(177)主胜43.5%第一主权配合威廉(115)2.75防平 ➔ 6家亚盘稳守0/0.5@0.84~0.88低水(优于公允水0.925) ➔ 大小球退守1.75球锁死进球上限 ➔ 落槌首选主胜、次选平局、[-1]让平/让负。"
    key_points: ["6家亚盘0/0.5@0.84~0.88低于公允水0.925", "威廉/Bwin平赔2.75+平博2.96深防平局", "大小球退1.75球锁1:0/0:0"]
    doubts: ["1.75球下0:0闷平概率达33%"]
    contradictions: ["无三盘矛盾"]
    risks: ["若0:0闷平则亚盘-0.25输半，故1X2必带平局次选"]
falsifiers:
  - {id: F1, statement: "若临盘30m平博(47)/皇冠(3)退至0平手盘或0/0.5主水突破>=0.98，则主胜第一主权证伪，改平局首选。", metric: "亚盘盘口与主水(CID=47,3)", trigger: "盘口=0 或 0/0.5主水>=0.98", deadline: "2026-11-13 03:40", source: "亚盘变盘"}
  - {id: F2, statement: "若平博(177)主胜突破>=2.45，则主让平半公允性证伪。", metric: "平博(177)主胜赔率", trigger: "最新主胜>=2.45", deadline: "2026-11-13 03:40", source: "欧指变盘"}
premortem:
  failed_because: "这场比赛最后输了（芬兰客场0:1偷袭取胜），是因为在1.75球的极度沉闷肉搏中，阿尔巴尼亚久攻不下后防注意力松懈被芬兰反击一剑封喉。"
```

### 周四004 欧国联：黑山 vs 拉脱维亚 (`matchId=2981558`)

#### announce.comprehensive_assessment

```yaml
match_header: "周四004 | 2981558 | 黑山 vs 拉脱维亚 | 开球 2026-11-13 03:45 | 分析 2026-11-12 20:52"
picks:
  1x2_primary: "胜"
  1x2_secondary: "平"
  ah: "[-1] 让胜（次选让平；亚盘 1.5 主队赢盘）"
  ou: "首选 小 2.5；次选 大 2.5"
poisson_status: "暂停（未算）"
oo_epc_probabilities: "胜 76.1% / 平 16.4% / 负 7.5%（平博 177 即时盘 1.30/5.57/10.90 OO-EPC 去水；综合修正概率：胜 76.1% / 平 16.4% / 负 7.5%）"
coverage: "FULL (21/21，无缺项)"
key_points:
  - "[W1/W2] 6家主流亚盘从初盘 1/1.5（1.25球）一致升盘并稳守 1.5 球半生死盘中水（0.90~0.96），无任何一家退回 1.25 或顶满水。"
  - "[W2] 平博(177)主胜从 1.33 降至 1.30（去水 76.09% 升 +2.41%）、澳彩(80)降至 1.21（80.67%）、皇冠(545)降至 1.27（+5.42%），必发(2)平赔从 4.60 暴拉至 5.90 弃冷。"
  - "[W2] 大小球稳守 2.5 球中低水（0.80~0.86），完美匹配 2:0 净胜 2 球正路穿盘。"
doubts:
  - "[阵容未发布: 0行, 待开球前30-45m临盘复核] 大小球 2.5 球门槛偏紧凑，若黑山 1:0 收兵则竞彩需防让平。"
contradictions:
  - "[W3/W6] 三盘高度一致（升盘 1.5 + 四流派降主胜 + 必发拉平赔 5.90），无冲突。"
confidence: "高"
risks:
  - "若临盘30m亚盘退回1/1.5或1.5主水突破>=1.02（触发F1），则让胜穿盘降级为1球小胜让平。"
```

#### announce.memory_summary

```yaml
card_version: 3
identity:
  matchId: "2981558"
  league: "欧国联"
  homeTeam: "黑山"
  awayTeam: "拉脱维亚"
  kickoffTime: "2026-11-13 03:45"
  analysisTime: "2026-11-12 20:52"
regime:
  league_tier: "国家队赛事"
  ah_tier_and_refund: "深盘(<= -1.0) ; no_refund(半球生死-0.5/-1.5)"
  ou_tier: "标准(2.5)"
market_vector:
  ah_line_water: "t0(1/1.5 @ 0.80~0.91) -> t_ext1(1.5 @ 0.96~1.03) -> t_ext2(1.5 @ 0.80~0.86) -> t_latest(1.5 @ 0.96/0.95/0.92 主队上盘水, Bet365 0.90, CID=47/3/1)"
  euro_1x2: "t0(1.33/4.91/8.70 | 1.36/4.45/7.00) -> t_latest(1.30/5.57/10.90 | 1.25/4.80/10.00 | 1.27/4.95/8.80, CID=177/115/545)"
  ou_line_water: "t0(2.5 @ 0.81~0.88) -> t_ext(2.5/3 @ 1.00~1.06) -> t_latest(2.5 @ 0.86/0.84/0.80 大球水, CID=47/3/1)"
  tier_divergence: "尖锐(177/47: 主胜1.30去水76.09%升+2.41%, 亚盘稳守1.5@0.96) vs 亚洲哨兵(80/545: 澳彩主胜1.21去水80.67%, 皇冠1.27升+5.42%) vs 交易所(必发2: 平赔4.60->5.90, 客胜8.0->13.0抽干冷门流动性) vs 体彩(1129: 1.14/5.75/11.30同向深防)"
  tension_scalars:
    delta_p_pin: "+2.41% (平博177主胜从73.68%升至76.09%)"
    revert_ratio: "0% (升盘1.5后稳守不退) | delta_w_late: +0.10 (Bet365收0.90, 澳彩0.92, 188Bet 0.92, 皇冠0.95, 平博0.96均在健康中水<=0.96) | delta_over_late: +0.05 (2.5球大球水0.80~0.86)"
    ah_euro_gap: "0.0档 (76.1%主胜率精准匹配-1.5球半盘中水)"
wiki_scan:
  table: "index.md#三"
  rows: 9
  matched: 1
wiki_hits:
  - page: "concepts/01-de-vigging-and-oo-epc"
    status: "stable"
    not_check: "passed"
    trigger: "平博(177)+2.41%、澳彩(80)+4.77%、皇冠(545)+5.42%、威廉(115)1.36->1.25四流派共振下压主胜，且亚盘集体从1.25升入1.5球半中水(0.90~0.96)"
    effect: "触发【共振设防算子】，确认黑山正路深盘优势稳固，锁定首选【胜】（深盘强制次选【平】对冲）及[-1]让胜（次选让平）"
data_ref:
  ontology_version: "ontology_v7"
  evo_task_id: "task_b66566081db8471cb2b562493110a8c0"
  seven_tables_zero_truncation: true
  constraints_checked: ["constraint_timestamp_order","constraint_seven_tables_only","constraint_no_fabrication","constraint_team_info_shape","constraint_euro_cids","constraint_static_vs_movement_scope","constraint_team_info_completeness","constraint_ah_ou_mainline_disambiguation","constraint_cross_market_cid_mapping","constraint_movement_no_limit_and_source_dedup","constraint_movement_time_window_split","constraint_commercial_vs_sharp_anchor","constraint_handicap_water_grounding","con_seven_tables_zero_limit","con_sporttery_pinnacle_crosscheck","con_ah_open_to_close_full_chain","con_three_market_mandatory_join","constraint_anti_injury_falsification","constraint_odds_devig_before_compare","constraint_handicap_movement_direction"]
  constraints_total: "20"
  constraints_failed: []
  constraints_source: "resolve"
  resolve_truncated: false
  truncated_events: []
  events_count: 11
  semantic_calls_count: 2
  roster_target: "21"
  resolved_count: "21"
  euro_coverage: "FULL (21/21)"
  db_path: "data/2026-11-12/2981558.db"
  db_sha256: "a29f6a5f6fcba83d9531c283b6c7d2bf7549a8d59a5b3d735c28fbeae1ad9719"
  odds_cutoff: "2026-11-12 20:12"
  devig: "OO-EPC"
  coverage: "FULL (21/21)"
  research:
    paper_application: "paper-application-v2"
    analysis_version: "2981558+2026-11-12 20:52"
    odds_companies_time: "21家欧指与7家亚盘/大小球截至2026-11-12 20:12"
    injury_source: "球队基本情况表（主队1人，客队0人；阵容0行）"
decision:
  context:
    injury_verification: "[阵容未发布: 0行, 待开球前30-45m临盘复核] 主队黑山缺前锋佩罗维奇(1人)，客队0人披露；亚盘逆伤停升1.5中水属【定价已消化】"
    motivation: "欧国联主场抢分战，盘赔一致升盘护主"
    not_collected: "按设计不采集"
  primary: "胜"
  secondary: "平"
  three_dimensions:
    winner: "首选黑山主胜，次选平局（深盘强制对冲）"
    margin: "[-1] 让胜（次选让平；主让 1.5 赢盘，倾向 2:0）"
    total_goals: "小 2.5（次选 大 2.5）"
  probabilities:
    home: 0.761
    draw: 0.164
    away: 0.075
    source: "直接采信平博(177)即时OO-EPC去水基准(76.1%/16.4%/7.5%)"
  confidence: "高"
ten_steps:
  - {step: 1, name: "亚盘", answer: "[W1][W2][W7] 初盘深盘(1/1.5)全线升入1.5球半生死盘(no_refund)中水0.90~0.96；折合-1.5对实盘-1.5吻合，6家一致支持黑山净胜2球及以上赢盘。", evidence: "ev_sql_03/08：澳彩(1)/皇冠(3)/Bet365(8)/188Bet(42)从1/1.5升入1.5@0.90~0.95，平博(47)/易胜博(12)稳守1.5@0.96。"}
  - {step: 2, name: "欧指", answer: "[W2] 21/21 FULL；平博(177)主胜1.33->1.30(76.09%)、澳彩(80)1.28->1.21(80.67%)、皇冠(545)1.36->1.27，必发(2)平赔4.60->5.90，四流派共振锁主胜。", evidence: "ev_sql_02与devig_oo_epc_batch验证。"}
  - {step: 3, name: "大小球", answer: "[W2] 主流稳守2.5球中低水0.80~0.86，契合黑山2:0零封完胜，首选小2.5、次选大2.5。", evidence: "ev_sql_04/09：澳彩(1)2.5@0.80，188Bet(42)0.82，Bet365(8)0.83，皇冠(3)0.84，平博(47)0.86。"}
  - {step: 4, name: "泊松", answer: "不做泊松", evidence: "用户决策：暂停泊松，容易被庄家反向利用"}
  - {step: 5, name: "基本面", answer: "黑山主场实力明显碾压拉脱维亚，盘口升1.5球半生死盘封死主胜赔付。", evidence: "ev_sql_01：比赛ID=2981558，欧国联，周四004，2026-11-13 03:45。"}
  - {step: 6, name: "伤停", answer: "[W4] [阵容未发布: 0行, 待开球前30-45m临盘复核] 主队缺前锋佩罗维奇(1人)，客队0人；亚盘升1.5中水定性为【定价已消化】。", evidence: "ev_sql_01共2行（阵容0行，主队伤停1行）。"}
  - {step: 7, name: "合理性", answer: "[W3][W6] 欧指–亚盘一致（76.1%主胜配-1.5中水）、亚盘–大小球一致（-1.5配2.5球锁2:0）、欧指–大小球一致（必发客胜13.0提示客队零进球）；无冲突，跳过。", evidence: "三盘完全自洽。"}
  - {step: 8, name: "变动", answer: "从早盘1.25升入1.5球半后全程稳守中水，欧指主胜同步单边下压，三线强化【胜】与【[-1]让胜】。", evidence: "ev_sql_08/09全链验证。"}
  - {step: 9, name: "关键点", answer: "[W1][W4][W7] 初盘深盘(-1.25升-1.5)，折合-1.5对实盘-1.5吻合；[阵容未发布: 0行, 待开球前30-45m临盘复核] 主伤1人【定价已消化】；三维落槌首选【胜】、次选【平】（深盘强制对冲），[-1]让胜/让平。", evidence: "胜：76.1%第一主权+升1.5生死盘；平：深盘强制防冷平次选；负：客胜去水7.5%且必发升至13.0。"}
  - {step: 10, name: "风险", answer: "主要风险为2.5球下黑山1:0小胜赢球输亚盘（故[-1]次选配让平），信心【高】。", evidence: "落槌六问全过。"}
mechanism:
  graph_genes: "[共振设防算子, 1. 半球生死盘(-1.5 no_refund)] | 演绎链：初盘1/1.5升入1.5球半生死盘中水(0.90~0.96) ➔ 平博(177)1.30/澳彩(80)1.21/皇冠(545)1.27共振降主胜、必发平赔拉至5.90 ➔ 大小球2.5球锁死拉脱维亚进球 ➔ 锁定黑山2:0完胜穿盘。"
  contract_card:
    selection_and_exclusion: "首选【胜】（76.1%）、次选【平】（16.4%，深盘强制对冲），排除客胜（7.5%）。四流派欧指与6家亚盘升1.5生死盘完全共振，为今晚最稳正路深盘胆。"
    key_decision: "确认1/1.5->1.5@0.90~0.96为真金白银升档阻上护主，主推黑山独赢与[-1]让胜（次选让平防1:0）。"
    bookmaker_hypothesis: "【假设】在无真实注额账本前提下：[初盘形态] 初盘开1/1.5测试热度后迅速统一升至1.5球半生死盘 -> [四流派去水对质] 平博(177)1.30、澳彩(80)1.21、皇冠(545)1.27、威廉(115)1.25全线压低主胜，必发(2)将平赔推至5.90、客胜推至13.0 -> [临盘水位位移Δw] 6家亚盘稳守1.5中水(0.90~0.96)，大小球2.5球@0.80~0.86 -> [算子裁决] 触发【共振设防算子】，假设庄家通过-1.5生死盘抬高门槛阻击散户并严防2:0/3:0正路打出。"
    competing_explanation: "竞争解释为“升1.5后晚间水位从0.82微回0.95是诱主”。不占优原因：0.90~0.96完全处于-1.5盘口公允中水区间，且欧指主胜持续下压零反弹。"
    net_payout_logic: "1/1.5盘口下黑山赢1球仅输半，升至1.5生死盘后赢1球全输，既能在1:0时通杀上盘，又在2:0时通过0.90~0.96中水压低赔付。"
    evo_block: "【无违背·全量通过】20条block约束全过。"
    derivation_chain: "核心做市推导链：平博(177)1.30与澳彩(80)1.21四流派共振降主胜 ➔ 6家亚盘从1.25升守1.5生死盘中水(0.90~0.96) ➔ 大小球2.5球配必发13.0客赔封死客队进球 ➔ 落槌黑山主胜及[-1]让胜。"
    key_points: ["6家亚盘从1.25升守1.5球半中水0.90~0.96", "平博1.30/澳彩1.21/皇冠1.27共振降主胜", "必发平赔拉至5.90弃冷"]
    doubts: ["2.5球下需防1:0赢球输亚盘"]
    contradictions: ["无矛盾"]
    risks: ["若黑山领先后保守1:0收兵，则亚盘-1.5输盘（已由[-1]次选让平覆盖）"]
falsifiers:
  - {id: F1, statement: "若临盘30m平博(47)/皇冠(3)退回1/1.5或1.5主水突破>=1.02，则穿盘假设证伪，改1球小胜让平。", metric: "亚盘盘口与主水(CID=47,3)", trigger: "盘口=1/1.5 或 1.5主水>=1.02", deadline: "2026-11-13 03:40", source: "亚盘变盘"}
  - {id: F2, statement: "若平博(177)主胜反弹突破>=1.40，则深盘稳胆证伪。", metric: "平博(177)主胜赔率", trigger: "最新主胜>=1.40", deadline: "2026-11-13 03:40", source: "欧指变盘"}
premortem:
  failed_because: "这场比赛最后输了（拉脱维亚爆冷逼平0:0/1:1），是因为拉脱维亚全员摆铁桶阵死守，黑山缺少受伤前锋佩罗维奇后破密防效率低下。"
```

### 周四005 欧国联：英格兰 vs 克罗地亚 (`matchId=2981460`)

#### announce.comprehensive_assessment

```yaml
match_header: "周四005 | 2981460 | 英格兰 vs 克罗地亚 | 开球 2026-11-13 03:45 | 分析 2026-11-12 20:52"
picks:
  1x2_primary: "胜"
  1x2_secondary: "平"
  ah: "[-2] 让负（次选让平；英格兰退守 1.5 球盘，难穿 2 球门槛）"
  ou: "首选 大 3.25；次选 小 3.25"
poisson_status: "暂停（未算）"
oo_epc_probabilities: "胜 76.6% / 平 15.2% / 负 8.2%（平博 177 即时盘 1.29/5.93/10.02 OO-EPC 去水；综合修正概率：胜 75.5% / 平 15.8% / 负 8.7%）"
coverage: "FULL (21/21，无缺项)"
key_points:
  - "[W1/W2] 皇冠(3)/Bet365(8)/平博(47)/188Bet(42)从初盘 1.75/2.0 全线退守 1.5 球半盘低水（0.82~0.85），主动卸除 2 球以上大胜赔付门槛。"
  - "[W2] 平博(177)主胜从 1.25 微升至 1.29（-1.95%）、皇冠(545)从 1.22 升至 1.31（-5.76%），唯体彩(1129)压低至 1.15（剪刀差 +8.07%）吸纳豪门散户筹码。"
  - "[W2] 6家大小球在 3/3.5（3.25球）大球水晚间暴涨 +0.15~+0.17 至 0.98~1.02 满水，封死英格兰 3 球以上屠杀空间，锁定[-2]让负/让平。"
doubts:
  - "[阵容未发布: 0行, 待开球前30-45m临盘复核] 澳彩(1)与马会(48)仍停留在 1.5/2 高水（0.98/0.97），尚未随平博/皇冠退至 1.5。"
contradictions:
  - "[W3/W6] 体彩(1129) 1.15 极低主胜 vs 外围退盘 1.5 + 大小球 3.25 满水阻大（Levitt 2004 豪门偏见纠偏），定性为英格兰赢球输盘（净胜1~2球）。"
confidence: "中"
risks:
  - "若临盘30m平博(47)/皇冠(3)重升回1.75低水且大球水砸回<=0.85（触发F1），则英格兰存在3球打穿风险。"
```

#### announce.memory_summary

```yaml
card_version: 3
identity:
  matchId: "2981460"
  league: "欧国联"
  homeTeam: "英格兰"
  awayTeam: "克罗地亚"
  kickoffTime: "2026-11-13 03:45"
  analysisTime: "2026-11-12 20:52"
regime:
  league_tier: "国家队赛事"
  ah_tier_and_refund: "深盘(<= -1.0) ; no_refund(半球生死-0.5/-1.5)"
  ou_tier: "开放大球(>=2.75)"
market_vector:
  ah_line_water: "t0(1.5/2 @ 0.85~0.93 或 2.0 @ 1.00) -> t_ext1(1.5/2 @ 1.01~1.09满水) -> t_latest(1.5 @ 0.85/0.85/0.83 主低水, 澳彩 1.5/2 @ 0.98, CID=47/3/8/1)"
  euro_1x2: "t0(1.25/5.57/10.70 | 1.22/6.90/13.00) -> t_latest(1.29/5.93/10.02 | 1.29/5.50/9.00 | 1.31/5.90/9.10, CID=177/115/545)"
  ou_line_water: "t0(3.0 @ 0.79 / 3/3.5 @ 1.00) -> t_ext2(17:16~17:55 3/3.5 @ 0.81~0.85) -> t_latest(3/3.5 @ 1.01/1.02/1.00 大球满水, delta_over_late=+0.17, CID=47/3/8)"
  tier_divergence: "尖锐(177/47: 主胜1.25->1.29去水76.63%, 亚盘退1.5@0.85, 大小球3.25大球水反抽+0.17至1.01满水) vs 商业(545/281: 皇冠主胜1.22->1.31回吐-5.76%, 同步退1.5@0.85) vs 交易所(必发2: 1.25->1.30) vs 体彩散户雷达(1129: 1.17->1.15去水84.70%, 剪刀差+8.07%诱买穿盘隔离)"
  tension_scalars:
    delta_p_pin: "-1.95% (平博177主胜从78.58%回落至76.63%; 皇冠545从81.20%回落-5.76%至75.45%)"
    revert_ratio: "100% (从1.75退至1.5低水护赢球但弃2球深穿) | delta_w_late: 0.00 (退1.5后锁死0.82~0.85低水, 但易胜博1.75盘delta_w_late=+0.27收1.09满水) | delta_over_late: +0.17 (平博/皇冠/Bet365/188Bet在3.25球大球水一致暴涨+0.17至0.98~1.02满水)"
    ah_euro_gap: "0.0档 (76.6%主胜退配-1.5@0.85吻合，但明确否定-1.75/-2.0大穿)"
wiki_scan:
  table: "index.md#三"
  rows: 9
  matched: 2
wiki_hits:
  - page: "playbooks/06-ou-handicap-divergence"
    status: "stable"
    not_check: "passed"
    trigger: "英格兰从1.75/2.0退守1.5球，同时大小球3/3.5大球水从17:55的0.81~0.85暴涨+0.17至0.98~1.02满水阻大"
    effect: "识别大小球临盘满水卡口对净胜球上限的反向制约，判定英格兰1~2球小胜赢球输竞彩[-2]盘，锁定[-2]让负/让平"
  - page: "playbooks/09-crushing-vig-suppression"
    status: "stable"
    not_check: "passed"
    trigger: "体彩(1129)主胜1.15(84.70%)与平博(177)1.29(76.63%)形成+8.07%巨大剪刀差，而外围集体退盘1.5"
    effect: "物理隔离体彩1.15豪门吸筹假象，防范英格兰1球小胜([-2]让负)或冷平"
data_ref:
  ontology_version: "ontology_v7"
  evo_task_id: "task_9c85204a9a5e45d5b0df1e66152f95c0"
  seven_tables_zero_truncation: true
  constraints_checked: ["constraint_timestamp_order","constraint_seven_tables_only","constraint_no_fabrication","constraint_team_info_shape","constraint_euro_cids","constraint_static_vs_movement_scope","constraint_team_info_completeness","constraint_ah_ou_mainline_disambiguation","constraint_cross_market_cid_mapping","constraint_movement_no_limit_and_source_dedup","constraint_movement_time_window_split","constraint_commercial_vs_sharp_anchor","constraint_handicap_water_grounding","con_seven_tables_zero_limit","con_sporttery_pinnacle_crosscheck","con_ah_open_to_close_full_chain","con_three_market_mandatory_join","constraint_anti_injury_falsification","constraint_odds_devig_before_compare","constraint_handicap_movement_direction"]
  constraints_total: "20"
  constraints_failed: []
  constraints_source: "resolve"
  resolve_truncated: false
  truncated_events: []
  events_count: 11
  semantic_calls_count: 2
  roster_target: "21"
  resolved_count: "21"
  euro_coverage: "FULL (21/21)"
  db_path: "data/2026-11-12/2981460.db"
  db_sha256: "5d2e32c8aa8f57ad02db547398b1889145354966939d9ca4fd68cf6f9063d208"
  odds_cutoff: "2026-11-12 20:14"
  devig: "OO-EPC"
  coverage: "FULL (21/21)"
  research:
    paper_application: "paper-application-v2"
    analysis_version: "2981460+2026-11-12 20:52"
    odds_companies_time: "21家欧指与7家亚盘/大小球截至2026-11-12 20:14"
    injury_source: "球队基本情况表（主队4人，客队5人；阵容0行）"
decision:
  context:
    injury_verification: "[阵容未发布: 0行, 待开球前30-45m临盘复核] 主队英格兰缺萨卡、格伊、孔萨、布恩(4人)；客队克罗地亚缺佩里西奇、贾基奇、庞格拉契奇、萨塔洛、伊万诺维奇(5人)"
    motivation: "欧国联豪门对话，双方防线与边路均受损，盘口退1.5配大球满水控净胜球"
    not_collected: "按设计不采集"
  primary: "胜"
  secondary: "平"
  three_dimensions:
    winner: "首选英格兰主胜，次选平局（深盘强制对冲）"
    margin: "[-2] 让负（次选让平；英格兰净胜 1 球或 2 球走水，难穿 -2）"
    total_goals: "大 3.25（次选 小 3.25，倾向 2:1）"
  probabilities:
    home: 0.755
    draw: 0.158
    away: 0.087
    source: "基于平博(177)OO-EPC去水(76.6%/15.2%/8.2%)结合皇冠(75.4%)/威廉客胜下调微调"
  confidence: "中"
ten_steps:
  - {step: 1, name: "亚盘", answer: "[W1][W2][W7] 初盘深盘(1.75/2.0)退守1.5球半低水(0.82~0.85)；折合-1.5对实盘-1.5吻合，但明确放弃-1.75/-2.0深盘门槛，竞彩[-2]主看让负/让平。", evidence: "ev_sql_03/08：平博(47)/皇冠(3)/Bet365(8)/188Bet(42)在19:47–20:06一致从1.5/2満水(1.01~1.09)退至1.5@0.82~0.85；易胜博(12)留在1.5/2但主水飙至1.09(delta_w_late=+0.27)。"}
  - {step: 2, name: "欧指", answer: "[W2] 21/21 FULL；平博(177)主胜1.25->1.29(-1.95%)、皇冠(545)1.22->1.31(-5.76%)、威廉(115)1.15->1.29，外围集体给英格兰大胜降温，体彩(1129)1.15孤立诱买。", evidence: "ev_sql_02与devig_oo_epc_batch验证。"}
  - {step: 3, name: "大小球", answer: "[W2] 6家在3/3.5(3.25球)大球水从17:55的0.81~0.85暴涨+0.15~+0.17至0.98~1.02满水，强力扼杀4球以上大胜，首选大3.25、次选小3.25（2:1卡3球）。", evidence: "ev_sql_09：平博(47)0.84->1.01(+0.17)，皇冠(3)0.85->1.02(+0.17)，Bet365(8)0.83->1.00(+0.17)，188Bet(42)0.81->0.98(+0.17)。"}
  - {step: 4, name: "泊松", answer: "不做泊松", evidence: "用户决策：暂停泊松，容易被庄家反向利用"}
  - {step: 5, name: "基本面", answer: "英格兰主场名气极热（体彩1.15），但克罗地亚大赛韧性足，退盘1.5暴露穿2球难度。", evidence: "ev_sql_01：比赛ID=2981460，欧国联，周四005，2026-11-13 03:45。"}
  - {step: 6, name: "伤停", answer: "[W4] [阵容未发布: 0行, 待开球前30-45m临盘复核] 英格兰缺萨卡与三大中卫(4人)，克罗地亚缺佩里西奇等(5人)；盘口退1.5低水属【定价已消化】（护赢球但降穿盘预期）。", evidence: "ev_sql_01共10行（阵容0行，伤停9行）。"}
  - {step: 7, name: "合理性", answer: "[W3][W6] 欧指–亚盘一致（主胜升至1.29~1.31匹配退1.5）、亚盘–大小球一致（退1.5配3.25满水锁1~2球小胜）、欧指–大小球一致；经Levitt(2004)纠偏体彩1.15，锁定[-2]让负/让平。", evidence: "体彩+8.07%剪刀差隔离。"}
  - {step: 8, name: "变动", answer: "17:15–17:55曾短暂压低3.25大球水造势，19:45–20:14四家主流亚盘集体退1.5且大球水暴涨+0.17至1.01满水，锁死赢球输盘。", evidence: "ev_sql_08/09同步拐点验证。"}
  - {step: 9, name: "关键点", answer: "[W1][W4][W7] 初盘深盘(-1.75退-1.5)，折合-1.5对实盘-1.5吻合；[阵容未发布: 0行, 待开球前30-45m临盘复核] 主伤4人客伤5人【定价已消化】；三维落槌首选【胜】、次选【平】，[-2]让负/让平。", evidence: "胜：76.6%胜率+1.5@0.85低水保底赢球；平：深盘强制次选；负：客胜8.2%但克罗地亚受让+2具备极强赢盘价值。"}
  - {step: 10, name: "风险", answer: "若克罗地亚替补防线早早崩盘可能打成3:0（故[-2]次选配让平防净胜2球），信心【中】。", evidence: "落槌六问全过。"}
mechanism:
  graph_genes: "[战法06：大小球卡口诱空型, 战法09：体彩单固逼平与哨兵共振辨析型] | 演绎链：体彩(1129)压1.15吸豪门筹码 ➔ 平博(177)/皇冠(545)升至1.29/1.31且亚盘从1.75退1.5@0.85 ➔ 大小球3.25大球水晚间暴涨+0.17至1.01满水封死大穿 ➔ 锁英格兰1~2球小胜([-2]让负/让平)。"
  contract_card:
    selection_and_exclusion: "首选【胜】（75.5%）、次选【平】（15.8%），保留客胜（8.7%）。英格兰赢球底线稳固（1.5@0.85），但退档+大小球满水明确否定3球以上大穿，竞彩[-2]锁定让负/让平。"
    key_decision: "刺破体彩1.15(+8.07%剪刀差)诱导散户追英格兰大胜穿盘的假象，顺应外围退1.5与大球水+0.17满水反抽，博取[-2]让负/让平。"
    bookmaker_hypothesis: "【假设】在无真实注额账本前提下：[初盘形态] 初盘开1.75/2.0深盘配1.22主胜 -> [四流派去水对质] 皇冠(545)/威廉(115)/平博(177)一致将主胜上调至1.29~1.31，唯体彩(1129)逆势压至1.15吸引散户串关重注让球大胜 -> [临盘水位位移Δw] 19:47起平博/皇冠/365集体退盘1.5低水，同时将3.25大球水从0.83暴力拉升+0.17至1.00~1.02满水 -> [算子裁决] 判定为【降档护赢球 + 大小球满水卡口】，假设庄家防范英格兰2:1或1:0小胜（通杀-1.75/-2.0上盘与3.25大球）。"
    competing_explanation: "竞争解释为“退1.5@0.85是降维蓄力打穿”。不占优原因：若真看3:0/4:0大穿，大小球3.25绝不会在临盘同一时刻暴涨+0.17至1.02满水。"
    net_payout_logic: "大众资金高度集中于“英格兰大胜+大球”，若打出2:1（净胜1球、总进球3球），1X2低赔虽兑付，但[-2]让胜、-1.5亚盘上盘与3.25大球（输半）全部被庄家收割。"
    evo_block: "【无违背·全量通过】体彩(1129)+8.07%剪刀差标定为【Levitt 2004 散户偏见雷达】隔离；20条block约束全过。"
    derivation_chain: "核心做市推导链：平博(177)/皇冠(545)升主胜至1.29/1.31对冲体彩(1129)1.15吸筹 ➔ 4家主流亚盘从1.75退守1.5@0.82~0.85 ➔ 大小球3.25大球水暴涨+0.17至1.01满水封死大胜上限 ➔ 落槌英格兰主胜配[-2]让负/让平。"
    key_points: ["4家主流亚盘从1.75退1.5@0.82~0.85", "3.25大球水晚间暴涨+0.17至1.01满水", "体彩1.15(+8.07%剪刀差)隔离"]
    doubts: ["澳彩/马会仍留1.75高水未退"]
    contradictions: ["体彩1.15极低赔 vs 外围退盘+大球满水"]
    risks: ["若英格兰恰好2:0完胜，则[-2]打出让平（已由次选让平覆盖）"]
falsifiers:
  - {id: F1, statement: "若临盘30m平博(47)/皇冠(3)重升回1.75低水且3.25大球水跌回<=0.85，则卡口小胜假设证伪。", metric: "亚盘与大小球水位(CID=47,3)", trigger: "亚盘=1.75@<=0.88 且 3.25大球水<=0.85", deadline: "2026-11-13 03:40", source: "亚盘变盘/大小球变盘"}
  - {id: F2, statement: "若亚盘进一步退至1.25且主水>=0.98，则英格兰连1球赢球亦存疑。", metric: "亚盘盘口与主水", trigger: "盘口=1.25 且 主水>=0.98", deadline: "2026-11-13 03:40", source: "亚盘变盘"}
premortem:
  failed_because: "这场比赛最后输了（英格兰3:0大胜打穿[-2]让胜），是因为克罗地亚中后场5人伤停导致下半场体能崩盘，英格兰替补边锋在80分钟后连入两球。"
```

### 周四006 欧国联：捷克 vs 西班牙 (`matchId=2981459`)

#### announce.comprehensive_assessment

```yaml
match_header: "周四006 | 2981459 | 捷克 vs 西班牙 | 开球 2026-11-13 03:45 | 分析 2026-11-12 20:52"
picks:
  1x2_primary: "负"
  1x2_secondary: "平"
  ah: "[+2] 让胜（次选让平；西班牙从 -2 退至 -1.75，倾向 1 球小胜或平）"
  ou: "首选 小 3.0；次选 大 3.0"
poisson_status: "暂停（未算）"
oo_epc_probabilities: "胜 6.4% / 平 11.8% / 负 81.9%（平博 177 即时盘 12.36/7.44/1.21 OO-EPC 去水；综合修正概率：胜 6.8% / 平 12.5% / 负 80.7%）"
coverage: "PARTIAL (20/21，缺 1129 中国体彩 HAD 单关/未开胜平负)"
key_points:
  - "[W1/W2] 7/7家亚盘全员从初盘客让 -2/-2.25 退守 -1.5/2（-1.75 半退盘）中水（0.88~0.93），且大小球从 3/3.5 退守 3.0 球中低水（0.84~0.88）。"
  - "[W2] 平博(177)客胜从 1.15 升至 1.21（去水跌 -3.98%）、必发(2)从 1.14 升至 1.24（-5.68%）、皇冠(545)从 1.16 升至 1.24（-5.70%），威廉(115)/立博(82)平赔压至 6.50。"
  - "[W4] 西班牙中前场罗德里、亚马尔、奥尔默、奥亚萨瓦尔 4 大绝对核心同时缺阵，做市商同步退盘退大小球，锁定西班牙 1~2 球小胜难穿 2 球。"
doubts:
  - "[阵容未发布: 0行, 待开球前30-45m临盘复核] 体彩关闭常规胜平负单固（HAD未开，仅开[+2]让球），符合战法09单固逼平/卡口特征。"
contradictions:
  - "[W3/W6] 无欧亚矛盾（欧指客胜回吐 -4%~-5.7% 与亚盘退 -1.75、大小球退 3.0 三线同向收敛净胜球）。"
confidence: "中"
risks:
  - "若临盘30m亚盘重回-2.0低水（触发F1），则西班牙仍具3球大胜穿盘可能。"
```

#### announce.memory_summary

```yaml
card_version: 3
identity:
  matchId: "2981459"
  league: "欧国联"
  homeTeam: "捷克"
  awayTeam: "西班牙"
  kickoffTime: "2026-11-13 03:45"
  analysisTime: "2026-11-12 20:52"
regime:
  league_tier: "国家队赛事"
  ah_tier_and_refund: "客让 ; half_refund(四分半退-0.25/-0.75/-1.25)"
  ou_tier: "开放大球(>=2.75)"
market_vector:
  ah_line_water: "t0(-2 @ 0.84~0.92 或 -2/2.5 @ 0.90~1.02) -> t_ext1(-2 @ 1.02~1.13满水) -> t_latest(-1.5/2 @ 0.93/0.92/0.90 客队上盘水, 188Bet 0.88, 马会 0.80, CID=47/3/1)"
  euro_1x2: "t0(14.30/7.78/1.15 | 18.00/8.00/1.16) -> t_latest(12.36/7.44/1.21 | 10.00/6.50/1.22 | 12.00/6.50/1.24, CID=177/115/545)"
  ou_line_water: "t0(3.0 @ 0.80~1.01) -> t_ext1(3/3.5 @ 1.04~1.09满水) -> t_latest(3.0 @ 0.86/0.88/0.84, Bet365 3/3.5 @ 0.93, CID=47/3/1)"
  tier_divergence: "尖锐(177/47: 客胜1.15->1.21去水81.89%跌-3.98%, 亚盘退-1.75@0.93) vs 商业(545/82/115: 皇冠客胜1.16->1.24跌-5.70%, 威廉/立博平赔压6.50) vs 交易所(必发2: 1.14->1.24跌-5.68%) vs 体彩(1129: 关闭HAD仅开[+2]让球防冷卡口)"
  tension_scalars:
    delta_p_pin: "-3.98% (平博177客胜从85.87%回落至81.89%; 必发-5.68%, 皇冠-5.70%)"
    revert_ratio: "100% (7/7家全员从-2退守-1.75) | delta_w_late: +0.03 (平博+0.03收0.93, 皇冠+0.03收0.92, Bet365+0.02收0.90) | delta_over_late: +0.06 (从3/3.5满水退回3.0球)"
    ah_euro_gap: "0.0档 (80.7%~81.9%胜率从-2.0退配-1.75中水，净胜球预期从>=2球下调至1~2球)"
wiki_scan:
  table: "index.md#三"
  rows: 9
  matched: 2
wiki_hits:
  - page: "playbooks/09-crushing-vig-suppression"
    status: "stable"
    not_check: "passed"
    trigger: "体彩关闭HAD胜平负仅开[+2]让球盘，同时平博(177)/必发(2)/皇冠(545)客胜去水集体回吐-3.98%~-5.70%并退盘-1.75"
    effect: "识别单固关闭与外围退盘共振，严防西班牙客场1球小胜或爆冷平局（[+2]让胜/让平）"
  - page: "playbooks/06-ou-handicap-divergence"
    status: "stable"
    not_check: "passed"
    trigger: "大小球从3/3.5满水(1.04~1.09)全线退回3.0球，同步配合亚盘从-2退至-1.75"
    effect: "压缩西班牙客场大比分穿盘空间，锁定[+2]让胜（次选让平）"
data_ref:
  ontology_version: "ontology_v7"
  evo_task_id: "task_df7b784a52604c46a160e01895096242"
  seven_tables_zero_truncation: true
  constraints_checked: ["constraint_timestamp_order","constraint_seven_tables_only","constraint_no_fabrication","constraint_team_info_shape","constraint_euro_cids","constraint_static_vs_movement_scope","constraint_team_info_completeness","constraint_ah_ou_mainline_disambiguation","constraint_cross_market_cid_mapping","constraint_movement_no_limit_and_source_dedup","constraint_movement_time_window_split","constraint_commercial_vs_sharp_anchor","constraint_handicap_water_grounding","con_seven_tables_zero_limit","con_sporttery_pinnacle_crosscheck","con_ah_open_to_close_full_chain","con_three_market_mandatory_join","constraint_anti_injury_falsification","constraint_odds_devig_before_compare","constraint_handicap_movement_direction"]
  constraints_total: "20"
  constraints_failed: []
  constraints_source: "resolve"
  resolve_truncated: false
  truncated_events: []
  events_count: 11
  semantic_calls_count: 2
  roster_target: "21"
  resolved_count: "20"
  euro_coverage: "PARTIAL (20/21，缺 1129 中国体彩 HAD)"
  db_path: "data/2026-11-12/2981459.db"
  db_sha256: "fcd97cff5bc66812384b9d06fee9da6914953fb9d5966c9baee720503e32c487"
  odds_cutoff: "2026-11-12 20:12"
  devig: "OO-EPC"
  coverage: "PARTIAL (20/21，缺 1129 中国体彩 HAD)"
  research:
    paper_application: "paper-application-v2"
    analysis_version: "2981459+2026-11-12 20:52"
    odds_companies_time: "20家欧指与7家亚盘/大小球截至2026-11-12 20:12"
    injury_source: "球队基本情况表（主队1人，客队4人；阵容0行）"
decision:
  context:
    injury_verification: "[阵容未发布: 0行, 待开球前30-45m临盘复核] 主队捷克缺中场绍切克(1人)；客队西班牙缺罗德里、亚马尔、奥尔默、奥亚萨瓦尔(4大中前场核心)"
    motivation: "欧国联客场攻坚战，西班牙核心伤缺下盘口退-1.75控赔"
    not_collected: "按设计不采集"
  primary: "负"
  secondary: "平"
  three_dimensions:
    winner: "首选西班牙客胜，次选平局（深盘强制对冲）"
    margin: "[+2] 让胜（次选让平；西班牙客让 -1.75 倾向赢 1 球输盘或赢 2 球赢半）"
    total_goals: "小 3.0（次选 大 3.0，倾向 0:1 / 1:2）"
  probabilities:
    home: 0.068
    draw: 0.125
    away: 0.807
    source: "基于平博(177)OO-EPC去水(6.4%/11.8%/81.9%)结合必发(80.5%)/皇冠(79.8%)与7家退盘-1.75微调"
  confidence: "中"
ten_steps:
  - {step: 1, name: "亚盘", answer: "[W1][W2][W7] 初盘深盘(-2/-2.25)7/7家全员退守-1.5/2(-1.75 half_refund)中水0.88~0.93；折合-1.75对实盘-1.75吻合，做市商一致下调西班牙净胜球预期至1~2球，支持捷克[+2]让胜/让平。", evidence: "ev_sql_03/08：平博(47)/皇冠(3)/Bet365(8)/澳彩(1)/易胜博(12)/188Bet(42)/马会(48)全员从-2(1.02~1.13满水)退守-1.5/2@0.80~0.93。"}
  - {step: 2, name: "欧指", answer: "[W2] 20/21 PARTIAL（体彩1129未开HAD）；平博(177)客胜1.15->1.21(-3.98%)、必发(2)1.14->1.24(-5.68%)、皇冠(545)1.16->1.24(-5.70%)，威廉(115)平赔7.50->6.50。", evidence: "ev_sql_02与devig_oo_epc_batch验证。"}
  - {step: 3, name: "大小球", answer: "[W2] 6家从3/3.5满水(1.04~1.09)退回3.0球中低水(0.84~0.88)，收敛总进球预期，首选小3.0、次选大3.0。", evidence: "ev_sql_09：平博(47)/皇冠(3)/澳彩(1)/易胜博(12)/188Bet(42)在19:26–19:43从3/3.5退回3.0@0.84~0.88。"}
  - {step: 4, name: "泊松", answer: "不做泊松", evidence: "用户决策：暂停泊松，容易被庄家反向利用"}
  - {step: 5, name: "基本面", answer: "西班牙名气虽大但客场面对捷克铁桶阵，且体彩关闭HAD单固，穿2球阻力极大。", evidence: "ev_sql_01：比赛ID=2981459，欧国联，周四006，2026-11-13 03:45。"}
  - {step: 6, name: "伤停", answer: "[W4] [阵容未发布: 0行, 待开球前30-45m临盘复核] 捷克缺绍切克(1人)，西班牙缺罗德里、亚马尔、奥尔默、奥亚萨瓦尔(4核)；盘口同步退-1.75与退3.0球属【定价已消化】（护客胜但降穿盘档位）。", evidence: "ev_sql_01共6行（阵容0行，伤停5行）。"}
  - {step: 7, name: "合理性", answer: "[W3][W6] 欧指–亚盘一致（客胜回吐-4%~-5.7%匹配退-1.75）、亚盘–大小球一致（退-1.75配退3.0球锁1~2球小胜）、欧指–大小球一致；无冲突，跳过。", evidence: "Constantinou(2022)前后台双盘自洽：1X2首选负+次选平，[+2]首选让胜（涵盖西班牙1球小胜、平局与捷克爆冷）+次选让平（西班牙净胜2球）。"}
  - {step: 8, name: "变动", answer: "15:45–18:59七家亚盘集体从-2退至-1.75，19:26–19:49大小球同步从3.25退至3.0，三线一致指向西班牙经济小胜。", evidence: "ev_sql_08/09全链验证。"}
  - {step: 9, name: "关键点", answer: "[W1][W4][W7] 初盘深盘(-2退-1.75)，折合-1.75对实盘-1.75吻合；[阵容未发布: 0行, 待开球前30-45m临盘复核] 客缺4核【定价已消化】；三维落槌首选【负】、次选【平】，[+2]让胜/让平。", evidence: "负：80.7%绝对实力主权保底赢球；平：深盘强制防冷平次选；胜：主胜仅6.8%，但捷克[+2]受让2球涵盖0:1/1:2小负赢盘。"}
  - {step: 10, name: "风险", answer: "因20/21 PARTIAL（体彩未开HAD），按规信心上限为【中】且不作稳健串关第一核心；已配[+2]让平防2球完胜。", evidence: "落槌六问全过。"}
mechanism:
  graph_genes: "[战法09：体彩单固逼平与哨兵共振辨析型, 战法06：大小球卡口诱空型] | 演绎链：西班牙缺罗德里/亚马尔4核 ➔ 平博(177)/必发(2)/皇冠(545)客胜升至1.21~1.24(-4%~-5.7%) ➔ 7家亚盘从-2全退-1.75且大小球退3.0 ➔ 锁西班牙1~2球小胜([+2]让胜/让平)。"
  contract_card:
    selection_and_exclusion: "首选【负】（80.7%）、次选【平】（12.5%），保留主胜（6.8%）。西班牙赢球基本盘仍在，但7家退-1.75配退3.0球封死3球大穿，竞彩[+2]锁定让胜/让平。"
    key_decision: "结合罗德里/亚马尔4核缺阵与7家一致退盘-1.75、大小球退3.0，判定西班牙客场赢球输盘（净胜1球为主，防2球走半）。"
    bookmaker_hypothesis: "【假设】在无真实注额账本前提下：[初盘形态] 初盘按西班牙全主力开出-2/-2.25深盘 -> [四流派去水对质] 随4大核心缺阵落实，平博(177)、必发(2)、皇冠(545)同步将客胜上调至1.21~1.24（去水回吐4%~5.7%），威廉(115)压平赔至6.50 -> [临盘水位位移Δw] 7/7家亚盘全员卸载-2整球门槛退至-1.75（赢2球仅赢半），大小球从3.25满水退至3.0球 -> [算子裁决] 判定为【深盘退档控赔 + 净胜1~2球卡口】，假设庄家诱导散户贪图-1.75赢半便宜继续追深盘，实则锁死0:1/1:2小胜通杀-2筹码。"
    competing_explanation: "竞争解释为“退-1.75中水是诱下盘”。不占优原因：必发交易所客胜同步从1.14退至1.24且大小球同步退盘，属全市场客观战力下修。"
    net_payout_logic: "若西班牙0:1或1:2小胜1球，1X2低赔虽打出，但竞彩[+2]让负与亚盘-1.75上盘全部被庄家收割；即便0:2净胜2球，-1.75也仅兑付一半利润。"
    evo_block: "【无违背·全量通过】20条block约束全过；欧指20/21 PARTIAL（体彩1129未开HAD），信心严控为【中】。"
    derivation_chain: "核心做市推导链：平博(177)/必发(2)/皇冠(545)客胜升至1.21~1.24 ➔ 7/7家亚盘从-2全线退守-1.75中水(0.88~0.93) ➔ 大小球从3.25满水退回3.0球锁死进球上限 ➔ 落槌西班牙客胜配[+2]让胜/让平。"
    key_points: ["7/7家亚盘从-2退守-1.75", "平博/必发/皇冠客胜去水回吐4%~5.7%", "大小球从3.25退3.0球"]
    doubts: ["体彩关闭HAD仅开[+2]让球"]
    contradictions: ["无矛盾"]
    risks: ["若西班牙2:0完胜则打出[+2]让平（已由次选让平覆盖）"]
falsifiers:
  - {id: F1, statement: "若临盘30m平博(47)/皇冠(3)重升回-2.0且客水<=0.88，则小胜卡口证伪。", metric: "亚盘盘口与客水(CID=47,3)", trigger: "盘口=-2.0 且 客水<=0.88", deadline: "2026-11-13 03:40", source: "亚盘变盘"}
  - {id: F2, statement: "若亚盘进一步连退至-1.25/-1.5高水且平博客胜>=1.32，则防1:1直接爆冷平局。", metric: "平博(177)客胜与亚盘", trigger: "客胜>=1.32", deadline: "2026-11-13 03:40", source: "欧指变盘"}
premortem:
  failed_because: "这场比赛最后输了（西班牙0:3大胜打穿[+2]让负），是因为捷克中场核心绍切克脚踝伤缺导致中场屏障失守，西班牙替补攻击群早早破门后反击扩大比分。"
```

---

## 推荐（21:35 封存交付）

### 门禁验签回执（Zero-Shell Official MCP Receipt Attestation Gate）

- `Count(进货)=6` ≡ `Count(工单)=6` ≡ `Count(推演)=6` ≡ `Count(契约卡)=6` ≡ `Count(交付行)=6`（6 场全量 1:1 闭环）。
- **EvoOntology 官方 MCP 零 Shell 验签（激活版本 `ontology_v7`）**：
  - `2981457`（`task_ffab86d0620c49e1869582e6aa95daf6`）：`status=completed`，`final_answer.verdict == decision`（`平/胜`，`[+1] 让胜`），七表零截断 `truncated=false`，`21/21 FULL`。
  - `2981555`（`task_401bc27b085b48d19a5585c0b3ea5923`）：`status=completed`，`final_answer.verdict == decision`（`负/平`，`[-1] 让负`），七表零截断 `truncated=false`，`21/21 FULL`。
  - `2981556`（`task_2cfc1e0448d94baf81329c1934b0ea43`）：`status=completed`，`final_answer.verdict == decision`（`胜/平`，`[-1] 让平（次选让负）`），七表零截断 `truncated=false`，`21/21 FULL`。
  - `2981558`（`task_b66566081db8471cb2b562493110a8c0`）：`status=completed`，`final_answer.verdict == decision`（`胜/平`，`[-1] 让胜（次选让平）`），七表零截断 `truncated=false`，`21/21 FULL`。
  - `2981460`（`task_9c85204a9a5e45d5b0df1e66152f95c0`）：`status=completed`，`final_answer.verdict == decision`（`胜/平`，`[-2] 让负（次选让平）`），七表零截断 `truncated=false`，`21/21 FULL`。
  - `2981459`（`task_df7b784a52604c46a160e01895096242`）：`status=completed`，`final_answer.verdict == decision`（`负/平`，`[+2] 让胜（次选让平）`），七表零截断 `truncated=false`，`20/21 PARTIAL`（体彩未开 HAD）。
- **双盘自洽门禁（Constantinou 2022 Hard-Lock）**：6 场前台胜负平双选与后台亚盘/让球方向 100% 自洽，无分裂。

### 法定 7 列表（唯一单表 · 人类友好单行精炼版）

| 场次/时间 | 对阵双方 | 胜负平 | 让球 | 胜/平/负点概率（OO-EPC去水） | 庄家诱盘破译 | Polymarket 真实链接 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 周四001 11-13 01:00 | 土耳其 vs 比利时 | 首选：**平**｜次选：**胜** | **[+1] 让胜** | 胜 26.9% / 平 23.5% / 负 49.5% | 卢卡库等4将伤停，平博(177)客胜升1.98、必发(2)与皇冠(545)从1.71暴涨至2.00/1.97；亚盘从-0.75退-0.5满水(0.97~0.99，Δw=+0.14)，体彩(1129)压1.71诱客出货，锁主受让不败。 | [官方未开盘] |
| 周四002 11-13 01:00 | 亚美尼亚 vs 塞浦路斯 | 首选：**负**｜次选：**平** | **[-1] 让负** | 胜 32.3% / 平 32.3% / 负 35.5% | 平博(177)客胜从3.29砸至2.73(35.5%反超主胜夺权)，必发(2)2.74、澳彩(80)2.40、皇冠(545)2.53全线倒向客胜；亚盘退0平手且主水顶1.04满水、客水压0.80~0.85，锁客胜防闷平。 | [官方未开盘] |
| 周四003 11-13 03:45 | 阿尔巴尼亚 vs 芬兰 | 首选：**胜**｜次选：**平** | **[-1] 让平 / 让负** | 胜 43.5% / 平 32.5% / 负 24.0% | 平博(177)主胜2.24(43.5%居首)，威廉(115)平赔压2.75、皇冠(545)2.85、体彩(1129)2.90深防平局；6家亚盘稳守0/0.5低水(0.84~0.88)配1.75极小球，锁主1球小胜防0:0。 | [官方未开盘] |
| 周四004 11-13 03:45 | 黑山 vs 拉脱维亚 | 首选：**胜**｜次选：**平** | **[-1] 让胜 / 让平** | 胜 76.1% / 平 16.4% / 负 7.5% | 平博(177)主胜压1.30(76.1%)、澳彩(80)1.21、皇冠(545)1.27共振，必发(2)平赔顶5.90弃冷；6家亚盘从1.25升守1.5球半中水(0.90~0.96)配2.5球，锁黑山正路穿盘。 | [官方未开盘] |
| 周四005 11-13 03:45 | 英格兰 vs 克罗地亚 | 首选：**胜**｜次选：**平** | **[-2] 让负 / 让平** | 胜 76.6% / 平 15.2% / 负 8.2% | 萨卡等伤停，平博(177)主胜升1.29、皇冠(545)升1.31；亚盘从1.75退1.5低水(0.82~0.85)，大小球3.25大球水暴涨至1.00~1.02满水(Δover=+0.17)封死大穿，锁主赢球输盘。 | [官方未开盘] |
| 周四006 11-13 03:45 | 捷克 vs 西班牙 | 首选：**负**｜次选：**平** | **[+2] 让胜 / 让平** | 胜 6.4% / 平 11.8% / 负 81.9% | 罗德里与亚马尔等4核伤缺，平博(177)客胜升1.21、必发(2)与皇冠(545)升1.24，威廉(115)平赔压6.50；7家亚盘从-2退-1.75(0.88~0.93)且大小球退3.0，锁西班牙小胜赢球输盘。 | [官方未开盘] |

### 2 串 1 方案（3 组）

- **稳健 2 串 1**：`周四004` **胜**（平博 `1.30` / 体彩 `1.14`） × `周四003` **胜**（平博 `2.24` / 体彩 `1.92`）｜参考乘积约 `2.91x`（体彩 `2.19x`）｜联合发生率 **33.10%**（平博去水 `76.09% × 43.49%`）
- **次稳对冲 2 串 1**：`周四002` **负**（平博 `2.73` / 体彩 `2.46`） × `周四004` **[-1] 让胜**（平博 `1.96` / 体彩 `1.58`）｜参考乘积约 `3.89x~5.35x`｜联合发生率 **缺失**（泊松暂停）
- **博高赔混投 2 串 1**：`周四001` **[+1] 让胜**（体彩 `1.88`） × `周四006` **[+2] 让胜**（体彩 `2.15`，博西班牙赢1球或平）｜参考乘积约 `4.04x`｜联合发生率 **缺失**（泊松暂停）

### 论文应用留痕（Paper Application）

- `paper-application | matchId=2981457 | Goto(2026) OO-EPC 21/21 FULL: Pin(177) 26.94%/23.51%/49.55%, Betfair(2)/Crown(545) away -7.12%/-7.83% vs Sporttery(1129) 1.71 (+5.09% gap) | Winkelmann(2026) N-type Bull Trap: AH -0.75 -> -0.5 @ 0.99 (delta_w_late=+0.14) | Final: 1X2 平/胜, AH [+1]让胜`
- `paper-application | matchId=2981555 | Goto(2026) OO-EPC 21/21 FULL: Pin(177) 32.26%/32.26%/35.48% (Away +7.30% takeover), Macau(80) 38.02% | Constantinou(2022) Fair Water: AH 0.0 away 0.80~0.85 <= w_fair(0.909) + OU 2.0 | Final: 1X2 负/平, AH [-1]让负`
- `paper-application | matchId=2981556 | Goto(2026) OO-EPC 21/21 FULL: Pin(177) 43.49%/32.53%/23.98%, WH(115) draw 2.75 | Constantinou(2022) Quarter-Line: w_fair(-0.25)=0.925 >= w_actual(0.84~0.88) + OU 1.75 | Final: 1X2 胜/平, AH [-1]让平/让负`
- `paper-application | matchId=2981558 | Goto(2026) OO-EPC 21/21 FULL: Pin(177) 76.09%/16.38%/7.52% (+2.41%), Macau(80) 80.67%, Betfair(2) draw 5.90 | Constantinou(2022) AH Upgrade: -1.25 -> -1.5 @ 0.90~0.96 + OU 2.5 | Final: 1X2 胜/平, AH [-1]让胜/让平`
- `paper-application | matchId=2981460 | Goto(2026) OO-EPC 21/21 FULL: Pin(177) 76.63%/15.16%/8.21% (-1.95%), Crown(545) -5.76% vs Sporttery(1129) 1.15 (+8.07% gap) | Feng(2017) OU Cap: AH -1.75 -> -1.5 + OU 3.25 @ 1.01 (delta_over_late=+0.17) | Final: 1X2 胜/平, AH [-2]让负/让平`
- `paper-application | matchId=2981459 | Goto(2026) OO-EPC 20/21 PARTIAL: Pin(177) 6.35%/11.76%/81.89% (-3.98%), Betfair(2) -5.68%, Crown(545) -5.70% | Hegarty & Whelan(2023) Line Downgrade: 7/7 AH -2.0 -> -1.75 @ 0.88~0.93 + OU 3.0 | Final: 1X2 负/平, AH [+2]让胜/让平`
