#!/bin/sh
# VT-015: test in the session: the entries of variant A (row V-7). The host
# clicks each launcher button of the panel with the pointer (usb tablet); the
# observer of the effect is the system log, which the job reads as root after
# the test (the session action command of the prototype writes one line with
# logger(1)). usage: sh test.sh OUTDIR
out=$1
R=$out/entries.txt

hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 150 ]; do sleep 1; n=$((n + 1)); done
}
say() { echo "$@" >>"$R"; }

n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 15
say "panel found after $n s; time $(date +%s)"
xfconf-query -c xfce4-panel -l -v 2>&1 | grep -E "plugins/plugin-1[0-9] " | sort -V >>"$R"
hostcall capture-entries-before
say "click on the entry Suspend at $(date +%s)"
hostcall entry-suspend
sleep 4
hostcall capture-entries-after-suspend
say "click on the entry Hibernate at $(date +%s)"
hostcall entry-hibernate
sleep 4
hostcall capture-entries-after-hibernate
say "processes of the user with the name of the command: $(ps -U "$(id -un)" -o pid,args | grep kulea-session | grep -v grep | tr '\n' ' ')"
say "--- the end of the test"
