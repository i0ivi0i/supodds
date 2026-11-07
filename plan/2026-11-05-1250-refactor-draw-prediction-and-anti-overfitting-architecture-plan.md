---
title: Refactor Draw Prediction and Anti-Overfitting Architecture - Plan
type: refactor
date: 2026-11-05
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: knowledge-work
---

# Refactor Draw Prediction and Anti-Overfitting Architecture - Plan

## Goal Capsule

- **Objective**: 彻底重构推演规约中关于“平局（Draw）”的做市商微观结构定价模型，拔除“平赔高于某值必死”、“大球升盘平局必死”等机械一票否决死尺，建立基于 Constantinou (2017) 浅盘平半抽水收割与 Winkelmann (2026) 深盘假摔驱赶的平局双态物理数学标尺，使系统在面对冷平盘时具备基于真实做市商净赔付最小化的精准推演能力，同时恪守 H2 抽象立宪铁律（规约中零队名、零特定场次代号、零过拟合死规则）。
- **Means**: 建立平局做市商微观结构双态解构模型（模式 A：浅盘平半真防锁平型；模式 B：深盘假摔驱赶冷平通杀型），将抽象博弈数学规律与历史实战案例彻底解耦，案例与经验 100% 收敛至 `MEMORY.md` 战法库与赛后复盘（KTD1, KTD2）。
- **Authority Hierarchy**:
  1. 真实入库盘赔物理时序（SQLite 七表零截断流水）。
  2. 现代体育博彩金融学与微观做市理论（Constantinou 2017, Levitt 2004, Winkelmann 2026, Dimitriadis 2021）。
  3. H2 抽象立宪铁律（通用规约只定义抽象博弈模型与物理规律，严禁写入具体队伍名称、历史场次编号或偶发赛果）。
  4. 大模型多维度博弈权衡（胜平负、让球盘、大小球三盘咬合）。
- **Stop Conditions**:
  - 严禁在推演技能规约（`skills/deep-analysis/`）中写入任何具体队伍名称（如浦项制铁、大阪钢巴、鹿岛鹿角、雷恩等）或特定赛事编号（周三001、002、003）。
  - 严禁将“平赔高于 X 一票排平”或“大小球高于 Y 一票排平”固化为判定胜负的机械死尺。
  - 严禁擅自执行 `git commit` 或 `git push`（必须等待主人明确授权）。

---

## Product Contract

### Summary
在 2026-11-04 销售日的实战中，周三001（3-3）、周三002（0-0）、周三003（0-0）全部打成平局，推演系统发生集体误判。复盘查明，失误根因在于推演规约中残存着散户式的“胜负二元偏好”、机械套用“平局死刑三条件”，以及无法识别做市商“极端顶高平赔驱赶筹码去两头”的假摔操盘机制。本方案旨在引入权威学术文献与做市商微观结构模型，完成平局推演能力的全面重构与反刻舟求剑治理。

### Problem Frame
1. **散户式胜负二元偏好（Binary Outcome Bias）**：
   大模型天然存在“总想分出胜负”的拟人偏见，对平局缺乏做市商维度的深刻理解。在浅盘对决或豪门客战时，潜意识把注码推向让球热门或受让爆冷，忽略了平局是全市场注码比例最低（通常仅占 8%~12%）、做市商净赔付最小化最具诱惑力的落脚点（Levitt 2004, Andrikogiannopoulou 2011）。
2. **机械死尺子滥用（Dogmatic One-Strike Veto）**：
   旧规约中的“平局死刑三条件”被大模型机械执行：一看到平赔顶高（如 4.28~4.30）或大小球升到 3.0，就机械判定“平局生存空间被锁死，彻底排除 0-0/1-1”，直接掉进做市商利用高平赔掩护 0-0 闷平的经典陷阱。
3. **刻舟求剑与规约污染风险（Overfitting Hazard）**：
   若直接将“昨天 001、002、003 出了平局”作为补丁写入推演技能，将严重违反 H2 抽象立宪铁律，导致模型过拟合于个别场次。必须通过抽象出通用的物理数学标尺，实现自洽解题。

