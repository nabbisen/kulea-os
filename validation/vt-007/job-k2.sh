#!/bin/sh
# VT-007, row K-2: pkg_add -u without interaction and without a progress
# meter, on vt007-du, a copy of vt007-d; the new state is recorded. Then the
# same again (nothing to install), the dry run, and how the signer of an
# installed package is read.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
wait_relink
echo "=== row K-2"
pkg_info -q | sort >"$O/installed-before.txt"
measure k2-a
net_inv k2-update 'pkg_add -u -I -x'
measure k2-b
pkg_info -q | sort >"$O/installed-after.txt"
diff "$O/installed-before.txt" "$O/installed-after.txt" >"$O/installed-diff.txt"
net_inv k2-again 'pkg_add -u -I -x'
net_inv k2-dry-after 'pkg_add -u -n -I -x'
inv k2-signers 'grep -h "^@signer" /var/db/pkg/*/+CONTENTS | sort | uniq -c'
end_run 0
