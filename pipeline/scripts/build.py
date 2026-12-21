import sys,json,base64,html,datetime as dt
data=open('offers.json').read().replace('</','<\\/')
logos=open('logos.json').read()
touch='data:image/png;base64,'+base64.b64encode(open('app.png','rb').read()).decode()
t=open(sys.argv[2]).read().replace('__DATE__',f'{dt.date.today():%d %b %Y}').replace('__TOUCH__',touch).replace('__LOGOS__',logos).replace('__DATA__',data)
def static():
    """Dining offers as plain HTML, for viewers that do not run scripts (WhatsApp and Files previews)."""
    e=html.escape; today=dt.date.today().isoformat(); out=[]; bank=None
    net={'amex':'Amex','visa':'Visa','mastercard':'Mastercard','jcb':'JCB'}
    rows=[r for r in json.load(open('offers.json')) if r['c']=='Dining' and (not r['e'] or r['e']>=today)]
    for r in sorted(rows,key=lambda r:(r['b'],-r['p'],r['m'])):
        if r['b']!=bank: bank=r['b']; out.append(f'<h2>{e(bank)}</h2>')
        bits=[', '.join(net.get(n,n) for n in r['n']),' and '.join(r['t'])]
        if r['r']: bits.append('selected card levels only')
        if r['w']: bits.append(', '.join(r['w'])+' only')
        bits.append(f"until {dt.date.fromisoformat(r['e']):%d %b %Y}" if r['e'] else 'no end date stated')
        out.append(f'<article class="offer" style="--c:var(--c-dining)"><h3>{e(r["m"])}</h3><div>{e(r["o"])}</div><div class="muted">{e(" · ".join(bits))}</div></article>')
    return ''.join(out)
open(sys.argv[1],'w').write(t.replace('__STATIC__',static()))
