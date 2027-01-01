# VT-001, rows V-1 and F-1 to F-5: what a run that did not complete left on the
# target disk. The second disk is a copy of the target as the run left it. Its
# filesystems are mounted read-only and counted; no file of it is copied out.
# With encryption the volume is attached first, with the test passphrase, which
# writes what softraid(4) writes, on the copy. Run by root in the environment
# guest by the agent of the rig. The job ends with 0 when it could read the
# disk: a volume or a filesystem that is not there is an observation.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/param"
OUT=/tmp/vt001-out
mkdir -p "$OUT" /mnt/left
status=0

# the filesystem on the partition $1, of the type $2: how many objects it holds,
# the names in its root directory, and the files that tell how far a run came
filesystem() {
	typeset m=/mnt/left
	echo "--- the filesystem on $1"
	mount -t $2 -o ro /dev/$1 $m 2>&1 || { echo "not mounted: $1"; return; }
	echo "objects: $(find $m -xdev | wc -l | tr -d ' ')"
	echo "regular files: $(find $m -xdev -type f | wc -l | tr -d ' ')"
	echo "in its root directory: $(ls -A $m | tr '\n' ' ')"
	if [ $2 = msdos ]; then
		(cd $m && find . -type f | sort)
	fi
	umount $m || status=1
}

# the partitions of the disk $1 that have the type $2 in its disklabel
partitions() {
	disklabel -p m $1 2>/dev/null |
	    awk -v t="$2" '$4 == t { sub(":", "", $1); print $1 }'
}

{
	echo "--- softraid volumes when this system had started"
	bioctl softraid0 2>&1
	echo "--- disklabel of sd1"
	disklabel -p m sd1 2>&1 | grep -v '^#'
	D=sd1
	magic=
	if [ "$CIPHER" = encrypt ] && [ -n "$(partitions sd1 RAID)" ]; then
		# softraid(4) keeps its metadata 16 sectors into the chunk and
		# begins it with "marcCRAM" (sys/dev/softraidvar.h). Without it
		# there is no volume, and "bioctl -c" would make one.
		magic=$(dd if=/dev/rsd1a bs=512 skip=16 count=1 2>/dev/null |
		    dd bs=1 count=8 2>/dev/null | od -An -c | tr -d ' \n')
		echo "--- the metadata of softraid(4) on sd1a"
		if [ "$magic" = marcCRAM ]; then
			echo "present"
		else
			echo "absent: there is no volume on sd1a"
			D=
		fi
	fi
	if [ "$magic" = marcCRAM ]; then
		echo "--- the volume, attached with the test passphrase"
		print -r -- "$PASSPHRASE" | bioctl -s -c C -l sd1a softraid0 2>&1
		echo "status of bioctl: $?"
		bioctl softraid0 2>&1
		D=$(bioctl softraid0 2>/dev/null | sed -n 's/^softraid0.* \(sd[0-9]*\) .*/\1/p')
		if [ -n "$D" ]; then
			echo "--- disklabel of the volume $D"
			disklabel -p m $D 2>&1 | grep -v '^#'
		fi
	fi
	# the EFI system partition, and the filesystems of the disk that would
	# be the root disk
	for p in $(partitions sd1 MSDOS); do
		filesystem sd1$p msdos
	done
	if [ -n "$D" ]; then
		for p in $(partitions $D 4.2BSD); do
			filesystem $D$p ffs
		done
		[ $D = sd1 ] || bioctl -d $D || status=1
	fi
} >"$OUT/left.txt" 2>&1
cat "$OUT/left.txt"
finish $status
