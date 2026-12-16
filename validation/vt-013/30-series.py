#!/usr/bin/env python3
"""VT-013: a series of runs that a stop or a reboot of the host can cut off.

usage: python3 -I -B validation/vt-013/30-series.py NAME [GUEST:RUN ...]

The state of the series is in the work area, in .git-exclude/work/phase1/series/NAME/
(not under /tmp, which a reboot removes):

  list     one entry GUEST:RUN on each line, the order of the series
  status   one line for the start and one for the end of every run:
             start GUEST RUN <highest number of an earlier run directory>
             done GUEST RUN exit <status>
  out-GUEST-RUN   what the run printed

With the entries on the command line the list is written (a list that exists
must be the same). Without them the existing list is read. The command is the
same after a stop or a reboot:

  - an entry with "done ... exit 0" has a result and is skipped;
  - an entry with a start and no end was cut off: its directories of the
    runs, those with a number higher than the one the line "start" holds, are
    deleted, and the entry is run again. That is not a repeat in the sense
    of the Handoff;
  - an entry with "done ... exit" and a status other than 0 is a run that
    failed. It is not run again by this command: a repeat is the decision of
    the one who reads the failure. "--again GUEST:RUN" removes the end line
    of that entry, so that the next call runs it.

The runs go one at a time through the heat guard of VT-027 (the label is
RUN-GUEST). The runs of hibernation (labels ending in h1 or h2) get 2048 MB
of memory (KULEA_RIG_MEMORY), as the review of Part 2 states.
"""

import os
import re
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
WORK = os.path.join(TOP, ".git-exclude", "work", "phase1")
RUNS = os.path.join(WORK, "runs")
GUARD = os.path.join(TOP, "validation", "vt-027", "guard.py")
ROWS = os.path.join(HERE, "20-rows.py")


def fail(text):
    print("30-series.py:", text, file=sys.stderr)
    sys.exit(2)


def highest(guest, run):
    """The highest number of a directory GUEST-RUN-N of the runs."""
    top = 0
    pattern = re.compile(re.escape(f"{guest}-{run}-") + r"(\d+)$")
    for name in os.listdir(RUNS) if os.path.isdir(RUNS) else []:
        match = pattern.match(name)
        if match:
            top = max(top, int(match.group(1)))
    return top


def read_status(path):
    state = {}
    if os.path.isfile(path):
        for line in open(path).read().splitlines():
            words = line.split()
            if len(words) >= 4 and words[0] == "start":
                state[(words[1], words[2])] = ("start", int(words[3]))
            elif len(words) >= 5 and words[0] == "done":
                state[(words[1], words[2])] = ("done", int(words[4]))
    return state


def say(log, text):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + text
    print(line, flush=True)
    with open(log, "a") as f:
        f.write(line + "\n")


def main():
    args = sys.argv[1:]
    again = []
    while "--again" in args:
        i = args.index("--again")
        again.append(args[i + 1])
        del args[i:i + 2]
    if not args:
        fail("usage: 30-series.py NAME [GUEST:RUN ...] [--again GUEST:RUN]")
    name, entries = args[0], args[1:]
    if not re.fullmatch(r"[a-z0-9-]+", name):
        fail("the name of a series is lower case letters, digits, and hyphens")
    base = os.path.join(WORK, "series", name)
    os.makedirs(base, exist_ok=True)
    listing = os.path.join(base, "list")
    status = os.path.join(base, "status")
    log = os.path.join(base, "log")
    if entries:
        if os.path.isfile(listing) and open(listing).read().split() != entries:
            fail(f"the list of series {name} exists and differs; start without entries to go on")
        if not os.path.isfile(listing):
            with open(listing, "w") as f:
                f.write("\n".join(entries) + "\n")
    elif not os.path.isfile(listing):
        fail(f"no list for series {name}: give the entries")
    entries = open(listing).read().split()
    for item in again:
        guest, run = item.split(":")
        lines = open(status).read().splitlines() if os.path.isfile(status) else []
        keep = [x for x in lines if not x.startswith(f"done {guest} {run} ")]
        with open(status, "w") as f:
            f.write("\n".join(keep) + ("\n" if keep else ""))
        say(log, f"again: the end line of {item} removed")
    state = read_status(status)
    say(log, f"series {name}: {len(entries)} entries, "
             f"{sum(1 for e in entries if state.get(tuple(e.split(':')), ('', 0))[0] == 'done')} with an end line")
    for entry in entries:
        guest, run = entry.split(":")
        known = state.get((guest, run))
        if known and known[0] == "done":
            say(log, f"skipped {entry}: it has an end line")
            continue
        if known and known[0] == "start":
            top = known[1]
            for directory in sorted(os.listdir(RUNS)):
                match = re.fullmatch(re.escape(f"{guest}-{run}-") + r"(\d+)", directory)
                if match and int(match.group(1)) > top:
                    shutil.rmtree(os.path.join(RUNS, directory))
                    say(log, f"{entry}: the run {directory} was cut off and is deleted")
        top = highest(guest, run)
        with open(status, "a") as f:
            f.write(f"start {guest} {run} {top}\n")
        env = dict(os.environ)
        if run.endswith(("-h1", "-h2")) or run in ("h1", "h2"):
            env["KULEA_RIG_MEMORY"] = "2048"
        else:
            env.pop("KULEA_RIG_MEMORY", None)
        say(log, f"start {entry}")
        with open(os.path.join(base, f"out-{guest}-{run}"), "a") as out:
            code = subprocess.call(
                [sys.executable, "-I", "-B", GUARD, f"{run}-{guest}", "--",
                 sys.executable, "-I", "-B", ROWS, guest, run],
                cwd=TOP, env=env, stdout=out, stderr=subprocess.STDOUT)
        with open(status, "a") as f:
            f.write(f"done {guest} {run} exit {code}\n")
        say(log, f"end {entry}: exit {code}")
    say(log, f"series {name} done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
