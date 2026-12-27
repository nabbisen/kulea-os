#!/bin/sh
# VT-009, row B-4, on vt009-b from its recorded state: kulea-test-daemon and,
# in the same run, a port that runs a program of a package that it does not
# declare, built by dpb(1) in a build chroot of proot(1), with the
# dependencies taken from the official packages of the local copy. The chroot
# and the settings are those of VT-032, row "dpb2"; what comes on top is
# marked "beyond VT-032".
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib9.sh"
. "$DIR/lib9b.sh"
begin_run
status=0
CHROOT=/usr/obj/build
REPOSITORY=$CHROOT/usr/ports/packages/$A

# beyond VT-032: the project ports, their search path, and the line of the
# account in the registry, which proot(1) copies with the ports tree
ports_unpack
set_path "$FULL"
registry_line 60199
mount -u -o dev,wxallowed /usr/obj || end_run 1

echo "=== proot"
cat >/tmp/proot.conf <<EOF
chroot=$CHROOT
actions=copy_ports
mkconf_lines=PROGRESS_METER=No
mkconf_lines=SITE_OPENBSD=
mkconf_lines=PORTSDIR_PATH=$FULL
EOF
cp /tmp/proot.conf "$O/proot-conf.txt"
/usr/ports/infrastructure/bin/proot -c /tmp/proot.conf >"$O/proot.txt" 2>&1 || end_run 1
tail -5 "$O/proot.txt"
# beyond VT-032: the project ports inside the chroot
mkdir -p "$CHROOT$(dirname $PROJ)"
cp -Rp $PROJ "$CHROOT$PROJ"
cp "$CHROOT/etc/mk.conf" "$O/chroot-mk-conf.txt"
chmod 755 /usr/obj

echo "=== the official packages of the dependencies (beyond VT-032)"
# pkg_add(1) keeps each file that it retrieves in PKG_CACHE; the host of the
# chroot installs them for this, which its snapshot discards
mkdir -p /tmp/cache
env PKG_CACHE=/tmp/cache PKG_PATH="$OFFICIAL" pkg_add -I -x py3-atspi json-c bzip2 \
    >"$O/fetch.txt" 2>&1
echo "pkg_add for the files: status $?"
mkdir -p $REPOSITORY/all $REPOSITORY/no-arch
for f in /tmp/cache/*.tgz; do
	cp "$f" $REPOSITORY/all/
	ln "$REPOSITORY/all/${f##*/}" $REPOSITORY/no-arch/
done
chown -R _pbuild:_pbuild $CHROOT/usr/ports/packages
ls $REPOSITORY/all >"$O/official-packages.txt"
cat "$O/official-packages.txt"

echo "=== the chroot before the build"
{
	echo "installed packages in the chroot: $(ls $CHROOT/var/db/pkg 2>/dev/null | grep -c .)"
	ls $CHROOT/usr/local/bin/bzip2 2>&1
} >"$O/chroot-before.txt"
cat "$O/chroot-before.txt"

echo "=== dpb"
/usr/ports/infrastructure/bin/dpb -B $CHROOT kulea/kulea-test-daemon kulea/kulea-test-second \
    >"$O/dpb.txt" 2>&1 </dev/null
st=$?
echo "dpb: status $st"
[ $st = 0 ] || status=1
tail -30 "$O/dpb.txt"

logs=$CHROOT/usr/ports/logs/$A
(cd $logs 2>/dev/null && find . -type f | sort) >"$O/logs-files.txt"
for f in kulea/kulea-test-first kulea/kulea-test-daemon kulea/kulea-test-second; do
	n=${f#*/}
	cp "$logs/paths/$f.log" "$O/log-$n.txt" 2>/dev/null || status=1
done
cp $logs/engine.log "$O/log-engine.txt" 2>/dev/null
cp $logs/build.log "$O/log-build.txt" 2>/dev/null
grep 'kulea-test-second:' "$O/log-kulea-test-second.txt"
{
	echo "installed packages in the chroot after the build:"
	ls $CHROOT/var/db/pkg
	echo "packages of the test ports:"
	ls -l $REPOSITORY/all/kulea-*
} >"$O/chroot-after.txt" 2>&1
cat "$O/chroot-after.txt"
end_run $status
