#!/usr/bin/env python3
"""VT-008, rows I-2 and I-3: a loss of power during step U2 and during steps U6
and U7, and what the next start finds.

usage: python3 -I -B validation/vt-008/80-interrupt.py i2|i3u6|i3u7

A removal of power is the end of the QEMU process with SIGKILL, on a raw copy
of the disk image of a recorded state (raw_copy of 86-power.py of VT-032; the
record of VT-032 states why the image is raw). The recorded state is compared
with its record before and after. The points are these, each found in the log
of the requests of the service, which holds a request before its answer is
sent:

  i2     on vt008-p: "sysupgrade -n -R 8.0" is run, and the power is removed
         when the set comp80.tgz is asked for; base80.tgz has been sent;
  i3u6   on vt008-a (armed, with the completion): at the 150th request for a
         package of the path of 8.0, of about 400;
  i3u7   on vt008-a: at the first request for a package of the series 80.

After it:

  i2     the guest starts again, and a job reads the state, measures, and runs
         "sysupgrade -n -R 8.0" a second time;
  i3u6, i3u7
         the guest starts once without any input, watched as by 60-boot.py;
         then it starts again for a job that reads the state and measures
         (job-iread.sh, on a snapshot).

A point that is not reached ends the program with a failure: nothing counts.
"""

import os
import re
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

guest7 = common.load("guest007", os.path.join(TOP, "vt-007", "20-guest.py"))
power = common.load("power032", os.path.join(TOP, "vt-032", "86-power.py"))
boot = common.load("boot008", os.path.join(HERE, "60-boot.py"))

CASES = {
    "i2": ("vt008-p", r"/8\.0/amd64/comp80\.tgz$", 1),
    "i3u6": ("vt008-a", r"/8\.0/packages/amd64/.*\.tgz$", 150),
    "i3u7": ("vt008-a", r"/vt-008/series80/.*\.tgz$", 1),
}
LIMIT = 3600             # seconds of the clock of the rig, for each wait


def requests(run):
    try:
        with open(os.path.join(run, "http.log"), encoding="utf-8", errors="replace") as f:
            return [line.split()[3] for line in f if len(line.split()) > 3]
    except FileNotFoundError:
        return []


def cut(guest, run, pattern, number):
    """Wait for the request of the point and remove the power."""
    deadline = rig.CLOCK.now() + LIMIT
    while True:
        rig.CLOCK.poll(guest)
        guest.check_running()
        seen = [path for path in requests(run) if re.search(pattern, path)]
        if len(seen) >= number:
            break
        if rig.CLOCK.now() >= deadline:
            raise rig.RigError(f"the point was not reached within {LIMIT} s")
        time.sleep(0.01)
    guest.process.kill()
    guest.process.wait()
    guest.ended = True
    guest.log(f"power removed, QEMU ended with SIGKILL, at request {number} for "
              f"{pattern}: {seen[number - 1]}")


def job_on(guest_name, label, job, disk, options):
    result = common.run_job(guest_name, label, job, disk=disk, options=options, limit=LIMIT)
    return result is not None and result.status == 0 and not result.problems


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in CASES:
        rig.fail("usage: 80-interrupt.py i2|i3u6|i3u7")
    case = sys.argv[1]
    source, pattern, number = CASES[case]
    guest7.check(source)
    for n in range(1, 100):
        directory = os.path.join(rig.WORK, "runs", f"vt008-{case}-disk-{n}")
        if not os.path.exists(directory):
            break
    disk = power.raw_copy(source, directory)

    if case == "i2":
        hit = []

        def action(context):
            cut(context.guest, context.result.run, pattern, number)
            hit.append(context.result.run)
            raise rig.RigError("power removed (the point of the case)")

        common.run_job(source, "i2-cut", "i2", disk=disk, options=("raw",), limit=LIMIT,
                       actions={"cut": action})
        ok = bool(hit) and job_on(source, "i2-after", "i2b", disk, ("raw",))
    else:
        first = common.flows.new_run(source, f"{case}-cut")

        def until_cut(guest):
            cut(guest, first, pattern, number)

        ok = rig.operate(rig.Guest(first, disk, ["raw"]), until_cut)
        if ok:
            second = common.flows.new_run(source, f"{case}-next")
            print(os.path.basename(second))

            def next_start(guest):
                boot.watch(guest, 0, LIMIT, False)
                guest.power_down(600)

            ok = rig.operate(rig.Guest(second, disk, ["raw"]), next_start)
        ok = ok and job_on(source, f"{case}-read", "iread", disk, ("raw", "snapshot"))
    os.remove(disk)
    guest7.check(source)
    print(f"{case}: {'done' if ok else 'FAILED'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
