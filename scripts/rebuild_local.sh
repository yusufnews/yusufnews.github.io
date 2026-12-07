#!/usr/bin/env bash
# Local test build: code + /tmp/localdata (ingested data) -> /tmp/site, then SEO pages.
set -e; cd "$(dirname "$0")/.."
rm -rf /tmp/site && ./scripts/build_site.sh /tmp/site >/dev/null 2>&1 || true
rm -rf /tmp/site/data /tmp/site/c /tmp/site/country /tmp/site/en /tmp/site/sources /tmp/site/about /tmp/site/sitemap.xml
cp -r /tmp/localdata /tmp/site/data
# build_site.sh already injected the canonical/og for the root page; rebuild from pristine index.html
cp index.html /tmp/site/index.html
python3 scripts/build_seo.py /tmp/site https://yusufnews.github.io
