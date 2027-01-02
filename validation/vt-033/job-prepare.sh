#!/bin/sh
# VT-033: the first half of one assembly, in the assembly machine. Disks: sd1
# holds the inputs (an overlay of this run, so that a change is made on a
# copy, design item 10), sd2 is blank and becomes the disk of the work of the
# prototype, sd3 waits for the finished image.
#
# The job carries the prototype, the specification, and the sources of the
# project content; mutate.sh, when a run has one, changes the inputs of this
# run before the prototype sees them (rows R).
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
mkdir -p /vt033-inputs /vt033
mount /dev/sd1a /vt033-inputs || end_run 1
fdisk -iy sd2 >/dev/null && echo '/ *' | disklabel -wAT- sd2 && newfs -q -O 2 sd2a || end_run 1
mount /dev/sd2a /vt033 || end_run 1
mkdir -p /vt033/src /vt033/work /vt033-inputs/content
cp "$DIR/assemble.sh" "$DIR/media.spec" /vt033/src/
# the specification as this run reads it
cp /vt033/src/media.spec "$O/media-spec-read.txt"
cp "$DIR/install.site" "$DIR/release" "$DIR/release-notes" "$DIR/notice" /vt033-inputs/content/
if [ -f "$DIR/mutate.sh" ]; then
	echo "--- the change of the inputs of this run"
	sh "$DIR/mutate.sh" /vt033-inputs >"$O/mutate.txt" 2>&1
	_made=$?
	cat "$O/mutate.txt"
	# a change that was not made: the row is not produced, and nothing is run
	[ $_made = 0 ] || end_run 9
fi
echo "--- the disks of the run"
sysctl -n hw.disknames | sed 's/:[0-9a-f]*/:DUID/g'
run="sh /vt033/src/assemble.sh prepare /vt033/src/media.spec /vt033-inputs /vt033/work"
if [ -f "$DIR/at-console" ]; then
	. "$DIR/console-lib.sh"
	inv environment 'env | sort'
	console_run environment-console 'env | sort'
	console_run prepare "$run"
	cp "$O/prepare.tty-status" "$O/prepare.status"
else
	inv prepare "$run"
	cat "$O/prepare.out" "$O/prepare.err"
fi
{
	echo "--- the work directory"
	(cd /vt033/work && find . -maxdepth 1 | sort)
	echo "--- images"
	ls /vt033/work/*.img /vt033/work/*.part 2>/dev/null || echo "none"
} >"$O/prepare-left.txt"
cat "$O/prepare-left.txt"
[ -f /vt033/work/content.list ] && cp /vt033/work/content.list "$O/content.list"
[ -f /vt033/work/steps.times ] && cp /vt033/work/steps.times "$O/prepare.times"
cd /
umount /vt033
umount /vt033-inputs
end_run "$(cat "$O/prepare.status")"
