#!/bin/sh
# VT-032, step 2, WP-6, item 3: what the guest receives from typed lines.
# Runs as root on the console of the guest; 78-typing.py delivers and starts
# it (design rule 1).
#
# Reads lines from the console, as the shell would, and prints each on the
# serial port as "RIGTYPED N LINE". It has no other effect. It ends after the
# line "end".
#
# All output goes to the serial port, between "=== guest-typing begin" and
# "=== guest-typing end 0".

exec 3>/dev/cua00
echo "=== guest-typing begin" >&3
n=0
while IFS= read -r line; do
	[ "$line" = end ] && break
	n=$((n + 1))
	echo "RIGTYPED $n $line" >&3
done
echo "=== guest-typing end 0" >&3
