# SEO audit (local build, 2026-12-07). Not published.
No ranking, traffic or indexing claims are made. Search engines were not consulted; Search Console is not set up.

## What changed
- `scripts/build_seo.py` rewritten. 34 static pages x 2 languages = 68: home, 15 categories, 15 non-empty countries (BH skipped: no articles), sources, about. Arabic at `/`, English at `/en/`.
- Each page: unique `<title>` (<=60, main keyword first), unique meta description (<=155), canonical, hreflang ar/en/x-default, Open Graph and Twitter Card with the absolute 1200x630 image.
- One h1 + h2 sections, visible breadcrumbs (also rendered by the app), links to all categories/countries/sources/about, short text blurb per page. The headline list is real data.
- JSON-LD: WebSite (+SearchAction) and Organization (logo, 7 social `sameAs`, no phone/email) on home; BreadcrumbList + CollectionPage/ItemList (original headline URLs) on landing pages; Organization on About.
- `sitemap.xml`: 68 URLs with `lastmod` (= data generation date) and xhtml hreflang alternates. `robots.txt`: Allow + sitemap.
- App: `?lang` via `<meta yn-lang>` so /en/ opens in English; h1 on every view; hero image eager + `fetchpriority=high`, other card images lazy; all card images have width/height; `#app` has a min-height; language button has a descriptive aria-label.
- Keyword research: `docs/SEO-KEYWORDS.md` (Google autocomplete, free, no volumes).

## Not done, on purpose
- **NewsArticle**: not emitted. We do not host articles; marking third-party articles as ours would be false.
- **French (fr) hreflang**: not emitted. The interface exists only in Arabic and English; a fr tag would point to a page that is not French. Needs a French UI (not built).
- Static block (text, links, headlines) sits below `<main>` for crawlers/no-JS and is removed by the app after the first render, so users see the live app only.
- Logo file untouched (it is unaltered by decision), although Lighthouse says it could be smaller.

## Tested (all local, Chrome headless)
| Test | Result |
|---|---|
| `seo_test.py` (titles, descriptions, uniqueness, canonical, hreflang, OG/Twitter, h1/h2, breadcrumbs, JSON-LD parse, sitemap vs files, robots) | 2111 checks, 0 failures |
| Unit `test_yn.py` | 20 OK |
| `filters_test.js` | 56/56 |
| UI desktop `ui_test.py` | 60/60 |
| Mobile emulation `mobile_test.py` (0,1,2 / 3,4,5 / 6,7) | 23/23, 23/23, 18/18 |
| `images_test.py` | 21/21 |
| PWA `pwa_test.py`, `pwa_sw_test.py` | PASS, 5/5 |
| `perf_test.py` | 13/13 (mid Android first cards 1.27 s, slow 3G 3.59 s) |
One test was updated: mobile "native lazy" now allows the single hero image to be eager.

## Lighthouse 13.7.0 (mobile emulation, simulated slow 4G, local server WITHOUT gzip), reports in `reports/lighthouse/`
| Page | Perf before -> after | CLS before -> after | LCP after | A11y / Best practices / SEO after |
|---|---|---|---|---|
| Home | 0.52 -> 0.73 | 0.854 -> 0.089 | 7.5 s (7.0 before) | 1 / 1 / 1 |
| /c/economy/ | 0.76 -> 0.75 | 0.79 -> 0.084 | 6.7 s (0.8 s before, when the page was an empty shell) | 1 / 0.96 / 1 |
| /en/ | (new page) | | 7.6 s | 1 / 0.96 / 1 |
Real gain: layout shift fixed. LCP is still slow in this lab setup: the app waits for the 816 KB uncompressed search index on filtered views (GitHub Pages serves gzip; not measured live). Remaining flags: image-aspect-ratio and a DevTools "issues" entry on /c/economy/ and /en/ (not investigated).

## Not tested
Live site (nothing is deployed), Search Console / Rich Results validator / Google's own parser, social-card previews on real platforms, Safari, a real phone, hreflang as read by a search engine, any ranking effect.
