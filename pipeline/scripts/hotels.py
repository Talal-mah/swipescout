import json,re,datetime as dt
cols={}
for l in open('hotels.tsv'):
    c,y,t=l.rstrip('\n').split('\t',2); cols.setdefault(int(c),[]).append((int(y),t))
MON=dict(Jan=1,Feb=2,Mar=3,Apr=4,May=5,Jun=6,Dec=12,Nov=11)
def when(s):
    m=re.findall(r'(\d{1,2})\D{0,6}?(Jan|Feb|Mar|Apr|May|Jun|Nov|Dec)\D{0,3}(20\d\d)?',s)
    if not m: return ''
    d,mo,yr=m[-1]; yr=int(yr) if yr else (2026 if MON[mo]>=11 else 2027)
    try: return dt.date(yr,MON[mo],int(d)).isoformat()
    except ValueError: return ''
res=[]
for c,L in sorted(cols.items()):
    L.sort(); cell=None
    for y,t in L:
        if re.match(r'\s*(Till|\d+\w* (to|Dec))',t) and y>500:
            if cell: res.append(cell)
            cell=[t]
        elif cell is not None:
            cell.append(t)
            if re.search(r'\d{3} \d \d{3} \d{3}|\d{3} \d \d{6}',t): res.append(cell); cell=None
    if cell: res.append(cell)
out=[]; bad=[]
for cell in res:
    head=cell[0]; body=cell[1:]
    i=next((k for k,t in enumerate(body) if re.search(r'Credit|Debit',t) and ('*' in t or '-' in t)),None)
    if i is None: bad.append(cell); continue
    name=' '.join(t for t in body[:i] if len(t)>2 and not re.fullmatch(r'[A-Z0-9 .\'&-]{3,}',t))
    rest=' '.join(body[i:])
    phone=(re.search(r'0\d{2} \d \d{3} \d{3}|0\d{2} \d \d{6}',rest) or [''])
    phone=phone[0] if phone else ''
    offer=rest.replace(phone,'') if phone else rest
    offer=re.sub(r'\*','',offer).strip(' -')
    end=when(head)
    out.append((name.strip(),re.sub(r'\s+',' ',offer),end,phone))
json.dump(out,open('hotels.json','w'))
for o in out: print('|'.join(o))
print('BAD',len(bad),[b[:4] for b in bad][:8])

clean={'Orient':'Orient Hotel Bandarawela','Tamarind':'Tamarind Hill, Galle','Aarunya':'Aarunya Nature Resort','Otherland':'Otherland Galle','Araliya Green City':'Araliya Green City Nuwara Eliya','Araliya Green Hills':'Araliya Green Hills Nuwara Eliya','Grand Lidawalawe':'Grand Udawalawe Safari Resort','Tropical Life':'Tropical Life Resort & Spa, Dambulla','Glenrock':'The Glenrock, Belihuloya','Amaara Forest':'Amaara Forest Hotel Sigiriya','Amaara Sky':'Amaara Sky Hotel Kandy','Pigeon Island':'Pigeon Island Beach Resort','Inidi':'Inidi Leisure Wadduwa','Melheim Villas':'Melheim Villas Kandy','Melheim Resort':'Melheim Resort and Spa Haputale','Melheim Beach':'Melheim Beach Kalpitiya','VerdEra':'VerdEra Wild, Wilpattu','The Bay':'The Bay, Passikudah','Jungle Beach':'Jungle Beach Trincomalee','Kurumba':'Club Kurumba Negombo','Club Kuru':'Club Kurumba Negombo','Aadya':'Aadya Tea Bungalows','Radh':'The Radh, Kandy',"Earl's":"Earl's Regent Negombo",'MaRadha':'MaRadha Colombo','Amaya Lake':'Amaya Lake Dambulla','Aprota':'Aprota Villas Whiskey Point','Handun':'Handun Villa','Elephant Reach':'Elephant Reach Hotel','Dephant':'Elephant Reach Hotel'}
final=[]
for n,o,e,p in out:
    for k,v in clean.items():
        if k.lower() in n.lower(): n=v;break
    if 'KURU' in n: n='Club Kurumba Negombo'
    if e=='2026-12-19' or n.startswith(('Sennya','Tropical')): e='2026-12-31'
    if n.startswith(('Water Garden','The Blue Water')): e='2027-01-31'
    if n.startswith('Club Palm'): e='2027-03-31'
    final.append((n,o.replace('Credit - Credit','Credit').replace('Debit-','Debit -'),e))
json.dump(final,open('hotels.json','w'))
