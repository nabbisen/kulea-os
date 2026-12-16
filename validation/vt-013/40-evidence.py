#!/usr/bin/env python3
"""VT-013: copies the evidence of the runs from the work area.

usage: python3 -I -B validation/vt-013/40-evidence.py NAME RUN [RUN ...]

For each RUN (a label of 20-rows.py) the last stored run NAME-RUN-N gives the
files that 40-evidence.py of VT-015 writes (imported unchanged), here into
evidence/ of VT-013 (for the guests vt013-a and vt013-b with "a-" or "b-" before
the name). Two kinds of line are not copied: a line with a clock
rate of the processor (as VT-015), and the lines of the log of the rig that
say that the run was paused (they are about the host); a note stands in the
place of each of them, so that a step in the times of a file has a reason
(review of H-003-03, sections 1.5 and 2). The excerpt of the
manual pages that the run p1-trace printed is left out too: nothing rests on
it. Of a log of the bus monitor (bus.log of the runs of the rows O) whole
messages are kept and the others left out: the calls that ask for a power
action or an authorization, the replies to these calls, and every error.
"""

import importlib.util
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
V15 = os.path.join(os.path.dirname(HERE), "vt-015", "40-evidence.py")


def load():
    spec = importlib.util.spec_from_file_location("evidence15", V15)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


HEADER = re.compile(r"^(method call|method return|signal|error) ")
ASKED = re.compile(r"member=(PowerOff|Reboot|Suspend|Hibernate|CheckAuthorization)$")


def bus_messages(text):
    """The messages of a dbus-monitor log that the rows rest on."""
    blocks = []
    for line in text.split("\n"):
        if HEADER.match(line) or not blocks:
            blocks.append([line])
        else:
            blocks[-1].append(line)
    asked, kept = set(), []
    for block in blocks:
        head = block[0]
        if head.startswith("method call") and ASKED.search(head):
            sender = re.search(r"sender=(\S+)", head).group(1)
            asked.add((sender, re.search(r" serial=(\d+)", head).group(1)))
            kept.append(block)
        elif head.startswith("method return"):
            to = re.search(r"destination=(\S+)", head).group(1)
            if (to, re.search(r"reply_serial=(\d+)", head).group(1)) in asked:
                kept.append(block)
        elif head.startswith("error "):
            kept.append(block)
    return (f"({len(kept)} of {len(blocks)} messages of the bus monitor kept: see 40-evidence.py)\n"
            + "\n".join(line for block in kept for line in block if line))


def main():
    if len(sys.argv) < 3:
        print(__doc__.split("\n")[2])
        return 1
    copier = load()
    copier.EVIDENCE = os.path.join(HERE, "evidence")
    clean = copier.clean

    def filtered(data):
        if data.startswith(b"signal time="):
            return bus_messages(clean(data))
        lines, manual = [], False
        for line in clean(data).split("\n"):
            if line.startswith("--- the manual pages"):
                lines.append("(excerpt of the manual pages of the guest not copied)")
                manual = True
            elif line.startswith("--- zzz"):
                manual = False
            if "pause detected" in line:
                lines.append("(line not copied: the run was paused here by the host; the times of this file"
                             " step by the length of the pause)")
            elif not manual:
                lines.append(line)
        return "\n".join(lines)

    copier.clean = filtered

    # the runs of the groups L, Z, and H take captures at 0, 3, 6, and 12 s
    # after the wake and three after typing: of the series the captures before
    # the suspend, at the suspend, at 0 and at 12 s after the wake, and the
    # last after typing are copied (the others show the same)
    class Skip:
        base = copier.SKIP_CAPTURES
        everything = False      # the runs "k-": all the captures of the wake and of typing are copied

        def __contains__(self, entry):
            if entry in self.base:
                return True
            # the sign-in screen carries the artwork of the system: its captures
            # stay in the work area (the key check of the PS/2 keyboard shows it too)
            if entry in ("login-window.png", "keys-typed.png"):
                return True
            if self.everything:
                return False
            return bool(re.match(r"(sleep|hib)-.*-(wake-(3|6)|typed-(1|2))\.png$", entry)
                        or re.match(r"(sleep|hib)-.*-after-(3|6)\.png$", entry))

    skip = Skip()
    copier.SKIP_CAPTURES = skip
    # the two guests of the rows have the same run labels: the files of vt013-a
    # begin with "a-", of vt013-b with "b-"
    name = sys.argv[1]
    prefix = name.removeprefix("vt013-") + "-" if name.startswith("vt013-") else ""
    for run in sys.argv[2:]:
        # review of Part 3, section 3.3 (observer 2): of the runs with a PS/2 keyboard
        # all four captures after the wake and all three after typing are copied
        skip.everything = run.startswith("k-")
        # rows N-1 and N-2 are additions to VT-015: their evidence goes there
        if run in ("n1", "n2"):
            copier.EVIDENCE = os.path.join(os.path.dirname(HERE), "vt-015", "evidence")
        else:
            copier.EVIDENCE = os.path.join(HERE, "evidence")
        # (the files of N-1 and N-2 carry no guest prefix: they are named as in VT-015)
        copier.copy_run(copier.runs_of(name, run)[-1],
                        run if run in ("n1", "n2") else prefix + run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
