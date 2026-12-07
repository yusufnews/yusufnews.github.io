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

_AR_D = re.compile(r"[\u064B-\u065F\u0670\u0640]")
def norm(t):
    """Lowercase and fold Arabic spelling variants so keywords match regardless of hamza/taa/yaa forms."""
    t = _AR_D.sub("", (t or "").lower())
    return t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")

import functools
@functools.lru_cache(maxsize=None)
def _wre(k): return re.compile(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])")

def _hit(k, hay):
    """k and hay are already normalized. ASCII keywords match whole words; Arabic ones match as substrings."""
    if k.isascii(): return _wre(k).search(hay) is not None
    if " " in k: return k in hay
    return _are(k).search(hay) is not None   # single Arabic word: token match with clitic prefix/suffix (not a bare substring: 'اكس' in 'باكستان', 'ايفون' in 'تايفون')

@functools.lru_cache(maxsize=None)
def _are(k):
    pre = "|".join(sorted((p for p in _PRE if p), key=len, reverse=True)); suf = "|".join(sorted((x for x in _SUF if x), key=len, reverse=True))
    return re.compile(r"(?<![\u0600-\u06FF])(?:(?:" + pre + r")?)" + re.escape(k) + r"(?:(?:" + suf + r")?)(?![\u0600-\u06FF])")

def classify(text, cats, title=None):
    return classify_scored(text, cats, title)[0]

def classify_scored(text, cats, title=None):
    """Score-based: a keyword in the title counts 3, in the snippet 1; a category needs score >= 3
    (one title hit or three snippet hits) so a stray word in a summary cannot decide the section.
    Ties go to the earlier category in order_for_matching. Nothing reaching the threshold -> fallback category."""
    low = norm(text); title_low = norm(title) if title is not None else low
    by = {c["id"]: c for c in cats["categories"]}
    best, best_s = cats.get("fallback", "misc"), 2
    for cid in cats["order_for_matching"]:
        c = by[cid]
        if any(_hit(n, title_low) for n in c.get("neg", [])): continue      # a context phrase that rules this category out (e.g. 'مشروبات الطاقة' is not energy)
        kws = c.get("kw", [])
        score = 3 * sum(1 for k in kws if _hit(k, title_low))
        if title is not None: score += sum(1 for k in kws if _hit(k, low) and not _hit(k, title_low))
        score += 6 * sum(1 for k in c.get("strong", []) if _hit(k, title_low))   # whole phrases/terms that decide the section by themselves
        if score > best_s: best, best_s = cid, score
    return best, best_s

_PRE = {"", "ال", "و", "ب", "ل", "ف", "ك", "وال", "بال", "لل", "فال", "كال", "ول", "وب", "في", "من"}
_SUF = {"", "ي", "يه", "ين", "ون", "ه", "ها", "ات", "ان", "ا", "يا"}
def _find_kw(k, low, toks):
    """Position of keyword k (normalized) in low, or -1. ASCII: whole word. Arabic single word: a token with an
    optional clitic prefix/suffix (so 'مصر' does not match 'مصرف'). Arabic phrase: substring."""
    if k.isascii():
        m = _wre(k).search(low); return m.start() if m else -1
    if " " in k: return low.find(k)
    for pos, tok in toks:
        i = tok.find(k)
        if i >= 0 and tok[:i] in _PRE and tok[i + len(k):] in _SUF: return pos
    return -1

def detect_countries(title, summary, src_country, ctab, limit=2):
    """Countries the text is about (by keyword, earliest mention first, title before summary).
    No mention -> the source's own country (EG, SA) or International. Always returns at least one id."""
    found = []
    for text in (title, summary):
        low = norm(text); toks = [(m.start(), m.group()) for m in re.finditer(r"\w+", low)]; pos = []
        for c in ctab["countries"]:
            hits = [h for h in (_find_kw(k, low, toks) for k in c.get("kw", [])) if h >= 0]
            if hits: pos.append((min(hits), c["id"]))
        for _, cid in sorted(pos):
            if cid not in found: found.append(cid)
    found = [c for c in found if c != "OTHER"] + [c for c in found if c == "OTHER"]   # a named Arab country outranks the generic bucket
    if found: return found[:limit]
    return [ctab.get("source_map", {}).get(src_country, src_country)]

