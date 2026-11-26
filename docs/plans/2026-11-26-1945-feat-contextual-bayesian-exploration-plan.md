---
title: Contextual Hierarchical Bayesian Updating and Residual Exploration Routing - Plan
type: feat
date: 2026-11-26
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Contextual Hierarchical Bayesian Updating and Residual Exploration Routing - Plan

## Goal Capsule

- **Objective:** Analysts and post-review audits know which playbooks beat market odds in each specific league-and-handicap regime and automatically elevate high-uncertainty playbooks onto the residual challenge seat without randomizing final 1X2 picks or adding latency to routine matches.
- **Means:** Modularize the sibling `sports-math` MCP server into pure-stdlib `engines/` (`v1.4.0`), implement 12-bucket logit-space hierarchical market-anchored Beta shrinkage (`KTD1`, `KTD2`), expose `bayesian_select_playbooks` (`Bayes-UCB` default + seeded `contextual_ts` opt-in, `KTD3`), backfill contextual fields into `data/bayesian_tracker.jsonl`, and wire conflict-only (`matched >= 3`) pre-match routing plus full-information shadow scoring (`KTD4`, `KTD5`).
- **Authority Hierarchy:** Global user rules & `AGENTS.md` gates (H1–H4, zero temp scripts, zero unauthorized Git actions) > Product Contract (`R1–R10`) > Planning Contract (`KTD1–KTD6`) > Implementation Units (`U1–U6`).
- **Execution Profile:** Multi-unit cross-repo software & knowledge upgrade spanning `~/.gemini/services/sports-math` (`v1.3.0 -> v1.4.0`) and the main `supodds` repository (`data/`, `skills/`, `graphify-out/`); deterministic unit tests + CLI ledger verification + OKF strict validation + combined Graphify sync.
- **Stop Conditions:** Stop and hand back if (1) any edit touches protected files (`AGENTS.md`, `skills/recommendation/SKILL.md`, all 11 `skills/deep-analysis/wiki/playbooks/*.md`, `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md`, `data/2026-*/*.db`, existing `data/2026-*/cards/*.yaml`), (2) `context_bucket` normalizer leaves `unknown` rows on any of the `64` frozen cards, (3) `validate.py --strict` reports any error/warning, (4) any modified/created file in `sports-math` or `U3–U4` main-repo docs (excl. `wiki/log.md`) exceeds `46,080 B`, or (5) any unit runs `git commit`/`git push` without explicit `提交git`.
- **Completion & Shipping:** Local implementation and verification only (`ce-work`); no Git commit/push until `主人` inspects and issues `提交git`, followed by reloading `sports-math` MCP (`v1.4.0`).

---

## Product Contract

### Summary

Upgrade `sports-math` (`v1.4.0`) and the `deep-analysis` / `post-review` workflow with two-level Hierarchical Contextual Bayesian Updating and Residual-Slot Exploration Routing. Rather than judging each playbook on a single flat global score or sampling final 1X2 verdicts at random, the engine maps fixtures into 12 interpretable `(league_tier, ah_tier)` buckets (`4 x 3`), shrinks sparse bucket priors in log-odds space toward each entity's market-adjusted global performance, ranks conflicting candidate playbooks (`wiki_scan.matched >= 3`) into an Exploitation Primary Seat and a Bayes-UCB (or SHA-256-seeded Contextual Thompson Sampling) Residual Exploration Seat, records all fired and pre-match shadow playbooks post-match under zero-cost full-information feedback, and splits `server.py` (`79,185 B`) into clean pure-stdlib `engines/`.

### Problem Frame

Live repository inspection (`64` frozen prematch cards) shows matches span four distinct league regimes (`national_team: 22`, `top5: 15`, `continental_cup: 14`, `other_domestic: 13`) and three handicap tiers (`even_shallow`, `mid`, `deep`), yet `bayesian_tracker.jsonl` (`74` rows in `v1.3.0`) pools all matches for each playbook into one flat `entity_id` bucket. A playbook validated in Champions League deep lines shares the same score as low-tier shallow lines, while new or rarely triggered hypotheses (`H1–H7`, currently `n = 0` structured rows, or sparse playbooks with `1–5` rows) have wide credible intervals that rarely challenge entrenched leaders during multi-tree conflicts (`matched >= 3`). Meanwhile, `sports-math/server.py` has grown to `79,185 B`, exceeding single-pass `read_file` ergonomics (`46,080 B`).

### Key Decisions

- **Coarse 12-bucket context taxonomy (`4 league tiers x 3 AH tiers`)** (session-settled: user-approved — chosen over fine-grained 60+ individual-league buckets: avoids extreme sparsity across `64`–`300` matches while cleanly separating tier mechanics). Governs R1, R3, R5.
- **Deterministic Bayes-UCB default on Residual Seat with opt-in seeded Contextual Thompson Sampling (`contextual_ts`)** (session-settled: user-approved — chosen over unseeded RNG on final 1X2 picks: preserves deterministic contract cards and zero-Shell verification while surfacing wide-interval candidates to challenge entrenched trees). Governs R2, R8.
- **Conflict-only pre-match activation (`wiki_scan.matched >= 3`) & zero final-verdict randomization** (session-settled: user-approved — chosen over calling exploration routing on every routine fixture: simple fixtures (`<= 2` hits) pay zero extra latency or tokens). Governs R2, R7, R9.
- **Pure-stdlib modular split of `sports-math` into `engines/`** (session-settled: user-approved — chosen over leaving a `79 KB+` monolithic `server.py`: keeps every module strictly `< 46,080 B` and maintains 100% MCP/test backward compatibility). Governs R4, R10.

### Requirements

**Hierarchical Contextual Engine & Exploration (`sports-math` v1.4.0)**

