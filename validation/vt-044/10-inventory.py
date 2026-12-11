#!/usr/bin/env python3
"""VT-044, WP-1: the objects of a measurement that the reference does not hold.

usage: python3 -I validation/vt-044/10-inventory.py [--evidence NAME] [MEASUREMENT...]

Reads the reference list of VT-027 and the stored measurements of VT-027 for
state A (vt027-a1-A1-1) and state B (vt027-b1-B1-1). It counts the objects
that the reference does not hold and requires 1,348 and 1,455 (H-002-01,
WP-1); a different count ends the program with status 1. Further
measurements on the command line (those of this task) are counted as well,
without a required count.

The evidence (E-1) gives, for each measurement, the count of these objects by
directory and type. It names no checksum.
"""

import collections
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "validation/vt-027")
import records  # noqa: E402  (VT-027, unchanged)

EVIDENCE = "validation/vt-044/evidence"
MEASUREMENTS = os.path.join(records.WORK, "measurements")
REFERENCE = os.path.join(records.WORK, "reference", "vt027-a.txt")
REQUIRED = (("vt027-a1-A1-1", "A", 1348), ("vt027-b1-B1-1", "B", 1455))


def objects(path):
    """The records of a measurement: lines of objects only (no notes, no
    carried files, no values)."""
    found = {}
    with open(path, encoding="ascii") as f:
        for number, line in enumerate(f, 1):
            if line.startswith(("# ", "x ", "v ")):
                continue
            try:
                fields = records.parse_line(line)
            except ValueError as error:
                records.fail(f"{path}, line {number}: {error}")
            if fields[1] in found:
                records.fail(f"{path}, line {number}: path occurs twice")
            found[fields[1]] = fields
    return found


def outside(reference, measurement):
    return {p: f for p, f in measurement.items() if p not in reference}


def by_directory(found):
    table = collections.defaultdict(collections.Counter)
    for path, fields in found.items():
        if path == "/":
            table["(the root directory itself)"][fields[0]] += 1
            continue
        directory = records.decode(path).rsplit(b"/", 1)[0] or b"/"
        table[records.encode(directory)][fields[0]] += 1
    return table


def main():
    args = sys.argv[1:]
    evidence = None
    if args[:1] == ["--evidence"]:
        if len(args) < 2:
            records.fail("--evidence needs a name")
        evidence, args = args[1], args[2:]
    records.check_place()
    reference = records.read_records(REFERENCE)
    lines = ["Objects that the reference does not hold (VT-044, WP-1, E-1)", "",
             f"Reference: {len(reference)} paths (reference/vt027-a.txt of VT-027)", ""]
    failed = False
    todo = [(os.path.join(MEASUREMENTS, name + ".txt"), state, count)
            for name, state, count in REQUIRED]
    todo += [(path, "-", None) for path in args]
    tables = []
    for path, state, required in todo:
        found = outside(reference, objects(path))
        name = os.path.basename(path)[:-4]
        if required is None:
            verdict = "no required count"
        elif len(found) == required:
            verdict = f"required {required}: agrees"
        else:
            verdict = f"required {required}: DIFFERS"
            failed = True
        lines.append(f"{name}\tstate {state}\t{len(found)} objects\t{verdict}")
        tables.append((name, found))
    for name, found in tables:
        lines += ["", f"{name}: objects by directory and type (f d l c b p s)",
                  "directory\tf\td\tl\tc\tb\tp\ts\ttotal"]
        table = by_directory(found)
        for directory in sorted(table, key=lambda d: (not d.startswith("("), d.encode())):
            counts = table[directory]
            lines.append(directory + "\t" + "\t".join(str(counts[t]) for t in "fdlcbps")
                         + f"\t{sum(counts.values())}")
    lines += ["", "Result: " + ("a count DIFFERS; stop (H-002-01, WP-1)" if failed
                                else "the counts agree with the record of VT-027")]
    print("\n".join(lines))
    if evidence:
        records.write_text(f"{EVIDENCE}/{evidence}.txt", lines)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
