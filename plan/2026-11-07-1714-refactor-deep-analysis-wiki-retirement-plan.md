---
title: Deep Analysis LLM Wiki and Legacy Knowledge Retirement - Plan
type: refactor
date: 2026-11-07
topic: deep-analysis-wiki-retirement
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
plan_enriched_by: ce-plan
execution: code
---

# Deep Analysis LLM Wiki and Legacy Knowledge Retirement - Plan

## Goal Capsule

- **Objective:** Operators and deduction agents maintain and query all active football market-making tactics, core analytical concepts, active hypotheses, and academic papers inside a single self-contained `skills/deep-analysis` package without legacy rule pollution, orphaned root documentation, or reference token-budget errors.
- **Means:** Purge obsolete content from `MEMORY.md` and `docs/`, compile surviving domain knowledge into `skills/deep-analysis/wiki/` using LLM Wiki three-layer architecture and OKF v0.2 frontmatter, relocate cumulative performance ledgers to `skills/post-review/references/`, relocate engineering plans to `plan/`, and remove root `MEMORY.md` and `docs/` (KTD1, KTD2, KTD3, KTD4).
- **Product authority:** User-directed single-folder skill cohesion (`skills/deep-analysis/wiki/`), pre-migration legacy purge, and elimination of root `MEMORY.md` and `docs/`.
- **Stop conditions:** Any reduction in mandatory EvoOntology gates, `W1–W7` verification checks, or `announce` schema fields inside `skills/deep-analysis/references/01~03`; any loss of active hypotheses or cumulative performance rows during state split; or any failure in `skill-validator` or `test_downstream_contract.py`.
- **Open blockers:** None.

---

## Product Contract

### Summary

This plan executes the full brainstorm scope across six ordered units: purging obsolete root manuals and `MEMORY.md` logs, compiling the 11 bookmaker playbooks, 4 core concepts, and 19 academic papers into `skills/deep-analysis/wiki/`, extracting redundant tactic prose from `skills/deep-analysis/references/01~03` to bring token count below 50,000, splitting cumulative stats to `skills/post-review/references/`, moving plans to `plan/`, and retiring root `MEMORY.md` and `docs/`.

### Problem Frame

Deduction knowledge is currently split between 14 markdown manuals in `docs/` (`skills/` reference count is 0) and a 1,234-line `MEMORY.md` file mixing seven distinct concerns. Over half of this material consists of paused Poisson/EV formulas, superseded March 2026 6-step/8-dimension templates, daily review logs that duplicate `data/{date}/journal.md`, and expired hypotheses. Keeping these files at the repository root pollutes context, obscures active market-making rules, violates single-folder skill cohesion, and leaves `skills/deep-analysis/references/` at 54,294 tokens (exceeding the 50,000-token `skill-validator` limit).

### Key Decisions

- **Embed domain knowledge inside `skills/deep-analysis/wiki/`** `(session-settled: user-approved — chosen over root docs/wiki/ or skills/deep-analysis/references/: keeps the skill 100% self-contained in one folder while respecting the hard 50,000-token limit on standard references/ via official CLI flags --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki)`. Governs R1, R2, R8.
- **Move raw academic PDFs and calibrated markdown into `skills/deep-analysis/wiki/raw/papers/`** `(session-settled: user-directed — chosen over keeping PDFs in docs/论文/: enables complete removal of the root docs/ directory)`. Governs R3, R9.
- **Purge obsolete manuals and legacy rules before migration** `(session-settled: user-directed — chosen over verbatim migration: prevents dead Poisson/EV rules, March 2026 templates, and redundant manuals including 数据源与API矩阵手册.md and GRAPHIFY_OFFICIAL_INTEGRATION.md from polluting the new wiki)`. Governs R4, R5.
- **Split surviving state between `deep-analysis` and `post-review` by ownership** `(session-settled: user-directed — chosen over keeping a thin root MEMORY.md: cumulative win/loss statistics move to skills/post-review/references/ while the active 5-match hypothesis pool moves to skills/deep-analysis/wiki/index.md)`. Governs R6, R7.
- **Relocate engineering plans to `plan/`** `(session-settled: user-directed — chosen over docs/plans/: gives Compound Engineering artifacts a dedicated root directory after docs/ is deleted)`. Governs R9, R10.

```mermaid
flowchart TB
  subgraph Legacy["Legacy Sources (To Retire)"]
    M["MEMORY.md (1,234 lines)"]
    D["docs/ (14 root manuals + 论文/ + plans/)"]
  end

  subgraph Purge["Pre-Migration Filter"]
    P1["Discard: 11 root manuals, March 6-step/8-dim rules, daily logs, retired hypotheses"]
  end

  subgraph DeepAnalysis["skills/deep-analysis/"]
    Ref["references/01~03 (< 48,000 tokens)"]
    WikiIdx["wiki/index.md (Catalog + Active Hypotheses)"]
    WikiLog["wiki/log.md (Evolution Timeline)"]
    Playbooks["wiki/playbooks/01..11 (11 OKF Playbooks)"]
    Concepts["wiki/concepts/01..04 (De-vigging, Trajectory, Handicap)"]
    RawPapers["wiki/raw/papers/ (19 PDFs + Calibrated MD + Manifests)"]
  end

  subgraph PostReview["skills/post-review/"]
    PRRef["references/04-累计战绩与复盘总表.md"]
  end

  subgraph RootPlan["plan/"]
    Plans["Engineering Plans (.compound-engineering docs_root)"]
  end

  M --> Purge
  D --> Purge
  M -->|11 Tactics + Active Hypotheses| WikiIdx
  M -->|11 Tactics| Playbooks
  M -->|Cumulative Stats| PRRef
  D -->|3 Core Manuals Distilled| Concepts
  D -->|19 Academic Papers| RawPapers
  D -->|Existing Plans| Plans
  Ref -->|Extract ~6,500 tokens of tactic cases| Playbooks
```

