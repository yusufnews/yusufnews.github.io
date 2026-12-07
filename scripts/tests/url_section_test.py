"""Publisher URL-section signal: extraction, disabled-by-default, conflict rule. Run from repo root."""
import sys, json; sys.path.insert(0, "scripts"); import yn
cats = json.load(open("config/categories.json")); CUR = json.load(open("config/url_sections.json")); ok = 0; n = 0
def check(name, cond):
    global ok, n; n += 1; ok += bool(cond); print(("PASS " if cond else "FAIL ") + name)
yn._URLSEC = None
check("disabled by default (config _enabled false)", yn.url_section("https://www.okaz.com.sa/sport/news/1", "okaz") is None)
yn._URLSEC = dict(CUR, _enabled=True)
check("extracts okaz sport", yn.url_section("https://www.okaz.com.sa/sport/news/1", "okaz") == "sports")
check("ignores ambiguous section (local)", yn.url_section("https://www.okaz.com.sa/local/news/1", "okaz") is None)
check("unknown host -> None", yn.url_section("https://x.com/sport/1", "youm7") is None)
check("empty path -> None", yn.url_section("https://www.okaz.com.sa/", "okaz") is None)
a = {"title": "هل ينجح الحوار", "summary": "", "url": "https://www.okaz.com.sa/sport/news/1", "source": "okaz"}
check("weak content -> URL section wins", yn.trusted_category(a, cats) == "sports")
b = {"title": "الأمم المتحدة تدين العدوان وتطالب بوقف إطلاق النار", "summary": "", "url": "https://www.okaz.com.sa/sport/news/1", "source": "okaz"}
check("strong conflicting content -> URL ignored", yn.trusted_category(b, cats) != "sports")
yn._URLSEC = None
print(ok, "/", n); sys.exit(0 if ok == n else 1)
