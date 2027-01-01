# VT-001, row C-3: the installed system of a run and the reference installation,
# both as installed and never started, compared file by file. Run by root in the
# environment guest by the agent of the rig. sd1 is a copy of the disk of the
# run, sd2 an overlay on the disk of the reference; their filesystems are
# mounted read-only. With encryption the two volumes are attached first.
#
# No checksum is printed. The content of a file that is a key or a seed is
# compared and never shown.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/param"
OUT=/tmp/vt001-out
mkdir -p "$OUT" /mnt/run /mnt/ref
status=0

# attach DISK: the disk that holds the filesystems of the installation on DISK
attach() {
	typeset before after
	if [ "$CIPHER" != encrypt ]; then
		echo "$1"
		return
	fi
	before=$(bioctl softraid0 | sed -n 's/^softraid0.* \(sd[0-9]*\) .*/\1/p')
	print -r -- "$PASSPHRASE" | bioctl -s -c C -l "$1"a softraid0 >/dev/null || return 1
	after=$(bioctl softraid0 | sed -n 's/^softraid0.* \(sd[0-9]*\) .*/\1/p')
	for v in $after; do
		case " $(echo $before) " in
		*" $v "*) ;;
		*) echo "$v" ;;
		esac
	done
}

# mount_all DISK ROOT: the filesystems as the installed /etc/fstab names them
mount_all() {
	mount -o ro "/dev/$1a" "$2" || return 1
	sed -n 's/^[0-9a-f]*\.\([a-p]\) \(\/[^ ]*\) ffs .*/\1 \2/p' "$2/etc/fstab" |
	    while read -r part mp; do
		[ "$mp" = / ] && continue
		mount -o ro,nodev,nosuid "/dev/$1$part" "$2$mp" || echo "not mounted: $mp"
	done
}

# every object but those below /dev (row A-4), without the leading dot
objects() {
	(cd "$1" && find . ! -path './dev/*' | sed 's/^\.//' | grep . | sort)
}

secret() {
	case $1 in
	/etc/ssh/ssh_host_* | /etc/isakmpd/private/* | /etc/iked/private/* | \
	    /etc/ssl/private/* | /etc/soii.key | /etc/random.seed | /var/db/host.random)
		return 0 ;;
	esac
	return 1
}

A=$(attach sd1) || status=1
B=$(attach sd2) || status=1
{
	echo "--- the disk of the run: ${A:-none}; the reference: ${B:-none}"
	mount_all "$A" /mnt/run || echo "not mounted: the run"
	mount_all "$B" /mnt/ref || echo "not mounted: the reference"
	mount | grep " on /mnt/"
} >"$OUT/mounts.txt" 2>&1
grep -q 'not mounted' "$OUT/mounts.txt" && status=1
objects /mnt/run >/tmp/vt001-run.list
objects /mnt/ref >/tmp/vt001-ref.list
{
	echo "objects of the run: $(wc -l </tmp/vt001-run.list | tr -d ' ')"
	echo "objects of the reference: $(wc -l </tmp/vt001-ref.list | tr -d ' ')"
	echo "--- only in the installation of the run"
	comm -23 /tmp/vt001-run.list /tmp/vt001-ref.list
	echo "--- only in the reference"
	comm -13 /tmp/vt001-run.list /tmp/vt001-ref.list
	echo "--- in both, and different"
	comm -12 /tmp/vt001-run.list /tmp/vt001-ref.list | while IFS= read -r p; do
		x=$(stat -f '%HT|%Sp|%u|%g' "/mnt/run$p")
		y=$(stat -f '%HT|%Sp|%u|%g' "/mnt/ref$p")
		[ "$x" = "$y" ] || echo "attributes $p: $x against $y"
		case $x in
		"Regular File"*) cmp -s "/mnt/run$p" "/mnt/ref$p" || echo "content $p" ;;
		"Symbolic Link"*)
			[ "$(readlink "/mnt/run$p")" = "$(readlink "/mnt/ref$p")" ] ||
			    echo "target $p" ;;
		esac
	done
} >"$OUT/files.txt" 2>&1
# the differing lines of the text files that an installation writes
{
	sed -n 's/^content //p' "$OUT/files.txt" | while IFS= read -r p; do
		case $p in
		/etc/* | /root/* | /home/* | /var/log/* | /var/db/installed.*) ;;
		*) continue ;;
		esac
		echo "=== $p"
		if secret "$p"; then
			echo "(a key or a seed: not shown)"
		elif [ -s "/mnt/run$p" ] && ! grep -q -I . "/mnt/run$p"; then
			echo "(binary: not shown)"
		else
			diff "/mnt/ref$p" "/mnt/run$p" | grep '^[<>]' | head -20
		fi
	done
} >"$OUT/diffs.txt" 2>&1
{
	mount | sed -n 's|^/dev/[a-z0-9]* on \(/mnt/[^ ]*\) .*|\1|p' | sort -r |
	    while read -r mp; do umount "$mp"; done
	mount | grep " on /mnt/"
} >>"$OUT/mounts.txt" 2>&1
mount | grep -q " on /mnt/" && status=1
if [ "$CIPHER" = encrypt ]; then
	for v in $A $B; do bioctl -d "$v" || status=1; done
fi
finish $status