_SEG = {"opinion": ("opinion", "opinions", "comment", "commentisfree", "column", "columns", "editorial", "رأي", "الراي", "مقالات", "كتاب", "اراء", "آراء"),
        "analysis": ("analysis", "explainer", "explainers", "تحليل", "تحليلات", "تقارير", "in-depth"),
        "interview": ("interview", "interviews", "حوار", "حوارات", "مقابلة", "مقابلات", "q-and-a"),
        "breaking": ("breaking", "breaking-news", "عاجل", "عاجل-الان", "flash")}
_VID = ("video", "videos", "فيديو", "watch", "فيديوهات", "video-news")

def content_signals(url, title, tags, media_types, src):
    """Content types provable from the feed itself: URL section, feed category tags, title marker, media type, source kind.
    Returns (types, has_video). 'regular' only means no special marker was found; it is not a claim."""
    from urllib.parse import unquote
    segs = [x.lower() for x in unquote(urlsplit(url).path).split("/") if x]
    tg = [norm(x) for x in (tags or [])]; ttl = (title or "").strip()
    ct = []
    for kind, words in _SEG.items():
        ws = {norm(w) for w in words}
        if any(norm(sg) in ws for sg in segs) or any(t in ws for t in tg): ct.append(kind)
    if re.match(r"^\s*(عاجل|breaking( news)?)\s*[:|\-–]", ttl, re.I) and "breaking" not in ct: ct.append("breaking")
    if re.match(r"^\s*(interview|حوار|مقابلة)\s*[:|\-–]", ttl, re.I) and "interview" not in ct: ct.append("interview")
    if re.match(r"^\s*(opinion|رأي)\s*[:|\-–]", ttl, re.I) and "opinion" not in ct: ct.append("opinion")
    if src.get("official"): ct.append("official")
    vid = any(m.startswith("video/") or m == "video" for m in (media_types or [])) or any(sg in _VID for sg in segs)
    return (ct or ["regular"]), bool(vid)

_URLSEC = None
def url_section(url, source):
    """Publisher's own section from the URL path (config/url_sections.json), or None. Ignored when the file is absent."""
    global _URLSEC
    if _URLSEC is None:
        try: _URLSEC = json.load(open(os.path.join(os.path.dirname(__file__), "..", "config", "url_sections.json"), encoding="utf-8"))
        except Exception: _URLSEC = {}
    m = _URLSEC.get(source) if _URLSEC.get("_enabled") else None
    if not m: return None
    from urllib.parse import urlsplit, unquote
    seg = [x for x in unquote(urlsplit(url).path).split("/") if x]
    return m.get(seg[0]) if seg else None

URL_CONFLICT_SCORE = 6   # content evidence this strong (a 'strong' phrase, or two title keywords) outranks the publisher's URL section
def trusted_category(a, cats):
    """Keyword category, overridden by the publisher's URL section only when the content does not strongly contradict it."""
    k, sc = classify_scored(a["title"] + " " + (a.get("summary") or ""), cats, title=a["title"])
    u = url_section(a.get("url", ""), a.get("source", ""))
    if u and not (k != u and k != cats.get("fallback", "misc") and sc >= URL_CONFLICT_SCORE): return u
    return k

