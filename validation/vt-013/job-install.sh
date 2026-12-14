#!/bin/sh
# VT-013: stage "install" of the guests vt013-a and vt013-b: the prototype of
# VT-013 on top of the profile of VT-015. Root job (agent). The file variant
# names the variant.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
variant=$(cat "$DIR/variant")
echo "=== guest-install begin (variant $variant)"
sh "$DIR/install.sh" "$DIR" "$variant" || finish 1
echo "--- services and flags, unchanged by this stage"
cat /etc/rc.conf.local
id tester; id tester2
sync
echo "=== guest-install end"
finish 0
