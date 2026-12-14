#!/bin/sh
# VT-015: run "signin": rows S-1, S-2, S-4 to S-10 (and the control run for
# S-7). Root job (agent). The file "scenario" of the job names one of
#   main      S-1, S-2, S-7 (with the control run on the default
#             configuration of the release), S-8, S-9, S-10
#   failsafe  S-4: F1, then Ctrl+Return, after the password
#   exits     S-5: a session that ends at once
#   noprog    S-6: the session script cannot be executed
# The host acts at each "ask": it captures, types the account and password,
# or presses a key (20-rows.py, the table of actions of the run). Every wait
# of the job has the end that stands in its call.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
scenario=$(cat "$DIR/scenario")
echo "=== run signin begin: $scenario"

authfile() {
	ls /etc/X11/xenodm/authdir/authfiles/A:0-* 2>/dev/null | head -1
}
# wait_until LIMIT COMMAND...: the command is repeated every second.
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
show_procs() {
	echo "--- processes of $1 ($2)"
	ps -U "$1" -o pid,ppid,args | cut -c1-120
}
access() {
	XAUTHORITY=$(authfile) xhost -display :0 2>&1 || XAUTHORITY=$(authfile) DISPLAY=:0 xhost 2>&1
}
sums() {
	(cd /etc/X11/xenodm && sha256 GiveConsole TakeConsole Xreset Xresources Xservers Xsession Xsetup_0 Xstartup xenodm-config)
}

case $scenario in
main)
	apply_overlay
fresh_home tester
	ask login-shown 600
	echo "--- S-1: xenodm, its flags, the X server"
	rcctl get xenodm flags
	cat /etc/rc.conf.local
	ps -axo pid,ppid,user,args | grep -E "xenodm|/X :0|Xorg" | grep -v grep | cut -c1-150
	echo "--- S-2: the nine default files of xenodm, checksums now"
	sums | sort
	echo "--- S-9: windows on the display at the sign-in screen"
	XAUTHORITY=$(authfile) xwininfo -display :0 -root -tree 2>&1
	echo "--- S-10: the X server and the frame buffer"
	grep -iE "wsfb|efifb|scfb|framebuffer|aperture|Using config|Screen 0|Build Operating|Current Operating" /var/log/Xorg.0.log | cut -c1-160
	sysctl machdep.allowaperture kern.securelevel 2>&1
	grep -s aperture /etc/sysctl.conf /etc/rc.conf.local || echo "no aperture setting in /etc/sysctl.conf and /etc/rc.conf.local"
	dmesg | grep -iE "efifb|wsdisplay|vga|virtio.*gpu|framebuffer" | cut -c1-120
	echo "--- S-7: access control before the key combination"
	access
	ask key-ctrl-shift-plus 60
	echo "--- S-7: access control after Ctrl+Shift+= at the sign-in screen (the widget sets the state, the server follows at the end of the sign-in)"
	access
	ask capture-after-key 60
	echo "--- S-8: sign-in as root at the sign-in screen"
	ps -axo user,args | grep -E "^root .*(Xsession|xterm|fvwm|startxfce|xfce4-session)" | grep -v grep || echo "no session process of root before"
	ask root-signin 90
	sleep 5
	echo "--- after the attempt: processes of the session of root"
	ps -axo user,pid,ppid,args | grep -E "^root .*(Xsession|xterm|fvwm|startxfce|xfce4-session|\.xsession)" | grep -v grep || echo "no session process of root after"
	echo "--- the window tree after the attempt"
	XAUTHORITY=$(authfile) xwininfo -display :0 -root -tree 2>&1 | head -12
	echo "--- the log of xenodm (lines after the start of the X server)"
	grep -n "xenodm" /var/log/xenodm.log | tail -12 | cut -c1-180
	echo "--- S-8: the authentication log"
	tail -5 /var/log/authlog | cut -c1-160
	ask capture-root-refused 60
	echo "--- S-1: sign-in of tester"
	ask signin-tester 90
	if wait_until 180 has_proc tester xfce4-session; then echo "xfce4-session of tester found"; else echo "no xfce4-session of tester within 180 s"; fi
	sleep 20
	show_procs tester "S-1, after the sign-in"
	echo "--- S-1: the log of xenodm"
	tail -8 /var/log/xenodm.log | cut -c1-180
	echo "--- S-7: access control in the session, after Ctrl+Shift+= at the sign-in screen"
	access
	echo "--- S-2: the nine default files after a session ran"
	sums | sort
	echo "--- S-2: the files of the file set (xetc.tgz)"
	mkdir /tmp/xe && (cd /tmp/xe && tar -xzpf /var/sysmerge/xetc.tgz ./etc/X11/xenodm 2>/dev/null && cd etc/X11/xenodm && sha256 GiveConsole TakeConsole Xreset Xresources Xservers Xsession Xsetup_0 Xstartup xenodm-config | sort >/tmp/set-sums)
	sums | sort >/tmp/now-sums
	if cmp -s /tmp/set-sums /tmp/now-sums; then echo "S-2: equal to the file set: yes"; else echo "S-2: equal to the file set: NO"; diff /tmp/set-sums /tmp/now-sums; fi
	echo "--- control for S-7: the release default configuration, in this snapshot only"
	rcctl stop xenodm
	echo
	rcctl set xenodm flags ""
	rcctl get xenodm flags
	rcctl start xenodm
	echo
	wait_until 60 authfile || echo "no authority file"
	ask login-shown-control 600
	echo "--- control: access control before the key combination"
	access
	ask key-ctrl-shift-plus-control 60
	ask capture-after-key-control 60
	echo "--- control: sign-in of tester with the default configuration"
	ask signin-tester-control 90
	wait_until 120 has_proc tester "." && echo "a process of tester found" || echo "no process of tester within 120 s"
	sleep 20
	show_procs tester "control"
	echo "--- control: access control in the session, after Ctrl+Shift+= with the default configuration"
	access
	;;
