import csv
import unittest

from proforma import SCENARIOS, project, summarize
from review import ROOT, read, review


class ProjectionTests(unittest.TestCase):
    def test_matches_original_underwriting(self):
        for p in read():
            for scenario, (vacancy, rents, costs) in SCENARIOS.items():
                rows = list(project(p, scenario))
                original = review(p, vacancy)
                for key in ("noi", "service", "coverage"):
                    field = "debt_service" if key == "service" else key
                    self.assertAlmostEqual(rows[0][field], original[key])
                self.assertEqual([r["year"] for r in rows], list(range(1, 11)))
                self.assertAlmostEqual(rows[-1]["gross_rent"],
                                       rows[0]["gross_rent"] * (1 + rents / 100)**9)
                self.assertAlmostEqual(rows[-1]["operating_expenses"],
                                       rows[0]["operating_expenses"] * (1 + costs / 100)**9)

    def test_coverage_and_deficits_are_distinct(self):
        results = {p["name"]: summarize(list(project(p, "Downside"))) for p in read()}
        for name, year in [("Linden Yard", 6), ("Harbor Steps", 7)]:
            first, minimum, deficit = results[name]
            self.assertEqual(first, year)
            self.assertGreater(minimum, 1)
            self.assertEqual(deficit, 0)
        self.assertEqual(round(results["Juniper Place"][2]), 136311)

    def test_published_data(self):
        with (ROOT / "proforma.csv").open() as f:
            actual = list(csv.DictReader(f))
        expected = [r for p in read() for s in SCENARIOS for r in project(p, s)]
        for row, saved in zip(expected, actual, strict=True):
            for key, value in row.items():
                if isinstance(value, float):
                    value = round(value, 4 if key == "coverage" else 2)
                self.assertEqual(str(value), saved[key])
