import os, sys, json, shutil, tempfile, hashlib, unittest, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts")); import yn, ingest
def tg(t): return "مصدر" + "".join("أبتثجحخدذرزسشصضطظعغفقكلمنهوي"[ord(c)%28] for c in t)
NOW = dt.datetime(2026, 12, 7, 9, 0, tzinfo=dt.timezone.utc)
CFG = lambda n: json.load(open(os.path.join(ROOT, "config", n), encoding="utf-8"))
SRC = [s for s in CFG("sources.json")["sources"] if s.get("enabled")]

def rfc(d): return d.strftime("%a, %d %b %Y %H:%M:%S +0000")
def feed(n, tag, hours_ago_start=1, bad=None):
    items = []
    for i in range(n):
        d = NOW - dt.timedelta(hours=hours_ago_start + i)
        items.append(f"<item><title>{tg(tag)} خبر رقم {i} عن موضوع {i*7}</title><link>https://example.com/{tag}/{i}?utm_source=x</link><pubDate>{rfc(d)}</pubDate><description>وصف {i}</description></item>")
    if bad == "future": items.append(f"<item><title>خبر مستقبلي مزيف</title><link>https://example.com/{tag}/f</link><pubDate>{rfc(NOW+dt.timedelta(hours=5))}</pubDate></item>")
    if bad == "nodate": items.append(f"<item><title>خبر بلا تاريخ</title><link>https://example.com/{tag}/nd</link></item>")
    if bad == "badlink": items.append(f"<item><title>خبر برابط سيئ</title><link>javascript:alert(1)</link><pubDate>{rfc(NOW)}</pubDate></item>")
    return ("<?xml version='1.0'?><rss version='2.0'><channel>" + "".join(items) + "</channel></rss>").encode()

def make_fetch(failing=(), broken=(), bad=None):
    def fetch(url, ua, tries=3):
        if url.endswith("/robots.txt"): raise OSError("no robots")
        s = next(s for s in SRC if s["url"] == url)
        if s["id"] in failing: raise OSError("down")
        if s["id"] in broken: return b"<rss><channel><item><title>cut"
        return feed(5, s["id"], bad=bad)
    return fetch

def tree_hash(root):
    h = hashlib.sha256()
    for r, _, fs in sorted(os.walk(root)):
        if ".git" in r: continue
        for f in sorted(fs): h.update(os.path.join(r, f).encode()); h.update(open(os.path.join(r, f), "rb").read())
    return h.hexdigest()

