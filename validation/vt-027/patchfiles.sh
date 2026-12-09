#!/bin/ksh
# VT-027, WP-6: measurement of the members of the installed patches.
#
# Runs in the guest as root. It does not know the reference and decides
# nothing. The environment variable S holds the text of measure.pl, which the
# session has retrieved; the program is not stored in a file.
#
# For every patch that syspatch -l lists:
#   1. the archive is retrieved from the place that /etc/installurl names
#   2. the signed checksum list is verified with signify and the key in
#      /etc/signify, and the archive is checked against the list
#   3. the archive is unpacked into a directory of /tmp and its members are
#      measured in the form of measure.pl (--tree)
# The files are removed at the end.

SH=$(print -r -- "$S" | sha256 -q)
REL=$(uname -r)
NODOT=$(echo $REL | tr -d .)
D=/tmp/vt027-patches
URL=$(tail -1 /etc/installurl)/syspatch/$REL/$(machine)
KEY=/etc/signify/openbsd-$NODOT-syspatch.pub

rm -rf $D
mkdir -p $D && cd $D || { echo "=== no directory"; exit 1; }
ftp -V -o SHA256.sig $URL/SHA256.sig || { echo "=== no signed list"; exit 1; }
signify -V -e -p $KEY -x SHA256.sig -m SHA256 ||
	{ echo "=== the signature of the list is not valid"; exit 1; }
echo "=== signed list verified with $KEY"
for p in $(syspatch -l); do
	f=syspatch$NODOT-$p.tgz
	ftp -V -o $f $URL/$f || { echo "=== no $f"; continue; }
	if sha256 -C SHA256 $f >/dev/null 2>&1; then
		echo "=== verified $f"
	else
		echo "=== the checksum of $f does not agree"
		continue
	fi
	mkdir x-$p && tar -xzpf $f -C x-$p || { echo "=== no unpacking of $f"; continue; }
	tar -tzf $f > list-$p
	echo "=== script $SH"
	perl -e "$S" -- --tree $D/x-$p $D/list-$p P-$p
	echo "=== finished"
	rm -rf x-$p $f list-$p
done
cd /
rm -rf $D
echo "=== patch files done"
