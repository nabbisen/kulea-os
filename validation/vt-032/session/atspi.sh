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
#
# atspi-test.py ends itself after its HARD_LIMIT, but only when the
# interpreter gets control back. A call that blocks in a library does not
# give it back, so this script ends the test from outside after OUTER
# seconds with SIGKILL, and writes the status "killed".

out=$1
in=$HOME/.rig/in
OUTER=330

# Run a command, end it with SIGKILL after OUTER seconds. Prints the status,
# or "killed".
# The output of the command goes to standard error, because standard output
# is the status. The watchdog ends by itself within a second after the
# command, and holds no output open.
limited() {
	"$@" >&2 &
	pid=$!
	(
		deadline=$(($(date +%s) + OUTER))
		while kill -0 "$pid" 2>/dev/null; do
			if [ "$(date +%s)" -ge "$deadline" ]; then
				kill -KILL "$pid" && touch "$out/.killed"
				break
			fi
			sleep 1
		done
	) </dev/null >/dev/null 2>&1 &
	watch=$!
	wait "$pid"
	status=$?
	wait "$watch"
	if [ -f "$out/.killed" ]; then
		rm -f "$out/.killed"
		echo "watchdog: ended after $OUTER s: $*" >>"$out/atspi.log"
		echo killed
	else
		echo "$status"
	fi
}
cd "$out" || exit 1
py=$(command -v python3 || command -v python3.14)
{
	echo "python: $py"
	"$py" --version
} >python.txt 2>&1

: >edited.txt
start=$(date +%s)
edit=$(limited "$py" "$in/atspi-test.py" edit "$out/edited.txt" "$out")
echo "edit $edit $(($(date +%s) - start))" >results.txt

touch signal-capture
sleep 8

start=$(date +%s)
missing=$(limited "$py" "$in/atspi-test.py" missing "$out")
echo "missing $missing $(($(date +%s) - start))" >>results.txt

ls -l edited.txt >>results.txt
[ "$edit" = 0 ] && [ "$missing" = 1 ]
