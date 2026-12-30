#!/bin/sh
# VT-008, row I-4, on a copy of vt008-p: armed as in job-u2.sh, then the
# execute permission of /bsd.upgrade is taken away, so that the boot loader
# does not start it at the next start: step U4 does not take place.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
SELF=/usr/local/libexec/kulea/kulea-upgrade
STATE=/var/db/kulea/helper/upgrade
net_inv i4-sysupgrade "sysupgrade -n -R 8.0" || end_run 1
mkdir -p ${STATE%/*}
{
	echo "target 8.0"
	echo "repository $SERVICE/vt-008/series80/"
	echo "step armed"
} >$STATE.new && mv -f $STATE.new $STATE
echo 10.0.2.100 >/etc/kulea-vt008-netcheck
echo "$SELF" >>/etc/rc.firsttime
chmod u-x /bsd.upgrade
{
	ls -l /bsd.upgrade /auto_upgrade.conf /etc/rc.firsttime
	sed 's/^/  | /' /etc/rc.firsttime
} | tee "$O/i4-armed.txt"
sync
end_run 0
