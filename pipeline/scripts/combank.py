# ComBank offers transcribed from the offer images (OCR + visual check of the multi-merchant posters).
import json, re
rows = json.load(open('combank_list.json'))
S3 = 'https://s3.ap-southeast-1.amazonaws.com/static.combank.cloud/photos/shares/'
out = []

def add(i, merchant, offer, cat, cards='ComBank Credit & Debit Cards', end='2026-12-31', start='', days='', note=''):
    out.append(dict(bank='Commercial Bank', merchant=merchant, offer=offer, cat=cat, cards=cards, end=end, start=start,
        days=days, detail=note, url='https://www.combank.lk/rewards-promotion/' + rows[i][0], image=S3 + rows[i][2]))

CD = 'ComBank Credit & Debit Cards'; CR = 'ComBank Credit Cards'; MC = 'ComBank Mastercard Credit & Debit Cards'
VI = 'ComBank Visa Cards'; PR = 'ComBank Premium Cards: Visa Infinite, Visa Signature, Mastercard World, UnionPay Prestige Diamond/Platinum'

# restaurants
add(5, 'Cloé Café', '10% off dine-in', 'Dining', MC, '2026-12-26', '2026-12-20')
add(6, 'Ceylon Isle Harvest', 'Discount on vegetables & fruits', 'Supermarket', CD, note='Min bill Rs 2,000, max discount Rs 8,000')
add(7, 'Crystal Jade', '15% off', 'Dining', MC, note='Min bill Rs 20,000. Dine-in and takeaway')
add(8, 'Burger King', '15% off', 'Dining', MC, note='Min bill Rs 3,000. Dine-in and takeaway')
add(9, 'Délifrance', '15% off', 'Dining', MC, note='Min bill Rs 2,500. Dine-in and takeaway')
add(10, 'Baskin Robbins', '15% off', 'Dining', MC, note='Min bill Rs 1,500')
add(11, 'Imorich 1L ice cream at Keells', '20% off', 'Supermarket', MC, '2026-12-29', '2026-12-15')
add(12, 'Subway (Havelock City, Rajagiriya, Mt Lavinia)', '15% off', 'Dining', MC, note='Min bill Rs 2,000')
for m in ['Alhambra', 'Oasis 1 Lounge', 'The Gardenia Coffee Shop', 'Mizu, Ramada Colombo', 'The Secret Garden, Ramada Colombo',
          'Dine, Radisson Hotel Colombo', 'On 14 Lounge & Bar', 'Fusion, Radisson Blu Galadari', 'Bommu Rooftop',
          'The Bay Poolside Bar, Radisson Blu Galadari', 'Sforno Poolside Trattoria, Radisson Colombo', 'Dine, Radisson Hotel Kandy',
          'Bommu', 'Curry Pot Restaurants', 'Kenya Hanabi']:
    add(13, m, '20% off', 'Dining', VI, '2027-01-31', days='Thu', note='Tap to pay with Visa')
add(13, 'A&M', '20% off beverages', 'Dining', VI, '2027-01-31', days='Thu')
add(13, 'The English Cake Company', '15% off savouries, cakes & hot drinks', 'Dining', VI, '2027-01-31', days='Thu')
add(13, 'The Commons Coffee House', '15% off bills above Rs 4,000', 'Dining', VI, '2027-01-31', days='Thu')
add(14, 'Sheraton Colombo - Colombo Kitchen', '20% credit / 10% debit, dinner buffet', 'Dining', CD, '2026-12-30', note='Min bill Rs 8,000, max 6 guests, reserve ahead. Not 24-25 Dec. 077 389 4097')
add(15, 'The English Cake Company', 'Up to 15% off', 'Dining', CD, '2026-12-23')
add(16, 'Colombo Coffee Company', 'Discount on coffee powder & beans (10% debit)', 'Dining', CD)
add(17, 'Ting', '20% credit / 10% debit', 'Dining', CD, '2026-12-25', '2026-10-30', 'Fri', 'Min bill Rs 2,000, max discount Rs 1,000')
for m in ['Segafredo Caffè (One Galle Face)', 'Subway (Port City, CCC, One Galle Face)']:
    add(18, m, 'Card discount, rates on poster', 'Dining', CD)
