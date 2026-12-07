#!/usr/bin/env python3
"""SEO checks on a built site dir (default /tmp/site). Static analysis only: titles, descriptions, canonical, hreflang, OG/Twitter,
h1/h2, breadcrumbs, JSON-LD validity, sitemap URLs vs files, robots. Exit 1 on any failure. Usage: seo_test.py [SITE_DIR] [SITE_URL]"""
import sys, os, re, json, glob, html, xml.etree.ElementTree as ET
from html.parser import HTMLParser
site = sys.argv[1] if len(sys.argv) > 1 else "/tmp/site"; url = (sys.argv[2] if len(sys.argv) > 2 else "https://yusufnews.github.io").rstrip("/")
fails = []; checks = 0
def ck(c, msg):
    global checks; checks += 1
    if not c: fails.append(msg)
class P(HTMLParser):
    def __init__(s): super().__init__(); s.h = {"h1": 0, "h2": 0}; s.ld = []; s._ld = False; s.buf = ""; s.imgs = []; s.nav = 0
    def handle_starttag(s, t, a):
        a = dict(a)
        if t in s.h: s.h[t] += 1
        if t == "script" and a.get("type") == "application/ld+json": s._ld = True; s.buf = ""
        if t == "img": s.imgs.append(a)
        if t == "nav" and a.get("aria-label") == "breadcrumb": s.nav += 1
    def handle_endtag(s, t):
        if t == "script" and s._ld: s._ld = False; s.ld.append(s.buf)
    def handle_data(s, d):
        if s._ld: s.buf += d
files = [f for f in glob.glob(site + "/**/index.html", recursive=True)]
seo = []; titles = {}; descs = {}
for f in files:
    h = open(f, encoding="utf-8").read()
    if "seo-intro" not in h: continue
    rel = os.path.relpath(f, site)[:-10]; seo.append(rel); p = P(); p.feed(h)
    t = html.unescape(re.search(r"<title>(.*?)</title>", h, re.S).group(1)); d = html.unescape(re.search(r'<meta name="description" content="(.*?)">', h).group(1))
    ck(0 < len(t) <= 60, f"{rel}: title length {len(t)}"); ck(0 < len(d) <= 155 and len(d) >= 60, f"{rel}: description length {len(d)}")
    titles.setdefault(t, []).append(rel); descs.setdefault(d, []).append(rel)
    can = re.findall(r'<link rel="canonical" href="(.*?)">', h); ck(len(can) == 1 and can[0] == url + "/" + rel, f"{rel}: canonical {can}")
    hl = dict(re.findall(r'<link rel="alternate" hreflang="(.*?)" href="(.*?)">', h)); ck(set(hl) == {"ar", "en", "x-default"}, f"{rel}: hreflang {set(hl)}")
    ck(hl.get("ar", "").startswith(url) and hl.get("en", "").startswith(url + "/en/"), f"{rel}: hreflang targets")
    for k in ("og:title", "og:description", "og:image", "og:url", "og:type"): ck(f'property="{k}"' in h, f"{rel}: missing {k}")
    ck(re.search(r'og:image" content="https://', h) is not None, f"{rel}: og:image not absolute")
    for k in ("twitter:card", "twitter:title", "twitter:description", "twitter:image"): ck(f'name="{k}"' in h, f"{rel}: missing {k}")
    ck(p.h["h1"] == 1, f"{rel}: h1 count {p.h['h1']}"); ck(p.h["h2"] >= 2, f"{rel}: h2 count {p.h['h2']}")
    isen = rel.startswith("en"); ck(('<html lang="en" dir="ltr">' in h) == isen, f"{rel}: html lang/dir")
    if rel not in ("", "en/"): ck(p.nav == 1, f"{rel}: breadcrumb nav {p.nav}")
    types = []
    for raw in p.ld:
        try: o = json.loads(raw)
        except Exception as e: ck(False, f"{rel}: JSON-LD invalid {e}"); continue
        types.append(o.get("@type")); ck(o.get("@context") == "https://schema.org", f"{rel}: ld context")
        if o.get("@type") == "Organization":
            ck(len(o["sameAs"]) == 7 and all(u.startswith("https://") for u in o["sameAs"]), f"{rel}: Organization sameAs {len(o['sameAs'])}")
            ck("telephone" not in o and "email" not in o, f"{rel}: contact leaked")
        if o.get("@type") == "ItemList" or "mainEntity" in o:
            il = o["mainEntity"]; ck(il["numberOfItems"] == len(il["itemListElement"]) > 0, f"{rel}: ItemList size")
        if o.get("@type") == "BreadcrumbList": ck([i["position"] for i in o["itemListElement"]] == list(range(1, len(o["itemListElement"]) + 1)), f"{rel}: breadcrumb positions")
        ck(o.get("@type") != "NewsArticle", f"{rel}: NewsArticle must not be emitted")
    if rel in ("", "en/"): ck({"WebSite", "Organization"} <= set(types), f"{rel}: home needs WebSite+Organization {types}")
    else: ck("BreadcrumbList" in types, f"{rel}: BreadcrumbList missing")
    ck(len(re.findall(r'href="(?:\.\./)*(?:en/)?(?:c|country)/[A-Za-z]+/"', h)) >= 5, f"{rel}: few internal links")
for t, r in titles.items(): ck(len(r) == 1, f"duplicate title {t!r}: {r}")
for d, r in descs.items(): ck(len(r) == 1, f"duplicate description {d[:40]!r}: {r}")
# sitemap
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}; root = ET.parse(site + "/sitemap.xml").getroot(); locs = [u.find("s:loc", ns).text for u in root.findall("s:url", ns)]
ck(len(locs) == len(set(locs)) == len(seo), f"sitemap urls {len(locs)} vs pages {len(seo)}")
for u in root.findall("s:url", ns):
    loc = u.find("s:loc", ns).text; ck(re.fullmatch(r"\d{4}-\d\d-\d\d", u.find("s:lastmod", ns).text or ""), f"lastmod {loc}")
    path = loc[len(url) + 1:]; ck(os.path.isfile(os.path.join(site, path, "index.html")), f"sitemap url without file: {loc}")
rb = open(site + "/robots.txt").read(); ck("Sitemap: " + url + "/sitemap.xml" in rb and "Allow: /" in rb, "robots.txt")
# images in the static pages: none without dimensions
for f in glob.glob(site + "/**/index.html", recursive=True):
    p = P(); p.feed(open(f, encoding="utf-8").read())
    for im in p.imgs:
        if "seo-intro" in open(f, encoding="utf-8").read() and im.get("src", "").startswith("http"): ck(False, f"{f}: remote img")
app = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "js", "app.js"), encoding="utf-8").read()
ck('width="640" height="360"' in app and "loading" in app, "card images need width/height + lazy")
print(f"SEO test: pages={len(seo)} checks={checks} failures={len(fails)}")
for x in fails[:40]: print("FAIL", x)
sys.exit(1 if fails else 0)
