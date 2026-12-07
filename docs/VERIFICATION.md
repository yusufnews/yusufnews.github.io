# Verification plan and status (as of v0.4.1-verify)

Legend: TESTED = actually run here. BLOCKED = needs GitHub or a device we do not have. Nothing BLOCKED is marked as passed.

| # | Item | Status | How / plan |
|---|------|--------|-----------|
| 1 | Review Actions workflow | TESTED (review) | Permissions narrowed per job. YAML parses. Action versions use major tags. |
| 2 | Run workflow in a test environment | PARTLY | scripts/tests/simulate_workflow.sh runs the same steps against a local bare git origin (10 checks pass). The real GitHub runner was NOT run. BLOCKED until a repo exists: run workflow_dispatch once and read the log. |
| 3 | GITHUB_TOKEN permissions, no PAT | TESTED (design) | ingest: contents write. deploy: pages write + id-token write. Default contents read. No PAT. Real enforcement can only be confirmed on GitHub. Pages source must be set to "GitHub Actions" by a repo admin in Settings. |
| 4 | Data branch update leaves main unchanged | TESTED locally | Simulation compares main ref before and after two runs. Same check to repeat on GitHub after the first run. |
| 5 | Scheduling | BLOCKED | Cron is best effort on GitHub: runs can be delayed or skipped at busy times, and scheduled workflows in a public repo are disabled after 60 days without repo activity. Plan: after approval observe 3 days of runs; the site shows a stale warning after 3 hours. |
| 6 | GitHub Pages | BLOCKED | Plan: deploy to a private test repo or the final repo only after approval, open the URL, check data, manifest, 404. |
| 7 | Safari / Firefox | PARTLY | Chrome: 13 UI checks pass. Firefox ESR headless: layout render only (screenshot taken before JS finished, so data not verified). Safari: not available here. JS parses as ES2019. |
| 8 | Real phone | BLOCKED | Needs a public URL and a phone. Checklist: RTL layout, ticker, save, share, stale warning, dark mode. |
| 9 | PWA install | PARTLY | Chrome CDP: manifest valid, no installability errors (scripts/tests/pwa_test.py). No service worker, so no offline mode (not claimed). Install on a real phone: BLOCKED. |
| 10 | WhatsApp link sharing | BLOCKED | Needs a public URL. OG image and canonical are made absolute at build time via SITE_URL. WhatsApp caches previews, so test with a fresh URL. |
