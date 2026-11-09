---
title: OKF v0.2 Atomic Concept Decomposition & 19-Paper Full-Fidelity Ingestion - Plan
type: docs
date: 2026-11-08
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: knowledge-work
---

# OKF v0.2 Atomic Concept Decomposition & 19-Paper Full-Fidelity Ingestion - Plan

## Goal Capsule

- **Objective:** `skills/deep-analysis/wiki/` contains 100% of the theoretical philosophy, mathematical theorems, empirical data tables (all 1,639 table rows across 19 papers), structured figure transcriptions, and falsification boundaries of the 19 actuarial papers inside a pure OKF v0.2 two-directory bundle (`concepts/` + `playbooks/`), so `deep-analysis` and `post-review` activate complete academic ground truth on every match without relying on a `raw/` or `references/` directory.
- **Means:** Use the dual-engine PDF verification pipeline (`odl-pdf` / `opendataloader-pdf` `--format json,markdown --table-method cluster` + `ky-markdown-rebuilder` page-aligned visual/table audit) against the 19 external source PDFs and 536-page `.calibrated.md` ground-truth transcripts to expand `concepts/` from 5 summary cards into 12 atomic `type: Concept` cards (`concepts/01..12.md`) and enrich all 11 `playbooks/01..11.md` cards, wired into `wiki/index.md`, downstream skills, contract tests, and the Graphify knowledge graph (KD1, KD2, KD3, KTD1, KTD2, KTD3).
- **Authority hierarchy:** Product Contract `R*` governs bundle behavior and content completeness; Planning Contract `KTD*` governs extraction tooling, file taxonomy, and schema invariants; Implementation Units `U*` sequence the work without overriding `R*` or `KTD*`.
- **Execution profile:** `knowledge-work` with contract-test enforcement (`skills/match-scraper/tests/test_downstream_contract.py`) and Graphify incremental semantic sync (`graphify-out/graph.json`).
- **Stop conditions:** Stop if any of the 19 papers lacks a dedicated atomic concept owner, if any paper theorem/table/figure is truncated into a one-line slogan, if any file is created under `skills/deep-analysis/wiki/raw/` or `skills/deep-analysis/wiki/references/`, if any specific team name or 7-digit `matchId` enters `wiki/` (`AGENTS.md` H2), or if `test_downstream_contract.py` fails.
- **Who finishes:** `ce-work` executes U1 through U8 sequentially, verifies all falsifiable gates, and hands off for `ce-doc-review` or user acceptance without running `git commit` or `git push`.

---

## Product Contract

### Summary

Expand `skills/deep-analysis/wiki/` from a 1,301-line compressed summary (4.5% of the 29,150-line / 536-page 19-paper corpus) into a full-fidelity OKF v0.2 knowledge bundle using only `concepts/01..12.md` and `playbooks/01..11.md`. Extract and cross-verify every theorem, LaTeX equation, empirical regression/calibration table, and statistical figure from the 19 academic papers via `opendataloader-pdf` (`odl-pdf`) and `ky-markdown-rebuilder`, and wire all 12 atomic concepts and 11 playbooks into `wiki/index.md` routing, `deep-analysis`, `post-review`, downstream contract tests, and `graphify-out/`.

### Problem Frame

The 19 academic papers backing the actuarial football engine span 536 PDF pages, 29,150 total lines (18,379 non-empty lines), and 1,639 Markdown table lines, plus dozens of statistical figures (CORP reliability diagrams, state-space abnormal odds decomposition plots, non-homogeneous goal intensity curves, e-process wealth trajectories, and bookmaker bet-share histograms). However, the current 16 cards in `skills/deep-analysis/wiki/` (`concepts/01..05.md` at 558 lines + `playbooks/01..11.md` at 743 lines) total only 1,301 lines (91,732 characters) and 50 table rows. Over 93% of the corpus—including multi-panel empirical tables, parameter estimates, proof assumptions, figure inflection coordinates, and negative results—was compressed away when `wiki/raw/` was removed.

Adding a secondary `wiki/references/papers/` directory would create a cold-storage tier that agents rarely load during live 10-step match deduction. Conversely, stuffing 19 papers into only 5 concept cards would turn each card into an unfocused multi-topic monolith, violating the Google OKF v0.2 principle that one concept file represents one atomic unit of knowledge (`GoogleCloudPlatform/open-knowledge-format` `web_ingestion_instruction.md`: *"A bundle with zero references/ docs is fine"*). Decomposing `concepts/` into 12 atomic `type: Concept` cards while preserving the existing `01..05` filenames for backward compatibility and deeply enriching `playbooks/01..11.md` ensures 100% paper knowledge retention and 100% live pipeline activation.

### Key Decisions

- **KD1. Keep a pure two-directory OKF v0.2 layout (`concepts/` + `playbooks/`) and decompose `concepts/` into 12 atomic concept cards** `(session-settled: user-approved — chosen over creating wiki/references/papers/ or stuffing 19 papers into 5 giant concept cards: eliminates cold-storage reference rot and honors OKF's one-concept-per-file atomicity)`. Governs R1, R2, R5.
- **KD2. Exclude `wiki/raw/` and binary `.pdf`/`.png` files from the repository bundle** `(session-settled: user-directed — chosen over keeping skills/deep-analysis/wiki/raw/: aligns with Google OKF v0.2 directory rules while consuming the external desktop backup for extraction)`. Governs R1, R4.
- **KD3. Drive extraction and verification with `opendataloader-pdf` (`odl-pdf`) plus `ky-markdown-rebuilder` page-aligned visual/table transcription** `(session-settled: user-directed — chosen over LLM memory summarization or single-pass text scraping: guarantees zero dropped equations, borderless tables, or figure insights across all 536 pages)`. Governs R3, R4, R6.

### Requirements

**OKF v0.2 Bundle Architecture & Atomic Concept Decomposition**

