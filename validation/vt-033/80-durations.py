#!/usr/bin/env python3
"""VT-033: the durations of the steps (rows I-1, I-2, A-4; RFC 006, section
5.7).

usage: python3 -I -B validation/vt-033/80-durations.py RUN...

RUN is a directory name of the runs in the work area (runs/RUN), of a job of
30-run.py for prepare or assemble. The prototype writes the clock of the guest
when a step begins; that clock stands still while the heat guard pauses a run.
A step that a pause of the heat guard touched is left out all the same
(H-006-02, section 10, item 6). The place of a step on the clock of the host
follows from the start of the job, which the guest prints and the rig logs,
and from the pauses of the log of the run; a step within 3 s of a pause counts
as touched.

A value is a difference of two whole seconds, good to about 1 s. Printed are,
for each invocation, the number of runs that were read and, for each step, the
range of the values that are left, and the sum of the ranges of the steps of
the prototype. Nothing says which run a
value is from, or how many values a step has. Nothing is written.
"""

import calendar
import os
import re
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

MARGIN = 3.0
PAUSE = re.compile(r"^\s*([\d.]+)s\s+pause detected.*?: ([\d.]+) s ")
START = re.compile(r"^\s*([\d.]+)s\s+signal of the guest: job-start")


def text(*path):
    return common.read(os.path.join(*path)).decode("utf-8", "replace")


def clock(directory):
    """A function from the clock of the guest to the time of the log of the
    run, and the pauses of that log as (begin, end)."""
    log = text(directory, "rig.log").splitlines()
    pauses = sorted((float(m[1]) - float(m[2]), float(m[1]))
                    for m in map(PAUSE.match, log) if m)
    start = next(float(m[1]) for m in map(START.match, log) if m)
    serial = text(directory, "serial.log")
    stamp = re.search(r"--- conditions\s+(\S+Z)", serial)[1]
    first = calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ"))

    def host(guest_time):
        at, left = start, guest_time - first
        for begin, end in pauses:
            if end <= at:
                continue
            if begin >= at + left:
                break
            left -= max(0.0, begin - at)
            at = end
        return at + left

    return host, pauses


def spans(directory):
    """The invocation of the run and its steps as (name, begin, end), with the
    clock of the guest. A step that did not end is not among them."""
    o = os.path.join(directory, "o")
    for stage in ("prepare", "assemble"):
        path = os.path.join(o, stage + ".times")
        if os.path.exists(path):
            break
    else:
        rig.fail(f"no steps in {directory}")
    steps = [(line.split(" ", 1)[1], int(line.split(" ", 1)[0]))
             for line in text(path).splitlines()]
    found = [(n, b, e) for (n, b), (_, e) in zip(steps, steps[1:])]
    status = text(o, stage + ".status").strip()
    # a command typed at the console has no time of the whole invocation
    measured = os.path.join(o, stage + ".time")
    if status == "0" and os.path.exists(measured):
        seconds = float(text(measured).split()[0])
        end = steps[0][1] + round(seconds)
        if steps[-1][0] != "end":
            found.append((steps[-1][0], steps[-1][1], end))
        found.append(("whole invocation", steps[0][1], end))
    copy = os.path.join(o, "copy.times")
    if os.path.exists(copy):
        (b, name), (e, _) = [line.split(" ", 1) for line in text(copy).splitlines()]
        found.append((name + ", outside the prototype", int(b), int(e)))
    return stage, found


def values_of(v):
    """The range of the values that are left, in whole seconds."""
    if not v:
        return "not taken"
    if max(v) == 0:
        return "under 1 s"
    return f"{min(v)} s" if min(v) == max(v) else f"{min(v)} to {max(v)} s"


def main():
    if len(sys.argv) < 2:
        rig.fail("usage: 80-durations.py RUN...")
    values, runs = {}, {}
    for run in sys.argv[1:]:
        directory = os.path.join(rig.WORK, "runs", run)
        host, pauses = clock(directory)
        stage, found = spans(directory)
        runs[stage] = runs.get(stage, 0) + 1
        for name, begin, end in found:
            kept = values.setdefault((stage, name), [])
            first, last = host(begin) - MARGIN, host(end) + MARGIN
            if not any(a < last and b > first for a, b in pauses):
                kept.append(end - begin)
    for stage in ("prepare", "assemble"):
        print(f"{stage}: {runs.get(stage, 0)} runs")
        steps = []
        for (s, name), v in values.items():
            if s == stage:
                print(f"  {name}: {values_of(v)}")
                if name != "whole invocation" and "outside the prototype" not in name:
                    steps.append(v)
        if steps and all(steps):
            print(f"  the sum of the steps: {sum(map(min, steps))} to {sum(map(max, steps))} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
