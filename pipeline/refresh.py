#!/usr/bin/env python3
"""Re-collect offers and rebuild ../index.html.   python3 refresh.py          (collect and build)
                                                 python3 refresh.py --build  (build from saved data)
Commercial Bank and American Express need a browser, so their saved data is reused: see REFRESH.md."""
import json, os, shutil, subprocess, sys, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, SCRIPTS = os.path.join(HERE, 'data'), os.path.join(HERE, 'scripts')
BANKS = ['ntb', 'ntbregional', 'hnb', 'ndb', 'boc', 'peoples', 'dfcc', 'seylan', 'sampath']  # ntb must come before ntbregional

def run(script, *args, check=True):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], cwd=DATA, check=check)

def count(path):
    try: return sum(1 for r in json.load(open(path)) if r.get('valid') or r.get('end') or r.get('detail'))   # records with real content
    except Exception: return 0

def records(path):
    try: return len(json.load(open(path)))
    except Exception: return 0

warnings = []
if '--build' not in sys.argv:
    for b in BANKS:
        path = os.path.join(DATA, f'data_{b}.json')
        old = count(path)
        if old: shutil.copy(path, path + '.bak')
        ok = run('collect.py', b, check=False).returncode == 0
        new = count(path)
        if not ok or new < old * 0.5:   # site changed or was down: keep what we had
            if old: shutil.copy(path + '.bak', path)
            warnings.append(f'{b}: got {new}, had {old}. Kept the old data; the site may have changed.')
        if os.path.exists(path + '.bak'): os.remove(path + '.bak')
for b in ['combank', 'amex']:
    age = (dt.datetime.now() - dt.datetime.fromtimestamp(os.path.getmtime(os.path.join(DATA, f'data_{b}.json')))).days
    if age > 20: warnings.append(f'{b}: saved data is {age} days old. See REFRESH.md.')
if '--build' not in sys.argv:
    path = os.path.join(DATA, 'offers_amana.json')
    saved = open(path, 'rb').read() if os.path.exists(path) else None
    old = records(path)
    ok = run('amana.py', check=False).returncode == 0
    if saved is not None and (not ok or records(path) < old * 0.5):
        with open(path, 'wb') as f: f.write(saved)
        warnings.append(f'amana: collection failed or shrank. Kept the old {old} offers.')
run('normalize.py')
run('build.py', os.path.join(HERE, '..', 'index.html'), os.path.join(SCRIPTS, 'template.html'))
print('\nBuilt index.html.')
for w in warnings: print('WARNING', w)
