#!/bin/sh
# VT-032, step 2, WP-1: packages of OpenBSD 8.0 for amd64 in the local copy.
#
# usage: sh validation/vt-032/22-packages.sh list
#        sh validation/vt-032/22-packages.sh add NAME...
#        sh validation/vt-032/22-packages.sh missing RUNDIR
#        sh validation/vt-032/22-packages.sh evidence
#
#   list      retrieves the signed checksum list SHA256.sig of the package
#             directory and verifies its signature with openbsd-80-pkg.pub
#             from the release sources. It writes the directory listing that
#             the guests receive (see below).
#   add       retrieves the named package files into a staging directory.
#             A file moves to the local copy only when its name is in the
#             signed list and its checksum agrees with it (signify -C).
#   missing   reads http.log of a run and adds every package file that the
#             guest asked for and that the local copy lacked (status 404).
#             It prints the names that it added.
#   evidence  writes evidence/packages.txt: every package of the local copy
#             with size, SHA-256, and the result of the host check.
#
# The host never unpacks a package and never runs anything from one. The
# check on the host does not replace the verification that pkg_add(1) makes
# in the guest with the tools of OpenBSD (RFC 001, section 5.2, rule 6).
#
# pkg_add(1) finds the packages of an HTTP repository in the HTML listing of
# the directory: it takes every link that ends in .tgz
# (usr.sbin/pkg_add/OpenBSD/PackageRepository.pm, get_http_list). The
# service of the rig answers files only, so this script writes that listing
# as index.html of the offered directory, and serve.py answers a request for
# the directory with it. The listing names every package of the signed list,
# also those that the local copy does not hold yet, so that pkg_add can
# resolve every dependency and asks for the file that it needs. A request for
# a file that the local copy lacks is answered with 404 and logged; "missing"
# adds it. The unsigned index.txt of the mirror is not used.

. validation/vt-032/lib.sh
BASE=$MIRROR/packages/$ARCH
PKEY=$WORK/release/src/etc/signify/openbsd-$REL-pkg.pub
PKGS=$LOCAL/packages/$ARCH
STAGE=$PKGS/.incoming
OFFER=$WORK/served/pub/OpenBSD/8.0/packages/$ARCH
PREFIX=/pub/OpenBSD/8.0/packages/$ARCH/

[ -f "$PKEY" ] || die "no package key in the release sources: $PKEY"
key_abs=$(cd "$(dirname "$PKEY")" && pwd)/$(basename "$PKEY")
mkdir -p "$PKGS" "$OFFER"

# A name of a package file: letters, digits, and . _ + - only, ending in .tgz.
valid_name() {
	case $1 in
	*[!A-Za-z0-9._+-]* | .* | '') return 1 ;;
	*.tgz) return 0 ;;
	*) return 1 ;;
	esac
}

signed_names() {
	sed -n 's/^SHA256 (\([^)]*\.tgz\)) = [A-Za-z0-9+/]\{43\}=$/\1/p' "$PKGS/SHA256"
}