- R1. `skills/deep-analysis/wiki/` must contain only `index.md`, `log.md`, `concepts/01..12.md` (12 files), and `playbooks/01..11.md` (11 files), with zero `raw/` or `references/` subdirectories and zero binary `.pdf` or `.png` files.
- R2. Existing concept card filenames `concepts/01-de-vigging-and-oo-epc.md` through `concepts/05-forecast-evaluation-and-bias-audit.md` must remain intact at their exact repo-relative paths so all existing SOP and EvoOntology pointers stay valid, while 7 new atomic concept cards (`concepts/06..12.md`) split out overloaded multi-paper topics so every one of the 19 papers has a primary atomic concept owner:
  - `concepts/01-de-vigging-and-oo-epc.md`: Goto (2026 `2604.17194`) OO-EPC & FL-GLM de-vigging mathematics, 90,000-match log-loss/Brier comparison tables (Table 1–4), power/Shin/proportional bias proofs, 4 market-maker factions, and 3 cross-faction collusion operators.
  - `concepts/02-odds-timeseries-dynamics.md`: Winkelmann et al. (2026 `2605.30209`) state-space log-odds decomposition ($y_{it} = \mu_i + \beta_i f_t + e_{it}$, Kalman filter/smoother parameters, Table 1–3, abnormal shock figures) and Bundesliga high-frequency 1Hz pre-goal odds dynamics (`2502.04321`, Table 1–4, countdown regression models).
  - `concepts/03-asian-handicap-and-euro-mapping.md`: Constantinou (2022 `2103.11231`) 39,995-match Asian Handicap vs 1X2 market efficiency, quarter-goal split-stake expectation algebra, 7-tier conversion scale, Table 1–15 empirical Brier/RPS/ROI tables, and Hegarty & Whelan (2023 `MPRA 116925`) 300,000-match dual-market calibration, push-probability under-identification proof (3 equations in 4 unknowns, p. 18), and De-bubbling vs Liquidation discrimination (Table 1–10).
  - `concepts/04-handicap-tier-taxonomy.md`: Five-tier handicap taxonomy, true-line vs wrong-line (false shallow bait vs shallow high-water resistance) matrix, and cross-tier bookmaker risk exposure.
  - `concepts/05-forecast-evaluation-and-bias-audit.md`: Aiyer et al. (2023 `SSRN 4390596`) ex-ante vs ex-post outcome bias barrier (Table 5–7 effect sizes and decision-rationale coding), Wheatcroft (2019 `JQAS`) strictly proper scoring rules (Ignorance score locality proof vs multiclass Brier vs RPS insensitivity, Table 1–5), and the 19-paper master provenance matrix mapping all 19 `source_id` entries to `concepts/01..12.md` and `playbooks/01..11.md`.
  - `concepts/06-bookmaker-industrial-organization-and-bettor-biases.md`: Levitt (2004 `NBER w9422`) active position-taking vs market-clearing proof, minimax net-payout objective $\text{NetPayout}_i = V(O_i w_i - 1)$, public bet-share vs win-rate mismatch tables (Table I–VI) and Figure I–IV distributions, combined with Andrikogiannopoulou & Papakonstantinou (2011 `SSRN 1786559`) individual bettor panel evidence on hot-hand and gambler's fallacies (Table 2–6 LPM regressions and stake sizing).
  - `concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md`: Kaunitz, Zhong & Kreiner (2017 `1710.02824`) 32-bookmaker consensus aggregation across 479,440 matches, outlier mispricing threshold formulas, paper vs live execution slippage/account-limitation mechanics (Table 1–4 & equity curve figures), and Mandadapu et al. (2024 `2403.16282`) machine-learning feature synthesis vs inverse-odds baseline (Table I–V).
  - `concepts/08-dynamic-goal-processes-and-skellam-coupling.md`: Feng, Polson & Xu (2017 `1705.00791`) non-homogeneous time- and score-differential-dependent Poisson process $\lambda_i(t, \Delta S_t)$, 75–90 minute scoring acceleration curves, correct-score matrix inversion (Table 1–2 & Figure trajectories), and Egidi, Pauli & Torelli (2018 `1802.08848`) hierarchical Bayesian double-Poisson convex prior combination and Skellam goal-difference distribution $P(D=k)$ (Equations 3.1–5.1, Table 1–3, posterior predictive checks).
  - `concepts/09-bayesian-time-weighted-lineup-dynamics.md`: Macri (2025 `2508.05891`) discrete-time Bayesian dynamic Poisson/Negative-Binomial/Skellam state evolution (Equations 1–11), continuous Spike-and-Slab variable selection priors, pre-kickoff lineup-confirmation exponential weighting, and MCMC convergence/predictive tables (Table 1–7).
  - `concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md`: Dimitriadis, Gneiting & Jordan (2021 `PNAS e2016191118`) Pool-Adjacent-Violators (PAV) isotonic regression calibration $\hat{\mathbf{p}}$, exact orthogonal decomposition $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$, consistency/asymptotic bands vs ad-hoc binning failure figures, and Table 1–2 empirical decompositions.
  - `concepts/11-conditional-predictive-ability-and-e-processes.md`: Giacomini & White (2006 `Econometrica`) finite-rolling-window ($m < \infty$) conditional predictive ability Wald test $T_m$, Theorems 1–4 (Equations 1–14), and Table I–V Monte Carlo/empirical power tables, paired with Choe & Ramdas (2023 `2110.00115`) game-theoretic supermartingales, empirical-Bernstein confidence sequences (Theorems 1–3, Equations 13–26), and anytime-valid e-process tables/wealth curves (Table 1–6) under optional stopping.
  - `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md`: Hewamalage, Ackermann & Bergmeir (2023 `2203.10716`) taxonomy of forecast evaluation pitfalls (look-ahead data leakage, post-hoc cherry-picking, scale/horizon mismatch, Equations 5–14, Table 1–9 error metric taxonomy) and Wilkens (2026 `JSA`) multi-season Bundesliga rolling out-of-sample validation proving parsimonious odds-anchored models outperform over-parameterized ML exceptions (Equations 1–8, Table 1–5/1–11).

**Dual-Engine PDF Extraction & Full-Fidelity Content Preservation**

- R3. Every paper's extraction must follow the `odl-pdf` skill verification workflow (`--help` check, batch conversion to scratch JSON + Markdown with `--table-method cluster --reading-order xycut`, and `verify-json.py` element audit) cross-checked against the 536-page page-aligned `.calibrated.md` transcripts and `.ky-md-work/<paper>/pages/page-NN.png` renders produced by `ky-markdown-rebuilder`.
- R4. Each of the 19 papers must have 100% of its core intellectual framework, philosophical premises, mathematical equations (in LaTeX `$$...$$` / `$...$`), empirical tables (rebuilt as valid GitHub-flavored Markdown pipe tables following `ky-markdown-rebuilder` locked multi-row header and merged-cell rules), figure transcriptions (structured Markdown tables + axis/curve/inflection-point quantitative notes per `visual-transcription-rules.md`), and scope limitations/negative results embedded into its owning `concepts/01..12.md` and applied in `playbooks/01..11.md`.
- R5. Every `playbooks/01..11.md` card must be enriched with:
  1. Explicit mathematical payout/threshold equations derived from its backing papers;
  2. Quantitative empirical benchmark tables or regime-stratified win/loss/push expectation tables;
  3. Cross-references to the newly decomposed `concepts/01..12.md` cards;
  4. Strict OKF v0.2 YAML frontmatter (`type: Playbook`, `status: stable`, `generated`, `verified`, `sources` with permanent academic URIs, `usage_window`, and structured `not:` exclusions) and `[^source_id]` per-claim footnotes with physical page numbers and verbatim English quotes.

**Pipeline Activation, Anti-Overfitting & SSOT Contract Enforcement**

- R6. `skills/deep-analysis/wiki/index.md` must list all 12 `concepts/01..12.md` in `§一、核心概念层`, map every micro-odds anomaly in `§三、盘赔微元特征快速路由表` to the relevant `concepts/01..12.md` and `playbooks/01..11.md`, and update `§五、19 篇顶刊学术原典消化融合总导航` so every concept card is actively reachable during `deep-analysis` Steps 1–10 and `post-review` Steps 1.5–4.6.
- R7. `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/01..03.md`, `skills/post-review/SKILL.md`, and `skills/post-review/references/01..03.md` must update their concept-range references (`concepts/01..12.md`), paper lookup tables (`post-review/references/01 §1`), and `wiki_scan.rows` count (if `index.md §三` row count changes) without duplicating tables or formulas owned by `wiki/` (`AGENTS.md` H3).
- R8. All `skills/deep-analysis/wiki/` files must obey `AGENTS.md` H2 (zero specific club/national team names, zero 7-digit `matchId` literals, zero single-match dead-ruler vetoes), enforced by `skills/match-scraper/tests/test_downstream_contract.py` and synchronized into `graphify-out/` via Graphify incremental update.

### Success Criteria

- SC1. Total line count across `skills/deep-analysis/wiki/concepts/01..12.md` and `skills/deep-analysis/wiki/playbooks/01..11.md` increases from 1,301 lines to $\ge 4,500$ lines of high-density actuarial content, Markdown table rows inside `concepts/` + `playbooks/` increase from 50 lines to $\ge 850$ lines (capturing every substantive empirical and calibration table across the 19 papers), and display equation blocks (`$$...$$`) increase from 3 to $\ge 65$.
- SC2. Every one of the 19 canonical paper `source_id` keys is declared in `sources:` frontmatter, cited via `[^source_id]` footnotes with physical PDF page numbers and verbatim English quotes, and mapped in `concepts/05-forecast-evaluation-and-bias-audit.md §四` and `wiki/index.md §五`.
- SC3. `ky-markdown-rebuilder`'s `fix_tables.py --check` (or equivalent pipe-table column-count parity check) and `test_downstream_contract.py` pass with 0 errors across all 25 markdown files in `skills/deep-analysis/wiki/`.
- SC4. `graphify-out/graph.json` is incrementally updated (`gemini-4-argon-medium` semantic extraction on all modified/created files) with 0 `wiki/raw` nodes and full connectivity across `concepts/01..12.md` and `playbooks/01..11.md`.

### Scope Boundaries

