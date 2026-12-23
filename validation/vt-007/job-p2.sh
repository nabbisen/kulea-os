#!/bin/sh
# VT-007, row P-2 and the run of P-4: syspatch without an option on vt007-p, a
# copy of vt007-s; the new state is recorded and is the start of later rows.
# First while the relinking of the kernel that rc(8) starts is running.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
echo "=== row P-2"
if relinking; then
	echo "the relinking of the kernel is running"
else
	echo "no relinking is running: it is started by hand, as rc(8) does"
	/usr/libexec/reorder_kernel >/dev/null 2>&1 &
	sleep 2
fi
relinking && echo "relinking: running" || echo "relinking: not running"
inv p2-relink 'syspatch'
relinking && echo "relinking after that run: still running" || echo "relinking after that run: ended"
inv p2-relink-check 'syspatch -c'
wait_relink
measure p2-a
net_inv p2-install 'syspatch'
_n=0
while [ "$_n" -lt 3 ] && [ -n "$(as_daemon 'syspatch -c' 2>/dev/null)" ]; do
	_n=$((_n + 1))
	wait_relink
	inv "p2-more-$_n" 'syspatch' || true
done
echo "further runs needed: $_n"
wait_relink
measure p2-b
inv p2-check 'syspatch -c'
inv p2-list 'syspatch -l'
inv p2-again 'syspatch'
echo "=== row P-4"
boot_and_patches "after the installation, before a restart" | tee "$O/p4-before-restart.txt"
ls -lnT /bsd /bsd.booted 2>&1 | tee "$O/p4-kernel.txt"
sha256 /bsd /bsd.booted 2>&1 | tee -a "$O/p4-kernel.txt"
ls -l /usr/sbin/dbupdate
end_run 0
