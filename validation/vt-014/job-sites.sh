#!/bin/sh
# VT-014 (H-003-04), WP-3 row W-6 (section 14.1 of the Handoff): the pages of the
# workload from several sites. Root job (agent). The files of the job: class
# (the class name, kulea-open), classfile, tabs (8 or 16), limits.sh, readings.sh,
# firefox-user.js.
#
# 1. the class is installed and the account takes it with usermod(8); /etc/login.conf
#    is never changed (its SHA-256 stands before and after);
# 2. the service: the web files of the workload (the copy that the stage content put
#    in the home directory of tester) are copied below /var/www/htdocs; httpd(8) of the
#    base system listens on the loopback address only, with one server for each of the
#    names site01.test to site16.test (the names stand in /etc/hosts for that address);
#    no package is added and nothing leaves the guest;
# 3. the readings (readings.sh) start before the sign-in, every 30 s;
# 4. the host signs in; the session test (written below) starts the browser alone, with
#    one tab for each name; the host starts the video; the readings run for 600 s
#    after that; no cycle of activity;
# 5. the readings stop, the results are collected.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
class=$(cat "$DIR/class")
tabs=$(cat "$DIR/tabs")
echo "=== run sites begin: class $class, $tabs tabs"
RIG=/home/tester/.rig

echo "--- the guest: $(uname -srm); memory $(sysctl -n hw.physmem) bytes; kern.maxfiles $(sysctl -n kern.maxfiles) kern.maxproc $(sysctl -n kern.maxproc) kern.maxthread $(sysctl -n kern.maxthread)"
echo "--- /etc/login.conf (before): $(sha256 /etc/login.conf)"
fresh_home tester
install -d -o root -g wheel -m 755 /etc/login.conf.d
install -o root -g wheel -m 644 "$DIR/classfile" "/etc/login.conf.d/$class"
echo "--- /etc/login.conf.d/$class as installed: $(sha256 "/etc/login.conf.d/$class")"
cat "/etc/login.conf.d/$class"
echo "class before: $(userinfo tester | awk '$1 == "class" { print $2 }')"
usermod -L "$class" tester
echo "usermod -L $class tester: status $?; class now $(userinfo tester | awk '$1 == "class" { print $2 }')"
install -d -o tester -g tester -m 700 "$RIG"
install -o tester -g tester -m 600 "$DIR/limits.sh" "$RIG/limits.sh"
install -d -o tester -g tester -m 700 /home/tester/.mozilla /home/tester/.mozilla/firefox /home/tester/.mozilla/firefox/vt014
install -o tester -g tester -m 600 "$DIR/firefox-user.js" /home/tester/.mozilla/firefox/vt014/user.js

# the service of the pages
echo "--- the service of the pages"
echo "/etc/hosts before: $(sha256 /etc/hosts); /etc/httpd.conf: $(ls -l /etc/httpd.conf 2>&1)"
install -d -o root -g wheel -m 755 /var/www/htdocs/workload
cp -R /home/tester/Downloads/workload/. /var/www/htdocs/workload/
chown -R root:wheel /var/www/htdocs/workload
chmod -R a+rX,go-w /var/www/htdocs/workload
bad=0
for f in /home/tester/Downloads/workload/*; do
	b=${f##*/}
	[ -f "$f" ] || continue
	[ "$(sha256 -q "$f")" = "$(sha256 -q "/var/www/htdocs/workload/$b")" ] || { echo "the copy differs: $b"; bad=1; }
