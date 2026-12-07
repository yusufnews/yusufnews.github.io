#!/usr/bin/env python3
"""Build-time SEO for the static site (stdlib only). Usage: build_seo.py SITE_DIR SITE_URL
Writes static landing pages in Arabic (root) and English (/en/): home, c/<id>/, country/<id>/, sources/, about/ -
each with a unique <title> and meta description, canonical, hreflang (ar/en/x-default), Open Graph, Twitter Card, one h1,
h2 sections, visible breadcrumbs, internal links and JSON-LD (WebSite, Organization, BreadcrumbList, CollectionPage+ItemList).
Headline lists come only from the real data files in SITE_DIR/data. NewsArticle is NOT emitted: we do not host articles.
The static block sits inside <main id="app">; the client app replaces it when it renders. sitemap.xml + robots.txt are rewritten."""
import json, os, re, sys, html, datetime as dt
site, url = sys.argv[1], sys.argv[2].rstrip("/")
J = lambda p: json.load(open(os.path.join(site, p), encoding="utf-8"))
man, cats, ctr, srcs = J("data/manifest.json"), J("data/categories.json")["categories"], J("data/countries.json")["countries"], J("data/sources.json")["sources"]
arts = J("data/search/index.json")["articles"]; arts.sort(key=lambda a: a["published"], reverse=True)
base = open(os.path.join(site, "index.html"), encoding="utf-8").read()
if "seo-intro" in base: sys.exit("index.html already processed: rebuild the site from scratch first")
last = man.get("generated", "")[:10] or dt.date.today().isoformat()
E = lambda s: html.escape(s, quote=True)
NSRC = sum(1 for s in srcs.values() if s.get("enabled"))
SOC = re.findall(r'"url":\s*"(https://[^"]+)"', open(os.path.join(site, "js", "social.js"), encoding="utf-8").read())
LOGO = url + "/assets/brand/mark-square.png"; OG = url + "/assets/og-image.jpg"
# category: (ar noun, en noun)
CAT = {"politics": ("السياسة", "Politics"), "economy": ("الاقتصاد", "Economy"), "business": ("الأعمال والشركات", "Business"), "tech": ("التقنية", "Tech"),
       "ai": ("الذكاء الاصطناعي", "AI"), "sports": ("الرياضة", "Sports"), "health": ("الصحة", "Health"), "education": ("التعليم", "Education"),
       "science": ("العلوم", "Science"), "weather": ("الطقس", "Weather"), "energy": ("الطاقة", "Energy"), "security": ("الأمن", "Security"),
       "accidents": ("الحوادث", "Accidents"), "culture": ("الثقافة والفنون", "Culture & Arts"), "misc": ("المنوعات", "Miscellaneous")}
EXTRA = {"EG": ("تشمل أخبار مصر اليوم من الاقتصاد والرياضة والحوادث والطقس.", "Covers Egypt news today across economy, sport, weather and more."),
         "SA": ("تشمل أخبار السعودية والرياض والاقتصاد والرياضة.", "Covers Saudi Arabia news, including Riyadh, the economy and sport.")}
def nm(kind, item, L):
    if kind == "c": return CAT.get(item["id"], (item["ar"], item["en"]))[0 if L == "ar" else 1]
    return item["ar"] if L == "ar" else item["en"]
def kw(kind, item, L):   # main keyword phrase, first in the title and in the h1
    n = nm(kind, item, L)
    if L == "ar": return n if n.startswith("أخبار") else "أخبار " + n
    if item["id"] == "OTHER": return "News from Other Countries"
    return n if n.lower().endswith("news") else n + " News"
def blurb(kind, item, L, n_src):
    k = kw(kind, item, L)
    if L == "ar":
        s = f"{k}: تجمع Yusuf News أحدث العناوين من {n_src} مصدرًا مصريًا وسعوديًا وعالميًا، وتعرض العنوان ومقتطفًا قصيرًا مع رابط المصدر الأصلي."
        if kind == "country" and item["id"] in EXTRA: s += " " + EXTRA[item["id"]][0]
        return s
    s = f"{k}: Yusuf News gathers the latest headlines from {n_src} Egyptian, Saudi and international sources, with a short snippet and a link to the original publisher."
    if kind == "country" and item["id"] in EXTRA: s += " " + EXTRA[item["id"]][1]
    return s
