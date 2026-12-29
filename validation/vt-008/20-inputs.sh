#!/bin/sh
# VT-008, row K-2: the inputs of OpenBSD 7.9.
#
# usage: sh validation/vt-008/20-inputs.sh list
#        sh validation/vt-008/20-inputs.sh add FILE.tgz...
#        sh validation/vt-008/20-inputs.sh fetch
#        sh validation/vt-008/20-inputs.sh accept RUNDIR
#
#   list  retrieves the signed lists and the directory listings of OpenBSD
#         7.9 into the work area, and writes evidence/inputs-list.txt: what
#         is to be retrieved, with the sizes that the mirror states. Nothing
#         enters the local copy.
#   add   appends to evidence/inputs-list-added.txt a package that only 7.9
#         asks for (a dependency read from the packing list of a verified
#         package, or a package that a guest asked for). The directory of
#         updated packages is looked at first.
#   fetch retrieves the files of both lists that the local copy does not have
#         into a staging directory of the
#         work area and offers them to the build guest for the verification
#         (job-k2.sh). Nothing enters the local copy.
#   accept moves into the local copy the files that the guest of the run
#         RUNDIR verified, when the file here has the SHA-256 that the guest
#         read, and writes evidence/inputs.txt.
#
# The signed lists are checked here with the public keys of 7.9 of the
# release sources of 8.0, as a check of the listing only. The verification of
# the files is made in a guest of OpenBSD 8.0 (row K-2, H-005-05).
#
# The host never unpacks a package and never runs anything from one.

. validation/vt-032/lib.sh
TASK=validation/vt-008
EVID=$TASK/evidence
TOPURL=${MIRROR%/*}                      # .../pub/OpenBSD
URL79=$TOPURL/7.9
LISTS=$WORK/vt-008/lists
INCOMING=$WORK/vt-008/incoming
OFFER=$WORK/served/vt-008/incoming
KEYDIR=$WORK/release/src/etc/signify

mkdir -p "$LISTS" "$EVID"

# again URL FILE: a listing is retrieved anew, never resumed.
again() {
	rm -f "$2"
	fetch "$1" "$2"
}

# signed URL NAME KEY: retrieve a signed list and check its signature.
signed() {
	key=$KEYDIR/openbsd-79-$3.pub
	[ -f "$key" ] || die "no key of 7.9 in the release sources: $key"
	again "$1" "$LISTS/$2.sig"
	signify -V -e -q -p "$(cd "$KEYDIR" && pwd)/openbsd-79-$3.pub" \
	    -x "$LISTS/$2.sig" -m "$LISTS/$2" ||
		die "the signature of $1 is not valid"
}

# size_of URL NAME: the size that the mirror states for one file, written in
# the form of a line of index.txt.
size_of() {
	bytes=$(curl --fail --silent --show-error --head --proto '=https' \
	    --user-agent "$AGENT" "$1" | tr -d '\r' |
	    awk 'tolower($1) == "content-length:" { print $2 }')
	[ -n "$bytes" ] || die "no size for $1"
	printf -- '-rw-r--r-- 1 0 0 %s - - - - %s\n' "$bytes" "$2"
}

cmd_list() {
	signed "$URL79/SHA256.sig" top.SHA256 base
	signed "$URL79/amd64/SHA256.sig" sets.SHA256 base
	signed "$URL79/packages/amd64/SHA256.sig" packages.SHA256 pkg
	signed "$URL79/packages-stable/amd64/SHA256.sig" stable.SHA256 pkg
	signed "$TOPURL/syspatch/7.9/amd64/SHA256.sig" syspatch.SHA256 syspatch
	# The directory of the release has no index.txt: the size of the one file
	# that is taken from it is asked with a request for its header.
	size_of "$URL79/ports.tar.gz" ports.tar.gz >"$LISTS/top.index.txt"
	again "$URL79/amd64/index.txt" "$LISTS/sets.index.txt"
	again "$URL79/packages/amd64/index.txt" "$LISTS/packages.index.txt"
	again "$URL79/packages-stable/amd64/index.txt" "$LISTS/stable.index.txt"
	# Neither has the directory of the base patches: each file of its signed
	# list is asked for in the same way.
	: >"$LISTS/syspatch.index.txt"
	for name in $(sed -n 's/^SHA256 (\(syspatch79-[0-9a-z_-]*\.tgz\)) = .*/\1/p' "$LISTS/syspatch.SHA256"); do
		size_of "$TOPURL/syspatch/7.9/amd64/$name" "$name" >>"$LISTS/syspatch.index.txt"
	done
	python3 -I -B "$TASK/21-list.py" validation/vt-015/evidence/packages-packages-after.txt \
	    "$LISTS" > "$EVID/inputs-list.txt.new"
	mv "$EVID/inputs-list.txt.new" "$EVID/inputs-list.txt"
	cat "$EVID/inputs-list.txt"
}

