# VT-001: rows N-4, N-8, and later C-3 and C-4. The installed system of a run,
# started once or not yet started, is the second disk; its filesystems are
# mounted read-only and read. Nothing is written to it; with encryption the volume is attached first,
# which writes what softraid(4) writes, and the disk is a copy. Run by root in the environment guest by the
# agent of the rig.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
OUT=/tmp/vt001-out
mkdir -p "$OUT"
status=0
R=/mnt
. "$DIR/param"
D=sd1
# row C-4: the interfaces that the kernel of the environment guest attaches
ifconfig -a | grep flags= >"$OUT/env-interfaces.txt"
if [ "$CIPHER" = encrypt ]; then
	# the volume of the installed system, with the test passphrase
	print -r -- "$PASSPHRASE" | bioctl -s -c C -l sd1a softraid0 >/dev/null ||
		status=1
	D=$(bioctl softraid0 | sed -n 's/^softraid0.* \(sd[0-9]*\) .*/\1/p')
	[ -n "$D" ] || { D=sd1; status=1; }
fi
{
	echo "--- the disk that is read: $D"
	mount -o ro /dev/${D}a $R || echo "not mounted: ${D}a"
	# the other filesystems, as the installed /etc/fstab names them
	sed -n 's/^[0-9a-f]*\.\([a-p]\) \(\/[^ ]*\) ffs .*/\1 \2/p' $R/etc/fstab |
	    while read -r part mp; do
		[ "$mp" = / ] && continue
		mount -o ro,nodev,nosuid "/dev/$D$part" "$R$mp" || echo "not mounted: $mp"
	done
	mount | grep " on $R"
} >"$OUT/mounts.txt" 2>&1
grep -q 'not mounted' "$OUT/mounts.txt" && status=1
{
	echo "--- fstab, DUID masked"
	sed 's/^[0-9a-f]\{16\}\./DUID./' $R/etc/fstab
	echo "--- the file of the site script"
	ls -l $R/root/vt001-site.txt
	cat $R/root/vt001-site.txt
	echo "--- the scripts of the installation that are left"
	ls -l $R/install.site $R/etc/rc.firsttime 2>&1
	echo "--- the sets that the system records"
	ls $R/var/db/installed.*
	echo "--- interface files and names"
	for f in $R/etc/hostname.* $R/etc/myname $R/etc/mygate $R/etc/resolv.conf $R/etc/hosts; do
		[ -e "$f" ] || continue
		echo "== ${f#"$R"}"
		cat "$f"
	done
	echo "--- the accounts that the installation added"
	grep -E '^(vt001user|root):' $R/etc/passwd
	grep -E '^wheel:' $R/etc/group
	echo "--- what the first start of the installed system is to run"
	for f in $R/etc/rc.firsttime $R/etc/rc.sysmerge $R/etc/rc.d/rc.firsttime; do
		[ -e "$f" ] || continue
		echo "== ${f#"$R"}"
		cat "$f"
	done
	echo "--- keyboard and time zone"
	cat $R/etc/kbdtype 2>&1
	ls -l $R/etc/localtime
} >"$OUT/system.txt" 2>&1
# row S-1: the files of the installed system that hold the hash of the account
# password, as a byte string
if [ -n "${HASH:-}" ]; then
	for mp in $R $(mount | sed -n "s|^/dev/${D}[a-p] on \($R/[^ ]*\) .*|\1|p"); do
		find "$mp" -xdev -type f
	done >/tmp/vt001-files
	while IFS= read -r f; do
		grep -q -a -F "$HASH" "$f" 2>/dev/null && echo "${f#"$R"}"
	done </tmp/vt001-files >"$OUT/hash-files.txt"
	echo "files searched: $(wc -l </tmp/vt001-files | tr -d ' ')" >>"$OUT/hash-files.txt"
fi
# the nodes of /dev of the installed system (row A-4): owner and group as
# numbers, because a name would be that of the environment guest
(cd $R/dev && find . -print | sort | while IFS= read -r p; do
	case $(stat -f %HT "$p") in
	*Device*) stat -f '%N|%HT|%Sp|%u|%g|%Hr,%Lr' "$p" ;;
	"Symbolic Link") stat -f '%N|%HT|%Sp|%u|%g|-> %Y' "$p" ;;
	*) stat -f '%N|%HT|%Sp|%u|%g' "$p" ;;
	esac
done) >"$OUT/dev.list"
# the senders and subjects of the mail of root; the text of a message is not
# copied
if [ -f $R/var/mail/root ]; then
	grep -E '^(From |Subject: )' $R/var/mail/root
else
	echo "no mail for root"
fi >"$OUT/mail-root.txt"
# the last lines first, so that a parent filesystem is unmounted last
mount | sed -n "s|^/dev/${D}[a-p] on \($R[^ ]*\) .*|\1|p" | sort -r |
    while read -r mp; do
	umount "$mp" && continue
	# what holds a filesystem that cannot be unmounted
	{ echo "--- $mp"; fstat -f "$mp"; mount; swapctl -l; } >>"$OUT/busy.txt" 2>&1
done
mount | grep -q " on $R" && status=1
if [ "$CIPHER" = encrypt ] && [ "$D" != sd1 ]; then
	bioctl -d "$D" || status=1
fi
finish $status