- **In scope:** Extracting and cross-checking the 19 papers via `odl-pdf` and `ky-markdown-rebuilder`, authoring `concepts/01..12.md` and enriching `playbooks/01..11.md`, updating `wiki/index.md` and `wiki/log.md`, updating concept pointers in `deep-analysis` and `post-review`, extending `test_downstream_contract.py`, and running incremental Graphify update.
- **Out of scope (Non-goals):**
  - Creating `skills/deep-analysis/wiki/references/` or restoring `skills/deep-analysis/wiki/raw/` (rejected by KD1 and KD2).
  - Committing binary `.pdf` or `.png` page renders into `skills/deep-analysis/wiki/`.
  - Modifying `.evoontology/` schema versions or re-enabling user-disabled daily cron jobs (`10:30`, `17:00`, `21:00`).
  - Running `git commit` or `git push` without an explicit `"提交git"` command (`AGENTS.md` §4.4).

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Batch `opendataloader-pdf` (`odl-pdf`) JSON+Markdown extraction into scratch storage paired with `ky-markdown-rebuilder` 536-page `.calibrated.md` and `.ky-md-work/` page renders** `(session-settled: user-directed — chosen over single-tool text extraction: combines ODL's XY-Cut++ reading order and cluster borderless-table detection with ky-markdown-rebuilder's visual page verification)`. Run `python.exe -m opendataloader_pdf` once in batch mode (avoiding per-file JVM startup overhead) on the 19 PDFs in the external backup directory with `-f json,markdown --table-method cluster --reading-order xycut -q` into `$TMPDIR/odl_papers`, verify element counts with `odl-pdf/scripts/verify-json.py`, and cross-check every table, formula, and figure against the 536-page `.calibrated.md` transcripts and `.ky-md-work/<paper>/pages/page-NN.png` renders. Governs R3, R4.
- KTD2. **Backward-compatible 12-card `concepts/01..12.md` numbering (`01..05` preserved in-place + `06..12` added)** `(session-settled: user-approved — chosen over renumbering concepts/01..05: prevents breaking existing SSOT pointers in deep-analysis/references/01..03.md, recommendation/SKILL.md, and .evoontology/versions/ontology_v4/constraints.json)`. Keep `01` (OO-EPC & Faction Collusion), `02` (Timeseries & State-Space Dynamics), `03` (AH-1X2 Mapping & Dual-Market Efficiency), `04` (Handicap Tier Taxonomy), and `05` (Outcome Bias, Proper Scoring & 19-Paper Master Matrix) at their current filenames, while splitting out specialized multi-paper depth into `06` through `12`. Governs R2, R6, R7.
- KTD3. **Structured Markdown transcription of paper figures and multi-row tables per `ky-markdown-rebuilder/references/visual-transcription-rules.md`**. Because OKF v0.2 concept and playbook cards are pure Markdown ingested directly into LLM context (and `markdown-rendering.md` forbids inline HTML), transcribe every paper figure (reliability curves, bet-share histograms, Kalman state trajectories, goal arrival intensity curves, e-process wealth curves) into: (a) a structured Markdown table of key coordinate/quantile values, (b) explicit axis definitions and curve regimes, and (c) the actuarial rule proved by the visual pattern. Multi-row table headers follow `visual-transcription-rules.md` locked rules (repeat horizontal spans across columns; leave vertical continuation cells empty; place sub-headers in the first body row without `<br>`). Governs R4, R5, SC1, SC3.
- KTD4. **Strict per-card minimum depth and structural schema contract enforced by `test_downstream_contract.py`**. Each `concepts/01..12.md` card must contain six standardized H2 sections (`## 一、核心理念与做市商精算机理`, `## 二、数学模型、定理与核心公式推导`, `## 三、实证数据表与图表视觉规律转写（Tables & Figures）`, `## 四、十步推演与赛后复盘执行落点`, `## 五、方法论适用边界与反证警戒线 (Falsifiers & Limitations)`, `## 六、学术原典脚注与物理页码原句锚点`), at least 220 lines per concept card, and at least 110 lines per playbook card (`playbooks/01..11.md`), guarded by automated assertions in `skills/match-scraper/tests/test_downstream_contract.py`. Governs R4, R5, R8, SC1, SC3.

### High-Level Technical Design

```mermaid
flowchart TB
  subgraph Sources["External 19-Paper Corpus (536 Pages)"]
    PDF["Desktop Backup: 19 PDFs"]
    CAL["Git HEAD / Desktop: 19 .calibrated.md (29,150 lines)"]
    PNG[".ky-md-work/*/pages/page-NN.png (536 renders)"]
  end

  subgraph DualEngine["Dual-Engine Extraction & Audit (U1)"]
    ODL["opendataloader-pdf (odl-pdf)\n-f json,markdown --table-method cluster"]
    VJSON["odl-pdf/scripts/verify-json.py\nElement & Table Count Audit"]
    KY["ky-markdown-rebuilder\nvisual-transcription-rules.md & fix_tables.py"]
  end

  subgraph OKFBundle["OKF v0.2 Bundle: skills/deep-analysis/wiki/ (U2–U6)"]
    IDX["wiki/index.md (okf_version: 0.2) + wiki/log.md"]
    C01_05["concepts/01..05.md (In-Place Deep Expansion)"]
    C06_12["concepts/06..12.md (7 New Atomic Concept Cards)"]
    PB01_11["playbooks/01..11.md (11 Enriched Playbook Cards)"]
  end

  subgraph Downstream["Downstream Wiring & Verification (U7–U8)"]
    SOP["deep-analysis & post-review\nSKILL.md + references/01..03.md"]
    TEST["skills/match-scraper/tests/test_downstream_contract.py"]
    GRAPH["graphify-out/graph.json\nIncremental Semantic Sync (gemini-4-argon-medium)"]
  end

  PDF --> ODL --> VJSON
  CAL --> KY
  PNG --> KY
  VJSON --> C01_05 & C06_12 & PB01_11
  KY --> C01_05 & C06_12 & PB01_11
  C01_05 & C06_12 & PB01_11 --> IDX
  IDX --> SOP --> TEST --> GRAPH
```

#### 19-Paper to 12 Atomic Concept Cards & 11 Playbooks Allocation Matrix

