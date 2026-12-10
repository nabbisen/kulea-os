#!/bin/sh
# VT-032, step 2, WP-10: what an installed variant of the guest reports
# about its memory, its disks, and the relinking of its kernel. Runs as root
# in the guest; 92-variants.py delivers and starts it (design rule 1). It
# changes nothing.
#
# All output goes to the serial port, between "=== guest-variant begin" and
# "=== guest-variant end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-variant begin"
echo "--- sysctl"
sysctl hw.physmem hw.usermem hw.ncpu hw.disknames 2>&1
echo "--- memory and disks in the message buffer of the start"
grep -E '^(real mem|avail mem|sd[0-9]|root on)' /var/run/dmesg.boot
echo "--- swapctl -l"
swapctl -l 2>&1
echo "--- df -h"
df -h 2>&1
for d in $(sysctl -n hw.disknames | tr ',' '\n' | sed 's/:.*//'); do
	echo "--- disklabel $d (the partition lines)"
	disklabel "$d" 2>&1 | grep -E '^(  [a-p]:|disklabel:|# /dev|total sectors|label:|duid:)'
done
echo "--- relinking of the kernel"
for log in /usr/share/relink/kernel/*/relink.log; do
	echo "$log:"
	ls -l "$log" 2>&1
	tail -n 30 "$log" 2>&1
done
echo "=== guest-variant end 0"
