#!/bin/sh
# بوابة الفحص اللايف على المواقع الأربعة. كل سطر موقع واحد.
#
#   sh tools/run-all.sh          # تقرير في الشاشة
#   sh tools/run-all.sh --json   # نفس التقرير + ملف JSON لكل موقع في /tmp
set -u
cd "$(git rev-parse --show-toplevel)" || exit 1

json() { [ "${1:-}" = "--json" ]; }

if json "${1:-}"; then
  node tools/live-gate.mjs --site https://arabiccontracts.com --pages tools/gate-pages-store.txt --schema org --json /tmp/gate-store.json
  node tools/live-gate.mjs --site https://arabiccontracts.com/en --sitemap --limit 60 --schema org --json /tmp/gate-en.json
  node tools/live-gate.mjs --site https://articles.arabiccontracts.com --sitemap --links 2 --concurrency 4 --json /tmp/gate-articles.json
  node tools/live-gate.mjs --site https://pageshelf-1jd.pages.dev --sitemap --links 3 --json /tmp/gate-pagesdev.json
  node tools/live-gate.mjs --site https://pageshelfprintables.blogspot.com --sitemap --links 3 --concurrency 4 --json /tmp/gate-printables.json
else
  node tools/live-gate.mjs --site https://arabiccontracts.com --pages tools/gate-pages-store.txt --schema org
  node tools/live-gate.mjs --site https://arabiccontracts.com/en --sitemap --limit 60 --schema org
  node tools/live-gate.mjs --site https://articles.arabiccontracts.com --sitemap --links 2 --concurrency 4
  node tools/live-gate.mjs --site https://pageshelf-1jd.pages.dev --sitemap --links 3
  node tools/live-gate.mjs --site https://pageshelfprintables.blogspot.com --sitemap --links 3 --concurrency 4
fi
