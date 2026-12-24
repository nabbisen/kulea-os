#!/bin/sh
# VT-007, row K-1: the two dry-run modes of pkg_add -u, -n and -s. Run on
# vt007-d (updates present) and on vt007-du (none).
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
wait_relink
echo "=== row K-1"
echo "installed packages: $(pkg_info -q | wc -l | tr -d ' ')" | tee "$O/k1-state.txt"
measure k1-a
net_inv k1-n 'pkg_add -u -n -I -x'
measure k1-b
net_inv k1-s 'pkg_add -u -s -I -x'
measure k1-c
console_inv k1 'pkg_add -u -n -I -x'
# K-2: how the signer of an installed package is read (on vt007-du, after its
# update)
inv k1-signer 'grep -E "^@(name|signer|digital-signature)" /var/db/pkg/python-3*/+CONTENTS'
inv k1-info 'pkg_info -f "$(ls /var/db/pkg | grep "^python-3")" | grep -E "^@(name|signer|digital-signature)"'
# K-3: the version bounds of the dependencies, for the choice of the package
# that is taken away (on vt007-du, the updated versions)
inv k1-depends 'for p in /var/db/pkg/*; do sed -n "s|^@depend |${p##*/} |p" $p/+CONTENTS; done'
end_run 0
