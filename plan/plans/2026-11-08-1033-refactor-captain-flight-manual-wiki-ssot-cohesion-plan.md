---
title: Captain and Flight Manual Wiki SSOT Cohesion - Plan
type: refactor
date: 2026-11-08
topic: captain-flight-manual-wiki-ssot-cohesion
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
status: active
priority: P0
owner: Home
---

# Captain and Flight Manual Wiki SSOT Cohesion - Plan

## Goal Capsule

- **Objective:** Enable the football actuarial deduction engine (`skills/deep-analysis/`) and its sibling stations (`skills/recommendation/`, `skills/post-review/`) to operate and evolve as an aviation Captain SOP (`SKILL.md` + `references/01..03.md`) paired with an onion-layered Quick Reference Handbook (`skills/deep-analysis/wiki/`), so every market-maker concept, conversion table, faction-collusion operator, and playbook exists in exactly one canonical file across the entire repository and any future overfitted threshold ("死尺子") can be repaired in one place.
- **Means:** Consolidate the four market-maker factions (`尖锐标杆 / 商业散户零售 / 欧陆体系防守哨兵 / 交易所与共识池`) and three faction-collusion operators (`掩护出货 / 共振设防 / 内幕警报`) into `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md` and wire them into `skills/deep-analysis/wiki/index.md`; strip duplicated conversion tables, playbook definitions, and operator prose from `skills/deep-analysis/references/01-看数与物理基准.md`, `02-三盘定价.md`, `03-裁决与交接.md`, `skills/recommendation/SKILL.md`, and `skills/post-review/references/04-累计战绩与复盘总表.md` in favor of one-way pointers; and enforce the single-source invariant in `skills/match-scraper/tests/test_downstream_contract.py`.
- **Product authority:** User-directed "Captain and Flight Manual (Onion & Tree QRH)" architecture and `AGENTS.md` §5.5 / §六 H2 (anti-dogma, no rigid one-strike vetoes) and H3 (Steve Jobs ultra-high cohesion, zero coupling, SSOT, modular operation).
- **Execution profile:** Multi-skill Markdown architecture refactoring and Python `unittest` contract enforcement (`execution: code` so `ce-plan` and `ce-work` run `unittest` and `skill-validator` gates).
- **Stop conditions:** Stop if any edit increases router line counts above `ROUTER_CAPS` (`AGENTS.md <= 270`, `deep-analysis/SKILL.md <= 200`, `recommendation/SKILL.md <= 200`, `post-review/SKILL.md <= 160`), alters the 40 constitutional rules in `AGENTS.md` §5.1–§5.5, creates a 5th concept file under `wiki/concepts/`, embeds historical team names or match IDs inside `skills/` (violating `AGENTS.md` H2), or executes `git commit` / `git push` without explicit user instruction.
- **Open blockers:** None.

---

## Product Contract

### Summary

Restructure `skills/deep-analysis/` and its downstream interfaces around the aviation **Captain SOP + Flight Manual (QRH)** model. `skills/deep-analysis/references/01..03.md` become pure 10-step flight-deck standard operating procedures that state *when* to inspect a market signal and point one-way to `skills/deep-analysis/wiki/`, while `skills/deep-analysis/wiki/` (`index.md` tree + 4 `concepts/` + 11 `playbooks/`) serves as the sole canonical home for every actuarial table, faction-collusion operator, playbook fingerprint, and structured `not:` anti-overfitting boundary.

### Problem Frame

Although `skills/deep-analysis/wiki/` was established as the domain knowledge base under Google OKF v0.2, a full-repository penetration scan revealed six cross-file hand-copied duplication clusters violating `AGENTS.md` H3 (SSOT):

1. The four market-maker factions (`尖锐标杆 / 商业零售 / 欧陆哨兵 / 交易所共识池`) and three faction-collusion operators (`掩护出货 / 共振设防 / 内幕警报`) had no canonical home in `wiki/`, yet were hand-copied across four files (`references/01-看数与物理基准.md`, `references/02-三盘定价.md`, `references/03-裁决与交接.md`, and `skills/recommendation/SKILL.md`).
2. The Constantinou (2022) 7-tier Asian Handicap to 1X2 fair-odds conversion table was maintained in `wiki/concepts/03-asian-handicap-and-euro-mapping.md` and copied verbatim into `references/02-三盘定价.md`.
3. The Hegarty & Whelan (2023) `De-bubbling vs Liquidation` (`38%~40%` probability dominance) rule was repeated 15 times across 7 files (`AGENTS.md`, `01`, `02`, `03`, `04-累计战绩与复盘总表.md`, `concepts/03`, and `playbooks/10`).
4. The shallow `-0.25` dual-state bifurcation (`锁平抽水 vs 受让穿出`, draw odds `<= 3.30~3.35`) was duplicated across `02`, `03`, and `04-累计战绩与复盘总表.md` alongside `wiki/playbooks/05-draw-compression-lock.md`.
5. Playbook rules for deep-handicap high-water distribution (`playbooks/07`), high-draw eviction (`playbooks/11`), injury bait (`playbooks/04`), and O/U goal caps (`playbooks/06`) were restated inline across `01`, `02`, `03`, and `04`.
6. `skills/post-review/references/04-累计战绩与复盘总表.md` maintained a prose `## 2. 策略调优记录` section that duplicated graduated playbooks and explicitly instructed agents to write rules into both `references/` and `wiki/playbooks/`.

When rules live in three to seven places at once, procedure files bloat past `skill-validator` token warnings (`12k–15k` tokens per reference file) and any post-review calibration of an overfitted threshold risks leaving stale "dead-ruler" copies active in sibling files.

### Key Decisions

