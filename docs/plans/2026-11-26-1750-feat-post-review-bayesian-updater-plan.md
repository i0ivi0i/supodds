---
title: Post-Review Automated Bayesian Updating and E-Process Lifecycle - Plan
type: feat
date: 2026-11-26
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Post-Review Automated Bayesian Updating and E-Process Lifecycle - Plan

## Goal Capsule

- **Objective:** Operators reviewing settled matches receive objective, odds-difficulty-adjusted posterior win rates, anytime-valid market-beating evidence, and playbook drift warnings without manual counting, low-odds false promotions, or pre-match analysis latency.
- **Means:** Add a pure-stdlib Bayesian & anytime-valid e-process tracking engine (`BayesianTrackerEngine`) to the sibling `sports-math` MCP (`v1.3.0`), persist causal `(match_id, entity_id)` observations in `data/bayesian_tracker.jsonl`, replace the fixed `5-match / 70%` lifecycle rule in `post-review` directly, and bundle the conformal P2 polish fixes (`KTD1–KTD7`).
- **Authority Hierarchy:** Global user rules & `AGENTS.md` gates (H1–H4, zero temp scripts, zero unauthorized Git actions) > Product Contract (`R1–R10`) > Planning Contract (`KTD1–KTD7`) > Implementation Units (`U1–U6`).
- **Execution Profile:** Standard multi-unit software feature spanning two local repositories (main repo + `~/.gemini/services/sports-math`); deterministic unit tests + CLI ledger verification + OKF strict validation + Graphify incremental sync.
- **Stop Conditions:** Stop and escalate if (1) any edit would touch protected files (`AGENTS.md`, `skills/deep-analysis/SKILL.md`, `skills/recommendation/SKILL.md`, `skills/deep-analysis/wiki/playbooks/*.md`, `skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md`, `data/2026-*/*.db`, existing `data/*/cards/*.yaml`), (2) historical bootstrap fabricates per-match baseline odds for untagged legacy cards, (3) `validate.py --strict` reports any error/warning, or (4) any unit attempts `git commit`/`git push` without explicit `提交git`.
- **Completion & Shipping:** Local implementation and verification only (`ce-work`); no Git commit or push until `主人` reviews and issues `提交git`, and `主人` reloads the `sports-math` MCP connection after `v1.3.0` lands.

---

## Product Contract

### Summary

Replace the legacy fixed `5-match / 70%` hypothesis promotion gate in `post-review` with a deterministic Bayesian updating and anytime-valid e-process engine inside `sports-math` MCP (`v1.3.0`). Every settled pre-match review batch automatically updates market-baseline-anchored Beta posteriors, anytime-valid positive/negative betting e-processes, and exponentially discounted CUSUM drift detectors for draft hypotheses (`H1–H7`), `stable` `playbooks/` / `features/` cards, and the system's 1X2 primary portfolio. When supplied `entity_metadata` (`stale_after`) and `as_of`, `bayesian_health_report` emits auditable advisory statuses (`COLLECTING`, `STALE_REVIEW`, `PROMOTE_RECOMMENDED`, `STRONG_EVIDENCE`, `DEPRECATE_RECOMMENDED`, `HEALTHY`, `DRIFT_WATCH`, `DRIFT_ALERT`) while keeping rule prose edits under causal/human audit and keeping pre-match `deep-analysis` untouched. Conformal P2 hardening (`R9`) ships in the same pass.

### Problem Frame

The current `post-review` workflow evaluates draft hypotheses (`H1–H7` in `skills/deep-analysis/wiki/index.md` §四, currently 1–6 matches each) with a hardcoded `>= 5 matches and >= 70%` gate (`skills/post-review/references/01-论文与庄家复盘.md:40,96,135-136`). That fixed gate treats 4/5 wins on heavy `1.30` favorites (`p_mkt ≈ 0.75`, zero real alpha) identically to 4/5 wins on `3.30` draws/underdogs (`p_mkt ≈ 0.30`, strong alpha), inflates false positives under daily sequential peeking, relies on manual LLM counting, and provides no continuous drift detection for promoted `playbooks/*.md` cards when bookmakers shift pricing behavior.

### Key Decisions

- **Direct replacement of legacy `5-match / 70%` gate** (session-settled: user-directed — chosen over dual-track parallel rules with the legacy 5-match/70% gate: H4 single-canonical-path discipline and Git provides instant rollback). Governs R4, R6, R7.
- **Deterministic offloaded computation with advisory-only output** (session-settled: user-approved — chosen over LLM arithmetic or autonomous playbook prose rewriting: eliminates calculation drift, honors dual-mode human approval and Aiyer outcome-bias barrier). Governs R1, R5, R6.
- **Zero pre-match `deep-analysis` intrusion and no Thompson Sampling** (session-settled: user-approved — chosen over pre-match Bayesian probability override or randomized bandit exploration: football outcomes provide full-information feedback, prevents Double Counting and adds zero pre-match latency/tokens). Governs R8.
- **Honest cold-start for untagged legacy history** (session-settled: user-approved — chosen over back-filling fabricated baseline odds onto untagged historical cards: preserves data authenticity under Gate 1 and H2). Governs R3.
- **Bundle prior conformal P2 hardening items in the same release** (session-settled: user-approved — chosen over opening a separate cleanup task: clean single-pass hygiene across `sports-math` and `03-裁决与交接.md`). Governs R9.

### Requirements

**Bayesian & E-Process Engine (`sports-math` v1.3.0)**

- R1. Expose two deterministic, pure-stdlib MCP tools in `~/.gemini/services/sports-math/server.py` (`bayesian_record_outcomes` and `bayesian_health_report`, where `bayesian_health_report` accepts optional `entity_metadata` with `stale_after` and `as_of`) that compute market-anchored conjugate Beta posteriors (mean and 90% credible interval), exact posterior probability of beating/trailing the market baseline, anytime-valid mixture betting e-processes (`e_pos`, `e_neg`, `anytime_p_pos`), exponentially discounted Beta posteriors (`decay_gamma = 0.95`), and resetting Page-CUSUM drift detectors (`cusum_drift_e`) per canonical entity.
- R2. Enforce strict anti-leakage and data hygiene on every recorded observation: reject `known_answer_replay` (boolean `True` or truthy strings `"true"`/`"1"`/`"yes"`), require parseable `cutoff_time < kickoff_at`, reject invalid/`bool`/non-finite/`<=0`/`>=1` `p_baseline` and clamp valid `(0, 1)` baselines to `[0.02, 0.98]`, deduplicate idempotently by `(match_id, entity_id)`, skip unmapped/non-1X2 directions (`仅降信心`, `受让不败`, `让球方`, prose notes) unless explicit `p_baseline` and binary `hit` are supplied, exclude push/cancelled matches from binary denominators, and include all settled pre-match directional misses regardless of post-hoc `Noise` labels to prevent survivorship bias.

