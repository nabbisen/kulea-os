#!/bin/sh
# VT-008, row U-6 read again: on a copy of vt008-p, before it is armed, one
# line is put at the head of /etc/rc.local, so that the console of a start
# shows when /etc/rc runs that file. A change of the guest for the test only.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
status=0
{ echo "echo 'VT-008: /etc/rc.local runs'"; cat /etc/rc.local; } >/tmp/rc.local &&
    cat /tmp/rc.local >/etc/rc.local || status=1
sed 's/^/  | /' /etc/rc.local | tee "$O/rcl-rc-local.txt"
sync
end_run $status
