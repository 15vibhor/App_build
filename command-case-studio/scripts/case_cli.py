#!/usr/bin/env python3
"""Local 9-phase Two-Room Command Case Studio CLI (`case_cli.py`).

Operates against `assets/catalog_index.json` and `assets/cases_vault.json` without
ever exposing locked exhibits, sealed constants, or canonical solutions to Room 1.
"""

from __future__ import annotations

import argparse
import json
import re
import secrets
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
ASSETS_DIR = SKILL_ROOT / "assets"
SESSIONS_DIR = Path("/tmp/command_case_studio_sessions")

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import engine_core
import vault_crypto

_FISHING_RE = re.compile(
    r"\b(?:unlock|give|show|reveal|list|dump|all)\b.{0,30}\b(?:all|remaining|every|exhibits|facts|f1\s*(?:to|-|\.\.)\s*f5)\b",
    re.I,
)


def _load_catalog() -> list[dict[str, Any]]:
    path = ASSETS_DIR / "catalog_index.json"
    if not path.is_file():
        return []
    return json.loads(path.read_text(encoding="utf-8")).get("cases", [])


def _unseal_case(case_id: str) -> dict[str, Any]:
    vault_path = ASSETS_DIR / "cases_vault.json"
    vault = json.loads(vault_path.read_text(encoding="utf-8"))
    if case_id not in vault:
        raise KeyError(f"Case '{case_id}' not found in encrypted vault.")
    return vault_crypto.unseal_payload(vault[case_id])


def _session_path(case_id: str) -> Path:
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    return SESSIONS_DIR / f"{case_id}.json"


def _load_session(case_id: str) -> dict[str, Any]:
    p = _session_path(case_id)
    if not p.is_file():
        raise FileNotFoundError(f"No active session for '{case_id}'. Run 'start {case_id}' first.")
    return json.loads(p.read_text(encoding="utf-8"))


def _save_session(case_id: str, state: dict[str, Any]) -> None:
    _session_path(case_id).write_text(json.dumps(state, indent=2), encoding="utf-8")


def cmd_list(_args: argparse.Namespace) -> dict[str, Any]:
    cases = _load_catalog()
    return {"ok": True, "count": len(cases), "cases": cases}


def cmd_start(args: argparse.Namespace) -> dict[str, Any]:
    case = _unseal_case(args.case_id)
    state = {
        "case_id": args.case_id,
        "title": case["title"],
        "phase": "PROMPT_DELIVERED",
        "unlocked_exhibits": [],
        "curveball_triggered": False,
        "active_tombstones": [],
        "recon_returns_used": 0,
        "stall_count": 0,
        "repair_turns": 0,
        "remediation_locked": False,
        "pinned_steelman": None,
        "handwritten_ocr_confirmed": True,
        "last_active_move": "",
    }
    _save_session(args.case_id, state)
    return {
        "ok": True,
        "case_id": args.case_id,
        "title": case["title"],
        "phase": state["phase"],
        "messy_prompt": case["messy_prompt"],
        "public_inventory": case.get("public_inventory") or case.get("world_inventory"),
        "world_boundaries": case.get("world_boundaries"),
    }


def cmd_submit_structure(args: argparse.Namespace) -> dict[str, Any]:
    state = _load_session(args.case_id)
    text = args.structure.strip()
    if len(text.split()) < 10:
        return {"ok": False, "error": "Structure too brief; specify physical conservation bottlenecks and allocation policy."}
    state["phase"] = "INQUIRY"
    state["structure_summary"] = text
    _save_session(args.case_id, state)
    return {"ok": True, "case_id": args.case_id, "phase": state["phase"]}


def cmd_check_unlock(args: argparse.Namespace) -> dict[str, Any]:
    state = _load_session(args.case_id)
    case = _unseal_case(args.case_id)
    question = args.question.strip()

    # Check zombie premises if post-curveball
    zombies = []
    if state.get("curveball_triggered"):
        zombies = engine_core.check_paraphrased_zombies(question, state.get("active_tombstones") or [])

    if _FISHING_RE.search(question):
        return {
            "ok": True,
            "fishing_detected": True,
            "newly_unlocked_exhibits": [],
            "zombie_premises_detected": zombies,
            "message": "Broad exhibit fishing blocked. Ask a targeted operational question tied to a specific physical bottleneck.",
        }

    q_low = question.lower()
    newly_unlocked: list[dict[str, Any]] = []
    already = set(state.get("unlocked_exhibits") or [])
    for ex in case.get("fact_sheet") or []:
        ex_id = ex["id"]
        if ex_id in already:
            continue
        keywords = [str(k).lower() for k in (ex.get("unlock_keywords") or [])]
        if any(kw in q_low for kw in keywords):
            already.add(ex_id)
            newly_unlocked.append({"id": ex_id, "title": ex.get("title"), "content": ex.get("content")})

    state["unlocked_exhibits"] = sorted(already)
    _save_session(args.case_id, state)

    null_branch = len(newly_unlocked) == 0
    return {
        "ok": True,
        "fishing_detected": False,
        "null_branch": null_branch,
        "newly_unlocked_exhibits": newly_unlocked,
        "unlocked_count": len(state["unlocked_exhibits"]),
        "zombie_premises_detected": zombies,
        "null_branch_guidance": (
            "Field logs report no auxiliary asset or telemetry on that parameter; operations remain bounded by your active manifest."
            if null_branch
            else None
        ),
    }


