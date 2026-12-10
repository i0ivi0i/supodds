---
title: Four-Engine Closed-Loop Primary Authority - Plan
type: feat
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Four-Engine Closed-Loop Primary Authority - Plan

## Goal Capsule

- **Objective:** Enable the four core quantitative and knowledge engines (Cross-Market Residual Model, Conformal/Venn-Abers Calibration, Contextual Bayesian/Thompson Playbook Aggregation, and Wiki Playbooks) to jointly drive `1x2_primary` selection so out-of-sample primary hit rate strictly exceeds the blind Pinnacle favorite baseline while maintaining zero future leakage and eliminating silent engine dormancy.
- **Means:** Unify all four engines inside a prior-anchored log-odds `arbitrate_primary_1x2` decision layer governed by strict chronological Walk-Forward superiority gates and first-class `pack_card.py` Gate 6b recognition (`KTD1`, `KTD2`, `KTD3`).
- **Authority Hierarchy:** `AGENTS.md` hard gates and H1–H4 quantitative discipline > Product Contract requirements (`R1`–`R10`) > Planning Contract decisions (`KTD1`–`KTD5`) > Implementation Units (`U1`–`U6`).
- **Stop Conditions:**
  - Halt activation (keep fail-safe fallback to market prior) if strict chronological Walk-Forward (`N_wf >= 240`) fails `oos_primary_hit_rate > market_fav_hit_rate` or `flip_net_gain <= 0`.
  - Halt if any feature leaks post-kickoff data, team names, match IDs, or mixes `cid=1129` into OO-EPC probability baselines.
  - Halt before `git commit` or `git push` without explicit user authorization.
- **Execution Profile:** `code` (Python `supodds-mcp` engines + `pack_card.py` + `SKILL.md` / `wiki/` / `post-review` contract integration).
- **Finish & Ship Owner:** `ce-work` implements and verifies locally; user approves Git archival separately.

---

## Product Contract

### Summary

This plan activates true closed-loop primary decision authority across the repository's four analytical engines by replacing disconnected, over-gated advisory checks with a unified log-odds primary arbiter (`arbitrate_primary_1x2`). High-signal cross-market features, self-calibrating Venn-Abers/Mondrian draw adjustments, and continuous Bayesian Model Averaging (BMA) playbook shifts are fused mathematically, gated by strict full-corpus chronological Walk-Forward primary superiority, and recognized directly by `pack_card.py` Gate 6b and `SKILL.md` so valid Draw and Underdog edges reach `1x2_primary` instead of being trapped in `1x2_secondary`.

### Problem Frame

Disk audit of December 2026 settled matches (`n = 44`) and newly sealed cards (`n = 49`) revealed that all four intelligence layers were effectively dormant on `1x2_primary`:

- **Primary stagnation:** `38 / 44` (`86.4%`) primary picks mechanically copied Pinnacle's favorite; overall primary hit rate was `19 / 44` (`43.2%`), underperforming blind Pinnacle favorite selection (`20 / 44`, `45.5%`).
- **Secondary-pick trap:** Across `15` actual draws in December, only `2` draws were placed in `1x2_primary` (`1` hit), while `30` draws were pushed into `1x2_secondary` (`9` hits), making secondary picks rescue `12 / 44` (`27.3%`) matches and creating the illusion that secondary picks are smarter than primary picks.
- **Four-engine dormancy (`0 / 49`, `0 / 49`, `1 / 49`):**
  1. `residual_model_state.json` selected `lambda = 100.0`, squashing `beta_norm_selected` to `0.001693` (`0.38%` shrinkage ratio), then tripped `OVERFITTING_SIGNAL` (`residual_feedback_eligible = false`) on a `+0.000012` Fold-1 Brier wobble (`0 / 49` active).
  2. `conformal.py` required both unsmoothed 1D PAV Log-Loss `<= Pinnacle` and strict zero-overlap dominance (`va_primary_feedback_eligible = false` in `0 / 49` cards).
  3. `bayesian.py` gated `feedback_strength == "strong"` behind a binary cliff (`n_context >= 5` single-direction AND `e_pos >= 5.0` AND `p_beat >= 0.90`), leaving `48 / 49` cards in passive markdown-file selection mode (`1 / 49` active).
  4. `pack_card.py` Gate 6b and stacked `SKILL.md` / Wiki `not:` locks blocked primary flips unless fragile channel phrases or simultaneously true VA+Residual booleans were present.

### Key Decisions

- **Dual Primary Accuracy Ledgers:** Retain both full-slate `N`-match primary accuracy and an isolated High-Conviction Core Primary ledger (`portfolio:high_conviction_primary`) so parlay/core precision is tracked without shrinking full-slate coverage. (session-settled: user-directed — chosen over single full-slate ledger only: enables strict core-tier discipline while keeping 1:1 full-slate delivery). Governs R7, R9.
- **No Single-Match Overfit Patches:** Prohibit hardcoded match-specific or team-specific exceptions (such as forcing `002` or `009` via bespoke rules); all primary upgrades must emerge from cross-league physical features and chronological Walk-Forward evidence. (session-settled: user-approved — chosen over per-match manual rule patches: prevents destroying 47% favorite regimes to chase isolated upsets). Governs R1, R6, R10.
- **Tier-Aware Unified Primary Authority:** Grant the unified mathematical arbiter full-regime primary ranking power with tier-aware flip thresholds (lower in `even_shallow`, stricter multi-engine resonance in `mid/deep`) rather than banning deep-line flips or allowing unguarded flips. (session-settled: user-approved — chosen over shallow-only restriction: preserves upside on deep-line abandonment while bounding variance). Governs R4, R8.

### Requirements

