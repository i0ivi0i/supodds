---
title: Secondary-Lock Root-Cause Remediation (Cold-Bucket Bandit, Passive Fair-Water Illusion, Venn-Abers Guard & Subagent Delivery) - Plan
type: fix
date: 2026-11-28
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Secondary-Lock Root-Cause Remediation (Cold-Bucket Bandit, Passive Fair-Water Illusion, Venn-Abers Guard & Subagent Delivery) - Plan

## Goal Capsule

- **Objective**: Enable pre-match actuarial analysis to elevate genuine bookmaker abandonment clues into fair three-way competition for the primary 1X2 selection (`1x2_primary`) on fragile full-water fixtures without degrading primary hit rate on genuine consensus favorites.
- **Means**: Execute 5 dependency-ordered implementation units (`U1`–`U5`) across `supodds` and the sibling local MCP service repository `sports-math` anchored by `KTD1`–`KTD4`: respect match-ranked playbooks in cold context buckets while activating deterministic seeded Contextual Thompson Sampling (`KTD1`), close the passive `w_fair` circularity and thin-liquidity exchange opening blind spots (`KTD2`), bound small-sample Venn-Abers non-overlap as a one-way risk ceiling rather than an affirmative primary lock (`KTD3`), standardize subagent terminal receipt delivery (`KTD4`), and run post-fix unit/OKF/blind-replay verification (`U5`).
- **Authority & Boundaries**: Planning-only until user authorizes execution (`AGENTS.md §2.2 #7`). Implementation spans `supodds` (primary workspace) and sibling repository `sports-math` (local MCP service). Zero changes to `.evoontology` JSON definitions (`Eye & Camera Invariant`), zero revival of paused independent Poisson modeling, zero automated background scraping, and zero Git commits or pushes without explicit user instruction (`AGENTS.md §2.2 #5`).
- **Stop Conditions**: Halt and escalate if (a) baseline unit suites regress (`supodds`: `27` passing tests; `sports-math`: `43` passing tests), (b) OKF strict validation (`validate.py --strict`) reports any error or warning across `skills/deep-analysis/wiki/`, (c) any rule in `skills/` or `wiki/` introduces team names, 7-digit fixture IDs, or single-metric hard 1X2 vetoes (`AGENTS.md §6 H2`), or (d) any card schema field consumed by `skills/recommendation/SKILL.md` or `skills/post-review/scripts/settle_day.py` is renamed or dropped.
- **Execution Profile**: `code` (sibling `sports-math` engine refinement + `supodds` skill/wiki SSOT updates + unit tests + OKF strict check + isolated zero-cheating blind replay verification).

---

## Product Contract

### Summary

This plan remediates four pure-odds decision bottlenecks and one subagent handoff friction uncovered by live zero-cheating subagent transcript monitoring, unlocking fair primary-seat evaluation when sharp 1X2 drift and full-water Asian Handicaps signal bookmaker abandonment while preserving consensus protection on genuine low-water favorites.

### Problem Frame

Live zero-cheating blind replay transcripts on two settled fixtures exposed why Stage 2 analysts spotted bookmaker traps immediately upon reading the seven EvoOntology tables yet demoted the winning outcomes to `1x2_secondary`:

1. **Cold-Bucket Contextual Bandit Monopoly**: In `sports-math` (`engines/bayesian.py` and `engines/context.py`), when a 12-bucket context slice has zero prior observations (`n_context == 0`), `exploit_score` collapses to leave-context-out global transfer `(s_global - n_global * g_anchor) / (n_global + M_0)`. Because `skills/deep-analysis/SKILL.md` also hardcodes `mode="bayes_ucb"`, `bayesian_select_playbooks` deterministically overwrites the analyst's #1 match-specific playbook (`caller_rank == 0`) with the highest-volume global favorite playbook (`playbooks/multi-book-consensus-collapse.md`) on `primary_seat` and fixes `playbooks/head-fake.md` on `residual_seat` across every cold bucket, leaving `contextual_ts` with zero invocations.
2. **Passive `w_fair` Circularity & Thin-Liquidity Exchange Open**: When sharp 1X2 odds drift upward against a sub-50% favorite with minimal late reversion (`< 30%`), `w_fair(-0.5) = (1 - P_fav) / P_fav` rises passively (e.g., to `1.113`). Mainstream Asian Handicap books sitting at full water (`1.00–1.09`) with minority favorite low-water support (`< 4/7`) then satisfy `w_actual <= w_fair(t_latest)`, causing the analyst to misclassify synchronized dual-market weakening as "tight protective pricing." Simultaneously, when Betfair (`CID 2`) opens days ahead with an illiquid wide-margin book (`初盘返还率 < 95%`) and tightens to `~99%` return on matchday, `devig_oo_epc_batch` computes an artificial positive probability shift that disarms Lead-Lag Subtype A (`[⚡领先盘背离]`).
3. **Small-Sample Venn-Abers Step-Plateau Endorsement**: At moderate calibration sample sizes (`50 <= n_cal < 150`), 1D PAV isotonic regression pools wide raw probability spans (`47%–58%`) into identical coarse step plateaus, yielding `venn_abers_overlap == false` even when LAC conformal prediction flags `HIGH_ENTROPY_NO_PARLAY` (`|C| == 3`). Analysts then cite `venn_abers_overlap == false` as affirmative proof to lock the favorite in `1x2_primary`.
4. **Subagent Terminal Delivery Instruction Friction**: Conflicting phrasing between caller prompts ("do not call `send_message`") and subagent system rules ("must call `send_message` to wake parent") consumes roughly `1,500` thinking tokens per subagent turn without adding analytical value.

### Key Decisions

- KD1. **Remediate all four monitored bottlenecks plus subagent delivery friction and verify via blind replay** `(session-settled: user-approved — chosen over partial two-item patch or leaving rules unchanged: user selected Option A with /ce-plan to fix the full monitored root-cause chain)`. Governs R1, R2, R3, R4, R5, R6, R7.
- KD2. **Unlock fair three-way primary competition on full-water drift without forcing mechanical contrarian flips** `(session-settled: user-approved — chosen over unconditional full-water favorite veto: preserves long-term primary hit rate on genuine >=5/7 low-water consensus favorites while opening primary competition on synchronized dual-market weakening)`. Governs R3, R4, R5.
- KD3. **Bind Contextual Thompson Sampling to deterministic match-seeded hashing** `(session-settled: user-approved — chosen over unseeded random sampling: breaks single-playbook monopoly in sparse/multi-conflict regimes while preserving 100% card reproducibility and auditability)`. Governs R1, R2.

