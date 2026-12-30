"""Extract the NYC DHS daily family shelter census."""
import csv
from datetime import date, timedelta
from io import TextIOWrapper
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
URL = "https://data.cityofnewyork.us/resource/k46n-sa2m.csv?$limit=50000"
FIELD = "families_with_children_in_shelter"


def validate(rows):
    data = sorted((date.fromisoformat(r["date_of_census"][:10]), int(r[FIELD]))
                  for r in rows)
    if not data or len(data) >= 50000 or any(n < 0 for _, n in data):
        raise ValueError("Empty, potentially truncated or negative census")
    for (a, _), (b, _) in zip(data, data[1:]):
        if b - a != timedelta(days=1):
            raise ValueError(f"Duplicate or missing census date between {a} and {b}")
    return data


def load():
    with (ROOT / "families.csv").open() as f:
        return validate(csv.DictReader(f))


def save(stream):
    data = validate(csv.DictReader(stream))
    with (ROOT / "families.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["date_of_census", FIELD])
        writer.writerows(data)


if __name__ == "__main__":
    with urlopen(URL, timeout=60) as response:
        save(TextIOWrapper(response, encoding="utf-8-sig"))
