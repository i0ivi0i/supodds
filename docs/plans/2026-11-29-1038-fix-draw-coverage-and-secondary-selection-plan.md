---
title: Draw Coverage Alert, Venn-Abers Runner-Up Diagnostics, and Secondary-Pick Cross-Market Discipline - Plan
type: fix
date: 2026-11-29
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Draw Coverage Alert, Venn-Abers Runner-Up Diagnostics, and Secondary-Pick Cross-Market Discipline - Plan

## Goal Capsule

- **Objective**: Ensure pre-match Stage 2 analysis surfaces draw under-coverage, calibrated Venn-Abers runner-up dominance, and cross-market draw protection when selecting `1x2_secondary` on Asian-Handicap-underdog fixtures, eliminating preventable dual-pick draw misses without loosening `1x2_primary` protection or blindly forcing draws on genuine away-win upsets.
- **Means**: Execute 4 dependency-ordered units (`U1`–`U4`) anchored by `KTD1`–`KTD4`: replace the arbitrary `-0.15` Mondrian draw alert offset with a one-sided binomial z-test and emit parameter-free Venn-Abers runner-up diagnostics in `MCP/supodds-mcp` (`KTD1`, `KTD2`), codify AH-underdog × O/U secondary-pick intersection and `Draw_Vacuum` rules in the canonical Wiki SSOT owners (`KTD3`), wire thin inline advisory pointers into Stage 2 Step 9 (`KTD4`), and validate with unit tests, OKF strict validation, and isolated zero-cheating blind replay including a negative control (`U4`).
- **Authority & Boundaries**: Planning-only until user authorizes execution (`AGENTS.md §2.2 #7`). Zero changes to `.evoontology` ontology JSONs (`Eye & Camera Invariant`), zero changes to Scrapling spider or historical settled ledgers, zero revival of paused independent Poisson or Crown correct-score scraping, and zero Git commits or pushes without explicit user instruction (`AGENTS.md §2.2 #5`).
- **Stop Conditions**: Halt and escalate if (a) existing unit suites regress (`MCP/supodds-mcp/tests`: 44 passing; repo `tests/`: 29 passing; combined 73 passing), (b) OKF strict validation (`validate.py --strict`) reports any error or warning across `skills/deep-analysis/wiki/`, (c) any rule introduces team names, 7-digit fixture IDs, ungrounded magic numbers, or single-metric hard 1X2 vetoes (`AGENTS.md §6 H2`), or (d) `skills/deep-analysis/SKILL.md` exceeds `120` lines or any existing `pack_card.py`, `recommendation/SKILL.md`, or `settle_day.py` consumer field is renamed or broken.
- **Execution Profile**: `code` (`MCP/supodds-mcp` conformal engine refinement + `skills/deep-analysis` SSOT Wiki/Skill updates + unit tests + OKF strict validation + isolated zero-cheating blind A/B replay).

---

## Product Contract

### Summary

This plan closes three interlocking root causes behind Stage 2 dual-pick draw misses when the analyst's Asian Handicap defense (`picks.ah`) already stands on the underdog side: a magic-number Mondrian draw alert threshold that missed a 23.3pp draw under-coverage gap, unconsumed Venn-Abers calibrated runner-up signals that explicitly ranked Draw above Away, and missing cross-market secondary-pick rules that let an over-generalized "high O/U line = no draw" habit override cooling Under water and `Draw_Vacuum` (`>= 4.00`) warnings.

### Problem Frame

Forensic audit of two settled 2026-11-28 fixtures (`周六017` and `周六018`) across SQLite DBs, EvoOntology receipts, Worker transcripts, `MCP/supodds-mcp/engines/conformal.py`, and legacy manuals ruled out Scrapling data errors and EvoOntology reading errors, isolating four concrete defects:

1. **Arbitrary Mondrian Draw Alert Blind Spot**: In `MCP/supodds-mcp/engines/conformal.py`, `draw_under_coverage_alert` compared `cls_cov["D"]` against `1.0 - alpha_t - 0.15`. With `n_D = 21` and `alpha_t = 0.14`, empirical draw coverage fell to `71.43%` (while Home stood at `94.44%` and Away at `94.74%`, a 23pp class-conditional deficit), yet `0.7143 >= 0.7100` missed the alert by `0.43pp` and silently skipped Step 9 cold-draw review.
2. **Unconsumed Venn-Abers Calibrated Runner-Up Reversal**: On `周六018`, `conformal_predict_1x2` returned Venn-Abers calibrated intervals `D[0.268, 0.286]` vs `A[0.080, 0.200]` (Draw's calibrated lower bound exceeded Away's calibrated upper bound by `+6.8pp`), yet raw-probability LAC emitted `prediction_set: ["H", "A"]`. Because `venn_abers` did not expose runner-up dominance/reversal diagnostics and `skills/deep-analysis/SKILL.md` only checked `top1` overlap, the analyst copied `[H, A]` and discarded Draw.
3. **Cross-Market Secondary-Pick Blind Spot & Over-Goals Over-Generalization**: Both cards correctly backed the Asian Handicap underdog (`主 +0.5` and `客 +0.75`) and explicitly predicted draw failure in `premortem`, yet dropped Draw from `1x2_secondary`. On `周六017`, Step 3 read 6/7 O/U books pushing Over to full water (`1.00–1.04`) and picked Under 3.0, yet Step 9 used the raw `3.0` line to exclude Draw. On `周六018`, the legacy shallow-handicap (`0.0/-0.25`) over-goals two-way split was misapplied to a `-0.75` full-water match with `4.52` `Draw_Vacuum`, ignoring `2:2` high-scoring draw compatibility.
4. **Missing Legacy Wisdom**: Compared against prior manuals, the streamlined v3 rules preserved primary-unbinding guards (`argmax P`) but left `1x2_secondary` selection under-specified, dropping explicit `Draw_Vacuum` (`>= 4.00`) secondary confrontation and AH × O/U secondary-pick intersection checks.

