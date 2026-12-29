#!/bin/sh
# VT-008, row K-1, on a snapshot of vt008-b (an installed system of OpenBSD
# 8.0): the public keys that /etc/signify holds, and whether those of OpenBSD
# 7.9 are the files that the base set of 8.0 carries. The set is retrieved
# from the service of the rig and verified with the base key of 8.0 before a
# file is taken from it. Public keys of OpenBSD are compared, not stored.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
status=0
echo "--- the release of this system"
sysctl -n kern.osrelease
echo "--- /etc/signify"
(cd /etc/signify && ls -l)
df -k /home >"$O/df-home.txt"
cat "$O/df-home.txt"

W=/home/vt008-k1
mkdir -p $W/dl $W/set
echo "--- the base set of 8.0"
for f in SHA256.sig base80.tgz; do
	ftp -V -o $W/dl/$f "$SERVICE/pub/OpenBSD/8.0/amd64/$f" || status=1
done
(cd $W/dl && signify -C -p /etc/signify/openbsd-80-base.pub -x SHA256.sig base80.tgz) || end_run 1
(cd $W/set && tar -xzpf $W/dl/base80.tgz ./etc/signify) || end_run 1
echo "--- keys of the base set against the keys of the installed system"
(cd $W/set/etc/signify && ls)
for f in $W/set/etc/signify/*.pub; do
	n=${f##*/}
	if cmp -s "$f" "/etc/signify/$n"; then
		echo "equal: $n"
	else
		echo "DIFFERS OR ABSENT: $n"
		status=1
	fi
done
for n in base pkg syspatch fw; do
	if [ -f /etc/signify/openbsd-79-$n.pub ] && [ -f $W/set/etc/signify/openbsd-79-$n.pub ]; then
		echo "K-1: openbsd-79-$n.pub is in the installed system and in the verified base set"
	else
		echo "K-1: openbsd-79-$n.pub is ABSENT"
		status=1
	fi
done
rm -rf $W
end_run $status
