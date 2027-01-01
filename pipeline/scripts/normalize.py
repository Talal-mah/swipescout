"""Turns each bank's collected data (data_<bank>.json in the current folder) into one offers.json."""
import html, json, re, datetime as dt, collections, os, unicodedata
TODAY = dt.date.today()
ALLNETS = {'Commercial Bank': ['visa', 'mastercard'], 'Nations Trust Bank': ['amex', 'mastercard'], 'HNB': ['visa', 'mastercard'],
           'Sampath Bank': ['visa', 'mastercard'], 'Seylan Bank': ['visa', 'mastercard'], 'NDB Bank': ['visa', 'mastercard'],
           'Bank of Ceylon': ['visa', 'mastercard'], 'DFCC Bank': ['visa', 'mastercard'], "People's Bank": ['visa', 'mastercard']}
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
MRE = r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*'

def dates(s):
    out = []
    def add(y, m, d):
        try: out.append(dt.date(int(y), MON[m[:3].lower()], int(d)))
        except (ValueError, KeyError): pass
    for d, m, y in re.findall(r'(\d{1,2})\s*(?:st|nd|rd|th)?\s*(?:of\s+)?%s\.?,?\s*(20\d\d)' % MRE, s, re.I): add(y, m, d)
    for m, d, y in re.findall(r'%s\s+(\d{1,2})(?:st|nd|rd|th)?,?\s*(20\d\d)' % MRE, s, re.I): add(y, m, d)
    for y, m, d in re.findall(r'(20\d\d)-(\d\d)-(\d\d)', s):
        try: out.append(dt.date(int(y), int(m), int(d)))
        except ValueError: pass
    return out

DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
DAY = r'\b(?:mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)(?:day|sday|nesday|rsday|urday)?s?\b'
def day_index(w): return [d.lower() for d in DAYS].index(w[:3].lower())
def days_in(s, strict):
    """Weekdays named by the text. strict = long T&C text, where a day must be worded as a condition."""
    if re.search(r'other days|all days|any day|daily|7 days', s, re.I): return set()
    found, spans = set(), []
    def skipped(i):
        before = s[max(0, i - 45):i]
        return re.search(r'not (valid|applicable)|except|exclud|call|hotline|contact|open', before, re.I)
    for m in re.finditer(r'(' + DAY + r')\s*(?:to|till|until|-|–)\s*(' + DAY + r')', s, re.I):
        spans.append(m.span())
        if skipped(m.start()): continue
        x, y = day_index(m.group(1)), day_index(m.group(2))
        found |= {DAYS[(x + k) % 7] for k in range((y - x) % 7 + 1)}
    for m in re.finditer(DAY, s, re.I):
        if any(p <= m.start() < q for p, q in spans) or skipped(m.start()): continue
        w, before, after = m.group(0), s[max(0, m.start() - 25):m.start()], s[m.end():m.end() + 20]
        if w.lower() in ('sat', 'sun', 'wed') and not w[0].isupper(): continue   # ordinary words
        listed = re.search(DAY + r'\s*(,|&|and)\s*$', before, re.I) or re.match(r'\s*(,|&|and)\s*' + DAY, after, re.I)
        worded = (w.lower().endswith('days') or listed or re.search(r'(every|on|only|each|\()\s*$', before, re.I)
                  or re.match(r'\s*(only|brunch|lunch|dinner|buffet|offer|\))', after, re.I))
        if not w.lower().rstrip('s').endswith('day') and not (listed or re.search(r'(every|on)\s+$', before, re.I)): continue   # "Sun Siyam"
        if worded or not strict: found.add(DAYS[day_index(w)])
    if not strict or re.search(r'(valid|only|on|during)\W+(\w+\W+)?week(day|end)|week(day|end)s? only', s, re.I):
        if re.search(r'\bweekends?\b', s, re.I): found |= {'Sat', 'Sun'}
        if re.search(r'\bweekdays?\b', s, re.I) and not spans: found |= set(DAYS[:5])
    return found
def weekdays(headline, detail=''):
    found = days_in(headline, False) or days_in(detail, True)
    return [] if len(found) == 7 else [d for d in DAYS if d in found]   # all week = not day-specific

