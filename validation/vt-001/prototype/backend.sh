#!/bin/ksh
# VT-001: prototype of the back end of the installation (RFC 006, section 5.3,
# item 1; KOS-ARC-05, section 3.4). It is the part of the back end that
# prepares the changed root, runs the installation script of the release,
# supervises it, and releases the disk. It has no user interface. It runs as
# root in the environment guest and nowhere else.
#
# usage: ksh backend.sh tree SOURCEPART SETDIR [standin]
#        ksh backend.sh install SOURCEPART SETDIR RESPONSE TEMPLATE TARGET
#            CIPHER OUT [standin]
#        ksh backend.sh serve RECORD
#        ksh backend.sh release [TARGET]
#
#   tree     prepares the changed root and stops there (rows T-1 to T-3):
#            SOURCEPART is the partition that holds the sets (sd2a), SETDIR
#            the directory of the sets on it (8.0/amd64)
#   install  prepares the changed root, runs the installation script in it
#            with the response file RESPONSE and the template TEMPLATE,
#            supervises it, reads the result back, and releases the disk.
#            After a completed installation (the marker exists and the
#            read-back holds) a volume of TARGET stays assembled, for the
#            restart to end it: a detach would clear the flag by which the
#            boot loader starts from the volume. After every other outcome the
#            volume is detached. While a volume is assembled, a device node of
#            its chunk that is looked up in the changed root keeps the memory
#            filesystem busy; it is then unmounted by force
#            TARGET is the disk that the response file names (sd1), CIPHER
#            "plain" or "encrypt" says what the response file selects, and OUT
#            is an existing directory for the results. A SIGTERM, SIGINT, or
#            SIGHUP to this program is the request to stop the script
#   serve    answers the requests of the stand-in in a prepared changed root
#            until the file /vt001/serve.stop exists (row A-2), and writes
#            them to RECORD
#   release  releases TARGET, when one is named, and unmounts the changed
#            root and the memory filesystem
#
# With the word "standin" the one name sbin/mknod of the changed root is
# replaced by mknod-standin.sh, which lies beside this file (section 2 of the
# review of H-006-01): the stand-in passes each call to this program, which
# makes the device nodes outside the changed root with mknod(8). Without the
# word the file tree is unchanged. The requests are in nodes.txt of OUT.
#
# For rows F-1 to F-5: with VT001_STOP_AT set to the name of a step, the
# program sends itself the request to stop (SIGTERM) when it has named that
# step, so that the request comes in the step and goes the way of any other.
#
# For row E-4: with VT001_ANYWAY set, an assembled volume does not make the
# program refuse; the script is started all the same, on a state that is thrown
# away.
#
# Each failure has a line "backend: ..." that names it. Exit status:
#   0  completed: the script ended, its marker exists, the read-back holds
#   1  the prototype failed
#   2  refused before the script was started
#   3  the script ended without its completion marker
#   4  the script was stopped on request
#   5  the marker exists and the read-back does not hold

set -o pipefail
umask 022

W=/vt001                  # memory filesystem of the prototype
TREE=$W/tree              # the changed root, a memory filesystem of its own
KEY=/etc/signify/openbsd-80-base.pub
OUT=                      # directory for the results (install)
STANDIN=                  # "standin": sbin/mknod of the tree is replaced
REQ=$TREE/tmp/vt001/mknod # requests of the stand-in
NODES=                    # record of the requests
HERE=$(dirname "$0")
MARKER=$TREE/tmp/ai/ai.done

# The steps, in the order of the script, each with the text of its output that
# shows that it has begun (install.sub and install.md of the release).
STEPS='questions|System hostname?
volume|Configuring the crypto chunk
partitioning|Use (W)hole disk
filesystems|URL to autopartitioning template
sets|Let'"'"'s install the sets!
verification|Verifying 
configuration|Saving configuration files
devices|Making all device nodes
bootloader|Making all device nodes... done.
relink|Relinking to create unique kernel
sitescript|Relinking to create unique kernel... done.
end|CONGRATULATIONS!'

fail() {
	echo "backend: $*" >&2
	exit 1
}

note() {
	echo "backend: $*"
}

