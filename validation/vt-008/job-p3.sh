#!/bin/sh
# VT-008, row P-3, the side of OpenBSD 8.0, on a snapshot of vt008-b: the
# reference copy of /etc/pf.conf in the etc set of the release, to compare
# with that of 7.9 (job-p2.sh). The content stays in the work area (a file of
# OpenBSD); the checksum and the first line are recorded.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
T=$(mktemp -d /tmp/ref.XXXXXXXXXX) || end_run 1
(cd "$T" && tar -xzpf /var/sysmerge/etc.tgz ./etc/pf.conf) || end_run 1
echo "$(sysctl -n kern.osrelease) $(sha256 -q "$T/etc/pf.conf") $(sed -n 1p "$T/etc/pf.conf")" |
    tee "$O/reference-pf.txt"
cp "$T/etc/pf.conf" "$O/reference-pf.ref"
end_run 0
