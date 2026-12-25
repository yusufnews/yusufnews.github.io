/* Yusuf News filter, search and sort engine. Pure functions, no DOM, so it can be unit-tested in Node.
   State lives in the URL query string: every filter is a plain parameter.
   q search text | cat, ctry, src, ct: comma lists | lang: ar|en|fr|other | per: 1h,6h,12h,24h,48h,7d,30d,custom
   from, to: YYYY-MM-DD (custom range, local time, both ends inclusive) | img, vid, off: 1 | kw: comma words (any of)
   nodup: 0 turns duplicate hiding off (default on) | sort: new (default) | old | rel (relevance, needs q) */
(function (g) {
  const PER = { "1h": 36e5, "6h": 216e5, "12h": 432e5, "24h": 864e5, "48h": 1728e5, "7d": 6048e5, "30d": 2592e6 };
  const norm = s => (s || "").toLowerCase().replace(/[\u064B-\u065F\u0670\u0640]/g, "").replace(/[أإآ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه");
  const list = v => (v || "").split(",").map(x => x.trim()).filter(Boolean);
  const KEYS = ["q", "cat", "ctry", "src", "ct", "lang", "per", "from", "to", "img", "vid", "off", "kw", "nodup", "sort"];

  function parse(qs) {
    const p = qs instanceof URLSearchParams ? qs : new URLSearchParams(qs || "");
    const f = { q: (p.get("q") || "").trim(), cat: list(p.get("cat")), ctry: list(p.get("ctry")), src: list(p.get("src")), ct: list(p.get("ct")),
      lang: p.get("lang") || "", per: p.get("per") || "", from: p.get("from") || "", to: p.get("to") || "",
      img: p.get("img") === "1", vid: p.get("vid") === "1", off: p.get("off") === "1", kw: list(p.get("kw")),
      nodup: p.get("nodup") !== "0", sort: p.get("sort") || "new" };
    if ((f.from || f.to) && !f.per) f.per = "custom";
    return f;
  }
  // number of active filters (the default "hide duplicates" and default sort do not count)
  function activeCount(f) {
    return ["q", "lang", "per"].filter(k => f[k]).length + ["cat", "ctry", "src", "ct", "kw"].filter(k => f[k].length).length +
      ["img", "vid", "off"].filter(k => f[k]).length + (f.nodup ? 0 : 1) + (f.sort !== "new" ? 1 : 0);
  }
  const dayStart = s => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ""); return m ? new Date(+m[1], +m[2] - 1, +m[3], 0, 0, 0, 0).getTime() : NaN; };
  const dayEnd = s => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ""); return m ? new Date(+m[1], +m[2] - 1, +m[3], 23, 59, 59, 999).getTime() : NaN; };

  // ctx: { now:ms, sources:{id:{name_ar,name_en,official}}, cats:{id:{ar,en}}, ctries:{id:{ar,en}} }
  function langOf(a, ctx) { return a.lang === "ar" || a.lang === "en" || a.lang === "fr" ? a.lang : "other"; }
  function haystack(a, ctx) {
    const s = ctx.sources[a.source] || {}, c = (ctx.cats[a.category] || {}), co = (a.ctry || []).map(x => (ctx.ctries[x] || {}));
    return { title: norm(a.title), summary: norm(a.summary), source: norm((s.name_ar || "") + " " + (s.name_en || "") + " " + a.source),
      tags: norm([c.ar, c.en, ...co.map(x => x.ar), ...co.map(x => x.en)].join(" ")) };
  }
  function matches(a, f, ctx) {
    const t = Date.parse(a.published);
    if (!(t > 0)) return false;                                   // never show an item without a valid publish time under date logic
    if (f.cat.length && !f.cat.includes(a.category)) return false;
    if (f.ctry.length && !(a.ctry || []).some(x => f.ctry.includes(x))) return false;
    if (f.src.length && !f.src.includes(a.source)) return false;
    if (f.lang && langOf(a, ctx) !== f.lang) return false;
    if (f.ct.length && !f.ct.some(x => (a.ct || ["regular"]).includes(x))) return false;
    if (f.img && !a.image) return false;
    if (f.vid && !a.v) return false;
    if (f.off && !(ctx.sources[a.source] || {}).official) return false;
    if (f.per === "custom") {
      const lo = dayStart(f.from), hi = dayEnd(f.to);
      if (!isNaN(lo) && t < lo) return false;
      if (!isNaN(hi) && t > hi) return false;
    } else if (PER[f.per] && t < ctx.now - PER[f.per]) return false;
    if (f.kw.length || f.q) {
      const h = haystack(a, ctx), body = h.title + " " + h.summary;
      if (f.kw.length && !f.kw.some(k => body.includes(norm(k)))) return false;
      if (f.q) { const all = body + " " + h.source + " " + h.tags; if (!norm(f.q).split(/\s+/).filter(Boolean).every(w => all.includes(w))) return false; }
    }
    return true;
  }
  // relevance: title words count most, then source name, then summary, then section/country; whole phrase in title is a bonus
  function relevance(a, f, ctx) {
    const h = haystack(a, ctx), q = norm(f.q), ws = q.split(/\s+/).filter(Boolean);
    let s = 0;
    for (const w of ws) { if (h.title.includes(w)) s += 5; if (h.source.includes(w)) s += 3; if (h.summary.includes(w)) s += 2; if (h.tags.includes(w)) s += 1; }
    if (ws.length > 1 && h.title.includes(q)) s += 6;
    if (h.title.startsWith(ws[0] || "\u0000")) s += 1;
    return s;
  }
  function run(all, f, ctx) {
    let out = all.filter(a => matches(a, f, ctx));
    const cmpNew = (x, y) => y.published < x.published ? -1 : y.published > x.published ? 1 : (x.id < y.id ? -1 : 1);
    if (f.sort === "rel" && f.q) { const sc = new Map(out.map(a => [a.id, relevance(a, f, ctx)])); out.sort((x, y) => (sc.get(y.id) - sc.get(x.id)) || cmpNew(x, y)); }
    else if (f.sort === "old") out.sort((x, y) => -cmpNew(x, y));
    else out.sort(cmpNew);
    // duplicate hiding: one card per event group (the first in the current order), others stay reachable via the group list
    const groupSize = {}, groupMembers = {};
    for (const a of all) if (a.group) { groupSize[a.group] = (groupSize[a.group] || 0) + 1; (groupMembers[a.group] = groupMembers[a.group] || []).push(a); }
    if (f.nodup) { const seen = new Set(); out = out.filter(a => { if (!a.group) return true; if (seen.has(a.group)) return false; seen.add(a.group); return true; }); }
    return { items: out, groupSize, groupMembers };
  }
  // exact condition for the "breaking" badge: a marker found in the source data, and recent
  const isBreaking = (a, now) => (a.ct || []).includes("breaking") && now - Date.parse(a.published) < 864e5;

  // related news: same event group first, then category/country/keyword overlap; only genuinely related items qualify
  const STOP=new Set("في من الي على عن ان ما لا لم لن هو هي كان كانت هذا هذه ذلك التي الذي مع بعد قبل عند لدى بين غير كل أي ايضا كما لقد قد يتم تكون يكون له لها به بها فيه فيها منه منها عليه عليها the and for with from that this are was were has have will its their they said says after before over under into about".split(" "));
  const toks=a=>new Set(norm((a.title||"")+" "+(a.summary||"")).replace(/[^\p{L}\p{N} ]/gu," ").split(/\s+/).filter(w=>w.length>=3&&!STOP.has(w)));
  function related(a,all,cap){const at=toks(a),out=[];
    for(const b of all){if(!b||b.id===a.id)continue;let sc=0;
      if(a.group&&b.group===a.group)sc+=10;
      if(b.category&&b.category===a.category)sc+=3;
      sc+=Math.min(4,2*(b.ctry||[]).filter(c=>(a.ctry||[]).includes(c)).length);
      let kw=0;for(const w of toks(b))if(at.has(w))kw++;
      sc+=Math.min(8,2*kw);
      if(sc>=3)out.push([sc,b]);}
    out.sort((x,y)=>y[0]-x[0]||(y[1].published<x[1].published?-1:1));
    return out.slice(0,cap||12).map(x=>x[1]);}
  const api = { parse, run, matches, relevance, activeCount, isBreaking, norm, related, PER, KEYS };
  if (typeof module !== "undefined") module.exports = api; else g.YNF = api;
})(typeof window !== "undefined" ? window : globalThis);
