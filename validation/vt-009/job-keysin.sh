#!/bin/sh
# VT-009, WP-1: on vt009-d the four public test keys of the series 80 and 81
# are placed in /etc/signify, as the site set places them at installation
# (KOS-SEC-06, section 3.1, item 4). The new state of the guest is recorded.
# No key is printed.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib9.sh"
begin_run
status=0
for n in 80-pkg 80-media 81-pkg 81-media; do
	install -o root -g wheel -m 644 "$DIR/kuleatest-$n.pub" /etc/signify/ || status=1
done
ls -l /etc/signify/kulea* >"$O/keys.txt"
cat "$O/keys.txt"
echo "installed packages: $(pkg_info -q | wc -l | tr -d ' ')"
end_run $status
