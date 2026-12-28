#!/usr/bin/env python3
"""Amana Bank debit card offers. Run: python3 -I amana.py  (writes ../data/offers_amana.json)
Review OVER / DAYS / EXTRA below when rerunning; they hold hand-checked wording."""
import re, html, json, subprocess, pathlib, datetime, urllib.parse
BASE = "https://www.amanabank.lk/personal/services/visa-debit-card/offers/"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "offers_amana.json"
TODAY = datetime.date.today().isoformat()
PAGES = {"dining": "Dining", "supermarket": "Supermarkets", "leisure-and-hospitality": "Hotels",
         "healthcare-and-wellness": "Health & Beauty", "clothing-and-retail": "Fashion",
         "lifestyle-and-others": "Fashion"}
CAT = {"Universal Travel Bureau (Pvt) Ltd Travels Partnership": "Travel", "Claasic Travels": "Travel",
       "Aaalam Travels & Tours": "Travel", "Crazy Jets": "Travel", "Earl's Regency, Kandy": "Other",
       "TITAN Watches": "Jewellery", "Titan": "Jewellery", "Eliseo Aesthetics Salon": "Health & Beauty",
       "La Perfumerie.lk": "Health & Beauty", "The Harvest": "Other", "Dr Mobile": "Home & Electronics",
       "Union Car Care": "Auto", "The Royal Peak Resort": "Hotels", "Bambino Baby Shop": "Other"}
OVER = {
 "DINEMORE": "7.5% off dine-in orders",
 "Club Hotel Dolphin": "15% off all meal plans (BB, HB, FB)",
 "Dickwella Resort & Spa": "15% off all meal plans (BB, HB, FB)",
 "Occidental Eden Beruwala": "15% off all meal plans (BB, HB, FB)",
 "Hotel Sigiriya": "15% off all meal plans (BB, HB, FB)",
 "Occidental Paradise Dambulla": "15% off all meal plans (BB, HB, FB)",
 "Newburgh Ella": "15% off all meal plans (BB, HB, FB)",
 "Claasic Travels": "LKR 10,000 off air tickets and bookings; 15% off cruises (Prestige cards)",
 "Amaya Hills Kandy": "Up to 38% off with promo code AMAYA26",
 "Amaya Lake Dambulla": "Up to 32% off with promo code AMAYA26",
 "Amaya Beach Pasikudah": "Up to 38% off with promo code AMAYA26",
 "Sheraton Hotel Colombo": "20% off dinner buffet at Colombo Kitchen and Bayu",
 "Aaalam Travels & Tours": "Discount on selected international holiday packages",
 "Durdans Hospital": "Up to 20% off lab tests, 10% off wellness packages",
 "MediHelp": "25% off health check packages, 15% off lab tests and radiology",
 "Nawaloka Hospitals": "15% off ECG and X-rays; 10% off Echo, treadmill test and dental",
 "Earl's Regency, Kandy": "15% off wedding packages (excluding meals)",
}
SPECIAL = "Only on 8, 15, 26 and 31 December"
EXTRA = {n: [SPECIAL] for n in ["Be Desi","Be Dapper","Giggles Lanka","Sultan","Raja & Rani","Urban Kids"]}
EXTRA.update({"Claasic Travels": ["Prestige cardholders only"],
 "Aaalam Travels & Tours": ["Prestige Banking and Business Plus Platinum customers only"],
 "Sheraton Hotel Colombo": ["Not on 24, 25 or 31 December"]})
NOTE = {"Glomark": "Min bill Rs 7,500; max discount Rs 4,000; 5 units/kg per product; one transaction per card per day; several staples excluded.",
 "Aaalam Travels & Tours": "Bookings of Rs 1,000,000 to 3,499,999, advance payment by Amana debit card; discount depends on invoice value.",
 "DINEMORE": "Dine-in only at Dinemore outlets. Bill Rs 5,000 to 10,000.",
 "MediHelp": "Full payment by Amana debit card. Cannot be combined with other offers.",
 "Durdans Hospital": "Room charge discount only above Deluxe category. Full payment by Amana debit card.",
 "Earl's Regency, Kandy": "Minimum 350 packs. Cannot be combined with other offers."}
