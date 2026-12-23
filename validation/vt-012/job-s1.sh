#!/bin/sh
# VT-012, row S-1: every operation and an authentication with the sets of the
# package, traced, to see which promises and paths the executor uses and whether
# a restriction stops anything. Run "s1-search" was made with the package of the
# initial sets, run "s1-final" with that of the fixed sets. Root job (agent). ktrace records system
# calls, path lookups, pledge violations, and the argument vectors of executed
# programs; it records no data of reads and writes.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
echo "=== run s1 begin"

ask login-tester 600
n=0
while [ ! -f /var/run/kulea/session ] && [ $n -lt 120 ]; do sleep 1; n=$((n + 1)); done
echo "session record after $n s: $(cat /var/run/kulea/session)"
ls -ld /var/run/kulea /var/run/kulea/*
sleep 10

rcctl enable sshd && rcctl start sshd
pid=$(pgrep -f '^/usr/local/sbin/vt012-helperd$')
echo "executor: $pid"
ps -ww -o pid,user,pledge,args -p "$pid"
ktrace -di -t cnpx -f /tmp/kt.out -p "$pid" || echo "ktrace failed"

client() { su -l tester -c /usr/local/bin/vt012-client; }
echo "--- set-password, class B: authentication"
{ echo "set-password std1"; echo "$PW_STD1_NEW"; echo authenticate; echo "$PW_WRONG"; echo authenticate; echo "$PW_TESTER"; } | client
echo "--- remote-login-off, class B: within the period"
echo remote-login-off | client
rcctl get sshd status; echo "status of rcctl get sshd status: $?"
echo "--- auto-sign-in, class C"
{ echo "auto-sign-in second"; echo authenticate; echo "$PW_TESTER"; } | client
tail -n 2 /etc/kulea/xenodm/xenodm-config
echo "--- suspend and hibernate, class A"
{ echo suspend; echo hibernate; } | client
sleep 3

ktrace -C
echo "--- is the executor still there"
ps -ww -o pid,user,pledge,args -p "$pid"
kdump -f /tmp/kt.out -p "$pid" >"$OUT/s1-kdump-executor.txt"
kdump -f /tmp/kt.out | grep -E "PLDG|PSIG|execve|ARGS|NAMI" >"$OUT/s1-kdump-exec-namei.txt"
echo "--- system calls of the executor, with the number of each"
awk '$2 == "vt012-helperd" && $3 == "CALL" { sub(/\(.*/, "", $4); print $4 }' "$OUT/s1-kdump-executor.txt" | sort | uniq -c
echo "--- paths that the executor looked up"
awk '$2 == "vt012-helperd" && $3 == "NAMI" { print $4 }' "$OUT/s1-kdump-executor.txt" | sort | uniq -c
echo "--- errors of the executor"
grep -E "RET .* -1 errno|PLDG|PSIG" "$OUT/s1-kdump-executor.txt" | sed 's/^ *[0-9]* *//' | sort | uniq -c | head -n 40
echo "--- pledge violations of any process"
grep -E "PLDG" "$OUT/s1-kdump-exec-namei.txt" | head -n 20
dmesg | grep -i pledge | tail -n 20
echo "--- log of the helper"
grep kulea-helperd /var/log/secure /var/log/messages
finish 0
