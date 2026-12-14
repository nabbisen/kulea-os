#!/bin/sh
# kulea OS: installs the prototype of the Xfce profile in a guest of VT-015.
# Prototype of VT-015: a file of evidence, not of a product.
#
# usage: sh install.sh DIR     (as root; DIR holds profile.tar)
#
# 1. The files of profile.tar are unpacked below /: the four files of
#    /etc/kulea/xenodm, the session start file, the defaults of the profile in
#    /usr/local/share/kulea/xdg, the entries of the session menu, and the
#    session action command. The archive holds no file of the base system and
#    of no official package.
# 2. The service flags of xenodm name the configuration file of the project,
#    through rcctl(8): the one change outside these directories (KOS-ARC-04,
#    section 4.1).
# No file under /etc/X11/xenodm and no file of a package under /etc/xdg is
# changed.

dir=${1:?usage: sh install.sh DIR}
tar -tvf "$dir/profile.tar"
tar -xpf "$dir/profile.tar" -C / || exit 1
echo "--- /etc/rc.conf.local before"
cat /etc/rc.conf.local
echo "--- rcctl get xenodm, before"
rcctl get xenodm
rcctl set xenodm flags "-config /etc/kulea/xenodm/xenodm-config" || exit 1
echo "--- /etc/rc.conf.local after"
cat /etc/rc.conf.local
echo "--- rcctl get xenodm, after"
rcctl get xenodm