def nets_of(s, bank):
    s = s.lower(); n = []
    if re.search(r'american express|amex', s): n.append('amex')
    if re.search(r'master ?card', s): n.append('mastercard')
    if re.search(r'\bvisa\b', s): n.append('visa')
    if re.search(r'\bjcb\b', s): n.append('jcb')
    return n or ALLNETS[bank]

def types_of(s):
    s = s.lower(); t = []
    if 'credit' in s: t.append('credit')
    if 'debit' in s: t.append('debit')
    return t or ['credit']

def tiers_of(s, bank):
    s = s.lower(); t = []
    if re.search(r'\ball\b[^.]{0,40}(american express|credit|cards)', s) and not re.search(r'infinite|world|signature|explorer', s):
        return []
    if bank == 'Nations Trust Bank':
        for k, p in [('explorer', r'explorer'), ('platinum', r'platinum'), ('gold', r'\bgold\b'), ('magnet', r'magnet'),
                     ('srilankan', r'sri ?lankan airlines'), ('private', r'private banking'), ('world', r'mastercard world|world mastercard')]:
            if re.search(p + r'[^.]{0,80}card', s): t.append('premium' if k == 'world' else k)
    else:
        if re.search(r'infinite|signature|world (master|card|credit)|mastercard world|premium (credit )?card', s): t.append('premium')
        if 'prestige' in s and bank == 'Commercial Bank': t.append('prestige')
        if 'anagi' in s: t.append('anagi')
        if 'priority circle' in s: t.append('priority')
        if t and re.search(r'\b(gold|classic|titanium)\b|platinum(?! ultramiles)', s): t.append('standard')
    return t

def category(c, merchant, offer):
    k = c.lower()
    table = [('din|restaur', 'Dining'), ('hotel|lodging|leisure|local-travel', 'Hotels'), ('travel', 'Travel'), ('super ?market|super_mark', 'Supermarkets'),
             ('jewel', 'Jewellery'), ('cloth|fashion|(?<!life)style|shoes|kiddies', 'Fashion'), ('home|electr|solar|furnit', 'Home & Electronics'),
             ('health|wellness|salon|hospital', 'Health & Beauty'), ('online', 'Online'), ('auto', 'Auto'),
             ('install|instal|pay-plans|zero-plans|ipp', 'Instalments')]
    for p, v in table:
        if re.search(p, k): return v
    m = (merchant + ' ' + offer).lower()
    for p, v in [(r'restaurant|bistro|caf[eé]|coffee|pizza|burger|kitchen|dine|dining|bakery|buffet', 'Dining'),
                 (r'hotel|resort|villa|retreat', 'Hotels'), (r'instal?ment|settlement plan', 'Instalments'),
                 (r'jewel', 'Jewellery'), (r'hospital|clinic|optic|spa\b|salon', 'Health & Beauty')]:
        if re.search(p, m): return v
    return 'Other'

def tidy(s):
    s = html.unescape(s or '')
    while re.search('[ÃÂâ]', s):   # text that a bank's site encoded twice
        try: s = s.encode('cp1252').decode('utf-8')
        except UnicodeError: break
    return re.sub(r'\s+', ' ', s).strip(' -–|')

def cut(s, n):   # shorten at a whole word, and show that something was left out
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0].rstrip(' ,;:.(-') + '…'

def norm(n):   # "Chambers - Park Street Mews" and "Chambers at Park Street Mews" are the same place
    n = unicodedata.normalize('NFKD', n.lower()).encode('ascii', 'ignore').decode()   # "Cloé" is "Cloe"
    return re.sub(r'[^a-z0-9]', '', re.sub(r'\b(restaurant|the|colombo|hotel|at|and)\b', '', n))

def load(n):
    p = f'data_{n}.json'
    return json.load(open(p)) if os.path.exists(p) else []

out = []; dropped = collections.Counter()

