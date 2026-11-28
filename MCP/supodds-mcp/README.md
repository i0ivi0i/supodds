# supodds-mcp 📐⚡

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP](https://img.shields.io/badge/Protocol-MCP-blue.svg)](https://modelcontextprotocol.io/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](https://python.org)
[![FastMCP](https://img.shields.io/badge/Framework-FastMCP-orange.svg)](https://github.com/PrefectHQ/fastmcp)

A pure-stdlib, deterministic **Model Context Protocol (MCP)** actuarial & statistical engine integrated inside [`supodds/MCP/supodds-mcp`](https://github.com/i0ivi0i/supodds/tree/main/MCP/supodds-mcp).

Exposes pure mathematical computation with **zero business heuristics**, **zero external API calls**, **zero secret keys**, and **sub-millisecond local execution**.

---

## 🧩 Four Modular Engine Pillars (`v1.5.1`)

| Module | MCP Tools | Core Mathematical Capability |
| :--- | :--- | :--- |
| **`engines/devig.py`** | `devig_oo_epc`, `devig_oo_epc_batch`, `poisson_dixon_coles` *(paused in live workflow)* | Goto (2026) convex **OO-EPC** single & 21-bookmaker batch de-vigging, opening-to-latest shifts, and Pinnacle (`cid=177`) benchmark scissor-gaps (`1.00` floor fallback). |
| **`engines/conformal.py`** | `conformal_predict_1x2`, `conformal_record_outcomes` | Causal **LAC** prediction sets (`HIGH_CONVICTION` / `DUAL_NEEDED` / `HIGH_ENTROPY_NO_PARLAY`), **Mondrian** draw alerts, **ACI** adaptive `alpha_t`, and Laplace-smoothed **Venn-Abers** PAV intervals (`venn_abers_overlap`). |
| **`engines/bayesian.py`** + **`context.py`** | `bayesian_select_playbooks`, `bayesian_health_report`, `bayesian_record_outcomes` | Market-anchored Beta posteriors, anytime-valid mixture **e-processes**, Page-CUSUM drift detection, cold-bucket caller-order preservation, and 12-bucket contextual hierarchical bandit routing (`bayes_ucb` & SHA-256 seeded `contextual_ts`). |
| **`engines/sync.py`** | `sync_day_ledgers` | Single-call idempotent post-match synchronization across `conformal_calibration.jsonl` and `bayesian_tracker.jsonl` with compact health summary. |

---

## 🚀 Quick Start & MCP Host Configuration

> Replace `<ABS_PATH_TO_SUPODDS>` with the absolute path where you cloned [`supodds`](https://github.com/i0ivi0i/supodds) (e.g. `/workspace/supodds` or `D:/Projects/supodds`).

### Run & Verify Locally
```bash
# Start MCP server (stdio)
python MCP/supodds-mcp/server.py

# Run engine unit tests (stdlib + PyYAML for ledger bootstrap tests)
python -m unittest discover -s MCP/supodds-mcp/tests -v

# Optional: rebuild/verify conformal & Bayesian JSONL ledgers from data/
python MCP/supodds-mcp/server.py --bootstrap-ledger --repo-root . --output data/conformal_calibration.jsonl
python MCP/supodds-mcp/server.py --bootstrap-bayesian-ledger --repo-root . --output data/bayesian_tracker.jsonl
```

### Antigravity (`~/.gemini/config/mcp_config.json`) / Claude Desktop / Cursor
```json
{
  "mcpServers": {
    "supodds-mcp": {
      "command": "python",
      "args": ["<ABS_PATH_TO_SUPODDS>/MCP/supodds-mcp/server.py"]
    }
  }
}
```

### Codex (`~/.codex/config.toml`)
```toml
[mcp_servers.supodds-mcp]
command = "python"
args = ["<ABS_PATH_TO_SUPODDS>/MCP/supodds-mcp/server.py"]
```

### Hermes Agent (`~/.hermes/config.yaml`)
```yaml
mcp_servers:
  supodds-mcp:
    command: python
    args:
      - <ABS_PATH_TO_SUPODDS>/MCP/supodds-mcp/server.py
```

---

## 📦 Package Layout

- `server.py` — Thin FastMCP entry point (`name="supodds-mcp"`, `version="1.5.1"`), ledger CLI (`--bootstrap-ledger` / `--bootstrap-bayesian-ledger` / `--verify-*`), and re-export facade.
- `engines/common.py` — Pure-stdlib numeric validators, timestamp parsing, Beta/logit math, and atomic JSONL I/O.
- `engines/devig.py` — `OoEpcCalculator` & `PoissonEngine`.
- `engines/conformal.py` — `ConformalEngine` (LAC, Mondrian, ACI, Venn-Abers).
- `engines/context.py` — 12-bucket normalization & single-shrinkage logit evaluator.
- `engines/bayesian.py` — `BayesianTrackerEngine` & `select_playbooks` (`bayes_ucb` / `contextual_ts`).
- `engines/sync.py` — `sync_day_ledgers` single-call post-review ledger synchronizer.

---

## 📚 Mathematical Citations

- **Goto, Shota (2026)**. *Odds-on Equal Profit Margin (OO-EPC) Method for Multi-way Betting Market De-vigging*. The University of Tokyo.
- **Sadinle, M., Lei, J., & Wasserman, L. (2019)**. *Least Ambiguous Set-Valued Classifiers with Bounded Error Levels*. JASA, 114(525), 223–234 (`arXiv:1609.00451`).
- **Gibbs, I., & Candès, E. J. (2021)**. *Adaptive Conformal Inference Under Distribution Shift*. NeurIPS 2021 (`arXiv:2106.00170`).
- **Vovk, V., & Petej, I. (2014)**. *Venn-Abers Predictors*. UAI 2014 (`arXiv:1211.0025`).
- **Choe, Y. J., & Ramdas, A. (2023)**. *Comparing Sequential Forecasters*. Operations Research (`arXiv:2110.00115v6`).
- **Grünwald, P., de Heide, R., & Koolen, W. M. (2024)**. *Safe Testing*. JRSS-B (`arXiv:1906.07801`).
- **Russo, D. J., Van Roy, B., Kazerouni, A., Osband, I., & Wen, Z. (2018)**. *A Tutorial on Thompson Sampling*. Foundations and Trends in Machine Learning.
- **Kaufmann, E., Cappé, O., & Garivier, A. (2012)**. *On Bayesian Upper Confidence Bounds for Bandit Problems*. AISTATS.
- **Hong, J., Kveton, B., Zaheer, M., & Ghavamzadeh, M. (2022)**. *Hierarchical Bayesian Bandits*. AISTATS.

---

## 📄 License

MIT License © 2026 [i0ivi0i](https://github.com/i0ivi0i)