- R1. Implement a 12-bucket context normalizer (`normalize_context_bucket`) classifying `league` / `league_tier` -> `{top5, continental_cup, national_team, other_domestic}` and `ah_tier_and_refund` (preferring `[;；]` clauses carrying `最新|现主流|终盘` or `->|→` transition arrows and ignoring `full|half|no_refund`, `cid/` lists, counts `(x/y)`, and post-`非原` notes before keyword fallback) -> `{even_shallow (<0.75), mid (0.75-1.0), deep (>=1.25)}`, paired with single-shrinkage logit-space market-anchored hierarchical Beta shrinkage (`M_0 = 4.0`, `M_ctx = 4.0`): define $p_{0,c,\text{anchor}} = \bar{p}_{0,c}$ when $n_c > 0$, else $\bar{p}_{0,\text{global}}$ when $n_{\text{global}} > 0$, else `0.50`; let $w_{\text{shrink}} = n_{\text{global}} / (n_{\text{global}} + M_0)$ and $\delta_{\text{logit}} = w_{\text{shrink}}(\text{logit}(\text{clip}(\hat{p}_{\text{global}}, 0.02, 0.98)) - \text{logit}(\bar{p}_{0,\text{global}}))$ when $n_{\text{global}} > 0$ (else $0$); set $\mu_{0,c} = \text{clip}(\sigma(\text{logit}(p_{0,c,\text{anchor}}) + \delta_{\text{logit}}), 0.02, 0.98)$ and contextual posterior $\text{Beta}(M_{\text{ctx}}\mu_{0,c} + s_c,\; M_{\text{ctx}}(1-\mu_{0,c}) + n_c - s_c)$.
- R2. Expose `@mcp.tool() bayesian_select_playbooks(candidate_ids, context_bucket | league+league_tier+ah_tier_and_refund, cutoff_time, ledger_path, mode="bayes_ucb", seed_key=None, ucb_quantile=0.90)` that deduplicates normalized `candidate_ids` (accepting `playbooks/`, `features/`, `H<N>`, `portfolio:*`; rejecting invalid IDs into `skipped[]`), filters ledger rows strictly for `row.cutoff_time < row.kickoff_at` AND `row.kickoff_at <= cutoff_time - 3h` plus `not known_answer_replay` before computing **both** `advisory_status_global` and context posteriors, and returns deterministic JSON with: `primary_seat` (exploitation ranking `posterior_mean_c - p_0c_anchor` minus `DRIFT_ALERT` `-0.15` / `DRIFT_WATCH` `-0.05` penalty, tie-broken cleanly using `p_beat_market or 0.0`), `residual_seat` (selecting from remaining non-`DRIFT_ALERT` candidates — falling back to `DRIFT_ALERT` only when no non-drifted challenger exists — ranked by `ucb_excess = beta_ppf(ucb_quantile, a_c, b_c) - p_0c_anchor` under `bayes_ucb` or deterministic SHA-256-seeded `contextual_ts`, `None` when `< 2` valid candidates), `shadow_candidates`, `exploration_triggered` (`len(valid_candidates) >= 3`), `seed_digest`, `sampled_scores`, and `candidates[]`.
- R3. Extend `bayesian_record_outcomes` backward-compatibly to accept optional per-record inputs (`context_bucket`, `league`, `league_tier`, `ah_tier_and_refund`, `observation_role` in `{"primary", "residual", "shadow"}`, default `"primary"`) and persist normalized `context_bucket`, `league_tier`, `ah_tier`, `observation_role`; extend `bayesian_health_report` with optional `context_bucket` filter and `include_contexts: bool = True` (attaching per-entity `contexts` map while preserving all 17 existing `v1.3.0` top-level entity keys verbatim).

**Modular Server Refactoring (`sports-math`)**

- R4. Split `~/.gemini/services/sports-math/server.py` (`79,185 B`) into thin FastMCP entrypoint `server.py` (with `Path(__file__).resolve().parent` `sys.path` guard) + pure-stdlib package `engines/` (`__init__.py`, `common.py`, `devig.py`, `conformal.py`, `bayesian.py`) and configure Hatchling wheel packaging (`pyproject.toml`), re-exporting all existing symbols (`OoEpcCalculator`, `PoissonEngine`, `ConformalEngine`, `BayesianTrackerEngine`, `_is_truthy_flag`, `_is_strict_finite_number`, `_betacf`, `regularized_incomplete_beta`, `beta_ppf`) from `server.py` so every file stays strictly `< 46,080 B` and existing tests/CLI calls remain 100% compatible.

**Ledger Contextual Backfill & Full-Information Shadow Scoring**

- R5. Extend `--bootstrap-bayesian-ledger` and `--verify-bayesian-ledger` to deterministically backfill and validate `context_bucket`, `league_tier`, `ah_tier`, and `observation_role` (preserving existing `wiki_hits[].role` `primary|residual` where present, defaulting absent/`feature` to `primary`) on every row of `data/bayesian_tracker.jsonl` with `0` `"unknown"` buckets and byte-identical double-run SHA-256 digests.
- R6. Update `skills/post-review/references/01-论文与庄家复盘.md` (Step 3.6 item 5 & Step 4.6) and `skills/post-review/references/02-报告与记忆.md` (§2 lines 68–69) so `post-review` reads pre-match frozen `wiki_hits[]` (`primary | residual`) plus optional `wiki_scan.shadow_candidates[]` (`shadow`) filtered strictly to pure-1X2 `direction` (`主胜|平|客胜`), passes `league`/`league_tier`/`ah_tier_and_refund` (or `context_bucket`) and `observation_role` to `bayesian_record_outcomes` (maintaining `Noise` unbiased inclusion), and displays a compact contextual/exploration status line in reports without altering the 7-column top table.

**Conflict-Only Pre-Match Routing & OKF Wiki Conformance**

