#!/bin/sh
# VT-007, second part: make the state from which the row XK-6 starts, on a
# copy of vt007-du: the package of the row and every package that only it needs
# are removed, by name. The names are the parameter NAMES of the file "param".
# The driver keeps the disk when this job has ended well.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/xlib.sh"
. "$DIR/param"
begin_run
wait_relink
pkg_info -q | sort >"$O/installed-before.txt"
inv make "pkg_delete -I $NAMES"
pkg_info -q | sort >"$O/installed-after.txt"
inv check 'pkg_check -n -I'
_gone=$(comm -23 "$O/installed-before.txt" "$O/installed-after.txt" | wc -l)
_named=$(echo "$NAMES" | wc -w)
echo "removed: $_gone of $_named named" >"$O/removed.txt"
cat "$O/removed.txt"
[ "$_gone" -eq "$_named" ] || end_run 1
end_run 0