# plain PATH: a path of the list, below pub/OpenBSD.
plain() {
	case $1 in
	*[!A-Za-z0-9._+/-]* | /* | *..*) die "not a plain path: $1" ;;
	7.9/* | syspatch/7.9/*) ;;
	*) die "not a path of OpenBSD 7.9: $1" ;;
	esac
}

# listed: "PATH SIZE" for each file of the list.
listed() {
	cat "$EVID/inputs-list.txt" "$EVID/inputs-list-added.txt" 2>/dev/null |
	    awk -F '\t' 'NF == 3 && $3 ~ /^[0-9]+$/ { print $2, $3 }'
}

cmd_add() {
	out=$EVID/inputs-list-added.txt
	[ -f "$out" ] || {
		echo "VT-008, row K-2: packages added to the list after the retrieval of it,"
		echo "because only OpenBSD 7.9 asks for them"
		echo
		printf 'kind\tpath below pub/OpenBSD\tsize in bytes\n'
	} >"$out"
	for name in "$@"; do
		found=
		for d in stable:packages-stable:"updated package" packages:packages:package; do
			label=${d%%:*} rest=${d#*:}
			grep -qF "SHA256 ($name) = " "$LISTS/$label.SHA256" || continue
			size=$(awk -v n="$name" '$NF == n { print $5 }' "$LISTS/$label.index.txt")
			[ -n "$size" ] || continue
			found=7.9/${rest%:*}/amd64/$name
			if listed | grep -q "^$found "; then
				echo "listed already: $found"
			else
				printf '%s\t%s\t%s\n' "${rest#*:}" "$found" "$size" >>"$out"
				echo "added: $found, $size bytes"
			fi
			break
		done
		[ -n "$found" ] || die "not in a signed list of the packages of 7.9: $name"
	done
}

cmd_fetch() {
	[ -f "$EVID/inputs-list.txt" ] || die "no list: run '20-inputs.sh list' first"
	mkdir -p "$INCOMING" "$OFFER"
	: >"$OFFER/files.txt"
	listed | while read -r path size; do
		plain "$path"
		[ -f "$WORK/mirror/pub/OpenBSD/$path" ] && continue
		f=$INCOMING/$path
		mkdir -p "${f%/*}" "$OFFER/${path%/*}"
		# the signed list of its directory goes with a file to the guest
		list=${path%/*}/SHA256.sig
		if [ ! -f "$OFFER/$list" ] && [ -f "$WORK/mirror/pub/OpenBSD/$list" ]; then
			ln -f "$WORK/mirror/pub/OpenBSD/$list" "$OFFER/$list"
		fi
		if [ ! -f "$f" ]; then
			echo "retrieving $path" >&2
			fetch "$TOPURL/$path" "$f.part"
			mv "$f.part" "$f"
		fi
		[ "$(wc -c <"$f" | tr -d ' ')" = "$size" ] ||
			die "the size differs from the listing: $path"
		ln -f "$f" "$OFFER/$path"
		case $path in
		syspatch/*) echo "syspatch $path" ;;
		7.9/packages*) echo "pkg $path" ;;
		*) echo "base $path" ;;
		esac >>"$OFFER/files.txt"
	done
	echo "retrieved: $(wc -l <"$OFFER/files.txt") files"
}

cmd_accept() {
	res=$1/o/verified.txt
	[ -f "$res" ] || die "no result of the verification: $res"
	while read -r word sum path rest; do
		[ "$word" = verified ] && [ -z "$rest" ] || die "not a line of the verification: $word $path"
		plain "$path"
		f=$INCOMING/$path
		dest=$WORK/mirror/pub/OpenBSD/$path
		[ -f "$f" ] || continue
		[ "$(sha256sum "$f" | cut -d ' ' -f 1)" = "$sum" ] ||
			die "the file here is not the file that the guest verified: $path"
		mkdir -p "${dest%/*}"
		mv "$f" "$dest"
		rm -f "$OFFER/$path"
	done <"$res"
	out=$EVID/inputs.txt
	{
		echo "Files of OpenBSD 7.9 that VT-008 added to the local copy (row K-2)"
		echo "Source: $TOPURL (the default mirror of OpenBSD), over HTTPS"
		echo "Verification: in a guest of OpenBSD 8.0 with the keys of 7.9 of its"
		echo "/etc/signify (job-k2.sh)"
		echo
		printf 'file\tsize in bytes\tSHA-256\tresult\n'
		for path in $(listed | cut -d ' ' -f 1); do
			plain "$path"
			dest=$WORK/mirror/pub/OpenBSD/$path
			if [ -f "$dest" ]; then
				printf '%s\t%s\t%s\tverified\n' "$path" "$(wc -c <"$dest" | tr -d ' ')" \
				    "$(sha256sum "$dest" | cut -d ' ' -f 1)"
			else
				printf '%s\t-\t-\tNOT VERIFIED, not in the local copy\n' "$path"
			fi
		done
	} >"$out.new"
	mv "$out.new" "$out"
	echo "written: $out; files not in the local copy: $(grep -c 'NOT VERIFIED' "$out" || true)"
}

case ${1:-} in
list) cmd_list ;;
add) shift; [ $# -gt 0 ] || die "usage: 20-inputs.sh add FILE.tgz..."; cmd_add "$@" ;;
fetch) cmd_fetch ;;
accept) [ $# -eq 2 ] || die "usage: 20-inputs.sh accept RUNDIR"; cmd_accept "$2" ;;
*) die "usage: 20-inputs.sh list | add FILE.tgz... | fetch | accept RUNDIR" ;;
esac
