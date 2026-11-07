---
title: Deep Analysis Wiki Open Knowledge Format (OKF v0.2) Conformance - Plan
type: refactor
date: 2026-11-07
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Deep Analysis Wiki Open Knowledge Format (OKF v0.2) Conformance - Plan

## Goal Capsule

- **Objective:** Standard Open Knowledge Format (OKF v0.2) consumers, conformance validators, and bundle visualizers parse `skills/deep-analysis/wiki/` as a 100% conformant OKF v0.2 bundle—deriving `human-reviewed` trust tiers, resolving structured paper provenance, and traversing cross-document Markdown links—without breaking `deep-analysis`, `recommendation`, or `post-review` runtime contracts.
- **Means:** Upgrade the 38 Markdown files inside `skills/deep-analysis/wiki/` to OKF v0.2 schemas in-place and lock conformance in `skills/match-scraper/tests/test_downstream_contract.py` (KTD1).
- **Authority hierarchy:** Product Contract `R*` rules govern bundle behavior and downstream skill compatibility; Planning Contract `KTD*` entries govern schema shapes and test predicates; Implementation Units `U*` execute within those bounds.
- **Execution profile:** Hybrid knowledge-base refactoring and Python contract test enforcement (`execution: code`).
- **Stop conditions:** Stop if any edit alters the 8-row micro-feature routing table count in `skills/deep-analysis/wiki/index.md` (`table: "index.md#三"`, `rows: 8`), introduces team names or match IDs into `skills/` (`AGENTS.md` H2), exceeds router line caps in `skills/match-scraper/tests/test_downstream_contract.py`, or requires installing Google Cloud / BigQuery / ADK packages.
- **Completion owner:** `ce-work` (or inline execution authorized by the user) finishes all units and runs the verification suite; git commit waits for an explicit `提交git` instruction from the user.

---

## Product Contract

### Summary

Upgrade `skills/deep-analysis/wiki/` from its mixed Obsidian/custom frontmatter draft into a strictly conformant Google Open Knowledge Format (OKF v0.2) bundle, clean up residual `[[wikilink]]` syntax in `skills/deep-analysis/references/`, and enforce OKF v0.2 structural invariants inside `skills/match-scraper/tests/test_downstream_contract.py`.

### Problem Frame

`skills/deep-analysis/wiki/` was created during the `MEMORY.md` and `docs/` retirement pass using a hybrid of Obsidian `[[wikilinks]]`, scalar `verified: 2026-11-07` dates, plain-string `sources` lists, Concept-style frontmatter on `index.md`, and bracketed headings on `log.md`. When evaluated against the upstream `GoogleCloudPlatform/open-knowledge-format` v0.2 specification (`SPEC.md` §2–§12) and its reference parser (`src/reference_agent/bundle/document.py`, `src/reference_agent/viewer/generator.py`), six incompatibilities surface:

1. `index.md` carries `type: Index`, causing OKF parsers to misclassify the bundle index as a concept node instead of recognizing `okf_version: "0.2"` (`SPEC.md` §8, §12).
2. `log.md` uses `## [2026-11-07] <op> | <title>` instead of pure ISO 8601 `## YYYY-MM-DD` date headings (`SPEC.md` §9).
3. All 15 concept and playbook files use scalar `verified: 2026-11-07` and `status: stable`, which `normalize_verified()` drops to `[]`, degrading every document's derived trust tier from `human-reviewed` to `unverified` (`SPEC.md` §4, §5.3, §7).
4. All 15 concept and playbook files list `sources` as bare path strings rather than `{id, resource, title}` dictionaries, which the OKF viewer filters out via `[s for s in sources if isinstance(s, dict)]` (`SPEC.md` §5.1).
5. All 97 cross-references in `wiki/` (and 11 in `skills/deep-analysis/references/`) use Obsidian `[[...]]` syntax instead of standard Markdown links `[Title](relative/path.md)`, resulting in zero resolved graph edges and zero "Cited by" backlinks (`SPEC.md` §6).
6. All 21 Markdown files in `skills/deep-analysis/wiki/raw/papers/` lack YAML frontmatter, failing the bundle-wide rule that every non-reserved `.md` file in an OKF bundle must carry YAML frontmatter with a non-empty `type` (`SPEC.md` §2, §4, §11.1).

