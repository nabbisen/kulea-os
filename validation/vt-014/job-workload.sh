#!/bin/sh
# VT-014 (H-003-04), WP-2 and WP-3 rows W-1 to W-5 and K-1: the reference
# workload in the session of the test account, under the login class that the
# file class names ("default", "staff", or a class file of the job). Root job
# (agent). The files of the job: class (the class name), classfile (the file,
# if there is one), activity (yes or no), and the files of the test.
#
# 1. the class is installed (a file of the job in /etc/login.conf.d) and the
#    account takes it with usermod(8); /etc/login.conf is never changed (its
#    SHA-256 stands before and after);
# 2. the profile of the browser (user.js) is put in place;
# 3. the readings (readings.sh) start before the sign-in, every 30 s;
# 4. the host signs in; the session test (t-workload.sh) starts the programs;
#    the host performs the twenty minutes of steps;
# 5. the readings stop, the results are collected.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
class=$(cat "$DIR/class")
echo "=== run workload begin: class $class, activity $(cat "$DIR/activity")"
RIG=/home/tester/.rig

echo "--- the guest: $(uname -srm); memory $(sysctl -n hw.physmem) bytes; cpus $(sysctl -n hw.ncpu); kern.maxfiles $(sysctl -n kern.maxfiles) kern.maxproc $(sysctl -n kern.maxproc) kern.maxthread $(sysctl -n kern.maxthread)"
echo "--- /etc/login.conf (before): $(sha256 /etc/login.conf)"
fresh_home tester
if [ -f "$DIR/classfile" ]; then
	install -d -o root -g wheel -m 755 /etc/login.conf.d
	install -o root -g wheel -m 644 "$DIR/classfile" "/etc/login.conf.d/$class"
	echo "--- /etc/login.conf.d/$class as installed: $(sha256 "/etc/login.conf.d/$class")"
	cat "/etc/login.conf.d/$class"
fi
echo "class before: $(userinfo tester | awk '$1 == "class" { print $2 }')"
usermod -L "$class" tester
echo "usermod -L $class tester: status $?; class now $(userinfo tester | awk '$1 == "class" { print $2 }')"
install -d -o tester -g tester -m 700 "$RIG"
install -o tester -g tester -m 600 "$DIR/limits.sh" "$RIG/limits.sh"
# the profile of the browser (an element of the workload)
install -d -o tester -g tester -m 700 /home/tester/.mozilla /home/tester/.mozilla/firefox /home/tester/.mozilla/firefox/vt014
install -o tester -g tester -m 600 "$DIR/firefox-user.js" /home/tester/.mozilla/firefox/vt014/user.js
echo "--- the files of the workload (the state before the session)"
ls -ld /home/tester/Downloads/workload /home/tester/workload
echo "--- the state of the guest before the session: $(top -b -d1 2>/dev/null | sed -n 's/^Memory: //p' | head -1); $(swapctl -sk 2>&1)"
df -k /tmp /home

# the readings of the guest, from now on
RD=$OUT
: >"$RD/readings.txt"
: >"$RD/procs.txt"
rm -f /tmp/readings.stop
nice -n 10 sh "$DIR/readings.sh" tester "$RD/readings.txt" "$RD/procs.txt" /tmp/readings.stop &
reader=$!
echo "readings started (pid $reader), every 30 s"

