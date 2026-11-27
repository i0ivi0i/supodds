---
title: Pure-Odds Architecture Refinement (Lead-Lag Microstructure, Venn-Abers Overlap, Bandit Enforcement & Shadow H1-H7) - Plan
type: feat
date: 2026-11-27
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Pure-Odds Architecture Refinement Plan

## Goal Capsule

- **Objective**: Close the four empirical pure-odds pipeline leaks across `supodds` and the sibling local MCP service `sports-math` under strict **Pure-Odds First Principles** ("Everything public is already priced into odds"): (1) stop lagging commercial 1X2 books from overriding leading price-discovery venues (`Pinnacle + Betfair + Asian Handicap`) in early/pre-lineup windows, (2) activate parameter-free Venn-Abers multiprobability dominance checks against parlay overconfidence without dead API surface or magic thresholds, (3) enforce `100%` `bayesian_select_playbooks` + `shadow_candidates` execution on `wiki_scan.matched >= 3` conflicts, and (4) stream structured out-of-sample `H1–H7` shadow observations while surfacing score-masked compliance telemetry in `settle_day.py --phase audit`.
- **Means**: Execute 5 dependency-ordered units (`U1`–`U5`) anchored by `KTD1`–`KTD5`: consolidate market-microstructure lead-lag SSOT (`U1`), add parameter-free Venn-Abers `top1`-vs-challengers overlap diagnostics in `sports-math` and parlay/recovery wiring in `supodds` (`U2`), enforce playbook-only contextual bandit + `shadow_candidates` across Stage 2/3 (`U3`), wire shadow-only `H1–H7` capture and renew starved observation windows (`U4`), and add read-only compliance telemetry + regression tests in `settle_day.py` (`U5`).
- **Authority & Boundaries**: Planning-only until user approves execution (`AGENTS.md §2.2 #7`). Implementation spans `supodds` and the sibling local MCP service repository (`C:\Users\home\.gemini\services\sports-math`). Zero changes to `match-scraper` fundamental/weather/form crawling; zero automated background scraping; zero unauthorized Git commits or pushes (`AGENTS.md §2.2 #5`).
- **Stop Conditions**: Halt and escalate if (a) any existing test in `supodds` (`13` baseline tests) or `sports-math` (`38` baseline tests, including `server.py` `version="1.5.0"` assertion) regresses, (b) `settle_day.py --phase audit` reaches `>= 8000` UTF-8 bytes on `2026-11-26`, (c) any new rule under `skills/` introduces team names, 7-digit `matchId`s, or single-metric hard 1X2 vetoes (violating `H2`), or (d) any contract change breaks backward compatibility with legacy `< 2026-11-27` cards.
- **Execution Profile**: `code` (dual-repo surgical doc/rule consolidation + lightweight Python engine & audit extensions + unit/regression tests + Graphify incremental sync).

---

## Product Contract

### Summary

Empirical corpus forensics across all `73` settled/archived YAML cards (`data/*/cards/*.yaml`) and live `bayesian_health_report` (`95` rows) revealed that prediction-quality leaks and false-confidence parlays stem **not** from missing public fundamentals (standings, weather, recent form, or narrative motivation — which sharp syndicates and closing odds already price in deterministically), but from **four pure-odds pipeline disconnections** where already-built market microstructure knowledge and `sports-math` engines sit inverted or dormant.

### Problem Frame (Empirical Baseline)

1. **Market-Microstructure Lead-Lag Inversion & Rule Duplication**:
   - `skills/deep-analysis/SKILL.md` (lines `105`, `112`) and `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md` (lines `50`, `93`, `100–101`, `107`, `128`) duplicate ~400 characters of unbinding prose verbatim (violating `H3` SSOT and `H4` context economy).
   - The current unbinding rule requires `非体彩欧指全周期升热 >= 60%` (dominated by slow retail/commercial 1X2 books) and only tags `[⚡尖锐-交易所背离]` when Pinnacle *holds* the favorite while Betfair drops and commercial rises `>= 60%`. It misses the canonical Hasbrouck lead-lag regime in early `>3h` pre-lineup windows where **Pinnacle (`177`) + Betfair (`2`) + same-line/downgraded Asian Handicap (`>= 5/7` full water / late rebound)** move against the favorite first while lagging soft 1X2 books remain `< 60%`.
2. **Venn-Abers Calibration Intervals Are Write-Only & Multi-Class Dominance Is Unchecked**:
   - `sports-math` `engines/conformal.py` (`lines 259–287`) stamps `tier: "HIGH_CONVICTION"` purely from single-point LAC `set_size == 1`, blind to early-cutoff cross-market repricing (handled by `U1`) and blind to whether the independent 1-vs-rest Venn-Abers lower bound of `top1` even clears the calibrated upper bound of the strongest challenger (`lo(top1) <= max_{c != top1} hi(c)`).
   - `venn_abers_p_range` is persisted in `9` cards with `0` downstream consumers; moreover, on `5/9` live `2026-11-26` cards `p_hi(top3) > p_hi(top2)`, proving that checking only raw-ranked `top2` misses true isotonic overlap.
3. **Contextual Bandit (`bayesian_select_playbooks`) & `shadow_candidates` Are 100% Dormant**:
   - Across `73` cards, `35` cards (`48%`) had `wiki_scan.matched >= 3`, yet **`0 / 35` (`0%`)** invoked `bayesian_select_playbooks` or recorded `exploration_mode` / `shadow_candidates`.
   - `bayesian_tracker.jsonl` has `role_counts = {primary: 86, residual: 9, shadow: 0}`, leaving `portfolio:1x2_primary` (`38/71 = 53.5%`) in `DRIFT_WATCH` (`cusum_drift_e = 5.0296`) and low-posterior trees unpenalized during seat selection because `03-裁决与交接.md:50` marks the four bandit fields "optional" and neither Stage 2 sealing nor Stage 3 / `settle_day.py` enforces them.
4. **Draft Hypotheses `H1–H7` Are Structurally Starved (`0` Observations Despite `71` Prose Mentions)**:
   - `H1–H7` appear `71` times in free-text card narratives, yet `bayesian_tracker.jsonl` records **`n_obs = 0`** for all seven hypotheses (pushing 6/7 into `STALE_REVIEW`), because Workers never emit structured `{page: "H<k>", direction: "..."}` entries into `wiki_scan.shadow_candidates` — even though `sports-math` `engines/sync.py:180,213–214` already ingests them as `observation_role: "shadow"`.

### Key Decisions

