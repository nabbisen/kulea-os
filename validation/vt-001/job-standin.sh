# VT-001: rows A-1 and A-2. The prototype prepares the changed root with the
# stand-in under the name sbin/mknod; then the job compares the tree with the
# image, and calls the stand-in from inside the changed root. The installation
# script is not started. Run by root in the environment guest by the agent of
# the rig.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
OUT=/tmp/vt001-out
mkdir -p "$OUT"
status=0
TREE=/vt001/tree

{
	echo "--- conditions"
	uname -a | sed 's/^\([^ ]* [^ ]* [^ ]* [^ ]*\).*/\1/'
	echo "--- the preparation by the prototype"
	ksh "$DIR/backend.sh" tree sd2a 8.0/amd64 standin || echo "status: $?"
} >"$OUT/a1.txt" 2>&1
grep -q '^backend: the changed root is prepared' "$OUT/a1.txt" || status=1

for f in image copy prepared; do cp /vt001/$f.list "$OUT/$f.list" || status=1; done
# the lines of a list without the link count, which is the sixth field
nolinks() {
	awk -F'|' 'BEGIN { OFS = "|" } { $6 = "-"; print }' "$1"
}
{
	echo "--- what differs from the copy of the image, link counts left aside"
	nolinks /vt001/copy.list >/tmp/copy.nolinks
	nolinks /vt001/prepared.list >/tmp/prepared.nolinks
	diff /tmp/copy.nolinks /tmp/prepared.nolinks
	old=$(sed -n 's/^\.\/sbin\/mknod|.*|//p' /vt001/copy.list)
	echo "--- the file that was sbin/mknod: SHA-256 $old"
	echo "names of it in the image: $(grep -c "|$old\$" /vt001/copy.list)"
	echo "names of it in the prepared tree: $(grep -c "|$old\$" /vt001/prepared.list)"
	echo "their link counts in the image:"
	grep "|$old\$" /vt001/copy.list | cut -d'|' -f6 | sort | uniq -c
	echo "their link counts in the prepared tree:"
	grep "|$old\$" /vt001/prepared.list | cut -d'|' -f6 | sort | uniq -c
	echo "--- the new file"
	ls -l "$TREE/sbin/mknod"
	echo "SHA-256 $(sha256 -q "$TREE/sbin/mknod")"
	echo "SHA-256 of the file of the task $(sha256 -q "$DIR/mknod-standin.sh")"
} >>"$OUT/a1.txt" 2>&1

# The environment of the script, as the profile of the RAM disk sets it.
in_tree() {
	chroot "$TREE" /bin/sh -c "umask 022
export PATH=/sbin:/bin:/usr/bin:/usr/sbin:/
$1"
}

ksh "$DIR/backend.sh" serve "$OUT/nodes.txt" >"$OUT/serve.txt" 2>&1 &
_server=$!
{
	echo "--- the call of row T-3 inside the changed root, with the stand-in"
	in_tree 'ls -l /dev/sd1c 2>&1; cd /dev && sh MAKEDEV sd1; echo "status $?"; ls -l /dev/sd1a /dev/sd1c /dev/rsd1c'
	echo "--- the same call again, with the nodes there already"
	in_tree 'cd /dev && sh MAKEDEV sd1; echo "status $?"; ls -l /dev/sd1a /dev/sd1c /dev/rsd1c'
	echo "--- a request from a directory outside the two"
	in_tree 'cd /tmp && mknod -m 600 vt001-outside c 2 2; echo "status $?"; ls -l /tmp/vt001-outside' 2>&1
	echo "--- a request with an absolute name"
	in_tree 'cd /dev && mknod -m 600 /tmp/vt001-absolute c 2 2; echo "status $?"; ls -l /tmp/vt001-absolute' 2>&1
	echo "--- a request with a name that holds .."
	in_tree 'cd /dev && mknod -m 600 ../tmp/vt001-up c 2 2; echo "status $?"; ls -l /tmp/vt001-up' 2>&1
	echo "--- a request from /mnt/dev of the tree"
	mkdir -p "$TREE/mnt/dev"
	in_tree 'cd /mnt/dev && mknod -m 600 vt001-mnt c 2 2; echo "status $?"; ls -l vt001-mnt; rm -f vt001-mnt' 2>&1
} >"$OUT/a2.txt" 2>&1
touch /vt001/serve.stop
wait $_server || status=1

{
	echo "--- release"
	ksh "$DIR/backend.sh" release || status=1
	mount
	vnconfig -l
} >"$OUT/release.txt" 2>&1
finish $status
