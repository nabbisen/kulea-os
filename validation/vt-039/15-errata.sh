#!/bin/sh
# VT-039: retrieves the source patches of the errata of OpenBSD 8.0 and
# verifies each against the base key.
#
# usage: sh validation/vt-039/15-errata.sh
#
# The source archives are the release as it was published. The errata that
# OpenBSD issued for 8.0 afterwards change files of it. A cited file that an
# erratum changes is judged with the patch. 16-errata-files.py lists these
# files when the inventory exists.
#
# A patch file is retrieved into a staging directory and moved to the local
# copy only when its signature is valid. The patches are data: they are read
# and not applied.

. validation/vt-032/lib.sh
HERE=validation/vt-039
EVID=$HERE/evidence
BASE=${MIRROR%/*}/patches/8.0/common            # .../pub/OpenBSD/patches/8.0/common
PATCHES=$WORK/mirror/pub/OpenBSD/patches/8.0/common
STAGE=$PATCHES/.incoming

[ -f "$KEY" ] || die "no verified key: run validation/vt-032/10-key.sh first"
mkdir -p "$STAGE"
rm -f "$STAGE"/*

# The index of the directory names the patch files. It is not signed: a
# missing name cannot be detected here. The record compares the count with
# the errata page that the source register names.
fetch "$BASE/" "$STAGE/index.html"
names=$(sed -n 's/.*href="\([0-9][0-9][0-9]_[A-Za-z0-9_.-]*\.patch\.sig\)".*/\1/p' \
    "$STAGE/index.html" | sort -u)
[ -n "$names" ] || die "the index names no patch file"

out=$EVID/errata.txt
{
	echo "Source patches of the errata of OpenBSD 8.0"
	echo "Source: $BASE, index retrieved on $(date -u +%Y-%m-%d)"
	echo "A patch that the local copy holds is verified again and not retrieved again."
	echo "Verification: signify -V -e with the base key of validation/vt-032/evidence/key.txt"
	echo
	printf 'patch\tsize in bytes\tSHA-256\tresult\n'
} > "$out.new"

for n in $names; do
	if [ ! -f "$PATCHES/$n" ]; then
		fetch "$BASE/$n" "$STAGE/$n"
	else
		cp "$PATCHES/$n" "$STAGE/$n"
	fi
	if signify -V -e -q -p "$KEY" -x "$STAGE/$n" -m "$STAGE/${n%.sig}"; then
		mv "$STAGE/$n" "$PATCHES/$n"
		mv "$STAGE/${n%.sig}" "$PATCHES/${n%.sig}"
		printf '%s\t%s\t%s\tsignature verified\n' "$n" "$(wc -c < "$PATCHES/$n")" \
		    "$(sha256sum "$PATCHES/$n" | cut -d' ' -f1)" >> "$out.new"
	else
		rm -f "$STAGE/$n" "$STAGE/${n%.sig}" "$out.new"
		die "signature of $n is not valid"
	fi
done
rm -f "$STAGE/index.html"
rmdir "$STAGE"
mv "$out.new" "$out"
echo "written: $out ($(echo "$names" | wc -l) patches)"