| Paper `#` | Canonical `source_id` | Paper File Stem (Pages / Non-Empty Lines / Table Lines) | Primary Atomic Concept Owner | Secondary Concept / Playbook Consumers | Key Formulas, Tables & Figures to Transcribe in Full |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `goto_2026_oo_epc` | `2604.17194_Forecast_Sports_Outcomes_under_EMH_Odds_Only_Models` (13p / 771L / 30T) | `concepts/01-de-vigging-and-oo-epc.md` | `pb/05`, `pb/09` | Equations (1)–(14): OO-EPC convex constraint $(q_i-\pi_i)/\sqrt{1-\pi_i}=c$, FL-GLM logit calibration, Power/Shin/Proportional comparison; Table 1–4 (90,062-match Log-Loss & Brier across leagues); Figure 1–2 FLB calibration curves |
| 2 | `winkelmann_2026_anomaly` | `2605.30209_识别异常赔率波动与市场动态` (27p / 426L / 25T) | `concepts/02-odds-timeseries-dynamics.md` | `pb/01`, `pb/08`, `pb/11` | State-space equations: $y_{it} = \mu_i + \beta_i f_t + e_{it}$, random walk $f_t = f_{t-1} + \eta_t$, AR(1) idiosyncratic shock $e_{it} = \phi_i e_{i,t-1} + \varepsilon_{it}$; Table 1–3 Serie B summary & parameter estimates; Figures of common factor vs bookmaker-specific head-fake shocks |
| 3 | `bundesliga_2025_odds_info` | `2025_德甲赔率能否预感进球_arXiv_v1` (26p / 929L / 161T) | `concepts/02-odds-timeseries-dynamics.md` | `pb/08` | 1Hz high-frequency odds change regression before first goal; Table 1 summary stats, Table 2–4 countdown minute regressions ($t-5$ to $t-1$ min) showing absence of pre-goal insider anticipation in live 1Hz stream vs pre-match last-6h information consolidation |
| 4 | `constantinou_2022_ah_1x2` | `2022_Constantinou_亚洲让球与胜平负市场效率_arXiv_v2` (30p / 1315L / 325T) | `concepts/03-asian-handicap-and-euro-mapping.md` | `concepts/04`, `pb/03`, `pb/05`, `pb/10` | Quarter-goal split-stake payoff equations; Table 1–3 AH settlement & 0.25/0.75 split rules; Table 4–7 14-league 39,995-match 1X2 RPS vs AH Brier & bookmaker margin comparison; Table 8–15 arbitrage & Bayesian Network ROI tables + LOOCV temporal boundary caveat |
| 5 | `hegarty_whelan_2023` | `2023_Hegarty_Whelan_足球赔率预测_双市场_MPRA工作论文` (31p / 631L / 89T) | `concepts/03-asian-handicap-and-euro-mapping.md` | `pb/03`, `pb/07`, `pb/10`, `pb/11` | 3-equation 4-unknown AH push under-identification proof (p. 18); Opening vs closing line efficiency regression; Table 1–3 1X2 loss rates, Table 6 AH handicap-type calibration, Table 7–10 dual-market divergence & De-bubbling vs Liquidation |
| 6 | `levitt_2004_bookmaker` | `2004_Levitt_NBER_w9422` (42p / 1005L / 77T) | `concepts/06-bookmaker-industrial-organization-and-bettor-biases.md` | `concepts/01`, `concepts/04`, `pb/02`, `pb/05`, `pb/07`, `pb/11` | Bookmaker profit equation under unbalanced volume; Table I–VI (bettor volume skew on road favorites vs home underdogs, bookmaker gross profit margins); Figure I–IV bet-share histograms showing public clustering ($\ge 65\%$) and contrarian pricing |
| 7 | `andrikogiannopoulou_2011_bias` | `2011_Andrikogiannopoulou_博彩市场效率与行为偏差_工作论文` (33p / 1085L / 139T) | `concepts/06-bookmaker-industrial-organization-and-bettor-biases.md` | `concepts/02`, `concepts/05`, `pb/02`, `pb/07` | Individual bettor panel LPM regressions; Table 2 odds distribution, Table 3 bettor stake/frequency characteristics, Table 4 objective vs implied probability deciles (longshot draw overestimation), Table 6–8 hot-hand & gambler's fallacy coefficients |
| 8 | `kaunitz_2017_mispricing` | `2017_Kaunitz_用庄家赔率寻找足球错价_arXiv_v2` (30p / 504L / 34T) | `concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md` | `concepts/01`, `concepts/03`, `pb/10` | Consensus probability $\bar{p}_i$ vs maximum outlier odds $O_i^{\max}$ excess return threshold $\alpha$; Table 1–4 (479,440-match historical backtest vs live paper-trading vs real-money execution & bookmaker account limiting); Figure 1–6 cumulative return & closing-line convergence |
| 9 | `mandadapu_2024_ml_odds` | `2403.16282_足球博彩演进_机器学习预测与庄家赔率估算` (10p / 425L / 67T) | `concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md` | `concepts/01`, `pb/09` | Equation (1) inverse-odds & overround synthesis; Table I–V comparison of Random Forest, XGBoost, MLP, and Logistic Regression with and without bookmaker odds features |
| 10 | `feng_2017_goals` | `2017_Feng_英超赔率与动态进球分布_arXiv_v5` (24p / 734L / 25T) | `concepts/08-dynamic-goal-processes-and-skellam-coupling.md` | `concepts/04`, `pb/04`, `pb/06` | Non-homogeneous Poisson intensity $\lambda_H(t, \Delta S_t), \lambda_A(t, \Delta S_t)$, KL-divergence calibration from Betfair correct-score matrix; Table 1 correct-score odds matrix, Table 2 goal-difference implied vs Skellam distribution; Figure 1–6 time-varying scoring rate curves (75–90m surge) |
| 11 | `egidi_2018_bayesian_odds` | `1802.08848_结合历史数据与庄家赔率预测足球比分` (31p / 645L / 34T) | `concepts/08-dynamic-goal-processes-and-skellam-coupling.md` | `concepts/01`, `concepts/04`, `pb/06` | Hierarchical Bayesian double-Poisson model (Equations 3.1–3.8), log-odds prior elicitations $\log(\theta_{i1}/\theta_{i2})$, Skellam goal-difference marginal (Equations 4.1–5.1), Table 1–3 out-of-sample Brier/pseudo-$R^2$ across Serie A/Premier League |
| 12 | `macri_2025_dynamic` | `2025_Macri_足球贝叶斯加权动态模型_arXiv` (26p / 912L / 140T) | `concepts/09-bayesian-time-weighted-lineup-dynamics.md` | `concepts/02`, `concepts/04`, `pb/01`, `pb/04`, `pb/10` | Dynamic Poisson, Negative Binomial & Skellam state equations (1)–(7), continuous Spike-and-Slab shrinkage priors (8)–(11); Table 1–7 MCMC diagnostics, time-decay parameter $\omega$, and RPS/Brier comparison across European leagues |
| 13 | `aiyer_2023_outcome_bias` | `2023_Aiyer_结果偏见与决策评价` (16p / 716L / 18T) | `concepts/05-forecast-evaluation-and-bias-audit.md` | `post-review` Step 1.5 | Pre-registered experimental design separating decision quality from random outcome realization; Table 5 evaluator rating means/SDs, Table 6 qualitative rationale coding, Table 7 Cohen's $d$ / $\eta_p^2$ outcome-bias effect sizes and calibration-reward mitigation |
| 14 | `wheatcroft_2019_scoring` | `2019_Wheatcroft_足球概率预测评分` (29p / 926L / 29T) | `concepts/05-forecast-evaluation-and-bias-audit.md` | `post-review` Step 3.6 | Proper scoring rules definition, locality proof of Ignorance Score $\text{IGN}=-\log_2 p_y$, non-locality and insensitivity of RPS in 3-outcome football forecasts; Table 1–5 empirical comparisons on match datasets; Figures of score sensitivity under probability perturbations |
| 15 | `dimitriadis_2021_corp` | `2021_Dimitriadis_稳定可靠性图_CORP` (10p / 637L / 11T) | `concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md` | `concepts/05`, `pb/02`, `post-review` Step 3.6 & 4b | PAV non-parametric isotonic regression $\hat{p}_i$, exact CORP decomposition $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$, asymptotic distribution & bootstrap consistency bands; Table 1 proper scoring rule formulas, Table 2 empirical MCB/DSC/UNC breakdown; Figures 1–4 reliability diagrams |
| 16 | `giacomini_2006_cpa` | `2006_Giacomini_条件预测能力检验` (34p / 1491L / 187T) | `concepts/11-conditional-predictive-ability-and-e-processes.md` | `concepts/05`, `post-review` Step 4.6 | Conditional vs unconditional predictive ability under finite rolling estimation window $m < \infty$; Theorems 1–4 (Equations 1–8), two-step decision rule (Equations 9–12); Table I–V (27 sub-tables of size, power, and rolling window selection) |
| 17 | `choe_2023_eprocess` | `2023_Choe_序贯预测者比较_arXiv_v6` (61p / 2820L / 64T) | `concepts/11-conditional-predictive-ability-and-e-processes.md` | `concepts/05`, `post-review` Step 4.6 | Game-theoretic sequential testing via e-processes $E_t = \prod_{s=1}^t (1 + \lambda_s \hat{\Delta}_s)$ and time-uniform empirical-Bernstein confidence sequences (Theorems 1–3, Equations 13–26); Table 1–6 sequential game taxonomy & weather/sports empirical comparisons |
| 18 | `hewamalage_2023_pitfalls` | `2023_Hewamalage_预测评估陷阱与最佳实践` (45p / 1591L / 107T) | `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md` | `concepts/05`, `post-review` Step 4.6 | Data leakage taxonomy (look-ahead, global normalization, post-hoc cherry-picking), error metric mathematical properties (Equations 5–14); Table 1–9 complete evaluation metric matrix & time-series validation protocol |
| 19 | `wilkens_2026_rolling` | `2026_Wilkens_德甲预测与滚动验证` (18p / 816L / 77T) | `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md` | `concepts/05`, `post-review` Step 1.5 & 4.6 | Multi-season Bundesliga rolling out-of-sample evaluation (Equations 1–8); Table 1–5 (11 sub-panels) comparing multinomial logit, Poisson, random forest, neural nets, and bookmaker implied probabilities across accuracy, Brier, RPS, and betting ROI |

### Output Structure

```text
skills/
├── deep-analysis/
│   ├── SKILL.md                                                             (modified)
│   ├── references/
│   │   ├── OKF-SPEC-v0.2.md                                                 (existing)
│   │   ├── 01-看数与物理基准.md                                             (modified)
│   │   ├── 02-三盘定价.md                                                   (modified)
│   │   └── 03-裁决与交接.md                                                 (modified)
│   └── wiki/
│       ├── index.md                                                         (modified)
│       ├── log.md                                                           (modified)
│       ├── concepts/
│       │   ├── 01-de-vigging-and-oo-epc.md                                  (expanded in-place)
│       │   ├── 02-odds-timeseries-dynamics.md                               (expanded in-place)
│       │   ├── 03-asian-handicap-and-euro-mapping.md                        (expanded in-place)
│       │   ├── 04-handicap-tier-taxonomy.md                                 (expanded in-place)
│       │   ├── 05-forecast-evaluation-and-bias-audit.md                     (expanded in-place)
│       │   ├── 06-bookmaker-industrial-organization-and-bettor-biases.md    (new)
│       │   ├── 07-multi-bookmaker-consensus-and-mispricing-arbitrage.md     (new)
│       │   ├── 08-dynamic-goal-processes-and-skellam-coupling.md            (new)
│       │   ├── 09-bayesian-time-weighted-lineup-dynamics.md                 (new)
│       │   ├── 10-corp-isotonic-reliability-and-mcb-dsc-unc.md              (new)
│       │   ├── 11-conditional-predictive-ability-and-e-processes.md         (new)
│       │   └── 12-forecast-evaluation-pitfalls-and-rolling-validation.md    (new)
│       └── playbooks/
│           ├── 01-head-fake.md                                              (expanded in-place)
│           ├── 02-reverse-inducement.md                                     (expanded in-place)
│           ├── 03-price-over-handicap.md                                    (expanded in-place)
│           ├── 04-tiered-defense-mismatch.md                                (expanded in-place)
│           ├── 05-draw-compression-lock.md                                  (expanded in-place)
│           ├── 06-ou-handicap-divergence.md                                 (expanded in-place)
│           ├── 07-false-favorite-trap.md                                    (expanded in-place)
│           ├── 08-late-whipsaw-wash.md                                      (expanded in-place)
│           ├── 09-crushing-vig-suppression.md                               (expanded in-place)
│           ├── 10-multi-book-consensus-collapse.md                          (expanded in-place)
│           └── 11-deep-water-resistance.md                                  (expanded in-place)
├── post-review/
│   ├── SKILL.md                                                             (modified)
│   └── references/
│       ├── 01-论文与庄家复盘.md                                             (modified)
│       ├── 02-规则审计与提案.md                                             (modified)
│       └── 03-巡检与Evo环境.md                                              (modified)
└── match-scraper/
    └── tests/
        └── test_downstream_contract.py                                      (modified)
```

