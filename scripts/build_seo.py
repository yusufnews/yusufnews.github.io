#!/usr/bin/env python3
"""Build-time SEO for the static site (stdlib only). Usage: build_seo.py SITE_DIR SITE_URL
Writes: sitemap.xml, robots.txt, one static landing page per category (c/<id>/) and country (country/<id>/) with its own
title, description, canonical and a <noscript> list of the newest headlines (headline + link to the original, with source name).
Every list comes from the real data files in SITE_DIR/data; nothing is typed in. The app itself still runs from the hash router."""
import json, os, re, sys, html, datetime as dt
site, url = sys.argv[1], sys.argv[2].rstrip("/")
D = lambda p: json.load(open(os.path.join(site, "data", p), encoding="utf-8"))
man, cats, ctr, srcs = D("manifest.json"), D("categories.json")["categories"], D("countries.json")["countries"], D("sources.json")["sources"]
arts = D("search/index.json")["articles"]; arts.sort(key=lambda a: a["published"], reverse=True)
base = open(os.path.join(site, "index.html"), encoding="utf-8").read()
last = man.get("generated", "")[:10]
E = html.escape
def page(kind, item, rel):
    ar, en = item["ar"], item["en"]
    sel = [a for a in arts if (a["category"] == item["id"] if kind == "c" else item["id"] in a["ctry"])][:20]
    if not sel: return 0     # no thin/empty landing pages
    if kind == "c": title, desc, hs = f"أخبار {ar} | {en} news | Yusuf News", f"آخر أخبار {ar} من مصادر عالمية وعربية مع روابط المصادر الأصلية. Latest {en} news from original sources.", f"#/?cat={item['id']}"
    else: title, desc, hs = f"أخبار {ar} | {en} news | Yusuf News", f"آخر الأخبار المتعلقة بـ {ar} من مصادر عالمية وعربية مع روابط المصادر الأصلية. Latest news about {en}.", f"#/?ctry={item['id']}"
    depth = "../../"
    h = base
    # asset paths are relative to the site root, so a page two levels down must point back up
    h = re.sub(r'((?:href|src)=")(?!https?:|#|/|data:|mailto:)', lambda m: m.group(1) + depth, h)
    h = h.replace("<head>", f'<head>\n<meta name="yn-root" content="{depth}">', 1)
    h = re.sub(r"<title>.*?</title>", f"<title>{E(title)}</title>", h, 1, flags=re.S)
    h = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{E(desc, quote=True)}">', h, 1)
    h = re.sub(r'<meta property="og:title" content=".*?">', f'<meta property="og:title" content="{E(title, quote=True)}">', h, 1)
    h = re.sub(r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{E(desc, quote=True)}">', h, 1)
    h = re.sub(r'<link rel="canonical" href=".*?">', f'<link rel="canonical" href="{url}/{rel}/">', h)
    h = re.sub(r'<meta property="og:url" content=".*?">', f'<meta property="og:url" content="{url}/{rel}/">', h)
    items = "".join(f'<li><a href="{E(a["url"], quote=True)}" rel="noopener nofollow">{E(a["title"])}</a> <small>({E((srcs.get(a["source"]) or {}).get("name_en", a["source"]))})</small></li>' for a in sel)
    ns = f'<noscript><main class="wrap"><h1>{E(title)}</h1><ul>{items}</ul><p><a href="{depth}">Yusuf News</a></p></main></noscript>'
    h = h.replace('<main class="wrap" id="app" tabindex="-1"></main>', f'<main class="wrap" id="app" tabindex="-1"></main>\n{ns}')
    h = h.replace("</head>", f'<script>if(!location.hash)history.replaceState(null,"",location.pathname+"{hs}")</script>\n</head>', 1)
    d = os.path.join(site, rel); os.makedirs(d, exist_ok=True); open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(h)
    return len(sel)
urls = [("", 1.0)]; n = {}
for c in cats:
    n["c/" + c["id"]] = page("c", c, "c/" + c["id"])
    if n["c/" + c["id"]]: urls.append(("c/%s/" % c["id"], 0.7))
for c in ctr:
    n["country/" + c["id"]] = page("country", c, "country/" + c["id"])
    if n["country/" + c["id"]]: urls.append(("country/%s/" % c["id"], 0.6))
open(os.path.join(site, "sitemap.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{url}/{u}</loc><lastmod>{last}</lastmod><priority>{p}</priority></url>\n" for u, p in urls) + "</urlset>\n")
open(os.path.join(site, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {url}/sitemap.xml\n")
# JSON-LD for the home page: WebSite + SearchAction (a site search that exists), from real config only
ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "Yusuf News", "url": url + "/", "inLanguage": ["ar", "en"],
      "potentialAction": {"@type": "SearchAction", "target": url + "/#/?q={search_term_string}", "query-input": "required name=search_term_string"}}
p = os.path.join(site, "index.html"); h = open(p, encoding="utf-8").read()
if "application/ld+json" not in h:
    h = h.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n</head>", 1)
    open(p, "w", encoding="utf-8").write(h)
print("seo pages:", len(n), "sitemap urls:", len(urls), "empty landing pages:", [k for k, v in n.items() if v == 0])
