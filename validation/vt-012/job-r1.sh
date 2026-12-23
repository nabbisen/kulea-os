#!/bin/sh
# VT-012, row R-1: the session record with a sign-in at the sign-in window and a
# sign-out. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
. "$DIR/job-session.sh"
echo "=== run r1 begin"
{
	ask window-before 600
	trace_display /tmp/kt-r1
	look "at the sign-in window, before a sign-in"
	sign_in_of tester
	look "during the session of tester"
	logout_of tester
	ask window-after 600
	look "at the sign-in window, after the sign-out"
	programs /tmp/kt-r1
} 2>&1 | tee "$OUT/r1.txt"
echo "--- log of the helper and of the display manager"
{ helper_log; cat /var/log/xenodm.log; } | tee "$OUT/r1-log.txt"
finish 0
