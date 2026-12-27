"""supodds-mcp MCP Server entrypoint: thin FastMCP wrappers, legacy re-exports, and CLI."""

from __future__ import annotations

import argparse
import importlib
import json
import os
import pathlib
import sys
from typing import Any, Dict, List, Optional, Union

_PKG_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _PKG_ROOT not in sys.path:
    sys.path.insert(0, _PKG_ROOT)

from engines import (  # noqa: E402
    BayesianTrackerEngine,
    ConformalEngine,
    OoEpcCalculator,
    PoissonEngine,
    TriMarketGoalEngine,
    _betacf,
    _is_strict_finite_number,
    _is_truthy_flag,
    arbitrate_primary_1x2 as _arbitrate,
    beta_ppf,
    evaluate_context,
    normalize_ah_tier,
    normalize_context_bucket,
    normalize_league_tier,
    regularized_incomplete_beta,
    select_playbooks,
    sync_day_ledgers as _sync_day_ledgers_engine,
)

try:
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:
    try:
        from fastmcp import FastMCP  # type: ignore[import-not-found]
    except ImportError:
        from mcp.server.fastmcp import FastMCP  # type: ignore[import-not-found]

mcp = FastMCP(
    name="supodds-mcp",
    description="Mathematical computation engine for sports betting odds devigging, score probability modeling, conformal calibration, and contextual Bayesian/e-process playbook selection.",
    version="1.6.0",
)

_ENGINE_MTIMES: Dict[str, int] = {
    _name: os.stat(_mod.__file__).st_mtime_ns
    for _name, _mod in list(sys.modules.items())
    if _name.startswith("engines.") and getattr(_mod, "__file__", None) and os.path.isfile(_mod.__file__)
}


def _load_fresh(module_name: str, attr: str) -> Any:
    """Reload an engine submodule on disk mtime change so edits take effect without MCP restart."""
    mod = sys.modules.get(module_name)
    if mod is None:
        mod = importlib.import_module(module_name)
    file_path = getattr(mod, "__file__", None)
    if file_path and os.path.isfile(file_path):
        mtime_ns = os.stat(file_path).st_mtime_ns
        prev = _ENGINE_MTIMES.get(module_name)
        if prev is None:
            _ENGINE_MTIMES[module_name] = mtime_ns
        elif mtime_ns != prev:
            mod = importlib.reload(mod)
            _ENGINE_MTIMES[module_name] = mtime_ns
    return getattr(mod, attr)


@mcp.tool()
def arbitrate_primary_1x2(
    matchId: str, db_sha256: str, evidence_cutoff_at: str, kickoff_at: str,
    market_probs: List[float], market_source: str, market_features: Dict[str, Any],
    ah_tier: str, evidence: Dict[str, Any], playbooks: List[Dict[str, Any]], risk: Dict[str, Any],
) -> dict:
    """Verify frozen prematch three-way evidence and issue a production-only decision receipt.

    Supply the unrounded Pinnacle OO-EPC H/D/A prior, timestamped sources, independently
    ordered cases, playbook counterchecks and risk flags. Each source ref starts with matchId/.
    In evidence.cases[order[1]] include over=order[2], why_over and swap_if. A falsified case
    must cite an observed counter_ref from its refs. Model grants are loaded internally.
    """
    fn = _load_fresh("engines.arbiter", "arbitrate_primary_1x2")
    return fn(matchId=matchId, db_sha256=db_sha256, evidence_cutoff_at=evidence_cutoff_at,
              kickoff_at=kickoff_at, market_probs=market_probs, market_source=market_source,
              market_features=market_features, ah_tier=ah_tier, evidence=evidence,
              playbooks=playbooks, risk=risk)


@mcp.tool()
def devig_oo_epc(home_odds: float, draw_odds: float, away_odds: float) -> dict:
    """Calculate unbiased 1X2 probabilities from decimal odds via Goto (2026) OO-EPC.

    Args:
        home_odds: Home win decimal odds (>= 1.0).
        draw_odds: Draw decimal odds (>= 1.0).
        away_odds: Away win decimal odds (>= 1.0).
    """
    parsed, err = OoEpcCalculator.validate_triple([home_odds, draw_odds, away_odds], context="devig_oo_epc")
    if err is not None:
        return {"status": "error", "algorithm": "Goto-OO-EPC", "error": err}
    assert parsed is not None
    return OoEpcCalculator.solve_triple(parsed)