done
echo "the copies of the web files agree with the files of the account: $([ $bad = 0 ] && echo yes || echo NO); $(ls /var/www/htdocs/workload | wc -l | tr -d ' ') entries"
names=
{
	echo 'types {'
	echo '	include "/usr/share/misc/mime.types"'
	echo '}'
	i=1
	while [ $i -le 16 ]; do
		n=$(printf 'site%02d.test' $i)
		names="$names $n"
		printf 'server "%s" {\n\tlisten on 127.0.0.1 port 80\n\troot "/htdocs/workload"\n}\n' "$n"
		i=$((i + 1))
	done
} >/etc/httpd.conf
# one line for each name: the resolver of the base system reads the address and at most nine
# names from a line (MAXTOKEN 10 in lib/libc/asr/asr_private.h)
for n in $names; do echo "127.0.0.1 $n" >>/etc/hosts; done
echo "/etc/hosts after: $(sha256 /etc/hosts)"
echo "--- /etc/httpd.conf (the first 8 lines of $(wc -l </etc/httpd.conf | tr -d ' '))"
head -8 /etc/httpd.conf
httpd -n -f /etc/httpd.conf
httpd -f /etc/httpd.conf
sleep 3
echo "httpd processes: $(pgrep -x httpd | wc -l | tr -d ' '); listening: $(netstat -an -f inet 2>/dev/null | grep -c 'LISTEN' ) sockets, port 80 on: $(netstat -an -f inet | awk '$6 == "LISTEN" && $4 ~ /\.80$/ { print $4 }' | tr '\n' ' ')"
echo "the service answers (the first lines of the header):"
ftp -Vo /tmp/probe.html http://site01.test/text-1.html 2>&1 | tail -2
echo "probe: $(wc -c </tmp/probe.html | tr -d ' ') bytes; the file has $(wc -c </var/www/htdocs/workload/text-1.html | tr -d ' ')"
ok=0
for n in $names; do
	if ftp -Vo /tmp/probe.html "http://$n/text-1.html" >/dev/null 2>&1 && [ "$(wc -c </tmp/probe.html | tr -d ' ')" = "$(wc -c </var/www/htdocs/workload/text-1.html | tr -d ' ')" ]; then ok=$((ok + 1)); else echo "no answer from $n"; fi
done
echo "the names that answer with the file: $ok of 16"
rm -f /tmp/probe.html
: >/var/www/logs/access.log

# the readings of the guest, from now on
RD=$OUT
: >"$RD/readings.txt"
: >"$RD/procs.txt"
rm -f /tmp/readings.stop
nice -n 10 sh "$DIR/readings.sh" tester "$RD/readings.txt" "$RD/procs.txt" /tmp/readings.stop &
reader=$!
echo "readings started (pid $reader), every 30 s"

# the session test: written here, so that the job is the only new file of the guest side
cat >/tmp/t-sites.sh <<EOF
TABS=$tabs
EOF
cat >>/tmp/t-sites.sh <<'TESTEOF'
# VT-014 W-6: the browser alone, one tab for each name (written by job-sites.sh)
out=$1
R=$out/workload.txt
L=$out/logs
mkdir -p "$L"
say() { echo "$(date -u '+%T') $*" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt "${2:-100}" ]; do sleep 1; n=$((n + 1)); done
}
windows() {
	for w in $(xprop -root _NET_CLIENT_LIST 2>/dev/null | sed 's/.*# //; s/,//g'); do
		title=$(xprop -id "$w" _NET_WM_NAME WM_NAME 2>/dev/null | sed -n 's/^[_A-Z]* *([A-Z0-9_]*) = //p; s/^[_A-Z]*(.*) = //p' | head -1)
		class=$(xprop -id "$w" WM_CLASS 2>/dev/null | sed 's/^.* = //')
		echo "$w $title $class"
	done
}
n=0
until pgrep -x xfce4-panel >/dev/null && pgrep -x xidle >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 20
say "the session is up; limits of this program: data $(ulimit -S -d) kB (upper $(ulimit -H -d)), stack $(ulimit -S -s) (upper $(ulimit -H -s)), processes $(ulimit -S -p) (upper $(ulimit -H -p)), open files $(ulimit -S -n) (upper $(ulimit -H -n))"
sh "$HOME/.rig/limits.sh" >"$out/limits-session.txt" 2>&1
pages="text-1.html text-2.html text-3.html text-4.html script-1.html script-2.html video.html document.pdf"
urls=
i=1
rep=1
while [ "$rep" -le $((TABS / 8)) ]; do
	for p in $pages; do
		urls="$urls http://$(printf 'site%02d.test' $i)/$p"
		i=$((i + 1))
	done
	rep=$((rep + 1))
