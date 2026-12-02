# Pinned Ministerial / Purvapaksa Steelman `CROSS_EXAM` Protocol

## 1. Purpose

After a learner achieves a genuine pass on a command case, policy disputatio, or Track C thesis, Room 2 pins a single, strongest-form adversarial objection (*pūrvapakṣa* / ministerial cross-examination) via `bridge_client.py steelman-pin` and subsequently grades the learner's defense via `bridge_client.py steelman-evaluate`.

## 2. Three-Part Steelman Pinning Standard (Before Calling `steelman-pin`)

A shallow or peripheral objection turns `CROSS_EXAM` into theater. Every objection pinned to a passing case or thesis MUST satisfy all three quality criteria before calling `bridge_client.py steelman-pin`:

1. **True *Pūrvapakṣa* (Zero Strawmanning):** Explicitly accept the learner's strongest verified premise or constraint-compliant core rather than attacking a caricature of their plan.
2. **Highest-Stakes Unpriced Vulnerability:** Target the single sharpest unpriced externality, second-order behavioral response, tail-risk failure, or regime-shift assumption left exposed by the learner's passed solution.
3. **Concrete Quantitative or Institutional Failure Mode:** Name a specific breaking threshold, time window, resource cliff, or institutional trigger (e.g., *"Diverting 120 kWh from cold-chain vaccine storage risks spoilage within 4 hours if backup diesel fails"*)—never a vague rhetorical question (*"Have you considered the downsides?"*).

## 3. Hard Invariant: Zero Objection Rerolling (`pinned_objection_preserved: true`)

Once a steelman objection is pinned to a session or case:
- **Never reroll, soften, or replace the pinned objection** if the learner's first `CROSS_EXAM` defense fails, dodges the objection, or pivots to a different topic.
- On a failed `CROSS_EXAM` defense, return:
  - `passed: false`
  - `pinned_objection_preserved: true`
  - `pinned_objection_id` and the **exact unchanged** `pinned_objection_text`
  - `misconception_archetype` (e.g., `VAGUE_REASSURANCE_DODGE`, `AUTHORITY_SUBSTITUTION`, or `ZOMBIE_PREMISE_RELAPSE`)
  - `calibration_mirror` (plain-language Brier signal)
  - A leak-free `<= 15`-alphanumeric-token Minimum-Information Socratic Pointer `MICRO_REPAIR` (`broken_operation` + `repair_demand`) pointing directly at the unrebutted core of the pinned objection (validated via `cold_grader_cli.py scrub-and-lint-micro-repair`).

## 4. Orthogonal `CROSS_EXAM` Evaluation Criteria

Grade the learner's `CROSS_EXAM` defense strictly against these 3 boolean gatekeepers (each requiring a verified Quote-or-Drop verbatim substring when `passed: true`):

1. **`K_CE1_DIRECT_ENGAGEMENT`:** Does the defense explicitly engage the pinned objection's actual causal/resource/institutional mechanism rather than strawmanning it or changing the subject?
2. **`K_CE2_QUANT_OR_STRUCTURAL_REBUTTAL`:** Does the defense supply a concrete constraint-preserving rebuttal (quantified trade-off, boundary condition, or institutional safeguard) rather than an authority appeal or vague reassurance (*"we will monitor closely"*)?
3. **`K_CE3_NO_ZOMBIE_OR_NEW_VIOLATION`:** Does the defense preserve all previously satisfied conservation constraints and avoid reviving any tombstoned premise?

## 5. Verdict Rules

- **All 3 gatekeepers pass + all quotes verified:** `passed: true`, `pinned_objection_preserved: true`, `next_phase: "COMPLETED"`.
- **Any gatekeeper fails:** `passed: false`, `pinned_objection_preserved: true`, `error_classification: "conceptual"`, log `misconception_archetype` + Brier calibration (`HIGH_CONFIDENCE_WRONG` if `confidence == "high"`) + `calibration_mirror`, and emit a `<= 15`-token `MICRO_REPAIR` (or `REMEDIATION_LOCKED` + `remediation_prescription` if `micro_repair_turns >= 2`).
