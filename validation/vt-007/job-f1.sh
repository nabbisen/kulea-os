#!/bin/sh
# VT-007, row F-1: fw_update -n and -l on vt007-s. The guest is started with
# or without the option "nested" of the rig: with it, the guest has the device
# that the firmware of the local copy is for (vmm(4)). Nothing of dmesg is
# printed. FWURL names the firmware directory of the service of the rig.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/param"
begin_run
wait_relink
FWURL=http://10.0.2.100/firmware/8.0
echo "=== row F-1, $DRIVER"
echo "vmm(4) attached: $(dmesg | grep -c '^vmm0 at')"
measure f1-a
net_inv f1-n-p "fw_update -n -p $FWURL"
net_inv f1-n-v "fw_update -n -v -p $FWURL"
measure f1-b
inv f1-n 'fw_update -n'
inv f1-l 'fw_update -l'
inv f1-l-p "fw_update -l -p $FWURL"
inv f1-user-n "su -fl -s /bin/sh tester -c \"fw_update -n -p $FWURL\""
inv f1-user-l 'su -fl -s /bin/sh tester -c "fw_update -l"'
console_inv f1 "fw_update -n -p $FWURL"
end_run 0
