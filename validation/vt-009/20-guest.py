#!/usr/bin/env python3
"""VT-009, WP-1: the guests of the task and their recorded states.

usage: python3 -I -B validation/vt-009/20-guest.py make
       python3 -I -B validation/vt-009/20-guest.py setup-b
       python3 -I -B validation/vt-009/20-guest.py stage NAME JOB [FILE...]
       python3 -I -B validation/vt-009/20-guest.py copy SOURCE NAME
       python3 -I -B validation/vt-009/20-guest.py check NAME...

make     vt009-b, a copy of the recorded state of the build host of VT-032
         (vt032-build), and vt009-d, a copy of the recorded state of the guest
         of VT-015 (vt015-d).
setup-b  signs in as root on the text console of vt009-b and runs
         setup-b.sh: the agent of the rig, /etc/installurl of the service,
         and the configuration of the framework of VT-032.
stage    a job of root (job-JOB.sh of this directory) in NAME that changes the
         guest; the new state is recorded when the job ends well, and the old
         one is put back otherwise. Each FILE goes with the job under its own
         name.
copy     a new guest from the recorded state of SOURCE.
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
SOURCES = {"vt009-b": "vt032-build", "vt009-d": "vt015-d"}


def make():
    for name, source in SOURCES.items():
        guest7.copy(source, name)
    return 0


def setup_b():
    name = "vt009-b"

    def run():
        directory = common.flows.new_run(name, "setup")
        rig.offer(os.path.join(TOP, "vt-015", "agent.sh"), "vt009-agent.sh")

        def steps(guest):
            guest.wait_still(20, 900, "login prompt")
            rig.sign_in(guest, "root", common.ROOT_PASSWORD)
            status = rig.run_file(guest, os.path.join(HERE, "setup-b.sh"), 600)
            if status != 0:
                raise rig.RigError(f"setup-b.sh ended with status {status}")
            guest.power_down(600)

        return rig.operate(rig.Guest(directory, guest7.image(name)), steps)

    return guest7.persist(name, run)


def stage(name, job, files):
    extra = [(os.path.basename(f), common.read(f)) for f in files]

    def run():
        result = common.run_job(name, f"stage-{job}", job, options=[], extra=extra)
        return result is not None and result.status == 0 and not result.problems

    return guest7.persist(name, run)


def main():
    a = sys.argv[1:]
    if a == ["make"]:
        return make()
    if a == ["setup-b"]:
        return setup_b()
    if len(a) >= 3 and a[0] == "stage":
        return stage(a[1], a[2], a[3:])
    if len(a) == 3 and a[0] == "copy":
        guest7.copy(a[1], a[2])
        return 0
    if len(a) > 1 and a[0] == "check":
        for name in a[1:]:
            guest7.check(name)
            print(f"{name}: as recorded")
        return 0
    rig.fail("usage: 20-guest.py make | setup-b | stage NAME JOB [FILE...] | copy SOURCE NAME |"
             " check NAME...")


if __name__ == "__main__":
    sys.exit(main())