### Requirements

**Wiki Structure and OKF v0.2 Compliance**

- R1. `skills/deep-analysis/wiki/` implements the three-layer LLM Wiki layout containing `index.md`, `log.md`, `playbooks/`, `concepts/`, and `raw/papers/`.
- R2. Every compiled page in `wiki/playbooks/` and `wiki/concepts/` carries valid OKF v0.2 YAML frontmatter with required `type` (`Playbook` or `Concept`), `title`, `description`, `status` (`stable`, `draft`, or `deprecated`), `sources`, `verified`, and `not` (falsification boundary), and obeys `AGENTS.md` H2 by excluding historical team names and match IDs from normative rule statements.
- R3. `skills/deep-analysis/wiki/raw/papers/` stores the 19 academic `.pdf` files, their 19 `.calibrated.md` companions, `manifest.json`, and `CALIBRATION_REPORT.json` migrated from `docs/论文/` as read-only source material.

**Pre-Migration Content Purge and Distillation**

- R4. Eleven obsolete or redundant root manuals in `docs/` (`泊松概率计算手册.md`, `比分建模与投注手册.md`, `赔率与泊松比较案例.md`, `联赛配置手册.md`, `球队风格判定手册.md`, `模型扩展与组合手册.md`, `下注决策手册.md`, `深度分析推送通知模板.md`, `数据完整性检验与验收标准手册.md`, `数据源与API矩阵手册.md`, and `GRAPHIFY_OFFICIAL_INTEGRATION.md`) are deleted without migration, while `盘口与走势阅读手册.md`, `OO-EPC去水计算与推演应用手册.md`, and `倍率时序波动分析手册.md` are deleted after their non-Poisson domain concepts are distilled into `wiki/concepts/`.
- R5. Legacy sections in `MEMORY.md` (lines 1–98 duplicate safety rules and pointer table, lines 164–226 daily review logs, lines 227–554 March 2026 8-dimension/6-step frameworks and dated rules, lines 570–958 team-named single-match case logs, and lines 1078–1234 eliminated or sunset hypothesis rows) are purged prior to migration.
- R6. Surviving domain knowledge is distilled into modular files: the 11 bookmaker playbooks from `MEMORY.md` become 11 individual files under `skills/deep-analysis/wiki/playbooks/` (one tactic per `.md` for single-point maintenance), and active concepts from `OO-EPC去水计算与推演应用手册.md`, `倍率时序波动分析手册.md`, `盘口与走势阅读手册.md`, and `MEMORY.md` handicap taxonomy become 4 concept files under `skills/deep-analysis/wiki/concepts/`.

**State Relocation and Token Budget Compliance**

- R7. The active `待验证` (pending 5-match out-of-sample verification) table and the micro-feature routing index are housed in `skills/deep-analysis/wiki/index.md`, while the cumulative performance tables (`累计战绩`, `比分预测统计`, `串关统计`, `各玩法命中率`) are relocated to `skills/post-review/references/04-累计战绩与复盘总表.md`.
- R8. Redundant tactic case prose (~6,500+ tokens) in `skills/deep-analysis/references/01-看数与物理基准.md`, `02-三盘定价.md`, and `03-裁决与交接.md` is deduplicated into `wiki/playbooks/` and `wiki/concepts/` so `skills/deep-analysis/references/` drops below 48,000 total tokens (comfortably under the 50,000 limit) and `SKILL.md` stays within 200 lines and 5,000 tokens.

**Root Directory Retirement and Contract Synchronization**

- R9. Root `MEMORY.md` and root `docs/` are completely removed from the repository after existing plans in `docs/plans/` are moved to `plan/`.
- R10. `.compound-engineering/config.yaml`, `AGENTS.md`, `STRATEGY.md`, `skills/deep-analysis/`, `skills/post-review/`, and `skills/match-scraper/tests/test_downstream_contract.py` are updated so all file pointers and contract tests reference the new paths in `skills/deep-analysis/wiki/`, `skills/post-review/references/04-累计战绩与复盘总表.md`, and `plan/`.

### Acceptance Examples