**Engine Activation & Signal Extraction**
- R1. Cross-market feature extraction captures strictly pre-match physical signals—including dead-line zero-low-water draw traps (`dead_line_draw_trap`), draw probability shifts (`delta_p_draw_full`), over/under full-water cooling (`ou_water_cooling`), and isolated retail-vs-sharp scissors contrast (`sporttery_scissors_gap`)—with zero team names, zero match IDs, and zero `cid=1129` contamination of OO-EPC baselines.
- R2. The canonical `(FAV, DRAW, DOG)` residual model replaces ungrouped heavy L2 squashing with sparse/regularized prior-anchored logit evaluated on chronological expanding-window Walk-Forward (`min_train >= 80`), preventing `beta_norm` collapse (`< 0.02`) and false-alarm lockouts from tiny early folds.
- R3. Conformal/Venn-Abers calibration operates on the residual-adjusted probability stream (falling back to market prior when residual is inactive) and emits continuous reliability weights plus Mondrian draw under-coverage log-odds adjustments instead of an unachievable zero-overlap binary veto.
- R4. Contextual Bayesian tracking computes bounded, continuous Hierarchical Empirical-Bayes log-odds shifts (`bma_log_odds_shift`) across matched `HEALTHY` playbooks (zeroing `DRIFT_ALERT` entities), while restricting Thompson Sampling exploration to low-conviction non-core matches.

**Unified Primary Arbitration & Gate Unshackling**
- R5. A single canonical arbiter (`arbitrate_primary_1x2`) fuses market OO-EPC log-odds with eligible residual, BMA playbook, and Venn-Abers/Mondrian log-odds shifts to produce `fused_probs`, `recommended_primary`, `recommended_secondary`, `flipped_from_market`, component attributions, and `high_conviction_eligible`.
- R6. Engine activation is fail-closed: an engine contributes nonzero weight only when its strict chronological Walk-Forward health gate is green (`oos_primary_hit_rate > market_fav_hit_rate`, `flip_net_gain > 0`, and non-degrading Brier/Log-Loss); otherwise its weight drops to `0.0` automatically.
- R7. High-conviction eligibility (`high_conviction_eligible`) requires `conformal.tier == "HIGH_CONVICTION"`, arbiter alignment with market prior (no unresolved multi-engine conflict), and absence of Step 6/7 lineup or cross-market caps, feeding `portfolio:high_conviction_primary`.
- R8. `pack_card.py` Gate 6b recognizes a valid `decision.primary_arbiter` receipt as a first-class unbind proof for primary Draw and Underdog flips, removing dependence on fragile channel-phrase regexes while strictly enforcing `DRIFT_ALERT` bans and physical/arbiter provenance.

**Closed-Loop Telemetry & Wiki Cohesion**
- R9. Post-review settlement (`sync_day_ledgers` and `walkforward.py`) tracks per-engine attribution (`portfolio:1x2_primary`, `portfolio:high_conviction_primary`, `engine:residual`, `engine:bma_playbooks`, `engine:arbiter_flips`) and raises an explicit Anti-Dust Dormancy Alert if any engine remains `0%` eligible or produces `0` flips across two consecutive settled batches.
- R10. `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/03-裁决与交接.md`, and core Wiki playbooks (`draw-compression-lock.md`, `false-favorite-trap.md`) converge on `arbitrate_primary_1x2` as the single quantitative primary-ranking owner while preserving Wiki `not:` entries as causal falsifier guards.

### Success Criteria

- SC1. On full-corpus strict chronological Walk-Forward (`N_wf >= 240`, `max(train.kickoff_at) <= min(test.kickoff_at) - 3h`), `Unified Arbiter` achieves strictly higher primary hit rate than blind Pinnacle favorite (`oos_primary_hit_rate > market_fav_hit_rate`), strictly positive net hits on flipped matches (`flip_wins > flip_losses_to_market`), and non-degrading multiclass Brier score (`brier_delta <= 0.0`).
- SC2. Residual Model v3 exits `OVERFITTING_SIGNAL` / squashed underfitting (`beta_norm_selected >= 0.02`, `residual_feedback_eligible == true` on verified corpus), and at least two distinct mathematical layers contribute nonzero bounded shifts on qualifying matches.
- SC3. Zero regression across all existing unit/integration suites (`tests/test_evolution_replay.py`, `MCP/supodds-mcp/tests/`) and OKF hygiene gates (`okf_lifecycle.py --validate` with `0` errors/warnings, `--audit-leaks` with `0` leaks).
- SC4. In a zero-cheating blind replay across frozen historical fixtures (spanning both draw/underdog gains and favorite-protection controls), the new unified arbiter flips dead-line high-water traps into `1x2_primary` without breaking `6/7–7/7` low-water favorite controls.

### Scope Boundaries

**In Scope**
- `MCP/supodds-mcp/` feature extraction, residual v3 training/diagnostics, Venn-Abers/Mondrian calibration, BMA playbook log-odds aggregation, new `arbitrate_primary_1x2` arbiter, Walk-Forward superiority gate, and daily ledger sync telemetry.
- `skills/deep-analysis/scripts/pack_card.py` Gate 6b arbiter recognition and `card_version: 3` backward-compatible optional `decision.primary_arbiter` block.
- `skills/deep-analysis/SKILL.md`, `skills/deep-analysis/references/03-裁决与交接.md`, `skills/deep-analysis/wiki/playbooks/{draw-compression-lock,false-favorite-trap}.md`, and `skills/post-review/` reporting templates.

**Non-Goals (Considered & Explicitly Excluded)**
- Re-enabling standalone Poisson models — permanently paused since `2026-10-29` per `AGENTS.md §5.1 #16`; would reintroduce bookmaker-exploitable scoreline bias.
- Modifying `match-scraper` spiders, Titan007 endpoints, or SQLite `.db` schemas — current 7-table `.db` files already hold all required Euro/AH/OU/1129 time-series data.
- Rewriting or mutating historical settled cards (`data/2026-*/cards/*.yaml`) or historical counts in `skills/post-review/references/04-累计战绩与复盘总表.md` — violates immutability of settled records.
- Building a deep neural network / gradient-boosted tree black box on `n = 247` matches — high variance at `n < 500`; revisit only when corpus exceeds `1,000` settled matches.

**Deferred to Follow-Up Work**
- Automated online hyperparameter retuning of flip thresholds across league-specific sub-cohorts (deferred until `n >= 500` settled matches per major league bucket).
- Multi-market Asian Handicap / Total Goals joint utility optimization beyond the current `infer_total_goals_tri_market` engine.

### Acceptance Examples

