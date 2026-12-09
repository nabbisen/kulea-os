#!/bin/sh
# VT-039, WP-1: verifies the four source archives of the local copy against
# the signed checksum list and extracts them into the work area.
#
# usage: sh validation/vt-039/10-sources.sh
#
# The archives were retrieved and verified by validation/vt-032/20-fetch.sh.
# They are verified here again, immediately before they are read. The
# extraction keeps no owner and no mode of the archive, and it refuses a
# member whose path leaves the target directory (extract.py). The extracted
# files are data: nothing in them is built or run.

. validation/vt-032/lib.sh
HERE=validation/vt-039
EVID=$HERE/evidence
RELEASE=$WORK/release

[ -f "$KEY" ] || die "no verified key: run validation/vt-032/10-key.sh first"
[ -e "$RELEASE" ] && die "$RELEASE exists: remove it to extract again"
key_abs=$(cd "$(dirname "$KEY")" && pwd)/$(basename "$KEY")

archives="src.tar.gz sys.tar.gz xenocara.tar.gz ports.tar.gz"
(cd "$LOCAL" && signify -C -q -p "$key_abs" -x SHA256.sig $archives) ||
	die "an archive does not match the signed checksum list"
echo "the four archives match the signed checksum list"

out=$EVID/sources.txt
{
	echo "Source archives of OpenBSD 8.0 used by VT-039"
	echo "Verification: signify -C against SHA256.sig, with the base key of"
	echo "validation/vt-032/evidence/key.txt, immediately before the extraction"
	echo
	printf 'archive\tsize in bytes\tSHA-256\textracted to\tfiles\tdirectories\tother members, not extracted\n'
} > "$out.new"

# src.tar.gz, sys.tar.gz, and xenocara.tar.gz have no top directory of
# their own: the first two belong below one directory, as in /usr/src, and
# the third below another, as in /usr/xenocara. ports.tar.gz brings "ports".
mkdir -p "$RELEASE/src" "$RELEASE/xenocara"
for a in $archives; do
	case $a in
	src.tar.gz|sys.tar.gz) target=$RELEASE/src; shown=release/src ;;
	xenocara.tar.gz) target=$RELEASE/xenocara; shown=release/xenocara ;;
	*) target=$RELEASE; shown=release ;;
	esac
	counts=$(python3 -I "$HERE/extract.py" "$LOCAL/$a" "$target") ||
		die "extraction of $a failed"
	printf '%s\t%s\t%s\t%s\t%s\n' "$a" "$(wc -c < "$LOCAL/$a")" \
	    "$(sha256sum "$LOCAL/$a" | cut -d' ' -f1)" "$shown" "$counts" >> "$out.new"
	echo "extracted: $a"
done
mv "$out.new" "$out"
echo "written: $out"
