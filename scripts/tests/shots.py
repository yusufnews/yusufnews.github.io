import sys, time
sys.path.insert(0, "scripts/tests")
from cdp import B
UA = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"
U = "http://localhost:8765/"
def run(tag, w, h, mobile, theme, lang):
    b = B(port=9351, w=w, h=h, mobile=mobile, ua=UA if mobile else None)
    b.goto(U); b.js(f"localStorage.yn_lang='{lang}';localStorage.yn_theme='{theme}'")
    for name, hs, pre in [("home", "#/", ""), ("filters", "#/?cat=sports&per=7d", "document.querySelector('#fp').open=true"), ("sources", "#/sources", ""), ("about", "#/about", "")]:
        b.js("location.hash=%r" % hs); b.js("location.reload()"); time.sleep(1.5)
        b.wait("document.body.innerText.length>100", 8)
        if pre: b.js(pre); time.sleep(.4)
        b.shot(f"reports/screenshots/{tag}-{lang}-{theme}-{name}.png")
    print(tag, lang, theme, "errors", b.errors); b.close(); time.sleep(1)
run("desktop", 1366, 850, False, "light", "ar"); run("desktop", 1366, 850, False, "dark", "en")
run("mobile", 412, 915, True, "light", "ar"); run("mobile", 412, 915, True, "dark", "en")