def enrich(a, src, cats, ctab):
    """Derived fields from stored article fields + source config. Pure and repeatable, so taxonomy changes re-apply to old items."""
    force = src.get("force_category") if src else None
    c = force or trusted_category(a, cats)
    if c == cats.get("fallback", "misc") and src and src.get("default_category"): c = src["default_category"]
    a["category"] = c
    a["ctry"] = detect_countries(a["title"], a.get("summary") or "", a.get("country", ""), ctab)
    if "ct" not in a or "v" not in a:
        ct, v = content_signals(a["url"], a["title"], [], [], src or {})
        a.setdefault("ct", ct)
        if v: a["v"] = 1
    elif src and src.get("official") and "official" not in a["ct"]:
        a["ct"] = [x for x in a["ct"] if x != "regular"] + ["official"]
    return a

# ---- Arabic-only gate (Yusuf 2026-12-07 20:24). Script-based detection on the ACTUAL title and summary, never on source/country labels.
_AR = re.compile(r"[\u0621-\u063A\u0641-\u064A\u0671-\u06D3]")           # Arabic-script letters (no digits/diacritics)
_NON_AR_SCRIPT = re.compile(r"[\u067E\u0686\u0698\u06AF\u06A9\u06CC\u0679\u0688\u0691\u06BA\u06D2\u06BE]")   # Persian/Urdu-only letters: pe che zhe gaf keheh farsi-yeh ttheh ddal rreh noon-ghunna yeh-barree heh-doachashmee
_LAT = re.compile(r"[A-Za-z\u00C0-\u024F]")
_OTHER = re.compile(r"[\u0400-\u04FF\u0370-\u03FF\u0590-\u05FF\u0900-\u0DFF\u0E00-\u0E7F\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]")
_URL = re.compile(r"https?://\S+|www\.\S+")
def arabic_check(title, summary=""):
    """Returns (ok, reason). Title must be Arabic; summary (if any) must not be mostly foreign. Mixed text with a foreign main part is rejected.
    Brand names/acronyms in Latin letters inside an Arabic sentence are fine (ratio rule)."""
    def stats(t):
        t = _URL.sub(" ", t or ""); ar = len(_AR.findall(t)); la = len(_LAT.findall(t)); ot = len(_OTHER.findall(t)); fa = len(_NON_AR_SCRIPT.findall(t))
        return ar, la, ot, fa
    ar, la, ot, fa = stats(title)
    if ar < 6: return False, "title_not_arabic"
    if ot: return False, "title_other_script"
    if fa >= 2: return False, "title_persian_urdu"
    if ar < 0.7 * (ar + la): return False, "title_mixed_foreign"
    if summary:
        ar2, la2, ot2, fa2 = stats(summary)
        if ar2 + la2 + ot2 >= 25 and (ot2 or fa2 >= 3 or ar2 < 0.6 * (ar2 + la2)): return False, "summary_not_arabic"
    return True, ""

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
    ok, why = arabic_check(a.get("title"), a.get("summary"))
    if not ok: return False, "lang_" + why
    return True, ""

def trim_xml(b):
    for end in (b"</rss>", b"</feed>", b"</rdf:RDF>"):
        i = b.rfind(end)
        if i != -1: return b[:i + len(end)]
    return b

def parse_feed(raw, src, cats, now, settings, ctab=None):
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
        img = None; media = []; tags = []
        for c in it:
            ln = c.tag.split('}')[-1]
            if ln == "category" and c.text and len(tags) < 8: tags.append(clean(c.text))
            if ln in ("enclosure", "thumbnail", "content"):
                ty = (c.get("type") or c.get("medium") or "").lower()
                if ty: media.append(ty)
                if img is None and (c.get("url") or "").startswith("https://") and "image" in (ty or "image") and not ty.startswith("video"): img = c.get("url")
        a = dict(id=item_id(link) if link else "", title=title, url=link, source=src["id"],
                 published=pub.isoformat() if pub else "", lang=src["lang"], country=src["country"], summary=snippet if snippet != title else "")
        if img: a["image"] = img
        if ctab is not None and a["id"] and title:
            ct, v = content_signals(link, title, tags, media, src)
            a["ct"] = ct
            if v: a["v"] = 1
            enrich(a, src, cats, ctab)
        else: a["category"] = src.get("default_category") or classify(title + " " + snippet, cats, title=title)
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

