#!/bin/sh
# VT-013: second exploratory test in the session. usage: sh test.sh OUTDIR
out=$1
R=$out/explore.txt
say() { echo "$@" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}
n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 15
ck-list-sessions >"$out/ck.txt" 2>&1
say "ck-list-sessions: status $?, $(wc -c <"$out/ck.txt") bytes"
xfce4-notifyd-config >/dev/null 2>&1 &
sleep 8
hostcall click-logtab
sleep 2
hostcall capture-explore-logtab
