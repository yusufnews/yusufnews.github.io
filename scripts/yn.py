"""Yusuf News core: parsing, validation, merge, shards, safety gate. Stdlib only."""
import json, re, os, html, hashlib, time, shutil, datetime as dt
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

UTC = dt.timezone.utc
AR_M = {"يناير":1,"فبراير":2,"مارس":3,"أبريل":4,"ابريل":4,"مايو":5,"يونيو":6,"يوليو":7,"أغسطس":8,"اغسطس":8,"سبتمبر":9,"أكتوبر":10,"اكتوبر":10,"نوفمبر":11,"ديسمبر":12}

def clean(t):
    t = re.sub(r"<[^>]+>", " ", html.unescape(t or ""))
    return re.sub(r"\s+", " ", t).strip()

def parse_date(s, local_tz=None):
    """Return aware UTC datetime or None. Never guesses. local_tz: source labels local clock time with a wrong zone (e.g. GMT); reinterpret the clock reading in that zone."""
    if not s or not s.strip(): return None
    s = s.strip()
    m = re.search(r"(\d{1,2})\s+(\S+)\s+(\d{4})\s+(\d{1,2}):(\d{2})\s*([صم])", s)
    if m and m.group(2) in AR_M:
        from zoneinfo import ZoneInfo
        h = int(m.group(4)) % 12 + (12 if m.group(6) == "م" else 0)
        try:
            return dt.datetime(int(m.group(3)), AR_M[m.group(2)], int(m.group(1)), h, int(m.group(5)), tzinfo=ZoneInfo("Africa/Cairo")).astimezone(UTC)
        except ValueError: return None
    try:
        d = parsedate_to_datetime(s)
        if d.tzinfo is None: return None   # no timezone = ambiguous, reject
        if local_tz:
            from zoneinfo import ZoneInfo
            d = d.replace(tzinfo=ZoneInfo(local_tz))
        return d.astimezone(UTC)
    except Exception: pass
    try:
        d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        if d.tzinfo is None: return None
        return d.astimezone(UTC)
    except Exception: return None

def norm_url(u):
    p = urlsplit(u.strip())
    q = [(k, v) for k, v in parse_qsl(p.query) if not k.startswith(("utm_", "fbclid"))]
    return urlunsplit((p.scheme, p.netloc.lower(), p.path.rstrip("/"), urlencode(q), ""))

def item_id(url): return hashlib.sha1(norm_url(url).encode()).hexdigest()[:12]

def classify(text, cats):
    low = text.lower()
    def hit(k):
        k = k.lower()
        return (re.search(r"(?<![a-z])" + re.escape(k) + r"(?![a-z])", low) is not None) if k.isascii() else k in low
    by = {c["id"]: c for c in cats["categories"]}
    for cid in cats["order_for_matching"]:
        if any(hit(k) for k in by[cid].get("kw", [])): return cid
    return "general"

def validate_item(a, now, max_age_days):
    """Returns (ok, reason)."""
    if not isinstance(a, dict): return False, "not_object"
    if not (a.get("title") or "").strip(): return False, "empty_title"
    u = a.get("url") or ""
    if not u.startswith("https://") and not u.startswith("http://"): return False, "bad_link"
    if urlsplit(u).netloc == "": return False, "bad_link"
    d = parse_date(a.get("published") or "")
    if d is None: return False, "bad_date"
    if d > now + dt.timedelta(hours=1): return False, "future_date"
    if d < now - dt.timedelta(days=max_age_days): return False, "too_old"
    return True, ""

def trim_xml(b):
    for end in (b"</rss>", b"</feed>", b"</rdf:RDF>"):
        i = b.rfind(end)
        if i != -1: return b[:i + len(end)]
    return b

