#!/bin/sh
# VT-033, design item 9 of H-006-02: the two files of the snapshot input of
# row R-6. Run from the top directory of the repository.
#
# usage: sh validation/vt-033/60-snapshot.sh size
#        sh validation/vt-033/60-snapshot.sh retrieve
#
# size      asks a mirror that OpenBSD lists for the size of SHA256.sig and of
#           bsd.rd of the directory snapshots/amd64, without their content.
# retrieve  asks the sizes again, stops when one is above its limit, and then
#           retrieves each of the two files once, into a directory of its own
#           in the work area, apart from the local copy. It refuses to run
#           when that directory exists: a file is not retrieved a second time.
#
# Nothing else is requested from that directory, and no listing of it. The
# requests are those of 20-fetch.sh of VT-032: HTTPS only, with its client
# identification. Nothing of these files is started or installed, here or
# elsewhere. They are verified and read in a guest.

. validation/vt-032/lib.sh

BASE=https://cdn.openbsd.org/pub/OpenBSD/snapshots/amd64
DIR=$WORK/vt-033/snapshot
LIST_LIMIT=65536                 # 64 KiB
KERNEL_LIMIT=16777216            # 16 MiB

# size_of NAME: the length that the mirror states, asked without the content.
size_of() {
	curl --fail --silent --show-error --head --proto '=https' \
	    --user-agent "$AGENT" --max-time 60 "$BASE/$1" |
	    tr -d '\r' | awk 'tolower($1) == "content-length:" { print $2 }' | tail -1
}

sizes() {
	list=$(size_of SHA256.sig) || die "the size of SHA256.sig was not answered"
	kernel=$(size_of bsd.rd) || die "the size of bsd.rd was not answered"
	case "$list:$kernel" in
	*[!0-9:]* | :* | *:) die "a size was not answered: '$list' '$kernel'" ;;
	esac
	echo "SHA256.sig $list bytes, limit $LIST_LIMIT"
	echo "bsd.rd     $kernel bytes, limit $KERNEL_LIMIT"
	[ "$list" -le $LIST_LIMIT ] && [ "$kernel" -le $KERNEL_LIMIT ] ||
		die "a size is above its limit: nothing is retrieved"
}

case ${1:-} in
size)
	sizes
	;;
retrieve)
	[ ! -e "$DIR" ] || die "$DIR exists: a file is not retrieved a second time"
	sizes
	mkdir -p "$DIR"
	date -u '+day of the retrieval (UTC): %Y-%m-%d' | tee "$DIR/day"
	fetch "$BASE/SHA256.sig" "$DIR/SHA256.sig"
	fetch "$BASE/bsd.rd" "$DIR/bsd.rd"
	(cd "$DIR" && sha256sum SHA256.sig bsd.rd && stat -c '%s %n' SHA256.sig bsd.rd) |
	    tee "$DIR/files"
	;;
*)
	die "usage: 60-snapshot.sh size | retrieve"
	;;
esac
