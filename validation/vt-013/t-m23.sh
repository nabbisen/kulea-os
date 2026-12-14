#!/bin/sh
# VT-013, rows M-2 and M-3: test in the session. usage: sh test.sh OUTDIR
out=$1
R=$out/m23.txt
say() { echo "$@" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}
n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 30
say "the panel channel, the two plugins:"
xfconf-query -c xfce4-panel -l -v | grep -E "plugin-(11|12|13)" >>"$R" 2>&1
hostcall capture-m23-panel
hostcall open-actions
hostcall capture-m23-actions
hostcall close-menu-actions
sleep 2
hostcall open-launcher
hostcall capture-m23-launcher
hostcall close-menu-launcher
