#!/bin/sh
# VT-013, answer to Q2 of the review (section 1.2), item 2: the table of the
# task compiled in the guest by iasl(8) of the package acpica of OpenBSD 8.0,
# which pkg_add(1) installs and verifies. The compiled table comes back as the
# file kulea-wake.aml. No session. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run acpi-build begin"
pkg_add -I acpica 2>&1 | tail -5
pkg_info acpica | head -3
sha256 "$DIR/kulea-wake.asl"
mkdir /tmp/b
cp "$DIR/kulea-wake.asl" /tmp/b/
cd /tmp/b || finish 1
iasl kulea-wake.asl 2>&1 | tail -20
ls -l
[ -f kulea-wake.aml ] || finish 1
echo "--- the bytes of the compiled table"
od -A d -t x1 kulea-wake.aml
echo "--- the table disassembled again"
iasl -d kulea-wake.aml >/dev/null 2>&1
grep -v "^ *\*\|^/\*" kulea-wake.dsl | head -40
cp kulea-wake.aml "$OUT/"
echo "=== run acpi-build end"
finish 0
