# ComBank offers transcribed from the offer images (OCR + visual check of the multi-merchant posters).
import json, re
rows = {r[0]: r for r in json.load(open('combank_list.json'))}  # keyed by page path
S3 = 'https://s3.ap-southeast-1.amazonaws.com/static.combank.cloud/photos/shares/'
out = []

def add(page, merchant, offer, cat, cards='ComBank Credit & Debit Cards', end='2026-12-31', start='', days='', note=''):
    out.append(dict(bank='Commercial Bank', merchant=merchant, offer=offer, cat=cat, cards=cards, end=end, start=start,
        days=days, detail=note, url='https://www.combank.lk/rewards-promotion/' + page, image=S3 + rows[page][2]))

CD = 'ComBank Credit & Debit Cards'; CR = 'ComBank Credit Cards'; MC = 'ComBank Mastercard Credit & Debit Cards'
VI = 'ComBank Visa Cards'; PR = 'ComBank Premium Cards: Visa Infinite, Visa Signature, Mastercard World, UnionPay Prestige Diamond/Platinum'

# restaurants
add('food-restaurants/savor-the-freshness-of-every-season-with-ceylon-isle-harvest-using-combank-cards', 'Ceylon Isle Harvest', 'Discount on vegetables & fruits', 'Supermarket', CD, note='Min bill Rs 2,000, max discount Rs 8,000')
add('food-restaurants/a-tase-of-something-special-awaits-at-crystal-jade-with-combank-mastercards', 'Crystal Jade', '15% off', 'Dining', MC, note='Min bill Rs 20,000. Dine-in and takeaway')
add('food-restaurants/your-favourite-burgers-just-got-more-rewarding-with-combank-mastercards', 'Burger King', '15% off', 'Dining', MC, note='Min bill Rs 3,000. Dine-in and takeaway')
add('food-restaurants/make-every-bite-a-little-more-delightful-at-delifrance-with-combank-mastercards', 'Délifrance', '15% off', 'Dining', MC, note='Min bill Rs 2,500. Dine-in and takeaway')
add('food-restaurants/satisfy-your-sweet-tooth-with-baskin-robbins-using-combank-mastercards', 'Baskin Robbins', '15% off', 'Dining', MC, note='Min bill Rs 1,500')
add('food-restaurants/satisfy-your-sweet-tooth-this-christmas-with-imorich-using-combank-mastercards', 'Imorich 1L ice cream at Keells', '20% off', 'Supermarket', MC, '2026-12-29', '2026-12-15')
add('food-restaurants/make-your-next-sub-even-more-satisfying-with-combank-mastercards', 'Subway (Havelock City, Rajagiriya, Mt Lavinia)', '15% off', 'Dining', MC, note='Min bill Rs 2,000')
for m in ['Alhambra', 'Oasis 1 Lounge', 'The Gardenia Coffee Shop', 'Mizu, Ramada Colombo', 'The Secret Garden, Ramada Colombo',
          'Dine, Radisson Hotel Colombo', 'On 14 Lounge & Bar', 'Fusion, Radisson Blu Galadari', 'Bommu Rooftop',
          'The Bay Poolside Bar, Radisson Blu Galadari', 'Sforno Poolside Trattoria, Radisson Colombo', 'Dine, Radisson Hotel Kandy',
          'Bommu', 'Curry Pot Restaurants', 'Kenya Hanabi']:
    add('food-restaurants/tap-into-something-delicious-with-combank-visa-cards', m, '20% off', 'Dining', VI, '2027-01-31', days='Thu', note='Tap to pay with Visa')
add('food-restaurants/tap-into-something-delicious-with-combank-visa-cards', 'A&M', '20% off beverages', 'Dining', VI, '2027-01-31', days='Thu')
add('food-restaurants/tap-into-something-delicious-with-combank-visa-cards', 'The English Cake Company', '15% off savouries, cakes & hot drinks', 'Dining', VI, '2027-01-31', days='Thu')
add('food-restaurants/tap-into-something-delicious-with-combank-visa-cards', 'The Commons Coffee House', '15% off bills above Rs 4,000', 'Dining', VI, '2027-01-31', days='Thu')
add('food-restaurants/enjoy-the-art-of-dining-at-sheraton-colombo-with-combank-credit-and-debit-cards', 'Sheraton Colombo - Colombo Kitchen', '20% credit / 10% debit, dinner buffet', 'Dining', CD, '2026-12-30', note='Min bill Rs 8,000, max 6 guests, reserve ahead. Not 24-25 Dec. 077 389 4097')
add('food-restaurants/sip-the-freshness-taste-the-life-at-colombo-coffee-company-with-combank-credit-and-debit-cards', 'Colombo Coffee Company', 'Discount on coffee powder & beans (10% debit)', 'Dining', CD)
for m in ['Segafredo Caffè (One Galle Face)', 'Subway (Port City, CCC, One Galle Face)']:
    add('food-restaurants/enjoy-the-art-of-dining-at-segafredo-cafe-or-subway-with-combank-credit-and-debit-cards', m, 'Card discount, rates on poster', 'Dining', CD)
