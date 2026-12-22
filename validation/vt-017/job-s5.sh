#!/bin/sh
# VT-017, row S-5 completed: two autostart entries of the Xfce session start the
# package without a terminal (the probe "network", and the probe "read" as the
# sign that the entries ran), then the job of job-run.sh. It signs in by the host
# (the signal login-shown) and runs the test of the run in the session
# (in_session of job-lib.sh). The files of the run: t-params.sh, t-run.sh,
# t-vt017.py, and for the trials t-proto-trial. The limit of the test in
# seconds is in the file limit.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run begin"
fresh_home tester
th=$(getent passwd tester | cut -d: -f6)
[ -n "$th" ] || th=/home/tester
mkdir -p "$th/.config/autostart"
for p in network read; do
	printf '%s\n' '[Desktop Entry]' 'Type=Application' "Name=vt017 probe $p" "Exec=/usr/local/bin/vt017-proto $p" >"$th/.config/autostart/vt017-$p.desktop"
done
chown -R tester:tester "$th/.config"
ask login-shown 600
# A listener for the probe "network" (127.0.0.1 port 9), so that a connection
# that the program makes is not refused for want of a listener.
( while :; do nc -l 127.0.0.1 9 >/dev/null 2>&1; done ) &
listener=$!
in_session t-run.sh "$(cat "$DIR/limit")"
kill $listener 2>/dev/null
pkill -f "nc -l 127.0.0.1 9" 2>/dev/null
echo "--- the tail of dmesg"
dmesg | tail -n 30
echo "--- the lines of /var/log/messages that name pledge or vt017 (the last 40)"
grep -a 'pledge\|vt017' /var/log/messages | tail -n 40
echo "=== run end"
finish 0
