#!/bin/sh
# VT-013, group C (rows C-1, C-2, C-3): in a session of one account, which
# daemons run, what ConsoleKit2 holds for the account, what polkit answers to
# pkcheck(1) (which performs nothing), and whether an authentication agent
# runs. Root job (agent). The file account names the account and its groups:
#   wheel      tester as installed (a member of wheel)
#   shutdown   tester, a member of wheel and _shutdown (in the snapshot)
#   tester2    the account of its own group only
# The host signs the account in (20-rows.py).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
case_=$(cat "$DIR/account")
user=tester
[ "$case_" = tester2 ] && user=tester2
echo "=== run c begin ($case_)"
if [ "$case_" = shutdown ]; then
	usermod -G wheel,_shutdown tester
	echo "usermod: tester added to _shutdown (snapshot only), status $?"
fi
id "$user"
echo "--- the session start file of this guest"
grep -v "^#" /usr/local/libexec/kulea/xfce-session
[ "$user" = tester ] && fresh_home tester
ask login-shown 600
w=0
until pgrep -U "$user" -x xfce4-panel >/dev/null || [ "$w" -ge 300 ]; do sleep 1; w=$((w + 1)); done
echo "panel of the session of $user after $w s"
sleep 30
echo "=== C-1: the processes of the services, 30 s after the panel appeared ($(date))"
rcctl ls started | tr '\n' ' '
echo
ps -axww -o pid,ppid,user,lstart,args | grep -E "polkitd|polkit-agent|console-kit|upowerd|dbus-daemon|apmd|ck-launch|xfce4-session|xfce4-power-manager|xidle|startxfce4|xinitrc" | grep -v grep | cut -c1-170
echo "--- ck-list-sessions (root)"
ck-list-sessions >/tmp/ck 2>&1
echo "status $?, $(wc -l </tmp/ck) lines"
cat /tmp/ck
echo "--- XDG_SESSION_COOKIE in the environment of xfce4-session"
pid=$(pgrep -U "$user" -x xfce4-session | head -1)
echo "pid of xfce4-session of $user: $pid"
ps -axeww -o args -p "$pid" | tr ' ' '\n' | grep -E "^XDG_SESSION_COOKIE|^XDG_RUNTIME_DIR" | sed 's/COOKIE=.*/COOKIE=(set)/'
echo "=== C-2: pkcheck of each action for the process of the session ($(date))"
for a in \
    org.freedesktop.consolekit.system.stop \
    org.freedesktop.consolekit.system.stop-multiple-users \
    org.freedesktop.consolekit.system.restart \
    org.freedesktop.consolekit.system.restart-multiple-users \
    org.freedesktop.consolekit.system.suspend \
    org.freedesktop.consolekit.system.suspend-multiple-users \
    org.freedesktop.consolekit.system.hibernate \
    org.freedesktop.consolekit.system.hibernate-multiple-users \
    org.freedesktop.consolekit.system.hybridsleep \
    org.freedesktop.consolekit.system.hybridsleep-multiple-users \
    org.xfce.session.xfsm-shutdown-helper \
    org.xfce.power.xfce4-pm-helper \
    org.xfce.power.backlight-helper
do
	out=$(pkcheck --action-id "$a" --process "$pid" 2>&1)
	st=$?
	echo "$case_ $a exit=$st $(echo "$out" | tr '\n' ' ')" | tee -a "$OUT/pkcheck-$case_.txt"
done
echo "=== C-3: an authentication agent, and a request that needs authentication ($(date))"
echo "--- processes whose line names an agent or polkit:"
ps -axww -o user,args | grep -i -E "agent|polkit" | grep -v grep
ask_for=$(grep " exit=2 " "$OUT/pkcheck-$case_.txt" | head -1 | awk '{print $2}')
if [ -n "$ask_for" ]; then
	echo "--- pkcheck with the request for an agent (-u), action $ask_for, at most 20 s"
	pkcheck --action-id "$ask_for" --process "$pid" -u >/tmp/pku 2>&1 &
	p=$!
	sleep 8
	ask capture-c3 60
	sleep 8
	if kill "$p" 2>/dev/null; then echo "pkcheck -u was still waiting after 16 s and was ended"; fi
	wait "$p"
	echo "exit of pkcheck -u: $?"
	cat /tmp/pku
else
	echo "no action of this account answers that authentication is needed (exit 2)"
fi
echo "=== run c end"
finish 0
