#!/bin/sh
# VT-032, WP-2: trust in the base key of OpenBSD 8.0.
# Compares three copies of the public key and installs it in the work area
# only when all three are equal.
#
# usage: sh validation/vt-032/10-key.sh

. validation/vt-032/lib.sh

name=openbsd-$REL-base.pub
mkdir -p "$WORK/keys/mirror" "$WORK/mirror" "$WORK/guests" "$WORK/runs" \
    "$WORK/served" "$EVID"

# Copy 1: the file in the local src tree.
src_file=$TREES/src/etc/signify/$name
[ -f "$src_file" ] || die "missing $src_file"
k_src=$(sed -n 2p "$src_file")

# Copy 2: the value printed on the release page in the local www tree.
www_file=$TREES/www/$REL.html
[ -f "$www_file" ] || die "missing $www_file"
k_www=$(grep -A 4 "^$name:" "$www_file" | grep -E -o '^RW[A-Za-z0-9+/]{54}$' | head -n 1)

# Copy 3: the file on the mirror.
rm -f "$WORK/keys/mirror/$name"
fetch "$MIRROR/$name" "$WORK/keys/mirror/$name"
k_mir=$(sed -n 2p "$WORK/keys/mirror/$name")

out=$EVID/key.txt
{
	echo "Base key of OpenBSD 8.0: comparison of three copies"
	echo
	echo "1 src tree, etc/signify/$name:     $k_src"
	echo "2 www tree, $REL.html:                         $k_www"
	echo "3 mirror, $name:                $k_mir"
	echo
} > "$out.new"

if [ -n "$k_src" ] && [ "$k_src" = "$k_www" ] && [ "$k_src" = "$k_mir" ]; then
	echo "result: the three copies are equal" >> "$out.new"
	cp "$WORK/keys/mirror/$name" "$KEY"
	equal=yes
else
	echo "result: THE COPIES DIFFER. The key is not installed." >> "$out.new"
	rm -f "$KEY"
	equal=no
fi
mv "$out.new" "$out"
cat "$out"
[ "$equal" = yes ] || die "the copies of the key differ"
