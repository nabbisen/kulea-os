#!/usr/bin/env python3
"""VT-027, WP-5: stores what the guest reported about syspatch(8) in state B.

usage: python3 -I validation/vt-027/65-patch-evidence.py RUN

RUN is the run of 60-patch.py. The sections of runs/RUN/serial.log that the
guest wrote between marker lines are copied, with the characters outside
printable ASCII replaced by "?", to evidence/syspatch.txt: the state of
/etc/installurl before and after, the complete output of syspatch, and the
output of syspatch -l after the restart.
"""

import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import records  # noqa: E402

TITLES = [
    ("installurl before", "/etc/installurl before the change, and the patches that syspatch -l lists"),
    ("installurl set", "/etc/installurl after the change"),
    ("syspatch", "complete output of syspatch (it runs until syspatch -c lists nothing)"),
    ("after syspatch", "/etc/installurl, syspatch -l and df -k after syspatch"),
    ("state B", "state B after the restart"),
]


def clean(line):
    return "".join(c if 0x20 <= ord(c) < 0x7f else "?" for c in line)


def main():
    if len(sys.argv) != 2:
        records.fail("usage: 65-patch-evidence.py RUN")
    records.check_place()
    base = os.path.join(records.WORK, "runs", sys.argv[1])
    path = os.path.join(base, "serial.log")
    with open(path, "rb") as f:
        lines = f.read().decode("latin-1").replace("\r", "").split("\n")
    out = [
        "syspatch in state B (VT-027, WP-5)",
        "",
        f"Run: {sys.argv[1]}, on {time.strftime('%Y-%m-%d', time.gmtime(os.path.getmtime(path)))}",
        "Source of the patches: the local copy that the rig offers (E-1), "
        "http://10.0.2.100/pub/OpenBSD",
        "The text of the guest is copied as it is, except for characters outside printable ASCII.",
    ]
    for title, what in TITLES:
        try:
            start = lines.index(f"=== {title}")
            end = lines.index("=== end", start)
        except ValueError:
            records.fail(f"no section {title!r} in the output of the guest")
        out += ["", f"--- {what} ---"] + [clean(l) for l in lines[start + 1:end]]
    records.write_text(records.EVID + "/syspatch.txt", out)


if __name__ == "__main__":
    main()
