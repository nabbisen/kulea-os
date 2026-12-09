#!/bin/sh
# VT-032, WP-3: shows that the verification of 20-fetch.sh rejects a changed
# file and a changed checksum list. Works on copies in a temporary directory.
#
# usage: sh validation/vt-032/21-verify-check.sh

. validation/vt-032/lib.sh

[ -f "$KEY" ] || die "no verified key: run 10-key.sh first"
key_abs=$(cd "$(dirname "$KEY")" && pwd)/$(basename "$KEY")
src=$(cd "$LOCAL/$ARCH" && pwd)
tmp=$WORK/runs/verify-check.$$
mkdir -p "$tmp"
out=$(pwd)/$EVID/verify-check.txt

check() {
	if signify -C -q -p "$key_abs" -x SHA256.sig BUILDINFO >/dev/null 2>&1; then
		echo "$1: accepted"
	else
		echo "$1: rejected"
	fi
}

(
	cd "$tmp"
	cp "$src/SHA256.sig" "$src/BUILDINFO" .
	check "1 unchanged file, unchanged list (expected: accepted)"
	printf x >> BUILDINFO
	check "2 one byte added to the file (expected: rejected)"
	cp "$src/BUILDINFO" .
	sed 's/^\(SHA256 (BUILDINFO) = \)./\10/' SHA256.sig > SHA256.sig.new
	cmp -s SHA256.sig SHA256.sig.new &&
	    sed 's/^\(SHA256 (BUILDINFO) = \)./\11/' SHA256.sig > SHA256.sig.new
	mv SHA256.sig.new SHA256.sig
	check "3 one digit changed in the signed list (expected: rejected)"
) > "$out.new"
rm -rf "$tmp"
mv "$out.new" "$out"
cat "$out"

# The check itself fails when the verification did not behave as expected.
[ "$(grep -c 'expected: accepted): accepted$' "$out")" -eq 1 ] &&
    [ "$(grep -c 'expected: rejected): rejected$' "$out")" -eq 2 ] ||
	die "the verification did not behave as expected"