def cut(s, n):
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0].rstrip(" ,.:;،") + "…"
W = {"ar": dict(home="الرئيسية", brand="Yusuf News", latest="آخر العناوين", bycat="تصفح حسب التصنيف", byctry="تصفح حسب الدولة", more="صفحات أخرى", src="المصادر", about="عن الموقع", dir="rtl", loc="ar_AR", pre=""),
     "en": dict(home="Home", brand="Yusuf News", latest="Latest headlines", bycat="Browse by category", byctry="Browse by country", more="More", src="Sources", about="About", dir="ltr", loc="en_US", pre="en/")}
ABOUT = {"ar": "منصة لتجميع الأخبار من مصادر مفتوحة (RSS) مع الإسناد الكامل. نعرض العنوان وملخصًا قصيرًا ورابط المصدر فقط. تصنيف الأقسام واكتشاف الدولة آليان بالكلمات المفتاحية وقد يخطئان. تُحدَّث البيانات دوريًا عبر GitHub Actions وقد يتأخر التحديث أحيانًا.",
         "en": "A news aggregator built on open sources (RSS) with full attribution. We show the headline, a short snippet and the link to the source only. Category and country are assigned automatically from keywords and can be wrong. Data is refreshed periodically by GitHub Actions and updates can be delayed."}
sel_c = lambda cid: [a for a in arts if a["category"] == cid]
sel_k = lambda kid: [a for a in arts if kid in a["ctry"]]
pages = []   # dicts: rel, kind, item, items
pages.append(dict(rel="", kind="home", item=None, items=arts[:20]))
for c in cats:
    s = sel_c(c["id"])
    if s: pages.append(dict(rel=f"c/{c['id']}/", kind="c", item=c, items=s[:20], n=len({a['source'] for a in s})))
for c in ctr:
    s = sel_k(c["id"])
    if s: pages.append(dict(rel=f"country/{c['id']}/", kind="country", item=c, items=s[:20], n=len({a['source'] for a in s})))
pages.append(dict(rel="sources/", kind="sources", item=None, items=[])); pages.append(dict(rel="about/", kind="about", item=None, items=[]))
have = {p["rel"] for p in pages}
def meta(p, L):
    k, it = p["kind"], p["item"]; w = W[L]
    if k == "home":
        t = "آخر الأخبار: مصر والسعودية والعالم | Yusuf News" if L == "ar" else "Latest News: Egypt, Saudi Arabia & World | Yusuf News"
        d = f"آخر الأخبار من مصر والسعودية والعالم في مكان واحد: عناوين من {NSRC} مصدرًا مع روابط المصادر الأصلية وتصنيفات وفلاتر." if L == "ar" else f"Latest news from Egypt, Saudi Arabia and the world in one place: headlines from {NSRC} sources with links to the original publishers, plus filters."
        h1, intro = ("آخر الأخبار من مصر والسعودية والعالم" if L == "ar" else "Latest news from Egypt, Saudi Arabia and the world"), (
            f"Yusuf News يجمع عناوين الأخبار من {NSRC} مصدرًا عربيًا وعالميًا، ويصنفها حسب الموضوع والدولة. نعرض العنوان ومقتطفًا قصيرًا ورابط الناشر الأصلي فقط." if L == "ar" else
            f"Yusuf News collects headlines from {NSRC} Arabic and international sources and sorts them by topic and country. We show the headline, a short snippet and the original publisher's link only.")
    elif k in ("c", "country"):
        key = kw(k, it, L); t = f"{key}: {w['latest']} | Yusuf News"
        d = (f"{key}: آخر العناوين من {p['n']} مصدرًا مع مقتطفات قصيرة وروابط الناشرين الأصليين." if L == "ar" else f"{key}: latest headlines from {p['n']} sources, with short snippets and links to the original publishers.")
        d += (" صفّ حسب " + ("التصنيف" if k == "country" else "الدولة") + " والفترة.") if L == "ar" else (" Filter by " + ("category" if k == "country" else "country") + " and date.")
        if k == "country" and it["id"] in EXTRA and len(d) + 1 + len(EXTRA[it["id"]][0 if L == "ar" else 1]) <= 155: d += " " + EXTRA[it["id"]][0 if L == "ar" else 1]
        h1 = key; intro = blurb(k, it, L, p["n"])
    elif k == "sources":
        t = "مصادر الأخبار | Yusuf News" if L == "ar" else "News Sources | Yusuf News"
        d = f"مصادر الأخبار في Yusuf News: قائمة بـ {NSRC} مصدرًا مفعّلًا مع روابط مواقعها، والعناوين تفتح عند الناشر الأصلي." if L == "ar" else f"News sources used by Yusuf News: {NSRC} enabled outlets with links to their sites. Every headline opens at the original publisher."
        h1 = "مصادر الأخبار" if L == "ar" else "News sources"; intro = d
    else:
        t = "عن Yusuf News | منصة تجميع الأخبار" if L == "ar" else "About Yusuf News | News Aggregator"
        d = "عن Yusuf News: منصة تجمع عناوين الأخبار من مصادر مفتوحة مع الإسناد الكامل، بعرض العنوان والرابط فقط، وتنبيه عند تقادم البيانات." if L == "ar" else "About Yusuf News: a news aggregator using open sources with full attribution. It shows headlines and links only, and warns when data is stale."
        h1 = "عن Yusuf News" if L == "ar" else "About Yusuf News"; intro = ABOUT[L]
    assert len(t) <= 60 and len(d) <= 155, (t, len(t), len(d))
    return t, d, h1, intro
