#!/bin/sh
# VT-032, WP-6, item 3: start from a recorded disk state.
# Starts the installed guest twice from the same disk image with writes that
# do not reach the image. The first run creates a file in the guest. The
# second run looks for it. The SHA-256 of the image and of the firmware
# variable store is taken before, between, and after the runs.
#
# The procedure fails when a checksum changed, when the first run did not
# create the file, or when the second run found it.
#
# usage: sh validation/vt-032/60-disk-state.sh NAME
#
#   NAME   name of the installation run whose disk image is used

. validation/vt-032/lib.sh

[ $# -eq 1 ] || die "usage: 60-disk-state.sh NAME"
name=$1
disk=$WORK/guests/$name.qcow2
vars=$WORK/guests/$name.vars.fd
[ -f "$disk" ] || die "missing $disk"
[ -f "$vars" ] || die "missing $vars"

sums() {
	printf '%s %s' "$(sha256sum "$disk" | cut -d ' ' -f 1)" \
	    "$(sha256sum "$vars" | cut -d ' ' -f 1)"
}

# section RUN TITLE: what the guest of a run wrote under a title.
section() {
	tr -d '\r' < "$WORK/runs/$1/serial.log" | sed -n "/^=== $2\$/,/^=== end\$/p"
}

before=$(sums)
python3 "$HERE/50-observe.py" "$name" "$name-state-1" marker
between=$(sums)
python3 "$HERE/50-observe.py" "$name" "$name-state-2"
after=$(sums)

written=$(section "$name-state-1" "marker written by this run")
found=$(section "$name-state-2" "marker of an earlier run")

result="as expected"
[ "$before" = "$between" ] && [ "$before" = "$after" ] ||
	result="NOT AS EXPECTED: a checksum changed"
echo "$written" | grep -q '^-rw.* /root/rig-marker$' ||
	result="NOT AS EXPECTED: the first run did not create the file"
echo "$found" | grep -q 'No such file or directory' ||
	result="NOT AS EXPECTED: the second run found the file of the first"

out=$EVID/disk-state.txt
{
	echo "Start from a recorded disk state: SHA-256 of the files of the guest"
	echo
	echo "                      disk image, then variable store of the firmware"
	echo "before the runs       $before"
	echo "after the first run   $between"
	echo "after the second run  $after"
	echo
	echo "The first run, after it created /root/rig-marker in the guest:"
	echo "$written"
	echo
	echo "The second run, before it wrote anything:"
	echo "$found"
	echo
	echo "result: $result"
} > "$out.new"
mv "$out.new" "$out"

cat "$out"
[ "$result" = "as expected" ] || die "the disk state was not kept"
