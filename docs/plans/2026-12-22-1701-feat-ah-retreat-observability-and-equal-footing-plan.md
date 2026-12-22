---
title: "AH Real Retreat Observability and Equal-Footing Arbitration - Plan"
type: feat
date: 2026-12-22
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# AH Real Retreat Observability and Equal-Footing Arbitration - Plan

## Goal Capsule

- **Objective:** Enable the prediction system to distinguish genuine multi-book Asian Handicap retreats (`ret >= 2` from opening line with zero main-line low-water defence) from harmless shallow-opening/upgrade noise (`ret == 0`), so real favorite-abandonment matches like `3004003` enter equal-footing three-way competition instead of being silently suppressed — without breaking legacy 14-dim models, writing rigid single-match patches, or forcing draw vs. underdog outcomes by code.
- **Means:** Add three purely physical observational fields in `MCP/supodds-mcp/engines/feature_extractor.py`, gate a non-forcing `PHYSICAL_ABANDONMENT` / `alt_flip_qualified` unlock in `MCP/supodds-mcp/engines/arbiter.py` on the chronologically verified `ret >= 2` signal, align EvoOntology semantics and OKF Wiki guidance, and verify via full `pytest` plus MCP restart and blind-test regression (KTD1–KTD5).
- **Authority hierarchy:** `AGENTS.md` Hard Gates & `STRATEGY.md` (anti-rigid-rule, anti-overfitting, anti-underfitting) > `Product Contract` (`R1–R6`) > `Planning Contract` (`KTD1–KTD5`) > `Implementation Units` (`U1–U5`).
- **Stop conditions:** Do not edit `MCP/supodds-mcp/data/` historical ledgers, do not change the existing 14-dim residual vector slots, do not force `A` over `D` (or `D` over `A`) by code, do not claim EvoOntology 30-trajectory official evolution passed, and do not run Git commit/push without explicit user instruction (`提交git`).
- **Execution profile:** Single cohesive local change set (engine + tests + EvoOntology semantic draft + Wiki wording). `MCP/supodds-mcp/server.py` hot-reloads `feature_extractor.py`, `arbiter.py`, and `qualification.py` via `_load_fresh` on mtime change, so a manual `supodds-mcp` restart is only needed as a fallback if live tool output fails to reflect the new fields.
- **Ship owner:** `ce-work` implements `U1–U4` and dispatches an isolated fresh subagent for `U5` after user approves this plan.

---

## Product Contract

### Summary

This plan eliminates the blind spot where books retreating from `-0.5` to `-0.25` at low water masquerade as favorite defence inside `ah_fav_low_water_count`, hiding genuine cross-book abandonment (`21.4%`–`30.0%` favorite win rate vs. `48.3%`–`50.3%` expected). It preserves backward compatibility by keeping existing 14-dim features untouched, adds three read-only physical retreat/full-water/main-line counts, unlocks equal-footing `alt_flip_qualified` competition without forcing draw vs. underdog by code, and aligns EvoOntology semantics plus OKF Wiki documentation.

### Problem Frame

In match `3004003` (切尔西 `0:2` 阿斯顿维拉, `2026-12-21 周一003`), EvoOntology truthfully read all 7 Asian Handicap books: 4 held `-0.5` at ultra-full water `1.04–1.09` inverted against away low water (`0/4` low water on `-0.5`), 2 retreated `-0.5 → -0.25` (`0.78 / 0.80`), and 1 stayed at `-0.25` (`0.72`), while `19/20` non-Sporttery Euro books raised Chelsea. However, `MCP/supodds-mcp/engines/feature_extractor.py:618-619` incremented `ah_fav_low_water_count` without checking whether the book stood on the median line or had retreated from its own opening line — producing `ah_fav_low_water_count = 3`. That false `3` blocked `PHYSICAL_ABANDONMENT` in `MCP/supodds-mcp/engines/arbiter.py:381`, left `alt_flip_qualified: []`, and combined with `false-favorite-trap.md` guardrail (a) to keep `胜` as primary even though both healthy playbooks warned `客不败` and backend AH picked `[-1] 让负`.

A 264-match historical backtest (`data/residual_features.jsonl` joined to pre-match `亚盘变盘` snapshots, split chronologically at `2026-11-18`, `132 / 132`) proved that naively replacing `ah_fav_low_water_count` with same-line-only counting would destroy `18` harmless shallow-opening/upgrade matches (`RET=0 & OLD>0 & SAME=0`, `66.7%` favorite win rate, `+7.7pp` vs. Euro expectation, `7/7` in the early half). The true, time-stable abandonment signal is genuine **multi-book retreat from opening line**:

| Physical stratum (264 settled DBs) | `n` | Fav actual | Euro exp | Diff | Draw | Dog | Early half diff | Late half diff |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `RET=0` (no book retreated) | 157 | 59.9% | 56.2% | +3.7pp | 23.6% | 16.6% | — | — |
| `OLD>0 & SAME=0 & RET=0` (shallow open/upgrade) | 18 | 66.7% | 59.0% | +7.7pp | 27.8% | 5.6% | +31.4pp (`7/7`) | -7.4pp (`5/11`) |
| `RET=1` (single-book noise) | 34 | 58.8% | 50.2% | +8.6pp | 20.6% | 20.6% | — | — |
| `RET>=2` (multi-book retreat) | 73 | 49.3% | 53.2% | -3.9pp | 26.0% | 24.7% | — | — |
| `RET>=2 & SAME_LINE_LOW=0` | 20 | 30.0% | 50.3% | -20.3pp | 35.0% | 35.0% | -21.2pp (`1/4`) | -20.1pp (`5/16`) |
| `RET>=2 & FULL>=4` | 14 | 21.4% | 48.3% | -26.9pp | 35.7% | 42.9% | +9.7pp (`1/2`) | -33.0pp (`2/12`) |
| `RET>=2 & FULL>=4 & SAME=0` (`3004003` shape) | 12 | 25.0% | 49.3% | -24.3pp | 41.7% | 33.3% | — | — |

Because non-favorite outcomes in `RET>=2 & FULL>=4` split almost evenly between draw (`35.7%`) and underdog (`42.9%`), code must never force which non-favorite wins; instead, conformal prediction, Bayesian updating, Thompson sampling, Skill/OKF Wiki, XGBoost multi-tree, and MLP residual perception exist specifically to prevent rigid rules and hardcoded formulas.

### Key Decisions

- **Preserve legacy `ah_fav_low_water_count` and 14-dim residual slots unchanged** `(session-settled: user-approved — chosen over rewriting ah_fav_low_water_count to same-line only: 264-match backtest showed RET=0 shallow-opening matches win 66.7%, so rewriting breaks strong favorites and invalidates 14-dim models)`. Governs R1, R6.
- **Include both observational feature visibility and conditional equal-footing arbitration unlock (never forced flips)** `(session-settled: user-directed — chosen over read-only-features-only and over auto-flipping away win: resolves 3004003-class false suppression while keeping draw-vs-underdog selection in the adaptive LLM + probabilistic stack)`. Governs R2, R3, R4.
- **Anti-rigid-rule mandate across the whole stack** `(session-settled: user-directed — conformal prediction, Bayesian updating, Thompson sampling, Skill/OKF Wiki, XGBoost multi-tree, and MLP residual perception must drive flexible judgment rather than hardcoded code formulas)`. Governs R3, R4, R5.

### Requirements

#### Feature extraction & backward compatibility
- R1. `feature_extractor.py` preserves exact existing calculations and semantics for `ah_fav_low_water_count`, `ah_fav_low_water_ratio`, `FEATURE_NAMES_8`, `FEATURE_NAMES_10`, and `FEATURE_NAMES_14` so no existing residual model or legacy receipt hash changes.
- R2. `feature_extractor.py` computes and returns three strictly causal, isomorphic (online `devig_market_batch` ≡ offline `extract_features_from_db`) physical fields derived from non-rolling pre-cutoff `亚盘变盘` series across `AH_OU_7_CIDS`: `ah_retreated_books_count` (books whose latest favorite-adjusted depth is strictly shallower than their own opening depth), `ah_full_water_books_count` (books whose latest favorite water is `>= 1.00 - 1e-9`), and `ah_same_line_low_water_count` (books standing at `>=` median latest favorite depth with `w_fav < w_opp - 1e-9`). When `ah_latest_lines` is empty, all three return `None` (never fake `0`).

#### Non-forcing arbitration & anti-rigid-rule competition
- R3. `arbiter.py` extends `_physical_flip` abandonment recognition so that, **only** when `abandonment_refs` contains observed `{'ah', 'euro'}` sources and favorite Euro easing is present (`paired_delta_p_fav`, `delta_p_fav_full`, or `delta_p_fav_3h < 0`), a real multi-book retreat signal (`ah_retreated_books_count >= 2` paired with either `ah_same_line_low_water_count == 0` or `ah_full_water_books_count >= 4`, with `n_ah_books > 0`) qualifies as `PHYSICAL_ABANDONMENT` — **without** removing the existing `ah_fav_low_water_count == 0` condition and **without** forcing draw over underdog or overriding `order[0]`.
- R4. Whenever `ah_retreated_books_count >= 2` unlocks `PHYSICAL_ABANDONMENT` while the worker keeps `market_top1` as `order[0]`, existing Gate 6b Check 5 (`MISSING_ALT_FLIP_COUNTERPROOF` in `pack_card.py`) naturally enforces explicit named counterproof via `alt_flip_qualified`; when the worker ranks `D` or `A` first through equal-footing three-way comparison (assisted by conformal, Bayesian, Thompson sampling, OKF Wiki, XGBoost multi-tree, and MLP residual signals), `arbiter.py` verifies it cleanly.