@mcp.tool()
def devig_oo_epc_batch(items: List[Dict[str, Any]], snapshot: Optional[Dict[str, Any]] = None) -> dict:
    """Batch OO-EPC devigging across bookmakers with opening/latest shifts and Pinnacle anchor gap.

    Args:
        items: List of dicts with cid, optional name, open ([h,d,a]), and latest ([h,d,a]).
        snapshot: Same-match kickoff_at, evidence_cutoff_at, q2 arrays [cid, [[time,rowid,H,D,A],...]],
            q5 and q6 computation frames [cid,time,rowid,left,line,right] in source convention.
            Omit for a plain batch without market features.
    """
    devig_market_batch = _load_fresh("engines.feature_extractor", "devig_market_batch")
    try:
        return devig_market_batch(items, snapshot)
    except (ValueError, KeyError, TypeError, IndexError, OverflowError) as exc:
        return dict(status="error", error=dict(error_code="INVALID_MARKET_SNAPSHOT", message=str(exc)))


@mcp.tool()
def poisson_dixon_coles(home_lambda: float, away_lambda: float, max_goals: int = 8, top_n: int = 6) -> dict:
    """Calculate bivariate Poisson match score probabilities with Dixon-Coles adjustments.

    Args:
        home_lambda: Expected home goals.
        away_lambda: Expected away goals.
        max_goals: Max goals per team grid (default 8).
        top_n: Top scorelines returned (default 6).
    """
    return PoissonEngine.calculate(home_lambda, away_lambda, max_goals=max_goals, top_n=top_n)


@mcp.tool()
def conformal_predict_1x2(
    probs: Union[List[float], Dict[str, float]],
    cutoff_time: Optional[str] = None,
    cutoff_sales_date: Optional[str] = None,
    alpha: float = 0.20,
    window_size: int = 150,
    ledger_path: Optional[str] = None,
    market_features: Optional[Dict[str, Any]] = None,
    residual_state_path: Optional[str] = None,
) -> dict:
    """Compute causal 1X2 conformal set (LAC), Mondrian draw alert, ACI alpha_t, Venn-Abers intervals, and optional cross-market residual probabilities.

    Args:
        probs: 3-element [p_home, p_draw, p_away] probabilities (list or {"H","D","A"}/{"home","draw","away"} dict).
        cutoff_time: ISO-8601 causal cutoff timestamp.
        cutoff_sales_date: Legacy diagnostic label only. Supply cutoff_time for causal history.
        alpha: Target miscoverage rate (default 0.20).
        window_size: Rolling causal calibration window (default 150).
        ledger_path: Absolute path to data/conformal_calibration.jsonl.
        market_features: Optional tri-market physical features dict for zero-extra-roundtrip cross-market residual inference.
        residual_state_path: Optional absolute path to data/residual_model_state.json (defaults to sibling of ledger_path).
    """
    return _load_fresh("engines.conformal", "ConformalEngine").predict_1x2(
        probs=probs,
        cutoff_time=cutoff_time,
        cutoff_sales_date=cutoff_sales_date,
        alpha=alpha,
        window_size=window_size,
        ledger_path=ledger_path,
        market_features=market_features,
        residual_state_path=residual_state_path,
    )


@mcp.tool()
def conformal_record_outcomes(
    records: List[Dict[str, Any]],
    ledger_path: Optional[str] = None,
    alpha_target: float = 0.20,
    gamma: float = 0.05,
) -> dict:
    """Idempotently append settled pre-match 1X2 outcomes to conformal_calibration.jsonl.

    Args:
        records: Settled matches with match_id, sales_date, kickoff_at, cutoff_time, result_available_at,
            league, probs, outcome and source_card. OOS rows additionally retain score_source, strategy_version,
            train_until, oos and eligible. Exclude known_answer_replay.
        ledger_path: Absolute path to data/conformal_calibration.jsonl.
        alpha_target: Target miscoverage rate (default 0.20).
        gamma: ACI step size (default 0.05).
    """
    return ConformalEngine.record_outcomes(
        records=records,
        ledger_path=ledger_path,
        alpha_target=alpha_target,
        gamma=gamma,
    )