### Requirements

#### R1. 平局双态做市商微观结构模型
推演规约必须定义平局的两种经典做市形态，严禁单一死尺化：
- **模式 A（浅盘平半真防锁平型）**：两队均势（亚盘平手至平半），主流机构平赔出现系统性压制（如威廉/立博平赔 $\le 3.35$），亚盘由半球退平半或死卡平半高水，送打平输半的便宜诱散户去胜负两头，实际真实设防平局。
- **模式 B（深盘假摔驱赶冷平通杀型）**：名气强队客让深盘（$\ge -0.75$），亚盘中盘假摔强升盘挂满水（$\ge 1.05$），大小球被动拉升，欧指平赔极端顶高（$\ge 3.80\sim 4.30$）制造“必分胜负”假象驱赶散户下注两头。一旦受让下盘防守稳固，做市商以 0-0 闷平实现客胜、让负、大球三盘全额通杀。

#### R2. 废除平局一票否决机械死尺
- 彻底拔除“平赔高于 3.50 必无平”、“大小球 $\ge 2.75$ 必无平”等绝对化一票否决表述。
- 遵循 Dimitriadis et al. (2021) CORP 评分与尾部校准理论：单一赔率极端高挂仅代表市场对该项的无偏概率估值较低，绝不代表做市商物理排除该赛果，严禁剥夺大模型根据主队防守硬度与双方战意进行综合权衡的权利。

#### R3. Constantinou (2017) 浅盘平半抽水收割逻辑内化
- 明确平半盘（-0.25）在平局时的结算数学本质：买让球方输 50% 本金，买受让方赢 50% 贴水。
- 当欧赔主流平赔在 3.10~3.35 深度设防且亚盘退平半时，做市商打出平局不仅无需全额赔付任何一方独赢，反而可以吃下让球方半数本金并赚取全部胜负注码的手续费，属于做市商数学期望值最高的终极收割形态。

#### R4. 严格恪守 H2 抽象立宪铁律
- 推演技能文件（`skills/deep-analysis/`）中不得出现任何具体的队伍名称、特定场次代号（如周三001、002、003）或偶发赛果比分。
- 所有具体案例与历史复盘教训，100% 收敛至 `MEMORY.md` 战法库与每日复盘记录。

#### R5. 契约卡质检与三端落槌自洽
- 更新 `skills/deep-analysis/references/03-裁决与交接.md` 中的 `evo_block` 与落槌门禁，允许在满足做市商平局特征时首选平局或将平局作为核心防守项，严禁因去水点概率偏低而强制降级平局。

### Key Decisions
- **KD1**: 拒绝在规约中增加“若昨日出平局今日优先看平”的应激规则，坚持从倍率时序与做市商净赔付的第一性原理出发建立模型（Governs R1, R2）。
- **KD2**: 将平赔极端顶高（$\ge 3.90$）重新定义为“散户资金驱赶雷达（Sentiment Eviction Radar）”，而非“平局死刑判决书”（Governs R1, R2）。

### Scope Boundaries
- **In-Scope**:
  - `skills/deep-analysis/references/02-三盘定价.md`：注入平局双态做市商模型、Constantinou 2017 平半抽水收割机制、Winkelmann 2026 假摔驱赶冷平通杀机制。
  - `skills/deep-analysis/references/03-裁决与交接.md`：去死尺化契约卡质检口径。
  - `MEMORY.md`：沉淀分类十（浅盘平半真防锁平型）与分类十一（深盘假摔驱赶冷平通杀型）实战案例。
- **Out-of-Scope**:
  - 不修改爬虫数据结构（数据工位链路完备无缺陷）。
  - 不引入新的外部脚本或临时中转文件。
- **Deferred to Follow-Up Work**:
  - 针对两回合杯赛赛制下“各取 1 分携手出线”的博弈论默契球专项因子。

---

## Planning Contract

