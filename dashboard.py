"""Generate the offline capital review dashboard."""
from html import escape
from review import ROOT, read, review, select, total


def panel(rows, budget, goal):
    group = select(rows, budget, goal)
    spend = total(group, 'request_m')
    homes = total(group, 'homes')
    unit = f'${spend*1e6/homes:,.0f}' if homes else '—'
    metrics = [(f'${spend}M','Recommended'), (homes,'Affordable homes'),
               (total(group,'deep'),'Homes ≤30% AMI'), (unit,'City cost / home'),
               (f'${budget-spend}M','Unallocated')]
    out = '<section>'+''.join(f'<div><strong>{x}</strong>{y}</div>' for x,y in metrics)+'</section>'
    for p in sorted(rows, key=lambda p: (p not in group, bool(p['flags']))):
        state = 'Advance' if p in group else 'Hold' if p['flags'] else 'Reserve'
        action = ' · '.join(p['flags']) or ('Proceed to detailed review' if p in group
                                            else 'Eligible but outside selected portfolio')
        out += f"""<details><summary><b>{escape(p['name'])}<small>{escape(p['borough'])}</small></b>
        <span>${p['request_m']}M</span><span>{p['homes']} / {p['deep']}</span>
        <span>{p['coverage']:.2f}×</span><em class="{state}">{state}</em></summary>
        <article><b>{escape(action)}</b><br>Development cost ${p['cost_m']}M · Equity ${p['equity_m']}M ·
        Debt ${p['debt_m']}M · City request ${p['request_m']}M · Plan limit ${p['plan_m']}M<br>
        Annual net operating income ${p['noi']:,.0f} · Annual debt service ${p['service']:,.0f}
        · City request per home ${p['request_m']*1e6/p['homes']:,.0f}</article></details>"""
    return out


if __name__ == '__main__':
    proposals = read()
    panels = []
    for v in (5, 10):
        rows = [review(p, v) for p in proposals]
        for b in (40, 50, 60):
            for goal in ('homes', 'deep'):
                panels.append(f'<div hidden id="v{v}-{b}-{goal}">{panel(rows,b,goal)}</div>')
                g = select(rows,b,goal)
                print(v,b,goal,*(total(g,k) for k in ('request_m','homes','deep')),
                      ', '.join(p['name'] for p in g))
    template = (ROOT/'template.html').read_text()
    (ROOT/'index.html').write_text(template.replace('<!--RESULTS-->', ''.join(panels)))
