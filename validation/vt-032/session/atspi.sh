#!/bin/sh
# VT-032, step 2, WP-5: the AT-SPI test in the session. Runs as tester inside
# the session, started by the launcher (launcher.sh) as test.sh. Writes its
# results to the directory $1.
#
# 1. atspi-test.py edit: mousepad edits and saves edited.txt through AT-SPI.
# 2. Signal "capture": the host captures the display with mousepad open.
# 3. atspi-test.py missing: the search for an element that does not exist
#    must fail in bounded time.
# results.txt holds the status and the duration of each test. The content of
# edited.txt is the second observation; root sends it to the host, which
# compares it.

out=$1
in=$HOME/.rig/in
cd "$out" || exit 1
py=$(command -v python3 || command -v python3.14)
{
	echo "python: $py"
	"$py" --version
} >python.txt 2>&1

: >edited.txt
start=$(date +%s)
"$py" "$in/atspi-test.py" edit "$out/edited.txt" "$out"
edit=$?
echo "edit $edit $(($(date +%s) - start))" >results.txt

touch signal-capture
sleep 8

start=$(date +%s)
"$py" "$in/atspi-test.py" missing "$out"
missing=$?
echo "missing $missing $(($(date +%s) - start))" >>results.txt

ls -l edited.txt >>results.txt
[ "$edit" = 0 ] && [ "$missing" = 1 ]
