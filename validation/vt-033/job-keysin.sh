#!/bin/sh
# VT-033, design item 2: the public test keys are placed in /etc/signify of
# the assembly machine, where the public keys of OpenBSD are. No private key
# comes here. The new state of the guest is recorded after this job.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
OUT=/tmp/vt033-out
mkdir -p "$OUT"
status=0
for k in 80-pkg 80-media 81-pkg 81-media; do
	install -m 444 -o root -g wheel "$DIR/kuleatest-$k.pub" /etc/signify/ || status=1
done
ls -l /etc/signify >"$OUT/etc-signify.txt"
cat "$OUT/etc-signify.txt"
finish $status