### Key Decisions

- KD1. **Fix draw coverage alerting, Venn-Abers runner-up consumption, and secondary-pick cross-market discipline while leaving `1x2_primary` unbinding thresholds unchanged** `(session-settled: user-approved — chosen over relaxing argmax P primary locks: closes systemic dual-pick draw misses without risking primary hit-rate regression on favorite wins)`. Governs R1, R2, R3, R4, R5.
- KD2. **Keep conformal and Venn-Abers signals strictly advisory and zero-magic-number** `(session-settled: user-approved — chosen over hard-coded overrides or arbitrary offsets: uses standard one-sided binomial z-testing and parameter-free interval dominance to trigger structured three-way confrontation, never mechanical flips)`. Governs R1, R2, R5.
- KD3. **Validate with isolated zero-cheating blind replay including a negative-control away-win upset** `(session-settled: user-approved — chosen over testing only the two draw fixtures: proves the fix captures genuine draw vacuums without over-correcting away-win upsets into forced draws)`. Governs R6.

### Requirements

**Statistical Conformal & Venn-Abers Diagnostics (`MCP/supodds-mcp`)**

- R1. `ConformalEngine.predict_1x2` must replace the hardcoded `-0.15` Mondrian draw alert offset with a standard one-sided binomial score z-test against the active ACI nominal coverage $p_0 = 1 - \alpha_t$ when `cls_counts["D"] >= min_class_cal` and `cls_counts["D"] > 0` and `cls_cov["D"] is not None`: trigger `draw_under_coverage_alert = True` when $z_D = (\widehat{\text{Cov}}(D) - p_0) / \sqrt{p_0(1 - p_0)/n_D} \le -\Phi^{-1}(0.95)$ (`-1.644854`), and expose `draw_under_coverage_z` inside the `mondrian` output block (including `"draw_under_coverage_z": None` in the `insufficient_calibration` early return).
- R2. When `venn_abers.status == "ok"`, `ConformalEngine.predict_1x2` must emit parameter-free runner-up diagnostics comparing the two non-`top1` classes (`runner_up_class`, `runner_up_strict_dominance`, `runner_up_overlap`, and `runner_up_vs_raw_second_reversal`) strictly as additive keys (defaulting to `None` in `_unready_venn_abers`) without altering LAC `prediction_set`, existing `venn_abers` keys, or `pack_card.py` schema compatibility.

**SSOT Cross-Market Secondary-Pick & Draw_Vacuum Discipline (`skills/deep-analysis`)**

- R3. Canonical playbook SSOT (`skills/deep-analysis/wiki/playbooks/price-over-handicap.md` and `skills/deep-analysis/wiki/playbooks/reverse-inducement.md`, referenced by `false-favorite-trap.md`) must define the **AH-underdog × O/U secondary-pick confrontation rule**: when `picks.ah` backs the underdog (`+0.5/+0.75/+1.25`) while `1x2_primary` stays on the favorite, choosing `1x2_secondary` between `平` and `受让胜` must enforce Step 3 O/U consistency (a raw `>= 3.0` O/U line cannot exclude `平` when Step 3 O/U water cools toward Under), restrict "over-goals two-way split" to shallow `0.0/-0.25` lines without `Draw_Vacuum`, and require explicit `Draw_Vacuum` (`O_D >= 4.00`) high-scoring draw (`2:2`) confrontation even on `>= 3.25` open-goal lines.
- R4. Canonical conformal evaluation SSOT (`skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md`) must document the one-sided $\alpha=0.05$ binomial z-test replacing `-0.15` and the advisory role of Venn-Abers runner-up dominance/reversal (prohibiting mechanical copying of raw LAC `[H, A]` when calibrated Venn-Abers strictly favors `D` over `A` without explicit cross-market refutation).
- R5. `skills/deep-analysis/SKILL.md` Step 9 must carry a compact inline pointer wiring R1–R4 into Stage 2 execution while keeping `SKILL.md <= 120` lines (`tests/test_pack_card.py:502-508`), without duplicating playbook prose (`AGENTS.md §6 H3/H4`), without lowering `1x2_primary` unbinding thresholds, and without modifying `pack_card.py` or `recommendation/SKILL.md` consumer fields.

