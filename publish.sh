#!/bin/sh
# Send the latest build to GitHub; the website updates a minute or two later.
cd "$(dirname "$0")" || exit 1
cp pipeline/data/offers.json offers.json
old=$(mktemp) && git show HEAD:offers.json > "$old" || exit 1
python3 -I pipeline/scripts/check.py offers.json "$old" || { echo 'Not published.'; exit 1; }
git add -A
git diff --cached --quiet || git commit -q -m "Update offers $(date +%F)"
git push