---

## Implementation Units

### U1. Batch PDF Extraction & Cross-Verification Dossier via `odl-pdf` and `ky-markdown-rebuilder`

- **Goal:** Run the `opendataloader-pdf` (`odl-pdf`) batch JSON+Markdown extraction on all 19 source PDFs in scratch space and cross-check every table, equation, and figure against the 536-page `ky-markdown-rebuilder` `.calibrated.md` transcripts and `.ky-md-work/` page renders before writing any wiki card.
- **Requirements:** R3, R4, KTD1, KTD3.
- **Dependencies:** None.
- **Files:**
  - `skills/deep-analysis/wiki/index.md` (read-only baseline check in U1)
- **Approach:**
  1. Follow the `odl-pdf` skill procedure: confirm flags via `python.exe -m opendataloader_pdf --help`, then execute one batch conversion of all 19 PDFs from the external desktop backup directory into `$TMPDIR/odl_papers` with `-f json,markdown --table-method cluster --reading-order xycut -q`.
  2. Run `odl-pdf/scripts/verify-json.py` across each generated `.json` file to verify page counts (total 536 pages), table element counts, caption nodes, and text-bearing elements.
  3. Reconcile the `odl-pdf` cluster-table output with the 19 `.calibrated.md` files (available in the external desktop backup and `git show HEAD:"skills/deep-analysis/wiki/raw/papers/<file>.calibrated.md"`) and `.ky-md-work/<paper>/pages/page-NN.png` renders to ensure zero garbled LaTeX tokens (such as `πWs in,m`) and zero broken multi-row tables.
  4. Do not write any temporary files inside the repository root (`AGENTS.md` §4.3); keep all extraction scratch outputs strictly under `$TMPDIR/odl_papers`.
- **Test scenarios:**
  - **Happy path:** All 19 PDFs produce non-empty `.json` and `.md` outputs in `$TMPDIR/odl_papers` totaling 536 pages, with `verify-json.py` reporting `has_text: True` on all 19 files.
  - **Edge case:** Borderless multi-panel academic tables (such as Giacomini & White Table I–V with 27 sub-panels and Constantinou Table 1–15 with 325 table lines) are cross-checked between `odl-pdf` `--table-method cluster` output and `.calibrated.md` so no columns or sub-headers are dropped.
  - **Error path:** If any formula or figure caption is incomplete in raw text extraction, inspect the corresponding `.ky-md-work/<paper>/pages/page-NN.png` image directly and transcribe it per `ky-markdown-rebuilder/references/visual-transcription-rules.md`.
- **Verification:** `$TMPDIR/odl_papers` contains 19 `.json` and 19 `.md` files totaling 536 pages, verified by `verify-json.py`, with zero untracked scratch files inside the repository working tree.

### U2. Expand & Author Bookmaker Pricing, De-Vigging & Arbitrage Concept Cards (`concepts/01`, `06`, `07`)

- **Goal:** Expand `concepts/01-de-vigging-and-oo-epc.md` in-place and author `concepts/06-bookmaker-industrial-organization-and-bettor-biases.md` and `concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md` with 100% of the philosophy, equations, empirical tables, and figure transcriptions from Goto (2026), Levitt (2004), Andrikogiannopoulou (2011), Kaunitz (2017), and Mandadapu (2024).
- **Requirements:** R1, R2, R4, KTD2, KTD3, KTD4.
- **Dependencies:** U1.
- **Files:**
  - `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md`
  - `skills/deep-analysis/wiki/concepts/06-bookmaker-industrial-organization-and-bettor-biases.md`
  - `skills/deep-analysis/wiki/concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md`
