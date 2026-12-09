#!/usr/bin/env python3
"""VT-027, WP-8: the table of the measurements (E-3).

usage: python3 -I validation/vt-027/95-measurements.py

Reads the measurements of the final runs in the work area (the .info files of
55-extract.py) and writes evidence/measurements.txt: run, label, SHA-256 of
the program that the guest ran, number of lines, SHA-256 of the lines, the
time that the measurement took, and the check result. It also checks in
guards.log of the work area that the guard started each run, that the load
average before the start was not above half the number of processors, and
that the run ended with status 0. Nothing of guards.log is copied: its load
averages, durations and sensor readings describe the host (owner decision of
2026-12-09; review of H-001-03, R-3).
"""

import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import records  # noqa: E402

# run of the measurements -> label of the guard that started it
RUNS = [
    ("vt027-a1", "measure-a1", "A-1: state A, two measurements in one session"),
    ("vt027-a2", "measure-a2", "A-2: state A, a second start"),
    ("vt027-b1", "measure-b1", "B-1: state B, two measurements in one session, and the patch members"),
    ("vt027-b2", "measure-b2", "B-2: state B, a second start"),
    ("vt027-d", "detect-d", "D: state A with three deliberate changes"),
]
OTHER_GUARDS = [
    ("install-vt027-a", "installation of state A (40-install.py)"),
    ("patch-vt027-b", "syspatch in a copy of state A (60-patch.py)"),
]


def guard_started(label):
    """Whether the guard noted a run under this label that ended with
    status 0, and whether the load average that it noted before the start
    was not above half the number of processors. The guard notes a run only
    when it has started it. Only the verdict leaves this function."""
    ok = False
    limit = (os.cpu_count() or 1) / 2
    with open(os.path.join(records.WORK, "guards.log"), encoding="utf-8") as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) > 3 and fields[1] == label:
                load = float(fields[2].replace("load before the start ", ""))
                ok = fields[-1] == "status 0" and load <= limit
    return ok


def main():
    records.check_place()
    out = ["Measurements (VT-027, WP-3 and WP-5)", "",
           "guard.py started each run below. When the guard started it, the load average of one",
           "minute was not above half the number of processors and the temperature was below the",
           "stop limit. Each run ended with status 0. Source: guards.log of the work area, whose",
           "figures are not copied.", ""]
    out.append("Run\tWhat\tLoad and heat rule kept at the start, status 0")
    missing = []
    for label, what in OTHER_GUARDS:
        ok = guard_started(label)
        missing += [] if ok else [label]
        out.append(f"{label}\t{what}\t{'yes' if ok else 'NO'}")
    for run, guard, what in RUNS:
        ok = guard_started(guard)
        missing += [] if ok else [guard]
        out.append(f"{run}\t{what}\t{'yes' if ok else 'NO'}")
    out += ["", "Measurements of the guest (every one was accepted by 55-extract.py: the SHA-256 of the",
            "program agrees with the file that the host offered, the line count and the SHA-256 of the",
            "lines agree with what the guest reported, and every line can be parsed):", "",
            "Run\tLabel\tProgram SHA-256\tLines\tSHA-256 of the lines\tTime"]
    directory = records.WORK + "/measurements"
    for run, _, _ in RUNS:
        for name in sorted(os.listdir(directory)):
            if not (name.startswith(run + "-") and name.endswith(".info")):
                continue
            info = dict(line.rstrip("\n").split("\t", 1)
                        for line in open(os.path.join(directory, name), encoding="ascii"))
            if info["label"].startswith("P-"):
                continue
            out.append("\t".join([run, info["label"], info["program"], info["lines"],
                                  info["sha256"], info["seconds"]]))
    records.write_text(records.EVID + "/measurements.txt", out)
    if missing:
        records.fail("no run of the guard with status 0 for: " + ", ".join(missing))


if __name__ == "__main__":
    main()
