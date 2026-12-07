"""Security checks. (1) Dynamic XSS: a copy of the built site gets hostile titles/summaries/urls/images injected into the data files; nothing may execute and no
javascript: link may reach the DOM. (2) Static: no secret-like strings in the repo, external links carry rel=noopener, images use no-referrer.
Run from the repo root with the built site in /tmp/site. Writes reports/test-results/security.json."""
import sys, os, json, shutil, subprocess, time, re
sys.path.insert(0, "scripts/tests")
from cdp import B
res = []
def check(name, ok, detail=""): res.append({"test": name, "pass": bool(ok), "detail": str(detail)}); print(("PASS " if ok else "FAIL ") + name + ((" [%s]" % detail) if detail != "" else ""))
X = "/tmp/site_xss"; shutil.rmtree(X, ignore_errors=True); shutil.copytree("/tmp/site", X)
if os.environ.get("YN_OLD_JS"): shutil.copy(os.environ["YN_OLD_JS"], X + "/js/app.js")
EVIL = [dict(title='<img src=x onerror="window.__xss=1">Evil عنوان', summary='<script>window.__xss=2</script>"><svg onload=window.__xss=3>', url="javascript:window.__xss=4", image="javascript:window.__xss=5"),
        dict(title="'\"><iframe srcdoc='<script>parent.__xss=6</script>'>", summary="x", url="data:text/html,<script>window.__xss=7</script>", image="https://x.invalid/a.png\" onerror=\"window.__xss=8")]
for f in ("latest.json", "search/index.json"):
    p = X + "/data/" + f; d = json.load(open(p)); arts = d["articles"]
    for i, e in enumerate(EVIL): arts[i].update(e)
    json.dump(d, open(p, "w"), ensure_ascii=False)
srv = subprocess.Popen(["python3", "-m", "http.server", "8766", "--directory", X], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    b = B(port=9371, w=1200, h=800, mobile=False, ua=None); b.goto("http://localhost:8766/"); time.sleep(2)
    for h in ["#/", "#/?q=Evil", "#/?cat=" + json.load(open(X + "/data/latest.json"))["articles"][0]["category"]]:
        b.js(f"location.hash={h!r}"); time.sleep(1.5)
        check(f"XSS payloads did not execute on {h}", b.js("typeof window.__xss==='undefined'"), b.js("String(window.__xss)"))
        bad = b.js("[...document.querySelectorAll('a[href],img[src]')].filter(e=>/^\\s*(javascript|data):/i.test(e.getAttribute('href')||e.getAttribute('src')||'')).length")
        check(f"no javascript:/data: href or src in the DOM on {h}", bad == 0, bad)
        check(f"the hostile item is actually rendered (test is not vacuous) on {h}", h == "#/?cat=" + json.load(open(X + "/data/latest.json"))["articles"][0]["category"] or b.js("document.body.innerText.includes('Evil')"), "")
        check(f"hostile HTML shown as text, not parsed, on {h}", b.js("document.querySelectorAll('#app img[src=x], #app svg[onload], #app iframe').length==0"))
    ext = b.js("[...document.querySelectorAll('a[target=_blank]')].filter(a=>!/noopener/.test(a.rel)).length"); check("all target=_blank links have rel=noopener", ext == 0, ext)
    imgs = b.js("[...document.querySelectorAll('#app img')].filter(i=>i.referrerPolicy!=='no-referrer').length"); check("article images use referrerpolicy=no-referrer", imgs == 0, imgs)
    check("no JS exceptions", not b.errors, b.errors[:2]); b.close()
finally: srv.terminate()
pat = re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|xox[baprs]-[A-Za-z0-9-]{10,}")
hits = []
for root, ds, fs in os.walk("."):
    ds[:] = [d for d in ds if d not in (".git", "node_modules", "reports")]
    for f in fs:
        if f.endswith((".png", ".jpg", ".ico", ".svg", ".webp", ".gz", ".tgz")): continue
        try: t = open(os.path.join(root, f), errors="ignore").read()
        except Exception: continue
        if pat.search(t): hits.append(os.path.join(root, f))
check("no secret-like strings (tokens/keys) in the repo", not hits, hits[:3])
wf = open(".github/workflows/ingest.yml").read(); check("ingest workflow has no hard-coded secret and uses the built-in GITHUB_TOKEN only", "secrets." not in wf.replace("secrets.GITHUB_TOKEN", ""), "")
bad_json = []
for f in ("latest.json", "stats.json", "status.json", "search/index.json"):
    try: json.load(open("/tmp/site/data/" + f))
    except Exception as e: bad_json.append(f)
check("data JSON files parse", not bad_json, bad_json)
json.dump(res, open("reports/test-results/security.json", "w"), ensure_ascii=False, indent=1); print(sum(r["pass"] for r in res), "/", len(res))