for n in ["Ekho Safari","Ekho Sigiriya","Ekho Lake House","Hotel Suisse","Salt House","EKHO Belihuloya","EKHO Kithulgla","Queens Hotel"]:
    OVER[n] = "Up to 25% off stays"
    NOTE[n] = "Book 1-31 Dec 2026 for stays 1 Dec 2026 to 31 Mar 2027. Blackout 20 Dec to 10 Jan."
for n in ["Araliya Green City","Araliya Green Hills","Araliya Red","Sudu Araliya-Polonnaruwa","Araliya beach resort-Unawatuna","Sigiriya King's resort By Araliya"]:
    NOTE[n] = "Subject to room availability. The bank page says 'credit card holders' for some Araliya hotels; confirm a debit card qualifies."

def clean(x): return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", x)).split())
def cut(x, n): return x if len(x) <= n else x[:n - 1].rsplit(" ", 1)[0].rstrip(" ,;:.(-") + "…"
def nice(iso):
    d = datetime.date.fromisoformat(iso); return f"{d.day} {d:%b %Y}"

res, seen = [], set()
for page, cat in PAGES.items():
    url = BASE + page + ".html"
    h = subprocess.run(["curl","-sL","--fail","-A","Mozilla/5.0 (Macintosh) Chrome/120",url],
                       capture_output=True, check=True).stdout.decode("utf-8","ignore")
    for it in h.split('<li class="xList-item">')[1:]:
        it = it.split('<div class="row sub-row"')[0]
        g = lambda p: (re.search(p, it, re.S) or [None, ""])[1]
        m = clean(g(r'class="pop_up_title">(.*?)</h3>'))
        s, e = g(r'"start":\s*"([^"]*)"'), g(r'"end":\s*"([^"]*)"')
        if not m or (e and e < TODAY) or (m, e) in seen: continue
        seen.add((m, e))
        o = OVER.get(m) or clean(g(r'"description":\s*"(.*?)"\s*\}'))
        o = re.sub(r"\s*\(?December\)?$", "", o)
        tc = clean(it.split('class="pop-row-3">')[-1])
        tc = re.search(r"Terms (?:&|and) Conditions(.*)", tc)
        tc = tc[1].split("Offer Period")[0] if tc else ""
        tc = re.sub(r"General (T&C|Terms (&|and) Conditions) [Aa]pply\.?", "", tc).strip()
        pct = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*%", o)]
        p = max(pct, default=0)
        v = f"{nice(s)} to {nice(e)}" if s and e else ""
        x = list(EXTRA.get(m, []))
        w = []
        if m == "Glomark": w = ["Wed"]; v += ", Wednesdays only"
        if s and s == e: v = f"{nice(s)} only"; x.append("Only on " + nice(s))
        elif s > TODAY: v = "Valid " + v
        img = g(r'<img src="([^"]+)"')
        img = urllib.parse.urljoin("https://www.amanabank.lk/", urllib.parse.quote(img)) if img else ""
        c = CAT.get(m, cat)
        res.append({"b":"Amana Bank","m":m,"o":cut(o,200),"c":c,"u":url,"n":["visa"],"t":["debit"],
          "r":[], "e":e, "v":cut(v,110), "d":cut(NOTE.get(m, tc),260),
          "l":g(r'data-districts="([^"]*)"').replace(",", ", ").title(), "w":w,
          "p":int(p) if p == int(p) else p, "x":x, "i":img})
order = ["Dining","Supermarkets","Hotels"]
res.sort(key=lambda r: order.index(r["c"]) if r["c"] in order else 3)
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1))
print(len(res), {c: sum(r["c"] == c for r in res) for c in {r["c"] for r in res}})
for r in res:
    if r["c"] not in order: print(r["m"], "|", r["c"], "|", r["o"][:60], "|", r["p"])