- R7. Wire conflict-only (`wiki_scan.matched >= 3`) pre-match routing into `skills/deep-analysis/SKILL.md` (`L36` tool count `6 -> 7`, 工位 2.1 inline tool `#7 bayesian_select_playbooks` passing `league`, `league_tier`, `ah_tier_and_refund`, `evidence_cutoff_at`, `mode="bayes_ucb"`, and 工位 3 Layer 2 unifying `matched >= 3` under the `<= 4` doc budget while specifying `not:` fallback to `shadow_candidates[0]`), and add optional pre-match frozen keys under `wiki_scan` in `skills/deep-analysis/references/03-裁决与交接.md:50-51` (`context_bucket`, `exploration_mode`, `residual_selected`, `shadow_candidates: [{page, direction}]`).
- R8. Update `skills/deep-analysis/wiki/evaluation/bayesian-updating-and-eprocess-tracker.md` and `skills/deep-analysis/wiki/log.md`: document hierarchical logit-space shrinkage, Bayes-UCB vs. seeded Contextual Thompson Sampling (`Russo et al. 2018`, `Kaufmann et al. 2012`, `Hong et al. 2022` metadata-only disclosure — no unverified `verified[]` claims), and refine **both** `not:` #1 (ban final 1X2 verdict RNG while sanctioning residual-seat exploration) and `not:` #2 (ban double-counting hit rates onto OO-EPC 1X2 probabilities while allowing `matched >= 3` pre-match seat ranking), preserving `§二`'s SSOT pointer to `01-论文与庄家复盘.md` Step 4.6; pass `validate.py --strict` with `0 errors, 0 warnings`.

**Boundaries, Protection & Hygiene**

- R9. Keep `AGENTS.md`, `skills/recommendation/SKILL.md`, all 11 `skills/deep-analysis/wiki/playbooks/*.md`, `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md`, all `data/2026-*/*.db`, and all existing `data/2026-*/cards/*.yaml` completely untouched.
- R10. Enforce H2 zero-leakage (no team names or 7-digit IDs added in owned `skills/` edits), keep every modified/created code/doc file in `sports-math` and `U3–U4` (excl. append-only `wiki/log.md`) strictly `< 46,080 B`, run combined Graphify incremental sync (covering deferred `v1.3.0` + new `v1.4.0` files), and perform zero unauthorized `git commit` or `git push`.

### Acceptance Examples

- AE1. **Single-Shrinkage Logit-Space Transfer Across Contexts** (Covers R1, R3):
  - **Given** `playbooks/false-favorite-trap.md` has `12` wins out of `15` (`p_0 = 0.50`) in `top5:deep` ($\hat{p}_{\text{global}} = 0.80$, $w_{\text{shrink}} = 15/19 = 0.7895$, $\delta_{\text{logit}} = 0.7895 \cdot \ln(4) = +1.0944$) and `1` win out of `1` in `continental_cup:even_shallow` at `p_0 = 0.40` (or `0` rows falling back to $\bar{p}_{0,\text{global}} = 0.50$).
  - **When** `BayesianTrackerEngine.evaluate_context` evaluates `continental_cup:even_shallow`.
  - **Then** for the `0.40` bucket $\mu_{0,c} = \sigma(\text{logit}(0.40) + 1.0944) \approx 0.6657 > 0.40$ with zero double shrinkage and smooth `[0.02, 0.98]` behavior even if replicated at `p_0 = 0.15` or `0.85`.
