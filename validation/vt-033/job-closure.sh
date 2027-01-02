#!/bin/sh
# VT-033, row A-6: the package set is installed from the package directory of
# the finished image in one run, in a copy of the assembly machine, which has
# no package, with its network interface down. sd1 holds the finished image.
# names.txt holds the names of the specification, set.txt the package files
# of the image.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
mkdir -p /vt033-image
mount -r /dev/sd1d /vt033-image || end_run 1
{
	ifconfig vio0 down
	sleep 5
	echo "--- the interface, and the routes"
	ifconfig vio0 | sed -n 1p
	route -n show -inet
} >"$O/network.txt" 2>&1
cat "$O/network.txt"
echo "installed packages before: $(pkg_info -q | wc -l | tr -d ' ')"
inv install "PKG_PATH=/vt033-image/8.0/packages/amd64/ pkg_add -I -x $(tr '\n' ' ' <"$DIR/names.txt")"
cat "$O/install.out" "$O/install.err"
pkg_info -q | sort >"$O/installed.txt"
sort "$DIR/set.txt" >/tmp/set.txt
{
	echo "set: $(wc -l </tmp/set.txt | tr -d ' ') packages; installed: $(wc -l <"$O/installed.txt" | tr -d ' ')"
	echo "--- in the set and not installed"
	comm -23 /tmp/set.txt "$O/installed.txt"
	echo "--- installed and not in the set"
	comm -13 /tmp/set.txt "$O/installed.txt"
	echo "--- end"
} >"$O/compare.txt"
cat "$O/compare.txt"
cd /
umount /vt033-image
end_run 0