- AE1. **Dead-Line Zero-Low-Water Draw Trap Flips Primary:** Covers R1, R5, R8.
  - **Given:** An `even_shallow` match (`|h| <= 0.5`) with `ah_line_shift == 0`, `ah_fav_low_water_count == 0`, `delta_p_fav_full <= -0.03`, `mondrian_draw_alert == true`, and `HEALTHY` `draw-compression-lock` playbook evidence.
  - **When:** `arbitrate_primary_1x2` fuses eligible residual, BMA, and Venn-Abers/Mondrian log-odds shifts.
  - **Then:** `fused_probs[D]` exceeds `fused_probs[FAV]` past the `even_shallow` margin, `recommended_primary == "D"`, `flipped_from_market == true`, and `pack_card.py` accepts `1x2_primary: "平"` without requiring manual channel-phrase regexes.
- AE2. **Low-Water Pick'em Favorite Protected from Blind Reversal:** Covers R5, R6.
  - **Given:** A `0.0` pick'em match with `ah_fav_low_water_count >= 6`, positive favorite Euro drift (`delta_p_fav_full > 0`), and no `DRIFT_ALERT` override.
  - **When:** `arbitrate_primary_1x2` evaluates the match.
  - **Then:** `recommended_primary` remains the low-water market favorite (`flipped_from_market == false`), while high-O/U full-water cooling informs `recommended_secondary` (`D`) without sacrificing primary accuracy.
- AE3. **Fail-Closed Degradation & Anti-Dust Alarm:** Covers R6, R9.
  - **Given:** A synthetic Walk-Forward run where the residual model degrades OOS primary hit rate below Pinnacle (`oos_primary_hit_rate <= market_fav_hit_rate`).
  - **When:** `fit_residual_model` and `sync_day_ledgers` run.
  - **Then:** `residual_feedback_eligible` is set `false`, `arbitrate_primary_1x2` zeroes `w_res = 0.0`, and telemetry emits an explicit `ENGINE_DORMANT_ALERT` rather than silently outputting `0%` activation.
- AE4. **DRIFT_ALERT Playbook Zeroed in BMA:** Covers R4, R8.
  - **Given:** A candidate playbook carrying `advisory_status_global == "DRIFT_ALERT"` alongside a `HEALTHY` playbook.
  - **When:** `bayesian_select_playbooks` computes `bma_log_odds_shift` and `pack_card.py` validates the card.
  - **Then:** The `DRIFT_ALERT` playbook contributes `0.0` log-odds weight and remains blocked from winning `conflict_winner` or `role == "primary"`.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Prior-Anchored Log-Odds Additive Fusion (`arbitrate_primary_1x2`):** Fuse all four engines in unconstrained log-odds space (`eta_fused = log(P_mkt) + w_res * d_res + w_bma * d_bma + w_cal * d_cal`) rather than linear probability averaging or nested `if-else` overrides. Log-odds addition preserves valid simplex probabilities via softmax, anchors safely to Pinnacle when all shifts are zero, and aligns directly with Goto et al. (2026) and Bayesian logarithmic opinion pools. Governs R5, R6.
- KTD2. **Feature-Sparse Elastic-Net / Forward-Pruned Residual v3 in Canonical `(FAV, DRAW, DOG)` Frame:** Expand `feature_extractor.py` from `10` to `14` strictly pre-match physical features (adding `dead_line_draw_trap`, `delta_p_draw_full`, `ou_water_cooling`, and `sporttery_scissors_gap`), and replace ungrouped L2 (`lambda = 100` squashing all weights) with L1+L2 Elastic-Net / top-`k` causal feature pruning inside expanding-window Walk-Forward (`min_train >= 80`). This keeps weak noise features at exact zero while letting proven cross-market signals retain meaningful logit magnitude (`beta_norm >= 0.02`). Governs R1, R2.
- KTD3. **Two-Stage Self-Calibrating Conformal + Continuous BMA Weighting:** Feed residual-adjusted probabilities (when eligible) into Inductive Venn-Abers (`conformal.py`) following van der Laan & Alaa (NeurIPS 2024 / ICML 2025), and replace binary all-or-nothing cliffs (`va_strict_top1_dom`, `e_pos >= 5.0`) with shrinkage-weighted bounded log-odds shifts (`|d_cal| <= 0.15`, `|d_bma| <= 0.20`) scaled by effective sample size `n_eff / (n_eff + m_shrink)`. Governs R3, R4.
- KTD4. **Tier-Aware Flip Margins & Strict High-Conviction Isolation:** Apply separate primary-flip logit margins by `ah_tier` (`even_shallow`: lower threshold `tau_shallow`; `mid/deep`: higher threshold `tau_deep` requiring multi-engine sign agreement), while keeping Thompson Sampling exploration strictly outside `high_conviction_eligible` matches so `portfolio:high_conviction_primary` never suffers exploration noise. (session-settled: user-directed — chosen over single uniform threshold and mixed ledger: protects core-tier precision while unlocking shallow-line draw/underdog edge). Governs R4, R7.
- KTD5. **Single-Owner Arbiter Receipt in `pack_card.py` Gate 6b:** Add an optional backward-compatible `decision.primary_arbiter` block to `card_version: 3` YAML; when `primary_arbiter.flipped_from_market == true` with verified eligible engines and non-`DRIFT_ALERT` backing, Gate 6b accepts it directly as unbind proof without regex-matching channel prose, allowing legacy cards and manual falsifier overrides to remain backward-compatible. Governs R8, R10.

### High-Level Technical Design

The four-engine closed loop forms a deterministic **Extract → Fuse → Arbitrate → Gate → Settle & Audit** pipeline with fail-closed circuit breakers:

```mermaid
flowchart TB
  DB["Pre-match SQLite .db (7 tables, read-only)"] --> FE["U1: Feature Extractor (14D physical + 1129 scissors contrast)"]
  FE --> RES["U1: Sparse Residual v3 (FAV/DRAW/DOG, WF-gated)"]
  DB --> OO["OO-EPC Devig Prior (P_mkt, excl. 1129)"]
  OO --> RES
  RES --> VA["U2: Self-Calibrating Venn-Abers + Mondrian Draw Repair"]
  OO --> VA
  WIKI["U6: Wiki Playbooks (Causal Mechanisms & not: Falsifiers)"] --> BMA["U2: Hierarchical BMA + Contextual TS (bma_log_odds_shift)"]
  BT["bayesian_tracker.jsonl"] --> BMA
  OO --> ARB["U3: Unified Primary Arbiter (arbitrate_primary_1x2)"]
  RES -->|w_res * d_res| ARB
  VA -->|w_cal * d_cal| ARB
  BMA -->|w_bma * d_bma| ARB
  ARB --> CARD["U5: pack_card.py Gate 6b + cards/{matchId}.yaml"]
  CARD --> SETTLE["U4: sync_day_ledgers + Walk-Forward Gate + Anti-Dust Telemetry"]
  SETTLE -->|Retrain & Gate| RES
  SETTLE -->|Update Posteriors| BT
  SETTLE -->|Update Calibration| VA
```

State transitions of each engine's eligibility circuit breaker (`U1`, `U4`):

```mermaid
stateDiagram-v2
  [*] --> COLD_START: n_train < 80
  COLD_START --> EVALUATING: n_train >= 80
  EVALUATING --> ACTIVE_ELIGIBLE: WF primary_hit > mkt AND flip_net_gain > 0 AND brier_delta <= 0 AND beta_norm >= 0.02
  EVALUATING --> UNDERFITTING_DORMANT: beta_norm < 0.02 OR flips == 0 across 2 batches
  EVALUATING --> OVERFITTING_LOCKED: brier_delta > tol OR primary_hit < mkt
  ACTIVE_ELIGIBLE --> OVERFITTING_LOCKED: Rolling OOS degrades below market
  UNDERFITTING_DORMANT --> EVALUATING: Feature/regularization retune + next settled batch
  OVERFITTING_LOCKED --> EVALUATING: Next settled batch passes strict WF gate
```

Directional log-odds fusion formula (guidance for `U3`, not literal code):

```text
eta_mkt   = log(clip(P_mkt, 1e-6, 1.0))                 # Canonical 3-class anchor
d_res     = w_res * (log(P_res) - eta_mkt)              # w_res = 1 if residual_feedback_eligible else 0
d_bma     = w_bma * clamp(sum_j alpha_j * shift_j, -0.20, +0.20)  # HEALTHY playbooks only; DRIFT_ALERT = 0
d_cal     = w_cal * clamp(va_mondrian_logit_shift, -0.15, +0.15)  # Continuous VA + Mondrian draw boost
P_fused   = softmax(eta_mkt + d_res + d_bma + d_cal)
flip_ok   = (argmax(P_fused) != argmax(P_mkt))
            and (margin(P_fused) >= tau_tier[ah_tier])
            and (no_active_wiki_falsifier)
```

### Alternative Approaches Considered (H1 Academic & Open-Source Comparison)

| Reference / Prior Art | Applicable Context | What We Borrow | What Does Not Apply | Decision & Trade-Off |
| :--- | :--- | :--- | :--- | :--- |
| **Log-Odds Residual Pooling vs Pinnacle** (arXiv market-efficiency literature; Goto et al. 2026) | Testing incremental signals over efficient closing odds | Prior-anchored log-odds offset (`eta_mkt + delta`); strict out-of-sample Walk-Forward vs Pinnacle closing line | Raw structural `xG`/Poisson models whose pooling weight collapses to `0.000` | Borrow offset logit + sparse feature selection on **cross-market microstructure** (`AH`/`OU`/`1129` divergence), where Pinnacle lags retail/Asian liquidity (`KTD1`, `KTD2`) |
| **Self-Calibrating Conformal & Generalized Venn-Abers** (van der Laan & Alaa, NeurIPS 2024 `arXiv:2402.07307`; ICML 2025 `arXiv:2502.05676`) | Multiclass distribution-free probability calibration + Bayes decision rules | Running Venn-Abers on top of calibrated model scores rather than raw 1D market odds; uncertainty-aware decision gating | Full nonparametric neural multicalibration (requires `n >> 1000`) | Borrow two-stage VA-on-residual + interval-width reliability weighting (`KTD3`) |
| **Bayesian Model Averaging + Log-Odds Expert Aggregation** (Contextual TS / BMA literature) | Sequential decision making across competing experts under non-stationarity | Combining expert posteriors additively in log-odds space weighted by empirical-Bayes shrinkage; separating exploration from exploitation | Unbounded online Hedge weights (too noisy at `n = 247` matches) | Borrow bounded BMA log-odds shifts (`[-0.20, +0.20]`) and restrict TS exploration to non-core matches (`KTD3`, `KTD4`) |
| **Standalone XGBoost / GBDT Classifier on 1X2** (common GitHub betting repos) | Large-corpus (`n > 5,000`) tabular sports modeling | Feature interaction discovery (e.g., dead-line zero-low-water draw trap) | Full tree ensembles overfit catastrophically at `n = 247` with high variance | Reject full GBDT; encode validated low-dimensional interactions directly into sparse prior-anchored logit (`KTD2`) |

### System-Wide Impact

- **Backward Compatibility:** All new schema fields (`decision.primary_arbiter`, `bma_log_odds_shift`, `engine:*` tracker rows) are strictly additive and optional on historical settled cards (`data/2026-*/cards/*.yaml`). Existing `pack_card.py` and `settle_day.py` paths continue reading older `card_version: 3` cards without migration.
- **Data Pipeline & Causal Integrity:** `residual_features.jsonl` and `residual_model_state.json` rebuild atomically (`tempfile` + `os.replace`) from read-only `.db` files (`?mode=ro`, zero `-wal`/`-shm` sidecars) with strict `max(train.kickoff_at) <= min(test.kickoff_at) - 3h` and `变盘时间 < 开球时间` isolation.
- **MCP Tool Surface & Context Budget:** Adding one flat tool (`arbitrate_primary_1x2`) and slimming `SKILL.md` Step 9 keeps per-match Stage 2 worker budgets well within `<= 25` tool calls and eliminates 1,000+ characters of contradictory prose locks.

### Risks & Mitigation

