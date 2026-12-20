#!/bin/sh
# VT-017: the disk layout and the free space of the build host. No change.
exec >/dev/cua00 2>&1
echo "=== guest-disk begin"
echo "--- df -k"
df -k
echo "--- disklabel sd0"
disklabel sd0
echo "--- installed packages: $(pkg_info -q | wc -l | tr -d ' ')"
echo "--- /etc/mk.conf"
cat /etc/mk.conf 2>&1
echo "=== guest-disk end 0"
