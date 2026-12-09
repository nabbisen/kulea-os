#!/usr/bin/env python3
"""VT-027, WP-7: the procedure must report the three changes of run D.

usage: python3 -I validation/vt-027/85-detect.py REFERENCE MEASUREMENT OTHER

REFERENCE    reference list
MEASUREMENT  accepted measurement of run D
OTHER        measurement of another start of state A (for the relinked files)

Two comparisons of 70-compare.py on the same measurement:

  1. with the deviation list of the project (empty): the three changes must
     be reported "not explained" and the exit status must be a failure
  2. with a deviation list that registers the first change, with the values
     that the measurement shows for it: that change must be a "deviation",
     the other two "not explained", and the exit status a failure again

The deviation list of the second comparison is written to the work area and
its text is in the evidence. Writes evidence/detection.txt.
"""

import os
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import records  # noqa: E402

COMPARE = records.HERE + "/70-compare.py"
EXPECT = {                     # path: attributes that must be reported
    "/etc/shells": ["size", "sha256"],
    "/etc/fbtab": ["mode"],
    "/usr/share/misc/birthtoken": ["absent"],
}


def compare(reference, measurement, other, deviations):
    command = [sys.executable, "-I", COMPARE, "D", reference, measurement,
               "--other", other, "--deviations", deviations]
    result = subprocess.run(command, capture_output=True, text=True)
    return result.returncode, result.stdout.split("\n")


def rows(lines):
    """The classified differences: class, path, difference."""
    found = {}
    started = False
    for line in lines:
        if line.startswith("class\tpath"):
            started = True
            continue
        if started and line == "":
            break
        if started:
            parts = line.split("\t")
            found[parts[1]] = (parts[0], parts[2])
    return found


def main():
    if len(sys.argv) != 4:
        records.fail("usage: 85-detect.py REFERENCE MEASUREMENT OTHER")
    records.check_place()
    reference, measurement, other = sys.argv[1:4]
    out = ["Detection of three deliberate changes (VT-027, WP-7)", "",
           "Run D: state A, started with writes that do not reach the disk image, and in it",
           "  content of /etc/shells: one line appended",
           "  mode of /etc/fbtab: 0666",
           "  /usr/share/misc/birthtoken removed",
           "No rule names these files. One measurement was made after the changes.",
           f"Reference list: {records.sha256_file(reference)}",
           f"Measurement: {open(measurement[:-4] + '.info').read().split('sha256', 1)[1].split()[0]} (SHA-256 of its lines)",
           ""]
    ok = True

    status, lines = compare(reference, measurement, other, records.HERE + "/deviations.txt")
    found = rows(lines)
    out += ["Comparison 1: with the deviation list of the project (empty)",
            f"  exit status {status}"]
    not_explained = {p: v for p, v in found.items() if v[0] == "not explained"}
    for path, attributes in EXPECT.items():
        entry = found.get(path)
        reported = entry is not None and entry[0] == "not explained"
        out.append(f"  {path}: " + (f"not explained ({entry[1]})" if reported else f"NOT REPORTED ({entry})"))
        ok = ok and reported
    other_unexplained = sorted(set(not_explained) - set(EXPECT))
    out.append(f"  other differences that are not explained: {len(other_unexplained)}")
    ok = ok and status == 1 and not other_unexplained

    # The deviation list of the second comparison: the first change, with the
    # values of the measurement.
    mine = None
    with open(measurement, encoding="ascii") as f:
        for line in f:
            fields = line.rstrip("\n").split(" ")
            if len(fields) >= 9 and fields[1] == "/etc/shells":
                mine = fields
    if mine is None:
        records.fail("the measurement has no /etc/shells")
    text = ["# deviation list of the detection test, VT-027, WP-7",
            "/etc/shells\tsize=%s,sha256=%s\tline appended by run D to test the detection\tWP-7 of H-001-03"
            % (mine[5], mine[6])]
    deviations = records.WORK + "/compare/D-deviations.txt"
    with open(deviations, "w", encoding="utf-8") as f:
        f.write("\n".join(text) + "\n")
    status2, lines2 = compare(reference, measurement, other, deviations)
    found2 = rows(lines2)
    out += ["", "Comparison 2: with a deviation list that registers the change of /etc/shells",
            "  deviation list used:"] + ["    " + t for t in text] + [f"  exit status {status2}"]
    expected = {"/etc/shells": "deviation", "/etc/fbtab": "not explained",
                "/usr/share/misc/birthtoken": "not explained"}
    for path, klass in expected.items():
        entry = found2.get(path)
        good = entry is not None and entry[0] == klass
        out.append(f"  {path}: " + (entry[0] if entry else "NOT REPORTED")
                   + ("" if good else f" (expected {klass})"))
        ok = ok and good
    other2 = sorted(p for p, v in found2.items() if v[0] == "not explained" and p not in expected)
    out.append(f"  other differences that are not explained: {len(other2)}")
    ok = ok and status2 == 1 and not other2

    out += ["", "Result: " + ("the procedure reports all three changes and fails; "
            "a registered change is reported as a deviation and the other two still fail"
            if ok else "THE DETECTION DID NOT BEHAVE AS REQUIRED")]
    records.write_text(records.EVID + "/detection.txt", out)
    print("\n".join(out))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
