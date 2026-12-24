#!/bin/sh
# VT-007, row F-3 on vt007-s with the option "nested": each failure of
# fw_update. No failure installs anything; before each one, the job states
# that no firmware package is installed.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
wait_relink
installed() {
	echo "firmware packages installed: $(pkg_info -q | grep -c firmware), files /etc/firmware/vmm*: $(ls /etc/firmware/vmm* 2>/dev/null | wc -l | tr -d ' ')"
}
one() {
	echo "=== row F-3, $1"
	installed
	measure "f3-$1-a"
	net_inv "f3-$1" "$2"
	installed
	measure "f3-$1-b"
}
echo "vmm(4) attached: $(dmesg | grep -c '^vmm0 at')"
# without -p: the host of fw_update cannot be reached
one nohost 'fw_update'
inv f3-nohost-n 'fw_update -n'
for v in badlist badpkg nopkg; do
	one "$v" "fw_update -p http://10.0.2.100/vt-007/fw-$v/8.0"
	inv "f3-$v-again" "fw_update -p http://10.0.2.100/vt-007/fw-$v/8.0"
done
echo "--- after the causes are removed"
inv f3-after 'fw_update -p http://10.0.2.100/firmware/8.0'
installed
end_run 0
