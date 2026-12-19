#!/bin/sh
# VT-014 (H-003-04), rows C-1 to C-5: the login class kulea as a file in
# /etc/login.conf.d. Root job (agent). The file scenario of the job names one of
#   c1  a session that xenodm starts (C-1)
#   c2  the fallback session (F1 after the password), then a normal session
#       with a start entry (autostart) that reads its limits (C-2)
#   c3  the class of the same name is also added to /etc/login.conf in this
#       snapshot; a session reads its limits (C-3)
#   c4  authentication styles and password hashing (C-4)
#   c5  the text console (C-5)
# Every run: the SHA-256 of /etc/login.conf before the class is installed and
# at the end; the class file is installed from the job (its SHA-256 is checked
# against the file that is committed: class.sha256); the account tester is
# changed to the class with usermod(8); the files are in the snapshot of the
# run only. The host acts at each "ask". Every wait has the end that stands in
# its call.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
scenario=$(cat "$DIR/scenario")
RIG=/home/tester/.rig
echo "=== run class begin: $scenario"

loginconf() {
	echo "--- /etc/login.conf ($1): $(sha256 /etc/login.conf)"
	echo "    entries named kulea in /etc/login.conf: $(grep -c '^kulea[:|]' /etc/login.conf)"
}
wait_until() {
	limit=$1
	shift
	n=0
	until "$@" >/dev/null 2>&1; do
		n=$((n + 1))
		[ "$n" -ge "$limit" ] && return 1
		sleep 1
	done
	return 0
}
has_proc() { ps -axo user,args | grep -E "$2" | grep -v grep | grep -q "^$1 "; }
show_file() {
	echo "--- $1"
	cat "$1" 2>&1
}
# class_of USER: the class that the password file names (userinfo(8)).
class_of() { userinfo "$1" | awk '$1 == "class" { print $2 }'; }
# env_holders: which processes of tester hold the variable that the class sets
# (setenv of the class): the environment of a process is shown by ps -e.
env_holders() {
	echo "--- processes of tester whose environment holds KULEA_CLASS_FILE (setenv of the class)"
	for p in $(pgrep -u tester); do
		if ps -wwe -p "$p" 2>/dev/null | grep -q "KULEA_CLASS_FILE="; then
			echo "$p $(ps -o comm= -p "$p") $(ps -wwe -p "$p" | tr ' ' '\n' | grep '^KULEA_CLASS_FILE=')"
		fi
	done
	echo "(of $(pgrep -u tester | wc -l | tr -d ' ') processes of tester; for comparison the variable USER is in the environment of $(for p in $(pgrep -u tester); do ps -wwe -p "$p" | grep -c ' USER=tester'; done | grep -c '^1') of them)"
}
# hash_scheme USER: scheme and cost of the password hash of USER (field 2 of
# master.passwd up to the third "$"): nothing of the hash itself.
hash_scheme() {
	awk -F: -v u="$1" '$1 == u { n = split($2, p, "$"); if (n >= 4) printf "$%s$%s$ (the hash part is not printed)", p[2], p[3]; else printf "(no hash of this form)" }' /etc/master.passwd
	# whether the hash differs from the one at the reading before (a digest of
	# the field is kept in /tmp for the comparison, and not printed)
	cur=$(awk -F: -v u="$1" '$1 == u { print $2 }' /etc/master.passwd | sha256 -q)
	if [ -f /tmp/hash.last ]; then
		if [ "$(cat /tmp/hash.last)" = "$cur" ]; then echo "; changed since the reading before: no"; else echo "; changed since the reading before: yes"; fi
	else
		echo "; (first reading)"
	fi
	echo "$cur" >/tmp/hash.last
}

echo "--- the guest: $(uname -srm); cap_mkdb database: $(ls /etc/login.conf.db 2>&1)"
loginconf before
echo "--- /etc/login.conf.d before"
ls -ld /etc/login.conf.d 2>&1
ls -l /etc/login.conf.d 2>&1
fresh_home tester
rm -f /home/tester/failsafe-limits.txt /home/tester/entry-limits.txt /home/tester/console-limits.txt
rm -rf /home/tester/.config/autostart/vt014-entry.desktop

# the class file as the commit has it
sha256 "$DIR/class-kulea" | sed 's/^SHA256 (.*) = //' >/tmp/class.have
if [ "$(cat /tmp/class.have)" != "$(cat "$DIR/class.sha256")" ]; then
	echo "the class file differs from the committed one"
	finish 1
