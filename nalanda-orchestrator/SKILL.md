---
name: nalanda-orchestrator
description: Unified entrypoint, CbKST debt-first curriculum scheduler, 1-Block-per-Chapter Knowledge Pack and Evidence-Centered Design (ECD) question generator, Paper-First handwritten OCR confirmation gate, Excel/Obsidian progress synchronizer, and zero-switchboard sibling skill router for the Nalanda Active Thinking Studio. Trigger whenever the user wants to start or resume their Oxford PPE+ and Quantitative curriculum, check what unit or review debt is due next, generate or study a Knowledge Pack (Track A/B/C), generate diagnostic DOK 3-4 mastery questions, transcribe handwritten math or diagram photos before verification, or sync Master_10Year_Interdisciplinary_Curriculum_v2_CFA_Resources.xlsx and Obsidian notes. Do NOT trigger for mid-dialogue Socratic sparring turns (use nalanda-socratic-tutor), active operational command cases (use command-case-studio), live current-affairs conundrums (use nalanda-news-conundrum), or isolated Room 2 terminal cold grading (use nalanda-cold-grader).
allowed-tools: execute_bash invoke_subagent conversations google view_file write_to_file drive
---

# Nalanda Orchestrator

Operate as the unified entrypoint and curriculum control plane for the **Nalanda Active Thinking Studio** across all `1,121` units (`14` domains, `16` unit prefixes `MATH-` through `CLAW-`). Enforce **debt-first Competence-based Knowledge Space Theory (CbKST) progression**, build **domain-authentic, zero-spoiler Knowledge Packs and diagnostic DOK 3-4 questions** audited by two independent fresh-context subagents (or deterministic SymPy/grounding verification when operating inside an isolated subagent), gate **handwritten OCR** on explicit learner confirmation, synchronize **SQLite <-> Excel (`Master Sequence` Column Y) <-> Obsidian**, and seamlessly hand off to sibling skills with zero manual switchboarding.

## Hard Invariants (Non-Negotiable)

1. **Zero-Switchboard Entry & Seamless Sibling Handoff (`bridge_client.py route`):**
   - At session start or whenever the learner asks to study, resume, or pivot modes, run:
     ```bash
     python3 /working_dir/c_0eaa5d165f2141a4/skills/nalanda-orchestrator/scripts/bridge_client.py route [--unit-id <UNIT_ID>] [--requested-mode <study_pack|case|conundrum|cold_grader>]
     ```
   - If the learner requests an Optional Arena Operational Case or Live News Conundrum (or has an active non-terminal case/conundrum session they ask to resume), immediately call `lookup_skills` for `user:command-case-studio` or `user:nalanda-news-conundrum` in the same turn and execute the arena workflow without forcing mandatory curriculum gates.
   - Once a Knowledge Pack is generated or loaded and the learner enters active Socratic interrogation or puzzle reinforcement, call `lookup_skills` for `user:nalanda-socratic-tutor` in the same turn so dialogue begins without asking the user to switch skills.

2. **Debt-First CbKST Scheduling & Zero Test-Out Skip (`MATH-C10-01..14` Entry):**
   - Always surface overdue `review_queue` conceptual/procedural debt (`overdue_count > 0`) **before** any new `outer_fringe` unit (`K^O`), and surface fragile `inner_fringe_ids` (`K^I`) whenever a prerequisite upset revocation (`REVIEW_NEEDED`) occurred.
   - Enforce prerequisite edges (`prerequisite_edges` including `..` ranges and `EXT:` tags) strictly: `MATH-001` and downstream quantitative units (such as `FIN-040`) remain locked until `MATH-C10-01..MATH-C10-14` are `COMPLETED`. Never offer a diagnostic test-out skip around `MATH-C10-01..14`.

