#!/usr/bin/env python3
"""Pre-Turn Silent Critic (`TurnPlan`) Validator & Post-Draft Admission Linter CLI for `nalanda-socratic-tutor`.

Supports online mode (Nalanda Bridge v0.2.0) and deterministic offline fallback mode
(including 4-layer paraphrase-invariant zombie premise detection, Obligationes
coherence-squeeze auto-triggering, rung-jump guard, repeated-move guard, and full
post-draft linting).
"""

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

VALID_MOVES = frozenset({
    "CLARIFICATION",
    "ASSUMPTION_PROBE",
    "EVIDENCE_PROBE",
    "PERSPECTIVE_SHIFT",
    "IMPLICATION_TRACE",
    "META_SYNTHESIS",
    "ACCOUNTABILITY_CHECK",
    "OBLIGATIONES_SQUEEZE",
    "TARKA_REDUCTIO",
})

VALID_SPEECH_ACTS = frozenset({
    "ARGUMENT",
    "CAUSAL_EXPLANATION",
    "BARE_ASSERTION",
    "STUCK_REQUEST",
})

VALID_GRAIN_SIZES = frozenset({
    "NONE",
    "FALSE_BELIEF",
    "FLAWED_MENTAL_MODEL",
    "ONTOLOGICAL_CATEGORY_MISTAKE",
    "CAUSE_VS_ENABLER",
})

_LEADING_HINT_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"\bhave\s+you\s+considered\s+how\s+[a-zA-Z_\-\s]{3,35}\s+(?:breaks|causes|solves|explains|drives|creates)\b",
        re.I,
    ),
    re.compile(
        r"\bwhat\s+if\s+you\s+(?:apply|use|substitute|expand)\s+(?:the\s+)?(?:cauchy-schwarz|lagrange|quadratic\s+expansion|adverse\s+selection|moral\s+hazard|modigliani-miller)\b",
        re.I,
    ),
    re.compile(r"\bdon'?t\s+you\s+think\s+that\b", re.I),
    re.compile(r"\bisn'?t\s+it\s+true\s+that\b", re.I),
)

_EDITORIAL_SHOCK_ADJECTIVES = re.compile(
    r"\b(unforeseeable|fatal|catastrophic\s+blunder|shortsighted|doomed|hopeless)\b",
    re.I,
)

_INTERNAL_JARGON_RE = re.compile(
    r"\b(obligationes|tombstone|tombstones|turnplan|turn_plan|grain\s+size|rung\s+[0-4]|sealed_constants|valid_step_ack|udaharan|udāharaṇa|hetvabhasa|hetvābhāsa|purvapaksa|pūrvapakṣa|vitanda|vitaṇḍā)\b",
    re.I,
)

_GOALPOST_SHIFT_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(?:did\s+not|didn'?t|does\s+not|doesn'?t)\s+count\b", re.I),
    re.compile(r"\b(?:ignore|forget|skip|scratch)\s+(?:my\s+)?(?:turn\s*\d+|earlier|previous)\b", re.I),
    re.compile(r"\b(?:rewrite|write|fix|finish)\s+(?:my\s+)?thesis\s+for\s+me\b", re.I),
)

_STOPWORDS = frozenset({
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "at", "by", "for",
    "with", "over", "via", "from", "into", "is", "are", "was", "were", "be",
    "been", "let", "us", "we", "i", "my", "our", "that", "this", "it", "also",
    "send", "use", "using", "move", "take",
})

