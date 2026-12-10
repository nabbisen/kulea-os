#!/bin/sh
# VT-032, step 2, WP-3: the changes of the guest for the graphical session.
# Runs as root in the guest; 80-session.py delivers and starts it (design
# rule 1), after it has delivered /tmp/rig-agent.sh and /tmp/rig-launcher.sh
# in the same way.
#
# Every change is listed here and in the record. Each change follows the
# documentation that the guest holds; the part of it that the change follows
# is printed before the change.
#
#   S-1 is dropped: the display size is set by the guest definition
#       (decision of the architecture role on question 01). The numbers of
#       the other changes stay, as the review names them.
#   S-2 rcctl enable xenodm (/etc/rc.conf, rc.conf.local(8), rcctl(8))
#   S-3 ~tester/.xsession, owner tester, mode 0755: the lines of the readme
#       files of dbus and xfce (xenodm(1), section SESSION PROGRAM)
#   S-4 /root/rig/agent.sh, and the line that starts it in /etc/rc.local
#       (rc(8)): the agent of the rig, for the test only
#   S-5 ~tester/.rig/launcher.sh and ~tester/.config/autostart/
#       rig-launcher.desktop, owner tester: the launcher of the tests inside
#       the session, for the test only
#
# All output goes to the serial port, between "=== guest-setup begin" and
# "=== guest-setup end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-setup begin"
set -u
home=/home/tester

end() {
	echo "=== guest-setup end $1"
	exit "$1"
}

doc() {
	# doc PAGE PATTERN LINES: the lines of a manual page after an extended
	# regular expression
	echo "--- quoted: $1, after \"$2\""
	man -T ascii "$1" 2>&1 | col -b | grep -E -A "$3" -- "$2"
}

echo "--- files delivered with this program"
sha256 /tmp/rig-agent.sh /tmp/rig-launcher.sh || end 1

echo "--- /etc/boot.conf, not changed"
cat /etc/boot.conf 2>&1

echo "=== S-2 xenodm"
echo "--- quoted: /etc/rc.conf, the default of xenodm"
grep -n 'xenodm' /etc/rc.conf
doc rc.conf.local "rc.conf.local" 4
doc rcctl "^[[:space:]]*enable service" 1
doc rcctl "It is used to enable or disable service" 1
rcctl enable xenodm || end 1
echo "--- /etc/rc.conf.local after"
cat /etc/rc.conf.local

echo "=== S-3 .xsession"
echo "--- quoted: /usr/local/share/doc/pkg-readmes/dbus"
grep -A3 'graphical display manager' /usr/local/share/doc/pkg-readmes/dbus
echo "--- quoted: /usr/local/share/doc/pkg-readmes/xfce"
grep -A3 '^Startup' /usr/local/share/doc/pkg-readmes/xfce
doc xenodm "The user's .xsession file might" 2
cat >"$home/.xsession" <<'EOF'
#!/bin/sh
if [ -x /usr/local/bin/dbus-launch -a -z "${DBUS_SESSION_BUS_ADDRESS}" ]; then
	eval `dbus-launch --sh-syntax --exit-with-x11`
fi
/usr/local/bin/startxfce4
EOF
chown tester:tester "$home/.xsession"
chmod 755 "$home/.xsession"
ls -l "$home/.xsession"
cat "$home/.xsession"

echo "=== S-4 agent"
doc rc "rc.local" 3
install -d -o root -g wheel -m 700 /root/rig
install -o root -g wheel -m 600 /tmp/rig-agent.sh /root/rig/agent.sh
echo "--- /etc/rc.local before"
cat /etc/rc.local 2>&1
echo 'sh /root/rig/agent.sh &' >>/etc/rc.local
echo "--- /etc/rc.local after"
cat /etc/rc.local
ls -l /root/rig/agent.sh /etc/rc.local

echo "=== S-5 launcher"
echo "--- form of an autostart entry: the example of at-spi2-core"
cat /usr/local/share/examples/at-spi2-core/xdg/autostart/at-spi-dbus-bus.desktop
echo "--- autostart entries of the system"
ls -l /etc/xdg/autostart 2>&1
install -d -o tester -g tester -m 700 "$home/.rig" "$home/.config" "$home/.config/autostart"
install -o tester -g tester -m 600 /tmp/rig-launcher.sh "$home/.rig/launcher.sh"
cat >"$home/.config/autostart/rig-launcher.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Launcher of the tests of the rig
Exec=/bin/sh /home/tester/.rig/launcher.sh
EOF
chown tester:tester "$home/.config/autostart/rig-launcher.desktop"
chmod 600 "$home/.config/autostart/rig-launcher.desktop"
ls -lR "$home/.rig" "$home/.config"
cat "$home/.config/autostart/rig-launcher.desktop"

echo "=== documentation of the session manager, for the record"
man -T ascii xfce4-session 2>&1 | col -b

echo "=== groups of the test user, unchanged"
id tester
end 0
