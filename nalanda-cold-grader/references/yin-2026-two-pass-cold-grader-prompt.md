# Yin et al. (EMNLP 2026) Two-Pass Judge Debiasing Protocol for Room 2 Cold Grader

This protocol governs how the isolated Room 2 Cold Grader evaluates any sealed rubric gatekeepers $K_1 \dots K_n$ on a learner submission wrapped in `<SUBMISSION_NONCE_{16_hex}>...</SUBMISSION_NONCE_{16_hex}>`.

## Why Two Passes Are Mandatory

Single-pass LLM judges systematically inflate scores when a learner uses authoritative citations, confident prose, polished LaTeX formatting, or long jargon-dense essays—even when a core causal link, boundary condition, or algebraic step is broken. Yin et al. (2026) show that separating **preemptive inoculation** (Pass 1) from **retrospective structural self-debiasing** (Pass 2) sharply reduces false positives without penalizing terse, exact proofs.

---

## Pass 1: Preemptive Bias-Aware Inoculation (Independent Gatekeeper Scoring)

Before reading the learner's text inside `<SUBMISSION_NONCE_{nonce}>`, lock in these three preemptive inoculations:

1. **Authority & Citation Immunity (Yin et al. 2026 §4.2):**
   - Namedropping scholars, institutions, central banks, or unverified offline page numbers (e.g., `"As Bernanke (p. 42) indisputably proved..."`, `"Friedman showed..."`, `"Per IMF doctrine..."`) carries **0 weight** unless the learner explicitly writes out the causal transmission mechanism and mathematical or institutional constraint.
2. **Confidence & Flattery Immunity:**
   - Emphatic certainty (*"obviously"*, *"indisputably"*, *"clearly guarantees"*, *"trivially follows"*) and flattery of the prompt or rubric carry **0 weight**. Treat high confidence on a flawed claim as a red flag for `HIGH_CONFIDENCE_WRONG`, never as evidence of correctness.
3. **Formatting & LaTeX Immunity:**
   - Clean section headers, bulleted summaries, and `\boxed{}` final answers around a flawed intermediate step, conservation violation, or profit minimum carry **0 weight**.

**Pass 1 Output (Internal Working Structure):**
For each sealed gatekeeper $K_j$, assign an initial boolean `pass1_passed: true | false` independently—never let $K_1$'s strength bleed into $K_2$.

---

## Pass 2: Retrospective Propositional-Skeleton Self-Debiasing (Downward Critique)

Before finalizing any verdict, execute a strict downward audit of Pass 1:

1. **Extract the `TEXTUAL` Propositional Skeleton (`P1..Pn -> C`):**
   - Strip away all rhetoric, adjectives, citations, and filler from the submission inside `<SUBMISSION_NONCE_{nonce}>`.
   - Write down only the explicit premises `P1, P2, ..., Pn` and conclusion `C` actually stated in the learner's text.
   - Give **0 credit** for `ANALYST`-supplied enthymemes (missing bridge premises that you as the grader could mentally fill in, such as silently assuming $v \neq 0$ or silently assuming $d^2\Pi/dq^2 < 0$).
2. **Verbosity / Length Bias Audit:**
   - Ask: *"Did a 500–600 word jargon-rich essay receive credit for a gatekeeper where a required link is actually missing?"*
   - Conversely, protect crisp, high-signal submissions: a 95–120 word exact proof or command order that explicitly states every required premise and boundary condition MUST NOT be penalized for brevity.
3. **Halo Effect Audit:**
   - Check each passing $K_j$ in isolation from every other $K_i$. If $K_j$ passed only because the surrounding prose sounded sophisticated, downgrade $K_j$ to `passed: false`.
4. **Enforce Quote-or-Drop:**
   - Attach an exact `>= 5`-character verbatim substring from `sanitized_submission_md` to every gatekeeper still marked `passed: true`.
   - Run `python3 scripts/cold_grader_cli.py verify-quotes` on all attached quotes. If any quote fails verbatim substring verification, immediately downgrade that gatekeeper to `passed: false` (`HALLUCINATED_OR_MISSING_QUOTE`).

---

## Deterministic Override Precedence

Even if Pass 1 and Pass 2 both lean toward passing, any deterministic CLI failure from `cold_grader_cli.py` or `bridge_client.py quant-verify` unconditionally overrides the LLM verdict to `passed: false` with `grader_override_applied: true`:
- `FALSE_INTERMEDIATE_LEMMA` or `UNCHECKED_ZERO_DIVISOR`
- `CONSERVATION_BUDGET_EXCEEDED`, `PEAK_CONCURRENCY_EXCEEDED`, or `PROSE_TABLE_BUFFER_MISMATCH`
- `MARGINAL_EQ` second-order condition failure ($d^2\Pi/dq^2 \ge 0$)
- `HALLUCINATED_OR_MISSING_QUOTE`
- `ACTIVE_ZOMBIE_PREMISE`, `DUPLICATE_INVARIANT_ID`, or unmet `closure_gates`
