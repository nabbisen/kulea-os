#!/bin/sh
# VT-007, second part, row V-1: what the two preview modes of pkg_add(1) print,
# fetch, and change, run by the user "tester". No removal of power. The
# parameters of the file "param": PKG, the package that is previewed, and
# REMOVE, a package that is removed first for the purpose (empty: none).
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/xlib.sh"
. "$DIR/param"
begin_run
wait_relink
[ -n "$REMOVE" ] && inv remove "pkg_delete -I $REMOVE"
# the bytes that the network interface of the guest has received
received() {
	netstat -ibn -I vio0 | awk 'NR == 2 { print $(NF - 1) }'
}
for mode in s n; do
	measure "before-$mode"
	_b=$(received)
	inv "preview-$mode" "su -fl -s /bin/sh tester -c \"pkg_add -$mode -I -x $PKG\""
	_a=$(received)
	echo $((_a - _b)) >"$O/received-$mode.txt"
	measure "after-$mode"
done
end_run 0
