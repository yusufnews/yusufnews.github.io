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
