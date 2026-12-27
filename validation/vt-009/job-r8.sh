#!/bin/sh
# VT-009, row R-8, on vt009-d from its recorded state: what a comparison at
# build time can read. The names of the test packages against index.txt of the
# package directory, and the paths of their packing lists against the paths of
# the official packages, which the official package pkglocatedb holds.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib9.sh"
. "$DIR/lib9d.sh"
begin_run
wait_relink

PACKAGES="kulea-test-daemon-0.1.0 kulea-test-config-80.0.0 kulea-test-same-0.1.0
kulea-test-clash-0.1.0 xfce4-xkb-99.0"

echo "=== names against index.txt"
ftp -Vo /tmp/index.txt "$OFFICIAL"index.txt || end_run 1
ls -l /tmp/index.txt | awk '{print "index.txt: " $5 " bytes"}' >"$O/names.txt"
grep -c '\.tgz$' /tmp/index.txt | awk '{print "package files in it: " $1}' >>"$O/names.txt"
for p in $PACKAGES; do
	stem=${p%-*}
	echo "== $stem"
	awk '{print $NF}' /tmp/index.txt | grep -E "^$stem-[0-9][^-]*(-[^0-9].*)?\.tgz$" || echo "no official name"
done >>"$O/names.txt"
cat "$O/names.txt"

echo "=== the paths of the packing lists of the test packages"
for p in $PACKAGES; do
	pkg_info -L "$(repository test)$p.tgz" 2>"$O/list-$p.err" | grep '^/' | sed "s/^/$p /"
done >"$O/paths.txt"
cat "$O/paths.txt"

echo "=== the paths of the official packages"
list_before
with_missing locatedb "PKG_PATH=$OFFICIAL $add pkglocatedb" || end_run 1
{
	pkg_info -L pkglocatedb
	pkg_info -s pkglocatedb
	ls -l /usr/local/share/pkglocatedb* /usr/local/share/*/pkglocatedb* 2>/dev/null
} >"$O/locatedb.txt"
cat "$O/locatedb.txt"
inv compare 'while read p f; do pkg_locate "$f" | awk -F: -v f="$f" -v p="$p" '\''$NF == f { print p " " f " is in " $1 }'\''; done </mnt/o/paths.txt'
cat "$O/compare.out"
awk '{print $2}' "$O/paths.txt" | while read f; do
	grep -q " $f is in " "$O/compare.out" || echo "in no official package: $f"
done >"$O/not-found.txt"
cat "$O/not-found.txt"
end_run 0
