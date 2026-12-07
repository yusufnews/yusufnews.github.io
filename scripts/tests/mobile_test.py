"""Responsive + Android-emulation test (Chrome headless with mobile emulation, touch, Android Chrome user agent).
Serve the built site on :8765. Writes reports/test-results/mobile.json. Emulation is NOT a real phone: see docs/TESTING.md."""
import json, sys, time, os
sys.path.insert(0, os.path.dirname(__file__))
from cdp import B
UA = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36"
VP = [("Small Android 320x568", 320, 568, True), ("Android 360x740", 360, 740, True), ("iPhone-size 390x844", 390, 844, True), ("Pixel 412x915", 412, 915, True),
      ("Large phone landscape 740x360", 740, 360, True), ("Tablet 768x1024", 768, 1024, True), ("Tablet landscape 1024x768", 1024, 768, True), ("Laptop 1440x900", 1440, 900, False)]
PAGES = [("home", "#/"), ("filters open", "#/?cat=sports&per=7d"), ("search", "#/?q=oil"), ("sources", "#/sources"), ("about", "#/about"), ("empty result", "#/?q=zzqqxx9"), ("saved empty", "#/saved")]
b = B(port=9334, w=390, h=844, mobile=True, ua=UA); res = []
def check(name, ok, detail=""):
    res.append({"test": name, "pass": bool(ok), "detail": str(detail)}); print(("PASS " if ok else "FAIL ") + name + (("  [%s]" % detail) if detail != "" else ""))
b.goto("http://localhost:8765/"); time.sleep(1.2)
check("Android UA + touch emulation active", b.js("navigator.userAgent.includes('Android') && 'ontouchstart' in window"), b.js("navigator.userAgent.slice(0,60)"))
TAP = "(()=>{const els=[...document.querySelectorAll('button,select,input:not([type=hidden]):not([type=checkbox]),label:has(input[type=checkbox]),summary,a.rd,#nav a,.chip,.save')].filter(e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&!e.closest('[hidden]')});const hs=els.map(e=>e.getBoundingClientRect().height);return JSON.stringify({n:els.length,min:Math.min(...hs),small:els.filter(e=>e.getBoundingClientRect().height<32).map(e=>(e.id||e.className||e.tagName).toString().slice(0,24))})})()"
SEL = [int(x) for x in (sys.argv[1].split(",") if len(sys.argv) > 1 else range(len(VP)))]
TOUCH = len(sys.argv) < 3 or sys.argv[2] != "notouch"
for (name, w, h, mob) in [VP[i] for i in SEL]:
    b.size(w, h, mob, UA if mob else None); 
    worst_min = 99; ovf = []; smalls = set()
    for lang in ("ar", "en"):
        b.js("localStorage.yn_lang=%s" % json.dumps(lang)); b.js("location.reload()"); time.sleep(.8); b.wait("document.querySelector('#app')", 5)
        for pname, hs in PAGES:
            b.js("location.hash=%s" % json.dumps(hs)); time.sleep(.45); b.js("(()=>{const f=document.querySelector('#fp');if(f)f.open=true})()"); time.sleep(.2)
            sw, iw = b.js("document.documentElement.scrollWidth"), b.js("innerWidth")
            if sw > iw + 1: ovf.append(f"{lang}:{pname} {sw}>{iw}")
            tp = json.loads(b.js(TAP)); worst_min = min(worst_min, tp["min"]); smalls.update(tp["small"])
    check(f"{name}: no horizontal overflow on {len(PAGES)} pages x ar/en", not ovf, "; ".join(ovf) or "ok")
    check(f"{name}: smallest tap target >= 32px", worst_min >= 32, f"min {worst_min:.0f}px; small: {sorted(smalls)[:6]}")
    b.js("localStorage.yn_lang='ar'"); b.js("location.hash='#/'"); b.js("location.reload()"); time.sleep(1); b.wait("document.querySelectorAll('.card').length>0", 6)
    hh = b.js("document.querySelector('header.top').getBoundingClientRect().height")
    pos = b.js("getComputedStyle(document.querySelector('header.top')).position")
    check(f"{name}: header sticky takes <= 38% of viewport, or is non-sticky", hh / h <= .38 or pos != "sticky", f"{hh:.0f}px of {h}px = {hh/h*100:.0f}%, position={pos}")
    fs = b.js("parseFloat(getComputedStyle(document.querySelector('.card p')||document.body).fontSize)"); check(f"{name}: body text >= 13px", fs >= 13, fs)
    check(f"{name}: RTL page direction and first card inside viewport", b.js("document.documentElement.dir")=="rtl" and b.js("(()=>{const r=document.querySelector('.card').getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1})()"))