**Zero-Cheating Verification & Regression Guard**

- R6. Verification must run isolated zero-cheating blind subagent replays strictly using pre-match `.db` snapshots (`cutoff_time = 2026-11-28T20:24:24+08:00`, scratch output directory, explicit read-blocklist excluding post-match files/plans/logs, zero score/result leakage, `interrupted` M1 task cleanup and `.evoontology` pointer restore) on both target draw fixtures (`3003964`, `3018883`) and a negative-control away-win upset (`3003966`) to confirm draw confrontation works without falsely flipping away-win secondary picks to Draw.

### Acceptance Examples

- AE1. **Mondrian Binomial Z-Test Catches Real Deficit Without False Alarm (`Covers R1`)**
  - **Given:** Historical causal ledger with `n_D = 21`, `k_D = 15` (`71.43%`), `alpha_t = 0.14` (`p_0 = 0.86`) vs a healthy ledger with `n_D = 24`, `k_D = 20` (`83.33%`), `alpha_t = 0.10` (`p_0 = 0.90`).
  - **When:** `conformal_predict_1x2` runs on each ledger.
  - **Then:** The `15/21` state emits `draw_under_coverage_z <= -1.6449` and `draw_under_coverage_alert == True`; the `20/24` healthy state emits `draw_under_coverage_z > -1.6449` and `draw_under_coverage_alert == False`.
- AE2. **Venn-Abers Runner-Up Reversal Distinguishes Draw-Dominant From Away-Dominant Fixtures (`Covers R2, R6`)**
  - **Given:** Pre-match `2026-11-28T20:24:24+08:00` causal ledger (`n_cal = 76`).
  - **When:** `conformal_predict_1x2` evaluates `3018883` (`[0.5386, 0.2110, 0.2504]`) vs negative control `3003966` (`[0.4194, 0.2535, 0.3271]`).
  - **Then:** `3018883` reports `runner_up_class == "D"`, `runner_up_strict_dominance == True` (`D[0.268,0.286] > A[0.080,0.200]`), and `runner_up_vs_raw_second_reversal == True`; `3003966` reports `runner_up_class == "A"`, `runner_up_strict_dominance == False`, and `runner_up_vs_raw_second_reversal == False`.
- AE3. **Step 3 / Step 9 O/U Consistency on AH-Underdog Fixtures (`Covers R3, R5`)**
  - **Given:** A fixture where `picks.ah` stands on `+0.5` full-water underdog protection and Step 3 O/U water cools toward Under (`1.00–1.04` Over vs `0.85–0.88` Under on `3.0`).
  - **When:** Stage 2 executes Step 9 secondary-pick selection.
  - **Then:** The card cannot cite the raw `3.0` O/U line to exclude `平` and explicitly confronts `平` vs `主胜` under the triggered `draw_under_coverage_alert`.

### Success Criteria

- `MCP/supodds-mcp/tests` passes with zero regressions (`44` baseline + `>= 6` new tests = `>= 50` passing); repo `tests/` passes all `29` existing tests (including `SKILL.md <= 120` lines).
- OKF strict validation passes with `0` errors and `0` warnings across `skills/deep-analysis/wiki/`.
- Pre-change failing grep gates (`G1`, `G4b`, `G5`) flip from FAIL to PASS across `conformal.py`, the 4 Wiki SSOT files, and `SKILL.md`.
- Zero-cheating isolated blind replays confirm `3003964` and `3018883` eliminate the Step 3/9 O/U contradiction and raw-LAC blind copy while `3003966` (negative control) preserves non-draw secondary/underdog differentiation, with `.evoontology` cleanly restored afterward.

### Scope Boundaries

- **In Scope**: `MCP/supodds-mcp/engines/conformal.py`, `MCP/supodds-mcp/tests/test_server.py`, `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md`, `skills/deep-analysis/wiki/playbooks/price-over-handicap.md`, `skills/deep-analysis/wiki/playbooks/reverse-inducement.md`, `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`, `skills/deep-analysis/SKILL.md`, Graphify incremental sync, and isolated scratch blind replay verification.
- **Considered and Not Built (Non-Goals)**:
  - **Modifying LAC `prediction_set` to use Venn-Abers probabilities instead of OO-EPC**: Rejected because LAC finite-sample exchangeability guarantees (`Sadinle et al., 2019`) require applying the same scoring function used on the calibration ledger; replacing `lac_set` inputs breaks ACI coverage validity. Revisit only if a full Venn-Abers-scored calibration ledger is backfilled separately.
  - **Resurrecting Crown correct-score scraping or independent Poisson modeling**: Excluded per standing user decision (`AGENTS.md §5.1 #16`) and scope confirmation.
  - **Changing `pack_card.py` YAML schema or `recommendation/SKILL.md` parlay rules**: Not needed because all new `supodds-mcp` fields are additive diagnostics consumed during Step 9 reasoning; existing `conformal` YAML fields (`mondrian_draw_alert`, `venn_abers_p_range`, `venn_abers_overlap`) already carry the persisted summary cleanly without schema churn.

