#!/usr/bin/env bash
# Local simulation of ingest.yml steps against a LOCAL bare git "origin" (no GitHub involved).
# Proves: data branch updates without touching main; gate failure pushes nothing; site build output is sane.
set -uo pipefail
SRC=$(cd "$(dirname "$0")/../.." && pwd); T=$(mktemp -d)
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
pass=0; fail=0; ok(){ echo "PASS $1"; pass=$((pass+1)); }; no(){ echo "FAIL $1"; fail=$((fail+1)); }
O=$T/origin.git
git init -q --bare -b main $O
git -C $SRC push -q $O HEAD:refs/heads/main
mkdir $T/seed; git -C $T/seed init -q -b data; git -C $T/seed commit -q --allow-empty -m "init data"; git -C $T/seed push -q $O data
runner() {  # one workflow run on a fresh "runner"; $1 = dir
  local w=$1; rm -rf $w; git clone -q $O $w; git clone -q -b data $O $w/data
  ( set -e; cd $w
    python3 scripts/tests/test_yn.py >/dev/null 2>&1
    python3 scripts/ingest.py --data-dir data --commit >$w.log 2>&1
    git -C data push -q origin HEAD:data
    SITE_URL=https://example.invalid/yusufnews ./scripts/build_site.sh _site >/dev/null )
}
M0=$(git -C $O rev-parse main); D0=$(git -C $O rev-parse data)
runner $T/run1; rc=$?
[ $rc -eq 0 ] && ok "run 1 succeeds end-to-end (tests, ingest, push, build)" || { no "run 1 (rc=$rc)"; tail -5 $T/run1.log; }
M1=$(git -C $O rev-parse main); D1=$(git -C $O rev-parse data)
[ "$M0" = "$M1" ] && ok "main branch untouched by data update" || no "main changed"
[ "$D0" != "$D1" ] && ok "data branch got a new commit" || no "data branch unchanged"
[ -f $T/run1/_site/data/manifest.json ] && [ ! -e $T/run1/_site/data/.git ] && ok "site build has data, no .git" || no "site build content"
grep -q 'https://example.invalid/yusufnews/assets/og-image.jpg' $T/run1/_site/index.html && grep -q 'rel="canonical"' $T/run1/_site/index.html && ok "SITE_URL makes OG image and canonical absolute" || no "SITE_URL substitution"
git -C $O ls-tree -r --name-only main | grep -q '^data/' && no "data files leaked into main" || ok "no data files in main"
runner $T/run2; rc=$?; D2=$(git -C $O rev-parse data)
[ $rc -eq 0 ] && ok "run 2 succeeds (incremental)" || no "run 2 rc=$rc"
[ "$(git -C $O rev-parse main)" = "$M0" ] && ok "main still untouched after run 2" || no "main changed run 2"
# gate failure: break every source URL, run steps in order with set -e
rm -rf $T/run3; git clone -q $O $T/run3; git clone -q -b data $O $T/run3/data
python3 - <<PY
import json;p="$T/run3/config/sources.json";c=json.load(open(p))
for s in c["sources"]: s["url"]="http://127.0.0.1:9/x"
json.dump(c,open(p,"w"))
PY
( set -e; cd $T/run3; python3 scripts/ingest.py --data-dir data --commit >$T/run3.log 2>&1; git -C data push -q origin HEAD:data ); rc=$?
D3=$(git -C $O rev-parse data)
[ $rc -ne 0 ] && ok "gate failure stops the job (exit $rc), push step never runs" || no "gate failure did not stop"
[ "$D2" = "$D3" ] && ok "gate failure pushed nothing, data branch unchanged" || no "data changed after gate failure"
tail -3 $T/run3.log
echo "passed=$pass failed=$fail"; rm -rf $T; [ $fail -eq 0 ]
