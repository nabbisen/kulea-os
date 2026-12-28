#!/bin/sh
# VT-010, H-005-04, design item 4: the image of a medium, made in a guest
# (vt010-m, a throwaway copy of vt010-s) on its second disk. The file ops.txt
# of the job holds one operation on each line:
#   new               a disklabel with one partition and a new filesystem
#   get DIR/FILE URL  the file from the service of the rig
#   drop DIR/FILE     the file is removed
#   flip DIR/FILE     one byte in the middle of the file is changed
# Names and sizes are written out; no checksum of a package is.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib10.sh"
begin_run
wait_relink
disk=$(medium_disk) || end_run 1
echo "disk of the medium: $disk"
mkdir -p /mnt/medium
status=0
if [ "$(head -1 "$DIR/ops.txt")" = new ]; then
	fdisk -iy "$disk" || end_run 1
	printf 'a a\n\n\n\nw\nq\n' | disklabel -E "$disk" >/dev/null || end_run 1
	newfs "/dev/r${disk}a" >/dev/null || end_run 1
fi
mount "/dev/${disk}a" /mnt/medium || end_run 1
while read op path url; do
	case $op in
	new) ;;
	get)
		mkdir -p "/mnt/medium/${path%/*}"
		ftp -Vo "/mnt/medium/$path" "$SERVICE$url" >/dev/null || { echo "not retrieved: $path"; status=1; } ;;
	drop) rm "/mnt/medium/$path" || status=1 ;;
	flip)
		perl -e 'open(my $f, "+<", $ARGV[0]) or die; binmode $f; my $at = int((-s $f) / 2);
		    seek($f, $at, 0); read($f, my $b, 1) == 1 or die; seek($f, $at, 0);
		    print $f chr(ord($b) ^ 1); close $f or die' "/mnt/medium/$path" || status=1
		echo "one byte changed: $path" ;;
	*) echo "unknown operation: $op"; status=1 ;;
	esac
done <"$DIR/ops.txt"
for d in /mnt/medium/*; do
	echo "${d#/mnt/medium/}: $(ls "$d" | wc -l | tr -d ' ') files"
	ls -l "$d" | awk -v d="${d#/mnt/medium/}" 'NR > 1 {print d "/" $NF "\t" $5}'
done >"$O/medium.txt"
grep 'files$' "$O/medium.txt"
df -k /mnt/medium
umount /mnt/medium
sync
end_run $status
