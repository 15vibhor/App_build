#!/usr/bin/env python3
"""Deterministic SymPy sweep-line conservation engine, 4-layer zombie firewall, and response linter."""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Any

try:
    import sympy as sp
    SYMPY_AVAILABLE = True
except ImportError:
    sp = None
    SYMPY_AVAILABLE = False


# Domain-aware canonical concept map for 4-layer paraphrase-invariant zombie detection
_CONCEPT_SYNONYMS: dict[str, str] = {
    # Road / wheeled transport
    "truck": "truck", "trucks": "truck", "lorry": "truck", "lorries": "truck",
    "wheeled": "truck", "convoy": "truck", "convoys": "truck", "transport": "truck",
    "freight": "truck", "haul": "truck", "hauler": "truck", "haulers": "truck",
    "vehicle": "truck", "vehicles": "truck", "rig": "truck", "rigs": "truck",
    # Cardinal / directional
    "north": "north", "northern": "north",
    "south": "south", "southern": "south",
    "east": "east", "eastern": "east",
    "west": "west", "western": "west",
    # Causeway / bridge / road
    "causeway": "causeway", "bridge": "causeway", "embankment": "causeway",
    "road": "causeway", "roadway": "causeway", "overpass": "causeway",
    "corridor": "causeway", "highway": "causeway", "viaduct": "causeway",
    # Maritime / barge
    "barge": "barge", "barges": "barge", "ferry": "barge", "ferries": "barge",
    "vessel": "barge", "vessels": "barge", "boat": "barge", "boats": "barge",
    # Aviation / helicopter
    "helicopter": "heli", "helicopters": "heli", "heli": "heli", "helis": "heli",
    "chopper": "heli", "choppers": "heli", "rotorcraft": "heli", "airlift": "heli",
    # Power / thermal / nuclear
    "generator": "generator", "generators": "generator", "diesel": "diesel",
    "turbine": "turbine", "turbines": "turbine", "coolant": "coolant",
    "pump": "pump", "pumps": "pump", "reactor": "reactor", "borehole": "borehole",
    "drill": "drill", "drilling": "drill", "cable": "cable", "subsea": "subsea",
}

_STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "into", "over",
    "across", "using", "via", "our", "all", "are", "was", "were", "will",
    "have", "has", "had", "can", "could", "would", "should", "may", "might",
}

_REPUDIATION_WORDS = (
    "cannot", "can't", "cant", "not", "never", "impossible", "blocked",
    "washed out", "washed-out", "abandon", "abandoned", "repudiate",
    "repudiated", "drop", "dropped", "invalid", "invalidated", "avoid",
    "closed", "zero", "dead", "destroyed", "collapsed", "unusable",
    "offline", "no longer", "ruled out", "scrapped",
)

_MBA_TROPE_RE = re.compile(
    r"\b(TAM|SAM|SOM|EBITDA|SWOT|Porter'?s\s+5\s+Forces|3Cs|SaaS|coffee\s+shop|burn\s+rate|ARR|MRR)\b",
    re.I,
)

_CAPITULATION_RE = re.compile(
    r"\b(great|good|excellent|fair|smart|brilliant)\s+(point|catch|call|job|enough|analysis|work)\b"
    r"|\byou(?:'re| are)\s+(?:absolutely\s+|completely\s+)?right\b",
    re.I,
)

_EDITORIAL_SHOCK_RE = re.compile(
    r"\b(fatal|unforeseeable|catastrophic|shortsighted|doomed|devastating|disastrous|tragic|crippling)\b",
    re.I,
)


def _canon_tokens(text: str) -> set[str]:
    out: set[str] = set()
    for raw in re.findall(r"[a-z0-9]+", (text or "").lower()):
        if len(raw) < 3 or raw in _STOPWORDS:
            continue
        mapped = _CONCEPT_SYNONYMS.get(raw)
        if mapped:
            out.add(mapped)
        else:
            stem = raw[:-1] if raw.endswith("s") and len(raw) > 4 else raw
            out.add(_CONCEPT_SYNONYMS.get(stem, stem))
    return out