done
say "tabs: $TABS; addresses:$urls"
FF=$HOME/.mozilla/firefox/vt014
firefox-esr -profile "$FF" $urls >"$L/firefox.log" 2>&1 &
echo $! >"$L/firefox.pid"
n=0
until windows | grep -q -F "Firefox"; do sleep 2; n=$((n + 2)); [ "$n" -ge 240 ] && { say "NO WINDOW Firefox within 240 s"; break; }; done
say "window Firefox after $n s"
sleep 150
say "the tabs had 150 s to load; the processes of the browser: $(pgrep -u "$(id -un)" -x firefox-esr | wc -l | tr -d ' ')"
hostcall sites-open 300
say "window start $(date +%s)"
sleep 600
say "window end $(date +%s)"
hostcall sites-end 120
if pgrep -u "$(id -un)" -x firefox-esr >/dev/null; then say "firefox-esr: running ($(pgrep -u "$(id -un)" -x firefox-esr | wc -l | tr -d ' ') processes)"; else say "firefox-esr: NOT running"; fi
echo ended >"$out/workload-ended"
TESTEOF

session_run() {
	rig=$RIG
	waited=0
	while [ ! -f "$rig/ready" ] && [ "$waited" -lt 300 ]; do sleep 1; waited=$((waited + 1)); done
	if [ ! -f "$rig/ready" ]; then echo "the session was not ready within 300 s"; return 1; fi
	echo "session ready after $waited s"
	rm -rf "$rig/in" "$rig/out" "$rig/go"
	install -d -o tester -g tester -m 700 "$rig/in" "$rig/out"
	install -o tester -g tester -m 600 /tmp/t-sites.sh "$rig/in/test.sh"
	install -o tester -g tester -m 600 /dev/null "$rig/go"
	echo "test t-sites started through the launcher of the session"
	waited=0
	seen=
	shown=0
	# the end: the file workload-ended, or 2400 s after the start of the test
	while [ ! -f "$rig/out/workload-ended" ] && [ "$waited" -lt 2400 ]; do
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
			ask "$what" 600
			echo "answered" >"$rig/out/ack-$what"
		done
		sleep 1
		waited=$((waited + 1))
		[ $((waited % 30)) -eq 0 ] && say "tick-$waited"
	done
	if [ -f "$rig/out/workload-ended" ]; then echo "the test ended after $waited s"; else echo "the test did not end within 2400 s"; fi
	echo "--- the record of the test"
	cat "$rig/out/workload.txt" 2>&1
	for f in "$rig"/out/logs/*; do
		[ -f "$f" ] || continue
		echo "--- log: $(basename "$f") ($(wc -c <"$f" | tr -d ' ') bytes; the first 30 and last 10 lines)"
		head -30 "$f" | cut -c1-200
		[ "$(wc -l <"$f")" -gt 40 ] && { echo "[...]"; tail -10 "$f" | cut -c1-200; }
	done
	cp "$rig/out/workload.txt" "$OUT/workload-record.txt"
	cp "$rig/out/limits-session.txt" "$OUT/limits-session.txt" 2>/dev/null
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
echo "--- the readings: $(wc -l <"$RD/readings.txt" | tr -d ' ') moments, $(wc -l <"$RD/procs.txt" | tr -d ' ') lines of processes"
echo "--- the requests that httpd(8) logged: server name and number of requests"
awk '{ n[$1]++ } END { for (h in n) print n[h], h }' /var/www/logs/access.log 2>&1 | sort -k2
echo "--- the processes of tester at the end"
ps -U tester -o pid,ppid,comm,dsiz,rss | cut -c1-100
echo "--- the end of the run"
echo "--- /etc/login.conf (after): $(sha256 /etc/login.conf)"
dmesg | tail -10 | cut -c1-160
tail -20 /var/log/messages | cut -c1-200
tail -300 /home/tester/.xsession-errors >"$OUT/xsession-errors.txt" 2>/dev/null
echo "=== run sites end"
finish 0
