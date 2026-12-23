#!/bin/sh
# VT-007, row P-3: one failure of syspatch on vt007-s. The file "param" of the
# job names the failure (FAULT):
#   unreach   /etc/installurl names an address that nothing answers
#   badlist   the signed list is changed
#   badpatch  one patch archive is changed
#   short     one patch archive is shortened
#   full      the filesystem that the patches write to (/usr) is full
#   readonly  it is read-only
# For badlist, badpatch and short, /etc/installurl names the variant of
# 30-variants.py. Then the check mode, the installation, the read-back, and,
# after the cause is removed, the installation again.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/param"
begin_run
echo "=== row P-3, $FAULT"
wait_relink
good=$(cat /etc/installurl)
case $FAULT in
unreach) echo http://10.0.2.101/pub/OpenBSD >/etc/installurl ;;
badlist | badpatch | short) echo "http://10.0.2.100/vt-007/$FAULT" >/etc/installurl ;;
full)
	dd if=/dev/zero of=/usr/vt007-fill bs=1m 2>/dev/null
	df -k /usr
	;;
readonly)
	mount -ur /usr || echo "mount -ur /usr failed"
	mount | grep ' on /usr '
	;;
*) echo "unknown failure $FAULT"; end_run 1 ;;
esac
echo "/etc/installurl: $(cat /etc/installurl)"
measure p3-a
inv p3-check 'syspatch -c'
net_inv p3-run 'syspatch'
measure p3-b
inv p3-list 'syspatch -l'
ls /var/syspatch
echo "--- the cause is removed"
case $FAULT in
full) rm -f /usr/vt007-fill ;;
readonly) mount -uw /usr; mount | grep ' on /usr ' ;;
*) echo "$good" >/etc/installurl ;;
esac
wait_relink
inv p3-after 'syspatch'
_n=0
while [ "$_n" -lt 3 ] && [ -n "$(as_daemon 'syspatch -c' 2>/dev/null)" ]; do
	_n=$((_n + 1))
	wait_relink
	inv "p3-after-$_n" 'syspatch' || true
done
inv p3-after-check 'syspatch -c'
inv p3-after-list 'syspatch -l'
end_run 0
