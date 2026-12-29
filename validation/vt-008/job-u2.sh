#!/bin/sh
# VT-008, rows U-1, U-2, and U-4, on the copy of vt008-p that becomes the
# state "Armed": the prerequisites, sysupgrade -n -R 8.0 as a daemon runs it,
# what it leaves, and the start of the completion script for the first start
# of the new system. The guest is not restarted: its next start runs the
# upgrade (60-boot.py).
#
# With HOLD=1 (job-u2h.sh, row U-7) the guest is armed in the same way, but
# the line of the completion script is not appended: the script is held back.
# It cannot be taken out later, because any start of the armed disk runs the
# upgrade.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
status=0
SELF=/usr/local/libexec/kulea/kulea-upgrade
STATE=/var/db/kulea/helper/upgrade

echo "=== U-1: the prerequisites"
df -k / /usr /usr/local /var /home | tee "$O/u1-df.txt"
df -P /usr | awk 'NR==2 {print "use of /usr: " $5}'

echo "=== U-2: step U2"
measure u2-a
net_inv u2-sysupgrade "sysupgrade -n -R 8.0" || status=1
measure u2-b
{
	ls -ld /home/_sysupgrade
	ls -l /home/_sysupgrade
	ls -l /bsd.upgrade /auto_upgrade.conf /etc/rc.firsttime
} 2>&1 | tee "$O/u2-files.txt"
sed 's/^/  | /' /auto_upgrade.conf | tee "$O/u2-auto_upgrade.txt"
sed 's/^/  | /' /etc/rc.firsttime | tee "$O/u2-rc.firsttime.txt"
df -k / /usr /usr/local /var /home >"$O/u2-df.txt"

# the call for firmware that sysupgrade makes, once more and timed: the host
# of the firmware has no route from this guest
inv u2-fw_update "VNAME=8.0 fw_update -p http://firmware.openbsd.org/firmware/8.0/"

echo "=== U-4: step U3, the start of the completion script"
mkdir -p ${STATE%/*}
{
	echo "target 8.0"
	echo "repository $SERVICE/vt-008/series80/"
	echo "step armed"
} >$STATE.new && mv -f $STATE.new $STATE
# the test setting of the rig: see the head of the completion script
echo 10.0.2.100 >/etc/kulea-vt008-netcheck
if [ "${HOLD:-0}" = 1 ]; then
	echo "the completion script is held back: no line in /etc/rc.firsttime"
else
	echo "$SELF" >>/etc/rc.firsttime
fi
sed 's/^/  | /' /etc/rc.firsttime | tee "$O/u4-rc.firsttime.txt"
sed 's/^/  | /' $STATE | tee "$O/u4-state.txt"
ls -l /bsd.upgrade "$SELF" | tee "$O/u4-files.txt"
sync
end_run $status
