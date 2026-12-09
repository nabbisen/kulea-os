#!/bin/sh
# VT-027, WP-8: writes the evidence files of the record from the runs.
#
# usage: sh validation/vt-027/98-evidence.sh
#
# The runs have been made (see the record, section 5): vt027-a (installation of
# state A), vt027-a1, vt027-a2, vt027-patch (state B is the guest vt027-b),
# vt027-b1, vt027-b2, vt027-d. The measurements of 55-extract.py are in the
# work area. This script runs the host-side programs that make the evidence.
# It stops at the first program that fails, except for the comparison of run D,
# which must fail (85-detect.py checks that it fails in the right way).

set -eu
umask 022
W=${KULEA_WORK:-.git-exclude/work/phase1}
H=validation/vt-027
M=$W/measurements
REF=$W/reference/vt027-a.txt
[ -f "$REF" ] || { echo "error: no reference list; run 20-reference.py first" >&2; exit 1; }
py() { python3 -I "$@"; }

py $H/65-patch-evidence.py vt027-patch
py $H/66-patchfiles-evidence.py vt027-b1
py $H/95-measurements.py

# State A and state B against the reference. The other start serves for the
# check of the relinked files. Failure of a comparison stops the script.
py $H/70-compare.py --evidence differences-A A "$REF" $M/vt027-a1-A1-1.txt \
    --other $M/vt027-a2-A2-1.txt > /dev/null
py $H/70-compare.py --evidence differences-B B "$REF" $M/vt027-b1-B1-1.txt \
    --other $M/vt027-b2-B2-1.txt --patches $M/vt027-b1-P-*.txt > /dev/null

# Repeatability.
py $H/90-repeat.py --evidence repeat-A-session session A "$REF" $M/vt027-a1-A1-1.txt $M/vt027-a1-A1-2.txt > /dev/null
py $H/90-repeat.py --evidence repeat-A-start start A "$REF" $M/vt027-a1-A1-1.txt $M/vt027-a2-A2-1.txt > /dev/null
py $H/90-repeat.py --evidence repeat-B-session session B "$REF" $M/vt027-b1-B1-1.txt $M/vt027-b1-B1-2.txt > /dev/null
py $H/90-repeat.py --evidence repeat-B-start start B "$REF" $M/vt027-b1-B1-1.txt $M/vt027-b2-B2-1.txt > /dev/null

# Detection (run D). The comparison of D fails, as it must; its full list is
# kept as evidence, and 85-detect.py checks how it fails.
if py $H/70-compare.py --evidence differences-D D "$REF" $M/vt027-d-D-1.txt \
    --other $M/vt027-a2-A2-1.txt > /dev/null; then
	echo "error: the comparison of run D did not fail" >&2
	exit 1
fi
py $H/85-detect.py "$REF" $M/vt027-d-D-1.txt $M/vt027-a2-A2-1.txt > /dev/null
# A deviation entry that matches no difference must fail the procedure. The
# entry is the one of the detection test; state A does not have that change.
U=$W/compare/unused-deviations.txt
printf '/etc/shells\tsize=276,sha256=33a952ea5af0e3d76fa2503739d458de189815587a3e7a55d88b59d445a276c8\tentry that matches no difference\tnegative test of WP-4\n' > "$U"
if py $H/70-compare.py --deviations "$U" A "$REF" $M/vt027-a1-A1-1.txt \
    --other $M/vt027-a2-A2-1.txt > $W/compare/unused-deviations.out; then
	echo "error: an unused deviation entry did not fail the comparison" >&2
	exit 1
fi
{
	echo "# VT-027, WP-4: a deviation entry that matches no difference"
	echo "# Comparison of A1-1 (state A) with a deviation list of one entry:"
	sed 's/^/#   /' "$U"
	echo "# exit status: 1"
	grep -A 3 '^Entries of the deviation list that match no difference' $W/compare/unused-deviations.out
} > $H/evidence/unused-deviation.txt
# A file that an installed patch holds must not pass when it has the content
# of the sets (review of H-001-03, R-2). A copy of B1-1 in the work area gets
# the record of the reference for one patched library that is not relinked.
P=/usr/lib/libssl.so.60.2
X=$W/compare/B1-1-unpatched.txt
awk -v p="$P" '
	NR == FNR { if ($2 == p) { ref = $1; for (i = 2; i <= 9; i++) ref = ref " " $i }; next }
	$2 == p && $1 ~ /^[fldcbps]$/ { if (ref == "") exit 3; print ref; n++; next }
	{ print }
	END { if (n != 1) exit 3 }' "$REF" $M/vt027-b1-B1-1.txt > "$X" || {
	echo "error: the copy of B1-1 could not be changed" >&2; exit 1; }
if py $H/70-compare.py B "$REF" "$X" --other $M/vt027-b2-B2-1.txt \
    --patches $M/vt027-b1-P-*.txt > $W/compare/unpatched.out; then
	echo "error: a patched file with the content of the sets passed" >&2
	exit 1
fi
{
	echo "# VT-027, WP-4: a file that an installed patch holds, with the content of the sets"
	echo "# Comparison of a copy of B1-1 (state B) in which the record of $P"
	echo "# is replaced by the record of the reference. exit status: 1"
	grep -E '^(Differences|  (mechanism|deviation|not explained)):' $W/compare/unpatched.out
	grep -P '^not explained\t' $W/compare/unpatched.out
	grep '^Result:' $W/compare/unpatched.out
} > $H/evidence/unpatched.txt
echo "evidence written to $H/evidence"
