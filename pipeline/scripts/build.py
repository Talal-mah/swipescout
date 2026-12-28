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
js=json.dumps({k:cfg[k] for k in ('country','key','event','banks','nets','cat','tiers') if k in cfg},ensure_ascii=False).replace('</','<\\/')
t=open(sys.argv[2]).read().replace('<title>SwipeScout</title>','<title>'+cfg['appname']+'</title>').replace('__CFG__',js).replace('__PLACE__',cfg['place']).replace('__SUB__',html.escape(cfg['sub'])).replace('__APPNAME__',cfg['appname']).replace('__NBANKS__',str(len({r['b'] for r in rows_all}-{'Visa','Mastercard'})))
if not any(r['c']=='Supermarkets' for r in rows_all): t=t.replace('supermarkets, travel','travel')
# the day the data was collected, shown on the site; set COLLECTED=YYYY-MM-DD when rebuilding old data
collected=dt.date.fromisoformat(os.environ.get('COLLECTED') or dt.date.today().isoformat())
t=t.replace('__DATE__',f'{collected:%d %b %Y}').replace('__TOUCH__',touch).replace('__LOGOS__',logos).replace('__DATA__',data)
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
def offline():
    """All offers as plain HTML with category and bank buttons that work by CSS alone, for a file that is not hosted."""
    e=html.escape; today=dt.date.today().isoformat()
    rows=[r for r in json.load(open('offers.json')) if not r['e'] or r['e']>=today]
    order=['Dining','Hotels','Supermarkets','Travel','Fashion','Jewellery','Health & Beauty','Home & Electronics','Online','Auto','Instalments','Other']
    cats=[c for c in order if any(r['c']==c for r in rows)]
    banks=[b for b in cfg['banks'] if any(r['b']==b for r in rows)]
    css=['.nj{grid-column:1/-1}.nj article{margin-bottom:10px}.nj input{position:absolute;opacity:0;width:1px;height:1px}.nj label{display:inline-block;padding:10px 15px;margin:0 6px 8px 0;border-radius:99px;background:var(--card);cursor:pointer}',
         '.nj input:checked+label{background:var(--ink);color:var(--bg)}.nj input:focus-visible+label{outline:3px solid var(--c-dining)}.nj h2{font-size:1rem;margin:4px 0 8px}']
    def chips(group,title,names):
        out=[f'<h2>{title}</h2><div role="radiogroup" aria-label="{title}">']
        for i,n in enumerate(['All']+names):
            out.append(f'<input type="radio" name="nj{group}" id="nj{group}{i}"{" checked" if not i else ""}><label for="nj{group}{i}">{e(n)}</label>')
            if i: css.append(f'.nj:has(#nj{group}{i}:checked) article:not([data-{group}="{i}"]){{display:none}}')
        return ''.join(out)+'</div>'
    out=[chips('c','Category',cats),chips('b','Bank',banks)]
    for r in sorted(rows,key=lambda r:(cats.index(r['c']),-r['p'],r['m'])):
        bits=[r['b'],', '.join({'visa':'Visa','mastercard':'Mastercard'}.get(n,n) for n in r['n']),' and '.join(r['t'])]
        if r['r']: bits.append('selected card levels only')
        bits.append(f"until {dt.date.fromisoformat(r['e']):%d %b %Y}" if r['e'] else 'no end date stated')
        out.append(f'<article class="offer" style="--c:var(--c-{"dining" if r["c"]=="Dining" else "other"})" data-c="{cats.index(r["c"])+1}" data-b="{banks.index(r["b"])+1}"><h3>{e(r["m"])}</h3><div>{e(r["o"])}</div><div class="muted">{e(r["c"]+" · "+" · ".join(bits))}</div></article>')
    return '<div class="nj"><style>'+''.join(css)+'</style>'+''.join(out)+'</div>'
if cfg.get('offline'):
    import re
    t,n=re.subn(r'(<p class="note" id="nojs">).*?(</p>)',lambda m:m[1]+'<strong>This is the simple view.</strong> Pick a category or bank below. Search and “Add my cards” work when the file is opened in a web browser on a computer (usually on Android too). iPhones show this simple view only.'+m[2],t,flags=re.S)
    assert n==1
    t,n=re.subn(r'<script>\s*// Visitor counter.*?</script>\s*','',t,flags=re.S)   # a sent file counts nothing
    assert n==1
open(sys.argv[1],'w').write(t.replace('__STATIC__',offline() if cfg.get('offline') else static()))
