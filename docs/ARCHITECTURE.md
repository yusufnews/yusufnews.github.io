# Architecture (proposed, approved parts only: local build)
Frontend: static HTML/CSS/JS (RTL/LTR, light/dark), reads data/articles.json. Target static host: GitHub Pages (static only; Terms disallow primarily commercial/SaaS use).
Ingestion: scripts/ingest.py (stdlib) fetches verified RSS, normalizes URLs, dedupes by URL, rule-based category by keywords, source-based country. Planned scheduler: GitHub Actions cron against a free Postgres (Neon). Backend/API, auth, admin: Phase 3+, need approval for accounts.
Pending decisions with Yusuf: v2 beside v1, backend host, accounts, RT Arabic.

## Data layout after master prompt 2 (local, unpublished)
- config/: sources.json (29 enabled incl. France 24 FR, terms fields), categories.json (15 + All), countries.json (17, keywords + source_map), settings.json.
- scripts/yn.py: normalization, classify, detect_countries, content_signals, enrich. scripts/ingest.py applies enrich to every stored article each run.
- Generated data: latest.json, feeds/category-*, feeds/country-*, days/*, search/index.json (30 days: id, title, url, source, published, lang, category, ctry, ct, summary<=140, group, image), groups.json, stats.json, status.json (per-source stats, size estimate), sources.json.
- Client: js/filters.js (pure engine, tested in Node and in browser), js/app.js (UI, hash routes, ?cat= ?ctry= etc.), css/style.css. All filtering runs client-side on search/index.json (about 220 KB gzipped).
- SEO: scripts/build_seo.py writes sitemap.xml, robots.txt, c/<id>/ and country/<id>/ landing pages, JSON-LD.
- No backend, no database, no accounts. Deployment unchanged and not performed.
