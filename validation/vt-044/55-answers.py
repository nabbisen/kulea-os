#!/usr/bin/env python3
"""VT-044, design rule 7: checks and stores the answers of guest-answers.sh.

usage: python3 -I validation/vt-044/55-answers.py RUN LABEL

  RUN    a run of 50-session.py (runs/RUN in the work area)
  LABEL  the stem of its labels, for example A3

The guest is not trusted. Its output is text that the guest wrote to the
serial port. The answers are accepted only when all of these hold:

  - the guest printed the checksum of guest-answers.sh before it ran it, and
    that checksum is the one of the file of this task (the rig logged it in
    rig.log, and the program does not run otherwise);
  - the structure is "=== vt044 answers begin", the answer lines,
    "=== vt044 answers end", "lines N", "sha256 HEX", "=== guest-answers end 0";
  - the number of the lines and their SHA-256 agree with what the guest
    reported;
  - every line is "a NAME VALUE" with a name and a value of printable ASCII
    characters without spaces, and no name occurs twice.

Otherwise nothing is stored and the program ends with a failure. The
answers are stored as measurements/RUN-LABEL-answers.txt in the work area,
one line "NAME VALUE" each. They hold checksums of public keys: they stay in
the work area (H-002-01, section 6).
"""

import hashlib
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "validation/vt-027")
import records  # noqa: E402  (VT-027, unchanged)

PROGRAM = "validation/vt-044/guest-answers.sh"


def main():
    if len(sys.argv) != 3:
        records.fail("usage: 55-answers.py RUN LABEL")
    records.check_place()
    run, label = sys.argv[1:]
    base = os.path.join(records.WORK, "runs", run)
    with open(os.path.join(base, "serial.log"), "rb") as f:
        lines = f.read().decode("latin-1").replace("\r", "").split("\n")
    with open(os.path.join(base, "rig.log"), encoding="utf-8") as f:
        log = f.read()
    expected = records.sha256_file(PROGRAM)
    if (f"program guest-answers.sh offered, SHA-256 {expected}" not in log
            or "checksum of guest-answers.sh in the guest agrees" not in log):
        records.fail("the rig did not deliver this guest-answers.sh in the run")
    try:
        begin = lines.index("=== vt044 answers begin")
        end = lines.index("=== vt044 answers end", begin)
    except ValueError:
        records.fail("no answers in the output of the run")
    body = lines[begin + 1:end]
    tail = lines[end + 1:end + 4]
    if not (len(tail) == 3 and re.fullmatch(r"lines [0-9]+", tail[0])
            and re.fullmatch(r"sha256 [0-9a-f]{64}", tail[1])
            and tail[2] == "=== guest-answers end 0"):
        records.fail("the lines after the answers are not 'lines N', 'sha256 HEX', "
                     "'=== guest-answers end 0'")
    if int(tail[0].split()[1]) != len(body):
        records.fail(f"the guest reported {tail[0].split()[1]} lines, {len(body)} arrived")
    digest = hashlib.sha256("".join(l + "\n" for l in body).encode("latin-1")).hexdigest()
    if digest != tail[1].split()[1]:
        records.fail("the SHA-256 of the answers differs from the one the guest reported")
    answers = {}
    for number, line in enumerate(body, 1):
        found = re.fullmatch(r"a ([\x21-\x7e]+) ([\x21-\x7e]+)", line)
        if not found:
            records.fail(f"answer line {number} is not 'a NAME VALUE'")
        if found.group(1) in answers:
            records.fail(f"answer line {number}: the name occurs twice")
        answers[found.group(1)] = found.group(2)
    target = os.path.join(records.WORK, "measurements", f"{run}-{label}-answers.txt")
    records.write_text(target, [f"{n} {v}" for n, v in answers.items()])
    return 0


if __name__ == "__main__":
    sys.exit(main())
