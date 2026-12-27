#!/bin/sh
# VT-009, rows R-1 to R-5 and R-7, on vt009-d from its recorded state: one
# case in one run (file "param": CASE). PKG_PATH is set in the command of each
# invocation. "official" is the package directory of release 8.0 in the local
# copy, written as its address unless the case says "installpath"; "test",
# "own", "r4", and "r4own" are test repositories of the rig (50-repo.py),
# written with the expansions %v and %a.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib9.sh"
. "$DIR/lib9d.sh"
. "$DIR/param"
begin_run
wait_relink
echo "=== case $CASE"

expanded() { echo "$SERVICE/vt-009/$1/%v/%a/"; }
TEST=$(expanded test)

# the measurements around a case: a is before, b after the first invocation,
# c after the second one, when the case has a second one
list_before

case $CASE in
r1-address | r1-installpath | r1-installpath-same | r2-test-alone)	# R-1, R-2
	name=kulea-test-daemon
	case $CASE in
	r1-address) pp="$OFFICIAL:$TEST" ;;
	r1-installpath) pp="installpath:$TEST" ;;
	r1-installpath-same)
		# a package without dependencies: a dependency of the daemon has an
		# updated package that the local copy does not hold
		pp="installpath:$TEST" name=kulea-test-same
		;;
	r2-test-alone) pp="$TEST" ;;
	esac
	measure $CASE-a
	net_inv add "PKG_PATH=$pp $add $name"
	measure $CASE-b
	read_back
	recorded kulea-test-daemon kulea-test-same json-c py3-atspi >"$O/recorded.txt"
	;;
r3-ot | r3-to | r3-own-ot | r3-own-to)		# R-3
	case $CASE in
	r3-ot) pp="$OFFICIAL:$TEST" ;;
	r3-to) pp="$TEST:$OFFICIAL" ;;
	r3-own-ot) pp="$OFFICIAL:$(expanded own)" ;;
	r3-own-to) pp="$(expanded own):$OFFICIAL" ;;
	esac
	recorded xfce4-xkb >"$O/recorded-before.txt"
	measure $CASE-a
	# the update first, from the recorded state, which has 0.9.0p0 installed
	net_inv update "PKG_PATH=$pp $add -u xfce4-xkb"
	measure $CASE-b
	recorded xfce4-xkb >"$O/recorded-update.txt"
	# then the installation by name, without the package
	pkg_delete -I -x xfce4-xkb >"$O/delete.txt" 2>&1
	net_inv add "PKG_PATH=$pp $add xfce4-xkb"
	measure $CASE-c
	read_back
	recorded xfce4-xkb >"$O/recorded.txt"
	;;
r4-add | r4own-add)				# R-4
	measure $CASE-a
	net_inv add "PKG_PATH=$OFFICIAL:$(expanded ${CASE%-add}) $add kulea-test-daemon"
	measure $CASE-b
	read_back
	recorded kulea-test-daemon xfce4-xkb >"$O/recorded.txt"
	;;
r4-update)
	net_inv first "PKG_PATH=$(expanded s80):$OFFICIAL $add kulea-test-daemon"
	recorded kulea-test-daemon xfce4-xkb >"$O/recorded-first.txt"
	measure $CASE-a
	net_inv update "PKG_PATH=$OFFICIAL:$(expanded r4) $add -u kulea-test-daemon"
	measure $CASE-b
	read_back
	recorded kulea-test-daemon xfce4-xkb >"$O/recorded.txt"
	grep '^@depend' /var/db/pkg/kulea-test-daemon-*/+CONTENTS >>"$O/recorded.txt"
	;;
r5-with | r5-without)				# R-5
	# The test packages are those without a dependency: the update of
	# everything would ask for the updated package of json-c, which the
	# local copy does not hold.
	if [ $CASE = r5-with ]; then
		net_inv first "PKG_PATH=$TEST:$OFFICIAL $add kulea-test-same kulea-test-config xfce4-xkb"
	else
		measure $CASE-a
		net_inv name "PKG_PATH=installpath $add kulea-test-daemon"
		measure $CASE-b
	fi
	pkg_info -q | sort >"$O/installed-before-update.txt"
	measure $CASE-c
	with_missing update "PKG_PATH=installpath $add -u"
	measure $CASE-d
	pkg_info -q | sort >"$O/installed-after-update.txt"
	diff "$O/installed-before-update.txt" "$O/installed-after-update.txt" >"$O/update-diff.txt"
	read_back
	recorded kulea-test-same kulea-test-config xfce4-xkb quirks >"$O/recorded.txt"
	;;
r7-differs | r7-equal)				# R-7
	existing=/usr/local/share/examples/kulea-test-clash/existing
	mkdir -p "$(dirname $existing)"
	if [ $CASE = r7-equal ]; then
		cp "$DIR/existing" $existing
	else
		echo "a file of the administrator, not of the package" >$existing
	fi
	chmod 644 $existing
	pkg_info -E /usr/local/man/man1/bzip2.1 >"$O/owner.txt" 2>&1
	sha256 /usr/local/man/man1/bzip2.1 $existing >"$O/files-before.txt"
	measure $CASE-a
	net_inv add "PKG_PATH=$TEST:$OFFICIAL $add kulea-test-clash"
	measure $CASE-b
	sha256 /usr/local/man/man1/bzip2.1 $existing >"$O/files-after.txt"
	ls -d /usr/local/share/examples/kulea-test-clash/new >>"$O/files-after.txt" 2>&1
	read_back
	;;
*) end_run 1 ;;
esac
[ -f "$O/recorded.txt" ] && cat "$O/recorded.txt"
end_run 0
