#!/usr/bin/env python3
"""Classification evaluation. usage: classify_eval.py DATA_DIR labels.json [--json out]
Reports accuracy, macro-F1 and per-category precision/recall/F1 for: v1 (legacy config+matcher), v2 classifier only, and the full stored pipeline (classifier + source default fallback = what users see)."""
import sys, json, glob, importlib.util, collections
sys.path.insert(0, "scripts"); import yn
spec = importlib.util.spec_from_file_location("yn_v1", "scripts/legacy/yn_v1.py"); v1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v1)
oldc = json.load(open("config/legacy/categories_v1.json")); newc = json.load(open("config/categories.json"))
srcs = {s["id"]: s for s in json.load(open("config/sources.json"))["sources"]}
ctab = json.load(open("config/countries.json"))
A = {}
for f in glob.glob(sys.argv[1] + "/days/*.json"):
    for a in json.load(open(f))["articles"]: A[a["id"]] = a
L = json.load(open(sys.argv[2])); L = L.get("labels", L) if isinstance(L, dict) and "labels" in L else {x["id"]: x["truth"] for x in L}
CATS = list(dict.fromkeys([c["id"] for c in newc["categories"]] + ["misc"]))
def pred(a):
    t = a["title"] + " " + (a.get("summary") or "")
    o = v1.classify(t, oldc, title=a["title"]); n = yn.classify(t, newc, title=a["title"])
    p = yn.enrich(dict(a), srcs.get(a["source"]), newc, ctab)["category"]
    return o, n, p
def score(truth, pr):
    out = {}
    for c in CATS:
        tp = sum(1 for t, p in zip(truth, pr) if t == c and p == c); fp = sum(1 for t, p in zip(truth, pr) if t != c and p == c); fn = sum(1 for t, p in zip(truth, pr) if t == c and p != c)
        P = tp / (tp + fp) if tp + fp else 0.0; R = tp / (tp + fn) if tp + fn else 0.0; F = 2 * P * R / (P + R) if P + R else 0.0
        out[c] = {"n": tp + fn, "P": round(P, 2), "R": round(R, 2), "F1": round(F, 2)}
    present = [c for c in CATS if out[c]["n"] > 0]
    return {"acc": round(sum(t == p for t, p in zip(truth, pr)) / len(truth), 3), "macroF1": round(sum(out[c]["F1"] for c in present) / len(present), 3), "per_cat": out}
ids = [i for i in L if i in A]; truth = [L[i] for i in ids]; P = [pred(A[i]) for i in ids]
res = {"n": len(ids), "v1": score(truth, [p[0] for p in P]), "v2_classifier": score(truth, [p[1] for p in P]), "pipeline": score(truth, [p[2] for p in P]), "truth_dist": dict(collections.Counter(truth))}
for k in ("v1", "v2_classifier", "pipeline"): print(f"{k:14s} n={len(ids)} acc={res[k]['acc']} macroF1={res[k]['macroF1']}")
print("cat        n | " + " | ".join(f"{k} P/R/F1" for k in ("v1", "v2", "pipe")))
for c in CATS: print(f"{c:10s}{res['v1']['per_cat'][c]['n']:3d} | " + " | ".join("%.2f/%.2f/%.2f" % tuple(res[k]["per_cat"][c][x] for x in ("P", "R", "F1")) for k in ("v1", "v2_classifier", "pipeline")))
if "--json" in sys.argv: json.dump(res, open(sys.argv[sys.argv.index("--json") + 1], "w"), ensure_ascii=False, indent=1)