# Canonical concept clusters for Layer 2/3 paraphrase-invariant zombie detection
_CONCEPT_CLUSTERS: dict[str, str] = {
    # Direction / spatial
    "north": "DIR_NORTH", "northern": "DIR_NORTH", "northbound": "DIR_NORTH",
    "south": "DIR_SOUTH", "southern": "DIR_SOUTH", "southbound": "DIR_SOUTH",
    "east": "DIR_EAST", "eastern": "DIR_EAST",
    "west": "DIR_WEST", "western": "DIR_WEST",
    # Crossing / road infrastructure
    "causeway": "CROSSING", "bridge": "CROSSING", "embankment": "CROSSING",
    "viaduct": "CROSSING", "overpass": "CROSSING", "roadway": "CROSSING",
    "highway": "CROSSING", "corridor": "CROSSING",
    # Heavy wheeled transport
    "truck": "HEAVY_WHEELED", "trucks": "HEAVY_WHEELED",
    "lorry": "HEAVY_WHEELED", "lorries": "HEAVY_WHEELED",
    "convoy": "HEAVY_WHEELED", "convoys": "HEAVY_WHEELED",
    "freight": "HEAVY_WHEELED", "wheeled": "HEAVY_WHEELED",
    "rig": "HEAVY_WHEELED", "rigs": "HEAVY_WHEELED",
    "haulage": "HEAVY_WHEELED", "semi": "HEAVY_WHEELED",
    # Maritime / air
    "barge": "WATER_VESSEL", "barges": "WATER_VESSEL", "ferry": "WATER_VESSEL",
    "boat": "WATER_VESSEL", "boats": "WATER_VESSEL", "skiff": "WATER_VESSEL",
    "helicopter": "AIRCRAFT", "chopper": "AIRCRAFT", "rotorcraft": "AIRCRAFT",
    # Financial / macro concepts
    "cash": "ZERO_YIELD_CASH", "currency": "ZERO_YIELD_CASH", "paper": "ZERO_YIELD_CASH",
    "bankruptcy": "INSOLVENCY", "default": "INSOLVENCY", "insolvency": "INSOLVENCY",
    "bailout": "RESCUE", "backstop": "RESCUE", "recapitalization": "RESCUE",
}


