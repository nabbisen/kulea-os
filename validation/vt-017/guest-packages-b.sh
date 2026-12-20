#!/bin/sh
# VT-017, WP-1, item 3: the packages of the build host. Runs as root in the
# guest; 10-guest.py delivers it through the console (as VT-032 does) and
# starts it. pkg_add(1) installs with its signature check as it is. A package
# that the local copy lacks makes it fail; the host then adds the package
# files that the guest asked for and starts this file again.
#
# Output goes to the serial port, between "=== guest-packages-b begin" and
# "=== guest-packages-b end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-packages-b begin"

URL=http://10.0.2.100/pub/OpenBSD
PACKAGES="rust cargo-generate-vendor gtk+4"

echo "--- installed packages before: $(pkg_info -q | wc -l | tr -d ' ')"
echo "--- /etc/installurl before"
cat /etc/installurl 2>&1
[ "$(cat /etc/installurl 2>/dev/null)" = "$URL" ] || echo "$URL" >/etc/installurl
echo "--- pkg_add -v -I $PACKAGES"
pkg_add -v -I $PACKAGES
status=$?
echo "--- exit status of pkg_add: $status"
echo "--- installed packages after: $(pkg_info -q | wc -l | tr -d ' ')"
echo "--- installed by request (pkg_info -mz)"
pkg_info -mz
echo "--- installed packages with their size (pkg_info -qs)"
pkg_info -qs 2>&1 | head -400
echo "--- df -k"
df -k
echo "=== guest-packages-b end $status"
