#!/usr/bin/env python3
"""VT-009: the evidence of the runs, from the work area into the repository.

usage: python3 -I -B validation/vt-009/60-evidence.py RUN...

RUN is a name of 40-rows.py that has a good result. For each, the last good
run is taken and written to evidence/RUN/, in the form of
validation/vt-007/50-evidence.py, whose functions are used unchanged: the
command lines, both outputs, the exit statuses and times, the requests with
their sizes, the read-backs, paths-A-B.txt for each two successive
measurements, and service.log, the requests that the service of the rig
received.

No package, no key, and no file of a run that holds one is copied: only the
file types of COPIED of VT-007. Nothing is written when a file holds a line of
a property of the host, or a string of the form of a public key or of a
signature of signify(1), a certificate, or a private key (H-005-03,
section 10, item 7): the program names the
file and stops.
"""

import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

e7 = common.load("evidence007", os.path.join(common.TOP, "vt-007", "50-evidence.py"))
# a public key or a signature of signify(1) in base64, and a certificate or
# private key of the test authority of row R-6
KEY_TEXT = re.compile(rb"\bRW[A-Za-z0-9+/]{52,}|-----BEGIN [A-Z ]*(CERTIFICATE|PRIVATE KEY)")


def last_good(run):
    found = None
    with open(os.path.join(common.WORK, "results.txt"), encoding="utf-8") as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) == 3 and fields[0] == run and fields[2] == "good":
                found = fields[1]
    if not found:
        rig.fail(f"{run}: no good run")
    return os.path.join(rig.WORK, "runs", found)


class Forbidden:
    """The patterns of VT-007 and the keys, as one test."""

    host = e7.FORBIDDEN

    def search(self, data):
        return self.host.search(data) or KEY_TEXT.search(data)


def main():
    if len(sys.argv) < 2:
        rig.fail("usage: 60-evidence.py RUN...")
    e7.HERE = HERE
    e7.last_good = last_good
    e7.FORBIDDEN = Forbidden()
    for run in sys.argv[1:]:
        e7.evidence_of(run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
