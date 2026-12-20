#!/bin/sh
# VT-017: the disk layout and the free space of the session guest. No change.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== job-disk begin"
echo "--- df -k"
df -k | tee "$OUT/df.txt"
echo "--- disklabel sd0"
disklabel sd0
echo "--- installed packages: $(pkg_info -q | wc -l | tr -d ' ')"
echo "--- fonts (fc-list: family only)"
fc-list : family | sort -u | head -40
echo "=== job-disk end 0"
finish 0