class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.data = os.path.join(self.tmp, "data"); os.makedirs(self.data)
        self.log = []
    def tearDown(self): shutil.rmtree(self.tmp, ignore_errors=True)
    def run_(self, now=NOW, **kw): return ingest.run(ROOT, self.data, now=now, fetch=make_fetch(**kw), log=self.log.append)
    def articles(self): return yn.load_existing(self.data)

    # dates
    def test_dates(self):
        self.assertEqual(yn.parse_date("Mon, 07 Dec 2026 10:00:00 +0300"), dt.datetime(2026,12,7,7,0,tzinfo=dt.timezone.utc))
        self.assertEqual(yn.parse_date("2026-12-07T10:00:00Z"), dt.datetime(2026,12,7,10,0,tzinfo=dt.timezone.utc))
        self.assertEqual(yn.parse_date("الإثنين، 07 ديسمبر 2026 10:29 ص"), dt.datetime(2026,12,7,8,29,tzinfo=dt.timezone.utc))
        self.assertEqual(yn.parse_date("الإثنين، 07 ديسمبر 2026 01:05 م"), dt.datetime(2026,12,7,11,5,tzinfo=dt.timezone.utc))
        self.assertEqual(yn.parse_date("Mon, 07 Dec 2026 11:00:00 GMT", "Asia/Riyadh"), dt.datetime(2026,12,7,8,0,tzinfo=dt.timezone.utc))
        for bad in ("", "garbage", "2026-12-07T10:00:00", "32 ديسمبر 2026 10:00 ص", None): self.assertIsNone(yn.parse_date(bad))
    def test_validate(self):
        base = dict(title="خبر تجريبي طويل", url="https://a.com/x", published=NOW.isoformat())
        self.assertTrue(yn.validate_item(base, NOW, 30)[0])
        self.assertEqual(yn.validate_item({**base, "title": " "}, NOW, 30)[1], "empty_title")
        self.assertEqual(yn.validate_item({**base, "url": "javascript:x"}, NOW, 30)[1], "bad_link")
        self.assertEqual(yn.validate_item({**base, "published": ""}, NOW, 30)[1], "bad_date")
        self.assertEqual(yn.validate_item({**base, "published": (NOW+dt.timedelta(hours=3)).isoformat()}, NOW, 30)[1], "future_date")
        self.assertEqual(yn.validate_item({**base, "published": (NOW-dt.timedelta(days=40)).isoformat()}, NOW, 30)[1], "too_old")
    def test_url_norm_and_classify(self):
        self.assertEqual(yn.item_id("https://A.com/x/?utm_source=a"), yn.item_id("https://a.com/x"))
        cats = CFG("categories.json")
        self.assertNotEqual(yn.classify("Israeli PM said he has no choice", cats), "ai")  # 'said' must not match AI
        self.assertEqual(yn.classify("الأهلي يفوز في مباراة الدوري", cats), "sports")
        # regression: live tech page showed a counter-terrorism forum because of one stray word in the summary
        t_, sn = "مصر تستعرض تجربتها في مكافحة الإرهاب أمام منتدى عالمي بالقاهرة", "وشدد على ضرورة التصدي للتهديدات واستخدام التكنولوجيا"
        self.assertNotEqual(yn.classify(t_ + " " + sn, cats, title=t_), "tech")
        self.assertEqual(yn.classify("OpenAI launches new AI model " + "x", cats, title="OpenAI launches new AI model"), "ai")
        def C(ti, sn=""): return yn.classify(ti + " " + sn, cats, title=ti)
        # similar cases: incidental tech/finance/sport words in the summary must not decide the section
        self.assertNotEqual(C("وزير الداخلية يبحث مكافحة الإرهاب مع نظيره", "ناقش الجانبان التعاون الأمني واستخدام التكنولوجيا الحديثة والذكاء الاصطناعي"), "tech")
        self.assertEqual(C("ضبط خلية إرهابية في سيناء", "استخدمت تطبيقات مشفرة"), "security")
        self.assertNotEqual(C("مؤتمر دولي لمواجهة التطرف والإرهاب", "تعرض أحدث التقنيات"), "tech")
        self.assertEqual(C("إطلاق منصة ذكاء اصطناعي جديدة للمدارس"), "ai")
        self.assertEqual(C("Egypt hosts counter-terrorism forum", "officials discussed cyber tools and new tech"), "misc")
        self.assertEqual(C("Cyber attack hits bank systems", "software update blamed"), C("Cyber attack hits bank systems", "software update blamed"))
        self.assertEqual(C("مصر تستضيف قمة الاقتصاد", "تضمنت جلسة عن التقنية"), "economy")
        self.assertEqual(yn.classify("اجتماع في القاهرة اليوم حول التكنولوجيا", cats, title="اجتماع في القاهرة اليوم"), "misc")  # snippet-only hits are weak


    # phase 6 taxonomy
    def test_sixteen_filters_and_nineteen_countries(self):
        self.assertEqual(len(CFG("categories.json")["categories"]), 15)   # 15 sections + the "all" option in the UI = 16 choices
        self.assertEqual(len(CFG("countries.json")["countries"]), 19)
    # Classification v2 (context phrases): each rule has a positive and a negative case. Cases are real headlines seen in the 2026-12-07 manual review.
    def test_classify_context_rules(self):
        cats = CFG("categories.json")
        C = lambda t: yn.classify(t, cats, title=t)
        for t, e in [("لجنة الحكام تصنع جيلا جديدا.. معسكر لتقنية الفيديو", "sports"), ("النحاس يتباين بين شنغهاي ولندن وسط مخاوف الذكاء الاصطناعي", "economy"),
                     ("وزارة الصحة تحذر من الإفراط في مشروبات الطاقة", "health"), ("إيران تكشف موقف خامنئي من استئناف المفاوضات النووية", "politics"),
                     ("الإفتاء تستطلع هلال رجب", "misc"), ("«ناسا» تطلق أول طابعة ثلاثية الأبعاد في الفضاء", "science"), ("«الكوكب الأزرق 3»: ديفيد أتنبره", "culture"),
                     ("زيلينسكي في لندن.. حشد للدعم الدولي وتعزيز للقدرات الجوية", "politics"), ("باكستان: الاستخبارات الهندية متورطة في الهجوم", "security"),
                     ("«إكس» لمنافسة «يوتيوب» عبر الفيديوهات القصيرة", "tech"), ("أوبك تخفض إنتاج النفط", "energy"), ("أمطار رعدية وانخفاض درجات الحرارة غدا", "weather"),
                     ("يارا السكري تشوق جمهورها لمسلسل جديد", "culture")]:
            self.assertEqual(C(t), e, t)
    def test_country_detection(self):
        ct = CFG("countries.json"); D = lambda ti, sm="", sc="INT": yn.detect_countries(ti, sm, sc, ct)
        self.assertEqual(D("السيسي يستقبل وزير الخارجية القطري في القاهرة")[0], "EG")
        self.assertIn("SA", D("Saudi crown prince meets envoy"))
        self.assertEqual(D("البنك المركزي يرفع الفائدة"), ["INT"])          # no country mentioned -> source country
        self.assertEqual(D("مصرف الراجحي يعلن أرباحه", sc="SA"), ["SA"])    # 'مصرف' (bank) is not Egypt
        self.assertEqual(D("أسعار النفط", sc="EG"), ["EG"])
        self.assertEqual(D("Hamas and Israel talks in Cairo")[0], "PS")      # a named Arab country outranks the generic bucket
        self.assertEqual(D("Trump signs bill")[0], "OTHER")
        self.assertNotIn("OM", D("Amman hosts the summit"))                  # Amman is Jordan, not Oman
        self.assertEqual(D("Amman hosts the summit")[0], "JO")
        self.assertEqual(D("Oman and Kuwait sign deal")[:2], ["OM", "KW"])
    def test_content_types_only_from_evidence(self):
        S0 = {}
        self.assertEqual(yn.content_signals("https://x.com/news/a1", "Plain story", [], [], S0), (["regular"], False))
        self.assertIn("opinion", yn.content_signals("https://x.com/opinion/a1", "t", [], [], S0)[0])
        self.assertIn("opinion", yn.content_signals("https://x.com/a1", "t", ["Opinion"], [], S0)[0])
        self.assertIn("analysis", yn.content_signals("https://x.com/analysis/a1", "t", [], [], S0)[0])
        self.assertIn("interview", yn.content_signals("https://x.com/a1", "Interview: the minister", [], [], S0)[0])
        self.assertIn("breaking", yn.content_signals("https://x.com/a1", "عاجل: انفجار في المدينة", [], [], S0)[0])
        self.assertNotIn("breaking", yn.content_signals("https://x.com/a1", "Breaking down the budget", [], [], S0)[0])   # needs the marker form, not the word
        self.assertEqual(yn.content_signals("https://x.com/video/a1", "t", [], [], S0)[1], True)
        self.assertEqual(yn.content_signals("https://x.com/a1", "t", [], ["video/mp4"], S0)[1], True)
        self.assertEqual(yn.content_signals("https://x.com/a1", "t", [], ["image/jpeg"], S0)[1], False)
        self.assertIn("official", yn.content_signals("https://x.com/a1", "t", [], [], {"official": True})[0])
    def test_enrich_is_repeatable_and_forced_category(self):
        cats, ct = CFG("categories.json"), CFG("countries.json")
        a = dict(title="Fed holds rates steady", url="https://x.com/a", summary="", country="INT", source="fed")
        yn.enrich(a, {"id": "fed", "official": True, "default_category": "economy"}, cats, ct); b = json.loads(json.dumps(a))
        yn.enrich(a, {"id": "fed", "official": True, "default_category": "economy"}, cats, ct); self.assertEqual(a, b)
        self.assertEqual(a["category"], "economy"); self.assertIn("official", a["ct"])
        z = dict(title="Weekend roundup", url="https://x.com/b", summary="", country="INT", source="espn")
        yn.enrich(z, {"id": "espn", "force_category": "sports"}, cats, ct); self.assertEqual(z["category"], "sports")

    # pipeline
    def test_first_run_and_idempotent(self):
        self.assertEqual(self.run_(), 0); n = len(self.articles()); self.assertEqual(n, 5 * len(SRC))
        self.assertEqual(yn.verify_tree(self.data), [])
        self.assertEqual(self.run_(), 0); self.assertEqual(len(self.articles()), n)   # no duplicates
    def test_invalid_items_never_published(self):
        for bad in ("future", "nodate", "badlink"):
            shutil.rmtree(self.data); os.makedirs(self.data)
            self.assertEqual(self.run_(bad=bad), 0)
            titles = [a["title"] for a in self.articles().values()]
            self.assertFalse(any(t in ("خبر مستقبلي مزيف", "خبر بلا تاريخ", "خبر برابط سيئ") for t in titles), bad)
    def test_failed_source_keeps_old_items(self):
        self.run_(); before = self.articles()
        self.assertEqual(self.run_(failing=("okaz",)), 0)
        after = self.articles(); self.assertTrue(set(before) <= set(after))
        st = json.load(open(os.path.join(self.data, "status.json")))
        self.assertFalse(st["sources"]["okaz"]["ok"]); self.assertEqual(st["sources"]["okaz"]["consecutive_failures"], 1)
        self.assertTrue(st["sources"]["okaz"]["last_success"])
    def test_mass_failure_leaves_data_untouched(self):
        self.run_(); h = tree_hash(self.data)
        failing = [s["id"] for s in SRC][:len(SRC) // 2 + 1]
        self.assertEqual(self.run_(failing=failing), 2); self.assertEqual(tree_hash(self.data), h)
        self.assertEqual(self.run_(broken=[s["id"] for s in SRC]), 2); self.assertEqual(tree_hash(self.data), h)
    def test_truncated_xml_counts_as_failure(self):
        self.run_(); self.assertEqual(self.run_(broken=("sky",)), 0)
        st = json.load(open(os.path.join(self.data, "status.json"))); self.assertFalse(st["sources"]["sky"]["ok"])
    def test_corrupt_existing_data_aborts_without_change(self):
        self.run_(); day = os.path.join(self.data, "days", sorted(os.listdir(os.path.join(self.data, "days")))[0])
        open(day, "wb").write(b"{broken"); h = tree_hash(self.data)
        with self.assertRaises(Exception): self.run_()
        self.assertEqual(tree_hash(self.data), h)
    def test_verify_detects_tampering(self):
        self.run_(); p = os.path.join(self.data, "latest.json"); b = open(p, "rb").read(); open(p, "wb").write(b.replace("خبر".encode(), "خبز".encode(), 1))
        self.assertTrue(any("hash mismatch" in x for x in yn.verify_tree(self.data)))
        os.remove(p); self.assertTrue(any("missing" in x for x in yn.verify_tree(self.data)))
    def test_swap_restores_on_failure(self):
        self.run_(); h = tree_hash(self.data); st = self.data + ".staging"; os.makedirs(st); open(os.path.join(st, "x.json"), "w").write("{}")
        real = os.rename; calls = {"n": 0}
        def flaky(a, b):
            if a.startswith(st) : raise OSError("disk")
            return real(a, b)
        os.rename = flaky
        try:
            with self.assertRaises(OSError): yn.swap(st, self.data)
        finally: os.rename = real
        self.assertEqual(tree_hash(self.data), h)
    def test_retention_prunes_only_old(self):
        self.run_(); later = NOW + dt.timedelta(days=91)
        # every source returns fresh items for the new date; old ones fall out of retention (allowed pruning)
        def fetch(url, ua, tries=3):
            if url.endswith("/robots.txt"): raise OSError()
            s = next(s for s in SRC if s["url"] == url)
            items = "".join(f"<item><title>جديد {tg(s['id'])} {i} موضوع طويل {i}</title><link>https://example.com/n/{s['id']}/{i}</link><pubDate>{rfc(later-dt.timedelta(hours=i+1))}</pubDate></item>" for i in range(3))
            return ("<rss><channel>" + items + "</channel></rss>").encode()
        self.assertEqual(ingest.run(ROOT, self.data, now=later, fetch=fetch, log=self.log.append), 0)
        arts = self.articles(); self.assertTrue(all(a["published"] >= (later - dt.timedelta(days=90)).isoformat() for a in arts.values()))
        self.assertEqual(len(arts), 3 * len(SRC))
    def test_disabled_source_keeps_old_items(self):
        self.run_(); before = {i for i, a in self.articles().items() if a["source"] == "okaz"}
        self.assertTrue(before)
        import copy
        orig = ingest.json.load
        # run again with okaz disabled via a temp config root
        root = os.path.join(self.tmp, "root"); shutil.copytree(os.path.join(ROOT, "config"), os.path.join(root, "config"))
        c = json.load(open(os.path.join(root, "config", "sources.json"))); 
        for s_ in c["sources"]:
            if s_["id"] == "okaz": s_["enabled"] = False
        json.dump(c, open(os.path.join(root, "config", "sources.json"), "w"))
        self.assertEqual(ingest.run(root, self.data, now=NOW, fetch=make_fetch(), log=self.log.append), 0)
        after = {i for i, a in self.articles().items() if a["source"] == "okaz"}
        self.assertEqual(before, after)
        st = json.load(open(os.path.join(self.data, "status.json")))
        self.assertTrue(st["sources"]["okaz"]["disabled"]); self.assertTrue(st["sources"]["okaz"]["last_success"])
    def test_parse_failure_is_logged_with_head(self):
        self.run_()
        self.log.clear()
        ingest.run(ROOT, self.data, now=NOW, fetch=make_fetch(broken=("okaz",)), log=self.log.append)
        line = [l for l in self.log if "parse failure" in l]
        self.assertTrue(line and "bytes=" in line[0] and "head=" in line[0])
    def test_no_secrets_in_data(self):
        self.run_()
        for r, _, fs in os.walk(self.data):
            for f in fs:
                t = open(os.path.join(r, f), encoding="utf-8").read().lower()
                for w in ("token", "password", "secret", "api_key"): self.assertNotIn(w, t)
    def test_sizes(self):
        self.run_(); self.assertLess(os.path.getsize(os.path.join(self.data, "latest.json")), 150_000)
if __name__ == "__main__": unittest.main(verbosity=2)
