#!/bin/sh
# VT-013: third exploratory test in the session. usage: sh test.sh OUTDIR
out=$1
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}
n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 15
hostcall click-menu
sleep 2
hostcall click-menu-shutdown
sleep 4
hostcall capture-explore-shutdown
hostcall close-menu
sleep 2
xfce4-notifyd-config >/dev/null 2>&1 &
sleep 8
hostcall click-logtab
sleep 2
hostcall click-logcombo
sleep 2
hostcall capture-explore-combo
hostcall close-menu-2
