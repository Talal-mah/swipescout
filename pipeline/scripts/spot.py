import json,random,re,datetime as dt,subprocess,html,collections
R=json.load(open('offers.json')); random.seed(7)
by=collections.defaultdict(list)
for r in R:
    if r['b'] in ('Commercial Bank','HNB','Sampath Bank'): continue
    by['amex' if 'americanexpress' in r['u'] else r['b']].append(r)
print('slug leftovers', sum('}}' in r['m'] for r in R))
for k,v in by.items():
    ok=[];bad=[]
    for r in random.sample(v,min(8,len(v))):
        url=r['u']
        t=subprocess.run(['curl','-sL','-m','40','-A','Mozilla/5.0 (Macintosh) Chrome/120',url],capture_output=True).stdout.decode('utf-8','ignore')
        t=html.unescape(re.sub(r'<[^>]+>',' ',t))
        miss=[]
        if r['p'] and not re.search(r'\b%d\s?%%'%r['p'],t): miss.append('pct %d'%r['p'])
        if r['e']:
            d=dt.date.fromisoformat(r['e'])
            if not re.search(r'\b0?%d(st|nd|rd|th)?\b[^<]{0,40}?%s'%(d.day,d.strftime('%b')),t) and not re.search(r'%s\w*\s+0?%d'%(d.strftime('%b'),d.day),t): miss.append('date '+r['e'])
        (bad if miss else ok).append((r['m'][:40],miss,url if miss else ''))
    print(k,f'{len(ok)} ok / {len(bad)} to check',bad[:4])