#### Deferred to Follow-Up Work

- Live MCP stdio reload check for `supodds-mcp` if the host caches the prior Python process across edits (verified before running `U4` blind replays).
- EvoOntology 70/30 evolution session (`129/30` trajectories currently due) remains separate from this fix plan.

---

## Planning Contract

### H1 External Prior-Art Comparison & Trade-Offs

| Reference Project / Literature | Scenario | Adoptable Insight | Not Applicable Here | Final Trade-Off |
| :--- | :--- | :--- | :--- | :--- |
| **Vovk et al. (2005) Mondrian CP & Ding et al. (2023) Class-Conditional CP** (`awesome-conformal-prediction` / `MAPIE`) | Minority-class coverage deficit under marginal conformal guarantees (`K=3` Draw under-coverage) | Monitor class-conditional coverage against target $1-\alpha_t$ with finite-sample binomial variance rather than arbitrary fixed margins | Full per-class Mondrian quantile split $\hat{q}_D$ requires large $n_D$ (`>= 100`) and destabilizes LAC set sizes at `n_D = 21` | Keep marginal LAC `prediction_set` stable; replace `-0.15` magic constant with one-sided $\alpha=0.05$ binomial score z-test (`z <= -1.6449`) |
| **Vovk & Petej (2014) & `venn-abers` (Petej / Manokhin)** | Multiclass 1-vs-rest calibrated probability intervals in sports outcome forecasting | Use parameter-free interval dominance (`lo_a > hi_b`) to detect calibrated ranking reversals between non-top1 outcomes | Multi-class Venn-Abers probability normalization (`p0/(1-p0+p1)`) alters OO-EPC probability sovereignty and mixes calibration with market pricing | Keep OO-EPC as probability anchor; expose additive parameter-free runner-up interval comparison (`runner_up_class`, `runner_up_strict_dominance`, `runner_up_vs_raw_second_reversal`) strictly as advisory confrontation signals |

### Key Technical Decisions

- KTD1. **One-Sided Binomial Score Z-Test for Mondrian Draw Under-Coverage** `(session-settled: user-approved — chosen over fixed -0.15 offset or full Mondrian per-class quantile split: eliminates magic numbers while scaling smoothly with n_D without destabilizing LAC sets; instantiates KD1, KD2 across R1)`. Compute `se = sqrt(p0 * (1 - p0) / n_D)` where `p0 = 1.0 - alpha_t`, `z_D = (cov_D - p0) / se`, and fire `draw_under_coverage_alert` iff `n_D >= min_class_cal`, `n_D > 0`, `cls_cov["D"] is not None`, `0 < p0 < 1`, and `z_D <= -1.644854` (exact standard normal quantile $\Phi^{-1}(0.05)$). Expose `draw_under_coverage_z` (rounded to 4 decimals, or `None` when `n_cal < min_cal` or `n_D < min_class_cal`) in both `mondrian` return blocks.
- KTD2. **Parameter-Free Venn-Abers Runner-Up Diagnostics Inside `venn_abers`** `(session-settled: user-approved — chosen over modifying LAC prediction_set or adding new card YAML keys: preserves LAC mathematical validity and zero pack_card.py schema churn; instantiates KD2 across R2)`. Using the two non-`top1` classes `others`, rank them by calibrated midpoint `(lo + hi) / 2` (tie-breaking by `hi`, then raw `norm_probs`) to emit `runner_up_class`, `runner_up_strict_dominance` (`lo_runner > hi_third + 1e-12`), `runner_up_overlap` (`lo_runner <= hi_third + 1e-12`), and `runner_up_vs_raw_second_reversal` (`runner_up_class != raw_second_class`). All four fields default to `None` when `venn_abers.status == "unready"`.
- KTD3. **Single-Owner Playbook Rules for AH-Underdog Secondary Selection & `Draw_Vacuum`** `(session-settled: user-approved — chosen over expanding SKILL.md with duplicated paragraphs: honors H3 SSOT and H4 context economy; instantiates KD1 across R3, R4)`. Place the full AH-underdog × O/U secondary-pick intersection rule in `skills/deep-analysis/wiki/playbooks/price-over-handicap.md` §三, the `Draw_Vacuum` (`O_D >= 4.00`) secondary non-exclusion & high-scoring `2:2` compatibility guard in `skills/deep-analysis/wiki/playbooks/reverse-inducement.md` §三, and cross-link from `false-favorite-trap.md` §四 and `conformal-prediction-and-venn-abers.md`.
- KTD4. **Thin Inline Step 9 Pointer Wiring in `skills/deep-analysis/SKILL.md`** `(session-settled: user-approved — chosen over adding new Stage 2 tool calls or pack_card.py hard locks: keeps per-match tool budget <= 25, SKILL.md <= 120 lines, and avoids single-metric hard vetoes; instantiates KD1, KD2 across R5)`. Edit `SKILL.md:105` (Step 9 `关键点`) inline without adding new lines so the analyst executes `平 vs 受让胜` secondary confrontation whenever `picks.ah` backs the underdog, `mondrian.draw_under_coverage_alert == true`, or `venn_abers.runner_up_class == "D"` with `runner_up_vs_raw_second_reversal == true`.

