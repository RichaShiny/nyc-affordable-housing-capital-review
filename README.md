# NYC affordable housing capital review

A Python dashboard that compares affordable housing proposals under a fixed NYC capital budget, screening financial feasibility and showing how funding priorities affect which households are served.

**[Family shelter forecast dashboard](forecast.html)** · Download and open the HTML file locally. Choose a 7-, 14-, 21- or 28-day outlook to compare ridge regression with a flat forecast over 52 weekly target dates. All data are embedded.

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

## NYC shelter demand forecast

[Data source and definitions](DATA.md) · [Four-week outlook](outlook.csv) · [All 208 backtest predictions](backtest.csv)

On December 29, 2026, NYC DHS reported 15,694 families with children in shelter. The model projects **15,445 families on January 26, 2027**, down 249. This is a citywide occupancy forecast. It cannot determine how many apartments to fund or whether shelter capacity can safely be reduced.

| Forecast date | Families | Ridge mean absolute error | Flat forecast mean absolute error |
|---|---:|---:|---:|
| Jan 5, 2027 | 15,619 | 53.06 | 53.60 |
| Jan 12, 2027 | 15,550 | 79.35 | 88.27 |
| Jan 19, 2027 | 15,492 | 104.17 | 121.88 |
| Jan 26, 2027 | 15,445 | 137.42 | 159.25 |

At four weeks, ridge reduced historical average absolute error by 13.7%. At one week, the advantage was less than one family. Compare upcoming actual counts with both forecasts before relying on this difference.

### How wide is the planning range?

| Horizon | Families in range | Observations covered |
|---|---:|---:|
| 7 days | 15,520–15,718 | 17/22 |
| 14 days | 15,404–15,696 | 17/22 |
| 21 days | 15,296–15,688 | 16/22 |
| 28 days | 15,229–15,661 | 17/22 |

For the January 26 outlook, the upper end is 216 families above the point estimate. Use that difference to stress-test staffing assumptions. The upper end is not a capacity ceiling.

Each range adds and subtracts the 22nd smallest of the selected model's 26 most recent absolute errors available in the backtest at the forecast origin. This rank rounds 0.80 × (26 + 1) up. The lower bound cannot fall below zero. The common backtest origin schedule ends December 1, so shorter horizons have older calibration data than the 28-day horizon.

The retrospective check uses the last 22 weekly origins, rebuilding each range from outcomes already observed by that date. It evaluates the currently selected model throughout, including dates used to select it. Overlapping observations, model selection and changes in occupancy patterns limit interpretation. The 80% target is not guaranteed.

### Reproduce the forecast

Tested with Python 3.13. The snapshot is included. To refresh it, run `python3 ingest.py` before forecasting. The table above describes the original snapshot.

```sh
python3 -m pip install -r requirements.txt
python3 forecast.py
python3 forecast_view.py
python3 -m unittest
```

Each horizon has a separate ridge regression with fixed regularization (alpha 100). Features measure changes over 1, 7, 14, 28 and 56 days. The target is the change from the forecast origin to the target date. Standardization and fitting use only examples with outcomes observed by the cutoff. The model assumes same-day census availability. Publication delays and historical revisions could change live performance.

The expanding-window backtest starts December 9, 2025 and advances weekly for 52 origins. Persistence carries forward the last observation. Each horizon uses the lower mean absolute error in families, with ties going to persistence. These scores guide model selection. The overlapping windows are correlated and there is no separate post-selection test period. Errors are historical averages, not prediction intervals.
