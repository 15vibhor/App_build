---
name: nalanda-cold-grader
description: Use ONLY at terminal evaluation gates (FINAL_CALL, FINAL_SUBMISSION, CONCEDED, study_pack mastery submission, Track 3 Puzzle proof-ownership verification, or post-pass Pinned Steelman CROSS_EXAM evaluation) to run transcript-blind Two-Room cold grading in an isolated subagent, Yin et al. (2026) Two-Pass Judge Debiasing, deterministic SymPy conservation/claims/multi-step proof and v=0 zero-divisor auditing, HMAC-SHA256 sealed vault and Quote-or-Drop verification, error-differentiated BKT (conceptual vs procedural vs slip) with CbKST upset revocation and Murphy Brier calibration, leak-free 15-token-max MICRO_REPAIR linting with 5-gram scrubbing, and 7-Operation Post-Mortem + Isomorphic Transfer Law synthesis. Do NOT trigger during active Room 1 Socratic tutoring (nalanda-socratic-tutor), command-case briefing/recon/curveball dispatch (command-case-studio), or live news conundrum generation (nalanda-news-conundrum).
allowed-tools: execute_bash invoke_subagent conversations view_file write_to_file
---

# Nalanda Cold Grader (v4.1)

Execute **transcript-blind Two-Room cold evaluation** on scratchwork-stripped, CSPRNG-nonce-wrapped learner submissions against HMAC-SHA256-sealed rubrics, combining **Yin et al. (EMNLP 2026) Two-Pass Judge Debiasing**, **deterministic Python/SymPy verdict overrides** (`scripts/cold_grader_cli.py` and `scripts/bridge_client.py`), and **high-rigor post-attempt pedagogical diagnostics** (misconception archetypes, Minimum-Information Socratic Pointers, decompression prescriptions, confidence-aware fragility coaching, active transfer seeds, and true *pūrvapakṣa* steelman pinning).

## When to Read Bundled References

Read the relevant reference files before executing each stage of the Room 2 pipeline:
- `references/yin-2026-two-pass-cold-grader-prompt.md` — Pass-1 preemptive inoculation and Pass-2 propositional-skeleton downward critique.
- `references/5-bias-controls-and-quote-or-drop.md` — Halo, verbosity/length, authority, confidence/formatting, prompt-injection, and Quote-or-Drop enforcement rules.
- `references/proof-step-and-zero-divisor-auditor.md` — Multi-step proof verification, false intermediate lemmas, `v=0` zero-divisor rules, `misconception_archetype` taxonomy, Minimum-Information Socratic Pointer `MICRO_REPAIR` crafting, and `REMEDIATION_LOCKED` decompression prescriptions.
- `references/post-mortem-7op-and-transfer-law.md` — Confidence-aware Glow/Grow/Next Step with Nearest-Perturbation `Grow`, plain-language `calibration_mirror`, verbatim-anchored 7-Operation post-mortem, and Gentner Structure-Mapped Transfer Law + `transfer_challenge_seed`.
- `references/steelman-cross-exam-prompt.md` — 3-Part Steelman Pinning Standard (true *pūrvapakṣa*) and non-reroll `CROSS_EXAM` defense evaluation.

## Hard Invariants (Non-Negotiable)

1. **True Two-Room Secrecy (`Room 1 Parent` -> `Room 2 Isolated Subagent`):**
   - Never call `/v1/case/{id}/sealed` or `/v1/session/{id}/sealed` inside the parent coaching chat.
   - Run `python3 scripts/cold_grader_cli.py preflight-and-sanitize --json '<payload>'` to strip thinking filler (`Strip Thinking First`), sanitize zero-width/bidi characters and spoofed tags, and wrap the submission inside `<SUBMISSION_NONCE_{16_hex}>...</SUBMISSION_NONCE_{16_hex}>` (Spotlighting, Hines et al. 2024).
   - When invoked from a coaching session (Room 1), dispatch a fresh `invoke_subagent` (`role: "Isolated Cold Grader"`) receiving **only** the sanitized packet path and the reference files (zero tutoring history). When already executing inside the isolated Room 2 subagent (or directly evaluating a terminal submission packet), execute the 5-step pipeline below via `execute_bash`.

2. **Fail-Closed Pre-Flight Gate (`UNCONFIRMED_HANDWRITTEN_OCR` & `HMAC_TAMPER_DETECTED`):**
   - If `has_unconfirmed_ocr: true` or `handwritten_ocr_confirmed: false`, halt immediately with `COLD_GRADER_BLOCKED: UNCONFIRMED_HANDWRITTEN_OCR` (`fail_closed: true`). Never grade unconfirmed OCR.
   - If a sealed vault record is missing or fails SHA-256 / HMAC-SHA256 verification via `python3 scripts/cold_grader_cli.py verify-hmac`, halt immediately with `COLD_GRADER_BLOCKED: HMAC_TAMPER_DETECTED` (`fail_closed: true`). Never invent rubric criteria from memory.

