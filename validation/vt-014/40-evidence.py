#!/usr/bin/env python3
"""VT-014: copies the evidence of the runs from the work area.

usage: python3 -I -B validation/vt-014/40-evidence.py NAME RUN [RUN ...]

For each RUN (a label of 30-rows.py, 50-workload.py, or a stage of 20-guest.py)
the last stored run NAME-RUN-N gives the files that 40-evidence.py of VT-015
writes (imported unchanged), here into evidence/ of VT-014. Two kinds of line
are not copied: a line with a clock rate of the processor (as VT-015), and the
lines of the log of the rig that say that the run was paused (they are about
the host); a note stands in the place of each of them, so that a step in the
times of a file has a reason. The captures of the sign-in screen carry the
artwork of the system and stay in the work area.
"""

import importlib.util
import os
import re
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
        lines = []
        for line in clean(data).split("\n"):
            if "pause detected" in line:
                lines.append("(line not copied: the run was paused here by the host; the times of this file"
                             " step by the length of the pause)")
            else:
                lines.append(line)
        return "\n".join(lines)

    copier.clean = filtered

    class Skip:
        def __contains__(self, entry):
            return bool(re.match(r"login-(shown|window)", entry))

    copier.SKIP_CAPTURES = Skip()
    name = sys.argv[1]
    for run in sys.argv[2:]:
        copier.copy_run(copier.runs_of(name, run)[-1], run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