### High-Level Technical Design

```mermaid
flowchart TB
  A[OO-EPC 8-Book Devig] --> B[supodds-mcp: conformal_predict_1x2]
  B --> C1[Mondrian Binomial Z-Test<br/>p0 = 1 - alpha_t, z <= -1.6449]
  B --> C2[Venn-Abers Runner-Up Algebra<br/>strict_dominance & raw_second_reversal]
  C1 --> D[Stage 2 Step 9: Secondary Confrontation<br/>Draw vs Underdog Win]
  C2 --> D
  E[Step 1/3 Cross-Market State<br/>AH Underdog + O/U Water Trend + Draw_Vacuum >= 4.00] --> D
  D --> F{Cross-Market Refutation?}
  F -->|Cooling O/U or VA D>A or Draw_Vacuum| G[Retain Draw in 1x2_secondary<br/>Consistent with AH+]
  F -->|Strong Away Drift + VA A>=D + No Vacuum| H[Retain Underdog Win in 1x2_secondary<br/>Negative Control Preserved]
```

### System-Wide Impact

- **MCP Consumer Compatibility**: `pack_card.py`, `recommendation/SKILL.md`, and `settle_day.py` read existing keys (`mondrian.draw_under_coverage_alert`, `venn_abers.top1_lo_vs_other_max_hi_overlap`, `venn_abers.intervals_1x2`) unchanged; additive keys (`draw_under_coverage_z`, `runner_up_*`) are backward-compatible.
- **Knowledge Graph**: Updating `skills/deep-analysis/SKILL.md`, four Wiki files, and two `supodds-mcp` Python files (`7` files total) requires an incremental Graphify refresh in `U4` (`AGENTS.md §8`).

---

## Implementation Units

### U1. Upgrade Mondrian Draw Alert & Venn-Abers Runner-Up Diagnostics in `supodds-mcp`

- **Goal**: Replace the `-0.15` magic offset with a one-sided binomial score z-test and expose parameter-free Venn-Abers runner-up dominance/reversal fields in `conformal_predict_1x2`.
- **Requirements**: R1, R2 (`KTD1`, `KTD2`)
- **Dependencies**: None
- **Files**:
  - `MCP/supodds-mcp/engines/conformal.py` (modify)
  - `MCP/supodds-mcp/tests/test_server.py` (modify)
- **Approach**:
  1. In `ConformalEngine._unready_venn_abers`, initialize `runner_up_class`, `runner_up_strict_dominance`, `runner_up_overlap`, and `runner_up_vs_raw_second_reversal` to `None`.
  2. In `ConformalEngine.predict_1x2` (`insufficient_calibration` early return at `conformal.py:255-259`), emit `"draw_under_coverage_z": None` inside `mondrian` for full schema symmetry.
  3. In `ConformalEngine.predict_1x2` (`mondrian` block at `conformal.py:281-285,327-331`), guard `cls_counts["D"] >= min_class_cal and cls_counts["D"] > 0 and cls_cov["D"] is not None and 0.0 < p0 < 1.0` where `p0 = 1.0 - alpha_t`, compute `se = math.sqrt(p0 * (1.0 - p0) / cls_counts["D"])`, emit `draw_under_coverage_z = round((cls_cov["D"] - p0) / se, 4)`, and set `draw_under_coverage_alert = bool(z_d <= -1.644854)` (`None` / `False` otherwise).
  4. In `ConformalEngine.predict_1x2` (`venn_abers` block when `n_cal >= min_venn_abers`), rank the two non-`top1` classes by midpoint `(lo + hi) / 2` (tie-breaking by `hi`, then raw `norm_probs`) and compute `runner_up_class`, `runner_up_strict_dominance`, `runner_up_overlap`, and `runner_up_vs_raw_second_reversal` per `KTD2`.
- **Patterns to follow**: Existing pure-stdlib implementation style in `MCP/supodds-mcp/engines/conformal.py` and `unittest` cases in `MCP/supodds-mcp/tests/test_server.py`.
- **Test scenarios**:
  - `Covers AE1.` Happy path deficit: ledger with `n_D = 21`, `k_D = 15` (`71.43%`), `alpha_t = 0.14` yields `draw_under_coverage_alert == True` and `draw_under_coverage_z <= -1.6449`.
  - `Covers AE1.` Healthy draw coverage: ledger with `n_D = 24`, `k_D = 20` (`83.33%`), `alpha_t = 0.10` yields `draw_under_coverage_alert == False` and `draw_under_coverage_z > -1.6449`.
  - Edge case small sample & insufficient calibration: `n_D = 14 < min_class_cal` and `n_cal < min_cal` both yield `draw_under_coverage_alert == False` and `draw_under_coverage_z is None`.
  - `Covers AE2.` Venn-Abers runner-up reversal: ledger where calibrated `D` lower bound exceeds `A` upper bound despite raw `p_A > p_D` yields `runner_up_class == "D"`, `runner_up_strict_dominance == True`, `runner_up_overlap == False`, `runner_up_vs_raw_second_reversal == True`.
  - `Covers AE2.` Negative control non-reversal: ledger where calibrated `A` remains above `D` yields `runner_up_class == "A"` and `runner_up_vs_raw_second_reversal == False`.
  - Edge case unready Venn-Abers: `n_cal < 50` returns `None` for all four `runner_up_*` keys.