fi
install -d -o root -g wheel -m 755 /etc/login.conf.d
install -o root -g wheel -m 644 "$DIR/class-kulea" /etc/login.conf.d/kulea
echo "--- /etc/login.conf.d/kulea as installed (checksum $(cat /tmp/class.have))"
cat /etc/login.conf.d/kulea
if [ "$scenario" = c3 ]; then
	cat "$DIR/class-kulea-in-login-conf" >>/etc/login.conf
	echo "--- C-3: the class of the same name is added to /etc/login.conf (this snapshot only)"
	loginconf "after the addition"
	tail -14 /etc/login.conf
fi
echo "--- the account tester takes the class"
echo "class before: $(class_of tester)"
usermod -L kulea tester
echo "usermod -L kulea tester: status $?; class now $(class_of tester)"
install -d -o tester -g tester -m 700 "$RIG"
install -o tester -g tester -m 600 "$DIR/limits.sh" "$RIG/limits.sh"

case $scenario in
c1 | c3)
	ask login-shown 600
	ask signin-tester 90
	if wait_until 180 has_proc tester xfce4-session; then echo "xfce4-session of tester found"; else echo "no xfce4-session of tester within 180 s"; fi
	in_session t-limits.sh 300
	env_holders
	;;
c2)
	# the fallback session first (F1 after the password), the terminal of the
	# session runs limits.sh by the typing of the host
	ask login-shown-f1 600
	ask signin-f1 90
	if wait_until 120 has_proc tester xterm; then echo "xterm of tester found"; else echo "no xterm of tester within 120 s"; fi
	sleep 5
	ps -U tester -o pid,ppid,args | cut -c1-120
	echo "--- a desktop process of tester?"
	ps -U tester -o args | grep -E "xfce4-session|xfwm4|xfce4-panel" | grep -v grep || echo "none: the fallback session"
	ask type-limits-failsafe 60
	sleep 5
	show_file /home/tester/failsafe-limits.txt
	pkill -u tester -x xterm
	sleep 5
	# the second session: a start entry of the session runs limits.sh
	cat >/home/tester/.config/autostart/vt014-entry.desktop <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=VT-014 limits
Exec=/bin/sh -c "sh /home/tester/.rig/limits.sh >/home/tester/entry-limits.txt 2>&1"
DESKTOP
	chown tester:tester /home/tester/.config/autostart/vt014-entry.desktop
	chmod 600 /home/tester/.config/autostart/vt014-entry.desktop
	echo "--- the start entry"
	cat /home/tester/.config/autostart/vt014-entry.desktop
	ask login-shown-normal 600
	ask signin-tester 90
	if wait_until 180 has_proc tester xfce4-session; then echo "xfce4-session of tester found"; else echo "no xfce4-session of tester within 180 s"; fi
	wait_until 120 test -s /home/tester/entry-limits.txt || echo "no result of the start entry within 120 s"
	show_file /home/tester/entry-limits.txt
	in_session t-limits.sh 300
	env_holders
	;;
c4)
	session_hook() {
		case $1 in
		hash-before) echo "--- C-4: scheme and cost of the hash of tester before: $(hash_scheme tester); class $(class_of tester)" ;;
		passwd-1) echo "--- C-4: passwd under the class $(class_of tester) (the host types the passwords)" ;;
		hash-after-1)
			echo "--- C-4: after passwd under the class $(class_of tester): $(hash_scheme tester)"
			usermod -L default tester
			echo "usermod -L default tester: status $?; class now $(class_of tester)"
			;;
		hash-after-2) echo "--- C-4: after passwd under the class $(class_of tester): $(hash_scheme tester)" ;;
		esac
	}
	echo "--- C-4: the class default and the class that default takes it from"
	grep -n -E "^(default|auth-defaults|auth-ftp-defaults):|localcipher|auth=" /etc/login.conf | cut -c1-150
	ask login-shown 600
	ask signin-tester 90
	if wait_until 180 has_proc tester xfce4-session; then echo "xfce4-session of tester found"; else echo "no xfce4-session of tester within 180 s"; fi
	in_session t-auth.sh 600
	echo "--- C-4: the authentication log of the run"
	tail -15 /var/log/authlog | cut -c1-170
	;;
c5)
	ask login-shown 600
	ask console-login 60
	sleep 3
	echo "--- the processes of tester after the console login"
	wait_until 60 has_proc tester "sh|ksh" && ps -U tester -o pid,ppid,tt,args | cut -c1-110
	ask type-limits-console 60
	sleep 5
	show_file /home/tester/console-limits.txt
	;;
esac

echo "--- the end of the run"
loginconf after
echo "--- /etc/login.conf.d after"
ls -l /etc/login.conf.d
cp /etc/login.conf.d/kulea "$OUT/class-file-as-installed.txt"
echo "=== run class end"
finish 0
