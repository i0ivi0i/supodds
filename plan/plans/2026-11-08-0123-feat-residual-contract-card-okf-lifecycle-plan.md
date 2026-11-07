---
title: Residual-Driven Contract Card and OKF Lifecycle - Plan
type: feat
date: 2026-11-08
topic: residual-contract-card-okf-lifecycle
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Residual-Driven Contract Card and OKF Lifecycle - Plan

## Goal Capsule

- **Objective:** Enable post-match review (`post-review`) to decompose prediction deviations into random noise versus three structural framework gaps (missing feature dimension, sample regime mismatch, or logic boundary violation) by freezing four odds-fluctuation coordinates in the pre-match contract card and governing knowledge evolution in `skills/deep-analysis/wiki/` under the official Google Open Knowledge Format (OKF) v0.2 lifecycle (`status: draft | stable | deprecated`, `stale_after`, and structured `not:` boundary declarations).
- **Means:** Extend `announce.memory_summary` (`card_version: 3`) with `regime` (including Asian handicap refund structure `full_refund | half_refund | no_refund`) and `market_vector` (`delta_p_pin`, `revert_ratio`, `ah_euro_gap`), add Mincer-Zarnowitz signed-residual $\mathbf{e}_i = \mathbf{y}_i - \mathbf{p}_i$ plus CORP decomposition grading to `skills/post-review/`, migrate all 36 frontmatter-bearing `skills/deep-analysis/wiki/` documents to OKF v0.2 `status: stable` with structured `not:` lists, and pin every contract in `skills/match-scraper/tests/test_downstream_contract.py` (`KTD1`–`KTD5`).
- **Product authority:** User-directed residual analysis methodology combined with official Google OKF v0.2 specification (`SPEC.md` §5, §9, and `bundles/acme_retail/` conventions), Mincer-Zarnowitz forecast-error orthogonality, Dimitriadis CORP Brier decomposition, and Hegarty & Whelan Asian-handicap refund-structure research.
- **Execution profile:** Hybrid rule-spec, OKF frontmatter migration, and Python `unittest` contract suite (`execution: code` so `ce-work` runs automated contract tests and `skill-validator`).
- **Stop conditions:** Stop if any edit increases router line counts above `ROUTER_CAPS` (`AGENTS.md <= 270`, `deep-analysis/SKILL.md <= 200`, `recommendation/SKILL.md <= 200`, `post-review/SKILL.md <= 160`), duplicates canonical formulas across skills (violating `AGENTS.md` H3), embeds historical team names or match IDs inside `skills/` (violating `AGENTS.md` H2), backfills finished historical dates (`2026-11-06`), or executes `git commit` / `git push` without explicit user instruction.
- **Open blockers:** None.

---

## Product Contract

### Summary

Upgrade the pre-match cognitive contract card in `skills/deep-analysis/references/03-裁决与交接.md`, the daily sealing gate in `skills/recommendation/SKILL.md`, the next-day residual audit in `skills/post-review/`, and the domain knowledge base in `skills/deep-analysis/wiki/` into a single closed loop. Pre-match cards record compact, human- and agent-verifiable odds time-series coordinates; next-day reviews classify every deviation along a strict residual taxonomy without single-match overfitting; and repeated framework gaps evolve playbook boundaries through OKF v0.2 native lifecycle primitives.

### Problem Frame

Previously, `skills/deep-analysis/references/03-裁决与交接.md` defined a 70-line machine-heavy YAML block for `announce.memory_summary` alongside a narrative prose card. Because the machine block contained redundant counters and paused Poisson placeholders rather than compact coordinates for odds fluctuations, daily runs in `data/{销售日}/journal.md` either wrote freeform narrative summaries (`2026-11-04`, `2026-11-05`) or skipped the `## 深度分析` section entirely (`2026-11-06`).

When a match outcome deviated from the pre-match expectation, the narrative card could not tell the next-day reviewer whether the miss came from an unobserved odds dimension, applying a major-league playbook to the wrong match regime, or hitting the natural失效 boundary of the chosen playbook. Furthermore, `skills/deep-analysis/wiki/` used a non-standard `status: published` value and single-string `not:` notes instead of OKF v0.2's `status: draft | stable | deprecated`, `stale_after` timestamps, and structured `not: [{term, why, instead}]` boundary declarations.

### Key Decisions

- **KD1. Four-coordinate residual contract card in `journal.md`** `(session-settled: user-approved — chosen over dumping 70-line raw YAML or keeping unstructured narrative prose: compact structured coordinates give post-review exact anchors to isolate feature, regime, and logic residuals without bloating journal.md)` — Pre-match sealing in `data/{销售日}/journal.md` records four mandatory residual coordinates per match instead of unverified freeform prose. Governs R1, R2, R3.
- **KD2. Two-level residual decomposition in `post-review`** `(session-settled: user-directed — chosen over narrative post-mortems or ad-hoc weight tweaking: separating random noise from three typed framework gaps prevents overfitting to single-match outcomes while exposing recurring blind spots)` — Next-day review classifies every deviation first into random anomaly (`Noise`) vs framework gap (`Gap`), and further decomposes `Gap` into missing feature dimension (`Gap-1`), sample regime mismatch (`Gap-2`), or logic boundary violation (`Gap-3`). Governs R4, R5, R6.
- **KD3. Official Google OKF v0.2 lifecycle for `skills/deep-analysis/wiki/`** `(session-settled: user-directed — chosen over inventing custom residual markdown files under data/ or keeping non-standard status: published: native OKF v0.2 primitives keep SSOT in wiki/ and match upstream SPEC.md)` — Align all concept and playbook documents with OKF v0.2 `status: draft | stable | deprecated`, ISO 8601 `stale_after`, structured `not: [{term, why, instead}]` boundary lists, `sources` usage signals, and `verified` trust tiers. Governs R7, R8, R9, R10.

```mermaid
flowchart TB
  subgraph PreMatch["Stage 2 & 3: Pre-Match Contract Card (journal.md ## 深度分析)"]
    C1["1. Regime Tag (联赛层级 × 初盘档位 × 大小球档位)"]
    C2["2. 3-Market Time-Series Vector (欧/亚/大小 t0 -> t_ext -> t_latest & 四流派分歧)"]
    C3["3. Invoked OKF Logic & Expectation (wiki_hits + OO-EPC p + 首/次选)"]
    C4["4. Quantitative Falsifiers (F1/F2 阈值 + 时间窗 + 走势源)"]
  end

  subgraph PostReview["Next Day 10:30: Residual Decomposition (journal.md ## 赛后复盘)"]
    R0["Compute Probability & Handicap Residual (Actual - Expected)"]
    N["[Noise 随机异常] 红牌/极端偶发方差 -> 仅归档，严禁改规则"]
    G1["[Gap-1 特征维度缺失] 漏看某盘口/水位拐点维度"]
    G2["[Gap-2 样本分组错配] 跨联赛/跨盘口档位错套战法"]
    G3["[Gap-3 逻辑适用越界] 战法在该边界下天然失效"]
  end

  subgraph OKFWiki["OKF v0.2 Knowledge Lifecycle (skills/deep-analysis/wiki/)"]
    D["status: draft + stale_after (+21d) 候选观察池"]
    S["status: stable 正式战法与概念"]
    NOT["not: [{term, why, instead}] 战法失效边界声明"]
    DEP["status: deprecated 证伪退役保留历史回溯"]
  end

  PreMatch --> R0
  R0 --> N
  R0 --> G1
  R0 --> G2
  R0 --> G3
  G1 -->|单场先登记，累计 >=3 次增补观察维度| D
  G2 -->|累计 >=3 次写入对应战法排除边界| NOT
  G3 -->|累计 >=3 次写入对应战法排除边界| NOT
  D -->|满 5 场且支持率 >=70%| S
  D -->|满 5 场反对 >= 支持 或 now >= stale_after| DEP
```

