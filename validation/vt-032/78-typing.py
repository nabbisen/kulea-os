#!/usr/bin/env python3
"""VT-032, step 2, WP-6, item 3: does a pause of the heat guard while the rig
types change what the guest receives?

usage: python3 -I validation/vt-027/guard.py LABEL -- \\
           python3 validation/vt-032/78-typing.py NAME [TRIALS]
       python3 validation/vt-032/78-typing.py --run RUN

  NAME     the guest (guests/NAME.qcow2), started with "snapshot"
  TRIALS   number of trials, 10 by default

The hypothesis of the VT-027 record (section 8, item 10): when a pause falls
between the press and the release of a key, the guest may see a held key and
repeat it.

The rig signs in as root and starts guest-typing.sh (design rule 1), which
prints each line that it reads from the console on the serial port. In each
trial the rig types a line of LENGTH random letters and digits. A helper
process outside the process group of the run stops that process group with
SIGSTOP at a random time while the line is typed and continues it with
SIGCONT after PAUSE seconds, as the heat guard does (validation/vt-027/
guard.py). The process group holds this program and QEMU. Then the rig
compares the line that the guest printed with the line that it typed.

The pauses of the heat guard itself can come in addition; the guard reports
their number.

Writes evidence/typing-pause.txt. With --run, the evidence of a stored run
(runs/RUN: rig.log and typing.txt) is written again without a guest.
"""

import os
import random
import re
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf
# The terminal driver of the guest takes at most 255 characters on one line
# (MAX_CANON), so the line stays below that.
LENGTH = 200
PAUSE = 15
CHARACTERS = "abcdefghijklmnopqrstuvwxyz0123456789"
SECONDS_PER_CHARACTER = 0.08             # rig.Guest.type


def pause_later(delay):
    """Start a helper in its own session that stops the process group of
    this program after the delay and continues it PAUSE seconds later."""
    code = ("import os, signal, sys, time\n"
            "group, delay, pause = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])\n"
            "time.sleep(delay)\n"
            "os.killpg(group, signal.SIGSTOP)\n"
            "time.sleep(pause)\n"
            "os.killpg(group, signal.SIGCONT)\n")
    return subprocess.Popen([sys.executable, "-I", "-c", code, str(os.getpgid(0)),
                             f"{delay:.2f}", str(PAUSE)], start_new_session=True)


def difference(sent, got):
    """A short description of how the received line differs."""
    if got is None:
        return "no line received"
    if got == sent:
        return "same"
    start = 0
    while start < min(len(sent), len(got)) and sent[start] == got[start]:
        start += 1
    end = 0
    while (end < min(len(sent), len(got)) - start
           and sent[len(sent) - 1 - end] == got[len(got) - 1 - end]):
        end += 1
    found = (f"differs from character {start + 1}: typed {sent[start:len(sent) - end]!r}, "
             f"received {got[start:len(got) - end]!r} (lengths {len(sent)} and {len(got)})")
    if (len(got) == len(sent) + 1 and start > 0 and got[start] == sent[start - 1]
            and got[:start] + got[start + 1:] == sent):
        found += "; one extra character, the key before it repeated"
    return found


def from_run(run):
    """Rows of a stored run: from rig.log and typing.txt."""
    timing = {}
    for line in open(os.path.join(run, "rig.log"), encoding="utf-8"):
        found = re.search(r"trial ([0-9]+): pause after ([0-9.]+) s, typing took ([0-9.]+) s", line)
        if found:
            timing[int(found.group(1))] = (float(found.group(2)), float(found.group(3)))
    lines = {}
    for line in open(os.path.join(run, "typing.txt"), encoding="utf-8"):
        number, kind, text = (line.rstrip("\n").split(" ", 2) + [""])[:3]
        lines.setdefault(int(number), {})[kind] = text.lstrip(" ")
    return [(n, timing[n][0], timing[n][1], lines[n]["typed"], lines[n]["received"])
            for n in sorted(lines)]


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--run":
        run = os.path.join(rig.WORK, "runs", sys.argv[2])
        write(run, from_run(run))
        return
    if len(sys.argv) not in (2, 3):
        rig.fail("usage: 78-typing.py NAME [TRIALS]")
    name = sys.argv[1]
    trials = int(sys.argv[2]) if len(sys.argv) == 3 else 10
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if not os.path.isfile(disk):
        rig.fail(f"no guest {disk}")
    for number in range(1, 1000):
        run = os.path.join(rig.WORK, "runs", f"{name}-typing-{number}")
        if not os.path.exists(run):
            break
    chooser = random.SystemRandom()
    rows = []

    def steps(guest):
        guest.wait_still(20, 900, "login prompt")
        rig.sign_in(guest, "root", ROOT_PASSWORD)
        stem = rig.deliver(guest, os.path.join(rig.HERE, "guest-typing.sh"))
        offset = rig.start_delivered(guest, stem)
        for trial in range(1, trials + 1):
            line = "".join(chooser.choice(CHARACTERS) for _ in range(LENGTH))
            delay = chooser.uniform(1.0, LENGTH * SECONDS_PER_CHARACTER - 1.0)
            helper = pause_later(delay)
            before = time.monotonic()
            guest.type(line + "\n", show=f"(line {trial}, {LENGTH} characters)")
            typed = time.monotonic() - before
            helper.wait()
            found = rig.wait_serial_match(guest, offset, rf"^RIGTYPED {trial} (.*)$", 120)
            got = found.group(1).decode("ascii", "replace")
            rows.append((trial, delay, typed, line, got))
            guest.log(f"trial {trial}: pause after {delay:.1f} s, typing took {typed:.1f} s, "
                      f"{difference(line, got)}")
        guest.type("end\n")
        rig.wait_end(guest, stem, offset, 60)
        guest.power_down()

    guest = rig.Guest(run, disk, ["snapshot"])
    if not rig.operate(guest, steps):
        sys.exit(1)
    with open(os.path.join(run, "typing.txt"), "w", encoding="utf-8") as f:
        for trial, _, _, line, got in rows:
            f.write(f"{trial} typed {line}\n{trial} received {got}\n")
    write(run, rows)


def write(run, rows):
    same = sum(1 for row in rows if row[3] == row[4])
    lines = ["Pauses of the process group while the rig types (VT-032, step 2, WP-6, item 3)", "",
             f"Run: {os.path.basename(run)}. Each trial: a line of {LENGTH} random letters and",
             f"digits, typed as key events ({SECONDS_PER_CHARACTER} s for each character); the",
             f"process group of the run (this program and QEMU) stopped with SIGSTOP at the",
             f"stated time after the start of the line and continued after {PAUSE} s. The guest",
             "printed each line that it read on the serial port (guest-typing.sh).", "",
             "trial\tpause after (s)\ttyping took (s)\tresult"]
    for trial, delay, typed, line, got in rows:
        lines.append(f"{trial}\t{delay:.1f}\t{typed:.1f}\t{difference(line, got)}")
    lines += ["", f"Lines received as typed: {same} of {len(rows)}.",
              "The typed lines and the received lines are in the work area: "
              f"runs/{os.path.basename(run)}/typing.txt and serial.log."]
    rig.write_evidence("typing-pause.txt", lines)


if __name__ == "__main__":
    main()
