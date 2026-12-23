#!/bin/sh
# VT-012, row P-1: a panic in the parser and in the executor, in the package as
# the ports module builds it (flavor "trial"). Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run p1 begin"
use_trial || finish 1
sign_in_of tester
install -d -m 755 /tmp/t
install -m 644 "$DIR/t-hold.py" /tmp/t/
touch /tmp/marker
processes() {
	ps -axww -o pid,ppid,user,stat,pledge,args | grep -E '[v]t012-helperd'
}
for case in trialpanicp trialpanicx; do
	echo "=== $case"
	su -l tester -c "$PY -I -B /tmp/t/t-hold.py 1 12" >/tmp/hold.txt 2>&1 &
	sleep 4
	echo "--- before"
	processes
	echo "--- the client that sends the request"
	{ echo "set-password $case"; echo notused-value; } | client_as tester
	echo "status of the client: $?"
	sleep 2
	echo "--- after"
	processes
	wait
	echo "--- the other connection"
	cat /tmp/hold.txt
done 2>&1 | tee "$OUT/p1.txt"
{
	echo "--- the service after the panic of the executor"
	rcctl check kulea_helperd
	ls -l /var/run/kulea
	echo remote-login-off | client_as tester
	rcctl restart kulea_helperd
	echo remote-login-off | client_as tester
} 2>&1 | tee -a "$OUT/p1.txt"
echo "--- core files and new files"
{ find / -name '*.core'; find / -newer /tmp/marker -type f ! -path '/var/log/*' ! -path '/tmp/*'; ls -lR /var/crash; } 2>/dev/null | tee "$OUT/p1-files.txt"
echo "--- log of the helper and of the kernel"
{ helper_log; dmesg | grep -i vt012; } | tee "$OUT/p1-log.txt"
finish 0