failsafe)
	fresh_home tester
	for key in f1 ctrl-return; do
		ask login-shown-$key 600
		echo "--- S-4: after the password, the key $key"
		ask signin-$key 90
		if wait_until 120 has_proc tester "xterm"; then echo "xterm of tester found"; else echo "no xterm of tester within 120 s"; fi
		sleep 5
		show_procs tester "S-4, key $key"
		echo "--- a desktop process of tester?"
		ps -U tester -o args | grep -E "xfce4-session|xfwm4|xfce4-panel|xfdesktop" | grep -v grep || echo "none: no desktop process of tester"
		echo "--- windows"
		XAUTHORITY=$(ls /etc/X11/xenodm/authdir/authfiles/A:0-* | head -1) xwininfo -display :0 -root -children 2>&1 | grep -E "^ +0x" | head
		ask capture-failsafe-$key 60
		echo "--- the host ends the terminal: the session ends and the sign-in screen returns"
		pkill -u tester -x xterm
		sleep 5
	done
	ask login-shown-end 600
	;;
exits)
	fresh_home tester
	echo "exit 0" >/home/tester/.xsession
	chown tester:tester /home/tester/.xsession
	chmod 755 /home/tester/.xsession
	ls -l /home/tester/.xsession
	ask login-shown 600
	echo "--- before: the greeter"
	ps -axo pid,args | grep "xenodm: :0" | grep -v grep
	ask signin-tester 90
	sleep 20
	echo "--- after the sign-in whose session ends at once"
	ps -axo pid,args | grep "xenodm: :0" | grep -v grep
	ps -U tester -o pid,args | cut -c1-100
	grep -n "xenodm" /var/log/xenodm.log | tail -8 | cut -c1-180
	ask login-shown-again 600
	XAUTHORITY=$(authfile) xwininfo -display :0 -root -tree 2>&1 | head -8
	;;
noprog)
	fresh_home tester
	mv /etc/kulea/xenodm/Xsession /etc/kulea/xenodm/Xsession.away
	ls -l /etc/kulea/xenodm
	ask login-shown 600
	ask signin-tester 90
	wait_until 90 has_proc tester "xterm" && echo "xterm of tester found" || echo "no xterm of tester within 90 s"
	sleep 5
	show_procs tester "S-6, the session script absent"
	echo "--- a desktop process of tester?"
	ps -U tester -o args | grep -E "xfce4-session|xfwm4|xfce4-panel|xfdesktop" | grep -v grep || echo "none: no desktop process of tester"
	grep -n "xenodm" /var/log/xenodm.log | tail -8 | cut -c1-180
	ask capture-failsafe-client 60
	;;
esac
echo "=== run signin end"
finish 0
