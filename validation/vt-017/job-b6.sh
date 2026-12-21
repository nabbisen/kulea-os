#!/bin/sh
# VT-017, row B-6: the root job of a run of the session guest WITHOUT a sign-in
# at the sign-in screen. The guest is at the screen of xenodm and stays there:
# the job runs the test as the user tester with su(1), in a login shell, so that
# the test has no desktop session, no display of the desktop, and no session
# bus of the session. The test starts what it needs (t-b6.sh). The files of the
# run: t-b6.sh, t-vt017.py, t-proto-trial or the package, and limit.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run begin"
fresh_home tester
echo "--- who is signed in, and the processes of the desktop (there must be none of tester)"
who
ps -U tester -o pid,args | head -n 5
rig=/home/tester/.rig
rm -rf "$rig/in" "$rig/out"
install -d -o tester -g tester -m 700 "$rig" "$rig/in" "$rig/out"
for f in "$DIR"/t-*; do
	[ -f "$f" ] && install -o tester -g tester -m 600 "$f" "$rig/in/"
done
limit=$(cat "$DIR/limit")
echo "--- the test, as tester, in a login shell (limit $limit s)"
su -l tester -c "sh \$HOME/.rig/in/t-b6.sh \$HOME/.rig/out" >"$OUT/b6.stdout" 2>&1 &
pid=$!
waited=0
while kill -0 $pid 2>/dev/null && [ "$waited" -lt "$limit" ]; do
	sleep 2
	waited=$((waited + 2))
done
if kill -0 $pid 2>/dev/null; then
	echo "the test did not end within $limit s"
	pkill -U tester 2>/dev/null
fi
echo "--- output of the test"
cat "$OUT/b6.stdout"
for f in "$rig"/out/*; do
	n=$(basename "$f")
	[ -f "$f" ] && [ ! -h "$f" ] || continue
	case $n in *[!a-z0-9._-]*) echo "result file not sent: $n"; continue ;; esac
	cp "$f" "$OUT/$n"
done
echo "--- the processes of tester after the test"
ps -U tester -o pid,args | head -n 8
echo "=== run end"
finish 0
