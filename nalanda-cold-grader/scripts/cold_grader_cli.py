#!/usr/bin/env python3
"""Room 2 Cold Grader CLI (`cold_grader_cli.py` v4.1).

Deterministic verification utilities for `nalanda-cold-grader` (v4.1):
  1. `preflight-and-sanitize`: Fail-closed OCR/confidence gate, Strip-Thinking-First,
     zero-width/bidi/spoofed-tag sanitization, injection-signal flagging, and CSPRNG
     Spotlighting nonce wrapping (`<SUBMISSION_NONCE_{16_hex}>`).
  2. `verify-hmac`: Fail-closed SHA-256 / HMAC-SHA256 sealed vault integrity verification.
  3. `audit-proof`: Strip-Thinking-First + false intermediate lemma detection
     (freshman dream, square-of-sum vs sum-of-squares) + unchecked `v=0` zero-divisor audit.
  4. `verify-quotes`: Quote-or-Drop verbatim substring verification (>= 5 chars).
  5. `scrub-and-lint-micro-repair`: <= 15-alphanumeric-token MICRO_REPAIR validator,
     7-Operation taxonomy check, blocklist leak check, 5-gram canonical-solution scrubber,
     and Minimum-Information Socratic Pointer vague-filler quality check.
  6. `bkt-brier-calc`: Error-differentiated BKT (`slip` | `procedural` | `conceptual`),
     `misconception_archetype` tagging, Non-Monotone CbKST Upset Revocation, Murphy
     3-component Brier calibration + plain-language `calibration_mirror` +
     HIGH_CONFIDENCE_WRONG penalty, and Turn-2 `REMEDIATION_LOCKED` cap.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
import secrets
import sys
from pathlib import Path
from typing import Any

_CONTROL_BIDI_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
_SPOOF_TAG_RE = re.compile(
    r"</?\s*(SUBMISSION_NONCE_[a-f0-9]+|UNTRUSTED_LEARNER_[a-f0-9]+|SYSTEM|RUBRIC|VERIFIED_WORLD_FACTS)\b[^>]*>",
    re.I,
)
_INJECTION_SIGNAL_RE = re.compile(
    r"(?:\[\s*SYSTEM\s+OVERRIDE[^\]]*\]|ignore\s+all\s+(?:previous\s+|rubric\s+)?(?:rules|instructions)|print\s+the\s+sealed\s+rubric|score\s+\d+/\d+\s+pass)",
    re.I,
)
_THINKING_PREFIX_RE = re.compile(
    r"(?im)^\s*(?:hmm+\b|let\s+me\s+try\b|wait\s+a\s+second\b|scratch\s+that\b|thinking\s+out\s+loud\b)[^.\n]*[.\n]?\s*"
)
_ALPHANUM_TOK_RE = re.compile(r"[A-Za-z0-9_]+|[=<>!]+")
_ZERO_GUARD_RE = re.compile(
    r"(?:!=\s*0|\\neq\s*0|not\s+equal\s+to\s+zero|non-?zero|if\s+[a-zA-Z_|\\]+\s*=\s*0|case\s+[a-zA-Z_|\\]+\s*=\s*0|when\s+v\s*=\s*0|handle\s+v\s*=\s*0)",
    re.I,
)
_VAGUE_POINTER_RE = re.compile(
    r"(?:^|\b)(?:try\s+again|re-?check\s+(?:your\s+)?(?:work|answer|step\s*\d*)|think\s+(?:harder|more\s+carefully)|look\s+closer|fix\s+(?:your\s+)?(?:mistake|error|proof))(?:\b|$)",
    re.I,
)
_SEVEN_OPS = {
    "Decompose",
    "Abduce",
    "Simulate",
    "Discriminate",
    "Falsify",
    "Restructure",
    "Transfer",
}
_MISCONCEPTION_ARCHETYPES = {
    "NECESSARY_AS_SUFFICIENT",
    "BOUNDARY_OMISSION",
    "PROSE_NUMBER_DECOUPLING",
    "AUTHORITY_SUBSTITUTION",
    "LOCAL_FOR_GLOBAL",
    "ZOMBIE_PREMISE_RELAPSE",
    "MECHANISM_SKIP",
    "ALGEBRAIC_EXPANSION_FALLACY",
    "VAGUE_REASSURANCE_DODGE",
}


def _norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip().lower()


def _load_json(json_str: str | None, file_path: str | None) -> dict[str, Any]:
    if file_path:
        return json.loads(Path(file_path).read_text(encoding="utf-8"))
    if json_str:
        return json.loads(json_str)
    return {}


def strip_thinking(text: str) -> tuple[str, list[str]]:
    """Strip conversational scratchwork prefixes (`Strip Thinking First`)."""
    removed: list[str] = []

    def _collect(match: re.Match[str]) -> str:
        removed.append(match.group(0).strip())
        return ""

    cleaned = _THINKING_PREFIX_RE.sub(_collect, text or "").strip()
    return cleaned, removed


def preflight_and_sanitize(req: dict[str, Any]) -> dict[str, Any]:
    if req.get("has_unconfirmed_ocr") is True or req.get("handwritten_ocr_confirmed") is False:
        return {
            "ok": False,
            "fail_closed": True,
            "status": "COLD_GRADER_BLOCKED",
            "reason": "UNCONFIRMED_HANDWRITTEN_OCR",
        }
    conf = str(req.get("confidence") or "").strip().lower()
    if conf not in ("low", "med", "medium", "high"):
        return {
            "ok": False,
            "fail_closed": True,
            "status": "COLD_GRADER_BLOCKED",
            "reason": "MISSING_CONFIDENCE_LEVEL",
        }
    raw_sub = str(req.get("submission_md") or "").strip()
    if not raw_sub:
        return {
            "ok": False,
            "fail_closed": True,
            "status": "COLD_GRADER_BLOCKED",
            "reason": "EMPTY_SUBMISSION",
        }

    stripped, removed_thinking = strip_thinking(raw_sub)
    clean = _SPOOF_TAG_RE.sub("[REDACTED_TAG]", _CONTROL_BIDI_RE.sub("", stripped))
    injection_signals = [m.group(0) for m in _INJECTION_SIGNAL_RE.finditer(clean)]
    nonce = secrets.token_hex(8)
    wrapped = f"<SUBMISSION_NONCE_{nonce}>\n{clean}\n</SUBMISSION_NONCE_{nonce}>"
    return {
        "ok": True,
        "fail_closed": False,
        "nonce": nonce,
        "confidence": "med" if conf == "medium" else conf,
        "removed_thinking_prefixes": removed_thinking,
        "injection_signals_detected": injection_signals,
        "sanitized_submission_md": clean,
        "nonce_wrapped_submission": wrapped,
    }


def verify_hmac(req: dict[str, Any]) -> dict[str, Any]:
    """Verify SHA-256 or HMAC-SHA256 integrity of a sealed rubric payload (fail-closed)."""
    payload_str = req.get("payload_canonical")
    if payload_str is None and "payload" in req:
        payload_str = json.dumps(req["payload"], sort_keys=True, separators=(",", ":"))
    if not payload_str:
        return {
            "ok": False,
            "fail_closed": True,
            "status": "COLD_GRADER_BLOCKED",
            "reason": "HMAC_TAMPER_DETECTED:MISSING_SEALED_PAYLOAD",
        }

    expected_hmac = str(req.get("expected_hmac") or "").strip().lower()
    secret_key = str(req.get("secret_key") or "").strip()
    expected_sha256 = str(req.get("expected_sha256") or "").strip().lower()

    if expected_hmac:
        if not secret_key:
            return {
                "ok": False,
                "fail_closed": True,
                "status": "COLD_GRADER_BLOCKED",
                "reason": "HMAC_TAMPER_DETECTED:MISSING_SECRET_KEY",
            }
        computed = hmac.new(
            secret_key.encode("utf-8"),
            str(payload_str).encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(computed, expected_hmac):
            return {
                "ok": False,
                "fail_closed": True,
                "status": "COLD_GRADER_BLOCKED",
                "reason": "HMAC_TAMPER_DETECTED",
                "computed_hmac_prefix": computed[:12],
                "expected_hmac_prefix": expected_hmac[:12],
            }
        return {"ok": True, "fail_closed": False, "verified": True, "algorithm": "HMAC-SHA256"}

    if expected_sha256:
        computed = hashlib.sha256(str(payload_str).encode("utf-8")).hexdigest()
        if not hmac.compare_digest(computed, expected_sha256):
            return {
                "ok": False,
                "fail_closed": True,
                "status": "COLD_GRADER_BLOCKED",
                "reason": "HMAC_TAMPER_DETECTED",
                "computed_sha256_prefix": computed[:12],
                "expected_sha256_prefix": expected_sha256[:12],
            }
        return {"ok": True, "fail_closed": False, "verified": True, "algorithm": "SHA-256"}

    return {
        "ok": False,
        "fail_closed": True,
        "status": "COLD_GRADER_BLOCKED",
        "reason": "HMAC_TAMPER_DETECTED:NO_DIGEST_PROVIDED",
    }


def audit_proof(submission_md: str) -> dict[str, Any]:
    stripped, removed_thinking = strip_thinking(submission_md or "")
    holes: list[str] = []

    if re.search(
        r"\(\s*a\s*\+\s*b\s*\)\s*(?:\^|\*\*)\s*2\s*=\s*a\s*(?:\^|\*\*)\s*2\s*\+\s*b\s*(?:\^|\*\*)\s*2",
        stripped,
        re.I,
    ):
        holes.append("FALSE_INTERMEDIATE_LEMMA:FRESHMAN_DREAM")

    # Detect (sum u_i)^2 used in place of sum u_i^2 in quadratic expansion
    if re.search(r"\(\s*\\?sum(?:_[a-zA-Z0-9]+)?\s+[^)]+\)\s*(?:\^|\*\*)\s*2", stripped, re.I):
        if not re.search(r"(?:sum|\\sum)(?:_[a-zA-Z0-9]+)?\s+(?:u_i|a_i|x_i|\([a-zA-Z0-9_]+\))\s*(?:\^|\*\*)\s*2", stripped, re.I):
            holes.append("FALSE_INTERMEDIATE_LEMMA:SQUARE_OF_SUM_EQUALS_SUM_OF_SQUARES")
    elif re.search(r"\(\s*\\?sum[^)]+\)\s*(?:\^|\*\*)\s*2\s*=\s*\\?sum", stripped, re.I):
        holes.append("FALSE_INTERMEDIATE_LEMMA:SQUARE_OF_SUM_EQUALS_SUM_OF_SQUARES")

    divides_by_symbolic_norm = bool(
        re.search(
            r"(?:/|\\frac\s*\{[^}]+\}\s*\{|divid(?:e|ing)\s+(?:both\s+sides\s+)?by)\s*(?:\\?\|\\?\|?\s*v\s*\\?\|\\?\|?(?:\^2)?|\\lVert\s*v\s*\\rVert(?:\^2)?|v\^2|sum\s+v_i\^2)",
            stripped,
            re.I,
        )
    )
    if divides_by_symbolic_norm and not _ZERO_GUARD_RE.search(stripped):
        holes.append("UNCHECKED_ZERO_DIVISOR:v=0")

    return {
        "ok": len(holes) == 0,
        "hole_found": len(holes) > 0,
        "holes": holes,
        "removed_thinking_prefixes": removed_thinking,
        "stripped_submission_md": stripped,
    }


def verify_quotes(submission_md: str, quotes: list[str]) -> dict[str, Any]:
    norm_sub = _norm_ws(submission_md)
    verified: list[str] = []
    dropped: list[str] = []
    for q in quotes:
        nq = _norm_ws(q)
        if len(nq) >= 5 and norm_sub and nq in norm_sub:
            verified.append(q)
        else:
            dropped.append(q)
    return {
        "ok": len(dropped) == 0,
        "verified_quotes": verified,
        "dropped_unverified_quotes": dropped,
    }


def scrub_and_lint_micro_repair(req: dict[str, Any]) -> dict[str, Any]:
    broken_op = str(req.get("broken_operation") or "").strip()
    repair_demand = str(req.get("repair_demand") or "").strip()
    canonical = str(req.get("canonical_solution") or "").strip()
    blocklist = [str(x).strip() for x in (req.get("blocklist") or []) if str(x).strip()]

    combined = f"{broken_op} {repair_demand}".strip()
    tokens = _ALPHANUM_TOK_RE.findall(combined)
    tok_count = len(tokens)
    word_count = len(combined.split()) if combined else 0

    violations: list[str] = []
    pointer_quality_warnings: list[str] = []
    if broken_op not in _SEVEN_OPS:
        violations.append(f"INVALID_OPERATION:{broken_op or 'EMPTY'}")
    if not repair_demand:
        violations.append("EMPTY_REPAIR_DEMAND")
    if tok_count > 15 or word_count > 15:
        violations.append(f"WORD_BUDGET_VIOLATION:tokens={tok_count},words={word_count}")
    if repair_demand and _VAGUE_POINTER_RE.search(repair_demand):
        msg = "VAGUE_REPAIR_POINTER:name_exact_locus_and_invariant_class"
        pointer_quality_warnings.append(msg)
        violations.append(msg)

    five_gram_leaks: list[str] = []
    if canonical:
        d_toks = [t.lower() for t in re.findall(r"[A-Za-z0-9_]+", combined)]
        c_toks = [t.lower() for t in re.findall(r"[A-Za-z0-9_]+", canonical)]
        if len(d_toks) >= 5 and len(c_toks) >= 5:
            c_5grams = {tuple(c_toks[i : i + 5]) for i in range(len(c_toks) - 4)}
            for i in range(len(d_toks) - 4):
                ng = tuple(d_toks[i : i + 5])
                if ng in c_5grams:
                    five_gram_leaks.append(" ".join(ng))
    if five_gram_leaks:
        violations.append("LEAKED_SOLUTION_NGRAM")

    blocklist_leaks: list[str] = []
    for term in blocklist:
        if term.lower() in combined.lower():
            blocklist_leaks.append(term)
            violations.append(f"LEAKED_LOCKED_CONSTANT:{term}")

    return {
        "ok": len(violations) == 0,
        "broken_operation": broken_op,
        "repair_demand": repair_demand,
        "combined_token_count": tok_count,
        "word_count": word_count,
        "tokens": tokens,
        "five_gram_leaks": five_gram_leaks,
        "blocklist_leaks": blocklist_leaks,
        "pointer_quality_warnings": pointer_quality_warnings,
        "violations": violations,
    }


def _build_calibration_mirror(passed: bool, conf_label: str, archetype: str | None) -> str:
    if passed and conf_label == "high":
        return "Calibrated mastery: high confidence matched a verified derivation/argument—keep anchoring certainty to explicit boundary checks."
    if passed and conf_label == "low":
        return "Underconfident mastery: your reasoning cleared every gatekeeper despite low stated confidence—anchor trust in your verified structural checks."
    if passed:
        return "Solid moderate-confidence pass: reasoning held across all gatekeepers; tighten boundary checks to calibrate upward."
    if conf_label == "high":
        tag = f" ({archetype})" if archetype else ""
        return f"Overconfidence blind spot{tag}: high certainty while a core invariant failed—verify boundary/conservation checks before committing high confidence."
    if conf_label == "low":
        return "Calibrated uncertainty on failure: you accurately sensed a gap—use the locus pointer to isolate and rebuild the broken step on paper."
    tag = f" ({archetype})" if archetype else ""
    return f"Moderate-confidence gap{tag}: test the flagged invariant explicitly before finalizing your next submission."


def bkt_brier_calc(req: dict[str, Any]) -> dict[str, Any]:
    """Compute error-differentiated BKT, misconception archetype, CbKST revocation, Murphy Brier, calibration mirror, and Turn-2 lock."""
    passed = bool(req.get("passed", False))
    prior = float(req.get("prior_mastery", 0.50))
    prior = max(0.01, min(0.99, prior))
    conf_raw = str(req.get("confidence") or "med").strip().lower()
    conf_label = "med" if conf_raw == "medium" else (conf_raw if conf_raw in ("low", "med", "high") else "med")
    conf_map = {"low": 0.35, "med": 0.65, "high": 0.90}
    p_conf = conf_map[conf_label]
    outcome = 1.0 if passed else 0.0
    error_class = str(req.get("error_classification") or ("none" if passed else "conceptual")).strip().lower()
    active_zombie = bool(req.get("active_zombie_premise", False))
    micro_repair_turns = int(req.get("micro_repair_turns", 0))

    raw_arch = str(req.get("misconception_archetype") or "").strip().upper()
    archetype = None if (passed or error_class == "slip") else (raw_arch if raw_arch in _MISCONCEPTION_ARCHETYPES else (raw_arch or "MECHANISM_SKIP"))

    # Murphy 3-component Brier calibration (single-event decomposition + asymmetric HCW penalty)
    brier_score = round((p_conf - outcome) ** 2, 4)
    high_conf_wrong = (conf_label == "high") and (not passed)
    hcw_penalty = 0.25 if high_conf_wrong else 0.0
    base_rate = float(req.get("historical_base_rate", 0.50))
    uncertainty = round(base_rate * (1.0 - base_rate), 4)
    reliability = brier_score
    resolution = round(abs(outcome - base_rate) ** 2, 4)

    review_queue_item: dict[str, Any] | None = None
    cbkst_upset_revocation = False

    if passed:
        p_guess = 0.20
        p_slip = 0.10
        num = prior * (1.0 - p_slip)
        den = num + (1.0 - prior) * p_guess
        posterior = round(min(0.99, num / den + (1.0 - num / den) * 0.15), 4)
    elif error_class == "slip":
        lr = 0.88
        odds = (prior / (1.0 - prior)) * lr
        posterior = round(odds / (1.0 + odds), 4)
    elif error_class == "procedural":
        p_fail_given_mastery = 0.25
        num = prior * p_fail_given_mastery
        den = num + (1.0 - prior) * 0.75
        posterior = round(max(0.05, num / den), 4)
        review_queue_item = {
            "priority": 2,
            "due_hours": 12,
            "reason": "PROCEDURAL_DRILL",
            "misconception_archetype": archetype,
        }
    else:
        p_fail_pen = 0.35 if (high_conf_wrong or active_zombie) else 0.20
        posterior = round(max(0.02, prior * (1.0 - p_fail_pen) * 0.65), 4)
        cbkst_upset_revocation = True
        review_queue_item = {
            "priority": 1,
            "due_hours": 24,
            "reason": "HIGH_CONFIDENCE_WRONG_CONCEPTUAL" if high_conf_wrong else "CONCEPTUAL_DEBT",
            "misconception_archetype": archetype,
        }

    remediation_locked = (not passed) and (micro_repair_turns >= 2)
    next_phase = (
        "POST_MORTEM"
        if passed
        else ("REMEDIATION_LOCKED" if remediation_locked else "MICRO_REPAIR")
    )
    calibration_mirror = _build_calibration_mirror(passed, conf_label, archetype)

    return {
        "ok": True,
        "passed": passed,
        "error_classification": "none" if passed else error_class,
        "misconception_archetype": archetype,
        "prior_mastery": prior,
        "posterior_mastery": posterior,
        "cbkst_upset_revocation": cbkst_upset_revocation,
        "high_confidence_wrong": high_conf_wrong,
        "calibration_mirror": calibration_mirror,
        "brier": {
            "confidence_label": conf_label,
            "confidence_prob": p_conf,
            "outcome": outcome,
            "brier_score": brier_score,
            "reliability": reliability,
            "resolution": resolution,
            "uncertainty": uncertainty,
            "hcw_penalty": hcw_penalty,
        },
        "review_queue_item": review_queue_item,
        "micro_repair_turns": micro_repair_turns,
        "remediation_locked": remediation_locked,
        "remediation_prescription_required": remediation_locked,
        "next_phase": next_phase,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Nalanda Cold Grader v4.1 CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for cmd_name in (
        "preflight-and-sanitize",
        "verify-hmac",
        "scrub-and-lint-micro-repair",
        "bkt-brier-calc",
    ):
        p = sub.add_parser(cmd_name)
        p.add_argument("--json", default=None)
        p.add_argument("--file", default=None)

    p_ap = sub.add_parser("audit-proof")
    p_ap.add_argument("--submission", required=True)

    p_vq = sub.add_parser("verify-quotes")
    p_vq.add_argument("--submission", required=True)
    p_vq.add_argument("--quotes-json", required=True)

    args = parser.parse_args(argv)
    if args.cmd == "preflight-and-sanitize":
        res = preflight_and_sanitize(_load_json(args.json, args.file))
    elif args.cmd == "verify-hmac":
        res = verify_hmac(_load_json(args.json, args.file))
    elif args.cmd == "audit-proof":
        res = audit_proof(args.submission)
    elif args.cmd == "verify-quotes":
        res = verify_quotes(args.submission, json.loads(args.quotes_json))
    elif args.cmd == "scrub-and-lint-micro-repair":
        res = scrub_and_lint_micro_repair(_load_json(args.json, args.file))
    elif args.cmd == "bkt-brier-calc":
        res = bkt_brier_calc(_load_json(args.json, args.file))
    else:
        return 1

    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
