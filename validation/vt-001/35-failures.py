#!/usr/bin/env python3
"""VT-001, rows F-1 to F-5: the runs that fail, one series.

usage: python3 -I -B validation/vt-001/35-failures.py [CASE ...]

For each case, in this order: the run that fails; "left", which reads what it
left on a copy of the target; a second run on the same disk, with the unchanged
source; and a start of the result. Every step is a run of a guest and goes
under the heat guard, one at a time. A step that has its result is skipped, so
that the same command starts an interrupted series again; the list of the steps
that have one is in the work area. A step that was broken off leaves its run
disks, and the program names them: they are deleted by hand before the series
goes on.

The site scripts of the variants are made before (25-variants.py site-fail,
site-slow).
"""

import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

# name: the cipher and the words that make the first run fail
CASES = {
    "f-partitioning": ("encrypt", ["stop=partitioning"]),
    "f-volume": ("encrypt", ["stop=volume"]),
    "f-extract": ("encrypt", ["stop=extract-base80.tgz"]),
    "f-extract-plain": ("plain", ["stop=extract-base80.tgz"]),
    "f-site-stop": ("encrypt", ["source=site-slow", "stop=sitescript"]),
    "f-site-fail": ("encrypt", ["source=site-fail"]),
    "f-bootloader": ("encrypt", ["stop=bootloader"]),
    # the two cases of the extraction again, after the prototype learned to
    # unmount what else the script had mounted
    "f-extract-b": ("encrypt", ["stop=extract-base80.tgz"]),
    "f-extract-plain-b": ("plain", ["stop=extract-base80.tgz"]),
}
DONE = os.path.join(common.WORK, "series")


def guard(label, *command):
    return subprocess.run([sys.executable, "-I", "-B",
                           os.path.join(common.TOP, "vt-027", "guard.py"), label, "--",
                           sys.executable, "-I", "-B", os.path.join(HERE, "30-run.py"),
                           *command]).returncode


def step(name, command, run, disks=None):
    """One step, when it has no result yet. RUN: the start of the name of the
    directory that the rig makes for it. A result is a job that reported its
    status; for a start, which has no job, the status 0 of the program."""
    mark = os.path.join(DONE, name)
    if os.path.exists(mark):
        return
    if disks and os.path.exists(os.path.join(common.RUNS, disks)):
        rig.fail(f"{name} was broken off: delete run-disks/{disks} and start again")
    runs = os.path.join(rig.WORK, "runs")
    before = set(os.listdir(runs))
    print(f"=== {name}", flush=True)
    status = guard(f"vt001-{name}"[:31], *command)
    new = [d for d in set(os.listdir(runs)) - before if d.startswith(run)]
    if command[0] == "start":
        has_result = status == 0
    else:
        has_result = any(os.path.exists(os.path.join(runs, d, "result-1")) for d in new)
    if not has_result:
        rig.fail(f"{name}: no result (status {status}); the series stops here")
    with open(mark, "w", encoding="ascii") as f:
        f.write("".join(d + "\n" for d in sorted(new)))


def main():
    names = sys.argv[1:] or list(CASES)
    if set(names) - set(CASES):
        rig.fail("usage: 35-failures.py [" + " | ".join(CASES) + "]")
    os.makedirs(DONE, mode=0o700, exist_ok=True)
    for case in names:
        cipher, words = CASES[case]
        second = case + "-2"
        step(case, ["run", case, cipher, "daemon", "standin", *words],
             f"vt001-env-{case}-", disks=case)
        step(case + "-left", ["left", case], f"vt001-env-left-{case}-", disks=f"left-{case}")
        step(second, ["run", second, cipher, "daemon", "standin", f"target={case}"],
             f"vt001-env-{second}-", disks=second)
        # the release of the prototype clears the boot flag of the volume: the
        # boot loader is told where to look
        step(second + "-start", ["start", second] + (["sr0"] if cipher == "encrypt" else []),
             f"vt001-env-start-{second}-")
    return 0


if __name__ == "__main__":
    sys.exit(main())
