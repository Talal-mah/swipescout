#!/usr/bin/env python3
"""Stops a publish when the offers look wrong.  python3 check.py offers.json [previously_published.json]
ALLOW_DROP=1 lets a publish through when a bank has really lost most of its offers."""
import collections, datetime as dt, json, os, re, sys

today = dt.date.today().isoformat()
def live(path): return [o for o in json.load(open(path)) if not o['e'] or o['e'] >= today]

rows, bad = live(sys.argv[1]), []
for o in rows:
    text = ' '.join(o.get(k, '') for k in ('m', 'o', 'd', 'v', 'l'))
    why = ('web code in the text' if re.search(r'<[a-zA-Z/]', text) else
           'garbled characters' if re.search('Ã|â€|Â', text) else
           'a cancellation fee, not an offer' if re.search(r'cancell?ation (fee|policy|charge)|fee retention', o['o'], re.I) else
           'one-off deal with no end date' if any(x.startswith('Only on') for x in o.get('x', [])) and not o['e'] else
           'link is not https' if not o['u'].startswith('https://') else '')
    if why: bad.append(f"{o['b']} | {o['m']}: {why}")
if not rows: bad.append('no current offers at all')
if len(sys.argv) > 2 and not os.environ.get('ALLOW_DROP'):
    now = collections.Counter(o['b'] for o in rows)
    for bank, n in collections.Counter(o['b'] for o in live(sys.argv[2])).items():
        if now[bank] < n * 0.5: bad.append(f'{bank}: {now[bank]} offers, the published site has {n}')
for line in bad[:30]: print('CHECK FAILED', line)
print(f'{len(rows)} current offers, {len(bad)} problems')
sys.exit(1 if bad else 0)
