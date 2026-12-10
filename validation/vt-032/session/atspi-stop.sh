#!/bin/sh
# VT-032, step 2, review W-2: an application that does not answer. Runs as
# tester inside the session, started by the launcher (launcher.sh) as
# test.sh. Writes its results to the directory $1.
#
# atspi-test.py stopped: mousepad is stopped with SIGSTOP after its text
# area was found, and the interface is called. results.txt holds the status
# and the duration; atspi.log holds each call with its result and duration.
# The watchdog of atspi.sh ends the program from outside after OUTER
# seconds, and the status is then "killed".

out=$1
in=$HOME/.rig/in
OUTER=330
cd "$out" || exit 1
py=$(command -v python3 || command -v python3.14)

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

: >edited.txt
start=$(date +%s)
stopped=$(limited "$py" "$in/atspi-test.py" stopped "$out/edited.txt" "$out")
echo "stopped $stopped $(($(date +%s) - start))" >results.txt
pgrep -lf mousepad >>results.txt || echo "no process of mousepad" >>results.txt
true
