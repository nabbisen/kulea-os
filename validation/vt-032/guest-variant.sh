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
echo "--- the directory of the relinking (review of H-001-04, 12.4, item 3)"
ls -l /usr/share/relink 2>&1
ls -l /usr/share/relink/kernel 2>&1
for dir in /usr/share/relink/kernel/*/; do
	echo "$dir: $(ls "$dir" 2>/dev/null | wc -l | tr -d ' ') files, $(du -sk "$dir" 2>/dev/null | cut -f1) KB"
	echo "  object files (*.o): $(ls "$dir" | grep -c '\.o$')," \
	    "of them empty: $(find "$dir" -name '*.o' -size 0 | wc -l | tr -d ' ')"
	echo "  the other files, with size in bytes:"
	ls -l "$dir" | awk 'NR > 1 && $NF !~ /\.o$/ {print "    " $5 "\t" $NF}'
done
if [ -f /usr/share/relink/kernel.tgz ]; then
	echo "kernel.tgz: $(stat -f %z /usr/share/relink/kernel.tgz) bytes," \
	    "$(tar -tzvf /usr/share/relink/kernel.tgz 2>/dev/null | wc -l | tr -d ' ') members," \
	    "$(tar -tzvf /usr/share/relink/kernel.tgz 2>/dev/null | awk '{s += $5} END {printf "%d", s / 1024}') KB in its members"
else
	echo "kernel.tgz: none"
fi
echo "free space of /usr in KB: $(df -k /usr | awk 'NR == 2 {print $4}')"
echo "--- relinking of the kernel"
for log in /usr/share/relink/kernel/*/relink.log; do
	echo "$log:"
	ls -l "$log" 2>&1
	tail -n 30 "$log" 2>&1
done
echo "=== guest-variant end 0"
