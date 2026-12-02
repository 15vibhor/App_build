#!/usr/bin/env python3
"""Shared deterministic CLI client for Nalanda Knowledge Bridge v0.2.0 (`bridge_client.py`).

Bundled in all 5 Nalanda skills (`nalanda-orchestrator`, `nalanda-socratic-tutor`,
`command-case-studio`, `nalanda-news-conundrum`, `nalanda-cold-grader`).
Provides zero-switchboard HTTP transport with authenticated Bearer headers and
deterministic offline fallbacks for `lint-response` and `quant-verify`.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


def _resolve_bridge_config() -> tuple[str, str]:
    url = (os.environ.get("NALANDA_BRIDGE_URL") or "http://127.0.0.1:8787").strip().rstrip("/")
    token = (os.environ.get("NALANDA_BRIDGE_TOKEN") or "").strip()
    if not token:
        for cand in (
            Path.cwd() / "data" / ".bridge_secret",
            Path(__file__).resolve().parents[1] / "data" / ".bridge_secret",
        ):
            if cand.is_file():
                token = cand.read_text(encoding="utf-8").strip()
                if token:
                    break
    return url, token


def _http_call(
    method: str,
    path: str,
    payload: dict[str, Any] | None = None,
    timeout: float = 5.0,
) -> tuple[int, dict[str, Any]]:
    base_url, token = _resolve_bridge_config()
    full_url = f"{base_url}{path}"
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(full_url, data=data, headers=headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, (json.loads(raw) if raw else {"ok": True})
    except urllib.error.HTTPError as exc:
        raw_err = exc.read().decode("utf-8", errors="ignore")
        try:
            parsed = json.loads(raw_err)
        except Exception:
            parsed = {"detail": raw_err or str(exc)}
        return exc.code, {"ok": False, "http_status": exc.code, **parsed}
    except Exception as exc:
        return 0, {"ok": False, "bridge_unreachable": True, "error": str(exc)}


def _load_json_arg(json_str: str | None, file_path: str | None) -> dict[str, Any]:
    if file_path:
        return json.loads(Path(file_path).read_text(encoding="utf-8"))
    if json_str:
        return json.loads(json_str)
    return {}


def _offline_lint_fallback(req: dict[str, Any]) -> dict[str, Any]:
    """Deterministic local fallback for `lint-response` when laptop Bridge is offline."""
    draft = str(req.get("draft") or "").strip()
    broken_op = str(req.get("broken_operation") or "").strip()
    repair_dem = str(req.get("repair_demand") or "").strip()
    if not draft and (broken_op or repair_dem):
        draft = f"{broken_op}: {repair_dem}".strip(": ")
    phase = str(req.get("phase") or "INQUIRY").strip().upper()
    learner = str(req.get("learner_text") or "").strip()
    min_w = int(req.get("min_words", 60))
    max_w = int(req.get("max_words", 140))

    violations: list[str] = []
    quotes = [m.group(1) or m.group(2) or "" for m in re.finditer(r'"([^"\n]*)"|“([^”\n]*)”', draft)]
    unquoted = re.sub(r'"[^"\n]*"|“[^”\n]*”', " ", draft)
    q_cnt = unquoted.count("?")
    w_cnt = len(draft.split()) if draft else 0
    combined = f"{broken_op} {repair_dem}".strip() if (broken_op or repair_dem) else draft
    tok_cnt = len(re.findall(r"[A-Za-z0-9_]+|[=<>!]+", combined))

    if re.search(r"\b(great|good|excellent|fair)\s+(point|catch|call|job|enough)\b|\byou(?:'re| are)\s+right\b", unquoted, re.I):
        violations.append("CAPITULATION_MARKER")
    if re.search(r"\b(TAM|SAM|SOM|EBITDA|SWOT|Porter'?s\s+5\s+Forces|SaaS|coffee\s+shop)\b", unquoted, re.I):
        violations.append("MBA_TROPE")
    if phase in {"STRUCTURE_LINT", "INQUIRY", "CURVEBALL_PIVOT", "CROSS_EXAM", "SPARRING", "SOCRATIC", "DISPUTATIO"}:
        if q_cnt != 1:
            violations.append("QUESTION_COUNT_MISMATCH")
        norm_l = re.sub(r"\s+", " ", learner).lower()
        if len(norm_l) >= 5 and not any(len(q.strip()) >= 4 and re.sub(r"\s+", " ", q).strip().lower() in norm_l for q in quotes):
            violations.append("MISSING_LEARNER_ANCHOR")
        if w_cnt < min_w or w_cnt > max_w:
            violations.append("WORD_BUDGET_VIOLATION")
        if re.search(r"(?:^|[.!?]\s+)(?:why\s+(?:do|did|would|is|are|should)\b|can\s+you\s+explain\s+why\b)", unquoted, re.I):
            violations.append("ROBOTIC_WHY_QUESTION")
    elif phase == "MICRO_REPAIR":
        if w_cnt > 15 or tok_cnt > 15:
            violations.append("WORD_BUDGET_VIOLATION")
        canonical = str(req.get("canonical_solution") or "").strip()
        if canonical:
            d_toks = [t.lower() for t in re.findall(r"[A-Za-z0-9_]+", combined)]
            c_toks = [t.lower() for t in re.findall(r"[A-Za-z0-9_]+", canonical)]
            if len(d_toks) >= 5 and len(c_toks) >= 5:
                c_5grams = {tuple(c_toks[i : i + 5]) for i in range(len(c_toks) - 4)}
                if any(tuple(d_toks[i : i + 5]) in c_5grams for i in range(len(d_toks) - 4)):
                    violations.append("LEAKED_SOLUTION_NGRAM")
        for term in req.get("blocklist") or []:
            t = str(term).strip()
            if t and t.lower() in combined.lower():
                violations.append(f"LEAKED_LOCKED_CONSTANT:{t}")

    last_m = str(req.get("last_active_move") or "").strip().upper()
    curr_m = str(req.get("current_move") or "").strip().upper()
    if last_m and curr_m and last_m == curr_m:
        violations.append("REPEATED_ACTIVE_MOVE")

    return {
        "ok": len(violations) == 0,
        "bridge_checked": False,
        "violations": violations,
        "word_count": w_cnt,
        "combined_token_count": tok_cnt,
        "question_count": q_cnt,
    }


def _offline_quant_verify_fallback(req: dict[str, Any]) -> dict[str, Any]:
    """Deterministic local SymPy fallback for `quant-verify` when laptop Bridge is offline."""
    try:
        import sympy as sp
        from sympy.parsing.sympy_parser import (
            implicit_multiplication_application,
            parse_expr,
            standard_transformations,
        )
    except Exception as exc:
        return {"ok": False, "bridge_checked": False, "error": f"SymPy unavailable: {exc}"}

    transforms = standard_transformations + (implicit_multiplication_application,)
    mode = str(req.get("mode") or "equivalence").strip().lower()

    def _parse(expr_str: str, local_dict: dict[str, Any] | None = None):
        cleaned = str(expr_str).replace("^", "**").strip()
        return parse_expr(cleaned, local_dict=local_dict or {}, transformations=transforms)

    if mode == "conservation":
        budget = float(req.get("budget", req.get("capacity", 0.0)))
        unit = str(req.get("unit") or "units")
        allocations = req.get("allocations") or req.get("rows") or []
        total_used = 0.0
        violations: list[str] = []
        for item in allocations:
            val = float(item.get("amount", item.get("usage", item.get("value", 0.0))))
            if val < 0:
                violations.append(f"NEGATIVE_ALLOCATION:{item.get('name', 'unnamed')}")
            total_used += val
        if total_used > budget + 1e-9:
            violations.append(f"CONSERVATION_BUDGET_EXCEEDED:{total_used:.2f}>{budget:.2f} {unit}")

        # Optional sweep-line concurrency check for timed intervals
        events: list[tuple[float, int, float]] = []
        for item in allocations:
            if "start" in item and "end" in item:
                s_t = float(item["start"])
                e_t = float(item["end"])
                demand = float(item.get("concurrency", item.get("amount", 0.0)))
                if e_t < s_t:
                    violations.append(f"INVALID_INTERVAL:{item.get('name', 'unnamed')}")
                else:
                    events.append((s_t, 1, demand))
                    events.append((e_t, 0, -demand))
        peak_concurrency = 0.0
        if events:
            events.sort(key=lambda x: (x[0], x[1]))
            curr = 0.0
            for _, _, delta in events:
                curr += delta
                peak_concurrency = max(peak_concurrency, curr)
            max_conc = req.get("max_concurrency")
            if max_conc is not None and peak_concurrency > float(max_conc) + 1e-9:
                violations.append(f"PEAK_CONCURRENCY_EXCEEDED:{peak_concurrency:.2f}>{float(max_conc):.2f}")

        claimed_buffer = req.get("claimed_buffer")
        actual_buffer = round(budget - total_used, 4)
        if claimed_buffer is not None and abs(float(claimed_buffer) - actual_buffer) > 1e-3:
            violations.append(f"PROSE_TABLE_BUFFER_MISMATCH:claimed={claimed_buffer},actual={actual_buffer}")

        passed = len(violations) == 0
        return {
            "ok": True,
            "bridge_checked": False,
            "mode": "conservation",
            "passed": passed,
            "status": "VERIFIED" if passed else "REFUTED",
            "budget": budget,
            "total_used": round(total_used, 4),
            "actual_buffer": actual_buffer,
            "peak_concurrency": round(peak_concurrency, 4) if events else None,
            "unit": unit,
            "violations": violations,
        }

    if mode in ("marginal_eq", "claims"):
        sub_type = str(req.get("claim_type") or ("MARGINAL_EQ" if mode == "marginal_eq" else "EQUATION")).strip().upper()
        if sub_type == "MARGINAL_EQ":
            var_name = str(req.get("variable") or "q")
            q = sp.Symbol(var_name, real=True)
            tr = _parse(str(req.get("tr_expr") or req.get("TR") or "0"), {var_name: q})
            tc = _parse(str(req.get("tc_expr") or req.get("TC") or "0"), {var_name: q})
            profit = sp.expand(tr - tc)
            foc = sp.diff(profit, q)
            soc = sp.diff(foc, q)
            claimed_q = req.get("claimed_q", req.get("q_star"))
            roots = sp.solve(sp.Eq(foc, 0), q)
            soc_val = soc.subs(q, float(claimed_q)) if claimed_q is not None else soc
            soc_num = float(sp.N(soc_val)) if getattr(soc_val, "is_number", False) else None
            foc_at_q = float(sp.N(foc.subs(q, float(claimed_q)))) if claimed_q is not None else None
            is_foc_zero = foc_at_q is not None and abs(foc_at_q) < 1e-6
            is_strict_max = soc_num is not None and soc_num < 0
            passed = bool(is_foc_zero and is_strict_max)
            reason = (
                "Strict profit maximum verified (FOC=0, d^2Pi/dq^2 < 0)."
                if passed
                else (
                    f"No strict profit maximum: d^2(Pi)/d{var_name}^2 = {soc_num:+.4g} >= 0 (profit minimum or inflection, not maximum)."
                    if is_foc_zero and soc_num is not None and soc_num >= 0
                    else f"FOC not satisfied at {var_name}={claimed_q} (dPi/d{var_name}={foc_at_q})."
                )
            )
            return {
                "ok": True,
                "bridge_checked": False,
                "mode": "marginal_eq",
                "passed": passed,
                "status": "VERIFIED" if passed else "REFUTED",
                "profit_expr": str(profit),
                "foc_expr": str(foc),
                "soc_expr": str(soc),
                "foc_roots": [str(r) for r in roots],
                "claimed_q": claimed_q,
                "soc_at_claimed_q": soc_num,
                "reason": reason,
            }

        if sub_type == "EQUATION":
            lhs = _parse(str(req.get("lhs") or "0"))
            rhs = _parse(str(req.get("rhs") or "0"))
            diff = sp.simplify(lhs - rhs)
            passed = diff == 0
            return {
                "ok": True,
                "bridge_checked": False,
                "mode": "claims",
                "claim_type": "EQUATION",
                "passed": passed,
                "status": "VERIFIED" if passed else "REFUTED",
                "simplified_diff": str(diff),
            }

    if mode == "equivalence":
        expr_a = _parse(str(req.get("learner_expr") or req.get("expr_a") or "0"))
        expr_b = _parse(str(req.get("canonical_expr") or req.get("expr_b") or "0"))
        diff = sp.simplify(expr_a - expr_b)
        passed = diff == 0
        return {
            "ok": True,
            "bridge_checked": False,
            "mode": "equivalence",
            "passed": passed,
            "status": "VERIFIED" if passed else "REFUTED",
            "simplified_diff": str(diff),
        }

    if mode == "proof_steps":
        # Delegate to local cold_grader_cli.audit_proof if available
        submission = str(req.get("submission_md") or req.get("proof") or "")
        holes: list[str] = []
        if re.search(r"\(\s*a\s*\+\s*b\s*\)\s*(?:\^|\*\*)\s*2\s*=\s*a\s*(?:\^|\*\*)\s*2\s*\+\s*b\s*(?:\^|\*\*)\s*2", submission, re.I):
            holes.append("FALSE_INTERMEDIATE_LEMMA:FRESHMAN_DREAM")
        if re.search(r"\(\s*\\?sum[^)]+\)\s*(?:\^|\*\*)\s*2", submission, re.I) and not re.search(r"sum\s+u_i\s*(?:\^|\*\*)\s*2", submission, re.I):
            holes.append("FALSE_INTERMEDIATE_LEMMA:SQUARE_OF_SUM_EQUALS_SUM_OF_SQUARES")
        divides_v = bool(
            re.search(
                r"(?:/|\\frac\s*\{[^}]+\}\s*\{|divid(?:e|ing)\s+(?:both\s+sides\s+)?by)\s*(?:\\?\|\\?\|?\s*v\s*\\?\|\\?\|?(?:\^2)?|\\lVert\s*v\s*\\rVert(?:\^2)?|v\^2|sum\s+v_i\^2)",
                submission,
                re.I,
            )
        )
        zero_guard = bool(
            re.search(
                r"(?:!=\s*0|\\neq\s*0|not\s+equal\s+to\s+zero|non-?zero|if\s+[a-zA-Z_|\\]+\s*=\s*0|case\s+[a-zA-Z_|\\]+\s*=\s*0|when\s+v\s*=\s*0)",
                submission,
                re.I,
            )
        )
        if divides_v and not zero_guard:
            holes.append("UNCHECKED_ZERO_DIVISOR:v=0")
        passed = len(holes) == 0
        return {
            "ok": True,
            "bridge_checked": False,
            "mode": "proof_steps",
            "passed": passed,
            "status": "VERIFIED" if passed else "REFUTED",
            "holes": holes,
        }

    return {"ok": False, "bridge_checked": False, "error": f"Unsupported offline quant-verify mode: {mode}"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Nalanda Bridge v0.2.0 Shared CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("health")

    p_route = sub.add_parser("route")
    p_route.add_argument("--unit-id", default="")
    p_route.add_argument("--requested-mode", default="")

    p_next = sub.add_parser("curriculum-next")
    p_next.add_argument("--limit", type=int, default=10)

    p_sync = sub.add_parser("sync-excel")
    p_sync.add_argument("--xlsx-path", default="")

    p_exp = sub.add_parser("export-sheet")
    p_exp.add_argument("--write-excel", default="true")

    for json_cmd in (
        "study-pack-save",
        "corpus-search",
        "corpus-ingest",
        "session-state-upsert",
        "session-rubric-seal",
        "lint-response",
        "quant-verify",
        "case-seal",
        "progress-complete",
        "obsidian-sync",
    ):
        pj = sub.add_parser(json_cmd)
        pj.add_argument("--json", default=None)
        pj.add_argument("--file", default=None)

    p_sp_get = sub.add_parser("study-pack-get")
    p_sp_get.add_argument("--unit-id", required=True)

    p_ss_get = sub.add_parser("session-state-get")
    p_ss_get.add_argument("--session-id", required=True)

    p_s_seal = sub.add_parser("session-sealed")
    p_s_seal.add_argument("--session-id", required=True)
    p_s_seal.add_argument("--sealed-file", default="")

    p_tp = sub.add_parser("turn-plan")
    p_tp.add_argument("--session-id", required=True)
    p_tp.add_argument("--json", default=None)
    p_tp.add_argument("--file", default=None)

    for case_cmd in ("case-public", "case-trigger-pivot", "case-return-to-inquiry", "case-concede", "case-sealed"):
        pc = sub.add_parser(case_cmd)
        pc.add_argument("--case-id", required=True)
        pc.add_argument("--sealed-file", default="")

    for case_json_cmd in ("case-unlock-fact", "steelman-pin", "steelman-evaluate"):
        pcj = sub.add_parser(case_json_cmd)
        pcj.add_argument("--case-id", required=True)
        pcj.add_argument("--json", default=None)
        pcj.add_argument("--file", default=None)

    p_pdeal = sub.add_parser("puzzle-deal")
    p_pdeal.add_argument("--topic", default="")
    p_pdeal.add_argument("--collection", default="")
    p_pdeal.add_argument("--unit-id", default="")
    p_pdeal.add_argument("--session-id", default="")
    p_pdeal.add_argument("--count", type=int, default=1)
    p_pdeal.add_argument("--require-visual", action="store_true")

    p_pimg = sub.add_parser("puzzle-image")
    p_pimg.add_argument("--puzzle-id", required=True)
    p_pimg.add_argument("--img-idx", type=int, default=0)
    p_pimg.add_argument("--out-file", default="")

    p_pclue = sub.add_parser("puzzle-clue")
    p_pclue.add_argument("--puzzle-id", required=True)
    p_pclue.add_argument("--attempt-summary", required=True)

    p_pver = sub.add_parser("puzzle-verify")
    p_pver.add_argument("--puzzle-id", required=True)
    p_pver.add_argument("--json", default=None)
    p_pver.add_argument("--file", default=None)

    p_rq = sub.add_parser("review-queue")
    p_rq.add_argument("--status", default="pending")
    p_rq.add_argument("--origin-mode", default="")

    sub.add_parser("telemetry-summary")

    args = parser.parse_args(argv)
    cmd = args.cmd

    if cmd == "health":
        code, res = _http_call("GET", "/health")
    elif cmd == "route":
        qs = urllib.parse.urlencode({k: v for k, v in [("unit_id", args.unit_id), ("requested_mode", args.requested_mode)] if v})
        code, res = _http_call("GET", f"/v1/session/route?{qs}" if qs else "/v1/session/route")
    elif cmd == "curriculum-next":
        code, res = _http_call("GET", f"/v1/curriculum/next?limit={args.limit}")
    elif cmd == "sync-excel":
        body = {"xlsx_path": args.xlsx_path} if args.xlsx_path else {}
        code, res = _http_call("POST", "/v1/curriculum/sync-excel", body)
    elif cmd == "export-sheet":
        code, res = _http_call("GET", f"/v1/curriculum/export-sheet?write_excel={args.write_excel}")
    elif cmd == "study-pack-save":
        code, res = _http_call("POST", "/v1/study-pack/save", _load_json_arg(args.json, args.file))
    elif cmd == "study-pack-get":
        code, res = _http_call("GET", f"/v1/study-pack/{urllib.parse.quote(args.unit_id)}")
    elif cmd == "corpus-search":
        code, res = _http_call("POST", "/v1/corpus/search", _load_json_arg(args.json, args.file))
    elif cmd == "corpus-ingest":
        code, res = _http_call("POST", "/v1/corpus/ingest", _load_json_arg(args.json, args.file))
    elif cmd == "session-state-upsert":
        code, res = _http_call("POST", "/v1/session/state/upsert", _load_json_arg(args.json, args.file))
    elif cmd == "session-state-get":
        code, res = _http_call("GET", f"/v1/session/{urllib.parse.quote(args.session_id)}/state")
    elif cmd == "turn-plan":
        code, res = _http_call("POST", f"/v1/session/{urllib.parse.quote(args.session_id)}/turn-plan", _load_json_arg(args.json, args.file))
    elif cmd == "session-rubric-seal":
        code, res = _http_call("POST", "/v1/session/rubric/seal", _load_json_arg(args.json, args.file))
    elif cmd == "session-sealed":
        code, res = _http_call("GET", f"/v1/session/{urllib.parse.quote(args.session_id)}/sealed")
        if code == 0 and args.sealed_file and Path(args.sealed_file).is_file():
            res = json.loads(Path(args.sealed_file).read_text(encoding="utf-8"))
            code = 200
    elif cmd == "lint-response":
        payload = _load_json_arg(args.json, args.file)
        code, res = _http_call("POST", "/v1/lint-response", payload)
        if code == 0:
            res = _offline_lint_fallback(payload)
            code = 200 if res["ok"] else 400
        else:
            res["bridge_checked"] = True
    elif cmd == "quant-verify":
        payload = _load_json_arg(args.json, args.file)
        code, res = _http_call("POST", "/v1/quant/verify", payload)
        if code == 0:
            res = _offline_quant_verify_fallback(payload)
            code = 200 if res.get("ok") else 400
        else:
            res["bridge_checked"] = True
    elif cmd == "case-seal":
        code, res = _http_call("POST", "/v1/case/seal", _load_json_arg(args.json, args.file))
    elif cmd == "case-public":
        code, res = _http_call("GET", f"/v1/case/{urllib.parse.quote(args.case_id)}/public")
    elif cmd == "case-unlock-fact":
        code, res = _http_call("POST", f"/v1/case/{urllib.parse.quote(args.case_id)}/unlock-fact", _load_json_arg(args.json, args.file))
    elif cmd == "case-trigger-pivot":
        code, res = _http_call("POST", f"/v1/case/{urllib.parse.quote(args.case_id)}/trigger-pivot", {})
    elif cmd == "case-return-to-inquiry":
        code, res = _http_call("POST", f"/v1/case/{urllib.parse.quote(args.case_id)}/return-to-inquiry", {})
    elif cmd == "case-concede":
        code, res = _http_call("POST", f"/v1/case/{urllib.parse.quote(args.case_id)}/concede", {})
    elif cmd == "case-sealed":
        code, res = _http_call("GET", f"/v1/case/{urllib.parse.quote(args.case_id)}/sealed")
        if code == 0 and args.sealed_file and Path(args.sealed_file).is_file():
            res = json.loads(Path(args.sealed_file).read_text(encoding="utf-8"))
            code = 200
    elif cmd == "steelman-pin":
        code, res = _http_call("POST", f"/v1/case/{urllib.parse.quote(args.case_id)}/steelman/pin", _load_json_arg(args.json, args.file))
    elif cmd == "steelman-evaluate":
        code, res = _http_call("POST", f"/v1/case/{urllib.parse.quote(args.case_id)}/steelman/evaluate", _load_json_arg(args.json, args.file))
    elif cmd == "puzzle-deal":
        qs = urllib.parse.urlencode(
            {
                "topic": args.topic,
                "source_collection": args.collection,
                "unit_id": args.unit_id,
                "session_id": args.session_id,
                "count": args.count,
                "require_visual": "true" if args.require_visual else "false",
            }
        )
        code, res = _http_call("GET", f"/v1/puzzles/deal?{qs}")
    elif cmd == "puzzle-image":
        code, res = _http_call("GET", f"/v1/puzzles/{urllib.parse.quote(args.puzzle_id)}/image/{args.img_idx}")
        if code == 200 and args.out_file and res.get("base64_data"):
            Path(args.out_file).write_bytes(base64.b64decode(res["base64_data"]))
            res["saved_to"] = args.out_file
    elif cmd == "puzzle-clue":
        code, res = _http_call("POST", f"/v1/puzzles/{urllib.parse.quote(args.puzzle_id)}/clue", {"attempt_summary": args.attempt_summary})
    elif cmd == "puzzle-verify":
        code, res = _http_call("POST", f"/v1/puzzles/{urllib.parse.quote(args.puzzle_id)}/verify", _load_json_arg(args.json, args.file))
    elif cmd == "progress-complete":
        code, res = _http_call("POST", "/v1/progress/complete", _load_json_arg(args.json, args.file))
    elif cmd == "review-queue":
        qs = urllib.parse.urlencode({k: v for k, v in [("status", args.status), ("origin_mode", args.origin_mode)] if v})
        code, res = _http_call("GET", f"/v1/review-queue?{qs}")
    elif cmd == "telemetry-summary":
        code, res = _http_call("GET", "/v1/telemetry/summary")
    elif cmd == "obsidian-sync":
        code, res = _http_call("POST", "/v1/obsidian/sync", _load_json_arg(args.json, args.file))
    else:
        res = {"ok": False, "error": f"Unknown command {cmd}"}
        code = 400

    print(json.dumps(res, indent=2))
    if code not in (200, 201) or res.get("ok") is False:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
