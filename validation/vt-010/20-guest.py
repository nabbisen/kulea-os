#!/usr/bin/env python3
"""VT-010, WP-1: the guests of the task and their recorded states.

usage: python3 -I -B validation/vt-010/20-guest.py make
       python3 -I -B validation/vt-010/20-guest.py stage JOB [FILE...]
       python3 -I -B validation/vt-010/20-guest.py check NAME...

make     vt010-s, a copy of the recorded state of the guest of VT-007
         (vt007-s): OpenBSD 8.0 as installed, without base patches and
         without packages.
stage    a job of root (job-JOB.sh of this directory) in vt010-s that changes
         the guest; the new state is recorded when the job ends well, and the
         old one is put back otherwise. Each FILE goes with the job under its
         own name.
check    compares the disk state of each guest, and of its base, with the
         record.

The copying, the recording, and the check are those of
validation/vt-007/20-guest.py, unchanged.
"""

import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

guest7 = common.load("guest007", os.path.join(TOP, "vt-007", "20-guest.py"))


def stage(job, files):
    name = "vt010-s"
    extra = [(os.path.basename(f), common.read(f)) for f in files]

    def run():
        result = common.run_job(name, f"stage-{job}", job, options=[], extra=extra)
        return result is not None and result.status == 0 and not result.problems

    return guest7.persist(name, run)


def main():
    a = sys.argv[1:]
    if a == ["make"]:
        guest7.copy("vt007-s", "vt010-s")
        return 0
    if len(a) >= 2 and a[0] == "stage":
        return stage(a[1], a[2:])
    if len(a) > 1 and a[0] == "check":
        for name in a[1:]:
            guest7.check(name)
            print(f"{name}: as recorded")
        return 0
    rig.fail("usage: 20-guest.py make | stage JOB [FILE...] | check NAME...")


if __name__ == "__main__":
    sys.exit(main())