# KOS-ARC-05, section 3.4, item 1: bsd.rd from the set directory, after its
# checksum has been compared with the signed list.
take_image() {
	typeset part=$1 setdir=$2

	mkdir -p $W || fail "no directory $W"
	mount_mfs -s 256m swap $W || fail "no memory filesystem on $W"
	mkdir -p $W/src
	mount -o ro /dev/$part $W/src || fail "the source of the sets cannot be mounted"
	(cd $W/src/$setdir && signify -C -p $KEY -x SHA256.sig bsd.rd) ||
		{ umount $W/src; fail "bsd.rd does not verify"; }
	cp $W/src/$setdir/bsd.rd $W/bsd.rd || fail "bsd.rd not copied"
	umount $W/src || fail "the source of the sets cannot be unmounted"
	note "size of bsd.rd: $(stat -f %z $W/bsd.rd)"
	# bsd.rd of amd64 is compressed; rdsetroot(8) reads the symbols of the
	# kernel itself
	gzip -dc <$W/bsd.rd >$W/bsd.elf || fail "bsd.rd not decompressed"
	note "size of the kernel in it: $(stat -f %z $W/bsd.elf)"
	rdsetroot -x $W/bsd.elf $W/rd.fs || fail "no RAM disk image taken out"
	note "size of the RAM disk image: $(stat -f %z $W/rd.fs)"
}

# A vnd(4) device that is not configured.
free_vnd() {
	typeset n
	for n in 0 1 2 3; do
		vnconfig -l | grep -q "^vnd$n: not in use" && { echo vnd$n; return 0; }
	done
	return 1
}

# The list of a file tree: one line for each object, with its type, mode,
# owner, group, link count, device numbers, target of a symbolic link, and the
# SHA-256 of a regular file.
list_tree() {
	# one filesystem only: not what the script has mounted below the tree
	(cd $1 && find . -xdev -print | sort | while IFS= read -r p; do
		t=$(stat -f %HT "$p")
		line="$p|$t|$(stat -f '%Sp|%Su|%Sg|%l' "$p")"
		case $t in
		*Device*) line="$line|$(stat -f '%Hr,%Lr' "$p")" ;;
		"Symbolic Link") line="$line|-> $(stat -f %Y "$p")" ;;
		"Regular File") line="$line|$(sha256 -q "$p")" ;;
		*) line="$line|" ;;
		esac
		echo "$line"
	done)
}

# The RAM disk image, copied with its device nodes into a memory filesystem.
# The list of the image is kept for the comparison after a run.
make_tree() {
	typeset vnd
	vnd=$(free_vnd) || fail "no free vnd device"
	vnconfig $vnd $W/rd.fs || fail "vnconfig failed"
	mkdir -p $W/image $TREE
	mount -o ro /dev/${vnd}a $W/image || { vnconfig -u $vnd; fail "the RAM disk image cannot be mounted"; }
	mount_mfs -s 128m swap $TREE || fail "no memory filesystem on $TREE"
	(cd $W/image && pax -rw -pe . $TREE) || fail "the tree not copied"
	list_tree $W/image >$W/image.list
	list_tree $TREE >$W/copy.list
	umount $W/image || fail "the RAM disk image cannot be unmounted"
	vnconfig -u $vnd || fail "vnd device not detached"
	rm -f $W/bsd.elf
}

# The two working directories that the profile of the RAM disk creates before
# it starts the script (dot.profile), with the same permissions.
working_dirs() {
	mkdir -m u=rwx,go=rx -p $TREE/tmp/ai $TREE/tmp/i ||
		fail "working directories not created"
}

# The stand-in under one name of the tree. The name is removed and a new file
# is created: the old file has 75 other names, and nothing is written to it.
place_standin() {
	typeset src=$HERE/mknod-standin.sh

	[ -f "$src" ] || fail "no stand-in beside the prototype"
	rm "${TREE:?}/sbin/mknod" || fail "sbin/mknod of the tree not removed"
	cp "$src" "$TREE/sbin/mknod" || fail "stand-in not placed"
	chown root:wheel "$TREE/sbin/mknod" && chmod 755 "$TREE/sbin/mknod" ||
		fail "stand-in not set up"
	mkdir -p $REQ && chmod 700 $REQ || fail "no directory for the requests"
}