- AE1. **Covers R1, R8.** Given the refactored `skills/deep-analysis` directory, when `skill-validator check skills/deep-analysis --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki` runs, then it exits with code 0 and reports `references/` total tokens under 50,000.
- AE2. **Covers R9, R10.** Given the repository after migration, when `py -3.13 -m unittest discover -s skills/match-scraper/tests` runs and the workspace root is inspected, then neither `MEMORY.md` nor `docs/` exists at root, `plan/` holds the migrated plan files, and all contract tests pass.
- AE3. **Covers R2, R6.** Given any tactic modification request (such as tuning the shallow `-0.25` draw-lock rule), when an operator edits the rule, then only its single corresponding file in `skills/deep-analysis/wiki/playbooks/` and `wiki/log.md` need updating.

### Scope Boundaries

- **Outside this work:** Modifying the 4-stage production deduction pipeline (`match-scraper` -> `deep-analysis` -> `recommendation` -> `post-review`), changing SQLite 7-table schemas, or altering `.evoontology` JSON definitions.
- **Considered and not built:** Adding a root `MEMORY.md` symlink or redirect stub (rejected because user explicitly required eliminating root `MEMORY.md` and `docs/`, and all internal skill consumers are updated in R10).
- **Deferred for later:** Automated scripts for wiki compilation (`cli.py enrich/viz`), since the repository enforces a zero-ad-hoc-script rule and relies on the LLM agent to maintain markdown files directly.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Configure `skill-validator` and `deep-analysis` two-stage reading gate for `wiki/`** `(session-settled: user-approved — chosen over keeping tactics inside references/01~03: standard references/ has a non-overridable 50,000-token ceiling in skill-validator v1.8.0, whereas wiki/ is officially exempted via --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki)`. `references/01~03` retain all mandatory process contracts, EvoOntology 7-table query gates, `W1–W7` definitions, and `announce` output schemas (< 48,000 tokens total), and route to `wiki/index.md` for on-demand playbook and concept lookup. Cites R1, R8.
- KTD2. **Isolate `wiki/raw/papers/` from the active-skill legacy-token ban in `test_downstream_contract.py`** `(session-settled: user-approved — chosen over scanning raw academic translations for forbidden tokens: calibrated academic paper translations legitimately discuss historical Poisson/stats terms that are banned in active operational instructions)`. Update `SKILL_MDS` in `skills/match-scraper/tests/test_downstream_contract.py` to exclude `skills/deep-analysis/wiki/raw/` while scanning all active skill docs, `wiki/index.md`, `wiki/log.md`, `wiki/playbooks/*.md`, `wiki/concepts/*.md`, and `skills/post-review/references/04-累计战绩与复盘总表.md`, and remove `ROOT / "MEMORY.md"` from `targets`. Cites R3, R9, R10.
- KTD3. **Standardize OKF v0.2 frontmatter and H2-compliant body layout across `wiki/playbooks/` and `wiki/concepts/`**. Each compiled page uses YAML frontmatter (`type`, `title`, `description`, `status`, `verified`, `sources`, `related`, `not`) and a 4-part body (`做市商精算机理`, `盘赔微观指纹`, `落槌与次选防线`, `反证警戒线`). Team names and historical match codes are stripped from playbook rules to satisfy `AGENTS.md` H2. Cites R2, R6.
- KTD4. **Set `docs_root: plan` in `.compound-engineering/config.yaml`**. Binding `docs_root: plan` ensures all Compound Engineering skills (`ce-brainstorm`, `ce-plan`, `ce-doc-review`, `ce-work`) resolve `<root>/plans` or `<root>` cleanly without recreating `docs/`. Cites R9, R10.

### High-Level Technical Design

```mermaid
sequenceDiagram
  autonumber
  participant Main as Main Session (AGENTS.md)
  participant DA as deep-analysis (SKILL.md + references/01~03)
  participant Wiki as deep-analysis/wiki/ (index + playbooks + concepts + raw/papers)
  participant PR as post-review (SKILL.md + references/01~04)

  Note over Main,PR: Pre-Match Deduction (Stage 2)
  Main->>Wiki: Read active_hypotheses from wiki/index.md (inline into work_order)
  Main->>DA: Dispatch work_order
  DA->>DA: Execute EvoOntology 7-table gates & W1-W7 (references/01~03)
  DA->>Wiki: Consult wiki/index.md -> load matching wiki/playbooks/0X-*.md & concepts/0X-*.md
  DA-->>Main: Return announce (comprehensive_assessment + memory_summary)

  Note over Main,PR: Post-Match Review & Evolution
  Main->>PR: Trigger post-match review for date D
  PR->>PR: Update cumulative ledger in post-review/references/04-累计战绩与复盘总表.md
  PR->>Wiki: Update 5-match counters in wiki/index.md & append audit entry to wiki/log.md
  PR->>Wiki: Single-point patch on wiki/playbooks/0X-*.md when hypothesis graduates
```

### Output Structure

