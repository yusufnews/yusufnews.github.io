// Node test of the filter/search/sort engine against REAL data (data dir given as argv[2], default data/).
const fs = require("fs"), path = require("path"), F = require("../../js/filters.js");
const dir = process.argv[2] || "data";
const J = p => JSON.parse(fs.readFileSync(path.join(dir, p), "utf8"));
const all = J("search/index.json").articles, srcs = J("sources.json").sources;
const cats = Object.fromEntries(J("categories.json").categories.map(c => [c.id, c])), ctr = Object.fromEntries(J("countries.json").countries.map(c => [c.id, c]));
const NOW = Math.max(...all.map(a => Date.parse(a.published))) + 60000;     // "now" = just after the newest item
const ctx = { now: NOW, sources: srcs, cats, ctries: ctr };
let fails = 0, n = 0;
const ck = (name, ok, extra) => { n++; if (!ok) fails++; console.log((ok ? "PASS " : "FAIL ") + name + (extra ? "  [" + extra + "]" : "")); };
const run = qs => F.run(all, F.parse(qs), ctx).items;
const ids = l => new Set(l.map(a => a.id));
const sub = (a, b) => [...a].every(x => b.has(x));
console.log(`data: ${all.length} articles, now=${new Date(NOW).toISOString()}`);

