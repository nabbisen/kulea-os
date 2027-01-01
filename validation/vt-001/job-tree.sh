# VT-001: rows T-1 to T-3. The prototype prepares the changed root; then the
# job looks at it and runs commands in it that change nothing outside it. The
# installation script is not started. Run by root in the environment guest by
# the agent of the rig.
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
	echo "--- mounts before"
	mount
	echo "--- vnd devices before"
	vnconfig -l
	echo "--- the preparation by the prototype"
	ksh "$DIR/backend.sh" tree sd2a 8.0/amd64 || echo "status: $?"
	echo "--- mounts with the changed root prepared"
	mount
	echo "--- vnd devices after the preparation"
	vnconfig -l
	echo "--- the programs used for the preparation"
	ls -l /usr/sbin/rdsetroot /sbin/vnconfig /sbin/mount_mfs /bin/pax /usr/bin/signify
} >"$OUT/t1.txt" 2>&1

# The hash of the marker password, for the response files (design item 9).
encrypt -b 9 vt001-password-marker-Zw4 >"$OUT/hash.txt" || status=1
grep -q '^backend: the changed root is prepared' "$OUT/t1.txt" || status=1

for f in image copy prepared; do cp /vt001/$f.list "$OUT/$f.list" || status=1; done
{
	echo "--- the copy against the image (no line: no difference)"
	diff /vt001/image.list /vt001/copy.list
	echo "--- what the prototype adds to the tree"
	diff /vt001/copy.list /vt001/prepared.list
	echo "--- size of the tree"
	df -k "$TREE"
} >"$OUT/t2.txt" 2>&1

# The environment of the script, as the profile of the RAM disk sets it.
in_tree() {
	chroot "$TREE" /bin/sh -c "umask 022
export VNAME=\$(sysctl -n kern.osrelease)
export VERSION=\"\${VNAME%.*}\${VNAME#*.}\"
export ARCH=\$(sysctl -n hw.machine)
export OBSD=\"OpenBSD/\$ARCH \$VNAME\"
export PATH=/sbin:/bin:/usr/bin:/usr/sbin:/
$1"
}

{
	echo "--- the variables of the profile, and what they are under this kernel"
	in_tree 'echo "VNAME=$VNAME VERSION=$VERSION ARCH=$ARCH OBSD=$OBSD PATH=$PATH"'
	echo "--- the directories that the script writes to"
	in_tree 'ls -ld / /tmp /tmp/ai /tmp/i /var /var/run /var/tmp /etc /dev /mnt /mnt2' 2>&1
	echo "--- names of the files of /etc"
	in_tree 'ls -l /etc'
	echo "--- the device nodes"
	in_tree 'ls -l /dev'
	echo "--- the console, as the script reads it"
	in_tree 'stty -a </dev/console | grep -E "columns|speed"' 2>&1
	echo "--- the disks that the script finds"
	in_tree 'sysctl -n hw.disknames | sed "s/:[0-9a-f]*/:DUID/g"'
	echo "--- softraid and the bio device"
	in_tree 'bioctl softraid0; echo "status $?"' 2>&1
	echo "--- the network interfaces"
	in_tree 'ifconfig | sed "s/lladdr .*/lladdr (of the guest)/"' 2>&1
	echo "--- the list of mounted filesystems, as seen from inside"
	in_tree 'mount' 2>&1
	echo "--- the messages of the kernel: the lines that the script searches for"
	in_tree 'dmesg | grep -E "^OpenBSD 8|^root on|^[a-z]*[0-9]: aperture needed|^wsdisplay[0-9]* |^com[0-9] |^efi0 at|^wskbd[0-9]* |: console$"' 2>&1 |
	    sed 's/\(^OpenBSD [^ ]* [^ ]*\).*/\1/'
	echo "--- a device node made with MAKEDEV inside"
	in_tree 'ls -l /dev/sd1c 2>&1; cd /dev && sh MAKEDEV sd1; echo "status $?"; ls -l /dev/sd1c' 2>&1
	echo "--- the same call on the same directory from outside the changed root"
	(cd "$TREE/dev" && sh MAKEDEV sd1; echo "status $?"; ls -l sd1c) 2>&1
	echo "--- the call inside again, with the nodes there already"
	in_tree 'ls -l /dev/sd1c; cd /dev && sh MAKEDEV sd1 >/dev/null 2>&1; echo "status $?"; ls -l /dev/sd1c' 2>&1
	echo "--- the file transfer program with a file of the tree, as the script uses it"
	echo "vt001 probe" >"$TREE/probe"
	chmod 644 "$TREE/probe"
	in_tree 'ftp -Vo - file:///probe' 2>&1
	rm -f "$TREE/probe"
} >"$OUT/t3.txt" 2>&1

{
	echo "--- release"
	ksh "$DIR/backend.sh" release || status=1
	mount
	vnconfig -l
} >"$OUT/release.txt" 2>&1
finish $status
