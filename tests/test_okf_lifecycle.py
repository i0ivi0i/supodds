"""Comprehensive tests for skills/post-review/scripts/okf_lifecycle.py (Unit U3).

Covers:
- Self-contained AST guard (zero imports from MCP/supodds-mcp)
- Byte-preserving frontmatter atomic writer, legacy `not:` preservation, and rollback on validation failure
- `--sync-day` anti-laundering gate (AE3, AE5): HEALTHY post-edit >= 3 + same-day adopted vs DRIFT_WATCH,
  shadow-only, pre-edit-only, and 0-obs playbooks
- `--backfill-from-ledger` parity across multi-day ledger + `--status-summary` fixed schema
- `--propose-delta --proposal-stdin` paper matrix verification, trigger verification, H2 leak guard,
  creation (`x-` keys, `drafts/index.md` with no frontmatter), and same-mechanism folding (AE4)
- `--finalize-proposal` strict receipt schema gate (including `walkforward_gate_passed`, `delta_brier <= 0`,
  `delta_log_loss <= 0`), OKF §5.3 unverified fallback vs `--human-approver` promotion, leading-slash
  `superseded_by`, `graphify_sync_required: true`, and official `validate.py --strict`
- `--validate` explicit non-zero failure when official script is missing
- `--audit-leaks` DOI/URL/timestamp stripping vs 7-digit `matchId`, scoreline, and team name interception
"""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "skills" / "post-review" / "scripts" / "okf_lifecycle.py"


def _run_cli(
    args: List[str],
    *,
    stdin_text: Optional[str] = None,
    env_override: Optional[Dict[str, str]] = None,
) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "PYTHONUTF8": "1"}
    if env_override:
        env.update(env_override)
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
    )


def _parse_json_stdout(proc: subprocess.CompletedProcess[str]) -> Dict[str, Any]:
    assert proc.stdout.strip(), f"Empty stdout. stderr={proc.stderr!r}"
    return json.loads(proc.stdout)


def _make_playbook_md(
    *,
    title: str,
    generated_at: str = "2026-11-20T00:00:00Z",
    verified_at: str = "2026-11-15T17:54:50.284Z",
    stale_after: str = "2026-12-10T00:00:00Z",
    extra_verified: Optional[List[Dict[str, str]]] = None,
    extra_sources: Optional[List[Dict[str, Any]]] = None,
    body_text: Optional[str] = None,
    newline: str = "\n",
) -> bytes:
    verified = [
        {
            "by": "process:okf-v0.2-refactor-audit",
            "at": verified_at,
            "method": "迁移内容保真、YAML与互链核验；非预测盲测或人工审核",
        }
    ]
    if extra_verified:
        verified.extend(extra_verified)
    sources: List[Dict[str, Any]] = [
        {
            "id": "constantinou_2022_ah_1x2",
            "resource": "https://arxiv.org/abs/2003.09384",
            "title": "Constantinou — Investigating the efficiency of the Asian handicap football betting market",
        },
        {
            "id": "dimitriadis_2021_corp",
            "resource": "https://doi.org/10.1073/pnas.2016191118",
            "title": "Dimitriadis, Gneiting & Jordan — Stable reliability diagrams (PNAS)",
        },
    ]
    if extra_sources:
        sources.extend(extra_sources)

    meta: Dict[str, Any] = {
        "type": "Playbook",
        "title": title,
        "description": "【本地策略】隔离测试战法卡，用于验证 OKF v0.3 抗洗白生命周期与正文保真。",
        "tags": ["test-playbook", "okf-v03"],
        "status": "stable",
        "stale_after": stale_after,
        "generated": {"by": "antigravity/ce-work", "at": generated_at},
        "verified": verified,
        "sources": sources,
        "usage_window": {"from": "2026-10-10T00:00:00Z", "to": "2026-11-10T06:00:00Z"},
        "not": [
            {
                "term": "【本地策略】禁止跳过三端对质直接套用单维阈值",
                "why": "【假设数值算例】静态公允水公式 $w_{fair}$ 须结合三盘动态验证。",
                "instead": "【本地策略】保留既有反证并完成胜平负三端对质。",
            }
        ],
        "x-custom-note": "keep-this-extension-key",
    }
    fm = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, default_flow_style=False, width=1000)
    body = body_text if body_text is not None else (
        f"\n# {title}\n\n"
        "## 一、精算机理\n\n"
        "$$\\Pi(D=0) = 0.5 w_{\\text{fav}} - 0.5 r_{\\text{dog}}(1 - w_{\\text{fav}})$$\n\n"
        "学术依据参见原典。[^constantinou_2022_ah_1x2][^dimitriadis_2021_corp]\n\n"
        "[^constantinou_2022_ah_1x2]: Constantinou (2022) arXiv:2003.09384。\n"
        "[^dimitriadis_2021_corp]: Dimitriadis et al. (2021) doi:10.1073/pnas.2016191118。\n"
    )
    full = f"---\n{fm}---\n{body}"
    if newline != "\n":
        full = full.replace("\n", newline)
    return full.encode("utf-8")


