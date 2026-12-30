#!/bin/sh
# VT-008, design item 8: "sysupgrade -n -R 8.0" at a text console
# (65-again.py console), on a snapshot of vt008-p, the state of row U-2.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
console_inv c-sysupgrade "sysupgrade -n -R 8.0"
{
	ls -ld /home/_sysupgrade
	ls -l /home/_sysupgrade
	ls -l /bsd.upgrade /auto_upgrade.conf /etc/rc.firsttime
} 2>&1 | tee "$O/c-sysupgrade-files.txt"
end_run 0
