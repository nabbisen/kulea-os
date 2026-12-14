#!/bin/sh
# VT-013: second exploratory run, not evidence: the start file of the session
# of Xfce and its ConsoleKit option, and the tab "Log" of the settings dialog
# of the notification service.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run explore2 begin"
fresh_home tester
echo "--- startxfce4, as installed"
ls -l /usr/local/bin/startxfce4 /usr/local/bin/ck-launch-session 2>&1
cat /usr/local/bin/startxfce4
echo "--- the readme of the package xfce"
ls /usr/local/share/doc/pkg-readmes/
cat /usr/local/share/doc/pkg-readmes/xfce* 2>&1
ask login-shown 600
in_session t-explore2.sh 600
echo "=== run explore2 end"
finish 0