# Why a request is refused, or nothing: the working directory is /dev or
# /mnt/dev of the tree or lies below one of them, and no argument is absolute,
# holds "..", or leads elsewhere through its directory.
refusal() {
	typeset cwd=$1 a
	shift

	case $cwd in
	*..*) echo "the working directory holds '..'"; return ;;
	/dev|/dev/*|/mnt/dev|/mnt/dev/*) ;;
	*) echo "the working directory is not /dev or /mnt/dev of the tree"; return ;;
	esac
	if [ "$(cd "$TREE$cwd" 2>/dev/null && pwd -P)" != "$TREE$cwd" ]; then
		echo "the working directory is not the directory that its path names"
		return
	fi
	for a in "$@"; do
		case $a in
		/*|*..*) echo "the argument '$a' is absolute or holds '..'"; return ;;
		*/*)
			case "$(cd "$TREE$cwd/${a%/*}" 2>/dev/null && pwd -P)" in
			"$TREE$cwd"/*) ;;
			*) echo "the argument '$a' leads out of the working directory"; return ;;
			esac
			;;
		esac
	done
}

# One request of the stand-in: made with mknod(8) of the running system in the
# same directory, or refused. It is recorded either way.
serve_request() {
	typeset req=$1 base=${1%.req} cwd= line why status verdict n=0 asked=0

	set -A args
	{
		IFS= read -r cwd
		while IFS= read -r line; do
			args[$n]=$line
			n=$((n + 1))
			case $line in b|c|p) asked=$((asked + 1)) ;; esac
		done
	} <"$req"
	rm -f "$req"
	why=$(refusal "$cwd" "${args[@]}")
	if [ -z "$why" ]; then
		(cd "$TREE$cwd" && /sbin/mknod "${args[@]}") >"$base.out" 2>"$base.err"
		status=$?
		verdict=accepted
	else
		: >"$base.out"
		echo "mknod refused by the prototype: $why: mknod ${args[*]} in $cwd" >"$base.err"
		status=1
		verdict="refused: $why"
	fi
	{
		echo "request: in $cwd"
		[ -s $W/out/steps.txt ] && echo "after the step: $(last_step)"
		echo "arguments: ${args[*]}"
		echo "verdict: $verdict"
		echo "nodes asked for: $asked"
		echo "status: $status"
		echo "output:"
		sed 's/^/  /' "$base.out" "$base.err"
	} >>"$NODES"
	echo $status >"$base.status.tmp" && mv "$base.status.tmp" "$base.status"
}

serve_nodes() {
	typeset f
	for f in $REQ/*.req; do
		[ -f "$f" ] && serve_request "$f"
	done
}

# The filesystems of the disk $1 that are mounted, one "device name" a line.
# The script mounts them inside the changed root, and the kernel records the
# name as the process gave it: "/mnt", not "$TREE/mnt".
mounts_of() {
	mount | sed -n "s|^/dev/\($1[a-p]\) on \([^ ]*\) .*|\1 \2|p" |
	    sed "s| $TREE/| /|"
}

# The softraid(4) volumes that are assembled, one a line: volume chunk.
volumes() {
	bioctl softraid0 2>/dev/null | awk '
	    $1 == "softraid0" { v = "" ; for (i = 2; i <= NF; i++) if ($i ~ /^sd[0-9]+$/) v = $i }
	    $NF ~ /^<sd[0-9]+[a-p]>$/ { c = $NF; gsub(/[<>]/, "", c); print v, c }'
}

# The disks that belong to TARGET: itself and each volume with a chunk on it.
disks_of() {
	echo $1
	volumes | awk -v t="$1" 'substr($2, 1, length($2) - 1) == t { print $1 }'
}

# KOS-ARC-05, section 5.5: what must hold before the script is started.
preconditions() {
	typeset target=$1 cipher=$2

	sysctl -n hw.disknames | tr , '\n' | grep -q "^$target:" ||
		refuse "there is no disk $target"
	mount | grep -q "^/dev/$target[a-p] on " &&
		refuse "a filesystem of $target is mounted"
	swapctl -l | grep -q "^/dev/$target[a-p] " &&
		refuse "a swap partition of $target is in use"
	if [ $cipher = encrypt ] && [ -n "$(volumes)" ]; then
		[ -n "${VT001_ANYWAY:-}" ] ||
			refuse "a softraid volume is assembled: the script would not ask for the encryption"
		note "a softraid volume is assembled; the script is started all the same (row E-4)"
	fi
}

refuse() {
	echo "backend: refused: $*"
	[ -n "$OUT" ] && echo "outcome: refused: $*" >"$OUT/report.txt"
	unmount_work
	exit 2
}

# The state of the running system outside the changed root that the script can
# change, and what is mounted, in use as swap, and assembled.
state() {
	echo "--- $1"
	echo "host name: $(hostname)"
	echo "mounted:"
	mount
	echo "swap:"
	swapctl -l
	echo "softraid volumes (volume chunk):"
	volumes
	echo "vnd devices in use:"
	vnconfig -l | grep -v 'not in use'
}

processes() {
	ps -axo user,command | sort
}

# Append to steps.txt each step whose text has appeared and that is not there
# yet: "seconds-since-the-epoch name". The sets that are being installed are
# steps of their own.
detect_steps() {
	typeset name text set crypto=0
	grep -qF 'Configuring the crypto chunk' $W/out/script.out && crypto=1
	grep -qF 'Configuring the root disk' $W/out/script.out && crypto=0
	echo "$STEPS" | while IFS='|' read -r name text; do
		[ $name = partitioning ] && [ $crypto = 1 ] && continue
		cat $W/out/script.out $W/out/script.err | grep -qF -- "$text" || continue
		new_step $name
		if [ $name = verification ]; then
			for set in $(cat $W/out/script.out $W/out/script.err | tr '\r' '\n' |
			    sed -n 's/^Installing  *\([^ ]*\) .*/\1/p' | uniq); do
				new_step extract-$set
			done
		fi
	done
}