**Canonical Ledger & Honest Bootstrap**

- R3. Persist observations in `data/bayesian_tracker.jsonl` at `(match_id, entity_id)` grain with deterministic chronological ordering, atomic temp-file writes, and CLI `--bootstrap-bayesian-ledger` / `--verify-bayesian-ledger` commands that normalize legacy `wiki_hits[].page` strings into canonical `playbooks/<slug>.md` / `features/<slug>.md` IDs, seed only verifiable 1X2 directional hits (`主胜`/`平`/`客胜`) plus `portfolio:1x2_primary` from settled prematch cards (skipping `仅降信心`, `受让不败`, `让球方`, and untagged cards), and preserve `H1–H7` prior tallies strictly as informational cold-start notes without fabricating per-match baseline rows.

**Post-Review Lifecycle & Reporting Integration**

- R4. Replace every active `5-match / 70%` and `extend to 10 matches` promotion/deprecation rule across `skills/post-review/` and `skills/deep-analysis/wiki/` local-policy sections with the canonical Bayesian + e-process lifecycle for `draft` entities (`H1–H7`): `COLLECTING` (`n_obs < 5` or below thresholds), `PROMOTE_RECOMMENDED` (exploratory screen: `n_obs >= 5`, `p_beat_market >= 0.90`, and `e_pos >= 5.0`; Ville `alpha=0.05` confirmation label `STRONG_EVIDENCE` when `e_pos >= 20.0`), `DEPRECATE_RECOMMENDED` (`n_obs >= 5`, `p_below_market >= 0.85`, and `e_neg >= 5.0`), and `STALE_REVIEW` (`as_of >= stale_after` while still `COLLECTING`, never auto-deleting).
- R5. Monitor all `stable` `playbooks/*.md` (and `features/*.md` / `portfolio:*`) entities via discounted posterior and Page-CUSUM drift alerts: `HEALTHY`, `DRIFT_WATCH` (`decayed_n_eff >= 5.0` and (`decayed_p_below_market >= 0.80` or `cusum_drift_e >= 5.0`)), and `DRIFT_ALERT` (`decayed_n_eff >= 8.0` and (`decayed_p_below_market >= 0.90` or `cusum_drift_e >= 8.0`)), surfacing `Enrich not:` review signals in `post-review` without ever auto-rewriting playbook text.
- R6. Wire `post-review` step 3.6/4.6/8.5.1 to invoke `bayesian_record_outcomes` (single batch call per review day) and `bayesian_health_report` (passing `entity_metadata` from `wiki/index.md` §四 and current `as_of`), displaying compact Bayesian verification lines in `02-报告与记忆.md` §2 without altering the mandatory 7-column table header or adding a second top-level table.
- R7. Maintain OKF v0.3 conformance (`validate.py --strict` 0 errors / 0 warnings), add one evaluation knowledge card `skills/deep-analysis/wiki/evaluation/bayesian-updating-and-eprocess-tracker.md` (honest metadata-only disclosure, no fabricated `verified[]`, no edits to `nineteen-papers-execution-matrix.md`), update existing `wiki/evaluation/` local-policy notes + `wiki/index.md` §四/§五 + `wiki/evaluation/index.md`, prepend `wiki/log.md`, and run Graphify incremental sync.

**Boundaries & Bundled Conformal P2 Hardening**

- R8. Keep pre-match `skills/deep-analysis/SKILL.md`, `skills/recommendation/SKILL.md`, `AGENTS.md`, and all 11 `skills/deep-analysis/wiki/playbooks/*.md` completely untouched; zero added pre-match MCP calls, latency, or tokens.
- R9. Resolve all 3 actionable code/schema P2 items from the prior conformal review: (a) in `ConformalEngine.record_outcomes`, enforce required parseable `cutoff_time < kickoff_at`, truthy-string `known_answer_replay` rejection, and `not isinstance(alpha_t, bool)` + `math.isfinite` validation; (b) in `ConformalEngine.predict_1x2`, inherit `causal_rows[-1]["alpha_next"]` only when caller's `alpha_target` matches the row's stored `alpha_target` within `1e-9`; (c) in `skills/deep-analysis/references/03-裁决与交接.md:92`, document `tier: "HIGH_CONVICTION | DUAL_NEEDED | HIGH_ENTROPY_NO_PARLAY | null"`.
- R10. Enforce H2 anti-leakage (zero team names or 7-digit `matchId` additions in `skills/`), keep every modified/created file (except append-only `wiki/log.md`) under `46,080 B`, and perform zero unauthorized Git commits or pushes.

### Acceptance Examples

- AE1. **Low-odds favorite mirage blocked** (Covers R1, R4):
  - **Given** a draft hypothesis `H9` with 5 settled pre-match wins (`hit=1`) on heavy favorites (`p_baseline=0.75`).
  - **When** `bayesian_record_outcomes` and `bayesian_health_report` evaluate `H9`.
  - **Then** `e_pos < 2.0` (`< 5.0`) and `advisory_status == "COLLECTING"`, blocking false promotion despite 5/5 raw hits.
- AE2. **Underdog / draw true alpha detected** (Covers R1, R4):
  - **Given** a draft hypothesis `H8` with 4 wins and 1 loss across 5 matches at `p_baseline=0.30`.
  - **When** `bayesian_record_outcomes` evaluates `H8`.
  - **Then** `p_beat_market >= 0.90`, `e_pos >= 5.0`, and `advisory_status == "PROMOTE_RECOMMENDED"`.
- AE3. **Stable playbook regime drift detected after historical wins** (Covers R1, R5):
  - **Given** `playbooks/false-favorite-trap.md` has 20 early wins at `p_baseline=0.50` followed by 10 consecutive misses at `p_baseline=0.50`.
  - **When** `bayesian_health_report` evaluates the playbook.
  - **Then** `cusum_drift_e >= 8.0`, `decayed_p_below_market > 0.50`, and `advisory_status == "DRIFT_ALERT"`, proving the resetting CUSUM detector catches recent decay even after a large winning history.
- AE4. **Strict temporal & replay firewall on both engines** (Covers R2, R9):
  - **Given** records with `known_answer_replay: "true"`, missing/malformed `cutoff_time`, `cutoff_time >= kickoff_at`, or `alpha_t: True`.
  - **When** passed to `conformal_record_outcomes` or `bayesian_record_outcomes`.
  - **Then** every invalid record is rejected into `skipped[]` with an explicit error code and never persisted to disk.
