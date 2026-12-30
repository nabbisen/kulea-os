#!/bin/sh
# VT-008, row U-6 read again: in the start that ran the upgrade
# (65-again.py start GUEST r2), the host captures the text console, which
# holds the lines of /etc/rc of that start.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
{
	echo "release: $(sysctl -n kern.osrelease)"
	sed 's/^/  | /' /var/db/kulea/helper/upgrade
} | tee "$O/r2-state.txt"
sed 's/^/  | /' /etc/rc.local | tee "$O/r2-rc-local.txt"
say console-view
sleep 30
end_run 0