SRC_KEYS = ("name_ar", "name_en", "site", "country", "lang", "type", "enabled", "official", "status", "terms_status", "terms_url")
def build_files(arts, sources, cats, settings, status, now, ctab):
    """Return {relpath: bytes} for the whole data tree except manifest."""
    srt = sorted(arts.values(), key=lambda a: (a["published"], a["id"]), reverse=True)
    f = {}
    f["sources.json"] = dumps({"sources": {s["id"]: {k: s[k] for k in SRC_KEYS if k in s} for s in sources}})
    f["categories.json"] = dumps({"categories": [{k: c[k] for k in ("id", "ar", "en")} for c in cats["categories"]]})
    f["countries.json"] = dumps({"countries": [{k: c[k] for k in ("id", "ar", "en")} for c in ctab["countries"]]})
    f["settings.json"] = dumps({k: settings[k] for k in ("schema_version", "retention_days", "latest_size", "feed_size", "search_days", "search_max_items")})
    gr = {}
    for a in srt:
        if a.get("group"): gr.setdefault(a["group"], []).append(a)
    f["groups.json"] = dumps({"groups": {g: {"ids": [x["id"] for x in l], "sources": sorted({x["source"] for x in l}), "latest": l[0]["published"]} for g, l in gr.items()}})
    f["latest.json"] = dumps({"articles": srt[:settings["latest_size"]]})
    for c in cats["categories"]:
        f[f"feeds/category-{c['id']}.json"] = dumps({"articles": [a for a in srt if a["category"] == c["id"]][:settings["feed_size"]]})
    for c in ctab["countries"]:
        f[f"feeds/country-{c['id']}.json"] = dumps({"articles": [a for a in srt if c["id"] in a["ctry"]][:settings["feed_size"]]})
    byday = {}
    for a in srt: byday.setdefault(a["published"][:10], []).append(a)
    for d, l in byday.items(): f[f"days/{d}.json"] = dumps({"date": d, "articles": l})
    # Option B (approved 2026-12-07): the index holds only the newest items, bounded by days AND count; older news is searched through the per-day files on demand.
    cut = (now - dt.timedelta(days=settings["search_days"])).isoformat()
    keep = ("id", "title", "url", "source", "published", "country", "ctry", "category", "lang", "image", "group", "ct", "v")
    rec = [a for a in srt if a["published"] >= cut][:settings.get("search_max_items", 10**9)]
    frm = rec[-1]["published"] if rec else cut
    f["search/index.json"] = dumps({"from": frm, "articles": [{**{k: a[k] for k in keep if k in a}, **({"summary": a["summary"][:140]} if a.get("summary") else {})} for a in rec]})
    # real aggregate numbers for the dashboard (computed here, never typed in)
    h24 = (now - dt.timedelta(hours=24)).isoformat()
    f["stats.json"] = dumps({"generated": now.isoformat(), "total": len(srt), "last24h": sum(1 for a in srt if a["published"] >= h24),
        "by_category": {c["id"]: sum(1 for a in srt if a["category"] == c["id"]) for c in cats["categories"]},
        "by_country": {c["id"]: sum(1 for a in srt if c["id"] in a["ctry"]) for c in ctab["countries"]},
        "by_source": {s["id"]: sum(1 for a in srt if a["source"] == s["id"]) for s in sources if s.get("enabled")},
        "groups": len(gr), "with_image": sum(1 for a in srt if a.get("image")), "with_video": sum(1 for a in srt if a.get("v"))})
    f["status.json"] = b""   # placeholder, rewritten once the other files are sized
    f["status.json"] = dumps(dict(status, data_bytes_estimate=sum(len(v) for v in f.values()), pages_limit_bytes=1000000000))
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