cmd_list() {
	mkdir -p "$STAGE"
	rm -f "$STAGE"/* 2>/dev/null || true
	fetch "$BASE/SHA256.sig" "$STAGE/SHA256.sig"
	signify -V -e -q -p "$key_abs" -x "$STAGE/SHA256.sig" -m "$STAGE/SHA256" ||
		die "the signature of SHA256.sig of the package directory is not valid"
	# Every line of the list must have the form of a checksum line. The
	# checksums of this list are written in base64.
	bad=$(grep -cv '^SHA256 ([^)]*) = [A-Za-z0-9+/]\{43\}=$' "$STAGE/SHA256" || true)
	[ "$bad" -eq 0 ] || die "the signed list has $bad lines of another form"
	mv "$STAGE/SHA256.sig" "$PKGS/SHA256.sig"
	mv "$STAGE/SHA256" "$PKGS/SHA256"
	ln -f "$PKGS/SHA256.sig" "$OFFER/SHA256.sig"
	n=0
	{
		echo '<html><head><title>Index of '"$PREFIX"'</title></head><body><pre>'
		for name in $(signed_names); do
			valid_name "$name" || die "unexpected name in the signed list: $name"
			echo '<a href="'"$name"'">'"$name"'</a>'
		done
		echo '</pre></body></html>'
	} > "$OFFER/index.html.new"
	mv "$OFFER/index.html.new" "$OFFER/index.html"
	echo "signed list verified: $(grep -c . "$PKGS/SHA256") lines," \
	    "$(signed_names | wc -l) package files; listing written"
}

cmd_add() {
	[ -f "$PKGS/SHA256" ] || die "no verified list: run '22-packages.sh list' first"
	# The names are split at spaces below. No file name expansion.
	set -f
	rm -rf "$STAGE"
	mkdir -p "$STAGE"
	cp "$PKGS/SHA256.sig" "$STAGE/SHA256.sig"
	names=
	for name in "$@"; do
		valid_name "$name" || die "not a package file name: $name"
		signed_names | grep -qxF "$name" || die "not in the signed list: $name"
		[ -f "$PKGS/$name" ] && continue
		fetch "$BASE/$name" "$STAGE/$name"
		names="$names $name"
	done
	[ -n "$names" ] || return 0
	# shellcheck disable=SC2086
	(cd "$STAGE" && signify -C -q -p "$key_abs" -x SHA256.sig $names) ||
		die "a package file does not match the signed list; it stays in $STAGE"
	for name in $names; do
		mv "$STAGE/$name" "$PKGS/$name"
		ln -f "$PKGS/$name" "$OFFER/$name"
		echo "added: $name"
	done
	rm -rf "$STAGE"
}

cmd_missing() {
	log=$1/http.log
	[ -f "$log" ] || die "no request log: $log"
	# The names come from requests of the guest and are split at spaces
	# below. No file name expansion.
	set -f
	# Lines of serve.py: TIME STATUS METHOD PATH VERSION
	names=$(awk -v p="$PREFIX" '$2 == 404 && index($4, p) == 1 {
		n = substr($4, length(p) + 1); if (n ~ /\.tgz$/) print n }' "$log" | sort -u)
	todo=
	for name in $names; do
		[ -f "$PKGS/$name" ] || todo="$todo $name"
	done
	[ -n "$todo" ] || { echo "no missing package file"; return 0; }
	# shellcheck disable=SC2086
	cmd_add $todo
}

cmd_evidence() {
	[ -f "$PKGS/SHA256" ] || die "no verified list"
	out=$EVID/packages.txt
	total=0
	{
		echo "Packages of OpenBSD 8.0 for amd64 in the local copy (VT-032, step 2, WP-1)"
		echo "Source: $BASE"
		echo "Signed list: SHA256.sig, signature verified with openbsd-$REL-pkg.pub of the"
		echo "release sources (signify -V -e); $(signed_names | wc -l) package files named"
		echo "Check on the host: the checksum of each file agrees with the signed list"
		echo "(signify -C). The host does not unpack the packages. The guest verifies them"
		echo "with pkg_add(1)."
		echo
		printf 'package file\tsize in bytes\tSHA-256\tretrieved (UTC)\tresult\n'
		for f in "$PKGS"/*.tgz; do
			[ -f "$f" ] || continue
			name=$(basename "$f")
			(cd "$PKGS" && signify -C -q -p "$key_abs" -x SHA256.sig "$name") ||
				die "$name does not match the signed list"
			size=$(wc -c < "$f")
			total=$((total + size))
			printf '%s\t%s\t%s\t%s\tchecksum agrees with the signed list\n' "$name" "$size" \
			    "$(sha256sum "$f" | cut -d' ' -f1)" "$(date -u -r "$f" +%Y-%m-%d)"
		done
		echo
		echo "package files: $(ls "$PKGS"/*.tgz 2>/dev/null | wc -l); total size in bytes: $total"
	} > "$out.new"
	mv "$out.new" "$out"
	echo "written: $out"
}

case ${1:-} in
list) cmd_list ;;
add) shift; cmd_add "$@" ;;
missing) [ $# -eq 2 ] || die "usage: 22-packages.sh missing RUNDIR"; cmd_missing "$2" ;;
evidence) cmd_evidence ;;
*) die "usage: 22-packages.sh list | add NAME... | missing RUNDIR | evidence" ;;
esac