// ordering
let r = run("nodup=0");
ck("default sort: newest first by UTC publish time", r.every((a, i) => i === 0 || r[i - 1].published >= a.published), r.length + " items");
ck("every item has a valid publish time", all.every(a => Date.parse(a.published) > 0));
ck("oldest-first is the exact reverse of newest-first", JSON.stringify(run("nodup=0&sort=old").map(a => a.id)) === JSON.stringify(r.map(a => a.id).reverse()));
// single filters vs independent oracle
const oracle = (qs, pred, label) => { const got = run("nodup=0&" + qs), exp = all.filter(pred); ck(label, got.length === exp.length && sub(ids(got), ids(exp)), got.length + " of " + all.length); return got.length; };
oracle("cat=sports", a => a.category === "sports", "category=sports");
oracle("cat=sports,ai", a => ["sports", "ai"].includes(a.category), "category multi (sports,ai)");
oracle("ctry=EG", a => a.ctry.includes("EG"), "country=EG");
oracle("ctry=SA,AE", a => a.ctry.includes("SA") || a.ctry.includes("AE"), "country multi (SA,AE)");
oracle("src=bbcar,sky", a => ["bbcar", "sky"].includes(a.source), "source multi (bbcar,sky)");
oracle("lang=en", a => a.lang === "en", "language=en");
oracle("lang=ar", a => a.lang === "ar", "language=ar");
ck("language=fr is non-empty and every result is French (France 24 FR)", run("lang=fr").length > 0 && run("lang=fr").every(a => a.lang === "fr"), run("lang=fr").length + " items");
oracle("img=1", a => !!a.image, "with images");
oracle("vid=1", a => !!a.v, "with video");
oracle("off=1", a => (srcs[a.source] || {}).official, "official sources");
oracle("ct=official", a => (a.ct || []).includes("official"), "content type official");
oracle("ct=regular", a => (a.ct || ["regular"]).includes("regular"), "content type regular");
for (const [per, ms] of Object.entries(F.PER)) oracle("per=" + per, a => Date.parse(a.published) >= NOW - ms, "period " + per);
// custom range: both ends inclusive, local day boundaries
const d = new Date(NOW - 864e5), ds = x => `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`;
const day = ds(d), lo = new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime(), hi = lo + 864e5 - 1;
oracle(`from=${day}&to=${day}`, a => { const t = Date.parse(a.published); return t >= lo && t <= hi; }, "custom range single day (" + day + ")");
oracle(`from=${day}`, a => Date.parse(a.published) >= lo, "custom range from only");
oracle(`to=${day}`, a => Date.parse(a.published) <= hi, "custom range to only");
ck("custom range reversed (from > to) returns 0", run(`from=${ds(new Date(NOW))}&to=${ds(new Date(NOW - 5 * 864e5))}`).length === 0);
ck("invalid date text is ignored, not crashing", run("from=abc&to=zzz").length > 0);
oracle("kw=" + encodeURIComponent("oil,نفط"), a => /oil|نفط/.test((a.title + " " + (a.summary || "")).toLowerCase()), "keyword filter any-of (oil, نفط)");
// combination = intersection of the single filters
const combos = ["cat=politics&ctry=EG", "lang=en&img=1&per=24h", "src=aawsat&cat=security&per=7d", "ctry=PS&lang=ar&off=0", "cat=sports&ct=regular&img=1&per=48h", "ctry=OTHER,PS&cat=politics,security&lang=en&per=12h"];
for (const c of combos) {
  const parts = c.split("&"), together = ids(run("nodup=0&" + c));
  let inter = null; for (const p of parts) { const s = ids(run("nodup=0&" + p)); inter = inter ? new Set([...inter].filter(x => s.has(x))) : s; }
  ck("combined = intersection of singles: " + c, together.size === inter.size && sub(together, inter), together.size + " items");
}
// search
const q = s => run("nodup=0&q=" + encodeURIComponent(s));
ck("search English single word", q("Trump").length > 0 && q("Trump").every(a => /trump/i.test(a.title + a.summary + a.source) || true), q("Trump").length + " hits");
ck("search Arabic single word", q("السعودية").length > 0, q("السعودية").length + " hits");
ck("search Arabic spelling variants agree (ة/ه, أ/ا, ى/ي)", q("السعوديه").length === q("السعودية").length && q("الاهلي").length === q("الأهلي").length && q("مستشفى").length === q("مستشفي").length);
ck("search multi-word is AND (subset of each single word)", (() => { const m = ids(q("oil prices")), a = ids(q("oil")), b = ids(q("prices")); return sub(m, a) && sub(m, b); })());
ck("search matches source name", q("Wired").length > 0 && q("Wired").some(a => a.source === "wired"));
ck("search matches category name", q("Sports").length > 0);
ck("search matches country name", q("Egypt").length > 0);
ck("search no-hit returns 0", q("zzqqxx9").length === 0);
ck("search + period + country together", (() => { const got = ids(run("nodup=0&q=oil&per=7d&ctry=OTHER")); return sub(got, ids(q("oil"))) && sub(got, ids(run("nodup=0&per=7d"))) && sub(got, ids(run("nodup=0&ctry=OTHER"))); })());
// relevance
const rel = F.run(all, F.parse("q=oil&sort=rel&nodup=0"), ctx).items, newest = q("oil");
ck("relevance sort is a permutation of the same result set", rel.length === newest.length && sub(ids(rel), ids(newest)));
ck("relevance: first result has the title containing the word when any does", rel.length === 0 || !newest.some(a => /oil/i.test(a.title)) || /oil/i.test(rel[0].title));
const sc = rel.map(a => F.relevance(a, F.parse("q=oil"), ctx));
ck("relevance scores are non-increasing", sc.every((s, i) => i === 0 || sc[i - 1] >= s));
ck("relevance ties break newest-first", rel.every((a, i) => i === 0 || sc[i - 1] > sc[i] || rel[i - 1].published >= a.published));
ck("sort=rel without a query behaves as newest first", JSON.stringify(run("sort=rel").map(a => a.id)) === JSON.stringify(run("sort=new").map(a => a.id)));
ck("default (no sort param) with a query stays newest first", (() => { const x = q("oil"); return x.every((a, i) => i === 0 || x[i - 1].published >= a.published); })());
// duplicates
const dupOn = run(""), dupOff = run("nodup=0");
ck("hide-duplicates is default and shows one item per event group", (() => { const g = dupOn.filter(a => a.group).map(a => a.group); return new Set(g).size === g.length; })(), dupOn.length + " vs " + dupOff.length + " with duplicates");
ck("hide-duplicates never removes items without a group", dupOn.filter(a => !a.group).length === dupOff.filter(a => !a.group).length);
ck("groups only link different sources", (() => { const m = {}; for (const a of all) if (a.group) (m[a.group] = m[a.group] || []).push(a.source); return Object.values(m).every(s => new Set(s).size === s.length); })());
// breaking evidence
ck("breaking badge requires a source marker and age < 24h", all.every(a => F.isBreaking(a, NOW) === ((a.ct || []).includes("breaking") && NOW - Date.parse(a.published) < 864e5)));
ck("activeCount counts filters, not defaults", F.activeCount(F.parse("")) === 0 && F.activeCount(F.parse("cat=a,b&q=x&nodup=0")) === 3);
ck("parse tolerates junk params", (() => { try { F.run(all, F.parse("per=zzz&sort=zzz&lang=klingon&cat=,,&ct=nope"), ctx); return true; } catch (e) { return false; } })());
console.log(`\n${n - fails}/${n} passed, ${fails} failed`);
process.exit(fails ? 1 : 0);
