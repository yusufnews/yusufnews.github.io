"""Confidence of a classification, derived from the keyword score (title kw=3, snippet kw=1, strong phrase=6).
States (thresholds fixed from the dev+eval labelled sets, then reported on test2/test3):
  high      score >= 6                         (evidence: strong phrase or 2+ title keywords)
  medium    3 <= score <= 5                    (one title keyword or 3 snippet keywords)
  low       score <= 2 but the source has a default category (e.g. argaam -> economy)
  uncertain score <= 2 and no source default   (currently these fall to 'misc' by default, which is a guess, not a classification)"""
import sys, json; sys.path.insert(0, "scripts"); import yn
def conf(a, src, cats):
    _, sc = yn.classify_scored(a["title"] + " " + (a.get("summary") or ""), cats, title=a["title"])
    if sc >= 6: st = "high"
    elif sc >= 3: st = "medium"
    elif src and src.get("default_category"): st = "low"
    else: st = "uncertain"
    return sc, st