- **Approach:**
  1. In `concepts/01-de-vigging-and-oo-epc.md`, preserve all existing SSOT tokens required by `test_downstream_contract.py` (`尖锐标杆`, `商业散户零售`, `欧陆体系防守哨兵`, `交易所与共识池`, `【掩护出货算子】`, `【共振设防算子】`, `【内幕警报算子】`, `Underdog Upset Hedge`, `推演第 2 步（欧洲指数分析）`), and add Goto (2026 `2604.17194`) full mathematical derivations: Proportional, Power, Shin, Margin-Proportional-to-Odds, OO-EPC convex optimization $(q_i - \pi_i)/\sqrt{1-\pi_i} = c$, and Favorite-Longshot GLM (FL-GLM), plus full Markdown reconstructions of Table 1–4 (log-loss and Brier scores across 90,062 matches) and structured transcriptions of Figure 1–2 calibration curves.
  2. Create `concepts/06-bookmaker-industrial-organization-and-bettor-biases.md` covering Levitt (2004 `NBER w9422`, 42 pages) and Andrikogiannopoulou & Papakonstantinou (2011 `SSRN 1786559`, 33 pages): traditional market-maker vs active position-taker theory, net-payout minimization equations, full Markdown tables for Levitt Table I–VI and Figure I–IV bet-share distributions, and Andrikogiannopoulou Table 2–6 (odds distributions, bettor stake characteristics, objective vs implied win-rate deciles, and LPM regression coefficients for hot-hand and gambler's fallacies).
  3. Create `concepts/07-multi-bookmaker-consensus-and-mispricing-arbitrage.md` covering Kaunitz et al. (2017 `1710.02824`, 30 pages) and Mandadapu et al. (2024 `2403.16282`, 10 pages): multi-bookmaker consensus probability formulas, outlier threshold $\alpha$ selection, full Table 1–4 (479,440-match historical backtest, paper trading, real-money execution returns, and bookmaker account-limiting/slippage survival analysis), Figure 1–6 return trajectories, and Mandadapu Table I–V ML model comparisons proving standalone ML fails without bookmaker odds anchors.
- **Test scenarios:**
  - **Happy path:** Each of `concepts/01`, `06`, and `07` has $\ge 220$ lines, valid OKF v0.2 frontmatter (`type: Concept`, `status: stable`, `generated`, `verified`, `sources`, `usage_window`, `not`), all six H2 sections, and `[^source_id]` footnotes with physical page numbers.
  - **Edge case:** All existing `test_captain_sop_and_qrh_wiki_ssot_cohesion` assertions on `concepts/01-de-vigging-and-oo-epc.md` continue to pass without regression.
  - **Error path:** Zero specific team names or 7-digit `matchId` strings appear in any table or example (`AGENTS.md` H2).
- **Verification:** `concepts/01`, `06`, and `07` exist, each exceeds 220 lines, all pipe tables have aligned column counts, and `test_downstream_contract.py` passes on `concepts/01`.

### U3. Expand & Author Timeseries, Bayesian Lineup & Goal Process Concept Cards (`concepts/02`, `08`, `09`)

- **Goal:** Expand `concepts/02-odds-timeseries-dynamics.md` in-place and author `concepts/08-dynamic-goal-processes-and-skellam-coupling.md` and `concepts/09-bayesian-time-weighted-lineup-dynamics.md` with full mathematical equations, empirical tables, and figure transcriptions from Winkelmann (2026), Bundesliga 1Hz Study (2025), Feng (2017), Egidi (2018), and Macri (2025).
- **Requirements:** R1, R2, R4, KTD2, KTD3, KTD4.
- **Dependencies:** U1.
- **Files:**
  - `skills/deep-analysis/wiki/concepts/02-odds-timeseries-dynamics.md`
  - `skills/deep-analysis/wiki/concepts/08-dynamic-goal-processes-and-skellam-coupling.md`
  - `skills/deep-analysis/wiki/concepts/09-bayesian-time-weighted-lineup-dynamics.md`
- **Approach:**
  1. In `concepts/02-odds-timeseries-dynamics.md`, retain the 5 pre-match trading windows and $\Delta_{\text{surge}} / \Delta_{\text{revert}} / \text{Revert Ratio}$ definitions, and embed Winkelmann et al. (2026 `2605.30209`) state-space measurement and transition equations, Kalman filter anomaly detection statistics, Table 1–3 parameter estimates and summary statistics, and structured figure transcriptions of common market factor $f_t$ vs transient idiosyncratic shock $e_{it}$, plus the Bundesliga high-frequency study (`2502.04321`) Table 1–4 pre-goal countdown regressions and microstructure noise boundaries.
  2. Create `concepts/08-dynamic-goal-processes-and-skellam-coupling.md` internalizing Feng, Polson & Xu (2017 `1705.00791`) and Egidi, Pauli & Torelli (2018 `1802.08848`): non-homogeneous Poisson intensity $\lambda_i(t, \Delta S_t)$, red-card and score-state multiplier parameters, late-game (75–90m) exponential scoring surge figure transcriptions, Feng Table 1–2 (correct-score odds matrix and Skellam vs market implied goal-difference distribution), and Egidi Equations (3.1)–(5.1) (hierarchical Bayesian double-Poisson convex combination of historical data and bookmaker log-odds priors, Skellam marginal $P(D=k)$, and Table 1–3 out-of-sample Brier/pseudo-$R^2$ tables), while explicitly noting the project's `2026-10-29` standalone Poisson pause rule (using Skellam/Poisson strictly for cross-market Over/Under vs Asian Handicap support-set compatibility in Step 3 & Step 7, never for standalone score guessing).
  3. Create `concepts/09-bayesian-time-weighted-lineup-dynamics.md` internalizing Macri (2025 `2508.05891`): discrete-time dynamic Poisson, Negative Binomial, and Skellam state equations (Equations 1–7), continuous Spike-and-Slab shrinkage priors (Equations 8–11), time-decay weighting across pre-match lineup confirmation windows, and full Markdown reconstructions of Table 1–7 (MCMC diagnostics, posterior parameter tables, and league-by-league RPS/Brier evaluations).
- **Test scenarios:**
  - **Happy path:** `concepts/02`, `08`, and `09` each exceed 220 lines, include all LaTeX equations and Markdown tables from their 5 constituent papers, and validate under OKF v0.2 schema rules.
  - **Edge case:** `concepts/08` explicitly documents the `2026-10-29` Poisson pause boundary in `not:` frontmatter and `## 五` so no downstream agent misinterprets the paper equations as an instruction to call `poisson_dixon_coles`.
- **Verification:** `concepts/02`, `08`, and `09` pass OKF v0.2 frontmatter, table-alignment, and H2-prohibition checks.

### U4. Expand Cross-Market Mapping & Handicap Tier Taxonomy Concept Cards (`concepts/03`, `04`)

- **Goal:** Deeply expand `concepts/03-asian-handicap-and-euro-mapping.md` and `concepts/04-handicap-tier-taxonomy.md` with the complete mathematical proofs, 325+89 lines of empirical tables, and figure transcriptions from Constantinou (2022) and Hegarty & Whelan (2023).
- **Requirements:** R1, R2, R4, KTD2, KTD3, KTD4.
- **Dependencies:** U1.
- **Files:**
  - `skills/deep-analysis/wiki/concepts/03-asian-handicap-and-euro-mapping.md`
  - `skills/deep-analysis/wiki/concepts/04-handicap-tier-taxonomy.md`
- **Approach:**
  1. In `concepts/03-asian-handicap-and-euro-mapping.md`, preserve the canonical Constantinou 7-tier conversion table (`1.18 ~ 1.25`), the 5-tier water-level classification, and the De-bubbling vs Liquidation rules required by `test_downstream_contract.py` and `.evoontology/versions/ontology_v4/constraints.json`. Add:
     - Constantinou (2022 `2103.11231`) complete quarter-goal split-stake expectation equations ($E[\text{return}]$ for `0.0`, `-0.25`, `-0.5`, `-0.75`, `-1.0`, `-1.25`, `-1.5`, `-1.75`), Table 1–3 settlement matrices, Table 4–7 14-league 39,995-match 1X2 vs AH margin/RPS/Brier comparisons, and Table 8–15 cross-market arbitrage & Bayesian Network tables (with explicit caveat on LOOCV in-sample look-ahead in the BN section, p. 11).
     - Hegarty & Whelan (2023 `MPRA 116925`) complete mathematical proof of why two Asian Handicap prices cannot uniquely identify the push probability $\pi_{\text{push}}$ (a system of 3 linear equations in 4 unknowns, p. 18), plus Table 1–3 (1X2 expected loss rates by odds bin), Table 6 (AH probability calibration across全/半/四分盘), and Table 7–10 (opening vs closing dual-market regressions across 300,000+ matches).
  2. In `concepts/04-handicap-tier-taxonomy.md`, expand the 5 handicap tiers (`深盘 <= -1.0`, `中盘 -0.5/-0.75`, `浅盘 -0.25`, `平手 0.0`, `客让反客为主`) with full payout-matrix geometry, refund-regime (`full_refund` / `half_refund` / `no_refund`) risk exposure tables, joint `(Total Goals T, Goal Difference D)` parity-lock matrices ($T \equiv |D| \pmod 2, T \ge |D|$), and empirical win/push/loss rate distributions by handicap tier from Constantinou (2022) and Hegarty & Whelan (2023).
- **Test scenarios:**
  - **Happy path:** `concepts/03` and `concepts/04` each exceed 250 lines and include all empirical tables from Constantinou (2022) and Hegarty & Whelan (2023).
  - **Edge case:** `concepts/03` retains exact substring `"1.18 ~ 1.25"` and `De-bubbling vs Liquidation` so `test_captain_sop_and_qrh_wiki_ssot_cohesion` passes without modification.
- **Verification:** `concepts/03` and `concepts/04` pass all table-column alignment and contract tests.

### U5. Expand & Author Evaluation, CORP, CPA/e-Process & Pitfalls Concept Cards (`concepts/05`, `10`, `11`, `12`)

- **Goal:** Expand `concepts/05-forecast-evaluation-and-bias-audit.md` in-place and author `concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md`, `concepts/11-conditional-predictive-ability-and-e-processes.md`, and `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md` to capture 100% of Aiyer (2023), Wheatcroft (2019), Dimitriadis (2021), Giacomini & White (2006), Choe & Ramdas (2023), Hewamalage (2023), and Wilkens (2026).
- **Requirements:** R1, R2, R4, KTD2, KTD3, KTD4, SC2.
- **Dependencies:** U1, U2, U3, U4.
- **Files:**
  - `skills/deep-analysis/wiki/concepts/05-forecast-evaluation-and-bias-audit.md`
  - `skills/deep-analysis/wiki/concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md`
  - `skills/deep-analysis/wiki/concepts/11-conditional-predictive-ability-and-e-processes.md`
  - `skills/deep-analysis/wiki/concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md`
- **Approach:**
  1. In `concepts/05-forecast-evaluation-and-bias-audit.md`, deeply expand Aiyer et al. (2023 `SSRN 4390596`) with full experimental design, Table 5 (evaluator rating means/SDs across positive/negative outcomes), Table 6 (decision-process vs outcome rationale coding), Table 7 (outcome bias effect sizes $d$ and $\eta_p^2$ under baseline vs calibration-reward conditions), and Wheatcroft (2019 `JQAS`) with full mathematical derivations of Ignorance Score ($\text{IGN} = -\log_2 p_y$), Multiclass Brier Score, and Ranked Probability Score (RPS), the formal locality proof showing why RPS fails to penalize extreme tail miscalibration, and Table 1–5 empirical football forecast evaluations. Update `§四、19 篇顶刊学术原典全量执行落点、物理页码与英文原句总矩阵` so every one of the 19 papers links to its primary owner among `concepts/01..12.md` and `playbooks/01..11.md`.
  2. Create `concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md` for Dimitriadis, Gneiting & Jordan (2021 `PNAS e2016191118`): full PAV isotonic regression algorithm, mathematical proof of $\bar{S} = \text{MCB} - \text{DSC} + \text{UNC}$ for Brier and Log/Ignorance scores, Mincer-Zarnowitz (1969) residual orthogonality mapping ($\mathbf{e}_i = \mathbf{y}_i - \mathbf{p}_i \leftrightarrow \text{Noise / Gap-1 / Gap-2 / Gap-3}$), Table 1–2 full reconstructions, and Figure 1–4 reliability diagram transcriptions (showing why traditional binned reliability diagrams are unstable and how CORP consistency bands separate sampling variance on a 30% draw prediction from true miscalibration).
  3. Create `concepts/11-conditional-predictive-ability-and-e-processes.md` for Giacomini & White (2006 `Econometrica`) and Choe & Ramdas (2023 `2110.00115`):
     - Giacomini & White: conditional expectation $\mathbb{E}[\Delta L_{t+1} \mid \mathcal{G}_t] = 0$, Wald statistic $T_m = n (\bar{Z}_m)' \hat{\Omega}_m^{-1} \bar{Z}_m \xrightarrow{d} \chi^2_q$ under finite rolling window $m < \infty$ (Theorems 1–4, Equations 1–14), two-step forecast selection rule, and consolidated Markdown tables covering Table I–V Monte Carlo size/power and empirical results.
     - Choe & Ramdas: game-theoretic forecasting protocol, time-uniform empirical-Bernstein confidence sequences (Theorems 1–2, Equations 13–15), sub-exponential e-processes $E_t = \prod_{s=1}^t (1 + \lambda_s \hat{\Delta}_s)$ and Ville's inequality $P(\exists t \ge 1: E_t \ge 1/\alpha) \le \alpha$ (Theorem 3, Equations 21–26), and Table 1–6 (sequential game taxonomy, lag-$h$ e-values, and empirical sequential comparison trajectories).
  4. Create `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md` for Hewamalage et al. (2023 `2203.10716`) and Wilkens (2026 `JSA`):
     - Hewamalage: formal definitions of data leakage (look-ahead leakage, global scaling leakage, test-set hyperparameter tuning, cherry-picking subsets), Equations (5)–(14) error metric definitions, and Table 1–9 (complete error metric properties and best-practice checklist).
     - Wilkens: Bundesliga multi-season rolling validation equations (1)–(8) and full Table 1–5 (11 sub-panels comparing multinomial logit, Poisson, random forest, gradient boosting, neural networks, and bookmaker implied probabilities across accuracy, Brier, RPS, and Kelly/flat-stake betting ROI), anchoring the project's $\ge 3$ recurrence + 5-match ($\ge 70\%$) out-of-sample graduation and 21-day `stale_after` sunset rules.
- **Test scenarios:**
  - **Happy path:** `concepts/05`, `10`, `11`, and `12` each exceed 240 lines, carry all 19 paper `source_id` mappings in `concepts/05 §四`, and contain complete LaTeX equations and Markdown tables.
  - **Edge case:** `concepts/11` and `12` format multi-row headers from Giacomini & White Table I–V and Wilkens Table 1–5 using `ky-markdown-rebuilder`'s locked multi-row header rules (no `<br>` tags, aligned pipe columns).
- **Verification:** All 12 files in `skills/deep-analysis/wiki/concepts/01..12.md` exist, pass OKF v0.2 schema validation, and contain all 19 paper `source_id` definitions.

### U6. Deeply Enrich All 11 Playbook Cards (`playbooks/01..11.md`) with Paper Equations, Tables & Concept Links

- **Goal:** Expand `skills/deep-analysis/wiki/playbooks/01-head-fake.md` through `11-deep-water-resistance.md` so each playbook embeds quantitative paper equations, empirical regime/payoff comparison tables, figure-derived threshold mechanics, and links to `concepts/01..12.md`.
- **Requirements:** R1, R4, R5, KTD3, KTD4, SC1.
- **Dependencies:** U2, U3, U4, U5.
- **Files:**
  - `skills/deep-analysis/wiki/playbooks/01-head-fake.md`
  - `skills/deep-analysis/wiki/playbooks/02-reverse-inducement.md`
  - `skills/deep-analysis/wiki/playbooks/03-price-over-handicap.md`
  - `skills/deep-analysis/wiki/playbooks/04-tiered-defense-mismatch.md`
  - `skills/deep-analysis/wiki/playbooks/05-draw-compression-lock.md`
  - `skills/deep-analysis/wiki/playbooks/06-ou-handicap-divergence.md`
  - `skills/deep-analysis/wiki/playbooks/07-false-favorite-trap.md`
  - `skills/deep-analysis/wiki/playbooks/08-late-whipsaw-wash.md`
  - `skills/deep-analysis/wiki/playbooks/09-crushing-vig-suppression.md`
  - `skills/deep-analysis/wiki/playbooks/10-multi-book-consensus-collapse.md`
  - `skills/deep-analysis/wiki/playbooks/11-deep-water-resistance.md`
- **Approach:**
  1. Preserve every existing canonical rule and substring tested by `test_downstream_contract.py` (such as `平局真空暴跌收割` and `浅盘大球分流证伪` in `playbooks/05-draw-compression-lock.md`).
  2. Expand each playbook to $\ge 110$ lines by adding:
     - **Quantitative Actuarial Equations & State Table:** State-space $\Delta_{\text{surge}}, \Delta_{\text{revert}}, \text{Revert Ratio}$ tables (`01`, `08`, `11`); Levitt net-payout exposure matrix $\text{NetPayout}_i = V(O_i w_i - 1)$ across public bet-share regimes (`02`, `07`, `11`); Constantinou / Hegarty-Whelan quarter-line split expectation and $\Delta_{\text{AH-1X2}}$ divergence tables (`03`, `05`, `10`); Macri lineup-window Bayesian update vs Anti-Injury-Bait matrix (`04`); Feng / Egidi joint $(T, D)$ support-set parity tables (`06`); Goto OO-EPC margin-differential and HKJC/Sporttery vs Pinnacle scissors-gap tables (`09`).
     - **Cross-links to `concepts/06..12.md`:** Wire each playbook's prose and `not:` `instead` fields to the newly created atomic concept cards (`concepts/06..12.md`) alongside `concepts/01..05.md`.
- **Test scenarios:**
  - **Happy path:** Every file in `playbooks/01..11.md` is $\ge 110$ lines, contains at least one structured Markdown comparison/payoff table and LaTeX equation, and links to its backing `concepts/01..12.md` cards.
  - **Edge case:** All `not:` entries remain structured YAML lists of `{term, why, instead}` objects (`len(not) >= 2`), and all relative Markdown links resolve to existing `.md` files.
- **Verification:** All 11 playbooks pass OKF v0.2 frontmatter checks, Markdown link resolution checks, and `≥ 110` line-count checks.

### U7. Wire `wiki/index.md`, `wiki/log.md`, `deep-analysis`, and `post-review` to `concepts/01..12.md`

- **Goal:** Update `wiki/index.md`, `wiki/log.md`, `deep-analysis`, and `post-review` so all 12 atomic concept cards and 11 enriched playbooks are indexed, routed, and referenced consistently across the pre-match and post-match pipelines.
- **Requirements:** R6, R7, KTD2.
- **Dependencies:** U5, U6.
- **Files:**
  - `skills/deep-analysis/wiki/index.md`
  - `skills/deep-analysis/wiki/log.md`
  - `skills/deep-analysis/SKILL.md`
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `skills/deep-analysis/references/02-三盘定价.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
  - `skills/post-review/SKILL.md`
  - `skills/post-review/references/01-论文与庄家复盘.md`
  - `skills/post-review/references/02-规则审计与提案.md`
  - `skills/post-review/references/03-巡检与Evo环境.md`
- **Approach:**
  1. In `skills/deep-analysis/wiki/index.md`:
     - Update the header charter notes from `concepts/01..05.md` to `concepts/01..12.md`.
     - Expand `## 一、核心概念层 (wiki/concepts/)` from 5 rows to 12 rows (`concepts/01..12.md`), listing each card's actuarial core and associated paper IDs.
     - Keep `## 三、盘赔微元特征快速路由表` at 9 high-signal rows (or update `rows:` in `deep-analysis/SKILL.md` and `references/03-裁决与交接.md` if rows are added; keeping 9 rows while adding secondary cross-check links to `concepts/06..12.md` in column 3 preserves the `rows: 9` contract cleanly).
     - Expand `## 五、19 篇顶刊学术原典消化融合总导航` to link all 12 concept cards (`concepts/01..12.md`).
  2. In `skills/deep-analysis/SKILL.md` and `references/01..03.md`, update prose references from `concepts/01..05` to `concepts/01..12` and add targeted pointers to `concepts/06..12.md` at the exact steps where they apply (Step 1/2/7 -> `06`, `07`; Step 3/5 -> `08`; Step 6/8 -> `09`; Step 9/10 -> `10`, `11`, `12`).
  3. In `skills/post-review/references/01-论文与庄家复盘.md` (§1 论文应用回检 table and Step 3.6/4b/4c/4.6) and `03-巡检与Evo环境.md`, point CORP decomposition to `concepts/10-corp-isotonic-reliability-and-mcb-dsc-unc.md`, CPA / e-process checks to `concepts/11-conditional-predictive-ability-and-e-processes.md`, leakage / rolling validation to `concepts/12-forecast-evaluation-pitfalls-and-rolling-validation.md`, and Levitt / Andrikogiannopoulou bias audits to `concepts/06-bookmaker-industrial-organization-and-bettor-biases.md` (while keeping `concepts/05` as the master index & Aiyer/Wheatcroft owner).
  4. Append a `## 2026-11-08` entry in `skills/deep-analysis/wiki/log.md` recording the decomposition of `concepts/01..12.md` and full-fidelity 19-paper ingestion.
- **Test scenarios:**
  - **Happy path:** `wiki/index.md` links all 12 `concepts/01..12.md` and all 11 `playbooks/01..11.md`, and every relative Markdown link across `deep-analysis` and `post-review` resolves to an existing file.
  - **Edge case:** `wiki_scan.rows` in `deep-analysis/SKILL.md` and `references/03-裁决与交接.md` matches the exact number of data rows in `wiki/index.md §三`.
- **Verification:** All cross-file links resolve and no stale `concepts/01..05` range claims remain in `wiki/index.md`, `deep-analysis`, or `post-review`.

### U8. Lock Contract Tests in `test_downstream_contract.py` & Sync `graphify-out/`

- **Goal:** Upgrade `skills/match-scraper/tests/test_downstream_contract.py` to enforce the 12-concept + 11-playbook full-fidelity contract and run `/graphify . --update` with `gemini-4-argon-medium` so `graphify-out/` mirrors the new 23-card OKF bundle.
- **Requirements:** R1, R2, R4, R5, R8, KTD4, SC1, SC2, SC3, SC4.
- **Dependencies:** U7.
- **Files:**
  - `skills/match-scraper/tests/test_downstream_contract.py`
  - `graphify-out/graph.json`
  - `graphify-out/GRAPH_REPORT.md`
  - `graphify-out/graph.html`
  - `graphify-out/manifest.json`
  - `graphify-out/.graphify_labels.json`
- **Approach:**
  1. In `skills/match-scraper/tests/test_downstream_contract.py` (`test_okf_v02_wiki_compliance_and_provenance`), update the concept count assertion from 5 to 12 (`concepts/01..12.md`) and add falsifiable depth and structure gates:
     - Assert `len(concept_files) == 12` and `len(playbook_files) == 11`;
     - Assert each concept file in `concepts/01..12.md` has $\ge 220$ lines and each playbook file in `playbooks/01..11.md` has $\ge 110$ lines;
     - Assert total lines across `concepts/` + `playbooks/` $\ge 4500$, total Markdown table lines $\ge 850$, and total display equation blocks (`$$...$$`) $\ge 65$;
     - Assert every table block in `wiki/` has consistent pipe column counts across header, separator, and body rows;
     - Assert all 19 canonical paper `source_id` keys appear in `sources:` frontmatter across `concepts/01..12.md` and in `concepts/05 §四`.
  2. Run `graphify.detect.detect_incremental(Path('.'))`, dispatch `gemini-4-argon-medium` semantic extraction on all modified/created files, merge into `graphify-out/graph.json`, regenerate `GRAPH_REPORT.md`, `graph.html`, `manifest.json`, and `.graphify_labels.json`, and remove temporary `.graphify_*` scratch files (`skills/post-review/references/03-巡检与Evo环境.md` Step 8.5).
  3. Clean up `$TMPDIR/odl_papers` scratch files if needed and run the full unittest suite.
- **Test scenarios:**
  - **Happy path:** `python.exe -m unittest discover -s skills/match-scraper/tests -v` runs all 79 tests and exits `OK`.
  - **Edge case:** `graphify-out/graph.json` contains nodes for all 7 new concept cards (`concepts/06..12.md`) and 0 nodes referencing `wiki/raw`.
- **Verification:** All 79 unit tests pass and `graphify-out/graph.json` is up to date with `manifest.json`.

---

## Verification Contract

Every gate below was measured against the current repository state before writing this plan (`references/verification-gates.md`):

| Gate ID | Target Files | Exact Predicate / Command | Observed Pre-Change Baseline (Fails Target) | Required Post-Change Output (Passes Target) |
| :--- | :--- | :--- | :--- | :--- |
| **G1. Atomic Concept Card Count** | `skills/deep-analysis/wiki/concepts/*.md` | Count of `*.md` files in `skills/deep-analysis/wiki/concepts/` | `5` files (`01..05.md`) — **FAILS** `== 12` | `12` files (`01..12.md`) |
| **G2. Corpus Line & Table Density** | `skills/deep-analysis/wiki/concepts/*.md`, `skills/deep-analysis/wiki/playbooks/*.md` | Total lines, Markdown pipe-table lines (`^\|`), and display equation blocks (`$$...$$`) across all `concepts/` + `playbooks/` cards | `1,301` lines, `50` table lines, `3` `$$` equation blocks — **FAILS** `>= 4500` lines, `>= 850` table lines, `>= 65` equation blocks | `>= 4,500` lines, `>= 850` table lines, `>= 65` `$$` equation blocks; each concept $\ge 220$ lines, each playbook $\ge 110$ lines |
| **G3. `wiki/index.md` 12-Concept Routing** | `skills/deep-analysis/wiki/index.md` | Distinct `concepts/0[1-9]|1[0-2]-*.md` links in `wiki/index.md` | `5` distinct concept links — **FAILS** `== 12` | `12` distinct concept links (`01..12`) in both `§一` and `§五` |
| **G4. Pipe-Table Column Integrity & OKF v0.2 Compliance** | `skills/deep-analysis/wiki/**/*.md` | `skills/match-scraper/tests/test_downstream_contract.py` (`test_okf_v02_wiki_compliance_and_provenance` with new G1–G3 assertions) | Would **FAIL** updated `len(concept_files) == 12` and `>= 4500` line assertions | `Ran 79 tests ... OK` (0 errors, 0 broken links, 0 team/matchId leaks, 0 `wiki/raw/` or `wiki/references/` directories) |
| **G5. Graphify Incremental Sync** | `graphify-out/graph.json`, `graphify-out/manifest.json` | Node presence for `06-bookmaker-industrial-organization-and-bettor-biases` .. `12-forecast-evaluation-pitfalls-and-rolling-validation` and `raw_nodes == 0` | `0` nodes for `concepts/06..12.md` — **FAILS** | All `concepts/01..12.md` and `playbooks/01..11.md` present in `graphify-out/graph.json`, `raw_nodes == 0` |

---

## Definition of Done

- [ ] All 19 PDFs in the external desktop backup have been parsed with `opendataloader-pdf` (`-f json,markdown --table-method cluster`) in scratch space, audited with `odl-pdf/scripts/verify-json.py`, and cross-verified against the 536-page `ky-markdown-rebuilder` `.calibrated.md` transcripts and `.ky-md-work/` page renders (U1).
- [ ] `skills/deep-analysis/wiki/concepts/` contains exactly 12 atomic `type: Concept` cards (`01..12.md`, each $\ge 220$ lines) and `skills/deep-analysis/wiki/playbooks/` contains 11 `type: Playbook` cards (`01..11.md`, each $\ge 110$ lines), totaling $\ge 4,500$ lines, $\ge 850$ Markdown table lines, and $\ge 65$ `$$...$$` equation blocks (U2–U6).
- [ ] Every one of the 19 papers has its philosophical framework, mathematical derivations, empirical tables, figure transcriptions, and limitations/falsifiers fully embedded into `concepts/01..12.md` and `playbooks/01..11.md`, with permanent academic URIs in `sources:` and verbatim quotes + physical PDF page numbers in `[^source_id]` footnotes (U2–U6).
- [ ] `skills/deep-analysis/wiki/index.md`, `wiki/log.md`, `skills/deep-analysis/`, and `skills/post-review/` route to `concepts/01..12.md` with zero broken relative Markdown links (U7).
- [ ] `skills/match-scraper/tests/test_downstream_contract.py` enforces the 12-concept count, per-card line floors, table/equation density floors, pipe-table column parity, and H2 anti-overfitting rules, and all 79 unit tests pass (U8).
- [ ] `graphify-out/` (`graph.json`, `GRAPH_REPORT.md`, `graph.html`, `manifest.json`, `.graphify_labels.json`) is incrementally updated using `gemini-4-argon-medium` with 0 `wiki/raw` nodes and zero temporary scratch residue left in the repository root (U8).