add(19, 'Pegasus Reef Wattala', '20% off weekday lunch & dinner buffet', 'Dining', CD, '2026-12-30', days='Mon,Tue,Wed,Thu,Fri', note='Max discount Rs 10,000. Not 24-26 Dec')
add(20, 'Hilton Colombo - Graze Kitchen & more', '20% off', 'Dining', CR, '2026-12-30', note='Max bill Rs 75,000. Not 24-25 Dec')
add(21, 'Ramada Colombo', '10% off dine-in (credit)', 'Dining', CD, '2026-12-30', note='Debit min bill Rs 10,000. Not 24-25 Dec')
add(22, 'Pullman City Centre Colombo', '20% credit / 10% debit, Sunday brunch & dinner', 'Dining', CD, note='Max bill Rs 50,000. 076 401 4738')
add(23, 'Seven Seas, The Blue Water Hotel', 'Up to 50% off (2 pax 50%, 3 pax 33%, 4 pax 25%, 5-10 pax 20%)', 'Dining', CR, note='Max saving Rs 15,000. 076 889 3696')
for m in ['KIN', 'Popeyes', 'Crystal Jade', 'Délifrance', 'Subway']:
    add(24, m + ' (Softlogic)', '20% credit / 10% debit', 'Dining', CD, '2026-12-30', days='Wed', note='Softlogic restaurants offer')
add(25, 'Galle Face Hotel', '20% off', 'Dining', CR, '2026-12-30', note='Max bill Rs 30,000. Not 24-25 Dec. 077 722 2135')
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
    add(26, m, o, 'Dining', c, e, note=n)
add(78, 'Ramada Colombo', '25% off', 'Dining', PR, '2026-12-30', note='Max bill Rs 50,000. Not 24-25 Dec')
add(79, 'Hilton Colombo - Graze Kitchen, Emperor\'s Wok, Café Kai', '25% off (Café Kai 20% on cakes)', 'Dining', PR, '2026-12-30', note='Max bill Rs 75,000. Not 24-25 Dec')
add(80, 'Pullman City Centre Colombo', '30% off Sunday brunch & dinner', 'Dining', PR, note='Max bill Rs 50,000. 076 401 4738')
add(82, 'Galle Face Hotel', '25% off', 'Dining', PR, '2026-12-30', note='Max bill Rs 30,000. Not 24-25 Dec')

# hotels, travel
add(0, 'Sail Lanka Charter', '15% off sunset cruises', 'Travel', 'ComBank Prestige Credit Cards', note='Max discount Rs 40,000')
add(27, 'Sheraton Kosgoda Turtle Beach Resort', '25% off stays', 'Hotels', CD, note='+15% off F&B and spa. 091 760 0100')
add(28, 'Shangri-La Colombo & Hambantota', 'Festive offers', 'Hotels', MC)
for m, o in [('Radisson Blu Resort Galle', '20% off flexible room rates'), ('Radisson Hotel Colombo', '20% off flexible room rates'),
             ('Radisson Hotel Kandy', '20% off flexible room rates'), ('Clove Beach Wadduwa', '20% off flexible room rates')]:
    add(30, m, o, 'Hotels', VI, '2027-01-31', days='Thu')
add(31, 'Anantaya Resorts & Spa (Chilaw, Pasikudah)', '40% off weekdays, 30% weekends', 'Hotels', CD, note='011 724 7325')
add(72, 'CrazyJets.com', '15% off', 'Travel', CD)
add(73, 'Findmyfare', '20% off base fare', 'Travel', CD, note='Promo code COM20. Travel to 31 Jul 2027')
add(74, 'SriLankan Airlines', '0% instalments up to 12 months', 'Travel', CR)

