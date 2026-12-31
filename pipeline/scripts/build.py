#!/usr/bin/env python3
"""Build one site:  python3 build.py OUT.html template.html [config.json]
Reads offers.json, logos.json, app.png and (optionally) merchant_logos.json from the current folder.
Without a config it builds the site described by lk.json next to this script.
COLLECTED=YYYY-MM-DD keeps the right "Updated" date when old data is rebuilt."""
import sys, os, re, json, base64, html, datetime as dt

CATEGORIES = ['Dining', 'Hotels', 'Supermarkets', 'Travel', 'Fashion', 'Jewellery', 'Health & Beauty',
              'Home & Electronics', 'Online', 'Auto', 'Instalments', 'Other']
TODAY = dt.date.today().isoformat()
NETS = {'amex': 'Amex', 'visa': 'Visa', 'mastercard': 'Mastercard', 'jcb': 'JCB', 'knet': 'KNET', 'jaywan': 'Jaywan'}
e = html.escape

def read_json(path):
    with open(path) as f: return json.load(f)

def inline_json(value, **kw):
    """JSON that is safe inside a <script> tag."""
    return json.dumps(value, ensure_ascii=False, **kw).replace('</', '<\\/')

def current(rows): return [r for r in rows if not r['e'] or r['e'] >= TODAY]

# ---- plain HTML for viewers that do not run scripts (WhatsApp and Files previews) ----
def until(r):
    return f"until {dt.date.fromisoformat(r['e']):%d %b %Y}" if r['e'] else 'no end date stated'

def who(r):
    return [', '.join(NETS.get(n, n) for n in r['n']), ' and '.join(r['t'])]

def limits(r):
    out = ['selected card levels only'] if r['r'] else []
    if r['w']: out.append(', '.join(r['w']) + ' only')
    return out + r.get('x', []) + [until(r)]

def card(r, colour, line, attrs=''):
    return (f'<article class="offer" style="--c:var(--c-{colour})"{attrs}><h3>{e(r["m"])}</h3>'
            f'<div>{e(r["o"])}</div><div class="muted">{e(line)}</div></article>')

def dining_list(rows):
    """Dining offers, by bank."""
    out, bank = [], None
    for r in sorted(current(r for r in rows if r['c'] == 'Dining'), key=lambda r: (r['b'], -r['p'], r['m'])):
        if r['b'] != bank:
            bank = r['b']; out.append(f'<h2>{e(bank)}</h2>')
        out.append(card(r, 'dining', ' · '.join(who(r) + limits(r))))
    return ''.join(out)

def full_list(rows, bank_order):
    """Every offer, with category and bank buttons that work by CSS alone. For a file that is not hosted."""
    rows = current(rows)
    cats = [c for c in CATEGORIES if any(r['c'] == c for r in rows)]
    banks = [b for b in bank_order if any(r['b'] == b for r in rows)]
    css = ['.nj{grid-column:1/-1}.nj article{margin-bottom:10px}.nj input{position:absolute;opacity:0;width:1px;height:1px}.nj label{display:inline-block;padding:10px 15px;margin:0 6px 8px 0;border-radius:99px;background:var(--card);cursor:pointer}',
           '.nj input:checked+label{background:var(--ink);color:var(--bg)}.nj input:focus-visible+label{outline:3px solid var(--c-dining)}.nj h2{font-size:1rem;margin:4px 0 8px}']
    def chips(group, title, names):
        out = [f'<h2>{title}</h2><div role="radiogroup" aria-label="{title}">']
        for i, name in enumerate(['All'] + names):
            out.append(f'<input type="radio" name="nj{group}" id="nj{group}{i}"{" checked" if not i else ""}><label for="nj{group}{i}">{e(name)}</label>')
            if i: css.append(f'.nj:has(#nj{group}{i}:checked) article:not([data-{group}="{i}"]){{display:none}}')
        return ''.join(out) + '</div>'
    out = [chips('c', 'Category', cats), chips('b', 'Bank', banks)]
    for r in sorted(rows, key=lambda r: (cats.index(r['c']), -r['p'], r['m'])):
        out.append(card(r, 'dining' if r['c'] == 'Dining' else 'other', ' · '.join([r['c'], r['b']] + who(r) + limits(r)),
                        f' data-c="{cats.index(r["c"]) + 1}" data-b="{banks.index(r["b"]) + 1}"'))
    return '<div class="nj"><style>' + ''.join(css) + '</style>' + ''.join(out) + '</div>'

SIMPLE_VIEW = ('<strong>This is the simple view.</strong> Pick a category or bank below. Search and “Add my cards” work when the file '
               'is opened in a web browser on a computer (usually on Android too). iPhones show this simple view only.')

def section(template, name, replace=None):
    """Drop the <!--name--> markers round a part of the template, or swap that part for `replace`."""
    pattern = rf'<!--{name}-->(.*?)<!--/{name}-->'
    out, n = re.subn(pattern, lambda m: m[1] if replace is None else replace, template, flags=re.S)
    assert n == 1, f'template needs exactly one {name} section'
    return out

def main(out_path, template_path, config_path=None):
    cfg = read_json(config_path or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lk.json'))
    rows = read_json('offers.json')

    shown = rows
    if os.path.exists('merchant_logos.json'):   # merchant -> logo file next to the built page
        logo_of, site = read_json('merchant_logos.json'), os.path.dirname(os.path.abspath(out_path))
        usable = {m: f for m, f in logo_of.items() if f.startswith('data:') or os.path.exists(os.path.join(site, f))}
        shown = [dict(r, g=usable[r['m']]) if r['m'] in usable else r for r in rows]

    offline = cfg.get('offline')
    with open(template_path) as f: template = f.read()
    template = section(template, 'nojs', SIMPLE_VIEW if offline else None)
    template = section(template, 'counter', '' if offline else None)   # a sent file counts nothing
    with open('app.png', 'rb') as f: touch = 'data:image/png;base64,' + base64.b64encode(f.read()).decode()
    with open('logos.json') as f: logos = f.read()
    collected = dt.date.fromisoformat(os.environ.get('COLLECTED') or TODAY)
    values = {
        'APPNAME': cfg['appname'], 'PLACE': cfg['place'], 'SUB': e(cfg['sub']), 'TOUCH': touch, 'LOGOS': logos,
        'CFG': inline_json({k: cfg[k] for k in ('key', 'event', 'banks', 'nets', 'cat', 'tiers', 'rules') if k in cfg}),
        'NBANKS': str(len({r['b'] for r in rows} - {'Visa', 'Mastercard'})),
        'SUPERMARKETS': 'supermarkets, ' if any(r['c'] == 'Supermarkets' for r in rows) else '',
        'DATE': f'{collected:%d %b %Y}', 'APPDATE': f'{dt.date.today():%d %b %Y}',
        'DATA': inline_json(shown, separators=(',', ':')),
        'STATIC': full_list(rows, cfg['banks']) if offline else dining_list(rows),
    }
    page = re.sub(r'__([A-Z]+)__', lambda m: values[m[1]], template)   # one pass: offer text is never re-read
    with open(out_path, 'w') as f: f.write(page)

if __name__ == '__main__':
    main(*sys.argv[1:])
