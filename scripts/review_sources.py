"""Source review: diversity, freshness, duplicate rate. Usage: review_sources.py DATA_DIR > docs/SOURCES-REVIEW.md"""
import json, sys, collections, datetime as D
d = sys.argv[1]
S = [s for s in json.load(open("config/sources.json"))["sources"] if s.get("enabled")]
A = json.load(open(d + "/search/index.json"))["articles"]; st = json.load(open(d + "/status.json"))["sources"]
now = max(D.datetime.fromisoformat(a["published"]) for a in A)
by = collections.defaultdict(list)
for a in A: by[a["source"]].append(a)
print(f"# Source review\n\nGenerated from live data (search window: {len(A)} articles, newest item {now.isoformat()}).\n")
print("| Source | Country | Lang | Terms status | Articles (30d) | Newest item age (h) | Items/day (approx, window is mostly 1 day) | Already-stored share in last run (re-fetched items, not cross-source dups) | Official |\n|---|---|---|---|---|---|---|---|---|")
for s in S:
    L = by.get(s["id"], []); ss = st.get(s["id"], {})
    age = min(((now - D.datetime.fromisoformat(a["published"])).total_seconds() / 3600 for a in L), default=None)
    span = max(1, (now - min((D.datetime.fromisoformat(a["published"]) for a in L), default=now)).days or 1)
    dup = ss.get("duplicate", 0) / ss["items"] if ss.get("items") else 0
    print(f"| {s['name_en']} | {s.get('country')} | {s.get('lang')} | {s.get('terms_status','original')} | {len(L)} | {age if age is None else round(age,1)} | {round(len(L)/span,1)} | {dup:.0%} | {'yes' if 'official' in (L[0].get('ct',[]) if L else []) else 'no'} |")
def tab(title, key):
    c = collections.Counter(); [c.update(x if isinstance(x, list) else [x]) for x in (a.get(key) for a in A)]
    print(f"\n## {title}\n\n| Value | Articles | Share |\n|---|---|---|")
    for k, v in c.most_common(): print(f"| {k} | {v} | {v/len(A):.0%} |")
tab("By category", "category"); tab("By country detected (ctry)", "ctry"); tab("By language", "lang"); tab("By content type", "ct")
print("\n## Source country mix (enabled sources)\n"); c = collections.Counter(s.get("country") for s in S); print(", ".join(f"{k}: {v}" for k, v in c.most_common()))
print("\n## Cross-source duplicates\n"); g = json.load(open(d + "/groups.json")); g = g.get("groups", g); print(f"{len(g)} multi-source groups in the window (same event reported by 2+ sources, shown once with 'also covered by').")
tot = sum(ss.get("items", 0) for ss in st.values()); dup = sum(ss.get("duplicate", 0) for ss in st.values())
print(f"\nLast run: {tot} items fetched, {dup} already stored (cross-run duplicates), {sum(ss.get('added',0) for ss in st.values())} new.")
print("\n## Honest gaps\n\n- No French-language source: the French filter returns 0.\n- Gulf, Maghreb and Levant countries rely on keyword detection in articles, not on dedicated local sources.\n- Category and country are keyword-based and imprecise (misc and OTHER absorb unmatched items).\n- 'Official' means the source is an official body feed (flag in config), not verification of content.\n- Sources blocked by bots or with restrictive terms stay off: Arab News, AP, Al Arabiya, Ahram, Yallakora, RT Arabic, Guardian, Egypt Independent, FT, Bloomberg.")
