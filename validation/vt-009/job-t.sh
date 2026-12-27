#!/bin/sh
# VT-009, rows T-1 to T-3, on vt009-d from its recorded state, which holds the
# four public test keys of the series 80 and 81 in /etc/signify as the site set
# would place them: one case in one run (file "param": CASE). Key files are
# compared with cmp(1) and no content of one is written out: a line states
# name, mode, size, and "equal" or "different".
#   deliver-same, deliver-different, deliver-absent     T-1
#   change, change-edited                               T-2
#   remove, remove-purge                                T-3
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

first="PKG_PATH=$(repository test):$OFFICIAL"
EXAMPLES=/usr/local/share/examples/kulea-test-config
SAVED=/tmp/keys-placed
mkdir -m 700 $SAVED && cp -p /etc/signify/kuleatest-*.pub $SAVED/ || end_run 1

# keys NAME: each test key file of /etc/signify against the file as it was
# placed before the case, and against the copy of the installed package
keys() {
	{
		for _n in 80-pkg 80-media 81-pkg 81-media 82-pkg 82-media; do
			_f=/etc/signify/kuleatest-$_n.pub
			if [ ! -f $_f ]; then
				echo "kuleatest-$_n.pub absent"
				continue
			fi
			_line="$(stat -f '%Sp %Su:%Sg %z inode %i' $_f)"
			if [ ! -f $SAVED/kuleatest-$_n.pub ]; then
				_line="$_line, not placed before"
			elif cmp -s $_f $SAVED/kuleatest-$_n.pub; then
				_line="$_line, equal to the file placed before"
			else
				_line="$_line, different from the file placed before"
			fi
			if [ ! -f $EXAMPLES/kuleatest-$_n.pub ]; then
				_line="$_line, the installed package has no copy"
			elif cmp -s $_f $EXAMPLES/kuleatest-$_n.pub; then
				_line="$_line, equal to the copy of the package"
			else
				_line="$_line, different from the copy of the package"
			fi
			echo "kuleatest-$_n.pub $_line"
		done
		ls /etc/signify/ | grep -c . | awk '{print "files in /etc/signify: " $1}'
	} >"$O/$1.keys.txt"
	echo "--- keys $1"
	cat "$O/$1.keys.txt"
}

# tried NAME REPOSITORY: whether a signed package of that repository is accepted
tried() {
	net_inv $1 "PKG_PATH=$(repository $2):$OFFICIAL $add kulea-test-daemon"
	pkg_info -q | grep '^kulea-test-daemon-' >"$O/$1.installed.txt" ||
	    echo "not installed" >"$O/$1.installed.txt"
	cat "$O/$1.installed.txt"
	recorded kulea-test-daemon >>"$O/$1.installed.txt"
	pkg_delete -I -x kulea-test-daemon >/dev/null 2>&1
}

list_before
case $CASE in
deliver-same | deliver-different | deliver-absent)	# T-1
	case $CASE in
	deliver-different)
		# another public key in one of the four files
		cp /etc/signify/kuleatest-80-media.pub /etc/signify/kuleatest-81-media.pub
		;;
	deliver-absent) rm /etc/signify/kuleatest-81-media.pub ;;
	esac
	keys before
	measure $CASE-a
	net_inv add "$first $add kulea-test-config-80.0.0"
	measure $CASE-b
	keys after
	;;
change | change-edited)				# T-2
	inv setup-add "$first $add kulea-test-config-80.0.0" || end_run 1
	if [ $CASE = change-edited ]; then
		# the administrator changes the comment line of one file; the key
		# stays the same
		sed -i '1s/.*/untrusted comment: changed by the administrator/' \
		    /etc/signify/kuleatest-80-pkg.pub
	fi
	keys before
	measure $CASE-a
	net_inv update "PKG_PATH=$(repository updated):$OFFICIAL $add -u kulea-test-config"
	measure $CASE-b
	keys after
	pkg_info -q | grep '^kulea-test-config-' >"$O/config.txt"
	recorded kulea-test-config >>"$O/config.txt"
	tried try-82 s82
	tried try-80 s80
	;;
remove | remove-purge)				# T-3
	inv setup-add "$first $add kulea-test-config-80.0.0" || end_run 1
	keys before
	measure $CASE-a
	flag=
	[ $CASE = remove-purge ] && flag=-c
	net_inv delete "pkg_delete -I -x $flag kulea-test-config"
	measure $CASE-b
	keys after
	tried try-80 s80
	;;
*) end_run 1 ;;
esac
read_back
rm -rf $SAVED
end_run 0