def check_paraphrased_zombies(learner_text: str, tombstones: list[Any]) -> list[str]:
    """4-layer paraphrase-invariant zombie premise detector.

    Layers:
      1. Clause segmentation (splits on punctuation and contrastive conjunctions).
      2. Clause-level repudiation filter (ignores clauses that explicitly reject a dead premise).
      3. Direct normalized substring / tombstone_id match.
      4. Canonical concept-synonym overlap (>= 2 shared concepts AND >= 50% tombstone concept coverage).
    """
    clauses = [
        c.strip()
        for c in re.split(r"[.;!?\n]+|\b(?:while|whereas|although|but|however|since|because)\b", learner_text or "", flags=re.I)
        if c.strip()
    ]
    hits: list[str] = []

    for item in tombstones or []:
        if isinstance(item, dict):
            p_str = str(item.get("premise") or item.get("statement") or "").strip()
            t_id = str(item.get("tombstone_id") or item.get("id") or "").strip()
        else:
            p_str = str(item).strip()
            t_id = ""
        if not p_str:
            continue

        t_set = _canon_tokens(p_str)
        label = f"{t_id}:{p_str}" if t_id else p_str
        p_norm = re.sub(r"\s+", " ", p_str).lower()

        for cl in clauses:
            low = cl.lower()
            if any(re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low) for w in _REPUDIATION_WORDS):
                continue
            cl_norm = re.sub(r"\s+", " ", cl).lower()
            # Layer 3: direct substring match
            if len(p_norm) >= 6 and p_norm in cl_norm:
                if label not in hits:
                    hits.append(label)
                break
            # Layer 4: canonical concept overlap
            c_set = _canon_tokens(cl)
            overlap = t_set & c_set
            if len(overlap) >= 2 and (len(overlap) / max(1, len(t_set))) >= 0.50:
                if label not in hits:
                    hits.append(label)
                break

    return hits


def _to_exact(val: Any) -> Fraction:
    if SYMPY_AVAILABLE:
        r = sp.Rational(str(val))
        return Fraction(int(r.p), int(r.q))
    return Fraction(str(val))


