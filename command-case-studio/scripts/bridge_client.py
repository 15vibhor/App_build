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

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

try:
    import engine_core
except ImportError:
    engine_core = None  # type: ignore[assignment]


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
    timeout: float = 15.0,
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
    if engine_core is not None:
        res = engine_core.lint_krishna_response(req)
        res["bridge_checked"] = False
        return res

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


def _offline_quant_fallback(payload: dict[str, Any]) -> dict[str, Any]:
    """Deterministic local SymPy fallback for `quant-verify` when laptop Bridge is offline."""
    if engine_core is None:
        return {"ok": False, "bridge_unreachable": True, "error": "engine_core unavailable"}
    mode = str(payload.get("mode") or "conservation").strip().lower()
    if mode == "conservation":
        res = engine_core.verify_conservation(payload)
    elif mode == "equivalence":
        res = engine_core.verify_equivalence(payload)
    else:
        res = {"ok": False, "passed": False, "error": f"Unsupported offline quant mode: {mode}"}
    res["bridge_checked"] = False
    return res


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
            res = _offline_quant_fallback(payload)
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
