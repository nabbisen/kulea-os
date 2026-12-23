#!/bin/sh
# VT-007, rows P-1 and B-1 (first half): syspatch -c and -l on vt007-s, with
# every patch missing, as root and as tester; dbupdate absent before the
# patches. Two measurements without a command between them show what the
# running system changes by itself.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
echo "=== row P-1"
wait_relink
echo "--- the environment of a daemon (as_daemon 'env')"
as_daemon env </dev/null | sort | tee "$O/daemon-env.txt"
as_daemon 'ps -o tty= -p $$; ulimit -d; ulimit -n' </dev/null | tee "$O/daemon-limits.txt"
ls -l /usr/sbin/dbupdate /usr/share/man/man8/dbupdate.8 2>&1 | tee "$O/b1-before.txt"
measure p1-a
sleep 30
measure p1-b
net_inv p1-check 'syspatch -c'
measure p1-c
inv p1-list 'syspatch -l'
inv p1-user-check 'su -fl -s /bin/sh tester -c "syspatch -c"'
inv p1-user-list 'su -fl -s /bin/sh tester -c "syspatch -l"'
console_inv p1 'syspatch -c'
end_run 0