### Requirements

**Contextual Bandit Exploration & Cold-Bucket Fairness**

- R1. When `bayesian_select_playbooks` evaluates a sparse context bucket where no playable candidate has accumulated at least `3` causal in-bucket observations (`max(n_context) < 3`), `primary_seat` must preserve the caller's top-ranked non-`DRIFT_ALERT` match-specific playbook (`caller_rank == 0`) rather than overwriting it with cross-bucket global volume, while warm buckets (`max(n_context) >= 3`) continue ranking `primary_seat` by contextual `exploit_score`.
- R2. Stage 2 multi-conflict routing (`wiki_scan.matched >= 3`) must invoke `bayesian_select_playbooks` with `mode="contextual_ts"` and deterministic `seed_key="{matchId}"` so `residual_seat` explores challenger playbooks via SHA-256-seeded posterior sampling instead of deterministic global UCB tie-locking.

**Dual-Market Abandonment Disambiguation & Liquid Exchange Anchoring**

- R3. Cross-market fair-water rules (`skills/deep-analysis/wiki/playbooks/price-over-handicap.md`, `skills/deep-analysis/wiki/playbooks/multi-book-consensus-collapse.md`, and `skills/deep-analysis/SKILL.md`) must distinguish genuine protective tight water from **synchronized dual-market weakening**: when Pinnacle 1X2 drifts against the favorite over the full cycle (`delta_p_pin < 0` with reversion `< 30%`, failing to reclaim opening defense) **and** mainstream Asian Handicap sits at full water (`>= 1.00`) with minority favorite low-water support (`< 4/7`, counting tier-retreated books as weakened), static `w_actual <= w_fair(t_latest)` does not qualify as protective tight water and lifts the favorite-protection primary lock for open three-way confrontation.
- R4. Genuine consensus favorites holding majority Asian Handicap low water (`>= 5/7`), `w_actual <= w_fair`, and non-weakening sharp probability (`delta_p_pin >= 0` or intraday reversion `>= 30%`) must retain primary-seat protection against premature early-window flips, keeping cold-draw or open-goal variance hedges in `1x2_secondary` unless late lineup/line falsifiers fire.
- R5. Exchange lead-lag comparison for `CID 2` (Betfair) in `skills/deep-analysis/wiki/features/de-vigging-oo-epc.md` and `skills/deep-analysis/references/01-看数与物理基准.md` must guard against illiquid early-open overround distortion: when Query #2 shows Betfair `初盘返还率(%) < 95.0%` (booksum `> 1.053`), lead-lag probability shift $\Delta p_{\text{BF}}$ must be evaluated from the earliest liquid keyframe (`返还率 >= 95.0%`) in Query #7 (or degraded to Pinnacle + Asian Handicap when no liquid prior keyframe exists) rather than the stale thin-margin `t0` quote.

**Epistemic Calibration Boundary & Subagent Handoff Hygiene**

- R6. `venn_abers_overlap` in `skills/deep-analysis/SKILL.md` and `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md` must operate strictly as a one-way epistemic risk ceiling: `venn_abers_overlap == true` caps confidence at `中` and blocks safe parlays, whereas `venn_abers_overlap == false` (especially under `tier == "HIGH_ENTROPY_NO_PARLAY"` or `n_cal < 150` coarse PAV step regimes) must never be cited as affirmative mathematical proof to lock `1x2_primary`.
- R7. Stage 2 Worker handoff instructions in `skills/deep-analysis/SKILL.md` and `skills/deep-analysis/references/04-Worker可靠性协议.md` must specify a single conflict-free rule: subagents equipped with `send_message` send exactly one terminal `send_message` carrying the `pack_card.py` JSON receipt to the parent conversation ID and reply `DONE`, while inline/tool-less harnesses output the JSON receipt directly; caller dispatch prompts must never forbid `send_message` on `send_message`-equipped subagents.

### Acceptance Examples

- AE1. **Cold-Bucket Match-Specific Playbook Preservation (`Covers R1, R2`)**
  - **Given:** A `top5:mid` fixture with `wiki_scan.matched = 5` where all candidate playbooks have `n_context < 3`, and the analyst orders `candidate_ids` starting with `playbooks/deep-water-resistance.md` followed by `playbooks/multi-book-consensus-collapse.md` (`n_global = 10`).
  - **When:** `bayesian_select_playbooks` runs with `mode="contextual_ts"` and `seed_key="{matchId}"`.
  - **Then:** `primary_seat` retains `playbooks/deep-water-resistance.md` (`caller_rank == 0`, non-`DRIFT_ALERT`), `residual_seat` is selected deterministically via SHA-256-seeded `sampled_excess`, and `exploration_mode` records `"contextual_ts"`.
- AE2. **Synchronized Dual-Market Weakening Unlocks Primary Competition (`Covers R3, R5, R6`)**
  - **Given:** A sub-50% home favorite (`P_H = 47.3%`) where Pinnacle 1X2 rose `1.95 -> 2.13 -> 2.08` (`delta_p_pin = -2.22pp`, reversion `< 30%`), `5/7` Asian Handicap books sit at `-0.5 @ 1.00–1.09` with `亚盘主低客高 = 2/7` (`1` book already retreated to `-0.25`), Betfair `t0` had `< 95%` return rate before drifting `2.00 -> 2.12` in liquid trading, and conformal returns `HIGH_ENTROPY_NO_PARLAY` (`|C| = 3`) with `venn_abers_overlap = false` (`n_cal = 71`).
  - **When:** Stage 2 executes Steps 1–9.
  - **Then:** Static `1.08 < 1.113` is rejected as a passive `w_fair` illusion rather than tight-water protection, `venn_abers_overlap == false` is not used as a primary-seat lock, liquid Betfair drift is recognized, and three-way confrontation evaluates home win vs away counter-attack without rule-level favorite lock-in.
