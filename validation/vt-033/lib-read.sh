# VT-033: readings of a finished image, outside the prototype (H-006-02,
# section 9, item 2: a comparison that the record needs is made here). Read by
# job-assemble.sh, whose $O takes the results. The image is attached read-only.
# No reading writes a time of a step into the results.

# sums DIRECTORY: "sha256 path" of every file below it.
sums() {
	(cd "$1" && find . -type f | sed 's,^\./,,' | sort | while read -r _f; do
		echo "$(sha256 -q "$_f") $_f"
	done)
}

# layout DEVICE: partition table, disklabel, and what newfs made.
layout() {
	echo "--- fdisk $1"
	fdisk "$1"
	echo "--- disklabel $1"
	disklabel "$1"
	for _p in $(disklabel "$1" | awk '$4 == "4.2BSD" { sub(":", "", $1); print $1 }'); do
		echo "--- superblock of $1$_p"
		# the first line holds the time at which the filesystem was written
		dumpfs "/dev/r$1$_p" | sed -n '1,12p' | sed 's/time[[:space:]].*//'
	done
}

read_image() {
	_image=$1
	_inputs=$2
	R=/vt033/read
	mkdir -p $R/esp $R/env $R/content $R/rel-a $R/rel-esp $R/mdec
	_v=$(vnconfig -v "$_image") || return 1
	vnd=$(echo "$_v" | grep -o 'vnd[0-9]*' | head -1)
	envp=${vnd}a contentp=${vnd}d
	mount -r /dev/${vnd}i $R/esp
	mount -r /dev/$envp $R/env
	mount -r /dev/$contentp $R/content

	# A-1: the image and the installation image of the release, same tools
	{
		echo "=== the image of this task"
		layout $vnd
		echo "--- mounted"
		mount | grep " on $R/"
		cp "$_inputs/release/install80.img" /vt033/release-copy.img
		_w=$(vnconfig -v /vt033/release-copy.img)
		rel=$(echo "$_w" | grep -o 'vnd[0-9]*' | head -1)
		echo "=== the installation image of the release (install80.img)"
		echo "size: $(stat -f %z /vt033/release-copy.img) bytes"
		layout $rel
		mount -r /dev/${rel}i $R/rel-esp
		mount -r /dev/${rel}a $R/rel-a
		echo "--- files of its EFI system partition"
		(cd $R/rel-esp && find . -type f | sort)
		echo "--- files of its filesystem, outside the set directory"
		(cd $R/rel-a && find . | sed 's,^\./,,' | grep -v "^8\.0/amd64/" | sort)
		echo "--- its set directory"
		ls $R/rel-a/8.0/amd64
		echo "--- its boot.conf"
		cat $R/rel-a/etc/boot.conf
		echo "--- checksums of its boot files"
		sums $R/rel-esp
		for f in boot bsd bsd.rd; do
			echo "$(sha256 -q $R/rel-a/$f) $f"
		done
		# its boot code and the first sector of its OpenBSD area, for A-2
		dd if=/vt033/release-copy.img bs=440 count=1 2>/dev/null >$R/rel-sector0
		dd if=/vt033/release-copy.img bs=512 skip=1024 count=1 2>/dev/null >$R/rel-pbr
		df -k $R/rel-a $R/rel-esp
		umount $R/rel-a $R/rel-esp
		vnconfig -u $rel
		rm /vt033/release-copy.img
	} >"$O/a1.txt" 2>&1

	# A-2: the boot programs, each against the file of the base set
	(cd $R/mdec && tar -xzf "$_inputs/release/base80.tgz" ./usr/mdec/mbr ./usr/mdec/biosboot \
	    ./usr/mdec/boot ./usr/mdec/BOOTX64.EFI ./usr/mdec/BOOTIA32.EFI)
	M=$R/mdec/usr/mdec
	{
		echo "--- files of the base set base80.tgz, ./usr/mdec"
		sums $M
		echo "--- files of the EFI system partition"
		sums $R/esp
		echo "--- files of the environment filesystem"
		sums $R/env
		echo "--- /etc/boot.conf"
		cat $R/env/etc/boot.conf
		echo "--- the boot code of sector 0, its first 440 bytes, against /usr/mdec/mbr"
		dd if="$_image" bs=440 count=1 2>/dev/null >$R/sector0
		dd if=$M/mbr bs=440 count=1 2>/dev/null | cmp - $R/sector0 && echo "equal"
		echo "--- the same bytes of the installation image of the release"
		cmp $R/sector0 $R/rel-sector0 && echo "equal"
		# /usr/mdec/biosboot is an executable, which installboot reads and
		# patches: the sector is compared with that of the release image,
		# which the same program of the same source made
		echo "--- the first sector of the OpenBSD area against that of the release image:" \
		    "the offsets of the bytes that differ"
		dd if="$_image" bs=512 skip=1024 count=1 2>/dev/null >$R/pbr
		cmp -l $R/rel-pbr $R/pbr | awk '{ printf "%d ", $1 - 1 } END { print "(" NR " bytes)" }'
	} >"$O/a2.txt" 2>&1

	# A-3: the content filesystem: names and sizes, no times
	(cd $R/content && find . -type f | sed 's,^\./,,' | sort | while read -r f; do
		echo "$(stat -f %z "$f") $f"
	done) >"$O/a3-listing.txt"
	(cd $R/content && find . -type d | sed 's,^\./,,' | sort) >"$O/a3-directories.txt"
	signify -V -q -e -p /etc/signify/kuleatest-80-media.pub \
	    -x $R/content/kulea/content.SHA256.sig -m "$O/a3-content-list.txt"
	cp $R/content/kulea/inputs "$O/inputs.txt"
	cp $R/content/kulea/media.spec "$O/media-spec-on-image.txt"

	# A-5, check 6: the origin of every file of the image
	{
		sums "$_inputs/release" | sed 's, , release/,'
		sums "$_inputs/packages" | sed 's, , packages/,'
		sums "$_inputs/firmware" | sed 's, , firmware/,'
		sums "$_inputs/kulea" | sed 's, , kulea/,'
		sums "$_inputs/content" | sed 's, , content/,'
		sums $M | sed 's, , base80.tgz:usr/mdec/,'
		sums /vt033/work/content | sed 's, , made:content/,'
		echo "$(sha256 -q /vt033/work/content.list.sig) signed:content.SHA256.sig"
		echo "$(sha256 -q /vt033/src/media.spec) job:media.spec"
	} >$R/inputs.sums
	{
		sums $R/esp | sed 's, , esp:,'
		sums $R/env | sed 's, , environment:,'
		sums $R/content | sed 's, , content:,'
	} >$R/image.sums
	awk 'NR == FNR { if (!($1 in from)) from[$1] = $2; next }
	    { print $2, ($1 in from) ? "equals " from[$1] : "MADE" }' \
	    $R/inputs.sums $R/image.sums >"$O/a5-origin.txt"

	# check 8: the inventory of the image against the list of inputs
	{
		echo "--- names in the list of inputs and not on the image"
		awk '!/^#/ { print $2 }' "$O/inputs.txt" | sort -u >$R/listed
		sed 's,.*/,,' "$O/a3-listing.txt" | sed 's/^[0-9]* //' | sort -u >$R/present
		comm -23 $R/listed $R/present
		echo "--- names on the image and not in the list of inputs"
		comm -13 $R/listed $R/present
	} >"$O/k8-inventory.txt"

	# A-4: sizes
	{
		_b=$(stat -f %z "$_image")
		echo "image: $_b bytes, $((_b / 1048576)).$((_b % 1048576 * 10 / 1048576)) MiB"
		disklabel $vnd | sed -n '/^# *size/,$p'
		df -k $R/esp $R/env $R/content
		df -i $R/env $R/content
	} >"$O/a4-sizes.txt" 2>&1

	umount $R/esp $R/env $R/content
	vnconfig -u $vnd
}