def _build_temp_bundle(tmp_path: Path) -> Dict[str, Path]:
    """Create a self-contained valid OKF v0.3 bundle + data root + ledger path."""
    wiki = tmp_path / "wiki"
    (wiki / "playbooks").mkdir(parents=True)
    (wiki / "evaluation").mkdir(parents=True)
    data_root = tmp_path / "data"
    data_root.mkdir(parents=True)

    (wiki / "index.md").write_text(
        '---\n'
        'okf_version: "0.3"\n'
        'title: 测试庄家做市知识库\n'
        'description: 隔离测试 OKF v0.3 知识包。\n'
        '---\n\n'
        '# 测试庄家做市知识库\n\n'
        '* [因果战法树](playbooks/index.md)\n'
        '* [评估矩阵](evaluation/nineteen-papers-execution-matrix.md)\n',
        encoding="utf-8",
    )

    (wiki / "playbooks" / "index.md").write_text(
        "# 因果战法树\n\n"
        "* [Alpha](alpha.md)\n"
        "* [Beta Drift](beta-drift.md)\n"
        "* [Gamma Shadow](gamma-shadow.md)\n"
        "* [Delta Pre-Edit](delta-pre-edit.md)\n"
        "* [Late Whipsaw Wash](late-whipsaw-wash.md)\n",
        encoding="utf-8",
    )

    (wiki / "evaluation" / "nineteen-papers-execution-matrix.md").write_text(
        "---\n"
        "type: Concept\n"
        "title: 学术原典执行矩阵（测试）\n"
        "description: 隔离测试用学术原典总矩阵。\n"
        "status: stable\n"
        'generated: {by: "antigravity/ce-work", at: "2026-11-20T00:00:00Z"}\n'
        "sources:\n"
        "  - id: constantinou_2022_ah_1x2\n"
        "    resource: https://arxiv.org/abs/2003.09384\n"
        '    title: "Constantinou (2022) — Asian handicap efficiency"\n'
        "  - id: levitt_2004_bookmaker\n"
        "    resource: https://www.nber.org/papers/w9422\n"
        '    title: "Levitt (2004) — How Do Markets Function?"\n'
        "  - id: dimitriadis_2021_corp\n"
        "    resource: https://doi.org/10.1073/pnas.2016191118\n"
        '    title: "Dimitriadis et al. (2021) — CORP"\n'
        "---\n\n"
        "# 学术原典执行矩阵（测试）\n\n"
        "| # | 论文标识 (`source_id`) | 说明 |\n"
        "| :---: | :--- | :--- |\n"
        "| 1 | `constantinou_2022_ah_1x2` | Constantinou [^constantinou_2022_ah_1x2] |\n"
        "| 2 | `levitt_2004_bookmaker` | Levitt [^levitt_2004_bookmaker] |\n"
        "| 3 | `dimitriadis_2021_corp` | CORP [^dimitriadis_2021_corp] |\n\n"
        "[^constantinou_2022_ah_1x2]: Constantinou (2022)\n"
        "[^levitt_2004_bookmaker]: Levitt (2004)\n"
        "[^dimitriadis_2021_corp]: Dimitriadis et al. (2021)\n",
        encoding="utf-8",
    )

    (wiki / "log.md").write_text(
        "# OKF Log\n\n"
        "## 2026-12-06\n\n"
        "- 基线初始化日志条目。\n",
        encoding="utf-8",
    )

    # 5 test playbooks
    (wiki / "playbooks" / "alpha.md").write_bytes(
        _make_playbook_md(
            title="Alpha 达标健康战法",
            generated_at="2026-12-01T00:00:00Z",
            newline="\r\n",  # also verifies CRLF byte preservation!
        )
    )
    (wiki / "playbooks" / "beta-drift.md").write_bytes(
        _make_playbook_md(
            title="Beta 漂移告警战法",
            generated_at="2026-12-01T00:00:00Z",
        )
    )
    (wiki / "playbooks" / "gamma-shadow.md").write_bytes(
        _make_playbook_md(
            title="Gamma 纯影子战法",
            generated_at="2026-12-01T00:00:00Z",
        )
    )
    (wiki / "playbooks" / "delta-pre-edit.md").write_bytes(
        _make_playbook_md(
            title="Delta 改写后样本不足战法",
            generated_at="2026-12-07T12:00:00Z",
        )
    )
    (wiki / "playbooks" / "late-whipsaw-wash.md").write_bytes(
        _make_playbook_md(
            title="临盘剧烈摇水洗盘型（零观测）",
            generated_at="2026-11-22T09:26:40Z",
        )
    )

    ledger = data_root / "bayesian_tracker.jsonl"
    return {
        "wiki": wiki,
        "data_root": data_root,
        "ledger": ledger,
        "log": wiki / "log.md",
    }


def _write_ledger(ledger_path: Path, rows: List[Dict[str, Any]]) -> None:
    lines = [json.dumps(r, ensure_ascii=False) for r in rows]
    ledger_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _obs(
    match_id: str,
    sales_date: str,
    entity_id: str,
    hit: int,
    *,
    p_baseline: float = 0.50,
    observation_role: str = "primary",
    cutoff_time: Optional[str] = None,
    kickoff_at: Optional[str] = None,
) -> Dict[str, Any]:
    ct = cutoff_time or f"{sales_date}T18:00:00+08:00"
    ko = kickoff_at or f"{sales_date}T22:00:00+08:00"
    return {
        "match_id": match_id,
        "sales_date": sales_date,
        "kickoff_at": ko,
        "cutoff_time": ct,
        "entity_id": entity_id,
        "entity_type": "draft" if entity_id.startswith("H") else "playbook",
        "direction": "主胜",
        "p_baseline": p_baseline,
        "hit": hit,
        "source_card": f"data/{sales_date}/cards/{match_id}.yaml",
        "league_tier": "top5",
        "ah_tier": "even_shallow",
        "context_bucket": "top5:even_shallow",
        "observation_role": observation_role,
    }


def _extract_body_bytes(raw: bytes) -> bytes:
    """Independent body extractor to assert strict byte-for-byte preservation."""
    text = raw.decode("utf-8")
    first_nl = text.find("\n")
    pos = first_nl + 1
    while pos <= len(text):
        next_nl = text.find("\n", pos)
        line = text[pos:] if next_nl == -1 else text[pos:next_nl]
        if line.rstrip("\r") == "---":
            return b"" if next_nl == -1 else text[next_nl + 1 :].encode("utf-8")
        if next_nl == -1:
            break
        pos = next_nl + 1
    raise AssertionError("Frontmatter closing delimiter not found")


# ---------------------------------------------------------------------------
# 1. Self-contained invariant (NEVER import MCP/supodds-mcp)
# ---------------------------------------------------------------------------


