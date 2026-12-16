#!/bin/sh
# VT-013, groups L, Z, and H (answer 1.2 of the review): a path of suspend or
# hibernation, with the hook scripts of the prototype. Root job (agent). The
# file case names the row:
#   z1  zzz(8) in a terminal of the session          (Z-1, L-1, L-2, L-6)
#   z2  the launcher Suspend of the profile          (Z-2)
#   z3m the entry Suspend of the session menu        (Z-3)
#   z3d the button Suspend of the dialog Log Out     (Z-3)
#   z4  the idle suspend of the power manager        (Z-4)
#   z5  the power button, machdep.pwraction 2        (Z-5)
#   l3  no session record, sign-in screen            (L-3)
#   l4  the lock request receiver stopped            (L-4)
#   h1  ZZZ(8) in a terminal of the session          (H-1)
#   h2  the launcher Hibernate of the profile        (H-2)
# Stand-in (design rule 5): the session record is written here, as root, at
# the place and in the form of KOS-SEC-03, section 6.2, after the sign-in.
# After a resume nothing in this job waits for the host: the network device of
# the guest has no resume function, so the job waits for stated times.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
case_=$(cat "$DIR/case")
# L-5: the case l5-<path> is the path with apmd(8) stopped (rcctl stop apmd)
apm_off=no
case $case_ in l5-*) apm_off=yes; case_=${case_#l5-} ;; esac
echo "=== run s begin ($case_; apmd stopped by this run: $apm_off)"
echo "--- kern.boottime $(sysctl -n kern.boottime); hw.physmem $(sysctl -n hw.physmem); disks $(sysctl -n hw.disknames)"
echo "--- apmd: $(ps -axww -o pid,args | grep 'apmd' | grep -v grep)"
echo "--- /etc/apm: $(ls -l /etc/apm | tr '\n' ';')"
echo "--- keyboards that the kernel names: $(dmesg | grep -E '^(pckbc|pckbd|pms|wskbd|ukbd|uhidev)[0-9]+ ' | tr '\n' ';')"
echo "--- sleep-related settings: $(sysctl machdep.pwraction machdep.lidaction | tr '\n' ' ')"
echo "--- the session start file of this guest (variant)"
grep -v "^#" /usr/local/libexec/kulea/xfce-session | tail -2
fresh_home tester
if [ "$apm_off" = yes ]; then
	rcctl stop apmd
	echo "apmd stopped (rcctl stop apmd): processes now: $(pgrep -l apmd | tr '\n' ' ')"
fi

# A background watcher of root: the line "resumed" on the serial port, for the
# host, when apmd(8) logs the resume. It needs no network.
resumes=$(grep -c "apmd: system resumed" /var/log/messages)
(
	while [ "$(grep -c 'apmd: system resumed' /var/log/messages)" -le "$resumes" ]; do sleep 1; done
	echo "RIGSIGNAL test resumed-$(cat "$DIR/case" | sed 's/^h/hib-h/')"
) &
watcher=$!

case $case_ in
z5) session_hook() {
	case $1 in set-pwraction) sysctl machdep.pwraction=2; sysctl machdep.pwraction ;; esac
} ;;
l4) session_hook() {
	case $1 in stop-receiver)
		pkill -STOP -U tester -x xidle
		echo "receiver stopped: $(ps -axww -o pid,stat,args | grep '[x]idle')" ;;
	esac
} ;;
esac

D=/var/log/vt013
mkdir -p $D
# What carries each request: the monitor of the system bus, a list every 0.2 s
# of the processes that can carry a power request, and process accounting.
touch /var/account/acct
accton /var/account/acct && echo "process accounting on"
dbus-monitor --system >$D/bus.log 2>&1 &
( while :; do ps -axww -o pid,ppid,user,args | grep -E 'zzz|ZZZ|apm|kulea-|pkexec|ck-|upower|xfsm|suspend|hibern|shutdown' | grep -v -E 'grep|vt013|ps -axww' | sed "s/^/$(date +%s) /"; sleep 0.2; done >$D/ps.log 2>&1 ) &
poll=$!
[ "$apm_off" = yes ] || ktrace -i -f /tmp/apmd.kt -p "$(pgrep -x apmd)"

ask login-shown 600
if [ "$case_" != l3 ]; then
	uid=$(id -u tester)
	mkdir -p /var/run/kulea
	printf '%s %s %s\n' "$uid" ":0" "$(date +%s)" >/var/run/kulea/session.new
	chmod 644 /var/run/kulea/session.new
	mv /var/run/kulea/session.new /var/run/kulea/session
	echo "session record (stand-in, as root): $(ls -l /var/run/kulea/session | tr -s ' ') :: $(cat /var/run/kulea/session)"
	in_session t-s.sh 1200
else
	echo "no session record, sign-in screen: $(ls /var/run/kulea 2>&1)"
	echo "xidle processes: $(pgrep -l xidle | tr '\n' ' ')"
	logger -t vt013 "before zzz (case l3)"
	say sleep-l3
	sleep 3
	zzz
	echo "zzz returned at $(date +%s) (the guest runs again)"
	logger -t vt013 "after zzz (case l3)"
	sleep 40
	echo "--- processes after the resume (user, command): $(ps -axww -o user,comm | grep -E 'xenodm|Xorg' | tr '\n' ';')"
fi

[ "$apm_off" = yes ] || ktrace -c -f /tmp/apmd.kt -p "$(pgrep -x apmd)"
kill "$watcher" 2>/dev/null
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
echo "--- processes of the display (after the resume): $(ps -axww -o pid,etime,user,args | grep -E '[ /](Xorg|xenodm)( |$)' | cut -c1-90 | tr '\n' ';')"
echo "--- logs of the display server"
ls -l /var/log | grep -i -E "xorg|xenodm|x11"
for f in /var/log/Xorg.0.log.old /var/log/Xorg.0.log; do
	echo "--- $f: lines with (EE), (WW), exit, signals, and the last 8 lines"
	grep -E "\(EE\)|\(WW\)|xit|ignal|onnection|errno|detach|Removing|removed" "$f" 2>&1 | tail -15 | cut -c1-160
	tail -8 "$f" 2>&1 | cut -c1-160
done
echo "--- dmesg after the resume (the last 40 lines)"
dmesg | tail -40
echo "--- the lock state file"
stat -f "%N mtime %Fm" /tmp/run/user/*/kulea-lock-state 2>&1
cat /tmp/run/user/*/kulea-lock-state 2>&1
echo "--- trace of apmd and its children (kdump): the calls that name the order"
[ "$apm_off" = yes ] || kdump -T -f /tmp/apmd.kt 2>&1 | grep -E "NAMI|execve|CALL +(ioctl|nanosleep|kill|fork|vfork|sync)|PSIG" | grep -v -E "nanosleep|execve\(0x|RET execve|PSIG SIGCHLD|CALL fork\(\)|ld\.so|/usr/lib/lib" | sed 's/  */ /g' | cut -c1-170 | awk '/kulea-lock-state/ { n++; if (n == 1) print; else last = $0; next } { if (last != "") { print last " (the last of " n " looks)"; last = "" } print }' | head -220
[ "$apm_off" = yes ] || kdump -T -f /tmp/apmd.kt 2>&1 | grep -E "CALL +ioctl\(3,_IO\('A'" | head -5
cp /tmp/apmd.kt "$OUT/apmd.kt" 2>/dev/null
# the end of the run presses the power button; with pwraction 2 that would suspend again
[ "$case_" = z5 ] && sysctl machdep.pwraction=1
echo "=== run s end"
finish 0
