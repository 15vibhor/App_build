# Dynamic Two-Room Case Generation & Pre/Post-Shock SymPy Feasibility Specification

Use this specification inside an isolated Room 2 subagent (`role: "Two-Room Case Architect"`) whenever generating a brand-new operational command case. Return **only** the sanitized `public_case` JSON to Room 1 after sealing.

## 1. Anti-MBA Physical & Civic Domains Only
- Dynamic cases must be set in high-stakes physical, disaster-response, military/logistics, grid/nuclear, subterranean, polar, maritime, or civic resource-allocation crises.
- **Forbidden MBA tropes:** Zero SaaS, coffee shops, TAM/SAM/SOM, EBITDA, burn rate, ARR/MRR, SWOT, 3Cs, or Porter's 5 Forces. `case_bridge_sync.py validate-and-seal-case` deterministically rejects any payload containing these terms with `MBA_TROPE` (HTTP 400).

## 2. 80–120 Word Ambiguity-Preserving Messy Dispatch
- `messy_prompt` must be strictly **80 to 120 words**.
- Present conflicting field signals, hard physical constraints, and operational urgency without pre-digesting the problem into a 3-step worksheet or revealing locked exhibit values.

## 3. Closed-World Inventory & Five-Exhibit Fact Sheet (`F1..F5`)
- `world_inventory`: explicit closed-world map of assets with `available_quantity`, `capacity_per_cycle`, `cycle_hours`, and optional `fuel_per_cycle`.
- `world_boundaries`: explicit `time_window_hours`, `target_output` (or `target_evacuees`), and optional `fuel_budget`.
- `fact_sheet`: **exactly 5 exhibits** (`F1`, `F2`, `F3`, `F4`, `F5`), with:
  - **Exactly 1 decoy exhibit** (`"is_decoy": true`) that is plausible but non-binding.
  - Explicit `unlock_keywords` (targeted operational terms that gate unlocking).
  - Explicit `sealed_constants` (numeric/operational values that must never leak before unlocking).

## 4. Dual Pre-Shock & Post-Shock SymPy Feasibility
- `curveball_twist` must contain:
  - `shock_dispatch`: raw, neutral field wire describing the physical disruption (zero editorial adjectives).
  - `updated_boundaries`: tightened window/budget parameters (e.g., `time_window_hours: 12`).
  - `invalidated_premises`: list of structured tombstones (`{"tombstone_id": "T1", "premise": "...", "invalidated_by": "..."}`).
- `canonical_solution` must supply BOTH:
  - `pre_shock_allocations`: list of `ResourceAllocationRow` objects verified under initial `world_boundaries`.
  - `post_shock_allocations`: list of `ResourceAllocationRow` objects verified under `updated_boundaries` + `invalidated_premises` (using lateral repurposing rules so a feasible post-shock solution genuinely exists).
- Run `python3 <skill_dir>/scripts/case_bridge_sync.py validate-and-seal-case --file /tmp/new_case.json` to prove both pre-shock and post-shock SymPy sweep-line conservation feasibility before returning `public_case`.
