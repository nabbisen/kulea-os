#!/bin/sh
# VT-007, row K-4: what an update does with a sample configuration file. On
# vt007-d: the release versions of vnstat and ngircd are installed from the
# release directory alone, and pkg_add -u takes the updated versions. The
# sample file of vnstat differs between the two versions. CASE (file "param"):
#   unchanged  /etc/vnstat.conf is left as installed
#   changed    the administrator changes /etc/vnstat.conf before the update
# ngircd installs no sample file: the file that the job writes into its
# directory is the administrator's own.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/param"
begin_run
wait_relink
echo "=== row K-4, $CASE"
repo=$SERVICE/pub/OpenBSD/8.0

# The files of the two updated packages, so that the local copy holds them
# before the update is run.
for f in vnstat-2.14v0.tgz ngircd-29.tgz; do
	if ! ftp -Vo /dev/null "$repo/packages-stable/amd64/$f" >/dev/null 2>&1; then
		# a signal of a job holds only small letters, digits and "-"
		ask "missing-k4-${f%%-*}" 600
	fi
done
_r=1
# ngircd has two flavors: "ngircd--" names the one without
until inv "k4-install-$_r" "PKG_PATH=$repo/packages/amd64/ pkg_add -I -x vnstat ngircd--"; do
	[ "$_r" -lt 6 ] || end_run 1
	ask "missing-k4-install-$_r" 3600
	[ "$(cat /tmp/rig-ack)" = added ] || end_run 1
	_r=$((_r + 1))
done

# Two cases that exit with status 0 although a package that was named is
# neither installed nor updated: an ambiguous name, and a name that is not
# installed.
ls /var/db/pkg | grep -E '^(vnstat|ngircd)-' | tee "$O/k4-installed.txt"
grep -q '^ngircd-' "$O/k4-installed.txt" || end_run 1
pkg_delete -I -x ngircd >/dev/null 2>&1
inv k4-ambiguous "PKG_PATH=$repo/packages/amd64/ pkg_add -I -x ngircd"
ls /var/db/pkg | grep -E '^ngircd-' >"$O/k4-ambiguous-installed.txt"
inv k4-absent 'pkg_add -u -I -x kulea-absent'
PKG_PATH=$repo/packages/amd64/ pkg_add -I -x ngircd-- >/dev/null 2>&1 || end_run 1

# what the packing lists declare as sample files, with the files
samples() {
	# grep(1) of the base system has no "\|": alternatives take grep -E
	for p in $(ls /var/db/pkg | grep -E '^(vnstat|ngircd)-'); do
		echo "== $p"
		grep -B4 '^@sample ' "/var/db/pkg/$p/+CONTENTS" | grep -E '^@(file|sha|sample)'
		for f in $(sed -n 's/^@sample //p' "/var/db/pkg/$p/+CONTENTS" | grep -v '/$'); do
			case $f in
			/*) [ -f "$f" ] && ls -l "$f" && sha256 "$f" ;;
			esac
		done
	done
}
# whether an updated package of the desktop guest declares a sample file
for p in brotli cups-libs curl firefox-esr fribidi glib2 glib2-networking \
    harfbuzz jpeg libarchive libgsf libunbound nss openjp2 polkit python quirks \
    xz zstd; do
	for d in /var/db/pkg/$p-[0-9]*; do
		[ -f "$d/+CONTENTS" ] || continue
		echo "$(basename "$d"): $(grep -c '^@sample ' "$d/+CONTENTS") @sample lines"
		grep '^@sample ' "$d/+CONTENTS"
	done
done >"$O/k4-samples-of-updates.txt"
cat "$O/k4-samples-of-updates.txt"
samples | tee "$O/k4-before.txt"
echo "# written by the administrator (VT-007, row K-4)" >>/etc/ngircd/ngircd.conf
if [ "$CASE" = changed ]; then
	echo "# changed by the administrator (VT-007, row K-4)" >>/etc/vnstat.conf
fi
sha256 /etc/ngircd/ngircd.conf /etc/vnstat.conf | tee "$O/k4-changed.txt"
cp /etc/ngircd/ngircd.conf /mnt/ngircd.conf.before
cp /etc/vnstat.conf /mnt/vnstat.conf.before
measure k4-a
net_inv k4-update 'pkg_add -u -I -x vnstat ngircd'
measure k4-b
samples | tee "$O/k4-after.txt"
{
	echo "--- diff of /etc/ngircd/ngircd.conf against the file before the update"
	diff /mnt/ngircd.conf.before /etc/ngircd/ngircd.conf
	echo "--- diff of /etc/vnstat.conf against the file before the update"
	diff /mnt/vnstat.conf.before /etc/vnstat.conf
	echo "--- files of the two configurations"
	ls -l /etc/ngircd/ /etc/vnstat*
} 2>&1 | tee "$O/k4-diff.txt"
end_run 0