```text
plan/
├── 2026-11-07-1714-refactor-deep-analysis-wiki-retirement-plan.md
└── [13 migrated historical plan files from docs/plans/]

skills/
├── deep-analysis/
│   ├── SKILL.md                                      # < 200 lines, < 5,000 tokens
│   ├── references/                                   # < 48,000 tokens total
│   │   ├── 01-看数与物理基准.md
│   │   ├── 02-三盘定价.md
│   │   └── 03-裁决与交接.md
│   └── wiki/                                         # LLM Wiki + OKF v0.2
│       ├── index.md                                  # Catalog + Micro-feature Router + Active Hypothesis Pool
│       ├── log.md                                    # Chronological evolution log
│       ├── concepts/
│       │   ├── 01-de-vigging-and-oo-epc.md
│       │   ├── 02-odds-timeseries-dynamics.md
│       │   ├── 03-asian-handicap-and-euro-mapping.md
│       │   └── 04-handicap-tier-taxonomy.md
│       ├── playbooks/
│       │   ├── 01-head-fake.md
│       │   ├── 02-reverse-inducement.md
│       │   ├── 03-price-over-handicap.md
│       │   ├── 04-tiered-defense-mismatch.md
│       │   ├── 05-draw-compression-lock.md
│       │   ├── 06-ou-handicap-divergence.md
│       │   ├── 07-false-favorite-trap.md
│       │   ├── 08-late-whipsaw-wash.md
│       │   ├── 09-crushing-vig-suppression.md
│       │   ├── 10-multi-book-consensus-collapse.md
│       │   └── 11-deep-water-resistance.md
│       └── raw/
│           └── papers/                               # 19 PDFs + 19 .calibrated.md + manifest.json + CALIBRATION_REPORT.json
└── post-review/
    ├── SKILL.md                                      # <= 160 lines
    └── references/
        ├── 01-论文与庄家复盘.md
        ├── 02-报告与记忆.md
        ├── 03-巡检与Evo环境.md
        └── 04-累计战绩与复盘总表.md                  # Relocated cumulative performance tables
```

### System-Wide Impact

- **Context and Prompt Efficiency:** Removing the 1,234-line root `MEMORY.md` and trimming `skills/deep-analysis/references/` by ~6,500 tokens reduces per-match deduction token load while keeping all 11 playbooks accessible via `wiki/index.md`.
- **Single-Writer Ownership:** `skills/post-review` remains the sole writer for post-match state, updating `skills/post-review/references/04-累计战绩与复盘总表.md` for win/loss accounting and `skills/deep-analysis/wiki/` (`index.md`, `log.md`, `playbooks/*.md`) for hypothesis graduation.
- **Knowledge Graph Indexing:** Moving `docs/论文/` into `skills/deep-analysis/wiki/raw/papers/` and adding `wiki/playbooks/` + `wiki/concepts/` keeps all domain nodes inside `skills/deep-analysis/` for future Graphify incremental updates.

### Risks & Dependencies

- **Risk — Accidental removal of canonical contract anchors during `references/01~03` token trimming:** `test_downstream_contract.py` asserts exact canonical ownership of `批次 A1`/`批次 B1` in `01-看数与物理基准.md` and `Constantinou.*双盘.*自洽硬` in `03-裁决与交接.md`. *Mitigation:* Unit U4 preserves all EvoOntology batch definitions, `W1–W7` tables, and `Constantinou` hard-lock strings verbatim, trimming only duplicated narrative examples.
- **Risk — Router line-cap breach in `AGENTS.md` (cap 270), `deep-analysis/SKILL.md` (cap 200), or `post-review/SKILL.md` (cap 160):** Path updates could add lines. *Mitigation:* Replace existing lines 1-for-1 or net-reduce line counts, and verify with `test_skill_routers_stay_thin`.

---

## Implementation Units

### U1. Relocate Raw Academic Papers and Engineering Plans

- **Goal:** Move the 40 academic paper files from `docs/论文/` into `skills/deep-analysis/wiki/raw/papers/` and the 13 historical plan files from `docs/plans/` into `plan/`, and configure `.compound-engineering/config.yaml`.
- **Requirements:** R1, R3, R9, R10 (KTD4).
- **Dependencies:** None.
- **Files:**
  - `.compound-engineering/config.yaml` (modify)
  - `skills/deep-analysis/wiki/raw/papers/` (create directory and move 40 files from `docs/论文/`)
  - `plan/` (move 13 files from `docs/plans/`)
- **Approach:**
  1. Create `skills/deep-analysis/wiki/raw/papers/`, `skills/deep-analysis/wiki/concepts/`, and `skills/deep-analysis/wiki/playbooks/`.
  2. Move all 19 `.pdf` files, 19 `.calibrated.md` files, `manifest.json`, and `CALIBRATION_REPORT.json` from `docs/论文/` to `skills/deep-analysis/wiki/raw/papers/` without altering file contents.
  3. Move all 13 `.md` files from `docs/plans/` into root `plan/` alongside this active plan.
  4. Update `.compound-engineering/config.yaml` to set `docs_root: plan`.
- **Patterns to follow:** `.compound-engineering/config.yaml` key-value structure.
- **Test scenarios:**
  - **Happy path:** Inspect `skills/deep-analysis/wiki/raw/papers/` and confirm all 19 `.pdf` files, 19 `.calibrated.md` files, `manifest.json`, and `CALIBRATION_REPORT.json` exist with non-zero byte sizes matching the source files.
  - **Edge case:** Inspect `plan/` and confirm all 13 historical plan files plus the active `2026-11-07-1714-refactor-deep-analysis-wiki-retirement-plan.md` exist (`14` files total).
