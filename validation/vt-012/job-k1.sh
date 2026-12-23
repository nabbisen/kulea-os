#!/bin/sh
# VT-012, row K-1: OP-05 in a guest that suspends and hibernates (vt012-k, a
# copy of vt013-a). The case file names the signal to the host: "sleep-k1" for
# suspend, "hib-k1" for hibernation, "silent-k1" for a suspend of a guest that
# cannot suspend. The request is sent by the test client in the session. Root job (agent). After a resume nothing waits for the host: the
# network device of the guest does not work then (VT-013).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
case_=$(cat "$DIR/case")
echo "=== run k1 begin ($case_)"
echo "--- apmd: $(ps -axww -o pid,args | grep '[a]pmd')"
echo "--- swap and memory"
swapctl -sk
sysctl hw.physmem

# The line for the host when apmd(8) has logged the resume.
resumes=$(grep -c "apmd: system resumed" /var/log/messages)
(
	while [ "$(grep -c 'apmd: system resumed' /var/log/messages)" -le "$resumes" ]; do sleep 1; done
	echo "RIGSIGNAL test resumed-$case_"
) &
watcher=$!

fresh_home tester
sign_in_of tester
if [ "$case_" = sleep-k1 ]; then
	echo "=== a suspend that cannot take place: apmd(8) stopped"
	rcctl stop apmd
	echo suspend | client_as tester
	echo "zzz(8) by hand, for its exit status and message:"
	zzz
	echo "status $?"
	rcctl start apmd
	sleep 10
fi
in_session t-k1.sh 1500
cat "$OUT/k1.txt"
kill "$watcher" 2>/dev/null
echo "--- system log: apmd, the lock, the helper"
grep -h -E "apmd|kulea" /var/log/messages /var/log/daemon /var/log/secure | grep -v "battery status" | tail -n 40
echo "--- dmesg, the last lines"
dmesg | tail -n 15
echo "--- log of the helper"
helper_log | tee "$OUT/k1-log.txt"
finish 0
