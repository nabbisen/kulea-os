#!/bin/sh
# VT-013, answer to Q2 of the review (section 1.2): the tables of the guest,
# read with acpidump(8) (the copy that the system made at its start) and
# disassembled with iasl(8) of the package acpica, to choose the event of the
# wake-up device that the table of the task names. No session; no change of
# the guest except the package (in the snapshot of the run). Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run acpi-read begin"
echo "--- dmesg: acpi and wake-up lines"
dmesg | grep -E "^(acpi|acpibtn|acpiac|acpihpet|acpicpu|acpitimer)" | head -40
echo "--- the tables that the system saved at its start"
ls -l /var/db/acpi/
echo "--- pkg_add acpica"
cat /etc/installurl
pkg_add -I acpica 2>&1 | tail -15
echo "--- iasl"
mkdir /tmp/t
cp /var/db/acpi/* /tmp/t/
cd /tmp/t || finish 1
ls
for f in *; do
	[ -f "$f" ] || continue
	iasl -d "$f" >/dev/null 2>&1
done
ls
echo "--- FADT: the general-purpose event blocks and the power-management fields"
cat FACP.dsl 2>/dev/null | grep -E "GPE|PM1|SCI|Flags|Sleep|Button|Fixed" | head -40
echo "--- DSDT/SSDT: devices, events (_Exx, _Lxx), _PRW, _GPE"
cat DSDT.dsl SSDT*.dsl 2>/dev/null | grep -n -E "Device \(|Method \(_[EL][0-9A-F][0-9A-F]|_PRW|Scope \(_GPE|PNP0C0[CDE]|_HID" | head -80
echo "--- the sources, number of lines"
wc -l ./*.dsl
for f in ./*.dsl; do cp "$f" "$OUT/$(echo "${f#./}" | tr A-Z a-z)"; done
echo "=== run acpi-read end"
finish 0
