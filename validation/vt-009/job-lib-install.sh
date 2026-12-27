# VT-009: functions of the jobs of the rows R, A, and T on vt009-d, read after
# job-lib.sh of this directory (lib9.sh). Not run by itself.

add='pkg_add -I -x'

repository() { echo "$SERVICE/vt-009/$1/$R/$A/"; }

# the installed packages before the first invocation of a row
list_before() { pkg_info -q | sort >"$O/installed-before.txt"; }

# what a test package or an attempt leaves behind
present() {
	ls -d /var/db/pkg/kulea* /var/db/pkg/partial-* /var/db/pkg/.libs* \
	    /etc/rc.d/kulea_* /etc/kulea /usr/local/libexec/kulea /usr/local/share/kulea 2>/dev/null
	grep -E '^_kuleatest:' /etc/passwd /etc/group
}

# recorded STEM...: the lines of the installed packing list that record where
# the package came from and who signed it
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

# with_missing NAME 'COMMAND': net_inv; when the command fails because the
# local copy lacks a package file of the release, the host adds it (actions
# "missing-*") and the command is run again, under a further number
with_missing() {
	_n=$1
	_i=1
	until net_inv "$_n-$_i" "$2"; do
		[ "$_i" -lt 6 ] || return 1
		ask "missing-$_n-$_i" 3600
		[ "$(cat /tmp/rig-ack)" = added ] || return 1
		_i=$((_i + 1))
	done
}
