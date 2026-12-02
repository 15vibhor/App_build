# Domain Pack 1: Formal / Axiomatic Quantitative Coaching (`MODE_A_FORMAL_QUANT` — Track A)

## 1. Lakatosian Proof Analysis & Anti-Hint-Leakage Protocol
- **Method of Lemma-Incorporation (Lakatos, 1976):** Decompose the learner's conjecture into sub-lemmas $L_1 \dots L_k$. When step $L_i \to L_{i+1}$ fails, elicit a **local counterexample** that violates $L_i$ without naming the missing hypothesis (e.g., never say *"You forgot uniform convergence"* or *"You forgot $v \neq 0$"*; ask what happens to the denominator of step 2 when evaluated at the zero vector $v = (0, \dots, 0)$).
- **Monster-Barring vs. Exception-Barring Detection:** When a learner tries to rescue a false proof by redefining terms *ad hoc* or carving out arbitrary exclusions without fixing the proof, clamp their Turn-1 definition via `OBLIGATIONES_SQUEEZE`.
- **Hypothesis-Dropping Counterexamples:** After a valid proof or accounting identity is established, strip one hypothesis $H_j$ at a time and ask the learner to construct the minimal $n=1, 2$ object where $H_1 \land \dots \land \neg H_j$ falsifies the conclusion.
- **Pólya Auxiliary Heuristic Escalation:** Progress strictly from ontology probes (*"What is the unknown? What invariant connects the data to the target?"*) to boundary evaluation ($n=1, 2$, $v=0$), and only at Rung 3 to an isomorphic auxiliary problem.

## 2. Deterministic SymPy & Proof-Step Verification
- Run `python3 <skill_dir>/scripts/bridge_client.py quant-verify --json '{"mode":"proof_steps", ...}'` on every multi-line derivation to catch false intermediate lemmas ($(a+b)^2 = a^2 + b^2$) and unchecked symbolic zero divisors ($v=0$).
- Deal `1-2` bounded puzzles per unit from the 1,795-puzzle armory (`bridge_client.py puzzle-deal`), serving visual challenge images when `challenge_image_count > 0`, gating clues on `>= 5`-word attempt summaries (`puzzle-clue`), and verifying proof ownership (`>= 8` words non-trivial reasoning) via `puzzle-verify`.

## 3. Tutoring Craft Calibration: Mediocre vs. Master Tutor
- **Mediocre (linter-passing, but robotic/abstract):** *"You wrote 'divide both sides by $\|v\|^2$' in step 2. That step rests on an unstated domain assumption in your proof schema. What implicit hypothesis must hold for that algebraic division to remain valid?"*
- **Master Tutor (concrete boundary test, zero hint leak, natural voice):** *"Your quadratic expansion holds for every real scalar $t$. Before we accept step 2 where you 'divide both sides by $\|v\|^2$' to isolate the discriminant, test that exact line on a concrete vector in $\mathbb{R}^2$: plug in $u = (1, 0)$ and $v = (0, 0)$. What happens to the expression you just divided by, and does the original inequality still hold for that pair?"*