def test_self_contained_no_supodds_imports() -> None:
    tree = ast.parse(SCRIPT_PATH.read_text(encoding="utf-8"))
    forbidden_roots = {"mcp", "supodds", "supodds_mcp", "engines"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0].lower()
                assert root not in forbidden_roots, f"Forbidden import: {alias.name}"
        elif isinstance(node, ast.ImportFrom):
            mod = (node.module or "").split(".")[0].lower()
            assert mod not in forbidden_roots, f"Forbidden import-from: {node.module}"
            assert "supodds" not in (node.module or "").lower()


# ---------------------------------------------------------------------------
# 2. --sync-day happy path, anti-laundering (AE3), 0-obs untouched (AE5),
#    byte-preserving body & legacy `not:` preservation
# ---------------------------------------------------------------------------


def test_sync_day_anti_laundering_and_byte_preservation(tmp_path: Path) -> None:
    env = _build_temp_bundle(tmp_path)
    alpha_path = env["wiki"] / "playbooks" / "alpha.md"
    beta_path = env["wiki"] / "playbooks" / "beta-drift.md"
    gamma_path = env["wiki"] / "playbooks" / "gamma-shadow.md"
    delta_path = env["wiki"] / "playbooks" / "delta-pre-edit.md"
    zero_path = env["wiki"] / "playbooks" / "late-whipsaw-wash.md"

    alpha_before = alpha_path.read_bytes()
    alpha_body_before = _extract_body_bytes(alpha_before)
    zero_before = zero_path.read_bytes()
    gamma_before = gamma_path.read_bytes()

    rows = [
        # Alpha: 3 post-edit adopted obs (primary + residual), HEALTHY, 1 on sync_day 2026-12-08
        _obs("3100001", "2026-12-05", "playbooks/alpha.md", 1, p_baseline=0.45, observation_role="primary"),
        _obs("3100002", "2026-12-06", "playbooks/alpha.md", 1, p_baseline=0.45, observation_role="residual"),
        _obs("3100003", "2026-12-08", "playbooks/alpha.md", 1, p_baseline=0.45, observation_role="primary"),
        # Beta: 7 consecutive misses at p=0.60 -> DRIFT_WATCH (dec_n > 5, dec_p_below > 0.80)
        _obs("3100010", "2026-12-02", "playbooks/beta-drift.md", 0, p_baseline=0.60),
        _obs("3100011", "2026-12-03", "playbooks/beta-drift.md", 0, p_baseline=0.60),
        _obs("3100012", "2026-12-04", "playbooks/beta-drift.md", 0, p_baseline=0.60),
        _obs("3100013", "2026-12-05", "playbooks/beta-drift.md", 0, p_baseline=0.60),
        _obs("3100014", "2026-12-06", "playbooks/beta-drift.md", 0, p_baseline=0.60),
        _obs("3100015", "2026-12-07", "playbooks/beta-drift.md", 0, p_baseline=0.60),
        _obs("3100016", "2026-12-08", "playbooks/beta-drift.md", 0, p_baseline=0.60),
        # Gamma: 3 shadow observations ONLY (must NOT count as adopted)
        _obs("3100020", "2026-12-06", "playbooks/gamma-shadow.md", 1, observation_role="shadow"),
        _obs("3100021", "2026-12-07", "playbooks/gamma-shadow.md", 1, observation_role="shadow"),
        _obs("3100022", "2026-12-08", "playbooks/gamma-shadow.md", 1, observation_role="shadow"),
        # Delta: 2 pre-edit obs + 1 post-edit obs on 2026-12-08 (total post-edit = 1 < 3)
        _obs("3100030", "2026-12-05", "playbooks/delta-pre-edit.md", 1, p_baseline=0.45),
        _obs("3100031", "2026-12-06", "playbooks/delta-pre-edit.md", 1, p_baseline=0.45),
        _obs("3100032", "2026-12-08", "playbooks/delta-pre-edit.md", 1, p_baseline=0.45),
    ]
    _write_ledger(env["ledger"], rows)

    proc = _run_cli([
        "--sync-day", "2026-12-08",
        "--as-of", "2026-12-08T16:00:00Z",
        "--wiki-root", str(env["wiki"]),
        "--ledger-path", str(env["ledger"]),
        "--log-path", str(env["log"]),
    ])
    assert proc.returncode == 0, f"stderr={proc.stderr}\nstdout={proc.stdout}"
    out = _parse_json_stdout(proc)
    assert out["status"] == "ok"
    assert out["validation_passed"] is True
    assert out["verified_playbooks"] == ["playbooks/alpha.md"]
    assert set(out["usage_only_playbooks"]) == {"playbooks/beta-drift.md", "playbooks/delta-pre-edit.md"}
    assert "playbooks/late-whipsaw-wash.md" in out["untouched_playbooks"]
    assert "playbooks/gamma-shadow.md" in out["untouched_playbooks"]

    # AE5: 0-obs and shadow-only playbooks are strictly byte-for-byte untouched
    assert zero_path.read_bytes() == zero_before
    assert gamma_path.read_bytes() == gamma_before

    # Byte-preserving body + unknown keys (`not:`, `x-custom-note`) on alpha.md
    alpha_after = alpha_path.read_bytes()
    assert _extract_body_bytes(alpha_after) == alpha_body_before
    alpha_meta = yaml.safe_load(alpha_after.decode("utf-8").split("---")[1])
    assert "not" in alpha_meta and len(alpha_meta["not"]) == 1
    assert alpha_meta["x-custom-note"] == "keep-this-extension-key"
    assert alpha_meta["stale_after"] == "2026-12-29T16:00:00Z"  # +21 days from 2026-12-08T16:00:00Z
    ledger_src = [s for s in alpha_meta["sources"] if s.get("id") == "local_bayesian_ledger"]
    assert len(ledger_src) == 1
    assert ledger_src[0]["resource"] == "settled observations in data/bayesian_tracker.jsonl"
    assert ledger_src[0]["usage_count"] == 3
    assert "from" in alpha_meta["usage_window"] and "to" in alpha_meta["usage_window"]
    assert alpha_meta["verified"][-1]["by"] == "process:post-review-okf-audit"
    assert not any(str(v.get("by", "")).startswith("human:") for v in alpha_meta["verified"])

    # Beta (DRIFT_WATCH) got usage_count updated, NO new verified[] and NO stale_after renewal
    beta_meta = yaml.safe_load(beta_path.read_text(encoding="utf-8").split("---")[1])
    beta_src = [s for s in beta_meta["sources"] if s.get("id") == "local_bayesian_ledger"]
    assert len(beta_src) == 1 and beta_src[0]["usage_count"] == 7
    assert len(beta_meta["verified"]) == 1
    assert beta_meta["stale_after"] == "2026-12-10T00:00:00Z"

    # Delta (post-edit < 3) did NOT get verified
    delta_meta = yaml.safe_load(delta_path.read_text(encoding="utf-8").split("---")[1])
    assert len(delta_meta["verified"]) == 1

    # wiki/log.md updated in reverse-chronological order (2026-12-08 before 2026-12-06) with no frontmatter
    log_text = env["log"].read_text(encoding="utf-8")
    assert not log_text.startswith("---")
    assert log_text.index("## 2026-12-08") < log_text.index("## 2026-12-06")

    # Verify --status-summary matches official scan.py
    sum_proc = _run_cli([
        "--status-summary",
        "--as-of", "2026-12-08T16:00:00Z",
        "--wiki-root", str(env["wiki"]),
        "--ledger-path", str(env["ledger"]),
    ])
    assert sum_proc.returncode == 0, sum_proc.stdout + sum_proc.stderr
    summary = _parse_json_stdout(sum_proc)
    assert summary["human_reviewed_auto_forged"] == 0
    assert summary["playbooks_machine_confirmed"] == ["playbooks/alpha.md"]
    assert summary["playbook_trust_by_path"]["playbooks/alpha.md"] == "machine-confirmed"
    assert summary["playbook_trust_by_path"]["playbooks/beta-drift.md"] == "unverified"
    assert summary["playbook_trust_by_path"]["playbooks/gamma-shadow.md"] == "unverified"
    assert summary["playbook_trust_by_path"]["playbooks/delta-pre-edit.md"] == "unverified"
    assert summary["playbook_trust_by_path"]["playbooks/late-whipsaw-wash.md"] == "unverified"
    assert summary["anti_laundering_parity"] is True


