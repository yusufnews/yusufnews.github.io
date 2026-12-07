"""Source probe: one polite request per candidate feed + robots.txt check with our UA. Usage: probe_sources.py [candidates.json] [out.json]. No data is stored."""
import json, sys, time, urllib.request, urllib.robotparser, urllib.error, concurrent.futures as cf
from urllib.parse import urlsplit
sys.path.insert(0, __file__.rsplit("/", 1)[0]); import yn
UA = "YusufNewsBot/0.1 (+https://yusufnews.github.io)"
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/xml;q=0.9, */*;q=0.5"})
    r = urllib.request.urlopen(req, timeout=20); return r.status, r.headers.get("Content-Type", ""), r.read(3_000_000)
def probe(c):
    sid, name, country, lang, url = c; out = dict(id=sid, name=name, country=country, lang=lang, url=url)
    p = urlsplit(url)
    try:
        _, _, rb = get(f"{p.scheme}://{p.netloc}/robots.txt"); rp = urllib.robotparser.RobotFileParser(); rp.parse(rb.decode("utf-8", "ignore").splitlines())
        out["robots"] = "allowed" if rp.can_fetch(UA, url) else "DISALLOWED"
    except urllib.error.HTTPError as e: out["robots"] = "none(%s)" % e.code
    except Exception as e: out["robots"] = "unreadable(%s)" % type(e).__name__
    if out["robots"] == "DISALLOWED": out["result"] = "skipped_robots"; return out
    time.sleep(1)
    try:
        st, ct, raw = get(url); out.update(http=st, ctype=ct.split(";")[0], bytes=len(raw))
        try:
            import xml.etree.ElementTree as ET
            root = ET.fromstring(yn.trim_xml(raw)); items = [i for i in root.iter() if i.tag.split("}")[-1] in ("item", "entry")]
            out["items"] = len(items)
            def t(i, names): 
                for ch in i:
                    if ch.tag.split("}")[-1] in names and (ch.text or ch.attrib.get("href")): return True
                return False
            out["with_date"] = sum(1 for i in items if t(i, ("pubDate", "published", "updated", "date")))
            out["with_image"] = sum(1 for i in items if any(ch.tag.split("}")[-1] in ("enclosure", "thumbnail", "content") for ch in i.iter()))
            out["result"] = "ok" if items else "empty"
        except Exception as e: out["result"] = "parse_error"; out["head"] = raw[:80].decode("latin-1", "replace").replace("\n", " ")
    except urllib.error.HTTPError as e: out["http"] = e.code; out["result"] = "blocked" if e.code in (401, 403, 429) else "http_%s" % e.code
    except Exception as e: out["result"] = "error:%s" % type(e).__name__
    return out
if __name__ == "__main__":
    cands = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "config/candidates.json"))
    with cf.ThreadPoolExecutor(6) as ex: res = list(ex.map(probe, cands))
    json.dump(res, open(sys.argv[2] if len(sys.argv) > 2 else "reports/probe.json", "w"), ensure_ascii=False, indent=1)
    for r in res: print(f"{r['id']:16} {r['result']:14} http={r.get('http','-')} items={r.get('items','-')} date={r.get('with_date','-')} img={r.get('with_image','-')} robots={r['robots']}")
