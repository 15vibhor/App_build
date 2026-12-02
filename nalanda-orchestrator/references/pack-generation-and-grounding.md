# Domain-Authentic Knowledge Pack Generation & Paywall Grounding Policy

## 1. Mode-Specific Structural Requirements

### Mode A: Formal / Axiomatic Quantitative (`Track A`)
- **Minimum Scope:** `>= 800` words, `>= 7` numbered sections (`# 1. ...` through `# 7. ...`), `>= 4` escalating worked examples (`### Worked Example 1` through `### Worked Example 4`), balanced `$` / `$$` / `{}` LaTeX, `<= 4` atomic Knowledge Items per block.
- **Required 7-Section Spine:**
  1. *Threshold Intuition & Ledger/Geometric Framing*
  2. *Formal Definitions & Governing Axioms* (explicit quantifiers and domain constraints)
  3. *Complete Unskipped Step-by-Step Derivation*
  4. *Hypothesis-Dropping Counterexamples* (strip one premise $H_j$ at a time and construct the boundary object where $H_1 \land \dots \land \neg H_j$ breaks the theorem, including $a=0$ degeneracy, $n=1, 2$, and zero-divisor $v=0$ boundaries)
  5. *Worked Examples 1 & 2 (Interior & Boundary Regimes)*
  6. *Worked Examples 3 & 4 (Degenerate / Parameter-Pivot & Cross-Domain Application)*
  7. *Blind-Verified Drills & Compact Pack Manifest (`<= 200` words)*

### Mode B: Model-Based Quant & Policy (`Track B`)
- **Minimum Scope:** `>= 600` words, explicit model equations, argument tree, and evidence ledger.
- **Mandatory 4-Column Comparative-Statics & Identification Table:**
  | Structural Assumption / Parameter | Comparative Static ($\partial Y^*/\partial \theta$ & Transmission Channel) | Empirical Identification Strategy (Exogenous Variation / DAG Backdoor & Bad-Control Rules) | Crisis / Regime-Switch Breakdown Condition (Lucas Critique / Fire-Sale / ZLB) |
- **Omitted-Denominator Audit:** Every rate or ratio claim must explicitly state both the numerator and the conditioning denominator population.

### Mode C1: Conceptual, Doctrinal & Historical (`Track C — Humanities & Law`)
- **Minimum Scope:** `>= 600` words, rival doctrinal schools, primary-source exegesis, and immanent *reductio ad absurdum*.
- **Hard Negative Constraint:** **Zero contrived statistics** (never invent pseudo-quantitative percentages or fake regressions for philosophical, legal, or historical disputes).

### Mode C2: Empirical-Behavioral & Power (`Track C — Psych, Negotiation & Org Power`)
- **Minimum Scope:** `>= 600` words, Gigerenzer natural-frequency base-rate trees, experimental control/identification breakdown, Hurwicz incentive-compatibility constraints, and mutual-dependence BATNA asymmetry mapping.

## 2. Verbatim Grounding Floors & Paywall Reconstruction Policy
- **Open-Access Primary Works:** `>= 50%` of textual citations anchored in contiguous `600-1,200w` primary excerpts retrieved from `/v1/corpus/search` or ingested via `/v1/corpus/ingest`.
- **Open-Access Working Papers (`NBER`, `arXiv`, `SSRN`, `BIS`, `Fed`):** `>= 40%` verbatim share.
- **Paywalled Monographs / Articles:** Never ingest `< 300w` paywall teasers into `/v1/corpus/ingest` and never fabricate quotes from memory. Achieve `>= 20%` verbatim grounding via open-access scholarly commentary or local vault pages and mark the paywalled source explicitly with a neutral `[Source Gap: paywalled]` `Premise -> Mechanism -> Implication` structural reconstruction.
- **Hard Zero-Spoiler Termination:** `manual_md` must terminate at the conceptual/worked-example boundary without leaking the solutions to the unit's assessment drills.
