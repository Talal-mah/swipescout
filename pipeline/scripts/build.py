import os,sys,json,base64,html,datetime as dt
data=open('offers.json').read().replace('</','<\\/')
logos=open('logos.json').read()
touch='data:image/png;base64,'+base64.b64encode(open('app.png','rb').read()).decode()
# country settings: Sri Lanka unless a config file is given
cfg=dict(country='lk',key='swipescout',event='new-device',place='Sri Lanka',sub='Sri Lanka',appname='SwipeScout',nets=['amex','visa','mastercard'],
         banks=['Commercial Bank','Nations Trust Bank','HNB','Sampath Bank','Seylan Bank','NDB Bank','DFCC Bank','Bank of Ceylon',"People's Bank",'Amana Bank'])
if len(sys.argv)>3: cfg.update(json.load(open(sys.argv[3])))
rows_all=json.load(open('offers.json'))
if os.path.exists('merchant_logos.json'):   # merchant -> logo file next to index.html
    m=json.load(open('merchant_logos.json')); site=os.path.dirname(os.path.abspath(sys.argv[1]))
    for r in rows_all:
        if r['m'] in m and (m[r['m']].startswith('data:') or os.path.exists(os.path.join(site,m[r['m']]))): r['g']=m[r['m']]
    data=json.dumps(rows_all,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
js=json.dumps({k:cfg[k] for k in ('country','key','event','banks','nets','cat') if k in cfg},ensure_ascii=False).replace('</','<\\/')
t=open(sys.argv[2]).read().replace('<title>SwipeScout</title>','<title>'+cfg['appname']+'</title>').replace('__CFG__',js).replace('__PLACE__',cfg['place']).replace('__SUB__',html.escape(cfg['sub'])).replace('__APPNAME__',cfg['appname']).replace('__NBANKS__',str(len({r['b'] for r in rows_all})))
t=t.replace('__DATE__',f'{dt.date.today():%d %b %Y}').replace('__TOUCH__',touch).replace('__LOGOS__',logos).replace('__DATA__',data)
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
