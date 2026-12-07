"""Offline: regenerate the derived data files (index, feeds, days, stats) from the stored articles in a data dir, with no network. Used after changing build_files / settings / classifier.
usage: python3 scripts/rebuild_data.py DATA_DIR   (re-applies the taxonomy to every stored item, like ingest does)"""
import sys, os, json, shutil, datetime as dt
sys.path.insert(0, os.path.dirname(__file__)); import yn
root = os.path.join(os.path.dirname(__file__), ".."); d = sys.argv[1]
cfg = lambda n: json.load(open(os.path.join(root, "config", n), encoding="utf-8"))
sources, cats, settings, ctab = cfg("sources.json")["sources"], cfg("categories.json"), cfg("settings.json"), cfg("countries.json")
bysrc = {s["id"]: s for s in sources}; now = dt.datetime.now(yn.UTC)
arts = yn.load_existing(d)
for a in arts.values(): yn.enrich(a, bysrc.get(a["source"]), cats, ctab)
status = json.load(open(os.path.join(d, "status.json"), encoding="utf-8"))
groups = yn.group_recent(arts)
files = yn.build_files(arts, sources, cats, settings, status, now, ctab)
st = d.rstrip("/") + ".staging"; shutil.rmtree(st, ignore_errors=True)
yn.write_tree(files, st, now.isoformat(), settings["schema_version"], {"articles": len(arts), "groups": groups, "added_this_run": 0})
p = yn.verify_tree(st); assert not p, p
yn.swap(st, d); print("OK", len(arts), "articles; verify:", yn.verify_tree(d))