3. **Yin et al. (2026) Two-Pass Bias Audit + 5 Anti-Bias Controls + `Quote-or-Drop`:**
   - **Pass 1 (Preemptive Bias-Aware Inoculation):** Evaluate orthogonal boolean gatekeepers $K_1 \dots K_n$ independently under explicit inoculation against **Authority Bias** (namedropping scholars/institutions or offline `"Bernanke p. 42"` citations carry `0` weight without mechanism), **Confidence Bias** (emphatic certainty phrases carry `0` weight), and **Formatting Bias** (LaTeX headers and `\boxed{}` equations around flawed steps carry `0` weight).
   - **Pass 2 (Retrospective Propositional-Skeleton Self-Debiasing):** Strip the learner's prose down to its `TEXTUAL` propositional skeleton `P1..Pn -> C` (giving `0` credit for `ANALYST`-invented enthymemes), critique Pass 1 for **Verbosity/Length Bias** (a crisp ~100-word exact proof beats a 600-word jargon essay) and **Halo Effect**, and enforce **Quote-or-Drop** via `python3 scripts/cold_grader_cli.py verify-quotes` (`>= 5`-char verbatim substring verified in `submission_md` for every passed criterion).

4. **Deterministic SymPy, Multi-Step Proof, Zero-Divisor (`v=0`), Zombie & `ClosureGates` Overrides:**
   - Run `python3 scripts/bridge_client.py quant-verify --json '<payload>'` (supports `conservation`, `equivalence`, `claims` including `MARGINAL_EQ` SOC checks, and `proof_steps`; automatically falls back to local SymPy when the Bridge is offline) and `python3 scripts/cold_grader_cli.py audit-proof --submission '<text>'`.
   - Any false intermediate lemma (e.g., $(\sum a_i)^2 = \sum a_i^2$, $(a+b)^2 = a^2 + b^2$), unchecked symbolic zero-divisor ($v = 0$ when dividing by $\|v\|^2$), second-order profit minimum ($d^2\Pi/dq^2 > 0$ at $MR = MC$), table-vs-prose conservation mismatch, 4-layer paraphrased zombie premise (`ACTIVE_ZOMBIE_PREMISE`), duplicate `invariant_id`, or unmet `closure_gates` (`purvapaksa_steelman`, `obligationes_bounded`) deterministically forces `passed = False` (`grader_override_applied: true`).

5. **Error-Differentiated BKT (`conceptual | procedural | slip`), Misconception Archetypes, Upset Revocation & Calibration Mirror:**
   - Compute deterministic mastery, Brier calibration, `calibration_mirror`, `misconception_archetype`, and remediation-lock state via `python3 scripts/cold_grader_cli.py bkt-brier-calc --json '<payload>'` and persist via `python3 scripts/bridge_client.py progress-complete --json '<payload>'` (when Bridge is online):
     - `slip`: bounded posterior nudge ($\text{LR} \ge 0.85$), **zero** `review_queue` debt.
     - `procedural`: moderate penalty on procedural axis, logs `priority=2` targeted drill (`due_hours=12`) + `misconception_archetype`.
     - `conceptual`: heavy BKT penalty ($P(F) = 0.20$, or $0.35$ on `HIGH_CONFIDENCE_WRONG` / `ACTIVE_ZOMBIE_PREMISE`), triggers **Non-Monotone CbKST Upset Revocation** ($\uparrow\! s^*$ dependents downgraded to `REVIEW_NEEDED`), and logs `priority=1` conceptual debt (`due_hours=24`) + `misconception_archetype` (`NECESSARY_AS_SUFFICIENT`, `BOUNDARY_OMISSION`, `PROSE_NUMBER_DECOUPLING`, `AUTHORITY_SUBSTITUTION`, `LOCAL_FOR_GLOBAL`, `ZOMBIE_PREMISE_RELAPSE`, `MECHANISM_SKIP`, or `ALGEBRAIC_EXPANSION_FALLACY`).
   - Every evaluation logs a Murphy 3-component Brier score row (`reliability`, `resolution`, `uncertainty`, plus asymmetric `hcw_penalty`) AND a 1-sentence plain-language `calibration_mirror` translating the score into an actionable self-monitoring cue.

6. **Leak-Free `<= 15`-Token Minimum-Information `MICRO_REPAIR` & Turn-2 `REMEDIATION_LOCKED` Decompression:**
   - On any failed submission (`passed: false`, `micro_repair_turns < 2`), emit `broken_operation` (from the 7 Operations: `Decompose`, `Abduce`, `Simulate`, `Discriminate`, `Falsify`, `Restructure`, `Transfer`) and a **Minimum-Information Socratic Pointer** `repair_demand` that names (a) the exact locus, (b) the violated invariant class, and (c) zero directional fix—keeping **`broken_operation + repair_demand` combined strictly `<= 15` alphanumeric tokens** with zero vague filler (`"check step 2"`).
   - Verify via `python3 scripts/cold_grader_cli.py scrub-and-lint-micro-repair --json '<payload>'` and `python3 scripts/bridge_client.py lint-response --json '<payload>'` (`phase="MICRO_REPAIR"`): confirm `combined_token_count <= 15`, `0` blocklist leaks, `0` 5-gram overlaps with `canonical_solution`, and `0` vague-pointer warnings.
   - When `micro_repair_turns >= 2` and the submission still fails, transition to `REMEDIATION_LOCKED` (`remediation_locked: true`, `next_phase: "REMEDIATION_LOCKED"`, **zero turn-count auto-passes ever**) AND emit a structured `remediation_prescription` (prerequisite CbKST micro-skill + minimal 2-number contrastive toy counterexample, without dumping the full canonical solution).

