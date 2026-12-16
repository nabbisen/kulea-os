#!/bin/sh
# VT-013, row M-4 (variant A; addition of the review, section 1.3): whether
# defaults of the profile for the channel xfce4-session remove buttons of the
# dialog Log Out. The file default-xfce4-session.xml replaces the default of
# the channel in the directory of the profile, in the snapshot of the run only:
# the same file as the profile's, with /shutdown/ShowSuspend and
# /shutdown/ShowHibernate set to false. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run m4 begin"
target=/usr/local/share/kulea/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-session.xml
echo "--- the default of the profile before"
cat "$target"
install -m 644 "$DIR/default-xfce4-session.xml" "$target"
echo "installed in the snapshot: $(sha256 "$target")"
fresh_home tester
ask login-shown 600
in_session t-m4.sh 600
echo "=== run m4 end"
finish 0
