#!/bin/sh
# VT-007, row K-5: test inside the session, as tester (in_session of
# job-lib.sh). Starts the programs of the three cases and keeps them running
# while root updates. usage: sh test.sh OUTDIR
out=$1
R=$out/k5-session.txt
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 600 ]; do sleep 1; n=$((n + 1)); done
}
n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 10
# a compiled program of an updated package
firefox-esr about:blank >/dev/null 2>&1 &
# a program of another package that uses updated libraries
mousepad >/dev/null 2>&1 &
# a program of an updated package that an interpreter runs: gdbus-codegen of
# glib2 is a Python script; its input is a named pipe that nothing writes, so
# that it keeps running
mkfifo "$HOME/.rig/k5.xml"
gdbus-codegen --body --output "$HOME/.rig/k5.c" "$HOME/.rig/k5.xml" >/dev/null 2>&1 &
sleep 60
ps -U tester -o pid,comm,args >>"$R"
hostcall capture-k5
hostcall update
sleep 5
echo "--- after the update" >>"$R"
ps -U tester -o pid,comm,args >>"$R"