@mcp.tool()
def bayesian_record_outcomes(
    records: List[Dict[str, Any]],
    ledger_path: Optional[str] = None,
    prior_strength: float = 4.0,
    decay_gamma: float = 0.95,
) -> dict:
    """Idempotently append settled pre-match contextual Bayesian observations (primary/residual/shadow).

    Args:
        records: List of settled dicts (match_id, sales_date, kickoff_at, cutoff_time, result_available_at, entity_id, p_baseline, hit, source_card, optional direction in 1X2 single/double-chance 主胜/平/客胜/主不败/客不败, league, league_tier, ah_tier_and_refund, context_bucket, observation_role='primary'|'residual'|'shadow').
        ledger_path: Absolute path to data/bayesian_tracker.jsonl.
        prior_strength: Global shrinkage pseudo-count M_0 (default 4.0).
        decay_gamma: Exponential forgetting factor (default 0.95).
    """
    return _load_fresh("engines.bayesian", "BayesianTrackerEngine").record_outcomes(
        records=records,
        ledger_path=ledger_path,
        prior_strength=prior_strength,
        decay_gamma=decay_gamma,
    )


@mcp.tool()
def bayesian_health_report(
    ledger_path: Optional[str] = None,
    entity_ids: Optional[List[str]] = None,
    entity_type: Optional[str] = None,
    entity_metadata: Optional[Dict[str, Dict[str, Any]]] = None,
    as_of: Optional[str] = None,
    prior_strength: float = 4.0,
    decay_gamma: float = 0.95,
    context_bucket: Optional[str] = None,
    include_contexts: bool = False,
    wiki_root: Optional[str] = None,
) -> dict:
    """Evaluate global & 12-bucket contextual Beta posteriors, e-processes, role_counts, context_counts, stale_playbooks, and Page-CUSUM drift alerts.

    Args:
        ledger_path: Absolute path to data/bayesian_tracker.jsonl.
        entity_ids: Optional filter list of entity IDs.
        entity_type: Optional filter ('draft', 'playbook', 'feature', 'portfolio').
        entity_metadata: Optional map {entity_id: {entity_type, stale_after}}.
        as_of: Optional ISO-8601 timestamp for evaluating stale_after deadlines.
        prior_strength: Global prior pseudo-count M_0 (default 4.0).
        decay_gamma: Exponential forgetting factor (default 0.95).
        context_bucket: Optional 12-bucket filter ('top5:mid', etc.; auto-enables contexts for that bucket).
        include_contexts: Attach per-entity contexts map (default False for compact output).
        wiki_root: Optional path to skills/deep-analysis/wiki for OKF stale_playbooks & metadata discovery.
    """
    return _load_fresh("engines.bayesian", "BayesianTrackerEngine").health_report(
        ledger_path=ledger_path,
        entity_ids=entity_ids,
        entity_type=entity_type,
        entity_metadata=entity_metadata,
        as_of=as_of,
        prior_strength=prior_strength,
        decay_gamma=decay_gamma,
        context_bucket=context_bucket,
        include_contexts=include_contexts,
        wiki_root=wiki_root,
    )