add('food-restaurants/enjoy-the-art-of-dining-at-pegasus-reef-wattala-with-combank-credit-and-debit-cards', 'Pegasus Reef Wattala', '20% off weekday lunch & dinner buffet', 'Dining', CD, '2026-12-30', days='Mon,Tue,Wed,Thu,Fri', note='Max discount Rs 10,000. Not 24-26 Dec')
add('food-restaurants/enjoy-the-art-of-dining-at-hilton-colombo-with-combank-credit-cards', 'Hilton Colombo - Graze Kitchen & more', '20% off', 'Dining', CR, '2026-12-30', note='Max bill Rs 75,000. Not 24-25 Dec')
add('food-restaurants/enjoy-the-art-of-dining-at-ramada-with-combank-credit-and-debit-cards', 'Ramada Colombo', '10% off dine-in (credit)', 'Dining', CD, '2026-12-30', note='Debit min bill Rs 10,000. Not 24-25 Dec')
add('food-restaurants/enjoy-the-art-of-dining-at-pullman-city-centre-colombo-with-combank-credit-and-debit-cards', 'Pullman City Centre Colombo', '20% credit / 10% debit, Sunday brunch & dinner', 'Dining', CD, note='Max bill Rs 50,000. 076 401 4738')
add('food-restaurants/enjoy-the-art-of-dining-at-the-blue-water-hotel-and-spa-with-combank-credit-cards', 'Seven Seas, The Blue Water Hotel', 'Up to 50% off (2 pax 50%, 3 pax 33%, 4 pax 25%, 5-10 pax 20%)', 'Dining', CR, note='Max saving Rs 15,000. 076 889 3696')
for m in ['KIN', 'Popeyes', 'Crystal Jade', 'Délifrance', 'Subway']:
    add('food-restaurants/enjoy-the-art-of-dining-at-your-favourite-softlogic-restaurants-with-combank-credit-and-debit-cards', m + ' (Softlogic)', '20% credit / 10% debit', 'Dining', CD, '2026-12-30', days='Wed', note='Softlogic restaurants offer')
add('food-restaurants/enjoy-the-art-of-dining-at-galle-face-hotel-with-combank-credit-cards', 'Galle Face Hotel', '20% off', 'Dining', CR, '2026-12-30', note='Max bill Rs 30,000. Not 24-25 Dec. 077 722 2135')
# poster 26: only entries still valid on 21 Dec 2026
for m, o, c, e, n in [
    ('Il Gelato', '20% off', CD, '2026-12-31', 'Min bill Rs 2,000. 011 291 1059'),
    ('Jade Restaurant', '20% off, Sat & Sun only', CR, '2026-12-31', 'Bill Rs 5,000-25,000. 011 281 8181'),
    ("The Emperor's Den", '15% credit / 10% debit', CD, '2026-12-31', 'Dine-in. 076 544 4888'),
    ("Diner's Lounge", '15% credit / 10% debit', CD, '2027-01-31', '077 007 8686'),
    ('Grand Oriental Hotel - Harbour Room', 'Up to 10% off', CR, '2027-01-31', 'Dine-in. 011 232 0320'),
    ('Tables by AMR', 'Up to 10% off a la carte', CR, '2027-02-15', '076 834 2505'),
    ('Great Wall Restaurant', 'Up to 20% credit / 15% debit', CD, '2026-12-31', 'Min bill Rs 3,000, max discount Rs 5,000. 011 276 7767'),
    ('V Eleven One, Ratmalana', '10% off', CD, '2026-12-31', 'Min bill Rs 5,000. 011 263 3911')]:
    add('food-restaurants/enjoy-the-art-of-dining-at-your-favourite-restaurant-with-combank-credit-and-debit-cards', m, o, 'Dining', c, e, note=n)