- **Risk 1 — Flip Over-Aggression Hurting Favorite Accuracy:** Loosening favorite locks could cause excessive underdog/draw flips on healthy `6/7–7/7` low-water favorites. *Mitigation:* Hard chronological Walk-Forward gate (`flip_net_gain > 0` AND `oos_primary_hit_rate > market_fav_hit_rate`) plus tier-aware flip margin `tau_tier` and zero-regression blind replay on low-water controls (`009`, `3073206`).
- **Risk 2 — Double Counting the Same Signal Across Residual & Wiki BMA:** If both `residual_model` and `draw-compression-lock` fire on the exact same `0/7` feature, logit shifts could double-stack. *Mitigation:* Bound total non-market shift (`||d_res + d_bma + d_cal||_inf <= 0.45`) and validate fused logits jointly inside `walkforward.py` rather than tuning components independently.
- **Risk 3 — `cid=1129` Scissors Leakage into OO-EPC:** Mishandling `1129` in `feature_extractor.py` could corrupt the Pinnacle OO-EPC prior. *Mitigation:* Keep `cid=1129` physically excluded from `_resolve_market_probs` and `CORE_EURO_8_CIDS`; read `1129` in a dedicated read-only query solely to compute `p_1129 - p_177` contrast scalars, guarded by unit tests.
- **Risk 4 — State Schema Drift Between Offline Walk-Forward and Online Prematch Inference:** Different feature vector order or missing keys between `.db` extraction and online `market_features` dict would silently corrupt inference. *Mitigation:* Single canonical `vectorize_market_features` path shared by offline `.db` and online MCP inference, verified by an isomorphism test (`max |offline - online| < 1e-9`).

---

## Implementation Units

### U1. High-SNR Cross-Market Features & Sparse Prior-Anchored Residual Model v3

- **Goal:** Upgrade cross-market feature extraction and prior-anchored residual modeling so high-SNR bookmaker traps retain real logit power without squashing to `0.0004` or false-tripping `OVERFITTING_SIGNAL`.
- **Requirements:** R1, R2, R6
- **Dependencies:** None
- **Files:**
  - `MCP/supodds-mcp/engines/feature_extractor.py`
  - `MCP/supodds-mcp/engines/residual_model.py`
  - `MCP/supodds-mcp/engines/diagnostics.py`
  - `MCP/supodds-mcp/tests/test_residual_and_diagnostics.py`
- **Approach:**
  1. Extend `feature_extractor.py` (`KTD2`) to extract four new strictly pre-match physical signals into `FEATURE_NAMES_14` (keeping `FEATURE_NAMES_8` / `FEATURE_NAMES_10` backward-compatible): `dead_line_draw_trap` (`|h| <= 0.5`, `ah_line_shift == 0`, `ah_fav_low_water_count == 0`, `delta_p_fav_full <= -0.025`), `delta_p_draw_full` (8-core draw probability shift), `ou_water_cooling` (`ou_over_water - ou_under_water`), and `sporttery_scissors_gap` (isolated `cid=1129` minus Pinnacle `177` contrast, never entering OO-EPC market prior).
  2. Replace ungrouped L2-only grid selection in `residual_model.py` with regularized **Elastic-Net / L1+L2 sparse prior-anchored multinomial logit** (`version: 3`, `coordinate_frame: "fav_draw_dog"`, `fit_intercept=False`) evaluated via **chronological expanding-window Walk-Forward CV (`min_train >= 80`)** instead of 5-fold `TimeSeriesSplit` whose first fold trained on only `~42` matches.
  3. Update `diagnostics.py` (`evaluate_ternary_health`) to evaluate strict OOS primary hit rate vs market (`oos_primary_hit_delta`), flip precision (`flip_net_gain`), and Brier/Log-Loss deltas together, raising `UNDERFITTING_SIGNAL` whenever `beta_norm_selected < 0.02` so squashed weights can never silently masquerade as healthy or misclassify as overfitting.
- **Execution note:** Implement new feature isomorphism and sparse-logit convergence tests test-first before updating the solver.
- **Patterns to follow:** Existing read-only SQLite URI (`?mode=ro`) in `feature_extractor.py`, canonical `(FAV, DRAW, DOG)` symmetry in `residual_model.py`, exact CORP identity (`< 1e-9`) in `diagnostics.py`.
- **Test scenarios:**
  - **Happy path:** Synthetic dataset with strong `dead_line_draw_trap` signal converges to `health_state == "CONVERGED_HEALTHY"`, `residual_feedback_eligible == True`, `beta_norm_selected >= 0.02`, and strictly beats market primary hit rate.
  - **Isomorphism:** Offline `.db` extraction and online `vectorize_market_features` produce identical `14D` vectors (`max diff < 1e-9`) on a real frozen `.db` copy.
  - **Cid=1129 isolation:** Mutating `cid=1129` odds changes only `sporttery_scissors_gap` and leaves `market_probs` bit-identical.
  - **Edge case (squashed underfit):** When regularization collapses `beta_norm < 0.02`, `evaluate_ternary_health` classifies `UNDERFITTING_SIGNAL` and sets `residual_feedback_eligible = False` (never falsely labeling a `1e-5` noise wobble `OVERFITTING_SIGNAL` when `dsc` improved).
  - **Error path (degraded OOS):** When OOS primary hit rate falls below market or Brier degrades beyond tolerance, gate locks `OVERFITTING_SIGNAL` and `residual_feedback_eligible = False`.
- **Verification:** `py -3.13 -m pytest MCP/supodds-mcp/tests/test_residual_and_diagnostics.py -q` passes with all new 14D isomorphism, sparse solver, and ternary health gate assertions green.

### U2. Self-Calibrating Venn-Abers & Continuous BMA Playbook Log-Odds Layer

- **Goal:** Remove binary dormancy cliffs from `conformal.py` and `bayesian.py` so calibrated draw/uncertainty adjustments and empirical-Bayes playbook track records produce bounded, continuous log-odds shifts.
- **Requirements:** R3, R4, R7
- **Dependencies:** U1
- **Files:**
  - `MCP/supodds-mcp/engines/conformal.py`
  - `MCP/supodds-mcp/engines/bayesian.py`
  - `MCP/supodds-mcp/tests/test_contextual_bayesian.py`
  - `MCP/supodds-mcp/tests/test_server.py`
