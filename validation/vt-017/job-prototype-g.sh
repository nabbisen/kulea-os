#!/bin/sh
# VT-017, WP-2: the package of the prototype in the session guest. The job of
# root (flows.py of VT-015; the agent runs it at once). The package is the file
# that the build host made (50-build.py), carried by the transfer disk with the
# job. It is not signed (the Handoff, WP-2, item 2): pkg_add(1) is told so with
# -D unsigned, for this one file; its dependency gtk+4 is installed already.
# A package of an earlier stage is removed first. The packing list, the files,
# and the libraries that the program needs are printed. Output goes to the
# serial port.

DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
PKG=vt017-proto-0.1.0.tgz

echo "=== job-prototype-g begin"
echo "--- the package file"
ls -l "$DIR/$PKG"
echo "SHA-256 $(sha256 -q "$DIR/$PKG")"
echo "--- before: $(pkg_info -e 'vt017-proto-*' 2>&1 | tr '\n' ' ')"
if pkg_info -e 'vt017-proto-*' >/dev/null 2>&1; then
	pkg_delete vt017-proto
fi
echo "--- pkg_add -D unsigned -v $PKG"
pkg_add -D unsigned -v "$DIR/$PKG"
status=$?
echo "--- exit status of pkg_add: $status"
echo "--- pkg_info vt017-proto"
pkg_info vt017-proto
echo "--- files (pkg_info -L)"
pkg_info -L vt017-proto
echo "--- the program"
ls -l /usr/local/bin/vt017-proto
echo "--- ldd"
ldd /usr/local/bin/vt017-proto | head -n 12
echo "--- the program with a wrong argument (no window, no display)"
/usr/local/bin/vt017-proto nonsense
echo "status $?"
echo "--- installed package count: $(pkg_info -q | wc -l | tr -d ' ')"
echo "=== job-prototype-g end $status"
finish "$status"