#### Semantic & Wiki alignment
- R5. EvoOntology semantic metadata (`term_asian_handicap` / `constraint_handicap_water_grounding` in a candidate version validated by `validate_semantics`, without falsely claiming official 30-trajectory evolution passed) and `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md` plus `skills/deep-analysis/references/03-裁决与交接.md` explicitly distinguish `ret >= 2` genuine retreat abandonment from `ret == 0` shallow-opening/upgrade noise, and pass `okf_lifecycle.py --validate`.

#### Compatibility, verification & operational safety
- R6. Historical `legacy` (`v1`/`v2`/`v3`) receipt verification and settlement audit stay 100% compatible (missing new optional keys in old receipts do NOT fail `arbiter.verify_receipt` OR `qualification.source_error` `FEATURE_MISMATCH`), and all verification uses `pytest` full-directory runs (`tests/` and `MCP/supodds-mcp/tests/`, never `unittest`), respecting `docs/solutions/workflow-issues/use-pytest-not-unittest-for-mixed-test-files.md`.

### Acceptance Examples

- AE1. **Matches `3004003` shape (`ret=2, full=4, same=0, old=3, easing=-0.025`)** *(Covers R2, R3, R4)*: `feature_extractor` reports `ah_fav_low_water_count=3`, `ah_retreated_books_count=2`, `ah_full_water_books_count=4`, `ah_same_line_low_water_count=0`. Calling `arbitrate_primary_1x2` with observed `['ah', 'euro']` in `abandonment_refs`: if `order[0]` is `A` (or `D`), `arbiter` verifies the flip with `PHYSICAL_ABANDONMENT`; if `order[0]` remains `H`, `alt_flip_qualified` includes `D` and `A` so `pack_card.py` demands explicit counterproof.
- AE2. **Matches `RET=0` shallow-opening/upgrade control (`ret=0, same=0, old=1`)** *(Covers R1, R2, R3)*: `ah_retreated_books_count=0`, `ah_fav_low_water_count=1`, `ah_same_line_low_water_count=0`. The new retreat clause does **NOT** trigger `PHYSICAL_ABANDONMENT`, preserving strong-favorite protection (`66.7%` historical win rate).
- AE3. **Matches single-book noise control (`ret=1, full=4, same=0`)** *(Covers R2, R3)*: `ah_retreated_books_count=1 < 2`, so the new retreat clause does **NOT** trigger (`RET=1` historically outperformed expectation by `+8.6pp`).
- AE4. **Legacy receipt without the 3 new fields** *(Covers R6)*: Both `arbiter.verify_receipt` and `qualification.source_error` pass identically on stored `v1`/`v2`/`v3` receipts whose `market_features` lack `ah_retreated_books_count`, `ah_full_water_books_count`, and `ah_same_line_low_water_count` (when all shared keys match).
- AE5. **Missing AH series** *(Covers R2)*: All three new fields are `None` (not `0`), and `arbiter._physical_flip` evaluates the retreat clause as `False`.
- AE6. **Online/offline isomorphism** *(Covers R2)*: `devig_market_batch(items, snapshot)["market_features"] == extract_features_from_db(db, cutoff)["raw_tri_market_features"]` holds for the full dict including the three new keys.

### Success Criteria

- Root `pytest` suite (`py -3.13 -m pytest tests -q`) and MCP suite (`py -3.13 -m pytest MCP/supodds-mcp/tests -q`) pass 100% with zero skipped bare functions.
- `okf_lifecycle.py --validate` reports `errors: 0, warnings: 0`, and `evo-semantic.validate_semantics(version="v11-c1")` passes on the candidate version (keeping `.evoontology/active.json` at `ontology_v11`).
- Zero-cheating blind-test check on `3004003.db` (run in a fresh isolated subagent context with no plan, settled scores, `meta.md`, or prior card access) confirms all three new fields appear cleanly and `PHYSICAL_ABANDONMENT` / `alt_flip_qualified` unlocks equal-footing competition (honestly recording whether the LLM chooses `平` or `负` — never claiming forced accuracy).
- Zero regression on a control set of `RET=0` strong-favorite matches (e.g., `2993849` or `3023561`) and previously passed upset blind tests (`3003996`, `3018898`, `3073198`).

### Scope Boundaries

