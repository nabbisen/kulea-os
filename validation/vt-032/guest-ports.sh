#!/bin/sh
# VT-032, step 3, WP-1: the ports tree of the release in the build host.
# Runs as root in the guest; 94-build-host.py delivers and starts it (design
# rule 1 of H-001-04). It retrieves ports.tar.gz and the signed checksum
# list of the release directory from the service of the rig, verifies the
# archive with signify(1) and the key in /etc/signify of the guest, as a
# user system does, and unpacks it in /usr, which gives /usr/ports, the
# ports directory of ports(7) and bsd.port.mk(5) (PORTSDIR). The archive is
# not unpacked when the verification fails, and /usr/ports must not exist.
#
# All output goes to the serial port, between "=== guest-ports begin" and
# "=== guest-ports end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-ports begin"
URL=http://10.0.2.100/pub/OpenBSD/8.0
KEY=/etc/signify/openbsd-80-base.pub
DIR=/tmp/rig-ports

step() {
	echo "--- $1"
	echo "RIGSTEP $1 $(date -u +%s)"
}

end() {
	rm -rf "$DIR"
	echo "=== guest-ports end $1"
	exit "$1"
}

step "free space before"
df -k /usr /tmp
if [ -e /usr/ports ]; then
	echo "/usr/ports exists already"
	end 1
fi
rm -rf "$DIR"
mkdir -m 700 "$DIR" || end 1

step "retrieval"
ftp -V -o "$DIR/SHA256.sig" "$URL/SHA256.sig" || end 1
ftp -V -o "$DIR/ports.tar.gz" "$URL/ports.tar.gz" || end 1
ls -l "$DIR"

step "verification"
echo "key: $KEY, $(sed -n 2p "$KEY")"
if ! (cd "$DIR" && signify -C -p "$KEY" -x SHA256.sig ports.tar.gz); then
	echo "the archive does not verify; it is not unpacked"
	end 1
fi

step "unpacking"
(cd /usr && tar xzf "$DIR/ports.tar.gz") || end 1

step "the tree"
echo "place: /usr/ports"
echo "size in KB (du -sk): $(du -sk /usr/ports | cut -f1)"
echo "files: $(find /usr/ports -type f | wc -l | tr -d ' ')," \
    "directories: $(find /usr/ports -type d | wc -l | tr -d ' ')," \
    "other objects: $(find /usr/ports ! -type f ! -type d | wc -l | tr -d ' ')"
echo "owners and groups (count, owner:group):"
find /usr/ports -exec stat -f '%Su:%Sg' {} + | sort | uniq -c
echo "objects that others cannot read: $(find /usr/ports ! -perm -o+r | wc -l | tr -d ' ')"
echo "directories that others cannot search: $(find /usr/ports -type d ! -perm -o+x | wc -l | tr -d ' ')"
echo "objects that others can write: $(find /usr/ports -perm -o+w ! -type l | wc -l | tr -d ' ')"
ls -ld /usr/ports /usr/ports/infrastructure /usr/ports/infrastructure/mk
ls -l /usr/ports/infrastructure/bin/dpb /usr/ports/infrastructure/bin/proot \
    /usr/ports/infrastructure/bin/portcheck
echo "mystuff: $(ls -d /usr/ports/mystuff 2>&1)"

step "free space after"
df -k /usr /tmp
sync
end 0