- **Verification:** `docs/论文/` and `docs/plans/` are empty and removed; all 40 paper artifacts reside in `skills/deep-analysis/wiki/raw/papers/` and all 14 plans reside in `plan/`.

### U2. Compile Core Analytical Concepts into `skills/deep-analysis/wiki/concepts/`

- **Goal:** Distill surviving non-Poisson analytical concepts from `OO-EPC去水计算与推演应用手册.md`, `倍率时序波动分析手册.md`, `盘口与走势阅读手册.md`, and `MEMORY.md` handicap taxonomy into 4 OKF v0.2 concept pages.
- **Requirements:** R1, R2, R4, R5, R6 (KTD3).
- **Dependencies:** U1.
- **Files:**
  - `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md` (create)
  - `skills/deep-analysis/wiki/concepts/02-odds-timeseries-dynamics.md` (create)
  - `skills/deep-analysis/wiki/concepts/03-asian-handicap-and-euro-mapping.md` (create)
  - `skills/deep-analysis/wiki/concepts/04-handicap-tier-taxonomy.md` (create)
- **Approach:**
  1. Author `01-de-vigging-and-oo-epc.md` with OKF v0.2 frontmatter (`type: Concept`, `status: stable`, `sources` pointing to Goto 2026 in `../raw/papers/`), covering `devig_oo_epc` usage, margin compression vs. real probability shift ($|\Delta P_{\text{devig}}| < 1.0\%$), and why OO-EPC is a market baseline rather than a final prediction.
  2. Author `02-odds-timeseries-dynamics.md` with OKF v0.2 frontmatter (`sources` pointing to Winkelmann 2026 and Mandadapu 2026), covering the 5-stage pre-match timeline ($T_0 \to T_{\text{early}} \to T_{\text{mid}} \to T_{\text{latest}} < T_{\text{kickoff}}$), two-segment displacement ($\Delta_{\text{surge}}$, $\Delta_{\text{revert}}$), and the 6-hour late-window priority rule.
  3. Author `03-asian-handicap-and-euro-mapping.md` with OKF v0.2 frontmatter (`sources` pointing to Constantinou 2022 and Hegarty & Whelan 2023), distilling the non-Poisson sections of `盘口与走势阅读手册.md`: quarter-line split settlement, water-level tiers ($\le 0.82$ to $\ge 1.05$), the Constantinou 1X2-to-AH fair-odds conversion table, and De-bubbling vs. Liquidation criteria.
  4. Author `04-handicap-tier-taxonomy.md` with OKF v0.2 frontmatter, distilling the 5 handicap tiers from `MEMORY.md` (deep handicap $\ge 1.0$, half/one $0.5\sim 0.75$, shallow $0.25$, level $0.0$, and underdog $+0.25\sim +1.5$) with all historical team names removed per `AGENTS.md` H2.
- **Patterns to follow:** OKF v0.2 YAML frontmatter (`type`, `title`, `description`, `status`, `verified`, `sources`, `related`, `not`) and `AGENTS.md` H2 abstraction rule.
- **Test scenarios:**
  - **Happy path:** Parse YAML frontmatter on all 4 files in `skills/deep-analysis/wiki/concepts/` and verify every required OKF v0.2 key (`type`, `title`, `description`, `status`, `verified`, `sources`, `not`) is present and non-empty.
  - **Error/boundary path:** Scan all 4 concept files for paused Poisson formulas (`P(主队进k球)`, `poisson_dixon_coles`) and `FORBIDDEN_READ_TOKENS` and verify 0 matches.
- **Verification:** All 4 concept files exist in `skills/deep-analysis/wiki/concepts/` with valid OKF v0.2 headers and zero legacy or team-name contamination.

### U3. Compile 11 Bookmaker Playbooks and Wiki Index/Log

- **Goal:** Split the 11 bookmaker playbooks from `MEMORY.md` (plus deduplicated case mechanics from `references/01~03`) into 11 standalone OKF v0.2 files in `skills/deep-analysis/wiki/playbooks/`, and create `wiki/index.md` (with the active 5-match hypothesis pool) and `wiki/log.md`.
- **Requirements:** R1, R2, R5, R6, R7 (KTD3).
- **Dependencies:** U1, U2.
- **Files:**
  - `skills/deep-analysis/wiki/playbooks/01-head-fake.md` (create)
  - `skills/deep-analysis/wiki/playbooks/02-reverse-inducement.md` (create)
  - `skills/deep-analysis/wiki/playbooks/03-price-over-handicap.md` (create)
  - `skills/deep-analysis/wiki/playbooks/04-tiered-defense-mismatch.md` (create)
  - `skills/deep-analysis/wiki/playbooks/05-draw-compression-lock.md` (create)
  - `skills/deep-analysis/wiki/playbooks/06-ou-handicap-divergence.md` (create)
  - `skills/deep-analysis/wiki/playbooks/07-false-favorite-trap.md` (create)
  - `skills/deep-analysis/wiki/playbooks/08-late-whipsaw-wash.md` (create)
  - `skills/deep-analysis/wiki/playbooks/09-crushing-vig-suppression.md` (create)
  - `skills/deep-analysis/wiki/playbooks/10-multi-book-consensus-collapse.md` (create)
  - `skills/deep-analysis/wiki/playbooks/11-deep-water-resistance.md` (create)
  - `skills/deep-analysis/wiki/index.md` (create)
  - `skills/deep-analysis/wiki/log.md` (create)
