"""PWA installability check via Chrome CDP (localhost). Run with a server of the built site on :8765. Does NOT prove install on a real phone."""
import json, subprocess, time, urllib.request, websocket
P=subprocess.Popen(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--remote-debugging-port=9334","--remote-allow-origins=*","--user-data-dir=/tmp/pwa-prof","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(2)
tab=[t for t in json.load(urllib.request.urlopen("http://localhost:9334/json")) if t["type"]=="page"][0]
ws=websocket.create_connection(tab["webSocketDebuggerUrl"]);n=[0]
def call(m,**p):
    n[0]+=1;ws.send(json.dumps({"id":n[0],"method":m,"params":p}))
    while True:
        r=json.loads(ws.recv())
        if r.get("id")==n[0]:return r.get("result",r)
call("Page.enable");call("Runtime.enable")
call("Page.navigate",url="http://localhost:8765/");time.sleep(4)
m=call("Page.getAppManifest");print("manifest url:",m.get("url"),"errors:",m.get("errors"))
e=call("Page.getInstallabilityErrors");print("installability errors:",e.get("installabilityErrors"))
sw=call("Runtime.evaluate",expression="navigator.serviceWorker.getRegistration().then(r=>!!(r&&r.active))",awaitPromise=True,returnByValue=True)["result"]["value"]
print("service worker active:",sw)
man=json.loads(m["data"]);print("display:",man.get("display"),"icons:",[(i["sizes"],i.get("purpose","any")) for i in man["icons"]])
ok=not m.get("errors") and not e.get("installabilityErrors")  # SW not required by current Chrome; informational
print("RESULT", "PASS" if ok else "FAIL"); P.terminate()
