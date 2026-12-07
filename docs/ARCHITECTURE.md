# Architecture (proposed, approved parts only: local build)
Frontend: static HTML/CSS/JS (RTL/LTR, light/dark), reads data/articles.json. Target static host: GitHub Pages (static only; Terms disallow primarily commercial/SaaS use).
Ingestion: scripts/ingest.py (stdlib) fetches verified RSS, normalizes URLs, dedupes by URL, rule-based category by keywords, source-based country. Planned scheduler: GitHub Actions cron against a free Postgres (Neon). Backend/API, auth, admin: Phase 3+, need approval for accounts.
Pending decisions with Yusuf: v2 beside v1, backend host, accounts, RT Arabic.
