#!/bin/sh
# VT-013, row Z-8 (review of Part 3, section 3.4): the entry Suspend of the
# Xfce session menu, chosen by an account that is not in the group wheel
# (tester2). What carries the request, whether the guest suspends, and what
# the user is shown (the captures of the host). Root job (agent): the account
# has no launcher of the rig, so the readings are those of root: the bus, the
# list of processes, process accounting, the trace of apmd(8), the system log.
# Stand-in (design rule 5): the session record is written here, as root, in the
# form of KOS-SEC-03, section 6.2, after the sign-in, as in job-s.sh.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
user=tester2
echo "=== run z8 begin ($user)"
echo "--- kern.boottime $(sysctl -n kern.boottime); hw.physmem $(sysctl -n hw.physmem)"
echo "--- the account: $(id $user)"
echo "--- the socket of apmd: $(ls -l /var/run/apmdev)"
echo "--- apmd: $(ps -axww -o pid,args | grep 'apmd' | grep -v grep)"
echo "--- /etc/apm: $(ls -l /etc/apm | tr '\n' ';')"
echo "--- sleep-related settings: $(sysctl machdep.pwraction machdep.lidaction | tr '\n' ' ')"
echo "--- keyboards that the kernel names: $(dmesg | grep -E '^(pckbc|pckbd|pms|wskbd|ukbd|uhidev)[0-9]+ ' | tr '\n' ';')"
echo "--- the session start file of this guest (variant)"
grep -v "^#" /usr/local/libexec/kulea/xfce-session | tail -2
fresh_home $user
D=/var/log/vt013
mkdir -p $D
touch /var/account/acct
accton /var/account/acct && echo "process accounting on"
dbus-monitor --system >$D/bus.log 2>&1 &
( while :; do ps -axww -o pid,ppid,user,args | grep -E 'zzz|ZZZ|apm|kulea-|pkexec|ck-|upower|xfsm|suspend|hibern|shutdown' | grep -v -E 'grep|vt013|ps -axww' | sed "s/^/$(date +%s) /"; sleep 0.2; done >$D/ps.log 2>&1 ) &
poll=$!
ktrace -i -f /tmp/apmd.kt -p "$(pgrep -x apmd)"

ask login-shown 600
uid=$(id -u $user)
mkdir -p /var/run/kulea
printf '%s %s %s\n' "$uid" ":0" "$(date +%s)" >/var/run/kulea/session.new
chmod 644 /var/run/kulea/session.new
mv /var/run/kulea/session.new /var/run/kulea/session
echo "session record (stand-in, as root): $(ls -l /var/run/kulea/session | tr -s ' ') :: $(cat /var/run/kulea/session)"
w=0
until pgrep -U $user -x xfce4-panel >/dev/null && pgrep -U $user -x xidle >/dev/null || [ "$w" -ge 300 ]; do sleep 1; w=$((w + 1)); done
echo "panel and xidle of the session of $user after $w s"
sleep 30
snap() {
	echo "--- state $1 ($(date '+%T'), epoch $(date +%s))"
	ps -axww -o pid,user,etime,args | grep -E '[ /](xfce4-session|xfce4-panel|xfce4-screensaver|xidle|xfce4-power-manager|dbus-daemon)( |$)' | grep -v grep | cut -c1-110
	echo "X server: $(ps -axww -o pid,user,etime,args | grep -F '/usr/X11R6/bin/X :0' | grep -v grep | cut -c1-90 | tr '\n' ';')"
	echo "lock state file: $(stat -f '%N mtime %Fm' /tmp/run/user/$uid/kulea-lock-state 2>&1)"
}
snap before
echo "LockScreen of channel xfce4-session: $(su -s /bin/sh $user -c 'DISPLAY=:0 xfconf-query -c xfce4-session -p /shutdown/LockScreen' 2>&1 | head -1)"
ask capture-s-before 120
logger -t vt013 "path z8 starts"
echo "$(date '+%T') the path starts (the host clicks the entry Suspend of the session menu)"
ask sleep-z8 120
sleep 150
echo "$(date '+%T') after the wait of 150 s"
snap "after the path"
sleep 60
snap "60 s later (the host has typed and captured by now)"
ktrace -c -f /tmp/apmd.kt -p "$(pgrep -x apmd)"
kill "$poll" 2>/dev/null
echo "--- the monitor of the system bus: calls to ConsoleKit, logind, polkit, UPower (of $(wc -l <$D/bus.log) lines)"
grep -E "^method call .*(ConsoleKit|login1|PolicyKit|UPower)" $D/bus.log | sed 's/serial=[0-9]* //' | cut -c1-200 | head -40
cp $D/bus.log "$OUT/bus.log"
echo "--- processes seen in the list taken every 0.2 s (without the time)"
awk '{ $1=""; print }' $D/ps.log | sort -u | cut -c1-170 | head -40
echo "--- process accounting (lastcomm): the commands of the paths"
lastcomm | grep -E "^(zzz|ZZZ|apm|apmd|kulea|pkexec|ck-|xfsm|upower)" | head -20
echo "--- system log: apmd, hook scripts, and marks of this run (with the time of the line)"
grep -E "apmd|kulea|vt013" /var/log/messages /var/log/daemon 2>/dev/null | sed 's|^/var/log/||' | grep -v "battery status" | tail -40
echo "--- processes of the display: $(ps -axww -o pid,etime,user,args | grep -E '[ /](Xorg|xenodm|X :0)( |$)' | cut -c1-90 | tr '\n' ';')"
for f in /var/log/Xorg.0.log.old /var/log/Xorg.0.log; do
	echo "--- $f: lines with (EE), (WW), exit, signals, and the last 8 lines"
	grep -E "\(EE\)|\(WW\)|xit|ignal|onnection|errno|detach|Removing|removed" "$f" 2>&1 | tail -15 | cut -c1-160
	tail -8 "$f" 2>&1 | cut -c1-160
done
echo "--- dmesg (the last 30 lines)"
dmesg | tail -30
echo "--- the lock state file"
stat -f "%N mtime %Fm" /tmp/run/user/*/kulea-lock-state 2>&1
echo "--- trace of apmd and its children (kdump): the calls that name the order"
kdump -T -f /tmp/apmd.kt 2>&1 | grep -E "NAMI|execve|CALL +(ioctl|kill|fork|vfork|sync)|PSIG" | grep -v -E "nanosleep|execve\(0x|RET execve|PSIG SIGCHLD|CALL fork\(\)|ld\.so|/usr/lib/lib" | sed 's/  */ /g' | cut -c1-170 | awk '/kulea-lock-state/ { n++; if (n == 1) print; else last = $0; next } { if (last != "") { print last " (the last of " n " looks)"; last = "" } print }' | head -220
cp /tmp/apmd.kt "$OUT/apmd.kt" 2>/dev/null
echo "=== run z8 end"
finish 0
