#!/bin/sh
# VT-008, row S-4, on a snapshot of the guest after the start of 8.0 with the
# completion script held back: /usr/local is filled so that about 150 MB are
# free, and the completion script runs; then the filling file is removed and
# the script runs once more.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
SELF=/usr/local/libexec/kulea/kulea-upgrade
S=/var/db/kulea/helper
LEFT=150
state() {
	sed 's/^/  | /' $S/upgrade
	df -k /usr/local
	pkg_info -q | grep -c .
	echo "partial installations: $(pkg_info -q | grep -c '^partial-')"
	for f in /var/db/pkg/*/+CONTENTS; do
		sed -n 's/^@signer //p' $f | sed -n 1p
	done | sort | uniq -c
	cat /etc/rc.firsttime 2>/dev/null | sed 's/^/rc.firsttime: /'
}
avail=$(df -k /usr/local | awk 'NR == 2 { print $4 }')
dd if=/dev/zero of=/usr/local/vt008-fill bs=1m count=$((avail / 1024 - LEFT)) 2>/dev/null
sync
df -k /usr/local | tee "$O/s4-df-filled.txt"
measure s4-a
net_inv s4-full "$SELF"
measure s4-b
state | tee "$O/s4-full-state.txt"
rm /usr/local/vt008-fill
net_inv s4-freed "$SELF"
state | tee "$O/s4-freed-state.txt"
end_run 0
