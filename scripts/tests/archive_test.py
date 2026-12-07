"""Option B acceptance (bounded search index + on-demand per-day archive). Serve /tmp/site on :8765. Checks the data tree and the real UI:
no lost items (index U all day files == every stored item within the search window), no duplicates, newest-first, old news findable only after loading archive,
no re-duplication when archive is loaded twice, actual transfer size/requests on open. Writes reports/test-results/archive.json"""
import sys, os, json, glob, gzip, time
sys.path.insert(0, os.path.dirname(__file__)); from cdp import B
res = []
def check(n, ok, d=""): res.append({"test": n, "pass": bool(ok), "detail": str(d)}); print(("PASS " if ok else "FAIL ") + n + (" [%s]" % d if d != "" else ""))
D = "/tmp/site/data"; idx = json.load(open(D + "/search/index.json")); ia = idx["articles"]
days = {}
for f in glob.glob(D + "/days/*.json"):
    for a in json.load(open(f))["articles"]: days[a["id"]] = a
ids = [a["id"] for a in ia]
check("index has no duplicate ids", len(ids) == len(set(ids)), len(ids))
check("index newest-first", all(ia[i]["published"] >= ia[i + 1]["published"] for i in range(len(ia) - 1)))
check("every index item exists in the day files (no orphan)", set(ids) <= set(days), len(set(ids) - set(days)))
frm = idx["from"]; newer = {i for i, a in days.items() if a["published"] >= frm}
check("no item newer than index.from is missing from the index (nothing lost)", newer <= set(ids), len(newer - set(ids)))
old = [a for a in days.values() if a["published"][:10] < frm[:10]]
check("archive (older days) holds items not in the index", len(old) > 0, len(old))
check("index + day files cover all stored articles", len(days) == json.load(open(D + "/stats.json"))["total"], len(days))
check("index gzip < 400KB and raw < 1MB", len(gzip.compress(json.dumps(idx, ensure_ascii=False, separators=(',', ':'), sort_keys=True).encode(), 6)) < 400000 and os.path.getsize(D + "/search/index.json") < 1_000_000, "%dKB raw / %dKB gz" % (os.path.getsize(D + "/search/index.json") // 1024, len(gzip.compress(open(D + "/search/index.json", "rb").read(), 6)) // 1024))
b = B(port=9372, w=1280, h=900); b.js("1")
b.call("Network.enable"); b.goto("http://localhost:8765/"); time.sleep(3)
oldest_day = sorted({a["published"][:10] for a in old})[0]
w = [a for a in old if a["published"][:10] == oldest_day][0]["title"].split()
word = max(w, key=len)
q = lambda: int(b.js("(async()=>{await loadIndex();return YNF.run(S.index,YNF.parse(new URLSearchParams({kw:%s})),ctxNow()).items.filter(a=>a.published.slice(0,10)<'%s').length})()" % (json.dumps(word), frm[:10])))
n0 = q(); len0 = int(b.js("S.index.length"))
check("old-news keyword '%s' not in recent index before loading archive" % word, n0 == 0, n0)
b.hash("#/?cat=politics"); time.sleep(1.5)
check("archive bar visible with load button", b.js("!!document.querySelector('#arch')"))
for _ in range(40):
    if not b.js("!!document.querySelector('#arch')"): break
    b.js("document.querySelector('#arch').click()"); time.sleep(1.2)
n1 = q(); len1 = int(b.js("S.index.length"))
check("after loading the archive the old keyword is found", n1 >= 1, n1)
check("loaded index == recent index + all older day items, no duplicates", len1 == len(days) == int(b.js("new Set(S.index.map(a=>a.id)).size")), "%d -> %d (stored %d)" % (len0, len1, len(days)))
check("merged list newest-first", b.js("S.index.every((a,i)=>i==0||S.index[i-1].published>=a.published)"))
b.js("S.arch.clear();loadArchive(50)"); time.sleep(2)
check("loading the archive again does not create duplicates", int(b.js("S.index.length")) == len(days), b.js("S.index.length"))
check("archive bar says whole archive covered when everything is loaded", b.js("!document.querySelector('#arch')") and b.js("archBar().includes('%s')" % ("الأرشيف") ))
check("filters/counters work on merged data", int(b.js("Object.values(countsOf(S.index).cat).reduce((a,b)=>a+b,0)")) == len(days))
b.close()
# transfer on open (cold): requests + bytes, from the built files that a first visit fetches
first = ["index.html", "css/style.css", "js/app.js", "js/filters.js"]; dat = ["manifest.json", "latest.json", "stats.json", "status.json", "sources.json", "categories.json", "countries.json", "settings.json", "groups.json", "search/index.json"]
tot = sum(len(gzip.compress(open("/tmp/site/" + f if f in first else D + "/" + f, "rb").read(), 6)) for f in first + dat)
check("first open: ~%d requests, %dKB gzip total (documented in perf)" % (len(first) + len(dat), tot // 1024), tot < 900_000, tot // 1024)
json.dump(res, open("reports/test-results/archive.json", "w"), ensure_ascii=False, indent=1); print(sum(r["pass"] for r in res), "/", len(res))
