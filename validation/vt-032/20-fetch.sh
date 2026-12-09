#!/bin/sh
# VT-032, WP-3: verified local copy of OpenBSD 8.0.
# Retrieves the files of the release that the validation tasks need and
# verifies each one against the signed checksum list of its directory.
#
# A file is retrieved into a staging directory and enters the local copy
# under its name only after its verification. A file that is in the local
# copy already is verified again. A file that fails is set aside with the
# suffix .REJECTED, and the procedure fails.
#
# usage: sh validation/vt-032/20-fetch.sh

. validation/vt-032/lib.sh

[ -f "$KEY" ] || die "no verified key: run 10-key.sh first"
command -v signify >/dev/null || die "signify is not installed"

# Directory of the release, and the files taken from it.
TOP_FILES="src.tar.gz sys.tar.gz xenocara.tar.gz ports.tar.gz"
ARCH_FILES="install$REL.img BUILDINFO bsd bsd.mp bsd.rd
    base$REL.tgz comp$REL.tgz game$REL.tgz man$REL.tgz
    xbase$REL.tgz xfont$REL.tgz xserv$REL.tgz xshare$REL.tgz"

key_abs=$(cd "$(dirname "$KEY")" && pwd)/$(basename "$KEY")
list=$WORK/runs/artifacts.$$
: > "$list"
failed=0

# entry NAME FILE RESULT: one line of the evidence.
entry() {
	if [ -f "$2" ]; then
		printf '%s\t%s\t%s\t%s\n' "$1" "$(wc -c < "$2" | tr -d ' ')" \
		    "$(sha256sum "$2" | cut -d ' ' -f 1)" "$3" >> "$list"
	else
		printf '%s\t%s\t%s\t%s\n' "$1" - - "$3" >> "$list"
	fi
}

# verified DIR FILE SIGNED_LIST: whether the file in DIR has the checksum of
# the signed list. signify verifies the signature of the list first.
verified() {
	(cd "$1" && signify -C -q -p "$key_abs" -x "$3" "$2") >/dev/null 2>&1
}

# get_dir SUBDIR FILES: retrieve and verify the files of one directory.
get_dir() {
	sub=$1
	files=$2
	dir=$LOCAL${sub:+/$sub}
	url=$MIRROR${sub:+/$sub}
	stage=$dir/.incoming
	mkdir -p "$stage"

	# The signed list is retrieved again each time, never resumed. It
	# replaces the list of the local copy only when its signature verifies.
	rm -f "$stage/SHA256.sig"
	fetch "$url/SHA256.sig" "$stage/SHA256.sig"
	signify -V -q -e -p "$key_abs" -x "$stage/SHA256.sig" -m "$stage/SHA256.list" ||
		die "the signature of ${sub:+$sub/}SHA256.sig does not verify"
	rm -f "$stage/SHA256.list"
	mv "$stage/SHA256.sig" "$dir/SHA256.sig"
	sig_abs=$(cd "$dir" && pwd)/SHA256.sig
	entry "${sub:+$sub/}SHA256.sig" "$dir/SHA256.sig" "signature verified"

	for f in $files; do
		shown=${sub:+$sub/}$f
		if [ -f "$dir/$f" ]; then
			where=$dir
		else
			echo "retrieving $shown" >&2
			fetch "$url/$f" "$stage/$f"
			where=$stage
		fi
		if verified "$where" "$f" "$sig_abs"; then
			[ "$where" = "$dir" ] || mv "$stage/$f" "$dir/$f"
			entry "$shown" "$dir/$f" verified
		else
			mv "$where/$f" "$where/$f.REJECTED"
			entry "$shown" "" FAILED
			failed=1
		fi
	done
	rmdir "$stage" 2>/dev/null || true
}

get_dir "" "$TOP_FILES"
get_dir "$ARCH" "$ARCH_FILES"

out=$EVID/artifacts.txt
{
	echo "OpenBSD 8.0 artifacts in the local copy"
	echo "Source: $MIRROR"
	echo "Verification: signify -C against SHA256.sig of each directory,"
	echo "with the base key of evidence/key.txt"
	echo
	printf 'file\tsize in bytes\tSHA-256\tresult\n'
	cat "$list"
} > "$out.new"
mv "$out.new" "$out"
rm -f "$list"

cat "$out"
[ "$failed" -eq 0 ] || die "a file failed verification and was set aside"
