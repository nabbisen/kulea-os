#!/bin/sh
# VT-013, row N-2 (an addition to VT-015, row V-3; review, section 1.3): with
# /log-level of the type string and the value always in the default of the
# profile for the channel xfce4-notifyd (a file in the directory of the
# profile, as an overlay in the snapshot of the run; nothing set by the user),
# a displayed notification is logged, the plugin of the panel lists it, and
# it is gone from the list after it is dismissed there. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run n2 begin"
target=/usr/local/share/kulea/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-notifyd.xml
echo "--- the default of the profile before"
cat "$target"
install -m 644 "$DIR/default-xfce4-notifyd.xml" "$target"
echo "installed in the snapshot: $(sha256 "$target")"
fresh_home tester
ask login-shown 600
in_session t-n2.sh 600
echo "=== run n2 end"
finish 0
