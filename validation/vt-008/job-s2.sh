#!/bin/sh
# VT-008, row S-2, on a snapshot of vt008-p: /home is filled so that the file
# sets do not fit; "sysupgrade -n -R 8.0" runs; the filling file is removed
# and the tool runs again.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
LEFT=300
avail=$(df -k /home | awk 'NR == 2 { print $4 }')
dd if=/dev/zero of=/home/vt008-fill bs=1m count=$((avail / 1024 - LEFT)) 2>/dev/null
sync
df -k /home | tee "$O/s2-df-filled.txt"
state() {
	ls -ld /home/_sysupgrade /bsd.upgrade /auto_upgrade.conf /etc/rc.firsttime 2>&1
	ls -l /home/_sysupgrade 2>&1
	df -k /home
}
measure s2-a
net_inv s2-full "sysupgrade -n -R 8.0"
measure s2-b
state | tee "$O/s2-full-files.txt"
rm /home/vt008-fill
net_inv s2-freed "sysupgrade -n -R 8.0"
state | tee "$O/s2-freed-files.txt"
end_run 0
