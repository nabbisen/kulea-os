#!/bin/sh
# VT-012, row R-2: the session record with automatic sign-in, which the helper
# turns on for "second" (OP-32) while tester is signed in. Then: what follows the
# sign-out of tester; a start of the display manager; and the sign-out of the
# account that was signed in automatically. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
. "$DIR/job-session.sh"
echo "=== run r2 begin"
second=$(id -u second)
{
	sign_in_of tester
	look "during the session of tester"
	{ echo "auto-sign-in second"; echo authenticate; echo "$PW_TESTER"; } | client_as tester
	tail -n 1 /etc/kulea/xenodm/xenodm-config
	echo "=== the sign-out of tester; the display manager keeps running"
	trace_display /tmp/kt-r2a
	logout_of tester
	record_of "$second" 90
	sleep 20
	look "after the sign-out of tester"
	tree
	ask window-after-tester 600
	programs /tmp/kt-r2a
	echo "=== a start of the display manager (rcctl restart xenodm)"
	trace_display /tmp/kt-r2b
	rcctl restart xenodm
	sleep 5
	record_of "$second" 90
	sleep 20
	look "after the start of the display manager"
	tree
	ask window-after-start 600
	# the processes that the new display manager started are not below the
	# traced one; a second trace follows its sign-out
	trace_display /tmp/kt-r2c
	echo "=== the sign-out of the account signed in automatically"
	logout_of second
	sleep 30
	look "30 s after the sign-out of second"
	tree
	ask window-after-second 600
	programs /tmp/kt-r2c
} 2>&1 | tee "$OUT/r2.txt"
echo "--- log of the helper and of the display manager"
{ helper_log; cat /var/log/xenodm.log; } | tee "$OUT/r2-log.txt"
finish 0