def href(rel, L): return url + "/" + W[L]["pre"] + rel
def build(p, L):
    k, w = p["kind"], W[L]; rel = p["rel"]
    t, d, h1, intro = meta(p, L)
    depth = "../" * (rel.count("/") + (1 if L == "en" else 0))
    h = base
    if depth: h = re.sub(r'((?:href|src)=")(?!https?:|#|/|data:|mailto:)', lambda m: m.group(1) + depth, h)
    for pat in (r"<title>.*?</title>", r'<meta name="description"[^>]*>', r'<meta property="og:[^>]*>', r'<meta name="twitter:[^>]*>', r'<link rel="canonical"[^>]*>'):
        h = re.sub(pat, "", h, flags=re.S)
    if L == "en": h = h.replace('<html lang="ar" dir="rtl">', '<html lang="en" dir="ltr">')
    canon = href(rel, L)
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{href(rel, l)}">' for l in ("ar", "en")) + f'<link rel="alternate" hreflang="x-default" href="{href(rel, "ar")}">'
    og = (f'<title>{E(t)}</title><meta name="description" content="{E(d)}"><link rel="canonical" href="{canon}">{alts}'
          f'<meta property="og:type" content="website"><meta property="og:site_name" content="Yusuf News"><meta property="og:locale" content="{w["loc"]}">'
          f'<meta property="og:title" content="{E(t)}"><meta property="og:description" content="{E(d)}"><meta property="og:url" content="{canon}">'
          f'<meta property="og:image" content="{OG}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Yusuf News">'
          f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(t)}"><meta name="twitter:description" content="{E(d)}"><meta name="twitter:image" content="{OG}">'
          f'<meta name="yn-lang" content="{L}">' + (f'<meta name="yn-root" content="{depth}">' if depth else ""))
    # breadcrumbs
    hl = href("", L); crumbs = [(w["home"], hl)] + ([(h1, canon)] if k != "home" else [])
    bc = "" if k == "home" else f'<nav class="crumbs" aria-label="breadcrumb"><ol><li><a href="{depth or "./"}">{E(w["home"])}</a></li><li aria-current="page">{E(h1)}</li></ol></nav>'
    ld = []
    org = {"@type": "Organization", "@id": url + "/#org", "name": "Yusuf News", "url": url + "/", "logo": {"@type": "ImageObject", "url": LOGO, "width": 206, "height": 206}, "sameAs": SOC}
    if k == "home":
        ld += [{"@type": "WebSite", "@id": url + "/#site", "name": "Yusuf News", "url": url + "/", "inLanguage": ["ar", "en"], "publisher": {"@id": url + "/#org"},
                "potentialAction": {"@type": "SearchAction", "target": url + "/#/?q={search_term_string}", "query-input": "required name=search_term_string"}}, org]
    else:
        ld.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
        if k == "about": ld.append(org)
    if p["items"]:
        ld.append({"@type": "CollectionPage" if k != "home" else "WebPage", "name": h1, "url": canon, "inLanguage": L, "isPartOf": {"@id": url + "/#site"},
                   "mainEntity": {"@type": "ItemList", "numberOfItems": len(p["items"]), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": a["url"], "name": a["title"]} for i, a in enumerate(p["items"])]}})
    body = f'<div class="seo-intro">{bc}<h1>{E(h1)}</h1><p>{E(intro)}</p>'
    if p["items"]:
        li = "".join(f'<li><a href="{E(a["url"])}" rel="noopener nofollow" target="_blank">{E(a["title"])}</a> <small>({E((srcs.get(a["source"]) or {}).get("name_ar" if L == "ar" else "name_en", a["source"]))})</small></li>' for a in p["items"])
        body += f'<h2>{w["latest"]}</h2><ul>{li}</ul>'
    if k == "sources":
        li = "".join(f'<li><a href="https://{E(s["site"])}" rel="noopener nofollow" target="_blank">{E(s["name_ar"] if L == "ar" else s["name_en"])}</a> <small>({E(s["site"])})</small></li>' for s in sorted(srcs.values(), key=lambda s: s["name_en"].lower()) if s.get("enabled"))
        body += f'<h2>{"المصادر المفعّلة" if L == "ar" else "Enabled sources"}</h2><ul>{li}</ul>'
    if k == "about":
        body += f'<h2>{"تابع يوسف" if L == "ar" else "Follow"}</h2><p><a href="https://linktr.ee/yusufezzat" rel="noopener" target="_blank">linktr.ee/yusufezzat</a></p>'
    lk = lambda rel2, name: f'<li><a href="{depth}{w["pre"]}{rel2}">{E(name)}</a></li>'
    cl = "".join(lk(f"c/{c['id']}/", kw("c", c, L)) for c in cats if f"c/{c['id']}/" in have and not (k == "c" and p["item"]["id"] == c["id"]))
    kl = "".join(lk(f"country/{c['id']}/", kw("country", c, L)) for c in ctr if f"country/{c['id']}/" in have and not (k == "country" and p["item"]["id"] == c["id"]))
    body += f'<h2>{w["bycat"]}</h2><ul class="lk">{cl}</ul><h2>{w["byctry"]}</h2><ul class="lk">{kl}</ul>'
    body += f'<h2>{w["more"]}</h2><ul class="lk">{lk("", w["home"]) if k != "home" else ""}{lk("sources/", w["src"]) if k != "sources" else ""}{lk("about/", w["about"]) if k != "about" else ""}<li><a href="{depth}{"en/" if L == "ar" else ""}{rel}" hreflang="{"en" if L == "ar" else "ar"}">{"English" if L == "ar" else "العربية"}</a></li></ul></div>'
    h = h.replace("</head>", og + ("".join(f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", **x}, ensure_ascii=False)}</script>' for x in ld)) + "\n</head>", 1)
    hs = {"home": "", "c": f"#/?cat={p['item']['id']}" if k == "c" else "", "country": f"#/?ctry={p['item']['id']}" if k == "country" else "", "sources": "#/sources", "about": "#/about"}[k]
    if hs: h = h.replace("</head>", f'<script>if(!location.hash)history.replaceState(null,"",location.pathname+"{hs}")</script>\n</head>', 1)
    # static block lives AFTER <main> (below the 100vh min-height of #app) so the client render never shifts it into view;
    # the app removes it after its first successful render (it shows the same headlines, live).
    h = h.replace('<main class="wrap" id="app" tabindex="-1"></main>', f'<main class="wrap" id="app" tabindex="-1"></main>\n<section class="wrap" id="seo-static">{body}</section><noscript><style>#app{{min-height:0}}</style></noscript>')
    out = os.path.join(site, w["pre"] + rel); os.makedirs(out, exist_ok=True); open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(h)
for p in pages:
    for L in ("ar", "en"): build(p, L)
def smurl(p):
    rel = p["rel"]; alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{href(rel, l)}"/>' for l in ("ar", "en")) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{href(rel, "ar")}"/>'
    return "".join(f"<url><loc>{href(rel, L)}</loc><lastmod>{last}</lastmod>{alts}</url>\n" for L in ("ar", "en"))
open(os.path.join(site, "sitemap.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "".join(smurl(p) for p in pages) + "</urlset>\n")
open(os.path.join(site, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {url}/sitemap.xml\n")
print("seo pages:", len(pages) * 2, "(", len(pages), "x ar/en ) sitemap urls:", len(pages) * 2)
