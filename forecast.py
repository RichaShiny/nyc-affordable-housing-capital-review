"""Direct forecasts of NYC family shelter occupancy at weekly horizons."""
import csv
from datetime import timedelta

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ingest import ROOT, load

HORIZONS = (7, 14, 21, 28)
LAGS = (1, 7, 14, 28, 56)


def predict(history, horizon):
    # Fit changes instead of levels so the latest census anchors the forecast.
    y = np.asarray(history, dtype=float)
    if len(y) < max(LAGS) + horizon + 30:
        raise ValueError("Insufficient history")
    t = np.arange(max(LAGS), len(y))
    x = np.column_stack([y[t] - y[t - lag] for lag in LAGS])
    train = t[:-horizon]
    model = make_pipeline(StandardScaler(), Ridge(alpha=100))
    model.fit(x[:-horizon], y[train + horizon] - y[train])
    return max(0, round(y[-1] + model.predict(x[-1:])[0]))


def evaluate(values, horizon):
    # Every horizon uses the same 52 origins. No labels after each cutoff.
    last = len(values) - 1 - max(HORIZONS)
    for i in range(last - 51 * 7, last + 1, 7):
        yield i, values[i + horizon], predict(values[:i + 1], horizon), values[i]


def bounds(trials, origin, horizon, column, center):
    """Use the 26 latest resolved errors at this origin for one fixed model."""
    errors = [abs(row[1] - row[column]) for row in trials
              if row[0] + horizon <= origin][-26:]
    if len(errors) < 26:
        raise ValueError("Need 26 resolved errors")
    # ceil(0.80 * (26 + 1)) = 22, indexed from one.
    radius = sorted(errors)[21]
    return max(0, center - radius), center + radius


def range_summary(trials, horizon, column, center, origin):
    # Use identical evaluation dates across horizons, allowing 4 weeks to resolve.
    hits = 0
    for row in trials[30:]:
        low, high = bounds(trials, row[0], horizon, column, row[column])
        hits += low <= row[1] <= high
    return (*bounds(trials, origin, horizon, column, center), hits, len(trials[30:]))


def run(data):
    dates, values = zip(*data)
    if len(values) < 730:
        raise ValueError("At least two years of daily data required")
    with (ROOT / "backtest.csv").open("w") as audit, (ROOT / "outlook.csv").open("w") as output:
        log = csv.writer(audit, lineterminator="\n")
        summary = csv.writer(output, lineterminator="\n")
        log.writerow(["origin", "target", "days", "actual", "ridge", "persistence"])
        summary.writerow(["origin", "target", "days", "ridge", "persistence",
                          "ridge_mae", "persistence_mae", "selected", "forecast",
                          "lower", "upper", "hits", "evaluated"])
        for h in HORIZONS:
            trials = list(evaluate(values, h))
            for i, actual, estimate, baseline in trials:
                log.writerow([dates[i], dates[i+h], h, actual, estimate, baseline])
            errors = [np.mean([abs(r[1] - r[col]) for r in trials]) for col in (2, 3)]
            estimate = predict(values, h)
            use_ml = errors[0] < errors[1]
            center = estimate if use_ml else values[-1]
            limits = range_summary(trials, h, 2 if use_ml else 3, center, len(values)-1)
            summary.writerow([dates[-1], dates[-1] + timedelta(days=h), h, estimate,
                              values[-1], *(round(e, 2) for e in errors),
                              "ridge" if use_ml else "persistence",
                              center, *limits])


if __name__ == "__main__":
    run(load())
