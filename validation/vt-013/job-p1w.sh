#!/bin/sh
# VT-013, answer to Q2 (review, section 1.2, item 4): row P-1 once again, with the
# table of the task (option acpi-wake). The same job as job-p1.sh, with the
# lines of dmesg about the wake-up devices added. Row P-1 of WP-1: zzz(8) in the guest with the default service set,
# with a session of the test account, and no hook script. Root job (agent).
# The host signs the account in, captures, wakes the guest (20-rows.py).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run p1w begin"
echo "--- hook scripts present before the run (there must be none): $(ls /etc/apm 2>&1 | tr '\n' ' ')"
fresh_home tester
ask login-shown 600
w=0
until pgrep -u tester -x xfce4-panel >/dev/null || [ "$w" -ge 300 ]; do sleep 1; w=$((w + 1)); done
echo "panel of the session after $w s"
sleep 30
echo "--- the state before"
date
dmesg | grep -E "^(acpi0: (sleep states|tables|wakeup)|acpibtn)"
sysctl kern.boottime machdep.pwraction hw.ncpu hw.physmem
swapctl -l
rcctl ls started
ls -l /var/run/apmdev
dmesg >/tmp/dmesg.before
ps -axww -o user,comm | sort >"$OUT/ps-before.txt"
wc -l <"$OUT/ps-before.txt"
ask capture-p1w-before 60
echo "--- the manual pages: what the machdep settings and zzz say"
man -T ascii sysctl | col -b | grep -B1 -A6 -E "pwraction|lidaction"
man -T ascii zzz | col -b | sed -n 1,40p
echo "--- zzz"
ask zzz-p1w 300
ktrace -f /tmp/apmd.kt -p "$(pgrep -x apmd)"
echo "before zzz: $(date +%s)"
logger -t vt013 "before zzz"
zzz
echo "zzz returned: $(date +%s)"
ktrace -c -f /tmp/apmd.kt -p "$(pgrep -x apmd)"
echo "--- what apmd did (kdump)"
kdump -f /tmp/apmd.kt 2>&1 | grep -E "ioctl|CALL|RET|NAMI|GIO|execve|fork" | tail -40
logger -t vt013 "zzz returned"
sleep 5
echo "--- the state after"
date
ps -axww -o user,comm | sort >"$OUT/ps-after.txt"
wc -l <"$OUT/ps-after.txt"
if diff "$OUT/ps-before.txt" "$OUT/ps-after.txt" >/tmp/ps.diff; then echo "the processes after are the ones before (user and name): yes"; else echo "the processes differ:"; cat /tmp/ps.diff; fi
ask capture-p1w-after 300
echo "--- log lines of the suspend and the resume (system log)"
grep -E "apmd|vt013|kernel|suspend|resume" /var/log/messages /var/log/daemon 2>/dev/null | tail -30
echo "--- dmesg lines about acpi, apm, suspend, resume"
echo "--- dmesg: lines added since before zzz"
dmesg | diff /tmp/dmesg.before - | head -40
echo "--- apm, apmd"
apm
ps -axww -o pid,args | grep apmd | grep -v grep
sysctl machdep.lidaction machdep.pwraction
apm
echo "=== run p1w end"
finish 0
