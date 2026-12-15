#!/bin/sh
# VT-013, group O: test in the session. usage: sh test.sh OUTDIR
# The case is in the file case of the input directory. The host makes every
# click (20-rows.py). O-3: the buttons of the dialog "Log Out" are read
# through AT-SPI and captured before anything is chosen.
out=$1
R=$out/o.txt
py=$(command -v python3 || command -v python3.14)
case_=$(cat "$HOME/.rig/in/t-case")
say() { echo "$@" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}
n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 30
say "$(date '+%T') the session is up (case $case_)"
hostcall open-logout
sleep 2
"$py" "$HOME/.rig/in/t-buttons.py" "$out/buttons.txt" >>"$R" 2>&1
say "O-3: the buttons of the dialog Log Out:"
cat "$out/buttons.txt" >>"$R"
hostcall capture-o3-dialog
hostcall close-menu-logout
sleep 3
case $case_ in
member-shutdown)
	sync
	hostcall go-shutdown ;;
member-restart | nonmember-restart)
	sync
	hostcall go-restart ;;
nonmember)
	say "$(date '+%T') Shut Down of the session menu"
	hostcall try-shutdown
	say "$(date '+%T') after it: shutdown processes: $(ps -axww -o user,args | grep -E 'shutdown|halt|reboot' | grep -v -E 'grep|sh -c' | tr '\n' ' ')"
	say "$(date '+%T') Restart of the dialog Log Out"
	hostcall try-restart
	say "$(date '+%T') after it" ;;
esac
say "$(date '+%T') the end of the test"
