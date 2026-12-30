# NYC affordable housing capital review

A Python dashboard that compares affordable housing proposals under a fixed NYC capital budget, screening financial feasibility and showing how funding priorities affect which households are served.

Open [index.html](index.html) locally in a browser. Change the funding cap, policy objective or vacancy rate, then expand a proposal to see its financing and outstanding issues. All proposals, rents, income targets and review assumptions are fictional. This independent portfolio exercise does not describe official city policy.

## Decision brief | $50 million capital round

**Advance Linden Yard and Harbor Steps for detailed review.** Together they request $28 million for 162 homes, including 90 targeted to households earning at most 30% of area median income (AMI). Both remain eligible at 10% vacancy. Keep the remaining $22 million uncommitted until the third project's rental assumptions are verified.

At 5% vacancy, the choice of a third project depends on the policy goal.

| Priority | Third project | Total request | All homes | Homes ≤30% AMI | City request per home |
|---|---|---:|---:|---:|---:|
| Most affordable homes overall | Orchard Row | $50M | 312 | 105 | $160,256 |
| Most homes at or below 30% AMI | Juniper Place | $49M | 267 | 153 | $183,521 |

If deeper affordability is the priority, favor Juniper Place. This targets 48 additional homes to the lowest income band while delivering 45 fewer homes overall. The city would spend $1 million less, but its contribution per home would rise by about $23,265.

**Before advancing a third project**, request rent rolls, vacancy evidence and revised loan terms. At 10% vacancy, annual net operating income covers debt service only 1.14 times for Juniper and 1.09 times for Orchard. Both fall below the exercise's 1.15 threshold. Ask Maple Walk for its equity commitment as a potential backup. It passes the stressed financial screen.

## Reproduce the review

Run with Python 3.10 or later. No packages or network access are required.

```sh
python3 dashboard.py
python3 -m unittest
```

Edit [proposals.csv](proposals.csv) and rerun to regenerate the dashboard from template.html. Fields ending in _m use whole millions of dollars. Rent and operating expenses use dollars per home. A blank missing field means the simulated file is complete.

1. Reconcile development cost against equity, debt and the city request. Hold any imbalance, missing document or request above the project's plan limit.
2. Multiply occupied rental revenue per home by the unit count and subtract operating expenses across all units. Divide this annual net operating income by 12 monthly payments on a fully amortizing 30-year loan at 5% fixed interest. Apply the coverage threshold before rounding.
3. Enumerate every combination of eligible whole projects under the cap. Maximize the chosen home count, break ties using the other count, then prefer lower spending. Remaining ties follow enumeration order. This exhaustive method suits small portfolios.

The model assumes all homes are affordable and accepts income targeting as reported. It cannot establish rent compliance, tenant eligibility or legal readiness. It omits construction timing, subsidy duration, operating subsidies and future rent or expense growth. City cost per home measures only the proposed capital contribution.

## Ten-year operating pro forma

[View the 160 annual projections](proforma.csv) or run `python3 proforma.py` to regenerate the CSV and print a project summary. Run `python3 -m unittest` after regeneration.

**Request an expense contingency plan for both shortlisted projects.** Under the downside assumptions, Linden Yard falls below the 1.15× coverage target in year 6 and Harbor Steps in year 7. Both still generate enough income to pay debt service throughout the decade. Ask each sponsor which expenses can be controlled and how it would restore the coverage margin.

| Proposal | Lowest base coverage | Lowest downside coverage | First downside year below 1.15× | Sum of downside cash deficits |
|---|---:|---:|---:|---:|
| Linden Yard | 1.34× | 1.04× | 6 | $0 |
| Harbor Steps | 1.34× | 1.08× | 7 | $0 |
| Orchard Row | 1.18× | 1.00× | 1 | $0 |
| Juniper Place | 1.26× | 0.90× | 1 | $136,311 |

For the third award, request a reserve or operating support proposal from Juniper Place. Orchard Row stays marginally cash-positive under the same assumptions, though its minimum coverage rounds to 1.00×.

| Illustrative scenario | Vacancy | Annual rent growth | Annual expense growth |
|---|---:|---:|---:|
| Base | 5% | 2% | 3% |
| Downside | 10% | 1% | 4% |

Year 1 matches the dashboard at the corresponding vacancy rate. From year 2, rents and expenses compound independently while debt payments stay fixed. Cash after debt equals net operating income less debt service. Deficits sum negative years in nominal dollars without crediting earlier surpluses. Coverage flags use unrounded values. The projection excludes reserve withdrawals, capital replacements and refinancing. It leaves the dashboard's initial eligibility decisions unchanged.
