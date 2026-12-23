#!/usr/bin/env python3
"""VT-007: the runs of the rows.

usage: python3 -I -B validation/vt-007/40-rows.py [--again] RUN...

Each RUN is a name of RUNS below: a job of root (job-J.sh) in a guest, started
from its recorded state with "snapshot" unless the run records the new state
(persist). Every run of a guest goes through the heat guard:
    python3 -I -B validation/vt-027/guard.py LABEL -- python3 -I -B validation/vt-007/40-rows.py RUN...
A run that has a good result is skipped, so that the same command continues a
series after a stop (H-005-01, section 10, item 8); --again runs it again. The
results are noted in the work area (vt-007/results.txt). The limit of each run
is stated here, before it starts, in seconds of the clock of the rig, which
does not count a pause of the guard.
"""

import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-015"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import common  # noqa: E402
import rig  # noqa: E402

import importlib.util  # noqa: E402

STATE = os.path.join(rig.WORK, "vt-007", "results.txt")


def guest_module():
    spec = importlib.util.spec_from_file_location("guest007", os.path.join(HERE, "20-guest.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def p3(fault):
    return dict(guest="vt007-s", job="p3", limit=3600, param=f"FAULT={fault}\n")


# run: guest, job, limit in seconds, and optionally the parameters of the job
# (param), "persist" (the new state is recorded), "console" (the key of the
# text console; None when the display shows it already)
RUNS = {
    "p1": dict(guest="vt007-s", job="p1", limit=2400, console=None),
    "p2": dict(guest="vt007-p", job="p2", limit=3600, persist=True),
    "p2t": dict(guest="vt007-s", job="p2t", limit=3600, console=None),
    "p3-unreach": p3("unreach"),
    "p3-badlist": p3("badlist"),
    "p3-badpatch": p3("badpatch"),
    "p3-short": p3("short"),
    "p3-full": p3("full"),
    "p3-readonly": p3("readonly"),
    "p4": dict(guest="vt007-p", job="p4", limit=2400, console=None),
    "d0": dict(guest="vt007-d", job="d0", limit=5400),
    "f1": dict(guest="vt007-s", job="f1", limit=2400, console=None, param="DRIVER=without\n"),
    "f1-driver": dict(guest="vt007-s", job="f1", limit=2400, console=None, param="DRIVER=with\n",
                      options=["nested"]),
    "f2": dict(guest="vt007-s", job="f2", limit=2400, console=None, options=["nested"]),
    "f3": dict(guest="vt007-s", job="f3", limit=3600, options=["nested"]),
    "m0-dm": dict(guest="vt007-dm", job="m0", limit=3600, persist=True, param="REVERT=yes\n"),
    "m0-dn": dict(guest="vt007-dn", job="m0", limit=3600, persist=True, param="REVERT=no\n"),
}


def done(run):
    if not os.path.isfile(STATE):
        return False
    with open(STATE, encoding="utf-8") as f:
        return any(line.split("\t")[0] == run and line.rstrip("\n").endswith("\tgood") for line in f)


def note(run, directory, good):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "a", encoding="utf-8") as f:
        f.write(f"{run}\t{directory}\t{'good' if good else 'not good'}\n")


def carry_out(name):
    spec = RUNS[name]
    guests = guest_module()
    guest = spec["guest"]
    persist = spec.get("persist", False)
    actions = {"missing-*": common.missing}
    if "console" in spec:
        actions["console-*"] = common.console("root", common.ROOT_PASSWORD, spec["console"])
    extra = []
    if "param" in spec:
        os.makedirs(os.path.join(rig.WORK, "vt-007"), exist_ok=True)
        path = os.path.join(rig.WORK, "vt-007", f"param-{name}")
        with open(path, "w", encoding="ascii") as f:
            f.write(spec["param"])
        extra = [("param", common.read(path))]
    holder = {}

    def run():
        options = ([] if persist else ["snapshot"]) + spec.get("options", [])
        result = common.run_job(guest, name, spec["job"], actions=actions, limit=spec["limit"],
                                options=options, extra=extra)
        holder["result"] = result
        return result is not None and result.status == 0 and not result.problems

    if persist:
        good = guests.persist(guest, run) == 0
    else:
        guests.check(guest)
        good = run()
        guests.check(guest)
    result = holder.get("result")
    note(name, os.path.basename(result.run) if result else "-", good)
    print(f"{name}: {'good' if good else 'NOT GOOD'}")
    return good


def main():
    arguments = sys.argv[1:]
    again = "--again" in arguments
    names = [a for a in arguments if a != "--again"]
    if not names or any(n not in RUNS for n in names):
        rig.fail("usage: 40-rows.py [--again] " + " ".join(RUNS))
    failed = 0
    for name in names:
        if done(name) and not again:
            print(f"{name}: has a good result already")
            continue
        if not carry_out(name):
            failed += 1
            break
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