- AE5. **Honest idempotent bootstrap from repository cards** (Covers R3):
  - **Given** the frozen repository `data/2026-*/cards/*.yaml` and settled scores in `meta.md`/`journal.md`.
  - **When** `--bootstrap-bayesian-ledger` runs twice consecutively.
  - **Then** both runs produce byte-identical SHA-256 hashes, normalize legacy playbook paths to canonical `playbooks/<slug>.md`, skip `仅降信心`/`受让不败`/`让球方` and untagged cards, include `portfolio:1x2_primary` (`>= 60` rows), and pass `--verify-bayesian-ledger`.

### Scope Boundaries

- **Considered and Not Built (per plan scoping & H2/H4 discipline):**
  - *Thompson Sampling / randomized bandit selection:* Excluded because settled football matches provide full-information feedback (outcomes reveal regardless of pick); random exploration adds irreproducible noise. Would only reconsider for a separate real-money multi-strategy bankroll allocator.
  - *Pre-match Bayesian probability override in `deep-analysis`:* Excluded to prevent Double Counting against already-priced Pinnacle OO-EPC closing lines and to keep pre-match latency/token cost at zero. Would reconsider only after >= 200 out-of-sample matches show systematic residual bias uncaptured by OO-EPC.
  - *Autonomous rewriting of `playbooks/*.md` prose or auto-setting `status: deprecated`:* Excluded under `AGENTS.md` dual-mode authority and Aiyer (2023) outcome-bias firewall; engine emits advisory tags only.
  - *Rewriting `skills/deep-analysis/wiki/log.md` historical entries or prior shipped plan `docs/plans/2026-11-26-1650-...-plan.md`:* Excluded because both are immutable historical records.
- **Deferred to Follow-Up Work:**
  - Asian-handicap directional tracking (`受让不败` / `让球方` with explicit AH line baseline / half-win settlement) and handicap-tier (`full_refund` / `half_refund` / `no_refund`) Bayesian slicing after overall sample size exceeds `200` prematch cards.
  - Optional read-only display of playbook health badges inside `deep-analysis` once `bayesian_tracker.jsonl` accumulates `>= 20` per-playbook post-migration observations.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Pure-stdlib `BayesianTrackerEngine` inside `sports-math` v1.3.0** (session-settled: user-approved — chosen over adding `scipy`/`pymc`/`expectation` dependencies or LLM arithmetic: keeps MCP startup instant, portable, and 100% stdlib like `ConformalEngine`). Implements regularized incomplete beta $I_x(a,b)$ via `math.lgamma` + Lentz continued fraction (~30 LOC, verified to $10^{-12}$) and 60-step bisection `beta_ppf` for exact 90% credible intervals and `p_beat_market`. Governs R1, R2.
- KTD2. **Heterogeneous market-baseline mixture betting e-process (`E_pos` / `E_neg`) + Page-CUSUM drift detector (`cusum_drift_e`)**. Both `E_pos` and `E_neg` use uniform `1/4` mixture weights over $\Lambda = (0.10, 0.20, 0.35, 0.50)$ after validating/clamping `p_{0,i}` into `[0.02, 0.98]`: `E_pos` uses factor $1 + \lambda (y_i - p_{0,i})/p_{0,i} \ge 1 - \lambda > 0$ testing $H_0^+: \mathbb{E}[y_i \mid \mathcal{F}_{i-1}] \le p_{0,i}$; non-resetting `E_neg` uses factor $1 - \lambda (y_i - p_{0,i})/(1 - p_{0,i}) \ge 1 - \lambda > 0$ testing $H_0^-: \mathbb{E}[y_i \mid \mathcal{F}_{i-1}] \ge p_{0,i}$. Paired with resetting Page-CUSUM $R_t^-(\lambda) = \max(1.0, R_{t-1}^-(\lambda)(1 - \lambda(y_t - p_{0,t})/(1 - p_{0,t})))$ (`cusum_drift_e = \frac{1}{4}\sum_{\lambda \in \Lambda} R_t^-(\lambda)`) so historical win streaks never mask recent regime drift. Governs R1, R4, R5.
- KTD3. **Market-anchored weak prior ($M_0 = 4.0$) and exponential forgetting ($\gamma = 0.95$)**. Anchors full-history prior at $\bar{p}_0$ ($\alpha_{\text{full}} = M_0\bar{p}_0 + \sum y_i$, $\beta_{\text{full}} = M_0(1-\bar{p}_0) + \sum(1-y_i)$) so `1/1` or `3/3` shrinks cleanly toward market odds, while discounted counts ($\gamma = 0.95$, effective window 20 matches, half-life ~13.5 matches) track recent performance relative to discounted baseline $\bar{p}_{0,\text{dec}}$. Governs R1, R5.
- KTD4. **Structural entity ID normalizer & pure-1X2 baseline mapper at `(match_id, entity_id)` grain**. Maps legacy `01-`..`11-` / `wiki/` / `skills/deep-analysis/wiki/` prefixes and `#anchor`/` §section` suffixes to canonical `playbooks/<slug>.md`, and accepts any structurally valid `playbooks/<slug>.md`, `features/<slug>.md`, `H<N>`, or `portfolio:<metric>` entity ID (preserving future promoted cards and `features/`-hosted `H7`). Maps OO-EPC probabilities strictly for pure 1X2 directions (`主胜 -> p_H`, `平 -> p_D`, `客胜 -> p_A`); explicitly skips `受让不败`, `让球方`, `仅降信心`, and non-1X2 text unless caller passes explicit `p_baseline` and binary `hit`. Governs R2, R3.
- KTD5. **Single canonical lifecycle owner in `post-review/references/01-论文与庄家复盘.md` §3 Step 4.6** (session-settled: user-directed — chosen over dual-track parallel rules with `5-match / 70%`: enforces H3 SSOT and H4 single positive path). All other files (`post-review/SKILL.md`, `02`, `03`, `04`, `wiki/index.md` §四, `regime-drift-cpa-eprocess.md:129`, `hewamalage-2023-wilkens-2026-tables.md:54`, `rolling-validation-anti-leakage.md:63,143,145`, `scoring-and-bias-firewall.md:142`, `giacomini-2006-choe-2023-tables.md:33`) point to Step 4.6 / `bayesian-updating-and-eprocess-tracker.md` instead of restating numeric thresholds. Governs R4, R6, R7.
- KTD6. **Unified strict validation helpers shared by `ConformalEngine` and `BayesianTrackerEngine`**. Extract `_is_truthy_flag(v)`, `_is_strict_finite_number(v)` (rejecting `bool` and `NaN`/`inf`), and required prematch `cutoff_time < kickoff_at` check into shared helpers in `server.py`, plus guard `ConformalEngine.predict_1x2` `alpha_next` adoption on `abs(alpha_target - stored_alpha_target) <= 1e-9`. Governs R2, R9.
- KTD7. **H1 External Benchmark & Literature Tradeoff Matrix**:

| Reference Project / Paper | Core Approach | Borrowed Here | Not Adopted & Why |
| :--- | :--- | :--- | :--- |
| `jakorostami/expectation` (GitHub) & Choe & Ramdas (2023, arXiv:2110.00115v6) | Anytime-valid e-processes & Ville sequential stopping | Mixture-of-martingales betting e-process (`E_pos`, `E_neg`) immune to daily peeking | Rust compiled binary dependency; pure Python stdlib runs `< 2ms` for `< 5k` rows |
| Grünwald, de Heide & Koolen (2024, JRSS-B, Safe Testing) | Growth-rate-optimal (GRO) e-values for composite nulls | Heterogeneous-odds betting factors $1 + \lambda(y_i - p_{0,i})/p_{0,i}$ & $E_{\text{neg}}$ dual | Heavy numerical optimization per step; fixed 4-point Kelly grid $\Lambda$ is closed-form and exact |
| `AVoss84/bayesProp` & `benovamurat/bayesian-ab-testing` (GitHub) | Lightweight Beta-Binomial posteriors & credible intervals | Conjugate Beta posterior with exact $I_x(a,b)$ credible intervals & $P(\theta > p_0)$ | Monte Carlo sampling; exact Lentz continued fraction is deterministic and zero-noise |
| Gulati et al. (e-Process-Authorized Non-Stationary Beta, `MG-05/...`) & Macrì et al. (2025) | Full-history vs. discounted Beta coupled with e-process drift detection | Dual full-history + discounted ($\gamma=0.95$) Beta with Page-CUSUM $R_t^-$ drift radar | Thompson Sampling action randomization (excluded per R8 full-information feedback) |

### High-Level Technical Design

```mermaid
flowchart LR
    C["data/{date}/cards/{id}.yaml\n(prematch frozen probs + wiki_hits)"] --> PR["post-review Step 3.6 & 4.6\n(M2 Settled Batch)"]
    M["data/{date}/meta.md\n(Score Provenance Gate)"] --> PR
    PR -->|"1. conformal_record_outcomes"| SM["sports-math MCP v1.3.0\n(pure stdlib)"]
    PR -->|"2. bayesian_record_outcomes\n3. bayesian_health_report(entity_metadata, as_of)"| SM
    SM <-->|"atomic JSONL"| CL["data/conformal_calibration.jsonl"]
    SM <-->|"atomic JSONL\ngrain: (match_id, entity_id)"| BL["data/bayesian_tracker.jsonl"]
    SM -->|"advisory_status + posteriors\n+ e_pos/e_neg/cusum_drift_e"| RPT["02 Report & 03 OKF Audit\n(Human/Causal Gate before Wiki edit)"]
```

```mermaid
stateDiagram-v2
    state "Draft Hypothesis (H1-H7)" as Draft {
        [*] --> COLLECTING
        COLLECTING --> STALE_REVIEW: "as_of >= stale_after while COLLECTING"
        STALE_REVIEW --> COLLECTING: "new OOS trigger"
        COLLECTING --> PROMOTE_RECOMMENDED: "n>=5 & P(beat)>=0.90 & E+>=5.0"
        PROMOTE_RECOMMENDED --> STRONG_EVIDENCE: "E+>=20.0 (Ville alpha=0.05)"
        COLLECTING --> DEPRECATE_RECOMMENDED: "n>=5 & P(below)>=0.85 & E->=5.0"
    }
    state "Stable Entities (playbooks/ features/ portfolio)" as Stable {
        [*] --> HEALTHY
        HEALTHY --> DRIFT_WATCH: "N_dec>=5 & (P_dec_below>=0.80 or D->=5.0)"
        DRIFT_WATCH --> DRIFT_ALERT: "N_dec>=8 & (P_dec_below>=0.90 or D->=8.0)"
        DRIFT_WATCH --> HEALTHY: "recent recovery"
        DRIFT_ALERT --> HEALTHY: "after Enrich not: & recovery"
    }
```

### Assumptions

- Existing `H1–H7` summary tallies in `wiki/index.md` §四 (`4胜/0负/4场`, etc.) remain documented as cold-start reference footnotes while per-match Bayesian e-process tracking starts cleanly from verifiable structured observations going forward (`R3`).
- `sports-math` MCP runs via Python 3.11+ stdlib (`~/.gemini/services/sports-math/server.py`); `pyyaml` remains an optional bootstrap-only lazy import (`pip install 'oo-epc-mcp[bootstrap]'`) never imported on the online MCP path.
- Existing `data/conformal_calibration.jsonl` rows (62 rows) lack a `cutoff_time` column from v1.2.0 bootstrap; `ConformalEngine.load_ledger` continues reading them seamlessly while all *new* `record_outcomes` calls enforce `cutoff_time < kickoff_at`.

### System-Wide Impact & Risks

- **Consumer Field Contract (`post-review` <-> `sports-math`):** `post-review` consumes exact keys `entity_id`, `entity_type`, `advisory_status`, `n_obs`, `hits`, `mean_p_baseline`, `posterior_mean`, `ci90`, `p_beat_market`, `p_below_market`, `e_pos`, `e_neg`, `anytime_p_pos`, `decayed_n_eff`, `decayed_posterior_mean`, `decayed_p_below_market`, `cusum_drift_e`. All keys are asserted in unit tests and mirrored verbatim in `01`/`02`/`03`.
- **Risk — Small-sample slow promotion on heavy favorites:** Expected and intentional (`AE1`). Heavy-favorite rules genuinely require more observations to prove excess over market odds; operators see exact `e_pos` and `p_beat_market` progress rather than a silent black box.
- **Risk — MCP hot-reload lag:** Just like v1.2.0, the live client session will not see v1.3.0 tools until `主人` restarts/refreshes the `sports-math` MCP server; stdio subprocess smoke tests prove end-to-end MCP protocol correctness prior to reload.
- **Risk — Existing `TestConformalEngine` fixtures missing `cutoff_time`:** `test_server.py:66-74` omits `cutoff_time`; `U1` updates `_make_records` to supply `cutoff_time = kickoff - 3h` and adds explicit negative tests for missing/invalid/non-prematch cutoffs.

