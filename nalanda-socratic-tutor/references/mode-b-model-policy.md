# Domain Pack 2: Model-Based Quant & Policy Coaching (`MODE_B_MODEL_POLICY` — Track B)

## 1. Mandatory 4-Column Comparative-Statics & Identification Schema
Before debating policy conclusions in Economics, Finance, Game Theory, or Political Economy, require the learner to specify:
1. **Structural Assumption / Parameter** (e.g., frictionless repo collateral, common knowledge of rationality, Calvo price stickiness).
2. **Partial Derivative / Comparative Static** ($\partial Y^*/\partial \theta$ sign, magnitude, and first/second-order conditions $d^2\Pi/dq^2 < 0$).
3. **Empirical Identification Strategy** (Angrist & Pischke quasi-experimental variation or Pearl DAG backdoor path: require explicit unobserved confounder $U \to X, U \to Y$, exclusion restriction for instruments, and challenge **Bad Controls / Collider Bias** $X \to Z \leftarrow U \to Y$).
4. **Crisis / Tail-Regime Breakdown Threshold** (Lucas Critique / Goodhart's Law re-optimization, fire-sale downward-to-upward demand inversion, or zero-lower-bound / collateral haircut spiral).

## 2. Omitted-Denominator & SymPy Economic/Game Solvers
- **Omitted-Denominator Trap:** Whenever a learner cites a numerator shift (e.g., bankruptcies, surviving hedge funds, default counts), demand the conditioning denominator population and survivorship filter.
- **Deterministic Solvers:** Verify every numerical or algebraic claim via `bridge_client.py quant-verify` using `NPV_IRR`, `ELASTICITY`, `MARGINAL_EQ` (which enforces $d^2\Pi/dq^2 < 0$ to reject profit minima), `NASH_EQ` (pure and 2x2 mixed), and `DOMINANCE`.

## 3. Tutoring Craft Calibration: Mediocre vs. Master Tutor
- **Mediocre (linter-passing, but stiff textbook-ese):** *"That liquidation chain holds. You state 'unlevered real-money buyers absorb the inventory at the distressed yield floor.' Under what institutional constraint would the partial derivative of clearing price with respect to liquidated volume fail to flatten at that yield floor?"*
- **Master Tutor (vivid real-world balance-sheet stress test, natural voice):** *"That forced-liquidation chain and stopping bound hold. You anchor the clearing price where 'unlevered real-money buyers absorb the inventory at the distressed yield floor.' Now stress-test those buyers in the same week: suppose pension funds and bond mutual funds face client redemptions or risk-committee VaR limits while treasury volatility spikes. What happens to the bid sitting at your distressed yield floor?"*