### Key Technical Decisions
- **KTD1. 平局双态微观做市标尺（session-settled: user-directed）**:
  在 `02-三盘定价.md` 中建立抽象的“真防锁平态（Low-Draw Pinning）”与“假摔驱赶态（High-Draw Eviction）”双态判定框架，由大模型根据盘赔时序客观匹配，彻底替代旧有的单一平赔门禁。
- **KTD2. 废除一票排平死尺子（session-settled: user-directed）**:
  清理所有“若 X 则平局必死”等侵犯大模型推演主权的伪代码式死规矩，将极端赔率降维为“情绪张力异常雷达”。
- **KTD3. H2 抽象立宪隔离机制（session-settled: user-approved）**:
  规约层只写纯抽象做市博弈数学定理，具体球队名（浦项、鹿岛、雷恩等）与比赛代号（001、002、003）严禁跨过规约边界，实战映射全部写入 `MEMORY.md` 战法库。

### High-Level Technical Design

```
                  【大模型看数与平局做市商状态机】
                                 │
                 ┌───────────────┴───────────────┐
                 ▼                               ▼
       【分支 A：浅盘均势局】            【分支 B：深盘热门局】
     (亚盘 -0.25 ~ 0.25 浅盘)          (客让/主让 ≥ -0.75 深让)
                 │                               │
       ┌─────────┴─────────┐           ┌─────────┴─────────┐
       ▼                   ▼           ▼                   ▼
【真防锁平态】       【胜负分流态】   【假摔驱赶态】       【正向大胜态】
- 亚盘退平半送便宜   - 平赔高挂不设防 - 强升深盘挂满水   - 升盘压至超低水
- 欧赔平赔压低至     - 胜负两头真防守 - 平赔极端顶高     - 欧指一路死封
  3.10 ~ 3.35        - 双方必争胜负   - 制造必分胜负假象 - 大小球与穿盘共振
- 打平收割双方注码                     - 终局 0-0 通杀两头
       │                                       │
       ▼                                       ▼
【落槌：首选平局】                      【落槌：首选平局/让平】
```

---

## Implementation Units

### U1. 重构平局双态做市商微观结构模型（`02-三盘定价.md`）
- **Goal**: 在三盘定价规约中建立平局双态做市商微观模型，拔除“平局死刑”等机械一票否决死尺。
- **Requirements**: R1, R2, R4.
- **Dependencies**: None.
- **Files**: `skills/deep-analysis/references/02-三盘定价.md`
- **Approach**:
  - 在第 4 步欧指与第 6 步三盘联动中，正式写入【做市商平局微观定价双态模型】：
    1. **真防锁平态（Low-Draw Pinning）**：两队在浅盘博弈中，全网主流平赔持续压缩至 $\le 3.35$（如威廉、立博降至 3.25 阻平），亚盘由半球退至平半，属于做市商真实设防打平收割双方注码。
    2. **假摔驱赶态（High-Draw Eviction，Winkelmann 2026 Head-Fake）**：让步方深让且中盘假摔强升盘挂满水（$\ge 1.05$），欧指平赔极端顶高（$\ge 3.80\sim 4.30$），其物理本质是利用极端高平赔驱赶散户下注胜负两头，形成平局注码绝对真空。此时若受让下盘防线硬朗，必须高度警惕 0-0 闷平通杀局！
  - 彻底删除“大球盘 $\ge 2.75$ 或升生死盘时一票排平”等死尺表述，修正为“需结合进球几何分布与平赔设防深度综合研判”。
- **Test Scenarios**:
  - 场景 1：验证 `02-三盘定价.md` 中包含真防锁平态与假摔驱赶态的完整定义。
  - 场景 2：验证无任何具体队伍名称与赛事编号出现。
  - 场景 3：验证“平局死刑”等绝对化一票否决表述被彻底清除。
- **Verification**: 正则扫描无违规模式，内容完整落地。

---

