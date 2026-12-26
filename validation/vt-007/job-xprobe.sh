#!/bin/sh
# VT-007, second part, WP-1: facts of a guest from which the procedure is
# fixed before the first run: for every installed package the number of its
# files, its size, and the packages that require it; the mount options; and
# what the manuals of the guest say of the modes that the rows use. It changes
# nothing.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
mount >"$O/mount.txt"
cat "$O/mount.txt"
for d in /var/db/pkg/*; do
	n=$(grep -cv '^@' "$d/+CONTENTS")
	s=$(sed -n 's/^@size //p' "$d/+CONTENTS" | awk '{t += $1} END {printf "%.0f", t}')
	r=$(grep -c . "$d/+REQUIRED_BY" 2>/dev/null)
	echo "${d##*/} $n $s ${r:-0}"
done >"$O/packages.txt"
for d in /var/db/pkg/*; do
	sed -n 's/^@depend [^:]*:[^:]*:/'"${d##*/}"' /p' "$d/+CONTENTS"
done >"$O/depends.txt"
ls /var/db/pkg | wc -l
# the messages of /etc/rc on the console, as job-xstate.sh takes them
dmesg -s | sed -n '/^Automatic boot in progress/,/^starting local daemons/p' |
    grep -v '^cpu' >"$O/start.txt"
cat "$O/start.txt"
for page in pkg_check pkg_add dmesg syspatch; do
	man "$page" 2>/dev/null | col -b >"$O/man-$page.txt"
done
cp /usr/sbin/fw_update "$O/fw_update.sh"
end_run 0
