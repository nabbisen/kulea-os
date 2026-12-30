#!/bin/sh
# VT-008, row S-3, on a snapshot of vt008-p: /usr is filled to at least 91 %,
# and "sysupgrade -n -R 8.0" runs.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
add=$(df -k /usr | awk 'NR == 2 { printf "%d", (0.91 * ($3 + $4) - $3) / 1024 + 1 }')
dd if=/dev/zero of=/usr/vt008-fill bs=1m count=$add 2>/dev/null
sync
df -k /usr | tee "$O/s3-df-filled.txt"
measure s3-a
net_inv s3-sysupgrade "sysupgrade -n -R 8.0"
measure s3-b
{
	ls -ld /home/_sysupgrade /bsd.upgrade /auto_upgrade.conf /etc/rc.firsttime 2>&1
	ls -l /home/_sysupgrade 2>&1
} | tee "$O/s3-files.txt"
end_run 0
