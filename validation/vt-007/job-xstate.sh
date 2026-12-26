#!/bin/sh
# VT-007, second part: the state of a system after a start, and after a means
# of repair. The parameters are the file "param" of the job:
#   TOOL    the tool of the row
#   MEANS   0: no repair, only the state (the reference "before" and the state
#           after a removal of power); 1: the first means of repair; 2: the
#           second (H-005-02, section 5, design item 6)
#   CMD     the command of the row
#   PATCH   the interrupted patch, for the second means of syspatch
#   MOUNT   mount points that are mounted with the option "sync" first
# A run of this job is made in a start of its own.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/xlib.sh"
. "$DIR/param"
begin_run
# what /etc/rc wrote to the console during this start; lines of the processor
# are dropped
# The buffer is of a fixed size. After a long check of the file systems the
# first lines have left it: then all of it is taken, and the file says so.
dmesg -s >/mnt/console
{
	if grep -q '^Automatic boot in progress' /mnt/console; then
		sed -n '/^Automatic boot in progress/,/^starting local daemons/p' /mnt/console
	else
		echo '# the first lines of this start have left the message buffer'
		sed -n '1,/^starting local daemons/p' /mnt/console
	fi
} | grep -v -e '^cpu' -e 'MHz' -e 'GHz' >"$O/start.txt"
cat "$O/start.txt"
mount >"$O/mount.txt"
wait_relink
[ -n "$MOUNT" ] && mounted sync
case $MEANS in
0)
	state state
	;;
1 | 2)
	if [ "$MEANS" = 2 ] && [ "$TOOL" = syspatch ]; then
		_n=0
		while syspatch -l | grep -qx "$PATCH" && [ "$_n" -lt 40 ]; do
			_n=$((_n + 1))
			inv "revert-$_n" 'syspatch -r' || break
			wait_relink
		done
		echo "reverted: $_n" >"$O/reverted.txt"
	elif [ "$MEANS" = 2 ]; then
		inv means-pkgcheck 'pkg_check -f -I'
	fi
	inv means-run "$CMD"
	state repaired
	;;
esac
end_run 0