- **Approach:**
  1. Upgrade `conformal.py` (`KTD3`) to run Inductive Venn-Abers on the residual-adjusted probability vector when `residual_feedback_eligible == True` (falling back to market prior otherwise), and compute a bounded continuous calibration shift `va_mondrian_logit_shift` (`[-0.15, +0.15]`) weighted by interval sharpness and Mondrian draw under-coverage `z`-score (`draw_under_coverage_alert == True`), removing the unachievable zero-overlap prerequisite for soft calibration voting.
  2. Upgrade `bayesian.py` (`select_playbooks`) to compute a continuous hierarchical empirical-Bayes log-odds vector `bma_log_odds_shift` (`[d_H, d_D, d_A]`, bounded to `[-0.20, +0.20]`) across matched `HEALTHY` playbooks weighted by shrinkage factor `n_eff / (n_eff + m_shrink)` and signed excess over `p_0c_anchor`.
  3. Enforce strict safety exclusions inside `bayesian.py`: any `DRIFT_ALERT` playbook contributes exactly `0.0` weight; `DRIFT_WATCH` playbooks are discounted by `0.5x`; Thompson Sampling exploration perturbs selection only on non-core / low-conviction buckets (`KTD4`).
- **Patterns to follow:** Strict causal `-3h` filtering in `ConformalEngine._filter_causal` and `BayesianTrackerEngine._filter_causal_rows`; pure-stdlib implementation with zero external ML dependency for online `< 50 ms` inference.
- **Test scenarios:**
  - **Happy path (BMA shift):** Two `HEALTHY` playbooks with positive contextual excess toward Draw produce a positive bounded `bma_log_odds_shift[1]` in `(0, 0.20]` and zero-sum centered shifts.
  - **Covers AE4 (`DRIFT_ALERT` zeroing):** Adding a `DRIFT_ALERT` playbook produces `0.0` contribution to `bma_log_odds_shift` regardless of its direction.
  - **Happy path (two-stage VA):** When `residual_feedback_eligible == True`, Venn-Abers calibrates on `residual_probs` and emits nonzero `va_mondrian_logit_shift` under `draw_under_coverage_alert == True`.
  - **Edge case (cold bucket):** With `n_obs == 0` for all playbooks, `bma_log_odds_shift` gracefully returns `[0.0, 0.0, 0.0]` with no division-by-zero or NaN.
  - **Causal isolation:** Future observations within `< 3h` of `cutoff_time` are strictly excluded from both VA intervals and BMA shifts.
- **Verification:** `py -3.13 -m pytest MCP/supodds-mcp/tests/test_contextual_bayesian.py MCP/supodds-mcp/tests/test_server.py -q` passes with all BMA shift, `DRIFT_ALERT` zeroing, and two-stage VA tests green.

### U3. Unified Primary Decision Arbiter (`arbitrate_primary_1x2`)

- **Goal:** Build the single canonical log-odds decision arbiter that fuses all four layers, applies tier-aware flip thresholds, determines `high_conviction_eligible`, and exposes a flat MCP tool for Stage 2 workers.
- **Requirements:** R5, R6, R7
- **Dependencies:** U1, U2
- **Files:**
  - `MCP/supodds-mcp/engines/arbiter.py` (new)
  - `MCP/supodds-mcp/engines/__init__.py`
  - `MCP/supodds-mcp/server.py`
  - `MCP/supodds-mcp/tests/test_server.py`
- **Approach:**
  1. Create `MCP/supodds-mcp/engines/arbiter.py` (`KTD1`, `KTD4`) implementing `arbitrate_primary_1x2`: takes `market_probs`, `ah_tier`, `conformal_output` (including `residual_model` & `venn_abers` & `mondrian`), `bayesian_output` (including `bma_log_odds_shift` & `drift_alert_ids`), and optional `high_risk_caps` (e.g., missing lineup + severe injuries).
  2. Compute `P_fused = softmax(log(P_mkt) + d_res + d_bma + d_cal)` with total non-market logit shift capped (`[-0.45, +0.45]`) to prevent residual+BMA double counting, setting each component's weight to `0.0` automatically if its eligibility flag is `False`.
  3. Apply tier-aware flip margins (`tau_tier` for `even_shallow` vs `mid` vs `deep`) to decide `recommended_primary`, `recommended_secondary`, `flipped_from_market`, `flip_reason_codes`, `component_contributions`, and `high_conviction_eligible` (strictly requiring `HIGH_CONVICTION` tier, no unresolved engine conflict, and no lineup/cross-market cap).
  4. Register `arbitrate_primary_1x2` as a flat MCP tool in `MCP/supodds-mcp/server.py` returning deterministic JSON (`< 1.5 KB`).
- **Patterns to follow:** Flat MCP tool wrappers and structured error codes in `MCP/supodds-mcp/server.py`.
- **Test scenarios:**
  - **Covers AE1 (shallow draw flip):** Eligible residual + Mondrian + `HEALTHY` BMA draw shifts flip `recommended_primary` to `"D"` (`flipped_from_market == True`) with explicit `flip_reason_codes` and component breakdown.
  - **Covers AE2 (low-water favorite preserved):** Healthy low-water pick'em yields `flipped_from_market == False` and keeps the market favorite as `recommended_primary`.
  - **Tier-aware guard (deep line):** A small shift that flips an `even_shallow` match does NOT flip a `deep` match unless multi-engine resonance clears `tau_deep`.
  - **Covers AE3 (fail-closed zeroing):** When all eligibility flags are `False`, `P_fused == P_mkt` to `< 1e-6` and `flipped_from_market == False`.
  - **High-conviction isolation:** Matches with `high_risk_caps` or `flipped_from_market == True` with `HIGH_ENTROPY_NO_PARLAY` set `high_conviction_eligible == False`.
- **Verification:** `py -3.13 -m pytest MCP/supodds-mcp/tests/test_server.py -q` passes including end-to-end MCP tool invocation tests for `arbitrate_primary_1x2`.

### U4. Full-Corpus Walk-Forward Primary-Superiority Gate & Closed-Loop Telemetry

