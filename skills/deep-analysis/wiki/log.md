# Deep Analysis Wiki 演进日志 (`wiki/log.md`)

> 记录 `skills/deep-analysis/wiki/` 的每次创建、洗净、战法微调、假设转正/淘汰与文献入库动作（Append-only）。

## [2026-11-07] create & compile | 初始化 `skills/deep-analysis/wiki/` 并退役根目录 `MEMORY.md` 与 `docs/`

- **前置清洗（Purge Before Migrate）**：
  - 销毁 `docs/` 根目录下 11 份过期/冗余手册（含 5 份已暂停的泊松/EV 手册、旧联赛/风格配置、旧推送模板、旧验收手册、《数据源与 API 矩阵手册》《GRAPHIFY_OFFICIAL_INTEGRATION.md》）；
  - 清洗 `MEMORY.md` 中 2026 年 3 月“8 维度/6 步法”旧框架、与 `data/{date}/journal.md` 重复的每日复盘流水账、与 `AGENTS.md` 重复的安全边界、带具体队名/编号的单场错题流水、以及已淘汰/已日落归档的僵尸假设行；
  - 将已满 5 场验证并转正的 5 条核心规律内化入 `concepts/` 与 `playbooks/`。
- **构建三层知识库（LLM Wiki + OKF v0.2）**：
  - 迁入 `raw/papers/`：19 篇顶刊论文 `.pdf`、19 篇 `.calibrated.md`、`README.md` 与 `核对记录.md`（共 40 个文件）；
  - 编译 `concepts/01..04`：`01-de-vigging-and-oo-epc.md`、`02-odds-timeseries-dynamics.md`、`03-asian-handicap-and-euro-mapping.md`、`04-handicap-tier-taxonomy.md`；
  - 编译 `playbooks/01..11`：将 11 大做市商经典战法拆分为独立 OKF v0.2 文件（`01-head-fake.md` ~ `11-deep-water-resistance.md`），全部剥离历史队名与场次编号（恪守 `AGENTS.md` H2）。
- **状态分流**：
  - 活跃「待验证表（18 条流转假设）」归入 `wiki/index.md`；
  - 「累计战绩汇总表」迁入 `skills/post-review/references/04-累计战绩与复盘总表.md`。

## [2026-11-07] routing hardening | 接通 wiki 主动路由并修复图谱死链

- **强制触发**：`deep-analysis` 读取门把 `wiki/index.md` 由「按需」改为硬门（`WIKI_INDEX_LOADED`），每次推演必须扫 §三 微元特征路由表；命中即读对应 `playbooks/0X`，结果写入契约卡 `wiki_scan` 与 `wiki_hits`；`recommendation` 轨迹验签新增 Wiki 路由硬校验，缺字段或引用不存在页码按 `blocked` 退回。
- **契约字段**：`announce.memory_summary` 新增 `wiki_scan`（表名/行数/命中数）与 `wiki_hits`（页码/触发原话/对裁决影响）。
- **图谱修复**：`graphify-out/graph.json` 将 991 个论文节点从已删除的 `docs/论文/` 重映射至 `raw/papers/`，移除 458 个指向 `MEMORY.md` 与已销毁 `docs/*.md` 的死节点，死链归零。
- **未决**：wiki 的 `concepts/` 与 `playbooks/` 尚未进入语义图谱，需下一次全量重建才会可被 Graphify 检索；文件级路由不依赖图谱，已生效。
