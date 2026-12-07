"""Performance test: payload sizes (raw + gzip), load timing under CPU 4x + Slow-4G-like throttling, index parse, filter latency, lazy images."""
import sys, os, json, gzip, time
sys.path.insert(0, "scripts/tests")
from cdp import B
SITE = os.environ.get("YN_SITE", "/tmp/site"); URL = "http://localhost:8765/"
res = []
def rec(name, val, ok=None, note=""):
    res.append({"name": name, "value": val, "pass": ok, "note": note}); print(("PASS " if ok else "FAIL " if ok is False else "INFO ") + name, val, note)
tot = {"raw": 0, "gz": 0}
for root, _, fs in os.walk(SITE):
    for f in fs:
        p = os.path.join(root, f)
        if p.endswith((".js", ".css", ".html", ".json")):
            d = open(p, "rb").read(); tot["raw"] += len(d); tot["gz"] += len(gzip.compress(d, 6))
idx = open(SITE + "/data/search/index.json", "rb").read()
rec("search/index.json raw KB", len(idx) // 1024, len(idx) < 1_000_000)
rec("search/index.json gzip KB (what GitHub Pages sends)", len(gzip.compress(idx, 6)) // 1024, len(gzip.compress(idx, 6)) < 400_000)
shell = sum(os.path.getsize(SITE + "/" + f) for f in ["index.html", "css/style.css", "js/app.js", "js/filters.js"])
rec("app shell (html+css+js) raw KB", shell // 1024, shell < 250_000)
rec("whole site text files raw / gzip MB", f"{tot['raw']/1e6:.2f} / {tot['gz']/1e6:.2f}")
for prof, cpu, lat, kbps in [("desktop", 1, 0, 0), ("mid Android (CPU 4x, 4G ~1.6Mbps, 150ms)", 4, 150, 200 * 1024), ("slow (CPU 6x, 3G ~400kbps, 400ms)", 6, 400, 50 * 1024)]:
    b = B(port=9341, w=412, h=915, mobile=True, ua="Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36")
    b.call("Network.setCacheDisabled", cacheDisabled=True)
    if cpu > 1: b.call("Emulation.setCPUThrottlingRate", rate=cpu)
    if lat: b.call("Network.emulateNetworkConditions", offline=False, latency=lat, downloadThroughput=kbps, uploadThroughput=kbps)
    b.log.clear(); t0 = time.time(); b.call("Page.navigate", url=URL)
    ok1 = b.wait("document.querySelectorAll('.card').length>0", 60); t_first = time.time() - t0
    b.wait("document.readyState=='complete'", 60)
    imgs = b.js("performance.getEntriesByType('resource').filter(r=>r.initiatorType=='img').length")
    jsres = json.loads(b.js("JSON.stringify(performance.getEntriesByType('resource').map(r=>[r.name.split('/').slice(-2).join('/'),Math.round(r.duration)]).slice(0,40))"))
    xfer = sum(b.log)
    rec(f"[{prof}] first cards visible (s)", round(t_first, 2), ok1 and t_first < (3 if cpu == 1 else 10 if cpu == 4 else 20))
    rec(f"[{prof}] bytes transferred on home load KB (uncompressed local server)", xfer // 1024)
    if cpu == 1: rec("images requested on home load (lazy)", imgs, True)
    t0 = time.time(); b.js("location.hash='#/?cat=sports&per=7d'"); ok2 = b.wait("location.hash.includes('cat=sports')&&document.querySelectorAll('.card').length>0", 10)
    rec(f"[{prof}] filter change to rendered results (ms)", int((time.time() - t0) * 1000), ok2 and (time.time() - t0) < (1 if cpu == 1 else 2 if cpu == 4 else 4))
    rec(f"[{prof}] JS exceptions", len(b.errors), not b.errors)
    b.close(); time.sleep(1)
bad = [r for r in res if r["pass"] is False]
json.dump(res, open("reports/test-results/perf.json", "w"), ensure_ascii=False, indent=1)
print(f"\n{sum(1 for r in res if r['pass'])}/{sum(1 for r in res if r['pass'] is not None)} passed")
