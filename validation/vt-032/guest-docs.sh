#!/bin/sh
# VT-032, step 2, WP-3: the documentation that the installed packages and the
# base system provide for the graphical session. Runs as root in the guest;
# 80-session.py delivers and starts it (design rule 1). It changes nothing.
#
# The session is set up from this text only (H-001-04, WP-3, item 2).
#
# All output goes to the serial port, between "=== guest-docs begin" and
# "=== guest-docs end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-docs begin"

echo "--- packages installed on request (pkg_info -m)"
pkg_info -m
echo "--- installed packages, and those with a signature in their packing list"
ls /var/db/pkg | wc -l
grep -l '^@digital-signature' /var/db/pkg/*/+CONTENTS | wc -l
echo "--- signature lines of the packages installed on request"
for p in $(pkg_info -mq); do
	grep -H '^@digital-signature' "/var/db/pkg/$p/+CONTENTS"
done

echo "--- readme files of the packages"
ls -l /usr/local/share/doc/pkg-readmes/
for f in /usr/local/share/doc/pkg-readmes/*; do
	echo "--- $f"
	cat "$f"
done

echo "--- documentation directories of the accessibility packages"
ls -ld /usr/local/share/doc/*at-spi* /usr/local/share/doc/*atk* \
    /usr/local/share/doc/*atspi* 2>&1

echo "--- files of the packages at-spi2-core and py3-atspi"
pkg_info -L at-spi2-core py3-atspi 2>&1

echo "--- programs of the X Window System"
ls -l /usr/X11R6/bin/X /usr/X11R6/bin/Xorg /usr/X11R6/bin/glxinfo \
    /usr/X11R6/bin/xenodm 2>&1

echo "--- configuration of xenodm"
ls -l /etc/X11/xenodm/
for f in GiveConsole TakeConsole Xsession Xsetup_0 Xstartup Xreset; do
	echo "--- /etc/X11/xenodm/$f"
	cat "/etc/X11/xenodm/$f" 2>&1
done

for page in xenodm startxfce4 Xsession; do
	echo "--- manual page $page"
	man -T ascii "$page" 2>&1 | col -b
done

echo "--- manual pages of the packages of the session"
for p in xfce xfce4-session at-spi2-core py3-atspi mousepad; do
	pkg_info -L "$p" 2>/dev/null | grep '/man/'
done

echo "=== guest-docs end 0"