# ---------------------------------------------------------------------------
# 3. Rollback on official validation failure
# ---------------------------------------------------------------------------


def test_atomic_rollback_on_validation_failure(tmp_path: Path) -> None:
    env = _build_temp_bundle(tmp_path)
    alpha_path = env["wiki"] / "playbooks" / "alpha.md"
    alpha_before = alpha_path.read_bytes()
    log_before = env["log"].read_bytes()

    # Introduce an OKF conformance error in playbooks/index.md (E004: frontmatter below bundle root)
    (env["wiki"] / "playbooks" / "index.md").write_text(
        "---\ntype: Playbook\n---\n# Invalid sub-index\n",
        encoding="utf-8",
    )

    _write_ledger(
        env["ledger"],
        [
            _obs("3100101", "2026-12-05", "playbooks/alpha.md", 1),
            _obs("3100102", "2026-12-06", "playbooks/alpha.md", 1),
            _obs("3100103", "2026-12-08", "playbooks/alpha.md", 1),
        ],
    )

    proc = _run_cli([
        "--sync-day", "2026-12-08",
        "--as-of", "2026-12-08T16:00:00Z",
        "--wiki-root", str(env["wiki"]),
        "--ledger-path", str(env["ledger"]),
        "--log-path", str(env["log"]),
    ])
    assert proc.returncode != 0
    err = _parse_json_stdout(proc)
    assert err["error_code"] == "OKF_VALIDATION_FAILED"
    assert err["rolled_back"] is True

    # Every touched file MUST be byte-for-byte rolled back
    assert alpha_path.read_bytes() == alpha_before
    assert env["log"].read_bytes() == log_before
    assert not list((env["wiki"] / "playbooks").glob(".okf_lc_*"))


# ---------------------------------------------------------------------------
# 4. --backfill-from-ledger parity across full historical ledger
# ---------------------------------------------------------------------------