- **KD1 — Pure-Odds Sufficient-Statistic Principle** *(session-settled: user-directed — chosen over scraping standings/weather/recent-6-match form/motivation narratives: public fundamentals are already deterministically priced into sharp & closing betting odds; adding raw fundamental heuristics risks double-counting and feature degradation per Goto et al. 2026 & Grady et al. 2026)*. Governs `R1`, `R2`, `R3`, `R4`, `R5`, `R6`, `R7`, `R8`.
- **KD2 — Early-Cutoff Lead-Lag Guard Without Premature Flipping or Parlay Starvation** *(chosen over blindly flipping `1x2_primary` against `argmax P` at `>3h` pre-lineup, or banning high-odds upset legs on Beijing 22:00 early slates: guards steady/secondary favorite parlays, forces underdog-win three-way audit, allows only underdog/draw upset legs into `博高赔混投`, and surfaces a manual closing-refresh tag)*. Governs `R1`, `R2`.
- **KD3 — Parameter-Free Venn-Abers All-Challenger Overlap Gate** *(chosen over inventing an arbitrary interval-width magic cutoff or checking only raw-ranked `top2`: `lo(top1) <= max_{c != top1} hi(c)` directly tests Vovk & Petej 2014 multiprobability isotonic dominance across both challengers with zero magic numbers and zero dead API fields)*. Governs `R3`, `R4`.
- **KD4 — Mandatory Playbook-Only Bandit Enforcement & Engine Hardening Without Overwriting OO-EPC** *(session-settled: user-approved — chosen over deferring `sports-math` exploration fixes: preserves anti-double-counting, enforces all 4 `wiki_scan` bandit keys on `matched >= 3`, excludes `draft` from BOTH `primary_seat` and `residual_seat` at the engine layer (`engines/bayesian.py`), and replaces `engines/context.py`'s `0/1 -> 0.02` logit double-count cliff with leave-context-out conjugate smoothing)*. Governs `R5`, `R7`.
- **KD5 — Shadow-Only Causal Collection for 1X2 Drafts (`H1/H3/H4/H5/H6`) & AH-Tracked Separation (`H2/H7`)** *(session-settled: user-approved — chosen over extending `sync_day_ledgers` for AH-native shadow ledgering or mis-scoring AH hypotheses as 1X2: locks explicit canonical 1X2 shadow direction mappings for `H1/H3/H4/H5/H6`, reframes `H4` onto explicit 1X2 cold-draw/underdog-unbeaten claim, and marks `H2`/`H7` as AH-settlement tracked outside 1X2 `shadow_candidates`, strictly obeying zero-look-ahead discipline)*. Governs `R6`, `R7`, `R8`.

### Requirements

#### Capability A — Pure-Odds Market-Microstructure Lead-Lag & SSOT

R1. Define the canonical **Two-Tier Price-Discovery Lead-Lag Hierarchy** (Leading Tier: Sharp Pinnacle `177`/`47` + liquid Betfair `2` + same-line/downgraded Asian Handicap `7`-book consensus vs. Lagging Tier: soft European 1X2 books) and **`[⚡领先盘背离]`** (Sub-pattern A, excluding upward AH line upgrades and Betfair `<95%` illiquid-opening normalization; distinct from existing Sub-pattern B `[⚡尖锐-交易所背离]`) in `skills/deep-analysis/wiki/features/de-vigging-oo-epc.md` and `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`, eliminating verbatim ~400-character unbinding prose duplication from `skills/deep-analysis/SKILL.md` lines `105` and `112` while aligning Step 2 (`line 98`) cleanly.

R2. When early/pre-lineup `[⚡领先盘背离]` (Sub-pattern A) fires while lagging commercial 1X2 books remain `< 60%`: (a) preserve `argmax P` discipline against premature flipping, (b) cap confidence at `中`, exclude the match from `稳健 2 串 1` and `次稳对冲 2 串 1`, and restrict any `博高赔混投` inclusion strictly to the **underdog/draw upset side (`受让/冷平`)** (consistent with Sub-pattern B `[⚡尖锐-交易所背离]` + `[🚨临盘搏冷警戒]` so `recommendation/SKILL.md:73` carries one unified, non-contradictory parlay policy), (c) require explicit three-way `受让胜 (Underdog Win)` vs `平 (Draw)` comparison in Step 9 (`selection_and_exclusion`), and (d) emit the manual-only tag **`[🕒临盘纯倍率复核候选]`** in `doubts` and Stage 3 column 6 (never auto-scraping without explicit user command).

#### Capability B — Venn-Abers Epistemic Overlap Guard

R3. Extend `sports-math` `conformal_predict_1x2` (`engines/conformal.py`) with minimal, backward-compatible, parameter-free Venn-Abers dominance diagnostics (`top1_class`, `max_other_hi_class`, `top1_lo_vs_other_max_hi_gap`, `top1_lo_vs_other_max_hi_overlap`) testing `intervals[top1_cls][0] <= max(intervals[c][1] for c != top1_cls) + 1e-12`, preserving all existing return fields, LAC `tier` semantics, and `server.py` `version="1.5.0"` with zero unconsumed API surface.

R4. Persist optional backward-compatible `venn_abers_overlap` (`true | false | null`, mapped from `venn_abers.top1_lo_vs_other_max_hi_overlap`) in Stage 2 cards (`decision.conformal`, compact `comprehensive_assessment`, and `final_answer.verdict`), expand Stage 3 cross-session recovery read window in `recommendation/SKILL.md` (`lines 20, 73`) from `1..35` to `1..80` lines so neither `venn_abers_overlap` nor `wiki_scan` is truncated, and wire active consumption: whenever `venn_abers_overlap == true`, cap confidence at `中` and exclude the match from `稳健 2 串 1` and `次稳对冲 2 串 1` (never acting as a single-metric 1X2 directional veto).

#### Capability C — Contextual Bandit & `H1–H7` Shadow Activation

R5. Promote all four `wiki_scan` bandit keys (`context_bucket`, `exploration_mode`, `residual_selected`, `shadow_candidates` list) from optional to **mandatory** whenever `wiki_scan.matched >= 3` across `03-裁决与交接.md`, `SKILL.md` 工位 3 (locking `candidate_ids` strictly to `playbooks/*.md` so drafts and Route-9 `features/*.md` never hijack `residual_seat`, and raising Worker tool budget on `matched >= 3` from `<= 25` to `<= 28` calls), `04-Worker可靠性协议.md` Stage 2 sealing spot-check, and `recommendation/SKILL.md §3.2` Stage 3 zero-shell validation (legacy pre-rollout cards with `sales_date < 2026-11-27` explicitly exempt).

R6. Wire shadow-only `H1–H7` hypothesis capture in `skills/deep-analysis/SKILL.md` 工位 3 & `03-裁决与交接.md`: whenever a match's pure-odds signature matches an active 1X2-evaluable `H1–H7` draft in `wiki/index.md#四` with an unambiguous 1X2 single/double direction (`主胜|平|客胜|主不败|客不败`), append `{page: "H<k>", direction: "..."}` into `wiki_scan.shadow_candidates` (never passed into `bayesian_select_playbooks.candidate_ids`, auto-ingested by existing `sync_day_ledgers`); perform honest pure-odds stale-window renewal (`2026-12-18T00:00:00Z`, `+21d` per `rolling-validation-anti-leakage.md`) in `wiki/index.md#四` and remove all narrative injury references (`/重伤`, `或伤停 $\ge 8$ 人中轴全灭`, `+核心中轴重伤`) from `H4` (`line 67`).

#### Capability D — Deterministic Compliance Telemetry & Verification

R7. Extend `skills/post-review/scripts/settle_day.py` (`_extract_card` and `--phase audit`) to emit a compact score-masked `governance_audit` summary (`matched_ge3_count`, `bandit_wired_count`, `missing_bandit_ids`, `shadow_total`, `draft_shadow_ids`, `va_overlap_count`, `missing_va_overlap_count`) plus a 1-token per-card bandit status (`b: "ok" | "missing" | "na"`), checking all four bandit keys (including `isinstance(shadow_candidates, list)`), cross-checking `len(playbook wiki_hits) >= 3`, validating `draft_shadow_ids` against `sync.py`'s exact 1X2 direction whitelist, detecting stale `sports-math` MCP reload via `missing_va_overlap_count`, and keeping `2026-11-26` audit `< 5500` UTF-8 bytes (`<< 8000` hard cap) with `conservation_all_ok == True` unchanged.

R8. Add targeted unit/regression tests covering all new deterministic paths in `tests/test_settle_day.py` (`supodds`) and `C:\Users\home\.gemini\services\sports-math\tests\test_server.py` (`sports-math`), and synchronize Graphify via `graphify extract .` upon implementation completion.

### Scope Boundaries

- **In Scope**: Pure-odds microstructure rules & SSOT deduplication (`SKILL.md`, `03`, `04`, `recommendation/SKILL.md`, targeted `wiki/` cards), additive parameter-free Venn-Abers all-challenger overlap summary in `sports-math/engines/conformal.py`, mandatory playbook-only bandit & shadow-only `H1–H7` wiring, read-only compliance telemetry in `settle_day.py`, and unit/regression tests across both repos.
- **Outside This Product's Identity (Explicit Non-Goals — Considered and Not Built)**:
  - Scraping or scoring standings, recent-6-match form, weather forecasts, public motivation narratives, or Crown correct-score tables in `match-scraper` (contradicts `KD1`).
  - Automatic background pre-kickoff re-scraping without explicit user authorization (contradicts `AGENTS.md §4.4`).
  - Overwriting or adjusting OO-EPC 1X2 probabilities using Bayesian playbook posterior hit rates (contradicts anti-double-counting).
  - Unconsumed `sports-math` API bloat (`parlay_caution_flags`, `top1_width`, `max_width`) rejected during review for having zero `supodds` consumers.
  - Backfilling historical cards or fabricating past `H1–H7` / `shadow` observations in `data/bayesian_tracker.jsonl` (violates zero-look-ahead causal discipline).
- **Settled User Scope Decisions (Approved 2026-11-27)**:
  - *Decision 1 (Approved)*: Expand `U3` to also patch `C:\Users\home\.gemini\services\sports-math\engines\bayesian.py` (exclude `draft` from `residual_seat` whenever non-draft candidates exist) and `engines\context.py` (leave-context-out conjugate-smoothed logit transfer eliminating the `0/1 -> 0.02` double-count cliff), plus unit tests in `tests\test_contextual_bayesian.py`.
  - *Decision 2 (Approved)*: Add a deterministic per-hypothesis evaluation mapping in `skills/deep-analysis/wiki/index.md#四` — lock canonical 1X2 shadow directions for `H1`, `H3`, `H4` (explicitly reframed to 1X2 cold-draw / underdog-unbeaten claim matching `false-favorite-trap.md` §四), `H5`, and `H6`, while marking `H2` and `H7` as AH-settlement tracked (`[纯亚盘复盘追踪，不入1X2 shadow_candidates]`).

### Acceptance Examples

AE1. **Early-Cutoff Leading-Market Triple Divergence (`R1`, `R2`)**: On a match evaluated `>3h` pre-kickoff without confirmed lineups where Pinnacle (`177`) shows net bearish de-vig drop (`delta_p_pin < 0` with bearish late drift, not match-day steam), liquid Betfair (`2`, return `>= 95%`) agrees (`delta_p_bf < 0`), AND same-line or downgraded AH (excluding upward line upgrades like `-0.75 -> -1.0`) shows `>= 5/7` full water (`>= 1.00`) or `>= 4/7` late rebound with `0` low-water defenders on the original line, while lagging commercial 1X2 books remain `< 60%` rising: the Worker tags `[⚡领先盘背离]` + `[🕒临盘纯倍率复核候选]`, keeps confidence `<= 中`, explicitly compares `受让胜` vs `平` in Step 9 `selection_and_exclusion`, does NOT auto-scrape, and Stage 3 bars the match from `稳健 2 串 1` / `次稳对冲 2 串 1` while permitting only its `受让/冷平` side in `博高赔混投`.

AE2. **Venn-Abers All-Challenger Interval Overlap Guard (`R3`, `R4`)**: Given calibrated intervals where `top1` (`H`) has `[0.33, 0.50]`, raw `top2` (`A`) has `[0.07, 0.28]`, and raw `top3` (`D`) has `[0.28, 0.38]` (`lo(H) = 0.33 <= max_other_hi = hi(D) = 0.38`), `conformal_predict_1x2` returns `venn_abers.max_other_hi_class == "D"`, `top1_lo_vs_other_max_hi_gap == -0.05`, and `top1_lo_vs_other_max_hi_overlap == True`; Stage 2 persists `venn_abers_overlap: true`, caps confidence at `中`, and Stage 3 bars the match from `稳健 2 串 1` and `次稳对冲 2 串 1` (surviving cross-session `1..80` line recovery).

AE3. **Mandatory Playbook-Only Bandit + Shadow `H1–H7` Compliance (`R5`, `R6`, `R7`)**: A new card with `wiki_scan.matched: 4` that omits `exploration_mode` OR omits the `shadow_candidates` list is caught before sealing in Stage 2 (`04-Worker可靠性协议.md`), blocked in Stage 3 (`recommendation/SKILL.md §3.2`), and flagged in `settle_day.py --phase audit` under `governance_audit.missing_bandit_ids`; conversely, a compliant card passing only `playbooks/*.md` into `bayesian_select_playbooks`, recording `exploration_mode: "bayes_ucb"`, `context_bucket`, `residual_selected`, and `shadow_candidates: [{page: "playbooks/reverse-inducement.md", direction: "主不败"}, {page: "H1", direction: "主不败"}]` passes all gates, reports `missing_bandit_ids: []` and `draft_shadow_ids: ["H1"]` in `audit`, and streams `observation_role: "shadow"` records into `bayesian_tracker.jsonl` via existing `sync_day_ledgers`.

AE4. **Zero Regression on Legacy Dates & Stale-MCP Visibility (`R7`, `R8`)**: Running `settle_day.py --sales-date 2026-11-26 --phase audit` keeps `scores_masked: True`, `conservation_all_ok: True`, UTF-8 byte length `< 5500` bytes (`<< 8000` ceiling), and all `13` baseline `supodds` tests + `38` baseline `sports-math` tests passing alongside new tests; any card where `venn_abers_status == "ok"` yet `venn_abers_overlap` is non-boolean increments `missing_va_overlap_count` to surface an un-restarted `sports-math` MCP process immediately.

---

## Planning Contract

### H1 External Prior-Art & Academic Literature Comparison

| Reference / Prior Art | Scenario / Mechanism | What We Borrow | What We Do NOT Adopt & Tradeoff |
| :--- | :--- | :--- | :--- |
| Goto et al. (2026, `arXiv:2604.17194`); Kaunitz et al. (2017, `arXiv:1710.02824`); Ren & Susnjak (2022, `arXiv:2211.15734`); Wunderlich & Memmert (2020); Buchdahl / Marco Blume (Pinnacle) | Closing-line efficiency & pure-odds sufficient statistic; sharp/exchange prices absorb public fundamentals | Lock 100% pure-odds feature space; prioritize sharp (`177`/`47`), liquid exchange (`2`), and same-line/downgraded AH lead-lag over public narrative fundamentals; isolate early `>3h` cutoffs from closing-line certainty | Reject scraping standings, form, weather, or motivation features (avoids feature bloat & double-counting shown in Grady et al. 2026 Fig. 8) |
| Hasbrouck (1995) Information Share / Sports Betting Microstructure (Sharp vs. Soft Lead-Lag) | Multi-venue price discovery where high-limit sharp books & exchanges update ahead of retail books | Define explicit Two-Tier Lead-Lag (`[⚡领先盘背离]`): leading sharp + liquid exchange + same-line/downgraded AH moves guard steady/hedge parlays & trigger underdog-win audit before lagging commercial 1X2 reaches `60%` | Do NOT auto-flip `1x2_primary` against `argmax P` solely on `>3h` early divergence, and do NOT fire on upward AH line upgrades (`-0.75 -> -1.0`) or illiquid Betfair opening normalization (`<95%` return) |
| Vovk & Petej (2014, `arXiv:1211.0025`) Inductive Venn-Abers Predictors | Multiprobability isotonic calibration yielding valid `[p_lo, p_hi]` intervals | Use parameter-free all-challenger interval overlap `lo(top1) <= max_{c != top1} hi(c)` (`top1_lo_vs_other_max_hi_overlap`) to expose epistemic ambiguity including `top3` inversions | Do NOT invent magic interval-width thresholds, emit dead `parlay_caution_flags` / width API bloat, or use VA intervals as a 1X2 directional veto (`H2` zero magic numbers) |
| Kaufmann et al. (2012) Bayes-UCB; Russo et al. (2018) CTS; Hong et al. (2022) Hierarchical Bandits; Grünwald et al. (2024) Safe Testing | Causal contextual exploration & anytime-valid hypothesis tracking with counterfactual full-information feedback | Enforce playbook-only `bayesian_select_playbooks` on `matched >= 3` and mandatory `shadow_candidates` (plus shadow-only `H1–H7`) so `sync_day_ledgers` collects unbiased counterfactual observations | Do NOT alter OO-EPC probabilities via posterior weights, pass `draft`/`features/*` into `candidate_ids`, or auto-rewrite playbook markdown upon `DRIFT_ALERT` |

### Key Technical Decisions

KTD1. **SSOT Consolidation for Market Microstructure (`U1`)**: Move all deep-handicap unbinding & lead-lag taxonomy prose into exactly two canonical files — `skills/deep-analysis/wiki/features/de-vigging-oo-epc.md` (§1.3 venue hierarchy & `[⚡领先盘背离]` Sub-pattern A/B definitions with upward-upgrade & `<95%` Betfair-return exclusions) and `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md` (§1.3, §二, §四 early-cutoff guard vs. confirmed-liquidation unbinding) — and replace the duplicated ~400-character blocks in `skills/deep-analysis/SKILL.md` (`lines 105, 112`) with concise plain-file markdown pointers (`[OO-EPC §1.3](wiki/features/de-vigging-oo-epc.md)` and `[伪强陷阱 §四](wiki/playbooks/false-favorite-trap.md)`), updating `line 98` cleanly (`H3`/`H4` net token reduction).

KTD2. **Minimal Parameter-Free Venn-Abers All-Challenger Overlap in `sports-math` (`U2`)**: Compute only the 4 actively justified additive keys inside `[sports-math] engines/conformal.py` (`predict_1x2` `va_block`): `top1_class` (highest raw `norm_probs`, tie-break `H > D > A`), `max_other_hi_class` (`argmax_{c != top1} intervals[c][1]`, tie-break `H > D > A`), `top1_lo_vs_other_max_hi_gap` (`round(lo_top1 - max_other_hi, 6)`), and `top1_lo_vs_other_max_hi_overlap` (`bool(lo_top1 <= max_other_hi + 1e-12)`). Set all 4 to `None` when `va_block["status"] != "ok"`. Keep `server.py` `version="1.5.0"` and all existing keys untouched.

KTD3. **Two-Layer Playbook-Only Bandit Enforcement & Recovery Alignment (`U3`, `U5`)**: Lock `bayesian_select_playbooks.candidate_ids` strictly to `playbooks/*.md` (never `H1–H7` drafts or Route 9 `features/*.md`), raise Stage 2 Worker call budget to `<= 28` on `matched >= 3` (`<= 25` on `matched <= 2`), enforce all 4 keys (`exploration_mode`, `context_bucket`, `residual_selected`, `isinstance(shadow_candidates, list)`) at Stage 2 sealing (`04-Worker可靠性协议.md`) and Stage 3 (`recommendation/SKILL.md §3.2`, expanding cross-session recovery read window to `1..80` lines and exempting `sales_date < 2026-11-27`), and surface non-blocking `governance_audit` telemetry (including `missing_va_overlap_count` for stale-MCP detection) in `settle_day.py --phase audit`.

KTD4. **Zero-Code-Change `H1–H7` Shadow Activation (`U4`)**: Leverage the already-tested `sync.py:180,213–214` (`eid.startswith("H")` -> `observation_role="shadow"`) directly by adding a 1-sentence shadow emission contract to Stage 2 (`SKILL.md` 工位 3 & `03-裁决与交接.md`, strictly outside `candidate_ids`) and renewing starved `wiki/index.md#四` `stale_after` dates to `2026-12-18T00:00:00Z` (`+21d`) with honest structural-unwired annotation and full removal of narrative injury wording from `H4`.

KTD5. **Strict UTF-8 Audit Payload Budget Discipline (`U5`)**: Baseline `settle_day.py --sales-date 2026-11-26 --phase audit` measures `4720` UTF-8 bytes (`3604` chars). Keep `governance_audit` + per-card `b` additions under `~400` UTF-8 bytes (`< 5500` UTF-8 bytes total, leaving `> 2500` bytes headroom below the `8000`-byte hard test ceiling) while preserving physical score masking (`full_time` / `half_time` / `home_goals` absent from JSON).

### High-Level Technical Design

```mermaid
flowchart TB
    S1["Stage 1: match-scraper (.db + GATE_FINAL)"] --> S2A["Stage 2 Step 1-2: EvoOntology + devig_oo_epc_batch"]
    S2A --> VA["sports-math: conformal_predict_1x2<br/>LAC + Mondrian + VA top1_lo vs max_other_hi overlap"]
    S2A --> LL["U1 Pure-Odds Lead-Lag Audit<br/>Leading: Pin(177)+Liquid BF(2)+Same/Downgraded AH vs Soft 1X2"]
    S2A --> WS["U3/U4 Wiki 9-Route Scan"]
    WS -->|"matched >= 3 (Mandatory, playbooks/*.md ONLY)"| BS["sports-math: bayesian_select_playbooks<br/>primary_seat + residual_seat + shadow_candidates"]
    WS -->|"Any match matching active 1X2 H1-H7"| SH["Shadow-Only Draft Emission (never in candidate_ids)<br/>{page: Hk, direction} -> shadow_candidates"]
    VA --> D9["Stage 2 Step 9-10: Three-Way Audit & Card Write<br/>cards/{matchId}.yaml (state=ready_to_seal, budget <=28 on matched>=3)"]
    LL -->|"[⚡领先盘背离] + [🕒临盘纯倍率复核候选]"| D9
    BS --> D9
    SH --> D9
    D9 --> SEAL["Main Session Seal (04 §3)<br/>Verify 4 bandit keys + VA overlap when ok + 4 Conservation Laws -> completed"]
    SEAL --> S3["Stage 3: recommendation/SKILL.md (1..80 recovery)<br/>Guard Steady/Hedge Parlays on VA Overlap / Lead-Lag; Allow Upset Side in 博高赔混投"]
    S3 --> PR["Post-Review: settle_day.py --phase audit (U5)<br/>Score-Masked governance_audit (<5500 UTF-8 B) + sync_day_ledgers"]
```

### Assumptions

- Sibling MCP service repository resides at `C:\Users\home\.gemini\services\sports-math`; its server process is restarted/reloaded by the user or host after `U2` modifies `engines/conformal.py`, and `missing_va_overlap_count` (`U5`) + `04 §3` sealing immediately catch any un-restarted server on the first post-`U2` card.
- Existing `data/conformal_calibration.jsonl` (`62+` causal rows, `>= 50` Venn-Abers threshold) and `data/bayesian_tracker.jsonl` (`95` rows) remain intact and untouched during code/rule edits.
- `docs_root` is `docs` (verified in `.compound-engineering/config.yaml:25`), `config.local.yaml` is absent, and `docs/plans` is not git-ignored.
- Untracked `data/2026-11-27/` may already exist on disk; if pre-rollout cards exist on `2026-11-27`, rollout should either precede Stage 2 runs on `2026-11-27` or treat pre-rollout cards as read-only historical cards.

### Implementation Constraints

- **Dual-Repo Boundary**: `U1`, `U3`, `U4`, `U5` and the `supodds` portion of `U2` modify files in `supodds`; the Python engine portion of `U2` modifies `C:\Users\home\.gemini\services\sports-math` (`engines/conformal.py`, `tests/test_server.py`). Neither repo may be `git commit`ted or `git push`ed until the user explicitly authorizes Git submission (`AGENTS.md §2.2 #5`).
- **H2 Quantitative Anti-Degradation Triad**: Zero team names, zero 7-digit `matchId`s inside `skills/`, zero single-match reactive patches, zero arbitrary unanchored magic thresholds, zero future leakage (`cutoff_time < kickoff_at`).
- **H3 SSOT & H4 Context Economy**: Eliminate rule duplication in `SKILL.md` (`net line/char reduction` in `SKILL.md:105/112`); keep Stage 2 Worker tool budget `<= 25` calls (`<= 28` on `matched >= 3`) and card target `~14 KB`.
- **Zero Temp Scripts (`AGENTS.md §2.2 #3`)**: Do not create `.ps1/.sh/.bat/.py` helper scripts or `tmp_*` files during implementation or verification.
- **Graphify Incremental Sync (`AGENTS.md §八`)**: After completing `U1`–`U5` edits to `skills/` and `wiki/`, run `graphify extract .` per `skills/post-review/references/03-巡检与Evo环境.md:23`.

---

## Implementation Units

### U1. Pure-Odds Market-Microstructure Lead-Lag & SSOT Consolidation

- **Goal**: Establish Two-Tier Price-Discovery Lead-Lag (`[⚡领先盘背离]` + manual-only `[🕒临盘纯倍率复核候选]`, excluding upward AH upgrades and illiquid Betfair opening normalization) in its sole canonical Wiki owners, unify Sub-pattern A/B parlay eligibility, and remove verbatim ~400-character unbinding prose duplication from `skills/deep-analysis/SKILL.md`.
- **Requirements Covered**: `R1`, `R2` (Key Decisions `KD1`, `KD2`, `KTD1`).
- **Files to Modify (`supodds`)**:
  - `skills/deep-analysis/wiki/features/de-vigging-oo-epc.md` (`lines 104–118`, §1.3)
  - `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md` (`lines 50`, `93`, `99–108`, `128`)
  - `skills/deep-analysis/SKILL.md` (`lines 98`, `105`, `112`)
  - `skills/recommendation/SKILL.md` (`line 62` column-6 tag surfacing; `line 73` unified Sub-pattern A/B parlay policy co-edited cleanly with `U2`)
- **Detailed Design**:
  1. In `wiki/features/de-vigging-oo-epc.md` (§1.3): add a concise **Two-Tier Price-Discovery Lead-Lag Hierarchy** note distinguishing **Leading Price-Discovery Venues** (Pinnacle `177`/`47`, liquid Betfair `2` with return `>= 95%`, same-line/downgraded Asian Handicap 7-book consensus) from **Lagging Retail/Commercial 1X2 Venues**. Formally define two distinct emitted lead-lag tags:
     - *Sub-pattern A (`[⚡领先盘背离]` — Sharp + Exchange + AH Leading Divergence)*: `177 平博` shows bearish de-vig drift (`delta_p_pin < 0` without late match-day favorite steam), liquid `2 必发` (return `>= 95%`; if non-Core-4 Betfair is legally absent/illiquid, degrade cleanly to `177 平博` + AH consensus) confirms `delta_p_bf < 0`, AND **same-line or downgraded AH** (`h_latest` unchanged or shallower; explicitly **excluding upward line upgrades** like `-0.75 -> -1.0`) shows `>= 5/7` full water (`>= 1.00`) or `>= 4/7` late rebound with `0` low-water defenders on the original line, while lagging commercial 1X2 books remain `< 60%` full-cycle rise;
     - *Sub-pattern B (`[⚡尖锐-交易所背离]` — Existing Sharp-vs-Exchange Split)*: Pinnacle holds/backs the favorite while liquid Betfair nets `>= 2.0pp` retreat and commercial 1X2 `>= 60%` rises against the favorite.
  2. In `wiki/playbooks/false-favorite-trap.md` (§1.3, §二 #4, §四): make this card the **single Canonical Owner** of deep-handicap liquidation unbinding and the **Early-Cutoff vs. Near-Closing Microstructure Fork**:
     - Under **Early-Cutoff / Pre-Lineup `[⚡领先盘背离]` (Sub-pattern A, lagging commercial `< 60%`)**: do NOT mechanically flip `1x2_primary` away from `argmax P`; instead (i) cap confidence at `中`, exclude from `稳健 2 串 1` and `次稳对冲 2 串 1`, and allow only the **underdog/draw upset side (`受让/冷平`)** in `博高赔混投` (unified with Sub-pattern B `[⚡尖锐-交易所背离]` + `[🚨临盘搏冷警戒]`), (ii) require explicit Step 9 three-way audit of `受让胜 (Underdog Win)` vs `平 (Draw)` in `selection_and_exclusion`, and (iii) emit manual-only `[🕒临盘纯倍率复核候选]` (strictly prohibiting auto-scraping without user command).
     - Under **Confirmed-Lineup / Full Commercial Consensus (`>= 60%`)**: preserve the existing full-liquidation unbinding criteria cleanly in this single file.
     - Refresh `generated.at` timestamp cleanly without altering verified historical citations.
  3. In `skills/deep-analysis/SKILL.md`:
     - `line 98` (Step 2 欧指): align three-way cross-check wording to cover both `[⚡领先盘背离]` (Sub-pattern A) and `[⚡尖锐-交易所背离]` (Sub-pattern B) with pointer to `[OO-EPC §1.3](wiki/features/de-vigging-oo-epc.md)`.
     - `lines 105` and `112`: delete the duplicated ~400-character deep-handicap unbinding blocks verbatim, replacing them with crisp pointer clauses citing `[OO-EPC §1.3](wiki/features/de-vigging-oo-epc.md)` and `[伪强陷阱 §四](wiki/playbooks/false-favorite-trap.md)`, plus the `[⚡领先盘背离]` / `[🕒临盘纯倍率复核候选]` emission contract.
  4. In `skills/recommendation/SKILL.md` (`line 62`, `line 73`): surface `[⚡领先盘背离]` and `[🕒临盘纯倍率复核候选]` at the front of column 6 alongside `[⚡尖锐-交易所背离]` / `[🚨临盘搏冷警戒]`, and unify §3.1 (`line 73`) so both tags bar `稳健 2 串 1` & `次稳对冲 2 串 1` while permitting only their `受让/冷平` side in `博高赔混投`.
- **Test Scenarios**:
  - Structural SSOT check: `非体彩欧指全周期升热` appears `0` times in `skills/deep-analysis/SKILL.md` (down from `2` pre-change) and exists strictly in its canonical Wiki owner `false-favorite-trap.md`.
  - Pure-odds check: zero team names, zero 7-digit `matchId`s, and zero fundamental/weather/form scraping terms added.
- **Verification**: Run Gate `G1` in `## Verification Contract`.

---

### U2. Conformal Venn-Abers All-Challenger Overlap Diagnostic & Parlay Guard

- **Goal**: Expose minimal, parameter-free Venn-Abers all-challenger overlap diagnostics (`lo(top1) <= max_{c != top1} hi(c)`) from `sports-math` and actively consume them in `supodds` (including safe `1..80` line recovery and stale-MCP detection).
- **Requirements Covered**: `R3`, `R4` (Key Decisions `KD1`, `KD3`, `KTD2`).
- **Dependencies**: `U1` (shares `SKILL.md` and `recommendation/SKILL.md`).
- **Files to Modify**:
  - `C:\Users\home\.gemini\services\sports-math\engines\conformal.py` (`lines 247–314`, `predict_1x2`)
  - `C:\Users\home\.gemini\services\sports-math\tests\test_server.py` (`TestConformalEngine`)
  - `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md` (`lines 49–52`, `69–76`)
  - `skills/deep-analysis/references/03-裁决与交接.md` (`lines 34–36`, `84–96`, `135`)
  - `skills/deep-analysis/SKILL.md` (`line 105`, `line 116`)
  - `skills/recommendation/SKILL.md` (`lines 20`, `73`)
- **Detailed Design**:
  1. In `C:\Users\home\.gemini\services\sports-math\engines\conformal.py` (`predict_1x2`):
     - Keep `server.py` (`version="1.5.0"`), all existing return fields, and LAC `tier` (`HIGH_CONVICTION | DUAL_NEEDED | HIGH_ENTROPY_NO_PARLAY`) 100% untouched.
     - When `va_block["status"] == "ok"` (`n_cal >= min_venn_abers`):
       - Find `top1_cls = max(range(3), key=lambda k: (norm_probs[k], -k))` (deterministic tie-break `H > D > A`, converted to class letter).
       - Among `others = [c for c in cls.CLASSES if c != top1_cls]`, find `max_other_hi_cls = max(others, key=lambda c: (intervals[c][1], -cls.CLASSES.index(c)))` and `max_other_hi = intervals[max_other_hi_cls][1]`.
       - Add exactly 4 parameter-free keys to `va_block`:
         - `top1_class`: `top1_cls`
         - `max_other_hi_class`: `max_other_hi_cls`
         - `top1_lo_vs_other_max_hi_gap`: `round(intervals[top1_cls][0] - max_other_hi, 6)`
         - `top1_lo_vs_other_max_hi_overlap`: `bool(intervals[top1_cls][0] <= max_other_hi + 1e-12)`
     - When `va_block["status"] != "ok"` (including `insufficient_calibration`), set those 4 keys to `None` so callers see a stable schema. Do NOT add unconsumed `parlay_caution_flags` or width fields.
  2. In `C:\Users\home\.gemini\services\sports-math\tests\test_server.py`: add 3 tests in `TestConformalEngine`:
     - `test_venn_abers_overlap_false_on_clear_favorite_separation`: verifies `top1_lo_vs_other_max_hi_overlap is False` and `top1_lo_vs_other_max_hi_gap > 0`.
     - `test_venn_abers_overlap_true_catches_top3_hi_inversion`: constructs a causal ledger + query where `hi(top3) > hi(top2)` and `lo(top1) <= hi(top3)` while `lo(top1) > hi(top2)`, verifying `max_other_hi_class == top3`, `top1_lo_vs_other_max_hi_gap <= 0`, and `top1_lo_vs_other_max_hi_overlap is True`.
     - `test_venn_abers_unready_sets_overlap_fields_to_none`: verifies `n_cal < 50` returns `None` for all 4 additive keys.
  3. In `supodds`:
     - `wiki/evaluation/conformal-prediction-and-venn-abers.md`: document `top1_lo_vs_other_max_hi_overlap` as a parameter-free all-challenger isotonic dominance check (still strictly NOT a directional 1X2 veto; clarify that early-cutoff favorite blind spots on steep favorites are guarded by `U1`'s `[⚡领先盘背离]`).
     - `03-裁决与交接.md`: add optional backward-compatible `venn_abers_overlap: false | true | null` to `decision.conformal` (`line 96`) and compact `comprehensive_assessment` / `final_answer.verdict` (`line 35`, `135`).
     - `SKILL.md` (`line 105`, `116`): explicitly map `venn_abers.top1_lo_vs_other_max_hi_overlap` into card/verdict field `venn_abers_overlap`, noting that `venn_abers_overlap == true` caps confidence at `中` and is forwarded in compact `final_answer.verdict`.
     - `recommendation/SKILL.md` (`lines 20`, `73`): expand cross-session recovery header read window from `1..35` to `1..80` lines (covering both `comprehensive_assessment.venn_abers_overlap` and `memory_summary.wiki_scan`), and bar `venn_abers_overlap == true` from `稳健 2 串 1` and `次稳对冲 2 串 1`.
- **Test Scenarios**:
  - `py -3.13 -m unittest discover -s C:\Users\home\.gemini\services\sports-math\tests -p "test_*.py"` passes all `41` tests (`38` existing + `3` new).
- **Verification**: Run Gates `G2` and `G3` in `## Verification Contract`.

---

### U3. Mandatory Playbook-Only Contextual Bandit (`bayesian_select_playbooks`) & `shadow_candidates` Enforcement

- **Goal**: Close the `0/35` execution gap by making all four `wiki_scan` bandit keys mandatory whenever `wiki_scan.matched >= 3`, restricting `candidate_ids` strictly to `playbooks/*.md`, adjusting Worker tool budget for `matched >= 3`, and enforcing at Stage 2 sealing and Stage 3 zero-shell validation.
- **Requirements Covered**: `R5` (Key Decisions `KD4`, `KTD3`).
- **Dependencies**: `U2` (avoids edit collisions on `SKILL.md`, `03-裁决与交接.md`, and `recommendation/SKILL.md`).
- **Files to Modify (`supodds` + `sports-math`)**:
  - `C:\Users\home\.gemini\services\sports-math\engines\bayesian.py` (`lines 784–814`, exclude `draft` from `residual_seat` whenever non-draft candidates exist)
  - `C:\Users\home\.gemini\services\sports-math\engines\context.py` (`lines 211–225`, leave-context-out conjugate-smoothed logit transfer eliminating `0/1 -> 0.02` double-count cliff)
  - `C:\Users\home\.gemini\services\sports-math\tests\test_contextual_bayesian.py` (`lines 201–204` + new `0/1` vs `0/2` shrinkage test)
  - `skills/deep-analysis/references/03-裁决与交接.md` (`line 50`)
  - `skills/deep-analysis/SKILL.md` (`line 8`, `line 43`, `line 88`)
  - `skills/deep-analysis/references/04-Worker可靠性协议.md` (`line 26`)
  - `skills/recommendation/SKILL.md` (`line 82`, §3.2)
- **Detailed Design**:
  1. In `03-裁决与交接.md` (`line 50`): replace `# matched >= 3 时按需写后 4 项可选冻结字段` with an explicit **Mandatory Contract**: when `wiki_scan.matched >= 3`, all four keys — `context_bucket`, `exploration_mode` (`bayes_ucb | contextual_ts`), `residual_selected`, and `shadow_candidates` (list of `{page, direction}`) — are **required** (`shadow_candidates: []` is allowed ONLY if no unpicked playbook/draft maps to a valid 1X2 single/double direction and `conflict_reason` states why); when `matched <= 2`, `exploration_mode` is omitted or `"not_required"`.
  2. In `skills/deep-analysis/SKILL.md` (`line 8`, `line 43`, `line 88`):
     - Explicitly mark `bayesian_select_playbooks` as **必调（非可选）** whenever `wiki_scan.matched >= 3`, and lock `candidate_ids` strictly to **`playbooks/*.md` ONLY** (never pass `H1–H7` drafts or Route 9 `features/*.md`; if `matched >= 3` includes Route 9 leaving only 2 distinct playbooks, calling `bayesian_select_playbooks` on those 2 playbooks with `shadow_candidates: []` + any matched `H1–H7` is valid).
     - Raise Stage 2 Worker tool budget on `matched >= 3` conflicts from `<= 25` to **`<= 28` calls** (`<= 25` unchanged on `matched <= 2`) and clarify that unpicked `shadow_candidates` may be direction-tagged from `index.md` routing without forcing extra full-file `not:` reads beyond the `<= 4` Wiki read budget.
     - Clarify that `primary_seat` / `residual_seat` ordering governs seat selection (without ever altering OO-EPC probabilities) unless overridden by documented `not:` falsification.
  3. In `04-Worker可靠性协议.md` (`line 26` §3 item 2): add explicit pre-seal spot-checks before `finish_ontology_task(status="completed")`:
     - Verify `wiki_scan.matched >= 3 => exploration_mode in ("bayes_ucb","contextual_ts") & context_bucket & residual_selected & isinstance(shadow_candidates, list)`;
     - Verify `decision.conformal.venn_abers_status == "ok" => venn_abers_overlap is bool` (catches stale un-restarted `sports-math` MCP server immediately);
     - If either check fails, treat as incomplete segment and repair on the same card before sealing.
  4. In `recommendation/SKILL.md` (`line 82` §3.2 `Wiki 路由校验`): add zero-shell gate checking that newly sealed cards (`sales_date >= 2026-11-27`) with `wiki_scan.matched >= 3` carry valid `exploration_mode`, `context_bucket`, `residual_selected`, AND `shadow_candidates` list (reusing Stage 2 `04 §3` pre-seal verification in same-session flow or the `1..80` line recovery header cross-session; cards with `sales_date < 2026-11-27` explicitly exempt).
- **Test Scenarios**:
  - `03-裁决与交接.md` contains `0` occurrences of `可选冻结字段` and explicitly mandates all 4 `wiki_scan` bandit keys on `matched >= 3`.
  - `04-Worker可靠性协议.md` and `recommendation/SKILL.md` both contain explicit `exploration_mode` + `shadow_candidates` checks.
- **Verification**: Run Gate `G4` in `## Verification Contract`.

---

### U4. Shadow-Only Pure-Odds `H1–H7` Hypothesis Capture & Stale Triage

- **Goal**: Activate zero-bias out-of-sample `H1–H7` e-process tracking through existing `wiki_scan.shadow_candidates` -> `sync_day_ledgers` plumbing (strictly excluded from `bayesian_select_playbooks.candidate_ids`), renew starved `stale_after` observation windows honestly, and strip all residual narrative injury wording from `H4`.
- **Requirements Covered**: `R6` (Key Decisions `KD1`, `KD5`, `KTD4`).
- **Dependencies**: `U3` (shares `SKILL.md` 工位 3 & `03-裁决与交接.md:50`).
- **Files to Modify (`supodds`)**:
  - `skills/deep-analysis/SKILL.md` (`line 88`, 工位 3)
  - `skills/deep-analysis/references/03-裁决与交接.md` (`line 50`)
  - `skills/deep-analysis/wiki/index.md` (`lines 60–70`, §四 待验证池)
  - `skills/deep-analysis/wiki/evaluation/bayesian-updating-and-eprocess-tracker.md` (`line 78`)
- **Detailed Design**:
  1. In `SKILL.md` (`line 88`) and `03-裁决与交接.md` (`line 50`): add a concise 1-sentence shadow-only draft rule: on **any** match (regardless of `wiki_scan.matched`), if the match's pure-odds signature fits an active 1X2-evaluable `H1–H7` draft in `wiki/index.md#四` with an unambiguous 1X2 single/double direction (`主胜|平|客胜|主不败|客不败`), append `{page: "H<k>", direction: "..."}` to `wiki_scan.shadow_candidates` (strictly shadow-only for `sync_day_ledgers` e-process accumulation; **never** passed into `bayesian_select_playbooks.candidate_ids`, never permitted to enter `primary_seat` or `residual_seat`).
  2. In `wiki/index.md` (`lines 60–70` §四):
     - Triage the `6` starved `STALE_REVIEW` drafts (`H1, H2, H3, H4, H6, H7`) honestly: set `stale_after: 2026-12-18T00:00:00Z` (`+21d` from `2026-11-27` per `rolling-validation-anti-leakage.md:147`) and annotate status as `draft ⏳ 2026-11-27 首接 shadow_candidates 结构化观测（前序 0 观测系未接线，非证伪）` (keeping `H5`'s `2026-12-17T00:00:00Z` window intact and annotated consistently).
     - Clean ALL three narrative injury references from `H4` (`line 67`): remove `/重伤` from the title, `或伤停 $\ge 8$ 人中轴全灭` from the trigger, and `+核心中轴重伤` from the Fold boundary, and explicitly lock the **per-hypothesis evaluation mapping** per Decision 2: `H1` (`受让方不败` → `主不败`/`客不败`), `H3` (`平`), `H4` (explicit 1X2 cold-draw / underdog-unbeaten claim matching `false-favorite-trap.md` §四 → `主不败`/`客不败`/`平`), `H5` (`让球方胜` → `主胜`/`客胜`), `H6` (`主不败`/`客不败`/`平` 按受让/均势方) feed 1X2 `shadow_candidates`, whereas `H2` and `H7` are explicitly marked `[纯亚盘复盘追踪，不入1X2 shadow_candidates]`.
     - Zero fabrication of historical observations; preserve historical cold-start notes verbatim as non-ledger reference only.
  3. In `wiki/evaluation/bayesian-updating-and-eprocess-tracker.md` (`line 78`): document that `wiki_scan.shadow_candidates` accepts both unpicked `playbooks/*.md` candidates (on `matched >= 3`) and shadow-only `H1–H7` pure-odds triggers (on any match, excluded from `candidate_ids`), auto-ingested via `sync_day_ledgers` (`observation_role="shadow"`).
- **Test Scenarios**:
  - Verify `wiki/index.md` §四 has zero remaining `2026-11-26` / `2026-11-27` expired `stale_after` tags and `H4` contains zero `伤停|重伤` wording.
  - Verify `sync.py`-compatible `{page: "H1", direction: "主不败"}` shadow detection in `U5` sandbox test.
- **Verification**: Run Gate `G5` in `## Verification Contract`.

---

### U5. Deterministic Compliance Telemetry in `settle_day.py` & Regression Tests

- **Goal**: Surface deterministic, score-masked compliance visibility for contextual bandit execution (all 4 keys + playbook-count cross-check), valid-direction `H1–H7` shadows, and `venn_abers_overlap` / stale-MCP detection directly in `settle_day.py --phase audit`, locked by regression tests under the real `< 5500` (`<< 8000`) UTF-8 byte budget.
- **Requirements Covered**: `R7`, `R8` (Key Decisions `KD4`, `KD5`, `KTD3`, `KTD5`).
- **Dependencies**: `U2`, `U3`, `U4` (consumes finalized YAML schema keys).
- **Files to Modify (`supodds`)**:
  - `skills/post-review/scripts/settle_day.py` (`lines 481–566` `_extract_card`, `lines 610–645` `--phase audit` output)
  - `tests/test_settle_day.py` (new compliance test class)
- **Detailed Design**:
  1. In `skills/post-review/scripts/settle_day.py`:
     - Define module-level `_VALID_1X2_SHADOW_DIRS = frozenset({"主胜", "胜", "平", "平局", "客胜", "负", "主不败", "客不败"})` matching `sports-math/engines/sync.py:189-191`.
     - In `_extract_card`:
       - Parse `wiki_scan = ms.get("wiki_scan") if isinstance(ms.get("wiki_scan"), dict) else {}` and `wiki_hits = ms.get("wiki_hits") if isinstance(ms.get("wiki_hits"), list) else []`.
       - Compute `matched = int(wiki_scan.get("matched") or 0)` (safe fallback `0`) and `playbook_hits_count = sum(1 for h in wiki_hits if isinstance(h, dict) and _clean_str(h.get("page")).startswith("playbooks/"))`.
       - `needs_bandit = (matched >= 3) or (playbook_hits_count >= 3)` (prevents dodging enforcement by under-reporting `matched`).
       - `raw_shadows = wiki_scan.get("shadow_candidates")`; `has_shadow_list = isinstance(raw_shadows, list)`.
       - `bandit_status`: `"na"` if `not needs_bandit` else (`"ok"` if `_clean_str(wiki_scan.get("exploration_mode")) in ("bayes_ucb", "contextual_ts") and _clean_str(wiki_scan.get("context_bucket")) and _clean_str(wiki_scan.get("residual_selected")) and has_shadow_list` else `"missing"`).
       - From `shadow_list = [x for x in (raw_shadows or []) if isinstance(x, dict)]`, compute `shadow_count = len(shadow_list)` and sorted unique `draft_shadow_ids`: include `page` matching `^H\d+$` ONLY when `re.sub(r"[（(][^）)]*[）)]", "", _clean_str(x.get("direction"))).strip() in _VALID_1X2_SHADOW_DIRS` (prevents false-positive audit credit for directions `sync_day_ledgers` would drop).
       - In `conformal`: extract `venn_abers_status = _clean_str(conf.get("venn_abers_status"))` and `venn_abers_overlap = conf.get("venn_abers_overlap", ca.get("venn_abers_overlap"))` (keeping `None` on legacy cards); flag `missing_va_overlap = (venn_abers_status == "ok" and not isinstance(venn_abers_overlap, bool))`.
       - Do **NOT** add `missing_bandit` or `missing_va_overlap` to `conservation_issues` (keeps legacy `< 2026-11-27` cards `conservation_ok: True`).
     - In `_compute_day_bundle(..., mask_scores=True)` (`--phase audit`):
       - Add compact top-level `governance_audit` dict:
         ```python
         "governance_audit": {
             "matched_ge3_count": matched_ge3_count,
             "bandit_wired_count": bandit_wired_count,
             "missing_bandit_ids": missing_bandit_ids,
             "shadow_total": shadow_total,
             "draft_shadow_ids": sorted(all_draft_shadows),
             "va_overlap_count": va_overlap_count,
             "missing_va_overlap_count": missing_va_overlap_count,
         }
         ```
       - In each compact card dict (`compact_cards`), add 1 concise key `"b": c["bandit_status"]` (`"ok"|"missing"|"na"`) and `"va_ov": c["conformal"]["venn_abers_overlap"]` only when boolean (keeps `2026-11-26` audit `< 5500` UTF-8 bytes `<< 8000` bytes).
  2. In `tests/test_settle_day.py`:
     - Add `TestPureOddsGovernanceAudit` with 3 unit tests:
       1. `test_audit_flags_missing_bandit_or_missing_shadow_list_and_stale_va`: sandbox cards testing (a) `matched: 4` missing `exploration_mode`, (b) `matched: 4` with `exploration_mode`/`context_bucket`/`residual_selected` present but `shadow_candidates` omitted, and (c) `venn_abers_status: "ok"` missing `venn_abers_overlap`; asserts `missing_bandit_ids` catches both, `missing_va_overlap_count == 1`, `scores_masked is True`, and zero score strings in JSON.
       2. `test_audit_passes_wired_bandit_valid_draft_shadows_and_va_overlap`: sandbox card with `matched: 4`, valid `exploration_mode: "bayes_ucb"`, `context_bucket`, `residual_selected`, `shadow_candidates: [{"page": "H1", "direction": "主不败"}, {"page": "H7", "direction": "受让不败"}, {"page": "playbooks/reverse-inducement.md", "direction": "主不败"}]`, and `venn_abers_overlap: true` asserts `missing_bandit_ids == []`, `bandit_wired_count == 1`, `shadow_total == 3`, `draft_shadow_ids == ["H1"]` (invalid AH-only `H7` excluded!), `va_overlap_count == 1`, `missing_va_overlap_count == 0`, and card `b == "ok"`.
       3. `test_audit_legacy_cards_stay_under_8kb_utf8_and_conservation_ok`: confirms golden `2026-11-26` audit JSON UTF-8 byte length `< 5500` (`< 8000`), `scores_masked is True`, `conservation_all_ok is True`, and `governance_audit` present with expected keys.
- **Test Scenarios**:
  - `py -3.13 -m unittest discover -s tests -p "test_*.py"` passes all `16` tests (`13` baseline + `3` new).
  - Live `settle_day.py --sales-date 2026-11-26 --phase audit` returns valid JSON `< 5500` UTF-8 bytes (`<< 8000`) with `governance_audit` present and `scores_masked: true`.
- **Verification**: Run Gate `G6` in `## Verification Contract`.

---

## Verification Contract

Every predicate below fails on the pre-change baseline (`2026-11-27`) and fails loudly (non-zero exit code) if any requirement is missed:

| Gate | Target Unit | Pre-Change Measured Baseline | Post-Change Pass Criterion | Executable PowerShell Command |
| :--- | :--- | :--- | :--- | :--- |
| G1 | U1 | `SKILL.md` has `2` matches of `非体彩欧指全周期升热`; all 4 target files have `0` matches of `领先盘背离` | `0` matches of `非体彩欧指全周期升热` in `SKILL.md`; **each** of the 4 files independently has `>= 1` match of `领先盘背离` | `if ((Select-String -Path 'skills\deep-analysis\SKILL.md' -Pattern '非体彩欧指全周期升热').Count -ne 0) { exit 1 }; @('skills\deep-analysis\SKILL.md','skills\deep-analysis\wiki\features\de-vigging-oo-epc.md','skills\deep-analysis\wiki\playbooks\false-favorite-trap.md','skills\recommendation\SKILL.md') \| ForEach-Object { $c=(Select-String -Path $_ -Pattern '领先盘背离').Count; Write-Output "$_ : $c"; if ($c -lt 1) { exit 1 } }` |
| G2 | U2 (`sports-math`) | `0` matches of `top1_lo_vs_other_max_hi_overlap` in `engines\conformal.py`; `38` tests | `>= 2` matches of `top1_lo_vs_other_max_hi_overlap` in `engines\conformal.py`; `41` tests OK (`0` failures, `version="1.5.0"` intact) | `if ((Select-String -Path 'C:\Users\home\.gemini\services\sports-math\engines\conformal.py' -Pattern 'top1_lo_vs_other_max_hi_overlap').Count -lt 2) { exit 1 }; py -3.13 -m unittest discover -s 'C:\Users\home\.gemini\services\sports-math\tests' -p 'test_*.py' -v` |
| G3 | U2 (`supodds`) | All 3 files (`03-裁决与交接.md`, `SKILL.md`, `recommendation/SKILL.md`) have `0` matches of `venn_abers_overlap` | **Each** of the 3 files independently has `>= 1` match of `venn_abers_overlap`, and `recommendation/SKILL.md` reads `1..80` on cross-session recovery | `@('skills\deep-analysis\references\03-裁决与交接.md','skills\deep-analysis\SKILL.md','skills\recommendation\SKILL.md') \| ForEach-Object { $c=(Select-String -Path $_ -Pattern 'venn_abers_overlap').Count; Write-Output "$_ : $c"; if ($c -lt 1) { exit 1 } }` |
| G4 | U3 | `1` match of `可选冻结字段` in `03-裁决与交接.md`; `0` matches of `exploration_mode` in `04-Worker可靠性协议.md` and `recommendation/SKILL.md` | `0` matches of `可选冻结字段` in `03-裁决与交接.md`; **each** of `04-Worker可靠性协议.md` and `recommendation/SKILL.md` has `>= 1` match of `exploration_mode` and `shadow_candidates` | `if ((Select-String -Path 'skills\deep-analysis\references\03-裁决与交接.md' -Pattern '可选冻结字段').Count -ne 0) { exit 1 }; @('skills\deep-analysis\references\04-Worker可靠性协议.md','skills\recommendation\SKILL.md') \| ForEach-Object { $c=(Select-String -Path $_ -Pattern 'exploration_mode').Count; $s=(Select-String -Path $_ -Pattern 'shadow_candidates').Count; Write-Output "$_ : exp=$c sh=$s"; if ($c -lt 1 -or $s -lt 1) { exit 1 } }` |
| G5 | U4 | `wiki/index.md` §四 has `6` expired `2026-11-26`/`2026-11-27` `stale_after` tags and `H4` line has `伤停`/`重伤`; `SKILL.md` has `0` matches of `H1–H7` | `0` expired `2026-11-26`/`2026-11-27` `stale_after` tags and `0` `伤停\|重伤` terms on the `H4` line in `wiki/index.md`; `>= 1` match of `H1–H7` shadow wiring in `SKILL.md` | `if ((Select-String -Path 'skills\deep-analysis\wiki\index.md' -Pattern 'stale_after: 2026-11-2[67]').Count -ne 0) { exit 1 }; if ((Select-String -Path 'skills\deep-analysis\wiki\index.md' -Pattern 'H4.*(伤停\|重伤)').Count -ne 0) { exit 1 }; if ((Select-String -Path 'skills\deep-analysis\SKILL.md' -Pattern 'H1[–-]H7').Count -lt 1) { exit 1 }` |
| G6 | U5 | `0` matches of `governance_audit` in `settle_day.py`; `13` tests; `2026-11-26` audit `4720` UTF-8 bytes (`3604` chars) | `16` tests OK (`0` failures); `2026-11-26` audit JSON includes `governance_audit`, `scores_masked: true`, `conservation_all_ok: true`, and UTF-8 byte length `< 5500` (`< 8000`) | `py -3.13 -m unittest discover -s tests -p 'test_*.py' -v; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; $raw = (py -3.13 skills/post-review/scripts/settle_day.py --sales-date 2026-11-26 --phase audit) -join "`n"; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; $bytes = [System.Text.Encoding]::UTF8.GetByteCount($raw); Write-Output "UTF8_BYTES=$bytes"; if ($bytes -ge 8000 -or $raw -notmatch '"governance_audit"' -or $raw -notmatch '"scores_masked":\s*true' -or $raw -notmatch '"conservation_all_ok":\s*true') { exit 1 }` |
| G7 | H2 Anti-Overfit & Dual-Repo Hygiene | N/A (diff hygiene check) | Zero 7-digit `matchId`s or team names added in `git diff -- skills/` (synthetic `tests/` fixtures excluded); zero temp scripts in `git status` across both repos | `$bad = git diff --unified=0 -- skills/ \| Select-String '^\+[^+]' \| Select-String '\b\d{7}\b'; if ($bad) { $bad; exit 1 }; git status --short; git -C 'C:\Users\home\.gemini\services\sports-math' status --short` |
| G8 | Graphify Sync | Graphify pre-edit snapshot | Incremental Graphify rebuild completes via `graphify extract .` (`skills/post-review/references/03-巡检与Evo环境.md:23`) and `query_graph` resolves updated `source_file/source_location` | `graphify extract .` (or host official incremental Graphify skill entry) |

---

## Definition of Done

1. **U1–U5 Complete**: All five implementation units landed in `supodds` and sibling `C:\Users\home\.gemini\services\sports-math` with zero residual placeholders, zero duplicated unbinding prose in `SKILL.md`, and zero fundamental/weather/form scraping added.
2. **All Verification Gates Green**: `G1`–`G8` pass with exit code `0` (`16/16` `supodds` tests, `41/41` `sports-math` tests, `settle_day.py --phase audit` `< 5500` UTF-8 bytes `<< 8000` and score-masked, `H2` `skills/` diff audit clean, Graphify synced).
3. **Zero Side-Effects & Git Hygiene**: No temporary `.py/.ps1/.js/.sh/.txt` artifacts left on disk; historical `data/2026-11-26/` and `data/2026-11-27/` files untouched; no `git commit` or `git push` executed until the user explicitly authorizes Git submission.
4. **Live Reload Notice**: Remind the user to reload/restart the `sports-math` MCP server process after `U2` so live Stage 2 sessions receive the 4 new `venn_abers` all-challenger overlap fields (and confirm `missing_va_overlap_count == 0` on the first post-rollout audit).
