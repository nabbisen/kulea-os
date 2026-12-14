#!/bin/sh
# kulea OS: installs the prototype of VT-013 on top of the profile of VT-015.
# Prototype of VT-013: a file of evidence, not of a product.
#
# usage: sh install.sh DIR VARIANT   (as root; DIR holds profile.tar and,
#                                     for variant b, variant-b.tar)
#
# 1. The files of profile.tar: the three hook scripts of apmd(8) in /etc/apm
#    (deviation DEV-06), the lock command, the session action command, and the
#    start entry of the lock request receiver.
# 2. Variant b only: the session start file of variant B replaces the one of
#    variant A. It is the one difference between the variants.
# No service setting, no group, and no file of a package is changed.

dir=${1:?usage: sh install.sh DIR VARIANT}
variant=${2:?usage: sh install.sh DIR VARIANT}
tar -tvf "$dir/profile.tar"
tar -xpf "$dir/profile.tar" -C / || exit 1
if [ "$variant" = b ]; then
	tar -tvf "$dir/variant-b.tar"
	tar -xpf "$dir/variant-b.tar" -C / || exit 1
fi
echo "--- the installed files"
ls -l /etc/apm /usr/local/bin/kulea-lock /usr/local/bin/kulea-session-action \
    /usr/local/libexec/kulea/xfce-session /usr/local/share/kulea/xdg/autostart/kulea-xidle.desktop
sha256 /etc/apm/suspend /etc/apm/hibernate /etc/apm/resume /usr/local/bin/kulea-lock \
    /usr/local/bin/kulea-session-action /usr/local/libexec/kulea/xfce-session \
    /usr/local/share/kulea/xdg/autostart/kulea-xidle.desktop
echo "--- the session start file"
grep -v "^#" /usr/local/libexec/kulea/xfce-session