new_step() {
	grep -q " $1\$" $W/out/steps.txt && return
	echo "$(date +%s) $1" >>$W/out/steps.txt
	echo "backend: step $1"
	state "at the step $1" >>$W/out/state.txt
}

last_step() {
	sed -n '$s/^[0-9]* //p' $W/out/steps.txt
}

# A write to the target cannot have happened before the first of these.
target_written() {
	if grep -q -E ' (volume|partitioning)$' $W/out/steps.txt; then
		echo "yes, in whole or in part"
	else
		echo "no"
	fi
}

# The script and its child processes: they are a process group of their own.
stop_script() {
	typeset i=0
	note "stopping the script on request"
	kill -TERM -- -$1 2>/dev/null
	while kill -0 -- -$1 2>/dev/null && [ $i -lt 50 ]; do
		sleep .1
		i=$((i + 1))
	done
	kill -KILL -- -$1 2>/dev/null
}

run_script() {
	typeset pid stopreq=0 vname arch

	STOPPED=0
	vname=$(sysctl -n kern.osrelease)
	arch=$(sysctl -n hw.machine)
	: >$W/out/steps.txt
	trap 'stopreq=1' TERM INT HUP
	# the variables of dot.profile; setsid makes the script and its
	# children one process group, so that a request to stop reaches all
	perl -MPOSIX -e 'POSIX::setsid() or die "setsid: $!\n"; exec @ARGV; die "exec: $!\n"' -- \
	    env -i HOME=/ TERM=vt220 VNAME="$vname" VERSION="${vname%.*}${vname#*.}" \
	    ARCH="$arch" OBSD="OpenBSD/$arch $vname" PATH=/sbin:/bin:/usr/bin:/usr/sbin:/ \
	    chroot $TREE /install -af /tmp/vt001/response \
	    </dev/null >$W/out/script.out 2>$W/out/script.err &
	pid=$!
	while kill -0 $pid 2>/dev/null; do
		[ -n "$STANDIN" ] && serve_nodes
		detect_steps
		if [ -n "${VT001_STOP_AT:-}" ] && [ $stopreq = 0 ] &&
		    grep -q " $VT001_STOP_AT\$" $W/out/steps.txt; then
			note "the request to stop is sent at the step $VT001_STOP_AT"
			kill -TERM $$
		fi
		if [ $stopreq = 1 ] && [ $STOPPED = 0 ]; then
			stop_script $pid
			STOPPED=1
		fi
		sleep .2
	done
	wait $pid
	SCRIPT_STATUS=$?
	detect_steps
	trap - TERM INT HUP
}

