"""Tiny Chrome DevTools Protocol harness shared by the UI tests (needs google-chrome + websocket-client)."""
import json, subprocess, time, urllib.request, websocket, base64, os
class B:
    def __init__(self, port=9333, w=1280, h=900, mobile=False, ua=None, tz="Asia/Riyadh"):
        self.p = subprocess.Popen(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--remote-debugging-port=%d"%port,"--remote-allow-origins=*","--window-size=%d,%d"%(w,h),"about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        time.sleep(2)
        tab=[t for t in json.load(urllib.request.urlopen("http://localhost:%d/json"%port)) if t["type"]=="page"][0]
        self.ws=websocket.create_connection(tab["webSocketDebuggerUrl"]); self.n=0; self.errors=[]; self.log=[]
        self.call("Page.enable"); self.call("Runtime.enable"); self.call("Network.enable")
        self.call("Emulation.setTimezoneOverride", timezoneId=tz)
        self.size(w,h,mobile,ua)
    def call(self,m,**p):
        self.n+=1; self.ws.send(json.dumps({"id":self.n,"method":m,"params":p}))
        while True:
            r=json.loads(self.ws.recv())
            if r.get("id")==self.n: return r
            if r.get("method")=="Runtime.exceptionThrown": self.errors.append(str(r["params"]["exceptionDetails"])[:300])
            if r.get("method")=="Network.loadingFinished": self.log.append(r["params"].get("encodedDataLength",0))
    def size(self,w,h,mobile=False,ua=None,dpr=1):
        self.call("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=dpr,mobile=mobile)
        self.call("Emulation.setTouchEmulationEnabled",enabled=mobile)
        if ua: self.call("Emulation.setUserAgentOverride",userAgent=ua)
    def js(self,e):
        r=self.call("Runtime.evaluate",expression=e,awaitPromise=True,returnByValue=True)
        if "exceptionDetails" in r.get("result",{}): self.errors.append(str(r["result"]["exceptionDetails"])[:300])
        return r["result"].get("result",{}).get("value")
    def wait(self,cond,t=8):
        for _ in range(int(t*10)):
            try:
                if self.js(cond): return True
            except Exception: pass
            time.sleep(.1)
        return False
    def goto(self,url,ready="document.querySelectorAll('.card').length>0"):
        self.call("Page.navigate",url=url); return self.wait(ready,12)
    def hash(self,h,ready="true",pause=.4):
        self.js("location.hash=%s"%json.dumps(h)); time.sleep(pause); return self.wait(ready,6)
    def shot(self,path,full=False):
        r=self.call("Page.captureScreenshot",format="png",captureBeyondViewport=full)
        open(path,"wb").write(base64.b64decode(r["result"]["data"]))
    def close(self): self.p.terminate()
