#!/bin/sh
# VT-032, step 2, WP-4 to WP-6: agent of the rig in the guest of the session.
#
# Installed by guest-setup.sh as /root/rig/agent.sh, a file of the root
# account, and started in the background by one line of /etc/rc.local (a
# stated system setting). It exists only for the test.
#
# 1. Signals on the serial port, as "RIGSIGNAL WHAT", so that the rig does
#    not have to wait for an unchanged display (WP-6):
#      start-complete     init started getty(8) after /etc/rc had ended
#      signed-in tester   a process xfce4-session of tester exists
#      session-ready      the launcher of the session (launcher.sh), which
#                         the session starts, wrote ~tester/.rig/ready
# 2. A job from the second disk (WP-4). Only when the guest has a second
#    disk: the agent reads the archive from its raw device into a new
#    directory, prints "RIGFILE in SHA256 NAME" for each file, and waits
#    until the service of the rig offers the file rig/go with the SHA-256 of
#    job.sh. The host writes that file only after it has compared every
#    checksum (design rule 1). Then the agent runs "sh job.sh DIR DEVICE" as
#    root. The job prints its own output on the serial port.

exec 3>/dev/cua00 </dev/null >/dev/null 2>&1
say() {
	echo "RIGSIGNAL $*" >&3
}

until pgrep -q -x getty; do sleep 1; done
say start-complete

disks=$(sysctl -n hw.disknames | tr ',' '\n' | sed 's/:.*//' | grep -v '^sd0$')
if [ "$(echo "$disks" | wc -w | tr -d ' ')" = 1 ]; then
	device=/dev/r${disks}c
	job=$(mktemp -d /tmp/job.XXXXXXXX)
	if (cd "$job" && tar -xf "$device") && [ -f "$job/job.sh" ]; then
		for f in "$job"/*; do
			echo "RIGFILE in $(sha256 -q "$f") $(basename "$f")" >&3
		done
		say job-received
	else
		say job-unreadable
		job=
	fi
fi

until pgrep -q -U tester -x xfce4-session; do sleep 1; done
say signed-in tester
until [ -f /home/tester/.rig/ready ]; do sleep 1; done
say session-ready

[ -n "${job:-}" ] || exit 0
want=$(sha256 -q "$job/job.sh")
until ftp -Vo /tmp/rig-go http://10.0.2.100/rig/go &&
    [ "$(cat /tmp/rig-go)" = "$want" ]; do
	sleep 2
done
say job-start
sh "$job/job.sh" "$job" "$device" >&3 2>&1
say job-end $?
