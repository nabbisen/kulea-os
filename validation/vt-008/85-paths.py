#!/usr/bin/env python3
"""VT-008, rows I: the paths that differ between two measurements.

usage: python3 -I -B validation/vt-008/85-paths.py NAME REFERENCE-RUN RUN [LABEL]

REFERENCE-RUN and RUN are directory names of runs in the work area; each holds
the measurement o/LABEL.measure of a job (LABEL: i-end). Written is
evidence/NAME/paths.txt: the two runs, and every path that differs, with the
function of validation/vt-007/50-evidence.py. The measurements themselves stay
in the work area.

A list that would exceed 1 MiB (the limit of 90-check.sh of VT-032) is stored in
two parts instead: every path outside /usr/local and /var/db/pkg, and for the
paths inside these two the number for each kind and directory. The whole list
is then in the work area, vt-008/NAME-paths.txt.
"""

import collections
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

e7 = common.load("evidence007", os.path.join(TOP, "vt-007", "50-evidence.py"))


LIMIT = 1024 * 1024
TREES = ("/usr/local", "/var/db/pkg")


def condensed(lines):
    outside, counts = [], collections.Counter()
    for line in lines:
        kind, path = line.split(None, 1)
        tree = next((t for t in TREES if path.startswith(t + "/")), None)
        if tree is None:
            outside.append(line)
        else:
            rest = path[len(tree) + 1:].split("/")
            counts[(tree + "/" + rest[0] if len(rest) > 1 else tree, kind)] += 1
    return (f"\nPaths outside {' and '.join(TREES)}: {len(outside)}\n"
            + "".join(line + "\n" for line in outside)
            + f"\nPaths inside them: {sum(counts.values())}, by directory and kind\n"
            + "".join(f"{count:6d} {kind:7s} {where}\n"
                      for (where, kind), count in sorted(counts.items())))


def main():
    a = sys.argv[1:]
    if len(a) not in (3, 4) or not common.common7.NAME.fullmatch(a[0]):
        rig.fail("usage: 85-paths.py NAME REFERENCE-RUN RUN [LABEL]")
    name, label = a[0], a[3] if len(a) == 4 else "i-end"
    first, second = (os.path.join(rig.WORK, "runs", run, "o", f"{label}.measure")
                     for run in a[1:3])
    n, m, lines = e7.differences(first, second)
    directory = os.path.join(HERE, "evidence", name)
    os.makedirs(directory, exist_ok=True)
    head = (f"reference run {a[1]}: {n} objects\nrun {a[2]}: {m} objects\n"
            f"paths that differ: {len(lines)}\n")
    text = head + "".join(line + "\n" for line in lines)
    if len(text.encode("utf-8")) > LIMIT:
        os.makedirs(os.path.join(rig.WORK, "vt-008"), exist_ok=True)
        with open(os.path.join(rig.WORK, "vt-008", f"{name}-paths.txt"), "w",
                  encoding="utf-8") as f:
            f.write(text)
        text = head + condensed(lines)
    with open(os.path.join(directory, "paths.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    print(f"evidence/{name}/paths.txt: {len(lines)} paths differ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
