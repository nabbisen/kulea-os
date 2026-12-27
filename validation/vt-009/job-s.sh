#!/bin/sh
# VT-009, rows S-1 to S-4, on vt009-d from its recorded state: one case in one
# run (file "param": CASE). PKG_PATH is set in the command of each invocation:
# a test repository of the rig, followed by the package directory of the
# release, from which the dependencies come; for row S-4 the test repository
# alone, and for the official package of row S-3 the release alone.
#   accept-80, accept-81   S-1
#   refuse-unsigned, refuse-00, refuse-media, refuse-changed, refuse-wrongkey
#                          S-2
#   signer-test, signer-official   S-3
#   official-name          S-4
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib9.sh"
. "$DIR/param"
begin_run
wait_relink
echo "=== case $CASE"

repository() { echo "$SERVICE/vt-009/$1/$R/$A/"; }

# what a test package or an attempt leaves behind
present() {
	ls -d /var/db/pkg/kulea* /var/db/pkg/partial-* /var/db/pkg/.libs* \
	    /etc/rc.d/kulea_* /etc/kulea /usr/local/libexec/kulea /usr/local/share/kulea 2>/dev/null
	grep -E '^_kuleatest:' /etc/passwd /etc/group
}

# the lines of the installed packing list that record the source
recorded() {
	for _p in "$@"; do
		for _f in /var/db/pkg/$_p-[0-9]*/+CONTENTS; do
			[ -f "$_f" ] && grep -E '^@(name|url|signer|digital-signature)' "$_f"
		done
	done
}

read_back() {
	pkg_info -q | sort >"$O/installed-after.txt"
	diff "$O/installed-before.txt" "$O/installed-after.txt" >"$O/installed-diff.txt"
	echo "installed packages that differ:"
	cat "$O/installed-diff.txt"
	present >"$O/present.txt"
	echo "of the test packages, present:"
	cat "$O/present.txt"
}

# the other public key in the file of the name kuleatest-80-pkg (row S-2)
if [ "$CASE" = refuse-wrongkey ]; then
	cp /etc/signify/kuleatest-81-pkg.pub /etc/signify/kuleatest-80-pkg.pub
	cmp -s /etc/signify/kuleatest-80-pkg.pub /etc/signify/kuleatest-81-pkg.pub &&
	    echo "kuleatest-80-pkg.pub now equals kuleatest-81-pkg.pub" >"$O/wrongkey.txt"
fi

pkg_info -q | sort >"$O/installed-before.txt"
measure $CASE-a

add='pkg_add -I -x'
case $CASE in
accept-80) net_inv add "PKG_PATH=$(repository s80):$OFFICIAL $add kulea-test-daemon" ;;
accept-81) net_inv add "PKG_PATH=$(repository s81):$OFFICIAL $add kulea-test-daemon" ;;
refuse-unsigned) net_inv add "PKG_PATH=$(repository unsigned):$OFFICIAL $add kulea-test-daemon" ;;
refuse-00) net_inv add "PKG_PATH=$(repository s00):$OFFICIAL $add kulea-test-daemon" ;;
refuse-media) net_inv add "PKG_PATH=$(repository smedia):$OFFICIAL $add kulea-test-daemon" ;;
refuse-changed) net_inv add "PKG_PATH=$(repository changed):$OFFICIAL $add kulea-test-daemon" ;;
refuse-wrongkey) net_inv add "PKG_PATH=$(repository s80):$OFFICIAL $add kulea-test-daemon" ;;
signer-test)
	net_inv add "PKG_PATH=$(repository s80):$OFFICIAL $add -D SIGNER=openbsd-80-pkg kulea-test-daemon"
	;;
signer-official)
	net_inv add "PKG_PATH=$OFFICIAL $add -D SIGNER=kuleatest-80-pkg json-c"
	;;
official-name)
	recorded xfce4-xkb >"$O/recorded-before.txt"
	net_inv add "PKG_PATH=$(repository test) $add xfce4-xkb"
	pkg_info -q | grep -E '^xfce4-xkb-' >"$O/after-add.txt"
	cat "$O/after-add.txt"
	net_inv update "PKG_PATH=$(repository test) $add -u xfce4-xkb"
	;;
*) end_run 1 ;;
esac
measure $CASE-b
read_back

case $CASE in
accept-*) recorded kulea-test-daemon json-c >"$O/recorded.txt"; cat "$O/recorded.txt" ;;
official-name)
	recorded xfce4-xkb >"$O/recorded.txt"
	cat "$O/recorded.txt"
	# the signer of every installed package, read as in VT-007, row K-2
	inv signers 'grep -h "^@signer" /var/db/pkg/*/+CONTENTS | sort | uniq -c'
	echo "installed packages: $(pkg_info -q | wc -l | tr -d ' ')"
	pkg_info -q | wc -l | tr -d ' ' >"$O/installed-count.txt"
	;;
esac
end_run 0
