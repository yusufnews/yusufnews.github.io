#!/usr/bin/env python3
"""Phase 2: merge probed candidates into config/sources.json with an explicit terms status. Idempotent."""
import json, sys
R = json.load(open("reports/probe.json")); C = {c[0]: c for c in json.load(open("config/candidates.json"))}
P = {r["id"]: r for r in R}
cfg = json.load(open("config/sources.json")); have = {s["id"] for s in cfg["sources"]}
# status: feed_published = publisher's own page offers this RSS feed publicly (enabled; headline+snippet+link only)
#         conditional   = explicit terms found with conditions we meet (non-commercial, link back, attribution, no ads)
#         terms_unclear = feed works but no reuse terms found/confirmed -> disabled
#         restricted    = terms limit use -> disabled
T = {
 "france24en": ("feed_published","https://www.france24.com/en/rss-feeds"), "france24ar": ("feed_published","https://www.france24.com/en/rss-feeds"),
 "skynews": ("feed_published","https://news.sky.com/info/rss"), "skysports": ("feed_published","https://news.sky.com/info/rss"),
 "cnn": ("conditional","https://www.cnn.com/help/rss.html"),
 "cnbc": ("feed_published","https://www.cnbc.com/rss-feeds/"), "wired": ("feed_published","https://www.wired.com/about/rss-feeds/"),
 "ars": ("feed_published","https://arstechnica.com/rss-feeds/"), "mittr": ("feed_published","https://www.technologyreview.com/rss/"),
 "nvidia": ("feed_published","https://www.nvidia.com/en-us/about-nvidia/rss/"), "nasa": ("feed_published","https://www.nasa.gov/rss-feeds/"),
 "fed": ("feed_published","https://www.federalreserve.gov/feeds/feeds.htm"), "ecb": ("feed_published","https://www.ecb.europa.eu/home/html/rss.en.html"),
 "un": ("feed_published","https://news.un.org/en/rss-feeds"), "unar": ("feed_published","https://news.un.org/en/rss-feeds"),
 "espn": ("feed_published","https://www.espn.co.uk/espn/news/story?page=rssinfo"), "science": ("feed_published","https://www.science.org/content/page/email-alerts-and-rss-feeds"),
 "techcrunch": ("conditional","https://techcrunch.com/rss-terms-of-use/"),
 "dwen": ("feed_published","https://corporate.dw.com/en/dw-world-content-for-your-website/a-669303"), "dwar": ("feed_published","https://corporate.dw.com/en/dw-world-content-for-your-website/a-669303"),
 "guardian": ("terms_unclear","https://help.theguardian.com/article/how-do-i-use-the-guardian-s-rss-feeds"),
 "egyptindependent": ("terms_unclear","https://www.egyptindependent.com/copyright/"),
 "ft": ("restricted","https://help.ft.com/legal-privacy/copyright-policy/"), "bloomberg": ("restricted","https://www.bloomberg.com/notices/tos/"),
}
added = []
for r in R:
    i = r["id"]
    if i in have: continue
    if r.get("result") != "ok":
        st = {"blocked":"blocked"}.get(r.get("result"), "no_feed")
        enabled, terms = False, None
    else:
        st, terms = T.get(i, ("terms_unclear", None)); enabled = st in ("feed_published", "conditional")
    c = C.get(i); host = r["url"].split("/")[2]
    cfg["sources"].append({"id": i, "name_ar": r["name"], "name_en": r["name"], "url": r["url"], "site": host, "country": r["country"], "lang": r["lang"],
        "type": "rss", "enabled": enabled, "status": st if not enabled else "enabled", "terms_status": st, **({"terms_url": terms} if terms else {}), "terms_reviewed": "2026-12-07", "display": "headline+snippet+link"})
    added.append((i, st, enabled))
json.dump(cfg, open("config/sources.json", "w"), ensure_ascii=False, indent=1)
for a in added: print(*a)
