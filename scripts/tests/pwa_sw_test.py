"""PWA behaviour: service worker registers and controls the page; offline reload still shows the app shell and cached data."""
import sys, time, json
sys.path.insert(0, "scripts/tests")
from cdp import B
res = []
def ck(n, ok, d=""): res.append({"test": n, "pass": bool(ok), "detail": str(d)}); print(("PASS " if ok else "FAIL ") + n, d)
b = B(port=9371, w=412, h=915, mobile=True); b.goto("http://localhost:8765/")
ck("service worker registered and active", b.wait("navigator.serviceWorker.controller!==null||false", 3) or b.js("navigator.serviceWorker.getRegistration().then(r=>!!(r&&r.active))"))
b.js("location.reload()"); time.sleep(2); b.wait("document.querySelectorAll('.card').length>0", 8)
ck("page is controlled by the SW after reload", b.js("!!navigator.serviceWorker.controller"))
ck("cache holds shell + data", b.js("caches.open('yn-v1').then(c=>c.keys()).then(k=>k.length)") >= 6, b.js("caches.open('yn-v1').then(c=>c.keys()).then(k=>k.length)"))
n1 = b.js("document.querySelectorAll('.card').length")
b.call("Network.emulateNetworkConditions", offline=True, latency=0, downloadThroughput=-1, uploadThroughput=-1)
b.call("Page.navigate", url="http://localhost:8765/"); time.sleep(3)
ok = b.wait("document.querySelectorAll('.card').length>0", 8)
ck("offline reload: app shell and cached news still render", ok, "%s cards online, %s offline" % (n1, b.js("document.querySelectorAll('.card').length")))
b.call("Network.emulateNetworkConditions", offline=False, latency=0, downloadThroughput=-1, uploadThroughput=-1)
ck("no JS errors", not b.errors, b.errors[:2])
json.dump(res, open("reports/test-results/pwa-sw.json", "w"), indent=1); print(sum(r["pass"] for r in res), "/", len(res)); b.close()
