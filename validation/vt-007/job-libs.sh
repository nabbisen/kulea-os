#!/bin/sh
# VT-007, row K-3: which updated package needs a newer library than the guest
# before the update has, so that a variant of the source can leave out a
# package that another needs, and which needs a newer version by its
# dependency lines. Run on vt007-d (before the update) and on
# vt007-du (after it). Reads the packing lists, changes nothing.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
echo "=== libraries of the installed packages"
for p in /var/db/pkg/*; do
	n=${p##*/}
	sed -n "s/^@lib /$n /p" "$p/+CONTENTS" >>"$O/libs-provided.txt"
	sed -n "s/^@wantlib /$n /p" "$p/+CONTENTS" >>"$O/libs-wanted.txt"
	sed -n "s/^@depend /$n /p" "$p/+CONTENTS" >>"$O/depends.txt"
	echo "$n" >>"$O/installed.txt"
done
wc -l "$O/libs-provided.txt" "$O/libs-wanted.txt" "$O/depends.txt" "$O/installed.txt"
end_run 0
