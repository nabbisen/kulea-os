# VT-012: functions of the jobs of the session record (rows R-1 to R-6). Read
# after job-common.sh.

# look TITLE: the record, its directory, and the console devices, now
look() {
	echo "--- $1 ($(date -u +%H:%M:%S))"
	ls -ld /var/run/kulea /var/run/kulea/* 2>&1
	if [ -f /var/run/kulea/session ]; then echo "record: $(cat /var/run/kulea/session)"; else echo "record: none"; fi
	ls -l /dev/console /dev/ttyC4
}

# record_of UID [LIMIT]: waits at most LIMIT s (60) for a record of that user
record_of() {
	_n=0
	while [ "$(cut -d' ' -f1 /var/run/kulea/session 2>/dev/null)" != "$1" ] && [ $_n -lt "${2:-60}" ]; do
		sleep 1
		_n=$((_n + 1))
	done
	echo "waited $_n s for a record of user $1: $(cat /var/run/kulea/session 2>&1)"
}

# logout_of NAME: asks the desktop of NAME to sign out, as its menu does
logout_of() {
	_pid=$(pgrep -U "$1" -x xfce4-session | head -n 1)
	_vars=$(echo $(ps -ww -e -o args -p "$_pid" | tail -n 1 | tr ' ' '\n' |
	    grep -E '^(DISPLAY|DBUS_SESSION_BUS_ADDRESS|XAUTHORITY)='))
	echo "sign out of $1 (xfce4-session $_pid)"
	su -l "$1" -c "env $_vars xfce4-session-logout --logout --fast"
	echo "status $?"
}

# the processes of the display manager and of the session
tree() {
	ps -axww -o pid,ppid,user,args | grep -E 'xenodm|/Xorg|/X :|Xsession|xfce4-session|vt012-helperd' | grep -v grep | cut -c1-150
}

# trace_display FILE: the arguments and environments of every program that the
# display manager and its children execute from now on
trace_display() {
	ktrace -di -t cnxX -f "$1" -p "$(pgrep -o -x xenodm)"
}

# programs FILE: what each program of the display manager was given (t-exec.py)
programs() {
	ktrace -C
	kdump -T -f "$1" >/tmp/kd.txt
	# the calls of execve(2) as kdump(1) writes them: process, name, time, path
	awk '$4 == "CALL" && $5 ~ /^execve/ { p[$1] = 1; print; next }
	    p[$1] && $4 == "NAMI" { print; next }
	    $4 == "RET" && $5 == "execve" { print; p[$1] = 0 }' /tmp/kd.txt >"$OUT/$(basename "$1")-execve.txt"
	$PY -I -B "$DIR/t-exec.py" /tmp/kd.txt session-start session-reset GiveConsole TakeConsole \
	    Xsetup_0 Xstartup Xreset Xsession
}
