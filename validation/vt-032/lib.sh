# Common settings of the procedure files of VT-032.
# This file is read by the other files. It is not run by itself.
# Run every procedure file from the top directory of the repository.

set -eu
umask 077

REL=80                                   # OpenBSD 8.0
ARCH=amd64
MIRROR=${KULEA_MIRROR:-https://cdn.openbsd.org/pub/OpenBSD/8.0}
WORK=${KULEA_WORK:-.git-exclude/work/phase1}
TREES=${KULEA_OPENBSD_TREES:-.git-exclude/projects/openbsd}
AGENT='curl/8 (research-client)'         # names neither the project nor a person

HERE=validation/vt-032
EVID=$HERE/evidence
LOCAL=$WORK/mirror/pub/OpenBSD/8.0       # local copy, in the layout of the mirrors
KEY=$WORK/keys/openbsd-$REL-base.pub     # exists only after 10-key.sh succeeded

die() {
	echo "error: $*" >&2
	exit 1
}

[ -f "$HERE/lib.sh" ] || die "run from the top directory of the repository"

# fetch URL FILE: retrieve over HTTPS only, resume a partial file.
fetch() {
	curl --fail --silent --show-error --location --proto '=https' \
	    --proto-redir '=https' --user-agent "$AGENT" \
	    --continue-at - --output "$2" "$1"
}