### Requirements

**Pre-Match Residual Contract Card (`deep-analysis` & `recommendation`)**

- R1. Each match entry sealed under `## 深度分析` in `data/{销售日}/journal.md` (via `announce.memory_summary`) must record a structured **Sample Regime Tag (`regime`)** combining `league_tier`, `ah_tier_and_refund` (opening Asian handicap depth plus refund structure: `full_refund` integer line `0/-1`, `half_refund` quarter line `-0.25/-0.75/-1.25`, or `no_refund` half-goal line `-0.5/-1.5`), and `ou_tier` so next-day review can test for sample grouping mismatch.
- R2. Each match entry under `## 深度分析` must record a **Three-Market Fluctuation & Tension Vector (`market_vector`)** capturing opening (`t_0`), intermediate extremum (`t_ext`), and pre-match latest (`t_latest`) coordinates across 1X2, Asian Handicap, and Over/Under, alongside the cross-tier divergence across Pinnacle (`177/47`), Asian commercial houses (`3/1/8`), Betfair/Polymarket, and Sporttery (`1129` retail radar), plus three dimensionless tension scalars (`delta_p_pin`, `revert_ratio`, `ah_euro_gap`), while referencing `.db` via `data_ref` (`evo_task_id`, `db_sha256`, `W1-W7`, and 22 starters) without duplicating raw tables.
- R3. Each match entry under `## 深度分析` must record **Invoked Logic & Quantitative Falsifiers**: `wiki_hits` (`status: stable` only, verified against frontmatter `not:` exclusions), Graphify cognitive gene (`论文节点 -> 博弈机制 -> 裁决逻辑`), OO-EPC de-vigged probabilities `(p_home, p_draw, p_away)`, primary/secondary pick with three-way elimination rationale, and executable falsifiers (`F1`, `F2`) with explicit metric, threshold, time window, and source.

**Next-Day Residual Decomposition & Anti-Overfitting Gate (`post-review`)**

- R4. During post-match review, `skills/post-review/` must evaluate every match's `F1/F2` trigger status (`[未触发]` or `[已触发]`), compute both the **signed probability residual vector** $\mathbf{e}_i = (y_{\text{主}} - p_{\text{主}},\, y_{\text{平}} - p_{\text{平}},\, y_{\text{客}} - p_{\text{客}})$ and the CORP Brier decomposition ($\text{Brier} = \text{MCB} - \text{DSC} + \text{UNC}$), and classify every deviation into either `[Noise 随机异常]` or `[Gap 框架短板]`.
- R5. Whenever a match is classified as `[Gap 框架短板]`, the review must run Mincer-Zarnowitz orthogonality attribution and assign one primary root-cause tag from three mutually exclusive residual categories:
  - `Gap-1 (特征维度缺失)`: a decisive odds fluctuation or cross-market signal existed in `.db` (`market_vector`) but was omitted or under-weighted (`DSC` deficit);
  - `Gap-2 (样本分组错配)`: the invoked playbook/logic was applied across incompatible `regime` boundaries such as league tier or AH refund structure (`MCB` regime calibration error);
  - `Gap-3 (逻辑适用越界)`: both `regime` and `market_vector` were read accurately, exposing an unrecorded boundary condition where the invoked playbook itself fails.
- R6. `skills/post-review/` must enforce the anti-overfitting and SSOT redlines: `[Noise 随机异常]` triggers zero edits to `wiki/`; per-match residual diagnostics are written to `data/{销售日}/journal.md`, cross-date recurring `Gap-1/2/3` pattern counts are tracked in `skills/deep-analysis/wiki/index.md` §四 (while `04-累计战绩与复盘总表.md` records only match-ID-free aggregate counters per `AGENTS.md` H2), and structural updates to `wiki/playbooks/*.md` require $\ge 3$ recurring independent matches.

**Google OKF v0.2 Lifecycle Alignment (`skills/deep-analysis/wiki/` & Contract Tests)**

- R7. All concept (`wiki/concepts/*.md`), playbook (`wiki/playbooks/*.md`), and reference (`wiki/raw/papers/*.md`) documents must use the official OKF v0.2 §5.4 lifecycle values `status: draft | stable | deprecated` (migrating all 36 `status: published` entries to `status: stable`).
- R8. Every concept (`wiki/concepts/*.md`) and playbook (`wiki/playbooks/*.md`) must format its boundary exclusions using the official OKF v0.2 `bundles/acme_retail/metrics/gross-margin.md` structured `not:` list (`not: [{term, why, instead}]`), encoding prose falsification boundaries (including refund-structure and cross-market boundaries) rather than ad-hoc one-strike veto thresholds.
- R9. Candidate hypotheses and newly identified `Gap-1` feature dimensions in `wiki/index.md` §四 (and any `status: draft` concept/playbook) must carry an ISO 8601 `stale_after` timestamp (`+21 days` from creation) and `sources` usage signals (`usage_count`, `usage_window`), promoting to `status: stable` after 5 out-of-sample matches with $\ge 70\%$ support or transitioning to `status: deprecated` / sunset when falsified or when `now >= stale_after`.
- R10. `skills/match-scraper/tests/test_downstream_contract.py` must enforce the OKF v0.2 frontmatter schema (`status` in `{"draft", "stable", "deprecated"}`, structured `not:` list on concepts and playbooks, valid `verified` actor prefixes `human:` / `process:` / `<producer>/<version>`) and the single-owner contract for the upgraded `card_version: 3` residual card and review workflow.

### Actors

