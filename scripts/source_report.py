#!/usr/bin/env python3
"""Reliability scoring + exclusion log. Usage: source_report.py DATA_DIR [OUT_MD] [OUT_JSON]
Score (100): availability 30, freshness 25, data quality 20, terms clarity 15, stability 10."""
import json, sys, glob, datetime as dt, collections
d = sys.argv[1]; out_md = sys.argv[2] if len(sys.argv) > 2 else "docs/SOURCES.md"; out_js = sys.argv[3] if len(sys.argv) > 3 else "reports/source-scores.json"
cfg = json.load(open("config/sources.json"))["sources"]
st = json.load(open(d + "/status.json"))["sources"]
arts = []
for f in glob.glob(d + "/days/*.json"): arts += json.load(open(f))["articles"]
now = dt.datetime.now(dt.timezone.utc)
newest = {}; cnt = collections.Counter()
for a in arts:
    t = dt.datetime.fromisoformat(a["published"]); cnt[a["source"]] += 1
    if a["source"] not in newest or t > newest[a["source"]]: newest[a["source"]] = t
TERMS = {"feed_published": 15, "official_feed": 15}
rows = []; excl = []
for s in cfg:
    k = s["id"]
    if not s.get("enabled"):
        excl.append((k, s.get("name_ar"), s.get("country"), s.get("lang"), s.get("status") or s.get("terms_status") or "disabled", s.get("notes", ""))); continue
    x = st.get(k, {}); ok = bool(x.get("ok"))
    av = 30 if ok else 0
    age = (now - newest[k]).total_seconds() / 3600 if k in newest else 9999
    fr = 25 if age <= 6 else 18 if age <= 24 else 10 if age <= 72 else 0
    items = x.get("items", 0) or 0; rej = sum((x.get("rejected") or {}).values())
    dq = round(20 * (items - rej) / items) if items else 0
    tm = TERMS.get(s.get("terms_status"), 8)
    sb = 10 if x.get("consecutive_failures", 0) == 0 and ok else 0
    sc = av + fr + dq + tm + sb
    label = "موثوق ويعمل" if ok and sc >= 85 else "يعمل مع ملاحظات" if ok and sc >= 60 else "يحتاج إصلاح"
    rows.append(dict(id=k, name=s.get("name_ar"), country=s.get("country"), url=s.get("url"), type=s.get("type"), score=sc, label=label, items_fetched=items, items_accepted=x.get("added", 0), stored=cnt[k], newest_age_h=round(age, 1), last_success=x.get("last_success"), error=x.get("error")))
rows.sort(key=lambda r: (-r["score"], r["id"]))
json.dump(dict(generated=now.isoformat(), sources=rows, excluded=[dict(id=e[0], name=e[1], country=e[2], lang=e[3], reason=e[4], notes=e[5]) for e in excl]), open(out_js, "w"), ensure_ascii=False, indent=1)
L = ["# SOURCES: تقييم موثوقية المصادر وسجل الاستبعاد", "", f"Generated {now:%Y-%m-%d %H:%M} UTC from a local live ingest. Score = availability 30 + freshness 25 + data quality 20 + terms clarity 15 + stability 10.", "", f"Active: {len(rows)} | Excluded/stopped: {len(excl)} | Total: {len(cfg)}", "", "| المصدر | الدولة | النتيجة | الحالة | جُلب | قُبل | عمر أحدث خبر (ساعة) |", "|---|---|---|---|---|---|---|"]
for r in rows: L.append(f"| {r['name']} ({r['id']}) | {r['country']} | {r['score']} | {r['label']} | {r['items_fetched']} | {r['items_accepted']} | {r['newest_age_h']} |")
L += ["", "## سجل الاستبعاد (لا حذف للبيانات)", "", "| المصدر | الدولة | اللغة | السبب |", "|---|---|---|---|"]
for e in excl: L.append(f"| {e[1]} ({e[0]}) | {e[2]} | {e[3]} | {e[4]} {('- ' + e[5]) if e[5] else ''} |")
L += ["", "## مرشحون جرى فحصهم ولم يُضافوا", "- محظور 403 (لم يُتجاوز): dostor, elfagr, ahram, gate.ahram, albawabhnews, alyaum, al-jazirah", "- HTML بلا feed: masrawy, shorouknews, elbalad, mena, sabq, alwatan.com.sa, almadina, alweeam", "- feed فارغ: spa.gov.sa | غير قابل للوصول: alriyadh, sis.gov.eg | 404: cairo24, aleqt, elwatannews, akhbarelyom | تحويل 308: maaal", "- akhbaar24.argaam: يعمل تقنيًا لكن الشروط غير واضحة فيبقى موقوفًا", "- ina.iq: feed قديم (أحدث خبر عمره ~5155 ساعة)", ""]
open(out_md, "w").write("\n".join(L))
c = collections.Counter(r["label"] for r in rows); print(c, "excluded", len(excl))