# Overwrite and remove the files that hold an answer or the template.
remove_secrets() {
	typeset f size
	for f in tmp/vt001/response tmp/ai/ai.conf tmp/ai/ai.conf.tmp \
	    tmp/vt001/template tmp/i/disklabel.auto; do
		[ -f "${TREE:?}/${f:?}" ] || continue
		size=$(stat -f %z "${TREE:?}/${f:?}")
		[ $size -gt 0 ] &&
			dd if=/dev/random of="${TREE:?}/${f:?}" bs=$size count=1 conv=notrunc 2>/dev/null
		rm -f "${TREE:?}/${f:?}"
		echo "overwritten and removed: $f ($size bytes)"
	done
}

# The size of a template, "1G" or "512M", in megabytes.
megabytes() {
	case $1 in
	*[Gg]) echo $((${1%?} * 1024)) ;;
	*[Mm]) echo ${1%?} ;;
	*) echo 0 ;;
	esac
}

# Design item 7: the filesystems that the script left mounted equal the
# template, and with encryption the root filesystem is on a CRYPTO volume whose
# chunk is on the target.
read_back() {
	typeset target=$1 cipher=$2 template=$3 root mp range pct min max
	typeset dev disk size bad=0 chunk

	for disk in $(disks_of $target); do
		mounts_of $disk
	done >$W/mounts
	root=$(sed -n 's|^\(sd[0-9]*\)a /mnt$|\1|p' $W/mounts)
	echo "root filesystem on: ${root:-nothing mounted}"
	[ -n "$root" ] || return 1
	if [ $cipher = encrypt ]; then
		chunk=$(volumes | awk -v v="$root" '$1 == v { print $2 }')
		echo "chunk of $root: ${chunk:-$root is no softraid volume}"
		bioctl softraid0
		[ "${chunk%?}" = $target ] || bad=1
		bioctl softraid0 | grep -q "^softraid0.* $root .*CRYPTO" || bad=1
	else
		[ $root = $target ] || bad=1
	fi
	if [ $root != $target ]; then
		echo "disklabel of $target:"
		disklabel -p m $target
	fi
	echo "disklabel of $root:"
	disklabel -p m $root
	while read -r mp range pct; do
		min=$(megabytes ${range%%-*})
		case $range in
		*-\*) max=999999999 ;;
		*-*) max=$(megabytes ${range#*-}) ;;
		*) max=$min ;;
		esac
		if [ $mp = swap ]; then
			dev=$(disklabel -p m $root | awk '$4 == "swap" { sub(":", "", $1); print $1 }')
			dev=${dev:+$root$dev}
		else
			dev=$(awk -v m="/mnt${mp%/}" '$2 == m { print $1 }' $W/mounts)
		fi
		if [ -z "$dev" ]; then
			echo "$mp $range: MISSING"
			bad=1
			continue
		fi
		disk=${dev%?}
		size=$(disklabel -p m $disk | awk -v p="${dev#"$disk"}:" '$1 == p { sub("[.].*", "", $2); print $2 }')
		if [ $disk = $root ] && [ $size -ge $((min - 16)) ] && [ $size -le $((max + 16)) ]; then
			echo "$mp $range: $dev, $size MB, holds"
		else
			echo "$mp $range: $dev, $size MB, DOES NOT HOLD"
			bad=1
		fi
	done <$template
	echo "filesystems mounted under $TREE/mnt that the template does not name:"
	sed -n 's|^[^ ]* /mnt\(.*\)$|\1|p' $W/mounts | while read -r mp; do
		awk -v m="${mp:-/}" '$1 == m { found = 1 } END { exit !found }' $template ||
			echo "${mp:-/}"
	done >$W/extra-mounts
	cat $W/extra-mounts
	[ -s $W/extra-mounts ] && bad=1
	return $bad
}