- AE2. **Bayes-UCB Residual Seat Without `DRIFT_ALERT` Hijacking** (Covers R2):
  - **Given** 3 valid candidates in `top5:mid` at `cutoff_time`: Tree A (`n=15, hits=10, p_0=0.50`, `HEALTHY`), Tree B (`H1` cold-start `n_global=0, n_c=0`, $p_{0,c,\text{anchor}}=0.50$), and Tree C (`25` early wins followed by `10` consecutive misses at `0.50`, `DRIFT_ALERT`).
  - **When** `bayesian_select_playbooks(mode="bayes_ucb")` evaluates all 3 using strictly causal rows.
  - **Then** `primary_seat == Tree A`, `residual_seat == Tree B` (Tree C's `DRIFT_ALERT` prevents it from hijacking `residual_seat`), and `shadow_candidates == [Tree C]`.
- AE3. **Deterministic Seeded Contextual Thompson Sampling & Edge Cases** (Covers R2):
  - **Given** identical `candidate_ids`, `context_bucket`, `cutoff_time`, and `mode="contextual_ts"` (tested both with explicit `seed_key` and default `seed_key=None`).
  - **When** `bayesian_select_playbooks` runs twice consecutively, plus probes `< 2` valid candidates (`0`, `1`, `2` including duplicate aliases).
  - **Then** repeated runs emit byte-identical `residual_seat`, `sampled_scores`, and `seed_digest`; `< 2` valid candidates return `residual_seat=None` and `exploration_triggered=False`; `2` valid candidates populate both seats with `exploration_triggered=False`.
- AE4. **Strict Causal Cutoff & Zero-Unknown Card Backfill** (Covers R1, R2, R5):
  - **Given** ledger rows at `2026-11-26T04:00:00+08:00` vs `cutoff_time="2026-11-26T00:35:28+08:00"` and all `64` repository cards (covering settled multi-clause cards `2981515.yaml`, `2981470.yaml`, `2981521.yaml`, `3018875.yaml`).
  - **When** `bayesian_select_playbooks` queries and `--bootstrap-bayesian-ledger` + `--verify-bayesian-ledger` run twice consecutively.
  - **Then** future rows after `cutoff_time - 3h` are excluded (`0` leakage), `UNKNOWN` bucket count across all `64` cards and `74` settled ledger rows is `0`, existing `primary`/`residual` roles (`72`/`2`) are preserved cleanly, and double-run SHA-256 digests match identically.
- AE5. **Conflict-Only Pre-Match Overhead Gate** (Covers R7, R9):
  - **Given** a routine match with `wiki_scan.matched = 2` vs a complex match with `wiki_scan.matched = 3` or `4`.
  - **When** `deep-analysis` Layer 2 follows `skills/deep-analysis/SKILL.md`.
  - **Then** `matched = 2` skips `bayesian_select_playbooks` (`0` extra MCP calls), while `matched >= 3` invokes it once, verifies `not:` on `residual_seat` before adoption, and freezes any unchosen 1X2-mapped shadow directions into `wiki_scan.shadow_candidates`.

### Scope Boundaries

- **Considered and Not Built:**
  - *Unseeded randomization on final 1X2 verdicts:* Excluded because football outcomes provide free full-information feedback and unseeded sampling breaks `03` conservation checks.
  - *Real-money Kelly / unit stake allocation:* Excluded per `AGENTS.md` §1.2 ("不给投注金额").
  - *Fine-grained 60+ individual-league buckets:* Excluded until post-migration ledger exceeds `500` structured rows.
  - *Automatic rewriting of `playbooks/*.md` rules:* Preserved under Aiyer outcome-bias barrier.
- **Deferred to Follow-Up Work:**
  - Asian-handicap directional contextual tracking (`受让不败` / `让球方`) after total structured samples exceed `200` prematch cards.
  - Evaluating `contextual_ts` vs `bayes_ucb` residual-seat discovery efficiency once `>= 50` post-migration `matched >= 3` conflicts accumulate.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Single-Shrinkage Logit-Space Hierarchical Transfer (`M_0 = 4.0`, `M_ctx = 4.0`)** (governs R1, R3): Avoids double shrinkage and `[0, 1]` boundary compression near extreme favorites/underdogs by transferring raw empirical global logit excess weighted once by $w_{\text{shrink}} = n_{\text{global}} / (n_{\text{global}} + M_0)$ onto `p_0c_anchor` (`mean_p_baseline_c` if $n_c>0$, else `mean_p_baseline_global` if $n_{\text{global}}>0$, else `0.50`), with zero-observation safe handling when $n_{\text{global}} = 0$.
- KTD2. **Deterministic Multi-Clause 12-Bucket AH/League Normalizer** (governs R1, R5): Strips `(full|half|no)_refund`, `188Bet`, `x/y` CID/count lists, and post-`非原` contrast phrases; splits `;`/`；` preferring clauses tagged `最新|现主流|终盘`, otherwise inspects arrow transitions (`->|→`) taking the rightmost step; resolves explicit numerical quarter-ball lines before Chinese/tier keyword fallback (`0` unknowns verified across all `64` frozen cards).
- KTD3. **Dual-Mode Residual-Slot Router (`bayes_ucb` Default + Seeded `contextual_ts`)** (governs R2, R7): Evaluates global drift status and context posteriors exclusively on strictly causal rows (`row.cutoff_time < row.kickoff_at` AND `row.kickoff_at <= cutoff_time - 3h`). Separates `primary_seat` (exploitation `posterior_mean_c - p_0c_anchor` minus drift penalty `-0.15`/`-0.05`, safe tie-break `(p_beat_market or 0.0, entity_id)`) from `residual_seat` (filtering out `DRIFT_ALERT` challengers unless only drifted challengers exist; ranking remaining candidates by `beta_ppf(ucb_quantile, a_c, b_c) - p_0c_anchor` under `bayes_ucb` or SHA-256-seeded `random.Random` Beta draws under `contextual_ts`, always emitting deterministic `seed_digest` and `sampled_scores`).
- KTD4. **Clean Stdlib Package Split Under `sports-math/engines/`** (governs R4, R10): Extracts `common.py` (constants, validation, timestamp/atomic JSONL I/O, incomplete beta/`beta_ppf`), `devig.py` (`OoEpcCalculator`, `PoissonEngine`), `conformal.py` (`ConformalEngine`), and `bayesian.py` (`BayesianTrackerEngine` + contextual selection); `server.py` prepends its parent dir to `sys.path` and re-exports all legacy symbols while staying `< 12 KB`.
- KTD5. **Pre-Match Frozen Shadow Slot & Post-Match Full-Information Logging** (governs R6, R7): When `matched >= 3`, `deep-analysis` persists optional `wiki_scan.shadow_candidates: [{page, direction}]` on `cards/{matchId}.yaml` pre-match, preventing any post-match hindsight inference of `direction` during `post-review`.
- KTD6. **H1 External Benchmark & Academic Tradeoff Matrix**:

| Reference Project / Paper | Core Approach | Borrowed Here | Not Adopted & Why |
| :--- | :--- | :--- | :--- |
| Russo, Van Roy, Kazerouni, Osband & Wen (2018, *Found. Trends Mach. Learn.*) | Thompson Sampling over Beta/conjugate posteriors across contexts | Exact seeded Beta quantile posterior sampling (`contextual_ts` option) & zero-cost exploration rationale | Randomizing final action when full-information feedback reveals counterfactual outcomes |
| Kaufmann, Cappé & Garivier (2012, *AISTATS*) | Bayes-UCB deterministic quantile exploration of Beta credible intervals | Default `bayes_ucb` residual-seat scoring via `beta_ppf(0.90, a_c, b_c)` anchored to market odds | Unbounded asymptotic schedules requiring manual horizon tuning `t` |
| Hong, Kveton, Zaheer & Ghavamzadeh (2022, *AISTATS*) | Hierarchical Bayesian multi-task bandits sharing hyper-priors across tasks | Two-level shrinkage from global playbook performance to `(league_tier, ah_tier)` child buckets | MCMC / variational hyper-prior fitting (overkill & non-deterministic vs closed-form shrinkage) |
| `fidelity/mabwiser` (GitHub) | Parallelizable Python contextual bandit policies (`UCB1`, `TS`, neighborhood clusters) | Clean separation between context extraction, policy scoring, and expectation summary objects | Heavy `scikit-learn`/`numpy`/`pandas` runtime dependency forbidden in pure-stdlib `sports-math` |

### High-Level Technical Design

```mermaid
flowchart TB
    SM["sports-math server.py (<12 KB FastMCP + CLI)"] --> COM["engines/common.py (Beta math + atomic JSONL)"]
    SM --> DEV["engines/devig.py (OoEpcCalculator + PoissonEngine)"]
    SM --> CON["engines/conformal.py (LAC + Mondrian + ACI)"]
    SM --> BAY["engines/bayesian.py (12-Bucket Hierarchical + Bayes-UCB / Seeded CTS)"]
    DA["deep-analysis Layer 2"] -->|"Only if wiki_scan.matched >= 3"| BAY
    BAY -->|"primary_seat + residual_seat (zero RNG on 1X2 verdict)"| DA
    PR["post-review Step 3.6 & 4.6"] -->|"primary / residual / shadow + context_bucket"| BAY
    BAY <-->|"atomic JSONL"| LED["data/bayesian_tracker.jsonl"]
```

```mermaid
flowchart LR
    G["Global Causal History (n_global, p_hat_global, p0_global)"] -->|"delta_logit = w * (logit(p_hat) - logit(p0_global))"| SH["Shrink Weight w = n_global / (n_global + M_0)"]
    C["Context Bucket Obs (n_c, s_c, p0_c_anchor)"] --> AN["Prior Center mu_0c = clip(sigmoid(logit(p0_c_anchor) + delta_logit), 0.02, 0.98)"]
    SH --> AN
    AN --> POST["Posterior Beta(M_ctx * mu_0c + s_c, M_ctx * (1 - mu_0c) + n_c - s_c)"]
    POST --> EXP["Primary: Posterior Mean Excess (w/ Drift Penalty)"]
    POST --> RES["Residual: Bayes-UCB or Seeded CTS (non-DRIFT_ALERT preferred)"]
```

### Assumptions

- Settled prematch cards (`62` of `64` frozen cards matching `odds_cutoff < kickoffTime`, yielding `74` ledger rows) retain readable `announce.memory_summary.identity.league` and `announce.memory_summary.regime.{league_tier, ah_tier_and_refund}` for `--bootstrap-bayesian-ledger`.
- Legacy `v1.3.0` callers of `bayesian_record_outcomes` or `bayesian_health_report` omitting contextual fields remain 100% compatible (`context_bucket: "unknown"` only when an ad-hoc synthetic test omits context metadata).

### System-Wide Impact & Risks

- **Consumer Field Parity Checklist (between `sports-math` `v1.4.0` and `skills/deep-analysis` / `skills/post-review`):**
  - `bayesian_select_playbooks` inputs: `candidate_ids`, `context_bucket` (or `league`, `league_tier`, `ah_tier_and_refund`), `cutoff_time`, `ledger_path`, `mode` (`"bayes_ucb"` | `"contextual_ts"`), `seed_key`, `ucb_quantile`.
  - `bayesian_select_playbooks` outputs: `status`, `algorithm`, `mode`, `context_bucket`, `causal_rows`, `exploration_triggered`, `primary_seat`, `residual_seat`, `shadow_candidates`, `seed_digest`, `sampled_scores`, `skipped`, `candidates[]` (`entity_id`, `entity_type`, `n_global`, `n_context`, `p_0c_anchor`, `prior_center_c`, `posterior_mean_c`, `ucb_c`, `ucb_excess`, `sampled_excess`, `exploit_score`, `advisory_status_global`).
  - `bayesian_record_outcomes` new optional input/row fields: `context_bucket`, `league`, `league_tier`, `ah_tier_and_refund`, `observation_role` (`"primary"` | `"residual"` | `"shadow"`).
  - `bayesian_health_report` new optional parameters/outputs: `context_bucket`, `include_contexts` -> each entity adds `contexts: { <bucket>: { n_obs, hits, mean_p_baseline, p_0c_anchor, prior_center, posterior_mean, ci90, ucb90_excess, p_beat_market } }` while retaining all 17 `v1.3.0` top-level entity keys unchanged.
- **Risk — Packaging & `sys.path` under `unittest discover` or Hatchling:** Prevented explicitly by adding the `Path(__file__).resolve().parent` `sys.path` guard at the top of `server.py` and configuring `[tool.hatch.build.targets.wheel]` (`packages = ["engines"]`, `only-include = ["engines", "server.py"]`) in `pyproject.toml`.
- **Risk — `matched >= 3` call budget overflow when SQL truncates:** Baseline `matched >= 3` run uses `22–23 <= 25` calls cleanly (`SKILL.md:8` already authorizes exceeding 25 with explicit explanation only when evidence splits force extra queries).

---

## Implementation Units

### U1. Modularize `sports-math` Into `engines/` and Implement Contextual Hierarchical Engine (`v1.4.0`)

- **Goal:** Split `server.py` (`79,185 B`) into clean pure-stdlib `engines/` modules (`< 46,080 B` each), add 12-bucket context normalization + logit-space 2-level hierarchical shrinkage + `bayesian_select_playbooks` (`bayes_ucb` + seeded `contextual_ts`), extend `bayesian_record_outcomes` / `bayesian_health_report`, and bump `version="1.4.0"`.
- **Requirements:** R1, R2, R3, R4, R5, R10; cites KTD1, KTD2, KTD3, KTD4, KTD6.
- **Dependencies:** None.
- **Files:**
  - `~/.gemini/services/sports-math/engines/__init__.py` (create)
  - `~/.gemini/services/sports-math/engines/common.py` (create: constants, validation helpers, timestamp/atomic JSONL I/O, incomplete beta/`beta_ppf`)
  - `~/.gemini/services/sports-math/engines/devig.py` (create: `OoEpcCalculator`, `PoissonEngine`)
  - `~/.gemini/services/sports-math/engines/conformal.py` (create: `ConformalEngine`)
  - `~/.gemini/services/sports-math/engines/bayesian.py` (create: `BayesianTrackerEngine`, `normalize_context_bucket`, `evaluate_context`, `select_playbooks`)
  - `~/.gemini/services/sports-math/server.py` (modify: `sys.path` guard, re-exports, `@mcp.tool() bayesian_select_playbooks`, updated `bayesian_record_outcomes`/`bayesian_health_report`, `version="1.4.0"`)
  - `~/.gemini/services/sports-math/tests/test_server.py` (modify: add AE1–AE4 hierarchical, Bayes-UCB, `DRIFT_ALERT` exclusion, seeded CTS, `< 2` candidates, causal cutoff, backward-compat & stdio MCP smoke tests)
  - `~/.gemini/services/sports-math/pyproject.toml` (modify: `1.3.0 -> 1.4.0`, `[tool.hatch.build.targets.wheel]`)
  - `~/.gemini/services/sports-math/README.md` (modify: document tool #8 `bayesian_select_playbooks`, hierarchical contextual metrics, citations)
- **Approach:**
  1. Extract `common.py`, `devig.py`, `conformal.py` cleanly from `server.py:44-1020`, verifying every module stays well below `46,080 B` and imports zero third-party packages.
  2. Implement upgraded `BayesianTrackerEngine` in `engines/bayesian.py`: `normalize_league_tier`, `normalize_ah_tier`, `normalize_context_bucket`, logit-space `evaluate_context`, causal `select_playbooks` (strictly filtering `row.cutoff_time < row.kickoff_at` AND `row.kickoff_at <= cutoff_time - 3h` before computing both `advisory_status_global` and context metrics; `DRIFT_ALERT` excluded from `residual_seat` unless no healthy challenger remains; deterministic `seed_digest` & `sampled_scores`), `observation_role` persistence, contextual `health_report`, and `bootstrap_from_repo` / `verify_ledger_file`.
  3. Prepend parent dir to `sys.path` in `server.py`, re-export all legacy symbols (`OoEpcCalculator`, `PoissonEngine`, `ConformalEngine`, `BayesianTrackerEngine`, `_is_truthy_flag`, `_is_strict_finite_number`, `_betacf`, `regularized_incomplete_beta`, `beta_ppf`), register tool #8 `bayesian_select_playbooks`, configure Hatchling in `pyproject.toml`, and update `README.md`.
- **Execution note:** Implement and run unit tests (`test_server.py`) before modifying main-repo files.
- **Test scenarios:**
  - Modular backward parity: importing `OoEpcCalculator`, `PoissonEngine`, `ConformalEngine`, `BayesianTrackerEngine` and all helpers from `server.py` works identically under `unittest discover` from main repo root and all existing 20 tests pass.
  - Covers AE1: verify logit-space shrinkage `evaluate_context` yields `~0.6657` (`0.40 -> 0.6657`) with zero double shrinkage and smooth `[0.02, 0.98]` behavior at `p_0=0.15` and `0.85`, plus safe `n_global = 0` cold start (`0.50`).
  - Covers AE2: verify `bayesian_select_playbooks(mode="bayes_ucb")` puts healthy leader on `primary_seat`, `H1` wide-interval challenger on `residual_seat`, and `DRIFT_ALERT` (`25` wins + `10` misses) in `shadow_candidates` rather than `residual_seat`.
  - Covers AE3: verify `mode="contextual_ts"` produces byte-identical `residual_seat`, `sampled_scores`, and `seed_digest` with both explicit `seed_key` and default `seed_key=None`, plus `0`/`1`/`2`/duplicate candidate handling.
  - Covers AE4: verify causal cutoff (`kickoff_at <= cutoff_time - 3h`), `observation_role` persistence, and stdio JSON-RPC subprocess `bayesian_select_playbooks` execution.
- **Verification:** `unittest discover` passes 100% under host `Python 3.13.14`; every file under `~/.gemini/services/sports-math/` is strictly `< 46,080 B`.

### U2. Backfill Contextual Fields in `data/bayesian_tracker.jsonl`

- **Goal:** Deterministically rebuild `data/bayesian_tracker.jsonl` via `--bootstrap-bayesian-ledger` so all `74` settled rows carry verified `context_bucket`, `league_tier`, `ah_tier`, and `observation_role` with `0` `"unknown"` buckets.
- **Requirements:** R5, R9, R10; cites KTD2, KTD5.
- **Dependencies:** U1.
- **Files:**
  - `data/bayesian_tracker.jsonl` (overwrite deterministically via `server.py --bootstrap-bayesian-ledger`)
- **Approach:**
  1. Run `server.py --bootstrap-bayesian-ledger --repo-root . --output data/bayesian_tracker.jsonl` twice consecutively under `Python 3.13.14` (preserving existing `wiki_hits[].role` `primary|residual` on settled cards).
  2. Run `--verify-bayesian-ledger data/bayesian_tracker.jsonl --min-rows 70` and inspect counts confirming `0` `"unknown"` buckets and identical double-run SHA-256 digests.
- **Test scenarios:**
  - Covers AE4: double-run bootstrap emits identical `BAYES_LEDGER_OK 74 sha256=<16hex>` with `UNKNOWN_BUCKET_ROWS=0` and `72 primary + 2 residual` roles.
- **Verification:** `IDEMPOTENT=True`, `UNKNOWN_BUCKET_ROWS=0`, `VERIFY=BAYES_LEDGER_OK 74 sha256=...`.

### U3. Wire Conflict-Only Pre-Match Exploration Routing in `deep-analysis`

- **Goal:** Enable zero-overhead (`matched >= 3` only) contextual exploration routing for the residual challenger seat in `deep-analysis` without altering routine matches or touching protected sibling files.
- **Requirements:** R7, R9, R10; cites KTD3, KTD5.
- **Dependencies:** U1, U2.
- **Files:**
  - `skills/deep-analysis/SKILL.md` (modify: `L36` tool count `6 -> 7`, 工位 2.1 inline tool `#7`, 工位 3 Layer 2 `matched >= 3` cap & residual protocol around `L87`)
  - `skills/deep-analysis/references/03-裁决与交接.md` (modify: `L50-51` optional `wiki_scan` fields including frozen `shadow_candidates: [{page, direction}]`)
- **Approach:**
  1. Update `skills/deep-analysis/SKILL.md` (`L36` `6 个` -> `7 个`) and append inline MCP signature `#7 bayesian_select_playbooks` passing `league`, `league_tier`, `ah_tier_and_refund`, `cutoff_time="{evidence_cutoff_at}"`, `ledger_path`, and default `mode="bayes_ucb"`.
  2. Update `SKILL.md:87`: unify `matched >= 3` into the `<= 4` doc budget (closing the `matched == 3` gap), specify `0` extra MCP calls when `matched <= 2`, and instruct the Worker on `matched >= 3` to verify `not:` on `residual_seat` first (falling back to `shadow_candidates[0]` and logging rejection in `competing_explanation`/`doubts` if `not:` falsifies it).
  3. Update `03-裁决与交接.md:50-51`: add optional pre-match frozen keys under `wiki_scan` (`context_bucket`, `exploration_mode`, `residual_selected`, `shadow_candidates: [{page, direction}]` for unchosen 1X2-mapped hits when `matched >= 3`).
- **Test scenarios:**
  - Test expectation: none (instructional Markdown files) — verified via grep parity checks (`G3`), byte-size check (`G4`), and protected-file diff check (`G6`).
- **Verification:** `DA_SKILL_SELECT_HITS >= 2`, `matched >= 3` unified cleanly, zero 7-digit IDs or team names added.

### U4. Wire Context & Shadow Scoring Into `post-review` and Update OKF Wiki Card

- **Goal:** Upgrade `post-review` to log `context_bucket` + `observation_role` (`primary | residual | shadow`) across fired and pre-match shadow candidates, surface contextual/exploration status lines in reports, and document the method in OKF v0.3 `wiki/evaluation/`.
- **Requirements:** R6, R8, R9, R10; cites KTD1, KTD5, KTD6.
- **Dependencies:** U1, U2, U3.
- **Files:**
  - `skills/post-review/references/01-论文与庄家复盘.md` (modify: `L76` Step 3.6 item 5 and `L137-139` Step 4.6 contextual + shadow scoring notes)
  - `skills/post-review/references/02-报告与记忆.md` (modify: `L68-69` add contextual bucket & residual/shadow exploration summary bullet)
  - `skills/deep-analysis/wiki/evaluation/bayesian-updating-and-eprocess-tracker.md` (modify: update `description`, `sources`, both `not:` #1 and #2, and §一 contextual hierarchical shrinkage + Bayes-UCB/CTS mechanics while preserving §二 SSOT pointer)
  - `skills/deep-analysis/wiki/log.md` (modify: prepend one concise `v1.4.0` entry)
- **Approach:**
  1. Update `01-论文与庄家复盘.md:76` so `bayesian_record_outcomes` reads `wiki_hits[]` (`primary | residual`) + optional `wiki_scan.shadow_candidates[]` (`shadow`) filtered strictly to `direction in {"主胜", "平", "客胜"}` and `known_answer_replay=false`, passing `league`/`league_tier`/`ah_tier_and_refund` (or `context_bucket`) and `observation_role`, and update `L137-139` to inspect per-context shrinkage summaries via `bayesian_health_report`.
  2. Update `02-报告与记忆.md:68-69` with a compact contextual bucket & residual exploration summary line below the 7-column top table.
  3. Update `bayesian-updating-and-eprocess-tracker.md` (narrowing `not:` #1 to final-verdict RNG ban and updating `not:` #2 `instead` to sanction `matched >= 3` conflict-only seat ranking, adding honest metadata-only citations for Russo et al. 2018 / Kaufmann et al. 2012 / Hong et al. 2022, preserving §二 SSOT pointer untouched) and prepend `wiki/log.md`.
- **Test scenarios:**
  - Test expectation: none (OKF bundle & review docs) — verified via `G3`, `G4` (`< 46,080 B`), `G5` (`validate.py --strict` 0 errors / 0 warnings), and `G6`.
- **Verification:** `validate.py "skills/deep-analysis/wiki" --strict` passes with `0 errors, 0 warnings`; `nineteen-papers-execution-matrix.md` and all 11 `playbooks/*.md` remain completely untouched.

### U5. Unified Graphify Incremental Knowledge Graph Sync

- **Goal:** Sync both deferred `v1.3.0` docs and newly modified `v1.4.0` files losslessly into `graphify-out/graph.json`, `GRAPH_REPORT.md`, `graph.html`, and `manifest.json`.
- **Requirements:** R10.
- **Dependencies:** U3, U4.
- **Files:**
  - `graphify-out/graph.json` (modify via official incremental merge)
  - `graphify-out/GRAPH_REPORT.md` (modify)
  - `graphify-out/graph.html` (modify)
  - `graphify-out/manifest.json` (modify)
- **Approach:**
  1. Run `graphify.detect.detect_incremental` + semantic cache check via `$env:USERPROFILE\.local\uv-tools\graphifyy\Scripts\python.exe` (piping stdin), capturing `.graphify_old.json` and per-file `old_nodes` baselines.
  2. Dispatch balanced parallel semantic extraction subagents writing `.graphify_chunk_*.json` (meeting or exceeding `old_nodes` per file), verify `B3.5_UNREAD=0` and `B3.5_PARTIAL=0`, run `build_merge` passing returned `G` directly into `cluster(G)` and `to_json(G, communities, "graphify-out/graph.json", force=False)`, regenerate `GRAPH_REPORT.md`, export HTML, and delete all `.graphify_*` staging files.
  3. Confirm post-merge `detect_incremental` reports `new_total=0 deleted=0` and `graphify query "bayesian_select_playbooks context_bucket Bayes-UCB" --budget 600` hits the updated docs.
- **Test scenarios:**
  - Test expectation: none (graph artifact) — verified via clean staging removal and `G7` live query + `new_total=0`.
- **Verification:** `TO_JSON_WROTE=True`, zero `.graphify_*` leftovers, live query retrieves `v1.3.0`/`v1.4.0` nodes.

### U6. Final Cross-Repo Diff & Gate Audit

- **Goal:** Perform one read-only final audit across both repositories verifying `R1–R10`, `G1–G7`, consumer field parity, byte limits, and protected-file isolation before delivering to `主人`.
- **Requirements:** R1–R10.
- **Dependencies:** U1–U5.
- **Files:** Read-only cross-repo verification.
- **Approach:**
  1. Verify field parity across `engines/bayesian.py`, `skills/deep-analysis/SKILL.md`, `03-裁决与交接.md`, and `skills/post-review/references/{01,02}`.
  2. Execute gates `G1–G7` after final edits and stop without executing any unauthorized Git commit or push.
- **Verification:** All `G1–G7` verbatim green; remind `主人` to reload `sports-math` MCP (`v1.4.0`) and ask before any `提交git`.

---

## Verification Contract

Every baseline below was measured against the current repository state immediately before authoring this plan.

| Gate | Unit | Exact Verification Command (PowerShell) | Measured Baseline | Required Post-Change Output |
| :--- | :---: | :--- | :--- | :--- |
| **G1** | U1 | `& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -m unittest discover -s "$env:USERPROFILE\.gemini\services\sports-math\tests" -v`; inspect `server.py` `version=` & `def bayesian_select_playbooks`, `Test-Path "$env:USERPROFILE\.gemini\services\sports-math\engines"`, and `Length` of every `.py`/`.md` under `sports-math` | `20 tests OK`; `SM_SELECT_DEFS=0`; `SM_SERVER_BYTES=79185`; `SM_VERSION=version="1.3.0"`; `SM_ENGINES_DIR_EXISTS=False` | All `>= 26` tests OK (incl. stdio smoke & modular import parity); `SM_SELECT_DEFS=1`; `SM_VERSION=version="1.4.0"`; `SM_ENGINES_DIR_EXISTS=True`; every file in `sports-math` `< 46,080 B` |
| **G2** | U2 | Run `--bootstrap-bayesian-ledger` twice under `Python 3.13.14` + `--verify-bayesian-ledger data/bayesian_tracker.jsonl --min-rows 70` + inspect JSONL `context_bucket` / `observation_role` counts via stdin Python | `BAYES_LEDGER_CTX_ROWS=0` | `IDEMPOTENT=True`, `VERIFY=BAYES_LEDGER_OK 74 sha256=<16hex>`, `BAYES_LEDGER_CTX_ROWS=74`, `UNKNOWN_BUCKET_ROWS=0` |
| **G3** | U3, U4 | `Select-String` counts on `skills/deep-analysis/SKILL.md` (`bayesian_select_playbooks`), `03-裁决与交接.md` (`shadow_candidates`), `01-论文与庄家复盘.md` (`context_bucket|observation_role`), and `bayesian-updating-and-eprocess-tracker.md` | `DA_SKILL_SELECT_HITS=0`; `PR_01_CTX_HITS=0`; `WIKI_BAYES_CTX_HITS=0` | `DA_SKILL_SELECT_HITS >= 2` (with `matched >= 3` guard); `SHADOW_SCHEMA >= 1`; `PR_01_CTX_HITS >= 2`; `WIKI_BAYES_CTX_HITS >= 4` |
| **G4** | U3, U4 | Exact byte-size check on the 5 modified main-repo markdown docs (`SKILL.md`, `03-裁决与交接.md`, `01-论文与庄家复盘.md`, `02-报告与记忆.md`, `bayesian-updating-and-eprocess-tracker.md`) | All 5 under cap pre-edit | Every one of the 5 owned main-repo markdown docs strictly `< 46,080 B` |
| **G5** | U4 | `python "$env:USERPROFILE\.gemini\config\plugins\okf\skills\okf-generate\scripts\validate.py" "skills/deep-analysis/wiki" --strict` | `45 files conformant` (`v1.3.0` baseline) | `45 files checked: 0 errors, 0 warnings` (`The bundle is conformant.`) |
| **G6** | U3, U4 | `git diff --check`; H2 diff scan strictly on the 6 owned `U3–U4` files; protected-file diff check (`AGENTS.md`, `skills/recommendation/SKILL.md`, `skills/deep-analysis/wiki/playbooks/`, `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md`, `data/2026-*/cards/`, `data/2026-*/*.db`) | Clean baseline | `git diff --check` exit 0; `0` 7-digit ID additions in owned files; protected-file diff completely empty |
| **G7** | U5 | Post-merge `detect_incremental` + `& "$env:USERPROFILE\.local\uv-bin\graphify.exe" query "bayesian_select_playbooks context_bucket Bayes-UCB" --budget 600` | New/deferred docs unmerged | `TO_JSON_WROTE=True`, `new_total=0 deleted=0`, live query hits new nodes |

---

## Definition of Done

- All 6 implementation units (`U1–U6`) completed in dependency order.
- All 7 verification gates (`G1–G7`) pass verbatim on the final edited state.
- Every code/doc file modified or created in `sports-math` (`server.py`, `engines/*.py`, `tests/test_server.py`, `README.md`, `pyproject.toml`) and `U3–U4` main-repo docs (excl. append-only `wiki/log.md`) is strictly `< 46,080 B`.
- Zero abandoned temp scripts, zero `.graphify_*` leftovers, zero touched protected files, and zero unauthorized Git commits/pushes.
- Final delivery reminds `主人` to reload `sports-math` MCP (`v1.4.0`) and asks before any `提交git`.