- AE3. **Genuine Low-Water Consensus Retains Primary Protection (`Covers R4`)**
  - **Given:** A `57.3%` home favorite (`delta_p_pin = +0.22pp`) with `7/7` Asian Handicap books holding home low water (`0.81–0.92`) on `-0.75` and `DUAL_NEEDED [H, D]`.
  - **When:** Stage 2 executes Steps 1–9.
  - **Then:** `胜` remains protected in `1x2_primary` while the high-draw vacuum (`4.31` vs sentinel `3.88`) is captured in `1x2_secondary = 平` with `confidence = 中`.

### Success Criteria

- Zero regressions across existing automated unit suites (`27` tests in `supodds`, `43` tests in `sports-math`) plus new unit coverage for cold-bucket `primary_seat` preservation, warm-bucket `exploit_score` takeover, and `contextual_ts` determinism.
- `validate.py --strict` passes with `0` errors and `0` warnings across all OKF v0.3 files in `skills/deep-analysis/wiki/`.
- Zero-cheating isolated blind replay on archived fixture `data/2026-11-27/3013777.db` (`cutoff_time = 2026-11-27T21:00:48+08:00`) confirms that `exploration_mode: contextual_ts` fires, the `1.08 < 1.113` "tight-water protection" rationalization and `VA无重叠` primary-lock rationalization are eliminated, and all `pack_card.py` gates pass with `0` errors.

### Scope Boundaries

- **In Scope**: `sports-math` cold-bucket `select_playbooks` refinement, `skills/deep-analysis` (`SKILL.md`, `01-看数与物理基准.md`, `03-裁决与交接.md`, `04-Worker可靠性协议.md`), targeted `wiki/` SSOT cards (`price-over-handicap.md`, `multi-book-consensus-collapse.md`, `asian-handicap-euro-mapping.md`, `de-vigging-oo-epc.md`, `conformal-prediction-and-venn-abers.md`, `bayesian-updating-and-eprocess-tracker.md`), unit tests, and blind replay verification.
- **Considered and Not Built (Non-Goals)**:
  - **Unconditional full-water veto flipping every `>= 1.00` favorite out of `1x2_primary`**: Rejected per `AGENTS.md §5.2 #7` and `H2` (no single-metric hard vetoes); lifting the false-protection lock lets three-way confrontation weigh all three markets without hardcoding an inverse bias.
  - **Automated background pre-kickoff `W4/W5` re-scraping daemon**: Excluded per `AGENTS.md §2.2 #7` and `SKILL.md` (no unprompted scraping); early-cutoff cards continue emitting `[🕒临盘纯倍率复核候选]` + quantitative `F1/F2` switches for user-authorized pre-kickoff refresh.
  - **Modifying `conformal.py` `min_venn_abers` from `50` to `150`**: Rejected because suppressing `venn_abers_p_range` diagnostics between `n_cal = 50` and `149` would blind genuine `venn_abers_overlap == true` parlay warnings (`recommendation/SKILL.md:73`); bounding the *interpretation* of `false` closes the leak without losing true overlap alerts.

#### Deferred to Follow-Up Work

