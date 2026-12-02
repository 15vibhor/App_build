#!/usr/bin/env python3
"""Deterministic Conundrum Brief Validator, Heuer ACH Row-Variance Calculator & Intake Gate CLI."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

_LOADED_BIAS_RE = re.compile(
    r"\b(obviously\s+correct|undeniably\s+superior|reckless\s+folly|foolish\s+policymakers|easy\s+win-win)\b",
    re.I,
)


def validate_conundrum_brief(data: dict[str, Any], recent_domains: list[str] | None = None) -> dict[str, Any]:
    violations: list[str] = []
    dom = str(data.get("domain_l1") or "").strip()
    recent_low = [d.strip().lower() for d in (recent_domains or []) if d.strip()]
    if not dom:
        violations.append("MISSING_DOMAIN_L1")
    elif dom.lower() in recent_low[:2]:
        violations.append(f"DOMAIN_ROTATION_VIOLATION:{dom}_IN_LAST_2_{recent_low[:2]}")

    sources = list(data.get("live_sources") or [])
    if len(sources) < 3:
        violations.append(f"INSUFFICIENT_LIVE_WEB_SOURCES:{len(sources)}_BELOW_3")

    povs: set[str] = set()
    for idx, src in enumerate(sources, start=1):
        wc = int(src.get("word_count") or len(str(src.get("extracted_text") or "").split()))
        if wc < 300:
            violations.append(f"SOURCE_{idx}_PAYWALL_OR_STUB_BELOW_300W:{wc}")
        age_days = int(src.get("age_days", 15))
        if age_days > 30:
            violations.append(f"SOURCE_{idx}_STALE_OLDER_THAN_30D:{age_days}")
        pov = str(src.get("pov_tag") or "").strip().upper()
        if pov:
            povs.add(pov)

    if len(povs) < 2:
        violations.append(f"SINGLE_POV_BIAS:found_{sorted(povs)}_need_at_least_2_opposing_POVs")

    brief_text = json.dumps(data.get("public_brief") or {})
    if _LOADED_BIAS_RE.search(brief_text):
        violations.append("NON_NEUTRAL_EDITORIAL_LANGUAGE")

    hyps = list((data.get("public_brief") or {}).get("competing_hypotheses") or [])
    if len(hyps) < 3:
        violations.append("ACH_REQUIRES_AT_LEAST_3_COMPETING_HYPOTHESES")

    return {"ok": len(violations) == 0, "domain_l1": dom, "distinct_povs": sorted(povs), "violations": violations}


def evaluate_ach_probe(scores: list[float]) -> dict[str, Any]:
    """Compute Heuer ACH row variance D_var(E_i) across competing hypotheses H_1..H_k."""
    if len(scores) < 2:
        return {"ok": False, "diagnostic": False, "row_variance": 0.0, "reason": "Need >= 2 hypothesis compatibility scores."}
    mean_s = sum(scores) / len(scores)
    var_s = sum((s - mean_s) ** 2 for s in scores) / len(scores)
    is_diag = var_s >= 0.20
    return {
        "ok": True,
        "diagnostic": is_diag,
        "row_variance": round(var_s, 4),
        "verdict": "DIAGNOSTIC_PROBE_ACCEPTED" if is_diag else "NON_DIAGNOSTIC_BACKGROUND_NOISE_REJECTED",
    }


def validate_intake_framework(data: dict[str, Any]) -> dict[str, Any]:
    violations: list[str] = []
    bottleneck = str(data.get("core_bottleneck") or "").strip()
    tradeoff = str(data.get("forced_tradeoff") or "").strip()
    pred = data.get("falsifiable_prediction") or {}

    if len(bottleneck.split()) < 8:
        violations.append("CORE_BOTTLENECK_TOO_VAGUE")
    if len(tradeoff.split()) < 8 or "win-win" in tradeoff.lower():
        violations.append("FORCED_TRADEOFF_MISSING_OR_EVADED")
    for req_key in ("claim_text", "observable_metric", "falsification_threshold", "horizon_due_date"):
        if not str(pred.get(req_key) or "").strip():
            violations.append(f"PREDICTION_MISSING_{req_key.upper()}")

    return {"ok": len(violations) == 0, "violations": violations}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Nalanda News Conundrum CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_vb = sub.add_parser("validate-brief")
    p_vb.add_argument("--file", required=True)
    p_vb.add_argument("--recent-domains-json", default="[]")

    p_ach = sub.add_parser("check-ach-probe")
    p_ach.add_argument("--scores-json", required=True, help="JSON list of compatibility scores [-2..+2] across H1..Hk")

    p_int = sub.add_parser("check-intake")
    p_int.add_argument("--json", required=True)

    args = parser.parse_args(argv)
    if args.cmd == "validate-brief":
        payload = json.loads(Path(args.file).read_text(encoding="utf-8"))
        res = validate_conundrum_brief(payload, json.loads(args.recent_domains_json))
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1
    if args.cmd == "check-ach-probe":
        res = evaluate_ach_probe([float(x) for x in json.loads(args.scores_json)])
        print(json.dumps(res, indent=2))
        return 0 if res["diagnostic"] else 1
    if args.cmd == "check-intake":
        res = validate_intake_framework(json.loads(args.json))
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
