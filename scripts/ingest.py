#!/usr/bin/env python3
"""Yusuf News ingestion. Collects into staging, validates, and swaps into data/ only if every check passes.
Exit codes: 0 ok (data replaced or unchanged), 2 gate failed (data untouched), 1 crash (data untouched)."""
import re, argparse, json, os, sys, time, shutil, subprocess, threading, urllib.request, urllib.error, urllib.robotparser, datetime as dt
from concurrent.futures import ThreadPoolExecutor, wait as futures_wait
from urllib.parse import urlsplit
sys.path.insert(0, os.path.dirname(__file__))
import yn

def http_fetch(url, ua, tries=2, timeout=10):
    # Bounded: worst case per URL is tries*timeout + one short backoff (~21s),
    # so a slow/dead feed can never stall the whole run (2026-12-25 timeout).
    last = None
    for i in range(tries):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Encoding": "gzip"}), timeout=timeout).read()
            if raw[:2] == b"\x1f\x8b":
                import gzip; raw = gzip.decompress(raw)   # some servers gzip regardless; decode, never guess
            return raw
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (401, 403, 404, 410): break   # restriction or missing: never retry or bypass
        except Exception as e: last = e
        if i + 1 < tries: time.sleep(1)
    raise last

_robots_cache, _robots_lock = {}, threading.Lock()
def robots_ok(url, ua, fetch):
    p = urlsplit(url); host = f"{p.scheme}://{p.netloc}"
    with _robots_lock: rp = _robots_cache.get(host)
    if rp is None:
        try:
            rp = urllib.robotparser.RobotFileParser()
            rp.parse(fetch(f"{host}/robots.txt", ua, 1).decode("utf8", "ignore").splitlines())
        except Exception: rp = True   # unreachable robots.txt: allowed, as before
        with _robots_lock: _robots_cache[host] = rp
    return True if rp is True else rp.can_fetch(ua, url)

def prefetch(enabled, ua, fetch, log=print):
    """Fetch all feeds in parallel with an overall deadline; slow feeds are
    skipped as fetch_failed instead of cancelling the whole run. Returns
    {source_id: (raw_or_None, error_or_None, elapsed_ms)}."""
    deadline_s = float(os.environ.get("INGEST_DEADLINE_S", "300"))
    workers = max(1, min(10, len(enabled)))
    def one(s):
        t0 = time.time()
        try:
            if not robots_ok(s["url"], ua, fetch): raise PermissionError("robots_disallow")
            return s["id"], fetch(s["url"], ua), None, int((time.time() - t0) * 1000)
        except Exception as e:
            return s["id"], None, e, int((time.time() - t0) * 1000)
    out, t0 = {}, time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(one, s): s for s in enabled}
        done, pending = futures_wait(futs, timeout=deadline_s)
        for f in done:
            sid, raw, err, ms = f.result(); out[sid] = (raw, err, ms)
        for f in pending:
            s = futs[f]; f.cancel()
            out[s["id"]] = (None, TimeoutError("ingest_deadline"), int((time.time() - t0) * 1000))
            log(f"{s['id']:9} skipped: exceeded {deadline_s:.0f}s ingest deadline")
    log(f"prefetch: {len(enabled)} sources in {time.time() - t0:.1f}s ({workers} workers)")
    return out