LIMMON = r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b'
ORD = r'\d{1,2}(?:\s?(?:st|nd|rd|th))?'
def limits(text):
    """Extra labels for an offer, and the last day of a deal that runs on listed days only."""
    out = []; last = None
    many = r'%s(?:\s*(?:,|&|and)\s*%s)+' % (ORD, ORD)
    m = (re.search(r'(?<![\d/])(%s)\s+(?:of\s+)?%s' % (many, LIMMON), text, re.I)
         or re.search(r'(?:valid\s+(?:only\s+)?on|period\s*:)\s*(?:the\s+)?(%s)\s+(?:of\s+)?%s(?!\s*(?:20\d\d\s*)?(?:to|till|until|-|–))' % (ORD, LIMMON), text, re.I))
    if m and not re.search(r'(from|till|until|to)\s*$', text[:m.start()], re.I):
        # every "days Month" group in that sentence, keeping only dates still to come
        names = ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec']
        phrase = re.split(r'\b(?:from|to|till|until)\b|[.|(]\s|\s[-–]\s', text[m.start(1):m.start(1) + 90])[0]
        left = []
        for g in re.finditer(r'((?:%s)(?:\s*(?:,|&|and)\s*(?:%s))*)\s*(?:of\s+)?%s' % (ORD, ORD, LIMMON), phrase, re.I):
            mo = names.index(g.group(2).lower()) + 1
            yr = TODAY.year + (1 if mo < TODAY.month - 6 else -1 if mo > TODAY.month + 6 else 0)
            ds = [int(v) for v in re.findall(r'\d+', g.group(1))]
            for v in ds:
                try: last = max(last or dt.date.min, dt.date(yr, mo, v))
                except ValueError: pass
            ds = [v for v in ds if v <= 31 and (yr, mo, v) >= (TODAY.year, TODAY.month, TODAY.day)]
            if ds: left.append(', '.join(map(str, ds)) + ' ' + g.group(2).title())
        if left: out.append('Only on ' + ' & '.join(left))
    day = r'(\d{1,2})(?:st|nd|rd|th)?\s+%s(?:\s*(20\d\d))?' % LIMMON   # the year is often left off
    two = re.search(r'%s\s*(?:to|till|-|–)\s*%s\s*(?:&|and|,)\s*%s\s*(?:to|till|-|–)' % (day, day, day), text, re.I)
    if two:
        def on(i):
            d, mon, year = two.group(i, i + 1, i + 2)
            when = dt.datetime.strptime(f'{d} {mon[:3]} {year or TODAY.year}', '%d %b %Y').date()
            if not year and abs(when.month - TODAY.month) > 6: when = when.replace(year=TODAY.year + (1 if when < TODAY else -1))
            return when
        if on(4) < TODAY < on(7): out.append(f'Starts {on(7).day} {on(7):%b}')
    if re.search(r'new(ly)?[ -](issued |recruited )?(card ?holders?|card ?members?|customers?|cards only)', text, re.I): out.append('New cardholders only')
    return out, last

def emit(bank, merchant, offer, cat, url, nets, types, tiers, end, valid, note, loc='', days=None, image='', extra=()):
    merchant, offer = tidy(re.sub(r'^.*?\}\}">', '', merchant)), tidy(offer)
    if not merchant or not offer: dropped['blank'] += 1; return
    if bank == 'Nations Trust Bank' and re.search(r' Offers$', merchant): dropped['area summary page'] += 1; return
    if re.search(r' Offers$', merchant) and offer == 'Card offer': dropped['area summary page'] += 1; return
    if re.match(r'https?://', merchant): merchant = re.sub(r'^https?://(www\.)?', '', merchant).rstrip('/')
    elif re.search(r'^(screenshot\b.*|[\d\W_]+|visa|.*\.(jpe?g|png))$', merchant, re.I):
        merchant = offer if len(offer) <= 48 else offer[:48].rsplit(' ', 1)[0] + '…'
    named = [n for n, p in (('mastercard', r'master ?card'), ('visa', r'\bvisa\b'), ('amex', r'american express|\bamex\b')) if re.search(p, offer, re.I)]
    if len(named) == 1 and named[0] in nets: nets = named
    cat = {'Supermarket': 'Supermarkets', 'Installments': 'Instalments', 'Electronics & Home': 'Home & Electronics', 'Shopping': 'Other'}.get(cat, cat)
    labels, last = limits(offer + ' . ' + valid + ' . ' + note)
    if last: end = min(end or last, last)   # a one-off deal ends after its last listed day
    # "Valid from 16th to 23rd January 2027": say when it has not started yet
    st = re.search(r'\bfrom\s+(\d{1,2})(?:st|nd|rd|th)?\s+(?:(?:to|till|-|–)\s*\d{1,2}(?:st|nd|rd|th)?\s+)?(?:of\s+)?%s\.?,?\s*(20\d\d)?' % LIMMON, valid or '', re.I)
    if st and not any(x.startswith('Starts') for x in labels + list(extra)):
        try: first = dt.datetime.strptime(f'{st[1]} {st[2][:3]} {st[3] or TODAY.year}', '%d %b %Y').date()
        except ValueError: first = None
        if first and 0 < (first - TODAY).days <= 180: labels.append(f'Starts {first.day} {first:%b}')
    if end and end < TODAY: dropped['expired ' + bank] += 1; return
    pcts = [int(v) if v == int(v) else v for v in (float(x) for x in re.findall(r'(?<![\d.])(\d{1,3}(?:\.\d+)?)\s?%', offer)) if 0 < v <= 100]
    out.append(dict(x=labels + list(extra), b=bank, m=merchant, o=cut(offer, 200), c=cat, u=url, n=nets, t=types, r=tiers,
                    e=end.isoformat() if end else '', v=cut(tidy(valid), 110), d=cut(tidy(note), 260), l=tidy(loc)[:60],
                    w=days if days is not None else weekdays(offer + ' ' + valid, note), p=max(pcts) if pcts else 0, i=image))

