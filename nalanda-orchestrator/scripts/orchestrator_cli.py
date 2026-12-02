#!/usr/bin/env python3
"""Deterministic Pack, ECD Question, Block-Split, Schedule, and Paper-First OCR Validator CLI for `nalanda-orchestrator`."""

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

_MBA_TROPE_RE = re.compile(
    r"\b(TAM|SAM|SOM|LTV/CAC|3Cs|Porter'?s\s+5\s+Forces|synerg(?:y|ies)|EBITDA|SWOT|SaaS|coffee\s+shop|burn\s+rate)\b",
    re.I,
)
_CONTRIVED_STAT_RE = re.compile(
    r"\b(?:studies\s+show\s+that\s+\d+%|\d+(?:\.\d+)?%\s+of\s+(?:philosophers|jurists|historians|scholars)|p\s*[<=>]\s*0\.0\d\s+in\s+(?:constitutional|philosophical|doctrinal)|r\^?2\s*=\s*0\.\d+\s+across\s+treatises)\b",
    re.I,
)
_RECALL_STEM_RE = re.compile(
    r"^\s*(?:(?:evaluate|analyze|assess|identify)\s+)?(?:which\s+scholar\s+wrote|in\s+what\s+year\s+did|who\s+coined\s+the\s+term|define\s+the\s+term|list\s+the\s+three|what\s+is\s+the\s+formula\s+for|who\s+authored)\b",
    re.I,
)
_VALID_GRAIN_SIZES = frozenset({
    "FALSE_BELIEF",
    "FLAWED_MENTAL_MODEL",
    "ONTOLOGICAL_CATEGORY_MISTAKE",
    "CAUSE_VS_ENABLER",
})
_MATH_FOUNDATION_UNITS = [f"MATH-C10-{i:02d}" for i in range(1, 15)]


def classify_unit(
    domain_l1: str,
    unit_id: str,
    offline_math_flag: str = "0",
    knowledge_type: str = "",
    mastery_tier: str = "T2",
) -> dict[str, str]:
    dom = (domain_l1 or "").strip().lower()
    uid = (unit_id or "").strip().upper()
    math_flag = str(offline_math_flag or "").strip().lower() in ("1", "true", "yes", "y")
    ktype = (knowledge_type or "").strip().lower()
    mtier = (mastery_tier or "").strip().upper()
    is_intro = (ktype == "factual") or (mtier in ("T1", "TIER 1", "INTRO"))
    defense = "MINI_DEFENSE_400_600W" if is_intro else "FULL_THESIS_VIVA_1500_2000W"

    mode_b_doms = {
        "economics",
        "finance",
        "game theory & decision science",
        "political economy & institutions",
    }
    mode_c2_doms = {
        "psychology & human behavior",
        "negotiation & strategic communication",
        "organizational & practical power dynamics",
    }

    if (
        uid.startswith(("MATH-", "STAT-"))
        or dom in ("mathematics & quantitative prerequisites", "mathematics")
        or ((uid.startswith("ACCT-") or dom == "financial accounting & statement analysis") and (math_flag or "procedural" in ktype))
        or (math_flag and dom not in mode_b_doms)
    ):
        return {
            "track": "A",
            "pedagogical_mode": "MODE_A_FORMAL_QUANT",
            "defense_tier": "PROOF_AND_DRILL_GATE",
        }
    if dom in mode_b_doms or uid.startswith(("ECON-", "FIN-", "GAME-", "POLE-")):
        return {
            "track": "B",
            "pedagogical_mode": "MODE_B_MODEL_POLICY",
            "defense_tier": "MINI_THESIS_AND_DEFENSE",
        }
    if dom in mode_c2_doms or uid.startswith(("PSYCH-", "NEGO-", "ORGP-")):
        return {
            "track": "C",
            "subtrack": "C2",
            "pedagogical_mode": "MODE_C2_BEHAVIORAL_POWER",
            "defense_tier": defense,
        }
    return {
        "track": "C",
        "subtrack": "C1",
        "pedagogical_mode": "MODE_C1_DOCTRINAL_HUMANITIES",
        "defense_tier": defense,
    }


