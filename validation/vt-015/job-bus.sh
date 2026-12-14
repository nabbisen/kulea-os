#!/bin/sh
# VT-015, addition of the review of 2026-12-14, part A: run "bus" on the guest
# with the default service set (messagebus and apmd on). It is the job of the
# run "session" (job-session.sh) with the root readings that tell which daemon
# appears at which moment and what started it: the start time of each process
# (ps lstart, one second), the parent, the log lines of the system bus. The
# test in the session is t-bus.sh (t-session.sh and the reading of the
# addition). Root job (agent); the host answers as in the run "session".
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run bus begin"
apply_overlay
fresh_home tester
echo "--- the moment: boot time and now (seconds since the epoch; the job starts after the services of rc.d)"
sysctl kern.boottime
date +%s
echo "--- services started by rc.d at this moment"
rcctl ls started
echo "--- the daemons at this moment: pid, parent, start time"
ps -axo pid,ppid,user,lstart,args | grep -E "polkitd|console-kit-daemon|upowerd|dbus-daemon|apmd|xenodm|sndiod" | grep -v grep | cut -c1-150
echo "--- /etc/rc.conf.local"
cat /etc/rc.conf.local
echo "--- the files under /etc/xdg and the defaults of the profile before the test"
find /etc/xdg /usr/local/share/kulea/xdg -type f | sort | xargs sha256 >/tmp/xdg-before
wc -l /tmp/xdg-before
ask login-shown 600
in_session t-bus.sh 1100

echo "=== R-3: the processes of the session and the services of the system, 30 s after the session test"
sleep 30
date +%s
ps -axo pid,ppid,user,lstart,args | cut -c1-150
echo "--- services that rc.d started"
rcctl ls started
echo "--- services enabled by flags"
rcctl ls on

echo "=== R-4: polkit, ConsoleKit2, UPower, the system bus, apmd: at what moment each appeared, and what started it"
for d in polkitd polkit-agent-helper console-kit-daemon upowerd messagebus dbus-daemon apmd; do
	echo "--- $d"
	ps -axo pid,ppid,user,lstart,args | grep -E "$d" | grep -v grep | cut -c1-150
done
echo "--- the processes that xfce4-session and the session started, with their start times"
ps -axo pid,ppid,user,lstart,args | grep -E "xfce4-session|xfce4-power-manager|dbus-launch|xfsettingsd" | grep -v grep | cut -c1-150
echo "--- the log lines about the system bus, the daemons and apmd (daemon log and messages)"
grep -i -E "dbus|polkit|consolekit|console-kit|upower|apmd|system-services|Activat" /var/log/daemon /var/log/messages 2>&1 | cut -c1-220 | head -60
echo "--- the service files of the system bus"
grep -H "^Exec=\|^User=\|^Name=" /usr/local/share/dbus-1/system-services/*.service 2>&1
echo "--- the rc.d scripts and the system bus socket"
ls -l /etc/rc.d/messagebus /etc/rc.d/apmd /var/run/dbus 2>&1
ls /dev/apm* 2>&1
echo "--- apmd, if it runs: its state"
apm 2>&1 | head -6

echo "=== D-3: the files under /etc/xdg and the defaults of the profile after the test"
find /etc/xdg /usr/local/share/kulea/xdg -type f | sort | xargs sha256 >/tmp/xdg-after
if cmp -s /tmp/xdg-before /tmp/xdg-after; then echo "no file under /etc/xdg and no default of the profile changed: yes"; else echo "changed: NO"; diff /tmp/xdg-before /tmp/xdg-after; fi

echo "=== R-5: files with the set-user-ID or set-group-ID bit that a package owns"
for fs in $(mount | awk '$5 == "ffs" {print $3}'); do
	find "$fs" -xdev \( -perm -4000 -o -perm -2000 \) -type f 2>/dev/null
done | sort | while read f; do
	p=$(pkg_info -E "$f" 2>/dev/null | head -1 | sed 's/^.*: //')
	echo "$(ls -ld "$f" | awk '{print $1, $3, $4}') $f ${p:+package $p}${p:-base}"
done
echo "=== run bus end"
finish 0