- A1. **Analysis Agent (`deep-analysis`)** — Reads `.db` via EvoOntology, scans `wiki/index.md` (`status: stable` concepts/playbooks while checking `not:` exclusions against the current match's `regime`), and emits `announce` containing the 4-coordinate residual contract card.
- A2. **Sealing & Delivery Agent (`recommendation`)** — Atomically seals `## 深度分析` (all N 4-coordinate contract cards) into `data/{销售日}/journal.md`, verifies the 4 black-box conservation laws, and then writes `## 推荐` (the 7-column table).
- A3. **Review & Evolution Agent (`post-review`)** — Executes blind falsifier checks, classifies residuals into `Noise` vs `Gap-1/2/3`, logs the residual timeline, and updates `wiki/` (`not:` boundaries, `status` transitions, `stale_after`, and `wiki/log.md`) when recurrence thresholds are met.

### Key Flows

- F1. **Pre-match 4-coordinate sealing**
  - **Trigger:** Stage 2 finishes `deep-analysis` for N matches and hands `announce` to Stage 3 `recommendation`.
  - **Actors:** A1, A2
  - **Steps:** A1 populates `regime`, `market_vector`, `logic_and_falsifiers`, and `data_ref` in `announce.memory_summary`. A2 writes all N cards under `## 深度分析` in `data/{销售日}/journal.md`, validates `Count(契约卡) == N` and non-empty quantitative falsifiers `F1/F2`, and appends `## 推荐`.
  - **Covered by:** R1, R2, R3
- F2. **Next-day residual decomposition and OKF lifecycle evolution**
  - **Trigger:** Daily 10:30 post-match review or manual review command on settled matches.
  - **Actors:** A3
  - **Steps:** A3 reads `## 深度分析` before viewing narratives, marks `F1/F2` as `[未触发]` or `[已触发]`, computes the OO-EPC Brier residual, and tags each miss as `Noise` or `Gap-1 / Gap-2 / Gap-3`. If a `Gap` recurs $\ge 3$ times on the timeline, A3 updates the target playbook's structured `not: [{term, why, instead}]` boundary or promotes/deprecates the candidate entry in `wiki/`, logging the change in `wiki/log.md`.
  - **Covered by:** R4, R5, R6, R7, R8, R9

### Acceptance Examples

- AE1. **Recurring regime mismatch updates OKF `not:` boundary instead of mutating weights**
  - **Covers:** R5, R6, R8.
  - **Given:** Playbook `03-price-over-handicap.md` (`status: stable`) is applied to a secondary-league shallow `-0.25` match and misses for the 3rd time under the same regime.
  - **When:** `post-review` runs the residual audit on the 3rd occurrence.
  - **Then:** The match is tagged `[Gap-2 样本分组错配]`, and `03-price-over-handicap.md` receives a new structured `not:` entry (`term`, `why`, `instead`) defining the secondary-league shallow-line exclusion boundary, while its core top-league logic remains untouched.
- AE2. **Single-match red-card upset is isolated as `Noise`**
  - **Covers:** R4, R6.
  - **Given:** A match has pre-match `F1/F2` both `[未触发]`, consistent three-market defense, and an early red card causes an upset.
  - **When:** `post-review` audits the match.
  - **Then:** The deviation is tagged `[Noise 随机异常]` in `journal.md` and `04-累计战绩与复盘总表.md`, and zero edits are made to `wiki/playbooks/*.md`.
- AE3. **Unverified candidate hypothesis expires via `stale_after`**
  - **Covers:** R7, R9.
  - **Given:** A `status: draft` residual hypothesis in `wiki/index.md` has `stale_after: 2026-11-29T00:00:00Z` and fewer than 5 triggered samples when `now >= stale_after`.
  - **When:** `post-review` runs its lifecycle check.
  - **Then:** The entry is marked expired/deprecated and logged in `wiki/log.md` without polluting `status: stable` playbooks.

### Scope Boundaries

- **Outside this product's identity:**
  - Do not create per-match markdown files under `data/{销售日}/residuals/*.md`; `data/{销售日}/journal.md` remains the sole daily markdown artifact alongside `{matchId}.db`.
  - Do not backfill or fabricate pre-match contract cards for already-finished historical dates such as `2026-11-06`.
  - Do not introduce BigQuery `Attested Computation` SQL runners from OKF §10; `EvoOntology` and `sports-math` remain the project's read and math engines.

### Sources / Research

- Official Google Open Knowledge Format (OKF) v0.2 Specification (`SPEC.md` §4, §5, §8, §9) and `bundles/acme_retail/metrics/gross-margin.md` (`status: draft | stable | deprecated`, `stale_after`, `not: [{term, why, instead}]`, `sources` usage signals, `verified` actor prefixes).
- Forecast Error & Residual Diagnostics Literature (H1 Reference Comparison):
  - Mincer, J. & Zarnowitz, V. (1969) / Angelini & De Angelis (2019) / Reade, Singleton & Vaughan Williams (2020) — signed forecast error $\mathbf{e}_i = \mathbf{y}_i - \mathbf{p}_i$ orthogonality regressions against pre-match information set $\Omega_i$.
  - Murphy (1973) & Dimitriadis, Gneiting & Jordan (2021, *PNAS*, local `2021_Dimitriadis_稳定可靠性图_CORP.calibrated.md`) — CORP decomposition $\text{Brier} = \text{MCB} - \text{DSC} + \text{UNC}$ separating calibration error (`Gap-2/3`), resolution deficit (`Gap-1`), and irreducible uncertainty (`Noise`).
  - Hegarty & Whelan (2024, *Review of Behavioral Finance*, "Evidence From Asian Handicap Betting on Soccer"; 2025, *International Journal of Forecasting*, "A Tale of Two Markets", local `2023_Hegarty_Whelan`) & Constantinou (2022, local `2022_Constantinou`) — 1X2 vs Asian Handicap efficiency gap (`ah_euro_gap`) and refund-structure (`full_refund` / `half_refund` / `no_refund`) return anomalies.
  - Fischer & Schmal (2025, *Economic Inquiry*, `doi:10.1111/ecin.13258`) & Winkelmann et al. (2026, local `2605.30209`) — initial inertia, lagged overreaction, and transient vs persistent odds shifts (`revert_ratio`).
  - Buchdahl, J. (*Squares & Sharps, Suckers & Sharks* & Pinnacle opening-to-closing odds ratio studies) — opening-to-closing variance and price-anchoring residuals (used as explanatory `delta_p_pin` scalar without adopting CLV as victory metric).
- `skills/deep-analysis/references/03-裁决与交接.md` — canonical owner of `announce.memory_summary` and the 4 black-box conservation laws.
- `skills/post-review/references/01-论文与庄家复盘.md` & `04-累计战绩与复盘总表.md` — canonical owners of post-match review grading and cumulative ledger.
- `skills/deep-analysis/wiki/index.md` & `wiki/playbooks/01..11.md` — domain knowledge bundle.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Evolve `announce.memory_summary` in place to `card_version: 3` while preserving downstream envelope compatibility** `(session-settled: user-approved — chosen over inventing a separate residual sidecar object or keeping paused Poisson YAML noise: keeps one canonical handoff contract in 03-裁决与交接.md and removes dead fields)` — Keep the existing top-level keys consumed by `recommendation` and `post-review` (`identity`, `wiki_scan`, `wiki_hits`, `data_ref`, `decision`, `ten_steps`, `mechanism`, `falsifiers`, `premortem`), add `regime` and `market_vector` at top level per R1–R2, and delete the dead `mechanism.poisson` sub-block (step 4 in `ten_steps` already records the paused Poisson status). `skills/deep-analysis/references/03-裁决与交接.md` remains the single canonical owner of the `announce.memory_summary` field schema (`AGENTS.md` H3).
- KTD2. **Keep routers thin by placing detailed residual math and templates in `references/`** — `skills/deep-analysis/SKILL.md` (currently 141/200 lines), `skills/recommendation/SKILL.md` (currently 189/200 lines), and `skills/post-review/SKILL.md` (currently 77/160 lines) are guarded by `ROUTER_CAPS` in `test_downstream_contract.py`. Routers receive only 1–4 line pointer updates; full `regime`/`market_vector` field definitions live in `skills/deep-analysis/references/03-裁决与交接.md`, and full signed-residual + `Noise / Gap-1 / Gap-2 / Gap-3` attribution templates live in `skills/post-review/references/01-论文与庄家复盘.md` and `02-报告与记忆.md`.
- KTD3. **Partition daily vs cross-date residual storage to honor `AGENTS.md` H2 & H3** — Per-match signed residuals $\mathbf{e}_i = (e_{\text{主}}, e_{\text{平}}, e_{\text{客}})$ and `Noise | Gap-1 | Gap-2 | Gap-3` tags are persisted in `data/{销售日}/journal.md` (`## 赛后复盘` prose + `### 样本数据` table). Cross-date recurring pattern counts (`Gap-1/2/3` recurrence counter `r/3` -> 5-match out-of-sample counter `n/5` + `stale_after`) are unified inside `skills/deep-analysis/wiki/index.md` §四 without match IDs or team names, while `skills/post-review/references/04-累计战绩与复盘总表.md` adds only aggregate residual category counters (`Noise` / `Gap-1` / `Gap-2` / `Gap-3` totals) under §1 so `04` remains 100% free of daily rows or match identifiers.
- KTD4. **Standardize OKF v0.2 frontmatter across all 36 YAML-bearing `wiki/` files without adding third-party PyYAML test dependencies** — Migrate `status: published` -> `status: stable` in `wiki/concepts/01..04.md` (4 files), `wiki/playbooks/01..11.md` (11 files), and `wiki/raw/papers/*.md` (21 files: `README.md`, `核对记录.md`, and 19 `.calibrated.md` files); keep `wiki/index.md` with `okf_version: "0.2"` only (OKF v0.2 §8) and `wiki/log.md` frontmatter-free (OKF v0.2 §9). Convert `not: <string>` in all 15 concept/playbook files into structured YAML block lists (`not:` followed by `- term:` / `why:` / `instead:` items), validated via deterministic regex/line parser in `test_downstream_contract.py` using Python stdlib only.
- KTD5. **Two-stage anti-overfitting state machine in `wiki/index.md` §四** — Unify new residual findings and existing candidate hypotheses under one table schema in `wiki/index.md` §四: `ID | 假设/边界条目 | 类型(Gap-1/2/3) | 适用分组(Regime) | 关联战法/论文 | 复现(r/3) | 样本外(支持/反对/n) | stale_after | 状态`. Existing rows with `n >= 1` map to `status: draft` with `stale_after: 2026-11-29` (`2026-11-08 + 21d` baseline migration stamp) so no historical validation progress is lost; future `Gap` observations start at `r = 1/3` (`observing`), enter 5-match out-of-sample `draft` validation (for `Gap-1`) or append a `not:` exclusion (for `Gap-2/Gap-3`) only at `r >= 3`, and graduate to `stable` at `n = 5` with support $\ge 70\%$.

### High-Level Technical Design

*Directional guidance for review, not copy-paste implementation code.*

#### 1. `announce.memory_summary` (`card_version: 3`) Residual Coordinates

```yaml
card_version: 3
identity: {matchId, lotteryNumber, league, homeTeam, awayTeam, kickoffTime, analysisTime}
regime:
  league_tier: "五大联赛 | 次级联赛 | 洲际杯赛 | 国家队赛事"
  ah_tier_and_refund: "深盘(<= -1.0) | 中盘半一(-0.75) | 中盘生死(-0.5) | 浅盘平半(-0.25) | 平手(0.0) | 客让 ; full_refund | half_refund | no_refund"
  ou_tier: "小球锁死(<=2.25) | 标准(2.5) | 开放大球(>=2.75)"
market_vector:
  ah_line_water: "t0 -> t_ext -> t_latest (CID=47/3/1)"
  euro_1x2: "t0 -> t_ext -> t_latest (CID=177/115/545)"
  ou_line_water: "t0 -> t_ext -> t_latest (CID=47/3)"
  tier_divergence: "尖锐(177/47) vs 亚洲商业(3/1/8) vs 交易所(Betfair/Poly) vs 体彩散户雷达(1129)"
  tension_scalars:
    delta_p_pin: "+/-X.X% (平博首选端初终盘去水概率位移)"
    revert_ratio: "XX% (极值回吐率; 0%=单边定格, >=50%=脉冲假摔)"
    ah_euro_gap: "+/-X.X% 或 +/-0.XX档 (亚盘折合胜率减欧指去水胜率)"
wiki_scan: {table: "index.md#三", rows: 8, matched: 0}
wiki_hits: [] # 仅限 status: stable 且经核对未命中该页 frontmatter not: 排除项
data_ref: { ... } # 保持现有 4 条黑盒守恒验签字段不变
decision: { ... } # 保持 primary, secondary, three_dimensions, probabilities(OO-EPC), confidence
ten_steps: [ ... ] # 保持 10 步硬门不变
mechanism:
  graph_genes: "[节点ID] | 演绎链：..."
  contract_card: {selection_and_exclusion, key_decision, bookmaker_hypothesis, competing_explanation, net_payout_logic, evo_block, derivation_chain, key_points, doubts, contradictions, risks}
falsifiers:
  - {id: F1, statement: "...", metric: "...", trigger: "...", deadline: "...", source: "..."}
  - {id: F2, statement: "...", metric: "...", trigger: "...", deadline: "...", source: "..."}
premortem:
  failed_because: "..."
```

#### 2. Consumer Handoff Checklist (`deep-analysis` -> `recommendation` -> `post-review`)

| Field / Section | Producer | Consumer 1 (`recommendation`) | Consumer 2 (`post-review`) | Compatibility Action |
|---|---|---|---|---|
| `identity`, `decision`, `ten_steps`, `data_ref` | `deep-analysis` (`03`) | Validates `ten_steps==10`, 4 black-box gates, maps 7-column row | Audits 10-step process score & Evo trajectory | Preserved unchanged |
| `regime` | `deep-analysis` (`03`) | Seals into `## 深度分析`; blocks if missing | Checks `Gap-2 (样本分组错配)` & refund structure | Added in `card_version: 3` |
| `market_vector` | `deep-analysis` (`03`) | Seals into `## 深度分析`; blocks if missing | Checks `Gap-1 (特征维度缺失)` via `delta_p_pin`, `revert_ratio`, `ah_euro_gap` | Added in `card_version: 3` |
| `wiki_scan`, `wiki_hits` | `deep-analysis` (`03`) | Verifies `rows==8`, valid `playbooks/0X-*.md`, `status: stable`, and `not:` check | Checks `Gap-3 (逻辑适用越界)` against cited playbook | Preserved + `not:` boundary check added |
| `falsifiers` (`F1`, `F2`) | `deep-analysis` (`03`) | Blocks if empty or non-quantitative | Evaluates `[未触发]` / `[已触发]` in Step 1.5 | Preserved unchanged |
| `mechanism.poisson` | Legacy `03` | Unused (Poisson paused since 2026-10-29) | Unused (Step 3.5 skipped while paused) | Removed in `card_version: 3` |

#### 3. OKF v0.2 Playbook Frontmatter Lifecycle & `not:` Schema

```yaml
---
type: Playbook
title: 假摔震仓做阻型（Winkelmann 瞬态冲击 vs 持久位移）
description: 优势方中盘借利空题材退盘或挂满水制造弃守假象，临盘6小时断崖折返回踩初盘防线完成震仓赶筹。
tags:
  - head-fake
  - transient-shock
  - lineup-window
  - reversion
status: stable
generated:
  by: agent:hermes/deep-analysis
  at: "2026-11-07T00:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-08T00:00:00Z"
  method: actuarial-audit
sources:
  - id: winkelmann_2026_anomaly
    resource: ../raw/papers/2605.30209_识别异常赔率波动与市场动态.calibrated.md
    title: "Winkelmann et al. (2026) — Identifying Abnormal Odds Movements and Market Dynamics (arXiv:2605.30209)"
    usage_count: 11
    usage_window:
      from: "2026-10-10"
      to: "2026-11-08"
not:
  - term: 临盘高水定格未回踩（Revert Ratio < 30% 且 t_latest >= 1.02）
    why: 平博（177/47）与主流亚盘同步退档并以高水收盘属于知情资金持久信息位移（真弃守），而非瞬态震仓。
    instead: 改判真实弃守，转向受让方下盘（参见 concepts/03-asian-handicap-and-euro-mapping 去泡沫与弃守辨析）。
  - term: 低流动性次级杯赛/友谊赛早盘孤立跳水
    why: 浅资金池单笔注码即可造成水位失真，不具备五大联赛做市商双向洗盘深度。
    instead: 按均势或观望降级处理（参见 playbooks/08-late-whipsaw-wash）。
---
```

### Sequencing

Execute in dependency order: **U1** (upstream `deep-analysis` & `recommendation` `card_version: 3` contract) $\rightarrow$ **U2** (`wiki/` 38-file OKF v0.2 migration to `status: stable`, structured `not:`, and `index.md` §四 schema) $\rightarrow$ **U3** (`post-review` signed-residual, `Noise vs Gap-1/2/3` attribution, and OKF lifecycle state machine) $\rightarrow$ **U4** (`test_downstream_contract.py` assertions + full test & `skill-validator` verification). U1 and U2 define the schemas that U3 references and U4 enforces.

---

## Implementation Units

### U1. Upgrade Pre-Match Residual Contract Card (`card_version: 3`) and Stage 3 Sealing Gate

- **Goal:** Freeze the four odds-residual coordinates (`regime`, `market_vector`, `wiki_hits` with `not:` boundary verification, and quantitative `falsifiers`) in `deep-analysis` and enforce them at the `recommendation` sealing gate while keeping both `SKILL.md` routers within `ROUTER_CAPS`.
- **Requirements:** R1, R2, R3 (inherits `KD1`, `KTD1`, `KTD2`)
- **Dependencies:** None
- **Files:**
  - Modify: `skills/deep-analysis/references/03-裁决与交接.md`
  - Modify: `skills/deep-analysis/SKILL.md`
  - Modify: `skills/recommendation/SKILL.md`
  - Test: `skills/match-scraper/tests/test_downstream_contract.py`
- **Approach:**
  1. In `skills/deep-analysis/references/03-裁决与交接.md` (`交接 2：announce.memory_summary`), bump `card_version: 2` to `card_version: 3`, insert `regime` (`league_tier`, `ah_tier_and_refund`, `ou_tier`) and `market_vector` (`ah_line_water`, `euro_1x2`, `ou_line_water`, `tier_divergence`, and `tension_scalars: {delta_p_pin, revert_ratio, ah_euro_gap}`), remove the obsolete `mechanism.poisson` YAML sub-block, and update the `wiki_hits` contract rule so any matched playbook must have `status: stable` and pass a check against its frontmatter `not:` exclusions (`not_check: "passed"`).
  2. In `skills/deep-analysis/SKILL.md` (`Wiki 强制触发` and `工位 5：交接`), update the top-level `announce.memory_summary` block list to include `regime` and `market_vector`, and add the one-clause rule requiring `wiki_hits` candidates to be `status: stable` and clear of frontmatter `not:` exclusions; keep total lines $\le 155$ (cap 200).
  3. In `skills/recommendation/SKILL.md` (`§0 检查点 2` and `§3.4 第 5–6 项`), require the `## 深度分析` sealing gate to verify non-empty `regime`, `market_vector.tension_scalars`, `wiki_scan`/`wiki_hits` (`status: stable` + `not:` check), and `falsifiers` (`F1/F2`) without duplicating `03`'s internal sub-formulas; trim redundant phrasing if needed so `skills/recommendation/SKILL.md` stays $\le 195$ lines (cap 200).
- **Patterns to follow:** Single-canonical-owner pattern in `skills/deep-analysis/references/03-裁决与交接.md` and pointer-only gate citation in `skills/recommendation/SKILL.md` §3.4 item 5.
- **Test scenarios:**
  - **Happy path:** `03-裁决与交接.md` defines `card_version: 3`, `regime:` (`league_tier`, `ah_tier_and_refund`, `ou_tier`), and `market_vector:` (`delta_p_pin`, `revert_ratio`, `ah_euro_gap`), and removes the dead `mechanism.poisson` YAML block.
  - **Edge case (router line budget):** `skills/deep-analysis/SKILL.md` and `skills/recommendation/SKILL.md` both remain strictly below their `ROUTER_CAPS` limits (200 lines each) after adding the `regime`/`market_vector` sealing check.
  - **Integration (SSOT boundary):** `recommendation/SKILL.md` references `regime` and `market_vector` at envelope level while `03-裁决与交接.md` remains the sole file enumerating `seven_tables_zero_truncation` and the 4 black-box conservation formulas.
- **Verification:** `03-裁决与交接.md`, `deep-analysis/SKILL.md`, and `recommendation/SKILL.md` agree on the `card_version: 3` envelope, contain zero historical match IDs/team names, and stay under router line caps.

### U2. Migrate `skills/deep-analysis/wiki/` to Official Google OKF v0.2 Lifecycle Schema

- **Goal:** Bring all 38 files in `skills/deep-analysis/wiki/` into strict compliance with Google OKF v0.2 (`status: draft | stable | deprecated`, structured `not: [{term, why, instead}]` boundary lists, `sources` usage metadata, `index.md` §四 residual-hypothesis lifecycle table, and `log.md` audit entry).
- **Requirements:** R7, R8, R9 (inherits `KD3`, `KTD4`, `KTD5`)
- **Dependencies:** U1
- **Files:**
  - Modify: `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md`
  - Modify: `skills/deep-analysis/wiki/concepts/02-odds-timeseries-dynamics.md`
  - Modify: `skills/deep-analysis/wiki/concepts/03-asian-handicap-and-euro-mapping.md`
  - Modify: `skills/deep-analysis/wiki/concepts/04-handicap-tier-taxonomy.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/01-head-fake.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/02-reverse-inducement.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/03-price-over-handicap.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/04-tiered-defense-mismatch.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/05-draw-compression-lock.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/06-ou-handicap-divergence.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/07-false-favorite-trap.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/08-late-whipsaw-wash.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/09-crushing-vig-suppression.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/10-multi-book-consensus-collapse.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/11-deep-water-resistance.md`
  - Modify: `skills/deep-analysis/wiki/raw/papers/README.md`
  - Modify: `skills/deep-analysis/wiki/raw/papers/核对记录.md`
  - Modify: `skills/deep-analysis/wiki/raw/papers/*.calibrated.md` (all 19 calibrated paper markdown files)
  - Modify: `skills/deep-analysis/wiki/index.md`
  - Modify: `skills/deep-analysis/wiki/log.md`
  - Test: `skills/match-scraper/tests/test_downstream_contract.py`
- **Approach:**
  1. In all 4 `wiki/concepts/*.md` and all 11 `wiki/playbooks/*.md` files, replace `status: published` with `status: stable`, add `usage_count` and `usage_window` to primary `sources` entries where applicable, and convert every single-line `not: ...` string into a 2-item structured YAML list (`not:` with `- term:`, `why:`, `instead:`) distilled directly from each file's existing `## 四、反证警戒线 (Falsifiers)` prose (explicitly encoding refund-structure, cross-market, or liquidity-tier boundaries without inventing arbitrary numeric vetoes).
  2. In all 21 `wiki/raw/papers/*.md` files (`README.md`, `核对记录.md`, and 19 `.calibrated.md` files), replace `status: published` in the YAML frontmatter header with `status: stable` while leaving calibrated OCR page bodies untouched.
  3. In `skills/deep-analysis/wiki/index.md`, keep frontmatter strictly `okf_version: "0.2"` and keep §三 at exactly 8 routing rows; upgrade §四 into `## 四、残差观察与待验证表（OKF v0.2 draft 生命周期池）` using columns `ID | 假设或失效边界条目 | 类型 | 适用分组(Regime) | 关联战法/论文 | 复现(r/3) | 样本外(支持/反对/n) | stale_after | 状态`, migrating the 17 existing candidate rows with `status: draft` and `stale_after: 2026-11-29` (`+21d` from migration date) while preserving their current out-of-sample counts (`4/5`, `3/5`, `2/5`, `1/5`, `0/5`).
  4. Append a `## 2026-11-08` audit entry to `skills/deep-analysis/wiki/log.md` (preserving frontmatter-free pure ISO date H2 format) recording the OKF v0.2 lifecycle migration (`published -> stable`, structured `not:` boundary lists, and `stale_after` governance).
- **Execution note:** Respect the session editing constraint of at most 3 parallel `patch` calls per turn on prose files; for the mechanical `status: published` -> `status: stable` replacement across the 21 `wiki/raw/papers/*.md` headers, verify untouched OCR body hashes after updating only line 4 of the frontmatter.
- **Patterns to follow:** Google OKF v0.2 `SPEC.md` §5.3–5.7 (`status: draft | stable | deprecated`, `stale_after`, `not: [{term, why, instead}]`, `sources[].usage_count`) and existing link conventions in `skills/deep-analysis/wiki/index.md`.
- **Test scenarios:**
  - **Happy path (OKF enum migration):** Zero files anywhere under `skills/deep-analysis/wiki/` contain `status: published`; all 15 concept/playbook files and all 21 `raw/papers/*.md` files carry `status: stable`.
  - **Happy path (structured `not:`):** Covers AE1. Every file in `wiki/concepts/*.md` and `wiki/playbooks/*.md` contains a multi-line `not:` list where each item specifies non-empty `term`, `why`, and `instead` keys, and all internal Markdown links resolve to existing `.md` files.
  - **Edge case (`index.md` & `log.md` invariants):** `wiki/index.md` retains only `okf_version: "0.2"` in frontmatter, preserves all 8 rows in §三 and all 19 paper links in §五, and carries ISO `stale_after` dates on all `draft` rows in §四; `wiki/log.md` has no YAML frontmatter and all H2 headings match `^\d{4}-\d{2}-\d{2}$`.
- **Verification:** All 38 `wiki/` files satisfy OKF v0.2 structural invariants with zero broken links and zero legacy `[[wikilink]]` or `status: published` tokens.

### U3. Upgrade `post-review` with Signed Residual Vector, `Noise vs Gap-1/2/3` Attribution, and OKF Lifecycle Transitions

- **Goal:** Equip `skills/post-review/` to compute signed probability residuals $\mathbf{e}_i = \mathbf{y}_i - \mathbf{p}_i$ alongside CORP Brier scores, classify every deviation into `Noise` versus `Gap-1 / Gap-2 / Gap-3` via Mincer-Zarnowitz orthogonality checks, and execute anti-overfitting OKF v0.2 lifecycle transitions (`r >= 3` recurrence gate, `not:` boundary updates, `n/5` promotion, and `stale_after` sunsetting).
- **Requirements:** R4, R5, R6, R8, R9 (inherits `KD2`, `KD3`, `KTD2`, `KTD3`, `KTD5`)
- **Dependencies:** U1, U2
- **Files:**
  - Modify: `skills/post-review/SKILL.md`
  - Modify: `skills/post-review/references/01-论文与庄家复盘.md`
  - Modify: `skills/post-review/references/02-报告与记忆.md`
  - Modify: `skills/post-review/references/04-累计战绩与复盘总表.md`
  - Test: `skills/match-scraper/tests/test_downstream_contract.py`
- **Approach:**
  1. In `skills/post-review/references/01-论文与庄家复盘.md`:
     - Under `步骤 3.6`, pair the existing CORP Brier decomposition ($\text{Brier} = \text{MCB} - \text{DSC} + \text{UNC}$) with the **signed three-way residual vector** $\mathbf{e}_i = (y_{\text{主}} - p_{\text{主}},\, y_{\text{平}} - p_{\text{平}},\, y_{\text{客}} - p_{\text{客}})$ so directional over-/under-estimation is preserved alongside squared error.
     - Under `步骤 4b / 4c`, add the mandatory **Residual Orthogonality & Two-Level Classification Gate** mapping each deviation to `[Noise 随机异常]` (attributable to `UNC` in-match variance with `F1/F2` untriggered and aligned `market_vector`; zero rule edits) or `[Gap 框架短板]` split into `Gap-1 (特征维度缺失)` (`DSC` deficit / unmodeled `market_vector` signal), `Gap-2 (样本分组错配)` (`MCB` error across `regime.league_tier` or `ah_tier_and_refund`), and `Gap-3 (逻辑适用越界)` (unrecorded boundary on a matched `stable` playbook). Note explicitly that `delta_p_pin` is diagnostic only and never overrides actual match settlement (`AGENTS.md` §5.1.11).
     - Under `步骤 4d & 4.6`, align the lifecycle state machine with OKF v0.2: single-match `Gap` increments recurrence `r/3` in `wiki/index.md` §四 without touching `stable` playbooks; at `r >= 3`, `Gap-2`/`Gap-3` append a structured `not: [{term, why, instead}]` item to the target playbook while `Gap-1` opens/advances a `status: draft` hypothesis (`stale_after = +21d`, 5-match out-of-sample test -> `status: stable` at $\ge 70\%$ support or `deprecated` on failure/expiry), logging every state transition in `wiki/log.md`.
  2. In `skills/post-review/references/02-报告与记忆.md`, add `📐 有向残差与归因标签` (`e_主 / e_平 / e_客` + `[Noise | Gap-1 | Gap-2 | Gap-3]`) to the `❌ 未中` per-match review block in §2 and add `有向残差(e主/e平/e客)` + `残差归因标签` columns to the `### 样本数据` archive table in `journal.md` (§3, not the top 7-column user table).
  3. In `skills/post-review/references/04-累计战绩与复盘总表.md`, add `### 1.4 残差归因累计分布（自 card_version: 3 启用日起计，仅记全局计数，禁写具体场次）` with four zero-initialized rows (`Noise 随机异常`, `Gap-1 特征维度缺失`, `Gap-2 样本分组错配`, `Gap-3 逻辑适用越界`) so cumulative residual proportions are tracked without violating H2.
  4. In `skills/post-review/SKILL.md`, add concise pointers to signed-residual/`Noise vs Gap-1/2/3` classification and OKF `draft/stable/deprecated` + `stale_after` transitions in §0/§1/§2 while keeping total lines $\le 95$ (cap 160).
- **Patterns to follow:** Existing `GATE_FOR` / `RETURN_TO` structure in `skills/post-review/references/01-论文与庄家复盘.md` and `02-报告与记忆.md`; match-ID-free cumulative ledger rule in `04-累计战绩与复盘总表.md` line 6.
- **Test scenarios:**
  - **Happy path (residual taxonomy):** Covers AE1, AE2. `01-论文与庄家复盘.md` defines the signed residual vector `y_主 - p_主` (or equivalent notation) alongside `Noise`, `Gap-1`, `Gap-2`, `Gap-3`, and the `>= 3` recurrence anti-overfitting gate.
  - **Happy path (OKF lifecycle state machine):** Covers AE3. `01-论文与庄家复盘.md` and `wiki/index.md` §四 specify `status: draft | stable | deprecated`, `stale_after` (+21 days), structured `not:` boundary updates, and 5-match ($\ge 70\%$) out-of-sample graduation.
  - **Error/boundary path (H2 & 7-column preservation):** `04-累计战绩与复盘总表.md` contains zero match IDs or team names, `02-报告与记忆.md` keeps the single top 7-column user report table without inventing a second user-facing summary table, and `post-review/SKILL.md` stays $\le 160$ lines.
- **Verification:** `post-review` router and references form a closed loop with `card_version: 3` and `wiki/` OKF v0.2 fields while preserving all H2/H3 constraints.

### U4. Lock Contracts in `test_downstream_contract.py` and Run Repo Verification Suite

- **Goal:** Update and extend `skills/match-scraper/tests/test_downstream_contract.py` so automated tests enforce OKF v0.2 lifecycle conformance, structured `not:` schemas, `card_version: 3` residual coordinates, and `post-review` `Noise / Gap-1..3` taxonomy, then pass the full test suite and `skill-validator`.
- **Requirements:** R7, R8, R9, R10 (inherits `KD1`, `KD2`, `KD3`, `KTD1`–`KTD5`)
- **Dependencies:** U1, U2, U3
- **Files:**
  - Modify: `skills/match-scraper/tests/test_downstream_contract.py`
- **Approach:**
  1. Update `test_wiki_okf_v02_conformance` in `skills/match-scraper/tests/test_downstream_contract.py`:
     - Replace `status: published` assertions on `cp_files` (15 files) and `raw_files` (21 files) with `status` validation against the official OKF v0.2 enum `{"draft", "stable", "deprecated"}` (asserting all current 36 files are `status: stable` and `status: published` is absent across `wiki/`).
     - Assert every concept and playbook frontmatter contains a structured `not:` block with at least one `- term:` / `why:` / `instead:` triplet (rejecting bare single-line strings).
     - Assert `wiki/index.md` §四 contains `stale_after` ISO dates (`YYYY-MM-DD`) and `draft` lifecycle tracking while §三 retains 8 routing rows and §五 retains 19 calibrated paper links.
  2. Add `test_residual_contract_card_and_post_review_taxonomy` in `DownstreamContractTest`:
     - Assert `03-裁决与交接.md` is the unique canonical owner of `card_version: 3`, `ah_tier_and_refund`, and `tension_scalars` (`delta_p_pin`, `revert_ratio`, `ah_euro_gap`), and no longer carries the dead `poisson:\n    status: "未算"` block inside `announce.memory_summary`.
     - Assert `recommendation/SKILL.md` requires `regime` and `market_vector` sealing under `## 深度分析` before `## 推荐`.
     - Assert `post-review/references/01-论文与庄家复盘.md` defines `Noise`, `Gap-1`, `Gap-2`, `Gap-3`, and `not:` boundary evolution with the 3-match recurrence anti-overfitting gate, and `04-累计战绩与复盘总表.md` includes §1.4 residual counters with zero match IDs.
- **Execution note:** Update/write the contract assertions in `test_downstream_contract.py` and run both `unittest` and `skill-validator` to confirm zero regressions across all 4 skills.
- **Patterns to follow:** Stdlib-only `unittest.TestCase` + regex/path assertions in `skills/match-scraper/tests/test_downstream_contract.py`.
- **Test scenarios:**
  - **Happy path:** Full `unittest` discovery suite (`test_downstream_contract.py` plus all sibling scraper/verifier tests) passes with 0 failures.
  - **Failure path (regression catch):** Reintroducing `status: published`, reverting a playbook `not:` block to a flat string, dropping `regime:`/`market_vector:` from `03-裁决与交接.md`, or exceeding `ROUTER_CAPS` causes `DownstreamContractTest` to fail deterministically.
  - **Integration (skill validator):** `skill-validator` passes all 4 skills (`match-scraper`, `deep-analysis`, `recommendation`, `post-review`) with 0 structure, link, or content errors.
- **Verification:** All unit tests and `skill-validator` checks pass cleanly, and `git status` shows no untracked temporary files or historical `data/` mutations.

---

## System-Wide Impact

- **Interaction graph:** `deep-analysis` (`03-裁决与交接.md`) produces `announce.memory_summary` (`card_version: 3`) $\rightarrow$ `recommendation` (`SKILL.md`) seals `## 深度分析` into `data/{销售日}/journal.md` and emits `## 推荐` $\rightarrow$ `post-review` (`01`, `02`, `04`) audits `## 深度分析` against `ScoreRecord`, writes `## 赛后复盘`, and updates `wiki/index.md` / `wiki/playbooks/*.md` / `wiki/log.md` $\rightarrow$ next day's `deep-analysis` reads updated `wiki/` `status` and `not:` exclusions.
- **Data & historical compatibility:** Existing historical `data/YYYY-MM-DD/journal.md` files remain untouched read-only records; `post-review` handles pre-v3 cards gracefully without fabricating missing `regime`/`market_vector` fields, while all future runs from implementation onward seal `card_version: 3`.
- **EvoOntology & Graphify isolation:** `.evoontology/` JSON files and `sports-math` Python servers are untouched, preserving the Eye & Camera Invariant (`AGENTS.md` §4.2).

## Risks & Dependencies

| Risk | Impact | Mitigation |
|---|---|---|
| `recommendation/SKILL.md` is currently at 189/200 lines (`ROUTER_CAPS`) | Adding verbose `card_version: 3` checks would breach the 200-line router cap and fail `test_skill_routers_stay_thin` | Keep field-level definitions exclusively in `03-裁决与交接.md` (`KTD2`) and add a compact single-clause envelope check in `recommendation/SKILL.md` |
| Bulk frontmatter update on 19 `.calibrated.md` paper files could accidentally touch calibrated OCR text | Corrupts `source_location` page quotes used by Graphify and `post-review` | Restrict edits on `wiki/raw/papers/*.md` strictly to `status: published` -> `status: stable` in the top YAML block and verify zero body line diffs |
| Overfitting `not:` exclusions from small samples | Turns `not:` into disguised one-strike vetoes (`AGENTS.md` H2) | Enforce the `r >= 3` independent-match recurrence gate (`R6`, `KTD5`) and ban team names, match IDs, and isolated single-match odds literals inside `wiki/` |

---

## Verification Contract

Every gate below was measured against the current pre-change repository so each new contract predicate fails before implementation and passes only when the units complete:

| Gate | Command / Check | Pre-Change Baseline (Measured) | Post-Change Pass Target | Covers |
|---|---|---|---|---|
| **G1. OKF `status` migration** | `py -3.13 -c "from pathlib import Path; w=Path('skills/deep-analysis/wiki'); files=list((w/'concepts').glob('*.md'))+list((w/'playbooks').glob('*.md'))+list((w/'raw/papers').glob('*.md')); print('published=', sum('status: published' in p.read_text('utf-8') for p in files), 'stable=', sum('status: stable' in p.read_text('utf-8') for p in files))"` | `published= 36 stable= 0` (fails target) | `published= 0 stable= 36` | U2, R7 |
| **G2. Structured OKF `not:` lists** | `py -3.13 -c "from pathlib import Path; import re; w=Path('skills/deep-analysis/wiki'); files=list((w/'concepts').glob('*.md'))+list((w/'playbooks').glob('*.md')); print(sum(bool(re.search(r'\nnot:\s*\n\s*-\s+term:.+\n\s+why:.+\n\s+instead:', p.read_text('utf-8'))) for p in files))"` | `0` of 15 files (fails target) | `15` of 15 files | U2, R8 |
| **G3. `card_version: 3` & Poisson cleanup** | `py -3.13 -c "from pathlib import Path; t=Path('skills/deep-analysis/references/03-裁决与交接.md').read_text('utf-8'); print('v3=', 'card_version: 3' in t, 'regime=', 'ah_tier_and_refund:' in t, 'vec=', 'ah_euro_gap:' in t, 'dead_poisson=', '  poisson:\n    status: \"未算\"' in t)"` | `v3= False regime= False vec= False dead_poisson= True` (fails target) | `v3= True regime= True vec= True dead_poisson= False` | U1, R1–R3 |
| **G4. Residual taxonomy in `post-review`** | `py -3.13 -c "from pathlib import Path; t=Path('skills/post-review/references/01-论文与庄家复盘.md').read_text('utf-8'); print(all(k in t for k in ('Noise', 'Gap-1', 'Gap-2', 'Gap-3', 'Mincer-Zarnowitz')))"` | `False` (fails target) | `True` | U3, R4–R6 |
| **G5. Full contract test suite** | `py -3.13 -m unittest discover -s skills/match-scraper/tests -p "test_*.py" -v` | 76 tests pass (without new U4 assertions) | $\ge 77$ tests pass (`OK`, 0 failures) including new OKF lifecycle & residual contract assertions | U4, R10 |
| **G6. Skill validator & router caps** | `skill-validator check skills --allow-dirs=tests,wiki --exclude-token-paths=wiki/raw,tests --only=structure,links,content` | 4/4 skills pass | 4/4 skills pass (`0 errors`) and all `ROUTER_CAPS` respected | U1–U4 |

---

## Definition of Done

- [x] **U1 complete:** `skills/deep-analysis/references/03-裁决与交接.md`, `skills/deep-analysis/SKILL.md`, and `skills/recommendation/SKILL.md` define and enforce `card_version: 3` (`regime`, `market_vector` tension scalars, `status: stable` + `not:` check on `wiki_hits`, quantitative `falsifiers`) with dead `mechanism.poisson` YAML removed and router line caps intact.
- [x] **U2 complete:** All 36 frontmatter-bearing files in `skills/deep-analysis/wiki/` use `status: stable`, all 15 concept/playbook files carry structured `not: [{term, why, instead}]` exclusions, `wiki/index.md` §四 tracks `draft` hypotheses with `Gap-1/2/3`, recurrence `r/3`, and ISO `stale_after`, and `wiki/log.md` records the `2026-11-08` migration.
- [x] **U3 complete:** `skills/post-review/` (`SKILL.md`, `01`, `02`, `04`) specifies signed residual vector $\mathbf{e}_i = \mathbf{y}_i - \mathbf{p}_i$, CORP Brier pairing, `Noise vs Gap-1/2/3` Mincer-Zarnowitz attribution, and the `r >= 3` / `n = 5` / `stale_after` OKF lifecycle rules without polluting `04` with match IDs or adding a second user-facing table.
- [x] **U4 complete:** `skills/match-scraper/tests/test_downstream_contract.py` pins all new invariants; Gates **G1–G6** all pass with real command output; no temporary/abandoned files or unauthorized `data/` historical edits exist in `git status`.

