#!/bin/sh
# VT-008: agent of the rig in the guests of the task. A copy of the agent of
# VT-015 (validation/vt-015/agent.sh) with one change: the second disk of the
# rig is the disk that is neither sd0 nor the disk of the root filesystem,
# because an encrypted guest has a volume of softraid(4) beside sd0.
#
# Installed by setup-guest.sh as /root/rig/agent.sh, a file of root, and
# started in the background by one line of /etc/rc.local (a stated change of
# the guest, which exists only for the test).
#
# 1. Signals on the serial port, as "RIGSIGNAL WHAT":
#      start-complete     init started getty(8) after /etc/rc had ended
#      job-received       the archive of the second disk is read; "RIGFILE in"
#                         lines give the SHA-256 of each file before it
#      signed-in USER     a process xfce4-session of USER exists
#      job-start, job-end STATUS
# 2. A job from the second disk: the agent reads the archive from the raw
#    device into a new directory, and waits until the service of the rig
#    offers the file rig/go with the SHA-256 of job.sh. The host writes that
#    file only after it has compared every checksum. Then the agent runs
#    "sh job.sh DIR DEVICE" as root; the job prints on the serial port.

exec 3>/dev/cua00 </dev/null >/dev/null 2>&1
say() {
	echo "RIGSIGNAL $*" >&3
}

until pgrep -q -x getty; do sleep 1; done
say start-complete

# The signal of the sign-in of a user, from a process of its own.
(
	seen=
	while :; do
		for user in tester tester2; do
			case " $seen " in *" $user "*) continue ;; esac
			if pgrep -q -U "$user" -x xfce4-session; then
				seen="$seen $user"
				say "signed-in $user"
			fi
		done
		sleep 1
	done
) &

root=$(df / | sed -n 's|^/dev/\([a-z]*[0-9]*\)a .*|\1|p')
disks=$(sysctl -n hw.disknames | tr ',' '\n' | sed 's/:.*//' | grep -v -x -e sd0 -e "$root")
[ "$(echo "$disks" | wc -w | tr -d ' ')" = 1 ] || exit 0
device=/dev/r${disks}c
job=$(mktemp -d /tmp/job.XXXXXXXX)
if (cd "$job" && tar -xf "$device") && [ -f "$job/job.sh" ]; then
	for f in "$job"/*; do
		echo "RIGFILE in $(sha256 -q "$f") $(basename "$f")" >&3
	done
	say job-received
else
	say job-unreadable
	exit 0
fi

want=$(sha256 -q "$job/job.sh")
until ftp -Vo /tmp/rig-go http://10.0.2.100/rig/go &&
    [ "$(cat /tmp/rig-go)" = "$want" ]; do
	sleep 2
done
say job-start
sh "$job/job.sh" "$job" "$device" >&3 2>&1
say job-end $?