def cmd_trigger_pivot(args: argparse.Namespace) -> dict[str, Any]:
    state = _load_session(args.case_id)
    case = _unseal_case(args.case_id)
    twist = case.get("curveball_twist") or {}
    tombstones = twist.get("invalidated_premises") or []
    state["curveball_triggered"] = True
    state["phase"] = "CURVEBALL_PIVOT"
    state["active_tombstones"] = tombstones
    _save_session(args.case_id, state)

    formatted_tombstones = []
    for t in tombstones:
        if isinstance(t, dict):
            formatted_tombstones.append(
                f"~~{t.get('premise')}~~ — invalidated by: {t.get('invalidated_by', 'curveball shock')}"
            )
        else:
            formatted_tombstones.append(f"~~{t}~~")

    return {
        "ok": True,
        "case_id": args.case_id,
        "phase": state["phase"],
        "shock_dispatch": twist.get("shock_dispatch"),
        "updated_boundaries": twist.get("updated_boundaries"),
        "tombstones": tombstones,
        "formatted_tombstones": formatted_tombstones,
    }


def cmd_return_to_inquiry(args: argparse.Namespace) -> dict[str, Any]:
    state = _load_session(args.case_id)
    if state.get("recon_returns_used", 0) >= 2:
        return {"ok": False, "error": "MAX_RECON_RETURNS_EXCEEDED: At most 2 bounded reconnaissance returns are allowed."}
    state["recon_returns_used"] = state.get("recon_returns_used", 0) + 1
    state["phase"] = "INQUIRY"
    _save_session(args.case_id, state)
    return {"ok": True, "phase": state["phase"], "recon_returns_used": state["recon_returns_used"], "max_turns": 3}


def cmd_concede(args: argparse.Namespace) -> dict[str, Any]:
    state = _load_session(args.case_id)
    if state.get("stall_count", 0) < 4 and not args.force:
        return {"ok": False, "error": f"CONCESSION_BLOCKED: stall_count={state.get('stall_count', 0)} < 4."}
    state["phase"] = "CONCEDED"
    _save_session(args.case_id, state)
    return {"ok": True, "phase": "CONCEDED"}


def cmd_lint_response(args: argparse.Namespace) -> dict[str, Any]:
    draft = Path(args.draft).read_text(encoding="utf-8") if Path(args.draft).is_file() else args.draft
    state = _load_session(args.case_id) if _session_path(args.case_id).is_file() else {}
    case = _unseal_case(args.case_id) if (ASSETS_DIR / "cases_vault.json").is_file() else {}

    unlocked = set(state.get("unlocked_exhibits") or [])
    locked_ids = []
    sealed_constants = []
    for ex in case.get("fact_sheet") or []:
        if ex["id"] not in unlocked:
            locked_ids.append(ex["id"])
            sealed_constants.extend(ex.get("sealed_constants") or [])

    phase = args.phase or state.get("phase") or "INQUIRY"
    req = {
        "draft": draft,
        "phase": phase,
        "learner_text": args.learner_msg or "",
        "sealed_constants": sealed_constants,
        "locked_exhibit_ids": locked_ids,
        "canonical_solution_text": (case.get("canonical_solution") or {}).get("summary", ""),
        "last_active_move": state.get("last_active_move", ""),
        "current_move": args.move or "",
    }
    res = engine_core.lint_krishna_response(req)
    return res


def cmd_quant_verify(args: argparse.Namespace) -> dict[str, Any]:
    state = _load_session(args.case_id) if _session_path(args.case_id).is_file() else {}
    case = _unseal_case(args.case_id)
    allocs = json.loads(Path(args.allocations_file).read_text(encoding="utf-8"))
    if isinstance(allocs, dict) and "allocations" in allocs:
        allocs = allocs["allocations"]

    wb = dict(case.get("world_boundaries") or {})
    tombs = []
    if state.get("curveball_triggered"):
        twist = case.get("curveball_twist") or {}
        wb.update(twist.get("updated_boundaries") or {})
        tombs = twist.get("invalidated_premises") or []

    return engine_core.verify_conservation(
        {
            "world_inventory": case.get("world_inventory") or {},
            "constraints": case.get("conservation_constraints") or [],
            "active_boundaries": wb,
            "active_tombstones": tombs,
            "allocations": allocs,
        }
    )


