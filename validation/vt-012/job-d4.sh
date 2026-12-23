#!/bin/sh
# VT-012, row D-4: the role is read at the time of each request. The account is
# removed from wheel between two requests of one connection, within the period
# of class B. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run d4 begin"
sign_in_of tester
{
	grep '^wheel' /etc/group
	{
		echo remote-login-off
		echo authenticate; echo "$PW_TESTER"
		echo "wait 20"
		echo remote-login-off
	} | client_as tester >/tmp/d4.txt 2>&1 &
	sleep 10
	echo "--- the client after 10 s"
	cat /tmp/d4.txt
	echo "--- usermod -S '' tester (no secondary group), while the connection is open"
	usermod -S '' tester
	grep '^wheel' /etc/group
	wait
	echo "--- the client at its end"
	cat /tmp/d4.txt
} 2>&1 | tee "$OUT/d4.txt"
echo "--- log of the helper"
helper_log | tee "$OUT/d4-log.txt"
finish 0
