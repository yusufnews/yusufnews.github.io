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
AR_M={"يناير":1,"فبراير":2,"مارس":3,"أبريل":4,"ابريل":4,"مايو":5,"يونيو":6,"يوليو":7,"أغسطس":8,"اغسطس":8,"سبتمبر":9,"أكتوبر":10,"اكتوبر":10,"نوفمبر":11,"ديسمبر":12}
def ts_ar(s):
    # Youm7 style: "الإثنين، 07 ديسمبر 2026 10:29 ص", local Cairo time (checked against fetch time)
    from zoneinfo import ZoneInfo
    m=re.search(r"(\d{1,2})\s+(\S+)\s+(\d{4})\s+(\d{1,2}):(\d{2})\s*([صم])",s)
    if not m or m.group(2) not in AR_M: return None
    h=int(m.group(4))%12+(12 if m.group(6)=="م" else 0)
    return dt.datetime(int(m.group(3)),AR_M[m.group(2)],int(m.group(1)),h,int(m.group(5)),tzinfo=ZoneInfo("Africa/Cairo")).astimezone(dt.timezone.utc)
def ts(s):
    r=ts_ar(s)
    if r: return r
    try: return parsedate_to_datetime(s).astimezone(dt.timezone.utc)
    except Exception: pass
    try: return dt.datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(dt.timezone.utc)
    except Exception: return None
import time, urllib.robotparser
def fetch(u, tries=3):
    last=None
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=20).read()
        except urllib.error.HTTPError as e:
            last=e
            if e.code in (401,403,404,410): break   # restriction or missing: never retry/bypass
        except Exception as e: last=e
        time.sleep(2**i)
    raise last
def trim(b):
    for end in (b"</rss>",b"</feed>",b"</rdf:RDF>"):
        i=b.rfind(end)
        if i!=-1: return b[:i+len(end)]
    return b
def robots_ok(u):
    p=urlsplit(u)
    try:
        rp=urllib.robotparser.RobotFileParser(); rp.parse(fetch(f"{p.scheme}://{p.netloc}/robots.txt",1).decode("utf8","ignore").splitlines())
        return rp.can_fetch(UA,u)
    except Exception: return True  # no readable robots.txt = no stated restriction
def main():
    now=dt.datetime.now(dt.timezone.utc); arts=[]; status=[]
    for sid,ar,en,url,country,lang in SOURCES:
        t0=time.time()
        try:
            if not robots_ok(url):
                status.append(dict(source=sid,ok=False,count=0,error="robots_disallow",ms=0)); continue
            root=ET.fromstring(trim(fetch(url))); n=0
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
            status.append(dict(source=sid,ok=n>0,count=n,ms=int((time.time()-t0)*1000),error=None if n else 'no_items'))
        except Exception as e:
            status.append(dict(source=sid,ok=False,count=0,error=type(e).__name__+(':'+str(getattr(e,'code','')) if getattr(e,'code',None) else ''),ms=int((time.time()-t0)*1000)))
    seen={};  
    for a in arts: seen.setdefault(norm_url(a["url"]),a)
    arts=sorted(seen.values(),key=lambda a:a["published"],reverse=True)
    AN=lambda x:re.sub(r"[\u064B-\u065F\u0640]","",x).replace("أ","ا").replace("إ","ا").replace("آ","ا").replace("ى","ي").replace("ة","ه")
    STOP=set("في من على الى عن مع هذا هذه the a an of to in on for and at is as by with".split())
    def toks(a): return {w for w in re.findall(r"\w+",AN(a["title"].lower())) if len(w)>2 and w not in STOP}
    T=[toks(a) for a in arts]; gid={}; groups=[]
    for i,a in enumerate(arts):
        for j in range(i):
            if arts[j]["source"]==a["source"] or arts[j]["lang"]!=a["lang"]: continue
            if abs((dt.datetime.fromisoformat(a["published"])-dt.datetime.fromisoformat(arts[j]["published"])).total_seconds())>172800: continue
            u=T[i]|T[j]
            if len(T[i])>=4 and len(T[j])>=4 and len(T[i]&T[j])/len(u)>=0.6:
                g=gid.get(j) or gid.setdefault(j,len(groups)); 
                if g==len(groups): groups.append([j])
                groups[g].append(i); gid[i]=g; break
    for g,m in enumerate(groups):
        for i in m: arts[i]["group"]="g%d"%g
    src={s[0]:dict(ar=s[1],en=s[2],site=urlsplit(s[3]).netloc,country=s[4],lang=s[5]) for s in SOURCES}
    open('data/sync-log.jsonl','a').write(json.dumps(dict(at=now.isoformat(),total=len(arts),groups=len(groups),status=status),ensure_ascii=False)+'\n')
    json.dump(dict(generated=now.isoformat(),sources=src,status=status,articles=arts[:600]),open("data/articles.json","w"),ensure_ascii=False)
    print(len(arts),status)
main()
