# VT-015: functions of the jobs that root runs in the guest (job-*.sh). Read
# with ". $DIR/job-lib.sh" by a job; not run by itself.
#
#   say WHAT       a signal of the job: "RIGSIGNAL test WHAT"
#   ask WHAT [S]   say WHAT, then wait until the service of the rig offers the
#                  file rig/ack-WHAT (the host writes it after its action),
#                  for at most S seconds (120 by default). Returns 1 at the
#                  end of the wait: every wait has an end.
#   finish         write the status to $OUT/job-status (so that the archive is
#                  never empty), print the SHA-256 of each file of $OUT, write the archive of
#                  $OUT to the second disk, and print "=== job end STATUS"
#
# The job sets DIR (the files of the job), DEVICE (the second disk), and OUT
# (a directory for its result files) before it calls finish.

# The agent starts from /etc/rc.local with a short PATH.
PATH=$PATH:/usr/local/bin:/usr/local/sbin:/usr/X11R6/bin
export PATH

say() {
	echo "RIGSIGNAL test $1"
}

ask() {
	say "$1"
	_limit=${2:-120}
	_waited=0
	while [ "$_waited" -lt "$_limit" ]; do
		if ftp -Vo /tmp/rig-ack http://10.0.2.100/rig/ack-"$1" >/dev/null 2>&1; then
			echo "ack of the host: $1 (after $_waited s): $(cat /tmp/rig-ack)"
			return 0
		fi
		sleep 1
		_waited=$((_waited + 1))
	done
	echo "no ack of the host within $_limit s: $1"
	return 1
}

finish() {
	echo "${1:-0}" >"$OUT/job-status"
	for f in "$OUT"/*; do
		[ -f "$f" ] && [ ! -h "$f" ] || continue
		echo "RIGFILE out $(sha256 -q "$f") $(basename "$f")"
	done
	(cd "$OUT" && tar -cf "$DEVICE" -- *) || { echo "=== job end 1"; exit 1; }
	echo "archive of the results written to $DEVICE"
	echo "=== job end ${1:-0}"
	exit "${1:-0}"
}

# fresh_home USER: the settings of the desktop that earlier sessions of the
# base image left in the home directory of USER are removed, so that a run
# starts with the defaults only. The entry of the rig that starts the tests
# in the session stays. The change is in the snapshot of the run.
fresh_home() {
	h=$(getent passwd "$1" 2>/dev/null | cut -d: -f6)
	[ -z "$h" ] && h=/home/$1
	rm -rf "$h/.rig/ready" "$h/.rig/go" "$h/.rig/in" "$h/.rig/out" "$h/.config/xfce4" "$h/.config/dconf" "$h/.config/Thunar" "$h/.config/xfce4-session" \
	    "$h/.cache" "$h/.local/share/xfce4" "$h/.local/share/recently-used.xbel" "$h/.local/share/gvfs-metadata"
	echo "fresh_home $1: $(ls -A "$h/.config" 2>/dev/null | tr '\n' ' ')"
}

# in_session TEST [LIMIT]: runs the file TEST of the job as the session user
# (tester), inside the session, through the launcher of VT-032 (an autostart
# entry of the home directory, ~tester/.rig/launcher.sh). It waits at most
# 300 s for the signal of the launcher that the session is ready, then at
# most LIMIT s (default 600) for the end of the test. The test writes
# $1/signal-NAME to ask the host (a capture, a key); the job reports it as
# "RIGSIGNAL test NAME", waits for the answer of the host, and writes
# ack-NAME beside it. Every other file that the test leaves in its output
# directory goes to the results ($OUT), with a plain name.
in_session() {
	test=$1
	limit=${2:-600}
	rig=/home/tester/.rig
	waited=0
	while [ ! -f "$rig/ready" ] && [ "$waited" -lt 300 ]; do
		sleep 1
		waited=$((waited + 1))
	done
	if [ ! -f "$rig/ready" ]; then
		echo "the session was not ready within 300 s"
		return 1
	fi
	echo "session ready after $waited s (the launcher of the session wrote ~/.rig/ready)"
	rm -rf "$rig/in" "$rig/out" "$rig/go"
	install -d -o tester -g tester -m 700 "$rig/in" "$rig/out"
	for f in "$DIR"/t-*; do
		[ -f "$f" ] && install -o tester -g tester -m 600 "$f" "$rig/in/"
	done
	install -o tester -g tester -m 600 "$DIR/$test" "$rig/in/test.sh"
	install -o tester -g tester -m 600 /dev/null "$rig/go"
	echo "test $test started through the launcher of the session"
	waited=0
	seen=
	while [ ! -f "$rig/out/status" ] && [ "$waited" -lt "$limit" ]; do
		for s in "$rig"/out/signal-*; do
			[ -f "$s" ] || continue
			what=${s##*/signal-}
			case " $seen " in *" $what "*) continue ;; esac
			seen="$seen $what"
			# A job may define session_hook: an action of root for a request
			# of the test (for example a sysctl that the administrator sets).
			if type session_hook >/dev/null 2>&1; then session_hook "$what"; fi
			ask "$what" 120
			echo "answered" >"$rig/out/ack-$what"
		done
		sleep 1
		waited=$((waited + 1))
	done
	if [ -f "$rig/out/status" ]; then
		echo "status of the test: $(cat "$rig/out/status") after $waited s"
	else
		echo "the test did not end within $limit s"
	fi
	echo "--- log of the test"
	cat "$rig/out/test.log" 2>&1
	for f in "$rig"/out/*; do
		n=$(basename "$f")
		case $n in signal-* | ack-* | status) continue ;; esac
		[ -f "$f" ] && [ ! -h "$f" ] || continue
		case $n in *[!a-z0-9._-]*) echo "result file not sent: $n"; continue ;; esac
		cp "$f" "$OUT/$n"
	done
	return 0
}

# apply_overlay: exploratory runs only. When the job holds overlay.tar, its
# files are unpacked below / in the snapshot of the run (the disk state of
# the guest does not change). A run that counts as evidence has no overlay.
apply_overlay() {
	if [ -f "$DIR/overlay.tar" ]; then
		echo "overlay.tar unpacked below / (exploratory run, snapshot only):"
		tar -xpvf "$DIR/overlay.tar" -C / 2>&1 | tail -30
	fi
}
