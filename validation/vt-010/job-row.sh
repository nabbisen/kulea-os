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
