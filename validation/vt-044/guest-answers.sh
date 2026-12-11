#!/bin/sh
# VT-044, design rule 7: answers about the secrets of the guest, computed in
# the guest with tools of the base system, and the removal of the directory
# of WP-4.
#
# Runs in the guest as root, after guest-makedev.sh and its measurement
# (50-session.py). No content of a private key, a seed, or a password file
# leaves the guest (H-002-01, section 5, design rule 7). What it reports:
#
#   - for each host key of sshd: the type and the number of bits that
#     ssh-keygen -l reads from the private key, the SHA-256 of the public key
#     that ssh-keygen -y derives from the private key, and the SHA-256 of the
#     file of the public key. The host compares the two, and the second with
#     the measurement: the file of the public key is then the one that belongs
#     to the private key.
#   - for the keys of isakmpd and iked: the same with openssl(1), which
#     derives the public key in the form that /etc/rc writes, and the type
#     and size (bits of the RSA key, curve of the EC key).
#   - for /etc/soii.key: the number of lines, and the number of characters
#     that are lowercase hexadecimal digits.
#   - the label identifier (DUID) of the root disk sd0, which is not secret:
#     /etc/fstab names the partitions by it, so the host can derive the
#     file.
#   - the ACPI tables that the kernel names at its start: the signatures of
#     the line "acpi0: tables ..." of the message buffer (sys/dev/acpi/
#     acpi.c:1246-1249), joined by commas, and the number of such lines.
#     Only that line leaves the guest; the rest of the message buffer
#     describes the machine and is not read out.
#   - for each table that acpidump wrote to /var/db/acpi/SIGNATURE.N: its
#     first 8 bytes in hexadecimal, the signature and the length that its
#     header states (usr.sbin/acpidump/acpidump.c:70-80, 361-382). The
#     tables are those of the firmware of the virtual machine.
#
# Public keys are not secret; their checksums stay in the work area (the
# measurement). The answers are a value each; the host judges them. Nothing
# is changed in the guest except the removal of /tmp/vt044-dev and its list,
# and a temporary file of the answers, which is removed.
#
# Output on the first serial port, between "=== vt044 answers begin" and
# "=== vt044 answers end", followed by "lines N" and "sha256 HEX" of the
# lines between, as measure.pl of VT-027 does.

out=/dev/cua00
answers=/tmp/vt044-answers.$$

answer() {
	echo "a $1 ${2:--}" >>"$answers"
}

{
	echo "=== guest-answers begin"
	status=0
	umask 077
	: >"$answers" || status=1

	for key in /etc/ssh/ssh_host_*_key; do
		name=${key#/etc/ssh/ssh_host_}
		name=${name%_key}
		info=$(ssh-keygen -l -f "$key" 2>/dev/null)
		# "BITS SHA256:FINGERPRINT COMMENT (TYPE)"; nothing when it fails
		answer "ssh.$name.bits" "${info%% *}"
		answer "ssh.$name.type" "${info##* }"
		answer "ssh.$name.derived-public-sha256" \
		    "$(ssh-keygen -y -f "$key" 2>/dev/null | sha256 -q)"
		answer "ssh.$name.public-file-sha256" "$(sha256 -q "$key.pub")"
	done

	key=/etc/isakmpd/private/local.key
	answer isakmpd.bits "$(openssl rsa -in "$key" -noout -text 2>/dev/null |
	    sed -n '1s/.*(\([0-9]*\) bit.*/\1/p')"
	answer isakmpd.derived-public-sha256 \
	    "$(openssl rsa -in "$key" -pubout 2>/dev/null | sha256 -q)"
	answer isakmpd.public-file-sha256 "$(sha256 -q /etc/isakmpd/local.pub)"

	key=/etc/iked/private/local.key
	answer iked.curve "$(openssl ec -in "$key" -noout -text 2>/dev/null |
	    sed -n 's/^ASN1 OID: *//p')"
	answer iked.derived-public-sha256 \
	    "$(openssl ec -in "$key" -pubout 2>/dev/null | sha256 -q)"
	answer iked.public-file-sha256 "$(sha256 -q /etc/iked/local.pub)"

	# The label of the root disk: /etc/fstab names its partitions by it.
	answer disk.sd0.duid "$(disklabel sd0 2>/dev/null | sed -n 's/^duid: //p')"

	# The ACPI tables: the kernel's line, and the header of each file.
	answer acpi.kernel-table-lines \
	    "$(dmesg | grep -c '^acpi0: tables ')"
	answer acpi.kernel-tables \
	    "$(dmesg | sed -n 's/^acpi0: tables //p' | tail -n 1 | tr ' ' ',')"
	for table in /var/db/acpi/*.*; do
		name=${table##*/}
		case $name in
		[A-Z0-9][A-Z0-9][A-Z0-9][A-Z0-9].[0-9]*) ;;
		*) continue ;;
		esac
		answer "acpi.header.$name" \
		    "$(od -An -tx1 -N8 "$table" | tr -d ' \n')"
	done

	answer soii.lines "$(wc -l </etc/soii.key | tr -d ' ')"
	answer soii.hex-digits "$(tr -cd '0-9a-f' </etc/soii.key | wc -c | tr -d ' ')"

	rm -rf /tmp/vt044-dev /tmp/vt044-dev.list
	if [ -e /tmp/vt044-dev ] || [ -e /tmp/vt044-dev.list ]; then
		answer makedev-directory removed-no
		status=1
	else
		answer makedev-directory removed
	fi

	echo "=== vt044 answers begin"
	cat "$answers"
	echo "=== vt044 answers end"
	echo "lines $(wc -l <"$answers" | tr -d ' ')"
	echo "sha256 $(sha256 -q "$answers")"
	rm -f "$answers"
	echo "=== guest-answers end $status"
} >"$out" 2>&1
