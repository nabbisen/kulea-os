#!/bin/sh
# VT-013, groups L, Z, and H: test in the session. usage: sh test.sh OUTDIR
# The case is in the file t-case of the input directory (job-s.sh lists them).
# A program of the session that has the focus before the suspend: an xterm
# whose shell reads the keyboard into a file (observer 3 of design rule 6).
# After the resume nothing here waits for the host (the network device of the
# guest does not work after a resume); the test waits for stated times.
out=$1
R=$out/s.txt
case_=$(cat "$HOME/.rig/in/t-case")
say() { echo "$@" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}
snap() {
	say "--- state $1 ($(date '+%T'), epoch $(date +%s))"
	ps -axww -o pid,user,etime,args | grep -E '[ /](Xorg|xfce4-session|xfce4-panel|xfce4-screensaver|xidle|xfce4-power-manager|xterm|dbus-daemon)( |$)' | grep -v grep | cut -c1-110 >>"$R"
	say "X server: $(ps -axww -o pid,user,etime,args | grep -F '/usr/X11R6/bin/X :0' | grep -v grep | cut -c1-90 | tr '\n' ';')"
	say "screensaver: $(xfce4-screensaver-command --query 2>&1 | head -2 | tr '\n' ' ')"
	say "lock state file: mtime $(stat -f '%Fm' "$XDG_RUNTIME_DIR/kulea-lock-state" 2>&1) content $(cat "$XDG_RUNTIME_DIR/kulea-lock-state" 2>&1)"
	say "typed.txt: $(cat "$HOME/typed.txt" 2>&1 | tr '\n' '|')"
}
wait_resume() {
	# stated end: 600 s from the request
	n=0
	if pgrep -x apmd >/dev/null; then
		while [ "$(grep -c 'apmd: system resumed' /var/log/messages)" -le "$resumes" ] && [ "$n" -lt 600 ]; do
			sleep 1
			n=$((n + 1))
		done
	else
		# apmd(8) is stopped (L-5): there is no resume line; a jump of the
		# clock of 5 s or more between two readings of 1 s is the resume
		last=$(date +%s)
		while [ "$n" -lt 600 ]; do
			sleep 1
			now=$(date +%s)
			[ $((now - last)) -ge 5 ] && break
			last=$now
			n=$((n + 1))
		done
	fi
	say "$(date '+%T') resume line of apmd seen after $n s (limit 600 s)"
}

n=0
until pgrep -x xfce4-panel >/dev/null && pgrep -x xidle >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 20
: >"$HOME/typed.txt"
xterm -geometry 60x8+100+120 -e sh -c 'cat >>"$HOME/typed.txt"' >/dev/null 2>&1 &
sleep 4
resumes=$(grep -c 'apmd: system resumed' /var/log/messages)
say "$(date '+%T') the session is up (case $case_); resumes so far: $resumes"
snap before
say "LockScreen of channel xfce4-session (/shutdown/LockScreen): $(xfconf-query -c xfce4-session -p /shutdown/LockScreen 2>&1)"
hostcall capture-s-before
case $case_ in
z4)
	for p in inactivity-on-ac inactivity-sleep-mode-on-ac inactivity-on-battery inactivity-sleep-mode-on-battery; do
		say "$p before: $(xfconf-query -c xfce4-power-manager -p /xfce4-power-manager/$p 2>&1)"
	done
	xfconf-query -c xfce4-power-manager -p /xfce4-power-manager/inactivity-on-ac -n -t uint -s 1 2>&1 | head -2 >>"$R"
	xfconf-query -c xfce4-power-manager -p /xfce4-power-manager/inactivity-sleep-mode-on-ac -n -t uint -s 1 2>&1 | head -2 >>"$R"
	say "properties of the channel after the change:"
	xfconf-query -c xfce4-power-manager -l -v >>"$R" 2>&1
	say "$(date '+%T') waiting for the idle suspend (no input; limit 600 s)"
	;;
esac
say "$(date '+%T') the path starts"
logger -t vt013 "path $case_ starts"
case $case_ in
z1) hostcall sleep-z1; zzz >>"$R" 2>&1; say "$(date '+%T') zzz returned" ;;
l4) hostcall stop-receiver; hostcall sleep-l4; zzz >>"$R" 2>&1; say "$(date '+%T') zzz returned" ;;
z2 | z3m | z3d | z4) hostcall "sleep-$case_" ;;
z5) hostcall set-pwraction; hostcall sleep-z5 ;;
h1) hostcall hib-h1; ZZZ >>"$R" 2>&1; say "$(date '+%T') ZZZ returned" ;;
h2) hostcall hib-h2 ;;
esac
wait_resume
say "$(date '+%T') after the wake"
snap "after the wake, first reading"
sleep 75
snap "75 s later (the host has typed and captured by now)"
say "$(date '+%T') the end of the test"