---

## Implementation Units

### U1. Implement `BayesianTrackerEngine`, MCP Tools, and Conformal P2 Hardening in `sports-math` v1.3.0

- **Goal:** Add pure-stdlib Bayesian/e-process tracking (`bayesian_record_outcomes`, `bayesian_health_report`, CLI bootstrap/verify) and fix the 2 code-level conformal P2 clauses (`R9a–R9b`) in `sports-math`.
- **Requirements:** R1, R2, R3, R4, R5, R9; cites KTD1, KTD2, KTD3, KTD4, KTD6.
- **Dependencies:** None.
- **Files:**
  - `~/.gemini/services/sports-math/server.py` (modify)
  - `~/.gemini/services/sports-math/tests/test_server.py` (modify)
  - `~/.gemini/services/sports-math/pyproject.toml` (modify: version `1.2.0 -> 1.3.0`, keywords)
  - `~/.gemini/services/sports-math/README.md` (modify: document tools 6 & 7 and citations)
- **Approach:**
  1. Add shared validation helpers (`_is_truthy_flag`, `_is_strict_finite_number`) and fix `ConformalEngine`: enforce required parseable `cutoff_time < kickoff_at` in `record_outcomes`, reject truthy strings for `known_answer_replay`, reject `bool`/`NaN`/`inf` for `alpha_t`, and guard `predict_1x2` `alpha_next` inheritance on `abs(alpha_target - stored_alpha_target) <= 1e-9` (per KTD6, R9).
  2. Add pure-stdlib beta math helpers (`_betacf`, `regularized_incomplete_beta`, `beta_ppf`) using `math.lgamma` and Lentz continued fraction + bisection (per KTD1).
  3. Implement `BayesianTrackerEngine` with structural entity ID normalizer (legacy alias normalization + arbitrary `playbooks/<slug>.md`, `features/<slug>.md`, `H<N>`, `portfolio:<metric>`), pure-1X2 `p_baseline` mapper (`[0.02, 0.98]` clamping), atomic JSONL read/write at `(match_id, entity_id)` grain, full-history + discounted ($\gamma = 0.95$) Beta posteriors, heterogeneous betting e-processes (`e_pos`, `e_neg` with uniform 1/4 weights over $\Lambda$), Page-CUSUM drift detector (`cusum_drift_e`), advisory evaluator (covering `draft`, `stable`/`portfolio:*`, and optional `entity_metadata`/`as_of` `STALE_REVIEW` per `R4`, `R5`), and CLI `--bootstrap-bayesian-ledger` / `--verify-bayesian-ledger` (per KTD2–KTD4).
  4. Register `@mcp.tool() bayesian_record_outcomes` and `@mcp.tool() bayesian_health_report`, and bump server/package version to `1.3.0`.
- **Execution note:** Implement beta math and `BayesianTrackerEngine` test-first alongside `TestConformalEngine` P2 regression cases, and extend the stdio MCP subprocess smoke test to call both `bayesian_record_outcomes` and `bayesian_health_report`.
- **Patterns to follow:** Mirror `ConformalEngine` (`server.py:190-910`) for `resolve_ledger_path` (rejecting unanchored relative paths with `INVALID_LEDGER_PATH`, supporting `SPORTS_MATH_BAYESIAN_LEDGER` env fallback), `atomic_write_ledger`, deterministic `sort_key`, lazy `yaml.safe_load` in bootstrap, and `TestConformalEngine` in `test_server.py:57-252`.
- **Test scenarios:**
  - Beta math accuracy: verify `regularized_incomplete_beta` matches closed forms $I_x(1,b)=1-(1-x)^b$, $I_x(a,1)=x^a$, symmetry $I_{0.5}(a,a)=0.5$, and `beta_ppf(0.5, a, a) == 0.5` within $10^{-9}$.
  - Covers AE1: feed 5 wins at `p_baseline=0.75` for `H9` -> assert `e_pos < 2.0` and `advisory_status == "COLLECTING"`.
  - Covers AE2: feed 4 wins / 1 miss at `p_baseline=0.30` for `H8` -> assert `p_beat_market >= 0.90`, `e_pos >= 5.0`, `advisory_status == "PROMOTE_RECOMMENDED"`; extend to strong underdog streak -> assert `STRONG_EVIDENCE` when `e_pos >= 20.0`.
  - Draft deprecation & `STALE_REVIEW`: feed 6 misses at `p_baseline=0.55` for `H7` -> assert `e_neg >= 5.0`, `p_below_market >= 0.85`, `advisory_status == "DEPRECATE_RECOMMENDED"`; probe 0-obs `H1` with `entity_metadata={"H1": {"entity_type": "draft", "stale_after": "2026-11-26T00:00:00Z"}}`, `as_of="2026-11-26T10:00:00Z"` -> assert `STALE_REVIEW`.
  - Covers AE3 + pure decayed branch: (a) 20 wins then 10 misses at `p_baseline=0.50` for `playbooks/false-favorite-trap.md` -> assert `cusum_drift_e >= 8.0`, `decayed_p_below_market > 0.50`, `advisory_status == "DRIFT_ALERT"`; (b) 15 consecutive misses (no prior cushion) -> assert `decayed_p_below_market >= 0.90` and `DRIFT_ALERT`.
  - Entity normalization & idempotency: feed legacy path variants (`wiki/playbooks/07-false-favorite-trap.md#not`, `skills/deep-analysis/wiki/playbooks/false-favorite-trap.md`) + `features/odds-timeseries-dynamics.md` -> canonical `playbooks/false-favorite-trap.md` (second duplicate skipped `DUPLICATE_OBSERVATION`) and `features/` accepted; confirm `portfolio:1x2_primary` uses `HEALTHY/DRIFT_*`.
  - Covers AE4 (both engines): verify `known_answer_replay="true"`, missing/malformed `cutoff_time`, `cutoff_time >= kickoff_at`, `p_baseline=1.0`, `alpha_t=True`, and `alpha_t=float('nan')` are rejected cleanly without corrupting disk ledgers.
  - Non-default `alpha` isolation: verify `conformal_predict_1x2(..., alpha=0.10)` does not silently adopt an `alpha_target=0.20` row's `alpha_next`.
  - Integration (stdio MCP subprocess): invoke `bayesian_record_outcomes` and `bayesian_health_report` over real JSON-RPC stdio and assert all consumer keys exist and parse cleanly.
