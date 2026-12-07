# Yusuf News user guide

## What the site is
A news aggregator. It shows headline, a short snippet (max 140 characters) and a link to the original publisher, with the source name. It does not copy full articles. Data is refreshed by a scheduled job (GitHub Actions) on the published version; the page warns when the data is older than 3 hours.

## Finding news
- Search box (top): searches titles and snippets in Arabic and English; spelling variants (hamza, taa marbuta, yaa) are matched. Separate words with a comma to search several terms.
- Category bar (top): 15 categories plus "All".
- Country selector (top): 17 choices (EG SA AE KW QA BH OM JO LB IQ PS MA DZ TN SD, Other, International).
- Filters panel: categories, countries, sources (multi-select), content type (breaking, analysis, interview, opinion, official), language (Arabic, English, French, other), period (1h to 30 days or a custom from/to date), with images, video, official sources only, hide duplicates (on by default), sort (newest first by default, oldest, relevance). Every change applies at once; the address bar keeps your filters, so you can bookmark or share a filtered view. "Clear all" resets.
- Dashboard: totals, active sources, last 24h, categories and countries covered, time of last successful update. "Also covered by" shows other sources reporting the same event.
- Save an article with the bookmark button (kept in your browser only). Dark mode and Arabic/English switch are at the top.

## Honest limits
- Category and country are assigned automatically from keywords and feed hints. Expect mistakes (see docs/CLASSIFICATION-ACCURACY.md). Many headlines without keywords stay in "misc".
- Content type appears only when the feed, URL or title carries a marker; "regular" means no marker found.
- French news comes from one source (France 24 FR).
- There is no "most popular" sort: no reliable popularity data exists.
- Some publishers block automated readers or forbid aggregation; they are left off (see Sources page).

## For the owner
- Config: config/sources.json (add or disable a source; terms fields), categories.json, countries.json, settings.json.
- Run locally: python3 scripts/ingest.py --data-dir DIR, then scripts/build_site.sh OUT, then python3 scripts/build_seo.py OUT URL; serve OUT with any static server (python3 -m http.server).
- Tests: docs/TEST-REPORT.md and scripts/tests/.
- Publishing, tokens and the scheduled job need your explicit approval; nothing is published by these steps.