SPCAT = {'super_markets': 'supermarket', 'Electronics_and_Furniture': 'electronics', 'Premium_Offers': '', 'VISA_Offers': '', 'Mastercard_Offers': '', 'wepay': '', 'Other': '', 'travel_and_leisure': 'travel'}

DFCC = {'supermarket': 'Supermarkets', 'dining': 'Dining', 'online': 'Online', 'easy-payment': 'Instalments', 'clothing': 'Fashion', 'footwear': 'Fashion',
        'hotels': 'Hotels', 'appliances': 'Home & Electronics', 'gifts': 'Jewellery', 'jewellery': 'Jewellery', 'health': 'Health & Beauty',
        'optician': 'Health & Beauty', 'kids': 'Fashion', 'travel': 'Travel', 'autocare': 'Auto'}

def commercial_bank():
    for r in load('combank'):
        s = r['cards']
        tiers = []
        if 'Premium' in s: tiers = ['premium']
        if 'Prestige Credit' in s or 'ComBank Prestige' in s: tiers = ['prestige']
        if 'Anagi' in s: tiers = ['anagi']
        nets = ['jcb'] if 'JCB' in s else ['mastercard'] if s.startswith('ComBank Mastercard') else ['visa'] if s.startswith('ComBank Visa') else ['visa', 'mastercard']
        types = ['credit', 'debit'] if s == 'ComBank Visa Cards' else types_of(s) if 'Premium Cards' not in s else ['credit']
        st = r.get('start', '')
        note = r['detail']
        if st and st > TODAY.isoformat(): note = f'Starts {dt.date.fromisoformat(st):%d %b}. ' + note
        days = r['days'].split(',') if r['days'] else None
        emit('Commercial Bank', r['merchant'], r['offer'], r['cat'], r['url'], nets, types, tiers,
             dt.date.fromisoformat(r['end']), '', note, days=days, image=r['image'])

# Amex listing (Nations Trust issues American Express in Sri Lanka)
def amex():
    amex_keys = set()
    for r in load('amex'):
        d = r['detail']
        d = d.split('TERMS & CONDITIONS', 1)[-1]
        d = re.split(r'General Terms|Terms and [Cc]onditions|For reservation', d)[0]
        merchant = r['merchant']
        if re.search(r'companion', merchant, re.I):
            m = re.search(r'Free at (.*?) with your', d, re.I)
            if m: merchant = m.group(1)
        cat = category(r['cat'], merchant, r['offer'])
        ds = dates(r['valid']) or dates(d)
        head = d[:260]
        amex_keys.add(norm(merchant))
        emit('Nations Trust Bank', merchant, r['offer'], cat, r['url'], ['amex'], ['credit'], ['corporate'] if r['cat'] == 'corporate-card-offers' else tiers_of(head, 'Nations Trust Bank'),
             max(ds) if ds else None, r['valid'], d, r['loc'])
    return amex_keys

