import csv
import unittest

from forecast import bounds, evaluate, range_summary
from ingest import ROOT, load


class RangeTests(unittest.TestCase):
    def test_cutoff_and_rank(self):
        trials = [(i, i, 0, i) for i in range(40)]
        # At origin 32, only observations 0..25 have resolved.
        self.assertEqual(bounds(trials, 32, 7, 2, 10), (0, 31))
        self.assertEqual(bounds(trials, 32, 7, 3, 10), (10, 10))
        with self.assertRaises(ValueError):
            bounds(trials, 31, 7, 2, 10)

    def test_rolling_window(self):
        trials = [(i, i, 0, i) for i in range(40)]
        self.assertEqual(bounds(trials, 42, 7, 2, 100), (69, 131))

    def test_published_ranges(self):
        values = [n for _, n in load()]
        with (ROOT / "outlook.csv").open() as f:
            for row in csv.DictReader(f):
                h = int(row["days"])
                col = 2 if row["selected"] == "ridge" else 3
                result = range_summary(list(evaluate(values, h)), h, col,
                                       int(row["forecast"]), len(values)-1)
                self.assertEqual(result, tuple(int(row[k]) for k in
                                                ("lower", "upper", "hits", "evaluated")))
                self.assertEqual(result[-1], 22)
