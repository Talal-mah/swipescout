#!/bin/sh
# Send the latest build to GitHub; the website updates a minute or two later.
cd "$(dirname "$0")" || exit 1
git add -A
git diff --cached --quiet || git commit -q -m "Update offers $(date +%F)"
git push