@mcp.tool()
def bayesian_select_playbooks(
    candidate_ids: List[str],
    context_bucket: Optional[str] = None,
    league: str = "",
    league_tier: str = "",
    ah_tier_and_refund: str = "",
    cutoff_time: Optional[str] = None,
    ledger_path: Optional[str] = None,
    mode: str = "bayes_ucb",
    seed_key: Optional[str] = None,
    ucb_quantile: float = 0.90,
    wiki_root: Optional[str] = None,
    as_of: Optional[str] = None,
    candidate_directions: Optional[Dict[str, str]] = None,
    market_probs: Optional[Union[List[float], Dict[str, float]]] = None,
    confidence: Optional[str] = None,
    high_conviction_eligible: Optional[bool] = None,
) -> dict:
    """Select exploitation primary_seat, residual_seat, and split single-1X2 vs double-chance primary_feedback with OKF v0.3 awareness.

    Args:
        candidate_ids: Candidate playbook/feature/draft IDs to rank (order breaks equal-score ties).
        context_bucket: Optional explicit 12-bucket key ('top5:mid', etc.).
        league: League display name (used when context_bucket is omitted).
        league_tier: League tier string from Step 1 regime.
        ah_tier_and_refund: AH regime string from Step 1 regime.
        cutoff_time: ISO-8601 decision time. Both kickoff and result availability must precede it by at least 3h.
        ledger_path: Absolute path to data/bayesian_tracker.jsonl.
        mode: 'bayes_ucb' (default deterministic UCB), 'contextual_ts' (SHA-256 seeded CTS), or 'advisory_lookup' (matched=1..2 panel).
        seed_key: Per-match seed for reproducible contextual_ts draws.
        confidence: Only LOW permits exploration.
        high_conviction_eligible: Must be explicitly false for exploration.
        ucb_quantile: Beta quantile for Bayes-UCB residual scoring (default 0.90).
        wiki_root: Optional path to skills/deep-analysis/wiki for OKF v0.3 filtering and exact-tie trust/freshness ordering.
        as_of: Optional ISO-8601 timestamp for OKF stale_after evaluation (defaults to cutoff_time).
        candidate_directions: Optional map {candidate_id: direction} for single-1X2 vs double-chance primary feedback.
        market_probs: Optional 3-element [p_home, p_draw, p_away] or H/D/A dict for market-favorite dominance check.
    """
    return _load_fresh("engines.bayesian", "BayesianTrackerEngine").select_playbooks(
        candidate_ids=candidate_ids,
        context_bucket=context_bucket,
        league=league,
        league_tier=league_tier,
        ah_tier_and_refund=ah_tier_and_refund,
        cutoff_time=cutoff_time,
        ledger_path=ledger_path,
        mode=mode,
        seed_key=seed_key,
        ucb_quantile=ucb_quantile,
        wiki_root=wiki_root,
        as_of=as_of,
        candidate_directions=candidate_directions,
        market_probs=market_probs,
        confidence=confidence,
        high_conviction_eligible=high_conviction_eligible,
    )


@mcp.tool()
def infer_total_goals_tri_market(
    euro_1x2: Union[List[float], Dict[str, float]],
    ah_line: float,
    ah_home_water: float,
    ah_away_water: float,
    ou_line: float,
    ou_over_water: float,
    ou_under_water: float,
    ah_verdict: Optional[str] = None,
    ou_delta_line: float = 0.0,
    ou_delta_over_late: float = 0.0,
    max_goals: int = 10,
    primary_1x2: Optional[str] = None,
) -> dict:
    """Jointly invert live 1X2 + Asian Handicap + Over/Under odds into 8-bucket Sporttery total-goal probabilities and AH/1X2-conditioned Bayesian posteriors.

    Args:
        euro_1x2: Pinnacle 1X2 decimal odds [h,d,a] (>1.0) or devigged probabilities summing to ~1.0.
        ah_line: Asian Handicap line from home perspective (e.g. -2.5 home fav, +1.25 away fav, 0.0 pick'em).
        ah_home_water: Home side Hong Kong net water (e.g. 0.99).
        ah_away_water: Away side Hong Kong net water (e.g. 0.91).
        ou_line: Over/Under total goals line (e.g. 2.5, 3.5, 4.25).
        ou_over_water: Over side Hong Kong net water (e.g. 0.89).
        ou_under_water: Under side Hong Kong net water (e.g. 0.99).
        ah_verdict: Optional Sporttery handicap pick (e.g. '[-2] 让负', '[+1] 让负') or outer AH pick (e.g. '主 +0.25', '客 -0.5') to compute exact Bayesian conditional P(T=k | ah_verdict).
        ou_delta_line: Optional full-cycle O/U line shift (latest - open) for diagnostic reporting.
        ou_delta_over_late: Optional late Over water shift (delta_over_late) for diagnostic reporting.
        max_goals: Truncation grid per team (default 10).
        primary_1x2: Optional 1X2 primary pick ('H'/'D'/'A' or '胜'/'平'/'负') to compute exact Bayesian conditional P(T=k | primary_1x2).
    """
    return _load_fresh("engines.tri_goals", "TriMarketGoalEngine").infer(
        euro_1x2=euro_1x2,
        ah_line=ah_line,
        ah_home_water=ah_home_water,
        ah_away_water=ah_away_water,
        ou_line=ou_line,
        ou_over_water=ou_over_water,
        ou_under_water=ou_under_water,
        ah_verdict=ah_verdict,
        ou_delta_line=ou_delta_line,
        ou_delta_over_late=ou_delta_over_late,
        max_goals=max_goals,
        primary_1x2=primary_1x2,
    )


