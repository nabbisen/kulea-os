#!/bin/sh
# VT-012, row K-2: OP-20 through the helper. The service sshd is enabled and
# started first, in the snapshot of the run. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run k2 begin"
sign_in_of tester
state() {
	rcctl get sshd status; echo "status of rcctl get sshd status: $?"
	rcctl check sshd; echo "status of rcctl check sshd: $?"
	grep -E "sshd|pkg_scripts" /etc/rc.conf.local
	netstat -an -f inet | grep -E "\.22 +.*LISTEN"
}
{
	echo "=== before: enabled and started by the job"
	rcctl enable sshd
	rcctl start sshd
	state
	echo "=== OP-20"
	{ echo remote-login-off; echo authenticate; echo "$PW_TESTER"; } | client_as tester
	echo "=== after"
	state
	echo "=== OP-20 again, the service being disabled and stopped (within the period)"
	echo remote-login-off | client_as tester
	state
} 2>&1 | tee "$OUT/k2.txt"
echo "--- log of the helper"
helper_log | tee "$OUT/k2-log.txt"
finish 0
