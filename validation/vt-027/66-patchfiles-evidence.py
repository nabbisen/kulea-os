#!/usr/bin/env python3
"""VT-027, WP-6: stores what the guest reported about the verification of the patches.

usage: python3 -I validation/vt-027/66-patchfiles-evidence.py RUN

RUN is a run of 50-measure.py with --patches. The lines of runs/RUN/serial.log
that begin with "=== " and are not markers of a measurement are the report of
patchfiles.sh: the verification of the signed list, and for each patch the
check against the list. 55-extract.py has stored the measurements of the
members as measurements/RUN-P-NNN_name.txt. This program writes
evidence/patch-files.txt: for each patch the verification result of the guest
and the number of members that the guest measured, by type. Output outside
printable ASCII is replaced by "?".
"""

import collections
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import records  # noqa: E402


def clean(line):
    return "".join(c if 0x20 <= ord(c) < 0x7f else "?" for c in line)


def main():
    if len(sys.argv) != 2:
        records.fail("usage: 66-patchfiles-evidence.py RUN")
    records.check_place()
    run = sys.argv[1]
    with open(os.path.join(records.WORK, "runs", run, "serial.log"), "rb") as f:
        lines = f.read().decode("latin-1").replace("\r", "").split("\n")
    report = [clean(l) for l in lines
              if re.match(r"=== (signed list|verified|the |no )", l)]
    verified = [l.split()[-1] for l in report if l.startswith("=== verified ")]
    bad = [l for l in report if not l.startswith(("=== verified ", "=== signed list verified"))]

    out = ["Verification and measurement of the installed patches in the guest (VT-027, WP-6)", "",
           f"Run: {run}. The guest retrieved each archive from the place that /etc/installurl names,",
           "verified the signed checksum list with signify and the key in /etc/signify, checked",
           "the archive against the list with sha256 -C, unpacked it below /tmp, and measured its",
           "members with measure.pl (--tree). The files were removed afterwards.", "",
           "Lines that the guest reported:"] + ["  " + l for l in report] + [""]
    out.append("Patch\tmembers measured\tby type")
    total = collections.Counter()
    names = sorted(n for n in os.listdir(records.WORK + "/measurements")
                   if n.startswith(f"{run}-P-") and n.endswith(".txt"))
    for name in names:
        counts = collections.Counter()
        with open(os.path.join(records.WORK, "measurements", name), encoding="ascii") as f:
            for line in f:
                if line[:2] in ("# ", "x ", "v "):
                    continue
                counts[line[0]] += 1
        total.update(counts)
        out.append(f"{name[len(run) + 3:-4]}\t{sum(counts.values())}\t"
                   + ", ".join(f"{k} {n}" for k, n in sorted(counts.items())))
    out += ["", f"Patches measured: {len(names)}; archives that the guest verified: {len(verified)}; "
                f"members in all: {sum(total.values())} ("
            + ", ".join(f"{k} {n}" for k, n in sorted(total.items())) + ")"]
    records.write_text(records.EVID + "/patch-files.txt", out)
    if bad or len(verified) != len(names) or not names:
        records.fail("the guest did not verify every archive: " + "; ".join(bad))


if __name__ == "__main__":
    main()