def parse_feed(raw, src, cats, now, settings):
    """Parse feed bytes into (valid_items, reject_counts). Raises on unparsable XML."""
    root = ET.fromstring(trim_xml(raw))
    items, rej = [], {}
    for it in root.iter():
        if it.tag.split('}')[-1] not in ("item", "entry"): continue
        def g(*names):
            for n in names:
                for c in it:
                    if c.tag.split('}')[-1] == n: return c
            return None
        t, l = g("title"), g("link")
        link = ((l.text or l.get("href") or "") if l is not None else "").strip()
        d = g("pubDate", "published", "updated", "date")
        s = g("description", "summary")
        title = clean(t.text if t is not None else "")
        snippet = clean(s.text if s is not None else "")[:settings["summary_max"]]
        pub = parse_date(d.text, src.get("date_tz")) if d is not None and d.text else None
        img = None
        for c in it:
            if c.tag.split('}')[-1] in ("enclosure", "thumbnail", "content") and (c.get("url") or "").startswith("https://") and "image" in (c.get("type") or "image"):
                img = c.get("url"); break
        a = dict(id=item_id(link) if link else "", title=title, url=link, source=src["id"],
                 published=pub.isoformat() if pub else "", lang=src["lang"], country=src["country"],
                 category=src.get("default_category") or classify(title + " " + snippet, cats), summary=snippet if snippet != title else "")
        if img: a["image"] = img
        ok, why = validate_item(a, now, settings["max_item_age_days"])
        if ok: items.append(a)
        else: rej[why] = rej.get(why, 0) + 1
    return items, rej

def merge(existing, new_items, now_iso):
    """existing: {id: article}. Add new, update nothing already stored except keep original collected time. Never deletes."""
    out = dict(existing); added = 0
    for a in new_items:
        if a["id"] in out: continue
        a = dict(a); a["collected"] = now_iso; out[a["id"]] = a; added += 1
    return out, added

def prune(arts, now, days):
    cut = (now - dt.timedelta(days=days)).isoformat()
    kept = {k: v for k, v in arts.items() if v["published"] >= cut}
    return kept, len(arts) - len(kept)

def group_recent(arts, days=3):
    AN = lambda x: re.sub(r"[\u064B-\u065F\u0640]", "", x).replace("أ","ا").replace("إ","ا").replace("آ","ا").replace("ى","ي").replace("ة","ه")
    STOP = set("في من على الى عن مع هذا هذه the a an of to in on for and at is as by with".split())
    lst = sorted(arts.values(), key=lambda a: a["published"], reverse=True)
    newest = lst[0]["published"] if lst else ""
    cut = (dt.datetime.fromisoformat(newest) - dt.timedelta(days=days)).isoformat() if newest else ""
    lst = [a for a in lst if a["published"] >= cut]
    toks = [{w for w in re.findall(r"\w+", AN(a["title"].lower())) if len(w) > 2 and w not in STOP} for a in lst]
    parent = list(range(len(lst)))
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for i in range(len(lst)):
        for j in range(i):
            if lst[i]["source"] == lst[j]["source"] or lst[i]["lang"] != lst[j]["lang"]: continue
            if len(toks[i]) < 4 or len(toks[j]) < 4: continue
            if len(toks[i] & toks[j]) / len(toks[i] | toks[j]) >= 0.6: parent[find(i)] = find(j)
    comp = {}
    for i in range(len(lst)): comp.setdefault(find(i), []).append(i)
    for a in arts.values(): a.pop("group", None)
    n = 0
    for m in comp.values():
        if len(m) < 2: continue
        gid = "g" + hashlib.sha1("".join(sorted(lst[i]["id"] for i in m)).encode()).hexdigest()[:8]
        for i in m: arts[lst[i]["id"]]["group"] = gid
        n += 1
    return n

def sha256(b): return hashlib.sha256(b).hexdigest()

