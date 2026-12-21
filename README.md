<div align="center">

<img src="docs/logo.png" alt="" width="110">

# SwipeScout

**Which of your cards gets you the discount? Find out before you pay.**

Credit and debit card offers in Sri Lanka, mostly restaurants, in one searchable place.

### [Open SwipeScout →](https://talal-mah.github.io/swipescout/)

</div>

---

## Why

Banks publish offers across many websites, often as poster images you have to open one by one. Working out whether *your* card gets a discount at a particular restaurant takes too long to bother with at the table. SwipeScout puts the offers in one list and answers that question in a few taps.

## Core goals

1. **Answer "which card do I use?" quickly.** Add your cards once and each offer names the one to use.
2. **Restaurants first**, with supermarkets, hotels, travel, shopping and more alongside.
3. **Usable by parents and older relatives.** Large tap targets, plain words, no account.
4. **Free to run.** A static site on GitHub Pages, no server.
5. **Private.** Saved cards never leave the device.

## Features

| | |
|---|---|
| 🔎 **Search** | Restaurant, shop, hotel or area |
| 🗂️ **Categories** | Dining, hotels, supermarkets, travel, fashion, health and more |
| 🎛️ **Filters** | Day-only deals, bank, card network, credit or debit |
| 💳 **My cards** | Optional; shows only what your cards can use |
| 🏷️ **Limits** | Card levels, particular dates and weekdays are labelled |
| 🌙 **Dark mode** | Follows your device, or switch by hand |
| 📱 **Phone first** | Works on phones, foldables and desktop |

## Requirements

**To use it:** a modern web browser. Add it to your home screen from the browser's share menu for an app-like icon.

**Product requirements**

- Customer view only; no admin screens or sign-in.
- Real offers from banks' public pages, never sample data.
- Each offer links to its source.
- Expired offers are hidden.
- Readable contrast in light and dark, with WCAG as the guide.
- No cookies; visits and devices are counted anonymously (Umami).

**To rebuild it:** Python 3 and curl. No packages to install.

```bash
python3 pipeline/refresh.py
```

## How it works

```mermaid
flowchart LR
  A[Banks' public offer pages] --> B[Collectors]
  B --> C[Clean-up: dates, days, card types]
  C --> D[One self-contained index.html]
  D --> E[GitHub Pages]
```

Some banks block automated fetching and are read by hand in a browser. See [pipeline/REFRESH.md](pipeline/REFRESH.md) for the refresh steps and [CHANGELOG.md](CHANGELOG.md) for release notes.

## Good to know

> [!IMPORTANT]
> Offers are collected automatically and can change or contain reading errors. **Check the bank's page and ask the merchant before you pay.**

This is a personal proof of concept, not affiliated with any bank, card company or merchant. Names and logos belong to their owners and are shown only to identify them. To have something corrected or removed, open an issue.

<div align="center">
<br>
<img src="docs/phone.jpg" alt="SwipeScout on a phone" width="300">
</div>