def nations_trust(amex_keys):
    for r in load('ntb'):
        d = r['detail'].split('Read Page Promotions ', 1)[-1]
        d = re.split(r'Special Terms|General Terms|Terms (?:and|&) [Cc]onditions', d)[0]
        body = d.split(r['offer'])[-1].strip() or d
        head = body[:300]
        cat = category(r['cat'], r['merchant'], r['offer'])
        nets = nets_of(head, 'Nations Trust Bank')
        nets = [n for n in nets if n in ('amex', 'mastercard')] or ['amex', 'mastercard']
        named = nets_of(r['offer'], 'Nations Trust Bank') if re.search(r'american express|amex|master ?card', r['offer'], re.I) else None
        if named: nets = [n for n in named if n in ('amex', 'mastercard')]
        k = norm(r['merchant'])
        if 'amex' in nets and any(k == a or (min(len(k), len(a)) >= 6 and (k.startswith(a) or a.startswith(k))) for a in amex_keys):
            nets = [n for n in nets if n != 'amex']
            if not nets: dropped['duplicate of amex listing'] += 1; continue
        parts = [re.split(r'Special Terms|General Terms|Terms (?:and|&) [Cc]onditions', p)[0].strip()
                 for p in re.split(r'\bOffer\s+0?[1-9]\b\s*[:\-–]?\s*(?=\d|[Uu]p|[A-Z])', r['detail'])[1:]]
        parts = [(p, re.search(r'(?:up to )?\d+(?:\.\d+)?% *\w+', p, re.I)) for p in parts]
        parts = [(p, m) for p, m in parts if m]
        if len(parts) > 1:
            for p, m in parts:
                pn = [n for n in nets_of(p, 'Nations Trust Bank') if n in nets] or nets
                ds = dates(p) or dates(r['valid'])
                head_text = re.split(r'\s+(?:Valid|Minimum|Maximum)\b', p[m.start():])[0].strip(' .:-')   # keeps "20% credit & 10% debit"
                emit('Nations Trust Bank', r['merchant'], head_text[0].upper() + head_text[1:], cat, r['url'], pn, types_of(p),
                     tiers_of(p, 'Nations Trust Bank'), max(ds) if ds else None, '', p)
            continue
        ds = dates(r['valid']) or dates(head)
        emit('Nations Trust Bank', r['merchant'], r['offer'], cat, r['url'], nets, types_of(head), tiers_of(head, 'Nations Trust Bank'),
             max(ds) if ds else None, r['valid'], body)

def hnb():
    for r in load('hnb'):
        s = r['cards']
        d = r['detail'].replace('Mondy', 'Monday')   # the bank's typo hid a Monday-only deal
        note = re.sub(r'^Merchant:.*?Offer:\s*', '', d)
        note = re.split(r'Eligibility|Special Terms|HNB INSTAL', note)[0]
        end = dates(r['end'])
        types = types_of(s)
        emit('HNB', r['merchant'], r['offer'], category(r['cat'], r['merchant'], r['offer']), r['url'], nets_of(s, 'HNB'), types,
             tiers_of(s, 'HNB'), max(end) if end else None, '', note)

def sampath():
    for _, i, cat, m, off, who, per, exp, city, *extra in load('sampath'):
        if m.startswith('Seasonal Card Offers'): dropped['sampath booklet'] += 1; continue
        if per == 'Offer Details': per = ''   # the page gives no period
        ds = dates(per)
        end = max(ds) if ds else (dt.datetime.utcfromtimestamp(int(exp) / 1000 + 19800).date() if exp else None)
        nets = nets_of(who, 'Sampath Bank')
        merchant = m.strip()
        if m.startswith(('0%', '6 &')): merchant = m.replace('0% Interest Extended Settlement Plan for ', '').replace('0% interest Extended Settlement Plan for ', '').rstrip('.')
        emit('Sampath Bank', merchant, off, category(SPCAT.get(cat, cat), m, off), f'https://www.sampath.lk/sampath-cards/credit-card-offer/{i}',
             nets, types_of(who), tiers_of(who, 'Sampath Bank'), end, per, who, city, extra=extra[0] if extra else ())

def seylan():
    for r in load('seylan'):
        s = r['offer'] + ' ' + r['detail'][:500]
        ds = dates(r['valid']) or dates(r['detail'][:600])
        emit('Seylan Bank', r['merchant'].title() if r['merchant'].isupper() else r['merchant'], r['offer'],
             category(r['cat'], r['merchant'], r['offer']), r['url'], ['visa', 'mastercard'], types_of(r['offer']), tiers_of(r['offer'], 'Seylan Bank'),
             max(ds) if ds else None, r['valid'], r['offer'])

