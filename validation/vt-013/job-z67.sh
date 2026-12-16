#!/bin/sh
# VT-013, rows Z-6 (the lid) and Z-7 (the automatic action of apmd(8) at the
# critical battery level): what the guest shows. No session. Root job (agent).
# The rig has no lid and no battery (KOS-OPS-03); nothing is answered from
# sources: the job prints the flags of apmd(8), the line with which it reports
# the battery, and the devices and settings that a lid or a battery would show.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run z67 begin"
sleep 20
echo "--- apmd: the flags of the service and of the running process"
echo "rcctl get apmd flags: [$(rcctl get apmd flags)]"
ps -axww -o pid,args | grep '[a]pmd'
echo "--- the options of apmd(8) for the automatic action at a battery level (manual page)"
man -T ascii apmd | col -b | grep -E -A4 -E "^ +-[zZ] "
echo "--- apm: the battery and the external power as the kernel reports them"
apm
echo "apm -b (0 high, 1 low, 2 critical, 3 charging, 4 absent): $(apm -b)"
echo "apm -a: $(apm -a)"
echo "--- the lines with which apmd reports the battery (system log)"
grep "apmd: battery status" /var/log/messages | head -3
echo "--- dmesg: lid, battery, external power, buttons"
dmesg | grep -i -E "acpibat|acpiac|acpibtn|lid|apm|battery"
echo "--- sensors: a lid, a battery, external power"
sysctl hw.sensors 2>&1 | grep -i -E "acpibtn|acpibat|acpiac|lid|battery" || echo "(none)"
echo "--- machdep settings for the lid and the power button"
sysctl machdep.lidaction machdep.pwraction
echo "=== run z67 end"
finish 0
