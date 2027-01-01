#!/bin/sh
# VT-001: agent of the rig in the environment guest. A copy of the agent of
# VT-008 (validation/vt-008/agent.sh) with one change: the guest has several
# disks, so the disk of the transfer is found by its content. It is the one
# disk, other than sd0 and the disk of the root filesystem, whose first
# sector is the header of a tar archive (the rig writes the archive to the
# raw image). Only the first sector of each disk is read.
#
# Installed by setup-guest.sh as /root/rig/agent.sh, a file of root, and
# started in the background by one line of /etc/rc.local (a stated change of
# the guest, which exists only for the test).
#
# 1. Signals on the serial port, as "RIGSIGNAL WHAT":
#      start-complete     init started getty(8) after /etc/rc had ended
#      job-received       the archive of the disk of the transfer is read;
#                         "RIGFILE in" lines give the SHA-256 of each file
#      job-start, job-end STATUS
# 2. The agent reads the archive from the raw device into a new directory,
#    and waits until the service of the rig offers the file rig/go with the
#    SHA-256 of job.sh. The host writes that file only after it has compared
#    every checksum. Then the agent runs "sh job.sh DIR DEVICE" as root; the
#    job prints on the serial port.

exec 3>/dev/cua00 </dev/null >/dev/null 2>&1
say() {
	echo "RIGSIGNAL $*" >&3
}

until pgrep -q -x getty; do sleep 1; done
say start-complete

root=$(df / | sed -n 's|^/dev/\([a-z]*[0-9]*\)a .*|\1|p')
found=
for d in $(sysctl -n hw.disknames | tr ',' '\n' | sed 's/:.*//' | grep -v -x -e sd0 -e "$root"); do
	case $d in sd*) ;; *) continue ;; esac
	magic=$(dd if=/dev/r${d}c bs=512 count=1 2>/dev/null |
	    dd bs=1 skip=257 count=5 2>/dev/null)
	[ "$magic" = ustar ] && found="$found $d"
done
[ "$(echo $found | wc -w | tr -d ' ')" = 1 ] || { say "transfer-disks $found"; exit 0; }
device=/dev/r$(echo $found)c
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
