# Changelog
## 0.1.0-p2 (local, unpublished) 2026-12-07
- Brand: logo + favicon (SVG), color system, light/dark, AR RTL / EN LTR.
- Frontend: ticker (latest items, not "breaking"), hero, cards, country/category/source/language/sort filters, Arabic-normalized search, saved (localStorage), sources page, about, 404.
- Ingest: 9 of 11 candidate feeds OK. Failed: Youm7 (not valid XML), Arab News (HTTP error with bot UA, not bypassed).
- Fixed: Latin keyword substring misclassification ("said" matched "AI"); mobile overflow.
## Known gaps
No backend, no server-side sync, no accounts, no notifications, no SEO pre-render, no breaking-news criteria, no clustering, categories are keyword rules. Not tested: Safari, Firefox, real phone.
