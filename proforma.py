"""Ten-year operating projections for the fictional housing proposals."""
import csv

from review import MIN_COVER, ROOT, read, review

# Vacancy, annual rent growth, annual operating expense growth in percent.
SCENARIOS = {"Base": (5, 2, 3), "Downside": (10, 1, 4)}


def project(proposal, scenario):
    vacancy, rents, costs = SCENARIOS[scenario]
    service = review(proposal)["service"]
    for offset in range(10):
        gross = (proposal["homes"] * 12 * proposal["avg_monthly_rent"]
                 * (1 + rents / 100) ** offset)
        loss = gross * vacancy / 100
        expenses = (proposal["homes"] * proposal["annual_opex_per_home"]
                    * (1 + costs / 100) ** offset)
        noi = gross - loss - expenses
        yield dict(name=proposal["name"], scenario=scenario, year=offset + 1,
                   gross_rent=gross, vacancy_loss=loss, operating_expenses=expenses,
                   noi=noi, debt_service=service, cash_after_debt=noi - service,
                   coverage=noi / service, below_threshold=noi / service < MIN_COVER)


def summarize(rows):
    breach = next((r["year"] for r in rows if r["below_threshold"]), None)
    return (breach, min(r["coverage"] for r in rows),
            sum(max(0, -r["cash_after_debt"]) for r in rows))


def export():
    rows = [row for p in read() for s in SCENARIOS for row in project(p, s)]
    with (ROOT / "proforma.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 4 if k == "coverage" else 2)
                             if isinstance(v, float) else v for k, v in row.items()})
    print("Proposal | Scenario | First year below threshold | Minimum coverage | Deficits")
    for p in read():
        for scenario in SCENARIOS:
            year, low, deficit = summarize(list(project(p, scenario)))
            print(f"{p['name']} | {scenario} | {year or 'None'} | {low:.2f}× | ${deficit:,.0f}")


if __name__ == "__main__":
    export()