- **Approach:**
  1. Create each of the 11 playbook files (`01-head-fake.md` through `11-deep-water-resistance.md`) with OKF v0.2 frontmatter (`type: Playbook`, `status: stable`, `verified: 2026-11-07`, `sources`, `related`, `not`) and standardized sections: `做市商精算机理`, `盘赔微观指纹`, `落槌与次选防线`, and `反证警戒线 (Falsifiers)`. Strip all specific team names and match codes (`周三001`, `周四009`, etc.) per `AGENTS.md` H2.
  2. Create `skills/deep-analysis/wiki/index.md` containing:
     - Directory catalog linking all 4 `concepts/*.md`, 11 `playbooks/*.md`, and 19 `raw/papers/*.calibrated.md` (with their academic audit mapping).
     - The micro-feature quick-routing table (distilled from `MEMORY.md` Category 8, mapping pan-odds anomalies to specific playbook files).
     - The active **待验证表（假设池 — 5场流转制）** containing only the currently active `⏳ 待验证` / `✅ 已转正` rows (purging all `❌ 已淘汰` and `🗄️ 已日落归档` rows per R5).
  3. Create `skills/deep-analysis/wiki/log.md` recording the initial 2026-11-07 knowledge base compilation, legacy purge summary, and active playbook baselines.
- **Patterns to follow:** Karpathy LLM Wiki `index.md` / `log.md` structure and OKF v0.2 `Playbook` schema.
- **Test scenarios:**
  - **Covers AE3 (Happy path):** Inspect `skills/deep-analysis/wiki/playbooks/` and confirm all 11 playbook `.md` files exist, each containing valid OKF v0.2 frontmatter (`type: Playbook`, `not:`) and zero historical team names or match codes (`周[一二三四五六日]\d{3}`).
  - **Edge case:** Inspect `skills/deep-analysis/wiki/index.md` and confirm it links to all 4 concept files and all 11 playbook files, and that the `待验证表` contains zero `❌ 已淘汰` or `🗄️ 已日落归档` rows.
- **Verification:** `wiki/index.md`, `wiki/log.md`, and all 11 `wiki/playbooks/*.md` files are present, cross-linked, and free of legacy or team-name tokens.

### U4. Slim `skills/deep-analysis` References and Wire `wiki/` Routing

- **Goal:** Deduplicate ~6,500+ tokens of repeated tactic prose from `skills/deep-analysis/references/01~03` into pointers to `wiki/playbooks/` and `wiki/concepts/`, bringing `references/` below 48,000 tokens and `SKILL.md` under 5,000 tokens / 200 lines so `skill-validator` passes with exit code 0.
- **Requirements:** R1, R8, R10 (KTD1).
- **Dependencies:** U2, U3.
- **Files:**
  - `skills/deep-analysis/SKILL.md` (modify)
  - `skills/deep-analysis/references/01-看数与物理基准.md` (modify)
  - `skills/deep-analysis/references/02-三盘定价.md` (modify)
  - `skills/deep-analysis/references/03-裁决与交接.md` (modify)
- **Approach:**
  1. In `skills/deep-analysis/SKILL.md`, add `wiki/index.md` to the reference table as the domain knowledge & playbook lookup layer, replace the `MEMORY.md` prohibition note with the self-contained boundary note, and trim redundant prose so `SKILL.md` is $\le 190$ lines and $< 5,000$ tokens.
  2. In `references/01-看数与物理基准.md`, keep all EvoOntology 8-batch resolution rules (`批次 A1`–`B5`), 7 zero-truncation query contracts (`ev_sql_01`–`ev_sql_08`), `severity=block` constraint checks, and Timeline First rules intact; compress repeated multi-paragraph operator narratives in `§1.7` and `§3.0.1–3.0.2` by pointing to `../wiki/concepts/01..02` and `../wiki/playbooks/01..11`.
  3. In `references/02-三盘定价.md`, keep the step 1–3 execution order, consistency scoring rubrics, RLM checklists, and trajectory checklists intact; replace the long inline expansions of Road Favorites Distribution Trap, Shallow `-0.25` dual-state examples (and strip `周三001`/`周四009` match codes per H2), High-Draw Eviction, and 4-stream collusion operators with concise rules + direct pointers to `../wiki/playbooks/01..11` and `../wiki/concepts/03..04`.
  4. In `references/03-裁决与交接.md`, keep `W1–W7` table, `Constantinou (2022) 前后台双盘绝对自洽硬契约`, 6 pre-decision questions, `announce.comprehensive_assessment`, `announce.memory_summary` YAML schema, and `finish_ontology_task` contract intact; compress repeated Draw Space Tension and deep-handicap hedge paragraphs in `§3.3 第 9 步` and `交接 1` by referencing `../wiki/playbooks/05-draw-compression-lock.md` and `../wiki/playbooks/02-reverse-inducement.md`, and replace the `MEMORY.md` reference on line 325 with `../wiki/playbooks/`.
