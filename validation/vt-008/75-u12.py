#!/usr/bin/env python3
"""VT-008, rows U-12 and E-3: the result of the judgment of VT-044, from the
work area into the repository.

usage: python3 -I -B validation/vt-008/75-u12.py STATE NAME [BEFORE]

STATE is the name that 70-judge.py of VT-044 was run with; its output is in
WORK/vt-008/NAME-judge.txt, its full results in WORK/vt044-judge. BEFORE is the
directory name of the run whose measurement u2-a was taken on the guest of 7.9
before step U2 (runs/BEFORE/o/u2-a.measure). Written to evidence/NAME/:

  summary.txt        the judgment up to and with the objects below /dev
  differences.txt    the paths of the reference that differ and that no rule
                     of VT-027 explains: the paths only
  by-directory.txt   the objects without a result, counted by directory:
                     three levels below /usr/local, two elsewhere
  objects.txt        every object without a result outside /usr/local,
                     /var/db/pkg, /usr/obj, and /usr/src: path, type, mode,
                     owner, group
  left-from-before.txt
                     with BEFORE: the objects without a result below /usr
                     (outside the trees of the packages) and the keys
                     /etc/signify/openbsd-* that the guest already held on
                     7.9: paths only

No checksum and no size is written (H-002-01, section 6). The full list, with
every path below the trees of the packages, stays in the work area.
"""

import collections
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

records = common.load("records027", os.path.join(os.path.dirname(HERE), "vt-027", "records.py"))

TREES = ("/usr/local/", "/var/db/pkg/", "/usr/obj/", "/usr/src/")
CHECKSUM = re.compile(r"[0-9a-f]{64}")


def directory(path):
    depth = 3 if path.startswith("/usr/local/") else 2
    parents = path.strip("/").split("/")[:-1]
    return "/" + "/".join(parents[:depth])


def left(without, before):
    held = set()
    path = os.path.join(rig.WORK, "runs", before, "o", "u2-a.measure")
    with open(path, encoding="ascii", errors="replace") as f:
        for line in f:
            fields = line.split(" ")
            if len(fields) == len(records.FIELDS) and fields[0] in records.TYPES:
                held.add(records.decode(fields[1]).decode("utf-8", "replace"))
    if not held:
        rig.fail(f"no records in {path}")
    return [r[0] for r in without
            if ((r[0].startswith("/usr/") and not r[0].startswith(TREES))
                or r[0].startswith("/etc/signify/openbsd-")) and r[0] in held]


def main():
    if len(sys.argv) not in (3, 4):
        rig.fail("usage: 75-u12.py STATE NAME [BEFORE]")
    state, name = sys.argv[1], sys.argv[2]
    with open(os.path.join(common.WORK, f"{name}-judge.txt"), encoding="utf-8") as f:
        judged = f.read().split("\n")
    with open(os.path.join(rig.WORK, "vt044-judge", f"{state}-results.txt"),
              encoding="utf-8") as f:
        rows = [line.split("\t") for line in f.read().split("\n") if line]
    end = next(i for i, line in enumerate(judged) if line.startswith("5. "))
    summary = judged[:end]
    differences = [line[len("  not explained: "):] for line in judged
                   if line.startswith("  not explained: ")]
    without = [r for r in rows if r[2] == "not explained"]
    counts = collections.Counter(directory(r[0]) for r in without)
    objects = []
    for r in without:
        if r[0].startswith(TREES):
            continue
        fields = r[1].split()
        objects.append("\t".join([r[0]] + fields[:4]))
    written = {
        "summary.txt": [line for line in summary if not line.startswith("  not explained: ")],
        "differences.txt": differences,
        "by-directory.txt": [f"{counts[d]}\t{d}" for d in sorted(counts)],
        "objects.txt": ["path\ttype\tmode\towner\tgroup"] + objects,
    }
    if len(sys.argv) == 4:
        written["left-from-before.txt"] = left(without, sys.argv[3])
    for file, lines in written.items():
        if any(CHECKSUM.search(line) for line in lines):
            rig.fail(f"{file} would hold a checksum")
    target = os.path.join(HERE, "evidence", name)
    os.makedirs(target, exist_ok=True)
    for file, lines in written.items():
        with open(os.path.join(target, file), "w", encoding="utf-8") as out:
            out.write("\n".join(lines).rstrip("\n") + "\n")
    print(f"evidence/{name}: {len(differences)} differences, {len(without)} objects without a "
          f"result, {len(counts)} directories, {len(objects)} objects listed")


if __name__ == "__main__":
    main()
