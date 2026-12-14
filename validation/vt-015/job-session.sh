#!/bin/sh
# VT-015: run "session": rows D-3, D-4, V-3, V-4, V-6, V-8, V-9 (test
# t-session.sh in the session), and, while that session is up, the root
# lists of rows R-3 to R-6. Root job (agent). The host types the password at
# the screen lock when the test asks (20-rows.py, actions of the run).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run session begin"
apply_overlay
fresh_home tester
echo "--- before: the files under /etc/xdg and the defaults of the profile"
find /etc/xdg /usr/local/share/kulea/xdg -type f | sort | xargs sha256 >/tmp/xdg-before
wc -l /tmp/xdg-before
ask login-shown 600
in_session t-session.sh 900

echo "=== V-7: what the entries of variant A ran (the session action command writes to the system log)"
grep kulea-session-action /var/log/messages | tail -5

echo "=== D-3: the files under /etc/xdg and the defaults of the profile after the changes of the user"
find /etc/xdg /usr/local/share/kulea/xdg -type f | sort | xargs sha256 >/tmp/xdg-after
if cmp -s /tmp/xdg-before /tmp/xdg-after; then echo "no file under /etc/xdg and no default of the profile changed: yes"; else echo "changed: NO"; diff /tmp/xdg-before /tmp/xdg-after; fi

echo "=== R-3: the processes of the session and the services of the system, 30 s after the session test"
sleep 30
ps -axo pid,ppid,user,args | cut -c1-140
echo "--- services that rc.d started"
rcctl ls started
echo "--- services enabled by flags"
rcctl ls on

echo "=== R-4: polkit, ConsoleKit2, UPower"
for d in polkitd polkit-agent-helper console-kit-daemon upowerd messagebus dbus-daemon apmd; do
	echo "--- $d"
	ps -axo pid,ppid,user,args | grep -E "$d" | grep -v grep | cut -c1-140
done
echo "--- how each is started: the rc.d scripts and the service files of the system bus"
ls /etc/rc.d | grep -E "messagebus|consolekit|upower|polkit|apmd"
ls /usr/local/share/dbus-1/system-services/ 2>&1
grep -H "^Exec=\|^User=" /usr/local/share/dbus-1/system-services/*.service 2>&1
ls /etc/rc.d /usr/local/etc/rc.d 2>&1 | grep -iE "polkit|console|upower"
echo "--- packages"
pkg_info | grep -iE "polkit|consolekit|upower|dbus|apm"

echo "=== R-5: files with the set-user-ID or set-group-ID bit that a package owns"
for fs in $(mount | awk '$5 == "ffs" {print $3}'); do
	find "$fs" -xdev \( -perm -4000 -o -perm -2000 \) -type f 2>/dev/null
done | sort | while read f; do
	p=$(pkg_info -E "$f" 2>/dev/null | head -1 | sed 's/^.*: //')
	echo "$(ls -ld "$f" | awk '{print $1, $3, $4}') $f ${p:+package $p}${p:-base}"
done

echo "=== R-6: the authorization rules of installed packages (polkit)"
ls -l /usr/local/share/polkit-1/actions /usr/local/share/polkit-1/rules.d /etc/polkit-1/rules.d /usr/local/etc/polkit-1/rules.d 2>&1 | head -80
for f in /usr/local/share/polkit-1/actions/*.policy; do
	[ -f "$f" ] || continue
	echo "--- $f ($(pkg_info -E "$f" 2>/dev/null))"
	awk '/<action id=/{id=$0} /<allow_any>|<allow_inactive>|<allow_active>/{print id, $0}' "$f" | sed 's/[[:space:]]\+/ /g'
done
for f in /usr/local/share/polkit-1/rules.d/*.rules /etc/polkit-1/rules.d/*.rules /usr/local/etc/polkit-1/rules.d/*.rules; do
	[ -f "$f" ] || continue
	echo "--- $f ($(pkg_info -E "$f" 2>/dev/null))"
	cat "$f"
done
echo "=== run session end"
finish 0
