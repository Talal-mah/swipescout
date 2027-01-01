# Refreshing SwipeScout

Run `python3 refresh.py` in this folder. It takes 20-30 minutes (some bank sites are slow) and rebuilds `../index.html`.

Automatic: HNB, Nations Trust (incl. regional pages), NDB, Bank of Ceylon, People's, DFCC, Seylan, Sampath.

## Commercial Bank and American Express (ask Claude)
Both block scripted downloads, so they need a real browser.

- American Express: on americanexpress.lk/en/offers/dining-offers, fetch each category page in `AMEX_CATS` (scripts/collect.py) and each offer page from inside the page, slowly, and save the same fields `amex()` returns to pipeline/data/data_amex.json. Open this folder in Claude Code and say
"refresh Commercial Bank and American Express following pipeline/REFRESH.md".

- Commercial Bank: open https://www.combank.lk/rewards-promotions in the browser, collect each offer's page link,
  validity and poster image URL into `data/combank_list.json` (rows of [path, validity, image path]).
  Read the posters (`scripts/ocr.swift`; view multi-merchant posters directly; `hotels.swift`/`hotels.py` for the hotel grid),
  update the entries in `scripts/combank.py`, and run it from `data/`. Image indexes in combank.py follow the list order.
- Then `python3 refresh.py --build`, and republish `index.html` to the same artifact link.
  Artifact: https://claude.ai/artifact/8Rye5seazup9wamSunw72u

## Updating the website
The project folder is a git repository served by GitHub Pages. After rebuilding, run `sh publish.sh` from that folder.

## Merchant logos
`data/merchant_logos.json` maps merchant names to files in `../logos/`. Add new ones only from the merchant's own site or Wikimedia Commons; a missing logo is better than a wrong one.