add('premium-card-offers/enjoy-the-art-of-dining-at-ramada-with-combank-premium-credit-cards', 'Ramada Colombo', '25% off', 'Dining', PR, '2026-12-30', note='Max bill Rs 50,000. Not 24-25 Dec')
add('premium-card-offers/enjoy-the-art-of-dining-at-hilton-colombo-with-combank-premium-credit-cards', 'Hilton Colombo - Graze Kitchen, Emperor\'s Wok, Café Kai', '25% off (Café Kai 20% on cakes)', 'Dining', PR, '2026-12-30', note='Max bill Rs 75,000. Not 24-25 Dec')
add('premium-card-offers/enjoy-the-art-of-dining-at-pullman-city-centre-colombo-with-combank-premium-credit-cards', 'Pullman City Centre Colombo', '30% off Sunday brunch & dinner', 'Dining', PR, note='Max bill Rs 50,000. 076 401 4738')
add('premium-card-offers/enjoy-the-art-of-dining-at-galle-face-hotel-with-combank-premium-credit-cards', 'Galle Face Hotel', '25% off', 'Dining', PR, '2026-12-30', note='Max bill Rs 30,000. Not 24-25 Dec')

add('prestige-offers/indulge-in-fine-dining-at-hilton-colombo-with-combank-prestige-cards', 'Hilton Colombo', '30% off', 'Dining', 'ComBank Prestige Cards', note="Poster notes: Emperor's Wok lunch set menu")
# Kandy City Centre poster (its Keells offer ended 26 Dec)
for m, o, c, n in [
    ('Singer Mega', 'Up to 60% off', 'Electronics & Home', 'Selected items'),
    ('A Pictures', 'Up to 20% off', 'Other', 'Selected products, not combined with other promotions'),
    ('Royal Cashew', 'Up to 15% off', 'Shopping', 'Premier cashew packets only'),
    ('Mallika Hemachandra Jewellers', 'Up to 40% off', 'Jewellery', 'Up to 40% diamonds & coloured stones, up to 20% 22kt gold'),
    ('Chamathka Jewellery', 'Up to 20% off', 'Jewellery', 'Silver jewellery, min bill Rs 5,000'),
    ('Giva', '15% off', 'Jewellery', ''),
    ('Colombo Coffee Company', '10% off', 'Dining', 'Coffee powder & beans')]:
    add('seasonal-offers/better-watch-out-at-kcc-you-might-just-buy-it-all-with-combank-cards', m + ' (Kandy City Centre)', o, c, CD, note=n)
add('seasonal-offers/better-watch-out-at-kcc-you-might-just-buy-it-all-with-combank-cards', 'Burger King (Kandy City Centre)', '20% credit / 10% debit', 'Dining', CD, '2026-12-30', days='Wed', note='Dine-in and takeaway, not with other offers')

# hotels, travel
add('prestige-offers/sail-into-the-sunset-with-sail-lanka-charter-using-combank-prestige-credit-cards', 'Sail Lanka Charter', '15% off sunset cruises', 'Travel', 'ComBank Prestige Credit Cards', note='Max discount Rs 40,000')
add('leisure/relax-recharge-and-unwind-at-sheraton-kosgoda-with-combank-credit-and-debit-cards', 'Sheraton Kosgoda Turtle Beach Resort', '25% off stays', 'Hotels', CD, note='+15% off F&B and spa. 091 760 0100')
add('leisure/treat-yourself-to-a-memorable-festive-escape-at-shangri-la-with-combank-mastercards', 'Shangri-La Colombo & Hambantota', 'Festive offers', 'Hotels', MC)
for m, o in [('Radisson Blu Resort Galle', '20% off flexible room rates'), ('Radisson Hotel Colombo', '20% off flexible room rates'),
             ('Radisson Hotel Kandy', '20% off flexible room rates'), ('Clove Beach Wadduwa', '20% off flexible room rates')]:
    add('leisure/tap-into-your-next-getaway-with-combank-visa-cards', m, o, 'Hotels', VI, '2027-01-31', days='Thu')
