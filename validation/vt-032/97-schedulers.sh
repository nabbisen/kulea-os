#!/bin/sh
# VT-032, step 3, WP-10, item 1: the job scheduling software in the package
# set of OpenBSD 8.0 for amd64.
#
# usage: sh validation/vt-032/97-schedulers.sh
#
# Two searches, so that a scheduler is found by its name or by what its
# port says it is:
#   1. The names of the signed package list of the local copy (SHA256.sig of
#      the package directory, verified with openbsd-80-pkg.pub of the
#      release sources), against the pattern NAMES below.
#   2. The COMMENT lines of every Makefile and the pkg/DESCR files of the
#      ports tree of the release, against the pattern WORDS below. For each
#      port found, its COMMENT and whether a package of its name is in the
#      signed list.
# The host reads text files only; it unpacks no package and runs nothing
# from a package or a port. The result is written to
# evidence/schedulers-search.txt. Which hit is a candidate is decided in the
# record, with the reason for each hit that is not.

. validation/vt-032/lib.sh
PKGDIR=$LOCAL/packages/$ARCH
PKEY=$WORK/release/src/etc/signify/openbsd-$REL-pkg.pub
PORTS=$WORK/release/ports
OUT=validation/vt-032/evidence/schedulers-search.txt

NAMES='buildbot|jenkins|hudson|gitlab|runner|laminar|concourse|gocd|drone|woodpecker|cruise|teamcity|bamboo|forgejo|gitea|zuul|tekton|airflow|rundeck|nomad|slurm|torque|celery|jobber|cronicle|schedul|^ci-|-ci-'
WORDS='continuous integration|continuous delivery|build ?bot|build farm|build server|automation server|job schedul|batch schedul|cluster schedul|workload orchestr|ci/cd|ci server|ci system|ci runner|job runner|task runner|workflow engine|build automation'

tmp=$(mktemp -d) || die "no temporary directory"
trap 'rm -rf "$tmp"' EXIT
signify -V -e -q -p "$PKEY" -x "$PKGDIR/SHA256.sig" -m "$tmp/list" ||
	die "the signed package list does not verify"
sed -n 's/^SHA256 (\(.*\)\.tgz) = .*/\1/p' "$tmp/list" | sort >"$tmp/names"

{
	echo "VT-032, step 3, WP-10, item 1: job scheduling software in the package set"
	echo "(97-schedulers.sh)"
	echo
	echo "Signed package list: $PKGDIR/SHA256.sig, verified with openbsd-$REL-pkg.pub"
	echo "of the release sources (signify -V -e); $(wc -l <"$tmp/names") package files named."
	echo
	echo "1. Package names matching (case ignored): $NAMES"
	grep -i -E "$NAMES" "$tmp/names" | sed 's/^/   /'
	echo
	echo "2. Ports whose COMMENT or pkg/DESCR matches (case ignored): $WORDS"
	echo "   (infrastructure/ excluded; the directory of the port, its COMMENT, its lines"
	echo "   PKGNAME and DISTNAME as written, and the packages of the signed list whose"
	echo "   name is the directory name, without py-, followed by a version)"
	(cd "$PORTS" && find . -path ./infrastructure -prune -o \
	    \( -name Makefile -o -name Makefile.inc -o -name 'DESCR*' \) -type f -print |
	    grep -v /CVS/ | while read -r f; do
		case $f in
		*/pkg/DESCR*) grep -i -q -E "$WORDS" "$f" && echo "${f%/pkg/*}" ;;
		*) grep -i -E '^COMMENT' "$f" | grep -i -q -E "$WORDS" && dirname "$f" ;;
		esac
	done) | sed 's|^\./||' | sort -u >"$tmp/ports"
	while read -r port; do
		comment=$(grep -h -E '^COMMENT' "$PORTS/$port/Makefile" "$PORTS/$port/Makefile.inc" \
		    2>/dev/null | head -n 1 | sed 's/^COMMENT[-a-z]*[[:space:]]*=[[:space:]]*//')
		base=$(basename "$port" | sed 's/^py-//')
		pkgs=$(grep -E "(^|-)$base-[0-9]" "$tmp/names" | tr '\n' ' ')
		names=$(grep -h -E '^(PKGNAME|DISTNAME)[[:space:]]*=' "$PORTS/$port/Makefile" 2>/dev/null |
		    tr -s ' \t' ' ' | tr '\n' ';')
		echo "   $port: ${comment:-(no COMMENT in this directory)}"
		echo "      ${names:-(no PKGNAME or DISTNAME line)} packages named *-$base-VERSION: ${pkgs:-none}"
	done <"$tmp/ports"
} >"$OUT"
echo "written: $OUT"
