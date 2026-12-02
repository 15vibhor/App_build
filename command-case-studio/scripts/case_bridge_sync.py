#!/usr/bin/env python3
"""Dynamic Two-Room Case Validator (Pre/Post-Shock SymPy Feasibility), 4-Layer Zombie Checker & Bridge Sync CLI."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
BRIDGE_CLIENT = SCRIPT_DIR / "bridge_client.py"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import engine_core

_MBA_TROPE_RE = re.compile(
    r"\b(TAM|SAM|SOM|EBITDA|SWOT|Porter'?s\s+5\s+Forces|3Cs|SaaS|coffee\s+shop|burn\s+rate|ARR|MRR)\b",
    re.I,
)


def check_paraphrased_zombies(learner_text: str, tombstones: list[Any]) -> list[str]:
    return engine_core.check_paraphrased_zombies(learner_text, tombstones)


def validate_and_seal_dynamic_case(case_payload: dict[str, Any], dry_run: bool = False) -> dict[str, Any]:
    """Verify 80-120w messy_prompt, anti-MBA tropes, F1..F5 (1 decoy), and BOTH pre/post-shock SymPy feasibility."""
    violations: list[str] = []
    messy_text = str(case_payload.get("messy_prompt") or "").strip()
    messy_wc = len(messy_text.split())
    if not (80 <= messy_wc <= 120):
        violations.append(f"MESSY_PROMPT_WORD_COUNT_MUST_BE_80_TO_120:got_{messy_wc}")

    # Anti-MBA trope check across title, messy_prompt, and exhibits
    scan_blob = " ".join(
        [
            str(case_payload.get("title") or ""),
            messy_text,
            " ".join(str(f.get("content") or f.get("fact") or "") for f in (case_payload.get("fact_sheet") or [])),
        ]
    )
    mba_hits = sorted({m.group(0) for m in _MBA_TROPE_RE.finditer(scan_blob)})
    if mba_hits:
        violations.append(f"MBA_TROPE:{','.join(mba_hits)}")

    facts = list(case_payload.get("fact_sheet") or [])
    ex_ids = sorted(str(f.get("id") or "").upper() for f in facts)
    if ex_ids != ["F1", "F2", "F3", "F4", "F5"]:
        violations.append(f"INVALID_EXHIBIT_IDS:{ex_ids}")
    if sum(1 for f in facts if f.get("is_decoy") is True) != 1:
        violations.append("MUST_HAVE_EXACTLY_ONE_DECOY_EXHIBIT")

    # Check pre-shock and post-shock canonical allocations via quant-verify (online or local SymPy fallback)
    canon = case_payload.get("canonical_solution") or {}
    for stage, alloc_key, curveball_flag in (
        ("PRE_SHOCK", "pre_shock_allocations", False),
        ("POST_SHOCK", "post_shock_allocations", True),
    ):
        allocs = canon.get(alloc_key)
        if allocs:
            wb = dict(case_payload.get("world_boundaries") or {})
            tombs: list[Any] = []
            if curveball_flag:
                twist = case_payload.get("curveball_twist") or {}
                wb.update(twist.get("updated_boundaries") or {})
                tombs = list(twist.get("invalidated_premises") or [])
            q_payload = {
                "mode": "conservation",
                "world_inventory": case_payload.get("world_inventory") or {},
                "constraints": case_payload.get("conservation_constraints") or [],
                "active_boundaries": wb,
                "active_tombstones": tombs,
                "curveball_triggered": curveball_flag,
                "allocations": allocs,
            }
            proc = subprocess.run(
                [sys.executable, str(BRIDGE_CLIENT), "quant-verify", "--json", json.dumps(q_payload)],
                capture_output=True,
                text=True,
            )
            try:
                q_res = json.loads(proc.stdout) if proc.stdout else {}
            except Exception:
                q_res = {}
            if not q_res.get("passed", False):
                violations.append(f"{stage}_SYMPY_FEASIBILITY_FAILED:{q_res.get('violation_codes') or q_res.get('error')}")

    if violations or dry_run:
        return {
            "ok": len(violations) == 0,
            "http_status": 400 if violations else 200,
            "violations": violations,
            "messy_prompt_words": messy_wc,
        }

    proc = subprocess.run(
        [sys.executable, str(BRIDGE_CLIENT), "case-seal", "--json", json.dumps(case_payload)],
        capture_output=True,
        text=True,
    )
    try:
        return json.loads(proc.stdout)
    except Exception:
        return {"ok": False, "error": proc.stderr or proc.stdout}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Command Case Studio Bridge Sync & Zombie Checker")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate-and-seal-case")
    p_val.add_argument("--file", required=True)
    p_val.add_argument("--dry-run", action="store_true")

    p_zom = sub.add_parser("check-zombies")
    p_zom.add_argument("--case-id", default="")
    p_zom.add_argument("--learner-text", required=True)
    p_zom.add_argument("--tombstones-json", default="")

    args = parser.parse_args(argv)
    if args.cmd == "validate-and-seal-case":
        data = json.loads(Path(args.file).read_text(encoding="utf-8"))
        res = validate_and_seal_dynamic_case(data, dry_run=args.dry_run)
        print(json.dumps(res, indent=2))
        return 0 if res.get("ok", True) and not res.get("violations") else 1

    if args.cmd == "check-zombies":
        tombstones: list[Any] = []
        if args.tombstones_json:
            tombstones = json.loads(args.tombstones_json)
        elif args.case_id:
            state_path = Path("/tmp/command_case_studio_sessions") / f"{args.case_id}.json"
            if state_path.is_file():
                state = json.loads(state_path.read_text(encoding="utf-8"))
                tombstones = state.get("active_tombstones") or []
        hits = check_paraphrased_zombies(args.learner_text, tombstones)
        print(
            json.dumps(
                {
                    "ok": True,
                    "zombie_premises_detected": hits,
                    "has_zombies": len(hits) > 0,
                    "violation_code": "ACTIVE_ZOMBIE_PREMISE" if hits else None,
                },
                indent=2,
            )
        )
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
