#!/bin/sh
# VT-012, row D-5: the parser holds the promise stdio only. With the flavor
# "trial" of the package, the parser tries to open a file, to create a socket,
# and to create a process, after pledge(2). Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run d5 begin"
use_trial || finish 1
sign_in_of tester
sysctl kern.nosuidcoredump
touch /tmp/marker
for case in trialopen trialsocket trialfork; do
	echo "=== $case"
	ktrace -di -t cnps -f /tmp/kt-$case -p "$(helper_pid)"
	{ echo "set-password $case"; echo notused-value; } | client_as tester
	sleep 2
	ktrace -C
	echo "--- the refused call (kdump of the parser)"
	kdump -f /tmp/kt-$case | grep -B6 -A4 -E "PLDG" | grep -E "vt012-helperd" | tee "$OUT/d5-kdump-$case.txt"
	echo "--- what the executor saw"
	kdump -f /tmp/kt-$case | grep -E "PSIG|RET +(wait4|poll|read) +0" | grep vt012 | head -n 8
	echo "--- processes of the helper"
	ps -axww -o pid,ppid,user,stat,pledge,args | grep -E '[v]t012-helperd'
done 2>&1 | tee "$OUT/d5.txt"
echo "--- files that are new since the trials, outside /dev, /tmp/kt and the logs"
find / -newer /tmp/marker -type f ! -path '/var/log/*' ! -path '/tmp/*' 2>/dev/null | tee "$OUT/d5-new-files.txt"
echo "--- core files"
find / -name '*.core' 2>/dev/null | tee "$OUT/d5-cores.txt"
ls -lR /var/crash /var/empty
echo "--- log of the helper and of the kernel"
{ helper_log; grep -h -E "vt012" /var/log/messages | grep -v kulea-helperd; dmesg | grep -i vt012; } | tee "$OUT/d5-log.txt"
finish 0
