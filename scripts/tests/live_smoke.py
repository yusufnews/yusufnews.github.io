import sys, time, json
sys.path.insert(0, "scripts/tests")
from cdp import B
U = sys.argv[1] if len(sys.argv) > 1 else "https://yusufnews.github.io/"
res = []
def ck(n, ok, d=""): res.append({"test": n, "pass": bool(ok), "detail": str(d)}); print(("PASS " if ok else "FAIL ") + n, d)
for tag, w, h, mob in [("desktop", 1366, 850, False), ("mobile 412", 412, 915, True)]:
    b = B(port=9381, w=w, h=h, mobile=mob); ok = b.goto(U); time.sleep(2)
    ck(f"[{tag}] home renders cards", ok and b.js("document.querySelectorAll('.card').length") > 0, b.js("document.querySelectorAll('.card').length"))
    ck(f"[{tag}] stats strip shows data", b.js("document.querySelectorAll('.stats .sb, .stats > *').length") >= 4, b.js("document.querySelector('.stats')?.innerText.replace(/\\n/g,' | ').slice(0,120)"))
    ck(f"[{tag}] 16 category nav items", b.js("document.querySelectorAll('#nav a, nav a').length") >= 16, b.js("document.querySelectorAll('#nav a, nav a').length"))
    for h_, name in [("#/?cat=sports", "category sports"), ("#/?lang=fr", "French filter"), ("#/?ctry=SA", "country SA"), ("#/?per=24h&sort=rel", "24h + relevance sort"), ("#/?off=1", "official sources"), ("#/sources", "sources page"), ("#/about", "about page")]:
        b.js(f"location.hash='{h_}'"); time.sleep(1.2)
        n = b.js("document.querySelectorAll('.card').length"); body = b.js("document.body.innerText.length")
        ck(f"[{tag}] {name}", (n > 0 if "sources" not in name and "about" not in name else body > 200), f"{n} cards")
    sw = b.js("navigator.serviceWorker.getRegistration().then(r=>!!(r&&(r.active||r.installing||r.waiting)))")
    ck(f"[{tag}] service worker registered", sw)
    time.sleep(1)
    for y in range(0, 4000, 800): b.js(f"scrollTo(0,{y})"); time.sleep(.15)
    time.sleep(1.5)
    br = b.js("[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.currentSrc).length")
    ck(f"[{tag}] no broken images after scroll", br == 0, br)
    ck(f"[{tag}] no JS errors", not b.errors, b.errors[:2]); b.close(); time.sleep(1)
json.dump(res, open("reports/test-results/live-smoke.json", "w"), indent=1); print(sum(r["pass"] for r in res), "/", len(res))
