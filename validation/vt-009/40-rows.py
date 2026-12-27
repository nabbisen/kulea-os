#!/usr/bin/env python3
"""VT-009: the runs of the rows.

usage: python3 -I -B validation/vt-009/40-rows.py [--again] RUN...

Each RUN is a name of RUNS below: a job of root (job-J.sh) in a guest, started
from its recorded state with "snapshot". Every run of a guest goes through
the heat guard:
    python3 -I -B validation/vt-027/guard.py LABEL -- python3 -I -B validation/vt-009/40-rows.py RUN...
A run that has a good result is skipped, so that the same command continues a
series after a stop (H-005-03, section 10, item 8); --again runs it again. The
results are noted in the work area (vt-009/results.txt). The limit of each run
is stated here, before it starts, in seconds of the clock of the rig, which
does not count a pause of the guard.
"""

import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

guest7 = common.load("guest007", os.path.join(common.TOP, "vt-007", "20-guest.py"))
STATE = os.path.join(common.WORK, "results.txt")

# run: guest, job, limit in seconds
RUNS = {
    "b12": dict(guest="vt009-b", job="b12", limit=3600),
    "b3": dict(guest="vt009-b", job="b3", limit=3600),
    "b4": dict(guest="vt009-b", job="b4", limit=5400),
}
# rows S-1 to S-4: run, case of job-s.sh
for run, case in (("s1-80", "accept-80"), ("s1-81", "accept-81"),
                  ("s2-unsigned", "refuse-unsigned"), ("s2-00", "refuse-00"),
                  ("s2-media", "refuse-media"), ("s2-changed", "refuse-changed"),
                  ("s2-wrongkey", "refuse-wrongkey"), ("s3-test", "signer-test"),
                  ("s3-official", "signer-official"), ("s4", "official-name")):
    RUNS[run] = dict(guest="vt009-d", job="s", case=case, limit=1800)
# rows R-1 to R-5 and R-7 (job-r.sh), R-6 (job-r6.sh), R-8 (job-r8.sh)
for case in ("r1-address", "r1-installpath", "r1-installpath-same", "r2-test-alone", "r3-ot", "r3-to", "r3-own-ot",
             "r3-own-to", "r4-add", "r4own-add", "r4-update", "r5-with", "r5-without",
             "r7-differs", "r7-equal"):
    RUNS[case] = dict(guest="vt009-d", job="r", case=case, limit=3600)
RUNS["r7-equal"]["files"] = [("existing", "source/kulea-test-clash/existing")]
for case in ("autoindex", "absolute", "ghost", "https"):
    RUNS["r6-" + case] = dict(guest="vt009-d", job="r6", case=case, limit=1800)
RUNS["r8"] = dict(guest="vt009-d", job="r8", limit=3600)
# rows A-1 to A-6 (job-a.sh) and T-1 to T-3 (job-t.sh): run, case
for run, case in (("a1", "install"), ("a2-other-id", "other-id"), ("a2-id-taken", "id-taken"),
                  ("a2-other-group", "other-group"), ("a3-unchanged", "update-unchanged"),
                  ("a3-changed", "update-changed"), ("a4-delete-unchanged", "delete-unchanged"),
                  ("a4-delete-changed", "delete-changed"),
                  ("a4-purge-unchanged", "purge-unchanged"),
                  ("a4-purge-changed", "purge-changed"), ("a5", "needed"), ("a6", "amount")):
    RUNS[run] = dict(guest="vt009-d", job="a", case=case, limit=1800)
for run, case in (("t1-same", "deliver-same"), ("t1-different", "deliver-different"),
                  ("t1-absent", "deliver-absent"), ("t2", "change"),
                  ("t2-edited", "change-edited"), ("t3", "remove"), ("t3-purge", "remove-purge")):
    RUNS[run] = dict(guest="vt009-d", job="t", case=case, limit=1800)


def build_files():
    """What a job on vt009-b gets: the test ports and the functions of the
    builds."""
    return [("ports.tar", common.ports_archive()),
            ("lib9b.sh", common.read(os.path.join(HERE, "job-lib-build.sh")))]


def done(run):
    if not os.path.isfile(STATE):
        return False
    with open(STATE, encoding="utf-8") as f:
        return any(line.split("\t")[0] == run and line.rstrip("\n").endswith("\tgood") for line in f)


def note(run, directory, good):
    os.makedirs(common.WORK, exist_ok=True)
    with open(STATE, "a", encoding="utf-8") as f:
        f.write(f"{run}\t{directory}\t{'good' if good else 'not good'}\n")


def shell_errors(directory):
    """Lines that the shell of the guest wrote about the job itself: an
    undefined function or a failed redirection does not end a job."""
    with open(os.path.join(directory, "serial.log"), "rb") as f:
        return [line.decode("ascii", "replace").strip() for line in f
                if line.startswith(b"/tmp/job.")]


def carry_out(name):
    spec = RUNS[name]
    guest = spec["guest"]
    if guest == "vt009-b":
        extra = build_files()
    else:
        extra = [("lib9d.sh", common.read(os.path.join(HERE, "job-lib-install.sh")))]
    extra += [(f, common.read(os.path.join(HERE, path))) for f, path in spec.get("files", [])]
    if "case" in spec:
        extra.append(("param", f"CASE={spec['case']}\n".encode("ascii")))
    guest7.check(guest)
    result = common.run_job(guest, name, spec["job"], limit=spec["limit"], extra=extra)
    guest7.check(guest)
    if result is None:
        note(name, "-", False)
        return False
    errors = shell_errors(result.run)
    for line in errors:
        print(f"error of the job's shell: {line}")
    good = result.status == 0 and not result.problems and not errors
    note(name, os.path.basename(result.run), good)
    return good


def main():
    args = sys.argv[1:]
    again = "--again" in args
    names = [a for a in args if a != "--again"]
    if not names or any(n not in RUNS for n in names):
        rig.fail("usage: 40-rows.py [--again] RUN...; RUN one of " + " ".join(RUNS))
    for name in names:
        if done(name) and not again:
            print(f"{name}: has a result, skipped")
            continue
        if not carry_out(name):
            print(f"{name}: not good; stopped")
            return 1
        print(f"{name}: good")
    return 0


if __name__ == "__main__":
    sys.exit(main())
