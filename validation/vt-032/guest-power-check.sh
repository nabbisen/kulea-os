#!/bin/sh
# VT-032, step 2, WP-8: the state after the removal of power and the
# restart. Runs as root in the guest; 86-power.py delivers and starts it
# (design rule 1). It changes nothing.
#
# Prints the file /var/power-test of guest-power.sh: its size, and for
# each chunk of 1 MiB whether it equals the chunk that guest-power.sh wrote
# ("RIGCHUNK N same|differs|missing"). Then the messages of the kernel about
# the filesystems, and the mounted filesystems.
#
# All output goes to the serial port, between "=== guest-power-check begin"
# and "=== guest-power-check end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-power-check begin"
CHUNKS=16
file=/var/power-test

chunk() {
	perl -e '$l = "chunk $ARGV[0] of the power test\n";
	    print substr($l x (1 + int(1048576 / length $l)), 0, 1048576)' "$1"
}

echo "--- /var/tmp (an earlier form wrote the file there; record, O-46)"
ls -ld /var/tmp 2>&1
echo "--- the file"
if [ -f "$file" ]; then
	size=$(stat -f %z "$file")
	echo "RIGSIZE $size"
	n=1
	while [ "$n" -le "$CHUNKS" ]; do
		if [ $((n * 1048576)) -gt "$size" ]; then
			state=missing
		elif [ "$(dd if="$file" bs=1048576 skip=$((n - 1)) count=1 2>/dev/null | sha256)" = \
		    "$(chunk "$n" | sha256)" ]; then
			state=same
		else
			state=differs
		fi
		echo "RIGCHUNK $n $state"
		n=$((n + 1))
	done
	echo "--- bytes that are not zero in the part after the last complete chunk"
	full=$((size / 1048576))
	dd if="$file" bs=1048576 skip="$full" 2>/dev/null | tr -d '\000' | wc -c
else
	echo "RIGSIZE none"
fi
echo "--- messages of the kernel about the filesystems"
dmesg | grep -iE 'ffs|clean|fsck|mount|sd0' 2>&1
echo "--- mounted filesystems"
mount
echo "=== guest-power-check end 0"
