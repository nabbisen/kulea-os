#!/bin/sh
# VT-007, row K-6: pkg_add -n of a package that is not installed, started by
# tester. The paths that the run writes are taken from ktrace(1), because a
# file that is removed again does not appear between two measurements.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
wait_relink
echo "=== row K-6"
pkg_info -q | grep -c '^vnstat-' | tee "$O/k6-state.txt"
measure k6-a
net_inv k6-n 'su -fl -s /bin/sh tester -c "pkg_add -n -I -x vnstat"'
measure k6-b
inv k6-trace 'ktrace -i -f /mnt/k6.ktr su -fl -s /bin/sh tester -c "pkg_add -n -I -x vnstat"'
# the paths of the calls that write: open for writing or creating, mkdir,
# rename, unlink, link, chmod, chown, utime
kdump -f /mnt/k6.ktr | awk '
	$3 == "CALL" {
		w = 0
		call = $4
		if (call ~ /^(open|openat)\(/ && $0 ~ /O_WRONLY|O_RDWR|O_CREAT/) w = 1
		if (call ~ /^(mkdir|mkdirat|rename|renameat|unlink|unlinkat|link|linkat|symlink|symlinkat|chmod|fchmodat|chown|fchownat|utimes|utimensat|rmdir|mkfifo|mknod)\(/) w = 1
		sub(/\(.*/, "", call)
		next
	}
	$3 == "NAMI" && w {
		p = $0
		sub(/^.*NAMI  /, "", p)
		print call "\t" p
	}
' | sort | uniq -c >"$O/k6-writes.txt"
head -60 "$O/k6-writes.txt"
pkg_info -q | grep -c '^vnstat-' | tee -a "$O/k6-state.txt"
end_run 0
