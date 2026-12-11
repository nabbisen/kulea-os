#!/bin/sh
# VT-044: writes the evidence files of the record from the runs.
#
# usage: sh validation/vt-044/98-evidence.sh
#
# The runs have been made (record, section 5): vt044-a1, vt044-a2 and
# vt044-a4 (state A), vt044-b1 and vt044-b2 (state B), vt044-d2 (state A with
# the additions of WP-8). Their measurements and answers are in the work
# area, accepted by 55-extract.py of VT-027 and 55-answers.py of this task.
# This script runs only programs of the host. It does not stop at a check
# that fails; it ends with the number of checks that failed, and with status
# 1 when that number is not 0.
#
# Answers: the measurements of state A are judged with the answers of the
# session vt044-a4 (A5), those of state B with the answers of vt044-b2 (B4)
# and the deviation list of state B (review of H-002-01, sections 3 and 4.1).

set -u
umask 022
W=${KULEA_WORK:-.git-exclude/work/phase1}
H=validation/vt-044
M=$W/measurements
REF=$W/reference/vt027-a.txt
PATCHES=$(ls $M/vt027-b1-P-*.txt | sort)
[ -f "$REF" ] || { echo "error: no reference list of VT-027" >&2; exit 1; }
mkdir -p $H/evidence
py() { python3 -I "$@"; }
failed=0
note() { "$@" >/dev/null || { failed=$((failed + 1)); echo "failed: $2 --evidence $4" >&2; }; }
ANSWERS_A="--answers $M/vt044-a4-A5-answers.txt --answers-measurement $M/vt044-a4-A5-1.txt"
ANSWERS_B="--answers $M/vt044-b2-B4-answers.txt --answers-measurement $M/vt044-b2-B4-1.txt"
STATE_B="--deviations $H/deviations-state-B.txt --patches $PATCHES"

# E-1: objects outside the sets (WP-1); the counts of VT-027 must hold.
py $H/10-inventory.py --evidence inventory $M/vt044-a1-A3-1.txt $M/vt044-a2-A4-1.txt \
    $M/vt044-a4-A5-1.txt $M/vt044-b1-B3-1.txt $M/vt044-b2-B4-1.txt >/dev/null ||
    { echo "error: 10-inventory.py failed; the evidence is not written" >&2; exit 1; }

# E-3, E-4: the judgment of each measurement of a system.
note py $H/70-judge.py --evidence judgment-A4 A4 "$REF" $M/vt044-a2-A4-1.txt \
    --other $M/vt044-a1-A3-1.txt --makedev $M/vt044-a2-A4-dev.txt $ANSWERS_A
note py $H/70-judge.py --evidence judgment-A3 A3 "$REF" $M/vt044-a1-A3-1.txt \
    --other $M/vt044-a2-A4-1.txt --makedev $M/vt044-a2-A4-dev.txt $ANSWERS_A
note py $H/70-judge.py --evidence judgment-A5 A5 "$REF" $M/vt044-a4-A5-1.txt \
    --other $M/vt044-a2-A4-1.txt --makedev $M/vt044-a4-A5-dev.txt $ANSWERS_A
note py $H/70-judge.py --evidence judgment-B3 B3 "$REF" $M/vt044-b1-B3-1.txt \
    --other $M/vt044-b2-B4-1.txt --makedev $M/vt044-b1-B3-dev.txt $ANSWERS_B $STATE_B
note py $H/70-judge.py --evidence judgment-B4 B4 "$REF" $M/vt044-b2-B4-1.txt \
    --other $M/vt044-b1-B3-1.txt --makedev $M/vt044-b2-B4-dev.txt $ANSWERS_B $STATE_B

# B2-1 of VT-027 (record, O-30 and section 8, item 9): its session had another
# guest definition and gave no answers, so no answer binds its ACPI tables.
# Its judgment must fail with exactly its numbered tables "not explained" for
# that reason, and with nothing else; then the comparison of its start with
# B3-1 must differ in exactly these results.
py $H/70-judge.py --evidence judgment-B2 B2 "$REF" $M/vt027-b2-B2-1.txt \
    --other $M/vt044-b1-B3-1.txt --makedev $M/vt044-b1-B3-dev.txt $ANSWERS_B $STATE_B >/dev/null
b2=$?
awk -F'\t' -v status=$b2 '
	$1 ~ /^\/var\/db\/acpi\/[A-Z0-9][A-Z0-9][A-Z0-9][A-Z0-9]\.[0-9]+$/ { tables++ }
	$3 == "not explained" {
		if ($1 !~ /^\/var\/db\/acpi\/[A-Z0-9][A-Z0-9][A-Z0-9][A-Z0-9]\.[0-9]+$/ ||
		    $5 !~ /is not the same object as in the session of the answers$/) other++
		else acpi++
	}
	END { exit !(status == 1 && tables > 0 && acpi == tables && other == 0) }' \
    $W/vt044-judge/B2-results.txt ||
    { failed=$((failed + 1)); echo "failed: the judgment of B2-1 is not the expected one" >&2; }

# E-2: the list of areas with the objects that each covers.
py $H/20-areas.py --evidence areas A4 A3 A5 B3 B4 B2 >/dev/null

# E-3, WP-3: the attributes that the mtree(8) specifications of the release
# state for objects outside the sets.
note py $H/30-mtree.py --evidence mtree A4 A3 A5 B3 B4 B2

# E-5: runs and measurements.
py $H/95-runs.py --evidence runs >/dev/null

# E-6: two starts of each state (WP-7).
note py $H/75-starts.py --evidence starts-A A A3 $M/vt044-a1-A3-1.txt A4 $M/vt044-a2-A4-1.txt
note py $H/75-starts.py --evidence starts-A-2 A A4 $M/vt044-a2-A4-1.txt A5 $M/vt044-a4-A5-1.txt
note py $H/75-starts.py --evidence starts-B B B3 $M/vt044-b1-B3-1.txt B4 $M/vt044-b2-B4-1.txt
# The start of VT-027 beside it (review, section 3): the same objects and
# attributes; another result for exactly the numbered ACPI tables of B2-1.
py $H/75-starts.py --evidence starts-B-vt027 B B3 $M/vt044-b1-B3-1.txt B2 $M/vt027-b2-B2-1.txt \
    >/dev/null
f=$H/evidence/starts-B-vt027.txt
n=$(awk -F'\t' '$1 ~ /^\/var\/db\/acpi\/[A-Z0-9][A-Z0-9][A-Z0-9][A-Z0-9]\.[0-9]+$/' \
    $W/vt044-judge/B2-results.txt | wc -l | tr -d ' ')
if ! { grep -qx "1. Objects of one start only: 0" $f &&
    grep -qx "2. Objects with another result or rule: $n" $f &&
    grep -qx "3. Objects with another type, mode, owner, or group: 0" $f &&
    [ "$(sed -n '/^2\. /,/^$/p' $f | grep -c '^  /var/db/acpi/[A-Z0-9]\{4\}\.[0-9]*	')" = "$n" ]; }; then
	failed=$((failed + 1)); echo "failed: the comparison of B3-1 and B2-1 is not the expected one" >&2
fi

# E-7: the demonstration that the procedure fails (WP-8).
note py $H/80-demonstrate.py --evidence demonstration

echo "checks that failed: $failed"
[ $failed -eq 0 ]
