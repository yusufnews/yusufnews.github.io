"""Filter UX test (Chrome DevTools Protocol, real mouse/touch events). Usage: filter_ux_test.py desktop|mobile   (serve built site on :8765)
Acceptance: pick filter -> applied at once -> matching news shown; the filter panel never opens/closes by itself; active filters visible and removable;
no page reload; scroll position kept; #/?ctry=PS works. Mobile = Chrome emulation (UA, touch, viewport), NOT a real phone. Writes reports/test-results/filter-ux-<mode>.json"""
import json, sys, time, os
sys.path.insert(0, os.path.dirname(__file__))
from cdp import B
MODE = sys.argv[1] if len(sys.argv) > 1 else "desktop"
UA = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36"
mob = MODE == "mobile"
b = B(port=9341 if mob else 9340, w=390 if mob else 1280, h=844 if mob else 900, mobile=mob, ua=UA if mob else None); res = []
def check(name, ok, detail=""):
    res.append({"test": f"[{MODE}] " + name, "pass": bool(ok), "detail": str(detail)}); print(("PASS " if ok else "FAIL ") + name + (("  [%s]" % detail) if detail != "" else ""))
def pos(sel):
    return json.loads(b.js("(()=>{const e=document.querySelector(%s);if(!e)return 'null';e.scrollIntoView({block:'center',behavior:'instant'});const r=e.getBoundingClientRect();return JSON.stringify([r.left+r.width/2,r.top+r.height/2])})()" % json.dumps(sel)))
