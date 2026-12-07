#!/usr/bin/env bash
# Assemble the deployable site into _site/ (code from main + data from the data branch, without .git).
set -euo pipefail
out=${1:-_site}; rm -rf "$out"; mkdir -p "$out"
cp -r index.html 404.html manifest.webmanifest favicon.ico css js assets "$out"/
rsync -a --exclude .git data/ "$out"/data/ 2>/dev/null || { mkdir -p "$out/data"; (cd data && tar cf - --exclude=.git .) | (cd "$out/data" && tar xf -); }
test -f "$out/data/manifest.json" || { echo "no data/manifest.json: refusing to build"; exit 3; }
du -sh "$out"
