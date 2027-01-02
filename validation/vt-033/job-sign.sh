#!/bin/sh
# VT-033: the signing of the checksum list of the project content with the
# test key in the place of the media key, in the build guest, which holds the
# private key. Only the list comes in, and only the signed list goes out.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
KEYS=/home/tester/keys
S=/home/tester/sign
rm -rf $S
install -d -o tester -g tester -m 755 $S
install -o tester -g tester -m 644 "$DIR/content.list" $S/content.list
inv sign "su tester -c 'signify -S -e -s $KEYS/kuleatest-80-media.sec -m $S/content.list -x $S/content.list.sig'"
cat "$O/sign.err"
cp $S/content.list.sig "$O/content.list.sig" || end_run 1
end_run "$(cat "$O/sign.status")"
