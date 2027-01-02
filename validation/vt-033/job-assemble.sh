#!/bin/sh
# VT-033: the second half of one assembly, in the assembly machine, with the
# signed list of the project content. When the image is finished and checked,
# it is read by lib-read.sh, outside the prototype, and copied to sd3, from
# which the host takes it.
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
# the securelevel at which the jobs of this machine run
sysctl kern.securelevel >"$O/securelevel.txt"
cat "$O/securelevel.txt"
mkdir -p /vt033-inputs /vt033
if [ -f "$DIR/mutate.sh" ]; then
	# the outcome table: an input changes between the two invocations
	mount /dev/sd1a /vt033-inputs || end_run 1
	sh "$DIR/mutate.sh" /vt033-inputs >"$O/mutate.txt" 2>&1
	_made=$?
	cat "$O/mutate.txt"
	[ $_made = 0 ] || end_run 9
	umount /vt033-inputs
fi
mount -r /dev/sd1a /vt033-inputs || end_run 1
fsck -y /dev/rsd2a >/dev/null 2>&1
mount /dev/sd2a /vt033 || end_run 1
cp "$DIR/content.list.sig" /vt033/work/content.list.sig
if [ -f "$DIR/media.spec" ]; then
	# rows O-1: the second invocation gets another specification
	cp "$DIR/media.spec" /vt033/src/media.spec
	cp /vt033/src/media.spec "$O/media-spec-read.txt"
fi
rm -f /vt033/work/steps.times
if [ -f "$DIR/during.sh" ]; then
	# rows R-7: what happens beside the prototype while it runs
	sh "$DIR/during.sh" /vt033/work >"$O/during.txt" 2>&1 &
fi
run="sh /vt033/src/assemble.sh assemble /vt033/src/media.spec /vt033-inputs /vt033/work"
if [ -f "$DIR/at-console" ]; then
	. "$DIR/console-lib.sh"
	console_run assemble "$run"
	cp "$O/assemble.tty-status" "$O/assemble.status"
else
	inv assemble "$run"
	wait
	cat "$O/assemble.out" "$O/assemble.err"
fi
[ -f "$O/during.txt" ] && cat "$O/during.txt"
[ -f /vt033/work/steps.times ] && cp /vt033/work/steps.times "$O/assemble.times"
# what an invocation of assemble left: the work directory, mounts, devices
left() {
	echo "--- the work directory"
	(cd /vt033/work && find . -maxdepth 1 | sort)
	echo "--- image files, with their sizes"
	for f in /vt033/work/*.img /vt033/work/*.part; do
		[ -f "$f" ] && stat -f '%z %N' "$f"
	done
	echo "--- mounts below the work directory"
	mount | grep -c /vt033/work/
	echo "--- vnd devices in use"
	vnconfig -l | grep -v 'not in use' || echo "none"
	echo "--- the disk of the work"
	df -k /vt033
}
left >"$O/assemble-left.txt"
cat "$O/assemble-left.txt"
if [ -f "$DIR/again" ]; then
	# row R-7: a second invocation beside the .part file of the first. The
	# listing above is of what the first left: the second unmounts on its
	# way out what it finds below the same directory. The file is read before
	# and after, and the listing is taken again.
	part=$(ls /vt033/work/*.part 2>/dev/null)
	[ -f "$part" ] || end_run 9
	echo "before: $(stat -f %z "$part") bytes, SHA-256 $(sha256 -q "$part")" >"$O/again.txt"
	inv assemble-again "$run"
	cat "$O/assemble-again.out" "$O/assemble-again.err"
	echo "after:  $(stat -f %z "$part") bytes, SHA-256 $(sha256 -q "$part")" >>"$O/again.txt"
	cat "$O/again.txt"
	left >"$O/assemble-again-left.txt"
	cat "$O/assemble-again-left.txt"
fi
status=$(cat "$O/assemble.status")
IMAGE=$(ls /vt033/work/*.img 2>/dev/null)
if [ "$status" = 0 ] && [ -f "$IMAGE" ] && [ -f "$DIR/lib-read.sh" ]; then
	. "$DIR/lib-read.sh"
	read_image "$IMAGE" /vt033-inputs
	echo "--- the image to sd3"
	echo "$(date +%s) the image to sd3" >"$O/copy.times"
	dd if="$IMAGE" of=/dev/rsd3c bs=512k 2>&1 | grep -c records >/dev/null
	echo "$(date +%s) end" >>"$O/copy.times"
	stat -f %z "$IMAGE" >"$O/image.size"
	sha256 -q "$IMAGE" >"$O/image.sha256"
	echo "sha256 of the image in the guest: $(cat "$O/image.sha256")"
	dd if=/dev/rsd3c bs=512k count=$(($(cat "$O/image.size") / 524288)) 2>/dev/null |
	    sha256 -q >"$O/image-on-sd3.sha256"
	echo "sha256 of the copy on sd3:        $(cat "$O/image-on-sd3.sha256")"
fi
cd /
umount /vt033
umount /vt033-inputs
end_run "$status"