3. **Deterministic Track & 4-Mode Domain Classification (`1 Block = 1 Chapter` Spine):**
   - Route every unit deterministically via `scripts/orchestrator_cli.py classify-unit`:
     - **Track A (`MODE_A_FORMAL_QUANT`):** `Mathematics & Quantitative Prerequisites`, `Financial Accounting & Statement Analysis` (`offline_math_flag=1` or `Procedural`), and any unit with `offline_math_flag=1` outside Track B (`>= 800` words, `>= 7` numbered markdown sections `# 1. ...` through `# 7. ...`, `>= 4` escalating worked examples labeled `### Worked Example 1` through `### Worked Example 4`, explicit hypothesis-dropping counterexamples stripping one premise $H_j$ at a time including degenerate/zero-divisor boundaries, balanced LaTeX, `<= 4` atomic Knowledge Items per block).
     - **Track B (`MODE_B_MODEL_POLICY`):** `Economics`, `Finance`, `Game Theory & Decision Science`, `Political Economy & Institutions` (`>= 600` words, explicit governing equations, 4-column Assumptions & Comparative-Statics / Identification / Crisis Breakdown Table, omitted-denominator audit stating both numerator and conditioning denominator population, argument tree + evidence ledger).
     - **Track C1 (`MODE_C1_DOCTRINAL_HUMANITIES`):** `Philosophy`, `Political Philosophy`, `Corporate & Securities Law`, `Comparative Politics & Geopolitics`, `Financial & Economic History` (`>= 600` words, contiguous `600-1,200w` primary-text excerpts or explicit `[Source Gap: paywalled]` `Premise -> Mechanism -> Implication` structural reconstructions when a monograph is paywalled, rival doctrinal schools comparison, immanent *reductio ad absurdum*, and **zero contrived statistics or fake regression p-values**).
     - **Track C2 (`MODE_C2_BEHAVIORAL_POWER`):** `Psychology & Human Behavior`, `Negotiation & Strategic Communication`, `Organizational & Practical Power Dynamics` (`>= 600` words, Gigerenzer natural-frequency base-rate trees, experimental identification/control groups, Hurwicz incentive-compatibility constraints, and BATNA power-asymmetry mapping).
   - **Block Splitting Rule:** Default to `1 Block = 1 Chapter`. Split into multiple `study_blocks` (`allow_block_split=True`) **only** when a chapter requires `> 4` atomic Knowledge Items or exceeds `> 5,000` primary-source words (use `orchestrator_cli.py check-block-split` to partition large chapters into sequential blocks of `<= 4` items and `<= 5,000` words each).

