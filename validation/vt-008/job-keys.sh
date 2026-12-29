#!/bin/sh
# VT-008, design item 4: the three test key pairs, on vt008-b. The private
# keys stay in the guest, in a directory that only tester, who signs, can
# read. The public keys go to the work area over the transfer of the rig; no
# key is printed, and none is committed.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
KEYS=/home/tester/keys
status=0
if [ -e $KEYS ]; then
	echo "$KEYS exists already"
	end_run 1
fi
install -d -o tester -g tester -m 700 $KEYS
for k in 79-pkg 80-pkg 81-pkg; do
	su tester -c "signify -G -n -p $KEYS/kuleatest-$k.pub -s $KEYS/kuleatest-$k.sec" || status=1
done
ls -ld $KEYS
ls $KEYS
cp $KEYS/*.pub "$O/"
end_run $status
