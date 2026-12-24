#!/bin/sh
# VT-007, row B-2: dbupdate -n and dbupdate with an update present and with
# none, on vt007-p against the stand-in (standin.sh). PART (file "param"):
# daemon, or console (the same invocations at the console).
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/standin.sh"
. "$DIR/param"
begin_run
wait_relink
echo "=== row B-2, $PART"
standin_prepare "$SERVICE/pub/OpenBSD/dbupdates"
standin_trust both
standin_start
db_state before
if [ "$PART" = console ]; then
	console_inv b2-n 'dbupdate -n'
	console_inv b2-install 'dbupdate'
	console_inv b2-none 'dbupdate'
	db_state after
	standin_log
	end_run 0
fi
measure b2-a
inv b2-n-present 'dbupdate -n'
measure b2-b
inv b2-n-again 'dbupdate -n'
measure b2-c
inv b2-install 'dbupdate'
measure b2-d
db_state after
inv b2-n-none 'dbupdate -n'
inv b2-none 'dbupdate'
measure b2-e

# The read-back against the archive itself: what was installed is
# cert.local.pem followed by cert.pem of the archive, and the zone files.
mkdir -p /mnt/x
tar -xzf "$STANDIN/dbupdates.tgz" -C /mnt/x
tar -xf /mnt/x/cert.tar -C /mnt/x
tar -xf /mnt/x/zoneinfo.tar -C /mnt/x
{
	if cat /etc/ssl/cert.local.pem /mnt/x/etc/ssl/cert.pem | cmp -s - /etc/ssl/cert.pem; then
		echo "cert.pem is cert.local.pem followed by cert.pem of the archive"
	else
		echo "cert.pem differs from cert.local.pem followed by cert.pem of the archive"
	fi
	echo "certificates in cert.pem of the archive: $(grep -c 'BEGIN CERTIFICATE' /mnt/x/etc/ssl/cert.pem)"
	echo "--- diff -rq of the zone files of the archive and of the system"
	diff -rq /mnt/x/usr/share/zoneinfo /usr/share/zoneinfo && echo "no difference"
} 2>&1 | tee "$O/b2-readback.txt"
standin_log
end_run 0