def click(sel, noscroll=False):
    p = pos(sel) if not noscroll else json.loads(b.js("(()=>{const r=document.querySelector(%s).getBoundingClientRect();return JSON.stringify([r.left+r.width/2,r.top+r.height/2])})()" % json.dumps(sel)))
    if p is None: raise SystemExit("no element " + sel)
    time.sleep(.2); x, y = p
    if mob: b.call("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": x, "y": y}]); b.call("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])
    else:
        b.call("Input.dispatchMouseEvent", type="mouseMoved", x=x, y=y); b.call("Input.dispatchMouseEvent", type="mousePressed", x=x, y=y, button="left", clickCount=1); b.call("Input.dispatchMouseEvent", type="mouseReleased", x=x, y=y, button="left", clickCount=1)
    time.sleep(.6)
fp_open = lambda: b.js("document.querySelector('#fp').open")
ids = lambda: json.loads(b.js("JSON.stringify([...document.querySelectorAll('#res .card .save')].map(x=>x.dataset.id))"))
def expected(n=24): return json.loads(b.js("(async()=>{await loadIndex();const q=new URLSearchParams(location.hash.split('?')[1]||'');return JSON.stringify(YNF.run(S.index,YNF.parse(q),ctxNow()).items.slice(0,%d).map(a=>a.id))})()" % n))
def abar(): return json.loads(b.js("JSON.stringify([...document.querySelectorAll('#abar .arm')].map(x=>x.textContent.trim()))"))
b.goto("http://localhost:8765/"); b.js("localStorage.clear()")
# ---- A: open the exact URL from the request
b.goto("http://localhost:8765/#/?ctry=PS"); b.js("location.reload()"); time.sleep(1.5); b.wait("document.querySelectorAll('#res .card').length>0 || document.querySelector('.empty')", 8)
b.js("window.__nav=12345")
check("A1 #/?ctry=PS: hash kept", b.js("location.hash") == "#/?ctry=PS", b.js("location.hash"))
check("A2 #/?ctry=PS: filter panel is closed on load", fp_open() is False, fp_open())
n = len(ids()); check("A3 #/?ctry=PS: news are shown directly", n > 0, f"{n} cards")
ex = expected(); check("A4 shown cards == engine result for ctry=PS (same ids, same order)", ids() == ex[:len(ids())] and len(ex) > 0, f"{len(ex)} matches")
allps = b.js("(async()=>{await loadIndex();const m=new Set(S.index.filter(a=>a.ctry.includes('PS')).map(a=>a.id));return [...document.querySelectorAll('#res .card .save')].every(x=>m.has(x.dataset.id))})()")
check("A5 every card is a Palestine item", allps)
check("A6 active filter chip visible", any("فلسطين" in x for x in abar()), abar())
check("A7 first visible content is the news, not the filter panel (results top inside viewport)", b.js("document.querySelector('#res').getBoundingClientRect().top < innerHeight"), b.js("Math.round(document.querySelector('#res').getBoundingClientRect().top)+' of '+innerHeight"))
time.sleep(3); check("A8 panel still closed 3 s later (after the background index load re-render)", fp_open() is False)
ts = json.loads(b.js("JSON.stringify([...document.querySelectorAll('#res .card time')].map(t=>t.getAttribute('datetime')))"))
check("A9 newest first", all(ts[i] >= ts[i+1] for i in range(len(ts)-1)), f"{len(ts)} items")
# ---- B: manual open, pick another category, panel state kept, no reload, scroll kept
click("#fp > summary"); check("B1 panel opens only by user click", fp_open() is True)
b.js("scrollTo(0,0)"); 
click(".chip[data-tg=cat][data-v=sports]", noscroll=False)
ok = b.wait("location.hash.includes('cat=sports')", 3)
check("B2 category chip applies at once", ok, b.js("location.hash"))
check("B3 filter panel stays as the user left it (open)", fp_open() is True)
check("B4 previous filter (PS) kept", "ctry=PS" in b.js("location.hash"))
e2 = expected(); got = ids(); check("B5 results updated to PS+sports", got == e2[:len(got)], f"{len(e2)} matches, {len(got)} shown")
check("B6 no page reload (marker survived)", b.js("window.__nav") == 12345)
check("B7 two active chips", len(abar()) == 2, abar())
if mob: check("B8 mobile: news visible under the open panel (results top inside viewport)", b.js("document.querySelector('#res')?document.querySelector('#res').getBoundingClientRect().top<innerHeight:'empty'") in (True, "empty"), b.js("document.querySelector('#res')?Math.round(document.querySelector('#res').getBoundingClientRect().top)+' of '+innerHeight:'empty'"))
# switch to another country in the same open panel
click(".chip[data-tg=ctry][data-v=EG]"); check("B9 adding a 2nd country applies at once and panel stays open", "EG" in b.js("location.hash") and fp_open() is True, b.js("location.hash"))
# ---- C: remove via active chip while panel closed
click("#fp > summary"); check("C1 user closes panel manually", fp_open() is False)
click("#abar .arm"); time.sleep(.4)
check("C2 removing a chip from the bar updates hash + results, panel stays closed", fp_open() is False and b.js("location.hash") != "#/?ctry=PS,EG&cat=sports" and len(abar()) == 2, b.js("location.hash") + " " + str(abar()))
eg = expected(); got = ids(); check("C3 results match engine after removal", got == eg[:len(got)], f"{len(eg)} matches")
# ---- D: header country select + search keep panel closed
b.js("location.hash='#/?ctry=PS'"); time.sleep(.7)
b.js("(()=>{const s=document.querySelector('#country');s.value='EG';s.dispatchEvent(new Event('change',{bubbles:true}))})()"); time.sleep(.7)
check("D1 header country select applies, panel stays closed", fp_open() is False and "ctry=EG" in b.js("location.hash"), b.js("location.hash"))
b.js("(()=>{document.querySelector('#q').value='oil';document.querySelector('#sf').dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}))})()"); time.sleep(.7)
check("D2 search keeps the country filter and panel stays closed", "q=oil" in b.js("location.hash") and "ctry=EG" in b.js("location.hash") and fp_open() is False, b.js("location.hash"))
# ---- E: manual refresh / data re-render does not open the panel
b.js("location.hash='#/?cat=sports&ctry=EG'"); time.sleep(.7); b.js("document.querySelector('#fp').open=false"); time.sleep(.2)
b.js("refresh()"); time.sleep(1.5); check("E1 data refresh does not reopen the panel", fp_open() is False)
b.js("loadIndex().then(()=>view())"); time.sleep(1); check("E2 background re-render does not reopen the panel", fp_open() is False)
# ---- F: open panel + period select/checkbox keep it open; scroll kept
click("#fp > summary"); b.js("(()=>{const s=document.querySelector('#f-per');s.value='7d';s.dispatchEvent(new Event('change',{bubbles:true}))})()"); time.sleep(.7)
check("F1 period select applies and panel stays open", "per=7d" in b.js("location.hash") and fp_open() is True, b.js("location.hash"))
b.js("scrollTo(0,0)"); b.js("window.scrollBy(0,300)"); y0 = b.js("scrollY")
if y0 > 100:
    click(".chip[data-tg=ctry][data-v=SA]", noscroll=True) if b.js("(()=>{const r=document.querySelector('.chip[data-tg=ctry][data-v=SA]').getBoundingClientRect();return r.top>0&&r.bottom<innerHeight})()") else b.js("document.querySelector('.chip[data-tg=ctry][data-v=SA]').click()")
    time.sleep(.7); y1 = b.js("scrollY")
    check("F2 scroll position kept after a filter change", abs(y1 - y0) <= 3, f"{y0} -> {y1}")
else: check("F2 scroll position kept (page too short to scroll)", True, f"scrollY={y0}")
# ---- G: clear all keeps panel state
b.js("document.querySelector('#fp').open=true"); time.sleep(.3); click("#clr3"); time.sleep(.5)
check("G1 'clear all' empties filters, keeps the panel state", b.js("location.hash") in ("#/", "#/?") and fp_open() is True and len(abar()) == 0, b.js("location.hash"))
# ---- H: routes intact
b.js("location.hash='#/c/sports'"); time.sleep(.8); check("H1 legacy #/c/sports route still works", "cat=sports" in b.js("location.hash"), b.js("location.hash"))
b.js("location.hash='#/sources'"); time.sleep(.6); check("H2 #/sources route works", b.js("!!document.querySelector('table.src')"))
b.js("location.hash='#/about'"); time.sleep(.6); check("H3 #/about route works", b.js("!!document.querySelector('.page h1')"))
check("H4 no JS exceptions", not b.errors, b.errors[:2])
json.dump(res, open("reports/test-results/filter-ux-%s.json" % MODE, "w"), ensure_ascii=False, indent=1)
print("\n%d/%d passed" % (sum(r["pass"] for r in res), len(res))); b.close(); sys.exit(0 if all(r["pass"] for r in res) else 1)
