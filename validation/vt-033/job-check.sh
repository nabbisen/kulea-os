#!/bin/sh
# VT-033, rows K-1 to K-6 and O-1: the action "check" of the prototype on a
# copy of a finished image. sd1 is an overlay on that image, sd2 is blank and
# takes the copy. When a run has a change, this job makes it, not the
# prototype: change.sh on the two filesystems of the copy, or the file "grow",
# which lengthens the copy. The checksum of the file read is taken before and
# after every invocation; where one invocation follows another on the same
# file with nothing between, the checksum after the first is the one before the
# second.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
# design item 1: the assembly machine has no route
{
	echo "--- routes before"
	route -n show -inet
	ifconfig vio0 down
	sleep 5
	echo "--- the interface, and routes after"
	ifconfig vio0 | sed -n 1p
	route -n show -inet
} >"$O/network.txt" 2>&1
mkdir -p /vt033
fdisk -iy sd2 >/dev/null && echo '/ *' | disklabel -wAT- sd2 && newfs -q -O 2 sd2a || end_run 1
mount /dev/sd2a /vt033 || end_run 1
mkdir -p /vt033/src /vt033/copy /vt033/env /vt033/content
cp "$DIR/assemble.sh" "$DIR/media.spec" /vt033/src/
IMG=/vt033/copy/$(awk '$1 == "image" { print $2 }' /vt033/src/media.spec)
dd if=/dev/rsd1c of="$IMG" bs=512k 2>/dev/null || end_run 1
{
	echo "the copy:           $(stat -f %z "$IMG") bytes, SHA-256 $(sha256 -q "$IMG")"
	echo "the finished image: SHA-256 $(cat "$DIR/finished.sha256")"
} >"$O/copy.txt"
cat "$O/copy.txt"

attach() {
	_v=$(vnconfig -v "$IMG") || end_run 1
	vnd=$(echo "$_v" | grep -o 'vnd[0-9]*' | head -1)
}

if [ -f "$DIR/change.sh" ]; then
	attach
	mount /dev/${vnd}a /vt033/env || end_run 1
	mount /dev/${vnd}d /vt033/content || end_run 1
	sh "$DIR/change.sh" /vt033/env /vt033/content >"$O/change.txt" 2>&1
	_made=$?
	umount /vt033/env /vt033/content
	vnconfig -u $vnd
	cat "$O/change.txt"
	# a change that was not made: the row is not produced
	[ $_made = 0 ] || end_run 9
fi
if [ -f "$DIR/grow" ]; then
	_size=$((7001 * 1048576))
	printf '\0' | dd of="$IMG" bs=1 seek=$((_size - 1)) conv=notrunc 2>/dev/null
	[ "$(stat -f %z "$IMG")" = $_size ] || end_run 9
	echo "the copy lengthened to $_size bytes" >"$O/change.txt"
	cat "$O/change.txt"
fi

# measured NAME FILE COMMAND: the invocation, as a daemon or at the console,
# and the checksum of FILE before and after it.
_file= _after=
measured() {
	_before=$_after
	[ "$_file" = "$2" ] || _before=$(sha256 -q "$2")
	case $1 in
	*-console) console_run "$1" "$3" ;;
	*) inv "$1" "$3" ;;
	esac
	_file=$2
	_after=$(sha256 -q "$2")
	[ "$_before" = "$_after" ] && _same="unchanged" || _same="CHANGED"
	echo "$1: the file read is $_same (SHA-256 $_before before, $_after after)" >>"$O/unchanged.txt"
}

run="sh /vt033/src/assemble.sh check /vt033/src/media.spec $IMG"
measured check "$IMG" "$run"
status=$(cat "$O/check.status")
if [ -f "$DIR/at-console" ]; then
	. "$DIR/console-lib.sh"
	inv environment 'env | sort'
	measured check-console "$IMG" "$run"
	# the same file under the name of an image that is not finished
	mv "$IMG" "$IMG.part"
	measured check-part "$IMG.part" "$run.part"
	mv "$IMG.part" "$IMG"
	# the action "kernel" on the kernel of the installer, taken from the copy
	attach
	mount -r /dev/${vnd}d /vt033/content || end_run 1
	cp /vt033/content/8.0/amd64/bsd.rd /vt033/bsd.rd
	umount /vt033/content
	vnconfig -u $vnd
	k="sh /vt033/src/assemble.sh kernel /vt033/src/media.spec /vt033/bsd.rd"
	measured kernel /vt033/bsd.rd "$k"
	measured kernel-console /vt033/bsd.rd "$k"
fi
cat "$O/unchanged.txt"
{
	echo "--- the directory of the copy"
	(cd /vt033/copy && find . -type f | sort)
	echo "--- mounts of the copy"
	mount | grep -c -e /vt033/env -e /vt033/content -e /tmp/assemble
	echo "--- vnd devices in use"
	vnconfig -l | grep -v 'not in use' || echo "none"
} >"$O/left.txt"
cat "$O/left.txt"
cd /
umount /vt033
end_run "$status"
