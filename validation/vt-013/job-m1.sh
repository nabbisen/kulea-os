#!/bin/sh
# VT-013, row M-1 (variant A): what the entry "Switch User" of the session menu
# does. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run m1 begin"
fresh_home tester
ask login-shown 600
in_session t-m1.sh 600
echo "--- after: the session processes, the X servers, and ConsoleKit2 ($(date))"
ps -axww -o pid,ppid,user,lstart,args | grep -E "Xorg|/X |xenodm|xfce4-session|xfce4-screensaver|xidle|lightdm|gdm" | grep -v grep | cut -c1-170
ck-list-sessions 2>&1
echo "--- the log of the session and of the display manager"
grep -i -E "switch|screensaver|lock" /home/tester/.xsession-errors /var/log/xenodm.log 2>&1 | tail -20
grep "$(date +'%b %e')" /var/log/messages /var/log/authlog | grep -i -E "switch|screensaver|xenodm|dbus" | tail -10
echo "=== run m1 end"
finish 0