- **Verification:** `python -m unittest discover` passes 100% of existing + new tests; `server.py` defines both new `@mcp.tool()` functions and `version="1.3.0"`.

### U2. Bootstrap & Verify `data/bayesian_tracker.jsonl` Ledger

- **Goal:** Generate and verify the canonical causal Bayesian ledger from frozen historical repository cards without fabricating legacy baselines.
- **Requirements:** R2, R3, R10; cites KTD4.
- **Dependencies:** U1.
- **Files:**
  - `data/bayesian_tracker.jsonl` (create via `server.py --bootstrap-bayesian-ledger`)
- **Approach:**
  1. Run `~/.gemini/services/sports-math/server.py --bootstrap-bayesian-ledger --repo-root . --output data/bayesian_tracker.jsonl` twice consecutively.
  2. Assert both runs produce identical row counts and identical SHA-256 digests via `--verify-bayesian-ledger`.
  3. Run a read-only probe via `bayesian_health_report` confirming `portfolio:1x2_primary` (`>= 60` rows) plus normalized pure-1X2 `playbooks/<slug>.md` rows from tagged cards, zero `仅降信心`/`受让不败`/`让球方` rows, and zero fabricated `H1–H7` rows.
- **Execution note:** Treat the generated file as a deterministic data artifact; never hand-edit rows or write ad-hoc scripts.
- **Patterns to follow:** Mirror `data/conformal_calibration.jsonl` double-run idempotent bootstrap from the prior conformal rollout.
- **Test scenarios:**
  - Covers AE5: double-run bootstrap produces identical `BAYES_LEDGER_OK <N> sha256=<hash>` on both runs, zero duplicate `(match_id, entity_id)` keys, strictly sorted chronology, and all `p_baseline` strictly within `[0.02, 0.98]`.
- **Verification:** `data/bayesian_tracker.jsonl` exists on disk, passes `--verify-bayesian-ledger` identically across two consecutive runs, and contains zero fabricated `H1–H7` or unmapped non-1X2 records.

### U3. Replace Legacy `5-Match / 70%` Rule and Wire Bayesian Engine into `post-review` & Schema Doc

- **Goal:** Directly replace all legacy `5-match / 70%` / `10-match` hard thresholds in `post-review` with the Bayesian + e-process lifecycle, wire `bayesian_record_outcomes` & `bayesian_health_report` calls, and land the P2 `decision.conformal.tier` nullability fix.
- **Requirements:** R4, R5, R6, R8, R9, R10; cites KTD5, KTD6.
- **Dependencies:** U1, U2.
- **Files:**
  - `skills/post-review/SKILL.md` (modify: lines 18, 51)
  - `skills/post-review/references/01-论文与庄家复盘.md` (modify: lines 6, 30, 40, 74, 96, 131–137)
  - `skills/post-review/references/02-报告与记忆.md` (modify: lines 68–69)
  - `skills/post-review/references/03-巡检与Evo环境.md` (modify: lines 16, 18, 21)
  - `skills/post-review/references/04-累计战绩与复盘总表.md` (modify: line 77)
  - `skills/deep-analysis/references/03-裁决与交接.md` (modify: line 92 only — P2 conformal tier nullability)
- **Approach:**
  1. In `01-论文与庄家复盘.md` (sole canonical lifecycle owner per KTD5): add Bayesian/e-process row in §1 trigger matrix; add step 3.6 item 5 calling `bayesian_record_outcomes` (single batch per review day with `ledger_path="{当前项目绝对路径}/data/bayesian_tracker.jsonl"`) for `portfolio:1x2_primary` and pure-1X2 `wiki_hits[]` (`主胜`/`平`/`客胜`, passing explicit `p_baseline` and pre-match `cutoff_time < kickoff_at`, skipping `仅降信心`/`受让不败`/`让球方`); in Step 4.6, record verified ex-ante `H1–H7` prematch triggers (`cutoff_time < kickoff_at`) with explicit 1X2 `p_baseline` and call `bayesian_health_report` passing `entity_metadata` (`stale_after` from `wiki/index.md` §四) and `as_of`, replacing step 1.5 (`L40`), step 4b (`L96`), and step 4.6 (`L131–137`) fixed `5-match / 70%` / `10-match` rules with the exact Bayesian + e-process lifecycle while preserving human/causal audit gating before any playbook edit.
  2. In `post-review/SKILL.md` (`L18, L51`), `03-巡检与Evo环境.md` (`L16, L18, L21`), and `04-累计战绩与复盘总表.md` (`L77`): remove every legacy `5场 / 70%` copy and point to `01-论文与庄家复盘.md` §3 Step 4.6 (`bayesian_health_report` + OKF lifecycle); clarify in `03` §8.5.1 item 1 that `Noise` blocks knee-jerk rule rewriting but settled prematch misses still enter the unbiased Bayesian tracker.
  3. In `02-报告与记忆.md` (`L68–69`): update the `🔎 待验证回检` line to report `bayesian_health_report` metrics (`后验均值 / P(>市场) / E+ / E- / 状态`) and add a compact `🛡️ 战法漂移体检` bullet (`HEALTHY / DRIFT_WATCH / DRIFT_ALERT`) without altering the top 7-column table or adding a second table.
  4. In `skills/deep-analysis/references/03-裁决与交接.md:92`: update `tier` schema comment to include `| null` (`insufficient_calibration` case, per R9).
- **Patterns to follow:** Follow the exact concise single-sentence MCP call style already used for `conformal_record_outcomes` in `01-论文与庄家复盘.md:74`.
- **Test scenarios:**
  - Test expectation: none (instructional Markdown files) — verified via falsifiable grep gates (`G3`, `G4`), byte-size caps (`< 46,080 B`), `git diff --check`, and H2 zero-leakage scan (`G6`).
- **Verification:** All 5 target `post-review` files pass `G3` (`LEGACY=0`); `SKILL.md` and `references/01–03` reference canonical Bayesian tools/states (`NEW>=6`); `03-裁决与交接.md:92` explicitly documents `| null`; `skills/deep-analysis/SKILL.md` and `skills/recommendation/SKILL.md` show zero diff.

### U4. Author OKF v0.3 Evaluation Knowledge Card & Update Wiki Indices

