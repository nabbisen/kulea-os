#!/bin/sh
# VT-001: stand-in for /sbin/mknod of the file tree of the installer. The
# prototype puts it under that one name of the changed root (backend.sh,
# "standin"). The kernel refuses mknod(2) for a device node to a process whose
# root directory was changed, so this file passes its arguments and its
# working directory to the prototype outside, waits, prints what mknod(8)
# printed there, and ends with its status. It decides nothing, and it prints
# nothing of its own when a request was answered.
#
# It uses only what the tree holds: ksh as sh, mv, sleep, cat, and rm.
#
# A request is the file $R.req: the working directory and then each argument,
# one a line. The answer is $R.out, $R.err, and, written last, $R.status.

R=/tmp/vt001/mknod/$$

# an argument with a line break cannot be written as one line
for a in "$@"; do
	case $a in
	*"
"*) exit 125 ;;
	esac
done

{
	pwd -P
	for a in "$@"; do
		print -r -- "$a"
	done
} >$R.tmp && mv $R.tmp $R.req || exit 125

# at most 600 times 0.1 s; without an answer a line is printed, because the
# script takes a call as failed by its output and not by its status
n=0
while [ ! -f $R.status ]; do
	n=$((n + 1))
	if [ $n -gt 600 ]; then
		print -r -- "mknod stand-in: no answer to the request" >&2
		rm -f $R.req
		exit 124
	fi
	sleep .1
done
cat $R.out
cat $R.err >&2
read status <$R.status
rm -f $R.out $R.err $R.status
exit $status