def test_backfill_from_ledger_parity(tmp_path: Path) -> None:
    env = _build_temp_bundle(tmp_path)
    zero_before = (env["wiki"] / "playbooks" / "late-whipsaw-wash.md").read_bytes()

    # Alpha has 4 historical adopted obs across 4 different days (no sync-day restriction)
    # Beta has 10 consecutive misses -> DRIFT_ALERT
    # Delta has only 2 post-edit obs (< 3)
    rows = [
        _obs("3200001", "2026-12-02", "playbooks/alpha.md", 1, p_baseline=0.45),
        _obs("3200002", "2026-12-03", "playbooks/alpha.md", 0, p_baseline=0.45),
        _obs("3200003", "2026-12-04", "playbooks/alpha.md", 1, p_baseline=0.45),
        _obs("3200004", "2026-12-05", "playbooks/alpha.md", 1, p_baseline=0.45, observation_role="residual"),
        *[_obs(f"32001{i:02d}", f"2026-12-0{min(i + 2, 7)}", "playbooks/beta-drift.md", 0, p_baseline=0.65) for i in range(10)],
        _obs("3200201", "2026-12-07", "playbooks/delta-pre-edit.md", 1, cutoff_time="2026-12-07T21:00:00+08:00", kickoff_at="2026-12-07T23:00:00+08:00"),
        _obs("3200202", "2026-12-08", "playbooks/delta-pre-edit.md", 1),
    ]
    _write_ledger(env["ledger"], rows)

    proc = _run_cli([
        "--backfill-from-ledger",
        "--as-of", "2026-12-08T16:00:00Z",
        "--wiki-root", str(env["wiki"]),
        "--ledger-path", str(env["ledger"]),
        "--log-path", str(env["log"]),
    ])
    assert proc.returncode == 0, proc.stdout + proc.stderr
    out = _parse_json_stdout(proc)
    assert out["verified_playbooks"] == ["playbooks/alpha.md"]
    assert (env["wiki"] / "playbooks" / "late-whipsaw-wash.md").read_bytes() == zero_before

    sum_proc = _run_cli([
        "--status-summary",
        "--as-of", "2026-12-08T16:00:00Z",
        "--wiki-root", str(env["wiki"]),
        "--ledger-path", str(env["ledger"]),
    ])
    assert sum_proc.returncode == 0
    summary = _parse_json_stdout(sum_proc)
    assert summary["anti_laundering_parity"] is True
    assert summary["playbooks_machine_confirmed"] == ["playbooks/alpha.md"]
    assert summary["playbook_trust_by_path"]["playbooks/beta-drift.md"] == "unverified"
    assert summary["playbook_trust_by_path"]["playbooks/delta-pre-edit.md"] == "unverified"
    assert summary["playbook_trust_by_path"]["playbooks/late-whipsaw-wash.md"] == "unverified"


# ---------------------------------------------------------------------------
# 5. --propose-delta (create, fold, rejections) & --finalize-proposal (AE4)
# ---------------------------------------------------------------------------


def test_propose_delta_create_fold_and_rejections(tmp_path: Path) -> None:
    env = _build_temp_bundle(tmp_path)

    # Prepare 3 distinct sales-date meta.md files containing Gap-3 evidence
    for d in ("2026-12-04", "2026-12-06", "2026-12-07"):
        day_dir = env["data_root"] / d
        day_dir.mkdir(parents=True, exist_ok=True)
        (day_dir / "meta.md").write_text(f"# {d}\n## 赛后复盘\n- 残差归因：Gap-3 通道前提未验。\n", encoding="utf-8")

    # Also prepare DRIFT_ALERT rows in ledger for beta-drift.md (for fold test)
    _write_ledger(
        env["ledger"],
        [_obs(f"33001{i:02d}", "2026-12-06", "playbooks/beta-drift.md", 0, p_baseline=0.65) for i in range(10)],
    )

    base_proposal = {
        "target_concept": "playbooks/alpha.md",
        "mechanism_key": "channel0-ou-guard",
        "trigger_type": "Gap-3",
        "paper_source_ids": ["constantinou_2022_ah_1x2"],
        "proposed_diff_summary": "收紧通道 0 小球前提核验，避免常规均水误触发翻盘。",
        "rationale": "跨日多场复盘显示均水 2.5 球线不构成低进球压缩共振。",
        "affected_section": "§三 #1 通道 0",
        "gap_evidence_dates": ["2026-12-04", "2026-12-06", "2026-12-07"],
    }

    # Rejection 1: invalid paper_source_ids
    bad_paper = {**base_proposal, "paper_source_ids": ["nonexistent_paper_2099"]}
    p_bad = _run_cli(
        [
            "--propose-delta", "--proposal-stdin",
            "--as-of", "2026-12-08T10:00:00Z",
            "--wiki-root", str(env["wiki"]),
            "--ledger-path", str(env["ledger"]),
            "--data-root", str(env["data_root"]),
        ],
        stdin_text=json.dumps(bad_paper, ensure_ascii=False),
    )
    assert p_bad.returncode != 0
    assert _parse_json_stdout(p_bad)["error_code"] == "INVALID_PAPER_SOURCE_IDS"

    # Rejection 2: fewer than 3 distinct gap dates
    bad_gap = {**base_proposal, "gap_evidence_dates": ["2026-12-06", "2026-12-07"]}
    p_gap = _run_cli(
        [
            "--propose-delta", "--proposal-stdin",
            "--as-of", "2026-12-08T10:00:00Z",
            "--wiki-root", str(env["wiki"]),
            "--ledger-path", str(env["ledger"]),
            "--data-root", str(env["data_root"]),
        ],
        stdin_text=json.dumps(bad_gap, ensure_ascii=False),
    )
    assert p_gap.returncode != 0
    assert _parse_json_stdout(p_gap)["error_code"] == "TRIGGER_EVIDENCE_NOT_MET"

    # Rejection 3: H2 leak inside proposal text (7-digit matchId)
    bad_leak = {**base_proposal, "rationale": "场次 2993894 出现 2:1 误判。"}
    p_leak = _run_cli(
        [
            "--propose-delta", "--proposal-stdin",
            "--as-of", "2026-12-08T10:00:00Z",
            "--wiki-root", str(env["wiki"]),
            "--ledger-path", str(env["ledger"]),
            "--data-root", str(env["data_root"]),
        ],
        stdin_text=json.dumps(bad_leak, ensure_ascii=False),
    )
    assert p_leak.returncode != 0
    assert _parse_json_stdout(p_leak)["error_code"] == "PROPOSAL_LEAK_DETECTED"

    # Rejection 4: DRIFT_ALERT trigger on healthy alpha.md fails
    bad_drift = {**base_proposal, "trigger_type": "DRIFT_ALERT", "gap_evidence_dates": []}
    p_drift = _run_cli(
        [
            "--propose-delta", "--proposal-stdin",
            "--as-of", "2026-12-08T10:00:00Z",
            "--wiki-root", str(env["wiki"]),
            "--ledger-path", str(env["ledger"]),
            "--data-root", str(env["data_root"]),
        ],
        stdin_text=json.dumps(bad_drift, ensure_ascii=False),
    )
    assert p_drift.returncode != 0
    assert _parse_json_stdout(p_drift)["error_code"] == "TRIGGER_EVIDENCE_NOT_MET"

    # Valid CREATE
    p_create = _run_cli(
        [
            "--propose-delta", "--proposal-stdin",
            "--as-of", "2026-12-08T10:00:00Z",
            "--wiki-root", str(env["wiki"]),
            "--ledger-path", str(env["ledger"]),
            "--data-root", str(env["data_root"]),
        ],
        stdin_text=json.dumps(base_proposal, ensure_ascii=False),
    )
    assert p_create.returncode == 0, p_create.stdout + p_create.stderr
    c_out = _parse_json_stdout(p_create)
    assert c_out["action"] == "created"
    assert c_out["validation_passed"] is True
    prop_file = env["wiki"] / c_out["proposal_path"]
    assert prop_file.is_file()

    # Check drafts/index.md exists with NO frontmatter
    drafts_idx = (env["wiki"] / "drafts" / "index.md").read_text(encoding="utf-8")
    assert not drafts_idx.startswith("---")
    assert prop_file.name in drafts_idx

    # Check all custom keys in created draft use `x-` prefix (zero I203 on new draft)
    prop_meta = yaml.safe_load(prop_file.read_text(encoding="utf-8").split("---")[1])
    assert prop_meta["status"] == "draft"
    assert prop_meta["x-target-concept"] == "/playbooks/alpha.md"
    assert prop_meta["x-mechanism-key"] == "channel0-ou-guard"
    assert prop_meta["x-fold-count"] == 1

    # Valid FOLD (same target_concept + mechanism_key, adding a second paper source)
    fold_proposal = {
        **base_proposal,
        "paper_source_ids": ["constantinou_2022_ah_1x2", "levitt_2004_bookmaker"],
        "rationale": "进一步补充 Levitt 赔付敞口推导与跨日验证。",
    }
    p_fold = _run_cli(
        [
            "--propose-delta", "--proposal-stdin",
            "--as-of", "2026-12-08T12:00:00Z",
            "--wiki-root", str(env["wiki"]),
            "--ledger-path", str(env["ledger"]),
            "--data-root", str(env["data_root"]),
        ],
        stdin_text=json.dumps(fold_proposal, ensure_ascii=False),
    )
    assert p_fold.returncode == 0, p_fold.stdout + p_fold.stderr
    f_out = _parse_json_stdout(p_fold)
    assert f_out["action"] == "folded"
    assert f_out["proposal_path"] == c_out["proposal_path"]
    folded_meta = yaml.safe_load(prop_file.read_text(encoding="utf-8").split("---")[1])
    assert folded_meta["x-fold-count"] == 2
    assert {s["id"] for s in folded_meta["sources"]} == {"constantinou_2022_ah_1x2", "levitt_2004_bookmaker"}

    # Check --status-summary sees draft_count == 1
    sum_proc = _run_cli([
        "--status-summary",
        "--as-of", "2026-12-08T12:00:00Z",
        "--wiki-root", str(env["wiki"]),
        "--ledger-path", str(env["ledger"]),
    ])
    assert sum_proc.returncode == 0
    assert _parse_json_stdout(sum_proc)["draft_count"] == 1


