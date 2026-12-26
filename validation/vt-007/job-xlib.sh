# VT-007, second part: functions of the jobs job-xrun.sh and job-xstate.sh,
# read after lib7.sh. Not run by itself. TOOL is syspatch, pkg_add,
# pkg_delete, or fw_update.

FWURL=http://10.0.2.100/firmware/8.0

# mounted OPTION: for the rows with a mount (the file "param" names the mount
# points as MOUNT), set "sync" or "nosync" on each, and keep what mount(8)
# then reports.
mounted() {
	for _f in $MOUNT; do
		mount -u -o "$1" "$_f" || echo "mount -u -o $1 $_f: status $?"
	done
	mount >"$O/mount-$1.txt"
}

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
# The lines of +REQUIRED_BY and +REQUIRING stand in an order that differs from
# run to run. Their checksum with the lines sorted tells whether only the order
# differs.
sorted_lists() {
	case $TOOL in
	pkg_add | pkg_delete) ;;
	*) return 0 ;;
	esac
	for f in /var/db/pkg/*/+REQUIRED_BY /var/db/pkg/*/+REQUIRING; do
		[ -f "$f" ] && echo "$f $(sort "$f" | sha256 -q)"
	done >"$O/$1-sorted.txt"
}

state() {
	wait_relink
	readback "$1"
	measure "$1"
	sorted_lists "$1"
	checks "$1"
}