### Key Decisions

- **Adopt OKF v0.2 specification in-place without upstream GCP/BigQuery runtime dependencies** (`session-settled: user-approved` — chosen over installing `reference-agent` Python CLI: upstream CLI hardcodes BigQuery (`_SOURCES = ("bq",)`), whereas our knowledge base is authored and consumed locally by Hermes agents). Governs R1, R2, R3, R4, R5, R6.
- **Equip all 21 Markdown files under `wiki/raw/papers/` with minimal OKF v0.2 `Reference` frontmatter** (`session-settled: user-approved` — chosen over excluding `raw/papers/` from the bundle: gives 100% bundle-wide §11.1 compliance and allows `sources[].resource` links from concepts and playbooks to resolve to valid OKF documents). Governs R4.

### Requirements

**Bundle Entrypoints (`index.md` & `log.md`)**
- R1. `skills/deep-analysis/wiki/index.md` carries only `okf_version: "0.2"` in its YAML frontmatter (`SPEC.md` §8, §12) while preserving its five logical sections, the exact 8-row micro-feature routing table (`§三`), and the 18-row active hypothesis pool (`§四`).
- R2. `skills/deep-analysis/wiki/log.md` contains no YAML frontmatter and groups all entries in reverse chronological order under pure ISO 8601 `## YYYY-MM-DD` second-level headings (`SPEC.md` §9).

**Concept, Playbook, and Raw Paper Schemas**
- R3. All 4 files in `skills/deep-analysis/wiki/concepts/` and all 11 files in `skills/deep-analysis/wiki/playbooks/` conform to OKF v0.2 (`SPEC.md` §4, §5, §7): `type` (`Concept` or `Playbook`), `title`, `description`, `tags` (list of strings), `status: published`, `generated` (`{by, at}`), `verified` (`{by: "human:i0ivi0i", at: "2026-11-07T00:00:00Z", method: "actuarial-audit"}`), `sources` (list of `{id, resource, title}` dicts pointing to `../raw/papers/*.md`), and domain extension key `not:` (`SPEC.md` §4.1).
- R4. All 21 `.md` files in `skills/deep-analysis/wiki/raw/papers/` (19 `.calibrated.md` papers plus `README.md` and `核对记录.md`) begin with valid YAML frontmatter containing `type: Reference`, `title`, `status: published`, and `verified` object metadata so every non-reserved `.md` file in the bundle satisfies `SPEC.md` §11.1.

**Cross-References and Downstream Contract Compatibility**
- R5. All cross-document links across `skills/deep-analysis/wiki/` and `skills/deep-analysis/references/` use standard relative Markdown links `[Label](relative/path.md)` that resolve to existing files on disk (`SPEC.md` §6), with zero `[[wikilink]]` tokens remaining and `related:` frontmatter string lists removed in favor of body Markdown links.
- R6. `skills/match-scraper/tests/test_downstream_contract.py` enforces OKF v0.2 conformance across the entire `skills/deep-analysis/wiki/` tree using Python stdlib only, verifying frontmatter delimiters, `index.md` / `log.md` reserved shapes, `verified` / `sources` object schemas, derived `human-reviewed` trust tier, and zero broken relative `.md` links.

### Scope Boundaries

**Out of scope (non-goals)**
- Installing `google-adk`, `google-cloud-bigquery`, `google-genai`, or the `reference-agent` package from `GoogleCloudPlatform/open-knowledge-format`.
- Changing the four production station workflows (`match-scraper`, `deep-analysis`, `recommendation`, `post-review`) or their `wiki_scan` / `wiki_hits` handoff fields.

