#!/bin/sh
# VT-027, WP-1: retrieves the binary base patches of OpenBSD 8.0 for amd64
# into the local copy and offers them to the guests of the rig.
#
# usage: sh validation/vt-027/10-patches.sh
#
# The signed checksum list SHA256.sig is verified with the key
# openbsd-80-syspatch.pub from the release sources, which VT-039 verified
# against the base key. Each patch file is retrieved into a staging directory
# and moves to the local copy only when its checksum agrees with the list.
# This check does not replace the verification that the guest makes with the
# tools of OpenBSD (RFC 001, section 5.2, rule 6). The host never unpacks a
# patch file.
#
# The patch directory is offered to the guests below
# served/pub/OpenBSD/syspatch/8.0/amd64/, as hard links of the local copy.

. validation/vt-032/lib.sh
HERE=validation/vt-027
EVID=$HERE/evidence
BASE=${MIRROR%/*}/syspatch/8.0/$ARCH
SKEY=$WORK/release/src/etc/signify/openbsd-$REL-syspatch.pub
PATCHES=$WORK/mirror/pub/OpenBSD/syspatch/8.0/$ARCH
STAGE=$PATCHES/.incoming
OFFER=$WORK/served/pub/OpenBSD/syspatch/8.0/$ARCH
SOURCES=validation/vt-039/evidence/errata.txt

[ -f "$SKEY" ] || die "no syspatch key in the release sources: run validation/vt-039/10-sources.sh first"
[ -f "$SOURCES" ] || die "no list of the source patches: $SOURCES"
mkdir -p "$STAGE"
rm -f "$STAGE"/* 2>/dev/null || true
key_abs=$(cd "$(dirname "$SKEY")" && pwd)/$(basename "$SKEY")

# The signed list. The message that it carries names the patch files.
fetch "$BASE/SHA256.sig" "$STAGE/SHA256.sig"
signify -V -e -q -p "$key_abs" -x "$STAGE/SHA256.sig" -m "$STAGE/SHA256" ||
	die "the signature of SHA256.sig is not valid"
names=$(sed -n 's/^SHA256 (\(syspatch'$REL'-[0-9][0-9][0-9]_[A-Za-z0-9_-]*\.tgz\)) = .*/\1/p' \
    "$STAGE/SHA256" | sort -u)
[ -n "$names" ] || die "the signed list names no patch"
lines=$(grep -c . "$STAGE/SHA256")
[ "$lines" -eq "$(echo "$names" | wc -l)" ] ||
	die "the signed list has lines that are not patch files"

for n in $names; do
	if [ -f "$PATCHES/$n" ]; then
		cp "$PATCHES/$n" "$STAGE/$n"
	else
		fetch "$BASE/$n" "$STAGE/$n"
	fi
done

out=$EVID/patches.txt
(cd "$STAGE" && signify -C -q -p "$key_abs" -x SHA256.sig $names) ||
	die "a patch file does not match the signed list"

{
	echo "Binary base patches of OpenBSD 8.0 for amd64 (VT-027, WP-1)"
	echo "Source: $BASE, retrieved on $(date -u +%Y-%m-%d)"
	echo "Check on the host: signify -V -e on SHA256.sig, then signify -C on the patch"
	echo "files, with openbsd-$REL-syspatch.pub from the release sources. The guest"
	echo "verifies them again (WP-6)."
	echo
	printf 'patch\tsize in bytes\tSHA-256\tresult\n'
	for n in $names; do
		printf '%s\t%s\t%s\tchecksum agrees with the signed list\n' "$n" \
		    "$(wc -c < "$STAGE/$n")" "$(sha256sum "$STAGE/$n" | cut -d' ' -f1)"
	done
	echo
	echo "Comparison with the source patches of VT-039 ($SOURCES):"
	sed -n 's/^\([0-9][0-9][0-9]_[A-Za-z0-9_-]*\)\.patch\.sig	.*/\1/p' "$SOURCES" | sort -u > "$STAGE/source-names"
	echo "$names" | sed 's/^syspatch'$REL'-//; s/\.tgz$//' | sort -u > "$STAGE/binary-names"
	echo "source patches: $(wc -l < "$STAGE/source-names")"
	echo "binary patches: $(wc -l < "$STAGE/binary-names")"
	echo "source patch without a binary patch:"
	comm -23 "$STAGE/source-names" "$STAGE/binary-names" | sed 's/^/  /'
	echo "binary patch without a source patch:"
	comm -13 "$STAGE/source-names" "$STAGE/binary-names" | sed 's/^/  /'
} > "$out.new"

# Only now do the files enter the local copy and the offered directory.
mkdir -p "$OFFER"
for n in $names SHA256.sig; do
	[ -f "$PATCHES/$n" ] || mv "$STAGE/$n" "$PATCHES/$n"
	ln -f "$PATCHES/$n" "$OFFER/$n"
done
rm -rf "$STAGE"
mv "$out.new" "$out"
echo "written: $out ($(echo "$names" | wc -l) patches)"
