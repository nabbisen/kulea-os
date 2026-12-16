#!/bin/sh
# VT-013, row M-4: test in the session. usage: sh test.sh OUTDIR
# The values of the channel xfce4-session that the session reads, then the
# dialog Log Out, opened by the host with the pointer (20-rows.py) and
# captured. No input after the captures.
out=$1
R=$out/m4.txt
say() { echo "$@" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}
n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 30
say "$(date '+%T') the session is up"
say "the properties of the channel xfce4-session:"
xfconf-query -c xfce4-session -l -v >>"$R" 2>&1
for p in /shutdown/ShowSuspend /shutdown/ShowHibernate /shutdown/ShowHybridSleep /shutdown/ShowSwitchUser /shutdown/LockScreen; do
	say "$p: $(xfconf-query -c xfce4-session -p "$p" 2>&1)"
done
hostcall open-logout
sleep 2
hostcall capture-m4-dialog
hostcall close-menu-logout
sleep 3
say "$(date '+%T') the end of the test"
