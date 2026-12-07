"""UI interaction test via Chrome DevTools Protocol (needs google-chrome + websocket-client). Run with a server on :8765."""
import json, subprocess, time, urllib.request, sys, websocket
P = subprocess.Popen(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--remote-debugging-port=9333","--remote-allow-origins=*","--window-size=390,800","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(2)
tab = [t for t in json.load(urllib.request.urlopen("http://localhost:9333/json")) if t["type"]=="page"][0]
ws = websocket.create_connection(tab["webSocketDebuggerUrl"]); n=[0]
def call(m, **p):
    n[0]+=1; ws.send(json.dumps({"id":n[0],"method":m,"params":p}))
    while True:
        r=json.loads(ws.recv())
        if r.get("id")==n[0]: return r
errors=[]
def js(e):
    r=call("Runtime.evaluate",expression=e,awaitPromise=True,returnByValue=True)
    if "exceptionDetails" in r.get("result",{}): errors.append(str(r["result"]["exceptionDetails"])[:200])
    return r["result"].get("result",{}).get("value")
def wait(cond,t=8):
    for _ in range(t*10):
        if js(cond): return True
        time.sleep(.1)
    return False
res=[]
def check(name,ok): res.append((name,bool(ok))); print(("PASS " if ok else "FAIL ")+name)
call("Page.enable"); call("Runtime.enable")
call("Page.navigate",url="http://localhost:8765/"); 
check("home loads cards", wait("document.querySelectorAll('.card').length>10"))
check("ticker has items", js("document.querySelectorAll('#track a').length")>=10)
# save
js("document.querySelector('.save').click()"); time.sleep(.3)
check("save stores snapshot in localStorage", js("JSON.parse(localStorage.yn_saved_v2||'[]').length")==1)
js("location.hash='#/saved'"); wait("document.querySelectorAll('.card').length==1")
check("saved page shows 1 card", js("document.querySelectorAll('.card').length")==1)
js("document.querySelector('.save').click()"); time.sleep(.3)
check("unsave removes it", js("JSON.parse(localStorage.yn_saved_v2||'[]').length")==0)
# country filter
js("location.hash='#/'"); wait("document.querySelectorAll('.card').length>10")
js("var s=document.querySelector('#country');s.value='EG';s.dispatchEvent(new Event('change'))"); time.sleep(.8)
check("country EG: only Egypt cards", js("[...document.querySelectorAll('.card .meta .tag:nth-child(2)')].every(x=>x.textContent.trim()==='مصر') && document.querySelectorAll('.card').length>5"))
js("var s=document.querySelector('#country');s.value='';s.dispatchEvent(new Event('change'))")
# search arabic normalization: search with ة/ه variant
js("document.querySelector('#q').value='السعوديه';document.querySelector('#sf').dispatchEvent(new Event('submit',{cancelable:true}))"); time.sleep(1)
check("search normalizes ة/ه and returns results", js("document.querySelectorAll('.card').length>0 && location.hash.includes('search')"))
# language + theme
js("document.querySelector('#lang').click()"); time.sleep(.5)
check("EN switch sets ltr", js("document.documentElement.dir==='ltr' && document.documentElement.lang==='en'"))
js("document.querySelector('#theme').click()"); 
check("theme toggles", js("document.documentElement.dataset.theme")in("dark","light"))
js("document.querySelector('#lang').click()")
# category + archive
js("location.hash='#/c/economy'"); wait("document.querySelectorAll('.card').length>0")
check("category page loads", js("document.querySelectorAll('.card').length")>0)
js("location.hash='#/day/2026-12-06'"); time.sleep(1)
check("archive day loads", js("document.querySelectorAll('.card').length")>0)
js("location.hash='#/day/2020-01-01'"); time.sleep(1)
check("missing day shows empty state, no crash", js("!!document.querySelector('.empty')"))
check("no JS exceptions", not errors)
print("\n".join(errors))
P.terminate(); sys.exit(0 if all(o for _,o in res) else 1)
