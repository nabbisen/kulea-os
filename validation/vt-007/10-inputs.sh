#!/bin/sh
# VT-007, WP-1: what the rows need and the local copy does not hold.
#
# usage: sh validation/vt-007/10-inputs.sh list
#        sh validation/vt-007/10-inputs.sh fetch
#        sh validation/vt-007/10-inputs.sh missing RUNDIR
#        sh validation/vt-007/10-inputs.sh evidence
#
#   list      retrieves the file listings and the signed checksum list of the
#             directory of updated packages, and writes evidence/inputs-list.txt:
#             what "fetch" will add, with the sizes that the mirror states.
#             Nothing enters the local copy.
#   fetch     adds the files of that list: the updated packages (verified with
#             the package key), the package portslist (through
#             validation/vt-032/22-packages.sh), the index of the package
#             directory (not signed; used for a comparison only), and the
#             directory of dbupdate(8) (verified with the base key).
#   missing   adds every updated package that the guest of a run asked for and
#             that the local copy lacked (status 404 in http.log).
#   evidence  writes evidence/inputs.txt: every file that this task added to
#             the local copy, with size, SHA-256 and the result of its check.
#
# The host never unpacks a package and never runs anything from one.

. validation/vt-032/lib.sh
TASK=validation/vt-007
EVID=$TASK/evidence
TOPURL=${MIRROR%/*}                      # .../pub/OpenBSD
STABLEURL=$MIRROR/packages-stable/$ARCH
LISTS=$WORK/vt-007/lists
STABLE=$LOCAL/packages-stable/$ARCH
PKGS=$LOCAL/packages/$ARCH
OFFER=$WORK/served/pub/OpenBSD/8.0/packages-stable/$ARCH
PREFIX=/pub/OpenBSD/8.0/packages-stable/$ARCH/
DBDIR=$WORK/mirror/pub/OpenBSD/dbupdates
DBOFFER=$WORK/served/pub/OpenBSD/dbupdates
PATCHSIG=$WORK/mirror/pub/OpenBSD/patches/8.0/common
PATCHOFFER=$WORK/served/pub/OpenBSD/patches/8.0/common
PKEY=$WORK/release/src/etc/signify/openbsd-$REL-pkg.pub

[ -f "$PKEY" ] || die "no package key in the release sources: $PKEY"
[ -f "$KEY" ] || die "no verified base key: run validation/vt-032/10-key.sh"
pkey_abs=$(cd "$(dirname "$PKEY")" && pwd)/$(basename "$PKEY")
bkey_abs=$(cd "$(dirname "$KEY")" && pwd)/$(basename "$KEY")
mkdir -p "$LISTS" "$EVID"

valid_name() {
	case $1 in
	*[!A-Za-z0-9._+-]* | .* | '') return 1 ;;
	*.tgz) return 0 ;;
	*) return 1 ;;
	esac
}

signed_names() {
	sed -n 's/^SHA256 (\([^)]*\.tgz\)) = [A-Za-z0-9+/]\{43\}=$/\1/p' "$LISTS/stable.SHA256"
}

# again URL FILE: a listing is retrieved anew, never resumed.
again() {
	rm -f "$2"
	fetch "$1" "$2"
}

cmd_list() {
	again "$STABLEURL/SHA256.sig" "$LISTS/stable.SHA256.sig"
	signify -V -e -q -p "$pkey_abs" -x "$LISTS/stable.SHA256.sig" -m "$LISTS/stable.SHA256" ||
		die "the signature of the list of updated packages is not valid"
	again "$STABLEURL/index.txt" "$LISTS/stable.index.txt"
	again "$MIRROR/packages/$ARCH/index.txt" "$LISTS/packages.index.txt"
	again "$TOPURL/dbupdates/80/SHA256.sig" "$LISTS/db.SHA256.sig"
	db_size=$(curl --fail --silent --head --proto '=https' --user-agent "$AGENT" \
	    "$TOPURL/dbupdates/dbupdates.tgz" | tr -d '\r' |
	    awk 'tolower($1) == "content-length:" { print $2 }')
	python3 -I -B "$TASK/11-list.py" validation/vt-015/evidence/packages-packages-after.txt \
	    "$LISTS" "$db_size" > "$EVID/inputs-list.txt.new"
	mv "$EVID/inputs-list.txt.new" "$EVID/inputs-list.txt"
	cat "$EVID/inputs-list.txt"
}

# offer_listing: the HTML listing that pkg_add reads, with every package of
# the signed list, as 22-packages.sh does for the release packages.
offer_listing() {
	mkdir -p "$OFFER"
	ln -f "$STABLE/SHA256.sig" "$OFFER/SHA256.sig"
	{
		echo '<html><head><title>Index of '"$PREFIX"'</title></head><body><pre>'
		for name in $(signed_names); do
			valid_name "$name" || die "unexpected name in the signed list: $name"
			echo '<a href="'"$name"'">'"$name"'</a>'
		done
		echo '</pre></body></html>'
	} > "$OFFER/index.html.new"
	mv "$OFFER/index.html.new" "$OFFER/index.html"
}

add_stable() {
	stage=$STABLE/.incoming
	rm -rf "$stage"
	mkdir -p "$stage"
	cp "$STABLE/SHA256.sig" "$stage/SHA256.sig"
	names=
	for name in "$@"; do
		valid_name "$name" || die "not a package file name: $name"
		signed_names | grep -qxF "$name" || die "not in the signed list: $name"
		if [ ! -f "$STABLE/$name" ]; then
			echo "retrieving $name" >&2
			fetch "$STABLEURL/$name" "$stage/$name"
			names="$names $name"
		fi
	done
	if [ -n "$names" ]; then
		# shellcheck disable=SC2086
		(cd "$stage" && signify -C -q -p "$pkey_abs" -x SHA256.sig $names) ||
			die "a package file does not match the signed list; it stays in $stage"
		for name in $names; do
			mv "$stage/$name" "$STABLE/$name"
			echo "added: $name"
		done
	fi
	rm -rf "$stage"
	for name in "$@"; do
		mkdir -p "$OFFER"
		ln -f "$STABLE/$name" "$OFFER/$name"
	done
}

cmd_fetch() {
	[ -f "$EVID/inputs-list.txt" ] || die "no list: run '10-inputs.sh list' first"
	mkdir -p "$STABLE" "$DBDIR/80" "$DBOFFER/80" "$PATCHOFFER"
	cp "$LISTS/stable.SHA256.sig" "$STABLE/SHA256.sig"
	set -f
	# shellcheck disable=SC2046
	add_stable $(sed -n 's/^update\t[^\t]*\t\([^\t]*\)\t.*/\1/p' "$EVID/inputs-list.txt")
	set +f
	offer_listing

	portslist=$(sed -n 's/^release package\t\([^\t]*\)\t.*/\1/p' "$EVID/inputs-list.txt")
	sh validation/vt-032/22-packages.sh add "$portslist"
	[ -f "$PKGS/index.txt" ] || cp "$LISTS/packages.index.txt" "$PKGS/index.txt"

	stage=$DBDIR/.incoming
	rm -rf "$stage"
	mkdir -p "$stage/80"
	cp "$LISTS/db.SHA256.sig" "$stage/80/SHA256.sig"
	fetch "$TOPURL/dbupdates/dbupdates.tgz" "$stage/dbupdates.tgz"
	(cd "$stage" && signify -C -q -p "$bkey_abs" -x 80/SHA256.sig dbupdates.tgz) ||
		die "dbupdates.tgz does not match its signed list; it stays in $stage"
	mv "$stage/80/SHA256.sig" "$DBDIR/80/SHA256.sig"
	mv "$stage/dbupdates.tgz" "$DBDIR/dbupdates.tgz"
	rm -rf "$stage"
	ln -f "$DBDIR/80/SHA256.sig" "$DBOFFER/80/SHA256.sig"
	ln -f "$DBDIR/dbupdates.tgz" "$DBOFFER/dbupdates.tgz"

	# The signed patch files of the errata are in the local copy already
	# (VT-039); the rows of P-5 retrieve them from the service of the rig.
	for f in "$PATCHSIG"/*.patch.sig; do
		ln -f "$f" "$PATCHOFFER/$(basename "$f")"
	done
	echo "done"
}

cmd_missing() {
	log=$1/http.log
	[ -f "$log" ] || die "no request log: $log"
	set -f
	names=$(awk -v p="$PREFIX" '$2 == 404 && index($4, p) == 1 {
		n = substr($4, length(p) + 1); if (n ~ /\.tgz$/) print n }' "$log" | sort -u)
	todo=
	for name in $names; do
		[ -f "$STABLE/$name" ] || todo="$todo $name"
	done
	if [ -z "$todo" ]; then
		echo "no missing updated package"
		return 0
	fi
	# shellcheck disable=SC2086
	add_stable $todo
}

line() {
	printf '%s\t%s\t%s\t%s\n' "$1" "$(wc -c < "$2" | tr -d ' ')" \
	    "$(sha256sum "$2" | cut -d ' ' -f 1)" "$3"
}

cmd_evidence() {
	out=$EVID/inputs.txt
	{
		echo "Files that VT-007 added to the local copy (H-005-01, WP-1)"
		echo "Source: $TOPURL (the default mirror of OpenBSD), over HTTPS"
		echo
		printf 'file\tsize in bytes\tSHA-256\tcheck on the host\n'
		for f in "$STABLE"/*.tgz; do
			(cd "$STABLE" && signify -C -q -p "$pkey_abs" -x SHA256.sig "$(basename "$f")") ||
				die "$f does not match the signed list"
			line "8.0/packages-stable/$ARCH/$(basename "$f")" "$f" "agrees with the signed list (package key)"
		done
		line "8.0/packages-stable/$ARCH/SHA256.sig" "$STABLE/SHA256.sig" "signature verified (package key)"
		for p in $(sed -n 's/^release package\t\([^\t]*\)\t.*/\1/p' "$EVID/inputs-list.txt" "$EVID/inputs-list-k4.txt"); do
			(cd "$PKGS" && signify -C -q -p "$pkey_abs" -x SHA256.sig "$p") || die "$p does not verify"
			line "8.0/packages/$ARCH/$p" "$PKGS/$p" "agrees with the signed list (package key)"
		done
		line "8.0/packages/$ARCH/index.txt" "$PKGS/index.txt" "not signed; used for row K-7 only"
		(cd "$DBDIR" && signify -C -q -p "$bkey_abs" -x 80/SHA256.sig dbupdates.tgz) ||
			die "dbupdates.tgz does not verify"
		line "dbupdates/80/SHA256.sig" "$DBDIR/80/SHA256.sig" "signature verified (base key)"
		line "dbupdates/dbupdates.tgz" "$DBDIR/dbupdates.tgz" "agrees with the signed list (base key)"
	} > "$out.new"
	mv "$out.new" "$out"
	cat "$out"
}

case ${1:-} in
list) cmd_list ;;
fetch) cmd_fetch ;;
missing) [ $# -eq 2 ] || die "usage: 10-inputs.sh missing RUNDIR"; cmd_missing "$2" ;;
evidence) cmd_evidence ;;
*) die "usage: 10-inputs.sh list | fetch | missing RUNDIR | evidence" ;;
esac
