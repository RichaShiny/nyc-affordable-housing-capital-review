import csv
import unittest

from forecast import HORIZONS, evaluate, predict
from ingest import ROOT, load


class ForecastTests(unittest.TestCase):
    def test_flat_series(self):
        for h in HORIZONS:
            self.assertEqual(predict([15000] * 730, h), 15000)

    def test_future_changes_do_not_affect_prediction(self):
        values = [v for _, v in load()]
        i, _, estimate, _ = next(evaluate(values, 28))
        values[i+1:] = [1] * (len(values) - i - 1)
        self.assertEqual(next(evaluate(values, 28))[2], estimate)

    def test_published_results(self):
        dates, values = zip(*load())
        with (ROOT / "backtest.csv").open() as f:
            log = list(csv.DictReader(f))
        with (ROOT / "outlook.csv").open() as f:
            outlook = list(csv.DictReader(f))
        self.assertEqual(len(log), 208)
        for h, row in zip(HORIZONS, outlook, strict=True):
            trials = list(evaluate(values, h))
            self.assertEqual(len(trials), 52)
            saved = [r for r in log if int(r["days"]) == h]
            for (i, actual, estimate, baseline), r in zip(trials, saved, strict=True):
                self.assertEqual(list(r.values()), list(map(str, (
                    dates[i], dates[i+h], h, actual, estimate, baseline))))
            scores = [sum(abs(t[1]-t[j]) for t in trials)/52 for j in (2, 3)]
            self.assertEqual([float(row[k]) for k in ("ridge_mae", "persistence_mae")],
                             [round(s, 2) for s in scores])
            expected = predict(values, h) if scores[0] < scores[1] else values[-1]
            self.assertEqual(int(row["forecast"]), expected)
