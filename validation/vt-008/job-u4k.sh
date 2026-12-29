#!/bin/sh
# VT-008, row U-4, second part, on a snapshot of vt008-p after row P-2: whether
# /etc/rc.firsttime exists after sysupgrade with -k.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
status=0
ls -l /etc/rc.firsttime 2>&1
net_inv u4k-sysupgrade "sysupgrade -n -k -R 8.0" || status=1
if [ -e /etc/rc.firsttime ]; then
	ls -l /etc/rc.firsttime
	sed 's/^/  | /' /etc/rc.firsttime
else
	echo "/etc/rc.firsttime does not exist"
fi 2>&1 | tee "$O/u4k-rc.firsttime.txt"
ls -l /bsd.upgrade /auto_upgrade.conf 2>&1 | tee "$O/u4k-files.txt"
end_run $status