- **Execution note:** Run `skill-validator.exe` immediately after editing `SKILL.md` and `references/01~03` to verify exact token counts and confirm `test_single_canonical_owner_for_evo_batches_and_table_headers` still passes.
- **Patterns to follow:** `skills/deep-analysis/SKILL.md` reading gate table and `test_downstream_contract.py` canonical owner assertions.
- **Test scenarios:**
  - **Covers AE1 (Happy path):** Run `C:/Users/home/bin/skill-validator.exe check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki "D:/100-工作/200-交易/倍率分析推演/skills/deep-analysis"` and confirm exit code 0, 0 errors, 0 warnings, `SKILL.md` $< 5,000$ tokens ($\le 200$ lines), and `references/` total $< 48,000$ tokens.
  - **Integration scenario:** Run `test_single_canonical_owner_for_evo_batches_and_table_headers` in `skills/match-scraper/tests/test_downstream_contract.py` and verify `01-看数与物理基准.md` remains the sole owner of `批次 A1`/`批次 B1` and `03-裁决与交接.md` remains the sole owner of `Constantinou.*双盘.*自洽硬`.
- **Verification:** `skill-validator` exits 0 with 0 warnings on `skills/deep-analysis`, and all canonical ownership assertions pass.

### U5. Relocate Cumulative Performance Ledger to `skills/post-review` and Update Pointers

- **Goal:** Move the cumulative performance tables from `MEMORY.md` to `skills/post-review/references/04-累计战绩与复盘总表.md` and update all `MEMORY.md` and `docs/论文/` references across `skills/post-review/`, `AGENTS.md`, and `STRATEGY.md`.
- **Requirements:** R5, R7, R10.
- **Dependencies:** U1, U3.
- **Files:**
  - `skills/post-review/references/04-累计战绩与复盘总表.md` (create)
  - `skills/post-review/SKILL.md` (modify)
  - `skills/post-review/references/01-论文与庄家复盘.md` (modify)
  - `skills/post-review/references/02-报告与记忆.md` (modify)
  - `AGENTS.md` (modify)
  - `STRATEGY.md` (modify)
- **Approach:**
  1. Create `skills/post-review/references/04-累计战绩与复盘总表.md` containing the clean cumulative summary tables from `MEMORY.md` lines 99–163 (`累计战绩汇总表`, `各玩法命中率`, `比分预测统计`, `串关统计`), omitting the redundant daily match-by-match prose logs (lines 164–226) that are already archived in `data/{销售日}/journal.md`.
  2. Update `skills/post-review/SKILL.md` (staying $\le 160$ lines), `references/01-论文与庄家复盘.md`, and `references/02-报告与记忆.md` (25 references total):
     - Repoint `docs/论文/manifest.json` and `docs/论文/*.calibrated.md` to `skills/deep-analysis/wiki/raw/papers/manifest.json` and `skills/deep-analysis/wiki/raw/papers/*.calibrated.md`.
     - Repoint cumulative win/loss ledger updates to `skills/post-review/references/04-累计战绩与复盘总表.md`.
     - Repoint 5-match hypothesis pool updates (`待验证表`), playbook graduations (`11大做市商战法`), and evolution logs to `skills/deep-analysis/wiki/index.md`, `skills/deep-analysis/wiki/playbooks/*.md`, and `skills/deep-analysis/wiki/log.md`.
  3. Update `AGENTS.md` (4 references, staying $\le 270$ lines) and `STRATEGY.md` to point session startup, H2 case-law storage, and post-review writeback to `skills/deep-analysis/wiki/` and `skills/post-review/references/04-累计战绩与复盘总表.md` instead of root `MEMORY.md`.
- **Patterns to follow:** `skills/post-review/SKILL.md` reference reading gate table and `AGENTS.md` single-direction pointer discipline.
- **Test scenarios:**
  - **Happy path:** Run `C:/Users/home/bin/skill-validator.exe check "D:/100-工作/200-交易/倍率分析推演/skills/post-review"` and verify exit code 0 with `04-累计战绩与复盘总表.md` included.
  - **Edge case:** Search `AGENTS.md`, `STRATEGY.md`, and `skills/` for any remaining references to `MEMORY.md` or `docs/` and confirm 0 stale path references remain.
- **Verification:** `skills/post-review` passes `skill-validator` (exit 0), `AGENTS.md` and `post-review/SKILL.md` stay within router line caps, and zero stale references to `MEMORY.md` or `docs/` remain in active instructions.

### U6. Delete Root `MEMORY.md` and `docs/` and Update Contract Tests

- **Goal:** Remove root `MEMORY.md` and `docs/` completely, update `skills/match-scraper/tests/test_downstream_contract.py` to enforce the new layout, and run full verification gates.
- **Requirements:** R4, R5, R9, R10 (KTD2).
- **Dependencies:** U1, U2, U3, U4, U5.
- **Files:**
  - `MEMORY.md` (delete)
  - `docs/` (delete remaining 14 root `.md` manuals and remove directory)
  - `skills/match-scraper/tests/test_downstream_contract.py` (modify)