def test_finalize_proposal_receipt_gates_and_trust_transitions(tmp_path: Path) -> None:
    env = _build_temp_bundle(tmp_path)
    for d in ("2026-12-04", "2026-12-06", "2026-12-07"):
        day_dir = env["data_root"] / d
        day_dir.mkdir(parents=True, exist_ok=True)
        (day_dir / "meta.md").write_text(f"# {d}\n## 赛后复盘\n- Gap-3 复发。\n", encoding="utf-8")

    # Make alpha.md currently machine-confirmed BEFORE finalize so we prove unverified fallback on body edit!
    _write_ledger(
        env["ledger"],
        [
            _obs("3400001", "2026-12-05", "playbooks/alpha.md", 1),
            _obs("3400002", "2026-12-06", "playbooks/alpha.md", 1),
            _obs("3400003", "2026-12-07", "playbooks/alpha.md", 1),
        ],
    )
    assert _run_cli([
        "--backfill-from-ledger",
        "--as-of", "2026-12-07T20:00:00Z",
        "--wiki-root", str(env["wiki"]),
        "--ledger-path", str(env["ledger"]),
    ]).returncode == 0

    # Create 2 proposals: one for alpha.md (finalize WITHOUT human approver -> fallback unverified),
    # one for beta-drift.md (finalize WITH --human-approver i0ivi0i -> human-reviewed).
    prop_a = {
        "target_concept": "playbooks/alpha.md",
        "mechanism_key": "ou-water-floor",
        "trigger_type": "Gap-3",
        "paper_source_ids": ["constantinou_2022_ah_1x2"],
        "proposed_diff_summary": "新增低球水线保护。",
        "rationale": "防止非压缩格局误判锁平。",
        "affected_section": "§三 #1",
        "gap_evidence_dates": ["2026-12-04", "2026-12-06", "2026-12-07"],
    }
    p_a = _run_cli(
        [
            "--propose-delta", "--proposal-stdin",
            "--as-of", "2026-12-08T08:00:00Z",
            "--wiki-root", str(env["wiki"]),
            "--ledger-path", str(env["ledger"]),
            "--data-root", str(env["data_root"]),
        ],
        stdin_text=json.dumps(prop_a, ensure_ascii=False),
    )
    assert p_a.returncode == 0
    prop_a_rel = _parse_json_stdout(p_a)["proposal_path"]

    prop_b = {**prop_a, "target_concept": "playbooks/beta-drift.md", "mechanism_key": "drift-guard"}
    p_b = _run_cli(
        [
            "--propose-delta", "--proposal-stdin",
            "--as-of", "2026-12-08T08:05:00Z",
            "--wiki-root", str(env["wiki"]),
            "--ledger-path", str(env["ledger"]),
            "--data-root", str(env["data_root"]),
        ],
        stdin_text=json.dumps(prop_b, ensure_ascii=False),
    )
    assert p_b.returncode == 0
    prop_b_rel = _parse_json_stdout(p_b)["proposal_path"]

    valid_receipt_a = {
        "proposal_path": prop_a_rel,
        "target_concept": "playbooks/alpha.md",
        "frozen_match_ids": ["3400001", "3400002", "3400003"],
        "pre_post_primary_non_regression": True,
        "delta_brier": -0.0042,
        "delta_log_loss": -0.0091,
        "blind_cutoff_verified": True,
        "walkforward_gate_passed": True,
    }

    # Test strict receipt rejections (walkforward_gate_passed=False, delta_brier>0, delta_log_loss>0, <3 ids)
    alpha_before = (env["wiki"] / "playbooks" / "alpha.md").read_bytes()
    for bad_patch in (
        {"walkforward_gate_passed": False},
        {"delta_brier": 0.001},
        {"delta_log_loss": 0.002},
        {"frozen_match_ids": ["3400001", "3400002"]},
        {"pre_post_primary_non_regression": False},
        {"blind_cutoff_verified": False},
    ):
        rpath = tmp_path / "bad_receipt.json"
        rpath.write_text(json.dumps({**valid_receipt_a, **bad_patch}), encoding="utf-8")
        p_fail = _run_cli([
            "--finalize-proposal", prop_a_rel,
            "--blind-test-receipt", str(rpath),
            "--as-of", "2026-12-08T14:00:00Z",
            "--wiki-root", str(env["wiki"]),
        ])
        assert p_fail.returncode != 0
        assert _parse_json_stdout(p_fail)["error_code"] == "INVALID_BLIND_TEST_RECEIPT"
    assert (env["wiki"] / "playbooks" / "alpha.md").read_bytes() == alpha_before

    # Finalize proposal A WITHOUT --human-approver -> falls back to unverified per OKF §5.3
    receipt_a_path = tmp_path / "receipt_a.json"
    receipt_a_path.write_text(json.dumps(valid_receipt_a), encoding="utf-8")
    alpha_body_before = _extract_body_bytes(alpha_before)
    fin_a = _run_cli([
        "--finalize-proposal", prop_a_rel,
        "--blind-test-receipt", str(receipt_a_path),
        "--as-of", "2026-12-08T14:00:00Z",
        "--wiki-root", str(env["wiki"]),
    ])
    assert fin_a.returncode == 0, fin_a.stdout + fin_a.stderr
    fa_out = _parse_json_stdout(fin_a)
    assert fa_out["graphify_sync_required"] is True
    assert fa_out["validation_passed"] is True
    assert fa_out["superseded_by"] == "/playbooks/alpha.md"
    assert fa_out["target_trust_tier"] == "unverified"
    assert fa_out["human_approver"] is None

    # Verify byte preservation on alpha.md and deprecation on proposal A
    assert _extract_body_bytes((env["wiki"] / "playbooks" / "alpha.md").read_bytes()) == alpha_body_before
    prop_a_meta = yaml.safe_load((env["wiki"] / prop_a_rel).read_text(encoding="utf-8").split("---")[1])
    assert prop_a_meta["status"] == "deprecated"
    assert prop_a_meta["superseded_by"] == "/playbooks/alpha.md"

    # Finalize proposal B WITH --human-approver i0ivi0i -> human-reviewed!
    valid_receipt_b = {
        **valid_receipt_a,
        "proposal_path": prop_b_rel,
        "target_concept": "playbooks/beta-drift.md",
    }
    receipt_b_path = tmp_path / "receipt_b.json"
    receipt_b_path.write_text(json.dumps(valid_receipt_b), encoding="utf-8")

    # Reject forged bot human-approver
    p_bot = _run_cli([
        "--finalize-proposal", prop_b_rel,
        "--blind-test-receipt", str(receipt_b_path),
        "--human-approver", "auto",
        "--as-of", "2026-12-08T14:30:00Z",
        "--wiki-root", str(env["wiki"]),
    ])
    assert p_bot.returncode != 0
    assert _parse_json_stdout(p_bot)["error_code"] == "FORGED_HUMAN_APPROVER_FORBIDDEN"

    fin_b = _run_cli([
        "--finalize-proposal", prop_b_rel,
        "--blind-test-receipt", str(receipt_b_path),
        "--human-approver", "i0ivi0i",
        "--as-of", "2026-12-08T14:30:00Z",
        "--wiki-root", str(env["wiki"]),
    ])
    assert fin_b.returncode == 0, fin_b.stdout + fin_b.stderr
    fb_out = _parse_json_stdout(fin_b)
    assert fb_out["target_trust_tier"] == "human-reviewed"
    assert fb_out["human_approver"] == "human:i0ivi0i"
    assert fb_out["graphify_sync_required"] is True

    # Confirm via official scan.py (--status-summary)
    sum_proc = _run_cli([
        "--status-summary",
        "--as-of", "2026-12-08T15:00:00Z",
        "--wiki-root", str(env["wiki"]),
        "--ledger-path", str(env["ledger"]),
    ])
    assert sum_proc.returncode == 0
    summary = _parse_json_stdout(sum_proc)
    assert summary["draft_count"] == 0
    assert summary["human_reviewed_auto_forged"] == 0
    assert summary["playbook_trust_by_path"]["playbooks/alpha.md"] == "unverified"
    assert summary["playbook_trust_by_path"]["playbooks/beta-drift.md"] == "human-reviewed"