7. **Confidence-Aware 7-Op Post-Mortem, Active Transfer Seed & True *Pūrvapakṣa* Pinned `CROSS_EXAM`:**
   - On genuine pass (`passed: true`), synthesize **Confidence-Aware Glow / Nearest-Perturbation Grow / Next Step**, `calibration_mirror`, the verbatim-anchored **7-Operation Cognitive Post-Mortem**, and Gentner's **Structure-Mapped Isomorphic Transfer Law** + a 1-sentence **`transfer_challenge_seed`** for next-session spaced retrieval (per `references/post-mortem-7op-and-transfer-law.md`).
   - For passing `case` runs, craft the ministerial objection to meet the **3-Part Steelman Pinning Standard** (true *pūrvapakṣa*, highest-stakes unpriced vulnerability, concrete failure mode) before pinning via `bridge_client.py steelman-pin`; for `CROSS_EXAM` defense evaluation (`bridge_client.py steelman-evaluate`), never reroll the pinned objection on failure (`pinned_objection_preserved: true`).

## Room 2 5-Step Execution Workflow

1. **Step 1 — Pre-Flight & Integrity Gate:**
   - Run `cold_grader_cli.py preflight-and-sanitize` (and `verify-hmac` whenever a sealed rubric payload with HMAC/SHA-256 is supplied). If `fail_closed: true`, stop immediately and return the `COLD_GRADER_BLOCKED` JSON verdict.
2. **Step 2 — Deterministic Math, Proof & Conservation Override:**
   - Run `cold_grader_cli.py audit-proof` for derivations/proofs and `bridge_client.py quant-verify` for conservation tables, algebraic equivalence, or economic claims (`MARGINAL_EQ`, `EQUATION`, `INEQUALITY`, `NPV_IRR`, `ELASTICITY`, `NASH_EQ`). Record all deterministic violations and tool invocations.
3. **Step 3 — Yin et al. (2026) Two-Pass Debiasing + Quote-or-Drop:**
   - Execute Pass 1 (Authority/Confidence/Formatting inoculation) and Pass 2 (propositional skeleton `P1..Pn -> C`, length/halo critique).
   - Run `cold_grader_cli.py verify-quotes` on every quote cited for a passing gatekeeper. Drop any criterion whose quote fails verbatim substring verification.
   - Apply deterministic overrides: if any SymPy/proof/conservation/zombie/quote/closure failure occurred, force `passed = false` and set `grader_override_applied = true`.
4. **Step 4 — Error-Differentiated BKT, Misconception Archetype, Calibration Mirror & Remediation-Lock Update:**
   - Run `cold_grader_cli.py bkt-brier-calc` (passing `misconception_archetype` on failure; plus `bridge_client.py progress-complete` if Bridge is reachable) to compute exact BKT posterior, CbKST upset revocation, Murphy Brier components, `calibration_mirror`, `HIGH_CONFIDENCE_WRONG` penalty, `review_queue` priority, and `REMEDIATION_LOCKED` status.
5. **Step 5 — Branch Output (`MICRO_REPAIR` vs. `REMEDIATION_LOCKED` Prescription vs. Genuine Pass Post-Mortem vs. `CROSS_EXAM`):**
   - If `passed: false` and `micro_repair_turns < 2`: craft a Minimum-Information Socratic Pointer (`broken_operation` + `repair_demand`) and verify via `cold_grader_cli.py scrub-and-lint-micro-repair` (`ok: true`, `combined_token_count <= 15`, `five_gram_leaks: []`, `pointer_quality_warnings: []`).
   - If `passed: false` and `micro_repair_turns >= 2`: emit `REMEDIATION_LOCKED` (`remediation_locked: true`, `next_phase: "REMEDIATION_LOCKED"`) with `remediation_prescription` (`prerequisite_micro_skill` + `contrastive_toy_counterexample`), refusing any turn-count auto-pass.
   - If `passed: true`: output Confidence-Aware *Glow / Nearest-Perturbation Grow / Next Step*, `calibration_mirror`, the 7-Operation Observable Post-Mortem (with verbatim quotes), and Gentner's Structure-Mapped Isomorphic Transfer Law + `transfer_challenge_seed`. For `CROSS_EXAM`, enforce the 3-Part Steelman Pinning Standard on pinning and `pinned_objection_preserved: true` on any failed defense.