- **In scope:** Adding 3 observational fields in `feature_extractor.py`; adding non-forcing multi-book retreat clause to `_physical_flip` in `arbiter.py` (with strict `type(...) is int` guards); tolerating the 3 optional additive keys in `qualification.source_error` for already-frozen `primary-1x2-v3` receipts; adding unit/isomorphism/legacy tests; updating `false-favorite-trap.md` and `03-裁决与交接.md`; saving and validating candidate ontology version `v11-c1` via `validate_semantics(version="v11-c1")`; verifying via `pytest` + isolated fresh-context `3004003` blind retest.
- **Outside this product's identity (non-goals):** Rewriting `ah_fav_low_water_count` or 14-dim residual vector slots; forcing `A` over `D` by hardcoded rule; adding team-name or match-ID patches; rewriting historical `data/residual_features.jsonl` or `data/conformal_calibration.jsonl` ledgers; claiming official EvoOntology 30-trajectory evolution passed before reaching `30` new trajectories.

#### Deferred to Follow-Up Work

- Once `primary-1x2-v3` reaches `n_cal >= 50` and `residual_model` unlocks (`>= 30` closed OOS loops), evaluate whether `ah_retreated_books_count` / `ah_full_water_books_count` merit inclusion in a **new** `v2` residual feature vector trained via Walk-Forward CV.
- Include the updated `term_asian_handicap` constraint inside the next official 30-trajectory `EvolutionSession` paired evaluation gate when `new_trajectories >= 30`.

### Sources / Research

