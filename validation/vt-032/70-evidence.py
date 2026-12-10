#!/usr/bin/env python3
"""VT-032: copy the evidence of runs from the work area to the record.

Copies the log of the rig, the output of 30-guest.sh with the command line
of QEMU, the requests of the guest to the service of the rig, and the serial
output of the guest as text files to evidence/runs/RUN. A capture of the
display is copied when it is named.

usage: python3 validation/vt-032/70-evidence.py ITEM...

  ITEM   RUN            copy the text files of the run
         RUN/FILE.png   copy this capture of the run as well (FILE may lie
                        in a directory of the run: frames/013.png)

Changes to the serial output, so that it is text and names no property of
the host that the repository does not publish:

  1. Carriage returns, the control sequences that the firmware and the boot
     loader write, and other control characters are removed. A backspace
     removes the character before it, as on a terminal, so the progress
     indicator of the boot loader does not remain.
  2. The frequency in a line in which the kernel describes a processor is
     replaced with a note. It is the frequency of the host processor. In
     the output of a guest that ran with the processor model of the host,
     which the first runs did, the whole description is replaced.
  3. The welcome message of OpenBSD in a mailbox is replaced with a note.
     It is a file of the release and not an observation.
"""

import os
import re
import shutil
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ESCAPE = re.compile(r"\x1b\[[0-9;=?]*[A-Za-z]")
BACKSPACE = re.compile(r"[^\n\x08]\x08")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
PROCESSOR = re.compile(r"^(.*\bcpu\d+: )(.*)$", re.MULTILINE)
FREQUENCY = re.compile(r"\d+(\.\d+)? ?MHz")
MODEL_OF_THE_RIG = "QEMU Virtual CPU"    # name that the model of 30-guest.sh reports
WELCOME = re.compile(r"^From deraadt@do-not-reply\.openbsd\.org .*?"
                     r"(?=^From |^=== end$)", re.MULTILINE | re.DOTALL)
WELCOME_NOTE = "[welcome message of OpenBSD removed]\n"


def as_text(data):
    text = data.decode("utf-8", errors="replace").replace("\r", "")
    text = ESCAPE.sub("", text)
    while BACKSPACE.search(text):
        text = BACKSPACE.sub("", text)
    text = CONTROL.sub("", text)
    text = WELCOME.sub(WELCOME_NOTE, text)
    if MODEL_OF_THE_RIG in text or "cpu0: " not in text:
        return PROCESSOR.sub(
            lambda m: m[1] + FREQUENCY.sub("[frequency removed] MHz", m[2]), text)
    return PROCESSOR.sub(r"\1[description of the host processor removed]", text)


def main():
    if len(sys.argv) < 2:
        rig.fail("usage: 70-evidence.py ITEM...")
    for item in sys.argv[1:]:
        name, _, capture = item.partition("/")
        source = os.path.join(rig.WORK, "runs", name)
        target = os.path.join(rig.HERE, "evidence", "runs", name)
        if not os.path.isdir(source):
            rig.fail(f"no run {name}")
        os.makedirs(target, exist_ok=True)
        if capture:
            if not capture.endswith(".png"):
                rig.fail(f"not a capture: {item}")
            # a capture in a directory of the run, such as frames/013.png
            if any(part in ("", ".", "..") for part in capture.split("/")):
                rig.fail(f"not a path inside the run: {item}")
            os.makedirs(os.path.dirname(os.path.join(target, capture)), exist_ok=True)
            shutil.copyfile(os.path.join(source, capture),
                            os.path.join(target, capture))
            continue
        for file, stored in (("rig.log", "rig.log"), ("qemu.log", "qemu.log"),
                             ("http.log", "http.log"), ("serial.log", "serial.txt")):
            path = os.path.join(source, file)
            if not os.path.exists(path) or os.path.getsize(path) == 0:
                continue
            with open(path, "rb") as f:
                text = as_text(f.read())
            with open(os.path.join(target, stored), "w", encoding="utf-8") as f:
                f.write(text)


if __name__ == "__main__":
    main()