def run(root, data_dir, now=None, fetch=http_fetch, commit=False, log=print):
    cfg = lambda n: json.load(open(os.path.join(root, "config", n), encoding="utf-8"))
    sources, cats, settings, ctab = cfg("sources.json")["sources"], cfg("categories.json"), cfg("settings.json"), cfg("countries.json")
    bysrc = {s["id"]: s for s in sources}
    now = now or dt.datetime.now(yn.UTC); now_iso = now.isoformat()
    old = yn.load_existing(data_dir)
    try: old_status = json.load(open(os.path.join(data_dir, "status.json"), encoding="utf-8"))
    except Exception: old_status = {"sources": {}}
    enabled = [s for s in sources if s.get("enabled")]
    fetched = prefetch(enabled, settings["user_agent"], fetch, log)
    arts, statuses, total_added = dict(old), [], 0
    st_out = {}
    for s in enabled:
        t0 = time.time(); prev = old_status.get("sources", {}).get(s["id"], {})
        rec = {"ok": False, "items": 0, "added": 0, "duplicate": 0, "rejected": {}, "ms": 0, "error": None,
               "last_success": prev.get("last_success"), "consecutive_failures": prev.get("consecutive_failures", 0)}
        try:
            raw, fetch_err, fetch_ms = fetched[s["id"]]
            if fetch_err is not None: raise fetch_err
            try: items, rej = yn.parse_feed(raw, s, cats, now, settings, ctab)
            except Exception as pe:   # diagnostics only: log size and a short printable head of what the server sent
                head = re.sub(r"[^\x20-\x7e]", "?", raw[:160].decode("latin-1")) if isinstance(raw, bytes) else "?"
                log(f"{s['id']:9} parse failure ({type(pe).__name__}) bytes={len(raw) if raw is not None else 0} head={head!r}"); raise
            lang_rej = sum(v for k, v in rej.items() if k.startswith("lang_"))
            if not items and lang_rej and lang_rej == sum(rej.values()): rec["all_non_arabic"] = True   # reachable feed, but every item is non-Arabic: not a fetch failure
            elif not items: raise ValueError("no_valid_items")
            arts, added = yn.merge(arts, items, now_iso)
            rec.update(ok=True, items=len(items), added=added, duplicate=len(items) - added, rejected=rej, last_success=now_iso, consecutive_failures=0)
            total_added += added
            newest = max(i["published"] for i in items)   # real feed timestamp, never replaced by the fetch time
            age_h = (now - dt.datetime.fromisoformat(newest.replace("Z", "+00:00"))).total_seconds() / 3600
            rec.update(newest_item=newest, newest_item_age_h=round(age_h, 1) if age_h is not None else None,
                       lateness="publisher_late" if (age_h is not None and age_h > settings.get("publisher_late_hours", 12)) else "fresh")
        except Exception as e:
            rec["lateness"] = "fetch_failed"   # we could not read the feed: says nothing about the publisher
            rec.update(error=type(e).__name__ + (":" + str(e) if isinstance(e, (PermissionError, ValueError)) else (":%s" % getattr(e, "code", "") if getattr(e, "code", None) else "")),
                       consecutive_failures=rec["consecutive_failures"] + 1)
        rec["ms"] = fetched[s["id"]][2] + int((time.time() - t0) * 1000)
        statuses.append(rec); st_out[s["id"]] = rec
        log(f"{s['id']:9} ok={rec['ok']} items={rec['items']} added={rec['added']} rej={rec['rejected']} err={rec['error']}")
    for s in sources:   # disabled sources keep their last known status (last_success etc.), never dropped
        if not s.get("enabled"):
            prev = old_status.get("sources", {}).get(s["id"], {})
            st_out[s["id"]] = {**prev, "ok": False, "disabled": True, "reason": s.get("status", "disabled"), "items": 0, "added": 0}
    # Arabic-only gate on everything already stored (Yusuf 2026-12-07): non-Arabic items leave the data set; counted, never hidden by CSS
    lang_drop = {}
    for i, a in list(arts.items()):
        ok_l, why_l = yn.arabic_check(a.get("title"), a.get("summary"))
        if not ok_l: lang_drop[i] = (why_l, a["source"]); del arts[i]
    # Same source publishing one article under two URLs (e.g. en.annahar.com vs www.annahar.com): keep one, prefer the non-"en." host
    same_src_dup = {}; seen_t = {}
    for i, a in sorted(arts.items(), key=lambda kv: (kv[1]["url"].startswith("https://en."), kv[1]["url"])):
        key = (a["source"], yn.norm(a["title"]).strip())
        if key in seen_t: same_src_dup[a["source"]] = same_src_dup.get(a["source"], 0) + 1; del arts[i]
        else: seen_t[key] = i
    lang_new = {}
    for r_id, r in st_out.items():
        for k, v in (r.get("rejected") or {}).items():
            if k.startswith("lang_"): lang_new[r_id] = lang_new.get(r_id, 0) + v
    merged_total = len(arts)
    for a in arts.values(): yn.enrich(a, bysrc.get(a["source"]), cats, ctab)   # re-apply taxonomy to every stored item
    arts, pruned = yn.prune(arts, now, settings["retention_days"])
    pruned_ids = {i for i in old if i not in arts}   # includes the language drops, which are intentional
    groups = yn.group_recent(arts)
    fails = yn.gate(old, arts, statuses, len(enabled), settings, pruned_ids)
    if fails:
        log("GATE FAILED, data untouched: " + "; ".join(fails)); return 2
    ok_n = sum(1 for r in statuses if r["ok"])
    status = {"generated": now_iso, "last_success_run": now_iso, "sources_enabled": len(enabled), "sources_ok": ok_n,
              "sources": st_out, "same_source_duplicates_removed": same_src_dup, "language_filter": {"rule": "arabic_only", "replacement": {"same_event": 0, "alternative_item": len(lang_drop) + sum(lang_new.values()), "note": "same-event matching needs translation/external service (not used); excluded slots are refilled by the next Arabic items"}, "excluded_new_this_run": sum(lang_new.values()), "by_source_new": lang_new, "removed_existing": len(lang_drop), "removed_existing_by_source": {k: sum(1 for v in lang_drop.values() if v[1] == k) for k in {v[1] for v in lang_drop.values()}}, "removed_existing_by_reason": {k: sum(1 for v in lang_drop.values() if v[0] == k) for k in {v[0] for v in lang_drop.values()}}}, "recent_runs": ([{"at": now_iso, "ok_sources": ok_n, "of": len(enabled), "added": total_added, "total": len(arts)}] + old_status.get("recent_runs", []))[:20]}
    files = yn.build_files(arts, sources, cats, settings, status, now, ctab)
    staging = data_dir.rstrip("/") + ".staging"
    if os.path.exists(staging): shutil.rmtree(staging)
    counts = {"articles": len(arts), "groups": groups, "added_this_run": total_added}
    yn.write_tree(files, staging, now_iso, settings["schema_version"], counts)
    probs = yn.verify_tree(staging)
    if probs:
        shutil.rmtree(staging); log("VERIFY FAILED, data untouched: " + "; ".join(probs[:5])); return 2
    yn.swap(staging, data_dir)
    probs = yn.verify_tree(data_dir)
    if probs: log("WARNING post-swap verify problems: " + "; ".join(probs[:5])); return 1
    log(f"OK articles={len(arts)} added={total_added} pruned={pruned} groups={groups}")
    if commit and os.path.isdir(os.path.join(data_dir, ".git")):
        subprocess.run(["git", "-C", data_dir, "add", "-A"], check=True)
        if subprocess.run(["git", "-C", data_dir, "diff", "--cached", "--quiet"]).returncode != 0:
            subprocess.run(["git", "-C", data_dir, "-c", "user.name=yusufnews-bot", "-c", "user.email=bot@invalid", "commit", "-qm", f"data {now_iso} +{total_added}"], check=True)
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="data"); ap.add_argument("--commit", action="store_true")
    a = ap.parse_args(); root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.exit(run(root, a.data_dir, commit=a.commit))
