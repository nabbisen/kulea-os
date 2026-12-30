#!/bin/sh
# VT-008, row I-2, the start after the loss of power: what is there, a
# measurement, and a second request.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
state() {
	echo "release: $(sysctl -n kern.osrelease)"
	ls -ld /home/_sysupgrade /bsd.upgrade /auto_upgrade.conf /etc/rc.firsttime 2>&1
	ls -l /home/_sysupgrade 2>&1
	cat /var/db/kulea/helper/upgrade 2>&1
}
measure i-end
state | tee "$O/i2-after-cut.txt"
net_inv i2-second "sysupgrade -n -R 8.0"
state | tee "$O/i2-after-second.txt"
end_run 0
