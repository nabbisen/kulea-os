#!/bin/sh
# VT-032, H-003-01, WP-3: the BIOS image of vmd(8), a package of the firmware
# server that fw_update(8) of the release names (fw_update.sh, line 550).
# The project owner agreed to this retrieval on 2026-12-12 (review of
# H-003-01, section 1), under these rules:
#
#   - two files of the directory of OpenBSD 8.0 of that server: SHA256.sig and
#     the one package vmm-firmware-*.tgz that it lists; no other file;
#   - by the host, with fetch() of lib.sh: HTTPS only, the client
#     identification of the rig, no redirect to another protocol. The release
#     names the server with "http". When the server does not answer over
#     HTTPS, this step stops and does not fall back;
#   - into the local copy, in a directory of its own in the layout of the
#     server; nothing of it is committed.
#
# The guest verifies the package with fw_update(8) and the firmware key of
# the release in /etc/signify, as on a user system. The host verifies the
# signed list with the firmware key from the verified source archive of the
# release as well, before the package enters the local copy, as for every
# other file of the local copy. The host does not unpack the package.
#
# usage: sh validation/vt-032/99-firmware.sh

. validation/vt-032/lib.sh

SERVER=https://firmware.openbsd.org/firmware/8.0
FWKEY=$WORK/release/src/etc/signify/openbsd-$REL-fw.pub
DIR=$WORK/mirror/firmware.openbsd.org/firmware/8.0
STAGE=$DIR/.incoming

[ -f "$FWKEY" ] || die "no firmware key in the release sources: $FWKEY"
command -v signify >/dev/null || die "signify is not installed"
key_abs=$(cd "$(dirname "$FWKEY")" && pwd)/$(basename "$FWKEY")
mkdir -p "$DIR" "$STAGE"
rm -f "$STAGE"/* 2>/dev/null || true

fetch "$SERVER/SHA256.sig" "$STAGE/SHA256.sig" ||
	die "the server does not answer over HTTPS for SHA256.sig: stop and ask"
signify -V -e -q -p "$key_abs" -x "$STAGE/SHA256.sig" -m "$STAGE/SHA256" ||
	die "the signature of SHA256.sig of the firmware directory is not valid"
names=$(sed -n 's/^SHA256 (\(vmm-firmware-[A-Za-z0-9._+-]*\.tgz\)) = [A-Za-z0-9+/]\{43\}=$/\1/p' "$STAGE/SHA256")
[ -n "$names" ] && [ "$(echo "$names" | wc -l | tr -d ' ')" -eq 1 ] ||
	die "the signed list does not name exactly one package vmm-firmware"
fetch "$SERVER/$names" "$STAGE/$names" ||
	die "the server does not answer over HTTPS for $names: stop and ask"
(cd "$STAGE" && signify -C -q -p "$key_abs" -x SHA256.sig "$names") ||
	{ mv "$STAGE/$names" "$DIR/$names.REJECTED"; die "$names does not match the signed list"; }
mv "$STAGE/SHA256.sig" "$DIR/SHA256.sig"
mv "$STAGE/$names" "$DIR/$names"
rm -f "$STAGE/SHA256"
rmdir "$STAGE"

out=$HERE/evidence/firmware.txt
{
	echo "The firmware package of vmd(8) (VT-032, H-003-01, WP-3)"
	echo
	echo "Retrieved on $(date -u +%Y-%m-%d) by the host over HTTPS from the firmware server that"
	echo "fw_update(8) of the release names, with the agreement of the project owner of"
	echo "2026-12-12. Two files of the directory of OpenBSD 8.0; no other file. Both are in the"
	echo "local copy, in a directory of their own, and not in the repository."
	echo "The signed list verifies with the firmware key of the release sources, and the"
	echo "package matches it (signify -V, signify -C)."
	echo
	printf 'file\tsize in bytes\tSHA-256\n'
	for f in SHA256.sig "$names"; do
		printf '%s\t%s\t%s\n' "$f" "$(wc -c < "$DIR/$f" | tr -d ' ')" "$(sha256sum "$DIR/$f" | cut -d ' ' -f 1)"
	done
} > "$out"
cat "$out"
