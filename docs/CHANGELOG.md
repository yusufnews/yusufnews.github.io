# Changelog (local working tree, unpublished; HEAD 4f317fd is what is live)

## Master prompt 2 (local only)
- 28 enabled sources (10 original + 18 feed_published/conditional); terms recorded per source in config/sources.json. CNN, Science off (stale / date without time). RT Arabic, Arab News stay off.
- Per-source stats, groups.json (multi-source events), gzip handling.
- 15 categories + All (config/categories.json), 17 countries (config/countries.json), content types (breaking, analysis, interview, opinion, official, video), languages, periods incl. custom range, relevance sort (default newest), keyword search AR/EN.
- New filter engine js/filters.js, rewritten js/app.js, dashboard stats, filter chips panel, pagination.
- SEO: sitemap.xml, robots.txt, landing pages c/<id>/ and country/<id>/, JSON-LD.
- Mobile fixes: tap targets >= 32px, non-sticky header on small/short screens.
- Tests: see docs/TEST-REPORT.md. Source review: docs/SOURCES-REVIEW.md.
- Stable backup before changes: /downloads/yusufnews-backups/stable-pre-phase6-1425.tgz