# ---------------------------------------------------------------------------
# 6. --validate missing script explicit failure, --status-summary forged check,
#    and --audit-leaks (DOI allowed vs matchId/scoreline/team intercepted)
# ---------------------------------------------------------------------------


def test_validate_missing_script_exits_nonzero(tmp_path: Path) -> None:
    env = _build_temp_bundle(tmp_path)
    missing = tmp_path / "does_not_exist_validate.py"
    proc = _run_cli(
        ["--validate", "--wiki-root", str(env["wiki"])],
        env_override={"OKF_VALIDATE_SCRIPT": str(missing)},
    )
    assert proc.returncode != 0
    out = _parse_json_stdout(proc)
    assert out["error_code"] == "OKF_VALIDATE_SCRIPT_MISSING"


def test_audit_leaks_allows_dois_and_catches_leaks(tmp_path: Path) -> None:
    env = _build_temp_bundle(tmp_path)

    # Clean bundle containing real DOIs (10.1073/pnas.2016191118) & timestamps passes cleanly
    clean_proc = _run_cli([
        "--audit-leaks",
        "--wiki-root", str(env["wiki"]),
        "--data-root", str(env["data_root"]),
    ])
    assert clean_proc.returncode == 0, clean_proc.stdout
    assert _parse_json_stdout(clean_proc)["leak_count"] == 0

    # Inject 7-digit matchId, scoreline, and team name into verified[].method
    pb = env["wiki"] / "playbooks" / "alpha.md"
    pb.write_bytes(
        _make_playbook_md(
            title="Alpha 泄漏测试",
            extra_verified=[
                {
                    "by": "process:post-review-okf-audit",
                    "at": "2026-12-08T10:00:00Z",
                    "method": "场次 2993894 佛罗伦萨 3:1 赛后复盘核对（DOI 10.1073/pnas.2016191118）",
                }
            ],
        )
    )

    leak_proc = _run_cli([
        "--audit-leaks",
        "--wiki-root", str(env["wiki"]),
        "--data-root", str(env["data_root"]),
    ])
    assert leak_proc.returncode == 1
    out = _parse_json_stdout(leak_proc)
    kinds = {item["kind"] for item in out["leaks"]}
    matches = {item["match"] for item in out["leaks"]}
    assert kinds == {"match_id", "scoreline", "team_name"}
    assert "2993894" in matches
    assert "3:1" in matches
    assert "佛罗伦萨" in matches
    # Verify the legitimate DOI digits were NOT misflagged
    assert "2016191" not in matches

    # Also verify drafts/ directory metadata is audited
    drafts_dir = env["wiki"] / "drafts"
    drafts_dir.mkdir(parents=True, exist_ok=True)
    (drafts_dir / "H99.md").write_text(
        "---\n"
        "type: Playbook\n"
        "title: 草案泄漏测试\n"
        "description: 含队名 Arsenal 与场次 3073120 的草稿。\n"
        "status: draft\n"
        'generated: {by: "process:post-review-okf-audit", at: "2026-12-08T10:00:00Z"}\n'
        "---\n\n# H99\n",
        encoding="utf-8",
    )
    draft_leak_proc = _run_cli([
        "--audit-leaks",
        "--wiki-root", str(env["wiki"]),
        "--data-root", str(env["data_root"]),
    ])
    assert draft_leak_proc.returncode == 1
    draft_leaks = [x for x in _parse_json_stdout(draft_leak_proc)["leaks"] if x["file"] == "drafts/H99.md"]
    assert {x["kind"] for x in draft_leaks} == {"match_id", "team_name"}


