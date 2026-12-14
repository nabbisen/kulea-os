#!/bin/sh
# VT-013: exploratory test in the session (as tester). usage: sh test.sh OUTDIR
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
say "XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR"
ls -ld "$XDG_RUNTIME_DIR" >>"$R" 2>&1
say "locker query: $(xfce4-screensaver-command --query 2>&1)"
say "locker help:"
xfce4-screensaver-command --help >>"$R" 2>&1
say "ck-list-sessions:"
ck-list-sessions >>"$R" 2>&1
say "processes:"
ps -axww -o pid,user,args | grep -E "xidle|xfce4-session|polkit|console-kit|agent|ck-launch" | grep -v grep >>"$R"
say "environment of the session:"
env | grep -E "^(XDG|DBUS|DESKTOP|DISPLAY)" >>"$R"
hostcall click-menu
sleep 2
hostcall capture-explore-menu
hostcall close-menu
# the Log Out dialog, opened as a window: nothing is chosen in it
xfce4-session-logout >/dev/null 2>&1 &
sleep 8
hostcall capture-explore-logout
hostcall close-menu-2
xfce4-notifyd-config >/dev/null 2>&1 &
sleep 8
hostcall capture-explore-notify
say "notifyd settings:"
xfconf-query -c xfce4-notifyd -lv >>"$R" 2>&1
say "strings of the settings dialog:"
strings /usr/local/bin/xfce4-notifyd-config | grep -i -E "log|always|dnd|disturb" | head -40 >>"$R"
