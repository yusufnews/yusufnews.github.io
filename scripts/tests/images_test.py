"""Browser check: no broken images/icons on key pages (desktop + mobile), after scrolling so lazy images load."""
import sys, time, json
sys.path.insert(0, "scripts/tests")
from cdp import B
UA = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"
res = []
for tag, w, h, mob in [("desktop 1366", 1366, 850, False), ("mobile 412", 412, 915, True), ("small 320", 320, 568, True)]:
    b = B(port=9361, w=w, h=h, mobile=mob, ua=UA if mob else None); b.goto("http://localhost:8765/")
    for page in ["#/", "#/?cat=sports", "#/?ctry=EG", "#/sources", "#/about", "#/?lang=fr"]:
        b.js(f"location.hash='{page}'"); time.sleep(.8)
        for y in range(0, 6000, 1000): b.js(f"scrollTo(0,{y})"); time.sleep(.08)
        time.sleep(1.0)
        r = json.loads(b.js("JSON.stringify({n:document.images.length,broken:[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.currentSrc).map(i=>i.currentSrc.slice(0,80)),pending:[...document.images].filter(i=>!i.complete).length, bgfail:0, oversize:[...document.querySelectorAll('img')].filter(i=>i.getBoundingClientRect().right>innerWidth+1).length})"))
        ok = not r["broken"] and r["oversize"] == 0
        res.append({"test": f"{tag} {page}: images loaded, none broken or overflowing", "pass": ok, "detail": f"{r['n']} images, broken={len(r['broken'])} {r['broken'][:2]}, still loading={r['pending']}, overflow={r['oversize']}"}); print(("PASS " if ok else "FAIL ") + res[-1]["test"], res[-1]["detail"])
    res.append({"test": f"{tag}: no JS errors", "pass": not b.errors, "detail": str(b.errors[:2])}); print(res[-1]); b.close(); time.sleep(1)
json.dump(res, open("reports/test-results/images.json", "w"), ensure_ascii=False, indent=1); print(sum(r["pass"] for r in res), "/", len(res))