add('leisure/relax-at-anantaya-resorts-and-spa-with-combank-credit-and-debit-cards', 'Anantaya Resorts & Spa (Chilaw, Pasikudah)', '40% off weekdays, 30% weekends', 'Hotels', CD, note='011 724 7325')
add('travel/visit-your-favourite-holiday-destination-with-crazy-jets-and-combank-credit-cards', 'CrazyJets.com', '15% off', 'Travel', CD)
add('travel/visit-your-favourite-holiday-destination-with-find-my-fare-using-combank-credit-and-debit-cards', 'Findmyfare', '20% off base fare', 'Travel', CD, note='Promo code COM20. Travel to 31 Jul 2027')
add('travel/travel-to-your-favourite-destination-with-sri-lankan-airlines-using-combank-credit-cards', 'SriLankan Airlines', '0% instalments up to 12 months', 'Travel', CR)

# shopping and everything else
add('prestige-offers/shop-duty-free-with-more-savings-at-china-duty-free-with-combank-prestige-credit-cards', 'China Duty Free', '12.5% off', 'Shopping', 'ComBank Prestige Credit Cards', note='Min USD 300, max USD 100 off')
add('other-offers/shop-duty-free-at-cdf-duty-free-now-and-pay-later-with-combank-credit-cards', 'China Duty Free', '7.5% off', 'Shopping', CR, note='Min USD 200, max USD 50 off')
add('premium-card-offers/shop-duty-free-at-cdf-duty-free-now-and-pay-later-with-combank-premium-credit-cards', 'China Duty Free', '10% off + 0% for 12 months', 'Shopping', PR, note='Min USD 300, max USD 100 off')
add('seasonal-offers/enjoy-unbeatable-discounts-with-combank-cards-when-you-pay-using-the-mintpay-app', 'Mintpay app partner stores', '20-30% off, dates vary by store', 'Online', CD, '2026-12-30')
add('prestige-offers/timeless-elegance-at-chatham-luxury-watches-with-combank-prestige-credit-cards', 'Chatham Luxury Watches', 'Up to 15% off', 'Jewellery', 'ComBank Prestige Credit Cards', note='0% up to 36 months')
add('online-shopping/great-online-deals-at-hemas-estore-with-combank-credit-and-debit-cards', 'Hemas eStore', '20% credit / 15% debit', 'Online', CD, days='', note='20th-30th of each month')
add('online-shopping/unlock-great-deals-on-online-purchases-via-cargills-online-with-combank-credit-cards', 'Cargills Online', '10% off', 'Online', CR, '2026-12-30', days='Wed', note='Min Rs 2,500, max discount Rs 1,000')
add('online-shopping/great-online-salary-week-deals-at-tudolk-with-combank-credit-and-debit-cards', 'tudo.lk salary week', '10% off', 'Online', CD, note='23rd-30th of each month, max Rs 10,000')
add('online-shopping/great-online-deals-with-tudolk-using-combank-credit-and-debit-cards', 'tudo.lk Cyber Monday', '10% off', 'Online', CD, days='Mon', note='Max discount Rs 10,000')
add('mobile-electronic-equipment/revitalize-your-home-at-singer-with-combank-credit-cards', 'Singer', '0% instalments up to 48 months', 'Electronics & Home', CR)
add('mobile-electronic-equipment/revitalize-your-home-at-abans-with-combank-credit-cards', 'Abans', '0% instalments up to 48 months', 'Electronics & Home', CR)
add('furniture-appliances/revitalize-your-home-with-damro-using-combank-credit-cards', 'Damro', 'Up to 10% off + 0% up to 48 months', 'Electronics & Home', CR)
add('supermarket/unwrap-the-seasonal-magic-at-keells-hampers-with-combank-credit-cards', 'Keells hampers', '0% for 6 months', 'Supermarket', CR)
add('supermarket/get-10-cashback-at-selected-supermarkets-with-combank-lankapay-jcb-credit-and-debit-cards', 'Arpico, Cargills, Glomark, Keells, Laugfs, Spar', '10% cashback', 'Supermarket', 'ComBank LankaPay JCB Credit & Debit Cards', note='Max Rs 500 a day')
add('supermarket/unwrap-the-seasonal-magic-at-cargills-food-city-hampers-with-combank-credit-cards', 'Cargills Food City hampers', '10% off', 'Supermarket', CD, note='Min Rs 30,000')
add('supermarket/unwrap-the-seasonal-magic-at-arpico-hampers-with-combank-credit-cards', 'Arpico hampers', '0% for 6 months', 'Supermarket', CR)
add('supermarket/unwrap-the-seasonal-magic-at-spar-supermarket-hampers-with-combank-credit-cards', 'Spar hampers', '0% for 6 months', 'Supermarket', CR)
add('supermarket/enjoy-the-best-supermarket-fresh-deals-at-softlogic-glomark-with-combank-credit-and-debit-cards', 'Glomark - fresh', '25% off vegetables, fruit, fish, meat', 'Supermarket', CD, '2026-12-30', days='Wed', note='Min Rs 4,000, max Rs 3,000')
add('supermarket/enjoy-the-best-supermarket-fresh-deals-at-spar-supermarket-with-combank-credit-cards', 'Spar - fresh', '20% off vegetables, fruit, seafood, meat', 'Supermarket', CR, '2026-12-29', days='Tue', note='Min Rs 5,000, max Rs 2,000')
add('fashion-jewellery/treat-yourself-to-a-festive-make-over-at-bc-lifestyle-studio-with-combank-mastercards', 'BC Lifestyle Studio', '10% off bills over Rs 10,000', 'Health & Beauty', MC, '2026-12-31', '2026-12-25')
add('fashion-jewellery/indulge-in-some-well-deserved-pampering-at-noelines-wellness-with-combank-mastercards', "Noeline's Wellness", '20% off', 'Health & Beauty', MC, '2027-01-15')
add('fashion-jewellery/stock-up-on-your-beauty-favourites-at-british-cosmetics-one-galle-face-with-combank-mastercards', 'British Cosmetics, One Galle Face', '10% off bills over Rs 4,500', 'Health & Beauty', MC, '2026-12-31', '2026-12-25')
for i, m in [('fashion-jewellery/spend-at-cool-planet-and-win-with-combank-mastercards', 'Cool Planet'), ('fashion-jewellery/spend-at-havelock-city-mall-and-win-with-combank-mastercards', 'Havelock City Mall'), ('fashion-jewellery/spend-at-thilakawardhana-and-win-with-combank-mastercards', 'Thilakawardhana'), ('fashion-jewellery/spend-at-fashion-bug-and-win-with-combank-mastercards', 'Fashion Bug')]:
    add(i, m, 'Spend Rs 10,000+ to enter a cash draw', 'Shopping', MC)
