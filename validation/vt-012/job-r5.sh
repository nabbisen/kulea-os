#!/bin/sh
# VT-012, row R-5: a connection that stays open while its account signs out and
# another account signs in. The connection stays open because a request of class
# B waits for its authentication (at most 120 s). Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
. "$DIR/job-session.sh"
echo "=== run r5 begin"
{
	sign_in_of tester
	look "during the session of tester"
	rcctl enable sshd && rcctl start sshd
	rcctl check sshd >/dev/null
	echo "sshd before the request: status of rcctl check: $?"
	{
		echo remote-login-off
		echo "wait 80"
		echo authenticate
		echo "$PW_TESTER"
	} | client_as tester >/tmp/r5.txt 2>&1 &
	sleep 5
	echo "--- the client of tester after 5 s ($(date -u +%H:%M:%S))"
	cat /tmp/r5.txt
	logout_of tester
	ask login-second 600
	record_of "$(id -u second)" 60
	look "during the session of second"
	echo "--- the client of tester is at its wait ($(date -u +%H:%M:%S))"
	wait
	cat /tmp/r5.txt
	echo "--- a client of second (OP-05 suspend)"
	echo suspend | client_as second
	echo "--- a new client of tester"
	echo suspend | client_as tester
	rcctl check sshd >/dev/null
	echo "sshd after the requests: status of rcctl check: $?"
} 2>&1 | tee "$OUT/r5.txt"
echo "--- log of the helper"
helper_log | tee "$OUT/r5-log.txt"
finish 0
