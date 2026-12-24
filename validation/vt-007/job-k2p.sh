#!/bin/sh
# VT-007, row K-2: pkg_add -u with no option, as a daemon and then at the
# console, on vt007-d (each in a run of its own: PART=daemon or console).
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/param"
begin_run
wait_relink
echo "=== row K-2, $PART"
if [ "$PART" = daemon ]; then
	net_inv k2-plain 'pkg_add -u'
else
	console_inv k2 'pkg_add -u'
fi
pkg_info -q | sort >"$O/installed-after.txt"
end_run 0
