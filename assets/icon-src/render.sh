#!/usr/bin/env bash
# render.sh in.svg out.png size [transparent]
set -e; in=$(realpath "$1"); out=$2; s=$3
cat > /tmp/r.html <<H
<html><body style="margin:0;background:transparent"><img src="file://$in" width="$s" height="$s" style="display:block"></body></html>
H
google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --default-background-color=00000000 --window-size=$s,$s --screenshot=$out file:///tmp/r.html >/dev/null 2>&1
