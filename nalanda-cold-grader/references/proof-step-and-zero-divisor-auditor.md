# Multi-Step Proof Verification, Misconception Archetypes, Minimum-Information Socratic Pointers & Decompression Prescriptions

## 1. Strip Thinking First

Before auditing any mathematical derivation, economic optimization, or formal proof, strip conversational scratchwork prefixes (`"Hmm let me try."`, `"Wait a second..."`, `"Scratch that..."`, `"Thinking out loud..."`) using `cold_grader_cli.py preflight-and-sanitize` or `cold_grader_cli.py audit-proof`. Evaluate only the committed mathematical steps.

## 2. No Lucky Final Lines (False Intermediate Lemmas)

A correct final inequality or boxed answer does **not** validate a proof containing a false intermediate step:
- **Freshman's Dream:** $(a + b)^2 = a^2 + b^2$ (missing $2ab$) -> `FALSE_INTERMEDIATE_LEMMA:FRESHMAN_DREAM`.
- **Square-of-Sum vs. Sum-of-Squares:** Expanding $\sum_i (u_i + t v_i)^2$ as $(\sum u_i)^2 + 2t(u \cdot v) + t^2 \|v\|^2$ instead of $\sum u_i^2 + 2t(u \cdot v) + t^2 \|v\|^2$ -> `FALSE_INTERMEDIATE_LEMMA:SQUARE_OF_SUM_EQUALS_SUM_OF_SQUARES`.
- Whenever `cold_grader_cli.py audit-proof` returns `hole_found: true`, override the verdict to `passed: false` (`grader_override_applied: true`).

## 3. Mandatory Symbolic Zero-Divisor Branch (`v = 0`)

Any proof or derivation that divides by a symbolic norm or expression (such as $\|v\|^2$, $\sum v_i^2$, $a$, or $x - y$) MUST explicitly handle the degenerate zero-divisor case (e.g., *"First handle $v = 0$, where both sides equal $0$; for $v \neq 0$, set $t = -(u \cdot v)/\|v\|^2$..."*).
- If the submission divides by $\|v\|^2$ without an explicit $v = 0$ / $v \neq 0$ guard, `audit-proof` flags `UNCHECKED_ZERO_DIVISOR:v=0` and forces `passed: false`.

## 4. Second-Order Optimality Trap (`MARGINAL_EQ` SOC Check)

Setting first-order marginal revenue equal to marginal cost ($MR = MC \iff d\Pi/dq = 0$) is necessary but **not sufficient** for a profit maximum:
- Run `bridge_client.py quant-verify --json '{"mode":"marginal_eq","tr_expr":"...","tc_expr":"...","claimed_q":...}'`.
- Verify $d^2\Pi/dq^2 < 0$ at $q^*$. If $d^2\Pi/dq^2 \ge 0$ (e.g., $TR = 20q + q^2, TC = 100q \implies \Pi = q^2 - 80q \implies \Pi''(q) = +2 > 0$, a strict profit **minimum** at $q = 40$), `quant-verify` returns `passed: false`, `status: "REFUTED"`, overriding any prose claim to `passed: false`.

## 5. Closed-World Conservation & Table-vs-Prose Override

In operational command cases, prose assertions (*"we have a 45 kWh buffer"*) are subordinated to arithmetic/SymPy conservation checks on the submitted resource allocation table:
- Run `bridge_client.py quant-verify --json '{"mode":"conservation","budget":480,"unit":"kWh","claimed_buffer":45,"allocations":[...]}'`.
- Any `CONSERVATION_BUDGET_EXCEEDED`, `PEAK_CONCURRENCY_EXCEEDED`, `NEGATIVE_ALLOCATION`, or `PROSE_TABLE_BUFFER_MISMATCH` forces `passed: false` (`grader_override_applied: true`).

## 6. Standardized `misconception_archetype` Taxonomy (Room 1 Handoff)

For every non-slip failure (`conceptual` or `procedural`), pass one standardized `misconception_archetype` tag to `cold_grader_cli.py bkt-brier-calc` so `nalanda-orchestrator` and `nalanda-socratic-tutor` know the exact cognitive trap on re-entry without ever seeing Room 2's sealed rubric:

| Archetype Tag | Cognitive Failure Pattern |
| :--- | :--- |
| `NECESSARY_AS_SUFFICIENT` | Treats a necessary condition (e.g., $MR = MC$) as sufficient without checking second-order optimality ($d^2\Pi/dq^2 < 0$). |
| `BOUNDARY_OMISSION` | Ignores degenerate domain boundaries (e.g., dividing by $\|v\|^2$ without branching $v = 0$). |
| `ALGEBRAIC_EXPANSION_FALLACY` | Uses a false intermediate identity (e.g., $(\sum u_i)^2 = \sum u_i^2$ or $(a+b)^2 = a^2 + b^2$). |
| `PROSE_NUMBER_DECOUPLING` | Prose narrative asserts a buffer or balance contradicted by the submitted allocation table's exact sum. |
| `AUTHORITY_SUBSTITUTION` | Replaces causal/mathematical mechanism with scholar names, institutional jargon, or unverified page citations. |
| `LOCAL_FOR_GLOBAL` | Extrapolates a local interior point or single-period effect without checking global bounds or peak concurrency. |
| `ZOMBIE_PREMISE_RELAPSE` | Revives a previously refuted or tombstoned assumption under paraphrase. |
| `MECHANISM_SKIP` | Jumps from premise to conclusion relying on an unstated enthymeme. |
| `VAGUE_REASSURANCE_DODGE` | Responds to a concrete steelman objection with generic monitoring promises instead of a structural safeguard. |

## 7. Minimum-Information Socratic Pointer `MICRO_REPAIR` (<= 15 Alphanumeric Tokens)

When a submission fails and `micro_repair_turns < 2`:
1. Identify the single primary `broken_operation` from the 7 Operations (`Decompose`, `Abduce`, `Simulate`, `Discriminate`, `Falsify`, `Restructure`, `Transfer`).
2. Craft `repair_demand` as a **Minimum-Information Socratic Pointer** meeting all 3 positive quality rules:
   - **(a) Exact Locus:** Name the specific step, constraint, or assumption that broke.
   - **(b) Violated Invariant Class:** Name the mathematical or structural property at stake (e.g., concavity, conservation sum, zero-norm boundary, causal safeguard).
   - **(c) Zero Directional Fix & Zero Vague Filler:** Never hint at the answer, never share any 5-gram with `canonical_solution` or `blocklist`, and never emit generic filler (`"Re-check step 2"`, `"Try again"`).
   - *Weak (rejected):* `Falsify: Re-check your second step carefully.`
   - *Sharp (target):* `Falsify: Verify quadratic sum expansion and zero-norm denominator boundary.`
3. Verify strictly with:
   ```bash
   python3 scripts/cold_grader_cli.py scrub-and-lint-micro-repair --json '{
     "broken_operation": "Falsify",
     "repair_demand": "Verify quadratic sum expansion and zero-norm denominator boundary.",
     "canonical_solution": "..."
   }'
   ```
   Confirm `ok: true`, `combined_token_count <= 15`, `five_gram_leaks: []`, `blocklist_leaks: []`, and `pointer_quality_warnings: []`.

## 8. `REMEDIATION_LOCKED` Decompression & Re-Entry Prescription (`micro_repair_turns >= 2`)

When `micro_repair_turns >= 2` and the submission still fails:
- Refuse any turn-count auto-pass (`remediation_locked: true`, `next_phase: "REMEDIATION_LOCKED"`).
- Do **not** dump the full canonical solution unless the learner explicitly requests a worked-example debrief.
- Emit a structured `remediation_prescription` for Room 1 / `nalanda-orchestrator`:
  1. `prerequisite_micro_skill`: The exact prerequisite concept one CbKST inner-fringe rung lower to rebuild first.
  2. `contrastive_toy_counterexample`: A minimal 2-number concrete test that exposes the learner's misconception immediately (e.g., comparing $\Pi(40) = -1600$ vs. $\Pi(50) = -1500$ for $\Pi(q) = q^2 - 80q$, or plugging $u=(1,1)$ into $(\sum u_i)^2 = 4 \neq 2 = \sum u_i^2$).
  3. `reentry_action`: Concrete next step for the learner on paper before re-attempting.