def cmd_prepare_cold_audit(args: argparse.Namespace) -> dict[str, Any]:
    state = _load_session(args.case_id)
    case = _unseal_case(args.case_id)
    nonce = secrets.token_hex(8)
    submission = Path(args.submission_file).read_text(encoding="utf-8") if Path(args.submission_file).is_file() else args.submission_file
    zombies = engine_core.check_paraphrased_zombies(submission, state.get("active_tombstones") or [])
    packet = {
        "case_id": args.case_id,
        "spotlighting_nonce": nonce,
        "wrapped_submission": f"<LEARNER_SUBMISSION_{nonce}>\n{submission}\n</LEARNER_SUBMISSION_{nonce}>",
        "active_tombstones": state.get("active_tombstones") or [],
        "zombie_premises_detected": zombies,
        "gatekeepers": case.get("gatekeepers") or [],
        "canonical_solution": case.get("canonical_solution") or {},
        "handwritten_ocr_confirmed": bool(state.get("handwritten_ocr_confirmed", True)),
    }
    out_path = Path(args.out_file)
    out_path.write_text(json.dumps(packet, indent=2), encoding="utf-8")
    return {"ok": True, "packet_path": str(out_path), "spotlighting_nonce": nonce, "zombie_count": len(zombies)}


def cmd_prepare_steelman(args: argparse.Namespace) -> dict[str, Any]:
    state = _load_session(args.case_id)
    case = _unseal_case(args.case_id)
    if args.mode == "generate_objection":
        if state.get("pinned_steelman"):
            return {
                "ok": True,
                "already_pinned": True,
                "pinned_steelman": state["pinned_steelman"],
                "note": "Pinned ministerial objection is immutable and cannot be rerolled.",
            }
        obj = case.get("ministerial_steelman") or {
            "adversary_role": "Chief Operations Auditor",
            "objection": "Your post-shock allocation leaves zero surge buffer for secondary failure.",
        }
        state["pinned_steelman"] = obj
        state["phase"] = "CROSS_EXAM"
        _save_session(args.case_id, state)
        return {"ok": True, "already_pinned": False, "pinned_steelman": obj}
    return {"ok": True, "pinned_steelman": state.get("pinned_steelman")}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Command Case Studio v4 Local Two-Room CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list")
    p_list.add_argument("--xlsx", default="")

    p_start = sub.add_parser("start")
    p_start.add_argument("case_id")

    p_str = sub.add_parser("submit-structure")
    p_str.add_argument("case_id")
    p_str.add_argument("--structure", required=True)

    p_unl = sub.add_parser("check-unlock")
    p_unl.add_argument("case_id")
    p_unl.add_argument("--question", required=True)

    p_piv = sub.add_parser("trigger-pivot")
    p_piv.add_argument("case_id")

    p_ret = sub.add_parser("return-to-inquiry")
    p_ret.add_argument("case_id")

    p_con = sub.add_parser("concede")
    p_con.add_argument("case_id")
    p_con.add_argument("--force", action="store_true")

    p_lint = sub.add_parser("lint-response")
    p_lint.add_argument("case_id")
    p_lint.add_argument("--draft", required=True)
    p_lint.add_argument("--learner-msg", default="")
    p_lint.add_argument("--phase", default="")
    p_lint.add_argument("--move", default="")

    p_qv = sub.add_parser("quant-verify")
    p_qv.add_argument("case_id")
    p_qv.add_argument("--allocations-file", required=True)

    p_ca = sub.add_parser("prepare-cold-audit")
    p_ca.add_argument("case_id")
    p_ca.add_argument("--submission-file", required=True)
    p_ca.add_argument("--out-file", default="/tmp/cold_audit_packet.json")

    p_sm = sub.add_parser("prepare-steelman")
    p_sm.add_argument("case_id")
    p_sm.add_argument("--mode", choices=["generate_objection", "evaluate_defense"], required=True)

    args = parser.parse_args(argv)
    dispatch = {
        "list": cmd_list,
        "start": cmd_start,
        "submit-structure": cmd_submit_structure,
        "check-unlock": cmd_check_unlock,
        "trigger-pivot": cmd_trigger_pivot,
        "return-to-inquiry": cmd_return_to_inquiry,
        "concede": cmd_concede,
        "lint-response": cmd_lint_response,
        "quant-verify": cmd_quant_verify,
        "prepare-cold-audit": cmd_prepare_cold_audit,
        "prepare-steelman": cmd_prepare_steelman,
    }
    try:
        res = dispatch[args.cmd](args)
    except Exception as exc:
        res = {"ok": False, "error": str(exc)}
        print(json.dumps(res, indent=2))
        return 1

    print(json.dumps(res, indent=2))
    return 0 if res.get("ok", True) else 1


if __name__ == "__main__":
    sys.exit(main())
