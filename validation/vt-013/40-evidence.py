#!/usr/bin/env python3
"""VT-013: copies the evidence of the runs from the work area.

usage: python3 -I -B validation/vt-013/40-evidence.py NAME RUN [RUN ...]

For each RUN (a label of 20-rows.py) the last stored run NAME-RUN-N gives the
files that 40-evidence.py of VT-015 writes (imported unchanged), here into
evidence/ of VT-013. Two kinds of line are not copied: a line with a clock
rate of the processor (as VT-015), and the lines of the log of the rig that
say that the run was paused (they are about the host). The excerpt of the
manual pages that the run p1-trace printed is left out too: nothing rests on
it.
"""

import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
V15 = os.path.join(os.path.dirname(HERE), "vt-015", "40-evidence.py")


def load():
    spec = importlib.util.spec_from_file_location("evidence15", V15)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    if len(sys.argv) < 3:
        print(__doc__.split("\n")[2])
        return 1
    copier = load()
    copier.EVIDENCE = os.path.join(HERE, "evidence")
    clean = copier.clean

    def filtered(data):
        lines, manual = [], False
        for line in clean(data).split("\n"):
            if line.startswith("--- the manual pages"):
                lines.append("(excerpt of the manual pages of the guest not copied)")
                manual = True
            elif line.startswith("--- zzz"):
                manual = False
            if not manual and "pause detected" not in line:
                lines.append(line)
        return "\n".join(lines)

    copier.clean = filtered
    for run in sys.argv[2:]:
        copier.copy_run(copier.runs_of(sys.argv[1], run)[-1], run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