- **Verification**: Full `MCP/supodds-mcp/tests` suite passes (`>= 50` tests, `0` failures); `0.15` magic constant no longer exists in `conformal.py`.

### U2. Codify SSOT Secondary-Pick Intersection, `Draw_Vacuum`, and Conformal Boundaries in Wiki

- **Goal**: Update the four canonical Wiki cards so the mathematical z-test, Venn-Abers runner-up advisory, AH-underdog × O/U secondary intersection, and `Draw_Vacuum` non-exclusion rules live in their exact SSOT homes.
- **Requirements**: R3, R4 (`KTD1`, `KTD2`, `KTD3`)
- **Dependencies**: U1
- **Files**:
  - `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/price-over-handicap.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/reverse-inducement.md` (modify)
  - `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md` (modify)
- **Approach**:
  1. In `conformal-prediction-and-venn-abers.md` (`not: #2`, `§1 #3`, `§2`), replace the `(1-α_t - 0.15)` mention with the one-sided $\alpha=0.05$ binomial z-test (`z_D <= -1.6449`) and document `runner_up_strict_dominance` / `runner_up_vs_raw_second_reversal` as advisory secondary-pick confrontation triggers (prohibiting mechanical copying of raw LAC `[H, A]` over calibrated `D > A` without cross-market refutation).
  2. In `price-over-handicap.md` (`§三 落槌与次选防线`), add the **AH-underdog × O/U secondary-pick intersection rule**: when `picks.ah` backs the underdog (`+0.5/+0.75/+1.25`) while `1x2_primary` stays on the favorite, Step 9 must explicitly align `1x2_secondary` with Step 3 O/U water direction (cooling Under water forbids citing the raw `>= 3.0` O/U line to exclude `平`) and restrict over-goals two-way splits (`胜/负`) to shallow `0.0/-0.25` lines without `Draw_Vacuum`.
  3. In `reverse-inducement.md` (`§三 落槌与次选防线`), explicitly codify the `Draw_Vacuum` (`O_D >= 4.00`) secondary-pick non-exclusion guard, noting that `>= 3.25` open-goal lines remain compatible with `2:2` high-scoring draws.
  4. In `false-favorite-trap.md` (`§四 落槌与次选防线`), add a concise pointer to `price-over-handicap.md §三` and `reverse-inducement.md §三` for secondary-pick confrontation on full-water `-0.75/-1.0` matches without modifying primary unbinding thresholds.
  5. Preserve all YAML frontmatter fields, refresh `generated.at` to current ISO-8601 UTC, never touch `verified[]` human signatures, and avoid any team name or 7-digit fixture ID (`H2`).
- **Patterns to follow**: OKF v0.3 structure and `[本地策略]` tagging conventions in existing `skills/deep-analysis/wiki/playbooks/*.md`.
- **Test scenarios**:
  - `Covers AE3.` OKF strict schema validation passes with `0` errors and `0` warnings across all `skills/deep-analysis/wiki/` files.
  - H2 anti-overfitting audit confirms zero team names, zero 7-digit match IDs, and zero single-metric hard 1X2 veto phrasing in the four edited files.
- **Verification**: OKF strict validation returns 0 errors/0 warnings; `0.15` removed from `conformal-prediction-and-venn-abers.md` and `z_D <= -1.6449` + `Draw_Vacuum` present in their SSOT owners.

### U3. Wire Thin Inline Step 9 Secondary-Pick & Conformal Confrontation Pointers into `SKILL.md`

- **Goal**: Connect Stage 2 Workers in `skills/deep-analysis/SKILL.md` to the new `supodds-mcp` signals and U2 SSOT playbook rules without exceeding the `120`-line cap or touching `pack_card.py` / `recommendation/SKILL.md`.
- **Requirements**: R5 (`KTD4`)
- **Dependencies**: U1, U2
- **Files**:
  - `skills/deep-analysis/SKILL.md` (modify)
