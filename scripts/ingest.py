#!/usr/bin/env python3
"""Minimal P2 ingest: fetch verified RSS feeds, write data/articles.json. No fabricated content."""
import json, re, sys, html, hashlib, urllib.request, datetime as dt
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
UA = "YusufNewsBot/0.1 (+https://yusufnews.github.io)"
SOURCES = [
 ("almasry","المصري اليوم","Al-Masry Al-Youm","https://www.almasryalyoum.com/rss/rssfeeds","EG","ar"),
 ("youm7","اليوم السابع","Youm7","https://www.youm7.com/rss/SectionRss?SectionID=65","EG","ar"),
 ("dne","Daily News Egypt","Daily News Egypt","https://www.dailynewsegypt.com/feed/","EG","en"),
 ("okaz","عكاظ","Okaz","https://www.okaz.com.sa/rssFeed/0","SA","ar"),
 ("argaam","أرقام","Argaam","https://www.argaam.com/ar/rss/ho-main-news?sectionid=1523","SA","ar"),
 ("arabnews","Arab News","Arab News","https://www.arabnews.com/rss.xml","SA","en"),
 ("aawsat","الشرق الأوسط","Asharq Al-Awsat","https://aawsat.com/feed","ARAB","ar"),
 ("sky","سكاي نيوز عربية","Sky News Arabia","https://www.skynewsarabia.com/rss.xml","ARAB","ar"),
 ("bbcar","بي بي سي عربي","BBC Arabic","https://feeds.bbci.co.uk/arabic/rss.xml","INT","ar"),
 ("bbcme","BBC Middle East","BBC Middle East","https://feeds.bbci.co.uk/news/world/middle_east/rss.xml","INT","en"),
 ("ajeng","Al Jazeera English","Al Jazeera English","https://www.aljazeera.com/xml/rss/all.xml","INT","en"),
]
CATS = [
 ("sports",["كرة","الأهلي","الزمالك","دوري","مباراة","منتخب","football","match","league","cup"]),
 ("economy",["اقتصاد","البورصة","أسعار","الدولار","استثمار","بنك","تضخم","economy","market","oil","bank","inflation","trade"]),
 ("tech",["ذكاء اصطناعي","تقنية","تكنولوجيا","تطبيق","سيبراني","AI","tech","cyber","software"]),
 ("health",["صحة","مرض","مستشفى","دواء","علاج","health","hospital","disease","vaccine"]),
 ("education",["تعليم","جامعة","مدرسة","طلاب","الثانوية","education","university","school"]),
 ("security",["هجوم","حريق","حادث","ضبط","قتلى","attack","killed","police","fire","strike"]),
 ("politics",["رئيس","وزير","حكومة","مجلس","قمة","ولي العهد","السيسي","president","minister","government","parliament","war","ceasefire"]),
]
def clean(t): 
    t = re.sub(r"<[^>]+>"," ",html.unescape(t or "")); return re.sub(r"\s+"," ",t).strip()
def norm_url(u):
    p=urlsplit(u.strip()); q=[(k,v) for k,v in parse_qsl(p.query) if not k.startswith(("utm_","fbclid"))]
    return urlunsplit((p.scheme,p.netloc.lower(),p.path.rstrip("/"),urlencode(q),""))
def cat(text):
    low=text.lower()
    def hit(k):
        k=k.lower()
        return (re.search(r"(?<![a-z])"+re.escape(k)+r"(?![a-z])",low) is not None) if k.isascii() else k in low
    for c,kw in CATS:
        if any(hit(k) for k in kw): return c
    return "general"
def ts(s):
    try: return parsedate_to_datetime(s).astimezone(dt.timezone.utc)
    except Exception: pass
    try: return dt.datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(dt.timezone.utc)
    except Exception: return None
def fetch(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=20).read()
def main():
    now=dt.datetime.now(dt.timezone.utc); arts=[]; status=[]
    for sid,ar,en,url,country,lang in SOURCES:
        try:
            root=ET.fromstring(fetch(url)); n=0
            for it in root.iter():
                tag=it.tag.split('}')[-1]
                if tag not in("item","entry"): continue
                g=lambda name:next((c for c in it if c.tag.split('}')[-1]==name),None)
                t=g("title"); l=g("link")
                link=(l.text or l.get("href") or "").strip() if l is not None else ""
                title=clean(t.text if t is not None else "")
                if not title or not link.startswith("http"): continue
                d=next((x for x in (g("pubDate"),g("published"),g("updated"),g("date")) if x is not None),None)
                pub=ts(d.text) if d is not None and d.text else None
                if pub is None or pub>now+dt.timedelta(hours=1): continue  # never invent dates
                s=next((x for x in (g("description"),g("summary")) if x is not None),None)
                snippet=clean(s.text if s is not None else "")[:200]
                img=None
                for c in it:
                    if c.tag.split('}')[-1] in("enclosure","thumbnail","content") and (c.get("url") or "").startswith("http") and "image" in (c.get("type") or "image"):
                        img=c.get("url");break
                arts.append(dict(id=hashlib.sha1(norm_url(link).encode()).hexdigest()[:12],title=title,url=link,source=sid,
                  published=pub.isoformat(),collected=now.isoformat(),country=country,lang=lang,category=cat(title+" "+snippet),
                  summary=snippet,image=img)); n+=1
            status.append(dict(source=sid,ok=n>0,count=n))
        except Exception as e:
            status.append(dict(source=sid,ok=False,count=0,error=type(e).__name__))
    seen={};  
    for a in arts: seen.setdefault(norm_url(a["url"]),a)
    arts=sorted(seen.values(),key=lambda a:a["published"],reverse=True)
    src={s[0]:dict(ar=s[1],en=s[2],site=urlsplit(s[3]).netloc,country=s[4],lang=s[5]) for s in SOURCES}
    json.dump(dict(generated=now.isoformat(),sources=src,status=status,articles=arts[:600]),open("data/articles.json","w"),ensure_ascii=False)
    print(len(arts),status)
main()
