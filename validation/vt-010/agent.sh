#!/bin/sh
# VT-010, H-005-04: the agent of the rig in the guest vt010-s. It is the agent
# of validation/vt-015/agent.sh with one change: the rows of this task attach
# the medium as a further disk, so the agent does not take the one disk that
# is not the system disk for the transfer, but the disk that holds a job.
# Installed by job-setup.sh as /root/rig/agent.sh; it exists only for the test.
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

device=
for d in $(sysctl -n hw.disknames | tr ',' '\n' | sed 's/:.*//' | grep -v '^sd0$'); do
	# the first member of the archive of a job is job.sh: the first block
	# is read, since tar(1) would search a disk without an archive to its end
	if [ "$(dd if=/dev/r${d}c bs=512 count=1 2>/dev/null | dd bs=1 count=6 2>/dev/null)" = job.sh ]; then
		device=/dev/r${d}c
		break
	fi
done
[ -n "$device" ] || exit 0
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
