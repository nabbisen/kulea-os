#!/bin/sh
# VT-032, step 2, WP-4: transfer of files with the second disk. Runs as root
# in the guest; 77-transfer.py delivers and starts it (design rule 1).
#
# 1. The second disk is the one disk besides the root disk sd0. Its raw
#    device and the accounts that may use it are printed.
# 2. The archive of the host is read from the raw device into a new
#    directory, and the SHA-256 of each file is printed.
# 3. Two result files are made: a text file and a binary file. Their SHA-256
#    is printed, and their archive is written to the raw device.
#
# Lines for the host: "RIGFILE in|out SHA256 NAME".
# All output goes to the serial port, between "=== guest-transfer begin" and
# "=== guest-transfer end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-transfer begin"
set -u

end() {
	echo "=== guest-transfer end $1"
	exit "$1"
}

echo "--- disks"
sysctl -n hw.disknames
disks=$(sysctl -n hw.disknames | tr ',' '\n' | sed 's/:.*//' | grep -v '^sd0$')
[ "$(echo "$disks" | wc -w | tr -d ' ')" = 1 ] || { echo "not one second disk: $disks"; end 1; }
dev=/dev/r${disks}c
echo "second disk: $disks, raw device $dev"
ls -l "$dev"
echo "--- groups of the owner and of the group of the device"
id root
id tester
grep "^$(stat -f %Sg "$dev"):" /etc/group

echo "--- into the guest"
in=$(mktemp -d /tmp/in.XXXXXXXX) || end 1
(cd "$in" && tar -tvf "$dev" && tar -xf "$dev") || end 1
for f in "$in"/*; do
	echo "RIGFILE in $(sha256 -q "$f") $(basename "$f")"
done

echo "--- out of the guest"
out=$(mktemp -d /tmp/out.XXXXXXXX) || end 1
{
	echo "result text of the guest"
	uname -srm
	echo "files received:"
	(cd "$in" && sha256 -- *)
} >"$out/out-text.txt"
# The binary result: the binary file of the host twice, so that the host
# can predict it and recognize a damaged transfer.
cat "$in/in-binary.bin" "$in/in-binary.bin" >"$out/out-binary.bin" || end 1
for f in "$out"/*; do
	echo "RIGFILE out $(sha256 -q "$f") $(basename "$f")"
done
(cd "$out" && tar -cf "$dev" out-text.txt out-binary.bin) || end 1
echo "archive written to $dev"
end 0