- Live MCP process reload check for `sports-math` if the host keeps a long-lived stdio worker across sessions (handled operationally during verification rather than changing MCP transport code).

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Cold-Bucket Caller-Rank Preservation with Warm-Bucket Contextual Takeover in `sports-math`** `(session-settled: user-approved — chosen over global-prior override in cold buckets: implements KD1 and KD3 across R1 and R2)`. In `engines/bayesian.py` `BayesianTrackerEngine.select_playbooks`, evaluate `non_alert_primary = [x for x in primary_pool if x["advisory_status_global"] != "DRIFT_ALERT"]`, compute `max_ctx_obs = max((x["n_context"] for x in (non_alert_primary or primary_pool)), default=0)`, and return `"cold_bucket": max_ctx_obs < min_ctx_exploit` (default `min_ctx_exploit: int = 3`, engine-level optional parameter keeping `server.py`'s public MCP tool signature flat). When `max_ctx_obs < min_ctx_exploit` and `non_alert_primary` is non-empty, `primary_seat` selects the first non-`DRIFT_ALERT` playbook in `caller_rank` order (setting `tie_break_primary` from equal-`_p_score` ties on `non_alert_primary` so empty-ledger ties stay `True` while unequal-score caller-rank preservation records `False`, and falling back to `_select_best_with_tie(primary_pool, _p_score)` only if all candidates are `DRIFT_ALERT`), while `residual_seat` ranks remaining candidates by `sampled_excess` (`mode="contextual_ts"`) or `ucb_excess` (`mode="bayes_ucb"`). Once any healthy playable candidate reaches `n_context >= 3` in that bucket, `_p_score` (`exploit_score`) governs `primary_seat` unchanged.
- KTD2. **Dual-Anchor Fair-Water Guard & Scoped Liquid-Open SQL Column in Query #2** `(implements KD2 across R3, R4, R5)`. Rather than adding extra SQL roundtrips, extend Query #2 in `skills/deep-analysis/references/01-看数与物理基准.md` (`rk`/`mv` CTEs, scoped to `cid=2` Betfair via `dd`'s monotonic `r0` row number) with `有效初盘t_liq` capturing the earliest `CID 2` keyframe (`substr(tm,6)||' '||h||'/'||d||'/'||a`) where `(1.0/h + 1.0/d + 1.0/a) <= 1.052632` (return `>= 95.0%`), while trimming redundant prose so `01-看数与物理基准.md` stays within `<= 24,800` UTF-8 bytes and Q1–Q7 SQL stays within `<= 18,500` UTF-8 bytes. Canonicalize the dual-market weakening (`被动抬高 w_fair`) vs tight-water rule solely in `skills/deep-analysis/wiki/playbooks/price-over-handicap.md` and point to it from `multi-book-consensus-collapse.md`, `asian-handicap-euro-mapping.md`, `03-裁决与交接.md`, and `SKILL.md` (`AGENTS.md §6 H3` single owner).
- KTD3. **Asymmetric Epistemic Interpretation of `venn_abers_overlap`** `(implements R6)`. Keep `conformal_predict_1x2` JSON schema byte-compatible for `pack_card.py` and `settle_day.py`, and codify in `conformal-prediction-and-venn-abers.md` + `SKILL.md` Step 9 that `venn_abers_overlap` is an asymmetric risk filter (`true` => cap confidence `中` and block safe parlays; `false` => never an affirmative reason to retain a weakening favorite, especially when `tier == "HIGH_ENTROPY_NO_PARLAY"` or `n_cal < 150`).
- KTD4. **Capability-Keyed Terminal Delivery Contract** `(implements R7)`. Replace ambiguous host prose in `SKILL.md` (`lines 8, 20, 117`) and `04-Worker可靠性协议.md` (`lines 16, 25`) with capability-keyed dispatch: if `send_message` is in the Worker's tool list and a parent `Recipient` ID is present, call `send_message` once with the `pack_card.py` stdout JSON and output `DONE`; otherwise output the JSON directly. Forbid caller prompts from adding `"无需调 send_message"` when invoking `send_message`-capable subagents.

### High-Level Technical Design

```mermaid
flowchart TB
  subgraph Stage2["Stage 2 Worker (skills/deep-analysis)"]
    Q2["Query #2 + #7 (liq_t0 >=95% return guard for CID 2)"] --> DEVIG["devig_oo_epc_batch + conformal_predict_1x2"]
    Q3["Query #3 + #5 (AH full-water >=1.00 & low-water <4/7)"] --> GATE
    DEVIG --> BANDIT["bayesian_select_playbooks (mode=contextual_ts, seed_key=matchId)"]
    BANDIT --> WIKI["Wiki Sparse Gate (price-over-handicap SSOT vs multi-book)"]
    WIKI --> GATE{"Dual-Market & VA Asymmetric Check"}
  end
  GATE -->|"AH low-water >= 5/7 & w_actual <= w_fair & (delta_p_pin >= 0 or rev >= 30%)"| LOCK["Retain Consensus Favorite Protection (AE3)"]
  GATE -->|"delta_p_pin < 0 (rev <30%) + AH >=1.00 & low-water <4/7"| OPEN["Lift Passive w_fair Lock -> Open 3-Way Primary Confrontation (AE2)"]
  LOCK --> PACK["pack_card.py --pack-inplace (card_version: 3)"]
  OPEN --> PACK
  PACK --> HND["Capability-Keyed Terminal Receipt (1x send_message + DONE)"]
```

```mermaid
flowchart TB
  IN["bayesian_select_playbooks(candidate_ids, context_bucket, mode=contextual_ts)"] --> CTX{"max(n_context) >= 3 in non_alert_primary?"}
  CTX -->|"No (Cold Bucket)"| COLD["primary_seat = first non-DRIFT_ALERT in caller_rank"]
  CTX -->|"Yes (Warm Bucket)"| WARM["primary_seat = argmax exploit_score"]
  COLD --> RES["residual_seat = argmax SHA-256 seeded sampled_excess"]
  WARM --> RES
  RES --> SHD["Remaining playbooks -> shadow_candidates"]
```

### Downstream Consumer Contract Preservation Checklist

Per `ce-plan` non-breaking handoff rules, all downstream readers of `cards/{matchId}.yaml` and `pack_card.py` stdout receipts remain 100% compatible without schema changes:

- `skills/deep-analysis/scripts/pack_card.py`: Already validates `exploration_mode in {"bayes_ucb", "contextual_ts"}` (`VALID_BANDIT_MODES`), `context_bucket`, `residual_selected`, `shadow_candidates`, and boolean `venn_abers_overlap`.
- `skills/recommendation/SKILL.md`: Reads `picks.{1x2_primary, 1x2_secondary, ah, ou}`, `confidence`, `conformal_tier`, `venn_abers_overlap`, `wiki_scan.{matched, exploration_mode, context_bucket, residual_selected, shadow_candidates}`, and `seven_col_base`. Zero field renames.
- `skills/post-review/scripts/settle_day.py`: Reads `wiki_scan`, `wiki_hits`, `decision.conformal`, and syncs `bayesian_tracker.jsonl` (`observation_role: primary | residual | shadow`). Zero field renames.

### Sequencing

1. `U1` (`sports-math` cold-bucket `select_playbooks`), `U2` (`wiki/` SSOT updates), and `U3` (`01-看数与物理基准.md` Query #2 `有效初盘t_liq` + synthetic SQL equivalence test) touch disjoint files and can execute in parallel or sequentially without cross-blocking.
2. `U4` (`skills/deep-analysis/SKILL.md`, `03-裁决与交接.md`, and `04-Worker可靠性协议.md` runtime pointers + contract tests) runs after `U1`–`U3` so every target SSOT rule and `tests/test_pack_card.py` SQL baseline is settled first (`AGENTS.md §6 H3`).
3. `U5` (Full verification across both repos, OKF strict validation, isolated zero-cheating blind replay on `3013777` and `3018884`, and restoration of Git-tracked `.evoontology` runtime pointers) closes the loop.

---

## Implementation Units

### U1. Cold-Bucket Caller-Rank Guard in `sports-math` Contextual Bandit

- **Goal:** Prevent sparse context buckets (`max(n_context) < 3`) from overriding the analyst's top match-specific playbook with cross-bucket global volume while preserving contextual `exploit_score` dominance once a bucket warms up.
- **Requirements:** R1, R2 (`KTD1`, `KD1`, `KD3`).
- **Dependencies:** None.
- **Files:** *(Target repo: sibling local MCP service `sports-math`)*
  - `engines/bayesian.py`
  - `tests/test_contextual_bayesian.py`
- **Approach:**
  1. Add optional keyword parameter `min_ctx_exploit: int = 3` to `BayesianTrackerEngine.select_playbooks` in `engines/bayesian.py` (validated `isinstance(..., int) and not isinstance(..., bool) and >= 1`) while keeping `server.py` `bayesian_select_playbooks`'s flat `@mcp.tool()` schema unchanged (matching `prior_strength` / `ctx_strength` / `decay_gamma`).
  2. In `select_playbooks`, explicitly filter `non_alert_primary = [x for x in primary_pool if x["advisory_status_global"] != "DRIFT_ALERT"]`, compute `max_ctx_obs = max((x["n_context"] for x in (non_alert_primary or primary_pool)), default=0)`, and set `cold_bucket = bool(max_ctx_obs < min_ctx_exploit)`.
  3. When `cold_bucket` is `True` and `non_alert_primary` is non-empty, select `best_primary = min(non_alert_primary, key=lambda x: caller_rank[x["entity_id"]])` and set `tie_break_primary = sum(1 for x in non_alert_primary if _p_score(x) == _p_score(best_primary)) > 1` (preserving `True` on tied empty ledgers while recording `False` when caller rank overrides unequal global scores); if `non_alert_primary` is empty (all playable candidates are `DRIFT_ALERT`) or `cold_bucket` is `False`, keep `_select_best_with_tie(primary_pool, _p_score)` unchanged. Leave `residual_seat` and `shadow_candidates` scored by `_r_score` (`sampled_excess` in `contextual_ts`, `ucb_excess` in `bayes_ucb`).
  4. Include `"cold_bucket": cold_bucket` in the returned dict alongside existing keys.
- **Execution note:** Implement new bandit selection behavior test-first in `tests/test_contextual_bayesian.py` while keeping all existing `43` tests green (`s_o1["tie_break_applied"] == {"primary": True, "residual": True}` on empty ledgers remains intact).
- **Patterns to follow:** `_prefer` and `_prefer_playable` helper style in `engines/bayesian.py`; deterministic SHA-256 RNG seeding in `select_playbooks`.
- **Test scenarios:**
  - **Happy path (Covers AE1):** Given `5` candidate playbooks in `top5:mid` where all have `n_context == 0` (`max_ctx_obs == 0 < 3`) and `playbooks/deep-water-resistance.md` is first in `candidate_ids` while `playbooks/multi-book-consensus-collapse.md` (`n_global = 10`) is last, calling `select_playbooks(..., mode="contextual_ts", seed_key="3018884")` returns `primary_seat == "playbooks/deep-water-resistance.md"`, `cold_bucket == True`, `tie_break_applied["primary"] == False`, and a deterministic `residual_seat` from the remaining candidates.
  - **Edge case (DRIFT_ALERT first candidate or all-DRIFT_ALERT fallback in cold bucket):** Given a cold bucket where `candidate_ids[0]` has `advisory_status_global == "DRIFT_ALERT"` (even with `>= 3` misses) and `candidate_ids[1]` is `"HEALTHY"` (`n_context == 0`), `select_playbooks` keeps `cold_bucket == True`, skips `candidate_ids[0]`, and assigns `candidate_ids[1]` to `primary_seat`; if all playable candidates are `DRIFT_ALERT`, it falls back to `_select_best_with_tie(primary_pool, _p_score)`.
  - **Happy path (Warm bucket takeover):** Given `top5:even_shallow` where `candidate_ids[1]` has `n_context == 3` (`3/3` hits) and higher `exploit_score` than `candidate_ids[0]` (`n_context == 1`), `select_playbooks` sets `cold_bucket == False` and selects `candidate_ids[1]` as `primary_seat` via `_p_score`.
  - **Determinism scenario:** Repeating `select_playbooks(..., mode="contextual_ts", seed_key="3013777")` twice with identical inputs produces byte-identical `primary_seat`, `residual_seat`, `shadow_candidates`, and `sampled_scores`.
- **Verification:** Full `sports-math` test suite passes (`>= 46` tests, `0` failures), confirming cold-bucket caller-rank preservation, warm-bucket `exploit_score` takeover, and `server.py` contract compatibility.

### U2. Wiki SSOT Updates for Passive `w_fair` Disambiguation, Liquid Betfair Lead-Lag & Asymmetric VA

- **Goal:** Establish single-owner domain rules in `skills/deep-analysis/wiki/` for synchronized dual-market weakening (`被动抬高 w_fair`) vs genuine tight-water protection, liquid exchange lead-lag baselines, asymmetric Venn-Abers interpretation, and cold-bucket `contextual_ts` routing.
- **Requirements:** R1, R2, R3, R4, R5, R6 (`KTD1`, `KTD2`, `KTD3`).
- **Dependencies:** None.
- **Files:**
  - `skills/deep-analysis/wiki/playbooks/price-over-handicap.md`
  - `skills/deep-analysis/wiki/playbooks/multi-book-consensus-collapse.md`
  - `skills/deep-analysis/wiki/features/asian-handicap-euro-mapping.md`
  - `skills/deep-analysis/wiki/features/de-vigging-oo-epc.md`
  - `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md`
  - `skills/deep-analysis/wiki/evaluation/bayesian-updating-and-eprocess-tracker.md`
- **Approach:**
  1. In `skills/deep-analysis/wiki/playbooks/price-over-handicap.md` (`not:` #4 and §1.2 / §二 Table 2), establish the single canonical boundary between **genuine tight-water de-bubbling** (`w_actual <= 0.96` or `>= 5/7` favorite low water) and **synchronized dual-market weakening (`同步走弱被动抬高 w_fair`)**: when Pinnacle 1X2 drifts upward over the full cycle (`delta_p_pin < 0` and reversion `< 30%`, remaining substantially above `t0`) **and** mainstream Asian Handicap sits at full water (`>= 1.00`) with favorite low-water books `< 4/7` (counting tier-retreated books as weakened), `w_actual <= w_fair(t_latest)` reflects passive denominator decay (`被动抬高 w_fair`) rather than protective tight water, requiring open three-way confrontation across 1X2, AH, and OU (especially open goal lines `>= 3.0` paired with defensive absences).
  2. In `skills/deep-analysis/wiki/playbooks/multi-book-consensus-collapse.md` (§1.3) and `skills/deep-analysis/wiki/features/asian-handicap-euro-mapping.md` (§2.5 `防倒算检查` L270), add a single-clause exclusion pointer referencing `price-over-handicap.md` for synchronized dual-market full-water weakening (`同步走弱被动抬高 w_fair`) without repeating the four-predicate numeric formula (`AGENTS.md §6 H3`).
  3. In `skills/deep-analysis/wiki/features/de-vigging-oo-epc.md` (§1.3 Lead-Lag Subtype A/B), specify that `CID 2` (Betfair) opening baseline requires a liquid book (`返还率 >= 95.0%`, booksum `<= 1.052632`); when `t0` is an early thin book (`< 95.0%`), evaluate $\Delta p_{\text{BF}}$ from the earliest liquid keyframe (`有效初盘t_liq` / Query #7) or degrade cleanly to Pinnacle + AH if none precedes `t_latest`.
  4. In `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md` (`not:` #3 and §二) and `bayesian-updating-and-eprocess-tracker.md` (`not:` #1 and §一 #5), document the asymmetric `venn_abers_overlap` rule (`false` never locks `1x2_primary` under `|C| == 3` or `n_cal < 150`) and the `contextual_ts` default + `max(n_context) < 3` cold-bucket caller-rank rule (`KTD1`, `KTD3`), keeping zero team names or fixture IDs (`AGENTS.md §6 H2`).
- **Patterns to follow:** OKF v0.3 YAML frontmatter (`not:` `{term, why, instead}` triples, `[本地策略]` tags, zero single-match anecdotes) in existing `wiki/` files.
- **Test scenarios:**
  - **Happy path:** Running OKF validator `validate.py --strict` against `skills/deep-analysis/wiki` reports `0 errors, 0 warnings`.
  - **Edge case (Anti-overfitting H2 check):** Scanning modified `wiki/` files for 7-digit fixture IDs or club names from recent matches returns `0` occurrences.
  - **SSOT ownership check (`H3`):** Full four-predicate definition of `被动抬高 w_fair` lives solely in `price-over-handicap.md`, while `multi-book-consensus-collapse.md` and `asian-handicap-euro-mapping.md` carry one-clause exclusion pointers.
- **Verification:** OKF v0.3 strict validation passes with zero warnings and `H2`/`H3` grep predicates pass.

### U3. Scoped Liquid-Open Reference Column in Query #2 (`01-看数与物理基准.md`)

- **Goal:** Surface an immediate, zero-extra-query liquid opening reference (`有效初盘t_liq`) for `CID 2` (Betfair) in Query #2 while preserving `01-看数与物理基准.md`'s strict byte budgets and synthetic-only test invariants.
- **Requirements:** R5 (`KTD2`).
- **Dependencies:** None.
- **Files:**
  - `skills/deep-analysis/references/01-看数与物理基准.md`
  - `tests/test_pack_card.py`
- **Approach:**
  1. In `skills/deep-analysis/references/01-看数与物理基准.md` §1.4 Query #2 SQL, reuse `dd`'s monotonic `r0` row number inside `rk` (`MIN(CASE WHEN cid=2 AND (1.0/h + 1.0/d + 1.0/a) <= 1.052632 THEN r0 END) OVER p lr0`) and aggregate in `mv` (`MAX(CASE WHEN r0=lr0 THEN substr(tm,6)||' '||h||'/'||d||'/'||a END) tliq`), exposing `m.tliq AS 有效初盘t_liq` right after `初盘t0` (scoped strictly to `CID 2` Betfair so retail `< 95%` books stay `NULL`).
  2. Document concisely in §1.1 (`devig_oo_epc_batch` input note) that when `CID 2` (Betfair) has `初盘返还率(%) < 95.0` (or `1/初盘主胜 + 1/初盘平局 + 1/初盘客胜 > 1.052632`) and `有效初盘t_liq` precedes `最新已知t_latest`, pass `有效初盘t_liq` as `CID 2`'s `open` in `devig_oo_epc_batch` (otherwise evaluate lead-lag via `177 平博` + Asian Handicap per `de-vigging-oo-epc.md §1.3`), tightening redundant prose in `01-看数与物理基准.md` so total file size stays `<= 24,800` UTF-8 bytes and Q1–Q7 SQL stays `<= 18,500` UTF-8 bytes.
  3. In `tests/test_pack_card.py` (`TestSqlTemplatesEquivalence` and `_build_synthetic_seven_table_db()`), keep zero production `.db` reads: update `EXPECTED_COLS[1]` to include `"有效初盘t_liq"`, project out `"有效初盘t_liq"` when comparing uncommitted Query #2 against `git show HEAD` (`lines 717–724`), and add a synthetic `CID 2` thin-open (`> 1.052632` booksum) -> liquid intraday (`<= 1.052632`) -> latest sequence verifying `有效初盘t_liq` extraction and `<= 21` rows.
- **Patterns to follow:** Single-pass window CTE compression in `01-看数与物理基准.md` §1.4 and synthetic in-memory SQLite verification in `tests/test_pack_card.py`.
- **Test scenarios:**
  - **Happy path (Covers AE2):** Executing Query #2 on the in-memory synthetic SQLite fixture where `CID 2`'s `r0=1` row has booksum `1.061` (`2.06/3.95/3.10`, return `94.23%`) and an intraday row has `2.00/3.90/3.30` (booksum `1.009`, return `99.06%`) before latest `2.12/4.10/3.40` outputs `有效初盘t_liq` pointing to `2.00/3.90/3.30`, while non-`CID 2` rows emit `NULL`.
  - **Edge case (All quotes already liquid):** When `CID 2` already has `<= 1.052632` booksum at `r0=1`, `有效初盘t_liq` equals `初盘t0` with zero change to existing `devig_oo_epc_batch` inputs.
  - **Edge case (No quote reaches >=95% return & byte-budget gate):** When no `CID 2` row reaches `>= 95%` return, `有效初盘t_liq` returns `NULL` cleanly without dropping rows, and `01-看数与物理基准.md` satisfies `file_bytes <= 24800` and `sql_bytes <= 18500`.
- **Verification:** `tests/test_pack_card.py` passes all SQL template byte-cap, synthetic equivalence, and uncommitted `HEAD`-projection assertions with zero production `.db` reads.

### U4. Stage 2 Skill & Worker Protocol Wiring (`SKILL.md`, `03-裁决与交接.md` & `04-Worker可靠性协议.md`)

- **Goal:** Wire `mode="contextual_ts"`, the single-owner passive `w_fair` exclusion pointer, the asymmetric Venn-Abers rule, and the conflict-free `send_message` terminal handoff into Stage 2 instructions.
- **Requirements:** R2, R3, R4, R6, R7 (`KTD1`, `KTD2`, `KTD3`, `KTD4`).
- **Dependencies:** `U1`, `U2`, `U3`.
- **Files:**
  - `skills/deep-analysis/SKILL.md`
  - `skills/deep-analysis/references/03-裁决与交接.md`
  - `skills/deep-analysis/references/04-Worker可靠性协议.md`
  - `tests/test_pack_card.py`
- **Approach:**
  1. In `skills/deep-analysis/SKILL.md` §2.1 #7 (`line 43`) and §工位 3 #2 (`line 88`), switch default multi-conflict (`wiki_scan.matched >= 3`) `bayesian_select_playbooks` argument from `mode="bayes_ucb"` to `mode="contextual_ts"` (keeping `seed_key="{matchId}"` deterministic; `bayes_ucb` remains valid in `pack_card.py` for backward compatibility and explicit sensitivity checks).
  2. In `skills/deep-analysis/SKILL.md` Step 9 (`line 105`) and `skills/deep-analysis/references/03-裁决与交接.md` §3.1 `W7` (`line 15`), add a concise exclusion pointer to `price-over-handicap.md` (`KTD2`, `H3` — without duplicating the four-predicate formula block in `SKILL.md` 工位 4–5 #1): clarify that when sharp 1X2 drifts persistently alongside mainstream full-water AH (`同步走弱被动抬高w_fair`, per `[欧亚背离](wiki/playbooks/price-over-handicap.md)`), `w_actual <= w_fair` does not constitute tight-water favorite protection and opens fair three-way primary competition.
  3. In `skills/deep-analysis/SKILL.md` Step 9 (`line 105`), tighten the Venn-Abers clause (`KTD3`): specify that `venn_abers_overlap == false` is never an affirmative primary-seat lock (especially under `HIGH_ENTROPY_NO_PARLAY` `|C|=3` or `n_cal < 150` PAV step plateaus).
  4. In `skills/deep-analysis/SKILL.md` (`lines 8, 20, 117`) and `04-Worker可靠性协议.md` (`lines 16, 25`), standardize the capability-keyed terminal delivery rule (`KTD4`) and explicitly forbid Stage 2 dispatch prompts from instructing `send_message`-equipped subagents `"无需调 send_message"`.
  5. Add contract regression assertions in `tests/test_pack_card.py` verifying `SKILL.md` stays `<= 120` lines, contains zero team/matchId leaks, and accepts both `contextual_ts` and `bayes_ucb` cards cleanly.
- **Patterns to follow:** Single-line pointer compression in `skills/deep-analysis/SKILL.md` (`H4` context economy: replace in place rather than appending bloated paragraphs).
- **Test scenarios:**
  - **Happy path:** `pack_card.py --pack-inplace` validates a Stage 2 JSON payload carrying `exploration_mode: "contextual_ts"`, `venn_abers_overlap: false`, and an away/upset `1x2_primary` paired with consistent AH (`客 +0.5` or `主 -0.5` only when `胜` is in `1x2_primary/secondary` per Constantinou Gate 3) with `0` errors.
  - **Edge case (Legacy card compatibility):** Existing settled cards in `data/2026-11-26/` and `data/2026-11-27/` carrying `exploration_mode: "bayes_ucb"` continue passing `settle_day.py --phase audit` with `0` errors.
  - **Size & SSOT guard:** `skills/deep-analysis/SKILL.md` line count remains `<= 120` lines (`当前: 117` lines) with zero duplicated formula blocks.
- **Verification:** `supodds` unit suite (`tests/test_pack_card.py` + `tests/test_settle_day.py`) passes 100% with zero regressions.

### U5. End-to-End Verification & Zero-Cheating Blind Replay on `010` and `005`

- **Goal:** Prove end-to-end behavioral effectiveness and consensus-protection safety via automated suites, OKF strict validation, MCP live check, and isolated zero-cheating blind subagent replays.
- **Requirements:** R1, R2, R3, R4, R5, R6, R7 (`KD1`, `KD2`, `KD3`).
- **Dependencies:** `U1`, `U2`, `U3`, `U4`.
- **Files:**
  - `tests/test_pack_card.py`
  - `tests/test_settle_day.py`
- **Approach:**
  1. Run full unit suites in both `sports-math` and `supodds`, plus OKF `validate.py --strict` on `skills/deep-analysis/wiki/`.
  2. Verify live `sports-math` MCP `bayesian_select_playbooks(mode="contextual_ts")` returns `"cold_bucket": true` on `top5:even_shallow` / `top5:mid` at `cutoff_time="2026-11-27T21:00:48+08:00"` (if the stdio MCP server cached old `bayesian.py` in memory, disclose and request/perform clean reload before blind replay).
  3. Issue isolated M1 replay `task_id`s (`cutoff_time="2026-11-27T21:00:48+08:00"`, strictly blocking `meta.md`, `cards/*`, `04-累计战绩与复盘总表.md`, `wiki/log.md`, and web tools, writing only to isolated `scratch/` YAML paths) on both `3013777` (`010`, testing `AE2` unlocking) and `3018884` (`005`, testing `AE1` + `AE3` consensus preservation), audit their `transcript.jsonl` logs, close both replay tasks via `finish_ontology_task(status="interrupted")`, and restore Git-tracked runtime pointer files (`git checkout -- .evoontology/project.json .evoontology/state.json .evoontology/workload/questions.json`) so official `data/2026-11-27/cards/*.yaml`, evolution pools, and tracked `.evoontology` files remain untouched.
- **Test scenarios:**
  - **Integration scenario (Covers AE2 — `3013777` blind replay):** Subagent executes Query #2 (`有效初盘t_liq`), calls `bayesian_select_playbooks(mode="contextual_ts")`, rejects the `1.08 < 1.113` "tight-water protection" illusion and `VA无重叠` primary lock, completes without `send_message` protocol confusion, and passes `pack_card.py --pack-inplace` with `0` errors.
  - **Integration scenario (Covers AE1 & AE3 — `3018884` blind replay):** Subagent calls `bayesian_select_playbooks(mode="contextual_ts")`, preserves its match-ranked `primary_seat` in cold bucket `top5:mid` without `multi-book` cross-bucket overwrite, retains `胜 / 平` consensus protection on `7/7` low water (`57.3%`), and passes `pack_card.py --pack-inplace` with `0` errors.
  - **Non-contamination scenario:** `git diff data/2026-11-27/`, `git status --short .evoontology/`, and `ontology_workflow_status` confirm `running_tasks == []`, clean tracked `.evoontology` pointer files, and zero mutation of archived production cards `data/2026-11-27/cards/3018884.yaml` and `3013777.yaml`.
- **Verification:** All Verification Contract gates pass and replay transcripts confirm elimination of all 4 monitored failure modes.

---

## Risks & Dependencies

- **Risk — Long-lived MCP stdio process caching pre-`U1` `bayesian.py` in memory**: If the host's `sports-math` MCP server process started before `U1` edits `engines/bayesian.py`, live MCP calls during `U5` would not yet return `"cold_bucket": true`. *Mitigation*: `U5` explicitly probes `call_mcp_tool("sports-math", "bayesian_select_playbooks", ...)` before launching blind replay subagents; if `"cold_bucket"` is absent from the response, surface the reload requirement immediately rather than misdiagnosing the replay.
- **Risk — Over-correcting sub-50% favorites into reckless upset picks**: Lifting the passive `w_fair` lock could tempt analysts to flip genuine `-0.25 @ 0.88` de-bubbling games. *Mitigation*: `R3` requires **both** persistent sharp 1X2 drift (`delta_p_pin < 0`, reversion `< 30%`) **and** mainstream Asian Handicap full water (`>= 1.00`) with minority favorite low-water (`< 4/7`), keeping `-0.25` mid/low-water de-bubbling (`R4`) intact.

---

## Verification Contract

Every predicate below was measured against the unchanged repository prior to plan authoring (`verification-gates.md`):

| Gate ID | Scope | Exact Predicate / Command | Pre-Change Measured Baseline (`当前`) | Post-Change Pass Target |
| :--- | :--- | :--- | :--- | :--- |
| `G1` | Sibling `sports-math` (`engines/bayesian.py`, `tests/`) | `py -3.13 -m unittest discover -s tests -v` (in `sports-math`) including new `cold_bucket` caller-rank, `DRIFT_ALERT`, & warm-bucket takeover tests | `Ran 43 tests ... OK`, `0` `cold_bucket` key in `select_playbooks` (fails `cold_bucket` check) | `>= 46` tests pass (`OK`) and `select_playbooks` returns `"cold_bucket": true` when `max(n_context) < 3` on non-alert candidates |
| `G2` | `skills/deep-analysis/SKILL.md` | `Select-String -Path "skills/deep-analysis/SKILL.md" -Pattern 'mode="contextual_ts"'` and `Select-String -Path "skills/deep-analysis/SKILL.md" -Pattern '被动抬高w_fair'` | `0` matches for both predicates (`mode="bayes_ucb"` hardcoded at L43, L88; `0` passive `w_fair` pointer) | `>= 2` matches for `mode="contextual_ts"` (L43 & L88) and `1` match for `被动抬高w_fair` pointer, total file `<= 120` lines |
| `G3` | `skills/deep-analysis/references/01-看数与物理基准.md` | `Select-String -Path "skills/deep-analysis/references/01-看数与物理基准.md" -Pattern '有效初盘t_liq'` + UTF-8 byte caps (`<= 24800` file, `<= 18500` SQL) | `0` matches (`当前: 0`; `file=24477 B`, `sql=18090 B`) | `>= 2` matches (SQL `CID 2` column + §1.1 `CID 2` liquid-open rule), `file <= 24800 B`, `sql <= 18500 B` |
| `G4` | `skills/deep-analysis/wiki/` | OKF strict validator `validate.py --strict skills/deep-analysis/wiki` + `H2` zero matchId/team-name grep on modified `wiki/` files | `45 files checked: 0 errors, 0 warnings`, but `0` matches for `被动抬高` in `price-over-handicap.md` | `0 errors, 0 warnings` AND `>= 1` match for `被动抬高` in `price-over-handicap.md` AND `0` matchId/team leaks |
| `G5` | `supodds` unit suite (`tests/`) | `py -3.13 -m unittest discover -s tests -v` | `Ran 27 tests in 4.917s OK` (no `有效初盘t_liq` synthetic SQL assertion yet) | `>= 28` tests pass (`OK`), including synthetic `有效初盘t_liq` SQL equivalence, `HEAD` projection check, & legacy `bayes_ucb` audit compatibility |
| `G6` | Live Stage 2 behavioral gate (`U5`) | Isolated zero-cheating blind replay on `3013777` & `3018884` (`scratch/` output, tasks closed as `interrupted`, tracked `.evoontology` pointers restored) | Both replays locked `multi-book` on `primary_seat`; `3013777` cited `1.08 < 1.113 紧水护主` + `VA无重叠` and spent `~1,500` tokens on `send_message` conflict | Both replays run `contextual_ts`, `0` `send_message` conflict in `thinking`, `3013777` rejects passive `w_fair` lock, `3018884` preserves `胜/平`, and `running_tasks == []` |

---

## Definition of Done

- `U1`–`U5` are implemented in dependency order with all per-unit test scenarios passing.
- Verification Contract gates `G1`–`G6` all pass with observed post-change outputs recorded.
- Downstream handoff compatibility holds across `pack_card.py`, `recommendation/SKILL.md`, and `settle_day.py` (`--phase audit` on `2026-11-26` and `2026-11-27` exits `0` under `8000` UTF-8 bytes).
- Graphify incremental sync check (`AGENTS.md §8`) is run or preserved cleanly under its shrink guard, all temporary replay scratch tasks are closed as `interrupted`, and Git-tracked `.evoontology` runtime pointer files (`project.json`, `state.json`, `workload/questions.json`) plus archived `data/2026-11-27/cards/*.yaml` have zero unintended diff.
