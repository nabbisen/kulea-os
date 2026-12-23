#!/bin/sh
# VT-012, row S-3: mlock(2) on the buffer of a secret, in the parser and in the
# executor, under their sets (flavor "trial"). Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run s3 begin"
use_trial || finish 1
sign_in_of tester
{
	echo "--- the locked memory that the classes allow"
	grep -n -E "memorylocked|^[a-z]" /etc/login.conf | grep -B3 memorylocked
	su -l root -c "ulimit -l"
	for case in trialmlockp trialmlockx; do
		echo "=== $case"
		ktrace -di -t cnps -f /tmp/kt-$case -p "$(helper_pid)"
		{ echo "set-password $case"; echo notused-value; } | client_as tester
		sleep 2
		ktrace -C
		echo "--- the call and its result"
		kdump -f /tmp/kt-$case | grep vt012 | grep -A3 -E "CALL +mlock|PLDG"
		ps -axww -o pid,ppid,user,pledge,args | grep -E '[v]t012-helperd'
	done
} 2>&1 | tee "$OUT/s3.txt"
echo "--- log of the helper"
helper_log | tee "$OUT/s3-log.txt"
finish 0