- **Goal:** Document the market-anchored Beta updating, mixture betting e-process, and Page-CUSUM drift detection boundaries in OKF v0.3, update legacy local-policy notes across `wiki/evaluation/`, and refresh `wiki/index.md` §四/§五 + `wiki/log.md`.
- **Requirements:** R4, R7, R10; cites KTD1, KTD2, KTD3, KTD5.
- **Dependencies:** U3.
- **Files:**
  - `skills/deep-analysis/wiki/evaluation/bayesian-updating-and-eprocess-tracker.md` (create)
  - `skills/deep-analysis/wiki/evaluation/index.md` (modify: add entry under `## 评估与校准方法`)
  - `skills/deep-analysis/wiki/evaluation/regime-drift-cpa-eprocess.md` (modify: line 129 local-policy paragraph only)
  - `skills/deep-analysis/wiki/evaluation/hewamalage-2023-wilkens-2026-tables.md` (modify: line 54 local-policy callout only)
  - `skills/deep-analysis/wiki/evaluation/rolling-validation-anti-leakage.md` (modify: lines 63, 143, 145 local-policy notes only)
  - `skills/deep-analysis/wiki/evaluation/scoring-and-bias-firewall.md` (modify: line 142 local-policy note only)
  - `skills/deep-analysis/wiki/evaluation/giacomini-2006-choe-2023-tables.md` (modify: line 33 local-policy note only)
  - `skills/deep-analysis/wiki/index.md` (modify: §四 lines 60–70 remove `(4/5)`/`(3/5)`/`(1/5)` hard-gate labels and mark historical tallies as cold-start baselines; §五 add link to new evaluation card; keep §一–§三 untouched)
  - `skills/deep-analysis/wiki/log.md` (modify: prepend one dated changelog entry)
- **Approach:**
  1. Create `bayesian-updating-and-eprocess-tracker.md` mirroring `conformal-prediction-and-venn-abers.md` OKF v0.3 structure (`type: Concept`, `status: stable`, `generated`, `sources` citing `choe_2023_eprocess`, `grunwald_2024_safe_testing`, `macri_2025_dynamic`, structured `not:` anti-patterns forbidding Thompson Sampling randomization, Double Counting, survivorship-biased Noise omission, and autonomous playbook rewriting; omit `verified[]` for unverified external metadata, and include an honest disclosure banner).
  2. Update only the `【本地策略】` paragraphs in the 5 existing `wiki/evaluation/` docs listed above to point to the new Bayesian + e-process lifecycle (touching zero academic quotes, formulas, or empirical tables).
  3. Update `wiki/index.md` §四 (`H1–H7`) to replace `4/5` hard-gate counters with honest cold-start notes (`历史冷启动基线：X胜/Y负/Z场；后续逐场入 bayesian_tracker.jsonl`) while keeping all existing `stale_after` dates and mechanism text intact, and add the new evaluation card link in §五 and `wiki/evaluation/index.md`.
  4. Prepend one concise entry to `wiki/log.md`.
- **Patterns to follow:** Mirror `skills/deep-analysis/wiki/evaluation/conformal-prediction-and-venn-abers.md` frontmatter, `not:` array, and honest disclosure banner.
- **Test scenarios:**
  - Test expectation: none (OKF knowledge bundle) — verified via official `validate.py "skills/deep-analysis/wiki" --strict` (`0 errors, 0 warnings`), H2 anti-leakage check, and byte-size cap (`< 46,080 B` excluding append-only `wiki/log.md`).
- **Verification:** `validate.py --strict` reports `45 files checked: 0 errors, 0 warnings`; `nineteen-papers-execution-matrix.md` and all 11 `playbooks/*.md` remain completely untouched.

### U5. Incremental Graphify Knowledge Graph Sync & Verification

- **Goal:** Losslessly sync all newly added and modified Markdown files into `graphify-out/graph.json`, `GRAPH_REPORT.md`, and `graph.html` using Graphify's official incremental pipeline.
- **Requirements:** R7.
- **Dependencies:** U3, U4.
- **Files:**
  - `graphify-out/graph.json` (modify via official incremental merge)
  - `graphify-out/GRAPH_REPORT.md` (modify)
  - `graphify-out/graph.html` (modify)
  - `graphify-out/manifest.json` (modify)
- **Approach:**
  1. Run official Graphify incremental detection via `C:\Users\home\.local\uv-tools\graphifyy\Scripts\python.exe` (piping stdin rather than `python -c` to honor Gate 3) to list changed/new `.md` files and baseline per-file node counts.
  2. Dispatch parallel host-model semantic extraction subagents writing `.graphify_chunk_*.json` (meeting or exceeding prior per-file node counts), verify `B3.5_UNREAD=0` and `B3.5_PARTIAL=0`, run `build_merge` passing returned `G` directly to `cluster(G)` and `to_json(G, communities, "graphify-out/graph.json", force=False)` (never reconstructing `G` via `build_from_json` before `to_json`), save manifest, export `graph.html`, and delete temporary `.graphify_*` sidecars.
  3. Confirm post-merge `detect_incremental` reports `new_total=0 deleted=0` and `graphify query "bayesian_record_outcomes e_pos cusum_drift_e" --budget 600` hits the new evaluation card and `post-review` docs.
- **Patterns to follow:** Follow the exact incremental merge procedure validated in the prior conformal rollout (`to_json(..., force=False) == True`).
- **Test scenarios:**
  - Test expectation: none (graph artifact) — verified via `G7` (`TO_JSON_WROTE=True`, `HEALTH: OK`, `new_total=0 deleted=0`, and live `graphify query` hit count `> 0`).
- **Verification:** Graph builds without shrink-guard violations, clean manifest, zero leftover `.graphify_*` sidecars, and query retrieves the new Bayesian nodes.

### U6. Final Cross-Repo Code/Diff Audit & Delivery Readiness Check

- **Goal:** Perform one read-only adversarial code/diff review across both repositories (`sports-math` + main repo) verifying R1–R10, G1–G7, consumer field parity, and protected-file integrity before handing results to `主人`.
- **Requirements:** R1–R10.
- **Dependencies:** U1, U2, U3, U4, U5.
- **Files:** Read-only audit across all modified/created files in both repositories.
- **Approach:**
  1. Run one read-only review pass verifying schema alignment between `sports-math` return dicts (`entity_id`, `entity_type`, `advisory_status`, `p_beat_market`, `p_below_market`, `e_pos`, `e_neg`, `cusum_drift_e`, `decayed_p_below_market`) and `post-review` references (`01`, `02`, `03`), plus full `G1–G7` gate execution.
  2. If any P0/P1 defect surfaces, fix minimally and re-run only the affected gate(s); otherwise stop without touching Git commit/push and report exact observed gate outputs plus the two user follow-ups (reload `sports-math` MCP v1.3.0; optional `提交git`).
- **Test scenarios:**
  - Test expectation: none (final verification gate pass) — executes all `G1–G7` gates verbatim.
