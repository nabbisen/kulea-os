#!/bin/sh
# VT-032: check of the files under validation/ before a commit
# (RFC 001, section 5.1, rules 4 and 5).
#
# Fails when a file names the host, its processor, or the account that
# carried out the work, when a file holds a clock rate (a number followed by
# MHz or GHz: a guest measures the rate of the processor of the host), or
# when a file is large or is an artifact that stays in the work area. A file
# that has to name a rate that is not the host's says it in other words.
# The values that are searched for are read from the host at run time and
# are not printed. Upper and lower case are not distinguished.
#
# What the check cannot do: it does not read captures of the display, which
# are examined by eye, and it knows no serial number that only an
# administrator can read.
#
# usage: sh validation/vt-032/90-check.sh

set -eu

values=$(mktemp)
trap 'rm -f "$values"' EXIT

# Host name, account name, home directory, identity used for commits,
# processor name, machine identifier, and the hardware and network addresses
# of the interfaces of the host.
{
	uname -n
	hostname -f 2>/dev/null || true
	id -un
	printf '%s\n' "$HOME"
	git config user.name 2>/dev/null || true
	git config user.email 2>/dev/null || true
	sed -n 's/^model name[[:space:]]*: //p' /proc/cpuinfo 2>/dev/null | sort -u || true
	cat /etc/machine-id 2>/dev/null || true
	cat /sys/class/dmi/id/product_serial /sys/class/dmi/id/board_serial \
	    /sys/class/dmi/id/product_uuid 2>/dev/null || true
	cat /sys/class/net/*/address 2>/dev/null | grep -v '^00:00:00:00:00:00$' || true
	ip -o addr show 2>/dev/null |
	    awk '$2 != "lo" { sub("/.*", "", $4); print $4 }' || true
} | sed 's/[[:space:]]*$//' | sort -u | grep -v '^$' > "$values"

found=0
skipped=0
while IFS= read -r value; do
	if [ ${#value} -lt 3 ]; then
		skipped=$((skipped + 1))
		continue
	fi
	status=0
	hits=$(grep -rIilF -- "$value" validation) || status=$?
	if [ "$status" -gt 1 ]; then
		echo "error: a file under validation/ could not be read"
		exit 2
	fi
	if [ -n "$hits" ]; then
		echo "a value of the host occurs in:"
		printf '%s\n' "$hits" | sed 's/^/  /'
		found=1
	fi
done < "$values"

# Clock rates.
status=0
hits=$(grep -rIilE -- '[0-9]+([.,][0-9]+)?[[:space:]]*[MG]Hz' validation) || status=$?
if [ "$status" -gt 1 ]; then
	echo "error: a file under validation/ could not be read"
	exit 2
fi
if [ -n "$hits" ]; then
	echo "a clock rate occurs in:"
	printf '%s\n' "$hits" | sed 's/^/  /'
	found=1
fi

# Evidence of the addition H-003-01 (vmd(8) in a guest): no name of a
# virtualization extension, of a paging mode, or of the mode that vmm(4)
# reports, and no line of the kernel messages that lists the features of a
# processor, and no fingerprint of a key (RFC 003, section 7, item 6, and
# RFC 002, section 7; H-003-01, WP-7). The procedure that
# copies the evidence out of the work area replaces such a line by a marker.
# The text of the record and of the procedure files may name the
# alternatives side by side; only the evidence files vmd-*.txt are searched.
status=0
hits=$(grep -rIilE --include='vmd-*' -e '(^|[^[:alpha:]])(vmx|svm|ept|npt|rvi|vt-x|amd-v)([^[:alpha:]]|$)|nested paging|extended page|rapid virtuali[sz]ation|hardware-assisted|^[[:space:]|]*cpu[0-9]+[[:space:]]*:|vmm0 at|SHA256:[A-Za-z0-9+/]{20,}' \
    -- validation/vt-032/evidence) || status=$?
if [ "$status" -gt 1 ]; then
	echo "error: a file under validation/ could not be read"
	exit 2
fi
if [ -n "$hits" ]; then
	echo "a name of a virtualization feature, or a line of processor features, occurs in:"
	printf '%s\n' "$hits" | sed 's/^/  /'
	found=1
fi

# Large files and artifacts.
large=$(find validation -type f -size +1024k)
foreign=$(find validation \( -name '*.img' -o -name '*.iso' -o -name '*.tgz' \
    -o -name '*.tar.gz' -o -name '*.qcow2' -o -name '*.fd' -o -name '*.pub' \
    -o -name '*.pyc' -o -name '__pycache__' -o -name '*.sock' -o -name '*.new' \))
if [ -n "$large$foreign" ]; then
	echo "files that do not belong in the repository:"
	printf '%s\n' $large $foreign | sed 's/^/  /'
	found=1
fi

[ "$found" -eq 0 ] || exit 1
echo "check passed: $(find validation -type f | wc -l) files," \
    "$(wc -l < "$values" | tr -d ' ') values of the host searched," \
    "$skipped too short to search," \
    "$(find validation -type f -name '*.png' | wc -l) captures to examine by eye"
