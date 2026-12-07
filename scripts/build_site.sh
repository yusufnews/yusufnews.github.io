#!/usr/bin/env bash
# Assemble the deployable site into _site/ (code from main + data from the data branch, without .git).
set -euo pipefail
out=${1:-_site}; rm -rf "$out"; mkdir -p "$out"
cp -r index.html 404.html sw.js manifest.webmanifest favicon.ico css js assets "$out"/
rsync -a --exclude .git data/ "$out"/data/ 2>/dev/null || { mkdir -p "$out/data"; (cd data && tar cf - --exclude=.git .) | (cd "$out/data" && tar xf -); }
test -f "$out/data/manifest.json" || { echo "no data/manifest.json: refusing to build"; exit 3; }
# Absolute URLs for social previews/canonical need the final site URL (SITE_URL, no trailing slash).
SITE_URL="${SITE_URL-https://yusufnews.github.io}"
if [ -n "${SITE_URL:-}" ]; then
  sed -i "s#content=\"assets/og-image.jpg\"#content=\"${SITE_URL}/assets/og-image.jpg\"#g" "$out/index.html"
  sed -i "s#<link rel=\"manifest\"#<link rel=\"canonical\" href=\"${SITE_URL}/\"><meta property=\"og:url\" content=\"${SITE_URL}/\"><link rel=\"manifest\"#" "$out/index.html"
fi
du -sh "$out"
python3 scripts/build_seo.py "$out" "${SITE_URL:-https://yusufnews.github.io}"