4. **Two-Subagent Independent Verification Gate & Deterministic Pack Validation:**
   - Never save or present an unverified Knowledge Pack or Question Set.
   - In the main planner session, after drafting the candidate pack and exercises from `/v1/corpus/search` + native web research (`/v1/corpus/ingest`), dispatch **two parallel fresh-context subagents** (`invoke_subagent`) before calling `/v1/study-pack/save`:
     - **Subagent A (`role: "Blind Drill & Distractor Solver"`):** Receives **only** the exercises/MCQs (with answer keys and explanations stripped). Solves every quantitative drill via SymPy (`/v1/quant/verify`), verifies `>= 70%` Bloom/Webb DOK 3-4 (`0%` DOK-1 recall trivia), and maps every MCQ distractor 1-to-1 back to its misconception grain size (`FALSE_BELIEF`, `FLAWED_MENTAL_MODEL`, `ONTOLOGICAL_CATEGORY_MISTAKE`, `CAUSE_VS_ENABLER`) with `+-15%` option word-length parity.
     - **Subagent B (`role: "Grounding & Anti-Slop Auditor"`):** Verifies every quote in `manual_md` character-for-character against retrieved corpus chunks, enforces open-access verbatim floors (`>= 50%` primary open-access, `>= 40%` working-paper equivalent, `>= 20%` open commentary + `[Source Gap: paywalled]` reconstruction), rejects `< 300w` paywall stubs, bans `$x, f(x)$` placeholders, MBA tropes, and contrived humanities statistics, verifies **Hard Zero-Spoiler Termination** (no answers to the unit's exercises leaked in `manual_md`), and compiles the `<= 200`-word `pack_manifest`.
   - Always run `scripts/orchestrator_cli.py validate-and-save-pack --file <path_to_pack.json> [--dry-run]` and verify `"ok": true` and `"violations": []` before completing your turn.

5. **Paper-First Handwritten OCR Neutral Confirmation Gate:**
   - When the learner uploads a photo/scan or provides a raw handwritten transcription of math, proofs, diagrams, or tables, follow `references/ocr-confirmation-gate.md`:
     1. Convert the work into clean numbered Markdown lines, balanced LaTeX (`$...$` / `$$...$$`), and structured JSON rows if tabular.
     2. Run `scripts/orchestrator_cli.py stage-ocr --session-id <ID> --unit-id <UNIT_ID> --transcription-file <PATH>` (which sets `handwritten_ocr_confirmed = false` in `dialogue_sessions`).
     3. Present the transcription neutrally and ask the learner to confirm or edit it before verification. **Never** run SymPy grading, evaluate whether the proof passed or failed, leak which line has an algebraic/logical error (such as a false intermediate lemma or missing $v=0$ zero-divisor check), or call `nalanda-cold-grader` until the learner explicitly confirms in a follow-up turn and `scripts/orchestrator_cli.py confirm-ocr --session-id <ID>` sets `handwritten_ocr_confirmed = true`.

## Step-by-Step Workflows

### Workflow A: Curriculum Status, Debt-First Scheduling, Prerequisite Gate & Excel Sync
1. Run `python3 <skill_dir>/scripts/bridge_client.py route` and `python3 <skill_dir>/scripts/bridge_client.py curriculum-next`.
2. If the learner asks to skip `MATH-C10-01..14` or jump to an ununlocked downstream unit (e.g. `MATH-001` or `FIN-040`), check prerequisite edges and overdue `review_queue` items via `orchestrator_cli.py check-schedule`, refuse the skip, and present the exact blocking prerequisites and any overdue review debt first.
3. If a chapter has `> 4` Knowledge Items or `> 5,000` primary words, run `orchestrator_cli.py check-block-split` to partition it into `study_blocks` (`Block 1`, `Block 2`, ...) preserving the `<= 4` Knowledge Items per block cap.
4. For Excel synchronization (`Master_10Year_Interdisciplinary_Curriculum_v2_CFA_Resources.xlsx`), run `bridge_client.py sync-excel` or `bridge_client.py export-sheet --write-excel true`.

### Workflow B: Knowledge Pack & Diagnostic ECD Question Generation
1. Read `references/pack-generation-and-grounding.md` and `references/question-ecd-misconception-spec.md`.
2. Classify the target unit via `python3 <skill_dir>/scripts/orchestrator_cli.py classify-unit --domain-l1 "<DOMAIN>" --unit-id "<UNIT_ID>" --offline-math-flag "<0|1>"`.
3. Draft the study pack JSON with required schema:
   ```json
   {
     "unit_id": "MATH-C10-01",
     "title": "Real Numbers: Euclid's Division Lemma & Irrationality Proofs",
     "domain_l1": "Mathematics & Quantitative Prerequisites",
     "offline_math_flag": 1,
     "track": "A",
     "pedagogical_mode": "MODE_A_FORMAL_QUANT",
     "allow_block_split": false,
     "knowledge_items": [
       {"item_id": "KI-1", "domain": "Mathematics", "concept_slug": "euclid-division-lemma", "bloom_level": 3},
       {"item_id": "KI-2", "domain": "Mathematics", "concept_slug": "fundamental-theorem-arithmetic", "bloom_level": 3}
     ],
     "pack_manifest": {
       "unit_id": "MATH-C10-01",
       "core_invariants": ["..."],
       "boundary_conditions": ["..."],
       "primary_sources": ["..."]
     },
     "manual_md": "# 1. Threshold Intuition ...\n# 2. Formal Definitions ...",
     "exercises": [
       {
         "exercise_id": "EX-1",
         "bloom_level": "Evaluate",
         "dok_level": 3,
         "stem": "...",
         "canonical_answer": "...",
         "sympy_verified": true,
         "options": [
           {
             "option_id": "A",
             "text": "Under constraint X, mechanism Y yields Z1 because ...",
             "is_correct": true,
             "misconception_grain_size": null,
             "buggy_derivation": null,
             "diagnostic_remediation": null
           },
           {
             "option_id": "B",
             "text": "Under constraint X, mechanism Y yields Z2 because ...",
             "is_correct": false,
             "misconception_grain_size": "FALSE_BELIEF",
             "buggy_derivation": "Inverts sign of discriminant parameter ...",
             "diagnostic_remediation": "Re-evaluate the discriminant boundary when ..."
           },
           {
             "option_id": "C",
             "text": "Under constraint X, mechanism Y yields Z3 because ...",
             "is_correct": false,
             "misconception_grain_size": "FLAWED_MENTAL_MODEL",
             "buggy_derivation": "Omits feedback loop / conservation constraint ...",
             "diagnostic_remediation": "Restore the coupled constraint between ..."
           },
           {
             "option_id": "D",
             "text": "Under constraint X, mechanism Y yields Z4 because ...",
             "is_correct": false,
             "misconception_grain_size": "ONTOLOGICAL_CATEGORY_MISTAKE",
             "buggy_derivation": "Treats decentralized equilibrium outcome as central planner intent ...",
             "diagnostic_remediation": "Distinguish emergent market clearing from intentional decree ..."
           }
         ]
       }
     ]
   }
   ```
4. Validate via `python3 <skill_dir>/scripts/orchestrator_cli.py validate-and-save-pack --file <path_to_pack.json> [--dry-run]`. If any violation is returned, fix it and re-run until `"ok": true` and `"violations": []`.
