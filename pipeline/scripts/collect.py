import re, html, json, subprocess, sys, concurrent.futures as cf, datetime as dt

UA = "Mozilla/5.0 (Macintosh) Chrome/120"

def get(u):
    return subprocess.run(['curl', '-s', '-L', '-m', '40', '-A', UA, u], capture_output=True).stdout.decode('utf-8', 'ignore')

def pmap(f, xs):
    with cf.ThreadPoolExecutor(5) as ex:
        return list(ex.map(f, xs))

def clean(s):
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', s or '', flags=re.S)
    s = html.unescape(html.unescape(re.sub(r'<[^>]+>', ' ', s)))
    return re.sub(r'\s+', ' ', s).strip()

def one(p, s):
    m = re.search(p, s, re.S)
    return clean(m.group(1)) if m else ''

def rec(bank, merchant, offer, cat, url, cards='', valid='', end='', loc='', detail=''):
    return dict(bank=bank, merchant=merchant, offer=offer, cat=cat, url=url, cards=cards,
                valid=valid, end=end, loc=loc, detail=detail[:900])

def hnb():
    api = 'https://venus.hnb.lk/api/'
    cats = json.loads(get(api + 'get_all_card_promotion_categories'))['data']
    out = {}
    for ct in ['Credit', 'Debit']:
        for c in cats:
            q = f"{api}get_all_web_card_promos?cat={c['id']}&cardType={ct}&page="
            first = json.loads(get(q + '1'))
            pages = [first] + pmap(lambda p: json.loads(get(q + str(p))), range(2, first.get('totalPages', 1) + 1))
            for pg in pages:
                for d in pg.get('data', []):
                    r = out.setdefault(d['id'], rec('HNB', d['merchant'], d['title'], c['category'],
                        'https://www.hnb.lk/card-promotion', cards=f'HNB {ct} Cards', end=d.get('to') or ''))
                    r['id'] = d['id']
    def det(r):
        try:
            j = json.loads(get(api + f"get_web_card_promo?id={r['id']}"))
        except Exception:
            return
        t = clean(j.get('content'))
        m = re.search(r'Eligibility\s*:\s*(.*?)(?:Special Terms|Terms|Reservation|Period|Contact|$)', t)
        if m and m.group(1).strip():
            r['cards'] = m.group(1).strip()[:220]
        r['detail'] = t[:600]
    pmap(det, list(out.values()))
    return list(out.values())

def ntb():
    s = get('https://www.nationstrust.com/promotions')
    out = []
    for block in s.split('grid-item ')[1:]:
        u = one(r'href="(https://www.nationstrust.com/promotions/[^"]+)"', block)
        if not u:
            continue
        out.append(rec('Nations Trust Bank', one(r'<h6>(.*?)</h6>', block), one(r'<h5>(.*?)</h5>', block),
                       one(r'class="tag">(.*?)<', block), u, valid=one(r'<small>(.*?)</small>', block)))
    def det(r):
        t = clean(get(r['url']))
        i = t.find('Promotions ')
        j = t.find('Other promos you may check')
        body = t[i:j] if j > i >= 0 else ''
        r['detail'] = body[:900]
    pmap(det, out)
    return out

AMEX_CATS = ['dining-offers', 'supermarket-offers', 'lodging-offers', 'homecare-offers', 'clothing-offers',
    'jewellery-offers', 'installment-offers', 'online-offers', 'travel-offers', 'automobile', 'education-offers',
    'healthcare', 'telecommunications', 'wellness-offers', 'special-offers', 'regional-offers',
    'global-offers', 'corporate-card-offers']

def amex():
    out = {}
    for c in AMEX_CATS:
        s = get(f'https://www.americanexpress.lk/en/offers/{c}')
        for m in re.finditer(r'<a href="(https://www.americanexpress.lk/en/offers/[^"]+)" class="alloffer-box-inner">(.*?)</a>', s, re.S):
            u, b = m.group(1), m.group(2)
            vals = re.findall(r'<div>\s*((?:Valid|Until|From|Till)[^<]*)</div>', b)
            out.setdefault(u, rec('American Express', one(r'alloffer-heading">(.*?)</div>', b),
                one(r'value-limit">(.*?)</div>', b), c, u, valid=clean(vals[0]) if vals else '',
                loc=one(r'offer-location">(.*?)</div>', b)))
    def det(r):
        t = clean(get(r['url']))
        i = t.find(r['merchant'], t.find('Special Offers Online Services') + 1 if 'Special Offers Online Services' in t else 0)
        r['detail'] = t[i:i + 900] if i >= 0 else ''
    pmap(det, list(out.values()))
    return list(out.values())

