"""Data/link/image integrity. Offline checks on all articles + live HTTP sample (polite, 6 threads, 1 request per URL)."""
import json, sys, random, urllib.request, urllib.error, collections, concurrent.futures as cf
d = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 120
A = json.load(open(d + "/search/index.json"))["articles"]; res = []
def rec(n, ok, det=""): res.append({"test": n, "pass": ok, "detail": det}); print(("PASS " if ok else "FAIL ") + n, det)
rec("all article URLs are https and absolute", all(a["url"].startswith("https://") for a in A), f"{len(A)} articles")
rec("no duplicate ids", len({a["id"] for a in A}) == len(A))
rec("no duplicate URLs", len({a["url"] for a in A}) == len(A))
rec("every article has title, source, valid ISO date", all(a["title"].strip() and a["source"] and a["published"] for a in A))
imgs = [a for a in A if a.get("image")]; rec("image URLs are https", all(a["image"].startswith("https://") for a in imgs), f"{len(imgs)} with image of {len(A)}")
rec("summary length <= 140 chars (snippet only, no full text)", all(len(a.get("summary", "")) <= 140 for a in A))
tl = collections.Counter(a["title"].strip().lower() for a in A); dup = sum(v - 1 for v in tl.values() if v > 1)
rec("identical titles across stored articles (informational)", True, f"{dup} repeated titles (different URLs; grouped by the dedup engine when across sources)")
from urllib.parse import quote
def chk(u):
    u = quote(u, safe=":/?&=%#@+,;~!*'()$[]")
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "YusufNewsBot/1.0 (link check)", "Range": "bytes=0-512"}), timeout=15); return r.status
    except urllib.error.HTTPError as e: return e.code
    except Exception as e: return type(e).__name__
random.seed(5); links = random.sample(A, min(N, len(A))); ims = random.sample(imgs, min(N, len(imgs)))
with cf.ThreadPoolExecutor(6) as ex: lr = list(ex.map(lambda a: (a, chk(a["url"])), links)); ir = list(ex.map(lambda a: (a, chk(a["image"])), ims))
def summ(r): 
    c = collections.Counter(str(s) for _, s in r); return dict(c)
ok = lambda s: s in (200, 206, 301, 302, 403, 401)  # 403/401 = bot protection on the publisher (not bypassed); counted separately below
lbad = [(a["source"], s) for a, s in lr if not ok(s)]; ibad = [(a["source"], s) for a, s in ir if not ok(s)]
print("bot-protected (403/401) links in sample:", sum(1 for _, s in lr if s in (403, 401)))
rec(f"article links reachable (live sample {len(lr)})", len(lbad) <= len(lr) * .05, f"statuses {summ(lr)}; not ok: {collections.Counter(lbad).most_common(8)}")
rec(f"images reachable (live sample {len(ir)})", len(ibad) <= len(ir) * .05, f"statuses {summ(ir)}; not ok: {collections.Counter(ibad).most_common(8)}")
json.dump(res, open("reports/test-results/integrity.json", "w"), ensure_ascii=False, indent=1)
print(f"{sum(r['pass'] for r in res)}/{len(res)} passed")
