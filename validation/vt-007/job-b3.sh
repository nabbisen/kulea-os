#!/bin/sh
# VT-007, row B-3: one failure of dbupdate on vt007-p against the stand-in.
# FAULT (file "param"):
#   unreach    the server is not started
#   untrusted  the authority of the test is not trusted: the certificate of
#              the server is rejected
#   badlist    the signed list is changed (30-variants.py)
#   badarch    the archive is changed (30-variants.py)
#   rootfull   / is full. The script installs the zone files (on /usr) before
#              it writes cert.pem (on /), so it fails with a part installed.
# Then the cause is removed and dbupdate is run again.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/standin.sh"
. "$DIR/param"
begin_run
wait_relink
echo "=== row B-3, $FAULT"
good=$SERVICE/pub/OpenBSD/dbupdates
case $FAULT in
badlist | badarch) source=$SERVICE/vt-007/db-$FAULT ;;
*) source=$good ;;
esac
standin_prepare "$source"
case $FAULT in
unreach) standin_trust both ;;
untrusted) standin_start ;;
badlist | badarch) standin_trust both; standin_start ;;
rootfull)
	standin_trust both
	standin_start
	;;
*) echo "unknown failure $FAULT"; end_run 1 ;;
esac
db_state before
if [ "$FAULT" = rootfull ]; then
	dd if=/dev/zero of=/fill bs=64k 2>/dev/null
	dd if=/dev/zero of=/fill-rest bs=512 2>/dev/null
	df / | tee "$O/b3-df.txt"
	# a run without the fault is not this row
	if cp /etc/ssl/cert.pem /probe 2>/dev/null; then
		echo "/ is not full"
		end_run 1
	fi
	rm -f /probe
fi
measure b3-a
inv b3-n 'dbupdate -n'
measure b3-b
inv b3-run 'dbupdate'
measure b3-c
db_state failed
ls -ln /etc/ssl | tee "$O/b3-etc-ssl.txt"
if [ "$FAULT" = untrusted ]; then
	# what ftp(1) says, which dbupdate(8) discards
	inv b3-ftp 'ftp -o /dev/null https://ftp.openbsd.org/pub/OpenBSD/dbupdates/80/SHA256.sig'
fi
echo "--- the cause is removed"
case $FAULT in
unreach) standin_start ;;
untrusted) standin_trust both ;;
badlist | badarch) standin_fetch "$good" ;;
rootfull) rm -f /fill /fill-rest; df / ;;
esac
inv b3-again 'dbupdate'
inv b3-again-n 'dbupdate -n'
db_state again
standin_log
end_run 0
