# VT-007, second part: functions of the jobs job-xrun.sh and job-xstate.sh,
# read after lib7.sh. Not run by itself. TOOL is syspatch, pkg_add,
# pkg_delete, or fw_update.

FWURL=http://10.0.2.100/firmware/8.0

# What the tools read back, without a command that writes anything.
readback() {
	{
		echo "--- directories under /var/syspatch"
		for d in /var/syspatch/*; do
			[ -d "$d" ] && echo "${d##*/}: $(ls "$d" | tr '\n' ' ')"
		done
		echo "--- syspatch -l"
		syspatch -l 2>&1
		echo "status $?"
	} >"$O/$1-patches.txt"
	{
		echo "--- installed packages"
		pkg_info -q 2>&1 | sort
		echo "--- package entries whose name begins with partial-"
		ls /var/db/pkg | grep '^partial-' || echo "none"
		echo "--- entries of the package database that hold firmware"
		ls -d /var/db/pkg/*firmware* 2>/dev/null || echo "none"
		echo "--- files of /etc/firmware of vmm"
		ls /etc/firmware/vmm* 2>/dev/null || echo "none"
	} >"$O/$1-packages.txt"
	{
		echo "--- kernel"
		ls /bsd /bsd.booted 2>&1
		sha256 -C /var/db/kernel.SHA256 /bsd 2>&1
		echo "--- end of relink.log"
		tail -5 /usr/share/relink/kernel/GENERIC.MP/relink.log 2>&1 | grep -v '[0-9][0-9]:[0-9][0-9]:[0-9][0-9]'
	} >"$O/$1-kernel.txt"
	cat "$O/$1-patches.txt"
	grep -c . "$O/$1-packages.txt"
}

# The check commands of KOS-ARC-06, section 4.2, for the tool, as a daemon
# runs them, and for the package tools the consistency check in the mode that
# changes nothing.
checks() {
	case $TOOL in
	syspatch) inv "$1-check" 'syspatch -c' ;;
	pkg_add | pkg_delete)
		inv "$1-pkgcheck" 'pkg_check -n -I'
		inv "$1-check" 'pkg_add -u -s -I -x' ;;
	fw_update)
		inv "$1-pkgcheck" 'pkg_check -n -I'
		inv "$1-check" "fw_update -n -p $FWURL" ;;
	esac
}

# state LABEL: the read-back, then the measurement, then the checks. The
# measurement comes before the checks, so that nothing that a check writes is
# in it.
state() {
	wait_relink
	readback "$1"
	measure "$1"
	checks "$1"
}