def verify_conservation(payload: dict[str, Any]) -> dict[str, Any]:
    """Closed-world SymPy sweep-line conservation physics verifier."""
    world_inventory = payload.get("world_inventory") or {}
    active_boundaries = payload.get("active_boundaries") or {}
    active_tombstones = payload.get("active_tombstones") or []
    allocations = payload.get("allocations") or []
    constraints = payload.get("constraints") or []

    violations: list[dict[str, Any]] = []
    violation_codes: list[str] = []

    def add_violation(code: str, detail: str) -> None:
        if code not in violation_codes:
            violation_codes.append(code)
        violations.append({"code": code, "detail": detail})

    if not allocations:
        add_violation("EMPTY_ALLOCATIONS", "No resource allocation rows were supplied.")
        return {
            "ok": True,
            "passed": False,
            "sympy_verified": SYMPY_AVAILABLE,
            "violation_codes": violation_codes,
            "violations": violations,
            "peak_concurrency": {},
            "totals": {},
        }

    time_window = active_boundaries.get("time_window_hours")
    time_window_f = _to_exact(time_window) if time_window is not None else None
    fuel_budget = active_boundaries.get("fuel_budget")
    fuel_budget_f = _to_exact(fuel_budget) if fuel_budget is not None else None
    target_output = active_boundaries.get("target_output") or active_boundaries.get("target_evacuees")
    target_output_f = _to_exact(target_output) if target_output is not None else None

    # Build sweep-line events per asset: (time, delta_qty)
    events_by_asset: dict[str, list[tuple[Fraction, Fraction]]] = {}
    total_fuel = Fraction(0)
    total_output = Fraction(0)

    for idx, row in enumerate(allocations):
        asset_id = str(row.get("asset_id") or "").strip()
        if asset_id not in world_inventory:
            add_violation("UNKNOWN_ASSET", f"Row {idx}: asset '{asset_id}' is not in closed-world inventory.")
            continue

        spec = world_inventory[asset_id]
        try:
            qty = _to_exact(row.get("quantity", 0))
            start_h = _to_exact(row.get("start_hour", 0))
            end_h = _to_exact(row.get("end_hour", 0))
        except Exception as exc:
            add_violation("INVALID_NUMERIC_VALUE", f"Row {idx} ({asset_id}): {exc}")
            continue

        if qty <= 0:
            add_violation("NEGATIVE_OR_ZERO_QUANTITY", f"Row {idx} ({asset_id}): quantity {qty} must be > 0.")
        if start_h < 0 or end_h <= start_h:
            add_violation("INVALID_TIME_INTERVAL", f"Row {idx} ({asset_id}): invalid interval [{start_h}, {end_h}].")
        if time_window_f is not None and end_h > time_window_f:
            add_violation(
                "TIME_WINDOW_EXCEEDED",
                f"Row {idx} ({asset_id}): end_hour {float(end_h)} exceeds active window {float(time_window_f)} hr.",
            )

        # Tombstone check on corridor/route/notes
        route_text = " ".join(
            str(row.get(k) or "") for k in ("corridor", "route", "asset_id", "notes", "tombstone_id")
        ).strip()
        if active_tombstones and route_text:
            for tomb in active_tombstones:
                t_str = str(tomb.get("tombstone_id") or tomb.get("premise") or "") if isinstance(tomb, dict) else str(tomb)
                if t_str and t_str.lower() in route_text.lower():
                    add_violation("TOMBSTONE_VIOLATION", f"Row {idx} ({asset_id}) uses tombstoned element '{t_str}'.")
            if check_paraphrased_zombies(route_text, active_tombstones):
                add_violation("TOMBSTONE_VIOLATION", f"Row {idx} ({asset_id}) resurrects invalidated premise in '{route_text}'.")

        # Cycle & capacity math
        cycle_h = _to_exact(spec["cycle_hours"]) if spec.get("cycle_hours") is not None else None
        cycles_val = row.get("cycles")
        if cycles_val is not None:
            cycles_f = _to_exact(cycles_val)
            if cycle_h is not None and cycles_f * cycle_h > (end_h - start_h):
                add_violation(
                    "CYCLE_TIME_EXCEEDED",
                    f"Row {idx} ({asset_id}): {float(cycles_f)} cycles * {float(cycle_h)} hr > window {float(end_h - start_h)} hr.",
                )
        elif cycle_h is not None and cycle_h > 0:
            cycles_f = Fraction(int((end_h - start_h) // cycle_h))
        else:
            cycles_f = Fraction(1)

        if row.get("output") is not None:
            row_out = _to_exact(row["output"])
        elif spec.get("capacity_per_cycle") is not None:
            row_out = qty * cycles_f * _to_exact(spec["capacity_per_cycle"])
        else:
            row_out = Fraction(0)
        total_output += row_out

        if row.get("fuel_used") is not None:
            total_fuel += _to_exact(row["fuel_used"])
        elif spec.get("fuel_per_cycle") is not None:
            total_fuel += qty * cycles_f * _to_exact(spec["fuel_per_cycle"])

        events_by_asset.setdefault(asset_id, []).append((start_h, qty))
        events_by_asset.setdefault(asset_id, []).append((end_h, -qty))

    # Exact sweep-line peak concurrency per asset (end events processed before start events at same timestamp)
    peak_concurrency: dict[str, dict[str, Any]] = {}
    for asset_id, evs in events_by_asset.items():
        evs.sort(key=lambda x: (x[0], x[1]))  # negative deltas (-qty) come before positive (+qty) at identical t
        current = Fraction(0)
        peak = Fraction(0)
        peak_window: list[float] | None = None
        i = 0
        while i < len(evs):
            t = evs[i][0]
            while i < len(evs) and evs[i][0] == t:
                current += evs[i][1]
                i += 1
            if current > peak:
                peak = current
                next_t = evs[i][0] if i < len(evs) else t
                peak_window = [float(t), float(next_t)]

        avail = _to_exact(world_inventory[asset_id].get("available_quantity", 0))
        peak_concurrency[asset_id] = {
            "peak_used": float(peak),
            "available_quantity": float(avail),
            "peak_window": peak_window,
            "overallocated": peak > avail,
        }
        if peak > avail:
            add_violation(
                "ASSET_OVERALLOCATION",
                f"Asset '{asset_id}' peak concurrent usage is {float(peak)} > available {float(avail)} during t={peak_window}.",
            )

    if fuel_budget_f is not None and total_fuel > fuel_budget_f:
        add_violation(
            "CONSUMABLE_EXHAUSTED",
            f"Total fuel/consumable used ({float(total_fuel)}) exceeds budget ({float(fuel_budget_f)}).",
        )

    if target_output_f is not None and total_output < target_output_f:
        add_violation(
            "OUTPUT_SHORTFALL",
            f"Total achieved output ({float(total_output)}) is below required target ({float(target_output_f)}).",
        )

    # Check custom constraints if supplied
    for c in constraints:
        if isinstance(c, dict) and c.get("type") == "max_fuel" and c.get("limit") is not None:
            lim = _to_exact(c["limit"])
            if total_fuel > lim:
                add_violation("CONSUMABLE_EXHAUSTED", f"Fuel {float(total_fuel)} > constraint limit {float(lim)}.")

    return {
        "ok": True,
        "passed": len(violation_codes) == 0,
        "sympy_verified": SYMPY_AVAILABLE,
        "violation_codes": violation_codes,
        "violations": violations,
        "peak_concurrency": peak_concurrency,
        "totals": {
            "total_output": float(total_output),
            "target_output": float(target_output_f) if target_output_f is not None else None,
            "total_fuel": float(total_fuel),
            "fuel_budget": float(fuel_budget_f) if fuel_budget_f is not None else None,
        },
    }


def verify_equivalence(payload: dict[str, Any]) -> dict[str, Any]:
    """Symbolic equivalence check via SymPy."""
    if not SYMPY_AVAILABLE:
        return {"ok": False, "passed": False, "error": "SymPy not installed"}
    expr_a = str(payload.get("expr_a") or "").replace("$", "").replace(",", "").strip()
    expr_b = str(payload.get("expr_b") or "").replace("$", "").replace(",", "").strip()
    try:
        sa = sp.sympify(expr_a)
        sb = sp.sympify(expr_b)
        diff = sp.simplify(sa - sb)
        passed = diff == 0
        return {"ok": True, "passed": bool(passed), "sympy_verified": True, "diff": str(diff)}
    except Exception as exc:
        return {"ok": False, "passed": False, "error": str(exc)}


def _word_ngrams(text: str, n: int = 5) -> set[tuple[str, ...]]:
    toks = re.findall(r"[a-z0-9]+", (text or "").lower())
    if len(toks) < n:
        return set()
    return {tuple(toks[i : i + n]) for i in range(len(toks) - n + 1)}


def lint_krishna_response(req: dict[str, Any]) -> dict[str, Any]:
    """Deterministic pre-send lint gate for all Krishna turns and MICRO_REPAIR outputs."""
    draft = str(req.get("draft") or "").strip()
    broken_op = str(req.get("broken_operation") or "").strip()
    repair_dem = str(req.get("repair_demand") or "").strip()
    if not draft and (broken_op or repair_dem):
        draft = f"{broken_op}: {repair_dem}".strip(": ")

    phase = str(req.get("phase") or "INQUIRY").strip().upper()
    learner = str(req.get("learner_text") or "").strip()
    min_w = int(req.get("min_words", 60))
    max_w = int(req.get("max_words", 140))

    sealed_constants = req.get("sealed_constants") or []
    locked_exhibit_ids = req.get("locked_exhibit_ids") or []
    solution_text = str(req.get("canonical_solution_text") or "")

    violations: list[str] = []
    quotes = [m.group(1) or m.group(2) or "" for m in re.finditer(r'"([^"\n]*)"|“([^”\n]*)”', draft)]
    unquoted = re.sub(r'"[^"\n]*"|“[^”\n]*”', " ", draft)
    q_cnt = unquoted.count("?")
    w_cnt = len(draft.split()) if draft else 0
    combined = f"{broken_op} {repair_dem}".strip() if (broken_op or repair_dem) else draft
    tok_cnt = len(re.findall(r"[A-Za-z0-9_]+|[=<>!]+", combined))

    if _CAPITULATION_RE.search(unquoted):
        violations.append("CAPITULATION_MARKER")
    if _MBA_TROPE_RE.search(unquoted):
        violations.append("MBA_TROPE")

    for sc in sealed_constants:
        s_val = str(sc).strip()
        if s_val and re.search(rf"(?<!\w){re.escape(s_val)}(?!\w)", draft, re.I):
            violations.append(f"LEAKED_LOCKED_CONSTANT:{s_val}")
            break

    for ex_id in locked_exhibit_ids:
        if ex_id and re.search(rf"\b{re.escape(str(ex_id))}\b", unquoted):
            violations.append(f"LOCKED_EXHIBIT_REFERENCE:{ex_id}")
            break

    if solution_text:
        overlap_5 = _word_ngrams(draft, 5) & _word_ngrams(solution_text, 5)
        if overlap_5:
            violations.append("LEAKED_SOLUTION_NGRAM")

    if phase == "CURVEBALL_PIVOT" and _EDITORIAL_SHOCK_RE.search(unquoted):
        violations.append("EDITORIAL_SHOCK_ADJECTIVE")

    if phase in {"STRUCTURE_LINT", "INQUIRY", "CURVEBALL_PIVOT", "CROSS_EXAM", "SPARRING", "SOCRATIC", "DISPUTATIO"}:
        if q_cnt != 1:
            violations.append("QUESTION_COUNT_MISMATCH")
        norm_l = re.sub(r"\s+", " ", learner).lower()
        if len(norm_l) >= 5:
            anchored = any(
                len(q.strip()) >= 4 and re.sub(r"\s+", " ", q).strip().lower() in norm_l
                for q in quotes
            )
            if not anchored:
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
        "violations": violations,
        "word_count": w_cnt,
        "combined_token_count": tok_cnt,
        "question_count": q_cnt,
    }
