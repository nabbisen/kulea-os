#!/bin/sh
# VT-032, step 2, WP-8: writes a file in steps, so that the rig can remove
# power at a chosen step. Runs as root in the guest; 86-power.py delivers and
# starts it (design rule 1). The guest runs on a copy of the recorded disk
# state (an overlay image in the directory of the run).
#
# 1. A line is appended to /etc/rc.local of the copy that prints
#    "RIGRC rc.local" on the serial port. /etc/rc runs /etc/rc.local after
#    the check of the filesystems and their mounting (rc(8)), so the line is
#    the signal that a restart completed /etc/rc; the rig signs in only after
#    it. A stated change of the copy, for this test only. Then sync(8).
# 2. /var/power-test is written in CHUNKS steps of 1 MiB each. Chunk N
# is the line "chunk N of the power test" repeated, cut at 1 MiB (perl(1)
# of the base system; guest-power-check.sh knows the content). After chunk
# SYNCED the program calls sync(8). After each chunk it prints "RIGSTEP N"
# and waits one second before the next write: the rig removes power after
# the line of its chosen step. The kernel and /etc/rc report on the display,
# not on the serial port (record, O-46); the rig keeps the frames.
#
# All output goes to the serial port, between "=== guest-power begin" and
# "=== guest-power end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-power begin"
CHUNKS=16
SYNCED=4
file=/var/power-test

chunk() {
	perl -e '$l = "chunk $ARGV[0] of the power test\n";
	    print substr($l x (1 + int(1048576 / length $l)), 0, 1048576)' "$1"
}

echo 'echo RIGRC rc.local >/dev/cua00' >>/etc/rc.local
echo "--- /etc/rc.local"
cat /etc/rc.local
rm -f "$file"
sync
echo "RIGSTEP 0 sync"

n=1
while [ "$n" -le "$CHUNKS" ]; do
	chunk "$n" >>"$file"
	if [ "$n" -eq "$SYNCED" ]; then
		sync
		echo "RIGSTEP $n written, sync"
	else
		echo "RIGSTEP $n written"
	fi
	sleep 1
	n=$((n + 1))
done
sync
echo "=== guest-power end 0"