### U2. 注入 Constantinou (2017) 浅盘平半抽水收割逻辑（`02-三盘定价.md`）
- **Goal**: 明确亚盘客让平半（-0.25）或主让平半（0.25）在平局时的做市结算数学逻辑。
- **Requirements**: R3, R4.
- **Dependencies**: U1.
- **Files**: `skills/deep-analysis/references/02-三盘定价.md`
- **Approach**:
  - 在欧亚折合与亚盘分析段落中，增补【平半盘打平之做市商抽水最大化模型（Constantinou & Fenton 2017）】：
    - 平半盘下，打平使得买让球方损失 50% 本金，买受让方赢得 50% 贴水。做市商不仅不需要全额赔付任何独赢大项，而且可以收割让球方半数本金并赚取全部胜负注码的手续费。
    - 凡两队初盘为半球生死盘，临盘退至客让平半送便宜中低水，且欧洲五巨头平赔压低至 $\le 3.35$ 设防时，首选必须锁定平局对冲。
- **Test Scenarios**:
  - 场景 1：断言 Constantinou & Fenton (2017) 引用与平半盘抽水收割数学逻辑已准确入库。
- **Verification**: 文件检查通过。

---

### U3. 注入 Winkelmann (2026) 深盘假摔出货之冷平通杀识别协议（`02-三盘定价.md`）
- **Goal**: 建立深盘高水平赔极端顶高时的冷平识别指纹，杜绝被做市商假摔造势蒙骗。
- **Requirements**: R1, R2, R4.
- **Dependencies**: U1.
- **Files**: `skills/deep-analysis/references/02-三盘定价.md`
- **Approach**:
  - 增补【深盘假摔出货之冷平通杀指纹（Winkelmann et al. 2026 & Levitt 2004）】：
    - 指纹一：亚盘强行跳档升深盘（如半球升半一、半一升一球），但在高档位贴水高悬在 $\ge 1.05$ 满水，做市商毫无穿盘赔付顾虑。
    - 指纹二：大小球被动拉升（如 2.5 升 3.0 球），但实际受让下盘具备密集防守硬度，进攻方客战疲软。
    - 指纹三：全网平赔极端顶高（$\ge 3.80\sim 4.30$），散户注码在平局上彻底枯竭（<10%）。
    - 判定结论：此形态为做市商制造两头对决假象的“假摔出货（Head-Fake）”，做市商真实底牌是利用 0-0 闷平通杀客胜、让负与大球，推演必须将平局作为核心防守甚至首选冷门！
- **Test Scenarios**:
  - 场景 1：断言 Winkelmann 2026 Head-Fake 与冷平通杀三指纹完整写入。
- **Verification**: 文件检查通过。

---

### U4. 升级契约卡质检与三端落槌自洽规约（`03-裁决与交接.md`）
- **Goal**: 优化契约卡质检与三端落槌，允许合理推演平局，不被去水点概率束缚。
- **Requirements**: R2, R5.
- **Dependencies**: U1.
- **Files**: `skills/deep-analysis/references/03-裁决与交接.md`
- **Approach**:
  - 更新契约卡质检与交接要求：
    - 明确平局在去水点概率上通常天然低于胜负两头（25%~30%），严禁仅因 OO-EPC 去水概率第二而不敢推平。
    - 当盘面呈现“真防锁平态”或“深盘假摔通杀态”时，契约卡首选必须果断落槌【平局】，并在落槌五问中详细阐明做市商净赔付通杀逻辑。
- **Test Scenarios**:
  - 场景 1：检查 `03-裁决与交接.md` 中的平局落槌门禁，确认无一票否决表述。
- **Verification**: 文件检查通过。

---

