#!/bin/sh
# VT-007, row K-3: one failure of pkg_add -u on vt007-d. The file "param" of
# the job names the failure (FAULT):
#   unreach     /etc/installurl names an address that nothing answers
#   badpkg      one updated package is changed
#   short       one updated package is shortened
#   missingdep  a package that another needs is missing
#   full        /usr/local is full
#   readonly    /usr/local is read-only
# For badpkg, short and missingdep, /etc/installurl names the variant of
# 30-variants.py. Then, after the cause is removed, the update again.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/param"
begin_run
wait_relink
echo "=== row K-3, $FAULT"
good=$(cat /etc/installurl)
case $FAULT in
unreach) echo http://10.0.2.101/pub/OpenBSD >/etc/installurl ;;
badpkg | short | missingdep) echo "http://10.0.2.100/vt-007/pkg-$FAULT" >/etc/installurl ;;
full)
	dd if=/dev/zero of=/usr/local/vt007-fill bs=1m 2>/dev/null
	df -k /usr/local | tee "$O/k3-df.txt"
	;;
readonly)
	mount -ur /usr/local || echo "mount -ur /usr/local failed"
	mount | grep ' on /usr/local ' | tee "$O/k3-mount.txt"
	;;
*) echo "unknown failure $FAULT"; end_run 1 ;;
esac
pkg_info -q | sort >"$O/installed-before.txt"
measure k3-a
net_inv k3-run 'pkg_add -u -I -x'
measure k3-b
pkg_info -q | sort >/tmp/installed-after
diff "$O/installed-before.txt" /tmp/installed-after >"$O/installed-diff-failed.txt"
echo "--- installed after the failure"
cat "$O/installed-diff-failed.txt"
inv k3-check 'pkg_add -u -n -I -x'
ls -d /var/db/pkg/partial-* 2>/dev/null | tee "$O/k3-partial.txt"
echo "--- the cause is removed"
case $FAULT in
full) rm -f /usr/local/vt007-fill ;;
readonly) mount -uw /usr/local; mount | grep ' on /usr/local ' ;;
*) echo "$good" >/etc/installurl ;;
esac
net_inv k3-again 'pkg_add -u -I -x'
pkg_info -q | sort >/tmp/installed-again
diff "$O/installed-before.txt" /tmp/installed-again >"$O/installed-diff-again.txt"
inv k3-again-check 'pkg_add -u -n -I -x'
ls -d /var/db/pkg/partial-* 2>/dev/null | tee "$O/k3-partial-again.txt"
end_run 0
