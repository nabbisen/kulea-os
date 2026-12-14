#!/bin/sh
# VT-013: exploratory run, not evidence. It reads what the guest holds, to
# write the procedure of the rows: the option of startxfce4, the flags of
# xidle(1), the reports of the locker, the run-time directory, the property of
# the plugin "actions", the actions of polkit, and the windows of the Log Out
# dialog and of the settings of the notification service.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run explore begin"
fresh_home tester
echo "--- startxfce4"
grep -n -i "ck\|consolekit" /usr/local/bin/startxfce4
echo "--- xidle(1)"
man -T ascii xidle | col -b | sed -n 1,75p
echo "--- apmd(8): hook scripts"
man -T ascii apmd | col -b | grep -B2 -A6 -i "suspend\|/etc/apm" | head -50
echo "--- strings of the plugin actions"
strings /usr/local/lib/xfce4/panel/plugins/libactions.so | grep -E "^[+-][a-z]|^items$|switch-user|logout-dialog" | sort -u
echo "--- the configuration of the panel of the profile"
cat /usr/local/share/kulea/xdg/xfce4/panel/default.xml
echo "--- polkit actions"
pkaction | grep -i -E "consolekit|upower|xfce|login1"
echo "--- id"
id tester
id tester2
ls -ld /tmp/run /tmp/run/user /tmp/run/user/* /var/run/kulea 2>&1
ask login-shown 600
in_session t-explore.sh 600
echo "--- ck-list-sessions (root)"
ck-list-sessions 2>&1
ls -ld /tmp/run/user/*
echo "=== run explore end"
finish 0