# KOS-ARC-05, section 3.4, item 8: no filesystem of the target mounted, no swap
# partition of it in use, no volume of it assembled. With "keep" as the second
# argument, after a completed installation, a volume of it stays assembled.
release_target() {
	typeset target=$1 keep=${2:-} d dev mp vol left=0

	# swap is known to the kernel by the device node that added it, which is
	# the one of the changed root when the script added it
	for d in $(disks_of $target); do
		for dev in $(swapctl -l | sed -n "s|^/dev/\($d[a-p]\) .*|\1|p"); do
			echo "swap in use on $dev: swapctl -d"
			swapctl -d $TREE/dev/$dev || swapctl -d /dev/$dev || left=1
		done
		swapctl -l | grep -q "^/dev/$d[a-p] " && left=1
	done
	echo "processes with files open on the mounted filesystems of $target:"
	for d in $(disks_of $target); do
		mounts_of $d
	done | while read -r dev mp; do
		fstat -f $TREE$mp | sed 1d
	done
	for d in $(disks_of $target); do
		# deepest first; unmounted inside the changed root, where the name
		# that the kernel holds is the path of the filesystem
		mounts_of $d | sort -r -k 2 | while read -r dev mp; do
			echo "mounted: $dev on $mp of the changed root: umount"
			chroot $TREE /sbin/umount $mp || echo "umount of $mp FAILED"
		done
		mount | grep -q "^/dev/$d[a-p] on " && left=1
	done
	for vol in $(volumes | awk -v t="$target" 'substr($2, 1, length($2) - 1) == t { print $1 }'); do
		if [ "$keep" = keep ]; then
			echo "volume $vol assembled on $target: left assembled for the restart"
			continue
		fi
		echo "volume $vol assembled on $target: bioctl -d"
		bioctl -d $vol || left=1
	done
	if [ $left = 0 ]; then
		echo "released"
	else
		echo "NOT RELEASED"
	fi
	return $left
}

# What else the script left mounted: after a request to stop in the extraction,
# the source of the sets (/mnt2 of the changed root), which keeps the memory
# filesystem of the tree busy. A filesystem that was not mounted before the
# script was started and is mounted after the release of the target was mounted
# by the script.
release_rest() {
	typeset mp
	mount | grep -v -x -F -f $W/mounted-before |
	    sed -n 's|^[^ ]* on \([^ ]*\) .*|\1|p' | sort -r |
	    while read -r mp; do
		echo "mounted by the script: $mp of the changed root: umount"
		chroot $TREE /sbin/umount $mp || echo "umount of $mp FAILED"
	done
}