add('fashion-jewellery/give-the-gift-of-timeless-elegance-at-alankara-with-combank-mastercards', 'Alankara', '30% off', 'Jewellery', MC)
for m, o in [('Vijitha Yapa Bookshop', '10-15% off books & stationery'), ('Innovation Revamped', '15% off total bill'),
             ('Celcius Luxury Bedding', '20% off'), ('Stripes & Checks', '20% off, max Rs 5,000'), ('Amanté', '25% off'),
             ('Fusion (fashion)', '15% off bills above Rs 15,000'), ('Spring & Summer', '10% off total bill')]:
    add('fashion-jewellery/tap-into-a-treat-for-yourself-with-combank-visa-cards', m, o, 'Shopping', VI, '2027-01-31', days='Thu')
add('healthcare/sign-up-for-an-annual-health-club-membership-at-shangri-la-colombo-with-combank-mastercards', 'Shangri-La Colombo Health Club', '1 bonus month on annual membership', 'Health & Beauty', MC, note='+20% off Chi, The Spa')
add('healthcare/embark-the-journey-of-holistic-healing-at-siddhalepa-clinic-with-combank-credit-and-debit-cards', 'Siddhalepa Clinics', 'Discount on treatments (15% debit)', 'Health & Beauty', CD, note='Min Rs 10,000')
add('healthcare/embrace-the-wisdom-of-ayurveda-at-siddhalepa-hospital-with-combank-credit-and-debit-cards', 'Siddhalepa Ayurveda Hospital', '20% off room rate', 'Health & Beauty', CD)
add('education/enjoy-special-discounts-at-sampath-super-with-combank-credit-and-debit-cards', 'Sampath Super (stationery)', '40% credit / 30% debit', 'Shopping', CD, '2027-01-03', note='12-13, 19-20, 26-27 Dec, 2-3 Jan. Max Rs 2,000')
add('auto/reliable-power-to-your-journey-at-green-ev-with-combank-credit-and-debit-cards', 'Green EV charging', 'Bonus points on top-ups', 'Auto', CD)
add('auto/fuel-your-journey-with-savings-on-mobil-engine-oil-with-combank-credit-and-debit-cards', 'Mobil experience centre', '20% credit / 15% debit', 'Auto', CD, note='24th to 11th of each month')
add('other-offers/tap-into-feeling-your-best-with-combank-visa-cards', 'Pearl Bay and leisure partners', '20-25% off', 'Other', VI, '2027-01-31', days='Thu')
add('other-offers/experience-the-elegance-of-living-at-mega-tile-with-combank-credit-cards', 'Mega Tile', '15% off + 0% up to 12 months', 'Electronics & Home', CD)
add('other-offers/make-every-space-extraordinary-with-lanka-tiles-using-combank-credit-cards', 'Lanka Tiles', '0% up to 36 months', 'Electronics & Home', CR)
add('other-offers/discover-sri-lankas-best-entertainment-with-myticketslk-using-combank-credit-cards', 'MyTickets.lk', 'Instalments up to 6 months', 'Other', CR)
add('other-offers/powering-sri-lanka-with-smarter-technology-ewis-and-combank-premium-cards', 'Ewis', 'Instalments up to 24 months', 'Electronics & Home', PR)
add('other-offers/experience-seamless-worldwide-delivery-at-dhl-with-combank-credit-and-debit-cards', 'DHL', 'Discount on export documents & parcels', 'Other', CD)
add('q-payment-app-offers/enjoy-a-20-cashback-at-arpico-supermarket-with-q-payment-app', 'Arpico (Q+ app)', '20% cashback on Wednesdays', 'Supermarket', CD, '2026-12-30', days='Wed', note='Selected outlets, min Rs 3,500')
add('q-payment-app-offers/enjoy-a-10-cashback-at-keells-with-q-payment-app', 'Keells (Q+ app)', '10% cashback', 'Supermarket', CD, note='3+ scan & pay a week, max Rs 500')
add('q-payment-app-offers/enjoy-a-25-cashback-for-expressway-toll-payments-with-q-payment-app', 'Expressway tolls (Q+ app)', '25% cashback', 'Auto', CD, note='Max Rs 250 per payment')
add('product-promotions/enjoy-up-to-50-off-exclusive-for-anagi-credit-and-debit-cards', 'Anagi cardholder offers', 'Up to 50% off, various merchants', 'Other', 'ComBank Anagi Credit & Debit Cards')
add('other-offers/buy-now-and-pay-later-with-combank-credit-cards', 'Any merchant over Rs 25,000', '0% instalments up to 12 months', 'Installments', CR, note='Call 1316 within 7 days')
for i, m, o in [('online-shopping/make-your-online-payments-with-combank-credit-cards', 'Online payments', '12-36'), ('fashion-jewellery/elegance-made-easy-with-combank-credit-cards', 'Jewellery purchases', '12-36'), ('healthcare/settle-your-hospital-bills-with-combank-credit-cards', 'Hospital bills', '12-36'), ('education/pay-for-your-education-with-combank-credit-cards', 'Education fees', '12-36'),
                ('travel/explore-your-dream-holiday-destination-effortlessly-with-combank-credit-cards', 'Travel & holidays', '12-36'), ('other-offers/go-solar-and-go-green-with-combank-credit-cards', 'Solar systems', '12-48')]:
    add(i, m, f'Convert to {o} month payment plan', 'Installments', CR)
add('other-offers/pay-your-insurance-premiums-using-combank-credit-cards', 'Insurance premiums', '12 month payment plan', 'Installments', CR)
add('education/special-credit-card-easy-payment-plans-for-the-student-of-acca', 'ACCA fees', '6 or 12 month payment plan', 'Installments', CR)
add('education/enjoy-special-credit-card-easy-payment-plans-for-the-student-and-members-of-aicpa-and-cima-with-combank-credit-cards', 'AICPA & CIMA fees', '6 or 12 month payment plan', 'Installments', CR)

json.dump(out, open('data_combank.json', 'w'), ensure_ascii=False)
print('combank', len(out))

for n,o,e in json.load(open('hotels.json')):
    deb='Debit' in o
    add('leisure/relax-at-your-favourite-holiday-destination-with-combank-credit-and-debit-cards', n, re.sub(r'^(Credit & Debit|Credit) - ','',o), 'Hotels', CD if deb else CR, e)
json.dump(out, open('data_combank.json', 'w'), ensure_ascii=False)
print('combank with hotels', len(out))
