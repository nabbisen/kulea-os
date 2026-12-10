#!/usr/bin/env python3
"""VT-032, step 2: does the rig wait for the login prompt when the process
group of the run is stopped while the guest starts? (Review of H-001-04,
section 10.2, item 1.)

usage: python3 -I validation/vt-027/guard.py LABEL -- \\
           python3 validation/vt-032/88-start-pause.py NAME WHEN
       python3 validation/vt-032/88-start-pause.py --evidence NAME

  NAME   the guest (guests/NAME.qcow2), started with "snapshot"
  WHEN   early    the stop begins EARLY seconds after the start of QEMU
         late     the stop begins LATE seconds after the start of QEMU,
                  shortly before the login prompt appears
         random   the stop begins at a random time between the two

A helper process outside the process group of the run stops that process
group with SIGSTOP at the chosen time and continues it with SIGCONT after
PAUSE seconds, as the heat guard does (validation/vt-027/guard.py). The
process group holds this program and QEMU. The rig waits for the login
prompt as every procedure does (rig.Guest.wait_still), captures the display
(prompt.png, work area), signs in as root, and delivers a short program
(design rule 1). The run passes when the checksum of the program arrives and
the program ends with status 0: a sign-in typed before the prompt fails, as
in the run vt032-g-installed-reach.

Each run is NAME-start-pause-N. With --evidence, evidence/start-pause.txt is
written from all stored runs of NAME without a guest; a run also writes it.
"""

import os
import random
import re
import subprocess
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf
PAUSE = 30
# The login prompt of the installed guest appeared 23 to 30 seconds after the
# start of QEMU in four earlier runs (rig.log of vt032-g-reach,
# vt032-g-reach-2, vt032-g-packages-1, and of the failed run).
EARLY, LATE = 8.0, 20.0
PROGRAM = "pause-check.sh"
PROGRAM_TEXT = """#!/bin/sh
exec >/dev/cua00 2>&1
echo '=== pause-check begin'
echo "user $(id -un), system $(uname -sr)"
echo '=== pause-check end 0'
"""


def stop_later(delay, log):
    """Start a helper in its own session that stops the process group of
    this program after the delay and continues it PAUSE seconds later, or
    later when the host is above the resume limit of the heat guard
    (pause-helper.py). The helper appends its line to log."""
    return subprocess.Popen([sys.executable, "-I", os.path.join(rig.HERE, "pause-helper.py"),
                             str(os.getpgid(0)), f"{delay:.2f}", str(PAUSE), log],
                            start_new_session=True)


def runs_of(name):
    base = os.path.join(rig.WORK, "runs")
    found = []
    for entry in os.listdir(base):
        match = re.fullmatch(re.escape(name) + r"-start-pause-([0-9]+)", entry)
        if match:
            found.append((int(match.group(1)), os.path.join(base, entry)))
    return [run for _, run in sorted(found)]


def summary(run):
    """One row of the evidence, read from rig.log and plan.txt of a run."""
    with open(os.path.join(run, "rig.log"), encoding="utf-8") as f:
        log = f.read()
    plan = {}
    if os.path.exists(os.path.join(run, "plan.txt")):
        with open(os.path.join(run, "plan.txt"), encoding="utf-8") as f:
            plan = dict(line.rstrip("\n").split("=", 1) for line in f if "=" in line)

    def at(pattern):
        match = re.search(r"^ *([0-9.]+)s  " + pattern, log, re.M)
        return match.group(1) if match else "-"

    changed = re.search(r"display unchanged since ([0-9.]+)s: login prompt", log)
    pauses = re.findall(r"^ *([0-9.]+)s  pause detected \(([^)]*)\): ([0-9.]+) s", log, re.M)
    passed = ("checksum of pause-check.sh in the guest agrees" in log
              and "program pause-check ended with status 0" in log)
    return [os.path.basename(run), plan.get("when", "-"), plan.get("stop", "-"),
            "; ".join(f"at {t} s, {kind}, {length} s" for t, kind, length in pauses) or "none",
            at(r"display unchanged since [0-9.]+s: login prompt"),
            changed.group(1) if changed else "-",
            at(r"keys: 'root\\n'"),
            "passed" if passed else "failed"]


def write(name):
    rows = [summary(run) for run in runs_of(name)]
    lines = ["Stops of the process group while the guest starts (VT-032, step 2;",
             "review of H-001-04, section 10.2, item 1)", "",
             f"Guest {name}, started with snapshot. A helper outside the process group of the",
             f"run (this program and QEMU) stopped the group with SIGSTOP at the stated time",
             f"after the start of QEMU and continued it after {PAUSE} s. The pauses of the heat",
             "guard can come in addition; the rig detects both (rig.CLOCK). The rig waited",
             "for an unchanged display of 20 s (time of the rig), signed in as root, and",
             f"delivered {PROGRAM}; a run passes when its checksum agrees and it ends with 0.",
             "Times in seconds since the start of QEMU, real time.", "",
             "run\twhen\tstop at\tpauses detected by the rig\tprompt seen at\t"
             "last change before it\troot typed at\tresult"]
    for row in rows:
        lines.append("\t".join(row))
    passed = sum(1 for row in rows if row[-1] == "passed")
    lines += ["", f"Runs passed: {passed} of {len(rows)}. Every run of this procedure on {name} is listed."]
    rig.write_evidence("start-pause.txt", lines)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--evidence":
        write(sys.argv[2])
        return
    if len(sys.argv) != 3 or sys.argv[2] not in ("early", "late", "random"):
        rig.fail("usage: 88-start-pause.py NAME early|late|random")
    name, when = sys.argv[1], sys.argv[2]
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if not os.path.isfile(disk):
        rig.fail(f"no guest {disk}")
    numbers = [int(r.rsplit("-", 1)[1]) for r in runs_of(name)]
    run = os.path.join(rig.WORK, "runs", f"{name}-start-pause-{max(numbers, default=0) + 1}")
    stop = {"early": EARLY, "late": LATE,
            "random": random.SystemRandom().uniform(EARLY, LATE)}[when]
    os.makedirs(run, mode=0o700)
    with open(os.path.join(run, "plan.txt"), "w", encoding="utf-8") as f:
        f.write(f"when={when}\nstop={stop:.1f}\npause={PAUSE}\n")
    program = os.path.join(run, PROGRAM)
    with open(program, "w", encoding="ascii") as f:
        f.write(PROGRAM_TEXT)

    def steps(guest):
        helper = stop_later(max(0.0, stop - guest.elapsed()), os.path.join(run, "helper.log"))
        guest.log(f"helper: stop at {stop:.1f} s for {PAUSE} s ({when})")
        guest.wait_still(20, 900, "login prompt")
        helper.wait()
        guest.capture("prompt.png")
        rig.sign_in(guest, "root", ROOT_PASSWORD)
        status = rig.run_file(guest, program, 120)
        if status != 0:
            raise rig.RigError(f"{PROGRAM} ended with status {status}")
        guest.power_down()

    guest = rig.Guest(run, disk, ["snapshot"])
    ok = rig.operate(guest, steps)
    write(name)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
