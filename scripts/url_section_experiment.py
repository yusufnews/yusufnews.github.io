#!/usr/bin/env python3
"""Phase-2 experiments (computed only, no UI change): publisher URL section, trust rule, merges, confidence bands.
usage: url_section_experiment.py DATA_DIR  -> reports/classification-phase2.json
test2 and eval are used for MEASUREMENT only; the trust rule and the curated section map were fixed from the dev set."""
import sys, json, glob, collections
from urllib.parse import urlsplit, unquote
sys.path.insert(0, "scripts"); import yn
cats = json.load(open("config/categories.json")); srcs = {s["id"]: s for s in json.load(open("config/sources.json"))["sources"]}; ctab = json.load(open("config/countries.json"))
CUR = json.load(open("config/url_sections.json"))
# Raw (untrusted) map: every section label found on these hosts, mixed ones included, mapped to its nearest category.
RAW = {"okaz": {"sport": "sports", "economy": "economy", "politics": "politics", "culture": "culture", "local": "misc", "variety": "misc"},
       "ajel": {"sports": "sports", "economy": "economy", "entertainment": "culture", "local": "misc", "international": "politics"},
       "alaraby": {"politics": "politics", "economy": "economy", "sport": "sports", "entertainment_media": "culture", "society": "misc"},
       "annahar": {"sports": "sports", "culture": "culture", "lebanon": "politics", "arab-world": "politics", "international": "politics", "lifestyle": "misc", "health-science": "health"},
       "independentarabia": {"sport": "sports", "arts-entertainment": "culture", "tech": "tech", "news": "politics", "voices": "politics", "life-style": "misc"},
       "sky": {"sport": "sports", "middle-east": "politics", "world": "politics", "business": "economy", "varieties": "misc", "technology": "tech"}}
A = {}
for f in glob.glob(sys.argv[1] + "/days/*.json"):
    for a in json.load(open(f))["articles"]: A[a["id"]] = a
def sec(a, m):
    m = {k: v for k, v in m.items() if not k.startswith("_")}
    seg = [x for x in unquote(urlsplit(a.get("url", "")).path).split("/") if x]
    return m.get(a["source"], {}).get(seg[0]) if seg else None
def text(a): return a["title"] + " " + (a.get("summary") or "")
def base(a):  # keyword classifier + source default fallback, no URL
    yn._URLSEC = {}; c = yn.enrich(dict(a), srcs.get(a["source"]), cats, ctab)["category"]; yn._URLSEC = None; return c
def raw(a):
    u = sec(a, RAW); return u or base(a)
def trusted(a):
    yn._URLSEC = dict(CUR, _enabled=True); c = yn.enrich(dict(a), srcs.get(a["source"]), cats, ctab)["category"]; yn._URLSEC = None; return c
CATS = list(dict.fromkeys([c["id"] for c in cats["categories"]] + ["misc"]))
def score(T, P):
    out = {}
    for c in CATS:
        tp = sum(1 for t, p in zip(T, P) if t == c == p); fp = sum(1 for t, p in zip(T, P) if p == c and t != c); fn = sum(1 for t, p in zip(T, P) if t == c and p != c)
        pr = tp / (tp + fp) if tp + fp else 0; rc = tp / (tp + fn) if tp + fn else 0
        out[c] = {"n": tp + fn, "P": round(pr, 2), "R": round(rc, 2), "F1": round(2 * pr * rc / (pr + rc) if pr + rc else 0, 2)}
    pres = [c for c in CATS if out[c]["n"]]
    return {"n": len(T), "acc": round(sum(t == p for t, p in zip(T, P)) / len(T), 3) if T else None, "macroF1": round(sum(out[c]["F1"] for c in pres) / len(pres), 3) if pres else None, "per_cat": out}
def conf(T, P):
    cm = collections.Counter(zip(T, P)); return {f"{t}->{p}": n for (t, p), n in cm.most_common() if t != p}
MERGES = {"none": {}, "econ+business": {"business": "economy"}, "tech+ai+science": {"ai": "tech", "science": "tech"}, "accidents+security": {"accidents": "security"},
          "all three": {"business": "economy", "ai": "tech", "science": "tech", "accidents": "security"}}
res = {}
for name in ("labels", "eval-labels", "test2-labels", "test3-labels"):
    L = json.load(open(f"reports/classification-{name}.json")); L = L["labels"] if "labels" in L else {x["id"]: x["truth"] for x in L}
    ids = [i for i in L if i in A]; T = [L[i] for i in ids]; r = {}
    has = [i for i in ids if sec(A[i], RAW)]; hasT = [i for i in ids if sec(A[i], CUR)]
    for sc, fn in (("current", base), ("raw_url", raw), ("trusted_url", trusted)):
        P = [fn(A[i]) for i in ids]; r[sc] = score(T, P)
        r[sc]["confusion_top"] = dict(list(conf(T, P).items())[:12])
        for lab, sub in (("with_raw_section", has), ("without_section", [i for i in ids if i not in set(has)]), ("with_trusted_section", hasT)):
            idx = [ids.index(i) for i in sub]; r[sc][lab] = {k: v for k, v in score([T[j] for j in idx], [P[j] for j in idx]).items() if k != "per_cat"}
    r["coverage"] = {"raw_section": round(len(has) / len(ids), 3), "trusted_section": round(len(hasT) / len(ids), 3)}
    # section vs truth agreement (is the URL label right?)
    r["url_label_correct_when_present"] = {"raw": round(sum(sec(A[i], RAW) == L[i] for i in has) / max(1, len(has)), 3), "trusted": round(sum(sec(A[i], CUR) == L[i] for i in hasT) / max(1, len(hasT)), 3), "n_raw": len(has), "n_trusted": len(hasT)}
    P = [trusted(A[i]) for i in ids]; r["merges"] = {}
    for mn, m in MERGES.items(): r["merges"][mn] = {k: v for k, v in score([m.get(t, t) for t in T], [m.get(p, p) for p in P]).items()}; r["merges"][mn]["per_cat"] = r["merges"][mn]["per_cat"]
    # confidence bands from the classifier score (title kw=3, strong=6, summary=1)
    bands = collections.defaultdict(lambda: [0, 0])
    for i, t, p in zip(ids, T, P):
        _, s = yn.classify_scored(text(A[i]), cats, title=A[i]["title"]); b = "0-2 (fallback)" if s <= 2 else "3-5" if s < 6 else "6+"
        bands[b][0] += 1; bands[b][1] += (t == p)
    r["confidence_bands"] = {b: {"n": n, "acc": round(c / n, 3)} for b, (n, c) in sorted(bands.items())}
    res[name] = r
json.dump(res, open("reports/classification-phase2.json", "w"), ensure_ascii=False, indent=1)
for n, r in res.items():
    print("==", n, "coverage", r["coverage"], "url-label correct", r["url_label_correct_when_present"])
    for sc in ("current", "raw_url", "trusted_url"):
        x = r[sc]; print(f"  {sc:12s} acc={x['acc']} F1={x['macroF1']} | with-section {x['with_raw_section']['acc']} n={x['with_raw_section']['n']} | without {x['without_section']['acc']} n={x['without_section']['n']}")
    for mn, x in r["merges"].items(): print("   merge", mn, x["acc"], x["macroF1"])
    print("   bands", r["confidence_bands"])