# shopping and everything else
add(1, 'China Duty Free', '12.5% off', 'Shopping', 'ComBank Prestige Credit Cards', note='Min USD 300, max USD 100 off')
add(90, 'China Duty Free', '7.5% off', 'Shopping', CR, note='Min USD 200, max USD 50 off')
add(81, 'China Duty Free', '10% off + 0% for 12 months', 'Shopping', PR, note='Min USD 300, max USD 100 off')
add(2, 'Mintpay app partner stores', '20-30% off, dates vary by store', 'Online', CD)
add(3, 'Chatham Luxury Watches', 'Up to 15% off', 'Jewellery', 'ComBank Prestige Credit Cards', note='0% up to 36 months')
add(32, 'Hemas eStore', '20% credit / 15% debit', 'Online', CD, days='', note='20th-30th of each month')
add(33, 'Cargills Online', '10% off', 'Online', CR, '2026-12-30', days='Wed', note='Min Rs 2,500, max discount Rs 1,000')
add(34, 'tudo.lk salary week', '10% off', 'Online', CD, note='23rd-30th of each month, max Rs 10,000')
add(35, 'tudo.lk Cyber Monday', '10% off', 'Online', CD, days='Mon', note='Max discount Rs 10,000')
add(36, 'Singer', '0% instalments up to 48 months', 'Electronics & Home', CR)
add(37, 'Abans', '0% instalments up to 48 months', 'Electronics & Home', CR)
add(38, 'Damro', 'Up to 10% off + 0% up to 48 months', 'Electronics & Home', CR)
add(40, 'Keells hampers', '0% for 6 months', 'Supermarket', CR)
add(41, 'Arpico, Cargills, Glomark, Keells, Laugfs, Spar', '10% cashback', 'Supermarket', 'ComBank LankaPay JCB Credit & Debit Cards', note='Max Rs 500 a day')
add(42, 'Cargills Food City hampers', '10% off', 'Supermarket', CD, note='Min Rs 30,000')
add(43, 'Arpico hampers', '0% for 6 months', 'Supermarket', CR)
add(44, 'Cargills Food City - fresh', '25% off vegetables, fruit, seafood', 'Supermarket', CR, '2026-12-25', note='4 and 25 Dec only. Min Rs 4,000')
add(45, 'SaveMor Chandra Super, Piliyandala', '20% credit / 10% debit', 'Supermarket', CD, '2026-12-23', note='23 Dec only. Min Rs 4,000, max Rs 1,500')
add(46, 'Spar hampers', '0% for 6 months', 'Supermarket', CR)
add(47, 'Laugfs Super', '10% off total bill', 'Supermarket', CR, '2026-12-27', days='Sun', note='Min Rs 5,000, max Rs 1,000')
add(48, 'Keells - fresh', '25% off vegetables, fruit, seafood, meat', 'Supermarket', CR, '2026-12-26', days='Sat', note='Min Rs 6,000, max Rs 1,500')
add(49, 'Glomark - fresh', '25% off vegetables, fruit, fish, meat', 'Supermarket', CD, '2026-12-30', days='Wed', note='Min Rs 4,000, max Rs 3,000')
add(50, 'Spar - fresh', '20% off vegetables, fruit, seafood, meat', 'Supermarket', CR, '2026-12-29', days='Tue', note='Min Rs 5,000, max Rs 2,000')
add(52, 'Arpico - fresh', '25% off vegetables, fruit, seafood, meat', 'Supermarket', CR, '2026-12-27', days='Sun', note='Min Rs 5,000, max Rs 2,500')
add(53, 'BC Lifestyle Studio', '10% off bills over Rs 10,000', 'Health & Beauty', MC, '2026-12-31', '2026-12-25')
add(54, "Noeline's Wellness", '20% off', 'Health & Beauty', MC, '2027-01-15')
add(55, 'British Cosmetics, One Galle Face', '10% off bills over Rs 4,500', 'Health & Beauty', MC, '2026-12-31', '2026-12-25')
for i, m in [(56, 'Cool Planet'), (58, 'Havelock City Mall'), (59, 'Thilakawardhana'), (60, 'Fashion Bug')]:
    add(i, m, 'Spend Rs 10,000+ to enter a cash draw', 'Shopping', MC)
