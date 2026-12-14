#!/bin/sh
# VT-015: test in the session: the tree of the panel through AT-SPI and the
# entries of the two menus (V-1, V-7). usage: sh test.sh OUTDIR
out=$1
py=$(command -v python3 || command -v python3.14)
echo "python: $py"
n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 10
# The test ends itself from outside after 240 s.
"$py" "$HOME/.rig/in/t-atspi.py" "$out" "Test Account" "Open launcher menu" &
pid=$!
( sleep 240; kill -KILL $pid 2>/dev/null ) &
watch=$!
wait $pid
status=$?
kill $watch 2>/dev/null
echo "t-atspi.py status $status"
exit $status
