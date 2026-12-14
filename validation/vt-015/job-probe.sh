#!/bin/sh
# VT-015: exploratory run. The job of root; it only reads. It prints the
# state of xenodm and of the X server, waits for the sign-in of the host,
# and prints the processes of the session. Output goes to the serial port.

DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"

echo "=== probe begin"
fresh_home tester
echo "--- xenodm and the X server"
ps -axo pid,ppid,user,args | grep -E 'xenodm|/X |Xorg' | grep -v grep
rcctl get xenodm flags
auth=$(ls /etc/X11/xenodm/authdir/authfiles/A:0-* | head -1)
export XAUTHORITY=$auth
xhost -display :0 2>&1 || xhost 2>&1 | head -3
ask login-shown 120
echo "--- after the sign-in"
sleep 25
echo "--- XDG_CONFIG_DIRS in the environment of each process of tester (ps -e)"
ps -U tester -wwe -o pid,comm,args | awk '{v="-"; for (i = 3; i <= NF; i++) if ($i ~ /^XDG_CONFIG_DIRS=/) v=$i; print $1, $2, v}'
echo "--- the files that the session wrote below .config"
(cd /home/tester && find .config -type f 2>/dev/null | sort | head -60)
echo "--- the panel configuration of the user (first lines)"
grep -c "<value type=\"int\"" /home/tester/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml; grep -n "plugin-[0-9]* \|panel-[0-9]\|\"size\"" /home/tester/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml 2>&1 | head -40
echo "--- xfwm4 and xsettings of the user"
grep -n "workspace_count" /home/tester/.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml 2>&1; grep -n "ThemeName\|FontName" /home/tester/.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml 2>&1; grep -n "notification-log" /home/tester/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-notifyd.xml 2>&1
echo "--- xfconf-query: workspace_count and the theme, as tester"
su tester -c 'export DISPLAY=:0; echo skipped' 2>&1
echo "=== probe end"
finish 0
