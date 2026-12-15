#!/bin/sh
# VT-013, rows M-2 and M-3 (variant A): a test copy of the panel default
# (test-m23/default.xml) in the directory of the profile, and the two entries of
# variant A with other icons, both in the snapshot of the run. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run m23 begin"
target=/usr/local/share/kulea/xdg/xfce4/panel/default.xml
install -m 644 "$DIR/default.xml" "$target"
echo "installed in the snapshot: $(sha256 "$target")"
echo "--- the icons that the two entries name, and the themes that hold them"
grep -H -E "^(Name|Icon)=" /usr/local/share/applications/kulea-session-*.desktop
for i in $(sed -n 's/^Icon=//p' /usr/local/share/applications/kulea-session-*.desktop | sort -u); do
	echo "$i: $(find /usr/local/share/icons -name "$i.*" | sed 's|/usr/local/share/icons/||' | awk -F/ '{print $1}' | sort | uniq -c | tr '\n' ' ')"
done
echo "--- the icon theme of the profile"
grep -i "IconThemeName" /usr/local/share/kulea/xdg/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml
echo "--- icons of the installed themes whose names say suspend or hibernate"
find /usr/local/share/icons -name "*suspend*" -o -name "*hibernate*" | sed 's|/usr/local/share/icons/||' | awk -F/ '{n=$NF; sub(/\.[a-z]*$/, "", n); print $1 " " n}' | sort -u
# M-3 asks for icons that the themes hold: in the snapshot of this run the two
# entries of the prototype name the icons of the session manager
for e in suspend hibernate; do
	sed -i "s/^Icon=.*/Icon=xfsm-$e/" /usr/local/share/applications/kulea-session-$e.desktop
	grep -H "^Icon=" /usr/local/share/applications/kulea-session-$e.desktop
done
fresh_home tester
ask login-shown 600
in_session t-m23.sh 600
echo "=== run m23 end"
finish 0