- **Goal:** Make `walkforward.py` and `sync_day_ledgers` enforce strict chronological primary-superiority gating across all `247+` settled matches and emit anti-dust activation telemetry on every settlement cycle.
- **Requirements:** R6, R7, R9
- **Dependencies:** U1, U2, U3
- **Files:**
  - `MCP/supodds-mcp/engines/walkforward.py`
  - `MCP/supodds-mcp/engines/sync.py`
  - `tests/test_evolution_replay.py`
- **Approach:**
  1. Upgrade `walkforward.py` to evaluate `Market Baseline`, `Residual v3`, `VA + Mondrian`, and `Unified Arbiter` side-by-side over the full chronological corpus (`min_train >= 80`, strict `-3h` causal cutoff), computing `oos_primary_hit_rate`, `market_fav_hit_rate`, `flip_count`, `flip_wins`, `flip_losses_to_market`, `flip_net_gain`, `high_conviction_primary_hit_rate`, and CORP `brier/mcb/dsc/log_loss`.
  2. Wire the hard activation gate into `--bootstrap-state` so `data/residual_model_state.json` persists `residual_feedback_eligible = true` if and only if strict Walk-Forward passes `oos_primary_hit_rate > market_fav_hit_rate`, `flip_net_gain > 0`, `brier_delta <= 0.0`, and `beta_norm_selected >= 0.02`.
  3. Extend `sync_day_ledgers` in `sync.py` to track `portfolio:high_conviction_primary`, `engine:residual`, `engine:bma_playbooks`, and `engine:arbiter_flips` in `data/bayesian_tracker.jsonl`, and emit `engine_telemetry` with an explicit `ENGINE_DORMANT_ALERT` whenever any engine logs `0%` eligibility or `0` flips across two consecutive settled batches.
- **Execution note:** Follow `data-pipeline-planning.md` rules: build candidate state atomically, validate before promotion, and preserve zero `-wal`/`-shm` sidecars on all read-only `.db` files.
- **Patterns to follow:** Existing atomic JSONL/JSON writers in `common.py` and `residual_model.py`; deterministic replay tests in `tests/test_evolution_replay.py`.
- **Test scenarios:**
  - **Full-corpus Walk-Forward gate:** Running `walkforward.py` on a causal fixture series verifies strict `-3h` cutoff, accurate `flip_net_gain`, and automatic lock (`eligible == False`) when synthetic flips lose money vs market.
  - **Dual-ledger settlement:** `sync_day_ledgers` records both `portfolio:1x2_primary` and `portfolio:high_conviction_primary` (only for `high_conviction_eligible == True` cards) idempotently across reruns.
  - **Covers AE3 (anti-dust alarm):** Two consecutive settled batches with `0` active residual/arbiter contributions trigger `ENGINE_DORMANT_ALERT` in `sync_day_ledgers` return payload.
  - **Read-only `.db` safety:** Full walk-forward run leaves zero `-wal` / `-shm` sidecars and unchanged `.db` SHA256 hashes.
- **Verification:** Running `walkforward.py --repo-root . --bootstrap-state` produces a verifiable Walk-Forward JSON report proving `SC1` and `SC2` on the `247`-match corpus, and `tests/test_evolution_replay.py` passes.

### U5. Unshackle `pack_card.py` Gate 6b & Slim `SKILL.md` / `03-裁决与交接.md`

- **Goal:** Recognize `decision.primary_arbiter` as first-class unbind proof in `pack_card.py` Gate 6b and converge `SKILL.md` Step 9 + `03-裁决与交接.md` §3.2.1 onto the single canonical arbiter contract.
- **Requirements:** R5, R7, R8, R10
- **Dependencies:** U3, U4
- **Files:**
  - `skills/deep-analysis/scripts/pack_card.py`
  - `skills/deep-analysis/SKILL.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
  - `tests/test_evolution_replay.py`
- **Approach:**
  1. Add optional backward-compatible `decision.primary_arbiter` schema fields (`fused_probs`, `recommended_primary`, `recommended_secondary`, `flipped_from_market`, `flip_reason_codes`, `high_conviction_eligible`, `active_engines`) to `pack_card.py` and `03-裁决与交接.md §3.2`.
  2. Update `enforce_playbook_preconditions` (Gate 6b) in `pack_card.py` (`KTD5`): when `decision.primary_arbiter.flipped_from_market == True` with `len(active_engines) >= 1` and `picks.1x2_primary == primary_arbiter.recommended_primary`, treat it as a first-class unbind proof for Check 1 (draw flips) and Check 2 (`>= 40%` favorite excluded), while keeping Check 3 (`DRIFT_ALERT` prohibition) and legacy physical-abandonment paths intact.
  3. Update `skills/deep-analysis/SKILL.md` (Station 2.1 MCP signature `#9` for `arbitrate_primary_1x2`, Step 9, and Station 4–5) and `03-裁决与交接.md §3.2.1` to remove duplicated/conflicting manual favorite-lock clauses and make `arbitrate_primary_1x2` the single quantitative primary-ranking source (with Wiki `not:` entries acting as qualitative causal falsifiers).
- **Patterns to follow:** Compact `< 18 KB` `card_version: 3` YAML packing and zero-`.db`-read design in `pack_card.py`; strict SSOT single-owner pointers in `SKILL.md`.
- **Test scenarios:**
  - **Covers AE1 (Gate 6b accepts arbiter draw flip):** Card with `picks.1x2_primary == "平"` on a `3.25` O/U match backed by valid `decision.primary_arbiter` (`flipped_from_market=True`, `active_engines=["residual_v3","bma_playbooks"]`) passes `pack_card.py` without citing legacy Channel 0/1B/2 phrases.
  - **Gate 6b rejects unbacked flip:** Card dropping a `>= 40%` favorite with `primary_arbiter.flipped_from_market == False` and no physical abandonment still fails with `FAVORITE_DROPPED_WITHOUT_UNBIND_PROOF`.
  - **Covers AE4 (`DRIFT_ALERT` still blocked):** Card where a `DRIFT_ALERT` playbook holds `role == "primary"` still fails with `DRIFT_ALERT_OVERRIDE_FORBIDDEN`.
  - **Backward compatibility:** Existing settled December cards without `decision.primary_arbiter` continue to pass validation unchanged.
