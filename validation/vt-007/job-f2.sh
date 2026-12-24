#!/bin/sh
# VT-007, rows F-2 and F-5 on vt007-s with the option "nested": the
# installation of the firmware package with -p, from the service of the rig
# and from a directory in the guest; the entry of the package database; a
# second run; what tells that a restart is needed.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
wait_relink
FWURL=http://10.0.2.100/firmware/8.0
entry() {
	echo "--- the package database, $1"
	pkg_info -q | grep firmware
	for d in /var/db/pkg/*firmware*; do
		[ -d "$d" ] && ls -lnT "$d" && cat "$d/+DESC"
	done
	ls -lnT /etc/firmware/vmm* 2>&1
}
echo "=== row F-2"
echo "vmm(4) attached: $(dmesg | grep -c '^vmm0 at')"
entry before | tee "$O/f2-before.txt"
measure f2-a
net_inv f2-install "fw_update -p $FWURL"
measure f2-b
entry "after the installation" | tee "$O/f2-after.txt"
echo "=== row F-5"
echo "start of the system: $(sysctl -n kern.boottime) ($(date -r "$(sysctl -n kern.boottime)" -u '+%Y-%m-%dT%H:%M:%SZ'))" | tee "$O/f5.txt"
ls -lnTd /var/db/pkg/*firmware* | tee -a "$O/f5.txt"
ls -lnT /var/db/pkg/*firmware*/+CONTENTS | tee -a "$O/f5.txt"
echo "=== row F-2, again"
net_inv f2-again "fw_update -p $FWURL"
net_inv f2-n-after "fw_update -n -p $FWURL"
inv f2-l 'fw_update -l'
inv f2-delete 'fw_update -d vmm'
entry "after fw_update -d" >"$O/f2-deleted.txt"
mkdir -p /mnt/fw
for f in SHA256.sig vmm-firmware-1.16.3p12.tgz; do
	ftp -Vo "/mnt/fw/$f" "$FWURL/$f" >/dev/null 2>&1 || echo "not retrieved: $f"
done
chmod 755 /mnt/fw
inv f2-dir 'fw_update -p /mnt/fw'
entry "after the installation from the directory" >"$O/f2-dir-after.txt"
cat "$O/f2-dir-after.txt"
inv f2-dir-again 'fw_update -p /mnt/fw'
inv f2-delete-2 'fw_update -d vmm'
console_inv f2 "fw_update -p $FWURL"
entry "after the run at the console" >"$O/f2-tty-after.txt"
end_run 0