# the session test: like in_session of job-lib.sh, but a signal can wait for the
# host for as long as its action takes (the activity: twenty minutes)
session_run() {
	rig=$RIG
	waited=0
	while [ ! -f "$rig/ready" ] && [ "$waited" -lt 300 ]; do sleep 1; waited=$((waited + 1)); done
	if [ ! -f "$rig/ready" ]; then echo "the session was not ready within 300 s"; return 1; fi
	echo "session ready after $waited s"
	rm -rf "$rig/in" "$rig/out" "$rig/go"
	install -d -o tester -g tester -m 700 "$rig/in" "$rig/out"
	install -o tester -g tester -m 600 "$DIR/t-workload.sh" "$rig/in/test.sh"
	install -o tester -g tester -m 600 /dev/null "$rig/go"
	echo "test t-workload.sh started through the launcher of the session"
	waited=0
	seen=
	# the end: the file workload-ended, or 5400 s (guest clock) after the start of the test
	shown=0
	while [ ! -f "$rig/out/workload-ended" ] && [ "$waited" -lt 5400 ]; do
		# the record of the test, as far as it is written, goes to the serial port
		# (every 20 s), so that the host sees where the test is
		if [ $((waited % 20)) -eq 0 ] && [ -f "$rig/out/workload.txt" ]; then
			total=$(wc -l <"$rig/out/workload.txt" | tr -d ' ')
			if [ "$total" -gt "$shown" ]; then
				sed -n "$((shown + 1)),${total}p" "$rig/out/workload.txt" | cut -c1-200 | sed 's/^/test: /'
				shown=$total
			fi
		fi
		for s in "$rig"/out/signal-*; do
			[ -f "$s" ] || continue
			what=${s##*/signal-}
			case " $seen " in *" $what "*) continue ;; esac
			seen="$seen $what"
			case $what in activity) lim=3000 ;; *) lim=600 ;; esac
			ask "$what" "$lim"
			echo "answered" >"$rig/out/ack-$what"
		done
		sleep 1
		waited=$((waited + 1))
		# every 30 s, a sign for the host (tick): it presses a key, so that the
		# screen saver of the session does not start while no program is yet open
		# and nobody works: the user of the workload is at the computer
		[ $((waited % 30)) -eq 0 ] && say "tick-$waited"
	done
	if [ -f "$rig/out/workload-ended" ]; then echo "the test ended after $waited s"; else echo "the test did not end within 5400 s"; fi
	echo "--- the record of the test"
	cat "$rig/out/workload.txt" 2>&1
	for f in "$rig"/out/logs/*; do
		[ -f "$f" ] || continue
		echo "--- log: $(basename "$f") ($(wc -c <"$f" | tr -d ' ') bytes; the first 30 and last 10 lines)"
		head -30 "$f" | cut -c1-200
		[ "$(wc -l <"$f")" -gt 40 ] && { echo "[...]"; tail -10 "$f" | cut -c1-200; }
	done
	cp "$rig/out/workload.txt" "$OUT/workload-record.txt"
	return 0
}

ask login-shown 600
ask signin-tester 90
n=0
until ps -axo user,args | grep -E "xfce4-session" | grep -v grep | grep -q "^tester "; do
	sleep 1; n=$((n + 1)); [ "$n" -ge 180 ] && break
done
echo "xfce4-session of tester after $n s"
session_run

touch /tmp/readings.stop
sleep 35
echo "--- the limits that a process of the session read (limits.sh of the session test, if the test ran it)"
echo "--- the readings: $(wc -l <"$RD/readings.txt" | tr -d ' ') moments, $(wc -l <"$RD/procs.txt" | tr -d ' ') lines of processes"
tail -3 "$RD/readings.txt" | cut -c1-400
echo "--- the processes of tester at the end"
ps -U tester -o pid,ppid,comm,dsiz,rss | cut -c1-100
echo "--- the profile of the office suite after the run"
ls -lR /home/tester/.config/libreoffice 2>&1 | head -25
echo "--- the end of the run"
echo "--- /etc/login.conf (after): $(sha256 /etc/login.conf)"
dmesg | tail -30 | cut -c1-160
echo "--- the log of the system (messages) of this run: lines of programs of the account or of the kernel that name memory"
tail -40 /var/log/messages | cut -c1-200
tail -20 /home/tester/.xsession-errors 2>/dev/null | cut -c1-200
tail -300 /home/tester/.xsession-errors >"$OUT/xsession-errors.txt" 2>/dev/null
echo "=== run workload end"
finish 0