def _check_latex_balance(text: str) -> list[str]:
    errs: list[str] = []
    # Strip escaped dollar signs \$
    cleaned = re.sub(r"\\\$", "", text)
    display_blocks = re.findall(r"\$\$[\s\S]*?\$\$", cleaned)
    without_display = re.sub(r"\$\$[\s\S]*?\$\$", "", cleaned)
    if without_display.count("$$") > 0:
        errs.append("UNBALANCED_DISPLAY_LATEX_DELIMITERS")
    inline_count = without_display.count("$")
    if inline_count % 2 != 0:
        errs.append("UNBALANCED_INLINE_LATEX_DELIMITERS")
    for block in display_blocks + re.findall(r"\$[^$\n]+\$", without_display):
        b_clean = re.sub(r"\\[{}]", "", block)
        if b_clean.count("{") != b_clean.count("}"):
            errs.append("UNBALANCED_LATEX_BRACES")
            break
    return errs


def check_block_split(
    unit_id: str,
    knowledge_items: list[Any],
    primary_word_count: int,
    allow_block_split: bool = False,
) -> dict[str, Any]:
    ki_count = len(knowledge_items)
    needs_split = (ki_count > 4) or (primary_word_count > 5000)
    blocks: list[dict[str, Any]] = []
    if not needs_split:
        blocks.append({
            "block_id": f"{unit_id}-B1",
            "block_index": 1,
            "knowledge_items": knowledge_items,
            "estimated_words": primary_word_count,
        })
    else:
        chunk_size = 4
        total_chunks = max(1, (ki_count + chunk_size - 1) // chunk_size)
        if total_chunks == 1 and primary_word_count > 5000:
            total_chunks = (primary_word_count + 4999) // 5000
            chunk_size = max(1, (ki_count + total_chunks - 1) // total_chunks)
        for idx in range(total_chunks):
            sub_items = knowledge_items[idx * chunk_size : (idx + 1) * chunk_size]
            blocks.append({
                "block_id": f"{unit_id}-B{idx + 1}",
                "block_index": idx + 1,
                "knowledge_items": sub_items,
                "estimated_words": round(primary_word_count / total_chunks),
            })
    return {
        "ok": (not needs_split) or allow_block_split,
        "unit_id": unit_id,
        "knowledge_item_count": ki_count,
        "primary_word_count": primary_word_count,
        "needs_block_split": needs_split,
        "allow_block_split": allow_block_split or needs_split,
        "block_count": len(blocks),
        "study_blocks": blocks,
    }


def _fetch_live_schedule_state() -> tuple[list[str] | None, list[dict[str, Any]] | None]:
    """Query live Bridge for real completed units and pending/overdue review debt."""
    try:
        p_next = subprocess.run(
            [sys.executable, str(BRIDGE_CLIENT), "curriculum-next", "--limit", "10"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if p_next.returncode != 0 or not p_next.stdout:
            return None, None
        next_data = json.loads(p_next.stdout)
        if next_data.get("bridge_unreachable") or not next_data.get("ok", True):
            return None, None
        debt = list(next_data.get("review_debt") or [])

        p_sheet = subprocess.run(
            [sys.executable, str(BRIDGE_CLIENT), "export-sheet", "--write-excel", "false"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        completed: list[str] | None = None
        if p_sheet.returncode == 0 and p_sheet.stdout:
            sheet_data = json.loads(p_sheet.stdout)
            if sheet_data.get("ok") and isinstance(sheet_data.get("rows"), list):
                completed = [
                    str(r["unit_id"]).strip().upper()
                    for r in sheet_data["rows"]
                    if str(r.get("study_status") or "").strip().upper() == "COMPLETED"
                ]
        return completed, debt
    except Exception:
        return None, None


def check_schedule_and_prerequisites(
    requested_unit_id: str = "",
    completed_units: list[str] | None = None,
    overdue_debt: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    live_source = False
    if completed_units is None and overdue_debt is None:
        live_comp, live_debt = _fetch_live_schedule_state()
        if live_debt is not None:
            live_source = True
            overdue_debt = live_debt
            if live_comp is not None:
                completed_units = live_comp

    completed = set(
        u.strip().upper()
        for u in (completed_units if completed_units is not None else ["MATH-C10-01", "MATH-C10-02"])
    )
    debt = (
        overdue_debt
        if overdue_debt is not None
        else [
            {
                "review_id": "RQ-ECON-002-CONCEPTUAL",
                "unit_id": "ECON-002",
                "error_type": "conceptual",
                "priority": 1,
                "status": "pending",
                "overdue": True,
                "upset_revoked_dependents": ["ECON-005"],
            }
        ]
    )
    missing_math_foundation = [u for u in _MATH_FOUNDATION_UNITS if u not in completed]
    req = requested_unit_id.strip().upper()

    is_quant_downstream = req.startswith(("MATH-", "STAT-", "FIN-", "ECON-", "GAME-")) and req not in _MATH_FOUNDATION_UNITS
    prereq_blocked = bool(req and is_quant_downstream and missing_math_foundation)
    debt_preempts = len(debt) > 0

    next_c10 = missing_math_foundation[0] if missing_math_foundation else "MATH-001"
    outer_fringe = [next_c10, "PHIL-001", "CLAW-001"]
    inner_fringe = [d["unit_id"] for d in debt if d.get("error_type") == "conceptual"]

    return {
        "ok": True,
        "bridge_checked": live_source,
        "requested_unit_id": req or None,
        "debt_first_preemption_active": debt_preempts,
        "overdue_count": len(debt),
        "overdue_review_queue": debt,
        "inner_fringe_ids": inner_fringe,
        "outer_fringe_ids": outer_fringe,
        "math_foundation_gate": {
            "required_sequence": "MATH-C10-01..MATH-C10-14",
            "completed_foundation_units": sorted(u for u in completed if u in _MATH_FOUNDATION_UNITS),
            "missing_foundation_units": missing_math_foundation,
            "diagnostic_test_out_skip_permitted": False,
            "requested_unit_blocked_by_prerequisites": prereq_blocked,
        },
        "recommended_immediate_action": (
            f"Clear overdue conceptual review debt on {debt[0]['unit_id']} first (Debt-First CbKST Rule), then complete {next_c10}."
            if debt_preempts
            else f"Proceed to outer-fringe unit {next_c10}."
        ),
    }


def validate_pack_payload(data: dict[str, Any]) -> dict[str, Any]:
    violations: list[str] = []
    unit_id = str(data.get("unit_id") or "").strip()
    domain_l1 = str(data.get("domain_l1") or "").strip()
    routing = classify_unit(
        domain_l1,
        unit_id,
        str(data.get("offline_math_flag") or ""),
        str(data.get("knowledge_type") or ""),
        str(data.get("mastery_tier") or ""),
    )
    track = str(data.get("track") or routing["track"]).strip().upper()
    ped_mode = str(data.get("pedagogical_mode") or routing["pedagogical_mode"])
    manual_md = str(data.get("manual_md") or "").strip()
    wc = len(manual_md.split())

    if "$x, f(x)" in manual_md or "governing mapping under study" in manual_md.lower():
        violations.append("FORBIDDEN_BOILERPLATE_STUB")
    if _MBA_TROPE_RE.search(manual_md):
        violations.append("MBA_TROPE_IN_MANUAL")

    violations.extend(_check_latex_balance(manual_md))

    manifest = data.get("pack_manifest") or {}
    manifest_wc = len(json.dumps(manifest).split()) if manifest else 0
    if not manifest or manifest_wc > 200:
        violations.append(f"INVALID_PACK_MANIFEST_WORD_COUNT:{manifest_wc}")

    # Knowledge items and block splitting check
    k_items = list(data.get("knowledge_items") or [])
    allow_split = bool(data.get("allow_block_split", False))
    study_blocks = list(data.get("study_blocks") or [])
    if (len(k_items) > 4 or wc > 5000) and not allow_split and not study_blocks:
        violations.append(f"BLOCK_SPLIT_REQUIRED_FOR_LARGE_UNIT:items={len(k_items)},words={wc}")

    sections = re.findall(r"(?m)^(?:#{1,4}\s+\S|\*\*\d+\.\s+\S|\d+\.\s+[A-Z])", manual_md)
    worked_examples = re.findall(r"(?i)(?:worked\s+example|example\s*\d+|#{1,4}\s*example\b)", manual_md)

    if track == "A":
        if wc < 800:
            violations.append(f"TRACK_A_WORD_COUNT_BELOW_800:{wc}")
        if len(sections) < 7:
            violations.append(f"TRACK_A_SECTIONS_BELOW_7:{len(sections)}")
        if len(worked_examples) < 4:
            violations.append(f"TRACK_A_WORKED_EXAMPLES_BELOW_4:{len(worked_examples)}")
        if "counterexample" not in manual_md.lower() and "hypothesis" not in manual_md.lower():
            violations.append("TRACK_A_MISSING_HYPOTHESIS_DROPPING_COUNTEREXAMPLE")
    else:
        if wc < 600:
            violations.append(f"TRACK_BC_WORD_COUNT_BELOW_600:{wc}")
        if ped_mode == "MODE_B_MODEL_POLICY":
            if "comparative" not in manual_md.lower() or "crisis" not in manual_md.lower():
                violations.append("MODE_B_MISSING_COMPARATIVE_STATICS_OR_CRISIS_TABLE")
        elif ped_mode == "MODE_C1_DOCTRINAL_HUMANITIES":
            if _CONTRIVED_STAT_RE.search(manual_md):
                violations.append("MODE_C1_CONTRIVED_STATISTICS_FORBIDDEN")
            if bool(data.get("has_paywalled_source")) and "[source gap: paywalled]" not in manual_md.lower():
                violations.append("MODE_C1_MISSING_PAYWALL_SOURCE_GAP_TAG")

    # Validate exercises / ECD questions (>= 70% DOK 3-4, 0% recall drift, 1-to-1 misconception distractors, +-15% length parity)
    exercises = list(data.get("exercises") or [])
    if not exercises:
        violations.append("MISSING_EXERCISES")
    else:
        dok_high = 0
        for idx, ex in enumerate(exercises, start=1):
            dok = int(ex.get("dok_level") or ex.get("webb_dok") or 0)
            bloom = str(ex.get("bloom_level") or "").strip().lower()
            stem = str(ex.get("stem") or ex.get("question") or "").strip()
            if dok >= 3:
                dok_high += 1
            if dok <= 1 or bloom in ("remember", "recall", "1") or _RECALL_STEM_RE.search(stem):
                violations.append(f"EXERCISE_{idx}_DOK1_RECALL_DRIFT")
            ans_leak = str(ex.get("canonical_answer") or "").strip()
            if len(ans_leak) >= 12 and ans_leak.lower() in manual_md.lower():
                violations.append(f"EXERCISE_{idx}_SPOILER_LEAKED_IN_MANUAL")

            options = list(ex.get("options") or [])
            if options:
                lengths = [max(1, len(str(o.get("text") or o.get("option") or "").split())) for o in options]
                mean_len = sum(lengths) / len(lengths)
                seen_tags: set[str] = set()
                for o_idx, opt in enumerate(options):
                    w_len = lengths[o_idx]
                    if mean_len >= 8 and abs(w_len - mean_len) / mean_len > 0.25:
                        violations.append(f"EXERCISE_{idx}_OPTION_LENGTH_CUE_LEAK")
                    if not opt.get("is_correct"):
                        m_tag = str(opt.get("misconception_grain_size") or opt.get("misconception_tag") or "").strip().upper()
                        if m_tag not in _VALID_GRAIN_SIZES:
                            violations.append(f"EXERCISE_{idx}_INVALID_MISCONCEPTION_GRAIN_SIZE:{m_tag}")
                        seen_tags.add(m_tag)
                        if not str(opt.get("diagnostic_remediation") or "").strip():
                            violations.append(f"EXERCISE_{idx}_MISSING_DIAGNOSTIC_REMEDIATION")
        if exercises and (dok_high / len(exercises)) < 0.70:
            violations.append(f"DOK34_RATIO_BELOW_70_PCT:{dok_high}/{len(exercises)}")

    return {
        "ok": len(violations) == 0,
        "unit_id": unit_id,
        "routing": routing,
        "word_count": wc,
        "section_count": len(sections),
        "worked_example_count": len(worked_examples),
        "manifest_word_count": manifest_wc,
        "exercise_count": len(exercises),
        "violations": violations,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Nalanda Orchestrator CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_cls = sub.add_parser("classify-unit")
    p_cls.add_argument("--domain-l1", required=True)
    p_cls.add_argument("--unit-id", required=True)
    p_cls.add_argument("--offline-math-flag", default="0")
    p_cls.add_argument("--knowledge-type", default="")
    p_cls.add_argument("--mastery-tier", default="T2")

    p_val = sub.add_parser("validate-and-save-pack")
    p_val.add_argument("--file", required=True)
    p_val.add_argument("--dry-run", action="store_true")

    p_split = sub.add_parser("check-block-split")
    p_split.add_argument("--unit-id", required=True)
    p_split.add_argument("--items-json", required=True, help="JSON list of knowledge items")
    p_split.add_argument("--primary-words", type=int, required=True)
    p_split.add_argument("--allow-block-split", action="store_true")

    p_sched = sub.add_parser("check-schedule")
    p_sched.add_argument("--requested-unit-id", default="")
    p_sched.add_argument("--completed-json", default="")

    p_socr = sub.add_parser("stage-ocr")
    p_socr.add_argument("--session-id", required=True)
    p_socr.add_argument("--unit-id", default="")
    p_socr.add_argument("--transcription-file", required=True)

    p_cocr = sub.add_parser("confirm-ocr")
    p_cocr.add_argument("--session-id", required=True)

    args = parser.parse_args(argv)
    if args.cmd == "classify-unit":
        res = classify_unit(args.domain_l1, args.unit_id, args.offline_math_flag, args.knowledge_type, args.mastery_tier)
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "check-block-split":
        items = json.loads(args.items_json)
        res = check_block_split(args.unit_id, items, args.primary_words, args.allow_block_split)
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1

    if args.cmd == "check-schedule":
        comp = json.loads(args.completed_json) if args.completed_json else None
        res = check_schedule_and_prerequisites(args.requested_unit_id, comp)
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "validate-and-save-pack":
        payload = json.loads(Path(args.file).read_text(encoding="utf-8"))
        check = validate_pack_payload(payload)
        if not check["ok"] or args.dry_run:
            print(json.dumps(check, indent=2))
            return 0 if check["ok"] else 1
        proc = subprocess.run(
            [sys.executable, str(BRIDGE_CLIENT), "study-pack-save", "--file", args.file],
            capture_output=True,
            text=True,
        )
        save_res = {}
        try:
            save_res = json.loads(proc.stdout)
        except Exception:
            save_res = {"raw": proc.stdout or proc.stderr}
        check["saved_to_bridge"] = proc.returncode == 0
        check["bridge_response"] = save_res
        print(json.dumps(check, indent=2))
        return proc.returncode

    if args.cmd == "stage-ocr":
        trans_md = Path(args.transcription_file).read_text(encoding="utf-8").strip()
        state_payload = {
            "session_id": args.session_id,
            "unit_id": args.unit_id,
            "phase": "OCR_CONFIRMATION_PENDING",
            "handwritten_ocr_confirmed": False,
            "turn_history_summary_md": f"PENDING_OCR_CONFIRMATION:\n{trans_md}",
        }
        subprocess.run(
            [sys.executable, str(BRIDGE_CLIENT), "session-state-upsert", "--json", json.dumps(state_payload)],
            capture_output=True,
            text=True,
        )
        print(json.dumps({
            "ok": True,
            "session_id": args.session_id,
            "unit_id": args.unit_id,
            "status": "OCR_CONFIRMATION_GATE_ACTIVE",
            "handwritten_ocr_confirmed": False,
            "transcription_md": trans_md,
            "neutral_prompt_instruction": "Display the exact Markdown/LaTeX transcription and ask the learner to confirm or edit it before running any verification or grading.",
        }, indent=2))
        return 0

    if args.cmd == "confirm-ocr":
        subprocess.run(
            [
                sys.executable,
                str(BRIDGE_CLIENT),
                "session-state-upsert",
                "--json",
                json.dumps({"session_id": args.session_id, "handwritten_ocr_confirmed": True, "phase": "SOCRATIC"}),
            ],
            capture_output=True,
            text=True,
        )
        print(json.dumps({"ok": True, "session_id": args.session_id, "handwritten_ocr_confirmed": True}, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
