#!/bin/sh
# VT-012, row R-6: after a restart of the guest there is no record and no socket
# before the helper starts. Two phases: the first leaves a record and a socket,
# disables the service, and restarts the guest; the agent of the rig runs the job
# again, and the second phase looks before it starts the helper. Root job
# (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
. "$DIR/job-session.sh"
if [ ! -f /root/r6-phase1.txt ]; then
	echo "=== run r6 begin"
	# the signal to the host is a line of standard output: it must reach the
	# serial console at once, so the sign-in goes through tee(1)
	sign_in_of tester 2>&1 | tee /root/r6-phase1.txt
	{
		echo "=== phase 1, before the restart"
		look "during the session"
		rcctl disable kulea_helperd
		ls -l /var/run/kulea
		echo "boot time: $(sysctl -n kern.boottime)"
	} >>/root/r6-phase1.txt 2>&1
	cat /root/r6-phase1.txt
	sync
	reboot
	sleep 600
	exit 1
fi
{
	cat /root/r6-phase1.txt
	echo "=== phase 2, after the restart; the service is disabled, so the helper has not started"
	echo "boot time: $(sysctl -n kern.boottime)"
	ls -ld /var/run/kulea /var/run/kulea/* 2>&1
	pgrep -lf vt012-helperd || echo "no process of the helper"
	echo "=== the helper is started"
	rcctl enable kulea_helperd
	rcctl start kulea_helperd
	ls -ld /var/run/kulea /var/run/kulea/*
	echo "a client of tester, before a sign-in:"
	echo suspend | client_as tester
} 2>&1 | tee "$OUT/r6.txt"
echo "--- log of the helper"
helper_log | tee "$OUT/r6-log.txt"
finish 0
