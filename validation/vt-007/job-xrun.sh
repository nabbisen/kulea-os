#!/bin/sh
# VT-007, second part: one run of the tool in which the rig removes the power,
# or, with CONTROL=yes, the same run to its end followed by the state of the
# system (the reference "after an uninterrupted run"). The parameters TOOL,
# CMD, and CONTROL are the file "param" of the job, and for two rows AFTER
# ("sync": sync(8) runs when the command has ended, before the end is told) and
# HOLD ("yes": after the end is told, nothing more is run; the rig removes the
# power while the job waits). With MOUNT, the file systems that it names are
# mounted with the option "sync" before the command, and in a control run with
# "nosync" again after it.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/xlib.sh"
. "$DIR/param"
begin_run
wait_relink
[ -n "$MOUNT" ] && mounted sync
: >"$O/tool.out"
: >"$O/tool.err"
rm -f /mnt/follow.stop
perl "$DIR/follow.pl" /mnt/follow.stop o "$O/tool.out" e "$O/tool.err" &
_follow=$!
sleep 1
: >/mnt/before.stamp
# what was written before the tool starts is on the disk
sync
sleep 2
echo "RIGTOOL start"
as_daemon "$CMD" </dev/null >"$O/tool.out" 2>"$O/tool.err"
_status=$?
[ "$AFTER" = sync ] && sync
echo "RIGTOOL end $_status"
[ "$HOLD" = yes ] && sleep 900
: >/mnt/follow.stop
wait "$_follow"
echo "$_status" >"$O/tool.status"
printf '%s\n' "$CMD" >"$O/tool.cmd"
if [ "$CONTROL" = yes ]; then
	[ -n "$MOUNT" ] && mounted nosync
	perl "$DIR/times.pl" "$TOOL" /mnt/before.stamp >"$O/times.txt" 2>&1
	cat "$O/times.txt"
	if [ "$TOOL" = syspatch ]; then
		cp /usr/sbin/syspatch "$O/syspatch.sh"
	fi
	state after
fi
end_run 0