install_stage() {
	typeset part=$1 setdir=$2 response=$3 template=$4 target=$5 cipher=$6
	typeset outcome status marker=absent readback="not done" released keep= kept=

	mount | grep -q " on $W " && fail "$W is mounted already"
	preconditions $target $cipher
	take_image $part $setdir
	make_tree
	working_dirs
	mkdir -m u=rwx,go=rx -p $TREE/tmp/vt001
	[ -n "$STANDIN" ] && place_standin
	(umask 077 && cp $response $TREE/tmp/vt001/response) || fail "response file not placed"
	cp $template $TREE/tmp/vt001/template || fail "template not placed"
	chmod 644 $TREE/tmp/vt001/template
	cp $template $W/template
	list_tree $TREE >$W/prepared.list
	mkdir -p $W/out
	: >$W/out/state.txt
	if [ -n "$STANDIN" ]; then
		NODES=$W/out/nodes.txt
		: >$NODES
	fi
	state "before the start of the script" >>$W/out/state.txt
	processes >$W/out/processes-before.txt
	mount >$W/mounted-before
	note "the script is started"

	run_script

	note "the script ended with status $SCRIPT_STATUS"
	state "after the script ended" >>$W/out/state.txt
	processes >$W/out/processes-after.txt
	echo "processes with files open in the changed root:" >>$W/out/state.txt
	fstat -f $TREE | sed 1d >>$W/out/state.txt
	[ -f $MARKER ] && marker=present
	# the answer log, and of the unused lines of the response file the
	# questions only, without the answers
	cp $TREE/tmp/i/install.resp $W/out/answers.txt 2>/dev/null
	sed -n 's/^ *\([^=]*[^ =]\) *=.*/\1/p' $TREE/tmp/ai/ai.conf >$W/out/unused.txt 2>/dev/null
	remove_secrets >$W/out/release.txt

	if [ $STOPPED = 1 ]; then
		outcome="stopped on request" status=4
	elif [ $marker = absent ]; then
		outcome="ended without the completion marker" status=3
	elif read_back $target $cipher $W/template >$W/out/readback.txt 2>&1; then
		outcome="completed" status=0 readback="holds"
	else
		outcome="marker present, read-back does not hold" status=5 readback="does not hold"
	fi

	list_tree $TREE >$W/out/tree-after.list 2>/dev/null
	cp $W/image.list $W/prepared.list $W/out/
	[ "$outcome" = completed ] && keep=keep
	if release_target $target $keep >>$W/out/release.txt 2>&1; then
		released=yes
	else
		released=no status=1
	fi
	release_rest >>$W/out/release.txt 2>&1
	if [ -n "$keep" ]; then
		kept=$(volumes | awk -v t="$target" 'substr($2, 1, length($2) - 1) == t { print $1 }')
	fi
	state "after the release" >>$W/out/state.txt
	{
		echo "outcome: $outcome"
		echo "exit status of the script: $SCRIPT_STATUS"
		echo "completion marker: $marker"
		echo "last step: $(last_step)"
		echo "target written: $(target_written)"
		echo "read-back: $readback"
		echo "disk released: $released"
		[ -n "$kept" ] && echo "volume left assembled for the restart: $kept"
	} >$W/out/report.txt
	cp $W/out/* "$OUT/" || fail "results not copied"
	cat "$OUT/report.txt"
	unmount_work "$kept"
	exit $status
}

# The memory filesystem of the tree. When it is busy, what holds it is printed
# and it is tried once more: the tree is not left mounted without a trace.
#
# With a volume left assembled ($1) a second try is not enough. The kernel holds
# the chunk of the volume open; a device node of that chunk that is looked up
# afterwards takes over the kernel's vnode (sys/kern/vfs_subr.c, checkalias),
# and the filesystem that has the node stays busy as long as the volume is
# assembled. A forced unmount gives the vnode back and leaves the volume as it
# is. It is used only then, and only when no process has a file of the tree.
unmount_tree() {
	typeset kept=${1:-}

	umount $TREE && return 0
	echo "backend: $TREE is busy. Open files below it (fstat -f):"
	fstat -f $TREE
	mount
	swapctl -l
	bioctl softraid0
	sleep 30
	if umount $TREE; then
		echo "backend: $TREE unmounted on the second try, 30 s later"
		return 0
	fi
	[ -n "$kept" ] && [ -z "$(fstat -f $TREE | sed 1d)" ] || return 1
	umount -f $TREE || return 1
	echo "backend: $TREE unmounted by force: $kept stays assembled, no process had a file of the tree"
}

unmount_work() {
	mount | grep -q " on $TREE " && { unmount_tree "${1:-}" || fail "$TREE not unmounted"; }
	mount | grep -q " on $W/src " && { umount $W/src || fail "$W/src not unmounted"; }
	mount | grep -q " on $W " && { umount $W || fail "$W not unmounted"; }
	rmdir $W 2>/dev/null
	return 0
}

[ "$(id -u)" = 0 ] || fail "must run as root"
case ${1:-} in
tree)
	[ $# = 3 ] || [ $# = 4 -a "${4:-}" = standin ] ||
		fail "usage: tree SOURCEPART SETDIR [standin]"
	STANDIN=${4:-}
	mount | grep -q " on $W " && fail "$W is mounted already"
	take_image "$2" "$3"
	make_tree
	working_dirs
	[ -n "$STANDIN" ] && place_standin
	list_tree $TREE >$W/prepared.list
	note "the changed root is prepared in $TREE"
	;;
install)
	[ $# = 8 ] || [ $# = 9 -a "${9:-}" = standin ] ||
		fail "usage: install SOURCEPART SETDIR RESPONSE TEMPLATE TARGET CIPHER OUT [standin]"
	STANDIN=${9:-}
	[ -f "$4" ] && [ -f "$5" ] && [ -d "$8" ] || fail "response file, template, or result directory missing"
	case $7 in plain|encrypt) ;; *) fail "CIPHER is plain or encrypt" ;; esac
	OUT=$8
	install_stage "$2" "$3" "$4" "$5" "$6" "$7"
	;;
serve)
	[ $# = 2 ] || fail "usage: serve RECORD"
	[ -d $REQ ] || fail "no stand-in in the changed root"
	NODES=$2
	# at most 600 s
	n=0
	while [ ! -f $W/serve.stop ] && [ $n -lt 6000 ]; do
		serve_nodes
		sleep .1
		n=$((n + 1))
	done
	rm -f $W/serve.stop
	;;
release)
	[ $# -gt 1 ] && release_target "$2"
	unmount_work
	;;
*)
	fail "usage: backend.sh tree ... | install ... | serve RECORD | release [TARGET]"
	;;
esac