# real touch interaction on the Android viewport
if not TOUCH:
    json.dump(res, open("reports/test-results/mobile-%s.json" % (sys.argv[1].replace(",", "_")), "w"), ensure_ascii=False, indent=1); print("\n%d/%d passed" % (sum(r["pass"] for r in res), len(res))); b.close(); sys.exit(0 if all(r["pass"] for r in res) else 1)
b.size(412, 915, True, UA); b.js("localStorage.yn_lang='ar'"); b.js("location.hash='#/'"); b.js("location.reload()"); time.sleep(1.2); b.wait("document.querySelectorAll('.card').length>0", 6)
def tap(sel):
    r = json.loads(b.js("(()=>{const e=document.querySelector(%s);e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return JSON.stringify([r.left+r.width/2,r.top+r.height/2])})()" % json.dumps(sel))); time.sleep(.25)
    x, y = r; b.call("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": x, "y": y}]); b.call("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])
b.js("location.hash='#/'"); b.js("document.querySelector('#fp').open=false"); b.js("document.documentElement.style.scrollBehavior='auto'"); time.sleep(.8)
tap("#fp > summary"); time.sleep(.4); check("touch: tapping 'Filters' opens the panel", b.js("document.querySelector('#fp').open"))
t0 = time.time(); tap(".chip[data-tg=cat][data-v=sports]"); ok = b.wait("location.hash.includes('cat=sports')", 3)
check("touch: tapping a category chip filters (instant)", ok, f"{int((time.time()-t0)*1000)} ms incl. scroll")
time.sleep(1.0); b.wait("document.querySelectorAll('#res .card').length>0", 3)
print("DBG", b.js("location.hash"), b.js("document.querySelectorAll('#res .card').length"), b.js("!!document.querySelector('#clr')"))
check("touch: results match the engine after the tap", b.js("(async()=>{await loadIndex();const q=new URLSearchParams(location.hash.split('?')[1]||'');return JSON.stringify(YNF.run(S.index,YNF.parse(q),ctxNow()).items.slice(0,24).map(a=>a.id))===JSON.stringify([...document.querySelectorAll('#res .card .save')].map(x=>x.dataset.id))})()"))
tap("#clr"); check("touch: tapping 'clear all' resets", b.wait("!location.hash.includes('cat=')", 3))
b.js("document.querySelector('#fp').open=true")
b.js("(()=>{const s=document.querySelector('#f-per');s.value='custom';s.dispatchEvent(new Event('change',{bubbles:true}))})()"); time.sleep(.5)
check("mobile: custom date inputs visible and inside the viewport", b.js("(()=>{const e=[...document.querySelectorAll('.dr input')];return e.length===2&&e.every(x=>{const r=x.getBoundingClientRect();return r.width>60&&r.left>=0&&r.right<=innerWidth})})()"))
b.js("location.hash='#/'"); time.sleep(.8)
imgs = b.js("document.querySelectorAll('.card img.im').length"); lazy = b.js("[...document.querySelectorAll('.card img.im')].every(i=>i.loading==='lazy'||i.getAttribute('fetchpriority')==='high')")
check("images use native lazy loading (only the hero/LCP image is eager)", imgs > 0 and lazy, f"{imgs} images")
check("no JavaScript exceptions across all mobile runs", not b.errors, "; ".join(b.errors)[:300])
json.dump(res, open("reports/test-results/mobile-touch.json", "w"), ensure_ascii=False, indent=1)
print("\n%d/%d passed" % (sum(r["pass"] for r in res), len(res))); b.close(); sys.exit(0 if all(r["pass"] for r in res) else 1)
