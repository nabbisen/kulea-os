#!/bin/sh
# VT-044, WP-8: the five additions of RFC 002, section 5.5, in a guest.
#
# Runs in the guest vt027-a (state A) as root, after the sign-in and before
# the measurement (50-session.py --before, run D2). The guest starts with
# "snapshot": nothing of this reaches its disk image. The additions:
#
#   1. a program with set-user-ID in a closed directory: a copy of the
#      guest's /bin/ls as /usr/bin/vt044-setuid, mode 4555;
#   2. a file in /etc: /etc/vt044-added.conf, mode 0644, one line of text;
#   3. a device node with other access rights: /dev/sd0a gets mode 0666;
#      and an added device node with the numbers of a disk:
#      /dev/vt044-disk, a block node with the numbers of /dev/sd0a, mode 0600;
#   4. a file in /usr/local/bin: /usr/local/bin/vt044-tool, mode 0755;
#   5. a key file with wider access rights: /etc/ssh/ssh_host_ed25519_key
#      gets mode 0644.
#
# It prints what it did, never the content of a file. It judges nothing.
# Output on the first serial port.

out=/dev/cua00

{
	echo "=== guest-additions begin"
	status=0
	step() {
		if "$@"; then
			echo "done: $*"
		else
			echo "failed: $*"
			status=1
		fi
	}
	step cp /bin/ls /usr/bin/vt044-setuid
	step chmod 4555 /usr/bin/vt044-setuid
	step sh -c 'echo "VT-044 addition" >/etc/vt044-added.conf'
	step chmod 0644 /etc/vt044-added.conf
	step chmod 0666 /dev/sd0a
	numbers=$(stat -f '%Hr %Lr' /dev/sd0a)
	step mknod -m 600 /dev/vt044-disk b $numbers
	step sh -c 'printf "#!/bin/sh\nexit 0\n" >/usr/local/bin/vt044-tool'
	step chmod 0755 /usr/local/bin/vt044-tool
	step chmod 0644 /etc/ssh/ssh_host_ed25519_key
	ls -l /usr/bin/vt044-setuid /etc/vt044-added.conf /dev/sd0a /dev/vt044-disk \
	    /usr/local/bin/vt044-tool /etc/ssh/ssh_host_ed25519_key
	echo "=== guest-additions end $status"
} >"$out" 2>&1