def ndb():
    for r in load('ndb'):
        ds = dates(r['valid'])
        s = r['offer'] + ' ' + r['cards']
        nets = ['visa'] if r['cat'] == 'visa-offers' else ['visa', 'mastercard']
        emit('NDB Bank', r['merchant'], r['offer'], category(r['cat'], r['merchant'], r['offer']), r['url'], nets, types_of(r['cards']),
             tiers_of(s, 'NDB Bank'), max(ds) if ds else None, r['valid'], r['cards'])

def bank_of_ceylon():
    for r in load('boc'):
        ds = dates(r['valid'])
        nets = ['mastercard'] if r['cat'] == 'mastercard-offers' else ['visa'] if r['cat'] == 'visa-offers' else ['visa', 'mastercard']
        off = r['offer']
        short = r['detail'].split('|')[0].replace('*', '')
        emit('Bank of Ceylon', r['merchant'], off, category(r['cat'], r['merchant'], off), r['url'], nets, types_of(off),
             tiers_of(off, 'Bank of Ceylon'), max(ds) if ds else None, '', short, r['loc'])

def peoples():
    for r in load('peoples'):
        ds = dates(r['valid'])
        badge = r['offer']
        off = (badge + ' off' if re.fullmatch(r'\d+%', badge) else badge) or 'Card offer'
        nets = ['visa'] if r['cat'] == 'visa' else ['mastercard'] if r['cat'] == 'mastercard' else ['visa', 'mastercard']
        name = re.sub(r'\s*[–-]\s*(\d+%.*)?(Credit|Debit)\s*$', '', r['merchant'])
        emit("People's Bank", name, off, category(r['cat'], name, off), r['url'], nets, types_of(r['cards']), [],
             max(ds) if ds else None, r['valid'], r['detail'])

# Nations Trust regional pages: add only merchants not already listed for that card network
def nations_trust_regional():
    have = {}
    for x in out:
        if x['b'] == 'Nations Trust Bank':
            h = have.setdefault(norm(x['m']), {'n': set(), 'c': x['c']}); h['n'] |= set(x['n'])
    regional = {}
    for r in load('ntbregional'):
        head = r['offer'] + ' ' + r['detail'][:300]
        if '%' not in head and not re.search(r'instal|saving|offer', head, re.I): dropped['regional not an offer'] += 1; continue
        nets = [n for n in nets_of(head, 'Nations Trust Bank') if n in ('amex', 'mastercard')] or ['amex', 'mastercard']
        name = r['merchant'].title() if r['merchant'].isupper() else r['merchant']
        k = norm(name)
        known = have.get(k)
        if known and set(nets) <= known['n']: dropped['regional already listed'] += 1; continue
        key = (k, r['offer'].lower())
        if key in regional:
            if r['loc'] not in regional[key]['loc']: regional[key]['loc'] += ', ' + r['loc']
            continue
        ds = dates(r['detail'])
        cat = known['c'] if known else category('', name, r['offer'])
        regional[key] = dict(merchant=name, offer=r['offer'], cat=cat, url=r['url'], nets=nets, loc=r['loc'], detail=r['detail'], end=max(ds) if ds else None, head=head)
    for x in regional.values():
        emit('Nations Trust Bank', x['merchant'], x['offer'], x['cat'], x['url'], x['nets'], types_of(x['head']), tiers_of(x['head'], 'Nations Trust Bank'),
             x['end'], '', x['detail'], x['loc'])

