# 模式三·完场赛果极速流（Score Stream）实现规范

> **定位**：完场赛果物理采集规范。本文件为 `skills/match-scraper/SKILL.md` 的一级参考文件，定义纯 HTTP、零浏览器的极速赛果抓取端点与字段解析。

---

## 1. 直取全量赛果（第一优先级·耗时 < 0.2 秒）

调用 `scrapling` MCP 的 `make_request`，纯 HTTP、零浏览器，单次请求即可获取全天所有场次的实时状态与比分（全量 100% 覆盖）：
```json
{
  "url": "https://jc.titan007.com/xml/bf_jc.txt?{timestamp}",
  "extraction_type": "text",
  "impersonate": "safari184_ios",
  "stealthy_headers": true
}
```

---

## 2. 赛果字段与状态字典

Feed 以 `$` 分割前部联赛字典与后部比赛列表，比赛记录以 `!` 分割，字段以 `^` 分割：
- `[0]`: `matchId`（比赛纯数字唯一 ID）
- `[1]`: 开球时间（`Y,M0,D,h,m,s`，月份 0 基）
- `[3]`: 比赛状态码（全系统唯一枚举真相源）：
  - `-1`: **完场**（比赛结束，可以进行赛后结算对账）
  - `0`: **未开赛**
  - `1`: **上半场**
  - `2`: **中场休息**
  - `3`: **下半场**
  - `-10`: **取消**
  - `-12`: **腰斩/延期**
  - `-13`: **中断**
  - `-14`: **待定**
- `[4]`: 竞彩编号（如 `周日025`）
- `[8]`: 主队名称
- `[10]`: 客队名称
- `[11]`: **主队全场进球数**（实时/完场）
- `[12]`: **客队全场进球数**（实时/完场）
- `[13]`: 主队半场得分
- `[14]`: 客队半场得分

---

## 3. 手机端轻量单场备用（二级兜底）

当且仅当 `bf_jc.txt` 发生网络异常或需要核验单场争议时，调用**球探手机版轻量端点**（~1.1KB，比桌面版 38KB 轻 34 倍，零 DOM 噪声）：
```json
{
  "url": "https://m.titan007.com/analy/Analysis/{matchId}.htm",
  "impersonate": "safari184_ios",
  "stealthy_headers": true
}
```
直接提取正文中的比分数字与状态（如“完场”、“进行中”）。
- 手机端单场赛况/事件：`https://m.titan007.com/analy/shijian/{matchId}.htm`（~1.5KB）
- 手机端单场阵容/伤停：`https://m.titan007.com/analy/Lineup/{matchId}.htm`（~2.0KB）

**【立宪硬禁令】**：获取比赛结果与完赛状态，**严禁抓取桌面版分析页（`zq.titan007.com/analysis/*.htm`）或详情页（`live.titan007.com/detail/*.htm`）**！单场数据传输超过 5KB 视为违规冗余 I/O。

---

## 4. 标准赛果交付凭证（面向下游唯一交接物）

本模式处理完底层数据流后，仅向下游（如 `post-review` 复盘工位）交付标准业务凭证字典，实现乔布斯式零知识黑盒解耦；下游严禁硬编码或刺探底层 URL、指纹及切片细节：
```yaml
matchId: "{matchId}"
status: "completed"       # 规范枚举：completed (完场), in_progress (进行中), not_started (未开赛), cancelled (取消/延期)
score:
  home: {主队进球}
  away: {客队进球}
half_score:
  home: {主队半场}
  away: {客队半场}
```