- **KD1. Aviation Captain SOP vs Onion-Tree Flight Manual (QRH) separation** `(session-settled: user-directed — chosen over keeping inline rule summaries in references/01..03.md or only deleting duplicate tables: strict SOP-to-QRH pointer separation guarantees one-touch maintenance when fixing overfitted thresholds)` — `SKILL.md` and `references/01..03.md` hold only the 10-step flight sequence, checklists, and one-way pointers, while `wiki/index.md` (symptom routing tree), `wiki/concepts/01..04.md` (actuarial mechanisms), and `wiki/playbooks/01..11.md` (trap remedies and `not:` boundaries) hold all substantive domain rules. Governs R1, R4, R5, R6.
- **KD2. Cohesive integration of Faction Roles and Three Collusion Operators into `concepts/01-de-vigging-and-oo-epc.md`** `(session-settled: user-directed — chosen over creating a 5th concept file or splitting into new playbooks: keeps the 4-concept + 11-playbook footprint compact while uniting Pinnacle OO-EPC devigging with cross-faction scissors-gap operators in one place)` — House the four market-maker factions (`尖锐标杆 / 商业零售 / 欧陆哨兵 / 交易所共识池`), the Sporttery (`1129`) isolation boundary, and the three faction-collusion operators (`掩护出货 / 共振设防 / 内幕警报`, including the deep-handicap underdog upset hedge) inside `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md` and index them in `wiki/index.md`. Governs R2, R3, R8.
- **KD3. Pure statistical ledger in `04-累计战绩与复盘总表.md`** `(session-settled: user-approved — chosen over keeping a prose strategy summary in 04: eliminates the dual-track graduation sink that caused post-review to write rules into both references/ and wiki/)` — Remove `## 2. 策略调优记录` from `skills/post-review/references/04-累计战绩与复盘总表.md` so `04` remains a pure numerical ledger (`§1.1–1.4`) and all strategy graduation flows exclusively into `skills/deep-analysis/wiki/`. Governs R7.
- **KD4. Preserve constitutional principles in `AGENTS.md`** `(session-settled: user-approved — chosen over stripping AGENTS.md §5.3: AGENTS.md holds top-level identity and first principles without numeric tables, and its 40-rule count is locked by contract)` — Keep `AGENTS.md` §5.1–§5.5 intact as the commander's constitutional compass while removing tactical duplications from skill references. Governs R9.

```mermaid
flowchart TB
  subgraph Cockpit["Layer 0 & 1: Captain SOP (Workflow & Checklists Only)"]
    S0["deep-analysis/SKILL.md (5-Station Flight Deck & Read Gates)"]
    R01["references/01-看数与物理基准.md (Step 1 Data Gate & Steps 4-6 SOP)"]
    R02["references/02-三盘定价.md (Steps 1-3 AH / 1X2 / OU Inspection SOP)"]
    R03["references/03-裁决与交接.md (W1-W7 Checklists, Steps 7-10 SOP & Card v3 Schema)"]
  end

  subgraph Tree["Layer 2: QRH Symptom Routing Tree (wiki/index.md)"]
    IDX["wiki/index.md §一 Concepts | §二 Playbooks | §三 Micro-Feature Routing Tree | §四 Draft Pool"]
  end

  subgraph Core["Layer 3: Canonical Truth Core (wiki/concepts/01..04 & playbooks/01..11)"]
    C01["concepts/01: OO-EPC Devigging + 4 Factions + 3 Collusion Operators (掩护出货/共振设防/内幕警报)"]
    C02["concepts/02: 5 Time Windows + Timestamp Axiom + Δ_surge / Δ_revert"]
    C03["concepts/03: Constantinou 7-Tier AH-1X2 Table + 5 Water Tiers + De-bubbling vs Liquidation"]
    C04["concepts/04: 5 Handicap Tiers + Real vs False Handicap Taxonomy"]
    PB["playbooks/01..11: 11 Trap Playbooks + Structured OKF v0.2 not: Boundaries"]
  end

  S0 --> R01
  S0 --> R02
  S0 --> R03
  R01 -->|One-way pointer| IDX
  R02 -->|One-way pointer| IDX
  R03 -->|One-way pointer| IDX
  IDX --> C01
  IDX --> C02
  IDX --> C03
  IDX --> C04
  IDX --> PB
```

### Actors

