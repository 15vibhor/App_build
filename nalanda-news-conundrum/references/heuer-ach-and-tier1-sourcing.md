# Tier-1 Live Web Sourcing (`14-30d`), Multi-POV Neutrality & Heuer ACH Diagnosticity Matrix

## 1. Domain Rotation Policy (14 Nalanda Domains)

Before researching a conundrum, run:
```bash
python3 scripts/bridge_client.py route --requested-mode conundrum
```
Inspect `recent_conundrum_domains` (last 2 consecutive conundrum domains). Select a `domain_l1` strictly outside that 2-element window. Pass `--recent-domains-json` to `scripts/conundrum_cli.py validate-brief` to enforce rotation deterministically.

## 2. Tier-1 / Tier-2 Live Web Source Requirements

Every conundrum brief must be grounded by a fresh-context Room-0/Architect subagent (`role: "Two-Room Conundrum Architect"`) using native `google:search` + full-page `google:browse` plus local `[CORPUS]` theory via `bridge_client.py corpus-search`:

- **Minimum Count:** At least **3 distinct** `[LIVE_WEB]` primary or working-paper sources.
- **Unpaywalled Full-Text Floor (`>= 300` words):** Every source must yield at least 300 words of readable primary text (`pre_extracted_text` ingested via `bridge_client.py corpus-ingest`). Never summarize `< 300w` paywall teasers from `ft.com`, `wsj.com`, `economist.com`, or `bloomberg.com` — they fail `SOURCE_N_PAYWALL_OR_STUB_BELOW_300W`.
- **Freshness Window (`14-30` days):** Prefer events and publications within the last `14` days; hard ceiling is `30` days (`age_days <= 30`, otherwise fails `SOURCE_N_STALE_OLDER_THAN_30D`).
- **Approved Tier-1 / Tier-2 Primary Domains:** Central banks and multilateral institutions (`federalreserve.gov`, `ecb.europa.eu`, `bis.org`, `imf.org`, `rbi.org.in`), regulators and courts (`sec.gov`, `supremecourt.gov`, `ftc.gov`, `ec.europa.eu`), working-paper repositories and research institutes (`nber.org`, `arxiv.org`, `cepr.org`, `piie.com`, `brookings.edu`), and unpaywalled wire services (`reuters.com`, `apnews.com`).
- **Multi-POV Floor (`>= 2` Opposing POVs):** Tag each source with its empirical or doctrinal stance (`POV_A`, `POV_B`, optionally `POV_C`). Single-POV briefs fail `SINGLE_POV_BIAS`.

## 3. Neutrality & Two-Room Sealing Protocol

- **Zero Editorial Bias:** Remove loaded phrases (`obviously correct`, `undeniably superior`, `reckless folly`, `foolish policymakers`, `easy win-win`) and leading quiz nudges from `public_brief`.
- **Two-Room Vault Sealing:** Seal empirical counter-data, second-order incentive traps, and rubric invariants (`K1..K3`) via `bridge_client.py session-rubric-seal`. Return only `public_brief` (neutral dilemma framing, source citations, and `competing_hypotheses` with `k >= 3`) to Room 1.
- **Mandatory Pre-Launch CLI Check:**
  ```bash
  python3 scripts/conundrum_cli.py validate-brief --file /tmp/conundrum_brief.json --recent-domains-json '["Finance","Economics"]'
  ```

## 4. Heuer's Row-Wise Diagnosticity Matrix (ACH)

Derived from Richards Heuer's *Psychology of Intelligence Analysis* (Chapter 8):

1. **Matrix Setup:** Represent $k \ge 3$ mutually competing hypotheses $\{H_1, H_2, H_3, \dots, H_k\}$ as columns and evidence items or learner inquiry probes $E_1 \dots E_m$ as rows.
2. **Compatibility Scoring:** Score each evidence item $E_i$ across every hypothesis $H_j$ on the 5-point scale $s_{i,j} \in \{-2, -1, 0, +1, +2\}$ (`-2` = strongly inconsistent, `0` = neutral/irrelevant, `+2` = strongly consistent).
3. **Row-Variance Diagnosticity Formula:**
   $$D_{\text{var}}(E_i) = \frac{1}{k}\sum_{j=1}^k (s_{i,j} - \bar{s}_i)^2$$
   Run:
   ```bash
   python3 scripts/conundrum_cli.py check-ach-probe --scores-json '[1, 1, 1]'
   ```
4. **Acceptance Threshold (`D_var >= 0.20`):**
   - If `diagnostic == false` (`D_var < 0.20`, e.g., `[+1, +1, +1]` giving `row_variance: 0.0`), **reject the probe** as `NON_DIAGNOSTIC_BACKGROUND_NOISE_REJECTED`.
   - Do **not** reward confirmation-seeking background questions. Demand a discriminating probe that creates row asymmetry across $H_1, H_2, H_3$ along one of four axes:
     1. **Actor Incentives** (divergent payoff structures or institutional mandates)
     2. **Quantitative Magnitudes** (thresholds, balance-sheet capacity, elasticities, fiscal limits)
     3. **Discriminating Observables** (data points that falsify at least one hypothesis while surviving another)
     4. **Second-Order Breaks** (feedback loops, regulatory arbitrage, or retaliation dynamics)

## 5. Genuine Dilemma Bar & Quantitative Anchor Standard (For the Conundrum Architect)

Neutral prose alone does not guarantee a high-rigor conundrum; a technically neutral brief can still be lopsided or bland. Before sealing `public_brief`, the **Two-Room Conundrum Architect** must verify four editorial standards:

1. **Credible Institutional Champions on Both Sides:** Both `POV_A` and `POV_B` must reflect serious arguments held by real policymakers, central bankers, jurists, or economists—never a strawman or fringe caricature.
2. **Real Unavoidable Sacrifice:** Choosing `POV_A` must incur a tangible, documentable cost (fiscal, legal, geopolitical, or distributional), and choosing `POV_B` must incur a distinct competing cost. If a "win-win" solution exists without trade-offs, discard the topic.
3. **At Least One Concrete Quantitative Anchor in `public_brief`:** Embed at least one verifiable number from the `[LIVE_WEB]` sources—such as a basis-point spread, capital ratio, tariff rate, budget share, capacity limit, or statutory deadline—so the learner can reason with magnitudes rather than abstract adjectives.
4. **Asymmetric `sealed_ammo` Reserve:** Ensure the sealed vault contains at least one empirical counter-fact or historical precedent against `POV_A` and one against `POV_B` so Room 1 can deliver an authentic Empirical Counter-Strike regardless of which side the learner defends.