### U5. 实战经验沉淀至 MEMORY.md 战法库（`MEMORY.md`）
- **Goal**: 严格恪守 H2 铁律，将 2026-11-04 销售日周三001、002、003 靶向复盘经验完整收录至战法库与待验证表。
- **Requirements**: R4.
- **Dependencies**: U1, U2, U3.
- **Files**: `MEMORY.md`
- **Approach**:
  - 在《庄家做市商经典操盘战法库》中追加：
    - **分类十：【浅盘平半真防锁平型】**（沉淀周三001 浦项制铁 3:3 大阪钢巴、周三003 雷恩 0:0 奥林匹亚科斯案例）；
    - **分类十一：【深盘假摔驱赶冷平通杀型】**（沉淀周三002 武里南联 0:0 鹿岛鹿角案例，分析 1.11 满水假摔与 4.30 高平赔通杀机理）。
  - 在《待验证假设表》中立项跟踪这两类平局做市战法的实战命中率。
  - 在《关键教训》中记录本次集体踩雷的因果溯源与认知迭代。
- **Test Scenarios**:
  - 场景 1：确认 `MEMORY.md` 包含分类十与分类十一。
  - 场景 2：确认 001、002、003 案例细节完整收录。
- **Verification**: 文件检查通过。

---

### U6. 自动化门禁与回归验证（测试与审计）
- **Goal**: 运行全套自动化检查，确保技能规约 100% 抽象化、零死尺、零队名，全量单元测试通过。
- **Requirements**: All.
- **Dependencies**: U1, U2, U3, U4, U5.
- **Files**: 全量受影响文件
- **Approach**:
  - 运行 Python 正则扫描脚本，核查 `skills/deep-analysis/` 下所有 `.md` 文件，确保无违规球队名称、无特定场次编号、无“平局必死”等死尺词汇。
  - 运行 `py -3.13 -m unittest discover -s skills/match-scraper/tests/`，确认 73 项单元测试无回归全绿。
- **Test Scenarios**:
  - 场景 1：执行自动化正则审计脚本，结果为 PASS。
  - 场景 2：执行 unittest，73 项测试全部通过。
- **Verification**: 退出码 0，全绿通过。

---

## Verification Contract

1. **门禁一：H2 抽象立宪与死尺拔除断言**
   执行 Python 正则扫描：
   ```bash
   python -c "
   import glob, re
   files = glob.glob('skills/deep-analysis/**/*.md', recursive=True)
   bad_patterns = [
       r'平局.*必死', r'彻底排除平局', r'平局死刑',
       r'浦项制铁', r'大阪钢巴', r'武里南联', r'鹿岛鹿角', r'雷恩', r'奥林匹亚科斯'
   ]
   found = []
   for f in files:
       with open(f, 'r', encoding='utf-8') as fp:
           c = fp.read()
       for p in bad_patterns:
           if re.search(p, c):
               found.append((f, p))
   assert not found, f'FAIL: {found}'
   print('PASS: Zero team names and zero dogmatic draw rules!')
   "
   ```
2. **门禁二：做市商平局微观模型学术引用断言**
   ```bash
   python -c "
   with open('skills/deep-analysis/references/02-三盘定价.md', 'r', encoding='utf-8') as f:
       c = f.read()
   assert 'Constantinou' in c, 'Missing Constantinou citation'
   assert 'Winkelmann' in c, 'Missing Winkelmann citation'
   assert 'Head-Fake' in c or '假摔' in c, 'Missing Head-Fake model'
   assert '真防锁平态' in c and '假摔驱赶态' in c, 'Missing dual draw modes'
   print('PASS: Draw market-making models verified!')
   "
   ```
3. **门禁三：单元测试回归**
   ```bash
   py -3.13 -m unittest discover -s skills/match-scraper/tests/
   ```

---

## Definition of Done

1. `docs/plans/2026-11-05-1250-refactor-draw-prediction-and-anti-overfitting-architecture-plan.md` 完整落盘。
2. `skills/deep-analysis/` 内部已彻底建立平局双态做市商微观结构模型，拔除所有平局一票否决死尺。
3. `skills/deep-analysis/` 中 100% 零队伍名称、零场次编号，恪守 H2 抽象立宪。
4. `MEMORY.md` 战法库新增分类十与分类十一，001/002/003 靶向案例沉淀完毕。
5. 门禁一、门禁二、门禁三全部自动化测试通过。
6. 未获主人明确指令，绝不擅自执行 `git commit`。
