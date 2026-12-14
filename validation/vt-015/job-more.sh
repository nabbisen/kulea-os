#!/bin/sh
# VT-015, addition of the review of 2026-12-14, part C (row D-1): the rest of
# the defaults of KOS-ARC-04, section 3.3: four trials, each a file of the
# profile (t-more.sh in the session). The added files of the profile are not in
# the recorded state of the guest: the job unpacks the profile of the working
# tree (overlay.tar, commit of its own before the run) in the snapshot of the
# run, and prints the checksums of the three files. Root job (agent); the host
# presses the key of the shortcut when the test asks.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run more begin"
echo "--- before the overlay: the three files do not exist in the recorded state"
ls -l /usr/local/share/kulea/xdg/mimeapps.list /usr/local/share/kulea/xdg/xfce4/helpers.rc \
    /usr/local/share/kulea/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml 2>&1
apply_overlay
echo "--- the three files after the overlay"
sha256 /usr/local/share/kulea/xdg/mimeapps.list /usr/local/share/kulea/xdg/xfce4/helpers.rc \
    /usr/local/share/kulea/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml
echo "--- /etc/xdg/xfce4/helpers.rc (the package's file) and the system log before the test"
cat /etc/xdg/xfce4/helpers.rc | grep -v '^#'
grep -c kulea-shortcut /var/log/messages
fresh_home tester
ask login-shown 600
in_session t-more.sh 600
echo "--- trial 3: what the system log holds of the shortcut after the test"
grep kulea-shortcut /var/log/messages
echo "--- the files under /etc/xdg are as installed: checksums of the four that this task reads"
sha256 /etc/xdg/xfce4/helpers.rc /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml
echo "=== run more end"
finish 0
