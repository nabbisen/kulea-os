#!/bin/sh
# VT-033, design item 2: makes the disk of the inputs, run by root in the
# assembly machine. sd1 is the image of that disk, blank before the run. The
# files come from the service of the rig, which offers them from the verified
# local copy and from the test packages of 15-build.py. files.txt names them,
# "SOURCE DESTINATION" on each line. Every assembly verifies every input again.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
OUT=/tmp/vt033-out
mkdir -p "$OUT" /vt033-inputs
S=http://10.0.2.100/vt-033/inputs
status=0
{
	fdisk -iy sd1 >/dev/null && echo '/ *' | disklabel -wAT- sd1 && newfs -q sd1a || status=1
	mount /dev/sd1a /vt033-inputs || status=1
	while read -r src dst; do
		mkdir -p "/vt033-inputs/$(dirname "$dst")"
		ftp -Vmo "/vt033-inputs/$dst" "$S/$src" >/dev/null || { echo "not retrieved: $src"; status=1; }
	done <"$DIR/files.txt"
	echo "--- the set directory and the firmware directory against their signed lists"
	(cd /vt033-inputs/release && signify -C -p /etc/signify/openbsd-80-base.pub -x SHA256.sig \
	    $(ls | grep -v -x SHA256.sig)) || status=1
	(cd /vt033-inputs/firmware && signify -C -p /etc/signify/openbsd-80-fw.pub -x SHA256.sig \
	    $(ls | grep -v -x SHA256.sig)) || status=1
	for d in release packages kulea firmware variants/*; do
		echo "$d: $(find /vt033-inputs/$d -type f | wc -l | tr -d ' ') files"
	done
	df -k /vt033-inputs
	umount /vt033-inputs || status=1
} >"$OUT/disks.txt" 2>&1
cat "$OUT/disks.txt"
finish $status