**Deferred to Follow-Up Work**
- Generating a standalone `skills/deep-analysis/wiki/viz.html` interactive Cytoscape bundle viewer file (kept out of git unless explicitly requested later).
- Deciding whether to retire or sync the host-level skill `C:/Users/home/AppData/Local/hermes/skills/pansuan-workflow/`.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Enforce OKF v0.2 conformance via a stdlib-only parser in `test_downstream_contract.py`** (`session-settled: user-approved` — chosen over installing `pyyaml` or `reference-agent`: the repo's system Python `3.14.9` runs `unittest` with zero third-party YAML dependency, as proven when `import yaml` raised `ModuleNotFoundError`). Governs R3, R4, R6.
- KTD2. **Use batch Python file transformations via `execute_code` / `terminal` instead of large parallel `patch` calls** (`session-settled: user-directed` — chosen over >3 parallel `patch` calls: prevents generating a >80KB `tool_calls` message that triggers upstream `HTTP 400` on `api.kedaya.ai`).
- KTD3. **Preserve `SKILL_MDS` paper exclusion for legacy-token scanning while adding a dedicated `WIKI_BUNDLE_MDS` scan for OKF v0.2 validation**: `raw/papers/*.calibrated.md` contain academic prose that should not be scanned for skill router caps, but must be scanned by the new `test_wiki_okf_v02_conformance` method in `skills/match-scraper/tests/test_downstream_contract.py`. Governs R4, R6.

### High-Level Technical Design

*Directional design sketch — illustrates bundle topology and validation flow without prescribing copy-paste implementation code.*

```mermaid
flowchart TB
  subgraph Bundle["skills/deep-analysis/wiki/ (OKF v0.2 Bundle)"]
    IDX["index.md\n(okf_version: '0.2' only)"]
    LOG["log.md\n(No frontmatter, ## YYYY-MM-DD)"]
    CON["concepts/01..04.md\n(type: Concept, status: published)"]
    PLB["playbooks/01..11.md\n(type: Playbook, status: published)"]
    RAW["raw/papers/*.md (21 files)\n(type: Reference, status: published)"]
  end

  IDX -->|"[Title](concepts/0X.md)"| CON
  IDX -->|"[Title](playbooks/0X.md)"| PLB
  CON -->|"[Title](../playbooks/0X.md)"| PLB
  PLB -->|"[Title](../concepts/0X.md)"| CON
  CON -->|"sources[].resource"| RAW
  PLB -->|"sources[].resource"| RAW

  subgraph Gate["skills/match-scraper/tests/test_downstream_contract.py"]
    TEST["test_wiki_okf_v02_conformance()\n1. Reserved files (index.md, log.md)\n2. Frontmatter schema & status enum\n3. verified.by -> human-reviewed tier\n4. sources[] dict resource existence\n5. Markdown .md link resolution & 0 [[wikilinks]]"]
  end

  Bundle --> TEST
```

### Target Frontmatter Contract (`concepts/*` & `playbooks/*`)

```yaml
---
type: Concept # or Playbook
title: <existing title>
description: <existing description>
tags:
  - <domain-tag-1>
  - <domain-tag-2>
status: published
generated:
  by: agent:hermes/deep-analysis
  at: "2026-11-07T00:00:00Z"
verified:
  by: human:i0ivi0i
  at: "2026-11-07T00:00:00Z"
  method: actuarial-audit
sources:
  - id: <short_paper_id>
    resource: ../raw/papers/<filename>.calibrated.md
    title: <paper citation title>
not: <existing falsifier guard>
---
```

### Target Frontmatter Contract (`raw/papers/*.md`)

```yaml
---
type: Reference
title: <paper or index title>
status: published
verified:
  by: human:i0ivi0i
  at: "2026-11-07T00:00:00Z"
  method: page-by-page-ocr-calibration
---
```

### Sequencing and Operational Constraints

1. **U1** updates `index.md`, `log.md`, and `skills/deep-analysis/references/01..03.md` first so entrypoint headers and reference links are clean.
2. **U2** upgrades the 4 `concepts/*.md` and 11 `playbooks/*.md` files (frontmatter schemas + replacing `[[...]]` with standard `[Title](relative.md)` links).
3. **U3** prepends minimal `type: Reference` frontmatter to the 21 `raw/papers/*.md` files without altering a single line of their calibrated paper bodies.
4. **U4** adds `test_wiki_okf_v02_conformance` to `skills/match-scraper/tests/test_downstream_contract.py` and runs the full test suite.
5. **Patch budget constraint (KTD2):** Any direct `patch` tool call is capped at `<= 3` files per turn and `<= 30` lines of `old_string`; multi-file frontmatter/link updates use deterministic Python file I/O.

---

## Implementation Units

### U1. Upgrade `wiki/index.md`, `wiki/log.md`, and `references/` Cross-Links

- **Goal:** Bring `wiki/index.md` and `wiki/log.md` into strict compliance with OKF v0.2 §8, §9, and §12, and convert all `[[wikilink]]` tokens in `index.md` and `skills/deep-analysis/references/01..03.md` to standard relative Markdown links.
- **Requirements:** R1, R2, R5 (per KTD2).
- **Dependencies:** None.
- **Files:**
  - Modify: `skills/deep-analysis/wiki/index.md`
  - Modify: `skills/deep-analysis/wiki/log.md`
  - Modify: `skills/deep-analysis/references/01-看数与物理基准.md`
  - Modify: `skills/deep-analysis/references/02-三盘定价.md`
  - Modify: `skills/deep-analysis/references/03-裁决与交接.md`
- **Approach:**
  - Replace lines 1–7 of `skills/deep-analysis/wiki/index.md` with `---\nokf_version: "0.2"\n---`.
  - Convert all 25 `[[concepts/...]]` and `[[playbooks/...]]` tokens in `skills/deep-analysis/wiki/index.md` to `[0X-...](concepts/0X-....md)` and `[0X-...](playbooks/0X-....md)`, and convert paper code mentions in `§五` to `[2004_Levitt_NBER_w9422](raw/papers/2004_Levitt_NBER_w9422.calibrated.md)` links while keeping the 8-row `§三` routing table and 18-row `§四` hypothesis table intact.
  - Rewrite `skills/deep-analysis/wiki/log.md` so the two `## [2026-11-07] ...` headings are consolidated under a single `## 2026-11-07` heading (plus the new OKF v0.2 upgrade entry) with bold bullet prefixes (`- **Creation & Compilation**: ...`, `- **Routing Hardening**: ...`, `- **OKF v0.2 Conformance**: ...`).
  - Convert the 11 residual `[[../wiki/playbooks/...]]` tokens in `skills/deep-analysis/references/01-看数与物理基准.md` and `skills/deep-analysis/references/03-裁决与交接.md` into standard Markdown links `[0X-...](../wiki/playbooks/0X-....md)`.
- **Test Scenarios:**
  - **Happy path:** `index.md` frontmatter contains only `okf_version: "0.2"`, `log.md` has only `## YYYY-MM-DD` H2 headings, and all Markdown links in `index.md` and `references/01..03.md` resolve to existing `.md` files.
  - **Edge case (routing table preservation):** `index.md` §三 still has exactly 8 data rows so `recommendation/SKILL.md` (`rows: 8`) does not block downstream cards.
- **Verification:**
  - Baseline (measured before U1): `G1_index_okf_only: False`, `G2_log_h2s all_iso: False`, `wikilinks in index.md = 25`, `wikilinks in references/ = 11`.
  - Target after U1: `G1_index_okf_only: True`, `G2_log_h2s all_iso: True`, `wikilinks in index.md = 0`, `wikilinks in references/ = 0`.

### U2. Upgrade 4 `concepts/*.md` and 11 `playbooks/*.md` to OKF v0.2 Schema and Links

- **Goal:** Transform all 15 concept and playbook documents to use OKF v0.2 structured provenance (`generated`, `verified`, `sources` dicts, `status: published`, `tags`) and standard Markdown cross-links.
- **Requirements:** R3, R5 (per KTD1, KTD2).
- **Dependencies:** U1.
- **Files:**
  - Modify: `skills/deep-analysis/wiki/concepts/01-de-vigging-and-oo-epc.md`
  - Modify: `skills/deep-analysis/wiki/concepts/02-odds-timeseries-dynamics.md`
  - Modify: `skills/deep-analysis/wiki/concepts/03-asian-handicap-and-euro-mapping.md`
  - Modify: `skills/deep-analysis/wiki/concepts/04-handicap-tier-taxonomy.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/01-head-fake.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/02-reverse-inducement.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/03-price-over-handicap.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/04-tiered-defense-mismatch.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/05-draw-compression-lock.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/06-ou-handicap-divergence.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/07-false-favorite-trap.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/08-late-whipsaw-wash.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/09-crushing-vig-suppression.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/10-multi-book-consensus-collapse.md`
  - Modify: `skills/deep-analysis/wiki/playbooks/11-deep-water-resistance.md`
- **Approach:**
  - For each of the 15 files, replace `status: stable` with `status: published`, add domain `tags`, add `generated: {by: "agent:hermes/deep-analysis", at: "2026-11-07T00:00:00Z"}`, replace `verified: 2026-11-07` with `verified: {by: "human:i0ivi0i", at: "2026-11-07T00:00:00Z", method: "actuarial-audit"}`, and convert each `sources` entry into `{id, resource, title}`.
  - Remove the non-OKF `related:` frontmatter list (which held `[[...]]` strings) and ensure every related concept/playbook is linked via a standard Markdown link (`[Title](relative/path.md)`) in the document body (`参见 / 关联页面` line at the end of `## 四、反证警戒线 (Falsifiers)` if not already linked inline).
  - Convert all inline `[[...]]` references in the 15 bodies to standard relative `.md` links while keeping every `not:` falsifier guard and four-section body untouched.
- **Test Scenarios:**
  - **Happy path:** All 15 files parse with `type` in `{"Concept", "Playbook"}`, `status == "published"`, `verified["by"].startswith("human:")` (deriving `trust_tier == "human-reviewed"`), and non-empty `sources` dict lists whose `resource` paths resolve to existing files in `../raw/papers/`.
  - **Edge case (cross-link resolution):** Every relative `.md` link in `concepts/` (`0X-*.md` or `../playbooks/0X-*.md`) and `playbooks/` (`0X-*.md` or `../concepts/0X-*.md`) resolves to an existing file on disk, and `[[` count across all 15 files is `0`.
- **Verification:**
  - Baseline (measured before U2): `G3_cp_okf_schema: 0/15`, `wikilinks across concepts+playbooks = 72`.
  - Target after U2: `G3_cp_okf_schema: 15/15`, `wikilinks across concepts+playbooks = 0`.

### U3. Prepend OKF v0.2 `Reference` Frontmatter to `wiki/raw/papers/*.md`

- **Goal:** Make all 21 Markdown files in `skills/deep-analysis/wiki/raw/papers/` valid OKF v0.2 `Reference` documents without changing their calibrated body text.
- **Requirements:** R4 (per KTD1, KTD2, KTD3).
- **Dependencies:** None.
- **Files:**
  - Modify: `skills/deep-analysis/wiki/raw/papers/README.md`
  - Modify: `skills/deep-analysis/wiki/raw/papers/核对记录.md`
  - Modify: `skills/deep-analysis/wiki/raw/papers/*.calibrated.md` (all 19 calibrated paper files)
- **Approach:**
  - Prepend a compact YAML frontmatter block (`type: Reference`, `title`, `status: published`, `verified: {by: "human:i0ivi0i", at: "2026-11-07T00:00:00Z", method: "page-by-page-ocr-calibration"}`) to each of the 21 `.md` files in `skills/deep-analysis/wiki/raw/papers/`, extracting the human-readable title from `README.md` mapping or the first heading while preserving 100% of the existing file body byte-for-byte after the closing `---`.
- **Test Scenarios:**
  - **Happy path:** All 21 `.md` files in `skills/deep-analysis/wiki/raw/papers/` start with `---\n`, declare `type: Reference` and `status: published`, and carry a valid `verified` dict.
  - **Edge case (body preservation):** Stripping the prepended YAML frontmatter block from each of the 21 files yields the exact pre-change body line count and content.
- **Verification:**
  - Baseline (measured before U3): `G4_raw_papers_fm: 0/21`.
  - Target after U3: `G4_raw_papers_fm: 21/21`.

### U4. Add OKF v0.2 Conformance Gate to `test_downstream_contract.py`

- **Goal:** Lock OKF v0.2 conformance (`SPEC.md` §2–§12) into the automated unit test suite using Python stdlib only.
- **Requirements:** R6 (per KTD1, KTD3).
- **Dependencies:** U1, U2, U3.
- **Files:**
  - Modify: `skills/match-scraper/tests/test_downstream_contract.py`
- **Approach:**
  - Execution note: Run the new test against any intentionally malformed fixture assumption in mental trace, then verify all 5 test methods pass on the upgraded repo.
  - Add `test_wiki_okf_v02_conformance(self)` to `DownstreamContractTest` in `skills/match-scraper/tests/test_downstream_contract.py` using stdlib `re` and `pathlib` (no `pyyaml` dependency) to assert:
    1. `wiki/index.md` frontmatter contains only `okf_version: "0.2"`, and `§三` routing table contains 8 rows;
    2. `wiki/log.md` has no frontmatter and every `## ` heading matches `^## \d{4}-\d{2}-\d{2}$`;
    3. All 36 non-reserved `.md` files under `wiki/` (`4` concepts + `11` playbooks + `21` raw paper docs) start with YAML frontmatter containing non-empty `type`, `title`, `status: published`, and `verified.by: human:i0ivi0i` (deriving `human-reviewed` trust tier per OKF §7);
    4. All 15 concepts and playbooks carry `sources` with `- id:`, `resource:`, and `title:` where every `resource` path resolves to an existing file on disk, plus a non-empty `not:` falsifier field;
    5. Zero `[[...]]` wikilinks exist anywhere in `skills/deep-analysis/wiki/` or `skills/deep-analysis/references/`, and every relative Markdown `.md` link (`](path.md)`) across `wiki/` (excluding `raw/papers/*.calibrated.md` external paper text) resolves to an existing file on disk.
- **Test Scenarios:**
  - **Happy path:** `python -m unittest skills/match-scraper/tests/test_downstream_contract.py -v` runs 5 tests and exits `0` (`OK`).
  - **Error handling / falsifiability:** If a future edit reintroduces `[[wikilink]]`, writes a scalar `verified: 2026-11-07`, breaks a relative `.md` link, or adds extra frontmatter keys to `index.md`, `test_wiki_okf_v02_conformance` fails with the offending file path.
- **Verification:**
  - Command: `python -m unittest skills/match-scraper/tests/test_downstream_contract.py -v`
  - Expected output: `Ran 5 tests ... OK` (exit code `0`).

---

## Verification Contract

| Gate ID | Command | Scope / Applies To | Baseline (Pre-Change) | Expected Post-Change Output |
| :--- | :--- | :--- | :--- | :--- |
| **G1** | `python -c "from pathlib import Path; t=Path('skills/deep-analysis/wiki/index.md').read_text('utf-8'); assert t.startswith('---\nokf_version: \"0.2\"\n---\n'); print('G1_PASS')"` | U1 (`wiki/index.md`) | `AssertionError` (`G1_index_okf_only: False`) | `G1_PASS` (exit 0) |
| **G2** | `python -c "import re; from pathlib import Path; t=Path('skills/deep-analysis/wiki/log.md').read_text('utf-8'); h=re.findall(r'^##\s+(.+)$', t, re.M); assert not t.startswith('---') and h and all(re.fullmatch(r'\d{4}-\d{2}-\d{2}', x) for x in h); print('G2_PASS', h)"` | U1 (`wiki/log.md`) | `AssertionError` (`all_iso: False`) | `G2_PASS ['2026-11-07']` (exit 0) |
| **G3** | `python -c "from pathlib import Path; w=Path('skills/deep-analysis/wiki'); fs=list((w/'concepts').glob('*.md'))+list((w/'playbooks').glob('*.md')); assert len(fs)==15 and all('\nstatus: published\n' in p.read_text('utf-8') and '\nverified:\n  by: human:i0ivi0i\n' in p.read_text('utf-8') and '\nsources:\n  - id: ' in p.read_text('utf-8') for p in fs); print('G3_PASS 15/15')"` | U2 (`concepts/*`, `playbooks/*`) | `AssertionError` (`0/15`) | `G3_PASS 15/15` (exit 0) |
| **G4** | `python -c "from pathlib import Path; fs=list(Path('skills/deep-analysis/wiki/raw/papers').glob('*.md')); assert len(fs)==21 and all(p.read_text('utf-8').startswith('---\ntype: Reference\n') for p in fs); print('G4_PASS 21/21')"` | U3 (`raw/papers/*.md`) | `AssertionError` (`0/21`) | `G4_PASS 21/21` (exit 0) |
| **G5** | `python -c "import re; from pathlib import Path; fs=[p for p in Path('skills/deep-analysis').rglob('*.md') if 'raw/papers' not in p.as_posix()]; wl=sum(len(re.findall(r'\[\[[^\]]+\]\]', p.read_text('utf-8'))) for p in fs); assert wl==0, wl; print('G5_PASS 0_WIKILINKS')"` | U1, U2 (`wiki/` + `references/`) | `AssertionError: 108` (`97` in `wiki/` + `11` in `references/`) | `G5_PASS 0_WIKILINKS` (exit 0) |
| **G6** | `python -m unittest skills/match-scraper/tests/test_downstream_contract.py -v` | U4 (All contract & OKF gates) | `Ran 4 tests` (no OKF gate) | `Ran 5 tests ... OK` (exit 0) |

---

## Definition of Done

| Scope | Done Criteria |
| :--- | :--- |
| **U1** | `wiki/index.md` carries only `okf_version: "0.2"` in frontmatter, `wiki/log.md` uses `## 2026-11-07`, and `index.md` + `references/01..03.md` contain zero `[[wikilinks]]`. |
| **U2** | All 4 `concepts/*.md` and 11 `playbooks/*.md` files carry OKF v0.2 `status: published`, `generated`, `verified` (`human:i0ivi0i`), `sources` dicts (`{id, resource, title}`), preserved `not:` falsifiers, and resolved relative Markdown `.md` links. |
| **U3** | All 21 `.md` files in `wiki/raw/papers/` start with valid OKF v0.2 `type: Reference` YAML frontmatter with bodies unchanged. |
| **U4** | `test_wiki_okf_v02_conformance` is added to `skills/match-scraper/tests/test_downstream_contract.py` and all 5 unit tests pass. |
| **Global & Cleanup** | Gates **G1–G6** all pass with exit code `0`, no temporary scripts or scratch files exist in the repository working tree, and git commit is held until explicit user instruction (`提交git`). |

---

## Sources / Research

- Upstream specification: `GoogleCloudPlatform/open-knowledge-format` (`SPEC.md` v0.2 §1–§12, `src/reference_agent/bundle/document.py:42-88`, `src/reference_agent/viewer/generator.py:29-75`, `tests/test_conformance.py`).
- Local target files: `skills/deep-analysis/wiki/index.md`, `skills/deep-analysis/wiki/log.md`, `skills/deep-analysis/wiki/concepts/01..04.md`, `skills/deep-analysis/wiki/playbooks/01..11.md`, `skills/deep-analysis/wiki/raw/papers/*.md`, `skills/deep-analysis/references/01..03.md`, `skills/match-scraper/tests/test_downstream_contract.py:1-106`.
