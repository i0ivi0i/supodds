# 数据进货 Worker 工单模板（主会话专用）
> 只供主会话/编排读取；将工单及一次核实的原生环境内联派单。Worker 不重读磁盘规范、不重新探索环境；内联工单以 ≤2KB 为压缩目标。
## 1. 标准进货 Worker
```yaml
task:
  goal: |
    【阶段一搬运工】承包场次：{matchIds}，销售日：{销售日}。
    【环境】主会话填入已核实的项目根、原生Shell、Python/ETLX/SQLite绝对路径、仓库外JSONL路径及已知不可用命令；缺项回报，不猜路径、不试Bash/WSL桥接、不重试已知缺失的jq。
    1) 用已核实Python调用 scripts/ingest_spider.py（相对本技能目录），参数为 --match-id {matchId} --sales-date {销售日} --home {主队} --away {客队} --output {jsonl}；按刷新指令决定 --force。
       导出20行JSONL，1x2d.js最后请求。正常日志仅警告/错误，保留结构化摘要与失败项，不回传页面全文。
       同域名单并发；基础延迟 1.0–3.0 秒抖动；403/429 指数退避；默认 HTTP/2，协议错误自动降级 HTTP/1.1（也可用 `--http1` 强制）；不手写选择器。
    2) 按宿主原生操作准备工作目录并确认归属；已有工作库保留现场，不盲删。工作库单写者串行，从空库启动，不手写DDL。
    3) 用已核实ETLX调用 -config {project_root}/data/pipeline.md -date {销售日} -file {jsonl}；工作目录须使流水线的 data/.build/build.db 落在本次许可范围。错误保留在宿主工具日志，任一步失败停线。
    4) 只有 GATE_FINAL 两项全 0（FinalSevenTables=0、FinalSingleFileJournal=0，已由 pipeline.md 自动切回 journal_mode=DELETE 并过 integrity_check=ok）、7 表、0 视图才晋升：
       用已核实SQLite验收工作库的表数、视图数、journal_mode和integrity_check；这是阶段1装配验收，不在Evo查询里执行PRAGMA。
       按主会话内联的 SKILL §4.2 晋升顺序执行；不直接覆盖已有正式库，失败保留工作库与原目标。来源空项凭证随回执交接，核销前保留JSONL；人类看板不能代替.db。
    【禁令】不写临时脚本（.py/.ps1/.js/.bat/.sh）、不建 tmp_*、不落 .txt、不做盘赔思考、不定胜负、不改代码、不写卷宗、不 git 探测、不调用 execute_code 做抓取/清洗/对账。
    【回传】只回传 matchId、最终 .db 路径、端点计数、七表行数、GATE_FINAL、失败项及必要空项来源凭证（JSONL定位、同场同端点的状态、时点、哈希与明确空状态；无空项省略）。
```
## 2. 验收纪律
- Worker 回传不是完成凭证；主会话必须核对落盘文件、`GATE_FINAL`、七表行数，再写当日卷宗。
- 主会话是唯一 Central Scheduler；同域名单并发，同一工作库串行；按宿主有界等待取紧凑进度，不反复读长日志。
- Worker 只交付 `data/{销售日}/{matchId}.db` 与证据；Evo 只读入口由 `post-review` 在阶段 1 验收后建立并跑探针。
