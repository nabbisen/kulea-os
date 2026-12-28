#!/bin/sh
# VT-010, H-005-04, rows I-1 to I-6, in vt010-s from its recorded state, with a
# medium as a second disk. The file case.sh of the job, written by 50-rows.py,
# holds the steps of one case. In every row the link of the adapter is cut by
# the host before the first command (design item 6); row I-6 restores it.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib10.sh"
begin_run
wait_relink
P=/mnt/medium

# The medium is mounted for the requests only: the measurement walks every
# filesystem of type ffs, and the medium, which is read-only, is not a part of
# the system that is measured.
on() {
	mount -r "/dev/${disk}a" $P
}
off() {
	umount $P
}

# installed NAME: the installed packages, and what their packing lists record
# of signer and origin
installed() {
	pkg_info -q 2>/dev/null | sort >"$O/$1-installed.txt"
	for f in /var/db/pkg/*/+CONTENTS; do
		[ -f "$f" ] || continue
		n=${f%/+CONTENTS}
		grep -E '^@(signer|digital-signature|url) ' "$f" | sed "s|^|${n##*/} |"
	done >"$O/$1-origin.txt"
	echo "installed packages ($1): $(wc -l <"$O/$1-installed.txt" | tr -d ' ')"
	awk '$2 == "@signer" {print $3}' "$O/$1-origin.txt" | sort | uniq -c
}

# request NAME 'COMMAND': one request, with the state before and after it
request() {
	installed "$1-before"
	df -k >"$O/$1-df-before.txt"
	off
	measure "$1-a"
	on || end_run 1
	say "timing-begin-$1"
	watched "$1" "$2"
	say "timing-end-$1"
	df -k >"$O/$1-df-after.txt"
	off
	measure "$1-b"
	on || end_run 1
	installed "$1-after"
	grep -E '/usr|/var|/$' "$O/$1-df-after.txt"
}

# at_console NAME 'COMMAND': the same request at the console (design item 4)
at_console() {
	installed "$1-before"
	console_inv "$1" "$2"
	installed "$1-after"
}

# compare NAME: every file that a part installation of xz left, against the
# unchanged package (review of H-005-04, section 1.4). The files are those of
# the packing list of the partial package and of the unchanged package, and
# every file below /usr/local with the form of a temporary name of pkg_add(1).
# The package reference.tgz of the job is the unchanged file of the local
# copy; it is unpacked after the measurements, outside the measured filesystems.
compare() {
	mkdir -p /mnt/ref
	tar -xzf "$DIR/reference.tgz" -C /mnt/ref || return 1
	partial=$(pkg_info -q | grep '^partial-xz-')
	{
		echo "partial package: ${partial:-none}"
		{
			(cd /mnt/ref && find . \( -type f -o -type l \) ! -name '+*' | sed 's|^\./||')
			[ -z "$partial" ] || pkg_info -qL "$partial" | sed 's|^/usr/local/||'
			find /usr/local -name 'pkg.??????????' | sed 's|^/usr/local/||'
		} | grep -v '^$' | sort -u >/tmp/compare
		while read -r f; do
			r=/mnt/ref/$f
			l=/usr/local/${f#/usr/local/}
			case $f in /*) l=$f ;; esac
			# a packing list names directories too
			[ -d "$l" ] && [ ! -h "$l" ] && continue
			if [ ! -e "$l" ] && [ ! -h "$l" ]; then
				echo "absent $f"
				continue
			fi
			if [ ! -e "$r" ] && [ ! -h "$r" ]; then
				echo "not in the package $f: $(stat -f '%z bytes' "$l")"
				continue
			fi
			if [ -h "$r" ] || [ -h "$l" ]; then
				[ "$(readlink "$r")" = "$(readlink "$l")" ] &&
				    echo "equal $f (link)" || echo "DIFFERENT $f (link)"
				continue
			fi
			have=$(stat -f %z "$l")
			want=$(stat -f %z "$r")
			if cmp -s "$r" "$l"; then
				echo "equal $f: $have bytes"
			elif [ "$have" -eq 0 ]; then
				echo "empty $f: of $want bytes"
			elif [ "$have" -lt "$want" ] &&
			    dd if="$r" bs="$have" count=1 2>/dev/null | cmp -s - "$l"; then
				echo "shortened $f: $have of $want bytes, a beginning of the file"
			else
				echo "DIFFERENT $f: $have bytes, the package has $want"
			fi
		done </tmp/compare
	} >"$O/$1-compare.txt"
	awk '{n[$1]++} END {for (k in n) print "compare:", k, n[k]}' "$O/$1-compare.txt"
}

echo "/etc/installurl: $(cat /etc/installurl)"
link down || end_run 1
disk=$(medium_disk) || end_run 1
mkdir -p $P
on || end_run 1
mount | grep " on $P " >"$O/medium-mount.txt"
for d in "$P"/*; do
	echo "${d#$P/}: $(ls "$d" | wc -l | tr -d ' ') files"
done >>"$O/medium-mount.txt"
cat "$O/medium-mount.txt"
. "$DIR/case.sh"
off
end_run 0
