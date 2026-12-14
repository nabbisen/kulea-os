#!/bin/sh
# VT-013, WP-1, row P-3: the power button of the rig, with machdep.pwraction
# at its default and at the value for suspend, 2 (the file pwraction names the
# case). No session; no hook script. Root job (agent).
#
# At the default, the job only records the settings and ends: the rig ends
# every run with a power button event and waits for the guest to power off,
# which is the reading of this case. At 2, the job asks the host for the
# button while it runs, and sets the value back before it ends.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
want=$(cat "$DIR/pwraction")
echo "=== run p3 begin ($want)"
echo "--- hook scripts present before the run (there must be none): $(ls /etc/apm 2>&1 | tr '\n' ' ')"
sleep 20
echo "--- before"
sysctl machdep.pwraction machdep.lidaction
rcctl ls started
ps -axww -o user,pid,comm | grep -E "apmd|init" | grep -v grep
ls -l /var/run/apmdev
dmesg | grep -E "acpibtn|wakeup devices"
if [ "$want" = default ]; then
	echo "the power button event of this case is the one with which the rig ends the run"
	echo "=== run p3 end"
	finish 0
fi
sysctl machdep.pwraction="$want"
sysctl machdep.pwraction
dmesg >/tmp/dmesg.before
ktrace -f /tmp/apmd.kt -p "$(pgrep -x apmd)"
echo "button: $(date +%s)"
logger -t vt013 "before the power button"
ask button-p3 300
echo "the job runs on after the button: $(date +%s)"
logger -t vt013 "after the power button"
sleep 5
ktrace -c -f /tmp/apmd.kt -p "$(pgrep -x apmd)"
echo "--- what apmd did (kdump)"
kdump -f /tmp/apmd.kt 2>&1 | grep -E "CALL  (ioctl|access|execve|fork|sync)|NAMI|RET   (ioctl|access)" | tail -30
echo "--- dmesg: lines added since before the button"
dmesg | diff /tmp/dmesg.before - | head
echo "--- log lines"
grep -E "vt013|apmd: (system|suspend|hibernat)|shutdown" /var/log/messages | grep "$(date +'%b %e')" | tail -20
sysctl machdep.pwraction=1
echo "=== run p3 end"
finish 0