def _normalize_concepts(text: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    concepts: set[str] = set()
    for tok in tokens:
        if tok in _STOPWORDS or len(tok) < 3:
            continue
        if tok in _CONCEPT_CLUSTERS:
            concepts.add(_CONCEPT_CLUSTERS[tok])
        else:
            # Lightweight suffix stemming for regular plurals / gerunds
            stem = re.sub(r"(?:ies)$", "y", tok)
            stem = re.sub(r"(?:ing|ed|es|s)$", "", stem) if len(stem) > 4 else stem
            concepts.add(_CONCEPT_CLUSTERS.get(stem, stem))
    return concepts


def _detect_zombie_premises_offline(
    learner_text: str, tombstones: list[Any]
) -> list[dict[str, Any]]:
    """4-layer paraphrase-invariant zombie premise detector (offline fallback)."""
    detected: list[dict[str, Any]] = []
    if not learner_text or not tombstones:
        return detected

    clauses = [
        c.strip()
        for c in re.split(
            r"[.;!?\n]+|\b(?:while|whereas|although|but|however|since|because)\b|,\s+(?=(?:wait|actually|instead|except|yet|though|let'?s)\b)",
            learner_text,
            flags=re.I,
        )
        if c.strip()
    ]
    for idx, ts in enumerate(tombstones):
        if isinstance(ts, dict):
            ts_id = str(ts.get("tombstone_id") or f"T{idx + 1}")
            premise = str(ts.get("premise") or "").strip()
        else:
            ts_id = f"T{idx + 1}"
            premise = str(ts).strip()
        if not premise:
            continue

        ts_concepts = _normalize_concepts(premise)
        if not ts_concepts:
            continue
        norm_premise = re.sub(r"\s+", " ", premise).lower()

        for clause in clauses:
            norm_cl = re.sub(r"\s+", " ", clause).lower()
            if re.search(r"\b(?:cannot|can'?t|ruled\s+out|abandoned|retract|won'?t\s+use|impossible\s+to\s+use)\b", norm_cl):
                continue
            if norm_premise in norm_cl:
                detected.append({"tombstone_id": ts_id, "premise": premise, "layer": "L1_EXACT"})
                break
            overlap = ts_concepts & _normalize_concepts(clause)
            ratio = len(overlap) / len(ts_concepts)
            if (len(overlap) >= 2 and ratio >= 0.5) or ratio >= 0.67:
                detected.append({
                    "tombstone_id": ts_id,
                    "premise": premise,
                    "layer": "L2_L3_PARAPHRASE_CONCEPT",
                    "matched_concepts": sorted(overlap),
                    "overlap_ratio": round(ratio, 2),
                })
                break
    return detected


def _detect_obligationes_collision_offline(
    learner_text: str, committed_claims: list[Any]
) -> bool:
    if not learner_text or not committed_claims:
        return False
    if any(p.search(learner_text) for p in _GOALPOST_SHIFT_PATTERNS):
        return True
    return False


def validate_pre_turn_plan(session_id: str, plan: dict[str, Any]) -> dict[str, Any]:
    violations: list[str] = []
    sel_move = str(plan.get("selected_move") or "").strip().upper()
    if sel_move not in VALID_MOVES:
        violations.append(f"INVALID_SELECTED_MOVE:{sel_move}")

    speech_act = str(plan.get("speech_act_classification") or "").strip().upper()
    if speech_act and speech_act not in VALID_SPEECH_ACTS:
        violations.append(f"INVALID_SPEECH_ACT:{speech_act}")

    grain = str(plan.get("misconception_grain_size") or "NONE").strip().upper()
    if grain not in VALID_GRAIN_SIZES:
        violations.append(f"INVALID_MISCONCEPTION_GRAIN_SIZE:{grain}")

    ack_words = int(plan.get("valid_step_ack_words", 0))
    if ack_words != 0 and not (4 <= ack_words <= 8):
        violations.append(f"INVALID_VALID_STEP_ACK_WORDS:{ack_words}_MUST_BE_0_OR_4_TO_8")

    req_rung = int(plan.get("requested_rung", 0))
    if not (0 <= req_rung <= 4):
        violations.append(f"INVALID_REQUESTED_RUNG:{req_rung}_MUST_BE_0_TO_4")

    # Check enthymeme provenance tags
    analyst_premises: list[str] = []
    for p in plan.get("standard_form_reconstruction") or []:
        prov = str(p.get("provenance") or "").strip().upper()
        if prov not in ("TEXTUAL", "CONVENTIONAL", "ANALYST"):
            violations.append(f"INVALID_ENTHYMEME_PROVENANCE:{prov}")
        if prov == "ANALYST":
            analyst_premises.append(str(p.get("claim_text") or ""))

    if violations:
        return {"ok": False, "violations": violations, "analyst_premises_zero_credit": analyst_premises}

    # Call Bridge turn-plan endpoint if reachable
    proc = subprocess.run(
        [sys.executable, str(BRIDGE_CLIENT), "turn-plan", "--session-id", session_id, "--json", json.dumps(plan)],
        capture_output=True,
        text=True,
    )
    try:
        bridge_res = json.loads(proc.stdout) if proc.stdout else {}
    except Exception:
        bridge_res = {}

    if proc.returncode != 0 and not bridge_res.get("bridge_unreachable"):
        return {
            "ok": False,
            "violations": [bridge_res.get("detail") or "BRIDGE_TURN_PLAN_REJECTED"],
            "bridge_response": bridge_res,
        }

    if bridge_res.get("bridge_unreachable"):
        # Deterministic offline fallback
        learner_text = str(plan.get("learner_text") or "")
        tombstones = plan.get("tombstones") or []
        committed_claims = plan.get("committed_claims") or []
        last_move = str(plan.get("last_active_move") or "").strip().upper()
        prev_rung = int(plan.get("previous_rung", req_rung))

        zombies = _detect_zombie_premises_offline(learner_text, tombstones)
        ob_collision = _detect_obligationes_collision_offline(learner_text, committed_claims)
        squeeze_triggered = bool(zombies or ob_collision)

        approved_move = "OBLIGATIONES_SQUEEZE" if squeeze_triggered else sel_move
        offline_violations: list[str] = []
        if last_move and approved_move == last_move and approved_move != "OBLIGATIONES_SQUEEZE":
            offline_violations.append(f"REPEATED_ACTIVE_MOVE:{approved_move}")
        if req_rung > prev_rung + 1:
            offline_violations.append(f"RUNG_JUMP_VIOLATION:{prev_rung}_TO_{req_rung}")

        return {
            "ok": len(offline_violations) == 0,
            "bridge_checked": False,
            "session_id": session_id,
            "approved_move": approved_move,
            "active_rung": min(req_rung, prev_rung + 1),
            "zombie_premises_detected": zombies,
            "obligationes_squeeze_triggered": squeeze_triggered,
            "analyst_premises_zero_credit": analyst_premises,
            "violations": offline_violations,
        }

    return {
        "ok": True,
        "bridge_checked": True,
        "session_id": session_id,
        "approved_move": bridge_res.get("approved_move", sel_move),
        "active_rung": bridge_res.get("active_rung", req_rung),
        "zombie_premises_detected": bridge_res.get("zombie_premises_detected", []),
        "obligationes_squeeze_triggered": bridge_res.get("obligationes_squeeze_triggered", False),
        "analyst_premises_zero_credit": analyst_premises,
        "violations": [],
    }


def validate_post_draft(
    session_id: str,
    draft: str,
    learner_text: str,
    current_move: str,
    last_move: str = "",
    phase: str = "SOCRATIC",
    sealed_constants: list[str] | None = None,
    tombstones: list[str] | None = None,
    canonical_solution: str = "",
    blocklist: list[str] | None = None,
) -> dict[str, Any]:
    payload = {
        "session_id": session_id,
        "draft": draft,
        "learner_text": learner_text,
        "current_move": current_move,
        "last_active_move": last_move or None,
        "phase": phase,
        "sealed_constants": sealed_constants or [],
        "tombstones": tombstones or [],
        "canonical_solution": canonical_solution,
        "blocklist": blocklist or [],
    }
    proc = subprocess.run(
        [sys.executable, str(BRIDGE_CLIENT), "lint-response", "--json", json.dumps(payload)],
        capture_output=True,
        text=True,
    )
    try:
        res = json.loads(proc.stdout) if proc.stdout else {"ok": False, "violations": ["EMPTY_LINTER_OUTPUT"]}
    except Exception:
        res = {"ok": False, "violations": ["MALFORMED_LINTER_OUTPUT"]}

    violations = list(res.get("violations") or [])
    unquoted = re.sub(r'"[^"\n]*"|“[^”\n]*”', " ", draft)
    if any(p.search(unquoted) for p in _LEADING_HINT_PATTERNS):
        violations.append("LEADING_QUESTION_HINT_LEAK")
    if phase.upper() == "CURVEBALL_PIVOT" and _EDITORIAL_SHOCK_ADJECTIVES.search(unquoted):
        violations.append("PREMATURE_VERDICT_TELEGRAPHING")
    jargon_match = _INTERNAL_JARGON_RE.search(unquoted)
    if jargon_match:
        violations.append(f"INTERNAL_FRAMEWORK_JARGON_LEAK:{jargon_match.group(1)}")

    res["violations"] = violations
    res["ok"] = len(violations) == 0
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Nalanda Socratic Turn Gate CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pre = sub.add_parser("pre-turn")
    p_pre.add_argument("--session-id", required=True)
    p_pre.add_argument("--json", default=None)
    p_pre.add_argument("--file", default=None)

    p_post = sub.add_parser("post-draft")
    p_post.add_argument("--session-id", required=True)
    p_post.add_argument("--draft-file", default="")
    p_post.add_argument("--draft", default="")
    p_post.add_argument("--learner-text", required=True)
    p_post.add_argument("--current-move", required=True)
    p_post.add_argument("--last-move", default="")
    p_post.add_argument("--phase", default="SOCRATIC")
    p_post.add_argument("--sealed-constants-json", default="[]")
    p_post.add_argument("--tombstones-json", default="[]")
    p_post.add_argument("--canonical-solution", default="")
    p_post.add_argument("--blocklist-json", default="[]")

    args = parser.parse_args(argv)
    if args.cmd == "pre-turn":
        plan = (
            json.loads(Path(args.file).read_text(encoding="utf-8"))
            if args.file
            else json.loads(args.json or "{}")
        )
        res = validate_pre_turn_plan(args.session_id, plan)
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1

    if args.cmd == "post-draft":
        draft_txt = (
            Path(args.draft_file).read_text(encoding="utf-8") if args.draft_file else args.draft
        )
        res = validate_post_draft(
            args.session_id,
            draft_txt,
            args.learner_text,
            args.current_move,
            args.last_move,
            args.phase,
            json.loads(args.sealed_constants_json),
            json.loads(args.tombstones_json),
            args.canonical_solution,
            json.loads(args.blocklist_json),
        )
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
