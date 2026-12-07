# Changelog
## 0.1.0-p2 (local, unpublished) 2026-12-07
- Brand: logo + favicon (SVG), color system, light/dark, AR RTL / EN LTR.
- Frontend: ticker (latest items, not "breaking"), hero, cards, country/category/source/language/sort filters, Arabic-normalized search, saved (localStorage), sources page, about, 404.
- Ingest: 9 of 11 candidate feeds OK. Failed: Youm7 (not valid XML), Arab News (HTTP error with bot UA, not bypassed).
- Fixed: Latin keyword substring misclassification ("said" matched "AI"); mobile overflow.
## Known gaps
No backend, no server-side sync, no accounts, no notifications, no SEO pre-render, no breaking-news criteria, no clustering, categories are keyword rules. Not tested: Safari, Firefox, real phone.
## 0.2.0-p4a (local, unpublished) 2026-12-07
- Ingest: 3 tries with backoff (no retry on 401/403/404/410), robots.txt check, tolerant of trailing junk after </rss> (Asharq Al-Awsat), sync log data/sync-log.jsonl, status with timing/error per source, docs/SOURCES.md.
- Dedupe: cross-source title similarity (Arabic-normalized token overlap >= 0.6, same language, within 48h) adds a "group" id. Preliminary; frontend does not show groups yet.
## 0.2.1-p4b (local, unpublished) 2026-12-07
- Youm7 fixed: feed uses Arabic non-RFC dates; parser added (assumes Africa/Cairo local time, cross-checked against fetch time). 20 items.
- UI: "Also covered by" list on cards that belong to a story group.
- docs/schema.sql: 16-table Postgres draft. NOT executed (no Postgres server available in sandbox), syntax unverified.
## 0.3.0-brand (local, unpublished) 2026-12-07
- Yusuf's own logo adopted (original kept untouched at assets/brand/yusuf-news-logo-original.jpg). Derived, unaltered crops/resizes: header band, square mark (page+play icon) for favicon/PWA icons, maskable 512, OG image 1200x630. Old SVG logo removed. Palette changed to navy #0a2a66 + red #d60b0b. Added manifest.webmanifest, OG/Twitter meta (relative URLs: must become absolute at deploy), apple-touch-icon.
- Known: 512px icon is upscaled from ~206px source crop (soft). Header tagline now only inside the logo image.
## 0.4.0-pipeline (local, unpublished) 2026-12-07
- Architecture changed per Yusuf: GitHub only (Pages + Actions + JSON). No backend, DB, accounts or sync: not built, not faked. Saved articles are stored in the browser only.
- config/: sources.json (RT Arabic and Arab News disabled with reasons), categories.json, settings.json.
- scripts/yn.py + ingest.py: staging, per-item validation, merge without deletion, retention 90 days, gate (>=50% sources OK, no existing article lost), SHA-256 manifest, verify before and after atomic swap, per-source status. Argaam dates reinterpreted as Riyadh time (feed labels local time as GMT; items showed 2-3h in the future).
- Data layout: manifest, sources, categories, countries, settings, status, latest (120), feeds/category-*, feeds/country-*, days/YYYY-MM-DD, search/recent (7 days).
- Frontend loads shards on demand, archive picker by day, stale-data warning (>3h), source status page.
- Workflows (.github/workflows/ingest.yml, ci.yml) written and YAML-parsed only. Never run on GitHub.
- Tests: scripts/tests/test_yn.py (14 unit/pipeline tests), scripts/tests/ui_test.py (13 UI interaction checks via Chrome DevTools).

## v0.4.1-verify (local only)
- Disabled sources keep their old articles and their last status (test added, 15 tests pass).
- ingest.yml: per-job permissions, SITE_URL env for absolute OG/canonical URLs.
- build_site.sh: SITE_URL substitution. 404.html works under a sub path.
- New: simulate_workflow.sh (local bare origin), pwa_test.py, docs/VERIFICATION.md.
- Icon redraw proposed in assets/icon-src/, NOT adopted pending approval.
