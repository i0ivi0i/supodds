# Concepts

> Shared domain vocabulary for this project — entities, named processes, and status concepts with project-specific meaning. Seeded with core domain vocabulary, then accretes as ce-compound and ce-compound-refresh process learnings; direct edits are fine. Glossary only, not a spec or catch-all.

## 胜平负裁决

### 冻结排序
推演者在仲裁前首次确定并保留的主胜、平局、客胜先后顺序，连同当时的依据一起用于核对独立判断。

### 三端对质
推演者逐一比较主胜、平局和客胜的支持证据与反证，解释首选在何种情况下失效，以及次选为何领先第三名、何时两者应交换。

### 仲裁回执
仲裁对一次提交给出的正式答复，表明是否形成主次选及其依据，或记录无法给出选项的原因。

### 归档复演
用保存的历史资料重走推演流程，以检查当时的信息在指定规则下如何影响判断。

缺少采集时间凭证或已知赛果时，复演只支持排查问题，不计入独立盲测成绩。

## 盘口分析与演化

### 截面水差 vs 同档时序
截面水差指截止同一时刻、同一盘口下对立两侧贴水的现价差值（如大小球 `大水 - 小水`）；同档时序指保持同一盘口不变时，单侧贴水随时间先后的变化方向。二者物理维度独立，分析须分开陈述，不得用末段时序变化否定现价截面水差。

### 盘赔主权
公开战绩、豪门名气与伤停信息首先视作庄家可用的诱导题材，仅用于风险与信心约束；一切胜负方向判断必须由多机构全盘口倍率、时序波动与欧/亚/大小球三盘联合定价检验并主导。

### 双轮进化（快轮 / 慢轮）
快轮指依靠纯样本外赛前至赛后闭环每日自动演化的概率与感知层（共形预测、贝叶斯更新、汤普森采样、XGBoost 多树组合与 MLP 残差感知）；慢轮指人工审定后对 OKF Wiki（入口路由、战法正文与竞争树排伪）的低频演进，硬代码仅作最后万不得已的兜底。
