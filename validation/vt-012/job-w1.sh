#!/bin/sh
# VT-012, row W-1: the helper is restarted while a request of class B waits for
# its authentication, and during an active period of class B. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run w1 begin"
sign_in_of tester
rcctl enable sshd && rcctl start sshd
{
	echo "=== a restart while a request waits for its authentication"
	{ echo remote-login-off; echo "wait 15"; echo authenticate; echo "$PW_TESTER"; } | client_as tester >/tmp/w1.txt 2>&1 &
	sleep 6
	cat /tmp/w1.txt
	echo "--- rcctl restart kulea_helperd"
	rcctl restart kulea_helperd
	wait
	echo "--- the client at its end"
	cat /tmp/w1.txt
	echo "sshd after it:"
	rcctl check sshd
	echo "--- a new request of class B"
	echo remote-login-off | client_as tester
	echo "=== a restart during an active period"
	{ echo remote-login-off; echo authenticate; echo "$PW_TESTER"; echo remote-login-off; } | client_as tester
	echo "--- rcctl restart kulea_helperd"
	rcctl restart kulea_helperd
	echo "--- a request of class B after it"
	echo remote-login-off | client_as tester
} 2>&1 | tee "$OUT/w1.txt"
echo "--- log of the helper"
helper_log | tee "$OUT/w1-log.txt"
finish 0
