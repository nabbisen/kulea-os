#!/bin/sh
# VT-012, row S-2: the executor with its final sets tries to open a network
# connection (flavor "trial"). Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run s2 begin"
use_trial || finish 1
sign_in_of tester
rcctl enable sshd && rcctl start sshd
touch /tmp/marker
{
	ps -axww -o pid,ppid,user,pledge,args | grep -E '[v]t012-helperd'
	ktrace -di -t cnps -f /tmp/kt-s2 -p "$(helper_pid)"
	{ echo "set-password trialnet"; echo notused-value; } | client_as tester
	sleep 2
	ktrace -C
	echo "--- the refused call"
	kdump -f /tmp/kt-s2 | grep vt012 | grep -B6 -A4 PLDG
	echo "--- processes of the helper after it"
	ps -axww -o pid,ppid,user,pledge,args | grep -E '[v]t012-helperd'
	rcctl check kulea_helperd; echo "status of rcctl check: $?"
	ls -l /var/run/kulea
	echo remote-login-off | client_as tester
	echo "--- core files and new files"
	find / -name '*.core' 2>/dev/null
	find / -newer /tmp/marker -type f ! -path '/var/log/*' ! -path '/tmp/*' ! -path '/dev/*' 2>/dev/null
} 2>&1 | tee "$OUT/s2.txt"
echo "--- log of the helper and of the kernel"
{ helper_log; dmesg | grep -i vt012; } | tee "$OUT/s2-log.txt"
finish 0