- **Approach**:
  1. Edit `SKILL.md:105` (Step 9 `关键点`) inline (zero extra newlines, preserving `SKILL.md <= 120` lines, `contextual_ts >= 2`, and `被动抬高w_fair == 2` required by `tests/test_pack_card.py:502-508`) to add a single concise pointer rule: whenever `picks.ah` stands on the underdog (`+0.5/+0.75/+1.25`) with `1x2_primary` on the favorite, OR `mondrian.draw_under_coverage_alert == true`, OR `venn_abers.runner_up_class == "D"` with `runner_up_vs_raw_second_reversal == true`, execute explicit `平 vs 受让胜` secondary confrontation per `playbooks/price-over-handicap.md §三` & `playbooks/reverse-inducement.md §三` (forbidding Step 3 Under / Step 9 Over contradiction, forbidding mechanical raw-LAC `[H, A]` copy over strict VA `D > A`, and checking `Draw_Vacuum` `>= 4.00`), keeping all conformal/VA signals strictly advisory and leaving `1x2_primary` unbinding rules unchanged.
  2. Confirm `skills/deep-analysis/references/03-裁决与交接.md`, `skills/deep-analysis/scripts/pack_card.py`, and `skills/recommendation/SKILL.md` require zero schema changes (all downstream consumer fields remain byte-compatible).
- **Patterns to follow**: Compact inline pointer style in `skills/deep-analysis/SKILL.md:105` and `AGENTS.md §6 H3/H4`.
- **Test scenarios**:
  - Consumer contract & line-cap check confirms `tests/test_pack_card.py` (including `len(lines) <= 120`, `contextual_ts >= 2`, `被动抬高w_fair == 2`) and all `29` tests in `tests/` pass with zero regressions.
  - Diff check confirms `SKILL.md` Step 9 net character growth `<= 350` Chinese chars with zero duplicated playbook formulas.
- **Verification**: Gate `G3` (`29/29`) and Gate `G5` pass on `skills/deep-analysis/SKILL.md`.

### U4. Post-Change Verification, Graphify Incremental Sync & Zero-Cheating Blind Replay A/B

- **Goal**: Verify end-to-end correctness across unit tests, OKF strict validation, Graphify sync, and isolated zero-cheating blind subagent replays on both target draw fixtures and the negative control without polluting `.evoontology` or production `data/2026-11-28/`.
- **Requirements**: R6 (`KD3`)
- **Dependencies**: U1, U2, U3
- **Files**:
  - `graphify-out/graph.json` (updated via Graphify incremental sync on the 7 updated files: 2 Python + 5 Markdown)
  - Scratch-only blind replay outputs under conversation artifact directory (zero writes to production `data/2026-11-28/cards/` or `meta.md`)
- **Approach**:
  1. Run `MCP/supodds-mcp/tests` (`>= 50` tests) and repo `tests/` (`29` tests) plus OKF strict validation.
  2. Run Graphify incremental sync covering the 7 updated files (`2` Python + `5` Markdown) so `graphify-out/graph.json` stays aligned with `SKILL.md`, Wiki SSOT, and `conformal.py`.
  3. Issue 3 fresh scratch M1 `evo_task_id`s against pre-match `.db` snapshots (`3003964`, `3018883`, `3003966`) and dispatch 3 fresh isolated zero-cheating Stage 2 blind replay subagents (`cutoff_time = "2026-11-28T20:24:24+08:00"`, scratch card output paths, explicit read-blocklist forbidding `data/2026-11-28/meta.md`, `data/2026-11-28/cards/*`, `docs/plans/*`, `skills/deep-analysis/wiki/log.md`, `skills/post-review/references/04-累计战绩与复盘总表.md`, and web search; zero mention of scores or post-match outcomes).
  4. Immediately close all 3 scratch replay M1 `task_id`s via `finish_ontology_task(status="interrupted")` (preventing dangling `running` tasks or completed-trajectory pollution) and restore git-tracked `.evoontology` runtime pointers (`project.json`, `state.json`, `workload/questions.json`).
  5. Audit the 3 scratch cards and transcripts for: (a) `mondrian_draw_alert == true` on all 3 pre-match cutoffs, (b) `3018883` surfacing and confronting `VA D > A` + `Draw_Vacuum`, (c) `3003964` eliminating Step 3 Under / Step 9 Over contradiction, and (d) negative control `3003966` preserving non-draw secondary/underdog differentiation rather than mechanically picking Draw.
- **Patterns to follow**: Zero-cheating isolated scratch blind-replay protocol previously used on `2026-11-15` and `2026-11-27` (`docs/plans/2026-11-28-1248-fix-secondary-lock-root-causes-plan.md`).
- **Test scenarios**:
  - `Covers AE1, AE2, AE3.` Target replays (`3003964`, `3018883`) pass `pack_card.py` validation with zero errors, trigger `mondrian_draw_alert: true`, and execute documented `平 vs 受让胜` cross-market confrontation.
  - Negative control replay (`3003966`) passes `pack_card.py` validation with `runner_up_vs_raw_second_reversal == false` and does not blindly suppress `负` solely due to `picks.ah = 客 +0.25`.
  - Workspace hygiene check confirms `ontology_workflow_status` has `0` dangling replay `running` tasks and tracked `.evoontology` pointer files match pre-replay git state.
- **Verification**: All unit suites, OKF strict validation, Graphify sync, `.evoontology` cleanup, and 3-match zero-cheating blind replay audit pass and are summarized in a clean A/B comparison table for the user.