- **Verification:** `py -3.13 -m pytest tests/test_evolution_replay.py -q` passes and `SKILL.md` stays compact without duplicate rule copies.

### U6. Wiki Falsifier Alignment, Post-Review Dashboard Integration & Zero-Cheating Blind Benchmark

- **Goal:** Align core Wiki playbooks to cooperate with `arbitrate_primary_1x2`, surface dual-ledger + anti-dust telemetry in post-review reports, and prove zero regression + real primary lift on zero-cheating blind replays.
- **Requirements:** R9, R10
- **Dependencies:** U4, U5
- **Files:**
  - `skills/deep-analysis/wiki/playbooks/draw-compression-lock.md`
  - `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`
  - `skills/post-review/SKILL.md`
  - `skills/post-review/references/02-报告与记忆.md`
  - `skills/post-review/references/03-巡检与Evo环境.md`
- **Approach:**
  1. Reconcile `draw-compression-lock.md` and `false-favorite-trap.md` so their `not:` entries act as explicit causal falsifiers against `arbitrate_primary_1x2` rather than hard-locking primary back to Pinnacle when the unified arbiter is green, respecting H2 (zero team names, zero 7-digit match IDs, zero scorelines).
  2. Update `skills/post-review/references/02-报告与记忆.md` and `03-巡检与Evo环境.md` so every post-review settlement prints a compact 4-line **Closed-Loop Engine Telemetry** block: Full-Slate Primary Hit Rate vs Pinnacle, High-Conviction Core Primary Hit Rate, Flip Net Gain, and Engine Dormancy Status (`OK` / `ENGINE_DORMANT_ALERT`).
  3. Run `okf_lifecycle.py --validate`, `okf_lifecycle.py --audit-leaks`, full `pytest`, and a 4-match zero-cheating blind benchmark (2 draw/underdog gain fixtures + 2 low-water favorite control fixtures; transcripts audited `FORBIDDEN=0`, blind Evo tasks closed as `interrupted`).
- **Patterns to follow:** OKF v0.3 frontmatter/footnote conventions and `02-报告与记忆.md` table-first concise reporting.
- **Test scenarios:**
  - **OKF hygiene:** `okf_lifecycle.py --validate` reports `0` errors / `0` warnings and `--audit-leaks` reports `0` H2 leaks across all Wiki files.
  - **Zero-cheating blind benchmark (Covers SC4):** Fresh subagents with zero score/meta reads run the upgraded `SKILL.md` + `arbitrate_primary_1x2` pipeline on frozen gain and control fixtures; gain fixtures flip primary correctly while low-water favorite controls show zero regression.
- **Verification:** All verification gates in the Verification Contract below pass simultaneously on the live repo state.

---

## Verification Contract

Every gate below fails on the measured pre-change baseline (collected `2026-12-10`) and must pass after implementation:

| Gate ID | Target Files / Artifact | Pre-Change Measured Baseline | Post-Change Pass Criterion |
| :--- | :--- | :--- | :--- |
| **VG1** | `MCP/supodds-mcp/engines/feature_extractor.py` | `dead_line_draw_trap\|delta_p_draw_full\|ou_water_cooling\|sporttery_scissors_gap` count = `0` | All 4 features implemented (`>= 4` definitions) and offline/online 14D isomorphism diff `< 1e-9` |
| **VG2** | `MCP/supodds-mcp/engines/bayesian.py` | `bma_log_odds_shift` count = `0` | Continuous `bma_log_odds_shift` implemented; `DRIFT_ALERT` weight = `0.0` proven by unit test |
| **VG3** | `MCP/supodds-mcp/server.py`, `MCP/supodds-mcp/engines/arbiter.py` | `arbitrate_primary_1x2` count = `0`; `arbiter.py` absent | `arbitrate_primary_1x2` registered and passing unit + fail-closed + tier-margin tests |
| **VG4** | `data/residual_model_state.json`, `MCP/supodds-mcp/engines/walkforward.py` | `health_state = "OVERFITTING_SIGNAL"`, `residual_feedback_eligible = false`, `beta_norm_selected = 0.001693` | Strict chronological Walk-Forward (`N_wf >= 240`) yields `oos_primary_hit_rate > market_fav_hit_rate`, `flip_net_gain > 0`, `brier_delta <= 0.0`, `beta_norm_selected >= 0.02`, `residual_feedback_eligible == true` |
| **VG5** | `skills/deep-analysis/scripts/pack_card.py` | `primary_arbiter` count = `0` | Gate 6b recognizes `decision.primary_arbiter` as first-class unbind proof while blocking `DRIFT_ALERT` overrides |
| **VG6** | Full Test & OKF Suite | N/A (regression guard paired with VG1–VG5) | `py -3.13 -m pytest tests/test_evolution_replay.py MCP/supodds-mcp/tests/ -q` `100%` green; `okf_lifecycle.py --validate` (`0` errors/`0` warnings); `--audit-leaks` (`0` leaks) |
| **VG7** | Zero-Cheating Blind Replay Benchmark | Dec live primary `19/44 (43.2%) < mkt 45.5%`; `0/49` VA/residual active | Fresh subagents (`FORBIDDEN=0`, blind tasks `interrupted`) demonstrate active arbiter telemetry, gain-match primary flips, and zero regression on low-water favorite controls |

---

## Definition of Done

1. All 6 Implementation Units (`U1`–`U6`) are implemented cleanly with zero temporary scripts, zero `.txt` scratch dumps in the repo, and zero `-wal`/`-shm` sidecars on any `.db` file.
2. All 7 Verification Gates (`VG1`–`VG7`) pass with printed observed outputs matching every post-change criterion (no unverified claims, no relaxed silent failures).
3. If any experimental feature or solver variant fails `VG4` (strict Walk-Forward primary superiority over Pinnacle) during `ce-work`, dead-end experimental code is cleanly removed from the diff rather than left dormant in the codebase.
4. No `git commit`, `git push`, or branch mutation occurs without explicit user instruction (`"提交git"`).
5. Post-review daily settlement output visibly reports Full-Slate Primary Hit Rate vs Pinnacle, High-Conviction Core Primary Hit Rate, Flip Net Gain, and Engine Dormancy Telemetry so silent dust-gathering can never recur unnoticed.