- **Approach:**
  1. Delete the 14 root `.md` manuals in `docs/` and remove the now-empty `docs/` directory.
  2. Delete root `MEMORY.md`.
  3. Update `skills/match-scraper/tests/test_downstream_contract.py`:
     - Filter `SKILL_MDS` so read-only academic paper translations under `skills/deep-analysis/wiki/raw/` are excluded from operational markdown checks, while all active skill docs, `wiki/index.md`, `wiki/log.md`, `wiki/concepts/*.md`, `wiki/playbooks/*.md`, and `post-review/references/04-累计战绩与复盘总表.md` are included.
     - In `test_all_skill_markdowns_and_memory_ban_legacy_tokens`, scan `SKILL_MDS` (without `ROOT / "MEMORY.md"`) and assert that neither `ROOT / "MEMORY.md"` nor `ROOT / "docs"` exists on disk, and that `ROOT / "skills" / "deep-analysis" / "wiki" / "index.md"` and `ROOT / "skills" / "post-review" / "references" / "04-累计战绩与复盘总表.md"` exist.
- **Execution note:** Verify both `unittest` and `skill-validator` across all four skills after deleting `MEMORY.md` and `docs/`.
- **Patterns to follow:** `DownstreamContractTest` in `skills/match-scraper/tests/test_downstream_contract.py`.
- **Test scenarios:**
  - **Covers AE2 (Happy path):** Run `py -3.13 -m unittest discover -s skills/match-scraper/tests` and verify all tests in `DownstreamContractTest` pass with `MEMORY.md` and `docs/` absent from the workspace root.
  - **Error/boundary path:** Verify that if any file in `skills/deep-analysis/wiki/playbooks/` or `wiki/concepts/` introduces a forbidden token from `FORBIDDEN_READ_TOKENS` or exceeds router caps in `ROUTER_CAPS`, `DownstreamContractTest` fails immediately.
- **Verification:** Workspace root contains neither `MEMORY.md` nor `docs/`, `plan/` holds all engineering plans, and the full `unittest` suite and `skill-validator` checks pass with exit code 0.

---

## Verification Contract

- **Skill Validator Gate (`deep-analysis` with `wiki/` exemption):**
  `C:/Users/home/bin/skill-validator.exe check --allow-dirs=wiki --allow-nested-paths=wiki --exclude-token-paths=wiki "D:/100-工作/200-交易/倍率分析推演/skills/deep-analysis"`
  Must exit `0` with `0 errors, 0 warnings`, `SKILL.md` $< 5,000$ tokens, and `references/` total $< 48,000$ tokens.
- **Skill Validator Gate (`post-review`, `recommendation`, `match-scraper`):**
  `C:/Users/home/bin/skill-validator.exe check "D:/100-工作/200-交易/倍率分析推演/skills/post-review"` (and `recommendation`, `match-scraper`)
  Must exit `0`.
- **Downstream Contract & Router Cap Gate:**
  `py -3.13 -m unittest discover -s "D:/100-工作/200-交易/倍率分析推演/skills/match-scraper/tests" -p "test_*.py" -v`
  Must pass all tests (`OK`).
- **Stale Reference & H2 Hygiene Gate:**
  `rg -n "MEMORY\.md|docs/" AGENTS.md STRATEGY.md skills/ -g "!skills/deep-analysis/wiki/raw/**" -g "!skills/deep-analysis/wiki/log.md"`
  Must return `0` matches.
  `rg -n "周[一二三四五六日][0-9]{3}" skills/deep-analysis/wiki/playbooks/ skills/deep-analysis/wiki/concepts/ skills/deep-analysis/references/`
  Must return `0` matches (enforcing `AGENTS.md` H2).

---

## Definition of Done

- [ ] All 40 academic paper files (`19` PDFs, `19` `.calibrated.md`, `manifest.json`, `CALIBRATION_REPORT.json`) reside in `skills/deep-analysis/wiki/raw/papers/`.
- [ ] All 4 core concept files (`01`–`04`) and 11 bookmaker playbooks (`01`–`11`) reside in `skills/deep-analysis/wiki/concepts/` and `skills/deep-analysis/wiki/playbooks/` with valid OKF v0.2 YAML frontmatter and zero `AGENTS.md` H2 violations.
- [ ] `skills/deep-analysis/wiki/index.md` contains the full knowledge catalog, micro-feature routing table, and the cleaned active `待验证表` (5-match hypothesis pool), and `wiki/log.md` records the migration baseline.
- [ ] `skills/post-review/references/04-累计战绩与复盘总表.md` holds the clean cumulative performance tables, and `skills/post-review/` pointers are updated.
- [ ] `skills/deep-analysis/references/` total token count is $< 48,000$ tokens and `skill-validator` passes with `0 errors, 0 warnings`.
- [ ] All 13 historical plans from `docs/plans/` reside in `plan/`, `.compound-engineering/config.yaml` sets `docs_root: plan`, and root `MEMORY.md` and `docs/` are completely deleted.
- [ ] `AGENTS.md`, `STRATEGY.md`, and `skills/match-scraper/tests/test_downstream_contract.py` are updated and all `unittest` and `rg` verification gates pass.
- [ ] No temporary scripts, scratch files, or abandoned migration artifacts remain in the working tree.