- A1. **Captain Deduction Agent (`deep-analysis`)** — Executes the 10-step SOP in `references/01..03.md`, consults the `wiki/index.md` symptom routing tree when odds anomalies appear, loads the matched `wiki/concepts/` or `wiki/playbooks/` pages, verifies `status: stable` and structured `not:` boundaries, and seals `wiki_hits` into the `card_version: 3` contract card.
- A2. **Delivery & Sealing Agent (`recommendation`)** — Formats the 7-column delivery table (including Column 6's 4-element market read structure) by referencing the canonical operator definitions in `wiki/concepts/01-de-vigging-and-oo-epc.md` without redefining them inline.
- A3. **Post-Review & Calibration Agent (`post-review`)** — Updates numerical hit-rate and residual counters in `04-累计战绩与复盘总表.md` (§1.1–§1.4) and evolves graduated `draft` hypotheses or `Gap-3` boundary fixes in a single target file under `skills/deep-analysis/wiki/`.

### Requirements

**Onion-Tree Flight Manual (`skills/deep-analysis/wiki/`)**

- R1. `skills/deep-analysis/wiki/index.md` serves as the single onion-tree entry point for `deep-analysis`, mapping Level 1 (4 foundational concepts in `wiki/concepts/01..04.md`), Level 2 (11 tactical playbooks in `wiki/playbooks/01..11.md`), Level 3 (§三 Micro-Feature Symptom Routing Table), and Level 4 (§四 OKF `draft` residual incubation pool).
- R2. `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md` is the sole canonical owner of: (a) Goto (2026) OO-EPC devigging, margin compression, and probability dominance (`>= 38%~40%`); (b) the four market-maker factions (`尖锐标杆`、`商业散户零售`、`欧陆体系防守哨兵`、`交易所与共识池`) and the China Sporttery (`1129`) isolation rule; and (c) the three cross-faction collusion operators (`【掩护出货算子】` including the deep-handicap underdog upset hedge `Underdog Upset Hedge`, `【共振设防算子】`, and `【内幕警报算子】`), plus a structured `not:` entry preventing mechanical exclusion of the underdog win when `掩护出货算子` fires in deep handicaps.
- R3. `skills/deep-analysis/wiki/index.md` §一 summary for `concepts/01-de-vigging-and-oo-epc.md` and §三 Micro-Feature Symptom Routing Table include explicit routing rows for the three faction-collusion operators (`掩护出货 / 共振设防 / 内幕警报`) and for `De-bubbling vs Liquidation` equilibrium checks so the Captain SOP can locate them via tree lookup.

**Captain SOP Dehydration (`skills/deep-analysis/references/01..03.md`)**

- R4. `skills/deep-analysis/references/01-看数与物理基准.md` retains the Step 1 EvoOntology read gate (`1.1–1.6`), the Step 1.7 timeline-first sequence, the 3 Graphify touchpoints (`3.0.2`), and the Steps 4–6 SOP, while replacing inline definitions of the three faction-collusion operators (`掩护出货 / 共振设防 / 内幕警报`), inline `De-bubbling vs Liquidation` threshold rules, and duplicate playbook descriptions in `1.3`, `1.7`, `3.0.1`, `第 5 步`, and `第 6 步` with one-way pointers to `wiki/concepts/01..03.md` and `wiki/playbooks/`.
- R5. `skills/deep-analysis/references/02-三盘定价.md` retains the Steps 1–3 execution order, time-series trajectory checklist (`时点对齐 / 每家意图小结 / 相同时点交叉认证 / 一句话解读`), regional company combinations, change-troubleshooting checklist, RLM detection, and consistency scoring rubrics, while removing: (a) the inline 8-tier Constantinou fair-odds conversion numbers in Step 1 (`1.75 ↔ [1.18, 1.25]` through `0.00 ↔ [2.39, 2.85]`); (b) the duplicated deep-handicap distribution bullet block in Step 1; (c) the duplicated three faction-collusion operator definitions and `Underdog Upset Hedge` prose in Step 2; (d) the duplicated `De-bubbling vs Liquidation` (`38%~40%`) prose in Step 1 and Step 2; and (e) the duplicated three draw-odds market shapes (`浅盘平半博弈态`、`深盘假摔驱赶冷平通杀型`、`豪门低赔穿仓复核`) in Step 2, replacing each with a concise SOP check instruction and a one-way pointer to the canonical `wiki/` page.
- R6. `skills/deep-analysis/references/03-裁决与交接.md` retains the W1–W7 checklist table, Steps 7–10 cross-market adjudication SOP, 6 pre-decision questions, `announce.comprehensive_assessment` handoff rules (including the Constantinou front/back market consistency hard-lock), and the `card_version: 3` `announce.memory_summary` contract, while replacing the inline restatements of `De-bubbling vs Liquidation`, `平局空间张力动态审计协议` (shallow `-0.25` bifurcation and high-draw eviction), and `掩护出货算子` in Step 9 and Handoff 1 with one-way pointers to `wiki/concepts/01`, `wiki/concepts/03`, and `wiki/playbooks/05, 10, 11`.

**Downstream Station Alignment & Automated Guardrails**

- R7. `skills/post-review/references/04-累计战绩与复盘总表.md` removes `## 2. 策略调优记录` (lines 79–85) and updates its header note so `04` serves strictly as the canonical numerical ledger (`§1.1–1.4`), while `skills/post-review/references/01-论文与庄家复盘.md` and `02-报告与记忆.md` route all strategy graduations exclusively to `skills/deep-analysis/wiki/` (`index.md`, `concepts/`, `playbooks/`, `log.md`).
- R8. `skills/recommendation/SKILL.md` §2 Column 6 (`庄家诱盘破译`) retains its mandatory 4-element output template (`[初盘形态] ➔ [四流派去水对质(尖锐/零售/哨兵/共识)] ➔ [临盘水位位移Δw] ➔ [算子裁决(掩护出货/共振设防/内幕警报)]`) and CID citation rule, and points one-way to `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md` for faction and operator semantics.
- R9. `AGENTS.md` preserves all 40 constitutional wisdom items in §5.1–§5.5 and updates §5.5 (`唯一落盘出口`) so `04-累计战绩与复盘总表.md` is described strictly as the cumulative numerical ledger while strategy calibration lives in `skills/deep-analysis/wiki/`.
- R10. `skills/match-scraper/tests/test_downstream_contract.py` asserts that: (a) `concepts/01-de-vigging-and-oo-epc.md` owns the four market-maker factions and three collusion operators (`掩护出货算子`, `共振设防算子`, `内幕警报算子`); (b) `references/02-三盘定价.md` no longer contains the duplicated inline Constantinou conversion string (`球半/两球 (\`1.75\`)`) or duplicated full operator definitions; (c) `04-累计战绩与复盘总表.md` no longer contains `## 2. 策略调优记录`; and (d) all existing 77 contract tests and `skill-validator` checks pass with zero errors.

### Acceptance Examples

- AE1. **Captain SOP tree lookup during Step 2 (1X2 Analysis)**
  - **Covers R1, R2, R3, R5.**
  - **Given:** The agent is executing Step 2 in `skills/deep-analysis/references/02-三盘定价.md` and observes retail bookmakers (`365/皇冠`) dropping home-win odds while Pinnacle (`177`) devigged probability stays flat (`|ΔP_devig| < 1.0%`) and Asian Handicap water rises (`Δw > 0`).
  - **When:** `02-三盘定价.md` instructs the agent to audit cross-faction collusion via `wiki/index.md` §三.
  - **Then:** The agent follows the routing row in `wiki/index.md` §三 to `wiki/concepts/01-de-vigging-and-oo-epc.md`, applies `【掩护出货算子】` (and its deep-handicap `Underdog Upset Hedge` rule if `<= -1.0`), verifies the structured `not:` boundary, and records the hit in `wiki_hits` without needing any duplicated operator definition inside `02-三盘定价.md`.

- AE2. **Single-point repair of an overfitted threshold during Post-Review**
  - **Covers R1, R4, R5, R6, R7.**
  - **Given:** Post-match review (`post-review`) accumulates 3 recurrences of a `Gap-3` boundary issue on shallow `-0.25` draw compression and validates a refined `not:` condition across 5 out-of-sample matches.
  - **When:** `post-review` graduates the refinement into `status: stable`.
  - **Then:** Only `skills/deep-analysis/wiki/playbooks/05-draw-compression-lock.md` (and `wiki/log.md`) is edited; `references/01..03.md` and `04-累计战绩与复盘总表.md` require zero text edits because they hold no inline copies of the `-0.25` draw threshold.

### Success Criteria

- Zero cross-file duplication of the Constantinou 7-tier conversion table, the three faction-collusion operator definitions, or the graduated playbook summaries across `references/01..03.md` and `04-累计战绩与复盘总表.md`.
- Significant token reduction in `skills/deep-analysis/references/01-看数与物理基准.md`, `02-三盘定价.md`, and `03-裁决与交接.md` while keeping 100% of the 10-step SOP and W1–W7 verification gates intact.
- `py -3.13 -m unittest discover -s skills/match-scraper/tests -p "test_*.py" -v` passes 100% of tests (including new SSOT anti-duplication assertions).
- `skill-validator check skills --allow-dirs=tests,wiki --exclude-token-paths=wiki/raw,tests --only=structure,links,content` passes 4/4 skills with 0 errors.

### Scope Boundaries

- **Outside this work:** Modifying `.evoontology/versions/` JSON files or running EvoOntology evolution rounds (the ontology is already pure read-only camera in `ontology_v4`).
- **Outside this work:** Adding a 5th concept file under `skills/deep-analysis/wiki/concepts/` or a 12th playbook under `skills/deep-analysis/wiki/playbooks/`.
- **Outside this work:** Deleting or merging any of the 40 constitutional rules in `AGENTS.md` §5.1–§5.5.
- **Outside this work:** Modifying historical `data/{销售日}/journal.md` archives.

### Outstanding Questions

None — all product and architectural framing decisions are settled.

---

## Technical Plan

### Architectural Narrative

We are refactoring `skills/deep-analysis/` and its sibling station contracts (`skills/recommendation/`, `skills/post-review/`, `AGENTS.md`) into a strict four-layer **Captain SOP + Onion-Tree Flight Manual (QRH)** architecture:

1. **Layer 3 — Canonical Truth Core (`skills/deep-analysis/wiki/concepts/01..04.md` & `playbooks/01..11.md`)**:
   `concepts/01-de-vigging-and-oo-epc.md` is expanded to become the sole canonical home for the **Four Market-Maker Factions** (`① 尖锐标杆`、`② 商业散户零售`、`③ 欧陆体系防守哨兵`、`④ 交易所与共识池`), the **China Sporttery (`1129`) Isolation Iron Law**, and the **Three Cross-Faction Collusion Operators** (`【掩护出货算子】` including `Underdog Upset Hedge`, `【共振设防算子】`, and `【内幕警报算子】`), plus a structured OKF v0.2 `not:` entry guarding against mechanical exclusion of underdog wins when `掩护出货算子` triggers in deep handicaps. `concepts/02`, `concepts/03`, `concepts/04`, and `playbooks/01..11` already hold the canonical time-series windows, Constantinou 7-tier table, 5 handicap tiers, and 11 trap playbooks.
2. **Layer 2 — Onion-Tree Symptom Router (`skills/deep-analysis/wiki/index.md`)**:
   `wiki/index.md` is framed explicitly as the aviation **Quick Reference Handbook (QRH) Onion & Fault-Tree Index**. Section `§一` updates the summary of `concepts/01` to reflect faction stratification and the three collusion operators. Section `§三` (`盘赔微元特征快速路由表`) adds a 9th routing row for cross-faction scissors gaps (`商业零售单边降赔造势，但平博去水不跟且亚盘临盘抬水 Δw > 0` → `concepts/01-de-vigging-and-oo-epc.md` `掩护出货/共振设防/内幕警报`), and `wiki_scan.rows` is synchronized to `9` across `deep-analysis/SKILL.md`, `03-裁决与交接.md`, and `test_downstream_contract.py`.
3. **Layer 1 — Captain 10-Step SOP (`skills/deep-analysis/references/01..03.md`)**:
   `01-看数与物理基准.md`, `02-三盘定价.md`, and `03-裁决与交接.md` retain 100% of their operational steps, EvoOntology read gates, Graphify 3 touchpoints, W1–W7 checklists, Constantinou front/back dual-market hard-lock (`Constantinou.*双盘.*自洽硬`), 4 black-box attestation laws, and `card_version: 3` `announce` handoff schema, while stripping inline copies of the Constantinou 7-tier conversion table, the three faction-collusion operator definitions, `De-bubbling vs Liquidation` threshold prose, shallow `-0.25` bifurcation prose, deep-handicap high-water distribution blocks, high-draw eviction blocks, and O/U goal-cap blocks in favor of concise SOP check instructions and one-way Markdown links to `../wiki/`.
4. **Downstream Handoff & Single-Ledger Convergence (`04`, `recommendation/SKILL.md`, `AGENTS.md`, `test_downstream_contract.py`)**:
   `skills/post-review/references/04-累计战绩与复盘总表.md` removes `## 2. 策略调优记录` so `04` is strictly a numerical statistical ledger (`§1.1–1.4`), and `02-报告与记忆.md`, `AGENTS.md` (§2.1, §5.5), and `recommendation/SKILL.md` (§2 Column 6) are updated to point one-way to `skills/deep-analysis/wiki/`. `test_downstream_contract.py` locks these SSOT invariants so removed duplications cannot regress.

### Downstream Consumer Field Checklist (Preserved Invariants)

Before narrowing any prose in `skills/deep-analysis/references/01..03.md` or `skills/post-review/references/04-累计战绩与复盘总表.md`, the following consumer contracts and test predicates in `skills/match-scraper/tests/test_downstream_contract.py` must remain 100% intact:

| Consumer / Test Gate | Required Exact Tokens / Keys | Canonical Owner File |
| :--- | :--- | :--- |
| `test_single_canonical_owner_for_evo_batches_and_table_headers` | `1.2 官方 MCP 语义导航与 Task 轨迹`, `resolve_ontology_task`, `question_id="q_match_read_active"` | `skills/deep-analysis/references/01-看数与物理基准.md` |
| `test_single_canonical_owner_for_evo_batches_and_table_headers` | `\| 1 \| 场次/时间 \|` | `skills/recommendation/SKILL.md` |
| `test_single_canonical_owner_for_evo_batches_and_table_headers` | Regex `Constantinou.*双盘.*自洽硬`, Regex `len\(.*constraints_checked.*\)\s*==\s*.*constraints_total`, `seven_tables_zero_truncation` | `skills/deep-analysis/references/03-裁决与交接.md` |
| `test_residual_contract_card_and_post_review_taxonomy` | `card_version: 3`, `regime:`, `ah_tier_and_refund:`, `market_vector:`, `delta_p_pin:`, `revert_ratio:`, `ah_euro_gap:`, `wiki_scan:`, `wiki_hits:` | `skills/deep-analysis/references/03-裁决与交接.md` |
| `test_residual_contract_card_and_post_review_taxonomy` | `1.4 残差归因与有向残差累计汇总`, `有向残差` | `skills/post-review/references/02-报告与记忆.md` |
| `test_residual_contract_card_and_post_review_taxonomy` | `Gap-1` (and zero 7-digit matchId literals) | `skills/post-review/references/04-累计战绩与复盘总表.md` |
| `test_skill_routers_stay_thin` | `AGENTS.md <= 270`, `deep-analysis/SKILL.md <= 200`, `recommendation/SKILL.md <= 200`, `post-review/SKILL.md <= 160` | Router files |

---

### Implementation Units

#### Unit 1: Consolidate Four Market-Maker Factions & Three Collusion Operators into `wiki/concepts/01` and Wire QRH Tree in `wiki/index.md`

- **Covers:** R1, R2, R3, KD1, KD2.
- **Target files:**
  - `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md`
  - `skills/deep-analysis/wiki/index.md`
  - `skills/deep-analysis/SKILL.md`
- **Changes:**
  1. **`skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md`**:
     - Update `description` and `tags` in YAML frontmatter to include market-maker faction stratification (`faction-stratification`) and cross-faction collusion operators (`collusion-operators`), and add `levitt_2004_bookmaker` (`../raw/papers/2004_Levitt_NBER_w9422.calibrated.md`) and `kaunitz_2017_mispricing` (`../raw/papers/2017_Kaunitz_用庄家赔率寻找足球错价_arXiv_v2.calibrated.md`) to `sources:`.
     - Add a 3rd structured `not:` entry in frontmatter:
       - `term: 在深盘（<=-1.0）触发掩护出货算子时前台 1X2 双选仅配“主胜+平局”而机械排除受让方独赢`
       - `why: 深盘热门注码高度拥挤（>=85%），受让方独赢处于绝对筹码真空（<=5%），做市商掩护出货时的最大净赔付甜点包含受让方直接爆冷赢球（Levitt 2004 乘积真理）。`
       - `instead: 触发掩护出货算子时严禁首选让球优势方独赢；前后台必须满足 Constantinou 双盘自洽，后台让球落槌让负（受让赢盘），前台双选必须覆盖受让端爆冷（平局与受让方独赢）。`
     - Add `## 三、四大做市流派分工与三大机构合谋判别算子（Faction Stratification & Collusion Operators）` (renumbering existing `## 三、落槌与次选防线` to `## 四、落槌与次选防线` and `## 四、反证警戒线` to `## 五、反证警戒线`), containing:
       - **1. 四大做市流派全谱系分工（戒除平博一言堂，强制至少 2 类不同流派对质）**：
         - ① **尖锐标杆流派（Low-Margin Sharp Anchor）**：平博（Pinnacle `177/47`）、易胜博（`12`）、沙巴（IBC/SBO）——抽水极低（`2.0%~2.5%`）、欢迎职业大单套利，其 OO-EPC 去水概率位移 $\Delta P_{\text{devig}}$ 与亚盘水位位移 $\Delta w$ 代表真实资金底牌；
         - ② **商业散户零售流派（Mass-Retail Market Makers）**：皇冠（Crown `545/3`）、Bet365（`281/8`）、188Bet（`42`）、伟德（`81`）——直面全球海量散户注码，常通过单边压低热门标称赔率营造“稳胜”假象引流出货；
         - ③ **欧陆体系防守哨兵流派（European System Sentinels）**：威廉希尔（William Hill `115/9`）、立博（Ladbrokes `82`）、澳彩（Macauslot `80/1`）、SNAI（`110`）、Interwetten（`19`）、Bwin（`255`）——擅长在本土联赛与平局/受让端提前锁死赔付；
         - ④ **交易所与共识池流派（Exchange & Consensus Pool）**：必发（Betfair `2`）、香港马会（HKJC `432/48`）、Marathon、Betway、Unibet、Paddy Power、10Bet——提供市场撮合深度与特许资金池交叉印证。
         - **⚠️ 中国体彩（`1129`）物理隔离铁律**：体彩返还率约 $88\%$，不属于国际做市流派，**100% 隔离于“X 家主流机构同向下调/设防”计数分子分母之外**；唯一法定用途是与平博（`177`）比对【体彩平博剪刀差】（详见 [09-crushing-vig-suppression](../playbooks/09-crushing-vig-suppression.md) 与 [10-multi-book-consensus-collapse](../playbooks/10-multi-book-consensus-collapse.md)）。
       - **2. 三大跨流派机构合谋判别算子（Pinnacle × Retail × Sentinel 双轴测度）**：
         - ① **【掩护出货算子】（商业做热诱买 vs 尖锐冷眼旁观）**：商业零售庄（皇冠/365/188/伟德）单边大幅压低热门标称赔率造势，但欧陆哨兵（立博/威廉/澳彩）拒不跟降，尖锐标杆（平博 `177`）OO-EPC 去水绝对胜率无实质提升（$|\Delta P_{\text{devig}}| < 1.0\%$ 甚至回落，标称微降仅为抽水压缩 Margin Compression），且亚盘（`47/3`）在临盘 6 小时内水位逆势抬升（$\Delta w > 0$，挂 $\ge 0.95 \sim 1.06$ 中高水或满水） $\rightarrow$ **定性为商业庄掩护出货，严禁首选让球优势方独赢**。
           * **深盘大热客胜/受让爆冷对冲（Underdog Upset Hedge，Levitt 2004 乘积真理）**：在深盘热门局（让球 $\le -1.0$ 或 $-1.25$）中，散户筹码过度拥挤于优势方（$w_{\text{fav}} \ge 85\%$），受让方独赢处于全市场绝对筹码真空（$w_{\text{dog}} \le 5\%$）。触发【掩护出货算子】时，做市商最小净赔付落点直指受让端爆冷（受让方独赢或冷平），后台让球盘强制落槌【让负】（受让方赢盘），前台 1X2 双选必须包含受让方爆冷，严禁机械排除受让方独赢！
         - ② **【共振设防算子】（全流派真金白银封口）**：优势方虽伴随公开伤停或轮换利空，但欧陆哨兵、商业零售庄与尖锐平博同步压低赔率与亚盘贴水（$\le 0.85 \sim 0.88$），且平博 OO-EPC 去水绝对胜率实质性抬升（$\Delta P_{\text{devig}} \ge +1.5\%$）、亚盘稳守或升档 $\rightarrow$ **定性为全流派共振设防，顺庄正路打穿**（参见 [04-tiered-defense-mismatch](../playbooks/04-tiered-defense-mismatch.md)）。
         - ③ **【内幕警报算子】（暗度陈仓锁让球/防逼平）**：商业零售庄表面下调平赔引流，而欧陆哨兵锁死高平赔却在让球盘受让端/一球门槛贴极限超低水，或尖锐平博在临盘独自单边暴砸受让端且亚盘同步下砸 $\ge 0.08$ 水（或体彩关闭单固 `HAD=None`） $\rightarrow$ **定性为暗度陈仓，锁定让球不败（让平/让负）或冷平通杀**（参见 [09-crushing-vig-suppression](../playbooks/09-crushing-vig-suppression.md)）。
  2. **`skills/deep-analysis/wiki/index.md`**:
     - Update the top blockquote to frame `wiki/` as the **剥洋葱树状航空飞行手册（QRH — Quick Reference Handbook）**: Layer 0/1 Captain SOP (`SKILL.md` + `references/01..03.md`) executes the 10-step checklist and peels the onion through `wiki/index.md` (§三 Symptom Routing Tree → §一 Concepts / §二 Playbooks).
     - Update `§一` row for `concepts/01-de-vigging-and-oo-epc`: `东京大学 Goto (2026) OO-EPC 去水、抽水压缩、四大做市流派分工与三大合谋判别算子（掩护出货/共振设防/内幕警报）`.
     - Add a 9th row to `§三、盘赔微元特征快速路由表`:
       `| 商业庄单边降赔造势，但平博去水不跟 ($|\Delta P_{\text{devig}}|<1\%$) 且亚盘临盘抬水 ($\Delta w>0$) | [concepts/01-de-vigging-and-oo-epc](concepts/01-de-vigging-and-oo-epc.md) | 核对三大机构合谋算子（掩护出货 / 共振设防 / 内幕警报）与深盘爆冷对冲 |`
  3. **`skills/deep-analysis/SKILL.md`**:
     - In `**Wiki 强制触发**` (line 46), update `rows: 8` to `rows: 9` and allow `wiki_hits[].page` to reference `concepts/01..04` or `playbooks/01..11` when a routing row points to a canonical concept or playbook page.

#### Unit 2: Dehydrate Captain SOP `references/01-看数与物理基准.md` & `references/02-三盘定价.md` to Pure One-Way Pointers

- **Covers:** R4, R5, KD1, KD2.
- **Target files:**
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `skills/deep-analysis/references/02-三盘定价.md`
- **Changes:**
  1. **`skills/deep-analysis/references/01-看数与物理基准.md`**:
     - Preserve `1.1–1.6` (including `1.2 官方 MCP 语义导航与 Task 轨迹`, `resolve_ontology_task`, `question_id="q_match_read_active"`), `1.7` timeline-first steps 1–3, `3.0.2` 3 Graphify touchpoints, and Steps 4–6 execution structure.
     - In `1.7` lines 89–96 (`**四大做市流派全谱系交叉认证律**`): replace the inline definitions of the four factions and the three collusion operators (`【掩护出货算子】`, `【共振设防算子】`, `【内幕警报算子】`) with a 2-bullet SOP instruction requiring every match deduction to cross-verify at least 2 market-maker factions, isolate Sporttery (`1129`), and adjudicate `掩护出货 / 共振设防 / 内幕警报` per canonical owner [01-de-vigging-and-oo-epc](../wiki/concepts/01-de-vigging-and-oo-epc.md) §三.
     - In `3.0.1` item 3 (lines 103–105): condense `Anti-Big-Club-Bias` and `Anti-Injury-Bait` to one-line SOP check pointers to [03-asian-handicap-and-euro-mapping](../wiki/concepts/03-asian-handicap-and-euro-mapping.md) §三 and [04-tiered-defense-mismatch](../wiki/playbooks/04-tiered-defense-mismatch.md).
     - In Step 5 (line 151) and Step 6 (lines 175–188): keep the W4 mandatory checks (`首发 22 人与替补席前置核对`, `主客伤停同屏并列（W4 硬门）`, `[阵容未发布: 0行, 待开球前30-45m临盘复核]`, and the 4 intent tags `【定价已消化】/【做市借伤恐吓阻上】/【虚假题材诱下】/【真弃守出货】`), while trimming repeated `De-bubbling` threshold prose and pointing to [03-asian-handicap-and-euro-mapping](../wiki/concepts/03-asian-handicap-and-euro-mapping.md) and [04-tiered-defense-mismatch](../wiki/playbooks/04-tiered-defense-mismatch.md).
  2. **`skills/deep-analysis/references/02-三盘定价.md`**:
     - **Step 1 item 4 (lines 18–21)**: Remove the inline hand-copied 8-tier Constantinou fair-odds conversion numbers (`球半/两球 (1.75) ↔ [1.18, 1.25]` ... `平手 (0.00) ↔ [2.39, 2.85]`) and the inline `De-bubbling vs Liquidation` / `欧亚折合背离` paragraphs; replace with a concise SOP instruction to compute `ah_euro_gap` and classify `去泡沫 / 弃守 / 欧亚背离出货` against the canonical 7-tier table in [03-asian-handicap-and-euro-mapping](../wiki/concepts/03-asian-handicap-and-euro-mapping.md) §二 and [03-price-over-handicap](../wiki/playbooks/03-price-over-handicap.md) / [10-multi-book-consensus-collapse](../wiki/playbooks/10-multi-book-consensus-collapse.md).
     - **Step 1 `错盘形态` (lines 47–52)**: Remove the duplicated multi-bullet `客场热门深盘高水派发出货模型` block and replace with a one-way SOP pointer to [04-handicap-tier-taxonomy](../wiki/concepts/04-handicap-tier-taxonomy.md) and [07-false-favorite-trap](../wiki/playbooks/07-false-favorite-trap.md).
     - **Step 1 `第二块：盘口与水位组合` & `第三块` (lines 62, 66, 80)**: Trim the repeated `Probability Dominance >= 38%~40%` inline explanations to brief references to [03-asian-handicap-and-euro-mapping](../wiki/concepts/03-asian-handicap-and-euro-mapping.md) §三.
     - **Step 2 header & `第一层` (lines 150–184)**:
       - Replace the full inline definitions of the three faction-collusion operators (`① 掩护出货算子` + `Underdog Upset Hedge`, `② 共振设防`, `③ 内幕警报`, lines 150–155) with a mandatory SOP check pointing one-way to [01-de-vigging-and-oo-epc](../wiki/concepts/01-de-vigging-and-oo-epc.md) §三.
       - Replace the repeated `Levitt (2004) 客场热门与 Minimax 净赔付审计` `De-bubbling vs Liquidation` paragraph (line 161) with a concise audit step pointing to [03-asian-handicap-and-euro-mapping](../wiki/concepts/03-asian-handicap-and-euro-mapping.md) §三 and [07-false-favorite-trap](../wiki/playbooks/07-false-favorite-trap.md).
       - Replace the full inline restatement of `平局赔率三大做市形态` (`形态一：浅盘平半博弈态`、`形态二：深盘假摔驱赶冷平通杀型`、`形态三：豪门低赔穿仓复核`, lines 177–183) with a 3-point SOP trigger checklist pointing to [05-draw-compression-lock](../wiki/playbooks/05-draw-compression-lock.md), [11-deep-water-resistance](../wiki/playbooks/11-deep-water-resistance.md), and [02-reverse-inducement](../wiki/playbooks/02-reverse-inducement.md) (retaining the brief `形态二（≥3.80）` anchor needed by `03` W3).
     - **Step 2 `欧指赔率变动轨迹分析` (lines 257–264)** & **Step 3 `第五块` (lines 360–365)**: Condense the inline playbook restatements (`首发分水岭测谎`, `持久阶梯位移 vs 去泡沫回归`, `本土哨兵 vs 平博剪刀差`, `大小球卡口挤压`, `超大球对攻解构`) to concise SOP check items pointing one-way to [01-head-fake](../wiki/playbooks/01-head-fake.md), [06-ou-handicap-divergence](../wiki/playbooks/06-ou-handicap-divergence.md), [07-false-favorite-trap](../wiki/playbooks/07-false-favorite-trap.md), [09-crushing-vig-suppression](../wiki/playbooks/09-crushing-vig-suppression.md), and [10-multi-book-consensus-collapse](../wiki/playbooks/10-multi-book-consensus-collapse.md).

#### Unit 3: Dehydrate Captain SOP `references/03-裁决与交接.md` and Align Downstream Stations (`04`, `02`, `recommendation/SKILL.md`, `AGENTS.md`)

- **Covers:** R6, R7, R8, R9, KD1, KD3, KD4.
- **Target files:**
  - `skills/deep-analysis/references/03-裁决与交接.md`
  - `skills/post-review/references/04-累计战绩与复盘总表.md`
  - `skills/post-review/references/02-报告与记忆.md`
  - `skills/recommendation/SKILL.md`
  - `AGENTS.md`
- **Changes:**
  1. **`skills/deep-analysis/references/03-裁决与交接.md`**:
     - Keep W1–W7 table, Step 7 (`Constantinou (2022) 前后台双盘绝对自洽硬契约（Anti-Contradiction Hard-Lock）`), Step 8, Step 9 three-dimensional gavel template, Step 10 six pre-decision questions, `card_version: 3` YAML template (`rows: 9` in `wiki_scan`), and the 4 black-box attestation laws (`len(constraints_checked) == constraints_total`, `seven_tables_zero_truncation`).
     - In Step 9 `**废黜一票否决、深盘对冲与平局空间张力动态审计铁律**` (lines 98–106): replace the inline restatements of `De-bubbling vs Liquidation`, `冷平筹码真空通杀态`, and `浅盘平半博弈态（锁平态 / 受让穿出态）` with a concise QRH verification checklist pointing to `../wiki/index.md` §三 and [05-draw-compression-lock](../wiki/playbooks/05-draw-compression-lock.md), [10-multi-book-consensus-collapse](../wiki/playbooks/10-multi-book-consensus-collapse.md), and [11-deep-water-resistance](../wiki/playbooks/11-deep-water-resistance.md).
     - In Handoff 1 `次选` bullets (lines 142–146): keep the `【前后台双盘绝对自洽硬契约（Constantinou 2022 Hard-Lock）】` intact, and condense the `【深盘低赔热门大热出货必防客胜爆冷】` (`掩护出货算子`) and `【生死盘（-0.5）防通杀律】` bullets to reference [01-de-vigging-and-oo-epc](../wiki/concepts/01-de-vigging-and-oo-epc.md) §三 and [04-handicap-tier-taxonomy](../wiki/concepts/04-handicap-tier-taxonomy.md) without re-explaining the operator formula inline.
     - Update `wiki_scan.rows` from `8` to `9` in lines 202 and 334, and allow `wiki_hits` in line 393 to reference `concepts/01..04` or `playbooks/01..11`.
  2. **`skills/post-review/references/04-累计战绩与复盘总表.md`**:
     - Update the top blockquote (line 6) to state that `04` is the sole canonical numerical ledger (`§1.1–1.4`), while all abstract market-making concepts, playbooks, and `draft` residual hypotheses live exclusively in `skills/deep-analysis/wiki/`.
     - Delete `## 2. 策略调优记录（满 20 场滚动沉淀，仅留抽象机制）` and its 4 numbered prose items (lines 79–86).
  3. **`skills/post-review/references/02-报告与记忆.md`**:
     - In `### 步骤 6：策略复盘` (line 22) and `### 步骤 8：写入记忆` (line 118): remove instructions to write `策略调优记录` into `references/04-累计战绩与复盘总表.md`; route strategy observations to the review report (`🔧 策略观察`) and route validated playbook/boundary updates exclusively to `skills/deep-analysis/wiki/` (`index.md`, `playbooks/`, `log.md`).
  4. **`skills/recommendation/SKILL.md`**:
     - In `§2` Column 6 (`庄家诱盘破译`, line 65): keep the mandatory 4-element template (`[初盘形态] ➔ [四流派去水对质(尖锐/零售/哨兵/共识)] ➔ [临盘水位位移Δw] ➔ [算子裁决(掩护出货/共振设防/内幕警报)]`) and append a one-way pointer: `（四大流派分工与三大合谋算子唯一定义见 skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md §三）`.
     - In `§3.4` item 5 (`Wiki 知识路由硬校验`, line 123): allow `wiki_hits[].page` to point to `skills/deep-analysis/wiki/concepts/` or `skills/deep-analysis/wiki/playbooks/` (`status: stable` and `not_check: "passed"`).
  5. **`AGENTS.md`**:
     - Preserve all 40 constitutional wisdom items in `§5.1–§5.5` (16 + 10 + 7 + 4 + 3 = 40).
     - In `§2.1` item 3 (line 72) and `§5.5` bullet 1 (`唯一落盘出口`, line 219): update the description of `skills/post-review/references/04-累计战绩与复盘总表.md` from `累计战绩与策略调优` to `累计战绩与残差统计总表`, noting that strategy calibration and playbooks live in `skills/deep-analysis/wiki/`.

#### Unit 4: Enforce Captain-QRH SSOT Guardrails in `test_downstream_contract.py` & Verify Full Suite

- **Covers:** R10, AE1, AE2.
- **Target files:**
  - `skills/match-scraper/tests/test_downstream_contract.py`
- **Changes:**
  1. Update `test_wiki_okf_v02_conformance` in `skills/match-scraper/tests/test_downstream_contract.py` (line 219) to expect `9` routing rows in `wiki/index.md` §三 (`self.assertEqual(len(sec3_rows), 9, ...)`).
  2. Add `test_captain_sop_and_qrh_wiki_ssot_cohesion(self)` to `DownstreamContractTest`:
     - Assert `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md` is the canonical owner of the four market-maker factions (`尖锐标杆`, `商业散户零售`, `欧陆体系防守哨兵`, `交易所与共识池`) and the three collusion operators (`【掩护出货算子】`, `【共振设防算子】`, `【内幕警报算子】`, `Underdog Upset Hedge`).
     - Assert `skills/deep-analysis/wiki/concepts/03-asian-handicap-and-euro-mapping.md` is the sole owner of the Constantinou 7-tier conversion table, and `skills/deep-analysis/references/02-三盘定价.md` no longer contains inline conversion tier strings (`球半/两球 (\`1.75\`)` or `一球/球半 (\`1.25\`)`).
     - Assert `skills/deep-analysis/references/01-看数与物理基准.md`, `02-三盘定价.md`, and `03-裁决与交接.md` point one-way to `../wiki/concepts/01-de-vigging-and-oo-epc.md` and `../wiki/concepts/03-asian-handicap-and-euro-mapping.md`.
     - Assert `skills/post-review/references/04-累计战绩与复盘总表.md` no longer contains `## 2. 策略调优记录` and `skills/post-review/references/02-报告与记忆.md` no longer instructs writing `策略调优记录` into `04-累计战绩与复盘总表.md`.

---

### Verification Gates

1. **Unit & Contract Test Suite Gate**:
   - Command: `py -3.13 -m unittest discover -s skills/match-scraper/tests -p "test_*.py" -v`
   - Expected: 78/78 tests pass (`OK`), including `test_captain_sop_and_qrh_wiki_ssot_cohesion` and `test_wiki_okf_v02_conformance`.
2. **Official Skill Validator Gate**:
   - Command: `skill-validator check skills --allow-dirs=tests,wiki --exclude-token-paths=wiki/raw,tests --only=structure,links,content`
   - Expected: 4/4 skills pass with `0 errors`, all relative Markdown links across `references/` and `wiki/` resolve cleanly, and reference token counts in `skills/deep-analysis/references/` drop measurably.
3. **Router Cap & Constitutional Rule Count Gate**:
   - Verify `AGENTS.md` stays `<= 270` lines and retains all 40 constitutional rules in `§5.1–§5.5`, `deep-analysis/SKILL.md <= 200` lines, `recommendation/SKILL.md <= 200` lines, and `post-review/SKILL.md <= 160` lines.