---

## Verification Contract

| Gate ID | Target Files | Predicate / Command | Pre-Change Baseline (Measured) | Expected Post-Change Output |
| :--- | :--- | :--- | :--- | :--- |
| G1 | `MCP/supodds-mcp/engines/conformal.py` | `rg -n -e '0\.15' -e 'draw_under_coverage_z' -e 'runner_up_strict_dominance' MCP/supodds-mcp/engines/conformal.py` | `1` match on `0.15` (`L284`); `0` on `draw_under_coverage_z`; `0` on `runner_up_strict_dominance` | `0` matches on `0.15`; `>= 1` each on `draw_under_coverage_z` and `runner_up_strict_dominance` |
| G2 | `MCP/supodds-mcp/tests/` | `py -3.13 -m unittest discover -s MCP/supodds-mcp/tests -v` | `44` passing tests | `>= 50` passing tests, `0` failures/errors |
| G3 | `tests/` | `py -3.13 -m unittest discover -s tests -v` | `29` passing tests | `29` passing tests, `0` regressions (including `SKILL.md <= 120` lines) |
| G4a | `skills/deep-analysis/wiki/` | `py -3.13 ~/.gemini/config/plugins/okf/skills/okf-generate/scripts/validate.py --strict skills/deep-analysis/wiki` | Passes pre-change; guards post-change OKF compliance | `0` errors, `0` warnings |
| G4b | `skills/deep-analysis/wiki/` (4 U2 files) | `rg -n -e '0\.15' skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md` and `rg -n -e 'z_D <= -1\.6449' -e 'Draw_Vacuum' skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md skills/deep-analysis/wiki/playbooks/price-over-handicap.md skills/deep-analysis/wiki/playbooks/reverse-inducement.md skills/deep-analysis/wiki/playbooks/false-favorite-trap.md` | `1` match on `0.15` (`L48`); `0` on `z_D <= -1.6449` and `Draw_Vacuum` | `0` matches on `0.15`; `>= 1` each on `z_D <= -1.6449` and `Draw_Vacuum` |
| G5 | `skills/deep-analysis/SKILL.md` | `rg -n -e 'runner_up_vs_raw_second_reversal' -e 'Draw_Vacuum' skills/deep-analysis/SKILL.md` and line count `<= 120` | `0` matches; `117` lines | `>= 1` match each; `<= 120` lines; net length growth `<= 350` chars |
| G6 | Scratch blind replay (`3003964`, `3018883`, `3003966`) | Isolated zero-cheating subagent replay (`cutoff_time = 2026-11-28T20:24:24+08:00`) + `pack_card.py` check + `interrupted` task cleanup | Pre-change cards: `mondrian_draw_alert=false`, `017/018` missed Draw in dual | All 3 scratch cards pass `pack_card.py` with `mondrian_draw_alert=true`, zero Step 3/9 O/U contradiction, `3003966` negative control preserved, `.evoontology` pointers clean |

---

## Definition of Done

- **U1–U3 Complete**: All code, test, Wiki SSOT, and inline `SKILL.md` (`<= 120` lines) edits landed cleanly with zero breaking changes to `pack_card.py`, `recommendation/SKILL.md`, or `settle_day.py`.
- **All Gates Green**: Verification Contract `G1`–`G6` pass with observed outputs reported directly.
- **Clean Workspace & Graphify Sync**: Incremental Graphify sync completed on all 7 updated files; all 3 scratch replay M1 tasks closed as `interrupted` and tracked `.evoontology` runtime pointer files (`project.json`, `state.json`, `workload/questions.json`) restored; zero temporary scripts, zero scratch pollution inside tracked `data/2026-11-28/` files, and zero unauthorized Git commits (`AGENTS.md §2.2 #5`).

---

## Sources & Research

- `MCP/supodds-mcp/engines/conformal.py:147-333` — existing LAC, Mondrian `draw_under_coverage_alert` (`-0.15` magic offset at L284; early-return `mondrian` at L255-259), and Venn-Abers 1D PAV interval block.
- `MCP/supodds-mcp/tests/test_server.py:78-306` — existing conformal and Venn-Abers unit test patterns (`44` tests in `MCP/supodds-mcp/tests`).
- `skills/deep-analysis/scripts/pack_card.py:816-925` & `tests/test_pack_card.py:502-508` — downstream conformal parity gate and `SKILL.md <= 120` line-count hard check.
- `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md` — canonical conformal/VA SSOT card (Vovk 2005, Sadinle 2019, Gibbs & Candès 2021, Vovk & Petej 2014).
- `skills/deep-analysis/wiki/playbooks/price-over-handicap.md` (`§三`), `reverse-inducement.md` (`§三`), & `false-favorite-trap.md` (`§四`) — canonical playbook SSOT owners for AH-underdog and `Draw_Vacuum` rules.
- `docs/plans/2026-11-28-1248-fix-secondary-lock-root-causes-plan.md` — immediately preceding sibling plan establishing `ce-unified-plan/v1` structure and zero-cheating blind replay standard.