add(57, 'Alankara', '30% off', 'Jewellery', MC)
for m, o in [('Vijitha Yapa Bookshop', '10-15% off books & stationery'), ('Innovation Revamped', '15% off total bill'),
             ('Celcius Luxury Bedding', '20% off'), ('Stripes & Checks', '20% off, max Rs 5,000'), ('Amanté', '25% off'),
             ('Fusion (fashion)', '15% off bills above Rs 15,000'), ('Spring & Summer', '10% off total bill')]:
    add(61, m, o, 'Shopping', VI, '2027-01-31', days='Thu')
add(63, 'Shangri-La Colombo Health Club', '1 bonus month on annual membership', 'Health & Beauty', MC, note='+20% off Chi, The Spa')
add(64, 'Siddhalepa Clinics', 'Discount on treatments (15% debit)', 'Health & Beauty', CD, note='Min Rs 10,000')
add(65, 'Siddhalepa Ayurveda Hospital', '20% off room rate', 'Health & Beauty', CD)
add(66, 'Hospitals in Singapore, Thailand, Malaysia', 'Up to 50% off', 'Health & Beauty', VI, '2026-12-24')
add(68, 'Sampath Super (stationery)', '40% credit / 30% debit', 'Shopping', CD, '2027-01-03', note='12-13, 19-20, 26-27 Dec, 2-3 Jan. Max Rs 2,000')
add(76, 'Green EV charging', 'Bonus points on top-ups', 'Auto', CD)
add(77, 'Mobil experience centre', '20% credit / 15% debit', 'Auto', CD, note='24th to 11th of each month')
add(84, 'Pearl Bay and leisure partners', '20-25% off', 'Other', VI, '2027-01-31', days='Thu')
add(85, 'Mega Tile', '15% off + 0% up to 12 months', 'Electronics & Home', CD)
add(86, 'Lanka Tiles', '0% up to 36 months', 'Electronics & Home', CR)
add(87, 'MyTickets.lk', 'Instalments up to 6 months', 'Other', CR)
add(88, 'Ewis', 'Instalments up to 24 months', 'Electronics & Home', PR)
add(96, 'DHL', 'Discount on export documents & parcels', 'Other', CD)
add(100, 'Arpico (Q+ app)', '20% cashback on Wednesdays', 'Supermarket', CD, '2026-12-30', days='Wed', note='Selected outlets, min Rs 3,500')
add(101, 'Keells (Q+ app)', '10% cashback', 'Supermarket', CD, note='3+ scan & pay a week, max Rs 500')
add(102, 'Expressway tolls (Q+ app)', '25% cashback', 'Auto', CD, note='Max Rs 250 per payment')
add(104, 'Anagi cardholder offers', 'Up to 50% off, various merchants', 'Other', 'ComBank Anagi Credit & Debit Cards')
add(83, 'Any merchant over Rs 25,000', '0% instalments up to 12 months', 'Installments', CR, note='Call 1316 within 7 days')
for i, m, o in [(39, 'Online payments', '12-36'), (62, 'Jewellery purchases', '12-36'), (67, 'Hospital bills', '12-36'), (71, 'Education fees', '12-36'),
                (75, 'Travel & holidays', '12-36'), (94, 'Solar systems', '12-48')]:
    add(i, m, f'Convert to {o} month payment plan', 'Installments', CR)
add(95, 'Insurance premiums', '12 month payment plan', 'Installments', CR)
add(69, 'ACCA fees', '6 or 12 month payment plan', 'Installments', CR)
add(70, 'AICPA & CIMA fees', '6 or 12 month payment plan', 'Installments', CR)

json.dump(out, open('data_combank.json', 'w'), ensure_ascii=False)
print('combank', len(out))

for n,o,e in json.load(open('hotels.json')):
    deb='Debit' in o
    add(29, n, re.sub(r'^(Credit & Debit|Credit) - ','',o), 'Hotels', CD if deb else CR, e)
json.dump(out, open('data_combank.json', 'w'), ensure_ascii=False)
print('combank with hotels', len(out))
