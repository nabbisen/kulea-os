#!/usr/bin/env python3
"""VT-044, E-2: the list of areas, with the objects that each area covers.

usage: python3 -I validation/vt-044/20-areas.py [--evidence NAME] JUDGMENT...

Reads validation/vt-044/areas.txt with the reader of 70-judge.py and the
results that 70-judge.py wrote for each JUDGMENT (vt044-judge/NAME-results.txt
in the work area). For each area: directory, scope, treatment, reason, and
for each judgment the number of objects outside the sets whose directory the
area covers. Objects that no area covers are counted at the end.
"""

import collections
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "validation/vt-027")
import records  # noqa: E402  (VT-027, unchanged)

HERE = "validation/vt-044"
EVIDENCE = HERE + "/evidence"
JUDGE_WORK = os.path.join(records.WORK, "vt044-judge")


def load_judge():
    spec = importlib.util.spec_from_file_location("vt044_judge", HERE + "/70-judge.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    args = sys.argv[1:]
    evidence = None
    if args[:1] == ["--evidence"]:
        evidence, args = args[1], args[2:]
    if not args:
        records.fail("usage: 20-areas.py [--evidence NAME] JUDGMENT...")
    records.check_place()
    judge = load_judge()
    areas = judge.load_areas(HERE + "/areas.txt")
    counts = {name: collections.Counter() for name in args}
    for name in args:
        with open(os.path.join(JUDGE_WORK, f"{name}-results.txt"), encoding="utf-8") as f:
            for line in f:
                area = judge.area_of(areas, line.split("\t", 1)[0])
                counts[name][area.path if area else None] += 1
    lines = ["List of areas (VT-044, WP-2, E-2)", "",
             "Objects outside the sets covered by each area, per judgment: " + ", ".join(args), "",
             "directory\tscope\ttreatment\t" + "\t".join(args) + "\treason"]
    for area in areas:
        lines.append(f"{area.path}\t{area.scope}\t{area.treatment}\t"
                     + "\t".join(str(counts[n][area.path]) for n in args) + f"\t{area.reason}")
    lines.append("(no area)\t-\t-\t" + "\t".join(str(counts[n][None]) for n in args)
                 + "\tnot explained")
    print("\n".join(lines))
    if evidence:
        records.write_text(f"{EVIDENCE}/{evidence}.txt", lines)


if __name__ == "__main__":
    main()