def seylan():
    base = 'https://www.seylan.lk/promotions/cards'
    cats = sorted(set(re.findall(r'href="(?:https://www.seylan.lk)?/promotions/cards/([a-z-]+)"', get(base + '/dining'))))
    out = {}
    for c in cats:
        for p in range(1, 30):
            s = get(f'{base}/{c}?page={p}')
            new = 0
            for block in s.split('class="card-body new-promotion-card-body"')[1:]:
                u = one(r'href="([^"]+)" class="btn new-promotion-btn"', block)
                if u and u not in out:
                    new += 1
                    out[u] = rec('Seylan Bank', one(r'new-promotion-title"[^>]*>(.*?)</h5>', block),
                        one(r'new-promotion-dis">(.*?)</p>', block), c, u)
            if not new:
                break
    def det(r):
        t = clean(get(r['url']))
        m = re.search(r'Details\s*/\s*Promotions(.*?)(?:Related Promotions|$)', t)
        body = m.group(1).strip() if m else ''
        r['valid'] = re.split(r'Terms (?:and|&) Conditions', body)[0].strip()[:200]
        r['detail'] = body[:900]
    pmap(det, list(out.values()))
    return list(out.values())

def ndb():
    base = 'https://www.ndbbank.com/cards/card-offers'
    cats = sorted(set(c for c in re.findall(r'href="/cards/card-offers/([a-z-]+)"', get(base)) if c != 'offer-details'))
    out = {}
    for c in cats:
        s = get(f'{base}/{c}')
        for m in re.finditer(r'<a href="(/cards/card-offers/offer-details/\d+)"(.*?)</a>', s, re.S):
            u, b = 'https://www.ndbbank.com' + m.group(1), m.group(2)
            ps = [clean(x) for x in re.findall(r'<p[^>]*>(.*?)</p>', b, re.S)]
            if len(ps) < 3:
                continue
            r = rec('NDB Bank', ps[0], one(r'<h5[^>]*>(.*?)</h5>', b), c, u, cards=ps[1], valid=ps[-1])
            # keep the more specific category over catch-all ones
            if u not in out or out[u]['cat'] in ('privilege-weekend', 'visa-offers', 'other-offers', 'seasonal-offers-booklet', 'special-ipp-promotions'):
                out[u] = r
    return list(out.values())

def boc():
    base = 'https://www.boc.lk/personal-banking/card-offers'
    cats = sorted(set(re.findall(r'href="%s/([a-z0-9-]+)"' % base, get(base))))
    out = {}
    for c in cats:
        s = get(f'{base}/{c}')
        for m in re.finditer(r'<a href="(%s/[a-z0-9-]+/[^"]+/product)"(.*?)</a>' % base, s, re.S):
            u, b = m.group(1), m.group(2)
            key = u.split('/')[-2]
            d = one(r'class="description">(.*?)</div>', b)
            r = rec('Bank of Ceylon', one(r'<h4>(.*?)</h4>', b), d or one(r'class="offer">(.*?)</div>', b), c, u,
                    valid=one(r'Expiration date\s*:\s*</td>\s*<td>(.*?)</td>', b), loc=one(r'location-name">(.*?)</p>', b),
                    detail=one(r'class="offer">(.*?)</div>', b))
            if key not in out or out[key]['cat'] in ('mastercard-offers', 'visa-offers'):
                if key in out:
                    r['detail'] += ' | also listed under ' + out[key]['cat']
                out[key] = r
    return list(out.values())

def peoples():
    base = 'https://www.peoplesbank.lk/promotion-category/'
    out = {}
    for ct, label in [('credit_card', 'Credit'), ('debit_card', 'Debit')]:
        s = get(f'{base}restaurants/?cardType={ct}')
        cats = sorted(set(re.findall(r'promotion-category/([a-z-]+)/\?cardType=', s)))
        for c, s in zip(cats, pmap(lambda c: get(f'{base}{c}/?cardType={ct}'), cats)):
            for block in s.split('<article class="offer-card"')[1:]:
                u = one(r'href="(https://www.peoplesbank.lk/promotion/[^"]+)"', block)
                if not u:
                    continue
                badge = one(r'class="discount-badge">(.*?)</div>', block)
                note = one(r'class="merchant-name">(.*?)<span', block)
                r = rec("People's Bank", one(r'class="promo-short[^"]*">(.*?)</div>', block), badge, c, u,
                        cards=f"People's {label} Cards", valid=one(r'class="fw-medium valid-date">(.*?)</span>', block), detail=note)
                if u not in out or out[u]['cat'] in ('visa', 'others'):
                    out[u] = r
    return list(out.values())

