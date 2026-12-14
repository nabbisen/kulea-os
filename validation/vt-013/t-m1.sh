#!/bin/sh
# VT-013, row M-1: test in the session. usage: sh test.sh OUTDIR
out=$1
R=$out/m1.txt
say() { echo "$@" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}
state() {
	say "$(date '+%T') $1: locker: $(xfce4-screensaver-command --query 2>&1 | head -1)"
	ps -axww -o user,args | grep -E "screensaver|dialog|switch|greeter" | grep -v grep | cut -c1-150 >>"$R"
}
n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 30
state "before"
hostcall try-switch
sleep 2
state "after the click on Switch User"
