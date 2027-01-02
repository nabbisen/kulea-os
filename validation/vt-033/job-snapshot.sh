#!/bin/sh
# VT-033, row R-6, first part: the two files of the snapshot input, verified
# and read in the assembly machine. The kernel is not started, and nothing of
# it is installed.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
# design item 1: the assembly machine has no route
{
	echo "--- routes before"
	route -n show -inet
	ifconfig vio0 down
	sleep 5
	echo "--- the interface, and routes after"
	ifconfig vio0 | sed -n 1p
	route -n show -inet
} >"$O/network.txt" 2>&1
# the securelevel at which the jobs of this machine run
sysctl kern.securelevel >"$O/securelevel.txt"
cat "$O/securelevel.txt"
S=/mnt/snapshot
mkdir -p $S
cp "$DIR/snapshot-sha256.sig" $S/SHA256.sig
cp "$DIR/snapshot-bsd.rd" $S/bsd.rd
{
	echo "--- the two files, as this guest reads them"
	for f in SHA256.sig bsd.rd; do
		echo "$f: $(stat -f %z $S/$f) bytes, SHA-256 $(sha256 -q $S/$f)"
	done
	echo "--- the public base keys of /etc/signify, and the signature of the list"
	for k in /etc/signify/openbsd-*-base.pub; do
		if signify -V -q -e -p "$k" -x $S/SHA256.sig -m /mnt/list 2>/mnt/err; then
			echo "$(basename "$k"): verifies"
		else
			echo "$(basename "$k"): does not verify: $(cat /mnt/err)"
		fi
		rm -f /mnt/list
	done
	echo "--- the kernel against the list"
	for k in /etc/signify/openbsd-8[01]-base.pub; do
		echo "+ signify -C -p $k -x SHA256.sig bsd.rd"
		(cd $S && signify -C -p "$k" -x SHA256.sig bsd.rd)
		echo "status $?"
	done
	echo "--- the version string, and the rule"
	echo "+ sh assemble.sh kernel media.spec bsd.rd"
	sh "$DIR/assemble.sh" kernel "$DIR/media.spec" $S/bsd.rd
	echo "status $?"
} >"$O/r6.txt" 2>&1
cat "$O/r6.txt"
end_run 0
