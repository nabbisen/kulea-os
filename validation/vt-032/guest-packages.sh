#!/bin/sh
# VT-032, step 2, WP-1: installation of the packages of the graphical session
# in the guest. Runs as root in the guest; 80-session.py delivers and starts
# it (design rule 1).
#
# 1. /etc/installurl names the local copy that the service of the rig offers,
#    as in VT-027. The content before the change is printed.
# 2. pkg_add(1) installs the packages that the session needs, with its
#    signature check as it is (design rule 4). It decides what else it needs.
#    A package that the local copy lacks makes it fail; the host then adds the
#    package to the local copy (22-packages.sh) and starts this file again.
# 3. The installed packages are listed.
#
# All output goes to the serial port, between "=== guest-packages begin" and
# "=== guest-packages end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-packages begin"

URL=http://10.0.2.100/pub/OpenBSD
PACKAGES="xfce mousepad py3-atspi"

echo "--- /etc/installurl before"
cat /etc/installurl 2>&1
if [ "$(cat /etc/installurl 2>/dev/null)" != "$URL" ]; then
	echo "$URL" >/etc/installurl
fi
echo "--- /etc/installurl"
cat /etc/installurl

echo "--- pkg_add -v -I $PACKAGES"
pkg_add -v -I $PACKAGES
status=$?
echo "--- exit status of pkg_add: $status"

echo "--- installed packages (pkg_info -mz)"
pkg_info -mz
echo "=== guest-packages end $status"
