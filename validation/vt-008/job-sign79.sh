#!/bin/sh
# VT-008, design item 4, on vt008-b: the daemon of the series 79, which was
# built on OpenBSD 7.9 and is delivered with this job, is signed with
# kuleatest-79-pkg. To be run on a snapshot.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
KEYS=/home/tester/keys
P=kulea-test-daemon-0.1.0
install -d -o tester -g tester -m 755 /home/tester/unsigned79 /home/tester/signed79
install -o tester -g tester -m 644 "$DIR/$P.tgz" /home/tester/unsigned79/ || end_run 1
inv sign-79-$P "su tester -c 'pkg_sign -v -s signify2 -s $KEYS/kuleatest-79-pkg.sec -o /home/tester/signed79 -S /home/tester/unsigned79'"
cp /home/tester/signed79/$P.tgz "$O/s79-pkg-$P.tgz" || end_run 1
ls -l "$O"/*.tgz
end_run 0
