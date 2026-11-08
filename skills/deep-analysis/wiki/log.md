# Deep Analysis Wiki 演进日志 (`wiki/log.md`)

> 记录 `skills/deep-analysis/wiki/` 的每次创建、洗净、战法微调、假设转正/淘汰与文献入库动作（Append-only，遵循 Google OKF v0.2 §9 规范）。

## 2026-11-08

- **Captain SOP & QRH Flight Manual SSOT Cohesion (`U1–U4`)**:
  - 将四大做市流派全谱系分工（尖锐标杆/商业散户零售/欧陆体系防守哨兵/交易所与共识池 + 中国体彩 `1129` 物理隔离铁律）与三大跨流派合谋判别算子（`【掩护出货算子】` 含 `Underdog Upset Hedge` 深盘爆冷对冲、`【共振设防算子】`、`【内幕警报算子】`）统一收口至唯一真家 `concepts/01-de-vigging-and-oo-epc.md` §三，并增补结构化 `not:` 排除边界；
  - 将 `wiki/index.md` 升级为剥洋葱树状航空飞行手册（QRH — Quick Reference Handbook），在 §三 新增第 9 行跨流派合谋算子快速路由（`rows: 9`）；
  - 将机长十步 SOP（`references/01-看数与物理基准.md`、`02-三盘定价.md`、`03-裁决与交接.md`）彻底单向指针化，拔除手抄的 Constantinou 7 级欧亚折算数字表、合谋算子重复长文与战法重复段；
  - 移除 `post-review/references/04-累计战绩与复盘总表.md` 末尾的 `## 2. 策略调优记录`，使 `04` 回归纯数字累计账本，所有抽象做市机理与战法演进 100% 归口 `skills/deep-analysis/wiki/`，并在 `test_downstream_contract.py` 新增 `test_captain_sop_and_qrh_wiki_ssot_cohesion` 守门测试。
- **Residual Contract Card v3 & OKF v0.2 Official Lifecycle Alignment**:
  - 对齐 `GoogleCloudPlatform/open-knowledge-format` (`SPEC.md` v0.2 §4–§12)：将 `concepts/01..04.md`、`playbooks/01..11.md` 与 `raw/papers/*.md` 的生命周期状态统一迁移至官方枚举 `status: stable`，将 `concepts/01..04` 与 `playbooks/01..11` 的 `not:` 升级为结构化边界列表 `[{term, why, instead}]`，并在高频原典 `sources` 中补充 `usage_count` 与 `usage_window`；
  - `skills/deep-analysis/references/03-裁决与交接.md` 契约卡升级至 `card_version: 3`：增设 `regime`（联赛层级、亚盘退本结构 `full_refund | half_refund | no_refund`、大小球档位）与 `market_vector`（欧/亚/大小球三时点轨迹与 `delta_p_pin / revert_ratio / ah_euro_gap` 三项张力标量），拔除已暂停的冗余 `mechanism.poisson` 空块；
  - `skills/post-review/references/01`、`02`、`04` 落地三端有向残差向量 $\mathbf{e}_i = \mathbf{y}_i - \mathbf{p}_i$、Mincer-Zarnowitz 预测误差正交性三问及 `Noise` vs `Gap-1（特征维度缺失）/ Gap-2（样本分组错配）/ Gap-3（逻辑适用越界）` 四类归因，并在 `wiki/index.md` §四 增设残差分类列与 `stale_after` 过期治理。

## 2026-11-07

- **Hypothesis Sunset & Anti-Overfitting Audit (清理过期假设与校准累计总表)**:
  - 按 `01-论文与庄家复盘.md` 延长观察期与日落规约，移除 `2026-09-28` 提出的逾期无超额优势假设 `让平连降且让胜连升时，不得默认只赢一球`（`5 支持 | 4 反对 | 9 样本`，胜率 55.6% 无超额优势，已归入 `AGENTS.md` §5.2 第 5 条通用三维落槌原则）；
  - 清洗 `skills/post-review/references/04-累计战绩与复盘总表.md` 中的旧分日死表，恢复截至 `2026-11-05` 的 268 场真实累计总账与 30 个联赛分布，同步拔除全仓硬编码的旧本体版本锁与历史具体队名示例。
- **OKF v0.2 Conformance Upgrade**:
  - 对齐 `GoogleCloudPlatform/open-knowledge-format` (`SPEC.md` v0.2 §2–§12)：`index.md` Frontmatter 收敛为 `okf_version: "0.2"`；`log.md` 切换为纯 ISO 8601 `## YYYY-MM-DD` 日期标题；
  - 升级 `concepts/01..04.md` 与 `playbooks/01..11.md`：补齐 `status: published`、`generated`、`verified: {by: human:i0ivi0i, at: 2026-11-07T00:00:00Z, method: actuarial-audit}`（推导信任等级 `human-reviewed`）与结构化字典列表 `sources: [{id, resource, title}]`，保留领域反证字段 `not:`；
  - 为 `raw/papers/*.md`（21 个文件）补齐 `type: Reference` 标准 OKF v0.2 YAML Frontmatter；
  - 将全库 Obsidian 双链语法统一替换为标准相对路径 Markdown 链接（如 `[01-head-fake](playbooks/01-head-fake.md)`），并在 `test_downstream_contract.py` 新增 `test_wiki_okf_v02_conformance` 自动化守门测试。
- **Routing Hardening (接通 Wiki 主动路由并修复图谱死链)**:
  - `deep-analysis` 读取门把 `wiki/index.md` 升级为硬门（`WIKI_INDEX_LOADED`），每次推演必须扫描 §三 微元特征路由表，结果写入契约卡 `wiki_scan` 与 `wiki_hits`；`recommendation` 轨迹验签新增 Wiki 路由硬校验，缺字段或引用不存在页码按 `blocked` 退回；
  - `graphify-out/graph.json` 将 991 个论文节点从已删除的 `docs/论文/` 重映射至 `raw/papers/`，移除 458 个指向 `MEMORY.md` 与已销毁 `docs/*.md` 的死节点，死链归零。
- **Creation & Compilation (初始化 `skills/deep-analysis/wiki/` 并退役根目录 `MEMORY.md` 与 `docs/`)**:
  - 销毁 `docs/` 根目录下 11 份过期/冗余手册，清洗 `MEMORY.md` 旧框架、重复流水与带具体队名/编号的单场记录；
  - 迁入 `raw/papers/`（19 篇顶刊 `.pdf`、19 篇 `.calibrated.md`、`README.md` 与 `核对记录.md`）；编译 `concepts/01..04` 与 `playbooks/01..11`（恪守 `AGENTS.md` H2 零队名/零比赛编号）；
  - 活跃「待验证表（18 条流转假设）」归入 `wiki/index.md`，「累计战绩汇总表」迁入 `skills/post-review/references/04-累计战绩与复盘总表.md`。
