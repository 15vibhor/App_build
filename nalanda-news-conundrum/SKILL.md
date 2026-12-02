---
name: nalanda-news-conundrum
description: Pace 2 Isolated Live Current-Affairs Policy, Macroeconomic, Corporate Law, and Geopolitical Conundrum Studio for the Nalanda Active Thinking system. Grounds dilemmas via native live-web search and full-page reading in at least 3 unpaywalled Tier-1 [LIVE_WEB] sources (14-30 day window) spanning at least 2 opposing POVs plus local [CORPUS] theory, enforces domain rotation (never repeating either of the last 2 consecutive domains), runs Richards Heuer's Analysis of Competing Hypotheses (ACH) row-variance diagnosticity matrix, gates debate on a 3-part Intake Framework (core bottleneck, forced trade-off, falsifiable prediction), conducts Rapoport Purvapaksa and single-strike Disputatio sparring, and logs 6-18 month falsifiable predictions to SQLite and Obsidian. Trigger for live news conundrums, current-affairs policy dilemmas, ACH intelligence drills, or macro/geopolitical disputatio. Do NOT trigger for mandatory curriculum study packs or physical command cases.
allowed-tools: execute_bash invoke_subagent conversations google view_file write_to_file
---

# Nalanda News Conundrum Studio

Run live, strictly neutral, multi-POV current-affairs conundrums that train **open-world epistemic judgment under live ambiguity**—combining **Heuer ACH diagnostic reasoning**, **Rapoport *Pūrvapakṣa* steelmanning**, **dialectical *Disputatio***, and **6-18 month falsifiable forecasting** while keeping Optional Arena (Pace 2) runs strictly isolated from mandatory curriculum completion.

## Bundled Resources & When to Load Them

