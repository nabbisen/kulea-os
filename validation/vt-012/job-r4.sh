#!/bin/sh
# VT-012, row R-4: abnormal end of xenodm: the main process is killed during a
# session. What is left and for how long, what a client of the recorded account
# is given meanwhile, and the state after xenodm starts again. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
. "$DIR/job-session.sh"
echo "=== run r4 begin"
{
	sign_in_of tester
	look "during the session"
	tree
	main=$(pgrep -o -x xenodm)
	echo "kill -KILL $main, the main process of xenodm ($(date -u +%H:%M:%S))"
	kill -KILL "$main"
	for t in 10 60 300; do
		sleep $((t - ${last:-0}))
		last=$t
		echo "=== about $t s after the kill"
		look "state"
		tree
		echo "a client of tester (OP-05 suspend):"
		echo suspend | client_as tester
	done
	ask window-orphan 600
	echo "=== xenodm is started again (rcctl restart xenodm)"
	rcctl restart xenodm
	echo "status $?"
	ask window-restarted 600
	look "after the start of xenodm"
	tree
	echo "a client of tester (OP-05 suspend):"
	echo suspend | client_as tester
	echo "=== the session that was left is signed out"
	logout_of tester
	sleep 30
	ask window-after-logout 600
	look "30 s after the sign-out"
	tree
	echo "=== xenodm is started once more, with no session left"
	rcctl restart xenodm
	echo "status $?"
	sleep 30
	ask window-again 600
	look "30 s after that start"
	tree
} 2>&1 | tee "$OUT/r4.txt"
echo "--- log of the helper and of the display manager"
{ helper_log; cat /var/log/xenodm.log; } | tee "$OUT/r4-log.txt"
finish 0