@mcp.tool()
def sync_day_ledgers(
    sales_date: str,
    repo_root: str,
    as_of: Optional[str] = None,
    entity_metadata: Optional[Dict[str, Dict[str, Any]]] = None,
    repair: Optional[Dict[str, Any]] = None,
) -> dict:
    """Flat 1-call day sync: idempotently record settled prematch cards into Conformal + Bayesian ledgers and return compact health report.

    Args:
        sales_date: Sales date YYYY-MM-DD (e.g. '2026-11-26').
        repo_root: Absolute path to project repository root containing data/ and skills/.
        as_of: Optional ISO-8601 UTC timestamp for evaluating H1-Hn stale_after deadlines (defaults to current UTC time).
        entity_metadata: Optional override map {entity_id: {entity_type, stale_after}} (auto-loaded from wiki/index.md when omitted).
        repair: Explicit historical reconciliation across existing ledgers. Pass mode=preview
            with as_of for a read-only diff. Apply requires a separately approved preview digest.
            Omit repair for ordinary daily settlement.
    """
    _load_fresh("engines.qualification", "source_error")
    fn = _load_fresh("engines.sync", "sync_day_ledgers")
    return fn(
        sales_date=sales_date,
        repo_root=repo_root,
        as_of=as_of,
        entity_metadata=entity_metadata,
        repair=repair,
    )


def _cli_main() -> int:
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--bootstrap-ledger", action="store_true")
    parser.add_argument("--bootstrap-bayesian-ledger", action="store_true")
    parser.add_argument("--infer-tri-goals", action="store_true")
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--output", default="data/conformal_calibration.jsonl")
    parser.add_argument("--verify-ledger", default=None)
    parser.add_argument("--verify-bayesian-ledger", default=None)
    parser.add_argument("--sync-day", default=None)
    parser.add_argument("--min-rows", type=int, default=50)
    args, _ = parser.parse_known_args()

    if args.sync_day:
        out = _sync_day_ledgers_engine(sales_date=args.sync_day, repo_root=os.path.abspath(args.repo_root))
        print(json.dumps({"status": out.get("status"), "sales_date": args.sync_day, "settled_card_count": out.get("settled_card_count")}, ensure_ascii=False))
        return 0 if out.get("status") == "ok" else 1

    if args.infer_tri_goals:
        if hasattr(sys.stdin, "reconfigure"):
            sys.stdin.reconfigure(encoding="utf-8-sig")
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        payload = json.loads(sys.stdin.read())
        if isinstance(payload, list):
            out = [TriMarketGoalEngine.infer(**item) for item in payload]
        else:
            out = TriMarketGoalEngine.infer(**payload)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    if args.bootstrap_ledger:
        _, msg = ConformalEngine.bootstrap_from_repo(args.repo_root, args.output)
        print(msg)
        return 0
    if args.bootstrap_bayesian_ledger:
        out_path = args.output if args.output != "data/conformal_calibration.jsonl" else "data/bayesian_tracker.jsonl"
        _, msg = BayesianTrackerEngine.bootstrap_from_repo(args.repo_root, out_path)
        print(msg)
        return 0
    if args.verify_ledger:
        ok, msg = ConformalEngine.verify_ledger_file(args.verify_ledger, min_rows=args.min_rows)
        print(msg)
        return 0 if ok else 1
    if args.verify_bayesian_ledger:
        ok, msg = BayesianTrackerEngine.verify_ledger_file(args.verify_bayesian_ledger, min_rows=args.min_rows)
        print(msg)
        return 0 if ok else 1
    mcp.run()
    return 0


__all__ = [
    "BayesianTrackerEngine", "ConformalEngine", "OoEpcCalculator", "PoissonEngine", "TriMarketGoalEngine",
    "_betacf", "_is_strict_finite_number", "_is_truthy_flag", "beta_ppf",
    "bayesian_health_report", "bayesian_record_outcomes", "bayesian_select_playbooks",
    "conformal_predict_1x2", "conformal_record_outcomes",
    "devig_oo_epc", "devig_oo_epc_batch", "evaluate_context", "infer_total_goals_tri_market", "mcp",
    "normalize_ah_tier", "normalize_context_bucket", "normalize_league_tier",
    "os", "poisson_dixon_coles", "regularized_incomplete_beta", "select_playbooks",
    "sync_day_ledgers",
]

if __name__ == "__main__":
    sys.exit(_cli_main())
