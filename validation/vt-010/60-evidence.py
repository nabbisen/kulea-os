#!/usr/bin/env python3
"""VT-010: the evidence of the runs, from the work area into the repository.

usage: python3 -I -B validation/vt-010/60-evidence.py CASE...

CASE is a case of 50-rows.py that has a good result. For each, the last good
run is taken and written to evidence/CASE/, in the form of
validation/vt-007/50-evidence.py, whose functions are used unchanged: the
command lines, both outputs, the exit statuses and times, the captured
packets, the installed packages and their recorded signer and origin, the
space of the filesystems, paths-A-B.txt for each two successive measurements,
and service.log, the requests that the service of the rig received.

No package and no key is copied. Nothing is written when a file holds a line
of a property of the host, or a string of the form of a public key or of a
signature of signify(1), a certificate, or a private key: the program names
the file and stops.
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
KEY_TEXT = re.compile(rb"\bRW[A-Za-z0-9+/]{52,}|-----BEGIN [A-Z ]*(CERTIFICATE|PRIVATE KEY)")


def last_good(case):
    found = None
    with open(os.path.join(common.WORK, "results.txt"), encoding="utf-8") as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) == 3 and fields[0] == case and fields[2] == "good":
                found = fields[1]
    if not found:
        rig.fail(f"{case}: no good run")
    return os.path.join(rig.WORK, "runs", found)


class Forbidden:
    """The patterns of VT-007 and the keys, as one test."""

    host = e7.FORBIDDEN

    def search(self, data):
        return self.host.search(data) or KEY_TEXT.search(data)


def main():
    if len(sys.argv) < 2:
        rig.fail("usage: 60-evidence.py CASE...")
    e7.HERE = HERE
    e7.last_good = last_good
    e7.FORBIDDEN = Forbidden()
    for case in sys.argv[1:]:
        e7.evidence_of(case)
    return 0


if __name__ == "__main__":
    sys.exit(main())