def test_propose_delta_bayesian_drift_alert_trigger_and_zero_i203(tmp_path: Path) -> None:
    env = _build_temp_bundle(tmp_path)
    _write_ledger(
        env["ledger"],
        [_obs(f"35001{i:02d}", "2026-12-06", "playbooks/beta-drift.md", 0, p_baseline=0.65) for i in range(10)],
    )
    drift_proposal = {
        "target_concept": "playbooks/beta-drift.md",
        "mechanism_key": "drift-alert-recalibration",
        "trigger_type": "DRIFT_ALERT",
        "paper_source_ids": ["dimitriadis_2021_corp"],
        "proposed_diff_summary": "针对漂移告警补齐三端对质反证边界。",
        "rationale": "连续样本外表现触发 Page-CUSUM 漂移告警，须收窄适用前提。",
        "affected_section": "§四 反证警戒线",
        "gap_evidence_dates": [],
    }
    proc = _run_cli(
        [
            "--propose-delta", "--proposal-stdin",
            "--as-of", "2026-12-08T11:00:00Z",
            "--wiki-root", str(env["wiki"]),
            "--ledger-path", str(env["ledger"]),
            "--data-root", str(env["data_root"]),
        ],
        stdin_text=json.dumps(drift_proposal, ensure_ascii=False),
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    out = _parse_json_stdout(proc)
    assert out["action"] == "created"
    assert out["trigger_receipt"]["advisory_status"] == "DRIFT_ALERT"
    assert out["validation_passed"] is True

    # Confirm newly created proposal draft uses x- prefix keys (zero I203 on it)
    val_proc = _run_cli(["--validate", "--wiki-root", str(env["wiki"])])
    assert val_proc.returncode == 0
    assert _parse_json_stdout(val_proc)["errors"] == 0
    assert _parse_json_stdout(val_proc)["warnings"] == 0


def test_status_summary_flags_forged_human_review(tmp_path: Path) -> None:
    env = _build_temp_bundle(tmp_path)
    (env["wiki"] / "playbooks" / "alpha.md").write_bytes(
        _make_playbook_md(
            title="Alpha 伪造人工签名测试",
            extra_verified=[
                {
                    "by": "human:auto",
                    "at": "2026-12-08T10:00:00Z",
                    "method": "自动核验（machine-confirmed，非人工审核）",
                }
            ],
        )
    )
    proc = _run_cli([
        "--status-summary",
        "--as-of", "2026-12-08T12:00:00Z",
        "--wiki-root", str(env["wiki"]),
        "--ledger-path", str(env["ledger"]),
    ])
    assert proc.returncode == 0
    out = _parse_json_stdout(proc)
    assert out["human_reviewed_auto_forged"] == 1
