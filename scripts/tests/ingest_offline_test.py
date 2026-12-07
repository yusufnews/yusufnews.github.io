"""Offline ingest tests with an injected fake fetch (NO network): failed-collection guard, no data loss, publisher-late vs fetch-failed.
Usage: ingest_offline_test.py SEED_DATA_DIR  (copied; the seed is never modified)"""
import sys, os, json, shutil, hashlib, datetime as dt, tempfile
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(root, "scripts")); import ingest, yn
res = []
def check(n, c, d=""): res.append(c); print(("PASS " if c else "FAIL ") + n + (f"  [{d}]" if d != "" else ""))
def tree_hash(d):
    h = hashlib.sha256()
    for r, _, fs in sorted(os.walk(d)):
        if ".git" in r: continue
        for f in sorted(fs): h.update(f.encode()); h.update(open(os.path.join(r, f), "rb").read())
    return h.hexdigest()
tmp = tempfile.mkdtemp(); D = os.path.join(tmp, "data"); shutil.copytree(sys.argv[1], D)
srcs = [s for s in json.load(open(os.path.join(root, "config/sources.json")))["sources"] if s.get("enabled", True)]
before = tree_hash(D); n_before = json.load(open(D + "/manifest.json")).get("counts", {}).get("articles")
logs = []
def fail_all(url, ua, tries=1): raise OSError("simulated network failure")
rc = ingest.run(root, D, fetch=fail_all, log=logs.append)
check("all sources fail -> gate stops the run (rc 2)", rc == 2, rc)
check("all sources fail -> live data directory byte-identical", tree_hash(D) == before)
now = dt.datetime.now(dt.timezone.utc); late = {"almasry", "independentarabia"}; byurl = {s["url"]: s for s in srcs}
def rss(s):
    when = now - dt.timedelta(hours=30 if s["id"] in late else 1)
    return ("<?xml version='1.0' encoding='utf-8'?><rss version='2.0'><channel><title>t</title><item><title>خبر اختبار محلي عن %s</title><link>https://%s/offline-test/%s</link><description>وصف قصير للخبر الاختباري</description><pubDate>%s</pubDate></item></channel></rss>" % (s["name_ar"], s.get("site", "example.test"), s["id"], when.strftime("%a, %d %b %Y %H:%M:%S +0000"))).encode()
broken = {s["id"] for s in srcs[::5]} - late
def fake(url, ua, tries=1):
    s = byurl.get(url)
    if s is None: raise OSError("robots")
    if s["id"] in broken: raise OSError("simulated outage")
    return rss(s)
rc = ingest.run(root, D, fetch=fake, log=logs.append)
check("partial outage (about 20% of sources down) still publishes (rc 0)", rc == 0, rc)
st = json.load(open(D + "/status.json"))["sources"]
for k in late: 
    if k in st: check(f"{k}: publisher_late with real feed timestamp (not shown as new)", st[k].get("lateness") == "publisher_late" and st[k].get("newest_item_age_h", 0) >= 29, (st[k].get("lateness"), st[k].get("newest_item_age_h")))
for k in list(broken)[:3]: check(f"{k}: fetch_failed, distinct from publisher_late", st[k].get("lateness") == "fetch_failed" and not st[k]["ok"], st[k].get("lateness"))
check("a fresh source is marked fresh", any(v.get("lateness") == "fresh" for v in st.values()))
n_after = json.load(open(D + "/manifest.json"))["counts"]["articles"]
check("no existing articles lost after the partial run", n_after >= n_before, (n_before, n_after))
check("failed sources keep consecutive_failures counter", all(st[k]["consecutive_failures"] >= 1 for k in broken))
shutil.rmtree(tmp); print(sum(res), "/", len(res)); sys.exit(0 if all(res) else 1)
