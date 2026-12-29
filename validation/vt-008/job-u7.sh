#!/bin/sh
# VT-008, row U-7, on a snapshot of the guest that was upgraded with the
# completion script held back: the new base system with the packages of 7.9.
# The host signs in at the sign-in screen when the job asks for it.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
echo "$SERVICE/pub/OpenBSD" >/etc/installurl

echo "release: $(sysctl -n kern.osrelease)"
echo "=== the test daemon"
rcctl check kulea_test_daemon
echo "rcctl check: status $?"
ps -U _kuleatest -o user,command
echo "=== a program of the desktop"
inv u7-program "su tester -c 'mousepad --version'"
echo "=== the session that xenodm starts"
pgrep -q -x xenodm && echo "xenodm runs"
ask sign-in 600
w=0
until pgrep -q -U tester -x xfce4-session || [ $w -ge 120 ]; do
	sleep 2
	w=$((w + 2))
done
if pgrep -q -U tester -x xfce4-session; then
	echo "xfce4-session of tester runs after $w s"
else
	echo "no xfce4-session of tester within $w s"
fi
sleep 30
ps -U tester -o command | tee "$O/u7-processes.txt"
say capture-session
sleep 5
tail -20 /home/tester/.xsession-errors 2>/dev/null | tee "$O/u7-session-errors.txt"

echo "=== the package tools"
inv u7-pkg_info "pkg_info -q"
net_inv u7-dry "pkg_add -n -u"
echo "=== the keys of /etc/signify"
ls /etc/signify | tee "$O/u7-signify.txt"
end_run 0
