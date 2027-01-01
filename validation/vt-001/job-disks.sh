# VT-001: makes the source of the sets and the further disk (design item 2 of
# H-006-01). Run by root in the environment guest by the agent of the rig.
# sd2 is the image of the source, sd3 the image of the further disk; both are
# blank before the run.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
OUT=/tmp/vt001-out
mkdir -p "$OUT" /vt001-source /vt001-further
status=0
S=http://10.0.2.100/vt-001/8.0/amd64
FILES="BUILDINFO INSTALL.amd64 SHA256.sig bsd bsd.mp bsd.rd base80.tgz comp80.tgz
    game80.tgz man80.tgz xbase80.tgz xfont80.tgz xserv80.tgz xshare80.tgz"

make_fs() {
	# one OpenBSD MBR area over the whole disk, one partition a
	fdisk -iy "$1" >/dev/null &&
	    echo '/ *' | disklabel -wAT- "$1" &&
	    newfs -q "$1"a
}

{
	echo "--- disks"
	sysctl hw.disknames | sed 's/:[0-9a-f]*/:DUID/g'
	make_fs sd2 || status=1
	mount /dev/sd2a /vt001-source || status=1
	D=/vt001-source/8.0/amd64
	mkdir -p "$D"
	for f in $FILES; do
		ftp -Vmo "$D/$f" "$S/$f" || { echo "not retrieved: $f"; status=1; }
	done
	echo "--- verification of the files of the set directory against the signed list"
	(cd "$D" && signify -C -p /etc/signify/openbsd-80-base.pub -x SHA256.sig \
	    BUILDINFO INSTALL.amd64 bsd bsd.mp bsd.rd base80.tgz comp80.tgz game80.tgz \
	    man80.tgz xbase80.tgz xfont80.tgz xserv80.tgz xshare80.tgz) || status=1

	echo "--- the test site set"
	mkdir -p /tmp/vt001-site
	cp "$DIR/install.site" /tmp/vt001-site/install.site
	chmod 755 /tmp/vt001-site/install.site
	chown root:wheel /tmp/vt001-site/install.site
	(cd /tmp/vt001-site && tar -czf "$D/site80.tgz" install.site) || status=1
	tar -tvzf "$D/site80.tgz"
	sha256 "$D/site80.tgz"
	ls -ln "$D"
	df -k /vt001-source
	umount /vt001-source || status=1

	echo "--- the further disk"
	make_fs sd3 || status=1
	mount /dev/sd3a /vt001-further || status=1
	mkdir -p /vt001-further/kept
	cp /etc/services /etc/protocols /usr/share/misc/airport /vt001-further/kept/ || status=1
	echo "vt001 further disk: no answer of the response file names it" >/vt001-further/kept/note
	(cd /vt001-further && find . -type f | sort | xargs sha256)
	umount /vt001-further || status=1

	for d in sd2 sd3; do
		echo "--- $d"
		fdisk $d
		disklabel $d
	done
} 2>&1 | tee "$OUT/disks.txt"
# the pipeline runs the block in a subshell: the status is read from the file
grep -q -e '^not retrieved' -e ': FAIL' "$OUT/disks.txt" && status=1
[ "$(grep -c ': OK$' "$OUT/disks.txt")" = 13 ] || status=1
finish $status
