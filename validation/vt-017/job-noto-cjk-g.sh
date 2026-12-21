#!/bin/sh
# VT-017, answer 1 of the review of Parts 1 and 2: the package noto-cjk in the
# session guest, before the rows I (a person judges the captures of the
# candidate window). The job of root (flows.py of VT-015; the agent runs it at
# once). The fonts that the guest has before and after are printed, and whether
# fontconfig finds a font for Japanese glyphs. A package that the local copy
# lacks makes pkg_add fail; the job asks the host (need-packages-N), which adds
# the package file and answers. Output goes to the serial port.

DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
PACKAGES="noto-cjk"
ROUNDS=6

echo "=== job-noto-cjk-g begin"
echo "--- installed package count before: $(pkg_info -q | wc -l | tr -d ' ')"
echo "--- fonts before: fc-list :lang=ja (families for Japanese)"
fc-list :lang=ja family | sort -u
echo "--- fonts before: fc-list, number of fonts: $(fc-list | wc -l | tr -d ' ')"
fc-list family | sort -u
echo "--- fc-match for the sample text of the prototype (sans, Japanese): $(fc-match 'sans:lang=ja')"
echo "--- df -k /usr/local before"
df -k /usr/local
round=1
while :; do
	echo "--- round $round: pkg_add -v -I $PACKAGES"
	pkg_add -v -I $PACKAGES
	status=$?
	echo "--- exit status of pkg_add: $status"
	[ "$status" -eq 0 ] && break
	[ "$round" -lt "$ROUNDS" ] || break
	ask "need-packages-$round" 900 || break
	[ "$(cat /tmp/rig-ack)" = none ] && break
	round=$((round + 1))
done
echo "--- installed package count after: $(pkg_info -q | wc -l | tr -d ' ')"
echo "--- the package files of noto-cjk (pkg_info -L, the first lines)"
pkg_info -L noto-cjk | head -n 12
echo "--- fonts after: fc-list :lang=ja (families for Japanese)"
fc-cache -f
fc-list :lang=ja family | sort -u
echo "--- fonts after: fc-list, number of fonts: $(fc-list | wc -l | tr -d ' ')"
echo "--- fc-match for the sample text of the prototype (sans, Japanese): $(fc-match 'sans:lang=ja')"
echo "--- df -k /usr/local after"
df -k /usr/local
echo "=== job-noto-cjk-g end $status"
finish "$status"