- `STRATEGY.md` — Dual-wheel evolution, anti-rigid-rule mission, anti-overfitting & anti-underfitting balance.
- `CONCEPTS.md` — `冻结排序`, `三端对质`, `仲裁回执`, `显式反证门`, `双轮进化（快轮 / 慢轮）`.
- `docs/solutions/workflow-issues/use-pytest-not-unittest-for-mixed-test-files.md` — Mandatory full-directory `pytest` rule.
- `docs/solutions/database-issues/evoontology-single-db-serial-binding-guard.md` — Single-DB serial binding constraint (Issue #14).
- `MCP/supodds-mcp/engines/feature_extractor.py:522-740` — `_aggregate_markets`, `fav_sign`, `ah_fav_low_water_count` (`:618-619`), `same_line_w` (`:632`).
- `MCP/supodds-mcp/engines/arbiter.py:376-405, 503-528` — `_physical_flip` & `alt_flip_qualified`.
- `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md:154` — Guardrail (a) & `>=5/7` full-water threshold.
- `data/2026-12-21/cards/3004003.yaml` — Live forensic evidence (`ah_fav_low_water_count=3`, `0/4` low water on `-0.5`, `19/20` Euro rising home).
- Chronological backtest on `data/residual_features.jsonl` (`n=264`, split `2026-11-18`: `132/132`).

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Keep legacy `ah_fav_low_water_count` and 14-dim slots intact; add 3 pure physical counts** `(session-settled: user-approved — chosen over replacing ah_fav_low_water_count with same-line-only: preserves RET=0 strong favorites and 14-dim model compatibility)`. Inside `feature_extractor._aggregate_markets` (`MCP/supodds-mcp/engines/feature_extractor.py:599-634`), compute `ah_line_latest` first, then run a clean second pass over `ah_fav_waters` / per-book `(open_ln, lat_ln, w_fav, w_opp)` to populate `ah_retreated_books_count`, `ah_full_water_books_count`, and `ah_same_line_low_water_count`. Using `fav_sign = -1.0 if fav_idx == 0 else 1.0`, favorite-adjusted depth is `depth = fav_sign * line` (so higher = deeper giving toward favorite; `depth_lat < depth_open - 1e-6` = genuine retreat from own opening line; `depth_lat >= depth_med - 1e-6` = on median latest line or deeper). Governs R1, R2, R6.
- KTD2. **Add non-forcing `PHYSICAL_ABANDONMENT` retreat clause in `arbiter._physical_flip`** `(session-settled: user-directed — chosen over read-only visibility only and over forced away-win flip: unlocks equal-footing competition for 3004003-shape matches while keeping draw-vs-underdog selection in the adaptive LLM + probabilistic stack)`. In `MCP/supodds-mcp/engines/arbiter.py:376-386`, keep existing `no_defence = (ah_fav_low_water_count == 0 and n_ah_books > 0)` untouched, and add `retreat_abandonment`: `type(ret_cnt) is int and ret_cnt >= 2 and n_ah_books > 0 and ((type(same_cnt) is int and same_cnt == 0) or (type(full_cnt) is int and full_cnt >= 4))`. Require `easing` AND `{'ah', 'euro'} <= _observed(e, refs, strategy)`. Never require the 3 new fields to exist on legacy receipts (`None` / missing → `False`). Note: `strategy_version` stays `primary-1x2-v3` only if `verify_receipt` remains deterministic for old receipts — wait: **CRITICAL CHECK!** Look at `arbiter.py:600-635`: `verify_receipt` re-runs `_decide(x, ...)` for exact dict equality! Adding an `or retreat_abandonment` clause only triggers when `x['market_features']` **explicitly contains** `ah_retreated_books_count >= 2` (an integer absent from every previously stored `v3` receipt!), so **100% of stored historical `v1`/`v2`/`v3` receipts remain byte-for-byte identical under `verify_receipt`!** Governs R3, R4, R6.
- KTD3. **Guard `devig_market_batch` / `extract_features_from_db` isomorphism, `qualification.source_error`, and `missing_features`** — Because both online and offline paths call `_aggregate_markets`, computing the 3 fields there guarantees exact dict equality. **CRITICAL COMPATIBILITY FIX:** `MCP/supodds-mcp/engines/qualification.py:84-86` (`source_error`) only skips raw-dict comparison for `primary-1x2-v1` and otherwise enforces exact dict key equality (`u.keys() == v.keys()`) via `_close_equal` between frozen `inputs.market_features` and freshly extracted `raw_tri_market_features`. Without updating `source_error`, `walkforward.discover_settled_db_samples` and `sync_day_ledgers` would reject all previously settled `primary-1x2-v3` cards (e.g., `3013803`, `3023561`, `3023563`) with `FEATURE_MISMATCH`. Therefore `source_error` must tolerate the 3 additive optional keys (`ah_retreated_books_count`, `ah_full_water_books_count`, `ah_same_line_low_water_count`) when absent from an existing frozen `primary-1x2-v3` receipt's `market_features`, provided all shared keys match. Check `tests/test_pack_card.py:788-821` and `MCP/supodds-mcp/tests/test_market_cutoff.py:176-180` to confirm synthetic snapshots and `source_error` checks match. When `ah_latest_lines` is empty, emit `None` for all three fields (never `0`) and keep `missing_features` clean so no downstream check confuses missing data with `0` low water. Governs R2, R6.
- KTD4. **Align EvoOntology semantic layer as candidate `v11-c1` without faking 30-trajectory evolution** — Following the existing `.evoontology/versions/` naming convention (`v2-c1`..`v10-c1`), save edits to semantic description / constraint wording for `term_asian_handicap` / `constraint_handicap_water_grounding` (stating clearly: `ah_same_line_low_water_count`, `ah_retreated_books_count`, and `ah_full_water_books_count` are distinct physical dimensions; retreated `-0.25` low water must not be equated with main-line `-0.5` defence) under candidate version **`v11-c1`** while keeping `.evoontology/active.json` at `ontology_v11`. Validate explicitly via `validate_semantics(version="v11-c1")`. Do **not** claim an official paired evolution round passed (currently `new_trajectories=22 < 30`). Also document the exact `RET>=2` distinction concisely in `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md` and `skills/deep-analysis/references/03-裁决与交接.md` (single-source clarity, zero magic-number bloat). Governs R5.
- KTD5. **Full `pytest` + hot-reload live check + isolated blind retest** — Always run `py -3.13 -m pytest tests -q` and `py -3.13 -m pytest MCP/supodds-mcp/tests -q` (never `unittest`). Because `MCP/supodds-mcp/server.py:54-68, 84, 117, 383` invokes `_load_fresh` on `engines.feature_extractor`, `engines.arbiter`, and `engines.qualification`, edits take effect automatically on disk mtime change; keep a user-side `supodds-mcp` restart only as a fallback if live tool output omits the new fields. Run the `U5` blind retest on `3004003` and controls in a **fresh isolated subagent context** receiving only match IDs, raw `.db` paths, `evidence_cutoff_at`, and `sporttery_goal_line`. Governs R6.

### High-Level Technical Design

```mermaid
flowchart LR
  A["Pre-cutoff 亚盘变盘 (7 CIDs)"] --> B["feature_extractor._aggregate_markets"]
  B -->|"Legacy unchanged"| C["ah_fav_low_water_count / vector_14"]
  B -->|"3 new read-only physical counts"| D["ah_retreated_books_count / ah_full_water_books_count / ah_same_line_low_water_count"]
  D --> E{"arbiter._physical_flip"}
  E -->|"RET>=2 AND (SAME==0 OR FULL>=4) AND easing"| F["PHYSICAL_ABANDONMENT unlocked (non-forcing)"]
  E -->|"RET=0 or RET=1"| G["Legacy behavior preserved"]
  F --> H["alt_flip_qualified / equal-footing order[0]"]
  H --> I["LLM + Conformal + Bayesian + TS + Wiki + XGB/MLP decides D vs A vs H"]
  I --> J["pack_card.py Gate 6b Check 5 (explicit counterproof if keeping H)"]
```

### System-Wide Impact & Risks

- **`supodds-mcp` hot-reload (restart only as fallback):** `MCP/supodds-mcp/server.py:54-68, 84, 117, 383` uses `_load_fresh` to auto-reload `engines.feature_extractor`, `engines.arbiter`, and `engines.qualification` on disk mtime change. Only ask the user to restart `supodds-mcp` if a live `devig_oo_epc_batch` probe omits the 3 new fields (e.g., cached transitive import in another engine).
- **Risk of over-unlocking on shallow 0.0 / 0.25 oscillation:** Requiring `ah_retreated_books_count >= 2` (from own opening line) AND `easing` AND `{'ah', 'euro'}` observation AND (`ah_same_line_low_water_count == 0` OR `ah_full_water_books_count >= 4`) filters out `RET=0` (`+7.7pp` strong favorites) and `RET=1` (`+8.6pp` noise).
- **Risk of stale `verify_receipt` or `source_error` failure:** Mitigated by `KTD2` (legacy receipts have no `ah_retreated_books_count` key, so the new `arbiter._physical_flip` branch evaluates `False`) and `KTD3` (`qualification.source_error` tolerates the 3 additive optional keys when absent from already-frozen `primary-1x2-v3` receipts while checking all shared keys).
- **Small-sample honesty:** `RET>=2 & FULL>=4` (`n=14`, `-26.9pp`) and `RET>=2 & SAME=0` (`n=20`, `-20.3pp`, stable in both halves `-21.2pp` / `-20.1pp`) are strong structural clues but still modest `n`; therefore the clause only **unlocks equal-footing competition** (`alt_flip_qualified` / `PHYSICAL_ABANDONMENT`) rather than hard-forcing a winner.

### Considered and Not Built

- **Replacing `ah_fav_low_water_count` with same-line-only counting:** Rejected after 264-match backtest proved `RET=0 & OLD>0 & SAME=0` wins `66.7%` (`+7.7pp`).
- **Auto-flipping away win on `RET>=2 & FULL>=4`:** Rejected because draw (`35.7%`) and underdog (`42.9%`) are nearly equal, and hard-forcing violates the anti-rigid-rule mandate.
- **Adding new fields into `FEATURE_NAMES_14` right now:** Deferred until `>= 30` closed OOS loops allow proper Walk-Forward retraining.

### Assumptions

- Existing `data/residual_features.jsonl` and `data/conformal_calibration.jsonl` remain read-only; no retroactive mutation or backfill occurs in this plan.
- `MCP/supodds-mcp/server.py` hot-reloads `feature_extractor.py`, `arbiter.py`, and `qualification.py` automatically via `_load_fresh`; a manual restart is only a fallback if a live probe fails to reflect the new fields.
- Note on `pack_card.py` / `03-裁决与交接.md`: `market_features` keys passed by workers into `arbitrate_primary_1x2` are copied straight from `devig_oo_epc_batch` output, so adding the 3 keys in `_aggregate_markets` propagates end-to-end cleanly.

---

## Implementation Units

### U1. Add 3 physical AH retreat/full-water/main-line fields in `feature_extractor.py` & backward-compat tolerance in `qualification.py`

- **Goal:** Compute and emit `ah_retreated_books_count`, `ah_full_water_books_count`, and `ah_same_line_low_water_count` cleanly in `_aggregate_markets` without altering `ah_fav_low_water_count`, `ah_fav_low_water_ratio`, or `FEATURE_NAMES_14`, and keep `qualification.source_error` backward-compatible for stored `primary-1x2-v3` receipts.
- **Requirements:** R1, R2, R6.
- **Dependencies:** None.
- **Files:**
  - `MCP/supodds-mcp/engines/feature_extractor.py`
  - `MCP/supodds-mcp/engines/qualification.py`
- **Approach:**
  1. In `_aggregate_markets` (`:599-634`), keep the existing `ah_fav_low_water_count` calculation byte-identical.
  2. Track per-book `(open_ln, lat_ln, w_fav, w_opp)` alongside `ah_fav_waters`.
  3. After `ah_line_latest` is computed, compute with `fav_sign = -1.0 if fav_idx == 0 else 1.0`:
     - `ah_retreated_books_count`: count of books where `fav_sign * lat_ln < fav_sign * open_ln - 1e-6`.
     - `ah_full_water_books_count`: count of books where `w_fav >= 1.00 - 1e-9`.
     - `ah_same_line_low_water_count`: count of books where `fav_sign * lat_ln >= fav_sign * ah_line_latest - 1e-6` and `w_fav < w_opp - 1e-9`.
  4. Return `None` for all three when `not ah_latest_lines` (never fake `0`).
  5. In `MCP/supodds-mcp/engines/qualification.py:84-86` (`source_error`), define the optional additive key set `{'ah_retreated_books_count', 'ah_full_water_books_count', 'ah_same_line_low_water_count'}`: when comparing a frozen `primary-1x2-v3` receipt's `inputs.market_features` against freshly extracted `raw_tri_market_features`, strip only those additive keys from the freshly extracted copy if absent from the frozen dict, then run `_close_equal` so every shared key (and any missing/altered legacy key) is still strictly checked without triggering `FEATURE_MISMATCH` on historical settled `v3` cards.
- **Execution note:** Write/extend the failing tests in `U3` first (test-first discipline).
- **Test scenarios:** Covered in `U3` (`AE1`, `AE2`, `AE3`, `AE4`, `AE5`, `AE6`).
- **Verification:** `devig_market_batch` and `extract_features_from_db` match identically on all keys, including the 3 new fields; `vector_14` and `vector_10` are byte-identical to before; `qualification.source_error` returns `None` for stored `v3` receipts missing the 3 new keys and still rejects mismatched shared keys.

### U2. Add non-forcing retreat-abandonment clause in `arbiter.py`

- **Goal:** Unlock `PHYSICAL_ABANDONMENT` / `alt_flip_qualified` on verified multi-book retreat + (main-line zero low water OR `>=4` full water) + Euro easing, without breaking legacy receipts or forcing `D` vs. `A`.
- **Requirements:** R3, R4, R6.
- **Dependencies:** U1.
- **Files:**
  - `MCP/supodds-mcp/engines/arbiter.py`
- **Approach:**
  1. In `_physical_flip` (`:376-386`), read `ret_cnt = f.get('ah_retreated_books_count')`, `full_cnt = f.get('ah_full_water_books_count')`, `same_cnt = f.get('ah_same_line_low_water_count')`.
  2. Define strict integer-typed `retreat_abandonment` alongside existing `no_defence`: true iff `type(ret_cnt) is int and ret_cnt >= 2 and _number(f.get('n_ah_books')) and f['n_ah_books'] > 0 and ((type(same_cnt) is int and same_cnt == 0) or (type(full_cnt) is int and full_cnt >= 4))`.
  3. Combine as `(no_defence and (easing or (_number(gap) and gap > 0))) or (retreat_abandonment and easing) or (_number(gap) and gap >= .06)`.
  4. Keep `_choose`, `order[0]`, `alt_flip_qualified`, and `verify_receipt` untouched so old receipts without the 3 new keys stay 100% compatible.
- **Test scenarios:** Covered in `U3` (`AE1`, `AE2`, `AE3`, `AE4`, `AE5`).
- **Verification:** Existing `test_arbiter.py` legacy receipt and guard tests stay 100% green alongside new retreat-abandonment tests.

### U3. Add comprehensive pytest coverage across extractor, arbiter, and pack_card

- **Goal:** Lock all new fields, isomorphism, non-forcing unlock, `RET=0` / `RET=1` non-trigger controls, missing-AH `None` handling, and legacy receipt compatibility via `pytest`.
- **Requirements:** R1, R2, R3, R4, R6 (Covers AE1–AE6).
- **Dependencies:** U1, U2.
- **Files:**
  - `MCP/supodds-mcp/tests/test_arbiter.py`
  - `MCP/supodds-mcp/tests/test_market_cutoff.py`
  - `tests/test_pack_card.py`
- **Approach:**
  1. In `test_arbiter.py`: add tests covering `AE1` (`ret=2, same=0, old=3, easing=-0.025` unlocks `PHYSICAL_ABANDONMENT` for both `A` and `D` orders, and populates `alt_flip_qualified` when keeping `H`), `AE2` (`ret=0, same=0, old=1` does NOT trigger), `AE3` (`ret=1, full=4, same=0` does NOT trigger), `AE4` (legacy receipt lacking new keys still passes `verify_receipt`), and `AE5` (`None` / missing fields evaluate `False`).
  2. In `test_market_cutoff.py` and `tests/test_pack_card.py::test_snapshot_batch_matches_offline_raw_vector`: verify the 3 new fields match identically online vs. offline, verify `ah_fav_low_water_count` and `vector_14` are unchanged, verify `None` when AH data is absent, and add a regression test confirming `qualification.source_error` returns `None` when a frozen `primary-1x2-v3` receipt omits the 3 additive keys (while still returning `FEATURE_MISMATCH` if any shared key differs or an unknown extra key appears).
  3. Confirm no existing `assert online["market_features"] == offline["raw_tri_market_features"]` test breaks; keep all assertions compatible with `pytest`.
- **Verification:** `py -3.13 -m pytest MCP/supodds-mcp/tests -q` and `py -3.13 -m pytest tests -q` pass 100%.

### U4. Align EvoOntology semantics, OKF Wiki playbook, and交接 reference

- **Goal:** Document the exact physical distinction between `ret >= 2` retreat abandonment and `ret == 0` shallow-opening/upgrade noise in both the semantic layer and the human/LLM playbooks — zero hardcoded team patches or bloated magic numbers.
- **Requirements:** R5.
- **Dependencies:** U1, U2.
- **Files:**
  - `.evoontology/` (new validated ontology metadata note via `validate_semantics` — do NOT fabricate an evolution run result)
  - `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
- **Approach:**
  1. Update `false-favorite-trap.md` §四 (near `:154`) to explain concisely that `ret >= 2` genuine retreats paired with `same_line_low == 0` or `full >= 4` unlock equal-footing `PHYSICAL_ABANDONMENT` / `alt_flip_qualified` competition (empirically `70%`–`78.6%` non-win across 264 matches, split evenly between draw and underdog), whereas `ret == 0` shallow openings must not be treated as abandonment.
  2. Add the 3 new optional field names (`ah_retreated_books_count`, `ah_full_water_books_count`, `ah_same_line_low_water_count`) to the `tri_market_features` JSON template in `skills/deep-analysis/references/03-裁决与交接.md:204`.
  3. Refine `term_asian_handicap` / `constraint_handicap_water_grounding` description via `save_version` under candidate version **`v11-c1`** (keeping `.evoontology/active.json` at `ontology_v11`) and run `validate_semantics(version="v11-c1")`.
- **Test scenarios:** Validate via `py -3.13 skills/post-review/scripts/okf_lifecycle.py --validate` (`errors: 0, warnings: 0`) and `evo-semantic.validate_semantics(version="v11-c1")` (`passed: true`).
- **Verification:** Both validators pass; `tests/test_pack_card.py` continues passing under `pytest`.

### U5. Verify hot-reload live output and run isolated blind retest on `3004003` + regression controls

- **Goal:** Prove end-to-end behavior in the live MCP runtime inside a clean context with zero score or prior-card leakage, without claiming forced outcomes.
- **Requirements:** R1–R6 (Success Criteria).
- **Dependencies:** U1–U4.
- **Files:**
  - No repo code edits; temporary blind-test artifacts go to session artifact scratch only.
- **Approach:**
  1. Probe `devig_oo_epc_batch` live after `U4` to confirm `_load_fresh` picked up the 3 new fields; only ask the user to restart `supodds-mcp` if the live response omits them.
  2. Dispatch a **fresh isolated subagent context** for `3004003.db` receiving **only** `matchId`, raw `.db` path, `evidence_cutoff_at: 2026-12-21T21:11:00+08:00`, and `sporttery_goal_line: "-1"` — explicitly withholding this plan, settled scores, `meta.md`, and existing `data/*/cards/*.yaml`. Check: (a) the 3 new fields populate correctly (`ret=2, full=4, same=0`), (b) `PHYSICAL_ABANDONMENT` / `alt_flip_qualified` unlocks equal-footing competition, (c) honestly report whether the model picks `负`, `平`, or `胜` with explicit counterproof (`STRICT_FORBIDDEN=0`).
  3. Run regression blind checks in fresh isolated contexts on 1 `RET=0` control (e.g., `3023561`) and 1 previously passed upset (`3003996` or `3018898`) to confirm zero regression.
  4. Close all temporary Evo tasks cleanly (`status="failed"`, cleanup note).
- **Verification:** All 3 new counts match EvoOntology raw tables 1:1; `STRICT_FORBIDDEN=0`; zero context leakage; zero regression on controls.

---

## Verification Contract

- `py -3.13 -m pytest MCP/supodds-mcp/tests -q` — full MCP suite passes (`>= 259 + new tests`, `0` failed).
- `py -3.13 -m pytest tests -q` — full root suite passes (`>= 127 + new tests`, `0` failed; never use `unittest`).
- `py -3.13 skills/post-review/scripts/okf_lifecycle.py --validate` — `errors: 0, warnings: 0`.
- `evo-semantic.validate_semantics(version="v11-c1")` — `passed: true, errors: []` (with `.evoontology/active.json` remaining `ontology_v11`).
- Live MCP check via `_load_fresh`: `devig_oo_epc_batch` returns `ah_retreated_books_count`, `ah_full_water_books_count`, and `ah_same_line_low_water_count` on `3004003.db` (manual restart only as fallback).
- Zero unauthorized Git commits/pushes/branches (`git status --short` reviewed only).

## Definition of Done

- `U1–U4` implemented with zero changes to `ah_fav_low_water_count`, `vector_14`, or historical JSONL ledgers, and `qualification.source_error` verified compatible with stored `primary-1x2-v3` receipts.
- All `pytest` root & MCP tests, OKF validator, and EvoOntology validator (`version="v11-c1"`) pass cleanly.
- No leftover temporary scripts, dead-end experiments, or unclosed EvoOntology tasks exist.
- Isolated fresh-context `U5` blind retest on `3004003` plus controls completes honestly with `STRICT_FORBIDDEN=0`.
