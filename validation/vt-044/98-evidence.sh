#!/bin/sh
# VT-044: writes the evidence files of the record from the runs.
#
# usage: sh validation/vt-044/98-evidence.sh
#
# The runs have been made (record, section 5): vt044-a1 and vt044-a2 (state
# A), vt044-b1 (state B), vt044-d2 (state A with the additions of WP-8). Their
# measurements and answers are in the work area, accepted by 55-extract.py of
# VT-027 and 55-answers.py of this task. This script runs only programs of the
# host. It does not stop at a judgment that fails: the failures are evidence,
# and the script ends with the number of judgments that failed.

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

# E-1: objects outside the sets (WP-1); the counts of VT-027 must hold.
py $H/10-inventory.py --evidence inventory $M/vt044-a1-A3-1.txt $M/vt044-a2-A4-1.txt \
    $M/vt044-b1-B3-1.txt >/dev/null || { echo "error: 10-inventory.py failed; the evidence is not written" >&2; exit 1; }

# E-3, E-4: the judgment of each state, and of the other start of each state.
note py $H/70-judge.py --evidence judgment-A4 A4 "$REF" $M/vt044-a2-A4-1.txt \
    --other $M/vt044-a1-A3-1.txt --makedev $M/vt044-a2-A4-dev.txt \
    --answers $M/vt044-a2-A4-answers.txt --answers-measurement $M/vt044-a2-A4-1.txt
note py $H/70-judge.py --evidence judgment-A3 A3 "$REF" $M/vt044-a1-A3-1.txt \
    --other $M/vt044-a2-A4-1.txt --makedev $M/vt044-a2-A4-dev.txt \
    --answers $M/vt044-a2-A4-answers.txt --answers-measurement $M/vt044-a2-A4-1.txt
note py $H/70-judge.py --evidence judgment-B3 B3 "$REF" $M/vt044-b1-B3-1.txt \
    --other $M/vt027-b2-B2-1.txt --patches $PATCHES --makedev $M/vt044-b1-B3-dev.txt \
    --answers $M/vt044-b1-B3-answers.txt --answers-measurement $M/vt044-b1-B3-1.txt
note py $H/70-judge.py --evidence judgment-B2 B2 "$REF" $M/vt027-b2-B2-1.txt \
    --other $M/vt044-b1-B3-1.txt --patches $PATCHES --makedev $M/vt044-b1-B3-dev.txt \
    --answers $M/vt044-b1-B3-answers.txt --answers-measurement $M/vt044-b1-B3-1.txt

# E-2: the list of areas with the objects that each covers.
py $H/20-areas.py --evidence areas A4 A3 B3 B2 >/dev/null

# E-3, WP-3: the attributes that the mtree(8) specifications of the release
# state for objects outside the sets.
note py $H/30-mtree.py --evidence mtree A4 A3 B3 B2

# E-5: runs and measurements.
py $H/95-runs.py --evidence runs >/dev/null

# E-6: two starts of each state (WP-7).
note py $H/75-starts.py --evidence starts-A A A3 $M/vt044-a1-A3-1.txt A4 $M/vt044-a2-A4-1.txt
note py $H/75-starts.py --evidence starts-B B B3 $M/vt044-b1-B3-1.txt B2 $M/vt027-b2-B2-1.txt

# E-7: the demonstration that the procedure fails (WP-8).
note py $H/80-demonstrate.py --evidence demonstration

echo "judgments and comparisons that failed: $failed"