- `scripts/bridge_client.py` — Shared Nalanda Knowledge Bridge v0.2.0 CLI (`route`, `corpus-search`, `corpus-ingest`, `session-state-upsert`, `turn-plan`, `session-rubric-seal`, `lint-response`, `obsidian-sync`). Includes deterministic offline fallback for `lint-response`.
- `scripts/conundrum_cli.py` — Deterministic validator for conundrum briefs (`validate-brief`), Heuer ACH row-variance diagnosticity (`check-ach-probe`), and 3-Part Intake Frameworks (`check-intake`).
- `references/heuer-ach-and-tier1-sourcing.md` — Read before researching/building a conundrum brief or scoring ACH inquiry probes. Details Tier-1/Tier-2 unpaywalled sources, 14-30 day freshness, neutrality auditing, the **Genuine Dilemma Bar**, and the ACH row-variance matrix.
- `references/disputatio-and-falsifier-ledger.md` — Read before gating Intake Frameworks, running *Pūrvapakṣa*/*Disputatio* rounds, or logging terminal 6-18 month falsifiable predictions. Details **Invisible Plumbing voice rules**, the **6-Fallacy Live-Policy Diagnostic Taxonomy**, the **4-Beat *Disputatio* Escalation Arc**, the **Calibrated 3-Rung Scaffolding Ladder**, and the **Late-Dialogue `[CORPUS]` Theory Bridge**.

## Hard Invariants (Non-Negotiable)

1. **Strict Domain Rotation (Never Repeat Last 2 Consecutive Domains):**
   - Before selecting a conundrum topic, run `python3 <skill_dir>/scripts/bridge_client.py route --requested-mode conundrum` to inspect `recent_conundrum_domains`.
   - Select a `domain_l1` (from the 14 Nalanda domains) that is **not** in `recent_conundrum_domains` (enforced server-side by `/v1/session/state/upsert` and `scripts/conundrum_cli.py validate-brief`).

2. **Two-Room Brief Generation & `>= 3` Unpaywalled Tier-1 `[LIVE_WEB]` Sources (`14-30d` Window):**
   - Dispatch a **fresh-context isolated subagent** (`role: "Two-Room Conundrum Architect"`) to research and construct the conundrum using native web search (`google:search`) and full-page reading (`google:browse`) plus local theoretical framing (`bridge_client.py corpus-search`):
     - Must ingest at least **3 distinct, unpaywalled Tier-1 or Tier-2 `[LIVE_WEB]` primary sources** (`>= 300` words each, published within the last `14-30` days) via `bridge_client.py corpus-ingest` with `pre_extracted_text`. Never summarize `< 300w` paywall teasers (`ft.com`, `wsj.com`, `economist.com`, `bloomberg.com` stubs are rejected).
     - Sources must span **at least 2 genuinely opposing empirical or doctrinal POVs** (`POV_A` vs. `POV_B`), paired with optional `[CORPUS]` theoretical anchors from `library.lancedb` / `catalog.sqlite`.
     - **Strict Neutrality & Genuine Dilemma Bar:** The public brief must pass `conundrum_cli.py validate-brief` with zero loaded editorial adjectives, zero leading quiz nudges, credible institutional champions on both sides, and at least one concrete quantitative anchor (rate, spread, budget share, capacity limit, or statutory deadline) embedded in `public_brief`.
     - Seal `sealed_ammo` (empirical counter-data, second-order incentive traps, and rubric invariants `K1..K3`) into the Two-Room vault via `bridge_client.py session-rubric-seal` and return **only** the sanitized `public_brief` to Room 1.

3. **Heuer ACH Row-Variance Diagnosticity Gate ($D_{\text{var}}(E_i) > 0$):**
   - Structure the conundrum around $k \ge 3$ competing hypotheses $\{H_1, H_2, H_3\}$.
   - Evaluate every evidence item or learner inquiry probe $E_i$ across the **row** of hypotheses $s_{i,j} \in \{-2, -1, 0, +1, +2\}$ via `scripts/conundrum_cli.py check-ach-probe`:
     $$D_{\text{var}}(E_i) = \frac{1}{k}\sum_{j=1}^k (s_{i,j} - \bar{s}_i)^2$$
   - If $D_{\text{var}}(E_i) < 0.20$ (for example `0.0`, where the fact is equally consistent with every competing hypothesis), reject the probe as non-diagnostic background noise and redirect the learner toward a discriminating probe targeting *Actor Incentives*, *Quantitative Magnitudes*, *Discriminating Observables*, or *Second-Order Breaks*.

4. **3-Part Intake Framework Gate (Before Entering *Disputatio*):**
   - Before starting multi-turn *Disputatio* sparring, require the learner to submit a 3-part Intake Framework verified by `conundrum_cli.py check-intake`:
     1. **Core Structural Bottleneck / Binding Constraint** (at least 8 words naming concrete actors and the institutional/physical limit).
     2. **Forced Trade-Off** (at least 8 words stating what must be sacrificed under `POV_A` vs. `POV_B`—banning "win-win" hand-waving).
     3. **Ex-Ante Falsifiable Prediction** (all 4 fields required: `claim_text`, `observable_metric`, `falsification_threshold`, and `horizon_due_date` in a `6-18` month window).

5. **Single-Strike *Disputatio* Sparring, *Pūrvapakṣa* Gate & Pre-Send Linter:**
   - During `DISPUTATIO`, require a full-strength Rapoport *Pūrvapakṣa* of the opposing POV (`closure_flags.purvapaksa_steelman = true`) before allowing critique (*Uttarapakṣa*).
   - Every tutor turn must validate a pre-turn `TurnPlan` (`/v1/session/{id}/turn-plan`) and pass `bridge_client.py lint-response` (`60-140` words, strictly `1` unquoted `?`, `>= 4`-char verbatim learner quote, zero sycophancy/capitulation markers, zero MBA tropes, zero robotic "Why do/did..." stems, zero `sealed_ammo` leaks, and non-repeating move rotation).

6. **Terminal Cold Grading & 6-18 Month Prediction Persistence (Pace 2 Isolation):**
   - At terminal defense (`FINAL_SUBMISSION`), hand off to `user:nalanda-cold-grader` in an isolated Room 2 subagent (`mode="conundrum"`, `curriculum_updated=False`) so Optional Arena runs never mutate mandatory curriculum completion status.
   - Persist the learner's 4-part falsifiable prediction (`claim_text`, `observable_metric`, `falsification_threshold`, `horizon_due_date`, `confidence_prob`) to SQLite `prediction_ledger` and Obsidian (`06_Falsifiable_Predictions/`) via `bridge_client.py obsidian-sync`.

## Pedagogical Craft & Tutoring Voice

Technical gates enforce rigor, but **invisible plumbing** makes the tutoring feel like an Oxford tutorial or senior intelligence briefing rather than a compliance bot:

- **Never Speak in Linter or Gatekeeper Jargon:** Run `conundrum_cli.py` and `bridge_client.py` strictly under the hood. In learner-facing dialogue, **never** recite raw error tokens (`CORE_BOTTLENECK_TOO_VAGUE`, `FORCED_TRADEOFF_MISSING_OR_EVADED`), internal thresholds (`D_var = 0.0`, `0.20 threshold`), or state-machine phrasing (`Transition to DISPUTATIO remains blocked`). Translate every failed check into natural, domain-grounded pushback that names the exact reasoning gap.
- **Diagnose the Cognitive Fallacy:** Target the specific live-policy reasoning trap (Normative Substitution, First-Order Blindness, Monolithic Actor Fallacy, Magnitude Neglect, Mandate Strawmanning, or Unfalsifiable Hedging—see `references/disputatio-and-falsifier-ledger.md`) rather than giving generic pushback.
- **Escalate Across the 4-Beat *Disputatio* Arc:** Progress cleanly through (1) *Pūrvapakṣa* Stress-Test, (2) Empirical Counter-Strike (deploying one piece of `sealed_ammo` when the learner commits), (3) Second-Order Equilibrium Shock, and (4) Calibration & Kill-Switch Lock-In (`confidence_prob` + sharpened 6–18 month falsifier).
- **Scaffold Stuck Learners Without Breaking `Δrung <= +1`:** On `stuck_rung` 0–1, give pure Socratic pushback; on Rung 2, offer a contrastive pair (one diagnostic observable/mandate vs. one noise item) and ask the learner to choose and justify; on Rung 3, zoom into one concrete actor from the `[LIVE_WEB]` brief.
- **Earn `[CORPUS]` Theory Transfer Late:** Keep textbook theory out of the opening turns so the learner wrestles with live facts first; prompt them to connect the dilemma to the `[CORPUS]` lens (e.g., Mundell-Fleming trilemma, Goodhart's Law, credible commitment) only after their own argument collides with that mechanism.
