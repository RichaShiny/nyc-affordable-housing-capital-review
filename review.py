"""Illustrative capital review. Run with Python 3.10+."""
import csv
from pathlib import Path
from itertools import combinations

ROOT = Path(__file__).resolve().parent
RATE, MONTHS, MIN_COVER = .05 / 12, 360, 1.15


def read():
    with (ROOT / 'proposals.csv').open() as f:
        rows = [{k: v if k in ('name', 'borough', 'missing') else int(v)
                 for k, v in row.items()} for row in csv.DictReader(f)]
    if len({r['name'] for r in rows}) != len(rows):
        raise ValueError('Duplicate proposal')
    for r in rows:
        if (not 0 <= r['homes_at_or_below_30pct_ami'] <= r['homes']
                or min(r['homes'], r['debt_m'], r['request_m']) <= 0
                or any(v < 0 for v in r.values() if isinstance(v, int))):
            raise ValueError(r['name'])
    return rows


def review(p, vacancy=5):
    noi = p['homes'] * (12 * p['avg_monthly_rent'] * (1 - vacancy / 100)
                        - p['annual_opex_per_home'])
    service = p['debt_m'] * 1e6 * RATE * 12 / (1 - (1 + RATE)**-MONTHS)
    gap = p['cost_m'] - p['equity_m'] - p['debt_m'] - p['request_m']
    flags = []
    if gap:
        flags.append(f'Reconcile ${abs(gap)}M ' + ('shortfall' if gap > 0 else 'surplus'))
    if p['request_m'] > p['plan_m']:
        flags.append('Resolve plan overrun')
    if p['missing']:
        flags.append('Obtain ' + p['missing'].lower())
    if noi / service < MIN_COVER:
        flags.append('Revisit debt sizing')
    return dict(p, deep=p['homes_at_or_below_30pct_ami'], noi=noi, service=service,
                coverage=noi/service, gap=gap, flags=flags)


def total(group, field):
    return sum(p[field] for p in group)


def select(rows, budget, goal):
    ready = [p for p in rows if not p['flags']]
    groups = (g for n in range(len(ready)+1) for g in combinations(ready, n)
              if total(g, 'request_m') <= budget)
    secondary = 'deep' if goal == 'homes' else 'homes'
    return max(groups, key=lambda g: (total(g, goal), total(g, secondary),
                                     -total(g, 'request_m')))
