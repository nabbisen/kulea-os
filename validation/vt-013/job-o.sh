#!/bin/sh
# VT-013, group O: shut down and restart from the session menu and the dialog
# "Log Out". Root job (agent). The file case names the run:
#   member-shutdown   tester a member of _shutdown: the entry Shut Down
#   member-restart    the same: Restart of the dialog "Log Out"
#   nonmember         tester not a member: Shut Down, then Restart if the
#                     guest is still up and the session is still there
#   nonmember-restart the same account: Restart of the dialog "Log Out" alone
# The snapshot records what carries each request: the monitor of the system
# bus, a list of the processes every 0.2 s, process accounting, and the logs.
# When the guest powers off or restarts, the host starts it again in the same
# QEMU process (option keep), the agent runs this job again, and the job
# prints what the first boot wrote.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
case_=$(cat "$DIR/case")
D=/var/log/vt013

report() {
	echo "--- kern.boottime: $(sysctl -n kern.boottime)"
	echo "--- the bus monitor: calls of ConsoleKit2, logind and polkit (of $(wc -l <$D/bus.log) lines)"
	grep -E "^method call .*(ConsoleKit|login1|PolicyKit)|^signal .*ConsoleKit.*(Shut|Sleep|PrepareFor)" $D/bus.log | sed 's/serial=[0-9]* //' | cut -c1-200 | head -60
	echo "--- processes seen in the list taken every 0.2 s: shutdown, halt, reboot, helpers"
	grep -E "shutdown|halt|reboot|xfsm-shutdown|pkexec|ck-system|poweroff" $D/ps.log | grep -v -E "grep|vt013" | awk '{ $1=""; print }' | sort -u | cut -c1-200 | head -30
	echo "--- process accounting (lastcomm)"
	lastcomm | grep -E "^(shutdown|halt|reboot|xfsm|pkexec|ck-|doas)" | head -20
	echo "--- authlog and messages of this day"
	grep "$(date +'%b %e')" /var/log/authlog /var/log/messages | grep -i -E "shutdown|reboot|halt|poweroff|power-down|syslogd: exiting" | tail -12
	cp $D/bus.log "$OUT/o-bus.log"
}

if [ -f $D/stage2 ]; then
	echo "=== the second boot: what the first boot wrote"
	report
	echo "=== run o end"
	finish 0
fi

echo "=== run o begin ($case_)"
if [ "${case_#nonmember}" = "$case_" ]; then
	usermod -G wheel,_shutdown tester
	echo "usermod: tester added to _shutdown (snapshot only), status $?"
fi
id tester
echo "--- the session start file of this guest"
grep -v "^#" /usr/local/libexec/kulea/xfce-session
fresh_home tester
mkdir -p $D
touch /var/account/acct
accton /var/account/acct && echo "process accounting on"
dbus-monitor --system >$D/bus.log 2>&1 &
mon=$!
( while :; do ps -axww -o pid,ppid,user,args | sed "s/^/$(date +%s) /"; sleep 0.2; done >$D/ps.log 2>&1 ) &
poll=$!
: >$D/stage2
sync
echo "--- boot time: $(sysctl -n kern.boottime)"
ask login-shown 600
in_session t-o.sh 600
echo "=== the guest did not go down: what this boot wrote"
sleep 5
kill $mon $poll
report
echo "=== run o end"
finish 0