def dumps(o): return json.dumps(o, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")

def build_files(arts, sources, cats, settings, status, now):
    """Return {relpath: bytes} for the whole data tree except manifest."""
    srt = sorted(arts.values(), key=lambda a: (a["published"], a["id"]), reverse=True)
    f = {}
    f["sources.json"] = dumps({"sources": {s["id"]: {k: s[k] for k in ("name_ar","name_en","site","country","lang","type","enabled") if k in s} | ({"status": s["status"]} if "status" in s else {}) for s in sources}})
    f["categories.json"] = dumps({"categories": [{k: c[k] for k in ("id","ar","en")} for c in cats["categories"]]})
    f["countries.json"] = dumps(settings["countries"])
    f["settings.json"] = dumps({k: settings[k] for k in ("schema_version","retention_days","latest_size","feed_size","search_days")})
    f["status.json"] = dumps(status)
    f["latest.json"] = dumps({"articles": srt[:settings["latest_size"]]})
    for c in cats["categories"]:
        f[f"feeds/category-{c['id']}.json"] = dumps({"articles": [a for a in srt if a["category"] == c["id"]][:settings["feed_size"]]})
    for k in settings["countries"]:
        f[f"feeds/country-{k}.json"] = dumps({"articles": [a for a in srt if a["country"] == k][:settings["feed_size"]]})
    byday = {}
    for a in srt: byday.setdefault(a["published"][:10], []).append(a)
    for d, l in byday.items(): f[f"days/{d}.json"] = dumps({"date": d, "articles": l})
    cut = (now - dt.timedelta(days=settings["search_days"])).isoformat()
    f["search/recent.json"] = dumps({"articles": [{k: a[k] for k in ("id","title","url","source","published","country","category","lang")} for a in srt if a["published"] >= cut]})
    return f

class GateError(Exception): pass

def write_tree(files, root, now_iso, schema_version, counts):
    for rel, b in files.items():
        p = os.path.join(root, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(b)
    man = {"schema_version": schema_version, "generated": now_iso, "counts": counts,
           "files": {rel: {"sha256": sha256(b), "bytes": len(b)} for rel, b in sorted(files.items())}}
    open(os.path.join(root, "manifest.json"), "wb").write(dumps(man))
    return man

def verify_tree(root):
    """Re-read everything from disk: JSON parses, hashes match, items valid shape. Returns list of problems."""
    probs = []
    try: man = json.load(open(os.path.join(root, "manifest.json"), encoding="utf-8"))
    except Exception as e: return ["manifest unreadable: %s" % type(e).__name__]
    for rel, meta in man["files"].items():
        p = os.path.join(root, rel)
        try: b = open(p, "rb").read()
        except Exception: probs.append("missing " + rel); continue
        if sha256(b) != meta["sha256"]: probs.append("hash mismatch " + rel); continue
        try: j = json.loads(b)
        except Exception: probs.append("bad json " + rel); continue
        for a in (j.get("articles") or []):
            if not (a.get("id") and a.get("title") and a.get("url") and a.get("published") and parse_date(a["published"])):
                probs.append("invalid item in " + rel); break
    return probs

def load_existing(root):
    arts = {}
    d = os.path.join(root, "days")
    if os.path.isdir(d):
        for fn in sorted(os.listdir(d)):
            for a in json.load(open(os.path.join(d, fn), encoding="utf-8"))["articles"]: arts[a["id"]] = a
    return arts

def gate(old_arts, new_arts, statuses, enabled_count, settings, pruned_ids):
    fails = []
    ok = sum(1 for s in statuses if s["ok"])
    if enabled_count and ok / enabled_count < settings["gate"]["min_ok_source_ratio"]:
        fails.append(f"only {ok}/{enabled_count} sources succeeded")
    if not settings["gate"]["allow_article_loss"]:
        lost = [i for i in old_arts if i not in new_arts and i not in pruned_ids]
        if lost: fails.append(f"{len(lost)} existing articles would be lost")
    return fails

def swap(staging, live):
    """Replace contents of live (except .git) with staging contents; restore old on failure."""
    os.makedirs(live, exist_ok=True)
    prev = live.rstrip("/") + ".prev"
    if os.path.exists(prev): shutil.rmtree(prev)
    os.makedirs(prev)
    moved = []
    try:
        for n in os.listdir(live):
            if n == ".git": continue
            os.rename(os.path.join(live, n), os.path.join(prev, n)); moved.append(n)
        for n in os.listdir(staging):
            os.rename(os.path.join(staging, n), os.path.join(live, n))
    except Exception:
        for n in os.listdir(live):
            if n != ".git":
                p = os.path.join(live, n); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
        for n in moved: os.rename(os.path.join(prev, n), os.path.join(live, n))
        raise
    shutil.rmtree(prev); shutil.rmtree(staging, ignore_errors=True)
