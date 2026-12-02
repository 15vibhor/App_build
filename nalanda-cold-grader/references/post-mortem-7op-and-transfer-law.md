# Confidence-Aware 7-Operation Post-Mortem, Calibration Mirror & Active Gentner Transfer Law

Only synthesize this post-mortem on a **genuine pass** (`passed: true`, zero deterministic overrides, all Quote-or-Drop anchors verified). Never synthesize a passing post-mortem on `REMEDIATION_LOCKED` or failed attempts.

## 1. Confidence-Aware `Glow / Grow / Next Step` & Calibration Mirror (Anti-Genericity Rules)

Never emit generic praise (*"Great job!"*) or generic advice (*"Keep practicing!"*). Apply these three strict calibration rules:

1. **2×2 Confidence-Outcome Coaching Tone:**
   - **High Confidence + Pass (*Calibrated Mastery*):** Confirm that certainty was earned by explicit structural verification, and immediately stretch the model via Nearest-Perturbation `Grow`.
   - **Low Confidence + Pass (*Underconfident Mastery*):** Explicitly diagnose *why* the learner's proof/argument was airtight (citing their verified boundary/mechanism checks) so they build justified epistemic trust instead of guessing.
   - **Med Confidence + Pass (*Solid Pass*):** Pinpoint the single boundary check that, once explicit, justifies moving to high confidence.
2. **Nearest-Perturbation `Grow` Rule:**
   - `Grow` MUST name the single **nearest structural perturbation** that would break the learner's currently passing proof, plan, or thesis (e.g., *"Your real-$t$ Cauchy-Schwarz substitution holds over $\mathbb{R}^n$, but breaks over $\mathbb{C}^n$ unless you introduce phase rotation $e^{i\theta}$ to make $e^{i\theta}\langle u, v\rangle$ real"*).
3. **Plain-Language `calibration_mirror`:**
   - Include the 1-sentence `calibration_mirror` output from `cold_grader_cli.py bkt-brier-calc` so the learner internalizes their epistemic calibration habit alongside the raw Brier score.
4. **`Next Step`:** Name the concrete next curriculum action (e.g., proceed to Pinned Steelman `CROSS_EXAM`, advance along CbKST outer fringe, or test the `transfer_challenge_seed` in the next session).

## 2. 7-Operation Observable Cognitive Post-Mortem

Score observable execution strictly from the learner's sanitized submission across all 7 Operations (`strong | adequate | partial | unobserved`), citing verbatim substrings (`>= 5` chars) for both `held_strong` and `primary_breakpoint`:

| Operation | Observable Evidence Criteria |
| :--- | :--- |
| **Decompose** | Partitions the problem into orthogonal sub-cases, constraints, or conserved variables without conflating them (e.g., separating $v = 0$ from $v \neq 0$, or separating fixed vs. marginal terms). |
| **Abduce** | Generates the governing causal mechanism or hypothesis explaining observed data rather than listing surface symptoms. |
| **Simulate** | Propagates constraints forward quantitatively (exact sums, peak concurrency, comparative statics, or quadratic discriminant expansion). |
| **Discriminate** | Separates decisive diagnostic evidence from decoys, authority bluffs, or non-diagnostic prose. |
| **Falsify** | Explicitly checks boundary conditions, second-order conditions ($d^2\Pi/dq^2 < 0$), degenerate denominators, or falsifiers that could refute the claim. |
| **Restructure** | Revises a flawed prior model or integrates a curveball constraint without carrying forward zombie premises. |
| **Transfer** | Maps the invariant structure cleanly beyond surface details of the current prompt. |

Required structured fields:
- `held_strong`: `{ "operation": "<one of 7>", "verbatim_quote": "<>=5 char exact substring>", "rationale": "..." }`
- `primary_breakpoint`: `{ "operation": "<one of 7>", "verbatim_quote": "<>=5 char exact substring or 'NONE_OBSERVED' if clean pass>", "rationale": "..." }`

## 3. Gentner Structure-Mapped Isomorphic Transfer Law + Active `transfer_challenge_seed`

Following Gentner's Structure-Mapping Theory, extract the **domain-independent relational invariant** $\mathcal{R}(A, B, C)$—ignoring surface objects—and construct a 1-to-1 structural isomorphism to a distant domain in the 14-domain Nalanda curriculum:

1. **Relational Invariant $\mathcal{R}(A, B, C)$:** Formalize the exact relational constraint that forced the solution.
2. **Source-to-Target 1-to-1 Mapping Table:** Map at least 3 structural roles (`Source Role` -> `Target Role` -> `Preserved Relation`).
3. **Transfer Failure Boundary:** State the exact assumption whose violation breaks the isomorphism in the target domain.
4. **Active `transfer_challenge_seed` (Anti-Passive-Reading Rule):** Emit a **1-sentence open micro-question** in the distant target domain that requires the learner to generate one structural mapping themselves at the start of their next study session (e.g., *"In a two-asset portfolio variance bound, what exact market condition plays the structural role of the degenerate $v = 0$ branch in your Cauchy-Schwarz proof?"*). `nalanda-orchestrator` can surface this seed as a 60-second spaced warm-up without breaking Two-Room isolation.
