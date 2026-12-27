#!/bin/sh
# VT-009, WP-1: the seven test keys of design item 2, on vt009-b. The private
# keys stay in the guest, in a directory that only tester, who signs, can
# read. The public keys go to the work area over the transfer of the rig, for
# vt009-d and for the port kulea-test-config. No key is printed.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib9.sh"
begin_run
KEYS=/home/tester/keys
status=0
if [ -e $KEYS ]; then
	echo "$KEYS exists already"
	end_run 1
fi
install -d -o tester -g tester -m 700 $KEYS
for k in 80-pkg 80-media 81-pkg 81-media 82-pkg 82-media 00-pkg; do
	su tester -c "signify -G -n -p $KEYS/kuleatest-$k.pub -s $KEYS/kuleatest-$k.sec" || status=1
done
ls -ld $KEYS
ls -l $KEYS
cp $KEYS/*.pub "$O/"
end_run $status