def ntbregional():
    idx = json.load(open('data_ntb.json'))
    pages = [r for r in idx if r['cat'] == 'Regional Offers']
    def det(r):
        s = get(r['url'])
        m = re.search(r'class="description-block">(.*?)</section>', s, re.S)
        if not m:
            return []
        out, cur = [], None
        for p in re.findall(r'<(?:p|li|h[1-6])[^>]*>(.*?)</(?:p|li|h[1-6])>', m.group(1), re.S):
            t = clean(p)
            if not t:
                continue
            if re.match(r'\s*<(strong|b)>', p.strip()) and '%' not in t:
                cur = rec('Nations Trust Bank', t, '', 'Regional', r['url'], loc=r['merchant'].replace('Exclusive offers in ', ''))
                out.append(cur)
            elif cur:
                if not cur['offer']:
                    cur['offer'] = t
                cur['detail'] = (cur['detail'] + ' ' + t).strip()[:600]
        return out
    return [x for lst in pmap(det, pages) for x in lst]

def dfcc():
    base = 'https://www.dfcc.lk/cards/card-offers/'
    out = []
    for ct in ['credit', 'debit']:
        top = get(base + ct + '-card-offers')
        cats = set(h for h in re.findall(r'href="([a-z0-9-]+)"', top))
        # pages can drop out of the menu while their offers are still valid, so also visit the ones seen before
        try: cats |= {r['cat'] for r in json.load(open('data_dfcc.json')) if r['cards'] == f'DFCC {ct.title()} Cards'}
        except (OSError, ValueError): pass
        cats = sorted(cats)
        for c, s in zip(cats, pmap(lambda c: get(base + c), cats)):
            for block in s.split('class="cardOfferItem')[1:]:
                text = one(r'class="cardOfferText">(.*?)</p>', block)
                if not text:
                    continue
                name = one(r'<img alt="([^"]*)"', block)
                out.append(rec('DFCC Bank', name, text, c, base + c, cards=f'DFCC {ct.title()} Cards',
                               valid=one(r'class="cardOfferValid">(.*?)</p>', block)))
    return out

def sampath():
    # The site's own API: it needs the locale and platform headers, and a browser user agent.
    base = 'https://www.sampath.lk/api/'
    def api(path):
        return json.loads(subprocess.run(['curl', '-s', '-m', '40', '-A', UA, '-H', 'locale: en', '-H', 'platform: web',
                                          base + path], capture_output=True).stdout)
    out = []
    for c in [c['value'] for c in api('offer-catergories') if c.get('enable')]:
        for d in api(f'card-promotions?category={c}&page_number=1&size=300')['data']:
            box = {b['title']: clean(b['description']) for b in d.get('cards_new') or []}
            period = box.get('Promotional Period') or clean(d.get('promotion_details'))
            period = re.split(r'Room Types?\s*:|Blackout|Not valid', period)[0]
            period = re.sub(r'^.*?Promotion(?:al)? Period\s*[:\u2013-]?\s*', '', period).strip(' .')
            terms = clean(d.get('terms_and_conditions'))
            m = re.search(r'(?:not (?:be )?(?:valid|applicable) (?:on|from)|blackout dates?\s*[:\u2013-])\s*((?=[^.]{0,20}\d)[^.]{5,80})', terms, re.I)
            row = ['SP', d['id'], c, clean(d['company_name']), clean(d.get('short_discount') or d.get('discounts')),
                   clean(d.get('short_description')), period[:160], d.get('expire_on') or '', clean(d.get('city'))]
            labels = ['Not on ' + re.sub(r'\s+\d{1,2}$', '', m.group(1).strip())[:60]] if m else []
            start = re.match(r'(?:Valid )?from (\d{1,2})(?:st|nd|rd|th)? +([A-Z][a-z]{2})\w* +(20\d\d)', period, re.I)
            if start and dt.datetime.strptime(' '.join(start.groups()).title(), '%d %b %Y').date() > dt.date.today():
                labels.append(f'Starts {int(start[1])} {start[2].title()}')
            if labels: row.append(labels)
            if row[4].startswith('Win '): continue   # a raffle, not a discount
            out.append(row)
    return out

if __name__ == '__main__':
    for name in sys.argv[1:]:
        rows = globals()[name]()
        json.dump(rows, open(f'data_{name}.json', 'w'), ensure_ascii=False)
        print(name, len(rows), flush=True)