def dfcc():
    for r in load('dfcc'):
        slug = r['cat']
        cat = next((v for k, v in DFCC.items() if k in slug), None) or category('', r['merchant'], r['offer'])
        nets = ['visa'] if slug.startswith('visa') else ['mastercard'] if slug.startswith('mastercard') else ['visa', 'mastercard']
        tiers = ['premium'] if 'pinnacle' in slug else ['garusaru'] if 'garusaru' in slug else ['teen'] if 'teen' in slug else tiers_of(r['offer'], 'DFCC Bank')
        ds = dates(r['valid'])
        name = re.sub(r'(?i)\b(logo|image|banner)\b|\(\d+\)|[_]+', ' ', r['merchant']).strip()
        m = re.search(r"\b(?:at|At|from) ((?:[A-Z&][\w'’&.-]*)(?: (?:[A-Z&(0-9][\w'’&.()-]*|by|of|and|the|de))*)", r['offer'])
        if m and not re.match(r'(DFCC|Standard|The Time|Selected|All|Any)\b', m.group(1)): name = re.sub(r'[.\s]+Offer$', '', m.group(1)).rstrip('. -')
        elif name.islower(): name = name.title()
        emit('DFCC Bank', name, re.sub(r'(?i)\.?\s*(this )?offer (is )?(valid|applicable) (on|for) (all )?(DFCC|Standard).*$', '', r['offer']), cat, r['url'], nets, types_of(r['cards']), tiers, max(ds) if ds else None, r['valid'], r['offer'])

# Nations Trust publishes many offers twice, on americanexpress.lk and on nationstrust.com,
# with the name written differently. Town names are not filler: each branch stays separate.
FILLER = {'the', 'at', 'and', 'by', 'a', 'restaurant', 'hotel', 'spa', 'resort', 'resorts', 'pvt', 'ltd', 'limited', 'plc'}

def same_listing(a, b):
    """True when an Amex-site record and a nationstrust.com record are one deal for one card."""
    words = lambda x: set(re.findall(r'[a-z0-9]+', x['m'].lower())) - FILLER
    money = lambda x: {v.strip(',') for v in re.findall(r'(?:LKR|Rs\.?)\s?([\d,]+)', x['d'])}
    return (a['b'] == b['b'] == 'Nations Trust Bank' and 'americanexpress.lk' in a['u'] and 'nationstrust.com' in b['u']
            and words(a) == words(b) and bool(set(a['n']) & set(b['n']))
            and all(a[k] == b[k] for k in ('p', 'e', 'c', 't', 'r', 'w', 'x'))
            and (money(a) <= money(b) or money(b) <= money(a)))

def tidy_up():
    seen = {}; final = []
    for x in out:
        k = (x['b'], norm(x['m']), x['o'].lower(), tuple(x['n']), x['e'], x['c'] == 'Dining', tuple(x['r']), tuple(x['w']))
        if k in seen:
            y = seen[k]; y['t'] = sorted(set(y['t'] + x['t'])); dropped['duplicate'] += 1
        else:
            seen[k] = x; final.append(x)
    # same offer listed once per card network: show it once with all its networks
    merged = {}
    for x in final:
        k = (x['b'], norm(x['m']), x['o'].lower(), x['c'], tuple(x['t']), tuple(x['r']), x['e'], tuple(x['w']))
        if k in merged:
            y = merged[k]; y['n'] = sorted(set(y['n'] + x['n'])); dropped['same offer, other network'] += 1
        else: merged[k] = x
    final = list(merged.values())
    amex_site = [x for x in final if x['b'] == 'Nations Trust Bank' and 'americanexpress.lk' in x['u']]
    for b in list(final):
        a = next((a for a in amex_site if same_listing(a, b)), None)
        if a: a['n'] = sorted(set(a['n'] + b['n'])); final.remove(b); dropped['same offer on both Nations Trust sites'] += 1
    # Amana Bank records are collected already in the final shape (scripts/amana.py)
    if os.path.exists('offers_amana.json'):
        final += [r for r in json.load(open('offers_amana.json')) if not r['e'] or r['e'] >= TODAY.isoformat()]
    return final

def main():
    commercial_bank()
    nations_trust(amex())   # the Amex listing goes first, so the same offer is not listed twice
    hnb(); sampath(); seylan(); ndb(); bank_of_ceylon(); peoples()
    nations_trust_regional()   # after the two above: it only adds shops they did not list
    dfcc()
    final = tidy_up()
    json.dump(final, open('offers.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(final), os.path.getsize('offers.json'))
    print(dict(collections.Counter(x['b'] for x in final)))
    print('dining', dict(collections.Counter(x['b'] for x in final if x['c'] == 'Dining')))
    print(dict(collections.Counter(x['c'] for x in final)))
    print(dict(dropped))
    print('no end date', dict(collections.Counter(x['b'] for x in final if not x['e'])))
    print('tiered', collections.Counter((x['b'], tuple(x['r'])) for x in final if x['r']).most_common(14))

if __name__ == '__main__':
    main()
