"""Package forecast results for offline review."""
import csv
import json
from ingest import ROOT, load


def read_rows(filename):
    with (ROOT / filename).open() as f:
        return [{k: v if k in ("origin", "target", "selected") else float(v)
                 for k, v in row.items()} for row in csv.DictReader(f)]


def render():
    outlook = read_rows("outlook.csv")
    history = read_rows("backtest.csv")
    latest, count = load()[-1]
    if {p["days"] for p in outlook} != {7, 14, 21, 28} or len(outlook) != 4:
        raise ValueError("Expected four weekly horizons")
    for p in outlook:
        dates = {r["target"] for r in history if r["days"] == p["days"]}
        if (len(dates) != 52 or p["origin"] != latest.isoformat()
                or p["persistence"] != count):
            raise ValueError("Refresh forecast.py before building the dashboard")
    data = json.dumps([outlook, history], separators=(",", ":")).replace("<", r"\u003c")
    return (ROOT / "forecast_template.html").read_text().replace("/*DATA*/", data)


if __name__ == "__main__":
    (ROOT / "forecast.html").write_text(render())