- **Verification:** Zero P0/P1 defects; all `G1–G7` outputs verbatim and green; working trees left clean of temp files with zero unauthorized Git commits.

---

## Verification Contract

Every gate below was pre-measured against the unchanged repository (zero vacuous gates; zero `python -c`; zero temporary script files).

| Gate | Target Unit | Exact Verification Command (PowerShell) | Measured Pre-Change Baseline | Required Post-Change Output |
| :--- | :---: | :--- | :--- | :--- |
| **G1** | U1 | `python -m unittest discover -s "$env:USERPROFILE\.gemini\services\sports-math\tests" -v`; `(Select-String -Path "$env:USERPROFILE\.gemini\services\sports-math\server.py" -Pattern "def bayesian_record_outcomes|def bayesian_health_report").Count` | 11 tests OK; `BAYES_DEFS=0` | All `>= 20` tests OK (0 failures/errors, incl. stdio MCP smoke); `BAYES_DEFS=2`; `version="1.3.0"` |
| **G2** | U2 | `$r1 = python "$env:USERPROFILE\.gemini\services\sports-math\server.py" --bootstrap-bayesian-ledger --repo-root . --output data/bayesian_tracker.jsonl; $r2 = python "$env:USERPROFILE\.gemini\services\sports-math\server.py" --bootstrap-bayesian-ledger --repo-root . --output data/bayesian_tracker.jsonl; $v = python "$env:USERPROFILE\.gemini\services\sports-math\server.py" --verify-bayesian-ledger data/bayesian_tracker.jsonl --min-rows 50; "R1=$r1 | R2=$r2 | IDEMPOTENT=$($r1 -eq $r2) | VERIFY=$v"` | `BAYES_LEDGER_EXISTS=False` | `IDEMPOTENT=True` and `VERIFY=BAYES_LEDGER_OK <N> sha256=<16hex>` with `N >= 60` |
| **G3** | U3 | `$leg = (Select-String -Path 'skills/post-review/SKILL.md','skills/post-review/references/01-论文与庄家复盘.md','skills/post-review/references/02-报告与记忆.md','skills/post-review/references/03-巡检与Evo环境.md','skills/post-review/references/04-累计战绩与复盘总表.md' -Pattern '满\s*5\s*场|≥\s*5\s*场|>= ?5\s*场|\\ge\s*5\$?\s*场|延至\s*10\s*场|5场／70%|\{n\}/5|\{n\}/10|5 场状态机|待验证 5 场|5 场/21 天').Count; $new = (Select-String -Path 'skills/post-review/SKILL.md','skills/post-review/references/01-论文与庄家复盘.md','skills/post-review/references/02-报告与记忆.md','skills/post-review/references/03-巡检与Evo环境.md' -Pattern 'bayesian_record_outcomes|bayesian_health_report|PROMOTE_RECOMMENDED|DRIFT_ALERT').Count; "LEGACY=$leg NEW=$new"` | `LEGACY=11`; `NEW=0` | `LEGACY=0` and `NEW>=6` |
| **G4** | U3 | `(Select-String -Path "skills/deep-analysis/references/03-裁决与交接.md" -Pattern "HIGH_ENTROPY_NO_PARLAY \| null").Count` and byte-size check on all modified/created files (excl. `wiki/log.md`) | `CONFORMAL_TIER_NULL=0` | `CONFORMAL_TIER_NULL=1`; every touched file (excl. `wiki/log.md`) strictly `< 46,080 B` |
| **G5** | U4 | `python "$env:USERPROFILE\.gemini\config\plugins\okf\skills\okf-generate\scripts\validate.py" "skills/deep-analysis/wiki" --strict` | 44 files conformant (`WIKI_EVAL_BAYES_EXISTS=False`) | `45 files checked: 0 errors, 0 warnings` (`The bundle is conformant.`) |
| **G6** | U3–U4 | `git diff --check`; H2 diff scan (`git diff -U0 -- skills/ | Select-String -Pattern "^\+.*\b3\d{6}\b"`); protected-file diff check (`git diff --name-only -- AGENTS.md skills/deep-analysis/SKILL.md skills/recommendation/SKILL.md skills/deep-analysis/wiki/playbooks/ skills/deep-analysis/wiki/evaluation/nineteen-papers-execution-matrix.md data/2026-*/`) | Clean baseline | `git diff --check` exit 0; `0` 7-digit ID additions in `skills/`; protected-file diff completely empty |
| **G7** | U5 | Graphify post-merge `detect_incremental` + `& "C:\Users\home\.local\uv-bin\graphify.exe" query "bayesian_record_outcomes e_pos cusum_drift_e" --budget 600` | New files not yet in graph | `TO_JSON_WROTE=True`, `new_total=0 deleted=0`, and `graphify query` hits `bayesian-updating-and-eprocess-tracker.md` + `post-review` nodes |

**Consumer Field Parity Checklist (must hold between `sports-math/server.py` and `post-review` docs):**
- `bayesian_record_outcomes` input fields: `match_id`, `sales_date`, `kickoff_at`, `cutoff_time`, `entity_id`, `entity_type`, `direction`, `p_baseline`, `hit`, `source_card`, `known_answer_replay`.
- `bayesian_health_report` inputs: optional `entity_id`, `entity_type`, `entity_metadata` (`stale_after`), `as_of`, `ledger_path`.
- `bayesian_health_report` output fields: `entity_id`, `entity_type`, `n_obs`, `hits`, `mean_p_baseline`, `posterior_mean`, `ci90`, `p_beat_market`, `p_below_market`, `e_pos`, `e_neg`, `anytime_p_pos`, `decayed_n_eff`, `decayed_posterior_mean`, `decayed_p_below_market`, `cusum_drift_e`, `advisory_status`.

---

## Definition of Done

- All 6 implementation units (`U1–U6`) completed in dependency order.
- All 7 verification gates (`G1–G7`) pass with verbatim observed outputs matching expected criteria.
- Zero abandoned scratch scripts, zero `.graphify_*` leftovers, zero temp files in either repository.
- Protected files (`AGENTS.md`, `skills/deep-analysis/SKILL.md`, `skills/recommendation/SKILL.md`, 11 `playbooks/*.md`, `nineteen-papers-execution-matrix.md`, `data/2026-*/*.db|cards/*.yaml`) untouched.
- Zero unauthorized `git commit` or `git push` executed in either repository.
- Final handoff reminds `主人` to reload `sports-math` MCP (`v1.3.0`) and asks for explicit `提交git` approval when ready.
