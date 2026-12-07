#!/usr/bin/env python3
"""Compare legacy (v1 config + v1 matcher) vs current classification on stored data. Usage: classify_compare.py DATA_DIR [ids.json]"""
import sys, json, glob, importlib.util, collections
sys.path.insert(0, "scripts"); import yn
spec = importlib.util.spec_from_file_location("yn_v1", "scripts/legacy/yn_v1.py"); v1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v1)
old = json.load(open("config/legacy/categories_v1.json")); new = json.load(open("config/categories.json"))
A = []
for f in glob.glob(sys.argv[1] + "/days/*.json"): A += json.load(open(f))["articles"]
ids = set(json.load(open(sys.argv[2]))) if len(sys.argv) > 2 else None
ch = collections.Counter(); rows = []
for a in A:
    if ids is not None and a["id"] not in ids: continue
    o = v1.classify(a["title"] + " " + (a.get("summary") or ""), old, title=a["title"]); n = yn.classify(a["title"] + " " + (a.get("summary") or ""), new, title=a["title"])
    if o != n: ch[(o, n)] += 1; rows.append((a["title"][:60], o, n))
print("changed", sum(ch.values()), "of", len(A) if ids is None else len(ids)); print(ch.most_common(12))
if ids is not None:
    for r in rows: print(r[1], "->", r[2], "|", r[0])
